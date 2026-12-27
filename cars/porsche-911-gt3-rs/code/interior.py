"""Cabin: dashboard, steering wheel, console, seats, doors and half cage (left-hand drive)."""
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
    cage()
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
    for name, i0, i1, mat in (("dash_top", 0, 8, "leather"), ("dash_recess", 8, 10, "trim"), ("dash_strip", 10, 13, "carbon"), ("dash_lower", 13, 16, "alcantara")):
        loft(name, [[pt(i, y) for i in range(i0, i1 + 1)] for y in ys], mat, COL, angle=50)
    tube("dash_strip_edge", [pt(13, y) + Vector((.001, 0, 0)) for y in ys], .0018, "chrome", COL, 6)
    for k, d in enumerate((0, .008)):
        stitches(f"dash_stitch_{k + 1}", [pt(5, y) + Vector((-.004 - d, 0, .0014)) for y in np.linspace(-.05, .72, 90)])
    stitches("dash_stitch_low", [pt(13, y).lerp(pt(14, y), .12) + Vector((.001, 0, 0)) for y in np.linspace(.14, .70, 60)])
    stopwatch()
    # Centre screen: map, media and vehicle tiles under a status line
    slab("centre_screen", rounded([(.774, -.105), (.774, .190), (.847, .190), (.847, -.105)], .006), "x", 1.850, 1.862, "screen", COL, .002)
    S = lambda y, z, h=.0004: Vector((1.8622 + h, y, z))
    tile = lambda name, y0, y1, z0, z1, mat="screen_tile", h=.0004, r=.003: patch(name, rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r), lambda y, z: S(y, z, h), mat, COL, .05)
    label = lambda name, body, y, z, h, mat="light_white", al="LEFT": text(name, body, lambda u, v: S(y + u, z + v, .0012), h, mat, COL, al)
    for i, (glyph, mat) in enumerate((("\u2302", "screen_ui"), ("\u266b", "light_white"), ("\u2706", "screen_green"), ("\u2699", "light_white"))):
        label(f"screen_menu_{i + 1}", glyph, -.0925, .831 - i * .0155, .0070, mat, "CENTER")
    tile("screen_menu_line", -.0815, -.0811, .779, .842, "screen_dim", .0006, .0001)
    label("screen_clock", "16:38", .182, .8385, .0050, al="RIGHT")
    label("screen_temperature", "24.5 \u00b0C", -.072, .8385, .0050)
    tile("screen_map", -.074, .048, .780, .8325)
    roads = [[(-.074, .797), (-.050, .800), (-.030, .812), (-.004, .809), (.018, .822), (.048, .826)], [(-.046, .780), (-.044, .800), (-.052, .832)], [(.008, .780), (.004, .809), (.014, .832)], [(-.030, .812), (-.022, .832)], [(.018, .822), (.034, .800), (.048, .796)]]
    ribbons("screen_roads", roads, lambda y, z: S(y, z, .0008), .0013, "screen_dim", COL, .006)
    ribbons("screen_route", [[(-.045, .781), (-.044, .800), (-.030, .812), (-.004, .809), (.012, .819)]], lambda y, z: S(y, z, .0011), .0018, "screen_ui", COL, .005)
    arc("screen_position", lambda u, v, h: S(.012 + u, .819 + v, h), (0, 0), 0, .0026, 0, 360, "screen_accent", .0014)
    tile("screen_media", .053, .183, .8085, .8325)
    tile("screen_cover", .056, .0765, .8112, .8298, "accent", .0008, .002)
    label("screen_track", "Altiva", .081, .8255, .0046)
    label("screen_artist", "GT3 RS Sessions", .081, .8180, .0034, "screen_ui")
    tile("screen_progress_track", .081, .178, .8122, .8130, "screen_dim", .0008, .0003)
    tile("screen_progress", .081, .121, .8122, .8130, "light_white", .0012, .0003)
    for i, (head_, body, mat) in enumerate((("TRACK", "PSM Sport", "screen_accent"), ("DRS", "Ready", "screen_green"), ("98 \u00b0C", "Oil", "light_white"))):
        y0 = .053 + i * .0443
        tile(f"screen_tile_{i + 1}", y0, y0 + .0415, .780, .8045)
        label(f"screen_tile_head_{i + 1}", head_, y0 + .0207, .7960, .0052, mat, "CENTER")
        label(f"screen_tile_body_{i + 1}", body, y0 + .0207, .7865, .0034, "screen_ui", "CENTER")
    for o in collection(COL).objects:
        if o.name.startswith(("screen_", "centre_screen")):
            o.location.y += .018
    # Five toggles above the centre vents
    slab("toggle_panel", rounded([(.704, -.092), (.704, .092), (.727, .092), (.727, -.092)], .006), "x", 1.872, 1.884, "trim", COL, .002)
    for i in range(5):
        y = (i - 2) * .034
        slab(f"toggle_{i + 1}", rounded([(.708, y - .013), (.708, y + .013), (.721, y + .013), (.721, y - .013)], .003), "x", 1.880, 1.898, "chrome", COL, .003)
        for j in range(4):
            slab(f"toggle_grip_{i + 1}{j + 1}", [(.7100 + j * .0027, y - .0105), (.7100 + j * .0027, y + .0105), (.7111 + j * .0027, y + .0105), (.7111 + j * .0027, y - .0105)], "x", 1.8975, 1.8988, "trim", COL, .0002)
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


def stopwatch():
    """Clock on a wedge in the middle of the dashboard, slatted loudspeaker grille beside it."""
    dz = lambda x: float(np.interp(x, [1.60, 1.72, 1.82, 1.866], [.872, .888, .889, .881]))
    n, c = Vector((.97, 0, .24)).normalized(), Vector((1.790, 0, .930))
    rows = []
    for x, w, h in ((1.722, .012, .001), (1.738, .024, .010), (1.765, .034, .016), (1.795, .038, .013), (1.830, .046, .008), (1.852, .052, .004), (1.862, .054, .0005)):
        rows.append([(x, y, dz(x) + z) for y, z in ((-w - .014, -.001), (-w - .004, h * .55), (-w, h * .9), (-w * .8, h), (0, h), (w * .8, h), (w, h * .9), (w + .004, h * .55), (w + .014, -.001))])
    loft("stopwatch_pod", rows, "leather", COL, angle=35)
    revolve("stopwatch", c, n, [(.020, -.050), (.032, -.038), (.0360, -.012), (.0360, .003), (.0345, .005), (.0315, .004), (.030, .0)], "black_satin", COL, 72)
    up, rows = Vector((-.24, 0, .97)), []
    for r, h in ((.0368, -.030), (.0385, -.010), (.0385, .010), (.0378, .013), (.0368, .012), (.0364, .002)):  # hood, deepest at the top
        rows.append([c + (Vector((0, 1, 0)) * math.sin(a) + up * math.cos(a)) * r + n * (h if h < .003 else h * max(.25, math.cos(a * .72)) + .004) for a in np.radians(np.linspace(-112, 112, 49))])
    loft("stopwatch_hood", rows, "leather", COL, angle=60)
    face = dial_face("stopwatch", c + n * .0006, n, .030, 12, 0, 360, 0)
    arc("stopwatch_scale", lambda u, v, h: face(u, v, h), (0, 0), .0272, .0288, 0, 360, "light_white", .0007, 60, 4.8)
    for i in range(12):
        a = math.pi / 6 * i
        text(f"stopwatch_number{i}", str(i * 5 or 60), lambda u, v, a=a: face(math.sin(a) * .0212 + u, math.cos(a) * .0212 + v), .0034, "light_white", COL)
    tube("stopwatch_inner_ring", [face(math.sin(a) * .0165, math.cos(a) * .0165, .0006) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .0004, "chrome_satin", COL, 6, True)
    text("stopwatch_text", "00:00", lambda u, v: face(u, v - .0095), .0040, "screen_ui", COL)
    o = rounded([(1.745, .066), (1.745, .205), (1.850, .222), (1.850, .084)], .010)
    top = lambda x, y, h: (x, y, dz(x) + h)
    patch("dash_grille_base", o, lambda x, y: top(x, y, .0008), "black", COL, .02)
    tube("dash_grille_frame", [top(x, y, .0010) for x, y in o], .0022, "black_satin", COL, 8, True)
    for i in range(8):
        x = 1.757 + i * .0117
        y0, y1 = .067 + (x - 1.745) * .171, .206 + (x - 1.745) * .162
        rows = [[(x - .0040, y, dz(x) + .0005), (x - .0030, y, dz(x) + .0040), (x + .0020, y, dz(x) + .0052), (x + .0034, y, dz(x) + .0040), (x + .0010, y, dz(x) + .0005)] for y in np.linspace(y0 + .003, y1 - .003, 5)]
        loft(f"dash_grille_slat{i + 1}", rows, "black_satin", COL, True, True, 30)


def vent(name, x, y0, y1, z0, z1, n=3):
    slab(name, rounded([(z0, y0), (z0, y1), (z1, y1), (z1, y0)], .006), "x", x - .03, x, "black", COL, .002)
    frame = rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], .006)
    tube(name + "_frame", [(x + .001, y, z) for y, z in frame], .0022, "trim", COL, 8, True)
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / (n + 1)
        slab(f"{name}_blade{i + 1}", [(z - .0016, y0 + .003), (z - .0016, y1 - .003), (z + .0016, y1 - .003), (z + .0016, y0 + .003)], "x", x - .004, x + .003, "chrome" if n == 3 else "black_satin", COL, .0008)
    y, z = (y0 + y1) / 2, z0 + (z1 - z0) / 2
    slab(name + "_tab", [(z - .005, y - .009), (z - .005, y + .009), (z + .005, y + .009), (z + .005, y - .009)], "x", x - .002, x + .008, "carbon", COL, .002)


def dial_face(name, c, n, r, count, a0, a1, needle, numbers=False, mat="light_white"):
    """Black face with ticks, optional numbers and a needle. Angles in degrees, clockwise from the top."""
    n = Vector(n).normalized()
    right = Vector((0, 1, 0))
    up = n.cross(right) * -1
    if up.z < 0:
        up = -up

    def lay(u, v, h=.0008):
        return c + right * u + up * v + n * h

    def polar(a, q, h=.0008):
        return lay(math.sin(a) * q, math.cos(a) * q, h)
    add(name + "_face", [polar(t, r, 0) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], [tuple(range(48))], "gauge", COL)
    ang = [math.radians(a0 + (a1 - a0) * i / count) for i in range(count + 1)]
    v, f = [], []
    for a in ang:
        k, w = len(v), .018
        v += [polar(a - w, r * .84), polar(a + w, r * .84), polar(a + w, r * .97), polar(a - w, r * .97)]
        f.append((k, k + 1, k + 2, k + 3))
    add(name + "_ticks", v, f, mat, COL)
    if numbers:
        v, f = [], []
        for i in range(count * 5 + 1):
            a, k, w = math.radians(a0 + (a1 - a0) * i / count / 5), len(v), .006
            v += [polar(a - w, r * .90), polar(a + w, r * .90), polar(a + w, r * .97), polar(a - w, r * .97)]
            f.append((k, k + 1, k + 2, k + 3))
        add(name + "_minor", v, f, "screen_accent", COL)
        for i, a in enumerate(ang):
            u0, v0 = math.sin(a) * r * .69, math.cos(a) * r * .69
            lettering(f"{name}_number{i}", str(i), lambda u, w, u0=u0, v0=v0: lay(u0 + u, v0 - .004 + w), .0078, .0050, .0014, mat, COL, .3)
        tube(name + "_inner_ring", [polar(t, r * .55, .001) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .0008, "chrome", COL, 6, True)
    a = math.radians(a0 + (a1 - a0) * needle)
    tube(name + "_needle", [polar(a, -r * .16, .003), polar(a, r * .86, .003)], .0011, "screen_accent", COL, 6)
    revolve(name + "_pin", c, n, [(r * .09, 0), (r * .09, .004), (r * .06, .005)], "chrome", COL, 20)
    return lay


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


def dial(name, lay, c, value, rim, label, side):
    """Suspension setting shown on the screens."""
    arc(name + "_rim", lay, c, .0186, .0197, -140, 140, rim, .0018)
    arc(name + "_blocks", lay, c, .0150, .0180, -140, 140, "screen_dim", .0016, 9, 4)
    arc(name + "_level", lay, c, .0150, .0180, 47, 78, "light_white", .0020)
    L = lambda u, v, x=0, y=0: lay(c[0] + x + u, c[1] + y + v, .0018)
    text(name + "_value", value, lambda u, v: L(u, v), .0062, "light_white", COL)
    text(name + "_minus", "\u2013   +", lambda u, v: L(u, v, 0, -.0155), .0036, "light_white", COL)
    text(name + "_label", label, lambda u, v: L(u, v, side * .0335), .0042, "light_white", COL)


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
    tube("cluster_lower_trim", lip, .0045, "chrome_satin", COL, 10)
    # Rev counter: deep bezel, outer scale, sunken middle
    revolve("tachometer", c, n, [(.066, -.01), (.0705, .006), (.0708, .016), (.0695, .020), (.0665, .0205), (.0645, .017), (.0625, .0165), (.0615, .009), (.0610, .004)], "black_satin", COL, 96, 25)
    f = lambda u, v, h=0.: c + right * u + up * v + n * (.0045 + h)
    add("tachometer_face", [f(math.sin(t) * .0612, math.cos(t) * .0612) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)], [tuple(range(72))], "gauge", COL)
    ang = lambda k: -122 + 24.0 * k
    for k in range(11):
        a, red = math.radians(ang(k)), k >= 9
        arc(f"tachometer_tick{k}", f, (0, 0), .0490, .0590, ang(k) - 1.4, ang(k) + 1.4, "screen_red" if red else "light_white", .0010)
        text(f"tachometer_number{k}", str(k), lambda u, v, a=a: f(math.sin(a) * .0425 + u, math.cos(a) * .0425 + v, .0008), .0066, "light_white", COL)
    arc("tachometer_scale", f, (0, 0), .0535, .0585, ang(0), ang(9), "screen_accent", .0007, 90, 1.7)
    arc("tachometer_redline", f, (0, 0), .0570, .0590, ang(9), ang(10), "screen_red", .0008)
    revolve("tachometer_inner_ring", c + n * .0045, n, [(.0372, 0), (.0372, .0022), (.0360, .0030), (.0348, .0022), (.0345, .0004)], "black_satin", COL, 72)
    logo("tachometer_logo", lambda u, w, h: f(u - .0160, w + .0125, .0008 + h), .0320, "chrome_satin", COL, .0002)
    slab_ = rounded([(-.021, -.0265), (-.0265, -.0115), (.0265, -.0115), (.021, -.0265)], .002)
    add("tachometer_window", [f(u, v, .0006) for u, v in slab_], [tuple(range(len(slab_)))], "screen", COL)
    text("tachometer_speed", "0", lambda u, v: f(u + .001, v - .0165, .0010), .0078, "light_white", COL)
    text("tachometer_unit", "km/h", lambda u, v: f(u, v - .0238, .0010), .0026, "light_white", COL)
    for i, q in enumerate("PRND"):
        text(f"tachometer_gear{q}", q, lambda u, v, i=i: f(.0135 + u, -.0140 + v - .0030 * i, .0010), .0021, "screen_red" if q == "P" else "light_white", COL)
    text("tachometer_note", "1/min \u00d7 1000", lambda u, v: f(u, v - .0520, .0008), .0025, "light_white", COL)
    a = math.radians(ang(0))
    d, e = Vector((math.sin(a), math.cos(a))), Vector((math.cos(a), -math.sin(a)))
    needle = [d * -.013 + e * .0016, d * .054 + e * .0006, d * .054 - e * .0006, d * -.013 - e * .0016]
    solidify(add("tachometer_needle", [f(p.x, p.y, .0062) for p in needle], [(0, 1, 2, 3)], "screen_accent", COL), .0010, 0)
    revolve("tachometer_pin", c + n * .0045, n, [(.0055, 0), (.0055, .0070), (.0046, .0082), (.0012, .0086)], "chrome_satin", COL, 32)
    # Curved screens left and right
    for s, nm in SIDES:
        q = [lay(s * u, w, .001) for u in np.linspace(.078, .246, 12) for w in (-.054, .057 - .030 * max(0, (u - .205) / .041) ** 1.6)]
        add(f"cluster_screen_{nm}", q, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(11)], "screen", COL)
        T = lambda tag, body, x, y, h, mat="light_white": text(f"cluster_{tag}_{nm}", body, lambda u, v: lay(s * x + u, y + v, .0022), h, mat, COL)
        T("title", "Rebound" if s > 0 else "Compression", .158, .0445, .0056)
        dial(f"cluster_front_{nm}", lay, (s * .160, .0170), "+2", "screen_ui" if s > 0 else "screen_red", "Front", s)
        dial(f"cluster_rear_{nm}", lay, (s * .133, -.0240), "+4", "screen_accent" if s > 0 else "screen_ui", "Rear", s)
        T("line1", "24.5 \u00b0C" if s > 0 else "13.2 km", .196, -.0330, .0040)
        T("line2", "TRACK" if s > 0 else "13 km", .196, -.0425, .0046)
    lim = (-.100, .044)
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
        slab(f"console_knee_{nm}", rounded([(1.90, .44), (1.94, .53), (2.44, .455), (2.50, .40), (2.50, .30), (1.96, .30)], .03), "y", *sorted((s * .1275, s * .1335)), "alcantara", COL, .003)
    w = lambda x: wide(x) - .010
    gloss = [(x, w(x)) for x in np.linspace(1.866, 2.222, 9)] + [(x, -w(x)) for x in np.linspace(2.222, 1.866, 9)]
    climate = rounded([(1.930, -.050), (1.930, .050), (1.985, .050), (1.985, -.050)], .006)
    pocket = rounded([(2.146, -.044), (2.146, .044), (2.212, .036), (2.212, -.036)], .008)
    sheet("console_gloss", gloss, [climate, pocket], lay, "lamp_gloss", COL, .012)
    carbon = [(x, w(x)) for x in np.linspace(2.224, 2.66, 9)] + [(x, -w(x)) for x in np.linspace(2.66, 2.224, 9)]
    tray = rounded([(2.250, -.062), (2.250, .062), (2.462, .056), (2.462, -.056)], .022)
    pad = rounded([(2.482, -.034), (2.482, .034), (2.522, .034), (2.522, -.034)], .006)
    uv_box(sheet("console_carbon", carbon, [tray, pad], lay, "carbon", COL, .014), .008)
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
        revolve(f"console_knob_{nm}", c, ax, [(.0205, 0), (.0205, .003), (.0178, .004), (.0178, .015), (.0165, .0175), (.0125, .0175), (.0120, .0165)], "chrome", COL, 48, 25)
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
        add(f"console_knurl_{nm}", v, fs, "chrome", COL, 20)
        text(f"console_icon_{nm}", "A/C" if s > 0 else "AUTO", lambda u, v: lay(1.990 - v, s * .083 + u, .0008), .0042, "light_white", COL)
    well("climate_recess", climate, lay, .010, "chrome_satin", "chrome_satin", .99)
    for i in range(3):
        y = (i - 1) * .030
        q = [(1.940, .010), (1.944, .015), (1.962, .010), (1.966, .002), (1.966, -.009), (1.940, -.009)]
        bevel(add(f"climate_toggle_{i + 1}", [lay(x, y + d, h) for d in (-.0105, .0105) for x, h in q], [tuple(range(6)), tuple(range(6, 12))] + [(j, (j + 1) % 6, (j + 1) % 6 + 6, j + 6) for j in range(6)], "chrome", COL, 25), .0012)
        for j in range(5):
            slab(f"climate_grip_{i + 1}{j + 1}", [(1.9455 + j * .0032, y - .009), (1.9455 + j * .0032, y + .009), (1.9470 + j * .0032, y + .009), (1.9470 + j * .0032, y - .009)], "z", *(top(1.9455 + j * .0032) + h for h in (.012 - j * .0006, .0158 - j * .0009)), "trim", COL, .0003)
        text(f"climate_label_{i + 1}", ("TEMP", "FAN", "TEMP")[i], lambda u, v, y=y: lay(1.977 - v, y + u, -.0092), .0040, "decal", COL)
    # Gear lever on a raised plinth
    plinth = rounded([(2.004, -.070), (2.004, .070), (2.142, .067), (2.142, -.067)], .012)
    grow = lambda k: [tuple(np.mean(plinth, 0) + (np.array(p) - np.mean(plinth, 0)) * k) for p in plinth]
    loft("gear_plinth", [[lay(*p, h) for p in grow(k)] for h, k in ((-.002, .97), (.007, .97), (.009, 1.0), (.0145, 1.0), (.0175, .985), (.0175, .955))], "chrome_satin", COL, True, angle=30)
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
    for body, u, v in (("P", .0040, .0110), ("R", .0040, .0052), ("N", .0040, -.0006), ("D", .0040, -.0066), ("M", -.0072, -.0066), ("+", -.0072, -.0125), ("\u2013", -.0072, -.0010)):
        text(f"gear_text_{body}", body, lambda a, b, u=u, v=v: on(u + a, v + b), .0040, "accent", COL)
    ribbons("gear_pattern", [[(-.0042, -.0066), (.0008, -.0066)]], on, .0006, "accent", COL)
    # Pocket behind the lever with the badge on its front wall
    well("console_pocket", pocket, lay, .040, "chrome_satin", "rubber", .90)
    slab("gear_badge", rounded([(top(2.146) - .024, -.034), (top(2.146) - .024, .034), (top(2.146) - .004, .034), (top(2.146) - .004, -.034)], .003), "x", 2.147, 2.1525, "black_satin", COL, .001)
    logo("gear_logo", lambda u, v, h: Vector((2.1528 + h, u - .0275, top(2.146) - .0168 + v)), .0550, "accent", COL, .0002)
    # Armrest: padded lid with stitching over a box
    lid = rounded([(2.545, -.080), (2.545, .080), (2.90, .090), (2.90, -.090)], .035)
    c = np.mean(lid, 0)
    rows = [[Vector((*(c + (np.array(p) - c) * k), .572 + h + .010 * (p[0] - 2.55) / .35)) for p in lid] for h, k in ((0, .95), (.006, .985), (.026, 1.0), (.044, .985), (.054, .95), (.060, .86), (.063, .6), (.064, .2))]
    loft("armrest", rows, "alcantara", COL, True, True, 80)
    ring_ = [Vector((*(c + (np.array(p) - c) * .925), .6295 + .010 * (p[0] - 2.55) / .35)) for p in lid + lid[:1]]
    stitches("armrest_stitch", ring_)
    slab("armrest_box", [(2.60, -.085), (2.60, .085), (2.92, .085), (2.92, -.085)], "z", .20, .575, "leather", COL, .01)


# ---------------------------------------------------------------- steering wheel
def steering_wheel():
    """GT sport wheel, 360 mm: suede rim that opens around deep button bays, a hub ring, two lower blades that meet on the rim."""
    q, c = Matrix.Rotation(math.radians(-113), 3, "Y"), Vector((2.036, DRIVER, .738))
    W = lambda up, right, h=0.: c + q @ Vector((up, right, -h))  # h points at the driver
    axis, D, R = q @ Vector((0, 0, -1)), -.026, .1625  # the hub sits deeper than the rim
    bell = lambda t, a, w: math.exp(-((abs(math.degrees(math.atan2(math.sin(t), math.cos(t)))) - a) / w) ** 2)

    def rim(t, a, lift=0.):
        """Point on the rim: t clockwise from the top, a around the section (0 outside, 90 degrees towards the driver)."""
        grip, web = .0026 * bell(t, 60, 17), .0125 * bell(t, 92, 9.5) - .0022 * bell(t, 77, 5)
        r = .0168 + grip + (web if math.cos(a) < 0 else 0) * min(1, -math.cos(a) * 1.4) + lift
        k = R + r * math.cos(a)
        sink = 1 - .92 * bell(t, 92, 9) * min(1, max(0, -math.cos(a) * 1.6 + .25))  # flat behind the button bay
        return W(math.cos(t) * k, math.sin(t) * k, (.0168 + .6 * grip + lift) * math.sin(a) * sink)
    n, k = 180, 28
    around = np.linspace(0, 2 * math.pi, k, endpoint=False)
    rows = [[rim(2 * math.pi * i / n, a) for a in around] for i in range(n)]
    loft("steering_rim", rows + rows[:1], "alcantara", COL, True, angle=80)
    loft("steering_marker", [[rim(t, a, .0005) for a in around] for t in np.linspace(-.028, .028, 5)], "accent", COL, True, angle=80)
    for s, nm in SIDES:  # joints between the pieces of suede
        for j, a in enumerate((46, 131)):
            tube(f"steering_joint_{nm}{j + 1}", [rim(s * math.radians(a), b, .0001) for b in around], .0006, "piping", COL, 6, True)
    # Hand-sewn seam on the inside of the rim: slanted stitches over a small groove
    tube("steering_seam", [rim(t, math.radians(152), -.0001) for t in np.linspace(0, 2 * math.pi, 240, endpoint=False)], .0007, "piping", COL, 6, True)
    v, f = [], []
    for i in range(280):
        t = 2 * math.pi * i / 280
        if bell(t, 92, 10) > .42:  # hidden behind the bay
            continue
        path = [rim(t + d, math.radians(a), e) for d, a, e in ((-.0055, 143, .0002), (-.002, 149, .0010), (.002, 155, .0010), (.0055, 161, .0002))]
        side = (rim(t + .01, 2.65) - rim(t - .01, 2.65)).normalized() * .00042
        m = len(v)
        v += [z for u in path for z in (u - side, u + side)]
        f += [(m + 2 * j, m + 2 * j + 1, m + 2 * j + 3, m + 2 * j + 2) for j in range(3)]
    solidify(add("steering_stitch", v, f, "thread", COL, 60), .0004, 0)

    # Hub ring and airbag cover
    revolve("steering_hub", W(0, 0, D), axis, [(.050, -.046), (.0640, -.036), (.0680, -.018), (.0686, -.004), (.0676, .0045), (.0648, .0102), (.0605, .0136), (.0560, .0146), (.0522, .0134), (.0503, .0102), (.0496, .0050)], "soft_black", COL, 128, 50)
    revolve("steering_airbag", W(0, 0, D), axis, [(.0488, .0040), (.0484, .0092), (.0466, .0118), (.0400, .0138), (.0260, .0156), (.0130, .0163), (.002, .0165)], "leather", COL, 128, 50)
    crest("steering_crest", lambda a, b, h: W(b * .044 + .001, a * .035, D + .0166 + h * .35))
    dome = lambda up, y: D + .0168 - 1.35 * (up * up + y * y)
    text("steering_airbag_text", "AIRBAG", lambda u, v: W(-.0335 + v, u, dome(-.0335 + v, u) + .0001), .0034, "piping", COL)
    for s, nm in SIDES:  # horn symbol
        horn = [(-.0042, -.0012), (-.0042, .0012), (-.0015, .0012), (.0040, .0032), (.0040, -.0032), (-.0015, -.0012)]
        ribbons(f"steering_horn_{nm}", [closed(horn)], lambda a, b, s=s: W(b, s * .0325 - s * a, dome(b, .0325) + .0001), .0005, "letters", COL, .0002)

    def frame(name, outline, steps, mat, cap="trim"):
        """Rounded frame with a sunken floor: steps lists (inset, height) from the back edge to the floor."""
        m, rows = np.mean(outline, 0), []
        for d, h in steps:
            ins = [(Vector(p) - Vector(m)) for p in outline]
            pts = [Vector(m) + p * (1 - d / max(p.length, 1e-6)) for p in ins]
            rows.append([(p.x, p.y, h) for p in pts])
        return rows

    for s, nm in SIDES:
        # Height of the bay: follows the dish from the hub up to the rim
        slope = lambda b: D + .0125 + (b - .064) * .350
        P = lambda a, b, h=0.: W(a, s * b, slope(b) + h)
        # Upper blade: wide, light top face from the hub ring to the rim
        rows = []
        for b, hi, lo, z0, z1 in ((.052, .0560, -.0100, -.030, -.0085), (.075, .0510, -.0110, -.030, -.0085), (.105, .0400, -.0150, -.029, -.0085), (.135, .0270, -.0190, -.026, -.0085), (.150, .0195, -.0195, -.021, -.0088), (.1560, .0130, -.0150, -.015, -.0090)):
            m, e = (hi + lo) / 2, (hi - lo) / 2
            rows.append([P(m + x * e, b, (z0 + z1) / 2 + y * (z1 - z0) / 2) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.35, .5, .30, .30], 6)])
        loft(f"steering_spoke_{nm}", rows, "soft_black", COL, True, True, 50)
        # Bay for the buttons: frame, then a gloss floor well below it
        out = rounded([(.0500, .0530), (.0410, .0930), (.0185, .1500), (-.0165, .1590), (-.0205, .1480), (-.0090, .0600)], [.004, .02, .010, .006, .012, .004], 8)
        rows = [[P(a, b, h) for a, b, h in row] for row in frame(nm, out, ((0, -.013), (0, -.0010), (.0006, .0010), (.0018, .0022), (.0036, .0026), (.0052, .0018), (.0062, -.0005), (.0070, -.0075)), "soft_black")]
        loft(f"steering_bay_{nm}", rows, "soft_black", COL, True, False, 50)
        add(f"steering_bay_floor_{nm}", rows[-1], [tuple(range(len(out)))], "trim", COL)
        # Button field, split in four keys around the thumb roller
        F = lambda a, b, h=0.: P(a, b, -.0074 + h)
        x0, x1 = .0815, .1385  # hub end, rim end
        top, low = (lambda b: .0285 - (b - x0) * .20), (lambda b: .0030 - (b - x0) * .22)
        mid = lambda b: (top(b) + low(b)) / 2
        g = .0005
        keys = {"outer": [(top(.120) - g, .120), (top(x1 - .008), x1 - .008), (low(x1), x1), (low(.120) + g, .120)],
                "over": [(top(.0945), .0945 + g), (top(.120), .120 - g), (mid(.120) + .0060, .120 - g), (mid(.0945) + .0060, .0945 + g)],
                "under": [(mid(.0945) - .0060, .0945 + g), (mid(.120) - .0060, .120 - g), (low(.120), .120 - g), (low(.0945), .0945 + g)],
                "hub_up": [(top(x0), x0), (top(.0945), .0945 - g), (mid(.0945) + g, .0945 - g), (mid(x0) + g, x0)],
                "hub_down": [(mid(x0) - g, x0), (mid(.0945) - g, .0945 - g), (low(.0945), .0945 - g), (low(x0), x0)]}
        for tag, poly in keys.items():
            o = rounded(poly, .0012, 4)
            m = len(o)
            bevel(add(f"steering_key_{tag}_{nm}", [F(a, b, h) for h in (0, .0046) for a, b in o], [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)], "soft_black", COL, 30), .0005)
        rows = []
        for i, t in enumerate(np.linspace(-1, 1, 23)):  # knurled roller
            r = .0050 * (1 - .10 * t ** 8) * (.94 if i % 2 else 1)
            rows.append([F(mid(.1072 + .0102 * t) + r * 1.02 * math.cos(a), .1072 + .0102 * t, .0022 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)])
        loft(f"steering_roller_{nm}", rows, "dark_metal", COL, True, True, 20)
        labels = (("RES", .1295, .0, .0024), ("+", .1072, .0092, .0030), ("\u2013", .1072, -.0092, .0030), ("\u25cb", .0880, .0060, .0036), ("OFF", .0880, -.0068, .0024)) if s < 0 else (("\u25c6", .1295, .0, .0034), ("\u25b2", .1072, .0092, .0024), ("\u25bc", .1072, -.0092, .0024), ("OK", .0880, .0060, .0026), ("\u21a9", .0880, -.0068, .0034))
        for i, (body, b, a, size) in enumerate(labels):
            text(f"steering_icon_{nm}{i + 1}", body, lambda u, v, a=a, b=b: F(mid(b) + a + v, b + s * u, .0048), size, "tyre_print", COL)

        # Rotary controls on a web that grows out of the hub
        dials = ((-.040, .0865), (-.0735, .0600))
        for i, (a, b) in enumerate(dials):
            u = Vector((a, b)).normalized()
            w = Vector((-u.y, u.x))
            rows = []
            for d, half, z0, z1 in ((.050, .0170, -.026, -.006), (.070, .0135, -.024, -.006), (.084, .0118, -.021, -.005), (.098, .0112, -.018, -.005)):
                rows.append([W(u.x * d + w.x * half * x, s * (u.y * d + w.y * half * x), D + (z0 + z1) / 2 + y * (z1 - z0) / 2) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.4] * 4, 5)])
            loft(f"steering_dial_arm_{nm}{i + 1}", rows, "soft_black", COL, True, True, 40)
            o = W(a, s * b, D + .0010)
            flat = lambda x, y, h, o=o: o + (q @ Vector((y, x, 0))) + axis * h
            grip_ = [(.0150 if j % 2 else .01465) for j in range(72)]
            loft(f"steering_dial_{nm}{i + 1}", [[flat(math.sin(t) * r * m, math.cos(t) * r * m, h) for t, r in zip(np.linspace(0, 2 * math.pi, 72, endpoint=False), grip_)] for m, h in ((.88, -.0160), (.97, -.0140), (1, -.0100), (1, .0035))], "soft_black", COL, True, True, 20)
            revolve(f"steering_dial_face_{nm}{i + 1}", o, axis, [(.0150, .0034), (.0149, .0050), (.0142, .0060), (.0130, .0062), (.0122, .0056), (.0074, .0056), (.0070, .0044)], "soft_black", COL, 72, 30)
            revolve(f"steering_dial_button_{nm}{i + 1}", o, axis, [(.0064, .0036), (.0064, .0072), (.0057, .0080), (.0030, .0077), (.0004, .0076)], "soft_black", COL, 48, 40)
            first = (i, s) == (0, -1)
            arc(f"steering_dial_ring_{nm}{i + 1}", flat, (0, 0), .0083 if first else .0086, .0098 if first else .0091, -128, 128, "red" if first else "tyre_print", .0058)
            for tag, turn, body in ((("name", 1, ("PASM", "PTV")[i]),) if s < 0 else ((("name", 1, "ESC\u00b7TC"),) if i else (("name", 1, "MODE"), ("drive", -1, "DRIVE")))):
                bend = lambda u, v, turn=turn: flat(math.sin(u / .0112) * (.0112 - turn * v), -turn * math.cos(u / .0112) * (.0112 - turn * v), .0059)
                text(f"steering_dial_{tag}_{nm}{i + 1}", body, bend, .0021, "tyre_print", COL)

        # Lower blades: start wide under the hub and close in towards the rim, with one bevelled edge
        rows = []
        for a, b, w, h, d in ((-.052, .0225, .0088, D - .006, .0085), (-.080, .0215, .0082, D - .003, .0085), (-.110, .0185, .0074, D + .005, .0080), (-.130, .0158, .0066, D + .0145, .0072), (-.1450, .0136, .0060, .0010, .0065), (-.1540, .0126, .0052, .0110, .0050), (-.1640, .0122, .0046, .0142, .0040), (-.1690, .0120, .0040, .0140, .0032)):
            rows.append([W(a, s * (b + w * x), h + d * y) for x, y in rounded([(-1, -1), (1, -1), (1, .35), (.15, 1), (-1, .55)], [.12] * 5, 4)])
        loft(f"steering_lower_{nm}", rows, "soft_black", COL, True, True, 30)
        # Shift paddle: only its tip shows above the blade
        pad = rounded([(-.010, .090), (-.010, .124), (.056, .127), (.060, .110), (.056, .108), (.020, .092)], .004, 6)
        m = len(pad)
        bevel(add(f"shift_paddle_{nm}", [W(a, s * b, D - .014 + h + max(0, a - .03) * .15) for h in (0, .0040) for a, b in pad], [tuple(range(m)), tuple(range(m, 2 * m))] + [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)], "dark_metal", COL, 30), .0014)
        text(f"shift_paddle_text_{nm}", "+" if s > 0 else "\u2013", lambda u, v: W(.049 + v, s * .1175 + u, D - .0066), .0060, "tyre_print", COL)
        for tag, side_, path in (("up", 0, ((.030, .012, .0085, -.085), (.080, .020, .0078, -.078), (.120, .026, .0085, -.072), (.146, .030, .0100, -.069), (.156, .031, .0080, -.068))), ("low", -1, ((.030, -.030, .0080, -.080), (.080, -.034, .0078, -.066), (.120, -.036, .0095, -.058), (.140, -.036, .0095, -.055), (.146, -.036, .0070, -.055)))):
            if side_ and s != side_:
                continue
            loft(f"stalk_{tag}_{nm}", [[W(a + w * x, s * b, h + w * .55 * y) for x, y in ring(20, 1)] for b, a, w, h in path], "soft_black", COL, True, True, 50)
        text(f"stalk_text_{nm}", "WIPER" if s > 0 else "LIGHT", lambda u, v: W(.0275 + v, s * .122 + u, -.0628), .0024, "tyre_print", COL)
    text("stalk_text_cruise", "LIM / CRUISE", lambda u, v: W(-.036 + v, -.1175 + u, -.0508), .0022, "tyre_print", COL)
    # Metal tongue that ties the blades together over the rim
    rows = []
    for a, w, h in ((-.1220, .0105, D + .004), (-.1360, .0098, -.0040), (-.1465, .0090, .0085), (-.1550, .0092, .0150), (-.1640, .0098, .0180), (-.1690, .0100, .0176), (-.1705, .0098, .0150)):
        rows.append([W(a, w * x, h + .0030 * y) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.25] * 4, 5)])
    loft("steering_tongue", rows, "dark_metal", COL, True, True, 40)
    rows = [[W(a + r * x, r * y * 1.1, h) for x, y in ring(36, 1)] for r, a, h in ((.052, 0, D - .040), (.056, 0, D - .046), (.056, -.004, D - .075), (.050, -.010, D - .120), (.046, -.016, D - .200))]
    loft("steering_column", rows, "soft_black", COL, True, True, 40)


def crest(name, lay):
    """Porsche shield, traced from the current emblem. lay(a, b, h): a right, b up, in units of the shield."""
    col = COL if name.startswith("steering") else "Body"
    at = lambda pts: [((x - 450) / 291, (497.5 - y) / 387) for x, y in pts]

    def piece(tag, poly, mat, h):
        patch(f"{name}_{tag}", poly, lambda a, b: lay(a, b, h), mat, col, .1)
    # Shield with a raised rim
    rim = at([(307, 331), (340, 318), (395, 308), (450, 305), (505, 308), (560, 318), (593, 331), (593, 420), (588, 500), (573, 552), (546, 601), (505, 650), (480, 672), (450, 690), (420, 672), (395, 650), (354, 601), (327, 552), (312, 500), (307, 420)])
    piece("base", rim, "gold", .0010)
    edge = [(x * .982, y * .984) for x, y in rim]
    ribbons(f"{name}_rim", [closed(edge)], lambda a, b: lay(a, b, .0014), .022, "gold", col, .01)
    for tag, poly in (("field_a", [(317, 373), (380, 364), (446, 361), (446, 511), (319, 511)]), ("field_b", [(454, 515), (578, 515), (567, 552), (541, 599), (501, 647), (478, 667), (454, 681)])):
        piece(tag, at(poly), "gold_brushed", .0013)
    for i, (mat, poly) in enumerate((
            ("decal", [(453, 361), (520, 364), (585, 376), (585, 395), (453, 395)]), ("red", [(453, 400), (585, 400), (585, 432), (453, 432)]),
            ("decal", [(453, 437), (585, 437), (584, 471), (453, 471)]), ("red", [(453, 476), (583, 476), (580, 510), (453, 510)]),
            ("decal", [(320, 515), (447, 515), (447, 547), (327, 547)]), ("red", [(329, 553), (447, 553), (447, 586), (344, 586)]),
            ("decal", [(347, 591), (447, 591), (447, 624), (370, 624)]), ("red", [(374, 630), (447, 630), (447, 680), (415, 660)]))):
        piece(f"stripe_{i + 1}", at(poly), mat, .0014)
    # Antlers: the upper one traced, the others smaller copies at their own knob
    horn = MARKS["antler"][0]
    ox, oy = at([(340, 413)])[0]
    for i, (x, y, k) in enumerate(((340, 413, 1), (342, 454, .92), (343, 492, .84), (472, 562, .94), (470, 602, .84), (469, 643, .60))):
        cx, cy = at([(x, y)])[0]
        shape = [(cx + (u - ox) * k, cy + (w - oy) * k) for u, w in horn]
        piece(f"antler_{i + 1}", shape, "decal", .0017)
    shield = at([(397, 433), (504, 433), (504, 514), (500, 533), (488, 551), (470, 564), (450, 569), (430, 564), (412, 551), (401, 533), (397, 514)])
    piece("centre", shield, "gold", .0020)
    ribbons(f"{name}_centre_rim", [closed(shield)], lambda a, b: lay(a, b, .0022), .010, "gold_brushed", col, .01)
    for i, part in enumerate(MARKS["horse"]):
        if i != 3:  # that one is the light line along the mane
            piece(f"horse_{i + 1}", part, "decal", .0024)
    ribbons(f"{name}_mane", [[(.0005, .088), (.0125, .068), (.013, .042)]], lambda a, b: lay(a, b, .0027), .009, "gold", col, .01)
    # The name follows the arch of the shield
    arch = lambda u: (497.5 - 349 - 19 * (u * 291 / 125) ** 2) / 387
    lettering(f"{name}_word", "PORSCHE", lambda u, w: lay(u, arch(u) + w + .006, .0016), .052, .092, .0135, "decal", col, .36)


# ---------------------------------------------------------------- belts
def belt(s, nm):
    """Three-point belt hanging beside the seat, from the pillar guide down to the sill."""
    pts = [(2.935, .600, 1.0355), (2.934, .582, 1.028), (2.914, .580, .992), (2.868, .600, .944), (2.790, .632, .866), (2.680, .648, .740), (2.590, .652, .580), (2.530, .654, .420), (2.500, .655, .265)]
    path = curve([(x, s * y, z) for x, y, z in pts], 7)
    rows = []
    slot = Vector((.06, 0, .0145)).normalized()  # comes out of the guide as wide as its slot, in front of the block, never through it
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        k = min(1, max(0, i - 7) / 16)
        k = k * k * (3 - 2 * k)
        a = t.cross(Vector((-1, -s * 1.05, 0))).normalized()  # turns towards the cabin on its way down
        a = slot.lerp(-a if a.dot(slot) < 0 else a, k)
        a = (a - t * a.dot(t)).normalized() * .0235
        rows.append([p - a, p - a * .5, p, p + a * .5, p + a])
    solidify(loft(f"belt_{nm}", rows, "belt", COL, angle=80), .0016, 0)
    slab(f"belt_guide_{nm}", rounded([(2.895, .985), (2.895, 1.085), (2.975, 1.085), (2.975, .985)], .02), "y", *sorted((s * .592, s * .618)), "black_satin", COL, .006)
    slab(f"belt_guide_slot_{nm}", rounded([(2.905, 1.020), (2.905, 1.034), (2.965, 1.050), (2.965, 1.036)], .005), "y", *sorted((s * .588, s * .594)), "black", COL, .001)
    # Latch plate hanging on the belt
    j = min(range(len(path)), key=lambda i: abs(path[i].z - .69))
    q, d = path[j], (path[j + 1] - path[j - 1]).normalized()
    n = d.cross((rows[j][4] - rows[j][0]).normalized()).normalized()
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
    ins = rounded([(2.318, .545), (2.206, .706), (2.74, .708), (2.812, .664), (2.812, .560), (2.74, .535)], [.006, .008, .05, .05, .04, .03])
    o = patch(f"door_insert_{nm}", ins, lambda x, z: lay(x, z, .0035), "door_cloth", COL, .03)
    uv = [((s * p.co.y, p.co.x, p.co.z)) for p in o.data.vertices]
    uv_set(o, lambda i: ((2.84 - uv[i][1]) / .66, (uv[i][2] - .49) / .2325))
    tube(f"door_insert_edge_{nm}", [lay(x, z, .003) for x, z in ins], .0025, "trim", COL, 6, True)
    mesh = rounded([(2.306, .545), (2.194, .706), (2.092, .706), (2.150, .640), (2.226, .545)], [.004, .006, .006, .05, .006])
    honeycomb(f"door_speaker_{nm}", mesh, lambda x, z, h: lay(x, z, .0050 - h), "black_satin", COL, .0046, .0011, .0022)
    patch(f"door_speaker_back_{nm}", mesh, lambda x, z: lay(x, z, .0020), "black", COL, .03)
    tube(f"door_speaker_edge_{nm}", [lay(x, z, .0040) for x, z in mesh], .0022, "black_satin", COL, 8, True)
    ribbons(f"door_insert_trim_{nm}", [[(2.312, .546), (2.200, .706)]], lambda x, z: lay(x, z, .0062), .0045, "chrome_satin", COL, .004)
    low = [(1.765, .420), (1.785, .540), (1.850, .645), (1.960, .700), (2.120, .718), (2.300, .726), (2.560, .730), (2.830, .732)]
    for k in (0, .008):
        stitches(f"door_stitch_low_{nm}{int(k * 1e3)}", [lay(p.x, p.y + k, .002) for p in curve([Vector((*p, 0)) for p in low], 18)])
    # Opener: silver escutcheon with a fabric loop
    esc = rounded([(1.93, .735), (2.02, .776), (2.10, .772), (2.30, .752), (2.72, .752), (2.72, .737), (2.30, .737), (2.12, .728)], .012)
    o = patch(f"door_escutcheon_{nm}", esc, lambda x, z: lay(x, z, .012), "chrome_satin", COL, .03)
    flip_out(o, -s)
    bevel(solidify(o, .012), .003)
    for i, z in enumerate((.743, .762)):
        q = lay(1.965 + .02 * i, z, .012)
        slab(f"door_lock_key_{nm}{i + 1}", rounded([(q.x - .012, z - .008), (q.x - .012, z + .008), (q.x + .012, z + .008), (q.x + .012, z - .008)], .002), "y", *sorted((q.y, q.y - s * .003)), "trim", COL, .001)
    a, w = lay(2.045, .752, .012), .0125
    loop_ = curve([a, a + Vector((.010, -s * .030, -.002)), a + Vector((.022, -s * .060, -.004)), a + Vector((.0275, -s * .064, -.004)), a + Vector((.033, -s * .056, -.004)), a + Vector((.034, -s * .030, -.004)), a + Vector((.030, 0, -.002))], 6)
    solidify(loft(f"door_strap_{nm}", [[p + Vector((0, 0, w * k)) for k in (-1, -.5, 0, .5, 1)] for p in loop_], "belt", COL, angle=80), .0024, 0)
    for i, (x, z) in enumerate(((1.985, .754), (2.115, .748))):
        revolve(f"door_screw_{nm}{i + 1}", lay(x, z, .0118), (0, -s, 0), [(.0062, 0), (.0058, .0008), (.0040, .0008), (.0036, -.001)], "black", COL, 24)
    # Armrest with a grab handle and switches
    rows = []
    for x, z, d, h in ((2.150, .520, .014, .010), (2.180, .522, .050, .020), (2.280, .522, .066, .024), (2.500, .506, .070, .028), (2.720, .492, .064, .028), (2.810, .488, .020, .016)):
        rows.append([lay(x, z, -.004) * .0 + Vector((x, lay(x, z, d * (.5 + .5 * a)).y, z + h * b)) for a, b in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], .5, 5)])
    loft(f"door_armrest_{nm}", rows, "alcantara", COL, True, True, 60)
    stitches(f"door_armrest_stitch_{nm}", [Vector((x, lay(x, .50, .058).y, float(np.interp(x, [2.18, 2.28, 2.50, 2.72], [.5425, .5465, .5345, .5205])))) for x in np.linspace(2.22, 2.72, 60)])
    # Grab handle: Alcantara post with a knurled metal back that rises from the armrest and folds into the card
    path = curve([Vector((2.190, .500, .050)), Vector((2.150, .560, .062)), Vector((2.112, .630, .064)), Vector((2.080, .690, .052)), Vector((2.052, .722, .022)), Vector((2.040, .730, -.004))], 7)
    for tag, mat, o0, o1, lift_ in (("pad", "alcantara", -.0165, .0165, .0), ("back", "chrome_satin", -.0185, -.0125, .0)):
        rows = []
        for k, p in enumerate(path):
            u = k / (len(path) - 1)
            d, w = .0125, 1 - .25 * u
            rows.append([lay(p.x + (o0 + (o1 - o0) * (a * .5 + .5)) * w, p.y + .35 * (o0 + (o1 - o0) * (a * .5 + .5)) * w, p.z + d * b) for a, b in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], .55 if tag == "pad" else .3, 5)])
        loft(f"door_grab_{tag}_{nm}", rows, mat, COL, True, True, 60)
    slab(f"door_switches_{nm}", rounded([(2.275, s * (abs(lay(2.34, .52, .058).y))), (2.275, s * abs(lay(2.34, .52, .018).y)), (2.405, s * abs(lay(2.34, .52, .018).y)), (2.405, s * abs(lay(2.34, .52, .058).y))], .008), "z", .538, .5455, "trim", COL, .002)
    q = lambda x, d: Vector((x, s * abs(lay(2.34, .52, d).y), .5458))
    for i, (x, d, body) in enumerate(((2.295, .048, "\u25b2"), (2.295, .028, "\u25bc"), (2.330, .048, "\u25b2"), (2.330, .028, "\u25bc"))):
        text(f"door_switch_icon_{nm}{i + 1}", body, lambda u, v: q(x - v, d) + Vector((0, u, 0)), .0050, "letters", COL)
    arc(f"door_mirror_ring_{nm}", lambda u, v, h: q(2.373 - v, .038) + Vector((0, u, h)), (0, 0), .0120, .0128, 0, 360, "letters", .0003)
    for i in range(4):
        a = math.pi / 2 * i
        arc(f"door_mirror_mark_{nm}{i + 1}", lambda u, v, h: q(2.373 - v, .038) + Vector((0, u, h)), (.0075 * math.sin(a), .0075 * math.cos(a)), 0, .0014, 0, 360, "letters", .0003)
    # Pocket with a net
    pocket = rounded([(1.79, .345), (1.80, .432), (2.215, .448), (2.270, .345)], .02)
    honeycomb(f"door_net_{nm}", pocket, lambda x, z, h: lay(x, z, .032 - h), "black_satin", COL, .0130, .0024, .0022, 1.5)
    tube(f"door_net_edge_{nm}", [lay(x, z, .030) for x, z in pocket], .005, "black_satin", COL, 8, True)
    bin_ = rounded([(2.330, .350), (2.320, .452), (2.680, .440), (2.720, .350)], .022)
    patch(f"door_bin_{nm}", bin_, lambda x, z: lay(x, z, .0025), "black", COL, .04)
    tube(f"door_bin_edge_{nm}", [lay(x, z, .003) for x, z in bin_], .0045, "leather", COL, 8, True)
    q = rounded([(2.755, .318), (2.755, .334), (2.830, .334), (2.830, .318)], .003)
    bevel(solidify(patch(f"door_reflector_{nm}", q, lambda x, z: lay(x, z, .003), "light_red", COL, .05), .003, 0), .0008)


def side_glass(x):
    """Height of the lower edge of the side window."""
    return float(np.interp(x, [1.70, 2.80], [.852, .884]))


# ---------------------------------------------------------------- cage
def cage():
    r = .019
    for s, nm in SIDES:
        tube(f"cage_hoop_{nm}", curve([(2.95, s * .575, .24), (2.95, s * .572, .60), (2.945, s * .565, .82), (2.935, s * .525, 1.02), (2.925, s * .44, 1.120), (2.92, s * .25, 1.165), (2.92, 0, 1.175)], 7), r, "cage", COL, 18)
        tube(f"cage_stay_{nm}", [(2.93, s * .46, 1.10), (3.36, s * .42, .905)], r, "cage", COL, 18)
        slab(f"cage_foot_{nm}", rounded([(2.90, s * .53), (2.90, s * .62), (3.00, s * .62), (3.00, s * .53)], .015), "z", .352, .364, "cage", COL, .003)
        slab(f"cage_stay_foot_{nm}", rounded([(3.31, s * .37), (3.31, s * .47), (3.43, s * .47), (3.43, s * .37)], .015), "z", .894, .9080, "cage", COL, .003)
        for i, (x, y) in enumerate(((3.325, .385), (3.325, .455), (3.415, .385), (3.415, .455))):
            revolve(f"cage_bolt_{nm}{i + 1}", (x, s * y, .9080), (0, 0, 1), [(.0075, 0), (.0072, .005), (.0040, .0055), (.0035, .003)], "chrome_satin", COL, 6)
        for k, (x, z) in enumerate(((2.94, 1.00), (2.948, .66))):  # gussets where the cross meets the hoop
            slab(f"cage_gusset_{nm}{k + 1}", [(z, s * .545), (z - .10 * (1 if k == 0 else -1), s * .55), (z - .02 * (1 if k == 0 else -1), s * .43)], "x", x - .004, x + .004, "cage", COL, .001)
    tube("cage_cross_1", [(2.955, -.555, .60), (2.930, .50, 1.05)], r, "cage", COL, 18)
    tube("cage_cross_2", [(2.955, .555, .60), (2.930, -.50, 1.05)], r, "cage", COL, 18)
    tube("cage_harness_bar", [(2.955, -.57, .60), (2.955, .57, .60)], r, "cage", COL, 18)
    mid = Vector((2.9425, 0, .825))
    for i, (dy, dz) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        a, b = Vector((0, .125 * dy, .055 * dz)), Vector((0, .120 * abs(dz), .050 * abs(dy)))
        p = [mid + a * .12, mid + a + b, mid + a - b]
        solidify(add(f"cage_plate_{i + 1}", p, [(0, 1, 2)], "cage", COL), .004, 0)
