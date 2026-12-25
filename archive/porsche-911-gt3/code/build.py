"""Builds the whole car: blender -b --factory-startup -P build.py -- <out.blend> [renders dir] [views]"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import studio
from interior import crest, interior
from kit import *  # noqa: F403
from looks import coordinates, materials
from surface import FRONT_AXLE, REAR_AXLE

NOSE_SEAM = [(.666, .912, .580), (.585, .903, .572), (.461, .870, .570), (.375, .821, .570), (.301, .750, .561), (.229, .643, .553), (.167, .515, .551), (.136, .388, .548)]


def on_side(s, h=.0012):
    return lambda x, z: (x, s * (side_y(x, z) + h), z)


def on_top(h=.0012):
    return lambda x, y: (x, y, top_z(x, y) + h)


def on_rear(h=.0012):
    """u runs to the right as read from behind the car (+y)."""
    def lay(y, z):
        p = surf((6, y, z), (-1, 0, 0))
        return ((p.x if p else 4.5) + h, y, z)
    return lay


def on_front(y, z, h):
    p = surf((-1, y, z), (1, 0, 0))
    return ((p.x if p else .1) + h, y, z)


# ---------------------------------------------------------------- body
def arch(x0, z0, r, z_from, z_to, n=10):
    """Points on the front edge of a wheel arch between two heights."""
    return [(x0 - math.sqrt(max(r * r - (z - z0) ** 2, 0)), z) for z in np.linspace(z_from, z_to, n)]


def pocket(name, poly, lay, depth, wall, floor_, taper=.90, both=False, soft=.004, step=.03):
    """Recess behind a hole in the body. lay(a, b, d) gives the point at depth d below the surface."""
    c = np.mean(poly, 0)
    k = lambda f: [tuple(c + (np.array(p) - c) * f) for p in poly]
    rows = [[lay(*p, d) for p in k(f)] for d, f in ((0, 1.), (soft * .35, .998), (soft, .985), (depth - soft, taper + .012), (depth, taper))]
    base = k(taper)
    for s, nm in SIDES if both else ((1, ""),):
        m = (lambda p: p) if s > 0 else (lambda p: (p[0], -p[1], p[2]))
        t = f"_{nm}" if nm else ""
        loft(f"{name}_wall{t}", [[m(p) for p in r] for r in rows], wall, "Body", True, angle=50)
        patch(f"{name}_floor{t}", base, lambda a, b: m(lay(a, b, depth)), floor_, "Body", step)


REAR = lambda z, y, d: on_rear(-d)(y, z)
NOSE = lambda z, y, d: on_front(y, z, d)


def body():
    b = Body()
    # Wheel arches first, so that every later panel ends at their edge
    for x, z, r in ((FRONT_AXLE, .357, .374), (REAR_AXLE, .374, .392)):
        b.cut([(x + c, z + d) for c, d in ring(96, r)], "y", .50, 1.3, both=True)
    front(b)
    glasshouse(b)
    tail(b)
    b.cut(rounded([(1.622, .250), (1.585, .42), (1.560, .62), (1.558, .73), (1.580, .800), (1.652, .880), (1.72, .880), (2.835, .905), (2.888, .75), (2.850, .60), (2.735, .41), (2.60, .310), (2.38, .268)],
                  [.03, .1, .1, .1, .06, .04, .03, .03, .3, .4, .2, .2, .2]), "y", .5, 1.2, "door", "paint", both=True, origin=(1.62, .84, .5))
    return b.finish()


SLOT = rounded([(.161, .114), (.158, .352), (.165, .366), (.183, .362), (.186, .116)], [.006, .008, .008, .008, .006], 4)
INTAKE = rounded([(.347, .474), (.392, .470), (.414, .500), (.450, .716), (.438, .748), (.187, .774), (.187, .622)], [.01, .02, .02, .03, .02, .002, .002], 6)
PLATE = rounded(sym([(.590, 0), (.590, .290), (.418, .362), (.410, .350), (.410, 0)]), [0, .022, .012, .012, 0, .012, .012, .022], 6)


def front(b):
    lamps(b)
    # Bonnet with two slots right behind its front edge
    b.cut(SLOT, "z", .45, 1.2, both=True)
    ys = np.linspace(0, 1, 12)
    hood = rounded(sym([(.128 + .010 * y * y, .367 * y) for y in ys[:9:2]] + [(.139, .362), (.30, .400), (.541, .461), (.85, .515), (1.13, .557), (1.330, .592)]
                       + [(1.428 - .098 * y ** 2.3, .592 * y) for y in ys[::-1]]), .015, 5)
    b.cut(hood, "z", .42, 1.2, "bonnet", "paint", gap=.0016)
    pocket("bonnet_slot", SLOT, lambda x, y, d: (x + d * .8, y, top_z(x, y) - d), .030, "black_satin", "black", .97, True, .003)
    # Bumper: wide mesh in the middle, a black recessed panel with one blade on each side
    b.cut(INTAKE, "x", -.2, .50, both=True)
    grille = rounded(sym([(.343, 0), (.343, .480), (.186, .640), (.186, 0)]), [0, .004, .004, 0, .004, .004], 4)
    b.cut(grille, "x", -.2, .45, "grille_mesh", "mesh", "Aero", thick=0, gap=0)
    bpy.data.objects["grille_mesh"].location.x = .045
    pocket("front_intake", INTAKE, NOSE, .036, "black_satin", "black_satin", .93, True, .003)
    for s, nm in SIDES:
        rows = []
        for y in np.linspace(.492, .742, 16):  # blade that divides the recess
            z = .372 + .050 * (y - .492) / .25
            rows.append([NOSE(z + a, s * y, d) for a, d in ((.012, .037), (.007, .010), (.002, .006), (-.004, .009), (-.010, .037))])
        loft(f"front_intake_blade_{nm}", rows, "black_satin", "Aero", True, True, 40)
    b.cut(rounded(sym([(.192, 0), (.192, .60), (.192, .80), (.192, .96), (.05, .96), (.05, 0)]), [0, .05, .05, 0, 0, 0, 0, 0, .05, .05], 5), "x", -.2, .80, "front_chin", "black_satin", "Aero", gap=.0008)
    # Black outlet panel in front of the wheel and the slim side lamp above it
    edge = arch(FRONT_AXLE, .357, .3755, .462, .196)
    b.cut([(.516, .462), *edge, (.500, .196), (.499, .430)], "y", .60, 1.2, "front_outlet", "black_satin", "Aero", both=True, gap=.0008)
    b.cut(rounded([(.508, .590), (.552, .612), (.706, .624), (.694, .600), (.676, .590)], [.004, .02, .004, .01, .004]), "y", .60, 1.2, "side_marker", "lamp_gloss", "Lights", both=True, gap=.0008, thick=.004)
    for s, nm in SIDES:
        ribbons(f"side_marker_line_{nm}", [[(.545, .6030), (.600, .6075), (.688, .6125)]], on_side(s, .0008), .0036, "indicator", "Lights", .01)
        for i in range(3):  # vertical slats in the outlet panel
            x = .530 + i * .026
            slab(f"front_outlet_slat_{nm}{i + 1}", [(x, .235), (x + .004, .425), (x + .010, .425), (x + .006, .235)], "y", *sorted((s * (side_y(x, .33) - .010), s * (side_y(x, .33) + .0035))), "black_satin", "Aero", .0015)


def lamps(b):
    up = Vector((.308, .028, .234)).normalized()
    d = Vector((-.60, .30, .74))
    d = (d - up * d.dot(up)).normalized()
    right, a, e = d.cross(up), .192, .128
    c = surf(Vector((.513, .688, .688)) + d * .5, -d)

    def tube_of(g, lo=-.24, hi=.2):
        k = 64
        r = [up * x + right * y for x, y in ring(k, a + g, e + g)]
        v = [c + d * lo + q for q in r] + [c + d * hi + q for q in r]
        return v, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    b.cut(None, None, 0, 0, "headlight_lens", "lens", "Lights", both=True, solid=tube_of, thick=.002)
    b.cut(None, None, 0, 0, "headlight_seal", "trim", "Lights", both=True, solid=lambda g: tube_of(g + .007), thick=.012)

    def at(u, w, h):
        q = c + up * u + right * w
        return surf(q + d * .4, -d) + d * h

    def shell(name, rows, mat, k=64):
        v = [tuple(at(x * a * s, y * e * s, h)) for s, h in rows for x, y in ring(k, 1)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
        for s, nm in SIDES:
            add(f"{name}_{nm}", v if s > 0 else flip(v), f, mat, "Lights", 50)
    shell("headlight_rim", [(1.0, -.004), (.985, -.010), (.88, -.014), (.86, -.026)], "lamp_dark")
    shell("headlight_ring", [(.862, -.016), (.850, -.013), (.838, -.017), (.836, -.026)], "chrome")
    shell("headlight_bowl", [(.835, -.022), (.80, -.048), (.55, -.068), (.02, -.074)], "lamp_dark")
    # The optics look straight ahead, not along the lens
    fw = Vector((-.93, .10, .35)).normalized()
    sx = fw.cross(Vector((0, 0, 1))).normalized()
    sz = sx.cross(fw)
    m = at(-.008, 0, -.040)

    def solid(name, prof, mat, centre, k=32, sq=1.):
        v = [centre + sx * r * math.copysign(abs(x) ** sq, x) + sz * r * math.copysign(abs(y) ** sq, y) + fw * h for r, h in prof for x, y in ring(k, 1)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(prof) - 1) for j in range(k)] + [tuple(range((len(prof) - 1) * k, len(prof) * k))]
        for s, nm in SIDES:
            add(f"{name}_{nm}", [tuple(p) for p in v] if s > 0 else flip([tuple(p) for p in v]), f, mat, "Lights", 40)
    def block(name, q, w0, h0, w1, h1, d0, d1, mat, bev=.003):
        """Box along the view axis; the front face can differ from the back."""
        v = [q + sx * x * w + sz * z * h + fw * d for w, h, d in ((w0, h0, d0), (w1, h1, d1)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for s, nm in SIDES:
            vv = [tuple(p) for p in v]
            bevel(add(f"{name}_{nm}", vv if s > 0 else flip(vv), f, mat, "Lights"), bev, 3)
    # One square matrix projector between two bright brackets that carry the light signature
    q = at(.006, 0, -.044)
    block("headlight_module", q, .040, .036, .037, .033, -.03, .006, "lamp_dark", .010)
    solid("headlight_module_frame", [(.0325, .004), (.0325, .0085), (.0300, .0095), (.0290, .006)], "chrome_satin", q, 48, .55)
    solid("headlight_projector", [(.0290, .004), (.0278, .0085), (.0240, .0110), (.0120, .0125), (.003, .0128)], "lens_core", q, 48, .60)
    solid("headlight_module_core", [(.0150, .0122), (.0148, .0142), (.0136, .0148), (.002, .0149)], "lamp_gloss", q, 40, .5)
    for tag, sgn in (("in", -1), ("out", 1)):
        for k_, (a0, a1) in enumerate(((-58, -6), (6, 58))):
            path = [at(a * .70 * math.sin(math.radians(g)) + .004, sgn * e * .74 * math.cos(math.radians(g)), -.030) for g in np.linspace(a0, a1, 15)]
            for s, nm in SIDES:
                m = [Vector((p.x, s * p.y, p.z)) for p in path]
                tube(f"headlight_drl_{tag}{k_ + 1}_{nm}", m, .0062, "drl", "Lights", 14)
                tube(f"headlight_drl_seat_{tag}{k_ + 1}_{nm}", [p + Vector((.006, 0, -.004)) for p in m], .0095, "chrome_satin", "Lights", 12)
    for nm_, r_ in (("a", .50), ("b", .90)):
        path = [at(a * r_ * x, e * r_ * y, -.052 if nm_ == "a" else -.0215) for x, y in ring(64, 1)]
        for s, nm in SIDES:
            tube(f"headlight_line_{nm_}_{nm}", [(p.x, s * p.y, p.z) for p in path], .0013, "chrome_satin", "Lights", 6, True)
    for s, nm in SIDES:
        def script(u, v, s=s):
            p = at(-.1575 + v, -s * u, -.0035)
            return (p.x, s * p.y, p.z)
        lettering(f"headlight_script_{nm}", "PORSCHE", script, .0050, .0060, .0009, "chrome_satin", "Lights", .5)


def glasshouse(b):
    ys = np.linspace(0, 1, 16)
    screen = [(1.448 + .185 * y ** 2.4, .690 * y) for y in ys] + [(1.75, .655), (1.90, .600)] + [(2.020 + .040 * y * y, .526 * y) for y in ys[::-1]]
    b.cut(rounded(sym([(2.030, 0), (2.045, .498), (1.955, .545), (1.965, .36), (1.955, 0)]), [0, .02, .02, .1, 0, .1, .02, .02], 5), "z", .75, 1.5, "windscreen_band", "trim", "Glass", gap=0, thick=.004)
    b.cut(rounded(sym(screen), .025, 4), "z", .75, 1.5, "windscreen", "glass", "Glass", thick=.004)
    b.cut(outset(rounded(sym(screen), .025, 4), .012), "z", .75, 1.5, "windscreen_trim", "trim", "Glass", gap=.0008, thick=.005)
    b.cut(rounded(sym([(2.078, 0), (2.080, .500), (2.120, .522), (2.78, .505), (2.90, .460), (2.905, 0)]), [0, .03, .03, .05, .05, 0, .05, .05, .03, .03], 6),
          "z", 1.0, 1.5, "roof", "paint", "Body", gap=.0009)
    rear = rounded(sym([(2.945, 0), (2.94, .44), (3.02, .475), (3.44, .425), (3.47, .39), (3.475, 0)]), [0, .03, .05, .03, .03, 0, .03, .03, .05, .03], 6)
    b.cut(rear, "z", .85, 1.5, "rear_window", "glass", "Glass", thick=.004)
    b.cut(outset(rear, .011), "z", .85, 1.5, "rear_window_trim", "trim", "Glass", gap=.0008, thick=.005)
    b.cut(rounded(sym([(3.488, 0), (3.488, .400), (3.62, .412), (3.95, .425), (4.055, .400), (4.075, .30), (4.08, 0)]), [0, .03, .1, .08, .05, .1, 0, .1, .05, .08, .1, .03], 6),
          "z", .7, 1.3, "engine_cover", "black_satin", "Body")
    bpy.data.objects["engine_cover"].location.z = -.014
    b.cut(rounded([(1.765, .888), (1.92, .995), (2.13, 1.108), (2.36, 1.172), (2.55, 1.180), (2.765, 1.158), (2.825, .918)], [.015, .3, .3, .3, .3, .03, .025]),
          "y", .3, 1.2, "door_glass", "glass", "Glass", both=True, thick=.004)
    b.cut(rounded([(2.862, .922), (2.800, 1.150), (2.96, 1.122), (3.17, 1.068), (3.33, 1.012), (3.405, .972), (3.375, .945), (3.20, .936)], [.025, .03, .3, .3, .2, .03, .04, .3]),
          "y", .3, 1.2, "quarter_glass", "glass", "Glass", both=True, thick=.004)
    b.cut(rounded([(1.715, .872), (1.91, 1.008), (2.125, 1.122), (2.36, 1.186), (2.55, 1.194), (2.78, 1.172), (2.97, 1.137), (3.18, 1.083), (3.35, 1.024), (3.440, .972), (3.385, .930), (3.20, .921), (2.85, .905)],
                  [.012, .3, .3, .3, .3, .3, .3, .3, .2, .03, .05, .3, .3]), "y", .3, 1.2, "window_trim", "trim", "Glass", both=True, gap=.0008, thick=.005)


def tail(b):
    b.cut(rounded(sym([(.7795, 0), (.7795, .52), (.7775, .66), (.7755, .700), (.7735, .698), (.7745, .52), (.7745, 0)]), [0, .2, .1, .001, .001, .2, 0, .2, .001, .001, .1, .2], 5),
          "x", 3.93, 4.8, "tail_light_bar", "light_red", "Lights", gap=.0002, thick=.004)
    b.cut(rounded(sym([(.7885, 0), (.7878, .52), (.7845, .68), (.7780, .745), (.7700, .735), (.7665, .60), (.7665, 0)]), [0, .2, .1, .004, .01, .1, 0, .1, .01, .004, .1, .2], 5),
          "x", 3.93, 4.8, "tail_light_band", "lamp_red", "Lights", gap=.0003, thick=.004)
    b.cut(rounded(sym([(.793, 0), (.792, .52), (.788, .70), (.778, .88), (.754, .88), (.736, .824), (.7175, .766), (.716, .69), (.716, .52), (.716, 0)]),
                  [0, .2, .2, 0, 0, .02, .02, .05, .05, 0, .05, .05, .02, .02, 0, 0, .2, .2], 5), "x", 3.89, 4.8, "tail_light_housing", "lamp_gloss", "Lights", thick=.005)
    b.cut(rounded([(.587, .742), (.585, .562), (.574, .548), (.548, .566), (.543, .738)], [.004, .008, .008, .02, .004]), "x", 3.98, 4.7, "rear_reflector", "reflector_red", "Lights", both=True, thick=.004, gap=.0012)
    b.cut(CORNER, "x", 3.95, 4.7, both=True)
    b.cut(VENT, "x", 3.92, 4.7, both=True)
    b.cut(PLATE, "x", 4.2, 4.8)
    b.cut(rounded(sym([(.398, 0), (.398, .535), (.300, .648), (.296, .96), (.05, .96), (.05, 0)]), [0, .03, .03, 0, 0, 0, 0, 0, .03, .03], 6), "x", 3.60, 4.8, "rear_fascia", "black_satin", "Aero", gap=.0012)
    pocket("rear_vent", VENT, REAR, .060, "black_satin", "black", .96, True, .003)
    pocket("rear_corner", CORNER, REAR, .021, "paint", "paint", .80, True, .012)
    pocket("plate_recess", PLATE, REAR, .020, "paint", "paint", .93, False, .008)
    for s, nm in SIDES:
        for i in range(5):  # horizontal slats in the outlet
            z = .345 + i * .046
            rows = [[REAR(z + a, s * y, d) for a, d in ((.0035, .050), (.0030, .006), (0, .003), (-.0030, .006), (-.0035, .050))] for y in np.linspace(.757, .798, 5)]
            loft(f"rear_vent_slat_{nm}{i + 1}", rows, "black_satin", "Aero", True, True, 40)


VENT = rounded([(.590, .756), (.586, .796), (.570, .806), (.312, .808), (.308, .778), (.52, .752)], [.008, .01, .02, .008, .008, .05], 5)
CORNER = rounded([(.5405, .751), (.5450, .574), (.425, .556), (.397, .562), (.300, .668), (.300, .776)], [.004, .02, .03, .03, .01, .004], 6)


# ---------------------------------------------------------------- aero
def foil(x0, z0, x1, z1, t, camber):
    c, d = [], Vector((x1 - x0, z1 - z0))
    n = Vector((-d.y, d.x)).normalized()
    for s in (1, -1):
        for u in (np.linspace(0, 1, 18) if s > 0 else np.linspace(1, 0, 18)[1:-1]):
            c.append(tuple(Vector((x0, z0)) + d * float(u) - n * camber * math.sin(math.pi * u) + n * s * (t * 2.67 * (math.sqrt(u) - u) + .0015) / 2))
    return c


def aero():
    # Splitter: a thick lip that follows the nose in plan and ends at the wheel
    edge = [(.632 - .640 * math.cos(t) ** .72, .905 * math.sin(t) ** .80) for t in np.linspace(0, math.pi / 2, 57)]
    v = [p for x, y in edge for p in ((x + .060, y * .93, .104), (x + .004, y * .997, .104), (x - .002, y, .110), (x + .001, y - .001, .134), (x + .010, y * .990, .142), (x + .060, y * .93, .150))]
    f = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(len(edge) - 1) for j in range(6)] + [tuple(range(6 * len(edge) - 6, 6 * len(edge)))]
    for s, nm in SIDES:
        add(f"front_lip_{nm}", v if s > 0 else flip(v), f, "black_satin", "Aero", 40)
    slab("front_undertray", sym([*((x + .03, y * .96) for x, y in edge), (.66, .60), (.45, 0)]), "z", .106, .118, "black_satin", "Aero")
    # Walls between the bumper opening and the mesh, radiator dark behind it
    g = rounded(sym([(.343, 0), (.343, .472), (.188, .630), (.188, 0)]), [0, .004, .004, 0, .004, .004], 4)
    k = len(g)
    add("grille_duct", [on_front(y, z, h) for h in (0, .047) for z, y in g], [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], "black_satin", "Aero")
    add("grille_back", [on_front(y, z, .10) for z, y in g], [tuple(range(k))], "black", "Aero")
    for i, y in enumerate((-.24, 0, .24)):
        tube(f"grille_strut_{i + 1}", [on_front(y, z, .043) for z in (.204, .27, .340)], .0020, "black_satin", "Aero", 8)
    # Slim skirt under the painted sill
    xs, v = np.linspace(1.392, 3.070, 44), []
    for x in xs:
        y = max(side_y(x, z) for z in (.125, .15, .175))
        v += [(x, .70, .098), (x, y + .010, .098), (x, y + .016, .106), (x, y + .013, .142), (x, y + .004, .152), (x, .70, .152)]
    f = [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(43) for j in range(6)] + [tuple(range(6)), tuple(range(258, 264))]
    for s, nm in SIDES:
        add(f"side_skirt_{nm}", v if s > 0 else flip(v), f, "black_satin", "Aero", 25)
        seam_ = [on_side(s, .0005)(x, .232) for x in np.linspace(1.43, 3.04, 60)]
        tube(f"sill_crease_{nm}", seam_, .0012, "decal", "Body", 6)
    wing()
    ducktail()
    diffuser()


def wing():
    """Painted main plane, swept forward at the tips, hanging from two slotted swan necks."""
    w = .672
    plan = lambda y: (-.055 * (abs(y) / w) ** 2.0, .010 * (abs(y) / w) ** 2)
    prof = foil(4.055, 1.098, 4.400, 1.150, .036, .022)
    ys = np.linspace(-w, w, 41)
    loft("wing_main", [[(x + plan(y)[0], y, z + plan(y)[1]) for x, z in prof] for y in ys], "paint", "Aero", True, True, 50)
    tube("wing_gurney", [(4.399 + plan(y)[0], y, 1.153 + plan(y)[1]) for y in ys], .0022, "black_satin", "Aero", 8)
    plate = rounded([(3.955, 1.098), (4.010, 1.158), (4.352, 1.178), (4.364, 1.166), (4.318, 1.062), (4.290, 1.040), (3.985, 1.058)], [.03, .04, .012, .02, .05, .03, .03], 8)
    for s, nm in SIDES:  # end plates lean outwards towards the bottom
        k, v = len(plate), []
        for t_ in (0, .011):
            v += [(x, s * (w + t_ + .030 * max(0, (1.115 - z) / .075) ** 1.4), z) for x, z in plate]
        bevel(add(f"wing_endplate_{nm}", v, [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], "paint", "Aero", 30), .003, 3)
    c, h = .456, .010
    leg = rounded([(3.735, .950), (3.800, 1.085), (3.862, 1.178), (3.915, 1.205), (4.250, 1.204), (4.292, 1.182), (4.286, 1.168), (4.235, 1.166), (4.090, 1.172), (4.055, 1.150), (4.090, 1.000), (4.135, .905), (3.80, .905)],
                  [.02, .1, .06, .05, .03, .008, .008, .02, .02, .03, .1, .01, .01], 7)
    slot = rounded([(3.826, 1.010), (3.893, 1.150), (3.925, 1.176), (4.028, 1.174), (4.022, 1.140), (4.050, 1.020), (4.066, .955), (3.812, .955)], [.02, .04, .02, .012, .03, .05, .01, .01], 6)
    for s, nm in SIDES:
        for sd in (0, 1):
            y = s * (c + sd * 2 * h)
            o = sheet(f"wing_neck_{'in' if sd == 0 else 'out'}_{nm}", leg, [slot], lambda x, z: (x, y, z), "black_satin", "Aero", .03)
            flip_out(o, s * (1 if sd else -1))
        for tag, o in (("rim", leg), ("slot", slot)):
            loft(f"wing_neck_{tag}_{nm}", [[(x, s * (c + a), z) for x, z in o] for a in (0, 2 * h)], "black_satin", "Aero", True, angle=35)
        m = c + h
        slab(f"wing_mount_{nm}", rounded([(4.095, 1.128), (4.105, 1.170), (4.262, 1.172), (4.275, 1.140)], .008), "y", *sorted((s * (m - .019), s * (m + .019))), "black_satin", "Aero", .003)
        for i, x in enumerate((4.130, 4.235)):
            revolve(f"wing_bolt_{nm}{i + 1}", (x, s * (m + .0190), 1.156), (0, s, 0), [(.0070, 0), (.0068, .0030), (.0045, .0036), (.0040, .0012)], "chrome_satin", "Aero", 24)
        bevel(solidify(patch(f"wing_foot_{nm}", rounded([(3.740, s * (m - .030)), (3.740, s * (m + .024)), (4.120, s * (m + .016)), (4.120, s * (m - .030))], .010), lambda x, y: (x, y, top_z(x, y) + .009), "black_satin", "Aero", .03), .016, 0), .003)


def ducktail():
    v, rows, m = [], [], 9
    for y in np.linspace(-.66, .66, 67):
        a = abs(y)
        e = 1 if a < .40 else max(0, 1 - ((a - .40) / .26)) ** 1.6  # full height in the middle, melts into the fender
        lip = 4.455 - .075 * (a / .42) ** 2 if a < .42 else 4.38 - .24 * ((a - .42) / .24) ** .9
        x0 = 4.06
        zm = top_z(x0 + (lip - x0) * .6, y)
        zl = top_z(min(lip, 4.40), y)
        top = .912 * e + (zl - .002) * (1 - e)
        rows.append(len(v))
        v += [(x0, y, top_z(x0, y) - .006), (x0 + (lip - x0) * .3, y, top_z(x0 + (lip - x0) * .3, y) + .004 * e - .003), (x0 + (lip - x0) * .6, y, zm + (.900 - zm) * e * .75 - .003 * (1 - e)), (lip - .05 * min(1, (lip - x0) / .3), y, top - .006 * e),
              (lip, y, top), (lip + .006, y, top - .006 * e), (lip - .004, y, top - .024 * e - .002), (lip - .030, y, top - .062 * e - .006), (lip - .055, y, min(top - .10 * e, zl - .012))]
    f = [(a + i, a + (i + 1) % m, b + (i + 1) % m, b + i) for a, b in zip(rows, rows[1:]) for i in range(m)] + [tuple(range(m)), tuple(range(rows[-1], rows[-1] + m))]
    add("ducktail", v, f, "paint", "Aero", 48)
    ys = np.linspace(-.368, .368, 41)
    at_ = lambda y, k, h: (4.449 - .075 * (abs(y) / .42) ** 2 - .043 * k + h, y, .912 - .034 - .050 * k)
    fade = lambda y: min(1, (.374 - abs(y)) / .02) ** .5
    loft("tail_grille_back", [[at_(y, .5 + (k - .5) * fade(y), .0015) for k in (0, .5, 1)] for y in ys], "black", "Aero", angle=60)
    uv_box(loft("tail_grille", [[at_(y, .5 + (k - .5) * fade(y), .0040) for k in (0, .5, 1)] for y in ys], "mesh", "Aero", angle=60), .0075, 1.732)
    tube("tail_grille_frame", [at_(y, .5 - .5 * fade(y), .0035) for y in ys] + [at_(y, .5 + .5 * fade(y), .0035) for y in ys[::-1]], .0028, "black_satin", "Aero", 8, True)
    seam("engine_lid_seam", [(3.99, .39, .89), (4.02, .45, .885), (4.051, .521, .870), (4.083, .627, .836), (4.117, .696, .801), (4.134, .725, .783)])
    seam("bumper_seam", [(4.134, .725, .783), (4.002, .792, .775), (3.90, .835, .768), (3.80, .868, .760), (3.735, .885, .753)])


def diffuser():
    # Lip of the diffuser: steps up at both sides and once more over the tailpipes
    v, m = [], 5
    ys = np.linspace(-.80, .80, 161)
    for y in ys:
        a = abs(y)
        z = float(np.interp(a, [0, .105, .150, .535, .632, .70, .80], [.366, .366, .330, .330, .236, .230, .236]))
        p = surf((6, y, z), (-1, 0, 0))
        x = min(p.x if p else 4.1, 4.56) - .010 * float(np.interp(a, [.105, .150], [1, 0]))
        v += [(x - .02, y, z + .024), (x + .012, y, z + .014), (x + .022, y, z + .002), (x + .012, y, z - .010), (x - .06, y, z - .012)]
    f = [(i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j) for i in range(160) for j in range(m)] + [tuple(range(m)), tuple(range(160 * m, 161 * m))]
    add("rear_shelf", v, f, "black_satin", "Aero", 40)
    slab("rear_diffuser", rounded([(3.95, .13), (4.40, .215), (4.44, .30), (4.36, .32), (3.95, .19)], .01), "y", -.62, .62, "black", "Aero")
    for i in range(8):
        y = (i - 3.5) * .165
        if abs(y) > .1:
            slab(f"diffuser_fin_{i + 1}", rounded([(4.0, .098), (4.42, .165), (4.470, .225), (4.44, .312), (4.0, .19)], [0, .03, .03, 0, 0]), "y", y - .0045, y + .0045, "black_satin", "Aero", .002)
    slab("exhaust_surround", rounded([(.205, -.128), (.205, .128), (.356, .128), (.356, -.128)], .02), "x", 4.36, 4.430, "black", "Aero")
    for s, nm in SIDES:
        turn = Matrix.Translation((4.572, s * .0605, .282)) @ Matrix.Rotation(math.radians(90), 4, "Z")
        o = lathe(f"exhaust_{nm}", [(.0455, .0015), (.0475, 0), (.0498, .0012), (.0508, .005), (.0505, .20), (.0440, .20), (.0445, .012)], "titanium", "Body", 72)
        o.matrix_world = turn
        o = lathe(f"exhaust_baffle_{nm}", [(.0440, .105), (.0260, .118), (.0245, .180), (.0270, .180), (.0285, .122), (.0440, .110)], "titanium", "Body", 48)
        o.matrix_world = turn
        o = lathe(f"exhaust_core_{nm}", [(0, .150), (.0245, .150)], "black", "Body", 32, False)
        o.matrix_world = turn


# ---------------------------------------------------------------- body details
def trimmings():
    o = lettering("rear_wordmark", "PORSCHE", lay_at(on_rear(.0085), .7455), .0165, .040, .0056, "black_satin", "Body", .86)
    flip_out(o, 1, 0)
    solidify(o, .007)
    o = logo("rear_badge", lambda u, z, h: on_rear(.0008 + h)(u - .0693, .680 + z), .0315, .028, "decal", "Body", .0016)
    flip_out(o, 1, 0)
    solidify(o, .0022)
    # Number plate
    p = max(on_rear(0)(y, z)[0] for y in (0, .2, .25) for z in (.445, .49, .535)) - .0185
    slab("number_plate", rounded([(.437, -.26), (.437, .26), (.547, .26), (.547, -.26)], .008), "x", p + .002, p + .006, "plate", "Body", .001)
    lettering("number_plate_text", "911 GT3", lambda u, z: (p + .0072, .022 + u, .457 + z), .070, .037, .0098, "decal", "Body", .42)
    slab("number_plate_band", rounded([(.4395, -.2575), (.4395, -.2170), (.5445, -.2170), (.5445, -.2575)], .005), "x", p + .0055, p + .0066, "plate_blue", "Body", .0002)
    lettering("number_plate_country", "P", lambda u, z: (p + .0072, -.2372 + u, .449 + z), .021, .014, .0036, "plate", "Body", .3)
    for i in range(12):
        a = math.pi / 6 * i
        star = [(p + .0070, -.2372 + .0125 * math.sin(a) + r * math.sin(b_), .517 + .0125 * math.cos(a) + r * math.cos(b_)) for b_, r in ((math.pi / 5 * j, .0026 if j % 2 == 0 else .0011) for j in range(10))]
        add(f"number_plate_star{i + 1}", star, [tuple(range(10))], "gold", "Body")
    rim = [(z, y) for z, y in rounded([(.437, -.26), (.437, .26), (.547, .26), (.547, -.26)], .008)]
    tube("number_plate_rim", [(p + .0062, y, z) for z, y in rim], .0014, "decal", "Body", 6, True)
    slab("rear_camera", rounded([(.5705, -.020), (.5705, .020), (.5820, .016), (.5820, -.016)], .004), "x", on_rear(0)(0, .576)[0] - .03, on_rear(0)(0, .576)[0] - .006, "trim", "Body", .002)
    revolve("rear_camera_lens", (on_rear(-.0065)(0, .576)[0], 0, .576), (1, 0, -.35), [(.0050, 0), (.0046, .0016), (.0030, .0022)], "lens_core", "Body", 24)

    def disc(name, lay, a0, b0, r):  # round shut line of a sensor or cover
        v = [lay(a0 + a * q, b0 + b_ * q) for q in (r, r + .0013) for a, b_ in ring(32, 1)]
        add(name, v, [(i, (i + 1) % 32, (i + 1) % 32 + 32, i + 32) for i in range(32)], "decal", "Body")
    for i, y in enumerate((-.455, .455)):
        disc(f"rear_sensor_{i + 1}", on_rear(.0006), y, .520, .0105)
    for i, y in enumerate((-.24, .24)):
        disc(f"front_sensor_{i + 1}", lambda a, b_: on_front(a, b_, -.0008), y, .392, .0105)
    disc("rear_tow_cover", on_rear(.0006), .412, .486, .0240)
    tail_lamps()
    bonnet_crest()
    for s, nm in SIDES:
        side = on_side(s)
        # Door handle in its recess
        v = [side(2.615 + c, .705 + d) for c, d in ring(40, .128, .031)]
        add(f"door_handle_recess_{nm}", v, [tuple(range(40))], "paint_dark", "Body")
        v, n, k = [], 21, 14
        for i in range(n):
            u = 2 * i / (n - 1) - 1
            r = max(.02, (1 - abs(u) ** 3.2)) ** .5
            x = 2.625 + u * .135
            v += [(x, s * (side_y(x, .706) + .008 + .016 * (1 - u * u) + c * .010 * r), .708 + d * .0135 * r) for c, d in ring(k, 1)]
        add(f"door_handle_{nm}", v, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple(range((n - 1) * k, n * k))], "paint", "Body", 50)
        mirror(s, nm)
    # Shut line between bumper and fender
    seam("nose_seam", NOSE_SEAM)
    # Fuel filler on the right fender
    c = lift((1.338, .800, .790), 0)
    n = (lift(c, .01) - c).normalized()
    a = n.cross(Vector((1, 0, 0))).normalized()
    e = a.cross(n)
    v = []
    for r in (.0830, .0852):
        v += [surf(c + e * x * r + a * y * r + n * .2, -n) + n * .0008 for x, y in ring(64, 1)]
    add("fuel_filler_seam", v, [(i, (i + 1) % 64, (i + 1) % 64 + 64, i + 64) for i in range(64)], "decal", "Body")
    # Tow cover on the nose
    v = [on_front(.322 + y * r, .438 + z * r, -.0008) for r in (.0225, .0240) for y, z in ring(40, 1)]
    add("tow_cover_seam", v, [(i, (i + 1) % 40, (i + 1) % 40 + 40, i + 40) for i in range(40)], "decal", "Body")
    # Wipers
    for i, (x0, y0, x1, y1) in enumerate(((1.475, -.10, 1.640, .54), (1.485, -.52, 1.500, .02))):
        n = 14
        path = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in np.linspace(0, 1, n)]
        tube(f"wiper_{i + 1}", [(x, y, top_z(x, y) + .012 + .010 * math.sin(math.pi * k / (n - 1))) for k, (x, y) in enumerate(path)], .0055, "black_satin", "Body", 8)
        tube(f"wiper_blade_{i + 1}", [(x + .006, y, top_z(x + .006, y) + .004) for x, y in path[2:]], .004, "rubber", "Body", 6)
    engine_cover()


def tail_lamps():
    """Clear reversing lamps below the red band, with ribbed optics and a fine frame."""
    for s, nm in SIDES:
        lay = lambda h: lambda y, z: on_rear(h)(s * y, z)
        mid = [(.334, .7335), (.45, .7335), (.58, .7345), (.670, .7375), (.735, .7430)]
        for tag, w, h, mat in (("frame", .0205, .0008, "lamp_dark"), ("clear", .0155, .0016, "light_clear")):
            solidify(ribbons(f"tail_lamp_{tag}_{nm}", [mid], lay(h), w, mat, "Lights", .03), .0012, 0)
        ribs = []
        for y in np.linspace(.340, .730, 80):
            z = float(np.interp(y, [p[0] for p in mid], [p[1] for p in mid]))
            ribs.append([(y, z - .0066), (y, z + .0066)])
        ribbons(f"tail_lamp_rib_{nm}", ribs, lay(.0026), .0010, "chrome", "Lights", .001)
        ribbons(f"tail_lamp_edge_{nm}", [[(.335, .7415), (.58, .7425), (.70, .7470), (.80, .7600)]], lay(.0012), .0012, "chrome_satin", "Lights", .03)


def lay_at(lay, z0):
    return lambda u, z: lay(u, z0 + z)


def bonnet_crest():
    x0, h = .192, .066
    slope = math.hypot(1, (top_z(x0 + .03, 0) - top_z(x0 - .03, 0)) / .06)
    crest("crest", lambda a, c, hh: on_top(hh)(x0 + c * h / slope, -a * h * .80))


def mirror(s, nm):
    m, n = 28, 40
    c = Vector((1.920, .902, .922))
    sg = lambda q, e: math.copysign(abs(q) ** e, q)

    def shell(name, span, mat, t0=0, t1=1):
        """Strip of the housing between two angles, given for each position along it."""
        rows = []
        for t in t0 + (t1 - t0) * np.linspace(0, 1, m + 1):
            rad = min(1, t / .10) ** .45 * max(0, 1 - t ** 2.7) ** .60  # blunt towards the car, pointed outside
            rows.append([(c.x + min(-.098 * rad * sg(math.cos(a), .80), .040) + .018 * t, s * (c.y - .108 + .222 * t),
                          c.z + .068 * rad * sg(math.sin(a), .88) - .004 + .012 * t) for a in np.linspace(*span(t), n)])
        loft(name, rows, mat, "Body", angle=60)
    edge = math.asin(-.30)
    low = lambda t: math.asin(max(-1, min(-.30, -.30 - .5 * (1 - t / .75))))  # the black wedge tapers outwards
    shell(f"mirror_cap_{nm}", lambda t: (edge, math.pi - edge), "paint")
    shell(f"mirror_wedge_front_{nm}", lambda t: (low(t), edge), "trim")
    shell(f"mirror_wedge_rear_{nm}", lambda t: (math.pi - edge, math.pi - low(t)), "trim")
    shell(f"mirror_base_{nm}", lambda t: (1.46 * math.pi, 2 * math.pi + low(t)), "paint", .10)
    shell(f"mirror_base_end_{nm}", lambda t: (1.46 * math.pi, 2 * math.pi + low(t)), "trim", 0, .10)
    shell(f"mirror_base_rear_{nm}", lambda t: (math.pi - low(t), 1.46 * math.pi), "trim")
    q = []
    for a, b_ in ring(48, 1):
        t = .50 + .43 * sg(a, .72)
        rad = min(1, t / .10) ** .45 * (1 - t ** 2.7) ** .60
        q.append((c.x + .0405 + .018 * t, s * (c.y - .108 + .222 * t), c.z - .004 + .012 * t + .058 * rad * sg(b_, .6)))
    mid = sum((Vector(p) for p in q), Vector()) / 48
    solidify(add(f"mirror_bezel_{nm}", [mid + (Vector(p) - mid) * 1.0 - Vector((.0003, 0, 0)) for p in q], [tuple(range(48))], "trim", "Body"), .004, 0)
    for p in range(48):
        q[p] = mid + (Vector(q[p]) - mid) * .95 + Vector((.0021, 0, 0))
    add(f"mirror_glass_{nm}", q, [tuple(range(48))], "mirror", "Glass")
    rows = []
    for x, y, z, lx, ly in ((1.918, .858, .892, .050, .062), (1.912, .852, .872, .050, .056), (1.900, .838, .850, .046, .044), (1.880, .816, .822, .042, .036), (1.868, .792, .796, .040, .032)):
        rows.append([(x + lx * sg(a, .75), s * (y + ly * sg(b_, .75)), z + .010 * b_) for a, b_ in ring(24, 1)])
    loft(f"mirror_arm_{nm}", rows, "trim", "Body", True, True, 60)


def engine_cover():
    """Smooth dark lid below the window with a cross bar that carries the third brake light."""
    lay = lambda x, y, h=0.: Vector((x, y, top_z(x, y) - .0135 + h))
    ys = np.linspace(-.398, .398, 45)
    e = lambda y: min(1, (.400 - abs(y)) / .05) ** .5
    bar = [[lay(3.548 + a, y, h * (e(y) if h > 0 else 1)) for a, h in ((0, -.003), (.018, .010), (.045, .0185), (.066, .0205), (.074, .0185), (.076, .006), (.078, -.003))] for y in ys]
    loft("engine_bar", bar, "black_satin", "Body", True, True, 35)
    ys = np.linspace(-.205, .205, 31)
    loft("third_brake_light", [[lay(3.6235 + a, y, h) for a, h in ((0, .0165), (.0035, .0160), (.0040, .0080), (0, .0075))] for y in ys], "light_red", "Lights", True, True, 35)
    for i, (y0, y1) in enumerate(((-.385, -.215), (-.200, .200), (.215, .385))):  # panels of the lid
        o = rounded([(3.665, y0), (3.665, y1), (3.990 - .10 * (abs(y1) / .385) ** 2, y1), (3.990 - .10 * (abs(y0) / .385) ** 2, y0)], .025)
        bevel(solidify(patch(f"engine_panel_{i + 1}", o, lambda x, y: lay(x, y, .0040), "black_satin", "Body", .04), .005, 0), .002)


# ---------------------------------------------------------------- wheels
def wheels():
    for nm, x, s, r, w, rim in (("FR", FRONT_AXLE, 1, .350, .275, .269), ("FL", FRONT_AXLE, -1, .350, .275, .269),
                                ("RR", REAR_AXLE, 1, .367, .335, .281), ("RL", REAR_AXLE, -1, .367, .335, .281)):
        h, c = w / 2, Vector((x, s * ((.922 if x < 2 else .938) - w / 2), r))
        root = bpy.data.objects.new(f"wheel_{nm}", None)
        root.location, root.rotation_euler, root.empty_display_size = c, (0, 0, 0 if s > 0 else math.pi), .1
        collection("Wheels").objects.link(root)
        parts, mid = [], (rim + r) / 2
        tyre = [(rim - .004, h - .022), (rim + .008, h - .008), (rim + .014, h - .006), (mid, h), (mid + .012, h - .001), (r - .024, h - .010), (r - .010, h - .022), (r - .003, h - .036), (r, h - .052)]
        for g in (h * .50, h * .17, -h * .17, -h * .50):
            tyre += [(r, g + .0065), (r - .007, g + .005), (r - .007, g - .005), (r, g - .0065)]
        tyre += [(r, -h + .052), (r - .010, -h + .022), (r - .024, -h + .010), (mid, -h), (rim + .008, -h + .008), (rim - .004, -h + .022)]
        parts.append(lathe(f"tyre_{nm}", tyre, "rubber", "Wheels", 160))
        # Shoulder sipes
        v, f = [], []
        for k in range(72):
            t = 2 * math.pi * k / 72
            for sd in (1, -1):
                n0 = len(v)
                for y, rr in ((h * .56, r + .0006), (h - .050, r + .0006), (h - .032, r - .0015), (h - .018, r - .012)):
                    for dt in (-.0045, .0045):
                        a = t + dt + .05 * (y / h)
                        v.append((rr * math.cos(a), sd * y, rr * math.sin(a)))
                f += [(n0 + i, n0 + i + 1, n0 + i + 3, n0 + i + 2) for i in (0, 2, 4)]
        parts.append(add(f"tyre_sipes_{nm}", v, f, "black", "Wheels"))
        # Chequered band on the shoulder
        v, f = [], []
        for k in range(150):
            for j in range(2):
                if (k + j) % 2 == 0 and k % 75 < 34:
                    n0 = len(v)
                    for rr in (r - .034 + j * .006, r - .028 + j * .006):
                        yy = h + .0006 - .010 * max(0, (rr - mid - .012) / (r - .036 - mid)) ** 1.5
                        v += [(rr * math.cos(2 * math.pi * q / 150), yy, rr * math.sin(2 * math.pi * q / 150)) for q in (k, k + 1)]
                    f.append((n0, n0 + 1, n0 + 3, n0 + 2))
        parts.append(add(f"tyre_band_{nm}", v, f, "tyre_text", "Wheels"))
        for k, (word, a0) in enumerate((("MICHELIN", math.pi / 2), ("PILOT SPORT CUP 2", -math.pi / 2), ("MICHELIN", math.pi * 1.02), ("CUP 2 R", 0))):
            lay = lambda u, q, a0=a0: ((rim + .016 + q) * math.cos(a0 - u / mid), h + .0006 - .10 * max(0, abs(q - .008) - .012), (rim + .016 + q) * math.sin(a0 - u / mid))
            # Seen from outside (+y looking in) x runs to the left, so mirror the run
            parts.append(lettering(f"tyre_text_{nm}{k + 1}", word, lambda u, q, lay=lay: lay(-u, q), .015, .013, .0028, "tyre_text", "Wheels", .55))
        lip = h - .014
        parts.append(lathe(f"rim_{nm}", [(rim + .003, lip), (rim + .004, lip - .010), (rim - .012, lip - .024), (rim - .017, lip - .08), (rim - .022, -lip + .03), (rim + .004, -lip), (rim - .010, -lip),
                                         (rim - .034, -lip + .03), (rim - .029, lip - .085), (rim - .022, lip - .028), (rim - .009, lip - .008), (rim - .006, lip)], "wheel", "Wheels", 160))
        dish = .034 if x < 2 else .066
        parts += spokes(nm, rim, lip, dish)
        y0 = lip - dish
        parts.append(lathe(f"hub_{nm}", [(.044, y0 + .001), (.052, y0 + .005), (.059, y0 + .003), (.064, y0 - .004), (.064, y0 - .040), (.044, y0 - .040)], "wheel", "Wheels", 96))
        # Centre lock: a wide splined nut with a flat cap
        k, v = 80, []
        prof = ((.050, -.030), (.050, .004), (.047, .009), (.037, .010), (.034, .006), (.031, .006), (.030, .009), (.0005, .009))
        for rr, y in prof:
            v += [((rr - (.0035 if j % 4 > 1 and rr > .04 else 0)) * math.cos(2 * math.pi * j / k), y0 + y, (rr - (.0035 if j % 4 > 1 and rr > .04 else 0)) * math.sin(2 * math.pi * j / k)) for j in range(k)]
        parts.append(add(f"centre_lock_{nm}", v, [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(len(prof) - 1) for j in range(k)], "trim", "Wheels", 25))
        parts.append(logo(f"centre_lock_text_{nm}", lambda u, z, h: (.0198 - u, y0 + .0092 + h, z - .0045), .0090, .0092, "chrome", "Wheels"))
        disc = .204 if x < 2 else .195
        parts.append(lathe(f"brake_disc_{nm}", [(.105, .050), (disc, .050), (disc, .034), (.105, .034)], "disc", "Wheels", 128))
        parts.append(lathe(f"brake_disc_inner_{nm}", [(.105, .030), (disc, .030), (disc, .014), (.105, .014)], "disc", "Wheels", 128))
        parts.append(lathe(f"brake_bell_{nm}", [(.055, .062), (.098, .058), (.108, .050), (.108, .044), (.055, .044)], "black_satin", "Wheels", 64))
        v, f = [], []
        for k in range(30):
            for j in range(5):
                rr, a = .118 + (disc - .128) * j / 4, 2 * math.pi * (k + j * .32) / 30
                n0 = len(v)
                v += [(rr * math.cos(a) + p * .0028, .0504, rr * math.sin(a) + q * .0028) for p, q in ring(8, 1)]
                f.append(tuple(range(n0, n0 + 8)))
        parts.append(add(f"brake_disc_holes_{nm}", v, f, "black", "Wheels"))
        for o in parts:
            o.parent = root
        caliper(nm, x, s, c, disc)
        ra, v = (.374 if x < 2 else .392), []
        for t in np.linspace(-.35, math.pi + .35, 48):
            a, z = x + ra * math.cos(t), r + .007 + ra * math.sin(t)
            v += [(a, s * y, z) for y in (.52, side_y(a, max(.2, z)) - .012)]
        add(f"wheel_housing_{nm}", v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(47)] + [tuple(range(0, 96, 2))], "black", "Body", 60)


def spokes(nm, rim, lip, dish):
    """Forged star: five arms, each forking into two blades that reach the rim edge."""
    R = rim - .007
    c18, s18 = math.cos(math.radians(18)), math.sin(math.radians(18))

    def star(g, tip):
        """g widens every edge, for the lower step of the blades."""
        pts, rad = [], []
        for k in range(5):
            q = Matrix.Rotation(math.pi / 2 + 2 * math.pi * k / 5, 2)
            half = [((.44 - g * 8) * R, 0, .010)] + [(tip * R * c18 + a, tip * R * s18 + b_, 0) for a, b_ in ((.0025, -.0060 - g), (-.0018, .0060 + g))] + [(.118, .0285 + g, .06), ((.068 + g) * math.cos(math.radians(36)), (.068 + g) * math.sin(math.radians(36)), .022)]
            seq = [(x, -y, c) for x, y, c in reversed(half[1:4])] + half
            for x, y, c in seq:
                p = q @ Vector((x, y))
                pts.append(tuple(p))
                rad.append(c)
        return rounded(pts, rad, 7)

    def face(p):
        return lip - .001 - dish * (1 - min(1, p / R) ** 1.9)
    out = []
    for part, g, tip, drop, thick in (("spokes", 0, 1, 0, .024), ("spokes_lower", .0055, .955, .016, .026)):
        o = patch(f"{part}_{nm}", star(g, tip), lambda a, c: (a, face(math.hypot(a, c)) - drop, c), "wheel", "Wheels", .014)
        flip_out(o, 1)
        m = o.modifiers.new("Solidify", "SOLIDIFY")
        m.thickness, m.offset = thick, -1
        out.append(bevel(o, .0028, 3))
    return out


def caliper(nm, x, s, c, disc):
    sgn, v, arc = (1 if x < 2 else -1), [], np.linspace(-.62, .62, 22)
    for t in arc:
        q = Vector((sgn * math.cos(t), 0, math.sin(t)))
        e = 1 - .35 * abs(t / .62) ** 4
        for rad, y in ((disc - .066 * e, .066), (disc - .004, .070), (disc + .018, .060), (disc + .021, .030), (disc + .018, -.012), (disc - .004, -.024), (disc - .066 * e, -.020)):
            p = q * rad
            v.append(c + Vector((p.x, s * y, p.z)))
    k = 7
    f = [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(21) for j in range(k)] + [tuple(range(k)), tuple(range(21 * k, 22 * k))]
    bevel(add(f"brake_caliper_{nm}", v, f, "caliper", "Wheels", origin=c), .004)

    def lay(u, z):
        # Centred on the calliper face, reading along the arc
        a, rr = u / (disc - .030) * -s * sgn, disc - .040 + z * (1 if True else 1)
        return c + Vector((sgn * math.cos(a) * rr, s * .0708, math.sin(a) * rr * 1.0))
    lettering(f"brake_caliper_text_{nm}", "PORSCHE", lay, .013, .013, .0024, "plate", "Wheels", .5)


# ---------------------------------------------------------------- finish
def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    body()
    aero()
    trimmings()
    wheels()
    interior()
    coordinates()
    uv_box(bpy.data.objects["grille_mesh"], .0085, 1.732)
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.materials.remove(MATS["cut"])
    studio.setup(1300, 740, 64)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("STATS objects", len(bpy.data.objects), "triangles", tris, "EMPTY", [o.name for o in bpy.data.objects if o.type == "MESH" and not len(o.data.polygons)])
    if len(args) > 1:
        studio.render(args[1], (args[2] if len(args) > 2 else ",".join(studio.VIEWS)).split(","))
        studio.aim(*studio.VIEWS["front34"])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]))


main()
