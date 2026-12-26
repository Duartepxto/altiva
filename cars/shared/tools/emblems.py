"""The four brand emblems, large, from the drawings already used on the cars. Metal and enamel, and once more as a pale
relief that the site puts on the wall behind a car.

blender -b -P cars/shared/tools/emblems.py -- <out dir> [samples] [size] [porsche,ferrari,bmw,honda]

Writes <brand>.png (transparent) and <brand>-relevo.png (white on white, to multiply over any colour).
Every emblem is about 2 high, centred, and lies on z = 0 facing up."""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "C:/Windows/Fonts/{}.ttf"
METAL = {"gold": ((.80, .55, .22), .20), "gold_light": ((.93, .72, .36), .30), "gold_rim": ((.95, .74, .38), .14), "chrome": ((.82, .83, .85), .10)}
ENAMEL = {"black": (.006, .006, .007), "red": (.52, .012, .012), "yellow": (.93, .60, .004), "white": (.86, .87, .88), "blue": (.012, .20, .58), "green": (.0, .22, .07), "italian_red": (.58, .012, .016)}
relief = False


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    if name == "clay":
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.82, .82, .82, 1), .8
    elif name in METAL:
        c, r = METAL[name]
        b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = (*c, 1), 1, r
        if name == "gold_light":  # finely hammered, as on the real shield
            nodes, links = m.node_tree.nodes, m.node_tree.links
            dots, bump, co = nodes.new("ShaderNodeTexVoronoi"), nodes.new("ShaderNodeBump"), nodes.new("ShaderNodeNewGeometry")
            dots.inputs["Scale"].default_value = 95
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = .32, .01
            links.new(co.outputs["Position"], dots.inputs["Vector"])
            links.new(dots.outputs["Distance"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], b.inputs["Normal"])
    else:
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*ENAMEL[name], 1), .32
        b.inputs["Specular IOR Level"].default_value = .12
        b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value, b.inputs["Coat IOR"].default_value = 1, .03, 1.32
    return m


def link(data, mat, z, thick, bevel):
    data.dimensions, data.fill_mode = "2D", "BOTH"
    data.extrude, data.bevel_depth, data.bevel_resolution = max(thick / 2 - bevel, .0005), bevel, 4
    data.materials.append(material("clay" if relief else mat))
    o = bpy.data.objects.new("part", data)
    o.location.z = z + thick / 2
    bpy.context.scene.collection.objects.link(o)
    return o


def part(polys, mat, z=0., thick=.05, bevel=.010):
    """A flat piece: the first outline, with the others cut out of it. z is where it starts, thick how much it stands out."""
    c = bpy.data.curves.new("part", "CURVE")
    if bevel > .003:  # the rounded edge grows outwards: start that much further in
        polys = [inset(p, bevel if i == 0 else -bevel) for i, p in enumerate(polys)]
    for p in polys:
        p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > .0012]
        s = c.splines.new("POLY")
        s.points.add(len(p) - 1)
        for q, (x, y) in zip(s.points, p):
            q.co = (x, y, 0, 1)
        s.use_cyclic_u = True
    return link(c, mat, z, thick, bevel)


def letter(ch, x, y, h, mat, z, thick, font="arialbd", turn=0., wide=1., bevel=.004):
    """One letter with capitals h high, centred on x, y."""
    c = bpy.data.curves.new("letter", "FONT")
    c.body, c.font, c.align_x = ch, bpy.data.fonts.load(FONT.format(font), check_existing=True), "CENTER"
    c.size, c.resolution_u = h / .716, 24
    o = link(c, mat, z, thick, bevel)
    o.scale.x = wide
    o.rotation_euler.z = turn
    o.location.x, o.location.y = x + math.sin(turn) * h / 2, y - math.cos(turn) * h / 2
    return o


def smooth(pts, n=8, closed=True):
    out, k = [], len(pts)
    for i in range(k if closed else k - 1):
        p = [pts[(i + j) % k] if closed else pts[min(max(i + j, 0), k - 1)] for j in (-1, 0, 1, 2)]
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * p[1][a] + (p[2][a] - p[0][a]) * t + (2 * p[0][a] - 5 * p[1][a] + 4 * p[2][a] - p[3][a]) * t * t + (3 * p[1][a] - p[0][a] - 3 * p[2][a] + p[3][a]) * t ** 3) for a in (0, 1)))
    return out if closed else out + [pts[-1]]


def ring(r, a0=0., a1=2 * math.pi, n=180):
    return [(r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n if a1 - a0 > 6.28 else n + 1)]


def inset(poly, d):
    """Moves an outline inwards by d, without the loops that sharp corners leave."""
    poly = [p for i, p in enumerate(poly) if math.dist(p, poly[i - 1]) > 1e-5]
    n, out = len(poly), []
    if n < 3:
        return poly
    area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n))
    side = 1 if area > 0 else -1
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = poly[i - 1], poly[i], poly[(i + 1) % n]
        u, v = (bx - ax, by - ay), (cx - bx, cy - by)
        lu, lv = math.hypot(*u), math.hypot(*v)
        nx, ny = -u[1] / lu - v[1] / lv, u[0] / lu + v[0] / lv
        l2 = max((nx * nx + ny * ny) / 2, .25)
        out.append((bx + side * d * nx / l2, by + side * d * ny / l2))

    def far(p):
        for i in range(n):
            (ax, ay), (bx, by) = poly[i - 1], poly[i]
            t = max(0, min(1, ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
            if math.hypot(p[0] - ax - t * (bx - ax), p[1] - ay - t * (by - ay)) < abs(d) * .97:
                return False
        return True
    return [p for p in out if far(p)]


def clip(poly, room):
    """The part of poly inside room; small hollows in the outline of room are ignored."""
    turn = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    hull = []
    for pts in (sorted(room), sorted(room)[::-1]):
        row = []
        for p in pts:
            while len(row) > 1 and turn(row[-2], row[-1], p) <= 1e-9:
                row.pop()
            row.append(p)
        hull += row[:-1]
    room = hull
    for i in range(len(room)):
        (ax, ay), (bx, by) = room[i - 1], room[i]
        d = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        out = []
        for k in range(len(poly)):
            p, q = poly[k - 1], poly[k]
            if d(p) * d(q) < 0:
                s = d(p) / (d(p) - d(q))
                out.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s))
            if d(q) >= 0:
                out.append(q)
        poly = out
    return poly


def porsche():
    marks = json.load(open(os.path.join(HERE, "../../porsche-911-gt3-rs/code/marks.json")))
    wide = .775  # the drawing is in units of the shield, which is narrower than it is high
    at = lambda pts: [((x - 450) / 194 * 1., (497.5 - y) / 194) for x, y in pts]
    own = lambda pts: [(x * 291 / 194, y * 387 / 194) for x, y in pts]
    top = smooth(at([(307, 331), (340, 318), (395, 308), (450, 305), (505, 308), (560, 318), (593, 331)]), 8, False)
    side = smooth(at([(593, 331), (593, 420), (588, 500), (573, 552), (546, 601), (505, 650), (480, 672), (450, 690)]), 8, False)
    rim = top[:-1] + side + [(-x, y) for x, y in side[::-1][1:-1]]
    room = inset(rim, .050)
    lay = lambda pts, *a: part([clip(at(pts), room)], *a)
    part([rim], "gold", 0, .10, .02)
    part([rim, inset(rim, .035)], "gold_rim", .09, .05, .014)
    for poly in ([(317, 373), (380, 364), (446, 361), (446, 511), (319, 511)], [(454, 515), (578, 515), (567, 552), (541, 599), (501, 647), (478, 667), (454, 681)]):
        lay(poly, "gold_light", .09, .025, .006)
    for mat, poly in (("black", [(453, 361), (486, 361.6), (520, 364), (553, 369), (585, 376), (585, 395), (453, 395)]), ("red", [(453, 400), (585, 400), (585, 432), (453, 432)]),
                      ("black", [(453, 437), (585, 437), (584, 471), (453, 471)]), ("red", [(453, 476), (583, 476), (580, 510), (453, 510)]),
                      ("black", [(320, 515), (447, 515), (447, 547), (327, 547)]), ("red", [(329, 553), (447, 553), (447, 586), (344, 586)]),
                      ("black", [(347, 591), (447, 591), (447, 624), (370, 624)]), ("red", [(374, 630), (447, 630), (447, 680), (415, 660)])):
        lay(poly, mat, .09, .03, .005)
    horn = own(marks["antler"][0])
    ox, oy = at([(340, 413)])[0]
    for x, y, k in ((340, 413, 1), (342, 454, .92), (343, 492, .84), (472, 562, .94), (470, 602, .84), (469, 643, .60)):
        cx, cy = at([(x, y)])[0]
        part([clip([(cx + (u - ox) * k, cy + (w - oy) * k) for u, w in horn], room)], "black", .105, .035, .0015)
    half = smooth(at([(504, 433), (504, 514), (500, 533), (488, 551), (470, 564), (450, 569)]), 8, False)
    shield = [(-x, y) for x, y in half[::-1]][1:] + half
    part([shield], "gold_light", .10, .05, .008)
    part([shield, inset(shield, .022)], "gold_rim", .14, .03, .007)
    for i, p in enumerate(marks["horse"]):
        if i != 3:
            part([own(p)], "black", .145, .035, .003)
    for i, ch in enumerate("STUTTGART"):
        x, y = at([(450.5 + (i - 4) * 9.8, 441.5)])[0]
        letter(ch, x, y, .043, "black", .145, .02, wide=.92, bevel=.001)
    for ch, x in zip("PORSCHE", (-111, -75, -37, -1, 35, 73, 109)):
        u = x / 125
        letter(ch, *at([(450 + x, 339 + 13 * u * u)])[0], .148, "black", .09, .05, wide=1.12, turn=-.17 * u)


def ferrari():
    horse = json.load(open(os.path.join(HERE, "prancing-horse.json")))
    w, h = horse["size"]
    k = 1.36 / h
    shape = [(-.74, .92), (-.38, .965), (0, .98), (.38, .965), (.74, .92), (.765, .60), (.76, .25), (.72, -.10), (.62, -.42), (.44, -.70), (.22, -.90), (0, -1.02)]
    half = smooth(shape[4:], 8, False)
    rim = [(x, .92 + .06 * (1 - (x / .74) ** 2)) for x in [-.74 + 1.48 * i / 24 for i in range(24)]] + half + [(-x, y) for x, y in half[::-1]][1:-1]
    part([rim], "chrome", 0, .10, .02)
    part([rim, inset(rim, .030)], "chrome", .09, .04, .012)
    field = inset(rim, .034)
    part([field], "yellow", .085, .022, .003)
    top = [p for p in field if p[1] > .80]
    left, right = min(x for x, _ in top), max(x for x, _ in top)
    line = lambda x: .92 + .06 * (1 - (x / .74) ** 2) - .040
    for i, mat in enumerate(("green", "white", "italian_red")):
        a, b = left + (right - left) * i / 3, left + (right - left) * (i + 1) / 3
        xs = [a + (b - a) * k / 10 for k in range(11)]
        part([[(x, line(x) - .115) for x in xs] + [(x, line(x)) for x in xs[::-1]]], mat, .10, .022, .003)
    part([[((x - w / 2) * k + .01, (h / 2 - y) * k + .07) for x, y in p] for p in horse["outlines"]], "black", .10, .045, .0025)
    letter("S", -.40, -.42, .27, "black", .10, .04, "timesbd")
    letter("F", .43, -.42, .27, "black", .10, .04, "timesbd")


def bmw():
    part([ring(1.0)], "chrome", 0, .10, .02)
    part([ring(1.0), ring(.948)], "chrome", .08, .07, .024)
    part([ring(.952), ring(.60)], "black", .08, .035, .003)
    part([ring(.625), ring(.575)], "chrome", .08, .065, .020)
    for i in range(4):
        part([[(0, 0)] + ring(.582, math.pi / 2 * i, math.pi / 2 * (i + 1), 60)], "blue" if i % 2 else "white", .08, .03, .002)
    for ch, a in (("B", 138), ("M", 90), ("W", 42)):
        t = math.radians(a)
        letter(ch, .785 * math.cos(t), .785 * math.sin(t), .225, "chrome", .10, .04, turn=t - math.pi / 2, wide=1.04)


def honda():
    w, h = 2.36, 1.94
    k = lambda pts: [(x * w, y * h) for x, y in pts]

    def frame(q, grow=0):
        c = k([(-.445 * q[0], -.5 * q[1]), (.445 * q[0], -.5 * q[1]), (.5 * q[0], .5 * q[1]), (-.5 * q[0], .5 * q[1])])
        out = []
        for i, r in enumerate([a * h * q[2] for a in (.24, .24, .20, .20)]):
            (ax, ay), (bx, by), (cx, cy) = c[i - 1], c[i], c[(i + 1) % 4]
            la, lc = math.hypot(ax - bx, ay - by), math.hypot(cx - bx, cy - by)
            p, s = (bx + (ax - bx) * r / la, by + (ay - by) * r / la), (bx + (cx - bx) * r / lc, by + (cy - by) * r / lc)
            for j in range(25):
                t = j / 24
                out.append(tuple((1 - t) ** 2 * p[a] + 2 * t * (1 - t) * (bx, by)[a] * .92 + 2 * t * (1 - t) * .08 * (p[a] + s[a]) / 2 + t * t * s[a] for a in (0, 1)))
        return out
    part([frame((1, 1, 1)), frame((.880, .862, .82))], "chrome", 0, .16, .050)
    top = smooth([(.285, .432), (.225, .215), (.170, .035), (.140, -.035), (.100, -.075), (.050, -.090), (0, -.093)], 8, False)
    low = smooth([(0, -.180), (.050, -.184), (.088, -.200), (.112, -.235), (.132, -.300), (.162, -.432)], 8, False)
    right = top[::-1] + [(.376, .432), (.330, 0), (.285, -.432)] + low[::-1]
    part([k(right[:-1] + [(-x, y) for x, y in right[::-1][:-1]])], "chrome", 0, .17, .036)


def light(at, size, power, colour=(1, 1, 1)):
    d = bpy.data.lights.new("Light", "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", *size, power, colour
    o = bpy.data.objects.new("Light", d)
    o.location = at
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def scene(samples, size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", samples, True
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    cam.data.sensor_width, cam.data.lens, cam.location = 36, 36 * 4.2 / 2.6, (0, 0, 4.25)
    sc.collection.objects.link(cam)
    sc.camera = cam
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    sc.world = w
    nodes, links = w.node_tree.nodes, w.node_tree.links
    if relief:
        nodes["Background"].inputs[0].default_value, nodes["Background"].inputs[1].default_value = (1, 1, 1, 1), .62
        light((-5, 6, 5), (2, 2), 330)
        part([[(-9, -9), (9, -9), (9, 9), (-9, 9)]], "clay", -.05, .05, .001)
    else:
        # A sky from dark to bright, so the polished edges have something to reflect
        nodes["Background"].inputs[1].default_value = 1
        co, grad, ramp, turn = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeTexGradient"), nodes.new("ShaderNodeValToRGB"), nodes.new("ShaderNodeMapping")
        turn.inputs["Rotation"].default_value = (0, 0, math.radians(-58))
        turn.inputs["Location"].default_value, turn.inputs["Scale"].default_value = (.5, .5, .5), (.5, .5, .5)
        for at, v in ((0, .05), (.34, .16), (.47, .62), (.53, .72), (.60, .34), (.80, .95), (1, 1.)):
            e = ramp.color_ramp.elements.new(at)
            e.color = (v, v, v * 1.02, 1)
        links.new(co.outputs["Generated"], turn.inputs["Vector"])
        links.new(turn.outputs["Vector"], grad.inputs["Vector"])
        links.new(grad.outputs["Color"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], nodes["Background"].inputs["Color"])
        light((-4, 5, 6), (3, 1.2), 420)
        light((5, -2, 6), (1, 4), 120)
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = "RGBA"
    return sc


def main():
    global relief
    a = sys.argv[sys.argv.index("--") + 1:]
    out, samples, size = os.path.abspath(a[0]), int((a + ["", ""])[1] or 128), int((a + ["", "", ""])[2] or 1400)
    for name in (a[3] if len(a) > 3 else "porsche,ferrari,bmw,honda").split(","):
        for relief in (False, True):
            sc = scene(samples, size)
            globals()[name]()
            sc.render.filepath = f"{out}/{name}{'-relevo' if relief else ''}.png"
            bpy.ops.render.render(write_still=True)


main()
