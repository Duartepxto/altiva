"""Recaro full bucket seats: one woven aramid shell, black knit cover, punched suede in the middle, two harness slots."""
import math

import numpy as np
from mathutils import Vector

from interior import COL, DRIVER, box, ease, frame, stitch
from kit import *  # noqa: F403

# x, z, half width, depth of the bolster: from under the knees, along the hips and up to the top of the head
LINE = [(1.985, .285, .176, .000), (1.962, .330, .200, .010), (1.972, .378, .214, .026), (2.030, .398, .226, .046), (2.140, .386, .238, .072), (2.250, .360, .244, .094), (2.340, .336, .246, .112), (2.410, .334, .244, .128),
        (2.458, .372, .242, .134), (2.488, .450, .240, .126), (2.520, .550, .243, .112), (2.553, .650, .256, .102), (2.578, .725, .266, .088), (2.600, .790, .252, .068), (2.618, .845, .200, .050), (2.634, .900, .160, .042), (2.650, .960, .152, .038), (2.664, 1.010, .146, .030), (2.674, 1.040, .126, .012)]


class Path:
    def __init__(self):
        p = np.array(LINE)
        k = np.linspace(0, len(p) - 1, 1600)
        c = [np.array([q[:] for q in curve([Vector((a, b, 0)) for a, b in p[:, i:i + 2]], 40)]) for i in (0, 2)]
        n = len(c[0])
        self.p = np.stack([c[0][:, 0], c[0][:, 1], c[1][:, 0], c[1][:, 1]], 1)
        self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.p[:, :2], axis=0).T))])
        self.k = np.linspace(0, len(p) - 1, n)
        self.of = lambda i: float(np.interp(i, self.k, self.s))

    def at(self, s):
        x, z, w, d = (float(np.interp(s, self.s, self.p[:, i])) for i in range(4))
        a, b = (Vector([float(np.interp(s + e, self.s, self.p[:, i])) for i in (0, 1)]) for e in (-.012, .012))
        t = (b - a).normalized()
        return Vector((x, 0, z)), w, max(0, d), Vector((-t.y, 0, t.x))


P = Path()
TOTAL = float(P.s[-1])
SEAT, HIP, SHOULDER, NECK = P.of(4.6), P.of(7.6), P.of(12), P.of(14)
PAD0, PAD1, BACK0, BACK1 = P.of(1.2), P.of(6.4), P.of(8.4), P.of(11.2)  # suede on the cushion and on the back


def inner(s):
    """Half width of the flat middle."""
    w = P.at(s)[1]
    return min(w * .72, float(np.interp(s, (0, PAD0, SEAT, HIP, BACK1, NECK, TOTAL), (.150, .160, .156, .142, .150, .120, .090))))


def cover(s, q, out=0.):
    """Surface of the cover: q runs from -1 to 1 across the seat."""
    o, w, d, n = P.at(s)
    a, m = abs(q), .62
    e = inner(s)
    if a < m:
        y, h = e * a / m, 0.
    else:
        t = (a - m) / (1 - m)
        y = e + (w - e) * (1 - (1 - t) ** 1.55) if d > .02 else e + (w - e) * t
        h = d * ease(t * 1.18) ** .92
        h += .010 * math.sin(math.pi * min(1, t)) * min(1, d / .06)  # full, padded bolster
        h -= (.012 + .010 * min(1, d / .08)) * max(0, (t - .86) / .14) ** 2  # rolled edge
    h += .0045 * (1 - (a / m) ** 2) if a < m else 0
    h -= .0060 * math.exp(-((a - m) / .022) ** 2)  # seam beside the bolster
    for c in (PAD1, BACK0, BACK1, P.of(3.6)):
        if a < m + .02:
            h -= .0055 * math.exp(-((s - c) / .0055) ** 2)
    if s > SHOULDER - .06:
        h -= .0035 * math.exp(-((s - SHOULDER - .05 * (a - m)) / .006) ** 2) * (a > m)
    return o + Vector((0, math.copysign(y, q), 0)) + n * (h + out)


def bucket(tag, y0):
    ss = np.unique(np.concatenate([np.linspace(0, TOTAL, 210)] + [np.linspace(c - .014, c + .014, 11) for c in (PAD1, BACK0, BACK1, P.of(3.6), SHOULDER)]))
    qs = np.unique(np.concatenate([np.linspace(-1, 1, 65), [k * (.62 + e) for k in (-1, 1) for e in np.linspace(-.05, .05, 13)], [k * e for k in (-1, 1) for e in np.linspace(.9, 1, 8)]]))
    sh = Vector((0, y0, 0))
    grid = [[cover(s, q) + sh for q in qs] for s in ss]
    n = len(qs)
    v = [p for r in grid for p in r]
    knit, suede, punched = [], [], []
    for i in range(len(ss) - 1):
        s = (ss[i] + ss[i + 1]) / 2
        for j in range(n - 1):
            q = abs(qs[j] + qs[j + 1]) / 2
            f = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)
            (suede if q < .62 and (PAD0 < s < PAD1 or BACK0 < s < BACK1) else knit).append(f)
    for nm, f, mat in (("cover", knit, "knit"), ("centre", suede, "suede")):
        add(f"seat_{nm}_{tag}", v, f, mat, COL, 80)
    # Shell: follows the cover from below, stands a little proud of its edge
    k2, rows = np.linspace(-1, 1, 40), []
    for s in np.linspace(.004, TOTAL - .002, 120):
        o, w, d, nn = P.at(s)
        r = []
        for q in k2:
            a = abs(q)
            t = max(0, (a - .55) / .45)
            y = (inner(s) + .012) * a / .55 if a < .55 else inner(s) + .012 + (w + .010 - inner(s) - .012) * (1 - (1 - t) ** 2.2)
            r.append(o + sh + Vector((0, math.copysign(y, q), 0)) + nn * (-.034 + (d + .020) * ease(t) ** 1.25))
        rows.append(r)
    loft(f"seat_shell_{tag}", rows, "aramid", COL, angle=80)
    for sd, nm in SIDES:  # edge between cover and shell
        rim = [[cover(s, sd * 1.) + sh, rows[i][-1 if sd > 0 else 0] + P.at(s)[3] * .004, rows[i][-1 if sd > 0 else 0]] for i, s in enumerate(np.linspace(.004, TOTAL - .002, 120))]
        loft(f"seat_edge_{tag}{nm}", rim, "knit", COL, angle=80)
        stitch(f"seat_stitch_{tag}{nm}", [cover(s, sd * .655, .0006) + sh for s in np.linspace(PAD0, NECK - .02, 260)])
        stitch(f"seat_stitch_edge_{tag}{nm}", [cover(s, sd * .90, .0006) + sh for s in np.linspace(.05, NECK, 280)])
    for end, r in (("front", 0), ("top", -1)):
        top = grid[r]
        low = [rows[r][min(39, int(round((q + 1) / 2 * 39)))] for q in qs]
        loft(f"seat_end_{end}_{tag}", [top, [a.lerp(b, .5) + P.at(ss[r])[3] * -.004 for a, b in zip(top, low)], low], "knit", COL, angle=80)
    # Harness slots: raised lips around dark openings, tilted towards the neck
    c0 = P.of(12.75)
    for sd, nm in SIDES:
        def lay(u, w_, h=0., sd=sd):
            ca, sa = math.cos(.42), math.sin(.42)
            y, s = sd * (.082 + u * ca - w_ * sa * -1), c0 + u * -sa + w_ * ca
            o, w, d, nn = P.at(s)
            t = abs(y) / inner(s)
            q = min(.99, .62 * t) if t <= 1 else min(.99, .62 + .38 * (1 - (1 - min(1, (abs(y) - inner(s)) / (w - inner(s)))) ** (1 / 1.55)))
            return cover(s, math.copysign(q, y), h) + sh
        slot = [(math.copysign(abs(a) ** .7, a) * .0330, math.copysign(abs(b) ** .8, b) * .0135) for a, b in ring(48, 1)]
        loft(f"seat_slot_{tag}{nm}", [[lay(*p, h) for p in outset(slot, g)] for g, h in ((.0085, .0002), (.0060, .0034), (.0030, .0042), (0, .0022), (-.0010, -.004))], "knit", COL, True, angle=80)
        sheet(f"seat_slot_dark_{tag}{nm}", slot, [], lambda a, b: lay(a, b, .0010), "black", COL, .006)
    # Oval openings beside the hips; the buckle comes through the one next to the tunnel
    sh_ = P.of(6.95)
    for sd, nm in SIDES:
        side = lambda u, w_, h=0., sd=sd: cover(sh_ + u, sd * (.835 + w_ / .24), h) + sh
        hole = [(math.copysign(abs(a) ** .8, a) * .0360, math.copysign(abs(b) ** .8, b) * .0200) for a, b in ring(48, 1)]
        loft(f"seat_hole_{tag}{nm}", [[side(*p, h) for p in outset(hole, g)] for g, h in ((.0080, .0002), (.0055, .0032), (.0025, .0038), (0, .0020), (-.0010, -.004))], "knit", COL, True, angle=80)
        sheet(f"seat_hole_dark_{tag}{nm}", hole, [], lambda a, b, side=side: side(a, b, .0010), "black", COL, .007)
    s1 = P.of(11.62)
    text(f"seat_name_{tag}", "RECARO", lambda u, v: cover(s1 + v, -.62 * u / inner(s1 + v), .0009) + sh, .0145, "mark", COL)
    hardware(tag, y0)


def hardware(tag, y0):
    """Rails, side brackets and the height screws at the foot of the shell."""
    out = 1 if y0 > 0 else -1
    for sd, nm in SIDES:
        y = y0 + sd * .185
        slab(f"seat_rail_{tag}{nm}", [(1.985, .1780), (2.560, .1780), (2.560, .2000), (1.985, .2000)], "y", y - .018, y + .018, "black_satin", COL, .003)
        slab(f"seat_bracket_{tag}{nm}", [(2.040, .1980), (2.470, .1980), (2.470, .2800), (2.380, .2950), (2.120, .3300), (2.040, .3000)], "y", y + sd * .020 - .003, y + sd * .020 + .003, "black_satin", COL, .002)
        for i, (x, z) in enumerate(((2.110, .275), (2.420, .255))):
            revolve(f"seat_screw_{tag}{nm}{i}", (x, y + sd * .022, z), (0, sd, 0), [(.022, 0), (.022, .006), (.017, .010), (.009, .010), (.008, .005), (.0001, .005)], "black_satin", COL, 32)
    tube(f"seat_adjuster_{tag}", curve([Vector((2.02, y0 - .14, .215)), Vector((1.945, y0 - .12, .232)), Vector((1.945, y0 + .12, .232)), Vector((2.02, y0 + .14, .215))], 8), .006, "black_satin", COL, 12)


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
    """Three-point belts at rest: from the slot in the rear trim down along the outer side of each seat."""
    for s, nm in SIDES:
        out, in_ = s * .632, s * .118
        top, low = Vector((2.690, s * .560, .905)), Vector((2.500, out + s * .012, .300))
        strap(f"belt_{nm}", curve([top, Vector((2.640, s * .604, .800)), Vector((2.560, s * .634, .600)), Vector((2.515, out + s * .008, .420)), low], 10), .0235, lambda q, s=s: (-.6, -s * .8, .1))
        slab(f"belt_guide_{nm}", [(2.690 + a, s * .560 + b) for a, b in box(-.012, -.034, .012, .034, .008)], "z", .900, .912, "black_satin", COL, .002)
        lay = frame((2.552, s * .628, .585), (-.35, -s * .93, .05))
        raised(f"belt_tongue_{nm}", box(-.026, -.017, .026, .017, .006), -.003, .006, "black_satin", .002, lay)
        raised(f"belt_plate_{nm}", box(-.014, -.055, .014, -.015, .004), -.001, .0018, "chrome_satin", .0006, lay)
        raised(f"belt_plate_hole_{nm}", box(-.008, -.046, .008, -.036, .002), .0015, .0021, "black", .0001, lay)
        slab(f"belt_anchor_{nm}", box(2.470, .195, 2.535, .310, .010), "y", out + s * .004 - .004, out + s * .004 + .004, "black_satin", COL, .002)
        # Buckle on the tunnel side with its red button
        y0 = s * DRIVER
        o, o2 = (cover(P.of(6.95) + d, -s * .835, h) + Vector((0, y0, 0)) for d, h in ((-.004, .030), (.004, .002)))
        ax = (o - o2).normalized()
        e = ax.cross(Vector((.95, 0, .30))).normalized()
        f = e.cross(ax).normalized()
        rows = [[o + ax * h + f * math.copysign(abs(a) ** .5, a) * .0190 * g + e * math.copysign(abs(b) ** .5, b) * .0105 * g for a, b in ring(36, 1)] for h, g in ((-.034, .9), (-.030, 1), (-.003, 1), (0, .92))]
        loft(f"buckle_{nm}", rows, "black_satin", COL, True, True, 50)
        lay = lambda a, b, h=0.: o + f * a + e * b + ax * h
        raised(f"buckle_button_{nm}", box(-.0155, -.0075, .0060, .0075, .002), -.001, .0022, "red_plastic", .0008, lay)
        raised(f"buckle_slot_{nm}", box(.0085, -.0070, .0125, .0070, .0008), -.001, .0004, "black", .0002, lay)


def seats():
    bucket("R", DRIVER)
    bucket("L", -DRIVER)
    belts()
