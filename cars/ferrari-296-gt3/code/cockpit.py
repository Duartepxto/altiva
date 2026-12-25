"""Bare race cockpit: tub, roll cage, carbon dash and console, door cards, nets, air jacks and electronics. Left-hand drive, one seat."""

import body
from controls import CF, DRIVER, box, controls, disc_, frame, round_vent, solid
from kit import *  # noqa: F403
from parts import *  # noqa: F403
from seat import seat, strap

COL = "Interior"
TUBE = .0200  # radius of the main cage tubes
FLOOR = .1000


def grid(name, rows, mat, col=COL, angle=60, closed=False, caps=False):
    return loft(name, [[Vector(p) for p in r] for r in rows], mat, col, closed, caps, angle)


# ---------------------------------------------------------------- tub
def tub():
    """Sheet-metal tub in the grey of the cage, with a black floor for the driver and a ribbed one on the other side."""
    wall_y = lambda x: float(np.interp(x, (.10, .30, .50, .72, .90, 1.70), (.505, .530, .610, .700, .725, .725)))
    wall_z = lambda x: float(np.interp(x, (.10, .60, .78, .90, 1.10, 1.45, 1.70), (.70, .69, .60, .40, .36, .52, .62)))
    xs = np.concatenate([np.linspace(.10, .90, 30), np.linspace(.94, 1.70, 16)])
    # Side walls lean outwards at the top; behind the front wheels they swell into the wheel housing
    def side(x, t):
        z = FLOOR - .004 + (wall_z(x) - FLOOR) * t
        bulge = .075 * math.exp(-((x - .10) / .26) ** 2) * math.exp(-((z - .40) / .18) ** 2)
        return Vector((x, wall_y(x) + .010 * t - bulge, z))
    both("tub_side", *skin([[side(x, t) for t in np.linspace(0, 1, 16)] for x in xs], False), "tub", COL, 60)
    sheet("tub_floor", [(.10, -.505), (.30, -.53), (.50, -.61), (.72, -.70), (.90, -.725), (1.70, -.725), (1.70, .725), (.90, .725), (.72, .70), (.50, .61), (.30, .53), (.10, .505)], [], lambda x, y: Vector((x, y, FLOOR - .002)), "tub", COL, .10)
    grid("tub_front", [[(.10, y, z) for y in np.linspace(-.505, .505, 12)] for z in (FLOOR - .004, .30, .50, .70)], "tub")
    grid("tub_front_step", [[(x, y, z) for y in np.linspace(-.50, .50, 8)] for x, z in ((.10, .70), (.02, .715), (-.06, .722))], "inner")
    # Beam along the middle
    beam = [(.12, -.165), (1.52, -.165), (1.52, -.020), (.12, -.020)]
    slab("tub_tunnel", beam, "z", FLOOR - .004, .2450, "tub", COL, .008)
    slab("tub_tunnel_plate", rounded([(.22, -.150), (.80, -.150), (.80, -.035), (.22, -.035)], .010, 4), "z", .2445, .2475, "tub", COL, .001)
    for i, (x, y) in enumerate([(x, y) for x in np.linspace(.25, .77, 5) for y in (-.140, -.045)]):
        screw(f"tunnel_screw{i + 1}", (x, y, .2475), (0, 0, 1), .0048, "bolt_black", COL)
    # Driver's footwell: black mat plate, a folded alloy edge in front of the seat
    slab("footwell_plate", rounded([(.21, -.525), (.50, -.60), (.700, -.680), (.700, -.170), (.21, -.170)], .012, 4), "z", FLOOR - .001, FLOOR + .0035, "floor_black", COL, .001)
    grid("footwell_ridge", [[(x, y, z) for x, z in ((.700, FLOOR), (.704, FLOOR + .022), (.712, FLOOR + .026), (.760, FLOOR + .026), (.768, FLOOR + .022), (.772, FLOOR))] for y in (-.690, -.168)], "alu_dark", angle=30, caps=True)
    for i, (x, y) in enumerate([(x, y) for x in (.56, .66) for y in (-.60, -.42, -.22)]):
        screw(f"footwell_screw{i + 1}", (x, y, FLOOR + .0035), (0, 0, 1), .0055, "screw", COL)
    # Passenger side: pressed ribs that follow the slant of the floor
    out = [(.36, .000), (1.000, .000), (1.000, .700), (.75, .69), (.60, .63), (.40, .56)]

    def ribbed(x, y, h=0.):
        d = 0.
        for k in range(7):
            a = Vector((.470 + k * .070, .060 + k * .012))
            b = Vector((.500 + k * .062, .480 + k * .020))
            e = b - a
            t = max(0, min(1, (Vector((x, y)) - a).dot(e) / e.length_squared))
            d = max(d, 1 - (Vector((x, y)) - a - e * t).length / .0125)
        return Vector((x, y, FLOOR + .012 + .0050 * ease(d) + h))
    sheet("passenger_floor", rounded(out, .02, 4), [], ribbed, "alu_painted", COL, .0085)
    for i, (x, y) in enumerate(((.42, .05), (.42, .50), (.70, .04), (.96, .05), (.96, .64), (.70, .62), (.545, .28), (.835, .32))):
        screw(f"passenger_screw{i + 1}", (x, y, FLOOR + .0125), (0, 0, 1), .0050, "screw", COL)
    slab("passenger_plate", rounded([(1.01, .005), (1.56, .005), (1.56, .700), (1.01, .700)], .012, 4), "z", FLOOR + .004, FLOOR + .008, "alu_painted", COL, .001)
    # Bulkhead behind the seats, up to the rear window
    top = lambda y: .7720 - .05 * (abs(y) / .70) ** 2
    grid("bulkhead", [[(1.635 + .055 * t, y, FLOOR + (top(y) - FLOOR) * t) for y in np.linspace(-.725, .725, 24)] for t in np.linspace(0, 1, 6)], "carbon_dark")
    grid("bulkhead_shelf", [[(x, y, z0_ - (.05 * (abs(y) / .70) ** 2 if i == 0 else 0)) for y in np.linspace(-.45, .45, 20)] for i, (x, z0_) in enumerate(((1.689, .768), (1.76, .790), (1.868, .850)))], "carbon_dark")
    both("bulkhead_wing", *skin([[Vector((1.690, y, z)) for y in np.linspace(.40, min(.735, side_y(1.690, z) - .016), 6)] for z in np.linspace(.70, 1.010, 16)], False), "carbon_dark", COL)


# ---------------------------------------------------------------- cage
def cage():
    t = lambda name, path, r=TUBE, two=True: [tube(f"cage_{name}_{nm}", [side_of(Vector(p), s) for p in path], r, "cage", "Cage", 24) for s, nm in (SIDES if two else ((1, "C"),))]
    bend = lambda pts, k=.07: rounded3(pts, k)
    hoop = [(1.530, -.672, FLOOR), (1.530, -.664, .720), (1.545, -.508, 1.030), (1.545, .508, 1.030), (1.530, .664, .720), (1.530, .672, FLOOR)]
    tube("cage_main_hoop", bend(hoop, .13), .0225, "cage", "Cage", 24)
    t("front_leg", bend([(1.540, .520, 1.012), (1.150, .560, 1.046), (.790, .640, .978), (.800, .655, .640), (.800, .660, FLOOR)], .09))
    t("screen_brace", bend([(.830, .628, .985), (.560, .600, .858), (.300, .560, .655)], .05), .0170)
    t("sill_bar", [(.800, .662, .400), (1.530, .672, .180)])
    t("shoulder_bar", rounded3([(.800, .656, .605), (1.080, .680, .462), (1.530, .668, .330)], .10))
    tube("cage_screen_bar", bend([(.800, -.632, .985), (.735, -.30, 1.012), (.735, .30, 1.012), (.800, .632, .985)], .10), .0170, "cage", "Cage", 24)
    tube("cage_roof_a", [(.795, -.55, 1.000), (1.540, .42, 1.032)], .0170, "cage", "Cage", 24)
    tube("cage_roof_b", [(.795, .55, 1.000), (1.540, -.42, 1.032)], .0170, "cage", "Cage", 24)
    tube("cage_harness_bar", [(1.532, -.662, .660), (1.532, .662, .660)], .0190, "cage", "Cage", 24)
    tube("cage_diagonal", [(1.538, -.490, 1.020), (1.530, .655, .300)], .0190, "cage", "Cage", 24)
    t("rear_stay", [(1.548, .480, 1.018), (1.735, .450, .690)], .0190)
    for s, nm in SIDES:
        revolve(f"cage_stay_flange_{nm}", (1.6895, s * .4575, .778), (-1, 0, 0), [(.040, -.001), (.040, .004), (.038, .006), (.0235, .006), (.0235, .016), (.018, .018)], "cage", "Cage", 40)
    # Feet, gussets
    for s, nm in SIDES:
        for i, (x, y) in enumerate(((.800, .660), (1.530, .672))):
            slab(f"cage_foot{i + 1}_{nm}", rounded([(x - .055, s * (y - .050)), (x + .055, s * (y - .050)), (x + .055, s * (y + .040)), (x - .055, s * (y + .040))], .012, 4), "z", FLOOR, FLOOR + .006, "cage", "Cage", .001)
            for j, (a, b) in enumerate(((-.042, -.036), (.042, -.036), (-.042, .026), (.042, .026))):
                screw(f"cage_foot{i + 1}_screw{j + 1}_{nm}", (x + a, s * (y + b), FLOOR + .006), (0, 0, 1), .0062, "bolt_black", "Cage")
        for j, z in enumerate((.420, .585)):
            plate(f"cage_node{j + 1}_{nm}", rounded([(.795, z - .045), (.855, z - .030), (.870, z + .010), (.800, z + .050)], .010, 4), lambda a, b, h: side_of(Vector((a, .646 - h, b)), s), .003, "cage", "Cage")
            screw(f"cage_node{j + 1}_screw_{nm}", side_of(Vector((.835, .6428, z)), s), (0, -s, 0), .0060, "bolt_black", "Cage")
    slab("cage_gusset", [(1.543, -.09), (1.543, .09), (1.530, .11), (1.520, .09), (1.520, -.09)], "z", 1.000, 1.004, "cage", "Cage", .001)


def rounded3(pts, r):
    """Tube path with real bends: straight runs joined by arcs."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for p, q, n in zip(pts, pts[1:], pts[2:]):
        a, b = q + (p - q).normalized() * min(r, (p - q).length * .48), q + (n - q).normalized() * min(r, (n - q).length * .48)
        out += [a * (1 - t) ** 2 + q * 2 * t * (1 - t) + b * t * t for t in np.linspace(0, 1, 11)]
    return out + [pts[-1]]


# ---------------------------------------------------------------- dash
def dash():
    ys = np.unique(np.concatenate([np.linspace(-.70, .70, 57), np.linspace(-.56, -.16, 41)]))
    back = lambda y: .575 - .115 * ease((abs(y) - .44) / .26) - .020 * math.exp(-((y + .02) / .10) ** 2)
    front = lambda y: float(np.interp(abs(y), (0, .225, .355, .54, .664, .72), (-.060, -.058, -.022, .078, .196, .300)))
    hump = lambda x, y: .072 * ease((.185 - abs(y - DRIVER)) / .075) * ease((x - .22) / .34)
    z0 = lambda y: .7360 - .012 * (abs(y) / .66) ** 2
    rows = []
    for t in np.linspace(0, 1, 34):
        rows.append([(lambda x: Vector((x, y, z0(y) - .030 * t ** 1.4 + hump(x, y))))(front(y) + (back(y) - front(y)) * t) for y in ys])
    last = rows[-1]
    for dx, dz in ((.0050, -.0015), (.0085, -.0060), (.0085, -.0140), (.0040, -.0220), (-.030, -.034), (-.10, -.050)):
        rows.append([p + Vector((dx, 0, dz * (1 if dz > -.03 else 1))) for p in last])
    # The part behind the display hood stays under it
    loft("dash_top", rows, "dash", "Dash", angle=60)
    # Demister slots along the glass, small vents on top
    for k, (y0, y1) in enumerate(((-.56, -.10), (.10, .56))):
        n = 26
        for i, y in enumerate(np.linspace(y0, y1, n)):
            x = front(y) + .052
            z = z0(y) - .030 * ((x - front(y)) / (back(y) - front(y))) ** 1.4 + .0006
            add(f"dash_slot{k + 1}_{i + 1}", [(x, y - .0062, z), (x, y + .0062, z), (x + .013, y + .0062, z), (x + .013, y - .0062, z)], [(0, 1, 2, 3)], "black", "Dash")
    for s in (1,):
        for i in range(3):
            for j in range(2):
                y, x = .36 + i * .050, .33 + j * .022
                add(f"dash_vent{i}{j}", [(x, y, .7268), (x, y + .036, .7262), (x + .008, y + .036, .7258), (x + .008, y, .7264)], [(0, 1, 2, 3)], "black", "Dash")
    disc_("dash_sensor", lambda a, b, h: Vector((.16 + b, .02 + a, .7345 + h)), 0, 0, ((.011, 0), (.011, .003), (.008, .0055), (.0002, .006)), "black_satin", "Dash", 32)

    # Carbon air ducts beside the display, each with a slotted oval outlet
    for s, nm, o, n in ((1, "R", (.668, -.050, .676), (.90, -.30, .32)), (-1, "L", (.655, -.652, .664), (.90, .34, .30))):
        F = frame(o, n)
        half = [(-.136 * s, .040), (-.120 * s, .052), (-.040 * s, .054), (.050 * s, .046), (.120 * s, .018), (.142 * s, -.020), (.130 * s, -.046), (.090 * s, -.052), (.020 * s, -.036), (-.060 * s, -.014), (-.115 * s, .008)]
        out = smooth_poly(half, 5)
        oval = smooth_poly([(s * x, y) for x, y in ((-.050, .022), (-.030, .032), (.030, .026), (.080, .004), (.092, -.016), (.070, -.026), (.010, -.014), (-.040, .006))], 5)
        face = lambda a, b, F=F: F(a, b, .010 * math.cos(min(1, abs(a) / .15) * math.pi / 2))
        sheet(f"duct_face_{nm}", out, [oval], face, "carbon_matt", "Dash", .008)
        off = lambda q, h, F=F, face=face: [face(a, b) + (F(0, 0, h) - F(0, 0)) for a, b in q]
        loft(f"duct_shell_{nm}", [off(out, 0), off(outset(out, .0030), -.0020), off(outset(out, .0045), -.0060), off(outset(out, .006), -.05), off(outset(out, -.002), -.14)], "carbon_matt", "Dash", True, angle=60)
        loft(f"duct_well_{nm}", [off(oval, 0), off(outset(oval, -.0016), -.0010), off(outset(oval, -.0024), -.0050), off(outset(oval, -.006), -.035)], "black_satin", "Dash", True, angle=60)
        sheet(f"duct_floor_{nm}", outset(oval, -.006), [], lambda a, b, face=face, F=F: face(a, b) + F(0, 0, -.035) - F(0, 0), "black", "Dash", .02)
        for i, k in enumerate((.32, .66)):
            lo, hi = np.array([(min(p[0] for p in oval), 0), (max(p[0] for p in oval), 0)])
            line = []
            for a in np.linspace(lo[0] + .006, hi[0] - .006, 12):
                q = sorted(p0[1] + (p1[1] - p0[1]) * (a - p0[0]) / (p1[0] - p0[0]) for p0, p1 in zip(oval, oval[1:] + oval[:1]) if (p0[0] > a) != (p1[0] > a))
                if len(q) > 1:
                    line.append((a, q[0] + (q[-1] - q[0]) * k))
            loft(f"duct_slat{i + 1}_{nm}", [[face(a, b + db) + F(0, 0, h) - F(0, 0) for db, h in ((-.0010, -.004), (.0010, -.004), (.0016, -.022), (-.0004, -.022))] for a, b in line], "black_satin", "Dash", True, True)
        # Outlet drum under the left duct
    round_vent("left_vent", frame((.690, -.640, .568), (.88, .28, .30)), 0, 0, .0400)
    V = frame((.690, -.640, .568), (.88, .28, .30))
    loft("left_vent_duct", [[V(x * r, y * r, h) for x, y in ring(40, 1)] for r, h in ((.0470, .004), (.050, -.02), (.046, -.08), (.040, -.15))], "carbon_matt", "Dash", True, angle=60)
    # Closing panels below the dash, so nothing shows behind the ducts
    grid("dash_under", [[(x, y, z) for y in np.linspace(-.62, .62, 12)] for x, z in ((.48, .665), (.36, .630), (.12, .610))], "inner", "Dash")
    # Black looms from under the dash to the bulkhead, each through its grommet
    for i, (y, z) in enumerate(((-.120, .480), (-.080, .455), (.300, .500))):
        end = Vector((.103, y, z))
        tube(f"loom{i + 1}", curve([Vector((.400, y + .02, .650)), Vector((.330, y + .012, .590)), Vector((.220, y + .004, z + .030)), end], 12), .0085, "hose_dark", "Dash", 14)
        revolve(f"loom_grommet{i + 1}", end, (1, 0, 0), [(.018, -.002), (.018, .004), (.0145, .008), (.0095, .010)], "rubber", "Dash", 28)


def console():
    """Carbon leg that carries the switch panel and a round vent."""
    out = [(-.0960, .1040), (.0900, .1040), (.1010, .0940), (.1010, -.1060), (.1100, -.2100), (.1250, -.3300), (-.0300, -.3300), (-.0480, -.2100), (-.0640, -.1100), (-.0960, .0060)]
    out = rounded(out, [.012, .006, .012, .05, .08, .01, .01, .08, .05, .03], 6)
    v = (.0320, -.1720)
    hole = [(v[0] + x, v[1] + y) for x, y in ring(48, .0440)]
    bend = lambda b: .55 * max(0, -b - .20) ** 1.5
    F = lambda a, b, h=0.: CF(a, b, h - bend(b))
    sheet("console_face", out, [hole], lambda a, b: F(a, b, -.0004), "carbon", "Dash", .010)
    line = resample(out, .010)
    loft("console_side", [[F(*p, -.0004) for p in line], [F(*p, -.0022) for p in outset(line, .0018)], [F(*p, -.0060) for p in outset(line, .0026)], [F(*p, -.050) for p in outset(line, .0010)], [F(*p, -.080) for p in outset(line, -.012)]], "carbon", "Dash", True, angle=60)
    round_vent("console_vent", F, *v, .0430)
    # Foot down to the tunnel
    q = F(.045, -.30, -.04)
    loft("console_foot", [[Vector((q.x + x * a + dx, q.y + y * b, z)) for x, y in rounded([(-1, -1), (1, -1), (1, 1), (-1, 1)], .25, 5)] for a, b, dx, z in ((.050, .070, 0, q.z + .02), (.060, .068, .005, q.z - .08), (.075, .066, .010, .2450))], "carbon", "Dash", True, True, 50)


def push_latches():
    """Quick-release latches that hold the two nets at the front, with their red straps."""
    for s, nm, p in ((-1, "L", (.780, -.612, .800)), (1, "R", (.700, .000, .752))):
        p = Vector(p)
        revolve(f"net_latch_{nm}", p, (-.2, s * .9, .1), [(.0120, -.020), (.0140, -.018), (.0140, .010), (.0110, .014), (.0110, .024)], "chrome_satin", COL, 28)
        revolve(f"net_latch_cap_{nm}", p, (.6, -s * .75, .15), [(.0150, .016), (.0165, .018), (.0165, .026), (.0150, .028)], "red", COL, 28)
        strap(f"net_release_{nm}", curve([p + Vector((.004, -s * .004, -.010)), p + Vector((.030, -s * .008, -.060)), p + Vector((.040, -s * .004, -.120)), p + Vector((.030, 0, -.170))], 8), .0125, lambda q: (1, 0, .3), "belt_red")
        lay = frame(p + Vector((.0405, -s * .005, -.118)), (1, 0, .10))
        sheet(f"net_release_label_{nm}", box(-.0100, -.022, .0100, .022, .001), [], lambda a, b: lay(a, b, .0022), "label_yellow", COL, .01)
    strap("strap_yellow", curve([Vector((.560, -.020, .735)), Vector((.600, .000, .760)), Vector((.650, .010, .765)), Vector((.690, .004, .752))], 8), .0065, lambda q: (0, .2, 1), "label_yellow")


# ---------------------------------------------------------------- nets
def nets():
    def web(name, pts, w=.0125, look=(0, 1, 0)):
        path = curve([Vector(p) for p in pts], 8) if len(pts) > 2 else [Vector(pts[0]).lerp(Vector(pts[1]), t) for t in np.linspace(0, 1, 10)]
        strap(f"net_{name}", path, w, lambda q: look, "net")
    # In the middle: from a slotted plate beside the console back to the hoop
    f, r = .790, 1.510
    c = lambda t, y=.045: y + .020 * t
    hang = lambda z0, z1, k: [(f + (r - f) * t, c(t), z0 + (z1 - z0) * t - .012 * math.sin(math.pi * t)) for t in np.linspace(k, 1, 7)]
    lines = {"mid_top": (.872, .985, 0.), "mid_centre": (.800, .800, 0.), "mid_low": (.760, .560, 0.)}
    for n, (a, b, k) in lines.items():
        web(n, hang(a, b, k))
    z = lambda n, t: lines[n][0] + (lines[n][1] - lines[n][0]) * t - .012 * math.sin(math.pi * t)
    for i, t in enumerate((.17, .40, .63, .86)):
        x = f + (r - f) * t
        web(f"mid_drop{i + 1}", [(x + .004, c(t) - .0030, z("mid_top", t) + .012), (x, c(t) - .0036, z("mid_centre", t)), (x + .010, c(t) - .0030, z("mid_low", t) - .012)])
    P = lambda a, b, h=0.: Vector((f - .018 + a, .043 + h, .790 + b))
    hook = [(-.014, -.075), (.010, -.082), (.018, -.070), (.006, -.058), (.004, -.040), (.014, -.030), (.014, .100), (.004, .110), (-.010, .110), (-.018, .100), (-.018, -.050)]
    plate("net_hook", rounded(hook, .006, 4), P, .004, "alu", COL, .0008, .01, holes=[rounded([(-.010, .010), (.006, .010), (.006, .092), (-.010, .092)], .006, 4)])
    lay = lambda a, b, h=0.: Vector((1.010 + a, .034 - h, .795 + b + a * .02))
    sheet("net_label", box(-.050, -.0140, .050, .0140, .001), [], lambda a, b: lay(a, b, .004), "label_yellow", COL, .01)
    text("net_label_text", "Sabelt", lambda a, b: lay(a, b, .0045), .0150, "black", COL)
    # At the driver's window: a fan of straps from the front latch
    yb = lambda x: -.672 - .010 * (x - .8)
    fan = {"win_top": [(.790, .800), (1.10, .905), (1.500, 1.000)], "win_centre": [(.790, .795), (1.10, .795), (1.500, .800)], "win_low": [(.790, .790), (1.10, .700), (1.500, .610)]}
    for n, pts in fan.items():
        web(n, [(x, max(yb(x), .022 - side_y(x, z_)), z_) for x, z_ in pts])
    zf = lambda n, x: float(np.interp(x, [p[0] for p in fan[n]], [p[1] for p in fan[n]]))
    for i, x in enumerate((.93, 1.10, 1.28)):
        web(f"win_drop{i + 1}", [(x, yb(x) + .003, zf("win_top", x) + .010), (x, yb(x) + .0036, zf("win_centre", x)), (x, yb(x) + .003, zf("win_low", x) - .010)])


# ---------------------------------------------------------------- doors
def doors(shells):
    shells[0].use()
    out = [(.520, .735), (.520, .215), (.86, .218), (1.24, .232), (1.48, .250), (1.565, .330), (1.625, .470), (1.655, .620), (1.650, .740), (1.625, .838), (1.560, .822), (1.440, .770), (1.300, .742), (1.180, .732), (.900, .728), (.700, .722)]
    out = rounded(out, .02, 4)

    def lay(x, z, h=0.):
        # A scoop with a crisp crease under the window, as pressed into the real card
        k = ease((z - (.60 - .10 * (x - .6))) / .030) * ease((x - .56) / .08)
        d = .040 + .028 * k + .016 * ease((.34 - z) / .10)
        y = side_y(x, max(min(z, .73), .24)) - d - h
        if z > .73:
            y = min(y, side_y(x, z) - .012 - h)
        return Vector((x, y, z))
    pair_sheet("door_card", out, [], lay, "carbon", "Doors", .012)
    line = resample(out, .02)
    both("door_card_edge", *skin([[lay(*p) for p in line], [lay(*p, -.002) for p in outset(line, .002)], [lay(*p, -.024) for p in outset(line, .004)]]), "carbon", "Doors", 50)
    for s, nm in SIDES:
        L = lambda x, z, h=0., s=s: side_of(lay(x, z, h), s)
        # Pocket with the red pull strap
        rim = smooth_poly([(1.080, .560), (1.200, .580), (1.300, .572), (1.330, .545), (1.290, .505), (1.200, .488), (1.110, .500), (1.070, .530)], 5)
        sheet(f"door_pocket_{nm}", rim, [], lambda x, z: L(x, z, .0012), "black", "Doors", .012)
        loft(f"door_pocket_rim_{nm}", [[L(*p, h) for p in outset(rim, g)] for g, h in ((.006, .0004), (.004, .0040), (.0005, .0046), (-.003, .0012))], "carbon", "Doors", True, angle=60)
        path = curve([L(1.100, .552, .004), L(1.125, .530, .022), L(1.190, .516, .032), L(1.260, .522, .024), L(1.300, .548, .004)], 8)
        strap(f"door_pull_{nm}", path, .0125, lambda q, s=s: (0, -s, .15), "belt_red", col="Doors")
        # Release with its cord
        c = (.760, .665)
        disc_(f"door_release_{nm}", lambda a, b, h, c=c: L(c[0] + a, c[1] + b, h), 0, 0, ((.020, 0), (.020, .004), (.017, .0055), (.0002, .0055)), "alu_dark", "Doors", 32)
        tube(f"door_cord_{nm}", [L(.765, .665, .009), L(.850, .660, .012), L(.930, .652, .010)], .0028, "red", "Doors", 10)
        for i, p in enumerate(((.560, .690), (.560, .280), (.80, .245), (1.10, .250), (1.40, .268), (1.560, .400), (1.600, .600), (1.02, .700), (1.40, .735))):
            q = L(*p)
            screw(f"door_card_screw{i + 1}_{nm}", q, (L(*p, .01) - q), .0055, "screw", "Doors")
        # Side panel of the tub, with its alloy capping: high at the front, low where the driver climbs in
    top = [(.800, .600), (.860, .560), (1.000, .425), (1.085, .345), (1.150, .322), (1.240, .334), (1.560, .485)]
    ts = curve([Vector((x, 0, z)) for x, z in top], 6)
    both("side_panel", *skin([[Vector((p.x, .684 + .012 * (1 - t), .150 + (p.z - .150) * t)) for t in np.linspace(0, 1, 8)] for p in ts], False), "carbon", COL, 50)
    both("side_panel_cap", *skin([[Vector((p.x, .6680, p.z - .004)), Vector((p.x, .6665, p.z + .0015)), Vector((p.x, .669, p.z + .003)), Vector((p.x, .700, p.z + .003)), Vector((p.x, .7020, p.z + .0015)), Vector((p.x, .7005, p.z - .004))] for p in ts], False), "alu", COL, 40)



# ---------------------------------------------------------------- hardware on the floor
def hardware():
    # Air jacks beside the footwells
    for s, nm in SIDES:
        x, y = .690, s * .590
        at = lambda prof, tag, mat, seg=48: revolve(f"air_jack_{tag}_{nm}", (x, y, 0), (0, 0, 1), prof, mat, COL, seg, 30)
        at([(.020, .102), (.030, .104), (.030, .135), (.026, .139)], "seat", "red_anod")
        at([(.026, .138), (.026, .148), (.0285, .150), (.0285, .156)], "ring", "blue_anod")
        at([(.0240, .150), (.0240, .345)], "tube", "alu_dark")
        at([(.0290, .330), (.0290, .336), (.0265, .338)], "ring2", "blue_anod")
        at([(.0265, .338), (.0265, .440), (.0240, .444), (.0150, .446)], "head", "alu_dark")
        at([(.0120, .446), (.0120, .462), (.0145, .463), (.0145, .470), (.009, .472)], "neck", "alu")
        at([(.0090, .472), (.0090, .482), (.0060, .484)], "fitting", "blue_anod")
        for i, z in enumerate((.190, .285)):
            clamp = [(x + a * .0385, y + b * .0385) for a, b in ring(40, 1)]
            arm = clip([(x + .036, y + s * .10), (x - .036, y + s * .10), (x - .036, y), (x + .036, y)], (x - 1, y), (x + 1, y)) if s > 0 else [(x - .036, y), (x + .036, y), (x + .036, y - .10), (x - .036, y - .10)]
            slab(f"air_jack_clamp{i + 1}_{nm}", clamp, "z", z - .010, z + .010, "cage", COL, .002)
            slab(f"air_jack_arm{i + 1}_{nm}", arm, "z", z - .006, z + .006, "cage", COL, .002)
        hose = curve([Vector((x, y, .482)), Vector((x - .004, y, .515)), Vector((x - .030, y + s * .010, .528)), Vector((x - .055, y + s * .020, .500)), Vector((x - .058, y + s * .026, .420)), Vector((x - .060, y + s * .034, .300))], 8)
        tube(f"air_jack_hose_{nm}", hose, .0062, "rubber", COL, 14)
        for i, k in enumerate((2, 26)):
            d = (hose[k + 1] - hose[k]).normalized()
            revolve(f"air_jack_union{i + 1}_{nm}", hose[k], d, [(.0072, -.012), (.0088, -.010), (.0088, .004), (.0074, .006), (.0074, .016)], "chrome_satin", COL, 6, 20)
    # Orange unit held by two alloy straps in the front footwell, seen under the steering column
    slab("orange_unit", rounded([(.250, .010), (.390, .010), (.390, .150), (.250, .150)], .008, 4), "z", FLOOR + .010, .215, "orange", COL, .004)
    for i, x in enumerate((.280, .360)):
        rows = [[Vector((x - .013, y, z)), Vector((x + .013, y, z))] for y, z in ((-.004, .112), (-.004, .222), (.164, .222), (.164, .112))]
        solidify(loft(f"orange_strap{i + 1}", rows, "alu", COL, angle=20), .003)
        for j, y in enumerate((.035, .125)):
            screw(f"orange_screw{i + 1}{j + 1}", (x, y, .2222), (0, 0, 1), .0055, "screw", COL)
    slab("orange_connector", box(.300, .055, .335, .095, .004), "z", .215, .243, "black_satin", COL, .003)
    # Electronics behind the free seat area: finned control units on an alloy board
    slab("electronics_board", rounded([(1.130, .090), (1.480, .090), (1.480, .620), (1.130, .620)], .016, 5), "z", .1900, .1935, "alu", COL, .001)
    for i, (x, y) in enumerate(((1.15, .11), (1.46, .11), (1.15, .60), (1.46, .60))):
        tube(f"electronics_post{i + 1}", [(x, y, FLOOR + .006), (x, y, .190)], .007, "alu_dark", COL, 14)
        screw(f"electronics_screw{i + 1}", (x, y, .1935), (0, 0, 1), .0065, "screw", COL)
    for i, (x, y, a, b, h, tag) in enumerate(((1.230, .220, .150, .200, .040, "BOSCH"), (1.230, .480, .130, .180, .052, "MS"), (1.400, .240, .110, .160, .034, "BOSCH"), (1.400, .480, .120, .170, .046, ""))):
        slab(f"control_unit{i + 1}", rounded([(x - a / 2, y - b / 2), (x + a / 2, y - b / 2), (x + a / 2, y + b / 2), (x - a / 2, y + b / 2)], .008, 4), "z", .1935, .1935 + h, "cast_black", COL, .003)
        for j, yy in enumerate(np.linspace(y - b * .42, y + b * .42, 10)):
            slab(f"control_unit{i + 1}_fin{j + 1}", box(x - a * .44, yy - .0022, x + a * .20, yy + .0022, .001), "z", .1935 + h - .001, .1935 + h + .008, "cast_black", COL, .0006)
        if tag:
            sheet(f"control_unit{i + 1}_label", box(x + a * .24, y - b * .30, x + a * .44, y + b * .30, .002), [], lambda p, q, h=h: Vector((p, q, .1935 + h + .0004)), "mark", COL, .02)
            text(f"control_unit{i + 1}_text", tag, lambda u, v, x=x, y=y, a=a, h=h: Vector((x + a * .34 + v, y - u, .1935 + h + .0008)), .0095, "hose_blue", COL)
        for j in (-1, 1):
            p = Vector((x - a / 2, y + j * b * .25, .1935 + h * .5))
            revolve(f"control_plug{i + 1}{(j + 1) // 2}", p, (-1, 0, 0), [(.012, -.002), (.012, .012), (.014, .014), (.014, .030), (.009, .034)], "black_satin", COL, 24)
            tube(f"control_loom{i + 1}{(j + 1) // 2}", curve([p + Vector((-.032, 0, 0)), p + Vector((-.060, .010 * j, .006)), p + Vector((-.085, .035, -.020)), Vector((p.x - .090, .660, .140))], 8), .0068, "hose_dark", COL, 12)
    # Red-capped cylinder by the right-hand door (its function is not confirmed)
    revolve("red_cap_body", (1.080, .600, 0), (0, 0, 1), [(.036, .110), (.040, .113), (.040, .270)], "black_satin", COL, 48)
    revolve("red_cap", (1.080, .600, 0), (0, 0, 1), [(.043, .268), (.043, .328), (.039, .334), (.030, .334), (.028, .331)], "red", COL, 48)


def liners(shells):
    """Black skins behind the panel gaps, so no daylight passes through the car."""
    shells[0].use()
    grid("roof_liner", [[on_top(x, y) - Vector((0, 0, .014)) for y in np.linspace(-.56, .56, 24)] for x in np.linspace(1.02, 1.62, 14)], "carbon_dark")
    both("door_gap_liner", *skin([[on_side(x, z) - Vector((0, .022, 0)) for x in (1.630, 1.690, 1.735)] for z in np.linspace(.34, .885, 26)], False), "black", COL)
    # Rubber gaskets under the edges of the side windows and the windscreen
    frame_ = resample(rounded(body.FRAME, .02, 4), .015)
    k = [i for i, p in enumerate(frame_) if p[1] < 1.075 and not (p[0] < .36 and p[1] > .80)]
    wide_, slim = outset(frame_, .011), outset(frame_, -.011)
    both("window_gasket", *skin([[lift(on_side(*slim[i]), -.0075), lift(on_side(*wide_[i]), -.0075)] for i in k if i < len(frame_)], False), "rubber", "Glass")
    glass = resample(rounded([*body.SCREEN, *[(x, -y) for x, y in body.SCREEN[::-1][1:-1]]], .01, 4), .015)
    a, b_ = outset(glass, .012), outset(glass, -.012)
    loft("windscreen_gasket", [[lift(on_top(*q), -.0090) for q in p] for p in zip(a, b_)] + [[lift(on_top(*q), -.0090) for q in (a[0], b_[0])]], "rubber", "Glass")
    for tag, x0, x1, z1 in (("front", -.44, .46, .30), ("rear", 2.26, 3.195, .34)):
        for s, nm in SIDES:
            add(f"housing_lower_{tag}_{nm}", [(x0, s * .500, .058), (x1, s * .500, .058), (x1, s * .500, z1), (x0, s * .500, z1)], [(0, 1, 2, 3)], "black", "Aero")


def build(shells):
    liners(shells)
    shells[0].use()
    controls()
    tub()
    cage()
    dash()
    console()
    push_latches()
    nets()
    doors(shells)
    hardware()
    seat()
