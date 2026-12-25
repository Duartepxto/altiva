"""Turns photo pixels into positions on the car.

blender -b --factory-startup -P measure.py -- cameras.json scripts_dir "name|crop|x,y x,y ..." ...
blender -b --factory-startup -P measure.py -- cameras.json scripts_dir "name|crop|x,y x,y ...|y=-.82" ...

Without a plane the pixel is thrown onto the body surface (surface.mesh_data in scripts_dir); with x=, y= or z= onto that plane.
"""
import json
import sys

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]
D = json.load(open(A[0]))
W, H = D["size"]
tree = None
for g in A[2:]:
    name, crop, pts, *plane = g.split("|")
    cam, x0, y0, w, cw, ch = D["crops"][crop]
    q = D["cameras"][cam]
    out = []
    for p in pts.split():
        x, y = map(float, p.split(","))
        d = np.array(q["R"]).T @ np.array([W * (x0 + x / cw * w) - W / 2, H * (y0 + y / ch * w) - H / 2, q["f"]])
        c = np.array(q["C"])
        if plane:
            i, v = "xyz".index(plane[0][0]), float(plane[0][2:])
            h = c + d * (v - c[i]) / d[i]
        else:
            if tree is None:
                sys.path.insert(0, A[1])
                import surface
                v, f = surface.mesh_data()
                tree = BVHTree.FromPolygons([Vector(k) for k in v], f)
            h = tree.ray_cast(Vector(c), Vector(d).normalized())[0]
        out.append("(%.3f, %.3f, %.3f)" % tuple(h) if h is not None else "miss")
    print("AT", name, *out)
