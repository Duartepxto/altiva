"""BBS wheels of the NSX-R in Championship White: seven spokes, five black nuts, red H. 17x7 with 215/40R17 in front, 17x9 with 255/40R17 behind."""
import math

import bpy
import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from surface import FRONT_AXLE, REAR_AXLE

RIM = .2159  # bead seat; the flange stands 17 mm higher
TYRE = {"F": (.3019, .216), "R": (.3179, .252)}  # radius, width
TRACK = {"F": .755, "R": .770}
SINK = .0035  # the tyre gives way under the weight of the car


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
    """Potenza RE070: three grooves, long curved cuts that run out over the shoulder, ribbed bands and lettering on the sidewall."""
    R, W = TYRE[nm[0]]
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
    size = ("215/40 R17", "83W") if nm[0] == "F" else ("255/40 R17", "94W")
    r0 = mid - .0055
    for k, (word, a0, dr, tall) in enumerate((("BRIDGESTONE", math.pi / 2, .0, .0150), ("POTENZA  RE070", -math.pi / 2, .0, .0165), (size[0], math.pi, .0, .0095), (size[1], math.pi + .32, .0, .0085), ("TUBELESS  RADIAL", 0, .0, .0060), ("TREADWEAR 140  TRACTION A  TEMPERATURE A", .62, .0, .0040))):
        parts.append(text(f"tyre_text_{nm}{k + 1}", word, lay(r0 + dr, a0), tall, "tyre_text", "Wheels"))
    return parts


def rim(nm, s):
    R, W = TYRE[nm[0]]
    lip = W / 2 - (.013 if nm[0] == "F" else .012)
    prof = [(RIM + .0165, lip - .004), (RIM + .0165, lip - .016), (RIM - .002, lip - .024), (RIM - .010, lip - .060), (RIM - .020, -lip + .03), (RIM + .016, -lip), (RIM + .004, -lip), (RIM - .028, -lip + .03),
            (RIM - .022, lip - .070), (RIM - .0120, lip - .030), (RIM - .0060, lip - .014), (RIM + .0010, lip - .0045), (RIM + .0090, lip - .0010), (RIM + .0150, lip)]
    parts = [lathe(f"rim_{nm}", prof, "wheel", "Wheels", 144)]
    deep = .026 if nm[0] == "F" else .052  # the wide rear wheel is dished further
    face = lambda r: lip - .0040 - deep * max(0, 1 - (max(r - .035, 0) / .182) ** 2.1)
    # Hub and spokes are one casting: a star that is cut out of a modelled face
    end, hub, n7 = .2180, .100, 2 * math.pi / 7
    tt = lambda r: min(1., max(0., (r - hub) / (end - hub)))
    half = lambda r: .0272 - .0032 * tt(r) + .0125 * max(0, 1 - (r - hub) / .040) ** 2.2 + .0085 * max(0, (r - .200) / .018) ** 2  # flares into the hub and into the rim
    y0, star = face(.05), []
    for k in range(7):
        a0 = math.pi / 2 + n7 * k
        for sd in (-1, 1):
            rs = np.linspace(end, hub, 30) if sd > 0 else np.linspace(hub, end, 30)
            star += [(r, a0 + sd * math.asin(min(.99, half(r) / r))) for r in rs]
        star += [(.0955, a0 + n7 / 2 - .024), (.0940, a0 + n7 / 2), (.0955, a0 + n7 / 2 + .024)]
    outer = resample([(r * math.cos(a), r * math.sin(a)) for r, a in star], .0035)
    rimmed = np.array([p for p in resample(outer, .0006) if math.hypot(*p) < end - .0012])  # the ends melt into the rim

    def relief(x, z):
        r = math.hypot(x, z)
        a = (math.atan2(z, x) - math.pi / 2 + n7 / 2) % n7 - n7 / 2
        u = min(1, abs(r * math.sin(a)) / half(max(r, hub)))
        grow = min(1, max(0, (r - .072) / .040)) ** 1.3
        y = face(r) + grow * .0055 * (1 - u ** 2.4)  # rounded back of the spoke
        d = float(np.min(np.hypot(rimmed[:, 0] - x, rimmed[:, 1] - z)))
        y -= .0065 * max(0, 1 - d / .0085) ** 2 * min(1, max(0, (end - r) / .010))  # soft cast edges
        y -= .0085 * max(0, 1 - (end - r) / .012) ** 2  # the ends dive into the rim
        return x, y, z
    parts.append(sheet(f"spokes_{nm}", outer, [], relief, "wheel", "Wheels", .0034))
    back = lambda x, z, k, d: (x * k, relief(x, z)[1] - d, z * k)
    parts.append(loft(f"spokes_side_{nm}", [[relief(*p) for p in outer], [back(*p, .9985, .008) for p in outer], [back(*p, .985, .020 if nm[0] == "F" else .030) for p in outer]], "wheel", "Wheels", True, False, 60))
    for k in range(5):
        b = math.pi / 2 + 2 * math.pi * k / 5
        c = Vector((.0572 * math.cos(b), 0, .0572 * math.sin(b)))
        yk = relief(c.x, c.z)[1]
        parts.append(loft(f"nut_seat_{nm}{k + 1}", [[(c.x + x, yk + h, c.z + z) for x, z in ring(32, r)] for r, h in ((.0142, -.001), (.0140, .0006), (.0122, .0004), (.0112, -.0040), (.0001, -.0040))], "wheel", "Wheels", True))
        hexa = lambda r: [(x, z) for x, z in ring(6, r)]
        parts.append(bevel(loft(f"wheel_nut_{nm}{k + 1}", [[(c.x + x, yk + h, c.z + z) for x, z in hexa(r)] for r, h in ((.0098, -.004), (.0098, .0118), (.0080, .0134))], "nut", "Wheels", True, True, 30), .0008))
        parts.append(revolve(f"wheel_stud_{nm}{k + 1}", (c.x, yk + .0126, c.z), (0, 1, 0), [(.0062, 0), (.0062, .0048), (.0050, .0060), (.0001, .0062)], "nut", "Wheels", 24))
    yc = relief(0, 0)[1]
    parts.append(lathe(f"wheel_cap_{nm}", [(.0340, yc - .001), (.0340, yc + .0050), (.0325, yc + .0068), (.0300, yc + .0074), (.0001, yc + .0074), (.0001, yc)], "wheel", "Wheels", 72))
    # Red Honda mark on the white cap
    y1 = yc + .0077
    lay, k = (lambda u, v: (-u, y1, v)), .0420
    parts.append(sheet(f"wheel_badge_{nm}", HONDA_H(k * 1.20, k), [], lay, "wheel_red", "Wheels", .003))
    q = lambda g: rounded([(x * k * 1.2 * g, y * k * g) for x, y in ((-.42, -.5), (.42, -.5), (.5, .5), (-.5, .5))], .20 * k, 7)
    parts.append(sheet(f"wheel_badge_ring_{nm}", q(1.02), [q(.93)], lay, "wheel_red", "Wheels", .003))
    # Valve and the printed name on the flange
    a = math.pi / 2 - .30
    q0, q1 = polar(RIM - .011, a, lip - .030), polar(RIM - .031, a, lip - .008)
    parts.append(revolve(f"valve_{nm}", q0, (q1 - q0).normalized(), [(.0062, -.004), (.0062, .004), (.0042, .008), (.0036, .016), (.0044, .017), (.0044, .031), (.0034, .033), (.0001, .033)], "wheel_black", "Wheels", 20))
    rr, hh = RIM + .0010, .0105
    ring_y = lambda r: float(np.interp(r, [q_[0] for q_ in prof[-5:]], [q_[1] for q_ in prof[-5:]])) + .0004
    name_lay = lambda u, v_: polar(rr - v_, math.pi / 2 - .46 - u / rr, ring_y(rr - v_))  # the letters stand on the edge of the rim
    nsx_r(f"wheel_name_{nm}", name_lay, hh, "wheel_black", "wheel_red", "Wheels", parts)
    return parts


def HONDA_H(w, h):
    letter = [(-.115, -.42), (-.10, -.12), (.10, -.12), (.115, -.42), (.30, -.42), (.375, .425), (.205, .425), (.15, .14), (.11, .07), (-.11, .07), (-.15, .14), (-.205, .425), (-.375, .425), (-.30, -.42)]
    return [(x * w, y * h) for x, y in letter]


def nsx_r(name, lay, h, mat, red, col, parts=None, shear=0.):
    """The model name, drawn as on the car: wide, squared letters with cut corners and a red R."""
    w, g, t = h * 1.50, h * .22, h * .22
    e = t / 2
    glyphs = [("N", [[(0, 0), (0, 1), (1, 0), (1, 1)]], 1.), ("S", [[(1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0)]], 1.), ("X", [[(0, 0), (1, 1)], [(0, 1), (1, 0)]], 1.), ("-", [[(0, .45), (1, .45)]], .30), ("R", [[(0, 0), (0, 1), (1, 1), (1, .42), (.22, .42)], [(.52, .42), (1, 0)]], 1.)]
    total = sum(k * w for *_, k in glyphs) + g * (len(glyphs) - 1)
    u = -total / 2
    black, last = [], []
    for ch, strokes, k in glyphs:
        put = [[(u + e + x * (k * w - t) + shear * (y * h), e + y * (h - t) - h / 2) for x, y in st] for st in strokes]
        (last if ch == "R" else black).extend(put)
        u += k * w + g
    made = [ribbons(name, black, lay, t, mat, col, h * .10), ribbons(f"{name}_r", last, lay, t, red, col, h * .10)]
    if parts is not None:
        parts += made
    return made


def brakes(nm, s):
    r = .149 if nm[0] == "F" else .1515
    parts = [lathe(f"brake_disc_{nm}", [(.078, .030), (r, .030), (r, .021), (.078, .021)], "disc", "Wheels", 96), lathe(f"brake_disc_inner_{nm}", [(.078, .014), (r, .014), (r, .005), (.078, .005)], "disc", "Wheels", 96),
             lathe(f"brake_vanes_{nm}", [(.078, .021), (r - .003, .021), (r - .003, .014), (.078, .014)], "black", "Wheels", 96), lathe(f"brake_bell_{nm}", [(.040, .046), (.074, .046), (.080, .040), (.080, .020), (.040, .020)], "caliper", "Wheels", 64)]
    for o in parts[:2]:
        k = [math.atan2(v.co.z, v.co.x) / (2 * math.pi) * 4 for v in o.data.vertices]
        q = [math.hypot(v.co.x, v.co.z) / .055 for v in o.data.vertices]
        uv_set(o, lambda i, k=k, q=q: (k[i], q[i]))
    v, f = [], []  # curved slots in the disc faces
    for k in range(12):
        n = len(v)
        for q in np.linspace(0, 1, 7):
            rr, a = .092 + (r - .098) * q, 2 * math.pi * k / 12 - s * .28 * q
            v += [polar(rr, a - .0011 / rr, .0303), polar(rr, a + .0011 / rr, .0303)]
        f += [(n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(6)]
    parts.append(add(f"brake_slots_{nm}", v, f, "black", "Wheels"))
    # Floating caliper: behind the front axle line, ahead of the rear one
    side = (1 if nm[0] == "F" else -1) * s
    c = 0 if side > 0 else math.pi
    rows = []
    for a in np.linspace(c - .46, c + .46, 14):
        e = max(.0, 1 - (abs(a - c) / .47) ** 4) ** .5
        r0, r1 = r - .052, r + .010 + .004 * e
        rows.append([polar(q, a, y) for q, y in ((r0, .034), (r0 + .006, .034 + .022 * e), (r1 - .010, .034 + .022 * e), (r1, .030), (r1, -.020), (r1 - .012, -.040), (r0, -.030), (r0, -.002), (r + .0025, -.002), (r + .0025, .032))])
    parts.append(bevel(loft(f"caliper_{nm}", rows, "caliper", "Wheels", True, True, 40), .003))
    for i, rr in enumerate(np.linspace(r - .040, r - .004, 6)):  # cooling ribs
        parts.append(loft(f"caliper_rib_{nm}{i + 1}", [[polar(q, a, y) for q, y in ((rr - .0018, .052), (rr - .0014, .0595), (rr + .0014, .0595), (rr + .0018, .052))] for a in np.linspace(c - .34, c + .34, 10)], "caliper", "Wheels", True, True))
    return parts
