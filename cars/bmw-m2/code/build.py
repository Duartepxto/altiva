"""Builds the whole BMW M2 (G87): blender -b --factory-startup -P build.py -- <out.blend> [cs | mp] [exterior]

cs builds the M2 CS, mp the M2 with M Performance parts: the same car with the parts of the cs_ or mp_ modules in place of its own.

DRAFT=1 in the environment gives a coarser body in a third of the time. Lengths in metres; z = 0 is the ground."""
import importlib
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flank  # noqa: E402
import nose  # noqa: E402
import studio  # noqa: E402
import tail  # noqa: E402
from looks import coordinates, materials  # noqa: E402
from shape import *  # noqa: E402, F403
from kit import MATS  # noqa: E402
from surface import ARCH_F, ARCH_R  # noqa: E402
from wheels import SINK, TRACK, TYRE, wheels  # noqa: E402

# Object name prefix, colour, strength with the low beams on, extra strength with the brakes on
LAMPS = {
    "parts": [("headlight_projector", (.90, .95, 1.), 55, 0), ("headlight_guide", (.92, .96, 1.), 6, 0), ("tail_guide", (1., .012, .010), 1.4, 5), ("brake_light_high", (1., .012, .010), 0, 16), ("plate_lamp", (1., .95, .88), 7, 0)],
    "beams": "headlight_projector", "power": 420,
}


def arch(a):
    x, z, r = a
    return [(x + r * c, z + r * d) for c, d in ring(140, 1)]


def body():
    b = Body()
    for a in (ARCH_F, ARCH_R):
        b.cut(arch(a), "y", .54, 1.3, both=True)
    nose.cuts(b)
    flank.cuts(b)
    tail.cuts(b)
    b.finish()
    underside()


def underside():
    """The floor of the car is black: every painted face that lies below the lower edge of the body."""
    low = lambda x: float(np.interp(x, (.70, 1.25, 2.0, 2.6, 3.2, 3.9, 4.05, 4.18, 4.30, 4.45), (.150, .158, .168, .176, .184, .192, .215, .238, .262, .290)))
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == MATS["paint"]:
            c = lambda p: p.center + o.location
            faces = [p.index for p in o.data.polygons if .50 < c(p).x < 4.5 and c(p).z < low(c(p).x)]
            if faces:
                o.data.materials.append(MATS["black_satin"])
                for i in faces:
                    o.data.polygons[i].material_index = len(o.data.materials) - 1


def housings():
    """Closed liners inside the wheel arches, with the suspension that shows behind the wheels."""
    for nm, ax, a, inner in (("front", FRONT_AXLE, ARCH_F, .560), ("rear", REAR_AXLE, ARCH_R, .575)):
        cx, z0, r = a
        track, hub = TRACK[nm[0].upper()], TYRE[nm[0].upper()][0] - SINK
        line = [p for p in arch((cx, z0, r + .0040)) if p[1] > .165]
        line = sorted(line, key=lambda p: math.atan2(p[1] - .08, p[0] - cx))
        rows = [[Vector((x, side_y(x, max(z, .20)) - d, z)) for x, z in line] for d in (.0125, .035)] + [[Vector((x, inner, z)) for x, z in line]]
        k = len(line)
        v, f = skin(rows, False)
        both(f"wheel_housing_{nm}", v, f + [tuple(range(2 * k, 3 * k))], "black", "Body", 60)
        for s, sd in SIDES:
            tube(f"upper_arm_{nm}_{sd}", [(ax - .10, s * (inner + .01), hub + .120), (ax, s * (track - .085), hub + .108), (ax + .10, s * (inner + .01), hub + .120)], .012, "cast", "Body", 12)
            tube(f"lower_arm_{nm}_{sd}", [(ax - .15, s * (inner + .01), hub - .090), (ax, s * (track - .070), hub - .110), (ax + .15, s * (inner + .01), hub - .090)], .015, "cast", "Body", 12)
            revolve(f"hub_carrier_{nm}_{sd}", (ax, s * (track - .130), hub), (0, s, 0), [(.055, 0), (.068, .030), (.050, .080), (.0001, .080)], "cast", "Body", 32)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    kind = next((k for k in ("cs", "mp") if k in args), None)  # which set of parts goes on
    if kind:
        kit_body, kit_looks, kit_wheels = (importlib.import_module(f"{kind}_{n}") for n in ("body", "looks", "wheels"))
        kit_looks.materials()
        kit_body.install()
        kit_wheels.install()
    body()
    for part in (flank.mirrors, flank.wipers, flank.fin, kit_body.exhaust if kind else tail.exhaust, housings, wheels):
        part()
    if kind:
        kit_body.finish()
    if "exterior" not in args:  # quick build while working on the body
        if kind:
            kit_cabin = importlib.import_module(f"{kind}_cabin")
            kit_cabin.install()
        from interior import interior
        interior()
        if kind:
            kit_cabin.finish()
    coordinates()
    if kind == "cs":
        kit_body.lower()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    for m in list(bpy.data.materials):  # "cut" and the colours no part of this car uses
        if not m.users:
            bpy.data.materials.remove(m)
    for m in bpy.data.materials:  # a name taken by a removed one leaves ".001" behind
        base = m.name.rsplit(".", 1)[0]
        if m.name[-4:-3] == "." and base not in bpy.data.materials:
            m.name = base
    for i in list(bpy.data.images):
        if not i.users:
            bpy.data.images.remove(i)
    studio.setup(1300, 740, 64)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    print("STATS objects", len(meshes), "triangles", sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons), "EMPTY", [o.name for o in meshes if not o.data.polygons])
    if "exterior" not in args:
        sys.path.append(os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared"))
        import lights
        lights.CARS["m2"] = LAMPS  # all versions have the same lamps
        lights.install("m2")
        lights.set_state("off")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


if __name__ == "__main__":
    main()
