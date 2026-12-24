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
    h, mid = W / 2, (RIM + R) / 2
    p = [(RIM, h - .034), (RIM + .016, h - .020), (RIM + .0205, h - .010), (RIM + .032, h - .004), (mid + .010, h), (mid + .022, h - .003), (R - .020, h - .012), (R - .009, h - .023), (R - .003, h - .036), (R - .0008, h - .050)]
    for g in (h * .52, h * .18, -h * .18, -h * .52):
        p += [(R, g + .0058), (R - .0075, g + .0042), (R - .0075, g - .0042), (R, g - .0058)]
    p += [(R - .0008, -h + .050), (R - .009, -h + .023), (R - .020, -h + .012), (mid, -h), (RIM + .020, -h + .012), (RIM, -h + .030)]
    parts = [lathe(f"tyre_{nm}", p, "rubber", "Wheels", 144)]
    v, f = [], []
    for k in range(76):  # sipes across the shoulders
        for sd in (1, -1):
            n = len(v)
            for y, r in ((h * .56, R + .0004), (h - .050, R), (h - .034, R - .0020), (h - .020, R - .0100)):
                for dt in (-.0040, .0040):
                    v.append(polar(r, 2 * math.pi * k / 76 + dt + .10 * y / h, sd * y))
            f += [(n + i, n + i + 1, n + i + 3, n + i + 2) for i in (0, 2, 4)]
    parts.append(add(f"tyre_sipes_{nm}", v, f, "black", "Wheels"))
    for k, a0 in enumerate((math.pi / 2, -math.pi / 2)):
        lay = lambda u, q, a0=a0: polar(RIM + .040 + q, a0 + u / mid, h + .0004 - .06 * max(0, q - .010))
        parts.append(lettering(f"tyre_text_{nm}{k + 1}", "225 50 R17", lay, .012, .010, .0020, "tyre_text", "Wheels", .5))
    return parts


def rim(nm, s):
    lip = W / 2 - .016
    prof = [(RIM + .0190, lip - .004), (RIM + .0190, lip - .016), (RIM - .002, lip - .024), (RIM - .010, lip - .060), (RIM - .020, -lip + .03), (RIM + .016, -lip), (RIM + .004, -lip), (RIM - .028, -lip + .03),
            (RIM - .022, lip - .070), (RIM - .0060, lip - .030), (RIM + .0060, lip - .010), (RIM + .0120, lip - .0015), (RIM + .0165, lip)]
    parts = [lathe(f"rim_{nm}", prof, "wheel", "Wheels", 144)]
    face = lambda r: lip - .022 - .022 * max(0, 1 - ((r - .03) / .185) ** 2) if r > .03 else lip - .044  # concave: deepest at the hub
    # Spokes: narrow at the hub, twisted and flaring towards the rim, with a ridge that wanders from one edge to the other
    n = 22
    for k in range(5):
        a0, rows = math.pi / 2 + 2 * math.pi * k / 5, []
        for t in np.linspace(0, 1, n):
            r = .066 + (.2275 - .066) * t
            c = a0 - .115 * t ** 1.5 + .020 * t
            left, right = .0290 + .013 * t ** 2.2, .0290 + .046 * t ** 1.8  # half widths in metres
            y = face(r) + .0175 * max(0, (t - .72) / .28) ** 2 - .012 * max(0, 1 - t / .16) ** 2
            q = .55 - .95 * t  # position of the ridge
            sect = ((-1.0, -.040), (-1.0, -.0085), (-.90, -.0035), ((q - 1) / 2 - .02, .0008), (q, .0050 + .002 * t), ((q + 1) / 2 + .02, -.0010), (.90, -.0060), (1.0, -.0110), (1.0, -.040), (0, -.044))
            rows.append([polar(r, c - (u * (left if u < 0 else right)) / r, y + d) for u, d in sect])
        parts.append(loft(f"spoke_{nm}{k + 1}", rows, "wheel", "Wheels", True, True, 32))
    # Hub face with five nut wells
    y0 = face(.05)
    wells = [[(.0575 * math.cos(b) + x, .0575 * math.sin(b) + z) for x, z in ring(28, .0122)] for b in (math.pi / 2 + 2 * math.pi * k / 5 for k in range(5))]
    outer = [((.0800 + .0060 * math.cos(5 * (a - math.pi / 2))) * math.cos(a), (.0800 + .0060 * math.cos(5 * (a - math.pi / 2))) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
    dome = lambda x, z: (x, y0 + .0045 - .9 * max(0, math.hypot(x, z) - .055) ** 1.0 * .30, z)
    parts.append(sheet(f"hub_{nm}", outer, wells, dome, "wheel", "Wheels", .006))
    parts.append(loft(f"hub_edge_{nm}", [[dome(*p) for p in outer], [(x * 1.03, y0 - .008, z * 1.03) for x, z in outer], [(x, y0 - .045, z) for x, z in outer]], "wheel", "Wheels", True, True, 50))
    for k, w in enumerate(wells):
        c = Vector((sum(p[0] for p in w) / 28, 0, sum(p[1] for p in w) / 28))
        parts.append(loft(f"nut_well_{nm}{k + 1}", [[dome(*p) for p in w], [(x, y0 - .020, z) for x, z in w]], "wheel", "Wheels", True))
        parts.append(loft(f"nut_floor_{nm}{k + 1}", [[(x, y0 - .012, z) for x, z in w], [(c.x + (x - c.x) * .01, y0 - .012, c.z + (z - c.z) * .01) for x, z in w]], "black", "Wheels", True))
        hexa = [(c.x + x, c.z + z) for x, z in ring(6, .0098)]
        parts.append(bevel(loft(f"wheel_nut_{nm}{k + 1}", [[(x, y0 + h, z) for x, z in hexa] for h in (-.012, -.001)] + [[(c.x + (x - c.x) * .6, y0 + .002, c.z + (z - c.z) * .6) for x, z in hexa]], "chrome_satin", "Wheels", True, True, 30), .0008))
    parts.append(lathe(f"wheel_cap_{nm}", [(.0345, y0 + .001), (.0345, y0 + .0065), (.0320, y0 + .0095), (.0300, y0 + .0088), (.0001, y0 + .0098), (.0001, y0)], "wheel", "Wheels", 64))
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
