"""Cameras of five photographs of the M2 CS, found from parts it shares with the solved M2 -> cs_cams.json.

Marks are pixels of 1200 x 900 screenshots of overlay.html?v=<photo>&z=..&x=..&y=.. Points are in the frame of the M2 body:
the CS sits 8 mm lower, so its wheels stand 8 mm higher in this frame. x from the nose, y to the car's right, z up."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = {282: 720, 273: 720, 271: 720}  # height of the picture when it is 1280 wide


def px(view, x, y):
    _, z, cx, cy = view
    return [cx + (x - 600) / (.9375 * z), cy + (y - 450) / (.9375 * z)]


R1, R2 = (273, 3.2, 460, 350), (273, 3.2, 820, 350)
F1, F2 = (271, 2.8, 800, 420), (271, 2.8, 400, 420)
S1, S2 = (282, 5, 980, 360), (282, 4, 290, 390)
MARKS = [
    (R1, 572, 304, 4.451, -.477, .829), (R1, 500, 400, 4.431, -.537, .739), (R1, 215, 418, 4.207, -.809, .737), (R1, 325, 217, 4.285, -.692, .900),
    (R2, 627, 308, 4.451, .477, .829), (R2, 700, 400, 4.431, .537, .739), (R2, 985, 414, 4.207, .809, .737), (R2, 872, 215, 4.285, .692, .900),
    (R1, 156, 677, 4.172, -.865, .504), (R2, 1038, 674, 4.172, .865, .504),
    (F1, 967, 72, .300, -.609, .745), (F2, 385, 75, .300, .609, .745), (F1, 815, 800, .095, -.472, .217), (F2, 545, 805, .095, .472, .217), (F1, 151, 84, .06, 0, .742),
    (S1, 192, 831, 3.592, -.845, .341), (S1, 800, 437, 4.207, -.809, .737), (S1, 745, 345, 4.161, -.806, .827), (S1, 430, 521, 3.812, -.898, .663), (S1, 130, 72, 3.540, -.658, 1.108), (S1, 772, 668, 4.172, -.865, .504),
    (S2, 680, 632, .845, -.858, .339), (S2, 389, 458, .516, -.875, .561), (S2, 395, 325, .497, -.883, .721), (S2, 515, 370, .655, -.913, .672), (S2, 967, 785, 1.222, -.916, .167),
]
START = {273: ([12.5, 0, 1.2], [3, 0, .8], 3000), 271: ([-7.5, 0, 1.0], [1, 0, .6], 3500), 282: ([2.3, -12, 1.2], [2.3, 0, .7], 3000)}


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


def solve(v):
    c, t, f = START[v]
    R0, C0 = look(np.array(c, float), t), np.array(c, float)
    M = [m for m in MARKS if m[0][0] == v]
    P, U = np.array([m[3:] for m in M]), np.array([px(*m[:3]) for m in M])

    def pose(p):
        return rot(p[:3]) @ R0, C0 + p[3:6], f * np.exp(p[6])

    def err(p):
        R, C, F = pose(p)
        q = (P - C) @ R.T
        e = q[:, :2] / q[:, 2:] * F + [640, SIZE[v] / 2] - U
        return np.concatenate([e.ravel(), np.array([0, 0, 0, .02, .02, .02, .3]) * p])
    p, lam = np.zeros(7), 1e-2
    e = err(p)
    for _ in range(500):
        J = np.array([(err(p + d) - e) / 1e-6 for d in np.eye(7) * 1e-6]).T
        w = np.sqrt(3 / np.maximum(abs(e), 3))
        A = J * w[:, None]
        H = A.T @ A
        q = p - np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-9), A.T @ (e * w))
        e2 = err(q)
        if (e2 ** 2 * w * w).sum() < (e ** 2 * w * w).sum():
            p, e, lam = q, e2, lam * .3
        else:
            lam = min(lam * 5, 1e9)
    R, C, F = pose(p)
    r = e[:2 * len(M)].reshape(-1, 2)
    print(v, "rms px", round(float(np.sqrt((r ** 2).mean())), 2), "camera", C.round(2), "f", round(F), "\n", r.round(1).tolist())
    return {"R": R.tolist(), "C": C.tolist(), "f": F, "h": SIZE[v]}


def on_plane(cams, view, x, y, axis, value):
    """World point behind a mark, on the plane axis = value."""
    k = cams[str(view[0])]
    u = px(view, x, y)
    d = np.array(k["R"]).T @ [(u[0] - 640) / k["f"], (u[1] - k["h"] / 2) / k["f"], 1]
    c = np.array(k["C"])
    return (c + d * (value - c[axis]) / d[axis]).round(4)


if __name__ == "__main__":
    json.dump({str(v): solve(v) for v in START}, open(os.path.join(HERE, "cs_cams.json"), "w"))
