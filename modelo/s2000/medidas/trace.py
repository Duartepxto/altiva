"""Traces outlines marked in a zoomed photograph onto the body surface: x from the nose, y to the right, z."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import surface  # noqa: E402
from project import D, SH  # noqa: E402

V, F = surface.mesh_data(nx=170, ns=81)
T = np.array([t for q in F for t in ([q] if len(q) == 3 else [(q[0], q[1], q[2]), (q[0], q[2], q[3])])])
A, E1, E2 = V[T[:, 0]], V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]


def hit(view, px):
    """Nearest point of the surface behind a pixel of the 1280 x 960 picture."""
    k = D["cameras"][view]
    d = np.array(k["R"]).T @ np.array([px[0] - 640, px[1] - 480, k["f"]])
    o = np.array(k["C"]) + [SH, 0, 0]
    p = np.cross(d, E2)
    det = np.sum(E1 * p, 1)
    det = np.where(np.abs(det) < 1e-14, 1e-14, det)
    s = o - A
    u = np.sum(s * p, 1) / det
    q = np.cross(s, E1)
    v, t = q @ d / det, np.sum(E2 * q, 1) / det
    ok = (u > -1e-9) & (v > -1e-9) & (u + v < 1 + 1e-9) & (t > 0)
    return o + d * t[ok].min() if ok.any() else np.full(3, np.nan)


def outline(view, z, cx, cy, pts):
    """Marks read in a 1211 x 908 screenshot of overlay.html?v=view&z=z&x=cx&y=cy."""
    return np.array([hit(view, (cx + (a * 1280 / 1211 - 640) / z, cy + (b * 960 / 908 - 480) / z)) for a, b in pts])


if __name__ == "__main__":
    out = {}
    for name, v in json.load(open(sys.argv[1])).items():
        out[name] = outline(*v).round(4).tolist()
        print(name, " ".join("(%.3f %.3f %.3f)" % tuple(p) for p in out[name]))
