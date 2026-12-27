"""Quick pictures in the test hall: blender -b car.blend -P cars/shared/base/render.py -- <car folder> <out dir> <view,view> [width height samples]"""
import os
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
sys.path[:0] = [os.path.join(os.path.abspath(a[0]), "code"), os.path.dirname(os.path.abspath(__file__))]
import studio  # noqa: E402

sc = bpy.context.scene
studio.gpu(sc)
sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = (int(k) for k in (a[3:6] or (1600, 900, 128)))
sc.render.image_settings.file_format = "PNG"
studio.render(os.path.abspath(a[1]), a[2].split(","))
