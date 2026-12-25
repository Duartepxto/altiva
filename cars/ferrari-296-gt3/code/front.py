"""Front end: air intake with its meshes, struts and duct covers, splitter, fences, dive planes, bonnet outlet, louvres on the wings."""
from body import BONNET_SMOOTH, LOUVRE
from parts import *  # noqa: F403
from kit import *  # noqa: F403

SPLIT_FRONT = ((0, .15, .30, .42, .49, .60, .70, .78, .86, .95, 1.02, 1.055, 1.075), (-1.178, -1.176, -1.160, -1.126, -1.092, -1.050, -1.002, -.955, -.892, -.808, -.742, -.690, -.560))
SPLIT_TOP = ((0, .20, .30, .40, .50, .60, .70, .78, .90, 1.075), (.196, .195, .188, .172, .152, .127, .104, .092, .088, .096))
JOINT = [(0, -1.066, .1865), (.25, -1.060, .1855), (.42, -1.012, .162), (.55, -.958, .134), (.65, -.912, .111), (.74, -.846, .0975), (.80, -.780, .0945), (.845, -.700, .0940), (.875, -.600, .0945), (.910, -.480, .0955), (.940, -.385, .0960)]
SILL = [(0, -1.032, .2060), (.25, -1.026, .2055), (.40, -.985, .1990), (.52, -.930, .1830), (.62, -.880, .1770), (.70, -.835, .1880), (.77, -.770, .2150), (.82, -.700, .2520), (.855, -.620, .2750), (.890, -.505, .3150), (.915, -.390, .3600)]


def face(y, d=0., z=.335):
    """The front of the car as seen from above, d behind the skin."""
    return on_front(y, z).x + d


def intake():
    from body import MOUTH
    half = rounded(MOUTH, [0, .1, .1, .1, .1, .06, .05, .03, .03, .05, .05, 0, 0, 0], 5)
    half = [p for p in resample(half, .012) if p[0] > .2145 and p[1] > .0005]
    half = [q for q in half if q[1] > .001 or q[0] > .3]
    edge = [on_front(y, z) for z, y in half]
    edge = [Vector((edge[0].x, 0, edge[0].z))] + edge
    # Rolled lip, then a black duct
    def row(d, up, k):
        return [Vector((p.x + d, p.y - (k if p.y > .7 else k * ease(p.y / .7)) * (1 if p.z < .36 else .6), p.z - up * (1 if p.y < .74 else max(0, (p.z - .24) / .1)))) for p in edge]
    v, f = skin([edge, row(.0015, .0030, .001), row(.007, .0065, .003), row(.020, .0080, .006)], False)
    both("mouth_lip", v, f, "paint", "Aero", 60)
    v, f = skin([row(.020, .0080, .006), row(.060, .0085, .012), row(.34, .010, .05)], False)
    both("mouth_duct", v, f, "inner", "Aero", 60)
    # Red sill that rises from the splitter to the meshes and runs on as the fairing ahead of the wheel
    top, low = [curve([(x, y, z) for y, x, z in q], 7) for q in (SILL, JOINT)]
    rows = []
    for a, b in zip(top, low):
        bow = Vector((.012, 0, -.004)) if a.y < .7 else Vector((.012, -.012, 0))
        rows.append([a + Vector((.030, -.010 * min(1, a.y / .3), -.004)), a + Vector((.004, 0, .0010)), a] + [a.lerp(b, t) + bow * math.sin(math.pi * t) for t in (.12, .3, .5, .7, .88)] + [b, b + Vector((.004, 0, -.02))])
    both("mouth_sill", *skin(rows, False), "paint", "Aero", 40)
    # Meshes: a wide one in the middle and a short one outside each strut
    def slope(z0, z1, d0, d1):
        return lambda y, t, h=0.: Vector((face(min(abs(y), .80), d0 + (d1 - d0) * (1 - t) + h), y, z0(y) + (z1(y) - z0(y)) * t))
    lo = lambda y: ramp(abs(y), (0, .25, .40, .52, .62), (.203, .2025, .196, .180, .174))
    hi = lambda y: ramp(abs(y), (0, .20, .33, .42, .50, .60), (.316, .318, .322, .333, .345, .356))
    m = slope(lo, hi, .034, .068)
    H = .115
    mz = lambda y, z, h=0.: m(y, z / H, h)
    honeycomb("grille_centre", [(-.360, 0), (.360, 0), (.360, H), (-.360, H)], mz, "mesh", "Aero", .0125, .0013, .005)
    for s, nm in SIDES:
        honeycomb(f"grille_side_{nm}", [(s * .384, 0), (s * .556, 0), (s * .546, H), (s * .384, H)], mz, "mesh", "Aero", .0125, .0013, .005)
        # Steel frame of each mesh
        for i, (a, b) in enumerate((((0, 0), (.358, 0)), ((0, H), (.358, H)), ((.386, 0), (.556, 0)), ((.386, H), (.546, H)))):
            pts = [mz(s * (a[0] + (b[0] - a[0]) * t), a[1], -.001) for t in np.linspace(0, 1, 16)]
            tube(f"grille_frame{i + 1}_{nm}", pts, (.0030, .0022), "chrome_satin", "Aero", 8)
    # Strut between them: a streamlined blade with a steel edge
    rows = []
    for t in np.linspace(-.12, 1.14, 12):
        y = .371 - .004 * t
        c = mz(y, H * t)
        prof = [(-.026, 0), (-.0245, .004), (-.018, .0075), (0, .0112), (.030, .0128), (.070, .0100), (.110, .003)]
        prof = prof + [(a, -b) for a, b in prof[::-1][:-1]]
        rows.append([c + Vector((a, b, 0)) for a, b in prof])
    both("mouth_strut", *skin(rows, True, True), "black_satin", "Aero", 40)
    both("mouth_strut_edge", *skin([[mz(.371 - .004 * t, H * t) + Vector((a, b, 0)) for a, b in ((-.0265, -.003), (-.0285, 0), (-.0265, .003))] for t in np.linspace(-.1, 1.12, 10)], False), "chrome_satin", "Aero", 60)
    # Side duct: black surround, cover plate with screws, thin wall on the inner side
    lay = lambda y, z, h=0.: Vector((face(min(y, .80), .046 - h, min(max(z, .30), .345)) + max(0, .26 - z) * .28, y, z))
    around = rounded([(.553, .365), (.800, .365), (.800, .212), (.725, .180), (.553, .158)], .01, 3)
    cover = rounded([(.577, .3385), (.716, .3480), (.742, .3300), (.727, .252), (.700, .2160), (.602, .1965), (.581, .2060)], [.014, .012, .012, .02, .014, .014, .012], 6)
    pair_sheet("duct_surround", around, [], lay, "carbon_dark", "Aero", .015)
    plate("duct_cover", cover, lambda a, b, h: lay(a, b, .0035 + h), .0030, "bodyblack", "Aero", .0008, .012, True)
    for i, (y, z) in enumerate(((.588, .328), (.724, .331), (.606, .2075), (.700, .2275))):
        for s, nm in SIDES:
            screw(f"duct_screw{i + 1}_{nm}", side_of(lay(y, z, .0068), s), (-1, 0, 0), .0042, "bolt_black")
    both("duct_wall", *skin([[Vector((face(.55, d, .33) , y0 + dy, z)) for z, y0 in ((.150, .566), (.25, .560), (.350, .552))] for d, dy in ((.40, -.03), (.046, -.0022), (.028, -.0016), (.0262, 0), (.028, .0016), (.050, .0022))], False), "black_satin", "Aero", 40)
    # What the meshes let you see: the slanted radiator
    v, f = [], []
    for z in np.arange(.150, .366, .0050):
        n = len(v)
        x = -.800 + (z - .15) * .35
        v += [(x, -.555, z), (x, .555, z), (x + .012, .555, z + .0012), (x + .012, -.555, z + .0012)]
        f += [(n, n + 1, n + 2, n + 3)]
    add("radiator_fins", v, f, "alu_dark", "Aero")
    v, f = [], []
    for y in np.arange(-.55, .556, .011):
        n = len(v)
        v += [(-.8015, y - .0011, .15), (-.8015, y + .0011, .15), (-.8015 + .0756, y + .0011, .366), (-.8015 + .0756, y - .0011, .366)]
        f += [(n, n + 1, n + 2, n + 3)]
    add("radiator_tubes", v, f, "alu_dark", "Aero")
    slab("radiator_back", [(-.78, .13), (-.70, .375), (-.69, .375), (-.77, .13)], "y", -.60, .60, "black", "Aero", 0)


def splitter():
    ys = np.unique(np.r_[np.linspace(0, 1.03, 42), 1.045, 1.06, 1.0695, 1.075])
    joint = np.array(JOINT)
    rows, lips = [], []
    for y in ys:
        xf, zt = glide(y, *SPLIT_FRONT), glide(y, *SPLIT_TOP)
        xj = float(np.interp(y, joint[:, 0], joint[:, 1])) if y < .94 else -.385
        xj = max(xj, xf + .045)
        zj = float(np.interp(y, joint[:, 0], joint[:, 2])) if y < .94 else ramp(y, (.94, 1.075), (.096, .100))
        zj = zt + (zj - zt) * 1
        t = .046 - .016 * ease((y - .72) / .3)  # lip depth
        zb = zt - t
        top = [(xf + .012, zt - .0055), (xf + .020, zt - .0068)] + [(xf + .02 + (xj - xf - .02) * k, (zt - .0068) + (zj - zt + .0068) * ease(k)) for k in (.3, .65, 1)]
        back = max(xj + .02, -.32 if y < 1.02 else -.30)
        flat = [(xj + (back - xj) * .5, zj), (back, zj), (back, zj - .016)]
        under = [(xf + (back - xf) * k, min(zj - .016, zb + (.074 - zb) * ease(k * 1.6))) for k in (.7, .4, .12)]
        rows.append([Vector((x, y, z)) for x, z in top + flat + under + [(xf + .012, zb)]])
        # Rolled lip along the front edge
        lips.append([Vector((xf + a, y, zt - t / 2 + b * t / 2)) for a, b in ((.030, -.80), (.018, -1), (.007, -.88), (.0008, -.55), (0, 0), (.0010, .55), (.0062, .90), (.0115, 1), (.0165, .92), (.020, .60))])
    both("splitter", *skin(rows, True), "carbon", "Aero", 40)
    both("splitter_lip", *skin(lips, False), "carbon", "Aero", 60)
    end = rows[-1]
    both("splitter_end", end, [tuple(range(len(end)))], "carbon", "Aero")
    # Screws and the shut line of the bolt-on outer ends
    for i, (x, y) in enumerate(((-1.10, 0), (-1.085, .24), (-1.02, .50), (-.945, .685), (-.86, .80))):
        for s, nm in SIDES if y else ((1, "C"),):
            xf, zt = glide(y, *SPLIT_FRONT), glide(y, *SPLIT_TOP)
            screw(f"splitter_screw{i + 1}_{nm}", (max(x, xf + .035), s * y, zt - .0060), (-.12, 0, 1), .0055)
    # Fence on top and guard on the outside
    def wall(name, path, z0, z1, t, mat):
        path = curve([Vector((*p, 0)) for p in path], 6)
        cum = np.r_[0, np.cumsum([(b - a).length for a, b in zip(path, path[1:])])]
        out = []
        for i, (p, c) in enumerate(zip(path, cum)):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            n = Vector((-d.y, d.x, 0)) * t / 2
            lo_, hi_ = z0(c / cum[-1]), z1(c / cum[-1])
            out.append([Vector((*(p + n * k).xy, z)) for k, z in ((-1, lo_), (-1, hi_ - .001), (-.6, hi_), (.6, hi_), (1, hi_ - .001), (1, lo_))])
        both(name, *skin(out, True, True), mat, "Aero", 40)
    corner = lambda t: .088 + .076 * min(1, ease(t / .055 + .25)) * (.90 + .10 * t)
    wall("splitter_fence", [(-.800, .944), (-.755, .982), (-.700, 1.018), (-.640, 1.042), (-.560, 1.056), (-.460, 1.060)], lambda t: .086, corner, .0034, "carbon_matt")
    wall("splitter_guard", [(-.650, 1.0660), (-.560, 1.0775), (-.430, 1.0795), (-.285, 1.0800)], lambda t: .050 + .018 * ease((t - .55) / .45), lambda t: .098 + .034 * ease((t - .30) / .5), .0034, "bodyblack")
    for i, x in enumerate((-.60, -.45, -.32)):
        for s, nm in SIDES:
            screw(f"guard_screw{i + 1}_{nm}", (x, s * ramp(x, (-.60, -.45, -.32), (1.0755, 1.0815, 1.0818)), .088), (0, s, 0), .0048, "bolt_black")


def dive_planes():
    skin_y = lambda x, z: Vector((x, side_y(x, z), z))
    def plane(name, outer, root, n_flange, screws_at):
        outer, root = curve([Vector(p) for p in outer], 6), curve([skin_y(*p) for p in root], 6)
        k = 7
        t = .0032
        up = [[a.lerp(b, i / k) - Vector((0, 0, .0035 * math.sin(math.pi * i / k))) for i in range(k + 1)] for a, b in zip(root, outer)]
        under = [[p - Vector((0, 0, t)) for p in r] for r in up]
        lip = [r[-1] + (r[-1] - r[-2]).normalized() * .0012 - Vector((0, 0, t / 2)) for r in up]
        rows = [r + [e] + q[::-1] for r, e, q in zip(up, lip, under)]
        o = both(name, *skin(rows, True, True), "carbon", "Aero", 40)
        for q in o:
            co = [v.co.copy() for v in q.data.vertices]
            uv_set(q, lambda i: (co[i].x / .0145, abs(co[i].y) / .0145))
        # Flange that lies against the bodywork
        rows = []
        for i, p in enumerate(root):
            e = ease(min(i, len(root) - 1 - i) / 2.5 + .25)
            h = n_flange * e
            q = lift(p + Vector((0, 0, h)), 0)
            rows.append([lift(p, .0002), lift(p, .0028), lift(p.lerp(q, .9), .0028), lift(q, .0022), lift(q, .0002)])
        both(f"{name}_flange", *skin(rows, False), "bodyblack", "Aero", 50)
        for j, i in enumerate(screws_at):
            p = root[int(i * (len(root) - 1))]
            q = lift(p + Vector((0, 0, n_flange * .55)), .0028)
            for s, nm in SIDES:
                screw(f"{name}_screw{j + 1}_{nm}", side_of(q, s), side_of(lift(p + Vector((0, 0, n_flange * .55)), .02) - q, s), .0055)
    plane("dive_plane_upper", [(-.527, 1.026, .456), (-.600, 1.023, .420), (-.667, 1.003, .385), (-.725, .962, .359), (-.782, .905, .342)],
          [(-.545, .474), (-.612, .437), (-.676, .404), (-.735, .380), (-.795, .363)], .030, (.07, .93))
    plane("dive_plane_lower", [(-.373, 1.032, .392), (-.433, 1.036, .327), (-.520, 1.031, .270), (-.605, 1.015, .246), (-.690, .975, .236), (-.775, .902, .229), (-.862, .800, .223)],
          [(-.392, .420), (-.452, .352), (-.535, .302), (-.622, .280), (-.712, .270), (-.800, .264), (-.878, .258)], .026, (.04, .5, .95))
    # Lower edge of the bodywork: closes the space between the skin and the fairing behind the dive plane
    xs = np.linspace(-.93, -.372, 34)
    z = lambda x: ramp(x, (-1.2, -.85, -.64, -.52, -.43, -.372), (.2435, .2435, .2505, .2705, .3255, .391))
    rows = []
    s_ = np.array(SILL)
    for x in xs:
        o = Vector((x, side_y(x, z(x)), z(x)))
        yi = float(np.interp(x, s_[:, 1], s_[:, 0]))
        rows.append([o, o + Vector((0, -.004, .003)), o + Vector((0, -.012, .010)), Vector((x, min(yi - .03, o.y - .02), z(x) + .02))])
    both("corner_floor", *skin(rows, False), "bodyblack", "Aero", 50)


def outlet():
    """Radiator outlet in the bonnet: a deep well, a floating blade across it and a raised hood behind with a small rear-facing scoop."""
    top = lambda x, y, h=0.: on_top(x, y) + Vector((0, 0, h))
    rim = resample(sym(rounded([(-.662, 0), (-.662, .300), (-.395, .327), (-.395, 0)], [0, .008, .004, 0], 4)), .02)
    edge = [top(*p) for p in rim]
    down = lambda q, d, k=1., dx=0.: [Vector((-.53 + (p.x + .53) * k + dx, p.y * k, p.z - d)) for p in q]
    loft("bonnet_well_lip", [edge, down(edge, .0020, .998), down(edge, .010, .992)], "paint", "Aero", True, angle=60)
    loft("bonnet_well", [down(edge, .010, .992), down(edge, .060, .985, .01), down(edge, .150, .95, .03)], "inner", "Aero", True, angle=60)
    poly = [(-.54 + (x + .53) * .95 + .02, y * .95) for x, y in rim]
    honeycomb("bonnet_well_mesh", poly, lambda x, y, d=0.: Vector((x, y, ramp(x, (-.66, -.40), (.545, .590)) - d)), "mesh_black", "Aero", .012, .0016, .006)
    sheet("bonnet_well_floor", poly, [], lambda x, y: Vector((x, y, ramp(x, (-.66, -.40), (.505, .55)))), "black", "Aero", .05)
    # Floating blade, with its ends turned up to the edge of the opening
    rows = []
    for y in np.linspace(-1, 1, 49):
        w = abs(y)
        yy = y * .3165
        tip = ease((w - .86) / .14)
        x0, x1 = -.566 + .022 * tip, -.432 + .010 * tip
        prof = []
        for a, h in ((0, 0), (.02, .0032), (.08, .0062), (.25, .0100), (.5, .0108), (.75, .0080), (.95, .0030), (1, 0), (.9, -.0022), (.6, -.0010), (.3, -.0030), (.08, -.0050), (.01, -.0028)):
            x = x0 + (x1 - x0) * a
            z = top(-.50, yy).z + (x + .50) * .50 + .004 + h * (1 - .5 * tip) - .010 * tip * (1 - a)
            prof.append(Vector((x, yy, z)))
        rows.append(prof)
    loft("bonnet_blade", rows, "paint", "Aero", True, True, 40)
    # Raised hood
    n, m = 40, 60
    xs, ys = np.linspace(-.425, -.100, n), np.linspace(-1, 1, m)
    wide = lambda x: ramp(x, (-.425, -.30, -.10), (.322, .331, .345))
    rise = lambda x: .030 * (1 - ease((x + .425) / .30)) + .0006
    scoop = rounded([(-.352, -.128), (-.352, .128), (-.226, .142), (-.226, -.142)], .012, 5)
    hood = lambda x, y, h=0.: top(x, y, rise(x) * (1 - .35 * abs(y / .33) ** 3) + h)
    outline = [(x, -wide(x)) for x in xs[::3]] + [(xs[-1], y) for y in np.linspace(-.345, .345, 24)] + [(x, wide(x)) for x in xs[::-3]] + [(xs[0], y) for y in np.linspace(.322, -.322, 22)]
    outline = [p for i, p in enumerate(outline) if i == 0 or math.dist(p, outline[i - 1]) > 1e-4]
    sheet("bonnet_hood", outline, [scoop], hood, "paint", "Aero", .014)
    skirt = [(x, wide(x)) for x in xs]
    both("bonnet_hood_side", *skin([[hood(x, y), hood(x, y, -.0010) + Vector((0, .0004, 0)), top(x, y, -.004)] for x, y in skirt], False), "paint", "Aero", 60)
    loft("bonnet_hood_lip", [[hood(xs[0], y) + Vector((a, 0, b)) for a, b in ((0, 0), (-.0020, -.0014), (-.0022, -.0032), (.004, -.0050), (.05, -.0075))] for y in np.linspace(-.322, .322, 40)], "paint", "Aero", angle=60)
    # Scoop: deep under its front edge, the floor climbs back to the surface
    line = resample(scoop, .008)
    ramp_ = lambda x: .036 * (1 - ((x + .352) / .126)) ** 1.0
    loft("bonnet_scoop_wall", [[hood(*p) for p in line], [hood(*p, -.0012) for p in outset(line, -.0006)], [hood(p[0], p[1], -max(.0014, ramp_(p[0]))) for p in outset(line, -.0016)]], "paint", "Aero", True, angle=50)
    sheet("bonnet_scoop_floor", [(x, y) for x, y in outset(line, -.0016) if x > -.325], [], lambda x, y: hood(x, y, -max(.0014, ramp_(x))), "paint", "Aero", .012)
    sheet("bonnet_scoop_hole", [(-.3505, -.125), (-.3505, .125), (-.322, .127), (-.322, -.127)], [], lambda x, y: hood(x, y, -.036), "black", "Aero", .02)
    seam("bonnet_panel_seam", [top(x, y) for x, y in ((-.662, .300), (-.72, .297), (-.775, .290))], w=.0016)
    seam("bonnet_panel_front", [top(x, y) for x, y in ((-.775, .290), (-.790, .272), (-.792, .14), (-.793, 0))], w=.0016)


def louvres():
    """Four scoops over each front wheel, seen from the front as a staircase of domed blades that open to the rear."""
    top = lambda x, y, h=0.: on_top(x, y) + Vector((0, 0, h))
    # Carbon tray around the slots
    rim = resample(rounded(LOUVRE, .022, 6), .012)
    ring_ = lambda g, d: [top(*q) - Vector((0, 0, d)) for q in outset(rim, g)]
    both("louvre_gap", *skin([ring_(0, 0), ring_(-.0004, .004), ring_(-.0012, .006)]), "black", "Aero", 60)
    # Rear edges and their heights, solved between two photographs
    for i, (x0, x1, level) in enumerate(((-.282, -.170, .7560), (-.184, -.074, .7690), (-.090, .027, .7780), (.012, .138, .7720))):
        rows = []
        for t in np.linspace(0, 1, 17):
            y1 = .9950 if i else .958 + .037 * ease(min(1, t * 1.8))
            y0 = .8640 if i else .8900 - .026 * ease(min(1, t * 1.8))
            sec = []
            corner = .016
            path = [(y0 + (y1 - corner - y0) * a, 1.) for a in np.linspace(0, 1, 15) ** .9]
            path += [(y1 - corner + corner * math.sin(q), 1 - (1 - math.cos(q)) * .32) for q in np.linspace(0, math.pi / 2, 7)[1:]] + [(y1 + .0005, .34), (y1 + .0010, 0)]
            for y, k in path:
                a = (y - y0) / (y1 - y0)
                x = x0 + (x1 + .020 * max(0, 1 - a) ** 1.5 - x0) * t
                b = min(top(x, min(max(y, .866), .996)).z, .80)
                high = level - .0050 * a + .0030 * math.sin(math.pi * min(1, a))
                grow = ease(t) ** .85
                sec.append(Vector((x, y, b - .0015 * (1 - k) + max(.0012 * t, high - b) * grow * k)))
            rows.append(sec)
        lip = [p + Vector((.0012, 0, -.0014)) for p in rows[-1]]
        inner = [[p - Vector((0, .0022 * (1 if j > 16 else 0), .0030)) for j, p in enumerate(r)] for r in rows[::-1]]
        both(f"louvre{i + 1}", *skin(rows + [lip] + inner, False), "paint", "Aero", 50)
    both("louvre_well", *skin([[Vector((p.x, p.y, p.z - d)) for p in [top(*q) for q in outset(rim, -.002)]] for d in (.004, .030)]), "inner", "Aero", 50)


def nose():
    # Faint removable panels, badge, tow hook
    f = lambda y, x: on_top(x, y)
    for i, pts in enumerate(([(-1.012, .235), (-1.010, .115), (-1.022, .103), (-1.090, .100)], [(-1.012, .235), (-1.022, .246), (-1.075, .252)])):
        seam(f"nose_panel{i + 1}", [on_top(x, y) for x, y in pts], w=.0011)
    del f
    screws("nose_screw", [on_top(x, y) for x, y in ((-1.030, .122), (-1.030, .222), (-1.075, .17))], .0034, "bolt_black")
    from lamps import badge
    badge()
    # Red tow loop in a slot under the bonnet edge, on the car's left
    lay = lambda u, v, d=0.: lift(on_top(-.925 + .10 * (u) ** 2 * 6 + v, -.420 - u), -d)
    slot = [(u, .0085 * w) for u, w in ((-.075, -.55), (-.06, -1), (0, -1), (.06, -1), (.075, -.55), (.075, .55), (.06, 1), (0, 1), (-.06, 1), (-.075, .55))]
    slot = smooth_poly(slot, 4)
    sheet("tow_front_slot", slot, [], lambda u, v: lay(u, v, -.0009), "black", "Aero", .005)
    loft("tow_front_rim", [[lay(*p, -h) for p in outset(resample(slot, .006), g)] for g, h in ((.0022, .0001), (.0012, .0012), (0, .0014), (-.0008, .0008))], "paint", "Aero", True, angle=60)
    path = [lay(u, .0005, -.0014 - .0012 * math.sin((u + .004) / .062 * math.pi)) for u in np.linspace(-.004, .058, 20)]
    tube("tow_front", path, (.0062, .0010), "belt_red", "Aero", 12)
    # Oval bonnet latches with six screws
    for s, nm in SIDES:
        c, d = Vector((-.815, .405)), Vector((.95, -.18)).normalized()
        n = Vector((-d.y, d.x))
        lay2 = lambda a, b, h=0.: side_of(lift(on_top(*(c + d * a + n * b)), h), s)
        oval = [(.0235 * (1 if math.cos(t) > 0 else -1) + .0245 * math.cos(t), (.0290 + .004 * math.cos(t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
        inner = [(a * .70, b * .56) for a, b in oval]
        plate(f"bonnet_latch_{nm}", oval, lambda a, b, h: lay2(a, b, h + .0002), .0022, "black_satin", "Hardware", .0006, .008, holes=[outset(resample(inner, .008), .0006)])
        plate(f"bonnet_latch_tab_{nm}", inner, lambda a, b, h: lay2(a, b, h + .0002), .0016, "black_satin", "Hardware", .0005, .008)
        for i, t in enumerate(np.radians((30, 90, 150, 210, 270, 330))):
            a, b = .0235 * (1 if math.cos(t) > 0 else -1) * (abs(math.cos(t)) > .1) + .0190 * math.cos(t), .0232 * math.sin(t)
            screw(f"bonnet_latch_screw{i + 1}_{nm}", lay2(a, b, .0020), lay2(a, b, .02) - lay2(a, b, 0), .0026)
        # Quick-release catch of the wing panel, in its own pocket
        c2 = Vector((-.408, .882))
        d2 = Vector((.985, .17)).normalized()
        n2 = Vector((-d2.y, d2.x))
        lay3 = lambda a, b, h=0.: side_of(lift(on_top(*(c2 + d2 * a + n2 * b)), h), s)
        rect = rounded([(-.056, -.0165), (.056, -.0165), (.056, .0165), (-.056, .0165)], .005, 4)
        pocket(f"wing_latch_{nm}", rect, lay3)


def pocket(name, rect, lay, mat="black_satin"):
    """Rubber latch of a race panel: a dark pocket holding a steel lever with a slotted plate."""
    line = resample(rect, .006)
    loft(f"{name}_rim", [[lay(*p, h) for p in (outset(line, g) if g else line)] for g, h in ((.0016, .0002), (.0006, .0016), (-.0008, .0014), (-.0014, .0004))], mat, "Hardware", True, angle=60)
    add(f"{name}_floor", [tuple(lay(*p, .0003)) for p in line], [tuple(range(len(line)))], "black", "Hardware")
    w, h = np.ptp(np.array(rect), 0) / 2
    box = lambda nm, a0, a1, b0, b1, z0, z1, m: loft(f"{name}_{nm}", [[lay(*p, z) for p in rounded([(a0 + g, b0 + g), (a1 - g, b0 + g), (a1 - g, b1 - g), (a0 + g, b1 - g)], min(.0018, (b1 - b0) / 4), 3)] for g, z in ((0, z0), (0, z1 - .0005), (.0005, z1))] , m, "Hardware", True, True, 40)
    box("lever", -w * .86, w * .30, -h * .56, h * .56, .0004, .0034, "chrome_satin")
    box("hook", w * .34, w * .86, -h * .40, h * .40, .0004, .0042, "steel")
    for i, a in enumerate((-.70, -.50, -.30, -.10)):
        box(f"slot{i + 1}", w * a, w * (a + .09), -h * .34, h * .34, .0034, .0037, "black")
    v = [lay(a * w, b * h, .0040) for a, b in ((-.02, -.16), (.14, -.16), (.14, -.34), (.27, 0), (.14, .34), (.14, .16), (-.02, .16))]
    add(f"{name}_arrow", [tuple(p) for p in v], [tuple(range(7))], "mark_red", "Hardware")


def build(shells):
    shells[0].use()
    # Edge of the lamp-side bonnet opening is closed by the bonnet itself; here come the parts in and around the nose
    intake()
    splitter()
    dive_planes()
    outlet()
    nose()
    shells[1].use()
    louvres()
