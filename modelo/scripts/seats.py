"""Carbon bucket seat: one flowing leather body with inset panels, pierced carbon frame and separate headrest."""
import math

import bpy
import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from surface import pchip

COL, Y = "Interior", .365

# Centre line of the seat from the front lip to the top: x, z, half width, how far the sides come forward
PATH = np.array([(2.066, .255, .205, .004), (2.040, .300, .212, .014), (2.066, .346, .222, .036), (2.180, .330, .240, .080), (2.340, .302, .250, .118), (2.470, .300, .252, .128),
                 (2.556, .345, .248, .122), (2.616, .450, .246, .112), (2.664, .570, .250, .104), (2.704, .670, .262, .092), (2.728, .735, .262, .078), (2.745, .785, .246, .060),
                 (2.758, .825, .222, .044), (2.782, .905, .170, .024), (2.806, .995, .160, .020), (2.832, 1.110, .150, .015)])
_K = np.linspace(0, len(PATH) - 1, 1200)
_P = np.stack([pchip(np.arange(len(PATH), dtype=float), PATH[:, i], _K) for i in range(4)], 1)
_S = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_P[:, :2], axis=0).T))])
at_z = lambda z: float(np.interp(z, _P[500:, 1], _S[500:]))  # arc length at a height of the backrest
HEAD, CREASE = at_z(.912), float(np.interp(6.05, _K, _S))
ARCH, NECK = at_z(.728), HEAD - .132  # top of the insert, top of the leather in the middle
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
    return Vector((x, Y + u * w, z)) + n * (d * abs(u) ** 2.6 + off)


def half(s):
    """Half width of the inset panel in metres; closes in an arch at the top."""
    b = .148 if s < CREASE else .148 - .030 * smooth((s - CREASE) / .30)
    r = ARCH - s
    return 0. if r <= 0 else b * min(1, (1 - max(0, 1 - r / .105) ** 2.3) ** .5)


def top(u):
    return NECK + .062 * smooth((abs(u) - .38) / .42) - .012 * smooth((abs(u) - .90) / .10)


def warp(s, u):
    return s if s <= ARCH else ARCH + (s - ARCH) * (top(u) - ARCH) / (NECK - ARCH)


PLEATS = [CREASE + .115, CREASE + .205, CREASE + .292]


def relief(s, u):
    """Height of the upholstery above the shell line."""
    w = spine(s)[2]
    y, b = abs(u) * w, half(s)
    fold = .016 * g(s - CREASE, .016)
    if y < b - 1e-6:
        e = min(1, (b - y) / .016, max(0, ARCH - s) / .010 if s > ARCH - .010 else 1)
        h = .006 + .010 * (1 - (1 - e) ** 2) ** .5
        if s > CREASE:
            h -= sum(.0070 * g(s - p + .010 * (y / .13) ** 2, .0075) for p in PLEATS) - .002
        return h - fold
    e = min(1, max(0, y - b) / .014) if b > 0 else 1
    h = .007 + .010 * (1 - (1 - e) ** 2) ** .5
    if b > 0:
        h += .013 * math.sin(math.pi * min(1, max(0, y - b) / max(w - b, .01))) ** 1.5 * smooth((ARCH - s) / .12)
    # Seam that runs from the shoulder notch down to the insert
    a = NECK - .165 + (y - .135) * .95
    if y > .135:
        h -= .0055 * g((s - a) * .72, .0042) * smooth((y - .135) / .02)
    lip = min(1, (w - y) / .024, (top(u) - s) / .020, s / .020)
    return h - fold - (h + .034) * (1 - (1 - (1 - max(lip, 0)) ** 2) ** .5)


def body():
    ss = np.concatenate([np.linspace(0, .03, 7)[:-1], np.linspace(.03, ARCH - .06, 150)[:-1], ARCH - .06 * (1 - np.linspace(0, 1, 26)) ** 2, np.linspace(ARCH, NECK - .022, 16)[1:], np.linspace(NECK - .022, NECK, 9)[1:]])
    q = np.concatenate([np.linspace(0, .16, 6)[:-1], np.linspace(.16, .82, 15)[:-1], 1 - .18 * (1 - np.linspace(0, 1, 9)) ** 1.6])  # denser at both borders
    v, f, k = [], [], len(q)
    for s in ss:
        w, b = spine(s)[2], half(s)
        for sd in (-1, 1):
            for a in q:
                u = sd * (b + (w - b) * a) / w
                sw = warp(s, u)
                v.append(pos(sw, u, relief(min(sw, top(u)), u if b == 0 or a > 0 else u * 1.00001)))
    for i in range(len(ss) - 1):
        for o in (0, k):
            f += [(2 * k * i + o + j, 2 * k * i + o + j + 1, 2 * k * (i + 1) + o + j + 1, 2 * k * (i + 1) + o + j) for j in range(k - 1)]
    add("seat_body", v, f, "leather", COL, 80)
    # Panels: suede on the cushion, faded weave on the back
    a = np.concatenate([-1 + .16 * np.linspace(0, 1, 6) ** 1.5, np.linspace(-.84, .84, 21)[1:-1], 1 - .16 * np.linspace(1, 0, 6) ** 1.5])
    for name, rows, mat in (("seat_cushion", ss[ss <= CREASE], "cushion_cloth"), ("seat_insert", ss[(ss >= CREASE - .006) & (ss < ARCH)], "seat_cloth")):
        co = [(s, half(s) * t) for s in rows for t in a]
        o = add(name, [pos(s, y / spine(s)[2], relief(s, y / spine(s)[2] * .99999)) for s, y in co],
                [(i * len(a) + j, i * len(a) + j + 1, (i + 1) * len(a) + j + 1, (i + 1) * len(a) + j) for i in range(len(rows) - 1) for j in range(len(a) - 1)], mat, COL, 80)
        if len(o.data.vertices) == len(co):
            uv_set(o, (lambda i: (co[i][1] / .009, co[i][0] / .009)) if mat == "cushion_cloth" else (lambda i: (co[i][1] / .30 + .5, (co[i][0] - CREASE) / .40)))
        else:
            print("BADUV", name)
    rim = [s for s in ss if CREASE + .004 < s < ARCH]
    edge = [pos(s, half(s) / spine(s)[2], .0095) for s in rim]
    other = [pos(s, -half(s) / spine(s)[2], .0095) for s in rim]
    tube("seat_piping", edge + [pos(ARCH, 0, .0095)] + other[::-1], .0024, "piping", COL, 8)
    for sd, tag in ((-1, "A"), (1, "B")):
        for part, s0, s1 in (("cushion", .06, CREASE - .03), ("back", CREASE + .04, NECK - .022)):
            pts = []
            for s in np.linspace(s0, s1, 90):
                u = sd * (1 - .030 / spine(s)[2])
                sw = warp(s, u)
                pts.append(pos(sw, u, relief(sw, u) + .0006))
            stitches(f"seat_stitch_{part}_{tag}", pts, .0017)
        pts = [pos(top(u) - .024, u, relief(top(u) - .024, u) + .0006) for u in sd * np.linspace(.42, .86, 30)]
        stitches(f"seat_stitch_shoulder_{tag}", pts, .0017)
        stitches(f"seat_stitch_front_{tag}", [pos(s, sd * (half(s) + .010) / spine(s)[2], relief(s, sd * (half(s) + .010) / spine(s)[2]) + .0004) for s in np.linspace(.05, CREASE - .02, 60)], .0015, "piping")


def shell():
    us = np.linspace(-1, 1, 41)
    rows = [[pos(warp(s, u), u, -.034) for u in us] for s in np.linspace(.004, NECK - .014, 90)]
    o = loft("seat_shell", rows, "carbon", COL, angle=60)
    uv_box(o, .008)
    bevel(solidify(o, .011), .003)


def lay_frame(y, d, off=0.):
    x, z, _, _, n = spine(HEAD + d)
    return Vector((x, Y + y, z)) + n * (off + .35 * y * y)


def frame():
    outer = loop(sym([(.034, 0), (.034, .070), (.028, .128), (-.004, .150), (-.045, .167), (-.085, .163), (-.128, .128), (-.158, .070), (-.164, 0)]), 6)
    outer = [(y, d) for d, y in outer]
    right = rounded([(.047, -.056), (.064, -.044), (.124, -.016), (.141, -.026), (.150, -.058), (.133, -.093), (.066, -.107), (.048, -.094)], [.006, .010, .014, .012, .016, .022, .014, .010], 6)
    slot = rounded([(-.033, -.050), (.033, -.050), (.024, -.103), (-.024, -.103)], .009, 6)
    holes = [right, [(-y, d) for y, d in right][::-1], slot]
    o = sheet("seat_frame", outer, holes, lay_frame, "carbon", COL, .009)
    uv_box(o, .008)
    bevel(solidify(o, .008, 0), .0015, 2)
    for i, h in enumerate(holes):
        c = np.mean(h, 0)
        ins = lambda k: [tuple(c + (np.array(p) - c) * (1 - k / np.linalg.norm(np.array(p) - c))) for p in h]
        rows = [[lay_frame(*p, off) for p in ins(k)] for k, off in ((-.0035, .0044), (-.0025, .0068), (.0010, .0072), (.0030, .0050), (.0055, -.012), (.0060, -.030))]
        solidify(loft(f"seat_frame_lining{i + 1}", rows, "black_satin", COL, True, angle=50), .002, 0)
    for sd, tag in ((1, "B"), (-1, "A")):  # strut across each opening
        a, b = np.array((.148, -.049)), np.array((.046, -.079))
        rows = []
        for t in np.linspace(-.02, 1.02, 7):
            p, w = a + (b - a) * t, .0062 + .004 * abs(2 * t - 1) ** 3
            rows.append([lay_frame(sd * p[0], p[1] + w * c, .002 + .009 * e - .010) for c, e in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], .55, 5)])
        loft(f"seat_frame_strut_{tag}", rows, "black_satin", COL, True, True, 50)


# ---------------------------------------------------------------- headrest
OUTLINE = loop([(0, -.034), (.070, -.024), (.120, -.002), (.150, .024), (.156, .052), (.150, .108), (.133, .160), (.098, .198), (.050, .214), (0, .218),
                (-.050, .214), (-.098, .198), (-.133, .160), (-.150, .108), (-.156, .052), (-.150, .024), (-.120, -.002), (-.070, -.024)], 8)
MID = np.array((0., .092))
_A = np.array([math.atan2(d - MID[1], y - MID[0]) for y, d in OUTLINE])
_R = np.hypot(*(np.array(OUTLINE) - MID).T)
_o = np.argsort(_A)
radius = lambda a: float(np.interp(a, _A[_o], _R[_o], period=2 * math.pi))
seam_y = lambda d: .112 - .020 * smooth(d / .20)


def head(y, d, side=1):
    r = min(1, math.hypot(y - MID[0], d - MID[1]) / radius(math.atan2(d - MID[1], y - MID[0])))
    h = .042 * (1 - r ** 6) ** .5 if side > 0 else -.026 * (1 - r ** 6) ** .5
    if side > 0:
        h -= .0035 * g(abs(y) - seam_y(d), .0032) * min(1, (1 - r) * 8)
    x, z, _, _, n = spine(HEAD + d)
    return Vector((x, Y + y, z)) + n * (.012 + h - .55 * y * y), n


def headrest():
    n = 144
    angs = np.linspace(-math.pi, math.pi, n, endpoint=False)
    rs = np.concatenate([np.linspace(.03, .86, 34), 1 - .14 * np.linspace(1, 0, 11)[1:] ** 1.8])
    for tag, side in (("front", 1), ("back", -1)):
        rr = rs if side > 0 else np.concatenate([[.05, .4, .7], rs[-10:]])
        rows = [[head(MID[0] + math.cos(a) * radius(a) * r, MID[1] + math.sin(a) * radius(a) * r, side)[0] for a in angs] for r in rr]
        k = len(rows)
        v = [p for r in rows for p in r]
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(range(n))]
        add(f"seat_headrest_{tag}", v, f, "leather", COL, 80)
    tube("seat_headrest_piping", [head(MID[0] + math.cos(a) * radius(a), MID[1] + math.sin(a) * radius(a))[0] for a in angs], .0022, "piping", COL, 8, True)
    for sd, tag in ((-1, "A"), (1, "B")):
        for k in (-.0062, .0062):
            pts = []
            for d in np.linspace(-.004, .196, 60):
                p, m = head(sd * (seam_y(d) + k), d)
                pts.append(p + m * .0004)
            stitches(f"seat_head_stitch_{tag}{'a' if k < 0 else 'b'}", pts, .0019)

    def lay(u, v, h):
        p, m = head(.053 - u, .098 + v)
        return p + m * h
    embroidery("seat_logo", lay, .0144, .0195, "thread", COL)


def seats():
    old = set(bpy.data.objects)
    body()
    shell()
    frame()
    headrest()
    for sd, tag in ((-1, "A"), (1, "B")):  # rails and side mounts
        slab(f"seat_rail_{tag}", [(2.06, .222), (2.06, .244), (2.62, .244), (2.62, .222)], "y", Y + sd * .19 - .016, Y + sd * .19 + .016, "trim", COL, .003)
        slab(f"seat_mount_{tag}", rounded([(2.12, .240), (2.16, .330), (2.24, .320), (2.32, .262), (2.40, .262), (2.46, .315), (2.54, .315), (2.58, .240)], .012), "y", Y + sd * .222 - .004, Y + sd * .222 + .004, "black_satin", COL, .002)
    tube("seat_slide_handle", curve([(2.10, Y - .13, .236), (2.03, Y - .12, .236), (2.005, Y - .06, .238), (2.005, Y + .06, .238), (2.03, Y + .12, .236), (2.10, Y + .13, .236)], 5), .006, "black_satin", COL, 10)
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
