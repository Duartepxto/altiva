"""Everything that lines the cabin: carpets, headliner, pillars, door panels, load bay."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403

COL = "Interior"
REAR_PULL = .985  # the rear pull handle is the front one, moved back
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
    loft("firewall", [[(x, w * k, zz) for k in (-1, -.5, 0, .5, 1)] for x, zz, w in ((1.225, .50, .80), (1.215, .70, .76), (1.235, .94, .66))], "carpet", COL)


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
    roof_console(lay)
    for s, nm in SIDES:
        # Sun visors
        v = rounded([(2.000, s * .158), (2.004, s * .530), (2.150, s * .515), (2.158, s * .168)], .020, 6)
        rows = [[lay(x, y, h) for x, y in outset(v, g)] for g, h in ((-.004, .001), (0, .005), (0, .014), (-.005, .018))]
        loft(f"sun_visor_{nm}", rows, "headliner", COL, True, True, 50)
        for k, x in enumerate((2.42, 3.06) if s > 0 else (3.06,)):
            y = pt(x, .955).y * s
            path = curve([(x - .085, y, top_z(x, y) - .030), (x - .066, y - s * .012, top_z(x, y) - .062), (x, y - s * .016, top_z(x, y) - .070), (x + .066, y - s * .012, top_z(x, y) - .062), (x + .085, y, top_z(x, y) - .030)], 8)
            tube(f"grab_handle_{nm}{k + 1}", path, .0085, "beige_plastic", COL, 12)
    # Mirror on the windscreen
    c = Vector((2.010, 0, 1.232))
    rows = [[c + Vector((.012 * (1 - k * k * .5) + a * .0135 * e, k * .122, b * .034 * e)) for a, b in ring(32, 1)] for k in np.linspace(-1, 1, 25) for e in (max(.03, 1 - abs(k) ** 6) ** .4,)]
    loft("inner_mirror", rows, "black_satin", COL, True, True, 60)
    sheet("inner_mirror_glass", rounded([(-.110, -.026), (.110, -.026), (.110, .026), (-.110, .026)], .022, 7), [], lambda y, z: c + Vector((.012 * (1 - (y / .122) ** 2 * .5) + .0142, y, z)), "mirror", COL, .01)
    tube("inner_mirror_stalk", [c + Vector((.004, 0, .010)), c + Vector((-.030, 0, .045)), Vector((1.955, 0, top_z(1.955, 0) - .010))], .008, "black_satin", COL, 12)


def roof_console(lay):
    """Lamp pod behind the mirror: two ribbed lenses with their push buttons, sunroof switch, microphone and the lid of the glasses holder."""
    pod = rounded([(1.996, -.140), (2.205, -.112), (2.205, .112), (1.996, .140)], [.030, .035, .035, .030], 8)
    lens = {s: rounded([(2.004, s * .046), (2.004, s * .126), (2.084, s * .117), (2.084, s * .058)], [.004, .022, .008, .004], 6) for s, _ in SIDES}
    lid = rounded([(2.096, -.098), (2.192, -.090), (2.192, .090), (2.096, .098)], [.012, .024, .024, .012], 7)
    mid = rounded([(2.028, -.036), (2.080, -.044), (2.080, .044), (2.028, .036)], .006, 5)
    mic = rounded([(2.004, -.036), (2.020, -.036), (2.020, .036), (2.004, .036)], .004, 4)
    deep = lambda x, y: .0135 + .0045 * (1 - (y / .14) ** 2)
    rows = [[lay(x, y, h if h < .01 else deep(x, y)) for x, y in outset(pod, g)] for g, h in ((.003, -.002), (.0015, .006), (-.004, .012), (-.0055, .012))]
    loft("roof_console", rows, "beige_plastic", COL, True, angle=60)
    sheet("roof_console_face", outset(pod, -.0055), [*lens.values(), lid, mid, mic], lambda x, y: lay(x, y, deep(x, y)), "beige_plastic", COL, .007)

    def well(name, hole, d, mat, back):
        q = [lay(x, y, deep(x, y)) for x, y in hole]
        c = lambda g, k: [lay(x, y, deep(x, y) + k) for x, y in outset(hole, g)]
        loft(f"{name}_edge", [c(.0012, .0001), c(.0004, .0006), q, c(-.0006, -d)], mat, COL, True, angle=60)
        sheet(f"{name}_back", outset(hole, .001), [], lambda x, y: lay(x, y, deep(x, y) - d), back, COL, .01)
    for s, nm in SIDES:
        well(f"map_light_{nm}", lens[s], .004, "beige_plastic", "lens_smoke")
        v, f = [], []
        for x in np.arange(2.0065, 2.0825, .0026):  # ribs across the lens
            y0, y1 = .049 + .15 * max(0, x - 2.004) , .1235 - .11 * (x - 2.004) - .010 * max(0, 1 - (x - 2.004) / .010)
            for a, b in ((y0, .0835), (.0855, .0905 if 2.018 < x < 2.066 else y1), (.1075 if 2.018 < x < 2.066 else y1, y1)):
                if b - a > .002:
                    n = len(v)
                    v += [lay(x + d, s * y, deep(x, y) - .0035 + h) for y in (a, b) for d, h in ((-.0011, 0), (0, .0016), (.0011, 0))]
                    f += [(n, n + 1, n + 4, n + 3), (n + 1, n + 2, n + 5, n + 4)]
        add(f"map_ribs_{nm}", v, f, "lens_clear", COL, 20)
        b = rounded([(2.020, s * .092), (2.064, s * .092), (2.060, s * .105), (2.024, s * .106)], .005, 5)
        loft(f"map_button_{nm}", [[lay(x, y, deep(x, y) + h) for x, y in outset(b, g)] for g, h in ((0, -.004), (0, .0010), (-.0014, .0022), (-.004, .0024))], "lens_flutes", COL, True, True, 40)
    # Glasses holder: a domed lid with a push edge
    dome_ = lambda x, y: deep(x, y) + .0075 * max(0, 1 - ((x - 2.144) / .050) ** 2) * max(0, 1 - (y / .100) ** 4)
    well("glasses_gap", lid, .003, "beige_plastic", "black")
    e = resample(outset(lid, -.0011), .006)
    loft("glasses_lid_edge", [[lay(x, y, deep(x, y) - .003) for x, y in e], [lay(x, y, dome_(x, y)) for x, y in e]], "beige_plastic", COL, True)
    sheet("glasses_lid", e, [], lambda x, y: lay(x, y, dome_(x, y)), "beige_plastic", COL, .006)
    # Sunroof rocker between the lamps
    well("sunroof_panel", mid, .002, "panel", "panel")
    for k, (a, b) in enumerate(((-.033, -.002), (.002, .033))):
        q = rounded([(2.036, a), (2.074, a), (2.074, b), (2.036, b)], .003, 4)
        loft(f"sunroof_switch{k + 1}", [[lay(x, y, deep(x, y) + h + .10 * abs(x - 2.055)) for x, y in outset(q, g)] for g, h in ((0, -.003), (0, .0010), (-.0012, .0020))], "button", COL, True, True, 40)
        for i, x in enumerate((2.043, 2.067)):
            m = (a + b) / 2
            tri = [(0, -.0030), (0, .0030), (.0040 * (1 if i else -1), 0)]
            add(f"sunroof_mark{k + 1}{i + 1}", [lay(x + p, m + q_, deep(x, m) + .0033) for p, q_ in tri], [(0, 1, 2)], "mark", COL)
    well("microphone", mic, .0012, "beige_plastic", "beige_plastic")
    v, f = [], []
    for i in range(5):
        for k in range(17):
            n, x, y = len(v), 2.0055 + .0032 * i, -.029 + .0034 * k + .0017 * (i % 2)
            v += [lay(x + .0011 * a, y + .0011 * b, deep(x, y) - .0009) for a, b in ring(8, 1)]
            f.append(tuple(range(n, n + 8)))
    add("microphone_holes", v, f, "black", COL)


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
            loft(f"window_reveal_{nm}{i + 1}", [[lay(x, z) for x, z in pts], [(q.x, s * q.y, q.z) for q in (lift((x, side_y(x, z), z), -.0035) for x, z in outset(pts, .0075))]], "black_satin", COL, True, angle=60)
            back = lambda x, z, d: (lambda q: (q.x, s * q.y, q.z))(lift((x, side_y(x, z), z), d))
            loft(f"window_frit_{nm}{i + 1}", [[back(x, z, d) for x, z in outset(pts, g)] for g, d in ((.0125, -.0035), (.0125, -.0078), (-.0040, -.0078))], "frit", COL, True)


SAIL = rounded([(1.655, .935), (1.812, .935), (1.786, 1.078), (1.758, 1.068)], [.03, .012, .010, .016], 7)


def sail_plane():
    """The corner trim is a flat piece that stands just clear of the pillar trim behind it: y = a + b x + c z."""
    pts = np.array([(x, z) for x in np.linspace(1.66, 1.805, 13) for z in np.linspace(.937, 1.074, 11) if inside(SAIL, np.array([(x, z)]))[0]])

    def limit(x, z):
        y = side_y(x, z)
        p = lift((x, y, z), -.030)
        return min(y - .061, .785, y - .0009 / max(y - p.y, .010) - .005)
    y = np.array([limit(*p) for p in pts])
    A = np.column_stack([np.ones(len(pts)), pts])
    k = np.linalg.lstsq(A, y, rcond=None)[0]
    k[0] += min(y - A @ k)
    return lambda x, z: k[0] + k[1] * x + k[2] * z


def sails():
    """Dark corner trim in front of the door glass, where the tweeters sit."""
    at = sail_plane()
    for s, nm in SIDES:
        lay = lambda x, z, h, s=s: (x, s * (at(x, z) - h), z)
        r = resample(SAIL, .005)
        sheet(f"mirror_sail_trim_{nm}", outset(r, -.003), [], lambda x, z: lay(x, z, .003), "dark_plastic", COL, .014)
        loft(f"mirror_sail_edge_{nm}", [[lay(x, z, h) for x, z in q] for q, h in ((outset(r, -.003), .003), (r, .001), (r, -.022))], "dark_plastic", COL, True, angle=60)
        back = [(x, z) for x, z in outset(r, .012)]
        sheet(f"mirror_sail_back_{nm}", back, [], lambda x, z, s=s: (lambda p: (p.x, s * p.y, p.z))(lift((x, side_y(x, z), z), -.020)), "black", COL, .02)


def inner(x, z, s, d=0.):
    """Point on the door trim, d towards the cabin."""
    return Vector((x, s * (min(side_y(x, z), .895) - DOOR_IN - .020 * smooth_((z - .72) / .22) - d), z))


def door_panels():
    for s, nm in SIDES:
        for part, x0, x1, xa0, xa1 in (("front", 1.500, 2.640, 1.86, 2.632), ("rear", 2.665, 3.420, 2.845, 3.402)):
            front = part == "front"
            tag = f"{part}_{nm}"
            top = lambda x: .915 + .030 * (x - 1.5)
            arch_ = lambda x: math.sin(math.pi * min(1, max(0, (x - x0) / (x1 - x0))))
            upper = lambda x: (.800 + .040 * arch_(x)) if front else .825 + .03 * arch_(x)
            rear = lambda z: x1 if front else x1 + .26 * smooth_((z - .45) / .45) - .085
            grid_ = lambda f0, f1, d, n=30, m=14, z_=None: [[inner(x, f0(x) + (f1(x) - f0(x)) * t, s, d(x, t)) for x in (np.linspace(x0, rear(f0(x0) + (f1(x0) - f0(x0)) * t), n))] for t in np.linspace(0, 1, m)]
            # Dark, padded upper trim; soft leather insert; one-piece lower panel with the open pocket
            loft(f"door_upper_{tag}", grid_(upper, top, lambda x, t: .003 + .017 * math.sin(math.pi * min(1, .06 + t * .98)) ** .5), "dash_skin", COL, angle=60)
            loft(f"door_cap_{tag}", [[inner(x, top(x), s, .004) for x in np.linspace(x0, rear(.92), 24)], [Vector((x, s * (side_y(x, top(x)) - .012), top(x) + .006)) for x in np.linspace(x0, rear(.92), 24)]], "dark_plastic", COL)
            off = 0 if front else REAR_PULL
            hollow = lambda x, t: .0105 * smooth_((2.165 + off - .185 * max(0, t - .38) ** 1.5 / .62 ** 1.5 - x) / .022) * smooth_((t - .36) / .05) * smooth_((1.03 - t) / .06)  # scooped out behind the pull handle
            loft(f"door_insert_{tag}", grid_(lambda x: .560, lambda x: upper(x) - .001, lambda x, t: .002 + .013 * min(1, (1 - t) * 9) ** .5 * (1 - .25 * t) - hollow(x, t), 110, 40), "beige_leather", COL, angle=60)
            lower_panel(tag, s, x0, rear, front)
            for xe, q in ((x0, "a"), (None, "b")):  # edges close the gap to the outer skin
                zs = np.linspace(.262, .92, 26)
                pts = [(xe if xe else rear(z), z) for z in zs]
                loft(f"door_edge_{tag}{q}", [[inner(x, z, s, .004) for x, z in pts], [Vector((x, s * (side_y(x, z) - .014), z)) for x, z in pts]], "beige_plastic", COL)
            armrest(tag, s, xa0, xa1, front)
            handle(tag, s, front)
            sill(tag, s, x0 - .03, x1 + .02) if front else sill(tag, s, x0 - .02, 3.24)


def lower_panel(tag, s, x0, rear, front):
    """Lower half of the door trim: speaker, and a long pocket behind an opening with a rolled edge."""
    top_ = .578
    bulge = lambda x, z: .006 + .022 * smooth_((z - .262) / .09) * (1 - .55 * smooth_((z - .47) / .10))
    lay = lambda x, z, h=0.: inner(x, z, s, bulge(x, z) + h)
    outline = [(x0, .262), (rear(.262), .262), (rear(.42), .42), (rear(.50), .50), (rear(top_), top_), (x0, top_)]
    c, r = ((1.628, .405), .080) if front else ((2.795, .415), .066)
    pocket = [(1.748, .520), (1.800, .546), (2.120, .538), (2.440, .516), (2.420, .446), (2.330, .392), (1.900, .356), (1.795, .360), (1.760, .420)] if front else [(2.905, .520), (2.940, .540), (3.230, .528), (3.215, .450), (3.150, .392), (2.960, .366), (2.915, .410)]
    pocket = loop(pocket, 6)
    disc = [(c[0] + a, c[1] + b) for a, b in ring(56, r * 1.06)]
    sheet(f"door_lower_{tag}", outline, [pocket, disc], lay, "beige_plastic", COL, .020)
    q = resample(pocket, .010)
    m = np.mean(q, 0)
    deep = lambda x, z: inner(x, z, s, -.030)
    # Rolled lip that sweeps round the opening, then the walls and the bottom of the pocket
    loft(f"door_pocket_lip_{tag}", [[lay(*p, h) for p in outset(q, g)] for g, h in ((.011, -.001), (.009, .0035), (.004, .0060), (0, .0045), (-.0022, -.002), (-.0025, -.014))] + [[deep(*(m + (np.array(p) - m) * .985)) for p in q]], "beige_plastic", COL, True, angle=60)
    sheet(f"door_pocket_back_{tag}", outset(q, .002), [], deep, "beige_plastic", COL, .025)
    # Speaker: collar, mesh and dark cone
    at = lambda a, b, d: lay(c[0] + a, c[1] + b, d)
    loft(f"speaker_frame_{tag}", [[at(a * k, b * k, d) for a, b in ring(64, r)] for k, d in ((1.10, -.001), (1.09, .0035), (1.05, .0062), (1.01, .0050), (.985, .0010), (.985, -.006))], "beige_plastic", COL, True, angle=50)
    honeycomb(f"speaker_mesh_{tag}", ring(56, r * .99), lambda a, b, d: at(a, b, .0010 - d), "beige_plastic", COL, .0052, .0013, .003)
    sheet(f"speaker_cone_{tag}", ring(48, r * 1.04), [], lambda a, b: at(a, b, -.006), "black", COL, .02)
    if front and s < 0:  # tailgate opener at the front end of the pocket
        o = deep(1.792, .478)
        P = lambda u, v, h=0.: o + Vector((-u, -s * (h + .001), v))
        raised(f"tailgate_bezel", rounded([(-.022, -.015), (.022, -.015), (.022, .015), (-.022, .015)], .004, 4), -.004, .0030, "dark_plastic", .001, P)
        raised(f"tailgate_switch", rounded([(-.0175, -.011), (.0175, -.011), (.0175, .011), (-.0175, .011)], .003, 4), .002, .0058, "button", .0012, P)
        ribbons("tailgate_mark", [[(-.0062, -.0018), (-.0062, .0004), (-.0040, .0010), (-.0020, .0028), (.0036, .0028), (.0060, -.0018), (-.0062, -.0018)], [(.0036, .0028), (.0068, .0046)]], lambda u, v: P(u, v, .0061), .0006, "mark", COL, .0004)


def armrest(tag, s, a, b, front):
    """Padded rest on a plastic carrier; at its front end the carrier turns into the pull handle."""
    from seats import stitch
    zt = lambda t: .646 - .020 * t + .008 * math.sin(math.pi * t)
    reach = lambda t: (.080 - .014 * t) * (1 - .80 * smooth_((t - .90) / .10))
    pad, under = [], []
    for t in np.linspace((.235 if s < 0 else .20) if front else .19, 1, 34):
        x = a + (b - a) * t
        w, o = reach(t), inner(x, zt(t), s)
        P = lambda d, h: o + Vector((0, -s * d, h))
        pad.append([P(d, h) for d, h in ((-.004, .012), (.010, .0085), (w * .45, .0100), (w * .80, .0085), (w * .94, .0040), (w, -.0050), (w * .985, -.0180), (w * .955, -.0215), (w * .5, -.022), (-.004, -.022))])
    for t in np.linspace(0, 1, 40):
        x = a + (b - a) * t
        w, o = reach(t), inner(x, zt(t), s)
        P = lambda d, h: o + Vector((0, -s * d, h))
        under.append([P(d, h) for d, h in ((-.004, -.018), (w * .96, -.0195), (w * .985, -.0225), (w * .96, -.050), (w * .80, -.074), (w * .45, -.092), (-.004, -.100))])
    loft(f"door_armrest_{tag}", pad, "beige_leather", COL, True, True, 60)
    loft(f"door_armrest_base_{tag}", under, "beige_plastic", COL, True, True, 50)
    for off in (.0, .0055):
        stitch(f"door_stitch_{tag}{int(off * 10000)}", [r[3].lerp(r[4], .35) + Vector((0, s * off, .0004 + off * .10)) for r in pad[1:-2]])
    pull(tag, s, 0 if front else REAR_PULL)
    switches(tag, s, front)


def pull(tag, s, off=0):
    """Pull handle: rises from the rest in one sweep and spreads out below the window, where the driver finds the mirror controls."""
    keys = [(2.040, .600, .068, .024), (1.945, .610, .078, .029), (1.860, .650, .082, .033), (1.800, .728, .070, .034), (1.768, .806, .050, .038), (1.744, .872, .034, .042), (1.724, .932, .018, .040)]
    path = curve([inner(x + off, z, s, d) for x, z, d, _ in keys], 10)
    wide = np.interp(np.linspace(0, len(keys) - 1, len(path)), range(len(keys)), [k[3] for k in keys])
    rows, frames = [], []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = Vector((0, -s, 0))
        n = (n - t * n.dot(t)).normalized()
        m = t.cross(n).normalized()
        w = wide[i]
        frames.append((p, t, m, n))
        rows.append([p + m * w * x + n * d for x, d in ((-.90, -.026), (-1, -.016), (-1, -.004), (-.86, .003), (-.5, .0062), (0, .0072), (.5, .0062), (.86, .003), (1, -.004), (1, -.016), (.90, -.026))])
    loft(f"door_pull_{tag}", rows, "dark_plastic", COL, True, True, 60)
    if s > 0 or off:
        return
    p, t, m, n = min(frames, key=lambda f: abs(f[0].z - .815))
    up = t if t.z > 0 else -t
    side = m if m.x > 0 else -m  # towards the driver
    P = lambda u, v, h=0.: p - side * u + up * v + n * (h + .0072 - 5.0 * u * u)
    plate_ = rounded([(-.027, -.036), (.026, -.036), (.029, .030), (-.029, .036)], .008, 6)
    raised("mirror_panel", plate_, -.004, .0016, "panel", .0006, P)
    revolve("mirror_knob", P(0, -.012, .001), n, [(.0178, -.002), (.0178, .0055), (.0168, .0072), (.0140, .0080), (.0001, .0083)], "button", COL, 48)
    glyph = [[(-.0045, -.0040), (-.0045, .0036), (.0050, .0030), (.0058, .0006), (.0020, -.0012), (-.0020, -.0016), (-.0028, -.0040), (-.0045, -.0040)]]
    ribbons("mirror_mark", glyph, lambda u, v: P(u, v - .012, .0098), .0006, "mark", COL, .0006)
    for k in range(4):
        b = math.pi / 4 + k * math.pi / 2
        revolve(f"mirror_dot{k + 1}", P(.0140 * math.cos(b), -.012 + .0140 * math.sin(b), .0085), n, [(.0011, 0), (.0008, .0008), (.0001, .0010)], "button", COL, 12)
    revolve("mirror_fold", P(-.0170, .0185, .001), n, [(.0082, -.002), (.0082, .0045), (.0070, .0058), (.0001, .0062)], "button", COL, 32)
    ribbons("mirror_fold_mark", [[(u * .62, v * .62) for u, v in glyph[0]]], lambda u, v: P(-.0170 + u, .0185 + v, .0077), .0005, "mark", COL, .0005)
    sel = rounded([(-.0060, .0110), (.0230, .0130), (.0230, .0270), (-.0060, .0265)], .0068, 6)
    raised("mirror_select", sel, 0, .0052, "button", .0014, P)
    raised("mirror_select_grip", rounded([(.0055, .0125), (.0100, .0128), (.0100, .0262), (.0055, .0260)], .002, 4), .004, .0082, "button", .0012, P)
    for body, u in (("L", -.0005), ("R", .0165)):
        text(f"mirror_text_{body}", body, lambda a, b, u=u: P(u + a, .0195 + b, .0056), .0042, "mark", COL)


def switches(tag, s, front):
    """Window switches in deep wells between the pull handle and the leather insert."""
    driver = front and s < 0
    x0, x1 = (1.872, 2.034) if driver else (1.905, 2.010) if front else (2.853, 2.946)
    o = lambda x: inner(x, .657, s)
    P = lambda x, d, h=0.: o(x) + Vector((0, -s * d, h - .05 * (x - x0)))
    d0, d1 = .004, .072 if driver else .050
    poly = rounded([(x0, d0), (x1, d0), (x1, d1), (x0, d1)], .010, 6)
    n = 2 if driver else 1
    wide = (x1 - x0 - .010) / n
    wells = [rounded([(x0 + .006 + i * wide, d0 + .007), (x0 + i * wide + wide - (.012 if driver else .000), d0 + .007), (x0 + i * wide + wide - (.012 if driver else .000), d1 - .007), (x0 + .006 + i * wide, d1 - .007)], .006, 5) for i in range(n)]
    sheet(f"window_panel_{tag}", poly, wells, lambda x, d: P(x, d, .004), "panel", COL, .010)
    e = resample(poly, .006)
    loft(f"window_panel_edge_{tag}", [[P(*p, h) for p in outset(e, g)] for g, h in ((0, .004), (.0014, .0026), (.0016, -.030))], "panel", COL, True, angle=50)
    for i, w in enumerate(wells):
        q = resample(w, .005)
        c = np.mean(q, 0)
        floor_ = lambda p: -.013 + .010 * smooth_((p[0] - w[0][0]) / .040)
        loft(f"window_well_{tag}{i + 1}", [[P(*p, .004) for p in q], [P(*(c + (np.array(p) - c) * .96), .001) for p in q], [P(*(c + (np.array(p) - c) * .92), floor_(p)) for p in q], [P(*c, -.006)] * len(q)], "panel", COL, True, angle=60)
        lo, hi = np.min(w, 0), np.max(w, 0)
        for j in range(2 if driver else 1):
            half_ = (hi[1] - lo[1]) / (2 if driver else 1)
            y0, y1 = lo[1] + .0012 + j * half_, lo[1] - .0012 + (j + 1) * half_
            xa, xb = hi[0] - .0385, hi[0] - .0035  # rear part of the well; the front stays open for the finger
            prof = [(xa, -.004), (xa, .0100), (xa + .003, .0118), (xa + .012, .0102), (xb - .004, .0064), (xb, .0050), (xb, -.004)]
            rows = [[P(x, d, h - r - .0062) for x, h in prof] for d, r in ((y0, .0016), (y0 + .0014, .0002), (y0 + .003, 0), (y1 - .003, 0), (y1 - .0014, .0002), (y1, .0016))]
            loft(f"window_switch_{tag}{i + 1}{j + 1}", rows, "button", COL, True, True, 40)
            yc = (y0 + y1) / 2
            raised(f"window_switch_mark_{tag}{i + 1}{j + 1}", rounded([(xa + .006, yc - .0070), (xa + .0085, yc - .0070), (xa + .0085, yc + .0070), (xa + .006, yc + .0070)], .0008, 3), .0018, .0058, "ring_silver", .0004, P)
    if driver:
        xm = wells[1][0][0] - .0062
        text("window_text", "ALL AUTO", lambda u, v: P(xm - v, (d0 + d1) / 2 + u, .0043), .0046, "mark", COL)
        for k, (dx, body) in enumerate(((-.0135, "lock"), (-.0325, "window"))):
            q = rounded([(x0 + dx - .008, .020), (x0 + dx + .008, .020), (x0 + dx + .008, .052), (x0 + dx - .008, .052)], .003, 4)
            raised(f"door_{body}_bed", outset(q, .003), -.022, .0030, "panel", .001, P)
            raised(f"door_{body}_switch", q, 0, .0066, "button", .0014, P)
        ribbons("door_lock_mark", [[(-.0022, -.0024), (-.0022, .0008), (.0022, .0008), (.0022, -.0024), (-.0022, -.0024)], [(-.0014, .0008), (-.0014, .0028), (.0014, .0028), (.0014, .0008)]], lambda u, v: P(x0 - .0135 - v, .036 - u, .0070), .0006, "mark", COL, .0004)


def handle(tag, s, front):
    """Satin release lever that wraps a dark bowl, with the lock tab at its front end."""
    x, z = (1.890, .802) if front else (2.890, .822)
    at = lambda a, b, d: inner(x + a, z + b, s, d + .032)
    bowl = rounded([(-.062, -.026), (.060, -.022), (.066, .022), (-.044, .030)], [.022, .018, .016, .022], 8)
    loft(f"door_bowl_{tag}", [[at(a * k, b * k, d) for a, b in bowl] for k, d in ((1.10, -.014), (1.08, .0008), (1.03, .0024), (.98, .0008), (.90, -.009), (.55, -.0100), (.0005, -.0100))], "black_satin", COL, True, angle=60)
    keys = [(.066, -.0205, -.004, .0040), (.030, -.0255, .008, .0085), (-.012, -.0270, .012, .0105), (-.046, -.0215, .013, .0135), (-.0605, -.0020, .012, .0140), (-.0560, .0190, .008, .0095), (-.0420, .0290, -.004, .0040)]
    path = curve([at(a, b, d) for a, b, d, _ in keys], 9)
    wide = np.interp(np.linspace(0, len(keys) - 1, len(path)), range(len(keys)), [k[3] for k in keys])
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = Vector((0, -s, 0))
        m = t.cross(n).normalized()
        rows.append([p + m * wide[i] * a + n * d for a, d in ((-1, -.002), (-.94, .0020), (-.6, .0046), (0, .0056), (.6, .0046), (.94, .0020), (1, -.002), (0, -.005))])
    loft(f"door_lever_{tag}", rows, "ring_silver", COL, True, True, 60)
    o = at(.044, .002, -.010)
    P = lambda u, v, h=0.: o + Vector((u, -s * h, v))
    raised(f"door_lock_tab_{tag}", rounded([(-.0075, -.013), (.0075, -.012), (.0075, .012), (-.0075, .013)], .003, 4), -.004, .0070, "button", .0016, P)
    raised(f"door_lock_mark_{tag}", rounded([(-.0055, .0062), (.0055, .0062), (.0055, .0100), (-.0055, .0100)], .001, 3), .005, .0073, "red", .0003, P)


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
        q = [(3.02, .262), (3.14, .345), (3.22, .50), (3.31, .66), (3.44, .80), (3.50, .935), (4.36, .935), (4.36, .870), (3.80, .870), (3.60, .60), (3.40, .30)]
        sheet(f"quarter_trim_{nm}", q, [], lambda x, z: (x, s * min(side_y(x, z) - .055, .800 - .030 * smooth_((x - 3.24 - .30 * smooth_((z - .42) / .42)) / .11) * smooth_((.90 - z) / .16)), z), "beige_plastic", COL, .03)


def wheel_cheeks():
    """Trim over the front of the rear wheel housing, between the bench and the door."""
    for s, nm in SIDES:
        rows = [[Vector((REAR_AXLE - math.sqrt(.371 ** 2 - (z - .322) ** 2), s * y, z)) for y in np.linspace(.60, .815, 8)] for z in np.linspace(.262, .640, 22)]
        loft(f"wheel_cheek_{nm}", rows, "beige_plastic", COL, angle=60)


def door_seals():
    """Rubber between the door trims and the B-pillar, so no dark slot is left."""
    for s, nm in SIDES:
        zs = np.linspace(.272, .955, 36)
        rows = []
        for z in zs:
            p = Vector((2.6525, s * (min(side_y(2.6525, z), .895) - DOOR_IN - .020 * smooth_((z - .72) / .22) - .002), z))
            rows.append([p + Vector((a, s * b, 0)) for a, b in ((-.014, .034), (-.0135, .006), (-.010, .0005), (-.004, -.0020), (.004, -.0020), (.010, .0005), (.0135, .006), (.014, .034))])
        loft(f"door_seal_{nm}", rows, "dark_soft", COL, True, True, 60)


def boot():
    """Load bay after the photographs: carpeted floor in three parts, walls that bulge over the wheels, lamp, lashing eyes, ribbed sill plates and latch."""
    z0 = .600
    wide = lambda x: min(side_y(x, .65) - .070, .632 - .118 * smooth_((4.06 - x) / .12) - .078 * smooth_((x - 4.30) / .24))
    lid = rounded([(3.735, -.395), (4.500, -.395), (4.500, .395), (3.735, .395)], .012, 4)
    pull_ = rounded([(4.300, -.052), (4.350, -.052), (4.350, .052), (4.300, .052)], .008, 5)
    eyes = [(x, s * y) for x, y in ((3.800, .455), (4.440, .478)) for s in (1, -1)]
    cups = [rounded([(x - .024, y - .017), (x + .024, y - .017), (x + .024, y + .017), (x - .024, y + .017)], .005, 4) for x, y in eyes]
    outer = [(x, wide(x) - .001) for x in np.linspace(3.600, 4.532, 40)]
    sheet("boot_floor", outer + [(x, -y) for x, y in reversed(outer)], [pull_, *cups], lambda x, y: (x, y, z0), "carpet", COL, .022)
    groove = lambda name, pts: ribbons(name, [pts], lambda u, v: (u, v, z0 + .0006), .0032, "black", COL, .006)
    groove("boot_floor_gap", [*lid, lid[0]])
    groove("boot_floor_fold", [(4.020, -.395), (4.020, .395)])

    def cup(name, hole, d, mat="black_satin"):
        c = np.mean(hole, 0)
        ring_ = lambda g, h: [(x, y, z0 + h) for x, y in outset(hole, g)]
        loft(f"{name}_cup", [ring_(.0050, .0004), ring_(.0044, .0026), ring_(.0006, .0030), ring_(-.0008, .0010), ring_(-.0020, -d), [(c[0] + (x - c[0]) * .02, c[1] + (y - c[1]) * .02, z0 - d) for x, y in hole]], mat, COL, True, angle=50)
    cup("boot_handle", pull_, .016)
    tube("boot_handle_bar", [(4.318, -.047, z0 - .002), (4.318, .047, z0 - .002)], .0045, "black_satin", COL, 12)
    for i, ((x, y), q) in enumerate(zip(eyes, cups)):
        cup(f"lashing_{i + 1}", q, .012)
        tube(f"lashing_eye_{i + 1}", [Vector((x + .016 * math.cos(a), y + .0115 * math.sin(a), z0 - .001)) for a in np.linspace(0, 2 * math.pi, 26, endpoint=False)], .0026, "chrome_satin", COL, 8, True)
    for s, nm in SIDES:
        wall = lambda x, z: Vector((x, s * min(wide(x) + .010 * ((z - z0) / .3) ** 2 + .055 * smooth_((z - .845) / .085), min(side_y(x, z), side_y(x + .03, z)) - .038), z))
        # Higher up the tail leans forward, so every row stops where the body is still wide enough for the opening
        ends = {}

        def end(z):
            z = round(z, 4)
            if z not in ends:
                ends[z] = max(x for x in np.linspace(4.30, 4.535, 95) if x == 4.30 or min(side_y(x, z), side_y(x + .03, z)) - .042 >= .545)
            return ends[z]
        row = lambda z: np.linspace(3.600, end(z), 64)
        loft(f"boot_side_{nm}", [[wall(x, z) for x in row(z)] for z in np.linspace(z0, .868, 14)], "carpet", COL, angle=70)
        loft(f"boot_side_upper_{nm}", [[wall(x, z) + Vector((0, -s * d, 0)) for x in row(z)] for z, d in ((.862, -.002), (.866, .004), (.880, .005), (.915, .004), (.940, -.004))], "dark_plastic", COL, angle=60)
        edge = lambda z: abs(wall(end(z), z).y)
        frame = [[Vector((end(z) + .022 * t, s * (edge(z) + max(0, side_y(end(z) + .040, z) - .042 - edge(z)) * t), z)) for t in (0, .12, .5, 1)] for z in np.linspace(.50, .950, 80)]
        loft(f"boot_frame_{nm}", frame, "dark_plastic", COL, angle=50)
        P = lambda u, v, h, x0=4.240, z1=.900: wall(x0 + u, z1 + v) + Vector((0, -s * (h + .004), 0))
        slot = rounded([(-.030, -.015), (.030, -.015), (.030, .015), (-.030, .015)], .005, 5)
        loft(f"boot_lamp_frame_{nm}", [[P(u, v, h) for u, v in outset(slot, g)] for g, h in ((.0045, -.002), (.0040, .0022), (.0005, .0028), (0, .0008))], "dark_plastic", COL, True, angle=50)
        sheet(f"boot_lamp_{nm}", slot, [], lambda u, v: P(u, v, .0010), "lens_clear", COL, .006)
        for k in range(6):  # air outlets next to the lamp
            y_ = [(-.022, -.0145 + .0058 * k - .0013), (.022, -.0145 + .0058 * k - .0013), (.022, -.0145 + .0058 * k + .0013), (-.022, -.0145 + .0058 * k + .0013)]
            add(f"boot_vent_{nm}{k + 1}", [P(u, v, .0014, 4.130) for u, v in y_], [(0, 1, 2, 3)], "black", COL)
        door = rounded([(4.130, .640), (4.400, .640), (4.385, .835), (4.130, .835)], .022, 6)  # lid of the side pocket
        ribbons(f"boot_pocket_gap_{nm}", [[*door, door[0]]], lambda u, v: tuple(wall(u, v) + Vector((0, -s * .0008, 0))), .0030, "black", COL, .006)
        grip = rounded([(4.225, .795), (4.275, .795), (4.275, .820), (4.225, .820)], .005, 4)
        loft(f"boot_pocket_grip_{nm}", [[wall(x, z) + Vector((0, -s * h, 0)) for x, z in outset(grip, g)] for g, h in ((.003, 0), (.0025, .003), (0, .0032), (-.0015, .0005), (-.010, .0002))], "black_satin", COL, True, True, 50)
    # Sill: black moulding, two ribbed aluminium plates and the striker between them
    prof = ((4.528, z0 - .004), (4.536, z0 + .012), (4.545, z0 + .018), (4.600, z0 + .020), (4.612, z0 + .012), (4.625, z0 - .030), (4.630, .50))
    loft("boot_sill", [[(x, y, z) for y in np.linspace(-.545, .545, 12)] for x, z in prof], "black_satin", COL, angle=50)
    for s, nm in SIDES:
        ys = (s * .095, s * .505)
        loft(f"boot_sill_plate_{nm}", [[(x, y, z0 + h) for y in ys] for x, h in ((4.5445, .0175), (4.5455, .0208), (4.6005, .0218), (4.6015, .0190))], "steel", COL, True, True)
        v, f = [], []
        for y in np.linspace(.105, .495, 34):
            n = len(v)
            v += [(x, s * (y + a), z0 + .0211 + .018 * (x - 4.5455) + h) for x in (4.550, 4.596) for a, h in ((-.0036, 0), (0, .0011), (.0036, 0))]
            f += [(n, n + 1, n + 4, n + 3), (n + 1, n + 2, n + 5, n + 4)]
        add(f"boot_sill_ribs_{nm}", v, f, "steel", COL, 60)
    tray = rounded([(4.546, -.060), (4.602, -.060), (4.602, .060), (4.546, .060)], .008, 5)
    loft("boot_latch_tray", [[(x, y, z0 + .0205 + h) for x, y in outset(tray, g)] for g, h in ((0, -.002), (-.001, .0022), (-.004, .0026), (-.0055, -.0002), (-.010, -.0006))], "black", COL, True, True, 50)
    tube("boot_striker", curve([Vector(p) for p in ((4.566, -.020, z0 + .018), (4.566, -.019, z0 + .034), (4.568, 0, z0 + .039), (4.566, .019, z0 + .034), (4.566, .020, z0 + .018))], 6), .0042, "chrome_satin", COL, 12)
    # Roller cover between seat and tailgate
    rows = [[(x, u * min(.700, side_y(x, .93) - .057), .925 - .004 * math.cos(u * 2)) for u in np.linspace(-1, 1, 13)] for x in np.linspace(3.735, 4.360, 10)]
    loft("boot_cover", rows, "carpet", COL, angle=60)
    tube("boot_cover_roller", [(3.720, -.600, .925), (3.720, .600, .925)], .026, "dark_plastic", COL, 20)
    # Tailgate from the inside
    def rear(y, z, d):
        p = surf((6, y, z), (-1, 0, 0))
        return Vector((p.x - .030 - d, y, z))
    rows = [[rear(y, z, d) for y in np.linspace(-.57, .57, 23)] for z, d in ((.545, .0), (.60, .020), (.75, .028), (.88, .024), (.948, .006), (.958, -.018))]
    loft("tailgate_trim", rows, "beige_plastic", COL, angle=50)
    for s, nm in SIDES:  # corner between the side trim and the tailgate frame, in front of the tail lamps
        rows = []
        for z in np.linspace(.868, 1.285, 18):
            xa = float(np.interp(z, [.93, 1.02, 1.11, 1.20, 1.268], [4.370, 4.370, 4.295, 4.210, 4.125]))
            a = lift((xa, side_y(xa, z), z), -.034)
            yb = .612 - .20 * (z - 1) - .02 * smooth_((.75 - z) / .1)
            b = rear(yb, z, .012)
            a.y = min(a.y, .74)
            m = a.lerp(b, .5) + Vector((-.012, -.012, 0))
            rows.append([(p.x, s * p.y, p.z) for p in (a, a.lerp(m, .6) + Vector((-.004, -.004, 0)), m, b.lerp(m, .5), b)])
        loft(f"boot_corner_{nm}", rows, "beige_plastic", COL, angle=60)
        rows = [[rear(s * y, z, d) for y, d in ((.540 - .19 * (z - 1), .004), (.562 - .19 * (z - 1), .010), (.594 - .20 * (z - 1), .004), (.608 - .20 * (z - 1), -.018))] for z in np.linspace(.99, 1.262, 12)]
        loft(f"tailgate_side_trim_{nm}", rows, "beige_plastic", COL, angle=50)
    rows = [[Vector((x, y, top_z(x, y) - d)) for y in np.linspace(-.47, .47, 15)] for x, d in ((4.118, .030), (4.150, .040), (4.195, .034), (4.215, .012))]
    loft("tailgate_top_trim", rows, "beige_plastic", COL, angle=50)


def lining(panes):
    floor()
    headliner()
    pillars(panes)
    sails()
    door_panels()
    door_seals()
    side_covers()
    wheel_cheeks()
    boot()
