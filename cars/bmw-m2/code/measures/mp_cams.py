"""Cameras of BMW's photographs of the M2 with M Performance parts, found from the parts it shares with the solved M2 -> mp_cams.json.

blender -b --factory-startup -P mp_cams.py        Pictures: 360, 361, 378, 379, 380 (press release T0405004EN, P90484590, 591, 608, 609 and 610).
Marks are pixels of the photograph scaled to 1280 wide. read() turns a mark into a point on the skin of the body or on a plane."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
os.environ.setdefault("DRAFT", "1")
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

H = 960
START = {380: ([2.3, -12, 1.0], [2.3, 0, .7], 3000), 361: ([7.5, -2.6, 1.1], [4.2, -.2, .6], 1500), 360: ([-2.6, -2.2, .7], [.6, -.5, .55], 1500),
         379: ([-7.5, -5.5, 1.2], [1.8, 0, .6], 3500), 378: ([12, -6.5, 1.3], [2.6, 0, .6], 3500)}


def marks():
    from shape import on_front, on_rear, on_side, on_top
    left = lambda p: (p[0], -abs(p[1]), p[2])
    return {
        380: [(194.8, 577.7, left(on_side(.516, .561))), (202.5, 517.2, (.517, -.772, .789)), (220.9, 543.1, (.584, -.906, .706)), (1100.5, 590.3, left(on_side(4.172, .504))), (1095.5, 509.2, (4.155, -.800, .825)),
              (1106.7, 532.1, (4.206, -.807, .735)), (941.9, 444.6, (3.538, -.658, 1.100)), (690.4, 509.6, left(on_side(2.499, .836))), (748, 507.5, left(on_side(2.737, .836))), (1013.3, 554.3, (3.812, -.898, .660))],
        361: [(188.3, 594.7, left(on_side(4.172, .504))), (885, 269.3, on_rear(0, .906)), (529.6, 393.1, (4.431, -.537, .739)), (1118.9, 398.4, (4.431, .537, .739)),
              (242.7, 402.7, (4.206, -.807, .735)), (611.7, 649.6, on_rear(-.494, .437)), (1155.2, 597.3, on_rear(.494, .437))],
        360: [(1183.5, 409.3, left(on_side(.516, .561))), (380.8, 282.7, on_front(0, .7345)), (688, 349.3, (.160, -.520, .615)), (1058.7, 210.7, (.517, -.772, .789)), (1122.7, 265.1, (.497, -.872, .721)),
              (370.7, 445.3, on_front(-.052, .512)), (370.1, 322.1, on_front(-.052, .679)), (581.3, 303.9, on_front(-.405, .677)), (339.2, 445.9, on_front(.050, .512))],
        379: [(591.1, 499.4, (.517, -.772, .789)), (610.7, 524.6, (.497, -.872, .721)), (630.2, 579, left(on_side(.516, .561))), (450.7, 558, (.160, -.520, .615)), (315.6, 512.9, on_front(0, .7345)), (409.8, 534.2, on_front(-.405, .677)),
              (313.8, 584, on_front(-.052, .512)), (581.7, 358.3, on_top(2.098, .520))],
        378: [(701.6, 595.7, left(on_side(4.172, .504))), (969.8, 462.9, on_rear(0, .906)), (837.5, 517.7, (4.431, -.537, .739)), (1078.2, 513.1, (4.431, .537, .739)), (726.2, 520.9, (4.206, -.807, .735)),
              (870.9, 615.8, on_rear(-.494, .437)), (1085.3, 603, on_rear(.494, .437)), (627, 404.9, (3.538, -.658, 1.100))],
    }


def rot(r):
    t = np.linalg.norm(r) + 1e-12
    k = r / t
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def look(p, t):
    f = np.array(t, float) - p
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1])
    r /= np.linalg.norm(r)
    return np.array([r, -np.cross(r, f), f])


def solve(v, M):
    c, t, f = START[v]
    R0, C0 = look(np.array(c, float), t), np.array(c, float)
    P, U = np.array([tuple(m[2]) for m in M]), np.array([m[:2] for m in M])

    def pose(p):
        return rot(p[:3]) @ R0, C0 + p[3:6], f * np.exp(p[6])

    def err(p):
        R, C, F = pose(p)
        q = (P - C) @ R.T
        return np.concatenate([(q[:, :2] / q[:, 2:] * F + [640, H / 2] - U).ravel(), np.array([0, 0, 0, .02, .02, .02, .3]) * p])
    p, lam = np.zeros(7), 1e-2
    e = err(p)
    for _ in range(600):
        J = np.array([(err(p + d) - e) / 1e-6 for d in np.eye(7) * 1e-6]).T
        w = np.sqrt(3 / np.maximum(abs(e), 3))
        A = J * w[:, None]
        G = A.T @ A
        q = p - np.linalg.solve(G + lam * np.diag(np.diag(G) + 1e-9), A.T @ (e * w))
        e2 = err(q)
        if (e2 ** 2 * w * w).sum() < (e ** 2 * w * w).sum():
            p, e, lam = q, e2, lam * .3
        else:
            lam = min(lam * 5, 1e9)
    R, C, F = pose(p)
    r = e[:2 * len(M)].reshape(-1, 2)
    print(v, "rms px", round(float(np.sqrt((r ** 2).mean())), 2), "camera", C.round(2), "f", round(F), r.round(1).tolist())
    return {"R": R.tolist(), "C": C.tolist(), "f": F, "h": H}


def ray(k, x, y):
    d = np.array(k["R"]).T @ [(x - 640) / k["f"], (y - k["h"] / 2) / k["f"], 1]
    return np.array(k["C"]), d / np.linalg.norm(d)


def skin(k, x, y):
    from kit import MASTER
    c, d = ray(k, x, y)
    p = MASTER["bvh"].ray_cast(Vector(c), Vector(d))[0]
    return tuple(round(q, 4) for q in p) if p else None


def plane(k, x, y, axis, value):
    c, d = ray(k, x, y)
    return tuple((c + d * (value - c[axis]) / d[axis]).round(4))


def body():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from looks import materials
    materials()
    import kit
    b = kit.Body()
    bpy.data.objects.remove(b.o)


if __name__ == "__main__":
    body()
    json.dump({str(v): solve(v, M) for v, M in marks().items()}, open(os.path.join(HERE, "mp_cams.json"), "w"))
