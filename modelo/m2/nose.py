"""Front of the M2: headlights, frameless kidneys, side intakes, lower intake, splitter, bonnet and bumper joints."""
import math

import numpy as np
from mathutils import Vector

from badges import model_badge, number_plate, roundel
from shape import *  # noqa: F403

# ---- outlines traced in the photographs (see medidas/). Front view: z, y
KIDNEY = [(.680, .044), (.683, .200), (.681, .392), (.668, .418), (.640, .423), (.578, .419), (.540, .397), (.512, .350), (.506, .262), (.505, .044)]
MOUTH = [(.408, 0), (.408, .440), (.403, .474), (.217, .472), (.206, .300), (.203, 0)]
DUCT = [(.416, .511), (.436, .553), (.464, .790), (.457, .833), (.213, .832), (.198, .521)]
OPENING = [(.413, .571), (.418, .590), (.436, .790), (.432, .815), (.246, .808), (.243, .572)]
BONNET = [(.107, 0), (.111, .10), (.136, .212), (.189, .322), (.247, .434), (.303, .606), (.392, .693), (.470, .740), (.523, .767), (.640, .768), (.850, .768), (1.100, .772), (1.330, .772), (1.415, .757), (1.460, .744), (1.487, .728), (1.452, .620), (1.410, .450), (1.375, .250), (1.360, 0)]  # x, y
# Headlight: x, y, z
LENS = [(.182, .502, .674), (.225, .545, .702), (.296, .607, .737), (.386, .688, .767), (.468, .738, .784), (.517, .772, .789), (.526, .812, .775), (.527, .852, .752), (.508, .870, .722), (.455, .868, .684), (.392, .845, .656), (.340, .807, .637), (.280, .740, .627), (.240, .680, .622), (.192, .600, .617), (.160, .520, .615), (.166, .506, .645)]
GUIDE = [(.188, .511, .674), (.221, .574, .679), (.229, .598, .671), (.238, .668, .631), (.266, .714, .631), (.316, .775, .641), (.341, .795, .655), (.386, .796, .700), (.409, .803, .714), (.469, .843, .729)]
SEAM = [(.497, .872, .721), (.584, .906, .706), (.626, .919, .697), (.672, .929, .668)]
HEAD = Slant((-.70, .58, .42))


def cuts(b):
    b.cut(rounded(KIDNEY, [.014, .1, .016, .02, .04, .05, .05, .05, .1, .014], 6), "x", -.3, .42, both=True)
    b.cut(rounded(sym(MOUTH), [0, .06, .012, .010, .1, 0, .1, .010, .012, .06], 6), "x", -.3, .42)
    b.cut(rounded(DUCT, [.012, .03, .03, .012, .012, .012], 6), "x", -.3, .60, both=True)
    lamp = smooth_poly([HEAD.uv(p) for p in LENS], 5)
    lens = b.cut(None, None, 0, 0, "headlight_lens", "lens", "Lights", both=True, solid=HEAD.solid(lamp), gap=.0020, thick=.0030)
    bonnet = rounded(sym(BONNET), [0] + [.1] * 13 + [.05, .012, .1, .1, .1, 0] + [.1, .1, .1, .012, .05] + [.1] * 13, 4)
    b.cut(bonnet, "z", .62, 1.2, "bonnet", "paint", "Body", gap=.0020)
    tow = [(.456 + .031 * a, .4085 + .031 * c) for a, c in ring(40, 1)]
    b.cut(tow, "x", -.2, .3, "tow_cover_front", "paint", "Body", gap=.0006, thick=.006)
    joint = [(-.2, -.1), (.70, -.1), (.70, .650), (.672, .668), (.626, .697), (.584, .706), (.504, .721), (.480, .740), (.470, .98), (-.2, .98)]
    b.cut(joint, "y", -1.2, 1.2, "front_bumper", "paint", "Body", gap=.0012)
    headlight(lamp)
    kidneys()
    ducts()
    mouth()
    splitter()
    c = on_front(0, .7345)
    n = (lift(c, .01) - c).normalized()
    up = Vector((0, 1, 0)).cross(n)
    up = up if up.z > 0 else -up
    front_badge(c, n, up)
    x0 = on_front(0, .443).x - .024
    number_plate("front", lambda u, v, h: Vector((x0 - h, -u, .4430 + v)))
    slab("plate_bracket", [(x0 + .012, .385), (x0 + .060, .392), (x0 + .060, .50), (x0 + .012, .50)], "y", -.15, .15, "black_satin", "Trim", .002)


def front_badge(c, n, up):
    roundel("badge_front", lambda u, v, h: lift(c + Vector((0, -u, 0)) + up * v, h + .0004), .0405)


def sensor(name, p, n, r=.0092, mat="paint"):
    """Parking sensor: a body-coloured disc in a fine ring."""
    revolve(name, p, n, [(r + .0012, -.003), (r + .0012, .0002), (r + .0002, .0004), (r, -.0010), (r - .0006, -.0010), (r - .0010, .0004), (r * .6, .0008), (.0001, .0009)], mat, "Trim", 36)


# ---------------------------------------------------------------- headlights
def headlight(rim):
    """Clear lens over a dark bowl: one round lens unit in a squared frame, a small second unit, the angular light guide of the day lamp and three black fins below it."""
    pts = resample(rim, .010)
    ring_ = lambda g, d: [HEAD.at(*p, -d) for p in outset(pts, g)]
    both("headlight_gasket", *skin([ring_(.0018, .0010), ring_(.0004, .0040), ring_(-.0030, .0044), ring_(-.0040, .0140)]), "black", "Lights", 60)
    cu = HEAD.uv(sum((Vector(p) for p in LENS), Vector()) / len(LENS))
    flat = lambda k, d: [HEAD.at(cu[0] + (p[0] - cu[0]) * k, cu[1] + (p[1] - cu[1]) * k, -d) for p in outset(pts, -.004)]
    rows = [ring_(-.0040, .0050), ring_(-.0065, .0120), flat(.97, .030), flat(.93, .052)]
    both("headlight_housing", *skin(rows), "lamp_dark", "Lights", 60)
    both("headlight_floor", rows[-1] + [HEAD.at(*cu, -.056)], [(j, (j + 1) % len(pts), len(pts)) for j in range(len(pts))], "lamp_dark", "Lights", 60)
    look = Vector((-.93, .28, .06)).normalized()
    # Deck round the units: satin dark panel a little behind the lens
    uv = lambda q: HEAD.uv(q)
    c = Vector((.335, .740, .689))
    p = c - HEAD.d * .034
    a = Vector((-look.y, look.x, 0)).normalized()
    e = look.cross(a)
    e = e if e.z > 0 else -e
    sq = lambda r, k: [(math.copysign(abs(x) ** k, x) * r, math.copysign(abs(y) ** k, y) * r) for x, y in ring(64, 1)]
    frame = lambda r, k, h, w=1.: [p + a * x * w + e * y + look * h for x, y in sq(r, k)]
    both("headlight_shroud", *skin([frame(.0370, .50, -.030, 1.1), frame(.0370, .50, .006, 1.1), frame(.0350, .52, .0085, 1.1), frame(.0320, .55, .0070, 1.08), frame(.0272, .85, -.004, 1.), frame(.0262, 1, -.012)]), "lamp_satin", "Lights", 40)
    pod("headlight_ring", p, look, .0262, ((1.0, -.014), (1.0, -.004), (.97, -.0025), (.93, -.0040), (.92, -.0100)), "chrome", 64)
    pod("headlight_projector", p - look * .010, look, .0262, [(.915 * math.sin(q), .013 * math.cos(q)) for q in np.linspace(math.pi / 2, .02, 12)], "lens_core", 64, True, 60)
    p2 = Vector((.289, .657, .700)) - HEAD.d * .034
    box = lambda x, y, h: [p2 + a * u + e * v + look * h for u, v in rounded([(-x, -y), (x, -y), (x, y), (-x, y)], .004, 4)]
    both("headlight_unit2_frame", *skin([box(.026, .0165, -.020), box(.026, .0165, .002), box(.0235, .0140, .003), box(.0215, .0120, -.008)]), "lamp_satin", "Lights", 40)
    both("headlight_unit2", *skin([box(.0215, .0120, -.0080), box(.016, .008, -.0050), box(.004, .002, -.0042)], True, True), "lens_core", "Lights", 60)
    # Day lamp: moulded guide with a fine cross grain
    path = rounded_path([uv(q) for q in GUIDE], .018, .004)
    rows, n = [], len(path)
    for i, q in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        s = Vector((-t.y, t.x)) * .0052 * (1 if 2 < i < n - 3 else .7)
        g = .0005 * (i % 2)
        rows.append([HEAD.at(*(q + s * k), -h) for k, h in ((-1, .026), (-1, .0150), (-.6, .0120 + g), (.6, .0120 + g), (1, .0150), (1, .026))])
    both("headlight_guide", *skin(rows, True, True), "guide", "Lights", 25)
    # Panel that carries the guide, with bright cuts beside it
    deck = lambda q, d: HEAD.at(*q, -d)
    for j, (i0, i1, w, side) in enumerate(((int(n * .20), int(n * .42), .030, 1), (int(n * .70), int(n * .93), .026, -1))):
        v, f = [], []
        for i in range(i0, i1, 2):
            t = (path[i + 1] - path[i - 1]).normalized()
            s = Vector((-t.y, t.x)) * side
            k = len(v)
            for a0, a1 in ((.0065, .0065 + w * (.35 + .5 * ((i * 7) % 5) / 5)),):
                v += [deck(path[i] + s * a0 - t * .0008, .0175), deck(path[i] + s * a0 + t * .0008, .0175), deck(path[i] + s * a1 + t * .0008, .021), deck(path[i] + s * a1 - t * .0008, .021)]
                f.append((k, k + 1, k + 2, k + 3))
        both(f"headlight_rays{j + 1}", v, f, "lamp_satin", "Lights")
    # Fins under the inner end
    tri = [uv(q) for q in ((.176, .512, .662), (.215, .589, .664), (.232, .660, .620), (.190, .598, .618), (.164, .526, .617))]
    tri = outset(tri, -.004)
    lo, hi = min(q[1] for q in tri), max(q[1] for q in tri)
    lay = lambda u, v, d: HEAD.at(u, v, -.011 - d)
    v, f = [], []
    for z in np.linspace(lo + .006, hi - .006, 4):
        xs = sorted(a_[0] + (b_[0] - a_[0]) * (z - a_[1]) / (b_[1] - a_[1]) for a_, b_ in zip(tri, list(tri[1:]) + [tri[0]]) if (a_[1] > z) != (b_[1] > z))
        if len(xs) >= 2:
            k, ys = len(v), np.linspace(xs[0], xs[-1], 14)
            for u in ys:
                v += [lay(u, z - .0022, .001), lay(u, z, 0), lay(u, z + .0022, .001), lay(u, z + .0022, .022), lay(u, z - .0022, .022)]
            f += [(k + i * 5 + j, k + i * 5 + (j + 1) % 5, k + i * 5 + 5 + (j + 1) % 5, k + i * 5 + 5 + j) for i in range(13) for j in range(5)]
    both("headlight_fins", v, f, "trim", "Lights", 40)
    line = [q for q in rounded_path([tri[0], tri[1], tri[2]], .006, .004)]
    both("headlight_fin_edge", *skin([[lay(q.x, q.y, -.002), lay(q.x, q.y + .003, -.001), lay(q.x, q.y + .003, .02), lay(q.x, q.y, .02)] for q in line], True, True), "trim", "Lights", 40)


# ---------------------------------------------------------------- grille
def kidneys():
    """Frameless kidneys: body colour rolls into the opening, then a black frame and pairs of horizontal bars."""
    line = same(rounded(KIDNEY, [.014, .1, .016, .02, .04, .05, .05, .05, .1, .014], 6), 150)
    edge = [on_front(y, z) for z, y in line]
    cy, cz = .232, .594
    into = lambda k, d: [Vector((p.x + d, cy + (p.y - cy) * (1 - k / .19), cz + (p.z - cz) * (1 - k / .088))) for p in edge]
    both("kidney_lip", *skin([into(0, 0), into(.0006, .0012), into(.0030, .0050), into(.0050, .0140)]), "paint", "Aero", 60)
    both("kidney_frame", *skin([into(.0046, .0110), into(.0052, .0095), into(.0072, .0095), into(.0082, .0120), into(.0090, .040), into(.0100, .110)]), "trim", "Aero", 50)
    fx = lambda y, z: on_front(min(max(y, .055), .405), min(max(z, .53), .665)).x
    inner = [(y, z) for z, y in outset(line, -.0080)]
    if min(q[0] for q in inner) < min(y for _, y in line):
        inner = [(y, z) for z, y in outset(line, .0080)]
    lay = lambda y, z, d: Vector((fx(y, z) + .0215 + d, y, z))
    for s, nm in SIDES:
        lay_s = lambda y, z, d, s=s: side_of(lay(y, z, d), s)
        for i, z in enumerate((.651, .602, .553)):  # each pair is one deep blade with two bright front edges
            bars(f"kidney_bar{i + 1}_{nm}", inner, lay_s, (z + .0072, z - .0072), .0046, .040, "trim", "Aero")
        bars(f"kidney_shutter_{nm}", inner, lambda y, z, d, s=s: side_of(lay(y, z, d + .062), s), np.arange(.520, .676, .0125), .0060, .020, "black_satin", "Aero", .006)
    both("kidney_back", [Vector((fx(y, z) + .100, y, z)) for y, z in inner] + [Vector((.16, cy, cz))], [(j, (j + 1) % len(inner), len(inner)) for j in range(len(inner))], "black", "Aero")
    for i, y in enumerate((.115, .225, .335)):
        both(f"kidney_post{i + 1}", *prism([(fx(y, .59) + .034, .512), (fx(y, .59) + .058, .512), (fx(y, .59) + .058, .676), (fx(y, .59) + .034, .676)], "y", y - .0016, y + .0016), "black_satin", "Aero")
    y0, z0 = -.320, .6500
    model_badge("name_grille", lambda u, v, h: Vector((fx(-y0 + u, z0) + .0195 - h, y0 - u, z0 + v)), .0215)


# ---------------------------------------------------------------- intakes
def ducts():
    """Side intakes: a deep painted reveal, widest on the inner side, then a black duct with one blade and a mesh."""
    n = 480
    outer, inner = same(rounded(DUCT, [.012, .03, .03, .012, .012, .012], 6), n), same(rounded(OPENING, [.010, .02, .02, .010, .010, .010], 6), n)
    edge = [on_front(y, z) for z, y in outer]
    ox = lambda y: .163 + (y - .570) * .445
    deep = [Vector((ox(y), y, z)) for z, y in inner]
    c, m = sum(edge, Vector()) / n, sum(deep, Vector()) / n
    step = lambda k, d: [p.lerp(q, k) + Vector((d, 0, 0)) for p, q in zip(edge, deep)]
    both("duct_reveal", *skin([edge, step(.02, .0004), step(.055, .0020), step(.12, .0055), step(.55, .0030), step(.94, 0), step(1, .0006), step(1, .010)]), "paint", "Aero", 60)
    trim = lambda k, d: [Vector((p.x + d, m.y + (p.y - m.y) * k, m.z + (p.z - m.z) * k)) for p in deep]
    both("duct_frame", *skin([trim(.998, .0060), trim(.985, .0060), trim(.975, .0090), trim(.965, .060), trim(.93, .180)]), "black_satin", "Aero", 50)
    back = trim(.93, .180)
    both("duct_back", back + [sum(back, Vector()) / n], [(j, (j + 1) % n, n) for j in range(n)], "black", "Aero")
    poly = [(p.y, p.z) for p in trim(.965, 0)]
    duct_blades(poly, ox)
    # Radar box and washer jet of the upper corner
    o = Vector((ox(.786) + .010, .786, .4080))
    both("duct_sensor_box", *skin([[o + Vector((h, y, z)) for y, z in rounded([(-.021, -.0165), (.020, -.0165), (.020, .0185), (-.021, .0150)], .003, 3)] for h in (.0, .045)], True, True), "black_satin", "Aero", 40)
    for s, nm in SIDES:
        q = side_of(o, s)
        revolve(f"duct_sensor_{nm}", q, (-1, 0, 0), [(.0125, -.002), (.0125, .0022), (.0110, .0030), (.0100, .0020), (.0095, .0008), (.0001, .0010)], "trim", "Trim", 36)
        p = on_side(.516, .561)
        w = (on_side(.516, .561, .01) - p).normalized()
        sensor(f"sensor_front_side_{nm}", side_of(p, s), side_of(w, s))


def duct_blades(poly, ox):
    """One level blade and the mesh behind it."""
    for s, nm in SIDES:
        bars(f"duct_blade_{nm}", poly, lambda y, z, d, s=s: Vector((ox(y) + .030 + d, s * y, z)), (.340,), .0050, .070, "trim", "Aero")
        bars(f"duct_fins_{nm}", poly, lambda y, z, d, s=s: Vector((ox(y) + .105 + d, s * y, z)), np.arange(.254, .432, .0060), .0016, .014, "black_satin", "Aero")


def mouth():
    """Wide lower intake: gloss frame, cooler with fins, five slim struts, two squared inlets and the radar brackets beside the plate."""
    line = same(rounded(sym(MOUTH), [0, .06, .012, .010, .1, 0, .1, .010, .012, .06], 6), 260)
    edge = [on_front(y, z) for z, y in line]
    cz = .305
    push = lambda k, d: [Vector((p.x + d, p.y * k, cz + (p.z - cz) * k)) for p in edge]
    loft("mouth_lip", [push(1, 0), push(.9985, .0012), push(.993, .0060), push(.988, .0200)], "trim", "Aero", True, angle=60)
    deep = lambda k, x: [Vector((max(x, p.x + .03), p.y * k, cz + (p.z - cz) * k)) for p in edge]
    loft("mouth_duct", [push(.988, .0200), deep(.975, .14), deep(.95, .300)], "black_satin", "Aero", True, angle=60)
    back = deep(.95, .300)
    add("mouth_back", back + [Vector((.302, 0, cz))], [(j, (j + 1) % len(back), len(back)) for j in range(len(back))], "black", "Aero", 60)
    fx = lambda y, z: on_front(min(abs(y), .455), min(max(z, .215), .400)).x
    for nm, y0, y1 in (("middle", -.272, .272),):
        v, f = [], []
        for z in np.arange(.214, .398, .0058):
            n = len(v)
            v += [(.150, y0, z), (.150, y1, z), (.166, y1, z + .0016), (.166, y0, z + .0016), (.150, y0, z + .0012), (.150, y1, z + .0012)]
            f += [(n, n + 1, n + 2, n + 3), (n, n + 1, n + 5, n + 4)]
        add(f"radiator_{nm}", v, f, "radiator", "Aero")
        for i, y in enumerate(np.linspace(y0, y1, 9)):
            slab(f"radiator_tube{i + 1}", [(.153, .208), (.168, .208), (.168, .402), (.153, .402)], "y", y - .0014, y + .0014, "radiator", "Aero", .0004)
    for s, nm in SIDES:
        for i, (y0, y1, t) in enumerate(((.432, .430, .0030), (.287, .284, .0034), (.112, .066, .0028))):  # struts: bright leading edge, thin blade behind
            rows = []
            for k in np.linspace(0, 1, 12):
                z = .400 - .186 * k
                y = y0 + (y1 - y0) * max(0, (k - .22) / .78)
                x = fx(y, z) + .030 + .012 * k
                rows.append([Vector((x + d, s * (y + w), z)) for d, w in ((0, -t * .5), (-.0012, 0), (0, t * .5), (.070, t * .4), (.070, -t * .4))])
            loft(f"mouth_strut{i + 1}_{nm}", rows, "trim", "Aero", True, True, 40)
        box = rounded([(.310, .238), (.405, .240), (.410, .352), (.330, .362), (.306, .335)], .012, 5)  # squared inlet: y, z
        at = lambda y, z, d: Vector((fx(y, z) + .052 + d, s * y, z))
        loft(f"mouth_inlet_{nm}", [[at(y, z, d) for y, z in outset(box, g)] for g, d in ((.026, .012), (.004, .002), (0, 0), (-.003, .003), (-.006, .060))], "black_satin", "Aero", True, angle=40)
        y0 = .318
        br = [(.262, .372), (.352, .386), (.450, .398), (.450, .404), (.262, .404)]
        loft(f"mouth_bracket_{nm}", [[Vector((fx(y, .395) + d, s * y, z)) for y, z in outset(br, g)] for d, g in ((.020, 0), (.0045, 0), (.0030, -.0015))], "trim", "Aero", True, True, 40)
        c = Vector((fx(y0, .392) + .0028, s * y0, .3930))
        sensor(f"sensor_front_{nm}", c, (-1, 0, 0), .0080, "trim")


def splitter():
    """Black lip along the lower edge and the undertray behind it."""
    half = []
    for y in np.linspace(0, .478, 40):
        p = on_front(y, .203)
        n = Vector((-1, .72 * ease(y / .6), 0)).normalized()
        e = 1 - ease((y - .452) / .026)
        q = lambda d, z: Vector((p.x, y, z)) + n * d
        half.append([q(-.050, .2100), q(-.010, .2075), q(.0010, .2050), q(.0010 + .0055 * e, .2000), q(.0010 + .0060 * e, .1930), q(.0005 + .0020 * e, .1820), q(-.012, .1690), q(-.050, .1610), q(-.090, .1600)])
    loft("front_splitter", [[side_of(p, -1) for p in r] for r in half[::-1][:-1]] + half, "trim", "Aero", False, False, 40)
    half = []
    for y in np.linspace(0, .84, 40):  # undertray, set back
        p = on_front(min(y, .80), .190)
        x = p.x + .045 + .05 * ease((y - .74) / .10)
        half.append([Vector((x, y, .182)), Vector((x + .004, y, .1420)), Vector((x + .030, y, .1330)), Vector((max(.60, x + .05), y, .1360))])
    loft("front_undertray", [[side_of(p, -1) for p in r] for r in half[::-1][:-1]] + half, "black_satin", "Aero", False, False, 40)
