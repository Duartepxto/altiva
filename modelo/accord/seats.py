"""Leather seats: front chairs with perforated centre panels, rear bench with three head restraints."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from kit import *  # noqa: F403
from surface import pchip

COL = "Interior"
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0.), 1.))
bump = lambda d, w: math.exp(-(d / w) ** 2)

# x, z, half width, side support, thickness: from the front lip of the cushion to the top of the backrest
FRONT = [(1.945, 0.345, 0.227, 0.0, 0.03), (1.915, 0.4, 0.241, 0.004, 0.06), (1.925, 0.462, 0.249, 0.012, 0.09), (1.975, 0.5, 0.253, 0.024, 0.12), (2.12, 0.505, 0.256, 0.04, 0.13), (2.3, 0.478, 0.256, 0.046, 0.13), (2.42, 0.462, 0.253, 0.044, 0.12),
         (2.486, 0.5, 0.249, 0.052, 0.11), (2.52, 0.6, 0.253, 0.074, 0.105), (2.556, 0.71, 0.259, 0.078, 0.1), (2.592, 0.82, 0.256, 0.058, 0.092), (2.622, 0.91, 0.246, 0.034, 0.085), (2.642, 0.975, 0.232, 0.016, 0.078), (2.656, 1.02, 0.208, 0.004, 0.06), (2.68, 1.042, 0.170, 0.0, 0.03)]
REAR = [(2.985, .350, .680, .000, .030), (2.950, .400, .700, .003, .060), (2.962, .465, .712, .006, .090), (3.020, .500, .718, .010, .120), (3.200, .490, .718, .014, .120), (3.360, .462, .700, .014, .110),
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


def soft(n=256, seed=5):
    """Smooth random field in -1..1, used for the small unevenness of stretched leather."""
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    h = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n))) * np.exp(-2 * (math.pi * f * 5) ** 2)).real
    return h / np.abs(h).max()


FIELD = soft()


def uneven(s, y, size):
    """Bilinear look-up; size is the length in metres of the whole field."""
    u, v = (s / size * 256) % 256, (y / size * 256) % 256
    i, j = int(u), int(v)
    a, b = u - i, v - j
    g = lambda p, q: FIELD[p % 256, q % 256]
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def tailored(o, rows, ss, start, size):
    """Texture coordinates measured along the cover, so grain and perforation keep their true scale on every curve."""
    at = {}
    for s, r, a in zip(ss, rows, start):
        run = a
        for i, p in enumerate(r):
            run += (p - r[i - 1]).length if i else 0
            at[tuple(round(k, 5) for k in p)] = (run / size, s / size)
    keys = np.array(list(at))
    vals = list(at.values())

    def fn(i):
        co = o.data.vertices[i].co
        k = tuple(round(c, 5) for c in co)
        return at.get(k) or vals[int(np.argmin(((keys - np.array(co)) ** 2).sum(1)))]
    uv_set(o, fn)


def chair(name, pts, y0, edges, seams, mats, puff, shoulder=None, lip=None, raised=None, bol=None):
    """One upholstered shell from the lip of the cushion to the top of the backrest.

    edges(s): positive panel borders from the middle outwards, without the outer edge; seams: (s, panels) cross seams;
    mats: material of each panel from the middle outwards; shoulder: s where the bolster meets the shoulder wing."""
    c = Path(pts)
    total = c.s[-1]
    lines = [q for q, _ in seams] + ([lip] if lip else [])
    ss = np.unique(np.concatenate([np.linspace(0, .05, 8), np.linspace(.05, total - .04, 190), np.linspace(total - .04, total, 9)] + [np.linspace(q - .012, q + .012, 11) for q in lines] + ([np.linspace(shoulder - .045, shoulder + .030, 26)] if shoulder else [])))

    def height(s, y):
        o, w, d, t, nrm = c.at(s)
        a, es = abs(y), [0., *edges(s), w]
        k = max(i for i in range(len(es) - 1) if a >= es[i] - 1e-9)
        lo, hi = (-es[1], es[1]) if k == 0 else (es[k], es[k + 1])
        u = min(max((a - lo) / max(hi - lo, .001), 0), 1)
        first = bol if bol is not None else es[-2] * .8
        h = d * ease((a - first) / max(w - first, .01) * 1.35)
        if shoulder and k:  # the bolster ends in a rounded roll, the wing above it lies lower
            q = s - (shoulder - .040 * u ** 2.2)
            h += .010 * (1 - ease((q + .030) / .030)) - .006 * ease(q / .02) * (1 - ease((q - .10) / .08)) - .0075 * bump(q, .0055)
        h += puff[k] * (1 - abs(2 * u - 1) ** 2.6)
        if raised and k == 0:
            h += raised(s)
        h -= sum(.0080 * bump(a - e, .0048) for e in es[1:-1])
        near = min(abs(a - e) for e in es[1:])
        h -= sum(.0075 * bump(s - q, .0052) for q, ks in seams if k in ks)
        h -= .0009 * bump(near - .012, .010) * math.sin(s * 2 * math.pi / .021 + 3 * uneven(s, y, 1.1))  # puckers beside the seams
        if lip:
            h -= .0055 * bump(s - lip, .0045)
        h -= .020 * bump(s - c.crease, .018)
        h += .0022 * uneven(s, y + y0, .95) + .0010 * uneven(s + .3, y - y0, .38) * (1 if s < c.crease else .6)
        e = max(0, 1 - (w - a) / .034)  # rolled edges
        h -= (h + t * .42) * (1 - max(0, 1 - e * e) ** .5)
        if lip and s < c.crease:  # seam that runs round the cushion below its upper edge
            h -= .0040 * bump(w - a - .0075, .0025)
        return h

    def point(s, y):
        o, w, d, t, nrm = c.at(s)
        return o + Vector((0, y0 + y, 0)) + nrm * height(s, y)
    n_ed = len(edges(0))
    middle = [[point(s, edges(s)[0] * k) for k in np.linspace(-1, 1, 34)] for s in ss]
    tile = {"beige_leather": .120, "beige_perforated": .072}
    tailored(loft(f"{name}_centre", middle, mats[0], COL, angle=80), middle, ss, [-edges(s)[0] for s in ss], tile[mats[0]])
    rims, back = {}, []
    for sd, nm in ((1, "R"), (-1, "L")):
        for k in range(n_ed):
            rows = []
            for s in ss:
                es = [*edges(s), c.at(s)[1]]
                outer = k == n_ed - 1
                rows.append([point(s, sd * (es[k] + (es[k + 1] - es[k]) * ((1 - (1 - q) ** 1.8) if outer else q))) for q in np.linspace(0, 1, 30 if outer else 22)])
            rims[sd, k] = rows
            tailored(loft(f"{name}_panel{k + 1}_{nm}", rows, mats[k + 1], COL, angle=80), rows, ss, [edges(s)[k] + (.03 if sd > 0 else .07) for s in ss], tile[mats[k + 1]])
            for off, q in ((.0055, "a"), (.0105, "b")):  # twin stitching along the seam
                stitch(f"{name}_stitch{k + 1}_{nm}{q}", [point(s, sd * (edges(s)[k] + off)) + c.at(s)[4] * .0006 for s in ss[(ss > (lip or .07) + .006) & (ss < total - .05)]])
        if lip:
            stitch(f"{name}_stitch_rim_{nm}", [point(s, sd * (c.at(s)[1] - .0115)) + c.at(s)[4] * .0006 for s in ss[(ss > lip) & (ss < c.crease - .03)]])
        if shoulder:
            stitch(f"{name}_stitch_wing_{nm}", [point(shoulder - .040 * u ** 2.2 + .0065, sd * (edges(shoulder)[-1] + (c.at(shoulder)[1] - edges(shoulder)[-1]) * u)) + c.at(shoulder)[4] * .0006 for u in np.linspace(.03, .88, 26)])
    if lip:
        w = c.at(lip)[1] - .02
        stitch(f"{name}_stitch_lip", [point(lip + .0060, y) + c.at(lip)[4] * .0006 for y in np.linspace(-w, w, 70)])
    for q, ks in seams:
        es = [0., *edges(q), c.at(q)[1]]
        for k in ks:
            for sd in ((1,) if k == 0 else (1, -1)):
                a, b = (-es[1], es[1]) if k == 0 else (es[k], es[k + 1])
                stitch(f"{name}_stitch_x{int(q * 1000)}_{k}{sd + 1}", [point(q + .0060, sd * y) + c.at(q)[4] * .0006 for y in np.linspace(a + .006, b - .006, 30)])
    for s in ss:
        o, w, d, t, nrm = c.at(s)
        back.append([o + Vector((0, y0 + w * k, 0)) - nrm * t * (.42 + .58 * (1 - abs(k) ** 6)) for k in np.linspace(-1, 1, 16)])
    loft(f"{name}_back", back, "beige_leather", COL, angle=80)
    for end, k in ((0, "front"), (-1, "top")):
        ring_ = list(middle[end])
        for i in range(n_ed):
            ring_ = rims[-1, i][end][::-1] + ring_[1 if i == 0 else 0:-1 if i == 0 else None] + rims[1, i][end]
        w = c.at(ss[end])[1]
        low = []
        for p in ring_:
            u = min(max((p.y - y0) / w, -1), 1) * 7.5 + 7.5
            i = min(int(u), 14)
            low.append(back[end][i].lerp(back[end][i + 1], u - i))
        loft(f"{name}_end_{k}", [ring_, low], "beige_leather", COL, angle=80)
    return c


def stitch(name, pts, length=.0055, gap=.0025, r=.00055, mat="beige_thread"):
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
        add(name, v, f, mat, COL)


def headrest(name, y, x, z, w=.136, h=.198, depth=1., lean=.10, posts=.070, drop=.07):
    """Shell shaped head restraint: widest in its lower third, thinner and rounder towards the top. z is its lower edge."""
    v = np.array([0, .012, .04, .10, .22, .38, .55, .70, .82, .91, .96, .988, 1.])
    wide = np.array([.66, .80, .895, .955, .992, 1., .985, .950, .890, .780, .640, .430, .06])
    fore = np.array([.014, .028, .038, .046, .052, .054, .052, .047, .040, .029, .020, .011, .002]) * depth
    aft = np.array([.014, .026, .035, .042, .046, .046, .042, .036, .028, .018, .011, .005, .002]) * depth

    def at(a, q, out=0.):
        ww, f, r = (float(pchip(v, k, np.array([q]))[0]) for k in (wide, fore, aft))
        cu, cs = math.sin(a), math.cos(a)
        u = math.copysign(abs(cu) ** .80, cu)
        front = cs >= 0
        px = -(f + out) * abs(cs) ** .62 if front else (r + out) * abs(cs) ** .80
        if front:
            px += .0028 * bump(abs(u) - .80, .022) * depth
        px += .0009 * uneven(a * .1 + z, q * h + y, .5)
        return Vector((x + px + lean * (.5 - q) * h * -1. - .016 * math.sin(math.pi * q) * 0, y + u * (w * ww + out), z + q * h))
    qs = np.unique(np.concatenate([1 - np.cos(np.linspace(0, math.pi / 2, 14)), np.linspace(.05, .95, 26), np.sin(np.linspace(0, math.pi / 2, 18))]))
    loft(name, [[at(a, q) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)] for q in qs], "beige_leather", COL, True, True, 80)
    for sd in (-1, 1):
        for i, u in enumerate((.755, .845)):
            stitch(f"{name}_stitch{sd + 2}{i}", [at(sd * math.asin(u ** 1.25), q, .0006) for q in np.linspace(.03, .97, 60)])
        tube(f"{name}_post{sd + 2}", [(x + lean * -.4 * h, y + sd * posts, z + .03), (x + lean * -.5 * h - .004, y + sd * posts, z - drop)], .0062, "chrome", COL, 14)


def front_seats():
    for y, nm in ((-.376, "driver"), (.376, "passenger")):
        c0 = Path(FRONT)
        at = lambda i: float(np.interp(i, np.linspace(0, len(FRONT) - 1, 1500), c0.s))
        c = chair(f"seat_{nm}", FRONT, y, lambda s: [.166 - .034 * ease((s - at(5.2)) / .20) + .034 * ease((s - at(8.6)) / .22)], [(at(4.35), (0,)), (at(5.25), (0,)), (at(8.35), (0,)), (at(9.75), (0,))],
                  ["beige_perforated", "beige_leather"], [.009, .009], shoulder=at(9.75), lip=at(2.0))
        headrest(f"headrest_{nm}", y, 2.698, 1.062)
        for k in (-1, 1):
            revolve(f"headrest_sleeve_{nm}{k + 2}", (2.686, y + k * .070, 1.034), (0, 0, 1), [(.014, -.012), (.014, .008), (.010, .012), (.0001, .012)], "beige_plastic", COL, 24)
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
    c0 = Path(REAR)
    at = lambda i: float(np.interp(i, np.linspace(0, len(REAR) - 1, 1500), c0.s))
    fold = lambda s: ease((s - at(7.1)) / .025) * (1 - ease((s - at(11.1)) / .03))  # centre part of the backrest folds down as an armrest
    edges = lambda s: [.128, .150 + .030 * ease((s - at(6.2)) / .10), .470 - .020 * ease((s - at(7)) / .3)]
    chair("rear_bench", REAR, 0, edges, [(at(4.0), (2,)), (at(5.0), (2,)), (at(7.95), (2,)), (at(9.1), (2,))], ["beige_leather", "beige_leather", "beige_perforated", "beige_leather"], [.007, .003, .010, .010],
          lip=at(2.1), raised=lambda s: .013 * fold(s), bol=.40)
    for y, nm in ((-.330, "left"), (0, "centre"), (.330, "right")):
        headrest(f"rear_headrest_{nm}", y, 3.655, .948, .128 if y else .114, .158 if y else .138, 1.32, .05, .060, .05)  # low saddles that hang over the front of the backrest
    for y, nm in ((-.205, "a"), (.150, "b"), (.215, "c")):
        buckle(f"rear_buckle_{nm}", (3.405, y, .440), (-.35, 0, 1))
    slab("rear_bench_side", rounded([(3.300, .330), (3.520, .330), (3.550, .640), (3.468, .620), (3.405, .508), (3.300, .482)], .03, 5), "y", .565, .637, "beige_leather", COL, .012, both=True)
    side_bolsters()
    ridge = ((3.606, .968), (3.614, .986), (3.632, .997), (3.660, .999), (3.684, .992), (3.700, .972), (3.702, .930))
    loft("rear_bench_top", [[(x, y, z - .010 * abs(y / .56) ** 6) for y in np.linspace(-.560, .560, 30)] for x, z in ridge], "beige_leather", COL, angle=70)
    # Shell behind the backrest: carpeted, seen from the boot
    rows = [[(x, y, z) for y in np.linspace(-.655, .655, 14)] for x, z in ((3.530, .40), (3.600, .66), (3.668, .90), (3.690, .972), (3.650, .986))]
    solidify(loft("rear_bench_shell", rows, "carpet", COL, angle=60), .010, 1)


def side_bolsters():
    """Fixed upholstery between the folding backrest and the door opening, with one long seam."""
    zs = np.linspace(.440, .962, 44)
    front = lambda z: float(pchip(np.array([.44, .50, .61, .73, .85, .93, .975]), np.array([3.378, 3.412, 3.455, 3.505, 3.552, 3.586, 3.606]), np.array([z]))[0])
    inner_ = lambda z: float(np.interp(z, [.44, .61, .85, .97], [.600, .600, .575, .530]))
    for s, nm in SIDES:
        def pt(z, u):
            y0, y1 = inner_(z), .772 - .040 * ease((z - .84) / .14)
            e = 1 - ease((z - .900) / .062) * .9  # rounded top
            roll = -.026 * (1 - (2 * min(u, .80) / .80 - 1) ** 2) * e + .045 * max(0, (u - .55) / .45) ** 2.2
            roll += .0065 * bump(u - .56, .035) + .0014 * uneven(z, u * .2, .6)
            return Vector((front(z) + .010 + roll + .055 * (1 - e), s * (y0 + (y1 - y0) * u), z))
        us = np.unique(np.concatenate([np.linspace(0, 1, 26), np.linspace(.48, .64, 13)]))
        rows = [[pt(z, u) for u in us] for z in zs]
        o = loft(f"rear_bolster_{nm}", rows + [[p + Vector((.10, 0, -.004)) for p in rows[-1]]], "beige_leather", COL, angle=80)
        tailored(o, rows, zs, [.1] * len(zs), .120)
        for k, d in enumerate((-.030, .030)):
            stitch(f"rear_bolster_stitch_{nm}{k + 1}", [pt(z, .56 + d) + Vector((-.0008, 0, 0)) for z in zs[1:-6]])


def belts():
    def strip(name, path, across, w=.0235):
        solidify(loft(name, [[p + across * w * k for k in (-1, -.5, 0, .5, 1)] for p in path], "beige_belt", COL, angle=80), .0013, 0)
    trees = [BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("rear_bench")]

    def bench(y, z):
        hits = [t.ray_cast(Vector((3.0, y, z)), Vector((1, 0, 0)))[0] for t in trees]
        return min((h.x for h in hits if h), default=3.60)
    for s, nm in SIDES:
        wall = lambda x, z, d: Vector((x, s * (min(lift((x, side_y(x, z), z), -.030).y, .80) - d), z))
        # Height adjuster on the B-pillar, swivelling loop, belt down to the slot of the reel
        top = 1.120
        cover = rounded([(2.640, top - .085), (2.692, top - .085), (2.688, top + .050), (2.644, top + .050)], .016, 6)
        loft(f"belt_adjuster_{nm}", [[wall(x, z, h) for x, z in outset(cover, g)] for g, h in ((.001, -.004), (0, .007), (-.004, .010), (-.016, .011))], "beige_plastic", COL, True, True, 50)
        c = wall(2.666, top, .019)
        revolve(f"belt_bolt_{nm}", wall(2.666, top + .018, .008), (0, -s, 0), [(.0125, 0), (.0125, .012), (.010, .015), (.0001, .0155)], "beige_plastic", COL, 28)
        loop_ = rounded([(-.036, -.024), (.036, -.024), (.030, .026), (-.030, .026)], .011, 6)
        tube(f"belt_loop_{nm}", [c + Vector((a, -s * .15 * b, b)) for a, b in loop_], .0052, "beige_plastic", COL, 12, True)
        over = c + Vector((0, -s * .0045, -.019))
        slot = Vector((2.662, s * (side_y(2.662, .600) - .054), .600))
        strip(f"belt_front_{nm}", curve([over + Vector((0, s * .008, .002)), over.lerp(slot, .35) + Vector((0, s * .006, 0)), slot + Vector((0, s * .006, 0))], 14), Vector((1, 0, 0)))
        frame = rounded([(2.632, .592), (2.692, .592), (2.692, .612), (2.632, .612)], .006, 4)
        loft(f"belt_slot_{nm}", [[Vector((x, s * (side_y(x, z) - .050 - h), z)) for x, z in outset(frame, g)] for g, h in ((.004, 0), (.003, .006), (0, .006), (-.002, .001))], "beige_plastic", COL, True, angle=50)
        # Free part: hangs from the loop to the anchor beside the seat, tongue resting on its stop button
        anchor = Vector((2.560, s * .668, .318))
        path = curve([over, over.lerp(anchor, .30) + Vector((.004, -s * .002, 0)), over.lerp(anchor, .72) + Vector((.006, 0, 0)), anchor], 12)
        strip(f"belt_front_lap_{nm}", path, Vector((1, -s * .10, 0)).normalized())
        slab(f"belt_anchor_{nm}", rounded([(2.530, .262), (2.590, .262), (2.586, .330), (2.534, .330)], .012, 5), "y", *sorted((s * .663, s * .673)), "beige_plastic", COL, .003)
        i = len(path) * 45 // 100
        p, t = path[i], (path[i + 1] - path[i]).normalized()
        n = Vector((0, -s, 0))
        m = t.cross(n).normalized()
        face = rounded([(-.030, -.016), (.030, -.016), (.030, .006), (.012, .016), (-.012, .016), (-.030, .006)], .006, 5)
        loft(f"belt_tongue_{nm}", [[p + m * a * k - t * b * k + n * d for a, b in face] for k, d in ((.96, -.006), (1, -.004), (1, .005), (.95, .0075))], "beige_plastic", COL, True, True, 50)
        plate = rounded([(-.0115, .010), (.0115, .010), (.0115, .046), (-.0115, .046)], .004, 4)
        loft(f"belt_tongue_plate_{nm}", [[p + m * a + t * -b * -1 + n * d for a, b in plate] for d in (-.0012, .0012)], "chrome_satin", COL, True, True, 40)
        revolve(f"belt_button_{nm}", path[i + 3] + n * .001, n, [(.0055, 0), (.0055, .002), (.004, .003), (.0001, .003)], "beige_plastic", COL, 16)
        # Rear: out of the shoulder of the bench, down over the bolster to the cushion
        zs = np.linspace(.925, .530, 40)
        mid = lambda z: float(np.interp(z, [.53, .93], [.560, .532]))
        x = np.array([min(bench(mid(z) * s + q, z) for q in (-.022, -.011, 0, .011, .022)) for z in zs])
        x = np.array([x[max(0, i - 3):i + 4].min() for i in range(len(x))])  # lies taut over the padding
        x = np.convolve(np.pad(x, 4, "edge"), np.ones(9) / 9, "valid") - .0045
        rear = curve([Vector((3.668, s * .515, .995)), Vector((3.628, s * .520, 1.014)), Vector((x[0] + .012, s * .528, .985))], 8)[:-1] + [Vector((a, s * mid(z), z)) for a, z in zip(x, zs)]
        strip(f"belt_rear_{nm}", rear, Vector((.10, 1, 0)).normalized())
        i = 26  # tongue, held by its stop button
        p, t = rear[i], (rear[i + 1] - rear[i]).normalized()
        n = Vector((-1, 0, -.35)).normalized()
        n = (n - t * n.dot(t)).normalized()
        m = t.cross(n).normalized()
        loft(f"belt_rear_tongue_{nm}", [[p + m * a * k - t * b * k + n * d for a, b in face] for k, d in ((.96, -.003), (1, -.001), (1, .007), (.95, .0095))], "beige_plastic", COL, True, True, 50)
        loft(f"belt_rear_tongue_plate_{nm}", [[p + m * a + t * b + n * (d + .003) for a, b in plate] for d in (-.0012, .0012)], "chrome_satin", COL, True, True, 40)
        # Cover on top of the backrest with the release lever
        for q, h0, h1, mat, name in ((((3.618, .400), (3.690, .400), (3.690, .475), (3.618, .475)), .966, 1.0010, "beige_plastic", "cover"), (((3.632, .412), (3.672, .412), (3.672, .463), (3.632, .463)), .985, 1.0045, "dark_plastic", "lever")):
            slab(f"rear_release_{name}_{nm}", rounded([(x, s * y) for x, y in q], .008, 5), "z", h0, h1, mat, COL, .003)
        bezel = rounded([(3.640, s * .480), (3.690, s * .480), (3.690, s * .552), (3.640, s * .552)], .010, 5)
        slab(f"belt_rear_guide_{nm}", bezel, "z", .972, 1.0025, "beige_plastic", COL, .003)


def seats():
    front_seats()
    bench()
    belts()
