"""A car as a line drawing, without perspective: from the side, the front, the back and above. White lines, the rest transparent.

blender -b car.blend -P cars/shared/tools/blueprint.py -- <atelier script> <out dir>

A line is drawn where something ends in front of something else, where the surface folds, and where two parts meet. All views
have the same scale: SHEET says how many metres each one shows. The page has the same numbers (site/components/Specs.tsx).
The Blender file is never saved."""
import importlib.util
import math
import os
import sys
import tempfile

import bpy
import numpy as np

SHEET = {"side": (5.4, 1.944), "front": (2.7, 1.944), "back": (2.7, 1.944), "top": (5.4, 2.4)}
FLOOR, DOT = .12, 1200  # metres below the tyres; dots a metre, four times what is kept in area


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3] + "_module", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read(path, w, h):
    im = bpy.data.images.load(path)
    p = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(p)
    bpy.data.images.remove(im)
    return p.reshape(h, w, 4)


def step(a, way):
    """How much a picture changes from every dot to the one two further on, that is, across the dot between them."""
    d = np.zeros(a.shape, np.float32)
    if way:
        d[:, 1:-1] = a[:, 2:] - a[:, :-2]
    else:
        d[1:-1] = a[2:] - a[:-2]
    return d


def lines(normal, depth, part):
    there = depth < 1e4
    z = np.where(there, depth, 60.)
    folds, ends = np.zeros(z.shape, np.float32), np.zeros(z.shape, np.float32)
    for way in (0, 1):
        turn = np.linalg.norm(step(normal[..., :3], way), axis=-1)
        folds = np.maximum(folds, np.clip((turn - .32) / .5, 0, 1))
        # a slope is not an end: the second change of the distance is
        jump = np.abs(step(step(z, way), way))
        ends = np.maximum(ends, np.clip((jump - .012) / .03, 0, 1))
    seam = np.zeros(z.shape, np.float32)
    for way in (0, 1):
        seam = np.maximum(seam, (np.abs(step(part, way)) > .5).astype(np.float32))
    outline = np.zeros(z.shape, bool)
    k = there.astype(np.int8)
    for s in range(1, 4):
        for axis in (0, 1):
            outline |= (np.roll(k, s, axis) != k) | (np.roll(k, -s, axis) != k)
    return np.maximum.reduce([folds * .62, ends * .85, seam * .55, outline.astype(np.float32), there * .07])


def main():
    script, out = sys.argv[sys.argv.index("--") + 1:][:2]
    room, out = load(script), os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    room.clear()
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    room.studio.gpu(sc)
    plain = bpy.data.materials.new("Paper")
    sc.view_layers[0].material_override = plain  # glass too: a drawing does not look through a window
    for i, o in enumerate(o for o in bpy.data.objects if o.type not in ("CAMERA", "LIGHT")):
        o.pass_index = i + 1
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling = 1, False, 0, False
    sc.cycles.pixel_filter_type, sc.cycles.filter_width = "BOX", .01
    sc.render.film_transparent, sc.render.use_border, sc.render.resolution_percentage = True, False, 100
    layer = sc.view_layers[0]
    layer.use_pass_normal = layer.use_pass_z = layer.use_pass_object_index = True
    sc.use_nodes = True
    t, tmp = sc.node_tree, tempfile.mkdtemp(prefix="lines")
    t.nodes.clear()
    passes, save = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeOutputFile")
    save.base_path = tmp
    save.format.file_format, save.format.color_depth = "OPEN_EXR", "32"
    save.file_slots.clear()
    for name in ("Normal", "Depth", "IndexOB"):
        save.file_slots.new(name)
        t.links.new(passes.outputs[name], save.inputs[name])
    cam.data.type, cam.data.clip_start, cam.data.clip_end = "ORTHO", .1, 100
    cam.data.dof.use_dof = False
    for name, (wide, tall) in SHEET.items():
        w, h = (2 * round(v * DOT / 2) for v in (wide, tall))
        sc.render.resolution_x, sc.render.resolution_y, cam.data.ortho_scale = w, h, max(wide, tall)
        up = tall / 2 - FLOOR
        cam.location, cam.rotation_euler = {
            "side": ((room.MID, 20, up), (math.pi / 2, 0, math.pi)), "front": ((-20, 0, up), (math.pi / 2, 0, -math.pi / 2)),
            "back": ((25, 0, up), (math.pi / 2, 0, math.pi / 2)), "top": ((room.MID, 0, 20), (0, 0, math.pi)),
        }[name]
        sc.render.filepath = f"{tmp}/{name}"
        bpy.ops.render.render()
        got = {k: read(f"{tmp}/{k}{sc.frame_current:04d}.exr", w, h) for k in ("Normal", "Depth", "IndexOB")}
        a = lines(got["Normal"], got["Depth"][..., 0], got["IndexOB"][..., 0])
        a = a.reshape(h // 2, 2, w // 2, 2).mean((1, 3))
        a = np.clip(a * 1.35, 0, 1)
        im = bpy.data.images.new(name, w // 2, h // 2, alpha=True)
        im.pixels.foreach_set(np.dstack([np.ones((h // 2, w // 2, 3), np.float32), a]).astype(np.float32).ravel())
        im.filepath_raw, im.file_format = f"{out}/{name}.png", "PNG"
        im.save()
        print("BLUEPRINT", name, flush=True)


main()
