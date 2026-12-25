"""Master body surface of the Honda S2000 CR (AP2, 2008), modelled from scratch from measured photographs.

Units are metres. x runs from the nose (0) to the tail (4.120), y is the half width, z is up. The photographed
car sat 12 mm low, so z here is 12 mm less than the height above the ground; build.py lifts the finished car.
Each entry of LINES is a character line that runs along the car.
"""
import numpy as np

L = 4.120
CAP = .010  # depth of the rounded cap that closes each end
FRONT_AXLE, REAR_AXLE = .801, 3.201
ARCH_F, ARCH_R = (.810, .297, .353), (3.200, .289, .345)  # centre x, z and radius of the wheel openings

# Character lines from the bottom centre (0) to the top centre (10): x, y, z. Nose and tail are
# upright here; NOSE and TAIL then slide them back by height to give the real profile.
LINES = [
    # 0 floor centre
    [(0, 0, .245), (.01, 0, .200), (.03, 0, .170), (.08, 0, .158), (.2, 0, .152), (.5, 0, .152), (3.3, 0, .158), (3.6, 0, .180), (3.8, 0, .212), (4.0, 0, .248), (4.08, 0, .262), (4.11, 0, .285), (L, 0, .320)],
    # 1 floor edge
    [(0, .07, .245), (.01, .16, .200), (.03, .27, .170), (.08, .40, .158), (.15, .50, .154), (.3, .62, .153), (.6, .70, .155), (1.3, .70, .154), (3.2, .70, .155), (3.6, .62, .182), (3.8, .56, .216), (4.0, .45, .255), (4.06, .34, .265), (4.09, .23, .274), (4.11, .12, .296), (L, .06, .330)],
    # 2 sill
    [(0, .12, .270), (.01, .21, .228), (.03, .325, .200), (.05, .400, .192), (.1, .515, .186), (.2, .655, .186), (.3, .745, .178), (.4, .800, .173), (.6, .838, .168), (.9, .838, .166), (1.27, .795, .163), (1.7, .778, .162), (2.4, .776, .163), (2.8, .795, .168), (3.1, .835, .180), (3.35, .830, .200), (3.5, .782, .214), (3.7, .728, .245), (3.87, .675, .280), (4.0, .592, .295), (4.06, .485, .302), (4.09, .35, .312), (4.11, .20, .335), (L, .11, .372)],
    # 3 lower side
    [(0, .165, .385), (.01, .245, .375), (.03, .390, .365), (.06, .480, .358), (.1, .560, .353), (.2, .690, .350), (.3, .775, .348), (.4, .826, .347), (.6, .860, .346), (.85, .864, .345), (1.05, .842, .342), (1.27, .812, .338), (1.7, .797, .335), (2.4, .795, .336), (2.8, .813, .345), (3.05, .850, .360), (3.2, .869, .366), (3.32, .862, .370), (3.5, .808, .375), (3.7, .758, .380), (3.87, .720, .388), (4.0, .652, .395), (4.06, .545, .400), (4.09, .405, .406), (4.11, .24, .418), (L, .145, .435)],
    # 4 widest point
    [(0, .18, .445), (.01, .262, .447), (.03, .405, .450), (.06, .497, .453), (.1, .575, .457), (.2, .700, .467), (.3, .783, .478), (.4, .832, .490), (.6, .864, .508), (.85, .870, .525), (1.05, .848, .540), (1.27, .820, .552), (1.7, .806, .562), (2.4, .805, .562), (2.8, .826, .552), (3.05, .862, .545), (3.2, .8755, .541), (3.32, .868, .539), (3.5, .815, .536), (3.7, .766, .532), (3.87, .729, .528), (4.0, .664, .522), (4.06, .555, .518), (4.09, .415, .515), (4.11, .25, .512), (L, .15, .508)],
    # 5 shoulder, outside
    [(0, .165, .478), (.01, .245, .485), (.03, .380, .492), (.06, .470, .505), (.1, .548, .522), (.2, .672, .557), (.3, .752, .586), (.4, .800, .611), (.6, .838, .644), (.85, .846, .668), (1.05, .830, .690), (1.27, .812, .705), (1.7, .797, .715), (2.4, .796, .722), (2.8, .812, .722), (3.05, .840, .718), (3.2, .848, .714), (3.32, .842, .714), (3.5, .797, .714), (3.7, .750, .716), (3.87, .708, .713), (4.0, .628, .706), (4.06, .510, .698), (4.09, .370, .690), (4.11, .21, .675), (L, .125, .630)],
    # 6 fender crest, then base of the side glass, then haunch
    [(0, .13, .495), (.01, .19, .507), (.03, .305, .521), (.06, .385, .540), (.1, .450, .562), (.2, .560, .610), (.3, .632, .645), (.4, .675, .672), (.6, .718, .714), (.85, .738, .748), (1.05, .742, .772), (1.27, .740, .797), (1.5, .738, .818), (1.7, .737, .833), (2.0, .739, .852), (2.4, .740, .874), (2.76, .741, .893), (3.0, .742, .900), (3.2, .736, .902), (3.4, .714, .900), (3.6, .684, .891), (3.8, .646, .874), (3.9, .617, .863), (4.0, .560, .846), (4.06, .455, .828), (4.09, .325, .815), (4.11, .18, .800), (L, .10, .735)],
    # 7 bonnet shut line, then side glass, then the deck beside the boot lid
    [(0, .095, .500), (.006, .13, .510), (.018, .215, .526), (.04, .300, .545), (.08, .362, .578), (.13, .392, .605), (.2, .420, .637), (.35, .470, .685), (.5, .502, .718), (.8, .545, .766), (1.1, .588, .806), (1.3, .614, .828), (1.5, .640, .845), (1.62, .665, .842), (1.72, .690, .850), (1.80, .697, .890), (1.90, .690, .942), (2.0, .681, .975), (2.12, .674, 1.000), (2.4, .670, 1.018), (2.65, .670, 1.022), (2.85, .675, 1.016), (2.98, .686, .996), (3.08, .700, .965), (3.18, .694, .938), (3.3, .660, .922), (3.5, .610, .917), (3.7, .575, .908), (3.88, .530, .890), (4.0, .465, .872), (4.06, .375, .855), (4.09, .265, .842), (4.11, .145, .826), (L, .08, .760)],
    # 8 ridge along the bonnet, then A-pillar and top of the side glass, then C-pillar
    [(0, .062, .503), (.005, .085, .513), (.014, .140, .529), (.03, .200, .546), (.08, .255, .581), (.13, .275, .608), (.2, .295, .641), (.35, .335, .690), (.5, .362, .725), (.8, .402, .784), (1.1, .438, .821), (1.3, .475, .837), (1.45, .535, .848), (1.60, .618, .846), (1.70, .654, .848), (1.80, .652, .912), (1.90, .641, .990), (2.0, .627, 1.055), (2.1, .612, 1.105), (2.2, .598, 1.134), (2.4, .584, 1.150), (2.65, .578, 1.155), (2.80, .583, 1.140), (2.92, .594, 1.103), (3.03, .612, 1.045), (3.13, .632, .982), (3.22, .632, .942), (3.32, .600, .927), (3.5, .520, .925), (3.7, .435, .915), (3.88, .390, .896), (4.0, .340, .880), (4.06, .272, .867), (4.09, .195, .856), (4.11, .105, .840), (L, .055, .775)],
    # 9 inner bonnet, then roof, then rear glass
    [(0, .032, .505), (.005, .042, .515), (.012, .068, .530), (.028, .100, .546), (.08, .125, .583), (.2, .150, .643), (.35, .172, .692), (.5, .190, .728), (.8, .215, .788), (1.1, .240, .824), (1.3, .262, .839), (1.44, .310, .850), (1.55, .370, .872), (1.70, .415, .940), (1.85, .428, 1.042), (1.97, .432, 1.120), (2.08, .430, 1.180), (2.22, .428, 1.215), (2.4, .428, 1.231), (2.65, .428, 1.235), (2.80, .432, 1.217), (2.92, .440, 1.177), (3.06, .455, 1.100), (3.2, .470, 1.012), (3.30, .470, .958), (3.38, .440, .932), (3.55, .330, .930), (3.7, .240, .920), (3.88, .205, .902), (4.0, .178, .886), (4.06, .140, .873), (4.09, .100, .862), (4.11, .053, .846), (L, .028, .782)],
    # 10 top centre
    [(0, 0, .506), (.005, 0, .516), (.012, 0, .531), (.028, 0, .546), (.08, 0, .584), (.14, 0, .618), (.2, 0, .644), (.35, 0, .693), (.5, 0, .729), (.62, 0, .753), (.8, 0, .787), (.937, 0, .807), (1.1, 0, .824), (1.24, 0, .837), (1.40, 0, .851), (1.50, 0, .866), (1.62, 0, .925), (1.772, 0, 1.026), (1.90, 0, 1.128), (1.99, 0, 1.186), (2.07, 0, 1.221), (2.238, 0, 1.249), (2.403, 0, 1.258), (2.568, 0, 1.257), (2.732, 0, 1.245), (2.847, 0, 1.223), (2.962, 0, 1.186), (3.06, 0, 1.137), (3.224, 0, 1.050), (3.35, 0, .974), (3.42, 0, .938), (3.55, 0, .931), (3.7, 0, .921), (3.88, 0, .903), (4.0, 0, .888), (4.06, 0, .876), (4.09, 0, .866), (4.11, 0, .849), (L, 0, .785)],
]
# How far the profile lies behind the foremost and rearmost point at each height
NOSE = [(0, .055), (.2, .045), (.33, .032), (.40, .006), (.45, 0), (.50, .022), (.54, .055), (.60, .088), (.66, .100), (1.5, .100)]
TAIL = [(0, .115), (.22, .088), (.33, .038), (.40, .010), (.47, 0), (.55, .005), (.60, .025), (.645, .066), (.70, .083), (.78, .098), (.84, .116), (.87, .132), (.92, .16), (1.5, .16)]
FADE = .60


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


ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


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
    return lean(p)


def lean(p):
    x, z = p[..., 0].copy(), p[..., 2]
    for table, d, s in ((NOSE, x, 1), (TAIL, L - x, -1)):
        k, t = np.array(table), np.clip(1 - d / FADE, 0, 1)
        p[..., 0] += s * pchip(k[:, 0], k[:, 1], z.ravel()).reshape(z.shape) * t * t * (3 - 2 * t)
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
    w = np.clip(np.maximum(.09 - v[:, 0], v[:, 0] - (L - .08)) / .08, 0, 1)[:, None] * .5
    for _ in range(40):
        a = np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) for k in range(3)], 1) / n
        v = v + w * (a - v)
    return details(v, f), f


# Corner of the front bumper, triangulated from two photographs: shift along x at a given y and z
PULL = np.array([(.511, .361, -.005), (.506, .316, -.008), (.490, .267, -.012), (.478, .246, -.018), (.81, .404, -.015), (.777, .380, -.020), (.742, .356, -.026), (.710, .332, -.032), (.675, .308, -.034), (.640, .288, -.036), (.604, .268, -.036), (.568, .250, -.034), (.533, .236, -.032), (.497, .225, -.028),
                 (.743, .491, .022), (.689, .488, .020), (.648, .483, .016), (.608, .478, .012), (.543, .470, .010), (.463, .467, 0), (.428, .514, .008), (.449, .512, .022), (.471, .509, .034), (.496, .510, .042), (.521, .511, .046), (.549, .513, .050), (.580, .515, .054), (.611, .517, .056), (.643, .518, .056), (.669, .521, .054), (.692, .528, .048), (.707, .538, .038), (.721, .550, .026),
                 (.90, .30, 0), (.90, .42, 0), (.90, .52, 0), (.85, .60, 0), (.72, .62, 0), (.60, .62, 0), (.50, .62, -.008), (.45, .60, -.012), (.40, .57, 0), (.36, .52, 0), (.36, .47, 0), (.36, .40, 0), (.36, .33, 0), (.36, .26, 0), (.30, .20, 0), (.62, .40, -.006), (.70, .42, -.004)])


def pull(y, z):
    """Smooth field through the values of PULL."""
    k = lambda a, b: np.exp(-((a[:, None, 0] - b[None, :, 0]) / .075) ** 2 - ((a[:, None, 1] - b[None, :, 1]) / .045) ** 2)
    w = np.linalg.solve(k(PULL, PULL) + np.eye(len(PULL)) * .12, PULL[:, 2])
    return k(np.stack([y, z], 1), PULL) @ w


def crest(t, inner, outer, soft=.006):
    """1 on the crease (t = 0), falling in a straight slope on one side and in a hollow curve on the other."""
    c = lambda t: np.clip(np.where(t < 0, 1 + t / inner, np.exp(-np.maximum(t, 0) / outer)), 0, 1)
    k = np.linspace(-2, 2, 13)  # softened, as pressed steel is
    return sum(w * c(t + soft * q) for q, w in zip(k, np.exp(-.5 * k * k))) / np.exp(-.5 * k * k).sum()


SHUT = np.array([(.17, .400), (.228, .420), (.324, .455), (.492, .500), (.804, .560), (1.143, .614), (1.497, .662), (1.62, .69)])  # crest of the wings beside the bonnet


def details(v, f):
    """Pressed creases, moved along the normal: wheel arches, the ledge under the headlights, the bumper shelf, sills, bonnet and roof."""
    k = v[:, 0] < .75
    v = v.copy()
    v[k, 0] += pull(np.abs(v[k, 1]), v[k, 2]) * ease((.70 - v[k, 0]) / .30)
    q = np.array([tuple(c) + (c[-1],) * (4 - len(c)) for c in f])
    n, g = np.zeros_like(v), np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    for k in range(4):
        np.add.at(n, q[:, k], g)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    n *= np.sign(np.sum(n * (v - [2.1, 0, .6]), axis=1))[:, None]
    x, y, z = v[:, 0], np.abs(v[:, 1]), v[:, 2]
    side = ease((y - .60) / .12)
    d = np.zeros(len(v))
    for ax, az, r0 in (ARCH_F, ARCH_R):  # rolled lip round the opening and a soft bulge outside it
        r = np.hypot(x - ax, z - az)
        up = ease((z - .17) / .12) * ease((.80 - z) / .10)
        d += side * .0055 * crest(r - r0 - .030, .10, .055, .012) * up
    # Ledge under the headlights, sharp from arch to arch
    zc = np.interp(y, [0, .30, .40, .476, .582, .691, .775, .833], [.478, .474, .470, .464, .474, .490, .497, .502])
    d += .0085 * crest(z - zc, .030, .050, .0045) * ease((.50 - x) / .12)
    # Edge along the top of the rear bumper
    zc = np.interp(y, [0, .26, .476, .663, .72, .79], [.628, .625, .620, .610, .604, .590])
    d += .0070 * crest(z - zc, .10, .030, .0040) * ease((x - 3.46) / .16)
    # Sill: the door ends in an edge and the panel below it steps in
    line = .262 + .012 * ease((x - 2.55) / .2)
    step = side * .013 * ease((line - z) / .010) * ease((x - 1.42 + (.262 - z) * 1.5) / .03) * ease((2.80 - x) / .10)
    # Shoulder line from the front wheel to the haunch
    zc = .728 + .022 * (x - 1.70)
    d += side * .0030 * crest(z - zc, .10, .06, .010) * ease((x - 1.05) / .30) * ease((3.0 - x) / .35)
    # Fullest point of the car, above the rear axle
    d += side * .0015 * np.exp(-((x - 3.20) / .36) ** 2 - ((z - .59) / .15) ** 2)
    # Wings rise beside the bonnet
    e = np.abs(y - np.interp(x, SHUT[:, 0], SHUT[:, 1]))
    d += .0050 * np.exp(-(e / .034) ** 2) * ease((x - .10) / .20) * ease((1.66 - x) / .16) * ease((z - .56) / .05)
    # Two faint edges along the hardtop
    d += .0032 * np.exp(-np.abs(y - .405) / .030) * ease((x - 2.05) / .12) * ease((2.95 - x) / .20) * ease((z - 1.10) / .05)
    out = v + n * d[:, None]
    out[:, 1] -= np.sign(v[:, 1]) * step  # straight inwards: along the normal it would fold at the lower edge
    return out
