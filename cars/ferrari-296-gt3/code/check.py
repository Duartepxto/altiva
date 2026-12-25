"""Checks a built car: blender -b ferrari296gt3.blend -P check.py -- [out.glb]"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STUDIO = {o.name for o in bpy.data.collections["Studio"].objects}
car = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in STUDIO]
dg = bpy.context.evaluated_depsgraph_get()


def box(objs):
    p = np.array([(o.matrix_world @ Vector(c))[:] for o in objs for c in o.bound_box])
    return p.min(0), p.max(0)


def dimensions():
    lo, hi = box(car)
    b0, b1 = box([o for o in car if "mirror" not in o.name and not o.name.startswith("aerial")])
    print(f"CHECK length {hi[0] - lo[0]:.3f} (not official)  width {b1[1] - b0[1]:.3f} (2.050)  with mirrors {hi[1] - lo[1]:.3f}  height {b1[2]:.3f} (not official)  lowest point {lo[2]:.3f}")
    mid = {}
    for k in ("FL", "FR", "RL", "RR"):
        p, q = box([o for o in car if o.name.startswith("tyre") and o.name.endswith(k)])
        mid[k] = [round(float(v), 3) for v in (p + q) / 2] + [round(float(v), 3) for v in q - p]
    print("CHECK tyres (centre, size)", mid)
    print("CHECK wheelbase", round(mid["RL"][0] - mid["FL"][0], 3), "(2.660)  track", round(mid["FR"][1] - mid["FL"][1], 3), round(mid["RR"][1] - mid["RL"][1], 3), "(1.726 1.710)")


def leaks(origins, n=6000):
    """Rays from inside the cabin that leave the car without crossing a window."""
    for o in bpy.data.objects:
        if o.name in STUDIO:
            o.hide_viewport = True
    bpy.context.view_layer.update()
    d = bpy.context.evaluated_depsgraph_get()
    sc, found, k = bpy.context.scene, {}, math.pi * (3 - math.sqrt(5))
    for origin in origins:
        for i in range(n):
            z = 1 - 2 * (i + .5) / n
            r = math.sqrt(1 - z * z)
            v, p = Vector((r * math.cos(i * k), r * math.sin(i * k), z)), Vector(origin)
            hit, loc, *_, ob, _ = sc.ray_cast(d, p, v)
            if not hit:
                found.setdefault(origin, []).append(tuple(round(q, 2) for q in v))
    print("CHECK leaks", {o: (len(v), v[:6]) for o, v in found.items()} or "none")


def materials():
    print("CHECK unpacked images", [i.name for i in bpy.data.images if i.source != "VIEWER" and not i.packed_file and i.users])
    bad = [o.name for o in car for m in o.data.materials[:1] if m and m.use_nodes and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes) and not o.data.uv_layers]
    print("CHECK textured parts without coordinates", bad)
    print("CHECK empty", [o.name for o in car if not o.data.polygons], "objects", len(car), "materials", len({m.name for o in car for m in o.data.materials if m}))


def fills():
    """Large faces whose triangles cover more than the outline does: a hook that is drawn as a solid blade."""
    bad = []
    for o in car:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        got = {}
        for t in m.loop_triangles:
            got[t.polygon_index] = got.get(t.polygon_index, 0) + t.area
        if any(len(p.vertices) > 8 and got[p.index] > p.area * 1.02 + 2e-5 for p in m.polygons):
            bad.append(o.name)
        e.to_mesh_clear()
    print("CHECK wrongly filled", bad or "none")


def poking():
    """Parts of the cabin that stick out through the skin."""
    import surface
    v, f = surface.mesh_data()
    t = BVHTree.FromPolygons([tuple(map(float, p)) for p in v], [tuple(map(int, q)) for q in f])
    bad = {}
    for o in bpy.data.collections["Interior"].objects:
        for p in o.data.vertices if o.type == "MESH" else ():
            c = o.matrix_world @ p.co
            q, n, _, d = t.find_nearest(c)
            if d > .004 and (c - q).dot(n) > 0 and c.z > .25:
                bad[o.name] = max(bad.get(o.name, 0), round(d * 1000))
    print("CHECK cabin parts outside the skin (mm)", bad or "none")


def export(path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in car:
        o.hide_viewport = False
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_apply=True)
    print("CHECK glb", round(os.path.getsize(path) / 1e6, 1), "MB")


args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
dimensions()
materials()
fills()
poking()
leaks([(1.2, 0, .85), (1.0, -.36, .55), (.55, .30, .35), (.45, -.36, .35), (1.55, .3, .80), (1.3, .4, .5)])
if args:
    export(args[0])
