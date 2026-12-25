"""Cabin of the NSX-R, right-hand drive: padded dash, silver console, carbon-look gauges, MOMO wheel, titanium knob."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from wheels import HONDA_H

COL = "Interior"
DRIVER = .370
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0.), 1.))


def frame(o, n):
    """Drawing plane seen from the driver: u to the right (y), v up, h towards the eye."""
    o, n = Vector(o), Vector(n).normalized()
    u = Vector((0, 1, 0))
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    v = v if v.z > 0 else -v
    return lambda a, b, h=0.: o + u * a + v * b + n * h


def box(x0, y0, x1, y1, r=.002, n=5):
    return rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], min(r, abs(x1 - x0) * .49, abs(y1 - y0) * .49), n)


def stitch(name, pts, length=.0048, gap=.0024, r=.00050, mat="stitch"):
    """Row of single stitches along a line."""
    pts = [Vector(p) for p in pts]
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


def knob(name, lay, u, v, r, tall, mat="button", dot=True, base=None):
    at = lambda a, e, h: lay(u + a, v + e, h)
    if base:
        loft(f"{name}_base", [[at(x * q, y * q, h) for x, y in ring(40, 1)] for q, h in ((base, 0), (base, .0016), (base - .001, .0022), (r, .0022))], "black_satin", COL, True)
    teeth = lambda q, i: q * (1 - .030 * (i % 2))
    loft(name, [[at(x * (teeth(q, i) if cut else q), y * (teeth(q, i) if cut else q), h) for i, (x, y) in enumerate(ring(64, 1))] for q, h, cut in ((r, 0, 1), (r * .97, tall * .86, 1), (r * .90, tall, 0), (r * .80, tall * 1.02, 0), (r * .02, tall, 0))], mat, COL, True, angle=35)
    if dot:
        raised(f"{name}_dot", [(u + x * r * .07, v + r * .62 + y * r * .22) for x, y in ring(12, 1)], tall * 1.0, tall * 1.03, "mark", .0001, lay)


def key(name, body, lay, x0, y0, x1, y1, h=.0024, size=.0030, mat="button", r=.0012, tone="mark"):
    raised(name, box(x0, y0, x1, y1, r), -.001, h, mat, .0006, lay)
    if body:
        text(f"{name}_label", body, lambda a, b: lay((x0 + x1) / 2 + a, (y0 + y1) / 2 + b, h + .0002), size, tone, COL)


def well(name, poly, lay, depth, mat="black_satin", floor_="black", k=.96):
    """Pocket sunk into a panel."""
    c = np.mean(poly, 0)
    small = [tuple(c + (np.array(p) - c) * k) for p in poly]
    loft(f"{name}_wall", [[lay(*p, .0004) for p in poly], [lay(*p, -.001) for p in poly], [lay(*p, -depth) for p in small]], mat, COL, True, angle=50)
    sheet(f"{name}_floor", small, [], lambda a, b: lay(a, b, -depth), floor_, COL, .02)


# ---------------------------------------------------------------- dashboard
def base_x(y):
    return 1.262 + .100 * (abs(y) / .70) ** 2.2


def dash_z(x, y):
    """Top of the dash: rises gently towards the cabin and stays clear of the windscreen."""
    z = .770 + .034 * ease((x - 1.27) / .24)
    g = top_z(x, y) - .016 - .020 * ease((x - base_x(y)) / .05)
    return min(z, g)


def dash_line(y):
    """Lower edge of the upper pad: an arch over the glovebox on the passenger side."""
    if y > .02:
        return .690
    a = (y + .37) / .33
    return .676 + .032 * (1 - min(1, abs(a)) ** 2.6) - .012 * ease((-.62 - y) / .08)


def face_x(z, y):
    """Front of the pad, bulging towards the passenger."""
    return 1.628 + .012 * math.sin(math.pi * min(1, max(0, (z - .66) / .15))) - .040 * ease((abs(y) - .55) / .16)


def dashboard():
    ys = np.linspace(-.690, .690, 121)
    rows = []
    for y in ys:
        b, lo, e = base_x(y), dash_line(y), face_x(.74, y)
        r = [Vector((b + (e - .055 - b) * t, y, 0)) for t in np.linspace(0, 1, 16)]
        for p in r:
            p.z = dash_z(p.x, y)
        zt = r[-1].z
        r += [Vector((e - .055 + .055 * math.sin(a), y, zt - .040 * (1 - math.cos(a)))) for a in np.linspace(.12, math.pi / 2, 10)]
        r += [Vector((face_x(z, y), y, z)) for z in np.linspace(zt - .048, lo + .004, 8)]
        r += [Vector((e - .004, y, lo)), Vector((e - .020, y, lo - .003)), Vector((e - .075, y, lo - .010))]
        k = ease((.236 - abs(y - DRIVER - .010)) / .016)  # open under the hood, or the pad would hide the dials
        for p in r:
            p.z += (min(p.z, .664) - p.z) * k * ease((p.x - 1.478) / .030)
        rows.append(r)
    loft("dash_pad", rows, "dash_skin", COL, angle=70)
    line = lambda dz, ys_: [Vector((face_x(dash_line(y) + dz, y) + .0007, y, dash_line(y) + dz)) for y in ys_]
    for i, dz in enumerate((.0085, .0130)):
        stitch(f"dash_stitch_{i + 1}", line(dz, np.linspace(-.655, -.125, 90)))
    seam_ = [Vector((base_x(y) + .150, y, dash_z(base_x(y) + .150, y) + .0003)) for y in np.linspace(-.66, .66, 60)]
    tube("dash_top_joint", seam_, .0010, "black", COL, 6)
    # Demister slot at the foot of the windscreen
    for i, (a, b) in enumerate(((-.52, -.06), (.06, .52))):
        rows = [[Vector((base_x(y) + dx, y, dash_z(base_x(y) + dx, y) + h)) for dx, h in ((.044, .0006), (.046, .0018), (.062, .0018), (.064, .0006))] for y in np.linspace(a, b, 40)]
        loft(f"demister_frame{i + 1}", rows, "black_satin", COL)
        for k in range(38):
            y = a + (b - a) * (k + .5) / 38
            slab(f"demister_slot{i + 1}_{k + 1}", [(base_x(y) + .048, y - .0035), (base_x(y) + .060, y - .0035), (base_x(y) + .060, y + .0035), (base_x(y) + .048, y + .0035)], "z", dash_z(base_x(y) + .054, y) + .0012, dash_z(base_x(y) + .054, y) + .0022, "black", COL, 0)
    lower_dash()
    end_vents()


def lower_dash():
    # Passenger: the padded glovebox, a drum that hangs below the arch
    f, rows = lambda y: ease((y + .660) / .050) * ease((-.135 - y) / .040), []
    for y in np.linspace(-.655, -.140, 70):
        k = f(y) ** .5
        lo = dash_line(y) - .010
        rows.append([Vector((1.555 + (.098 * k + .004) * math.sin(math.pi * min(1, .06 + t * 1.02)) ** .60, y, lo - (lo - .432) * t)) for t in np.linspace(0, .97, 34)])
    loft("glovebox", rows, "leather", COL, angle=70)
    lay = lambda u, v, h=0.: Vector((1.6525 + h - 1.6 * (v / .20) ** 2 * .02, -.395 + u, .572 + v))
    raised("glovebox_latch_frame", box(-.040, -.0165, .040, .0165, .012, 8), -.004, .0045, "black_satin", .002, lay)
    raised("glovebox_latch_pocket", box(-.034, -.0115, .034, .0115, .009, 8), .0040, .0047, "black", .0002, lay)
    raised("glovebox_latch", box(-.029, -.0080, .010, .0090, .005, 6), .0040, .0080, "button", .002, lay)
    raised("glovebox_lock", [(.0225 + x * .0062, y * .0062) for x, y in ring(28, 1)], .0040, .0066, "chrome_satin", .001, lay)
    raised("glovebox_keyhole", box(.0217, -.0036, .0233, .0036, .0004, 3), .0062, .0068, "black", .0001, lay)
    # Closing panel below and behind it
    rows = [[Vector((x, y, z)) for x, z in ((1.655, .690), (1.545, .670), (1.535, .440), (1.560, .425), (1.500, .405), (1.300, .440), (1.230, .600))] for y in np.linspace(-.690, -.100, 12)]
    loft("dash_underside_left", rows, "plastic", COL, angle=30)
    # Driver: knee panel with the ignition lock
    rows = []
    for y in np.linspace(.105, .690, 60):
        q = ease((y - .105) / .06) * ease((.690 - y) / .05)
        rows.append([Vector((x, y, z)) for x, z in ((1.600, .700), (1.622 + .014 * q, .672), (1.628 + .030 * q, .620), (1.618 + .034 * q, .560), (1.590 + .030 * q, .505), (1.555 + .012 * q, .478), (1.480, .462), (1.300, .480), (1.230, .620))])
    loft("dash_knee_panel", rows, "plastic", COL, angle=50)
    o = frame((1.652, .505, .585), (1, 0, .10))
    raised("ignition_plate", [(x * .044 + .006, y * .034) for x, y in ring(56, 1)], -.012, .0060, "black_satin", .004, o)
    loft("ignition_glow", [[o(x * r, y * r, h) for x, y in ring(56, 1)] for r, h in ((.0225, .0058), (.0215, .0085), (.0190, .0090), (.0178, .0070))], "key_glow", COL, True)
    loft("ignition_ring", [[o(x * r, y * r, h) for x, y in ring(56, 1)] for r, h in ((.0178, .0060), (.0175, .0120), (.0160, .0130), (.0145, .0100), (.0120, .0085), (.0001, .0085))], "alu", COL, True)
    raised("ignition_slot", box(-.0012, -.0060, .0012, .0060, .0005, 3), .0083, .0088, "black", .0001, o)
    text("ignition_text", "PUSH", lambda a, b: o(.0320 - b, a, .0063), .0034, "mark", COL)


def end_vents():
    """Tall outlets at both ends of the dash, turned a little towards the seats."""
    for s, nm in SIDES:
        lay = frame((1.612, s * .640, .632), (1, -s * .42, .05))
        q = [(s * a, b) for a, b in ((-.046, -.088), (.030, -.112), (.046, .058), (-.034, .066))]
        q = q if s > 0 else q[::-1]
        poly = rounded(q, .010, 6)
        raised(f"dash_end_{nm}", outset(poly, .018), -.10, 0, "plastic", .006, lay)
        inner = outset(poly, -.004)
        loft(f"end_vent_frame_{nm}", [[lay(*p, h) for p in outset(poly, g)] for g, h in ((.002, -.001), (.001, .0022), (-.002, .0022), (-.004, -.002))], "black_satin", COL, True)
        sheet(f"end_vent_back_{nm}", inner, [], lambda a, b: lay(a, b, .0004), "black", COL, .02)
        for i, v in enumerate(np.linspace(-.088, .050, 9)):
            xs = [a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in zip(inner, inner[1:] + inner[:1]) if (a[1] > v) != (b[1] > v)]
            if len(xs) > 1:
                a, b = min(xs) + .001, max(xs) - .001
                loft(f"end_vent_slat_{nm}{i + 1}", [[lay(u, v + dv, h) for dv, h in ((-.0050, .0008), (.0010, .0030), (.0022, .0026), (-.0036, .0004))] for u in (a, b)], "black_satin", COL, True, True)
        raised(f"dash_side_tray_{nm}", box(-.020, .078, .024, .128, .008, 6), -.03, .010, "soft_plastic", .004, lay)


# ---------------------------------------------------------------- instruments
G = frame((1.562, DRIVER + .008, .770), (.93, 0, .33))


def binnacle():
    """Hood: a padded arch that grows out of the dash and shades the dials."""
    arch = [(-.236, -.095), (-.238, -.030), (-.224, .035), (-.186, .075), (-.120, .097), (-.030, .104), (.060, .101), (.135, .085), (.196, .052), (.232, .005), (.246, -.050), (.250, -.100)]
    path = [(p.x, p.y) for p in curve([(*p, 0) for p in arch], 7)]
    c = (0, -.080)
    k = lambda q, dz=0.: [(c[0] + (a - c[0]) * q, c[1] + (b - c[1]) * q + dz) for a, b in path]
    L = lambda pts, x: [Vector((x + .10 * (b + .1) * -.55, DRIVER + .008 + a, .775 + b)) for a, b in pts]
    fit = lambda pts, x, q: [Vector((p.x, p.y, p.z + (min(p.z, dash_z(min(p.x, 1.56), p.y) - .012) - p.z) * q)) for p in L(pts, x)]
    rows = [fit(k(1.02), 1.400, 1.), fit(k(1.030), 1.455, .55), fit(k(1.034), 1.510, .20), L(k(1.032), 1.570), L(k(1.030), 1.640), L(k(1.026), 1.700), L(k(1.014), 1.716), L(k(.996), 1.722), L(k(.976), 1.716), L(k(.968), 1.700)]
    loft("binnacle_hood", rows, "leather", COL, angle=70)
    loft("binnacle_inside", [L(k(.968), 1.700), L(k(.950), 1.640), L(k(.930), 1.560), L(k(.920), 1.530)], "plastic", COL, angle=70)
    for i, (q, x) in enumerate(((1.0305, 1.6900), (1.0300, 1.6840))):
        stitch(f"binnacle_stitch{i + 1}", L(k(q + .003), x))
    # Grey face plate
    top = [(-.196, -.066), (-.192, -.030), (-.170, .018), (-.128, .046), (-.060, .062), (.030, .064), (.105, .050), (.160, .022), (.196, -.022), (.206, -.070)]
    plate = [(p.x, p.y) for p in curve([(*p, 0) for p in top], 6)]
    sheet("gauge_plate", plate, [], lambda a, b: G(a, b, 0), "gauge_plate", COL, .012)
    big = outset(plate, .055)
    sheet("gauge_surround", [p if p[1] > -.080 else (p[0], -.080) for p in big], [], lambda a, b: G(a, b, -.004), "black", COL, .02)
    dial("tacho", (-.058, -.006), .0480, [str(i) for i in range(10)], 237, -37, 5, None)
    dial("speedo", (.058, -.008), .0540, [str(i * 20) if i else "0" for i in range(16)], 234, -57, 2, 2)
    text("tacho_unit", "x1000r/min", lambda a, b: G(-.058 + a, -.006 - .0300 + b, .0016), .0032, "gauge_text", COL)
    text("speedo_unit", "km/h", lambda a, b: G(.058 + a + .2 * b, -.008 - .0365 + b, .0016), .0044, "gauge_text", COL)
    for nm, u, v, m in (("red", -.0330, .0090, "tell_red"), ("green", -.0350, -.0030, "tell_green")):
        sheet(f"tacho_{nm}", [(u + x * .0026, v + y * .0026) for x, y in ring(20, 1)], [], lambda a, b: G(a, b, .0016), m, COL, .002)
    small("temperature", (-.1335, .0080), .0195, ("C", "H"), 110)
    small("oil_pressure", (-.1600, -.0340), .0185, ("0", "4", "8"), 118)
    small("fuel", (.1420, -.0040), .0195, ("E", "F"), 110)
    small("voltmeter", (.1660, -.0480), .0185, ("8", "12", "16"), 118)
    for nm, q in (("a", box(-.026, .0480, .032, .0570, .0015, 3)), ("b", box(-.020, .0350, .022, .0440, .0015, 3)), ("c", rounded([(-.010, .0220), (.012, .0220), (.0145, .0310), (-.0125, .0310)], .0015, 3)), ("d", box(-.118, .0400, -.094, .0475, .0015, 3)), ("e", box(.112, .0290, .134, .0365, .0015, 3))):
        raised(f"warning_window_{nm}", q, -.001, .0008, "window_black", .0003, G)
    text("warning_belt", "SRS", lambda a, b: G(.001 + a, .0265 + b, .0011), .0030, "mark_dim", COL)
    for nm, u, v, digits, w in (("odometer", -.1080, -.0590, "002002", .0058), ("trip", .1190, -.0615, "000.0", .0062)):
        n = len(digits.replace(".", ""))
        raised(f"{nm}_window", box(u - n * w / 2 - .003, v - .0062, u + n * w / 2 + .003, v + .0062, .001, 3), -.001, .0005, "black", .0002, G)
        for i, ch in enumerate(digits.replace(".", "")):
            a0 = u + (i - (n - 1) / 2) * w
            last = nm == "trip" and i == n - 1
            loft(f"{nm}_drum{i + 1}", [[G(a0 + e, v + .0050 * math.sin(t), .0006 + .0012 * math.cos(t)) for t in np.linspace(-1.45, 1.45, 8)] for e in (-w * .46, w * .46)], "mark" if last else "drum", COL)
            text(f"{nm}_digit{i + 1}", ch, lambda a, b, a0=a0: G(a0 + a, v + b, .0021), .0058, "drum" if last else "mark", COL)
    revolve("trip_knob", G(.1420, -.0640, 0), G(0, 0, 1) - G(0, 0, 0), [(.0030, 0), (.0030, .016), (.0044, .0165), (.0044, .024), (.0036, .0252), (.0001, .0252)], "black_satin", COL, 24)


def polar(c, r, a, h):
    return G(c[0] + r * math.cos(a), c[1] + r * math.sin(a), h)


def bezel(name, c, r):
    loft(f"{name}_ring", [[polar(c, q, a, h) for q, h in ((r + .0018, -.001), (r + .0017, .0040), (r + .0008, .0058), (r - .0006, .0060), (r - .0020, .0046), (r - .0032, .0010))] for a in np.linspace(0, 2 * math.pi, 97)], "gauge_ring", COL, angle=60)
    sheet(f"{name}_face", [(c[0] + x * (r - .0026), c[1] + y * (r - .0026)) for x, y in ring(72, 1)], [], lambda a, b: G(a, b, .0010), "gauge", COL, .012)


def tick(name, c, a, r0, r1, w, mat="gauge_text"):
    d, e = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
    add(name, [G(*(Vector(c) + d * r + e * k), .0015) for r, k in ((r0, -w), (r0, w), (r1, w), (r1, -w))], [(0, 1, 2, 3)], mat, COL)


def hand(name, c, a, r, tail, w, hub):
    d, e = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
    at = lambda q, k, h: G(*(Vector(c) + d * q + e * k), h)
    add(f"{name}_needle", [at(-tail, -w, .0050), at(-tail, w, .0050), at(r, w * .45, .0042), at(r, -w * .45, .0042), at(-tail, 0, .0062), at(r, 0, .0050)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], "needle", COL)
    loft(f"{name}_cap", [[polar(c, q, t, h) for t in np.linspace(0, 2 * math.pi, 33)] for q, h in ((hub, .0012), (hub, .0044), (hub * .85, .0050), (.0001, .0050))], "needle_cap", COL)


def dial(name, c, r, labels, a0, a1, parts, small_every):
    """Black carbon-look face, orange figures, a yellow hand that rests just below zero."""
    bezel(name, c, r)
    n = len(labels) - 1
    ang = lambda q: math.radians(a0 + (a1 - a0) * q)
    for i, t in enumerate(labels):
        a = ang(i / n)
        minor = small_every and i % small_every
        tick(f"{name}_tick{i}", c, a, r - (.0098 if not minor else .0082), r - .0036, .00065 if not minor else .00045)
        size = .0062 if not small_every else (.0038 if minor else .0060)
        rr = r - (.0150 if len(t) < 3 else .0178) + (.0016 if minor else 0)
        lettering(f"{name}_number{i}", t, lambda u, v, a=a, rr=rr: G(c[0] + rr * math.cos(a) + u, c[1] + rr * math.sin(a) + v - size / 2, .0015), size * .92, size * .62, size * .19, "gauge_text", COL, .42, corner=.36)
        for j in range(1, parts * 2 if i < n else 0):
            tick(f"{name}_minor{i}_{j}", c, ang((i + j / (parts * 2)) / n), r - (.0072 if j % 2 == 0 else .0058), r - .0036, .00022)
    hand(name, c, math.radians(a0 - 7), r - .0090, .0085, .00125, .0068)


def small(name, c, r, labels, rest):
    bezel(name, c, r)
    sg = 1 if c[0] < 0 else -1  # the left pair is marked on the right, the right pair on the left
    ang = lambda q: math.radians(-52 + 104 * q) if sg > 0 else math.radians(232 - 104 * q)
    for i in range(9):
        tick(f"{name}_tick{i}", c, ang(i / 8), r - (.0072 if i % 4 == 0 else .0058), r - .0036, .00055 if i % 4 == 0 else .00030)
    for i, t in enumerate(labels):
        a = ang(i / max(1, len(labels) - 1))
        text(f"{name}_label{i}", t, lambda u, v, a=a: G(c[0] + (r - .0100) * math.cos(a) + u, c[1] + (r - .0100) * math.sin(a) + v, .0015), .0033, "gauge_text", COL)
    hand(name, c, math.radians(-64 if sg > 0 else 244), r - .0060, .0040, .00080, .0036)


# ---------------------------------------------------------------- console
CP = curve([Vector(p) for p in ((1.602, 0, .776), (1.700, 0, .672), (1.800, 0, .564), (1.868, 0, .494), (1.915, 0, .4660), (1.980, 0, .4560), (2.080, 0, .4520), (2.222, 0, .4480))], 12)
CR = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(CP, CP[1:])])])


def C(u, s, h=0.):
    """Point on the console: u to the right, s along the panel from the top, h above it."""
    i = int(np.clip(np.searchsorted(CR, s), 1, len(CP) - 1))
    p = Vector([float(np.interp(s, CR, [q[k] for q in CP])) for k in range(3)])
    j0, j1 = max(i - 3, 0), min(i + 3, len(CP) - 1)
    t = (CP[j1] - CP[j0]).normalized()
    return Vector((p.x, u, p.z)) + Vector((-t.z, 0, t.x)) * h


def D(s0):
    """Same plane with v upwards, for lettering and controls."""
    return lambda u, v, h=0.: C(u, s0 - v, h)


def half(s):
    return float(np.interp(s, (0, .06, .20, .36, .46, .70), (.1180, .1160, .1080, .1000, .0980, .0960)))


def console():
    end = float(CR[-1])
    edge = [(half(s), s) for s in np.linspace(.002, end - .002, 60)]
    outline = [(-u, s) for u, s in edge] + edge[::-1]
    outline = outline[::-1]
    vents = [box(-.1000, .0500, -.0016, .1050, .003), box(.0016, .0500, .1000, .1050, .003)]
    clock = rounded([(-.062, .0140), (.046, .0140), (.040, .0385), (-.056, .0385)], .003, 4)
    climate, audio = box(-.0920, .1250, .0920, .1680, .014, 7), box(-.0900, .1800, .0900, .2660, .014, 7)
    tray = box(-.0800, .2840, .0800, .3700, .004, 5)
    speaker = box(-.0850, .3890, -.0560, .4140, .004, 5)
    boot_ = box(-.0300, .4100, .0560, .5380, .012, 6)
    brake = rounded([(-.090, .4300), (-.0400, .4300), (-.0400, .6350), (-.0720, .6350), (-.0900, .5600)], .012, 6)
    windows = box(-.0260, .5700, .0780, .6330, .006, 6)
    lay = lambda u, s: C(u, s, 0)
    top = rounded([(-.1090, .0070), (.1090, .0070), (.1055, .1100), (-.1055, .1100)], .004, 5)
    sheet("console_panel", outline, [top, climate, audio, tray, speaker, boot_, brake, windows], lay, "console", COL, .0065)
    for nm, poly, d in (("clock", clock, .014), ("climate", climate, .0045), ("audio", audio, .0045), ("vent_L", vents[0], .030), ("vent_R", vents[1], .030), ("speaker", speaker, .006), ("tray", tray, .004), ("windows", windows, .007), ("gear", boot_, .045)):
        well(f"console_{nm}", poly, C, d, "console" if nm in ("tray", "windows", "gear") else "black_satin", "panel" if nm in ("climate", "audio") else "black")
        loft(f"console_{nm}_edge", [[C(*p, h - (.0010 if nm[:4] in ("vent", "cloc") else 0)) for p in outset(poly, g)] for g, h in ((.0022, .0001), (.0010, .0010), (0, .0006), (-.0006, -.0012))], "black_satin" if nm[:4] in ("vent", "cloc") else "console", COL, True, angle=60)
    # The outlets and the clock sit in one dark field with a bright rim
    sheet("console_vent_panel", outset(top, -.0006), [*vents, clock], lambda a, b: C(a, b, -.0010), "panel", COL, .006)
    loft("console_top_edge_rim", [[C(*p, h) for p in outset(top, g)] for g, h in ((.0026, .0001), (.0012, .0012), (0, .0006), (-.0006, -.0016))], "console", COL, True, angle=60)
    # Vents: blades, uprights and a tab each
    for i, (a, b) in enumerate(((-.1000, -.0016), (.0016, .1000))):
        for j, s in enumerate(np.linspace(.0560, .0980, 5)):
            loft(f"centre_vent_blade{i}{j + 1}", [[C(u, s + ds, h) for ds, h in ((-.0036, -.0040), (-.0030, -.0022), (.0036, -.0080), (.0030, -.0100))] for u in (a + .001, b - .001)], "black_satin", COL, True, True)
        m = (a + b) / 2
        raised(f"centre_vent_tab{i}", box(m - .012, .0735, m + .012, .0805, .002, 4), -.006, .0015, "button", .001, C)
        for j, u in enumerate(np.linspace(a + .012, b - .012, 6)):
            loft(f"centre_vent_upright{i}{j}", [[C(u + d, s, -.013) for d in (-.0008, .0008)] for s in (.0510, .1030)], "black_satin", COL)
    raised("clock_window", box(-.040, .0180, .026, .0350, .002, 4), -.0135, -.006, "screen", .0005, C)
    text("clock_digits", "12:45", lambda a, b: C(-.007 + a, .0265 - b, -.0056), .0085, "lamp_red", COL)
    for i, u in enumerate((-.0480, .0330)):
        key(f"clock_button{i}", "", lambda a, b, h=0.: C(a, b, h - .010), u - .004, .0215, u + .004, .0315)
    climate_audio()
    # Lidded tray, bowed and brushed
    q = box(-.0785, .2855, .0785, .3685, .004, 5)
    loft("console_lid", [[C(u, s, .0010 + .0060 * (1 - (u / .0785) ** 2) * math.sin(math.pi * min(1, max(0, (s - .2840) / .0865))) ** .7 + (.0030 if s > .3590 else 0)) for u in np.linspace(-.0785, .0785, 30)] for s in np.linspace(.2855, .3685, 26)], "lid", COL, angle=70)
    raised("console_lid_gap", outset(q, .0012), -.003, .0004, "black", .0002, C)
    for i in range(5):
        raised(f"console_speaker_slot{i + 1}", box(-.0820 + .0052 * i, .3920, -.0795 + .0052 * i, .4110, .001, 3), -.0055, -.0002, "black_satin", .0004, C)
    # Window switches: four rocker keys in a sunk plate
    for i, (u, s) in enumerate(((-.0010, .5860), (.0520, .5860), (-.0010, .6165), (.0520, .6165))):
        raised(f"console_switch{i + 1}", box(u - .0215, s - .0118, u + .0215, s + .0118, .0100, 7), -.007, .0002, "button", .0022, C)
        raised(f"console_switch_mark{i + 1}", box(u - .006, s - .0008, u + .006, s + .0008, .0004, 2), .0001, .0004, "mark_dim", .0001, C)
    console_sides()
    armrest()
    gear()
    handbrake()


def climate_audio():
    c = D(.1465)
    b = lambda u, v, h=0.: c(u, v, h - .0045)
    raised("climate_screen", box(-.0420, -.0030, .0380, .0165, .002, 4), 0, .0022, "screen", .0006, b)
    for u, t in ((-.030, "25"), (.020, "AUTO")):
        text(f"climate_text{t}", t, lambda a, e, u=u: b(u + a, .0065 + e, .0024), .0060, "lamp_red", COL)
    for i, t in enumerate(("REC", "FRESH", "DEF", "MODE", "A/C")):
        key(f"climate_key{i + 1}", t, b, -.0465 + .0186 * i, -.0165, -.0290 + .0186 * i, -.0065, .0050, .0024)
    for nm, u, t in (("temp", -.0690, "AUTO"), ("fan", .0690, "OFF")):
        knob(f"climate_{nm}", b, u, 0, .0165, .0190, dot=False, base=.0185)
        text(f"climate_{nm}_text", t, lambda a, e, u=u: b(u + a, e, .0197), .0034, "mark", COL)
    c2 = D(.2230)
    a = lambda u, v, h=0.: c2(u, v, h - .0045)
    raised("cassette_slot_frame", box(-.0440, .0200, .0400, .0385, .002, 4), 0, .0028, "black_satin", .0008, a)
    raised("cassette_slot", box(-.0390, .0255, .0350, .0335, .001, 3), .0024, .0030, "black", .0002, a)
    text("cassette_text", "CASSETTE", lambda u, v: a(.018 + u, .0228 + v, .0031), .0018, "mark", COL)
    for i, (u, v, w, t) in enumerate(((-.0760, .0300, .0110, ""), (-.0600, .0300, .0110, ""), (.0540, .0300, .0130, "EJ"), (.0720, .0300, .0130, "PRG"), (-.0660, .0110, .0290, "AM/FM"), (.0660, .0110, .0290, "SEEK"))):
        key(f"audio_key{i + 1}", t, a, u - w / 2, v - .0042, u + w / 2, v + .0042, .0050, .0022, r=.004)
    for i in range(5):
        key(f"audio_top{i + 1}", "", a, -.0435 + .0176 * i, .0080, -.0270 + .0176 * i, .0165, .0046)
    raised("audio_screen", box(-.0430, -.0230, .0430, .0060, .002, 4), 0, .0022, "screen", .0006, a)
    text("audio_text", "FM1  80.0", lambda u, v: a(u, -.0070 + v, .0024), .0070, "lamp_red", COL)
    for nm, u, t in (("volume", -.0670, "VOL"), ("tune", .0670, "TUNE")):
        knob(f"audio_{nm}", a, u, -.0130, .0170, .0180, dot=False, base=.0190)
        text(f"audio_{nm}_text", t, lambda x, e, u=u: a(u + x, -.0130 + e, .0187), .0032, "mark", COL)
    for i in range(6):
        key(f"audio_preset{i + 1}", str(i + 1), a, -.0430 + .0145 * i, -.0365, -.0295 + .0145 * i, -.0270, .0052, .0032)


def console_sides():
    """Padded leather that wraps from the dash down to the floor on both sides of the panel."""
    end = float(CR[-1])
    ss = np.linspace(0, end, 90)
    for s, nm in SIDES:
        rows = []
        for q in ss:
            u, p = half(q), C(0, q)
            t = ease((q - .02) / .10)
            top = .010 + .012 * ease(q / .1) * ease((.62 - q) / .3 + .4)
            flare = .020 + .022 * ease((.42 - q) / .42)
            r = [C(s * (u - .0020), q, -.004), C(s * (u + .0006), q, .0020), C(s * (u + .005), q, .0062), C(s * (u + .012), q, .0070), C(s * (u + flare * .8), q, .0010), C(s * (u + flare + .006), q, -.012)]
            low = r[-1]
            back = max(.0, (p.z - .47)) * .55
            for k in np.linspace(.12, 1, 14):
                z = low.z + (.176 - low.z) * k
                r.append(Vector((low.x - back * .35 * math.sin(math.pi * k), s * (abs(low.y) + .016 * math.sin(math.pi * k * .9) - .010 * k), z)))
            rows.append(r)
        loft(f"console_side_{nm}", rows, "leather", COL, angle=70)
        for i, d in enumerate((.0088, .0135)):
            stitch(f"console_stitch_{nm}{i}", [C(s * (half(q) + d), q, .0076 - .0004 * i) for q in np.linspace(.01, end - .01, 160)])
        # Second seam lower down, over the footwell
        k = 9
        stitch(f"console_seam_{nm}", [r[k] + Vector((0, s * .0007, 0)) for r in rows[int(.30 * 90):]])
    cap = [Vector((1.600, y, .7765)) for y in np.linspace(-.150, .160, 20)]
    loft("console_top_edge", [cap, [p + Vector((-.030, 0, -.004)) for p in cap], [p + Vector((-.060, 0, -.05)) for p in cap]], "dash_skin", COL)


def armrest():
    x0, x1, w = 2.2230, 2.6300, .1020
    sect = lambda q, z0, z1, r: [(-q, z0), (-q, z1 - r), (-q + r * .3, z1 - r * .3), (-q + r, z1), (q - r, z1), (q - r * .3, z1 - r * .3), (q, z1 - r), (q, z0)]
    for nm, z0, z1, r, mat in (("base", .176, .4420, .006, "leather"), ("lid", .4460, .5080, .017, "leather")):
        rows = []
        for x, g in ((x0, .012), (x0 + .003, .004), (x0 + .012, 0), (x1 - .02, 0), (x1, .004)):
            rows.append([Vector((x, y, z)) for y, z in [(p.x, p.y) for p in curve([(*p, 0) for p in sect(w - g, z0, z1 - g, r)], 5)]])
        loft(f"armrest_{nm}", rows, mat, COL, True, True, 50)
    for s, nm in SIDES:
        stitch(f"armrest_stitch_{nm}", [Vector((x, s * (w + .0008), .4530)) for x in np.linspace(x0 + .014, x1 - .01, 60)])
        stitch(f"armrest_stitch_low_{nm}", [Vector((x, s * (w + .0008), .4350)) for x in np.linspace(x0 + .014, x1 - .01, 60)])
    stitch("armrest_stitch_front", [Vector((x0 + .0006, y, .4530)) for y in np.linspace(-w + .02, w - .02, 34)])


def gear():
    """Titanium ball on a short lever, with a knitted boot in creases."""
    c, top = Vector((1.972, .013, .4500)), Vector((1.962, .010, .5480))
    rows = []
    for q in np.linspace(0, 1, 40):
        m = c.lerp(top, q ** .9)
        r = .0145 + .038 * (1 - q) ** 1.7
        e = 1 - ease((q - .05) / .3) * .85
        fold = .0013 * math.sin(q * 30) * (1 - q) ** .5
        rows.append([m + Vector((math.copysign(abs(a) ** (1 - .45 * e), a) * (r * 1.04 + fold + .0018 * math.sin(6 * math.atan2(b, a) + q * 5) * (1 - q)), math.copysign(abs(b) ** (1 - .45 * e), b) * (r * .98 + fold), 0)) for a, b in ring(72, 1)])
    loft("gear_boot", rows, "boot_mesh", COL, True, angle=80)
    axis = (top - c).normalized()
    revolve("gear_collar", top - axis * .004, axis, [(.0150, 0), (.0150, .007), (.0110, .009), (.0095, .017), (.0001, .017)], "titanium", COL, 40)
    o, r = top + axis * .0350, .0242
    revolve("gear_knob", o, axis, [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-1.16, math.pi / 2 - .01, 40)], "titanium", COL, 72, 80)
    sg = frame(o + axis * r * .985, axis)
    pat = lambda n, st: ribbons(f"gear_pattern{n}", [st], lambda u, v: o + (Vector(sg(u, v, 0)) - o).normalized() * (r + .0002), .0007, "black", COL)
    for n, st in enumerate(([(-.0060, -.0050), (-.0060, .0050)], [(0, -.0050), (0, .0050)], [(.0060, -.0050), (.0060, .0050)], [(-.0060, 0), (.0060, 0)])):
        pat(n, st)
    frame_ = box(-.0300, .4100, .0560, .5380, .012, 6)
    loft("gear_boot_rim", [[C(*p, h) for p in outset(frame_, g)] for g, h in ((-.001, -.010), (-.006, -.008), (-.012, -.020))], "black_satin", COL, True)
    raised("console_ashtray", box(-.024, .5080, .050, .5360, .004, 5), -.012, -.002, "black_satin", .002, C)


def handbrake():
    """Lever along the passenger side in a scooped silver tray; leather with fine holes."""
    tray = rounded([(-.090, .4300), (-.0400, .4300), (-.0400, .6350), (-.0720, .6350), (-.0900, .5600)], .012, 6)
    c = np.mean(tray, 0)
    loft("handbrake_tray", [[C(*(c + (np.array(p) - c) * k), h) for p in tray] for k, h in ((1.03, .0008), (1.0, .0010), (.97, -.003), (.86, -.022), (.60, -.034), (.05, -.036))], "console", COL, True, angle=70)
    path = curve([Vector(p) for p in ((2.205, -.0600, .4400), (2.150, -.0590, .4620), (2.080, -.0580, .4800), (2.000, -.0580, .4960), (1.940, -.0580, .5060), (1.925, -.0580, .5075))], 9)
    n, rows = len(path), []
    for i, p in enumerate(path):
        q = i / (n - 1)
        a = Vector((path[min(i + 1, n - 1)] - path[max(i - 1, 0)])).normalized()
        up = Vector((-a.z, 0, a.x)) * (-1 if a.x < 0 else 1)
        up = up if up.z > 0 else -up
        e = max(.04, 1 - max(0, (q - .955) / .045) ** 2) ** .5
        w, h = (.0125 + .0035 * ease(q / .5)) * e, (.0130 + .0050 * ease(q / .4)) * e
        rows.append([p + Vector((0, 1, 0)) * w * x + up * h * y for x, y in ring(32, 1)])
    loft("handbrake_grip", rows, "leather_punched", COL, True, True, 70)
    stitch("handbrake_stitch", [r[8] + Vector((0, 0, .0006)) for r in rows[4:-3]])
    d = (path[-1] - path[-6]).normalized()
    revolve("handbrake_button", path[-1] - d * .002, d, [(.0062, 0), (.0062, .0085), (.0048, .0105), (.0001, .0108)], "black_satin", COL, 28)


# ---------------------------------------------------------------- wheel, column and pedals
W0, WN = Vector((1.888, DRIVER, .7060)), Vector((.93, 0, .37))
W = frame(W0, WN)


def steering_wheel():
    """MOMO, 360 mm: leather rim with thumb rests, three flat black spokes, red H on the horn button."""
    R, rows, n = .1645, [], 160
    for i in range(n):
        a = 2 * math.pi * i / n
        g = sum(math.exp(-((math.degrees(a) - q + 180) % 360 - 180) ** 2 / 160) for q in (24, 156))
        r1, r2 = .0162 + .0022 * g, .0148 + .0016 * g
        rows.append([W((R - .0012 * g + r1 * math.cos(b)) * math.cos(a), (R - .0012 * g + r1 * math.cos(b)) * math.sin(a), r2 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
    loft("steering_wheel_rim", rows + rows[:1], "wheel_leather", COL, True, angle=80)
    stitch("steering_wheel_stitch", [W((R - .0158) * math.cos(a), (R - .0158) * math.sin(a), -.0040) for a in np.linspace(0, 2 * math.pi, 240)], .0040, .0022)
    for nm, a in (("R", 0.), ("L", math.pi), ("lower", -math.pi / 2)):
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        at = lambda r, k, h: W(d[0] * r + e[0] * k, d[1] * r + e[1] * k, h)
        rows = []
        for r in np.linspace(.040, R - .006, 24):
            q = (r - .040) / (R - .046)
            w = .0245 - .0060 * math.sin(math.pi * min(1, q * 1.15)) + .0070 * ease((q - .72) / .28)
            up = .0125 if nm != "lower" else 0
            h = -.040 + .040 * ease(q / .92)
            rows.append([at(r, k * w + (up if a == 0 else -up) * q * .5, h + z) for k, z in ((-1, -.0022), (-1, .0012), (-.92, .0022), (.92, .0022), (1, .0012), (1, -.0022))])
        loft(f"steering_wheel_spoke_{nm}", rows, "spoke", COL, True, True, 40)
        rows = []
        for r in np.linspace(R - .046, R - .006, 10):  # leather that runs from the rim onto the spoke
            q = (r - R + .046) / .040
            hh = -.040 + .040 * ease(((r - .040) / (R - .046)) / .92)
            w = .0205 + .0110 * q ** 2
            up = (.0125 if a == 0 else -.0125) * (r - .040) / (R - .046) * .5 if nm != "lower" else 0
            rows.append([at(r, w * x + up, hh + (.0050 + .0075 * q ** 1.5) * y) for x, y in ring(28, 1)])
        loft(f"steering_wheel_thumb_{nm}", rows, "wheel_leather", COL, True, True, 70)
    at = lambda u, v, h=0.: W(u, v, h - .040)
    loft("steering_wheel_centre", [[at(x * r, y * r, h) for x, y in ring(72, 1)] for r, h in ((.0520, -.004), (.0520, .0050), (.0505, .0070), (.0290, .0074), (.0270, .0100), (.0262, .0060))], "spoke", COL, True, angle=40)
    for i in range(6):
        a = math.radians(90 + 60 * i)
        o = at(.0405 * math.cos(a), .0405 * math.sin(a), .0068)
        revolve(f"steering_wheel_screw{i + 1}", o, WN, [(.0050, 0), (.0050, .0016), (.0038, .0026), (.0022, .0026), (.0020, .0010), (.0001, .0010)], "chrome_satin", COL, 24)
    loft("horn_button", [[at(x * r, y * r, h) for x, y in ring(64, 1)] for r, h in ((.0262, .0060), (.0255, .0110), (.0235, .0130), (.0150, .0142), (.0001, .0146))], "chrome_satin", COL, True, angle=70)
    dome = lambda u, v: at(u, v, .0149 - 3.0 * (u * u + v * v))
    sheet("horn_badge", HONDA_H(.0330, .0290), [], dome, "wheel_red", COL, .003)
    spoke_at = lambda v0: (lambda u, v: W(u, v0 + v, -.040 + .040 * ease((((-v0 - v) - .040) / (R - .046)) / .92) + .0025))
    lettering("momo_name", "MOMO", spoke_at(-.0755), .0052, .0064, .0017, "momo", COL, .38, corner=.35)
    text("momo_type", "ITALY", spoke_at(-.0900), .0026, "mark_dim", COL)


def column():
    axis = WN.normalized()
    o = W(0, 0, -.044)
    rib = [(.0480, 0)]
    for i in range(6):
        rib += [(.0470, -.004 - .0085 * i), (.0500, -.0078 - .0085 * i), (.0470, -.0116 - .0085 * i)]
    revolve("column_boss", o, axis, [(.030, .001)] + rib + [(.0480, -.056)], "soft_plastic", COL, 56)
    rows = []
    for h, w, t, d in ((-.056, .052, .052, 0), (-.060, .062, .058, 0), (-.090, .066, .060, -.002), (-.150, .064, .058, -.006), (-.230, .060, .050, -.010)):
        rows.append([W(w * math.copysign(abs(x) ** .7, x), d + t * math.copysign(abs(y) ** .7, y), h) for x, y in ring(48, 1)])
    loft("column_shroud", rows, "plastic", COL, True, True, 50)
    revolve("column_lever", W(-.030, -.060, -.120), WN * -1 + Vector((1.6, 0, -.2)), [(.0060, 0), (.0060, .035), (.0090, .037), (.0090, .062), (.0070, .066), (.0001, .066)], "black_satin", COL, 24)
    # Stalks: lights on the right, wipers on the left, as on Japanese cars, each with its own round pod
    for s, nm in SIDES:
        base = W(s * .058, .012, -.082)
        pod = [Vector((base.x, base.y, base.z)) + Vector((0, s * q, 0)) for q in (0, .030, .054)]
        loft(f"stalk_pod_{nm}", [[p + Vector((x * a * .030, 0, y * a * .036)) for x, y in ring(36, 1)] for p, a in zip(pod, (1, 1, .82))], "plastic", COL, True, True, 40)
        lay = frame(pod[1] + Vector((.029, 0, .004)), (1, 0, .12))
        raised(f"column_push_{nm}", [(x * .0110, y * .0210) for x, y in ring(36, 1)], -.004, .0040, "button", .0025, lay)
        d = Vector((.30, s * .95, .04)).normalized()
        b0 = pod[2] + Vector((.004, -s * .006, -.012))
        revolve(f"stalk_{nm}", b0, d, [(.0080, -.02), (.0085, .010), (.0115, .018), (.0125, .046), (.0110, .056), (.0060, .058)], "black_satin", COL, 28)
        revolve(f"stalk_knob_{nm}", b0 + d * .0585, d, [(.0125, 0), (.0142, .0015), (.0142, .0165), (.0122, .0190), (.0001, .0192)], "button", COL, 32)
        side = Vector((1, 0, .12)).normalized()
        e = d.cross(side).normalized()
        e = e if e.z > 0 else -e
        dirn = d * s
        text(f"stalk_text_{nm}", "OFF" if s > 0 else "INT", lambda u, v: b0 + d * .032 + dirn * u + e * v + side * .0128, .0040, "mark", COL)
    lay = frame(W(-.092, .030, -.080) + Vector((.032, 0, 0)), (1, 0, .12))
    knob("hazard_switch", lay, -.026, .008, .0105, .012, "red", False)
    loft("hazard_ring", [[lay(-.026 + x * r, .008 + y * r, h) for x, y in ring(36, 1)] for r, h in ((.0150, -.006), (.0148, .0040), (.0125, .0052), (.0112, .0030))], "black_satin", COL, True)


def pedals():
    def pad(name, x, y, z, w, h, tilt, mat, ribs):
        u, n = Vector((-math.sin(tilt), 0, math.cos(tilt))), Vector((math.cos(tilt), 0, math.sin(tilt)))
        P = lambda a, b, d=0.: Vector((x, y, z)) + Vector((0, a, 0)) + u * b + n * d
        raised(name, box(-w, -h, w, h, .007), -.008, 0, mat, .002, P)
        for i in range(ribs):
            b = -h + 2 * h * (i + .5) / ribs
            raised(f"{name}_rib{i + 1}", box(-w * .82, b - h / ribs * .42, w * .82, b + h / ribs * .42, .002, 3), -.001, .0022, "rubber", .001, P)
        return P
    P = pad("pedal_clutch", 1.420, DRIVER - .105, .345, .030, .026, .62, "black_satin", 4)
    tube("pedal_clutch_arm", curve([P(0, 0, -.008), Vector((1.365, DRIVER - .100, .430)), Vector((1.330, DRIVER - .095, .560))], 8), .008, "black_satin", COL, 12)
    P = pad("pedal_brake", 1.420, DRIVER - .005, .350, .033, .026, .62, "black_satin", 4)
    tube("pedal_brake_arm", curve([P(0, 0, -.008), Vector((1.365, DRIVER - .005, .430)), Vector((1.330, DRIVER - .005, .560))], 8), .008, "black_satin", COL, 12)
    P = pad("pedal_accelerator", 1.420, DRIVER + .105, .300, .024, .070, .78, "chrome_satin", 7)
    tube("pedal_accelerator_arm", curve([P(0, .05, -.010), Vector((1.345, DRIVER + .100, .440)), Vector((1.320, DRIVER + .095, .560))], 8), .006, "black_satin", COL, 12)
    pad("foot_rest", 1.395, DRIVER - .195, .300, .032, .085, .85, "black_satin", 7)


def interior():
    dashboard()
    binnacle()
    console()
    steering_wheel()
    column()
    pedals()
    from seats import seats
    seats()
    from lining import lining
    lining()
