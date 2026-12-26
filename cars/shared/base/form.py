"""Maths of the body surface: character lines in, closed mesh out. Used by the surface.py of every new car.

Units are metres. x runs from the nose (0) to the tail (length), y is the half width, z is up. A line is a list of
(x, y, z) along the car; the first is the bottom centre and the last the top centre. nose and tail say how far the
profile lies behind the foremost and rearmost point at each height, as (height, distance)."""
import numpy as np


def pchip(xk, yk, x):
    h, d = np.diff(xk), np.diff(yk) / np.diff(xk)
    m = np.zeros(len(xk))
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xk) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)
    t = (x - xk[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * yk[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * yk[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def smooth(a, sigma):
    r = int(4 * sigma)
    k = np.exp(-.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    # Odd reflection keeps the end points where they are
    p = np.concatenate([2 * a[0] - a[r:0:-1], a, 2 * a[-1] - a[-2:-r - 2:-1]])
    return np.convolve(p, k / k.sum(), "valid")


def bspline(ctrl, n):
    """Cubic B-spline across axis 0. Mirrored ends keep the centre line smooth."""
    c = np.concatenate([ctrl[1:2] * [1, -1, 1], ctrl, ctrl[-2:-1] * [1, -1, 1]])
    u = np.linspace(0, len(ctrl) - 1, n)
    i = np.minimum(u.astype(int), len(ctrl) - 2)
    t = (u - i)[:, None, None]
    return ((1 - t) ** 3 * c[i] + (3 * t ** 3 - 6 * t ** 2 + 4) * c[i + 1]
            + (-3 * t ** 3 + 3 * t ** 2 + 3 * t + 1) * c[i + 2] + t ** 3 * c[i + 3]) / 6


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def crest(t, inner, outer, soft=.006):
    """1 on the crease (t = 0), falling in a straight slope on one side and in a hollow curve on the other."""
    c = lambda t: np.clip(np.where(t < 0, 1 + t / inner, np.exp(-np.maximum(t, 0) / outer)), 0, 1)
    k = np.linspace(-2, 2, 13)  # softened, as pressed steel is
    return sum(w * c(t + soft * q) for q, w in zip(k, np.exp(-.5 * k * k))) / np.exp(-.5 * k * k).sum()


class Form:
    def __init__(self, lines, length, nose, tail, fade=.60, cap=.010, dense=.06, details=None):
        """fade: how far nose and tail reach into the car. dense: length at each end with more stations.
        details(v, f) returns the vertices with the pressed creases, moved along the normal."""
        self.lines, self.L, self.nose, self.tail = lines, length, nose, tail
        self.fade, self.cap, self.dense, self.details = fade, cap, dense, details

    def stations(self, nx):
        """Stations along the car, much denser where nose and tail turn upright."""
        u = np.linspace(0, self.L, 4000)
        rho = 1 + 14 * np.exp(-u / self.dense) + 14 * np.exp(-(self.L - u) / self.dense)
        c = np.concatenate([[0], np.cumsum((rho[1:] + rho[:-1]) / 2)])
        x = np.interp(np.linspace(0, c[-1], nx), c, u)
        return self.cap + (self.L - 2 * self.cap) * x / self.L

    def grid(self, nx=300, ns=161, sigma=3.):
        """Points of the right half: array [section, station, xyz]."""
        x = self.stations(nx)
        ctrl = []
        for line in self.lines:
            k = np.array(line, float)
            ctrl.append(np.stack([x, smooth(pchip(k[:, 0], k[:, 1], x), sigma), smooth(pchip(k[:, 0], k[:, 2], x), sigma)], 1))
        ctrl = np.array(ctrl)
        # Pull the net out so that the spline passes close to the character lines
        net = ctrl.copy()
        for _ in range(3):
            e = np.concatenate([net[1:2] * [1, -1, 1], net, net[-2:-1] * [1, -1, 1]])
            net += .7 * (ctrl - (e[:-2] + 4 * e[1:-1] + e[2:]) / 6)
        p = bspline(net, ns)
        p[0, :, 1] = p[-1, :, 1] = 0
        p[:, :, 1] = np.maximum(p[:, :, 1], 0)
        return self.lean(p)

    def lean(self, p):
        x, z = p[..., 0].copy(), p[..., 2]
        for table, d, s in ((self.nose, x, 1), (self.tail, self.L - x, -1)):
            k, t = np.array(table), np.clip(1 - d / self.fade, 0, 1)
            p[..., 0] += s * pchip(k[:, 0], k[:, 1], z.ravel()).reshape(z.shape) * t * t * (3 - 2 * t)
        return p

    def mesh_data(self, **kw):
        """Closed, mirrored mesh as (verts, faces)."""
        p = self.grid(**kw)
        ns, nx, _ = p.shape
        ring = np.concatenate([p, p[-2:0:-1] * [1, -1, 1]])
        nr = len(ring)
        v = ring.transpose(1, 0, 2).reshape(-1, 3)
        f = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j)
             for i in range(nx - 1) for j in range(nr)]
        # Caps: strips that join the right and left halves of each end section
        v, m = list(map(tuple, v)), 8
        for i, tail in ((0, False), (nx - 1, True)):
            def row(j):
                a = i * nr + j
                if j in (0, ns - 1):
                    return [a] * (m + 1)
                b, (x, y, z) = i * nr + nr - j, v[a]
                ids = [a]
                for k in range(1, m):
                    e = 1 - 2 * k / m
                    v.append((x + (self.cap if tail else -self.cap) * (1 - e * e) * min(1, abs(y) / .09), y * e, z))  # flat where the strip is narrow
                    ids.append(len(v) - 1)
                return ids + [b]
            prev = row(0)
            for j in range(1, ns):
                cur = row(j)
                for k in range(m):
                    q = list(dict.fromkeys([prev[k], prev[k + 1], cur[k + 1], cur[k]]))
                    f.append(tuple(q[::-1] if tail else q))
                prev = cur
        v = np.array(v)
        # Relax both ends so that the caps blend into the sides
        e = np.array([(q[k], q[(k + 1) % len(q)]) for q in f for k in range(len(q))])
        e = np.concatenate([e, e[:, ::-1]])
        n = np.bincount(e[:, 0], minlength=len(v))[:, None]
        w = np.clip(np.maximum(.09 - v[:, 0], v[:, 0] - (self.L - .08)) / .08, 0, 1)[:, None] * .5
        for _ in range(40):
            a = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) for k in range(3)], 1) / n
            v = v + w * (a - v)
        return (self.details(v, f) if self.details else v), f


def normals(v, f, centre):
    """Unit normals of the vertices, pointing away from the middle of the car."""
    q = np.array([tuple(c) + (c[-1],) * (4 - len(c)) for c in f])
    n, g = np.zeros_like(v), np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    for k in range(4):
        np.add.at(n, q[:, k], g)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    return n * np.sign(np.sum(n * (v - centre), axis=1))[:, None]
