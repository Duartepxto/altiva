"""Rear wing with its swan necks, sills, flat floor, wheel housings, side intakes and the vanes behind the front wheels."""
import body
from kit import *  # noqa: F403
from parts import *  # noqa: F403

WING = [(3.5860, 1.1400), (3.5550, 1.1270), (3.5000, 1.1110), (3.4200, 1.1020), (3.3500, 1.1035), (3.3000, 1.1030), (3.2700, 1.0980), (3.2550, 1.0900), (3.2495, 1.0780), (3.2510, 1.0660), (3.2620, 1.0540), (3.2850, 1.0445), (3.3300, 1.0375), (3.3900, 1.0360), (3.4500, 1.0430), (3.5100, 1.0650), (3.5550, 1.0940), (3.5855, 1.1300)]
END = [(3.5880, 1.1320), (3.4710, 1.1500), (3.3700, 1.1562), (3.3100, 1.1570), (3.2730, 1.1535), (3.2470, 1.1400), (3.2340, 1.1150), (3.2310, 1.0820), (3.2350, 1.0420), (3.2480, 1.0080), (3.2720, .9810), (3.3080, .9620), (3.3710, .9520), (3.4330, .9600), (3.4840, .9850), (3.5290, 1.0170), (3.5760, 1.0620)]
NECK = [(3.100, .780), (3.106, .950), (3.114, 1.050), (3.130, 1.105), (3.165, 1.150), (3.215, 1.1710), (3.275, 1.1700), (3.325, 1.1500), (3.352, 1.1230), (3.3600, 1.1035), (3.2900, 1.1035), (3.2840, 1.1150), (3.2620, 1.1270), (3.2300, 1.1270), (3.2040, 1.1100), (3.1920, 1.0800), (3.1880, 1.0400), (3.1950, .9500), (3.2120, .780)]
SILL_Y = ((.44, .50, .59, .97, 1.38, 1.70, 2.03, 2.20, 2.298), (.800, .818, .842, .893, .943, .985, 1.018, 1.012, .996))


def wing():
    prof = rounded(WING, [.0008, .1, .1, .1, .1, .1, .02, .01, .01, .01, .02, .03, .1, .1, .1, .1, .1, .0008], 5)
    loft("wing", [[(x, y, z) for x, z in prof] for y in np.linspace(-.9085, .9085, 41)], "carbon", "Wing", True, True, 40)
    o = bpy.data.objects["wing"]
    co = [v.co.copy() for v in o.data.vertices]
    uv_set(o, lambda i: (co[i].x / .0145, co[i].y / .0145))
    slab("wing_gurney", [(3.5830, 1.1330), (3.5868, 1.1335), (3.5858, 1.1490), (3.5828, 1.1490)], "y", -.9085, .9085, "carbon_matt", "Wing", .0005)
    end = resample(smooth_line(END, 8) + [END[0]], .007)[:-1]
    neck = resample(smooth_line(NECK[:10], 6) + smooth_line(NECK[10:], 6), .007)
    for s, nm in SIDES:
        slab(f"wing_endplate_{nm}", end, "y", *sorted((s * .9085, s * .9130)), "carbon", "Wing", .0012)
        for i, x in enumerate((3.322, 3.450)):
            screw(f"wing_end_screw{i + 1}_{nm}", (x, s * .9130, 1.0665), (0, s, 0), .0070)
        slab(f"wing_neck_{nm}", neck, "y", *sorted((s * .3740, s * .3860)), "alu_dark", "Wing", .0012)
        for t, a, b in (("in", .3728, .3740), ("out", .3860, .3872)):
            slab(f"wing_neck_skin_{t}_{nm}", outset(neck, -.0016), "y", *sorted((s * a, s * b)), "carbon", "Wing", 0)
        # Saddle that bolts the neck to the top of the wing
        slab(f"wing_saddle_{nm}", rounded([(3.276, 1.1030), (3.352, 1.1030), (3.352, 1.1075), (3.330, 1.1100), (3.318, 1.1290), (3.302, 1.1290), (3.292, 1.1100), (3.276, 1.1085)], .003, 4), "y", *sorted((s * .3600, s * .3720)), "alu", "Wing", .0010)
        for i, x in enumerate((3.284, 3.343)):
            screw(f"wing_saddle_screw{i + 1}_{nm}", (x, s * .3660, 1.1090), (0, 0, 1), .0055)
        screw(f"wing_saddle_bolt_{nm}", (3.310, s * .3600, 1.1190), (0, -s, 0), .0060)
        # Foot in the deck
        foot = rounded([(3.082, .3600), (3.230, .3600), (3.230, .4000), (3.082, .4000)], .006, 4)
        shells_top = lambda a, b, h=0., s=s: on_top(a, s * b) + Vector((0, 0, h))
        plate(f"wing_foot_{nm}", foot, lambda a, b, h: shells_top(a, b, h - .0005), .0020, "black_satin", "Wing", .0006, .015)


def sills():
    top = lambda x: float(np.interp(x, *zip(*body.SILL_TOP)))
    out = lambda x: glide(x, *SILL_Y)
    rows = []
    for x in np.linspace(.440, 2.298, 90):
        zt = top(x) + .002
        a = Vector((x, side_y(x, max(zt, .16)), zt))
        b = Vector((x, out(x), .0580))
        t_ = ease((x - 1.2) / .8)  # towards the rear the skirt sweeps out into a shelf
        sec = [a + Vector((0, -.012, .010)), a + Vector((0, .0012, .0015)), a + Vector((0, .0022, -.0010))]
        for k in (.15, .3, .45, .6, .75, .88):
            y = a.y + (b.y - a.y) * (k ** (1 + 1.1 * t_))
            z = a.z + (b.z + .010 - a.z) * (k ** (1 - .25 * t_))
            sec.append(Vector((x, y - .010 * math.sin(math.pi * k) * (1 - t_), z)))
        sec += [b + Vector((0, 0, .0065)), b + Vector((0, .0016, .0035)), b + Vector((0, .0010, 0)), b + Vector((0, -.012, -.0010)), Vector((x, .780, .0565))]
        rows.append(sec)
    both("sill", *skin(rows, False), "carbon", "Aero", 40)
    both("sill_end", *skin([rows[-1], [p + Vector((0, -.004, 0)) for p in rows[-1]]], False), "carbon", "Aero", 40)
    both("sill_cap", rows[-1], [tuple(range(len(rows[-1])))], "carbon_matt", "Aero")
    both("sill_cap_front", rows[0], [tuple(range(len(rows[0])))], "carbon_matt", "Aero")
    for i, x in enumerate(np.linspace(.62, 2.18, 7)):
        r = rows[int((x - .44) / (2.298 - .44) * 89)]
        p, q = r[4], r[6]
        n = (q - p).cross(Vector((1, 0, 0)))
        n = n if n.y > 0 else -n
        for s, nm in SIDES:
            screw(f"sill_screw{i + 1}_{nm}", side_of(p.lerp(q, .5), s), side_of(n, s), .0050)
    # Flat floor
    plan = sym(rounded([(-.32, 0), (-.32, .800), (.44, .800), (2.298, .800), (2.298, .720), (3.09, .720), (3.09, 0)], [0, .02, 0, 0, 0, 0, 0], 3))
    slab("floor", plan, "z", .0560, .0640, "carbon_matt", "Aero", .001)


def vanes():
    """Blade behind the front wheel: it belongs to the wing, but its inner face and the vent beside it are black."""
    rows = []
    for z in np.linspace(.175, .640, 24):
        x0 = ramp(z, (.175, .274, .379, .495, .655), (.448, .441, .425, .402, .352))
        rows.append([Vector((x0 + a, y, z)) for a, y in ((.002, .995), (.004, .955), (.040, .905), (.0905, .880))])
    both("wing_blade_inside", *skin(rows, False), "bodyblack", "Aero", 50)
    both("wing_vent", *skin([[Vector((x, .800 + .02 * t, z)) for x, t in ((.36, 0), (.500, 1))] for z in (.10, .72)], False), "black", "Aero")
    bottom = rounded([(.443, .990), (.4925, .960), (.4925, .860), (.470, .860), (.443, .900)], .004, 3)
    for s, nm in SIDES:
        slab(f"wing_blade_foot_{nm}", [(x, s * y) for x, y in bottom], "z", .172, .176, "bodyblack", "Aero", .0008)


def housings():
    """Black tubs around the wheels, closed towards the car."""
    for tag, cx, cz, r, y0, y1, a0, a1 in (("front", 0., .34, .398, .600, .985, -12, 197), ("rear", 2.660, .355, .400, .560, .965, -20, 200)):
        ang = np.radians(np.linspace(a0, a1, 48))
        ring_ = [(cx - r * math.cos(t), cz + r * math.sin(t)) for t in ang]
        clamp = lambda x, z, y: min(y, max(.60, side_y(x, min(z, .70)) - .012)) if surf((x, 3, min(z, .70)), (0, -1, 0)) else y
        rows = [[Vector((x, y0 + (clamp(x, z, y1) - y0) * k, min(z, top_z(x, .9 if tag == "front" else .85) - .03))) for x, z in ring_] for k in np.linspace(0, 1, 8)]
        both(f"housing_{tag}", *skin(rows, False), "inner", "Aero", 60)
        wall = [Vector((x, y0, z)) for x, z in ring_]
        both(f"housing_{tag}_wall", wall, [tuple(range(len(wall)))], "black", "Aero")


def curve2(q, n=8):
    return [(p.x, p.y) for p in curve([(*p, 0) for p in q], n)]


def on_haunch(x, z):
    return Vector((x, side_y(x, z), z))


def duct(shells):
    shells[2].use()
    lip = [on_haunch(x, z) for x, z in curve2(body.LIP)]
    shells[0].use()
    inner = [Vector((p.x, side_y(p.x, p.z), p.z)) for p in lip]
    # Rolled edge of the haunch, then the outer wall of the duct
    rows = []
    for a, b in zip(lip, inner):
        w = max(.004, a.y - b.y)
        rows.append([a + Vector((.0004, 0, 0)), a + Vector((-.0030, -.0014, 0)), a + Vector((-.0044, -.0050, 0)), a + Vector((-.0020, -.0090, .0010)), a + Vector((.030, -.012, .003)), a + Vector((.110, -.020 - w * .12, .004)), a + Vector((.24, -.050 - w * .30, -.004))])
    shells[2].use()

    def inside(p, gap=.010):
        c = lift(p, 0)
        n = (lift(p, .01) - c).normalized()
        return p if (p - c).dot(n) < -gap else c - n * gap
    rows = [r[:4] + [inside(p) for p in r[4:]] for r in rows]
    both("intake_lip", *skin([r[:5] for r in rows], False), "paint", "Aero", 60)
    both("intake_duct_outer", *skin([r[4:] for r in rows], False), "inner", "Aero", 60)
    rows = [[b + Vector((-.002, -.0005, 0)), b + Vector((.03, -.004, 0)), b + Vector((.11, -.022, 0)), b + Vector((.25, -.075, 0))] for b in inner]
    both("intake_duct_inner", *skin(rows, False), "inner", "Aero", 60)
    # Core of the intercooler
    wide = lambda z: min(.955, side_y(2.13, z) - .022)
    v, f = [], []
    for z in np.arange(.60, .84, .0052):
        n = len(v)
        x = 2.075
        v += [Vector((x, .66, z)), Vector((x + .02, wide(z), z)), Vector((x + .03, wide(z), z + .0014)), Vector((x + .01, .66, z + .0014))]
        f.append((n, n + 1, n + 2, n + 3))
    both("intercooler", v, f, "alu_dark", "Aero")
    both("intercooler_back", [Vector(p) for p in ((2.095, .64, .57), *((2.115, wide(z), z) for z in np.linspace(.57, .845, 12)), (2.095, .64, .845))], [tuple(range(14))], "black", "Aero")
    both("intake_floor", *skin([[lip[-1] + Vector((dx, 0, -.002)), inner[-1] + Vector((dx, -.02, -.002))] for dx in (-.004, .10, .25)], False), "inner", "Aero")
    both("intake_roof", *skin([[lip[0] + Vector((dx, 0, .001)), Vector((lip[0].x + dx, inner[0].y - .05, lip[0].z + .002))] for dx in (-.004, .10, .25)], False), "inner", "Aero")


def build(shells):
    shells[2].use()
    wing()
    shells[0].use()
    sills()
    shells[1].use()
    vanes()
    housings()
    duct(shells)
