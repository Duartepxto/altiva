"""Checks a built car: blender -b m2.blend -P check.py -- [out.glb]"""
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
    body = [o for o in car if "mirror" not in o.name and "mirror_" not in o.name]
    b0, b1 = box(body)
    wheel = lambda k: [o for o in car if o.name.startswith("tyre") and k in o.name]
    print(f"CHECK length {hi[0] - lo[0]:.3f} (4.580)  width {b1[1] - b0[1]:.3f} (1.887)  with mirrors {hi[1] - lo[1]:.3f}  height {hi[2]:.3f} (1.403)")
    x = [float(sum(np.array(box([o for o in car if o.name in (f"tyre_{k}L", f"tyre_{k}R")])))[0] / 2) for k in "FR"]
    print("CHECK wheelbase", round(x[1] - x[0], 3), "(2.747)")
    print("CHECK tyres", {o.name: [round(float(v), 3) for v in (sum(np.array(box([o]))) / 2)] for o in car if o.name in ("tyre_FL", "tyre_FR", "tyre_RL", "tyre_RR")})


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
leaks([(2.3, 0, 1.10), (2.3, -.02, .85), (1.80, .45, .42), (1.80, -.45, .42), (2.75, 0, .80), (3.15, 0, 1.15), (3.7, 0, 1.12)])
if args:
    export(args[0])
