"""The atelier used for the GT3 RS pictures, set up for the BMW M2.

blender -b m2.blend -P cars/bmw-m2/code/atelier.py -- <out dir> <view,view|all|outside|inside> [samples] [width] [height]

Everything is built here by code; no pictures from outside. Same room as cars/porsche-911-gt3-rs/code/scenes.py."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio  # noqa: E402

MID = 2.29  # middle of the car along x
CHAMPAGNE, IVORY = (.80, .60, .36), (.86, .80, .70)
VIEWS = {  # position, target, focal length
    "atelier-front34": ((-4.3, 5.0, 1.20), (2.05, -.05, .66), 65),
    "atelier-front": ((-7.2, .9, 1.05), (1.0, 0, .68), 98),
    "atelier-side": ((MID, 11.6, 1.0), (MID, 0, .72), 79),
    "atelier-rear34": ((9.1, 4.8, 1.45), (2.55, 0, .68), 67),
    "atelier-rear34-left": ((9.1, -4.6, 1.55), (2.55, 0, .68), 67),
    "atelier-rear": ((11.8, .7, 1.18), (4.1, 0, .72), 98),
    "atelier-high": ((-3.6, 5.2, 3.0), (2.15, 0, .55), 62),
    "detail-nose": ((-2.3, 1.15, .85), (.35, .12, .52), 56),
    "detail-headlight": ((-1.25, 1.95, .98), (.42, .62, .66), 62),
    "detail-tail": ((6.5, 2.05, 1.22), (4.20, .42, .80), 54),
    "detail-exhaust": ((6.1, 1.05, .62), (4.50, .12, .42), 56),
    "detail-wheel": ((.05, 2.95, .66), (.845, .80, .345), 68),
    "detail-wheel-rear": ((4.75, 2.95, .66), (3.60, .82, .36), 66),
    "detail-mirror": ((.95, 2.35, 1.22), (1.95, .85, 1.00), 78),
    "detail-badge": ((5.40, .75, 1.10), (4.42, .38, .93), 80),
}
CABIN = {
    "interior-cockpit": ((2.52, 0, 1.17), (1.70, 0, .78), 17),
    "interior-driver": ((2.62, -.30, 1.14), (1.80, -.20, .84), 22),
    "interior-seats": ((1.98, -.02, 1.14), (2.9, 0, .74), 16),
    "interior-seat-side": ((1.82, .28, 1.12), (2.42, -.42, .72), 19),
    "interior-rear-seats": ((2.72, 0, 1.24), (3.5, 0, .66), 15),
    "interior-console": ((2.60, .10, 1.10), (2.08, 0, .62), 28),
    "interior-instruments": ((2.30, -.355, 1.075), (1.85, -.300, .935), 27),
    "interior-steering": ((2.52, -.34, 1.06), (2.05, -.370, .895), 33),
    "interior-stack": ((2.36, .02, .98), (1.90, .02, .80), 27),
    "interior-display": ((2.24, .06, 1.02), (1.86, .03, .935), 28),
    "interior-door": ((2.32, -.12, 1.10), (2.18, .80, .74), 20),
    "interior-door-grip": ((2.40, .28, .98), (2.09, .80, .76), 28),
    "interior-gear": ((2.50, -.06, .92), (2.12, .00, .660), 36),
    "interior-seat-badge": ((2.10, -.20, 1.16), (2.61, -.37, 1.06), 48),
    "interior-roof": ((2.75, .10, .95), (2.05, 0, 1.28), 18),
    "interior-rear-side": ((2.80, -.35, 1.10), (3.25, .70, .90), 17),
}


class Shader:
    """Small helper to build a material from nodes."""
    def __init__(self, name, color=(.5, .5, .5), rough=.6, metal=0., emit=0.):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = self.t.nodes["Principled BSDF"]
        self.put("Base Color", color)
        self.put("Roughness", rough)
        self.put("Metallic", metal)
        self.put("Emission Color", color)
        self.put("Emission Strength", emit)

    def put(self, socket, value):
        s = self.b.inputs[socket]
        if hasattr(value, "is_output"):
            self.t.links.new(value, s)
        else:
            s.default_value = (*value, 1) if isinstance(value, tuple) and len(value) == 3 and s.type == "RGBA" else value

    def node(self, kind, out=0, **inputs):
        n = self.t.nodes.new(kind)
        for k, v in list(inputs.items()):
            if hasattr(n, k) and not k[0].isupper():
                setattr(n, k, v)
                continue
            s = n.inputs[int(k[1:])] if k[0] == "_" else n.inputs[k.replace("_", " ")]
            if hasattr(v, "is_output"):
                self.t.links.new(v, s)
            else:
                s.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and s.type == "RGBA" else v
        return n.outputs[out]

    def where(self):
        return self.node("ShaderNodeNewGeometry")

    def noise(self, scale, detail=6., rough=.55, stretch=None):
        p = self.where()
        if stretch:
            p = self.node("ShaderNodeVectorMath", operation="MULTIPLY", _0=p, _1=stretch)
        return self.node("ShaderNodeTexNoise", Vector=p, Scale=scale, Detail=detail, Roughness=rough)

    def ramp(self, value, a, b, lo=0., hi=1.):
        return self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP", _0=value, _1=a, _2=b, _3=lo, _4=hi)

    def math(self, op, a, b=0.):
        return self.node("ShaderNodeMath", operation=op, _0=a, _1=b)

    def mix(self, f, a, b):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for s, v in ((n.inputs[0], f), (n.inputs[6], a), (n.inputs[7], b)):
            if hasattr(v, "is_output"):
                self.t.links.new(v, s)
            else:
                s.default_value = (*v, 1) if isinstance(v, tuple) else v
        return n.outputs[2]

    def bump(self, height, strength=.5, distance=.01):
        self.put("Normal", self.node("ShaderNodeBump", Strength=strength, Distance=distance, Height=height))

    def axis(self, i):
        return self.node("ShaderNodeSeparateXYZ", i, Vector=self.where())


def mesh(name, v, f, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f])
    me.materials.append(mat.m if isinstance(mat, Shader) else mat)
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.data.collections["Studio"].objects.link(o)
    return o


def rod(name, path, r, mat, sides=8, closed=False):
    path, v, f, u = [Vector(p) for p in path], [], [], None
    n = len(path)
    for i, p in enumerate(path):
        t = (path[(i + 1) % n if closed else min(i + 1, n - 1)] - path[i - 1 if closed else max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t) if u else t.cross(Vector((0, 0, 1)) if abs(t.z) < .95 else Vector((1, 0, 0)))).normalized()
        w = t.cross(u)
        v += [p + (u * math.cos(a) + w * math.sin(a)) * r for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        f += [(i * sides + j, i * sides + (j + 1) % sides, k * sides + (j + 1) % sides, k * sides + j) for j in range(sides)]
    return mesh(name, v, f, mat, True)


def area(name, loc, target, sx, sy, power, color=(1, 1, 1), shape="RECTANGLE", hidden=False):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = shape, sx, sy, power, color
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = o.visible_transmission = not hidden
    bpy.data.collections["Studio"].objects.link(o)
    return o


def atelier():
    """Near-black room with fluted walls, a lit champagne arch, a black stone floor and a ring of light above."""
    w = bpy.context.scene.world.node_tree.nodes["Background"].inputs
    w[0].default_value, w[1].default_value = (.60, .52, .44, 1), .035
    stone = Shader("Atelier_stone", (.012, .0115, .011), .16)
    vein = stone.noise(.55, 9, .62)
    line = stone.ramp(stone.math("ABSOLUTE", stone.math("SUBTRACT", vein, .5)), 0., .012, 1., 0.)
    stone.put("Base Color", stone.mix(stone.math("MULTIPLY", line, .35), stone.mix(stone.noise(2.2), (.0075, .0072, .0070), (.019, .0175, .016)), (.20, .155, .105)))
    stone.put("Roughness", stone.ramp(stone.noise(7.), .3, .7, .11, .21))
    s = 40
    mesh("Ground", [(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [(0, 1, 2, 3)], stone)
    gold = Shader("Atelier_champagne", CHAMPAGNE, .26, 1.)
    glow = Shader("Atelier_glow", (1., .74, .46), emit=9.)
    soft = Shader("Atelier_ring_light", (1., .93, .84), emit=13.)
    wall = Shader("Atelier_plaster", (.030, .0275, .025), .72)
    wall.bump(wall.noise(38.), .25, .004)
    # Round platform edge: a hairline of light and a brass inlay in the floor
    circle = lambda r, z, n=160: [(MID + r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for name, r0, r1, mat in (("inlay", 3.30, 3.325, gold), ("line", 3.37, 3.382, glow)):
        a, b = circle(r0, .0012), circle(r1, .0012)
        n = len(a)
        mesh(f"Atelier_{name}", a + b, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat)
    # Fluted wall that curves round the back of the room
    R, H, steps = 12.5, 7.0, 2740
    v = []
    for i in range(steps + 1):
        a = math.radians(-215 + 360 * i / steps)
        r = R + .055 * abs(math.sin(i * math.pi / 10))
        v += [(MID + r * math.cos(a), r * math.sin(a), z) for z in (0, H)]
    mesh("Atelier_wall", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(steps)], wall)
    # Freestanding arches behind the car: brass frame, a line of light behind it, warm plaster inside
    y, r, z0 = -6.6, 2.35, 1.95
    veil = Shader("Atelier_veil", (.085, .066, .046), .6)
    veil.put("Base Color", veil.mix(veil.ramp(veil.axis(2), 0., 4.3), (.21, .150, .094), (.026, .022, .019)))
    veil.bump(veil.noise(3., 4., .5, (6., 6., .4)), .3, .02)
    for k, (cx, cy) in enumerate(((MID - 6.0, y + .9), (MID, y), (MID + 6.0, y + .9))):
        turn = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians((-14, 0, 14)[k]), 4, "Z")
        curve = lambda rad, d: [(-rad, d, 0), *[(rad * math.cos(a), d, z0 + rad * math.sin(a)) for a in np.linspace(math.pi, 0, 64)], (rad, d, 0)]
        made = [rod("Atelier_arch_frame", curve(r, 0), .05, gold, 16), rod("Atelier_arch_light", curve(r + .10, -.10), .028, glow, 12)]
        pts = curve(r, -.25)
        made.append(mesh("Atelier_arch_back", pts, [tuple(range(len(pts)))], veil))
        for o in made:
            o.matrix_world = turn
    # Ring of light over the car
    for rx, ry, z, t, mat in ((2.95, 1.80, 3.65, .075, soft), (3.10, 1.95, 3.70, .045, gold)):
        rod("Atelier_ring", [(MID + rx * math.cos(a), ry * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 120, endpoint=False)], t, mat, 14, True)
    for a in (45, 135, 225, 315):
        p = (MID + 3.10 * math.cos(math.radians(a)), 1.95 * math.sin(math.radians(a)))
        rod("Atelier_cable", [(*p, 3.7), (*p, H)], .004, gold, 6)
    warm, cool = (1., .86, .70), (.93, .96, 1.)
    area("Key", (-3.4, 5.2, 4.2), (1.6, 0, .5), 4.6, 1.1, 330, (1., .97, .93), hidden=True)
    area("Side", (3.6, 7.2, 1.9), (MID, 0, .55), 8.0, .55, 150, cool, hidden=True)
    area("Nose", (-7.6, .6, 2.2), (.4, 0, .5), 3.4, .8, 130, cool, hidden=True)
    area("Tail", (12.0, .8, 2.4), (3.7, 0, .7), 3.4, .8, 190, warm, hidden=True)
    area("Tail_low", (11.7, -1.2, .75), (3.9, 0, .55), 5.0, .30, 90, cool, hidden=True)  # draws the shut lines of the boot lid and the bumper
    area("Rim", (MID, -5.4, 4.0), (MID, 0, .9), 7.0, .35, 170, warm, hidden=True)
    for i, a in enumerate(range(-205, 155, 24)):  # light that climbs the fluted wall
        q = (MID + 11.9 * math.cos(math.radians(a)), 11.9 * math.sin(math.radians(a)))
        k = (MID + 12.5 * math.cos(math.radians(a)), 12.5 * math.sin(math.radians(a)))
        area(f"Wall_{i}", (*q, .12), (*k, 3.0), 2.4, .10, 36, (1., .72, .45), hidden=True)

LIGHTER = {"detail-tread-plate": 2.0, "interior-roof": 2.9, "interior-rear-side": 1.9, "interior-door-grip": 1.8, "interior-gear": 1.6, "interior-door": 1.6}  # stops, for the dark corners


def clear():
    """Takes the review hall away and leaves an empty collection for the new scene."""
    col = bpy.data.collections["Studio"]
    for o in list(col.objects):
        if o.type != "CAMERA":
            bpy.data.objects.remove(o)


CS_CABIN = {  # the M2 CS: its seats stand higher, and it has parts of its own to show
    "interior-driver": ((2.46, -.13, 1.16), (1.80, -.25, .86), 20),
    "interior-seat-back": ((3.30, 0, 1.12), (2.0, 0, .84), 18),
    "interior-tray": ((2.95, .05, 1.20), (2.20, -.02, .60), 28),
    "interior-lid": ((2.30, .34, 1.06), (2.36, 0, .62), 34),
}

MP_VIEWS = {  # the M2 with M Performance parts
    "detail-wing": ((6.1, -2.7, 1.62), (4.15, -.05, 1.02), 58),
    "detail-front-corner": ((-1.55, -2.35, .72), (.42, -.60, .36), 52),
    "detail-strap": ((-1.05, 1.35, .62), (.10, .43, .43), 72),
    "detail-tread-plate": ((1.92, -1.72, 1.50), (2.20, -.745, .30), 62),  # taken without the door, which would cover it
    "detail-sill": ((2.0, -3.4, .70), (2.75, -.85, .36), 62),
}
MP_CABIN = {
    "interior-seat-back": ((3.28, 0, 1.15), (2.20, 0, .84), 18),
    "interior-lid": ((2.20, -.13, 1.13), (2.49, .005, .64), 30),
    "interior-trim": ((2.42, .02, 1.02), (1.90, .47, .80), 30),
}


DOOR = ("door_", "handle_bowl", "trim_door", "stripe_door", "tweeter", "window_return", "mirror_cap", "mirror_foot", "mirror_glass", "mirror_indicator", "mirror_rim", "mirror_sail", "mirror_shell", "mirror_wing", "airbag_tag")


def main():
    if bpy.data.objects.get("wing"):
        VIEWS.update(MP_VIEWS)
        CABIN.update(MP_CABIN)
    if bpy.data.objects.get("trim_tray"):
        CABIN.update(CS_CABIN)
    a = sys.argv[sys.argv.index("--") + 1:]
    out, names = os.path.abspath(a[0]), a[1]
    names = {"all": [*VIEWS, *CABIN], "outside": [*VIEWS], "inside": [*CABIN]}.get(names) or names.split(",")
    sc = bpy.context.scene
    clear()
    atelier()
    studio.gpu(sc)
    sc.render.use_persistent_data = True
    sc.cycles.samples = int(a[2]) if len(a) > 2 else 96
    sc.render.resolution_x, sc.render.resolution_y = (int(a[3]), int(a[4])) if len(a) > 4 else (1200, 675)
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.camera.data.clip_start, sc.camera.data.clip_end = .02, 200
    for n in names:
        inside = n in CABIN
        studio.cabin(inside)
        sc.view_settings.exposure = LIGHTER.get(n, 1.22) if inside else LIGHTER.get(n, .75)
        bpy.data.objects["Key"].visible_glossy = "rear34" not in n and n != "detail-tail"  # it would fill the rear window with white
        bpy.data.objects["Tail"].visible_glossy = not (bpy.data.objects.get("trim_tray") and n in ("detail-badge", "atelier-rear"))  # the tall lid of the CS would mirror it over the badges
        for o in bpy.data.objects:  # the driver's door is taken off for the picture of the tread plate
            if o.name.startswith(DOOR) and ("_L" in o.name or o.name == "door_mirror_knob"):
                o.hide_render = n == "detail-tread-plate"
        studio.aim(*(CABIN if inside else VIEWS)[n])
        sc.render.filepath = f"{out}/{n}.jpg"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
