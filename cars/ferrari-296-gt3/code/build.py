"""Builds the whole Ferrari 296 GT3: blender -b --factory-startup -P build.py -- <out.blend> [exterior]"""
import os
import sys
import traceback

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: F403
from kit import MATS
from looks import coordinates, materials
import studio

HERE = os.path.dirname(os.path.abspath(__file__))
WHITE, RED = (.90, .95, 1.), (1., .012, .010)
# Object name prefix, colour, strength with the low beams on, extra strength with the brakes on
LAMPS = {
    "parts": [*((f"headlight_led{k}", WHITE, 55, 0) for k in range(1, 10)), ("headlight_guide", WHITE, 5, 0), ("drl_wedge", WHITE, 6, 0),
              ("tail_bar_core", RED, 2.2, 26), ("tail_bar", RED, .35, 2.6), ("rain_led", RED, 9, 0)],
    "beams": "headlight_led", "power": 520,
}


def toe():
    """The blade behind each front wheel turns outwards towards the door: 5 cm over its length, solved from two photographs."""
    keep = ("door", "body_shell", "mirror", "sill", "window", "tyre", "rim", "net", "wheel", "windscreen")
    names = []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.parent or o.name.startswith(keep):
            continue
        hit = False
        for v in o.data.vertices:
            x, y, z = v.co + o.location
            if .28 < x < .4935 and abs(y) > .84 and z < .72:
                dy = (-.052 + .062 * min(1, max(0, (x - .335) / .150))) * min(1, max(0, (.715 - z) / .085)) * min(1, (x - .28) / .05)
                v.co.y += dy if y > 0 else -dy
                hit = True
        if hit:
            names.append(o.name)
    print("TOE", names)


def narrow():
    """Blade, end fences and dive planes stay inside the 2050 mm the rules allow; checked against a photograph taken from straight ahead."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(("splitter", "guard_screw", "dive")):
            a, b, c = (.80, 1.0825, 1.0225) if not o.name.startswith("dive") else (.90, 1.037, 1.022)
            for v in o.data.vertices:
                y = v.co.y + o.location.y
                if abs(y) > a:
                    v.co.y = math.copysign(a + (abs(y) - a) * (c - a) / (b - a), y) - o.location.y


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    import body
    shells = body.body()
    for name in ("front", "aero", "rear", "lamps", "details", "livery", "wheels", "cockpit"):
        if name == "cockpit" and "exterior" in args:
            continue
        try:
            mod = __import__(name)
        except ModuleNotFoundError as e:
            if e.name != name:
                raise
            print("MISSING", name)
            continue
        try:
            mod.build(shells)
        except Exception:
            if not os.environ.get("DRAFT"):
                raise
            traceback.print_exc()
    toe()
    narrow()
    coordinates()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.materials.remove(MATS["cut"])
    studio.setup(1300, 740, 64)
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("STATS objects", len(bpy.data.objects), "triangles", tris, "EMPTY", [o.name for o in bpy.data.objects if o.type == "MESH" and not len(o.data.polygons)])
    sys.path.append(os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared"))
    import lights
    lights.CARS["ferrari296gt3"] = LAMPS
    lights.install("ferrari296gt3")
    lights.set_state("off")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


if __name__ == "__main__":
    main()
