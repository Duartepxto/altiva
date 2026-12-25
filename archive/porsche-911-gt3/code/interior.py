"""Cabin: dashboard, steering wheel, console, seats and doors (left-hand drive, manual gearbox)."""
import math

import numpy as np
from mathutils import Matrix, Vector

from kit import *  # noqa: F403
from kit import MASTER  # noqa: F401
from lining import lining
from seats import seats, stitches

COL, DRIVER = "Interior", -.365


def interior():
    floor()
    dashboard()
    cluster()
    console()
    steering_wheel()
    seats()
    for s, nm in SIDES:
        door(s, nm)
        belt(s, nm)
    lining()


def floor():
    slab("floor", rounded([(1.25, .16), (3.0, .16), (3.35, .50), (3.42, .66), (3.38, .68), (3.0, .22), (1.42, .22), (1.25, .55)], .02), "y", -.80, .80, "inner", COL)


# ---------------------------------------------------------------- dashboard
def dashboard():
    prof = [(1.47, .60), (1.47, .880), (1.60, .872), (1.72, .888), (1.82, .889), (1.866, .881), (1.882, .868), (1.874, .854), (1.852, .848),
            (1.848, .772), (1.880, .766), (1.896, .759), (1.896, .738), (1.880, .731), (1.872, .660), (1.830, .590), (1.74, .560)]
    cut = [DRIVER + k * w for k in (-1, 1) for w in (.246, .252, .266, .272)]
    ys = np.sort(np.concatenate([np.linspace(-.735, .735, 61), cut]))

    def pt(i, y):
        x, z = prof[i]
        if 3 <= i <= 9 and abs(y - DRIVER) < .260:  # opening for the instruments
            x, z = min(x, 1.72 + .01 * i), z if i < 5 else min(z, .885 - .030 * (i - 5))
        x += .045 * (abs(y) / .7) ** 3
        roof = top_z(x, y) - .022
        return Vector((x, y, min(z, roof) if i < 8 else z))
    for name, i0, i1, mat in (("dash_top", 0, 8, "leather"), ("dash_recess", 8, 10, "trim"), ("dash_strip", 10, 13, "dark_metal"), ("dash_lower", 13, 16, "leather")):
        loft(name, [[pt(i, y) for i in range(i0, i1 + 1)] for y in ys], mat, COL, angle=50)
    tube("dash_strip_edge", [pt(13, y) + Vector((.001, 0, 0)) for y in ys], .0014, "chrome_satin", COL, 6)
    for k, d in enumerate((0, .008)):
        stitches(f"dash_stitch_{k + 1}", [pt(5, y) + Vector((-.004 - d, 0, .0014)) for y in np.linspace(-.05, .72, 90)])
    stitches("dash_stitch_low", [pt(13, y).lerp(pt(14, y), .12) + Vector((.001, 0, 0)) for y in np.linspace(.14, .70, 60)])
    dash_vents()
    # Centre screen: two rows of app tiles beside the shortcut bar
    slab("centre_screen", rounded([(.774, -.105), (.774, .190), (.847, .190), (.847, -.105)], .006), "x", 1.850, 1.862, "screen", COL, .002)
    S = lambda y, z, h=.0004: Vector((1.8622 + h, y, z))
    tile = lambda name, y0, y1, z0, z1, mat="screen_tile", h=.0004, r=.003: patch(name, rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r), lambda y, z: S(y, z, h), mat, COL, .05)
    label = lambda name, body, y, z, h, mat="light_white", al="LEFT": text(name, body, lambda u, v: S(y + u, z + v, .0012), h, mat, COL, al)
    for i, (glyph, mat) in enumerate((("\u2302", "screen_ui"), ("\u266b", "light_white"), ("\u2706", "screen_green"), ("\u2699", "light_white"))):
        label(f"screen_menu_{i + 1}", glyph, -.0925, .831 - i * .0155, .0070, mat, "CENTER")
    tile("screen_menu_line", -.0815, -.0811, .779, .842, "screen_dim", .0006, .0001)
    label("screen_clock", "16:38", .182, .8385, .0050, al="RIGHT")
    label("screen_temperature", "24.5 \u00b0C", -.072, .8385, .0050)
    label("screen_user", "Garagem 3D", .054, .8385, .0046, al="CENTER")
    apps = (("\u2315", "Search", "light_white"), ("\u25b2", "Navigation", "screen_ui"), ("\u266b", "Media", "screen_red"), ("\u2706", "Phone", "screen_green"), ("\u25cf", "Car", "light_white"),
            ("\u25a3", "App Centre", "screen_accent"), ("\u25ae", "Devices", "light_white"), ("\u25d0", "Themes", "screen_red"), ("\u25c6", "Climate", "screen_ui"), ("\u25b6", "CarPlay", "screen_green"))
    for i, (glyph, body, mat) in enumerate(apps):
        y0, z0 = -.074 + (i % 5) * .0518, .8080 - (i // 5) * .0275
        tile(f"screen_tile_{i + 1}", y0, y0 + .0490, z0, z0 + .0252)
        label(f"screen_app_icon_{i + 1}", glyph, y0 + .0245, z0 + .0158, .0078, mat, "CENTER")
        label(f"screen_app_name_{i + 1}", body, y0 + .0245, z0 + .0052, .0031, "light_white", "CENTER")
    for o in collection(COL).objects:
        if o.name.startswith(("screen_", "centre_screen")):
            o.location.y += .018
    # Five toggles above the centre vents
    slab("toggle_panel", rounded([(.704, -.092), (.704, .092), (.727, .092), (.727, -.092)], .006), "x", 1.872, 1.884, "trim", COL, .002)
    for i in range(5):
        y = (i - 2) * .034
        slab(f"toggle_{i + 1}", rounded([(.708, y - .013), (.708, y + .013), (.721, y + .013), (.721, y - .013)], .003), "x", 1.880, 1.898, "black_satin", COL, .003)
        text(f"toggle_icon_{i + 1}", ("\u2195", "\u25a1", "\u25b3", "\u2261", "\u2300")[i], lambda u, v, y=y: (1.8984, y + u, .7145 + v), .0052, "screen_red" if i == 2 else "letters", COL)
    vent("centre_vent_L", 1.884, -.118, -.004, .648, .694)
    vent("centre_vent_R", 1.884, .004, .118, .648, .694)
    for s, nm in SIDES:
        y0, y1 = sorted((s * .578, s * .712))
        slab(f"side_vent_housing_{nm}", rounded([(.722, y0), (.722, y1), (.858, y1), (.858, y0)], .022), "x", 1.80, 1.921, "leather", COL, .012)
        vent(f"side_vent_{nm}", 1.924, *sorted((s * .593, s * .697)), .738, .842, 6)
    # Glove box
    seam_x = lambda z: 1.8735 + (z - .660) * .11
    loop_ = rounded([(.17, .640), (.17, .722), (.66, .722), (.66, .640)], .012)
    tube("glove_box_seam", [(seam_x(z) + .045 * (y / .7) ** 3, y, z) for y, z in loop_], .0013, "black", COL, 6, True)
    slab("glove_box_handle", rounded([(.690, .37), (.690, .47), (.704, .47), (.704, .37)], .004), "x", 1.876, 1.890, "trim", COL, .002)


def dash_vents():
    """Two slatted outlets on top of the dashboard with a loudspeaker mesh between them."""
    dz = lambda x: float(np.interp(x, [1.60, 1.72, 1.82, 1.866], [.872, .888, .889, .881]))
    on = lambda x, y, h=0.: Vector((x, y, dz(x) + h))
    fan = lambda x, y: .050 + (y - .050) * (1 + (x - 1.70) * .9)  # opens towards the cabin
    for name, y0, y1 in (("dash_vent_L", -.078, .004), ("dash_speaker", .012, .088), ("dash_vent_R", .096, .178)):
        o = [(x, fan(x, y)) for x, y in rounded([(1.652, y0), (1.652, y1), (1.775, y1), (1.775, y0)], .010)]
        tube(f"{name}_frame", [on(x, y, .0012) for x, y in o], .0024, "black_satin", COL, 8, True)
        if name == "dash_speaker":
            patch(f"{name}_back", o, lambda x, y: on(x, y, .0006), "black", COL, .02)
            uv_box(patch(name, o, lambda x, y: on(x, y, .0020), "mesh", COL, .02), .0036, 1.732)
            continue
        patch(f"{name}_back", o, lambda x, y: on(x, y, .0006), "black", COL, .02)
        for i in range(8):
            x = 1.6625 + i * .0145
            rows = [[on(x - .0052, y, .0004), on(x - .0040, y, .0046), on(x + .0024, y, .0062), on(x + .0042, y, .0046), on(x + .0012, y, .0004)] for y in np.linspace(fan(x, y0) + .003, fan(x, y1) - .003, 5)]
            loft(f"{name}_slat{i + 1}", rows, "black_satin", COL, True, True, 30)
        m = (y0 + y1) / 2
        slab(f"{name}_key", rounded([(1.700, m - .008), (1.700, m + .008), (1.722, m + .008), (1.722, m - .008)], .003), "z", .888, .8955, "trim", COL, .0015)


def vent(name, x, y0, y1, z0, z1, n=3):
    slab(name, rounded([(z0, y0), (z0, y1), (z1, y1), (z1, y0)], .006), "x", x - .03, x, "black", COL, .002)
    frame = rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], .006)
    tube(name + "_frame", [(x + .001, y, z) for y, z in frame], .0022, "trim", COL, 8, True)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / (n + 1)
        slab(f"{name}_blade{i + 1}", [(z - .0016, y0 + .003), (z - .0016, y1 - .003), (z + .0016, y1 - .003), (z + .0016, y0 + .003)], "x", x - .004, x + .003, "black_satin", COL, .0008)
    y, z = (y0 + y1) / 2, z0 + (z1 - z0) / 2
    slab(name + "_tab", [(z - .005, y - .009), (z - .005, y + .009), (z + .005, y + .009), (z + .005, y - .009)], "x", x - .002, x + .008, "chrome_satin", COL, .002)


# ---------------------------------------------------------------- instruments
def arc(name, lay, c, r0, r1, a0, a1, mat, h=.0006, parts=1, gap=0.):
    """Flat ring segment, split into parts. Angles in degrees, clockwise from the top."""
    v, f = [], []
    for i in range(parts):
        b0 = a0 + (a1 - a0) * i / parts + gap / 2
        b1 = a0 + (a1 - a0) * (i + 1) / parts - gap / 2
        m = max(2, int(abs(b1 - b0) / 5))
        k = len(v)
        for a in np.radians(np.linspace(b0, b1, m + 1)):
            v += [lay(c[0] + math.sin(a) * r, c[1] + math.cos(a) * r, h) for r in (r0, r1)]
        f += [(k + 2 * j, k + 2 * j + 1, k + 2 * j + 3, k + 2 * j + 2) for j in range(m)]
    return add(name, v, f, mat, COL)


def gauge(name, lay, c, r, a0, a1, labels, value, unit, minor=4):
    """Round instrument drawn on the screen: rim, scale, numbers and needle. value runs from 0 to 1."""
    n = len(labels) - 1
    P = lambda a, q, h: lay(c[0] + math.sin(a) * q, c[1] + math.cos(a) * q, h)
    add(name + "_face", [P(a, r, .0012) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], [tuple(range(72))], "gauge", COL)
    arc(name + "_rim", lay, c, r * .985, r * 1.015, 0, 360, "chrome_satin", .0018)
    arc(name + "_glow", lay, c, r * .955, r * .970, a0, a1, "screen_dim", .0018)
    for i in range(n * minor + 1):
        a, major = a0 + (a1 - a0) * i / n / minor, i % minor == 0
        arc(f"{name}_tick{i}", lay, c, r * (.80 if major else .87), r * .94, a - (1.3 if major else .55), a + (1.3 if major else .55), "light_white", .0020)
    for i, body in enumerate(labels):
        a = math.radians(a0 + (a1 - a0) * i / n)
        text(f"{name}_number{i}", body, lambda u, v, a=a: lay(c[0] + math.sin(a) * r * .64 + u, c[1] + math.cos(a) * r * .64 + v, .0020), min(.0062, r * .125), "light_white", COL)
    text(name + "_unit", unit, lambda u, v: lay(c[0] + u, c[1] - r * .52 + v, .0020), r * .10, "screen_ui", COL)
    pointer(name, P, r, a0 + (a1 - a0) * value)


def pointer(name, P, r, deg):
    a = math.radians(deg)
    v = [P(a + math.pi + .25, r * .16, .0036), P(a + math.pi - .25, r * .16, .0036), P(a - .012, r * .90, .0036), P(a + .012, r * .90, .0036)]
    add(name + "_needle", v, [(0, 1, 2, 3)], "screen_accent", COL)
    add(name + "_hub", [P(b, r * .105, .0042) for b in np.linspace(0, 2 * math.pi, 32, endpoint=False)], [tuple(range(32))], "gauge", COL)
    add(name + "_hub_rim", [P(b, q, .0040) for b in np.linspace(0, 2 * math.pi, 33) for q in (r * .10, r * .125)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(32)], "chrome_satin", COL)


def cluster():
    n = Vector((.965, 0, .262)).normalized()
    c = Vector((1.838, DRIVER, .842))
    right, up = Vector((0, 1, 0)), Vector((-.262, 0, .965))

    def lay(u, v, h=0.):
        return c + right * u + up * v + n * (h + .034 * (u / .24) ** 2)  # the outer screens turn towards the driver
    rows = []
    for x, sc, d in ((1.62, .72, 0), (1.70, .90, 0), (1.80, .985, 0), (1.896, 1.0, 0), (1.906, 1.0, .0012), (1.912, 1.0, .0045), (1.913, 1.0, .0085), (1.908, 1.0, .0120), (1.890, 1.0, .0135), (1.80, .985, .0140)):
        rows.append([(x + .018 * math.sin(t), DRIVER + (.272 - d) * math.copysign(abs(math.cos(t)) ** .36, math.cos(t)), .796 + (.142 * sc - d) * math.sin(t) ** .62) for t in np.linspace(0, math.pi, 61)])
    loft("cluster_hood", rows, "leather", COL, angle=80)
    for k in (0, .008):
        stitches(f"cluster_hood_stitch{int(k * 1e3)}", [Vector(p) + Vector((-.010 - k, 0, .0006)) for p in rows[3][6:55]])
    us = np.linspace(-.254, .254, 25)
    add("cluster_panel", [lay(u, w, -.004) for u in us for w in (-.075, .066 - .042 * max(0, (abs(u) - .205) / .049) ** 1.6)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)], "lamp_gloss", COL)
    # Bright trim below the panel, dips around the column
    lip = curve([lay(-.254, -.074, .004), lay(-.150, -.072, .004), lay(-.105, -.066, .008), lay(0, -.064, .010), lay(.105, -.066, .008), lay(.150, -.072, .004), lay(.254, -.074, .004)], 6)
    tube("cluster_lower_trim", lip, .0035, "dark_metal", COL, 10)
    # One curved screen with five round instruments, the rev counter in the middle
    us = np.linspace(-.248, .248, 41)
    add("cluster_screen", [lay(u, w, .0004) for u in us for w in (-.066, .063 - .040 * max(0, (abs(u) - .200) / .048) ** 1.6)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(40)], "screen", COL)
    f, R = lambda u, v, h=0.: lay(u, v, .0014 + h), .0590
    T = lambda tag, body, x, y, h, mat="light_white": text(f"cluster_{tag}", body, lambda u, v: lay(x + u, y + v, .0024), h, mat, COL)
    gauge("oil_temperature", lay, (-.206, -.004), .0330, -125, 125, ("40", "90", "150"), .42, "\u00b0C oil")
    gauge("speedometer", lay, (-.122, -.002), .0450, -135, 135, ("0", "50", "100", "150", "200", "250", "300", "350"), .0, "km/h", 5)
    gauge("oil_pressure", lay, (.122, -.002), .0450, -135, 135, ("0", "1", "2", "3", "4", "5"), .30, "bar", 5)
    gauge("fuel", lay, (.206, -.004), .0330, -125, 125, ("0", "\u00bd", "1"), .72, "fuel")
    ang = lambda k: -126 + 25.2 * k
    add("tachometer_face", [f(math.sin(t) * R, math.cos(t) * R) for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)], [tuple(range(96))], "gauge", COL)
    arc("tachometer_rim", f, (0, 0), R * .985, R * 1.02, 0, 360, "chrome_satin", .0008)
    for k in range(51):
        major, a = k % 5 == 0, ang(k / 5)
        arc(f"tachometer_tick{k}", f, (0, 0), R * (.80 if major else .87), R * .945, a - (1.2 if major else .45), a + (1.2 if major else .45), "screen_red" if k >= 45 else "light_white", .0010)
    for k in range(11):
        a = math.radians(ang(k))
        text(f"tachometer_number{k}", str(k), lambda u, v, a=a: f(math.sin(a) * R * .675 + u, math.cos(a) * R * .675 + v, .0010), .0068, "screen_red" if k >= 9 else "light_white", COL)
    arc("tachometer_redline", f, (0, 0), R * .950, R * .975, ang(9), ang(10), "screen_red", .0010)
    logo("tachometer_logo", lambda u, w, h: f(u - .0101, w + .0130, .0010 + h), .0046, .0052, "screen_accent", COL, .0002)
    text("tachometer_speed", "0", lambda u, v: f(u, v - .0265, .0012), .0125, "light_white", COL)
    text("tachometer_unit", "km/h", lambda u, v: f(u, v - .0385, .0012), .0030, "light_white", COL)
    text("tachometer_note", "1/min \u00d7 1000", lambda u, v: f(u, v + .0085, .0010), .0022, "light_white", COL)
    pointer("tachometer", lambda a, q, h: f(math.sin(a) * q, math.cos(a) * q, h - .0010), R, ang(0))
    T("clock", "16:38", -.160, -.0540, .0044)
    T("temperature", "24.5 \u00b0C", .172, -.0540, .0044)
    T("mode", "NORMAL", .128, -.0590, .0038, "screen_ui")
    lim = (.066, .0500)
    arc("cluster_limit_plate", lay, lim, 0, .0062, 0, 360, "light_white", .0012)
    arc("cluster_limit_rim", lay, lim, .0062, .0078, 0, 360, "screen_red", .0014)
    text("cluster_limit_text", "30", lambda u, v: lay(lim[0] + u, lim[1] + v, .0022), .0048, "gauge", COL)


# ---------------------------------------------------------------- console
def well(name, outline, lay, depth, wall, floor_, taper=.94):
    """Open box sunk below a surface."""
    c = np.mean(outline, 0)
    k = [tuple(c + (np.array(p) - c) * taper) for p in outline]
    e = [tuple(c + (np.array(p) - c) * (taper - .06)) for p in outline]
    loft(name, [[lay(*p, .0012) for p in outline], [lay(*p, -.002) for p in outline], [lay(*p, -depth + .006) for p in k], [lay(*p, -depth) for p in e]], wall, COL, True, angle=50)
    return patch(name + "_floor", e, lambda x, y: lay(x, y, -depth), floor_, COL, .03)


def console():
    xs, zs = [1.86, 1.95, 2.05, 2.20, 2.45, 2.66], [.668, .632, .600, .574, .560, .556]
    top = lambda x: float(np.interp(x, xs, zs))
    wide = lambda x: float(np.interp(x, [1.86, 2.1, 2.66], [.128, .118, .104]))
    lay = lambda x, y, h=0.: Vector((x, y, top(x) + h))
    for s, nm in SIDES:
        rows = []
        for x in np.linspace(1.80, 2.66, 24):
            z, w = top(max(x, 1.86)), wide(x)
            rows.append([(x, s * (w + .012), .20), (x, s * (w + .010), z - .090), (x, s * (w + .004), z - .030), (x, s * w, z - .004), (x, s * (w - .003), z + .0015), (x, s * (w - .009), z + .0015), (x, s * (w - .010), z - .004)])
        o = loft(f"console_side_{nm}", rows, "leather", COL, angle=30)
        flip_out(o, s)
        tube(f"console_edge_{nm}", [lay(x, s * (wide(x) - .0095), .0012) for x in np.linspace(1.865, 2.655, 30)], .0016, "chrome_satin", COL, 8)
        for k in (0, .009):
            stitches(f"console_stitch_{nm}{int(k * 1e3)}", [(x, s * (wide(x) + .0105), top(x) - .070 - k) for x in np.linspace(1.92, 2.62, 60)])
        slab(f"console_knee_{nm}", rounded([(1.90, .44), (1.94, .53), (2.44, .455), (2.50, .40), (2.50, .30), (1.96, .30)], .03), "y", *sorted((s * .1275, s * .1335)), "leather", COL, .003)
    w = lambda x: wide(x) - .010
    gloss = [(x, w(x)) for x in np.linspace(1.866, 2.222, 9)] + [(x, -w(x)) for x in np.linspace(2.222, 1.866, 9)]
    climate = rounded([(1.930, -.050), (1.930, .050), (1.985, .050), (1.985, -.050)], .006)
    pocket = rounded([(2.146, -.044), (2.146, .044), (2.212, .036), (2.212, -.036)], .008)
    sheet("console_gloss", gloss, [climate, pocket], lay, "lamp_gloss", COL, .012)
    carbon = [(x, w(x)) for x in np.linspace(2.224, 2.66, 9)] + [(x, -w(x)) for x in np.linspace(2.66, 2.224, 9)]
    tray = rounded([(2.250, -.062), (2.250, .062), (2.462, .056), (2.462, -.056)], .022)
    pad = rounded([(2.482, -.034), (2.482, .034), (2.522, .034), (2.522, -.034)], .006)
    sheet("console_rear", carbon, [tray, pad], lay, "black_satin", COL, .014)
    for s, nm in SIDES:  # bright rails beside the open tray
        rows = [[lay(x, s * (wide(x) - a), h) for a, h in ((.0110, -.002), (.0105, .0050), (.0125, .0070), (.0230, .0062), (.0260, .0040), (.0270, -.002))] for x in np.linspace(2.232, 2.650, 20)]
        loft(f"console_rail_{nm}", rows, "chrome_satin", COL, True, True, 35)
    well("console_tray", tray, lay, .058, "black_satin", "rubber")
    tube("console_tray_rim", [lay(x, y, .0012) for x, y in tray], .0026, "chrome_satin", COL, 10, True)
    lid = rounded([(2.392, -.046), (2.392, .046), (2.452, .043), (2.452, -.043)], .010)
    bevel(solidify(patch("console_tray_cover", lid, lambda x, y: lay(x, y, -.008), "black_satin", COL, .03), .006, 0), .002)
    text("console_tray_symbol", "P", lambda u, v: lay(2.422 - v, u, -.0044), .010, "letters", COL)
    well("console_button_well", pad, lay, .004, "black_satin", "black_satin", 1)
    for s, nm in SIDES:
        q = rounded([(2.485, s * .002), (2.485, s * .031), (2.519, s * .031), (2.519, s * .002)], .003)
        patch(f"console_button_{nm}", q, lambda x, y: lay(x, y, .0008), "chrome_satin", COL, .03)
        text(f"console_button_text_{nm}", "P" if s < 0 else "\u2195", lambda u, v: lay(2.502 - v, s * .0165 + u, .0012), .008, "letters", COL)
    # Climate panel: display, two knurled knobs, three toggles in a bright recess
    for s, nm in SIDES:
        text(f"climate_display_{nm}", "22.0", lambda u, v: lay(1.906 - v, s * .036 + u, .0008), .0085, "light_white", COL)
        c, ax = lay(1.955, s * .083), Vector((.30, 0, .95))
        revolve(f"console_knob_{nm}", c, ax, [(.0205, 0), (.0205, .003), (.0178, .004), (.0178, .015), (.0165, .0175), (.0125, .0175), (.0120, .0165)], "dark_metal", COL, 48, 25)
        revolve(f"console_knob_cap_{nm}", c + ax.normalized() * .0165, ax, [(.0120, 0), (.0110, .0008)], "lamp_gloss", COL)
        v, a = [], ax.normalized().orthogonal().normalized()
        e = ax.normalized().cross(a)
        fs = []
        for i in range(40):  # knurling
            t, k = 2 * math.pi * i / 40, len(v)
            for h in (.0048, .0145):
                for dt, r in ((-.045, .0177), (0, .0188), (.045, .0177)):
                    v.append(c + (a * math.cos(t + dt) + e * math.sin(t + dt)) * r + ax.normalized() * h)
            fs += [(k, k + 1, k + 4, k + 3), (k + 1, k + 2, k + 5, k + 4)]
        add(f"console_knurl_{nm}", v, fs, "dark_metal", COL, 20)
        text(f"console_icon_{nm}", "A/C" if s > 0 else "AUTO", lambda u, v: lay(1.990 - v, s * .083 + u, .0008), .0042, "light_white", COL)
    well("climate_recess", climate, lay, .010, "black_satin", "lamp_gloss", .99)
    for i in range(3):
        y = (i - 1) * .030
        q = [(1.940, .010), (1.944, .015), (1.962, .010), (1.966, .002), (1.966, -.009), (1.940, -.009)]
        bevel(add(f"climate_toggle_{i + 1}", [lay(x, y + d, h) for d in (-.0105, .0105) for x, h in q], [tuple(range(6)), tuple(range(6, 12))] + [(j, (j + 1) % 6, (j + 1) % 6 + 6, j + 6) for j in range(6)], "trim", COL, 25), .0012)
        for j in range(5):
            slab(f"climate_grip_{i + 1}{j + 1}", [(1.9455 + j * .0032, y - .009), (1.9455 + j * .0032, y + .009), (1.9470 + j * .0032, y + .009), (1.9470 + j * .0032, y - .009)], "z", *(top(1.9455 + j * .0032) + h for h in (.012 - j * .0006, .0158 - j * .0009)), "trim", COL, .0003)
        text(f"climate_label_{i + 1}", ("TEMP", "FAN", "TEMP")[i], lambda u, v, y=y: lay(1.977 - v, y + u, -.0092), .0040, "letters", COL)
    # Gear lever on a raised plinth
    plinth = rounded([(2.004, -.070), (2.004, .070), (2.142, .067), (2.142, -.067)], .012)
    grow = lambda k: [tuple(np.mean(plinth, 0) + (np.array(p) - np.mean(plinth, 0)) * k) for p in plinth]
    loft("gear_plinth", [[lay(*p, h) for p in grow(k)] for h, k in ((-.002, .97), (.007, .97), (.009, 1.0), (.0145, 1.0), (.0175, .985), (.0175, .955))], "dark_metal", COL, True, angle=30)
    patch("gear_boot_base", grow(.960), lambda x, y: lay(x, y, .0170), "alcantara", COL, .02)
    for s, nm in SIDES:
        for k in (0, .0075):
            stitches(f"gear_boot_stitch_{nm}{int(k * 1e3)}", [lay(x, s * (.052 - k), .0176) for x in np.linspace(2.014, 2.133, 40)])
        tube(f"gear_boot_seam_{nm}", [lay(x, s * .0483, .0172) for x in np.linspace(2.012, 2.135, 6)], .0008, "piping", COL, 6)
    c, m, rows = Vector((2.072, 0, 0)), 72, []
    for t in np.linspace(0, 1, 26):  # soft cover: square at the plinth, gathered into folds below the collar
        r = .0310 * (1 - t) ** 1.25 + .0185 + .0035 * math.sin(math.pi * t) * math.sin(9 * t + .5)
        e, ring_ = .45 + .55 * min(1, t * 1.8), []
        for i in range(m):
            a = 2 * math.pi * i / m
            q = r * (1 + .20 * math.sin(math.pi * min(1, t * 1.1)) ** 1.5 * math.cos(5 * a + 2.2 * t + .6 * math.sin(3 * a)))
            ring_.append(c + Vector((q * 1.12 * math.copysign(abs(math.cos(a)) ** e, math.cos(a)) + .006 * t, q * math.copysign(abs(math.sin(a)) ** e, math.sin(a)), top(2.072) + .0165 + .066 * t)))
        rows.append(ring_)
    loft("gear_boot", rows, "alcantara", COL, True, True, 80)
    base, ax = Vector((2.078, 0, top(2.072) + .080)), Vector((.10, 0, 1)).normalized()
    revolve("gear_column", base, ax, [(.0205, -.004), (.0195, .002), (.0165, .030), (.0170, .046), (.019, .052)], "chrome_satin", COL, 48)
    for s, nm in SIDES:
        slab(f"gear_column_window_{nm}", rounded([(base.x - .007, base.z + .006), (base.x - .0045, base.z + .036), (base.x + .0105, base.z + .036), (base.x + .009, base.z + .006)], .004), "y", *sorted((s * .013, s * .0186)), "trim", COL, .001)
    k = base + ax * .074
    revolve("gear_ball", k, ax, [(.0185, -.0235), (.0245, -.0170), (.0282, -.006), (.0285, .004), (.0262, .0125), (.0235, .0175)], "alcantara", COL, 56)
    revolve("gear_cap_ring", k, ax, [(.0240, .0160), (.0243, .0190), (.0232, .0205), (.0205, .0205), (.0200, .0190)], "chrome", COL, 56)
    revolve("gear_cap", k, ax, [(.0203, .0185), (.0190, .0212), (.0140, .0230), (.0060, .0238)], "lamp_gloss", COL, 48)
    e1 = Vector((0, 1, 0))
    e2 = e1.cross(ax) * (1 if e1.cross(ax).x < 0 else -1)
    on = lambda u, v, h=0.: k + e1 * u + e2 * v + ax * (.0246 - 7.5 * (u * u + v * v) + h)
    gate = [[(-.0072, .0062), (-.0072, -.0062)], [(0, .0062), (0, -.0062)], [(.0072, .0062), (.0072, -.0062)], [(-.0120, 0), (.0072, 0)], [(-.0120, 0), (-.0120, .0062)]]
    ribbons("gear_pattern", gate, on, .0008, "light_white", COL, .0002)
    for body, u, v in (("1", -.0072, .0096), ("3", 0, .0096), ("5", .0072, .0096), ("2", -.0072, -.0096), ("4", 0, -.0096), ("6", .0072, -.0096), ("R", -.0128, .0096)):
        text(f"gear_text_{body}", body, lambda a, b, u=u, v=v: on(u + a, v + b), .0036, "light_white", COL)
    # Pocket behind the lever with the badge on its front wall
    well("console_pocket", pocket, lay, .040, "chrome_satin", "rubber", .90)
    slab("gear_badge", rounded([(top(2.146) - .024, -.034), (top(2.146) - .024, .034), (top(2.146) - .004, .034), (top(2.146) - .004, -.034)], .003), "x", 2.147, 2.1525, "black_satin", COL, .001)
    logo("gear_logo", lambda u, v, h: Vector((2.1528 + h, u - .0158, top(2.146) - .0205 + v)), .0072, .0125, "screen_accent", COL, .0002)
    # Armrest: padded lid with stitching over a box
    lid = rounded([(2.545, -.080), (2.545, .080), (2.90, .090), (2.90, -.090)], .035)
    c = np.mean(lid, 0)
    rows = [[Vector((*(c + (np.array(p) - c) * k), .572 + h + .010 * (p[0] - 2.55) / .35)) for p in lid] for h, k in ((0, .95), (.006, .985), (.026, 1.0), (.044, .985), (.054, .95), (.060, .86), (.063, .6), (.064, .2))]
    loft("armrest", rows, "leather", COL, True, True, 80)
    ring_ = [Vector((*(c + (np.array(p) - c) * .925), .6295 + .010 * (p[0] - 2.55) / .35)) for p in lid + lid[:1]]
    stitches("armrest_stitch", ring_)
    slab("armrest_box", [(2.60, -.085), (2.60, .085), (2.92, .085), (2.92, -.085)], "z", .20, .575, "leather", COL, .01)


# ---------------------------------------------------------------- steering wheel
def steering_wheel():
    q, c = Matrix.Rotation(math.radians(-113), 3, "Y"), Vector((2.036, DRIVER, .738))
    W = lambda up, right, h=0.: c + q @ Vector((up, right, -h))  # h points at the driver
    axis, D = q @ Vector((0, 0, -1)), -.020  # the hub sits deeper than the rim
    n, k, rows = 120, 22, []
    for i in range(n):  # thicker where the hands go
        t = 2 * math.pi * i / n
        r = .0158 + .0022 * math.exp(-((abs(math.degrees(math.atan2(math.sin(t), math.cos(t)))) - 78) / 17) ** 2)
        d = Vector((math.cos(t), math.sin(t)))
        rows.append([W(d.x * (.178 + r * math.cos(a)), d.y * (.181 + r * math.cos(a)), r * 1.10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
    loft("steering_rim", rows + rows[:1], "alcantara", COL, True, angle=80)
    for s, nm in SIDES:  # leather joints in the rim
        for j, a in enumerate((38, 128)):
            t = math.radians(a)
            tube(f"steering_joint_{nm}{j + 1}", [W(math.cos(t) * (.178 + .0166 * math.cos(b)), s * math.sin(t) * (.181 + .0166 * math.cos(b)), .0181 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .0007, "piping", COL, 6, True)
    stitches("steering_stitch", [W(.1612 * math.cos(t), .1642 * math.sin(t), .003) for t in np.linspace(0, 2 * math.pi, 220)], .0018)
    revolve("steering_hub", W(0, 0, D), axis, [(.050, -.040), (.070, -.030), (.0755, -.012), (.0755, .004), (.0730, .010), (.0660, .0125), (.0610, .0115), (.0585, .008)], "black_satin", COL, 96, 30)
    revolve("steering_airbag", W(0, 0, D), axis, [(.0580, .006), (.0572, .0115), (.0550, .0135), (.0400, .0165), (.0200, .0180), (.004, .0184)], "leather", COL, 96, 40)
    crest("steering_crest", lambda a, b, h: W(b * .044 + .001, a * .035, D + .0190 + h * .35))
    text("steering_airbag_text", "AIRBAG", lambda u, v: W(-.034 + v, u, D + .0180), .0030, "letters", COL)
    box = lambda name, outline, h0, h1, mat, bev: bevel(add(name, [W(a, b, h) for h in (h0, h1) for a, b in outline], [tuple(range(len(outline))), tuple(range(len(outline), 2 * len(outline)))]
                                                          + [(i, (i + 1) % len(outline), (i + 1) % len(outline) + len(outline), i + len(outline)) for i in range(len(outline))], mat, COL, 30), bev)
    for s, nm in SIDES:
        # Side spoke: tall at the hub, slopes down to the rim
        rows = []
        for r, hi, lo, h, d in ((.045, .052, -.030, D - .002, .010), (.070, .049, -.030, D + .001, .010), (.100, .042, -.026, D + .006, .009), (.135, .033, -.018, D + .013, .008), (.160, .028, -.012, D + .018, .007), (.172, .026, -.010, D + .020, .006)):
            m, e = (hi + lo) / 2, (hi - lo) / 2
            rows.append([W(m + a * e, s * r, h + b * d) for a, b in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.25] * 4, 5)])
        loft(f"steering_spoke_{nm}", rows, "black_satin", COL, True, True, 40)
        tilt = lambda b: D + .006 + (b - .100) * .20 + .0085
        P = lambda a, b, h: W(a, s * b, tilt(b) + h)
        pod = rounded([(-.021, .080), (.026, .084), (.0225, .152), (-.010, .152)], .006)
        for tag, sc, h0, h1, mat in (("frame", 1.0, -.004, .0022, "trim"), ("face", .90, .0015, .0034, "black_satin")):
            m = np.mean(pod, 0)
            o = [tuple(m + (np.array(p) - m) * sc) for p in pod]
            kk = len(o)
            bevel(add(f"steering_pod_{tag}_{nm}", [P(a, b, h) for h in (h0, h1) for a, b in o], [tuple(range(kk)), tuple(range(kk, 2 * kk))] + [(i, (i + 1) % kk, (i + 1) % kk + kk, i + kk) for i in range(kk)], mat, COL, 30), .001)
        for j, (a0, b0, a1, b1) in enumerate(((.0125, .086, .0125, .147), (-.006, .086, -.004, .147), (.0125, .101, -.005, .101), (.0125, .131, -.004, .131))):
            tube(f"steering_pod_gap_{nm}{j + 1}", [P(a0, b0, .0034), P(a1, b1, .0034)], .0006, "black", COL, 6)
        rows = []
        for t in np.linspace(-1, 1, 9):  # thumb roller
            rows.append([P(.0038 + .0062 * math.cos(a), .116 + .0125 * t, .002 + (.0062 - .001 * t ** 4) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)])
        loft(f"steering_roller_{nm}", rows, "chrome_satin", COL, True, True, 30)
        for body, a, b in ((("\u25c4", .0035, .0935), ("OK", .0175, .116), ("\u25ba", .0035, .139), ("\u25c6", -.0105, .116)) if s > 0 else (("+", .0035, .0935), ("VOL", .0175, .116), ("\u2013", .0035, .139), ("\u2022", -.0105, .116))):
            text(f"steering_key_{nm}_{int(b * 1e3)}{int(a * 1e4)}", body, lambda u, v, a=a, b=b: W(a + v, s * b + u, tilt(b) + .0039), .0034, "letters", COL)
        # Rotary controls below the spokes
        for i, (a, b, lab) in enumerate(((-.050, .088, "MODE"),) if s > 0 else ()):
            o, z = W(a, s * b, D + .004), axis
            tube(f"steering_dial_arm_{nm}{i + 1}", [W(a * .62, s * b * .66, D - .002), W(a * .98, s * b * .98, D + .001)], .0125, "black_satin", COL, 14)
            revolve(f"steering_dial_{nm}{i + 1}", o, z, [(.0175, -.010), (.0185, .002), (.0185, .006), (.0172, .008)], "trim", COL, 48, 25)
            revolve(f"steering_dial_ring_{nm}{i + 1}", o, z, [(.0168, .007), (.0165, .0105), (.0150, .0115), (.0142, .0105)], "chrome_satin", COL, 48, 25)
            revolve(f"steering_dial_cap_{nm}{i + 1}", o, z, [(.0140, .009), (.0137, .0145), (.0125, .0155), (.0085, .0155), (.0080, .0148)], "black_satin", COL, 48, 25)
            arc(f"steering_dial_mark_{nm}{i + 1}", lambda u, v, h, o=o: o + (q @ Vector((v, u, 0))) + axis * h, (0, 0), .0095, .0122, -8, 8, "light_white", .0158)
            text(f"steering_dial_text_{nm}{i + 1}", lab, lambda u, v, a=a, b=b: W(a - .0040 + v * .9 + .004, s * b + u, D + .0194), .0026, "letters", COL)
        # Two lower spokes that open towards the rim
        rows = []
        for a, b, w, h, d in ((-.050, .021, .0095, D - .004, .009), (-.085, .023, .0080, D, .009), (-.125, .026, .0072, D + .008, .008), (-.158, .030, .0075, D + .017, .007), (-.170, .031, .0080, D + .020, .006)):
            rows.append([W(a, s * b + w * x, h + d * y) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.35] * 4, 5)])
        loft(f"steering_lower_{nm}", rows, "dark_metal", COL, True, True, 40)
        rows = [[W(a + w * x, s * b, h + w * .7 * y) for x, y in ring(16, 1)] for b, a, w, h in ((.030, -.006, .0085, -.085), (.080, -.002, .0080, -.080), (.120, .002, .0090, -.076), (.152, .005, .0110, -.073), (.166, .006, .0090, -.072))]
        loft(f"stalk_{nm}", rows, "black_satin", COL, True, True, 50)
    box("steering_lower_bridge", rounded([(-.062, -.016), (-.062, .016), (-.076, .013), (-.076, -.013)], .003), D - .006, D + .002, "black_satin", .001)
    rows = [[W(a + r * x, r * y * 1.1, h) for x, y in ring(36, 1)] for r, a, h in ((.052, 0, D - .032), (.056, 0, D - .040), (.056, -.004, D - .075), (.050, -.010, D - .120), (.046, -.016, D - .200))]
    loft("steering_column", rows, "black_satin", COL, True, True, 40)


def crest(name, lay):
    """Porsche shield. lay(a, b, h): a right, b up, in units of the shield."""
    def piece(tag, poly, mat, h):
        patch(f"{name}_{tag}", poly, lambda a, b: lay(a, b, h), mat, COL if name.startswith("steering") else "Body", .2)

    def side(b):  # half width of the shield at height b
        return float(np.interp(b, [-.52, -.42, -.22, .05, .46], [0, .20, .38, .47, .50]))
    piece("base", rounded([(-.5, .46), (-.25, .50), (0, .47), (.25, .50), (.5, .46), (.47, .05), (.38, -.22), (.20, -.42), (0, -.52), (-.20, -.42), (-.38, -.22), (-.47, .05)], .05, 4), "gold", .0010)
    piece("cross_v", [(-.012, -.47), (.012, -.47), (.012, .30), (-.012, .30)], "decal", .0014)
    piece("cross_h", [(-.45, -.012), (.45, -.012), (.45, .012), (-.45, .012)], "decal", .0014)
    piece("band", [(-.485, .312), (.485, .312), (.485, .326), (-.485, .326)], "decal", .0014)
    for s, tag in ((1, "r"), (-1, "l")):
        for i in range(4):  # stripes: upper right and lower left of the shield as seen from the front
            b0, b1 = .030 + i * .070, .030 + i * .070 + .036
            w = side(b0) - .02
            piece(f"stripe_a{tag}{i}", [(s * .03, b0), (s * w, b0), (s * w, b1), (s * .03, b1)] if s > 0 else [(-.03, b0), (-w, b0 + .012), (-w, b0 + .026), (-.03, b1 - .012)], ("red" if i % 2 == 0 else "decal") if s > 0 else "decal", .0015)
            b1, b0 = -.030 - i * .100, -.030 - i * .100 - .050
            w = max(.05, side(b0) - .03)
            piece(f"stripe_b{tag}{i}", [(s * .03, b0), (s * w, b0), (s * w, b1), (s * .03, b1)] if s < 0 else [(.03, b0 + .012), (w, b0 + .024), (w, b0 + .040), (.03, b1 - .008)], ("red" if i % 2 == 0 else "decal") if s < 0 else "decal", .0015)
    piece("centre_rim", rounded([(-.17, .21), (.17, .21), (.16, -.08), (0, -.25), (-.16, -.08)], .03, 4), "decal", .0019)
    piece("centre", rounded([(-.148, .188), (.148, .188), (.138, -.07), (0, -.222), (-.138, -.07)], .03, 4), "gold", .0023)
    horse = [(-.055, -.135), (-.028, -.130), (-.020, -.060), (.004, -.030), (.030, -.075), (.022, -.125), (.050, -.125), (.058, -.065), (.050, -.015), (.075, .020), (.105, .015), (.100, .040), (.062, .052), (.058, .085),
             (.085, .100), (.075, .125), (.045, .150), (.020, .142), (.002, .105), (-.010, .060), (-.040, .040), (-.085, .055), (-.100, .020), (-.092, -.030), (-.075, .015), (-.052, -.010), (-.060, -.070)]
    piece("horse", horse, "decal", .0028)
    lettering(f"{name}_word", "PORSCHE", lambda u, v: lay(u, .372 + v, .0015), .066, .072, .020, "decal", COL if name.startswith("steering") else "Body", .55)


# ---------------------------------------------------------------- belts
def belt(s, nm):
    """Three-point belt hanging beside the seat, from the pillar guide down to the sill."""
    pts = [(2.935, .588, 1.040), (2.905, .606, 1.010), (2.800, .634, .900), (2.680, .648, .740), (2.590, .652, .580), (2.530, .654, .420), (2.500, .655, .265)]
    path = curve([(x, s * y, z) for x, y, z in pts], 7)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        k = min(1, i / 9)
        face = Vector((-1, -s * (.9 * k + .15), .2 * (1 - k)))  # turns towards the cabin on its way down
        a = t.cross(face).normalized() * .0235
        rows.append([p - a, p - a * .5, p, p + a * .5, p + a])
    solidify(loft(f"belt_{nm}", rows, "belt", COL, angle=80), .0016, 0)
    slab(f"belt_guide_{nm}", rounded([(2.895, .985), (2.895, 1.085), (2.975, 1.085), (2.975, .985)], .02), "y", *sorted((s * .592, s * .618)), "black_satin", COL, .006)
    slab(f"belt_guide_slot_{nm}", rounded([(2.905, 1.020), (2.905, 1.034), (2.965, 1.050), (2.965, 1.036)], .005), "y", *sorted((s * .588, s * .594)), "black", COL, .001)
    # Latch plate hanging on the belt
    q, d = path[24], (path[25] - path[23]).normalized()
    n = d.cross((rows[24][4] - rows[24][0]).normalized()).normalized()
    if n.x > 0:
        n = -n
    a = n.cross(d).normalized()
    B = lambda u, v, h: q + a * u + d * v + n * h
    for tag, o, h0, h1, mat in (("cover", rounded([(-.031, -.012), (.031, -.012), (.031, .010), (-.031, .010)], .005), .002, .008, "trim"), ("plate", rounded([(-.012, .008), (.012, .008), (.011, .040), (-.011, .040)], .004), .003, .0055, "chrome")):
        k = len(o)
        bevel(add(f"belt_latch_{tag}_{nm}", [B(u, v, h) for h in (h0, h1) for u, v in o], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], mat, COL, 30), .001)
    c = B(0, -.045, .0012)
    revolve(f"belt_stop_{nm}", c, n, [(.0055, 0), (.0050, .003), (.003, .004)], "red", COL, 20)
    b = Vector((2.555, s * .112, .530))
    slab(f"belt_buckle_{nm}", rounded([(b.x - .024, b.z - .075), (b.x - .026, b.z + .030), (b.x + .010, b.z + .036), (b.x + .018, b.z - .070)], .006), "y", b.y - .0085, b.y + .0085, "trim", COL, .003)
    slab(f"belt_button_{nm}", rounded([(b.x - .024, b.z + .006), (b.x - .024, b.z + .034), (b.x - .006, b.z + .037), (b.x - .006, b.z + .010)], .003), "y", b.y - .0092, b.y + .0092, "red", COL, .0015)


# ---------------------------------------------------------------- doors
def door(s, nm):
    xs = np.linspace(1.70, 2.86, 30)

    def lay(x, z, h=0.):
        """Point on the card; h moves it into the cabin."""
        d = float(np.interp(z, [.30, .42, .60, .72, .80, .862], [.060, .070, .062, .066, .050, .030]))
        return Vector((x, s * (side_y(x, z) - d - h), z))
    zs = [.300, .36, .42, .50, .58, .66, .72, .77, .82, .85, .866]
    loft(f"door_card_{nm}", [[lay(x, min(z, side_glass(x)), .012 * (z > .76) * (z < .86)) for z in zs] for x in xs], "leather", COL, angle=60)
    for k in (0, .009):
        stitches(f"door_stitch_top_{nm}{int(k * 1e3)}", [lay(x, .780 + k, .0125) for x in np.linspace(1.80, 2.80, 110)])
    # Patterned insert with a stitched border, loudspeaker mesh in front of it
    ins = rounded([(2.290, .545), (2.250, .640), (2.300, .690), (2.74, .702), (2.805, .660), (2.805, .560), (2.74, .535)], [.03, .04, .04, .05, .05, .04, .03])
    patch(f"door_insert_{nm}", ins, lambda x, z: lay(x, z, .0035), "alcantara", COL, .03)
    tube(f"door_insert_edge_{nm}", [lay(x, z, .003) for x, z in ins], .0020, "piping", COL, 6, True)
    mesh = rounded([(1.795, .462), (2.175, .472), (2.150, .515), (2.030, .628), (1.985, .628)], [.015, .015, .02, .03, .04])
    uv_box(patch(f"door_speaker_{nm}", mesh, lambda x, z: lay(x, z, .004), "mesh", COL, .03), .0042, 1.732)
    patch(f"door_speaker_back_{nm}", mesh, lambda x, z: lay(x, z, .0025), "black", COL, .03)
    tube(f"door_speaker_edge_{nm}", [lay(x, z, .0035) for x, z in mesh], .0026, "black_satin", COL, 8, True)
    q = rounded([(1.850, .474), (1.850, .488), (1.905, .488), (1.905, .474)], .002)
    bevel(solidify(patch(f"door_speaker_badge_{nm}", q, lambda x, z: lay(x, z, .0065), "chrome_satin", COL, .05), .002, 0), .0005)
    lettering(f"door_speaker_text_{nm}", "PORSCHE", lambda u, v: lay(1.8775 + s * u, .4778 + v, .0080), .0066, .0042, .0010, "decal", COL, .5)
    low = [(1.765, .420), (1.785, .540), (1.850, .645), (1.960, .700), (2.120, .718), (2.300, .726), (2.560, .730), (2.830, .732)]
    for k in (0, .008):
        stitches(f"door_stitch_low_{nm}{int(k * 1e3)}", [lay(p.x, p.y + k, .002) for p in curve([Vector((*p, 0)) for p in low], 18)])
    # Opener: dark lever in a recess, lock keys in front of it, bright strip behind
    esc = rounded([(1.985, .716), (1.990, .772), (2.140, .776), (2.205, .752), (2.190, .724)], [.02, .02, .03, .02, .02])
    patch(f"door_opener_recess_{nm}", esc, lambda x, z: lay(x, z, .0045), "black", COL, .02)
    tube(f"door_opener_frame_{nm}", [lay(x, z, .005) for x, z in esc], .0030, "black_satin", COL, 10, True)
    rows = [[lay(x, .748 + .5 * w * b, .010 + .016 * math.sin(math.pi * min(1, k * 1.15)) ** .7 + .005 * a) for a, b in ring(18, 1)] for k, x, w in ((0, 2.010, .026), (.15, 2.030, .036), (.4, 2.075, .036), (.7, 2.130, .030), (1, 2.175, .018))]
    loft(f"door_opener_{nm}", rows, "dark_metal", COL, True, True, 60)
    for i, z in enumerate((.728, .757)):
        o = rounded([(1.935, z - .012), (1.935, z + .012), (1.968, z + .012), (1.968, z - .012)], .004)
        o = patch(f"door_lock_key_{nm}{i + 1}", o, lambda x, w: lay(x, w, .012), "black_satin", COL, .02)
        flip_out(o, -s)
        bevel(solidify(o, .006), .0012)
        text(f"door_lock_icon_{nm}{i + 1}", "\u25cb" if i else "\u25cf", lambda u, v, z=z: lay(1.9515 + s * u, z + v, .0128), .0060, "letters", COL)
    strip_ = rounded([(2.235, .733), (2.260, .757), (2.790, .764), (2.800, .744)], [.006, .010, .004, .004])
    o = patch(f"door_strip_{nm}", strip_, lambda x, z: lay(x, z, .010), "chrome_satin", COL, .03)
    flip_out(o, -s)
    bevel(solidify(o, .010), .003)
    # Armrest with a grab handle and switches
    rows = []
    for x, z, d, h in ((2.150, .520, .014, .010), (2.180, .522, .050, .020), (2.280, .522, .066, .024), (2.500, .506, .070, .028), (2.720, .492, .064, .028), (2.810, .488, .020, .016)):
        rows.append([lay(x, z, -.004) * .0 + Vector((x, lay(x, z, d * (.5 + .5 * a)).y, z + h * b)) for a, b in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], .5, 5)])
    loft(f"door_armrest_{nm}", rows, "leather", COL, True, True, 60)
    stitches(f"door_armrest_stitch_{nm}", [Vector((x, lay(x, .50, .058).y, float(np.interp(x, [2.18, 2.28, 2.50, 2.72], [.5425, .5465, .5345, .5205])))) for x in np.linspace(2.22, 2.72, 60)])
    # Pull handle: padded arch that rises from the armrest and bends back into the door
    path = curve([Vector(p) for p in ((2.246, .520, .040), (2.222, .575, .052), (2.196, .632, .060), (2.178, .672, .064), (2.150, .698, .058), (2.112, .706, .034), (2.090, .704, -.004))], 7)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        e = Vector((-t.y, t.x, 0)).normalized()
        wide_ = .0235 - .003 * i / len(path)
        o = [(math.copysign(abs(a) ** .75, a), math.copysign(abs(b) ** .75, b)) for a, b in ring(28, 1)]
        rows.append([lay(p.x + e.x * a * wide_, p.y + e.y * a * wide_, p.z + b * .0165) for a, b in o])
    loft(f"door_pull_{nm}", rows, "alcantara", COL, True, True, 80)
    stitches(f"door_pull_stitch_{nm}", [rows[i][25] + Vector((0, -s * .0004, 0)) for i in range(2, len(rows) - 6)], .0013)
    slab(f"door_switches_{nm}", rounded([(2.275, s * (abs(lay(2.34, .52, .058).y))), (2.275, s * abs(lay(2.34, .52, .018).y)), (2.405, s * abs(lay(2.34, .52, .018).y)), (2.405, s * abs(lay(2.34, .52, .058).y))], .008), "z", .538, .5455, "trim", COL, .002)
    q = lambda x, d: Vector((x, s * abs(lay(2.34, .52, d).y), .5458))
    for i, (x, d, body) in enumerate(((2.295, .048, "\u25b2"), (2.295, .028, "\u25bc"), (2.330, .048, "\u25b2"), (2.330, .028, "\u25bc"))):
        text(f"door_switch_icon_{nm}{i + 1}", body, lambda u, v: q(x - v, d) + Vector((0, u, 0)), .0050, "letters", COL)
    arc(f"door_mirror_ring_{nm}", lambda u, v, h: q(2.373 - v, .038) + Vector((0, u, h)), (0, 0), .0120, .0128, 0, 360, "letters", .0003)
    for i in range(4):
        a = math.pi / 2 * i
        arc(f"door_mirror_mark_{nm}{i + 1}", lambda u, v, h: q(2.373 - v, .038) + Vector((0, u, h)), (.0075 * math.sin(a), .0075 * math.cos(a)), 0, .0014, 0, 360, "letters", .0003)
    # Long open pocket with a padded lip
    bin_ = rounded([(1.800, .335), (1.810, .430), (2.690, .446), (2.725, .345)], .022)
    patch(f"door_bin_{nm}", bin_, lambda x, z: lay(x, z, .0025), "black", COL, .04)
    rows = [[lay(x, z, d) for z, d in ((.318, .002), (.322, .044), (.390, .052), (.402, .049), (.404, .043), (.398, .038), (.330, .030))] for x in np.linspace(1.815, 2.700, 24)]
    loft(f"door_bin_wall_{nm}", rows, "leather", COL, False, False, 50)
    stitches(f"door_bin_stitch_{nm}", [lay(x, .388, .0522) for x in np.linspace(1.83, 2.69, 100)], .0013)
    q = rounded([(2.755, .318), (2.755, .334), (2.830, .334), (2.830, .318)], .003)
    bevel(solidify(patch(f"door_reflector_{nm}", q, lambda x, z: lay(x, z, .003), "light_red", COL, .05), .003, 0), .0008)


def side_glass(x):
    """Height of the lower edge of the side window."""
    return float(np.interp(x, [1.70, 2.80], [.852, .884]))
