"""Wheels of the M2: M double-spoke forged wheels in Jet Black, 9.5J x 19 with 275/35 in front, 10.5J x 20 with 285/30 behind."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

from badges import M_FORM, roundel
from kit import *  # noqa: F403
from surface import FRONT_AXLE, REAR_AXLE

SEAT = {"F": .2413, "R": .2540}  # bead seat; the flange stands 17 mm higher
TYRE = {"F": (.3376, .270), "R": (.3395, .278)}  # radius, width
TRACK = {"F": .8085, "R": .8025}
TREAD, MAKER = "PILOT SPORT 4 S", "MICHELIN"  # names on the sidewall
SIZE = {"F": ("275/35 ZR19", "100Y"), "R": ("285/30 ZR20", "99Y")}
SINK = .0070  # flat spot of the tyre under the weight of the car
CAP = {"F": .0500, "R": .0420}  # how far the cap stands out from the middle of the wheel


def polar(r, a, y):
    return Vector((r * math.cos(a), y, r * math.sin(a)))


def wheels():
    for nm, x, s in (("FR", FRONT_AXLE, 1), ("FL", FRONT_AXLE, -1), ("RR", REAR_AXLE, 1), ("RL", REAR_AXLE, -1)):
        root = bpy.data.objects.new(f"wheel_{nm}", None)
        root.location, root.rotation_euler, root.empty_display_size = (x, s * TRACK[nm[0]], TYRE[nm[0]][0] - SINK), (0, 0, 0 if s > 0 else math.pi), .1
        collection("Wheels").objects.link(root)
        for o in tyre(nm) + rim(nm, s) + brakes(nm, s):
            o.parent = root


def tyre(nm):
    """Pilot Sport 4 S: three wide grooves, curved cuts that run out over the shoulder, ribbed bands and lettering on the sidewall."""
    (R, W), RIM = TYRE[nm[0]], SEAT[nm[0]]
    h, mid = W / 2, (RIM + R) / 2
    side = [(RIM, h - .030), (RIM + .014, h - .017), (RIM + .0175, h - .0085), (RIM + .0195, h - .0066), (RIM + .0205, h - .0044), (RIM + .0235, h - .0036), (RIM + .0250, h - .0020), (RIM + .0275, h - .0014),
            (mid - .004, h - .0002), (mid + .005, h), (mid + .0100, h - .0010), (mid + .0108, h - .0004), (mid + .0126, h - .0006), (mid + .0134, h - .0018), (R - .0225, h - .0052), (R - .0218, h - .0044), (R - .0200, h - .0056), (R - .0190, h - .0080),
            (R - .0125, h - .0130), (R - .0065, h - .0205), (R - .0026, h - .0300), (R - .0008, h - .0420)]
    p = list(side)
    for g in (h * .46, 0, -h * .46):
        p += [(R, g + .0062), (R - .0010, g + .0054), (R - .0075, g + .0040), (R - .0075, g - .0040), (R - .0010, g - .0054), (R, g - .0062)]
    p += [(r, -y) for r, y in reversed(side)]
    parts = [lathe(f"tyre_{nm}", p, "rubber", "Wheels", 180, angle=24)]
    prof = lambda y: float(np.interp(y, [q[1] for q in reversed(side[17:])], [q[0] for q in reversed(side[17:])]))  # radius of the shoulder at a given width
    v, f = [], []

    def slot(pts, w0, w1):
        """Dark cut along (width, angle) points, a hair above the tread."""
        n = len(v)
        for i, (y, a) in enumerate(pts):
            q = i / (len(pts) - 1)
            r, w = prof(abs(y)) + .00035, (w0 + (w1 - w0) * q) * min(1, .35 + 4 * q)
            v.extend([polar(r, a - w / R, y), polar(r, a + w / R, y)])
        f.extend((n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(len(pts) - 1))
    count, turn = 34, (1 if nm[1] == "R" else -1)  # the pattern has a rolling direction
    for k in range(count):
        a = 2 * math.pi * k / count
        for sd in (1, -1):
            b_ = a + (0 if sd > 0 else math.pi / count)
            slot([(sd * (h * .54 + (h * .46 - .0075) * q), b_ + turn * (.115 * q ** .55 - .020 * q)) for q in np.linspace(0, 1, 14)], .0021, .0017)
            slot([(sd * (h * .72 + (h * .28 - .0078) * q), b_ + math.pi / count + turn * .035 * q) for q in np.linspace(0, 1, 7)], .0013, .0011)
            slot([(sd * (h * .08 + h * .30 * q), b_ + turn * (.10 * q + .05 * q * q)) for q in np.linspace(0, 1, 9)], .0018, .0013)
    parts.append(add(f"tyre_slots_{nm}", v, f, "black", "Wheels"))
    # Bands with fine slanted ribs, as a normal map on two thin rings
    ys = lambda r: float(np.interp(r, [q[0] for q in side], [q[1] for q in side]))
    for i, (r0, r1) in enumerate(((RIM + .0205, RIM + .0245), (mid + .0142, R - .0232))):
        seg, rs = 180, np.linspace(r0, r1, 6)
        v = [polar(r, 2 * math.pi * k / seg, ys(r) + .0003) for k in range(seg + 1) for r in rs]
        f = [(k * 6 + j, k * 6 + j + 1, k * 6 + j + 7, k * 6 + j + 6) for k in range(seg) for j in range(5)]
        o = add(f"tyre_band{i + 1}_{nm}", v, f, "tyre_band", "Wheels", 60)
        turn_ = [math.atan2(q.co.z, q.co.x) / (2 * math.pi) % 1. for q in o.data.vertices]
        far = [(math.hypot(q.co.x, q.co.z) - r0) / .010 for q in o.data.vertices]
        uv = o.data.uv_layers.new(name="UVMap")
        for q in o.data.polygons:
            us = [turn_[o.data.vertices[c].index] for c in q.vertices]
            for li, c, u in zip(q.loop_indices, q.vertices, us):
                uv.data[li].uv = ((u + (1 if max(us) - u > .5 else 0)) * 150, far[c])
        parts.append(o)
    lay = lambda r0, a0: lambda u, q: polar(r0 + q, a0 + u / r0, ys(r0 + q) + .0010)
    size, load = SIZE[nm[0]]
    r0 = mid - .0060
    for k, (word, a0, dr, tall) in enumerate(((MAKER, math.pi * .80, .0, .0170), (TREAD, math.pi * .42, .0020, .0110), (MAKER, -math.pi * .16, .0, .0170), (size, -math.pi * .60, .0, .0100), (load, -math.pi * .60 + .36, .0, .0080), ("TOTAL PERFORMANCE", math.pi * .16, .0010, .0060))):
        parts.append(text(f"tyre_text_{nm}{k + 1}", word, lay(r0 + dr, a0), tall, "tyre_text", "Wheels"))
    return parts


def rim(nm, s):
    """Five wide arms with a pocket split into two, and meet a thinner pair at ten points on the rim. Outline measured in photograph 44."""
    k = nm[0]
    (R, W), seat, cap = TYRE[k], SEAT[k], CAP[k]
    lip, q = W / 2 - .0125, (seat + .0175) / .2715
    prof = [(seat + .0170, lip - .004), (seat + .0165, lip - .016), (seat - .002, lip - .024), (seat - .010, lip - .060), (seat - .020, -lip + .03), (seat + .016, -lip), (seat + .004, -lip), (seat - .028, -lip + .03),
            (seat - .024, lip - .075), (seat - .0215, lip - .046), (seat - .0195, lip - .040), (seat - .0120, lip - .0370), (seat - .0095, lip - .0340), (seat + .0040, lip - .0070), (seat + .0085, lip - .0012), (seat + .0110, lip), (seat + .0165, lip)]
    parts = [lathe(f"rim_{nm}", prof, "wheel", "Wheels", 180, angle=24)]
    n5, deg = 2 * math.pi / 5, math.pi / 180
    far = lambda r: r * (1 + (q - 1) * min(1, max(0, (r - .06) / .19)))
    pt = lambda r, a, a0: (far(r) * math.cos(a0 + a * deg), far(r) * math.sin(a0 + a * deg))
    half = [(.1242, 4.2), (.1700, 11.2), (.2215, 15.4), (.2430, 17.4), (.2660, 18.4), (.2664, 21.2), (.2660, 23.9), (.2406, 25.1), (.2220, 25.2), (.1500, 28.0), (.0910, 31.3)]
    slot = [(.2090, 20.6), (.1950, 18.0), (.1137, 9.8), (.0860, 11.8), (.0775, 15.0), (.0770, 24.6), (.0850, 25.6), (.1320, 24.7), (.2010, 22.8), (.2095, 22.2)]
    outer, slots = [], []
    for i in range(5):
        a0 = math.pi / 2 + n5 * i
        outer += [pt(r, -a, a0) for r, a in half[::-1]] + [pt(r, a, a0) for r, a in half]
        for sd in (-1, 1):
            slots.append(rounded([pt(r, sd * a, a0) for r, a in slot], [.0025, .02, .02, .02, .006, .006, .02, .1, .02, .0025], 5))
    outer = resample(rounded(outer, ([.006, .1, .02, .01, .004, .0, .004, .01, .02, .1, .0045] + [.0045, .1, .02, .01, .004, .0, .004, .01, .02, .1, .006]) * 5, 5), .003)
    studs = [(.0560 * math.cos(b), .0560 * math.sin(b)) for b in (math.pi / 2 + n5 * (i + .5) for i in range(5))]
    wells = [[(cx + x, cz + z) for x, z in ring(36, .0133)] for cx, cz in studs]
    top, rc = lip - .0010, far(.2660)
    face = lambda r: top - (top - cap + .004) * (1 - min(1, max(0, r - .034) / (rc - .034)) ** 1.35)
    sm = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))

    def relief(x, z, drop=0.):
        r = math.hypot(x, z)
        a = (math.atan2(z, x) - math.pi / 2 + n5 / 2) % n5 - n5 / 2  # angle from the nearest arm
        y = face(r) - drop
        if r > .20:  # fine groove along the middle of each joint
            y -= .0016 * math.exp(-(((abs(a) - 21.7 * deg) * r) / .0016) ** 2) * sm((r - far(.212)) / .01)
        w = min(math.hypot(x - c[0], z - c[1]) for c in studs)
        return x, y - .0100 * (1 - sm((w - .0150) / .0060)), z  # flats round the bolts lie lower than the arms
    pockets = []
    for i in range(5):
        a0 = math.pi / 2 + n5 * i
        ax, sd = Vector((math.cos(a0), math.sin(a0))), Vector((-math.sin(a0), math.cos(a0)))
        v0, v1 = .0440, far(.1060)
        pockets.append(resample(rounded([tuple(ax * v + sd * u) for v, u in ((v0, -.0072), (v1, -.0090), (v1, .0090), (v0, .0072))], .0016, 4), .003))
    slots = [resample(r, .003) for r in slots]
    w0, w1 = .0034, .0010  # chamfer round every opening, then the flat top
    holes = [outset(r, w0) for r in slots] + [outset(r, w1) for r in pockets]
    parts.append(sheet(f"spokes_{nm}", outset(outer, -w0), wells + holes, relief, "wheel", "Wheels", .0026 if not os.environ.get("DRAFT") else .004))
    drop = lambda p: .0042 * min(1, max(0, (math.hypot(*p) - .055) / .03))
    for i, (r_, g) in enumerate([(outer, -1)] + [(q_, 1) for q_ in slots]):
        thick = lambda p: .030 - .010 * min(1, math.hypot(*p) / rc)
        at = lambda e, d: [relief(*p, d(q_)) for p, q_ in zip(outset(r_, g * e), r_)]
        parts.append(loft(f"spokes_chamfer_{nm}{i or ''}", [at(w0, lambda p: 0), at(w0 * .82, lambda p: drop(p) * .06), at(.0005, lambda p: drop(p) * .92), at(0, lambda p: drop(p) + .0006)], "wheel", "Wheels", True, angle=22))
        parts.append(loft(f"spokes_side_{nm}{i or ''}", [at(0, lambda p: drop(p) + .0006), at(.0003, lambda p: drop(p) + .006), at(.0020, lambda p: drop(p) + thick(p))], "wheel", "Wheels", True, angle=50))
    for i, r_ in enumerate(pockets):
        at = lambda e, d: [relief(*p, d) for p in outset(r_, e)]
        parts.append(loft(f"spokes_pocket_{nm}{i + 1}", [at(w1, 0), at(0, .0008), at(-.0008, .0044)], "wheel", "Wheels", True, angle=30))
        parts.append(sheet(f"spokes_pocket_floor_{nm}{i + 1}", outset(r_, -.0008), [], lambda x, z: relief(x, z, .0044), "wheel", "Wheels", .005))
    for i, (w, c) in enumerate(zip(wells, studs)):
        yk = relief(c[0], c[1] + .0134)[1]
        sq = lambda g, y: [(c[0] + (x - c[0]) * g, y, c[1] + (z - c[1]) * g) for x, z in w]
        parts.append(loft(f"nut_well_{nm}{i + 1}", [[relief(*p) for p in w], sq(.965, yk - .0020), sq(.93, yk - .0230), sq(.01, yk - .0230)], "wheel", "Wheels", True, angle=50))
        o = (c[0], 0, c[1])
        parts.append(revolve(f"wheel_nut_{nm}{i + 1}", o, (0, 1, 0), [(.0108, yk - .0230), (.0108, yk - .0060), (.0098, yk - .0042), (.0074, yk - .0042), (.0066, yk - .0060), (.0064, yk - .0120), (.0001, yk - .0120)], "nut", "Wheels", 24))
    yc = cap - .0045
    at = lambda u, v, h=0.: Vector((-u, yc + .0045 + h, v))
    parts.append(lathe(f"wheel_hub_{nm}", [(.0345, yc - .014), (.0345, yc - .0015), (.0310, yc + .0010), (.0290, yc + .0010), (.0285, yc - .006)], "wheel", "Wheels", 72))
    parts += roundel(f"wheel_badge_{nm}", at, .0282, "Wheels", .0020)
    a = math.pi / 2 + n5 * .5 + 14 * deg
    q0, q1 = polar(seat - .016, a, lip - .060), polar(seat - .036, a, lip - .036)
    parts.append(revolve(f"valve_{nm}", q0, (q1 - q0).normalized(), [(.0062, -.004), (.0062, .004), (.0042, .008), (.0036, .016), (.0044, .017), (.0044, .031), (.0034, .033), (.0001, .033)], "steel", "Wheels", 20))
    # Small M emblem at the root of one arm
    a0 = math.pi / 2 + n5 * 3
    ax, sd = Vector((math.cos(a0), math.sin(a0))), Vector((-math.sin(a0), math.cos(a0)))
    c = ax * .0385

    def tag(u, v, h):
        p = c + sd * u + ax * v
        return Vector((p.x, relief(*(ax * .0415))[1] + h, p.y))
    parts += plaque(f"wheel_tag_{nm}", rounded([(-.0085, -.0034), (.0085, -.0034), (.0085, .0034), (-.0085, .0034)], .0008, 4), [], tag, .0010, "wheel_black", "Wheels", .003)
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        u = -.0070 + .0023 * i
        parts.append(add(f"wheel_tag_{nm}_{m}", [tag(u, -.0024, .0012), tag(u + .0021, -.0024, .0012), tag(u + .0031, .0024, .0012), tag(u + .0010, .0024, .0012)], [(0, 1, 2, 3)], m, "Wheels"))
    parts.append(sheet(f"wheel_tag_{nm}_m", [(.0000 + .0060 * x, -.0024 + .0048 * z) for x, z in M_FORM], [], lambda u, v: tag(u, v, .0012), "mark", "Wheels", .002))
    return parts


def drilled(name, r0, r1, y, holes):
    """Friction ring with rows of holes, as a flat sheet on the outer face."""
    o = sheet(name, [(r1 * a, r1 * b) for a, b in ring(120, 1)], [[(r0 * a, r0 * b) for a, b in ring(80, 1)]] + holes, lambda x, z: (x, y, z), "disc", "Wheels", .010)
    k = [math.atan2(v.co.z, v.co.x) / (2 * math.pi) * 4 for v in o.data.vertices]
    q = [math.hypot(v.co.x, v.co.z) / .055 for v in o.data.vertices]
    uv_set(o, lambda i, k=k, q=q: (k[i], q[i]))
    return o


def brakes(nm, s):
    """Drilled discs on alloy bells: 380 mm with fixed six-piston calipers in front, 370 mm with floating single-piston calipers behind."""
    front = nm[0] == "F"
    r, ri, y1 = (.190, .112, .012) if front else (.185, .122, .008)
    t = .036 if front else .024
    y0 = y1 - t
    holes = []
    for i in range(15):
        for j, (q, da) in enumerate(((.14, 0), (.42, .075), (.70, .15), (.90, .225))):
            a, c = 2 * math.pi * i / 15 + da, ri + (r - ri) * q
            holes.append([(c * math.cos(a) + .0040 * x, c * math.sin(a) + .0040 * z) for x, z in ring(12, 1)])
    parts = [drilled(f"brake_disc_{nm}", ri, r, y1, holes), lathe(f"brake_disc_rim_{nm}", [(r, y1), (r, y1 - .010), (ri, y1 - .010), (ri, y1 - .0002), (r - .0004, y1 - .0002)], "black", "Wheels", 96), lathe(f"brake_disc_inner_{nm}", [(ri, y0 + .010), (r, y0 + .010), (r, y0), (ri, y0)], "disc", "Wheels", 96),
             lathe(f"brake_disc_edge_{nm}", [(r + .0002, y1), (r + .0002, y1 - .010), (r - .002, y1 - .010), (r - .002, y1)], "steel", "Wheels", 96, angle=60),
             lathe(f"brake_vanes_{nm}", [(ri + .004, y1 - .010), (r - .004, y1 - .010), (r - .004, y0 + .010), (ri + .004, y0 + .010)], "black", "Wheels", 96),
             lathe(f"brake_bell_{nm}", [(.036, y1 + .020), (.080, y1 + .020), (.088, y1 + .014), (.090, y1 - .004), (ri + .004, y1 - .006), (ri + .004, y1 - .016), (.036, y1 - .016)], "cast", "Wheels", 72)]
    uv_box(parts[2], .2)
    side = (1 if front else -1) * s  # behind the front axle line, ahead of the rear one
    c = 0 if side > 0 else math.pi
    span, rin, out = (.60, .098, .050) if front else (.42, .110, .042)
    rows = []
    for a in np.linspace(c - span, c + span, 34):
        u = (a - c) / span
        e = max(.0, 1 - abs(u) ** 6) ** .5
        lump = .5 + .5 * math.cos(u * math.pi * 3) if front else math.exp(-(u / .5) ** 4)  # three pistons on each side
        o = y1 + .008 + (out - .014 + .006 * lump) * e
        ro, ri_ = r + .004 + .010 * e, rin + .010 * (1 - e) + .006 * (1 - lump) * front
        rows.append([polar(q_, a, y) for q_, y in ((ri_, y1 + .003), (ri_ + .004, o - .006), (ri_ + .012, o), (r - .030, o), (r - .012, o - .003), (ro - .004, o - .012), (ro, o - .022), (ro, y0 - .012), (r - .010, y0 - .034 * e - .004), (ri_ + .010, y0 - .034 * e - .004), (ri_, y0 - .004), (r + .0025, y0 - .003), (r + .0025, y1 + .003))])
    parts.append(bevel(loft(f"caliper_{nm}", rows, "caliper", "Wheels", True, True, 40), .0025))
    if front:
        for i, u in enumerate((-.66, 0, .66)):  # piston covers
            a = c + u * span * .96
            p = polar(rin + .040, a, y1 + .040)
            parts.append(revolve(f"caliper_piston_{nm}{i + 1}", p, (0, 1, 0), [(.0205, -.010), (.0205, .0040), (.0185, .0062), (.0140, .0066), (.0001, .0066)], "caliper", "Wheels", 40))
        ax = Vector((math.cos(c), math.sin(c)))
        flat = r - .026
        at = lambda u, v: polar(flat + v * (1 if side > 0 else 1), c, y1 + .0535) + polar(1, c + math.pi / 2, 0) * u
        parts += m_mark(f"caliper_logo_{nm}", at, .015)
    for i, (sd, y) in enumerate(((1, y1 + .0015), (-1, y0 - .0015))):
        q = [(math.cos(c + a) * r_, math.sin(c + a) * r_) for a, r_ in ((-span * .8, r - .062), (-span * .8, r - .002), (0, r - .001), (span * .8, r - .002), (span * .8, r - .062), (0, r - .070))]
        parts.append(loft(f"brake_pad_{nm}{i + 1}", [[(x, y + sd * h, z) for x, z in q] for h in (0, .010)], "black", "Wheels", True, True))
    return parts


def m_mark(name, at, h):
    """Three slanted stripes and an M, painted flat."""
    out = []
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        q = [(-1.35 + .36 * i + x + .30 * z, z - .5) for x, z in ((0, 0), (.33, 0), (.33, 1), (0, 1))]
        out.append(add(f"{name}_{m}", [at(u * h, v * h) for u, v in q], [(0, 1, 2, 3)], m, "Wheels"))
    out.append(sheet(f"{name}_m", [((-.20 + x + .30 * z) * h, (z - .5) * h) for x, z in M_FORM], [], lambda u, v: at(u, v), "badge_white", "Wheels", .005))
    return out
