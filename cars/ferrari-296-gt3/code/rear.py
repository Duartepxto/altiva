"""Tail: fascia with its meshes, lamps, rain light and exhausts, bumper, quarter panels, diffuser, and the engine cover."""
import body
from kit import *  # noqa: F403
from lamps import horse, pod
from parts import *  # noqa: F403


def F(y, z, h=0.):
    """The curved plane that carries mesh, plate and lamps. h lifts a point towards the rear."""
    return Vector((float(np.interp(abs(y), PLAN[0], PLAN[1])) + (.64 - z) * .15 + h, y, z))


_y = np.linspace(0, .95, 96)
PLAN = (_y, [glide(y, (0, .2, .35, .5, .65, .75, .82, .88, .95), (3.452, 3.447, 3.433, 3.405, 3.366, 3.325, 3.283, 3.235, 3.170)) for y in _y])
RIM_OUT = [(3.262, .842, .738), (3.265, .848, .680), (3.269, .843, .623), (3.290, .824, .577), (3.312, .800, .550), (3.340, .762, .527), (3.370, .690, .512), (3.399, .602, .503), (3.432, .473, .494), (3.456, .349, .486), (3.471, .180, .482), (3.476, 0, .481)]
RIM_IN = [(.8180, .728), (.8235, .680), (.8175, .628), (.7990, .592), (.7750, .5685), (.7370, .5465), (.6740, .5330), (.5950, .5245), (.4700, .5130), (.3470, .5045), (.1790, .4990), (0, .4980)]
LOW = [(3.120, .872, .742), (3.100, .878, .660), (3.085, .884, .540), (3.110, .880, .430), (3.205, .862, .362), (3.305, .838, .369), (3.350, .752, .450), (3.392, .652, .4645), (3.430, .500, .4515), (3.461, .372, .429), (3.484, .262, .353), (3.497, 0, .342)]
PLATE_LOW = [(.8180, .6300), (.8060, .6420), (.7980, .6600), (.7790, .6710), (.6360, .6720), (.4790, .6735), (.3530, .6745), (.2800, .6770), (.2410, .6780), (.2140, .6720), (.1920, .6530), (.1700, .6190), (.1510, .5930), (.1370, .5780), (.1170, .5625), (.0960, .5550), (0, .5530)]
LAMP_LOW = [(.8260, .7360), (.8010, .7440), (.7960, .7270), (.7800, .7010), (.7500, .6945), (.6860, .6945), (.6690, .7030), (.6620, .7170), (.6540, .7170), (.6500, .7030), (.6350, .6930), (.5780, .6920), (.5340, .7000), (.5100, .7200), (.4950, .7440), (.4860, .7465)]


def fascia():
    both_y = lambda q: q + [(-y, z) for y, z in q[::-1] if y > 1e-6]
    outline = [(0, .7465), *LAMP_LOW[::-1], (.8290, .690), *PLATE_LOW]
    outline = both_y(outline)
    outline = [p for i, p in enumerate(outline) if i == 0 or math.dist(p, outline[i - 1]) > 1e-4]
    box = rounded([(-.0575, .5725), (.0575, .5725), (.0575, .6580), (-.0575, .6580)], .004, 4)
    outline = rounded(outline, .006, 4)
    plate("tail_plate", outline, lambda a, b, h: F(a, b, h - .0025), .0030, "bodyblack", "Tail", .0008, .014, holes=[resample(box, .012)])
    for i, (y, z) in enumerate(((.127, .574), (.319, .6860), (.552, .6840), (.8070, .6820))):
        for s, nm in SIDES:
            screw(f"tail_plate_screw{i + 1}_{nm}", F(s * y, z, .0005), F(s * y, z, .1) - F(s * y, z) + Vector((0, s * .1 * y, 0)), .0048, "screw")
    # One honeycomb from side to side, bowed like the plate
    top = [(y, z - .002) for y, z in PLATE_LOW]
    mesh = [(max(0, y), z + .012) for y, z in top]
    low = [(y + .004, z - .006) for y, z in RIM_IN[2:]]
    right = [(0, .4925)] + [(max(y, 0), z) for y, z in low[::-1][1:]] + mesh[:-1] + [(0, mesh[-1][1])]
    poly = right + [(-y, z) for y, z in right[::-1] if y > 1e-6]
    honeycomb("tail_mesh", poly, lambda a, b, d=0.: F(a, b, -.010 - d), "mesh", "Tail", .0122, .0013, .006, gaps=((.256, .5985, .052), (-.256, .5985, .052)))
    steel = [(y, z) for y, z in PLATE_LOW[2:]]
    path = [F(y, z - .0015, -.0040) for y, z in smooth_line(steel, 4)]
    both("tail_mesh_frame", *skin([[p + Vector((a, 0, b)) for a, b in ((.0015, .001), (.0015, -.0022), (-.005, -.0022))] for p in path], False), "chrome_satin", "Tail", 60)
    # Rim, painted red, held by screws, with a fine white line outside
    out = curve(RIM_OUT, 7)
    inn = curve([F(y, z, .0025) for y, z in RIM_IN], 7)
    rows = []
    for a, b in zip(out, inn):
        rows.append([a + Vector((-.004, 0, 0)), a + Vector((.0010, 0, .0003)), a.lerp(b, .10) + Vector((.0030, 0, 0)), a.lerp(b, .5) + Vector((.0036, 0, 0)), a.lerp(b, .90) + Vector((.0028, 0, 0)), b, b + Vector((-.016, 0, .0004))])
    both("tail_rim", *skin(rows, False), "paint", "Tail", 50)
    both("tail_rim_line", *skin([[r[0] + Vector((.003, 0, -.0002)) + (r[0] - r[3]).normalized() * .0022, r[1] + Vector((.0006, 0, 0)) + (r[0] - r[3]).normalized() * .0014, r[2] + Vector((.0006, 0, 0))] for r in rows], False), "white", "Tail", 60)
    for i, k in enumerate((3, 14, 26, 38, 48, 57, 66, 77)):
        if k < len(rows):
            q = rows[k][3]
            for s, nm in SIDES:
                screw(f"tail_rim_screw{i + 1}_{nm}", side_of(q, s), (1, s * q.y * .6, -.1), .0046, "screw")
    # Bumper below and beside the rim
    lo = curve(LOW, 7)
    rows = []
    for a, b in zip(out, lo):
        d = (a - b).length
        n = Vector((1, a.y * .5, -.15)).normalized() * d * .10
        rows.append([a + Vector((-.012, 0, 0)), a + Vector((-.0025, 0, -.0006))] + [a.lerp(b, t) + n * math.sin(math.pi * t) for t in (.12, .3, .5, .7, .88)] + [b, b + Vector((-.006, 0, .003)), b + Vector((-.045, -.01 * min(1, b.y * 4), .012))])
    both("tail_bumper", *skin(rows, False), "bodyblack", "Tail", 40)
    # Number panel in the middle of the bumper
    lay = lambda y, z, h=0.: Vector((3.4965 - .30 * y * y + (.395 - z) * .12 + h, y, z))
    pl = rounded([(-.232, .3665), (.232, .3665), (.250, .4440), (-.250, .4440)], .010, 5)
    plate("tail_panel", pl, lambda a, b, h: lay(a, b, h), .0040, "bodyblack", "Tail", .0012, .02)
    for i, (y, z) in enumerate(((.215, .431), (.215, .374))):
        for s, nm in SIDES:
            screw(f"tail_panel_screw{i + 1}_{nm}", lay(s * y, z, .0040), (1, 0, 0), .0080, "bolt_black")
    # Horse above the rain light
    horse("tail_horse", (0, .7020), lambda a, b, h: F(a, b, .0006 + h), .058, "chrome", "Badges", .0022)


def strip():
    """Dark bar under the lip, with the rear camera in a small hump."""
    rows = []
    for y in np.linspace(-.4835, .4835, 121):
        hump = .024 * ease((.040 - abs(y)) / .020)
        prof = ((-.030, .7440), (-.004, .7462), (.0020, .7490), (.0022, .7560), (-.0005, .7580), (.0002, .7740 + hump * .7), (-.0022, .7775 + hump), (-.0060, .7788 + hump), (-.060, .7830 + hump * .6))
        rows.append([F(y, z, h - .016) for h, z in prof])
    loft("tail_strip", rows, "carbon_dark", "Tail", caps=True, angle=45)
    c = F(0, .7745, -.0150)
    lathe("tail_camera", [(.0165, -.004), (.0165, .0030), (.0155, .0042), (.0135, .0042), (.0122, .0020), (.0115, -.003), (.0062, -.003), (.0060, -.0005), (.0045, .0008), (.0002, .0014)], "trim", "Tail", 40, False, None)
    o = bpy.data.objects["tail_camera"]
    for v in o.data.vertices:
        x, y, z = v.co
        v.co = (c.x + y, c.y + x, c.z + z)
    o.data.flip_normals()
    # Inside of the lip
    rows = []
    line = [p for p in resample(rounded(body.TAIL, [0, .2, .2, .2, .1, .05, .04, .04, .05, .05, .05, 0, 0], 6), .02) if p[0] > .705]
    line = sorted(line, key=lambda p: p[1])
    for z, y in line:
        p = on_rear(y, z)
        rows.append([p + Vector((-.0005, 0, 0)), p + Vector((-.006, 0, .003)), p + Vector((-.030, -.004 * y, .006)), p + Vector((-.110, -.02 * y, .010))])
    both("tail_lip_inside", *skin(rows, False), "black", "Tail", 50)


def tail_lamps():
    """Lit bar above two smoked units on each side."""
    bar = rounded([(.4880, .7570), (.5070, .7550), (.5850, .7430), (.6660, .7350), (.7820, .7290), (.7900, .7330), (.7890, .7460), (.7600, .7530), (.7380, .7555), (.6530, .7630), (.5600, .7670), (.4870, .7680)], [.003, .05, .05, .05, .006, .006, .008, .05, .05, .05, .05, .003], 4)
    units = {"outer": rounded([(.7860, .7262), (.7740, .7080), (.7490, .7012), (.6870, .7012), (.6720, .7085), (.6630, .7240), (.6665, .7318)], [.002, .012, .02, .02, .010, .010, .002], 5),
             "inner": rounded([(.6530, .7330), (.6480, .7120), (.6340, .7000), (.5780, .6990), (.5370, .7065), (.5160, .7270), (.5040, .7515), (.5850, .7395)], [.002, .008, .012, .03, .03, .03, .003, .05], 5)}

    def lens(name, poly, h, mat, bulge=.004, edge=.0022):
        line = resample(poly, .006)
        rows = [[F(*p, q) for p in (outset(line, g) if g else line)] for g, q in ((0, -.014), (0, h - .0015), (-.0006, h - .0004), (-edge, h))]
        both(f"{name}_edge", *skin(rows), mat, "Lights", 50)
        pair_sheet(name, outset(line, -edge), [], lambda a, b: F(a, b, h + bulge * 0), mat, "Lights", .010)
    # Dark tray around everything
    tray = rounded(LAMP_LOW[1:-1] + [(.4860, .7480), (.4840, .7800), (.560, .7790), (.655, .7750), (.740, .7690), (.790, .7580), (.803, .7500)], .003, 3)
    pair_sheet("tail_tray", tray, [], lambda a, b: F(a, b, -.0125), "black_satin", "Lights", .012)
    line = resample(tray, .008)
    both("tail_tray_wall", *skin([[F(*p, q) for p in line] for q in (-.0125, .0002)]), "trim", "Lights", 60)
    for tag, y0, y1 in (("inner", .480, .6535), ("outer", .6565, .800)):
        q = resample(bar, .004)
        q = [(min(max(y, y0), y1), z) for y, z in q]
        q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > 2e-4]
        cx = sorted({p[1] for p in q if p[0] in (y0, y1)})
        if len(cx) > 2:
            q = [p for p in q if not (p[0] in (y0, y1) and p[1] not in (cx[0], cx[-1]))]
        lens(f"tail_bar_{tag}", q, .0040, "lamp_red")
        zm = lambda y: ramp(y, (.488, .585, .666, .785), (.7625, .7548, .7490, .7385))
        ys = np.linspace(max(y0, .492) + .003, min(y1, .784) - .003, 40)
        both(f"tail_bar_core_{tag}", *skin([[F(y, zm(y) + d, .0041 + e) for d, e in ((-.0050, 0), (-.0040, .0008), (.0040, .0008), (.0050, 0))] for y in ys], False), "lamp_red", "Lights", 50)
    for tag, q in units.items():
        lens(f"tail_unit_{tag}", q, .0020, "smoke")
        line = resample(q, .006)
        # Ribbed reflector and a steel line round the lower edge
        for s, nm in SIDES:
            sheet(f"tail_unit_reflector_{tag}_{nm}", outset(line, -.004), [], lambda a, b, s=s: side_of(F(a, b, -.0085 + .0016 * math.sin(a * 900)), s), "reflector_dark", "Lights", .0035)
        both(f"tail_unit_wall_{tag}", *skin([[F(*p, h) for p in outset(line, g)] for g, h in ((-.0030, .0008), (-.0040, -.0085))]), "lamp_dark", "Lights", 60)
        both(f"tail_unit_line_{tag}", *skin([[F(*p, h) for p in outset(line, g)] for g, h in ((.0014, 0), (.0010, .0014), (0, .0014))]), "chrome_satin", "Lights", 60)


def rain_light():
    box = resample(rounded([(-.0572, .5728), (.0572, .5728), (.0572, .6577), (-.0572, .6577)], .004, 4), .012)
    loft("rain_box", [[F(*p, h) for p in outset(box, g)] for g, h in ((0, .0012), (-.0010, .0020), (-.0022, .0012), (-.0026, -.012))], "black_satin", "Lights", True, angle=50)
    sheet("rain_board", outset(box, -.0026), [], lambda a, b: F(a, b, -.0118), "lamp_dark", "Lights", .02)
    ax = (F(0, .64, 1) - F(0, .64)).normalized()
    k = 0
    for y in (-.0455, -.0295, .0295, .0455):
        for z in (.5835, .6040, .6245, .6450):
            k += 1
            c = F(y, z, -.0115)
            a, e = Vector((0, 1, 0)), Vector((0, 0, 1))
            pr = [(.0072, 0), (.0072, .0050), (.0066, .0062)] + [(.0062 * math.cos(q), .0062 + .0036 * math.sin(q)) for q in np.linspace(.2, 1.55, 6)]
            loft(f"rain_led{k}", [[c + a * r * math.cos(t) + e * r * math.sin(t) + ax * h for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)] for r, h in pr], "rain_red", "Lights", True, False, 50)
    for i, z in enumerate((.582, .6145, .6475)):
        screw(f"rain_screw{i + 1}", F(0, z, -.0112), ax, .0040, "screw")


def exhausts():
    for s, nm in SIDES:
        for name, prof, mat in (("exhaust_tip", ((.0475, -.260), (.0475, -.010), (.0482, -.0030), (.0490, 0), (.0486, .0016), (.0470, .0018), (.0455, .0002), (.0448, -.006), (.0442, -.050)), "tip"), ("exhaust_bore", ((.0442, -.048), (.0440, -.160), (.030, -.250), (.0005, -.252)), "soot"),
                                ("exhaust_collar", ((.0495, -.060), (.0495, -.0430), (.0520, -.0410), (.0560, -.0410), (.0572, -.0430), (.0572, -.055)), "chrome_satin")):
            c, d = Vector((3.4800, s * .2560, .5955)), Vector((1, 0, -.02)).normalized()
            a = Vector((0, 1, 0))
            e = d.cross(a)
            loft(f"{name}_{nm}", [[c + (a * math.cos(t) + e * math.sin(t)) * r + d * h for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)] for r, h in prof], mat, "Exhaust", True, angle=30)
        # Silencer pipe behind the mesh
        path = curve([Vector((3.24, s * .256, .598)), Vector((3.15, s * .262, .60)), Vector((3.05, s * .30, .585)), Vector((2.95, s * .33, .55))], 8)
        tube(f"exhaust_pipe_{nm}", path, .0440, "inconel", "Exhaust", 28)
    # Tow loop behind its slot on the right-hand side of the car
    slot = rounded([(.258, .5055), (.384, .5055), (.384, .5345), (.258, .5345)], .005, 4)
    line = resample(slot, .01)
    loft("tow_rear_frame", [[F(*p, h) for p in outset(line, g)] for g, h in ((.0015, -.012), (.0015, -.0020), (.0005, -.0010), (-.0035, -.0010), (-.0040, -.0020), (-.0040, -.030))], "chrome_satin", "Aero", True, angle=50)
    tube("tow_rear", [F(.268 + .106 * (.5 - .5 * math.cos(t)), .5190, -.024 + .020 * math.sin(t)) for t in np.linspace(0, math.pi, 28)], (.0032, .0100), "red_anod", "Aero", 14)
    # Dark room behind the meshes, with the end of the gearbox
    rows = [[(x, y, z) for y, z in ((-.80, .47), (.80, .47), (.80, .70), (-.80, .70))] for x in (3.27, 3.10)]
    add("tail_room", rows[0] + rows[1], [(0, 1, 5, 4), (3, 2, 6, 7), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)], "black", "Tail")
    slab("gearbox_end", rounded([(3.10, .36), (3.30, .36), (3.33, .42), (3.33, .56), (3.28, .60), (3.10, .62)], .02), "y", -.10, .10, "cast", "Engine", .012)
    lathe_x("gearbox_cap", (3.33, 0, .49), ((.050, -.02), (.050, .010), (.044, .016), (.026, .016), (.024, .008), (.001, .008)), "alu_dark", "Engine")


def lathe_x(name, c, prof, mat, col, seg=48, angle=30, axis=(1, 0, 0)):
    d = Vector(axis).normalized()
    a = d.orthogonal().normalized()
    e = d.cross(a)
    return loft(name, [[Vector(c) + (a * math.cos(t) + e * math.sin(t)) * r + d * h for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)] for r, h in prof], mat, col, True, angle=angle)


def quarters():
    """The skin behind the rear wheel ends free in the air; its edge folds inwards and stands on a flat foot."""
    line = [p for p in resample(rounded(body.TAIL, [0, .2, .2, .2, .1, .05, .04, .04, .05, .05, .05, 0, 0], 6), .015) if .318 < p[0] < .742 and p[1] > .80]
    line = sorted(line, key=lambda p: -p[0])
    rows = []
    for z, y in line:
        p = on_rear(y, z)
        k = ease((.74 - z) / .10)
        rows.append([p + Vector((-.0060, 0, 0)), p + Vector((.0006, 0, 0)), p + Vector((.0014, -.0030, 0)), p + Vector((-.0010, -.0070 - .010 * k, 0)), p + Vector((-.020, -.0100 - .030 * k, 0)), p + Vector((-.075, -.0140 - .032 * k, 0))])
    both("quarter_edge", *skin(rows, False), "bodyblack", "Tail", 50)
    foot = rounded([(3.165, .664), (3.268, .664), (3.268, .880), (3.250, .915), (3.165, .942)], [.004, .01, .02, .02, .004], 4)
    for s, nm in SIDES:
        slab(f"quarter_foot_{nm}", [(x, s * y) for x, y in foot], "z", .3020, .3060, "carbon", "Aero", .001)
    both("quarter_foot_face", *skin([[Vector((x, y, z)) for z in (.3040, .3400, .3600)] for x, y in ((3.200, .664), (3.262, .668), (3.268, .72), (3.268, .82), (3.262, .888), (3.252, .912))], False), "carbon", "Aero", 40)


def diffuser():
    """Raised centre tunnel, lower side wings, upright fences."""
    roof = lambda x: glide(x, (2.62, 2.80, 3.00, 3.20, 3.36, 3.483), (.070, .092, .150, .226, .292, .3330))
    side = lambda x: glide(x, (2.95, 3.08, 3.20, 3.34, 3.470), (.075, .118, .176, .238, .2770))
    xs = np.linspace(2.62, 3.483, 26)
    ys = np.linspace(-.458, .458, 15)
    for tag, d, m in (("", 0, "carbon"), ("_under", -.0045, "carbon_matt")):
        loft(f"diffuser_roof{tag}", [[(x, y, roof(x) + d) for y in ys] for x in xs], m, "Aero", angle=40)
    loft("diffuser_edge", [[(3.483 + a, y, roof(3.483) + b) for a, b in ((-.001, .0002), (.0018, .0002), (.0024, -.0022), (.0018, -.0047), (-.001, -.0047))] for y in ys], "carbon", "Aero", angle=60)
    yo = lambda t: .728 + .036 * ease((t - .55) / .3) - .030 * ease((t - .9) / .1)
    for tag, d, m in (("", 0, "carbon"), ("_under", -.0040, "carbon_matt")):
        both(f"diffuser_wing{tag}", *skin([[Vector((3.09 + (3.470 - .030 * ((y - .458) / .30) - 3.09) * t, y, side(3.09 + .38 * t) + d)) for y in np.linspace(.4585, yo(t), 9)] for t in np.linspace(0, 1, 22)], False), m, "Aero", 40)
    both("diffuser_wing_edge", *skin([[Vector((3.470 - .030 * ((y - .458) / .30) + a, y, side(3.470) + b)) for a, b in ((-.001, .0002), (.0016, .0002), (.0022, -.0020), (.0016, -.0042), (-.001, -.0042))] for y in np.linspace(.4585, yo(1), 12)], False), "carbon", "Aero", 60)
    fence = [(3.4830, roof(3.483) + .0004), (3.4830, .112), (3.470, .104), (3.30, .096), (3.05, .086), (2.88, .080), (2.80, .086)] + [(x, roof(x)) for x in np.linspace(2.82, 3.46, 14)]
    for s, nm in SIDES:
        slab(f"diffuser_fence1_{nm}", fence, "y", *sorted((s * .4555, s * .4605)), "carbon", "Aero", .0008)
        f2 = [(3.40, side(3.40)), (3.40, .078), (3.385, .070), (3.24, .064), (3.10, .070), (3.02, .085)] + [(x, side(x)) for x in np.linspace(3.06, 3.38, 9)]
        slab(f"diffuser_fence2_{nm}", f2, "y", *sorted((s * .700, s * .7045)), "carbon", "Aero", .0008)
        slab(f"diffuser_strake_{nm}", rounded([(3.10, .200), (3.262, .222), (3.262, .430), (3.240, .470), (3.205, .478), (3.10, .430)], .01, 4), "y", *sorted((s * .6765, s * .6805)), "carbon_matt", "Aero", .0008)
        # Mesh of the gearbox cooler, in the shadow above the wing
        lay = lambda y, z, d=0., s=s: Vector((3.200 - d, s * y, z))
        poly = rounded([(.378, .250), (.600, .245), (.606, .352), (.560, .356), (.376, .330)], .012, 4)
        honeycomb(f"cooler_mesh_{nm}", poly, lay, "mesh", "Tail", .0115, .0012, .005)
        plate(f"cooler_frame_{nm}", resample(outset(poly, .014), .012), lambda a, b, h, lay=lay: lay(a, b, -.0006 - h), .002, "bodyblack", "Tail", .0005, .015, holes=[resample(poly, .012)])
        slab(f"cooler_core_{nm}", [(3.150, .225), (3.182, .225), (3.182, .37), (3.150, .37)], "y", *sorted((s * .36, s * .62)), "alu_dark", "Tail", 0)
        for i, (y, z) in enumerate(((.480, .2830), (.735, .2790))):
            screw(f"diffuser_screw{i + 1}_{nm}", (3.440, s * y, side(3.44) + .0003), (-.15, 0, 1), .0055)
        # Wall between bumper and diffuser
        both_ = [Vector((x, s * y, z)) for x, y, z in ((3.06, .88, .45), (3.06, .88, .20), (3.06, .10, .20), (3.06, .10, .50))]
        add(f"tail_bulkhead_{nm}", both_, [(0, 1, 2, 3)], "black", "Tail")
    slab("diffuser_strut", rounded([(3.33, .315), (3.47, .345), (3.47, .372), (3.33, .355)], .004, 3), "y", -.06, .06, "carbon_dark", "Aero", .001)


def engine_cover():
    """Carbon cover sunk between the buttresses: flush at the rear, a V-shaped fairing at the front, louvres on both sides."""
    rim = resample(sym(rounded(body.ENGINE, [0, .2, .10, .08, .12, .15, .2, .2, .15, .15, .2, .15, .06, .02, 0], 6)), .02)
    top = lambda p: on_top(*p)
    base = lambda x: glide(x, (1.80, 2.20, 2.50, 2.75, 2.90, 3.026), (.856, .8600, .8620, .8560, .8470, .8320))

    def cover(x, y, h=0.):
        z = base(x)
        k = ease((2.300 - x) / .30)
        z += .150 * k * ease((abs(y) - .015) / .30)
        return Vector((x, y, min(z, top_z(x, y) - .001) + h))
    edge = [top(p) for p in rim]
    inn = outset(rim, -.012)
    foot = [cover(*p) for p in inn]
    foot = [Vector((f.x, f.y, min(f.z, e.z - .0012))) for f, e in zip(foot, edge)]
    loft("engine_rim", [edge, [p + Vector((0, 0, -.0025)) for p in edge], [Vector((*outset(rim, -.0030)[i], p.z - .0035)) for i, p in enumerate(edge)], [Vector((*outset(rim, -.0050)[i], min(p.z - .006, p.z))) for i, p in enumerate(edge)]], "bodyblack", "Body", True, angle=60)
    loft("engine_wall", [[Vector((*outset(rim, -.0050)[i], p.z - .006)) for i, p in enumerate(edge)], [f.lerp(Vector((*outset(rim, -.0050)[i], edge[i].z - .006)), .12) for i, f in enumerate(foot)], foot], "carbon", "Engine", True, angle=50)
    louvre = rounded([(2.300, .452), (2.300, .570), (2.480, .5835), (2.600, .5655), (2.625, .5450), (2.470, .4450)], .008, 4)
    holes = [resample(louvre, .02), [(x, -y) for x, y in resample(louvre, .02)][::-1], resample(rounded([(2.060, -.135), (2.236, -.140), (2.236, .140), (2.060, .135)], .02, 4), .02)]
    sheet("engine_cover", [tuple(p) for p in inn], holes, lambda x, y: cover(x, y), "carbon", "Engine", .018)
    # Slanted slats over the coil springs
    for s, nm in SIDES:
        lay = lambda x, y, h=0., s=s: side_of(cover(x, y, h), s)
        line = resample(louvre, .015)
        loft(f"engine_louvre_edge_{nm}", [[lay(*p, h) for p in outset(line, g)] for g, h in ((0, 0), (-.002, -.001), (-.003, -.008), (-.003, -.030))], "carbon_dark", "Engine", True, angle=60)
        # Four thin slats that open towards the rear
        for i, x in enumerate((2.352, 2.418, 2.484, 2.550)):
            y0, y1 = ramp(x, (2.30, 2.47, 2.625), (.452, .445, .545)), ramp(x, (2.30, 2.48, 2.60, 2.625), (.570, .5835, .5655, .5450))
            loft(f"engine_louvre{i + 1}_{nm}", [[lay(x + a, y, h) for a, h in ((-.034, -.0150), (-.016, -.0075), (.006, .0008), (.0075, .0002), (.0070, -.0012), (-.015, -.0098), (-.0335, -.0172))] for y in np.linspace(y0 - .003, y1 + .003, 7)], "carbon", "Engine", True, True, 50)
        # Latch
        c, d = Vector((2.800, .330)), Vector((.93, -.36)).normalized()
        n = Vector((-d.y, d.x))
        lay2 = lambda a, b, h=0., s=s: side_of(cover(*(c + d * a + n * b), h), s)
        oval = [(.022 * (1 if math.cos(t) > 0 else -1) + .024 * math.cos(t), .024 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
        plate(f"engine_latch_{nm}", oval, lambda a, b, h: lay2(a, b, h + .0002), .0022, "chrome_satin", "Hardware", .0006, .008, holes=[resample([(a * .72, b * .52) for a, b in oval], .008)])
        plate(f"engine_latch_tab_{nm}", [(a * .70, b * .50) for a, b in oval], lambda a, b, h: lay2(a, b, h + .0002), .0014, "alu_dark", "Hardware", .0005, .008)
        for i, t in enumerate(np.radians((20, 90, 160, 200, 270, 340))):
            a, b = .022 * (1 if math.cos(t) > 0 else -1) * (abs(math.cos(t)) > .1) + .0195 * math.cos(t), .0195 * math.sin(t)
            screw(f"engine_latch_screw{i + 1}_{nm}", lay2(a, b, .0022), (0, 0, 1), .0028)
    # Snorkel: a flat hood whose rear mouth breathes through a mesh
    zt = lambda x, y: .8830 + .012 * ease((2.10 - x) / .10) - .010 * (abs(y) / .17) ** 4
    h2 = [(1.985, -.150), (2.140, -.172), (2.1870, -.160), (2.1930, 0), (2.1870, .160), (2.140, .172), (1.985, .150)]
    h2 = resample(rounded(h2, .015, 4), .014)
    sheet("snorkel", h2, [], lambda x, y: Vector((x, y, zt(x, y))), "carbon", "Engine", .015)
    loft("snorkel_edge", [[Vector((x, y, zt(x, y))) for x, y in h2], [Vector((x, y, zt(x, y) - .0008)) for x, y in outset(h2, .0010)], [Vector((x, y, zt(x, y) - .0040)) for x, y in outset(h2, .0010)], [Vector((x, y, zt(x, y) - .0050)) for x, y in outset(h2, -.006)]], "carbon", "Engine", True, angle=60)
    both("snorkel_side", *skin([[Vector((x, y, zt(x, y) - .004)), Vector((x + .004, y - .001, base(x) - .004))] for x, y in ((1.99, .1485), (2.06, .159), (2.130, .166))], False), "carbon", "Engine", 50)
    honeycomb("snorkel_mesh", [(2.10, -.138), (2.234, -.142), (2.234, .142), (2.10, .138)], lambda x, y, d=0.: Vector((x, y, .8480 + (x - 2.10) * .06 - d)), "mesh_black", "Engine", .009, .0012, .005)
    add("snorkel_floor", [(2.04, -.15, .82), (2.25, -.15, .82), (2.25, .15, .82), (2.04, .15, .82)], [(0, 1, 2, 3)], "black", "Engine")
    # Folded ridge that carries the lower edge of the rear window: a V with its point at the snorkel
    vee = curve([Vector(cover(x, y, h)) for x, y, h in ((1.995, .004, .026), (1.965, .060, .030), (1.925, .150, .024), (1.890, .250, .012), (1.870, .330, .002))], 8)
    both("engine_vee", *skin([[p + Vector((a, a * .45, b)) for a, b in ((.044, -.050), (.026, -.018), (.012, -.003), (0, 0), (-.012, -.004), (-.024, -.020), (-.030, -.050))] for p in vee], False), "carbon", "Engine", 70)
    # Rear window behind the seats
    pane = lambda t, y, h=0.: Vector((1.985 - .115 * t, y, 1.046 - .175 * t - .055 * (y / .42) ** 2 * (1 - t)))
    loft("rear_window", [[pane(t, y) for y in np.linspace(-.40, .40, 21)] for t in np.linspace(0, 1, 6)], "lexan", "Glass", angle=60)
    for i, t in enumerate((0, 1)):
        loft(f"rear_window_frame{i + 1}", [[pane(t, y) + Vector((a, 0, b)) for a, b in ((.004, .008), (.004, -.012), (-.004, -.012), (-.004, .008))] for y in np.linspace(-.41, .41, 21)], "carbon_dark", "Glass", True, True, 50)
    both("rear_window_post", *skin([[pane(t, .40) + Vector((a, b, 0)) for a, b in ((.004, -.010), (.004, .016), (-.004, .016), (-.004, -.010))] for t in np.linspace(0, 1, 6)], True, True), "carbon_dark", "Glass", 50)
    # What the slats show: the tops of the dampers
    for s, nm in SIDES:
        base_ = Vector((2.40, s * .50, .79))
        tube(f"damper_{nm}", [base_ + Vector((0, 0, -.18)), base_], .026, "blue_anod", "Engine", 24)
        tube(f"damper_spring_{nm}", [base_ + Vector((.040 * math.cos(t), .040 * math.sin(t), -.16 + .16 * t / 44)) for t in np.linspace(0, 44, 180)], .0055, "alu", "Engine", 10)
        tube(f"damper_pot_{nm}", [base_ + Vector((.10, 0, -.10)), base_ + Vector((.17, 0, -.03))], .020, "gold", "Engine", 20)
    slab("engine_dark", [(1.99, .66), (3.00, .60), (3.00, .62), (1.99, .68)], "y", -.60, .60, "black", "Engine", 0)


def build(shells):
    shells[2].use()
    fascia()
    strip()
    tail_lamps()
    rain_light()
    exhausts()
    quarters()
    diffuser()
    engine_cover()
