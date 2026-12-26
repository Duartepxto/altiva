"""Walks the camera round the car in the atelier and takes one finished picture per step.

blender -b car.blend -P cars/shared/tools/turntable.py -- <atelier script> <out dir> [steps] [samples] [width] [height] [a,b,c | a:b:c] [card | show | profile] [room=atelier|showroom|cutout] [paint=<name>] [spin=<steps>]

The car, the room and its lights stay still; only the camera moves, so the scene is prepared once and every picture
after the first is quick. Step 0 has the nose to the right of the picture and the camera goes round anticlockwise
seen from above. Pictures that already exist are kept, so it can be
stopped and started again. The Blender file is never saved.

With spin=60 the camera stays and the wheels turn instead, one 60th of a turn per picture, forwards. Only the band with
the wheels is rendered, and wheels.json says where they are in the picture."""
import importlib.util
import json
import math
import os
import sys
import time

import bpy
from mathutils import Matrix

EXPOSURE = .75  # what every atelier uses, except the first one (GT3 RS), which has no cabin pictures and stays at 0
CAMERA = ((0., 8.3, 1.42), (0., 0., .74), 41)  # position, target, focal length; along x counted from the middle of the car
CARD = ((0., 8.3, 1.42), (0., 0., .66), 47)  # the same place, with the car in the middle: pictures for the catalogue
SHOW = ((0., 8.3, 1.36), (0., 0., .62), 49)  # the configurator: car in the middle, filling the picture
PROFILE = ((0., 17., .95), (0., 0., .62), 113)  # from far with a long lens: a true side view, for wide pictures
SHIFT = .125  # moves the car to the left of the picture, so the choices fit on the right


ARCHES, ARCH_AT, ARCH_SIZE = 8, 9.9, 1.2  # the camera walks inside the arches, at 8.3 m from the car


def round_room(room):
    """The atelier only has arches and light on one side. This closes it, so it looks finished from every side."""
    bpy.context.view_layer.update()  # the room was just built: without this its lights still count as at the origin
    middle = Matrix.Translation((room.MID, 0, 0))
    spin = lambda angle: middle @ Matrix.Rotation(angle, 4, "Z") @ middle.inverted()
    scene = bpy.context.scene.collection
    found = lambda start: [o for o in bpy.data.objects if o.name.startswith(start)]

    # Wall: the same flutes, all the way round
    old = found("Atelier_wall")[0]
    paint, top = old.data.materials[0], max(v.co.z for v in old.data.vertices)
    flutes, per = 274, 10
    n = flutes * per
    v = []
    for i in range(n):
        a, r = 2 * math.pi * i / n, 12.5 + .055 * abs(math.sin(i * math.pi / per))
        v += [(room.MID + r * math.cos(a), r * math.sin(a), z) for z in (0, top)]
    me = bpy.data.meshes.new("Round_wall")
    me.from_pydata(v, [], [(2 * i, 2 * i + 1, 2 * ((i + 1) % n) + 1, 2 * ((i + 1) % n)) for i in range(n)])
    me.materials.append(paint)
    scene.objects.link(bpy.data.objects.new("Round_wall", me))
    bpy.data.objects.remove(old)

    # Arches: copies of the middle one, looking at the car
    parts = found("Atelier_arch")
    centre = [o for o in parts if abs(o.matrix_world.translation.x - room.MID) < .01]
    for k in range(ARCHES):
        for o in centre:
            c = bpy.data.objects.new("Round_arch", o.data)
            c.matrix_world = middle @ Matrix.Rotation(2 * math.pi * k / ARCHES, 4, "Z") @ Matrix.Translation((0, -ARCH_AT, 0)) @ Matrix.Scale(ARCH_SIZE, 4)
            scene.objects.link(c)
    for o in parts:
        bpy.data.objects.remove(o)

    # Lights: the ones of the good side again on the other, and the wall lit all round
    def again(o, m, power=1.):
        c = o.copy()
        c.data = o.data.copy()
        c.data.energy *= power
        c.matrix_world = m @ o.matrix_world
        scene.objects.link(c)
    lamp = {name: bpy.data.objects[name] for name in ("Key", "Side", "Rim")}
    for name in ("Key", "Side"):
        lamp[name].data.energy *= .8  # now it also comes from behind
        again(lamp[name], spin(math.pi))
    bpy.data.objects.remove(lamp["Rim"])
    walls = sorted(found("Wall_"), key=lambda o: o.name)
    for k in range(1, 15):
        again(walls[0], spin(2 * math.pi * k / 15))
    for o in walls[1:]:
        bpy.data.objects.remove(o)

    # The big lamps light the car, not the floor, where they would show as white patches from the other side
    dark = bpy.data.collections.new("Round_floor")
    dark.objects.link(bpy.data.objects["Ground"])
    dark.collection_objects[0].light_linking.link_state = "EXCLUDE"
    for name in ("Key", "Side", "Nose", "Tail"):
        for o in found(name):
            if o.type == "LIGHT":
                o.light_linking.receiver_collection = dark


# Linear colour, roughness under the varnish, and how metallic the flakes look
PAINTS = {
    "branco": ((.76, .76, .75), .30, 0.), "preto": ((.0035, .0035, .004), .25, 0.),
    "vermelho": ((.50, .010, .008), .28, 0.), "amarelo": ((.80, .47, .012), .28, 0.),
    "cinzento": ((.115, .122, .132), .30, .75), "verde": ((.010, .070, .036), .28, .55),
    "azul-noite": ((.008, .026, .105), .28, .60),
}


def repaint(name):
    """Swaps the colour of the body and keeps its varnish. "azul" is the original paint of the model."""
    if name == "azul":
        return
    color, rough, metal = PAINTS[name]
    for m in (bpy.data.materials["paint"], bpy.data.materials["paint_dark"]):
        p = m.node_tree.nodes["Principled BSDF"]
        for link in list(p.inputs["Base Color"].links):
            m.node_tree.links.remove(link)
        p.inputs["Base Color"].default_value = (*color, 1)
        p.inputs["Specular Tint"].default_value = (1, 1, 1, 1)
        p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
        if not metal:  # a plain colour has no flakes and only the varnish shines, or black would look grey
            p.inputs["Specular IOR Level"].default_value = .08
            for link in list(p.inputs["Normal"].links):
                m.node_tree.links.remove(link)


# Hangs from the wheel but does not turn with it
STILL = ("caliper", "brake_pad", "brake_shield", "brake_duct", "upright")


def spin(steps, out, todo):
    """Turns the two wheels on the side of the camera and renders the band they are in."""
    from bpy_extras.object_utils import world_to_camera_view as seen
    from mathutils import Vector
    sc = bpy.context.scene
    turning, places = [], {}
    for end in ("FR", "RR"):
        hub = bpy.data.objects[f"wheel_{end}"]
        at = hub.matrix_world.translation.copy()
        tyre = bpy.data.objects[f"tyre_{end}"]
        corners = [tyre.matrix_world @ Vector(c) for c in tyre.bound_box]
        radius, side = (max(c.z for c in corners) - min(c.z for c in corners)) / 2, max(c.y for c in corners)
        middle, top = seen(sc, sc.camera, Vector((at.x, side, at.z))), seen(sc, sc.camera, Vector((at.x, side, at.z + radius)))
        places[end] = [middle.x, 1 - middle.y, (top.y - middle.y) * sc.render.resolution_y / sc.render.resolution_x]
        turning += [(o, o.matrix_world.copy(), at) for o in hub.children_recursive if not o.name.startswith(STILL)]
    with open(f"{out}/wheels.json", "w") as f:
        json.dump(places, f)
    shape = sc.render.resolution_x / sc.render.resolution_y
    ys, rs = [1 - p[1] for p in places.values()], [p[2] * shape for p in places.values()]
    sc.render.use_border = True
    sc.render.border_min_x, sc.render.border_max_x = min(p[0] - p[2] for p in places.values()) - .01, max(p[0] + p[2] for p in places.values()) + .01
    sc.render.border_min_y, sc.render.border_max_y = max(0, min(y - r for y, r in zip(ys, rs)) - .01), max(y + r for y, r in zip(ys, rs)) + .01
    for i in todo:
        path = f"{out}/{i:03d}.png"
        if os.path.exists(path):
            continue
        for o, rest, at in turning:
            hold = Matrix.Translation(at)
            o.matrix_world = hold @ Matrix.Rotation(-2 * math.pi * i / steps, 4, "Y") @ hold.inverted() @ rest
        sc.render.filepath = path + ".part.png"
        begin = time.time()
        bpy.ops.render.render(write_still=True)
        os.replace(path + ".part.png", path)
        print("SPIN", i, f"{time.time() - begin:.1f}s", flush=True)


def load(path):
    spec = importlib.util.spec_from_file_location("atelier_scene", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    option = dict(x.split("=", 1) for x in a if "=" in x)  # room=showroom paint=red
    a = [x for x in a if "=" not in x]
    room, out = load(a[0]), os.path.abspath(a[1])
    steps, samples, w, h = [int(v) for v in (a[2:6] + ["72", "96", "1920", "1080"][len(a[2:6]):])]
    if len(a) > 6 and ":" in a[6]:
        todo = range(*[int(v) for v in a[6].split(":")])
    elif len(a) > 6:
        todo = [int(v) for v in a[6].split(",")]
    else:
        todo = range(steps)
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    room.clear()
    place_name = option.get("room", "atelier")
    if place_name == "atelier":
        room.atelier()
        round_room(room)
    else:
        getattr(load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "showroom.py")), place_name)(room.MID)
    if "paint" in option:
        repaint(option["paint"])
    room.studio.gpu(sc)
    sc.render.use_persistent_data = True
    sc.cycles.samples = samples
    sc.cycles.film_transparent_glass = a[-1] == "profile"  # what is behind the car on the page shows through its windows
    sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = True, .02
    sc.cycles.denoiser, sc.cycles.denoising_use_gpu = "OPENIMAGEDENOISE", True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.camera.data.clip_start, sc.camera.data.clip_end = .02, 200
    framing = {"card": CARD, "show": SHOW, "profile": PROFILE}
    place, target, lens = framing.get(a[-1], CAMERA)
    if hasattr(room, "CABIN"):
        sc.view_settings.exposure = EXPOSURE
    room.studio.aim((room.MID + place[0], *place[1:]), (room.MID + target[0], *target[1:]), lens)
    sc.camera.data.shift_x = 0 if a[-1] in framing else SHIFT
    bpy.context.view_layer.update()
    if "spin" in option:
        return spin(int(option["spin"]), out, range(int(option["spin"])) if len(a) < 7 or ":" not in a[6] and "," not in a[6] else todo)
    camera, rest = sc.camera, sc.camera.matrix_world.copy()
    middle = Matrix.Translation((room.MID, 0, 0))
    for i in todo:
        path = f"{out}/{i:03d}.png"
        if os.path.exists(path):
            continue
        camera.matrix_world = middle @ Matrix.Rotation(2 * math.pi * i / steps, 4, "Z") @ middle.inverted() @ rest
        sc.render.filepath = path + ".part.png"
        begin = time.time()
        bpy.ops.render.render(write_still=True)
        os.replace(path + ".part.png", path)
        print("TURN", i, f"{time.time() - begin:.1f}s", flush=True)


if __name__ == "__main__":
    main()
