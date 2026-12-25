"""Wheels: seven twin spokes with a milled channel, centre lock, 12.5x18 in front and 13x18 behind, on slicks of 30/68 and 31/71."""
from kit import *  # noqa: F403
from surface import FRONT_AXLE, REAR_AXLE

RIM = .2286  # bead seat of an 18 inch wheel
TYRE = {"F": (.3400, .300), "R": (.3550, .310)}
TRACK = {"F": .8630, "R": .8550}
SINK = .0040  # flat spot under the weight of the car
DISC = {"F": (.200, .036), "R": (.166, .032)}
N = 7


def polar(r, a, y):
    return Vector((r * math.cos(a), y, r * math.sin(a)))


def build(shells=None):
    for nm, x, s in (("FR", FRONT_AXLE, 1), ("FL", FRONT_AXLE, -1), ("RR", REAR_AXLE, 1), ("RL", REAR_AXLE, -1)):
        root = bpy.data.objects.new(f"wheel_{nm}", None)
        root.location, root.rotation_euler, root.empty_display_size = (x, s * TRACK[nm[0]], TYRE[nm[0]][0] - SINK), (0, 0, 0 if s > 0 else math.pi), .1
        collection("Wheels").objects.link(root)
        for o in tyre(nm) + rim(nm) + brakes(nm, s):
            o.parent = root


def turned(name, prof, mat, seg=144, angle=30):
    return lathe(name, prof, mat, "Wheels", seg, True, None, angle)


def tyre(nm):
    """Slick: bare tread, round shoulders, yellow lettering, moulded rings on the sidewall."""
    R, W = TYRE[nm[0]]
    h = W / 2
    side = [(RIM - .002, h - .030), (RIM + .010, h - .0200), (RIM + .0145, h - .0120), (RIM + .0165, h - .0100), (RIM + .0180, h - .0100), (RIM + .0200, h - .0078), (RIM + .0300, h - .0032), (RIM + .0320, h - .0020), (RIM + .0335, h - .0020), (RIM + .0350, h - .0018),
            (RIM + .048, h - .0002), (RIM + .058, h), (R - .0360, h - .0050)]
    side = [q for q in side if q[0] <= R - .0355]
    side += [(R - .0315, h - .0062), (R - .0302, h - .0056), (R - .0286, h - .0060), (R - .0276, h - .0074)]  # moulded ring, outside the lettering
    side += [(R - .0250, h - .0085), (R - .0170, h - .0130), (R - .0100, h - .0195), (R - .0048, h - .0280), (R - .0018, h - .0390), (R - .0004, h - .0540)]
    p = side + [(R, 0)] + [(r, -y) for r, y in reversed(side)]
    parts = [turned(f"tyre_{nm}", p, "rubber", 200, 28)]
    ys = lambda r: float(np.interp(r, [q[0] for q in side], [q[1] for q in side]))
    r0 = (RIM + .021 + R - .022) / 2 - .0165
    lay = lambda a, dr=0.: lambda u, q: polar(r0 + dr + q, math.pi - a + u / (r0 + .016), ys(r0 + dr + q) + .0007)
    k = .0330
    parts.append(lettering(f"tyre_mark1_{nm}", "PIRELLI", lay(math.radians(62)), k, .0300, .0100, "tyre_text", "Wheels", .42, .22, .10))
    parts.append(lettering(f"tyre_mark2_{nm}", "P ZERO", lay(math.radians(-96)), k, .0330, .0100, "tyre_text", "Wheels", .40, .22, .10))
    q = lay(math.radians(-42), .004)
    parts.append(sheet(f"tyre_code_{nm}", [(-.011, 0), (.011, 0), (.011, .0150), (-.011, .0150)], [], q, "tyre_text", "Wheels", .005))
    v, f = [], []
    for i, u in enumerate(np.linspace(-.009, .008, 13)):
        w = .0004 + .0004 * (i * 7 % 3)
        n = len(v)
        v += [q(u, .0025) + Vector((0, .0003, 0)), q(u + w, .0025) + Vector((0, .0003, 0)), q(u + w, .0105) + Vector((0, .0003, 0)), q(u, .0105) + Vector((0, .0003, 0))]
        f.append((n, n + 1, n + 2, n + 3))
    parts.append(add(f"tyre_barcode_{nm}", v, f, "black", "Wheels"))
    parts.append(lettering(f"tyre_code2_{nm}", "DHF", lay(math.radians(-52), .004), .0110, .0070, .0021, "tyre_text", "Wheels", .4))
    size = {"F": "30/68-18", "R": "31/71-18"}[nm[0]]
    for i, (word, a, tall) in enumerate(((size, 178, .0095), ("COMPETIZIONE", 12, .0070), ("RADIAL TUBELESS", -140, .0050))):
        parts.append(text(f"tyre_small{i + 1}_{nm}", word, (lambda g: lambda u, w: g(u, w))(lay(math.radians(a), .016 - tall / 2 + .004)), tall, "plastic", "Wheels"))
    return parts


def rim(nm):
    R, W = TYRE[nm[0]]
    lip = W / 2 - .0165  # front plane of the flange
    deep = .034 if nm[0] == "F" else .060
    parts = [turned(f"rim_{nm}", [(RIM + .0120, lip - .0020), (RIM + .0135, lip - .0055), (RIM + .0130, lip - .0130), (RIM, lip - .0180), (RIM - .004, lip - .050), (RIM - .010, lip - .080), (RIM - .010, -lip + .04), (RIM + .010, -lip), (RIM + .004, -lip), (RIM - .015, -lip + .04),
                                  (RIM - .0150, lip - .080), (RIM - .0105, lip - .044), (RIM - .0080, lip - .0220), (RIM - .0050, lip - .0140), (RIM + .0010, lip - .0070), (RIM + .0060, lip - .0020), (RIM + .0085, lip), (RIM + .0105, lip - .0002)], "wheel", 180)]
    end, hub = .2215, .0640
    face = lambda r: lip - .0090 - deep * (1 - ease((r - .060) / (.2150 - .060)) ** 1.0 * 1.0) if r < .2150 else lip - .0090
    half = lambda r: float(np.interp(r, (.06, .10, .16, .20, .2215), (.0190, .0186, .0196, .0212, .0236)))
    ang = [math.pi / 2 + 2 * math.pi * k / N for k in range(N)]
    at = lambda a, r, w: (r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a))
    windows, pockets = [], []
    for k, a in enumerate(ang):
        b = a + 2 * math.pi / N
        rs = np.linspace(.0800, .2130, 9)
        q = [at(a, r, half(r)) for r in rs]
        q += [(math.cos(t) * .2190, math.sin(t) * .2190) for t in np.linspace(a + .115, b - .115, 7)]
        q += [at(b, r, -half(r)) for r in rs[::-1]]
        q += [(math.cos((a + b) / 2) * .0755, math.sin((a + b) / 2) * .0755)]
        windows.append(resample(rounded(q, .010, 5), .006))
        w = lambda r: half(r) - .0072
        q = [at(a, r, -w(r)) for r in np.linspace(.0880, .2120, 7)] + [at(a, r, w(r)) for r in np.linspace(.2120, .0880, 7)]
        pockets.append(resample(rounded(q, .0075, 5), .006))
    outer = [(end * math.cos(t), end * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 168, endpoint=False)]
    y = lambda x, z, d=0.: face(math.hypot(x, z)) + d
    hub_ring = [(.0600 * math.cos(t), .0600 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)]

    def crown(x, z):
        r = math.hypot(x, z)
        a = (math.atan2(z, x) - math.pi / 2 + math.pi / N) % (2 * math.pi / N) - math.pi / N
        u = min(1, abs(r * math.sin(a)) / half(max(r, .06)))
        return x, y(x, z) - .0016 * max(0, u - .55) ** 2 * 5 * (1 if .085 < r < .21 else 0), z
    parts.append(sheet(f"spokes_{nm}", outer, [hub_ring, *windows, *pockets], crown, "wheel", "Wheels", .0045))
    for i, q in enumerate(windows):
        q1, q2 = outset(q, -.0010), outset(q, .0060)
        parts.append(loft(f"spoke_side{i + 1}_{nm}", [[crown(*p) for p in q], [(p[0], y(*p, -.0012), p[1]) for p in q1], [(p[0], y(*p, -.012), p[1]) for p in q1], [(p[0], y(*p, -.034), p[1]) for p in q2]], "wheel", "Wheels", True, False, 45))
    for i, q in enumerate(pockets):
        q1, q2 = outset(q, -.0009), outset(q, -.0022)
        parts.append(loft(f"spoke_channel{i + 1}_{nm}", [[crown(*p) for p in q], [(p[0], y(*p, -.0010), p[1]) for p in q1], [(p[0], y(*p, -.0125), p[1]) for p in q2]], "wheel_dark", "Wheels", True, False, 45))
        parts.append(sheet(f"spoke_floor{i + 1}_{nm}", q2, [], lambda a, b: (a, y(a, b, -.0125), b), "wheel_dark", "Wheels", .012))
        a = ang[i]
        tab = rounded([at(a, .1950, -.0070), at(a, .2070, -.0070), at(a, .2070, .0070), at(a, .1950, .0070)], .003, 4)
        parts.append(loft(f"spoke_tab{i + 1}_{nm}", [[(p[0], y(*p, h), p[1]) for p in (outset(tab, g) if g else tab)] for g, h in ((0, -.0128), (0, -.0070), (-.0010, -.0060))], "wheel", "Wheels", True, True, 40))
    yh = face(.060)
    parts.append(turned(f"hub_{nm}", [(.0605, yh - .004), (.0600, yh), (.0590, yh + .0055), (.0565, yh + .0075), (.0520, yh + .0075), (.0490, yh + .0050), (.0440, yh - .0120), (.0440, yh - .030), (.0360, yh - .030)], "wheel", 120))
    nut = "nut"
    yn = yh + .010
    parts.append(turned(f"nut_{nm}", [(.0435, yh - .029), (.0430, yh - .010), (.0400, yh - .006), (.0375, yn - .003), (.0360, yn), (.0270, yn), (.0255, yn - .003), (.0250, yn - .020), (.0100, yn - .020)], nut, 96))
    lugs = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        q = [at(a, r, w) for r, w in ((.0278, -.0038), (.0385, -.0046), (.0385, .0046), (.0278, .0038))]
        lugs.append(loft(f"nut_lug{k + 1}_{nm}", [[(x, h, z) for x, z in rounded(q, .0012, 3)] for h in (yn - .012, yn + .0028)] + [[(x, yn + .0036, z) for x, z in outset(rounded(q, .0012, 3), -.0008)]], nut, "Wheels", True, True, 40))
    parts += lugs
    parts.append(turned(f"nut_pin_{nm}", [(.0200, yn - .022), (.0200, yn + .0040), (.0196, yn + .0100), (.0180, yn + .0160), (.0150, yn + .0215), (.0105, yn + .0252), (.0050, yn + .0270), (.0002, yn + .0273)], "chrome", 64, 60))
    # Valve
    a = ang[2] + math.pi / N
    p, q = polar(.2050, a, lip - .050), polar(.1840, a, lip - .030)
    parts.append(tube(f"valve_{nm}", [p, q], .0040, "chrome_satin", "Wheels", 12))
    parts.append(tube(f"valve_cap_{nm}", [q, q + (q - p).normalized() * .010], .0050, "black_satin", "Wheels", 12))
    return parts


def brakes(nm, s):
    R, t = DISC[nm[0]]
    yc = .035 if nm[0] == "F" else .020
    parts = []
    inner = R - .062
    parts.append(turned(f"disc_{nm}", [(R, yc + t / 2 - .001), (R, yc + t / 2 - .010), (R - .006, yc + t / 2 - .010), (R - .006, yc - t / 2 + .010), (R, yc - t / 2 + .010), (R, yc - t / 2), (inner, yc - t / 2), (inner, yc + t / 2), (R - .001, yc + t / 2)], "disc", 160))
    v, f = [], []
    for k in range(48):  # vanes in the slot of the disc
        a = 2 * math.pi * k / 48
        n = len(v)
        v += [polar(R - .0062, a, yc - .008), polar(R - .0062, a, yc + .008), polar(R - .001, a + .02, yc + .008), polar(R - .001, a + .02, yc - .008)]
        f.append((n, n + 1, n + 2, n + 3))
    parts.append(add(f"disc_vanes_{nm}", v, f, "disc", "Wheels"))
    for o in (parts[0], parts[1]):  # turned rings follow the radius
        co = [q.co for q in o.data.vertices]
        uv_set(o, lambda i, co=co: ((co[i].x + co[i].z) / .20, math.hypot(co[i].x, co[i].z) / .055))
    v, f = [], []
    for k in range(12):
        a0 = 2 * math.pi * k / 12
        n = len(v)
        for q in np.linspace(0, 1, 9):
            r = inner + .006 + (R - inner - .010) * q
            a = a0 + s * (.26 * q - .10 * q * q)
            v += [polar(r, a - .0012 / r, yc + t / 2 + .0003), polar(r, a + .0012 / r, yc + t / 2 + .0003)]
        f += [(n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(8)]
    parts.append(add(f"disc_slots_{nm}", v, f, "black", "Wheels"))
    parts.append(turned(f"disc_bell_{nm}", [(inner + .004, yc + .004), (inner + .004, yc + .010), (inner - .010, yc + .012), (inner - .022, yc + .030), (.060, yc + .040), (.040, yc + .040), (.040, yc - .02), (inner, yc - .004)], "bolt_black", 96))
    for k in range(12):
        a = 2 * math.pi * (k + .5) / 12
        parts.append(lathe(f"disc_bobbin{k + 1}_{nm}", [(.0060, 0), (.0060, .0045), (.0050, .0055), (.0030, .0055), (.0028, .003), (.0002, .003)], "chrome_satin", "Wheels", 20, False, polar(inner - .003, a, yc + .0105)))
    parts.append(turned(f"upright_{nm}", [(.085, -.11), (.095, -.05), (.080, .0), (.045, .02), (.04, -.12)], "alu_dark", 48))
    # Caliper: behind the axle in front, ahead of it at the rear
    mid = (0 if nm[0] == "F" else math.pi)
    if s < 0:
        mid = math.pi - mid
    mid += (.30 if math.cos(mid) > 0 else -.30)
    span = .50 if nm[0] == "F" else .46
    rows = []
    r1, r0 = R + .016, R - .060
    for q in np.linspace(-1, 1, 31):
        a = mid + span * q
        e = ease((1 - abs(q)) / .16)
        top, low, w = r1 - .010 * (1 - e), r0 + .012 * (1 - e), .056 - .008 * (1 - e)
        prof = [(low, w - .006), (low + .006, w), (top - .012, w), (top - .003, w - .005), (top, w - .014), (top, -w + .014), (top - .003, -w + .005), (top - .012, -w), (low + .006, -w), (low, -w + .006), (low, -t / 2 - .004), (R + .004, -t / 2 - .004), (R + .004, t / 2 + .004), (low, t / 2 + .004)]
        rows.append([polar(r, a, yc + h) for r, h in prof])
    parts.append(loft(f"caliper_{nm}", rows, "caliper", "Wheels", True, True, 35))
    lay = lambda u, z: polar((r0 + r1) / 2 - .001 + z, mid + u / ((r0 + r1) / 2), yc + .0567)
    parts.append(text(f"caliper_text_{nm}", "brembo", lay, .0150, "black", "Wheels"))
    for k, q in enumerate((-.62, 0, .62)):
        c = polar((r0 + r1) / 2 - (.0 if q else .021), mid + span * q, yc + .0555)
        if q:
            parts.append(lathe(f"caliper_bolt{k + 1}_{nm}", [(.0085, 0), (.0085, .0040), (.0070, .0055), (.0040, .0055), (.0038, .002), (.0002, .002)], "bolt_black", "Wheels", 24, False, c))
    tube_ = tube(f"caliper_pipe_{nm}", [polar(r1 - .004, mid - span * .8, yc + .046), polar(r1 + .008, mid, yc + .040), polar(r1 - .004, mid + span * .8, yc + .046)], .0025, "steel", "Wheels", 10)
    parts.append(tube_)
    # Cooling duct behind the disc
    parts.append(turned(f"brake_duct_{nm}", [(R - .010, yc - .024), (R - .010, yc - .030), (.075, yc - .060), (.075, yc - .054)], "carbon_matt", 64))
    return parts


def ease(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)
