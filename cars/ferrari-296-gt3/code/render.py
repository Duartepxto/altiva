"""Final pictures of a built car: blender -b ferrari296gt3.blend -P render.py -- <out dir> <view,view> [width height samples]"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import studio

a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
studio.gpu(sc)
w, h, n = (int(k) for k in (a[2:5] or (1600, 900, 128)))
sc.render.resolution_x, sc.render.resolution_y, sc.cycles.samples = w, h, n
sc.render.image_settings.file_format = "PNG"
studio.render(os.path.abspath(a[0]), a[1].split(","))
