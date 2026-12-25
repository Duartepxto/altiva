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
WINDOW = clip(outset(CHROME, -.016), (1.592, 1), (1.592, 0))  # without the front tip, where the inner edge would cross itself
PANES = []  # window outlines, filled while cutting, for the trim inside
GRILLE = rounded(sym([(.741, 0), (.745, .428), (.600, .343), (.576, .318), (.518, 0)]), [0, .010, .03, .03, .03, .03, .03, .010], 6)
MESH = rounded(sym([(.700, 0), (.704, .384), (.613, .318), (.601, .300), (.561, 0)]), [0, .008, .02, .02, .03, .02, .02, .008], 6)
HEAD = Facing((-.72, .69, 0))
HEADLIGHT = [(.672, .889, .797), (.478, .816, .773), (.324, .665, .753), (.226, .492, .741), (.169, .445, .680), (.179, .538, .626), (.289, .692, .655), (.447, .839, .690), (.560, .888, .712)]
INTAKE = rounded(sym([(.428, 0), (.424, .392), (.388, .428), (.318, .452), (.290, .455), (.282, 0)]), [0, .03, .03, .03, .012, .02, .012, .03, .03, .03], 5)
POCKET = rounded([(.396, .512), (.430, .528), (.427, .634), (.421, .702), (.392, .738), (.336, .765), (.301, .746), (.288, .705), (.283, .623), (.281, .535), (.289, .488)],
                 [.02, .015, .05, .03, .03, .015, .03, .03, .05, .03, .012], 5)
TAIL = Facing((.62, .78, 0))
LAMP_OUTER = [(4.243, .785, .930), (4.319, .740, .948), (4.411, .672, .949), (4.481, .620, .920), (4.556, .6245, .792), (4.422, .768, .789), (4.352, .803, .793)]
LAMP_INNER = rounded([(.922, .6010), (.901, .545), (.8855, .300), (.782, .364), (.788, .6095)], [.004, .08, .008, .010, .004], 5)
TAILGATE = [(.527, 0), (.525, .240), (.529, .548), (.560, .588), (.652, .595), (.784, .6175), (.916, .6085), (.965, .622), (1.013, .634), (1.045, .632), (1.110, .614), (1.290, .553), (1.60, .530), (1.60, 0)]
REAR_GLASS = [(.9705, 0), (.9765, .300), (.9905, .480), (1.010, .582), (1.042, .6215), (1.110, .6035), (1.300, .5400), (1.300, 0)]
SENSORS_F = ((.535, .775), (.500, .400))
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
    """Finger recess behind each door handle and the chrome handle: a blade with pointed ends, arched below, and a separate rear cap."""
    for nm, a, c in HANDLES:
        size = c[0] - a[0]
        line = lambda u: (a[0] + size * u, a[1] + (c[1] - a[1]) * u)
        m = line(.437)
        bowl = [(m[0] + x, m[1] - .0125 + z + x * .06) for x, z in ring(56, .0665, .0375)]
        b.cut(bowl, "y", .5, 1.2, both=True)
        recess(f"handle_bowl_{nm}", [(x, side_y(x, z), z) for x, z in bowl], (0, -1, 0), .026, "paint", "paint", .62, True)
        out = lambda u: .0022 + .0225 * math.sin(math.pi * min(1, max(0, u))) ** .8

        def low(u):  # lower edge, as a share of the length: down to the corner, up over the fingers, down to the cap and up to the tip
            if u < .17:
                return .139 * (u / .17) ** .92
            if u < .69:
                return .139 - .066 * math.sin(math.pi * (u - .17) / .52) ** .72
            return .139 * (1 - ((u - .69) / .31) ** 1.55)

        def section(u):
            x, z = line(u)
            o, up, down = out(u), .0032 * math.sin(math.pi * u) ** .7 + .0006, max(low(u) * size, .0012)
            grip = min(1, max(0, min(u - .15, .71 - u) / .05))
            foot = .12 + .38 * grip  # the lower edge lies on the door at both ends and is free over the recess
            face = [(0, .30), (.05, .80), (.13, 1.0), (.24, 1.0), (.45, .90), (.70, .72), (.92, foot + .08), (1, foot)]
            back = [(1, foot - .36), (.5, .42 * grip - .10), (0, .30 - .36)]
            return [(x, side_y(x, z + up - (up + down) * t) + (o * h if i < len(face) else max(-.002, o * h - .004)), z + up - (up + down) * t) for i, (t, h) in enumerate(face + back)]
        for part, us in (("", np.concatenate([np.linspace(.004, .16, 9), [.17], np.linspace(.18, .68, 22), [.69, .7170]])), ("_cap", np.concatenate([[.7215], np.linspace(.73, .996, 14)]))):
            v, f = skin([section(float(u)) for u in us], True, True)
            for s, sd in SIDES:
                bevel(add(f"door_handle{part}_{nm}_{sd}", v if s > 0 else flip(v), f, "chrome", "Trim", 38), .0007)
        if nm == "front":  # key hole in the cap of the driver's door
            x, z = line(.79)
            z -= .0125
            y = side_y(x, z) + out(.79) * .82
            revolve("door_lock", (x, -y, z), (0, -1, 0), [(.0068, -.004), (.0068, .0004), (.0058, .0010), (.0050, .0002), (.0001, .0002)], "chrome_satin", "Trim", 28)
            slab("door_lock_slot", [(x - .0006, z - .0030), (x + .0006, z - .0030), (x + .0006, z + .0030), (x - .0006, z + .0030)], "y", -y - .0005, -y - .0001, "black", "Trim", .0001)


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
    hood = sym([(-.05, 0), (-.05, .60), (.27, .635), (.40, .715), (.55, .756), (.75, .778), (.95, .782), (1.15, .772), (1.312, .750)] + [(1.086 + .222 * (y / .745) ** 2.2, y) for y in np.linspace(.735, 0, 12)])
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

    def pod(name, t, r, h, prof, mat, dz=0., sides=48, caps=True, angle=35):
        u = u1 + (u0 - u1) * t
        lo, hi = height(u)
        o = HEAD.at(u, (lo + hi) / 2 + dz, h)
        a = look.orthogonal().normalized()
        e = look.cross(a)
        v, f = skin([[o + (a * x + e * y) * q * r + look * d for x, y in ring(sides, 1)] for q, d in prof], True, caps)
        both(name, v, f, mat, "Lights", angle)
    return pods(pod, height, u0, u1)


def facets(name, lay, a, b, c, d, nu, nv, relief, mat, col="Lights"):
    """Patch of small pyramids, as in moulded reflectors: spans a..b by c..d in the drawing plane, on both sides of the car."""
    v, f = [], []
    for i in range(nu):
        for j in range(nv):
            u0, u1 = a + (b - a) * i / nu, a + (b - a) * (i + 1) / nu
            z0, z1 = c + (d - c) * j / nv, c + (d - c) * (j + 1) / nv
            n, sg = len(v), 1 if (i + j) % 2 else -1
            v += [lay(u0, z0, 0), lay(u1, z0, 0), lay(u1, z1, 0), lay(u0, z1, 0), lay(u0 + (u1 - u0) * (.5 + .22 * sg), (z0 + z1) / 2, relief)]
            f += [(n, n + 1, n + 4), (n + 1, n + 2, n + 4), (n + 2, n + 3, n + 4), (n + 3, n, n + 4)]
    both(name, v, f, mat, col, 3)


def flutes(name, lay, cols, lo, hi, rows, depth, curl, mat, seed=1, col="Lights"):
    """Moulded reflector: upright strips, each a small mirror of its own, on a hollow back. cols are the borders of the strips along u."""
    r = np.random.default_rng(seed)
    v, f, k = [], [], 5
    for u0, u1 in zip(cols, cols[1:]):
        for j in range(rows):
            n, turn, sg = len(v), r.uniform(-.0022, .0022), r.choice((-1, 1))
            for a in np.linspace(0, 1, k):
                for b_ in np.linspace(0, 1, k):
                    u, q = u0 + (u1 - u0) * a, (j + b_) / rows
                    h = -depth * (1 - (2 * q - 1) ** 2) + curl * sg * 4 * a * (1 - a) + turn * (2 * a - 1)
                    v.append(lay(u, lo(u) + (hi(u) - lo(u)) * q, h))
            f += [(n + i * k + m, n + (i + 1) * k + m, n + (i + 1) * k + m + 1, n + i * k + m + 1) for i in range(k - 1) for m in range(k - 1)]
    both(name, v, f, mat, col, 30)


def pods(pod, height, u0, u1):
    at = lambda t: u1 + (u0 - u1) * float(t)

    def P(t, q):
        lo, hi = height(at(t))
        return at(t), lo + (hi - lo) * q
    # Satin mask with an opening for every lamp behind it
    face = -.0135
    disc = [(at(.475) + .0555 * x, sum(height(at(.475))) / 2 + .0555 * y) for x, y in ring(72, 1)]
    disc = [(u, min(max(z, height(u)[0] + .0065), height(u)[1] - .0065)) for u, z in disc]
    upper = [P(.115, .60), P(.115, .90), P(.200, .915), P(.350, .915), P(.350, .60), P(.230, .60)]
    lower = [P(.150, .085), P(.150, .27), P(.250, .27), P(.355, .27), P(.355, .085), P(.250, .085)]
    guide = [P(.085, .355), P(.085, .455), P(.230, .465), P(.368, .475), P(.368, .355), P(.230, .355)]
    dark = [P(.578, .12), P(.590, .50), P(.578, .90), P(.625, .90), P(.652, .87), P(.670, .5), P(.652, .13), P(.620, .12)]
    turn = [P(.800, .20), P(.775, .55), P(.785, .86), P(.850, .84), P(.905, .70), P(.905, .30), P(.860, .20)]
    holes = [rounded(q, r, 5) for q, r in ((upper, .005), (lower, .005), (guide, .003), (dark, .006), (turn, .009))]
    ts = np.linspace(.028, .975, 60)
    mask = [(at(t), height(at(t))[0] + .0052) for t in ts] + [(at(t), height(at(t))[1] - .0052) for t in ts[::-1]]
    for s, nm in SIDES:
        sheet(f"headlight_mask_{nm}", mask, [disc] + holes, lambda u, z, s=s: (lambda p: (p.x, s * p.y, p.z))(HEAD.at(u, z, face)), "lamp_satin", "Lights", .0045)
    for nm, hole, deep, mat in (("upper", holes[0], .034, "reflector"), ("lower", holes[1], .030, "reflector"), ("guide", holes[2], .012, "lamp_dark"), ("dark", holes[3], .030, "lamp_dark"), ("turn", holes[4], .030, "reflector")):
        rows = [[HEAD.at(u, z, face + h) for u, z in outset(hole, g)] for g, h in ((.0016, .0002), (.0012, .0014), (.0002, .0014), (-.0006, 0), (-.0010, -deep))]
        both(f"headlight_wall_{nm}", *skin(rows), "chrome" if nm != "dark" else mat, "Lights", 50)
        if nm in ("guide", "dark"):
            c = HEAD.at(sum(p[0] for p in hole) / len(hole), sum(p[1] for p in hole) / len(hole), face - deep)
            k = len(hole)
            both(f"headlight_back_{nm}", rows[-1] + [c], [(i, (i + 1) % k, k) for i in range(k)], mat, "Lights")
    # Projector: chrome shroud with a wide ring, dark throat and glass ball
    look = Vector((-.93, .36, 0)).normalized()
    lip = [HEAD.at(u, z, face + .0005) for u, z in disc]
    o = HEAD.at(at(.475), sum(height(at(.475))) / 2, -.034)
    rows = [lip, [p + HEAD.d * .0018 for p in lip]]
    for k, r, d in ((.22, .0520, .0040), (.55, .0490, .0060), (.85, .0455, .0030), (1, .0440, -.012)):
        ring_ = [(p - o) - look * (p - o).dot(look) for p in lip]
        rows.append([p.lerp(o + q.normalized() * r + look * d, k) + HEAD.d * .0026 * (1 - k) for p, q in zip(lip, ring_)])
    both("headlight_shroud", *skin(rows), "chrome", "Lights", 60)
    pod("headlight_ring", .475, .049, -.034, [(.90, -.012), (.86, .002), (.80, .004), (.77, -.002), (.75, -.012)], "lamp_dark", sides=96)
    pod("headlight_projector", .475, .049, -.034, [(.76, -.008), (.71, .003), (.57, .012), (.37, .019), (.16, .0220), (.01, .0225)], "lens_core", sides=96)
    # Fluted reflectors on both sides of the bar
    rnd = np.random.default_rng(5)

    def strips(t0, t1, n):
        w = rnd.uniform(.6, 1.5, n)
        return [at(t0 + (t1 - t0) * q) for q in np.concatenate([[0], np.cumsum(w) / w.sum()])]
    lay = lambda u, z, h: HEAD.at(u, z, face - .010 + h)
    edge = lambda q: lambda u: height(u)[0] + (height(u)[1] - height(u)[0]) * q
    flutes("headlight_reflector_upper", lay, strips(.108, .358, 15), edge(.585), edge(.930), 2, .020, .0034, "reflector", 7)
    flutes("headlight_reflector_lower", lay, strips(.143, .362, 12), edge(.070), edge(.285), 1, .016, .0034, "reflector", 9)
    # Heavy chrome bar over a clear, ribbed light guide
    rows = []
    for t in np.linspace(.075, .378, 24):
        lo, hi = height(at(t))
        m, w = lo + (hi - lo) * .535, (hi - lo) * .055
        rows.append([HEAD.at(at(t), m + dz * w, h) for dz, h in ((-1, face - .001), (-.95, face + .0030), (-.6, face + .0052), (.6, face + .0052), (.95, face + .0030), (1, face - .001))])
    both("headlight_bar", *skin(rows, True, True), "chrome", "Lights")
    v, f = [], []
    for t in np.linspace(.092, .362, 58):
        k, (lo, hi) = len(v), height(at(t))
        for q in (.362, .455):
            v += [HEAD.at(at(t) + a, lo + (hi - lo) * q, h) for a, h in ((-.0012, face - .0060), (0, face - .0030), (.0012, face - .0060))]
        f += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]
    both("headlight_guide", v, f, "lens_clear", "Lights", 20)
    # Outer light guide: a stepped chrome box with a ribbed window, in front of the dark field
    for k, (g, h, mat) in enumerate(((.0060, -.010, "chrome"), (.0030, -.005, "chrome"), (0, -.001, "lens_clear"))):
        box = [(p[0], p[1]) for p in (P(.585, .40), P(.640, .42), P(.640, .62), P(.585, .64))]
        o = rounded(outset(box, g), .0015, 3)
        both(f"headlight_window{k + 1}", *skin([[HEAD.at(u, z, face + d) for u, z in o] for d in (-.028, h)], True, True), mat, "Lights", 30)
    lo, hi = edge(.425), edge(.615)
    v, f = [], []
    for t in np.linspace(.590, .636, 12):
        k = len(v)
        for z in (lo(at(t)), hi(at(t))):
            v += [HEAD.at(at(t) + a, z, face + h) for a, h in ((-.0010, -.0009), (0, .0008), (.0010, -.0009))]
        f += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]
    both("headlight_window_ribs", v, f, "lens_clear", "Lights", 20)
    # Indicator: a slanted pocket with narrow flutes and an amber bulb
    flutes("headlight_reflector_turn", lay, strips(.770, .912, 11), edge(.17), edge(.89), 2, .016, .0026, "reflector", 11)
    pod("headlight_bulb_outer", .840, .030, -.036, [(.20, -.012), (.20, .006), (.14, .012), (.01, .013)], "indicator", dz=.002)
    # Chrome arc that divides the projector from the indicator
    arc = []
    for q in np.linspace(.035, .965, 30):
        u = at(.690 + .030 * math.sin(math.pi * q) - .030 * (abs(2 * q - 1) ** 5))
        lo, hi = height(u)
        arc.append((u, lo + (hi - lo) * q))
    both("headlight_arc", *skin([[HEAD.at(u + a, z, h) for a, h in ((-.0075, -.030), (-.0075, -.0105), (-.0055, -.0072), (0, -.0062), (.0055, -.0072), (.0075, -.0105), (.0075, -.030))] for u, z in arc], False, False), "chrome", "Lights")


def grille():
    """Chrome frame with a V-shaped lower edge, two blades on each side and the badge."""
    n = len(GRILLE)
    lerp = lambda t: [(a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t) for a, c in zip(GRILLE, MESH)]
    rows = [[on_front(y, z, h) for z, y in lerp(t)] for t, h in ((.0, .006), (.0, -.001), (.04, -.0040), (.14, -.0066), (.40, -.0084), (.70, -.0082), (.92, -.0060), (.98, -.0030), (1.0, .004), (1.0, .040))]
    loft("grille_frame", rows, "chrome", "Trim", True, angle=50)
    rim = [on_front(y, z, .014) for z, y in lerp(1.01)]
    recess("grille_duct", rim, (1, 0, 0), .085, "black_satin", "black", .97)
    inner = [(y, z) for z, y in lerp(1.02)]
    bars("grille_louvres", inner, lambda y, z, d: on_front(y, z, .040 + d), np.arange(.560, .712, .0125), .0028, .020, "black_satin", "Aero")
    for k, (y1, z1, y0, z0) in enumerate(((.362, .6875, .060, .6555), (.334, .6410, .060, .6035))):
        rows = []
        for t in np.linspace(0, 1, 26):
            y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - .004 * math.sin(math.pi * t)
            q = .0040 + .0072 * t ** .8
            rows.append([on_front(y, z + dz * q, h) for dz, h in ((-1, .0085), (-.94, .0035), (-.80, .0020), (.80, .0085), (.95, .0100), (1, .014), (.95, .040), (-.95, .040))])
        both(f"grille_blade{k + 1}", *skin(rows, True, True), "chrome", "Trim")
    bx = on_front(0, .632, 0).x - .006
    honda("badge_front", lambda u, v, h: Vector((bx - h - (v * .30 if v < 0 else v * -.10) * .0 + (v + .0) * .24, u, .632 + v)), .118, .098, "Trim", True)


def dome(name, poly, lay, t, w, mat, col):
    """Emblem part with a rolled edge, so that it catches the light like cast chrome."""
    rows = [[lay(*p, h) for p in outset(poly, -g)] for g, h in ((0, 0), (0, t * .45), (w * .12, t * .72), (w * .45, t * .93), (w, t))]
    loft(f"{name}_edge", rows, mat, col, True, angle=50)
    return sheet(name, outset(poly, -w), [], lambda u, v: lay(u, v, t), mat, col, .004)


def honda(name, lay, w, h, col, plate_=False):
    """The Honda H, traced from a close-up: legs that lean inwards and widen towards a low, thin bridge, in a rounded frame."""
    k = lambda pts: [(x * w, y * h) for x, y in pts]
    at = lambda q: rounded(k([(-.445 * q[0], -.5 * q[1]), (.445 * q[0], -.5 * q[1]), (.5 * q[0], .5 * q[1]), (-.5 * q[0], .5 * q[1])]), [r * h * q[2] for r in (.24, .24, .20, .20)], 9)
    outer, inner = at((1, 1, 1)), at((.868, .850, .80))
    t = .0052 * h / .098
    mix = lambda a: [((1 - a) * p[0] + a * q[0], (1 - a) * p[1] + a * q[1]) for p, q in zip(outer, inner)]
    loft(f"{name}_frame", [[lay(*p, hh) for p in mix(a)] for a, hh in ((0, -.004), (0, t * .35), (.12, t * .75), (.35, t), (.65, t), (.88, t * .75), (1, t * .35), (1, -.004))], "chrome", col, True, angle=50)
    valley = [(.285, .432), (.225, .215), (.170, .035), (.140, -.035), (.100, -.075), (.050, -.090), (0, -.093)]
    arch_ = [(0, -.180), (.050, -.184), (.088, -.200), (.112, -.235), (.132, -.300), (.162, -.432)]
    top = [(p.x, p.y) for p in curve([(*c, 0) for c in valley], 4)]
    low = [(p.x, p.y) for p in curve([(*c, 0) for c in arch_], 4)]
    right = top[::-1] + [(.376, .432), (.330, 0), (.285, -.432)] + low[::-1]  # from the valley, round the leg, back to the arch
    letter = resample(k(right[:-1] + [(-x, y) for x, y in right[::-1][:-1]]), .0022 * h / .098)
    dome(f"{name}_h", letter, lay, t * .95, .0032 * h / .098, "chrome", col)
    if plate_:
        rows = [[lay(*p, q) for p in outset(outer, g)] for g, q in ((.017, -.040), (.0155, -.012), (.012, -.004), (.0035, -.0005), (-.004, -.0012), (-.006, -.009))]
        v, f = skin(rows)
        add(f"{name}_holder", v, f + [tuple(range(len(v) - len(outer), len(v)))], "black_satin", col, 50)


def lower_front():
    lay = lambda y, z, d: on_front(y, z, .012 + d)
    ring_ = [on_front(y, z, .0005) for z, y in INTAKE]
    recess("intake_duct", ring_, (1, 0, 0), .10, "black_satin", "black", .97)
    poly = [(y * .995, .355 + (z - .355) * .985) for z, y in INTAKE]
    honeycomb("intake_mesh", poly, lay, "black_satin", "Aero", .0205, .0042, .022, 3.0)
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
    bpy.data.objects["cowl"].location.z = -.012
    for i, dx in enumerate((.050, .058, .066, .074)):
        for k, (y0, y1) in enumerate(((.05, .30), (.34, .58))):
            seam(f"cowl_slot{i + 1}{k + 1}", [(base(y, 1.040 + dx), y, top_z(base(y, 1.040 + dx), y)) for y in np.linspace(y0, y1, 7)], "black", "Body", .0034)
            for sd in ("R", "L"):
                bpy.data.objects[f"cowl_slot{i + 1}{k + 1}_{sd}"].location.z = -.012
    # Printed band at the foot of the glass, breaking up into dots
    under = lambda x, y: lift((x, y, top_z(x, y)), -.0080)
    ys = np.linspace(-.655, .655, 67)
    wide = lambda y: .088 + .018 * (abs(y) / .655) ** 6
    loft("windscreen_band", [[under(base(abs(y), 1.150) + wide(y) * t, y) for y in ys] for t in (0, .5, 1)], "frit", "Glass")
    v, f = [], []
    for i in range(6):
        r = .00155 * (1 - i / 7.5)
        for y in np.arange(-.65, .65, .0040) + .002 * (i % 2):
            c, n = under(base(abs(y), 1.150) + wide(y) + .0014 + .0034 * i, y), len(v)
            v += [c + Vector((r * a, r * c_, r * a * .45)) for a, c_ in ring(6, 1)]
            f.append(tuple(range(n, n + 6)))
    add("windscreen_dots", v, f, "frit", "Glass")
    # Black border beside the pillars and along the roof, wider with a field of dots above the mirror
    edge_x, edge_y = (1.500, 1.671, 1.80, 1.93), (.642, .6155, .601, .588)
    xs = np.linspace(1.515, 1.985, 32)
    for s, nm in SIDES:
        rows = [[under(x, s * (float(np.interp(x, edge_x, edge_y)) + .012 - w)) for x in xs] for w in (0, .020, .040, .058)]
        loft(f"windscreen_side_{nm}", rows, "frit", "Glass")
    top = lambda y: 1.925 + .070 * (y / .57) ** 2 + .008
    loft("windscreen_top", [[under(top(y) - w * (.030 + .045 * math.exp(-(y / .13) ** 6)), y) for y in np.linspace(-.58, .58, 90)] for w in (0, .5, 1)], "frit", "Glass")
    v, f = [], []
    for i in range(7):
        r = .0016 * (1 - i / 9)
        for y in np.arange(-.56, .56, .0042) + .0021 * (i % 2):
            c, n = under(top(y) - .030 - .045 * math.exp(-(y / .13) ** 6) - .0014 - .0036 * i, y), len(v)
            v += [c + Vector((r * a, r * c_, r * a * .45)) for a, c_ in ring(6, 1)]
            f.append(tuple(range(n, n + 6)))
    add("windscreen_dots_top", v, f, "frit", "Glass")
    roof = rounded([(2.205, -.468), (2.705, -.468), (2.705, .468), (2.205, .468)], .055, 8)
    b.cut(roof, "z", 1.2, 1.5, "sunroof", "glass_dark", "Glass", thick=.005, gap=.001)
    b.cut(outset(roof, .009), "z", 1.2, 1.5, "sunroof_seal", "black_satin", "Glass", thick=.010, gap=.0006)
    band = lambda poly, lay, a, z: [[lay(*p, z) for p in outset(resample(poly, .02), g)] for g in (a, 0, -.012)]
    loft("windscreen_frit", band(screen, lambda x, y, h: lift((x, y, top_z(x, y)), h), .020, -.0085), "frit", "Glass", True)
    loft("sunroof_frit", band(roof, lambda x, y, h: lift((x, y, top_z(x, y)), h), .016, -.0135), "frit", "Glass", True)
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
    bar = ((3.318, .80), (3.312, 1.5))
    pane("rear_door_glass", "glass_dark", left=move(lo, .062), right=bar)
    pane("rear_door_bar", "trim", left=bar, right=move(bar, .026))
    pane("rear_door_vent", "glass_dark", left=move(bar, .026), right=move(hi, -.022))
    pane("c_pillar", "trim", left=move(hi, -.022), right=move(hi, .016))
    pane("quarter_glass", "glass_dark", left=move(hi, .016))
    b.cut(CHROME, "y", .3, 1.2, "window_seal", "black_satin", "Trim", both=True, gap=.0004, thick=.008)
    rows = []
    for t, h in ((.0, -.002), (.02, .0022), (.18, .0046), (.5, .0056), (.82, .0046), (.98, .0020), (1., -.002)):
        rows.append([lift((x, side_y(x, z), z), h) for x, z in outset(CHROME, -.016 * t)])
    both("window_frit", *skin(band(CHROME, lambda x, z, h: lift((x, side_y(x, z), z), h), .008, -.0105)), "frit", "Glass", 60)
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
    pocket = rounded(sym([(.8800, 0), (.8795, .290), (.735, .386), (.728, 0)]), [0, .010, .016, .016, .010] if False else .010, 5)
    b.cut(pocket, "x", 4.0, 5)
    rim = [on_rear(y, z) for z, y in pocket]
    recess("plate_recess", rim, (-1, 0, 0), .020, "paint", "paint", .985)
    b.cut(LAMP_INNER, "x", 4.0, 5, "tail_lamp_inner", "lens_red", "Lights", both=True, thick=.004, gap=.0012)
    glass = rounded(sym(REAR_GLASS), .020, 5)
    b.cut(glass, "x", 4.0, 5, "rear_window", "glass_dark", "Glass", thick=.004)
    b.cut(outset(glass, .0045), "x", 4.0, 5, "rear_window_trim", "trim", "Glass", gap=.0008, thick=.005)
    loft("rear_window_frit", [[lift(on_rear(y, z), -.0075) for z, y in ([(z - (.045 if z > 1.2 else 0) - (z - 1.12) * k * .22, y * (1 - k * .13)) for z, y in resample(glass, .02)] if k else outset(resample(glass, .02), g))] for g, k in ((.018, 0), (0, 0), (0, 1))], "frit", "Glass", True)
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
        w = t.cross(n) * .0085
        rows.append([p - w - n * .003, p - w * .75 + n * .0035, p - w * .15 + n * .0070, p + w * .45 + n * .0062, p + w * .9 + n * .0025, p + w - n * .003])
    both("valance_lip", *skin(rows, True, True), "paint", "Aero")
    sensors("rear", SENSORS_R, lambda y, z: on_rear(y, z), 1)
    px = on_rear(0, .80).x
    number_plate("rear", lambda y, z, h: Vector((px - .012 + h - .30 * y * y, y, z)), .8025, 1)
    for s, nm in SIDES:  # plate lamps under the garnish
        slab(f"plate_lamp_{nm}", [(px - .060, s * .10 - .018), (px - .043, s * .10 - .018), (px - .043, s * .10 + .018), (px - .060, s * .10 + .018)], "z", .864, .871, "lens_flutes", "Lights", .001)
    c, up = on_rear(0, .926), (on_rear(0, .950) - on_rear(0, .902)).normalized()
    out = Vector((0, 1, 0)).cross(up)
    out = out if out.x > 0 else -out
    # The emblem is one stiff casting: it follows the sweep of the tailgate across the car, but stays straight in height
    seat = lambda u, v: Vector((on_rear(-u, c.z).x, -u, c.z)) + up * v
    out_by = max((on_rear(-u, seat(u, v).z) - seat(u, v)).dot(out) for u in np.linspace(-.036, .036, 7) for v in np.linspace(-.032, .032, 9))
    honda("badge_rear", lambda u, v, h: seat(u, v) + out * (h + out_by - .0004 if h > 0 else h - .008), .082, .068, "Trim")
    # Script on the left of the tailgate, as read from behind
    accord("badge_accord", lambda u, v, h: on_rear(-.384 + u, .912 + v + (u * .035), h), .205, "chrome", "Trim", .0022)


def resample_open(pts, step):
    out = [pts[0]]
    for a, c in zip(pts, pts[1:]):
        k = max(1, math.ceil(math.dist(a, c) / step))
        out += [(a[0] + (c[0] - a[0]) * i / k, a[1] + (c[1] - a[1]) * i / k) for i in range(1, k + 1)]
    return out


def tail_lamps(rim):
    """Red lenses. Outside a round bowl over a clear, ribbed oval; inside a jewelled round lamp, a red field and the reversing light."""
    us = [p[0] for p in rim]
    u0, u1 = min(us), max(us)  # u0 is the joint with the tailgate
    um, z0 = u0 + (u1 - u0) * .37, .8290

    def disc(name, u, z, a, e, h, mat, dome_=.002):
        rows = [[TAIL.at(u + x * a * k, z + y * e * k + x * a * k * .06, hh) for x, y in ring(48, 1)] for k, hh in ((1.0, -.001), (.97, h), (.80, h + dome_ * .6), (.4, h + dome_), (.02, h + dome_))]
        both(name, *skin(rows, True, True), mat, "Lights")
    disc("tail_oval_frame", um, z0, .0530, .0265, .0008, "lens_rose", .0004)
    disc("tail_oval", um, z0, .0475, .0218, .0012, "lens_smoke", .0004)
    for i, k in enumerate(np.linspace(-.82, .82, 9)):  # ribs across the oval
        w = .0465 * math.sqrt(1 - k * k)
        path = [TAIL.at(um + x * w, z0 + k * .0212 + x * w * .06, .0018) for x in np.linspace(-1, 1, 7)]
        for s, nm in SIDES:
            tube(f"tail_oval_rib{i + 1}_{nm}", [(p.x, s * p.y, p.z) for p in path], .0009, "lens_clear", "Lights", 6)
    c = (sum(us) / len(us), sum(p[1] for p in rim) / len(rim))
    path = [TAIL.at(c[0] + (u - c[0]) * .93, c[1] + (z - c[1]) * .91, .0002) for u, z in rim]
    for s, nm in SIDES:
        tube(f"tail_contour_{nm}", [(p.x, s * p.y, p.z) for p in path], .0010, "lamp_red", "Lights", 6, True)
    # Housings behind the glass
    sc = lambda k: [(c[0] + (u - c[0]) * k, c[1] + (z - c[1]) * k) for u, z in rim]
    both("tail_housing_outer", *skin([[TAIL.at(*p, h) for p in sc(k)] for k, h in ((1.0, -.0045), (.95, -.026), (.55, -.032), (.02, -.034))]), "lamp_dusk", "Lights", 30)
    q = (sum(p[1] for p in LAMP_INNER) / len(LAMP_INNER), sum(p[0] for p in LAMP_INNER) / len(LAMP_INNER))
    sc = lambda k: [(q[0] + (y - q[0]) * k, q[1] + (z - q[1]) * k) for z, y in LAMP_INNER]
    both("tail_housing_inner", *skin([[on_rear(y, z, h) for y, z in sc(k)] for k, h in ((1.0, -.0045), (.96, -.030), (.02, -.030))]), "lamp_dusk", "Lights", 30)

    def bowl(name, at, a, b, r):
        rows = [[at(a + x * r * k, b + y * r * k, h) for x, y in ring(40, 1)] for k, h in ((1.06, -.028), (1.05, -.0075), (1.0, -.0065), (.94, -.0080), (.80, -.019), (.45, -.027), (.02, -.029))]
        both(name, *skin(rows), "lamp_bowl", "Lights", 25)
        v, f = [], []
        for n, rr, r1 in ((14, .74, .115), (9, .44, .115), (1, 0, .16)):  # jewels
            for i in range(n):
                t = 2 * math.pi * i / n
                o = len(v)
                cx, cy = a + math.cos(t) * r * rr, b + math.sin(t) * r * rr
                v += [at(cx + x * r * r1, cy + y * r * r1, -.0175) for x, y in ring(8, 1)] + [at(cx, cy, -.0085)]
                f += [(o + j, o + (j + 1) % 8, o + 8) for j in range(8)]
        both(f"{name}_jewels", v, f, "lamp_bowl", "Lights", 12)
    bowl("tail_bowl_outer", TAIL.at, u0 + (u1 - u0) * .33, .8965, .0400)
    bowl("tail_bowl_inner", on_rear, .5300, .8495, .0430)
    # Inner lamp: rows of small cells, each with its own diode. Outer lamp: steps that fan out to a light guide along the edge
    lay = lambda y, z, h: on_rear(y, z, -.012 + h)
    flutes("tail_field_inner", lay, np.linspace(.345, .474, 10), lambda y: .829, lambda y: .878, 3, .0, -.0045, "lamp_bowl", 3)
    v, f = [], []
    for y in np.linspace(.345, .474, 10)[:-1] + .0072:
        for z in (.8372, .8535, .8698):
            n = len(v)
            v += [on_rear(y + .0024 * a, z + .0024 * c_, -.0085) for a, c_ in ring(10, 1)] + [on_rear(y, z, -.0065)]
            f += [(n + j, n + (j + 1) % 10, n + 10) for j in range(10)]
    both("tail_diodes", v, f, "light_red", "Lights", 60)
    a0, a1 = u0 + (u1 - u0) * .555, u0 + (u1 - u0) * .815
    v, f = [], []
    for i in range(6):
        n = len(v)
        for q in np.linspace(0, 1, 9):
            u = a0 + (a1 - a0) * q
            z0_, z1_ = .806 + (.0195 - .0010 * q) * i + .004 * q, .806 + (.0195 - .0010 * q) * (i + .86) + .004 * q
            v += [TAIL.at(u, z0_, -.022), TAIL.at(u, z0_ + .0012, -.0085), TAIL.at(u, (z0_ + z1_) / 2, -.0100), TAIL.at(u, z1_, -.0220)]
        f += [(n + 4 * j + k, n + 4 * j + k + 1, n + 4 * j + k + 5, n + 4 * j + k + 4) for j in range(8) for k in range(3)]
    both("tail_steps", v, f, "lamp_bowl", "Lights", 30)
    side = [p for p in resample_open([(u0 + (u1 - u0) * .845, .805), (u0 + (u1 - u0) * .915, .860), (u0 + (u1 - u0) * .865, .930)], .004)]
    path = [Vector(TAIL.at(p.x, p.y, -.011)) for p in curve([(*p, 0) for p in (side[0], side[len(side) // 2], side[-1])], 14)]
    for s, nm in SIDES:
        tube(f"tail_guide_{nm}", [(p.x, s * p.y, p.z) for p in path], .0052, "light_red", "Lights", 10)
    lamp = rounded([(.7970, .358), (.7970, .474), (.8240, .474), (.8240, .344)], .004, 4)
    for s, nm in SIDES:
        sheet(f"reversing_light_{nm}", lamp, [], lambda z, y, s=s: (lambda p: (p.x, s * p.y, p.z))(on_rear(y, z, .0008)), "lens_clear", "Lights", .008)
    facets("reversing_cells", lambda y, z, h: on_rear(y, z, .0009 + h), .362, .470, .7995, .8215, 9, 2, .0016, "lens_clear")
    frame = [[on_rear(y, z, h) for z, y in outset(lamp, g)] for g, h in ((0, .0012), (.0030, .0012), (.0040, -.001))]
    both("reversing_frame", *skin(frame), "lens_rose", "Lights")


# ---------------------------------------------------------------- parts on the body
def spoiler():
    rows, w = [], .560
    for y in np.linspace(-w, w, 49):
        q = abs(y) / w
        tip = 4.340 - .110 * q ** 2.8
        z1 = 1.3290 - .008 * q ** 2 - .046 * q ** 8
        x0 = 4.035
        a = Vector((x0, y, top_z(x0, y) + .0004))
        slope = (top_z(x0, y) - top_z(x0 - .08, y)) / .08
        z1 = min(z1, a.z + slope * (tip - x0) + .020)  # leaves the roof without turning up
        top = []
        for t in np.linspace(0, 1, 14):
            x = x0 + (tip - x0) * t
            c = a.z + slope * (x - x0)
            top.append(Vector((x, y, c * (1 - t * t) + z1 * t * t if t < 1 else z1)))
        under = [Vector((tip + .0015, y, z1 - .008)), Vector((tip - .003, y, z1 - .022)), Vector((tip - .05, y, z1 - .024))]
        p = on_rear(y, 1.262, -.004)
        rows.append(top + under + [Vector((min(p.x, tip - .06), y, min(1.280, z1 - .018))), Vector((min(p.x, tip - .06) - .05, y, min(1.280, z1 - .018))), Vector((x0, y, a.z - .02))])
    bevel(loft("spoiler", rows, "paint", "Aero", True, True, 40), .002)
    light = [[(4.340 - .110 * (abs(y) / w) ** 2.8 + h, y, 1.3290 - .008 * (y / w) ** 2 - dz) for h, dz in ((-.012, .0045), (.0022, .0055), (.0002, .0195), (-.012, .0205))] for y in np.linspace(-.150, .150, 14)]
    loft("brake_light_high", light, "lamp_red", "Lights", True, True)


def rails():
    """Silver rails that end in the roof, with black feet in the two gaps."""
    pts = [(2.285, .561, 1.333), (2.345, .558, 1.366), (2.420, .555, 1.409), (2.520, .550, 1.435), (2.763, .540, 1.4490), (3.252, .519, 1.4385), (3.739, .487, 1.4125), (3.900, .475, 1.394), (3.985, .467, 1.371), (4.045, .461, 1.340)]
    path = curve(pts, 10)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = Vector((0, 1, 0)).cross(t)
        n = n if n.z > 0 else -n
        e = min(1, .62 + i / 16, .62 + (len(path) - 1 - i) / 16)
        roof_ = Vector((p.x, p.y, top_z(p.x, p.y) - .006))
        ends = max(1 - (p.x - 2.300) / .235, 1 - (4.045 - p.x) / .030)  # the front end is solid down to the roof; the rear one stands on a long black foot
        k = min(1, max(0, ends / .18))
        low = [p + Vector((0, c * .0175 * e, 0)) - n * .0165 for c in (1, -1)]
        low = [q + (Vector((q.x, q.y + c * .004, roof_.z)) - q) * (k * k * (3 - 2 * k) if q.z > roof_.z else 0) for q, c in zip(low, (1, -1))]
        rows.append([p + Vector((0, c * .0185 * e, 0)) + n * d * .0120 for c, d in ((-1, -.2), (-.97, .45), (-.80, .85), (-.4, 1.0), (.4, 1.0), (.80, .85), (.97, .45), (1, -.2))] + low)
    k = min(range(len(path)), key=lambda j: abs(path[j].x - 2.560))
    gap = [Vector(p).lerp(q, .06) for p, q in zip(rows[k], rows[k + 1])]
    both("roof_rail_front", *skin(rows[:k + 1], True, True), "silver", "Trim")
    both("roof_rail", *skin([gap] + rows[k + 1:], True, True), "silver", "Trim")
    for k, (x0, x1) in enumerate(((3.330, 3.400), (3.775, 4.036))):
        rows = []
        for x in np.linspace(x0, x1, 8 if k == 0 else 24):
            i = min(range(len(path)), key=lambda j: abs(path[j].x - x))
            p = path[i]
            z = top_z(x, p.y)
            rows.append([(x, p.y - .013, z - .004), (x, p.y - .012, p.z - .014), (x, p.y + .012, p.z - .014), (x, p.y + .013, z - .010)])
        both(f"rail_foot{k + 1}", *skin(rows, True, True), "black_satin", "Trim")
    # Joint between roof and side panel, a black strip under the rails
    seam("roof_ditch", [(x, y, 1.4) for x, y in ((2.045, .590), (2.30, .580), (2.76, .562), (3.25, .541), (3.74, .510), (4.02, .487), (4.10, .480))], "black_satin", "Trim", .009)


def mirrors():
    """Tall housings: egg-shaped in front, flat behind, painted above a black lower part, with a small clear indicator at the outer end."""
    n, m, rows = 80, 44, []
    y0, y1 = .868, 1.0555
    for t in np.linspace(0, 1, m):
        e = min(1, (max(0, 1 - ((t - .40) / .602) ** 4)) ** .42) if t > .40 else min(1, .90 + .25 * t)
        y = y0 + (y1 - y0) * t
        back = 1.782 + .034 * t ** 1.5
        cz, hz = .9885 + .004 * t, .0735 * e
        r = []
        for x, z in ring(n, 1):
            x, z = math.copysign(abs(x) ** (.95 if x < 0 else .45), x), math.copysign(abs(z) ** .74, z)
            r.append(Vector((back - .040 + x * (.118 * e if x < 0 else .040 * min(1, e * 1.3)), y, cz + z * hz - (.016 * e * max(0, -x) ** 1.6))))
        rows.append(r)
    v, f = skin(rows, True, True)
    mid = lambda q: sum((v[i] for i in q), Vector()) / len(q)
    split, parts = .9630, {"cap": [], "base": [], "indicator": []}
    for q in f:
        c = mid(q)
        lens = c.y > .990 and split - .023 < c.z < split and c.x > 1.735 - .3 * max(0, c.y - 1.03) and len(q) == 4 and c.x < 1.782 + .034 * ((c.y - y0) / (y1 - y0)) ** 1.5 - .003
        parts["indicator" if lens else "cap" if c.z > split else "base"].append(q)
    for nm, mat in (("cap", "paint"), ("base", "black_satin"), ("indicator", "lens_clear")):
        both(f"mirror_{nm}", v, parts[nm], mat, "Lights" if nm == "indicator" else "Trim", 50)
    # Glass on the flat rear face, set in a narrow black frame
    glass = rounded([(.882, .932), (1.030, .936), (1.041, .980), (1.036, 1.030), (1.000, 1.046), (.884, 1.046)], .016, 6)
    pts = [Vector((1.782 + .034 * ((y - y0) / (y1 - y0)) ** 1.5 + .0008, y, z)) for y, z in glass]
    k = len(pts)
    both("mirror_glass", pts + [p + Vector((.0012, 0, 0)) for p in pts], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], "mirror", "Glass")
    # Foot: from the black triangle at the front of the window into the housing
    rows = []
    for t in np.linspace(0, 1, 14):
        y = .775 + .110 * t
        hx, hz = .066 - .016 * t, .030 - .006 * math.sin(math.pi * t)
        rows.append([Vector((1.715 + .028 * t + x * hx, y, .938 + .014 * t + z * hz)) for x, z in ring(36, 1)])
    both("mirror_foot", *skin(rows, True, True), "black_satin", "Trim", 50)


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
    """Flat blades on wide arms: a head at the pivot, a hinge, a channel that narrows towards the blade and the clip that holds it."""
    on = lambda x, y, h: Vector((x, y, top_z(x, y))) + (lift((x, y, top_z(x, y)), .1) - lift((x, y, top_z(x, y)), 0)) * 10 * h
    base = lambda y, x0: x0 + .215 * (abs(y) / .70) ** 2.2
    for nm, p0, y0, y1 in (("driver", (1.118, -.585), -.655, -.015), ("passenger", (1.092, .045), .025, .545)):
        x0 = 1.196 if nm == "driver" else 1.186
        ys = np.linspace(y0, y1, 34)
        rows = []
        for i, y in enumerate(ys):
            e = min(1, .55 + min(i, len(ys) - 1 - i) / 3)
            rows.append([on(base(y, x0) + dx * e, y, h) for dx, h in ((-.0085, .0085), (-.0070, .0125), (-.0010, .0150 + .0050 * e), (.0030, .0150 + .0045 * e), (.0085, .0105), (.0085, .0085), (.0012, .0070), (.0009, .0010), (-.0009, .0010), (-.0012, .0070))])
        loft(f"wiper_blade_{nm}", rows, "black_satin", "Trim", True, True, 30)
        for k, y in enumerate((y0, y1)):  # end caps
            d = 1 if k == 0 else -1
            loft(f"wiper_end_{nm}{k + 1}", [[on(base(y + d * q, x0) + dx, y + d * q, h) for dx, h in ((-.0100, .0060), (-.0090, .0150), (.0, .0215), (.0090, .0140), (.0100, .0060))] for q in (-.002, .000, .016, .018)], "black", "Trim", True, True, 30)
        ym = y0 + (y1 - y0) * .53
        q = on(base(ym, x0), ym, .024)
        s = on(*p0, .004)
        d = q - s
        path = curve([s, s + d * .16 + Vector((0, 0, .008)), s + d * .45 + Vector((0, 0, .012)), s + d * .80 + Vector((0, 0, .009)), q], 9)
        cut = 7
        head, tail = path[:cut], path[cut:]
        up = lambda p: (lift(p, .1) - lift(p, 0)).normalized()
        loft(f"wiper_head_{nm}", ribbon(head, np.linspace(.027, .029, len(head)), [.010] * len(head), up), "black_satin", "Trim", True, True, 30)
        k = np.linspace(0, 1, len(tail))
        loft(f"wiper_arm_{nm}", ribbon([p + Vector((0, 0, .0016)) for p in tail], .0300 - .0165 * k ** .8, .0110 - .0045 * k, up), "black_satin", "Trim", True, True, 30)
        # Clip: a block over the blade with a small window
        t = (on(base(ym + .02, x0), ym + .02, 0) - on(base(ym - .02, x0), ym - .02, 0)).normalized()
        n = up(q)
        w = t.cross(n)
        block = [(-.030, .4), (-.026, .8), (-.012, 1), (.016, 1), (.026, .8), (.032, .4)]
        loft(f"wiper_clip_{nm}", [[q + t * a + w * .0105 * k_ + n * (h * .010 - .010) for k_, h in ((-1, 0), (-1, b_), (-.7, b_ + .12), (.7, b_ + .12), (1, b_), (1, 0))] for a, b_ in block], "black", "Trim", True, True, 30)
        revolve(f"wiper_pivot_{nm}", s - Vector((0, 0, .004)), up(s), [(.0155, -.020), (.0155, .010), (.0125, .0160), (.0001, .0175)], "black_satin", "Trim", 32)
    # Rear wiper: rests to the left, pivot just above the lower edge of the glass
    p = on_rear(.012, .994, .014)
    zs = lambda y: .992 + .022 * ((.03 - y) / .34) ** .8 if y < .03 else .992
    arm = [on_rear(y, zs(y), .020) for y in np.linspace(.03, -.21, 10)]
    loft("rear_wiper_arm", [[q + Vector((0, 0, b * (.0195 - .0095 * i / 9))) + Vector((.9, 0, .4)) * a * .0105 for a, b in ring(16, 1)] for i, q in enumerate(arm)], "decal", "Trim", True, True, 60)
    rows = [[on_rear(y, zs(y) + dz, h) for dz, h in ((-.013, .008), (-.009, .024), (.004, .025), (.012, .009), (.001, .001), (-.001, .001))] for y in np.linspace(-.055, -.345, 16)]
    loft("rear_wiper_blade", rows, "decal", "Trim", True, True)
    revolve("rear_wiper_pivot", p, (1, 0, .3), [(.0195, -.016), (.0190, .012), (.0150, .0175), (.0001, .0190)], "decal", "Trim", 40)
    # Short aerial at the rear of the roof
    s = Vector((3.935, 0, top_z(3.935, 0)))
    revolve("aerial_foot", s, (0, 0, 1), [(.017, -.003), (.015, .006), (.009, .012), (.005, .016), (.0001, .016)], "black_satin", "Trim", 32)
    tube("aerial", [s + Vector((0, 0, .012)), s + Vector((.060, 0, .040)), s + Vector((.110, 0, .072))], .0030, "black_satin", "Trim", 10)


def exhaust():
    """Silencer behind the axle and the tailpipe that turns down on the right, as on the diesel."""
    rows = []
    for t in np.linspace(0, 1, 17):
        e = max(.05, 1 - abs(2 * t - 1) ** 8) ** .5
        rows.append([Vector((4.235 + a * .135 * e, .10 + .46 * t, .268 + b * .058 * e)) for a, b in ring(36, 1)])
    loft("exhaust_silencer", rows, "steel", "Body", True, True, 50)
    path = curve([Vector((4.300, .450, .262)), Vector((4.420, .452, .256)), Vector((4.500, .455, .252)), Vector((4.560, .456, .240)), Vector((4.592, .456, .224))], 10)
    rings = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        u = Vector((0, 1, 0))
        rings.append((p, u, t.cross(u)))
    wall = lambda r, seq: [[p + (u * a + v * b) * r for a, b in ring(32, 1)] for p, u, v in seq]
    loft("exhaust_pipe", wall(.0275, rings) + wall(.0250, rings[::-1][:14]), "steel", "Body", True, True, 50)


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
    for part in (spoiler, rails, mirrors, wipers, housings, exhaust, wheels):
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
    if "exterior" not in args:
        sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "shared"))
        import lights
        lights.install("accord")
        lights.set_state("off")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


main()
