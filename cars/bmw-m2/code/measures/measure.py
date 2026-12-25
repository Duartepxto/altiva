"""Turns marks read in screenshots of overlay.html into metres on the car. x from the nose, y to the car's right, z from the ground.

measure.py 'name|S,x,y T,x,y,m'   triangulates (m = mark of the mirrored point, on the car's left)
measure.py 'name|S|x,y x,y|y=-.8' meets a plane
A camera letter uses the screenshot in points.VIEW; 'S@z/cx/cy' names another zoom and centre.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from points import SHIFT, VIEW  # noqa: E402

D = json.load(open(os.path.join(HERE, "cams.json")))
SH = .845  # front axle behind the nose


def pixel(c, x, y):
    c, _, w = c.partition("@")
    z, cx, cy = map(float, w.split("/")) if w else VIEW[c][1:]
    return c, cx + (x - 600) / (.9375 * z), cy + (y - 450) / (.9375 * z) + SHIFT.get(c, 0)


def ray(c, x, y):
    c, u, v = pixel(c, x, y)
    k = D["cameras"][c]
    d = np.array(k["R"]).T @ np.array([u - 640, v - 480, k["f"]])
    return np.array(k["C"]) + [SH, 0, 0], d / np.linalg.norm(d)


def tri(marks):
    M, b, rs = np.zeros((3, 3)), np.zeros(3), []
    for c, x, y, *m in marks:
        o, d = ray(c, float(x), float(y))
        if m:
            o, d = o * [1, -1, 1], d * [1, -1, 1]
        k = np.eye(3) - np.outer(d, d)
        M += k
        b += k @ o
        rs.append((o, k))
    v = np.linalg.solve(M, b)
    return v, [round(float(np.linalg.norm(k @ (v - o))) * 1000) for o, k in rs]


def plane(c, x, y, i, v):
    o, d = ray(c, x, y)
    return o + d * (v - o[i]) / d[i]


def proj(c, p):
    """Points of the car -> pixels of the 1280 wide photograph, as overlay.html counts them."""
    k = D["cameras"][c]
    q = (np.asarray(p, float) - [SH, 0, 0] - np.array(k["C"])) @ np.array(k["R"]).T
    return np.stack([640 + k["f"] * q[..., 0] / q[..., 2], 480 - SHIFT.get(c, 0) + k["f"] * q[..., 1] / q[..., 2]], -1)


if __name__ == "__main__":
    for g in sys.argv[1:]:
        p = g.split("|")
        if len(p) == 2:
            v, miss = tri([t.split(",") for t in p[1].split()])
            print(p[0], "(%.3f, %.3f, %.3f)" % tuple(v), "miss mm", miss)
        else:
            i, v = "xyz".index(p[3][0]), float(p[3][2:])
            print(p[0], *("(%.3f, %.3f, %.3f)" % tuple(plane(p[1], *map(float, t.split(",")), i, v)) for t in p[2].split()))
