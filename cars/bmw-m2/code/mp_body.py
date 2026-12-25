"""Outside parts of the BMW M Performance range for the M2, as in BMW's own album of the white car (press release T0405004EN).

Parts keep the object name they have on the M2 where they replace one, so the cars can trade them. Shapes measured in the
photographs through the cameras in measures/mp_cams.json; coordinates are those of the M2 body."""
import bpy
import numpy as np
from mathutils import Vector

import nose
import tail
from badges import M_FORM, performance
from cs_body import recolour, remove, weave
from kit import *  # noqa: F403
from shape import *  # noqa: F403


def install():
    nose.splitter, nose.duct_blades = splitter, duct_blades
    tail.diffuser = diffuser


def carbon(objs, mat=None):
    for o in objs if isinstance(objs, (list, tuple)) else [objs]:
        if mat:
            o.data.materials[0] = MATS[mat]
        weave(o)


def paint_faces(o, mat, test):
    """Gives the faces whose centre passes the test another material."""
    if MATS[mat].name not in [m.name for m in o.data.materials]:
        o.data.materials.append(MATS[mat])
    k = [m.name for m in o.data.materials].index(MATS[mat].name)
    for f in o.data.polygons:
        if test(f.center + o.location):
            f.material_index = k


def shell(name, poly, lay, t, back=.012, step=.010, mat="carbon"):
    """Carbon panel on both sides: outline on a surface, rounded edge of thickness t that runs back to the body."""
    q = resample(poly, step * .6)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:
        q = q[::-1]
    carbon(both(f"{name}_edge", *skin([[lay(*p, h) for p in outset(q, g)] for g, h in ((0, -back), (0, t * .55), (-t * .18, t * .86), (-t * .5, t))]), mat, "Aero", 60))
    pair_sheet(name, outset(q, -t * .5), [], lambda a, b: lay(a, b, t), mat, "Aero", step)
    carbon([bpy.data.objects[f"{name}_{nm}"] for _, nm in SIDES])


# ---------------------------------------------------------------- nose
TOP_LIP = lambda y: float(np.interp(y, (0, .15, .35, .512, .60, .75), (.166, .171, .181, .1925, .1925, .1920)))
LOW_LIP = lambda y: float(np.interp(y, (0, .15, .35, .512, .60, .75), (.139, .1475, .158, .1640, .1620, .1590)))


def splitter():
    """Carbon lip in three pieces: a slim blade under the mouth, and one under each intake that rises as a panel in front of the wheel."""
    rows = []
    for y in np.linspace(0, .5120, 48):
        x, a, b = on_front(y, .200).x, TOP_LIP(y), LOW_LIP(y)
        n = Vector((-1, .60 * ease(y / .6), 0)).normalized()
        q = lambda d, z: Vector((x, y, z)) + n * d
        rows.append([q(-.040, a + .0010), q(.0015, a), q(.0045, a - .0012), q(.0065, a - .0040), q(.0080, b + .0060), q(.0070, b + .0022), q(.0035, b), q(-.040, b - .0010), q(-.090, b + .0030)])
    carbon(loft("front_splitter", [[side_of(p, -1) for p in r] for r in rows[::-1][:-1]] + rows, "carbon", "Aero", False, False, 32))
    band_ = []
    for y in np.linspace(-.486, .486, 60):  # gloss black between the lip and the mouth
        x = on_front(abs(y), .200).x
        band_.append([Vector((x + .004, y, .2110)), Vector((x - .0010, y, .2085)), Vector((x - .0018, y, .2050)), Vector((x - .0014, y, .164))])
    loft("front_splitter_band", band_, "trim", "Aero", False, False, 40)
    # Side piece: under the intake, round the corner, along the flank
    plan = [Vector((on_front(y, .200).x, y)) for y in np.linspace(.5150, .76, 22)] + [Vector((x, side_y(x, .205))) for x in np.linspace(.212, .424, 18)]
    path = rounded_path(plan, .02, .008)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 2, len(path) - 1)] - path[max(i - 2, 0)]).normalized()
        n = Vector((-t.y, t.x, 0))
        n = n if n.dot(Vector((-1, .6, 0))) > 0 else -n
        w = ease((p.x - .10) / .14)  # the lip grows towards the corner
        a, b = TOP_LIP(p.y) + .004 * w, LOW_LIP(p.y) + .007 * w
        q = lambda d, z: Vector((p.x, p.y, z)) + n * d
        d = .0065 + .0160 * w
        rows.append([q(-.030, a + .0010), q(.0010, a), q(d - .0030, a - .0010), q(d, a - .0040), q(d + .0010, b + .0050), q(d - .0010, b + .0012), q(d - .0050, b), q(-.045, b), q(-.080, b + .012)])
    carbon(both("front_splitter_side", *skin(rows, False), "carbon", "Aero", 32))
    both("front_splitter_side_end", *skin([rows[0], [p + Vector((0, .0004, 0)) for p in rows[0]]], True, True), "carbon", "Aero", 32)
    # Panel at the corner of the bumper: stands clear of the skin on an inset foot
    poly = rounded([(.246, .1710), (.2460, .3500), (.2640, .4150), (.3000, .4620), (.4010, .4740), (.4090, .3480), (.4180, .1690)], [.006, .06, .05, .030, .004, .3, .004], 6)
    face = lambda x, z, h=0.: Vector((x, max(.9085 + (x - .246) * .262 - .020 * ease((.30 - z) / .16), side_y(x, max(z, .180)) + .006) + h, z))
    shell("front_corner_panel", poly, face, .0060, .0040, .012)
    q = resample(poly, .008)
    q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
    both("front_corner_foot", *skin([[face(*p, -.0040) for p in q], [face(*p, -.0044) for p in outset(q, -.034)], [Vector((x, side_y(x, max(z, .180)) - .010, z)) for x, z in outset(q, -.036)]]), "paint", "Aero", 40)
    rows = []
    for y in np.linspace(0, .84, 40):  # undertray, set back
        x = on_front(min(y, .80), .190).x + .045 + .05 * ease((y - .74) / .10)
        rows.append([Vector((x, y, .1800)), Vector((x + .004, y, .1480)), Vector((x + .030, y, .1380)), Vector((max(.60, x + .05), y, .1380))])
    loft("front_undertray", [[side_of(p, -1) for p in r] for r in rows[::-1][:-1]] + rows, "black_satin", "Aero", False, False, 40)


def duct_blades(poly, ox):
    """Carbon lining with one blade that falls away to the outside; the cooler stands behind it."""
    a, b = (.6560, .4040), (.8160, .3230)
    n = Vector((b[1] - a[1], a[0] - b[0])).normalized()
    rows = []
    for t in np.linspace(0, 1, 14):
        y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        rows.append([Vector((ox(y) + d, y + n.x * w, z + n.y * w)) for w, d in ((-.0028, .0350), (-.0008, .0320), (.0008, .0320), (.0028, .0350), (.0024, .140), (-.0024, .140))])
    carbon(both("duct_blade", *skin(rows, True, True), "carbon", "Aero", 30))
    for s, nm in SIDES:
        v, f = [], []
        for z in np.arange(.254, .430, .0060):
            k = len(v)
            v += [(ox(.60) + .150, s * .60, z), (ox(.80) + .125, s * .80, z), (ox(.80) + .125, s * .80, z + .0016), (ox(.60) + .150, s * .60, z + .0016)]
            f.append((k, k + 1, k + 2, k + 3))
        add(f"duct_fins_{nm}", v, f, "radiator", "Aero")


def duct_lining():
    """The insert fills the painted reveal: a slim painted lip, then a carbon funnel whose inner wall swings outwards."""
    remove("duct_reveal")
    remove("duct_frame")
    n = 360
    outer = same(rounded(nose.DUCT, [.012, .03, .03, .012, .012, .012], 6), n)
    inner = same(rounded([(.4070, .5320), (.4312, .5600), (.4600, .7890), (.4500, .8210), (.2210, .8200), (.2080, .5330)], [.010, .02, .02, .010, .010, .010], 6), n)
    edge = [on_front(y, z) for z, y in outer]
    rim = [Vector((on_front(y, z).x + .010, y, z)) for z, y in inner]
    under = [Vector((on_front(y, z).x + .0030, y, z)) for z, y in outset(outer, .0100)]  # tucked behind the skin of the bumper
    step = lambda k, d: [p.lerp(q, k) + Vector((d, 0, 0)) for p, q in zip(edge, rim)]
    both("duct_reveal", *skin([under, edge, step(.08, .0005), step(.25, .0008), step(.70, 0), step(.94, .0006), step(1, .0030), step(1, .0100)]), "paint", "Aero", 60)

    def funnel(t):
        out = []
        for (z, y), p in zip(inner, rim):
            out.append(Vector((p.x + .0060 + (.330 - .30 * (y - .53)) * t, y + .125 * t ** 1.5 * (.821 - y) / .29, z + .045 * t ** 1.4 * (.453 - z) / .245)))
        return out
    carbon(both("duct_frame", *skin([funnel(t) for t in np.linspace(0, 1, 16)]), "carbon", "Aero", 50))


def clean_edge():
    """Slivers left by the cut lie in the outer skin but carry the colour of its inside."""
    o = bpy.data.objects["front_bumper"]
    names = [m.name for m in o.data.materials]
    dark, light = names.index(MATS["inner"].name), names.index(MATS["paint"].name)
    for f in o.data.polygons:
        c = f.center
        if f.material_index == dark and f.normal.x < -.5 and .48 < abs(c.y) < .86 and .18 < c.z < .49 and abs(c.x - on_front(abs(c.y), c.z).x) < .012:
            f.material_index = light


def strap():
    """Red tow strap folded over the towing eye."""
    y0, z0, w = .4085, .456, .0205
    x = min(on_front(y0 + d, z).x for d in (-w, w) for z in (.420, .456, .480))
    sec = [(.012, .4720), (-.004, .4800), (-.0085, .4780), (-.0095, .4700), (-.0090, .4460), (-.0130, .4400), (-.0230, .4300), (-.0265, .4180), (-.0250, .4110), (-.0205, .4095), (-.0165, .4130), (-.0110, .4260), (-.0060, .4400), (-.0050, .4660), (.012, .4680)]
    c = curve([Vector((x + a, 0, b)) for a, b in sec], 5)
    off = lambda z: -.0050 * ease((.446 - z) / .02)  # the lower fold hangs a little to one side
    loft("tow_strap", [[p + Vector((0, y0 + k * w + off(p.z), 0)) for p in c] for k in (-1, -.97, 0, .97, 1)], "strap_red", "Aero", True, True, 60)
    tube("tow_strap_band", [(x + .004, y0 - w - .0015, .4490), (x - .0100, y0 - w - .0008, .4490), (x - .0112, y0 - w * .8, .4490), (x - .0112, y0 + w * .8, .4495), (x - .0100, y0 + w + .0008, .4495), (x + .004, y0 + w + .0015, .4495)], .0018, "rubber", "Aero", 10)
    face = lambda u, v: Vector((float(np.interp(.4205 + v, (.411, .418, .430), (x - .0254, x - .0269, x - .0234))) - .0004, y0 - .0050 - u, .4205 + v))
    h = .0105
    for i in range(3):
        sheet(f"tow_strap_stripe{i + 1}", [((-1.35 + .36 * i + a + .3 * b) * h, (b - .5) * h) for a, b in ((0, 0), (.27, 0), (.27, 1), (0, 1))], [], face, "black", "Aero", h * .4)
    sheet("tow_strap_m", [((-.24 + a + .3 * b) * h, (b - .5) * h) for a, b in M_FORM], [], face, "black", "Aero", h * .3)


# ---------------------------------------------------------------- flanks
FRONT_STRIP = [(1.064, .6540), (1.123, .6180), (1.172, .5640), (1.209, .4880), (1.2275, .4120), (1.2320, .3040), (1.2310, .2690), (1.2750, .2690), (1.2740, .3360), (1.2630, .4220), (1.2370, .5090), (1.1940, .5800), (1.1360, .6540)]
REAR_STRIP = [(3.8110, .6560), (3.8600, .6150), (3.9100, .5550), (3.9550, .4780), (3.9790, .3960), (3.9860, .3110), (4.0400, .3120), (4.0440, .3300), (4.0400, .3840), (4.0220, .4660), (3.9870, .5480), (3.9430, .6190), (3.8820, .6760)]
BLADES = {"front": [(1.176, 1.349, .563, .545), (1.222, 1.348, .471, .453), (1.244, 1.346, .381, .364)], "rear": [(3.913, 4.106, .588, .570), (3.958, 4.098, .509, .492), (3.986, 4.090, .431, .414)]}


def winglets():
    """Carbon strips behind the wheels, each with three small blades."""
    lay = lambda x, z, h=0.: on_side(x, z) + (on_side(x, z, .01) - on_side(x, z)).normalized() * h
    for nm, strip in (("front", FRONT_STRIP), ("rear", REAR_STRIP)):
        shell(f"winglet_{nm}", rounded(strip, [.004, .1, .1, .1, .1, .1, .004, .004, .1, .1, .1, .1, .004], 5), lay, .0050, .0020, .008)
        for i, (x0, x1, za, zb) in enumerate(BLADES[nm]):
            tip = .042 if nm == "front" else .0190
            rows = []
            for k, z, g in ((0, zb, .0100), (.35, zb + .0045, .0040), (.8, za - .0020, .0004), (1, za, .0012)):
                a, b = x0 + g * 1.6, x1 - g * 1.3
                side = lambda x, h: Vector((x, side_y(x, z) + h, z))
                out = lambda x: .0250 + (tip - .0250) * (x - x0) / (x1 - x0) - g
                pts = [side(a, .001), side(a + .006, .0110)] + [side(x, out(x) * min(1, .62 + (x - a) / .055)) for x in np.linspace(a + .016, b, 16)] + [side(b - .003, -.006), side((a + b) / 2, -.006)]
                rows.append(pts)
            carbon(both(f"winglet_{nm}_blade{i + 1}", *skin(rows, True, True), "carbon", "Aero", 34))


def sills():
    """Carbon at the back of the sill: a long low wedge that climbs in front of the rear wheel."""
    poly = rounded([(2.4210, .1700), (2.4600, .1810), (2.5260, .2170), (2.9360, .2420), (2.9660, .2580), (2.9760, .4070), (2.9880, .4480), (3.0080, .4780), (3.0320, .4850), (3.1440, .4920), (3.1480, .1800)], [.004, .02, .02, .02, .02, .06, .03, .02, .02, .004, .006], 6)

    def lay(x, z, h=0.):
        y = side_y(x, max(z, .1930))
        low = .0110 * ease((.262 - z) / .050) * ease((x - 2.42) / .10)
        return Vector((x, y + low + h, z))
    shell("sill_blade", poly, lay, .0085, .0100, .012)
    xs = np.linspace(2.430, 3.147, 40)
    base = lambda x: float(np.interp(x, (2.421, 3.148), (.1700, .1800)))
    carbon(both("sill_blade_foot", *skin([[lay(x, base(x), .0050), lay(x, base(x), -.0060), Vector((x, .80, base(x) + .004))] for x in xs], False), "carbon", "Aero", 40))


# ---------------------------------------------------------------- tail
def pocket():
    """Carbon over the sunk flanks of the bumper, with three ribs, and the wedge that leaves them along the lower edge."""
    recolour("bumper_pocket", "carbon", True)
    lay = lambda y, z, h: lift(on_rear(y, z), h) + Vector((-.013, 0, 0))
    for i, z in enumerate((.5740, .5020, .4270)):
        rows = []
        for y in np.linspace(.7020, .5640, 26):
            t = (.7020 - y) / .138
            h = .0135 * (1 - t ** 1.7) + .0002
            rows.append([lay(y, z + .0300, -.0004), lay(y, z + .0120, h * .55), lay(y, z + .0010, h), lay(y, z - .0008, h * 1.02), lay(y, z - .0145, h * .92), lay(y, z - .0165, h * .75), lay(y, z - .0175 - .004 * (1 - t), -.0008)])
        carbon(both(f"pocket_rib{i + 1}", *skin(rows, False), "carbon", "Aero", 28))
    look = Slant((.45, .86, .10))
    line = [(4.4650, .625, .3920), (4.3920, .7245, .3640), (4.3780, .7360, .3560), (4.3400, .760, .3260), (4.2660, .800, .2960), (4.1500, .838, .2570), (4.0400, .866, .2230), (4.0500, .862, .2140), (4.1600, .829, .2310), (4.2900, .775, .2600), (4.4100, .692, .2920), (4.4720, .640, .3340), (4.5100, .560, .3800), (4.5160, .540, .4140)]
    q = resample(rounded([look.uv(p) for p in line], [.1, .003, .006, .1, .1, .1, .004, .004, .1, .1, .1, .1, .006, .004], 5), .006)
    up = lambda a, b, h: lift(look.at(a, b), h)
    q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
    carbon(both("pocket_wedge_edge", *skin([[up(*p, h) for p in outset(q, g)] for g, h in ((0, -.002), (0, .0010), (-.0010, .0018))]), "carbon", "Aero", 60))
    pair_sheet("pocket_wedge", outset(q, -.0010), [], lambda a, b: up(a, b, .0018), "carbon", "Aero", .008)
    carbon([bpy.data.objects[f"pocket_wedge_{nm}"] for _, nm in SIDES])
    edge = lambda y: float(np.interp(y, (.52, .722), (.440, .383)))
    for _, nm in SIDES:  # the lower side of the frame belongs to the wedge
        o = weave(bpy.data.objects[f"pocket_step_{nm}"])
        paint_faces(o, "carbon", lambda p: abs(p.y) < .722 and p.z < edge(abs(p.y)))
    low = lambda x: float(np.interp(x, (4.00, 4.05, 4.16, 4.29, 4.41, 4.472, 4.50), (.190, .197, .212, .240, .272, .312, .330)))
    paint_faces(bpy.data.objects["rear_bumper"], "black_satin", lambda p: 4.0 < p.x < 4.36 and abs(p.y) > .52 and p.z < low(p.x))


HEXAGON = [(.1330, .3930), (.1720, .3780), (.2270, .3050), (.2520, .2320)]
TIPS = ((.0790, .3220, 4.5560), (.1515, .2610, 4.5420))


def diffuser():
    """Carbon insert with one upright fin on each side and a six-sided opening round the four pipes, closed by a satin panel."""
    x_ = lambda y, z: on_rear(y, max(z, .345)).x - .0060 - .30 * max(0, .400 - z) ** 1.25
    foot = lambda y: float(np.interp(abs(y), (.24, .262, .300, .330, .40), (.2320, .2350, .2620, .2720, .2740)))
    ring_ = lambda g: [(y + g * .9, z + g * (z > .30)) for y, z in HEXAGON]
    hexa = resample(rounded([(-y, z) for y, z in ring_(0)][::-1] + ring_(0), [.002, .03, .02, .02, .02, .02, .03, .002], 5), .006)
    ys = np.linspace(.2540, .4880, 30)
    outer = [(-.4880, .4360)] + [(-y, foot(y)) for y in ys[::-1]] + hexa_open(hexa) + [(y, foot(y)) for y in ys] + [(.4880, .4360)]
    crease = lambda y, z: .0100 * ease((.034 - gap_to(hexa, y, z)) / .026)  # collar that stands out round the opening
    o = sheet("diffuser", outer, [], lambda y, z: Vector((x_(y, z) + crease(y, z), y, z)), "carbon", "Aero", .0075)
    carbon(o)
    lip = [p for p in hexa_open(hexa)]
    carbon(loft("diffuser_lip", [[Vector((x_(y, z) + crease(y, z) + d, y * k, z + (z - .30) * (k - 1))) for y, z in lip] for d, k in ((0, 1), (.0012, .994), (-.002, .986), (-.055, .975))], "carbon", "Aero", angle=50))
    carbon(loft("diffuser_band", [[Vector((on_rear(y, .437).x + d, y, z)) for d, z in ((-.010, .4378), (-.0010, .4370), (-.0030, .4340), (-.0080, .4330))] for y in np.linspace(-.488, .488, 60)], "carbon", "Aero", angle=50))
    # Underside behind the lower edge
    for s, nm in SIDES:
        carbon(loft(f"diffuser_floor_{nm}", [[Vector((x_(y, foot(y)), s * y, foot(y))), Vector((x_(y, foot(y)) - .006, s * y, foot(y) - .003)), Vector((4.18, s * y, .232)), Vector((3.98, s * y, .205))] for y in ys], "carbon", "Aero", angle=50))
        fin = [(.0040, .4350), (.0165, .4180), (.0150, .3700), (.0040, .3200), (-.0060, .2760), (-.0600, .2700), (-.0500, .4300)]
        rows = []
        for a, g in ((.3800, .0030), (.3825, 0), (.4060, 0), (.4085, .0030)):
            rows.append([Vector((on_rear(.395, .43).x + (d - g if d > 0 else d), s * a, z)) for d, z in fin])
        carbon(loft(f"diffuser_fin1_{nm}", rows, "carbon", "Aero", True, True, 40))
        top = lambda y: float(np.interp(y, (.488, .512, .600, .715, .810), (.4360, .388, .345, .296, .255)))
        rows = []
        for y in np.linspace(.4870, .806, 34):
            t = top(y)
            q = min(t - .004, foot(.40) + .020 * ease((y - .49) / .10))
            col = [Vector((on_rear(y, max(t + (q - t) * k, .300)).x - .004, s * y, t + (q - t) * k)) for k in (0, .25, .5, .75, 1)]
            rows.append(col + [Vector((col[-1].x - .025, s * y, q - .010)), Vector((4.18, s * y, min(.235, q - .018))), Vector((3.98, s * y, min(.205, q - .024)))])
        carbon(loft(f"diffuser_wing_{nm}", rows, "carbon", "Aero", angle=35))
    # Satin panel behind the opening; each pair of pipes has one slanted hole
    c = [Vector((y, z)) for y, z, _ in TIPS]
    t = (c[1] - c[0]).normalized()
    n = Vector((-t.y, t.x))
    r = .0535
    hole = [c[1] + (t * math.cos(a) + n * math.sin(a)) * r for a in np.linspace(-math.pi / 2, math.pi / 2, 24)] + [c[0] + (t * math.cos(a) + n * math.sin(a)) * r for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 24)]
    z0 = .2365
    k = next(i for i in range(len(hole)) if hole[i - 1].y <= z0 < hole[i].y)
    run = [tuple(p) for p in hole[k:] + hole[:k] if p.y > z0]
    if run[0][0] > run[-1][0]:
        run = run[::-1]
    edge = [p for p in outset(lip, .004 if area(lip) > 0 else -.004)]
    right = [(run[0][0], z0)] + run + [(run[-1][0], z0)]
    left_top = sorted((p for p in edge if p[1] > z0 and p[0] <= 0), key=lambda p: (p[0], p[1]))
    poly = [(-y, z) for y, z in right] + [(-(.2480), z0)] + left_top + [(-y, z) for y, z in left_top[::-1] if y < -1e-5] + [(.2480, z0)] + right[::-1]
    at = lambda y, z: Vector((4.5180 - .20 * (.40 - z), y, z))
    sheet("diffuser_panel", poly, [], at, "panel_satin", "Aero", .010)
    for s, nm in SIDES:
        loft(f"diffuser_well_{nm}", [[at(s * y, z) + Vector((d, 0, 0)) for y, z in right] for d in (0, -.004, -.16)], "black_satin", "Aero", angle=50)
    loft("diffuser_shade", [[Vector((4.33, y, .43)), Vector((4.33, y, .245)), Vector((4.18, y, .232)), Vector((3.98, y, .205))] for y in (-.30, 0, .30)], "black", "Aero")


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, list(p[1:]) + [p[0]]))


def hexa_open(hexa):
    """The opening from its lower left corner over the top to the lower right one."""
    k = min(range(len(hexa)), key=lambda i: (round(hexa[i][1], 4), hexa[i][0]))
    p = hexa[k:] + hexa[:k]
    p = p if p[1][1] > p[0][1] + 1e-5 else [p[0]] + p[:0:-1]
    return [q for i, q in enumerate(p) if i in (0,) or q[1] > .2322 or q[0] > .24]


def gap_to(ring_, y, z):
    a = np.array(ring_)
    a = a[a[:, 1] > .2330]
    return float(np.min(np.hypot(a[:, 0] - y, a[:, 1] - z)))


def exhaust():
    """Titanium silencer with four tips stacked in the middle: polished rims, perforated sleeves."""
    for s, nm in SIDES:
        for i, (y, z, x) in enumerate(TIPS):
            o, a = Vector((x, s * y, z)), Vector((1, 0, -.03)).normalized()
            w = a.orthogonal().normalized()
            v = a.cross(w)
            circle = lambda r, h, k=72: [o + (w * p + v * q) * r + a * h for p, q in ring(k, 1)]
            loft(f"exhaust_tip{i + 1}_{nm}", [circle(r, h) for r, h in ((.0385, -.160), (.0418, -.080), (.0420, -.0060), (.0424, -.0030))], "titanium_dark", "Body", True, angle=50)
            loft(f"exhaust_lip{i + 1}_{nm}", [circle(r, h) for r, h in ((.0424, -.0034), (.0425, -.0010), (.0418, .0006), (.0402, .0010), (.0388, .0004), (.0384, -.0014), (.0384, -.0050))], "titanium_dark", "Body", True, angle=50)
            loft(f"exhaust_bore{i + 1}_{nm}", [circle(.0383, -.0048), circle(.0375, -.110)], "titanium_dark", "Body", True, angle=50)
            revolve(f"exhaust_inside{i + 1}_{nm}", o, a, [(.0001, -.1050), (.0374, -.1050), (.0374, -.1100)], "soot", "Body", 48, 50)
            pv, pf = [], []  # perforation of the sleeve
            for j in range(9):
                for m in range(30):
                    t, h = 2 * math.pi * (m + .5 * (j % 2)) / 30, -.0100 - .0074 * j
                    r = float(np.interp(h, (-.110, -.0048), (.0375, .0383))) - .0002
                    e, g = w * math.cos(t) + v * math.sin(t), -w * math.sin(t) + v * math.cos(t)
                    pf.append(tuple(range(len(pv), len(pv) + 8)))
                    pv += [o + e * r + (g * p + a * q) * .0017 + a * h for p, q in ring(8, 1)]
            add(f"exhaust_holes{i + 1}_{nm}", pv, pf, "soot", "Body")
            tube(f"exhaust_pipe{i + 1}_{nm}", curve([o - a * .150, o - a * .20, Vector((4.27, s * (y * .9), .285))], 6), .030, "titanium_dark", "Body", 24)
    rows = []
    for t in np.linspace(-1, 1, 41):
        q = max(.04, 1 - abs(t) ** 14) ** .5
        rows.append([Vector((4.225 + .110 * q * math.copysign(abs(x) ** .8, x), t * .440, .275 + .052 * q * math.copysign(abs(z) ** .8, z))) for x, z in ring(40, 1)])
    loft("exhaust_silencer", rows, "titanium", "Body", True, True, 50)


def wing():
    """Carbon wing: one ribbon that rises from both sides of the lid and crosses in a shallow arc."""
    # Leading and trailing edge from the foot to the middle, thickness at the leading and the trailing edge
    path = [((4.0700, .6150, .9850), (4.2860, .5920, .9600), .020, .040), ((4.0960, .6100, 1.0300), (4.2960, .5890, 1.0060), .018, .036), ((4.1480, .5970, 1.0950), (4.3170, .5820, 1.0700), .015, .029), ((4.1900, .5780, 1.1390), (4.3340, .5710, 1.1230), .013, .024),
            ((4.2120, .5500, 1.1600), (4.3450, .5460, 1.1500), .012, .0215), ((4.2230, .5000, 1.1670), (4.3550, .4960, 1.1650), .011, .0210), ((4.2420, .4000, 1.1690), (4.3780, .3980, 1.1730), .010, .0210), ((4.2660, .2000, 1.1700), (4.4100, .2000, 1.1800), .010, .0220), ((4.2760, 0, 1.1700), (4.4230, 0, 1.1830), .010, .0220)]
    q = path + [((a[0], -a[1], a[2]), (b[0], -b[1], b[2]), t, u) for a, b, t, u in path[-2::-1]]
    L, T = curve([p[0] for p in q], 9), curve([p[1] for p in q], 9)
    th = curve([Vector((p[2], p[3], 0)) for p in q], 9)
    rows, n = [], len(L)
    for i, (a, b, t) in enumerate(zip(L, T, th)):
        m0, m1 = (L[max(i - 1, 0)] + T[max(i - 1, 0)]) / 2, (L[min(i + 1, n - 1)] + T[min(i + 1, n - 1)]) / 2
        c = (b - a).normalized()
        k = c.cross((m1 - m0).normalized()).normalized()
        k = k if k.dot((a + b) / 2 - Vector((4.2, 0, .95))) > 0 else -k
        w = (b - a).length
        top = [(0, -.30), (.004, 0), (.03, .10), (.12, .22), (.35, .24), (.65, .12), (.93, .02), (.985, 0), (1, -.10)]  # share of the chord, rise in centimetres
        thick = lambda r: t.x + (t.y - t.x) * r ** 1.4
        up = [a + c * w * r + k * h * .010 for r, h in top]
        low = [a + c * w * r + k * (h * .010 - thick(r) * f) for r, h, f in ((1, 0, .90), (.985, 0, 1), (.93, .02, 1), (.65, .12, .90), (.35, .24, .90), (.12, .22, .95), (.03, .10, .9), (.004, 0, .75))]
        rows.append(up + low)
    o = loft("wing", rows, "carbon", "Aero", True, True, 32)
    run = np.concatenate([[0], np.cumsum([(((L[i] + T[i]) - (L[i + 1] + T[i + 1])) / 2).length for i in range(n - 1)])])
    mid = [(a + b) / 2 for a, b in zip(L, T)]

    def cloth(i):  # the weave follows the ribbon in one piece
        p = o.data.vertices[i].co
        j = min(range(n), key=lambda m: (mid[m] - p).length)
        c = (T[j] - L[j]).normalized()
        g = (mid[min(j + 1, n - 1)] - mid[max(j - 1, 0)]).normalized()
        return ((run[j] + (p - mid[j]).dot(g)) / .032, (p - L[j]).dot(c) / .032)
    uv_set(o, cloth)


LIFT = .036  # height of the trailing edge above the glass


def roof_edge():
    """Gloss black spoiler over the top of the rear window: a thin roof that stands clear of the glass, closed only at both ends."""
    rows = []
    for y in np.linspace(-.5330, .5330, 81):
        a = abs(y) / .533
        x0, xt = 3.3640 + .012 * a ** 2, 3.6050 - .045 * a ** 2
        e = 1 - ease((a - .955) / .045)
        at = lambda k, h: Vector((x0 + (xt - x0) * k, y, top_z(x0 + (xt - x0) * k, y) + h))
        rise = lambda k: .0020 + (.0020 + LIFT * e) * k ** 1.25
        wall = ease((a - .925) / .025)  # the ends reach down to the glass
        under = lambda k: max(.0008, (rise(k) - .0060) * (1 - wall))
        ks = (.12, .2, .3, .4, .5, .6, .7, .8, .9, .97)
        rows.append([at(0, -.0015), at(.02, .0012)] + [at(k, rise(k)) for k in ks] + [at(.994, rise(1)), at(1, rise(1) - .0018), at(.998, (rise(1) - .0060) * (1 - wall) + .0008 * wall)] + [at(k, under(k)) for k in ks[::-1]])
    loft("roof_spoiler", rows, "trim", "Aero", False, True, 32)


# ---------------------------------------------------------------- film
def split_x(poly, a, b, keep):
    """The part of a (x, z) outline ahead of (-1) or behind (1) the line from a (low) to b (high)."""
    q = clip(poly, a, b) if keep < 0 else clip(poly, b, a)
    return q


def film(name, poly, lay=None, h=.0005, step=.012):
    pair_sheet(name, resample(poly, step), [], lay or (lambda x, z: on_side(x, z, h)), "film", "Trim", step)


def stripes():
    """Black film: a long wedge along the shoulder with two short lines over it, the lettered band on the sill, the U on the bonnet."""
    up = [(1.056, .8430), (1.145, .8540), (1.362, .8690), (1.646, .8880), (1.930, .9060), (2.337, .9270), (2.542, .9380), (2.824, .9500), (2.950, .9550), (3.196, .9620), (3.566, .9690), (3.852, .9750)]
    low = [(3.829, .9600), (3.800, .9430), (3.769, .9340), (3.740, .9320), (3.562, .9310), (3.194, .9280), (2.949, .9230), (2.822, .9190), (2.541, .9120), (2.337, .9040), (1.930, .8890), (1.647, .8740), (1.362, .8590), (1.070, .8420)]
    band_ = up + low
    f0, f1 = (1.5050, .8300), (1.5170, .8610)  # shut line at the front of the door, and at its rear edge
    r0, r1 = (2.8570, .8300), (2.8460, .9170)
    g = .0032
    sh = lambda p, d: (p[0] + d, p[1])
    film("stripe_fender", split_x(band_, sh(f0, -g), sh(f1, -g), -1))
    film("stripe_door", split_x(split_x(band_, sh(f0, g), sh(f1, g), 1), sh(r0, -g), sh(r1, -g), -1))
    film("stripe_quarter", split_x(band_, sh(r0, g), sh(r1, g), 1))
    film("stripe_line1", [(3.463, .9780), (3.660, .9810), (3.860, .9840), (3.882, .9970), (3.690, .9960), (3.500, .9940)])
    film("stripe_line2", [(3.513, 1.0040), (3.700, 1.0050), (3.886, 1.0070), (3.900, 1.0160), (3.710, 1.0155), (3.529, 1.0140)])
    sill = [(1.560, .2560), (2.135, .2690), (2.460, .2790), (2.785, .2890), (2.893, .2950), (2.834, .3215), (2.460, .3160), (2.135, .3080), (1.560, .2880)]
    film("stripe_sill", sill)
    for s, nm in SIDES:
        read = lambda u, v, s=s: side_of(on_side(2.510 - s * u, .2965 + v + .0225 * (-s * u) / .36, .0012), s)
        performance(f"sill_name_{nm}", read, .0205, "badge_white", "Trim")
    outer = [(.4170, 0), (.4200, .080), (.4330, .170), (.4630, .261), (.5290, .380), (.6000, .422), (.6980, .458), (.8910, .522), (1.0700, .586), (1.2470, .6540)]
    inner = [(1.2640, .6480), (1.0900, .567), (.9310, .491), (.7510, .409), (.6600, .360), (.5970, .312), (.5480, .244), (.5220, .160), (.5080, .080), (.5030, 0)]
    half = curve([Vector((*p, 0)) for p in outer], 5) + curve([Vector((*p, 0)) for p in inner], 5)
    poly = [(p.x, p.y) for p in half] + [(p.x, -p.y) for p in half[::-1] if p.y > 1e-5]
    sheet("stripe_bonnet", resample(poly, .008), [], lambda x, y: on_top(x, y, .0012), "film", "Trim", .008)


def finish():
    """Parts that change their material, and those that are added to the finished body."""
    remove("spoiler")  # the lid is bare under the wing
    duct_lining()
    clean_edge()
    recolour("roof", "carbon", True)
    recolour("aerial_fin", "carbon", True)
    recolour("mirror_cap", "carbon", True)
    recolour("mirror_wing", "carbon", True)
    for _, nm in SIDES:  # the bowl of the mirror stays black
        o = weave(bpy.data.objects[f"mirror_shell_{nm}"])
        paint_faces(o, "carbon", lambda p: p.z > .9770)
    winglets()
    sills()
    pocket()
    wing()
    roof_edge()
    strap()
    stripes()
