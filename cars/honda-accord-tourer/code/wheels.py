"""17-inch wheels of the Executive: five broad, twisted spokes, five nuts and the H cap. Tyres 225/50 R17."""
import math

import bpy
import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from surface import FRONT_AXLE, REAR_AXLE

R, RIM, W, HUB = .3265, .2160, .228, .322  # RIM is the bead seat; the flange stands 18 mm higher
TRACK = {"F": .795, "R": .7975}


def polar(r, a, y):
    return Vector((r * math.cos(a), y, r * math.sin(a)))


def wheels():
    for nm, x, s in (("FR", FRONT_AXLE, 1), ("FL", FRONT_AXLE, -1), ("RR", REAR_AXLE, 1), ("RL", REAR_AXLE, -1)):
        root = bpy.data.objects.new(f"wheel_{nm}", None)
        root.location, root.rotation_euler, root.empty_display_size = (x, s * TRACK[nm[0]], HUB), (0, 0, 0 if s > 0 else math.pi), .1
        collection("Wheels").objects.link(root)
        for o in tyre(nm) + rim(nm, s) + brakes(nm, s):
            o.parent = root


def tyre(nm):
    """Summer tyre: four grooves, paired slots on the shoulders, slanted cuts in the ribs, ribbed bands and lettering on the sidewall."""
    h, mid = W / 2, (RIM + R) / 2
    side = [(RIM, h - .034), (RIM + .016, h - .020), (RIM + .0195, h - .0105), (RIM + .0215, h - .0088), (RIM + .0225, h - .0062), (RIM + .0260, h - .0052), (RIM + .0275, h - .0032), (RIM + .0300, h - .0024),
            (mid - .006, h - .0004), (mid + .004, h), (mid + .0140, h - .0010), (mid + .0148, h - .0004), (mid + .0166, h - .0006), (mid + .0174, h - .0018), (R - .0225, h - .0072), (R - .0218, h - .0064), (R - .0200, h - .0076), (R - .0190, h - .0100),
            (R - .0130, h - .0170), (R - .0070, h - .0260), (R - .0028, h - .0370), (R - .0008, h - .0500)]
    p = list(side)
    for g in (h * .50, h * .17, -h * .17, -h * .50):
        p += [(R, g + .0056), (R - .0010, g + .0048), (R - .0078, g + .0036), (R - .0078, g - .0036), (R - .0010, g - .0048), (R, g - .0056)]
    p += [(r, -y) for r, y in reversed(side)]
    parts = [lathe(f"tyre_{nm}", p, "rubber", "Wheels", 180, angle=24)]
    prof = lambda y: float(np.interp(y, [q[1] for q in reversed(side[17:])], [q[0] for q in reversed(side[17:])]))  # radius of the shoulder at a given width
    v, f = [], []

    def slot(ys, t0, sweep, wide, sd):
        n = len(v)
        for i, y in enumerate(ys):
            q = i / (len(ys) - 1)
            r, w = prof(y) + .00035, wide * (1 - .45 * q)
            a = t0 + sweep * q ** 1.6
            v.extend([polar(r, a - w / R, sd * y), polar(r, a + w / R, sd * y)])
        f.extend((n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(len(ys) - 1))
    count = 64
    for k in range(count):
        a = 2 * math.pi * k / count
        for sd in (1, -1):
            slot(np.linspace(h * .56, h - .0112, 10), a, .050 * sd, .0019, sd)
            slot(np.linspace(h * .68, h - .0112, 8), a + math.pi / count, .038 * sd, .0014, sd)
        for y0, y1, w, off in ((h * .22, h * .44, .0011, .3), (-h * .12, h * .06, .0011, .6), (-h * .44, -h * .28, .0011, .9)):
            n = len(v)
            for q in np.linspace(0, 1, 4):
                b = a + (off + .55 * q) * 2 * math.pi / count
                v.extend([polar(R + .0003, b - w / R * (1 - .5 * q), y0 + (y1 - y0) * q), polar(R + .0003, b + w / R * (1 - .5 * q), y0 + (y1 - y0) * q)])
            f.extend((n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(3))
    parts.append(add(f"tyre_slots_{nm}", v, f, "black", "Wheels"))
    # Bands with fine slanted ribs, as a normal map on two thin rings
    ys = lambda r: float(np.interp(r, [q[0] for q in side], [q[1] for q in side]))
    for i, (r0, r1) in enumerate(((RIM + .0310, mid + .0132), (mid + .0182, R - .0232))):
        seg, rs = 180, np.linspace(r0, r1, 6)
        v = [polar(r, 2 * math.pi * k / seg, ys(r) + .0003) for k in range(seg + 1) for r in rs]
        f = [(k * 6 + j, k * 6 + j + 1, k * 6 + j + 7, k * 6 + j + 6) for k in range(seg) for j in range(5)]
        o = add(f"tyre_band{i + 1}_{nm}", v, f, "tyre_band", "Wheels", 60)
        turn = [math.atan2(q.co.z, q.co.x) / (2 * math.pi) % 1. for q in o.data.vertices]
        far = [(math.hypot(q.co.x, q.co.z) - r0) / .010 for q in o.data.vertices]
        uv = o.data.uv_layers.new(name="UVMap")
        for q in o.data.polygons:
            us = [turn[o.data.vertices[c].index] for c in q.vertices]
            for li, c, u in zip(q.loop_indices, q.vertices, us):
                uv.data[li].uv = ((u + (1 if max(us) - u > .5 else 0)) * 150, far[c])
        parts.append(o)
    lay = lambda r0, a0: lambda u, q: polar(r0 + q, a0 + u / r0, ys(r0 + q) + .0012)
    for k, (word, a0, r0, tall) in enumerate((("225/50 R17", math.pi / 2, RIM + .0445, .0155), ("GRAND TOURING", -math.pi / 2, RIM + .0445, .0145), ("94W", math.pi / 2 + .56, RIM + .0445, .0110), ("TUBELESS  RADIAL", math.pi, RIM + .0445, .0065), ("TREADWEAR 300  TRACTION A  TEMPERATURE A", 0, RIM + .0445, .0045))):
        parts.append(text(f"tyre_text_{nm}{k + 1}", word, lay(r0, a0), tall, "tyre_text", "Wheels"))
    return parts


def rim(nm, s):
    lip = W / 2 - .016
    prof = [(RIM + .0190, lip - .004), (RIM + .0190, lip - .016), (RIM - .002, lip - .024), (RIM - .010, lip - .060), (RIM - .020, -lip + .03), (RIM + .016, -lip), (RIM + .004, -lip), (RIM - .028, -lip + .03),
            (RIM - .022, lip - .070), (RIM - .0060, lip - .030), (RIM + .0060, lip - .010), (RIM + .0120, lip - .0015), (RIM + .0165, lip)]
    parts = [lathe(f"rim_{nm}", prof, "wheel", "Wheels", 144)]
    face = lambda r: lip - .022 - .022 * max(0, 1 - ((r - .03) / .185) ** 2) if r > .03 else lip - .044  # concave: deepest at the hub
    # Hub and spokes are one casting: a star that is cut out of a modelled face
    y0, end = face(.05), .2290
    left, right = lambda r: .0300 + .0140 * tt(r) ** 1.8, lambda r: .0300 + .0360 * tt(r) ** 1.5  # half widths in metres
    tt = lambda r: min(1., max(0., (r - .090) / (end - .090)))
    axis_ = lambda r: -.125 * tt(r) ** 1.4  # the spokes lean back against the rolling direction
    star = []
    for k in range(5):
        a0 = math.pi / 2 + 2 * math.pi * k / 5
        for sd in (-1, 1):
            rs = np.linspace(end, .092, 26) if sd > 0 else np.linspace(.092, end, 26)
            w_ = right if sd > 0 else left
            star += [(r, a0 + axis_(r) + sd * math.asin(w_(r) / r)) for r in rs]
        star += [(.0755, a0 + math.pi / 5 - .13), (.0725, a0 + math.pi / 5), (.0755, a0 + math.pi / 5 + .13)]
    outer = [(r * math.cos(a), r * math.sin(a)) for r, a in star]
    outer = resample(outer, .0035)
    rimmed = np.array(resample(outer, .0006))
    wells = [[(.0575 * math.cos(b) + x, .0575 * math.sin(b) + z) for x, z in ring(28, .0118)] for b in (math.pi / 2 + 2 * math.pi * k / 5 for k in range(5))]

    def relief(x, z):
        r = math.hypot(x, z)
        a = math.atan2(z, x) - math.pi / 2 - axis_(r)
        a = (a + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5
        u = r * math.sin(a) / (right(r) if a > 0 else left(r))
        t = tt(r)
        q = .62 - 1.05 * t  # the crest wanders from one edge of the spoke to the other
        crest = (u - q) / (1.02 - q) if u > q else (q - u) / (1.02 + q)
        crest = 1.09 - math.sqrt(crest * crest + .010)  # the ridge is cast, not knife-sharp
        grow = min(1, max(0, (r - .078) / .050)) ** 1.2
        y = face(max(r, .05)) + grow * (-.0055 + .0135 * max(0., crest)) + .0150 * max(0, (t - .72) / .28) ** 2
        d = float(np.min(np.hypot(rimmed[:, 0] - x, rimmed[:, 1] - z)))
        if r < end - .006:
            y -= .0050 * max(0, 1 - d / .0060) ** 2  # rolled edges
        if r > .040:
            y -= .0022 * math.exp(-((min(math.hypot(x - c_[0], z - c_[1]) for c_ in hubs) - .0118) / .0022) ** 2)  # softened well edges
        return x, y, z
    hubs = [(.0575 * math.cos(b), .0575 * math.sin(b)) for b in (math.pi / 2 + 2 * math.pi * k / 5 for k in range(5))]
    parts.append(sheet(f"spokes_{nm}", outer, wells, relief, "wheel", "Wheels", .0034))
    back = lambda x, z, k, d: (x * k, relief(x, z)[1] - d, z * k)
    parts.append(loft(f"spokes_side_{nm}", [[relief(*p) for p in outer], [back(*p, .9985, .008) for p in outer], [back(*p, .985, .040) for p in outer]], "wheel", "Wheels", True, False, 60))
    for k, w in enumerate(wells):
        c = Vector((sum(p[0] for p in w) / 28, 0, sum(p[1] for p in w) / 28))
        parts.append(loft(f"nut_well_{nm}{k + 1}", [[relief(*p) for p in w], [(c.x + (x - c.x) * .93, y0 - .026, c.z + (z - c.z) * .93) for x, z in w]], "wheel", "Wheels", True))
        parts.append(loft(f"nut_floor_{nm}{k + 1}", [[(x, y0 - .0205, z) for x, z in w], [(c.x + (x - c.x) * .01, y0 - .0205, c.z + (z - c.z) * .01) for x, z in w]], "black", "Wheels", True))
        hexa = [(c.x + x, c.z + z) for x, z in ring(6, .0086)]
        parts.append(bevel(loft(f"wheel_nut_{nm}{k + 1}", [[(x, y0 + h, z) for x, z in hexa] for h in (-.021, -.0115)] + [[(c.x + (x - c.x) * .6, y0 - .0095, c.z + (z - c.z) * .6) for x, z in hexa]], "steel", "Wheels", True, True, 30), .0008))
    parts.append(lathe(f"wheel_cap_{nm}", [(.0345, y0 + .001), (.0345, y0 + .0065), (.0320, y0 + .0095), (.0300, y0 + .0088), (.0001, y0 + .0098), (.0001, y0)], "wheel", "Wheels", 64))
    # Valve between two spokes
    a = math.pi / 2 + math.pi / 5 + .02
    q0, q1 = polar(RIM - .006, a, lip - .034), polar(RIM - .030, a, lip - .010)
    axis = (q1 - q0).normalized()
    parts.append(revolve(f"valve_{nm}", q0, axis, [(.0062, -.004), (.0062, .004), (.0042, .008), (.0036, .020), (.0040, .021), (.0040, .033), (.0032, .034), (.0001, .034)], "black", "Wheels", 20))
    y1 = y0 + .0099
    lay = lambda u, v: (-u, y1, v)
    k = .030
    letter = [(-.115, -.42), (-.10, -.15), (.10, -.15), (.115, -.42), (.30, -.42), (.375, .425), (.205, .425), (.15, .06), (.11, .01), (-.11, .01), (-.15, .06), (-.205, .425), (-.375, .425), (-.30, -.42)]
    parts.append(sheet(f"wheel_badge_{nm}", [(x * k * 1.2, y * k) for x, y in letter], [], lay, "trim", "Wheels", .004))
    f = lambda q: rounded([(x * k * 1.2 * q, y * k * q) for x, y in ((-.40, -.5), (.40, -.5), (.5, .5), (-.5, .5))], .16 * k, 5)
    parts.append(sheet(f"wheel_badge_ring_{nm}", f(1.04), [f(.90)], lay, "trim", "Wheels", .004))
    return parts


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
