"""Leather seats: front chairs with perforated centre panels, rear bench with three head restraints."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from surface import pchip

COL = "Interior"
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0.), 1.))
bump = lambda d, w: math.exp(-(d / w) ** 2)

# x, z, half width, side support, thickness: from the front lip of the cushion to the top of the backrest
FRONT = [(1.945, 0.345, 0.227, 0.0, 0.03), (1.915, 0.4, 0.241, 0.004, 0.06), (1.925, 0.462, 0.249, 0.012, 0.09), (1.975, 0.5, 0.253, 0.024, 0.12), (2.12, 0.505, 0.256, 0.04, 0.13), (2.3, 0.478, 0.256, 0.046, 0.13), (2.42, 0.462, 0.253, 0.044, 0.12),
         (2.486, 0.5, 0.249, 0.052, 0.11), (2.52, 0.6, 0.253, 0.074, 0.105), (2.556, 0.71, 0.259, 0.078, 0.1), (2.592, 0.82, 0.257, 0.062, 0.092), (2.622, 0.91, 0.241, 0.04, 0.085), (2.642, 0.975, 0.22, 0.022, 0.078), (2.656, 1.02, 0.193, 0.01, 0.06), (2.68, 1.042, 0.172, 0.002, 0.03)]
REAR = [(2.985, .350, .640, .000, .030), (2.950, .400, .650, .003, .060), (2.962, .465, .655, .006, .090), (3.020, .500, .658, .010, .120), (3.200, .490, .660, .014, .120), (3.360, .462, .655, .014, .110),
        (3.428, .500, .640, .020, .100), (3.470, .610, .635, .030, .095), (3.515, .730, .630, .030, .090), (3.560, .850, .615, .022, .080), (3.592, .930, .590, .012, .070), (3.612, .975, .560, .004, .050), (3.640, .992, .535, .000, .025)]


class Path:
    def __init__(self, pts):
        p = np.array(pts)
        k = np.linspace(0, len(p) - 1, 1500)
        self.p = np.stack([pchip(np.arange(len(p), dtype=float), p[:, i], k) for i in range(5)], 1)
        self.s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(self.p[:, :2], axis=0).T))])
        self.crease = float(np.interp(6.5, k, self.s))

    def at(self, s):
        x, z, w, d, t = (float(np.interp(s, self.s, self.p[:, i])) for i in range(5))
        i = min(max(int(np.searchsorted(self.s, s)), 12), len(self.s) - 13)
        a = Vector((self.p[i + 12, 0] - self.p[i - 12, 0], 0, self.p[i + 12, 1] - self.p[i - 12, 1])).normalized()
        return Vector((x, 0, z)), w, d, t, Vector((-a.z, 0, a.x))


def chair(name, pts, y0, panels, seams, split=()):
    """panels: half width of the perforated centre as a function of s; seams: s positions of cross seams."""
    c = Path(pts)
    total = c.s[-1]
    ss = np.unique(np.concatenate([np.linspace(0, .05, 8), np.linspace(.05, total - .04, 150), np.linspace(total - .04, total, 8)] + [np.linspace(q - .012, q + .012, 9) for q in seams]))
    n = 34

    def point(s, y):
        o, w, d, t, nrm = c.at(s)
        u, b = y / w, panels(s)
        h = d * ease((abs(y) - b * .8) / max(w - b * .8, .01) * 1.35)
        h += .009 * math.cos(min(1, abs(y) / b) * math.pi / 2) ** .5 if abs(y) < b else .010 * math.sin(math.pi * min(1, (abs(y) - b) / (w - b)))
        h -= .0085 * bump(abs(y) - b, .0050)
        h -= sum((.0080 if abs(y) < b else .0) * bump(s - q, .0055) for q in seams)
        h -= .020 * bump(s - c.crease, .018)
        h -= sum(.012 * bump(y - q, .006) for q in split)
        e = max(0, 1 - (w - abs(y)) / .030)  # rolled edges
        h -= (h + t * .42) * (1 - max(0, 1 - e * e) ** .5)
        return o + Vector((0, y0 + y, 0)) + nrm * h
    rows_c, rows_s = [], {1: [], -1: []}
    back = []
    for s in ss:
        o, w, d, t, nrm = c.at(s)
        b = panels(s)
        rows_c.append([point(s, b * k) for k in np.linspace(-1, 1, n)])
        for sd in (1, -1):
            front = [point(s, sd * (b + (w - b) * (1 - (1 - k) ** 1.7))) for k in np.linspace(0, 1, 18)]
            rows_s[sd].append(front)
        back.append([o + Vector((0, y0 + w * k, 0)) - nrm * t * (.42 + .58 * (1 - abs(k) ** 6)) for k in np.linspace(-1, 1, 16)])
    loft(f"{name}_centre", rows_c, "beige_perforated", COL, angle=80)
    for sd, nm in ((1, "R"), (-1, "L")):
        loft(f"{name}_side_{nm}", rows_s[sd], "beige_leather", COL, angle=80)
        for off, q in ((.006, "a"), (.011, "b")):  # twin stitching along the panel
            pts_ = [point(s, sd * (panels(s) + off)) + c.at(s)[4] * .0007 for s in ss[(ss > .07) & (ss < total - .05)]]
            stitch(f"{name}_stitch_{nm}{q}", pts_)
    loft(f"{name}_back", back, "beige_leather", COL, angle=80)
    for end, k in ((0, "front"), (-1, "top")):
        ring_ = rows_s[-1][end][::-1] + rows_c[end][1:-1] + rows_s[1][end]
        low = [back[end][round(i / (len(ring_) - 1) * 15)] for i in range(len(ring_))]
        loft(f"{name}_end_{k}", [ring_, low], "beige_leather", COL, angle=80)
    return c


def stitch(name, pts, length=.0055, gap=.0025, r=.00055):
    """Row of single stitches along a line."""
    run = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    at = lambda d: Vector([float(np.interp(d, run, [p[i] for p in pts])) for i in range(3)])
    v, f, d = [], [], 0.
    while d + length < run[-1]:
        a, b = at(d), at(d + length)
        t = (b - a).normalized()
        n = t.orthogonal().normalized()
        m, k = t.cross(n), len(v)
        for p, q in ((a, .5), ((a + b) / 2, 1.), (b, .5)):
            v += [p + (n * x + m * y) * r * q for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        f += [(k + 4 * i + j, k + 4 * i + (j + 1) % 4, k + 4 * i + 4 + (j + 1) % 4, k + 4 * i + 4 + j) for i in range(2) for j in range(4)]
        d += length + gap
    if v:
        add(name, v, f, "beige_thread", COL)


def headrest(name, y, x, z, w=.132, h=.098, t=.056, tilt=.16):
    rows = []
    for k in np.linspace(-1, 1, 29):
        e = max(.02, (1 - abs(k) ** 3.2)) ** .42
        sect = []
        for a, b in ring(40, 1):
            a, b = math.copysign(abs(a) ** .72, a), math.copysign(abs(b) ** .72, b)
            px, pz = a * t * e, b * h * (.80 + .20 * e) * (e if e < .5 else 1)
            groove = -.0030 * bump(abs(k * w) - .0, .0035)
            sect.append(Vector((x + px * (1 + groove / t) + pz * tilt, y + k * w, z + pz * (1 + groove / h))))
        rows.append(sect)
    loft(name, rows, "beige_leather", COL, True, True, 80)
    for sd in (-1, 1):
        for q in (.0045,):
            pts = [Vector((x + math.copysign(abs(a) ** .72, a) * t + math.copysign(abs(b) ** .72, b) * h * tilt, y + sd * q, z + math.copysign(abs(b) ** .72, b) * h)) for a, b in ring(90, 1.006)]
            stitch(f"{name}_stitch{sd + 2}", pts)
        tube(f"{name}_post{sd + 2}", [(x - .010 - h * tilt, y + sd * .070, z - h * .7), (x - .022, y + sd * .070, z - h - .075)], .0062, "chrome_satin", COL, 12)


def front_seats():
    for y, nm in ((-.376, "driver"), (.376, "passenger")):
        c = chair(f"seat_{nm}", FRONT, y, lambda s: .152 - .030 * ease((s - .55) / .30) + .030 * ease((s - 1.02) / .16), [.235, .60 + .16, .60 + .345])
        headrest(f"headrest_{nm}", y, 2.700, 1.148)
        for k in (-1, 1):
            revolve(f"headrest_sleeve_{nm}{k + 2}", (2.672, y + k * .070, 1.030), (0, 0, 1), [(.014, -.006), (.014, .008), (.010, .012), (.0001, .012)], "beige_plastic", COL, 24)
        s_out = -1 if y < 0 else 1
        # Base, rails, side cover with the electric adjusters
        for sd in (-1, 1):
            slab(f"seat_rail_{nm}{sd + 2}", rounded([(1.98, .236), (2.52, .236), (2.52, .268), (1.98, .268)], .006, 4), "y", y + sd * .19 - .018, y + sd * .19 + .018, "black_satin", COL, .002)
        slab(f"seat_base_{nm}", rounded([(1.99, .262), (2.49, .262), (2.50, .365), (1.97, .375)], .03, 5), "y", y - .215, y + .215, "dark_plastic", COL, .006)
        poly = rounded([(1.990, .285), (2.440, .270), (2.520, .330), (2.500, .440), (2.380, .405), (2.060, .420), (1.975, .390)], .035, 6)
        yy = y + s_out * .262
        slab(f"seat_cover_{nm}", poly, "y", *sorted((yy - s_out * .030, yy + s_out * .012)), "beige_plastic", COL, .006)
        ys = sorted((yy + s_out * .010, yy + s_out * .024))
        slab(f"seat_switch_cushion_{nm}", rounded([(2.140, .345), (2.245, .345), (2.245, .362), (2.140, .362)], .007, 5), "y", *ys, "dark_plastic", COL, .003)
        slab(f"seat_switch_back_{nm}", rounded([(2.268, .342), (2.286, .342), (2.296, .392), (2.278, .392)], .007, 5), "y", *ys, "dark_plastic", COL, .003)
        if nm == "driver":
            slab("seat_switch_lumbar", rounded([(2.330, .348), (2.360, .348), (2.360, .372), (2.330, .372)], .007, 5), "y", *ys, "dark_plastic", COL, .003)
        # Side airbag tag on the outer edge of the backrest
        o, w, d, t, n = c.at(c.crease + .40)
        p = o + Vector((0, y + s_out * (w - .010), 0)) + n * (d * .4 - .012)
        tag = [(-.011, -.021), (.011, -.021), (.011, .021), (-.011, .021)]
        q = Vector((n.x * .55, s_out * .83, n.z * .55)).normalized()
        a = q.cross(Vector((0, 0, 1))).normalized()
        b_ = a.cross(q)
        b_ = b_ if b_.z > 0 else -b_
        add(f"airbag_tag_{nm}", [p + q * .007 + a * u + b_ * v for u, v in tag], [(0, 1, 2, 3)], "dark_leather", COL)
        text(f"airbag_text_{nm}", "SRS AIRBAG", lambda u, v: p + q * .0076 + b_ * u * s_out + a * -v * s_out, .0050, "mark", COL)
        # Pocket and lower closing panel on the rear of the backrest
        rows = [[(2.655 + .055 * t + .012 * math.sin(math.pi * (k + 1) / 2), y + .205 * k, .54 + .29 * t) for k in np.linspace(-1, 1, 14)] for t in np.linspace(0, 1, 6)]
        solidify(loft(f"seat_pocket_{nm}", rows, "beige_leather", COL, angle=60), .004)
        buckle(f"buckle_{nm}", (2.470, y - s_out * .262, .455), (-.12, 0, 1))


def buckle(name, p, axis):
    p, a = Vector(p), Vector(axis).normalized()
    x = Vector((0, 1, 0)).cross(a).normalized()
    box = lambda n, w, d, h0, h1, mat, bev: bevel(add(n, [p + x * i * w + Vector((0, j * d, 0)) + a * h for h in (h0, h1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, COL), bev, 3)
    box(name, .026, .0125, 0, .082, "beige_plastic", .005)
    box(f"{name}_button", .0195, .0075, .078, .0845, "red", .0015)
    box(f"{name}_stalk", .013, .006, -.20, .004, "black_satin", .002)


def bench():
    c = chair("rear_bench", REAR, 0, lambda s: .560 - .035 * ease((s - .60) / .30), [.27, .62 + .20], (-.205, .205))
    for y, nm in ((-.385, "left"), (0, "centre"), (.385, "right")):
        headrest(f"rear_headrest_{nm}", y, 3.668, 1.072, .118 if y else .105, .078, .044, .10)
    # Folded centre armrest, outlined in the backrest
    rows = []
    for t in np.linspace(0, 1, 16):
        s = c.crease + .075 + .285 * t
        o, w, d, th, n = c.at(s)
        rows.append([o + Vector((0, y, 0)) + n * h for y, h in ((-.128, .002), (-.126, .016), (-.110, .0215), (0, .0235), (.110, .0215), (.126, .016), (.128, .002))])
    loft("rear_armrest", rows, "beige_leather", COL, True, True, 70)
    for y, nm in ((-.235, "a"), (.180, "b"), (.250, "c")):
        buckle(f"rear_buckle_{nm}", (3.395, y, .435), (-.35, 0, 1))
    slab("rear_bench_side", rounded([(3.300, .330), (3.520, .330), (3.550, .640), (3.468, .620), (3.405, .508), (3.300, .482)], .03, 5), "y", .565, .645, "beige_leather", COL, .012, both=True)
    # Shell behind the backrest: carpeted, seen from the boot
    rows = [[(x, y, z) for y in np.linspace(-.655, .655, 14)] for x, z in ((3.530, .40), (3.600, .66), (3.668, .90), (3.690, .972), (3.650, .986))]
    solidify(loft("rear_bench_shell", rows, "carpet", COL, angle=60), .010, 1)


def belts():
    for s, nm in SIDES:
        # Front: from the guide on the B-pillar down to the reel
        guide, low = Vector((2.665, s * .652, 1.135)), Vector((2.655, s * .770, .315))
        strip = lambda name, path, across, w=.0235: solidify(loft(name, [[p - across * w, p - across * w * .5 + Vector((0, 0, 0)), p + across * w * .5, p + across * w] for p in path], "beige_belt", COL, angle=80), .0014, 0)
        strip(f"belt_front_{nm}", curve([guide, guide.lerp(low, .5) + Vector((-.012, -s * .012, 0)), low], 10), Vector((1, 0, 0)))
        anchor = Vector((2.560, s * .685, .330))
        strip(f"belt_front_lap_{nm}", curve([guide + Vector((-.004, -s * .006, 0)), guide.lerp(anchor, .5) + Vector((-.030, -s * .030, 0)), anchor], 10), Vector((1, 0, 0)))
        slab(f"belt_guide_{nm}", rounded([(2.622, 1.118), (2.708, 1.118), (2.700, 1.166), (2.630, 1.166)], .012, 5), "y", *sorted((s * .640, s * .664)), "beige_plastic", COL, .004)
        p = guide.lerp(anchor, .62) + Vector((-.026, -s * .034, 0))
        slab(f"belt_tongue_{nm}", rounded([(p.x - .028, p.z - .020), (p.x + .028, p.z - .020), (p.x + .028, p.z + .022), (p.x - .028, p.z + .022)], .008, 4), "y", *sorted((p.y - s * .005, p.y + s * .005)), "black_satin", COL, .002)
        # Rear
        top, end = Vector((3.655, s * .560, 1.045)), Vector((3.440, s * .610, .440))
        strip(f"belt_rear_{nm}", curve([top, Vector((3.560, s * .580, .800)), end], 10), Vector((.25, .95, 0)).normalized())


def seats():
    front_seats()
    bench()
    belts()
