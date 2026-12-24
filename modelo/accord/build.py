"""Builds the whole car: blender -b --factory-startup -P build.py -- <out.blend> [exterior | renders dir] [views]"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio
from kit import *  # noqa: F403
from looks import coordinates, materials
from surface import FRONT_AXLE, REAR_AXLE
from wheels import wheels


def on_front(y, z, h=0.):
    p = surf((-1, y, z), (1, 0, 0))
    return Vector(((p.x if p else .1) + h, y, z))


def on_rear(y, z, h=0.):
    p = surf((6, y, z), (-1, 0, 0))
    return Vector(((p.x if p else 4.6) + h, y, z))


def both(name, v, f, mat, col, angle=40):
    for s, nm in SIDES:
        add(f"{name}_{nm}", [tuple(p) for p in v] if s > 0 else flip(v), f, mat, col, angle)


def skin(rows, closed=True, caps=False):
    """Vertices and faces of a loft, for parts that exist on both sides."""
    n, v = len(rows[0]), [p for r in rows for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    return v, f + ([tuple(range(n)), tuple(range(len(v) - n, len(v)))] if caps else [])


# ---------------------------------------------------------------- outlines, measured in the photographs
SPLIT1 = [(2.762, 1.345), (2.722, 1.144), (2.686, .976), (2.656, .867), (2.638, .760), (2.643, .396), (2.643, .268)]  # front door to rear door
SPLIT2 = [(3.430, 1.330), (3.626, 1.012), (3.642, .988), (3.613, .905), (3.479, .775), (3.375, .600), (3.320, .480), (3.255, .345), (3.219, .293), (3.172, .268)]
CHROME = rounded([(1.536, .884), (1.694, .905), (1.840, .918), (2.279, .944), (2.686, .969), (3.004, .985), (3.618, 1.006), (3.945, 1.022), (4.108, 1.056), (3.955, 1.256),
                  (3.737, 1.284), (3.445, 1.302), (3.007, 1.321), (2.787, 1.328), (2.567, 1.328), (2.420, 1.321), (2.272, 1.306), (2.101, 1.265), (1.931, 1.187), (1.762, 1.082), (1.590, .945)],
                 [.006, .3, .3, .3, .3, .3, .3, .2, .035, .06, .3, .3, .3, .3, .3, .3, .3, .3, .3, .3, .05])
WINDOW = clip(outset(CHROME, -.013), (1.592, 1), (1.592, 0))  # without the front tip, where the inner edge would cross itself
PANES = []  # window outlines, filled while cutting, for the trim inside
GRILLE = rounded(sym([(.741, 0), (.745, .428), (.600, .343), (.576, .318), (.518, 0)]), [0, .010, .03, .03, .03, .03, .03, .010], 6)
MESH = rounded(sym([(.713, 0), (.716, .386), (.606, .322), (.592, .304), (.547, 0)]), [0, .008, .02, .02, .03, .02, .02, .008], 6)
HEAD = Facing((-.72, .69, 0))
HEADLIGHT = [(.672, .889, .797), (.478, .816, .773), (.324, .665, .753), (.226, .492, .741), (.169, .445, .680), (.179, .538, .626), (.289, .692, .655), (.447, .839, .690), (.560, .888, .712)]
INTAKE = rounded(sym([(.428, 0), (.424, .392), (.388, .428), (.318, .452), (.290, .455), (.282, 0)]), [0, .03, .03, .03, .012, .02, .012, .03, .03, .03], 5)
POCKET = rounded([(.396, .512), (.430, .528), (.427, .634), (.421, .702), (.392, .738), (.336, .765), (.301, .746), (.288, .705), (.283, .623), (.281, .535), (.289, .488)],
                 [.02, .015, .05, .03, .03, .015, .03, .03, .05, .03, .012], 5)
TAIL = Facing((.62, .78, 0))
LAMP_OUTER = [(4.243, .760, .930), (4.319, .715, .948), (4.411, .646, .949), (4.481, .594, .920), (4.556, .5985, .792), (4.422, .742, .789), (4.352, .777, .793)]
LAMP_INNER = rounded([(.919, .5755), (.898, .525), (.8855, .305), (.782, .346), (.788, .5835)], [.004, .08, .008, .010, .004], 5)
TAILGATE = [(.527, 0), (.525, .240), (.529, .530), (.560, .570), (.652, .573), (.784, .5915), (.916, .5825), (1.013, .562), (1.094, .546), (1.250, .512), (1.60, .500), (1.60, 0)]
REAR_GLASS = [(.9705, 0), (.979, .357), (.9975, .495), (1.028, .5425), (1.094, .5330), (1.262, .4955), (1.262, 0)]
SENSORS_F = ((.665, .575), (.345, .497))
SENSORS_R = ((.600, .505), (.235, .492))


# ---------------------------------------------------------------- body
def arch(ax, r):
    """Wheel arch: round, slightly wider towards the ground."""
    return [(ax + r * c * (1 + .5 * max(0, -d) ** 2), .322 + r * d) for c, d in ring(120, 1)]


def body():
    b = Body()
    b.cut(arch(FRONT_AXLE, .381), "y", .50, 1.3, both=True)
    b.cut(arch(REAR_AXLE, .359), "y", .50, 1.3, both=True)
    b.cut([(.02, -.1), (.02, .25), (.05, .232), (.10, .211), (.30, .197), (1.4, .1955), (3.7, .1965), (4.2, .218), (4.5, .278), (4.65, .300), (4.735, .335), (4.76, -.1)],
          "y", -1.2, 1.2, "undertray", "black_satin", "Body", gap=.0004, thick=.004)
    handle_bowls(b)
    front(b)
    glasshouse(b)
    doors(b)
    rear(b)
    return b.finish()


HANDLES = (("front", (2.348, .846), (2.600, .861)), ("rear", (3.262, .902), (3.504, .916)))


def handle_bowls(b):
    """Finger recess behind each door handle, then the chrome handle itself."""
    for nm, a, c in HANDLES:
        m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2 - .006)
        bowl = [(m[0] + x, m[1] + z + (x * .06)) for x, z in ring(48, .078, .037)]
        b.cut(bowl, "y", .5, 1.2, both=True)
        recess(f"handle_bowl_{nm}", [(x, side_y(x, z), z) for x, z in bowl], (0, -1, 0), .024, "paint", "paint", .62, True)
        rows = []
        for t in np.linspace(0, 1, 30):
            x, z = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
            e = math.sin(math.pi * min(1, max(0, t))) ** .45
            hz, out, y = .0045 + .0125 * e, .004 + .030 * e ** 1.2, side_y(x, z)
            back = max(-.002, out - .013 - .004 * e)
            rows.append([(x, y + out - .003, z + hz + .004 * e), (x, y + out, z + hz * .55 + .004 * e), (x, y + out * .97, z - hz * .5), (x, y + out - .004, z - hz), (x, y + back, z - hz * .9), (x, y + back, z + hz * .9 + .004 * e)])
        v, f = skin(rows, True, True)
        for s, sd in SIDES:
            bevel(add(f"door_handle_{nm}_{sd}", v if s > 0 else flip(v), f, "chrome", "Trim", 50), .0015)
        x, z = c[0] - .030, c[1] + .002
        if nm == "front":  # key hole of the driver's door
            revolve("door_lock", (x, -side_y(x, z) - .031, z), (0, -1, 0), [(.0085, -.004), (.0085, .0005), (.0072, .0012), (.0001, .0012)], "chrome_satin", "Trim", 24)


def front(b):
    # Openings first: their edges bound every panel around them
    for z, y in SENSORS_F:
        b.cut([(z + a, y + c) for a, c in ring(28, .0112)], "x", -.2, .60, both=True)
    b.cut(INTAKE, "x", -.2, .60)
    b.cut(POCKET, "x", -.2, .70, both=True)
    b.cut(GRILLE, "x", -.2, .60)
    lamp = rounded([HEAD.uv(p) for p in HEADLIGHT], [.010, .2, .2, .012, .006, .012, .2, .2, .03], 6)
    b.cut(None, None, 0, 0, "headlight_lens", "lens", "Lights", both=True, solid=HEAD.solid(lamp), thick=.0025, gap=.0014)
    b.cut([(-.2, .0), (.80, .0), (.80, .56), (.655, .625), (.613, .707), (.55, .725), (.35, .715), (.24, .7475), (-.2, .7475)], "y", -1.2, 1.2, "front_bumper", "paint", "Body", gap=.0014)
    hood = sym([(-.05, 0), (-.05, .60), (.27, .635), (.40, .715), (.55, .756), (.75, .778), (.95, .782), (1.15, .772), (1.285, .752)] + [(1.055 + .225 * (y / .745) ** 2.2, y) for y in np.linspace(.735, 0, 12)])
    b.cut(rounded(hood, .012, 5), "z", .62, 1.2, "bonnet", "paint", "Body", gap=.0018)
    headlight(lamp)
    grille()
    lower_front()


def headlight(rim):
    """Behind the clear lens: a bright housing, the xenon projector in the middle, reflectors on both sides and a ribbed strip."""
    lens, inner = [HEAD.at(u, z, -.0035) for u, z in rim], outset(rim, -.004)
    rows = [[HEAD.at(u, z, h) for u, z in outset(rim, g)] for g, h in ((-.0008, -.0045), (-.006, -.006), (-.0085, -.016))]
    both("headlight_bezel", *skin(rows), "chrome", "Lights")
    c = sum(lens, Vector()) / len(lens)
    w = [HEAD.at(u, z, -.016) for u, z in outset(rim, -.0085)]
    deep = [c - HEAD.d * .075 + (p - c - HEAD.d * (p - c).dot(HEAD.d)) * .90 + HEAD.d * min(0, (p - c).dot(HEAD.d)) * .8 for p in w]
    v, f = skin([w, deep])
    both("headlight_housing", v, f, "lamp_inner", "Lights")
    k = len(deep)
    both("headlight_floor", deep + [sum(deep, Vector()) / k], [(i, (i + 1) % k, k) for i in range(k)], "lamp_inner", "Lights")
    us = [p[0] for p in rim]
    u0, u1 = min(us), max(us)  # u grows away from the grille
    look = Vector((-.93, .36, 0)).normalized()

    def height(u):
        zs = [a[1] + (b_[1] - a[1]) * (u - a[0]) / (b_[0] - a[0]) for a, b_ in zip(inner, inner[1:] + inner[:1]) if (a[0] > u) != (b_[0] > u)]
        return min(zs), max(zs)

    def pod(name, t, r, h, prof, mat, dz=0., sides=48, caps=True):
        u = u1 + (u0 - u1) * t
        lo, hi = height(u)
        o = HEAD.at(u, (lo + hi) / 2 + dz, h)
        a = look.orthogonal().normalized()
        e = look.cross(a)
        v, f = skin([[o + (a * x + e * y) * q * r + look * d for x, y in ring(sides, 1)] for q, d in prof], True, caps)
        both(name, v, f, mat, "Lights")
    return pods(pod, height, u0, u1)


def pods(pod, height, u0, u1):
    # Projector: shroud, chrome ring and glass ball
    pod("headlight_shroud", .47, .043, -.030, [(1.0, -.035), (1.0, .004), (.93, .007), (.86, .000), (.80, -.020)], "lamp_dark")
    pod("headlight_ring", .47, .043, -.030, [(.88, -.010), (.88, .003), (.82, .006), (.77, .000), (.77, -.010)], "chrome")
    pod("headlight_projector", .47, .043, -.030, [(.77, -.006), (.72, .003), (.58, .011), (.38, .017), (.16, .0195), (.01, .020)], "lens_core")
    # High beam reflector towards the grille, clear one towards the wing
    for nm, t, r in (("inner", .245, .034), ("outer", .70, .024)):
        pod(f"headlight_reflector_{nm}", t, r, -.034, [(1.06, .010), (1.0, .012), (.92, -.004), (.66, -.018), (.36, -.026), (.02, -.026)], "chrome", caps=False)
        pod(f"headlight_bulb_{nm}", t, r, -.034, [(.27, -.026), (.27, -.006), (.18, -.001), (.01, .000)], "lens_core")
    # Ribbed strip along the lower edge
    for i, t in enumerate(np.linspace(.10, .40, 16)):
        u = u1 + (u0 - u1) * float(t)
        lo, hi = height(u)
        z0, z1 = lo + .004, lo + .016
        v = [HEAD.at(u + a, z, h) for a, h in ((-.0032, -.020), (0, -.014), (.0032, -.020)) for z in (z0, z1)]
        both(f"headlight_rib{i + 1}", v, [(0, 1, 3, 2), (2, 3, 5, 4)], "lens_flutes", "Lights")
    for i, t in enumerate(np.linspace(.80, .93, 7)):  # indicator flutes at the outer end
        u = u1 + (u0 - u1) * float(t)
        lo, hi = height(u)
        v = [HEAD.at(u + a, z, h) for a, h in ((-.0046, -.020), (0, -.012), (.0046, -.020)) for z in (lo + .003, hi - .003)]
        both(f"headlight_flute{i + 1}", v, [(0, 1, 3, 2), (2, 3, 5, 4)], "lens_flutes", "Lights")


def grille():
    """Chrome frame with a V-shaped lower edge, two blades on each side and the badge."""
    n = len(GRILLE)
    lerp = lambda t: [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t) for a, c in zip(GRILLE, MESH)]
    rows = [[on_front(y, z, h) for z, y in lerp(t)] for t, h in ((.02, .006), (.02, -.002), (.12, -.0055), (.45, -.0075), (.80, -.0045), (.96, .0015), (1.0, .010), (1.0, .040))]
    loft("grille_frame", rows, "chrome", "Trim", True, angle=50)
    rim = [on_front(y, z, .014) for z, y in lerp(1.01)]
    recess("grille_duct", rim, (1, 0, 0), .085, "black_satin", "black", .97)
    inner = [(y, z) for z, y in lerp(1.02)]
    bars("grille_louvres", inner, lambda y, z, d: on_front(y, z, .040 + d), np.arange(.560, .712, .0125), .0028, .020, "black_satin", "Aero")
    for k, (y1, z1, y0, z0) in enumerate(((.362, .6875, .060, .6555), (.334, .6410, .060, .6035))):
        rows = []
        for t in np.linspace(0, 1, 26):
            y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - .004 * math.sin(math.pi * t)
            q = .0080 - .0030 * t
            rows.append([on_front(y, z + dz * q, h) for dz, h in ((-1, .013), (-.85, .0085), (.1, .0065), (.85, .0085), (1, .013), (.95, .040), (-.95, .040))])
        both(f"grille_blade{k + 1}", *skin(rows, True, True), "chrome", "Trim")
    bx = on_front(0, .632, 0).x - .006
    honda("badge_front", lambda u, v, h: Vector((bx - h - (v * .30 if v < 0 else v * -.10) * .0 + (v + .0) * .24, u, .632 + v)), .118, .098, "Trim", True)


def honda(name, lay, w, h, col, plate_=False):
    """The Honda H, traced from a straight picture: a rounded trapezoid frame with a letter that opens towards the top."""
    k = lambda pts: [(x * w, y * h) for x, y in pts]
    outer = rounded(k([(-.40, -.5), (.40, -.5), (.5, .5), (-.5, .5)]), [.18 * h, .18 * h, .15 * h, .15 * h], 7)
    inner = rounded(k([(-.340, -.420), (.340, -.420), (.432, .425), (-.432, .425)]), [.13 * h, .13 * h, .10 * h, .10 * h], 7)
    plaque(f"{name}_frame", outer, [inner], lay, .0045, "chrome", col, .005)
    right = [(.115, -.420), (.100, -.150), (0, -.150)]
    half = [(.300, -.420), (.375, .425), (.205, .425), (.150, .060), (.110, .010), (0, .010)]
    letter = k([(-x, y) for x, y in [*right[:2]]][::1] + [(x, y) for x, y in right[:2]][::-1] + half[:5] + [(-x, y) for x, y in half[:5]][::-1])
    plaque(f"{name}_h", letter, [], lay, .0040, "chrome", col, .005)
    if plate_:
        loft(f"{name}_back", [[lay(*p, q) for p in outer] for q in (-.030, .0005)], "black", col, True, True)


def lower_front():
    lay = lambda y, z, d: on_front(y, z, .012 + d)
    ring_ = [on_front(y, z, .0005) for z, y in INTAKE]
    recess("intake_duct", ring_, (1, 0, 0), .10, "black_satin", "black", .97)
    poly = [(y * .995, .355 + (z - .355) * .985) for z, y in INTAKE]
    bars("intake_bars", poly, lay, np.arange(.298, .424, .0205), .0062, .024, "black_satin", "Aero", .002)
    for i, y in enumerate(np.linspace(-.405, .405, 10)):
        v, f = prism([(z, y + a) for z, a in ((.292, -.0022), (.418 if abs(y) < .39 else .402, -.0022), (.418 if abs(y) < .39 else .402, .0022), (.292, .0022))], "x", 0, 1)
        add(f"intake_post{i + 1}", [on_front(yy, z, .016 + .020 * x) for x, yy, z in v], f, "black_satin", "Aero")
    # Side pockets with the round fog lamps
    rim = [on_front(y, z, .0005) for z, y in POCKET]
    recess("fog_pocket", rim, (.86, -.50, 0), .070, "black_satin", "black_satin", .93, True)
    q = [(y, z) for z, y in POCKET]
    for s, nm in SIDES:
        inside_ = clip(q, (.642, 1), (.642, 0)) if False else [(min(y, .640), z) for y, z in q]
        bars(f"fog_bars_{nm}", inside_, lambda y, z, d, s=s: (lambda p: (p.x, s * p.y, p.z))(on_front(y, z, .016 + d)), (.312, .340, .368, .396), .0055, .022, "black_satin", "Aero")
    c, w = on_front(.697, .350, .030), Vector((-.90, .43, 0)).normalized()
    for s, nm in SIDES:
        o, a = Vector((c.x, s * c.y, c.z)), Vector((w.x, s * w.y, 0))
        revolve(f"fog_bezel_{nm}", o, a, [(.050, -.030), (.050, .001), (.046, .004), (.039, .002), (.037, -.008), (.037, -.030)], "black_satin", "Lights", 64)
        e, g = a.orthogonal().normalized(), a.cross(a.orthogonal().normalized())
        loft(f"fog_bowl_{nm}", [[o + (e * x + g * y) * r + a * h for x, y in ring(48, 1)] for r, h in ((.036, -.002), (.0335, -.006), (.024, -.021), (.010, -.027), (.0002, -.027))], "chrome", "Lights", True)
        revolve(f"fog_bulb_{nm}", o, a, [(.0085, -.026), (.0085, -.011), (.005, -.008), (.0001, -.008)], "chrome_satin", "Lights", 24)
        revolve(f"fog_lens_{nm}", o, a, [(.0368, -.004), (.0368, .0005), (.030, .004), (.018, .0065), (.0001, .0075), (.0001, .0055), (.018, .0045), (.030, .002), (.0350, -.004)], "lens", "Lights", 48)
    # Bright strip: along the lower lip, up around the fog lamps
    lower = [(0, .2520), (.20, .2525), (.390, .2560), (.440, .2550), (.594, .2610), (.703, .2645), (.746, .2770), (.772, .2985), (.792, .3340)]
    upper = [(0, .2745), (.20, .2770), (.390, .2830), (.440, .2765), (.594, .2770), (.703, .2835), (.744, .2985), (.760, .3180), (.767, .3355)]
    lo, up = curve([(y, z, 0) for y, z in lower], 8), curve([(y, z, 0) for y, z in upper], 8)
    rows = []
    for a, c_ in zip(lo, up):
        rows.append([on_front(*a.lerp(c_, t)[:2], h) for t, h in ((0, .002), (.03, -.0030), (.35, -.0060), (.8, -.0060), (.97, -.0035), (1, .0140))])
    v, f = skin(rows, True, True)
    both("bumper_strip", v, f, "chrome", "Trim")
    # A second, short sweep starts at the inner corner of each pocket
    rows = []
    for t in np.linspace(0, 1, 18):
        y, z, q = .462 + .115 * t, .2860 + .0035 * t + .010 * t * t, .0065 * (1 - t) + .0012
        rows.append([on_front(y, z + d * q, h) for d, h in ((-1, .008), (-.7, .000), (.7, .000), (1, .008))])
    both("bumper_sweep", *skin(rows, True, True), "chrome", "Trim")
    sensors("front", SENSORS_F, lambda y, z: on_front(y, z), -1)
    # Covers of the headlamp washers, flush in the bumper
    d = Facing((-.80, .60, 0))
    u, z = d.uv(on_front(.560, .588))
    poly = rounded([(u - .030, z - .012), (u + .030, z - .004), (u + .030, z + .012), (u - .030, z + .004)], .004, 5)
    ring_ = outset(poly, .0012)
    for g, nm in ((poly, "washer_gap"),):
        rows = [[d.at(a, b_, .0005) for a, b_ in q_] for q_ in (g, ring_)]
        both(nm, *skin(rows), "decal", "Body")
    number_plate("front", lambda y, z, h: Vector((on_front(0, .44).x - .020 - h + .55 * y * y, y, z)), .441, -1)


def sensors(name, spots, on, s0):
    for i, (z, y) in enumerate(spots):
        p, a, c = on(y, z), on(y + .01, z), on(y, z + .01)
        n = (a - p).cross(c - p).normalized()
        n = n if n.x * s0 > 0 else -n
        for s, nm in SIDES:
            revolve(f"parking_sensor_{name}{i + 1}_{nm}", (p.x, s * p.y, p.z), (n.x, s * n.y, n.z), [(.0112, -.010), (.0112, -.0002), (.0098, .0006), (.0094, -.0004), (.0088, .0006), (.0001, .0010)], "paint", "Trim", 28)


# Accord script, traced from the display plate in the 2014 catalogue (picture units, baseline at 0, capitals 130 high)
A_OUT = [(0, 0), (53, 0), (93, 30), (150, 30), (146, 0), (191, 0), (223, 131), (120, 131), (104, 124)]
A_HOLE = [(119, 55), (157, 55), (171, 113), (165, 113)]
SCRIPT = [[(332, 88), (252, 88), (226, 11), (314, 11)], [(436, 88), (355, 88), (330, 11), (416, 11)], [(490, 11), (437, 11), (459, 88), (542, 88), (520, 11), (490, 11)],
          [(553, 0), (577, 88), (640, 88)], [(752, 128), (724, 11), (648, 11), (670, 88), (740, 88)]]


def accord(name, lay, width, mat, col, t=.0015):
    k = width / 752
    q = .823 * k  # the plate is seen slightly from the side
    to = lambda p: ((p[0] - 376) * k, p[1] * q * 1.0)
    plaque(f"{name}_A", rounded([to(p) for p in A_OUT], 4 * k, 4), [[to(p) for p in A_HOLE]], lay, t, mat, col, .012 * width / .21 + .002)
    for i, st in enumerate(SCRIPT):
        pts = [Vector(to(p)) for p in st]
        path = rounded_path(pts, 18 * k, 4 * k)
        rows = []
        for j, p in enumerate(path):
            a, b_ = path[max(j - 1, 0)], path[min(j + 1, len(path) - 1)]
            if i == 2 and j in (0, len(path) - 1):
                a, b_ = path[-2], path[1]
            d = (b_ - a).normalized()
            n = Vector((-d.y, d.x)) * 11.5 * k
            rows.append([lay(*(p + n * x), h) for x, h in ((-1, 0), (-1, t * .75), (-.85, t), (.85, t), (1, t * .75), (1, 0))])
        loft(f"{name}_{i + 2}", rows, mat, col, True, True, 50)


def number_plate(name, lay, z, s):
    """Display plate as in the catalogue, European size."""
    poly = rounded([(-.26, -.055), (.26, -.055), (.26, .055), (-.26, .055)], .008, 5)
    at = lambda y, v, h: lay(y, z + v, h)
    plaque(f"plate_{name}", poly, [], at, .004, "plate", "Trim", .03)
    loft(f"plate_holder_{name}", [[at(y, v, h) for y, v in outset(poly, g)] for g, h in ((.004, -.012), (.004, .0045), (.001, .0052), (.0005, .0035))], "black_satin", "Trim", True)
    accord(f"plate_script_{name}", lambda u, v, h: at(-s * -u if s > 0 else -u, v - .026, .0040 + h), .400, "plate_text", "Trim", .0006)


# ---------------------------------------------------------------- glass
def glasshouse(b):
    base = lambda y, x0: x0 + .215 * (y / .70) ** 2.2
    cowl = sym([(base(y, 1.040), y) for y in np.linspace(0, .752, 10)] + [(1.420, .700)] + [(base(y, 1.165), y) for y in np.linspace(.690, 0, 10)])
    screen = [(base(y, 1.150), y) for y in np.linspace(0, .672, 14)] + [(1.500, .642), (1.671, .6155), (1.80, .601), (1.93, .588)] + [(1.925 + .070 * (y / .57) ** 2, y) for y in np.linspace(.565, 0, 12)]
    screen = rounded(sym(screen), .022, 4)
    b.cut(screen, "z", .80, 1.5, "windscreen", "glass", "Glass", thick=.005)
    b.cut(outset(screen, .010), "z", .80, 1.5, "windscreen_trim", "trim", "Glass", gap=.0008, thick=.005)
    b.cut(cowl, "z", .80, 1.2, "cowl", "black_satin", "Body", gap=.0006, thick=.004)
    bpy.data.objects["cowl"].location.z = -.008
    roof = rounded([(2.205, -.468), (2.705, -.468), (2.705, .468), (2.205, .468)], .055, 8)
    b.cut(roof, "z", 1.2, 1.5, "sunroof", "glass_dark", "Glass", thick=.005, gap=.001)
    b.cut(outset(roof, .009), "z", 1.2, 1.5, "sunroof_seal", "black_satin", "Glass", thick=.010, gap=.0006)
    band = lambda poly, lay, a, z: [[lay(*p, z) for p in outset(resample(poly, .02), g)] for g in (a, 0, -.012)]
    loft("windscreen_frit", band(screen, lambda x, y, h: lift((x, y, top_z(x, y)), h), .020, -.0085), "black", "Glass", True)
    loft("sunroof_frit", band(roof, lambda x, y, h: lift((x, y, top_z(x, y)), h), .016, -.0135), "black", "Glass", True)
    line = lambda pts, d: [(x + d, z) for x, z in pts]
    # Side windows: every pane is the chrome outline clipped between two slanted lines
    s1, s2 = SPLIT1[:3], SPLIT2[:2]
    lo, hi = (s1[2], s1[0]), ((s2[1][0], s2[1][1]), (s2[0][0], s2[0][1]))

    def pane(name, mat, left=None, right=None, thick=.004):
        p = WINDOW
        if left:
            p = clip(p, left[1], left[0])
        if right:
            p = clip(p, right[0], right[1])
        b.cut(p, "y", .3, 1.2, name, mat, "Glass", both=True, gap=.0012, thick=thick)
        if mat.startswith("glass"):
            PANES.append(p)
    move = lambda l, d: ((l[0][0] + d, l[0][1]), (l[1][0] + d, l[1][1]))
    sail = ((1.800, .80), (1.768, 1.2))
    pane("mirror_sail", "black_satin", right=sail)
    pane("front_door_glass", "glass", left=sail, right=move(lo, -.075))
    pane("b_pillar_front", "trim", left=move(lo, -.075), right=lo)
    pane("b_pillar_rear", "trim", left=lo, right=move(lo, .062))
    pane("rear_door_glass", "glass_dark", left=move(lo, .062), right=move(hi, -.022))
    pane("c_pillar", "trim", left=move(hi, -.022), right=move(hi, .016))
    pane("quarter_glass", "glass_dark", left=move(hi, .016))
    b.cut(CHROME, "y", .3, 1.2, "window_seal", "black_satin", "Trim", both=True, gap=.0004, thick=.008)
    rows = []
    for t, h in ((.0, -.002), (.02, .0022), (.18, .0046), (.5, .0056), (.82, .0046), (.98, .0020), (1., -.002)):
        rows.append([lift((x, side_y(x, z), z), h) for x, z in outset(CHROME, -.013 * t)])
    both("window_frit", *skin(band(CHROME, lambda x, z, h: lift((x, side_y(x, z), z), h), .008, -.0105)), "black", "Glass", 60)
    both("window_chrome", *skin(rows), "chrome", "Trim", 60)


def doors(b):
    f = [(1.470, .268), (1.472, .404), (1.484, .746), (1.512, .850), (1.538, .892), (1.70, .925), (2.686, .990)] + SPLIT1[2:]
    b.cut(rounded(f, [.02, .1, .1, .03, .01, .01, .01, .05, .05, .1, .1, .02], 5), "y", .5, 1.2, "front_door", "paint", both=True, origin=(1.50, .85, .5))
    r = SPLIT1[2:][::-1] + [(3.0, 1.0), (3.60, 1.030)] + SPLIT2[1:]
    b.cut(rounded(r, [.02, .1, .1, .05, .05, .01, .01, .01, .01, .04, .08, .15, .15, .1, .05, .02], 6), "y", .5, 1.2, "rear_door", "paint", both=True, origin=(2.66, .85, .5))
    flap = rounded([(3.681, .826), (3.861, .826), (3.861, .970), (3.681, .970)], .032, 7)
    b.cut(flap, "y", -1.2, -.5, "fuel_flap", "paint", "Body", gap=.0014)


# ---------------------------------------------------------------- rear
def rear(b):
    for z, y in SENSORS_R:
        b.cut([(z + a, y + c) for a, c in ring(28, .0112)], "x", 4.0, 5, both=True)
    lamp = rounded([TAIL.uv(p) for p in LAMP_OUTER], [.008, .15, .15, .006, .006, .15, .02], 6)
    b.cut(None, None, 0, 0, "tail_lamp_outer", "lens_red", "Lights", both=True, solid=TAIL.solid(lamp), thick=.004, gap=.0012)
    # Plate recess between the inner lamps
    pocket = rounded(sym([(.8800, 0), (.8795, .292), (.735, .352), (.728, 0)]), [0, .010, .016, .016, .010] if False else .010, 5)
    b.cut(pocket, "x", 4.0, 5)
    rim = [on_rear(y, z) for z, y in pocket]
    recess("plate_recess", rim, (-1, 0, 0), .020, "paint", "paint", .985)
    b.cut(LAMP_INNER, "x", 4.0, 5, "tail_lamp_inner", "lens_red", "Lights", both=True, thick=.004, gap=.0012)
    glass = rounded(sym(REAR_GLASS), .020, 5)
    b.cut(glass, "x", 4.0, 5, "rear_window", "glass_dark", "Glass", thick=.004)
    b.cut(outset(glass, .007), "x", 4.0, 5, "rear_window_trim", "trim", "Glass", gap=.0008, thick=.005)
    loft("rear_window_frit", [[lift(on_rear(y, z), -.0075) for z, y in outset(resample(glass, .02), g)] for g in (.018, 0, -.012)], "black", "Glass", True)
    b.cut(rounded(sym(TAILGATE), .012, 5), "x", 4.105, 5, "tailgate", "paint", "Body", gap=.0018)
    valance = rounded(sym([(.4530, 0), (.4500, .346), (.4400, .560), (.4180, .634), (.378, .661), (.304, .674), (.10, .680), (.10, 0)]), .05, 5)
    refl = [(.386, .450), (.4055, .450), (.4015, .607), (.3835, .607)]
    b.cut(rounded(refl, .006, 5), "x", 4.0, 5, "rear_reflector", "reflector_red", "Lights", both=True, gap=.001, thick=.005)
    b.cut(valance, "x", 4.2, 5, "rear_valance", "black_satin", "Aero", gap=.0004)
    b.cut([(3.98, .0), (3.98, .655), (4.208, .657), (4.281, .668), (4.350, .792), (4.9, .80), (4.9, .0)], "y", -1.2, 1.2, "rear_bumper", "paint", "Body", gap=.0014)
    tail_lamps(lamp)
    # Edge of the black lower panel: a narrow raised lip
    half = [(y, z) for z, y in valance[: len(valance)] if y >= 0 and z > .29]
    half = sorted(set((round(y, 5), round(z, 5)) for y, z in half), key=lambda p: (p[0], -p[1]))
    path = [on_rear(y, z) for y, z in resample_open(half, .02)]
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = (lift(p, .01) - lift(p, 0)).normalized()
        w = t.cross(n) * .0055
        rows.append([p - w - n * .003, p - w * .8 + n * .003, p + w * .8 + n * .003, p + w - n * .003])
    both("valance_lip", *skin(rows, True, True), "black_satin", "Aero")
    sensors("rear", SENSORS_R, lambda y, z: on_rear(y, z), 1)
    px = on_rear(0, .80).x
    number_plate("rear", lambda y, z, h: Vector((px - .012 + h - .30 * y * y, y, z)), .8025, 1)
    for s, nm in SIDES:  # plate lamps under the garnish
        slab(f"plate_lamp_{nm}", [(px - .030, s * .10 - .018), (px - .008, s * .10 - .018), (px - .008, s * .10 + .018), (px - .030, s * .10 + .018)], "z", .872, .879, "lens_flutes", "Lights", .001)
    c, up = on_rear(0, .926), (on_rear(0, .950) - on_rear(0, .902)).normalized()
    out = Vector((0, 1, 0)).cross(up)
    out = out if out.x > 0 else -out
    honda("badge_rear", lambda u, v, h: c + Vector((0, -u, 0)) + up * v + out * (h + .0015 - (.004 if h == 0 else 0)), .082, .068, "Trim")
    # Script on the left of the tailgate, as read from behind
    accord("badge_accord", lambda u, v, h: on_rear(-.384 + u, .912 + v + (u * .035), h), .205, "chrome", "Trim", .0022)


def resample_open(pts, step):
    out = [pts[0]]
    for a, c in zip(pts, pts[1:]):
        k = max(1, math.ceil(math.dist(a, c) / step))
        out += [(a[0] + (c[0] - a[0]) * i / k, a[1] + (c[1] - a[1]) * i / k) for i in range(1, k + 1)]
    return out


def tail_lamps(rim):
    """Red lenses with raised rings, a clear oval with the indicator outside and the reversing light inside."""
    us = [p[0] for p in rim]
    u0, u1 = min(us), max(us)
    z0 = .8425
    um = u0 + (u1 - u0) * .47

    def disc(name, u, z, a, e, h, mat, dome=.002):
        rows = [[TAIL.at(u + x * a * k, z + y * e * k + x * a * k * .10, hh) for x, y in ring(40, 1)] for k, hh in ((1.0, -.001), (.97, h), (.80, h + dome * .6), (.4, h + dome), (.02, h + dome))]
        both(name, *skin(rows, True, True), mat, "Lights")
    disc("tail_indicator_frame", um, z0, .058, .0275, .0008, "chrome_satin", .0004)
    disc("tail_indicator", um, z0, .054, .0245, .0014, "lens_flutes")
    disc("tail_indicator_bulb", um, z0, .018, .013, .0038, "indicator", .0010)
    for i, k in enumerate((.90, .72)):  # contour lines moulded into the lens
        c = (sum(us) / len(us), sum(p[1] for p in rim) / len(rim))
        path = [TAIL.at(c[0] + (u - c[0]) * k, c[1] + (z - c[1]) * k, .0004) for u, z in rim]
        for s, nm in SIDES:
            tube(f"tail_contour{i + 1}_{nm}", [(p.x, s * p.y, p.z) for p in path], .0013, "light_red", "Lights", 6, True)
    # Housings behind the glass: side walls, a stepped floor and round reflectors
    c = (sum(us) / len(us), sum(p[1] for p in rim) / len(rim))
    sc = lambda k: [(c[0] + (u - c[0]) * k, c[1] + (z - c[1]) * k) for u, z in rim]
    both("tail_housing_outer", *skin([[TAIL.at(*p, h) for p in sc(k)] for k, h in ((1.0, -.0045), (.96, -.030), (.70, -.030), (.68, -.022), (.40, -.022), (.38, -.030), (.02, -.030))]), "lamp_inner", "Lights", 30)
    q = (sum(p[1] for p in LAMP_INNER) / len(LAMP_INNER), sum(p[0] for p in LAMP_INNER) / len(LAMP_INNER))
    sc = lambda k: [(q[0] + (y - q[0]) * k, q[1] + (z - q[1]) * k) for z, y in LAMP_INNER]
    both("tail_housing_inner", *skin([[on_rear(y, z, h) for y, z in sc(k)] for k, h in ((1.0, -.0045), (.96, -.030), (.02, -.030))]), "lamp_inner", "Lights", 30)
    for i, (y, w) in enumerate(((.525, .021), (.400, .034))):
        rows = [[on_rear(y + a * w * k, (.862 if i else .852) + e * .018 * k, h) for a, e in ring(32, 1)] for k, h in ((1.0, -.029), (1.0, -.010), (.90, -.010), (.60, -.022), (.02, -.026))]
        both(f"tail_reflector{i + 1}", *skin(rows), "lamp_inner", "Lights", 30)
    lamp = rounded([(.800, .362), (.800, .475), (.827, .475), (.827, .350)], .005, 4)
    for s, nm in SIDES:
        sheet(f"reversing_light_{nm}", lamp, [], lambda z, y, s=s: (lambda p: (p.x, s * p.y, p.z))(on_rear(y, z, .0012)), "lens_flutes", "Lights", .008)
    frame = [[on_rear(y, z, h) for z, y in outset(lamp, g)] for g, h in ((0, .0016), (.004, .0016), (.005, -.001))]
    both("reversing_frame", *skin(frame), "chrome_satin", "Lights")
    for i, z in enumerate((.838, .857, .876)):
        path = [on_rear(y, z + .06 * max(0, y - .47), .0004) for y in np.linspace(.350, .560, 12)]
        for s, nm in SIDES:
            tube(f"tail_rib{i + 1}_{nm}", [(p.x, s * p.y, p.z) for p in path], .0012, "light_red", "Lights", 6)


# ---------------------------------------------------------------- parts on the body
def spoiler():
    rows, w = [], .532
    for y in np.linspace(-w, w, 49):
        q = abs(y) / w
        tip = 4.338 - .125 * q ** 2.6
        z1 = 1.2700 - .006 * q ** 2
        x0 = 4.108
        a = Vector((x0, y, top_z(x0, y) + .0004))
        slope = (top_z(x0, y) - top_z(x0 - .06, y)) / .06
        top = []
        for t in np.linspace(0, 1, 10):
            x = x0 + (tip - x0) * t
            c = a.z + slope * (x - x0)
            top.append(Vector((x, y, c * (1 - t * t) + z1 * t * t if t < 1 else z1)))
        under = [Vector((tip + .0015, y, z1 - .008)), Vector((tip - .003, y, z1 - .022)), Vector((tip - .05, y, z1 - .026))]
        p = on_rear(y, 1.232, -.004)
        rows.append(top + under + [Vector((min(p.x, tip - .06), y, 1.236)), Vector((min(p.x, tip - .06) - .05, y, 1.236)), Vector((x0, y, a.z - .02))])
    bevel(loft("spoiler", rows, "paint", "Aero", True, True, 40), .002)
    light = [[(4.338 - .125 * (abs(y) / w) ** 2.6 + h, y, 1.2700 - dz) for h, dz in ((-.012, .0045), (.0022, .0055), (.0002, .0195), (-.012, .0205))] for y in np.linspace(-.150, .150, 14)]
    loft("brake_light_high", light, "lamp_red", "Lights", True, True)


def rails():
    """Silver rails that end in the roof, with black feet in the two gaps."""
    pts = [(2.300, .560, 1.330), (2.345, .558, 1.366), (2.420, .555, 1.408), (2.520, .550, 1.428), (2.763, .540, 1.4355), (3.252, .519, 1.420), (3.739, .487, 1.388), (3.900, .475, 1.369), (3.985, .467, 1.345), (4.045, .461, 1.312)]
    path = curve(pts, 10)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = Vector((0, 1, 0)).cross(t)
        n = n if n.z > 0 else -n
        e = min(1, .55 + i / 14, .55 + (len(path) - 1 - i) / 14)
        g = 1.5 - .5 * e
        rows.append([p + Vector((0, c * .0155, 0)) + n * d * .0125 * g for c, d in ((-1, -.6), (-1, .3), (-.7, .85), (0, 1.05), (.7, .85), (1, .3), (1, -.6), (.6, -1), (-.6, -1))])
    v, f = skin(rows, True, True)
    both("roof_rail", v, f, "silver", "Trim")
    for k, (x0, x1) in enumerate(((3.330, 3.400), (3.830, 3.985))):
        rows = []
        for x in np.linspace(x0, x1, 8):
            i = min(range(len(path)), key=lambda j: abs(path[j].x - x))
            p = path[i]
            z = top_z(x, p.y)
            rows.append([(x, p.y - .013, z - .004), (x, p.y - .012, p.z - .008), (x, p.y + .012, p.z - .008), (x, p.y + .013, z - .010)])
        both(f"rail_foot{k + 1}", *skin(rows, True, True), "black_satin", "Trim")
    # Joint between roof and side panel, a black strip under the rails
    seam("roof_ditch", [(x, y, 1.4) for x, y in ((2.045, .590), (2.30, .580), (2.76, .562), (3.25, .541), (3.74, .510), (4.02, .487), (4.10, .480))], "black_satin", "Trim", .009)


def mirrors():
    n, rows, back = 40, [], []
    for t in np.linspace(0, 1, 22):
        y = .853 + .202 * t
        e = min(1, (max(0, 1 - ((t - .46) / .545) ** 2)) ** .33)
        cx, cz = 1.758 + .052 * t ** 1.6, .990 + .006 * math.sin(math.pi * t)
        hx, hz = .066 * e + .003, (.059 - .010 * t) * e + .003
        r = []
        for x, z in ring(n, 1):
            x, z = math.copysign(abs(x) ** .72, x), math.copysign(abs(z) ** .66, z)
            r.append(Vector((min(cx + x * hx, cx + .046 * e + .001), y, cz + z * hz)))
        rows.append(r)
    v, f = skin(rows, True, True)
    up = [q for q in f[:-2] if sum(v[i].z for i in q) / 4 > .962 + .010 * (v[q[0]].y - .85) / .2]
    low = [q for q in f if q not in up]
    both("mirror_cap", v, up, "paint", "Trim", 50)
    both("mirror_base", v, low, "black_satin", "Trim", 50)
    # Glass on the flat rear face
    glass = rounded([(.880, .944), (1.034, .950), (1.038, 1.020), (1.000, 1.032), (.884, 1.036)], .018, 6)
    pts = [Vector((1.758 + .052 * ((y - .853) / .202) ** 1.6 + .0462, y, z)) for y, z in glass]
    k = len(pts)
    both("mirror_glass", pts + [p + Vector((.0012, 0, 0)) for p in pts], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], "mirror", "Glass")
    # Turn signal in the front edge
    strip = []
    for t in np.linspace(.42, .97, 18):
        i = t * 21
        a, c = rows[int(i)], rows[min(int(i) + 1, 21)]
        q = [p.lerp(o, i - int(i)) for p, o in zip(a, c)]
        cx = sum(p.x for p in q) / n
        fr = [p for p in q if p.x < cx]
        m = min(fr, key=lambda p: abs(p.z - .972))
        strip.append([m + Vector((-.0022, .001, d)) for d in (-.0055, .0055)] + [m + Vector((.006, 0, d)) for d in (.0065, -.0065)])
    both("mirror_indicator", *skin(strip, True, True), "lens_flutes", "Lights")
    # Foot on the door
    rows = []
    for t in np.linspace(0, 1, 10):
        y = .790 + .095 * t
        hx, hz = .070 - .024 * t, .020 - .004 * t
        rows.append([Vector((1.735 + .016 * t + x * hx, y, .930 + .030 * t + z * hz)) for x, z in ring(28, 1)])
    both("mirror_foot", *skin(rows, True, True), "black_satin", "Trim", 50)


def blade(name, pts, on, col="Trim"):
    """Wiper: arm, joint and flat blade that follows the glass."""
    path = curve([on(*p, .012) for p in pts], 8)
    tube(name, path, .0042, "black_satin", col, 8)


def wipers():
    on = lambda x, y, h: Vector((x, y, top_z(x, y) + h))
    base = lambda y, x0: x0 + .215 * (abs(y) / .70) ** 2.2
    for nm, p0, y0, y1 in (("driver", (1.150, -.600 + .02), -.66, .02), ("passenger", (1.115, .010 + .06), .02, .60)):
        ys = np.linspace(y0, y1, 24)
        lead = lambda y: base(y, 1.172 if nm == "passenger" else 1.182)
        rows = [[on(lead(y) + dx, y, h) for dx, h in ((-.007, .010), (-.004, .017), (.004, .017), (.007, .010), (.001, .0015), (-.001, .0015))] for y in ys]
        loft(f"wiper_blade_{nm}", rows, "black_satin", "Trim", True, True)
        ym = (y0 + y1) / 2
        q = on(lead(ym), ym, .020)
        s = Vector((p0[0], p0[1], top_z(*p0) + .010))
        tube(f"wiper_arm_{nm}", curve([s, s.lerp(q, .3) + Vector((0, 0, .012)), s.lerp(q, .75) + Vector((0, 0, .008)), q], 6), .0055, "black_satin", "Trim", 10)
        revolve(f"wiper_pivot_{nm}", s, (0, 0, 1), [(.014, -.020), (.014, .006), (.010, .011), (.0001, .011)], "black_satin", "Trim", 24)
    # Rear wiper: rests to the left, pivot just above the lower edge of the glass
    p = on_rear(.030, .992, .014)
    zs = lambda y: .992 + .036 * ((.03 - y) / .34) ** .8 if y < .03 else .992
    arm = [on_rear(y, zs(y), .020) for y in np.linspace(.03, -.21, 10)]
    tube("rear_wiper_arm", arm, .0062, "black_satin", "Trim", 10)
    rows = [[on_rear(y, zs(y) + dz, h) for dz, h in ((-.006, .008), (-.004, .015), (.004, .015), (.006, .008), (.001, .001), (-.001, .001))] for y in np.linspace(-.055, -.345, 16)]
    loft("rear_wiper_blade", rows, "black_satin", "Trim", True, True)
    revolve("rear_wiper_pivot", p, (1, 0, .3), [(.015, -.016), (.015, .012), (.011, .017), (.0001, .018)], "black_satin", "Trim", 32)
    # Short aerial at the rear of the roof
    s = Vector((3.935, 0, top_z(3.935, 0)))
    revolve("aerial_foot", s, (0, 0, 1), [(.017, -.003), (.015, .006), (.009, .012), (.005, .016), (.0001, .016)], "black_satin", "Trim", 32)
    tube("aerial", [s + Vector((0, 0, .012)), s + Vector((.060, 0, .040)), s + Vector((.110, 0, .072))], .0030, "black_satin", "Trim", 10)


def housings():
    """Closed liners inside the wheel arches."""
    for nm, ax, r, y0 in (("front", FRONT_AXLE, .384, .60), ("rear", REAR_AXLE, .362, .645)):
        line = [p for p in arch(ax, r + .001) if p[1] > .205]
        line = sorted(line, key=lambda p: math.atan2(p[1] - .15, p[0] - ax))
        rows = [[Vector((x, side_y(x, max(z, .215)) - .009, z)) for x, z in line], [Vector((x, side_y(x, max(z, .215)) - .030, z)) for x, z in line], [Vector((x, y0, z)) for x, z in line]]
        v, f = skin(rows, False)
        k = len(line)
        both(f"wheel_housing_{nm}", v, f + [tuple(range(2 * k, 3 * k))], "black", "Body", 60)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    body()
    for part in (spoiler, rails, mirrors, wipers, housings, wheels):
        part()
    if "exterior" not in args:  # quick build while working on the body
        from interior import interior
        interior(PANES, honda)
    coordinates()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.materials.remove(MATS["cut"])
    studio.setup(1300, 740, 64)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("STATS objects", len(bpy.data.objects), "triangles", tris, "EMPTY", [o.name for o in bpy.data.objects if o.type == "MESH" and not len(o.data.polygons)])
    if len(args) > 1 and args[1] != "exterior":
        studio.render(args[1], (args[2] if len(args) > 2 else ",".join(studio.VIEWS)).split(","))
        studio.aim(*studio.VIEWS["front34"])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


main()
