"""Everything round the seats: floor, doors, rear side panels, pillars, headliner, parcel shelf, sills, visors and the inner mirror."""
import math

import numpy as np
from mathutils import Vector

from badges import model_badge
from fit import *  # noqa: F403
from flank import GLASS1, GLASS2, REAR_GLASS, SCREEN
from kit import *  # noqa: F403

FLOOR = .188


# ---------------------------------------------------------------- floor
def floor():
    zf = lambda x, y: FLOOR + .42 * ease((1.660 - x) / .27) ** 1.1 + .060 * ease((abs(y) - .690) / .060)
    for s, nm in SIDES:
        ys = np.concatenate([np.linspace(.110, .680, 22), np.linspace(.690, .775, 10)])
        loft(f"carpet_{nm}", [[Vector((x, s * y, zf(x, y))) for y in ys] for x in np.linspace(1.375, 3.000, 90)], "carpet", COL, angle=70)
        a, b = .150, .640
        out = rounded([(1.530, a + .01), (1.740, a), (2.060, a), (2.060, b), (1.740, b), (1.530, b - .03)], [.05, .05, .02, .02, .05, .06], 7)
        lay = lambda x, y, h=0., s=s: Vector((x, s * y, zf(x, y) + h))
        sheet(f"mat_{nm}", outset(out, -.006), [], lambda x, y: lay(x, y, .0075), "mat", COL, .02)
        r = resample(out, .02)
        loft(f"mat_edge_{nm}", [[lay(*p, h) for p in outset(r, g)] for g, h in ((0, .0005), (.0015, .0040), (0, .0075), (-.004, .0088), (-.008, .0074))], "rug_edge", COL, True, angle=70)
        loft(f"kick_panel_{nm}", [[Vector((x, s * (.765 - .050 * ease((1.55 - x) / .16)), z)) for z in np.linspace(.18, .700, 12)] for x in np.linspace(1.375, 1.700, 16)], "plastic", COL, angle=50)
        loft(f"tunnel_carpet_{nm}", [[Vector((x, s * y, z)) for y, z in ((.0, .600), (.090, .598), (.118, .580), (.126, .500), (.130, .300), (.140, .180))] for x in np.linspace(1.375, 1.720, 10)], "carpet", COL, angle=60)
    loft("tunnel_rear", [[Vector((x, y, z)) for y, z in ((-.135, .180), (-.125, .270), (-.090, .300), (.090, .300), (.125, .270), (.135, .180))] for x in np.linspace(2.640, 2.975, 8)], "carpet", COL, angle=60)
    loft("bulkhead_front", [[Vector((x, k * w, z)) for k in np.linspace(-1, 1, 20)] for x, z, w in ((1.380, .56, .79), (1.372, .74, .79), (1.42, .900, .745), (1.56, .925, .755))], "black", COL)


# ---------------------------------------------------------------- doors
DX = .215  # the grip and its keys were measured on a photo of the open door; this is where its front edge lies in the car
XD0, XD1, ZD0 = 1.560, 2.800, .300
belt = lambda x: float(np.interp(x, (1.56, 1.905, 2.402, 2.779, 2.90, 3.24, 3.50), (.932, .944, .969, .986, .988, .996, 1.010)))
CREST = [(2.030 + DX, .905), (2.160 + DX, .872), (2.400 + DX, .795), (2.800, .735)]  # diagonal crease behind the grip
crest = lambda x: float(np.interp(x, [p[0] for p in CREST], [p[1] for p in CREST]))
base_y = lambda x, z: min(side_y(x, z), float(np.interp(z, (.30, .60, .80, .95, 1.0), (.835, .842, .835, .812, .80)))) - .040
RECESS = [(x + DX, z) for x, z in ((1.760, .868), (2.010, .872), (2.085, .775), (2.190, .655), (2.170, .618), (1.880, .618), (1.800, .660))]  # inside of the grip loop
POCKET = [(x + .15, z) for x, z in ((1.610, .492), (1.770, .505), (1.980, .500), (2.060, .430), (2.120, .392), (1.660, .392), (1.620, .420))]


class Outline:
    """Distance to an outline, negative inside, looked up in a table with 3 mm steps."""

    def __init__(self, poly, margin=.06, step=.003):
        p = np.asarray(poly, float)
        self.lo, self.step = p.min(0) - margin, step
        x, z = (np.arange(a, b + margin, step) for a, b in zip(self.lo, p.max(0)))
        g = np.stack(np.meshgrid(x, z, indexing="ij"), -1)
        d = np.roll(p, -1, 0) - p
        r = np.full(g.shape[:2], 9.)
        for a, e in zip(p, d):
            t = np.clip(((g - a) @ e) / max(e @ e, 1e-12), 0, 1)
            r = np.minimum(r, np.hypot(*np.moveaxis(g - a - t[..., None] * e, -1, 0)))
        self.r = np.where(inside(p, g.reshape(-1, 2)).reshape(r.shape), -r, r)

    def __call__(self, x, z):
        a, b = (x - self.lo[0]) / self.step, (z - self.lo[1]) / self.step
        i, j = int(a), int(b)
        if a < 0 or b < 0 or i + 1 >= self.r.shape[0] or j + 1 >= self.r.shape[1]:
            return 9.
        a, b, r = a - i, b - j, self.r
        return float((r[i, j] * (1 - a) + r[i + 1, j] * a) * (1 - b) + (r[i, j + 1] * (1 - a) + r[i + 1, j + 1] * a) * b)


in_recess, in_pocket = Outline(rounded(RECESS, [.05, .04, .05, .03, .03, .04, .04], 6)), Outline(rounded(POCKET, [.03, .05, .05, .05, .04, .03, .02], 6))


def star(x, z):
    """Pressed pattern of four-pointed stars in the padded rear part."""
    k = .092
    a, b = (x - 2.30) / k, (z - .70) / k
    a, b = a + .5 * (math.floor(b) % 2), b
    u, v = a % 1 - .5, b % 1 - .5
    r = abs(u) + abs(v) + 2.6 * min(abs(u), abs(v))
    return max(0, 1 - r / .52)


def door_y(x, z, h=0.):
    c = crest(x) if x > 2.03 + DX else 9
    b = .020 + .010 * math.sin(math.pi * min(1, max(0, (belt(x) - z) / .16))) * (z > .78)
    if x > 2.03 + DX:
        below = ease((c - z) / .012)
        b += .014 * below - .0035 * math.exp(-((z - c) / .0035) ** 2)
        b -= .0065 * star(x, z) * ease((x - 2.40) / .06) * ease((c + .115 - z) / .03 * .5 + .5) * ease((z - c - .020) / .020)
    # Armrest: a broad shelf that runs to the rear edge
    zt, zb = .632, .528
    if zb - .03 < z < zt + .02:
        t = (z - zb) / (zt - zb)
        roll = min(1, max(0, 1.10 - abs(2 * t - 1) ** 3.5))
        b = max(b, .024 + .066 * roll ** .5 * ease((x - 1.80 - DX) / .08))
    if z < zb:
        b += .012 * ease((zb - z) / .05)
        b -= .060 * ease(-in_pocket(x, z) / .020)
    b -= .026 * ease(-in_recess(x, z) / .012) if zt - .02 < z else 0
    edge = max(0, min(1, (x - XD0) / .020, (XD1 - x) / .020))
    return base_y(x, z) - b * edge ** .5 - h


def doors():
    xs = np.unique(np.concatenate([np.linspace(XD0, XD1, 170), np.linspace(1.74 + DX, 2.22 + DX, 90)]))
    n = 150
    ys = np.array([[door_y(x, ZD0 + (belt(x) - ZD0) * k / n) for k in range(n + 1)] for x in xs])
    for s, nm in SIDES:
        P = lambda x, z, h=0., s=s: Vector((x, s * door_y(x, z, h), z))
        zone = lambda x, z: "soft_plastic" if z < .520 else "leather" if (z < .640 or (x > 2.03 + DX and z < crest(x))) else "dash_skin"
        v = [Vector((x, s * ys[i, k], ZD0 + (belt(x) - ZD0) * k / n)) for i, x in enumerate(xs) for k in range(n + 1)]
        parts = {}
        for i in range(len(xs) - 1):
            for k in range(n):
                x = (xs[i] + xs[i + 1]) / 2
                parts.setdefault(zone(x, ZD0 + (belt(x) - ZD0) * (k + .5) / n), []).append((i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k))
        for mat, f in parts.items():
            add(f"door_trim_{mat}_{nm}", v, f, mat, COL, 70)
        loft(f"door_cap_{nm}", [[P(x, belt(x)), Vector((x, s * (door_y(x, belt(x)) + .010), belt(x) + .006)), Vector((x, s * (side_y(x, belt(x) + .006) - .006), belt(x) + .006))] for x in np.linspace(XD0, XD1, 60)], "black_satin", COL, angle=70)
        for k, (x, dx) in enumerate(((XD0, -.010), (XD1, .008))):
            zs = np.linspace(ZD0, belt(x), 30)
            loft(f"door_edge_{nm}{k}", [[P(x, z) for z in zs], [Vector((x + dx, s * (side_y(x, z) - .016), z)) for z in zs]], "black_satin", COL)
        loft(f"door_foot_{nm}", [[P(x, ZD0) for x in xs[::4]], [Vector((x, s * (side_y(x, ZD0) - .018), ZD0 - .010)) for x in xs[::4]]], "black_satin", COL)
        grip(nm, s, P)
        fittings(nm, s, P)


LOOP = [(x + DX, z, h) for x, z, h in ((2.420, .586, .004), (2.200, .584, .004), (1.960, .583, .004), (1.850, .590, .004), (1.785, .625, .010), (1.742, .700, .022), (1.708, .790, .022), (1.700, .838, .018), (1.728, .878, .012), (1.790, .899, .006), (1.900, .907, .001), (2.040, .904, -.006), (2.120, .888, -.016))]


def grip(nm, s, P):
    """Leather loop: from the armrest up round the opener, tapering out along the crease."""
    c = curve([Vector(p) for p in LOOP], 8)
    zero = lambda x, z: base_y(x, z) - .020
    pts = [Vector((p.x, s * (zero(p.x, p.y) - .042 - p.z), p.y)) for p in c]
    size = lambda q: float(np.interp(q, (0, .30, .45, .60, .75, .90, 1), (.0440, .0440, .0300, .0230, .0200, .0140, .0040)))
    n = len(pts)
    inn = Vector((0, -s, 0))
    o = sweep(f"door_grip_{nm}", pts, lambda q: [(a, b) for a, b in oval(size(q), .0300 - .012 * q, .74, 40)], "leather", inn, True, 80)
    for k, d in enumerate((.30, .52)):  # two seams along the outer side
        line = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            w = t.cross(inn).normalized()
            q = i / (n - 1)
            r = size(q)
            sd = -1 if w.dot(Vector((2.0 + DX, p.y, .74)) - p) > 0 else 1
            line.append(p + w * sd * r * d + inn * ((.0300 - .012 * q) * (1 - (d ** (1 / .74)) ** 2) ** (.5 * .74) + .0004))
        stitch(f"door_grip_stitch_{nm}{k}", line[:-3], .0040, .0020, .00042, "stitch")
    return o


def fittings(nm, s, P):
    P0, P = P, lambda x, z, h=0.: P0(x + DX, z, h)
    flip_ = lambda q: q if s > 0 else q[::-1]
    # Bright-edged plate with memory keys, lock keys and the opener
    q = resample(rounded([(1.755, .850), (1.985, .853), (2.045, .770), (1.800, .757), (1.760, .790)], [.03, .02, .03, .03, .03], 6), .006)
    F = lambda x, z, h=0.: Vector((x + DX, P(1.90, .80).y - s * (h + .006), z))
    loft(f"trim_door_{nm}", [[F(*p, h) for p in outset(q, g)] for g, h in ((0, -.024), (0, .0010), (-.0015, .0024))], "graphite", COL, True, angle=60)
    sheet(f"trim_door_face_{nm}", outset(q, -.0015), [], lambda x, z: F(x, z, .0024), "graphite", COL, .010)
    skew = lambda x, z: (x - .55 * (z - .80), z)
    for i, t in enumerate(("2", "1", "SET") if s < 0 else ()):
        z0 = .7760 + .0230 * i
        raised(f"door_memory_key_{nm}{i}", rounded([skew(a, b) for a, b in ((1.950, z0), (1.988, z0), (1.988, z0 + .0215), (1.950, z0 + .0215))], .004, 4), 0, .0056, "button", .001, F)
        words_(f"door_memory_text_{nm}{i}", t, F, *skew(1.969, z0 + .0108), .0050, s)
    for i, t in enumerate(("LOCK", "OPEN")):
        z0 = .7760 + .0345 * i
        raised(f"door_lock_key_{nm}{i}", rounded([skew(a, b) for a, b in ((1.892, z0), (1.932, z0), (1.932, z0 + .0330), (1.892, z0 + .0330))], .004, 4), 0, .0056, "button", .001, F)
        words_(f"door_lock_text_{nm}{i}", t, F, *skew(1.912, z0 + .0165), .0042, s)
    o = [skew(a, b) for a, b in ((1.795, .772), (1.882, .772), (1.882, .846), (1.795, .846))]
    sheet(f"door_opener_bowl_{nm}", rounded(o, .014, 5), [], lambda x, z: F(x, z, .0030), "chrome", COL, .008)
    sheet(f"door_opener_dark_{nm}", rounded([skew(a, b) for a, b in ((1.822, .782), (1.862, .782), (1.862, .836), (1.822, .836))], .014, 5), [], lambda x, z: F(x, z, .0034), "black", COL, .008)
    path = curve([F(*skew(1.880, .842), .0060), F(*skew(1.830, .843), .0130), F(*skew(1.800, .828), .0160), F(*skew(1.796, .800), .0160), F(*skew(1.812, .778), .0130), F(*skew(1.865, .775), .0060)], 9)
    sweep(f"door_opener_{nm}", path, lambda q: oval(.0095, .0045, .55, 28), "chrome", (0, -s, 0))
    # Backlit cloth with the pixel pattern in the M colours
    R = lambda x, z, h=0.: P(x, z, h)
    quad = rounded([(1.905, .742), (2.055, .752), (2.140, .650), (1.925, .650)], [.02, .012, .012, .02], 5)
    sheet(f"door_pattern_ground_{nm}", quad, [], lambda x, z: R(x, z, .0010), "black", COL, .008)
    r = np.random.default_rng(5)
    groups = {"m_glow_red": [], "m_glow_blue": [], "m_glow_ice": []}
    for x, z in field(outset(quad, -.006), .0042):
        t = (x + .75 * (z - .70) - 1.935) / .155  # 0 at the front, 1 at the rear
        g = t + r.normal(0, .045)
        if .05 < g < .95 and r.random() < min(1, 6 * g, 6 * (1 - g)) and .662 < z < .728 + .02 * g:
            groups["m_glow_ice" if g < .30 else "m_glow_blue" if g < .52 else "m_glow_red"].append((x, z))
    for m, pts in groups.items():
        dots(f"door_pattern_{m}_{nm}", pts, lambda x, z, h=0.: R(x, z, .0010 + h), .0019, m, .0004)
    # Perforated covers inside and ahead of the loop
    dots(f"door_mesh_{nm}", field([(1.800, .700), (1.890, .745), (1.905, .660), (1.850, .640)], .0062), R, .0019, "black", .0006)
    f_ = rounded([(1.605, .820), (1.668, .826), (1.700, .720), (1.730, .650), (1.640, .640), (1.590, .720)], .02, 5)
    loft(f"door_speaker_rim_{nm}", [[P(*p, h) for p in outset(resample(f_, .008), g)] for g, h in ((.0050, .0002), (.0030, .0040), (.0005, .0030), (0, .0008))], "soft_plastic", COL, True, angle=60)
    dots(f"door_speaker_{nm}", field(outset(f_, -.004), .0062), P, .0019, "black", .0006)
    # Window switches on the armrest; the driver has all of them and the mirrors
    top = lambda x, u, h=0.: Vector((x + DX, s * (door_y(x + DX, .600) + .030 + u), .6335 + h))
    raised(f"door_switch_plate_{nm}", flip_([(a, b) for a, b in box(1.880, -.030, 2.010 if s < 0 else 1.945, .022, .006)]), -.010, .0020, "trim", .001, top)
    for i, (x, u) in enumerate(((1.975, -.016), (1.975, .008), (1.930, -.016), (1.930, .008)) if s < 0 else ((1.912, -.004),)):
        raised(f"door_switch_{nm}{i}", flip_(box(x - .014, u - .010, x + .014, u + .010, .003)), .001, .0070, "button", .002, top)
    if s < 0:
        raised("door_mirror_knob", flip_([(1.898 + .011 * a, -.004 + .011 * b) for a, b in ring(32, 1)]), .001, .0070, "button", .002, top)
    # Tweeter in the corner of the window
    w = [(1.700, .962), (1.862, .966), (1.812, 1.030), (1.770, 1.020)]
    T = lambda x, z, h=0.: (lambda p: Vector((p.x, s * p.y, p.z)))(lift((x, side_y(x, z), z), -.030 - h))
    q = resample(rounded(w, .010, 5), .006)
    loft(f"tweeter_rim_{nm}", [[T(*p, h) for p in outset(q, g)] for g, h in ((.003, -.004), (.002, .0040), (-.001, .0040), (-.002, .0010))], "black_satin", COL, True, angle=60)
    sheet(f"tweeter_ground_{nm}", outset(q, -.0018), [], lambda a, b: T(a, b, .0012), "black_satin", COL, .008)
    dots(f"tweeter_mesh_{nm}", field(outset(q, -.005), .0052), T, .0016, "black", .0016)


def words_(name, body, lay, x, z, size, s):
    """Label on a door: reads forwards on either side of the car."""
    text(name, body, lambda a, b: lay(x + s * a, z + b, .0059), size, "mark", COL)


# ---------------------------------------------------------------- behind the doors
def rear_sides():
    """Side panels beside the rear seats, with an armrest and a loudspeaker; parcel shelf behind."""
    def y_(x, z):
        b = .055 + .040 * ease((x - 3.10) / .25) * ease((.75 - z) / .2)
        t = (z - .560) / .075
        if abs(t) < 1:
            b = max(b, .055 + .075 * (1 - abs(t) ** 3) ** .6)
        b += .020 * math.sin(math.pi * min(1, max(0, (belt(x) - z) / .20)))
        return side_y(x, z) - b
    for s, nm in SIDES:
        xs, n = np.linspace(2.795, 3.500, 60), 70
        rows = [[Vector((x, s * y_(x, .185 + (belt(x) - .185) * k / n), .185 + (belt(x) - .185) * k / n)) for k in range(n + 1)] for x in xs]
        loft(f"rear_side_{nm}", rows, "dash_skin", COL, angle=70)
        loft(f"rear_side_cap_{nm}", [[Vector((x, s * y_(x, belt(x)), belt(x))), Vector((x, s * (y_(x, belt(x)) + .010), belt(x) + .006)), Vector((x, s * (side_y(x, belt(x) + .006) - .006), belt(x) + .006))] for x in xs], "black_satin", COL)
        loft(f"rear_side_front_{nm}", [[r for r in rows[0]], [Vector((2.795, s * (side_y(2.795, r.z) - .012), r.z)) for r in rows[0]]], "black_satin", COL)
        P = lambda x, z, h=0., s=s: Vector((x, s * (y_(x, z) - h), z))
        q = [(3.040 + .062 * a, .770 + .062 * b) for a, b in ring(48, 1)]
        loft(f"rear_speaker_rim_{nm}", [[P(*p, h) for p in outset(q, g)] for g, h in ((.004, 0), (.002, .0030), (0, .0008))], "black_satin", COL, True)
        dots(f"rear_speaker_{nm}", field(outset(q, -.004), .0062), P, .0019, "black", .0006)
        stitch(f"rear_side_stitch_{nm}", [P(x, .632, .0006) for x in np.linspace(2.83, 3.20, 90)], mat="stitch")
    edge = lambda x: min(side_y(x, 1.045), .720) - .024
    loft("parcel_shelf", [[Vector((x, k * edge(x), z)) for k in np.linspace(-1, 1, 41)] for x, z in ((3.440, 1.000), (3.446, 1.018), (3.460, 1.024), (3.60, 1.026), (3.80, 1.026), (3.955, 1.024), (3.985, 1.034))], "headliner", COL, angle=60)
    loft("parcel_shelf_end", [[Vector((x, y, top_z(x, y) - d)) if d else Vector((x, y, 1.034)) for x, d in ((3.985, 0), (3.984, .010))] for y in np.linspace(-.570, .570, 40)], "headliner", COL)
    loft("rear_wall", [[Vector((3.470, k * (side_y(3.470, z) - .045), z)) for z in (.30, .50, .70, .80, .88, .94, 1.018)] for k in np.linspace(-1, 1, 12)], "black", COL)
    lay = lambda x, y, h=0.: Vector((x, y, 1.0262 + h))
    for s, nm in SIDES:
        q = [(3.70 + .060 * a, s * .40 + .115 * b) for a, b in oval(1, 1, .7, 48)]
        loft(f"shelf_speaker_rim_{nm}", [[lay(*p, h) for p in outset(q, g)] for g, h in ((.004, 0), (.002, .0030), (0, .0008))], "black_satin", COL, True)
        dots(f"shelf_speaker_{nm}", field(outset(q, -.004), .0066), lay, .0021, "black", .0006)


# ---------------------------------------------------------------- pillars and roof
SX, SY = [p[0] for p in SCREEN[4:10]], [p[1] for p in SCREEN[4:10]]
YR = .592  # where the headliner meets the side lining


def upper_sides():
    """One lining for the front pillar, roof edge, middle pillar and rear pillar, open at the windows."""
    front = [(x, float(np.interp(x, SX, SY)) + .004) for x in np.linspace(1.560, 2.075, 22)]
    front = [(x, top_z(x, y)) for x, y in front]
    roof = [(x, top_z(x, YR)) for x in np.linspace(2.120, 3.330, 26)]
    rear = [(x, top_z(x, y - .004)) for x, y in REAR_GLASS[4:9]]
    rear = [(3.385, top_z(3.385, .520)), *rear]
    low = [(x, belt(x) - .010) for x in np.linspace(3.480, 1.560, 40)]
    outer = front + roof + rear + [(3.93, 1.020), (3.700, 1.000)] + low
    g1 = rounded(outset([(1.905, .940), (2.402, .940), (2.784, .940), *GLASS1[3:]], -.004), [.004, .3, .004, .02, .3, .3, .3, .3, .3, .3, .05], 5)
    g1 = [(x, max(z, belt(x) + .004)) for x, z in g1]
    g2 = rounded(outset([(2.803, .940), (2.949, .940), (3.238, .940), (3.390, .990), *GLASS2[4:]], -.004), [.004, .3, .1, .05, .06, .03, .05, .1, .3, .3, .3, .02], 5)
    g2 = [(x, max(z, belt(x) + .004)) for x, z in g2]

    def at(x, z, d=.026):
        y = side_y(x, z)
        if y > .85:  # missed the car: the point lies on its very edge
            y = side_y(x, z - .012)
        p = lift((x, y, z), -d)
        return p
    for s, nm in SIDES:
        m = lambda p, s=s: Vector((p[0], s * p[1], p[2]))
        sheet(f"pillar_lining_{nm}", outer, [g1, g2], lambda x, z: m(at(x, z)), "headliner", COL, .016)
        for k, g in enumerate((g1, g2)):
            r = resample(g, .012)
            loft(f"window_return_{nm}{k}", [[m(at(*p, d)) for p in r] for d in (.026, .015, .0050)], "black_satin", COL, True, angle=50)
        loft(f"windscreen_return_{nm}", [[m(at(x, z, d)) for x, z in front] for d in (.026, .0070)], "headliner", COL)
        loft(f"rear_window_return_{nm}", [[m(at(x, z, d)) for x, z in rear] for d in (.026, .0070)], "headliner", COL)
        # Front pillar pad with the airbag tag
        tag = lambda u, v, h=0.: m(at(1.900 + .74 * u - .5 * v, 1.180 + .55 * u + .8 * v, .0268 + h))
        raised(f"airbag_tag_{nm}", box(-.020, -.006, .020, .006, .002), -.001, .0010, "black_satin", .0003, tag)


def headliner():
    fx = lambda y: float(np.interp(abs(y), (0, .200, .400, .520, .545, .62), (2.044, 2.052, 2.075, 2.090, 2.085, 2.11)))
    rx = lambda y: float(np.interp(abs(y), (0, .200, .400, .505, .528, .62), (3.352, 3.356, 3.366, 3.380, 3.400, 3.41)))
    at = lambda x, y, d=.027: lift((x, y, top_z(x, y)), -d)
    ys = np.linspace(-YR - .012, YR + .012, 61)
    loft("headliner", [[at(fx(y) + .004 + (rx(y) - fx(y) - .008) * t, y) for y in ys] for t in np.linspace(0, 1, 60)], "headliner", COL, angle=70)
    for nm, f, k in (("front", fx, 1), ("rear", rx, -1)):
        loft(f"headliner_{nm}", [[at(f(y) + k * dx, y, d) for dx, d in ((.004, .027), (0, .018), (-.002, .0070))] for y in np.linspace(-.545, .545, 50)], "headliner", COL, angle=60)
    v = lambda x, y, h=0.: at(x, y, .034 + h)
    for s, nm in SIDES:
        o = rounded([(2.070, s * .095), (2.110, s * .500), (2.262, s * .510), (2.235, s * .105)], [.02, .03, .035, .03], 7)
        o = resample(o, .015)
        loft(f"visor_{nm}", [[v(*p, h) for p in outset(o, g)] for g, h in ((-.002, .000), (0, .006), (-.003, .0145), (-.010, .0170))], "headliner", COL, True, angle=70)
        sheet(f"visor_face_{nm}", outset(o, -.010), [], lambda x, y: v(x, y, .0170), "headliner", COL, .02)
        q = rounded([(2.130, s * .20), (2.140, s * .38), (2.215, s * .385), (2.205, s * .205)], .010, 5)
        raised(f"visor_mirror_{nm}", q if s > 0 else q[::-1], .0165, .0185, "black_satin", .0006, v)
        tube(f"visor_rod_{nm}", [v(2.095, s * .480, .010), v(2.092, s * .530, .006), v(2.090, s * .540, -.012)], .004, "black_satin", COL, 12)


def overhead():
    """Lamp unit in the roof, camera cover and the inner mirror."""
    at = lambda x, y, h=0.: lift((x, y, top_z(x, y)), -.028 - h)
    o = resample(rounded([(2.105, -.055), (2.105, .055), (2.170, .105), (2.330, .092), (2.330, -.092), (2.170, -.105)], [.02, .02, .03, .03, .03, .03], 6), .010)
    loft("roof_console_edge", [[at(*p, h) for p in outset(o, g)] for g, h in ((0, -.006), (0, .010), (-.004, .016), (-.010, .018))], "soft_plastic", COL, True, angle=60)
    sheet("roof_console", outset(o, -.010), [], lambda x, y: at(x, y, .018), "trim", COL, .012)
    T = lambda x, y, h=0.: at(x, y, .018 + h)
    for s, nm in SIDES:
        raised(f"map_light_{nm}", rounded([(2.180, s * .030), (2.180, s * .085), (2.235, s * .082), (2.235, s * .030)], .008, 5), -.001, .0020, "door_light", .001, T)
    raised("sos_cover", box(2.262, -.022, 2.310, .022, .005), -.001, .0024, "black_satin", .001, T)
    text("sos_text", "SOS", lambda a, b: T(2.286 + b, a, .0026), .0080, "mark", COL)
    glass = lambda x, y, h=0.: lift((x, y, top_z(x, y)), -.0075 - h)
    c = resample(rounded([(1.900, -.040), (1.900, .040), (2.040, .075), (2.040, -.075)], .015, 6), .010)
    loft("camera_cover", [[glass(*p, h) for p in outset(c, g)] for g, h in ((0, 0), (-.002, .018), (-.012, .030), (-.030, .036))], "black_satin", COL, True, angle=60)
    sheet("camera_cover_face", outset(c, -.030), [], lambda x, y: glass(x, y, .036), "black_satin", COL, .01)
    m = Vector((1.985, -.002, 1.2050))
    tube("inner_mirror_arm", curve([glass(1.960, 0, .020), Vector((1.955, 0, 1.225)), m], 6), .0090, "black_satin", COL, 16)
    lay = frame(m + Vector((.018, 0, 0)), (.965, -.17, -.16))
    q = rounded([(-.122, -.022), (-.112, -.031), (.112, -.031), (.122, -.022), (.116, .030), (-.116, .030)], [.01, .01, .01, .01, .014, .014], 6)
    loft("inner_mirror_body", [[lay(u * k, v_ * k, h) for u, v_ in q] for k, h in ((.45, -.028), (.86, -.022), (.985, -.008), (1, .001), (.995, .0036), (.985, .0040))], "black_satin", COL, True, True, 60)
    sheet("inner_mirror_glass", outset(q, -.0020), [], lambda u, v_: lay(u, v_, .0043), "mirror", COL, .02)


def sills():
    """Plastic sills with the bright M2 tread plates, and the rubber seals of the door openings."""
    for s, nm in SIDES:
        loft(f"sill_cover_{nm}", [[Vector((x, s * y, z)) for y, z in ((.690, .186), (.700, .282), (.712, .302), (.745, .308), (.800, .300), (.822, .284), (.828, .250))] for x in np.linspace(1.540, 2.830, 40)], "soft_plastic", COL, True, True, 50)
        at = lambda u, v, h=0., s=s: Vector((2.180 - s * u, s * .772 - s * v, .3050 - .10 * abs(v) + h))
        plaque(f"sill_plate_{nm}", rounded([(-.270, -.0170), (.270, -.0170), (.270, .0170), (-.270, .0170)], .003, 5), [], at, .0020, "sill_plate", COL, .02)
        model_badge(f"sill_badge_{nm}", lambda u, v, h: at(u, v, .0020 + h), .0190, COL, .0004, "sill_plate", "black_satin")
        path = [Vector((x, s * (side_y(x, z) - .034), z)) for x, z in resample(rounded([(1.548, .905), (1.530, .640), (1.565, .285), (2.730, .305), (2.800, .480), (2.828, .720), (2.834, .960)], [.02, .1, .06, .06, .1, .1, .02], 6), .03)]
        tube(f"door_seal_{nm}", [p for p in path if p.z < .84], .0065, "rubber", COL, 10)


def lining():
    floor()
    doors()
    rear_sides()
    upper_sides()
    headliner()
    overhead()
    sills()
