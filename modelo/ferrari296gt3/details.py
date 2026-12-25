"""Mirrors, windows, wiper, aerials, filler neck, latches, door handles, seams and fasteners."""
import body
from front import pocket
from kit import *  # noqa: F403
from parts import *  # noqa: F403
from rear import lathe_x


def mirrors():
    c = Vector((0, 1.072, .8190))
    ry, rz = .0880, .0520

    def section(x, k, n=48, g=0.):
        out = []
        for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
            a, b = math.cos(t), math.sin(t)
            q = (abs(a) ** 2.5 + abs(b) ** 2.5) ** (-1 / 2.5)
            tilt = .10 * a * ry
            out.append(Vector((x + .020 * a * k, c.y + a * q * (ry * k + g), c.z + b * q * (rz * k + g) + tilt - .010 * (1 - k))))
        return out
    x0, x1 = .604, .8100
    rows = []
    for t in np.linspace(.004, 1, 22):
        k = (1 - (1 - t) ** 2.3) ** (1 / 2.1)
        rows.append(section(x0 + (x1 - x0) * t, k * (1 - .035 * ease((t - .75) / .25))))
    last = rows[-1]
    shrink = lambda q, g, dx: [p + (Vector((p.x, c.y, c.z)) - p).normalized() * g + Vector((dx, 0, 0)) for p in q]
    both("mirror_shell", *skin(rows + [shrink(last, .0008, .0016), shrink(last, .0030, .0020), shrink(last, .0046, .0008), shrink(last, .0052, -.0060)], True), "carbon", "Mirrors", 40)
    both("mirror_nose", rows[0], [tuple(range(48))], "carbon", "Mirrors")
    glass = shrink(last, .0052, -.0050)
    for s, nm in SIDES:
        g = [side_of(p, s) for p in glass]
        m = sum(g, Vector()) / len(g)
        add(f"mirror_glass_{nm}", [tuple(p) for p in g] + [tuple(m + Vector((.0012, 0, 0)))], [(i, (i + 1) % 48, 48) for i in range(48)], "mirror", "Mirrors", 60)
    path = curve([Vector(p) for p in ((.655, .905, .706), (.628, .940, .697), (.606, .985, .694), (.602, 1.030, .709), (.624, 1.058, .738), (.662, 1.068, .776))], 8)
    n = len(path)
    rows = []
    for i, p in enumerate(path):
        t = i / (n - 1)
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((.25, 0, 1))).normalized()
        e = d.cross(a).normalized()
        wa, wb = .0085 - .0015 * math.sin(math.pi * t), .021 + .006 * abs(2 * t - 1) ** 2 + .012 * max(0, .15 - t) / .15
        rows.append([p + a * wa * math.cos(q) + e * wb * math.sin(q) for q in np.linspace(0, 2 * math.pi, 24, endpoint=False)])
    both("mirror_arm", *skin(rows, True, True), "carbon", "Mirrors", 50)
    lay = lambda a, b, h=0.: lift(on_side(.645 + a, .704 + b), h)
    oval = [(.064 * math.cos(t) * (1 + .12 * math.cos(t)), .0400 * math.sin(t) - .010 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    plate("mirror_foot", oval, lambda a, b, h: lay(a, b, h), .0040, "carbon", "Mirrors", .0014, .010, True)
    for i, (a, b) in enumerate(((-.046, .016), (.048, -.012), (-.020, -.028), (.020, .027))):
        for s, nm in SIDES:
            p, q = lay(a, b, .0038), lay(a, b, .02)
            screw(f"mirror_screw{i + 1}_{nm}", side_of(p, s), side_of(q - p, s), .0055)
    for s, nm in SIDES:
        lathe_x(f"mirror_bolt_{nm}", (.6165, s * 1.100, .806), ((.0055, .003), (.0055, -.0025), (.0040, -.0035), (.0002, -.0035)), "bolt_black", "Mirrors", 20)


def windows():
    # Clear panes sit in a black border; screws, a net frame of flat bars, and the carbon corner behind
    pts = [(1.332, 1.0465), (1.573, 1.0210), (1.548, .8620), (1.338, .7880), (1.115, .7585), (.888, .7540), (.690, .7520), (.864, .9880), (1.085, 1.0560)]
    for i, (x, z) in enumerate(pts):
        p = on_side(x, z, .0004)
        n = on_side(x, z, .02) - on_side(x, z)
        for s, nm in SIDES:
            screw(f"window_screw{i + 1}_{nm}", side_of(p, s), side_of(n, s), .0062)
    seam("window_corner_seam", [on_side(x, z) for x, z in ((1.572, 1.044), (1.592, .985), (1.600, .930), (1.590, .884))], "black", "Glass", .0028)
    corner = [(1.5965, 1.030), (1.690, 1.012), (1.728, 1.004), (1.692, .969), (1.632, .916), (1.612, .902), (1.614, .950)]
    pair_sheet("window_corner", rounded(corner, .006, 3), [], lambda x, z: on_side(x, z, .0010), "carbon", "Glass", .015)
    for i, (x, z) in enumerate(((1.632, .932), (1.668, 1.004))):
        for s, nm in SIDES:
            p = on_side(x, z, .0012)
            screw(f"corner_screw{i + 1}_{nm}", side_of(p, s), side_of(on_side(x, z, .02) - on_side(x, z), s), .0062)
    sill_tri = [(.420, .7580), (.555, .7560), (.545, .7920)]
    pair_sheet("window_front_corner", rounded(sill_tri, .003, 3), [], lambda x, z: on_side(x, z, .0010), "carbon", "Glass", .015)
    # Frame of the net, inside the pane
    q = lambda x, z: on_side(x, z, -.016)
    bars_ = {"top": [(1.000, .9880), (1.236, 1.0040), (1.479, 1.0190)], "low": [(.930, .8290), (1.157, .8470), (1.405, .8610)], "front": [(1.004, .9880), (.934, .8290)], "mid": [(1.236, 1.0040), (1.157, .8470)]}
    for name, line in bars_.items():
        path = [q(x, z) for x, z in line]
        path = curve(path, 8) if len(path) > 2 else [path[0].lerp(path[1], t) for t in np.linspace(0, 1, 8)]
        rows = []
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            n = (on_side(p.x, p.z, .01) - on_side(p.x, p.z)).normalized()
            e = d.cross(n).normalized()
            rows.append([p + e * a + n * b for a, b in ((-.0065, 0), (-.0055, .0018), (.0055, .0018), (.0065, 0), (.0055, -.0018), (-.0055, -.0018))])
        both(f"net_bar_{name}", *skin(rows, True, True), "white", "Interior", 40)
    for i, (x, z) in enumerate(((1.000, .9880), (1.060, .9925), (1.236, 1.004), (1.400, 1.0140), (1.479, 1.019), (.930, .829), (1.010, .8355), (1.157, .847), (1.320, .8560), (1.405, .861))):
        c = q(x, z)
        n = (on_side(x, z, .01) - on_side(x, z)).normalized()
        for s, nm in SIDES:
            lay = lambda a, b, h: side_of(c + Vector((1, 0, 0)) * a + Vector((0, 0, 1)) * b + n * (h + .0018), s)
            plate(f"net_clip{i + 1}_{nm}", rounded([(-.009, -.012), (.009, -.012), (.009, .012), (-.009, .012)], .003, 3), lay, .0022, "white", "Interior", .0005, .01)
            screw(f"net_screw{i + 1}_{nm}", lay(0, 0, .0022), side_of(n, s), .0050)
    # Black print round the edge of the windscreen
    half = rounded(body.SCREEN, [0, .1, .1, .1, .1, .06, .012, .1, .1, .1, .006, .012, .1, 0], 5)
    ring_ = sym(half)
    inner = [(min(x - .030 * (abs(y) > .60), .688) if x > .4 else x, y) for x, y in outset(ring_, -.034)]
    sheet("windscreen_print", outset(resample(ring_, .02), -.0012), [resample(inner, .02)], lambda x, y: on_top(x, y, -.0052), "frit", "Glass", .012)
    seam("windscreen_seal", [on_top(x, y) for x, y in half[1:-1:3]], "black", "Glass", .0042)


def wiper():
    on = lambda x, y, h=0.: on_top(x, y, h)
    pivot = on_top(-.098, -.012)
    lathe("wiper_pivot", [(.0165, -.004), (.0165, .006), (.0140, .011), (.0100, .0125), (.0085, .020), (.0060, .0215), (.0002, .0215)], "black_satin", "Hardware", 32, False)
    o = bpy.data.objects["wiper_pivot"]
    for v in o.data.vertices:
        x, y, z = v.co
        v.co = (pivot.x + x, pivot.y - z, pivot.z + y)
    a = curve([pivot + Vector((0, 0, .016)), on(-.02, -.017, .032), on(.12, -.018, .036), on(.295, -.022, .030)], 8)
    loft("wiper_arm", ribbon(a, np.linspace(.021, .011, len(a)), np.linspace(.0085, .0060, len(a))), "black_satin", "Hardware", True, True, 40)
    tube("wiper_spring", [p + Vector((0, 0, -.004)) for p in a[3:16]], .0042, "steel", "Hardware", 10)
    b0, b1 = (.020, -.086), (.600, .036)
    pts = [on(b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t, .0150) for t in np.linspace(0, 1, 34)]
    loft("wiper_blade", ribbon(pts, [.0125 * (.55 + .45 * math.sin(math.pi * min(1, max(0, .08 + .84 * t)))) for t in np.linspace(0, 1, 34)], [.0080] * 34, lambda p: (lift(p, .03) - lift(p, 0)).normalized()), "black", "Hardware", True, True, 40)
    v, f = skin([[p + Vector((0, 0, 0)), p + (lift(p, .0012) - p)] for p in pts], False)
    add("wiper_rubber", v, f, "rubber", "Hardware")
    slab("wiper_yoke", [(.278, -.040), (.318, -.034), (.318, -.006), (.278, -.010)], "z", *(on(.298, -.022).z + d for d in (.014, .034)), "black_satin", "Hardware", .003)


def aerials():
    for i, (x, h, lean) in enumerate(((1.221, .335, .0), (1.615, .355, -.02))):
        p = on_top(x, 0)
        lathe(f"aerial_foot{i + 1}", [(.0175, -.002), (.0170, .003), (.0120, .009), (.0065, .020), (.0045, .034), (.0002, .035)], "black_satin", "Hardware", 28, False)
        o = bpy.data.objects[f"aerial_foot{i + 1}"]
        for v in o.data.vertices:
            a, y, b = v.co
            v.co = (p.x + a, p.y - b, p.z + y)
        top = p + Vector((lean, 0, h))
        path = [p + Vector((0, 0, .03)), p.lerp(top, .5), top] + ([top + Vector((.004, 0, .004)), top + Vector((.040, 0, .006))] if i == 0 else [])
        tube(f"aerial{i + 1}", path, [(q, q) for q in np.linspace(.0024, .0014, len(path))], "chrome_satin", "Hardware", 10)


def filler():
    """Quick filler on the right: a tilted steel neck in a round well. The left side has a plate with two slots instead."""
    x, z, a, c = body.FILLER
    rim = [on_side(x + a * p + .010 * q, z + c * q) for p, q in ring(72, 1)]
    m = sum(rim, Vector()) / len(rim)
    n = Vector((.03, .80, .60)).normalized()
    deep = lambda k, d: [m + (p - m) * k - n * d for p in rim]
    loft("filler_lip", [rim, deep(.990, .0022), deep(.975, .008)], "paint", "Aero", True, angle=60)
    loft("filler_well", [deep(.975, .008), deep(.90, .030), deep(.80, .052)], "black_satin", "Aero", True, angle=60)
    e = deep(.80, .052)
    add("filler_floor", [tuple(p) for p in e] + [tuple(m - n * .054)], [(i, (i + 1) % 72, 72) for i in range(72)], "black_satin", "Aero")
    k = m - n * .052 + Vector((.004, 0, -.004))
    axis = Vector((.05, .86, .50)).normalized()
    at = lambda prof, name, mat, seg=72: lathe_x(name, k, prof, mat, "Hardware", seg, 30, axis)
    at(((.0470, 0), (.0470, .012), (.0455, .0140), (.0430, .0150), (.0430, .026), (.0415, .030), (.0385, .0315), (.0365, .0310), (.0355, .028), (.0350, .012)), "filler_neck", "chrome_satin")
    at(((.0352, .010), (.0352, .0255), (.0340, .0275), (.0002, .0280)), "filler_cap", "bolt_black")
    at(((.0300, .0279), (.0300, .0286), (.0285, .0289), (.0275, .0286), (.0275, .0279)), "filler_ring", "chrome_satin")
    side = Vector((0, 0, 1)).cross(axis).normalized()
    side = side if side.x < 0 else -side
    up = axis.cross(side)
    up = up if up.z > 0 else -up
    text("filler_text", "STAUBLI", lambda u, v: k + side * u + up * (v + .004) + axis * .02835, .0066, "mark", "Hardware")
    text("filler_text2", "AUTO FILLER", lambda u, v: k + side * u + up * (v - .008) + axis * .02835, .0032, "mark", "Hardware")
    for i, t in enumerate(np.radians((20, 140, 260))):
        tube(f"filler_lug{i + 1}", [k + (side * math.cos(t) + up * math.sin(t)) * r + axis * h for r, h in ((.041, .020), (.052, .020))], .0045, "alu", "Hardware", 12)
    slot = [(1.914, .990), (1.978, .9960), (1.978, .9905), (1.914, .9845)]
    sheet("filler_slot", rounded(slot, .0025, 3), [], lambda a, b: on_side(a, b, .0004), "black", "Body", .01)
    # Panel outline and its screws, on both sides
    frame = [(1.862, .905), (1.868, .985), (1.886, 1.032), (1.925, 1.040), (2.010, 1.026), (2.062, .998), (2.082, .965), (2.070, .905), (2.035, .888), (1.930, .886), (1.878, .890), (1.862, .905)]
    seam("quarter_seam", [on_side(a, b) for a, b in rounded(frame[:-1], .02, 4) + [rounded(frame[:-1], .02, 4)[0]]][::2], w=.0013)
    screws("quarter_screw", [on_side(a, b) for a, b in ((1.880, .905), (1.884, .980), (1.945, 1.028), (2.030, 1.005), (2.066, .950), (2.045, .898), (1.960, .893))], .0042, "bolt_black")
    # Slots of the left-hand plate, along the slope of the buttress
    on_l = lambda y, x, h=0.: side_of(on_top(x, y, h), -1)
    for i, (x0, x1, w, mat) in enumerate(((2.044, 2.058, .0060, "black"), (1.902, 1.932, .0075, "paint"))):
        mid = lambda t: (.712 - .150 * t, x0 + (x1 - x0) * t + .010 * math.sin(math.pi * t))
        ts = np.linspace(0, 1, 26)
        wide = lambda t: w * min(1, math.sin(math.pi * (.06 + .88 * t)) * 2.2)
        sec = lambda t, a, h: on_l(mid(t)[0], mid(t)[1] + a * wide(t), h)
        if mat == "black":
            loft("side_slot_dark", [[sec(t, a, .0004) for a in (-1, 0, 1)] for t in ts], "black", "Body")
            loft("side_slot_lip", [[sec(t, a, h) for a, h in ((-1.6, .0002), (-1.4, .0030), (-.9, .0036), (-.8, .0006))] for t in ts], "paint", "Body", angle=60)
        else:
            loft("side_slot_blade", [[sec(t, a, h) for a, h in ((-1.2, .0002), (-.8, .0032), (0, .0044), (.8, .0032), (1.2, .0002))] for t in ts], "paint", "Body", angle=60)


def handles():
    lay = lambda a, b, h=0.: on_side(a, b, h)
    out = [(1.400, .6040), (1.422, .6200), (1.462, .6335), (1.520, .6385), (1.546, .6375), (1.553, .6240), (1.545, .6075), (1.520, .6015), (1.450, .6005)]
    out = resample(rounded(out, .008, 4), .006)
    pair_sheet("door_handle_gap", outset(out, .0016), [], lambda a, b: lay(a, b, .0004), "black", "Doors", .008)
    pair_sheet("door_handle", outset(out, -.0014), [], lambda a, b: lay(a, b, .0016), "paint", "Doors", .008)
    both("door_handle_edge", *skin([[lay(*p, h) for p in outset(out, g)] for g, h in ((-.0004, .0004), (-.0006, .0012), (-.0014, .0016))]), "paint", "Doors", 60)
    pull = rounded([(1.548, .6120), (1.572, .6150), (1.572, .6270), (1.548, .6290)], .003, 3)
    pair_sheet("door_handle_pull", pull, [], lambda a, b: lay(a, b, .0006), "black", "Doors", .006)


def rear_skin():
    """Seams, screws and catches of the rear clamshell."""
    seam("side_seam", [on_haunch(p) for p in ((2.1345, .692, .924), (2.069, .858, .864), (1.970, .981, .760), (1.882, .991, .662), (1.811, .996, .587), (1.760, .990, .557), (1.718, .985, .5505), (1.6965, .980, .552))], w=.0024)
    seam("tail_seam", [on_side(x, z) for x, z in ((2.835, .690), (2.930, .6925), (3.060, .7030), (3.170, .7170), (3.262, .7300))], w=.0022)
    screws("tail_screw", [on_side(x, z) for x, z in ((2.873, .7060), (3.044, .7230), (3.200, .7430))], .0052)
    screws("side_screw", [lift(p, 0) for p in ((2.075, .815, .895), (1.990, .950, .815), (1.930, .990, .735), (1.862, .996, .660), (1.780, .992, .590), (1.700, .985, .530), (2.165, .690, .930))], .0048)
    seam("roof_strip_seam", [on_top(x, y) for x, y in ((1.7835, .0), (1.7835, .25), (1.7835, .43), (1.7800, .52))], w=.0020)
    c, d = Vector((2.634, .8960)), Vector((.985, -.170)).normalized()
    n = Vector((-d.y, d.x))
    for s, nm in SIDES:
        lay = lambda a, b, h=0., s=s: side_of(lift(on_top(*(c + d * a + n * b)), h), s)
        pocket(f"clam_latch_{nm}", rounded([(-.066, -.024), (.066, -.024), (.066, .024), (-.066, .024)], .007, 4), lay)
    screws("roof_screw", [on_top(x, y) for x, y in ((1.755, .10), (1.755, .30), (1.74, .48), (1.81, .16), (1.81, .38))], .0042, "bolt_black")
    screws("deck_screw", [on_top(x, y) for x, y in ((3.060, .245), (3.340, .245), (3.330, .60), (3.120, .70))], .0048)


def on_haunch(p):
    return lift(p, 0)


def build(shells):
    shells[0].use()
    mirrors()
    windows()
    wiper()
    aerials()
    handles()
    shells[2].use()
    filler()
    rear_skin()
