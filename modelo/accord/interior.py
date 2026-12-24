"""Dashboard, instruments, centre stack, console with the manual gear lever and the steering wheel."""
import math

import numpy as np
from mathutils import Matrix, Vector

from kit import *  # noqa: F403
from lining import lining
from seats import seats, stitch
from surface import pchip

COL = "Interior"
DRIVER = -.376
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0.), 1.))
LOW = .675  # lower edge of the centre stack
# Silver band: upper and lower edge as (y, z) on the dashboard, then (x, y, z) down to the console
BAND_U = [(.752, .772), (.62, .780), (.48, .785), (.33, .785), (.235, .770), (.160, .722), (.110, .682)]
BAND_L = [(.752, .744), (.62, .750), (.48, .753), (.35, .750), (.262, .722), (.205, .688), (.168, .655)]
SIDE_U = [(1.784, .099, .620), (1.797, .092, .560), (1.832, .087, .517), (1.900, .085, .494), (2.020, .084, .478), (2.200, .084, .468), (2.300, .084, .465)]
SIDE_L = [(1.792, .143, .610), (1.812, .124, .550), (1.850, .112, .500), (1.915, .107, .472), (2.030, .106, .457), (2.200, .106, .448), (2.300, .106, .445)]


# ---------------------------------------------------------------- the dashboard surface
def lip(y):
    """Height of the top and x of the face at the top, with the instrument hood and the centre section."""
    hood = ease((.285 - abs(y - DRIVER)) / .120)
    centre = ease((.270 - abs(y)) / .110)
    return .930 + .040 * hood + .022 * centre * (1 - hood), 1.650 + .055 * hood + .035 * centre * (1 - hood) + .030 * (abs(y) / .75) ** 3


def face_x(y, z):
    hood = ease((.285 - abs(y - DRIVER)) / .120) * ease((z - .80) / .13)
    centre = ease((.270 - abs(y)) / .110)
    return 1.640 + (.945 - z) * .28 + .055 * hood + .052 * centre * (1 - .35 * ease((z - .84) / .09)) + .030 * (abs(y) / .75) ** 3


V = lambda y, z: .27 * (1 - (z - LOW) / (lip(y)[0] - LOW))
front_v = lambda y: -(face_x(y, lip(y)[0]) - (1.185 + .205 * (abs(y) / .70) ** 2.2))


def dash(y, v, h=0.):
    """Point of the dashboard: v runs forward on the top (negative) and down on the face."""
    zt = lip(y)[0]
    xc, r = face_x(y, zt), .045

    def raw(v):
        if v >= 0:
            z = LOW + (.27 - v) / .27 * (zt - LOW)
            return Vector((face_x(y, z), z))
        t = v / front_v(y)
        return Vector((xc + v, zt + (.978 - zt) * ease(t * 1.05)))
    if abs(v) < r:
        t = (v + r) / (2 * r)
        p = raw(-r) * (1 - t) ** 2 + raw(0) * 2 * t * (1 - t) + raw(r) * t * t
    else:
        p = raw(v)
    if h:
        a, b = dash(y, v - .004), dash(y, v + .004)
        n = Vector((-(b.z - a.z), b.x - a.x)).normalized()
        p = p + n * h
    if v < 0:
        p.y = min(p.y, top_z(p.x, y) - .016)
    return Vector((p.x, y, p.y))


on = lambda y, z, h=0.: dash(y, V(y, z), h)
px = lambda x, y: ((x - 649) * .0012, .845 - (y - 250) * .00122)  # drawing coordinates of the centre stack
pxs = lambda pts: [px(*p) for p in pts]
box_px = lambda x0, y0, x1, y1, r=.0015: rounded([px(x0, y1), px(x1, y1), px(x1, y0), px(x0, y0)], r, 4)


def raised(name, poly, h0, h1, mat, bev=.0008, lay=on):
    """Key or plate that follows the surface."""
    rows = [[lay(*p, h0) for p in poly], [lay(*p, h1 - bev) for p in poly], [lay(*p, h1) for p in outset(poly, -bev)]]
    c, size = np.mean(poly, 0), np.max(np.ptp(poly, 0))
    rows += [[lay(*(c + (np.array(p) - c) * k), h1) for p in poly] for k in ((.8, .6, .4, .2, .02) if size > .03 else (.02,))]
    return loft(name, rows, mat, COL, True, False, 40)


def label(name, body, y, z, h, size, mat="mark", lay=on):
    return text(name, body, lambda u, v: lay(y + u, z + v, h), size, mat, COL)


def vent(name, poly, slats, lay=on, depth=.055, tab=True, wheel=None):
    """Air vent: closed duct, frame, horizontal blades, upright vanes behind them and the slider."""
    c = np.mean(poly, 0)
    hole = resample(poly, .008)
    loft(f"{name}_duct", [[lay(*p, h) for p in hole] for h in (.0015, -.004, -depth)] + [[lay(*(c + (np.array(p) - c) * .02), -depth) for p in hole]], "black", COL, True, angle=50)
    loft(f"{name}_frame", [[lay(*p, h) for p in outset(hole, g)] for g, h in ((.0050, -.001), (.0045, .0016), (.0010, .0022), (-.0006, .0004), (-.0008, -.010))], "dark_plastic", COL, True, angle=50)
    lo, hi = np.min(poly, 0), np.max(poly, 0)
    zs = [lo[1] + (hi[1] - lo[1]) * (i + .5) / slats for i in range(slats)]
    bars(f"{name}_blades", outset(poly, -.0006), lambda y, z, d: lay(y, z, -.003 - d), zs, .0024, .017, "dark_plastic", COL, .004, .012)
    for i, y in enumerate(np.linspace(lo[0], hi[0], 7)[1:-1]):
        add(f"{name}_vane{i + 1}", [lay(y, z, h) for z, h in ((lo[1] + .004, -.024), (hi[1] - .004, -.024), (hi[1] - .004, -.045), (lo[1] + .004, -.045))], [(0, 1, 2, 3)], "black_satin", COL)
    if tab:
        z = min(zs, key=lambda q: abs(q - c[1]))
        w = min(.013, (hi[0] - lo[0]) * .28)
        raised(f"{name}_slider", rounded([(c[0] - w, z - .0045), (c[0] + w, z - .0045), (c[0] + w, z + .0045), (c[0] - w, z + .0045)], .002, 4), -.010, .002, "dark_plastic", .001, lay)
    if wheel:
        y, z = wheel
        raised(f"{name}_wheel_slot", rounded([(y - .0045, z - .0165), (y + .0045, z - .0165), (y + .0045, z + .0165), (y - .0045, z + .0165)], .003, 4), -.002, .0008, "black", .0003, lay)
        rows = [[lay(y + dy, z + .0145 * math.sin(a), .0055 * math.cos(a) - .001) for a in np.linspace(-1.5, 1.5, 25)] for dy in (-.003, .003)]
        loft(f"{name}_wheel", rows, "rubber", COL)
        for k, body in ((1, "\u25cb"), (-1, "\u25cf")):
            label(f"{name}_wheel_mark{k + 2}", body, y, z + k * .023, .0006, .0030, lay=lay)


# ---------------------------------------------------------------- dashboard
def dashboard():
    ys = np.linspace(-.752, .752, 49)
    lower = [(y, V(y, z)) for y, z in ((s * a, b) for s, a, b in [(-1, *p) for p in curve2(BAND_U)])]
    outer = [(y, front_v(y)) for y in ys[::-1]] + lower + [(-y, v) for y, v in reversed(lower)]
    hood = [(DRIVER + a, V(DRIVER + a, z)) for a, z in rounded([(-.182, .800), (.186, .800), (.190, .862), (.150, .925), (.060, .9475), (-.060, .9475), (-.150, .925), (-.188, .862)], [.02, .02, .06, .06, .1, .1, .06, .06], 7)]
    bay = rounded([(-.128, .078), (.128, .078), (.150, .030), (.150, -.020), (.128, -.050), (-.128, -.050), (-.150, -.020), (-.150, .030)], .018, 6)
    vl = rounded(pxs([(549, 259), (549, 345), (533, 339), (512, 322), (500, 300), (499, 259)]), [.004, .006, .02, .02, .02, .004], 5)
    vr = [(-y, z) for y, z in vl][::-1]
    side = rounded([(.590, .800), (.690, .798), (.694, .852), (.590, .856)], .008, 5)
    sides = {"R": side, "L": [(-y, z) for y, z in side][::-1]}
    rnd = {nm: [(s * .655 + a, -.105 + b) for a, b in ring(28, .032, .025)] for s, nm in SIDES}
    toV = lambda poly: [(y, V(y, z)) for y, z in resample(poly, .008)]
    slot = box_px(590, 271, 706, 275.5, .001)
    sheet("dash_top", outer, [hood, bay, toV(vl), toV(vr), *(toV(p) for p in sides.values()), *rnd.values(), toV(slot)], lambda y, v: dash(y, v), "dark_plastic", COL, .011)
    # Leather-grain seam that runs along the top, and the demister outlet at the windscreen
    tube("dash_seam", [dash(y, front_v(y) + .085, .0002) for y in np.linspace(-.70, .70, 80)], .0009, "black", COL, 6)
    slab_v = lambda y, d: dash(y, front_v(y) + .030 + d, .0014)
    loft("demister_slot", [[slab_v(y, d) for d in (0, .002, .016, .018)] for y in np.linspace(-.56, .56, 70)], "black", COL)
    for i, y in enumerate(np.linspace(-.56, .56, 57)):
        tube(f"demister_rib{i + 1}", [slab_v(y, d) + Vector((0, 0, .0006)) for d in (0, .018)], .0009, "dark_plastic", COL, 6)
    for s, nm in SIDES:
        o = [dash(y, v, .0018) for y, v in outset(rnd[nm], .003)]
        c = sum(o, Vector()) / len(o)
        loft(f"side_demister_frame_{nm}", [[dash(y, v, h) for y, v in outset(rnd[nm], g)] for g, h in ((.004, -.001), (.003, .0022), (0, .0016), (-.001, -.006))], "dark_plastic", COL, True, angle=50)
        loft(f"side_demister_duct_{nm}", [[dash(y, v, h) for y, v in rnd[nm]] for h in (0, -.02)] + [[c + Vector((0, 0, -.022))] * len(o)], "black", COL, True, angle=50)
        for i in range(6):
            b = -.0205 + .0082 * i
            w = .031 * math.sqrt(max(0, 1 - (b / .025) ** 2))
            if w > .004:
                tube(f"side_demister_bar_{nm}{i + 1}", [dash(s * .655 + a, -.105 + b, -.003) for a in np.linspace(-w, w, 5)], .0014, "dark_plastic", COL, 6)
        vent(f"side_vent_{nm}", sides[nm], 6, wheel=(s * .576, .828))
    vent("centre_vent_L", vl, 9, wheel=px(487, 285))
    vent("centre_vent_R", vr, 9, wheel=(-px(487, 285)[0], px(487, 285)[1]))
    # Box behind the CD slot
    ring_ = resample(slot, .008)
    loft("cd_slot", [[on(*p, h) for p in ring_] for h in (.0002, -.030)] + [[on(*np.mean(slot, 0), -.030)] * len(ring_)], "black", COL, True)
    silver_band()
    lower_dash()
    display(bay)
    cluster(hood)
    stack()


def curve2(pts, n=8):
    return [(p.x, p.y) for p in curve([Vector(q) for q in pts], n)]


def band_paths(s):
    up = [on(y, z, .003) for y, z in BAND_U] + [Vector(p) for p in SIDE_U]
    lo = [on(y, z, .004) for y, z in BAND_L] + [Vector(p) for p in SIDE_L]
    # both edges come from the passenger side, where nothing distorts the face
    put = lambda q: [Vector((p.x, s * p.y, p.z)) for p in curve(q, 10)]
    return put(up), put(lo)


def silver_band():
    for s, nm in SIDES:
        up, lo = band_paths(s)
        rows = []
        for i, (a, b) in enumerate(zip(up, lo)):
            t = (up[min(i + 1, len(up) - 1)] - up[max(i - 1, 0)]).normalized()
            n = t.cross(b - a).normalized()
            n = n if n.dot(Vector((1, 0, .6))) > 0 else -n
            rows.append([a.lerp(b, k) + n * h for k, h in ((0, -.010), (0, -.001), (.03, .0012), (.10, .0026), (.5, .0036), (.90, .0026), (.97, .0012), (1, -.001), (1, -.010))])
        loft(f"dash_band_{nm}", rows, "silver_trim", COL, True, True, 50)


def lower_x(y, z):
    """The beige part starts right behind the lower edge of the band and swells a little below it."""
    a = abs(y)
    ys, zs = [p[0] for p in BAND_L][::-1], [p[1] for p in BAND_L][::-1]
    zb = float(np.interp(a, ys, zs))
    xb = on(a, zb).x if a > .168 else float(np.interp(a, [.112, .124, .143, .168], [1.850, 1.812, 1.792, on(.168, .655).x]))
    return xb + .001 + .026 * math.sin(math.pi * min(1, max(0, (zb - z) / .20))) ** .8 - .055 * ease((.60 - z) / .060)


def lower_dash():
    for s, nm in SIDES:
        L = curve2(BAND_L, 6) + [(p[1], p[2]) for p in SIDE_L[:2]]
        poly = [(s * (y - .007 * ease((.70 - z) / .04)), z + .006) for y, z in L] + [(s * .19, .545), (s * .30, .548), (s * .752, .556)]
        lay = lambda y, z, h=0.: Vector((lower_x(y, z) + h, y, z))
        holes = []
        if s > 0:
            box = rounded([(.222, .580), (.735, .578), (.738, .734), (.37, .734), (.310, .722), (.236, .672)], [.02, .02, .008, .05, .05, .02], 6)
            holes = [box]
            door = outset(box, -.0016)
            latch = rounded([(.300, .680), (.408, .680), (.408, .722), (.300, .716)], .010, 6)
            sheet("glovebox", door, [latch], lambda y, z: lay(y, z, .0015), "beige_plastic", COL, .018)
            loft("glovebox_edge", [[lay(*p, h) for p in resample(door, .012)] for h in (.0015, -.010)], "beige_plastic", COL, True)
            sheet("glovebox_gap", outset(box, .006), [], lambda y, z: lay(y, z, -.012), "black", COL, .04)
            r = resample(latch, .010)
            c = np.mean(latch, 0)
            loft("glovebox_latch_bowl", [[lay(*(c + (np.array(p) - c) * k), h) for p in r] for h, k in ((.0015, 1), (.0025, .97), (0, .95), (-.012, .90), (-.013, .02))], "beige_plastic", COL, True, angle=50)
            raised("glovebox_handle", rounded([(.302, .682), (.368, .682), (.374, .718), (.302, .714)], .008, 6), -.010, .003, "beige_plastic", .0015, lay)
            revolve("glovebox_lock", lay(.326, .699, .003), (1, 0, 0), [(.0085, -.002), (.0085, .0012), (.0072, .0018), (.0001, .0010)], "chrome_satin", COL, 32)
            slab("glovebox_keyhole", rounded([(.703 - .0085, .3252), (.7025, .3252), (.7025, .3268), (.6945, .3268)], .0005, 3), "x", lay(.326, .699, .0042).x, lay(.326, .699, .0050).x, "black", COL, .0001)
        else:
            pack = rounded([(-.735, .652), (-.560, .652), (-.560, .738), (-.735, .738)], .012, 6)
            holes = [pack]
            switch_pack(pack, lay)
            col = [(DRIVER + a, z) for a, z in rounded([(-.075, .600), (.075, .600), (.085, .80), (-.085, .80)], .02, 5)]
            holes.append(clip(col, (-1, .7455)[::1], (-2, .7455)))
        sheet(f"dash_lower_{nm}", poly, holes, lay, "beige_plastic", COL, .016)
        ys = np.linspace(.19, .752, 24)
        loft(f"dash_underside_{nm}", [[Vector((x, s * y, z)) for x, z in ((lower_x(y, .55), .55), (1.60, .545), (1.40, .560), (1.24, .60))] for y in ys], "dark_plastic", COL)
    slab("column_opening", [(.585, DRIVER - .095), (.585, DRIVER + .095), (.80, DRIVER + .095), (.80, DRIVER - .095)], "x", 1.66, 1.664, "black", COL, .001)


def switch_pack(pack, lay):
    loft("switch_pack_frame", [[lay(*p, h) for p in outset(pack, g)] for g, h in ((.002, -.002), (.001, .002), (-.002, .003), (-.003, -.004))], "dark_plastic", COL, True, angle=50)
    sheet("switch_pack_back", outset(pack, .002), [], lambda y, z: lay(y, z, -.003), "black", COL, .03)
    names = iter((("washer", "WASH"), ("park", "P"), ("vsa", "VSA OFF"), ("blank1", ""), ("blank2", ""), ("blank3", "")))
    for j in range(2):
        for i in range(3):
            n, t = next(names)
            y, z = -.704 + i * .0565, .7165 - j * .0425
            raised(f"switch_{n}", rounded([(y - .026, z - .019), (y + .026, z - .019), (y + .026, z + .019), (y - .026, z + .019)], .003, 4), -.003, .004, "button", .0012, lay)
            if t:
                label(f"switch_{n}_text", t, y, z, .0045, .0055, lay=lay)


# ---------------------------------------------------------------- display on top of the dashboard
def display(bay):
    c = Vector((1.600, 0, .8945))  # the panel stands deep inside the hood
    t, up = Vector((.22, 0, 1)).normalized() * -1, None
    up = Vector((-.24, 0, 1)).normalized()
    n = Vector((up.z, 0, -up.x))
    P = lambda y, z, h=0.: c + Vector((0, y, 0)) + up * z + n * h
    ring_ = resample(bay, .010)
    inner = []
    for y, v in ring_:
        inner.append(P(y * .80, max(-.042, min(.034, -(v - .014) * .62)), 0))
    outer = [dash(y, v, .0004) for y, v in ring_]
    loft("display_hood", [[dash(y, v, .0004) for y, v in outset(ring_, .004)], outer, [a.lerp(b, .06) - Vector((0, 0, .002)) for a, b in zip(outer, inner)], [a.lerp(b, .5) for a, b in zip(outer, inner)], inner], "black_satin", COL, True, angle=50)
    m = sum(inner, Vector()) / len(inner)
    loft("display_surround", [inner, [m] * len(inner)], "black_satin", COL, True)
    q = lambda name, y0, z0, y1, z1, h, mat, r=.002: raised(name, rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r, 4), h - .002, h, mat, .0004, P)
    q("display_screen", -.092, -.031, .092, .027, .0040, "screen", .004)
    say = lambda name, body, y, z, s, a="CENTER": text(name, body, lambda u, v: P(y + u, z + v, .0046), s, "screen_text", COL, a)
    say("display_clock", "12:45", -.060, .016, .0085)
    say("display_source", "FM1", -.062, .001, .0060)
    say("display_station", "ANTENA 1", .012, .012, .0075)
    say("display_freq", "95.7 MHz", .012, -.001, .0065)
    say("display_temp_L", "21.0\u00b0", -.066, -.020, .0085)
    say("display_temp_R", "21.0\u00b0", .066, -.020, .0085)
    say("display_auto", "AUTO", 0, -.020, .0060)
    say("display_airbag", "PASSENGER\nAIRBAG", .066, .0165, .0026)
    for i, y in enumerate((-.066, .066)):
        ribbons(f"display_box{i + 1}", [[(y - .019, -.0275), (y + .019, -.0275), (y + .019, -.0125), (y - .019, -.0125), (y - .019, -.0275)]], lambda u, v: P(u, v, .0046), .0005, "screen_text", COL, .001)


# ---------------------------------------------------------------- instruments
def cluster(hood):
    o = Vector((1.632, DRIVER, .872))
    up = Vector((-.30, 0, 1)).normalized()
    n = Vector((up.z, 0, -up.x))
    P = lambda u, v, h=0.: o + Vector((0, u, 0)) + up * v + n * h
    ring_ = resample(hood, .010)
    outer = [dash(y, v, .0004) for y, v in ring_]
    inner = [P((p.y - DRIVER) * .97, max(-.066, min(.068, (p.z - .872) * .92)), 0) for p in outer]
    loft("cluster_hood", [[dash(y, v, .0004) for y, v in outset(ring_, .004)], outer, [a.lerp(b, .08) for a, b in zip(outer, inner)], [a.lerp(b, .5) for a, b in zip(outer, inner)], inner], "black_satin", COL, True, angle=50)
    m = sum(inner, Vector()) / len(inner)
    loft("cluster_plate", [inner, [m] * len(inner)], "black", COL, True)
    big = (("tacho", -.064, 6, 1, 6, .04, ("0", "1", "2", "3", "4", "5", "6"), 1), ("speedo", .064, 13, 2, 13, 0., tuple(str(k * 20) for k in range(14)), 1))
    for name, u, count, minor, top, value, labels, _ in big:
        dial(name, lambda a, b, h, u=u: P(u + a, b - .004, h), .0585, labels, value, name == "tacho")
    for name, u, a, b, val in (("temp", -.137, "C", "H", .45), ("fuel", .137, "E", "F", .72)):
        small(name, lambda p, q, h, u=u: P(u + p, q - .026, h), .032, a, b, val)
    for i, (u, v, body, mat) in enumerate(((-.128, .030, "\u25c4", "lamp_dark"), (.128, .030, "\u25ba", "lamp_dark"), (0, .044, "ABS", "lamp_dark"), (0, .034, "VSA", "lamp_dark"))):
        text(f"cluster_lamp{i + 1}", body, lambda a, b, u=u, v=v: P(u + a, v + b, .002), .0042, mat, COL)


def polar(lay, r, a, h):
    return lay(r * math.sin(a), r * math.cos(a), h)  # a clockwise from the top


def arc(name, lay, r0, r1, a0, a1, mat, h):
    t = np.linspace(a0, a1, max(3, int(abs(a1 - a0) / .06) + 2))
    return loft(name, [[polar(lay, r, a, h) for r in (r0, r1)] for a in t], mat, COL)


def dial(name, lay, r, labels, value, red):
    A0, A1 = math.radians(-128), math.radians(128)
    full = np.linspace(0, 2 * math.pi, 97)
    loft(f"{name}_ring", [[polar(lay, q, a, h) for q, h in ((r + .003, .000), (r + .0025, .006), (r + .0005, .0085), (r - .0045, .0060), (r - .0065, .0020))] for a in full], "silver_trim", COL, angle=50)
    sheet(f"{name}_face", ring(72, r - .0050), [], lambda a, b: lay(a, b, .0022), "gauge", COL, .02)
    k = len(labels) - 1
    for i, t in enumerate(labels):
        a = A0 + (A1 - A0) * i / k
        arc(f"{name}_tick{i}", lay, r - .0145, r - .0068, a - .012, a + .012, "gauge_text", .0026)
        c = (r - .0205) * math.sin(a), (r - .0205) * math.cos(a)
        text(f"{name}_number{i}", t, lambda u, v: lay(c[0] + u, c[1] + v, .0026), .0066 if red else .0050, "gauge_text", COL)
        for j in range(1, 5 if i < k else 0):
            b = a + (A1 - A0) / k * j / 5
            arc(f"{name}_minor{i}{j}", lay, r - .0110, r - .0070, b - .005, b + .005, "gauge_text", .0026)
    if red:
        arc("tacho_red", lay, r - .0100, r - .0068, A0 + (A1 - A0) * 5 / 6, A1, "gauge_red", .0028)
        text("tacho_unit", "x1000r/min", lambda u, v: lay(u, .020 + v, .0026), .0034, "gauge_text", COL)
    else:
        text("speedo_unit", "km/h", lambda u, v: lay(u, .020 + v, .0026), .0040, "gauge_text", COL)
        raised("speedo_info", rounded([(-.018, -.036), (.018, -.036), (.018, -.020), (-.018, -.020)], .002, 4), .001, .0030, "screen", .0003, lay)
        text("speedo_odometer", "124680 km", lambda u, v: lay(u, -.0245 + v, .0034), .0038, "screen_text", COL)
        text("speedo_trip", "A 318.4", lambda u, v: lay(u, -.0315 + v, .0034), .0032, "screen_text", COL)
    arc(f"{name}_inner_ring", lay, r * .50, r * .515, 0, 2 * math.pi, "gauge_blue", .0026)
    a = A0 + (A1 - A0) * value
    d, e = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a)))
    at = lambda q, w, h: lay(*(d * q + e * w), h)
    add(f"{name}_needle", [at(.004, -.0014, .0070), at(.004, .0014, .0070), at(r - .013, .0005, .0070), at(r - .013, -.0005, .0070), at(.004, 0, .0084), at(r - .013, 0, .0076)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], "needle", COL)
    loft(f"{name}_hub", [[lay(q * x, q * y, h) for x, y in ring(40, 1)] for q, h in ((.0110, .0022), (.0108, .0085), (.0095, .0100), (.0002, .0102))], "black_satin", COL, True)


def small(name, lay, r, lo, hi, value):
    full = np.linspace(-2.35, 2.35, 60)
    loft(f"{name}_ring", [[polar(lay, q, a, h) for q, h in ((r + .002, -.002), (r + .0015, .003), (r, .0045), (r - .003, .0030), (r - .004, .0006))] for a in full], "silver_trim", COL, angle=50)
    sheet(f"{name}_face", ring(48, r - .003), [], lambda a, b: lay(a, b, .0008), "gauge", COL, .02)
    s = 1 if name == "fuel" else -1
    A = lambda t: s * (math.radians(150) - math.radians(120) * t)
    for i in range(5):
        arc(f"{name}_tick{i}", lay, r - .0085, r - .0045, A(i / 4) - .02, A(i / 4) + .02, "gauge_text", .0012)
    for t, body in ((0, lo), (1, hi)):
        c = (r - .0135) * math.sin(A(t)), (r - .0135) * math.cos(A(t))
        text(f"{name}_{body}", body, lambda u, v: lay(c[0] + u, c[1] + v, .0012), .0046, "gauge_text", COL)
    a = A(value)
    d, e = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a)))
    add(f"{name}_needle", [lay(*(d * q + e * w), .0036) for q, w in ((0, -.001), (0, .001), (r - .009, .0004), (r - .009, -.0004))], [(0, 1, 2, 3)], "needle", COL)
    loft(f"{name}_hub", [[lay(q * x, q * y, h) for x, y in ring(28, 1)] for q, h in ((.0055, .0008), (.0053, .0042), (.0002, .0050))], "black_satin", COL, True)


# ---------------------------------------------------------------- centre stack
def knob(name, c, r, tall, ring_r, lay=on):
    """Round control: dark skirt, bright ring, dark cap."""
    disc = lambda q, h: [lay(c[0] + q * x, c[1] + q * y, h) for x, y in ring(56, 1)]
    loft(f"{name}_skirt", [disc(q, h) for q, h in ((r * 1.26, -.001), (r * 1.22, .0022), (r * 1.05, .0032), (r, .004), (r * .97, tall - .002))], "dark_plastic", COL, True, angle=50)
    loft(f"{name}_ring", [disc(q, h) for q, h in ((r * .98, tall - .003), (r * .97, tall), (r * .90, tall + .0016), (ring_r, tall + .0008), (ring_r * .98, tall - .001))], "chrome_satin", COL, True, angle=50)
    loft(f"{name}_cap", [disc(q, h) for q, h in ((ring_r, tall - .001), (ring_r * .96, tall + .0004), (ring_r * .5, tall + .0010), (.0002, tall + .0011))], "button", COL, True, angle=50)


def key(name, body, x0, y0, x1, y1, h=.0016, size=.0032, mat="button", r=.0012):
    poly = box_px(x0, y0, x1, y1, r)
    raised(name, poly, -.001, h, mat, .0005)
    if body:
        y, z = px((x0 + x1) / 2, (y0 + y1) / 2)
        label(f"{name}_text", body, y, z, h + .0004, size)


def stack():
    label("stack_title", "Premium Audio System", *px(649, 262), .0004, .0042)
    key("key_title", "TITLE", 562, 268, 580, 276, size=.0024)
    key("key_eject", "\u25b2", 717, 268, 735, 276, size=.0026)
    cols = [562, 588, 613, 638, 663, 687, 711, 736]
    top_, low_ = ("FM", "AM", "", "", "CD", "AUX", "CLOCK"), ("1", "2", "3", "", "4", "5", "6")
    spans = [(562, 586), (587, 611), (612, 636), (661, 685), (686, 710), (711, 735)]
    for i, ((a, b), t, u) in enumerate(zip(spans, ("FM", "AM", "CD", "CD-C", "AUX", "CLOCK"), "123456")):
        key(f"key_source{i + 1}", t, a, 280, b, 288.5, size=.0030)
        key(f"key_preset{i + 1}", u, a, 291.5, b, 299.5, size=.0030)
    for nm, a, b in (("L", 562, 636), ("R", 661, 735)):
        raised(f"key_line_{nm}", box_px(a, 289.4, b, 290.7, .0004), 0, .0020, "chrome_satin", .0003)
    knob("volume_knob", px(648.5, 287), .0112, .013, .0074)
    label("volume_text", "VOL", *px(648.5, 287), .0146, .0024)
    key("key_category", "\u25c4  FOLDER  \u25ba", 563, 305, 608, 315, size=.0028)
    key("key_skip", "\u25c4\u25c4  SKIP  \u25ba\u25ba", 688, 305, 735, 315, size=.0028)
    key("key_scan", "SCAN", 564, 321, 589, 345, size=.0030, r=.003)
    key("key_return", "RETURN", 595, 321, 621, 345, .0030, .0026, r=.003)
    key("key_setup", "SETUP", 676, 321, 702, 345, .0030, .0026, r=.003)
    key("key_asel", "A.SEL", 708, 321, 733, 345, size=.0030, r=.003)
    knob("select_knob", px(648.5, 328), .0262, .021, .0175)
    label("select_text", "SEL", *px(648.5, 325), .0226, .0045)
    label("enter_text", "ENTER", *px(648.5, 331.5), .0226, .0045)
    key("hazard_switch", "", 624, 364, 673, 377, .0024, mat="lamp_red", r=.002)
    c = px(648.5, 370.5)
    ribbons("hazard_symbol", [[(-.0052, -.0035), (0, .0052), (.0052, -.0035), (-.0052, -.0035)], [(-.0024, -.0019), (0, .0022), (.0024, -.0019), (-.0024, -.0019)]], lambda u, v: on(c[0] + u, c[1] + v, .0029), .0007, "mark", COL, .0004)
    # Shut lines between the audio unit and the vents
    for s, nm in SIDES:
        line = curve([Vector((s * a, z, 0)) for a, z in ((.0985, .846), (.0980, .780), (.0960, .735), (.0905, .690))], 8)
        tube(f"stack_line_{nm}", [on(p.x, p.y, 0) for p in line], .0008, "black", COL, 6)
    tube("stack_line_top", [on(y, .847 - .002 * (y / .2) ** 2, 0) for y in np.linspace(-.205, .205, 40)], .0008, "black", COL, 6)
    climate()


def climate():
    """Lower part of the stack: climate controls, storage lid and the step down to the console."""
    prof = [(1.777, .679), (1.766, .674), (1.768, .668), (1.773, .622), (1.768, .616), (1.762, .612), (1.766, .560), (1.772, .530), (1.784, .518), (1.802, .513)]
    U = [(1.78, .110, .682)] + SIDE_U
    wide = lambda z: float(np.interp(z, [p[2] for p in U[::-1]], [p[1] for p in U[::-1]])) + .004
    loft("stack_lower", [[Vector((x, k * wide(z), z)) for k in np.linspace(-1, 1, 13)] for x, z in prof], "dark_plastic", COL, angle=30)
    lay = lambda y, z, h=0.: Vector((1.768 + (.668 - z) * .11 + h, y, z))
    key_ = lambda name, body, y0, z0, y1, z1, h=.0022, mat="button", size=.0032: (raised(name, rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], .0015, 4), -.002, h, mat, .0006, lay), body and label(f"{name}_text", body, (y0 + y1) / 2, (z0 + z1) / 2, h + .0004, size, lay=lay))
    for s, nm in SIDES:
        y = s * .0790
        raised(f"temp_well_{nm}", rounded([(y - .0125, .627), (y + .0125, .627), (y + .0125, .663), (y - .0125, .663)], .003, 4), -.004, .0008, "black", .0003, lay)
        for k, body in ((1, "\u25b2"), (-1, "\u25bc")):
            z = .645 + k * .0085
            key_(f"temp_{'up' if k > 0 else 'down'}_{nm}", body, y - .0105, z - .0075, y + .0105, z + .0075, .0034, size=.0030)
        raised(f"temp_bar_{nm}", rounded([(y - .0105, .6440), (y + .0105, .6440), (y + .0105, .6460), (y - .0105, .6460)], .0005, 3), 0, .0052, "chrome_satin", .0004, lay)
        for j, (a, b) in enumerate((("AUTO", "OFF"), ("DUAL", "\u21ba")) if s < 0 else (("\u2593", "REAR"), ("A/C", "MODE"))):
            yc = s * (.0215 + .0225 * (1 - j if s < 0 else j) + .010)
            key_(f"climate_{nm}{j + 1}a", {"\u2593": "FRONT"}.get(a, a), yc - .0108, .6465, yc + .0108, .661, size=.0031)
            key_(f"climate_{nm}{j + 1}b", {"\u21ba": "RECIRC"}.get(b, b), yc - .0108, .629, yc + .0108, .6435, size=.0031 if len(b) < 6 else .0026)
    disc = lambda q, h: [lay(q * x, .645 + q * 1.35 * y, h) for x, y in ring(48, 1)]
    loft("fan_rocker", [disc(q, h) for q, h in ((.0125, -.002), (.0125, .003), (.0115, .0044), (.006, .0036), (.0002, .0034))], "button", COL, True, angle=50)
    loft("fan_rocker_ring", [disc(q, h) for q, h in ((.0140, -.001), (.0138, .0018), (.0128, .0018), (.0127, -.001))], "chrome_satin", COL, True, angle=50)
    for k, body in ((1, "+"), (-1, "\u2013"), (0, "FAN")):
        label(f"fan_text{k + 2}", body, 0, .645 + k * .010, .0050, .0032, lay=lay)
    # Lid of the storage box, with a bright line on its edge
    q = lambda y, z, h=0.: Vector((1.764 + (.612 - z) * .11 + h, y, z))
    raised("storage_lid", rounded([(-.085, .537), (.085, .537), (.092, .606), (-.092, .606)], .006, 5), -.004, .0035, "dark_plastic", .0012, q)
    raised("storage_mark", rounded([(-.018, .5425), (.018, .5425), (.018, .5445), (-.018, .5445)], .0006, 3), .002, .0042, "chrome_satin", .0003, q)


# ---------------------------------------------------------------- console
TOP = [(1.79, .513), (1.832, .510), (1.900, .490), (2.020, .474), (2.200, .464), (2.300, .461), (2.70, .455)]
CTOP = pchip(*(np.array(k) for k in zip(*TOP)), np.linspace(1.79, 2.70, 400))
ctop = lambda x: float(np.interp(x, np.linspace(1.79, 2.70, 400), CTOP))
con = lambda x, y, h=0.: Vector((x, y, ctop(x) + h))


def console():
    half = lambda x: float(np.interp(x, [1.79, 1.832, 1.9, 2.02, 2.3, 2.70], [.093, .089, .087, .086, .086, .094]))
    boot = rounded([(1.945, -.043), (2.085, -.041), (2.085, .055), (1.945, .057)], .024, 7)
    cup = rounded([(2.185, -.026), (2.345, -.026), (2.345, .078), (2.185, .078)], .008, 5)
    brake = rounded([(2.115, -.080), (2.345, -.080), (2.345, -.036), (2.115, -.036)], .012, 5)
    xs = np.linspace(1.795, 2.62, 34)
    outer = [(x, half(x)) for x in xs] + [(x, -half(x)) for x in xs[::-1]]
    sheet("console_top", outer, [boot, cup, brake], con, "piano", COL, .016)
    for s, nm in SIDES:
        # Beige flank from the band down to the carpet, forward to the firewall and back to the rear seats
        rows = []
        L = [Vector(p) for p in curve([Vector(q) for q in SIDE_L], 6)] + [Vector((x, .106, .443)) for x in (2.40, 2.50, 2.60, 2.70)]
        for p in L:
            rows.append([Vector((p.x, s * (p.y - .004), p.z + .003)), Vector((p.x, s * (p.y - .001), p.z - .012)), Vector((p.x, s * (p.y + .004), (p.z + .30) / 2)), Vector((p.x, s * (p.y + .008), .24))])
        loft(f"console_side_{nm}", rows, "beige_plastic", COL, angle=50)
        rows = [[Vector((x, s * w, z)) for x in np.linspace(1.24, 1.792, 10)] for z, w in ((.24, .151), (.45, .147), (.613, .139))]
        loft(f"console_front_{nm}", rows, "beige_plastic", COL, angle=50)
        # Fill behind the band where the gloss panel has ended
        loft(f"console_rear_rail_{nm}", [[Vector((x, s * .086, ctop(x) + .001)), Vector((x, s * .096, ctop(x) + .003)), Vector((x, s * .106, .4435))] for x in np.linspace(2.296, 2.70, 8)], "beige_plastic", COL)
        # Seat heater switch
        raised(f"seat_heater_{nm}", rounded([(1.900, s * .063 - .0125), (1.936, s * .063 - .0125), (1.936, s * .063 + .0125), (1.900, s * .063 + .0125)], .003, 4), -.002, .0032, "button", .001, con)
        for t, dx in (("HI", -.010), ("LO", .011)):
            text(f"seat_heater_{t.lower()}_{nm}", t, lambda u, v, dx=dx: con(1.918 + dx - v, s * .063 + u, .0036), .0040, "mark", COL)
        ribbons(f"seat_heater_symbol_{nm}", [[(-.004 + k * .004, -.003), (-.003 + k * .004, -.001), (-.005 + k * .004, .001), (-.004 + k * .004, .003)] for k in range(3)], lambda u, v: con(1.9185 - v, s * .063 + u, .0036), .0007, "mark", COL, .001)
        # Small lids at the foot of the stack
        raised(f"console_lid_{nm}", rounded([(1.812, s * .044 - .038), (1.880, s * .044 - .037), (1.880, s * .044 + .037), (1.812, s * .044 + .038)], .003, 4), -.001, .0034, "dark_plastic", .0008, con)
        raised(f"console_lid_line_{nm}", rounded([(1.868, s * .044 - .016), (1.871, s * .044 - .016), (1.871, s * .044 + .016), (1.868, s * .044 + .016)], .0008, 3), .001, .0042, "chrome_satin", .0003, con)
    gear(boot)
    cup_holder(cup)
    handbrake(brake)
    armrest()


def gear(boot):
    c = Vector(np.mean(boot, 0))
    grow = lambda k: [tuple(c + (Vector(p) - c) * k) for p in boot]
    loft("gear_ring", [[con(*p, h) for p in grow(k)] for k, h in ((1.07, -.001), (1.065, .0040), (1.03, .0060), (.985, .0050), (.96, -.002))], "chrome_satin", COL, True, angle=50)
    base, axis = con(c.x + .002, .007, 0), Vector((.14, 0, 1)).normalized()
    neck = base + axis * .098
    m, rows = 96, []
    R = resample(boot, .1)
    ang = sorted((math.atan2(p[1] - c.y, p[0] - c.x), p) for p in resample(boot, .003))
    A, Px, Py = [q[0] for q in ang], [q[1][0] for q in ang], [q[1][1] for q in ang]
    for t in np.linspace(0, 1, 34):  # leather cover that falls in soft folds
        row = []
        for i in range(m):
            a = -math.pi + 2 * math.pi * i / m
            rim_ = Vector((float(np.interp(a, A, Px, period=2 * math.pi)), float(np.interp(a, A, Py, period=2 * math.pi))))
            e = rim_.lerp(Vector((neck.x, neck.y)) + Vector((math.cos(a), math.sin(a))) * .0155, 1 - (1 - t) ** 1.9)
            q = Vector((neck.x, neck.y)).lerp(c, 1 - t)
            fold = 1 + (.10 * math.sin(math.pi * min(1, t * 1.15)) ** 1.4) * (math.cos(4 * a + .8 + 1.6 * t) + .45 * math.cos(9 * a + 2.0))
            e = q + (e - q) * fold
            z = ctop(c.x) - .001 + (.012 * math.sin(math.pi * min(1, t * 4)) if t < .25 else 0) + (neck.z - .010 - ctop(c.x)) * t ** 1.25
            row.append(Vector((e.x, e.y, z)))
        rows.append(row)
    loft("gear_boot", rows, "dark_leather", COL, True, True, 80)
    revolve("gear_collar", neck, axis, [(.0165, -.014), (.0172, -.010), (.0165, -.004), (.0135, -.001), (.0135, .006), (.0150, .008), (.0150, .014)], "black_satin", COL, 48)
    k = neck + axis * .014
    revolve("gear_collar_ring", k, axis, [(.0150, -.001), (.0165, .001), (.0165, .006), (.0150, .008)], "chrome_satin", COL, 48)
    revolve("gear_knob", k, axis, [(.0150, .006), (.0185, .012), (.0222, .024), (.0243, .038), (.0248, .050), (.0244, .056)], "dark_leather", COL, 64)
    revolve("gear_knob_cap", k, axis, [(.0245, .055), (.0248, .058), (.0240, .066), (.0205, .0725), (.0140, .0765), (.0060, .0780), (.0003, .0782)], "chrome_satin", COL, 64, 50)
    for i in (-1, 1):
        stitch(f"gear_knob_stitch{i + 2}", [k + axis * h + Vector((r * math.cos(b), r * math.sin(b), 0)) for h, r in ((.012, .0190), (.024, .0227), (.038, .0248), (.050, .0253)) for b in (math.pi / 2 * i,)], .0035, .002, .0005)
    dome = lambda u, v, h=0.: k + axis * (.0783 - 9.0 * (u * u + v * v) + h) + Vector((-v, u, .14 * v))
    ribbons("gear_pattern", [[(x, -.0065), (x, .0065)] for x in (-.0070, 0, .0070)] + [[(-.0070, 0), (.0125, 0), (.0125, -.0060)]], lambda u, v: dome(u - .002, v, .0003), .0009, "black", COL, .0005)
    for body, u, v in (("1", -.007, .0100), ("3", 0, .0100), ("5", .007, .0100), ("2", -.007, -.0100), ("4", 0, -.0100), ("6", .007, -.0100), ("R", .0130, -.0090)):
        text(f"gear_number_{body}", body, lambda a, b, u=u, v=v: dome(u + a - .002, v + b, .0003), .0040, "black", COL)


def cup_holder(cup):
    r = resample(cup, .012)
    loft("cup_well", [[con(*p, h) for p in r] for h in (.0005, -.055)] + [[con(2.265, .026, -.055)] * len(r)], "black_satin", COL, True, angle=50)
    loft("cup_well_rim", [[con(*p, h) for p in outset(r, g)] for g, h in ((.003, 0), (.002, .0022), (-.001, .0022), (-.002, -.002))], "chrome_satin", COL, True, angle=50)
    for i, (x, y) in enumerate(((2.226, .026), (2.306, .026))):
        disc = lambda q, h: [con(x + q * a, y + q * b, h) for a, b in ring(48, 1)]
        loft(f"cup_ring{i + 1}", [disc(q, h) for q, h in ((.0385, -.050), (.0385, -.010), (.0370, -.007), (.0352, -.010), (.0345, -.050))], "dark_plastic", COL, True, angle=50)
        for j in range(3):
            a = j * 2.094 + .5
            tube(f"cup_grip{i + 1}{j + 1}", [con(x + q * math.cos(a), y + q * math.sin(a), h) for q, h in ((.0365, -.012), (.029, -.018), (.0365, -.034))], .004, "rubber", COL, 8)
    # Sliding cover, half open towards the armrest
    rows = [[con(x, y, h) for y, h in ((-.0245, .000), (-.0225, .0030), (.0745, .0030), (.0765, .000))] for x in np.linspace(2.290, 2.345, 8)]
    loft("cup_cover", rows, "dark_plastic", COL, angle=40)


def handbrake(slot):
    r = resample(slot, .012)
    loft("handbrake_slot", [[con(*p, h) for p in r] for h in (.0005, -.050)] + [[con(2.23, -.058, -.050)] * len(r)], "black", COL, True, angle=50)
    loft("handbrake_slot_rim", [[con(*p, h) for p in outset(r, g)] for g, h in ((.003, 0), (.002, .0018), (-.002, .0010))], "dark_plastic", COL, True, angle=50)
    path = curve([Vector(p) for p in ((2.345, -.058, .425), (2.300, -.058, .468), (2.235, -.058, .497), (2.150, -.058, .515), (2.085, -.058, .531), (2.035, -.058, .548))], 10)
    rows, over = [], []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        up = Vector((t.z, 0, -t.x))
        up = up if up.z > 0 else -up
        k = i / (len(path) - 1)
        w, h = .0125 + .0025 * math.sin(math.pi * k), .0165 - .003 * k
        if k > .97:
            w, h = w * .75, h * .75
        rows.append([p + Vector((0, math.copysign(abs(a) ** .75, a) * w, 0)) + up * math.copysign(abs(b) ** .75, b) * h for a, b in ring(32, 1)])
        if .10 < k < .955:
            over.append([p + Vector((0, a * (w + .0008), 0)) + up * (b * h + .0012) for a, b in ((-1.0, .15), (-.98, .60), (-.80, .93), (-.4, 1.02), (.4, 1.02), (.80, .93), (.98, .60), (1.0, .15))])
    loft("handbrake_lever", rows, "dark_leather", COL, True, True, 70)
    solidify(loft("handbrake_trim", over, "silver_trim", COL, angle=60), .0012, 1)
    d = (path[-1] - path[-3]).normalized()
    revolve("handbrake_button", path[-1] - d * .002, d, [(.0062, 0), (.0062, .010), (.0050, .012), (.0002, .0125)], "chrome_satin", COL, 32)


def armrest():
    lid = rounded([(2.350, -.088), (2.350, .088), (2.650, .092), (2.650, -.092)], .030, 8)
    c = Vector(np.mean(lid, 0))
    z = lambda x: .586 - .030 * ease((2.42 - x) / .08) * .5
    put = lambda q, h: Vector((*q, z(q[0]) + h + .006 * (1 - (q[1] / .09) ** 2) * (h > .04)))
    rows = [[put(c + (Vector(p) - c) * k, h) for p in lid] for h, k in ((0, .94), (.005, .985), (.020, 1.0), (.040, .99), (.050, .955), (.0555, .88), (.058, .6), (.0585, .25), (.0585, .01))]
    loft("armrest", rows, "beige_leather", COL, True, True, 80)
    for g in (.93, .905):
        stitch(f"armrest_stitch{int(g * 1000)}", [Vector((*(c + (Vector(p) - c) * g), z(p[0]) + .0545 + .006 * (1 - (p[1] * g / .09) ** 2))) for p in resample(lid + lid[:1], .01)])
    slab("armrest_box", rounded([(2.372, -.082), (2.372, .082), (2.66, .087), (2.66, -.087)], .012, 5), "z", .40, .584, "beige_plastic", COL, .004)
    slab("armrest_latch", rounded([(2.345, -.018), (2.345, .018), (2.358, .018), (2.358, -.018)], .003, 4), "z", .572, .586, "beige_plastic", COL, .002)
    # Rear end of the console with vents for the back seats
    slab("console_tail", rounded([(2.60, -.094), (2.60, .094), (2.745, .090), (2.745, -.090)], .02, 6), "z", .24, .560, "beige_plastic", COL, .008)
    lay = lambda y, zz, h=0.: Vector((2.7455 + h, y, zz))
    raised("rear_console_panel", rounded([(-.072, .435), (.072, .435), (.072, .525), (-.072, .525)], .008, 5), -.002, .0024, "dark_plastic", .001, lay)
    for s, nm in SIDES:
        p = rounded([(s * .036 - .029, .475), (s * .036 + .029, .475), (s * .036 + .029, .517), (s * .036 - .029, .517)], .004, 4)
        vent(f"rear_vent_{nm}", p, 4, lambda y, zz, h=0.: lay(y, zz, h + .0026), .010 + .0, tab=True)


# ---------------------------------------------------------------- steering wheel, stalks, pedals
def steering_wheel(honda):
    q, c = Matrix.Rotation(math.radians(-114), 3, "Y"), Vector((1.985, DRIVER, .790))
    W = lambda b, a, h=0.: c + q @ Vector((a, b, -h))  # b to the right, a up, h towards the driver
    axis = q @ Vector((0, 0, -1))
    n, k, R, rows = 144, 24, .1725, []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        deg = abs(math.degrees(math.atan2(math.sin(t), math.cos(t))))  # 0 at the top
        r = .0155 + .0016 * math.exp(-((deg - 62) / 22) ** 2)
        rows.append([W(math.sin(t) * (R + r * math.cos(a)), math.cos(t) * (R + r * math.cos(a)), r * 1.05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
    loft("steering_rim", rows, "dark_leather", COL, True, angle=80)
    for s, nm in SIDES:
        for j, deg in enumerate((52, 141)):
            t = math.radians(deg)
            tube(f"steering_joint_{nm}{j + 1}", [W(s * math.sin(t) * (R + .0163 * math.cos(b)), math.cos(t) * (R + .0163 * math.cos(b)), .0170 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 28, endpoint=False)], .0007, "black", COL, 6, True)
    stitch("steering_stitch", [W((R - .0162) * math.sin(t), (R - .0162) * math.cos(t), .002) for t in np.linspace(0, 2 * math.pi, 240)], .0045, .003, .0005)
    D = lambda b, a: -.026 + .026 * ease((math.hypot(b, a) - .060) / .105)
    S = lambda b, a, h=0.: W(b, a, D(b, a) + h)
    # Airbag cover
    pad = loop([(0, .065), (.040, .0625), (.076, .053), (.0925, .030), (.094, 0), (.080, -.040), (.050, -.076), (0, -.092), (-.050, -.076), (-.080, -.040), (-.094, 0), (-.0925, .030), (-.076, .053), (-.040, .0625)], 7)
    rows = [[W(b * g, a * g, -.026 + h) for b, a in pad] for g, h in ((1, -.020), (1, .010), (.985, .0145), (.95, .0180), (.86, .0225), (.70, .0265), (.50, .0290), (.25, .0300), (.01, .0302))]
    loft("steering_airbag", rows, "dark_soft", COL, True, angle=60)
    dome = lambda b, a, h=0.: W(b, a, -.026 + float(np.interp(math.hypot(b / .094, a / .080), [0, .25, .5, .7, .86, .95, 1], [.0302, .0300, .0290, .0265, .0225, .0180, .0145])) + h)
    honda("steering_badge", lambda u, v, h: dome(u, v + .004, h + .0005), .042, .034, COL)
    text("steering_airbag_text", "SRS\nAIRBAG", lambda u, v: dome(u, v - .054, .0004), .0042, "black", COL)
    for s, nm in SIDES:  # horn marks
        ribbons(f"horn_mark_{nm}", [[(-.004, .0015), (.001, .0015), (.004, .0035), (.004, -.0035), (.001, -.0015), (-.004, -.0015), (-.004, .0015)]], lambda u, v: dome(s * .056 + s * u, .004 + v, .0004), .0006, "black", COL, .0004)
    # Hub behind the cover and the two upper spokes
    loft("steering_hub", [[W(b * g, a * g, h) for b, a in pad] for g, h in ((1.045, -.0245), (1.05, -.034), (.95, -.050), (.70, -.066))], "black_satin", COL, True, angle=50)
    for s, nm in SIDES:
        rows = []
        for b, hi, lo, d in ((.066, .046, -.034, .012), (.090, .042, -.030, .012), (.110, .038, -.026, .011), (.135, .035, -.022, .010), (.155, .036, -.022, .009), (.170, .040, -.026, .006)):
            m, e = (hi + lo) / 2, (hi - lo) / 2
            rows.append([W(s * b, m + x * e, D(b, 0) - .006 + y * d) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.3] * 4, 6)])
        loft(f"steering_spoke_{nm}", rows, "dark_plastic", COL, True, True, 50)
        P = lambda b, a, h=0., s=s: S(s * b, a, h + .0055)
        pod = rounded([(.1000, -.0215), (.1030, .0255), (.1360, .0185), (.1425, .004), (.1360, -.0165)], .005, 5)
        raised(f"steering_pod_{nm}", pod, -.004, .0012, "black", .0005, P)
        ks = [([(.1040, .0140), (.1045, .0240), (.1340, .0170), (.1370, .0140)], "MODE" if s < 0 else "MAIN"), ([(.1030, -.0195), (.1035, .0125), (.1185, .0125), (.1185, -.0175)], "CH" if s < 0 else "CANCEL"), ([(.1200, -.0172), (.1200, .0125), (.1375, .0125), (.1405, .004), (.1350, -.0148)], "VOL" if s < 0 else "RES")]
        for j, (poly, t) in enumerate(ks):
            raised(f"steering_key_{nm}{j + 1}", rounded(poly, .0018, 4), 0, .0034, "button", .0008, P)
            o = np.mean(poly, 0)
            text(f"steering_key_text_{nm}{j + 1}", t, lambda u, v, o=o: P(o[0] + s * u, o[1] + v, .0039), .0028, "mark", COL)
            if j:
                for z, u_ in ((.0085, "+" if s < 0 else "\u25b2"), (-.0095, "\u2013" if s < 0 else "\u25bc")):
                    text(f"steering_key_mark_{nm}{j + 1}{'a' if z > 0 else 'b'}", u_, lambda u, v, o=o, z=z: P(o[0] - .001 + s * u, z + v, .0039), .0028, "mark", COL)
        rows = [[P(b + db, a, h) for db, h in ((-.0016, -.001), (-.0010, .0034), (.0010, .0034), (.0016, -.001))] for a, b in zip(np.linspace(-.026, .029, 14), .0985 - .0020 * np.linspace(-1, 1, 14) ** 2)]
        loft(f"steering_crescent_{nm}", rows, "chrome_satin", COL, True, True, 50)
        # Diagonal keys on the lower trim
        a0, a1 = Vector((.1220, -.0360)), Vector((.0580, -.1000))
        d = (a1 - a0).normalized()
        nn = Vector((-d.y, d.x))
        nn = nn if nn.x > 0 else -nn
        parts = (("\u260e", .0, .5), ("VOICE", .5, 1.)) if s < 0 else (("\u25b2 i", .0, .30), ("SEL/RESET", .30, .68), ("\u25bc", .68, 1.))
        for j, (t, f0, f1) in enumerate(parts):
            wd = lambda f: .0105 - .003 * abs(2 * f - 1)
            p0, p1 = a0.lerp(a1, f0 + .012), a0.lerp(a1, f1 - .012)
            poly = [tuple(p0 - nn * .010), tuple(p0 + nn * wd(f0)), tuple(p1 + nn * wd(f1)), tuple(p1 - nn * .010)]
            raised(f"steering_info_{nm}{j + 1}", rounded(poly, .0025, 4), -.002, .0052, "button", .001, P)
            o = p0.lerp(p1, .5)
            text(f"steering_info_text_{nm}{j + 1}", {"\u260e": "TEL"}.get(t, t), lambda u, v, o=o: P(o.x + s * u, o.y + v, .0057), .0030, "mark", COL)
    half = [(0, -.094), (.030, -.089), (.052, -.0775), (.082, -.041), (.0945, -.018), (.1120, -.0205), (.1385, -.0270), (.1330, -.0440), (.1040, -.0770), (.0700, -.1060), (.0480, -.1240), (.0400, -.1400), (.0385, -.1590), (0, -.1610)]
    vee = half + [(-b, a) for b, a in half[::-1][1:-1]]
    sheet("steering_trim", vee, [], lambda b, a: S(b, a, .0040), "silver_trim", COL, .007)
    e = resample(vee, .006)
    loft("steering_trim_edge", [[S(b, a, h) for b, a in e] for h in (.0040, -.010)], "silver_trim", COL, True, angle=60)
    loft("steering_trim_back", [[S(b, a, -.010) for b, a in e], [S(b * .9, a * .9 - .010, -.016) for b, a in e]], "black_satin", COL, True, angle=60)
    rows = [[S(b * w, a, h) for b, h in ((-1, -.012), (-1, .0030), (-.9, .0052), (0, .0060), (.9, .0052), (1, .0030), (1, -.012))] for a, w in ((-.138, .0405), (-.150, .0395), (-.160, .0395), (-.172, .042))]
    loft("steering_lower_spoke", rows, "dark_plastic", COL, True, True, 50)
    column(W, axis, c)


def column(W, axis, c):
    rows = [[W(r * 1.0 * math.copysign(abs(x) ** .8, x), a + r * .82 * math.copysign(abs(y) ** .8, y), h) for x, y in ring(44, 1)] for r, a, h in ((.040, -.004, -.060), (.058, -.006, -.066), (.064, -.010, -.090), (.068, -.016, -.150), (.070, -.022, -.260))]
    loft("steering_column", rows, "dark_plastic", COL, True, True, 50)
    for s, nm in SIDES:  # lights on the left, wipers on the right
        path = curve([W(s * .050, .012, -.092), W(s * .105, .020, -.088), W(s * .165, .030, -.080), W(s * .205, .036, -.074)], 8)
        for i, (a, b, r, mat) in enumerate(((0, 17, .0072, "dark_plastic"), (17, len(path), .0108, "dark_plastic"))):
            tube(f"stalk_{nm}{i + 1}", path[a:b], r, mat, COL, 20)
        d = (path[-1] - path[-2]).normalized()
        revolve(f"stalk_end_{nm}", path[-1], d, [(.0108, -.001), (.0118, .002), (.0118, .016), (.0100, .0195), (.0002, .020)], "black_satin", COL, 32)
        for j, t in enumerate(("OFF", "AUTO") if s < 0 else ("INT", "LO")):
            p = path[19 + j * 3]
            text(f"stalk_text_{nm}{j + 1}", t, lambda u, v: p + axis * .0120 + Vector((0, u, 0)) + (W(0, v) - W(0, 0)), .0026, "mark", COL)
    # Ignition barrel with the key, right of the column
    o = Vector((1.755, DRIVER + .118, .690))
    d = Vector((1, .12, .18)).normalized()
    revolve("ignition_bezel", o, d, [(.0225, -.045), (.0225, -.002), (.0205, .002), (.0165, .003), (.0150, .000)], "dark_plastic", COL, 40)
    revolve("ignition_barrel", o, d, [(.0150, -.006), (.0148, .0015), (.0120, .003), (.0002, .003)], "chrome_satin", COL, 40)
    a = d.orthogonal().normalized()
    a = (Vector((0, 0, 1)) - d * d.z).normalized()
    b = d.cross(a)
    put = lambda u, v, w: o + a * u + b * w + d * v
    prof = rounded([(-.004, .002), (.004, .002), (.0045, .020), (.0165, .026), (.0180, .058), (.010, .066), (-.010, .066), (-.0180, .058), (-.0165, .026), (-.0045, .020)], [.001, .001, .004, .006, .008, .006, .006, .008, .006, .004], 5)
    k = len(prof)
    bevel(add("ignition_key", [put(u, v, w) for w in (-.005, .005) for u, v in prof], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], "black_satin", COL), .0018, 3)


def pedals():
    def pad(name, x, y, z, w, h, tilt, mat, ribs):
        u, r = Vector((-math.sin(tilt), 0, math.cos(tilt))), Vector((0, 1, 0))
        n = Vector((math.cos(tilt), 0, math.sin(tilt)))
        P = lambda a, b, d=0.: Vector((x, y, z)) + r * a + u * b + n * d
        raised(name, rounded([(-w, -h), (w, -h), (w, h), (-w, h)], .008, 5), -.010, 0, mat, .002, P)
        for i in range(ribs):
            b = -h + 2 * h * (i + .5) / ribs
            raised(f"{name}_rib{i + 1}", rounded([(-w * .85, b - h / ribs * .45), (w * .85, b - h / ribs * .45), (w * .85, b + h / ribs * .45), (-w * .85, b + h / ribs * .45)], .002, 3), -.001, .0025, "rubber", .001, P)
        return P
    P = pad("pedal_clutch", 1.505, DRIVER - .115, .415, .034, .027, .60, "black_satin", 4)
    tube("pedal_clutch_arm", curve([P(0, 0, -.010), Vector((1.440, DRIVER - .105, .500)), Vector((1.390, DRIVER - .095, .640))], 8), .008, "black_satin", COL, 12)
    P = pad("pedal_brake", 1.500, DRIVER + .010, .420, .038, .027, .60, "black_satin", 4)
    tube("pedal_brake_arm", curve([P(0, 0, -.010), Vector((1.435, DRIVER + .005, .500)), Vector((1.385, DRIVER, .640))], 8), .008, "black_satin", COL, 12)
    P = pad("pedal_accelerator", 1.500, DRIVER + .120, .375, .026, .075, .70, "rubber", 8)
    tube("pedal_accelerator_arm", curve([P(0, .05, -.010), Vector((1.400, DRIVER + .115, .520)), Vector((1.360, DRIVER + .110, .640))], 8), .006, "black_satin", COL, 12)
    pad("foot_rest", 1.475, DRIVER - .245, .400, .040, .100, .78, "black_satin", 9)


def tweeters():
    """Corner trim in front of the door glass with a round tweeter."""
    for s, nm in SIDES:
        x, z = 1.700, 1.000
        y = side_y(x, z) - .064
        d = Vector((.25, -s, .10)).normalized()
        o = Vector((x, s * y, z))
        revolve(f"tweeter_ring_{nm}", o, d, [(.0290, -.012), (.0290, .002), (.0270, .005), (.0235, .0045), (.0225, .001)], "dark_plastic", COL, 48)
        a = (Vector((0, 0, 1)) - d * d.z).normalized()
        b = d.cross(a)
        P = lambda u, v, e=0.: o + b * u + a * v + d * (.0040 - e)
        honeycomb(f"tweeter_mesh_{nm}", ring(40, .0235), P, "dark_plastic", COL, .0042, .0009, .002)
        sheet(f"tweeter_back_{nm}", ring(40, .024), [], lambda u, v: P(u, v, .003), "black", COL, .02)


def interior(panes, honda):
    dashboard()
    console()
    steering_wheel(honda)
    pedals()
    tweeters()
    lining(panes)
    seats()
