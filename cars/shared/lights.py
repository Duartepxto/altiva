"""Working lights for the finished cars: low beams, tail lamps and brake lights that switch on and off.

Add them to a car and save it:   blender -b car.blend -P cars/shared/lights.py -- install <accord|gt3rs|nsx> [out.blend]
Take pictures in the atelier:    blender -b car.blend -P cars/shared/lights.py -- render <accord|gt3rs|nsx> <out dir> <view,view|all> [samples] [width] [height]

The switches are two custom properties of the empty "Light_switch": low_beam (also lights the tail lamps) and brake.
They work in any Blender window, without running a script. Lit parts get materials of their own, whose names start with
"lit_", so a website can switch them through the strength of their emission."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
XENON, LED, RED, AMBER, PLATE = (.86, .93, 1.), (.90, .95, 1.), (1., .012, .010), (1., .30, .02), (1., .86, .68)
# object name prefix, colour, strength with the low beams on, extra strength with the brakes on
CARS = {
    "accord": {
        "parts": [("headlight_projector", XENON, 60, 0), ("headlight_guide", LED, 5, 0), ("tail_guide", RED, 5, 16), ("tail_diodes", RED, 2.5, 60),
                  ("brake_light_high", RED, 0, 16), ("plate_lamp", PLATE, 7, 0)],
        "beams": "headlight_projector", "power": 420,
    },
    "gt3rs": {
        "parts": [("headlight_projector", LED, 46, 0), ("headlight_drl", LED, 16, 0), ("front_drl", LED, 7, 0), ("tail_light_bar", RED, 3.0, 2.5), ("tail_lamp_lamella", RED, 4, 22),
                  ("tail_lamp_signal", RED, 4, 22), ("tail_lamp_slat", RED, 1.5, 9), ("third_brake_light", RED, 0, 5)],
        "beams": "headlight_projector2", "power": 460,
    },
    "nsx": {  # sold in Japan: traffic on the left, so the beam rises on that side
        "parts": [("headlight_projector_outer", XENON, 60, 0), ("tail_bar", RED, .10, .32), ("tail_corner", RED, .10, .25), ("tail_side", RED, .10, .25), ("tail_bulb_halo", RED, .40, 2.6), ("tail_bulb_middle", RED, 1.2, 11),
                  ("tail_bulb_core", RED, 4, 48), ("brake_light_high", RED, 0, 14)],
        "beams": "headlight_projector_outer", "power": 420, "traffic": "left",
    },
}
MIDDLE = {"third_brake_light": (.22, .74)}  # only this share of the length lights up: the ends stay clear, as on the real car
STATES = {"off": (0, 0), "on": (1, 0), "brake": (1, 1)}


def switch():
    """The empty that carries both switches."""
    o = bpy.data.objects.get("Light_switch")
    if o is None:
        o = bpy.data.objects.new("Light_switch", None)
        bpy.context.scene.collection.objects.link(o)
        o.empty_display_size, o.location = .15, (0, 0, 1.6)
    for name, text in (("low_beam", "Low beams and tail lamps"), ("brake", "Brake lights")):
        if name not in o:
            o[name] = 0.
        o.id_properties_ui(name).update(min=0., max=1., soft_min=0., soft_max=1., description=text)
    return o


def drive(owner, path, base, low, brake):
    """owner.path = base + low * low_beam + brake * brake."""
    d = owner.driver_add(path).driver
    d.type = "SCRIPTED"
    for v, prop in (("a", "low_beam"), ("b", "brake")):
        x = d.variables.new()
        x.name, x.type = v, "SINGLE_PROP"
        x.targets[0].id, x.targets[0].data_path = switch(), f'["{prop}"]'
    d.expression = f"{base:.4f} + {low:.4f} * a + {brake:.4f} * b"


def lit(car):
    for prefix, color, low, brake in CARS[car]["parts"]:
        made = {}
        parts = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(prefix)]
        if not parts:
            raise SystemExit(f"no part called {prefix}")
        for o in parts:
            old = o.data.materials[0]
            if any(m.name.startswith("lit_") for m in o.data.materials):
                continue
            if old.name not in made:
                m = made[old.name] = old.copy()
                m.name = f"lit_{prefix}" + (f"_{len(made)}" if len(made) > 1 else "")
                s = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
                base = s["Emission Strength"].default_value
                s["Emission Color"].default_value = (*color, 1)
                drive(s["Emission Strength"], "default_value", base, low, brake)
            if prefix not in MIDDLE:
                o.data.materials[0] = made[old.name]
                continue
            o.data.materials.append(made[old.name])
            xs = [v.co.x for v in o.data.vertices]
            a, b = (min(xs) + (max(xs) - min(xs)) * t for t in MIDDLE[prefix])
            for p in o.data.polygons:
                if a < p.center.x < b:
                    p.material_index = len(o.data.materials) - 1


def beam(name, at, power, left=False):
    """Spot light with the sharp upper edge of a low beam for right-hand traffic: level on the left, rising 15 degrees on the right. left=True mirrors it."""
    d = bpy.data.lights.new(name, "SPOT")
    d.spot_size, d.spot_blend, d.shadow_soft_size, d.color = math.radians(104), .75, .022, XENON
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    o.rotation_euler = Vector((-1, 0, 0)).to_track_quat("-Z", "Y").to_euler()
    d.use_nodes = True
    t = d.node_tree
    n = lambda kind, **kw: (lambda q: ([setattr(q, k, v) for k, v in kw.items()], q)[1])(t.nodes.new(kind))

    def calc(op, a, b=0., c=0.):
        q = n("ShaderNodeMath", operation=op)
        for s, v in zip(q.inputs, (a, b, c)):
            t.links.new(v, s) if hasattr(v, "is_output") else setattr(s, "default_value", v)
        return q.outputs[0]
    xyz = n("ShaderNodeSeparateXYZ")
    t.links.new(n("ShaderNodeTexCoord").outputs["Normal"], xyz.inputs[0])
    ahead = calc("MAXIMUM", calc("ABSOLUTE", xyz.outputs[2]), .02)
    side, up = calc("DIVIDE", xyz.outputs[0], ahead), calc("DIVIDE", xyz.outputs[1], ahead)
    edge = calc("ADD", calc("MINIMUM", calc("MULTIPLY", calc("MAXIMUM", calc("MULTIPLY", side, -1.) if left else side, 0.), .268), .05), -.012)
    below = calc("SUBTRACT", edge, up)
    cut = n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    t.links.new(below, cut.inputs[0])
    cut.inputs[2].default_value = .014
    spread = calc("POWER", 2.718, calc("MULTIPLY", calc("ADD", calc("MULTIPLY", calc("MULTIPLY", side, side), 1.6), calc("MULTIPLY", calc("MAXIMUM", below, 0.), 5.0)), -1.))
    glow = calc("ADD", calc("MULTIPLY", cut.outputs[0], calc("ADD", spread, .02)), .004)  # a little stray light above the edge
    t.links.new(glow, next(q for q in t.nodes if q.type == "EMISSION").inputs["Strength"])
    drive(d, "energy", 0, power, 0)
    return o


def install(car):
    switch()
    lit(car)
    for o in [o for o in bpy.data.objects if o.name.startswith("Low_beam")]:
        bpy.data.objects.remove(o)
    pts = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(CARS[car]["beams"]) for v in o.data.vertices]
    for s, nm in ((1, "R"), (-1, "L")):
        p = [q for q in pts if q.y * s > 0]
        beam(f"Low_beam_{nm}", (min(q.x for q in p) - .004, sum(q.y for q in p) / len(p), sum(q.z for q in p) / len(p)), CARS[car]["power"], CARS[car].get("traffic") == "left")


def set_state(name):
    o = switch()
    o["low_beam"], o["brake"] = map(float, STATES[name])
    o.update_tag()
    bpy.context.view_layer.update()


def bloom(sc):
    """Soft halo round the lamps, as an eye or a camera sees it."""
    sc.use_nodes = True
    t = sc.node_tree
    t.nodes.clear()
    a, g, c = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeGlare"), t.nodes.new("CompositorNodeComposite")
    g.glare_type, g.quality = "BLOOM", "HIGH"
    for k, v in (("Threshold", 2.2), ("Strength", .32), ("Size", .55)):
        if k in g.inputs:
            g.inputs[k].default_value = v
    t.links.new(a.outputs[0], g.inputs[0])
    t.links.new(g.outputs[0], c.inputs[0])


# name: (state, position, target, focal length)
VIEWS = {
    "lights-front34": ("on", (-4.6, 3.9, 1.05), (1.55, -.05, .62), 58),
    "lights-front": ("on", (-7.2, .55, .95), (1.0, 0, .66), 88),
    "lights-headlight": ("on", (-1.55, 1.60, .86), (.42, .50, .62), 56),
    "lights-rear34": ("on", (8.9, 4.1, 1.30), (2.9, 0, .72), 64),
    "lights-brake34": ("brake", (8.9, 4.1, 1.30), (2.9, 0, .72), 64),
    "lights-rear": ("on", (11.0, .5, 1.12), (4.2, 0, .74), 92),
    "lights-brake": ("brake", (11.0, .5, 1.12), (4.2, 0, .74), 92),
}
NSX_VIEWS = {  # a lower and shorter car
    "lights-front34": ("on", (-4.6, 3.8, .95), (1.42, -.05, .50), 61),
    "lights-front": ("on", (-7.2, .55, .85), (1.0, 0, .54), 92),
    "lights-headlight": ("on", (-1.50, 1.45, .92), (.36, .46, .55), 58),
    "lights-rear34": ("on", (8.5, 4.0, 1.20), (2.75, 0, .60), 66),
    "lights-brake34": ("brake", (8.5, 4.0, 1.20), (2.75, 0, .60), 66),
    "lights-rear": ("on", (10.6, .5, 1.02), (3.9, 0, .60), 94),
    "lights-brake": ("brake", (10.6, .5, 1.02), (3.9, 0, .60), 94),
}


def render(car, out, names, samples=96, w=1600, h=900):
    """The atelier at night: the same room with its lamps turned down."""
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "honda-nsx-r" if car == "nsx" else "honda-accord-tourer", "code"))
    import atelier
    import studio
    sc = bpy.context.scene
    atelier.clear()
    atelier.atelier()
    studio.gpu(sc)
    bloom(sc)
    for o in bpy.data.objects:
        if o.type == "LIGHT" and not o.name.startswith("Low_beam"):
            if o.name in ("Key", "Nose", "Tail", "Tail_low"):  # their mirror images would hide the lamps
                o.visible_glossy = False
            o.data.energy *= .20 if not o.name.startswith("Wall_") else .55
    for m in bpy.data.materials:
        if m.name.startswith(("Atelier_glow", "Atelier_ring_light")):
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value *= .22
    sc.render.use_persistent_data = True
    sc.cycles.samples, sc.cycles.use_denoising = int(samples), True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w), int(h), 100
    sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 92
    sc.view_settings.look, sc.view_settings.exposure = "AgX - Medium High Contrast", 1.05
    sc.camera.data.clip_start, sc.camera.data.clip_end = .02, 200
    views = {**VIEWS, **NSX_VIEWS} if car == "nsx" else VIEWS
    for n in views if names == "all" else names.split(","):
        state, *view = views[n]
        set_state(state)
        studio.aim(*view)
        sc.render.filepath = f"{os.path.abspath(out)}/{n}.jpg"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]
    if a[0] == "install":
        install(a[1])
        set_state("off")
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[2]) if len(a) > 2 else bpy.data.filepath, compress=True)
    else:
        if "Light_switch" not in bpy.data.objects:
            install(a[1])
        render(a[1], *a[2:])
