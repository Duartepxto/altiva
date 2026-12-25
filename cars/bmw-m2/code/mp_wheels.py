"""M Performance cross-spoke wheels in Frozen Gold Bronze: 20 inches in front with 285/30, 21 behind with 295/25; five bolts.

The arms form the same kind of net as on the M2 CS, with its joints nearer to one another; read in photograph P90484606."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import cs_wheels
import wheels
from badges import M_FORM, performance
from kit import *  # noqa: F403
from wheels import SEAT, TYRE


def install():
    SEAT.update(F=.2540, R=.2667)
    TYRE.update(F=(.3395, .278), R=(.3405, .284))
    wheels.CAP.update(F=.0460, R=.0420)
    wheels.SIZE = {"F": ("285/30 R20", "99Y"), "R": ("295/25 R21", "96Y")}
    wheels.MAKER, wheels.TREAD = "PERFORMANCE", "PREMIUM TYRES"  # the photograph shows no maker
    cs_wheels.NODE, cs_wheels.FORK = (.1510, .1375), .0880
    wheels.rim = rim


def rim(nm, s):
    parts = []
    for o in cs_wheels.rim(nm, s):
        if o.name.startswith("wheel_tag_"):
            bpy.data.objects.remove(o)
        else:
            parts.append(o)
    old = set(bpy.data.objects)
    net = next(o for o in parts if o.name == f"spokes_{nm}")
    hit = BVHTree.FromPolygons([v.co.copy() for v in net.data.vertices], [tuple(f.vertices) for f in net.data.polygons])
    lip = next(o for o in parts if o.name == f"rim_{nm}")
    edge = BVHTree.FromPolygons([v.co.copy() for v in lip.data.vertices], [tuple(f.vertices) for f in lip.data.polygons])
    y0 = hit.ray_cast(Vector((0, .5, -.0400)), Vector((0, -1, 0)))[0].y
    tag = lambda u, v, h=0.: Vector((-u, y0 + h, -.0405 + v))
    plaque(f"wheel_tag_{nm}", rounded([(-.0085, -.0034), (.0085, -.0034), (.0085, .0034), (-.0085, .0034)], .0008, 4), [], tag, .0010, "wheel_black", "Wheels", .003)
    for i, m in enumerate(("m_light", "m_blue", "m_red")):
        u = -.0070 + .0023 * i
        add(f"wheel_tag_{nm}_{m}", [tag(u + a, b, .0012) for a, b in ((0, -.0024), (.0021, -.0024), (.0031, .0024), (.0010, .0024))], [(0, 1, 2, 3)], m, "Wheels")
    sheet(f"wheel_tag_{nm}_m", [(.0060 * x, -.0024 + .0048 * z) for x, z in M_FORM], [], lambda u, v: tag(u, v, .0012), "mark", "Wheels", .002)
    r0 = SEAT[nm[0]] - .0060  # lettering milled into the shoulder of the rim

    def low(u, v):
        a = -math.pi / 2 - u / r0
        p = Vector(((r0 + v) * math.cos(a), 0, (r0 + v) * math.sin(a)))
        q = edge.ray_cast(p + Vector((0, .5, 0)), Vector((0, -1, 0)))[0]
        return Vector((p.x, (q.y if q else y0) + .0003, p.z))
    performance(f"wheel_name_{nm}", lambda u, v: low(u, -v), .0052, "wheel_black", "Wheels", False)
    return parts + [o for o in bpy.data.objects if o not in old]
