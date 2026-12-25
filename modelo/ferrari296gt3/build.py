"""Builds the whole Ferrari 296 GT3: blender -b --factory-startup -P build.py -- <out.blend> [exterior]"""
import os
import sys
import traceback

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: F403
from kit import MATS
from looks import coordinates, materials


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
    coordinates()
    for m in list(bpy.data.meshes):
        if not m.users:
            bpy.data.meshes.remove(m)
    bpy.data.materials.remove(MATS["cut"])
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print("STATS objects", len(bpy.data.objects), "triangles", tris, "EMPTY", [o.name for o in bpy.data.objects if o.type == "MESH" and not len(o.data.polygons)])
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[0]), compress=True)


if __name__ == "__main__":
    main()
