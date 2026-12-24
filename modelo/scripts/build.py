"""Builds the whole car: blender -b --factory-startup -P build.py -- <out.blend> [renders dir] [views]"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import studio
from interior import crest, interior
from kit import *  # noqa: F403
from looks import coordinates, materials
from surface import FRONT_AXLE, REAR_AXLE

NOSE_SEAM = [(.692, .930, .577), (.577, .910, .563), (.422, .860, .553), (.252, .735, .546), (.185, .56, .540), (.150, .388, .534)]


def on_side(s, h=.0012):
    return lambda x, z: (x, s * (side_y(x, z) + h), z)


def on_top(h=.0012):
    return lambda x, y: (x, y, top_z(x, y) + h)


def on_rear(h=.0012):
    """u runs to the right as read from behind the car (+y)."""
    def lay(y, z):
        p = surf((6, y, z), (-1, 0, 0))
        return ((p.x if p else 4.5) + h, y, z)
    return lay


def on_front(y, z, h):
    p = surf((-1, y, z), (1, 0, 0))
    return ((p.x if p else .1) + h, y, z)


# ---------------------------------------------------------------- body
DOOR = rounded([(1.589, .262), (1.556, .38), (1.527, .50), (1.523, .62), (1.545, .70), (1.572, .765), (1.606, .860), (1.70, .874), (2.782, .903), (2.818, .75), (2.797, .54), (2.709, .388), (2.60, .318), (2.38, .280)],
               [.03, .1, .06, .06, .1, .05, .012, .03, .012, .3, .3, .15, .2, .2])
INTAKE = loop([(3.028, .814), (3.095, .818), (3.158, .806), (3.142, .762), (3.092, .690), (3.045, .610), (2.992, .572), (2.952, .574), (2.936, .600), (2.956, .690), (2.988, .770)])
OUTLET = [(1.24, .617), (1.395, .624), (1.428, .555), (1.455, .47), (1.475, .35), (1.490, .22), (1.505, .09)]  # edge behind the front wheel


def body():
    b = Body()
    # Wheel arches first, so that every later panel ends at their edge
    for x, z, r in ((FRONT_AXLE, .357, .378), (REAR_AXLE, .374, .396)):
        b.cut([(x + c, z + d) for c, d in ring(96, r)], "y", .50, 1.3, both=True)
    front(b)
    glasshouse(b)
    tail(b)
    b.cut(DOOR, "y", .5, 1.2, "door", "paint", both=True, origin=(1.62, .84, .5))
    louvre_cut(b)
    b.cut(INTAKE, "y", .6, 1.2, both=True)
    side_intakes()
    edge = rounded(OUTLET, [0, .03, .05, .05, .05, .05, 0], 6)
    b.cut(edge + [(1.20, .083)], "y", .60, 1.17, both=True)
    side_outlets(edge)
    return b.finish()


def side_intakes():
    """Air intake behind the door: a duct that turns inwards, with a guide vane and a grille at its end."""
    rim = [Vector((x, side_y(x, z) - .001, z)) for x, z in INTAKE]
    recess("side_intake", rim, (.55, -1, -.10), .125, "black_satin", "black", .80, True)
    c = sum(rim, Vector()) / len(rim)
    d = Vector((.55, -1, -.10)).normalized()
    poly = [tuple(np.array((c.x, c.z)) + (np.array(p) - (c.x, c.z)) * .84) for p in INTAKE]
    for s, nm in SIDES:
        def lay(x, z, h, s=s):
            k = .092 + h
            return (x + d.x * k, s * (side_y(x, z) + d.y * k), z + d.z * k)
        honeycomb(f"side_intake_mesh_{nm}", poly, lay, "black_satin", "Aero", .0125, .0016, .008)
        rows = []
        for u in np.linspace(0, 1, 14):
            x, z = 2.985 + .115 * u, .600 + .190 * u
            y = side_y(x, z)
            rows.append([(x + e + d.x * k, s * (y + d.y * k), z) for e, k in ((0, .012), (.003, .008), (.006, .012), (.006, .085), (0, .085))])
        loft(f"side_intake_vane_{nm}", rows, "black_satin", "Aero", True, True)


def side_outlets(edge):
    """The body curls inwards behind the front wheel; a black duct joins it to the wheel housing."""
    for s, nm in SIDES:
        rows = []
        for i, (x, z) in enumerate(edge):
            a, b_ = edge[max(i - 1, 0)], edge[min(i + 1, len(edge) - 1)]
            t = Vector((b_[0] - a[0], b_[1] - a[1])).normalized()
            n = Vector((t.y, -t.x))  # points into the opening
            y = side_y(x, z)
            back = min(1, max(0, (.60 - z) / .06))
            rows.append([(x + n.x * k, s * (y - h), z + n.y * k * (1 - back * .8)) for k, h in ((0, 0), (.0015, .004), (.005, .009), (.011, .013), (.018, .0145), (.024, .0148))])
            inner = rows[-1][-1]
            far = (1.330 if back > .5 else min(x, 1.36), .52)
            rows[-1] = [rows[-1], [inner, (inner[0] + .010 * n.x, s * (y - .022), inner[2]), *[(inner[0] + (far[0] - inner[0]) * k ** 1.6, s * (y - .022 + (far[1] - y + .022) * k), inner[2]) for k in (.12, .3, .5, .75, 1)]]]
        loft(f"arch_lip_{nm}", [r[0] for r in rows], "paint", "Body", angle=70)
        loft(f"arch_outlet_{nm}", [r[1] for r in rows], "black_satin", "Aero", angle=50)
        # Side repeater: an amber comb that runs from the door across the lip to the blade
        front_ = [Vector((1.405, .905, .4905)), Vector((1.432, .890, .4905))]
        path = curve([Vector((1.352, .895, .4905)), Vector((1.400, .872, .4905)), Vector((1.438, side_y(1.45, .49) - .008, .4912)), Vector((1.452, side_y(1.452, .49) + .0015, .4920)), Vector((1.485, side_y(1.485, .494) + .0015, .4945)), Vector((1.517, side_y(1.517, .498) + .0012, .4980))], 8)
        loft(f"side_repeater_{nm}", [[(p.x, s * (p.y + a), p.z + b_) for a, b_ in ((-.003, 0), (.0022, 0), (.0022, .0052), (-.003, .0052))] for p in path], "indicator", "Lights", True, True)
        run = [(p, q) for p, q in zip(path, path[1:])]
        for i in range(1, len(run) - 1):
            p, q = run[i]
            for j in (0, .5):
                m, t = p.lerp(q, j), (q - p).normalized()
                h = .0125 * min(1, (len(run) - i - j) / 9 + .25)
                slab(f"side_repeater_tooth_{nm}{i * 2 + int(j * 2)}", [(m.x - t.x * .0011, m.z - h), (m.x - t.x * .0011, m.z + .001), (m.x + t.x * .0011, m.z + .001), (m.x + t.x * .0011, m.z - h * .9)], "y", *sorted((s * (m.y - .002), s * (m.y + .0018))), "indicator", "Lights", .0002)


DUCT = rounded([(.354, .098), (.408, .365), (.690, .420), (.705, .400), (.702, .205), (.808, .194), (.822, .134)], [.014, .025, .03, .02, .012, .012, .010])


def front(b):
    lamps(b)
    # Bonnet with two outlets
    b.cut(DUCT, "z", .5, 1.2, both=True)
    side = [(.150, .384), (.196, .404), (.292, .433), (.435, .469), (.669, .526), (1.025, .599), (1.305, .656), (1.545, .700)]
    hood = rounded(sym([(.136 + .006 * (y / .37) ** 2, y) for y in np.linspace(0, .372, 6)] + side + [(1.378 + .165 * y ** 2.2, .700 * y) for y in np.linspace(.96, 0, 12)]), .015, 5)
    b.cut(hood, "z", .42, 1.2, "bonnet", "paint", gap=.0016)
    # Lower fascia, mostly one piece of black plastic
    b.cut(rounded([(.392, .490), (.413, .530), (.424, .660), (.420, .692), (.405, .696)], .004), "x", -.2, .55, "front_light_recess", "black", "Lights", both=True, thick=.003, gap=0)
    grille = rounded(sym([(.344, 0), (.343, .467), (.302, .514), (.224, .518), (.181, .474), (.162, .108), (.160, 0)]), [0, .05, .05, .04, .05, .1, 0, .1, .05, .04, .05, .05], 6)
    b.cut(grille, "x", -.2, .45)
    for s in "RL":
        bpy.data.objects["front_light_recess_" + s].location.x = .016
    b.cut(rounded(sym([(.358, 0), (.360, .440), (.380, .470), (.418, .490), (.434, .660), (.426, .714), (.175, .782), (.05, .81), (.05, 0)]),
                  [0, .06, .02, .02, .015, .02, 0, 0, 0, 0, 0, .02, .015, .02, .02, .06], 6), "x", -.2, .56, "front_fascia", "black_satin", "Aero")


def lamps(b):
    up = Vector((.308, .028, .234)).normalized()
    d = Vector((-.60, .30, .74))
    d = (d - up * d.dot(up)).normalized()
    right, a, e = d.cross(up), .2195, .122
    c = surf(Vector((.485, .712, .675)) + d * .5, -d)
    # Outline seen along the lens: a tilted ellipse, mean of a front and a three-quarter photo
    turn = .106

    def outline(k, g=0.):
        q = [(x * (a + g), y * (e + g)) for x, y in ring(k, 1)]
        return [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn) + .004) for x, y in q]

    def tube_of(g, lo=-.24, hi=.2):
        k = 64
        r = [up * x + right * y for x, y in outline(k, g)]
        v = [c + d * lo + q for q in r] + [c + d * hi + q for q in r]
        return v, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    b.cut(None, None, 0, 0, "headlight_lens", "lens", "Lights", both=True, solid=tube_of, thick=.002)
    b.cut(None, None, 0, 0, "headlight_seal", "trim", "Lights", both=True, solid=lambda g: tube_of(g + .007), thick=.012)

    def at(u, w, h):
        q = c + up * u + right * w
        return surf(q + d * .4, -d) + d * h

    def shell(name, rows, mat, k=64):
        v = [tuple(at(x * s, y * s, h)) for s, h in rows for x, y in outline(k)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
        for s, nm in SIDES:
            add(f"{name}_{nm}", v if s > 0 else flip(v), f, mat, "Lights", 50)
    shell("headlight_rim", [(1.0, -.004), (.985, -.010), (.88, -.014), (.86, -.026)], "lamp_dark")
    shell("headlight_ring", [(.862, -.016), (.850, -.013), (.838, -.017), (.836, -.026)], "chrome")
    shell("headlight_bowl", [(.835, -.022), (.80, -.060), (.55, -.080), (.02, -.084)], "lamp_inner")
    # The optics look straight ahead, not along the lens
    fw = Vector((-.93, .10, .35)).normalized()
    sx = fw.cross(Vector((0, 0, 1))).normalized()
    sz = sx.cross(fw)
    m = at(-.008, 0, -.040)

    def solid(name, prof, mat, centre, k=32, sq=1.):
        v = [centre + sx * r * math.copysign(abs(x) ** sq, x) + sz * r * math.copysign(abs(y) ** sq, y) + fw * h for r, h in prof for x, y in ring(k, 1)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(prof) - 1) for j in range(k)] + [tuple(range((len(prof) - 1) * k, len(prof) * k))]
        for s, nm in SIDES:
            add(f"{name}_{nm}", [tuple(p) for p in v] if s > 0 else flip([tuple(p) for p in v]), f, mat, "Lights", 40)
    def block(name, q, w0, h0, w1, h1, d0, d1, mat, bev=.003):
        """Box along the view axis; the front face can differ from the back."""
        v = [q + sx * x * w + sz * z * h + fw * d for w, h, d in ((w0, h0, d0), (w1, h1, d1)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for s, nm in SIDES:
            vv = [tuple(p) for p in v]
            bevel(add(f"{name}_{nm}", vv if s > 0 else flip(vv), f, mat, "Lights"), bev, 3)
    # Matrix module: a dark column with stacked lenses between four bright reflectors
    column = at(.010, 0, -.050)
    block("headlight_module", column, .036, .078, .032, .070, -.03, .012, "lamp_dark", .008)
    for i, (dz, r_) in enumerate(((.044, .019), (0, .026), (-.044, .019))):
        q = column + sz * dz + fw * .012
        solid(f"headlight_lens_ring{i + 1}", [(r_ + .004, -.01), (r_ + .004, .004), (r_ + .001, .006), (r_, .001)], "chrome", q)
        solid(f"headlight_projector{i + 1}", [(r_, -.002), (r_ * .95, .004), (r_ * .75, .010), (r_ * .45, .014), (r_ * .12, .0155)], "lens_core", q)
    for i, (dx, dz) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        tight = .78 if sx.y * dx < 0 else 1  # less room towards the bonnet
        q = column + sx * dx * .063 * tight + sz * dz * .031 * (tight if dz < 0 else 1) + fw * .004
        solid(f"headlight_reflector{i + 1}", [(.026, .006), (.025, .008), (.018, -.004), (.009, -.010)], "chrome", q, 32, .8)
        block(f"headlight_drl{i + 1}", q + sx * dx * .004, .011, .006, .013, .0075, -.004, .004, "drl", .003)
    for s, nm in SIDES:
        def script(u, v, s=s):
            p = at(-.1700 + v, -s * u, -.0035)
            return (p.x, s * p.y, p.z)
        lettering(f"headlight_script_{nm}", "PORSCHE", script, .0050, .0060, .0009, "chrome_satin", "Lights", .5)
    for i in range(9):  # fluted lower edge
        a0 = math.radians(200 + i * 17.5)
        p, q = at(a * .56 * math.sin(a0), e * .56 * math.cos(a0), -.062), at(a * .80 * math.sin(a0), e * .80 * math.cos(a0), -.034)
        for s, nm in SIDES:
            tube(f"headlight_flute{i + 1}_{nm}", [(p.x, s * p.y, p.z), (q.x, s * q.y, q.z)], .0022, "chrome", "Lights", 6)


def glasshouse(b):
    ys = np.linspace(0, 1, 16)
    screen = [(1.396 + .165 * y ** 2.2, .690 * y) for y in ys] + [(1.75, .655), (1.90, .600)] + [(2.020 + .040 * y * y, .526 * y) for y in ys[::-1]]
    b.cut(rounded(sym([(2.030, 0), (2.045, .498), (1.955, .545), (1.965, .36), (1.955, 0)]), [0, .02, .02, .1, 0, .1, .02, .02], 5), "z", .75, 1.5, "windscreen_band", "trim", "Glass", gap=0, thick=.004)
    b.cut(rounded(sym(screen), .025, 4), "z", .75, 1.5, "windscreen", "glass", "Glass", gap=.0003, thick=.004)
    b.cut(outset(rounded(sym(screen), .025, 4), .012), "z", .75, 1.5, "windscreen_trim", "trim", "Glass", gap=.0008, thick=.005)
    b.cut(rounded(sym([(2.078, 0), (2.080, .500), (2.120, .522), (2.78, .505), (2.90, .460), (2.905, 0)]), [0, .03, .03, .05, .05, 0, .05, .05, .03, .03], 6),
          "z", 1.0, 1.5, "roof", "paint", "Body")
    rear = rounded(sym([(2.945, 0), (2.942, .490), (2.985, .512), (3.20, .512), (3.46, .508), (3.515, .505), (3.600, .355), (3.640, .150), (3.646, 0)]), [0, .02, .06, .3, .3, .012, .3, .3, 0, .3, .3, .012, .3, .3, .06, .02], 6)
    b.cut(rear, "z", .85, 1.5, "rear_window", "glass", "Glass", gap=.0003, thick=.004)
    b.cut(outset(rear, .009), "z", .85, 1.5, "rear_window_trim", "trim", "Glass", gap=.0008, thick=.005)
    b.cut(rounded(sym([(3.651, 0), (3.645, .150), (3.603, .362), (3.526, .505), (3.63, .502), (3.83, .492), (3.915, .474), (3.952, .445), (4.050, .229), (4.076, 0)]), [0, .3, .3, .012, .3, .1, .05, .03, .2, 0, .2, .03, .05, .1, .3, .012, .3, .3], 6),
          "z", .7, 1.3, "engine_cover", "black_satin", "Body")
    bpy.data.objects["engine_cover"].location.z = -.014
    b.cut(rounded([(1.765, .888), (1.92, .995), (2.13, 1.108), (2.36, 1.172), (2.55, 1.180), (2.765, 1.158), (2.825, .918)], [.015, .3, .3, .3, .3, .03, .025]),
          "y", .3, 1.2, "door_glass", "glass", "Glass", both=True, gap=.0003, thick=.004)
    b.cut(rounded([(2.862, .922), (2.800, 1.150), (2.96, 1.122), (3.17, 1.068), (3.33, 1.012), (3.405, .972), (3.375, .945), (3.20, .936)], [.025, .03, .3, .3, .2, .03, .04, .3]),
          "y", .3, 1.2, "quarter_glass", "glass", "Glass", both=True, gap=.0003, thick=.004)
    b.cut(rounded([(1.715, .872), (1.91, 1.008), (2.125, 1.122), (2.36, 1.186), (2.55, 1.194), (2.78, 1.172), (2.97, 1.137), (3.18, 1.083), (3.35, 1.024), (3.440, .972), (3.385, .930), (3.20, .921), (2.85, .905)],
                  [.012, .3, .3, .3, .3, .3, .3, .3, .2, .03, .05, .3, .3]), "y", .3, 1.2, "window_trim", "trim", "Glass", both=True, gap=.0008, thick=.005)


PLATE = [(.583, .296), (.408, .304)]  # number plate recess: height and half width, top and bottom
MOUTH = [(.366, 0), (.364, .112), (.338, .150), (.333, .545), (.310, .610), (.206, .642)]  # diffuser opening
MOUTH_RIM = [(.386, 0), (.386, .118), (.380, .200), (.369, .555), (.340, .632), (.206, .686)]


def tail(b):
    b.cut(rounded(sym([(.803, 0), (.803, .22), (.800, .455), (.795, .578), (.787, .695), (.776, .705), (.773, .64), (.782, .46), (.7865, .22), (.787, 0)]), [0, .5, .5, .5, .006, .006, .5, .5, .5, 0, .5, .5, .5, .006, .006, .5, .5, .5], 5),
          "x", 3.93, 4.8, "tail_light_bar", "light_red", "Lights", gap=.0004, thick=.004)
    b.cut(rounded(sym([(.818, 0), (.817, .22), (.811, .45), (.803, .62), (.790, .74), (.779, .829), (.764, .826), (.730, .803), (.713, .765), (.714, .68), (.723, .505), (.738, .464), (.758, .455), (.7575, .267), (.7575, 0)]),
                  [0, .5, .5, .5, .5, .004, .01, .03, .04, .2, .02, .02, .008, .5, 0, .5, .008, .02, .02, .2, .04, .03, .01, .004, .5, .5, .5, .5], 6), "x", 3.84, 4.8, "tail_light_housing", "lamp_gloss", "Lights", thick=.005)
    b.cut(rounded([(.408, .787), (.440, .776), (.452, .736), (.453, .678), (.441, .604), (.431, .604), (.415, .740)], [.004, .008, .03, .03, .003, .003, .05]), "x", 4.05, 4.7, "rear_reflector", "reflector_red", "Lights", both=True, thick=.004)
    b.cut(sym([(PLATE[0][0], 0), PLATE[0], PLATE[1], (PLATE[1][0], 0)]), "x", 4.30, 4.8)
    b.cut(rounded(sym(MOUTH + [(.05, .66), (.05, 0)]), [0, .02, .03, .04, .03, 0, 0, 0, 0, 0, .03, .04, .03, .02], 5), "x", 4.09, 4.8)
    b.cut(rounded(sym([(.586, 0), (.584, .20), (.580, .56), (.570, .663), (.556, .731), (.540, .757), (.455, .785), (.379, .793), (.293, .800), (.268, .842), (.255, .96), (.05, .96), (.05, 0)]), [0, .5, .5, .2, .06, .04, .3, .3, .012, .02, 0, 0, 0, 0, 0, .02, .012, .3, .3, .04, .06, .2, .5, .5], 6),
          "x", 3.97, 4.8, "rear_fascia", "black_satin", "Aero")


# ---------------------------------------------------------------- aero
def foil(x0, z0, x1, z1, t, camber):
    c, d = [], Vector((x1 - x0, z1 - z0))
    n = Vector((-d.y, d.x)).normalized()
    for s in (1, -1):
        for u in (np.linspace(0, 1, 18) if s > 0 else np.linspace(1, 0, 18)[1:-1]):
            c.append(tuple(Vector((x0, z0)) + d * float(u) - n * camber * math.sin(math.pi * u) + n * s * (t * 2.67 * (math.sqrt(u) - u) + .0015) / 2))
    return c


def aero():
    # Splitter with a small lip, follows the nose in plan
    edge = [(.60 - .625 * math.cos(t) ** .72, .945 * math.sin(t) ** .80) for t in np.linspace(0, math.pi / 2, 57)]
    slab("front_splitter", sym([*edge, (.63, .60), (.45, 0)]), "z", .120, .137, "black_satin", "Aero")
    rim = [(x, y) for x, y in edge]
    v = [p for x, y in rim for p in ((x + .010, y - .008, .135), (x + .002, y + .001, .135), (x + .004, y - .002, .150), (x + .012, y - .009, .147))]
    f = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(len(rim) - 1) for j in range(4)]
    for s, nm in SIDES:
        add(f"splitter_lip_{nm}", v if s > 0 else flip(v), f, "black_satin", "Aero")
    # Air intake: a deep duct with a modelled grille
    g = rounded(sym([(.344, 0), (.343, .467), (.302, .514), (.224, .518), (.181, .474), (.162, .108), (.160, 0)]), [0, .05, .05, .04, .05, .1, 0, .1, .05, .04, .05, .05], 6)
    k = len(g)
    loft("grille_duct", [[on_front(y * f, .252 + (z - .252) * f, h) for z, y in g] for h, f in ((-.0005, 1), (.004, .992), (.012, .985), (.050, .97), (.130, .95))], "black_satin", "Aero", True, angle=50)
    add("grille_back", [on_front(y * .952, .252 + (z - .252) * .952, .128) for z, y in g] + [on_front(0, .252, .128)], [(i, (i + 1) % k, k) for i in range(k)], "black", "Aero")
    honeycomb("grille_mesh", [(y * .985, .252 + (z - .252) * .985) for z, y in g], lambda y, z, h: on_front(y, z, .040 + h), "black_satin", "Aero", .0125, .0017, .009, 1.7)
    for i, y in enumerate((-.16, .16)):
        tube(f"grille_strut_{i + 1}", [on_front(y, z, .056) for z in (.163, .25, .343)], .0035, "black_satin", "Aero", 8)
    # Light blades in the fascia
    for s, nm in SIDES:
        ys = np.linspace(.50, .695, 14)
        for part, z0, z1, h, mat in (("front_drl", .4055, .4095, .003, "drl"), ("front_blade_light", .3960, .4015, .005, "lamp_dark")):
            v = [on_front(s * y, z + .013 * (y - .62) / .2, dh) for y in ys for z, dh in ((z0, h), (z1, h), (z1, h + .012), (z0, h + .012))]
            f = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(13) for j in range(4)] + [(0, 1, 2, 3), (52, 53, 54, 55)]
            add(f"{part}_{nm}", v, f, mat, "Lights")
    bonnet_ducts()
    louvres()
    # Side skirts: a ledge that steps up towards the rear wheel
    xs = np.linspace(1.50, 3.092, 40)
    v = []
    for x in xs:
        y, q = max(side_y(x, z) for z in (.125, .15, .175, .204)), .022 * min(1, max(0, (x - 2.62) / .06))
        v += [(x, .70, .094), (x, y + .026, .094), (x, y + .034, .106), (x, y + .022 + q * .3, .124 + q), (x, y + .003, .204), (x, .70, .204)]
    f = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(39) for j in range(6)] + [tuple(range(6)), tuple(range(234, 240))]
    for s, nm in SIDES:
        bevel(add(f"side_skirt_{nm}", v if s > 0 else flip(v), f, "black_satin", "Aero", 25), .003)
    for nm, poly, y0, y1 in (
        ("front_blade_fwd", [(.432, .14), (.448, .22), (.500, .420), (.522, .500), (.545, .512), (.632, .508), (.616, .36), (.612, .22), (.622, .11)], .80, .938),
        ("front_blade_aft", [(1.322, .523), (1.461, .522), (1.476, .500), (1.500, .35), (1.548, .10), (1.392, .10), (1.388, .25), (1.384, .36), (1.362, .46)], .918, .936),
        ("front_blade_step", [(1.44, .499), (1.501, .498), (1.535, .439), (1.588, .221), (1.604, .10), (1.42, .10)], .898, .919),
        ("front_blade_strut", [(1.395, .402), (1.395, .414), (1.505, .414), (1.505, .402)], .74, .915),
        ("front_blade_foot", [(1.400, .098), (1.400, .150), (1.560, .165), (1.585, .098)], .74, .915)):
        slab(nm, rounded(poly, .012 if len(poly) > 4 else .003, 4), "y", y0, y1, "black_satin", "Aero", .007 if len(poly) > 4 else .003, True)
    poly = rounded([(3.795, .13), (3.850, .30), (3.858, .43), (3.810, .560), (3.735, .632), (3.900, .600), (3.985, .475), (4.030, .29), (4.075, .24), (4.02, .16)], [.012, .25, .25, .20, .02, .20, .20, .10, .012, .012], 8)
    for s, nm in SIDES:
        o = patch(f"rear_blade_{nm}", poly, lambda x, z: (x, s * (side_y(x, max(z, .24)) + .020), z), "black_satin", "Aero", .03)
        flip_out(o, s)
        m = o.modifiers.new("Solidify", "SOLIDIFY")
        m.thickness, m.offset = .05, -1
        bevel(o, .006, 3)
    # Roof fins on a flat foot, highest just before the blunt rear end
    for s, nm in SIDES:
        xs = np.linspace(2.700, 3.175, 34)
        base, blade = [], []
        for x in xs:
            u, y = (x - xs[0]) / (xs[-1] - xs[0]), .505 - .02 * (x - 2.72)
            p = Vector((x, y, top_z(x, y)))
            q, w = [lift(p + Vector((0, k, 0)), .0045) for k in (-.0145, .0145)], [lift(p + Vector((0, k, 0)), -.002) for k in (-.0165, .0165)]
            base.append([w[0], q[0], q[1], w[1]])
            h = .043 * math.sin(math.pi / 2 * min(1, max(0, u - .045) / .36)) * min(1, max(0, .955 - u) / .018) ** .5
            c = lift(p, 0)
            blade.append([c + Vector((0, -.0045, 0)), c + Vector((0, -.0028, h)), c + Vector((0, -.0012, h + .0016)), c + Vector((0, .0012, h + .0016)), c + Vector((0, .0028, h)), c + Vector((0, .0045, 0))])
        for part, rows in (("base", base), ("blade", blade)):
            v = [tuple(p) for r in rows for p in r]
            k = len(rows[0])
            add(f"roof_fin_{part}_{nm}", v if s > 0 else flip(v), [(a * k + b_, a * k + b_ + 1, a * k + k + b_ + 1, a * k + k + b_) for a in range(len(rows) - 1) for b_ in range(k - 1)] + [tuple(range(k)), tuple(range(len(v) - k, len(v)))], "black_satin", "Aero", 40)
    wing()
    ducktail()
    diffuser()


def bonnet_ducts():
    """Outlet of the central radiator: a deep duct, a raised lip in front and a fin that rises towards the rear on the inner side."""
    rim = [Vector((x, y, top_z(x, y) - .001)) for x, y in DUCT]
    recess("bonnet_duct", rim, (-.35, 0, -1), .105, "black_satin", "black", .90, True)
    c = np.mean(DUCT, 0)
    poly = [tuple(c + (np.array(p) - c) * .92) for p in DUCT]

    def z(x, y, h):
        return (x, y, top_z(x, y) + h)

    def both(name, v, f, mat="black_satin", angle=50):
        for s, nm in SIDES:
            add(f"{name}_{nm}", v if s > 0 else flip(v), f, mat, "Aero", angle)
    for s, nm in SIDES:
        honeycomb(f"bonnet_mesh_{nm}", poly, lambda x, y, h, s=s: (x - .022, s * y, top_z(x, y) - .066 - h), "black_satin", "Aero", .0125, .0016, .008)
    # Lip
    rows = []
    for u in np.linspace(0, 1, 26):
        y = .102 + .262 * u
        x0, e = .355 + .054 * (y - .098) / .267 + .02 * max(0, (u - .9) / .1) ** 2, min(1, (1 - u) / .10) ** .5 if u > .9 else 1
        rows.append([z(x0 + dx, y, h * (e if h > 0 else 1)) for dx, h in ((.000, -.004), (.002, .003), (.008, .009), (.020, .0145), (.038, .0165), (.056, .013), (.070, .004), (.078, -.012), (.080, -.055))])
    m = len(rows[0])
    both("bonnet_duct_lip", [p for r in rows for p in r], [(i * m + j, i * m + j + 1, i * m + m + 1 + j, i * m + m + j) for i in range(25) for j in range(m - 1)])
    # Fin
    rows = []
    for u in np.linspace(0, 1, 26):
        x, yi, yo = .356 + .462 * u, .100 + .034 * u, .166 + .022 * u
        h = .0415 * u ** .85 + .003
        rows.append([z(x, yi, -.004), z(x, yi + .0006, h * .55), z(x, yi + .004, h * .92), z(x, yi + .012, h), z(x, (yi + yo) / 2, h * 1.02), z(x, yo - .006, h * .99), z(x, yo, h * .90), z(x, yo + .0005, h * .80), z(x, yo - .003, h * .72), z(x, yo - .006, -.050), z(x, yi, -.050)])
    m = len(rows[0])
    both("bonnet_fin", [p for r in rows for p in r], [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(25) for j in range(m)] + [tuple(range(m)), tuple(range(25 * m, 26 * m))])
    # Stepped guide vanes on its open side
    for k, (x1, out, top) in enumerate(((.776, .016, .62), (.742, .032, .22), (.704, .046, -.25))):
        rows = []
        for u in np.linspace(0, 1, 16):
            x = .44 + (x1 - .44) * u
            w = (x - .356) / .462
            yo, h = .166 + .022 * w - .008, (.0415 * w ** .85 + .003) * top
            e = min(1, u / .3) * min(1, (1 - u) / .06 + .55)
            rows.append([z(x, yo, h - .002), z(x, yo + out * e, h - .0035), z(x, yo + out * e + .0015, h - .006), z(x, yo + out * e, h - .0085), z(x, yo, h - .010)])
        both(f"bonnet_vane{k + 1}", [p for r in rows for p in r], [(i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j) for i in range(15) for j in range(5)] + [tuple(range(5)), tuple(range(75, 80))])
    # Webs that tie the vanes together
    for k, x in enumerate((.52, .60, .68)):
        w = (x - .356) / .462
        yo, h = .166 + .022 * w - .008, .0415 * w ** .85
        v = [z(x + d, y_, hh) for d in (0, .0025) for y_, hh in ((yo, h * .80), (yo + .020, h * .10), (yo + .044, -h * .30), (yo + .044, -.050), (yo, -.050))]
        both(f"bonnet_web{k + 1}", v, [tuple(range(5)), tuple(range(5, 10))] + [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)])


LOUVRE = [(.948, .778, .818), (.905, .826, .785), (.872, .862, .755), (.862, .882, .730), (.930, .884, .737), (1.005, .884, .742), (1.075, .880, .745), (1.128, .872, .748),
          (1.152, .838, .785), (1.182, .806, .808), (1.232, .768, .822), (1.160, .766, .822), (1.050, .768, .820)]


def louvre_cut(b):
    """Opening on top of the front arch."""
    d = Vector((0, .50, .866))
    ring_ = [lift(p, 0) for p in curve([*LOUVRE, LOUVRE[0]], 4)[:-1]]
    k = len(ring_)

    def solid(g):
        c = sum(ring_, Vector()) / k
        v = [p + d * h for h in (-.10, .12) for p in ring_] + [c - d * .10, c + d * .12]
        return v, [(i, (i + 1) % k, 2 * k) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k + 1) for i in range(k)] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    b.cut(None, None, 0, 0, both=True, solid=solid)
    return ring_


def louvres():
    """Vents on top of the front arches: two fins that open towards the rear above a grille, and a band that follows the arch."""
    ring_ = [lift(p, 0) for p in curve([*LOUVRE, LOUVRE[0]], 4)[:-1]]
    recess("arch_louvre", [p - Vector((0, .0004, .0008)) for p in ring_], (0, -.50, -.866), .052, "black_satin", "black", .93, True)
    C = curve([(.944, .772, .822), (.900, .826, .788), (.868, .862, .757), (.856, .886, .727)])
    A = curve([(1.096, .768, .820), (1.040, .824, .796), (1.008, .857, .770), (.996, .881, .748)])
    B = curve([(1.202, .766, .823), (1.156, .822, .798), (1.128, .852, .772), (1.116, .878, .750)])
    n = len(A)

    def both(name, v, f, mat="black_satin", angle=40):
        v = [tuple(p) for p in v]
        for s, nm in SIDES:
            add(f"{name}_{nm}", v if s > 0 else flip(v), f, mat, "Aero", angle)
    tube_ = lambda k, r: [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(r - 1) for j in range(k)] + [tuple(range(k)), tuple(range((r - 1) * k, r * k))]
    # Fins: flush at the front edge, raised at the rear edge, 3 mm thick
    for part, P, Q, h0, h1 in (("front", C, A, .0012, .0190), ("rear", A, B, -.0060, .0185)):
        v, m = [], 9
        for i, (p, q) in enumerate(zip(P, Q)):
            u = i / (n - 1)
            top = [lift(p.lerp(q, t), h0 + (h1 - h0) * max(0, t) ** .85) for t in np.linspace(0 if part == "front" else -.08, 1, m)]
            under = [lift(p.lerp(q, t), h0 + (h1 - h0) * max(0, t) ** .85 - .0032 - .004 * (1 - t)) for t in np.linspace(1, 0 if part == "front" else -.08, m)]
            v += top + under
        both(f"arch_louvre_{part}", v, tube_(2 * m, n))
    # Side walls carry the fins at their upper end
    for k, (P, Q) in enumerate(((C, A), (A, B))):
        w = []
        for t in np.linspace(.05, 1, 9):
            p = P[0].lerp(Q[0], t)
            hh = (.0012 + .0178 * t ** .85) if k == 0 else (-.006 + .0245 * t ** .85)
            w += [lift(p + Vector((0, a, 0)), h) for a, h in ((-.0015, -.012), (-.0015, hh), (.0015, hh), (.0015, -.012))]
        both(f"arch_louvre_cheek{k + 1}", w, tube_(4, 9))
    # Grille in the openings
    ys = [(p.x, p.y) for p in ring_]
    c = np.mean(ys, 0)
    poly = [tuple(c + (np.array(p) - c) * .955) for p in ys]
    for s, nm in SIDES:
        def lay(x, y, h, s=s):
            q = Vector((x, y, top_z(x, y)))
            return (q.x, s * (q.y - .5 * (.026 + h)), q.z - .866 * (.026 + h))
        honeycomb(f"arch_louvre_mesh_{nm}", poly, lay, "black_satin", "Aero", .0105, .0014, .006)
    # Band along the arch
    low = curve([(.846, .894, .716), (.880, .899, .722), (1.004, .902, .726), (1.130, .900, .722), (1.222, .906, .694), (1.285, .914, .655), (1.318, .918, .622)], 7)
    up = curve([(.858, .886, .729), (.900, .884, .741), (1.004, .880, .750), (1.120, .876, .752), (1.216, .888, .722), (1.284, .906, .672), (1.324, .917, .627)], 7)
    v = []
    for i, (p, q) in enumerate(zip(low, up)):
        u = i / (len(low) - 1)
        e = min(1, u / .08 + .15, (1 - u) / .16 + .08)
        v += [lift(p.lerp(q, t), h) for t, h in ((0, -.0012), (.03, .0035 * e), (.12, .0065 * e), (.5, .0085 * e), (.9, .0105 * e), (.985, .0085 * e), (1.0, .003 * e), (1.02, -.010 if .14 < u < .60 else -.0012))]
    both("arch_louvre_band", v, tube_(8, len(low)))


def wing():
    w = .815
    v, f = prism(foil(4.050, 1.158, 4.350, 1.178, .044, .024), "y", -w, w)
    add("wing_main", v, f, "carbon", "Aero", 50)
    v, f = prism(foil(4.306, 1.208, 4.478, 1.300, .020, .012), "y", -w, w)
    add("wing_flap", v, f, "carbon", "Aero", 50)
    plate = rounded([(4.013, 1.128), (4.077, 1.251), (4.110, 1.286), (4.179, 1.309), (4.477, 1.331), (4.493, 1.316), (4.486, 1.268), (4.376, 1.193), (4.262, 1.140), (4.147, 1.130)],
                    [.012, .08, .05, .05, .01, .008, .03, .1, .1, .1])
    slab("wing_endplate", plate, "y", w, w + .012, "black_satin", "Aero", .003, True)
    # Swan necks: a broad raked leg, a thin rear leg and the hook over the wing
    leg = rounded([(3.865, .84), (3.917, .989), (3.989, 1.158), (4.041, 1.261), (4.077, 1.296), (4.122, 1.309), (4.215, 1.292), (4.240, 1.240), (4.205, 1.218), (4.188, 1.250), (4.140, 1.262), (4.108, 1.215), (4.080, 1.150), (4.022, .973), (3.975, .84)],
                  [0, .3, .3, .06, .05, .05, .03, .01, .01, .02, .03, .05, .2, .2, 0])
    slab("wing_neck", leg, "y", .246, .272, "black_satin", "Aero", .004, True)
    slab("wing_neck_rear_leg", rounded([(4.083, .84), (4.083, .949), (4.062, 1.085), (4.086, 1.180), (4.112, 1.148), (4.128, .914), (4.130, .84)], [0, .1, .1, .01, .05, .1, 0]), "y", .250, .268, "black_satin", "Aero", .003, True)
    for s, nm in SIDES:
        for i, (x, z) in enumerate(((3.985, 1.075), (4.022, 1.160), (4.080, 1.262))):  # screws in the neck
            revolve(f"wing_neck_screw_{nm}{i + 1}", (x, s * .272, z), (0, s, 0), [(.0085, -.002), (.0085, .0016), (.0055, .0022), (.0045, .0004)], "chrome_satin", "Aero", 24)
        # Clevis that carries the main plane, and the link that tilts the flap
        for i, y in enumerate((.238, .280)):
            slab(f"wing_clevis_{nm}{i + 1}", rounded([(4.126, 1.165), (4.141, 1.232), (4.191, 1.252), (4.224, 1.232), (4.231, 1.170)], .010), "y", *sorted((s * (y - .0025), s * (y + .0025))), "chrome_satin", "Aero", .001)
        tube(f"wing_clevis_pin_{nm}", [(4.184, s * .230, 1.236), (4.184, s * .288, 1.236)], .0060, "chrome", "Aero", 16)
        tube(f"wing_flap_link_{nm}", [(4.238, s * .259, 1.204), (4.298, s * .259, 1.206), (4.328, s * .259, 1.212)], .0055, "chrome_satin", "Aero", 12)
        slab(f"wing_flap_bracket_{nm}", rounded([(4.306, 1.192), (4.312, 1.222), (4.368, 1.250), (4.374, 1.226)], .006), "y", *sorted((s * .254, s * .264)), "black_satin", "Aero", .001)
    # Tone-on-tone word under the flap
    a, d = Vector((4.306, 1.205)), Vector((.175, .087))
    m = Vector((-d.y, d.x)).normalized()

    def under(u, q):
        k = .16 + .62 * q
        p = a + d * k - m * (.012 * math.sin(math.pi * k) + (.020 * 2.67 * (math.sqrt(k) - k) + .0015) / 2 + .0007)
        return (p.x, u, p.y)
    lettering("wing_word", "PORSCHE", under, 1, .118, .19, "lamp_gloss", "Aero", .42, 0, .03)
    # Pod below the main plane that hides the flap mechanism
    v, n, k = [], 25, 14
    for y in np.linspace(-.35, .35, n):
        e = (1 - abs(y / .352) ** 6) ** .5
        v += [(4.191 + c * .085, y, 1.150 + d * .016 * e - .026) for c, d in ring(k, 1)]
    f = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    add("wing_pod", v, f, "black_satin", "Aero", 50)


def ducktail():
    """Fixed spoiler between the lid and the light strip: hollow on top, with a sharp lip and short ends."""
    v, rows, m = [], [], 10
    ys = sorted({round(float(q), 4) for q in [*np.linspace(-.44, .44, 45), *[k * a for k in (1, -1) for a in np.linspace(.445, .525, 17)]]})
    for y in ys:
        a = abs(y)
        e = min(1, max(0, (.520 - a) / .060))
        e = e * e * (3 - 2 * e)
        lip = 4.455 - .088 * (min(a, .46) / .457) ** 2 - .130 * max(0, (a - .452) / .068) ** 1.5
        x0, foot = 4.030 - .02 * (a / .5) ** 2, lip - .024
        at = lambda k: x0 + (foot - x0) * k
        base = lambda x: top_z(min(x, 4.40), y)
        top = .913 - .004 * (a / .457) ** 2
        rows.append(len(v))
        v += [(x0, y, base(x0) - .006), (at(.30), y, base(at(.30)) + .003 * e - .004 * (1 - e)), (at(.55), y, base(at(.55)) + .012 * e - .004 * (1 - e)), (at(.80), y, base(at(.80)) + (top - .010 - base(at(.80))) * e * .70 - .004 * (1 - e)),
              (at(.95), y, base(at(.95)) + (top - .003 - base(at(.95))) * e - .004 * (1 - e)), (lip, y, base(lip) + (top - base(lip)) * e - .005 * (1 - e)), (lip + .005, y, base(lip) + (top - .005 - base(lip)) * e - .008 * (1 - e)),
              (lip - .010, y, base(lip) + (top - .030 - base(lip)) * e - .010 * (1 - e)), (lip - .112 + .030 * (a / .46) ** 2, y, base(lip - .112 + .030 * (a / .46) ** 2) + .001 * e - .012 * (1 - e)), (lip - .135, y, base(lip - .135) - .022)]
    f = [(a + i, a + (i + 1) % m, b + (i + 1) % m, b + i) for a, b in zip(rows, rows[1:]) for i in range(m)] + [tuple(range(m)), tuple(range(rows[-1], rows[-1] + m))]
    add("ducktail", v, f, "paint", "Aero", 48)
    seam("engine_lid_seam", [(3.938, .455, .90), (3.98, .512, .885), (4.037, .591, .861), (4.078, .655, .827), (4.101, .684, .797)])
    seam("bumper_seam", [(3.884, .827, .777), (3.82, .858, .772), (3.735, .885, .762)])


def diffuser():
    # Raised frame around the opening, with a pocket behind it
    dense = lambda pts: rounded([(z, -y) for z, y in reversed(pts)] + pts[1:], [0, .06, .06, .05, .04, 0, .04, .05, .06, .06, 0], 7)
    inner, outer = dense(MOUTH), dense(MOUTH_RIM)
    rows = []
    for (zi, yi), (zo, yo) in zip(inner, outer):
        xi, xo = on_rear(0)(yi, max(zi, .20))[0], on_rear(0)(yo, max(zo, .20))[0]
        mix = lambda k: (yo + (yi - yo) * k, zo + (zi - zo) * k)
        rows.append([(xo - .006, *mix(-.05)), (xo + .003, *mix(.04)), (xo + .010, *mix(.30)), (xi + .017, *mix(.80)), (xi + .018, *mix(.93)), (xi + .013, *mix(1)), (xi - .030, *mix(1.02)), (4.20, *mix(1.10))])
    loft("diffuser_frame", rows, "black_satin", "Aero", angle=40)
    # The tunnel rises to a dark slot under the frame; the middle stays lower for the tailpipes
    ramp = lambda x, y: min(.150 + .166 * (max(0, x - 4.07) / .435) ** 1.45, 9 if abs(y) > .150 else .226)
    reach = lambda y: 4.505 - .075 * min(1, max(0, (abs(y) - .33) / .30))
    xs, ys = np.linspace(4.07, 4.505, 22), [-.640, -.615, -.50, -.40, -.30, -.20, -.1505, -.1495, -.07, 0, .07, .1495, .1505, .20, .30, .40, .50, .615, .640]
    solidify(loft("rear_diffuser", [[(4.07 + (x - 4.07) * (reach(y) - 4.07) / .435, y, ramp(x, y)) for y in ys] for x in xs], "black_satin", "Aero", angle=30), .008)
    for s, nm in SIDES:
        side_ = [(4.10, .150), (4.33, .200), (4.350, .222), (4.425, .305), (4.440, .335), (4.10, .345)]
        slab(f"diffuser_end_{nm}", side_, "y", *sorted((s * .634, s * .642)), "black_satin", "Aero", .001)
        slab(f"exhaust_wall_{nm}", [(4.25, .20), (4.505, .222), (4.505, .372), (4.25, .372)], "y", *sorted((s * .150, s * .154)), "black_satin", "Aero", .001)
        for i, y in enumerate((.164, .308, .440, .560)):
            deep = (1, 1, 1, .72)[i]
            line = [(x, ramp(x, y + 1)) for x in np.linspace(4.12, 4.500, 9)]
            c = reach(y) - 4.505
            slab(f"diffuser_fin_{nm}{i + 1}", [(px + c * (px > 4.2), pz) for px, pz in line + [(4.500, .300), (4.484, .316 - .030 * deep), (4.440, .316 - .104 * deep), (4.424, .316 - .116 * deep), (4.400, .316 - .120 * deep), (4.13, .145)]], "y", *sorted((s * (y - .0035), s * (y + .0035))), "black_satin", "Aero", .0015)
    slab("diffuser_back", [(.215, -.64), (.215, .64), (.42, .64), (.42, -.64)], "x", 4.300, 4.304, "black", "Aero", .001)
    slab("exhaust_surround", [(.215, -.152), (.215, .152), (.375, .152), (.375, -.152)], "x", 4.36, 4.375, "black", "Aero")
    for s, nm in SIDES:  # blade that closes the bumper corner
        rows = []
        for t in np.linspace(0, 1, 26):
            y, z = .842 - .118 * t ** 1.15, .252 + .020 * t
            x = on_rear(0)(y, z)[0]
            n = Vector((.55 + .3 * t, .80 - .3 * t)).normalized() * .030 * min(1, (1 - t) / .25) ** .6
            rows.append([(x + n.x * k, s * (y + n.y * k), z + h) for k, h in ((-.3, .012), (.55, .008), (1, .003), (1, -.003), (.5, -.007), (-.3, -.010))])
        loft(f"rear_winglet_{nm}", rows, "black_satin", "Aero", True, True, 50)
        turn = Matrix.Translation((4.556, s * .0605, .302)) @ Matrix.Rotation(math.radians(90), 4, "Z")
        o = lathe(f"exhaust_{nm}", [(.0455, .0015), (.0475, 0), (.0498, .0012), (.0508, .005), (.0505, .20), (.0440, .20), (.0445, .012)], "titanium", "Body", 72)
        o.matrix_world = turn
        o = lathe(f"exhaust_baffle_{nm}", [(.0440, .105), (.0260, .118), (.0245, .180), (.0270, .180), (.0285, .122), (.0440, .110)], "titanium", "Body", 48)
        o.matrix_world = turn
        o = lathe(f"exhaust_core_{nm}", [(0, .150), (.0245, .150)], "black", "Body", 32, False)
        o.matrix_world = turn
    plate_recess()


def plate_recess():
    """Panel for the number plate, deep at the top and level with the bumper at the bottom."""
    (z1, y1), (z0, y0) = PLATE
    back = lambda z: 4.496 + (z1 - z) * .150
    rim = resample([(-y1, z1), (y1, z1), (y0, z0), (-y0, z0)], .02)
    rows = [[(on_rear(-.002)(y, z)[0], y, z) for y, z in rim], [(on_rear(-.007)(y, z)[0], y * .994, z + (.50 - z) * .010) for y, z in rim]]
    rows += [[(min(back(z), on_rear(-.008)(y, z)[0]), y * .955, z + (.497 - z) * (.07 if z > .5 else .02)) for y, z in rim]]
    loft("plate_recess_wall", rows, "black_satin", "Aero", True, angle=30)
    add("plate_recess_floor", rows[-1], [tuple(range(len(rim)))], "black_satin", "Aero", 30)


# ---------------------------------------------------------------- body details
def trimmings():
    o = lettering("rear_wordmark", "PORSCHE", lay_at(on_rear(.0092), .7560), .0190, .0470, .0056, "black_satin", "Body", .69, 0, .15)
    flip_out(o, 1, 0)
    solidify(o, .008)
    bevel(o, .0007)
    logo("rear_badge", lambda u, z, h: on_rear(.0006 + h)(u - .105, .714 + z), .210, "decal", "Body", .0004)
    # Number plate
    p = 4.5145
    slab("number_plate", rounded([(.437, -.26), (.437, .26), (.547, .26), (.547, -.26)], .008), "x", p + .002, p + .006, "plate", "Body", .001)
    lettering("number_plate_text", "GT3 RS", lambda u, z: (p + .0072, .022 + u, .457 + z), .070, .044, .0105, "decal", "Body", .42)
    slab("number_plate_band", rounded([(.4395, -.2575), (.4395, -.2170), (.5445, -.2170), (.5445, -.2575)], .005), "x", p + .0055, p + .0066, "plate_blue", "Body", .0002)
    lettering("number_plate_country", "P", lambda u, z: (p + .0072, -.2372 + u, .449 + z), .021, .014, .0036, "plate", "Body", .3)
    for i in range(12):
        a = math.pi / 6 * i
        star = [(p + .0070, -.2372 + .0125 * math.sin(a) + r * math.sin(b_), .517 + .0125 * math.cos(a) + r * math.cos(b_)) for b_, r in ((math.pi / 5 * j, .0026 if j % 2 == 0 else .0011) for j in range(10))]
        add(f"number_plate_star{i + 1}", star, [tuple(range(10))], "gold", "Body")
    rim = [(z, y) for z, y in rounded([(.437, -.26), (.437, .26), (.547, .26), (.547, -.26)], .008)]
    tube("number_plate_rim", [(p + .0062, y, z) for z, y in rim], .0014, "decal", "Body", 6, True)
    slab("rear_camera", rounded([(.5585, -.020), (.5585, .020), (.5700, .016), (.5700, -.016)], .004), "x", 4.480, 4.512, "trim", "Body", .002)
    revolve("rear_camera_lens", (4.512, 0, .564), (1, 0, -.35), [(.0050, 0), (.0046, .0016), (.0030, .0022)], "lens_core", "Body", 24)

    def disc(name, lay, a0, b0, r):  # round shut line of a sensor or cover
        v = [lay(a0 + a * q, b0 + b_ * q) for q in (r, r + .0013) for a, b_ in ring(32, 1)]
        add(name, v, [(i, (i + 1) % 32, (i + 1) % 32 + 32, i + 32) for i in range(32)], "decal", "Body")
    for i, y in enumerate((-.66, -.335, .335, .66)):
        disc(f"rear_sensor_{i + 1}", on_rear(.0006), y, .515, .0105)
    for i, y in enumerate((-.60, -.24, .24, .60)):
        disc(f"front_sensor_{i + 1}", lambda a, b_: on_front(a, b_, -.0008), y, .372 if abs(y) < .5 else .385, .0105)
    disc("rear_tow_cover", on_rear(.0006), .400, .478, .0240)
    tail_lamps()
    bonnet_crest()
    for s, nm in SIDES:
        side = on_side(s)
        fs = -1 if s > 0 else 1  # text runs to the front on the right side, to the rear on the left
        # The left side is the mirror image in position, not in reading direction
        turn = lambda x: x
        band = rounded([(2.996, .392), (2.40, .388), (1.592, .353), (1.604, .276), (2.409, .296), (2.734, .303), (2.968, .300), (2.985, .318)], [.01, .3, .012, .012, .3, .3, .03, .03])
        patch(f"side_stripe_{nm}", [(turn(x), z) for x, z in band], on_side(s, .0004), "decal", "Body")
        x0 = 2.855 if s > 0 else 1.785
        logo(f"side_name_{nm}", lambda u, z, h: on_side(s, h)(x0 + fs * u, .286 + z), 1.092, "paint", "Body", .0009, "decal")
        # Door handle in its recess
        v = [side(2.615 + c, .705 + d) for c, d in ring(40, .128, .031)]
        add(f"door_handle_recess_{nm}", v, [tuple(range(40))], "paint_dark", "Body")
        v, n, k = [], 21, 14
        for i in range(n):
            u = 2 * i / (n - 1) - 1
            r = max(.02, (1 - abs(u) ** 3.2)) ** .5
            x = 2.625 + u * .135
            v += [(x, s * (side_y(x, .706) + .008 + .016 * (1 - u * u) + c * .010 * r), .708 + d * .0135 * r) for c, d in ring(k, 1)]
        add(f"door_handle_{nm}", v, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple(range((n - 1) * k, n * k))], "paint", "Body", 50)
        mirror(s, nm)
        lettering(f"wing_badge_{nm}", "RS", lambda u, z: (4.26 + fs * u, s * .8285, 1.215 + z), .046, .050, .009, "letters", "Aero", .35, .35)
    # Shut line between bumper and fender
    seam("nose_seam", NOSE_SEAM)
    # Fuel filler on the right fender
    c = lift((1.338, .800, .790), 0)
    n = (lift(c, .01) - c).normalized()
    a = n.cross(Vector((1, 0, 0))).normalized()
    e = a.cross(n)
    v = []
    for r in (.0830, .0852):
        v += [surf(c + e * x * r + a * y * r + n * .2, -n) + n * .0008 for x, y in ring(64, 1)]
    add("fuel_filler_seam", v, [(i, (i + 1) % 64, (i + 1) % 64 + 64, i + 64) for i in range(64)], "decal", "Body")
    # Tow cover on the nose
    v = [on_front(.322 + y * r, .438 + z * r, -.0008) for r in (.0225, .0240) for y, z in ring(40, 1)]
    add("tow_cover_seam", v, [(i, (i + 1) % 40, (i + 1) % 40 + 40, i + 40) for i in range(40)], "decal", "Body")
    # Wipers
    for i, (x0, y0, x1, y1) in enumerate(((1.475, -.10, 1.640, .54), (1.485, -.52, 1.500, .02))):
        n = 14
        path = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, n)]
        tube(f"wiper_{i + 1}", [(x, y, top_z(x, y) + .012 + .010 * math.sin(math.pi * k / (n - 1))) for k, (x, y) in enumerate(path)], .0055, "black_satin", "Body", 8)
        tube(f"wiper_blade_{i + 1}", [(x + .006, y, top_z(x + .006, y) + .004) for x, y in path[2:]], .004, "rubber", "Body", 6)
    engine_cover()


def tail_lamps():
    """What shows through the dark lens: a clear light guide that sweeps inwards, fine slats and red lines below the light bar."""
    for s, nm in SIDES:
        lay = lambda h: lambda y, z: on_rear(h)(s * y, z)
        guide = [Vector((p[0], p[1])) for p in curve([Vector((*p, 0)) for p in ((.795, .7755), (.790, .7540), (.773, .7330), (.738, .7235), (.680, .7230), (.600, .7270), (.530, .7345), (.492, .7395))], 9)]
        flat = [(p.x, p.y) for p in guide]
        for tag, w, h, mat in (("frame", .0120, .0010, "lamp_dark"), ("guide", .0080, .0018, "light_clear")):
            solidify(ribbons(f"tail_lamp_{tag}_{nm}", [flat], lay(h), w, mat, "Lights", .004), .0012, 0)
        ribs = []
        for p, q in zip(guide, guide[1:]):  # ribbed optics
            n = Vector((-(q - p).y, (q - p).x)).normalized() * .0034
            k = max(1, round((q - p).length / .0042))
            ribs += [[tuple((p.lerp(q, i / k) + n * e)[:2]) for e in (-1, 1)] for i in range(k)]
        ribbons(f"tail_lamp_rib_{nm}", ribs, lay(.0027), .0011, "chrome", "Lights", .001)
        slats = [[(.776 - i * .0085, .7740 + i * .0010), (.768 - i * .0085, .7480)] for i in range(8)]
        ribbons(f"tail_lamp_slat_{nm}", slats, lay(.0014), .0020, "light_clear", "Lights", .001)
        for i in range(4):
            z = .7415 + i * .0058
            ribbons(f"tail_lamp_lamella_{nm}{i + 1}", [[(.500 + i * .002, z + .0065), (.590, z + .0030), (.690 + i * .004, z)]], lay(.0014), .0028, "lamp_red", "Lights", .004)
        ribbons(f"tail_lamp_signal_{nm}", [[(y, .7335 - .010 * (y - .52) / .18 + .006 * ((y - .52) / .18) ** 2) for y in np.linspace(.520, .700, 11)]], lay(.0016), .0018, "light_red", "Lights", .003)


def lay_at(lay, z0):
    return lambda u, z: lay(u, z0 + z)


def bonnet_crest():
    x0, h = .192, .066
    slope = math.hypot(1, (top_z(x0 + .03, 0) - top_z(x0 - .03, 0)) / .06)
    crest("crest", lambda a, c, hh: on_top(hh)(x0 + c * h / slope, -a * h * .80))


def mirror(s, nm):
    m, n = 28, 40
    c = Vector((1.920, .902, .913))
    sg = lambda q, e: math.copysign(abs(q) ** e, q)

    def shell(name, span, mat, t0=0, t1=1):
        """Strip of the housing between two angles, given for each position along it."""
        rows = []
        for t in t0 + (t1 - t0) * np.sin(np.pi / 2 * np.linspace(0, 1, m + 1)):
            rad = min(1, t / .10) ** .45 * max(0, 1 - t ** 3.2) ** .55  # blunt towards the car, pointed outside
            rows.append([(c.x + min(-.098 * rad * sg(math.cos(a), .80), .040) + .018 * t, s * (c.y - .108 + .222 * t),
                          c.z + .070 * rad * sg(math.sin(a), .88) - .004 + .012 * t) for a in np.linspace(*span(t), n)])
        loft(name, rows, mat, "Body", angle=60)
    edge = math.asin(-.30)
    low = lambda t: math.asin(max(-1, min(-.30, -.30 - .5 * (1 - t / .75))))  # the black wedge tapers outwards
    shell(f"mirror_cap_{nm}", lambda t: (edge, math.pi - edge), "paint")
    shell(f"mirror_wedge_front_{nm}", lambda t: (low(t), edge), "trim")
    shell(f"mirror_wedge_rear_{nm}", lambda t: (math.pi - edge, math.pi - low(t)), "trim")
    shell(f"mirror_base_{nm}", lambda t: (1.46 * math.pi, 2 * math.pi + low(t)), "paint", .10)
    shell(f"mirror_base_end_{nm}", lambda t: (1.46 * math.pi, 2 * math.pi + low(t)), "trim", 0, .10)
    shell(f"mirror_base_rear_{nm}", lambda t: (math.pi - low(t), 1.46 * math.pi), "trim")
    q = []
    for a, b_ in ring(48, 1):
        t = .50 + .43 * sg(a, .72)
        rad = min(1, t / .10) ** .45 * (1 - t ** 3.2) ** .55
        q.append((c.x + .0405 + .018 * t, s * (c.y - .108 + .222 * t), c.z - .004 + .012 * t + .063 * rad * sg(b_, .6)))
    mid = sum((Vector(p) for p in q), Vector()) / 48
    solidify(add(f"mirror_bezel_{nm}", [mid + (Vector(p) - mid) * 1.0 - Vector((.0003, 0, 0)) for p in q], [tuple(range(48))], "trim", "Body"), .004, 0)
    for p in range(48):
        q[p] = mid + (Vector(q[p]) - mid) * .95 + Vector((.0021, 0, 0))
    add(f"mirror_glass_{nm}", q, [tuple(range(48))], "mirror", "Glass")
    rows = []
    for x, y, z, lx, ly in ((1.918, .858, .892, .050, .062), (1.912, .852, .872, .050, .056), (1.900, .838, .850, .046, .044), (1.880, .816, .822, .042, .036), (1.868, .792, .796, .040, .032)):
        rows.append([(x + lx * sg(a, .75), s * (y + ly * sg(b_, .75)), z + .010 * b_) for a, b_ in ring(24, 1)])
    loft(f"mirror_arm_{nm}", rows, "trim", "Body", True, True, 60)


def engine_cover():
    """Black lid behind the glass: cooling mesh between raised ribs and the tall clear brake light in the middle."""
    def lay(x, y, h=0.):
        return Vector((x, y, top_z(x, y) - .0135 + h))
    front_x = lambda y: float(np.interp(abs(y), [0, .15, .36, .50], [3.672, 3.666, 3.626, 3.55]))

    def ridge(name, y, w, x0, x1, h, mat, col="Body", steps=22):
        """Rounded bar that runs along the car and melts into the lid at both ends."""
        rows = []
        for u in np.linspace(0, 1, steps):
            x, e = x0 + (x1 - x0) * u, h * min(1, u / .16, (1 - u) / .10) ** .6
            rows.append([lay(x, y - w, -.004), lay(x, y - w * .92, e * .7), lay(x, y - w * .60, e), lay(x, y + w * .60, e), lay(x, y + w * .92, e * .7), lay(x, y + w, -.004)])
        return loft(name, rows, mat, col, angle=35)
    for s, nm in SIDES:
        for i, (a, b_) in enumerate(((.084, .2085), (.2195, .400))):
            band = rounded([(front_x(a) + .030, s * a), (front_x(b_) + .034, s * b_), (3.955 - .5 * max(0, b_ - .30), s * b_), (3.985, s * a)], .012)
            patch(f"engine_vent_back_{nm}{i + 1}", band, lambda x, y: lay(x, y, .0012), "black", "Body", .05)
            honeycomb(f"engine_mesh_{nm}{i + 1}", band, lambda x, y, h: lay(x, y, .0052 - h), "black_satin", "Body", .0125, .0016, .0045)
            tube(f"engine_vent_edge_{nm}{i + 1}", [lay(x, y, .0032) for x, y in band], .0034, "black_satin", "Body", 8, True)
        for i, y in enumerate((.136, .214, .296)):
            ridge(f"engine_fin_{nm}{i + 1}", s * y, .0052, front_x(y) + .012, 4.010 - .1 * y, .024, "black_satin")
        # Bar across the ribs
        tube(f"engine_bar_{nm}", [lay(3.842 - .10 * (y / .4) ** 2, s * y, .010) for y in np.linspace(.078, .405, 14)], .0050, "black_satin", "Body", 10)
        ridge(f"engine_side_{nm}", s * .440, .012, 3.61, 3.93, .010, "black_satin")
        # Clear lamp tower with its reflector cells
        rows = []
        for u in np.linspace(0, 1, 20):
            x, e = 3.728 + .312 * u, .040 * min(1, u / .10, (1 - u) / .05) ** .5
            rows.append([lay(x, s * (.0305 + a), h) for a, h in ((-.0235, -.004), (-.0235, e * .80), (-.0185, e), (.0165, e), (.0235, e * .80), (.0240, -.004))])
        loft(f"third_brake_light_{nm}", rows, "light_clear", "Lights", angle=35)
        for i in range(9):
            x = 3.765 + i * .031
            slab(f"third_brake_cell_{nm}{i + 1}", [(x, s * .0305 - .018), (x, s * .0305 + .018), (x + .003, s * .0305 + .018), (x + .003, s * .0305 - .018)], "z", lay(x, 0, .030).z, lay(x, 0, .0412).z, "lamp_dark", "Lights", .0004)
    ridge("engine_spine", 0, .068, 3.690, 4.060, .012, "black_satin")


def wheels():
    for nm, x, s, r, w, rim in (("FR", FRONT_AXLE, 1, .350, .275, .269), ("FL", FRONT_AXLE, -1, .350, .275, .269),
                                ("RR", REAR_AXLE, 1, .367, .335, .281), ("RL", REAR_AXLE, -1, .367, .335, .281)):
        h, c = w / 2, Vector((x, s * ((.922 if x < 2 else .938) - w / 2), r))
        root = bpy.data.objects.new(f"wheel_{nm}", None)
        root.location, root.rotation_euler, root.empty_display_size = c, (0, 0, 0 if s > 0 else math.pi), .1
        collection("Wheels").objects.link(root)
        parts, mid = [], (rim + r) / 2
        tyre = [(rim - .004, h - .022), (rim + .008, h - .008), (rim + .014, h - .006), (mid, h), (mid + .012, h - .001), (r - .024, h - .010), (r - .010, h - .022), (r - .003, h - .036), (r, h - .052)]
        for g in (h * .50, h * .17, -h * .17, -h * .50):
            tyre += [(r, g + .0065), (r - .007, g + .005), (r - .007, g - .005), (r, g - .0065)]
        tyre += [(r, -h + .052), (r - .010, -h + .022), (r - .024, -h + .010), (mid, -h), (rim + .008, -h + .008), (rim - .004, -h + .022)]
        parts.append(lathe(f"tyre_{nm}", tyre, "rubber", "Wheels", 160))
        # Shoulder sipes
        v, f = [], []
        for k in range(72):
            t = 2 * math.pi * k / 72
            for sd in (1, -1):
                n0 = len(v)
                for y, rr in ((h * .56, r + .0006), (h - .050, r + .0006), (h - .032, r - .0015), (h - .018, r - .012)):
                    for dt in (-.0045, .0045):
                        a = t + dt + .05 * (y / h)
                        v.append((rr * math.cos(a), sd * y, rr * math.sin(a)))
                f += [(n0 + i, n0 + i + 1, n0 + i + 3, n0 + i + 2) for i in (0, 2, 4)]
        parts.append(add(f"tyre_sipes_{nm}", v, f, "black", "Wheels"))
        # Chequered flag on the shoulder, dissolving towards its ends
        v, f, dice = [], [], np.random.default_rng(7)
        for k in range(190):
            q = (k % 95) / 95
            for j in range(4):
                if q < .52 and (k + j) % 2 == 0 and dice.random() < 1.25 - abs(q - .26) * 3.6:
                    n0 = len(v)
                    for rr in (r - .037 + j * .0052, r - .0318 + j * .0052):
                        yy = float(np.interp(rr, [mid + .012, r - .024, r - .010], [h - .001, h - .010, h - .022])) + .0006
                        v += [(rr * math.cos(2 * math.pi * t / 190), yy, rr * math.sin(2 * math.pi * t / 190)) for t in (k, k + 1)]
                    f.append((n0, n0 + 1, n0 + 3, n0 + 2))
        parts.append(add(f"tyre_band_{nm}", v, f, "tyre_text", "Wheels"))
        size = "275/35 ZR 20" if x < 2 else "335/30 ZR 21"
        for k, (word, a0, hh) in enumerate((("MICHELIN", math.pi * .28, .0165), ("PILOT SPORT CUP 2 R", math.pi * .80, .0090), ("MICHELIN", -math.pi * .72, .0165), (size, -math.pi * .24, .0090))):
            q0 = rim + .024 - hh / 2 + (r - rim - .081) * .3
            lay = lambda u, q, a0=a0, q0=q0: ((q0 + q) * math.cos(a0 - u / mid), float(np.interp(q0 + q, [rim + .014, mid, mid + .012, r - .024], [h - .006, h, h - .001, h - .010])) + .0007, (q0 + q) * math.sin(a0 - u / mid))
            # Seen from outside (+y looking in) x runs to the left, so mirror the run
            parts.append(lettering(f"tyre_text_{nm}{k + 1}", word, lambda u, q, lay=lay: lay(-u, q), hh, hh * .86, hh * .23, "tyre_text", "Wheels", .45))
        lip = h - .014
        # Flange, then the barrel with its inner step behind the spokes
        parts.append(lathe(f"rim_{nm}", [(rim + .003, lip), (rim + .004, lip - .010), (rim - .012, lip - .026), (rim - .015, lip - .040), (rim - .027, lip - .044), (rim - .029, lip - .085), (rim - .030, -lip + .03), (rim + .004, -lip), (rim - .010, -lip),
                                         (rim - .040, -lip + .03), (rim - .039, lip - .088), (rim - .037, lip - .036), (rim - .024, lip - .032), (rim - .0205, lip - .020), (rim - .013, lip - .012), (rim - .011, lip - .0025), (rim - .0085, lip)], "wheel", "Wheels", 160))
        dish = .040 if x < 2 else .072
        parts += spokes(nm, rim, lip, dish)
        y0 = lip - dish
        parts.append(lathe(f"hub_{nm}", [(.0465, y0 + .008), (.0480, y0 + .0105), (.0525, y0 + .0105), (.0560, y0 + .008), (.0600, y0 + .001), (.0620, y0 - .012), (.0620, y0 - .045), (.0465, y0 - .045)], "wheel", "Wheels", 96))
        parts += centre_lock(nm, y0)
        # Valve on the barrel
        a = math.radians(96)
        u, c0 = Vector((math.cos(a), 0, math.sin(a))), Vector((math.cos(a) * (rim - .034), lip - .044, math.sin(a) * (rim - .034)))
        parts.append(revolve(f"valve_{nm}", c0, -u * .5 + Vector((0, 1, 0)), [(.0052, -.006), (.0052, .004), (.0040, .005), (.0040, .020), (.0032, .022)], "black_satin", "Wheels", 16))
        parts += brake_disc(nm, x)
        for o in parts:
            o.parent = root
        caliper(nm, x, s, c, .204 if x < 2 else .200)
        ra, v = (.374 if x < 2 else .392), []
        for t in np.linspace(.76 if x < 2 else -.35, math.pi + .35, 48):
            a, z = x + ra * math.cos(t), r + .007 + ra * math.sin(t)
            v += [(a, s * y, z) for y in (.52, side_y(a, max(.2, z)) - .012)]
        add(f"wheel_housing_{nm}", v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(47)] + [tuple(range(0, 96, 2))], "black", "Body", 60)


def spokes(nm, rim, lip, dish):
    """Forged star: seven Y spokes whose stems split again and join their neighbours, with a window beside the hub."""
    R, H = rim - .009, .0625
    P = lambda r, a: Vector((r * math.cos(a), r * math.sin(a)))
    step, half = 2 * math.pi / 7, math.pi / 14
    fork, join = .505 * R, .345 * R

    def side(a, b, wa, wb):
        """Edge of a bar from a to b, on its left, wa wide at a and wb at b."""
        n = (b - a).normalized()
        n = Vector((-n.y, n.x))
        return a + n * wa, b + n * wb

    def cross(p, q):
        (a, b), (c, d) = p, q
        u, w = b - a, d - c
        return a + u * ((c - a).cross(w) / u.cross(w))

    def rim_hit(p, r):
        a, u = p[0], (p[1] - p[0]).normalized()
        k = a.dot(u)
        return a + u * (-k + math.sqrt(k * k - a.length_squared + r * r))

    def arc(a, b, r, n):
        t0, t1 = math.atan2(a.y, a.x), math.atan2(b.y, b.x)
        t1 = t0 + (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
        return [P(r, t) for t in np.linspace(t0, t1, n)[1:-1]]
    holes, inner = [], R - .0085
    PW, VW, LW = .0062, .0092, .0098
    for k in range(7):
        t = math.pi / 2 + step * k
        V, W = P(fork, t), P(fork, t + step)
        J, I = P(join, t + step / 2), P(join, t - step / 2)
        # Between the two prongs of one spoke
        e1, e2 = side(V, P(inner, t - half), VW, PW), side(V, P(inner, t + half), -VW, -PW)
        tip, a, b = cross(e1, e2), rim_hit(e1, inner), rim_hit(e2, inner)
        holes.append(rounded([tuple(p) for p in [tip, a, *arc(a, b, inner, 9), b]], [.0045, .006, *[0] * 7, .006], 7))
        # Between neighbouring spokes, down to where their legs meet
        e1, e2 = side(V, P(inner, t + half), VW, PW), side(W, P(inner, t + step - half), -VW, -PW)
        g1, g2 = side(V, J, -LW, -LW), side(W, J, LW, LW)
        a, b = rim_hit(e1, inner), rim_hit(e2, inner)
        holes.append(rounded([tuple(p) for p in [cross(g1, g2), cross(e1, g1), a, *arc(a, b, inner, 9), b, cross(e2, g2)]], [.012, .026, .006, *[0] * 7, .006, .026], 9))
        # Window beside the hub
        g1, g2 = side(V, I, -LW, -LW), side(V, J, LW, LW)
        r1, r2 = side(P(H, t - step / 2), P(R, t - step / 2), .0085, .0085), side(P(H, t + step / 2), P(R, t + step / 2), -.0085, -.0085)
        h1, h2 = rim_hit(r1, H + .0015), rim_hit(r2, H + .0015)
        holes.append(rounded([tuple(p) for p in [cross(g1, g2), cross(g1, r1), h1, *arc(h1, h2, H + .0015, 7), h2, cross(g2, r2)]], [.007, .008, .006, *[0] * 5, .006, .008], 7))
    bowl = lambda r: lip - .0012 - dish * (1 - min(1, max(0, (r - .055) / (R - .055))) ** 1.55)
    holes = [h if sum(h[i - 1][0] * h[i][1] - h[i][0] * h[i - 1][1] for i in range(len(h))) > 0 else h[::-1] for h in holes]
    holes = [resample(h, .0045) for h in holes]
    outer, bore = ring(160, R), ring(64, .050)
    lay = lambda drop: lambda a, c: (a, bowl(math.hypot(a, c)) - drop, c)
    face = sheet(f"spokes_{nm}", outer, [outset(h, .0024) for h in holes] + [bore], lay(0), "wheel", "Wheels", .0095)
    flip_out(face, 1)
    # Chamfer and walls of every opening; the spokes get wider towards the back
    v, f = [], []
    for h in holes:
        k = len(h)
        rows = [(.0024, 0), (.0010, .0006), (0, .0022), (-.0002, .010), (-.0016, .024), (-.0006, .027)]
        n0 = len(v)
        for g, drop in rows:
            v += [lay(drop + max(0, .060 - math.hypot(*q)) * .1)(*q) for q in outset(h, g)]
        f += [(n0 + i * k + j, n0 + i * k + (j + 1) % k, n0 + i * k + k + (j + 1) % k, n0 + i * k + k + j) for i in range(len(rows) - 1) for j in range(k)]
    walls = add(f"spoke_edges_{nm}", v, f, "wheel", "Wheels", 40)
    back = sheet(f"spokes_back_{nm}", ring(80, R), [outset(h, -.0006) for h in holes] + [bore], lay(.027), "wheel", "Wheels", .03)
    flip_out(back, -1)
    return [face, walls, back]


def centre_lock(nm, y0):
    """Black splined nut, the ring with its fine print and the RS logo."""
    k, v = 120, []
    prof = ((.0458, -.030), (.0458, .0060), (.0440, .0085), (.0385, .0085), (.0375, .0070), (.0370, .0068), (.0355, .0115), (.0335, .0135), (.0285, .0140), (.0270, .0128), (.0005, .0128))
    for i, (rr, y) in enumerate(prof):
        for j in range(k):
            q = rr - (.0042 * (1 if j % 10 in (4, 5, 6) else .5 if j % 10 in (3, 7) else 0) if 5 < i < 8 else 0)
            v.append((q * math.cos(2 * math.pi * j / k), y0 + y, q * math.sin(2 * math.pi * j / k)))
    out = [add(f"centre_lock_{nm}", v, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(len(prof) - 1) for j in range(k)], "black_satin", "Wheels", 25)]
    lay = lambda u, z, h=0.: (-u, y0 + .0130 + h, z)
    old = set(bpy.data.objects)
    size = .0112
    logo(f"centre_lock_logo_{nm}", lambda u, z, h: lay(u - (6.45 + 9.92) / 2 * size, z - size / 2, h), size * LOGO_LENGTH, "chrome", "Wheels", .0002, parts=("rs",))
    for t0, word in ((math.pi / 2, "PORSCHE  CENTRE LOCK"), (-math.pi / 2, "600 NM  OPEN  LOCK")):
        lettering(f"centre_lock_print_{nm}{'A' if t0 > 0 else 'B'}", word, lambda u, q, t0=t0: ((.0400 + q) * math.cos(t0 + u / .041), y0 + .0088, (.0400 + q) * math.sin(t0 + u / .041)), .0026, .0021, .0005, "chrome_satin", "Wheels", .5)
    return out + [o for o in bpy.data.objects if o not in old]


def brake_disc(nm, x):
    """Drilled ceramic disc: two plates with real holes, cooling vanes between them, black bell on floating pins."""
    disc, out = .204 if x < 2 else .200, [lathe(f"brake_shield_{nm}", [(.030, .004), (.150, .004), (.192, -.004), (.192, -.006), (.150, .002), (.030, .002)], "black", "Wheels", 64)]
    r0, holes = .124, []
    for k in range(15):  # curved rows of holes
        for j in range(5):
            rr, a = r0 + .012 + (disc - r0 - .022) * j / 4, 2 * math.pi * (k + j * .21 + (.5 if j % 2 else 0)) / 15
            holes.append([(rr * math.cos(a) + p, rr * math.sin(a) + q) for p, q in ring(10, .0028)])
    for tag, y1, y2 in (("", .050, .040), ("_inner", .024, .014)):
        o = sheet(f"brake_disc{tag}_{nm}", ring(120, disc - .001), [ring(72, r0), *holes], lambda a, c, y=y1: (a, y, c), "disc", "Wheels", .02)
        flip_out(o, 1)
        out.append(o)
        out.append(lathe(f"brake_disc_edge{tag}_{nm}", [(disc - .001, y1), (disc, y1 - .001), (disc, y2), (r0, y2), (r0, y1)], "disc", "Wheels", 120, False))
        v, f = [], []
        for h in holes:
            n0 = len(v)
            v += [(p, y, q) for y in (y1, y2) for p, q in h]
            f += [(n0 + i, n0 + (i + 1) % 10, n0 + 10 + (i + 1) % 10, n0 + 10 + i) for i in range(10)]
        out.append(add(f"brake_disc_holes{tag}_{nm}", v, f, "disc", "Wheels", 50))
    v, f = [], []
    for k in range(40):
        a = 2 * math.pi * k / 40
        n0 = len(v)
        v += [((r0 + .003 + (disc - r0 - .006) * i / 5) * math.cos(a + .10 * i / 5), y, (r0 + .003 + (disc - r0 - .006) * i / 5) * math.sin(a + .10 * i / 5)) for i in range(6) for y in (.0405, .0235)]
        f += [(n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2) for i in range(5)]
    out.append(add(f"brake_disc_vanes_{nm}", v, f, "disc", "Wheels", 50))
    # Bell with a lobe for each pin
    k, v = 200, []
    prof = ((.030, .0600), (.085, .0600), (.096, .0555), (.1, .0545), (.1, .0445))
    for i, (rr, y) in enumerate(prof):
        for j in range(k):
            a = 2 * math.pi * j / k
            q = rr if i < 3 else .1105 + .0185 * (.5 + .5 * math.cos(10 * a)) ** 1.6
            v.append((q * math.cos(a), y, q * math.sin(a)))
    out.append(add(f"brake_bell_{nm}", v, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(len(prof) - 1) for j in range(k)], "black_satin", "Wheels", 35))
    old = set(bpy.data.objects)
    for j in range(10):
        a = 2 * math.pi * j / 10
        revolve(f"brake_pin_{nm}{j + 1}", (.1215 * math.cos(a), .0540, .1215 * math.sin(a)), (0, 1, 0), [(.0078, -.006), (.0078, .0022), (.0070, .0032), (.0044, .0032), (.0040, .0022), (.0040, .0012), (.0008, .0012)], "chrome_satin", "Wheels", 20)
    for j, word in enumerate(("R 1", "PCCB", "R 1", "MIN TH 32")):
        a0 = 2 * math.pi * (j * 2.5 + .5) / 10
        lettering(f"brake_print_{nm}{j + 1}", word, lambda u, q, a0=a0: ((.0985 + q) * math.cos(a0 - u / .1), .0550, (.0985 + q) * math.sin(a0 - u / .1)), .0070, .0055, .0009, "tyre_print", "Wheels", .4)
    return out + [o for o in bpy.data.objects if o not in old]


def caliper(nm, x, s, c, disc):
    """Fixed calliper: outer body with stepped cylinders and a bridge, bolts, bleed screws, brake line and pads."""
    sgn = 1 if x < 2 else -1
    wide = .66 if x < 2 else .56
    at = lambda rad, a, y: c + Vector((sgn * math.cos(a) * rad, s * y, math.sin(a) * rad))
    old = set(bpy.data.objects)
    arcs = np.linspace(-wide, wide, 61)
    rows = []
    for a in arcs:
        q = a / wide
        e = 1 - .42 * abs(q) ** 5
        bump = max(0, math.cos(3 * math.pi * q)) ** .7 if abs(q) < .84 else 0  # three cylinders
        r_in = disc - .074 * e - .004 * bump
        rows.append([at(rad, a, y) for rad, y in ((r_in, .058), (r_in + .003, .066 + .004 * bump), (disc - .052 * e, .071 + .0055 * bump), (disc - .026, .073 + .004 * bump), (disc - .010, .074), (disc + .004, .0725), (disc + .012, .068),
                                                  (disc + .0185, .056), (disc + .0205, .030), (disc + .0185, -.010), (disc + .006, -.022), (disc - .030, -.028), (disc - .066 * e, -.024), (disc - .066 * e, .010), (disc - .006, .012), (disc + .006, .020), (disc + .006, .048), (disc - .006, .054))])
    o = loft(f"brake_caliper_{nm}", rows, "caliper", "Wheels", True, True, 34)
    bevel(o, .0016, 2)
    # Bridge openings between the cylinders
    for i, q in enumerate((-.36, .36)):
        a0 = q * wide
        pts = rounded([(-.030, .004), (.030, .004), (.030, .044), (-.030, .044)], .008, 5)
        add(f"brake_caliper_slot_{nm}{i + 1}", [at(disc + .0222 - .0012 * abs((y - .024) / .02) ** 2, a0 + u / disc, y) for u, y in pts], [tuple(range(len(pts)))], "black", "Wheels")
    for i, (q, rad, y) in enumerate(((-.90, disc - .016, .0735), (.90, disc - .016, .0735), (-.50, disc + .008, .0702), (.50, disc + .008, .0702), (0, disc + .008, .0702))):
        revolve(f"brake_caliper_bolt_{nm}{i + 1}", at(rad, q * wide, y), (0, s, 0), [(.0062, -.004), (.0062, .0042), (.0052, .0052), (.0034, .0052), (.0032, .0020), (.0004, .0020)], "black_satin", "Wheels", 18)
    for i, q in enumerate((-.97, .97)):
        t = Vector((-sgn * math.sin(q * wide), 0, math.cos(q * wide))) * (1 if q > 0 else -1)
        revolve(f"brake_bleeder_{nm}{i + 1}", at(disc - .034, q * wide, .062), t * .8 + Vector((0, s * .6, 0)), [(.0050, -.004), (.0050, .004), (.0034, .005), (.0034, .010), (.0048, .011), (.0048, .017), (.0020, .019)], "black", "Wheels", 14)
    for tag, y0, y1 in (("outer", .0515, .0575), ("inner", .0065, .0125)):
        pad = [(rad, a) for rad in (disc - .060, disc + .001) for a in (np.linspace(-.42, .42, 14) if rad < disc - .01 else np.linspace(.42, -.42, 14))]
        k = len(pad)
        add(f"brake_pad_{tag}_{nm}", [at(rad, a, y) for y in (y0, y1) for rad, a in pad], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], "black", "Wheels")
    tube(f"brake_line_{nm}", curve([at(disc - .020, -wide * .98, -.020), at(disc - .016, -wide * 1.12, -.030), at(disc - .040, -wide * 1.25, -.060), at(disc - .080, -wide * 1.2, -.100)], 6), .0042, "black", "Wheels", 8)

    def lay(u, z):  # reads along the arc, across the smooth outer band
        return at(disc - .0090 - z, u / (disc - .015) * -s * sgn, .0755)
    lettering(f"brake_caliper_text_{nm}", "PORSCHE", lay, .0125, .0125, .0027, "caliper_letters", "Wheels", .42)
    return [o for o in bpy.data.objects if o not in old]


# ---------------------------------------------------------------- finish
def running_gear():
    """Hub carriers, arms, springs and drive shafts behind the wheels, and the closed structure behind them."""
    for x, z, y0, first, last in ((FRONT_AXLE, .350, .770, -.43, .275), (REAR_AXLE, .367, .745, -.400, .43)):
        tag = "front" if x < 2 else "rear"
        round_ = [(x + .43 * math.cos(t), z + .43 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
        wall = [(min(max(a, x + first), x + last), max(b_, .114)) for a, b_ in round_]
        for s, nm in SIDES:
            at = lambda dx, y, dz, s=s: (x + dx, s * y, z + dz)
            slab(f"wheel_well_wall_{tag}_{nm}", wall, "y", *sorted((s * .508, s * .516)), "black", "Body", 0)
            revolve(f"hub_carrier_{tag}_{nm}", at(0, y0 - .030, 0), (0, s, 0), [(.030, -.050), (.056, -.046), (.062, -.020), (.080, -.008), (.080, .012), (.052, .020)], "dark_metal", "Wheels", 40)
            slab(f"upright_{tag}_{nm}", rounded([(x - .035, z - .135), (x + .035, z - .135), (x + .052, z), (x + .026, z + .165), (x - .026, z + .165), (x - .052, z)], .014), "y", *sorted((s * (y0 - .085), s * (y0 - .052))), "dark_metal", "Wheels", .005)
            for i, dx in enumerate((-.215, .195)):  # lower wishbone
                tube(f"lower_arm_{tag}_{nm}{i + 1}", curve([Vector(at(0, y0 - .070, -.130)), Vector(at(dx * .55, y0 - .135, -.128)), Vector(at(dx, .512, -.112))], 8), .0135, "dark_metal", "Wheels", 12)
            for i, dx in enumerate((-.150, .130)):
                tube(f"upper_arm_{tag}_{nm}{i + 1}", curve([Vector(at(0, y0 - .070, .155)), Vector(at(dx * .6, y0 - .130, .160)), Vector(at(dx, .512, .150))], 8), .0105, "dark_metal", "Wheels", 12)
            tube(f"tie_rod_{tag}_{nm}", [at(-.105 if x < 2 else .110, y0 - .070, -.030), at(-.120 if x < 2 else .125, .512, -.030)], .0080, "dark_metal", "Wheels", 12)
            low, top = Vector(at(.030, y0 - .150, -.115)), Vector(at(.030, .560, .335))
            tube(f"damper_{tag}_{nm}", [low, low.lerp(top, .55)], .0245, "dark_metal", "Wheels", 24)
            tube(f"damper_rod_{tag}_{nm}", [low.lerp(top, .5), top], .0110, "chrome", "Wheels", 16)
            axis = (top - low).normalized()
            u = axis.cross(Vector((1, 0, 0))).normalized()
            v = axis.cross(u)
            coil = [low.lerp(top, .30 + .66 * q) + (u * math.cos(2 * math.pi * 6.5 * q) + v * math.sin(2 * math.pi * 6.5 * q)) * .046 for q in np.linspace(0, 1, 150)]
            tube(f"spring_{tag}_{nm}", coil, .0062, "black_satin", "Wheels", 8)
            if x > 2:
                tube(f"drive_shaft_{nm}", [at(0, y0 - .070, 0), at(0, .512, -.010)], .0170, "dark_metal", "Wheels", 20)
                revolve(f"drive_shaft_boot_{nm}", at(0, y0 - .125, -.002), (0, s, 0), [(.022, -.050), (.034, -.045), (.028, -.036), (.041, -.026), (.034, -.016), (.047, -.006), (.050, .030)], "rubber", "Wheels", 28)
    # Closed engine bay and tail behind the skin, seen only through the gaps between panels
    slab("tail_liner", sym([(3.905, 0), (3.905, .500), (4.08, .62), (4.28, .66), (4.42, .585), (4.44, .48), (4.44, 0)]), "z", .392, .615, "black", "Body", 0)
    slab("tail_liner_top", sym([(3.905, 0), (3.905, .500), (4.05, .59), (4.22, .575), (4.31, .51), (4.35, .42), (4.35, 0)]), "z", .613, .748, "black", "Body", 0)
    slab("engine_bay_liner", [(3.60, -.505), (3.60, .505), (3.90, .505), (3.90, -.505)], "z", .40, .740, "black", "Body", 0)
    for s, nm in SIDES:
        slab(f"rear_corner_liner_{nm}", [(3.96, .19), (4.24, .19), (4.24, .40), (3.96, .40)], "y", *sorted((s * .646, s * .652)), "black", "Body", 0)
        slab(f"arch_outlet_floor_{nm}", [(1.265, .112), (1.40, .112), (1.40, .172), (1.265, .172)], "y", *sorted((s * .508, s * .516)), "black", "Body", 0)
        tube(f"door_seal_{nm}", [(x, s * (side_y(x, z) - .017), z) for x, z in resample(DOOR, .02)], .0075, "rubber", "Body", 10, True)
        slab(f"front_corner_liner_{nm}", [(.20, .115), (.32, .115), (.32, .30), (.20, .30)], "y", *sorted((s * .600, s * .606)), "black", "Body", 0)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    body()
    aero()
    trimmings()
    wheels()
    running_gear()
    if "exterior" not in args:  # quick build while working on the body
        interior()
    coordinates()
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]))


main()
