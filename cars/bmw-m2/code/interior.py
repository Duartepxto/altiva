"""Cabin of the BMW M2 (G87), left-hand drive: dash with the curved display, centre console, steering wheel, column and pedals."""
import math

import numpy as np
from mathutils import Vector

from badges import M_FORM, model_badge, roundel  # noqa: F401
from fit import *  # noqa: F403
from kit import *  # noqa: F403

# ---------------------------------------------------------------- dashboard
base_x = lambda y: 1.500 + .100 * (abs(y) / .74) ** 2.4  # where the pad meets the windscreen
half_w = lambda x, z: min(.775, side_y(x, min(z, .94)) - .040)
CV = frame((1.905, 0, .812), (.965, 0, .262))  # centre fascia: outlets and keys
HEX = [(-.180, 0), (-.150, .034), (.150, .034), (.180, 0), (.135, -.042), (-.135, -.042)]
CENTRE = [(-.222, .004), (-.172, .048), (.172, .048), (.222, .004), (.160, -.106), (-.160, -.106)]
W0, WN = Vector((2.055, DRIVER, .915)), Vector((.921, 0, .389))
W = frame(W0, WN)


def pad(y):
    """Upper part of the dash: flat top behind the display, then falling to the trim strip."""
    b = base_x(y)
    zb = top_z(b, y) - .020
    pts = [(b, zb), (b + .05, .952), (1.640, .957), (1.720, .955), (1.775, .944), (1.815, .922), (1.842, .896), (1.862, .868)]
    pts[0] = (b, min(zb, .957))
    return curve([Vector((x, y, z)) for x, z in pts], 6)


TRIM = [(1.8635, .8690), (1.8700, .8665), (1.8860, .8560), (1.9000, .8420), (1.9080, .8260), (1.9060, .8160), (1.8960, .8120)]


def squeeze(p):
    """Keeps a point of the dash inside the doors."""
    w = half_w(max(p.x, 1.56), p.z)
    return Vector((p.x, math.copysign(min(abs(p.y), w), p.y), p.z))


def dashboard():
    ys = np.linspace(-.78, .78, 150)
    loft("dash_pad", [[squeeze(p) for p in pad(y)] for y in ys], "dash_skin", COL, angle=70)
    # Trim strip from beside the wheel to the passenger's outlet; the part swapped for aluminium or carbon
    low = lambda y: ease((.180 - y) / .05)  # above the outlets it is only a narrow lip
    rows = []
    for y in np.linspace(-.182, .600, 110):
        c = curve([Vector((x, y, z)) for x, z in TRIM], 4)
        k = low(y)
        rows.append([Vector((p.x - .004 * k, y, max(p.z, .8580 + (p.z - .8580) * .10) * k + p.z * (1 - k))) for p in c])
    loft("trim_dash", rows, "graphite", COL, angle=60)
    loft("trim_dash_line", [[Vector((x, y, z)) for x, z in ((1.8610, .8690), (1.8625, .8722), (1.8655, .8712), (1.8662, .8680))] for y in np.linspace(.215, .600, 30)], "chrome_satin", COL, True, True)
    # Lower dash on the passenger side with the glove box
    sec = [(1.8960, .8130), (1.8900, .8080), (1.8920, .7800), (1.8900, .7300), (1.8780, .6700), (1.8500, .6250), (1.7900, .6000), (1.6000, .5900)]
    P = lambda y: curve([Vector((x, y, z)) for x, z in sec], 5)
    loft("dash_lower", [[squeeze(p) for p in P(y)] for y in np.linspace(.150, .78, 60)], "soft_plastic", COL, angle=60)
    g = lambda y, z, h=0.: Vector((float(np.interp(z, [s[1] for s in sec[2:7]][::-1], [s[0] for s in sec[2:7]][::-1])) + h, y, z))
    lid = resample(rounded([(.232, .782), (.640, .782), (.640, .645), (.258, .645)], .012, 6), .012)
    tube("glove_box_joint", [g(y, z, .0004) for y, z in lid], .0012, "black", COL, 6, True)
    q = rounded([(.330, .757), (.445, .757), (.436, .734), (.330, .734)], .005, 5)
    well("glove_box_handle", q, lambda a, b, h=0.: g(a, b, h + .0008), .001, "chrome_satin", "black")
    raised("glove_box_pull", rounded([(.336, .753), (.440, .753), (.436, .745), (.336, .745)], .003, 4), -.001, .0030, "chrome_satin", .001, g)
    # Lower dash in front of the driver's knees
    sec2 = [(1.8600, .8680), (1.8720, .8600), (1.8800, .8200), (1.8800, .7600), (1.8680, .7000), (1.8400, .6500), (1.7800, .6200), (1.6000, .6050)]
    loft("dash_knee", [[squeeze(p) for p in curve([Vector((x, y, z)) for x, z in sec2], 5)] for y in np.linspace(-.78, -.150, 60)], "soft_plastic", COL, angle=60)
    vents()
    light_switches()
    demisters()
    fascia()
    display()


def demisters():
    z = lambda x, y: float(np.interp(x, [p.x for p in pad(y)], [p.z for p in pad(y)]))
    rows = [[Vector((base_x(y) + d, y, z(base_x(y) + d, y) + h)) for d, h in ((.034, 0), (.036, .0025), (.056, .0025), (.058, 0))] for y in np.linspace(-.60, .60, 60)]
    loft("demister_frame", rows, "black_satin", COL)
    for k in range(76):
        y = -.590 + 1.18 * (k + .5) / 76
        x = base_x(y)
        slab(f"demister_slot{k + 1}", [(x + .039, y - .0055), (x + .053, y - .0055), (x + .053, y + .0055), (x + .039, y + .0055)], "z", z(x + .046, y) + .0010, z(x + .046, y) + .0032, "black", COL, 0)
    # Centre loudspeaker in the pad
    o = rounded([(1.640, -.090), (1.740, -.105), (1.740, .105), (1.640, .090)], .02, 6)
    lay = lambda x, y, h=0.: Vector((x, y, z(x, y) + h))
    loft("speaker_dash_rim", [[lay(*p, h) for p in outset(resample(o, .01), g_)] for g_, h in ((.003, 0), (.0015, .0022), (-.001, .0010))], "black_satin", COL, True)
    dots("speaker_dash_holes", field(outset(o, -.004), .0055), lay, .0018, "black", .0009)


def louvre(name, lay, poly, slats, mat="chrome_satin", depth=.034):
    """Outlet with blades: dark pocket, bright-edged slats and a set of uprights behind."""
    well(f"{name}_pocket", poly, lay, depth, "black_satin", "black", .96)
    vs = [p[1] for p in poly]

    def span(v):
        x = [a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[1] > v) != (b[1] > v)]
        return min(x) + .0006, max(x) - .0006
    for i, v in enumerate(np.linspace(min(vs), max(vs), slats + 2)[1:-1]):
        q = span(v)
        loft(f"{name}_slat{i + 1}", [[lay(u, v + d, h) for d, h in ((-.0020, -.004), (-.0014, -.0016), (.0010, -.0020), (.0024, -.016), (.0012, -.017))] for u in np.linspace(*q, 6)], mat, COL, True, True, 50)
    lo, hi = min(p[0] for p in poly), max(p[0] for p in poly)
    for k, u in enumerate(np.linspace(lo, hi, 9)[1:-1]):
        loft(f"{name}_upright{k + 1}", [[lay(u, v, h) for h in (-.018, -.032)] for v in (min(vs) + .003, max(vs) - .003)], "black_satin", COL)


def vents():
    """Angular outlets at both ends of the dash, in a satin silver frame."""
    for s, nm in SIDES:
        lay0 = frame((1.8950, s * .672, .853), (.93, -s * .30, .20))
        lay = lambda u, v, h=0., s=s: lay0(s * u, v, h)
        out = [(-.078, -.022), (-.036, .046), (.062, .046), (.078, .030), (.070, -.046), (-.050, -.046)]
        out = out if s > 0 else out[::-1]
        o = resample(rounded(out, .008, 5), .006)
        loft(f"vent_frame_{nm}", [[lay(*p, h) for p in outset(o, g)] for g, h in ((.004, -.060), (.0035, .004), (.001, .0062), (-.006, .0050), (-.0080, .0020), (-.0085, -.006))], "chrome_satin", COL, True, angle=50)
        sheet(f"vent_back_{nm}", outset(o, -.0080), [], lambda a, b: lay(a, b, -.040), "black", COL, .01)
        louvre(f"vent_{nm}", lambda a, b, h=0.: lay(a, b, h - .002), rounded(outset(out, -.0085), .004, 4), 4, "vent_blade")
        raised(f"vent_tab_{nm}", box(-.006, -.006, .022, .004, .002), -.006, .0040, "chrome_satin", .001, lay)


def light_switches():
    lay = frame((1.8860, -.650, .752), (.96, .16, .20))
    o = rounded([(-.066, -.020), (-.056, .020), (.066, .020), (.056, -.020)], .008, 6)
    plate("light_switch_plate", o, lay, "trim", .0045, .001, .02)
    for i, t in enumerate(("OFF", "AUTO", "FOG", "DIM")):
        u = -.0440 + .0290 * i
        raised(f"light_switch_key{i + 1}", box(u - .0130, -.0140, u + .0130, .0140, .003), .003, .0062, "button", .001, lay)
        text(f"light_switch_text{i + 1}", t, lambda a, b, u=u: lay(u + a, b, .0065), .0036, "mark", COL)


def fascia():
    """Centre: hexagonal outlet unit in gloss black over a slim strip of keys."""
    c = resample(rounded(CENTRE, [.014, .016, .016, .014, .020, .020], 7), .006)
    hexa = rounded(HEX, [.006, .010, .010, .006, .012, .012], 6)
    strip = rounded([(-.140, -.056), (.140, -.056), (.132, -.096), (-.132, -.096)], .012, 7)
    sheet("fascia", c, [hexa, strip], lambda a, b: CV(a, b, 0), "soft_plastic", COL, .008)
    loft("fascia_edge", [[CV(*p, h) for p in outset(c, g)] for g, h in ((0, 0), (.0025, -.002), (.0050, -.008), (.0060, -.090))], "soft_plastic", COL, True, angle=60)
    # Outlet unit
    lips = [rounded(q, .004, 4) for q in ([(-.120, .0060), (-.032, .0060), (-.032, -.0180), (-.112, -.0180)], [(.032, .0060), (.120, .0060), (.112, -.0180), (.032, -.0180)])]
    low = lambda a, b, h=0.: CV(a, b, h - .004)
    slot = rounded([(-.140, .0100), (.140, .0100), (.120, -.0220), (-.120, -.0220)], .006, 5)
    sheet("vent_centre_face", hexa, [slot], low, "trim", COL, .008)
    loft("vent_centre_rim", [[CV(*p, h) for p in outset(hexa, g)] for g, h in ((.0012, -.0005), (.0010, .0022), (-.0008, .0026), (-.0025, .0010), (-.0030, -.0045))], "trim", COL, True, angle=50)
    loft("vent_centre_wall", [[low(*p, h) for p in slot] for h in (0, -.012)], "trim", COL, True)
    sheet("vent_centre_inner", slot, lips, lambda a, b: low(a, b, -.012), "trim", COL, .008)
    for i, q in enumerate(lips):
        louvre(f"vent_centre{i + 1}", lambda a, b, h=0.: low(a, b, h - .012), q, 2, "black_satin", .030)
        for k in range(15):
            u = min(p[0] for p in q) + .006 + .076 * k / 14
            loft(f"vent_centre_fin{i}{k}", [[low(u, v, h) for h in (-.013, -.030)] for v in (-.0165, .0045)], "black_satin", COL)
    raised("vent_centre_slider", rounded([(-.030, .0050), (.030, .0050), (.028, -.0170), (-.028, -.0170)], .002, 4), -.012, -.0040, "chrome_satin", .001, low)
    mesh = rounded([(-.140, .0290), (.140, .0290), (.150, .0150), (-.150, .0150)], .002, 3)
    raised("vent_centre_mesh_base", mesh, -.001, .0004, "black", .0002, low)
    dots("vent_centre_mesh", field(outset(mesh, -.0008), .0040), low, .0016, "graphite", .0007, 3)
    loft("vent_centre_line", [[low(u, v, h) for v, h in ((.0118, 0), (.0114, .0016), (.0102, .0016), (.0098, 0))] for u in np.linspace(-.150, .150, 8)], "chrome", COL)
    loft("vent_centre_line_low", [[low(u, v, h) for v, h in ((-.0240, 0), (-.0244, .0020), (-.0260, .0020), (-.0264, 0))] for u in np.linspace(-.126, .126, 8)], "chrome", COL)
    for sd in (-1, 1):  # faceted tabs that steer the air
        q = [(sd * a, b) for a, b in ((.136, .0060), (.156, .0080), (.162, -.0020), (.146, -.0140), (.132, -.0100))][::sd]
        raised(f"vent_centre_tab{(sd + 1) // 2}", rounded(q, .002, 4), -.004, .0130, "chrome_satin", .003, low)
    # Strip of keys with the volume knob
    lay = lambda a, b, h=0.: CV(a, b - .076, h)
    s0 = [(a, b + .076) for a, b in strip]
    sheet("radio_strip", s0, [], lambda a, b: lay(a, b, -.0030), "trim", COL, .01)
    loft("radio_strip_rim", [[lay(*p, h) for p in outset(s0, g)] for g, h in ((.0010, -.0004), (.0008, .0014), (-.0008, .0014), (-.0016, -.0034))], "trim", COL, True, angle=50)
    F = lambda a, b, h=0.: lay(a, b, h - .0030)
    revolve("volume_ring", F(-.098, 0, 0), CV(0, 0, 1) - CV(0, 0, 0), [(.0125, 0), (.0125, .0100), (.0118, .0112), (.0095, .0112), (.0090, .0085), (.0001, .0085)], "chrome_satin", COL, 56, 40)
    revolve("volume_centre", F(-.098, 0, .0086), CV(0, 0, 1) - CV(0, 0, 0), [(.0078, 0), (.0076, .0012), (.0001, .0014)], "trim", COL, 40)
    for i, (t, u, w) in enumerate((("<<", -.066, .012), (">>", -.040, .012), ("MAX", .050, .013), ("REAR", .080, .013), ("A/C", .108, .012))):
        raised(f"radio_key{i + 1}", box(u - w, -.0110, u + w, .0110, .003), 0, .0014, "trim", .0005, F)
        text(f"radio_key_text{i + 1}", t, lambda a, b, u=u: F(u + a, b, .0016), .0038, "mark", COL)
    raised("hazard_key", box(-.018, -.0120, .022, .0120, .003), 0, .0018, "trim", .0006, F)
    for i, g in enumerate((.0082, .0046)):
        tri = [(.002 + g * math.sin(a), g * math.cos(a) - .001) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3, 0)]
        ribbons(f"hazard_mark{i + 1}", [tri], lambda a, b: F(a, b, .0020), .0010, "red", COL, .001)


# ---------------------------------------------------------------- curved display
D0 = frame((1.8560, -.150, .9420), (.978, 0, .208))
DW, DH = .358, .0755


def D(u, v, h=0.):
    """Glass of the display: both ends lean towards the driver. u to the right, v up."""
    return D0(u, v, h + .016 * (abs(u) / DW) ** 2)


def display():
    o = resample(rounded([(-DW, -DH), (DW, -DH), (DW, DH), (-DW, DH)], .004, 5), .010)
    sheet("display_glass", outset(o, -.0012), [], lambda a, b: D(a, b, 0), "display", COL, .015)
    loft("display_edge", [[D(*p, h) for p in outset(o, g)] for g, h in ((-.0012, 0), (0, -.0010), (0, -.0090), (-.003, -.0130), (-.020, -.0180), (-.050, -.0190))], "black_satin", COL, True, angle=50)
    sheet("display_back", outset(o, -.050), [], lambda a, b: D(a, b, -.0190), "black_satin", COL, .02)
    loft("display_line", [[D(*p, h) for p in outset(o, g)] for g, h in ((.0001, -.0015), (.0006, -.0022), (.0006, -.0036), (.0001, -.0042))], "chrome_satin", COL, True)
    slab("display_foot", [(1.790, .945), (1.838, .945), (1.838, .900), (1.790, .920)], "y", -.330, .080, "black_satin", COL, .004)
    instruments()
    infotainment()


def words(name, body, lay, u, v, size, mat, align="CENTER"):
    text(name, body, lambda a, b: lay(u + a, v + b), size, mat, COL, align)


def instruments():
    """12.3 inch: speed on the left in blue, revs on the right in red, M stripes and gear in the middle."""
    S = lambda u, v, h=.0005: D(-.190 + u, v + .004, h)
    for sd, nm, a, b in ((-1, "speed", "screen_blue", "screen_ice"), (1, "revs", "screen_red", "screen_pink")):
        line = [(sd * x, y) for x, y in ((.052, .047), (.100, .047), (.128, .006), (.108, -.038), (.046, -.038))]
        ribbons(f"gauge_{nm}_line", [line], S, .0016, a, COL, .004)
        ribbons(f"gauge_{nm}_line2", [[(sd * x, y) for x, y in ((.060, .043), (.097, .043), (.1235, .006), (.1045, -.034))]], S, .0006, b, COL, .004)
        for k in range(5):  # filled part of the bar
            t0, t1 = k / 5, (k + .82) / 5
            p = lambda t, g: (sd * (.1010 + .0180 * t - g), -.034 + .037 * t)
            q = [p(t0, 0), p(t1, 0), p(t1, .0075 + .002 * k), p(t0, .0075 + .002 * k)]
            sheet(f"gauge_{nm}_bar{k + 1}", q if sd < 0 else q[::-1], [], S, a, COL, .01)
        for k, t in enumerate(("0", "60", "120", "180", "240", "300") if sd < 0 else ("0", "2", "4", "6", "7", "8")):
            w = [(.092, -.030), (.102, -.012), (.110, .007), (.101, .023), (.088, .037), (.066, .037)][k]
            words(f"gauge_{nm}_number{k}", t, S, sd * w[0], w[1], .0046, "screen_white")
    words("gauge_speed", "0", S, -.060, .000, .0230, "screen_white")
    words("gauge_speed_unit", "km/h", S, -.060, -.018, .0050, "screen_grey")
    words("gauge_revs", "0.0", S, .060, .000, .0170, "screen_white")
    words("gauge_revs_unit", "1/min x1000", S, .060, -.018, .0045, "screen_grey")
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        q = [(x + .30 * y, y + .012) for x, y in ((-.0190 + .0125 * i, -.012), (-.0080 + .0125 * i, -.012), (-.0080 + .0125 * i, .016), (-.0190 + .0125 * i, .016))]
        sheet(f"gauge_stripe{i + 1}", q, [], S, ("screen_ice", "screen_blue", "screen_red")[i], COL, .01)
    words("gauge_gear", "P", S, 0, -.020, .0130, "screen_white")
    words("gauge_mode", "COMFORT", S, 0, -.0355, .0040, "screen_grey")
    words("gauge_range", "540 km", S, -.108, -.0560, .0048, "screen_white")
    words("gauge_total", "000120 km", S, 0, -.0560, .0044, "screen_grey")
    words("gauge_temperature", "+21.0 C", S, .108, -.0560, .0048, "screen_white")
    words("gauge_clock", "10:24", S, .118, .0560, .0050, "screen_white")


def infotainment():
    """14.9 inch: map, media tile, vehicle tile, status line and the climate bar along the bottom."""
    S = lambda u, v, h=.0005: D(.166 + u, v, h)
    T = lambda u, v: S(u, v, .0008)
    w, h = .176, .0680
    sheet("screen_ground", box(-w, -h, w, h, .002), [], lambda a, b: S(a, b, .0002), "screen_night", COL, .02)
    # Map
    m0 = box(-.170, -.0400, .050, .0540, .003)
    sheet("screen_map", m0, [], lambda a, b: S(a, b, .0004), "screen_map", COL, .02)
    r = np.random.default_rng(7)
    inside_ = lambda p: (min(max(p[0], -.1685), .0485), min(max(p[1], -.0385), .0525))
    for i in range(15):
        a, c = r.uniform(-.17, .05), r.uniform(-.04, .054)
        t = (.35 if i % 2 else 1.92) + r.normal(0, .07)
        d = (math.cos(t), math.sin(t))
        pts = [(a + d[0] * k, c + d[1] * k) for k in np.linspace(-.3, .3, 200)]
        pts = [p for p in pts if -.1685 < p[0] < .0485 and -.0385 < p[1] < .0525]
        if len(pts) > 6:
            ribbons(f"screen_street{i + 1}", [[pts[0], pts[len(pts) // 2], pts[-1]]], S, .0011 if i % 4 else .0022, "screen_street", COL)
    route = [inside_(p) for p in ((-.060, -.0385), (-.052, -.010), (-.020, .002), (-.012, .030), (.030, .0525))]
    ribbons("screen_route", [route], T, .0028, "screen_blue", COL, .006)
    sheet("screen_arrow", [(-.0590, -.0220), (-.0535, -.0190), (-.0480, -.0220), (-.0535, -.0070)], [], lambda a, b: S(a, b, .0010), "screen_red", COL, .01)
    sheet("screen_search", box(-.164, .0400, -.110, .0500, .0015), [], lambda a, b: S(a, b, .0008), "screen_panel", COL, .02)
    words("screen_search_text", "Where to?", lambda a, b: S(a, b, .0010), -.137, .0450, .0042, "screen_white")
    # Tiles
    for nm, y0, y1 in (("media", .0095, .0540), ("car", -.0400, .0060)):
        sheet(f"screen_tile_{nm}", box(.0540, y0, .1700, y1, .003), [], lambda a, b: S(a, b, .0004), "screen_panel", COL, .02)
    for i, m in enumerate(("screen_ice", "screen_blue", "screen_red")):
        sheet(f"screen_cover{i + 1}", [(.060 + .0095 * i, .0165), (.0695 + .0095 * i, .0165), (.0695 + .0095 * i, .0475), (.060 + .0095 * i, .0475)], [], lambda a, b: S(a, b, .0008), m, COL, .02)
    words("screen_media1", "RADIO", T, .096, .0410, .0050, "screen_grey", "LEFT")
    words("screen_media2", "M2 Drive", T, .096, .0310, .0066, "screen_white", "LEFT")
    ribbons("screen_media_line", [[(.096, .0190), (.160, .0190)]], T, .0010, "screen_grey", COL)
    ribbons("screen_media_part", [[(.096, .0190), (.124, .0190)]], lambda a, b: S(a, b, .0011), .0014, "screen_white", COL)
    words("screen_car1", "M Setup", T, .060, -.0040, .0056, "screen_white", "LEFT")
    for i, (a, b) in enumerate((("Engine", "Efficient"), ("Chassis", "Comfort"), ("Steering", "Comfort"), ("DSC", "On"))):
        words(f"screen_car_a{i}", a, T, .060, -.0135 - .0070 * i, .0040, "screen_grey", "LEFT")
        words(f"screen_car_b{i}", b, T, .128, -.0135 - .0070 * i, .0040, "screen_white", "LEFT")
    words("screen_status1", "10:24", T, .160, .0610, .0052, "screen_white")
    words("screen_status2", "RADIO 1", T, .115, .0610, .0044, "screen_grey")
    # Climate and dock
    for i, u in enumerate((-.140, .140)):
        words(f"screen_climate{i}", "21.0", T, u, -.0510, .0060, "screen_white")
        for sd, t in ((-1, "-"), (1, "+")):
            words(f"screen_climate_step{i}{sd}", t, T, u + sd * .020, -.0510, .0070, "screen_white")
        for k, m in enumerate(("screen_blue", "screen_red")):
            ribbons(f"screen_climate_line{i}{k}", [[(u - .024 + .024 * k, -.0600), (u + .024 * k, -.0600)]], T, .0011, m, COL)
    for i in range(6):
        u = -.060 + .024 * i
        form = ([(-.0034, -.003), (.0034, -.003), (.0034, .001), (0, .004), (-.0034, .001)], [(x * .0036, y * .0036) for x, y in ring(20, 1)], box(-.0033, -.0033, .0033, .0033, .001))[i % 3]
        sheet(f"screen_dock{i + 1}", [(u + a, -.0520 + b) for a, b in form], [], T, "screen_white" if i == 3 else "screen_grey", COL, .01)
    ribbons("screen_dock_line", [[(.004, -.0600), (.020, -.0600)]], T, .0010, "screen_red", COL)


# ---------------------------------------------------------------- console
cz = lambda x: float(np.interp(x, (1.88, 2.00, 2.10, 2.30, 2.70), (.6050, .6120, .6180, .6120, .6000)))
C = lambda x, y, h=0.: Vector((x, y, cz(x) + h))
CO = lambda u, v, h=0.: C(2.172 - v, u, h)  # plate as the driver reads it: u right, v forwards
PLATE = [(-.082, -.094), (.082, -.094), (.093, -.080), (.093, .062), (.070, .094), (-.070, .094), (-.093, .062), (-.093, -.080)]


def console():
    skin_y = lambda x, z: float(np.interp(z, (.19, .45, .58, .62, .74), (.128, .122, .128, .130, .132)))
    for s, nm in SIDES:
        rows = []
        for x in np.linspace(1.600, 2.640, 90):
            top = cz(x) - .010 + .102 * ease((1.985 - x) / .13)
            rows.append([Vector((x, s * skin_y(x, z), z)) for z in np.linspace(.185, top, 16)] + [Vector((x, s * (skin_y(x, top) - .004), top + .003)), Vector((x, s * .118, top + .003))])
        loft(f"console_side_{nm}", rows, "soft_plastic", COL, angle=60)
        # Slanted satin rail that carries the dash
        path = curve([Vector(p) for p in ((1.868, s * .1220, .7180), (1.930, s * .1205, .6930), (2.020, s * .1180, .6450), (2.085, s * .1160, .6270), (2.180, s * .1150, .6210), (2.285, s * .1120, .6150))], 9)
        sweep(f"console_rail_{nm}", path, lambda q: [(a * (1 - .45 * q), b) for a, b in oval(.0120, .0070, .35, 32)], "chrome_satin")
    # Tray ahead of the lever, its shutter, and the cup holders
    sheet("console_tray_floor", [(1.700, -.118), (1.945, -.118), (1.945, .118), (1.700, .118)], [], lambda x, y: Vector((x, y, .5900)), "rubber", COL, .03)
    loft("console_tray_back", [[Vector((x, y, z)) for x, z in ((1.700, .590), (1.700, .720), (1.900, .7180))] for y in np.linspace(-.122, .122, 8)], "black_satin", COL, angle=30)
    loft("console_shutter", [[Vector((x, y, z)) for x, z in ((1.845, .7120), (1.880, .7060), (1.884, .7020), (1.880, .6990), (1.840, .7020))] for y in np.linspace(-.100, .100, 8)], "trim", COL, True, True, 40)
    loft("console_shutter_edge", [[Vector((x, y, z)) for x, z in ((1.8835, .7070), (1.8890, .7055), (1.8890, .6995), (1.8835, .6985))] for y in np.linspace(-.096, .096, 8)], "chrome_satin", COL, True, True, 40)
    raised("console_socket", box(-.052, -.012, -.022, .012, .003), 0, .004, "black_satin", .001, frame((1.702, 0, .650), (1, 0, 0)))
    raised("console_usb", box(.026, -.004, .044, .004, .001), 0, .003, "trim", .001, frame((1.702, 0, .650), (1, 0, 0)))
    cups = [[(1.996 + .0385 * a, y + .0385 * b) for a, b in ring(56, 1)] for y in (-.0480, .0480)]
    deck = rounded([(1.940, -.118), (2.066, -.118), (2.066, .118), (1.940, .118)], .004, 3)
    sheet("console_deck", deck, cups, lambda x, y: C(x, y, -.006), "trim", COL, .010)
    loft("console_deck_front", [[Vector((x, y, z)) for x, z in ((1.940, cz(1.94) - .006), (1.938, .588))] for y in (-.118, .118)], "trim", COL)
    for i, q in enumerate(cups):
        c = np.mean(q, 0)
        at = lambda k, h, q=q, c=c: [C(*(c + (np.array(p) - c) * k), h) for p in q]
        loft(f"cup_ring{i + 1}", [at(k, h) for k, h in ((1.07, -.0062), (1.06, -.0020), (1.01, -.0010), (.97, -.0030), (.96, -.0090))], "chrome_satin", COL, True, angle=50)
        loft(f"cup_wall{i + 1}", [at(k, h) for k, h in ((.965, -.006), (.94, -.040), (.90, -.062), (.0005, -.062))], "black_satin", COL, True, angle=50)
    # Trim round the controls: the second piece of the trim set
    out = resample(rounded([(2.058, -.112), (2.058, .112), (2.288, .106), (2.288, -.106)], .006, 4), .008)
    hole = [(2.172 - v, u) for u, v in rounded(PLATE, .010, 6)]
    sheet("trim_console", out, [hole], lambda x, y: C(x, y, .0010), "graphite", COL, .010)
    loft("trim_console_edge", [[C(*p, h) for p in outset(out, g)] for g, h in ((0, .0010), (.0014, -.0004), (.0016, -.012))], "graphite", COL, True)
    controls()
    selector()
    armrest()


def controls():
    """Control plate: silver outline, function keys, start button, M keys, lever gate and the iDrive controller."""
    p = rounded(PLATE, .010, 6)
    loft("console_plate_rim", [[CO(*q, h) for q in outset(p, g)] for g, h in ((.0010, .0006), (.0006, .0034), (-.0040, .0036), (-.0052, .0020), (-.0054, -.002))], "chrome_satin", COL, True, angle=45)
    G = lambda u, v, h=0.: CO(u, v, h + .0016)
    sheet("console_plate", outset(p, -.0050), [], G, "trim", COL, .010)
    edge = lambda v: -.0870 + max(0, (v - .058)) * .72
    raised("console_plate_bridge", rounded([(-.0880, -.012), (-.0440, -.012), (-.0440, .024), (-.0880, .014)], .002, 4), -.001, .0010, "chrome_satin", .0004, G)
    keys = [("DSC OFF", .066, .080), ("PDC", .048, .063), ("A OFF", .028, .045), ("M MODE", -.036, -.021), ("SETUP", -.055, -.040), ("EXH", -.074, -.059)]
    for i, (t, v0, v1) in enumerate(keys):
        q = [(max(edge(v0), -.0870), v0), (-.0480, v0), (-.0480, v1), (max(edge(v1), -.0870), v1)]
        raised(f"console_key{i + 1}", rounded(q, .0015, 4), -.001, .0018, "button_gloss", .0006, G)
        words(f"console_key_text{i + 1}", t, lambda a, b: G(a, b, .0021), (max(edge(v0), -.087) - .048) / 2, (v0 + v1) / 2, .0036, "mark")
        ribbons(f"console_key_line{i + 1}", [[(q[0][0] + .003, v0 - .0014), (-.0500, v0 - .0014)]], lambda a, b: G(a, b, .0012), .0011, "red" if i > 2 else "chrome_satin", COL)
    c = (-.0665, .0040)
    b = lambda r, h: [G(c[0] + r * x, c[1] + r * y * .82, h) for x, y in ring(56, 1)]
    loft("start_button_ring", [b(r, h) for r, h in ((.0165, .0006), (.0163, .0020), (.0150, .0020), (.0147, .0012))], "chrome_satin", COL, True, angle=50)
    loft("start_button", [b(r, h) for r, h in ((.0147, .0008), (.0145, .0030), (.0135, .0037), (.0100, .0035), (.0001, .0033))], "red_plastic", COL, True, angle=60)
    for i, t in enumerate(("START", "ENGINE", "STOP")):
        words(f"start_text{i + 1}", t, lambda a, k: G(a, k, .0040), c[0], c[1] + .0046 - .0046 * i, .0031, "mark")
    for i, (a, k) in enumerate((((-.0415, -.088), (-.0415, .088)), ((.0060, -.088), (.0060, .088)), ((.0060, -.050), (.0865, -.050)))):
        ribbons(f"console_plate_joint{i + 1}", [[a, k]], lambda x, y: G(x, y, .0003), .0009, "chrome_satin" if i == 2 else "black", COL)
    for i, (t, u, v) in enumerate((("R", -.034, .0000), ("N", -.027, -.0060), ("D/S", -.004, -.0060), ("+", -.0170, -.0150), ("-", -.0170, .0030))):
        words(f"selector_mark{i + 1}", t, lambda a, k: G(a, k, .0004), u, v, .0044, "mark")
    ribbons("selector_gate", [[(-.036, -.030), (-.030, .009), (-.005, .009), (.001, -.030)]], lambda a, k: G(a, k, .0004), .0007, "mark_dim", COL, .004)
    raised("park_brake", box(-.036, -.074, .000, -.050, .002), -.001, .0022, "button_gloss", .001, G)
    words("park_brake_text", "(P)", lambda a, k: G(a, k, .0025), -.018, -.062, .0060, "mark")
    # iDrive controller with a knurled rim
    o = (.0480, .0080)
    k = lambda r, h, cut=0.: [G(o[0] + x * r * (1 - cut * (i % 2)), o[1] + y * r * (1 - cut * (i % 2)), h) for i, (x, y) in enumerate(ring(144, 1))]
    loft("idrive_base", [k(r, h) for r, h in ((.0300, 0), (.0296, .0040), (.0270, .0060), (.0225, .0065), (.0215, .0120))], "trim", COL, True, angle=50)
    loft("idrive_rim", [k(r, h, c_) for r, h, c_ in ((.0240, .0110, 0), (.0262, .0120, .012), (.0266, .0200, .012), (.0260, .0212, 0), (.0246, .0222, 0))], "chrome_satin", COL, True, angle=28)
    loft("idrive_top", [k(r, h) for r, h in ((.0246, .0222), (.0238, .0216), (.0150, .0210), (.0001, .0208))], "pearl", COL, True, angle=60)
    for i, (t, u, v) in enumerate((("MEDIA", .024, .0560), ("HOME", .046, .0600), ("MAP", .068, .0560), ("TEL", .0190, .0440), ("BACK", .0240, -.0400), ("OPTION", .0700, -.0400))):
        words(f"idrive_text{i + 1}", t, lambda a, b_: G(a, b_, .0004), u, v, .0036, "mark")


def selector():
    """Automatic selector of the M cars: leather head, black keys framed in red, bright forked stem."""
    G0 = CO(-.0175, .0360, .0016)
    loft("selector_collar", [[G0 + Vector((x * r, y * r, h)) for x, y in ring(48, 1)] for r, h in ((.0165, 0), (.0165, .0020), (.0150, .0032), (.0110, .0040), (.0100, .0120))], "black_satin", COL, True, angle=50)
    ax = Vector((.18, 0, 1)).normalized()
    side = Vector((0, 1, 0))
    fr = ax.cross(side)
    fr = fr if fr.x < 0 else -fr  # towards the engine
    P = lambda h, a, b: G0 + ax * h - fr * b + side * a + Vector((.022 * (h / .12) ** 2, 0, 0))
    head = [(.045, .0165, .0135), (.055, .0190, .0165), (.070, .0215, .0195), (.086, .0232, .0220), (.102, .0240, .0240), (.116, .0232, .0240), (.126, .0205, .0212), (.133, .0150, .0158), (.1360, .0070, .0080), (.1366, .0002, .0002)]
    loft("selector_head", [[P(h, w * a, d * b) for a, b in oval(1, 1, .74, 48)] for h, w, d in head], "wheel_leather", COL, True, angle=80)
    stem = [(.006, .0085, .0070), (.020, .0110, .0085), (.035, .0140, .0110), (.047, .0160, .0132)]
    loft("selector_stem", [[P(h, w * a, d * b) for a, b in oval(1, 1, .7, 40)] for h, w, d in stem], "chrome_satin", COL, True, angle=60)
    n = (P(.08, 0, .02) - P(.08, 0, 0)).normalized()
    K = lambda u, v, h=0.: P(.071 + v, u, float(np.interp(.071 + v, [q[0] for q in head], [q[2] for q in head])) * (1 - .10 * (u / .015) ** 2)) + n * h
    q = rounded([(-.0125, -.0125), (.0125, -.0125), (.0148, .0110), (-.0148, .0140)], .002, 4)
    raised("selector_keys_frame", outset(q, .0016), -.003, .0010, "red", .0006, K)
    raised("selector_keys", q, -.002, .0018, "trim", .0006, K)
    ribbons("selector_keys_joint", [[(.0020, -.012), (.0020, .012)]], lambda a, b: K(a, b, .0020), .0006, "chrome_satin", COL)
    words("selector_park", "P", lambda a, b: K(a, b, .0021), .0080, -.0005, .0060, "mark")
    for i, v in enumerate((-.0060, .0070)):
        d = 1 if i else -1
        ribbons(f"selector_arrow{i + 1}", [[(-.0085, v), (-.0062, v + d * .0022), (-.0039, v)]], lambda a, b: K(a, b, .0021), .0007, "mark", COL, .0004)
    for i in range(3):
        ribbons(f"selector_logic{i + 1}", [[(-.0085, -.0020 + .0019 * i), (-.0040, -.0012 + .0019 * i)]], lambda a, b: K(a, b, .0021), .0009, "mark", COL, .0003)
    for sd in (-1, 1):
        stitch(f"selector_stitch{(sd + 1) // 2}", [P(h, sd * (w + .0004), 0) for h, w, d in head[:7]], .0032, .0016, .0004, "thread_grey")


def armrest():
    """Two padded lids over the box between the seats."""
    x0, x1 = 2.296, 2.640
    for s, nm in SIDES:
        rows = []
        for x, g in ((x0, .010), (x0 + .003, .004), (x0 + .012, 0), (2.42, 0), (2.54, 0), (x1 - .012, 0), (x1, .006)):
            z0, z1 = .6300, .6720 - g - .010 * ease((x - 2.45) / .2)
            sec = [(.0008, z0), (.0008, z1 - .006), (.0040, z1 - .001), (.010, z1), (.050, z1 + .001), (.088, z1 - .001), (.0985, z1 - .007), (.1020 - g, z1 - .018), (.1015 - g, z0)]
            rows.append([Vector((x, s * p.x, p.y)) for p in curve([Vector((a, b, 0)) for a, b in sec], 5)])
        loft(f"armrest_lid_{nm}", rows, "leather", COL, True, True, 50)
        stitch(f"armrest_stitch_{nm}", [Vector((x, s * .1024, .6480 - .010 * ease((x - 2.45) / .2))) for x in np.linspace(x0 + .012, x1 - .012, 90)], mat="thread_grey")
        stitch(f"armrest_stitch_front_{nm}", [Vector((x0 - .0004, s * y, .6480)) for y in np.linspace(.006, .092, 30)], mat="thread_grey")
        loft(f"armrest_box_{nm}", [[Vector((x, s * y, z)) for y, z in ((.0, .6290), (.1040, .6290), (.1130, .6200), (.1210, .6080), (.1260, .585))] for x in np.linspace(2.286, 2.644, 12)], "soft_plastic", COL)
    loft("armrest_box_front", [[Vector((x, y, z)) for x, z in ((2.2860, .600), (2.2880, .6290), (2.300, .6310))] for y in np.linspace(-.112, .112, 8)], "soft_plastic", COL, angle=30)
    console_end()


def console_end():
    """Rear end with outlets for the back seats."""
    loft("console_rear", [[Vector((x, y, z)) for x, z in ((2.636, .6300), (2.650, .6100), (2.660, .5600), (2.662, .3500), (2.655, .1850))] for y in np.linspace(-.127, .127, 10)], "soft_plastic", COL, angle=50)
    lay = frame((2.6620, 0, .520), (1, 0, .10))
    for i, u in enumerate((-.045, .045)):
        louvre(f"rear_vent{i + 1}", lambda a, b, h=0., u=u: lay(u + a, b, h + .001), rounded([(-.036, -.022), (.036, -.022), (.036, .022), (-.036, .022)], .004, 4), 3, "black_satin", .003)
    raised("rear_usb", box(-.030, -.068, .030, -.046, .003), -.002, .0030, "trim", .001, lay)


# ---------------------------------------------------------------- steering wheel
RIM = [(math.sin(t) * .1650, math.cos(t) * .1640) for t in np.radians(np.arange(0, 118, 6))] + [(.1180, -.1200), (.0920, -.1435), (.0600, -.1545), (.0300, -.1580), (0, -.1590)]


def steering_wheel():
    """M leather wheel: thick rim cut flat below, red mark at twelve, airbag with the roundel, M1 and M2 keys, forked lower spoke."""
    half = [Vector((a, b, 0)) for a, b in RIM]
    line = half + [Vector((-p.x, p.y, 0)) for p in half[::-1][1:-1]]
    path = [Vector(p) for p in loop([tuple(p) for p in line], 4)]
    n, rows = len(path), []
    for i, p in enumerate(path):
        t = (path[(i + 1) % n] - path[i - 1]).normalized()
        o = Vector((-t.y, t.x))
        o = o if o.dot(Vector((p.x, p.y))) > 0 else -o
        a = math.degrees(math.atan2(p.x, p.y))
        g = math.exp(-((abs(a) - 62) / 20) ** 2)  # thumb rests
        r = .0168 + .0022 * g
        rows.append([W(p.x + o.x * (r * math.cos(b) - .0015 * g), p.y + o.y * (r * math.cos(b) - .0015 * g), .0168 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 32, endpoint=False)])
    loft("steering_wheel_rim", rows + rows[:1], "wheel_leather", COL, True, angle=80)
    mark = [i for i, p in enumerate(path) if p.y > 0 and abs(p.x) < .0085]
    mark = sorted(mark, key=lambda i: path[i].x)
    x0, x1 = -.0065, .0065
    top = lambda x, b, k: W(x, .1640 * math.sqrt(1 - (x / .165) ** 2) + .0172 * k * math.cos(b), .0172 * k * math.sin(b))
    loft("steering_wheel_mark", [[top(x, b, k) for b in np.linspace(0, 2 * math.pi, 40, endpoint=False)] for x, k in ((x0, .99), (x0 + .0008, 1.004), (x1 - .0008, 1.004), (x1, .99))], "red_leather", COL, True, angle=60)
    for i, m in enumerate(("m_light", "m_blue", "m_red")):  # seam in the three M colours on the inside of the rim
        q = [r[16] + (W(0, 0, 1) - W(0, 0, 0)) * (i - 1) * .0009 for r in rows]
        stitch(f"steering_wheel_stitch{i + 1}", q[2 * i:] + q[:2 * i], .0036, .0090, .0005, m)
    hub(W)
    paddles()


def hub(W):
    # Airbag cover: soft square, domed, with a stitched border
    sh = [tuple(p)[:2] for p in loop([(a, b, 0) for a, b in ((-.060, .056), (0, .064), (.060, .056), (.0735, .020), (.0715, -.020), (.056, -.052), (.030, -.0665), (0, -.069), (-.030, -.0665), (-.056, -.052), (-.0715, -.020), (-.0735, .020))], 8)]
    dome = lambda u, v, h=0.: W(u, v, h + .0220 - 1.7 * (u * u + v * v))
    k = lambda q: [(x * q, y * q) for x, y in sh]
    loft("airbag_edge", [[W(x, y, h) for x, y in k(q)] for q, h in ((.93, -.045), (1.0, -.020), (1.0, .003))] + [[dome(x, y, h) for x, y in k(q)] for q, h in ((.985, -.0020), (.955, 0))], "leather", COL, True, angle=70)
    sheet("airbag_cover", k(.955), [[(x * .0236, y * .0236 + .002) for x, y in ring(64, 1)]], dome, "leather", COL, .008)
    stitch("airbag_stitch", [dome(x, y, .0004) for x, y in k(.90) + k(.90)[:1]], .0036, .0018, .00042, "stitch")
    sheet("horn_badge_seat", [(x * .024, y * .024 + .002) for x, y in ring(48, 1)], [], lambda a, b: dome(a, b, -.0012), "black_satin", COL, .008)
    roundel("horn_badge", lambda u, v, h: dome(u, v + .002, h), .0232, COL, .0020)
    words("airbag_word", "AIRBAG", lambda a, b: dome(a, b, .0004), 0, -.0510, .0052, "plastic")
    # Gloss frame behind the airbag: two pods and the forked lower spoke
    pod_ = [(.066, .036), (.105, .040), (.140, .032), (.151, .008), (.147, -.012), (.122, -.026), (.070, -.040)]
    for s, nm in ((1, "R"), (-1, "L")):
        side = lambda q: [(s * a, b) for a, b in q][::s]
        o = resample(rounded(side(pod_), .009, 5), .006)
        lay = lambda u, v, h=0.: W(u, v, h + .0030 - .012 * ease((abs(u) - .10) / .06))
        loft(f"trim_wheel_pod_{nm}", [[lay(*p, h) for p in outset(o, g)] for g, h in ((-.004, -.030), (.0010, -.016), (.0014, .0005), (-.0010, .0020), (-.0050, .0014))], "graphite", COL, True, angle=60)
        sheet(f"wheel_pod_{nm}", outset(o, -.0050), [], lambda a, b: lay(a, b, .0014), "trim", COL, .008)
        sheet(f"wheel_pod_back_{nm}", outset(o, -.0040), [], lambda a, b: lay(a, b, -.030), "black_satin", COL, .01)
        cols = [(.0780, .0990), (.1010, .1190), (.1210, .1340)]
        for j, (v0, v1) in enumerate(((.0110, .0270), (-.0200, -.0060))):
            for i, (a, b) in enumerate(cols if j else [(.0780, .1050), (.1070, .1340)]):
                q = [(a, v0), (b, v0), (b, v1), (a, v1)]
                if b > .13:
                    q[1 if j else 2] = (b - .005, v0 if j else v1)
                raised(f"wheel_key_{nm}{j}{i}", rounded(side(q), .0020, 4), 0, .0042, "button", .0012, lay)
                t = (("RESUME", "CANCEL"), ("SET", "DIST", "LIM"))[j] if s < 0 else (("VOICE", "TEL"), ("SRC", "LIST", "*"))[j]
                t = t[::-1] if s < 0 else t
                words(f"wheel_key_text_{nm}{j}{i}", t[i], lambda p, r: lay(p, r, .0044), s * (a + b) / 2, (v0 + v1) / 2, .0032, "mark")
        raised(f"wheel_rocker_{nm}", rounded(side([(.0790, -.0035), (.1400, -.0035), (.1410, .0085), (.0790, .0085)]), .0030, 4), 0, .0026, "trim", .001, lay)
        rows = [[lay(s * u, .0025 + r_ * math.cos(t), .0030 + r_ * math.sin(t)) for t in np.linspace(0, math.pi, 12)] for i, u in enumerate(np.linspace(.1020, .1190, 21)) for r_ in (.0052 * (1 - .10 * (i % 2)),)]
        loft(f"wheel_roller_{nm}", rows, "chrome_satin", COL, angle=30)
        for i, u in enumerate((.0900, .1300)):
            words(f"wheel_rocker_text_{nm}{i}", ("-", "+")[(i if s > 0 else 1 - i)], lambda p, r: lay(p, r, .0029), s * u, .0025, .0050, "mark")
        # M1 and M2: red keys on the shoulders of the airbag
        red = lambda u, v, h=0.: W(s * (.0830 + .94 * u - .20 * v), .0450 + .30 * u + .95 * v, h + .006)
        q = [(-.0170, -.0060), (.0150, -.0070), (.0170, .0020), (.0110, .0075), (-.0150, .0070)]
        loft(f"wheel_key_m_{nm}", [[red(*p, h) for p in outset(rounded(q, .003, 4), g)] for g, h in ((0, -.022), (0, .0040), (-.0012, .0056), (-.0060, .0062), (-.0074, .0062))], "red_plastic", COL, True, True, 50)
        text(f"wheel_key_m_text_{nm}", "M1" if s < 0 else "M2", lambda a, b: W(s * .0830 + a * .94 - s * .20 * b, .0450 + s * .30 * a + .95 * b, .0126), .0062, "mark", COL)
        # Leg of the lower spoke
        leg = [(.0420, -.0560), (.0600, -.0480), (.0365, -.1150), (.0230, -.1520), (.0130, -.1520), (.0190, -.1050)]
        low = lambda u, v, h=0.: W(u, v, h - .004 - .004 * ease((-.09 - v) / .05))
        o = resample(rounded(side(leg)[::-1], .004, 4), .006)
        loft(f"trim_wheel_leg_{nm}", [[low(*p, h) for p in outset(o, g)] for g, h in ((-.004, -.016), (0, -.010), (0, .0030), (-.0016, .0046))], "graphite", COL, True, angle=60)
        sheet(f"trim_wheel_leg_face_{nm}", outset(o, -.0016), [], lambda a, b: low(a, b, .0046), "graphite", COL, .008)
    web = rounded([(-.040, -.060), (-.0170, -.1500), (.0170, -.1500), (.040, -.060)], .004, 4)
    raised("wheel_spoke_web", web, -.022, -.0060, "trim", .002, W)
    raised("wheel_badge_plate", rounded([(-.0200, -.1410), (.0200, -.1410), (.0170, -.1560), (-.0170, -.1560)], .004, 5), -.016, .0006, "trim", .001, W)
    m_badge("wheel_badge", lambda u, v, h: W(u, v - .1487, h + .0008), .0072)
    # Boss that joins the airbag to the column
    loft("wheel_boss", [[W(r * a, r * b - .004, h) for a, b in oval(1, 1, .8, 48)] for r, h in ((.066, -.020), (.066, -.034), (.050, -.050), (.040, -.075))], "black_satin", COL, True, angle=50)


def m_badge(name, lay, h):
    """Three slanted stripes and the letter M."""
    lean = .30
    put = lambda poly, x: [((x - 1.35 + a + lean * b) * h, (b - .5) * h) for a, b in poly]
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        plaque(f"{name}_stripe{i + 1}", put([(0, 0), (.31, 0), (.31, 1), (0, 1)], .34 * i), [], lay, .0008, m, COL, h)
    plaque(f"{name}_m", put(M_FORM, 1.22), [], lay, .0008, "chrome", COL, h)


def paddles():
    for s, nm in ((1, "R"), (-1, "L")):
        q = [(.086, .046), (.104, .062), (.118, .058), (.124, .030), (.120, -.030), (.104, -.058), (.092, -.052), (.098, -.020), (.092, .010), (.082, .024)]
        o = resample(rounded([(s * a, b) for a, b in q][::-s], .006, 5), .006)
        loft(f"shift_paddle_{nm}", [[W(*p, h) for p in outset(o, g)] for g, h in ((-.0015, -.0370), (0, -.0360), (0, -.0320), (-.0012, -.0305), (-.0060, -.0300))], "trim", COL, True, True, 50)
        text(f"shift_paddle_text_{nm}", "+" if s > 0 else "-", lambda a, b: W(s * .110 + a, .0480 + b, -.0290), .0130, "red" if s > 0 else "mark", COL)


def column():
    rows = []
    for h, w, t, d in ((-.052, .046, .046, 0), (-.058, .060, .054, -.002), (-.095, .070, .060, -.006), (-.140, .076, .064, -.010), (-.215, .080, .066, -.014)):
        rows.append([W(w * math.copysign(abs(x) ** .62, x), d + t * math.copysign(abs(y) ** .62, y), h) for x, y in ring(52, 1)])
    loft("column_shroud", rows, "soft_plastic", COL, True, True, 50)
    for s, nm in ((1, "R"), (-1, "L")):
        b0 = W(s * .068, .016, -.080)
        d = Vector((.06, s * .97, .10)).normalized()
        face = (Vector((1, 0, .30)) - d * Vector((1, 0, .30)).dot(d)).normalized()
        e = face.cross(d)
        e = e if e.z > 0 else -e
        rows = [[b0 + d * q + e * w * math.copysign(abs(x) ** .7, x) + face * t * math.copysign(abs(y) ** .8, y) for x, y in ring(36, 1)] for q, w, t in ((0, .0090, .0070), (.030, .0095, .0070), (.050, .0130, .0078), (.088, .0150, .0080), (.104, .0145, .0078), (.108, .0120, .0060))]
        loft(f"stalk_{nm}", rows, "black_satin", COL, True, True, 50)
        for i, t in enumerate(("AUTO", "WASH", "OFF") if s > 0 else ("HI", "LO", "OFF")):
            text(f"stalk_text_{nm}{i}", t, lambda u, v, i=i: b0 + d * (.060 + .015 * i + s * u) + e * v + face * .0084, .0036, "mark", COL)


def pedals():
    """Stainless pads with rubber inlays: rest, brake and standing accelerator."""
    def pad_(name, x, y, z, poly, slots, tilt):
        u, n = Vector((-math.sin(tilt), 0, math.cos(tilt))), Vector((math.cos(tilt), 0, math.sin(tilt)))
        Q = lambda a, b, d=0.: Vector((x, y + a, z)) + u * b + n * d
        raised(name, poly, -.008, 0, "steel_brushed", .002, Q)
        for i, s in enumerate(slots):
            raised(f"{name}_grip{i + 1}", s, -.001, .0022, "rubber", .001, Q)
        return Q
    slots = lambda w, h, k: [rounded([(-w, b), (w, b + .010), (w, b + .024), (-w, b + .014)], .003, 4) for b in np.linspace(-h, h - .024, k)]
    Q = pad_("pedal_brake", 1.585, DRIVER + .010, .375, rounded([(-.052, -.028), (.052, -.028), (.056, .024), (-.056, .024)], .010, 6), slots(.040, .018, 2), .55)
    tube("pedal_brake_arm", curve([Q(0, 0, -.008), Vector((1.540, DRIVER + .010, .460)), Vector((1.500, DRIVER + .010, .640))], 8), .009, "black_satin", COL, 12)
    pad_("pedal_accelerator", 1.575, DRIVER + .125, .325, rounded([(-.022, -.100), (.026, -.100), (.030, .095), (-.016, .095)], .008, 6), [rounded([(-.006, -.085), (.010, -.085), (.014, .080), (-.002, .080)], .005, 5)], .62)
    pad_("foot_rest", 1.560, DRIVER - .165, .330, rounded([(-.040, -.115), (.036, -.115), (.036, .110), (-.040, .110)], .010, 6), [rounded([(a, -.095), (a + .014, -.095), (a + .010, .090), (a - .004, .090)], .004, 5) for a in (-.026, .008)], .66)


def interior():
    dashboard()
    console()
    steering_wheel()
    column()
    pedals()
    from seats import seats
    seats()
    from lining import lining
    lining()
