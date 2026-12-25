"""Pictures of the model through the solved cameras, to lay over the photographs in overlay.html.

blender -b [car.blend] --factory-startup -P compare.py -- <out prefix> [views] [skin|all] [width]
skin: only the master surface, in glossy clay. Without a .blend the surface is built first.
"""
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from measure import SH  # noqa: E402
from points import SHIFT, VIEW  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] + ["", "", ""]
out, views, width = args[0], args[1] or "".join(VIEW), int(args[3] or 1280)
sc = bpy.context.scene
if args[2] == "skin":
    import surface
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    v, f = surface.mesh_data()
    me = bpy.data.meshes.new("skin")
    me.from_pydata(v.tolist(), [], f)
    me.shade_smooth()
    m = bpy.data.materials.new("clay")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Coat Weight"].default_value = (.30, .33, .36, 1), .35, 1
    me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new("skin", me))
for n in ("Studio", "Atelier"):  # rooms
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects):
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
e[0].position, e[0].color, e[1].position, e[1].color = .49, (.16, .13, .10, 1), .51, (.75, .85, 1, 1)
nt.links.new(ramp.outputs[0], sky.inputs[0])
nt.links.new(sky.outputs[0], nt.nodes["World Output"].inputs[0])
sc.world = w
sc.render.engine = "CYCLES"
import studio  # noqa: E402
studio.gpu(sc)
sc.cycles.samples, sc.cycles.use_denoising, sc.render.film_transparent = 32, True, True
sc.view_settings.view_transform = "Standard"
D = json.load(open(os.path.join(HERE, "cams.json")))
cam = bpy.data.objects.new("solved", bpy.data.cameras.new("solved"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_start = .1
for c in views:
    k = D["cameras"][c]
    r = np.array(k["R"])
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r[0], -r[1], -r[2], np.array(k["C"]) + [SH, 0, 0]
    cam.matrix_world = Matrix(m.tolist())
    cam.data.sensor_width, cam.data.lens = 36, k["f"] * 36 / 1280
    sc.render.resolution_x, sc.render.resolution_y = width, round(width * (960 - 2 * SHIFT.get(c, 0)) / 1280)
    sc.render.filepath = f"{out}_{VIEW[c][0]}.png"
    bpy.ops.render.render(write_still=True)
