"""Everything that lines the cabin: carpets, headliner, pillars, door panels, load bay."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403

COL = "Interior"
DOOR_IN = .062  # distance between outer skin and door trim
smooth_ = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0.), 1.))


def floor():
    ys = np.linspace(-.76, .76, 39)

    def z(x, y):
        toe = .30 * smooth_((1.48 - x) / .26)
        tunnel = .115 * math.exp(-(y / .115) ** 4)
        ramp = .115 * smooth_((x - 2.86) / .13)
        return .232 + toe + tunnel + ramp + .035 * smooth_((abs(y) - .68) / .05)
    xs = np.concatenate([np.linspace(1.22, 1.52, 14), np.linspace(1.56, 3.60, 60)])
    loft("carpet", [[(x, y, z(x, y)) for y in ys] for x in xs], "beige_carpet", COL, angle=70)
    # Mats with a stitched rim and the heel pad of the driver
    for nm, y0, x0, x1, w in (("driver", -.395, 1.46, 1.99, .225), ("passenger", .395, 1.46, 1.99, .225), ("rear_left", -.40, 2.66, 2.90, .22), ("rear_right", .40, 2.66, 2.90, .22)):
        poly = rounded([(x0, y0 - w), (x1, y0 - w), (x1, y0 + w), (x0, y0 + w)], .05, 6)
        sheet(f"mat_{nm}", poly, [], lambda x, y: (x, y, z(x, y) + .010), "carpet", COL, .03)
        tube(f"mat_rim_{nm}", [(x, y, z(x, y) + .009) for x, y in resample(poly, .02)], .0042, "dark_leather", COL, 8, True)
    sheet("heel_pad", rounded([(1.60, -.52), (1.86, -.50), (1.86, -.30), (1.60, -.28)], .02, 4), [], lambda x, y: (x, y, z(x, y) + .0125), "black_satin", COL, .02)
    # Firewall behind the dashboard
    loft("firewall", [[(x, y, zz) for y in (-.80, -.4, 0, .4, .80)] for x, zz in ((1.225, .50), (1.215, .70), (1.235, .94))], "carpet", COL)


def headliner():
    """Follows the roof 22 mm below; map lights, sun visors, grab handles."""
    x0, x1 = 1.985, 4.135

    def pt(x, u):
        w = .632 - .055 * smooth_((x - 2.6) / 1.4) - .02 * smooth_((2.2 - x) / .2)
        y = u * w
        return Vector((x, y, top_z(x, y) - .024 - .012 * smooth_((abs(u) - .88) / .12)))
    xs, us = np.linspace(x0, x1, 60), np.linspace(-1, 1, 33)
    front = [pt(x0 - .030 + .055 * abs(u) ** 2, u) for u in us]
    loft("headliner", [front] + [[pt(max(x, x0 + .055 * abs(u) ** 2), u) for u in us] for x in xs], "headliner", COL, angle=70)
    # Sliding shade below the sunroof glass
    fr = rounded([(2.235, -.430), (2.720, -.430), (2.720, .430), (2.235, .430)], .05, 7)
    lay = lambda x, y, h: Vector((x, y, top_z(x, y) - .0245 - h))
    rows = [[lay(x, y, h) for x, y in outset(fr, g)] for g, h in ((.010, 0), (.009, .004), (.002, .0045), (0, .001))]
    loft("sunroof_frame", rows, "headliner", COL, True, angle=50)
    slab("sunroof_shade_grip", rounded([(2.262, -.055), (2.284, -.055), (2.284, .055), (2.262, .055)], .009, 5), "z", lay(2.27, 0, .006).z, lay(2.27, 0, -.002).z, "headliner", COL, .002)
    console = rounded([(2.020, -.082), (2.200, -.070), (2.200, .070), (2.020, .082)], .018, 6)
    rows = [[lay(x, y, h) for x, y in outset(console, g)] for g, h in ((.003, -.002), (0, .012), (-.008, .020), (-.03, .022))]
    loft("roof_console", rows, "beige_plastic", COL, True, angle=50)
    sheet("roof_console_face", outset(console, -.03), [], lambda x, y: lay(x, y, .022), "beige_plastic", COL, .02)
    for s, nm in SIDES:
        p = rounded([(2.040, s * .012), (2.078, s * .012), (2.078, s * .058), (2.040, s * .058)], .006, 4)
        slab(f"map_light_{nm}", p, "z", lay(2.06, 0, .0255).z, lay(2.06, 0, .015).z, "lens_flutes", COL, .001)
        p = rounded([(2.088, s * .018), (2.104, s * .018), (2.104, s * .050), (2.088, s * .050)], .004, 4)
        slab(f"map_switch_{nm}", p, "z", lay(2.09, 0, .0265).z, lay(2.09, 0, .015).z, "button", COL, .0015)
        # Sun visors
        v = rounded([(2.000, s * .115), (2.004, s * .520), (2.150, s * .505), (2.160, s * .130)], .020, 6)
        rows = [[lay(x, y, h) for x, y in outset(v, g)] for g, h in ((-.004, .001), (0, .005), (0, .014), (-.005, .018))]
        loft(f"sun_visor_{nm}", rows, "headliner", COL, True, True, 50)
        for k, x in enumerate((2.42, 3.06) if s > 0 else (3.06,)):
            y = pt(x, .955).y * s
            path = curve([(x - .085, y, top_z(x, y) - .030), (x - .066, y - s * .012, top_z(x, y) - .062), (x, y - s * .016, top_z(x, y) - .070), (x + .066, y - s * .012, top_z(x, y) - .062), (x + .085, y, top_z(x, y) - .030)], 8)
            tube(f"grab_handle_{nm}{k + 1}", path, .0085, "beige_plastic", COL, 12)
    slab("sunroof_switch", rounded([(2.130, -.020), (2.168, -.020), (2.168, .020), (2.130, .020)], .006, 4), "z", lay(2.15, 0, .0275).z, lay(2.15, 0, .015).z, "button", COL, .002)
    # Mirror on the windscreen
    c = Vector((2.010, 0, 1.232))
    rows = [[c + Vector((.012 * (1 - k * k * .5) + a * .0135 * e, k * .122, b * .034 * e)) for a, b in ring(32, 1)] for k in np.linspace(-1, 1, 25) for e in (max(.03, 1 - abs(k) ** 6) ** .4,)]
    loft("inner_mirror", rows, "black_satin", COL, True, True, 60)
    sheet("inner_mirror_glass", rounded([(-.110, -.026), (.110, -.026), (.110, .026), (-.110, .026)], .022, 7), [], lambda y, z: c + Vector((.012 * (1 - (y / .122) ** 2 * .5) + .0142, y, z)), "mirror", COL, .01)
    tube("inner_mirror_stalk", [c + Vector((.004, 0, .010)), c + Vector((-.030, 0, .045)), Vector((1.955, 0, top_z(1.955, 0) - .010))], .008, "black_satin", COL, 12)


def pillars(panes):
    """Trim between the windows: one sheet per side that leaves the panes open."""
    outer = [(1.335, .955), (1.50, 1.045), (1.70, 1.140), (1.86, 1.222), (2.00, 1.288), (2.14, 1.322), (2.60, 1.342), (3.20, 1.334), (3.80, 1.302), (4.13, 1.268), (4.215, 1.200), (4.300, 1.110), (4.375, 1.020), (4.375, .930), (3.60, .930), (2.70, .930), (1.60, .930)]
    for s, nm in SIDES:
        def lay(x, z, s=s):
            p = lift((x, side_y(x, z), z), -.030)  # parallel to the outer skin, also where the pillar leans in
            return (p.x, s * min(p.y, .80), p.z)
        sheet(f"pillar_trim_{nm}", outer, [outset(p, .004) for p in panes], lay, "headliner", COL, .022)
        for i, p in enumerate(panes):  # reveals between trim and glass
            pts = resample(outset(p, .004), .02)
            loft(f"window_reveal_{nm}{i + 1}", [[lay(x, z) for x, z in pts], [(q.x, s * q.y, q.z) for q in (lift((x, side_y(x, z), z), -.006) for x, z in pts)]], "black_satin", COL, True, angle=60)


def sails():
    """Dark corner trim in front of the door glass, where the tweeters sit."""
    poly = rounded([(1.555, .935), (1.812, .935), (1.774, 1.140), (1.735, 1.118)], [.02, .01, .01, .02], 5)
    for s, nm in SIDES:
        def lay(x, z, h, s=s):
            return (x, s * min(side_y(x, z) - .054 - h, .79 - h), z)
        r = resample(poly, .012)
        sheet(f"mirror_sail_trim_{nm}", outset(r, -.003), [], lambda x, z: lay(x, z, .007), "dark_plastic", COL, .014)
        loft(f"mirror_sail_edge_{nm}", [[lay(x, z, h) for x, z in q] for q, h in ((outset(r, -.003), .007), (r, .005), (r, -.004))], "dark_plastic", COL, True, angle=60)


def inner(x, z, s, d=0.):
    """Point on the door trim, d towards the cabin."""
    return Vector((x, s * (min(side_y(x, z), .895) - DOOR_IN - .020 * smooth_((z - .72) / .22) - d), z))


def door_panels():
    for s, nm in SIDES:
        for part, x0, x1, xa0, xa1 in (("front", 1.500, 2.640, 1.86, 2.44), ("rear", 2.665, 3.420, 2.86, 3.28)):
            front = part == "front"
            tag = f"{part}_{nm}"
            top = lambda x: .915 + .030 * (x - 1.5)
            upper = lambda x: (.800 + .040 * math.sin(math.pi * min(1, max(0, (x - x0) / (x1 - x0))))) if front else .825 + .03 * math.sin(math.pi * min(1, max(0, (x - x0) / (x1 - x0))))
            rear = lambda z: x1 if front else x1 + .0 + .26 * smooth_((z - .45) / .45) - .06
            grid_ = lambda f0, f1, d, n=24, m=12: [[inner(x, f0(x) + (f1(x) - f0(x)) * t, s, d(x, t)) for x in (np.linspace(x0, rear(f0(x0) + (f1(x0) - f0(x0)) * t), n))] for t in np.linspace(0, 1, m)]
            # Upper trim in black, insert in leather, lower panel in beige plastic
            loft(f"door_upper_{tag}", grid_(upper, top, lambda x, t: .016 * math.sin(math.pi * min(1, t * 1.05)) ** .6 + .004), "dark_plastic", COL, angle=60)
            loft(f"door_cap_{tag}", [[inner(x, top(x), s, .004) for x in np.linspace(x0, rear(.92), 24)], [Vector((x, s * (side_y(x, top(x)) - .012), top(x) + .006)) for x in np.linspace(x0, rear(.92), 24)]], "dark_plastic", COL)
            loft(f"door_insert_{tag}", grid_(lambda x: .560, upper, lambda x, t: .007 + .009 * math.sin(math.pi * t) ** .5), "beige_leather", COL, angle=60)
            loft(f"door_lower_{tag}", grid_(lambda x: .262, lambda x: .560, lambda x, t: .006 + .014 * math.sin(math.pi * t) ** .5), "beige_plastic", COL, angle=60)
            # Edges close the gap to the outer skin
            for xe, q in ((x0, "a"), (None, "b")):
                zs = np.linspace(.262, .92, 26)
                pts = [(xe if xe else rear(z), z) for z in zs]
                loft(f"door_edge_{tag}{q}", [[inner(x, z, s, .004) for x, z in pts], [Vector((x, s * (side_y(x, z) - .014), z)) for x, z in pts]], "beige_plastic", COL)
            armrest(tag, s, xa0, xa1, front)
            pocket_and_speaker(tag, s, front)
            handle(tag, s, front)
            sill(tag, s, x0 - .03, x1 + .02) if front else sill(tag, s, x0 - .02, 3.24)


def armrest(tag, s, a, b, front):
    zt = .640
    rows = []
    for t in np.linspace(0, 1, 30):
        x = a + (b - a) * t
        w = .014 + .084 * min(1, math.sin(math.pi * min(1, max(0, t * .94 + .04))) ** .45)
        z = zt - .020 * t + .010 * math.sin(math.pi * t)
        o = inner(x, z, s)
        rows.append([o + Vector((0, -s * d, h)) for d, h in ((-.010, .004), (w * .5, .009), (w * .86, .006), (w * .97, -.002), (w, -.014), (w * .97, -.036), (w * .74, -.066), (-.010, -.105))])
    loft(f"door_armrest_{tag}", rows, "beige_leather", COL, True, True, 60)
    for off in (.0, .006):
        stitch_line = [r[2] + Vector((0, s * off, .0008)) for r in rows[2:-2]]
        from seats import stitch
        stitch(f"door_stitch_{tag}{int(off * 1000)}", stitch_line)
    # Pull handle in front of the armrest, sweeping up to the mirror controls
    if front:
        path = curve([inner(1.900, .628, s, .066), inner(1.800, .660, s, .072), inner(1.715, .735, s, .058), inner(1.668, .822, s, .036), inner(1.640, .890, s, .018)], 9)
        rows = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            n = Vector((0, -s, 0))
            m = t.cross(n).normalized()
            w = .030 - .008 * i / len(path)
            rows.append([p + m * w * x + n * d for x, d in ((-1, -.030), (-1, -.004), (-.7, .004), (0, .007), (.7, .004), (1, -.004), (1, -.030))])
        loft(f"door_pull_{tag}", rows, "dark_plastic", COL, True, True, 60)
    switches(tag, s, front)


def switches(tag, s, front):
    """Window switches in a black panel at the front end of the armrest."""
    x0, x1 = (1.800, 1.960) if front else (2.800, 2.880)
    c = lambda x, d, h: inner(x, .655, s, 0) + Vector((0, -s * d, h - .050 * 0 + (.0)))
    poly = rounded([(x0, .008), (x1, .008), (x1, .070), (x0 + .02, .070)], .010, 5)
    rows = [[c(x, d, h) for x, d in outset(poly, g)] for g, h in ((0, -.020), (0, .004), (-.003, .006))]
    loft(f"window_panel_{tag}", rows, "piano", COL, True, True, 50)
    driver = front and s < 0
    spots = [(1.905, .024), (1.905, .052), (1.865, .024), (1.865, .052)] if driver else [((x0 + x1) / 2 + .01, .040)]
    for i, (x, d) in enumerate(spots):
        v = [c(x + a, d + e, h) for a, e, h in ((-.013, -.010, .005), (.013, -.010, .005), (.013, .010, .005), (-.013, .010, .005), (-.011, -.009, .013), (.010, -.009, .010), (.010, .009, .010), (-.011, .009, .013))]
        bevel(add(f"window_switch_{tag}{i + 1}", v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "button", COL), .002)
        add(f"window_switch_mark_{tag}{i + 1}", [c(x + a, d + e, .0136) for a, e in ((-.0095, -.004), (-.0082, -.004), (-.0082, .004), (-.0095, .004))], [(0, 1, 2, 3)], "mark", COL)
    if driver:
        for i, x in enumerate((1.838, 1.822)):
            slab(f"door_lock_switch{i + 1}", [(x - .006, c(x, .030, 0).y - .010), (x + .006, c(x, .030, 0).y - .010), (x + .006, c(x, .030, 0).y + .010), (x - .006, c(x, .030, 0).y + .010)], "z", c(x, 0, .003).z, c(x, 0, .0095).z, "button", COL, .002)
        text("window_text", "ALL AUTO", lambda u, v: c(1.886 - v, .038 - u, .0068), .0045, "mark", COL)


def pocket_and_speaker(tag, s, front):
    # Speaker grille: a round frame with a modelled mesh
    x, z, r = (1.625, .405, .082) if front else (2.80, .420, .070)
    at = lambda a, b, d: inner(x + a, z + b, s, d + .014)
    loft(f"speaker_frame_{tag}", [[at(a * k, b * k, d) for a, b in ring(56, r)] for k, d in ((1.06, .000), (1.05, .008), (1.0, .010), (.97, .005))], "beige_plastic", COL, True, angle=50)
    honeycomb(f"speaker_mesh_{tag}", ring(48, r * .985), lambda a, b, d: at(a, b, .006 - d), "beige_plastic", COL, .0062, .0014, .003)
    sheet(f"speaker_cone_{tag}", ring(40, r), [], lambda a, b: at(a, b, .001), "black", COL, .02)
    # Map pocket: a raised wall in front of the lower panel
    a, b = (1.750, 2.420) if front else (2.915, 3.300)
    rows = []
    for t in np.linspace(0, 1, 26):
        xx = a + (b - a) * t
        e = min(1, math.sin(math.pi * min(1, max(0, t))) * 3.2) ** .6
        rows.append([inner(xx, zz, s, d * e + .010) for zz, d in ((.300, .004), (.330, .040), (.400, .052), (.462, .050), (.470, .046), (.462, .040), (.400, .038), (.340, .004))])
    loft(f"door_pocket_{tag}", rows, "beige_plastic", COL, False, angle=60)
    if front and s < 0:  # electric tailgate and fuel flap
        c = inner(1.735, .520, s, .024)
        for i, dx in enumerate((-.022, .022)):
            slab(f"tailgate_switch{i + 1}", rounded([(c.x + dx - .018, c.z - .011), (c.x + dx + .018, c.z - .011), (c.x + dx + .018, c.z + .011), (c.x + dx - .018, c.z + .011)], .004, 4), "y", *sorted((c.y, c.y - s * .008)), "button", COL, .002)


def handle(tag, s, front):
    """Silver release lever in a black bowl, with the red lock tab."""
    x, z = (1.835, .800) if front else (2.905, .815)
    at = lambda a, b, d: inner(x + a, z + b, s, d + .030)
    bowl = rounded([(-.058, -.028), (.062, -.022), (.066, .026), (-.040, .032)], .022, 7)
    loft(f"door_bowl_{tag}", [[at(a * k, b * k, d) for a, b in bowl] for k, d in ((1.06, -.016), (1.04, -.002), (1.01, .001), (.96, .0), (.88, -.0070), (.5, -.0085), (.05, -.0085))], "black_satin", COL, True, angle=50)
    path = [at(a, b, d) for a, b, d in ((.070, -.032, .006), (.020, -.034, .012), (-.042, -.030, .014), (-.066, -.008, .015), (-.052, .026, .010), (-.040, .036, .004))]
    path = curve(path, 8)
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = Vector((0, -s, 0))
        m = t.cross(n).normalized()
        rows.append([p + m * .0085 * a + n * d for a, d in ((-1, 0), (-.8, .005), (0, .0075), (.8, .005), (1, 0), (0, -.004))])
    loft(f"door_lever_{tag}", rows, "silver_trim", COL, True, True, 60)
    slab(f"door_lock_tab_{tag}", rounded([(x + .032, z - .004), (x + .050, z - .003), (x + .048, z + .018), (x + .034, z + .018)], .004, 4), "y", *sorted((at(.04, 0, -.004).y, at(.04, 0, .006).y)), "red", COL, .0015)
    if front and s < 0:
        c = lambda a, b, d: inner(1.735 + a, .842 + b, s, .018 + d)
        loft("mirror_panel", [[c(a, b, d) for a, b in outset(rounded([(-.026, -.034), (.026, -.034), (.026, .034), (-.026, .034)], .010, 6), g)] for g, d in ((.001, -.004), (0, .003), (-.002, .0045))], "piano", COL, True, True, 50)
        revolve("mirror_knob", c(0, -.010, .004), (0, 1, 0), [(.0165, -.002), (.0165, .007), (.014, .009), (.0001, .0095)], "button", COL, 32)
        for i, a in enumerate((-.016, 0, .016)):
            p = c(-a, .021, .004)
            slab(f"mirror_switch{i + 1}", rounded([(p.x - .0065, p.z - .006), (p.x + .0065, p.z - .006), (p.x + .0065, p.z + .006), (p.x - .0065, p.z + .006)], .002, 4), "y", p.y, p.y + .004, "button", COL, .001)
        for i, (a, nm) in enumerate(((.020, "1"), (0, "2"), (-.020, "SET"))):  # seat memory
            p = inner(1.985 - a, .705, s, .016)
            slab(f"memory_{nm.lower()}", rounded([(p.x - .008, p.z - .006), (p.x + .008, p.z - .006), (p.x + .008, p.z + .006), (p.x - .008, p.z + .006)], .002, 4), "y", p.y, p.y + .005, "button", COL, .001)
            text(f"memory_text_{nm.lower()}", nm, lambda u, v, p=p: (p.x - u, p.y + .0054, p.z + v), .0042, "mark", COL)


def sill(tag, s, x0, x1):
    xs = np.linspace(x0, x1, 20)
    y = lambda x: side_y(x, .30) - .012
    loft(f"sill_trim_{tag}", [[Vector((x, s * yy, z)) for yy, z in ((y(x), .262), (y(x) - .012, .285), (y(x) - .070, .292), (y(x) - .120, .285), (y(x) - .150, .225))] for x in xs], "beige_plastic", COL, angle=40)
    loft(f"sill_plate_{tag}", [[Vector((x, s * yy, z)) for yy, z in ((y(x) - .022, .2885), (y(x) - .025, .2925), (y(x) - .064, .2945), (y(x) - .067, .2915))] for x in xs[3:-3]], "steel", COL, True, True)


def side_covers():
    """Lower B-pillar, kick panels and the panel beside the rear seat."""
    for s, nm in SIDES:
        kick = [(1.22, .22), (1.52, .22), (1.52, .92), (1.38, .955), (1.24, .94)]
        sheet(f"kick_panel_{nm}", kick, [], lambda x, z: (x, s * min(side_y(x, z) - .045, .795 - .212 * smooth_((1.505 - x) / .10)), z), "beige_plastic", COL, .02)
        b = [(2.585, .262), (2.720, .262), (2.715, .935), (2.600, .935)]
        sheet(f"b_pillar_lower_{nm}", b, [], lambda x, z: (x, s * (side_y(x, z) - .050), z), "beige_plastic", COL, .03)
        q = [(3.02, .262), (3.14, .345), (3.22, .50), (3.31, .66), (3.44, .80), (3.50, .935), (4.36, .935), (4.40, .62), (3.40, .30)]
        sheet(f"quarter_trim_{nm}", q, [], lambda x, z: (x, s * min(side_y(x, z) - .055, .800 - .172 * smooth_((x - 3.24 - .30 * smooth_((z - .42) / .42)) / .11) * smooth_((.90 - z) / .16)), z), "beige_plastic", COL, .03)


def boot():
    """Load bay: carpeted floor, side walls, sill and tailgate trim."""
    z0 = .600
    wide = lambda x: min(side_y(x, .65) - .07, .622 - .082 * smooth_((x - 4.25) / .3))
    rows = [[(x, wide(x) * u, z0 + .004 * math.cos(u * 3)) for u in np.linspace(-1, 1, 15)] for x in np.linspace(3.60, 4.545, 16)]
    loft("boot_floor", rows, "carpet", COL, angle=60)
    for s, nm in SIDES:
        rows = [[Vector((x, s * (wide(x) + d), z)) for d, z in ((0, z0), (.004, .72), (.020, .84), (.060, .905), (.120, .932))] for x in np.linspace(3.62, 4.40, 16)]
        loft(f"boot_side_{nm}", rows, "beige_plastic", COL, angle=60)
        rail = [Vector((x, s * .43, z0 + .008)) for x in np.linspace(3.72, 4.46, 2)]
        tube(f"boot_rail_{nm}", rail, .006, "chrome_satin", COL, 10)
        for i, x in enumerate((3.78, 4.38)):  # lashing eyes
            tube(f"lashing_eye_{nm}{i + 1}", [Vector((x + .018 * math.cos(a), s * .52, z0 + .012 + .018 * abs(math.sin(a)))) for a in np.linspace(0, math.pi, 14)], .0028, "chrome_satin", COL, 8)
    rows = [[(x, y, z) for y in np.linspace(-.545, .545, 12)] for x, z in ((4.530, z0 - .004), (4.545, z0 + .018), (4.600, z0 + .020), (4.625, z0 - .030), (4.630, .50))]
    loft("boot_sill", rows, "black_satin", COL, angle=50)
    # Roller cover between seat and tailgate
    rows = [[(x, u * min(.700, side_y(x, .93) - .057), .925 - .004 * math.cos(u * 2)) for u in np.linspace(-1, 1, 13)] for x in np.linspace(3.735, 4.360, 10)]
    loft("boot_cover", rows, "carpet", COL, angle=60)
    tube("boot_cover_roller", [(3.720, -.600, .925), (3.720, .600, .925)], .026, "dark_plastic", COL, 20)
    # Tailgate from the inside
    def rear(y, z, d):
        p = surf((6, y, z), (-1, 0, 0))
        return Vector((p.x - .030 - d, y, z))
    rows = [[rear(y, z, d) for y in np.linspace(-.52, .52, 21)] for z, d in ((.545, .0), (.60, .020), (.75, .028), (.88, .024), (.948, .006), (.958, -.018))]
    loft("tailgate_trim", rows, "beige_plastic", COL, angle=50)
    for s, nm in SIDES:  # corner between the side trim and the tailgate frame, in front of the tail lamps
        rows = []
        for z in np.linspace(.60, 1.262, 24):
            xa = float(np.interp(z, [.93, 1.02, 1.11, 1.20, 1.268], [4.370, 4.370, 4.295, 4.210, 4.125]))
            a = lift((xa, side_y(xa, z), z), -.034)
            yb = .552 - .16 * (z - 1) - .02 * smooth_((.75 - z) / .1)
            b = rear(yb, z, .012)
            a.y = min(a.y, .74)
            m = a.lerp(b, .5) + Vector((-.012, -.012, 0))
            rows.append([(p.x, s * p.y, p.z) for p in (a, a.lerp(m, .6) + Vector((-.004, -.004, 0)), m, b.lerp(m, .5), b)])
        loft(f"boot_corner_{nm}", rows, "beige_plastic", COL, angle=60)
        rows = [[rear(s * y, z, d) for y, d in ((.485 - .15 * (z - 1), .004), (.505 - .15 * (z - 1), .010), (.535 - .16 * (z - 1), .004), (.548 - .16 * (z - 1), -.018))] for z in np.linspace(.95, 1.235, 12)]
        loft(f"tailgate_side_trim_{nm}", rows, "beige_plastic", COL, angle=50)
    rows = [[Vector((x, y, top_z(x, y) - d)) for y in np.linspace(-.47, .47, 15)] for x, d in ((4.118, .030), (4.150, .040), (4.195, .034), (4.215, .012))]
    loft("tailgate_top_trim", rows, "beige_plastic", COL, angle=50)


def lining(panes):
    floor()
    headliner()
    pillars(panes)
    sails()
    door_panels()
    side_covers()
    boot()
