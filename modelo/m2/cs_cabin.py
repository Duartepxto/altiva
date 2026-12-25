"""Cabin parts of the M2 CS that replace those of the M2: carbon bucket seats, open carbon console, Alcantara wheel, lit door plates.

Read in BMW's photographs of the CS (numbers 252 to 256 and 274 to 280 of medidas/cs_cams.py's album)."""
import bpy
import numpy as np
from mathutils import Vector

import interior
import lining
import seats
from badges import cs_badge, cs_letters
from cs_body import WEAVE, recolour, remove
from fit import *  # noqa: F403
from kit import *  # noqa: F403

# Front seat, back part. All tables run over the height z: middle line x, half width, half width of the quilted middle, depth of the bolsters
LEAN = [(.440, 2.432), (.560, 2.462), (.645, 2.486), (.730, 2.512), (.810, 2.538), (.880, 2.562), (.960, 2.590), (1.050, 2.620), (1.150, 2.648), (1.270, 2.676)]
SIDE = [(.440, .205), (.480, .236), (.560, .260), (.700, .274), (.820, .280), (.880, .276), (.920, .262), (.960, .236), (1.000, .200), (1.040, .163), (1.080, .137), (1.130, .121), (1.200, .110), (1.240, .098), (1.262, .074), (1.270, .050)]
MIDDLE = [(.440, .098), (.600, .110), (.750, .122), (.880, .124), (.970, .108), (1.27, .10)]
DEEP = [(.440, .040), (.500, .070), (.600, .098), (.720, .104), (.800, .092), (.860, .068), (.920, .052), (1.000, .042), (1.060, .032), (1.27, .020)]
SHOULDER, NECK, TOP = .848, .972, 1.270
HOLE = [(.050, .986), (.098, .994), (.126, 1.014), (.116, 1.034), (.056, 1.024)]
at_ = lambda t: lambda z: float(np.interp(z, [p[0] for p in t], [p[1] for p in t]))
lean, side, middle, deep = at_(LEAN), at_(SIDE), at_(MIDDLE), at_(DEEP)
band_ = lambda z: float(np.interp(z, (.84, .90, 1.0, 1.10, 1.27), (.050, .050, .038, .030, .022)))  # width of the blue edge
RIBS = np.linspace(.500, .945, 9)


def front(y, z):
    """Height of the cover over the middle plane of the back."""
    a, w, e, d = abs(y), side(z), middle(z), deep(z)
    if a < e:
        h = .008 * (1 - (a / e) ** 2)
        for r in RIBS if z < NECK else ():
            h -= .0042 * math.exp(-((z - r) / .0045) ** 2)
    else:
        t = min(1, (a - e) / max(w - e, 1e-4))
        h = d * ease(t / .62) * (1 - .18 * ease((t - .62) / .30))
        h -= .030 * min(1, (w - e) / .13) ** 2 * max(0, (t - .82) / .18) ** 2
        if z < SHOULDER + .02:
            h -= .0050 * math.exp(-((t - .56) / .022) ** 2)
        h -= .0050 * math.exp(-((z - SHOULDER) / .005) ** 2)
        if z > SHOULDER:
            h -= .0035 * math.exp(-((w - a - band_(z)) / .0040) ** 2)
    return h - .0060 * math.exp(-((a - e) / .0050) ** 2) * (z < NECK + .02)


def rear(y, z):
    """The shell behind it."""
    a, w = abs(y), side(z)
    end = max(0, 1 - max(0, (z - 1.150) / (TOP - 1.150)) ** 4) ** .5
    t = float(np.interp(z, (.44, .60, .85, 1.0, 1.10, 1.27), (.075, .075, .062, .050, .046, .040)))
    return front(w, z) - .003 - t * end * max(0, 1 - (a / w) ** 7) ** .5


def seat_frame(y0):
    def lay(y, z, h=0.):
        t = Vector((lean(z + .01) - lean(z - .01), 0, .02)).normalized()
        return Vector((lean(z), y0 + y, z)) + Vector((-t.z, 0, t.x)) * h
    return lay


def edge_line(f, z0, z1, n=60):
    return [(f(z), z) for z in np.linspace(z0, z1, n)]


def back(tag, y0, out):
    lay = seat_frame(y0)
    F = lambda y, z: lay(y, z, front(y, z))
    step = .0075
    name = lambda n: f"seat_back_{n}_{tag}"
    mir = lambda q: [(-y, z) for y, z in reversed(q)]
    hole = resample(rounded(HOLE, [.008, .008, .010, .008, .008], 5), .004)
    # Quilted middle, then the piece that runs up round the head
    e = edge_line(middle, .445, NECK)
    sheet(name("cover"), resample(e + mir(e), .006), [], F, "leather", COL, step)
    line = lambda z: side(z) - band_(z)
    up = edge_line(middle, SHOULDER, NECK, 20)[::-1] + edge_line(line, SHOULDER, 1.262, 70)
    sheet(name("yoke"), resample(up + mir(up), .006), [hole, mir(hole)], F, "leather", COL, step)
    ridge = lambda z: middle(z) + .56 * (side(z) - middle(z))
    for s, nm in SIDES:
        f = lambda q, s=s: [(s * y, z) for y, z in q][::s]
        rows = []
        for z in np.concatenate([np.linspace(SHOULDER, 1.24, 120), np.linspace(1.243, TOP, 14)]):
            a, b = line(min(z, 1.262)), side(z)
            rows.append([F(s * (a + (b - a) * t), min(z, 1.262 + .008 * t)) for t in np.linspace(0, 1, 12)])
        loft(name(f"edge{nm}"), rows, "leather_blue", COL, angle=70)
        q = edge_line(middle, .445, SHOULDER) + edge_line(ridge, .445, SHOULDER)[::-1]
        sheet(name(f"bolster_in{nm}"), resample(f(q), .006), [], F, "alcantara", COL, step)
        q = edge_line(ridge, .445, SHOULDER) + edge_line(side, .445, SHOULDER)[::-1]
        sheet(name(f"bolster{nm}"), resample(f(q), .006), [], F, "leather", COL, step)
        for k, g in ((0, .010), (1, .017)):
            stitch(name(f"piping{nm}{k}"), [F(s * (ridge(z) + g), z) + Vector((-.0005, 0, 0)) for z in np.linspace(.47, SHOULDER - .012, 140)], .0040, .0020, .00042, "stitch")
        stitch(name(f"edge_stitch{nm}"), [F(s * (line(z) + .006), z) + Vector((-.0006, 0, 0)) for z in np.linspace(SHOULDER + .01, 1.245, 160)], .0034, .0018, .00038, "stitch")
        # Openings beside the badge: a satin lined tunnel through seat and shell
        h_ = f(hole)
        rows = [[lay(y, z, front(y, z) + d) for y, z in outset(h_, g)] for g, d in ((.0050, .0004), (.0030, .0034), (.0002, .0030), (-.0012, -.004))]
        rows += [[lay(y, z, front(y, z) * (1 - t) + rear(y, z) * t) for y, z in outset(h_, -.0012)] for t in (.4, .8)] + [[lay(y, z, rear(y, z) + d) for y, z in outset(h_, g)] for g, d in ((-.0012, 0), (.0010, -.0016), (.0040, -.0004))]
        loft(name(f"window{nm}"), rows, "chrome_satin", COL, True, angle=45)
    # Red wedge beside the ribs, on the door side
    zs = np.linspace(.610, .842, 40)
    w = lambda z: .034 * ((z - .610) / .232) ** 1.3 + .0015
    q = [(out * (middle(z) + .004), z) for z in zs] + [(out * (middle(z) + .004 + w(z)), z) for z in zs[::-1]]
    sheet(name("accent"), resample(q[::out], .005), [], lambda y, z: lay(y, z, front(y, z) + .0012), "leather_red", COL, .005)
    for i, r in enumerate(RIBS):
        for k in (-.0045, .0045):
            stitch(name(f"quilt{i}{k:+.4f}"), [F(y, r + k) + Vector((-.0005, 0, 0)) for y in np.linspace(-middle(r) * .93, middle(r) * .93, 40)], .0034, .0018, .00038, "stitch")
    # Carbon shell
    o = edge_line(side, .445, TOP, 120)
    sheet(name("shell"), resample(o + mir(o), .006), [hole, mir(hole)], lambda y, z: lay(y, z, rear(y, z)), "carbon", COL, .010)
    drape(name("shell"), lambda p: (p.y, p.z))
    loft(name("shell_foot"), [[lay(y, .446, front(y, .446) * (1 - t) + rear(y, .446) * t) for y in np.linspace(-.204, .204, 40)] for t in (0, 1)], "black", COL)
    # Head pad
    rows = []
    for z, hw, t in ((1.036, .034, .006), (1.041, .056, .022), (1.052, .069, .033), (1.080, .077, .040), (1.130, .081, .043), (1.185, .078, .043), (1.225, .070, .038), (1.245, .058, .028), (1.255, .040, .014), (1.258, .020, .004)):
        rows.append([lay(hw * math.copysign(abs(a) ** .42, a), z, .012 + (t if b > 0 else .014) * math.copysign(abs(b) ** .42, b)) for a, b in ring(64, 1)])
    loft(f"seat_head_{tag}", rows, "leather", COL, True, True, 80)
    for s in (-1, 1):
        stitch(f"seat_head_stitch_{tag}{s}", [lay(s * hw * .80, z, .0126 + t) for z, hw, t in ((1.052, .069, .033), (1.080, .077, .040), (1.130, .081, .043), (1.185, .078, .043), (1.225, .070, .038))], .0040, .0020, .0004, "stitch")
    # Lit badge between the openings
    b = lambda y, z, h=0.: lay(y, z, front(0, .99) + .006 + h)
    q = resample(rounded([(-.050, .988), (.050, .988), (.043, 1.022), (-.043, 1.022)], .004, 5), .004)
    loft(f"seat_badge_rim_{tag}", [[b(*p, h) for p in outset(q, g)] for g, h in ((.0030, -.0100), (.0024, .0010), (.0010, .0022), (-.0008, .0018), (-.0014, .0006))], "black_satin", COL, True, angle=50)
    sheet(f"seat_badge_plate_{tag}", outset(q, -.0012), [], lambda y, z: b(y, z, .0008), "trim", COL, .008)
    cs_letters(f"seat_badge_{tag}", lambda u, v, h: b(-u, 1.005 + v, .0008 + h), .0150, COL, .0009, "trim", "glow_cs")


def drape(name, fn):
    """Lays the weave in one piece over a curved part."""
    o = bpy.data.objects[name]
    uv_set(o, lambda i: tuple(k / WEAVE for k in fn(o.data.vertices[i].co)))


# ---------------------------------------------------------------- cushion
RISE = [(1.925, .440), (1.932, .462), (1.950, .484), (1.985, .496), (2.030, .497), (2.120, .482), (2.250, .455), (2.360, .438), (2.470, .430)]
BROAD = [(1.925, .165), (1.935, .200), (1.960, .228), (2.010, .246), (2.100, .258), (2.250, .264), (2.400, .260), (2.470, .240)]
rise, broad = at_(RISE), at_(BROAD)
SEAM = .132
RIBS_C = np.linspace(2.125, 2.420, 6)


def top_(y, x, out):
    """Height of the cushion; the side by the tunnel has the tall bolster."""
    a, w = abs(y), broad(x)
    tall = .080 if y * out < 0 else .040
    d = tall * float(np.interp(x, (1.93, 2.00, 2.12, 2.22, 2.34, 2.47), (.05, .22, .82, 1.0, .86, .45)))
    t = min(1, max(0, (a - SEAM) / (w - SEAM)))
    z = rise(x) + d * ease(t / .70) - .026 * max(0, (t - .78) / .22) ** 2
    nose = math.exp(-((x - 1.990) / .052) ** 4) * math.exp(-(a / .052) ** 4)
    z += .014 * nose
    if a < SEAM and x > 2.085:
        for r in RIBS_C:
            z -= .0038 * math.exp(-((x - r) / .0045) ** 2)
    z -= .0052 * math.exp(-((a - SEAM) / .0045) ** 2) * ease((x - 2.04) / .05)
    if a < SEAM + .01:
        z -= .0050 * math.exp(-((x - 2.085 - .35 * max(0, a - .06)) / .0045) ** 2)
    return z


def base_cushion(tag, y0, out):
    P = lambda x, y, h=0.: Vector((x, y0 + y, top_(y, x, out) + h))
    name = lambda n: f"seat_cushion_{n}_{tag}"
    xs = np.linspace(1.925, 2.470, 80)
    step = .0075
    cut = lambda y: 2.085 + .35 * max(0, abs(y) - .06)
    ins = resample(rounded([(1.940, -.026), (1.940, .026), (2.045, .020), (2.045, -.020)], .008, 5), .004)
    # Front part with the carbon insert, quilted middle, bolsters
    a = [(x, broad(x)) for x in xs if x < 1.975] + [(1.985, .225), (2.030, .180), (cut(SEAM), SEAM)] + [(cut(y), y) for y in np.linspace(SEAM, 0, 16)[1:]]
    a = a + [(x, -y) for x, y in reversed(a[:-1])]
    sheet(name("nose"), resample(a, .006), [ins], P, "leather", COL, step)
    q = [(cut(y), y) for y in np.linspace(SEAM, -SEAM, 24)] + [(2.465, -SEAM), (2.465, SEAM)]
    sheet(name("cover"), resample(q, .006), [], P, "leather", COL, step)
    for s, nm in SIDES:
        inner = s * out < 0
        q = [(1.975, broad(1.975))] + [(x, broad(x)) for x in xs if x > 1.976] + [(2.465, SEAM), (cut(SEAM), SEAM), (2.030, .180), (1.985, .225)]
        q = [(x, s * y) for x, y in q][::s]
        slot = [resample(rounded([(2.135, s * .178), (2.250, s * .172), (2.292, s * .196), (2.275, s * .214), (2.160, s * .210)][::s], .010, 5), .004)] if inner else []
        sheet(name(f"bolster{nm}"), resample(q, .006), slot, P, "alcantara" if inner else "leather", COL, step)
        if slot:
            loft(name("slot"), [[P(x, y, h) for x, y in outset(slot[0], g)] for g, h in ((.0060, .0006), (.0036, .0040), (.0004, .0030), (-.0010, -.0060), (-.0016, -.040))], "leather", COL, True, angle=50)
            sheet(name("slot_floor"), outset(slot[0], -.0014), [], lambda x, y: P(x, y, -.036), "black", COL, .02)
        # Leather roll along the outer edge
        line = [P(x, s * (broad(x) - .016), .0008) for x in np.linspace(1.96, 2.45, 90)]
        stitch(name(f"piping{nm}"), line, .0040, .0020, .00042, "stitch")
        stitch(name(f"piping2{nm}"), [p + Vector((0, -s * .007, .0016)) for p in line], .0040, .0020, .00042, "stitch")
    # Insert: a sunk carbon plate in a rolled leather collar
    loft(name("insert_rim"), [[P(x, y, h) for x, y in outset(ins, g)] for g, h in ((.0060, -.0005), (.0045, .0050), (.0010, .0056), (-.0010, .0020), (-.0014, -.0060))], "leather", COL, True, angle=60)
    sheet(name("insert"), outset(ins, -.0008), [], lambda x, y: P(x, y, -.0010), "carbon", COL, .006)
    for i, r in enumerate(RIBS_C):
        for k in (-.0045, .0045):
            stitch(name(f"quilt{i}{k:+.4f}"), [P(r + k, y, .0005) for y in np.linspace(-SEAM * .94, SEAM * .94, 40)], .0034, .0018, .00038, "stitch")
    # Sides: leather roll, then the carbon tub
    rim = [(x, broad(x)) for x in xs]
    rim = resample(rim + [(x, -y) for x, y in reversed(rim)], .008)
    c = (2.20, 0)
    ring_ = lambda k, dz: [Vector((c[0] + (x - c[0]) * k, y0 + y * k, top_(y, x, out) + dz)) for x, y in rim]
    level = lambda k, z: [Vector((c[0] + (x - c[0]) * k, y0 + y * k, z(x))) for x, y in rim]
    drop = lambda x: rise(x) - .042
    loft(name("roll"), [ring_(1, 0), ring_(1.012, -.008), ring_(1.012, -.022), level(1.004, lambda x: drop(x) + .006), level(.985, drop)], "leather", COL, True, angle=80)
    loft(name("shell"), [level(.988, lambda x: drop(x) + .002), level(.990, lambda x: drop(x) - .010), level(.960, lambda x: drop(x) - .055), level(.880, lambda x: max(.300, drop(x) - .100)), level(.60, lambda x: max(.290, drop(x) - .115)), level(.01, lambda x: .290)], "carbon", COL, True, angle=50)


def bucket(tag, y0):
    out = 1 if y0 > 0 else -1
    back(tag, y0, out)
    base_cushion(tag, y0, out)
    seats.base(tag, y0, out)
    remove(f"seat_tip_tab_{tag}")


def belts(standard):
    """The M belts: the standard webbing with three fine lines near one edge."""
    standard()
    for s, nm in SIDES:
        o = bpy.data.objects[f"belt_{nm}"]
        v = [p.co.copy() + o.location for p in o.data.vertices]
        rows = [v[i:i + 6] for i in range(0, len(v) - 5, 6)]
        for k, m in enumerate(("m_light", "m_blue", "m_red")):
            t0 = .14 + .036 * k
            for face, (a, b, n0) in enumerate(((1, 2, 5), (5, 4, 1))):
                strip = [[r[a].lerp(r[b], t) + (r[a] - r[n0]).normalized() * .0003 for t in (t0, t0 + .030)] for r in rows]
                loft(f"belt_line{k + 1}{face}_{nm}", strip, m, COL)


# ---------------------------------------------------------------- console
def console(standard):
    """One carbon body: open tray with the charging pad ahead of the selector, no cup holders."""
    standard()
    for p in ("console_shutter", "cup_", "console_deck", "console_socket", "console_usb", "trim_console"):
        remove(p)
    recolour("console_side", "carbon")
    recolour("console_rail", "carbon")
    recolour("console_tray_back", "carbon")
    C = interior.C
    out = resample(rounded([(1.948, -.119), (1.948, .119), (2.060, .1170), (2.292, .108), (2.292, -.108), (2.060, -.1170)], .004, 4), .008)
    hole = [(2.172 - v, u) for u, v in rounded(interior.PLATE, .010, 6)]
    pad = resample(rounded([(1.962, -.070), (1.962, .070), (2.050, .070), (2.050, -.070)], .008, 5), .006)
    sheet("trim_console", out, [hole, pad], lambda x, y: C(x, y, .0010), "carbon", COL, .010)
    loft("trim_console_edge", [[C(*p, h) for p in outset(out, g)] for g, h in ((0, .0010), (.0020, -.0008), (.0030, -.014))], "carbon", COL, True)
    loft("charge_pad_rim", [[C(*p, h) for p in outset(pad, g)] for g, h in ((.0010, .0008), (.0006, .0024), (-.0010, .0022), (-.0016, -.0040))], "black_satin", COL, True, angle=50)
    sheet("charge_pad", outset(pad, -.0014), [], lambda x, y: C(x, y, -.0030), "rubber", COL, .01)
    m = lambda u, v: C(2.006 - v, u, -.0026)
    ribbons("charge_mark", [[(-.016, -.008), (.016, -.008), (.016, .008), (-.016, .008), (-.016, -.008)], [(-.004, 0), (.004, 0)]], m, .0012, "mark_dim", COL, .003)
    loft("console_front_step", [[C(1.9485, y, .0004), Vector((1.944, y, .590))] for y in np.linspace(-.118, .118, 8)], "carbon", COL)


def armrest():
    """Short leather lid with the red letters over the front of an open carbon tray."""
    zt = lambda x: float(np.interp(x, (2.29, 2.36, 2.50, 2.645), (.6330, .6370, .6330, .6180)))
    wide = lambda x: float(np.interp(x, (2.294, 2.40, 2.60, 2.645), (.1080, .1080, .0960, .0880)))
    xs = np.linspace(2.294, 2.645, 24)
    o = [(x, wide(x)) for x in xs]
    o = resample(rounded(o + [(x, -y) for x, y in reversed(o)], [.002] + [.05] * 22 + [.022, .022] + [.05] * 22 + [.002], 5), .007)
    i_ = [(x, wide(x) - .0190) for x in np.linspace(2.300, 2.622, 20)]
    i_ = resample(rounded(i_ + [(x, -y) for x, y in reversed(i_)], [.004] + [.05] * 18 + [.012, .012] + [.05] * 18 + [.004], 5), .007)
    T = lambda x, y, h=0.: Vector((x, y, zt(x) + h))
    sheet("trim_tray", outset(o, -.0030), [outset(i_, .0020)], T, "carbon", COL, .007)
    loft("trim_tray_edge", [[T(*p, h) for p in outset(o, g)] for g, h in ((-.0030, 0), (-.0008, -.0010), (0, -.0036), (.0060, -.030), (.0120, -.055))], "carbon", COL, True, angle=50)
    loft("trim_tray_wall", [[T(*p, h) for p in outset(i_, g)] for g, h in ((.0020, 0), (.0004, -.0010), (0, -.0030), (-.0060, -.095))], "carbon", COL, True, angle=50)
    sheet("tray_floor", outset(i_, -.0056), [], lambda x, y: T(x, y, -.092), "rubber", COL, .02)
    for k in range(7):
        y = -.054 + .018 * k
        slab(f"tray_rib{k + 1}", [(2.400, y - .0012), (2.596, y - .0012), (2.596, y + .0012), (2.400, y + .0012)], "z", .5300, .5445, "rubber", COL, .0005)
    # Lid: flat top, then it rolls down into the tray
    sec = [(2.300, .6280), (2.2985, .6420), (2.3030, .6490), (2.3140, .6520), (2.3500, .6540), (2.3760, .6500), (2.3930, .6380), (2.4010, .6150), (2.4030, .5850), (2.3960, .5790), (2.3860, .5860)]
    c = curve([Vector((x, 0, z)) for x, z in sec], 5)
    rows = []
    for t in np.concatenate([[-1, -.985, -.95], np.linspace(-.90, .90, 21), [.95, .985, 1]]):
        g = .0085 * max(0, (abs(t) - .90) / .10) ** 2.2
        k = Vector((2.345, 0, .612))
        rows.append([p + (k - p).normalized() * g + Vector((0, .0820 * t, 0)) for p in c])
    loft("armrest_lid", rows, "leather", COL, True, True, 80)
    top = lambda u, v, h: Vector((2.338 - v, u, float(np.interp(2.338 - v, [p[0] for p in sec[2:7]], [p[1] for p in sec[2:7]])) + h + .0003))
    cs_letters("armrest_badge", top, .0175, COL, .0005, "leather", "badge_red")
    raised("tray_usb", box(-.022, -.010, .022, .010, .003), -.002, .0030, "trim", .001, frame((2.4040, 0, .5620), (1, 0, .05)))
    for k in (-.008, .006):
        raised(f"tray_usb_port{k:+.3f}", box(k - .0016, -.0045, k + .0032, .0045, .0012), .002, .0034, "black", .0002, frame((2.4040, 0, .5620), (1, 0, .05)))
    # Leather end behind the tray
    loft("armrest_end", [[Vector((x, y * k, z)) for x, z, k in ((2.634, .5900, .97), (2.642, .6170, .97), (2.650, .6200, 1), (2.662, .6120, 1), (2.6660, .5800, 1.02), (2.6660, .540, 1.02))] for y in np.linspace(-.122, .122, 24)], "leather", COL, angle=60)
    interior.console_end()


# ---------------------------------------------------------------- doors and sills
def fittings(standard):
    def made(nm, s, P):
        standard(nm, s, P)
        for p in ("door_pattern_ground_", "door_pattern_m_glow_red_", "door_pattern_m_glow_blue_", "door_pattern_m_glow_ice_"):
            remove(p + nm)
        recolour(f"trim_door_{nm}", "soft_plastic")
        recolour(f"trim_door_face_{nm}", "soft_plastic")
        R = lambda x, z, h=0.: P(x + lining.DX, z, h)
        base = min(R(x, z).y * s for x, z in ((1.94, .66), (2.04, .74), (1.94, .73), (2.10, .66)))
        flat = lambda x, z, h=0.: Vector((x + lining.DX, s * (base - .0012 - h), z))
        q = resample(rounded([(1.902, .744), (2.052, .753), (2.140, .651), (1.920, .651)], [.016, .012, .010, .016], 5), .005)
        q = q if s > 0 else q[::-1]
        loft(f"door_pattern_rim_{nm}", [[flat(*p, h) for p in outset(q, g)] for g, h in ((.0030, -.030), (.0028, .0002), (.0014, .0016), (-.0002, .0010), (-.0004, 0))], "soft_plastic", COL, True, angle=50)
        sheet(f"door_pattern_ground_{nm}", q, [], lambda x, z: flat(x, z), "carbon_matt", COL, .008)
        cs_letters(f"door_pattern_letters_{nm}", lambda u, v, h: flat(2.012 + s * u, .7010 + v, h), .0390, COL, .0006, "glow_cs")
    return made


def sills(standard):
    """Black tread plates with the name and two boxes in a red outline."""
    standard()
    remove("sill_plate")
    remove("sill_badge")
    for s, nm in SIDES:
        read = lambda u, v, h=0., s=s: Vector((2.180 - s * u, s * .772 - s * v, .3050 - .10 * abs(v) + h))
        plaque(f"sill_plate_{nm}", rounded([(-.320, -.0170), (.320, -.0170), (.320, .0170), (-.320, .0170)], .003, 5), [], read, .0020, "trim", COL, .02)
        cs_badge(f"sill_badge_{nm}", lambda u, v, h: read(u, v, .0020 + h), .0170, COL, .0005, "trim", "glow_cs")
        for k, (a, b) in enumerate(((-.290, -.066), (.064, .290))):
            ribbons(f"sill_box{k + 1}_{nm}", [[(a, -.0062), (b, -.0062), (b + .0036, .0062), (a, .0062), (a, -.0062)]], lambda u, v: read(u, v, .0024), .0009, "glow_cs", COL, .0006)


def install():
    """Called before the cabin is built."""
    seats.bucket = bucket
    keep = seats.belts
    seats.belts = lambda: belts(keep)
    c, f, l_ = interior.console, lining.fittings, lining.sills
    interior.armrest = armrest
    interior.console = lambda: console(c)
    lining.fittings, lining.sills = fittings(f), lambda: sills(l_)


def finish():
    """Parts of the standard cabin that only change their material."""
    recolour("trim_dash", "carbon")
    recolour("trim_dash_line", "chrome_satin")
    drape("trim_dash", lambda p: (p.y, p.z - p.x))
    recolour("trim_wheel", "carbon")
    recolour("steering_wheel_rim", "alcantara")
    recolour("steering_wheel_mark", "red_leather")
    recolour("vent_centre_mesh", "glow_dim")
    recolour("vent_centre_mesh_base", "black")
