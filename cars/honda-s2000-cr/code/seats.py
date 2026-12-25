"""CR seats: suede over deep bolsters and the tall fixed head part, yellow and black cloth in the middle, yellow double seams."""
import math

import numpy as np
from mathutils import Vector

from interior import COL, DRIVER, box, ease, frame, stitch
from kit import *  # noqa: F403
from looks import TILE

# x, z, half width, depth of the bolster, half width of the cloth, roundness of the middle
CUSHION = [(2.118, .262, .205, .000, .150, 0), (2.096, .300, .222, .000, .158, 0), (2.098, .345, .236, .004, .166, .003), (2.130, .377, .246, .016, .171, .007), (2.200, .384, .254, .036, .172, .009), (2.300, .368, .260, .058, .168, .008), (2.390, .346, .262, .072, .160, .006), (2.470, .328, .258, .078, .150, .004), (2.545, .318, .240, .066, .142, 0)]
BACK = [(2.492, .318, .225, .050, .140, 0), (2.510, .372, .246, .080, .143, .002), (2.538, .460, .262, .096, .148, .006), (2.566, .550, .270, .098, .153, .008), (2.594, .640, .272, .088, .157, .008), (2.622, .725, .266, .068, .158, .007), (2.648, .800, .244, .044, .152, .006), (2.670, .860, .204, .026, .128, .005),
        (2.684, .905, .166, .016, .112, .006), (2.694, .955, .148, .012, .104, .010), (2.704, 1.005, .138, .010, .096, .012), (2.715, 1.044, .120, .006, .083, .010), (2.727, 1.070, .102, .002, .070, .006), (2.744, 1.086, .076, .000, .052, .002), (2.766, 1.092, .042, .000, .030, 0)]
M = .60  # share of the width parameter that belongs to the middle


class Path:
    def __init__(self, rows):
        p = np.array(rows)
        c = [np.array([q[:] for q in curve([Vector(r) for r in p[:, i:i + 3]], 40)]) for i in (0, 3)]
        self.p, n = np.concatenate(c, 1), len(c[0])
        self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.p[:, :2], axis=0).T))])
        k = np.linspace(0, len(p) - 1, n)
        self.of = lambda i: float(np.interp(i, k, self.s))
        self.total = float(self.s[-1])

    def at(self, s):
        x, z, w, d, e, o = (float(np.interp(s, self.s, self.p[:, i])) for i in range(6))
        a, b = (Vector([float(np.interp(s + q, self.s, self.p[:, i])) for i in (0, 1)]) for q in (-.012, .012))
        t = (b - a).normalized()
        return Vector((x, 0, z)), w, max(0, d), e, max(0, o), Vector((-t.y, 0, t.x))


CU, BA = Path(CUSHION), Path(BACK)
C_SEAMS = [CU.of(k) for k in (3.7, 4.65, 5.55)]
B_TOP = BA.of(5.55)
B_SEAMS = [BA.of(k) for k in (2.05, 3.05, 4.05)]
NECK = BA.of(8.0)


def surface(P, s, q, out=0., seams=(), neck=None):
    """Point on the cover: q runs from -1 to 1 across; the outer part is the bolster."""
    o, w, d, e, bulge, n = P.at(s)
    a = abs(q)
    if a < M:
        t = a / M
        y, h = e * t, bulge * (1 - t * t)
        for c in seams:
            h -= .0060 * math.exp(-((s - c) / .0060) ** 2)
    else:
        t = (a - M) / (1 - M)
        y = e + (w - e) * (1 - (1 - t) ** 1.7)
        h = d * math.sin(math.pi / 2 * min(1, t * 1.20)) ** 1.25
        h += .010 * math.sin(math.pi * t) * min(1, d / .05)
        h -= (.012 + .30 * d) * max(0, (t - .70) / .30) ** 2.2  # rolls over the outer edge
    h -= .0062 * math.exp(-((a - M) / .020) ** 2)  # seam between cloth and bolster
    if neck is not None:
        h -= .0060 * math.exp(-((s - neck + .022 * (1 - a * a)) / .0060) ** 2)
    return o + Vector((0, math.copysign(y, q), 0)) + n * (h + out)


def cushion(tag, y0, P, name, s0, s1, seams, thick, neck=None, top=None):
    """Closed upholstered part. Cloth covers the middle up to `top`, where it ends in an arch."""
    sh = Vector((0, y0, 0))
    bow = lambda q: -.030 * max(0, 1 - abs(q) / M) ** .0 * (min(1, abs(q) / M)) ** 2.4 if top else 0.
    ss = np.unique(np.concatenate([np.linspace(s0, s1, 150)] + [np.linspace(c - .013, c + .013, 11) for c in (*seams, *([neck] if neck else []), *([top] if top else [])) if s0 < c < s1]))
    qs = np.unique(np.round(np.concatenate([np.linspace(-1, 1, 61), [k * (M + e) for k in (-1, 1) for e in np.linspace(-.05, .05, 13)], [k * e for k in (-1, 1) for e in np.linspace(.9, 1, 7)]]), 6))
    at = lambda s, q, out=0.: surface(P, s + bow(q) * math.exp(-((s - top) / .10) ** 2) if top else s, q, out, [*seams, *([top] if top else [])], neck) + sh
    grid = [[at(s, q) for q in qs] for s in ss]
    n, v = len(qs), [p for r in grid for p in r]
    cloth, suede = [], []
    for i in range(len(ss) - 1):
        for j in range(n - 1):
            q, s = abs(qs[j] + qs[j + 1]) / 2, (ss[i] + ss[i + 1]) / 2
            (cloth if q < M and (top is None or s < top) and s > s0 + .012 else suede).append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    for part, faces, mat in (("cloth", cloth, "knit"), ("suede", suede, "suede")):  # the weave follows the cover, also down into the seams
        uv_set(add(f"seat_{name}_{part}_{tag}", v, faces, mat, COL, 80), lambda i: (float(qs[i % n]) * .25 / TILE[mat], float(ss[i // n]) / TILE[mat]))
    # Sides and rear: from the edge of the cover back to a flatter shell
    rows = []
    for s, r in zip(ss[::3], grid[::3]):
        o, w, d, e, b_, nn = P.at(s)
        t = thick(s)
        back = [o + sh + Vector((0, math.copysign(abs(k) ** .55, k) * w * (.985 - .10 * (1 - abs(k)) ** 4), 0)) - nn * t * g for k, g in ((1, .30), (.97, .62), (.90, .90), (.70, 1.0), (.35, 1.02), (0, 1.03), (-.35, 1.02), (-.70, 1.0), (-.90, .90), (-.97, .62), (-1, .30))]
        rows.append([r[-1], *back, r[0]])
    loft(f"seat_{name}_shell_{tag}", rows, "suede" if name == "back" else "leather", COL, angle=80)
    for end, r, row in (("a", 0, rows[0]), ("b", -1, rows[-1])):
        g = grid[r] if r == 0 else grid[(len(ss) - 1) // 3 * 3]
        c = sum(g, Vector()) / len(g)
        low = row[1:-1]
        low = [low[int(round((1 - (q + 1) / 2) * (len(low) - 1)))] for q in qs]
        loft(f"seat_{name}_end_{end}_{tag}", [g, [a.lerp(b, .5) for a, b in zip(g, low)], low], "suede", COL, angle=80)
    return at


def bucket(tag, y0):
    out = 1 if y0 > 0 else -1
    c = cushion(tag, y0, CU, "cushion", 0, CU.total, C_SEAMS, lambda s: .085)
    b = cushion(tag, y0, BA, "back", 0, BA.total, B_SEAMS, lambda s: .070 - .022 * ease((s - NECK + .1) / .2), NECK, B_TOP)
    for sd, nm in SIDES:
        s0, s1 = CU.of(2.2), CU.of(7.4)
        for k, q in enumerate((.900, .935)):  # double yellow seam along the crest of the bolster
            stitch(f"seat_cushion_piping_{tag}{nm}{k}", [c(s, sd * q, .0006) for s in np.linspace(s0, s1, 240)], .0040, .0020, .00050, "thread")
            stitch(f"seat_back_piping_{tag}{nm}{k}", [b(s, sd * q, .0006) for s in np.linspace(BA.of(1.2), BA.of(12), 360)], .0040, .0020, .00050, "thread")
    stitch(f"seat_neck_seam_{tag}", [b(NECK - .008 - .022 * (1 - q * q), q, .0006) for q in np.linspace(-.9, .9, 90)], .0040, .0020, .00045, "thread_grey")
    # Rails, side cover and the levers
    for sd, nm in SIDES:
        y = y0 + sd * .190
        slab(f"seat_rail_{tag}{nm}", [(2.100, .1880), (2.660, .1880), (2.660, .2100), (2.100, .2100)], "y", y - .018, y + .018, "black_satin", COL, .003)
        slab(f"seat_frame_{tag}{nm}", [(2.140, .2080), (2.600, .2080), (2.600, .2900), (2.500, .3000), (2.140, .2800)], "y", y - .010, y + .010, "black", COL, .002)
    y = y0 + out * .226
    cover_ = rounded([(2.180, .215), (2.560, .215), (2.580, .300), (2.540, .345), (2.460, .325), (2.180, .285)], [.02, .02, .03, .03, .04, .03], 6)
    loft(f"seat_side_cover_{tag}", [[Vector((x, y + out * h, z)) for x, z in outset(cover_, g)] for g, h in ((0, -.020), (0, .006), (-.003, .010), (-.030, .012), (-.045, .012))], "plastic", COL, True, True, 50)
    lever = curve([Vector((2.500, y + out * .012, .300)), Vector((2.450, y + out * .020, .305)), Vector((2.380, y + out * .024, .308)), Vector((2.330, y + out * .022, .304))], 6)
    tube(f"seat_lever_{tag}", lever, [(.006 + .006 * i / (len(lever) - 1), .010) for i in range(len(lever))], "black_satin", COL, 16)
    tube(f"seat_adjuster_{tag}", curve([Vector((2.16, y0 - .16, .215)), Vector((2.085, y0 - .13, .222)), Vector((2.085, y0 + .13, .222)), Vector((2.16, y0 + .16, .215))], 8), .006, "black_satin", COL, 12)


def strap(name, path, w, facing, mat="belt", t=.0012):
    """Webbing: a flat band along a path; facing is the direction its face looks."""
    path = [Vector(p) for p in path]
    rows = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        f = Vector(facing(i / (len(path) - 1)))
        side = d.cross(f).normalized()
        n = side.cross(d).normalized()
        rows.append([p + side * a + n * b for a, b in ((-w, 0), (-w * .96, t), (w * .96, t), (w, 0), (w * .96, -t), (-w * .96, -t))])
    loft(name, rows, mat, COL, True, True, 50)


def belts():
    """Belts at rest: out of the rear pillar, through a loop at the shoulder of the seat, down its outer side to the sill."""
    for s, nm in SIDES:
        top = Vector((2.826, s * .600, .890))
        loop_ = Vector((2.742, s * .622, .862))
        path = curve([top, loop_, Vector((2.690, s * .642, .790)), Vector((2.640, s * .655, .640)), Vector((2.610, s * .660, .480)), Vector((2.596, s * .662, .315))], 10)
        strap(f"belt_{nm}", path, .0235, lambda q, s=s: (-.55 + .3 * q, -s * (.25 + .7 * q), .8 * (1 - q) ** 2))
        ax = (path[11] - path[9]).normalized()
        side = ax.cross(Vector((-.4, -s * .4, .8))).normalized()
        n = side.cross(ax).normalized()
        o = [(math.copysign(abs(a) ** .6, a) * .034, math.copysign(abs(b) ** .8, b) * .0075) for a, b in ring(40, 1)]
        tube(f"belt_loop_{nm}", [loop_ + side * a + n * b for a, b in o], .0032, "black_satin", COL, 12, True)
        tube(f"belt_loop_arm_{nm}", curve([loop_ + side * (s * .036), loop_ + Vector((.030, s * .010, .004)), Vector((2.830, s * .650, .872))], 6), .0045, "black_satin", COL, 12)
        lay = frame(path[24] + Vector((-.004, -s * .006, 0)), (-.40, -s * .90, .05))
        raised(f"belt_tongue_{nm}", box(-.026, -.017, .026, .017, .006), -.004, .007, "black_satin", .002, lay)
        raised(f"belt_plate_{nm}", box(-.014, -.055, .014, -.015, .004), -.001, .0018, "chrome_satin", .0006, lay)
        raised(f"belt_plate_hole_{nm}", box(-.008, -.046, .008, -.036, .002), .0015, .0021, "black", .0001, lay)
        slab(f"belt_anchor_{nm}", box(2.562, .200, 2.630, .335, .010), "y", s * .664 - .004, s * .664 + .004, "black_satin", COL, .002)
        # Buckle between seat and tunnel, on a stiff stalk, with its red button
        ax = Vector((-.22, -s * .02, .97)).normalized()
        o = Vector((2.468, s * .148, .4150))
        e = Vector((0, 1, 0)) - ax * ax.y
        e.normalize()
        f = e.cross(ax).normalized()
        rows = [[o + ax * h + f * math.copysign(abs(a) ** .45, a) * .0180 * g + e * math.copysign(abs(b) ** .45, b) * .0110 * g for a, b in ring(36, 1)] for h, g in ((-.066, .55), (-.056, .92), (-.050, 1), (-.003, 1), (0, .92))]
        loft(f"buckle_{nm}", rows, "black_satin", COL, True, True, 50)
        tube(f"buckle_stalk_{nm}", [o - ax * .060, o - ax * .150], .008, "black_satin", COL, 14)
        lay = lambda a, b, h=0., o=o, f=f, e=e, ax=ax: o + f * a + e * b + ax * h
        raised(f"buckle_button_{nm}", box(-.0150, -.0082, .0060, .0082, .002), -.001, .0026, "red_plastic", .0008, lay)
        raised(f"buckle_slot_{nm}", box(.0085, -.0075, .0125, .0075, .0008), -.001, .0004, "black", .0002, lay)


def seats():
    bucket("R", -DRIVER)
    bucket("L", DRIVER)
    belts()
