"""Finds places where one can see right through the car.

blender -b car.blend -P cars/shared/tools/holes.py -- [step in mm] [folder for pictures]

Draws the silhouette from many directions without a background. Clear patches closed off by the car
are reported with their size and the parts around them. Glass counts as solid.
"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STEP = float(args[0]) / 1000 if args else .003
OUT = args[1] if len(args) > 1 else tempfile.mkdtemp()
VIEWS = {"front": (0, 0), "rear": (180, 0), "right": (90, 0), "left": (270, 0), "front34": (35, 12), "rear34": (145, 12),
         "top": (0, 90), "front_top": (0, 40), "rear_top": (180, 40), "side_top": (90, 40), "front_low": (0, -20), "rear_low": (180, -20), "side_low": (90, -20), "below": (0, -90)}

scene = bpy.context.scene
for o in bpy.data.objects:
    if o.type == "MESH" and (o.name == "Ground" or any(c.name == "Studio" for c in o.users_collection)):
        o.hide_render = True
corners = np.array([tuple(o.matrix_world @ Vector(c)) for o in bpy.data.objects if o.type == "MESH" and not o.hide_render for c in o.bound_box])
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light, scene.display.shading.color_type = "STUDIO", "RANDOM"
scene.display.shading.show_xray = scene.display.shading.show_backface_culling = False
scene.display.render_aa = "OFF"
scene.render.film_transparent = True
scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
scene.render.resolution_percentage = 100
cam = bpy.data.objects.new("holes", bpy.data.cameras.new("holes"))
scene.collection.objects.link(cam)
cam.data.type, cam.data.clip_end = "ORTHO", 50
scene.camera = cam
deps = bpy.context.evaluated_depsgraph_get()


def patches(clear):
    """Groups of clear pixels that do not touch the border, as arrays of row and column."""
    seen = clear.copy()
    stack = [(0, 0)]
    todo = np.argwhere(clear)
    for k, start in enumerate([(0, 0), *map(tuple, todo)]):
        if not seen[start]:
            continue
        stack, cells = [start], []
        seen[start] = False
        while stack:
            i, j = stack.pop()
            cells.append((i, j))
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < seen.shape[0] and 0 <= b < seen.shape[1] and seen[a, b]:
                    seen[a, b] = False
                    stack.append((a, b))
        if k:
            yield np.array(cells)


for view, (turn, lift) in VIEWS.items():
    t, l = math.radians(turn), math.radians(lift)
    d = Vector((math.cos(l) * math.cos(t), -math.cos(l) * math.sin(t), -math.sin(l)))  # looking direction
    right = Vector((-math.sin(t), -math.cos(t), 0))
    up = right.cross(d)
    a, b, c = corners @ np.array(right), corners @ np.array(up), corners @ np.array(d)
    w, h = int(np.ptp(a) / STEP) + 8, int(np.ptp(b) / STEP) + 8
    mid = right * (a.min() + a.max()) / 2 + up * (b.min() + b.max()) / 2 + d * (c.min() - 1)
    cam.matrix_world = Matrix.Translation(mid) @ Matrix((right, up, -d)).transposed().to_4x4()
    cam.data.ortho_scale = max(w, h) * STEP
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = os.path.join(OUT, view + ".png")
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(scene.render.filepath)
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    for cells in patches(px.reshape(h, w, 4)[..., 3] < .5):
        if len(cells) < 2:
            continue
        at = lambda i, j: mid + right * (j + .5 - w / 2) * STEP + up * (i + .5 - h / 2) * STEP
        (i0, j0), (i1, j1) = cells.min(0), cells.max(0)
        around = set()
        for i, j in ((i0 - 2, (j0 + j1) // 2), (i1 + 2, (j0 + j1) // 2), ((i0 + i1) // 2, j0 - 2), ((i0 + i1) // 2, j1 + 2)):
            ok, where, _, _, o, _ = scene.ray_cast(deps, at(i, j), d)
            if ok:
                around.add(f"{o.name} {tuple(round(q, 2) for q in where)}")
        print("HOLE", view, f"{len(cells) * STEP ** 2 * 1e4:.1f} cm2", f"{(j1 - j0 + 1) * STEP * 1000:.0f} x {(i1 - i0 + 1) * STEP * 1000:.0f} mm", sorted(around), flush=True)
