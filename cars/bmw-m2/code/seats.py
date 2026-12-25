"""M sport seats in black Vernasca leather: deep bolsters, quilted middle, separate head part with the lit badge; rear seats and belts."""
import math

import numpy as np
from mathutils import Vector

from badges import model_badge
from fit import *  # noqa: F403
from kit import *  # noqa: F403
from looks import TILE

# x, z, half width, depth of the bolster, half width of the middle, roundness of the middle
CUSHION = [(1.948, .395, .200, .000, .130, 0), (1.920, .432, .216, .000, .134, .002), (1.918, .470, .228, .002, .138, .005), (1.940, .498, .238, .010, .142, .008), (2.000, .505, .247, .028, .142, .010), (2.080, .494, .254, .050, .136, .008), (2.180, .474, .259, .064, .130, .006), (2.290, .452, .260, .070, .126, .005), (2.390, .438, .255, .070, .122, .003), (2.480, .430, .236, .056, .116, 0)]
BACK = [(2.425, .420, .222, .046, .100, 0), (2.440, .480, .244, .074, .104, .003), (2.462, .560, .260, .092, .110, .008), (2.486, .645, .268, .098, .118, .010), (2.512, .730, .270, .094, .128, .010), (2.538, .810, .266, .082, .136, .008), (2.562, .880, .264, .060, .144, .006), (2.582, .935, .250, .040, .142, .005), (2.598, .978, .212, .020, .126, .004), (2.612, 1.010, .150, .008, .098, .002), (2.632, 1.028, .100, 0, .070, 0), (2.665, 1.032, .060, 0, .040, 0)]
REAR_CUSHION = [(2.965, .400, .250, 0, .150, 0), (2.945, .440, .262, 0, .152, .003), (2.960, .478, .268, .004, .154, .008), (3.020, .486, .270, .014, .154, .010), (3.120, .468, .272, .026, .152, .008), (3.230, .446, .272, .030, .148, .004), (3.300, .434, .262, .024, .140, 0)]
REAR_BACK = [(3.205, .430, .255, .020, .130, 0), (3.222, .500, .266, .034, .134, .005), (3.250, .600, .272, .040, .140, .010), (3.282, .710, .274, .040, .146, .012), (3.316, .820, .274, .036, .150, .010), (3.350, .930, .270, .028, .152, .008), (3.378, 1.020, .262, .016, .150, .005), (3.396, 1.070, .250, .006, .144, .002), (3.420, 1.092, .235, 0, .134, 0), (3.455, 1.096, .220, 0, .120, 0)]
M = .56  # share of the width parameter that belongs to the middle


class Path:
    """Centre line of a cushion with its widths, addressed by length."""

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


def split(z):
    """Where the second seam crosses the bolster of the front back: low beside the ribs, then sweeping out over the shoulder."""
    return float(np.interp(z, (.42, .60, .70, .78, .86, .95), (.40, .36, .38, .52, .66, .72)))


def surface(P, s, q, seams, out=0.):
    """Point on the cover: q runs from -1 to 1 across; beyond M it is the bolster, split by a second seam."""
    o, w, d, e, bulge, n = P.at(s)
    a = abs(q)
    if a < M:
        t = a / M
        y, h = e * t, bulge * (1 - t * t)
        for c in seams:
            h -= .0048 * math.exp(-((s - c) / .0050) ** 2)
    else:
        t = (a - M) / (1 - M)
        y = e + (w - e) * (1 - (1 - t) ** 1.7)
        h = d * math.sin(math.pi / 2 * min(1, t * 1.25)) ** 1.35
        h += .012 * math.sin(math.pi * t) * min(1, d / .05)
        h -= (.014 + .34 * d) * max(0, (t - .72) / .28) ** 2.2  # rolls over the outer edge
        c = split(o.z) if P is BA else .40
        h += (.0110 * ease((c - t) / .10 + .3) * min(1, t / .12) * min(1, d / .04)) if P is BA else 0
        h -= .0046 * math.exp(-((t - c) / .030) ** 2) * min(1, d / .03)
    h -= .0066 * math.exp(-((a - M) / .018) ** 2)
    return o + Vector((0, math.copysign(y, q), 0)) + n * (h + out)


def cushion(tag, y0, P, name, seams, thick, shell="leather", cross=()):
    """Closed upholstered part: seat face, rolled edges and a flatter rear. seams are the quilted lines, cross runs over the full width."""
    sh = Vector((0, y0, 0))
    s0, s1 = 0, P.total
    ss = np.unique(np.concatenate([np.linspace(s0, s1, 130)] + [np.linspace(c - .012, c + .012, 9) for c in (*seams, *cross) if s0 < c < s1]))
    qs = np.unique(np.round(np.concatenate([np.linspace(-1, 1, 61), [k * (M + e) for k in (-1, 1) for e in np.linspace(-.05, .05, 13)], [k * (M + (1 - M) * .40 + e) for k in (-1, 1) for e in np.linspace(-.03, .16, 24)], [k * e for k in (-1, 1) for e in np.linspace(.9, 1, 7)]]), 6))

    def at(s, q, out=0.):
        for c in cross:
            out -= .0110 * math.exp(-((s - c) / .0055) ** 2)
        return surface(P, s, q, seams, out) + sh
    grid = [[at(s, q) for q in qs] for s in ss]
    n = len(qs)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ss) - 1) for j in range(n - 1)]
    uv_set(add(f"seat_{name}_cover_{tag}", [p for r in grid for p in r], f, "leather", COL, 80), lambda i: (float(qs[i % n]) * .27 / TILE["leather"], float(ss[i // n]) / TILE["leather"]))
    rows = []
    for s, r in zip(ss[::3], grid[::3]):
        o, w, d, e, b_, nn = P.at(s)
        t = thick(s)
        back = [o + sh + Vector((0, math.copysign(abs(k) ** .55, k) * w * (.985 - .10 * (1 - abs(k)) ** 4), 0)) - nn * t * g for k, g in ((1, .30), (.97, .62), (.90, .90), (.70, 1.0), (.35, 1.02), (0, 1.03), (-.35, 1.02), (-.70, 1.0), (-.90, .90), (-.97, .62), (-1, .30))]
        rows.append([r[-1], *back, r[0]])
    loft(f"seat_{name}_shell_{tag}", rows, shell, COL, angle=80)
    for end, g, row in (("a", grid[0], rows[0]), ("b", grid[(len(ss) - 1) // 3 * 3], rows[-1])):
        low = row[1:-1]
        low = [low[int(round((1 - (q + 1) / 2) * (len(low) - 1)))] for q in qs]
        loft(f"seat_{name}_end_{end}_{tag}", [g, [a.lerp(b, .5) for a, b in zip(g, low)], low], "leather", COL, angle=80)
    for c in seams:  # a double row of stitches along every quilted line
        for k in (-.0050, .0050):
            stitch(f"seat_{name}_quilt_{tag}{c:.3f}{k:+.3f}", [at(c + k, q, .0004) for q in np.linspace(-M * .93, M * .93, 40)], .0034, .0018, .00038, "stitch")
    return at


def neat(P, a, b, step):
    """Quilted lines at even distances between two points of a path."""
    s0, s1 = P.of(a), P.of(b)
    return list(np.linspace(s0, s1, round((s1 - s0) / step) + 1))


CU, BA, RC, RB = Path(CUSHION), Path(BACK), Path(REAR_CUSHION), Path(REAR_BACK)
HEAD = [(1.004, 2.622, .102, .034), (1.012, 2.612, .116, .044), (1.030, 2.605, .1235, .050), (1.065, 2.604, .1250, .054), (1.105, 2.608, .1215, .056), (1.145, 2.618, .1130, .056), (1.185, 2.631, .1000, .053), (1.215, 2.645, .0840, .047), (1.236, 2.658, .0640, .038), (1.247, 2.668, .0400, .026), (1.251, 2.676, .0100, .008)]


def head(tag, y0):
    """Head part: a tapering block with a recessed collar that carries the lit badge."""
    c = curve([Vector((z, x, 0)) for z, x, w, d in HEAD], 5)
    w = [p.x for p in curve([Vector((r[2], r[3], 0)) for r in HEAD], 5)]
    d = [p.y for p in curve([Vector((r[2], r[3], 0)) for r in HEAD], 5)]
    rows = [[Vector((p.y + e - e * a - .010 * (abs(b) ** 3) * -1, y0 + math.copysign(abs(b) ** .72, b) * v, p.x)) for a, b in ring(64, 1)] for p, v, e in zip(c, w, d)]
    loft(f"seat_head_{tag}", rows, "leather", COL, True, True, 80)
    front = lambda u, v, h=0.: Vector((float(np.interp(1.063 + v, [p.x for p in c], [p.y for p in c])) - h + .9 * u * u, y0 + u, 1.063 + v))
    o = resample(rounded([(-.070, -.038), (.070, -.038), (.056, .020), (-.056, .020)], .014, 7), .005)
    loft(f"seat_badge_collar_{tag}", [[front(*p, h) for p in outset(o, g)] for g, h in ((.0040, -.0040), (.0020, .0030), (-.0010, .0044), (-.0060, .0030), (-.0090, .0010))], "leather", COL, True, angle=70)
    sheet(f"seat_badge_ground_{tag}", outset(o, -.0085), [], lambda a, b: front(a, b, .0014), "black_satin", COL, .008)
    q = resample(rounded([(-.043, -.0120), (.043, -.0120), (.036, .0120), (-.036, .0120)], .003, 5), .005)
    loft(f"seat_badge_rim_{tag}", [[front(*p, h) for p in outset(q, g)] for g, h in ((.0012, .0010), (.0010, .0060), (-.0010, .0062), (-.0014, .0050))], "chrome_satin", COL, True, angle=50)
    sheet(f"seat_badge_plate_{tag}", outset(q, -.0010), [], lambda a, b: front(a, b, .0052), "trim", COL, .008)
    model_badge(f"seat_badge_{tag}", lambda u, v, h: front(-u, v, .0052 + h), .0125, COL, .0010, "badge_lit", "badge_lit")
    for sd in (-1, 1):
        side = [sorted((sd * (q.y - y0), q.x) for (u, _), q in zip(ring(64, 1), row) if u >= 0 and sd * (q.y - y0) >= 0) for row in rows]
        stitch(f"seat_head_stitch_{tag}{sd}", [Vector((float(np.interp(v * .82, [k[0] for k in r], [k[1] for k in r])) - .0005, y0 + sd * v * .82, p.x)) for p, v, r in zip(c, w, side)][6:-9], .0040, .0020, .0004, "stitch")
        tube(f"seat_head_post_{tag}{sd}", [(2.655, y0 + sd * .045, .985), (2.655, y0 + sd * .045, 1.030)], .006, "chrome_satin", COL, 14)


def bucket(tag, y0):
    out = 1 if y0 > 0 else -1
    c = cushion(tag, y0, CU, "cushion", neat(CU, 5.35, 8.2, .055), lambda s: .100, cross=[CU.of(4.55)])
    b = cushion(tag, y0, BA, "back", neat(BA, 1.0, 7.6, .058), lambda s: .110 - .050 * ease((s - BA.of(6)) / .2), "soft_plastic")
    for sd, nm in SIDES:
        for k in (0, 1):
            q = M + (1 - M) * (.34 + .12 * k)
            stitch(f"seat_cushion_piping_{tag}{nm}{k}", [c(s, sd * q, .0006) for s in np.linspace(CU.of(3.4), CU.of(8.6), 160)], .0040, .0020, .00042, "stitch")
            stitch(f"seat_back_piping_{tag}{nm}{k}", [b(s, sd * (M + (1 - M) * (split(BA.at(s)[0].z) - .055 + .11 * k)), .0006) for s in np.linspace(BA.of(.6), BA.of(7.6), 260)], .0040, .0020, .00042, "stitch")
    head(tag, y0)
    base(tag, y0, out)


def base(tag, y0, out):
    """Hard shell behind the shoulders, side cover, rails and keys."""
    for sd, nm in SIDES:
        y = y0 + sd * .185
        slab(f"seat_rail_{tag}{nm}", [(2.000, .190), (2.560, .190), (2.560, .214), (2.000, .214)], "y", y - .018, y + .018, "black_satin", COL, .003)
        slab(f"seat_frame_{tag}{nm}", [(2.030, .212), (2.520, .212), (2.520, .380), (2.030, .390)], "y", y - .010, y + .010, "black", COL, .002)
        hinge = rounded([(2.400, .330), (2.520, .330), (2.560, .470), (2.530, .520), (2.470, .500)], [.03, .03, .03, .03, .03], 6)
        slab(f"seat_hinge_{tag}{nm}", hinge, "y", *sorted((y0 + sd * .205, y0 + sd * .236)), "soft_plastic", COL, .006)
    y = y0 + out * .222
    cover_ = rounded([(1.985, .300), (2.520, .275), (2.540, .360), (2.440, .420), (2.010, .400)], [.04, .03, .04, .06, .03], 6)
    loft(f"seat_side_cover_{tag}", [[Vector((x, y + out * h, z)) for x, z in outset(cover_, g)] for g, h in ((0, -.030), (0, .012), (-.003, .018), (-.012, .021), (-.045, .021))], "soft_plastic", COL, True, True, 50)
    at = lambda u, v, h=0.: Vector((2.160 + u, y + out * (.021 + h), .348 + v))
    side = lambda q: [(a, b_) for a, b_ in q][::1 if out > 0 else -1]
    plate_ = rounded([(-.090, -.026), (.105, -.030), (.105, .020), (-.090, .024)], .014, 6)
    raised(f"seat_keys_plate_{tag}", side(plate_), -.004, .0020, "black_satin", .001, at)
    raised(f"seat_key_height_{tag}", side(rounded([(-.075, -.010), (-.005, -.012), (-.005, .004), (-.075, .006)], .006, 5)), 0, .0110, "button", .003, at)
    raised(f"seat_key_back_{tag}", side(rounded([(.012, -.018), (.030, -.018), (.036, .016), (.020, .016)], .005, 5)), 0, .0110, "button", .003, at)
    raised(f"seat_key_lumbar_{tag}", side([(.072 + .017 * a, -.004 + .017 * b_) for a, b_ in ring(32, 1)]), 0, .0060, "button", .002, at)
    # Tab that tips the back forwards
    tab = frame((2.655, y0 + out * .150, .9050), (.45, out * .85, .10))
    raised(f"seat_tip_tab_{tag}", rounded([(-.022, -.038), (.022, -.038), (.018, .038), (-.018, .038)], .006, 5), -.012, .010, "trim", .003, tab)


def rear():
    """Two shaped seats with a narrow bridge between them, small head parts on top."""
    for s, nm in SIDES:
        y0 = s * .345
        cushion(f"rear_{nm}", y0, RC, "cushion", neat(RC, 3.0, 5.2, .055), lambda q: .090)
        cushion(f"rear_{nm}", y0, RB, "back", neat(RB, 1.2, 6.2, .062), lambda q: .060)
        rows = []
        for z, x, w, d in ((1.080, 3.400, .086, .026), (1.088, 3.392, .100, .034), (1.110, 3.388, .110, .038), (1.140, 3.390, .113, .038), (1.165, 3.397, .108, .034), (1.180, 3.407, .094, .026), (1.186, 3.418, .060, .014), (1.187, 3.424, .010, .004)):
            rows.append([Vector((x + d * (1 - a), y0 + math.copysign(abs(b) ** .60, b) * w, z)) for a, b in ring(56, 1)])
        loft(f"seat_rear_head_{nm}", rows, "leather", COL, True, True, 80)
    sec = [(2.950, .300), (2.948, .430), (2.965, .462), (3.030, .470), (3.200, .452), (3.236, .470), (3.262, .600), (3.330, .850), (3.390, 1.050), (3.420, 1.085), (3.470, 1.088)]
    c = curve([Vector((x, 0, z)) for x, z in sec], 5)
    loft("seat_rear_bridge", [[p + Vector((.012 * (abs(y) / .1) ** 2, y, -.010 * (abs(y) / .1) ** 2)) for p in c] for y in np.linspace(-.100, .100, 13)], "leather", COL, angle=70)
    loft("seat_rear_base", [[Vector((2.968, y, z)) for z in (.180, .440)] for y in np.linspace(-.700, .700, 12)], "carpet", COL)
    for s, nm in SIDES:  # buckles
        lay = frame((3.205, s * .085, .478), (.75, 0, .66))
        raised(f"rear_buckle_{nm}", box(-.013, -.022, .013, .022, .004), -.03, .016, "black_satin", .003, lay)
        raised(f"rear_buckle_key_{nm}", box(-.009, -.018, .009, -.002, .002), .015, .0180, "red_plastic", .001, lay)


def belts():
    """Front belts: guide on the pillar, webbing down to the sill; buckles between seat and console."""
    for s, nm in SIDES:
        top = Vector((2.842, s * .640, 1.175))
        path = curve([top, Vector((2.836, s * .665, 1.050)), Vector((2.820, s * .705, .860)), Vector((2.790, s * .735, .600)), Vector((2.770, s * .742, .330))], 10)
        strap(f"belt_{nm}", path, .0235, lambda q, s=s: (-.25, -s, .10))
        lay = frame(top + Vector((-.004, -s * .004, 0)), (-.25, -s * .95, .12))
        o = resample(rounded([(-.034, -.030), (.034, -.030), (.028, .034), (-.028, .034)], .010, 6), .006)
        raised(f"belt_guide_{nm}", o, -.010, .010, "black_satin", .004, lay)
        raised(f"belt_guide_slot_{nm}", box(-.026, -.022, .026, -.012, .003), .008, .0104, "black", .0001, lay)
        t = frame(path[18] + Vector((-.004, -s * .006, 0)), (-.25, -s * .95, .05))
        raised(f"belt_tongue_{nm}", box(-.026, -.017, .026, .017, .006), -.004, .008, "black_satin", .002, t)
        raised(f"belt_plate_{nm}", box(-.014, -.055, .014, -.015, .004), -.001, .0018, "chrome_satin", .0006, t)
        ax = Vector((-.18, s * .10, .97)).normalized()
        o = Vector((2.415, s * .140, .520))
        e = (Vector((0, 1, 0)) - ax * ax.y).normalized()
        f = e.cross(ax).normalized()
        rows = [[o + ax * h + f * math.copysign(abs(a) ** .45, a) * .0180 * g + e * math.copysign(abs(b) ** .45, b) * .0110 * g for a, b in ring(36, 1)] for h, g in ((-.066, .55), (-.056, .92), (-.050, 1), (-.003, 1), (0, .92))]
        loft(f"buckle_{nm}", rows, "black_satin", COL, True, True, 50)
        tube(f"buckle_stalk_{nm}", [o - ax * .060, o - ax * .200], .008, "black_satin", COL, 14)
        lay = lambda a, b, h=0., o=o, f=f, e=e, ax=ax: o + f * a + e * b + ax * h
        raised(f"buckle_button_{nm}", box(-.0150, -.0082, .0060, .0082, .002), -.001, .0026, "red_plastic", .0008, lay)


def seats():
    bucket("R", -DRIVER)
    bucket("L", DRIVER)
    rear()
    belts()
