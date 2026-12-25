"""Outside parts of the M2 CS that replace those of the M2: ducktail lid, carbon roof, diffuser and mirror caps, open kidneys, front lip.

Every part keeps the object name it has on the M2, so the two cars can trade them one for one. Shapes measured in BMW's
photographs of the CS through the cameras in medidas/cs_cams.json; coordinates are those of the M2 body."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import flank
import nose
import tail
from badges import cs_badge, number_plate, roundel
from kit import *  # noqa: F403
from shape import *  # noqa: F403

DROP = .008  # the CS sits 8 mm lower
WEAVE = .032  # metres in one repeat of the carbon texture


def install():
    """Puts the parts of the CS in the place of the standard ones; the shared code calls them by the same names."""
    nose.front_badge = front_badge
    nose.number_plate = lambda name, lay: number_plate(name, lay, "M2 CS  G87")
    nose.kidneys, nose.splitter, nose.duct_blades = kidneys, splitter, duct_blades
    tail.boot, tail.diffuser, tail.WELL = boot, diffuser, [(.446 if z == .437 else z, y) for z, y in tail.WELL]


def weave(o, size=WEAVE):
    uv_box(o, size)
    return o


def recolour(prefix, mat, carbon=False):
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            o.data.materials[0] = MATS[mat]
            if carbon:
                weave(o)


def remove(prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]:
        bpy.data.objects.remove(o)


# ---------------------------------------------------------------- boot lid
# Half width of the lid over the height: along the bumper, round the inner end of the lamp, then the shut line
WIDTH = [(.630, .393), (.634, .430), (.652, .462), (.672, .488), (.736, .5335), (.742, .5310), (.781, .4840), (.808, .4660), (.831, .4640), (.838, .4720), (.855, .5060), (.886, .5830), (.893, .5850), (.975, .5900), (.995, .6030), (1.02, .6080), (1.30, .6080)]
FRONT = [(0, 3.992), (.25, 3.987), (.40, 3.972), (.50, 3.948), (.555, 3.917), (.585, 3.895), (.602, 3.932), (.610, 3.977)]
half = lambda z: float(np.interp(z, [p[0] for p in WIDTH], [p[1] for p in WIDTH]))
# Trailing edge: share of the half width, x, z. Level across the middle, then a straight fall to the lamps
EDGE = [(0, 4.4820, 1.0730), (.20, 4.4765, 1.0726), (.40, 4.4590, 1.0708), (.60, 4.4300, 1.0670), (.665, 4.4180, 1.0640), (.745, 4.4130, 1.0400), (.848, 4.4000, .9800), (.93, 4.3860, .9320), (1, 4.3715, .8930)]
brow = lambda y: 4.500 - .36 * y * y  # lower edge of the overhang; it runs into the lamps
CREASE = .8455


def trailing():
    """The trailing edge with its two bends softened, as functions of the share of the half width."""
    t = np.linspace(-1.2, 1.2, 961)
    k = np.exp(-(np.arange(-30, 31) / 9.) ** 2)
    a = np.array(EDGE)
    out = []
    for i in (1, 2):
        far = np.interp(abs(t), a[:, 0], a[:, i]) + np.maximum(0, abs(t) - 1) * (a[-1, i] - a[-2, i]) / (a[-1, 0] - a[-2, 0])
        out.append(np.convolve(far, k / k.sum(), "same"))
    return lambda u: (float(np.interp(u, t, out[0])), float(np.interp(u, t, out[1])))


def soft(a, q, b, d, n):
    """Points of a small arc that rounds the corner q between a and b."""
    s, e = q + (a - q).normalized() * min(d, (a - q).length * .4), q + (b - q).normalized() * min(d, (b - q).length * .4)
    return [s * (1 - t) ** 2 + q * 2 * t * (1 - t) + e * t * t for t in np.linspace(0, 1, n)]


def on_skin(x, u):
    """Point of the body at the length x and the share u of the half width, which itself changes with the height."""
    lo, hi = .60, 1.25
    for _ in range(26):
        z = (lo + hi) / 2
        lo, hi = (z, hi) if top_z(x, u * half(z)) > z else (lo, z)
    return Vector((x, u * half(z), z))


def lid():
    edge, rows, lows = trailing(), [], []
    us = np.unique(np.round(np.concatenate([np.linspace(-1, 1, 201), np.linspace(.60, .80, 41), np.linspace(-.80, -.60, 41), [-.997, .997]]), 5))
    front = lambda a: float(np.interp(a * .610, [p[0] for p in FRONT], [p[1] for p in FRONT]))
    ks = np.linspace(0, 1, 46) ** .85

    def deck(u):
        """Deck along one line: the skin of the body, then the sweep up to the trailing edge."""
        E = Vector((edge(u)[0], u * half(edge(u)[1]), edge(u)[1]))
        x0, m = front(abs(u)), min(4.3700, E.x)
        d = E - on_skin(m, u) if abs(u) < .8 else E - on_skin(E.x, u)
        out = []
        for k in ks:
            x = x0 + (E.x - x0) * float(k)
            p = on_skin(min(x, m), u) if abs(u) < .8 else on_skin(x, u)
            t = max(0, (x - 4.10) / (E.x - 4.10))
            out.append(Vector((x, p.y + d.y * t ** 4, p.z + d.z * t ** 2.3)))
        return out
    U0 = .72
    near, side_ = {s: deck(s * U0) for s in (-1, 1)}, {s: deck(float(s)) for s in (-1, 1)}
    for u in us:
        a, (xe, ze) = abs(u), edge(u)
        E = Vector((xe, u * half(ze), ze))
        top = deck(u) if a <= U0 else None
        if a > U0:  # the flat facet between the bend of the edge and the shut line
            s, w = (1 if u > 0 else -1), (a - U0) / (1 - U0)
            x0 = front(a)
            line = [p.lerp(q, w) for p, q in zip(near[s], side_[s])]
            d = E - line[-1]
            top = []
            for k, p in zip(ks, line):
                x = x0 + (xe - x0) * float(k)
                flat_ = p + d * float(k) ** 4
                b_ = ease((x - 4.02) / .20)
                low_ = on_skin(min(x, 4.34), u) if b_ < 1 else flat_
                q = Vector((low_.x, low_.y, low_.z)).lerp(flat_, b_)
                q.x = x
                top.append(q)
        top = top[:-1]
        yb = u * half(CREASE)
        B = Vector((brow(yb), yb, CREASE))

        def face(t):
            z = ze + (CREASE - ze) * t
            y = u * half(z)
            x = E.x + (B.x - E.x) * (1 - (1 - t) ** 1.8)
            if a > .84:  # beside the lamp the face meets the skin of the body
                w = ease((a - .84) / .16)
                x += (on_rear(y, z).x - x) * w * ease(t / .30)
            return Vector((x, y, z))
        ts = np.linspace(0, 1, 26)
        rear = [face(float(t)) for t in ts[1:-1]]
        z1 = .8390
        in_ = on_rear(u * half(z1), z1 - .004)
        under = Vector((min(in_.x + .004, B.x - .0015), u * half(z1), z1))
        low = []
        for z in np.concatenate([np.linspace(.834, .690, 16), np.linspace(.680, .630, 12)]):
            y = u * half(float(z))
            low.append(on_rear(y, float(z)))
        lows.append((under, low))
        rows.append(top + soft(top[-1], E, rear[0], .0065, 6) + rear + soft(rear[-1], B, under, .0030, 5) + [under] + low)
    # The recess round the plate runs out softly towards the lamps
    n = len(lows[0][1])
    for j in range(n):
        xs = np.array([r[1][j].x for r in lows])
        fine = np.linspace(-1, 1, 401)
        k = np.exp(-(np.arange(-24, 25) / 11.) ** 2)
        v = np.interp(fine, us, xs)
        pad = np.concatenate([2 * v[0] - v[24:0:-1], v, 2 * v[-1] - v[-2:-26:-1]])
        v = np.convolve(pad, k / k.sum(), "valid")
        for u, r in zip(us, lows):
            r[1][j].x = float(np.interp(u, fine, v))
    for r in lows:
        r[0].x = min(r[0].x, r[1][0].x)
    # The deck was read off the skin point by point: even it out across the car, but keep the shut lines and the bend of the edge
    fine = np.linspace(-1, 1, 801)
    k = np.exp(-(np.arange(-56, 57) / 22.) ** 2)
    for j, q in enumerate(ks[:-1]):
        hold = 1 - ease((q - .955) / .045)
        for axis in (0, 2):
            raw = np.array([r[j][axis] for r in rows])
            v = np.interp(fine, us, raw)
            pad = np.concatenate([2 * v[0] - v[56:0:-1], v, 2 * v[-1] - v[-2:-58:-1]])
            even = np.interp(us, fine, np.convolve(pad, k / k.sum(), "valid"))
            for u, r, was, now in zip(us, rows, raw, even):
                r[j][axis] = float(was + (now - was) * hold * ease((.985 - abs(u)) / .07) * ease(q / .06))
    for u, r in zip(us, rows):  # and once more along the car
        z = np.array([p.z for p in r[:len(ks) - 1]])
        for _ in range(14):
            z[2:-2] += .5 * ((z[1:-3] + z[3:-1]) / 2 - z[2:-2]) * ease((.985 - abs(u)) / .07)
        for p, v in zip(r, z):
            p.z = float(v)
    o = loft("boot_lid", rows, "paint", "Body", angle=38)
    if sum(f.normal.z * f.area for f in o.data.polygons if f.center.z > 1) < 0:
        o.data.flip_normals()
    # Thickness, dark inside, as on every panel
    m = o.modifiers.new("s", "SOLIDIFY")
    o.data.materials.append(MATS["inner"])
    m.thickness, m.offset, m.material_offset, m.material_offset_rim = .006, -1, 1, 1
    o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data.name = "boot_lid"
    tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    return lambda y, z: tree.ray_cast(Vector((6, y, z)), Vector((-1, 0, 0)))[0]


def boot():
    """Lid that sweeps up into a tall tail across its whole width, with the badges, the plate and the camera."""
    remove("boot_lid")
    on = lid()
    zr = .9585
    n = Vector((1, 0, -.09)).normalized()
    roundel("badge_rear", lambda u, v, h: on(u, zr + v) + n * h, .0405)
    cs_badge("name_boot", lambda u, v, h: Vector((on(.324 + u, .9540 + v).x + h, .324 + u, .9540 + v)), .0215)
    x0 = max(on_rear(y, .7475).x for y in (0, .24)) + .010
    tilt = Vector((-.085, 0, 1)).normalized()
    out = Vector((tilt.z, 0, -tilt.x))
    number_plate("rear", lambda u, v, h: Vector((x0, u, .7475)) + tilt * v + out * h, "M2 CS  G87")
    for s, nm in SIDES:
        q = on_rear(s * .115, .8360)
        slab(f"plate_lamp_{nm}", [(q.x + .014, .8340), (q.x + .034, .8340), (q.x + .034, .8400), (q.x + .014, .8400)], "y", s * .115 - .020, s * .115 + .020, "lens_clear", "Lights", .001)
    q = on_rear(.048, .8320) + Vector((.030, 0, 0))
    slab("rear_camera_foot", [(q.x - .030, .8290), (q.x + .004, .8300), (q.x + .012, .8400), (q.x - .030, .8400)], "y", .030, .066, "black_satin", "Trim", .002)
    revolve("rear_camera", q, (1, 0, -.6), [(.0100, -.004), (.0100, .0060), (.0085, .0085), (.0060, .0080), (.0050, .0065), (.0001, .0085)], "trim", "Trim", 32)


# ---------------------------------------------------------------- diffuser
def diffuser():
    """Carbon: a band under the bumper, a leg and a wing at each end, a raked pan between the pipes and a channel down the middle."""
    skin_x = lambda y, z: on_rear(y, max(z, .300)).x
    ce = lambda name, rows, **k: weave(loft(name, rows, "carbon", "Aero", **k))
    rows = []
    for y in np.linspace(-.470, .470, 95):
        x = skin_x(y, .447)
        rows.append([Vector((x - .012, y, .4465)), Vector((x - .002, y, .4460)), Vector((x + .0010, y, .4440)), Vector((x + .0075, y, .4125)), Vector((x + .0070, y, .4095)), Vector((x + .0040, y, .4070)), Vector((x - .020, y, .4030)), Vector((x - .130, y, .3960)), Vector((x - .270, y, .3900))])
    ce("diffuser", rows, angle=28)
    top = lambda a: float(np.interp(a, (0, .488, .506, .600, .715, .806), (.446, .446, .394, .345, .296, .257)))
    for s, nm in SIDES:
        rows = []
        for a in np.concatenate([np.linspace(.4560, .4700, 3), np.linspace(.474, .520, 18), np.linspace(.53, .806, 26)]):
            t = top(a)
            q = min(t - .004, .289 + .010 * ease((a - .50) / .10))
            push = .0072 * (1 - ease((a - .47) / .045))
            flick = .014 * ease((a - .475) / .03) * (1 - ease((a - .56) / .12))
            col = [Vector((skin_x(s * a, t) - .010, s * a, t + .0005))]
            for k in np.linspace(0, 1, 13):
                z = t + (q - t) * k
                b = push * min(1, k / .22) + flick * ease((k - .72) / .10)
                col.append(Vector((skin_x(s * a, z) - .003 + b, s * a, z - .0005)))
            x = col[-1].x
            col += [Vector((x - .004, s * a, q - .0035)), Vector((x - .050, s * a, q - .008)), Vector((4.18, s * a, min(.238, q - .015))), Vector((3.98, s * a, min(.205, q - .024)))]
            rows.append(col)
        ce(f"diffuser_wing_{nm}", rows, angle=32)
        x = skin_x(.456, .40)
        weave(slab(f"diffuser_leg_{nm}", [(x + .003, .4085), (x + .003, .2870), (4.36, .2700), (4.32, .3900), (x - .05, .4000)], "y", *sorted((s * .4550, s * .4585)), "carbon", "Aero", .0008)[0])
        # Pan between the pipes: raked face, lip below it, underside
        rows = []
        for y in np.linspace(.0270, .1900, 16):
            e = (y - .027) / .163
            x = skin_x(y, .40) - .006 - .046 * e
            rows.append([Vector((x - .020, s * y, .4030)), Vector((x - .026, s * y, .3830)), Vector((x - .050, s * y, .3180)), Vector((x - .046, s * y, .3135)), Vector((x - .004, s * y, .3085)), Vector((x + .0000, s * y, .3050)), Vector((x - .006, s * y, .3015)), Vector((x - .075, s * y, .2820 + .008 * e)), Vector((4.330, s * y, .2660)), Vector((4.24, s * y, .2450))])
        ce(f"diffuser_pan_{nm}", rows, angle=28)
        end = [(p.x, p.z) for p in rows[-1][:8]] + [(4.36, .272), (4.34, .398)]
        weave(slab(f"diffuser_pan_end_{nm}", end, "y", *sorted((s * .1895, s * .1920)), "carbon", "Aero", .0006)[0])
    # Channel in the middle between two raised cheeks
    x = skin_x(0, .42)
    for s, nm in SIDES:
        cheek = [(.0500, .4180), (.0335, .3920), (.0290, .3820), (.0290, .3000), (.0135, .2990), (.0135, .3990), (.0350, .4310), (.0520, .4270)]
        at = lambda y, z, d: Vector((x + .012 - .55 * max(0, .400 - z) * .28 + d, s * y, z))
        rows = [[at(y, z, d) for y, z in outset(cheek, g)] for d, g in ((-.040, .0015), (-.0045, .0015), (-.0010, .0004), (0, -.0014))]
        ce(f"diffuser_fin1_{nm}", rows, closed=True, caps=True, angle=30)
    ch = [(-.0340, .4315), (.0340, .4315), (.0135, .3995), (.0135, .2985), (-.0135, .2985), (-.0135, .3995)]
    rows = [[Vector((x - .0060 - .15 * max(0, .400 - z) + d, y, z)) for y, z in ch] for d in (-.034, 0)]
    ce("diffuser_fin2", rows, closed=True, caps=True, angle=30)
    # Dark space round the pipes, and the floor ahead of it
    for s, nm in SIDES:
        loft(f"diffuser_box_{nm}", [[Vector((4.285, s * y, .4020)), Vector((4.285, s * y, .245)), Vector((4.18, s * y, .238)), Vector((3.98, s * y, .205))] for y in (.186, .30, .460)], "black_satin", "Aero")
        slab(f"diffuser_side_{nm}", [(4.385, .2720), (4.285, .2440), (4.10, .2250), (4.10, .4000), (4.36, .4000)], "y", *sorted((s * .4590, s * .4620)), "black_satin", "Aero", .0005)
    loft("diffuser_floor", [[Vector((4.25, y, .247)), Vector((4.18, y, .238)), Vector((3.98, y, .205))] for y in (-.19, 0, .19)], "black_satin", "Aero")


def exhaust():
    """The same silencer; tips in matt black with a bare metal ring inside."""
    tail.exhaust()
    recolour("exhaust_tip", "tip_matt")
    for s, nm in SIDES:
        for i, (y, x) in enumerate(((.2705, 4.523), (.3835, 4.509))):
            o, a = Vector((x, s * y, .2985)), Vector((1, s * -.02, -.035)).normalized()
            w = a.orthogonal().normalized()
            v = a.cross(w)
            for part, prof, mat in (("lip", [(.0440, -.0030), (.0405, -.0008), (.0398, -.0012), (.0396, -.0030)], "tip_matt"), ("ring", [(.0396, -.0030), (.0390, -.0026), (.0385, -.0034), (.0383, -.0070)], "bare_metal"), ("bore", [(.0383, -.0070), (.0383, -.080)], "steel_dark")):
                loft(f"exhaust_{part}{i + 1}_{nm}", [[o + (w * x_ + v * y_) * r + a * h for x_, y_ in ring(72, 1)] for r, h in prof], mat, "Body", True, angle=50)
    o = bpy.data.objects["exhaust_silencer"]
    for p in o.data.vertices:
        p.co.y *= .90
    recolour("exhaust_silencer", "steel_dark")
    recolour("exhaust_pipe", "steel_dark")


# ---------------------------------------------------------------- nose
def kidneys():
    """Open kidneys: a slim gloss frame, one upright, one bar that carries the name, a folded strut and a closed outer pocket."""
    line = same(rounded(nose.KIDNEY, [.014, .1, .016, .02, .04, .05, .05, .05, .1, .014], 6), 150)
    edge = [on_front(y, z) for z, y in line]
    cy, cz = .232, .594
    into = lambda k, d: [Vector((p.x + d, cy + (p.y - cy) * (1 - k / .19), cz + (p.z - cz) * (1 - k / .088))) for p in edge]
    both("kidney_lip", *skin([into(0, 0), into(.0006, .0012), into(.0030, .0050), into(.0050, .0140)]), "paint", "Aero", 60)
    both("kidney_frame", *skin([into(.0046, .0110), into(.0052, .0095), into(.0066, .0095), into(.0076, .0120), into(.0084, .040), into(.0094, .150)]), "trim", "Aero", 50)
    fx = lambda y, z: on_front(min(max(y, .055), .405), min(max(z, .53), .665)).x
    inner = [(y, z) for z, y in outset(line, -.0076)]
    if min(q[0] for q in inner) < min(y for _, y in line):
        inner = [(y, z) for z, y in outset(line, .0076)]
    at = lambda y, z, d: Vector((fx(y, z) + d, y, z))
    lo, hi = .500, .690
    clipped = lambda y0, y1: clip(clip(inner, (y0, hi), (y0, lo)), (y1, lo), (y1, hi))

    def within(y0, y1):
        q = [p for p in clipped(y0, y1)]
        return q if len(q) > 2 and max(p[0] for p in q) <= y1 + 1e-4 else [p for p in clip(clip(inner, (y0, lo), (y0, hi)), (y1, hi), (y1, lo))]
    # Closed pocket at the outer end and the shelf along the foot
    out = resample(within(.350, .45), .004)
    rows = lambda poly, stops: [[at(y, z, d) for y, z in outset(poly, g)] for d, g in stops]
    both("kidney_pocket", *skin(rows(out, ((.120, 0), (.020, 0), (.0185, -.0015), (.0185, -.0050), (.0230, -.0075))), True), "trim", "Aero", 40)
    pair_sheet("kidney_pocket_face", outset(out, -.0075), [], lambda y, z: at(y, z, .0230), "trim", "Aero", .012)
    ys = np.linspace(.050, .352, 40)
    foot = lambda y: min(p[1] for p in inner if abs(p[0] - y) < .012)
    both("kidney_shelf", *skin([[at(y, foot(y) - .001, .012), at(y, foot(y) + .0015, .016), at(y, .5370, .066), at(y, .5385, .072), at(y, .5380, .130)] for y in ys], False), "trim", "Aero", 40)
    # Uprights and the bar
    ceil = lambda y: max(p[1] for p in inner if abs(p[0] - y) < .012)
    for i, (y, w, d) in enumerate(((.1130, .0068, .0300), (.3470, .0045, .0230))):
        z0, z1 = foot(y), ceil(y)
        sec = [(-w, .004), (-w * .6, 0), (w * .2, 0), (w * 1.5, .012), (w * 1.7, .060), (-w * .8, .060)] if i == 0 else [(-w, .002), (-w * .5, 0), (w, 0), (w, .060), (-w, .060)]
        both(f"kidney_post{i + 1}", *skin([[at(y + a, z, d + e) for a, e in sec] for z in np.linspace(z0, z1, 8)], True, True), "trim", "Aero", 30)
    top, low = (lambda y: .5925 + .0055 * (y - .11) / .235), (lambda y: .5735 + .0060 * (y - .11) / .235)
    rows = []
    for y in np.linspace(.114, .346, 30):
        t, b = top(y), low(y)
        rows.append([at(y, z, d) for z, d in ((t, .0270), (t - .0012, .0245), (t - .0028, .0236), (b + .0028, .0236), (b + .0012, .0245), (b, .0270), (b + .001, .062), (t - .001, .062))])
    both("kidney_bar1", *skin(rows, True, True), "trim", "Aero", 30)
    # Folded strut under the bar
    path = [(.2470, .5745, .030), (.3000, .5400, .034), (.3030, .5365, .034), (.2960, .5335, .030), (.2600, .5200, .020)]
    both("kidney_strut", *skin([[at(y, z + h, d + e) for h, e in ((.0022, .001), (0, 0), (-.0022, .001), (-.0022, .030), (.0022, .030))] for y, z, d in path], True, True), "trim", "Aero", 30)
    # Cooler behind it
    for s, nm in SIDES:
        lay = lambda y, z, d, s=s: side_of(at(y, z, d + .118), s)
        bars(f"kidney_shutter_{nm}", inner, lay, np.arange(.512, .684, .0052), .0016, .010, "radiator", "Aero", .0010)
        lay = lambda y, z, d, s=s: side_of(at(y, z, d + .122), s)
        v, f = [], []
        for y in np.arange(.052, .400, .0045):
            n = len(v)
            v += [lay(y - .0004, .508, 0), lay(y + .0004, .508, 0), lay(y + .0004, .682, 0), lay(y - .0004, .682, 0)]
            f.append((n, n + 1, n + 2, n + 3))
        add(f"kidney_mesh_{nm}", v, f, "black_satin", "Aero")
    both("kidney_back", [at(y, z, .150) for y, z in inner] + [at(cy, cz, .150)], [(j, (j + 1) % len(inner), len(inner)) for j in range(len(inner))], "black", "Aero")
    y0 = .2215
    cs_badge("name_grille", lambda u, v, h: Vector((fx(y0 + u, .5845) + .0236 - h, -(y0 + u), .5840 + v + .026 * u)), .0132)


def front_badge(c, n, up):
    """Flat emblem on a low painted seat, so its outline stays an ellipse from below."""
    lo, hi = lift(c - up * .040, 0), lift(c + up * .040, 0)  # rests on the skin above and below
    up = (hi - lo).normalized()
    n = up.cross(Vector((0, 1, 0)))
    n = n if n.x < 0 else -n
    c = (lo + hi) / 2
    c = c + n * max((lift(c + up * v + Vector((0, u, 0)), 0) - c).dot(n) for v in np.linspace(-.040, .040, 15) for u in (0, .012, .024) if math.hypot(u, v) < .0405)
    flat = lambda u, v, h: c + Vector((0, -u, 0)) + up * v + n * (h + .0008 + .0032 * (1 - (u * u + v * v) / .0405 ** 2))  # slightly domed
    roundel("badge_front", flat, .0405)
    rows = []
    for g, h, w in ((1.03, -.0014, 0), (1.06, -.0020, .1), (1.16, -.0010, .8), (1.30, 0, 1)):
        rows.append([flat(x * .0405 * g, y * .0405 * g, h).lerp(lift(c + Vector((0, -x * .0405 * g, 0)) + up * y * .0405 * g, .0003 * (1 - w) - .0002), w) for x, y in ring(72, 1)])
    loft("badge_front_seat", rows, "paint", "Trim", True, angle=60)


def duct_blades(poly, ox):
    """One slanted strut in front of the upright fins of the cooler."""
    a, b = (.5880, .3720), (.7560, .2640)
    n = Vector((b[1] - a[1], a[0] - b[0])).normalized()
    rows = []
    for t in np.linspace(0, 1, 14):
        y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        rows.append([Vector((ox(y) + d, y + n.x * w, z + n.y * w)) for w, d in ((-.0035, .0135), (-.0012, .0110), (.0012, .0110), (.0035, .0135), (.0030, .080), (-.0030, .080))])
    both("duct_blade", *skin(rows, True, True), "trim", "Aero", 30)
    for s, nm in SIDES:
        v, f = [], []
        lo, hi = min(p[1] for p in poly) + .004, max(p[1] for p in poly) - .004
        for y in np.arange(min(p[0] for p in poly) + .02, max(p[0] for p in poly) - .02, .0062):
            n_ = len(v)
            v += [(ox(y) + .110, s * (y - .0008), lo), (ox(y) + .110, s * (y + .0008), lo), (ox(y) + .110, s * (y + .0008), hi), (ox(y) + .110, s * (y - .0008), hi)]
            f.append((n_, n_ + 1, n_ + 2, n_ + 3))
        add(f"duct_fins_{nm}", v, f, "radiator", "Aero")


def splitter():
    """Matt black lip: shallow in the middle, a step down under the intakes, then deep round the corner to the wheel arch."""
    plan = []  # distance along the lip: front face, then the flank
    for y in np.concatenate([np.linspace(0, .44, 24), np.linspace(.45, .53, 17), np.linspace(.545, .78, 18)]):
        plan.append(Vector((on_front(y, .200).x, y, 0)))
    for x in np.linspace(.215, .478, 24):
        plan.append(Vector((x, side_y(x, .205), 0)))
    plan = [p for i, p in enumerate(plan) if i == 0 or (p - plan[i - 1]).length > .004]
    path = [Vector((*p, 0)) for p in rounded_path([(p.x, p.y) for p in plan], .02, .008)]
    path = [p if 0 < i < len(path) - 1 else p for i, p in enumerate(path)]
    half_ = []
    for i, p in enumerate(path):
        t = (path[min(i + 2, len(path) - 1)] - path[max(i - 2, 0)]).normalized()
        n = Vector((-t.y, t.x, 0)) if i > 1 else Vector((-1, 0, 0))
        n = n if n.dot(Vector((-1, .6, 0))) > 0 else -n
        y, x = p.y, p.x
        step = ease((y - .452) / .062)
        back = ease((x - .20) / .25)
        zt = .1935 - .0010 * step - .0120 * ease((x - .34) / .14)
        zb = .1640 - .0290 * step - .0080 * ease((y - .52) / .25) + .0230 * back + .030 * ease((x - .44) / .038)
        zb = min(zb, zt - .004)
        e = 1 - .75 * ease((x - .40) / .078)
        out = (.0060 + .0020 * step) * e
        q = lambda d, z: Vector((x, y, z)) + n * d
        half_.append([q(-.030, zt + .010), q(-.003, zt + .0060), q(.0010, zt + .0030), q(out - .0010, zt), q(out, zt - .0020), q(out + .0035 * e, zb + .0060), q(out + .0020 * e, zb + .0010), q(out - .0030, zb), q(-.030, zb + .0030), q(-.075, zb + .010)])
    loft("front_splitter", [[side_of(p, -1) for p in r] for r in half_[::-1][:-1]] + half_, "lip_matt", "Aero", False, False, 32)
    band_ = []  # gloss black between the lip and the lower intake
    for y in np.linspace(-.474, .474, 60):
        x = on_front(abs(y), .200).x
        band_.append([Vector((x + .004, y, .2085)), Vector((x - .0012, y, .2065)), Vector((x - .0022, y, .2040)), Vector((x - .0018, y, .1900))])
    loft("front_splitter_band", band_, "trim", "Aero", False, False, 40)
    rows = []
    for y in np.linspace(0, .840, 40):  # undertray, set back
        x = on_front(min(y, .80), .190).x + .045 + .05 * ease((y - .74) / .10)
        rows.append([Vector((x, y, .1800)), Vector((x + .004, y, .1480)), Vector((x + .030, y, .1360)), Vector((max(.60, x + .05), y, .1380))])
    loft("front_undertray", [[side_of(p, -1) for p in r] for r in rows[::-1][:-1]] + rows, "black_satin", "Aero", False, False, 40)


def finish():
    """Parts that only change their material."""
    for n in ("headlight_shroud", "headlight_unit2_frame", "headlight_rays"):
        recolour(n, "lamp_dusk")  # dark inlays of the Shadowline lamps, standard on the CS
    recolour("roof", "carbon", True) if bpy.data.objects.get("roof") else None
    recolour("mirror_cap", "carbon", True)
    recolour("mirror_shell", "carbon", True)
    recolour("mirror_wing", "carbon", True)


def lower():
    """The whole car except its wheels sinks by 8 mm."""
    wheels = set(bpy.data.collections["Wheels"].objects)
    for o in bpy.data.objects:
        if o.parent is None and o not in wheels:
            o.location.z -= DROP
