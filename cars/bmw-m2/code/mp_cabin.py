"""Cabin parts of the M Performance range on the cabin of the M2: Pro steering wheel, matt carbon trim, Alcantara armrest and
knee pads, carbon backs of the front seats, tread plates and mats. Read in photographs P90484597 to 604 of BMW's album."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import interior
import lining
from badges import performance
from cs_body import recolour, remove
from cs_cabin import drape
from fit import *  # noqa: F403
from kit import *  # noqa: F403
from mp_body import carbon, paint_faces


def tree(*names):
    v, f = [], []
    for n in names:
        o = bpy.data.objects[n]
        k = len(v)
        v += [p.co + o.location for p in o.data.vertices]
        f += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)


def name_plate(name, lay, h, wide=8.9):
    """Slim brushed plate with the lettering. lay(u, v, h)."""
    plaque(f"{name}_plate", rounded([(-wide * h, -h * .85), (wide * h, -h * .85), (wide * h, h * .85), (-wide * h, h * .85)], h * .3, 4), [], lay, .0010, "tag_silver", COL, .004)
    performance(name, lambda u, v: lay(u, v, .0012), h, "black", COL)


# ---------------------------------------------------------------- steering wheel
def steering():
    """Leather above and below, Alcantara where the hands are, carbon pods and a carbon spoke with the name."""
    W = interior.W
    o3 = W(0, 0, 0)
    u, v = W(1, 0, 0) - o3, W(0, 1, 0) - o3
    turn = lambda p: abs(math.degrees(math.atan2((p - o3).dot(u), (p - o3).dot(v))))
    paint_faces(bpy.data.objects["steering_wheel_rim"], "alcantara", lambda p: 53 < turn(p) < 127)
    recolour("steering_wheel_mark", "leather_light")
    for p in ("trim_wheel_pod", "wheel_pod_R", "wheel_pod_L", "shift_paddle_R", "shift_paddle_L"):
        recolour(p, "carbon", True)
    recolour("shift_paddle_text", "red")
    recolour("trim_wheel_leg", "alcantara")
    recolour("wheel_spoke_web", "alcantara")
    for p in ("wheel_badge_plate", "wheel_badge_stripe", "wheel_badge_m"):
        remove(p)
    lay = lambda a, b, h=0.: W(a, b, h - .0005 - .0030 * ease((-.085 - b) / .05))
    leg = resample(rounded([(-.0185, -.0700), (-.0125, -.1530), (.0125, -.1530), (.0185, -.0700)], .003, 4), .004)
    web = [(-.044, -.058), (-.0200, -.1535), (.0200, -.1535), (.044, -.058)]
    raised("wheel_spoke_pad", resample(rounded(web, .004, 4), .005), -.014, .0010, "alcantara", .002, lay)
    carbon(loft("trim_wheel_spoke_edge", [[lay(*p, h) for p in outset(leg, g)] for g, h in ((0, 0), (0, .0030), (-.0010, .0040))], "carbon", COL, True, angle=60))
    carbon(sheet("trim_wheel_spoke", outset(leg, -.0010), [], lambda a, b: lay(a, b, .0040), "carbon", COL, .004))
    name_plate("wheel_name_plate", lambda a, b, h: lay(-b, -.1170 + a, h + .0040), .0034)


# ---------------------------------------------------------------- dashboard and console
def trims():
    for n in ("trim_dash",):
        recolour(n, "carbon_matt")
        drape(n, lambda p: (p.y, p.z - p.x))
    recolour("trim_dash_line", "chrome_satin")
    for n in ("trim_console", "console_shutter", "console_deck"):
        for o in [o.name for o in bpy.data.objects if o.name.startswith(n) and not o.name.endswith(("line",)) and o.name != "console_shutter_edge"]:
            recolour(o, "carbon_matt")
            drape(o, lambda p: (p.y, p.x - p.z))
    hit = tree("trim_dash")
    y0 = .520
    zs = [z for z in np.linspace(.70, .90, 201) if (q := hit.ray_cast(Vector((2.4, y0, z)), Vector((-1, 0, 0)))[0]) and q.x > 1.5]
    if zs:
        z0 = (min(zs) + max(zs)) / 2 + .002

        def at(u, v, h=0.):
            q, n, *_ = hit.ray_cast(Vector((2.4, y0 + u, z0 + v)), Vector((-1, 0, 0)))
            n = n if n.x > 0 else -n
            return q + n * (h + .0003)
        name_plate("dash_name", at, .0066)
    else:
        print("BADTRIM no dash trim at the passenger side")
    # Alcantara pads for the knees, under the rails
    line = [(1.7450, .6880), (1.8600, .7000), (1.9280, .6780), (2.0150, .6340), (2.1000, .6080), (2.0300, .5800), (1.8900, .5520), (1.7700, .5500)]
    for s, nm in SIDES:
        side = tree(f"console_side_{nm}")

        def lay(x, z, h, s=s, side=side):
            q = side.ray_cast(Vector((x, s * .4, z)), Vector((0, -s, 0)))[0] or side.find_nearest(Vector((x, s * .13, z)))[0]
            return q + Vector((0, s * h, 0))
        q = resample(rounded(line, [.02, .02, .03, .05, .012, .05, .04, .03], 6), .008)
        q = [p for p in q if p[1] < interior.cz(p[0]) - .014 + .102 * ease((1.985 - p[0]) / .13)]
        q = q if s > 0 else q[::-1]
        loft(f"knee_pad_edge_{nm}", [[lay(*p, h) for p in outset(q, g)] for g, h in ((0, -.001), (0, .0030), (-.0020, .0058), (-.0060, .0072))], "alcantara", COL, True, angle=70)
        sheet(f"knee_pad_{nm}", outset(q, -.0060), [], lambda x, z: lay(x, z, .0072), "alcantara", COL, .010)


def armrest():
    """One Alcantara lid with three slanted bands in shades of grey, the lettering and a seam in red and blue."""
    x0, x1 = 2.296, 2.640
    crown = lambda x: .6735 - .010 * ease((x - 2.45) / .2)

    def section(x, g):
        z1 = crown(x) - g
        half = [(.050, z1 + .0010), (.082, z1), (.0950, z1 - .0040), (.1015, z1 - .0130), (.1030, z1 - .026), (.1020, .6300)]
        half = [(a - (g if a > .09 else 0), z) for a, z in half]
        return curve([Vector((x, a, z)) for a, z in [(-a, z) for a, z in half[::-1]] + [(0, z1 + .0014)] + half], 5)
    rows = [section(x, g) for x, g in [(x0, .016), (x0 + .002, .009), (x0 + .006, .004), (x0 + .013, .001)] + [(x, 0) for x in np.linspace(x0 + .02, x1 - .02, 12)] + [(x1 - .012, .001), (x1 - .005, .004), (x1, .012)]]
    loft("armrest_lid", rows, "alcantara", COL, True, True, 80)
    lid = tree("armrest_lid")
    at = lambda x, y, h=0.: lid.ray_cast(Vector((x, y, .9)), Vector((0, 0, -1)))[0] + Vector((0, 0, h))
    for i, (a, b, m) in enumerate(((2.3140, 2.3800, "alcantara_grey"), (2.3800, 2.4300, "alcantara_dim"), (2.4300, 2.4900, "alcantara_light"))):
        lean = lambda x, y: x + .20 * y * (x > 2.32)
        sheet(f"armrest_band{i + 1}", [(lean(a, -.0830), -.0830), (lean(b, -.0830), -.0830), (lean(b, .0830), .0830), (lean(a, .0830), .0830)], [], lambda x, y: at(x, y, .0004), m, COL, .008)
    for s, nm in SIDES:
        for k, (y, m) in enumerate(((.0845, "m_red"), (.0905, "leather_light"))):
            stitch(f"armrest_stitch_{nm}{k}", [at(x, s * y, .0004) for x in np.linspace(x0 + .012, x1 - .012, 90)], .0044, .0022, .00055, m)
        loft(f"armrest_box_{nm}", [[Vector((x, s * y, z)) for y, z in ((.0, .6290), (.1040, .6290), (.1130, .6200), (.1210, .6080), (.1260, .585))] for x in np.linspace(2.286, 2.644, 12)], "soft_plastic", COL)
    performance("armrest_name", lambda u, v: at(2.5600 + u, -.0690 + v, .0006), .0068, "badge_white", COL)
    loft("armrest_box_front", [[Vector((x, y, z)) for x, z in ((2.2860, .600), (2.2880, .6290), (2.300, .6310))] for y in np.linspace(-.112, .112, 8)], "soft_plastic", COL, angle=30)
    interior.console_end()


# ---------------------------------------------------------------- backs of the front seats
BACK = [(1.206, .066), (1.196, .090), (1.165, .108), (1.070, .132), (.985, .152), (.945, .160), (.928, .150), (.915, .112), (.895, .096), (.820, .086), (.760, .078), (.742, .066)]  # z, half width


def seat_backs():
    """High-gloss carbon behind the head, tapering into the middle of the back; the rest of the back in Alcantara."""
    for tag in [o.name[len("seat_back_shell_"):] for o in bpy.data.objects if o.name.startswith("seat_back_shell_") and "rear" not in o.name]:
        recolour(f"seat_back_shell_{tag}", "alcantara")
        hit = tree(f"seat_back_shell_{tag}", f"seat_head_{tag}", f"seat_back_cover_{tag}")
        y0 = sum(v.co.y for v in bpy.data.objects[f"seat_head_{tag}"].data.vertices) / len(bpy.data.objects[f"seat_head_{tag}"].data.vertices)
        zs, ys = np.arange(.700, 1.230, .010), np.arange(-.200, .2001, .010)
        X = np.full((len(zs), len(ys)), np.nan)
        for i, z in enumerate(zs):
            for j, y in enumerate(ys):
                q = hit.ray_cast(Vector((3.3, y0 + y, z)), Vector((-1, 0, 0)))[0]
                X[i, j] = q.x if q and q.x > 2.45 else np.nan
        mid = np.array([np.nanmax(r) if np.isfinite(r).any() else np.nan for r in X])
        mid = np.interp(zs, zs[np.isfinite(mid)], mid[np.isfinite(mid)])
        # A smooth shell over the highest points, rounded towards its sides
        env = np.array([max(mid[max(0, i - 3):i + 4]) for i in range(len(mid))])
        pad = np.pad(env, 8, mode="edge")
        k = np.exp(-(np.arange(-8, 9) / 4.) ** 2)
        env = np.convolve(pad, k / k.sum(), "valid")
        env = np.maximum(env, mid)
        lay = lambda y, z, h=0.: Vector((float(np.interp(z, zs, env)) + .0040 + h - .9 * y * y - 14 * max(0, abs(y) - .085) ** 3, y0 + y, z))
        half = rounded([(0, BACK[0][0])] + [(w, z) for z, w in BACK] + [(0, BACK[-1][0])], [0, .012, .02, .05, .1, .05, .010, .008, .02, .03, .05, .02, .010, 0], 6)
        q = resample(half + [(-y, z) for y, z in half[::-1] if y > 1e-6], .006)
        q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
        carbon(sheet(f"seat_back_panel_{tag}", outset(q, -.0030), [], lambda y, z: lay(y, z), "carbon", COL, .008))
        drape(f"seat_back_panel_{tag}", lambda p: (p.y, p.z))
        carbon(loft(f"seat_back_panel_edge_{tag}", [[lay(*p, h) for p in outset(q, g)] for g, h in ((-.0030, 0), (-.0010, -.0010), (0, -.0036), (-.0010, -.0400))], "carbon", COL, True, angle=60))
        name_plate(f"seat_back_name_{tag}", lambda u, v, h: lay(u, .9050 + v, h), .0050)
        shell_ = tree(f"seat_back_shell_{tag}")
        for s in (-1, 1):  # white seam down each side
            line = []
            for z in np.linspace(.925, .52, 80):
                w = float(np.interp(z, (.52, .70, .85, .925), (.176, .196, .182, .158)))
                p = shell_.ray_cast(Vector((3.3, y0 + s * w, z)), Vector((-1, 0, 0)))[0]
                if p and p.x > 2.3:
                    line.append(p + Vector((.0005, 0, 0)))
            stitch(f"seat_back_seam_{tag}{s}", line, .0060, .0030, .0007, "mark")


# ---------------------------------------------------------------- sills and mats
def sills(standard):
    standard()
    remove("sill_plate")
    remove("sill_badge")
    for s, nm in SIDES:
        read = lambda u, v, h=0., s=s: Vector((2.180 - s * u, s * .772 - s * v, .3050 - .10 * abs(v) + h))
        carbon(plaque(f"sill_plate_{nm}", rounded([(-.320, -.0170), (.320, -.0170), (.320, .0170), (-.320, .0170)], .003, 5), [], read, .0020, "carbon", COL, .02))
        performance(f"sill_badge_{nm}", lambda u, v: read(u, v, .0024), .0165, "badge_white", COL)


def mats():
    for s, nm in SIDES:
        top = tree(f"mat_{nm}", f"mat_edge_{nm}")
        on = lambda x, y, h: top.ray_cast(Vector((x, s * y, 1)), Vector((0, 0, -1)))[0] + Vector((0, 0, h))
        for i, m in enumerate(("m_light", "m_blue", "m_red")):  # tag in the piping beside the tunnel
            slab_ = [(1.760 + .016 * i, .1535), (1.776 + .016 * i, .1535), (1.776 + .016 * i, .1640), (1.760 + .016 * i, .1640)]
            sheet(f"mat_tag_{nm}{i + 1}", slab_, [], lambda x, y: on(x, y, .0010), m, COL, .005)
        read = lambda u, v, h=0., s=s: on(1.900 - s * u, .6130 - v, h)
        plaque(f"mat_pad_{nm}", rounded([(-.105, .0200), (-.092, -.0150), (.092, -.0150), (.105, .0200)], .005, 5), [], read, .0024, "rubber", COL, .01)
        performance(f"mat_name_{nm}", lambda u, v: read(u, v + .002, .0028), .0098, "badge_white", COL)


def install():
    """Called before the cabin is built."""
    interior.armrest = armrest
    keep = lining.sills
    lining.sills = lambda: sills(keep)


def finish():
    steering()
    trims()
    seat_backs()
    mats()
