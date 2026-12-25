"""Head lamps, daytime wedge with the duct below it, and the nose badge."""
import body
from kit import *  # noqa: F403
from parts import *  # noqa: F403

L = body.LENS
D1, D2 = Vector((-.722, .682, .5690)), Vector((-.822, .703, .4640))  # the diagonal that splits lamp and daytime wedge
MID = D1.lerp(D2, .36)
COVERS = ("headlight_lens", "headlight_border")
HORSE = [(.36, .93), (.40, 1.0), (.43, .93), (.50, .90), (.56, .84), (.60, .76), (.66, .69), (.73, .62), (.78, .54), (.80, .46), (.86, .50), (.92, .58), (.93, .68), (.89, .79), (.97, .73), (1.0, .60), (.97, .48), (.90, .39), (.82, .37), (.79, .30), (.84, .22), (.79, .13), (.84, .05), (.89, .015),
         (.78, 0), (.735, .08), (.70, .16), (.73, .24), (.66, .30), (.62, .25), (.58, .15), (.50, .085), (.43, .09), (.50, .15), (.54, .24), (.54, .34), (.46, .41), (.38, .37), (.27, .34), (.23, .25), (.175, .265), (.20, .385), (.32, .43), (.36, .475), (.26, .46), (.16, .50), (.10, .43), (.055, .465), (.125, .575), (.26, .545),
         (.36, .57), (.385, .64), (.375, .72), (.34, .775), (.28, .76), (.22, .715), (.185, .75), (.235, .83), (.30, .90)]


def horse(name, c, lay, h, mat, col, t=.0012):
    """Prancing horse, h high, centred on c, drawn in the plane lay(a, b, height)."""
    poly = [((x - .5) * h * .80 + c[0], (y - .5) * h + c[1]) for x, y in smooth_poly(HORSE, 3)]
    o = [sheet(name, poly, [], lambda a, b: lay(a, b, t), mat, col, h / 24)]
    line = resample(poly, h / 24)
    o.append(loft(f"{name}_edge", [[lay(*p, d) for p in line] for d in (0, t)], mat, col, True, angle=60))
    return o


def badge(name="nose_badge", c=(-1.0415, 0), w=.0335, h=.0475):
    """Enamelled plate: yellow field, black horse, tricolour strip on top."""
    lay = lambda a, b, d=0.: lift(on_top(c[0] - b, a), d + .0042)
    box = lambda g: rounded([(-w / 2 + g, -h / 2 + g), (w / 2 - g, -h / 2 + g), (w / 2 - g, h / 2 - g), (-w / 2 + g, h / 2 - g)], .0028 - g * .6, 4)
    loft(f"{name}_frame", [[lay(*p, d) for p in resample(box(g), .006)] for g, d in ((0, -.005), (0, .0022), (.0007, .0028), (.0016, .0028), (.0019, .0022))], "chrome", "Badges", True, angle=40)
    k = box(.0018)
    top = h / 2 - .0018
    sheet(f"{name}_field", [p for p in k if p[1] < top - .0045] + [(w / 2 - .0018, top - .0045), (-w / 2 + .0018, top - .0045)], [], lambda a, b: lay(a, b, .0021), "yellow", "Badges", .005)
    third = (w - .0036) / 3
    for i, m in enumerate(("green", "white", "red_vinyl")):
        a = -w / 2 + .0018 + i * third
        sheet(f"{name}_strip{i + 1}", [(a, top - .0045), (a + third, top - .0045), (a + third, top - .0004), (a, top - .0004)], [], lambda p, q: lay(p, q, .0021), m, "Badges", .005)
    horse(f"{name}_horse", (0, -.0035), lambda a, b, d: lay(a, b, .0021 + d), .031, "black", "Badges", .0006)


def pod(name, c, look, r, prof, mat, sides=40, caps=False, angle=35, col="Lights", stretch=1.):
    """Round lamp part on both sides: prof lists (share of the radius, distance along the axis)."""
    w = Vector(look).normalized()
    a = Vector((-w.y, w.x, 0)).normalized()
    e = w.cross(a)
    rows = [[Vector(c) + (a * x + e * y * stretch) * r * q + w * d for x, y in ring(sides, 1)] for q, d in prof]
    return both(name, *skin(rows, True, caps), mat, col, angle)


def headlight():
    H = body.HEAD
    uv = lambda p: H.uv(p)
    whole = smooth_poly([uv(p) for p in L], 5)
    # Split the outline with the diagonal
    a, b = Vector(uv(D1)), Vector(uv(D2))
    n = Vector((-(b - a).y, (b - a).x)).normalized()
    back = Vector(uv(L[0]))
    n = n if (back - a).dot(n) > 0 else -n
    fine = resample(whole, .004)
    d_ = lambda p: (Vector(p) - a).dot(n)

    def part(sign, g):
        """Piece of the outline on one side of the diagonal, kept g away from it."""
        out = []
        for p, q in zip(fine, fine[1:] + fine[:1]):
            u, v = d_(p) * sign - g, d_(q) * sign - g
            if u >= 0:
                out.append(p)
            if (u >= 0) != (v >= 0):
                k = u / (u - v)
                out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        return resample(out, .006)
    outer, inner = part(1, .0010), part(-1, .0010)
    at = H.at
    ring_ = lambda q, g, d: [at(*p, -d) for p in (outset(q, g) if g else q)]
    both("headlight_gasket", *skin([ring_(resample(whole, .006), g, d) for g, d in ((.0006, .0002), (.0002, .0040), (-.0040, .0052), (-.0050, .0140))]), "black", "Lights", 60)
    # Lens with a black printed border
    pair_sheet("headlight_lens", outset(outer, -.0016), [], lambda p, q: at(p, q, -.0004), "lens", "Lights", .012)
    pair_sheet("headlight_border", outset(outer, -.0016), [outset(outer, -.0075)], lambda p, q: at(p, q, -.0012), "frit", "Lights", .008)
    both("headlight_edge", *skin([ring_(outer, -.0016, .0004), ring_(outer, -.0008, .0010), ring_(outer, -.0008, .0060)]), "trim", "Lights", 60)
    # Housing
    c = sum((Vector(at(*p)) for p in outer), Vector()) / len(outer)
    deep = Vector((.62, -.40, -.10)).normalized()

    def drop(k, t):
        return [c + (at(*p, -.006) - c) * k + deep * t for p in outset(outer, -.0040)]
    rows = [ring_(outer, -.0040, .0060), drop(.985, .020), drop(.94, .060), drop(.80, .105)]
    both("headlight_housing", *skin(rows), "lamp_dusk", "Lights", 60)
    m = sum(rows[-1], Vector()) / len(rows[-1])
    both("headlight_floor", rows[-1] + [m], [(j, (j + 1) % len(outer), len(outer)) for j in range(len(outer))], "lamp_dark", "Lights", 60)
    # Stepped carrier with the LED lenses: four rows of five
    look = Vector((-.985, .10, .06)).normalized()
    side = Vector((-look.y, look.x, 0)).normalized()
    side = side if side.y > 0 else -side
    up = look.cross(side)
    up = up if up.z > 0 else -up
    start = Vector((-.672, .7020, .4990))
    k = 0
    for i in range(5):
        for j in range(4):
            p = start + side * .0220 * i + up * .0205 * (j + .12 * i) + Vector((.0165 * i + .006 * j, 0, .0045 * i))
            # Only where the lens leaves room in front of it
            hit = surf(p + look * .3, -look)
            if hit is None or (hit - p).dot(look) < .012 or (hit - p).dot(look) > .15:
                continue
            u = Vector(uv(hit))
            if not inside(outset(outer, -.012), np.array([[u.x, u.y]]))[0]:
                continue
            k += 1
            pod(f"headlight_led_ring{k}", p, look, .0092, ((1.0, -.010), (1.0, .0002), (.96, .0010), (.90, .0004), (.84, -.0030)), "chrome_satin", 32)
            pod(f"headlight_led{k}", p, look, .0092, [(.86 * math.sin(q), -.0030 + .0062 * math.cos(q)) for q in np.linspace(math.pi / 2, .02, 9)], "lens_core", 32, True, 60)
            pod(f"headlight_led_seat{k}", p, look, .0118, ((1.0, -.030), (1.0, -.0040), (.92, -.0026), (.80, -.0030)), "lamp_dark", 6, False, 30)
    # Slim guide along the lower edge and a smooth shelf under the lenses
    low = [H.at(*uv(p), -.018) for p in L[14:19]]
    path = curve(low, 6)
    both("headlight_guide", *skin([[p + Vector(o) for o in ((0, 0, .004), (-.003, .002, .006), (-.005, .003, .002), (-.002, 0, -.002))] for p in path], True, True), "reflector", "Lights", 50)
    both("headlight_shelf", *skin([[p + Vector((0, 0, -.001)), p + Vector((.02, -.02, -.004)), p + Vector((.06, -.07, -.010))] for p in path], False), "lamp_dusk", "Lights", 50)
    # Bright wedge above, duct with a mesh below
    m2, tip = Vector(uv(MID)), Vector(uv((-.8805, .580, .4915)))
    ln = Vector((-(tip - m2).y, (tip - m2).x)).normalized()
    ln = ln if (Vector(uv(L[5])) - m2).dot(ln) > 0 else -ln

    def slice_(poly, sign, g):
        out = []
        h = lambda p: ((Vector(p) - m2).dot(ln) - .0035 * math.sin(math.pi * min(1, max(0, (Vector(p) - m2).length / (tip - m2).length)))) * sign - g
        for p, q in zip(poly, poly[1:] + poly[:1]):
            u, v = h(p), h(q)
            if u >= 0:
                out.append(p)
            if (u >= 0) != (v >= 0):
                w = u / (u - v)
                out.append((p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w))
        return resample(out, .006)
    inner = resample(inner, .003)
    wedge, duct = slice_(inner, 1, .0004), slice_(inner, -1, .0004)
    pair_sheet("drl_wedge", outset(wedge, -.0022), [], lambda p, q: at(p, q, -.0014), "drl", "Lights", .010)
    both("drl_edge", *skin([ring_(wedge, g, d) for g, d in ((-.0022, .0014), (-.0012, .0020), (-.0006, .0036), (-.0004, .012))]), "chrome_satin", "Lights", 50)
    for i in range(3):  # fine flutes along the wedge
        q = [(m2 + (tip - m2) * t + ln * (.006 + .0075 * i) * (1 - .55 * t)) for t in np.linspace(.03, .90 - .12 * i, 24)]
        q = [p for p in q if inside(outset(wedge, -.004), np.array([[p.x, p.y]]))[0]]
        if len(q) > 3:
            both(f"drl_line{i + 1}", *skin([[at(p.x + ln.x * o, p.y + ln.y * o, -.0011) for o in (-.0004, .0004)] for p in q], False), "chrome_satin", "Lights")
    both("lamp_duct_lip", *skin([ring_(duct, g, d) for g, d in ((-.0002, .0006), (-.0012, .0030), (-.0030, .014))]), "black_satin", "Lights", 60)
    dv = Vector((.86, .12, -.12))
    cc = sum((Vector(at(*p)) for p in duct), Vector()) / len(duct)
    wall = lambda k_, t: [cc + (at(*p, -.014) - cc) * k_ + dv * t for p in outset(duct, -.0030)]
    both("lamp_duct", *skin([wall(1, 0), wall(.99, .05), wall(.90, .16)]), "inner", "Lights", 60)
    e = wall(.90, .16)
    both("lamp_duct_end", e + [sum(e, Vector()) / len(e)], [(i, (i + 1) % len(e), len(e)) for i in range(len(e))], "black", "Lights")
    for s, nm in SIDES:
        honeycomb(f"lamp_duct_mesh_{nm}", outset(duct, -.0034), lambda p, q, d=0., s=s: side_of(at(p, q, -.030 - d), s), "mesh_black", "Lights", .0105, .0012, .004)
    seam("wing_seam", [on_side(*p) for p in ((-.2525, .612), (-.30, .6125), (-.36, .613), (-.414, .6135))], w=.0020)


def build(shells):
    shells[0].use()
    headlight()
    # The clear covers continue the nose: they take its shading, or reflections break into steps
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.rsplit("_", 1)[0] in COVERS:
            master_normals(o.data, .003)
