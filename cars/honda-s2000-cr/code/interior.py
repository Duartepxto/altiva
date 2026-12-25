"""Cabin of the S2000 CR, left-hand drive: one curved dash with the instrument pod in front of the driver, high console, three-spoke wheel."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403

COL = "Interior"
DRIVER = -.365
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
TOP = .846  # flat upper face of the dash
base_x = lambda y: 1.590 + .158 * (abs(y) / .66) ** 2.2
half_w = lambda x: min(.700, side_y(x, .80) - .045)
PF = frame((1.900, DRIVER, .745), (.95, 0, .31))
wrap = lambda u: .060 * (abs(u) / .33) ** 2.2  # both ends of the pod turn towards the driver


def P(u, v, h=0.):
    """Face of the instrument pod: u to the right of the driver, v up, h towards the eye."""
    return PF(u, v, h + wrap(u))


def even(poly, step):
    """Closed line through the same shape with points at equal distances."""
    q = np.array([*poly, poly[0]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    at = np.linspace(0, s[-1], round(s[-1] / step), endpoint=False)
    return [(float(np.interp(k, s, q[:, 0])), float(np.interp(k, s, q[:, 1]))) for k in at]


ARCH = [(-.318, .060), (-.304, .098), (-.262, .124), (-.205, .142), (-.110, .163), (0, .170), (.110, .163), (.205, .142), (.262, .124), (.304, .098), (.318, .060)]
arch_v = lambda u: float(np.interp(u, [a[0] for a in ARCH], [a[1] for a in ARCH]))
FLANK = [(.322, .010), (.316, -.060), (.300, -.120), (.262, -.150), (.180, -.153), (.160, -.100)]


def pod_line():
    pts = ARCH + FLANK + [(-u, v) for u, v in FLANK[::-1]]
    r = [.05] * 11 + [.1, .1, .05, .022, .012, .020] + [.020, .012, .022, .05, .1, .1]
    return even([tuple(p)[:2] for p in loop([(*p, 0) for p in even(rounded(pts, r, 6), .035)], 6)], .006)


def pad_section(y):
    """One slice of the dash skin from the windscreen to its lower edge."""
    b = base_x(y)
    zb = min(TOP - .004, top_z(b, y) - .018)
    u = y - DRIVER
    if abs(u) < .305:  # rises into the arch over the instruments
        e = P(u, arch_v(u) + .0165, -.012)
        pts = [Vector((b + (e.x - b) * t, y, 0)) for t in np.linspace(0, 1, 26)]
        for p in pts:
            t = (p.x - b) / (e.x - b)
            k = ease((t - .30) / .70)
            p.z = min(zb + (TOP - zb) * ease(t / .25) + (e.z - TOP) * k * (1.12 - .12 * k), top_z(p.x, y) - .018)
        return pts + [e - Vector((.004, 0, .010 + .012 * i)) for i in range(2)]
    x0 = 1.812 - .035 * ease((abs(y) - .50) / .20)
    pts = [Vector((b + (x0 - b) * t, y, zb + (TOP - zb) * ease(t / .25))) for t in np.linspace(0, 1, 18)]
    bow = .016 * math.sin(math.pi * min(1, max(0, (y + .05) / .74)))
    roll = [(1.812, .8460), (1.846, .8410), (1.876, .8280), (1.900, .8060), (1.917, .7760), (1.927, .7400), (1.931, .7000), (1.927, .6620), (1.915, .6330), (1.900, .6180), (1.880, .6120), (1.840, .6120)]
    c = curve([Vector((a + x0 - 1.812 + bow * ease((.846 - z) / .10), y, z)) for a, z in roll], 3)
    idx = np.linspace(0, len(c) - 1, 26)[1:]
    return pts + [c[int(round(i))] for i in idx]


def dashboard():
    a, b = DRIVER - .304, DRIVER + .304
    for name, ys in (("dash_pad_driver", np.linspace(a, b, 77)), ("dash_pad", np.linspace(b - .004, .700, 90)), ("dash_pad_end", np.linspace(-.700, a + .004, 6))):
        rows = [pad_section(y if abs(y - DRIVER) < .3045 and name == "dash_pad_driver" else (max(y, b + .0015) if name == "dash_pad" else (min(y, a - .0015) if name == "dash_pad_end" else y))) for y in ys]
        rows = [[Vector((p.x, math.copysign(min(abs(p.y), half_w(p.x)), p.y), p.z)) for p in r] for r in rows]
        loft(name, rows, "dash_skin", COL, angle=70)
    for i, y in enumerate((a - .0015, b + .0015)):  # step between the arch and the flat part
        loft(f"dash_pad_step{i + 1}", [[p, p - Vector((0, 0, .12))] for p in pad_section(a + .0005 if i == 0 else b - .0005)], "dash_skin", COL)
    on = lambda x, y: Vector((x, y, TOP + .0006))
    lid = resample(rounded([(1.665, .125), (1.800, .100), (1.806, .560), (1.722, .530)], [.02, .03, .03, .03], 7), .01)
    tube("airbag_lid_joint", [on(x, y) for x, y in lid], .0009, "black", COL, 6, True)
    at = lambda u, v, h=0.: Vector((1.7900 - v, .515 + u, TOP + .0004 + h))
    text("airbag_text", "SRS AIRBAG", lambda u, v: at(u, v), .0060, "mark_dim", COL)
    # Demister slots at the foot of the windscreen
    for i, (a, b) in enumerate(((-.52, -.09), (.09, .52))):
        z = lambda x, y: min(TOP - .004 + .004 * ease((x - base_x(y)) / .05), top_z(x, y) - .018)
        u = lambda y: abs(y - DRIVER) < .305
        rows = [[Vector((base_x(y) + dx, y, z(base_x(y) + dx, y) + h)) for dx, h in ((.036, .0010), (.038, .0032), (.054, .0036), (.056, .0010))] for y in np.linspace(a, b, 40)]
        loft(f"demister_frame{i + 1}", rows, "black_satin", COL)
        for k in range(34):
            y = a + (b - a) * (k + .5) / 34
            x = base_x(y)
            slab(f"demister_slot{i + 1}_{k + 1}", [(x + .040, y - .0040), (x + .052, y - .0040), (x + .052, y + .0040), (x + .040, y + .0040)], "z", z(x + .046, y) + .0026, z(x + .046, y) + .0044, "black", COL, 0)
    for s, nm in SIDES:  # triangular demisters for the side windows, at both ends of the dash
        lay = frame((1.800, s * .655, TOP + .002), (.25, -s * .10, 1))
        q = rounded([(s * a, b) for a, b in ((-.020, -.028), (.016, -.018), (.012, .030))], .005, 4)
        raised(f"side_demister_{nm}", q, -.006, .0020, "black_satin", .001, lay)
        for k in range(4):
            raised(f"side_demister_slot_{nm}{k}", [(s * a, b - .016 + .010 * k) for a, b in box(-.012 + .002 * k, -.0018, .010, .0018, .0008, 3)], .001, .0024, "black", .0001, lay)
    pod()
    passenger_side()


def grille(name, lay, poly, slats=6, depth=.030, tab=True, lean=0.):
    """Air outlet: dark pocket, curved slats, an upright set behind them and a small tab in the middle."""
    well(f"{name}_pocket", poly, lay, depth, "black_satin", "black", .96)
    loft(f"{name}_rim", [[lay(*p, h) for p in outset(poly, g)] for g, h in ((.0030, .0002), (.0022, .0018), (.0006, .0020), (0, .0004), (0, -.004))], "black_satin", COL, True, angle=60)
    vs = [p[1] for p in poly]
    span = lambda v: (lambda xs: (min(xs) + .0008, max(xs) - .0008) if len(xs) > 1 else None)([a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[1] > v) != (b[1] > v)])
    for i, v in enumerate(np.linspace(min(vs), max(vs), slats + 2)[1:-1]):
        q = span(v)
        if q:
            loft(f"{name}_slat{i + 1}", [[lay(u, v + dv, h) for dv, h in ((-.0034, -.0020), (-.0022, -.0002), (.0030, -.0060), (.0024, -.0085))] for u in np.linspace(*q, 5)], "black_satin", COL, True, True, 50)
    c = np.mean(poly, 0)
    for k in range(-3, 4):
        u = c[0] + k * (max(p[0] for p in poly) - min(p[0] for p in poly)) / 8
        loft(f"{name}_upright{k + 4}", [[lay(u + d, v, -.012) for d in (-.0008, .0008)] for v in (min(vs) + .004, max(vs) - .004)], "black_satin", COL)
    if tab:
        raised(f"{name}_tab", box(c[0] - .011, c[1] - .0034, c[0] + .011, c[1] + .0034, .0015, 4), -.004, .0028, "button", .001, lay)


def thumbwheel(name, lay, c, w=.040):
    """Ribbed wheel that shuts an outlet, lying in a slot between two small marks."""
    raised(f"{name}_slot", box(c[0] - w / 2 - .002, c[1] - .0052, c[0] + w / 2 + .002, c[1] + .0052, .003, 5), -.004, .0004, "black", .0002, lay)
    rows = []
    for i, u in enumerate(np.linspace(-w / 2, w / 2, 45)):
        r = .0040 * (1 - .22 * (i % 4 == 0)) * (1 - (2 * u / w) ** 4 * .35)
        rows.append([lay(c[0] + u, c[1] + r * math.cos(t), .0012 + r * .55 * math.sin(t)) for t in np.linspace(0, math.pi, 9)])
    loft(f"{name}_wheel", rows, "button", COL, angle=35)
    for sd in (-1, 1):
        q = [(c[0] + sd * (w / 2 + .0070 + a), c[1] + b) for a, b in ((0, -.0018), (.0034, 0), (0, .0018))]
        sheet(f"{name}_mark{(sd + 1) // 2}", q, [], lambda a, b: lay(a, b, .0006), "mark_dim", COL, .002)


HOOD = [(-.166, .004), (-.161, .052), (-.128, .104), (-.070, .138), (0, .149), (.070, .138), (.128, .104), (.161, .052), (.166, .004)]
VENT = [(.186, .052), (.292, .046), (.296, .072), (.284, .096), (.240, .113), (.198, .122), (.187, .100)]
PANEL = [(.182, .022), (.302, .022), (.302, -.050), (.290, -.110), (.258, -.134), (.196, -.134), (.184, -.110)]


def pod():
    """Instrument pod: one arch over dials and outlets, a control panel on each side of the column."""
    line = pod_line()
    hood = resample(rounded([(p.x, p.y) for p in curve([(*q, 0) for q in HOOD], 6)] + [(.150, -.003), (-.150, -.003)], 0, 2), .006)
    vent = rounded(VENT, [.007, .010, .02, .02, .05, .010, .02], 6)
    panel = rounded(PANEL, [.010, .010, .05, .03, .022, .010, .02], 6)
    left = lambda q: [(-u, v) for u, v in q][::-1]
    sheet("pod_face", line, [hood, vent, left(vent), panel, left(panel)], lambda u, v: P(u, v, .002), "soft_plastic", COL, .010)
    loft("pod_edge", [[P(*p, h) for p in outset(line, g)] for g, h in ((0, .0020), (.0015, .0075), (.0050, .0115), (.0100, .0120), (.0145, .0080), (.0165, .0005), (.0170, -.030), (.0170, -.120))], "soft_plastic", COL, True, angle=60)
    # Hood: runs forward from the face to the instruments
    c = (0, .045)
    k = lambda q, h: [P(c[0] + (a - c[0]) * q, c[1] + (b - c[1]) * q, 0) + (PF(0, 0, h) - PF(0, 0, 0)) - (P(a, b) - PF(a, b)) * min(1, max(0, -h / .03)) for a, b in hood]
    loft("binnacle_edge", [k(1.0, .002), k(.990, .0062), k(.975, .0070), k(.964, .0040), k(.958, -.006)], "soft_plastic", COL, True, angle=60)
    loft("binnacle_inside", [k(.958, -.006), k(.930, -.035), k(.880, -.066), k(.80, -.078)], "plastic", COL, True, angle=70)
    for sd in (-1, 1):  # round blanks in the roof of the hood
        o = P(sd * .102, .104, -.020)
        lay = frame(o, (.35, -sd * .5, -.8))
        raised(f"binnacle_blank{(sd + 1) // 2}", [(x * .010, y * .010) for x, y in ring(28, 1)], -.002, .0010, "plastic", .0004, lay)
    cluster()
    for s, nm in SIDES:
        v = vent if s > 0 else left(vent)
        q = panel if s > 0 else left(panel)
        grille(f"pod_vent_{nm}", lambda a, b, h=0.: P(a, b, h + .002), v, 5)
        thumbwheel(f"pod_vent_shutter_{nm}", lambda a, b, h=0.: P(a, b, h + .002), (s * .241, .0345))
        well(f"pod_panel_{nm}", q, lambda a, b, h=0.: P(a, b, h + .002), .0022, "black", "panel", .992)
    audio_pod()
    climate_pod()
    # Two keys below the instruments, left and right of the column
    for u, t in ((-.1420, "VSA"), (.1420, "")):
        lay = lambda a, b, h=0.: P(a, b, h + .002)
        raised(f"pod_key_frame{u:.2f}", box(u - .0150, -.052, u + .0150, -.024, .003, 5), -.002, .0016, "black_satin", .0006, lay)
        raised(f"pod_key{u:.2f}", box(u - .0130, -.050, u + .0130, -.026, .002, 5), .001, .0038, "button", .0012, lay)
        if t:
            text("pod_key_vsa", t, lambda a, b, u=u: lay(u + a, -.0335 + b, .0040), .0044, "mark", COL)
            text("pod_key_vsa_off", "OFF", lambda a, b, u=u: lay(u + a, -.0405 + b, .0040), .0044, "mark", COL)
        else:
            text("pod_key_cruise", "CRUISE", lambda a, b, u=u: lay(u + a, -.0335 + b, .0040), .0036, "mark", COL)
            text("pod_key_cruise_main", "MAIN", lambda a, b, u=u: lay(u + a, -.0405 + b, .0040), .0036, "mark", COL)


def audio_pod():
    """Left of the column: audio remote and the red start button."""
    b = lambda u, v, h=0.: P(u, v, h)
    c = (-.262, -.0170)
    loft("audio_ring", [[b(c[0] + x * r, c[1] + y * r, h) for x, y in ring(72, 1)] for r, h in ((.0300, 0), (.0297, .0005), (.0293, 0))], "mark_dim", COL, True)
    lay = lambda u, v, h=0.: b(c[0] + u, c[1] + v, h)
    loft("audio_knob_base", [[lay(x * r, y * r, h) for x, y in ring(56, 1)] for r, h in ((.0175, 0), (.0172, .0050), (.0160, .0062), (.0140, .0040))], "trim", COL, True, angle=50)
    loft("audio_knob", [[lay(x * r, y * r, h) for x, y in ring(56, 1)] for r, h in ((.0140, .0010), (.0138, .0150), (.0132, .0172), (.0118, .0182), (.0001, .0178))], "button", COL, True, angle=50)
    for i, (t, v, z) in enumerate((("AUDIO", .0236, .0038), ("CONTROL", .0194, .0036), ("MODE", -.0205, .0040), ("PUSH", -.0245, .0032))):
        text(f"audio_knob_text{i + 1}", t, lambda p, q, v=v: lay(p, v + q, .0006), z, "mark", COL)
    for i, (t, u, v, w) in enumerate((("CH", -.2110, .0050, .0145), ("MUTE", -.2080, -.0190, .0150))):
        raised(f"audio_key{i + 1}", box(u - w, v - .0062, u + w, v + .0062, .0060, 7), -.001, .0042, "button", .0016, b)
        text(f"audio_key_text{i + 1}", t, lambda p, q, u=u, v=v, i=i: b(u + p + .0022 * i, v + q, .0044), .0048, "mark", COL)
    raised("audio_volume_frame", box(-.2190, -.0850, -.1970, -.0340, .0100, 8), -.001, .0012, "black_satin", .0005, b)
    for i, (t, v0, v1) in enumerate((("+", -.0580, -.0360), ("-", -.0830, -.0610))):
        raised(f"audio_volume{i + 1}", box(-.2172, v0, -.1988, v1, .0088, 8), 0, .0052, "button", .0022, b)
        text(f"audio_volume_text{i + 1}", t, lambda p, q, m=(v0 + v1) / 2: b(-.2080 + p, m + q, .0054), .0080, "mark", COL)
    text("audio_volume_text3", "VOL", lambda p, q: b(-.2080 + p, -.0595 + q, .0046), .0044, "mark", COL)
    # Engine start
    s = lambda u, v, h=0.: b(-.2620 + u, -.0820 + v, h)
    loft("start_ring", [[s(x * r, y * r, h) for x, y in ring(72, 1)] for r, h in ((.0200, 0), (.0199, .0040), (.0190, .0056), (.0172, .0050), (.0156, .0008))], "chrome", COL, True, angle=60)
    loft("start_button", [[s(x * r, y * r, h) for x, y in ring(64, 1)] for r, h in ((.0156, 0), (.0154, .0040), (.0144, .0052), (.0142, .0090), (.0134, .0102), (.0001, .0100))], "red_plastic", COL, True, angle=50)
    for t, v in (("ENGINE", .0032), ("START", -.0032)):
        text(f"start_text_{t}", t, lambda p, q, v=v: s(p, v + q, .0104), .0046, "mark", COL)


def climate_pod():
    """Right of the column: air distribution, fan and temperature."""
    b = lambda u, v, h=0.: P(u, v, h)
    for nm, u, v in (("mode", .2580, -.0080), ("temperature", .2600, -.0850)):
        loft(f"climate_{nm}_collar", [[b(u + x * r, v + y * r, h) for x, y in ring(56, 1)] for r, h in ((.0205, 0), (.0203, .0018), (.0190, .0026), (.0168, .0020))], "black_satin", COL, True, angle=60)
        lay = lambda p, q, h=0., u=u, v=v: b(u + p, v + q, h)
        knob(f"climate_{nm}", lay, 0, 0, .0165, .0165, "button", False)
        raised(f"climate_{nm}_mark", [(-p * .8 - q * .6, p * -.6 + q * .8) for p, q in box(-.0007, .0070, .0007, .0150, .0004, 3)], .0162, .0172, "mark", .0001, lay)
    for i, a in enumerate(np.linspace(150, 30, 5)):
        q = math.radians(a)
        raised(f"climate_mode_mark{i + 1}", [(.2580 + .0252 * math.cos(q) + x * .0020, -.0080 + .0252 * math.sin(q) + y * .0020) for x, y in ring(12, 1)], 0, .0004, "mark", .0001, b)
    for nm, a0, a1, m in (("cold", 205, 95, "mark_blue"), ("warm", 85, -25, "mark_red")):
        loft(f"climate_arc_{nm}", [[b(.2600 + r * math.cos(a), -.0850 + r * math.sin(a), .0005) for r in (.0222, .0240)] for a in np.radians(np.linspace(a0, a1, 24))], m, COL)
    raised("climate_fan_frame", box(.1950, -.0920, .2170, -.0410, .0100, 8), -.001, .0012, "black_satin", .0005, b)
    for i, (t, v0, v1) in enumerate((("+", -.0650, -.0430), ("-", -.0900, -.0680))):
        raised(f"climate_fan{i + 1}", box(.1968, v0, .2152, v1, .0088, 8), 0, .0052, "button", .0022, b)
        text(f"climate_fan_text{i + 1}", t, lambda p, q, m=(v0 + v1) / 2: b(.2060 + p, m + q, .0054), .0080, "mark", COL)
    for i in range(7):
        raised(f"climate_fan_lamp{i + 1}", [(.2245 + x * .0016, -.0880 + .0075 * i + y * .0016) for x, y in ring(12, 1)], 0, .0005, "tell_green" if i < 4 else "mark_dim", .0001, b)
    for i, (t, v) in enumerate((("A/C", .0060), ("REC", -.0180))):
        raised(f"climate_key{i + 1}", box(.1920, v - .0062, .2210, v + .0062, .0060, 7), -.001, .0042, "button", .0016, b)
        text(f"climate_key_text{i + 1}", t, lambda p, q, v=v: b(.2065 + p, v + q, .0044), .0046, "mark", COL)


# ---------------------------------------------------------------- instruments
G0 = PF(0, .0275, -.070)
GF = frame(G0, (.95, 0, .31))
px = lambda x, y: ((x - 800) * .00019, (560 - y) * .00019)  # the layout was measured in pixels of a photograph
OUT = [(185, 492), (240, 425), (300, 368), (400, 300), (500, 252), (600, 220), (700, 202), (800, 194), (850, 196), (962, 213)]
INN = [(248, 495), (290, 448), (350, 393), (430, 340), (510, 305), (600, 277), (700, 258), (800, 248), (846, 246), (943, 262)]


def cluster():
    """Digital instruments: sweeping rev counter, speed in the middle, temperature and fuel on the right, keys below."""
    lens = [(95, 610), (100, 545), (150, 455), (250, 345), (400, 245), (560, 190), (720, 166), (800, 163), (880, 166), (1040, 190), (1200, 245), (1350, 345), (1450, 455), (1500, 545), (1505, 610), (1480, 625), (120, 625)]
    poly = [px(*p) for p in lens]
    sheet("gauge_plate", resample(rounded(poly, [.002, .02, .1, .1, .1, .1, .1, .1, .1, .1, .1, .1, .1, .02, .002, .002, .002], 4), .004), [], lambda a, b: GF(a, b, 0), "gauge", COL, .010)
    big = outset(resample(poly, .01), .040)
    sheet("gauge_surround", big, [], lambda a, b: GF(a, b, -.0015), "plastic", COL, .02)
    loft("gauge_rim", [[GF(*p, h) for p in outset(resample(poly, .004), g)] for g, h in ((.0030, -.0010), (.0026, .0020), (.0006, .0026), (-.0004, .0002))], "black_satin", COL, True, angle=50)
    at = lambda x, y, h=.0008: GF(*px(x, y), h)
    oc, ic = ([tuple(p)[:2] for p in curve([(*q, 0) for q in o], 12)] for o in (OUT, INN))
    n = len(oc)
    band = lambda name, i0, i1, mat, h=.0008: loft(name, [[at(*oc[i], h), at(*ic[i], h)] for i in range(i0, i1 + 1)], mat, COL)
    a, r = int(n * .245), int(n * .885)
    band("tacho_orange", a, r, "gauge_orange")
    band("tacho_ground_low", 0, a, "gauge_off", .0006)
    band("tacho_ground_red", r, n - 1, "gauge_off", .0006)
    lerp = lambda q, i: tuple(q[int(i)][k] + (q[min(int(i) + 1, n - 1)][k] - q[int(i)][k]) * (i - int(i)) for k in (0, 1))
    for name, i0, i1, m, mat in (("white", 0, a, 22, "gauge_white"), ("red", r, n - 1, 10, "gauge_red")):
        for j in range(m):
            q0, q1 = i0 + (i1 - i0) * j / m, i0 + (i1 - i0) * (j + .74) / m
            add(f"tacho_{name}{j + 1}", [at(*lerp(oc, q0)), at(*lerp(oc, q1)), at(*lerp(ic, q1)), at(*lerp(ic, q0))], [(0, 1, 2, 3)], mat, COL)
    marks = [(270, 494), (296, 462), (354, 402), (414, 353), (490, 314), (570, 286), (658, 264), (750, 252), (842, 250), (943, 270)]
    cen = (800, 900)
    for i, (x, y) in enumerate(marks):
        d = Vector((cen[0] - x, cen[1] - y)).normalized()
        e = Vector((-d.y, d.x))
        for j, (dl, w) in enumerate(((13, 4),) + (((9, 2.5),) if i < 9 else ())):
            m = Vector((x, y)) if not j else (Vector((x, y)) + Vector(marks[i + 1])) / 2 - d * 3
            add(f"tacho_tick{i}{j}", [at(*(m + d * q + e * k)) for q, k in ((0, -w), (0, w), (dl, w), (dl, -w))], [(0, 1, 2, 3)], "gauge_white", COL)
    rows = [[at(x + d[0] * .5, y + d[1] * .5) for d in ((0, -2.5), (0, 2.5))] for x, y in [tuple(p)[:2] for p in curve([(*m, 0) for m in marks], 8)]]
    loft("tacho_line", rows, "gauge_orange", COL)
    write = lambda name, t, x, y, size, mat, k=1.: lettering(name, t, lambda u, v: GF(px(x, y)[0] + u, px(x, y)[1] + v - size * .00019 / 2, .0009), size * .00019, size * .00019 * .80 * k, size * .00019 * .17, mat, COL, .36, corner=.36)
    for i, (x, y) in enumerate(((298, 488), (322, 455), (380, 413), (442, 371), (508, 331), (581, 306), (667, 287), (754, 277), (841, 277), (934, 291))):
        d = Vector((cen[0] - x, cen[1] - y)).normalized() * 5
        write(f"tacho_number{i}", str(i), x + d.x, y + d.y, 23, "gauge_white")
    T = lambda name, t, x, y, size, mat: text(name, t, lambda u, v: GF(px(x, y)[0] + u, px(x, y)[1] + v, .0009), size * .00019, mat, COL)
    T("tacho_unit", "x1000r/min", 376, 490, 17, "gauge_white")
    q = lambda pts, r=.0006: rounded([px(*p) for p in pts], r, 4)
    raised("speed_window", q([(648, 413), (915, 413), (922, 303), (646, 306)]), 0, .0006, "gauge_red_dim", .0001, GF)
    raised("trip_window", q([(620, 490), (962, 490), (957, 420), (620, 420)]), 0, .0006, "gauge_red_dim", .0001, GF)
    write("speed_digit", "0", 863, 358, 98, "gauge_white", .76)
    T("speed_unit", "mph", 968, 377, 25, "gauge_white")
    T("speed_unit_km", "km/h", 974, 401, 25, "gauge_red")
    loft("trip_line", [[at(x, y, .0009) for y in (453.5, 456)] for x in (626, 956)], "gauge_white", COL)
    for nm, t, x, y in (("temperature", "72F", 678, 436), ("clock", "10:24", 800, 436), ("odometer", "002000", 706, 472), ("trip", "120.5", 906, 472)):
        write(f"trip_{nm}", t, x, y, 25, "gauge_white", .74)
    T("trip_text", "TRIP", 820, 463, 14, "gauge_white")
    T("trip_letter", "A", 812, 480, 14, "gauge_white")
    small = (("temperature", "HC", ((1080, 262), (1140, 292), (1197, 330)), ((1060, 297), (1118, 320), (1172, 350)), ((1043, 314), (1158, 373))),
             ("fuel", "FE", ((1262, 372), (1318, 416), (1366, 470)), ((1238, 402), (1290, 442), (1332, 488)), ((1217, 408), (1312, 500))))
    for nm, tt, o, i, pos in small:
        oo, ii = ([tuple(p)[:2] for p in curve([(*c, 0) for c in k], 9)] for k in (o, i))
        loft(f"{nm}_arc", [[at(*a_), at(*b_)] for a_, b_ in zip(oo[2:], ii[2:])], "gauge_orange", COL)
        loft(f"{nm}_arc_end", [[at(*a_), at(*b_)] for a_, b_ in zip(oo[:2], ii[:2])], "gauge_red" if nm == "temperature" else "gauge_white", COL)
        for t, p in zip(tt, pos):
            write(f"{nm}_letter{t}", t, *p, 21, "gauge_white")
    T("temperature_icon", "TEMP", 1096, 345, 14, "gauge_white")
    T("fuel_icon", "FUEL", 1262, 456, 14, "gauge_white")
    # Lower strip: keys on both sides, warning lamps between them
    strip = q([(97, 621), (112, 516), (1488, 516), (1503, 621)], .002)
    raised("gauge_strip", strip, 0, .0012, "panel", .0003, GF)
    raised("warning_window", q([(364, 603), (1240, 603), (1240, 545), (364, 545)], .005), .001, .0016, "window_black", .0002, GF)
    for i, (x, t, z) in enumerate(((148, "CLOCK", 13), (231, "-", 34), (314, "+", 34), (1330, "SEL", 17), (1418, "TRIP", 17))):
        u, v = px(x, 565)
        loft(f"gauge_key{i + 1}", [[GF(u + a_ * r_, v + b_ * r_, h) for a_, b_ in ring(36, 1)] for r_, h in ((.0066, .001), (.0066, .0044), (.0060, .0054), (.0001, .0050))], "button", COL, True, angle=50)
        text(f"gauge_key_text{i + 1}", t, lambda a_, b_, u=u, v=v: GF(u + a_, v + b_, .0056), z * .00019, "mark_blue_light", COL)
    T2 = lambda name, t, x, y, size, mat: text(name, t, lambda u, v: GF(px(x, y)[0] + u, px(x, y)[1] + v, .0018), size * .00019, mat, COL)
    T2("gauge_cancel", "PUSH CANCEL", 442, 531, 16, "mark_blue_light")
    T2("gauge_units", "mph-km/h", 1374, 523, 11, "mark_blue_light")
    for t, x, m in (("BRAKE", 482, "gauge_red"), ("SRS", 590, "gauge_off"), ("ABS", 690, "gauge_off"), ("VSA", 790, "gauge_off"), ("EPS", 890, "gauge_off"), ("CHECK", 1000, "gauge_off"), ("OIL", 1100, "gauge_off"), ("CRUISE", 1184, "gauge_off")):
        T2(f"warning_{t}", t, x, 574, 21, m)
    o = px(405, 574)  # belt reminder: head, body and strap
    raised("warning_belt_head", [(o[0] + a_ * .0011, o[1] + .0036 + b_ * .0011) for a_, b_ in ring(16, 1)], .0014, .0018, "gauge_red", 0, GF)
    raised("warning_belt_body", [(o[0] + a_, o[1] + b_) for a_, b_ in ((-.0024, -.0034), (.0024, -.0034), (.0021, .0018), (-.0021, .0018))], .0014, .0018, "gauge_red", 0, GF)


# ---------------------------------------------------------------- passenger side and the middle
def passenger_side():
    lay = frame((1.9120, .600, .7940), (.86, -.16, .50))
    q = rounded([(-.066, -.026), (.050, -.030), (.066, -.002), (.056, .024), (-.054, .030), (-.068, .010)], [.012, .014, .02, .014, .014, .02], 6)
    loft("end_vent_frame", [[lay(*p, h) for p in outset(resample(q, .006), g)] for g, h in ((.0130, -.026), (.0118, -.002), (.0090, .0030), (.0055, .0040), (.0020, .0040), (0, .0010))], "soft_plastic", COL, True, angle=70)
    grille("end_vent", lambda a, b, h=0.: lay(a, b, h + .001), resample(q, .006), 5, .020)
    # Dark slot below the pad, with two outlets and the airbag lamp
    zf = .607
    rows = [[Vector((x, y, z)) for x, z in ((1.905, .6190), (1.898, .6060), (1.886, .6010), (1.830, .6000))] for y in np.linspace(-.060, .690, 40)]
    loft("dash_under_lip", rows, "soft_plastic", COL, angle=40)
    s = frame((1.9030, .012, .6040), (.93, 0, .36))
    raised("airbag_lamp_frame", box(-.0320, -.0095, .0320, .0095, .002, 4), -.012, .0050, "black_satin", .001, s)
    raised("airbag_lamp", box(-.0270, -.0068, .0270, .0068, .0012, 4), .004, .0056, "window_black", .0003, s)
    for t, v in (("PASSENGER", .0022), ("AIRBAG", -.0028)):
        text(f"airbag_lamp_{t}", t, lambda a, b, v=v: s(-.0080 + a, v + b, .0058), .0038, "mark", COL)
    for sd, nm in SIDES:
        raised(f"centre_slot_{nm}", box(*sorted((sd * .040, sd * .106))[:1], -.0070, sorted((sd * .040, sd * .106))[1], .0070, .003, 5), -.010, .0030, "black_satin", .001, s)
        raised(f"centre_slot_dark_{nm}", box(sorted((sd * .044, sd * .102))[0], -.0048, sorted((sd * .044, sd * .102))[1], -.0004, .0015, 4), .002, .0034, "black", .0001, s)
        raised(f"centre_slot_dark2_{nm}", box(sorted((sd * .044, sd * .102))[0], .0010, sorted((sd * .044, sd * .102))[1], .0050, .0015, 4), .002, .0034, "black", .0001, s)
    centre()
    shelf()
    knee_panel()


def centre():
    """Lid over the radio, in the metal-look weave, between two dark cheeks."""
    a, b = Vector((1.9080, 0, .5930)), Vector((1.9500, 0, .5060))
    t = (a - b).normalized()
    n = Vector((-t.z, 0, t.x))
    n = n if n.x > 0 else -n
    m = (a + b) / 2
    L = lambda u, v, h=0.: m + Vector((0, u, 0)) + t * v + n * (h + .0050 * (1 - (v / .048) ** 2))
    H = (a - b).length / 2
    poly = resample(rounded([(-.1035, -H), (.1035, -H), (.1090, H), (-.1090, H)], .005, 5), .006)
    loft("radio_lid_edge", [[L(*p, h) for p in outset(poly, g)] for g, h in ((-.0005, -.0070), (0, -.0010), (-.0004, .0004), (-.0018, .0010))], "black_satin", COL, True, angle=50)
    o = sheet("radio_lid", outset(poly, -.0018), [], lambda u, v: L(u, v, .0010), "weave", COL, .008)
    loft("radio_lid_foot", [[L(u, v, h) for v, h in ((-H + .0100, .0012), (-H + .0085, .0030), (-H + .0065, .0030), (-H + .0050, .0012))] for u in np.linspace(-.1015, .1015, 12)], "chrome_satin", COL)
    for i, (u, v) in enumerate([(sd * (.0310 + .0170 * k), .0310 - .0110 * j) for sd in (-1, 1) for k in range(3) for j in range(2) if not (k == 2 and j == 1)]):
        u += (.0085 if u > 0 else -.0085) * (round((.0310 - v) / .0110) % 2)
        c = L(u, v, .0010)
        loft(f"radio_lid_stud{i + 1}", [[L(u + x * r, v + y * r, h) for x, y in ring(24, 1)] for r, h in ((.0042, .0008), (.0038, .0022), (.0024, .0032), (.0001, .0035))], "weave", COL, True, angle=80)
    s2000_logo("radio_lid_logo", lambda u, v, h=0.: L(u, .0265 + v, .0011 + h), .0235, "wheel_black")
    for sd, nm in SIDES:  # cheeks that carry the dash on the tunnel
        rows = []
        for q in np.linspace(0, 1, 20):
            c = Vector((1.9060, 0, .6040)).lerp(Vector((1.9640, 0, .4700)), q)
            w0, w1 = .1095 - .0050 * q, .1400 - .0040 * q
            rows.append([Vector((c.x + dx, sd * y, c.z)) for y, dx in ((w0, -.030), (w0, .0040), (w0 + .003, .0085), (w1 - .010, .0090), (w1 - .002, .0040), (w1, -.012), (w1 + .004, -.110), (w1 + .004, -.300))])
        loft(f"centre_cheek_{nm}", rows, "soft_plastic", COL, angle=50)


def s2000_logo(name, lay, h, mat, col=None):
    """Emblem of the car: a big sloping S over the small figures."""
    col = col or COL
    pts = [(1.25, 1.0), (.40, 1.0), (.10, .86), (.20, .68), (.55, .60), (.95, .52), (1.10, .36), (.95, .14), (.60, .02), (-.35, .02)]
    k = h * .62
    path = rounded_path([Vector(((x - .45) * k * 1.25 + .20 * y * k, y * k + h * .02)) for x, y in pts], h * .10, h * .03)
    ribbons(f"{name}_s", [[tuple(p) for p in path]], lambda u, v: lay(u, v), h * .13, mat, col)
    lettering(f"{name}_2000", "2000", lambda u, v: lay(u + .18 * v, v - h * .36), h * .24, h * .33, h * .062, mat, col, .30, corner=.3)


def shelf():
    """Open tray in front of the passenger, closed towards the engine."""
    y0, y1 = .143, .692
    sec = [(1.838, .6005), (1.640, .6000), (1.620, .5850), (1.620, .5250), (1.640, .5120), (1.860, .5080), (1.884, .5120), (1.894, .5240), (1.902, .5280), (1.910, .5230), (1.912, .5050), (1.904, .4840), (1.880, .4720), (1.780, .4600), (1.560, .4700), (1.430, .5600), (1.425, .620)]
    ys = np.linspace(y0, y1, 14)
    loft("dash_shelf", [[Vector((p.x, y, p.y)) for p in curve([Vector((a, b, 0)) for a, b in sec], 3)] for y in ys], "plastic", COL, angle=60)
    for k, y in enumerate((y0, y1)):
        sheet(f"dash_shelf_end{k}", [(x, z) for x, z in ((1.62, .600), (1.62, .512), (1.880, .509), (1.904, .530), (1.904, .600))], [], lambda x, z, y=y: Vector((x, y, z)), "plastic", COL, .04)
    sheet("dash_shelf_mat", box(1.645, y0 + .012, 1.876, y1 - .012, .012, 5), [], lambda x, y: Vector((x, y, .5145 - (x - 1.64) * .016)), "rubber", COL, .04)


def knee_panel():
    """Lower dash in front of the driver's knees, with the ignition lock."""
    rows = []
    for y in np.linspace(-.692, -.138, 60):
        u = y - DRIVER
        q = ease((y + .692) / .05) * ease((-.138 - y) / .03)
        top = PF(0, -.150 if abs(u) > .172 else -.095, 0)
        w = wrap(u) * .8
        rows.append([Vector((x, y, z)) for x, z in ((top.x + w - .030, top.z + .020), (top.x + w - .016, top.z + .004), (top.x + w * .8 - .018 + .014 * q, top.z - .030), (1.872 + .022 * q, .565), (1.850 + .018 * q, .525), (1.815, .495), (1.740, .475), (1.560, .480), (1.430, .560))])
    loft("knee_panel", rows, "plastic", COL, angle=50)
    o = frame(P(.140, -.1080, .004), (.95, 0, .10))
    loft("ignition_ring", [[o(x * r, y * r, h) for x, y in ring(56, 1)] for r, h in ((.0290, -.030), (.0285, .0040), (.0260, .0075), (.0215, .0080), (.0195, .0040), (.0190, -.002))], "black_satin", COL, True, angle=50)
    loft("ignition_lock", [[o(x * r, y * r, h) for x, y in ring(48, 1)] for r, h in ((.0175, -.004), (.0170, .0050), (.0150, .0062), (.0100, .0050), (.0001, .0050))], "chrome_satin", COL, True, angle=50)
    raised("ignition_slot", box(-.0013, -.0065, .0013, .0065, .0005, 3), .0045, .0054, "black", .0001, o)


# ---------------------------------------------------------------- console
CX0, CX1 = 1.952, 2.425
cz = lambda x: .4990 - .0120 * ease((x - 1.95) / .47)
chalf = lambda x: float(np.interp(x, (1.95, 2.10, 2.25, 2.43, 2.70), (.1220, .1160, .1080, .1010, .0980)))


def C(x, y, h=0.):
    """Upper face of the console."""
    return Vector((x, y, cz(x) + h))


def console():
    line = [(x, chalf(x) - .014) for x in np.linspace(CX0, CX1, 40)]
    outline = line + [(x, -y) for x, y in line[::-1]]
    gate = rounded([(2.006, -.064), (2.006, .064), (2.146, .060), (2.146, -.060)], [.022] * 4, 9)
    strip = rounded([(2.152, -.0470), (2.152, .0470), (2.418, .0400), (2.418, -.0400)], .003, 4)
    dip = lambda x, y: -.0065 * ease((.066 - abs(y)) / .010) * 0 + .0050 * ease((abs(y) - .076) / .012) * ease((2.20 - x) / .10)
    top = lambda x, y, h=0.: C(x, y, h + dip(x, y))
    sheet("console_top", resample(outline, .012), [gate, strip], top, "soft_plastic", COL, .010)
    # Raised line that frames the tray, and the textured pockets beside the gear lever
    edge = curve([top(x, y, .0002) for x, y in ((2.190, -.0800), (2.150, -.0860), (2.080, -.0960), (1.990, -.1010), (1.972, -.0960), (1.966, -.0800), (1.966, 0), (1.966, .0800), (1.972, .0960), (1.990, .1010), (2.080, .0960), (2.150, .0860), (2.190, .0800))], 7)
    tube("console_tray_edge", edge, [(.0046, .0030)] * len(edge), "soft_plastic", COL, 14)
    for s, nm in SIDES:
        q = resample(rounded([(2.000, s * .0745), (2.000, s * .0910), (2.090, s * .0860), (2.165, s * .0790), (2.150, s * .0730)], [.006, .006, .02, .004, .01], 6), .005)
        loft(f"console_pocket_{nm}", [[top(*p, h) for p in outset(q, g)] for g, h in ((.0016, .0003), (.0008, .0012), (0, .0004))], "black_satin", COL, True, angle=60)
        sheet(f"console_pocket_mat_{nm}", q, [], lambda x, y: top(x, y, .0005), "rubber", COL, .01)
    # Flank: rolled edge, then leather with a seam down to the carpet
    for s, nm in SIDES:
        rows, xs = [], np.linspace(CX0 - .030, 2.690, 80)
        for x in xs:
            w, z = chalf(x), cz(min(x, CX1))
            e = dip(x, w - .014)
            r = [Vector((x, s * y, z + h)) for y, h in ((w - .014, e), (w - .006, e - .0012), (w - .001, -.0060 + e * .5), (w + .0005, -.0130), (w - .0010, -.0170), (w + .0040, -.0200))]
            for q in np.linspace(.10, 1, 12):
                r.append(Vector((x, s * (w + .004 + .012 * math.sin(math.pi * min(1, q * .75)) - .004 * q), z - .020 - (z - .020 - .185) * q)))
            rows.append(r)
        loft(f"console_edge_{nm}", [r[:5] for r in rows], "soft_plastic", COL, angle=70)
        loft(f"console_side_{nm}", [r[4:] for r in rows], "leather", COL, angle=70)
        stitch(f"console_stitch_{nm}", [r[6].lerp(r[5], .35) + Vector((0, s * .0010, 0)) for r in rows])
        for i, x in enumerate((2.115, 2.300, 2.480)):
            o = Vector((x, s * (chalf(x) + .0135), .3000))
            revolve(f"console_clip_{nm}{i}", o, (0, s, .1), [(.0090, -.004), (.0085, .0020), (.0060, .0034), (.0001, .0036)], "black_satin", COL, 28)
    front = [[Vector((x, y, z)) for x, z in ((1.952, cz(1.95) + .004), (1.948, .5030), (1.930, .5000), (1.925, .470))] for y in np.linspace(-.118, .118, 12)]
    loft("console_front", front, "soft_plastic", COL, angle=40)
    loft("gear_gate_rim", [[top(*p, h) for p in outset(resample(gate, .006), g)] for g, h in ((.0060, .0002), (.0045, .0032), (.0018, .0040), (0, .0024), (-.0008, -.004), (-.0015, -.035))], "black_satin", COL, True, angle=60)
    sheet("gear_gate_floor", outset(resample(gate, .008), -.0014), [], lambda x, y: C(x, y, -.034), "black", COL, .02)
    loft("console_strip_rim", [[C(*p, h) for p in outset(resample(strip, .008), g)] for g, h in ((.0014, .0002), (.0006, .0016), (-.0006, .0010))], "black_satin", COL, True, angle=60)
    lids = ((2.1530, 2.2330), (2.2350, 2.4170))
    wy = lambda x: .0462 - .0070 * (x - 2.152) / .266
    for i, (a, b) in enumerate(lids):
        sheet(f"console_plate{i + 1}", box(0, 0, 1, 1, .004, 3) and [(a, -wy(a)), (b, -wy(b)), (b, wy(b)), (a, wy(a))], [], lambda x, y: C(x, y, .0008), "weave", COL, .012)
    raised("console_joint", [(2.2330, -.0462), (2.2350, -.0462), (2.2350, .0462), (2.2330, .0462)], -.001, .0009, "black", 0, C)
    D = lambda x, y, h=0.: C(x, y, h + .0008)
    for nm, x0, x1 in (("tab", 2.2160, 2.2320), ("pull", 2.2360, 2.2560)):
        raised(f"console_{nm}_frame", box(x0, -.0150, x1, .0150, .003, 5), -.001, .0016, "black_satin", .0006, D)
        raised(f"console_{nm}", box(x0 + .002, -.0125, x1 - .002, .0125, .002, 5), 0, .0030 if nm == "tab" else .0018, "button" if nm == "tab" else "black", .0008, D)
    # Lighter, rear window heater, hazard switch
    c = (2.1850, -.0290)
    loft("lighter_ring", [[D(c[0] + x * r, c[1] + y * r, h) for x, y in ring(48, 1)] for r, h in ((.0150, 0), (.0148, .0022), (.0132, .0030), (.0118, .0016), (.0116, -.001))], "black_satin", COL, True, angle=50)
    sheet("lighter_cap", [(c[0] + x * .0117, c[1] + y * .0117) for x, y in ring(40, 1)], [], lambda a, b: D(a, b, .0008), "button", COL, .006)
    raised("demist_key_frame", box(2.1640, -.0120, 2.2085, .0085, .004, 5), -.001, .0010, "black", .0003, D)
    raised("demist_key", box(2.1655, -.0105, 2.2070, .0070, .0035, 5), 0, .0036, "button", .0012, D)
    k = lambda u, v, h=0.: D(2.1890 - v, -.0018 + u, h + .0037)
    ribbons("demist_mark", [[(-.0042, -.0024), (.0042, -.0024), (.0042, .0024), (-.0042, .0024), (-.0042, -.0024)]] + [[(a, -.0040), (a + .0006, -.0016), (a - .0006, .0004), (a, .0018)] for a in (-.0022, 0, .0022)], lambda u, v: k(u, v), .00055, "mark", COL)
    raised("demist_lamp", box(2.1705, -.0050, 2.1717, .0015, .0004, 3), .0034, .0039, "tell_amber", .0001, D)
    c = (2.1850, .0285)
    loft("hazard_ring", [[D(c[0] + x * r, c[1] + y * r, h) for x, y in ring(48, 1)] for r, h in ((.0142, 0), (.0140, .0030), (.0126, .0038), (.0112, .0020))], "black_satin", COL, True, angle=50)
    loft("hazard_switch", [[D(c[0] + x * r, c[1] + y * r, h) for x, y in ring(48, 1)] for r, h in ((.0112, 0), (.0110, .0042), (.0100, .0052), (.0001, .0050))], "red_plastic", COL, True, angle=50)
    for i, g in enumerate((.0056, .0028)):
        tri = [(g * math.sin(a), g * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3, 0)]
        ribbons(f"hazard_mark{i + 1}", [tri], lambda u, v: D(c[0] - v, c[1] + u, .0054), .0006, "mark", COL)
    gear()
    handbrake()
    armrest()


def gear():
    """Round aluminium knob on a short lever; leather boot with yellow seams."""
    c, top = Vector((2.075, 0, cz(2.075) - .020)), Vector((2.062, 0, .5660))
    seams, rows = [], []
    for q in np.linspace(0, 1, 40):
        m = c.lerp(top, q)
        w = .0135 + .046 * (1 - q) ** 1.55 + .0100 * math.sin(math.pi * min(1, q * 1.15)) ** 2
        e = .30 + .35 * q
        r = []
        for a, b in ring(80, 1):
            t = math.atan2(b, a)
            fold = .0028 * math.sin(3 * t + 5 * q) * (1 - q) * q * 4 + .0016 * math.sin(q * 26 + 2 * math.cos(t)) * (1 - q)
            r.append(m + Vector((math.copysign(abs(a) ** (.55 + e * .4), a) * (w + fold), math.copysign(abs(b) ** (.55 + e * .4), b) * (w + fold), 0)))
        rows.append(r)
    loft("gear_boot", rows, "leather", COL, True, angle=80)
    for i, k in enumerate((8, 12, 28, 32, 48, 52, 68, 72)):  # pairs of yellow stitches along the four edges
        out = [(r[k] - c.lerp(top, j / 39)) for j, r in enumerate(rows)]
        stitch(f"gear_boot_stitch{i + 1}", [r[k] + v.normalized() * .0006 for r, v in zip(rows, out)][1:-2], .0042, .0020, .00042, "thread")
    axis = (top - c).normalized()
    revolve("gear_collar", top - axis * .006, axis, [(.0140, 0), (.0135, .008), (.0085, .012), (.0062, .014), (.0062, .034)], "black_satin", COL, 40)
    o, r = top + axis * .0480, .0252
    revolve("gear_knob", o, axis, [(.0075, -.0262), (.0090, -.0255)] + [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-1.18, math.pi / 2 - .01, 44)], "ball", COL, 80, 80)
    sg = frame(o + axis * r, (axis + Vector((.35, 0, 0))).normalized())
    at = lambda u, v: o + (Vector(sg(u, v, 0)) - o).normalized() * (r + .00015)
    for n, st in enumerate(([(-.0070, -.0050), (-.0070, .0050)], [(0, -.0050), (0, .0050)], [(.0070, -.0050), (.0070, .0050)], [(-.0070, 0), (.0070, 0)])):
        ribbons(f"gear_pattern{n}", [st], at, .0008, "wheel_black", COL)
    for t, u, v in (("1", -.0070, .0078), ("2", -.0070, -.0078), ("3", 0, .0078), ("4", 0, -.0078), ("5", .0070, .0078), ("6", .0070, -.0078), ("R", .0112, -.0040)):
        text(f"gear_number{t}", t, lambda a, b, u=u, v=v: at(u + a, v + b), .0036, "wheel_black", COL)


def handbrake():
    """Punched leather grip on the passenger side of the tunnel, raised a little, on a moulded foot."""
    y = .0870
    path = curve([Vector(p) for p in ((2.345, y, .4960), (2.290, y, .5150), (2.215, y + .003, .5520), (2.140, y + .005, .5900), (2.085, y + .006, .6170), (2.070, y + .006, .6235))], 9)
    n, rows = len(path), []
    for i, p in enumerate(path):
        q = i / (n - 1)
        a = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        up = Vector((a.z, 0, -a.x)).normalized()
        up = up if up.z > 0 else -up
        e = max(.05, 1 - max(0, (q - .95) / .05) ** 2) ** .5
        w, h = (.0140 + .0010 * math.sin(math.pi * q)) * e, (.0165 - .0020 * q + .0050 * (1 - q) ** 3) * e
        rows.append([p + Vector((0, 1, 0)) * w * c + up * h * d for c, d in ring(36, 1)])
    loft("handbrake_grip", rows, "leather_punched", COL, True, True, 70)
    stitch("handbrake_stitch", [r[27] - Vector((0, 0, .0004)) for r in rows[8:-4]])
    d = (path[-1] - path[-6]).normalized()
    revolve("handbrake_button", path[-1] - d * .002, d, [(.0075, 0), (.0075, .0040), (.0056, .0050), (.0056, .0120), (.0046, .0136), (.0001, .0138)], "chrome_satin", COL, 28)
    foot = resample(rounded([(2.180, .066), (2.180, .108), (2.395, .100), (2.395, .070)], [.018, .018, .015, .015], 7), .008)
    c = np.mean(foot, 0)
    loft("handbrake_foot", [[C(c[0] + (p[0] - c[0]) * k + dx, c[1] + (p[1] - c[1]) * k2, h) for p in foot] for k, k2, dx, h in ((1.03, 1.05, 0, .0002), (1.0, 1.0, 0, .0040), (.90, .90, .006, .0120), (.62, .84, .030, .0260), (.40, .80, .048, .0320), (.02, .1, .050, .0340))], "soft_plastic", COL, True, angle=60)


def armrest():
    """Padded lid of punched leather at the end of the tunnel."""
    x0, x1 = 2.428, 2.690
    w = lambda x: chalf(x) - .004
    sect = lambda q, z0, z1, r: [(-q, z0), (-q, z1 - r), (-q + r * .3, z1 - r * .3), (-q + r, z1), (-q * .4, z1 + .0030), (0, z1 + .0036), (q * .4, z1 + .0030), (q - r, z1), (q - r * .3, z1 - r * .3), (q, z1 - r), (q, z0)]
    rows = []
    for x, g in ((x0, .014), (x0 + .003, .006), (x0 + .012, .001), (x0 + .03, 0), (2.560, 0), (x1 - .012, 0), (x1, .004)):
        rows.append([Vector((x, p.x, p.y)) for p in curve([(*q, 0) for q in sect(w(x) - g, .478, .5130 - g, .015)], 5)])
    loft("armrest_lid", rows, "leather_punched", COL, True, True, 50)
    for s, nm in SIDES:
        stitch(f"armrest_stitch_{nm}", [Vector((x, s * (w(x) + .0006), .4900)) for x in np.linspace(x0 + .03, x1 - .01, 50)])


# ---------------------------------------------------------------- wheel, column and pedals
W0, WN = Vector((2.062, DRIVER, .7200)), Vector((.930, 0, .368))
W = frame(W0, WN)


def steering_wheel(honda):
    """Three-spoke airbag wheel, 370 mm: thick leather rim, spokes at ten to two and six, big round H, cruise keys."""
    R, rows, n = .1690, [], 180
    for i in range(n):
        a = 2 * math.pi * i / n
        g = sum(math.exp(-((math.degrees(a) - q + 180) % 360 - 180) ** 2 / 200) for q in (20, 160))
        r1, r2 = .0160 + .0020 * g, .0155 + .0010 * g
        rows.append([W((R - .0010 * g + r1 * math.cos(b)) * math.cos(a), (R - .0010 * g + r1 * math.cos(b)) * math.sin(a), r2 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 30, endpoint=False)])
    loft("steering_wheel_rim", rows + rows[:1], "wheel_leather", COL, True, angle=80)
    for sd in (-1, 1):
        stitch(f"steering_wheel_stitch{(sd + 1) // 2}", [W((R - .0166) * math.cos(a), (R - .0166) * math.sin(a), sd * .0016 - .003) for a in np.linspace(0, 2 * math.pi, 260)], .0044, .0020, .00045, "thread")
    deep = lambda r: -.034 + .034 * ease((r - .070) / (R - .078))
    for nm, a, wd in (("R", math.radians(17), 1.), ("L", math.radians(163), 1.), ("lower", -math.pi / 2, 1.18)):
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        at = lambda r, k, h: W(d[0] * r + e[0] * k, d[1] * r + e[1] * k, h)
        rows = []
        for r in np.linspace(.050, R - .004, 30):
            q = (r - .050) / (R - .054)
            w = wd * (.0330 - .0110 * math.sin(math.pi * min(1, q * .95)) + .0120 * ease((q - .74) / .26))
            t = .0085 + .0035 * q
            rows.append([at(r, w * math.copysign(abs(x) ** .75, x), deep(r) + t * math.copysign(abs(y) ** .8, y)) for x, y in ring(36, 1)])
        loft(f"steering_wheel_spoke_{nm}", rows, "wheel_leather", COL, True, True, 70)
    # Airbag cover: a rounded shield, padded, that bends back at its edge
    shield = [(-.066, .056), (0, .064), (.066, .056), (.079, .030), (.072, -.010), (.052, -.046), (.034, -.080), (0, -.087), (-.034, -.080), (-.052, -.046), (-.072, -.010), (-.079, .030)]
    sh = [tuple(p)[:2] for p in loop([(*p, 0) for p in shield], 8)]
    pad = lambda u, v, h=0.: W(u, v, h + .0085 - 1.15 * (u * u + .8 * v * v))
    k = lambda q: [(x * q, y * q) for x, y in sh]
    loft("airbag_edge", [[W(x, y, h) for x, y in k(q)] for q, h in ((.90, -.050), (.985, -.036), (1.0, -.022), (.998, -.012))] + [[pad(x, y, h) for x, y in k(q)] for q, h in ((.985, -.0060), (.955, -.0018), (.92, 0))], "soft_plastic", COL, True, angle=70)
    ring_ = [(x * .0370, y * .0370 + .004) for x, y in ring(72, 1)]
    sheet("airbag_cover", k(.92), [ring_], pad, "soft_plastic", COL, .008)
    loft("airbag_ring", [[pad(x * r, y * r + .004, h) for x, y in ring(72, 1)] for r, h in ((.0372, -.0004), (.0368, -.0016), (.0360, -.0016), (.0352, .0003), (.0250, .0010), (.0001, .0012))], "soft_plastic", COL, True, angle=70)
    honda("horn_badge", lambda u, v, h: pad(u, .004 + v, h + .0010), .0480, .0410)
    for sd in (-1, 1):  # raised dots of the horn
        for i, (x, y) in enumerate(((0, 0), (.0062, 0), (-.0062, 0), (.0031, .0054), (-.0031, .0054), (.0031, -.0054), (-.0031, -.0054))):
            loft(f"horn_dot{(sd + 1) // 2}{i}", [[pad(sd * .0570 + x + a * r, .0200 + y + b * r, h) for a, b in ring(14, 1)] for r, h in ((.0014, -.0002), (.0011, .0007), (.0001, .0010))], "soft_plastic", COL, True)
    text("airbag_srs", "SRS", lambda u, v: pad(u, -.0480 + v, .0006), .0095, "plastic", COL)
    text("airbag_word", "AIRBAG", lambda u, v: pad(u, -.0590 + v, .0006), .0062, "plastic", COL)
    d = Vector((.42, -.907))  # cruise keys, on the slope beside the lower spoke
    c = Vector((.0640, -.0420))
    e = Vector((-d.y, d.x))
    lay = lambda u, v, h=0.: W(*(c + e * u + d * -v), h - .0100)
    raised("cruise_plate", box(-.0100, -.0260, .0100, .0260, .003, 5), -.020, .0010, "black_satin", .001, lay)
    for i, t in enumerate(("RES", "CANCEL", "SET")):
        v = .0165 - .0165 * i
        raised(f"cruise_key{i + 1}", box(-.0085, v - .0072, .0085, v + .0072, .002, 5), 0, .0046, "button", .0016, lay)
        text(f"cruise_text{i + 1}", t, lambda a, b, v=v: lay(a, v + b, .0048), .0030, "mark", COL)


def column():
    axis = WN.normalized()
    rows = []
    for h, w, t, d in ((-.052, .046, .046, 0), (-.056, .058, .054, 0), (-.090, .070, .058, -.002), (-.135, .076, .060, -.004), (-.185, .080, .060, -.004)):
        rows.append([W(w * math.copysign(abs(x) ** .62, x), d + t * math.copysign(abs(y) ** .62, y), h) for x, y in ring(52, 1)])
    loft("column_shroud", rows, "soft_plastic", COL, True, True, 50)
    seam_ = [W(sd * .0705, -.004, -.100) for sd in (-1, 1)]
    tube("column_adjuster", curve([W(-.030, -.060, -.120), W(-.055, -.066, -.105), W(-.095, -.062, -.095)], 8), .0060, "black_satin", COL, 14)
    # Stalks: lights and indicators on the left, wipers on the right
    for s, nm in ((1, "R"), (-1, "L")):
        b0 = W(s * .068, .012, -.092)
        d = Vector((.10, s * .98, .06)).normalized()
        face = (Vector((1, 0, .30)) - d * Vector((1, 0, .30)).dot(d)).normalized()
        e = face.cross(d) * -s
        e = e if e.z > 0 else -e
        rows = []
        for q, w, t in ((0, .0085, .0070), (.020, .0090, .0072), (.036, .0118, .0084), (.064, .0140, .0092), (.082, .0140, .0092), (.0832, .0128, .0082)):
            rows.append([b0 + d * q + e * w * math.copysign(abs(x) ** .8, x) + face * t * math.copysign(abs(y) ** .8, y) for x, y in ring(32, 1)])
        loft(f"stalk_{nm}", rows, "black_satin", COL, True, True, 50)
        rows = [[b0 + d * q + e * w * a + face * t * b for a, b in ring(48, 1)] for q, w, t in ((.0845, .0135, .0092), (.0852, .0152, .0108), (.1010, .0152, .0108), (.1040, .0130, .0090), (.1046, .0004, .0004))]
        loft(f"stalk_knob_{nm}", rows, "button", COL, True, False, 40)
        for i, t in enumerate(("OFF", "INT", "LO") if s > 0 else ("OFF", "AUTO", "ON")):
            text(f"stalk_text_{nm}{i}", t, lambda u, v, i=i: b0 + d * (.050 + .012 * i + s * u) + e * v + face * .0096, .0036, "mark", COL)


def pedals():
    """Drilled aluminium pads with rubber studs."""
    def pad(name, x, y, z, w, h, tilt):
        u, n = Vector((-math.sin(tilt), 0, math.cos(tilt))), Vector((math.cos(tilt), 0, math.sin(tilt)))
        Q = lambda a, b, d=0.: Vector((x, y, z)) + Vector((0, a, 0)) + u * b + n * d
        raised(name, box(-w, -h, w, h, .008), -.006, 0, "alu", .002, Q)
        cols, rows_ = max(2, round(2 * w / .021)), max(2, round(2 * h / .021))
        for i in range(cols):
            for j in range(rows_):
                a, b = -w + 2 * w * (i + .5) / cols, -h + 2 * h * (j + .5) / rows_
                loft(f"{name}_stud{i}{j}", [[Q(a + p * r, b + q * r, d) for p, q in ring(20, 1)] for r, d in ((.0062, -.0005), (.0058, .0018), (.0030, .0022), (.0001, .0022))], "rubber", COL, True)
        return Q
    for nm, y, w, h, z, t in (("clutch", DRIVER - .095, .030, .027, .345, .62), ("brake", DRIVER + .010, .034, .027, .350, .62)):
        Q = pad(f"pedal_{nm}", 1.610, y, z, w, h, t)
        tube(f"pedal_{nm}_arm", curve([Q(0, 0, -.008), Vector((1.560, y, .430)), Vector((1.520, y, .560))], 8), .008, "black_satin", COL, 12)
    Q = pad("pedal_accelerator", 1.600, DRIVER + .110, .305, .023, .072, .80)
    tube("pedal_accelerator_arm", curve([Q(0, .05, -.010), Vector((1.535, DRIVER + .108, .440)), Vector((1.510, DRIVER + .105, .560))], 8), .006, "black_satin", COL, 12)
    pad("foot_rest", 1.585, DRIVER - .190, .305, .030, .080, .85)


def interior(honda):
    dashboard()
    console()
    steering_wheel(honda)
    column()
    pedals()
    from seats import seats
    seats()
    from lining import lining
    lining()
