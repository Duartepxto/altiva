"""Wheels of the S2000 CR: five spokes in Kaiser silver, 17x7 with 215/45R17 in front, 17x8.5 with 255/40R17 behind."""
import math

import bpy
import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from surface import FRONT_AXLE, REAR_AXLE

RIM = .2159  # bead seat; the flange stands 17 mm higher
TYRE = {"F": (.3126, .213), "R": (.3179, .247)}  # radius, width
TRACK = {"F": .735, "R": .7545}
SINK = .0120  # the frame of the photographs, see build.LIFT; the last millimetres are the flat spot of the tyre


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
    size = ("215/45 R17", "87W") if nm[0] == "F" else ("255/40 R17", "94W")
    r0 = mid - .0055
    for k, (word, a0, dr, tall) in enumerate((("BRIDGESTONE", math.pi / 2, .0, .0150), ("POTENZA  RE070", -math.pi / 2, .0, .0165), (size[0], math.pi, .0, .0095), (size[1], math.pi + .32, .0, .0085), ("TUBELESS  RADIAL", 0, .0, .0060), ("TREADWEAR 140  TRACTION A  TEMPERATURE A", .62, .0, .0040))):
        parts.append(text(f"tyre_text_{nm}{k + 1}", word, lay(r0 + dr, a0), tall, "tyre_text", "Wheels"))
    return parts


def rim(nm, s):
    """Five broad spokes that are waisted near the hub and flare to a wide, squared end on the rim; one flank is a flat facet."""
    R, W = TYRE[nm[0]]
    lip = W / 2 - (.013 if nm[0] == "F" else .012)
    prof = [(RIM + .0165, lip - .004), (RIM + .0165, lip - .016), (RIM - .002, lip - .024), (RIM - .010, lip - .060), (RIM - .020, -lip + .03), (RIM + .016, -lip), (RIM + .004, -lip), (RIM - .028, -lip + .03),
            (RIM - .022, lip - .070), (RIM - .0140, lip - .032), (RIM - .0120, lip - .020), (RIM - .0030, lip - .0170), (RIM + .0015, lip - .0060), (RIM + .0090, lip - .0010), (RIM + .0150, lip)]
    parts = [lathe(f"rim_{nm}", prof, "wheel", "Wheels", 144)]
    deep = .030 if nm[0] == "F" else .044
    end, root, n5 = .2175, .078, 2 * math.pi / 5
    face = lambda r: lip - .0085 - deep * max(0, 1 - (max(r - .030, 0) / .186) ** 1.9)
    half = lambda r: float(np.interp(r, (.078, .090, .110, .130, .155, .180, .200, .2135, .2235), (.0290, .0242, .0238, .0254, .0300, .0366, .0424, .0466, .0480)))
    lead = lambda r: -.012 * max(0, (r - .08) / .14)  # the ends lean a little
    star = []
    for k in range(5):
        a0 = math.pi / 2 + n5 * k
        for sd in (-1, 1):
            rs = np.linspace(end, root, 34) if sd > 0 else np.linspace(root, end, 34)
            star += [(r, a0 + lead(r) + sd * math.asin(min(.99, half(r) / r))) for r in rs]
        star += [(.0735, a0 + n5 / 2 - .12), (.0722, a0 + n5 / 2), (.0735, a0 + n5 / 2 + .12)]
    outer = resample([(r * math.cos(a), r * math.sin(a)) for r, a in star], .0035)
    rimmed = np.array([q for q in resample(outer, .0006) if math.hypot(*q) < end - .0012])
    studs = [(.0571 * math.cos(b), .0571 * math.sin(b)) for b in (math.pi / 2 + n5 * k for k in range(5))]
    wells = [[(cx + x, cz + z) for x, z in ring(32, .0128)] for cx, cz in studs]

    def relief(x, z):
        r = math.hypot(x, z)
        a = (math.atan2(z, x) - math.pi / 2 - lead(r) + n5 / 2) % n5 - n5 / 2
        u = max(-1.05, min(1.05, r * math.sin(a) / half(max(r, root))))
        grow = min(1, max(0, (r - .080) / .050)) ** 1.2
        t = max(0, (r - .150) / .070)
        fold = .42 - .24 * t  # ridge between the face and the flat flank
        k = min(1, max(0, (r - .150) / (end - .150)))
        k = 1 - k * k * (3 - 2 * k)  # the flank fades out, so the spoke ends level with the rim
        y = face(r) + grow * .0020 * (1 - u * u) - grow * k * (.0185 + .006 * t) * max(0, (u - fold) / (1 - fold)) ** 1.15
        d = float(np.min(np.hypot(rimmed[:, 0] - x, rimmed[:, 1] - z)))
        d = half(r) * (1 - abs(u)) if r > .100 else d
        y -= .0036 * max(0, 1 - max(d, 0) / .0050) ** 2
        if r > .040:
            y -= .0020 * math.exp(-((min(math.hypot(x - c[0], z - c[1]) for c in studs) - .0128) / .0020) ** 2)
        return x, y, z
    parts.append(sheet(f"spokes_{nm}", outer, wells, relief, "wheel", "Wheels", .0028))
    back = lambda x, z, k, d: (x * k, relief(x, z)[1] - d, z * k)
    parts.append(loft(f"spokes_side_{nm}", [[relief(*q) for q in outer], [back(*q, .9985, .009) for q in outer], [back(*q, .985, .030) for q in outer]], "wheel", "Wheels", True, False, 60))
    for k, (w, c) in enumerate(zip(wells, studs)):
        yk = relief(c[0], c[1] + .0129)[1]
        sq = lambda q, y: [(c[0] + (x - c[0]) * q, y, c[1] + (z - c[1]) * q) for x, z in w]
        parts.append(loft(f"nut_well_{nm}{k + 1}", [[relief(*q) for q in w], sq(.965, yk - .0040), sq(.93, yk - .0270), sq(.01, yk - .0270)], "wheel", "Wheels", True, angle=50))
        hexa = lambda r: [(c[0] + x, c[1] + z) for x, z in ring(6, r)]
        parts.append(bevel(loft(f"wheel_nut_{nm}{k + 1}", [[(x, yk + h, z) for x, z in hexa(r)] for r, h in ((.0100, -.0270), (.0100, -.0050), (.0082, -.0032))], "nut", "Wheels", True, True, 30), .0008))
    yc = relief(0, 0)[1]
    parts.append(lathe(f"wheel_cap_{nm}", [(.0360, yc - .002), (.0360, yc + .0040), (.0345, yc + .0062), (.0310, yc + .0068), (.0300, yc + .0062), (.0001, yc + .0066), (.0001, yc)], "wheel", "Wheels", 72))
    y1 = yc + .0070
    lay, k = (lambda u, v: (-u, y1, v)), .0385
    parts.append(sheet(f"wheel_badge_{nm}", HONDA_H(k * 1.20, k), [], lay, "wheel_black", "Wheels", .003))
    q = lambda g: rounded([(x * k * 1.2 * g, y * k * g) for x, y in ((-.42, -.5), (.42, -.5), (.5, .5), (-.5, .5))], .20 * k, 7)
    parts.append(sheet(f"wheel_badge_ring_{nm}", q(1.02), [q(.93)], lay, "wheel_black", "Wheels", .003))
    a = math.pi / 2 + n5 / 2
    q0, q1 = polar(RIM - .011, a, lip - .034), polar(RIM - .031, a, lip - .012)
    parts.append(revolve(f"valve_{nm}", q0, (q1 - q0).normalized(), [(.0062, -.004), (.0062, .004), (.0042, .008), (.0036, .016), (.0044, .017), (.0044, .031), (.0034, .033), (.0001, .033)], "wheel_black", "Wheels", 20))
    return parts


def HONDA_H(w, h):
    letter = [(-.115, -.42), (-.10, -.12), (.10, -.12), (.115, -.42), (.30, -.42), (.375, .425), (.205, .425), (.15, .14), (.11, .07), (-.11, .07), (-.15, .14), (-.205, .425), (-.375, .425), (-.30, -.42)]
    return [(x * w, y * h) for x, y in letter]


def brakes(nm, s):
    r = .150 if nm[0] == "F" else .141
    parts = [lathe(f"brake_disc_{nm}", [(.078, .030), (r, .030), (r, .021), (.078, .021)], "disc", "Wheels", 96), lathe(f"brake_disc_inner_{nm}", [(.078, .014), (r, .014), (r, .005), (.078, .005)], "disc", "Wheels", 96),
             lathe(f"brake_vanes_{nm}", [(.078, .021), (r - .003, .021), (r - .003, .014), (.078, .014)], "black", "Wheels", 96), lathe(f"brake_bell_{nm}", [(.040, .046), (.074, .046), (.080, .040), (.080, .020), (.040, .020)], "caliper", "Wheels", 64)]
    for o in parts[:2]:
        k = [math.atan2(v.co.z, v.co.x) / (2 * math.pi) * 4 for v in o.data.vertices]
        q = [math.hypot(v.co.x, v.co.z) / .055 for v in o.data.vertices]
        uv_set(o, lambda i, k=k, q=q: (k[i], q[i]))
    # Floating caliper: behind the front axle line, ahead of the rear one
    side = (1 if nm[0] == "F" else -1) * s
    c = 0 if side > 0 else math.pi
    rows = []
    for a in np.linspace(c - .46, c + .46, 14):
        e = max(.0, 1 - (abs(a - c) / .47) ** 4) ** .5
        r0, r1 = r - .052, r + .010 + .004 * e
        rows.append([polar(q, a, y) for q, y in ((r0, .034), (r0 + .006, .034 + .022 * e), (r1 - .010, .034 + .022 * e), (r1, .030), (r1, -.020), (r1 - .012, -.040), (r0, -.030), (r0, -.002), (r + .0025, -.002), (r + .0025, .032))])
    parts.append(bevel(loft(f"caliper_{nm}", rows, "caliper", "Wheels", True, True, 40), .003))
    return parts
