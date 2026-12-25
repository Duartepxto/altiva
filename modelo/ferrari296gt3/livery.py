"""Paint scheme of the 2022 presentation car: black tail with stepped stripes, white smile, combs on the bonnet, tricolour sills."""
import body
from kit import *  # noqa: F403
from lamps import HORSE
from parts import *  # noqa: F403

H = .0006
SIDE = Slant((0, .94, .34))


# Stripes on the haunch: (x, angle round the axis y = z = .45) of the lower edge at the tip, the middle of the thin line, the step and along the bar.
# Traced in two photographs.
STRIPES = [
    [(2.453, 1.1496), (2.591, 1.1503), (2.722, 1.1574), (2.827, 1.1801), (2.933, 1.2039), (3.041, 1.2113)],
    [(2.442, 1.0799), (2.579, 1.09), (2.706, 1.1087), (2.822, 1.1284), (2.938, 1.1521), (3.058, 1.1564)],
    [(2.437, 1.034), (2.567, 1.0453), (2.689, 1.0636), (2.817, 1.0798), (2.944, 1.1026), (3.074, 1.1044)],
    [(2.419, 0.996), (2.55, 1.0064), (2.672, 1.0226), (2.813, 1.0346), (2.949, 1.0559), (3.091, 1.0546)],
    [(2.404, 0.9647), (2.532, 0.9728), (2.653, 0.9848), (2.795, 0.9913), (2.928, 1.0086), (3.063, 1.0143)],
    [(2.389, 0.9387), (2.515, 0.943), (2.634, 0.9501), (2.774, 0.952), (2.905, 0.9644), (3.031, 0.9745)],
    [(2.363, 0.905), (2.492, 0.9102), (2.614, 0.9177), (2.752, 0.9161), (2.881, 0.9242), (3.0, 0.9351)],
    [(2.339, 0.852), (2.47, 0.8685), (2.593, 0.8875), (2.734, 0.8835), (2.864, 0.8883), (2.983, 0.8978)],
    [(2.31, 0.8002), (2.436, 0.8134), (2.556, 0.828), (2.708, 0.8217), (2.847, 0.8223), (2.97, 0.8279)],
    [(2.298, 0.7359), (2.425, 0.7443), (2.546, 0.7532), (2.695, 0.7475), (2.833, 0.7455), (2.955, 0.7461)],
    [(2.281, 0.6868), (2.404, 0.6913), (2.522, 0.696), (2.672, 0.6912), (2.812, 0.6878), (2.936, 0.6859)],
    [(2.249, 0.6347), (2.374, 0.6391), (2.494, 0.6434), (2.642, 0.6396), (2.783, 0.636), (2.908, 0.6326)],
    [(2.226, 0.5852), (2.337, 0.5849), (2.444, 0.5846), (2.595, 0.582), (2.74, 0.5789), (2.869, 0.5752)],
    [(2.204, 0.5376), (2.329, 0.5495), (2.453, 0.5627), (2.492, 0.5672), (2.531, 0.5721), (2.57, 0.5772), (2.609, 0.5824), (2.649, 0.5883), (2.688, 0.595), (2.728, 0.6029), (2.768, 0.613), (2.809, 0.6252), (2.85, 0.6408), (2.893, 0.6637)],
    [(2.168, 0.4817), (2.293, 0.4938), (2.418, 0.5069), (2.456, 0.5112), (2.495, 0.5157), (2.534, 0.5203), (2.573, 0.5251), (2.612, 0.5301), (2.651, 0.5353), (2.69, 0.5411), (2.729, 0.5479), (2.769, 0.5555), (2.809, 0.5642), (2.849, 0.5741), (2.89, 0.5862)],
    [(2.133, 0.4285), (2.258, 0.44), (2.383, 0.4522), (2.422, 0.4562), (2.461, 0.4602), (2.499, 0.4643), (2.538, 0.4686), (2.577, 0.4729), (2.616, 0.4773), (2.655, 0.4821), (2.694, 0.4873), (2.733, 0.4931), (2.772, 0.4995), (2.812, 0.5066), (2.851, 0.5144), (2.891, 0.5232)],
    [(2.1, 0.372), (2.223, 0.3835), (2.345, 0.3952), (2.384, 0.399), (2.422, 0.4029), (2.461, 0.4068), (2.5, 0.4109), (2.539, 0.4149), (2.577, 0.419), (2.616, 0.4233)],
    [(2.063, 0.3161), (2.186, 0.3286), (2.308, 0.3409), (2.347, 0.3449), (2.385, 0.3489), (2.424, 0.353), (2.463, 0.3571), (2.501, 0.3612)],
    [(2.035, 0.2513), (2.154, 0.2651), (2.272, 0.2785), (2.311, 0.2829), (2.35, 0.2873), (2.388, 0.2917), (2.427, 0.2961), (2.466, 0.3006)],
    [(2.0, 0.1868), (2.121, 0.2016), (2.241, 0.216), (2.28, 0.2205), (2.319, 0.2251), (2.357, 0.2297), (2.396, 0.2343), (2.435, 0.2389)],
    [(1.967, 0.1203), (2.088, 0.136), (2.208, 0.1514), (2.247, 0.1563), (2.285, 0.1612), (2.324, 0.1661), (2.362, 0.1709), (2.401, 0.1757)],
    [(1.934, 0.0521), (2.055, 0.07), (2.176, 0.0874), (2.214, 0.093), (2.253, 0.0985), (2.292, 0.1039), (2.33, 0.1094), (2.369, 0.1148)],
    [(1.903, -0.0183), (2.023, 0.0009), (2.143, 0.0198), (2.182, 0.0258), (2.221, 0.0317), (2.259, 0.0377), (2.298, 0.0436), (2.337, 0.0494)],
    [(1.871, -0.0867), (1.992, -0.0678), (2.112, -0.0488), (2.151, -0.0427), (2.19, -0.0368), (2.228, -0.0308), (2.267, -0.0249), (2.306, -0.019), (2.344, -0.0132)],
    [(1.839, -0.1563), (1.96, -0.1371), (2.082, -0.1177), (2.121, -0.1115), (2.16, -0.1054), (2.198, -0.0994), (2.237, -0.0933), (2.276, -0.0873), (2.314, -0.0813)],
    [(1.807, -0.2255), (1.929, -0.2062), (2.051, -0.1865), (2.09, -0.1803)],
    [(1.775, -0.2939), (1.898, -0.2745), (2.02, -0.2549), (2.059, -0.2487)],
]


def side_poly(name, pts, mat, h=H, step=.02):
    return pair_sheet(name, pts, [], lambda a, b: SIDE.at(a, b, h), mat, "Livery", step)


def haunch():
    """Rows of stripes: a thick black bar that ends in a slant, and a thin line that runs on."""
    cy, cz = .45, .45

    def at(x, a, h=H):
        d = Vector((0, math.cos(a), math.sin(a)))
        p = surf(Vector((x, cy, cz)) + d * 2, -d)
        return lift(p, h)
    arch = [*body.bow(body.ARCH_R[:-1]), (3.2, -.3), (2.298, -.3)]

    def stop(p, x0, x1):
        """Where a bar meets the edge of the wheel arch; x1 if it never does."""
        for x in np.arange(x0, x1 + .05, .002):
            q = p(x)
            if inside(arch, np.array([(q.x, q.z)]))[0]:
                return x - .0035
        return x1
    line = lambda r, x: float(np.interp(x, [q[0] for q in r], [q[1] for q in r]))
    for i, r in enumerate(STRIPES):
        xq, xe = r[2][0], r[-1][0]
        above = STRIPES[i - 1] if i else None
        gap = (line(above, xq + .06) - line(r, xq + .06)) if above else .045
        rad = (at(xq, r[2][1]) - Vector((xq, cy, cz))).length
        w = min(gap, .040 / rad) * .54
        n = max(3, int((xe - xq) / .025))
        ks = np.linspace(0, 1, 5)
        ends = [stop(lambda x, k=k: at(x, line(r, x) + w * k), xq + .02, xe) for k in ks]
        rows = [[at((a := xq + .017 * k) + (e - a) * j / (n - 1), line(r, a + (e - a) * j / (n - 1)) + w * k) for k, e in zip(ks, ends)] for j in range(n)]
        both(f"stripe_wide{i + 1}", *skin(rows, False), "decal", "Livery")
        t = .0040 / rad
        xs = np.linspace(r[0][0], xq + .001, max(3, int((xq - r[0][0]) / .025)))
        both(f"stripe_thin{i + 1}", *skin([[at(x, line(r, x) + t * k) for k in (0, .5, 1)] for x in xs], False), "decal", "Livery")
    # Name on the haunch: white strokes with a red line inside them
    for s, nm in SIDES:
        # The word starts at the rear on the right-hand side and at the front on the left
        for tag, word, a, b, tall, wide, wt in (("a", "296", (2.862, .7600), (2.492, .7580), .0560, .0900, .0175), ("b", "GT3", (2.478, .7560), (2.225, .7410), .0440, .0660, .0135)):
            p, q = Vector((*a, 0)), Vector((*b, 0))
            if s < 0:
                swap_ = {"a": ((2.250, .7640), (2.590, .7680)), "b": ((2.615, .7700), (2.850, .7740))}[tag]
                p, q = Vector((*swap_[0], 0)), Vector((*swap_[1], 0))
            m, d = (p + q) / 2, (q - p).normalized()

            def lay(u, v, h=0., m=m, d=d, s=s):
                x, z = m.x + d.x * u, m.y + d.y * u
                f = SIDE.uv((x, .99, z))
                return side_of(SIDE.at(f[0], f[1] + v * .985, H + .0008 + h), s)
            total = 3 * wide + 2 * .16 * wide
            k_ = (q - p).length / (total + wt)
            lettering(f"side_name_{tag}_{nm}", word, lay, tall, wide * k_, wt, "white", "Livery", .16, .30, .10)
            lettering(f"side_name_line_{tag}_{nm}", word, lambda u, v, lay=lay: lay(u, v, .0005), tall, wide * k_, .0022, "red_vinyl", "Livery", .16, .30, .10)


def front():
    f = lambda y, z, h=H: on_front(y, z, h)
    top = [(.0, .3855), (.20, .3865), (.35, .3905), (.42, .3960), (.470, .4040), (.541, .5000), (.560, .4850), (.585, .4845), (.632, .4865), (.655, .4920), (.678, .4880), (.6950, .4560)]
    low = [(.671, .4260), (.625, .4150), (.581, .4040), (.500, .3880), (.42, .3840), (.35, .3800), (.20, .3765), (.0, .3755)]
    poly = top + low
    pair_sheet("smile", poly, [], lambda y, z: f(max(y, 0), z, H + .0004), "white", "Livery", .006)
    # Combs: parallel to the car, their tips along a curve, their ends at the windscreen
    tip = lambda y: ramp(y, (.326, .374, .450, .531, .597, .671, .737, .813, .860), (-.473, -.461, -.447, -.405, -.352, -.267, -.181, -.070, -.010))
    base = lambda y: ramp(y, (.326, .365, .505, .614, .680, .734, .775, .82, .860), (-.0830, -.0760, -.0330, .1150 * .3, .100, .150, .205, .180, .120))
    for i, y in enumerate(np.arange(.332, .852, .0310)):
        x0, x1 = tip(y), base(y) + .016
        w = .0205
        if x1 - x0 < .03:
            continue
        xs = np.linspace(x0, x1, max(4, int((x1 - x0) / .02)))
        a = [(x, y - w / 2 + (.0) * x) for x in xs]
        b = [(x + (.016 if j == len(xs) - 1 else 0), y + w / 2) for j, x in enumerate(xs[::-1])]
        step = min(.050, (x1 - x0) * .4)  # towards the glass each bar grows a step wider, leaving a thin red line
        b = [(x1, y + w / 2 + .0070), (x1 - step, y + w / 2 + .0070), (x1 - step - .004, y + w / 2)] + [p for p in b if p[0] < x1 - step - .012]
        pair_sheet(f"comb{i + 1}", a + b, [], lambda p, q: on_top(p, q, H), "decal", "Livery", .02)


def wing_tops():
    for i, y in enumerate(np.arange(.765, .980, .0290)):
        x0 = .145 if y < .985 else .150
        x0 = max(x0, float(np.interp(y, (.74, .77, .80, .84), (.262, .232, .216, .172))))
        xs = np.linspace(x0, .489, 16)
        poly = [(x, y - .0102) for x in xs] + [(x, y + .0102) for x in xs[::-1]]
        pair_sheet(f"wing_stripe{i + 1}", poly, [], lambda p, q: on_top(p, q, H), "decal", "Livery", .02)


def shield():
    """Yellow shield with the horse on the blade behind each front wheel."""
    w, h = .0610, .0900
    half = [(0, .5), (.30, .485), (.5, .46), (.5, .15), (.47, -.08), (.38, -.28), (.22, -.42), (0, -.5)]
    out = [(x * w, y * h) for x, y in half] + [(-x * w, y * h) for x, y in half[::-1][1:-1]]
    out = rounded(out, .002, 3)
    for s, nm in SIDES:
        lay = lambda a, b, e=0., s=s: side_of(on_side(.4425 - s * a, .5610 + b, H + e), s)
        sheet(f"shield_edge_{nm}", outset(out, .0010), [], lambda a, b: lay(a, b), "black", "Livery", .008)
        body_ = [p for p in outset(out, -.0004) if p[1] < h * .5 - .0150]
        yk = h * .5 - .0150
        x_ = max(p[0] for p in body_)
        body_ = [(x_, yk)] + sorted([p for p in body_ if p[0] >= 0], key=lambda p: -p[1]) + sorted([p for p in body_ if p[0] < 0], key=lambda p: p[1]) + [(-x_, yk)]
        body_ = [p for i, p in enumerate(body_) if math.dist(p, body_[i - 1]) > 1e-4]
        sheet(f"shield_field_{nm}", body_, [], lambda a, b: lay(a, b, .0003), "yellow", "Livery", .008)
        for i, m in enumerate(("green", "white", "red_vinyl")):
            a0, a1 = -w * .49 + i * w * .98 / 3, -w * .49 + (i + 1) * w * .98 / 3
            yt = lambda a: h * (.497 - .040 * (abs(a) / (w * .5)) ** 1.6)
            q = [(a0, yk + .0008), (a1, yk + .0008), (a1, yt(a1)), ((a0 + a1) / 2, yt((a0 + a1) / 2)), (a0, yt(a0))]
            sheet(f"shield_strip{i + 1}_{nm}", q, [], lambda a, b: lay(a, b, .0003), m, "Livery", .008)
        sheet(f"shield_horse_{nm}", [((x - .5) * .046, (y - .5) * .058 - .010) for x, y in smooth_poly(HORSE, 3)], [], lambda a, b: lay(a, b, .0006), "black", "Livery", .004)


def sills(shells):
    sill = lambda x: ramp(x, *zip(*body.SILL_TOP)) + .0035
    low = lambda x: max(sill(x), ramp(x, (1.85, 2.05, 2.30), (.17, .2010, .1985)))
    high = lambda x: ramp(x, (.50, 1.04, 1.55, 1.80, 2.05, 2.30), (.1905, .2230, .2620, .2730, .2760, .2690))
    end = lambda z: float(np.interp(z, (.15, .25, .28), (2.2965, 2.2915, 2.2905)))

    def strip(name, x0, x1, a, b, mat, h=H, n=60):
        xs = np.linspace(x0, x1, n)
        both(name, *skin([[on_side(min(x, end(a(x) + (b(x) - a(x)) * t)), a(x) + (b(x) - a(x)) * t, h) for t in np.linspace(0, 1, 6)] for x in xs], False), mat, "Livery")
    for name, x0, x1, k in (("front", .4995, 1.505, 0), ("rear", 1.5160, 2.294, 2)):
        shells[k].use()
        strip(f"sill_white_{name}", x0, x1, low, high, "white")
    a = lambda x: low(x) + .0055 * ease((x - .55) / .4)
    b = lambda x: high(x) - .0060
    for s, nm in SIDES:
        for tag, x0, x1, mat in (("front", .4995, 1.020, "red_vinyl" if s > 0 else "green"), ("rear", 1.690, 2.294, "green" if s > 0 else "red_vinyl")):
            shells[0 if tag == "front" else 2].use()
            xs = np.linspace(x0, x1, 40)
            v, f = skin([[side_of(on_side(min(x, end(a(x))), a(x) + (b(x) - a(x)) * t, H + .0005), s) for t in np.linspace(0, 1, 6)] for x in xs], False)
            add(f"sill_colour_{tag}_{nm}", v, f, mat, "Livery")
    strip("sill_black", 1.90, 2.297, sill, lambda x: low(x) + .0002, "bodyblack")
    shells[0].use()


def rim_line():
    half = rounded(body.ENGINE, [0, .2, .10, .08, .12, .15, .2, .2, .15, .15, .2, .15, .06, .02, 0], 6)
    pts = [p for p in resample(half, .02) if p[1] > .0005 and p[0] < 2.90]
    pts = [(1.985, 0.)] + [p for p in pts if p[0] > 1.98]
    d = []
    for i, p in enumerate(pts):
        a, b = Vector(pts[max(i - 1, 0)]), Vector(pts[min(i + 1, len(pts) - 1)])
        t = (b - a).normalized()
        n = Vector((-t.y, t.x))
        n = n if n.dot(Vector(p) - Vector((2.45, 0))) > 0 else -n
        d.append((Vector(p), n))
    for s, nm in SIDES:
        for tag, lo, hi, mat in (("white", 0, 2.045, "white"), ("side", 2.045, 2.90, "white" if s > 0 else "green")):
            q = [(p, n) for p, n in d if lo <= p.x <= hi]
            w = .0135 if tag == "white" or s < 0 else .0060
            add(f"rim_line_{tag}_{nm}", *skin([[side_of(on_top(*(p + n * (.0008 + w * t)), H), s) for t in np.linspace(0, 1, 4)] for p, n in q], False), mat, "Livery")


def names():
    # Script on the black band over the windscreen, read from the front
    lay = lambda u, v, h=0.: on_top(.7230 + v, -u, H + h)
    k = .118
    F_ = [(0, 0), (.42, 0), (.42, .085), (.315, .085), (.315, .445), (.52, .445), (.52, .37), (.60, .37), (.60, .62), (.52, .62), (.52, .545), (.315, .545), (.315, .855), (4.62, .855), (4.62, 1.0), (.02, 1.0), (.02, .905), (.115, .905), (.115, .085), (0, .085)]
    sh = lambda q, dx: [((x + dx + .10 * y - 2.31) * k * 1.08, y * k) for x, y in q]
    lay2 = lambda u, v: lay(u, v)
    sheet("band_name_F", sh(F_, 0), [], lay2, "white", "Livery", .012)
    stem = [(0, 0), (.36, 0), (.36, .08), (.275, .08), (.275, .66), (0, .66), (0, .58), (.09, .58), (.09, .08), (0, .08)]
    n = 1

    def stroke(path, dx, w=.190):
        nonlocal n
        n += 1
        ribbons(f"band_name_{n}", [[(p[0], p[1]) for p in sh(path, dx)]], lay2, w * k, "white", "Livery", .012)
    for x in (.70,):  # e
        stroke([(.10, .34), (.50, .34), (.50, .58), (.10, .58), (.10, .08), (.54, .08)], x)
    for x in (1.38, 2.02):  # r r
        sheet(f"band_name_r{int(x * 10)}", sh(stem, x), [], lay2, "white", "Livery", .012)
        stroke([(.22, .46), (.36, .585), (.56, .585)], x)
    stroke([(.10, .58), (.50, .58), (.50, .08), (.10, .08), (.10, .34), (.50, .34)], 2.70)  # a
    sheet("band_name_tail", sh([(.50, 0), (.68, 0), (.68, .08), (.50, .08)], 2.70), [], lay2, "white", "Livery", .012)
    sheet("band_name_r33", sh(stem, 3.46), [], lay2, "white", "Livery", .012)
    stroke([(.22, .46), (.36, .585), (.56, .585)], 3.46)
    sheet("band_name_i", sh(stem, 4.12), [], lay2, "white", "Livery", .012)
    sheet("band_name_dot", sh([(.09, .71), (.275, .71), (.275, .82), (.09, .82)], 4.12), [], lay2, "white", "Livery", .012)

    # Pale blue name across the top of the wing, read from the front
    def wing(u, v):
        x = 3.415 + v
        p = min((q for q in (ray_top(x, -u),) if q), default=None, key=lambda q: q.z)
        return p
    o = bpy.data.objects["wing"]
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])

    def ray_top(x, y):
        h = tree.ray_cast(Vector((x, y, 1.6)), Vector((0, 0, -1)))[0]
        return (h or Vector((x, y, 1.10))) + Vector((0, 0, .0008))
    lettering("wing_name", "296GT3", lambda u, v: wing(u, v - .075), .150, .175, .040, "pale_blue", "Livery", .20, .0, .14)
    lettering("wing_name_line", "296GT3", lambda u, v: wing(u, v - .075) + Vector((0, 0, .0005)), .150, .175, .0045, "decal", "Livery", .20, .0, .14)


DONE = set()


def settle():
    """Paint is flat on the body: every marking takes the shading of the panel under it."""
    for o in bpy.data.collections["Livery"].objects:
        if o.name not in DONE:
            DONE.add(o.name)
            master_normals(o.data, .0022)


def build(shells):
    shells[2].use()
    haunch()
    rim_line()
    settle()
    shells[0].use()
    front()
    names()
    settle()
    sills(shells)
    shells[1].use()
    wing_tops()
    shield()
    settle()
