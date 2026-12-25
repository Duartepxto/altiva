"""Master body surface of the Honda NSX-R (NA2, 2002, Japanese market), modelled from scratch.

Units are metres. x runs from the nose (0) to the tail (4.430), y is the half
width, z is up. Each entry of LINES is a character line that runs along the car.
"""
import numpy as np

L = 4.430
CAP = .008  # depth of the rounded cap that closes each end
FRONT_AXLE, REAR_AXLE = .919, 3.449
HALF_WIDTH, HEIGHT = .905, 1.160

# Character lines from the bottom centre (0) to the top centre (10): x, y, z. Nose and tail are
# upright here; NOSE and TAIL then slide them back by height to give the real profile.
LINES = [
    # 0 floor centre
    [(0, .0, .250), (.006, .0, .190), (.02, .0, .140), (.05, .0, .120), (.3, .0, .118), (.6, .0, .128), (3.6, .0, .135), (3.9, .0, .160), (4.2, .0, .200), (4.36, .0, .232), (4.41, .0, .265), (L, .0, .330)],
    # 1 floor edge
    [(0,.16,.250), (.004,.26,.195), (.015,.33,.150), (.04,.40,.125), (.09,.52,.119), (.15,.65,.118), (.24,.715,.118), (.4,.735,.119), (.65, .75, .130), (2, .74, .135), (3.6, .77, .140), (3.9, .76, .165), (4.15,.72,.205), (4.30,.68,.228), (4.37,.60,.240), (4.40,.48,.255), (4.418,.33,.285), (L,.22,.340)],
    # 2 sill
    [(0,.20,.275), (.004,.30,.225), (.012,.37,.190), (.035,.44,.180), (.075,.55,.178), (.12,.645,.177), (.19,.716,.176), (.30,.765,.172), (.42,.803,.168), (.55, .826, .162), (.8, .848, .165), (1.1, .850, .165), (1.4, .835, .165), (2, .828, .165), (2.7, .832, .165), (3.1, .855, .168), (3.5, .872, .175), (3.8, .865, .195), (4.05, .825, .225), (4.18,.800,.245), (4.30,.755,.260), (4.35,.715,.268), (4.385,.64,.278), (4.408,.52,.295), (4.420,.37,.320), (L,.25,.360)],
    # 3 lower side, the crease along the doors
    [(0,.22,.320), (.003,.32,.320), (.010,.395,.322), (.035,.455,.325), (.08,.560,.330), (.13,.665,.335), (.19,.716,.338), (.30,.768,.344), (.42,.808,.350), (.55, .842, .355), (.75, .864, .365), (.95, .868, .370), (1.25, .855, .365), (1.45, .848, .362), (2, .846, .372), (2.7, .852, .392), (3.1, .884, .398), (3.45, .900, .400), (3.8, .888, .405), (4.05, .840, .410), (4.18,.812,.415), (4.30,.776,.417), (4.355,.748,.418), (4.385,.690,.420), (4.408,.570,.424), (4.420,.42,.428), (L,.28,.434)],
    # 4 widest point
    [(0,.22,.370), (.003,.31,.378), (.010,.385,.390), (.035,.448,.405), (.08,.550,.420), (.13,.650,.435), (.19,.705,.450), (.30,.762,.480), (.42,.806,.515), (.55, .842, .540), (.75, .868, .560), (.95, .876, .570), (1.25, .862, .575), (1.45, .855, .580), (2, .856, .590), (2.7, .868, .605), (3.1, .892, .612), (3.45, .905, .615), (3.8, .892, .600), (4.05, .842, .575), (4.18,.815,.555), (4.30,.780,.545), (4.355,.755,.538), (4.385,.700,.530), (4.408,.575,.520), (4.420,.42,.508), (L,.28,.494)],
    # 5 shoulder
    [(0,.20,.405), (.003,.285,.425), (.010,.355,.448), (.035,.415,.468), (.08,.510,.488), (.13,.592,.505), (.20,.655,.527), (.30,.705,.560), (.42,.760,.592), (.55, .800, .622), (.75, .828, .660), (.95, .838, .685), (1.25, .830, .695), (1.45, .826, .695), (2, .834, .715), (2.7, .846, .735), (3.1, .866, .748), (3.45,.868,.762), (3.8,.852,.765), (4.05, .808, .766), (4.18, .772, .765), (4.30, .738, .762), (4.355, .712, .755), (4.385, .672, .738), (4.408, .575, .705), (4.420, .43, .655), (L, .28, .590)],
    # 6 fender crest, then base of the side glass, then crest of the rear fender
    [(0,.17,.425), (.003,.24,.446), (.010,.30,.468), (.035,.36,.490), (.08,.435,.514), (.13,.500,.532), (.20,.560,.552), (.30,.615,.582), (.42,.665,.612), (.55, .690, .652), (.75, .702, .709), (.95, .705, .738), (1.12, .708, .748), (1.30, .722, .748), (1.45, .752, .738), (1.65, .757, .752), (2, .757, .778), (2.36, .754, .803), (2.7, .750, .815), (2.95, .742, .832), (3.2, .735, .848), (3.45, .728, .862), (3.8, .712, .869), (4.05, .690, .877), (4.18, .668, .887), (4.30, .642, .897), (4.355, .622, .900), (4.385, .600, .898), (4.408, .552, .880), (4.420, .43, .810), (L, .27, .690)],
    # 7 valley of the bonnet, then side glass, then side of the canopy
    [(0,.125,.438), (.003,.175,.458), (.010,.22,.478), (.035,.27,.502), (.08,.330,.526), (.13,.380,.545), (.20,.428,.564), (.30,.480,.591), (.42,.528,.625), (.55, .565, .662), (.75, .588, .712), (.95, .600, .738), (1.12, .615, .748), (1.30, .660, .754), (1.45, .712, .772), (1.65, .688, .835), (1.85, .652, .900), (2.05, .626, .945), (2.36, .616, .966), (2.67, .614, .960), (2.95, .618, .908), (3.2, .620, .872), (3.45, .612, .866), (3.8, .600, .862), (4.05, .580, .848), (4.18,.582,.822), (4.30,.578,.803), (4.355,.565,.794), (4.385,.530,.785), (4.408,.440,.771), (4.420,.31,.745), (L,.19,.695)],
    # 8 ridge along the bonnet, then A-pillar, edge of the roof and canopy
    [(0, .065, .446), (.006, .105, .468), (.02, .145, .488), (.05, .185, .514), (.1, .235, .540), (.2, .315, .571), (.3, .370, .600), (.42, .410, .636), (.55, .435, .675), (.75, .460, .722), (.95, .485, .752), (1.12, .515, .764), (1.28, .580, .766), (1.42, .640, .792), (1.6, .612, .876), (1.8, .570, .982), (1.95, .525, 1.055), (2.08, .508, 1.092), (2.36, .505, 1.108), (2.6, .500, 1.101), (2.75, .500, 1.064), (2.95, .495, .988), (3.1, .490, .942), (3.25, .485, .905), (3.42, .475, .874), (3.8, .465, .852), (4.05, .450, .832), (4.18,.435,.817), (4.30,.418,.801), (4.355,.390,.792), (4.385,.350,.783), (4.408,.275,.770), (4.420,.19,.748), (L,.12,.700)],
    # 9 inner bonnet, then roof and rear glass
    [(0, .035, .450), (.006, .055, .472), (.02, .075, .492), (.05, .100, .519), (.1, .130, .545), (.2, .175, .576), (.3, .205, .607), (.42, .225, .647), (.55, .235, .687), (.75, .245, .728), (.95, .255, .760), (1.12, .270, .775), (1.28, .310, .780), (1.38, .345, .798), (1.55, .345, .876), (1.75, .325, .996), (1.92, .305, 1.090), (2.08, .300, 1.131), (2.36, .300, 1.150), (2.6, .295, 1.134), (2.75, .290, 1.098), (2.95, .285, 1.030), (3.1, .280, .975), (3.25, .275, .921), (3.42, .270, .879), (3.8, .260, .848), (4.05, .250, .827), (4.18,.240,.813), (4.30,.230,.799), (4.355,.212,.791), (4.385,.190,.783), (4.408,.145,.771), (4.420,.10,.750), (L,.06,.706)],
    # 10 top centre
    [(0, .0, .452), (.006, .0, .474), (.02, .0, .494), (.05, .0, .521), (.1, .0, .547), (.2, .0, .578), (.3, .0, .610), (.42, .0, .652), (.55, .0, .692), (.75, .0, .732), (.95, .0, .764), (1.12, .0, .779), (1.25, .0, .784), (1.36, .0, .800), (1.55, .0, .895), (1.75, .0, 1.012), (1.90, .0, 1.092), (2.04, .0, 1.139), (2.20, .0, 1.156), (2.36, .0, 1.160), (2.52, .0, 1.152), (2.70, .0, 1.118), (2.82, .0, 1.084), (2.97, .0, 1.030), (3.1, .0, .977), (3.25, .0, .922), (3.42, .0, .880), (3.8, .0, .846), (4.05, .0, .825), (4.18,.0,.812), (4.30,.0,.798), (4.355,.0,.790), (4.385,.0,.783), (4.408,.0,.771), (4.420,.0,.751), (L,.0,.708)],
]
# How far the profile lies behind the foremost and rearmost point at each height
NOSE = [(0, .048), (.114, .042), (.176, .019), (.294, .006), (.36, .0), (.42, .004), (.455, .020), (.475, .034), (.52, .036), (1.5, .036)]
TAIL = [(0, .130), (.20, .115), (.26, .094), (.32, .064), (.40, .028), (.48, .0), (.545, .008), (.565, .020), (.585, .058), (.600, .090), (.610, .112), (.64, .122), (.672, .128), (.779, .116), (.80, .132), (1.5, .135)]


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
    rho = 1 + 14 * np.exp(-u / .05) + 14 * np.exp(-(L - u) / .05)
    c = np.concatenate([[0], np.cumsum((rho[1:] + rho[:-1]) / 2)])
    x = np.interp(np.linspace(0, c[-1], nx), c, u)
    return CAP + (L - 2 * CAP) * x / L


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


CREASE = ((.28, .40, .515, .57, .73, .83, 1.0, 1.1), (.405, .388, .383, .388, .399, .420, .448, .462))  # bonnet crease seen from above: x, y


def follow(p, ns):
    """Spreads the points of every section again so that one line of the mesh runs exactly along the bonnet crease, with closer lines beside it."""
    n, nx, _ = p.shape
    r, lo = round(.825 * (ns - 1)), round(.36 * (ns - 1))
    scale, out = (n - 1) / (ns - 1), np.empty((ns, nx, 3))
    for j in range(nx):
        x, y = p[-1, j, 0], p[:, j, 1]
        k = ease((x - .13) / .08) * ease((1.45 - x) / .33)
        s = np.arange(ns, dtype=float)
        if k > 0:
            a = int(np.argmax(y))
            at = np.interp(-np.interp(x, *CREASE), -y[a:], np.arange(a, n)) / scale
            u, v = (r - s[lo:r + 1]) / (r - lo), (s[r:] - r) / (ns - 1 - r)
            t = s.copy()
            t[lo:r + 1] = at - (at - lo) * u * (.45 + .55 * u)
            t[r:] = at + (ns - 1 - at) * v * (.40 + .60 * v)
            s += (t - s) * k
        for c in range(3):
            out[:, j, c] = np.interp(s * scale, np.arange(n), p[:, j, c])
    return out


def grid(nx=300, ns=185, sigma=3.):
    """Points of the right half: array [section, station, xyz]."""
    x = stations(nx)
    ctrl = []
    for line in LINES:
        k = np.array(line, float)
        ctrl.append(np.stack([x, smooth(pchip(k[:, 0], k[:, 1], x), sigma * nx / 300), smooth(pchip(k[:, 0], k[:, 2], x), sigma * nx / 300)], 1))
    ctrl = np.array(ctrl)
    # Pull the net out so that the spline passes close to the character lines
    net = ctrl.copy()
    for _ in range(3):
        e = np.concatenate([net[1:2] * [1, -1, 1], net, net[-2:-1] * [1, -1, 1]])
        net += .7 * (ctrl - (e[:-2] + 4 * e[1:-1] + e[2:]) / 6)
    p = bspline(net, 4 * (ns - 1) + 1)
    p[0, :, 1] = p[-1, :, 1] = 0
    p[:, :, 1] = np.maximum(p[:, :, 1], 0)
    return detail(follow(lean(p), ns))


def lean(p):
    x, z = p[..., 0].copy(), p[..., 2]
    for table, d, s in ((NOSE, x, 1), (TAIL, L - x, -1)):
        k = np.array(table)
        p[..., 0] += s * pchip(k[:, 0], k[:, 1], z.ravel()).reshape(z.shape) * ease(1 - d / .60)
    return p


def detail(p):
    """Side detail: the crease along the lower doors and the soft lips of the wheel arches."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    side = ease((y - .66) / .14)
    crease = .378 + .022 * (x - 2)
    d = z - crease
    along = ease((x - 1.32) / .20) * ease((3.05 - x) / .30)
    y = y + side * along * (.0055 * np.exp(-np.maximum(d, 0) / .05) * ease((d + .004) / .008) - .0045 * np.exp(-np.maximum(-d, 0) / .05) * (d < .0))
    for ax, r0, h in ((FRONT_AXLE, .358, .006), (REAR_AXLE, .384, .005)):
        r = np.hypot(x - ax, z - .305)
        y = y + side * h * np.exp(-((r - r0) / .05) ** 2) * (z > .2)
    p[..., 1] = y
    # Nose: the sharp edge from corner to corner above the number plate
    dz = z - np.interp(y, (.023, .160, .328, .454, .536), (.470, .472, .475, .485, .497))
    w = .0045 * np.exp(-np.abs(dz) / np.where(dz > 0, .016, .012)) * ease((.62 - y) / .10) * (x < .40) * ease((.40 - x) / .15) * ease((x - .040) / .040)
    n = np.stack([(x - .55) / .30, y / .80], -1)
    p[..., :2] += w[..., None] * n / (np.linalg.norm(n, axis=-1)[..., None] + 1e-9)
    # Bonnet: a sharp crease between the centre and the fenders, steep on the fender side, that deepens towards the windscreen
    top = z > .50
    d = y - np.interp(x, *CREASE)
    deep = np.interp(x, (.17, .28, .42, .60, .80, 1.02), (0, .0070, .0115, .0190, .0270, .0250)) * ease((1.10 - x) / .07)
    p[..., 2] -= top * deep * np.exp(-np.abs(d) / np.where(d > 0, .030, .052))
    # The bonnet swells towards the lip of the air outlet and is flat again behind it
    swell = np.where(x < .565, ease((x - .37) / .195), ease((.86 - x) / .295))
    p[..., 2] += top * .0085 * swell * ease((.345 - y) / .115)
    # Boot: the deck stays flat up to the lid's edge, then a short steep wall climbs to the fender
    y = p[..., 1]
    end = np.interp(x, (3.75, 4.0, 4.30), (.672, .650, .606))
    t = np.clip((y - .40) / (end - .40), 0, 1)
    k = ease((x - 3.72) / .30) * (z > .76) * (t > 0) * (t < 1)
    p[..., 1] = y + k * ((end - .40) * (1 - (1 - t) ** 2.6) + .40 - y) * .9
    # Its rear edge is straight and level, right above the lamps, and ends at the feet of the wing
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    flat = .8277 - .1402 * (x - 3.988) + .018 * (x - 3.988) ** 2
    wall = np.interp(x, (4.0, 4.24, 4.30), (.612, .590, .580))
    inner = np.arange(len(p))[:, None] >= np.argmax(z, 0)[None]
    k = ease((x - 3.96) / .22) * (1 - ease((y - wall) / .015)) * (inner | (z > flat))
    p[..., 2] = z + (flat - z) * k
    p[..., 0] = x + (x[-1][None] - x) * k  # the whole deck of a section in one line across
    # Door: the line that starts halfway along the door and deepens into the air intake
    y = p[..., 1]
    line = np.interp(x, (1.75, 2.0, 2.4, 2.74), (.580, .598, .624, .6435))
    d = line - z
    a = .0105 * ease((x - 1.72) / 1.0) * ease((2.80 - x) / .05) * (y > .6)
    p[..., 1] = y - a * ease((d + .003) / .010) * np.exp(-np.maximum(d - .010, 0) / .075)
    # Undercut of the front bumper: below the crease at z .39 the corner falls back to the joint, then flares out to the lip
    w = np.where(z > .335, ease((.394 - z) / .050), ease((z - .235) / .100)) * ease((.40 - x) / .22) * ease((y - .30) / .16)
    n = np.stack([(.55 - x) / .30, -y / .80], -1)
    n /= np.linalg.norm(n, axis=-1)[..., None] + 1e-9
    p[..., 0] += .012 * w * n[..., 0]
    p[..., 1] += .012 * w * n[..., 1]
    return p


def climb(z, step):
    """Nearest line that never falls back on itself."""
    up, down = np.maximum.accumulate(z), np.minimum.accumulate(z[::-1])[::-1]
    q = (up + down) / 2
    flat = np.abs(up - down) > 1e-6
    for _ in range(30):
        a = np.convolve(np.pad(q, 1, mode="edge"), (.25, .5, .25), "valid")
        q = np.where(np.convolve(flat, np.ones(9), "same") > 0, a, q)
    return np.maximum.accumulate(q + step * np.arange(len(q))) - step * np.arange(len(q)) * .5


def mesh_data(**kw):
    """Closed, mirrored mesh as (verts, faces)."""
    p = grid(**kw)
    # Bring the widest point to the official width
    over = p[..., 1].max() - HALF_WIDTH
    p[..., 1] -= over * ease((p[..., 1] - .60) / (p[..., 1].max() - .60))
    ns, nx, _ = p.shape
    # The front cap joins the two halves of the first section straight across, so that section may not dip on its way up
    a, reach = ns // 3, max(6, nx // 14)
    for i in range(reach):
        z = p[a:, i, 2]
        p[a:, i, 2] += (climb(z, 2e-5) - z) * ease(1 - i / reach)
    ring = np.concatenate([p, p[-2:0:-1] * [1, -1, 1]])
    nr = len(ring)
    v = ring.transpose(1, 0, 2).reshape(-1, 3)
    f = [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j)
         for i in range(nx - 1) for j in range(nr)]
    # Caps: strips that join the right and left halves of each end section
    v, m = list(map(tuple, v)), 16
    end = p[:, -1]
    peak = ns // 2 + int(np.argmax(end[ns // 2:ns * 3 // 4, 2]))  # at the back the boot deck lies lower than the fenders beside it
    deck = lambda y: float(np.interp(abs(y), end[peak:, 1][::-1], end[peak:, 2][::-1]))
    for i, tail in ((0, False), (nx - 1, True)):
        top = peak if tail else ns - 1

        def row(j):
            a = i * nr + j
            if j in (0, ns - 1):
                return [a] * (m + 1)
            b, (x, y, z) = i * nr + nr - j, v[a]
            ids = [a]
            for k in range(1, m):
                e = 1 - 2 * k / m
                h = z if not tail or z < .69 else .69 + (z - .69) * (deck(y * e) - .69) / (end[peak, 2] - .69)
                v.append((x + (CAP if tail else -CAP) * (1 - e * e) * min(1, (y / .09) ** 2), y * e, h))
                ids.append(len(v) - 1)
            return ids + [b]
        prev = row(0)
        for j in range(1, top + 1):
            cur = row(j)
            for k in range(m):
                q = list(dict.fromkeys([prev[k], prev[k + 1], cur[k + 1], cur[k]]))
                f.append(tuple(q[::-1] if tail else q))
            prev = cur
        if tail:  # close the last strip onto the edge of the deck
            edge = [i * nr + j for j in range(top, ns)] + [i * nr + nr - j for j in range(ns - 2, top - 1, -1)]
            a, b = 0, 0
            while a < m or b < len(edge) - 1:
                if b == len(edge) - 1 or (a < m and v[prev[a + 1]][1] >= v[edge[b + 1]][1]):
                    q, a = (prev[a], prev[a + 1], edge[b]), a + 1
                else:
                    q, b = (prev[a], edge[b + 1], edge[b]), b + 1
                if len(set(q)) == 3:
                    f.append(q[::-1])
    v = np.array(v)
    # Relax both ends so that the caps blend into the sides
    e = np.array([(q[k], q[(k + 1) % len(q)]) for q in f for k in range(len(q))])
    e = np.concatenate([e, e[:, ::-1]])
    n = np.bincount(e[:, 0], minlength=len(v))[:, None]
    w = np.clip(np.maximum(.05 - v[:, 0], v[:, 0] - (L - .04)) / .04, 0, 1)[:, None] * .5
    for _ in range(40):
        a = np.bincount(e[:, 0], v[e[:, 1], 0], len(v))[:, None] / n
        v[:, :1] += w * (a - v[:, :1])  # along the car only: moving points sideways as well would crumple the centre
    return v, f
