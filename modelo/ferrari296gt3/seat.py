"""Race seat (carbon shell, black cloth pads, head wings) and the red six-point harness."""
from controls import DRIVER, box, frame, solid
from kit import *  # noqa: F403
from parts import *  # noqa: F403

COL = "Seat"
# x, z of the driver's side of the shell, half width inside, depth of the side bolsters, how far the bolster leans out
LINE = [(1.075, .372, .205, .060, .10), (1.120, .388, .212, .100, .10), (1.200, .356, .216, .125, .08), (1.290, .312, .218, .140, .06), (1.360, .292, .218, .150, .05), (1.418, .306, .216, .160, .05), (1.452, .360, .214, .165, .08), (1.470, .440, .216, .150, .14),
        (1.484, .530, .226, .130, .20), (1.496, .620, .240, .135, .20), (1.506, .700, .246, .150, .14), (1.514, .765, .226, .150, .08), (1.520, .815, .180, .165, .10), (1.526, .870, .148, .200, .14), (1.532, .930, .142, .205, .14), (1.538, .980, .132, .150, .12), (1.543, 1.004, .112, .070, .10)]


class Shell:
    def __init__(self):
        p = np.array(LINE)
        k = np.arange(len(p))
        from surface import pchip
        f = np.linspace(0, len(p) - 1, 400)
        self.t = f
        self.p = np.stack([pchip(k, p[:, i], f) for i in range(5)], 1)

    def at(self, t, a, out=0.):
        """t runs along the line, a from -1.6 to 1.6 across: |a| < 1 is the middle, beyond that the bolster."""
        x, z, w, d, lean = (float(np.interp(t, self.t, self.p[:, i])) for i in range(5))
        q = [Vector([float(np.interp(t + e, self.t, self.p[:, i])) for i in (0, 1)]) for e in (-.12, .12)]
        e = (q[1] - q[0]).normalized()
        n = Vector((-e.y, 0, e.x))
        s = 1 if a >= 0 else -1
        a = abs(a)
        r = min(.055, d * .6)  # radius between the seat and its side
        run = [(0, 0), (w - r, 0)] + [(w - r + r * math.sin(k), r - r * math.cos(k)) for k in np.linspace(.2, 1.45, 7)] + [(w + lean * (d - r), d)]
        seg = np.concatenate([[0], np.cumsum([math.dist(i, j) for i, j in zip(run, run[1:])])])
        u = a * seg[1] if a < 1 else seg[1] + (a - 1) / .6 * (seg[-1] - seg[1])
        y, h = (float(np.interp(u, seg, [i[j] for i in run])) for j in (0, 1))
        y2, h2 = (float(np.interp(u + .002, seg, [i[j] for i in run])) for j in (0, 1))
        if u + .002 > seg[-1]:
            y1, h1 = (float(np.interp(u - .002, seg, [i[j] for i in run])) for j in (0, 1))
            dy, dh = y - y1, h - h1
        else:
            dy, dh = y2 - y, h2 - h
        m = math.hypot(dy, dh) or 1
        ny, nh = -dh / m, dy / m
        return Vector((x, DRIVER, z)) + n * (h + nh * out) + Vector((0, s * (y + ny * out), 0))


def strap(name, path, w, facing, mat="belt", t=.0011, col="Interior"):
    """Webbing: a flat band along a path; facing gives the direction its face looks."""
    path = [Vector(p) for p in path]
    rows = []
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = d.cross(Vector(facing(i / (len(path) - 1)))).normalized()
        n = side.cross(d).normalized()
        rows.append([p + side * a + n * b for a, b in ((-w, 0), (-w * .95, t), (w * .95, t), (w, 0), (w * .95, -t), (-w * .95, -t))])
    return loft(name, rows, mat, col, True, True, 50)


def pad(S, name, t0, t1, a0, a1, h, mat="cloth", edge=.0, groove=(), nt=40, na=22):
    """Cushion on the shell: full in the middle, rolled at its edges."""
    ts, as_ = np.linspace(t0, t1, nt), np.linspace(a0, a1, na)

    def full(i, n, k):
        q = min(i, n - 1 - i) / (n - 1) * 2
        return min(1, (1 - (1 - min(1, q * k)) ** 2.6))
    rows = []
    for i, t in enumerate(ts):
        rows.append([])
        for j, a in enumerate(as_):
            f = min(full(i, nt, 5.), full(j, na, 3.6))
            g = sum(.35 * math.exp(-((t - c) / .05) ** 2) for c in groove)
            rows[-1].append(S.at(t, a, .0015 + h * f * (1 - g) + edge))
    v, fc = skin(rows, False)
    o = add(name, v, fc, mat, COL, 80)
    uv_set(o, lambda i: (float(as_[i % na]) * .22 / .05, float(ts[i // na]) * .075 / .05))
    return o


def seat():
    S = Shell()
    n = len(LINE) - 1
    ts = np.linspace(0, n, 100)
    qa = np.concatenate([np.linspace(-1.6, -1, 12), np.linspace(-.9, .9, 13), np.linspace(1, 1.6, 12)])
    front = [[S.at(t, a) for a in qa] for t in ts]
    # Openings for the shoulder belts are covered by dark sleeves; the shell itself is a closed skin
    rear = [[S.at(t, a, -.0060) for a in qa] for t in ts]
    loft("seat_shell", front, "carbon", COL, angle=70)
    loft("seat_shell_outside", rear, "carbon", COL, angle=70)
    for i, (f, r) in enumerate((([row[0] for row in front], [row[0] for row in rear]), ([row[-1] for row in front], [row[-1] for row in rear]), (front[0], rear[0]), (front[-1], rear[-1]))):
        c = [a.lerp(b, .5) for a, b in zip(f, r)]
        tube(f"seat_shell_rim{i + 1}", c[::2] + [c[-1]], .0042, "carbon", COL, 12)
    # Pads
    for s, nm in SIDES:
        pad(S, f"seat_pad_thigh_{nm}", .25, 4.9, *sorted((s * .06, s * .93)), .026, groove=(2.6,))
        pad(S, f"seat_pad_side_{nm}", .10, 5.4, *sorted((s * 1.02, s * 1.585)), .034, groove=(1.5,))
        pad(S, f"seat_pad_rib_{nm}", 6.2, 10.4, *sorted((s * 1.02, s * 1.57)), .026)
        pad(S, f"seat_pad_head_{nm}", 11.95, 15.2, *sorted((s * 1.04, s * 1.58)), .024)
        pad(S, f"seat_pad_back_{nm}", 5.9, 8.4, *sorted((s * .05, s * .93)), .020)
        pad(S, f"seat_pad_shoulder_{nm}", 8.6, 11.0, *sorted((s * .05, s * .93)), .018)
    pad(S, "seat_pad_head", 11.5, 15.4, -.90, .90, .024)
    # Eyelets and maker's label
    for i, (t, a) in enumerate(((11.25, -.30), (11.25, .30), (15.65, 0.))):
        p = S.at(t, a, .004)
        m = (S.at(t, a, .02) - p).normalized()
        revolve(f"seat_eyelet{i + 1}", p, m, [(.0115, -.002), (.0115, .0010), (.0095, .0022), (.0060, .0014), (.0056, -.002)], "mark_white", COL, 32)
    lay = lambda a, b, h=0.: S.at(8.50 + b * 12.6, -a / .20, .0215 + h)
    sheet("seat_label", box(-.0650, -.0140, .0650, .0140, .001), [], lambda a, b: lay(a, b), "label_yellow", COL, .008)
    text("seat_label_text", "Sabelt", lambda a, b: lay(a, b, .0007), .0170, "black", COL)
    # Mounting sides
    for s, nm in SIDES:
        y = DRIVER + s * .236
        slab(f"seat_mount_{nm}", rounded([(1.130, .108), (1.420, .108), (1.430, .250), (1.380, .330), (1.200, .330), (1.120, .260)], .02, 5), "y", y - .003, y + .003, "alu_dark", COL, .001)
        slab(f"seat_mount_foot_{nm}", box(1.110, y - .022, 1.440, y + .022, .004), "z", .1035, .1095, "alu_dark", COL, .001)
        for i, (x, z) in enumerate(((1.20, .285), (1.37, .285), (1.16, .130), (1.40, .130))):
            screw(f"seat_mount_screw{i + 1}_{nm}", (x, y + s * .003, z), (0, s, 0), .0070, "bolt_black", COL)
    harness(S)


def harness(S):
    buckle = S.at(4.95, 0, .105)

    face = Vector((-.80, 0, .60)).normalized()
    for s, nm in SIDES:
        a = lambda t, u, h: S.at(t, s * u, h)
        path = curve([Vector((1.545, DRIVER + s * .090, .690)), Vector((1.560, DRIVER + s * .088, .775)), a(11.42, .55, .018), a(11.0, .53, .034), a(9.8, .48, .046), a(8.3, .42, .062), buckle + (a(8.3, .42, .062) - buckle).normalized() * .088], 10)
        look = lambda q: (-.9, 0, .25 + .5 * max(0, .3 - q) * 3)
        strap(f"harness_shoulder_{nm}", path, .0375, look, "belt_red", .0012, COL)
        # Sleeve where the belt passes through the shell
        q = a(11.42, .55, .010)
        L = frame(q, face * 1.0 + Vector((0, 0, -.2)))
        solid(f"harness_slot_{nm}", box(-.046, -.014, .046, .014, .008), L, -.006, .004, "alu_painted", .0012, COL)
        # Yellow label with the maker's name, reading down the belt
        run = np.concatenate([[0], np.cumsum([(q - p).length for p, q in zip(path, path[1:])])])
        pt = lambda d: Vector([float(np.interp(d, run, [p[i] for p in path])) for i in range(3)])
        d0 = run[20] + .112

        def on(u, v, h=0.):
            p, t = pt(d0 + v), (pt(d0 + v + .01) - pt(d0 + v - .01)).normalized()
            side = t.cross(Vector(look(.4))).normalized()
            m = side.cross(t).normalized()
            return p - side * u + m * (.0016 + h)
        ln = .078
        flipy = 1 if (on(.01, 0) - on(0, 0)).y > 0 else -1
        P = lambda u, v, h=0.: on(-flipy * u, v, h)
        sheet(f"harness_label_{nm}", box(-.0235, -ln, .0235, ln, .001), [], lambda u, v: P(u, v), "label_yellow", COL, .010)
        for i, ch in enumerate("Sabelt"):
            text(f"harness_letter{i + 1}_{nm}", ch, lambda u, v, c=-.058 + i * .0232: P(u, c - v, .0006), .0165, "black", COL)
        sheet(f"harness_band_{nm}", box(-.0372, ln + .008, .0372, ln + .030, .001), [], lambda u, v: P(u, v), "belt", COL, .010)
        # Adjuster
        for i, (v0, v1) in enumerate(((ln + .044, ln + .052), (ln + .062, ln + .068), (ln + .084, ln + .092))):
            solid(f"harness_adjuster{i + 1}_{nm}", box(-.0415, v0, .0415, v1, .003), lambda u, v, h: P(u, v, h), .0005, .0060, "chrome_satin", .0012, COL)
        for i, e in enumerate((-1, 1)):
            solid(f"harness_adjuster_side{i + 1}_{nm}", box(min(e * .0375, e * .0425), ln + .044, max(e * .0375, e * .0425), ln + .092, .002), lambda u, v, h: P(u, v, h), .0003, .0062, "chrome_satin", .0010, COL)
        # Lap belt over the bolster, crotch strap
        lap = curve([Vector((1.440, DRIVER + s * .228, .215)), Vector((1.395, DRIVER + s * .262, .330)), Vector((1.360, DRIVER + s * .262, .430)), Vector((1.330, DRIVER + s * .220, .468)), Vector((buckle.x - .012, DRIVER + s * .130, buckle.z + .014)), buckle + Vector((-.012, s * .130, .014)).normalized() * .080], 10)
        strap(f"harness_lap_{nm}", lap, .0250, lambda q, s=s: (-.6, s * (1 - q) * .9, .45 + .4 * q), "belt_red", .0012, COL)
        # Metal tongues between the webbing and the buckle
        for tag, end, w0, face_ in (("shoulder", path, .034, look(1)), ("lap", lap, .024, (-.6, 0, .85))):
            d = (buckle - end[-1]).normalized()
            m = Vector(face_)
            m = (m - d * m.dot(d)).normalized()
            q, r, x = end[-1] - d * .010 + m * .0022, buckle - d * .024, d.cross(m)
            rows = [[p + x * w + m * h for w, h in ((-k, -.0011), (k, -.0011), (k, .0011), (-k, .0011))] for p, k in ((q, w0), (q.lerp(r, .30), w0), (q.lerp(r, .62), .0125), (r, .0110))]
            loft(f"harness_tongue_{tag}_{nm}", rows, "chrome_satin", COL, True, True, 40)
        strap(f"harness_crotch_{nm}", curve([a(3.0, .16, .024), a(3.8, .16, .034), a(4.4, .12, .060), buckle + Vector((-.006, s * .012, -.020))], 8), .0190, lambda q: (-.7, 0, .7), "belt_red", .0012, COL)
    ax = Vector((-.84, 0, .54)).normalized()
    revolve("harness_buckle", buckle, ax, [(.0300, -.010), (.0330, -.008), (.0330, .008), (.0300, .011), (.0230, .012)], "chrome_satin", COL, 48)
    revolve("harness_buckle_knob", buckle, ax, [(.0250, .010), (.0255, .018), (.0235, .021), (.0002, .0215)], "red", COL, 48)
    L = frame(buckle + ax * .0216, ax)
    text("harness_buckle_text", "PRESS", lambda a, b: L(-a, b, .0003), .0052, "mark_white", COL)

