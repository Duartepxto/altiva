"""Glass, roof, doors, mirrors and wipers of the M2."""
import math

import numpy as np
from mathutils import Vector

from shape import *  # noqa: F403

# Side view: x, z
DOOR = [(1.575, .905), (1.515, .861), (1.499, .798), (1.493, .710), (1.501, .579), (1.520, .403), (1.539, .281), (2.114, .306), (2.752, .327), (2.798, .459), (2.834, .604), (2.849, .705), (2.857, .820), (2.846, .917), (2.808, .974), (2.80, 1.02), (1.72, 1.00)]
FRAME = [(1.588, .912), (1.766, .927), (1.959, .943), (2.402, .963), (2.804, .980), (3.238, .988), (3.411, .998), (3.484, 1.030), (3.538, 1.090), (3.529, 1.112), (3.486, 1.147), (3.386, 1.197), (3.241, 1.271), (3.131, 1.304), (2.985, 1.325), (2.837, 1.334), (2.689, 1.335), (2.541, 1.332), (2.392, 1.323), (2.243, 1.302), (2.096, 1.249), (1.950, 1.161), (1.826, 1.071), (1.703, .985)]
GLASS1 = [(1.905, .951), (2.402, .977), (2.779, .994), (2.864, 1.311), (2.690, 1.314), (2.541, 1.313), (2.393, 1.305), (2.244, 1.281), (2.097, 1.227), (1.951, 1.130), (1.840, 1.045)]
GLASS2 = [(2.799, .994), (2.949, .995), (3.238, 1.004), (3.390, 1.015), (3.442, 1.058), (3.472, 1.098), (3.450, 1.132), (3.385, 1.183), (3.248, 1.244), (3.131, 1.282), (2.985, 1.306), (2.879, 1.311)]
HANDLE = [(2.499, .836), (2.523, .861), (2.552, .865), (2.705, .866), (2.719, .859), (2.737, .836), (2.719, .807), (2.683, .793), (2.553, .789), (2.516, .803)]
# Plan view: x, y
SCREEN = [(1.440, 0), (1.452, .250), (1.480, .470), (1.520, .640), (1.545, .686), (1.660, .660), (1.800, .626), (1.950, .586), (2.075, .551), (2.090, .520), (2.075, .400), (2.052, .200), (2.044, 0)]
REAR_GLASS = [(3.352, 0), (3.356, .200), (3.366, .400), (3.380, .505), (3.420, .528), (3.562, .543), (3.775, .572), (3.862, .582), (3.905, .570), (3.940, .500), (3.968, .330), (3.976, .150), (3.978, 0)]


def cuts(b):
    glasshouse(b)
    doors(b)


def glasshouse(b):
    screen = rounded(sym(SCREEN), [0, .1, .1, .03, .02, .1, .1, .1, .02, .02, .1, .1, 0] + [.1, .1, .02, .02, .1, .1, .1, .02, .03, .1, .1], 5)
    b.cut(screen, "z", .80, 1.5, "windscreen", "glass", "Glass", thick=.0050)
    b.cut(outset(screen, .0060), "z", .80, 1.5, "windscreen_trim", "black_satin", "Glass", gap=.0006, thick=.005)
    cowl = sym([(1.366, 0), (1.381, .25), (1.416, .45), (1.458, .62), (1.492, .726), (1.530, .728), (1.560, .700), (1.555, .30), (1.50, 0)])
    b.cut(rounded(cowl, .006, 3), "z", .70, 1.2, "cowl", "black_satin", "Body", gap=.0008, thick=.004)
    under = lambda x, y: lift((x, y, top_z(x, y)), -.0066)
    low = lambda x, y, n: ease((abs(n.x) - .40) / .45) * ease((1.62 - x) / .06)
    high = lambda x: ease((x - 1.98) / .05)
    band("windscreen_band", screen, under, (-.012, 0, lambda x, y, n: .010 + .030 * low(x, y, n) + .016 * high(x), lambda x, y, n: .020 + .055 * low(x, y, n) + .034 * high(x)))
    v, f = [], []  # dots that fade the print out behind the mirror
    for i in range(16):
        for y in np.arange(-.10, .10, .0050) + .0025 * (i % 2):
            x = 2.006 - .0050 * i
            c, n = under(x, y), len(v)
            r = .0021 * (1 - i / 18)
            v += [c + Vector((r * a, r * e, r * a * .55)) for a, e in ring(6, 1)]
            f.append(tuple(range(n, n + 6)))
    add("windscreen_dots", v, f, "frit", "Glass")
    b.cut(rounded(GLASS1, [.010, .3, .008, .008, .3, .3, .3, .3, .3, .3, .05], 6), "y", .3, 1.2, "door_glass", "glass", "Glass", both=True, gap=.0006, thick=.0045)
    b.cut(rounded(GLASS2, [.006, .3, .1, .05, .06, .02, .05, .1, .3, .3, .3, .008], 6), "y", .3, 1.2, "quarter_glass", "glass_rear", "Glass", both=True, gap=.0006, thick=.0045)
    b.cut(rounded(FRAME, [.006, .3, .3, .3, .3, .3, .06, .06, .012, .012, .1, .1, .1, .1, .3, .3, .3, .3, .1, .1, .1, .1, .1, .1], 5), "y", .3, 1.2, "window_trim", "trim", "Trim", both=True, gap=.0010, thick=.008)
    rg = rounded(sym(REAR_GLASS), [0, .1, .05, .02, .05, .1, .05, .012, .02, .05, .1, .1, 0] + [.1, .1, .05, .02, .012, .05, .1, .05, .02, .05, .1], 5)
    b.cut(rg, "z", .90, 1.5, "rear_window", "glass_rear", "Glass", thick=.0050)
    b.cut(outset(rg, .0055), "z", .90, 1.5, "rear_window_trim", "seal", "Glass", gap=.0006, thick=.007)
    roof = sym([(2.052, 0), (2.060, .200), (2.083, .400), (2.098, .520), (2.110, .5480), (2.250, .5330), (2.500, .5230), (2.700, .5230), (3.000, .5270), (3.200, .5330), (3.372, .5300), (3.372, .505), (3.358, .400), (3.348, .200), (3.344, 0)])
    b.cut(rounded(roof, [0, .1, .05, .02, .01, .1, .1, .1, .1, .1, .006, .01, .05, .1, 0] + [.1, .05, .01, .006, .1, .1, .1, .1, .1, .01, .02, .05, .1], 4), "z", 1.0, 1.6, "roof", "paint", "Body", gap=.0018)
    band("rear_window_band", rg, under, (-.010, 0, lambda x, y, n: .026 + .050 * ease((3.44 - x) / .08) + .012 * ease((x - 3.85) / .10), lambda x, y, n: .040 + .075 * ease((3.44 - x) / .08) + .020 * ease((x - 3.85) / .10)))
    for i in range(16):  # heating wires
        x = 3.505 + .0245 * i
        w = float(np.interp(x, (3.50, 3.60, 3.85, 3.90), (.500, .515, .545, .520)))
        pts = [under(x + .010 * (1 - (y / w) ** 2), y) for y in np.linspace(-w, w, 40)]
        v = [q for p in pts for q in (p - Vector((.0004, 0, -.0002)), p + Vector((.0004, 0, -.0002)))]
        add(f"rear_window_wire{i + 1}", v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(39)], "wire", "Glass")
    # Brake light behind the top of the rear window
    rows = []
    for y in np.linspace(-.165, .165, 60):
        c = on_top(3.440 + .012 * (abs(y) / .165) ** 2, y)
        rows.append([c + Vector((d, 0, h)) for d, h in ((-.012, -.006), (-.0135, -.016), (.013, -.027), (.0165, -.017))])
    loft("brake_light_high", rows, "lamp_red_off", "Lights", True, True, 40)


def doors(b):
    bowl = rounded(HANDLE, [.014, .012, .05, .05, .012, .014, .014, .03, .03, .014], 5)
    b.cut(bowl, "y", .5, 1.2, both=True)
    recess("handle_bowl", [on_side(x, z) for x, z in resample(bowl, .006)], (0, -1, 0), .040, "paint", "black_satin", .82, True, soft=.004)
    door = rounded(DOOR, [.01, .05, .1, .2, .2, .2, .014, .3, .016, .2, .2, .2, .1, .05, .05, .01, .01], 5)
    b.cut(door, "y", .5, 1.2, "door", "paint", "Body", both=True, gap=.0019, origin=(1.52, .82, .6))
    pts = resample(bowl, .006)
    low = .8245
    pad = clip(outset(pts, -.0032), (2.80, low), (2.40, low))
    if np.mean([p[1] for p in pad]) < low:
        pad = clip(outset(pts, -.0032), (2.40, low), (2.80, low))
    pad = resample(rounded([p for i, p in enumerate(pad) if math.dist(p, pad[i - 1]) > .0005], .003, 3), .006)
    face = lambda z: .0012 - .0050 * ease((.838 - z) / .012)  # flush flap, its lower edge tucked in for the fingers
    both("door_handle", *skin([[on_side(x, z, h + face(z)) for x, z in outset(pad, g)] for g, h in ((-.004, -.0160), (0, -.0080), (0, -.0010), (-.0012, 0))]), "paint", "Trim", 50)
    pair_sheet("door_handle_face", outset(pad, -.0012), [], lambda x, z: on_side(x, z, face(z)), "paint", "Trim", .006)
    # Joint between the side panel and the sill trim, ahead of the rear wheel
    seam("sill_joint_rear", [on_side(x, z) for x, z in ((2.780, .3290), (2.855, .3330), (2.891, .3600), (2.922, .430), (2.949, .4980), (2.971, .5200), (3.060, .5240), (3.268, .5310))], "decal", "Body", .0026)
    seam("sill_joint_front", [on_side(x, z) for x, z in ((1.226, .2560), (1.303, .2590), (1.420, .2680), (1.545, .2780))], "decal", "Body", .0026)
    look = Slant((.03, .80, .60))
    flap = [(3.785, .722, .970), (3.751, .714, .978), (3.585, .744, .973), (3.558, .778, .943), (3.580, .840, .880), (3.632, .852, .864), (3.800, .842, .867), (3.822, .815, .892)]
    b.cut(None, None, 0, 0, "fuel_flap", "paint", "Body", solid=look.solid(rounded([look.uv(p) for p in flap], [.03, .03, .03, .03, .03, .03, .02, .03], 6)), gap=.0012)


def mirrors():
    """M mirrors: gloss black, a flat-sided housing with a blade that reaches inwards at the top and the arm along its foot."""
    n = 120

    def cut_(xf, yo, zf, k=0.):
        """Plan section: front edge, outer edge, height over y, share by which it shrinks towards the middle."""
        p = same(rounded([(1.966, .826), (xf + .010, .826), (xf, .838), (xf + .003, .940), (xf + .030, yo - .010), (xf + .075, yo), (1.956, yo + .008), (1.966, yo + .003)], [.003, .008, .008, .10, .05, .06, .008, .006], 7), n)
        c = (1.900, .910)
        return [Vector((c[0] + (x - c[0]) * (1 - k), c[1] + (y - c[1]) * (1 - k), zf(y) if callable(zf) else zf)) for x, y in p]
    edge = lambda y: float(np.interp(y, (.826, .860, .940, 1.020), (1.0800, 1.0820, 1.0760, 1.0655)))
    dome = lambda h: lambda y: edge(y) + h * (.35 + .65 * ease((1.02 - y) / .12))
    low = [cut_(1.838, .965, .9585, .12), cut_(1.828, .978, .9590), cut_(1.812, .992, .9640), cut_(1.804, 1.001, .9780), cut_(1.800, 1.008, 1.0000), cut_(1.7995, 1.012, 1.0255)]
    up = [cut_(1.8015, 1.010, 1.0262), cut_(1.8015, 1.010, 1.0278), cut_(1.7990, 1.0135, 1.0290), cut_(1.8000, 1.0130, 1.0450), cut_(1.8040, 1.0100, lambda y: edge(y) - .003), cut_(1.8080, 1.0070, edge), cut_(1.815, 1.002, dome(.0050), .05), cut_(1.820, .996, dome(.0100), .18), cut_(1.830, .990, dome(.0135), .45), cut_(1.830, .990, dome(.0145), .97)]
    both("mirror_shell", *skin(low + [up[0]], True, True), "trim", "Trim", 38)
    both("mirror_cap", *skin(up, True, True), "trim", "Trim", 38)
    line = [i for i, p in enumerate(up[3]) if p.y > .885 and p.x < 1.948]
    strip = [low[-1][i] for i in line]
    out = [Vector((p.x - 1.900, p.y - .910, 0)).normalized() for p in strip]
    both("mirror_indicator", *skin([[p + o * h + Vector((0, 0, z)) for h, z in ((-.004, .0005), (.0012, .0010), (.0018, .0038), (.0012, .0066), (-.004, .0070))] for p, o in zip(strip, out)], True, True), "lens_core", "Trim", 40)
    sec = lambda x0, x1, z0, z1, y: [Vector((x0 + (x1 - x0) * a, y, z0 + (z1 - z0) * b_)) for a, b_ in ((0, .45), (.05, .75), (.25, .96), (.6, 1), (.94, .92), (1, .6), (.97, .10), (.6, 0), (.12, .10))]
    both("mirror_wing", *skin([sec(1.809, 1.955, 1.0560, 1.0890, .870), sec(1.811, 1.952, 1.0560, 1.0880, .840), sec(1.815, 1.946, 1.0560, 1.0830, .815), sec(1.824, 1.936, 1.0560, 1.0745, .786), sec(1.829, 1.932, 1.0575, 1.0705, .780)], True, True), "trim", "Trim", 38)
    both("mirror_foot", *skin([sec(1.850, 1.952, .9610, .9800, .930), sec(1.834, 1.950, .9560, .9830, .880), sec(1.826, 1.946, .9530, .9830, .826), sec(1.816, 1.936, .9500, .9830, .785), sec(1.800, 1.920, .9460, .9830, .745)], True, True), "trim", "Trim", 38)
    face = [(p.y, p.z) for p in (Vector((0, y, z)) for y, z in rounded([(.834, .9640), (.985, .9660), (1.012, 1.0100), (1.0150, 1.0600), (.950, 1.0740), (.834, 1.0790)], [.008, .03, .05, .014, .1, .008], 7))]
    ring_ = lambda g, x: [Vector((x, y, z)) for y, z in outset(face, g)]
    both("mirror_rim", *skin([ring_(.004, 1.9640), ring_(.002, 1.9690), ring_(-.0030, 1.9690), ring_(-.0055, 1.9640)]), "black_satin", "Trim", 50)
    v = ring_(-.0045, 1.9655)
    both("mirror_glass", v, [tuple(range(len(v)))], "mirror", "Glass")
    tri = rounded([(1.640, .9250), (1.900, .9480), (1.838, 1.0440), (1.770, 1.0200)], .006, 4)
    pair_sheet("mirror_sail", tri, [], lambda x, z: on_side(x, z, .0012), "black_satin", "Trim", .010)


def wipers():
    """Two arms that rest towards the driver's left, as on left-hand-drive cars; aero blades."""
    up = lambda p: (lift(p, .1) - lift(p, 0)).normalized()
    on = lambda x, y, h: on_top(x, y) + up(on_top(x, y)) * h
    base = lambda y: 1.478 + .080 * (abs(y) / .64) ** 2.0
    for nm, pivot, y0, y1 in (("driver", (1.462, -.500), -.460, .130), ("passenger", (1.432, .080), .110, .590)):
        ys = np.linspace(y0, y1, 36)
        rows = []
        for i, y in enumerate(ys):
            e = min(1, .5 + min(i, len(ys) - 1 - i) / 4)
            rows.append([on(base(y) + dx * e, y, h) for dx, h in ((-.0080, .0085), (-.0065, .0120), (-.0010, .0140 + .0050 * e), (.0030, .0140 + .0045 * e), (.0080, .0105), (.0080, .0085), (.0012, .0070), (.0009, .0010), (-.0009, .0010), (-.0012, .0070))])
        loft(f"wiper_blade_{nm}", rows, "black_satin", "Trim", True, True, 30)
        ym = y0 + (y1 - y0) * .52
        q, s = on(base(ym) - .002, ym, .022), on(*pivot, .004)
        d = q - s
        path = curve([s, s + d * .18 + Vector((0, 0, .008)), s + d * .5 + Vector((0, 0, .012)), s + d * .82 + Vector((0, 0, .008)), q], 9)
        k = np.linspace(0, 1, len(path))
        loft(f"wiper_arm_{nm}", ribbon(path, .0240 - .0120 * k ** .8, .0105 - .0045 * k, up), "black_satin", "Trim", True, True, 30)
        revolve(f"wiper_pivot_{nm}", s - up(s) * .004, up(s), [(.0155, -.020), (.0155, .010), (.0125, .0160), (.0001, .0175)], "black_satin", "Trim", 32)


def fin():
    """Aerial fin at the back of the roof, gloss black."""
    rows = []
    z0 = lambda x, y: top_z(x, y)
    for t in np.linspace(0, 1, 26):
        x = 3.205 + .150 * t
        h = .043 * float(np.interp(t, (0, .1, .3, .55, .74, .86, 1), (.03, .22, .52, .84, 1, .93, .35)))
        w = .036 * float(np.interp(t, (0, .15, .5, .8, 1), (.12, .62, 1, .95, .75)))
        sec = [(-1, -.003), (-.86, .10), (-.62, .42), (-.46, .88), (-.36, 1), (.36, 1), (.46, .88), (.62, .42), (.86, .10), (1, -.003)]
        rows.append([Vector((x + .012 * q * (t > .7), a * w, z0(x, a * w) - .001 + h * max(q, 0))) for a, q in sec])
    loft("aerial_fin", rows, "trim", "Trim", False, True, 40)
