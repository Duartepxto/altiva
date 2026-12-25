"""Floor, doors, pillars, hardtop lining, rear bulkhead with roll hoops, sills, visors and the inner mirror."""
import math

import numpy as np
from mathutils import Vector

from build import FRAME, GLASS, REAR_GLASS, SCREEN
from interior import COL, DRIVER, box, ease, frame, grille, knob, s2000_logo, stitch, well
from kit import *  # noqa: F403

FLOOR = .186


# ---------------------------------------------------------------- floor
def floor():
    zf = lambda x, y: FLOOR + .40 * ease((1.640 - x) / .27) ** 1.1 + .100 * ease((abs(y) - .620) / .060)
    for s, nm in SIDES:
        ys = np.concatenate([np.linspace(.110, .610, 22), np.linspace(.625, .700, 10)])
        loft(f"carpet_{nm}", [[Vector((x, s * y, zf(x, y))) for y in ys] for x in np.linspace(1.375, 2.820, 90)], "carpet", COL, angle=70)
        a, b = (.165, .600)
        out = rounded([(1.520, a + .01), (1.740, a), (2.190, a), (2.190, b), (1.740, b), (1.520, b - .03)], [.05, .05, .02, .02, .05, .06], 7)
        lay = lambda x, y, h=0.: Vector((x, s * y, zf(x, y) + h))
        sheet(f"mat_{nm}", outset(out, -.006), [], lambda x, y: lay(x, y, .0075), "mat", COL, .02)
        r = resample(out, .02)
        loft(f"mat_edge_{nm}", [[lay(*p, h) for p in outset(r, g)] for g, h in ((0, .0005), (.0015, .0040), (0, .0075), (-.004, .0088), (-.008, .0074))], "rug_edge", COL, True, angle=70)
        # Yellow emblem of the CR on the mat
        s2000_logo(f"mat_logo_{nm}", lambda u, v, h=0.: lay(1.985 - v, s * (s * .382 + u), .0092 + h), .060, "thread")
        for i, y in enumerate((.25, .52)):
            loft(f"mat_eyelet_{nm}{i}", [[Vector((2.155 + p * q, s * y + w * q, FLOOR + h)) for p, w in ring(28, 1)] for q, h in ((.012, .0076), (.011, .0095), (.007, .0090), (.006, .0076))], "chrome_satin", COL, True)
        rows = [[Vector((x, s * (.692 - .055 * ease((1.55 - x) / .16)), z)) for z in np.linspace(.18, .640, 12)] for x in np.linspace(1.375, 1.760, 16)]
        loft(f"kick_panel_{nm}", rows, "plastic", COL, angle=50)
        # Tunnel ahead of the console
        rows = [[Vector((x, s * y, z)) for y, z in ((.0, .580), (.090, .578), (.118, .560), (.128, .500), (.142, .300), (.150, .180))] for x in np.linspace(1.375, 1.890, 10)]
        loft(f"tunnel_carpet_{nm}", rows, "carpet", COL, angle=60)
    rows = [[Vector((x, y, z)) for y in np.linspace(-.70, .70, 20)] for x, z in ((1.380, .56), (1.372, .70), (1.45, .815), (1.60, .835))]
    loft("bulkhead_front", rows, "black", COL)


# ---------------------------------------------------------------- doors
XD0, XD1, ZD0 = 1.700, 2.742, .312
gz = sorted(GLASS[:5])
belt = lambda x: float(np.interp(x, [p[0] for p in gz], [p[1] for p in gz])) - .0050
upper = lambda x: float(np.interp(x, (1.70, 1.80, 1.90, 2.00, 2.10, 2.25, 2.45, 2.742), (.600, .632, .664, .694, .717, .738, .750, .757)))  # suede insert, top edge
lower = lambda x: float(np.interp(x, (1.70, 1.80, 1.95, 2.20, 2.45, 2.742), (.548, .545, .543, .548, .556, .566)))
QUILT = [(2.175, .608), (2.735, .628), (2.735, .752), (2.255, .733), (2.195, .672)]
LINES = [(2.265 + .098 * k, 2.340 + .098 * k) for k in range(5)]  # diagonal seams: x at the foot and at the top


def bulge(x, z):
    """How far the trim stands out from the bare door."""
    a, b, c = lower(x), upper(x), belt(x)
    if z > b:
        t = (z - b) / (c - b)
        return .032 * math.sin(math.pi * min(1, .06 + t * .80)) ** .6 + .004
    if z > a:
        t = (z - a) / (b - a)
        h = .012 + .038 * (1 - t) ** 1.6
        if x > 2.17:
            for f, g in LINES:
                q = (z - .615) / .130
                if q > -.05:
                    h -= .0042 * math.exp(-((x - f - (g - f) * q) / .0050) ** 2)
        return h - .006 * math.exp(-((b - z) / .005) ** 2)
    d = a - z
    return .050 * min(1, (max(0, .050 - d) / .050)) ** .7 + .012 - .010 * ease((d - .08) / .10)


def door_y(x, z, h=0.):
    base = min(.748 - .010 * ease((z - .60) / .2), side_y(x, z) - .030)
    edge = max(0, min(1, (x - XD0) / .022, (XD1 - x) / .022))
    return base - bulge(x, z) * edge ** .5 - h


def doors():
    xs = np.linspace(XD0, XD1, 220)
    for s, nm in SIDES:
        P = lambda x, z, h=0., s=s: Vector((x, s * door_y(x, z, h), z))
        zed = lambda x, q: float(np.interp(q, (0, 1, 2, 3), (ZD0, lower(x), upper(x), belt(x))))
        for name, qs, mat in (("lower", np.concatenate([np.linspace(0, .75, 22), np.linspace(.78, 1, 16)]), "plastic"), ("insert", np.concatenate([np.linspace(1, 1.94, 46), np.linspace(1.95, 2, 8)]), "suede_door"), ("top", np.concatenate([np.linspace(2, 2.12, 10), np.linspace(2.15, 3, 26)]), "dash_skin")):
            loft(f"door_{name}_{nm}", [[P(x, zed(x, q)) for q in qs] for x in xs], mat, COL, angle=70)
        cap = [[P(x, belt(x)), Vector((x, s * (door_y(x, belt(x)) + .010), belt(x) + .006)), Vector((x, s * (side_y(x, belt(x) + .006) - .006), belt(x) + .006))] for x in np.linspace(XD0 + .11, XD1, 60)]
        loft(f"door_cap_{nm}", cap, "black_satin", COL, angle=70)
        stitch(f"door_stitch_quilt_{nm}", [P(*p, .0008) for p in resample(rounded(QUILT, [.030, .004, .004, .040, .05], 8), .006)], .0044, .0022, .00048, "thread")
        for k, (f, g) in enumerate(LINES):
            z1 = min(.744, upper((f + g) / 2) - .010)
            stitch(f"door_stitch_line_{nm}{k}", [P(f + (g - f) * (z - .615) / .130, z, .0010) for z in np.linspace(.6205, z1, 26)], .0044, .0022, .00048, "thread")
        for k, (x, dx) in enumerate(((XD0, -.012), (XD1, .010))):
            zs = np.linspace(ZD0, belt(x), 30)
            loft(f"door_edge_{nm}{k}", [[P(x, z) for z in zs], [Vector((x + dx, s * (side_y(x, z) - .016), z)) for z in zs]], "black_satin", COL)
        loft(f"door_foot_{nm}", [[P(x, ZD0) for x in xs[::4]], [Vector((x, s * (side_y(x, ZD0) - .018), ZD0 - .010)) for x in xs[::4]]], "black_satin", COL)
        fittings(nm, s, P)


def fittings(nm, s, P):
    # Speaker blister: a long oval in the padded roll
    o = [(1.950 + .072 * math.copysign(abs(a) ** .85, a), .742 + .0285 * math.copysign(abs(b) ** .85, b) * (1 - .20 * a)) for a, b in ring(64, 1)]
    raised(f"door_tweeter_{nm}", o, -.004, .0050, "soft_plastic", .0040, P)
    for i, (r, n) in enumerate(((.004, 6), (.0085, 12), (.013, 18))):
        for k in range(n):
            a = 2 * math.pi * k / n
            sheet(f"door_tweeter_hole_{nm}{i}{k}", [(1.972 + r * math.cos(a) + x * .0011, .742 + r * math.sin(a) + y * .0011) for x, y in ring(8, 1)], [], lambda x, z: P(x, z, .0053), "black", COL, .003)
    # Opener in a rounded recess, with the lock rocker ahead of it
    q = resample(rounded([(1.782, .578), (1.958, .585), (1.968, .612), (1.958, .640), (1.880, .646), (1.790, .626)], [.018, .016, .02, .016, .03, .018], 7), .005)
    loft(f"door_recess_{nm}", [[P(*p, h) for p in outset(q, g)] for g, h in ((.0050, .0002), (.0030, .0036), (.0008, .0034), (-.0020, -.002), (-.0050, -.007))], "black_satin", COL, True, angle=70)
    sheet(f"door_recess_floor_{nm}", outset(q, -.0045), [], lambda x, z: P(x, z, .0010), "trim", COL, .010)
    raised(f"door_lock_{nm}", box(1.797, .593, 1.828, .618, .004), -.001, .0070, "button", .002, P)
    text(f"door_lock_text_{nm}", "LOCK", lambda u, v: P(1.8125 - s * u, .6055 + v, .0074), .0042, "mark", COL)
    path = curve([P(1.862, .6330, .0060), P(1.862, .6160, .0110), P(1.872, .6010, .0140), P(1.905, .5960, .0150), P(1.945, .5975, .0130)], 7)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        e = Vector((0, s, 0))
        w = t.cross(e).normalized()
        g = .0065 + .0035 * (1 - i / (len(path) - 1))
        rows.append([p + w * g * a + e * .0032 * b for a, b in ring(20, 1)])
    loft(f"door_opener_{nm}", rows, "chrome_satin", COL, True, True, 60)
    # Curved pull with a bright ring at each end
    a, b = P(1.972, .6560, 0), P(2.128, .5820, 0)
    inn = Vector((0, -s, 0))
    path = curve([a + inn * .002, a + inn * .030 + Vector((.012, 0, -.004)), a.lerp(b, .5) + inn * .042 + Vector((-.012, 0, -.016)), b + inn * .030 + Vector((-.014, 0, -.002)), b + inn * .002], 10)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        e = (inn - t * inn.dot(t)).normalized()
        w = t.cross(e)
        g = 1 + .28 * abs(2 * i / (len(path) - 1) - 1) ** 2
        rows.append([p + w * .0135 * g * c + e * .0110 * g * d for c, d in ring(30, 1)])
    loft(f"door_pull_{nm}", rows, "soft_plastic", COL, True, True, 70)
    for k, c in enumerate((a, b)):
        d = (path[2] - path[0] if k == 0 else path[-3] - path[-1]).normalized()
        d = (d + inn).normalized()
        revolve(f"door_pull_ring_{nm}{k}", c + inn * .0015, d, [(.0195, -.006), (.0195, .0018), (.0182, .0034), (.0160, .0028), (.0150, -.002)], "chrome", COL, 44, 60)
    # Window switches and the ledge below; the driver has the mirror control as well
    raised(f"door_switch_plate_{nm}", box(1.868, .5475, 1.950 if s > 0 else 2.010, .5680, .004, 5), -.002, .0020, "black_satin", .0008, P)
    for k, x in enumerate((1.895,) if s > 0 else (1.895, 1.930, 1.975)):
        raised(f"door_switch_{nm}{k}", box(x - .012, .5505, x + .012, .5650, .003, 5), .001, .0060, "button", .002, P)
        raised(f"door_switch_mark_{nm}{k}", box(x - .004, .5570, x + .004, .5584, .0004, 3), .0056, .0063, "mark", .0001, P)
    # Pocket and speaker grille in the lower part
    g = rounded([(1.735, .345), (1.905, .335), (1.915, .440), (1.890, .490), (1.745, .500)], [.02, .03, .05, .04, .02], 8)
    raised(f"door_speaker_{nm}", g, -.001, .0050, "black_satin", .003, P)
    for i in range(13):
        for j in range(14):
            x, z = 1.752 + .0115 * j + .00575 * (i % 2), .352 + .0110 * i
            if x < 1.892 and z < .487:
                sheet(f"door_speaker_hole_{nm}{i}_{j}", [(x + a * .0026, z + b_ * .0026) for a, b_ in ring(6, 1)], [], lambda x, z: P(x, z, .0053), "black", COL, .006)
    p = rounded([(1.990, .368), (2.640, .380), (2.640, .468), (1.990, .456)], .014, 6)
    raised(f"door_pocket_{nm}", p, -.002, .0200, "plastic", .006, P)
    raised(f"door_pocket_dark_{nm}", rounded([(1.998, .459), (2.632, .471), (2.632, .478), (1.998, .466)], .003, 4), -.002, .0140, "black", .0005, P)


# ---------------------------------------------------------------- pillars and roof
SX, SY = [p[0] for p in SCREEN[4:9]], [p[1] for p in SCREEN[4:9]]
GT = [p for p in GLASS if p != GLASS[0]][::-1]
gtop = sorted([GLASS[0], *GLASS[7:]])  # front and upper edge of the side glass
gside = lambda x: float(np.interp(x, [p[0] for p in gtop], [p[1] for p in gtop]))
roof_y = lambda x: float(np.interp(x, (2.10, 2.40, 2.65, 2.85), (.492, .488, .480, .470)))


def pillars():
    for s, nm in SIDES:
        rows = []
        for t in np.linspace(0, 1.04, 52):  # from the dash up to the corner of the roof
            x = 1.716 + (2.100 - 1.716) * t
            y = float(np.interp(x, SX, SY)) - .006
            a = Vector((x, s * y, top_z(x, y) - .012))
            x2 = 1.812 + (2.147 - 1.812) * t
            z2 = gside(x2) - .005
            b = Vector((x2, s * (side_y(x2, z2) - .014), z2))
            m = (a + b) / 2 + Vector((.010, -s * .020, -.012))
            rows.append([a + Vector((0, s * .010, .006)), a, a.lerp(m, .55) + Vector((0, -s * .003, -.002)), m, m.lerp(b, .5) + Vector((.002, -s * .002, -.003)), b, b + Vector((0, s * .0125, 0))])
        loft(f"pillar_trim_{nm}", rows, "soft_plastic", COL, angle=80)
        rows = []
        for t in np.linspace(0, 1, 44):  # roof edge above the side window
            x = 2.147 + (2.765 - 2.147) * t
            xa = 2.100 + (2.800 - 2.100) * t
            z2 = gside(min(x, 2.655)) - .005 if x < 2.655 else 1.148
            b = Vector((x, s * (side_y(x, z2) - .014), z2))
            a = Vector((xa, s * (roof_y(xa) - .008), top_z(xa, roof_y(xa)) - .030 + .018 * (1 - ease(t / .08))))
            rows.append([a + Vector((0, 0, .012)), a, a.lerp(b, .5) + Vector((0, s * .010, .004)), b, b + Vector((0, s * .0125, 0))])
        loft(f"roof_edge_{nm}", rows, "headliner", COL, angle=80)
        # Rear quarter: from the door glass to the rear window, following the hardtop
        rear = [(p[0], top_z(*p) - .012) for p in REAR_GLASS[3:9]]
        poly = [(2.676, .900), (2.678, 1.006), (2.678, 1.090), (2.640, 1.139), (2.70, 1.175), (2.800, 1.165), *[p for p in rear if p[1] < 1.165], (3.150, .925), (2.90, .905)]
        sheet(f"quarter_trim_{nm}", poly, [], lambda x, z: Vector((x, s * (side_y(x, z) - .018), z)), "headliner", COL, .02)
        # Seat belt side of the bulkhead, below the window line
        sheet(f"quarter_lower_{nm}", [(2.735, .190), (2.735, .905), (2.960, .905), (2.960, .190)], [], lambda x, z: Vector((x, s * min(.715, side_y(x, min(z, .88)) - .030), z)), "plastic", COL, .03)
        latch = frame((2.165, s * .455, top_z(2.165, .455) - .036), (.15, -s * .3, -1))
        raised(f"roof_latch_{nm}", box(-.026, -.036, .026, .036, .008, 6), -.010, .010, "black_satin", .003, latch)
        raised(f"roof_latch_handle_{nm}", box(-.012, -.032, .012, .022, .006, 6), .008, .0190, "button", .004, latch)


def headliner():
    lay = lambda x, y, h=0.: Vector((x, y, top_z(x, y) - .026 - h))
    front = lambda y: float(np.interp(abs(y), (0, .224, .40, .508), (2.050, 2.070, 2.112, 2.128)))
    rows = [[lay(front(y) + .052 + (2.862 - front(y) - .052) * t, y) for y in np.linspace(-.488, .488, 41)] for t in np.linspace(0, 1, 34)]
    loft("headliner", rows, "headliner", COL, angle=70)
    # Frame of the windscreen, then the joint of the hardtop
    sec = ((-.018, .012), (-.014, .024), (.010, .034), (.036, .034), (.050, .026), (.056, .020))
    loft("header_trim", [[Vector((front(y) + dx, y, top_z(front(y) + dx, y) - h)) for dx, h in sec] for y in np.linspace(-.520, .520, 50)], "soft_plastic", COL, angle=70)
    loft("headliner_rear", [[Vector((2.862 + dx, y, top_z(2.862 + dx, y) - h)) for dx, h in ((0, .026), (-.006, .018), (-.014, .012))] for y in np.linspace(-.42, .42, 30)], "headliner", COL)
    v = lambda x, y, h=0.: Vector((x, y, top_z(x, y) - .036 - h))
    for s, nm in SIDES:
        o = rounded([(2.090, s * .070), (2.112, s * .400), (2.235, s * .415), (2.215, s * .085)], [.02, .03, .035, .03], 7)
        loft(f"visor_{nm}", [[v(*p, h) for p in outset(resample(o, .015), g)] for g, h in ((-.002, .002), (0, .008), (-.003, .0155), (-.010, .0175))], "headliner", COL, True, angle=70)
        sheet(f"visor_face_{nm}", outset(resample(o, .015), -.010), [], lambda x, y: v(x, y, .0175), "headliner", COL, .02)
        tube(f"visor_rod_{nm}", [v(2.112, s * .390, .010), v(2.114, s * .425, .008), v(2.114, s * .430, -.010)], .004, "black_satin", COL, 12)


def mirror():
    """Inner mirror hanging from the frame of the windscreen, with the map light above it."""
    a = Vector((2.066, 0, top_z(2.066, 0) - .034))
    c = Vector((2.066, 0, 1.128))
    slab("map_light_base", box(2.040, -.050, 2.100, .050, .010, 6), "z", a.z - .012, a.z + .010, "black_satin", COL, .003)
    for i, y in enumerate((-.026, .026)):
        raised(f"map_light_{i + 1}", [(p[0], p[1]) for p in box(2.052, y - .015, 2.090, y + .015, .004)], .0120, .0145, "door_light", .001, lambda x, y, h=0.: Vector((x, y, a.z - h)))
    tube("inner_mirror_arm", curve([a, Vector((2.070, 0, 1.170)), c], 6), .0070, "black_satin", COL, 16)
    lay = frame(c + Vector((.018, 0, -.006)), (.965, -.17, -.16))
    o = [(.110 * math.copysign(abs(p) ** .46, p), .0300 * math.copysign(abs(q) ** .55, q)) for p, q in ring(80, 1)]
    loft("inner_mirror_body", [[lay(u * k, v * k, h) for u, v in o] for k, h in ((.50, -.024), (.86, -.018), (.985, -.006), (1, .002), (.985, .0050), (.965, .0050))], "black_satin", COL, True, True, 60)
    sheet("inner_mirror_glass", [(u * .965, v * .955) for u, v in o], [], lambda u, v: lay(u, v, .0053), "mirror", COL, .02)
    raised("inner_mirror_tab", box(-.008, -.041, .008, -.028, .003), -.004, .003, "black_satin", .001, lay)


# ---------------------------------------------------------------- behind the seats
def bulkhead():
    """Rear wall with the lidded box in the middle, a shelf, and the two hoops with painted covers."""
    wall = lambda z: 2.818 + .040 * ease((z - .30) / .5)
    ys = np.linspace(-.715, .715, 80)
    loft("bulkhead_wall", [[Vector((wall(z), y, z)) for y in ys] for z in np.linspace(.185, .800, 20)] + [[Vector((x, y, z)) for y in ys] for x, z in ((2.862, .822), (2.876, .836), (2.900, .842))], "carpet", COL, angle=70)
    # Deck between the hoops and the rear window
    zd = lambda x, y: min(.846 + .010 * ease((x - 3.0) / .3), top_z(x, y) - .030)
    hw = lambda x: min(.700, side_y(x, .86) - .028)
    loft("rear_deck", [[Vector((x, k * hw(x), zd(x, k * hw(x)))) for k in np.linspace(-1, 1, 41)] for x in np.linspace(2.895, 3.395, 24)], "leather", COL, angle=70)
    loft("rear_deck_end", [[Vector((3.395, k * hw(3.395), z if z < 1 else top_z(3.395, k * hw(3.395)) - .012)) for k in np.linspace(-1, 1, 30)] for z in (.840, .880, 1.2)], "black_satin", COL)
    # Box between the seats: sloped lid with a lock, power socket below, padded top
    face = [(2.694, .5050), (2.700, .5250), (2.712, .5650), (2.716, .5700), (2.756, .7900), (2.768, .8180), (2.800, .8440), (2.900, .8560), (2.965, .8530), (2.985, .8300)]
    w = lambda z: .092 + .012 * ease((z - .52) / .25) + .070 * ease((z - .790) / .050)
    c = curve([Vector((a, b, 0)) for a, b in face], 5)
    rows = []
    high = 0
    for p in c:
        high = max(high, p.y)
        q = w(high)
        rows.append([Vector((p.x + dx, k * q, p.y - dz)) for k, dx, dz in ((-1.05, .20, .0), (-1.04, .020, .0), (-1.0, .006, .002), (-.95, .001, 0), (-.5, -.002, 0), (0, -.003, 0), (.5, -.002, 0), (.95, .001, 0), (1.0, .006, .002), (1.04, .020, .0), (1.05, .20, .0))])
    loft("rear_box", rows, "leather", COL, angle=70)
    n = Vector((-.981, 0, .178)).normalized()
    o = Vector((2.7340, 0, .6800))
    t = Vector((.178, 0, .981))
    F = lambda u, v, h=0.: o + Vector((0, u, 0)) + t * v + n * (h + .0030)
    lid = resample(rounded([(-.082, -.098), (.082, -.098), (.090, .100), (-.090, .100)], .012, 7), .008)
    loft("rear_box_lid_edge", [[F(*p, h) for p in outset(lid, g)] for g, h in ((.0010, -.003), (0, .0060), (-.0030, .0090))], "soft_plastic", COL, True, angle=60)
    sheet("rear_box_lid", outset(lid, -.0030), [], lambda u, v: F(u, v, .0090 + .0030 * (1 - (u / .09) ** 2)), "leather", COL, .010)
    raised("rear_box_latch_frame", box(-.0310, .0620, .0310, .0860, .004, 5), .008, .0145, "black_satin", .001, F)
    raised("rear_box_latch", box(-.0270, .0650, .0020, .0830, .003, 5), .013, .0172, "button", .002, F)
    raised("rear_box_lock", [(.0160 + x * .0062, .0740 + y * .0062) for x, y in ring(28, 1)], .013, .0170, "chrome_satin", .001, F)
    raised("rear_box_keyhole", box(.0153, .0705, .0167, .0775, .0004, 3), .0165, .0173, "black", .0001, F)
    S = lambda u, v, h=0.: Vector((2.7030, 0, .5400)) + Vector((0, u, 0)) + Vector((.27, 0, .96)) * v + Vector((-.96, 0, .27)) * (h + .003)
    loft("power_socket_ring", [[S(x * r, y * r, h) for x, y in ring(40, 1)] for r, h in ((.0165, -.002), (.0163, .0020), (.0145, .0030), (.0135, .0010))], "black_satin", COL, True, angle=50)
    loft("power_socket_cap", [[S(x * r, y * r, h) for x, y in ring(40, 1)] for r, h in ((.0135, 0), (.0130, .0060), (.0115, .0080), (.0001, .0078))], "button", COL, True, angle=50)
    hoops()


def hoops():
    """Roll hoops: dark lower legs, upper covers in body colour as on the CR, a mesh field inside, and the brace behind."""
    for s, nm in SIDES:
        y0 = s * .365
        half = [(.178, .845), (.176, .900), (.166, .975), (.146, 1.045), (.112, 1.092), (.060, 1.114), (0, 1.119)]
        c = curve([Vector((0, a, z)) for a, z in half], 8)
        line = c + [Vector((0, -p.y, p.z)) for p in c[::-1][1:]]
        ctr = Vector((0, 0, .930))
        for part, i0, i1, mat, g in (("cover", 9, len(line) - 9, "paint", 1.), ("leg_out", 0, 10, "soft_plastic", 1.03), ("leg_in", len(line) - 10, len(line), "soft_plastic", 1.03)):
            rows = []
            for i in range(i0, i1):
                p = line[i]
                d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
                n = Vector((0, d.z, -d.y))
                n = n if n.dot(p - ctr) > 0 else -n
                x = 2.858 + .12 * (p.z - .845)
                rows.append([Vector((x, y0, 0)) + p + Vector((1, 0, 0)) * .0420 * g * math.copysign(abs(a) ** .7, a) + n * (.0270 * g * math.copysign(abs(b) ** .8, b) - .024) for a, b in ring(36, 1)])
            loft(f"hoop_{part}_{nm}", rows, mat, COL, True, True, 60)
        inner = [(p.y * .74, .845 + (p.z - .845) * .82) for p in line]
        X = lambda z: 2.862 + .12 * (z - .845)
        sheet(f"hoop_panel_{nm}", [(a, z) for a, z in inner], [], lambda a, z: Vector((X(z) + .004, y0 + a, z)), "soft_plastic", COL, .02)
        for i in range(9):
            for j in range(9):
                a, z = -.040 + .010 * j + .005 * (i % 2), .905 + .0095 * i
                for k, dx in enumerate((-.0004,)):
                    sheet(f"hoop_hole_{nm}{i}{j}", [(a + p * .0030, z + q * .0030) for p, q in ring(6, 1)], [], lambda a, z: Vector((X(z) + .0030, y0 + a, z)), "black", COL, .008)
        tube(f"hoop_brace_{nm}", [(2.905, s * .300, .985), (3.080, s * .330, .862)], .0140, "black_satin", COL, 18)
    tube("hoop_crossbar", [(2.900, -.200, .930), (2.900, .200, .930)], .0150, "black_satin", COL, 20)


def sills():
    """Covers beside the seats, tread plates with the name, rubber seals round the door openings."""
    for s, nm in SIDES:
        rows = [[Vector((x, s * y, z)) for y, z in ((.640, .190), (.648, .282), (.660, .300), (.690, .304), (.735, .298), (.752, .284), (.756, .250))] for x in np.linspace(1.700, 2.750, 40)]
        loft(f"sill_cover_{nm}", rows, "soft_plastic", COL, True, True, 50)
        at = lambda u, v, h=0.: Vector((2.080 - s * u, s * .708 - s * v, .3030 - .010 * abs(v) + h))
        poly = rounded([(-.125, -.0190), (.125, -.0190), (.125, .0190), (-.125, .0190)], .004, 5)
        plaque(f"sill_plate_{nm}", poly, [], at, .0022, "sill_plate", COL, .02)
        from build import s2000_script
        s2000_script(f"sill_name_{nm}", lambda u, v, h=0.: at(-.020 + u, v, .0023 + h), .0150, "wheel_black", COL, .0003)
        text(f"sill_maker_{nm}", "HONDA", lambda u, v: at(.098 + u, v, .0024), .0050, "wheel_black", COL)
        path = [Vector((x, s * (side_y(x, z) - .050), z)) for x, z in resample(rounded([(1.690, .845), (1.668, .560), (1.700, .300), (2.640, .310), (2.735, .480), (2.768, .720), (2.770, .905)], [.02, .1, .05, .05, .1, .1, .02], 6), .03)]
        k = max(range(len(path)), key=lambda i: (path[i] - path[i - 1]).length if i else 0)
        tube(f"door_seal_{nm}", [p for p in path if p.z < .84], .0065, "rubber", COL, 10)


def lining():
    floor()
    doors()
    pillars()
    headliner()
    mirror()
    bulkhead()
    sills()
