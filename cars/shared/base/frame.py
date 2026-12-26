"""What every build.py of a new car shares: placing parts on the body, the plain body for the first approval, and saving.

Emblems are off unless the car is built with the word "emblems": the name of the maker, the model or the tuner never
appears by itself. Parts that carry them are made only when frame.EMBLEMS is true, and are called badge_* or name_*."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

import spec
import studio
from kit import *  # noqa: F403
from kit import MATS
from looks import coordinates
from surface import ARCH_F, ARCH_R, FRONT_AXLE, REAR_AXLE

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
EMBLEMS = "emblems" in ARGS
CAR = spec.load()


# ---------------------------------------------------------------- places on the body
def on_front(y, z, h=0.):
    p = surf((-1, y, z), (1, 0, 0))
    return Vector(((p.x if p else .1) + h, y, z))


def on_rear(y, z, h=0.):
    p = surf((6, y, z), (-1, 0, 0))
    return Vector(((p.x if p else 4.0) + h, y, z))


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


def arch(a):
    """Outline of a wheel opening (centre x, centre z, radius), open towards the ground."""
    cx, z0, r = a
    top = [(cx + r * math.cos(t), z0 + r * math.sin(t)) for t in np.linspace(math.radians(-14), math.radians(194), 72)]
    return [(top[0][0] + .004, -.3)] + top + [(top[-1][0] - .004, -.3)]


def arches(b, inner=None):
    """Cut these first: the panels then end where they should."""
    for a in (ARCH_F, ARCH_R):
        b.cut(arch(a), "y", inner or CAR["m"]["largura"] / 2 - .37, CAR["m"]["largura"] / 2 + .4, both=True, loss=.3)


def tyre_size(text):
    """Radius and width in metres of a size such as 245/35 R19."""
    w, rest = text.upper().replace("ZR", "R").split("/")
    side, rim = rest.replace(" ", "").split("R")
    return float(rim[:2]) * .0127 + float(w) * float(side) / 1e5, float(w) / 1000


def corners():
    """Name, x, y, tyre radius and tyre width of every wheel, from the official sizes. The tyre sinks 4 mm under the weight."""
    m = CAR["m"]
    for nm, x, s in (("FR", FRONT_AXLE, 1), ("FL", FRONT_AXLE, -1), ("RR", REAR_AXLE, 1), ("RL", REAR_AXLE, -1)):
        r, w = tyre_size(CAR["pneus"]["frente" if nm[0] == "F" else "tras"])
        yield nm, x, s * m["viaFrente" if nm[0] == "F" else "viaTras"] / 2, r, w


def plain_wheels():
    """Dark discs of the right size, so that the bare body can be judged on its wheels."""
    for nm, x, y, r, w in corners():
        o = lathe(f"tyre_{nm}", [(r * .66, w / 2 - .02), (r - .02, w / 2), (r, w / 2 - .02), (r, -w / 2 + .02), (r - .02, -w / 2), (r * .66, -w / 2 + .02)], "rubber", "Wheels", 96)
        c = lathe(f"rim_{nm}", [(r * .66, w / 2 - .02), (r * .60, w / 2 - .03), (.0001, w / 2 - .05), (.0001, -w / 2 + .05), (r * .66, -w / 2 + .02)], "wheel", "Wheels", 96)
        for q in (o, c):
            q.location = (x, y, r - .004)


# ---------------------------------------------------------------- from an empty file to a saved car
def build(materials, body, parts, inside=()):
    """blender -b --factory-startup -P build.py -- out.blend [surface | exterior] [emblems]

    surface: only the bare body with its wheel openings, for the first approval. exterior: no cabin, for quick trials.
    body() cuts the panels; parts and inside are functions that add everything else."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    if "surface" in ARGS:
        b = Body()
        arches(b)
        b.finish()
        plain_wheels()
    else:
        body()
        for part in (*parts, *(() if "exterior" in ARGS else inside)):
            part()
    coordinates()
    save(ARGS[0])


def save(path):
    up = CAR["m"].get("subir", 0)  # the photographed car can sit lower than the official height
    for o in bpy.data.objects:
        if up and o.parent is None:
            o.location.z += up
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.materials.remove(MATS["cut"])
    studio.setup(1300, 740, 64)
    lamps = CAR.get("luzes")
    if lamps and not {"surface", "exterior"} & set(ARGS):
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import lights
        lights.CARS[CAR["slug"]] = lamps
        lights.install(CAR["slug"])
        lights.set_state("off")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    print("STATS objects", len(meshes), "triangles", sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons), "EMPTY", [o.name for o in meshes if not o.data.polygons])
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True)
    print("BUILT", path)
