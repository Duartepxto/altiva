"""Master body surface of the car, modelled from scratch.

Units are metres. x runs from the nose (0) to the tail (4.572), y is the half
width, z is up. Each entry of LINES is a character line that runs along the car.
"""
import numpy as np

L = 4.572
CAP = .020  # depth of the rounded cap that closes each end
FRONT_AXLE, REAR_AXLE = 1.005, 3.462

# Character lines from the bottom centre (0) to the top centre (10): x, y, z
LINES = [
    # 0 floor centre
    [(0, .0, .170), (0.1, .0, .120), (0.5, .0, .110), (3.9, .0, .120), (4.3, .0, .200), (4.5, .0, .270), (L, .0, .340)],
    # 1 floor edge
    [(0, .300, .170), (0.04, .510, .150), (0.12, .640, .130), (0.3, .760, .120), (0.6, .820, .110), (2, .800, .110), (3.4, .840, .120),
     (4, .775, .140), (4.3, .676, .190), (4.5, .546, .260), (L, .299, .340)],
    # 2 sill
    [(0, .325, .200), (0.04, .550, .190), (0.12, .690, .180), (0.3, .810, .180), (0.6, .885, .180), (1, .900, .180), (1.35, .875, .180),
     (1.65, .848, .180), (2.2, .842, .180), (2.75, .850, .180), (3.05, .885, .180), (3.4, .920, .180), (3.9, .874, .200), (4.2, .769, .240),
     (4.45, .642, .300), (L, .334, .380)],
    # 3 lower side
    [(0, .335, .270), (0.04, .560, .270), (0.12, .700, .285), (0.3, .825, .310), (0.6, .912, .340), (1, .940, .360), (1.35, .900, .360),
     (1.65, .845, .360), (2.2, .835, .360), (2.75, .846, .370), (3, .880, .375), (3.1, .920, .380), (3.46, .940, .380), (3.9, .893, .390),
     (4.2, .792, .410), (4.45, .673, .440), (L, .361, .460)],
    # 4 widest point
    [(0, .335, .335), (0.04, .560, .350), (0.12, .700, .375), (0.2, .770, .400), (0.3, .825, .435), (0.42, .870, .480), (0.6, .918, .540),
     (1, .950, .590), (1.35, .925, .590), (1.65, .862, .575), (2.2, .838, .570), (2.75, .848, .580), (3, .878, .600), (3.1, .930, .610),
     (3.46, .945, .630), (3.9, .893, .620), (4.2, .792, .610), (4.45, .682, .585), (L, .370, .555)],
    # 5 shoulder / fender crest, outside
    [(0, .290, .385), (0.04, .508, .415), (0.12, .655, .455), (0.2, .730, .495), (0.3, .785, .545), (0.42, .830, .610), (0.55, .858, .680),
     (0.65, .876, .716), (0.85, .884, .745), (1.05, .886, .745), (1.35, .866, .738), (1.65, .828, .735), (2.2, .818, .745), (2.75, .828, .765),
     (3, .850, .782), (3.1, .882, .790), (3.46, .895, .795), (3.9, .835, .772), (4.2, .733, .748), (4.42, .638, .712), (4.53, .519, .665),
     (L, .334, .615)],
    # 6 crest top, then base of the side glass
    [(0, .220, .398), (0.04, .420, .450), (0.12, .545, .505), (0.2, .610, .543), (0.325, .660, .596), (0.42, .684, .662), (0.513, .697, .728),
     (0.61, .704, .782), (0.72, .706, .813), (0.85, .707, .830), (1.05, .712, .844), (1.35, .738, .848), (1.625, .762, .842), (1.81, .762, .858),
     (2.2, .764, .876), (2.84, .768, .902), (3.3, .765, .918), (3.46, .755, .908), (3.7, .739, .876), (3.9, .700, .845), (4.2, .620, .812),
     (4.42, .537, .770), (4.53, .431, .700), (L, .282, .640)],
    # 7 bonnet shut line (the valley beside the fender), then side glass
    [(0, .130, .402), (0.04, .270, .447), (0.12, .372, .510), (0.2, .404, .553), (0.3, .432, .592), (0.45, .469, .641), (0.7, .528, .707),
     (0.85, .560, .739), (1.05, .600, .777), (1.35, .662, .812), (1.5, .694, .828), (1.62, .708, .858), (1.75, .705, .918), (2, .695, .985),
     (2.4, .685, 1.022), (2.8, .665, 1.030), (3.1, .640, 1.012), (3.42, .595, .972), (3.7, .567, .920), (3.9, .536, .885), (4.2, .484, .862),
     (4.36, .442, .835), (4.45, .396, .775), (4.53, .343, .715), (L, .229, .655)],
    # 8 ridge along the bonnet, then roof rail
    [(0, .090, .410), (0.04, .200, .459), (0.12, .290, .518), (0.2, .318, .566), (0.3, .340, .612), (0.42, .362, .661), (0.55, .388, .698),
     (0.7, .418, .731), (0.85, .446, .758), (1.05, .482, .791), (1.35, .550, .829), (1.47, .590, .845), (1.60, .608, .910), (1.84, .600, 1.046), (2.06, .558, 1.180),
     (2.4, .565, 1.215), (2.65, .565, 1.203), (2.85, .558, 1.160), (3.18, .533, 1.085), (3.46, .500, 1.010), (3.7, .476, .932), (3.9, .444, .894),
     (4.2, .389, .867), (4.36, .354, .855), (4.45, .317, .785), (4.53, .273, .722), (L, .176, .658)],
    # 9 inner hood, then roof
    [(0, .040, .413), (0.04, .100, .463), (0.12, .150, .521), (0.2, .165, .570), (0.3, .175, .618), (0.42, .187, .668), (0.55, .200, .705),
     (0.7, .215, .738), (0.85, .230, .765), (1.05, .250, .798), (1.35, .325, .839), (1.42, .345, .851), (1.6, .375, .955), (1.8, .385, 1.077),
     (2.06, .375, 1.212), (2.4, .375, 1.277), (2.7, .372, 1.270), (3.1, .352, 1.203), (3.46, .325, 1.093), (3.7, .304, .990), (3.9, .275, .925),
     (4.09, .250, .892), (4.25, .233, .877), (4.36, .221, .868), (4.45, .202, .795), (4.53, .167, .727), (L, .106, .660)],
    # 10 top centre
    [(0, .0, .415), (0.04, .0, .465), (0.12, .0, .522), (0.2, .0, .571), (0.3, .0, .619), (0.42, .0, .670), (0.55, .0, .707),
     (0.7, .0, .740), (0.85, .0, .767), (1.05, .0, .800), (1.35, .0, .842), (1.40, .0, .853), (1.6, .0, .972), (1.8, .0, 1.096),
     (2.06, .0, 1.230), (2.2, .0, 1.275), (2.4, .0, 1.300), (2.7, .0, 1.294), (2.9, .0, 1.268), (3.1, .0, 1.226), (3.46, .0, 1.115),
     (3.7, .0, 1.008), (3.9, .0, .940), (4.09, .0, .900), (4.25, .0, .882), (4.36, .0, .872), (4.45, .0, .800), (4.53, .0, .730),
     (L, .0, .662)],
]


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
    t = (u - i)[:, None, None] if ctrl.ndim == 3 else (u - i)[:, None]
    return ((1 - t) ** 3 * c[i] + (3 * t ** 3 - 6 * t ** 2 + 4) * c[i + 1]
            + (-3 * t ** 3 + 3 * t ** 2 + 3 * t + 1) * c[i + 2] + t ** 3 * c[i + 3]) / 6


def grid(nx=300, ns=121, sigma=5.):
    """Points of the right half: array [section, station, xyz]."""
    s = np.linspace(0, 1, nx)
    x = CAP + (L - 2 * CAP) * (.35 * s + .65 * (.5 - .5 * np.cos(np.pi * s)))  # denser at both ends
    ctrl = []
    for line in LINES:
        k = np.array(line, float)
        ctrl.append(np.stack([x, smooth(pchip(k[:, 0], k[:, 1], x), sigma), smooth(pchip(k[:, 0], k[:, 2], x), sigma)], 1))
    ctrl = np.array(ctrl)
    # Pull the net out so that the spline passes close to the character lines
    net = ctrl.copy()
    for _ in range(2):
        e = np.concatenate([net[1:2] * [1, -1, 1], net, net[-2:-1] * [1, -1, 1]])
        net += .7 * (ctrl - (e[:-2] + 4 * e[1:-1] + e[2:]) / 6)
    p = bspline(net, ns)
    p[0, :, 1] = p[-1, :, 1] = 0
    p[:, :, 1] = np.maximum(p[:, :, 1], 0)
    return scoop(relax(p))


def relax(p, across=2.2, along=4.):
    """Evens out the front wings and bonnet, so that reflections run without ripples."""
    q = p.copy()
    k = np.exp(-.5 * (np.arange(-8, 9) / across) ** 2)
    e = np.concatenate([p[8:0:-1] * [1, -1, 1], p, p[-2:-10:-1] * [1, -1, 1]])
    q = sum(w * e[i:i + len(p)] for i, w in enumerate(k / k.sum()))
    for c in (1, 2):
        q[..., c] = np.stack([smooth(r, along) for r in q[..., c]])
    w = np.clip((1.40 - p[..., 0]) / .20, 0, 1) * np.clip((p[..., 0] - .06) / .15, 0, 1)
    w = (w * w * (3 - 2 * w))[..., None]
    q[..., 0] = p[..., 0]
    return p * (1 - w) + q * w


def scoop(p):
    """Air channel behind the front wheel: the door steps in below a crease that fades towards the rear."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    crease = .622 + .047 * (x - 1.24)
    fade = np.clip((2.45 - x) / 1.1, 0, 1) ** 1.4 * np.clip((x - 1.1) / .1, 0, 1)
    depth = np.clip((crease - z) / .016, 0, 1) * np.clip((z - .30) / .28, 0, 1) ** .8
    p[..., 1] = np.where(y > .7, y - .034 * fade * depth, y)
    return p


def mesh_data(**kw):
    """Closed, mirrored mesh as (verts, faces)."""
    p = grid(**kw)
    ns, nx, _ = p.shape
    ring = np.concatenate([p, p[-2:0:-1] * [1, -1, 1]])
    nr = len(ring)
    v = ring.transpose(1, 0, 2).reshape(-1, 3)
    f = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j)
         for i in range(nx - 1) for j in range(nr)]
    # Caps: strips that join the right and left halves of each end section
    v, m = list(map(tuple, v)), 8
    for i, flip in ((0, False), (nx - 1, True)):
        def row(j):
            a = i * nr + j
            if j in (0, ns - 1):
                return [a] * (m + 1)
            b, (x, y, z) = i * nr + nr - j, v[a]
            ids = [a]
            for k in range(1, m):
                e = 1 - 2 * k / m
                v.append((x + (CAP if flip else -CAP) * (1 - e * e), y * e, z))
                ids.append(len(v) - 1)
            return ids + [b]
        prev = row(0)
        for j in range(1, ns):
            cur = row(j)
            for k in range(m):
                q = list(dict.fromkeys([prev[k], prev[k + 1], cur[k + 1], cur[k]]))
                f.append(tuple(q[::-1] if flip else q))
            prev = cur
    v = np.array(v)
    # Relax both ends so that the caps blend into the sides
    e = np.array([(q[k], q[(k + 1) % len(q)]) for q in f for k in range(len(q))])
    e = np.concatenate([e, e[:, ::-1]])
    n = np.bincount(e[:, 0], minlength=len(v))[:, None]
    w = np.clip(np.maximum(.14 - v[:, 0], v[:, 0] - (L - .11)) / .12, 0, 1)[:, None] * .5
    for _ in range(110):
        a = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) for k in range(3)], 1) / n
        v = v + w * (a - v)
    # Rear bumper: the black part sits below an overhang and the reflectors lie in a groove
    y, z = np.abs(v[:, 1]), v[:, 2]
    step = np.clip((.566 - z) / .014, 0, 1) * np.clip((z - .30) / .16, 0, 1)
    groove = np.exp(-((z - .442) / .030) ** 4) * np.clip((y - .34) / .14, 0, 1)
    v[:, 0] -= (.012 * step + .012 * groove) * np.clip((v[:, 0] - 4.20) / .12, 0, 1)
    return v, f
