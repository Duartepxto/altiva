"""Checks a built car: blender -b ferrari296gt3.blend -P check.py -- [out.glb]"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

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
leaks([(1.2, 0, .85), (1.0, -.36, .55), (.55, .30, .35), (.45, -.36, .35), (1.55, .3, .80), (1.3, .4, .5)])
if args:
    export(args[0])
