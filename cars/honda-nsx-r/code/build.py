"""Builds the whole NSX-R: blender -b --factory-startup -P build.py -- <out.blend> [exterior | renders dir] [views]"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio
from kit import *  # noqa: F403
from kit import MATS, MASTER
from looks import coordinates, materials
from surface import FRONT_AXLE, REAR_AXLE
from wheels import HONDA_H, nsx_r, wheels


def on_front(y, z, h=0.):
    p = surf((-1, y, z), (1, 0, 0))
    return Vector(((p.x if p else .1) + h, y, z))


def on_rear(y, z, h=0.):
    p = surf((6, y, z), (-1, 0, 0))
    return Vector(((p.x if p else 4.3) + h, y, z))


def on_top(x, y, h=0.):
    return lift((x, y, top_z(x, y)), h) if h else Vector((x, y, top_z(x, y)))


def on_side(x, z, h=0.):
    p = Vector((x, side_y(x, z), z))
    return lift(p, h) if h else p


def both(name, v, f, mat, col, angle=40):
    return [add(f"{name}_{nm}", [tuple(p) for p in v] if s > 0 else flip(v), f, mat, col, angle) for s, nm in SIDES]


def skin(rows, closed=True, caps=False):
    """Vertices and faces of a loft, for parts that exist on both sides."""
    n, v = len(rows[0]), [p for r in rows for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    return v, f + ([tuple(range(n)), tuple(range(len(v) - n, len(v)))] if caps else [])


def ease(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)


def swap(poly):
    return [(b, a) for a, b in poly]


def pair_sheet(name, outer, holes, lay, mat, col, step):
    for s, nm in SIDES:
        sheet(f"{name}_{nm}", outer, holes, lambda a, b, s=s: (lambda p: (p[0], s * p[1], p[2]))(lay(a, b)), mat, col, step)


# ---------------------------------------------------------------- outlines, traced in nine photographs of the same car
# Side view (x, z)
FRAME = [(2.699, .8145), (2.641, .908), (2.563, 1.096), (2.457, 1.103), (2.250, 1.108), (2.094, 1.098), (1.975, 1.059), (1.874, 1.002), (1.775, .935), (1.676, .853), (1.576, .786), (1.491, .7455),
         (1.682, .748), (1.816, .752), (2.041, .775), (2.262, .794), (2.538, .809)]
GLASS = [(2.548, .8255), (2.585, .885), (2.600, .930), (2.585, .985), (2.549, 1.0845), (2.456, 1.0905), (2.250, 1.0955), (2.097, 1.0855), (1.980, 1.0475), (1.881, .991), (1.783, .9245), (1.684, .8425), (1.655, .8150), (1.700, .7680), (1.937, .786), (2.142, .7985), (2.364, .8145)]
DOOR = [(1.491, .760), (1.446, .736), (1.389, .711), (1.351, .660), (1.332, .589), (1.328, .472), (1.340, .414), (1.367, .276), (1.393, .224), (1.520, .224), (2.414, .229), (2.505, .257), (2.574, .314), (2.620, .370), (2.673, .469),
        (2.714, .585), (2.734, .677), (2.738, .737), (2.729, .8155), (2.60, .87), (1.60, .775)]
SCOOP = [(2.752, .6435), (2.937, .636), (2.952, .595), (2.931, .534), (2.900, .465), (2.848, .404), (2.756, .386), (2.700, .392), (2.722, .480), (2.742, .560)]
FLAP = [(2.975, .797), (3.122, .795), (3.100, .735), (3.073, .694), (2.925, .687), (2.948, .755)]
SILL = lambda x: .304 + .0105 * (x - 1.45)
SPLIT_F = lambda x: .343 - .017 * min(1, max(0, (x - .035) / .135))
SPLIT_R = [(3.70, .347), (3.844, .352), (4.123, .375), (4.348, .387)]
# Plan view (x, y)
LAMP = [(.607, .706), (.583, .597), (.528, .506), (.473, .459), (.380, .431), (.290, .413), (.205, .405), (.170, .427), (.180, .492), (.225, .595), (.285, .650), (.345, .676), (.465, .695)]
BONNET = [(.258, 0), (.265, .188), (.276, .335), (.290, .368), (.300, .4145), (.36, .52), (.50, .62), (.596, .692), (.610, .7075), (.773, .723), (.955, .733), (1.324, .726), (1.276, .690), (1.137, .548), (1.081, .365), (1.054, .095), (1.052, 0)]
VENT = [(.578, 0), (.580, .110), (.592, .185), (.618, .228), (.660, .252), (.810, .288), (.997, .324), (1.036, .333), (1.036, 0)]
SCREEN = [(1.232, 0), (1.233, .102), (1.249, .193), (1.293, .538), (1.330, .694), (1.420, .683), (1.518, .663), (1.633, .637), (1.706, .617), (1.764, .600), (1.874, .554), (1.965, .506), (2.016, .474), (1.990, .30), (1.970, .15), (1.965, 0)]
REAR_GLASS = [(2.690, 0), (2.687, .30), (2.682, .393), (2.676, .468), (2.731, .570), (2.805, .640), (2.880, .705), (2.930, .7270), (2.990, .7270), (3.064, .712), (3.180, .690), (3.283, .660), (3.393, .600), (3.448, .480), (3.480, .250), (3.490, 0)]
VENT_REAR = [(3.440, 0), (3.430, .250), (3.400, .480), (3.440, .492), (3.462, .4835), (3.520, .452), (3.554, .379), (3.564, .20), (3.568, 0)]
LID = [(3.40, 0), (3.40, .50), (3.392, .6165), (3.700, .6175), (4.000, .612), (4.240, .588), (4.286, .5785), (4.286, 0)]
# Rear view (z, y)
TAIL = [(.6725, 0), (.6725, .664), (.692, .7555), (.750, .7365), (.822, .692), (.862, .636), (.8705, .600), (.848, .5765), (.786, .5785), (.7805, .551), (.7805, 0)]
INTAKE = [(.3780, 0), (.3780, .312), (.357, .344), (.290, .378), (.222, .413), (.197, .404), (.1925, 0)]
SIDE_INTAKE = [(.300, .682), (.3065, .447), (.203, .486), (.199, .690)]
OPENING = [(.523, 0), (.523, .165), (.505, .185), (.4075, .187), (.4070, .579), (.375, .603), (.255, .648), (.10, .668), (.10, 0)]


def arch(ax, r, z0):
    """Wheel arch: round, slightly wider towards the ground."""
    return [(ax + r * c * (1 + .04 * max(0, -d)), z0 + r * d) for c, d in ring(120, 1)]


ARCHES = (("front", .915, .353, .298), ("rear", 3.460, .381, .320))


def body():
    b = Body()
    for _, ax, r, z0 in ARCHES:
        b.cut(arch(ax, r, z0), "y", .50, 1.3, both=True)
    front_openings(b)
    # Black lip of the front spoiler, then the flat floor
    lip = [(-.1, -.1), (-.1, .1915), (.10, .1920), (.20, .1945), (.42, .2000), (.66, .2120), (.66, -.1)]
    b.cut(lip, "y", -1.2, 1.2, "front_lip", "black_satin", "Aero", gap=.0008, thick=.006)
    b.cut([(.60, -.1), (.60, .152), (1.4, .1535), (2.7, .1545), (3.1, .1575), (3.6, .164), (3.9, .182), (4.2, .216), (4.36, .243), (4.6, .26), (4.6, -.1)], "y", -1.2, 1.2, "undertray", "black_satin", "Body", gap=.0004, thick=.004)
    b.cut(sym(OPENING), "x", 4.12, 5)
    front(b)
    glasshouse(b)
    sides(b)
    rear(b)
    return b.finish()


# ---------------------------------------------------------------- front
def front_openings(b):
    b.cut(rounded(sym(INTAKE), .018, 6), "x", -.2, .50)
    b.cut(rounded(SIDE_INTAKE, [.012, .012, .020, .014], 6), "x", -.2, .50, both=True)


def front(b):
    lamp = rounded(LAMP, [.004, .10, .10, .08, .10, .10, .030, .030, .06, .10, .10, .06, .03], 7)
    b.cut(lamp, "z", .40, .90, "headlight_lens", "lens", "Lights", both=True, gap=.0015, thick=.0030)
    vent = rounded(sym(VENT), [0, .05, .05, .04, .05, .1, .05, .004, 0, .004, .05, .1, .05, .04, .05, .05], 5)
    b.cut(vent, "z", .60, 1.0)
    tow = [(.424 + a, .471 + c) for a, c in ring(40, .029)]
    b.cut(tow, "x", -.2, .3, "tow_cover", "paint", "Body", both=True, gap=.0005, thick=.006)
    # The lower part of the bumper ends at a joint that runs from wheel arch to wheel arch
    xs = np.linspace(-.1, .60, 30)
    b.cut([(float(x), SPLIT_F(x)) for x in xs] + [(.60, .10), (-.1, .10)], "y", -1.2, 1.2, "front_bumper_lower", "paint", "Body", gap=.0009)
    bonnet = rounded(sym(BONNET), .010, 4)
    b.cut(bonnet, "z", .50, 1.2, "bonnet", "paint", "Body", gap=.0017)
    bumper = rounded([(-.1, .30), (-.1, .90), (.340, .90), (.340, .581), (.344, .553), (.352, .515), (.370, .470), (.394, .420), (.412, .372), (.425, .326), (.425, .30)], .01, 4)
    b.cut(bumper, "y", -1.2, 1.2, "front_bumper", "paint", "Body", gap=.0013)
    headlight(lamp)
    bonnet_vent(vent)
    lower_front()
    # Red-filled badge on the nose
    c = on_front(0, .528)
    n = (lift(c, .01) - c).normalized()
    up = Vector((0, 1, 0)).cross(n)
    up = up if up.z > 0 else -up
    honda("badge_front", lambda u, v, h: lift(c + Vector((0, u, 0)) + up * v, h + .0002), .086, .064)
    for s, nm in SIDES:  # washer jets
        q = on_top(.925, s * .2455)
        t = (on_top(.95, s * .2455) - on_top(.90, s * .2455)).normalized()
        z = Vector((0, 1, 0)).cross(t) * -1
        z = z if z.z > 0 else -z
        rows = [[q + t * a + Vector((0, 1, 0)) * w * x + z * (h * max(0, y) - .001) for x, y in ring(20, 1)] for a, w, h in ((-.0125, .0035, .0035), (-.011, .0055, .0085), (-.004, .0062, .0095), (.006, .0045, .0055), (.0130, .0008, .0005))]
        loft(f"washer_jet_{nm}", rows, "paint", "Body", True, True)


def honda(name, lay, w, h):
    """The Honda H in a rounded frame, bright metal on a red field."""
    k = lambda pts: [(x * w, y * h) for x, y in pts]
    at = lambda q: rounded(k([(-.445 * q[0], -.5 * q[1]), (.445 * q[0], -.5 * q[1]), (.5 * q[0], .5 * q[1]), (-.5 * q[0], .5 * q[1])]), [r * h * q[2] for r in (.24, .24, .20, .20)], 9)
    outer, inner = at((1, 1, 1)), at((.880, .860, .82))
    t = .0042 * h / .070
    mix = lambda a: [((1 - a) * p[0] + a * q[0], (1 - a) * p[1] + a * q[1]) for p, q in zip(outer, inner)]
    loft(f"{name}_frame", [[lay(*p, hh) for p in mix(a)] for a, hh in ((0, -.003), (0, t * .5), (.15, t * .85), (.4, t), (.7, t), (.92, t * .75), (1, t * .3), (1, -.003))], "chrome", "Trim", True, angle=50)
    sheet(f"{name}_field", inner, [], lambda u, v: lay(u, v, t * .30), "wheel_red", "Trim", .006)
    letter = resample(HONDA_H(w * .985, h * 1.0), .003)
    rows = [[lay(*p, hh) for p in outset(letter, -g)] for g, hh in ((0, t * .3), (0, t * .7), (h * .012, t * .92), (h * .03, t))]
    loft(f"{name}_h_edge", rows, "chrome", "Trim", True, angle=50)
    sheet(f"{name}_h", outset(letter, -h * .03), [], lambda u, v: lay(u, v, t), "chrome", "Trim", .004)


def headlight(rim):
    """Clear lens over a white mask with two projectors; chrome reflectors and an amber strip along the outer edge."""
    edge = np.array(resample(rim, .004))
    near = lambda x, y: float(np.min(np.hypot(edge[:, 0] - x, edge[:, 1] - y)))
    glass = lambda x, y, d: Vector((x, y, top_z(x, y) - d))
    ring_ = lambda g, d: [glass(*p, d) for p in outset(resample(rim, .008), g)]
    both("headlight_gasket", *skin([ring_(.0016, .0005), ring_(.0004, .0038), ring_(-.0035, .0042), ring_(-.0045, .0120)]), "black", "Lights", 60)
    # Border between the white mask and the chrome wedge outside
    border = [(.572, .560), (.566, .584), (.552, .606), (.530, .620), (.500, .628), (.440, .632), (.380, .626), (.330, .616), (.290, .605), (.255, .592), (.232, .578), (.205, .560)]
    line = [(p.x, p.y) for p in curve([(*p, 0) for p in border], 5)]
    limit = lambda x: float(np.interp(x, [p[0] for p in line[::-1]], [p[1] for p in line[::-1]]))
    inner = outset(resample(rim, .008), -.0042)
    inside_ = [p for p in inner if p[1] < limit(p[0]) - .001]
    k = max(range(len(inside_)), key=lambda i: math.dist(inside_[i], inside_[i - 1]))
    path = inside_[k:] + inside_[:k]
    ends = sorted((path[0], path[-1]), key=lambda p: p[0])
    border_ = [p for p in line if ends[0][0] + .004 < p[0] < ends[1][0] - .004]
    white = path + (border_ if math.dist(path[-1], border_[0]) < math.dist(path[-1], border_[-1]) else border_[::-1])

    def deep(x, y):  # the mask sinks away from the lens towards the projectors
        return .0055 + .0165 * ease(near(x, y) / .055)
    mask = lambda x, y, d=0.: glass(x, y, deep(x, y) + d)
    axis = Vector((-.90, 0, .30)).normalized()
    e1 = Vector((0, 1, 0))
    e2 = axis.cross(e1).normalized()
    holes, lamps = [], (("outer", Vector((.398, .5770, .5920))), ("inner", Vector((.366, .4770, .5850))))
    for nm, c in lamps:
        r, hole = .0385, []
        for a, b in ring(56, 1):
            p0, lo, hi = c + (e1 * a + e2 * b) * r, -.10, .12
            for _ in range(30):  # where the tube comes through the mask
                t = (lo + hi) / 2
                q = p0 + axis * t
                lo, hi = (t, hi) if q.z < mask(q.x, q.y).z else (lo, t)
            hole.append(p0 + axis * lo)
        holes.append([(p.x, p.y) for p in hole])
        lip = [Vector(mask(p.x, p.y)) for p in hole]
        o = c - axis * .012
        flat = lambda q: (q - o) - axis * (q - o).dot(axis)
        rows = [lip, [p + Vector((0, 0, .0009)) - flat(p) * .03 for p in lip]]
        for t, rr, d in ((.35, .0365, .016), (.75, .0350, .012), (1, .0335, .008), (1, .0322, .0065), (1, .0318, -.010)):
            rows.append([p.lerp(o + flat(p).normalized() * rr + axis * d, t) for p in lip])
        both(f"headlight_tube_{nm}", *skin(rows[:6]), "lamp_white", "Lights", 60)
        both(f"headlight_ring_{nm}", *skin([[o + (e1 * a + e2 * b) * r_ + axis * d for a, b in ring(56, 1)] for r_, d in ((.0337, .0060), (.0330, .0098), (.0315, .0102), (.0302, .0080), (.0300, -.006))]), "chrome", "Lights", 50)
        both(f"headlight_projector_{nm}", *skin([[o + (e1 * a + e2 * b) * .0302 * math.sin(q) + axis * (.020 * math.cos(q) - .004) for a, b in ring(56, 1)] for q in np.linspace(math.pi / 2, .02, 12)], True, True), "lens_core", "Lights", 60)
    pair_sheet("headlight_mask", white, holes, mask, "lamp_white", "Lights", .0050)
    # Small prism windows in the mask, as in the photographs
    for nm, tri in (("a", [(.500, .545), (.520, .575), (.478, .566)]), ("b", [(.352, .528), (.372, .536), (.356, .550), (.338, .541)]), ("c", [(.300, .452), (.318, .458), (.306, .478), (.292, .466)])):
        flat_ = rounded(tri, .004, 4)
        pair_sheet(f"headlight_prism_{nm}", flat_, [], lambda x, y: mask(x, y) + Vector((0, 0, .0006)), "lens_clear", "Lights", .004)
        both(f"headlight_prism_edge_{nm}", *skin([[mask(*p) + Vector((0, 0, h)) for p in outset(flat_, g)] for g, h in ((.0012, .0001), (.0004, .0010), (0, .0006))]), "lamp_white", "Lights", 50)
    # Chrome wedge: a stepped reflector, darker towards the bottom, with the amber lens standing in front of it
    v, f = [], []
    xs = np.linspace(.238, max(p[0] for p in inner) - .0008, 44)
    outerline = lambda x: float(np.interp(x, [p[0] for p in OUT], [p[1] for p in OUT]))
    LOW = sorted([p for p in inner if p[1] < .60 and p[0] > .50], key=lambda p: p[0])
    OUT = sorted([p for p in inner if p[1] > limit(p[0]) - .004], key=lambda p: p[0])
    for i, x in enumerate(xs):
        a = max(limit(x) - .002, float(np.interp(x, [p[0] for p in LOW], [p[1] for p in LOW])))
        b = max(outerline(x), a + .001)
        for j, q in enumerate(np.linspace(0, 1, 9)):
            y = a + (b - a) * q
            d = .030 - .022 * q ** 2 + (.0022 if (i + j) % 2 else -.0022) * (0 < q < 1)
            v.append(glass(x, y, max(.006, d)))
    f = [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(43) for j in range(8)]
    both("headlight_reflector", v, f, "reflector", "Lights", 6)
    wall = [Vector(glass(x, limit(x), deep(x, limit(x)))) for x in xs]
    both("headlight_step", *skin([wall, [p - Vector((0, 0, .004)) + Vector((0, .001, 0)) for p in wall], [p - Vector((0, 0, .030)) + Vector((0, .002, 0)) for p in wall]], False), "lamp_white", "Lights", 60)
    rows = []
    for x in np.linspace(.246, .428, 54):  # amber indicator, ribbed across
        a, b = limit(x) + .0035, max(outerline(x) - .0015, limit(x) + .006)
        rib = .0014 * abs(math.sin(x * 700))
        up, low = ease((x - .246) / .015), ease((.428 - x) / .012)
        m, w = (a + b) / 2, (b - a) / 2 * (.35 + .65 * up * low)
        rows.append([glass(x, m + w * q, .0085 + .003 * abs(q) ** 3 - rib) for q in np.linspace(-1, 1, 9)])
    both("indicator_front", *skin(rows, False), "indicator", "Lights", 20)
    # Dark tray that closes the lamp from below
    tray = [ring_(-.004, .0125), ring_(-.012, .085), [glass(*p, .090) for p in [(.38, .56)] * len(ring_(0, 0))]]
    both("headlight_tray", *skin(tray), "black", "Lights", 60)


def bonnet_vent(rim):
    """Outlet of the radiator: a deep step below the lip in front, running out flush towards the windscreen."""
    e = np.array(resample(rim, .004))
    side = e[np.abs(e[:, 1]) > .001]
    ylim = lambda x: float(np.interp(x, *map(list, zip(*sorted({round(p[0], 5): p[1] for p in rim if p[1] > .18}.items())))))
    xs = np.concatenate([np.linspace(.530, .70, 22), np.linspace(.715, 1.0355, 26)])

    def floor(x, y):
        w = ylim(max(x, .593))
        q = ease((x - .575) / .445)
        d = .050 * (1 - q) + .030 * max(0, (.60 - x) / .07) ** 1.4
        edge = 1 + .10 * abs(y / w) ** 6
        return Vector((x, y, top_z(x, y) - d * edge - .0002))
    rows = [[floor(float(x), float(t) * (ylim(max(x, .640)) + .0012)) for t in np.linspace(-1, 1, 49)] for x in xs]
    loft("bonnet_vent_floor", rows, "paint", "Body", angle=60)
    for s, nm in SIDES:  # side walls, leaning inwards below the rounded edge
        top = [Vector((float(x), s * ylim(x), top_z(float(x), ylim(x)))) for x in np.linspace(.600, 1.030, 60)]
        low = [Vector((p.x, p.y, floor(p.x, p.y).z - .004)) for p in top]
        mid = lambda k, dy: [Vector((p.x, p.y - s * dy, p.z + (q.z - p.z) * k)) for p, q in zip(top, low)]
        loft(f"bonnet_vent_wall_{nm}", [mid(0, 0), mid(.06, .0003), mid(.25, .0010), mid(1, .0050)], "paint", "Body", angle=60)
    # Closed duct below the lip, so that no light comes through
    back = [Vector((.528, y, top_z(.528, y) - .0115)) for y in np.linspace(-.26, .26, 12)]
    loft("bonnet_vent_duct", [back, [p - Vector((0, 0, .095)) for p in back]], "black", "Body")
    lid = [(.528, -.262), (.70, -.262), (.70, .262), (.528, .262)]
    loft("bonnet_vent_lip", [[Vector((x, y, top_z(x, y) - .0115)) for x in (.528, .545, .560, .5765)] for y in np.linspace(-.25, .25, 24)], "black_satin", "Body")


def box(name, rim, depth, shrink, wall, floor_, col="Aero", both_=False, shelf=.0, rise=0.):
    """Opening with a painted lip that turns inwards before the dark duct starts."""
    pts = [Vector(p) for p in rim]
    c = sum(pts, Vector()) / len(pts)
    low = min(p.z for p in pts)
    row = lambda h, k: [Vector((p.x + h, c.y + (p.y - c.y) * k, c.z + (p.z - c.z) * k + rise * min(1, h / max(shelf, 1e-6)) * max(0, (c.z - p.z) / (c.z - low)))) for p in pts]
    rows = [row(0, 1), row(.0018, .994), row(.006, .986), row(shelf, .972)]
    dark = [row(shelf, .972), row(shelf + .004, .950), row(depth, shrink)]
    k = len(pts)
    e = Vector((c.x + depth, c.y, c.z))
    last = [Vector((e.x, p.y, p.z)) for p in dark[-1]]
    v, f = skin(rows)
    v2, f2 = skin(dark[:2] + [last])
    v3 = last + [e]
    f3 = [(j, (j + 1) % k, k) for j in range(k)]
    if both_:
        both(f"{name}_lip", v, f, wall, col, 60), both(f"{name}_duct", v2, f2, "black_satin", col, 60), both(f"{name}_end", v3, f3, floor_, col, 60)
    else:
        add(f"{name}_lip", v, f, wall, col, 60), add(f"{name}_duct", v2, f2, "black_satin", col, 60), add(f"{name}_end", v3, f3, floor_, col, 60)


def lower_front():
    mid = rounded(sym(INTAKE), .018, 6)
    box("intake", [on_front(y, z, .0003) for z, y in resample(mid, .01)], .26, .94, "paint", "black", shelf=.050, rise=.026)
    side = rounded(SIDE_INTAKE, [.012, .012, .020, .014], 6)
    box("side_intake", [on_front(y, z, .0003) for z, y in resample(side, .01)], .17, .90, "paint", "black", both_=True, shelf=.055, rise=.020)
    # Black crossbar and the radiator core deep inside
    rows = [[on_front(y, .3545 + dz, .050 + h) for dz, h in ((-.0045, .004), (-.003, 0), (.003, 0), (.0045, .004), (.0045, .024), (-.0045, .024))] for y in np.linspace(-.342, .342, 40)]
    loft("intake_bar", rows, "black_satin", "Aero", True, True)
    x0 = .24
    v, f = [], []
    for i, z in enumerate(np.arange(.222, .372, .0052)):
        n = len(v)
        v += [(x0, -.33, z), (x0, .33, z), (x0 + .008, .33, z + .0012), (x0 + .008, -.33, z + .0012), (x0, -.33, z + .0011), (x0, .33, z + .0011)]
        f += [(n, n + 1, n + 2, n + 3), (n, n + 1, n + 5, n + 4)]
    add("radiator_fins", v, f, "black_satin", "Aero")
    for s, nm in SIDES:
        poly = [(y, z) for z, y in outset(side, -.004)]
        honeycomb(f"side_intake_mesh_{nm}", [(s * a, b) for a, b in poly], lambda a, b, d, s=s: (lambda p: (p.x + .115 + d, a, b))(on_front(abs(a), b)), "black_satin", "Aero", .013, .0016, .004)
    number_plate("front", lambda y, z, h: Vector((-.012 - h, y, z)), .350, -1)
    for y in (-.10, .10):  # brackets of the plate
        slab(f"plate_bracket_{'R' if y > 0 else 'L'}", [(-.012, y - .012), (.09, y - .012), (.09, y + .012), (-.012, y + .012)], "z", .372, .378, "black_satin", "Trim", .001)


def number_plate(name, lay, z, s):
    """Display plate in the Japanese size, with the name of the car."""
    poly = rounded([(-.165, -.0825), (.165, -.0825), (.165, .0825), (-.165, .0825)], .008, 5)
    at = lambda y, v, h: lay(y, z + v, h)
    plaque(f"plate_{name}", poly, [], at, .004, "plate", "Trim", .03)
    loft(f"plate_holder_{name}", [[at(y, v, h) for y, v in outset(poly, g)] for g, h in ((.003, -.014), (.003, .0042), (.0008, .0050), (.0004, .0036))], "black_satin", "Trim", True)
    nsx_r(f"plate_name_{name}", lambda u, v, h=0: at(s * u, v, .0043), .036, "plate_text", "red", "Trim")


# ---------------------------------------------------------------- glass
def border(name, rim, lay, wide, side=1):
    """Black print along the edge of a pane, on its inner face."""
    r = resample(rim, .012)
    loft(name, [[lay(*p) for p in outset(r, g)] for g in (.012, 0, -wide * .5, -wide)], "frit", "Glass", True, angle=60)


def glasshouse(b):
    screen = rounded(sym(SCREEN), [0, .1, .1, .1, .018, .1, .1, .1, .1, .1, .1, .06, .018, .1, .1, 0] + [.1, .1, .018, .06, .1, .1, .1, .1, .1, .1, .018, .1, .1, .1], 5)
    b.cut(screen, "z", .70, 1.5, "windscreen", "glass", "Glass", thick=.0045)
    b.cut(outset(screen, .0085), "z", .70, 1.5, "windscreen_trim", "black_satin", "Glass", gap=.0006, thick=.005)
    cowl = sym([(1.02, 0), (1.03, .30), (1.09, .55), (1.23, .70), (1.318, .7235), (1.336, .712), (1.35, .69), (1.30, .30), (1.29, 0)])
    b.cut(cowl, "z", .70, 1.2, "cowl", "black_satin", "Body", gap=.0008, thick=.004)
    under = lambda x, y: lift((x, y, top_z(x, y)), -.0062)
    r = resample(screen, .012)
    wide = lambda x, y: .020 + .038 * ease((1.42 - x) / .10) + .010 * ease((x - 1.90) / .05)
    ins = [outset(r, 0), outset(r, -1e-3)]
    nrm = [Vector((q[0] - p[0], q[1] - p[1])).normalized() for p, q in zip(*ins)]
    loft("windscreen_band", [[under(p[0] + n.x * wide(*p) * t, p[1] + n.y * wide(*p) * t) for p, n in zip(r, nrm)] for t in (-.45, 0, .5, 1)], "frit", "Glass", True, angle=60)
    # Side: the black frame around a frameless pane
    b.cut(rounded(GLASS, [.012, .1, .05, .1, .014, .2, .2, .2, .2, .2, .2, .2, .008, .006, .3, .3, .3], 6), "y", .3, 1.2, "door_glass", "glass", "Glass", both=True, gap=.0006, thick=.0045)
    b.cut(rounded(FRAME, [.003, .01, .006, .3, .3, .2, .2, .2, .2, .2, .2, .01, .3, .3, .3, .3, .3], 5), "y", .3, 1.2, "door_frame", "frame", "Trim", both=True, gap=.0008, thick=.008)
    glass = rounded(sym(REAR_GLASS), [0, .1, .1, .010, .1, .1, .1, .05, .05, .1, .1, .1, .1, .1, .1, 0] + [.1, .1, .1, .1, .1, .1, .05, .05, .1, .1, .1, .010, .1, .1], 5)
    b.cut(glass, "z", .80, 1.4, "rear_window", "glass_rear", "Glass", thick=.0045)
    b.cut(outset(glass, .0060), "z", .80, 1.4, "rear_window_trim", "trim", "Glass", gap=.0007, thick=.006)
    r = resample(glass, .012)
    nrm = [Vector((q[0] - p[0], q[1] - p[1])).normalized() for p, q in zip(outset(r, 0), outset(r, -1e-3))]
    wide_r = lambda x, y: .058 + .050 * ease((x - 3.10) / .30) + .012 * ease((2.75 - x) / .05)
    loft("rear_window_band", [[under(p[0] + n.x * wide_r(*p) * t, p[1] + n.y * wide_r(*p) * t) for p, n in zip(r, nrm)] for t in (-.12, 0, .5, 1)], "frit", "Glass", True, angle=60)
    for i in range(15):  # heating wires
        x = 2.765 + .0375 * i
        w = .43 + .16 * min(1, i / 7)
        pts = [under(x + .020 * (1 - (y / w) ** 2), y) for y in np.linspace(-w, w, 40)]
        v = [q for p in pts for q in (p - Vector((.0004, 0, .0003)), p + Vector((.0004, 0, -.0003)))]
        add(f"rear_window_wire{i + 1}", v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(39)], "brass", "Glass")
    # Black air outlet behind the glass
    b.cut(rounded(sym(VENT_REAR), [0, .1, .02, .01, .01, .05, .05, .1, 0, .1, .05, .05, .01, .01, .02, .1], 5), "z", .70, 1.2, "engine_vent", "trim", "Aero", gap=.0008, thick=.004)
    hole = rounded(sym([(3.512, 0), (3.503, .25), (3.480, .420), (3.500, .432), (3.519, .418), (3.538, .355), (3.548, .20), (3.551, 0)]), .006, 4)
    slot = [Vector((x, y, top_z(x, y) + .0004)) for x, y in resample(hole, .012)]
    c = Vector((3.526, 0, .855))
    loft("engine_vent_gap", [slot, [Vector((p.x + (3.528 - p.x) * .5, p.y * .99, p.z + .0002)) for p in slot]], "black", "Aero", True)
    for i, y in enumerate(np.arange(-.40, .401, .0665)):
        x0 = 3.507 - .024 * (abs(y) / .42) ** 3
        p, q = Vector((x0, y, top_z(x0, y) + .0010)), Vector((x0 + .040, y * .985, top_z(x0 + .040, y) + .0010))
        rows = [[p.lerp(q, t) + Vector((0, d, h)) for d, h in ((-.0012, 0), (0, .0030 * (1 - t) + .001), (.0012, 0))] for t in np.linspace(0, 1, 6)]
        loft(f"engine_vent_vane{i + 1}", rows, "trim", "Aero", True, True)
    frame_details()


def frame_details():
    """The belt strip below the door glass, the handle hidden behind the door and the small NSX-R plate."""
    belt = [(1.70, .7625), (1.816, .768), (2.041, .7885), (2.262, .8065), (2.538, .8215)]
    seam("belt_line", [on_side(x, z) for x, z in belt], "black", "Trim", .0022)
    seam("belt_joint", [on_side(x, z) for x, z in ((2.563, .8085), (2.560, .817), (2.556, .826))], "black", "Trim", .0016)
    # Handle: a smooth block at the back edge of the frame, with the finger space behind it
    block = rounded([(2.628, .843), (2.690, .834), (2.660, .890), (2.633, .899), (2.616, .893)], [.006, .004, .010, .010, .008], 6)
    lay = lambda x, z, h: on_side(x, z, h)
    rows = [[lay(*p, h) for p in outset(resample(block, .006), g)] for g, h in ((.0022, .0004), (.0010, .0006), (.0010, .0052), (-.0004, .0072), (-.004, .0084))]
    both("door_handle_block", *skin(rows[1:]), "frame", "Trim", 40)
    pair_sheet("door_handle_face", outset(resample(block, .006), -.004), [], lambda x, z: lay(x, z, .0084), "frame", "Trim", .006)
    both("door_handle_gap", *skin([[lay(*p, .0005) for p in outset(resample(block, .006), g)] for g in (.0026, .0004)]), "black", "Trim")
    plate = rounded([(2.574, .8275), (2.622, .8285), (2.620, .8400), (2.572, .8390)], .0016, 4)
    lay2 = lambda x, z, h: lay(x, z, h)
    for s, nm in SIDES:
        at = lambda u, v, h, s=s: (lambda p: (p.x, s * p.y, p.z))(lay(2.597 - s * u * 1.0, .8338 + v, h))
        q = rounded([(-.0245, -.0062), (.0245, -.0062), (.0245, .0062), (-.0245, .0062)], .0016, 4)
        plaque(f"badge_side_{nm}", q, [], at, .0010, "alu", "Trim", .006)
        nsx_r(f"badge_side_name_{nm}", lambda u, v, at=at: at(u, v, .00125), .0072, "wheel_black", "wheel_red", "Trim")


# ---------------------------------------------------------------- sides
def sides(b):
    recess_poly = rounded([(2.700, .8290), (2.7105, .8300), (2.724, .846), (2.713, .884), (2.696, .8945), (2.652, .8965)], [.004, .008, .014, .012, .008, .004], 5)
    b.cut(recess_poly, "y", .3, 1.2, both=True)
    recess("handle_recess", [on_side(x, z) for x, z in resample(recess_poly, .006)], (.10, -1, -.25), .022, "paint", "paint", .80, True, soft=.006)
    scoop = rounded(SCOOP, [.012, .012, .02, .2, .2, .04, .04, .02, .2, .1], 6)
    b.cut(scoop, "y", .5, 1.2, both=True)
    air_intake(scoop)
    marker = [(1.2545 + x * .035, .587 - x * .0055 + z * .0128) for x, z in ((math.copysign(abs(c) ** .45, c), math.copysign(abs(d) ** .55, d)) for c, d in ring(48, 1))]
    b.cut(marker, "y", .5, 1.2, "indicator_side", "lens_amber", "Lights", both=True, gap=.0006, thick=.003)
    both("indicator_side_housing", *skin([[on_side(x, z, h) for x, z in outset(marker, g)] for g, h in ((.0006, -.0030), (-.001, -.008), (-.010, -.009))]), "indicator", "Lights", 30)
    both("indicator_side_dome", *skin([[on_side(x, z, h) for x, z in outset(marker, g)] for g, h in ((-.0003, -.0004), (-.0008, .0030), (-.0030, .0048), (-.0090, .0056))]), "lens_amber", "Lights", 50)
    pair_sheet("indicator_side_front", outset(marker, -.0090), [], lambda x, z: on_side(x, z, .0056), "lens_amber", "Lights", .004)
    door = rounded(DOOR, [.01, .03, .05, .1, .1, .1, .1, .05, .012, .05, .08, .1, .1, .1, .2, .2, .2, .1, .01, .01, .01], 5)
    lower = rounded([(1.3623, SILL(1.362)), (1.367, .276), (1.393, .224), (1.520, .224), (2.414, .229), (2.505, .257), (2.557, .299), (2.562, SILL(2.562))], [.004, .05, .012, .05, .08, .1, .006, .004], 6)
    b.cut(lower, "y", .5, 1.2, "door_garnish", "paint", "Body", both=True, gap=.0014, origin=(1.40, .84, .45))
    b.cut([(1.10, .155), (1.10, SILL(1.10)), (3.25, SILL(3.25)), (3.25, .10), (1.10, .10)], "y", .5, 1.2, "side_sill", "paint", "Body", both=True, gap=.0008)
    b.cut(door, "y", .5, 1.2, "door", "paint", "Body", both=True, gap=.0017, origin=(1.40, .84, .45))
    flap = rounded(FLAP, [.030, .035, .10, .030, .030, .10], 7)
    b.cut(flap, "y", -1.2, -.5, "fuel_flap", "paint", "Body", gap=.0010)
    # Joints of the rear pillar and the roof
    seam("pillar_joint", [on_side(x, z) for x, z in ((2.702, .8165), (2.78, .8215), (2.86, .8275), (2.918, .8320))], "decal", "Body", .0022)
    seam("roof_joint", [on_top(x, y) for x, y in ((2.030, .4790), (2.10, .4735), (2.25, .4710), (2.45, .4715), (2.665, .4700))], "decal", "Body", .0018)
    for s, nm in SIDES:  # key hole in a black rosette
        p = on_side(2.622, .735)
        n = (on_side(2.622, .735, .01) - p).normalized()
        o, a = Vector((p.x, s * p.y, p.z)), Vector((n.x, s * n.y, n.z))
        revolve(f"door_lock_{nm}", o, a, [(.0165, -.002), (.0165, .0012), (.0150, .0024), (.0118, .0022), (.0108, .0004), (.0106, .0003)], "black_satin", "Trim", 40)
        revolve(f"door_lock_core_{nm}", o, a, [(.0106, -.002), (.0106, .0010), (.0090, .0018), (.0001, .0018)], "chrome_satin", "Trim", 32)
        e = a.cross(Vector((0, 0, 1))).normalized()
        u = e.cross(a)
        add(f"door_lock_slot_{nm}", [o + e * i + u * j + a * .0020 for i, j in ((-.0008, -.0052), (.0008, -.0052), (.0008, .0052), (-.0008, .0052))], [(0, 1, 2, 3)], "black", "Trim")


def air_intake(rim):
    """Cooling intake behind the door: a ramp that sinks towards the back and ends at a dark mesh along the rear edge."""
    pts = resample(rim, .008)
    e = np.array(pts)

    def span(z):
        xs = sorted(a[0] + (b_[0] - a[0]) * (z - a[1]) / (b_[1] - a[1]) for a, b_ in zip(pts, pts[1:] + pts[:1]) if (a[1] > z) != (b_[1] > z))
        return (xs[0], xs[-1]) if xs else (2.75, 2.76)
    zs = (min(e[:, 1]) + .002, max(e[:, 1]) - .002)

    def sink(x, z):
        a, b_ = span(min(max(z, zs[0]), zs[1]))
        t = (x - a) / max(b_ - a, .02)
        return .092 * ease((t + .05) / 1.02) ** 1.15
    back = lambda x, z, k=1.: on_side(x, z) - Vector((0, sink(x, z) * k, 0))
    pair_sheet("air_intake_ramp", pts, [], back, "paint", "Aero", .009)
    rows = [[on_side(*p) - Vector((0, sink(*p) * k + g, 0)) + Vector((dx * (1 if p[0] > 2.80 else 0), 0, 0)) for p in pts] for k, g, dx in ((0, 0, 0), (0, .0012, .0008), (.10, .003, .0016), (.35, .001, .001), (1.0, .0, 0))]
    both("air_intake_edge", *skin(rows), "paint", "Aero", 60)
    # Mesh: a narrow crescent along the back
    cres = []
    for z in np.linspace(zs[0] + .030, zs[1] - .008, 26):
        a, b_ = span(float(z))
        q = math.sin(math.pi * min(1, max(0, (z - zs[0] - .03) / (zs[1] - zs[0] - .038)))) ** .6
        cres.append((float(z), b_ - .006, b_ - .006 - .052 * (.55 + .45 * q)))
    poly = [(x1, z) for z, x1, _ in cres] + [(x0, z) for z, _, x0 in cres[::-1]]
    pair_sheet("air_intake_dark", poly, [], lambda x, z: back(x, z) + Vector((0, .0012, 0)), "black", "Aero", .009)
    for s, nm in SIDES:
        honeycomb(f"air_intake_mesh_{nm}", poly, lambda x, z, d, s=s: (lambda p: (p.x, s * (p.y + .0060 - d), p.z))(back(x, z)), "black_satin", "Aero", .0085, .0013, .0035)


# ---------------------------------------------------------------- rear
def rear(b):
    ind = [(.7330 + .0350 * a, .6530 + .0505 * c) for a, c in ring(56, 1)]
    b.cut(ind, "x", 4.0, 5, "indicator_rear", "lens_amber", "Lights", both=True, gap=.0004, thick=.003)
    rev = rounded([(.690, .1265), (.690, .2175), (.765, .2175), (.765, .1265)], .003, 4)
    b.cut(rev, "x", 4.0, 5, "reversing_light", "lens_rose", "Lights", both=True, gap=.0004, thick=.003)
    b.cut(rounded([(.6725, -.1172), (.6725, .1172), (.7805, .1172), (.7805, -.1172)], .001, 3), "x", 4.0, 5, "tail_garnish", "lamp_red", "Lights", gap=.0008, thick=.004)
    lamp = rounded(TAIL[:1] + TAIL[1:], [0, .006, .010, .1, .06, .06, .010, .008, .008, .03, 0], 5)
    half = [(z, max(y, .1172)) for z, y in lamp]
    half = [p for i, p in enumerate(half) if math.dist(p, half[i - 1]) > 1e-5]
    b.cut(half, "x", 4.0, 5, "tail_lamp", "lens_red", "Lights", both=True, gap=.0009, thick=.0035)
    lid = rounded(sym(LID), .010, 4)
    b.cut(lid, "z", .70, 1.2, "boot_lid", "paint", "Body", gap=.0018)
    b.cut(rounded([(3.70, .10), *[(x, z) for x, z in SPLIT_R], (4.6, .390), (4.6, .10)], .004, 4), "y", -1.2, 1.2, "rear_bumper_lower", "paint", "Body", gap=.0009)
    b.cut(rounded([(4.162, .30), (4.162, .385), (4.179, .517), (4.202, .638), (4.212, .668), (4.224, .678), (4.265, .6715), (4.6, .6715), (4.6, .30)], [.004, .1, .1, .05, .02, .02, .02, .004, .004], 5), "y", -1.2, 1.2, "rear_bumper", "paint", "Body", gap=.0013)
    tail_lamps(half, ind, rev)
    rear_opening()
    # Badge and key hole on the centre piece
    c = on_rear(0, .7275)
    up = (on_rear(0, .755) - on_rear(0, .700)).normalized()
    honda("badge_rear", lambda u, v, h: Vector((on_rear(-u, .7275 + v).x + h, -u, .7275 + v)), .082, .062)
    k = on_rear(.0835, .733)
    revolve("boot_lock", k, (1, 0, .12), [(.0088, -.002), (.0088, .0010), (.0074, .0018), (.0060, .0012), (.0001, .0010)], "chrome_satin", "Trim", 28)


def tail_lamps(rim, ind, rev):
    """Behind the red lens: a reflector of fine cells, a lighter stack of bars in the upper corner, bulbs along the bar."""
    pts = resample(rim, .010)
    lay = lambda d: lambda z, y: on_rear(y, z, -d)
    both("tail_edge", *skin([[on_rear(y, z, -d) for z, y in outset(pts, g)] for g, d in ((.0006, .0005), (-.0010, .0042), (-.0030, .0050), (-.0040, .0220))]), "trim", "Lights", 50)
    cut_ = [z_y for z_y in outset(ind, .0030)]
    window = outset(rev, .0025)
    pair_sheet("tail_housing", outset(pts, -.0035), [cut_, window], lay(.0200), "tail_cell", "Lights", .010)
    # What the lens shows is a red reflector with fine upright flutes; the upper corner has three finer panels with thin joints
    def flutes(name, z0, z1, ya, yb, pitch, d):
        v, f = [], []
        zs = np.linspace(z0, z1, 9)
        n = 2 * int(round((yb(z0) - ya(z0)) / pitch)) + 1
        for z in zs:
            for i in range(n):
                v.append(on_rear(ya(z) + (yb(z) - ya(z)) * i / (n - 1), z, -d - (.0011 if i % 2 else 0)))
        f = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(8) for i in range(n - 1)]
        both(name, v, f, "tail_grid", "Lights", 2)
    flutes("tail_bar", .6770, .7765, lambda z: .2235, lambda z: .5985, .0042, .0075)
    y1 = lambda z: float(np.interp(z, (.776, .800, .822, .845, .864), (.7120, .698, .682, .653, .626)))
    for i in range(3):
        a = .7805 + .0285 * i
        flutes(f"tail_corner{i + 1}", a, a + .0268, lambda z: .5845 + .010 * max(0, z - .845) / .02, y1, .0030, .0080)
    # The two bulbs of each lamp shine through the flutes as round patches; three rings, so that they can glow brighter in the middle
    for i, y0 in enumerate((.345, .505)):
        for nm, r0, r1 in (("core", 0., .0085), ("middle", .0085, .0190), ("halo", .0190, .0345)):
            rows = [[on_rear(y0 + a * q, .7270 + b * q, -.0070) for a, b in ring(64, 1)] for q in np.linspace(max(r0, .0002), r1, 6)]
            both(f"tail_bulb_{nm}{i + 1}", *skin(rows), "tail_grid", "Lights", 2)
    flutes("tail_side", .6990, .7765, lambda z: .7065, lambda z: float(np.interp(z, (.6990, .7765), (.7400, .7130))), .0030, .0080)
    # Indicator: round bowl with a moulded pattern; reversing lamp: a square one
    zc, yc = .7330, .6530
    rows = [[on_rear(yc + .0505 * a * k, zc + .0350 * e * k, -d) for a, e in ring(48, 1)] for k, d in ((1.03, .0035), (.98, .010), (.70, .020), (.30, .025), (.02, .026))]
    both("indicator_rear_bowl", *skin(rows), "reflector", "Lights", 30)
    v = [on_rear(yc, zc, -.0052)]  # moulded face: rings of fine cells
    for q in range(1, 25):
        v += [on_rear(yc + .0490 * a * q / 24, zc + .0335 * e * q / 24, -.0052 - (.0012 if (q + j) % 2 else 0)) for j, (a, e) in enumerate(ring(72, 1))]
    f = [(0, 1 + j, 1 + (j + 1) % 72) for j in range(72)] + [(1 + 72 * q + j, 1 + 72 * q + 72 + j, 1 + 72 * q + 72 + (j + 1) % 72, 1 + 72 * q + (j + 1) % 72) for q in range(23) for j in range(72)]
    both("indicator_rear", v, f, "indicator", "Lights", 4)
    both("indicator_rear_bulb", *skin([[on_rear(yc + .009 * a * math.sin(q), zc + .009 * e * math.sin(q), -.024 + .012 * math.cos(q)) for a, e in ring(20, 1)] for q in np.linspace(math.pi / 2, .02, 7)], True, True), "indicator", "Lights", 60)
    zr, yr = .7275, .172
    rows = [[on_rear(yr + (y - yr) * k, zr + (z - zr) * k, -d) for z, y in resample(rev, .006)] for k, d in ((1.02, .0035), (.96, .012), (.60, .021), (.02, .023))]
    both("reversing_bowl", *skin(rows), "reflector", "Lights", 30)
    both("reversing_bulb", *skin([[on_rear(yr + .009 * a * math.sin(q), zr + .009 * e * math.sin(q), -.021 + .012 * math.cos(q)) for a, e in ring(20, 1)] for q in np.linspace(math.pi / 2, .02, 7)], True, True), "lens_clear", "Lights", 60)
    ribs = []
    v, f = [], []
    for i, z in enumerate(np.arange(.6935, .764, .0036)):  # fine prisms of the lenses
        n = len(v)
        for y in np.linspace(.1290, .2150, 9):
            v += [on_rear(y, z, -.0036), on_rear(y, z + .0018, -.0050), on_rear(y, z + .0036, -.0036)]
        f += [(n + 3 * j + k, n + 3 * j + k + 1, n + 3 * j + k + 4, n + 3 * j + k + 3) for j in range(8) for k in range(2)]
    both("reversing_prisms", v, f, "lens_rose", "Lights", 5)
    # Closed box behind everything
    both("tail_box", *skin([[on_rear(y, z, -.0225) for z, y in outset(pts, -.0035)], [on_rear(y, z, -.055) for z, y in outset(pts, -.006)]]), "black", "Lights", 60)
    pair_sheet("tail_back", outset(pts, -.006), [], lay(.055), "black", "Lights", .02)


def rear_opening():
    """Black panels around the tailpipes, mesh in front of the silencer, the red bar and the diffuser."""
    rim = resample(rounded(sym(OPENING[:-2] + [(.262, .646), (.262, 0)]), .006, 4), .012)
    upper = [p for p in rim if p[0] > .264]
    k = max(range(len(upper)), key=lambda i: math.dist(upper[i], upper[i - 1]))
    path = upper[k:] + upper[:k]
    edge = [on_rear(y, z, .0002) for z, y in path]
    inw = lambda d, dz=0.: [Vector((p.x - d, p.y, p.z + dz)) for p in edge]
    loft("rear_opening_edge", [edge, inw(.002), inw(.012), inw(.030)], "paint", "Aero", angle=60)
    loft("rear_opening_duct", [inw(.030), inw(.24)], "black", "Aero", angle=60)
    plate_x = on_rear(0, .43).x
    slab("rear_bulkhead", [(4.10, .10 + .14), (4.10, .53), (4.11, .53), (4.11, .10 + .14)], "y", -.66, .66, "black", "Aero", .001)
    slab("rear_floor", [(4.05, -.62), (4.30, -.60), (4.30, .60), (4.05, .62)], "z", .236, .240, "black", "Aero", .001)
    # Glossy covers that arch over the pipes
    cx, cz, r = .541, .273, .062
    out = [(.6440, .262), (.6030, .3745), (.5800, .4040), (.3700, .4035), (.3740, .2950)]
    arc = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(math.radians(155), math.radians(-9), 26)]
    poly = out + [(.4520, .2900)] + arc
    hx = lambda y, z: on_rear(y, min(z, .40)).x
    lay = lambda d: lambda y, z: Vector((hx(y, z) - .014 - d - .030 * ease((.47 - y) / .10), y, z))
    pair_sheet("exhaust_cover", poly, [], lay(0), "trim", "Aero", .008)
    p2 = resample(poly, .008)
    both("exhaust_cover_edge", *skin([[lay(d)(*p) for p in p2] for d in (0, .003, .045)]), "trim", "Aero", 50)
    # Mesh and uprights in the middle
    honeycomb("rear_mesh", [(-.375, .292), (.375, .292), (.375, .350), (-.375, .350)], lambda y, z, d: Vector((4.268 + d, y, z)), "steel", "Aero", .0100, .0011, .002, 1.5)
    slab("rear_mesh_frame", [(4.266, .350), (4.290, .350), (4.290, .358), (4.266, .358)], "y", -.378, .378, "black_satin", "Aero", .001)
    for i, y in enumerate((-.365, -.255, -.09, .09, .255, .365)):
        slab(f"rear_upright{i + 1}", [(4.270, .285), (4.300, .285), (4.300, .385), (4.270, .385)], "y", y - .006, y + .006, "black_satin", "Aero", .002)
    rows = []
    for t in np.linspace(0, 1, 25):  # silencer
        e = max(.05, 1 - abs(2 * t - 1) ** 8) ** .5
        rows.append([Vector((4.150 + a * .100 * e, -.42 + .84 * t, .330 + c * .062 * e)) for a, c in ring(36, 1)])
    loft("exhaust_silencer", rows, "steel", "Body", True, True, 50)
    # Red bar, black diffuser with fins
    xe = lambda y: 4.338 - .030 * (abs(y) / .45) ** 2.5
    bar = [(-.045, .270), (-.004, .2675), (.001, .272), (.002, .284), (-.002, .2905), (-.010, .2925), (-.045, .2925)]
    loft("rear_bar", [[Vector((xe(y) + a, y, z)) for a, z in bar] for y in np.linspace(-.452, .452, 45)], "paint", "Aero", True, True, 40)
    wing_ = [(-.150, .236), (-.020, .2330), (.006, .2350), (.010, .2385), (.006, .2415), (-.012, .2440), (-.004, .2490), (-.001, .2560), (-.006, .2620), (-.020, .2650), (-.150, .2640)]
    loft("diffuser", [[Vector((xe(y) + a, y, z)) for a, z in wing_] for y in np.linspace(-.440, .440, 45)], "wing", "Aero", True, True, 30)
    for i, y in enumerate((-.4425, -.165, .165, .4425)):
        big = abs(y) > .3
        fin = [(-.20, .262), (.012, .2640), (.014, .236), (-.004, .205 if big else .218), (-.05, .216 if big else .224), (-.20, .240)]
        slab(f"diffuser_fin{i + 1}", [(xe(y) + a, z) for a, z in fin], "y", y - (.0045 if big else .0022), y + (.0045 if big else .0022), "wing", "Aero", .0012)
    x0 = 4.342
    number_plate("rear", lambda y, z, h: Vector((x0 + h, y, z)), .4285, 1)
    slab("rear_plate_base", [(x0 - .030, .340), (x0 - .012, .340), (x0 - .012, .505), (x0 - .030, .505)], "y", -.150, .150, "black_satin", "Trim", .002)
    slab("rear_plate_arm", [(4.10, .40), (x0 - .028, .40), (x0 - .028, .43), (4.10, .43)], "y", -.10, .10, "black_satin", "Trim", .002)
    slab("plate_lamps", [(4.352, .5120), (4.386, .5120), (4.386, .5205), (4.352, .5205)], "y", -.060, .060, "lens_clear", "Lights", .001)


# ---------------------------------------------------------------- parts on the body
def spoiler():
    """One-piece wing: two uprights that grow out of the fenders and lean inwards, a flat blade and the brake light in its rear face."""
    top = curve([(3.790, 0, .8745), (3.860, 0, .9060), (3.930, 0, .9330), (3.998, 0, .9520), (4.050, 0, .9630), (4.110, 0, .9700), (4.180, 0, .9720), (4.286, 0, .9700)], 6)
    foot = lambda x: float(np.interp(x, (3.70, 3.80, 3.90, 4.00, 4.12, 4.274), (.652, .647, .640, .628, .612, .598)))
    rows = []
    for p in top:
        x = p.x
        y0 = foot(x)
        base = Vector((x, y0, top_z(x, y0)))
        h = max(.001, p.z - base.z)
        lean = .60 * h  # leans in as it rises
        head = Vector((x, y0 - lean * ease(h / .05), p.z))
        t0 = .010 + .010 * ease((x - 3.95) / .2)
        mid = base.lerp(head, .5) + Vector((0, .0050, 0))
        low = min(base.y - .008, float(np.interp(x, (3.80, 4.00, 4.24, 4.29), (.632, .609, .583, .5725))))
        inner = Vector((x, low, top_z(x, low)))
        rows.append([base + Vector((0, .004, -.002)), base + Vector((0, .0028, .0040)), base.lerp(mid, .5) + Vector((0, .0015, 0)), mid, head + Vector((0, .0022, -.0045)), head + Vector((0, 0, -.0008)), head + Vector((0, -.0040, 0)),
                     head + Vector((0, -t0 * .8, -.0022)), (head + Vector((0, -t0, 0))).lerp(inner, .5) + Vector((0, -.004, 0)), inner + Vector((0, -.0015, .010)), inner + Vector((0, 0, -.002))])
    both("spoiler_upright", *skin(rows, True, True), "wing", "Aero", 40)
    # Flat foot that runs forward on the fender
    rows = []
    for x in np.linspace(3.690, 3.830, 12):
        w = .017 * math.sqrt(max(.02, 1 - ((3.742 - x) / .056) ** 2)) if x < 3.742 else .017
        y0 = foot(x) - .012
        rows.append([on_top(x, y0 + w * a) + Vector((0, 0, h)) for a, h in ((1, -.002), (1, .0030), (.8, .0050), (-.8, .0050), (-1, .0030), (-1, -.002))])
    both("spoiler_foot", *skin(rows, True, True), "wing", "Aero", 40)
    # Blade
    w = .5240
    ys = np.linspace(-w, w, 81)
    arc = lambda y: .0135 * (1 - (y / w) ** 2)
    rows = []
    for y in ys:
        q = abs(y) / w
        z1, xt, xl = .9665 + arc(y), 4.2870 - .012 * q ** 4, 4.0650 + .010 * q ** 4
        up = lambda x: z1 - .0050 * ((xt - x) / (xt - xl)) - .0260 * ((xt - x) / (xt - xl)) ** 2.4
        s_ = [Vector((x, y, up(x))) for x in np.linspace(xt - .0015, xl + .004, 16)]
        low = lambda x: up(x) - .0060 - .0170 * ease((x - xl) / .15)
        rows.append([Vector((xt, y, z1 - .0025)), *s_, Vector((xl, y, up(xl) - .0035)), *[Vector((x, y, low(x))) for x in np.linspace(xl + .006, xt - .030, 9)], Vector((xt - .010, y, z1 - .0300)), Vector((xt - .001, y, z1 - .0285)), Vector((xt + .0012, y, z1 - .0240))])
    loft("spoiler_blade", rows, "wing", "Aero", True, True, 35)
    # Third brake light, set into the lower half of the rear face
    light = []
    for y in np.linspace(-.2150, .2150, 41):
        z1 = .9665 + arc(y)
        light.append([Vector((4.2870 - .012 * (abs(y) / w) ** 4 + a, y, z1 - h)) for a, h in ((-.006, .0125), (.0028, .0135), (.0048, .0175), (.0044, .0260), (.0016, .0325), (-.010, .0335))])
    loft("brake_light_high", light, "lamp_red", "Lights", True, True, 40)
    cells = []
    for s, nm in SIDES:
        lay = lambda u, v, s=s: side_point(4.170 - s * u, .9285 + v, s, rows_=None)
        nsx_r(f"spoiler_name_{nm}", lay, .0165, "alu_text", "red", "Aero")


def side_point(x, z, s, rows_=None):
    """Point on the outer face of the wing upright, a hair above it."""
    o = bpy.data.objects["spoiler_upright_R"]
    hit, p, n, _ = o.ray_cast(Vector((x, 1.2, z)), Vector((0, -1, 0)))
    if not hit:
        return Vector((x, s * .56, z))
    return Vector((p.x, s * (p.y + .0006), p.z + .0002))


def mirrors():
    """Egg-shaped red housings that taper down and forward into the door; black foot, flat glass."""
    # Sections across y: outline of the housing in (x, z)
    n, rows = 64, []
    y0, y1 = .8180, .9720
    for t in np.linspace(0, 1, 34):
        y = y0 + (y1 - y0) * t
        e = math.sqrt(max(.0004, 1 - ((t - .42) / (.585 if t > .42 else .60)) ** 2)) if t > .42 else 1 - .22 * ((.42 - t) / .42) ** 2
        back, zc, hz = 1.7560 + .010 * t, .8140 + .004 * t, .0530 * e
        nose = .1080 * e
        r = []
        for a, c in ring(n, 1):
            x = a
            if a < 0:  # front: a long curve that hangs lower towards the nose
                px, pz = back - .016 + a * nose, zc + c * hz * (1 - .16 * (-a) ** 2) - .0150 * (-a) ** 1.5
            else:  # flat back with a soft rim
                px, pz = back - .016 + .016 * min(1, e * 1.4) * a ** .45, zc + c * hz
            r.append(Vector((px, y, pz)))
        rows.append(r)
    both("mirror_housing", *skin(rows, True, True), "paint", "Trim", 60)
    glass = lambda g: [(y0 + .072 + .0640 * math.copysign(abs(a) ** .75, a) * g, .8155 + .0445 * math.copysign(abs(c) ** .85, c) * g) for a, c in ring(56, 1)]
    xb = lambda y: 1.7560 + .010 * (y - y0) / (y1 - y0)
    both("mirror_rim", *skin([[Vector((xb(y) + h, y, z)) for y, z in glass(g)] for g, h in ((1.035, -.004), (1.035, .0012), (1.0, .0014), (1.0, -.002))]), "black_satin", "Trim", 50)
    v = [Vector((xb(y) + .0004, y, z)) for y, z in glass(1.0)]
    both("mirror_glass", v, [tuple(range(len(v)))], "mirror", "Glass")
    # Arm: red, from the lower inner corner of the housing down and forward to the door
    a0, a1 = Vector((1.7000, .8430, .7900)), Vector((1.6150, .7960, .7270))
    rows = []
    for t in np.linspace(0, 1, 16):
        c = a0.lerp(a1, t) + Vector((-.012 * math.sin(math.pi * t), .010 * math.sin(math.pi * t), 0))
        rx, rz = .052 - .012 * t + .010 * t ** 4, .0300 - .0080 * math.sin(math.pi * min(1, t * 1.1))
        rows.append([c + Vector((a * rx, e * .012, -a * rx * .42 + e * rz)) for a, e in ring(40, 1)])
    both("mirror_arm", *skin(rows, True, True), "paint", "Trim", 60)
    rows = []
    for t in np.linspace(0, 1, 6):
        c = a1 + Vector((-.006 * t, -.020 * t, -.010 * t))
        rows.append([c + Vector((a * (.044 + .004 * t), e * .012, -a * .019 + e * (.0225 + .002 * t))) for a, e in ring(40, 1)])
    both("mirror_foot", *skin(rows, True, True), "black_satin", "Trim", 60)
    # Sail: the solid triangle in front of the glass
    tri = rounded([(1.548, .7615), (1.735, .7695), (1.800, .8350), (1.690, .8450)], [.010, .010, .03, .06], 6)
    both("mirror_sail_line", *skin([[on_side(x, z, h) for x, z in outset(resample(tri, .008), g)] for g, h in ((.0010, .0004), (-.0010, .0004))]), "black", "Trim")


def ribbon(path, widths, heights, up=lambda p: Vector((0, 0, 1))):
    """Sections of a flat, slightly domed bar along a path."""
    rows = []
    for i, (p, w, h) in enumerate(zip(path, widths, heights)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = up(p)
        s = t.cross(n).normalized()
        n = s.cross(t).normalized()
        rows.append([p + s * w / 2 * a + n * h * b_ for a, b_ in ((-1, 0), (-.94, .62), (-.62, 1), (.62, 1), (.94, .62), (1, 0))])
    return rows


def wipers():
    """Two arms that rest to the left, as on right-hand-drive cars; the driver's blade carries a spoiler."""
    up = lambda p: (lift(p, .1) - lift(p, 0)).normalized()
    on = lambda x, y, h: on_top(x, y) + up(on_top(x, y)) * h
    base = lambda y: 1.232 + .066 * (abs(y) / .60) ** 2.0 + .016
    for nm, pivot, y0, y1, spoil in (("driver", (1.165, .070), .615, .115, True), ("passenger", (1.225, -.520), -.045, -.540, False)):
        ys = np.linspace(y0, y1, 36)
        rows = []
        for i, y in enumerate(ys):
            e = min(1, .5 + min(i, len(ys) - 1 - i) / 4)
            k = 1.8 if spoil and 5 < i < 30 else 1.
            rows.append([on(base(y) + dx * e * (k if dx < 0 else 1), y, h) for dx, h in ((-.0085, .0085), (-.0070, .0125), (-.0010, .0150 + .0050 * e), (.0030, .0150 + .0045 * e), (.0085, .0105), (.0085, .0085), (.0012, .0070), (.0009, .0010), (-.0009, .0010), (-.0012, .0070))])
        loft(f"wiper_blade_{nm}", rows, "black_satin", "Trim", True, True, 30)
        ym = y0 + (y1 - y0) * .5
        q, s = on(base(ym) - .002, ym, .024), on(*pivot, .010)
        d = q - s
        path = curve([s, s + d * .18 + Vector((0, 0, .008)), s + d * .5 + Vector((0, 0, .012)), s + d * .82 + Vector((0, 0, .008)), q], 9)
        k = np.linspace(0, 1, len(path))
        loft(f"wiper_arm_{nm}", ribbon(path, .0250 - .0125 * k ** .8, .0110 - .0045 * k, up), "black_satin", "Trim", True, True, 30)
        revolve(f"wiper_pivot_{nm}", s - up(s) * .004, up(s), [(.0165, -.020), (.0165, .010), (.0135, .0160), (.0001, .0175)], "black_satin", "Trim", 32)
        t = (on(base(ym + .02), ym + .02, 0) - on(base(ym - .02), ym - .02, 0)).normalized()
        n = up(q)
        w = t.cross(n)
        loft(f"wiper_clip_{nm}", [[q + t * a + w * .0105 * k_ + n * (h * .010 - .010) for k_, h in ((-1, 0), (-1, b_), (-.7, b_ + .12), (.7, b_ + .12), (1, b_), (1, 0))] for a, b_ in ((-.030, .4), (-.026, .8), (-.012, 1), (.016, 1), (.026, .8), (.032, .4))], "black", "Trim", True, True, 30)
    for i in range(5):  # slots of the scuttle
        for y0, y1 in ((.02, .30), (.33, .56)):
            seam(f"cowl_slot{i + 1}{'a' if y0 < .1 else 'b'}", [on_top(1.085 + .155 * (y / .60) ** 2.0 + .0135 * i, y) for y in np.linspace(y0, y1, 7)], "black", "Body", .0045)


def antenna():
    """Retracted aerial on the left rear fender."""
    s = on_top(3.985, -.655)
    revolve("aerial_base", s, (0, 0, 1), [(.0125, -.003), (.0125, .0030), (.0105, .0055), (.0072, .0060), (.0070, .0125), (.0001, .0130)], "black_satin", "Trim", 32)
    revolve("aerial_tip", s + Vector((0, 0, .0120)), (0, 0, 1), [(.0052, 0), (.0056, .0045), (.0040, .0070), (.0001, .0075)], "chrome", "Trim", 28)


def exhaust():
    """Two round tips with thin walls and dark insides."""
    for s, nm in SIDES:
        o = Vector((4.355, s * .541, .273))
        a = Vector((1, 0, .01)).normalized()
        revolve_shell = [(.0490, -.115), (.0500, -.010), (.0505, 0), (.0492, .0018), (.0478, 0), (.0472, -.012)]
        e1 = Vector((0, 1, 0))
        e2 = a.cross(e1)
        rows = [[o + (e1 * x + e2 * y) * r + a * h for x, y in ring(64, 1)] for r, h in revolve_shell]
        loft(f"exhaust_tip_{nm}", rows, "tip", "Body", True, angle=50)
        rows = [[o + (e1 * x + e2 * y) * r + a * h for x, y in ring(64, 1)] for r, h in ((.0472, -.012), (.0465, -.110), (.0300, -.112), (.0290, -.20), (.0002, -.20))]
        loft(f"exhaust_inside_{nm}", rows, "soot", "Body", True, angle=50)
        path = curve([Vector((4.245, s * .541, .272)), Vector((4.215, s * .510, .280)), Vector((4.190, s * .450, .300)), Vector((4.170, s * .400, .318))], 6)
        tube(f"exhaust_pipe_{nm}", path, .030, "steel", "Body", 24)


def housings():
    """Closed liners inside the wheel arches, with the suspension that shows behind the wheels."""
    for nm, ax, r, z0 in ARCHES:
        inner = .545 if nm == "front" else .560
        line = [p for p in arch(ax, r + .0012, z0) if p[1] > .165]
        line = sorted(line, key=lambda p: math.atan2(p[1] - .10, p[0] - ax))
        rows = [[Vector((x, side_y(x, max(z, .20)) - .0095, z)) for x, z in line], [Vector((x, side_y(x, max(z, .20)) - .035, z + .010 * ((z - z0) / r))) for x, z in line], [Vector((x, inner, z + .010 * ((z - z0) / r))) for x, z in line]]
        v, f = skin(rows, False)
        k = len(line)
        both(f"wheel_housing_{nm}", v, f + [tuple(range(2 * k, 3 * k))], "black", "Body", 60)
        x, z = ax, (.298 if nm == "front" else .314)
        track = .755 if nm == "front" else .770
        for s, sd in SIDES:
            tube(f"upper_arm_{nm}_{sd}", [(x - .10, s * .555, z + .115), (x, s * (track - .075), z + .100), (x + .10, s * .555, z + .115)], .011, "cast", "Body", 12)
            tube(f"lower_arm_{nm}_{sd}", [(x - .15, s * .555, z - .085), (x, s * (track - .060), z - .105), (x + .15, s * .555, z - .085)], .014, "cast", "Body", 12)
            o = Vector((x + .035, s * (track - .125), z - .075))
            t = Vector((x + .035, s * .575, z + .220)) - o
            revolve(f"damper_{nm}_{sd}", o, t, [(.022, 0), (.022, t.length * .55), (.010, t.length * .56), (.010, t.length)], "engine_black", "Body", 24)
            turns = 7
            path = [o + t.normalized() * (t.length * (.30 + .62 * q)) + (t.orthogonal().normalized() * math.cos(q * turns * 6.2832) + t.normalized().cross(t.orthogonal().normalized()) * math.sin(q * turns * 6.2832)) * .036 for q in np.linspace(0, 1, 150)]
            tube(f"spring_{nm}_{sd}", path, .0058, "red_plastic", "Body", 8)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    material("alu_text", (.80, .81, .82), .4)
    body()
    for part in (spoiler, mirrors, wipers, antenna, housings, exhaust, wheels):
        part()
    from engine import engine
    engine()
    if "exterior" not in args:  # quick build while working on the body
        from interior import interior
        interior()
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
    if "exterior" not in args:
        sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared"))
        import lights
        lights.install("nsx")
        lights.set_state("off")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


main()
