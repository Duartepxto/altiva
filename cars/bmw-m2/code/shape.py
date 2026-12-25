"""Shared by the parts of the M2: points on the skin, loops, lofts for both sides and lamp optics."""
import math
import os

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403


def on_front(y, z, h=0.):
    p = surf((-1, y, z), (1, 0, 0))
    return Vector(((p.x if p else .1) + h, y, z))


def on_rear(y, z, h=0.):
    p = surf((7, y, z), (-1, 0, 0))
    return Vector(((p.x if p else 4.5) + h, y, z))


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


def swap(poly):
    return [(b, a) for a, b in poly]


def side_of(p, s):
    return Vector((p[0], s * p[1], p[2]))


def pair_sheet(name, outer, holes, lay, mat, col, step):
    for s, nm in SIDES:
        sheet(f"{name}_{nm}", outer, holes, lambda a, b, s=s: side_of(lay(a, b), s), mat, col, step)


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
    return [tuple(p) for p in loop([(*p, 0) for p in pts], n)] if len(pts[0]) == 3 else [(p[0], p[1]) for p in loop([(*p, 0) for p in pts], n)]


def pod(name, c, look, r, prof, mat, sides=56, caps=False, angle=35, col="Lights", stretch=1.):
    """Round lamp part on both sides: prof lists (share of the radius, distance along the axis)."""
    w = Vector(look).normalized()
    a = Vector((-w.y, w.x, 0)).normalized()
    e = w.cross(a)
    rows = [[Vector(c) + (a * x + e * y * stretch) * r * q + w * d for x, y in ring(sides, 1)] for q, d in prof]
    return both(name, *skin(rows, True, caps), mat, col, angle)


def cells(name, c, look, r, depth, rings, seg, mat, relief=.0016, hole=.0, stretch=1., angle=4, col="Lights"):
    """Faceted bowl: every cell is a small mirror with its own tilt."""
    w = Vector(look).normalized()
    a = Vector((-w.y, w.x, 0)).normalized()
    e = w.cross(a)
    rnd, v, f = np.random.default_rng(len(name) * 7 + seg), [], []
    pos = lambda q, t: Vector(c) + (a * math.cos(t) + e * math.sin(t) * stretch) * r * q - w * depth * (1 - q * q)
    qs = np.linspace(max(hole, .02), 1, rings + 1)
    for i in range(rings):
        for k in range(seg):
            t0, t1 = 2 * math.pi * (k + .5 * (i % 2)) / seg, 2 * math.pi * (k + 1 + .5 * (i % 2)) / seg
            n, j = len(v), rnd.uniform(-relief, relief, 4)
            v += [pos(q, t) + w * d for (q, t), d in zip(((qs[i], t0), (qs[i], t1), (qs[i + 1], t1), (qs[i + 1], t0)), j)] + [pos((qs[i] + qs[i + 1]) / 2, (t0 + t1) / 2) + w * relief * (1 if (i + k) % 2 else -1)]
            f += [(n + m, n + (m + 1) % 4, n + 4) for m in range(4)]
    return both(name, v, f, mat, col, angle)


def band(name, rim, lay, stops, mat="frit"):
    """Black print along the edge of a pane; stops are distances from the edge, positive outwards."""
    r = resample(rim, .012)
    nrm = [Vector((q[0] - p[0], q[1] - p[1])).normalized() for p, q in zip(outset(r, 0), outset(r, -1e-3))]
    rows = [[lay(p[0] + n.x * (w(*p, n) if callable(w) else w), p[1] + n.y * (w(*p, n) if callable(w) else w)) for p, n in zip(r, nrm)] for w in stops]
    return loft(name, rows, mat, "Glass", True, angle=60)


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


def same(poly, n):
    """n evenly spaced points along a closed outline, starting at its first point."""
    p = [Vector(q) for q in poly] + [Vector(poly[0])]
    run = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(p, p[1:])])])
    at = np.linspace(0, run[-1], n, endpoint=False)
    return [tuple(float(np.interp(t, run, [q[k] for q in p])) for k in range(len(p[0]))) for t in at]
