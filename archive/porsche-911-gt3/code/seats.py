"""Sports seat in one piece: high back with built-in headrest, shoulder wings, suede middle and leather sides."""
import math

import bpy
import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from surface import pchip

COL, Y = "Interior", .365

# Centre line of the seat from the front lip to the top: x, z, half width, how far the sides come forward
PATH = np.array([(2.070, .262, .226, .002), (2.042, .305, .236, .008), (2.066, .352, .246, .026), (2.180, .345, .260, .056), (2.340, .318, .266, .080), (2.470, .310, .262, .088),
                 (2.556, .352, .250, .092), (2.612, .450, .246, .098), (2.656, .570, .252, .104), (2.692, .680, .262, .104), (2.716, .760, .266, .094), (2.736, .830, .246, .070),
                 (2.754, .890, .200, .040), (2.774, .955, .164, .022), (2.796, 1.030, .146, .016), (2.814, 1.090, .126, .012), (2.824, 1.122, .100, .008)])
_K = np.linspace(0, len(PATH) - 1, 1400)
_P = np.stack([pchip(np.arange(len(PATH), dtype=float), PATH[:, i], _K) for i in range(4)], 1)
_S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_P[:, :2], axis=0).T))])
END = float(_S[-1])
at_z = lambda z: float(np.interp(z, _P[600:, 1], _S[600:]))  # arc length at a height of the backrest
CREASE = float(np.interp(6.0, _K, _S))
ARCH, NOTCH, WING = at_z(.812), at_z(.905), at_z(.640)
g = lambda d, w: math.exp(-(d / w) ** 2)
smooth = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0), 1))


def spine(s):
    i = min(max(np.searchsorted(_S, s), 3), len(_S) - 4)
    x, z, w, d = (float(np.interp(s, _S, _P[:, k])) for k in range(4))
    t = Vector((_P[i + 3, 0] - _P[i - 3, 0], _P[i + 3, 1] - _P[i - 3, 1])).normalized()
    return x, z, w, d, Vector((-t.y, 0, t.x))


def pos(s, u, off):
    """u runs from -1 to 1 across the seat, off is the distance towards the driver."""
    x, z, w, d, n = spine(s)
    return Vector((x, Y + u * w, z)) + n * (d * abs(u) ** 2.4 + off)


def half(s):
    """Half width of the suede middle in metres; ends in a flat arch below the headrest."""
    b = .162 if s < CREASE else .150 - .022 * smooth((s - CREASE) / (ARCH - CREASE))
    r = ARCH - s
    return 0. if r <= 0 else b * min(1, (1 - max(0, 1 - r / .060) ** 2.6) ** .5)


def u_seam(s):
    """Half width of the U-shaped seam inside the suede."""
    r = s - (CREASE + .115)
    return 0. if r <= 0 or s > at_z(.700) else .112 * min(1, (1 - max(0, 1 - r / .10) ** 2.4) ** .5)


neck_line = lambda y: NOTCH - (.200 - y) * .80   # seam from the notch down to the corner of the suede
wing_line = lambda y: WING - (y - .140) * .75    # lower edge of the shoulder wing


def relief(s, u):
    """Height of the upholstery above the shell line."""
    w = spine(s)[2]
    y, b = abs(u) * w, half(s)
    fold = .020 * g(s - CREASE, .018)
    lip = min(1, max(0, w - y) / .036, (END - s) / .034, s / .030)
    if y < b - 1e-6:
        e = min(1, (b - y) / .018, (ARCH - s) / .018 if s > ARCH - .018 else 1)
        h = .009 + .008 * (1 - (1 - e) ** 2) ** .5
        if s < CREASE:
            h -= sum(.0060 * g(s - p, .0060) for p in (CREASE - .165, CREASE - .300)) - .003 * math.cos(y / b * 1.5)
        q = u_seam(s)
        if q > 0:
            h -= .0032 * g(y - q, .0042)
    else:
        e = min(1, max(0, y - b) / .016) if b > 0 else 1
        h = .010 + .008 * (1 - (1 - e) ** 2) ** .5
        if b > 0:
            h += .012 * math.sin(math.pi * min(1, max(0, y - b) / max(w - b, .01))) ** 1.2 * smooth((ARCH + .03 - s) / .10)
        if y > .085 and s > CREASE:
            h -= .0062 * g((s - neck_line(y)) * .78, .0050) * smooth((y - .085) / .02)
            k = s - wing_line(y)
            h += .0075 * smooth(k / .010) * smooth((neck_line(y) - s) / .03) * smooth((y - .150) / .02)  # the wing lies on top
        if s > ARCH:
            h += .010 * smooth((s - ARCH) / .10)
    # Leather is never perfectly flat
    h += .0004 * math.sin(23 * s + 5 * u) * math.sin(7 * u + 11 * s)
    return h - fold - (h + .030) * (1 - (1 - (1 - max(lip, 0)) ** 2) ** .5)


def on(s, y, up=0.):
    u = y / spine(s)[2]
    return pos(s, u, relief(s, u) + up)


def rows_of():
    keys = [0, .03, CREASE, END - .034, END]
    return np.concatenate([np.linspace(keys[0], keys[1], 7)[:-1], np.linspace(keys[1], keys[2], 74)[:-1], np.linspace(keys[2], keys[3], 132)[:-1], END - .034 * (1 - np.linspace(0, 1, 9)) ** 1.6])


def upholstery():
    ss = rows_of()
    q = np.concatenate([np.linspace(0, .16, 6)[:-1], np.linspace(.16, .74, 18)[:-1], 1 - .26 * (1 - np.linspace(0, 1, 11)) ** 1.6])
    v, f, k = [], [], len(q)
    for s in ss:
        w, b = spine(s)[2], half(s)
        for sd in (-1, 1):
            v += [pos(s, sd * (b + (w - b) * a) / w, relief(s, sd * (b + (w - b) * a) / w * (1 if a > 0 else 1.00001))) for a in q]
    for i in range(len(ss) - 1):
        for o in (0, k):
            f += [(2 * k * i + o + j, 2 * k * i + o + j + 1, 2 * k * (i + 1) + o + j + 1, 2 * k * (i + 1) + o + j) for j in range(k - 1)]
    add("seat_body", v, f, "leather", COL, 80)
    a = np.concatenate([-1 + .14 * np.linspace(0, 1, 6) ** 1.5, np.linspace(-.86, .86, 45)[1:-1], 1 - .14 * np.linspace(1, 0, 6) ** 1.5])
    for name, rows in (("seat_cushion", ss[ss <= CREASE]), ("seat_insert", np.concatenate([ss[(ss >= CREASE - .006) & (ss < ARCH - .001)], [ARCH - .0008]]))):
        loft(name, [[pos(s, half(s) * t / spine(s)[2], relief(s, half(s) * t / spine(s)[2] * .99999)) for t in a] for s in rows], "alcantara", COL, angle=80)
    # Back and sides: a padded cover that closes the seat behind
    us = np.linspace(-1, 1, 45)
    bulge = lambda s, u: (1 - abs(u) ** 2.6) * (.030 + .030 * smooth((s - CREASE) / .2) * smooth((END - s) / .10)) if s > CREASE else (1 - abs(u) ** 4) * .010
    loft("seat_back", [[pos(s, u, -.030 - bulge(s, u)) for u in us] for s in np.linspace(.002, END - .001, 100)], "leather", COL, angle=70)
    rim = [pos(s, -1, -.029) for s in np.linspace(.002, END - .001, 120)] + [pos(END - .001, u, -.029) for u in np.linspace(-1, 1, 24)[1:-1]] + [pos(s, 1, -.029) for s in np.linspace(END - .001, .002, 120)]
    tube("seat_rim_piping", rim, .0028, "piping", COL, 8)


def seams():
    side = [s for s in np.linspace(CREASE + .012, ARCH - .0010, 110)]
    edge = [on(s, half(s) * 1.0001, -.0030) for s in side]
    other = [on(s, -half(s) * 1.0001, -.0030) for s in side]
    tube("seat_piping", edge + other[::-1], .0020, "piping", COL, 8)
    for sd, tag in ((-1, "A"), (1, "B")):
        tube(f"seat_piping_cushion_{tag}", [on(s, sd * half(s) * 1.0001, -.0030) for s in np.linspace(.035, CREASE - .015, 70)], .0020, "piping", COL, 8)
        for k in (.030, .0365):  # twin seam along the outer edge, all the way round the headrest
            stitches(f"seat_stitch_edge_{tag}{int(k * 1e4)}", [on(s, sd * (spine(s)[2] - k), .0006) for s in np.linspace(CREASE + .05, END - k, 170)], .0013)
            stitches(f"seat_stitch_cushion_{tag}{int(k * 1e4)}", [on(s, sd * (spine(s)[2] - k), .0006) for s in np.linspace(.05, CREASE - .03, 80)], .0013)
        stitches(f"seat_stitch_neck_{tag}", [on(neck_line(y) + .0085, sd * y, .0004) for y in np.linspace(.108, .160, 20)], .0012)
        stitches(f"seat_stitch_wing_{tag}", [on(wing_line(y) + .0130, sd * y, .0004) for y in np.linspace(.176, .222, 18)], .0012)
    for k in (.030, .0365):
        stitches(f"seat_stitch_top{int(k * 1e4)}", [on(END - k, y, .0006) for y in np.linspace(-spine(END - k)[2] + k, spine(END - k)[2] - k, 50)], .0013)
    c = at_z(.985)
    embroidery("seat_logo", lambda u, v, h: pos(c + v, (.0462 - u) / spine(c + v)[2], relief(c + v, (.0462 - u) / spine(c + v)[2]) + h), .0210, .0250, "thread_light", COL)


def base():
    # Plastic skirt with the electric switches, rails below
    for sd, tag in ((-1, "A"), (1, "B")):
        o = rounded([(2.080, .262), (2.092, .318), (2.200, .330), (2.360, .306), (2.500, .300), (2.600, .372), (2.632, .360), (2.590, .262)], [.02, .02, .05, .05, .05, .03, .02, .03], 6)
        slab(f"seat_skirt_{tag}", o, "y", *sorted((Y + sd * .238, Y + sd * .264)), "black_satin", COL, .006)
        slab(f"seat_rail_{tag}", [(2.06, .222), (2.06, .244), (2.62, .244), (2.62, .222)], "y", Y + sd * .19 - .016, Y + sd * .19 + .016, "trim", COL, .003)
        for i, (x0, x1) in enumerate(((2.190, 2.285), (2.305, 2.335))):
            slab(f"seat_switch_{tag}{i + 1}", rounded([(x0, .284), (x0, .298), (x1, .296), (x1, .282)], .005), "y", *sorted((Y + sd * .262, Y + sd * .272)), "chrome_satin", COL, .002)
    slab("seat_pan", [(2.10, .246), (2.10, .300), (2.58, .300), (2.58, .246)], "y", Y - .215, Y + .215, "black", COL, .01)


def seats():
    old = set(bpy.data.objects)
    upholstery()
    seams()
    base()
    for o in [o for o in bpy.data.objects if o not in old]:  # the second seat shares the same meshes
        c = o.copy()
        c.location.y -= 2 * Y
        o.name, c.name = (o.name + t for t in ("_R", "_L"))
        collection(COL).objects.link(c)


def stitches(name, pts, w=.0016, mat="thread"):
    """Short raised threads along a line."""
    v, f = [], []
    pts = curve(pts, 4) if len(pts) < 30 else [Vector(p) for p in pts]
    step, d = .0066, 0.
    for a, b in zip(pts, pts[1:]):
        d += (b - a).length
        while d >= step:
            d -= step
            t = (b - a).normalized()
            p = b - t * d
            n = t.orthogonal().normalized()
            m = t.cross(n)
            k = len(v)
            for h, q in ((-.0025, .55), (0, 1), (.0025, .55)):
                v += [p + t * h + (n * x + m * y) * w / 2 * q for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]
            f += [(k, k + 1, k + 2, k + 3), (k + 8, k + 9, k + 10, k + 11)] + [(k + 4 * r + i, k + 4 * r + (i + 1) % 4, k + 4 * r + 4 + (i + 1) % 4, k + 4 * r + 4 + i) for r in (0, 1) for i in range(4)]
    return add(name, v, f, mat, COL)
