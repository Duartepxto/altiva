"""Finds a point of the car seen in two or more photos.

blender -b --factory-startup -P triangulate.py -- cameras.json "name|crop,x,y crop,x,y ..." ...
Prints the position and how far (mm) the lines of sight miss each other.
"""
import json
import sys

import numpy as np

A = sys.argv[sys.argv.index("--") + 1:]
D = json.load(open(A[0]))
W, H = D["size"]
for g in A[1:]:
    name, pts = g.split("|")
    M, b, rays = np.zeros((3, 3)), np.zeros(3), []
    for p in pts.split():
        crop, x, y = p.split(",")
        cam, x0, y0, w, cw, ch = D["crops"][crop]
        q = D["cameras"][cam]
        d = np.array(q["R"]).T @ np.array([W * (x0 + float(x) / cw * w) - W / 2, H * (y0 + float(y) / ch * w) - H / 2, q["f"]])
        d /= np.linalg.norm(d)
        k = np.eye(3) - np.outer(d, d)
        M, b = M + k, b + k @ q["C"]
        rays.append((np.array(q["C"]), k))
    p = np.linalg.solve(M, b)
    print("AT", name, p.round(3), "miss", [round(float(np.linalg.norm(k @ (p - c))) * 1000) for c, k in rays])
