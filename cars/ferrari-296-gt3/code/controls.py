"""Everything the driver handles or reads: steering wheel, column, display, switch panel, pedals, monitors."""
from kit import *  # noqa: F403
from lamps import HORSE
from parts import *  # noqa: F403

COL = "Controls"
DRIVER = -.360
WHEEL, AXIS = Vector((.9550, DRIVER, .7250)), Vector((.950, 0, .312)).normalized()


def frame(o, n):
    """Drawing plane seen from the driver: u to the right (y), v up, h towards the eye."""
    o, n = Vector(o), Vector(n).normalized()
    u = Vector((0, 1, 0))
    u = (u - n * u.dot(n)).normalized()
    v = n.cross(u)
    v = v if v.z > 0 else -v
    return lambda a, b, h=0.: o + u * a + v * b + n * h


def box(x0, y0, x1, y1, r=.002, n=5):
    return rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], min(r, abs(x1 - x0) * .49, abs(y1 - y0) * .49), n)


def solid(name, poly, lay, h0, h1, mat, bev=.001, col=COL, step=.010, back=True):
    """Board with a chamfered front edge."""
    line = resample(poly, step)
    o = [sheet(name, outset(line, -bev), [], lambda a, b: lay(a, b, h1), mat, col, step)]
    o.append(loft(f"{name}_edge", [[lay(*p, h) for p in (outset(line, g) if g else line)] for g, h in ((0, h0), (0, h1 - bev), (-bev * .35, h1 - bev * .35), (-bev, h1))], mat, col, True, angle=50))
    if back:
        o.append(sheet(f"{name}_back", line, [], lambda a, b: lay(a, b, h0), mat, col, step * 2))
    return o


def disc_(name, lay, u, v, prof, mat, col=COL, seg=36, angle=35):
    return loft(name, [[lay(u + x * r, v + y * r, h) for x, y in ring(seg, 1)] for r, h in prof], mat, col, True, angle=angle)


def ring_mark(name, lay, u, v, r, w, mat, a0=0., a1=360., h=.0003, col=COL):
    ts = np.radians(np.linspace(a0, a1, 40))
    return loft(name, [[lay(u + math.cos(t) * q, v + math.sin(t) * q, h) for q in (r - w / 2, r + w / 2)] for t in ts], mat, col)


def push(name, lay, u, v, r, mat, label=None, at=(0, 0), size=.0032, gap=True):
    """Momentary button with its coloured ring and label."""
    ring_mark(f"{name}_ring", lay, u, v, r, r * .17, mat, 118 if gap else 0, 422 if gap else 360)
    disc_(f"{name}_collar", lay, u, v, ((r * .78, 0), (r * .78, .0022), (r * .72, .0028), (r * .66, .0028), (r * .66, .0010)), "steel_dark")
    disc_(name, lay, u, v, ((r * .63, .0005), (r * .63, .0040), (r * .58, .0046), (r * .30, .0043), (.00002, .0042)), "btn_black")
    if label:
        text(f"{name}_label", label, lambda a, b: lay(u + at[0] + a, v + at[1] + b, .0004), size, mat, COL)


def rotary(name, lay, u, v, r, turn=0.):
    """Silver rotary switch with a raised bar across it."""
    disc_(f"{name}_base", lay, u, v, ((r * 1.03, 0), (r * 1.03, .0012), (r, .0020), (r, .0060), (r * .95, .0072), (r * .60, .0076), (.00002, .0076)), "knob_silver")
    c, s = math.cos(turn), math.sin(turn)
    bar_ = [(-.27, -.97), (.27, -.97), (.34, -.4), (.24, 0), (.34, .4), (.27, .97), (-.27, .97), (-.34, .4), (-.24, 0), (-.34, -.4)]
    q = rounded([(u + (x * c - y * s) * r, v + (x * s + y * c) * r) for x, y in bar_], r * .08, 3)
    solid(f"{name}_bar", q, lay, .0070, .0150, "knob_silver", .0012, step=.004, back=False)
    sheet(f"{name}_pointer", [(u - r * .05, v + r * .55), (u + r * .05, v + r * .55), (u + r * .05, v + r * .9), (u - r * .05, v + r * .9)], [], lambda a, b: lay(a, b, .0152), "btn_black", COL, .003)


# ---------------------------------------------------------------- steering wheel
def steering_wheel():
    k = .000334  # metres per pixel of the front view it was traced from
    q = lambda x, y: ((x - 642) * k, (398 - y) * k)
    W = frame(WHEEL, AXIS)
    half = [(642, 263), (722, 262), (790, 243), (850, 205), (905, 168), (950, 147), (985, 146), (1018, 163), (1037, 194), (1050, 236), (1060, 275), (1060, 350), (1052, 430), (1025, 505), (985, 568), (957, 603), (935, 611), (905, 596), (862, 566), (815, 551), (760, 547), (642, 547)]
    half = smooth_line(half, 4)
    right = [q(*p) for p in half]
    outline = right + [(-x, y) for x, y in right[::-1][1:-1]]
    up = smooth_poly([q(*p) for p in ((903, 270), (926, 247), (968, 240), (1000, 258), (1000, 300), (980, 334), (940, 348), (914, 312))], 5)
    low = smooth_poly([q(*p) for p in ((880, 428), (908, 414), (950, 414), (984, 430), (986, 470), (966, 512), (926, 541), (897, 520), (876, 470))], 5)
    m = lambda r: [(-x, y) for x, y in r[::-1]]
    holes = [up, low, m(up), m(low)]
    # Face plate, carbon body behind it
    sheet("steering_face", outset(outline, -.0010), [outset(h, .0008) for h in holes], lambda a, b: W(a, b, .0), "wheel_face", COL, .006)
    edge = lambda r, s, tag: loft(f"steering_edge{tag}", [[W(*p, h) for p in outset(r, g * s)] for g, h in ((-.0010, 0), (-.0002, -.0006), (0, -.0030), (.0006, -.0034), (.0008, -.0060), (-.0010, -.0200), (-.0060, -.0265))], "carbon", COL, True, angle=50)
    edge(outline, 1, "")
    for i, h in enumerate(holes):
        edge(h, -1, i + 1)
    sheet("steering_back", outset(outline, -.0060), [outset(h, .0060) for h in holes], lambda a, b: W(a, b, -.0265), "carbon", COL, .010)
    # Rubber grips with a thumb rest between the two openings
    for s, nm in SIDES:
        path = curve([Vector((*q(*p), 0)) for p in ((1008, 236), (1030, 285), (1040, 345), (1036, 410), (1020, 468), (990, 530), (955, 588))], 8)
        rows = []
        for i, p in enumerate(path):
            t = i / (len(path) - 1)
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            n = Vector((-d.y, d.x, 0))
            w = .0135 + .0018 * math.sin(math.pi * min(1, t * 1.15)) - .0022 * math.exp(-((t - .40) / .10) ** 2)
            dp = .0165 * min(1, .55 + 3 * min(t, 1 - t))
            w *= min(1, .72 + 2.5 * min(t, 1 - t))
            rows.append([W(s * (p.x + n.x * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * w), p.y + n.y * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * w, -.0100 + math.copysign(abs(math.sin(a)) ** .85, math.sin(a)) * dp) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
        loft(f"steering_grip_{nm}", rows, "wheel_grip", COL, True, True, 60)
        # Rockers
        for i, (x, y, a, l) in enumerate(((1013, 235, -.55, .0085), (898, 373, 1.45, .0085))):
            u, v = q(x, y)
            c, z = math.cos(a), math.sin(a)
            lay = lambda e, f, h=0., u=u, v=v, c=c, z=z, s=s: W(s * (u + e * c - f * z), v + e * z + f * c, h)
            solid(f"steering_rocker{i + 1}_{nm}", box(-l, -.0032, l, .0032, .001), lay, -.002, .0014, "btn_black", .0006, step=.004, back=False)
            solid(f"steering_rocker_key{i + 1}_{nm}", box(-l * .55, -.0026, l * .55, .0026, .0008), lay, .001, .0034, "steel_dark", .0008, step=.004, back=False)
        # Shift paddles
        pad = rounded([(s * x, y) for x, y in ((.052, .016), (.098, .026), (.126, .022), (.130, -.004), (.120, -.026), (.094, -.018), (.052, -.010))], .008, 5)
        solid(f"paddle_{nm}", pad, W, -.0520, -.0490, "carbon", .0008)
        tube(f"paddle_pivot_{nm}", [W(s * .050, .012, -.050), W(s * .050, -.012, -.050)], .0045, "alu", COL, 14)
    left = (("RADIO", 316, 196, "mark_white", (360, 180)), ("FCY", 375, 222, "mark_green", (414, 221)), ("SCROLL", 420, 267, "mark_white", (474, 268)), ("FLASH", 427, 330, "mark_blue", (466, 309)), ("WIPER", 443, 411, "mark_orange", (490, 412)), (None, 446, 473, "mark_green", None), ("NEUTRAL", 430, 535, "mark_blue", (488, 531)))
    right_ = (("START", 969, 196, "mark_red", (925, 181)), ("PIT", 911, 222, "mark_red", (875, 221)), ("OK", 864, 267, "mark_green", (826, 268)), ("DRINK", 857, 330, "mark_blue", (818, 309)), ("MARK", 841, 411, "mark_orange", (793, 412)), (None, 838, 473, "mark_green", None), ("FUEL", 854, 535, "mark_blue", (810, 531)))
    for tag, rows in (("l", left), ("r", right_)):
        for i, (word, x, y, mat, at) in enumerate(rows):
            u, v = q(x, y)
            push(f"steering_button_{tag}{i + 1}", W, u, v, .0084, mat, word, tuple(np.subtract(q(*at), (u, v))) if at else (0, 0))
            if not at:  # indicator arrow
                a, b = q(478 if tag == "l" else 806, 466)
                d = -1 if tag == "l" else 1
                sheet(f"steering_arrow_{tag}", [(a + d * x_, b + y_) for x_, y_ in ((.0022, 0), (0, .0022), (0, .0010), (-.0018, .0010), (-.0018, -.0010), (0, -.0010), (0, -.0022))], [], lambda e, f: W(e, f, .0004), mat, COL, .004)
    for word, x, y, at in (("ABS", 540, 326, (540, 371)), ("BRIGHT", 745, 326, (744, 371)), ("PEDAL", 549, 481, (593, 518)), ("ENGINE", 735, 481, (688, 518))):
        u, v = q(x, y)
        rotary(f"steering_{word.lower()}", W, u, v, .0122)
        text(f"steering_{word.lower()}_label", word, lambda a, b, c=q(*at): W(c[0] + a, c[1] + b, .0004), .0034, "mark_white", COL)
        text(f"steering_{word.lower()}_value", "12", lambda a, b: W(u + a, v + .0102 + b, .0080), .0026, "mark_white", COL)
    # Centre rotary with the badge
    c = q(642, 398)
    disc_("steering_centre", W, *c, ((.0150, 0), (.0150, .0085), (.0143, .0095), (.0126, .0095), (.0126, .0088), (.00002, .0088)), "btn_black", seg=72)
    disc_("steering_badge", W, *c, ((.0125, .0088), (.0125, .0094), (.0121, .0097), (.00002, .0098)), "yellow", seg=48)
    sheet("steering_badge_horse", [(c[0] + (x - .5) * .0150, c[1] + (y - .5) * .0195) for x, y in smooth_poly(HORSE, 3)], [], lambda a, b: W(a, b, .0100), "black", COL, .002)
    for i in range(12):
        a = math.pi / 2 - i * math.pi / 6
        text(f"steering_number{i}", str(i or 12), lambda x, y: W(c[0] + math.cos(a) * .0177 + x, c[1] + math.sin(a) * .0177 + y, .0004), .0036 if i else .0040, "mark_white" if i else "mark_red", COL)
    for i in range(32):
        a = math.pi * 2 * i / 32
        tube(f"steering_knurl{i + 1}", [W(c[0] + math.cos(a) * .0150, c[1] + math.sin(a) * .0150, h) for h in (.0010, .0085)], .0006, "btn_black", COL, 6)
    for i, (x, y) in enumerate(((330, 245), (365, 560), (954, 245), (919, 560), (642, 285))):
        screw(f"steering_screw{i + 1}", W(*q(x, y), .0002), AXIS, .0026, "bolt_black", COL)

    # Quick release and column
    A = lambda h: WHEEL - AXIS * h
    lathe_ = lambda name, prof, mat, seg=64: revolve(name, WHEEL, -AXIS, prof, mat, COL, seg, 30)
    lathe_("quick_release", [(.0260, .026), (.0300, .028), (.0300, .044), (.0270, .046), (.0270, .062), (.0200, .064)], "black_satin")
    lathe_("quick_release_ring", [(.0280, .060), (.0400, .0610), (.0420, .0640), (.0420, .0680), (.0400, .0710), (.0280, .0720)], "gold_anod")
    lathe_("quick_release_hub", [(.0290, .072), (.0310, .074), (.0310, .092), (.0285, .095)], "alu_dark")
    lathe_("steering_column", [(.0262, .094), (.0275, .096), (.0275, .300), (.0290, .305), (.0430, .325), (.0450, .332), (.0450, .345), (.0200, .347)], "column")
    lathe_("column_housing", [(.0220, .345), (.0380, .350), (.0380, .430), (.0300, .440), (.0160, .445), (.0160, .60)], "alu_dark")
    e = Vector((0, 1, 0))
    f = AXIS.cross(e)
    turns, n = 5.5, 260
    coil = [A(.150 + .115 * t) + (e * math.cos(t * turns * 2 * math.pi) + f * math.sin(t * turns * 2 * math.pi)) * .0335 for t in np.linspace(0, 1, n)]
    tube("steering_cord", [A(.050) + e * -.010 + f * .034, A(.10) + f * .040] + coil + [A(.30) + e * .034 + Vector((0, 0, -.03)), A(.34) + e * .05 + Vector((0, 0, -.06))], .0040, "hose_dark", COL, 10)
    lay = frame(A(.335) + Vector((0, 0, .0)), AXIS)
    for s, nm in SIDES:
        solid(f"column_bracket_{nm}", rounded([(s * .040, .010), (s * .072, .062), (s * .086, .062), (s * .086, .044), (s * .048, -.024)], .006, 4), lay, -.030, -.024, "alu", .001)


# ---------------------------------------------------------------- display
DI = frame((.5980, DRIVER, .7380), (.972, 0, .235))
K = .000512
Q = lambda x, y: ((x - 639) * K, (392 - y) * K)


def panel_(name, x0, y0, x1, y1, mat, h=.0004, r=3):
    a, b = Q(x0, y1), Q(x1, y0)
    sheet(name, box(*a, *b, r * K, 3), [], lambda u, v: DI(u, v, h), mat, COL, .02)


def word(name, body, x, y, size, mat, h=.0010, align="CENTER"):
    text(name, body, lambda a, b: DI(*[p + q for p, q in zip(Q(x, y), (a, b))], h), size * K, mat, COL, align)


def display():
    bez = smooth_line([(639, 241), (760, 246), (830, 258), (851, 276), (856, 330), (852, 420), (838, 490), (822, 514), (800, 520), (639, 521)], 5)
    bez = [Q(*p) for p in bez]
    bez = bez + [(-x, y) for x, y in bez[::-1][1:-1]]
    solid("display_body", bez, DI, -.030, .0, "display_case", .0020)
    glass = box(*Q(470, 495), *Q(808, 290), .003)
    sheet("display_glass", glass, [], lambda u, v: DI(u, v, .0002), "display", COL, .02)
    # What the display shows on the presentation car
    b = [("race", 479, 299, 541, 315, "lcd_dark"), ("lapc", 543, 299, 577, 331, "lcd_grey"), ("bbal", 698, 299, 731, 331, "lcd_grey"), ("spd", 732, 299, 796, 331, "lcd_white"), ("pfl", 483, 347, 526, 383, "lcd_red"), ("pfr", 529, 347, 571, 383, "lcd_dark"), ("prl", 483, 385, 526, 420, "lcd_dark"), ("prr", 529, 385, 571, 420, "lcd_dark"), ("tfl", 703, 347, 745, 383, "lcd_dark"), ("tfr", 748, 347, 791, 383, "lcd_blue"), ("trl", 703, 385, 745, 420, "lcd_dark"), ("trr", 748, 385, 791, 420, "lcd_red"),
         ("mix", 483, 423, 512, 455, "lcd_dark"), ("ped", 514, 423, 543, 455, "lcd_dark"), ("abs", 545, 423, 576, 455, "lcd_red"), ("stint", 582, 423, 617, 455, "lcd_yellow"), ("lap", 619, 423, 653, 455, "lcd_grey"), ("pred", 655, 423, 690, 455, "lcd_green"), ("tc1", 697, 423, 728, 455, "lcd_red"), ("tc2", 730, 423, 760, 455, "lcd_blue"), ("tc3", 762, 423, 792, 455, "lcd_blue"), ("gear", 608, 356, 666, 420, "lcd_white"), ("mode", 577, 457, 700, 488, "lcd_green"), ("prev", 484, 457, 573, 488, "lcd_dark"), ("next", 703, 457, 794, 488, "lcd_dark")]
    for n, *r, mat in b:
        panel_(f"display_box_{n}", *r, mat)
    w = [("RACE 1", 510, 307, 9), ("LAPCNTR", 560, 307, 6), ("2", 560, 321, 12), ("BBAL", 714, 307, 6), ("55.0", 714, 321, 11), ("P_FL", 504, 355, 7), ("1.40", 504, 371, 13), ("P_FR", 550, 355, 7), ("1.75", 550, 371, 13), ("P_RL", 504, 393, 7), ("1.75", 504, 408, 13), ("P_RR", 550, 393, 7), ("1.75", 550, 408, 13), ("T_FL", 724, 355, 7), ("110", 724, 371, 13), ("T_FR", 769, 355, 7), ("98", 769, 371, 13), ("T_RL", 724, 393, 7), ("110", 724, 408, 13), ("T_RR", 769, 393, 7), ("122", 769, 408, 13),
         ("MIX", 497, 432, 6), ("0", 497, 445, 12), ("PED", 528, 432, 6), ("5", 528, 445, 12), ("ABS", 560, 432, 6), ("OFF", 560, 445, 12), ("LAP", 636, 432, 6), ("5.0", 636, 445, 11), ("PRED", 672, 432, 6), ("-1.00", 672, 445, 10), ("TC1", 712, 432, 6), ("OFF", 712, 445, 12), ("TC2", 745, 432, 6), ("0", 745, 445, 12), ("TC3", 777, 432, 6), ("0", 777, 445, 12), ("PREV LAP", 528, 463, 6), ("00:00:01", 528, 477, 13), ("PREDICTED LAP", 742, 463, 6), ("00:00:01", 742, 477, 13), ("Recovery 2", 638, 472, 12), ("A/C", 592, 375, 7), ("RPM", 595, 335, 6)]
    for i, (t, x, y, s) in enumerate(w):
        word(f"display_text{i + 1}", t, x, y, s, "lcd_white")
    for i, (t, x, y, s) in enumerate((("0", 637, 388, 38), ("2.0", 763, 319, 15), ("STINT", 599, 432, 6), ("0.00", 599, 445, 11))):
        word(f"display_dark{i + 1}", t, x, y, s, "black")
    for i in range(12):
        panel_(f"display_rpm{i + 1}", 583 + i * 8, 343, 589.5 + i * 8, 351, "lcd_white" if i < 9 else "lcd_red", r=1)
    for i, x in enumerate((622, 635, 649, 662, 675, 689)):
        word(f"display_scale{i + 1}", str(3 + i), x, 335, 7, "lcd_white" if i < 4 else "lcd_red")
    for i in range(3):
        for j, x in enumerate((592, 684)):
            y = 361 + i * 16 if j == 0 else 362 + i * 15
            if (i, j) != (1, 0):
                ring_mark(f"display_icon{i}{j}", DI, *Q(x, y), 5 * K, 2.2 * K, "lcd_white", 20, 320, .001)
    # Shift lights and side lights
    k = 0
    for x in (537, 555, 589, 606, 623, 640, 657, 674, 691, 721, 740):
        k += 1
        panel_(f"display_led{k}", x - 6, (262.5 + abs(x - 639) ** 2 * .00042) - 1.8, x + 6, (262.5 + abs(x - 639) ** 2 * .00042) + 1.8, "led_off", .0003, 1)
    for x in (449, 831):
        for y in (296, 316, 335, 354, 373):
            k += 1
            panel_(f"display_led{k}", x - 6, y - 1.8, x + 6, y + 1.8, "led_off", .0003, 1)
    word("display_brand", "BOSCH", 773, 504, 11, "mark", .0004)
    word("display_brand2", "Motorsport", 504, 503, 8, "mark", .0004)
    ring_mark("display_logo", DI, *Q(735, 503), 7 * K, 1.6 * K, "mark", h=.0004)

    # Carbon hood: a funnel round the display that sweeps forward into the dash
    rim = smooth_line([(639, 197), (740, 206), (840, 228), (920, 268), (958, 306), (962, 345), (948, 420), (928, 500), (914, 540), (880, 543), (639, 543)], 5)
    rim = [Q(*p) for p in rim]
    rim = resample([(x * .97, y) for x, y in rim] + [(-x * .97, y) for x, y in rim[::-1][1:-1]], .008)
    n = len(rim)
    ang = [math.atan2(p[1], p[0]) for p in rim]
    big = resample(outset(bez, .0010), .003)
    ba = sorted((math.atan2(p[1], p[0]), math.hypot(*p)) for p in big)
    at = lambda a: float(np.interp(a, [q[0] for q in ba], [q[1] for q in ba], period=2 * math.pi))
    inner = [(math.cos(a) * at(a), math.sin(a) * at(a)) for a in ang]
    top = lambda p: ease((p[1] + .02) / .06)
    rows = [[DI(*p, -.012) for p in inner], [DI(*p, .0015) for p in inner], [DI(p[0] * .93 + i[0] * .07, p[1] * .93 + i[1] * .07, .010 + .034 * top(p)) for p, i in zip(rim, inner)], [DI(*p, .014 + .036 * top(p)) for p in rim], [DI(*q, .012 + .036 * top(p)) for q, p in zip(outset(rim, .0030), rim)]]
    for d, g in ((.0, .0040), (-.05, .004), (-.12, .001), (-.20, -.006)):
        rows.append([DI(*q, d + .010 * top(p)) - Vector((0, 0, .35 * max(0, -d - .03) * top(p))) for q, p in zip(outset(rim, g), rim)])
    loft("display_hood", rows, "carbon_matt", COL, True, angle=60)


def monitors():
    # Rear-view camera screen to the right of the driver
    M = frame((.612, -.128, .7790), (.955, -.10, .20))
    solid("camera_monitor", box(-.0860, -.0430, .0800, .0420, .009), M, -.020, 0, "display_case", .0025)
    solid("camera_monitor_grip", box(-.0900, -.0445, -.0520, .0435, .008), M, -.022, .004, "display_case", .003)
    sheet("camera_monitor_glass", box(-.0465, -.0350, .0740, .0350, .002), [], lambda a, b: M(a, b, .0003), "display", COL, .03)
    for s, x in ((1, -.036), (2, .064)):
        sheet(f"camera_scale{s}", [(x - .0005, -.028), (x + .0005, -.028), (x + .0005, .026), (x - .0005, .026)], [], lambda a, b: M(a, b, .0007), "lcd_white", COL, .02)
        sheet(f"camera_scale_cap{s}", box(x - .0045, .026, x + .0045, .0310, .0005), [], lambda a, b: M(a, b, .0007), "lcd_yellow", COL, .02)
        for i in range(4):
            sheet(f"camera_scale{s}_tick{i + 1}", [(x - .0022, -.02 + i * .014), (x + .0022, -.02 + i * .014), (x + .0022, -.0193 + i * .014), (x - .0022, -.0193 + i * .014)], [], lambda a, b: M(a, b, .0008), "lcd_white", COL, .002)
    sheet("camera_bar_red", [(-.0335, -.028), (-.0265, -.028), (-.0265, -.010), (-.0335, -.010)], [], lambda a, b: M(a, b, .0007), "lcd_red", COL, .02)
    for i, m in enumerate(("lcd_red", "lcd_green")):
        sheet(f"camera_icon{i + 1}", box(.012 + i * .013, -.031, .022 + i * .013, -.021, .001), [], lambda a, b: M(a, b, .0007), m, COL, .02)
    slab("camera_monitor_foot", [(.700, -.17), (.700, -.09), (.738, -.105), (.738, -.155)], "x", .585, .592, "alu_dark", COL, .001)
    # Second display on the left
    L = frame((.600, DRIVER - .243, .7740), (.955, .12, .20))
    solid("left_display", rounded([(-.066, -.036), (-.058, -.043), (.058, -.043), (.066, -.036), (.064, .038), (.056, .043), (-.056, .043), (-.064, .038)], .004, 3), L, -.018, 0, "display_case", .002)
    sheet("left_display_glass", box(-.0480, -.0300, .0480, .0270, .002), [], lambda a, b: L(a, b, .0003), "display", COL, .03)
    for i, x in enumerate(np.linspace(-.044, .044, 9)):
        disc_(f"left_display_led{i + 1}", L, float(x), .0345, ((.0018, .0001), (.0018, .0006), (.00002, .0007)), "led_off", seg=12)
    slab("left_display_foot", [(.700, DRIVER - .275), (.700, DRIVER - .205), (.738, DRIVER - .215), (.738, DRIVER - .265)], "x", .574, .581, "alu_dark", COL, .001)


# ---------------------------------------------------------------- switch panel on the console
CF = frame((.9450, -.1010, .6400), (.665, -.388, .640))
KP = .000304
PX = lambda x, y: ((x - 705) * KP, (400 - y) * KP)


def switch_panel():
    out = rounded([PX(*p) for p in ((436, 101), (900, 101), (952, 150), (957, 660), (922, 706), (565, 702), (524, 660), (436, 400))], .010, 6)
    solid("switch_panel", out, CF, 0, .0030, "wheel_face", .0010)
    H = lambda a, b, h=0.: CF(a, b, .0030 + h)
    c = PX(485, 160)
    disc_("switch_fire", H, *c, ((.0118, 0), (.0118, .010), (.0108, .0115), (.0098, .0110), (.0092, .0020)), "red")
    disc_("switch_fire_button", H, *c, ((.0092, .0020), (.0070, .0040), (.00002, .0044)), "btn_black")
    text("switch_fire_label", "FIRE", lambda a, b, o=PX(494, 241): H(o[0] + a, o[1] + b, .0002), .0031, "mark_white", COL)
    for i, (x, w) in enumerate(((597, "IGN"), (689, "MASTER"), (781, "MARSHALL"), (870, "2F"))):
        u, v = PX(x, 170)
        solid(f"switch_base{i + 1}", box(u - .0085, v - .0210, u + .0085, v + .0150, .002), H, 0, .0030, "btn_black", .0008, back=False)
        # Safety cover: a curved red channel hinged at the top
        rows = []
        for t in np.linspace(0, 1, 14):
            yy = v + .0200 - .0390 * t
            hh = .0060 + .0110 * math.sin(math.pi * min(1, .20 + .72 * t)) ** .8
            rows.append([H(u + a, yy, h) for a, h in ((-.0078, .003), (-.0078, hh - .002), (-.0060, hh), (.0060, hh), (.0078, hh - .002), (.0078, .003))])
        loft(f"switch_cover{i + 1}", rows, "red", COL, False, False, 45)
        for j, r in enumerate((rows[0], rows[-1])):
            add(f"switch_cover{i + 1}_end{j + 1}", [tuple(p) for p in r], [tuple(range(6))], "red", COL)
        text(f"switch_label{i + 1}", w, lambda a, b, o=PX(x + 1, 259): H(o[0] + a, o[1] + b, .0002), .0031, "mark_white", COL)
    rows = ((318, 287, "mark_red", ("START", "CRANK", "PBX RES", "M1")), (424, 391, "mark_green", ("STD", "24H", "COCKPIT", "M2")), (527, 495, "mark_blue", ("RAIN", "WET", "DEFROST", "M3")), (632, 599, "mark_orange", ("AC ON", "FAN", "FUNC", "M4")))
    for r, (y, yl, mat, words) in enumerate(rows):
        for i, (x, w) in enumerate(zip((598, 687, 776, 864), words)):
            u, v = PX(x, y)
            push(f"switch{r + 1}{i + 1}", H, u, v, .0082, mat, w, (0, PX(0, yl)[1] - v), .0030)
    c = PX(500, 368)
    disc_("switch_plug", H, *c, ((.0145, 0), (.0145, .0030), (.0138, .0040), (.0110, .0044), (.00002, .0044)), "btn_black")
    text("switch_plug_text", "A.P", lambda a, b: H(c[0] + a, c[1] + b + .0030, .0047), .0068, "mark", COL)
    text("switch_plug_text2", "RACING", lambda a, b: H(c[0] + a, c[1] + b - .0056, .0047), .0036, "mark", COL)
    for i, p in enumerate(((456, 265), (509, 537), (921, 668), (920, 138))):
        screw(f"switch_screw{i + 1}", H(*PX(*p), .0001), CF(0, 0, 1) - CF(0, 0), .0038, "bolt_black", COL)


def round_vent(name, lay, u, v, r):
    """Swivelling ball vent: polished ring, cross of blades and a centre button."""
    disc_(f"{name}_rim", lay, u, v, ((r * 1.18, 0), (r * 1.18, .006), (r * 1.12, .012), (r * 1.02, .013)), "carbon", "Dash", 72, 60)
    disc_(f"{name}_ring", lay, u, v, ((r * 1.02, .012), (r * 1.00, .0165), (r * .93, .0175), (r * .88, .0150), (r * .87, .004)), "chrome_satin", "Dash", 72, 60)
    disc_(f"{name}_well", lay, u, v, ((r * .87, .010), (r * .84, -.010), (r * .60, -.034), (.0002, -.036)), "black", "Dash", 48, 60)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        loft(f"{name}_blade{i + 1}", [[lay(u + c * q - s * w, v + s * q + c * w, h) for w, h in ((-.0010, -.004), (-.0010, .004), (.0010, .004), (.0010, -.004))] for q in (r * .20, r * .86)], "black_satin", "Dash", True, True)
    disc_(f"{name}_hub", lay, u, v, ((r * .24, -.010), (r * .24, .004), (r * .20, .0060), (r * .16, .0060)), "black_satin", "Dash", 32)
    disc_(f"{name}_button", lay, u, v, ((r * .16, .004), (r * .16, .0072), (r * .12, .0084), (.0002, .0086)), "chrome_satin", "Dash", 32)


# ---------------------------------------------------------------- pedals
def pedals():
    for name, y, w, h, z, n in (("brake", DRIVER - .023, .078, .078, .338, 4), ("throttle", DRIVER + .107, .050, .098, .338, 3)):
        P = frame((.4050, y, z), (.93, 0, .36))
        out = rounded([(-w * .50, -h * .5), (w * .50, -h * .5), (w * .44, h * .5), (-w * .44, h * .5)], .007, 5)
        solid(f"pedal_{name}", out, P, -.0045, 0, "alu_painted", .0012)
        m = int(h / .0165)
        for i in range(m):
            for j in range(n):
                u, v = (j - (n - 1) / 2) * w * .84 / n, (i - (m - 1) / 2) * h * .90 / m
                disc_(f"pedal_{name}_grip{i}{j}", P, u, v, ((.0052, 0), (.0052, .0022), (.0046, .0028), (.0036, .0026), (.0034, -.0010), (.0002, -.0010)), "alu_dark", seg=18)
        arm = [(.400, z - h * .30), (.398, z - h * .55), (.440, .215), (.462, .150), (.440, .142), (.415, .205), (.372, z - h * .55), (.376, z + .010), (.396, z + .012)]
        slab(f"pedal_{name}_arm", rounded(arm, .008, 4), "y", y - .0075, y + .0075, "steel_dark", COL, .0015)
        tube(f"pedal_{name}_pivot", [(.449, y - .032, .150), (.449, y + .032, .150)], .0075, "chrome_satin", COL, 18)
        tube(f"pedal_{name}_rod", [(.405, y, .225), (.300, y, .232)], .0055, "chrome_satin", COL, 14)
        for s in (-1, 1):
            slab(f"pedal_{name}_ear{(s + 1) // 2}", rounded([(.420, .108), (.478, .108), (.468, .160), (.450, .170), (.432, .160)], .008, 5), "y", y + s * .026 - .003, y + s * .026 + .003, "alu", COL, .001)
        revolve(f"pedal_{name}_cylinder", (.300, y, .232), (-1, 0, 0), [(.010, 0), (.0165, .002), (.0165, .070), (.020, .072), (.020, .100), (.010, .104)], "alu_dark", COL, 28)
        revolve(f"pedal_{name}_reservoir", (.235, y, .250), (0, 0, 1), [(.012, 0), (.012, .040), (.018, .044), (.018, .085), (.016, .090)], "black_satin", COL, 28)
    slab("pedal_base", rounded([(.20, DRIVER - .150), (.52, DRIVER - .150), (.52, DRIVER + .175), (.20, DRIVER + .175)], .012, 4), "z", .1015, .1090, "alu_dark", COL, .001)
    # Heel stop: a perforated plate across the footwell
    P = frame((.540, DRIVER + .015, .172), (.90, 0, .42))
    tear = lambda x: smooth_poly([(x, .014), (x + .0075, -.004), (x + .0050, -.012), (x, -.0145), (x - .0050, -.012), (x - .0075, -.004)], 5)
    plate("heel_stop", rounded([(-.136, -.030), (.136, -.030), (.136, .028), (-.136, .028)], .004, 3), P, .003, "alu", COL, .0008, .012, holes=[tear(-.105), tear(0), tear(.105)])
    for i, (x, y) in enumerate(((-.126, .018), (-.126, -.012), (.126, .018), (.126, -.012))):
        screw(f"heel_stop_screw{i + 1}", P(x, y, .003), P(0, 0, 1) - P(0, 0), .0040, "bolt_black", COL)


def controls():
    steering_wheel()
    display()
    monitors()
    switch_panel()
    pedals()
