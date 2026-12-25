"""Pictures of the M2 CS or the M2 with M Performance parts through the cameras of cs_cams.json or mp_cams.json, to lay over the photographs in overlay.html.

blender -b m2_cs.blend -P cs_compare.py -- <out prefix> <photo>[:zoom:x:y] ...   A crop is centred on x, y of the photo at 1280 px."""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import studio  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene
for n in ("Studio", "Atelier"):
    c = bpy.data.collections.get(n)
    for o in list(c.objects) if c else ():
        bpy.data.objects.remove(o)
w = bpy.data.worlds.new("sky")
w.use_nodes = True
nt = w.node_tree
sky, tc, sep, ramp = (nt.nodes.new(k) for k in ("ShaderNodeBackground", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs[1].default_value, mr.inputs[2].default_value = -1, 1
nt.links.new(sep.outputs["Z"], mr.inputs[0])
nt.links.new(mr.outputs[0], ramp.inputs[0])
e = ramp.color_ramp.elements
e[0].position, e[0].color, e[1].position, e[1].color = .49, (.30, .28, .28, 1), .60, (.95, .97, 1, 1)
nt.links.new(ramp.outputs[0], sky.inputs[0])
nt.links.new(sky.outputs[0], nt.nodes["World Output"].inputs[0])
sc.world = w
sc.render.engine = "CYCLES"
studio.gpu(sc)
sc.cycles.samples, sc.cycles.use_denoising, sc.render.film_transparent = 32, True, True
sc.view_settings.view_transform, sc.view_settings.exposure = "Standard", .6
cam = bpy.data.objects.new("solved", bpy.data.cameras.new("solved"))
sc.collection.objects.link(cam)
sc.camera, cam.data.clip_start, cam.data.sensor_width = cam, .1, 36
kind, drop = ("mp", 0) if bpy.data.objects.get("wing") else ("cs", .008)
cams = json.load(open(os.path.join(HERE, f"{kind}_cams.json")))
for a in args[1:]:
    v, *crop = a.split(":")
    k = cams[v]
    r, m = np.array(k["R"]), np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r[0], -r[1], -r[2], np.array(k["C"]) - [0, 0, drop]
    cam.matrix_world = Matrix(m.tolist())
    z, x, y = [float(q) for q in crop] if crop else (1, 640, k["h"] / 2)
    if crop:  # the part a 1200 x 900 screenshot of overlay.html shows
        sc.render.resolution_x, sc.render.resolution_y = 1200, 900
        cam.data.lens = k["f"] * 36 * z / 1280
        cam.data.shift_x, cam.data.shift_y = (x - 640) * z / 1280, -(y - k["h"] / 2) * z / 1280
    else:
        sc.render.resolution_x, sc.render.resolution_y = 1280, k["h"]
        cam.data.lens, cam.data.shift_x, cam.data.shift_y = k["f"] * 36 / 1280, 0, 0
    sc.render.filepath = f"{args[0]}_{a.replace(':', '_')}.png"
    bpy.ops.render.render(write_still=True)
