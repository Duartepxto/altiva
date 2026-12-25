"""Builds the whole S2000 CR: blender -b --factory-startup -P build.py -- <out.blend> [exterior | renders dir] [views]"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio
from kit import *  # noqa: F403
from kit import MATS, MASTER
from looks import coordinates, materials
from surface import ARCH_F, ARCH_R, FRONT_AXLE, REAR_AXLE
from wheels import wheels

LIFT = .012  # the photographed car sat this much lower; everything is modelled in its frame and raised at the end


def on_front(y, z, h=0.):
    p = surf((-1, y, z), (1, 0, 0))
    return Vector(((p.x if p else .1) + h, y, z))


def on_rear(y, z, h=0.):
    p = surf((6, y, z), (-1, 0, 0))
    return Vector(((p.x if p else 4.0) + h, y, z))


def on_top(x, y, h=0.):
    return lift((x, y, top_z(x, y)), h) if h else Vector((x, y, top_z(x, y)))


def on_side(x, z, h=0.):
    p = Vector((x, side_y(x, z), z))
    return lift(p, h) if h else p


def both(name, v, f, mat, col, angle=40):
    return [add(f"{name}_{nm}", [tuple(p) for p in v] if s > 0 else flip(v), f, mat, col, angle) for s, nm in SIDES]


def skin(rows, closed=True, caps=False):
    """Vertices and faces of a loft, for parts that exist on both sides."""
    n, v = len(rows[0]), [p for r in rows for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    return v, f + ([tuple(range(n)), tuple(range(len(v) - n, len(v)))] if caps else [])


def ease(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)


def swap(poly):
    return [(b, a) for a, b in poly]


def side_of(p, s):
    return Vector((p[0], s * p[1], p[2]))


def pair_sheet(name, outer, holes, lay, mat, col, step):
    for s, nm in SIDES:
        sheet(f"{name}_{nm}", outer, holes, lambda a, b, s=s: side_of(lay(a, b), s), mat, col, step)


class Slant:
    """Drawing plane that looks along any direction d. Used where the skin turns two ways, as on the lamps."""
    def __init__(self, d, reach=.16):
        self.d, self.reach = Vector(d).normalized(), reach
        self.r = Vector((-self.d.y, self.d.x, 0)).normalized()
        self.u = self.d.cross(self.r)

    def uv(self, p):
        p = Vector(p)
        return p.dot(self.r), p.dot(self.u)

    def at(self, a, b, h=0.):
        o = self.r * a + self.u * b
        p = surf(o + self.d * 7, -self.d)
        return (p or o) + self.d * h

    def solid(self, poly):
        near = min(self.at(*p).dot(self.d) for p in poly) - self.reach

        def make(g):
            q = outset(poly, g) if g else poly
            k = len(q)
            v = [self.r * a + self.u * b + self.d * h for h in (near, near + 2) for a, b in q]
            return v, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
        return make


def smooth_poly(pts, n=5):
    """Closed curve through 2D points."""
    return [tuple(p) for p in loop([(*p, 0) for p in pts], n)] if len(pts[0]) == 3 else [(p[0], p[1]) for p in loop([(*p, 0) for p in pts], n)]


# ---------------------------------------------------------------- outlines, traced in the photographs (see medidas/)
# Side view (x, z)
GLASS = [(1.812, .8585), (2.056, .870), (2.303, .8845), (2.535, .900), (2.684, .909), (2.698, 1.006), (2.697, 1.095), (2.655, 1.150), (2.569, 1.164), (2.397, 1.165), (2.147, 1.149), (2.080, 1.118), (1.992, 1.032), (1.905, .950)]
FRAME = [(1.760, .8485), (2.056, .861), (2.303, .8755), (2.535, .891), (2.757, .9035), (2.763, 1.030), (2.738, 1.126), (2.678, 1.174), (2.560, 1.185), (2.390, 1.185), (2.140, 1.168), (2.066, 1.134), (1.975, 1.046), (1.885, .962)]
DOOR = [(1.741, .846), (1.690, .775), (1.645, .704), (1.631, .580), (1.640, .393), (1.668, .264), (1.700, .262), (2.267, .278), (2.623, .293), (2.650, .305), (2.717, .443), (2.765, .598), (2.790, .721), (2.791, .814), (2.764, .904), (2.74, .96), (1.80, .92)]
HANDLE = [(2.688, .804), (2.551, .790), (2.508, .768), (2.503, .742), (2.516, .722), (2.560, .717), (2.675, .718), (2.695, .745), (2.697, .785)]
# Plan view (x, y)
BONNET = [(.184, 0), (.186, .20), (.193, .345), (.214, .394), (.237, .418), (.318, .442), (.475, .488), (.770, .537), (1.133, .591), (1.462, .638), (1.552, .649), (1.527, .50), (1.503, .30), (1.490, 0)]
SCREEN = [(1.553, 0), (1.565, .22), (1.602, .42), (1.655, .565), (1.716, .664), (1.807, .650), (1.915, .614), (2.004, .580), (2.070, .551), (2.108, .508), (2.093, .40), (2.052, .224), (2.034, 0)]
REAR_GLASS = [(2.846, 0), (2.842, .30), (2.832, .44), (2.857, .52), (2.898, .578), (2.957, .627), (3.030, .688), (3.095, .7225), (3.135, .7205), (3.284, .625), (3.358, .478), (3.385, .25), (3.392, 0)]
LID = [(3.512, 0), (3.500, .25), (3.468, .43), (3.418, .570), (3.435, .5895), (3.570, .576), (3.730, .549), (3.856, .5165), (3.921, .496), (3.944, .486), (4.25, .486), (4.25, 0)]
# Front view (z, y), rear view (z, y)
MOUTH = [(.401, 0), (.401, .440), (.396, .492), (.381, .512), (.341, .513), (.291, .503), (.246, .480), (.212, .441), (.193, .395), (.189, .30), (.186, 0)]
WELL = [(.10, .552), (.240, .552), (.300, .538), (.340, .515), (.365, .480), (.377, .438), (.369, .391), (.332, .357), (.262, .347), (.10, .347)]
PLATE = [(.595, .160), (.582, .194), (.560, .2035), (.460, .2035), (.420, .192), (.406, .158)]
LENS = [(.086, .427, .514), (.095, .4205, .522), (.130, .4255, .5435), (.169, .441, .5735), (.213, .471, .6035), (.266, .510, .6265), (.322, .559, .6445), (.377, .615, .660), (.427, .668, .670), (.464, .718, .672), (.463, .743, .662), (.420, .753, .636), (.363, .752, .600),
        (.332, .7425, .580), (.304, .722, .556), (.279, .694, .537), (.238, .636, .5275), (.186, .565, .520), (.138, .497, .514), (.104, .450, .5115)]
TAIL = [(3.700, .703, .814), (3.712, .692, .824), (3.745, .681, .828), (3.810, .645, .8295), (3.885, .588, .8295), (3.945, .4835, .8205), (3.970, .4240, .8035), (3.987, .3905, .772), (4.000, .3685, .730), (4.011, .3570, .688), (4.013, .3600, .676),
        (4.000, .4700, .672), (3.955, .6000, .669), (3.880, .6880, .665), (3.830, .7120, .667), (3.795, .7210, .688), (3.752, .7225, .735), (3.710, .7150, .786)]
HEAD, REAR = Slant((-.62, .52, .59)), Slant((.72, .66, .22))


def arch(a):
    x, z, r = a
    return [(x + r * c, z + r * d) for c, d in ring(120, 1)]


def body():
    b = Body()
    for a in (ARCH_F, ARCH_R):
        b.cut(arch(a), "y", .50, 1.3, both=True)
    b.cut(rounded(sym(MOUTH), [0, .1, .02, .02, .06, .05, .05, .05, .05, .1, 0, .1, .05, .05, .05, .05, .06, .02, .02, .1], 5), "x", -.3, .45)
    b.cut(rounded(WELL, [0, .1, .06, .06, .06, .05, .04, .04, .1, 0], 5), "x", 3.6, 5, both=True)
    front(b)
    glasshouse(b)
    sides(b)
    rear(b)
    done = b.finish()
    underside()
    return done


def underside():
    """The floor of the car is black: every painted face that lies below the lower edge of the body."""
    low = lambda x: float(np.interp(x, (1.4, 2.7, 3.1, 3.6, 3.8, 4.0, 4.10), (.1575, .1615, .163, .184, .216, .252, .272)))
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == MATS["paint"]:
            faces = [p.index for p in o.data.polygons if .50 < p.center.x + o.location.x < 4.10 and p.center.z + o.location.z < low(p.center.x + o.location.x)]
            if faces:
                o.data.materials.append(MATS["black_satin"])
                for i in faces:
                    o.data.polygons[i].material_index = len(o.data.materials) - 1


# ---------------------------------------------------------------- front
def front(b):
    lamp = [HEAD.uv(p) for p in LENS]
    lamp = smooth_poly(lamp, 5)
    b.cut(None, None, 0, 0, "headlight_lens", "lens", "Lights", both=True, solid=HEAD.solid(lamp), gap=.0015, thick=.0030)
    bonnet = rounded(sym(BONNET), [0, .1, .06, .04, .04, .1, .1, .1, .1, .1, .012, .1, .1, 0] + [.1, .1, .012, .1, .1, .1, .1, .1, .04, .04, .06, .1], 5)
    b.cut(bonnet, "z", .50, 1.2, "bonnet", "paint", "Body", gap=.0019)
    tow = [(.4385 + a, .3705 + c) for a, c in rounded([(-.0185, -.0185), (.0185, -.0185), (.0185, .0185), (-.0185, .0185)], .004, 4)]
    b.cut(tow, "x", -.2, .3, "tow_cover", "paint", "Body", both=True, gap=.0005, thick=.006)
    # The bumper ends at a joint from the bonnet corner to the lamp and from the lamp back to the wheel arch
    b.cut(rounded([(-.1, -.1), (.60, -.1), (.60, .5630), (.470, .5630), (.335, .5665), (.300, .590), (.262, .612), (.2335, .6205), (.2315, .90), (-.1, .90)], .004, 4), "y", -1.2, 1.2, "front_bumper", "paint", "Body", gap=.0012)
    headlight(lamp)
    mouth()
    air_dam()
    c = on_front(0, .5560)
    n = (lift(c, .01) - c).normalized()
    up = Vector((0, 1, 0)).cross(n)
    up = up if up.z > 0 else -up
    honda("badge_front", lambda u, v, h: lift(c + Vector((0, u, 0)) + up * v, h + .0002), .082, .066)
    for i, y in enumerate((-.021, .021)):  # screw holes of the front plate
        revolve(f"plate_hole{i + 1}", on_front(y, .447, -.0006), (-1, 0, 0), [(.0045, -.001), (.0045, .0012), (.0030, .0014), (.0001, .0012)], "black_satin", "Trim", 20)
    for s, nm in SIDES:  # washer jets
        q, t = on_top(1.272, s * .251), (on_top(1.30, s * .251) - on_top(1.25, s * .251)).normalized()
        z = Vector((0, 1, 0)).cross(t)
        z = z if z.z > 0 else -z
        rows = [[q + t * a + Vector((0, 1, 0)) * w * x + z * (h * max(0, y) - .001) for x, y in ring(20, 1)] for a, w, h in ((-.0110, .0045, .0040), (-.009, .0062, .0085), (-.002, .0066, .0090), (.006, .0050, .0055), (.0110, .0010, .0005))]
        loft(f"washer_jet_{nm}", rows, "black_satin", "Body", True, True)


def honda(name, lay, w, h, frame=True):
    """The Honda H, traced from a close-up: legs that lean inwards and widen towards a low, thin bridge, in a rounded frame."""
    k = lambda pts: [(x * w, y * h) for x, y in pts]
    t = .0046 * h / .070
    if frame:
        at = lambda q: rounded(k([(-.445 * q[0], -.5 * q[1]), (.445 * q[0], -.5 * q[1]), (.5 * q[0], .5 * q[1]), (-.5 * q[0], .5 * q[1])]), [r * h * q[2] for r in (.24, .24, .20, .20)], 9)
        outer, inner = at((1, 1, 1)), at((.868, .850, .80))
        mix = lambda a: [((1 - a) * p[0] + a * q[0], (1 - a) * p[1] + a * q[1]) for p, q in zip(outer, inner)]
        loft(f"{name}_frame", [[lay(*p, hh) for p in mix(a)] for a, hh in ((0, -.002), (0, t * .35), (.12, t * .75), (.35, t), (.65, t), (.88, t * .75), (1, t * .35), (1, -.002))], "chrome", "Trim", True, angle=50)
    valley = [(.285, .432), (.225, .215), (.170, .035), (.140, -.035), (.100, -.075), (.050, -.090), (0, -.093)]
    arch_ = [(0, -.180), (.050, -.184), (.088, -.200), (.112, -.235), (.132, -.300), (.162, -.432)]
    top = [(p.x, p.y) for p in curve([(*c, 0) for c in valley], 4)]
    low = [(p.x, p.y) for p in curve([(*c, 0) for c in arch_], 4)]
    right = top[::-1] + [(.376, .432), (.330, 0), (.285, -.432)] + low[::-1]
    letter = resample(k(right[:-1] + [(-x, y) for x, y in right[::-1][:-1]]), .0022 * h / .070)
    g = .0030 * h / .070
    loft(f"{name}_h_edge", [[lay(*p, q) for p in outset(letter, -e)] for e, q in ((0, -.001), (0, t * .45), (g * .12, t * .72), (g * .45, t * .90), (g, t * .95))], "chrome", "Trim", True, angle=50)
    sheet(f"{name}_h", outset(letter, -g), [], lambda u, v: lay(u, v, t * .95), "chrome", "Trim", .004 * h / .07)


def pod(name, c, look, r, prof, mat, sides=56, caps=False, angle=35, col="Lights", stretch=1.):
    """Round lamp part on both sides: prof lists (share of the radius, distance along the axis)."""
    w = Vector(look).normalized()
    a = Vector((-w.y, w.x, 0)).normalized()
    e = w.cross(a)
    rows = [[Vector(c) + (a * x + e * y * stretch) * r * q + w * d for x, y in ring(sides, 1)] for q, d in prof]
    return both(name, *skin(rows, True, caps), mat, col, angle)


def cells(name, c, look, r, depth, rings, seg, mat, relief=.0016, hole=.0, stretch=1., angle=4, col="Lights"):
    """Faceted bowl: every cell is a small mirror with its own tilt."""
    w = Vector(look).normalized()
    a = Vector((-w.y, w.x, 0)).normalized()
    e = w.cross(a)
    rnd, v, f = np.random.default_rng(len(name) * 7 + seg), [], []
    pos = lambda q, t: Vector(c) + (a * math.cos(t) + e * math.sin(t) * stretch) * r * q - w * depth * (1 - q * q)
    qs = np.linspace(max(hole, .02), 1, rings + 1)
    for i in range(rings):
        for k in range(seg):
            t0, t1 = 2 * math.pi * (k + .5 * (i % 2)) / seg, 2 * math.pi * (k + 1 + .5 * (i % 2)) / seg
            n, j = len(v), rnd.uniform(-relief, relief, 4)
            v += [pos(q, t) + w * d for (q, t), d in zip(((qs[i], t0), (qs[i], t1), (qs[i + 1], t1), (qs[i + 1], t0)), j)] + [pos((qs[i] + qs[i + 1]) / 2, (t0 + t1) / 2) + w * relief * (1 if (i + k) % 2 else -1)]
            f += [(n + m, n + (m + 1) % 4, n + 4) for m in range(4)]
    return both(name, v, f, mat, col, angle)


def headlight(rim):
    """Clear lens over a dark tray: faceted main beam, xenon projector in a wide chrome ring, amber strip, indicator bowl and a small round lamp above."""
    pts = resample(rim, .010)
    ring_ = lambda g, d: [HEAD.at(*p, -d) for p in outset(pts, g)]
    both("headlight_gasket", *skin([ring_(.0014, .0008), ring_(.0004, .0040), ring_(-.0035, .0044), ring_(-.0045, .0140)]), "black", "Lights", 60)
    cu = HEAD.uv(sum((Vector(p) for p in LENS), Vector()) / len(LENS))
    foot = lambda x: float(np.interp(x, (.08, .25, .31, .37, .42, .47), (.5035, .5080, .5150, .5330, .5600, .6000)))  # tray floor, along the lower edge of the lens
    under = lambda q: Vector((.022, -.050, 0)) * max(0., min(1., ((q.x - .086) * .6103 - (q.y - .427) * .7922) / .030))  # room beneath the wing on the inner side
    drop = lambda k, t: [Vector((q.x, q.y, min(q.z - .008, q.z + (foot(q.x) - q.z) * t))) + under(q) * min(1, t * 2) for q in (HEAD.at(cu[0] + (p[0] - cu[0]) * k, cu[1] + (p[1] - cu[1]) * k) for p in outset(pts, -.0050))]
    rows = [ring_(-.0040, .0050), ring_(-.0065, .0100), drop(.985, .30), drop(.975, .70), drop(.965, 1)]
    both("headlight_housing", *skin(rows), "lamp_dusk", "Lights", 60)
    fl = rows[-1]
    mid = sum(fl, Vector()) / len(fl)
    both("headlight_floor", fl + [mid - Vector((0, 0, .004))], [(j, (j + 1) % len(fl), len(fl)) for j in range(len(fl))], "lamp_dusk", "Lights", 60)
    look = Vector((-.955, .245, .16)).normalized()
    # Main beam
    m = Vector((.246, .5060, .5570))
    cells("headlight_main", m, look, .0465, .030, 4, 14, "reflector", .0016, .22, .84)
    pod("headlight_main_rim", m, look, .0465, ((1.0, -.034), (1.0, .0004), (.975, .0014), (.955, 0)), "chrome", stretch=.84)
    pod("headlight_main_bulb", m - look * .030, look, .0105, ((1, -.002), (1, .016), (.86, .0215), (.5, .0235), (.01, .024)), "chrome", 28)
    # Projector: polished sleeve, dark throat, glass ball
    p = Vector((.304, .6030, .5635))
    pod("headlight_shroud", p, look, .0400, ((1.0, -.040), (1.0, -.0020), (.985, .0010), (.95, .0022), (.905, .0010), (.88, -.0030), (.845, -.0100), (.835, -.012), (.835, -.009), (.805, -.0080), (.775, -.0100), (.765, -.026)), "chrome", 72, angle=30)
    pod("headlight_ring", p, look, .0400, ((.77, -.0245), (.74, -.0200), (.715, -.0200), (.70, -.0260)), "lamp_dark", 72)
    pod("headlight_projector", p - look * .026, look, .0400, [(.715 * math.sin(q), .021 * math.cos(q)) for q in np.linspace(math.pi / 2, .02, 12)], "lens_core", 72, True, 60)
    # Amber strip between projector and indicator
    for s, nm in SIDES:
        rows = []
        for t in np.linspace(0, 1, 26):
            z = .520 + .088 * t
            y, x = .6530 + .0040 * math.sin(math.pi * t), .327 + .050 * t
            w = .0135 * (.72 + .28 * math.sin(math.pi * min(1, .15 + t)))
            rib = .0012 * (int(t * 25) % 2)
            rows.append([Vector((x + dx, s * (y + dy * w), z)) for dy, dx in ((-1, .010), (-1, .002), (-.8, -.0008 - rib), (0, -.0020 - rib), (.8, -.0008 - rib), (1, .002), (1, .010))])
        loft(f"headlight_reflector_amber_{nm}", rows, "indicator", "Lights", True, True, 25)
    # Indicator: amber bowl, bulb in front; round lamp with a dome above
    i = Vector((.3900, .7000, .5830))
    li = Vector((-.90, .38, .18)).normalized()
    pod("indicator_front", i, li, .0300, [(1.0, -.024), (1.0, 0), (.96, .0020), (.90, -.0010), (.80, -.0080), (.55, -.0165), (.25, -.0205), (.01, -.0215)], "indicator", 56)
    cells("indicator_front_cells", i - li * .0015, li, .0265, .0190, 4, 20, "indicator", .0008, .2)
    pod("indicator_front_bulb", i - li * .012, li, .0085, ((1, -.008), (1, .004), (.8, .0095), (.45, .0120), (.01, .0125)), "lens_amber", 28, False, 60)
    t = Vector((.4080, .6620, .6240))
    pod("headlight_marker", t, li, .0165, ((1, -.020), (1, 0), (.95, .0014), (.88, 0), (.84, -.006)), "chrome", 44)
    pod("headlight_marker_lens", t, li, .0165, ((.86, -.0045), (.78, .0005), (.55, .0040), (.25, .0054), (.01, .0056)), "lens_clear", 44, False, 60)
    # Satin shelf that ties the lamps together
    top = [(.150, .447, .5190), (.190, .500, .5195), (.240, .560, .5200), (.290, .620, .5215), (.330, .672, .5270), (.365, .710, .5400)]
    path = curve([Vector(q) for q in top], 6)
    both("headlight_shelf", *skin([[q + Vector((a, b_, h)) for a, b_, h in ((-.004, .002, .004), (.020, -.012, .006), (.070, -.035, .002), (.075, -.036, -.020))] for q in path], False), "lamp_satin", "Lights", 40)


def mouth():
    """Wide lower mouth: painted return, side ducts with ribbed inserts behind curved fins, black bars, radiator deep inside."""
    line = rounded(sym(MOUTH), [0, .1, .02, .02, .06, .05, .05, .05, .05, .1, 0, .1, .05, .05, .05, .05, .06, .02, .02, .1], 5)
    pts = resample(line, .010)
    edge = [on_front(y, z) for z, y in pts]
    cz, inner = .297, lambda k: [Vector((p.x, p.y * k, .297 + (p.z - .297) * k)) for p in edge]
    push = lambda q, d: [p + Vector((d, 0, 0)) for p in q]
    deep = lambda k, x: [Vector((max(x, p.x + .045), p.y * k, .297 + (p.z - .297) * k)) for p in edge]
    loft("mouth_lip", [edge, push(inner(.9985), .0012), push(inner(.990), .0050), push(inner(.982), .014), push(inner(.975), .034)], "paint", "Aero", True, angle=60)
    loft("mouth_duct", [push(inner(.975), .034), deep(.955, .16), deep(.93, .345)], "black_satin", "Aero", True, angle=60)
    back = deep(.93, .345)
    add("mouth_back", back + [Vector((.345, 0, .297))], [(j, (j + 1) % len(back), len(back)) for j in range(len(back))], "black", "Aero", 60)
    fx = lambda y, z: on_front(min(y, .48), min(max(z, .215), .392)).x
    # Curved fin between the centre and the duct, with a foot that sweeps outwards
    rows = []
    for t in np.linspace(0, 1, 26):
        z = .404 - .203 * t
        y = .4030 - .010 * t - .040 * t ** 3
        x = fx(y, z) + .020 + .010 * t
        rows.append([Vector((x + d, y + o, z)) for d, o in ((0, -.0035), (.0015, -.0052), (.095, -.030), (.095, -.024), (.0015, .0050), (0, .0035))])
    both("mouth_fin", *skin(rows, True, True), "trim", "Aero", 40)
    rows = []
    for t in np.linspace(0, 1, 26):
        y = .3560 + .1300 * t
        z = .2080 + .012 * t + .052 * t ** 2.6
        x = fx(y, z) + .024 + .016 * (1 - t)
        rows.append([Vector((x + d, y, z + o)) for d, o in ((.0, -.0020), (0, .0020), (.006, .0045), (.070, .0100), (.070, -.0060), (.006, -.0040))])
    both("mouth_shelf", *skin(rows, True, True), "paint", "Aero", 40)
    v, f = [], []  # ribbed insert on the outer wall of the duct
    zs = np.arange(.262, .388, .0052)
    for i, z in enumerate(zs):
        n, yo = len(v), float(np.interp(z, (.246, .291, .341, .381, .396), (.470, .493, .503, .502, .485)))
        for d in np.linspace(.030, .120, 7):
            y = yo - .006 - .22 * d
            x = fx(.47, z) + d
            v += [Vector((x, y, z - .0026)), Vector((x, y - .0042, z - .0012)), Vector((x, y - .0042, z + .0012)), Vector((x, y, z + .0026))]
        f += [(n + 4 * j + k, n + 4 * j + k + 1, n + 4 * j + k + 5, n + 4 * j + k + 4) for j in range(6) for k in range(3)] + [(n, n + 1, n + 2, n + 3)]
    both("mouth_ribs", v, f, "black_satin", "Aero", 30)
    # Bars: one long blade, short uprights above and below it, and a cross panel
    bar = lambda name, y0, y1, z, h, d0, d1, mat="black_satin": loft(name, [[Vector((fx(abs(y), z) + a, y, z + b_)) for a, b_ in ((d0, -h / 2), (d0 - .0015, 0), (d0, h / 2), (d1, h / 2 + .002), (d1, -h / 2 - .002))] for y in np.linspace(y0, y1, 40)], mat, "Aero", True, True, 40)
    bar("grille_bar", -.396, .396, .3165, .0060, .040, .092)
    bar("grille_lower", -.372, .372, .2440, .0050, .060, .110)
    for i, y in enumerate((-.245, -.085, .085, .245)):
        x = fx(abs(y), .32)
        slab(f"grille_upright{i + 1}", [(x + .046, .188), (x + .050, .188), (x + .094, .200), (x + .094, .398), (x + .046, .398)], "y", y - .0045, y + .0045, "black_satin", "Aero", .001)
    v, f = [], []
    for z in np.arange(.196, .400, .0052):
        n = len(v)
        v += [(.300, -.385, z), (.300, .385, z), (.308, .385, z + .0012), (.308, -.385, z + .0012), (.300, -.385, z + .0011), (.300, .385, z + .0011)]
        f += [(n, n + 1, n + 2, n + 3), (n, n + 1, n + 5, n + 4)]
    add("radiator_fins", v, f, "steel", "Aero")
    for s, nm in SIDES:
        slab(f"radiator_tank_{nm}", [(.292, s * .385 - .012), (.330, s * .385 - .012), (.330, s * .385 + .012), (.292, s * .385 + .012)], "z", .19, .398, "black_satin", "Aero", .002)


# Edges of the CR air dam from the wheel arch to the centre line, triangulated from two photographs: x, y, z
DAM_TOP = [(.4600, .862, .4460), (.4080, .8480, .4300), (.3550, .8260, .4140), (.3100, .8000, .3950), (.2600, .7710, .3740), (.2190, .7380, .3500), (.1800, .7050, .3260), (.1480, .6720, .3040), (.1180, .6400, .2830), (.0920, .6030, .2620), (.0720, .5640, .2440), (.0570, .5210, .2290), (.0430, .4600, .2120), (.0290, .3700, .1990), (.0170, .2400, .1930), (.0110, .1100, .1915), (.0100, 0, .1910)]
DAM_FOLD = [(.4600, .8680, .4380), (.3880, .8570, .4030), (.3380, .8450, .3540), (.2890, .8290, .3060), (.2320, .8060, .2650), (.1790, .7730, .2430), (.1260, .7200, .2240), (.0980, .6780, .2150), (.0710, .6280, .2060), (.0490, .5780, .1980), (.0290, .5190, .1900), (.0150, .4600, .1840), (.0050, .3900, .1780), (-.0020, .2900, .1710), (-.0050, .1800, .1660), (-.0060, .0850, .1640), (-.0060, 0, .1635)]
DAM_LOW = [(.4440, .8640, .2100), (.3800, .8570, .2110), (.3300, .8460, .2115), (.2850, .8290, .2120), (.2400, .8060, .2110), (.1900, .7690, .2080), (.1350, .7170, .2030), (.1050, .6780, .1990), (.0780, .6300, .1930), (.0560, .5800, .1850), (.0350, .5210, .1760), (.0200, .4620, .1680), (.0090, .3920, .1600), (.0010, .2910, .1510), (-.0030, .1800, .1450), (-.0040, .0850, .1430), (-.0040, 0, .1425)]
DAM_LIP = [(.4440, .8570, .1460), (.3800, .8510, .1470), (.3300, .8400, .1480), (.2850, .8230, .1490), (.2400, .8000, .1490), (.1900, .7620, .1480), (.1350, .7080, .1460), (.1050, .6680, .1440), (.0780, .6190, .1410), (.0560, .5680, .1370), (.0360, .5090, .1320), (.0220, .4500, .1270), (.0120, .3800, .1220), (.0050, .2800, .1170), (.0010, .1750, .1140), (0, .0830, .1130), (0, 0, .1125)]


def air_dam():
    """Front spoiler of the CR: a scooped blade in body colour that rises towards the wheels, over a black undertray lip."""
    fine = [curve([Vector(p) for p in q], 8) for q in (DAM_TOP, DAM_FOLD, DAM_LOW, DAM_LIP)]
    half = []
    for a, f_, l_, k in zip(*fine):
        run = (a - f_).length
        n = Vector((-(1.05 - .55 * ease((a.x - .10) / .30)), .75 * ease(a.y / .5), 0)).normalized()
        dip = lambda t, h: a.lerp(f_, t) - n * run * h  # hollow between the two edges
        half.append([a + Vector((.012, -.012, .003)), a + Vector((.002, -.003, .0008)), a, dip(.12, .020), dip(.30, .070), dip(.50, .095), dip(.70, .080), dip(.86, .040), dip(.96, .008), f_, f_.lerp(l_, .06) - n * .0004, f_.lerp(l_, .5) - n * .0010, l_, l_ - n * .012 + Vector((0, 0, .001))])
    rows = half + [[side_of(p, -1) for p in r] for r in half[::-1][1:]]
    loft("air_dam", rows, "paint", "Aero", False, False, 32)
    lip = []
    for l_, k, a in zip(fine[2], fine[3], fine[0]):
        n = Vector((-1.0, .55 * ease(l_.y / .5), 0)).normalized()
        q = l_ - n * .0045
        back = Vector((max(.46, k.x + .05), k.y * .93, k.z + .004))
        lip.append([q + Vector((0, 0, .012)), q, q.lerp(k, .5), k + Vector((0, 0, .003)), k - n * .003, back])
    rows = lip + [[side_of(p, -1) for p in r] for r in lip[::-1][1:]]
    loft("front_lip", rows, "lip", "Aero", False, False, 40)
    for s, nm in SIDES:  # closes both parts towards the wheel
        r = half[0]
        inside = [Vector((p.x, .60, p.z)) for p in r]
        loft(f"air_dam_end_{nm}", [[side_of(p, s) for p in q] for q in (r, inside)], "black_satin", "Aero")
        r = lip[0]
        loft(f"front_lip_end_{nm}", [[side_of(p, s) for p in q] for q in (r, [Vector((p.x, .60, p.z)) for p in r])], "black_satin", "Aero")


# ---------------------------------------------------------------- glass, hardtop
def band(name, rim, lay, stops, mat="frit"):
    """Black print along the edge of a pane; stops are distances from the edge, positive outwards."""
    r = resample(rim, .012)
    nrm = [Vector((q[0] - p[0], q[1] - p[1])).normalized() for p, q in zip(outset(r, 0), outset(r, -1e-3))]
    rows = [[lay(p[0] + n.x * (w(*p, n) if callable(w) else w), p[1] + n.y * (w(*p, n) if callable(w) else w)) for p, n in zip(r, nrm)] for w in stops]
    return loft(name, rows, mat, "Glass", True, angle=60)


def glasshouse(b):
    screen = rounded(sym(SCREEN), [0, .1, .1, .1, .018, .1, .1, .1, .05, .05, .1, .1, 0] + [.1, .1, .05, .05, .1, .1, .1, .018, .1, .1, .1], 5)
    b.cut(screen, "z", .70, 1.5, "windscreen", "glass", "Glass", thick=.0050)
    b.cut(outset(screen, .0095), "z", .70, 1.5, "windscreen_trim", "black_satin", "Glass", gap=.0006, thick=.005)
    cowl = sym([(1.470, 0), (1.48, .30), (1.51, .52), (1.554, .652), (1.640, .672), (1.712, .678), (1.735, .66), (1.62, .30), (1.61, 0)])
    b.cut(rounded(cowl, .006, 3), "z", .70, 1.2, "cowl", "black_satin", "Body", gap=.0008, thick=.004)
    bpy.data.objects["cowl"].location.z = -.006
    under = lambda x, y: lift((x, y, top_z(x, y)), -.0066)
    foot = lambda x, y: x - (1.553 + .163 * (min(1, abs(y) / .664)) ** 2.3)  # distance from the lower edge
    low = lambda x, y, n: ease((.06 - foot(x, y)) / .05) * ease((abs(n.x) - .40) / .45) * (1 - .75 * ease((abs(y) - .38) / .24))  # broad in the middle of the lower edge, slim at the corners
    band("windscreen_band", screen, under, (-.012, 0, lambda x, y, n: .010 + .034 * low(x, y, n) + .010 * ease((x - 2.0) / .04), lambda x, y, n: .022 + .062 * low(x, y, n) + .018 * ease((x - 2.0) / .04)))
    v, f = [], []  # dots that fade the print out behind the mirror
    for i in range(7):
        for y in np.arange(-.10, .10, .0044) + .0022 * (i % 2):
            x = 2.034 + .062 * (abs(y) / .4) ** 2 - .042 - .0040 * i
            c, n = under(x, y), len(v)
            v += [c + Vector((.0016 * (1 - i / 9) * a, .0016 * (1 - i / 9) * e, .0016 * (1 - i / 9) * a * .45)) for a, e in ring(6, 1)]
            f.append(tuple(range(n, n + 6)))
    add("windscreen_dots", v, f, "frit", "Glass")
    glass = rounded(GLASS, [.010, .3, .3, .3, .010, .2, .05, .05, .1, .3, .08, .1, .3, .3], 6)
    b.cut(glass, "y", .3, 1.2, "door_glass", "glass", "Glass", both=True, gap=.0006, thick=.0045)
    b.cut(rounded(FRAME, [.006, .3, .3, .3, .008, .2, .08, .06, .1, .3, .08, .1, .3, .3], 5), "y", .3, 1.2, "door_frame", "seal", "Trim", both=True, gap=.0010, thick=.010)
    rg = rounded(sym(REAR_GLASS), [0, .1, .05, .05, .1, .1, .05, .012, .012, .1, .1, .1, 0] + [.1, .1, .1, .012, .012, .05, .1, .1, .05, .05, .1], 5)
    b.cut(rg, "z", .80, 1.4, "rear_window", "glass_rear", "Glass", thick=.0050)
    b.cut(outset(rg, .0085), "z", .80, 1.4, "rear_window_trim", "seal", "Glass", gap=.0006, thick=.007)
    # Aluminium hardtop: everything above the deck, behind the windscreen frame
    top = [(2.118, 1.4), (2.122, 1.215), (2.140, 1.185), (2.158, 1.160), (2.40, 1.05), (2.700, .9035), (2.763, .9045), (3.110, .9205), (3.200, .9330), (3.300, .9460), (3.415, .9640), (3.50, 1.4)]
    b.cut(top, "y", -1.2, 1.2, "hardtop", "paint", "Body", gap=.0016)
    edge = lambda x, y: ease((x - 3.05) / .25)
    band("rear_window_band", rg, under, (-.010, 0, lambda x, y, n: .024 + .020 * edge(x, y), lambda x, y, n: .046 + .046 * edge(x, y)))
    for i in range(15):  # heating wires
        x = 2.905 + .0245 * i
        w = float(np.interp(x, (2.84, 2.90, 2.96, 3.03, 3.10, 3.26), (.40, .53, .575, .625, .650, .570)))
        pts = [under(x + .012 * (1 - (y / w) ** 2), y) for y in np.linspace(-w, w, 40)]
        v = [q for p in pts for q in (p - Vector((.0004, 0, .0003)), p + Vector((.0004, 0, -.0003)))]
        add(f"rear_window_wire{i + 1}", v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(39)], "wire", "Glass")
    # Rubber skirt under the rear edge of the hardtop
    line = [(3.110, .7255), (3.150, .7205), (3.220, .676), (3.296, .626), (3.340, .555), (3.372, .478), (3.392, .36), (3.400, .25), (3.406, .12), (3.407, 0)]
    path = curve([Vector((*p, 0)) for p in line], 6)
    path = path + [Vector((p.x, -p.y, 0)) for p in path[::-1][1:]]
    rows = []
    for i, p in enumerate(path):
        t = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        n = Vector((-t.y, t.x, 0)).normalized()
        n = n if n.x > 0 else -n
        q = lambda d: on_top(p.x + n.x * d, p.y + n.y * d)
        rows.append([q(-.010) + Vector((0, 0, .001)), q(-.003) + Vector((0, 0, .0045)), q(.004) + Vector((0, 0, .0040)), q(.012) + Vector((0, 0, .0008))])
    loft("hardtop_seal", rows, "seal", "Trim", angle=50)


# ---------------------------------------------------------------- sides
def sides(b):
    bowl = rounded(HANDLE, [.020, .1, .03, .03, .03, .1, .030, .03, .02], 6)
    b.cut(bowl, "y", .5, 1.2, both=True)
    recess("handle_bowl", [on_side(x, z) for x, z in resample(bowl, .006)], (0, -1, 0), .034, "paint", "black_satin", .82, True, soft=.004)
    marker = [(1.2675 + x * .0350, .6135 + z * .0165) for x, z in ((math.copysign(abs(c) ** .62, c), math.copysign(abs(d) ** .72, d)) for c, d in ring(48, 1))]
    b.cut(marker, "y", .5, 1.2, "indicator_side", "lens", "Lights", both=True, gap=.0006, thick=.0025)
    both("indicator_side_housing", *skin([[on_side(x, z, h) for x, z in outset(marker, g)] for g, h in ((.0008, -.0022), (-.001, -.007), (-.012, -.009), (-.0155, -.009))]), "reflector", "Lights", 30)
    pair_sheet("indicator_side_back", outset(marker, -.0100), [], lambda x, z: on_side(x, z, -.0088), "reflector", "Lights", .004)
    both("indicator_side_dome", *skin([[on_side(x, z, h) for x, z in outset(marker, g)] for g, h in ((-.0002, -.0004), (-.0006, .0030), (-.0025, .0050), (-.0080, .0060))]), "lens", "Lights", 50)
    pair_sheet("indicator_side_front", outset(marker, -.0080), [], lambda x, z: on_side(x, z, .0060), "lens", "Lights", .004)
    bulb = on_side(1.2675, .6135, -.0035)
    both("indicator_side_bulb", *skin([[bulb + Vector((.013 * c, .0040 * d, .0050 * e)) for d, e in ring(16, r)] for c, r in ((-1, .3), (-.8, .9), (0, 1), (.8, .9), (1, .3))], True, True), "indicator", "Lights", 60)
    door = rounded(DOOR, [.008, .1, .1, .2, .2, .03, .02, .3, .02, .06, .3, .2, .1, .05, .01, .01, .01], 5)
    b.cut(door, "y", .5, 1.2, "door", "paint", "Body", both=True, gap=.0018, origin=(1.66, .80, .5))
    door_handle(bowl)
    seam("sill_joint_front", [on_side(x, z) for x, z in ((1.668, .262), (1.672, .230), (1.678, .195), (1.683, .1640))], "decal", "Body", .0022)
    seam("sill_joint_rear", [on_side(x, z) for x, z in ((2.668, .302), (2.676, .262), (2.672, .222), (2.650, .190))], "decal", "Body", .0014)
    model_name()
    fuel_flap(b)


def door_handle(bowl):
    """Flush handle: a frame round the opening, a paddle over its upper half, the finger space dark below; key cylinder at the rear end."""
    pts = resample(bowl, .006)
    both("door_handle_frame", *skin([[on_side(x, z, h) for x, z in outset(pts, g)] for g, h in ((.0038, -.0010), (.0036, .0016), (.0020, .0028), (.0002, .0024), (-.0014, .0006), (-.0018, -.010))]), "paint", "Trim", 50)
    inner = outset(pts, -.0030)
    low = lambda x: .7470 + .013 * ((x - 2.51) / .18) + .010 * ease((x - 2.640) / .025)
    pad = [p for p in clip(inner, (2.66, low(2.66) - .004), (2.50, low(2.50)))]
    if np.mean([p[1] for p in pad]) < .755:
        pad = clip(inner, (2.50, low(2.50)), (2.66, low(2.66) - .004))
    pad = clip(pad, (2.655, .60), (2.655, .90))
    pad = resample(rounded([p for i, p in enumerate(pad) if math.dist(p, pad[i - 1]) > .0005], .004, 4), .005)
    lay = lambda x, z, h: on_side(x, z, h)
    both("door_handle", *skin([[lay(*p, h) for p in outset(pad, g)] for g, h in ((-.003, -.0120), (0, -.0070), (0, .0002), (-.0008, .0014), (-.0030, .0022))]), "paint", "Trim", 50)
    pair_sheet("door_handle_face", outset(pad, -.0030), [], lambda x, z: lay(x, z, .0022), "paint", "Trim", .006)
    c = on_side(2.672, .7620, -.010)
    n = Vector((0, 1, .10)).normalized()
    for s, nm in SIDES:
        o, a = side_of(c, s), side_of(n, s)
        revolve(f"door_lock_{nm}", o, a, [(.0118, -.010), (.0118, .0070), (.0106, .0086), (.0088, .0088), (.0080, .0070), (.0001, .0070)], "chrome_satin", "Trim", 36)
        e = a.cross(Vector((0, 0, 1))).normalized()
        u = e.cross(a)
        add(f"door_lock_slot_{nm}", [o + e * i + u * j + a * .0073 for i, j in ((-.0008, -.0050), (.0008, -.0050), (.0008, .0050), (-.0008, .0050))], [(0, 1, 2, 3)], "black", "Trim")


def s2000_script(name, lay, h, mat, col, t=.0022, cr=False):
    """Model names in raised italics with open, squared letters, as on the front wings and the boot."""
    glyph = {
        "S": [[(1.45, 1.0), (.30, 1.0), (.02, .82), (.10, .62), (.35, .54), (.95, .50), (1.20, .40), (1.14, .16), (.86, .0), (-.45, .0)]],
        "2": [[(.05, 1.), (.90, 1.), (1.0, .86), (1.0, .66), (.86, .52), (.14, .52), (.0, .38), (.0, .0), (1.0, .0)]],
        "0": [[(.5, 1.), (.90, 1.), (1., .86), (1., .14), (.90, .0), (.10, .0), (0, .14), (0, .86), (.10, 1.), (.5, 1.)]],
        "C": [[(1.30, 1.), (.22, 1.), (0, .84), (0, .16), (.16, 0), (.80, 0)]],
        "R": [[(-.30, 1.), (.86, 1.), (1., .88), (1., .62), (.86, .50), (.10, .50)], [(0, .50), (0, 0)], [(.48, .50), (1.20, 0)]],
    }
    word, w, gap, big = ("CR", h * 1.05, h * .55, 1.) if cr else ("S2000", h * .98, h * .38, 1.25)
    adv = [w * (1.35 if c == "S" else 1) for c in word]
    u, stroke = -(sum(adv) + gap * (len(word) - 1)) / 2, h * .235
    for i, (c, a) in enumerate(zip(word, adv)):
        k = big if c == "S" else 1.
        for j, st in enumerate(glyph[c]):
            pts = [Vector((u + x * w * (k if c == "S" else 1) * .92 + .34 * y * h * k, (y - .5) * h * k)) for x, y in st]
            path = rounded_path(pts, h * .16, h * .055)
            rows = []
            for m, p in enumerate(path):
                d = (path[min(m + 1, len(path) - 1)] - path[max(m - 1, 0)]).normalized()
                n = Vector((-d.y, d.x)) * stroke / 2
                rows.append([lay(*(p + n * x), q) for x, q in ((-1, 0), (-1, t * .6), (-.65, t), (.65, t), (1, t * .6), (1, 0))])
            loft(f"{name}_{i + 1}{'abc'[j]}", rows, mat, col, True, True, 40)
        u += a + gap


def model_name():
    for s, nm in SIDES:
        at = lambda x0, z0: lambda u, v, h: side_of(on_side(x0 - s * u, z0 + v, h), s)
        s2000_script(f"name_wing_{nm}", at(1.462, .6430), .0235, "badge_black", "Trim")
        s2000_script(f"name_wing_cr_{nm}", at(1.512, .5990), .0220, "badge_black", "Trim", cr=True)


def fuel_flap(b):
    """Flap on the left haunch, cut square to the skin."""
    look = Slant((.02, .72, .69))
    pts = [(3.386, .787), (3.372, .840), (3.380, .888), (3.402, .902), (3.505, .900), (3.560, .892), (3.590, .868), (3.584, .815), (3.565, .780), (3.545, .772), (3.425, .772), (3.400, .776)]
    poly = smooth_poly([look.uv(on_side(x, z)) for x, z in pts], 4)
    left = Slant((.02, -.72, .69))
    mirror = [left.uv(side_of(look.r * a + look.u * c, -1)) for a, c in poly]
    b.cut(None, None, 0, 0, "fuel_flap", "paint", "Body", solid=left.solid(mirror), gap=.0012)


# ---------------------------------------------------------------- rear
def rear(b):
    rim = smooth_poly([REAR.uv(p) for p in TAIL], 5)
    b.cut(None, None, 0, 0, "tail_lens", "lens", "Lights", both=True, solid=REAR.solid(rim), gap=.0014, thick=.0030)
    light = smooth_poly([(3.931, .336), (3.910, .283), (3.893, .185), (3.881, .08), (3.8785, 0), (3.881, -.08), (3.893, -.185), (3.910, -.283), (3.931, -.336), (3.950, -.300), (3.968, -.200), (3.979, -.09), (3.982, 0), (3.979, .09), (3.968, .200), (3.950, .300)], 4)
    b.cut(light, "z", .70, 1.2, "brake_light_high", "lens_red_dark", "Lights", gap=.0010, thick=.0040)
    r = [side_p for side_p in resample(light, .01)]
    under = lambda d: lambda x, y: lift((x, y, top_z(x, y)), -d)
    loft("brake_light_high_edge", [[under(d)(*p) for p in outset(r, g)] for g, d in ((.0005, .0006), (-.0010, .0046), (-.0035, .0052), (-.0040, .0140))], "red", "Lights", True, angle=60)
    sheet("brake_light_high_tray", outset(r, -.0040), [], under(.0135), "lamp_dark", "Lights", .012)
    v, f = [], []  # row of diodes behind the upper edge
    for y in np.arange(-.150, .1501, .0100):
        n, x = len(v), 3.8985 + .055 * (abs(y) / .336) ** 2
        c = under(.0085)(x, y)
        v += [c + Vector((a * .0055, e * .0036, -a * .0025)) for a, e in ring(10, 1)] + [c + Vector((0, 0, .0030))]
        f += [(n + j, n + (j + 1) % 10, n + 10) for j in range(10)]
    add("brake_diodes_high", v, f, "lamp_red", "Lights", 60)
    lid = rounded(sym(LID), [0, .1, .1, .020, .012, .1, .1, .1, .1, .05, 0, 0] + [0, .05, .1, .1, .1, .1, .012, .020, .1, .1], 5)
    b.cut(lid, "z", .6895, 1.3, "boot_lid", "paint", "Body", gap=.0019)
    plate = rounded(sym(PLATE), [.02, .02, .03, .03, .02, .02] * 2, 5)
    b.cut(plate, "x", 3.6, 5)
    tow = [(.4745 + a, -.3775 + c) for a, c in rounded([(-.0240, -.0240), (.0240, -.0240), (.0240, .0240), (-.0240, .0240)], .006, 4)]
    b.cut(tow, "x", 3.6, 5, "tow_cover_rear", "paint", "Body", gap=.0005, thick=.005)
    vent = rounded(sym([(.3730, .296), (.3640, .312), (.3390, .322), (.3340, .318)]), [.01, .01, .004, .002, .002, .004, .01, .01], 4)
    b.cut(vent, "x", 3.6, 5)
    b.cut([(3.10, .10), (3.10, .6520), (3.482, .6550), (3.643, .6580), (3.815, .6610), (3.880, .6650), (3.960, .6750), (3.990, .6870), (4.5, .6870), (4.5, .10)], "y", -1.2, 1.2, "rear_bumper", "paint", "Body", gap=.0012)
    tail_lamps(rim)
    rear_openings(plate, vent)
    honda("badge_rear", lambda u, v, h: Vector((on_rear(u, .7830 + v).x + h, u, .7830 + v)), .082, .064)
    revolve("boot_lock", on_rear(.218, .778), (1, 0, .18), [(.0095, -.002), (.0095, .0012), (.0080, .0022), (.0064, .0014), (.0062, .0006), (.0001, .0008)], "chrome_satin", "Trim", 32)
    revolve("boot_lock_ring", on_rear(.218, .778), (1, 0, .18), [(.0135, -.002), (.0135, .0006), (.0118, .0012), (.0096, .0010)], "black_satin", "Trim", 32)
    s2000_script("name_boot_cr", lambda u, v, h: Vector((on_rear(.2900 + u, .7140 + v).x + h, .2900 + u, .7140 + v)), .0215, "badge_black", "Trim", cr=True)


def tail_lamps(rim):
    """Clear lens over a dark housing: red reflector at the corner, big red lamp, amber lamp in a red ring, small reversing lamp."""
    pts = resample(rim, .010)
    ring_ = lambda g, d: [REAR.at(*p, -d) for p in outset(pts, g)]
    both("tail_gasket", *skin([ring_(.0013, .0008), ring_(.0004, .0040), ring_(-.0030, .0044), ring_(-.0040, .0120)]), "black", "Lights", 60)
    both("tail_edge", *skin([ring_(-.0032, .0042), ring_(-.0058, .0044), ring_(-.0066, .0070)]), "lens_clear", "Lights", 50)
    c = sum((Vector(p) for p in TAIL), Vector()) / len(TAIL)
    cu = REAR.uv(c)
    flat = lambda k, d: [REAR.at(cu[0] + (p[0] - cu[0]) * k, cu[1] + (p[1] - cu[1]) * k) - Vector((.80, .60, 0)) * d for p in outset(pts, -.0040)]
    rows = [ring_(-.0062, .0070), flat(.950, .028), flat(.93, .058)]
    both("tail_housing", *skin(rows), "lamp_dusk", "Lights", 60)
    fl = rows[-1]
    both("tail_floor", fl + [sum(fl, Vector()) / len(fl)], [(j, (j + 1) % len(fl), len(fl)) for j in range(len(fl))], "lamp_dusk", "Lights", 60)

    def lamp(name, at, look, r, face, core=None):
        w = Vector(look).normalized()
        o = Vector(at) - w * .030
        pod(f"{name}_sleeve", o, w, r, ((1.10, -.040), (1.10, .0070), (1.07, .0100), (1.02, .0098), (1.0, .0060)), "lamp_satin", 72, angle=40)
        a = Vector((-w.y, w.x, 0)).normalized()
        e = w.cross(a)
        for mat, q0, q1, part in ((face, 0 if core is None else .67, 1.0, name),) + (((core, 0, .66, f"{name}_core"),) if core else ()):
            v, f = [], []  # moulded optics: fine square prisms on a shallow dome
            n = 40
            at_ = lambda x, y, h: o + (a * x + e * y) * r + w * h
            dome_ = lambda x, y: .0060 + .0050 * max(0, 1 - (x * x + y * y) / (q1 * q1))
            qs = np.linspace(q0 if q0 else .02, q1, 15 if q0 else 21)
            for i, q in enumerate(qs):
                for k in range(72):
                    t = 2 * math.pi * k / 72
                    x, y = q * math.cos(t), q * math.sin(t)
                    v.append(at_(x, y, dome_(x, y) - (.0013 if (i + k) % 2 else 0)))
            f = [(i * 72 + k, i * 72 + (k + 1) % 72, (i + 1) * 72 + (k + 1) % 72, (i + 1) * 72 + k) for i in range(len(qs) - 1) for k in range(72)]
            if not q0:
                f.append(tuple(range(72)))
            both(part, v, f, mat, "Lights", 5)
        if core:
            pod(f"{name}_ring", o, w, r, ((.685, .0060), (.682, .0118), (.670, .0124), (.660, .0118), (.658, .0060)), face, 72)
    lamp("tail_brake", (3.878, .6560, .7510), (.93, .34, .03), .0525, "lamp_red")
    lamp("tail_indicator", (3.956, .5440, .7510), (.965, .25, .03), .0565, "lamp_red_ring", "indicator")
    lamp("tail_reversing", (3.992, .4390, .7220), (.985, .16, .03), .0335, "lens_clear")
    quad = [REAR.uv(p) for p in ((3.768, .7050, .7835), (3.822, .6860, .7800), (3.835, .7000, .7180), (3.795, .7160, .7140))]
    quad = resample(rounded(quad, .004, 4), .004)
    both("tail_reflector", *skin([[REAR.at(*p, h) for p in outset(quad, g)] for g, h in ((0, -.030), (0, -.0100), (-.0012, -.0088))]), "lamp_red_ring", "Lights", 50)
    cs = [REAR.at(*p, -.0088) for p in outset(quad, -.0012)]
    pair_sheet("tail_reflector_face", outset(quad, -.0012), [], lambda a, c_: REAR.at(a, c_, -.0088), "lamp_red_ring", "Lights", .0035)
    for i, z in enumerate((.698, .731, .764, .797)):  # moulding lines across the lens
        line = [REAR.at(*REAR.uv(p), -.0036) for p in [on_rear(y, z) for y in np.linspace(.395 + .10 * max(0, z - .76) / .04, .690, 30)]]
        both(f"tail_line{i + 1}", *skin([[p + Vector((0, 0, .00035)) for p in line], [p - Vector((0, 0, .00035)) for p in line]], False), "lens_clear", "Lights")


def rear_openings(plate, vent):
    pts = resample(plate, .008)
    recess("plate_recess", [on_rear(y, z) for z, y in pts], (-1, 0, 0), .042, "paint", "paint", .93, soft=.005)
    x0 = on_rear(0, .41).x - .010
    number_plate("rear", lambda y, z, h: Vector((x0 + h, y, z)), .4905, 1)
    for s, nm in SIDES:
        o = Vector((x0 + .004, s * .070, .5830))
        slab(f"plate_lamp_{nm}", [(o.x - .010, .578), (o.x + .012, .578), (o.x + .012, .5865), (o.x - .010, .5865)], "y", s * .070 - .024, s * .070 + .024, "lens_clear", "Lights", .001)
        slab(f"plate_lamp_cap_{nm}", [(o.x - .016, .5850), (o.x + .017, .5850), (o.x + .017, .5925), (o.x - .016, .5925)], "y", s * .070 - .029, s * .070 + .029, "black_satin", "Trim", .001)
    recess("rear_vent", [on_rear(y, z) for z, y in resample(vent, .008)], (-1, 0, 0), .050, "black_satin", "black", .97, soft=.003)
    well = resample(rounded(WELL, [0, .1, .06, .06, .06, .05, .04, .04, .1, 0], 5), .010)
    rim = [on_rear(y, max(z, .262 if y < .45 else .235)) for z, y in well if z > .20]
    k = max(range(len(rim)), key=lambda i: (rim[i] - rim[i - 1]).length)
    rim = rim[k:] + rim[:k]
    into = lambda d, q: [Vector((p.x - d, .450 + (p.y - .450) * q, .27 + (p.z - .27) * q)) for p in rim]
    both("exhaust_well", *skin([rim, into(.0015, .996), into(.006, .985), into(.030, .965)], False), "paint", "Aero", 60)
    both("exhaust_well_duct", *skin([into(.030, .965), [Vector((3.70, p.y, p.z)) for p in into(0, .95)]], False), "black", "Aero", 60)
    both("exhaust_well_end", *skin([[Vector((3.70, y, z)) for y in (.30, .60)] for z in (.20, .40)], False), "black", "Aero", 60)
    for s, nm in SIDES:  # small oval plug beside the pipe
        o, e = on_rear(s * .606, .3040), on_rear(s * .620, .3040) - on_rear(s * .592, .3040)
        e = e.normalized()
        n = e.cross(Vector((0, 0, 1))).normalized()
        n = n if n.x > 0 else -n
        rows = [[o + e * a * .0225 * q + Vector((0, 0, 1)) * c_ * .0068 * q + n * h for a, c_ in ring(36, 1)] for q, h in ((1.06, -.002), (1.04, .0010), (.90, .0008), (.80, -.0012), (.02, -.0010))]
        loft(f"bumper_plug_{nm}", rows, "trim", "Trim", True)


def number_plate(name, lay, z, s):
    """Display plate in the American size, with the name of the car."""
    poly = rounded([(-.1525, -.076), (.1525, -.076), (.1525, .076), (-.1525, .076)], .010, 5)
    at = lambda y, v, h: lay(y, z + v, h)
    plaque(f"plate_{name}", poly, [], at, .003, "plate", "Trim", .03)
    loft(f"plate_holder_{name}", [[at(y, v, h) for y, v in outset(poly, g)] for g, h in ((.005, -.010), (.005, .0032), (.0025, .0042), (-.004, .0040), (-.0045, .0028))], "black_satin", "Trim", True)
    s2000_script(f"plate_name_{name}", lambda u, v, h=0: at(s * u, v, .0031 + h), .036, "plate_text", "Trim", .0004)


# ---------------------------------------------------------------- parts on the body
def spoiler():
    """Wing of the CR: a broad blade that dips towards its front edge, turned-down ends and two bracing uprights."""
    w = .6460
    le = lambda q: 3.7950 - .058 * ease((q - .30) / .52)  # front edge: set back in the middle
    zl = lambda q: 1.0480 - .0120 * ease((q - .30) / .55)
    te = lambda q: 3.9560 - .0040 * q ** 3

    def section(y, n=18, thin=1.):
        q = abs(y) / w
        x0, x1, z0, z1 = le(q), te(q), zl(q), 1.0785 - .0030 * q ** 2
        top = lambda t: z0 + (z1 - z0) * t + (.0170 + .010 * q ** 2) * math.sin(math.pi * t ** .80) ** 1.1
        low = lambda t: top(t) - (.0060 + .0155 * math.sin(math.pi * min(1, t * .92 + .05)) ** .8) * thin
        ts = np.linspace(0, 1, n) ** 1.35
        up = [Vector((x0 + (x1 - x0) * t, y, top(t))) for t in ts[::-1]]
        nose = [Vector((x0 - .0035, y, top(0) - .0030)), Vector((x0 - .0010, y, top(0) - .0065))]
        dn = [Vector((x0 + (x1 - x0) * t, y, low(t))) for t in ts[2:-1]]
        return [Vector((x1 + .0008, y, z1 - .0030)), *up, *nose, *dn, Vector((x1, y, z1 - .0100))]
    rows = [section(y) for y in np.linspace(-w, w, 81)]
    loft("spoiler_blade", rows, "wing", "Aero", True, True, 32)
    # Ends: the skin rolls over and runs down as a plate
    out = [(3.9560, 1.0745), (3.900, 1.0835), (3.835, 1.0850), (3.785, 1.0680), (3.7375, 1.0355), (3.7450, 1.000), (3.7640, .9500), (3.7760, .9290), (3.7950, .9205), (3.8720, .9180), (3.8930, .9250), (3.9220, .9600), (3.9420, 1.0100)]
    ed = resample(rounded(out, [.004, .1, .1, .1, .012, .2, .05, .012, .02, .02, .02, .1, .1], 5), .006)
    tilt = lambda z: .0060 * (1.08 - z) / .16
    rows = [[Vector((x, .6440 + dy - tilt(z), z)) for x, z in outset(ed, g)] for g, dy in ((-.0060, .0000), (-.0010, .0010), (0, .0050), (0, .0140), (-.0012, .0185), (-.0050, .0215), (-.0100, .0225))]
    both("spoiler_end", *skin(rows), "wing", "Aero", 40)
    pair_sheet("spoiler_end_face", outset(ed, -.0100), [], lambda x, z: Vector((x, .6665 - tilt(z), z)), "wing", "Aero", .010)
    pair_sheet("spoiler_end_back", outset(ed, -.0060), [], lambda x, z: Vector((x, .6440 - tilt(z), z)), "wing", "Aero", .010)
    # Uprights: a post at the back, a strut that runs forward and down, a foot along the lid
    lid = lambda x: top_z(x, .337)
    foot = [(x, lid(x) + .0015) for x in np.linspace(3.886, 3.612, 14)]
    upper = [(3.604, .9310), (3.625, .9420), (3.700, .9760), (3.755, 1.0080), (3.800, 1.0360), (3.830, 1.0560), (3.915, 1.0640), (3.922, 1.0450), (3.912, 1.0050), (3.898, .9500), (3.890, .9100)]
    ed = resample(rounded(foot + upper, [0] * 13 + [.004, .004, .02, .1, .1, .05, .008, .008, .04, .1, .1, .02], 4), .006)
    hole = resample(rounded([(3.690, .9460), (3.752, .9780), (3.800, 1.0060), (3.832, 1.0140), (3.846, .9900), (3.840, .9500), (3.815, .9280), (3.745, .9330)], [.004, .1, .05, .012, .03, .03, .02, .05], 5), .006)
    half = lambda x, z: .0110 + .0150 * ease((1.000 - z) / .085) - .010 * ease((3.665 - x) / .060)
    face = lambda s: lambda x, z: Vector((x, .3370 + s * half(x, z), z))
    for k, s in enumerate((1, -1)):
        pair_sheet(f"spoiler_upright{k + 1}", outset(ed, -.0040), [outset(hole, .0040)], face(s), "wing", "Aero", .008)
    for nm, line, sg in (("edge", ed, -1), ("window", hole, 1)):
        rows = [[(lambda q, x=x, z=z: Vector((q[0], .3370 + s * half(*q) - s * d, q[1])))(p) for p, (x, z) in zip(outset(line, sg * g), line)] for s, g, d in ((1, .0040, 0), (1, .0012, .0012), (1, 0, .0040), (-1, 0, .0040), (-1, .0012, .0012), (-1, .0040, 0))]
        both(f"spoiler_upright_{nm}", *skin(rows), "wing", "Aero", 50)
    rows = []
    for x in np.linspace(3.606, 3.900, 28):  # rubber foot
        t = min(1, min(x - 3.600, 3.906 - x) / .035) ** .5
        rows.append([Vector((x, .337 + e * (.0290 * t), top_z(x, .337 + e * .029 * t) + h)) for e, h in ((-1, -.0005), (-.94, .0030), (.94, .0030), (1, -.0005))])
    both("spoiler_pad", *skin(rows, True, True), "black_satin", "Aero", 40)
    c = Vector((3.8935, .3370, .9000))
    both("spoiler_cap", *skin([[c + Vector((d, a * .0160 * q, e * .0160 * q)) for a, e in ((-.6, 1), (.6, 1), (1, -.4), (.8, -1), (-.8, -1), (-1, -.4))] for d, q in ((-.010, 1), (.0015, 1), (.0040, .86))], True, True), "alu", "Aero", 30)


def mirrors():
    """Rounded housings on a short angular stalk; flat glass in a black rim."""
    n, m, rows = 72, 40, []
    y0, y1 = .7480, .9200
    for t in np.linspace(0, 1, m):
        e = max(.0004, 1 - ((t - .46) / .545) ** 4) ** .5 if t > .46 else max(.0004, 1 - ((.46 - t) / .475) ** 6) ** .5
        y = y0 + (y1 - y0) * t
        back, zc, hz = 2.0400 + .020 * t, .9170 + .0060 * t, .0590 * e * (1 - .06 * t)
        r = []
        for a, c in ring(n, 1):
            if a < 0:
                x = back - .022 + a * (.150 * e * (1 - .18 * t ** 2))
                z = zc + math.copysign(abs(c) ** .86, c) * hz - .016 * e * (-a) ** 2
            else:
                x, z = back - .022 + .022 * min(1, e * 1.5) * a ** .42, zc + math.copysign(abs(c) ** .86, c) * hz
            r.append(Vector((x, y, z)))
        rows.append(r)
    both("mirror_housing", *skin(rows, True, True), "paint", "Trim", 60)
    ym, zm = .8330, .9200
    face = lambda g: [(ym + .0790 * math.copysign(abs(a) ** .66, a) * g, zm + .0520 * math.copysign(abs(c) ** .70, c) * g) for a, c in ring(64, 1)]
    xb = lambda y: 2.0400 + .020 * (y - y0) / (y1 - y0)
    both("mirror_rim", *skin([[Vector((xb(y) + h, y, z)) for y, z in face(g)] for g, h in ((1.03, -.006), (1.03, .0012), (.965, .0016), (.955, -.0015))]), "black_satin", "Trim", 50)
    v = [Vector((xb(y) + .0002, y, z)) for y, z in face(.96)]
    both("mirror_glass", v, [tuple(range(len(v)))], "mirror", "Glass")
    # Stalk: faceted, wider at the door, with a black joint under the housing
    sec = lambda c, a, b_, k: [c + Vector((x * a, y * b_ * .9, x * -.18 * a + 0)) for x, y in ((-1, -.55), (-.55, -1), (.8, -1), (1, -.6), (1, .6), (.8, 1), (-.55, 1), (-1, .55))]
    top, low = Vector((1.9040, .8200, .8700)), Vector((1.8600, .7990, .8000))
    both("mirror_joint", *skin([sec(top.lerp(low, t), .0460, .0240, 0) for t in (-.25, .06)], True, True), "black_satin", "Trim", 40)
    both("mirror_stalk", *skin([sec(top.lerp(low, t) + Vector((0, -.004 * t, 0)), .0420 + .008 * t, .0220 + .006 * t, 0) for t in (.08, .35, .70, 1.0)], True, True), "paint", "Trim", 40)
    pts = resample(rounded([(1.796, .7780), (1.900, .7760), (1.925, .8050), (1.905, .8420), (1.818, .8440), (1.792, .8100)], .016, 5), .008)
    c = on_side(1.858, .810)
    rows = [[on_side(x, z, h) for x, z in outset(pts, g)] for g, h in ((0, -.002), (0, .0020), (-.003, .0040), (-.018, .0050))]
    both("mirror_foot", *skin(rows, True, True), "black_satin", "Trim", 50)
    # Black corner behind the pillar
    tri = rounded([(1.812, .8590), (1.876, .8620), (1.900, .9440)], .004, 4)
    pair_sheet("mirror_sail", tri, [], lambda x, z: on_side(x, z, .0010), "black_satin", "Trim", .008)


def ribbon(path, widths, heights, up=lambda p: Vector((0, 0, 1))):
    """Sections of a flat, slightly domed bar along a path."""
    rows = []
    for i, (p, w, h) in enumerate(zip(path, widths, heights)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = up(p)
        s = t.cross(n).normalized()
        n = s.cross(t).normalized()
        rows.append([p + s * w / 2 * a + n * h * b_ for a, b_ in ((-1, 0), (-.94, .62), (-.62, 1), (.62, 1), (.94, .62), (1, 0))])
    return rows


def wipers():
    """Two arms that rest towards the passenger's side, as on left-hand-drive cars."""
    up = lambda p: (lift(p, .1) - lift(p, 0)).normalized()
    on = lambda x, y, h: on_top(x, y) + up(on_top(x, y)) * h
    base = lambda y: 1.541 + .150 * (abs(y) / .66) ** 2.2
    for nm, pivot, y0, y1 in (("driver", (1.590, -.520), -.440, .095), ("passenger", (1.520, .040), .225, .640)):
        ys = np.linspace(y0, y1, 36)
        rows = []
        for i, y in enumerate(ys):
            e = min(1, .5 + min(i, len(ys) - 1 - i) / 4)
            rows.append([on(base(y) + dx * e, y, h) for dx, h in ((-.0080, .0085), (-.0065, .0120), (-.0010, .0140 + .0050 * e), (.0030, .0140 + .0045 * e), (.0080, .0105), (.0080, .0085), (.0012, .0070), (.0009, .0010), (-.0009, .0010), (-.0012, .0070))])
        loft(f"wiper_blade_{nm}", rows, "black_satin", "Trim", True, True, 30)
        ym = y0 + (y1 - y0) * .56
        q, s = on(base(ym) - .002, ym, .022), on(*pivot, .008)
        d = q - s
        path = curve([s, s + d * .18 + Vector((0, 0, .008)), s + d * .5 + Vector((0, 0, .012)), s + d * .82 + Vector((0, 0, .008)), q], 9)
        k = np.linspace(0, 1, len(path))
        loft(f"wiper_arm_{nm}", ribbon(path, .0240 - .0120 * k ** .8, .0105 - .0045 * k, up), "black_satin", "Trim", True, True, 30)
        revolve(f"wiper_pivot_{nm}", s - up(s) * .004, up(s), [(.0155, -.020), (.0155, .010), (.0125, .0160), (.0001, .0175)], "black_satin", "Trim", 32)
        t = (on(base(ym + .02), ym + .02, 0) - on(base(ym - .02), ym - .02, 0)).normalized()
        n = up(q)
        w = t.cross(n)
        loft(f"wiper_clip_{nm}", [[q + t * a + w * .0100 * k_ + n * (h * .010 - .010) for k_, h in ((-1, 0), (-1, b_), (-.7, b_ + .12), (.7, b_ + .12), (1, b_), (1, 0))] for a, b_ in ((-.030, .4), (-.026, .8), (-.012, 1), (.016, 1), (.026, .8), (.032, .4))], "black", "Trim", True, True, 30)
    for i in range(4):  # slots of the scuttle
        for y0, y1 in ((-.42, -.10), (.14, .44)):
            seam_ = [on_top(1.503 + .060 * (abs(y) / .65) ** 2 + .011 * i, y) - Vector((0, 0, .006)) for y in np.linspace(y0, y1, 9)]
            v = [q for p in seam_ for q in (p + Vector((-.0018, 0, .0004)), p + Vector((.0018, 0, .0008)))]
            add(f"cowl_slot{i + 1}{'a' if y0 < 0 else 'b'}", v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], "black", "Body")


def antenna():
    """Short rod on the right rear wing, leaning back."""
    s = on_top(3.493, .6500)
    t = Vector((.34, .02, .94)).normalized()
    revolve("aerial_foot", s, (.10, .10, 1), [(.0175, -.004), (.0170, .0040), (.0130, .0095), (.0085, .0150), (.0060, .0220), (.0050, .0300), (.0001, .0300)], "black_satin", "Trim", 32)
    revolve("aerial", s + Vector((.002, .001, .016)), t, [(.0056, 0), (.0050, .030), (.0040, .090), (.0032, .142), (.0036, .1430), (.0036, .1520), (.0026, .1560), (.0001, .1565)], "black_satin", "Trim", 20)


def exhaust():
    """Two silencers behind the axle, each with an oval polished tip."""
    for s, nm in SIDES:
        o = Vector((4.0820, s * .4500, .2900))
        a = Vector((1, 0, -.02)).normalized()
        e1 = Vector((0, 1, 0))
        e2 = a.cross(e1)
        oval = lambda r, h, seg=72: [o + e1 * x * (r + .0135) + e2 * y * (r - .0075) + a * h for x, y in ring(seg, 1)]
        loft(f"exhaust_tip_{nm}", [oval(r, h) for r, h in ((.0500, -.150), (.0530, -.020), (.0555, -.004), (.0555, .0005), (.0540, .0024), (.0520, .0018), (.0505, -.0020), (.0495, -.015), (.0488, -.060))], "tip", "Body", True, angle=50)
        loft(f"exhaust_inside_{nm}", [oval(r, h) for r, h in ((.0488, -.060), (.0478, -.116), (.0300, -.121), (.0001, -.124))], "black", "Body", True, angle=50)
        rows = []
        for t in np.linspace(0, 1, 21):  # silencer
            q = max(.05, 1 - abs(2 * t - 1) ** 8) ** .5
            rows.append([Vector((3.800 + x * .085 * q, s * (.300 + .300 * t), .290 + z * .066 * q)) for x, z in ring(36, 1)])
        loft(f"exhaust_silencer_{nm}", rows, "steel", "Body", True, True, 50)
        tube(f"exhaust_pipe_{nm}", curve([Vector((3.950, s * .450, .292)), Vector((3.90, s * .449, .294)), Vector((3.84, s * .445, .295))], 6), .028, "steel", "Body", 24)


def housings():
    """Closed liners inside the wheel arches, with the suspension that shows behind the wheels."""
    for nm, ax, a, inner, track, hub in (("front", FRONT_AXLE, ARCH_F, .575, .735, .3006), ("rear", REAR_AXLE, ARCH_R, .590, .7545, .3059)):
        cx, z0, r = a
        line = [p for p in arch((cx, z0, r + .0040)) if p[1] > .165]
        line = sorted(line, key=lambda p: math.atan2(p[1] - .08, p[0] - cx))
        rows = [[Vector((x, side_y(x, max(z, .20)) - d, z)) for x, z in line] for d in (.0125, .035)] + [[Vector((x, inner, z)) for x, z in line]]
        k = len(line)
        v, f = skin(rows, False)
        both(f"wheel_housing_{nm}", v, f + [tuple(range(2 * k, 3 * k))], "black", "Body", 60)
        x, z = ax, hub
        for s, sd in SIDES:
            tube(f"upper_arm_{nm}_{sd}", [(x - .10, s * (inner + .01), z + .110), (x, s * (track - .080), z + .098), (x + .10, s * (inner + .01), z + .110)], .011, "cast", "Body", 12)
            tube(f"lower_arm_{nm}_{sd}", [(x - .15, s * (inner + .01), z - .085), (x, s * (track - .065), z - .105), (x + .15, s * (inner + .01), z - .085)], .014, "cast", "Body", 12)
            revolve(f"hub_carrier_{nm}_{sd}", (x, s * (track - .120), z), (0, s, 0), [(.050, 0), (.062, .030), (.045, .070), (.0001, .070)], "cast", "Body", 32)


def raise_car():
    """From the frame of the photographs to the height of a car on its wheels."""
    for o in bpy.data.objects:
        if o.parent is None:
            o.location.z += LIFT


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    body()
    for part in (spoiler, mirrors, wipers, antenna, housings, exhaust, wheels):
        part()
    if "exterior" not in args:  # quick build while working on the body
        from interior import interior
        interior(honda)
    coordinates()
    raise_car()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.materials.remove(MATS["cut"])
    studio.setup(1300, 740, 64)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("STATS objects", len(bpy.data.objects), "triangles", tris, "EMPTY", [o.name for o in bpy.data.objects if o.type == "MESH" and not len(o.data.polygons)])
    if len(args) > 1 and args[1] != "exterior":
        studio.render(args[1], (args[2] if len(args) > 2 else ",".join(studio.VIEWS)).split(","))
        studio.aim(*studio.VIEWS["front34"])
    if "exterior" not in args:
        sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared"))
        import lights
        lights.CARS["s2000"] = LAMPS
        lights.install("s2000")
        lights.set_state("off")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


# Object name prefix, colour, strength with the low beams on, extra strength with the brakes on
LAMPS = {
    "parts": [("headlight_projector", (.86, .93, 1.), 60, 0), ("headlight_marker_lens", (1., .86, .68), 9, 0), ("tail_brake", (1., .012, .010), .55, 7), ("brake_diodes_high", (1., .012, .010), 0, 40), ("plate_lamp", (1., .86, .68), 7, 0)],
    "beams": "headlight_projector", "power": 420,
}

if __name__ == "__main__":
    main()
