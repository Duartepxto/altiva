"""How the air goes round the car, from the slice that tunnel.py made.

blender -b -P cars/shared/tools/airflow.py -- <dir with section.png and tunnel.json> <out.bin>

The flow is smooth and without friction (a stream function), in the plane through the middle of the car. The air behind
the car, which in truth goes round and round, is taken as part of the car. So it shows the way of the air, not forces.

out.bin   ROWS lines of air, from the floor up, each with COLUMNS places along it, one for every LONGEST / COLUMNS of time. For
every place four little-endian 16-bit numbers from 0 to 65535: across the picture from its left edge (-0.5 to 1.5 of its
width), above the floor (0 to 4 m), how much the air is stirred up there (0 to 1), and nothing yet"""
import json
import sys

import bpy
import numpy as np

W, H = 640, 360
MOST, LONGEST = 4., 12.
ROWS, COLUMNS, TOP = 192, 320, 1.6  # the highest line leaves the rake at TOP metres


def grow(m, n):
    for _ in range(n):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def flood(free, seed):
    """Everything that can be reached from the seed through free cells."""
    seen = seed & free
    while True:
        new = seen.copy()
        for axis in (0, 1):
            for way in (1, -1):  # sweep along whole lines, so a few rounds are enough
                a = np.moveaxis(new, axis, 0)[::way]
                f = np.moveaxis(free, axis, 0)[::way]
                for i in range(1, len(a)):
                    a[i] |= a[i - 1] & f[i]
        if (new == seen).all():
            return seen
        seen = new


def parts(m):
    left, out = m.copy(), []
    while left.any():
        seed = np.zeros_like(m)
        seed[tuple(np.argwhere(left)[0])] = True
        out.append(flood(left, seed))
        left &= ~out[-1]
    return sorted(out, key=lambda p: -p.sum())


def smooth(a, n):
    for _ in range(n):
        p = np.pad(a, 1, mode="edge")
        a = (4 * a + 2 * (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) + p[:-2, :-2] + p[:-2, 2:] + p[2:, :-2] + p[2:, 2:]) / 16
    return a


def solve(fixed, value):
    """Laplace with some cells fixed, from coarse to fine; the ends to the left and right let the air pass straight."""
    if min(fixed.shape) > 60:
        r, c = fixed.shape[0] // 2 * 2, fixed.shape[1] // 2 * 2
        pick = lambda a: a[:r, :c].reshape(r // 2, 2, c // 2, 2)
        f = pick(fixed)
        some = f.any((1, 3))
        v = (pick(np.where(fixed, value, 0)).sum((1, 3))) / np.maximum(1, f.sum((1, 3)))
        some[0], some[-1], v[0], v[-1] = True, True, value[0, 0], value[-1, 0]
        coarse = solve(some, v).repeat(2, 0).repeat(2, 1)
        a = np.pad(coarse, ((0, fixed.shape[0] - r), (0, fixed.shape[1] - c)), mode="edge")
    else:
        a = np.zeros(fixed.shape)
    a = np.where(fixed, value, a)
    y, x = np.indices(fixed.shape)
    red = [((x + y) % 2 == k) & ~fixed for k in (0, 1)]
    w = 2 / (1 + np.pi / max(fixed.shape) * 1.6)
    for _ in range(260):
        for r in red:
            p = np.pad(a, 1, mode="edge")
            a += w * r * ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4 - a)
    return a


def sample(a, x, y):
    x, y = np.clip(x, 0, a.shape[1] - 1.001), np.clip(y, 0, a.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = x - i, y - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def main():
    folder, out = sys.argv[sys.argv.index("--") + 1:][:2]
    with open(f"{folder}/tunnel.json") as f:
        t = json.load(f)
    cell = t["wide"] / W
    img = bpy.data.images.load(f"{folder}/section.png")
    w, h = img.size
    a = np.array(img.pixels[:], np.float32).reshape(h, w, 4)[:, :, 3] > .03  # from the bottom up
    r, c = np.nonzero(a)
    cut = np.zeros((H, W), bool)
    cut[r * H // h, c * W // w] = True
    # Close the gaps between the panels, fill the inside
    fat = grow(cut, 3)
    edge = np.zeros_like(fat)
    edge[-1] = True
    outside = flood(~fat, edge)
    solid = ~grow(outside, 3) | cut
    ground = round(t["floor"] * H)  # row of the floor
    solid[:ground] = False
    big = [p for p in parts(solid) if p.sum() > 25]
    body, others = big[0], big[1:]
    wing = np.zeros_like(body)
    for p in others:
        wing |= p
    wing = wing & ~body
    print("parts", [int(p.sum()) for p in big])

    # A bigger hall than the picture, so its walls do not press on the air; row 0 is the floor
    left, right, up = 420, 200, 180
    room = lambda m: np.pad(m[ground:], ((0, up), (left, right)))
    body, wing = room(body), room(wing)
    rows, cols = body.shape
    nose, tail = np.nonzero(body.any(0))[0][[-1, 0]]
    # The dead air behind the car: from its rear, a little lower and higher off the floor as it goes
    n = round(4.2 / cell)  # it closes outside the picture
    behind = body[:, tail:tail + 14].any(1).nonzero()[0]
    low, high = behind[0], behind[-1]
    wake = np.zeros_like(body)
    for i in range(n + 14):
        s = max(0, i - 14) / n
        shut = np.clip((s - .55) / .45, 0, 1) ** 1.6
        a, b = low + .10 / cell * np.sqrt(s), high - (high - low) * .30 * s
        middle, half = (a + b) / 2, (b - a) / 2 * (1 - shut)
        wake[int(round(middle - half)):int(round(middle + half)) + 1, tail + 14 - i] = True
    wake &= ~body
    shape = body | wake

    fixed = shape | wing
    fixed[0], fixed[-1] = True, True
    top = (rows - 1) * cell
    y, x = np.indices(body.shape)
    base = np.zeros(body.shape)
    base[-1] = top
    plain = solve(fixed, base)
    by_body = solve(fixed, np.where(shape, 1., 0.))
    under = np.nonzero(body[:, (nose + tail) // 2])[0][0] * cell
    k = .9 * under  # how much air goes under the car
    flow = plain + k * by_body
    if wing.any():
        by_wing = solve(fixed, np.where(wing, 1., 0.))
        rear = np.nonzero(wing.any(0))[0][0]
        lip = np.nonzero(wing[:, rear:rear + 3].any(1))[0].mean()
        at = (np.array([rear - 5.]), np.array([lip + 2.]))  # the air leaves the wing straight from its rear edge
        p, q = sample(flow, *at)[0], sample(by_wing, *at)[0]
        m = p / (1 - q)
        flow += m * by_wing
        print("wing", round(m, 3), "height", round(lip * cell, 3))
    p = np.pad(flow, 1, mode="edge")
    u, v = -(p[2:, 1:-1] - p[:-2, 1:-1]) / (2 * cell), (p[1:-1, 2:] - p[1:-1, :-2]) / (2 * cell)  # the air goes to the left
    u[0] = u[1]
    hard = shape | wing

    rake = left + round((t["wide"] - t["ahead"] + t["rake"]) / cell)

    # Stirred up: in the dead air, behind the wing, and along the car a little
    s = np.zeros(body.shape)
    s[wake] = 1
    start = np.nonzero(wing.any(0))[0][0] if wing.any() else tail
    gone = np.clip((start + 30 - x) * cell / 2.6, 0, 1)
    lines = np.exp(-((flow - (flow[wing].mean() if wing.any() else k)) / (.05 + .22 * gone)) ** 2) * gone
    s = np.maximum(s, .8 * lines)
    s = np.maximum(s, .75 * np.exp(-((flow - k) / (.05 + .25 * np.clip((tail + 120 - x) * cell / 3, 0, 1))) ** 2) * np.clip((nose - x) * cell / 5.5, 0, 1))
    s = smooth(s, 70)

    # Every line of air, followed from the rake
    slow = np.maximum(np.hypot(u, v), 1e-6)
    f = np.maximum(slow, .3) / slow  # nothing stands quite still
    uu, vv = np.where(hard, 0, u * f), np.where(hard, 0, v * f)
    px, py = np.full(ROWS, float(rake)), (np.arange(ROWS) + .5) / ROWS * TOP / cell
    out_, parts_ = np.zeros((ROWS, COLUMNS, 4)), 24
    for i in range(COLUMNS):
        out_[:, i, 0] = ((px - left) / W + .5) / 2
        out_[:, i, 1] = py * cell / MOST
        out_[:, i, 2] = sample(s, px, py)
        dt = LONGEST / COLUMNS / parts_ / cell
        for _ in range(parts_):
            a, b = sample(uu, px, py), sample(vv, px, py)
            a, b = sample(uu, px + a * dt / 2, py + b * dt / 2), sample(vv, px + a * dt / 2, py + b * dt / 2)
            stuck = np.hypot(a, b) < .05  # in a corner of the outline: slip along
            px, py = px + np.where(stuck, -.3, a) * dt, np.maximum(py + np.where(stuck, .1, b) * dt, .5)
    np.round(np.clip(out_, 0, 1) * 65535).astype("<u2").tofile(out)
    print("fastest", slow[~hard].max(), "under", round(under, 3), "last", out_[:, -1, 0].max() * 2 - .5)


main()
