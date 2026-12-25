"""Wheels of the M2 CS: forged, ten Y arms that fork twice, in matt Gold Bronze; Pilot Sport Cup 2 tyres.

The net of arms was read in BMW's photograph of the front wheel (medidas/cs_cams.py lists the picture)."""
import math
import os

import numpy as np
from mathutils import Vector

import wheels
from badges import M_FORM, roundel
from kit import *  # noqa: F403
from wheels import CAP, SEAT, TYRE, polar

NODE, FORK, LAND = (.1700, .1300), .0930, 12.3  # radius of the joints (long, short), of the first fork, half angle between two arms at the rim
ARM = .0052  # half width of an arm


def install():
    wheels.rim, wheels.TREAD = rim, "PILOT SPORT CUP 2"


def rim(nm, s):
    """A net: ten arms leave the hub, fork, meet again at ten joints and fork once more towards the rim."""
    k = nm[0]
    (R, W), seat, cap = TYRE[k], SEAT[k], CAP[k]
    lip, q = W / 2 - .0125, (seat + .0175) / .2588
    prof = [(seat + .0170, lip - .004), (seat + .0165, lip - .016), (seat - .002, lip - .024), (seat - .010, lip - .060), (seat - .020, -lip + .03), (seat + .016, -lip), (seat + .004, -lip), (seat - .028, -lip + .03),
            (seat - .024, lip - .075), (seat - .0215, lip - .046), (seat - .0195, lip - .040), (seat - .0120, lip - .0370), (seat - .0095, lip - .0340), (seat + .0040, lip - .0070), (seat + .0085, lip - .0012), (seat + .0110, lip), (seat + .0165, lip)]
    parts = [lathe(f"rim_{nm}", prof, "wheel", "Wheels", 180, angle=24)]
    deg, n5 = math.pi / 180, 2 * math.pi / 5
    far = lambda r: r * (1 + (q - 1) * min(1, max(0, (r - .06) / .19)))
    pt = lambda r, a: Vector((far(r) * math.cos(a), far(r) * math.sin(a)))
    rc = seat + .0050  # the net runs into the lip here
    outer = [(rc * math.cos(t), rc * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 540, endpoint=False)]
    th = lambda i: math.pi / 2 + 36 * deg * i  # joint i; the even ones lie further out, over a bolt
    rn = lambda i: NODE[i % 2]
    side = lambda i, d: pt(rn(i), th(i)) + Vector((-math.sin(th(i)), math.cos(th(i)))) * d * .0088
    edge = seat - .0005  # the cells are drawn in by half an arm
    arc = lambda a, b: [Vector((edge * math.cos(t), edge * math.sin(t))) for t in np.linspace(a, b, 9)]
    holes = []
    for i in range(10):
        fork = lambda j: pt(FORK, th(j) + 18 * deg)
        a = th(i)
        r0 = .0480 if i % 2 else .0720
        low = [pt(r0, a - 18 * deg * (.72 if i % 2 else .66)), pt(r0, a + 18 * deg * (.72 if i % 2 else .66))]
        kite = [low[0], fork(i - 1), side(i, -1), side(i, 1), fork(i), low[1]]
        holes.append((kite, [.004, .02, .0045, .0045, .02, .004]))
        holes.append(([side(i, 1), side(i, -1), *arc(a - LAND * deg, a + LAND * deg)], [.004, .004, .0045] + [.0] * 7 + [.0045]))
        b = th(i + 1)
        holes.append(([fork(i), side(i, 1), *arc(a + LAND * deg, b - LAND * deg), side(i + 1, -1)], [.0045, .012, .0035] + [.0] * 7 + [.0035, .012]))
    cells = []
    for poly, r in holes:
        p = [tuple(v) for v in poly]
        arcs = len(p) > 6
        p = outset(p, -ARM)
        cells.append(resample(rounded(p, [max(x, .0001) for x in r], 5), .003))
    studs = [(.0560 * math.cos(b), .0560 * math.sin(b)) for b in (math.pi / 2 + n5 * i for i in range(5))]
    wells = [[(cx + x, cz + z) for x, z in ring(36, .0133)] for cx, cz in studs]
    top = lip - .0022
    face = lambda r: top - (top - cap + .004) * (1 - min(1, max(0, r - .034) / (rc - .034)) ** 1.35)
    sm = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))

    def relief(x, z, drop=0.):
        r = math.hypot(x, z)
        a = (math.atan2(z, x) - math.pi / 2 - 18 * deg) % (36 * deg)
        a = min(a, 36 * deg - a)  # angle from the nearest ridge of the hub
        y = face(r) - drop
        away = r * math.sin(a) - .0046
        flat = sm(away / .0060) * sm((.0980 - r) / .012) * sm((r - .0370) / .0040)
        return x, y - .0135 * flat, z  # the bolts sit in a dish between ten ridges
    w0 = .0022
    parts.append(sheet(f"spokes_{nm}", outer, wells + [outset(c, w0) for c in cells], relief, "wheel", "Wheels", .0028 if not os.environ.get("DRAFT") else .0045))
    thick = lambda p: .0300 - .012 * min(1, math.hypot(*p) / rc)
    for i, r_ in enumerate(cells):
        at = lambda e, d: [relief(*p, d(q_)) for p, q_ in zip(outset(r_, e), r_)]
        parts.append(loft(f"spokes_chamfer_{nm}{i or ''}", [at(w0, lambda p: 0), at(w0 * .45, lambda p: .0005), at(.0003, lambda p: .0021), at(0, lambda p: .0030)], "wheel", "Wheels", True, angle=40))
        parts.append(loft(f"spokes_side_{nm}{i or ''}", [at(0, lambda p: .0030), at(-.0004, lambda p: .010), at(-.0026, lambda p: thick(p))], "wheel", "Wheels", True, angle=50))
    parts.append(loft(f"spokes_edge_{nm}", [[relief(*p, d) for p in outset(outer, g)] for g, d in ((0, 0), (.0012, .0014), (.0012, .0100))], "wheel", "Wheels", True, angle=30))
    for i, (w, c) in enumerate(zip(wells, studs)):
        yk = relief(*c)[1]
        sq = lambda g, y: [(c[0] + (x - c[0]) * g, y, c[1] + (z - c[1]) * g) for x, z in w]
        parts.append(loft(f"nut_well_{nm}{i + 1}", [[relief(*p) for p in w], sq(.965, yk - .0020), sq(.93, yk - .0180), sq(.01, yk - .0180)], "wheel", "Wheels", True, angle=50))
        parts.append(revolve(f"wheel_nut_{nm}{i + 1}", (c[0], 0, c[1]), (0, 1, 0), [(.0108, yk - .0180), (.0108, yk - .0010), (.0098, yk + .0008), (.0074, yk + .0008), (.0066, yk - .0010), (.0064, yk - .0070), (.0001, yk - .0070)], "nut", "Wheels", 24))
    yc = cap - .0045
    at = lambda u, v, h=0.: Vector((-u, yc + .0045 + h, v))
    parts.append(lathe(f"wheel_hub_{nm}", [(.0345, yc - .014), (.0345, yc - .0015), (.0310, yc + .0010), (.0290, yc + .0010), (.0285, yc - .006)], "wheel", "Wheels", 72))
    parts += roundel(f"wheel_badge_{nm}", at, .0272, "Wheels", .0020)
    a = math.pi / 2 + 18 * 3 * deg + n5
    q0, q1 = polar(seat - .016, a, lip - .060), polar(seat - .036, a, lip - .036)
    parts.append(revolve(f"valve_{nm}", q0, (q1 - q0).normalized(), [(.0062, -.004), (.0062, .004), (.0042, .008), (.0036, .016), (.0044, .017), (.0044, .031), (.0034, .033), (.0001, .033)], "steel", "Wheels", 20))
    # Small M emblem on the arm below one of the long joints
    a, b = side(4, 1), pt(FORK, th(4) + 18 * deg)
    ax = (a - b).normalized()
    c, sd = b.lerp(a, .72), Vector((-ax.y, ax.x))

    def tag(u, v, h):
        p = c + ax * u + sd * v
        return Vector((p.x, relief(p.x, p.y)[1] + h, p.y))
    parts += plaque(f"wheel_tag_{nm}", rounded([(-.0085, -.0031), (.0085, -.0031), (.0085, .0031), (-.0085, .0031)], .0008, 4), [], tag, .0008, "wheel_black", "Wheels", .003)
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        u = -.0070 + .0023 * i
        parts.append(add(f"wheel_tag_{nm}_{m}", [tag(u, -.0021, .0010), tag(u + .0021, -.0021, .0010), tag(u + .0031, .0021, .0010), tag(u + .0010, .0021, .0010)], [(0, 1, 2, 3)], m, "Wheels"))
    parts.append(sheet(f"wheel_tag_{nm}_m", [(.0060 * x, -.0021 + .0042 * z) for x, z in M_FORM], [], lambda u, v: tag(u, v, .0010), "mark", "Wheels", .002))
    return parts
