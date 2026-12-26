"""Finds the cameras of several photos of the same car, and the 3D position of the points marked in them.

blender -b --factory-startup -P solve_cameras.py -- points.json cameras.json

points.json:
  size     [w, h] of the full photos in pixels
  crops    {crop: [camera, x0, y0, width, cw, ch]}  the crop starts at (x0, y0) and is `width` wide, all as a
           fraction of the photo; marks are read in a view of cw x ch pixels
  start    {camera: [[x, y, z], [target], focal length in px]}  a rough first guess
  known    {point: [x, y, z]}   e.g. wheel hubs from the wheelbase and track
  guess    {point: [x, y, z]}   unknown points, always for the car's right side (y > 0)
  fixed    {point: [x, y, z, weight]}  null leaves an axis free; use official sizes (mirrors, plate, wing)
  marks    [[crop, point, side, x, y, weight]]  side is 1 right, -1 left, 0 centre line

Mark the same symmetric point on both sides whenever both are visible: that fixes the distance of the camera.
"""
import json
import sys

import numpy as np

A = sys.argv[sys.argv.index("--") + 1:]
D = json.load(open(A[0]))
W, H = D["size"]
CAMS, NAMES = list(D["start"]), list(D["guess"])
N = 7 * len(CAMS)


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


R0 = {c: look(np.array(D["start"][c][0], float), D["start"][c][1]) for c in CAMS}
P0 = np.array([D["guess"][n] for n in NAMES], float).ravel()


def pixel(crop, x, y):
    _, x0, y0, w, cw, ch = D["crops"][crop]
    return np.array([W * (x0 + x / cw * w), H * (y0 + y / ch * w)])


MARKS = [(D["crops"][m[0]][0], m[1], m[2], pixel(m[0], m[3], m[4]), m[5] if len(m) > 5 else 1.) for m in D["marks"]]


def unpack(p):
    q = p[:N].reshape(-1, 7)
    return ({c: (rot(q[i, :3]) @ R0[c], np.array(D["start"][c][0]) + q[i, 3:6], D["start"][c][2] * np.exp(q[i, 6])) for i, c in enumerate(CAMS)},
            dict(zip(NAMES, p[N:].reshape(-1, 3))))


def residuals(p):
    cams, X = unpack(p)
    r = []
    for c, n, s, px, w in MARKS:
        R, C, f = cams[c]
        v = R @ (np.asarray(X[n] if n in X else D["known"][n]) * [1, s, 1] - C)
        r += [(f * v[0] / v[2] + W / 2 - px[0]) * w, (f * v[1] / v[2] + H / 2 - px[1]) * w]
    r += list((p[N:] - P0) * 1.5) + list(p[:N] * .05)
    for n, (*xyz, w) in D.get("fixed", {}).items():
        r += [(X[n][k] - v) * w for k, v in enumerate(xyz) if v is not None]
    return np.array(r)


def main():
    p, lam = np.concatenate([np.zeros(N), P0]), .1
    e = residuals(p)
    cost = lambda e: np.where(abs(e) < 4, e * e, 8 * abs(e) - 16).sum()  # large errors count less
    for _ in range(200):
        J = np.array([(residuals(p + d) - e) / 1e-6 for d in np.eye(len(p)) * 1e-6]).T
        w = np.where(abs(e) > 4, np.sqrt(4 / np.maximum(abs(e), 1e-9)), 1)
        M, b = (J * w[:, None]).T @ (J * w[:, None]), (J * w[:, None]).T @ (e * w)
        q = p + np.linalg.solve(M + lam * np.diag(np.diag(M) + 1e-9), -b)
        e2 = residuals(q)
        if cost(e2) < cost(e):
            done = cost(e) - cost(e2) < 1e-4
            p, e, lam = q, e2, max(lam * .4, 1e-9)
            if done:
                break
        else:
            lam *= 4
            if lam > 1e9:
                break
    cams, X = unpack(p)
    for c in CAMS:
        print("CAMERA", c, cams[c][1].round(2), "f", round(cams[c][2]))
    for i, (c, n, s, *_) in enumerate(MARKS):
        if max(abs(e[2 * i:2 * i + 2])) > 3:
            print("CHECK", c, n, s, "is off by", e[2 * i:2 * i + 2].round(1), "px")
    for n in NAMES:
        print("POINT", n, X[n].round(3))
    off = {c: float(np.mean([np.hypot(*e[2 * i:2 * i + 2]) / max(m[4], 1e-9) for i, m in enumerate(MARKS) if m[0] == c] or [0])) for c in CAMS}  # mean error in pixels
    json.dump({"size": [W, H], "crops": D["crops"], "cameras": {c: {"R": cams[c][0].tolist(), "C": cams[c][1].tolist(), "f": cams[c][2]} for c in CAMS},
               "points": {n: X[n].round(4).tolist() for n in NAMES}, "errors": off}, open(A[1], "w"))


main()
