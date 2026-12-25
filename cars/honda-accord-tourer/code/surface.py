"""Master body surface of the Honda Accord Tourer (2014, European estate), modelled from scratch.

Units are metres. x runs from the nose (0) to the tail (4.750), y is the half
width, z is up. Each entry of LINES is a character line that runs along the car.
"""
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

L = 4.750
CAP = .012  # depth of the rounded cap that closes each end
FRONT_AXLE, REAR_AXLE = 1.010, 3.715
ARCH = .352  # radius of the wheel arches

# Character lines from the bottom centre (0) to the top centre (10): x, y, z. Nose and tail are
# upright here; LEAN then slides them back by height to give the real profile.
LINES = [
    # 0 floor centre
    [(0, .0, .340), (.01, .0, .300), (.03, .0, .250), (.08, .0, .210), (.2, .0, .195), (.5, .0, .190), (4, .0, .195), (4.2, .0, .210), (4.5, .0, .265), (4.67, .0, .290), (4.72, .0, .300), (4.742, .0, .315), (L, .0, .345)],
    # 1 floor edge
    [(0, .08, .340), (.01, .17, .300), (.03, .28, .250), (.08, .44, .210), (.15, .55, .195), (.3, .70, .190), (.6, .80, .185), (2, .78, .185), (3.6, .80, .190), (4.2, .74, .220), (4.3, .70, .240), (4.5, .60, .270), (4.6, .48, .285), (4.67, .34, .295), (4.72, .20, .310), (4.742, .12, .325), (L, .07, .355)],
    # 2 sill
    [(0, .14, .360), (.01, .22, .325), (.03, .325, .275), (.05, .40, .250), (.1, .53, .220), (.2, .655, .208), (.3, .765, .205), (.4, .822, .205), (.6, .880, .205), (1, .895, .205), (1.4, .872, .205), (2.2, .862, .205), (3.2, .868, .205), (3.7, .890, .210), (4.1, .860, .225), (4.35, .79, .270), (4.5, .70, .295), (4.6, .585, .310), (4.67, .42, .325), (4.72, .27, .345), (4.742, .18, .360), (L, .12, .390)],
    # 3 lower side
    [(0, .18, .400), (.01, .245, .385), (.03, .34, .360), (.05, .42, .345), (.1, .55, .340), (.2, .667, .340), (.3, .778, .346), (.4, .835, .355), (.6, .900, .365), (1, .918, .370), (1.4, .893, .365), (2.2, .876, .365), (3.2, .885, .370), (3.7, .915, .385), (4.2, .868, .405), (4.4, .795, .415), (4.5, .735, .415), (4.6, .625, .420), (4.67, .455, .425), (4.72, .305, .430), (4.742, .21, .440), (L, .14, .460)],
    # 4 widest point
    [(0, .20, .470), (.01, .25, .470), (.03, .345, .472), (.05, .425, .475), (.1, .55, .490), (.2, .667, .512), (.3, .778, .535), (.4, .835, .555), (.5, .875, .570), (.6, .900, .590), (.8, .918, .620), (1, .920, .630), (1.3, .914, .625), (1.6, .900, .612), (2.2, .890, .605), (2.8, .893, .612), (3.3, .908, .635), (3.7, .920, .660), (4, .896, .668), (4.3, .836, .660), (4.4, .805, .655), (4.5, .742, .648), (4.6, .645, .640), (4.67, .49, .630), (4.72, .31, .615), (4.742, .215, .600), (L, .145, .580)],
    # 5 shoulder, outside
    [(0, .18, .540), (.01, .24, .565), (.03, .33, .590), (.05, .405, .615), (.1, .53, .655), (.2, .65, .695), (.3, .752, .722), (.4, .812, .745), (.5, .855, .765), (.65, .890, .790), (.85, .902, .828), (1.1, .898, .835), (1.35, .890, .800), (1.6, .884, .788), (2, .872, .815), (2.5, .866, .849), (3, .862, .890), (3.36, .857, .911), (3.72, .838, .927), (4, .812, .937), (4.2, .790, .938), (4.35, .766, .918), (4.5, .716, .890), (4.6, .628, .860), (4.67, .50, .825), (4.72, .30, .775), (4.742, .205, .730), (L, .135, .680)],
    # 6 fender crest, then base of the side glass
    [(0, .14, .590), (.007, .19, .625), (.018, .265, .670), (.04, .325, .705), (.09, .44, .745), (.18, .56, .778), (.28, .615, .803), (.4, .645, .830), (.5, .664, .852), (.7, .694, .898), (.9, .718, .932), (1.1, .742, .950), (1.33, .775, .950), (1.54, .808, .888), (1.75, .808, .902), (2, .803, .920), (2.69, .788, .967), (3.2, .772, .995), (3.64, .748, 1.012), (3.9, .728, 1.022), (4.107, .710, 1.026), (4.25, .696, 1.016), (4.4, .678, .985), (4.55, .612, .945), (4.67, .45, .895), (4.72, .275, .855), (4.742, .18, .810), (L, .115, .735)],
    # 7 bonnet shut line, then side glass
    [(0, .10, .620), (.006, .135, .660), (.014, .20, .705), (.03, .25, .738), (.08, .335, .768), (.18, .455, .793), (.28, .505, .815), (.45, .535, .855), (.7, .565, .912), (.9, .592, .947), (1.1, .625, .974), (1.3, .675, .988), (1.45, .735, .980), (1.6, .765, .995), (1.78, .738, 1.055), (2, .715, 1.105), (2.69, .702, 1.150), (3.4, .684, 1.160), (3.9, .660, 1.160), (4.1, .648, 1.155), (4.22, .636, 1.128), (4.35, .624, 1.070), (4.53, .555, 1.000), (4.67, .395, .937), (4.72, .23, .900), (4.742, .15, .860), (L, .09, .765)],
    # 8 ridge along the bonnet, then A-pillar and top of the side glass
    [(0, .065, .640), (.005, .09, .680), (.012, .135, .725), (.025, .17, .752), (.07, .24, .775), (.18, .345, .800), (.28, .385, .825), (.45, .420, .866), (.7, .450, .922), (.9, .480, .958), (1.1, .515, .976), (1.25, .565, .985), (1.45, .665, 1.012), (1.6, .705, 1.055), (1.78, .676, 1.143), (1.9, .652, 1.206), (2.05, .628, 1.278), (2.3, .612, 1.320), (2.7, .606, 1.338), (3.4, .600, 1.324), (3.95, .584, 1.290), (4.1, .574, 1.272), (4.2, .562, 1.236), (4.305, .542, 1.172), (4.53, .455, 1.054), (4.67, .28, .975), (4.725, .16, .925), (4.742, .10, .895), (L, .06, .785)],
    # 9 inner hood, then roof
    [(0, .035, .650), (.005, .045, .690), (.011, .065, .735), (.022, .085, .758), (.06, .12, .780), (.18, .17, .805), (.28, .19, .831), (.45, .21, .873), (.7, .225, .929), (.9, .240, .966), (1.1, .260, .982), (1.3, .350, 1.005), (1.5, .420, 1.072), (1.75, .460, 1.182), (2, .470, 1.292), (2.12, .480, 1.342), (2.35, .490, 1.371), (2.7, .490, 1.385), (3.4, .480, 1.374), (3.95, .462, 1.347), (4.1, .450, 1.333), (4.18, .438, 1.307), (4.305, .412, 1.232), (4.53, .32, 1.098), (4.67, .15, .997), (4.73, .07, .940), (4.742, .05, .915), (L, .03, .795)],
    # 10 top centre
    [(0, .0, .655), (.005, .0, .695), (.011, .0, .740), (.022, .0, .762), (.06, .0, .783), (.18, .0, .808), (.28, .0, .834), (.45, .0, .876), (.7, .0, .932), (.9, .0, .969), (1.1, .0, .986), (1.2, .0, .996), (1.5, .0, 1.112), (1.75, .0, 1.226), (1.98, .0, 1.330), (2.12, .0, 1.373), (2.35, .0, 1.399), (2.7, .0, 1.411), (3.4, .0, 1.401), (3.95, .0, 1.375), (4.08, .0, 1.365), (4.17, .0, 1.333), (4.305, .0, 1.250), (4.53, .0, 1.112), (4.67, .0, 1.002), (4.73, .0, .945), (4.742, .0, .920), (L, .0, .800)],
]
# How far the profile lies behind the foremost and rearmost point at each height
NOSE = [(0, .050), (.2, .040), (.3, .016), (.42, .0), (.5, .018), (.56, .047), (.63, .083), (.72, .117), (.77, .130), (1.5, .130)]
TAIL = [(0, .090), (.28, .050), (.38, .012), (.48, .0), (.56, .004), (.62, .022), (.70, .046), (.80, .058), (.86, .076), (.94, .104), (1.05, .124), (1.5, .130)]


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


def stations(nx):
    """Stations along the car, much denser where nose and tail turn upright."""
    u = np.linspace(0, L, 4000)
    rho = 1 + 14 * np.exp(-u / .06) + 14 * np.exp(-(L - u) / .06)
    c = np.concatenate([[0], np.cumsum((rho[1:] + rho[:-1]) / 2)])
    x = np.interp(np.linspace(0, c[-1], nx), c, u)
    return CAP + (L - 2 * CAP) * x / L


def grid(nx=300, ns=161, sigma=3.):
    """Points of the right half: array [section, station, xyz]."""
    x = stations(nx)
    ctrl = []
    for line in LINES:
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
    return flare(lean(p))


def lean(p):
    x, z = p[..., 0].copy(), p[..., 2]
    for table, d, s in ((NOSE, x, 1), (TAIL, L - x, -1)):
        k, t = np.array(table), np.clip(1 - d / .60, 0, 1)
        p[..., 0] += s * pchip(k[:, 0], k[:, 1], z.ravel()).reshape(z.shape) * t * t * (3 - 2 * t)
    return p


def flare(p):
    """Side detail: the crease that runs along line 5 through the handles."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    side = ease((y - .66) / .14)
    d = z[(len(z) - 1) // 2] - z
    along = ease((x - 1.30) / .45) * ease((4.40 - x) / .8)
    below = ease(d / .014) * np.exp(-np.maximum(d, 0) / .11) * .014
    above = np.exp(-np.maximum(-d, 0) / .05) * .002 * (d <= 0)
    y = y + side * along * (above - below)
    p[..., 1] = y
    # Two creases along the bonnet, on line 8
    ridge = (len(z) - 1) * 8 // 10
    d = np.abs(y - y[ridge])
    z += .0070 * np.exp(-d / .026) * ease((x - .40) / .35) * ease((1.22 - x) / .25) * (np.arange(len(z))[:, None] > len(z) * .7)
    return p


def mesh_data(**kw):
    """Closed, mirrored mesh as (verts, faces)."""
    p = grid(**kw)
    t = np.clip((p[..., 1] - .60) / .32, 0, 1)
    p[..., 1] -= .0170 * t * t * (3 - 2 * t)  # brings the widest point to the official 1840 mm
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
                v.append((x + (CAP if tail else -CAP) * (1 - e * e) * min(1, abs(y) / .09), y * e, z))  # flat where the strip is narrow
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
    w = np.clip(np.maximum(.10 - v[:, 0], v[:, 0] - (L - .08)) / .08, 0, 1)[:, None] * .5
    for _ in range(60):
        a = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) for k in range(3)], 1) / n
        v = v + w * (a - v)
    return details(even_ends(even_ends(v, f), f, .05), f), f


def details(v, f):
    """Pressed creases, moved along the normal: wheel arch crests, the ledge under the headlights, bonnet, tailgate and lower doors."""
    ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    q = np.array([tuple(c) + (c[-1],) * (4 - len(c)) for c in f])
    n, g = np.zeros_like(v), np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    for k in range(4):
        np.add.at(n, q[:, k], g)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    n *= np.sign(np.sum(n * (v - [2.4, 0, .7])))
    x, y, z = v[:, 0], np.abs(v[:, 1]), v[:, 2]
    side = ease((y - .62) / .12)

    def crest(t, inner, outer, soft=.006):
        """1 on the crease (t = 0), falling in a straight slope on one side and in a hollow curve on the other."""
        c = lambda t: np.clip(np.where(t < 0, 1 + t / inner, np.exp(-np.maximum(t, 0) / outer)), 0, 1)
        k = np.linspace(-2, 2, 13)  # softened over a few centimetres, as pressed steel is
        return sum(w * c(t + soft * q) for q, w in zip(k, np.exp(-.5 * k * k))) / np.exp(-.5 * k * k).sum()
    d = np.zeros(len(v))
    for ax, r0, r1, back, front in ((FRONT_AXLE, .381, .468, (.40, .56), (.60, .72)), (REAR_AXLE, .359, .505, (.62, .74), (.42, .60))):
        r = np.hypot(x - ax, z - .325)
        to = ease((x - ax + .28) / .56)  # behind the wheel the crest starts higher than ahead of it
        lo, hi = front[0] + (back[0] - front[0]) * to, front[1] + (back[1] - front[1]) * to
        # crest above the wheel, then a narrow flat lip around the opening
        d += side * (.0105 if ax < 2 else .0085) * crest(r - r1, .30, .11, .034) * ease((z - lo) / (hi - lo)) * ease(((.90 if ax < 2 else 1.02) - z) / (.12 if ax < 2 else .20))
        d += side * .0035 * ease((r0 + .034 - r) / .012) * (z > .2)
    low = .425 + .022 * (x - 1.6)  # doors kick out below this line
    d -= side * .0075 * np.exp(-np.abs(z - low) / .055) * ease((x - 1.38) / .22) * ease((3.30 - x) / .35)
    zc = np.interp(y, [0, .30, .35, .44, .538, .692, .839, .888, .95], [.505, .535, .556, .582, .598, .626, .661, .684, .70])
    d += .0105 * crest(zc - z, .055, .16) * ease((.80 - x) / .16) * ease((y - .06) / .30)
    zc = np.interp(y, [0, .30, .42, .60, .8], [.706, .706, .716, .736, .748])
    d += .0100 * crest(zc - z, .085, .15) * ease((x - 4.45) / .10) * ease((.74 - y) / .14)
    peak = np.exp(-y / .045) * (ease((1.20 - x) / .2) * ease((x - .12) / .25) * ease((z - .74) / .03) + ease((x - 4.45) / .10) * ease((.87 - z) / .12) * ease((z - .50) / .04))
    d += .0038 * peak
    return v + n * d[:, None]


def even_ends(v, f, near_=.02):
    """Takes the last ripples out of nose and tail, where the sections crowd together: x as a function of (y, z), blurred."""
    tree = BVHTree.FromPolygons([tuple(p) for p in v], f)
    ys, zs = np.arange(-.60, .601, .01), np.arange(.24, 1.081, .01)
    out = v.copy()
    k = np.exp(-.5 * (np.arange(-9, 10) / 3.) ** 2)
    k /= k.sum()
    for d in (1, -1):
        x = np.array([[(tree.ray_cast(Vector((2.4 - d * 4, y, z)), Vector((d, 0, 0)))[0] or Vector((2.4, 0, 0))).x for z in zs] for y in ys])
        s = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 9, "edge"), k, "valid"), 0, x)
        s = np.apply_along_axis(lambda q: np.convolve(np.pad(q, 9, "edge"), k, "valid"), 1, s)
        lo, hi = (.36, .74) if d > 0 else (.36, 1.02)
        ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
        near = (v[:, 0] < .30) if d > 0 else (v[:, 0] > 4.45)
        w = near * ease((.46 - np.abs(v[:, 1])) / .14) * ease((v[:, 2] - lo + .08) / .08) * ease((hi + (.0 if d > 0 else .03) - v[:, 2]) / (.05 if d > 0 else .06))
        a, b = np.clip((v[:, 1] - ys[0]) / .01, 0, len(ys) - 1.001), np.clip((v[:, 2] - zs[0]) / .01, 0, len(zs) - 1.001)
        i, j = a.astype(int), b.astype(int)
        a, b = a - i, b - j
        g = lambda t: t[i, j] * (1 - a) * (1 - b) + t[i + 1, j] * a * (1 - b) + t[i, j + 1] * (1 - a) * b + t[i + 1, j + 1] * a * b
        flat = np.abs(g(x) - v[:, 0]) < near_
        out[:, 0] += w * flat * (g(s) - g(x))
    return out
