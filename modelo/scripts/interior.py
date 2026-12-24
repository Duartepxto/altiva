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
    label("screen_track", "Garagem 3D", .081, .8255, .0046)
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
    q = rounded([(1.822, -.020), (1.822, .020), (1.848, .024), (1.848, -.024)], .003)
    uv_box(patch("stopwatch_grille", q, lambda x, y: (x, y, dz(x) + float(np.interp(x, [1.795, 1.830, 1.852], [.013, .008, .004])) + .0010), "mesh", COL, .02), .004, 1.732)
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
    cup = Vector((2.328, 0, top(2.328)))
    revolve("cup_holder", cup, (.12, 0, 1), [(.0380, -.050), (.0400, -.002), (.0455, .004), (.0470, .009), (.0450, .0125), (.0415, .0125), (.0395, .008), (.0375, -.020), (.0360, -.050)], "black_satin", COL, 72)
    tube("cup_holder_ring", [cup + Vector((.0432 * math.cos(a), .0432 * math.sin(a), .0128 - .0052 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], .0011, "chrome_satin", COL, 6, True)
    for i in range(3):  # spring grips
        a = 2 * math.pi * i / 3 + math.pi / 6
        d, e = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        loft(f"cup_holder_grip{i + 1}", [[cup + d * r + e * w + Vector((0, 0, h)) for w in (-.007, .007)] for r, h in ((.0385, .004), (.0290, -.004), (.0275, -.014), (.0370, -.034))], "rubber", COL, angle=60)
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
    loft("steering_marker", [[W(math.cos(t) * (.178 + .0163 * math.cos(a)), math.sin(t) * (.181 + .0163 * math.cos(a)), .0179 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)] for t in np.linspace(-.045, .045, 7)], "accent", COL, True, angle=80)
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
        for i, (a, b) in enumerate(((0, -.036), (0, .036))):  # horn marks
            pass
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
        for i, (a, b, lab) in enumerate(((-.047, .083, "PASM" if s < 0 else "MODE"), (-.084, .055, "TC" if s < 0 else "PDCC"))):
            o, z = W(a, s * b, D + .004), axis
            tube(f"steering_dial_arm_{nm}{i + 1}", [W(a * .62, s * b * .66, D - .002), W(a * .98, s * b * .98, D + .001)], .0125, "black_satin", COL, 14)
            revolve(f"steering_dial_{nm}{i + 1}", o, z, [(.0175, -.010), (.0185, .002), (.0185, .006), (.0172, .008)], "trim", COL, 48, 25)
            revolve(f"steering_dial_ring_{nm}{i + 1}", o, z, [(.0168, .007), (.0165, .0105), (.0150, .0115), (.0142, .0105)], "screen_red" if (i, s) == (0, -1) else "chrome_satin", COL, 48, 25)
            revolve(f"steering_dial_cap_{nm}{i + 1}", o, z, [(.0140, .009), (.0137, .0145), (.0125, .0155), (.0085, .0155), (.0080, .0148)], "black_satin", COL, 48, 25)
            arc(f"steering_dial_mark_{nm}{i + 1}", lambda u, v, h, o=o: o + (q @ Vector((v, u, 0))) + axis * h, (0, 0), .0095, .0122, -8, 8, "light_white", .0158)
            text(f"steering_dial_text_{nm}{i + 1}", lab, lambda u, v, a=a, b=b: W(a - .0040 + v * .9 + .004, s * b + u, D + .0194), .0026, "letters", COL)
        # Two lower spokes that open towards the rim
        rows = []
        for a, b, w, h, d in ((-.050, .021, .0095, D - .004, .009), (-.085, .023, .0080, D, .009), (-.125, .026, .0072, D + .008, .008), (-.158, .030, .0075, D + .017, .007), (-.170, .031, .0080, D + .020, .006)):
            rows.append([W(a, s * b + w * x, h + d * y) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], [.35] * 4, 5)])
        loft(f"steering_lower_{nm}", rows, "chrome_satin", COL, True, True, 40)
        pad = rounded([(-.022, .070), (-.026, .112), (.030, .150), (.064, .146), (.070, .128), (.046, .070)], .010)
        box(f"shift_paddle_{nm}", [(a, s * b) for a, b in pad], D - .018, D - .0225, "chrome_satin", .0015)
        text(f"shift_paddle_text_{nm}", "+" if s > 0 else "\u2013", lambda u, v: W(.054 + v, s * .136 + u, D - .0176), .009, "letters", COL)
        rows = [[W(a + w * x, s * b, h + w * .7 * y) for x, y in ring(16, 1)] for b, a, w, h in ((.030, -.006, .0085, -.085), (.080, -.002, .0080, -.080), (.120, .002, .0090, -.076), (.152, .005, .0110, -.073), (.166, .006, .0090, -.072))]
        loft(f"stalk_{nm}", rows, "black_satin", COL, True, True, 50)
    box("steering_lower_bridge", rounded([(-.062, -.016), (-.062, .016), (-.076, .013), (-.076, -.013)], .003), D - .006, D + .002, "black_satin", .001)
    rows = [[W(a + r * x, r * y * 1.1, h) for x, y in ring(36, 1)] for r, a, h in ((.052, 0, D - .032), (.056, 0, D - .040), (.056, -.004, D - .075), (.050, -.010, D - .120), (.046, -.016, D - .200))]
    loft("steering_column", rows, "black_satin", COL, True, True, 40)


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
    o = patch(f"door_insert_{nm}", ins, lambda x, z: lay(x, z, .0035), "door_cloth", COL, .03)
    uv = [((s * p.co.y, p.co.x, p.co.z)) for p in o.data.vertices]
    uv_set(o, lambda i: ((2.84 - uv[i][1]) / .62, (uv[i][2] - .49) / .2325))
    tube(f"door_insert_edge_{nm}", [lay(x, z, .003) for x, z in ins], .0025, "trim", COL, 6, True)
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
    # Grab handle: open carbon frame that leans forward from the armrest to the opener
    a, b = np.array((2.236, .522)), np.array((2.076, .712))
    size = float(np.linalg.norm(b - a))
    d, e = (b - a) / size, np.array((b[1] - a[1], a[0] - b[0])) / size

    def grip(u, w):
        p = a + d * u + e * w
        k = u / size
        return lay(p[0], p[1], .010 + .046 * max(0, math.sin(math.pi * (.10 + .84 * k))) ** .7 - 9 * w * w)
    outer = rounded([(0, -.027), (size, -.023), (size, .023), (0, .027)], .010)
    slot = rounded([(.040, -.0125), (size - .034, -.0105), (size - .034, .0105), (.040, .0125)], .007)
    o = sheet(f"door_grab_{nm}", outer, [slot], grip, "carbon", COL, .008)
    flip_out(o, -s)
    uv_box(bevel(solidify(o, .013), .004, 3), .008)
    tube(f"door_grab_trim_{nm}", [grip(u, w) + Vector((0, -s * .0006, 0)) for u, w in slot], .0014, "chrome_satin", COL, 6, True)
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
    uv_box(patch(f"door_net_{nm}", pocket, lambda x, z: lay(x, z, .030), "mesh", COL, .04), .017, 1.732)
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
