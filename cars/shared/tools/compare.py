"""Renders the model through the solved cameras, cropped like the reference views, ready to lay over them.

blender -b model.blend -P compare.py -- cameras.json out_dir crop,crop samples
Then: python overlay.py out_dir references_dir crop,crop sheet.jpg
"""
import json
import sys

import bpy
from mathutils import Matrix

A = sys.argv[sys.argv.index("--") + 1:]
D = json.load(open(A[0]))
W, H = D["size"]
sc = bpy.context.scene
sc.render.film_transparent, sc.cycles.samples, sc.render.use_persistent_data = True, int(A[3]), True
for o in bpy.data.objects:
    if o.type == "MESH" and "Studio" in [c.name for c in o.users_collection]:
        o.hide_render = True
c = sc.camera
for k in A[2].split(","):
    cam, x, y, w, cw, ch = D["crops"][k]
    q = D["cameras"][cam]
    R = q["R"]
    c.matrix_world = Matrix.Translation(q["C"]) @ Matrix((R[0], [-v for v in R[1]], [-v for v in R[2]])).transposed().to_4x4()
    c.data.sensor_fit, c.data.sensor_width, c.data.lens = "HORIZONTAL", 36, q["f"] / (W * w) * 36
    c.data.shift_x, c.data.shift_y, c.data.clip_end = ((x + w / 2) - .5) / w, -((y + w / 2) - .5) * H / (W * w), 200
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1300, round(1300 * H / W), 100
    sc.render.filepath = f"{A[1]}/m{k}.png"
    bpy.ops.render.render(write_still=True)
