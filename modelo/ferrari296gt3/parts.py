"""Helpers shared by the parts of the car: points on the body, drawing planes, mirrored lofts, decals and small hardware."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403
from kit import MASTER


def on_front(y, z, h=0.):
    p = surf((-3, y, z), (1, 0, 0))
    return Vector(((p.x if p else -1.) - h, y, z))


def on_rear(y, z, h=0.):
    p = surf((6, y, z), (-1, 0, 0))
    return Vector(((p.x if p else 3.4) + h, y, z))


def on_top(x, y, h=0.):
    return lift((x, y, top_z(x, y)), h) if h else Vector((x, y, top_z(x, y)))


def on_side(x, z, h=0.):
    p = Vector((x, side_y(x, z), z))
    return lift(p, h) if h else p


def both(name, v, f, mat, col, angle=40):
    return [add(f"{name}_{nm}", [tuple(p) for p in v] if s > 0 else flip(v), f, mat, col, angle) for s, nm in SIDES]


def skin(rows, closed=True, caps=False):
    """Vertices and faces of a loft, for parts that exist on both sides."""
    n, v = len(rows[0]), [p for r in rows for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    return v, f + ([tuple(range(n)), tuple(range(len(v) - n, len(v)))] if caps else [])


def ease(t):
    t = min(1., max(0., t))
    return t * t * (3 - 2 * t)


def ramp(x, xs, ys):
    return float(np.interp(x, xs, ys))


def glide(x, xs, ys):
    """Interpolation without corners through the given points."""
    from surface import pchip
    return float(pchip(np.array(xs, float), np.array(ys, float), np.array([min(max(x, xs[0]), xs[-1])]))[0])


def swap(poly):
    return [(b, a) for a, b in poly]


def side_of(p, s):
    return Vector((p[0], s * p[1], p[2]))


def pair_sheet(name, outer, holes, lay, mat, col, step):
    return [sheet(f"{name}_{nm}", outer, holes, lambda a, b, s=s: side_of(lay(a, b), s), mat, col, step) for s, nm in SIDES]


class Slant:
    """Drawing plane that looks along any direction d. Used where the skin turns two ways, as on the lamps."""
    def __init__(self, d, reach=.16):
        self.d, self.reach = Vector(d).normalized(), reach
        self.r = Vector((-self.d.y, self.d.x, 0)).normalized()
        self.u = self.d.cross(self.r)

    def uv(self, p):
        p = Vector(p)
        return p.dot(self.r), p.dot(self.u)

    def at(self, a, b, h=0.):
        o = self.r * a + self.u * b
        p = surf(o + self.d * 7, -self.d)
        return (p or o) + self.d * h

    def solid(self, poly):
        near = min(self.at(*p).dot(self.d) for p in poly) - self.reach

        def make(g):
            q = outset(poly, g) if g else poly
            k = len(q)
            v = [self.r * a + self.u * b + self.d * h for h in (near, near + 2) for a, b in q]
            return v, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
        return make


def smooth_poly(pts, n=5):
    """Closed curve through 2D points."""
    return [(p[0], p[1]) for p in loop([(*p, 0) for p in pts], n)]


def smooth_line(pts, n=8):
    """Open curve through 2D points."""
    return [(p.x, p.y) for p in curve([(*p, 0) for p in pts], n)]


def ribbon(path, widths, heights, up=lambda p: Vector((0, 0, 1))):
    """Sections of a flat, slightly domed bar along a path."""
    rows = []
    for i, (p, w, h) in enumerate(zip(path, widths, heights)):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        n = up(p)
        s = t.cross(n).normalized()
        n = s.cross(t).normalized()
        rows.append([p + s * w / 2 * a + n * h * b_ for a, b_ in ((-1, 0), (-.94, .62), (-.62, 1), (.62, 1), (.94, .62), (1, 0))])
    return rows


def plate(name, poly, lay, t, mat, col, edge=.0008, step=.02, two=False, holes=()):
    """Thin board with softened edges: lay(a, b, h) gives a point h above its lower face."""
    line = resample(poly, step)
    faces = [(lambda a, b, h=h: lay(a, b, h)) for h in (t, 0)]
    mk = (lambda n, *a: pair_sheet(n, *a)) if two else (lambda n, *a: [sheet(n, *a)])
    o = mk(f"{name}", outset(line, -edge), [outset(h, edge) for h in holes], faces[0], mat, col, step)
    o += mk(f"{name}_under", outset(line, -edge), [outset(h, edge) for h in holes], faces[1], mat, col, step)
    for i, (r, s) in enumerate([(line, 1)] + [(h, -1) for h in holes]):
        rows = [[lay(*p, h) for p in (outset(r, -g * s) if g else r)] for g, h in ((edge, 0), (0, edge), (0, t - edge), (edge, t))]
        v, f = skin(rows)
        o += both(f"{name}_rim{i or ''}", v, f, mat, col, 50) if two else [add(f"{name}_rim{i or ''}", v, f, mat, col, 50)]
    return o


def screw(name, p, n, r=.0055, mat="screw", col="Hardware", head="cap"):
    """Small fastener: a countersunk washer with a hexagon socket."""
    n = Vector(n).normalized()
    p = Vector(p)
    a = n.orthogonal().normalized()
    e = n.cross(a)
    at = lambda x, y, h: p + a * x + e * y + n * h
    hexa = [q for q in ring(6, r * .42)]
    ring_ = [(math.cos(t) * r * .42, math.sin(t) * r * .42) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    hx = [min(1., math.cos(math.pi / 6) / max(1e-6, math.cos(((t + math.pi / 6) % (math.pi / 3)) - math.pi / 6))) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    inner = [(x * k, y * k) for (x, y), k in zip(ring_, hx)]
    rows = [[at(x * q, y * q, h) for x, y in ring(24, r)] for q, h in ((1, -.0004), (1, r * .18), (.92, r * .30), (.55, r * .32))]
    rows += [[at(x, y, r * .30) for x, y in inner], [at(x, y, -r * .10) for x, y in inner], [at(x * .02, y * .02, -r * .10) for x, y in inner]]
    del hexa
    return loft(name, rows, mat, col, True, False, 35)


def screws(name, pts, r=.0055, mat="screw", col="Hardware", mirror=True, h=0.):
    """Fasteners that sit square on the skin at the given points."""
    for i, p in enumerate(pts):
        q = lift(p, h)
        n = (lift(p, h + .01) - q).normalized()
        for s, nm in SIDES if mirror else ((1, ""),):
            screw(f"{name}{i + 1}" + (f"_{nm}" if nm else ""), side_of(q, s), side_of(n, s), r, mat, col)


def decal(name, poly, lay, mat, col="Livery", step=.012, two=False):
    """Vinyl that follows the skin. lay(a, b) gives the point, already lifted."""
    if two:
        return pair_sheet(name, poly, [], lay, mat, col, step)
    return [sheet(name, poly, [], lay, mat, col, step)]


def band(name, a, b, mat, col="Livery", h=.0005, n=3, two=False, step=6):
    """Stripe between two 3D lines, laid on the skin."""
    a, b = [curve(q, step) if step > 1 else [Vector(p) for p in q] for q in (a, b)]
    k = max(len(a), len(b))
    pick = lambda q, i: q[0] if i == 0 else q[-1] if i == k - 1 else q[int(i * (len(q) - 1) / (k - 1))].lerp(q[min(len(q) - 1, int(i * (len(q) - 1) / (k - 1)) + 1)], i * (len(q) - 1) / (k - 1) % 1)
    rows = [[lift(pick(a, i).lerp(pick(b, i), j / n), h) for j in range(n + 1)] for i in range(k)]
    v, f = skin(rows, False)
    return both(name, v, f, mat, col) if two else [add(name, v, f, mat, col)]
