"""Small parts shared by the whole cabin: drawing planes, stitches, keys, pockets, air outlets and webbing."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from shape import ease  # noqa: F401

COL = "Interior"
DRIVER = -.370


def frame(o, n):
    """Drawing plane seen from the driver: u to the right (y), v up, h towards the eye."""
    o, n = Vector(o), Vector(n).normalized()
    u = Vector((0, 1, 0))
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    v = v if v.z > 0 else -v
    return lambda a, b, h=0.: o + u * a + v * b + n * h


def box(x0, y0, x1, y1, r=.002, n=5):
    return rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], min(r, abs(x1 - x0) * .49, abs(y1 - y0) * .49), n)


def stitch(name, pts, length=.0048, gap=.0024, r=.00050, mat="stitch"):
    """Row of single stitches along a line."""
    pts = [Vector(p) for p in pts]
    run = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(pts, pts[1:])])])
    at = lambda d: Vector([float(np.interp(d, run, [p[i] for p in pts])) for i in range(3)])
    v, f, d = [], [], 0.
    while d + length < run[-1]:
        a, b = at(d), at(d + length)
        t = (b - a).normalized()
        n = t.orthogonal().normalized()
        m, k = t.cross(n), len(v)
        for p, q in ((a, .5), ((a + b) / 2, 1.), (b, .5)):
            v += [p + (n * x + m * y) * r * q for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        f += [(k + 4 * i + j, k + 4 * i + (j + 1) % 4, k + 4 * i + 4 + (j + 1) % 4, k + 4 * i + 4 + j) for i in range(2) for j in range(4)]
        d += length + gap
    if v:
        add(name, v, f, mat, COL)


def knob(name, lay, u, v, r, tall, mat="button", dot=True, base=None):
    at = lambda a, e, h: lay(u + a, v + e, h)
    if base:
        loft(f"{name}_base", [[at(x * q, y * q, h) for x, y in ring(40, 1)] for q, h in ((base, 0), (base, .0016), (base - .001, .0022), (r, .0022))], "black_satin", COL, True)
    teeth = lambda q, i: q * (1 - .030 * (i % 2))
    loft(name, [[at(x * (teeth(q, i) if cut else q), y * (teeth(q, i) if cut else q), h) for i, (x, y) in enumerate(ring(64, 1))] for q, h, cut in ((r, 0, 1), (r * .97, tall * .86, 1), (r * .90, tall, 0), (r * .80, tall * 1.02, 0), (r * .02, tall, 0))], mat, COL, True, angle=35)
    if dot:
        raised(f"{name}_dot", [(u + x * r * .07, v + r * .62 + y * r * .22) for x, y in ring(12, 1)], tall * 1.0, tall * 1.03, "mark", .0001, lay)


def key(name, body, lay, x0, y0, x1, y1, h=.0024, size=.0030, mat="button", r=.0012, tone="mark"):
    raised(name, box(x0, y0, x1, y1, r), -.001, h, mat, .0006, lay)
    if body:
        text(f"{name}_label", body, lambda a, b: lay((x0 + x1) / 2 + a, (y0 + y1) / 2 + b, h + .0002), size, tone, COL)


def well(name, poly, lay, depth, mat="black_satin", floor_="black", k=.96):
    """Pocket sunk into a panel."""
    c = np.mean(poly, 0)
    small = [tuple(c + (np.array(p) - c) * k) for p in poly]
    loft(f"{name}_wall", [[lay(*p, .0004) for p in poly], [lay(*p, -.001) for p in poly], [lay(*p, -depth) for p in small]], mat, COL, True, angle=50)
    sheet(f"{name}_floor", small, [], lambda a, b: lay(a, b, -depth), floor_, COL, .02)


# ---------------------------------------------------------------- dashboard
TOP = .846  # flat upper face of the dash

def even(poly, step):
    """Closed line through the same shape with points at equal distances."""
    q = np.array([*poly, poly[0]])
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    at = np.linspace(0, s[-1], round(s[-1] / step), endpoint=False)
    return [(float(np.interp(k, s, q[:, 0])), float(np.interp(k, s, q[:, 1]))) for k in at]


def strap(name, path, w, facing, mat="belt", t=.0012):
    """Webbing: a flat band along a path; facing is the direction its face looks."""
    path = [Vector(p) for p in path]
    rows = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        f = Vector(facing(i / (len(path) - 1)))
        side = d.cross(f).normalized()
        n = side.cross(d).normalized()
        rows.append([p + side * a + n * b for a, b in ((-w, 0), (-w * .96, t), (w * .96, t), (w, 0), (w * .96, -t), (-w * .96, -t))])
    loft(name, rows, mat, COL, True, True, 50)


def sweep(name, path, section, mat, up=(0, 0, 1), caps=True, angle=60):
    """Section drawn as (sideways, up) carried along a path. section(q) gives the outline at q = 0..1."""
    path = [Vector(p) for p in path]
    rows, n = [], len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        u = Vector(up(i / (n - 1)) if callable(up) else up)
        u = (u - t * u.dot(t)).normalized()
        s = t.cross(u)
        rows.append([p + s * a + u * b for a, b in section(i / (n - 1))])
    return loft(name, rows, mat, COL, True, caps, angle)


def oval(w, h, k=.7, n=28):
    """Rounded rectangle-like outline; k = 1 is an ellipse."""
    return [(w * math.copysign(abs(a) ** k, a), h * math.copysign(abs(b) ** k, b)) for a, b in ring(n, 1)]


def dots(name, pts, lay, r, mat, h=.0004, sides=6):
    """Many small flat dots as one object: perforated covers and lit patterns."""
    v, f = [], []
    for u, w in pts:
        f.append(tuple(range(len(v), len(v) + sides)))
        v += [lay(u + a * r, w + b * r, h) for a, b in ring(sides, 1)]
    if v:
        add(name, v, f, mat, COL)


def field(poly, step):
    """Staggered points inside an outline."""
    lo, hi = np.min(poly, 0), np.max(poly, 0)
    g = np.array([(x + step * .5 * (j % 2), y) for j, y in enumerate(np.arange(lo[1], hi[1], step * .87)) for x in np.arange(lo[0], hi[0], step)])
    return [tuple(p) for p in g[inside(poly, g)]]


def plate(name, poly, lay, mat, h=.0010, bev=.0008, down=.004):
    """Flat cover with a softened edge that follows its drawing plane."""
    loft(f"{name}_edge", [[lay(*p, k) for p in outset(poly, g)] for g, k in ((0, h - down), (0, h - bev), (-bev, h))], mat, COL, True, angle=60)
    return sheet(name, outset(poly, -bev), [], lambda a, b: lay(a, b, h), mat, COL, max(.006, max(np.ptp(poly, 0)) / 30))
