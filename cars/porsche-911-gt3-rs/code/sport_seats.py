"""The other front seats of the GT3 RS: Sports Seats Plus, with a one-piece padded back, tall bolsters and a cushion of their own.

They are not in gt3rs.blend. `build()` adds them to the open file, in the place of the bucket seats: the configurator hides one pair or the other."""
import math

import bpy
import numpy as np
from mathutils import Vector

import kit
from kit import *  # noqa: F403
from seats import COL, Y, stitches

at_ = lambda t: lambda z: float(np.interp(z, [p[0] for p in t], [p[1] for p in t]))


def smooth_table(rows, n=90):
    """A table of points drawn as one soft line."""
    c = curve([Vector((a, b, 0)) for a, b in rows], max(2, n // len(rows)))
    return at_(sorted((p.x, p.y) for p in c))


# Back, by height z: front of the padding x, half width, half width of the middle panel, how far the bolsters come forward
LOW, INSERT, TOP = .350, .835, 1.158
lean = smooth_table([(.33, 2.500), (.45, 2.548), (.57, 2.596), (.67, 2.636), (.785, 2.680), (.905, 2.722), (.995, 2.752), (1.08, 2.778), (1.17, 2.802)])
side = smooth_table([(.33, .196), (.40, .232), (.50, .256), (.62, .268), (.71, .266), (.775, .250), (.83, .218), (.875, .184), (.92, .160), (.97, .149), (1.03, .146), (1.08, .141), (1.115, .128), (1.140, .104), (1.153, .074), (1.160, .040)])
middle = smooth_table([(.33, .112), (.50, .122), (.65, .134), (.78, .142), (.87, .118), (.95, .100), (1.05, .098), (1.16, .060)])
deep = smooth_table([(.33, .050), (.42, .082), (.55, .108), (.66, .106), (.75, .080), (.83, .046), (.90, .024), (1.0, .010), (1.16, .004)])
PLEATS = np.linspace(.440, .765, 7)
g = lambda d, w: math.exp(-(d / w) ** 2)
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0.), 1.))


def across(q, inner, outer):
    """q from 0 to 1 over half the seat: the middle panel up to .5, then the bolster."""
    a = abs(q)
    return math.copysign(inner * a / .5 if a <= .5 else inner + (outer - inner) * (1 - (1 - (a - .5) / .5) ** 1.35), q)


def pad(q, z):
    """Height of the padding in front of the middle line of the back."""
    a = abs(q)
    t = max(0., (a - .5) / .5)
    h = deep(z) * math.sin(math.pi / 2 * min(1, t / .66)) ** 1.5
    h -= (.024 + .26 * deep(z)) * max(0, (t - .70) / .30) ** 2.4  # rolls over the outer edge
    if a < .5 and z < INSERT:
        h += .007 * (1 - (a / .5) ** 2) - sum(.0046 * g(z - p, .0052) for p in PLEATS)
    head = ease((z - .900) / .050) * ease((TOP - z) / .040 + .15)
    h += .030 * head * (1 - .55 * min(1, a) ** 3)  # the head part stands forward
    h -= .012 * g(z - .888, .020) * (1 - .5 * t)
    h -= .0062 * g(a - .5, .016) * (1 if z < INSERT + .01 else ease((TOP - .06 - z) / .05))
    if a <= .52:
        h -= .0062 * g(z - INSERT, .0050)
    h -= .0048 * g(t - .50, .030) * min(1, deep(z) / .05)
    return h - .030 * max(0, (z - TOP + .035) / .035) ** 2


def back(q, z, h=0.):
    t = Vector((lean(z + .01) - lean(z - .01), 0, .02)).normalized()
    return Vector((lean(z), Y + across(q, middle(z), side(z)), z)) + Vector((-t.z, 0, t.x)) * (pad(q, z) + h)


# Cushion, by x: height, half width
FRONT, REAR = 2.012, 2.520
rise = smooth_table([(2.012, .318), (2.022, .356), (2.045, .384), (2.085, .397), (2.150, .397), (2.260, .378), (2.380, .356), (2.520, .342)])
broad = smooth_table([(2.012, .176), (2.030, .206), (2.060, .228), (2.120, .246), (2.240, .260), (2.380, .262), (2.520, .238)])
tall = smooth_table([(2.012, .000), (2.060, .010), (2.140, .038), (2.260, .062), (2.400, .066), (2.520, .040)])
CROSS = [2.142, *np.linspace(2.215, 2.440, 5)]


def seat(q, x, h=0.):
    a = abs(q)
    t = max(0., (a - .5) / .5)
    z = rise(x) + tall(x) * math.sin(math.pi / 2 * min(1, t / .66)) ** 1.5 - .034 * max(0, (t - .74) / .26) ** 2.2
    z -= .0062 * g(a - .5, .016) * ease((x - 2.050) / .04) + (.0075 * g(x - CROSS[0], .0058) if a < .80 else .0075 * g(x - CROSS[0], .0058) * (1 - (a - .8) / .2))
    if a < .5:
        z += .006 * (1 - (a / .5) ** 2) - sum(.0044 * g(x - c, .0052) for c in CROSS[1:])
    return Vector((x, Y + across(q, .138, broad(x)), z + h))


QS = np.unique(np.round(np.concatenate([np.linspace(0, .44, 12), np.linspace(.44, .56, 13), np.linspace(.56, .94, 22), np.linspace(.94, 1, 8)]), 5))


def cover(name, at, us, q0, q1, mat, size):
    """One panel of the upholstery, from q0 to q1 across and along us."""
    qs = [q for q in np.unique(np.concatenate([-QS, QS])) if q0 - 1e-6 <= q <= q1 + 1e-6]
    n = len(qs)
    v = [at(q, u) for u in us for q in qs]
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(us) - 1) for j in range(n - 1)]
    o = add(name, v, f, mat, COL, 80)
    uv_box(o, size)
    return o


def one():
    zs = np.unique(np.round(np.concatenate([np.linspace(LOW, TOP - .03, 170), np.linspace(TOP - .03, TOP, 16), np.linspace(INSERT - .015, INSERT + .015, 13)]), 5))
    low, high = zs[zs <= INSERT + 1e-6], zs[zs >= INSERT - 1e-6]
    cover("sport_back_insert", back, low, -.5, .5, "alcantara", .25)
    cover("sport_back_top", back, high, -.5, .5, "leather", .11)
    cover("sport_back_bolster_A", back, zs, -1, -.5, "leather", .11)
    cover("sport_back_bolster_B", back, zs, .5, 1, "leather", .11)
    # Hard shell behind it, from edge to edge
    rows = []
    for z in zs[::3].tolist() + [TOP]:
        a, b = back(-1, z), back(1, z)
        w, o = side(z), Vector((lean(z), Y, z))
        end = max(.12, 1 - max(0, (z - TOP + .10) / .10) ** 3)
        t = float(np.interp(z, (.33, .55, .80, .92, 1.16), (.085, .105, .080, .066, .050))) * end
        rows.append([a] + [Vector((o.x + .022 + t * (1 - abs(k) ** 3.2) ** .6 - .006 * (1 - abs(k)), Y + k * w * 1.004, z - .010 * end * (1 - abs(k)))) for k in np.linspace(-.995, .995, 33)] + [b])
    loft("sport_back_shell", rows, "soft_black", COL, angle=60)
    loft("sport_back_crown", [[back(q, TOP) for q in np.linspace(-1, 1, 34)], [p for p in rows[-1][:34]]], "leather", COL, angle=80)
    xs = np.unique(np.round(np.concatenate([np.linspace(FRONT, 2.06, 22), np.linspace(2.06, REAR, 120), np.linspace(CROSS[0] - .012, CROSS[0] + .012, 11)]), 5))
    nose, rest = xs[xs <= CROSS[0] + 1e-6], xs[xs >= CROSS[0] - 1e-6]
    cover("sport_cushion_nose", seat, nose, -.5, .5, "leather", .11)
    cover("sport_cushion_insert", seat, rest, -.5, .5, "alcantara", .25)
    cover("sport_cushion_bolster_A", seat, xs, -1, -.5, "leather", .11)
    cover("sport_cushion_bolster_B", seat, xs, .5, 1, "leather", .11)
    # Leather skirt all round the cushion, down to the frame
    rim = [seat(-1, x) for x in xs[::-1]] + [seat(q, FRONT) for q in np.linspace(-1, 1, 40)] + [seat(1, x) for x in xs]
    c = Vector((2.27, Y, 0))
    skirt = lambda k, z: [Vector((c.x + (p.x - c.x) * k, c.y + (p.y - c.y) * k, z if z else p.z)) for p in rim]
    loft("sport_cushion_skirt", [rim, [p + Vector((0, 0, -.010)) + (p - Vector((c.x, c.y, p.z))).normalized() * .003 for p in rim], skirt(1.0, .292), skirt(.985, .280), skirt(.93, .276)], "leather", COL, angle=70)
    for sd, tag in ((-1, "A"), (1, "B")):
        # Seams: beside the middle, over the bolster, round the head
        for k, q in ((0, .535), (1, .735), (2, .765)):
            stitches(f"sport_stitch_back_{tag}{k}", [back(sd * q, z, .0005) for z in np.linspace(LOW + .03, .80 if k else INSERT - .01, 120)], .0017)
            stitches(f"sport_stitch_cushion_{tag}{k}", [seat(sd * q, x, .0005) for x in np.linspace(CROSS[0] + .012 if k == 0 else 2.09, REAR - .03, 90)], .0017)
        out = [(2.075, .222), (2.520, .222), (2.545, .285), (2.500, .345), (2.420, .330), (2.120, .312), (2.075, .290)]
        slab(f"sport_side_{tag}", rounded(out, [.02, .02, .03, .04, .06, .04, .03], 6), "y", *sorted((Y + sd * .226, Y + sd * .252)), "soft_black", COL, .006)
        slab(f"sport_hinge_{tag}", rounded([(2.440, .290), (2.545, .290), (2.590, .420), (2.560, .475), (2.505, .440)], .028, 6), "y", *sorted((Y + sd * .212, Y + sd * .240)), "soft_black", COL, .006)
        slab(f"sport_rail_{tag}", [(2.06, .222), (2.06, .244), (2.62, .244), (2.62, .222)], "y", Y + sd * .19 - .016, Y + sd * .19 + .016, "trim", COL, .003)
        slab(f"sport_frame_{tag}", [(2.09, .240), (2.56, .240), (2.56, .310), (2.09, .300)], "y", Y + sd * .200 - .008, Y + sd * .200 + .008, "black_satin", COL, .002)
        for k, (a, b) in enumerate(((2.165, 2.250), (2.285, 2.312))):  # keys that move the seat
            slab(f"sport_key_{tag}{k}", rounded([(a, .262), (b, .262), (b, .280), (a, .280)], .006, 5), "y", *sorted((Y + sd * .250, Y + sd * .262)), "chrome_satin", COL, .003)
    for e in (-.0045, .0045):
        stitches(f"sport_stitch_yoke{e:+.4f}", [back(q, INSERT + .010 + e, .0005) for q in np.linspace(-.46, .46, 50)], .0017)

    lay = lambda u, v, h: back((.053 - u) / middle(1.030 + v) * .5, 1.030 + v, h + .0005)
    embroidery("sport_logo", lay, .1060, "thread", COL)


def build():
    """Both seats, in the open file. Returns the new objects."""
    kit.MATS.update({m.name: m for m in bpy.data.materials})
    old = set(bpy.data.objects)
    one()
    first = [o for o in bpy.data.objects if o not in old]
    for o in first:
        c = o.copy()
        c.location.y -= 2 * Y
        o.name, c.name = (o.name + t for t in ("_R", "_L"))
        collection(COL).objects.link(c)
    return [o for o in bpy.data.objects if o not in old]

