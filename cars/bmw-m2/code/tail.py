"""Rear of the M2: lamps, boot lid with its lip, bumper with side pockets, diffuser and the four exhaust tips."""
import math

import numpy as np
from mathutils import Vector

from badges import model_badge, number_plate, roundel
from nose import sensor
from shape import *  # noqa: F403

LENS = [(4.440, .467, .831), (4.418, .510, .855), (4.369, .587, .886), (4.285, .668, .902), (4.236, .708, .885), (4.186, .757, .857), (4.153, .798, .824), (4.175, .809, .779), (4.206, .807, .735), (4.257, .769, .737), (4.339, .680, .737), (4.432, .538, .740), (4.440, .487, .781)]
BAND = [(4.435, .468, .828), (4.359, .618, .848), (4.299, .662, .886), (4.237, .736, .843), (4.246, .763, .774), (4.268, .746, .771), (4.260, .728, .824), (4.303, .673, .858), (4.344, .644, .816), (4.436, .470, .808)]
CLEAR = [(4.427, .500, .790), (4.339, .650, .800), (4.306, .675, .842), (4.266, .722, .818), (4.274, .742, .760), (4.425, .526, .752)]
MARKER = [(4.214, .758, .840), (4.171, .788, .832), (4.187, .803, .779), (4.230, .776, .779)]
POCKET = [(.643, .527), (.655, .585), (.650, .640), (.632, .722), (.602, .742), (.393, .750), (.367, .722), (.425, .520)]  # z, y
WELL = [(-.1, 0), (-.1, .810), (.255, .810), (.296, .715), (.345, .600), (.388, .508), (.437, .494), (.437, 0)]
TAIL = Slant((.74, .66, .15))


def lid_solid(g):
    """Everything behind the rear window and between the lamps, down to the bumper. Rows over height, each a plan section."""
    z_ = (.628, .634, .652, .672, .736, .812, .888, .975, .995, 1.02, 1.30)
    w_ = (.395, .432, .464, .490, .5375, .5640, .5865, .5920, .6050, .6100, .6100)
    front = ((0, 3.990), (.25, 3.985), (.40, 3.970), (.50, 3.946), (.555, 3.915), (.585, 3.893), (.602, 3.930), (.610, 3.975))
    t = np.linspace(-1, 1, 41)
    v = []
    for z, w in zip(z_, w_):
        w, z = w + g, z - g * (z < .65)
        ys = [float(k * w) for k in t]
        v += [(float(np.interp(abs(y) / w * .610, [q[0] for q in front], [q[1] for q in front])) - g, y, z) for y in ys] + [(5., w, z), (5., -w, z)]
    n = len(t) + 2
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(z_) - 1) for j in range(n)]
    return v, f + [tuple(range(n)), tuple(range(len(v) - n, len(v)))]


def cuts(b):
    rim = rounded([TAIL.uv(p) for p in LENS], [.006, .03, .03, .020, .03, .03, .010, .02, .012, .05, .05, .016, .03], 5)
    b.cut(None, None, 0, 0, "tail_lens", "lens_smoke", "Lights", both=True, solid=TAIL.solid(rim), gap=.0016, thick=.0030)
    b.cut(None, None, 0, 0, "boot_lid", "paint", "Body", solid=lid_solid, gap=.0020)
    b.cut(sym(WELL), "x", 3.98, 5)
    pocket = rounded(POCKET, [.018, .05, .05, .014, .012, .010, .014, .03], 6)
    made = b.cut(pocket, "x", 4.0, 5, "bumper_pocket", "paint", "Body", both=True, gap=.0004, thick=.004)
    for o in made:
        o.location.x -= .013
    tow = rounded([(.448, .432), (.500, .452), (.517, .470), (.518, .494), (.448, .490)], [.002, .02, .006, .004, .002], 4)
    b.cut(tow, "x", 4.0, 5, "tow_cover_rear", "paint", "Body", gap=.0005, thick=.005)
    b.cut([(3.79, -.2), (3.79, .645), (3.812, .656), (4.000, .7345), (4.157, .796), (4.25, .800), (5.2, .800), (5.2, -.2)], "y", -1.2, 1.2, "rear_bumper", "paint", "Body", gap=.0012)
    lamps(rim)
    pockets(pocket)
    boot()
    diffuser()
    for s, nm in SIDES:
        for i, (y, z) in enumerate(((.288, .533),)):
            p = on_rear(y, z)
            sensor(f"sensor_rear_{nm}", side_of(p, s), (1, s * .10, 0))
        p = on_side(4.172, .504)
        sensor(f"sensor_rear_side_{nm}", side_of(p, s), side_of((on_side(4.172, .504, .01) - p).normalized(), s))


def lamps(rim):
    """Smoked lens over a black tray: L-shaped red guide, clear lower part with reversing and indicator optics, red marker at the side."""
    pts = resample(rim, .010)
    ring_ = lambda g, d: [TAIL.at(*p, -d) for p in outset(pts, g)]
    both("tail_gasket", *skin([ring_(.0015, .0010), ring_(.0004, .0040), ring_(-.0030, .0044), ring_(-.0040, .0120)]), "black", "Lights", 60)
    cu = TAIL.uv(sum((Vector(p) for p in LENS), Vector()) / len(LENS))
    flat = lambda k, d: [TAIL.at(cu[0] + (p[0] - cu[0]) * k, cu[1] + (p[1] - cu[1]) * k, -d) for p in outset(pts, -.004)]
    rows = [ring_(-.0040, .0050), ring_(-.0060, .0100), flat(.985, .030)]
    both("tail_housing", *skin(rows), "lamp_dark", "Lights", 60)
    both("tail_floor", rows[-1] + [TAIL.at(*cu, -.030)], [(j, (j + 1) % len(pts), len(pts)) for j in range(len(pts))], "lamp_dark", "Lights", 60)

    def block(name, poly, r, front, mat, crown=.0035, rib=None):
        """Moulded light guide: rounded edges, faint ribs on its face."""
        q = resample(rounded([TAIL.uv(p) for p in poly], r, 5), .0035)
        at = lambda g, d: [TAIL.at(*p, -d) for p in outset(q, g)]
        both(f"{name}", *skin([at(0, front + .014), at(0, front + crown), at(-.0008, front + crown * .4), at(-.0026, front)]), mat, "Lights", 50)
        pair_sheet(f"{name}_face", outset(q, -.0026), [], lambda a, c: TAIL.at(a, c, -front + (rib(a, c) if rib else 0)), mat, "Lights", .0032)
    block("tail_guide", BAND, .006, .0060, "lamp_red")
    block("tail_marker", MARKER, .005, .0070, "lamp_red")
    wave = lambda a, c: .0010 * math.sin(a * 900)
    block("tail_clear", CLEAR, .005, .0130, "lamp_smoke", rib=wave)
    # Fine bright line that divides the lower part, and the indicator chevron
    for i, (line, w) in enumerate((([(4.424, .512, .7760), (4.343, .655, .7790), (4.302, .700, .7650), (4.276, .738, .7655)], .0014), ([(4.421, .522, .7630), (4.350, .650, .7650), (4.312, .694, .7535)], .0009))):
        path = rounded_path([TAIL.uv(p) for p in line], .008, .004)
        rows = []
        for j, p in enumerate(path):
            t = (path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)]).normalized()
            n = Vector((-t.y, t.x)) * w
            rows.append([TAIL.at(*(p + n * k), -h) for k, h in ((-1, .016), (-1, .0115), (1, .0115), (1, .016))])
        both(f"tail_line{i + 1}", *skin(rows, True, True), "lamp_satin", "Lights", 40)
    v, f = [], []  # moulded cells of the reversing lamp
    o = [TAIL.uv(p) for p in ((4.300, .690, .826), (4.274, .724, .806), (4.278, .734, .782), (4.318, .682, .792))]
    for i in range(7):
        for j in range(6):
            q = lambda a, b: Vector(o[0]).lerp(Vector(o[1]), a).lerp(Vector(o[3]).lerp(Vector(o[2]), a), b)
            c = [q((i + x) / 7, (j + y) / 6) for x, y in ((.06, .06), (.94, .06), (.94, .94), (.06, .94), (.5, .5))]
            n = len(v)
            v += [TAIL.at(*p, -.0112) for p in c[:4]] + [TAIL.at(*c[4], -.0085)]
            f += [(n + k, n + (k + 1) % 4, n + 4) for k in range(4)]
    both("tail_reversing", v, f, "lens_clear", "Lights", 5)


def pockets(line):
    """Sunken flanks of the bumper: painted step all round, black strip with the reflector and a parking sensor on the outer edge."""
    pts = resample(line, .008)
    edge = [on_rear(y, z) for z, y in pts]
    c = sum(edge, Vector()) / len(edge)
    q = lambda k, d: [Vector((p.x - d, c.y + (p.y - c.y) * k, c.z + (p.z - c.z) * k)) for p in edge]
    both("pocket_step", *skin([q(1.001, 0), q(.998, .0006), q(.991, .0030), q(.985, .0080), q(.982, .0150)]), "paint", "Body", 60)
    on = lambda y, z, h: on_rear(y, z) + Vector((.62, .78, 0)) * h + Vector((-.013, 0, 0))
    strip = rounded([(.697, .625), (.722, .626), (.7385, .597), (.7450, .398), (.722, .374), (.7085, .384)], [.004, .008, .02, .010, .006, .01], 5)
    both("reflector_strip", *skin([[on(y, z, h) for y, z in outset(resample(strip, .006), g)] for g, h in ((0, -.004), (0, .0060), (-.0015, .0080), (-.0030, .0080), (-.0045, .0050))]), "trim", "Lights", 40)
    pair_sheet("reflector_strip_face", outset(resample(strip, .006), -.0045), [], lambda y, z: on(y, z, .0050), "trim", "Lights", .006)
    red = rounded([(.7105, .613), (.7240, .612), (.7330, .592), (.7355, .466), (.7175, .466)], [.002, .004, .006, .002, .002], 4)
    both("reflector", *skin([[on(y, z, h) for y, z in outset(resample(red, .004), g)] for g, h in ((0, .004), (0, .0068), (-.0010, .0076))]), "lamp_red", "Lights", 40)
    pair_sheet("reflector_face", outset(resample(red, .004), -.0010), [], lambda y, z: on(y, z, .0076), "lamp_red", "Lights", .004)
    for s, nm in SIDES:
        p = on(.728, .428, .0052)
        revolve(f"sensor_pocket_{nm}", side_of(p, s), (.62, s * .78, 0), [(.0110, -.002), (.0110, .0020), (.0098, .0026), (.0092, .0012), (.0001, .0016)], "trim", "Trim", 32)


def boot():
    """Badges, plate, the shadowed grip over the plate, and the M lip on the lid."""
    c = on_rear(0, .9060)
    n = Vector((1, 0, .10)).normalized()
    up = Vector((-n.z, 0, n.x))
    roundel("badge_rear", lambda u, v, h: on_rear(u, .9060 + v * .995) + n * h, .0405)
    model_badge("name_boot", lambda u, v, h: Vector((on_rear(.407 + u, .8720 + v).x + h, .407 + u, .8720 + v)), .0215)
    x0 = max(on_rear(y, .7475).x for y in (0, .24)) + .010
    tilt = Vector((-.085, 0, 1)).normalized()
    out = Vector((tilt.z, 0, -tilt.x))
    number_plate("rear", lambda u, v, h: Vector((x0, u, .7475)) + tilt * v + out * h)
    for s, nm in SIDES:
        q = on_rear(s * .115, .8560)
        slab(f"plate_lamp_{nm}", [(q.x - .010, .8545), (q.x + .010, .8545), (q.x + .010, .8595), (q.x - .010, .8595)], "y", s * .115 - .020, s * .115 + .020, "lens_clear", "Lights", .001)
    q = on_rear(.055, .8380)
    revolve("rear_camera", q, (1, 0, -.5), [(.0120, -.004), (.0120, .0060), (.0100, .0085), (.0070, .0080), (.0060, .0065), (.0001, .0085)], "trim", "Trim", 32)
    # Lip: grows out of the lid towards its trailing edge
    ys = np.linspace(-.592, .592, 121)
    rows = []
    for y in ys:
        a = abs(y)
        xt = float(np.interp(a, (0, .15, .30, .40, .48, .54, .575, .592), (4.4330, 4.4270, 4.4060, 4.3830, 4.3530, 4.3180, 4.2880, 4.2700)))
        zt = float(np.interp(a, (0, .15, .30, .40, .48, .54, .575, .592), (1.0590, 1.0575, 1.0500, 1.0400, 1.0260, 1.0100, .9990, .9925)))
        e = 1 - ease((a - .50) / .092)
        g = .15 + .85 * ease((.592 - a) / .060)  # fades into the lid at both ends
        x0 = xt - .020 - .075 * e
        low = on_rear(y, zt - .014 * g - .012 * e)
        base = on_top(x0, y)
        zt = on_top(xt - .012, y).z + .0004 + (max(zt, on_top(xt - .012, y).z + .0012) - on_top(xt - .012, y).z - .0004) * g
        rows.append([base + Vector((0, 0, -.0010)), base + Vector((.010, 0, .0008)), Vector((x0 * .45 + xt * .55, y, on_top(x0 * .45 + xt * .55, y).z + .0040 * e + .0010)), Vector((xt - .010, y, zt - .0010)), Vector((xt - .0015, y, zt)), Vector((xt, y, zt - .0014)), Vector((xt - .0012, y, zt - .0050)), Vector((min(low.x, xt - .002), y, low.z)) + Vector((-.0008, 0, 0))])
    loft("spoiler", rows, "paint", "Aero", False, False, 32)


def diffuser():
    """Gloss black insert with four upright fins and an opening round each pair of pipes."""
    ys = np.concatenate([np.linspace(-.806, -.52, 24), np.linspace(-.51, .51, 121), np.linspace(.52, .806, 24)])
    top = lambda y: float(np.interp(abs(y), (0, .490, .512, .600, .715, .810), (.437, .437, .388, .345, .296, .255)))
    sk = lambda y, z: on_rear(y, z).x
    rows = []
    for y in ys:
        a, t = abs(y), top(y)
        x = sk(y, max(t, .300))
        if a < .5:
            w = ease((a - .196) / .012) * ease((.450 - a) / .012)  # pocket above each pair of pipes
            m = lambda p, q: Vector((x + p[0] + (q[0] - p[0]) * w, y, p[1] + (q[1] - p[1]) * w))
            rows.append([Vector((x - .002, y, t + .001)), Vector((x - .005, y, t - .003)), Vector((x - .013, y, .400)), m((-.0165, .3850), (-.0170, .3820)), m((-.022, .3700), (-.110, .3780)), m((-.038, .3270), (-.170, .3400)), m((-.060, .3130), (-.200, .300)), m((-.110, .3060), (-.210, .270)), Vector((4.22, y, .245)), Vector((3.98, y, .205))])
        else:
            q = min(t - .004, .300)
            rows.append([Vector((x - .002, y, t + .001))] + [Vector((sk(y, max(t + (q - t) * k, .300)) - .004, y, t + (q - t) * k)) for k in (.05, .25, .5, .75, 1)] + [Vector((x - .025, y, q - .012)), Vector((x - .060, y, q - .020)), Vector((4.18, y, min(.235, q - .022))), Vector((3.98, y, min(.205, q - .024)))])
    loft("diffuser", rows, "trim", "Aero", False, False, 35)
    for s, nm in SIDES:
        for i, y in enumerate((.187, .457)):
            x = sk(y, .437)
            side = [(x + .001, .4365), (x + .0035, .4180), (x - .0040, .3700), (x - .0220, .3200), (x - .0480, .2850), (x - .0900, .2780), (x - .1000, .4000), (x - .0500, .4365)]
            slab(f"diffuser_fin{i + 1}_{nm}", rounded(side, [.002, .03, .06, .06, .02, .01, .01, .01], 5), "y", s * y - .0045, s * y + .0045, "trim", "Aero", .0016)


def exhaust():
    """Cross-mounted silencer and four round tips of 100 mm, black as on the standard car."""
    for s, nm in SIDES:
        for i, (y, x) in enumerate(((.2705, 4.523), (.3835, 4.509))):
            o, a = Vector((x, s * y, .2985)), Vector((1, s * -.02, -.035)).normalized()
            revolve(f"exhaust_tip{i + 1}_{nm}", o, a, [(.0470, -.160), (.0500, -.060), (.0500, -.0030), (.0492, .0002), (.0475, .0012), (.0452, .0002), (.0440, -.0040), (.0435, -.055)], "tip", "Body", 72, 50)
            revolve(f"exhaust_inside{i + 1}_{nm}", o, a, [(.0436, -.050), (.0425, -.130), (.0001, -.135)], "soot", "Body", 48, 50)
            tube(f"exhaust_pipe{i + 1}_{nm}", curve([o - a * .150, o - a * .20 + Vector((0, 0, -.004)), Vector((4.27, s * (y * .9), .285))], 6), .036, "steel", "Body", 24)
    rows = []
    for t in np.linspace(-1, 1, 41):
        q = max(.04, 1 - abs(t) ** 14) ** .5
        rib = .0020 * (1 if int((t + 1) * 6) % 2 else 0)
        rows.append([Vector((4.235 + (.125 + rib) * q * math.copysign(abs(x) ** .8, x), t * .520, .268 + (.062 + rib) * q * math.copysign(abs(z) ** .8, z))) for x, z in ring(40, 1)])
    loft("exhaust_silencer", rows, "steel", "Body", True, True, 50)
