"""Cabin lining: roof, pillars, carpets, pedals, sills and the compartment behind the seats."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from seats import stitches

COL = "Interior"
GLASS_TOP = np.array([(1.765, .888), (1.92, .995), (2.13, 1.108), (2.36, 1.172), (2.55, 1.180), (2.765, 1.158), (2.96, 1.122), (3.17, 1.068), (3.33, 1.012), (3.405, .972)])
glass_top = lambda x: float(np.interp(x, *GLASS_TOP.T))
roof_in = lambda x, y, h=.032: Vector((x, y, top_z(x, y) - h))


def lining():
    headliner()
    pillars()
    overhead()
    front_floor()
    pedals()
    rear_compartment()
    for s, nm in SIDES:
        sill(s, nm)


def strip(name, a, b, mat, depth=.020, n=9):
    """Padded strip on the inside of the body between two lines."""
    rows = [[lift(p.lerp(q, t), -.004 - depth * math.sin(math.pi * t) ** .5) for t in np.linspace(0, 1, n)] for p, q in zip(a, b)]
    return loft(name, rows, mat, COL, angle=70)


def box(name, c, up, right, w, h, t, mat, bev=.002):
    """Plate with its own axes; c is the middle of the back."""
    up, right = Vector(up).normalized(), Vector(right).normalized()
    n = right.cross(up)
    n = n if n.x > 0 else -n
    o = rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], min(w, h) * .16, 4)
    k = len(o)
    v = [Vector(c) + right * a + up * b + n * d for d in (0, t) for a, b in o]
    return bevel(add(name, v, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], mat, COL, 30), bev)


# ---------------------------------------------------------------- roof
def headliner():
    rows = []
    for t in np.linspace(0, 1, 36):
        row = []
        for w in np.linspace(-1, 1, 49):
            x = 2.036 + .040 * w * w
            x += (2.938 - x) * t
            z = glass_top(x) + .003
            e = math.atan2(z - .85, side_y(x, z))
            a = e + (math.pi - 2 * e) * (1 - w) / 2
            d = Vector((0, math.cos(a), math.sin(a)))
            p = surf((x, 0, .85), d)
            edge = min(1, (1 - abs(w)) / .10, t / .05, (1 - t) / .05)
            row.append(p - d * (.006 + .022 * (1 - (1 - edge) ** 2) ** .5))
        rows.append(row)
    loft("headliner", rows, "alcantara", COL, angle=80)


def pillars():
    for s, nm in SIDES:
        P = lambda x, z: Vector((x, s * side_y(x, z), z))
        T = lambda x, y: Vector((x, s * y, top_z(x, y)))
        strip(f"pillar_a_{nm}", curve([T(1.660, .684), T(1.750, .655), T(1.900, .600), T(2.075, .524)], 8), curve([P(1.772, .886), P(1.850, .944), P(1.960, 1.015), P(2.090, 1.086)], 8), "alcantara", .024)
        strip(f"pillar_b_{nm}", curve([P(2.812, .905), P(2.780, 1.060), P(2.755, 1.168)], 8), curve([P(2.876, .915), P(2.842, 1.050), P(2.812, 1.160)], 8), "alcantara", .022)
        xs = np.linspace(2.925, 3.440, 26)
        strip(f"pillar_c_{nm}", [P(x, glass_top(x) + .002) for x in xs], [T(x, float(np.interp(x, [2.94, 3.02, 3.44], [.44, .475, .425]))) for x in xs], "alcantara", .026)


def overhead():
    # Console with reading lamps and buttons
    pad = lambda name, poly, h, t, mat, bev=.004: bevel(solidify(patch(name, poly, lambda x, y: roof_in(x, y, h), mat, COL, .03), t, 0), bev)
    pad("roof_console", rounded([(2.085, -.105), (2.085, .105), (2.270, .085), (2.270, -.085)], .022), .038, .022, "black_satin", .006)
    for s, nm in SIDES:
        pad(f"roof_lamp_{nm}", rounded([(2.175, s * .030), (2.175, s * .072), (2.240, s * .066), (2.240, s * .030)], .008), .0495, .003, "light_clear", .001)
        for i in range(3):
            pad(f"roof_button_{nm}{i + 1}", rounded([(2.112, s * (.006 + i * .028)), (2.112, s * (.030 + i * .028)), (2.150, s * (.030 + i * .028)), (2.150, s * (.006 + i * .028))], .003), .0495, .003, "trim", .001)
        # Sun visor on its rod, with the clip near the mirror
        pad(f"sun_visor_{nm}", rounded([(2.078, s * .130), (2.092, s * .455), (2.232, s * .440), (2.232, s * .130)], .024), .046, .014, "alcantara", .005)
        tube(f"sun_visor_rod_{nm}", [roof_in(2.082 + .014 * (y / .47) ** 2, s * y, .046) for y in np.linspace(.112, .470, 9)], .0042, "black_satin", COL, 10)
        pad(f"sun_visor_flap_{nm}", rounded([(2.120, s * .215), (2.124, s * .365), (2.205, s * .362), (2.205, s * .215)], .010), .0538, .002, "leather", .0008)
    text("roof_console_text", "PASSENGER AIR BAG OFF", lambda u, v: roof_in(2.100 - v, u, .0500), .0045, "letters", COL)
    # Mirror with a dark frame on a foot that hides the sensors
    slab("cabin_mirror", rounded([(1.118, -.118), (1.114, .118), (1.176, .112), (1.180, -.112)], .024), "x", 2.058, 2.096, "black_satin", COL, .013)
    slab("cabin_mirror_glass", rounded([(1.123, -.112), (1.119, .112), (1.171, .107), (1.175, -.107)], .021), "x", 2.0955, 2.0968, "mirror", COL, .0003)
    tube("cabin_mirror_stem", [(2.066, 0, 1.150), (2.040, 0, 1.158), (2.010, 0, top_z(2.010, 0) - .012)], .009, "black_satin", COL, 14)
    foot = rounded([(1.930, -.030), (1.930, .030), (2.040, .044), (2.040, -.044)], .012)
    bevel(solidify(patch("cabin_mirror_foot", foot, lambda x, y: roof_in(x, y, .016), "black_satin", COL, .03), .018, 0), .005)


# ---------------------------------------------------------------- front floor
def front_floor():
    fz = lambda x: float(np.interp(x, [1.27, 1.33, 1.40, 1.47, 1.56, 1.66, 2.64], [.600, .470, .360, .285, .236, .224, .224]))
    xs = np.concatenate([np.linspace(1.27, 1.70, 22), np.linspace(1.75, 2.64, 10)])
    for s, nm in SIDES:
        ys = np.concatenate([[.118, .128, .140], np.linspace(.17, .62, 8), [.645, .660, .668]])
        lip = np.interp(ys, [.118, .128, .140, .17, .62, .645, .660, .668], [.150, .045, .012, 0, 0, .012, .040, .095])
        loft(f"carpet_front_{nm}", [[(x, s * y, fz(x) + h) for y, h in zip(ys, lip)] for x in xs], "carpet", COL, angle=70)
        loft(f"kick_panel_{nm}", [[(x, s * (.664 + .035 * t * t), fz(x) + .06 + (.70 - fz(x) - .06) * t) for t in np.linspace(0, 1, 7)] for x in np.linspace(1.27, 1.80, 14)], "leather", COL, angle=70)
        # Mat with a bound edge, fasteners and a badge
        o = rounded([(1.590, s * .170), (1.560, s * .400), (1.590, s * .625), (2.220, s * .625), (2.220, s * .170)], [.05, .2, .05, .04, .04])
        patch(f"floor_mat_{nm}", o, lambda x, y: (x, y, fz(x) + .0055), "carpet", COL, .05)
        tube(f"floor_mat_edge_{nm}", [(x, y, fz(x) + .0045) for x, y in o], .0040, "leather", COL, 8, True)
        c = s * .398
        slab(f"floor_mat_badge_{nm}", rounded([(1.945, c - .062), (1.945, c + .062), (1.975, c + .062), (1.975, c - .062)], .006), "z", .2285, .2312, "leather", COL, .0008)
        lettering(f"floor_mat_text_{nm}", "PORSCHE", lambda u, v: (1.965 - v, c + u, .2318), .0105, .0110, .0019, "chrome_satin", COL, .5)
        for i, y in enumerate((.215, .580)):
            revolve(f"floor_mat_clip_{nm}{i + 1}", (2.165, s * y, .2285), (0, 0, 1), [(.0150, 0), (.0145, .0030), (.0105, .0042), (.0095, .0030)], "black_satin", COL, 28)


def pedals():
    lean = Vector((-.40, 0, 1))
    for name, c, w, h, bars in (("accelerator", (1.528, -.213, .345), .050, .205, 4), ("clutch", (1.552, -.447, .385), .072, .064, 3), ("footrest", (1.520, -.560, .350), .082, .215, 6)):
        up = lean.normalized()
        n = Vector((0, 1, 0)).cross(up)
        n = n if n.x > 0 else -n
        box(f"pedal_{name}", c, up, (0, 1, 0), w, h, .006, "chrome_satin")
        for i in range(bars):
            y = (i - (bars - 1) / 2) * (w * .86 / bars)
            box(f"pedal_{name}_bar{i + 1}", Vector(c) + Vector((0, y, 0)) + n * .005, up, (0, 1, 0), w * .86 / bars * .62, h * .90, .0032, "rubber", .0008)
        tube(f"pedal_{name}_hinge", [Vector(c) - up * h / 2 + Vector((0, d * w / 2, 0)) for d in (-1, 1)], .006, "black_satin", COL, 12)
    c, up = Vector((1.560, -.335, .385)), Vector((-.30, 0, 1)).normalized()
    n = Vector((0, 1, 0)).cross(up)
    n = n if n.x > 0 else -n
    box("pedal_brake", c, up, (0, 1, 0), .092, .064, .006, "chrome_satin")
    box("pedal_brake_pad", c + n * .005, up, (0, 1, 0), .080, .052, .003, "rubber", .001)
    for i in range(4):
        box(f"pedal_brake_rib{i + 1}", c + n * .0075 + up * (i - 1.5) * .0118, up, (0, 1, 0), .070, .0045, .0022, "rubber", .0006)
    for name, c in (("brake", c), ("clutch", Vector((1.552, -.447, .385)))):
        tube(f"pedal_{name}_arm", curve([c + up * .01, c + Vector((-.035, 0, .06)), c + Vector((-.060, 0, .16)), c + Vector((-.070, 0, .26))], 5), .009, "black_satin", COL, 12)


# ---------------------------------------------------------------- sills
def sill(s, nm):
    sec = [(.662, .226), (.668, .295), (.684, .322), (.705, .3315), (.770, .3295), (.790, .318), (.800, .290)]
    loft(f"sill_{nm}", [[(x, s * y, z) for y, z in sec] for x in np.linspace(1.72, 2.84, 12)], "black_satin", COL, angle=40)
    o = rounded([(1.930, .708), (1.930, .766), (2.660, .766), (2.660, .708)], .012)
    lay = lambda x, y, h=0.: Vector((x, s * y, float(np.interp(y, [.705, .770], [.3315, .3295])) + h))
    uv_box(bevel(solidify(patch(f"sill_plate_{nm}", o, lambda x, y: lay(x, y, .0022), "dark_metal", COL, .06), .002, 0), .0006), .008)
    tube(f"sill_plate_edge_{nm}", [lay(x, y, .0024) for x, y in o], .0014, "chrome_satin", COL, 6, True)
    logo(f"sill_logo_{nm}", lambda u, v, h: lay(2.295 - s * (u - .068), .752 - v, .0034 + h), .031, .032, "chrome_satin", COL, .0003)
    stitches(f"sill_stitch_{nm}", [(x, s * .6665, .290) for x in np.linspace(1.80, 2.80, 120)])


# ---------------------------------------------------------------- behind the seats
def rear_compartment():
    prof = [(2.62, .224), (2.82, .226), (2.875, .250), (2.920, .325), (2.960, .362), (3.010, .368), (3.055, .372), (3.085, .400), (3.105, .470), (3.120, .550), (3.128, .588),
            (3.122, .604), (3.126, .622), (3.142, .634), (3.162, .632), (3.174, .620), (3.180, .630), (3.183, .735), (3.187, .852), (3.200, .870), (3.230, .876), (3.360, .898), (3.488, .920), (3.500, .930)]
    wall = lambda x: float(np.interp(x, [2.98, 3.075], [.655, .512]))
    top = lambda x: float(np.interp(x, [2.90, 3.19, 3.50], [.800, .892, .936]))
    q = np.concatenate([np.linspace(0, .10, 5), np.linspace(.10, .185, 9)[1:], np.linspace(.185, .93, 10)[1:], [.965, .985, 1.]])
    q = np.concatenate([-q[:0:-1], q])

    def pt(i, t):
        x, z = prof[i]
        y = t * wall(x)
        if x < 3.09 and i < 9:  # tunnel between the two wells
            z += max(0, .492 - z) * math.exp(-(abs(y) / .128) ** 7)
        return Vector((x, y, z + .030 * max(0, (abs(t) - .93) / .07) ** 2 * (i < 19)))
    loft("carpet_rear", [[pt(i, t) for t in q] for i in range(len(prof))], "carpet", COL, angle=50)
    loft("carpet_rear_wall", [[(3.500, y, .930 + max(0, top_z(3.500, y) - .030 - .930) * k) for y in np.linspace(-.512, .512, 25)] for k in (0, .5, 1)], "carpet", COL, angle=50)
    for d in (.0, .0065):  # seams on the step and along the roll
        stitches(f"carpet_rear_stitch{int(d * 1e4)}", [(3.1822 + .0008, y, .700 + d) for y in np.linspace(-.48, .48, 140)], .0013, "piping")
    for s, nm in SIDES:
        loft(f"carpet_rear_side_{nm}", [[(prof[i][0], s * wall(prof[i][0]), pt(i, 1).z + (top(prof[i][0]) - pt(i, 1).z) * k) for k in np.linspace(0, 1, 5)] for i in range(2, len(prof))], "carpet", COL, angle=60)
        # Leather panel below the quarter window, rolls over a soft edge towards the carpet
        rows = []
        for x in np.linspace(2.845, 3.500, 34):
            z0 = float(np.interp(x, [2.86, 3.20, 3.40], [.918, .930, .940]))
            y0, y1 = side_y(x, z0), wall(x)
            row = [(y0 - .008, z0)]
            row += [(y0 - .012 - (y0 - .012 - y1) * k ** 1.7, z0 - .008 - (z0 - .008 - top(x)) * k ** .62) for k in np.linspace(.06, 1, 11)]
            row += [(y1 - .004, top(x) - .008), (y1 - .001, top(x) - .016)]
            rows.append([(x, s * y, z) for y, z in row])
        loft(f"quarter_panel_{nm}", rows, "leather", COL, angle=60)
        for d in (4, 5):
            stitches(f"quarter_stitch_{nm}{d}", [Vector(r[d]) + Vector((0, -s * .0008, .0008)) for r in rows[3:31]])
        rows = []
        for z in np.linspace(.224, .925, 18):  # lower pillar trim beside the seat, carries the belt
            y = side_y(2.83, max(z, .30))
            e = .674 + .05 * max(0, (z - .74) / .18) ** 2
            rows.append([(2.800, s * (y - .020), z), (2.822, s * (y - .040), z), (2.838, s * (e + .034), z), (2.850, s * (e + .010), z), (2.868, s * e, z), (2.900, s * min(e, .664 if z < .78 else e), z)])
        loft(f"pillar_b_lower_{nm}", rows, "leather", COL, angle=60)
        revolve(f"pillar_b_button_{nm}", (2.885, s * .662, .640), (0, -s, 0), [(.0135, 0), (.0130, .0030), (.0100, .0040), (.0040, .0040)], "black_satin", COL, 28)
        # Lashing eyes on the shelf
        revolve(f"shelf_eye_{nm}", (3.255, s * .300, .8815), (0, 0, 1), [(.0170, 0), (.0165, .0030), (.0120, .0042), (.0100, .0010)], "black_satin", COL, 28)
