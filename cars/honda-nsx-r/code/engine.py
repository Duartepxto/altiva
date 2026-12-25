"""What shows through the rear glass: a black engine bay, the red covers of the C32B and the mesh lid above them."""
import math

import numpy as np
from mathutils import Vector

from kit import *  # noqa: F403


def rounded_box(name, c, size, r, mat, tilt=0., bev=.004):
    """Box with rounded corners seen from above, turned around the car's cross axis."""
    poly = rounded([(-size[0] / 2, -size[1] / 2), (size[0] / 2, -size[1] / 2), (size[0] / 2, size[1] / 2), (-size[0] / 2, size[1] / 2)], r, 6)
    at = lambda x, y, z: Vector(c) + Vector((x * math.cos(tilt) - z * math.sin(tilt), y, x * math.sin(tilt) + z * math.cos(tilt)))
    k = len(poly)
    rows = [[at(x, y, z) for x, y in outset(poly, g)] for g, z in ((0, -size[2] / 2), (0, size[2] / 2 - bev), (-bev * .35, size[2] / 2 - bev * .35), (-bev, size[2] / 2))]
    v = [p for r_ in rows for p in r_]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(3) for j in range(k)] + [tuple(range(k)), tuple(range(3 * k, 4 * k))]
    add(name, v, f, mat, "Engine", 40)
    return at


def engine():
    # Bay: closed box below the glass and the vent
    x0, x1, w = 2.775, 3.560, .660
    rim = rounded([(x0, -w), (x1, -w * .80), (x1, w * .80), (x0, w)], .06, 6)
    deep = lambda x, y: top_z(x, y) - .030
    rows = [[Vector((x, y, deep(x, y))) for x, y in resample(rim, .03)], [Vector((x, y, .50)) for x, y in resample(rim, .03)], [Vector((3.15 + (x - 3.15) * .9, y * .9, .42)) for x, y in resample(rim, .03)]]
    loft("engine_bay", rows, "black", "Engine", True, angle=60)  # open at the top
    c = sum(rows[2], Vector()) / len(rows[2])
    add("engine_bay_floor", rows[2] + [c], [(i, (i + 1) % len(rows[2]), len(rows[2])) for i in range(len(rows[2]))], "black", "Engine")
    z = .700
    # Red intake plenum with raised ribs and lettering that reads from behind the car
    at = rounded_box("intake_cover", (3.190, .045, z + .035), (.250, .330, .080), .030, "engine_red", .10, .012)
    for i, y in enumerate((-.110, .110)):
        rounded_box(f"intake_rib{i + 1}", tuple(at(0, y, .042)), (.215, .012, .008), .004, "engine_red", .10, .003)
    lay = lambda u, v: at(v * -1, u * -1 * -1, .0408)
    lay = lambda u, v: at(-v, u, .0408)
    text("engine_name", "HONDA", lambda u, v: lay(u, v + .030), .034, "engine_text", "Engine")
    text("engine_type", "DOHC VTEC", lambda u, v: lay(u, v - .050), .017, "engine_text", "Engine")
    for i, y in enumerate((-.085, 0, .085)):  # runners
        for sd, nm in ((1, "rear"), (-1, "front")):
            path = [at(sd * .110, y, .010), at(sd * .165, y, -.005), at(sd * .200, y, -.060)]
            tube(f"intake_runner_{nm}{i + 1}", curve(path, 5), .032, "engine_red", "Engine", 20)
    for nm, x, tilt in (("rear", 3.400, -.55), ("front", 2.965, .55)):  # valve covers and their black coil covers
        rounded_box(f"valve_cover_{nm}", (x, .02, z - .045), (.150, .440, .090), .025, "engine_red", tilt, .010)
        c = rounded_box(f"coil_cover_{nm}", (x - .055 * (1 if nm == "rear" else -1), .02, z + .012), (.070, .410, .022), .008, "engine_black", tilt, .003)
        for j, y in enumerate(np.linspace(-.17, .17, 12)):
            rounded_box(f"coil_slot_{nm}{j + 1}", tuple(c(0, float(y), .0112)), (.040, .008, .001), .003, "black", tilt, .0003)
    revolve("oil_cap", (2.965, .205, z + .005), (.35, 0, 1), [(.032, -.01), (.032, .014), (.027, .018), (.0001, .018)], "engine_black", "Engine", 32)
    # Alternator on the right, air box and hoses on the left
    revolve("alternator", (3.200, .300, z - .010), (0, 1, 0), [(.030, -.002), (.062, .002), (.066, .014), (.066, .060), (.058, .074), (.030, .078), (.030, .100), (.0001, .100)], "cast", "Engine", 48)
    for j in range(18):
        a = 2 * math.pi * j / 18
        rounded_box(f"alternator_slot{j + 1}", (3.200 + .0655 * math.cos(a), .337, z - .010 + .0655 * math.sin(a)), (.004, .034, .012), .001, "black", 0., .0004)
    box_ = rounded_box("air_box", (3.170, -.440, z - .010), (.300, .260, .110), .030, "engine_black", .06, .010)
    for j, y in enumerate(np.linspace(-.105, .105, 14)):
        rounded_box(f"air_box_rib{j + 1}", tuple(box_(0, float(y), .056)), (.260, .006, .004), .002, "engine_black", .06, .001)
    for j in range(9):
        revolve(f"intake_hose{j + 1}", (3.310 - .004 * j, -.270 + .013 * j, z + .005), (.1, 1, 0), [(.036, -.0060), (.043, 0), (.036, .0060)], "rubber", "Engine", 28)
    rounded_box("coolant_tank", (2.930, -.260, z - .010), (.150, .230, .130), .040, "engine_black", 0., .020)
    revolve("coolant_cap", (2.930, -.300, z + .055), (0, 0, 1), [(.030, 0), (.030, .012), (.025, .016), (.0001, .016)], "engine_red", "Engine", 32)
    for i, pts in enumerate((((2.96, -.20, .760), (3.08, -.16, .775), (3.18, -.17, .770), (3.32, -.13, .745)), ((3.36, .24, .735), (3.30, .36, .725), (3.18, .44, .700), (3.02, .46, .660)), ((2.90, .10, .750), (2.95, .28, .760), (3.04, .38, .735), (3.10, .42, .680)), ((3.02, -.33, .745), (3.18, -.29, .765), (3.36, -.32, .740), (3.42, -.40, .690)))):
        tube(f"engine_hose{i + 1}", curve([Vector(p) for p in pts], 8), .0115 - .0015 * i, "rubber", "Engine", 14)
    # Strut brace across the bay
    tube("engine_brace", [(3.475, -.520, .795), (3.475, .520, .795)], .0105, "trim", "Engine", 14)
    # Aluminium mesh of the lid, painted black, 6 cm below the glass
    face = lambda x, y: top_z(x, y) - .052 - .020 * (1 - ((x - 3.12) / .34) ** 2)
    mesh_ = rounded([(2.865, -.500), (3.360, -.430), (3.395, -.33), (3.405, 0), (3.395, .33), (3.360, .430), (2.865, .500)], [.05, .06, .1, .2, .1, .06, .05], 6)
    honeycomb("engine_mesh", swap_(mesh_), lambda y, x, d: Vector((x, y, face(x, y) - d)), "engine_black", "Engine", .0092, .0012, .0008, 1.55)
    r = resample(mesh_, .02)
    loft("engine_mesh_frame", [[Vector((x, y, face(x, y) + h)) for x, y in outset(r, g)] for g, h in ((-.004, .002), (.004, .006), (.036, .004), (.040, -.004), (-.004, -.004))], "black_satin", "Engine", True, angle=60)
    # Shelf between the mesh and the edge of the bay
    out = [(x, y) for x, y in resample(rounded([(2.760, -.640), (2.93, -.690), (3.20, -.655), (3.37, -.585), (3.440, -.45), (3.470, 0), (3.440, .45), (3.37, .585), (3.20, .655), (2.93, .690), (2.760, .640)], .03, 5), .02)]
    sheet("engine_shelf", out, [outset(r, .034)], lambda x, y: Vector((x, y, min(face(x, y), top_z(x, y) - .020))), "black_satin", "Engine", .025)
    for s, nm in SIDES:  # gas struts of the glass hatch
        a, c = Vector((2.900, s * .560, .800)), Vector((2.770, s * .455, .985))
        d = (c - a).normalized()
        revolve(f"hatch_strut_{nm}", a, d, [(.0095, .01), (.0095, (c - a).length * .60), (.0040, (c - a).length * .61), (.0040, (c - a).length)], "engine_black", "Engine", 20)


def swap_(poly):
    return [(b, a) for a, b in poly]
