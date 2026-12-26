"""Backgrounds for the finished car: our own studio, a beach at sunset and a race track.

blender -b car.blend -P cars/porsche-911-gt3-rs/code/scenes.py -- <atelier|beach|track> <view> <out.png> [samples] [width] [height]

Everything is built here by code; no pictures from outside."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio  # noqa: E402

MID = 2.29  # middle of the car along x
VIEWS = {
    "atelier": {"front34": ((-3.9, 4.6, 1.15), (2.10, -.05, .66), 50), "rear34": ((8.9, 4.5, 1.35), (2.65, 0, .70), 50), "side": ((MID, 11.5, 1.0), (MID, 0, .80), 68), "low": ((-3.6, 2.5, .50), (1.7, 0, .62), 42), "paint": ((-1.0, 2.9, 1.55), (.95, .62, .72), 62)},
    "beach": {"front34": ((-3.9, 4.9, 1.30), (2.25, -.1, .80), 44), "rear34": ((8.8, 4.7, 1.55), (2.75, 0, .80), 44), "side": ((MID, 11.0, 1.15), (MID, 0, .95), 60), "low": ((-3.4, 3.0, .55), (1.8, 0, .75), 38)},
    "track": {"front34": ((-3.9, 4.7, 1.10), (2.20, -.1, .74), 44), "rear34": ((8.8, 4.6, 1.45), (2.75, 0, .78), 44), "side": ((MID, 11.0, 1.05), (MID, 0, .90), 60), "low": ((-3.5, 2.7, .48), (1.7, 0, .68), 38), "paint": ((-1.0, 2.9, 1.55), (.95, .62, .72), 62)},
}
CHAMPAGNE, IVORY = (.80, .60, .36), (.86, .80, .70)


# ---------------------------------------------------------------- helpers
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


def grid(name, xs, ys, height, mat):
    x, y = np.meshgrid(xs, ys, indexing="ij")
    v = np.stack([x, y, height(x, y)], -1).reshape(-1, 3)
    n, m = len(xs), len(ys)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    return mesh(name, v, np.stack([a, a + m, a + m + 1, a + 1], 1), mat, True)


def box(name, lo, hi, mat):
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)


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


def words(name, body, loc, turn, size, mat, depth=.002, spacing=1.3):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude, c.space_character = body, size, "CENTER", "CENTER", depth, spacing
    c.materials.append(mat.m if isinstance(mat, Shader) else mat)
    o = bpy.data.objects.new(name, c)
    o.location, o.rotation_euler = loc, turn
    bpy.data.collections["Studio"].objects.link(o)
    return o


def area(name, loc, target, sx, sy, power, color=(1, 1, 1), shape="RECTANGLE", hidden=False):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = shape, sx, sy, power, color
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = not hidden
    bpy.data.collections["Studio"].objects.link(o)
    return o


def fbm(x, y, scale, octaves=5, seed=0):
    """Smooth random relief, about -1 to 1."""
    r, out, amp = np.random.default_rng(seed), 0, 1.
    for _ in range(octaves):
        for _ in range(4):
            a, p = r.uniform(0, 2 * math.pi, 2)
            out = out + amp * .5 * np.sin((x * math.cos(a) + y * math.sin(a)) / scale + p + 1.3 * np.sin((x * math.sin(a) - y * math.cos(a)) / scale * .7 + a))
        amp, scale = amp * .5, scale * .47
    return out / 1.6


def sky(elevation, azimuth, strength, sun=1., dust=1., size=.545, dusk=False):
    """Physical sky; azimuth is the direction of the sun, measured from +x towards +y.
    dusk paints the side away from the sun in the pink and violet of a clear evening."""
    t = bpy.context.scene.world.node_tree
    n = t.nodes.new("ShaderNodeTexSky")
    n.sky_type = "NISHITA"
    n.sun_elevation, n.sun_rotation, n.sun_intensity, n.dust_density, n.sun_size = math.radians(elevation), math.radians(90 - azimuth), sun, dust, math.radians(size)
    n.air_density, n.ozone_density = 1.2, 1.6
    color = n.outputs[0]
    if dusk:
        def node(kind, **kw):
            q = t.nodes.new(kind)
            for k, v in kw.items():
                setattr(q, k, v)
            return q
        way = node("ShaderNodeTexCoord").outputs["Generated"]
        dot = node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        t.links.new(way, dot.inputs[0])
        dot.inputs[1].default_value = (math.cos(math.radians(azimuth)), math.sin(math.radians(azimuth)), 0)
        away = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for i, v in enumerate((.93, .35), 1):
            away.inputs[i].default_value = v
        t.links.new(dot.outputs["Value"], away.inputs[0])
        part = node("ShaderNodeSeparateXYZ")
        t.links.new(way, part.inputs[0])
        band = node("ShaderNodeValToRGB")
        band.color_ramp.interpolation = "B_SPLINE"
        stops = ((0., (.42, .30, .36)), (.05, (.62, .37, .38)), (.14, (.66, .42, .42)), (.30, (.42, .37, .48)), (.60, (.20, .27, .42)), (1., (.11, .18, .32)))
        while len(band.color_ramp.elements) < len(stops):
            band.color_ramp.elements.new(.5)
        for e, (at, c) in zip(band.color_ramp.elements, stops):
            e.position, e.color = at, (*c, 1)
        t.links.new(part.outputs[2], band.inputs[0])
        gain = node("ShaderNodeVectorMath", operation="SCALE")
        gain.inputs["Scale"].default_value = .62 / strength
        t.links.new(band.outputs[0], gain.inputs[0])
        mix = node("ShaderNodeMix", data_type="RGBA")
        t.links.new(away.outputs[0], mix.inputs[0])
        t.links.new(color, mix.inputs[6])
        t.links.new(gain.outputs[0], mix.inputs[7])
        color = mix.outputs[2]
    t.links.new(color, t.nodes["Background"].inputs[0])
    t.nodes["Background"].inputs[1].default_value = strength


# ---------------------------------------------------------------- studio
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
    for name, r0, r1, mat in (("inlay", 3.36, 3.385, gold), ("line", 3.43, 3.442, glow)):
        a, b = circle(r0, .0012), circle(r1, .0012)
        n = len(a)
        mesh(f"Atelier_{name}", a + b, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat)
    # Fluted wall that curves round the back of the room
    R, H, steps = 12.5, 7.0, 1900
    v = []
    for i in range(steps + 1):
        a = math.radians(-215 + 250 * i / steps)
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
    area("Key", (-3.4, 5.2, 4.2), (1.6, 0, .5), 4.6, 1.1, 330, (1., .97, .93), hidden=True)
    area("Side", (3.6, 7.2, 1.9), (MID, 0, .55), 8.0, .55, 150, cool, hidden=True)
    area("Nose", (-7.2, .6, 2.2), (.4, 0, .5), 3.4, .8, 130, cool, hidden=True)
    area("Tail", (11.3, .8, 2.4), (4.3, 0, .7), 3.4, .8, 150, warm, hidden=True)
    area("Rim", (MID, -5.4, 4.0), (MID, 0, .9), 7.0, .35, 170, warm, hidden=True)
    for i, a in enumerate(range(-205, 40, 24)):  # light that climbs the fluted wall
        q = (MID + 11.9 * math.cos(math.radians(a)), 11.9 * math.sin(math.radians(a)))
        k = (MID + 12.5 * math.cos(math.radians(a)), 12.5 * math.sin(math.radians(a)))
        area(f"Wall_{i}", (*q, .12), (*k, 3.0), 2.4, .10, 36, (1., .72, .45), hidden=True)


# ---------------------------------------------------------------- beach
def beach():
    """Wet and dry sand, the sea with breaking waves, headlands and a red suspension bridge, minutes before sunset."""
    sky(3.4, -31, .16, .30, 1.3, 1.3, True)
    shore = lambda x: -10.5 + .9 * np.sin(x / 9.) + .5 * np.sin(x / 3.7 + 1.)
    r = np.random.default_rng(4)

    def sand(x, y):
        z = np.where(y < -4, (y + 4) * .055, 0) - .0016 * np.maximum(0, -y - 8) ** 2
        z = z + np.clip((y - 6) / 14, 0, 1) ** 2 * (1.0 + .45 * fbm(x, y, 3.2, 3, 7))
        dry = np.clip((y + 7.5) / 3, 0, 1)
        d = np.sin(7.6 * (x * .22 + y) + 1.6 * fbm(x, y, 1.1, 3, 3)) * np.clip(.55 + .6 * fbm(x, y, 2.3, 2, 5), 0, 1)
        z = z + dry * (.0060 * d + .0030 * np.sin(58 * (x * .22 + y) + 5 * fbm(x, y, .9, 3, 13)) * np.clip(.35 + .8 * fbm(x, y, 1.6, 2, 15), 0, 1) + .012 * fbm(x, y, .75, 4, 1))
        for s in (-1, 1):  # tyre tracks behind the car, raised at their sides
            e = np.abs(y - s * .79 - .05 * np.sin(np.maximum(x - 4.5, 0) / 4))
            k = np.clip((x - .98) / .10, 0, 1)
            z = z + k * (-.020 * np.clip((.170 - e) / .02, 0, 1) + .010 * np.exp(-((e - .20) / .025) ** 2))
            z = z + k * .0035 * np.sign(np.sin(x * 60 + 9 * e)) * np.clip((.150 - e) / .02, 0, 1)
        flat = np.exp(-(np.maximum(np.abs(y) - .95, 0) / .25) ** 2) * np.clip((x + .5) / .5, 0, 1) * np.clip((5.0 - x) / .4, 0, 1)
        return z * (1 - .4 * flat) + .012
    grains = Shader("Beach_sand", rough=.9)
    y = grains.axis(1)
    edge = grains.math("ADD", y, grains.math("MULTIPLY", grains.noise(.35, 3.), 5.))
    wet = grains.ramp(edge, -7.6, -5.0, 1., 0.)
    tone = grains.mix(grains.noise(3.5, 10., .68), (.30, .205, .125), (.47, .345, .225))
    tone = grains.mix(grains.ramp(grains.noise(900., 2.), .35, .65), tone, grains.mix(.5, tone, (.62, .50, .37)))
    grains.put("Base Color", grains.mix(wet, tone, (.085, .058, .038)))
    grains.put("Roughness", grains.ramp(wet, 0., 1., .92, .10))
    grains.bump(grains.math("MULTIPLY", grains.noise(260., 5., .75), grains.math("SUBTRACT", 1., wet)), .9, .006)
    near = np.concatenate([np.linspace(-9, -1.2, 130, endpoint=False), np.linspace(-1.2, 9.5, 640, endpoint=False), np.linspace(9.5, 18, 130)])
    ys = np.concatenate([np.linspace(-19, -3.2, 160, endpoint=False), np.linspace(-3.2, 5.5, 520, endpoint=False), np.linspace(5.5, 22, 130)])
    grid("Ground", near, ys, sand, grains)
    low = lambda x, y: sand(x, y) - .004
    grid("Beach_far_a", np.linspace(-160, -8.99, 260), np.linspace(-19, 40, 130), low, grains)
    grid("Beach_far_b", np.linspace(17.99, 170, 260), np.linspace(-19, 40, 130), low, grains)
    # Sea: long swell that steepens towards the shore, small chop on top
    level = -.52

    def swell(x, y):
        d = np.maximum(shore(x) - y, 0)  # distance to the shore
        near_ = np.exp(-((d - 9) / 8) ** 2)
        p = d * .62 - .5 * np.sin(x / 7.) - .8 * fbm(x, y, 14., 2, 9)
        crest = (.5 + .5 * np.sin(p)) ** 3.5
        calm = np.clip(d / 3.5, 0, 1)
        return level + calm * (.34 * near_ * crest + .085 * fbm(x, y, 2.6, 4, 2) + .16 * fbm(x * .35, y, 9., 2, 8) * np.clip(d / 40, 0, 1)) + .02 * (1 - calm)
    water = Shader("Beach_sea", (.010, .030, .036), .07)
    water.put("IOR", 1.33)
    ripple = water.math("ADD", water.noise(1.7, 5., .6, (.45, 1., 1.)), water.math("MULTIPLY", water.noise(7., 4.), .35))
    water.bump(ripple, .55, .16)
    # Foam: attribute from the mesh broken up by noise
    foam_at = water.node("ShaderNodeAttribute", 2, attribute_name="foam")
    lace = water.math("ADD", foam_at, water.math("MULTIPLY", water.math("SUBTRACT", water.noise(5.5, 9., .68), .5), 1.5))
    foam = water.ramp(lace, .42, .62)
    water.put("Base Color", water.mix(foam, water.mix(water.ramp(water.axis(1), -30., -10.), (.006, .022, .030), (.030, .070, .066)), (.78, .74, .70)))
    water.put("Roughness", water.ramp(foam, 0., 1., .06, .85))
    d = np.concatenate([np.linspace(0, 40, 420, endpoint=False), 40 + np.geomspace(1, 3200, 170)])
    xs = np.concatenate([-np.geomspace(2600, 60, 60, endpoint=False), np.linspace(-60, 64, 430, endpoint=False), np.geomspace(64, 2600, 60)])
    sea = grid("Beach_sea", xs, (-8.6 - d)[::-1], swell, water)
    co = np.array([p.co for p in sea.data.vertices])
    dd = shore(co[:, 0]) - co[:, 1]
    p = dd * .62 - .5 * np.sin(co[:, 0] / 7.) - .8 * fbm(co[:, 0], co[:, 1], 14., 2, 9)
    front = (.5 + .5 * np.sin(p - .55)) ** 5 * np.exp(-((dd - 8) / 8) ** 2)
    value = np.clip(.95 * front + 1.1 * np.exp(-(np.maximum(dd, 0) / 1.3) ** 2) + .30 * np.exp(-((dd - 4) / 4) ** 2), 0, 1)
    sea.data.attributes.new("foam", "FLOAT", "POINT").data.foreach_set("value", value.astype(np.float32))
    # Headlands fade into the haze with distance
    def ridge(name, x0, x1, y, depth, top, color, seed):
        m = Shader(name, color, 1.)
        m.put("Emission Color", tuple(c * 1.0 for c in color))
        m.put("Emission Strength", .35)
        k = lambda x: np.clip((x - x0) / (x1 - x0), 0, 1)
        h = lambda x, yy: level - 2 + top * np.sin(math.pi * k(x)) ** .55 * np.clip(1 - np.abs(yy - y) / depth, 0, 1) ** .8 * (.72 + .34 * fbm(x, yy, (x1 - x0) / 9, 6, seed))
        grid(name, np.linspace(x0, x1, 260), np.linspace(y - depth, y + depth, 60), h, m)
    ridge("Beach_head_far", 700, 2350, -2500, 420, 230, (.35, .22, .20), 11)
    ridge("Beach_head_near", 60, 860, -1330, 250, 135, (.17, .105, .095), 12)
    ridge("Beach_head_left", -2600, -420, -1900, 380, 150, (.33, .21, .20), 13)
    bridge(Shader("Beach_bridge", (.40, .085, .040), .7), level)
    for i in range(46):  # pebbles and shells
        x, yy = r.uniform(-6, 12), r.uniform(-9, 5)
        if -1.0 < x < 5.6 and abs(yy) < 1.6:
            continue
        s = r.uniform(.006, .022)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=s, location=(x, yy, float(sand(np.array(x), np.array(yy))) + s * .25))
        o = bpy.context.object
        o.scale, o.name = (1, r.uniform(.6, .95), .55), "Beach_pebble"
        o.data.materials.append(PEBBLE.setdefault("m", Shader("Beach_pebble", (.13, .10, .085), .7).m))
        for c in list(o.users_collection):
            c.objects.unlink(o)
        bpy.data.collections["Studio"].objects.link(o)
    # Big soft light on the camera side, like a reflector on a real shoot
    area("Bounce", (-1.8, 9.5, 5.2), (1.8, 0, .6), 9.0, 3.2, 640, (1., .84, .72), hidden=True)
    area("Line", (1.6, 6.6, 1.9), (MID, 0, .6), 9.0, .22, 150, (1., .88, .76), hidden=True)
    area("Bounce_tail", (10.5, 6.0, 3.6), (3.6, 0, .6), 5.0, 2.2, 240, (.80, .86, 1.), hidden=True)


PEBBLE = {}


def bridge(paint, level):
    """Suspension bridge across the bay, 1.3 km away."""
    a, b = Vector((690, -1240, 0)), Vector((1700, -420, 0))
    along = (b - a).normalized()
    side = Vector((-along.y, along.x, 0))
    span, deck = (b - a).length, 44.
    towers = (span * .22, span * .78)
    at = lambda s, w, z: a + along * s + side * w + Vector((0, 0, z))
    for t in towers:
        for w in (-8, 8):
            for z0, z1, h in ((level - 4, 80, 5.2), (80, 125, 4.4), (125, 158, 3.6)):
                v = [at(t + i * h, w + j * h * .6, z) for z in (z0, z1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                mesh("Beach_bridge_leg", v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], paint)
        for z in (62, 88, 112, 134, 153):
            v = [at(t + i * 3, w, z + k) for k in (-4, 4) for i, w in ((-1, -8), (1, -8), (1, 8), (-1, 8))]
            mesh("Beach_bridge_brace", v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], paint)

    def cable(s):
        t0, t1 = towers
        if s < t0:
            return deck + (158 - deck) * (s / t0) ** 1.5
        if s > t1:
            return deck + (158 - deck) * ((span - s) / (span - t1)) ** 1.5
        return deck + 4 + (154 - deck) * ((2 * (s - t0) / (t1 - t0) - 1) ** 2)
    for w in (-8, 8):
        rod("Beach_bridge_cable", [at(s, w, cable(s)) for s in np.linspace(0, span, 90)], 1.0, paint, 6)
        for s in np.linspace(12, span - 12, 84):
            if cable(s) > deck + 3:
                rod("Beach_bridge_hanger", [at(s, w, deck), at(s, w, cable(s))], .28, paint, 4)
    v = [at(s, w, z) for s in (-260, span + 260) for w, z in ((-9, deck - 6), (9, deck - 6), (9, deck), (-9, deck))]
    mesh("Beach_bridge_deck", v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], paint)


# ---------------------------------------------------------------- track
def track():
    """Main straight of a circuit in low evening sun: asphalt, kerb, barrier, fence, grandstand and trees."""
    sky(14., 82, .13, .75, 1.2, .8)
    road = Shader("Track_asphalt", rough=.8)
    stone_ = road.ramp(road.node("ShaderNodeTexVoronoi", 0, Vector=road.where(), Scale=150.), .10, .55)
    base = road.mix(road.noise(.5, 8.), (.026, .026, .028), (.050, .050, .052))
    base = road.mix(stone_, road.mix(.5, base, (.17, .165, .16)), base)
    lane = road.noise(1.1, 5., .6, (.05, 2.6, 1.))
    rubber = road.math("MULTIPLY", road.ramp(lane, .50, .66), road.ramp(road.math("ABSOLUTE", road.axis(1)), 3.4, 1.2, 0., .85))
    road.put("Base Color", road.mix(rubber, base, (.010, .010, .011)))
    road.put("Roughness", road.ramp(road.noise(.8), .3, .7, .55, .78))
    road.bump(road.math("ADD", stone_, road.math("MULTIPLY", road.noise(60.), .8)), .55, .0035)
    white, red = Shader("Track_white", (.72, .72, .70), .6), Shader("Track_red", (.50, .018, .014), .55)
    for m, c in ((white, (.72, .72, .70)), (red, (.50, .018, .014))):  # worn paint with tyre marks
        m.put("Base Color", m.mix(m.ramp(m.noise(3.2, 9., .7, (.3, 1.6, 1.)), .54, .72), c, tuple(q * .22 for q in c)))
        m.bump(m.noise(120.), .3, .002)
    grass_ground = Shader("Track_grass", (.045, .075, .018), .95)
    grass_ground.put("Base Color", grass_ground.mix(grass_ground.noise(1.2, 8.), (.022, .042, .009), (.085, .105, .030)))
    grass_ground.bump(grass_ground.noise(160., 5.), 1., .03)
    steel = Shader("Track_steel", (.42, .43, .44), .42, .9)
    steel.put("Roughness", steel.ramp(steel.noise(6.), .3, .7, .32, .60))
    L0, L1 = -170., 190.
    mesh("Ground", [(L0, -4.6, 0), (L1, -4.6, 0), (L1, 13, 0), (L0, 13, 0)], [(0, 1, 2, 3)], road)
    mesh("Track_line", [(L0, -4.42, .0015), (L1, -4.42, .0015), (L1, -4.27, .0015), (L0, -4.27, .0015)], [(0, 1, 2, 3)], white)
    # Grid slots painted on the straight
    for i in range(-6, 9):
        x, y = MID - 3.1 + i * 8., (0, -3.05)[i % 2] if i else 0
        if i:
            for q in ((x, y - 1.25, x + .12, y + 1.25), (x, y - 1.25, x + .9, y - 1.13), (x, y + 1.13, x + .9, y + 1.25)):
                mesh("Track_slot", [(q[0], q[1], .0015), (q[2], q[1], .0015), (q[2], q[3], .0015), (q[0], q[3], .0015)], [(0, 1, 2, 3)], white)
    # Kerb: ramped blocks with alternate paint
    prof = [(-4.60, .0), (-4.72, .022), (-4.95, .040), (-5.35, .060), (-5.52, .062), (-5.56, -.01)]
    for i in range(120):
        x0 = -70 + i * 1.25
        v = [(x, y, z) for x in (x0, x0 + 1.245) for y, z in prof]
        n = len(prof)
        mesh("Track_kerb", v, [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)] + [tuple(range(n)), tuple(range(n, 2 * n))], (white, red)[i % 2])
    verge = lambda x, y: -.012 + .035 * fbm(x, y, 1.6, 3, 5) - .02
    grid("Track_verge", np.linspace(L0, L1, 700), np.linspace(-15.4, -5.5, 60), verge, grass_ground)
    blades(verge)
    # Triple steel barrier with posts, then the debris fence
    y = -15.4
    wave = [(0, 0), (.03, .02), (.045, .06), (.02, .10), (0, .125), (0, .155), (.02, .18), (.045, .22), (.03, .26), (0, .28)]
    for k in range(3):
        v = [(x, y + a, .16 + k * .30 + b) for x in (L0, L1) for a, b in wave]
        n = len(wave)
        mesh("Track_barrier", v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], steel, True)
    wire = Shader("Track_wire", (.22, .22, .23), .5, .8)
    for i in range(90):
        x = L0 + i * 4.
        box("Track_post", (x - .05, y - .16, 0), (x + .05, y - .02, 1.08), steel)
        rod("Track_fence_post", [(x, y - .7, 0), (x, y - .7, 3.3), (x, y - .25, 3.9)], .04, steel, 6)
    for z in np.linspace(.9, 3.3, 9):
        rod("Track_fence_wire", [(L0, y - .7, z), (L1, y - .7, z)], .009, wire, 4)
    for i in range(int((95 + 50) / .28)):
        rod("Track_fence_upright", [(-50 + i * .28, y - .7, .9), (-50 + i * .28, y - .7, 3.3)], .0045, wire, 3)
    # Boards with our own name
    dark, ivory = Shader("Track_board", (.012, .012, .013), .45), Shader("Track_board_text", IVORY, .5)
    gold = Shader("Track_board_line", CHAMPAGNE, .35, .8)
    for i in range(-3, 6):
        x = MID + 1. + i * 12.
        box("Track_board", (x - 5.4, y - .02, 1.12), (x + 5.4, y + .04, 1.98), dark)
        box("Track_board_line", (x - 5.4, y + .04, 1.17), (x + 5.4, y + .046, 1.19), gold)
        words("Track_board_text", ("ALTIVA", "GARAGEM 3D")[i % 2], (x, y + .05, 1.58), (math.pi / 2, 0, math.pi), .50, ivory, .003, 1.45)
    grandstand(MID + 22, -27)
    trees()
    area("Fill", (-1.5, 10.0, 5.6), (1.9, 0, .6), 9.0, 3.4, 260, (1., .95, .88), hidden=True)
    area("Fill_tail", (11.0, 6.5, 3.8), (3.8, 0, .6), 5.0, 2.4, 160, (.84, .90, 1.), hidden=True)


def blades(ground):
    """Tufts of grass near the kerb."""
    r = np.random.default_rng(8)
    n = 52000
    x, y = r.uniform(-24, 34, n), -5.62 - 9.6 * r.random(n) ** 1.5
    a, h, lean = r.uniform(0, 2 * math.pi, n), r.uniform(.035, .10, n), r.uniform(.01, .05, n)
    w = .0035
    z = ground(x, y)
    v = np.stack([np.stack([x - w * np.cos(a), y - w * np.sin(a), z], 1), np.stack([x + w * np.cos(a), y + w * np.sin(a), z], 1), np.stack([x - lean * np.sin(a), y + lean * np.cos(a), z + h], 1)], 1).reshape(-1, 3)
    m = Shader("Track_blades", (.075, .115, .025), .7)
    m.put("Base Color", m.mix(m.noise(3., 6.), (.040, .075, .014), (.17, .165, .050)))
    mesh("Track_blades", v, np.arange(3 * n).reshape(-1, 3), m)


def grandstand(x0, y0):
    concrete, seat, roof = Shader("Stand_concrete", (.23, .225, .215), .85), [Shader(f"Stand_seat_{i}", c, .6) for i, c in enumerate(((.035, .034, .034), CHAMPAGNE, (.55, .52, .46)))], Shader("Stand_roof", (.05, .05, .053), .5)
    concrete.put("Base Color", concrete.mix(concrete.noise(.7, 8.), (.15, .147, .14), (.30, .295, .28)))
    wide, rows = 78., 14
    r = np.random.default_rng(3)
    cubes = [[], [], []]
    for k in range(rows):
        y, z = y0 - k * .85, 1.7 + k * .48
        box("Stand_step", (x0 - wide / 2, y - .85, 0), (x0 + wide / 2, y, z), concrete)
        for i in range(int(wide / .58)):
            x = x0 - wide / 2 + .3 + i * .58
            if i % 22 < 2:
                continue
            c = int(r.choice(3, p=(.72, .10, .18)))
            for lo, hi in (((x, y - .62, z + .36), (x + .44, y - .22, z + .41)), ((x, y - .66, z + .38), (x + .44, y - .61, z + .76))):
                n = len(cubes[c]) * 0 + sum(len(q[0]) for q in cubes[c])
                v = [(a, b, d) for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for d in (lo[2], hi[2])]
                cubes[c].append((v, [tuple(n + j for j in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]))
    for c, items in enumerate(cubes):
        mesh(f"Stand_seats_{c}", [p for v, _ in items for p in v], [q for _, f in items for q in f], seat[c])
    back = y0 - rows * .85
    mesh("Stand_roof", [(x0 - wide / 2 - 1, y0 + 1.5, 11.6), (x0 + wide / 2 + 1, y0 + 1.5, 11.6), (x0 + wide / 2 + 1, back - .6, 13.0), (x0 - wide / 2 - 1, back - .6, 13.0), (x0 - wide / 2 - 1, y0 + 1.5, 11.95), (x0 + wide / 2 + 1, y0 + 1.5, 11.95), (x0 + wide / 2 + 1, back - .6, 13.5), (x0 - wide / 2 - 1, back - .6, 13.5)],
         [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], roof)
    box("Stand_back", (x0 - wide / 2, back - .3, 0), (x0 + wide / 2, back, 13.0), concrete)
    for i in range(8):
        x = x0 - wide / 2 + i * wide / 7
        rod("Stand_column", [(x, back + .4, 8), (x, back + .4, 13)], .18, roof, 10)
        rod("Stand_beam", [(x, back + .4, 9.2), (x, y0 + 1.0, 11.6)], .10, roof, 8)


def trees():
    """Belt of trees behind the fence and hills in the haze."""
    r = np.random.default_rng(6)
    leaf = Shader("Track_leaves", (.030, .050, .014), .9)
    leaf.put("Base Color", leaf.mix(leaf.noise(.45, 7.), (.012, .024, .006), (.070, .085, .022)))
    card = np.array([(-.5, 0, -.5), (.5, 0, -.5), (.62, .12, .4), (-.4, .1, .55)])
    centres, sizes = [], []
    for _ in range(150):
        x, y, h = r.uniform(-150, 175), r.uniform(-75, -48), r.uniform(7, 14)
        rod("Track_trunk", [(x, y, -.2), (x + r.normal(0, .2), y, h * .55)], h * .014, leaf, 6)
        for _ in range(11):
            q = np.array((x, y, h * .64)) + r.normal(0, 1, 3) * (h * .13, h * .13, h * .16)
            n = 170
            d = r.normal(0, 1, (n, 3))
            d /= np.linalg.norm(d, axis=1)[:, None]
            centres.append(q + d * (h * r.uniform(.11, .20)) * r.uniform(.72, 1.05, (n, 1)))
            sizes.append(np.full(n, h * .030) * r.uniform(.6, 1.4, n))
    c, k = np.concatenate(centres), np.concatenate(sizes)
    n = len(c)
    u, w = r.normal(0, 1, (n, 3)), r.normal(0, 1, (n, 3))
    u /= np.linalg.norm(u, axis=1)[:, None]
    w -= u * (u * w).sum(1)[:, None]
    w /= np.linalg.norm(w, axis=1)[:, None]
    v = c[:, None] + (card[None, :, :1] * u[:, None] + card[None, :, 2:] * w[:, None] + card[None, :, 1:2] * np.cross(u, w)[:, None]) * k[:, None, None]
    mesh("Track_trees", v.reshape(-1, 3), np.arange(4 * n).reshape(-1, 4), leaf)
    field = Shader("Track_field", (.05, .07, .022), 1.)
    grid("Track_field", np.linspace(-600, 700, 40), np.linspace(-500, -15.3, 30), lambda x, y: 0 * x - .05, field)
    for k, (y, top, c) in enumerate(((-420, 46, (.10, .125, .11)), (-900, 105, (.20, .225, .235)))):
        m = Shader(f"Track_hill_{k}", c, 1.)
        grid(f"Track_hill_{k}", np.linspace(-1500, 1600, 240), np.linspace(y - 160, y + 160, 24), lambda x, yy: top * np.clip(1 - np.abs(yy - y) / 160, 0, 1) * (.75 + .30 * fbm(x, yy, 210, 5, 20 + k)), m)


# ---------------------------------------------------------------- run
def clear():
    """Takes the review hall away and leaves an empty collection for the new scene."""
    col = bpy.data.collections["Studio"]
    for o in list(col.objects):
        if o.type != "CAMERA":
            bpy.data.objects.remove(o)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    kind, view, out = a[:3]
    sc = bpy.context.scene
    clear()
    {"atelier": atelier, "beach": beach, "track": track}[kind]()
    sc.camera.data.clip_end = 9000
    studio.gpu(sc)
    sc.cycles.samples = int(a[3]) if len(a) > 3 else 64
    sc.render.resolution_x, sc.render.resolution_y = (int(a[4]), int(a[5])) if len(a) > 5 else (1200, 675)
    sc.view_settings.look = "AgX - Medium High Contrast"
    for name in view.split(","):
        studio.aim(*VIEWS[kind][name])
        sc.render.filepath = os.path.abspath(out.replace("{view}", name))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
