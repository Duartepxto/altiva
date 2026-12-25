"""The atelier used for the GT3 RS pictures, set up for the Ferrari 296 GT3.

blender -b ferrari296gt3.blend -P cars/ferrari-296-gt3/code/atelier.py -- <out dir> <view,view|all> [samples] [width] [height]

Everything is built here by code; no pictures from outside. Same room as cars/porsche-911-gt3-rs/code/scenes.py."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio  # noqa: E402

MID = 1.21  # middle of the car along x
CHAMPAGNE, IVORY = (.80, .60, .36), (.86, .80, .70)
VIEWS = {  # position, target, focal length
    "atelier-front34": ((-5.5, 4.9, 1.25), (1.12, -.05, .62), 57),
    "atelier-front34-left": ((-5.3, -5.0, 1.35), (1.12, .05, .62), 56),
    "atelier-front": ((-8.2, .9, 1.05), (.2, 0, .62), 98),
    "atelier-side": ((MID, 11.9, 1.0), (MID, 0, .66), 76),
    "atelier-rear34": ((8.1, 5.0, 1.55), (1.35, 0, .62), 55),
    "atelier-rear34-left": ((8.1, -4.8, 1.55), (1.35, 0, .62), 55),
    "atelier-rear": ((10.6, .6, 1.15), (3.0, 0, .68), 96),
    "atelier-top": ((-3.9, 2.9, 5.0), (1.20, .02, .35), 42),
    "detail-headlight": ((-1.95, 1.75, 1.0), (-.35, .62, .62), 58),
    "detail-nose": ((-3.1, .85, .80), (-.80, .10, .42), 58),
    "detail-louvres": ((-1.15, 1.35, 1.75), (.05, .60, .72), 50),
    "detail-wheel": ((-.45, 3.1, .62), (.0, .90, .35), 74),
    "detail-front-flank": ((-.30, 2.6, 1.15), (.75, .85, .45), 46),
    "detail-side-intake": ((1.00, 2.7, 1.15), (2.02, .80, .66), 52),
    "detail-door": ((.75, 2.9, 1.25), (1.05, .60, .78), 48),
    "detail-wing": ((5.2, 1.95, 1.75), (3.10, .30, 1.05), 50),
    "detail-tail": ((5.55, 1.45, .92), (3.25, .25, .62), 50),
    "detail-diffuser": ((5.35, .95, .42), (3.20, .10, .32), 50),
    "detail-engine-cover": ((4.35, 1.10, 2.10), (2.35, .05, .85), 46),
}
CABIN = {
    "interior-cockpit": ((1.42, -.36, .93), (.60, -.36, .575), 19),
    "interior-steering": ((1.36, -.36, .87), (.80, -.36, .690), 32),
    "interior-display": ((.965, -.36, .885), (.60, -.36, .745), 32),
    "interior-switches": ((1.23, -.21, .86), (.93, -.10, .62), 34),
    "interior-passenger": ((1.42, .42, .98), (.60, -.18, .60), 19),
    "interior-seat": ((.62, -.02, .98), (1.45, -.36, .60), 24),
    "interior-harness": ((.84, -.36, 1.00), (1.50, -.36, .67), 24),
    "interior-pedals": ((.92, -.36, .52), (.42, -.33, .27), 25),
    "interior-door": ((1.13, .28, .96), (1.10, -.80, .52), 18),
    "interior-door-right": ((1.02, -.12, .98), (1.10, .80, .46), 18),
    "interior-electronics": ((.80, .42, .92), (1.42, .34, .24), 22),
    "interior-cage": ((.66, .30, .92), (1.60, -.06, .74), 17),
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
    for name, r0, r1, mat in (("inlay", 3.10, 3.125, gold), ("line", 3.17, 3.182, glow)):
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
    for rx, ry, z, t, mat in ((2.75, 1.75, 3.65, .075, soft), (2.90, 1.90, 3.70, .045, gold)):
        rod("Atelier_ring", [(MID + rx * math.cos(a), ry * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 120, endpoint=False)], t, mat, 14, True)
    for a in (45, 135, 225, 315):
        p = (MID + 2.90 * math.cos(math.radians(a)), 1.90 * math.sin(math.radians(a)))
        rod("Atelier_cable", [(*p, 3.7), (*p, H)], .004, gold, 6)
    warm, cool = (1., .86, .70), (.93, .96, 1.)
    area("Key", (-4.4, 5.4, 4.2), (.8, 0, .5), 4.6, 1.1, 330, (1., .97, .93), hidden=True)
    area("Side", (2.8, 7.2, 1.9), (MID, 0, .55), 8.0, .55, 150, cool, hidden=True)
    area("Nose", (-8.4, .6, 2.2), (-.6, 0, .5), 3.4, .8, 130, cool, hidden=True)
    area("Tail", (10.8, .8, 2.4), (3.1, 0, .7), 3.4, .8, 190, warm, hidden=True)
    area("Tail_low", (10.5, -1.2, .75), (3.2, 0, .55), 5.0, .30, 90, cool, hidden=True)
    area("Rim", (MID, -5.4, 4.0), (MID, 0, .9), 7.0, .35, 170, warm, hidden=True)
    for i, a in enumerate(range(-205, 155, 24)):  # light that climbs the fluted wall
        q = (MID + 11.9 * math.cos(math.radians(a)), 11.9 * math.sin(math.radians(a)))
        k = (MID + 12.5 * math.cos(math.radians(a)), 12.5 * math.sin(math.radians(a)))
        area(f"Wall_{i}", (*q, .12), (*k, 3.0), 2.4, .10, 36, (1., .72, .45), hidden=True)

LIGHTER = {"interior-pedals": 2.6, "interior-cage": 2.2, "interior-electronics": 2.0, "interior-door-right": 1.9, "interior-door": 1.9, "interior-harness": 1.8, "interior-seat": 1.8, "interior-passenger": 1.7, "interior-display": .7}  # stops, for the dark corners


def clear():
    """Takes the review hall away and leaves an empty collection for the new scene."""
    col = bpy.data.collections["Studio"]
    for o in list(col.objects):
        if o.type != "CAMERA":
            bpy.data.objects.remove(o)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out, names = os.path.abspath(a[0]), a[1]
    names = [*VIEWS, *CABIN] if names == "all" else names.split(",")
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
        sc.view_settings.exposure = LIGHTER.get(n, 1.22) if inside else .75
        bpy.data.objects["Key"].visible_glossy = "rear34" not in n and n not in ("detail-tail", "detail-wing", "detail-diffuser", "detail-engine-cover")
        for o in bpy.data.objects:  # its mirror image would cover the windscreen
            if o.name.startswith("Atelier_ring"):
                o.visible_glossy = o.visible_transmission = "rear" in n
        studio.aim(*(CABIN if inside else VIEWS)[n])
        sc.render.filepath = f"{out}/{n}.jpg"
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
