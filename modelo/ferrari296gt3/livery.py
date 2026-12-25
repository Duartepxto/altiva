"""Paint scheme of the 2022 presentation car: black tail with stepped stripes, white smile, combs on the bonnet, tricolour sills."""
import body
from kit import *  # noqa: F403
from lamps import HORSE
from parts import *  # noqa: F403

H = .0006
SIDE = Slant((0, .94, .34))


def side_poly(name, pts, mat, h=H, step=.02):
    return pair_sheet(name, pts, [], lambda a, b: SIDE.at(a, b, h), mat, "Livery", step)


def haunch():
    """Rows of stripes: a thick black bar that ends in a slant, and a thin line that runs on."""
    uv = SIDE.uv
    # Solved in the side view: where row 0 ends, and the step from one row to the next
    thick0, thick1 = Vector(uv((2.349, 1.008, .685))), Vector(uv((2.178, 1.002, .499)))
    thin0, thin1 = Vector(uv((2.292, .947, .848))), Vector(uv((1.937, .992, .479)))
    dt = (thick1 - thick0) / 5
    dn = (thin1 - thin0) / 10
    # In these drawings the first coordinate runs along the car
    sgn = 1 if uv((3, 1, .5))[0] > uv((2, 1, .5))[0] else -1
    slope = .075
    arch = resample([uv(on_side(x, min(z, .70))) for x, z in body.ARCH_R] + [uv((3.4, .9, .2)), uv((2.30, .99, .2))], .03)
    black = [uv(p) for p in ((2.792, 1.003, .69), (2.834, .990, .767), (2.882, .968, .798), (2.918, .937, .818), (2.943, .899, .828), (2.957, .855, .833), (2.985, .765, .834), (3.012, .66, .835))]
    edge = lambda v: float(np.interp(v, [q[1] for q in black], [q[0] for q in black]))
    k = 0
    for i in range(-12, 13):
        e = thick0 + dt * i
        # Thin line on the same row: the row of thin0 is the one whose height matches
        j = ((e.y - thin0.y) - (e.x - thin0.x) * 0) / dn.y
        t = thin0 + dn * j
        if i < -5:
            t = Vector((t.x + sgn * .02 * (-5 - i), t.y))
        w, thin = .0163, .0042
        line = lambda x, x0, y0: y0 + (x - x0) * sgn * slope
        far = edge(e.y) + sgn * .012 if e.y > black[0][1] else None
        if far is None:
            # Ends at the wheel arch: follow the outline of the opening at this height
            xs = [p[0] for p in arch if abs(p[1] - e.y) < .03]
            if not xs:
                continue
            far = (min(xs) if sgn > 0 else max(xs)) - sgn * .004
            if abs(far - e.x) < .02 or (far - e.x) * sgn < 0:
                continue
        n = max(3, int(abs(far - e.x) / .03))
        top = [(x, line(x, e.x, e.y) + w / 2) for x in np.linspace(far, e.x - sgn * .012, n)]
        low = [(x, line(x, e.x, e.y) - w / 2) for x in np.linspace(e.x + sgn * .004, far, n)]
        k += 1
        side_poly(f"stripe_wide{k}", top + low, "decal")
        x1 = t.x
        if (e.x - x1) * sgn > .02:
            n = max(3, int(abs(e.x - x1) / .03))
            xs = np.linspace(e.x + sgn * .002, x1, n)
            c = lambda x: line(x, e.x, e.y) - w / 2 + thin / 2
            side_poly(f"stripe_thin{k}", [(x, c(x) + thin / 2) for x in xs] + [(x, c(x) - thin / 2) for x in xs[::-1]], "decal")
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
    pair_sheet("smile", poly, [], lambda y, z: f(max(y, 0), z), "white", "Livery", .012)
    # Combs: parallel to the car, their tips along a curve, their ends at the windscreen
    tip = lambda y: ramp(y, (.326, .374, .450, .531, .597, .671, .737, .813, .860), (-.473, -.461, -.447, -.405, -.352, -.267, -.181, -.070, -.010))
    base = lambda y: ramp(y, (.326, .365, .505, .614, .680, .734, .775, .82, .860), (-.0830, -.0760, -.0330, .1150 * .3, .100, .150, .205, .180, .120))
    for i, y in enumerate(np.arange(.332, .852, .0310)):
        x0, x1 = tip(y), base(y)
        w = .0170
        if x1 - x0 < .03:
            continue
        xs = np.linspace(x0, x1, max(4, int((x1 - x0) / .02)))
        a = [(x, y - w / 2 + (.0) * x) for x in xs]
        b = [(x + (.016 if j == len(xs) - 1 else 0), y + w / 2) for j, x in enumerate(xs[::-1])]
        pair_sheet(f"comb{i + 1}", a + b, [], lambda p, q: on_top(p, q, H), "decal", "Livery", .02)


def wing_tops():
    for i, y in enumerate(np.arange(.765, .998, .0290)):
        x0 = .145 if y < .985 else .150
        x0 = max(x0, float(np.interp(y, (.74, .77, .80, .84), (.262, .232, .216, .172))))
        xs = np.linspace(x0, .489, 16)
        poly = [(x, y - .0078) for x in xs] + [(x, y + .0078) for x in xs[::-1]]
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


def sills():
    sill = lambda x: ramp(x, *zip(*body.SILL_TOP)) + .0035
    low = lambda x: max(sill(x), ramp(x, (1.85, 2.05, 2.30), (.17, .2010, .1985)))
    high = lambda x: ramp(x, (.50, 1.04, 1.55, 1.80, 2.05, 2.30), (.1905, .2230, .2620, .2730, .2760, .2690))
    end = lambda z: float(np.interp(z, (.15, .25, .28), (2.2965, 2.2915, 2.2905)))

    def strip(name, x0, x1, a, b, mat, h=H, n=60):
        xs = np.linspace(x0, x1, n)
        both(name, *skin([[on_side(min(x, end(a(x) + (b(x) - a(x)) * t)), a(x) + (b(x) - a(x)) * t, h) for t in np.linspace(0, 1, 6)] for x in xs], False), mat, "Livery")
    for name, x0, x1 in (("front", .4995, 1.505), ("rear", 1.5160, 2.294)):
        strip(f"sill_white_{name}", x0, x1, low, high, "white")
    a = lambda x: low(x) + .0055 * ease((x - .55) / .4)
    b = lambda x: high(x) - .0060
    for s, nm in SIDES:
        for tag, x0, x1, mat in (("front", .4995, 1.020, "red_vinyl" if s > 0 else "green"), ("rear", 1.690, 2.294, "green" if s > 0 else "red_vinyl")):
            xs = np.linspace(x0, x1, 40)
            v, f = skin([[side_of(on_side(min(x, end(a(x))), a(x) + (b(x) - a(x)) * t, H + .0005), s) for t in np.linspace(0, 1, 6)] for x in xs], False)
            add(f"sill_colour_{tag}_{nm}", v, f, mat, "Livery")
    strip("sill_black", 1.90, 2.297, sill, lambda x: low(x) + .0002, "bodyblack")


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

    def stroke(path, dx, w=.155):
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


def build(shells):
    shells[2].use()
    haunch()
    rim_line()
    shells[0].use()
    front()
    sills()
    names()
    shells[1].use()
    wing_tops()
    shield()
