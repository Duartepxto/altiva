"""Floor, doors, pillars, roof lining, rear bulkhead, sills, visors and the inner mirror."""
import math

import numpy as np
from mathutils import Vector

from interior import COL, DRIVER, box, ease, frame, knob, stitch, well
from kit import *  # noqa: F403
from wheels import nsx_r

FLOOR = .176
inner_y = lambda x, z, d: side_y(x, z) - d


# ---------------------------------------------------------------- floor
def floor():
    zf = lambda x, y: FLOOR + .42 * ease((1.440 - x) / .26) ** 1.1 + .012 * ease((x - 2.55) / .15) + .110 * ease((abs(y) - .600) / .060)
    for s, nm in SIDES:
        ys = np.concatenate([np.linspace(.100, .590, 22), np.linspace(.605, .668, 10)])
        xs = np.linspace(1.200, 2.760, 90)
        loft(f"carpet_{nm}", [[Vector((x, s * y, zf(x, y))) for y in ys] for x in xs], "carpet", COL, angle=70)
        # Mat: thick twill with a bound edge
        a, b = (.150, .580)
        out = rounded([(1.330, a + .01), (1.560, a), (2.080, a), (2.080, b), (1.560, b), (1.330, b - .03)], [.05, .05, .02, .02, .05, .06], 7)
        lay = lambda x, y, h=0.: Vector((x, s * y, zf(x, y) + h))
        sheet(f"mat_{nm}", outset(out, -.006), [], lambda x, y: lay(x, y, .0085), "mat", COL, .02)
        r = resample(out, .02)
        loft(f"mat_edge_{nm}", [[lay(*p, h) for p in outset(r, g)] for g, h in ((0, .0005), (.0015, .0045), (0, .0085), (-.004, .0098), (-.008, .0084))], "rug_edge", COL, True, angle=70)
        for i, y in enumerate((.22, .50)):
            loft(f"mat_eyelet_{nm}{i}", [[Vector((2.050 + p * q, s * y + w * q, FLOOR + h)) for p, w in ring(28, 1)] for q, h in ((.012, .0086), (.011, .0105), (.007, .0100), (.006, .0086))], "chrome_satin", COL, True)
    rows = [[Vector((x, y, z)) for y in np.linspace(-.67, .67, 20)] for x, z in ((1.205, .55), (1.19, .72), (1.24, .755))]
    loft("bulkhead_front", rows, "black", COL)
    loft("tunnel_front", [[Vector((1.212, y, z)) for y in np.linspace(-.16, .16, 6)] for z in (.12, .62)], "black", COL)
    for s, nm in SIDES:  # side trim of the footwells, up to the door opening
        rows = [[Vector((x, s * (.660 - .055 * ease((1.33 - x) / .13)), z)) for z in np.linspace(.17, .755, 12)] for x in np.linspace(1.190, 1.600, 16)]
        loft(f"kick_panel_{nm}", rows, "plastic", COL, angle=50)
        loft(f"kick_panel_edge_{nm}", [[Vector((x, s * y, z)) for z in np.linspace(.17, .755, 12)] for x, y in ((1.600, .660), (1.606, .666), (1.606, .780))], "plastic", COL, angle=50)


# ---------------------------------------------------------------- doors
XD0, XD1, ZD0, ZD1 = 1.520, 2.640, .225, .792


def shelf(x):
    """Upper edge of the armrest, sweeping up to the dash in front."""
    return float(np.interp(x, (1.52, 1.62, 1.72, 1.82, 1.92, 2.02, 2.12, 2.64), (.668, .640, .603, .566, .534, .512, .502, .500)))


def belt(x):
    return .668 + .012 * (x - 1.52)


SEAMS = [(2.030, .078), (2.140, .088), (2.255, .096), (2.375, .100)]


def bulge(x, z):
    """How far the padding stands out from the bare door."""
    a, b = shelf(x), belt(x)
    if z > b:  # padded roll below the window
        t = (z - b) / (.800 - b)
        return .040 * math.sin(math.pi * min(1, .10 + t * .74)) ** .62
    if z > a:
        h = .008 + .004 * math.sin(math.pi * (z - a) / max(.02, b - a))
        if x > 1.95:
            for c, k in SEAMS:  # curved seams that lean back towards the top of the armrest
                q = (z - a) / (b - a)
                h -= .0075 * math.exp(-((x - c - k * (1 - (1 - (1 - q)) ** 2)) / .0055) ** 2)
                h += .0030 * math.exp(-((x - c - k * (1 - (1 - (1 - q)) ** 2) - .045) / .030) ** 2)
        d = b - z
        return h - .006 * math.exp(-(d / .006) ** 2)
    d = a - z
    full = .064 * ease((XD1 + .02 - x) / .06) if x > 2.0 else .064
    top = full * (min(1, d / .012) ** .5)
    low = ease((d - .055) / .10)
    return max(.010, top * (1 - .72 * low)) - .0045 * math.exp(-((d - .062) / .0045) ** 2)


def door_y(x, z, h=0.):
    base = min(.738 - .012 * ease((z - .60) / .2), side_y(x, z) - .034)
    edge = min(1, (x - XD0) / .02, (XD1 - x) / .02, (z - ZD0) / .02)
    return base - bulge(x, z) * max(0, edge) ** .5 - h


def doors():
    zs = np.unique(np.concatenate([np.linspace(ZD0, ZD1, 120)]))
    xs = np.linspace(XD0, XD1, 200)
    for s, nm in SIDES:
        P = lambda x, z, h=0., s=s: Vector((x, s * door_y(x, z, h), z))
        # Rows follow the armrest and the belt line, so that both edges stay crisp
        def zed(x, q):
            a, b = shelf(x), belt(x)
            return float(np.interp(q, (0, 1, 2, 3), (ZD0 + .035 * ease((1.75 - x) / .23) , a, b, ZD1)))
        qs = np.concatenate([np.linspace(0, .72, 26), np.linspace(.74, 1, 26), np.linspace(1.004, 1.96, 34), np.linspace(1.97, 2.04, 8), np.linspace(2.07, 3, 20)])
        loft(f"door_trim_{nm}", [[P(x, zed(x, q)) for q in qs] for x in xs], "leather", COL, angle=70)
        cap = [[P(x, ZD1), Vector((x, s * (door_y(x, ZD1) + .012), ZD1 + .006)), Vector((x, s * (side_y(x, ZD1 + .01) - .008), ZD1 + .006))] for x in np.linspace(XD0, XD1, 60)]
        loft(f"door_top_{nm}", cap, "black_satin", COL, angle=70)
        stitch(f"door_stitch_belt_{nm}", [P(x, belt(x) + .0075, .0007) for x in np.linspace(1.545, 2.62, 160)])
        stitch(f"door_stitch_arm_{nm}", [P(x, shelf(x) - .0670, .0007) for x in np.linspace(1.545, 2.60, 160)])
        stitch(f"door_stitch_edge_{nm}", [P(x, shelf(x) - .0165, .0007) for x in np.linspace(1.545, 2.60, 160)])
        # Edges of the panel, closing towards the body
        ring_ = [(XD0, z) for z in np.linspace(ZD0, ZD1, 24)] + [(XD1, z) for z in np.linspace(ZD1, ZD0, 24)]
        for k, (x, dx) in enumerate(((XD0, -.012), (XD1, .012))):
            loft(f"door_edge_{nm}{k}", [[P(x, z) for z in np.linspace(ZD0, ZD1, 30)], [Vector((x + dx, s * (side_y(x, z) - .020), z)) for z in np.linspace(ZD0, ZD1, 30)]], "black_satin", COL)
        loft(f"door_foot_{nm}", [[P(x, zed(x, 0)) for x in xs[::4]], [Vector((x, s * (side_y(x, ZD0) - .020), ZD0 - .008)) for x in xs[::4]]], "black_satin", COL)
        fittings(nm, s, P)


def fittings(nm, s, P):
    # Vent and switch strip on the sloping front of the armrest: v runs across its upper face
    def top(x, v, h=0.):
        a = shelf(x)
        t = Vector((.02, 0, shelf(x + .01) - shelf(x - .01))).normalized()
        n = Vector((-t.z, 0, t.x))
        y0, y1 = door_y(x, a + .006), door_y(x, a - .014)
        return Vector((x, s * (y0 + (y1 - y0) * v), a - .0005)) + n * h
    strip = box(1.560, .12, 1.950, .90, .02, 6)
    edge = resample(strip, .012)
    loft(f"door_strip_{nm}", [[top(1.755 + (a - 1.755) * k, .51 + (b - .51) * k, h) for a, b in edge] for k, h in ((1, -.002), (1, .0026), (.985, .0036), (.5, .0036), (.01, .0036))], "panel", COL, True, angle=60)
    raised(f"door_vent_dark_{nm}", box(1.575, .22, 1.725, .80, .008), .0030, .0042, "black", .0002, top)
    for i, x in enumerate(np.linspace(1.584, 1.716, 13)):
        loft(f"door_vent_blade_{nm}{i + 1}", [[top(x + dx, v, h) for dx, h in ((-.0040, .0040), (.0008, .0072), (.0018, .0068), (-.0028, .0036))] for v in (.23, .79)], "black_satin", COL, True, True)
    if s > 0:
        raised(f"door_lock_key_{nm}", box(1.745, .30, 1.768, .72, .004), .0030, .0062, "button", .001, top)
        raised(f"door_lock_mark_{nm}", box(1.750, .36, 1.757, .50, .002), .0060, .0066, "red", .0001, top)
        for i, x in enumerate((1.788, 1.812)):
            raised(f"door_window_key_{nm}{i}", box(x - .0095, .28, x + .0095, .74, .006), .0030, .0090, "chrome_satin", .0025, top)
    raised(f"door_coin_tray_{nm}", box(1.840, .26, 1.925, .78, .010), .0030, .0040, "chrome_satin", .0005, top)
    raised(f"door_coin_mat_{nm}", box(1.846, .32, 1.919, .72, .008), .0036, .0044, "black", .0002, top)
    # Oval recess with the opening lever, and the big upright pull behind it
    o = [(1.800 + .108 * math.copysign(abs(a) ** .8, a), .622 + .034 * math.copysign(abs(b) ** .75, b) - .10 * (.108 * a) * 0) for a, b in ring(72, 1)]
    o = [(x, z - .24 * (x - 1.80)) for x, z in o]
    o = [(x + .055, max(z + .010, shelf(x + .055) + .008)) for x, z in o]
    loft(f"door_recess_{nm}", [[P(*p, h) for p in outset(o, g)] for g, h in ((.0060, .0002), (.0030, .0040), (0, .0034), (-.0060, -.004), (-.012, -.007))], "leather", COL, True, angle=70)
    sheet(f"door_recess_floor_{nm}", outset(o, -.011), [], lambda x, z: P(x, z, .0015), "soft_plastic", COL, .010)
    lever = rounded([(1.795, .600), (1.850, .590), (1.858, .628), (1.800, .640)], .008, 6)
    raised(f"door_opener_{nm}", lever, -.002, .0130, "black_satin", .004, P)
    raised(f"door_opener_dark_{nm}", rounded([(1.776, .604), (1.793, .601), (1.797, .640), (1.780, .644)], .005, 5), .001, .0028, "black", .0004, P)
    raised(f"door_tweeter_{nm}", [(1.7560 + .0120 * a, .640 + .0175 * b) for a, b in ring(36, 1)], -.001, .0040, "soft_plastic", .001, P)
    path = curve([P(1.880, .655, .006), P(1.905, .640, .030), P(1.935, .600, .040), P(1.968, .555, .038), P(2.000, .522, .012)], 9)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        e = Vector((0, s, 0))
        w = t.cross(e).normalized()
        q = i / (len(path) - 1)
        g = 1 + .5 * abs(2 * q - 1) ** 3
        rows.append([p + w * .0125 * g * a + e * .0100 * b for a, b in ring(28, 1)])
    loft(f"door_pull_{nm}", rows, "wheel_leather", COL, True, True, 70)
    stitch(f"door_pull_stitch_{nm}", [r[0] for r in rows[3:-3]])
    sp = rounded([(1.555, .330), (1.720, .300), (1.735, .420), (1.700, .475), (1.565, .545)], [.02, .03, .05, .05, .02], 8)
    raised(f"door_speaker_{nm}", sp, -.001, .0045, "boot_mesh", .003, P)
    raised(f"door_light_frame_{nm}", box(2.345, .283, 2.445, .335, .008), -.001, .0032, "black_satin", .001, P)
    raised(f"door_light_{nm}", box(2.351, .288, 2.439, .330, .006), .0025, .0042, "door_light", .0008, P)
    # Lock pin and the black corner piece behind the mirror
    q = Vector((2.500, s * (door_y(2.5, ZD1) + .014), ZD1 + .006))
    revolve(f"door_pin_{nm}", q, (0, 0, 1), [(.0040, 0), (.0032, .003), (.0032, .020), (.0024, .022), (.0001, .022)], "black_satin", COL, 20)


# ---------------------------------------------------------------- pillars, roof and rear wall
def pillars():
    screen = [(1.293, .538), (1.330, .694), (1.420, .683), (1.518, .663), (1.633, .637), (1.706, .617), (1.764, .600), (1.874, .554), (1.965, .506), (2.016, .474)]
    glass = [(1.752, .7765), (1.820, .850), (1.931, .919), (2.031, .981), (2.099, 1.014), (2.254, 1.026), (2.450, 1.0195), (2.532, 1.013), (2.576, .927)]
    sx, sy = [p[0] for p in screen[1:]], [p[1] for p in screen[1:]]
    for s, nm in SIDES:
        rows = []
        for t in np.linspace(0, 1, 50):
            x = 1.350 + (2.010 - 1.350) * t
            y = float(np.interp(x, sx, sy)) - .004
            a = Vector((x, s * y, top_z(x, y) - .012))
            x2 = 1.560 + (2.100 - 1.560) * t
            z2 = float(np.interp(x2, [p[0] for p in glass], [p[1] for p in glass])) if x2 > 1.752 else .7765
            b = Vector((x2, s * (side_y(x2, z2) - .017), z2 + .001))
            b2 = b + Vector((0, s * .012, -.001))
            m = (a + b) / 2 + Vector((.006, -s * .018, -.010))
            rows.append([a + Vector((0, s * .012, .007)), a, a.lerp(m, .55) + Vector((0, -s * .003, -.002)), m, m.lerp(b, .5) + Vector((0, -s * .002, -.003)), b, b2])
        loft(f"pillar_trim_{nm}", rows, "suede", COL, angle=80)
        rows = []
        for t in np.linspace(0, 1, 44):  # roof edge above the side window, carrying on from the pillar
            x, xa = 2.100 + .600 * t, 2.010 + .690 * t
            z2 = float(np.interp(x, [p[0] for p in glass[:-1]], [p[1] for p in glass[:-1]])) if x < 2.532 else 1.013
            b = Vector((x, s * (side_y(x, z2) - .017), z2 + .001))
            q = ease(t / .10)
            ya = .472 - .017 * q
            a = Vector((xa, s * ya, top_z(xa, ya) - .012 - .014 * q))
            w = ease(t / .30)  # starts with the rounded section of the pillar and flattens out behind it
            m = (a + b) / 2 + Vector((.006, -s * .018, -.010)) * (1 - w) + Vector((0, s * .012, .006)) * w
            rows.append([Vector((xa, s * .430, top_z(xa, .430) - .021)), a, a.lerp(m, .55) + Vector((0, -s * .003, -.002)) * (1 - w), m, m.lerp(b, .5) + Vector((0, -s * .002, -.003)) * (1 - w), b, b + Vector((0, s * .012, -.001))])
        loft(f"roof_edge_{nm}", rows, "headliner", COL, angle=80)
        rows = []
        for t in np.linspace(0, 1, 16):  # corner that joins the pillar to the front edge of the roof lining
            x, yb = 1.925 + .087 * t, .300 + .160 * t
            y = float(np.interp(x, sx, sy)) - .002
            p = Vector((x, s * y, top_z(x, y) - .0135))
            xb = 1.9745 + .0125 * t
            q = Vector((xb, s * yb, top_z(xb, yb) - .0385 + .012 * t))
            rows.append([p, p.lerp(q, .5) + Vector((0, 0, -.003)), q])
        loft(f"roof_corner_{nm}", rows, "headliner", COL, angle=80)
        # Rear quarter, from the window back to the bulkhead
        poly = [(2.520, .800), (2.532, .8235), (2.576, .927), (2.532, 1.013), (2.532, 1.050), (2.700, 1.070), (2.775, 1.000), (2.790, .800)]
        sheet(f"quarter_trim_{nm}", poly, [], lambda x, z: Vector((x, s * (side_y(x, z) - .020 - .042 * ease(1.25 - math.dist((x, z), (2.655, .90)) / .125)), z)), "suede", COL, .02)
        sheet(f"quarter_lower_{nm}", [(2.600, .180), (2.600, .805), (2.800, .805), (2.800, .180)], [], lambda x, z: Vector((x, s * min(.700, side_y(x, min(z, .80)) - .030), z)), "leather", COL, .03)


def headliner():
    lay = lambda x, y, h=0.: Vector((x, y, top_z(x, y) - .026 - h))
    out = [(1.985, -.455), (2.700, -.455), (2.700, .455), (1.985, .455), (1.972, .25), (1.962, 0), (1.972, -.25)]
    sheet("headliner", resample(out, .03), [], lay, "headliner", COL, .025)
    loft("headliner_front", [[lay(x, y, h) for x, y in resample(out, .03) if x < 1.984] for h in (0, -.014)], "headliner", COL)
    for s, nm in SIDES:
        o = rounded([(1.985, s * .055), (1.985, s * .420), (2.130, s * .440), (2.140, s * .090)], [.02, .03, .035, .03], 7)
        loft(f"visor_{nm}", [[lay(*p, h) for p in outset(resample(o, .015), g)] for g, h in ((-.002, .002), (0, .008), (-.003, .0155), (-.010, .0175))], "headliner", COL, True, angle=70)
        sheet(f"visor_face_{nm}", outset(resample(o, .015), -.010), [], lambda x, y: lay(x, y, .0175), "headliner", COL, .02)
        tube(f"visor_rod_{nm}", [lay(1.992, s * .420, .010), lay(1.992, s * .445, .008), lay(1.992, s * .447, -.004)], .004, "black_satin", COL, 12)
    at = lambda x, y, h=0.: lay(x, y, h)
    raised("map_light_frame", box(2.010, -.042, 2.105, .042, .010), 0, .012, "black_satin", .003, at)
    for i, y in enumerate((-.019, .019)):
        raised(f"map_light_{i + 1}", box(2.036, y - .016, 2.096, y + .016, .004), .011, .0140, "lamp_chrome", .001, at)
        raised(f"map_light_switch_{i + 1}", box(2.016, y - .010, 2.028, y + .010, .003), .011, .0150, "button", .001, at)


def mirror():
    """Inner mirror on a short arm that is glued to the windscreen."""
    x, z = 1.915, top_z(1.915, 0)
    a, c = Vector((x, 0, z - .010)), Vector((x + .062, 0, z - .078))
    revolve("inner_mirror_foot", a, lift((x, 0, z), -.03) - Vector((x, 0, z)), [(.020, -.002), (.020, .005), (.013, .012), (.0001, .014)], "black_satin", COL, 32)
    tube("inner_mirror_arm", curve([a, a + Vector((.018, 0, -.026)), c + Vector((-.016, 0, .012)), c], 6), .0075, "black_satin", COL, 16)
    lay = frame(c + Vector((.012, 0, 0)), (.97, .16, -.18))
    o = [(.105 * math.copysign(abs(p) ** .42, p), .0300 * math.copysign(abs(q) ** .55, q)) for p, q in ring(80, 1)]
    loft("inner_mirror_body", [[lay(u * k, v * k, h) for u, v in o] for k, h in ((.55, -.020), (.88, -.016), (.985, -.006), (1, .002), (.985, .0050), (.965, .0050))], "black_satin", COL, True, True, 60)
    sheet("inner_mirror_glass", [(u * .965, v * .955) for u, v in o], [], lambda u, v: lay(u, v, .0053), "mirror", COL, .02)
    raised("inner_mirror_tab", box(-.008, -.041, .008, -.028, .003), -.004, .003, "black_satin", .001, lay)


def bulkhead():
    """Padded wall behind the seats in three fields, with the small upright window above it."""
    xb = lambda z: 2.700 + .050 * ease((z - .30) / .5)
    ys, zs = np.linspace(-.700, .700, 141), np.linspace(.180, .860, 70)

    def h(y, z):
        d = min([abs(abs(y) - .235)] + [abs(z - q) for q in (.440, .660)])
        return .020 * min(1, d / .030) ** .5
    loft("bulkhead_pad", [[Vector((xb(z) - h(y, z), y * (1 if z < .7 else 1 - .16 * (z - .7) / .16), z)) for y in ys] for z in zs], "leather", COL, angle=80)
    edge = lambda z: side_y(2.760, z) - .022
    loft("bulkhead_shelf", [[Vector((x, y, z)) for y in np.linspace(-.62, .62, 30)] for x, z in ((2.730, .855), (2.742, .872), (2.772, .872), (2.772, .840))], "black_satin", COL)
    outer = [(-edge(z) if s < 0 else edge(z), z) for s, zz in ((1, np.linspace(.80, 1.060, 14)), (-1, np.linspace(1.060, .80, 14))) for z in zz]
    top = [(y, top_z(2.755, y) - .012) for y in np.linspace(.48, -.48, 20)]
    ring_ = [p for p in outer[:14] if p[1] < top[0][1]] + top + [p for p in outer[14:] if p[1] < top[0][1]]
    hole = rounded([(-.455, .888), (.455, .888), (.420, 1.040), (-.420, 1.040)], .022, 6)
    sheet("bulkhead_frame", ring_, [hole], lambda y, z: Vector((2.755, y, z)), "black_satin", COL, .02)
    loft("bulkhead_window_edge", [[Vector((2.755 + d, y, z)) for y, z in outset(hole, g)] for g, d in ((.006, -.0005), (.004, -.0040), (0, -.0035), (0, .012))], "black_satin", COL, True)
    sheet("bulkhead_window", hole, [], lambda y, z: Vector((2.760, y, z)), "glass", "Glass", .05)


def sills():
    """Black covers beside the seats and the tread plates with the maker's plate."""
    for s, nm in SIDES:
        rows = [[Vector((x, s * y, z)) for y, z in ((.590, .182), (.598, .285), (.612, .306), (.650, .312), (.690, .306), (.702, .285), (.706, .240))] for x in np.linspace(1.575, 2.700, 40)]
        loft(f"sill_cover_{nm}", rows, "soft_plastic", COL, True, True, 50)
        y = lambda x: side_y(x, .30) - .060
        out = rounded([(1.700, -.026), (2.420, -.026), (2.420, .026), (1.700, .026)], .008, 5)
        lay = lambda a, b, h=0.: Vector((a, s * (y(a) + b), .2620 + h))
        plaque(f"sill_tread_{nm}", out, [], lay, .004, "sill_plate", COL, .03)
        m = 2.060
        at = lambda u, v, h=0.: Vector((m - s * u, s * y(m) - s * v, .2660 + h))
        loft(f"sill_badge_rim_{nm}", [[at(*p, h) for p in outset(box(-.120, -.0165, .120, .0165, .004), g)] for g, h in ((.0065, -.0004), (.0045, .0020), (.0010, .0026), (0, .0012))], "black_satin", COL, True, angle=40)
        plaque(f"sill_badge_{nm}", box(-.120, -.0165, .120, .0165, .004), [], at, .0016, "alu", COL, .02)
        nsx_r(f"sill_name_{nm}", lambda u, v, h=0.: at(-.046 + u, .0045 + v, .0018), .0140, "wheel_black", "wheel_red", COL)
        text(f"sill_maker_{nm}", "Manufactured by Honda Motor Co.,Ltd.", lambda u, v: at(-.046 + u, -.0098 + v, .0018), .0042, "wheel_black", COL)
        for i, v0 in enumerate((.0060, -.0050)):  # stamped fields; no serial number of a real car
            loft(f"sill_field_{nm}{i}", [[at(*p, h) for p in outset(box(.034, v0 - .0040, .112, v0 + .0040, .001, 3), g)] for g, h in ((.0006, .0016), (.0002, .0021), (-.0002, .0016))], "alu", COL, True, angle=50)
        text(f"sill_model_{nm}", "LA-NA2", lambda u, v: at(.073 + u, .0060 + v, .0018), .0042, "mark_dim", COL)
        for x0, x1 in ((1.715, m - .135), (m + .135, 2.405)):  # fine ribs of the tread
            for k in range(5):
                raised(f"sill_rib_{nm}{k}_{x0:.2f}", box(x0, -.0175 + .0080 * k, x1, -.0145 + .0080 * k, .0014, 4), .003, .0052, "sill_plate", .0006, lay)


def lining():
    floor()
    doors()
    pillars()
    headliner()
    mirror()
    bulkhead()
    sills()
