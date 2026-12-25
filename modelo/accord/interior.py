"""Dashboard, instruments, centre stack, console with the manual gear lever and the steering wheel."""
import math

import numpy as np
from mathutils import Matrix, Vector

import kit
from kit import *  # noqa: F403
from lining import lining, sail_plane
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
    """Key or plate that follows the dashboard, unless another surface is given."""
    return kit.raised(name, poly, h0, h1, mat, bev, lay)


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
        raised(f"{name}_slider_tip", rounded([(c[0] - w * .9, z - .0014), (c[0] + w * .9, z - .0014), (c[0] + w * .9, z + .0014), (c[0] - w * .9, z + .0014)], .0008, 3), .001, .0034, "ring_silver", .0005, lay)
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
    hood = [(DRIVER + a, V(DRIVER + a, z)) for a, z in rounded([(-.180, .800), (.184, .800), (.192, .856), (.152, .926), (.070, .9500), (0, .9425), (-.070, .9500), (-.152, .926), (-.190, .856)], [.03, .03, .06, .07, .06, .10, .06, .07, .06], 8)]
    bay = rounded([(-.106, .080), (.106, .080), (.152, -.022), (.128, -.052), (-.128, -.052), (-.152, -.022)], [.012, .012, .026, .030, .030, .026], 8)
    vl = rounded(pxs([(549, 259), (549, 345), (533, 339), (512, 322), (500, 300), (499, 259)]), [.004, .006, .02, .02, .02, .004], 5)
    vr = [(-y, z) for y, z in vl][::-1]
    side = rounded([(.590, .800), (.690, .798), (.694, .852), (.590, .856)], .008, 5)
    sides = {"R": side, "L": [(-y, z) for y, z in side][::-1]}
    rnd = {nm: [(s * .655 + a, -.105 + b) for a, b in ring(28, .032, .025)] for s, nm in SIDES}
    toV = lambda poly: [(y, V(y, z)) for y, z in resample(poly, .008)]
    slot = box_px(590, 271, 706, 275.5, .001)
    sheet("dash_top", outer, [hood, bay, toV(vl), toV(vr), *(toV(p) for p in sides.values()), *rnd.values(), toV(slot)], lambda y, v: dash(y, v), "dash_skin", COL, .011)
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
    audio_plate(vl, vr, slot)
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


EDGE = []


def band_edge():
    """Points along the lower edge of the band, on the passenger side: x, y, z."""
    if not EDGE:
        EDGE.extend(tuple(p) for p in curve([on(y, z, .004) for y, z in BAND_L] + [Vector(p) for p in SIDE_L], 24))
    return np.array(EDGE)


def lower_x(y, z):
    """The beige part starts right behind the lower edge of the band and swells a little below it."""
    a = abs(y)
    ys, zs = [p[0] for p in BAND_L][::-1], [p[1] for p in BAND_L][::-1]
    zb = float(np.interp(a, ys, zs))
    xb = on(a, zb).x if a > .168 else float(np.interp(a, [.112, .124, .143, .168], [1.850, 1.812, 1.792, on(.168, .655).x]))
    x = xb + .001 + .026 * math.sin(math.pi * min(1, max(0, (zb - z) / .20))) ** .8 - .055 * ease((.60 - z) / .060)
    # next to the band the face follows its edge, a little behind it, so that it never cuts through
    e = band_edge()
    d = np.hypot(e[:, 1] - a, e[:, 2] - z)
    w = np.exp(-(d - d.min()) / .004)
    return float((e[:, 0] * w).sum() / w.sum() - .006) * (k := 1 - ease(float(d.min()) / .045)) + x * (1 - k)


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
            col = [(DRIVER + a, z) for a, z in rounded([(-.070, .600), (.070, .600), (.074, .724), (-.074, .724)], .03, 5)]
            holes.append(col)
        sheet(f"dash_lower_{nm}", poly, holes, lay, "beige_plastic", COL, .016)
        ys = np.linspace(.128, .752, 26)
        loft(f"dash_underside_{nm}", [[Vector((x, s * y, z)) for x, z in ((lower_x(y, .55), .55), (1.60, .545), (1.40, .560), (1.24, .60))] for y in ys], "dark_plastic", COL)
    slab("column_opening", [(.585, DRIVER - .095), (.585, DRIVER + .095), (.74, DRIVER + .095), (.74, DRIVER - .095)], "x", 1.66, 1.664, "black", COL, .001)


def switch_pack(pack, lay):
    e = resample(pack, .006)
    loft("switch_pack_frame", [[lay(*p, h) for p in outset(e, g)] for g, h in ((.0045, -.002), (.0035, .0022), (-.0005, .0030), (-.0020, .0018), (-.003, -.004))], "dash_skin", COL, True, angle=50)
    sheet("switch_pack_back", outset(pack, .002), [], lambda y, z: lay(y, z, -.0015), "panel", COL, .03)
    alarm = [[(-.0068, -.0010), (-.0066, .0010), (-.0038, .0018), (-.0018, .0036), (.0026, .0036), (.0044, .0018), (.0068, .0012), (.0068, -.0010), (-.0068, -.0010)], [(-.0016, .0008), (0, .0018), (.0016, .0008)]]
    skid = [[(-.0030, .0018), (-.0030, .0034), (-.0020, .0050), (.0020, .0050), (.0030, .0034), (.0030, .0018), (-.0030, .0018)], [(-.0028, .0008), (-.0012, -.0004), (-.0034, -.0014), (-.0016, -.0026)], [(.0018, .0008), (.0034, -.0004), (.0012, -.0014), (.0030, -.0026)]]
    wash = [[(-.0010, -.0024), (-.0010, .0036), (.0024, .0032), (.0042, .0006), (.0024, -.0020), (-.0010, -.0024)], [(-.0030, .0030), (-.0062, .0022)], [(-.0030, .0006), (-.0062, -.0002)], [(-.0030, -.0018), (-.0062, -.0026)]]
    names = iter((("washer", wash, ""), ("park", [], "P"), ("vsa", skid, "OFF"), ("alarm", alarm, "OFF"), ("blank1", [], ""), ("blank2", [], "")))
    for j in range(2):
        for i in range(3):
            n, art, t = next(names)
            y, z = -.704 + i * .0565, .7160 - j * .0420
            q = rounded([(y - .0255, z - .0190), (y + .0255, z - .0190), (y + .0255, z + .0190), (y - .0255, z + .0190)], .003, 5)
            gap(f"switch_{n}", q, .0009, -.0008, lay)
            raised(f"switch_{n}", q, -.003, .0040, "button", .0014, lay)
            if n[:5] == "blank":
                continue
            raised(f"switch_{n}_led", rounded([(y - .0038, z + .0125), (y + .0038, z + .0125), (y + .0038, z + .0136), (y - .0038, z + .0136)], .0004, 3), .003, .0043, "lamp_dark", .0001, lay)
            dz = .0010 if t == "OFF" else -.0015
            if art:
                ribbons(f"switch_{n}_mark", art, lambda u, v: lay(y + u, z + dz + v, .0043), .0007, "mark", COL, .0006)
            if t:
                label(f"switch_{n}_text", t, y, z + (-.0080 if art else 0), .0043, .0040 if art else .0078, lay=lay)


# ---------------------------------------------------------------- display on top of the dashboard
def segments(name, body, lay, y, z, h, mat="screen_text", col=COL):
    """Slanted seven-segment figures, as on the display."""
    on_ = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}
    w, g = h * .50, h * .035
    st = {"a": ((g, h), (w - g, h)), "d": ((g, 0), (w - g, 0)), "g": ((g, h / 2), (w - g, h / 2)), "b": ((w, h - g), (w, h / 2 + g)), "c": ((w, h / 2 - g), (w, g)), "f": ((0, h - g), (0, h / 2 + g)), "e": ((0, h / 2 - g), (0, g))}
    adv = [w * (.55 if c in ".:" else 1.62) for c in body]
    u, paths = -sum(adv) / 2 + w * .31, []
    for c, a in zip(body, adv):
        if c in ".:":
            paths += [[(u - w * .12, q), (u - w * .12, q + h * .06)] for q in ((0,) if c == "." else (h * .25, h * .68))]
        else:
            paths += [[(u + p[0], p[1]) for p in st[k]] for k in on_[c]]
        u += a
    ribbons(name, paths, lambda a, b: lay(y + a + .10 * b, z + b), h * .115, mat, col, 0)


def display(bay):
    c = Vector((1.600, 0, .8945))  # the panel stands deep inside the hood
    up = Vector((-.24, 0, 1)).normalized()
    n = Vector((up.z, 0, -up.x))
    P = lambda y, z, h=0.: c + Vector((0, y, 0)) + up * z + n * h
    ring_ = resample(bay, .008)
    inner = [P(y * .86, max(-.046, min(.036, -(v - .014) * .66)), 0) for y, v in ring_]
    outer = [dash(y, v, .0004) for y, v in ring_]
    # Rolled lip, then the smooth tunnel down to the glossy panel
    loft("display_hood", [[dash(y, v, -.0010) for y, v in outset(ring_, .0065)], [dash(y, v, .0022) for y, v in outset(ring_, .0050)], [dash(y, v, .0024) for y, v in outset(ring_, .0015)], outer, [a.lerp(b, .06) - Vector((0, 0, .002)) for a, b in zip(outer, inner)], [a.lerp(b, .5) for a, b in zip(outer, inner)], inner], "panel", COL, True, angle=50)
    m = sum(inner, Vector()) / len(inner)
    loft("display_surround", [inner, [m] * len(inner)], "panel", COL, True)
    glass_ = rounded([(-.090, -.038), (.090, -.038), (.114, .024), (.104, .031), (-.104, .031), (-.114, .024)], [.012, .012, .010, .012, .012, .010], 6)
    raised("display_glass", glass_, -.004, .0030, "piano", .0006, P)
    q = lambda name, y0, z0, y1, z1, h, mat, r=.0015: raised(name, rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r, 4), h - .0005, h, mat, .0002, P)
    q("display_screen", -.072, -.026, .072, .022, .0034, "screen")
    q("display_sensor", .085, .002, .099, .015, .0034, "lamp_dark", .002)
    T = lambda u, v: P(u, v, .0038)
    say = lambda name, body, y, z, s, a="CENTER": text(name, body, lambda u, v: T(y + u, z + v), s, "screen_text", COL, a)
    segments("display_clock", "12:45", T, 0, .0065, .0092)
    ribbons("display_line", [[(-.064, -.0055), (.064, -.0055)]], T, .0003, "screen_text", COL, 0)
    segments("display_temp_L", "21.0", T, -.0530, -.0205, .0078)
    segments("display_temp_R", "21.0", T, .0555, -.0205, .0078)
    say("display_temp_text_L", "TEMP", -.0375, -.0190, .0024)
    say("display_temp_text_R", "TEMP", .0385, -.0190, .0024)
    say("display_ac", "A/C ON", .0232, -.0165, .0025)
    say("display_auto", "AUTO", .0002, -.0165, .0024)
    fan("display_fan", T, -.0262, -.0152, .0026, "screen_text")
    ribbons("display_bars", [[(-.0212 + .0021 * i, -.0180), (-.0212 + .0021 * i, -.0180 + .0014 * (i + 1))] for i in range(3)] + [[(-.0212 + .0021 * i, -.0182), (-.0212 + .0021 * i, -.0178)] for i in range(3, 7)], T, .0015, "screen_text", COL, 0)
    person("display_flow", T, .0108, -.0160, .0044, "screen_text")


# ---------------------------------------------------------------- instruments
def fan(name, lay, y, z, r, mat="mark"):
    """Fan symbol: four filled blades."""
    blade = [(.10, .06), (.52, .30), (.66, .72), (.30, 1.), (-.06, .88), (.10, .52)]
    v, f = [], []
    for k in range(4):
        c, s, n = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), len(v)
        v += [lay(y + r * (p * c - q * s), z + r * (p * s + q * c)) for p, q in blade]
        f.append(tuple(range(n, n + len(blade))))
    add(name, v, f, mat, COL)


def person(name, lay, y, z, h, mat="mark"):
    """Seated figure of the air distribution symbol, with its arrow."""
    k = lambda pts: [(y + a * h, z + b * h) for a, b in pts]
    ribbons(name, [k([(.05, .30), (-.12, -.22), (.30, -.22), (.42, -.62)])], lay, h * .20, mat, COL, h * .12)
    ribbons(f"{name}_head", [k([(.10 + .10 * math.cos(a), .62 + .10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)])], lay, h * .16, mat, COL, 0)
    ribbons(f"{name}_arrow", [k([(-.80, .28), (-.30, .28)]), k([(-.48, .44), (-.30, .28), (-.48, .12)])], lay, h * .11, mat, COL, 0)


def cluster(hood):
    o = Vector((1.632, DRIVER, .872))
    up = Vector((-.30, 0, 1)).normalized()
    n = Vector((up.z, 0, -up.x))
    P = lambda u, v, h=0.: o + Vector((0, u, 0)) + up * v + n * h
    ring_ = resample(hood, .008)
    outer = [dash(y, v, .0004) for y, v in ring_]
    inner = [P((p.y - DRIVER) * .97, max(-.066, min(.068, (p.z - .872) * .92)), 0) for p in outer]
    loft("cluster_hood", [[dash(y, v, .0004) for y, v in outset(ring_, .004)], outer, [a.lerp(b, .08) for a, b in zip(outer, inner)], [a.lerp(b, .5) for a, b in zip(outer, inner)], inner], "panel", COL, True, angle=50)
    m = sum(inner, Vector()) / len(inner)
    loft("cluster_plate", [inner, [a.lerp(m, .25) - n * .003 for a in inner], [m - n * .003] * len(inner)], "gauge", COL, True)
    dial("tacho", lambda a, b, h: P(-.064 + a, b - .004, h), tuple("0123456"), 65, .035, True)
    dial("speedo", lambda a, b, h: P(.064 + a, b - .004, h), tuple(str(k * 20) for k in range(14)), 125, 0., False)
    small("temp", lambda p, q, h: P(-.130 + p, q - .0225, h), -125, -8, .52)
    small("fuel", lambda p, q, h: P(.130 + p, q - .0225, h), 110, 8, .72)
    revolve("trip_knob", P(.1265, -.0445, 0), n, [(.0062, 0), (.0062, .003), (.0036, .004), (.0036, .011), (.0050, .0115), (.0050, .023), (.0040, .0243), (.0002, .0245)], "black_satin", COL, 28)
    for s in (-1, 1):  # telltales, off
        ribbons(f"cluster_turn_{'R' if s > 0 else 'L'}", [[(s * .0125, .0525), (s * .0170, .0525)], [(s * .0145, .0550), (s * .0172, .0525), (s * .0145, .0500)]], lambda a, b: P(a, b, .0004), .0011, "lamp_dark", COL, 0)


def polar(lay, r, a, h):
    return lay(r * math.sin(a), r * math.cos(a), h)  # a clockwise from the top


def arc(name, lay, r0, r1, a0, a1, mat, h):
    t = np.linspace(a0, a1, max(3, int(abs(a1 - a0) / .06) + 2))
    return loft(name, [[polar(lay, r, a, h) for r in (r0, r1)] for a in t], mat, COL)


def dial(name, lay, labels, end, value, red):
    """Open brushed ring, red ticks that reach over it, slanted numbers and a needle without a hub."""
    A0, A1, gap = math.radians(-125), math.radians(end), math.radians(141)
    arcs = np.linspace(-gap, gap, 121)
    loft(f"{name}_ring", [[polar(lay, q, a, h) for q, h in ((.0615, -.002), (.0613, .0062), (.0602, .0078), (.0580, .0082), (.0540, .0070), (.0526, .0058), (.0518, .0010), (.0530, -.002))] for a in arcs], "ring_silver", COL, True, True, 50)
    sheet(f"{name}_face", ring(72, .0528), [], lambda a, b: lay(a, b, .0012), "gauge", COL, .02)
    r_in = .0346 if red else .0260
    for i in range(16):  # blue ring that grows brighter outwards
        w = (.0478 - r_in) / 16
        loft(f"{name}_blue{i + 1}", [[polar(lay, q, a, .0014) for q in (r_in + w * i, r_in + w * (i + 1))] for a in np.linspace(-gap, gap, 121)], f"gauge_blue{i + 1}", COL)
    loft(f"{name}_track", [[polar(lay, q, a, h) for q, h in ((.0522, .0032), (.0478, .0015))] for a in np.linspace(-gap, gap, 121)], "black_satin", COL)
    k = len(labels) - 1

    def tick(nm, a, r0, r1, w, h0, h1, mat):
        s, c = math.sin(a), math.cos(a)
        at = lambda q, e, h: lay(q * s + e * c, q * c - e * s, h)
        add(nm, [at(r0, -w, h0), at(r0, w, h0), at(r1, w, h1), at(r1, -w, h1)] + [at(r0, -w, h0 - .002), at(r0, w, h0 - .002), at(r1, w, h1 - .002), at(r1, -w, h1 - .002)], [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, COL)
    for i, t in enumerate(labels):
        a = A0 + (A1 - A0) * i / k
        tick(f"{name}_tick{i}", a, .0462, .0556, .00085, .0040, .0092, "gauge_red" if red and i >= 5 else "gauge_text")
        c = .0392 * math.sin(a), .0392 * math.cos(a)
        size = .0064 if red else .0047
        text(f"{name}_number{i}", t, lambda u, v: lay(c[0] + u + .20 * v, c[1] + v, .0018), size, "gauge_text", COL)
        n = 10 if red else 4
        for j in range(1, n if i < k else 0):
            b = a + (A1 - A0) / k * j / n
            tick(f"{name}_minor{i}_{j}", b, .0488 if j % (n // 2) else .0474, .0516, .00020, .0030, .0040, "gauge_text")
    if red:
        arc("tacho_red", lay, .0488, .0520, A0 + (A1 - A0) * 4.55 / 6, A1 + .20, "gauge_red", .0036)
        text("tacho_unit", "x1000r/min", lambda u, v: lay(u + .2 * v, .0390 + v - .0005 - .0085 * 0, .0018) if False else lay(u + .2 * v, .0268 + v, .0018), .0031, "gauge_text", COL)
        arc("tacho_inner_ring", lay, .0344, .0348, 0, 2 * math.pi, "gauge_text", .0018)
    else:
        text("speedo_unit", "km/h", lambda u, v: lay(u + .2 * v, .0298 + v, .0018), .0034, "gauge_text", COL)
        raised("speedo_info", ring(56, .0245), .0002, .0022, "lcd", .0004, lay)
        arc("speedo_inner_ring", lay, .0258, .0262, 0, 2 * math.pi, "gauge_text", .0018)
        for nm, t, v0, sz in (("avg", "AVG  A", .0125, .0030), ("use", "5.9 l/100km", .0045, .0036), ("odometer", "124680 km", -.0045, .0036), ("outside", "18\u00b0C", -.0130, .0034)):
            text(f"speedo_{nm}", t, lambda u, v, v0=v0: lay(u, v0 + v, .0027), sz, "screen_text", COL)
    a = A0 + (A1 - A0) * value
    d, e = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a)))
    at = lambda q, w, h: lay(*(d * q + e * w), h)
    r0, r1 = (.0215 if red else .0265), .0490
    add(f"{name}_needle", [at(r0, -.0014, .0040), at(r0, .0014, .0040), at(r1, .0005, .0056), at(r1, -.0005, .0056), at(r0, 0, .0058), at(r1, 0, .0064)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], "needle", COL)


def small(name, lay, a0, a1, value):
    """Side gauge that disappears behind the big ring."""
    s = 1 if name == "fuel" else -1
    a0, a1 = math.radians(a0), math.radians(a1)
    full = np.linspace(s * math.radians(-25), s * math.radians(200), 70)
    loft(f"{name}_ring", [[polar(lay, q, a, h) for q, h in ((.0290, -.003), (.0288, .0022), (.0278, .0034), (.0262, .0028), (.0254, .0014), (.0256, -.003))] for a in full], "ring_silver", COL, True, True, 50)
    sheet(f"{name}_face", ring(48, .0258), [], lambda a, b: lay(a, b, -.0004), "gauge", COL, .02)
    for i in range(16):
        arc(f"{name}_blue{i + 1}", lay, .0105 + .0009 * i, .0114 + .0009 * i, float(full[0]), float(full[-1]), f"gauge_blue{i + 1}", .0000)
    at = lambda t: a0 + (a1 - a0) * t
    arc(f"{name}_scale", lay, .0236, .0243, a0, a1, "gauge_text", .0006)
    for i in range(9):
        arc(f"{name}_tick{i}", lay, .0205 if i % 4 == 0 else .0220, .0243, at(i / 8) - (.024 if i % 4 == 0 else .010), at(i / 8) + (.024 if i % 4 == 0 else .010), "gauge_text", .0008)
    if s > 0:
        for t, body in ((0, "0"), (1, "1")):
            c = .0165 * math.sin(at(t)), .0165 * math.cos(at(t))
            text(f"fuel_{body}", body, lambda u, v: lay(c[0] + u + .2 * v, c[1] + v, .0004), .0042, "gauge_text", COL)
        ribbons("fuel_symbol", [[(.0080, .0012), (.0080, .0062), (.0112, .0062), (.0112, .0012), (.0074, .0012)], [(.0112, .0045), (.0128, .0040), (.0128, .0020)]], lambda u, v: lay(u, v, .0004), .0006, "gauge_text", COL, .0003)
    else:
        ribbons("temp_symbol", [[(-.0095, .0085), (-.0095, .0030)], [(-.0095, .0080), (-.0075, .0080)], [(-.0095, .0062), (-.0075, .0062)], [(-.0135, .0020), (-.0115, .0028), (-.0095, .0020), (-.0075, .0028), (-.0055, .0020)]], lambda u, v: lay(u, v, .0004), .0006, "gauge_text", COL, .0003)
    a = at(value)
    d, e = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a)))
    add(f"{name}_needle", [lay(*(d * q + e * w), h) for q, w, h in ((.0085, -.0010, .0016), (.0085, .0010, .0016), (.0222, .0004, .0020), (.0222, -.0004, .0020))], [(0, 1, 2, 3)], "needle", COL)


# ---------------------------------------------------------------- centre stack
def knob(name, c, r, tall, ring_r, lay=on, dots=0):
    """Round control: fluted dark skirt, satin ring, glossy cap."""
    disc = lambda q, h: [lay(c[0] + q * x, c[1] + q * y, h) for x, y in ring(72, 1)]
    loft(f"{name}_collar", [disc(q, h) for q, h in ((r * 1.30, 0), (r * 1.27, .0024), (r * 1.10, .0030), (r * 1.06, .0010))], "panel", COL, True, angle=50)
    flute = lambda q, h: [lay(c[0] + q * x * (1 - .018 * (i % 6 < 1)), c[1] + q * y * (1 - .018 * (i % 6 < 1)), h) for i, (x, y) in enumerate(ring(144, 1))]
    loft(f"{name}_skirt", [flute(q, h) for q, h in ((r * 1.03, 0), (r, .004), (r * .985, tall - .0035), (r * .96, tall - .0025))], "black_satin", COL, True, angle=30)
    loft(f"{name}_ring", [disc(q, h) for q, h in ((r * .955, tall - .0035), (r * .965, tall - .001), (r * .93, tall + .0008), (ring_r * 1.06, tall + .0010), (ring_r, tall + .0002), (ring_r * .99, tall - .001))], "ring_silver", COL, True, angle=50)
    loft(f"{name}_cap", [disc(q, h) for q, h in ((ring_r, tall - .001), (ring_r * .97, tall - .0002), (ring_r * .7, tall + .0006), (ring_r * .35, tall + .0010), (.0002, tall + .0011))], "piano", COL, True, angle=60)
    for i in range(dots):
        a = 2 * math.pi * (i + .5) / dots
        q = (r * .955 + ring_r) / 2
        raised(f"{name}_dot{i + 1}", [(c[0] + q * math.cos(a) + x, c[1] + q * math.sin(a) + y) for x, y in ring(12, .00085)], tall, tall + .0016, "ring_silver", .0004, lay)


def gap(name, poly, w=.0005, h=.0011, lay=on):
    """Dark joint round a key."""
    a, b = outset(poly, w), outset(poly, -.0008)
    loft(f"{name}_gap", [[lay(*p, h) for p in a], [lay(*p, h) for p in b]], "black", COL, True)


def key(name, body, x0, y0, x1, y1, h=.0026, size=.0032, mat="button", r=.0012, tone="mark"):
    poly = box_px(x0, y0, x1, y1, r)
    gap(name, poly)
    raised(name, poly, 0, h, mat, .0007)
    if body:
        y, z = px((x0 + x1) / 2, (y0 + y1) / 2)
        label(f"{name}_text", body, y, z, h + .0003, size, tone)


def audio_plate(vl, vr, slot):
    """Smooth grey face of the audio unit, in one piece with the surrounds of the vents."""
    half = [(0, .8480), (.100, .8475), (.150, .8462), (.1955, .8415), (.2010, .834), (.2005, .800), (.1965, .768), (.183, .744), (.163, .724), (.136, .704), (.108, .687), (.085, .6795), (0, .6770)]
    poly = [(-y, z) for y, z in half[::-1][:-1]] + half[:-1]
    poly = rounded(poly, [.004] * len(poly), 4)
    sheet("audio_plate", poly, [vl, vr, slot], lambda y, z: on(y, z, .0008), "panel", COL, .010)
    e = resample(poly, .006)
    loft("audio_plate_edge", [[on(*p, h) for p in q] for q, h in ((e, .0008), (outset(e, .0009), .0002), (outset(e, .0010), -.004))], "panel", COL, True, angle=60)
    loft("audio_plate_joint", [[on(*p, .0004) for p in outset(e, g)] for g in (.0008, .0019)], "black", COL, True)


def stack():
    label("stack_title", "Premium Audio System", *px(649, 262), .0011, .0036)
    key("key_title", "TITLE", 562, 267, 582, 276.5, size=.0031)
    key("key_eject", "\u25b2", 717, 267, 735, 276.5, size=.0024)
    lip_ = [on(*px(x, 270.2 - 2.4 * math.exp(-((x - 648.5) / 17) ** 4)), .0012) for x in np.linspace(588, 709, 50)]
    tube("cd_lip", lip_, .0009, "panel", COL, 8)
    spans = [(562, 586), (586.6, 610.6), (611.2, 634), (663, 685.8), (686.4, 710.4), (711, 735)]
    for i, ((a, b), t, u) in enumerate(zip(spans, ("FM", "AM", "TA", "CD", "AUX", "CLOCK"), "123456")):
        key(f"key_source{i + 1}", t, a, 279.6, b, 288.2, size=.0034, r=.0006)
        key(f"key_preset{i + 1}", u, a, 291.2, b, 300, size=.0036, r=.0006)
    for nm, a, b in (("L", 562, 634), ("R", 663, 735)):
        raised(f"key_line_{nm}", box_px(a, 288.7, b, 290.7, .0003), 0, .0022, "piano", .0002)
        raised(f"key_line_edge_{nm}", box_px(a, 288.7, b, 289.1, .0001), .001, .0025, "ring_silver", .0001)
    knob("volume_knob", px(648.5, 289), .0122, .0150, .0086)
    label("volume_text", "VOL", *px(648.5, 287.4), .0162, .0031)
    c = px(648.5, 292)
    ribbons("volume_power", [[(.0012 * math.sin(a), .0012 * math.cos(a)) for a in np.linspace(.6, 5.68, 14)], [(0, .0016), (0, .0004)]], lambda u, v: on(c[0] + u, c[1] + v, .0162), .0003, "mark", COL, 0)
    key("key_category", "\u2013  PTY/FOLDER  +", 563, 304, 610, 314.5, size=.0036)
    key("key_skip", "SKIP", 687, 304, 735, 314.5, size=.0034)
    for s, x in ((-1, 696), (1, 726)):  # double arrows
        o = px(x, 309.2)
        ribbons(f"skip_mark_{x}", [[(s * (.0002 + d), .0011), (s * (.0015 + d), 0), (s * (.0002 + d), -.0011)] for d in (-.0016, 0)] + [[(s * .0019, .0012), (s * .0019, -.0012)]], lambda u, v: on(o[0] + u, o[1] + v, .0029), .0004, "mark", COL, 0)
    key("key_scan", "SCAN", 562, 320, 588, 346, size=.0040, r=.0022)
    key("key_asel", "A.SEL", 710, 320, 735, 346, size=.0036, r=.0022)
    # Ribbed wings on both sides of the big knob
    for nm, a, b, k0, k1, t in (("return", 592, 632, 598, 617, "RETURN"), ("menu", 666, 706, 680, 699, "MENU")):
        wing = box_px(a, 320, b, 346, .0022)
        gap(f"wing_{nm}", wing)
        raised(f"wing_{nm}", wing, 0, .0018, "panel", .0006)
        p0, p1 = px(a, 344.5), px(b, 321.5)
        ribbons(f"wing_ribs_{nm}", [[(y, p0[1]), (y, p1[1])] for y in np.arange(p0[0] + .0012, p1[0] - .0010, .0011)], lambda u, v: on(u, v, .0022), .00050, "ring_dark", COL, 0)
        key(f"key_{nm}", "", k0, 325, k1, 341, .0036, r=.0022)
        y, z = px((k0 + k1) / 2, 336.6)
        label(f"key_{nm}_text", t, y, z, .0039, .0029)
        y, z = px((k0 + k1) / 2, 330.4)
        mark = [[(.0030, -.0014), (.0030, .0006), (-.0026, .0006)], [(-.0012, .0019), (-.0028, .0006), (-.0012, -.0007)]] if nm == "return" else [[(-.0025, -.0004), (-.0025, .0019), (.0008, .0019), (.0008, -.0004), (-.0025, -.0004)], [(.0014, .0008), (.0027, .0008), (.0027, -.0015), (-.0006, -.0015), (-.0006, -.0008)]]
        ribbons(f"key_{nm}_mark", mark, lambda u, v: on(y + u, z + v, .0039), .0004, "mark", COL, .0003)
    knob("select_knob", px(648.5, 332), .0268, .0215, .0178, dots=8)
    for body, dy, sz in (("SEL", -5.6, .0050), ("PUSH", 0, .0029), ("ENTER", 5.6, .0050)):
        label(f"select_{body.lower()}", body, *px(648.5, 332 + dy), .0229, sz)
    key("hazard_switch", "", 623, 364.5, 674, 378.5, .0034, mat="hazard", r=.0014)
    c = px(648.5, 372)
    ribbons("hazard_symbol", [[(-.0052, -.0035), (0, .0052), (.0052, -.0035), (-.0052, -.0035)], [(-.0024, -.0019), (0, .0022), (.0024, -.0019), (-.0024, -.0019)]], lambda u, v: on(c[0] + u, c[1] + v, .0038), .0006, "mark", COL, .0004)
    climate()


def climate():
    """Lower part of the stack: climate controls, storage lid and the step down to the console."""
    prof = [(1.745, .705), (1.752, .680), (1.762, .674), (1.768, .668), (1.773, .622), (1.768, .616), (1.762, .612), (1.766, .560), (1.772, .530), (1.784, .518), (1.802, .513)]
    U = [(1.78, .110, .682)] + SIDE_U
    wide = lambda z: float(np.interp(z, [p[2] for p in U[::-1]], [p[1] for p in U[::-1]])) + .004
    loft("stack_lower", [[Vector((x, k * wide(z), z)) for k in np.linspace(-1, 1, 13)] for x, z in prof], "panel", COL, angle=30)
    lay = lambda y, z, h=0.: Vector((1.768 + (.668 - z) * .11 + h, y, z))
    box = lambda y0, z0, y1, z1, r=.0010: rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r, 4)
    bed = box(-.0665, .6235, .0665, .6660, .002)
    raised("climate_bed", bed, -.002, .0008, "black", .0003, lay)
    icon = lambda nm, paths, y, z, w=.00045: ribbons(nm, paths, lambda u, v: lay(y + u, z + v, .0036), w, "mark", COL, .0004)

    def key_(name, body, y0, z0, y1, z1, dz=0., size=.0030, h=.0033):
        raised(name, box(y0, z0, y1, z1, .0007), -.001, h, "button", .0006, lay)
        if body:
            label(f"{name}_text", body, (y0 + y1) / 2, (z0 + z1) / 2 + dz, h + .0003, size, lay=lay)
    screen = lambda y, z: [[(-.0034, -.0008), (-.0028, .0016), (.0028, .0016), (.0034, -.0008), (-.0034, -.0008)]] + [[(k * .0016, -.0021), (k * .0016 + .0004, -.0008), (k * .0016 - .0004, .0004), (k * .0016, .0012)] for k in (-1, 0, 1)]
    for s, nm in SIDES:
        # Temperature: a barrel in a deep well, silver tip across it, red and blue arrows
        y = s * .0800
        w = box(y - .0110, .6250, y + .0110, .6645, .0025)
        loft(f"temp_well_{nm}", [[lay(*p, h) for p in q] for q, h in ((outset(w, .0012), -.001), (outset(w, .0010), .0012), (w, .0010), (w, -.010))], "panel", COL, True, angle=40)
        raised(f"temp_well_floor_{nm}", w, -.011, -.008, "black", .0002, lay)
        a = np.linspace(-1.25, 1.25, 17)
        loft(f"temp_barrel_{nm}", [[lay(y + dy, .6448 + .0165 * math.sin(t), -.011 + .0150 * math.cos(t)) for t in a] for dy in (-.0098, .0098)], "button", COL)
        raised(f"temp_tip_{nm}", box(y - .0098, .6430, y + .0098, .6466, .0006), 0, .0085, "ring_silver", .0008, lay)
        raised(f"temp_tip_inlay_{nm}", box(y - .0088, .6441, y + .0088, .6455, .0003), .008, .0088, "black", .0001, lay)
        for k, mat in ((1, "needle"), (-1, "arrow_blue")):
            z, h = .6448 + k * .0072, .0034
            add(f"temp_{'up' if k > 0 else 'down'}_{nm}", [lay(y - .0024, z - k * .0016, h), lay(y + .0024, z - k * .0016, h), lay(y, z + k * .0020, h - .0012)], [(0, 1, 2)], mat, COL)
        raised(f"climate_strip_{nm}", box(*sorted((s * .0135, s * .0655))[:1], .6432, sorted((s * .0135, s * .0655))[1], .6462, .0003), 0, .0026, "piano", .0002, lay)
        y0, y1, y2 = s * .0140, s * .0397, s * .0655
        k1, k2 = sorted((y0, y1 - s * .0003)), sorted((y1 + s * .0003, y2))
        names = (("AUTO", "ON/OFF"), ("DUAL", "")) if s < 0 else (("FRONT", "REAR"), ("A/C", "MODE"))
        for j, (k, (t, b)) in enumerate(zip((k1, k2), names)):
            front = s > 0 and j == 0
            key_(f"climate_{nm}{j + 1}a", t, k[0], .6468, k[1], .6652, .0040 if front else 0, .0029)
            key_(f"climate_{nm}{j + 1}b", b, k[0], .6243, k[1], .6426, .0040 if s > 0 else 0, .0029)
            yc = sum(k) / 2
            if s > 0 and j == 0:
                icon("front_mark", screen(0, 0), yc, .6530)
                icon("rear_mark", [[(-.0034, -.0018), (-.0034, .0014), (.0034, .0014), (.0034, -.0018), (-.0034, -.0018)]] + [[(q * .0016, -.0021), (q * .0016 + .0004, -.0008), (q * .0016 - .0004, .0004), (q * .0016, .0010)] for q in (-1, 0, 1)], yc, .6300)
            if s > 0 and j == 1:
                person("mode_mark", lambda u, v: lay(yc + u, .6305 + v, .0036), 0, 0, .0052)
            if s < 0 and j == 1:  # recirculation: car outline with a returning arrow
                icon("recirc_mark", [[(-.0060, -.0016), (-.0060, .0002), (-.0036, .0008), (-.0018, .0026), (.0020, .0026), (.0038, .0008), (.0060, .0004), (.0060, -.0016), (-.0060, -.0016)], [(-.0014, .0000), (.0016, .0000), (.0016, .0014)], [(-.0006, .0009), (-.0016, .0000), (-.0006, -.0009)]], yc, .6335)
            raised(f"climate_led_{nm}{j + 1}", box(yc - .0008, .6638, yc + .0008, .6645, .0002), .002, .0036, "led_green" if s < 0 else "lamp_dark", .0001, lay)
    oval = rounded([(-.0118, .6232), (.0118, .6232), (.0128, .6448), (.0118, .6664), (-.0118, .6664), (-.0128, .6448)], [.005, .005, .02, .005, .005, .02], 6)
    gap("fan_rocker", oval, .0006, .0012, lay)
    raised("fan_rocker", oval, 0, .0050, "button", .0014, lay)
    fan("fan_symbol", lambda u, v: lay(u, v, .0053), 0, .6448, .0038)
    for k in (1, -1):
        z = .6448 + k * .0130
        add(f"fan_arrow{k + 2}", [lay(-.0020, z - k * .0014, .0053), lay(.0020, z - k * .0014, .0053), lay(0, z + k * .0018, .0053)], [(0, 1, 2)], "mark", COL)
    # Lid of the storage box, with a bright line on its edge
    q = lambda y, z, h=0.: Vector((1.764 + (.612 - z) * .11 + h, y, z))
    lid = rounded([(-.085, .537), (.085, .537), (.092, .606), (-.092, .606)], .002, 5)
    gap("storage_lid", lid, .0009, .0004, q)
    raised("storage_lid", lid, -.004, .0022, "panel", .0008, q)
    bow = lambda y: .5480 - .0016 * (y / .02) ** 2
    ys = np.linspace(-.020, .020, 13)
    raised("storage_mark", [(y, bow(y)) for y in ys] + [(y, bow(y) + .0026) for y in ys[::-1]], .001, .0034, "ring_silver", .0005, q)


# ---------------------------------------------------------------- console
TOP = [(1.79, .513), (1.832, .510), (1.900, .490), (2.020, .474), (2.200, .464), (2.300, .461), (2.70, .455)]
CTOP = pchip(*(np.array(k) for k in zip(*TOP)), np.linspace(1.79, 2.70, 400))
ctop = lambda x: float(np.interp(x, np.linspace(1.79, 2.70, 400), CTOP))
con = lambda x, y, h=0.: Vector((x, y, ctop(x) + h))


def bow_mark(name, x, y, w, along, h=.0050):
    """Small curved bright bar that marks where a lid is pushed."""
    t = np.linspace(-w / 2, w / 2, 13)
    c = lambda q: -.0016 * (2 * q / w) ** 2
    poly = [(q, c(q)) for q in t] + [(q, c(q) + .0026) for q in t[::-1]]
    poly = [(x + a, y + b) for a, b in poly] if along else [(x - b, y + a) for a, b in poly]
    raised(name, poly, .001, h, "ring_silver", .0005, con)


def console():
    half = lambda x: float(np.interp(x, [1.79, 1.832, 1.9, 2.02, 2.3, 2.70], [.093, .089, .087, .086, .086, .094]))
    boot = rounded([(1.945, -.043), (2.085, -.041), (2.085, .055), (1.945, .057)], .024, 7)
    brake = rounded([(2.165, -.080), (2.345, -.080), (2.345, -.038), (2.165, -.038)], .012, 5)
    xs = np.linspace(1.795, 2.62, 34)
    outer = [(x, half(x)) for x in xs] + [(x, -half(x)) for x in xs[::-1]]
    sheet("console_top", outer, [boot, brake], con, "panel", COL, .009)
    tube("console_joint", [con(2.128, y, .0002) for y in np.linspace(-half(2.128), half(2.128), 14)], .0008, "black", COL, 6)
    for s, nm in SIDES:
        # Beige flank from the band down to the carpet, forward to the firewall and back to the rear seats
        rows = []
        L = [Vector(p) for p in curve([Vector(q) for q in SIDE_L], 6)] + [Vector((x, .106, .443)) for x in (2.40, 2.50, 2.60, 2.70)]
        for p in L:
            rows.append([Vector((p.x, s * (p.y - .004), p.z + .003)), Vector((p.x, s * (p.y - .001), p.z - .012)), Vector((p.x, s * (p.y + .004), (p.z + .30) / 2)), Vector((p.x, s * (p.y + .008), .24))])
        loft(f"console_side_{nm}", rows, "beige_plastic", COL, angle=50)
        rows = [[Vector((x, s * w, z)) for x in np.linspace(1.24, 1.792, 10)] for z, w in ((.24, .151), (.45, .147), (.613, .139))]
        loft(f"console_front_{nm}", rows, "beige_plastic", COL, angle=50)
        # Rail beside the lids, behind the end of the silver band
        loft(f"console_rear_rail_{nm}", [[Vector((x, s * .086, ctop(x) + .0005)), Vector((x, s * .0875, ctop(x) + .0055)), Vector((x, s * .096, ctop(x) + .0065)), Vector((x, s * .104, ctop(x) + .002)), Vector((x, s * .106, .4435))] for x in np.linspace(2.296, 2.70, 8)], "beige_plastic", COL, False, True, 60)
        # Seat heater switch
        sw = rounded([(1.900, s * .066 - .0115), (1.936, s * .066 - .0115), (1.936, s * .066 + .0115), (1.900, s * .066 + .0115)], .003, 4)
        gap(f"seat_heater_{nm}", sw, .0008, .0003, con)
        raised(f"seat_heater_{nm}", sw, -.002, .0032, "button", .001, con)
        for t, dx in (("HI", -.010), ("LO", .011)):
            text(f"seat_heater_{t.lower()}_{nm}", t, lambda u, v, dx=dx: con(1.918 + dx - v, s * .066 + u, .0036), .0034, "mark", COL)
        ribbons(f"seat_heater_symbol_{nm}", [[(-.004 + k * .004, -.003), (-.003 + k * .004, -.001), (-.005 + k * .004, .001), (-.004 + k * .004, .003)] for k in range(3)], lambda u, v: con(1.9185 - v, s * .066 + u, .0036), .0006, "mark", COL, .001)
        # Two lids at the foot of the stack
        lid = rounded([(1.809, s * .0445 - .0432), (1.884, s * .0435 - .0425), (1.884, s * .0435 + .0425), (1.809, s * .0445 + .0432)], .002, 4)
        gap(f"console_lid_{nm}", lid, .0009, .0004, con)
        raised(f"console_lid_{nm}", lid, -.001, .0034, "panel", .0008, con)
        bow_mark(f"console_lid_mark_{nm}", 1.868, s * .044, .032, False, .0046)
    # Large lid over the cup holders, beside the handbrake
    lid = rounded([(2.140, -.0290), (2.345, -.0290), (2.345, .0840), (2.140, .0840)], .003, 5)
    gap("cup_lid", lid, .0010, .0004, con)
    raised("cup_lid", lid, -.001, .0030, "panel", .0010, con)
    bow_mark("cup_lid_mark", 2.235, .064, .038, True, .0042)
    gear(boot)
    handbrake(brake)
    armrest()


def gear(boot):
    c = Vector(np.mean(boot, 0))
    grow = lambda k: [tuple(c + (Vector(p) - c) * k) for p in boot]
    loft("gear_ring", [[con(*p, h) for p in grow(k)] for k, h in ((1.07, -.001), (1.065, .0040), (1.03, .0060), (.985, .0050), (.96, -.002))], "ring_silver", COL, True, angle=50)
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
    # Knob after the catalogue: slim leather grip that widens upwards, a broad satin band below and a satin cap with the pattern
    k = neck - axis * .010
    revolve("gear_collar_ring", k, axis, [(.0150, -.002), (.0176, -.001), (.0181, .001), (.0181, .0165), (.0176, .0180), (.0150, .0185)], "ring_silver", COL, 72, 40)
    grip = [(.0160, .0180), (.0170, .0192), (.0176, .024), (.0184, .036), (.0197, .050), (.0212, .062), (.0222, .073), (.0226, .081), (.0224, .0865), (.0217, .0885)]
    revolve("gear_knob", k, axis, grip, "dark_leather", COL, 72)
    revolve("gear_knob_cap", k, axis, [(.0218, .0875), (.0221, .0892), (.0218, .0915), (.0200, .0945), (.0150, .0968), (.0080, .0980), (.0003, .0984)], "ring_silver", COL, 72, 50)
    for i in (-1, 1):
        b = math.pi / 2 * i
        stitch(f"gear_knob_stitch{i + 2}", [k + axis * h + Vector(((r + .0004) * math.cos(b), (r + .0004) * math.sin(b), 0)) for r, h in grip[2:-1]], .0035, .002, .0005, "black_satin")
    for i, side in enumerate((-.10, .10)):  # double seam down the front of the cover
        stitch(f"gear_boot_stitch{i + 1}", [r[int((side + math.pi) / (2 * math.pi) * m) % m] + Vector((.0008, 0, .0006)) for r in rows[3:-2]], .0035, .002, .0005, "black_satin")
    dome = lambda u, v, h=0.: k + axis * (.0986 - 5.2 * (u * u + v * v) + h) + Vector((-v, u, .14 * v))
    ribbons("gear_pattern", [[(x, -.0058), (x, .0058)] for x in (-.0066, 0, .0066)] + [[(-.0066, 0), (.0118, 0), (.0118, -.0054)]], lambda u, v: dome(u - .002, v, .0003), .0008, "black", COL, .0005)
    for body, u, v in (("1", -.0066, .0090), ("3", 0, .0090), ("5", .0066, .0090), ("2", -.0066, -.0090), ("4", 0, -.0090), ("6", .0066, -.0090), ("R", .0122, -.0082)):
        text(f"gear_number_{body}", body, lambda a, b, u=u, v=v: dome(u + a - .002, v + b, .0003), .0036, "black", COL)


def handbrake(slot):
    r = resample(slot, .010)
    c = Vector(np.mean(slot, 0))
    loft("handbrake_slot_rim", [[con(*p, h) for p in outset(r, g)] for g, h in ((.0045, 0), (.0035, .0032), (.0005, .0036), (-.0015, .0010), (-.002, -.012))], "panel", COL, True, angle=50)
    loft("handbrake_boot", [[con(*(c + (Vector(p) - c) * k), h) for p in r] for k, h in ((.97, -.006), (.93, .004), (.80, .010), (.62, .006), (.02, .004))], "dark_leather", COL, True, angle=80)
    path = curve([Vector(p) for p in ((2.338, -.059, .452), (2.300, -.059, .486), (2.235, -.059, .508), (2.160, -.059, .528), (2.100, -.059, .5445), (2.048, -.059, .560))], 12)
    rows, tip = [], []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        up = Vector((t.z, 0, -t.x))
        up = up if up.z > 0 else -up
        k = i / (len(path) - 1)
        w, h = .0145 - .0015 * k, .0215 - .0065 * ease(k * 1.3)
        sect = lambda w, h: [p + Vector((0, math.copysign(abs(a) ** .62, a) * w, 0)) + up * math.copysign(abs(b) ** .70, b) * h for a, b in ring(36, 1)]
        if k <= .90:
            rows.append(sect(w, h))
        if k >= .88:
            e = 1 - .30 * ease((k - .95) / .05)
            tip.append(sect(w * 1.05 * e, h * 1.05 * e))
    loft("handbrake_lever", rows, "handle", COL, True, True, 70)
    loft("handbrake_tip", tip, "ring_silver", COL, True, True, 60)
    d = (path[-1] - path[-3]).normalized()
    revolve("handbrake_button", path[-1] - d * .001, d, [(.0066, 0), (.0066, .009), (.0054, .011), (.0002, .0116)], "ring_silver", COL, 32)
    for s in (-1, 1):  # joint between the two halves
        tube(f"handbrake_joint{s + 2}", [p + Vector((0, s * .0142, .002)) for p in path[6:-8]], .0006, "black", COL, 6)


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
    n, k, R, rows = 144, 28, .1725, []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        deg = abs(math.degrees(math.atan2(math.sin(t), math.cos(t))))  # 0 at the top
        r = .0155 + .0020 * math.exp(-((deg - 60) / 16) ** 2) + .0008 * math.exp(-((deg - 180) / 40) ** 2)
        rows.append([W(math.sin(t) * (R + r * math.cos(a)), math.cos(t) * (R + r * math.cos(a)), r * 1.05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
    loft("steering_rim", rows, "dark_leather", COL, True, angle=80)
    for s, nm in SIDES:
        for j, deg in enumerate((40, 132)):
            t = math.radians(deg)
            tube(f"steering_joint_{nm}{j + 1}", [W(s * math.sin(t) * (R + .0159 * math.cos(b)), math.cos(t) * (R + .0159 * math.cos(b)), .0166 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 28, endpoint=False)], .0008, "black", COL, 6, True)
        # Seam inside the rim, crossed stitches
        for j, (a0, a1) in enumerate(((2, 72), (104, 166))):
            for m, off in enumerate((-.0014, .0014)):
                stitch(f"steering_stitch_{nm}{j + 1}{m + 1}", [W(s * (R - .0159) * math.sin(t), (R - .0159) * math.cos(t), .003 + off * (-1) ** i) for i, t in enumerate(np.radians(np.arange(a0, a1, 1.15)))], .0036, .0002, .00042)
    D = lambda b, a: -.026 + .026 * ease((math.hypot(b, a) - .060) / .105)
    S = lambda b, a, h=0.: W(b, a, D(b, a) + h)
    # Airbag cover: a soft triangle
    half = [(0, .0500), (.045, .0490), (.074, .0395), (.0885, .0200), (.0885, -.0080), (.0785, -.0345), (.0590, -.0640), (.0360, -.0850), (.0150, -.0945), (0, -.0960)]
    pad = loop(half + [(-b, a) for b, a in half[::-1][1:-1]], 8)
    steps = ((1, -.020), (1, .0095), (.990, .0135), (.965, .0170), (.90, .0215), (.76, .0262), (.55, .0290), (.28, .0302), (.0004, .0304))
    loft("steering_airbag", [[W(b * g, a * g, -.026 + h) for b, a in pad] for g, h in steps], "dash_skin", COL, True, angle=60)
    ang = sorted((math.atan2(a, b), math.hypot(a, b)) for b, a in pad)
    A, Q = [p[0] for p in ang], [p[1] for p in ang]
    gs, hs = [p[0] for p in steps[1:]][::-1], [p[1] for p in steps[1:]][::-1]
    dome = lambda b, a, h=0.: W(b, a, -.026 + float(np.interp(math.hypot(b, a) / float(np.interp(math.atan2(a, b), A, Q, period=2 * math.pi)), gs, hs)) + h)
    honda("steering_badge", lambda u, v, h: W(u, v, -.026 + .0300 - 1.0 * (u * u + v * v) + h), .0525, .0440, COL)
    text("steering_airbag_text", "SRS\nAIRBAG", lambda u, v: dome(u, v - .066, .0003), .0046, "black", COL)
    for s, nm in SIDES:  # horn marks
        ribbons(f"horn_mark_{nm}", [[(-.0045, .0012), (.0015, .0012), (.0045, .0032), (.0045, -.0032), (.0015, -.0012), (-.0045, -.0012), (-.0045, .0012)]], lambda u, v: dome(s * .060 + s * u, .001 + v, .0003), .0005, "black", COL, .0004)
    # Hub behind the cover
    loft("steering_hub", [[W(b * g, a * g, h) for b, a in pad] for g, h in ((1.03, -.0245), (1.05, -.034), (.95, -.050), (.70, -.066))], "black_satin", COL, True, angle=50)
    # Metallic trim: two wings with the thumb controls that run together into the lower spoke
    right = [(0, .030), (.080, .0290), (.0930, .0285), (.120, .0265), (.1420, .0200), (.1560, .0060), (.1550, -.0080), (.1480, -.0230), (.1360, -.0320), (.1080, -.0375), (.0860, -.0620), (.0480, -.1080), (.0440, -.1170), (.0350, -.1290), (0, -.1360)]
    vee = right + [(-b, a) for b, a in right[::-1][1:-1]]
    vee = rounded(vee, [.004 if abs(b) < .10 or a < -.03 else .010 for b, a in vee], 5)
    lift_ = lambda b, a: .0045 + .0035 * ease((.030 - abs(b)) / .012) * ease((-.085 - a) / .02)
    sheet("steering_trim", vee, [], lambda b, a: S(b, a, lift_(b, a)), "wheel_trim", COL, .005)
    e = resample(vee, .005)
    loft("steering_trim_edge", [[S(b, a, lift_(b, a)) for b, a in e], [S(b * 1.004, a * 1.004, lift_(b, a) - .0015) for b, a in e], [S(b, a, -.012) for b, a in e]], "wheel_trim", COL, True, angle=60)
    loft("steering_trim_back", [[S(b, a, -.012) for b, a in e], [S(b * .92, a * .92, -.018) for b, a in e], [S(b * .02, a * .02 - .02, -.020) for b, a in e]], "black_satin", COL, True, angle=60)
    for s, nm in SIDES:
        P = lambda b, a, h=0., s=s: S(s * b, a, h + .0045)
        # Bright wedges on the lower centre piece
        add(f"steering_wedge_{nm}", [P(.0262, -.0960, .0002), P(.0215, -.0970, .0046), P(.0225, -.1300, .0030)], [(0, 1, 2)], "ring_silver", COL)
        pod = rounded([(.0945, -.0215), (.0960, .0225), (.1330, .0160), (.1475, .0050), (.1470, -.0135), (.1360, -.0215)], [.003, .003, .010, .008, .010, .006], 5)
        gap(f"steering_pod_{nm}", pod, .0008, .0004, P)
        raised(f"steering_pod_{nm}", pod, -.003, .0010, "black", .0004, P)
        top_ = [(.1015, .0115), (.1022, .0200), (.1330, .0148), (.1410, .0092), (.1410, .0090)]
        if s < 0:
            ks = [("mode", top_[:4], "MODE", .0032), ("ch", [(.1000, -.0200), (.1010, .0100), (.1222, .0088), (.1222, -.0192)], "CH", .0032), ("vol", [(.1234, -.0192), (.1234, .0088), (.1415, .0074), (.1455, .0030), (.1452, -.0118), (.1380, -.0190)], "VOL", .0032)]
        else:
            ks = [("cruise", top_[:4], "CRUISE", .0031), ("cancel", [(.1000, -.0200), (.1010, .0100), (.1190, .0092), (.1190, -.0194)], "CANCEL", .0028), ("resume", [(.1202, -.0040), (.1202, .0090), (.1415, .0074), (.1455, .0030), (.1455, -.0040)], "RES\nACCEL", .0023), ("decel", [(.1202, -.0194), (.1202, -.0052), (.1455, -.0052), (.1452, -.0118), (.1380, -.0190)], "DECEL\nSET", .0023)]
        for nm_, poly, t, size in ks:
            poly = rounded(poly, .0012, 4)
            raised(f"steering_key_{nm_}", poly, 0, .0040, "button", .0009, P)
            o = ((min(p[0] for p in poly) + max(p[0] for p in poly)) / 2, (min(p[1] for p in poly) + max(p[1] for p in poly)) / 2)
            text(f"steering_text_{nm_}", t, lambda u, v, o=o: P(o[0] + s * u, o[1] + v + (.0014 if "\n" in t else 0), .0043), size, "mark", COL)
            if nm_ in ("ch", "vol"):
                for z, m in ((.0085, "+" if nm_ == "ch" else "\u25b2"), (-.0085, "\u2013" if nm_ == "ch" else "\u25bc")):
                    text(f"steering_mark_{nm_}{'a' if z > 0 else 'b'}", m, lambda u, v, o=o, z=z: P(o[0] + s * u, o[1] + z + v, .0043), .0024, "mark", COL)
        # Crescent keys below the wings
        inner_ = [Vector((.1085, -.0395)).lerp(Vector((.0475, -.1110)), t) for t in np.linspace(0, 1, 25)]
        o_ = curve([Vector((*p, 0)) for p in ((.1330, -.0368), (.1185, -.0585), (.0960, -.0830), (.0700, -.1060), (.0480, -.1125))], 6)
        run = np.linspace(0, len(o_) - 1, 25)
        outer_ = [o_[int(i)].lerp(o_[min(int(i) + 1, len(o_) - 1)], i % 1) for i in run]
        parts = ((0, 12, "phone"), (12, 24, "back")) if s < 0 else ((0, 9, "\u25b2"), (9, 15, "SEL\nRESET"), (15, 24, "\u25bc"))
        loft(f"steering_info_bed_{nm}", [[P(*p[:2], -.012), P(*p[:2], .0008), P(*q_[:2], .0002), P(*q_[:2], -.012)] for p, q_ in zip(inner_, outer_)], "black_satin", COL, True, True, 50)
        for j, (i0, i1, t) in enumerate(parts):
            poly = [tuple(p[:2]) for p in inner_[i0:i1 + 1]] + [tuple(p[:2]) for p in outer_[i0:i1 + 1][::-1]]
            poly = outset(resample(poly, .003), -.0006) if i1 < 24 and i0 > 0 or True else poly
            raised(f"steering_info_{nm}{j + 1}", poly, -.001, .0042, "button", .0010, P)
            o = np.mean([(*p[:2],) for p in inner_[i0:i1 + 1] + outer_[i0:i1 + 1]], 0)
            put = lambda u, v, o=o: P(o[0] + s * u, o[1] + v, .0045)
            if t in ("phone", "back"):
                ribbons(f"steering_info_mark_{nm}{j + 1}", [[(-.0045, .0030), (-.0042, .0005), (-.0022, -.0022), (.0002, -.0034)], [(-.0045, .0030), (-.0030, .0026)], [(.0002, -.0034), (.0010, -.0022)]] + ([[(.0030, .0034), (.0002, -.0004)], [(.0022, .0002), (.0040, -.0002), (.0040, -.0022)]] if t == "phone" else [[(.0030, .0030), (.0002, -.0006)], [(.0016, -.0012), (.0045, -.0012), (.0045, .0008)], [(.0026, -.0002), (.0014, -.0012), (.0026, -.0022)]]), put, .0006, "mark", COL, .0006)
            else:
                text(f"steering_info_text_{nm}{j + 1}", t, lambda u, v: put(u, v + (.0014 if "\n" in t else 0)), .0026, "mark", COL)
    # Lower spoke: leather that flows out of the rim
    rows = []
    for a, w, h in ((-.106, .0445, .0010), (-.118, .0432, .0024), (-.130, .0410, .0034), (-.141, .0405, .0046), (-.150, .0430, .0068), (-.158, .0510, .0100), (-.165, .0640, .0125)):
        rows.append([S(b * w, a, z) for b, z in ((-1, -.012), (-1, h - .005), (-.97, h - .002), (-.88, h - .0002), (-.5, h + .0008), (0, h + .0012), (.5, h + .0008), (.88, h - .0002), (.97, h - .002), (1, h - .005), (1, -.012))])
    loft("steering_lower_spoke", rows, "dark_leather", COL, True, True, 60)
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
    at = sail_plane()
    for s, nm in SIDES:
        x, z = 1.752, .984
        y = at(x, z) - .0045
        d = Vector((at(x + 1, z) - at(x, z), -s, at(x, z + 1) - at(x, z))).normalized()  # square to the trim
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
