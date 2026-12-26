"""Compares the model with free-licence photos of the real car.

blender -b car.blend -P cars/shared/tools/study.py -- marks.json out_dir [samples] [view,view]

For each photo it finds where the camera stood, using a few marked parts, renders the model from the same spot and
writes how far each part is from the photo, in centimetres. Then: python cars/shared/tools/study_sheet.py ..."""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

A = sys.argv[sys.argv.index("--") + 1:]
D = json.load(open(A[0], encoding="utf-8"))


def rot(r):
    t = np.linalg.norm(r) + 1e-12
    k = r / t
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def look(p, t):
    f = np.array(t, float) - p
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1])
    r /= np.linalg.norm(r)
    return np.array([r, -np.cross(r, f), f])


def cloud(name):
    """Points of a part. "exhaust_tip_R@3.47" keeps only those with x from 3.47 on: the lip, not the whole pipe."""
    name, _, x = name.partition("@")
    o = bpy.data.objects[name]
    v = np.array([o.matrix_world @ p.co for p in o.data.vertices])
    v = v[v[:, 0] >= float(x)] if x else v
    return v[:: max(1, len(v) // 400)]


def solve(q):
    """Camera (turn, place, focal length) that puts the marked parts where the photo shows them."""
    W, H = q["size"]
    parts = {n: cloud(n) for n in q["marks"]}
    P0 = np.array(q["camera"], float)
    R0 = look(P0, q["target"])

    def view(p):
        return rot(p[:3]) @ R0, P0 + p[3:6], q["f"] * math.exp(p[6])

    def seen(p, n):
        R, C, f = view(p)
        c = (parts[n] - C) @ R.T
        s = c[:, :2] / c[:, 2:] * f + (W / 2, H / 2)
        lo, hi = s.min(0), s.max(0)
        # A mark is the centre of the part, or its box: left, top, right, bottom
        return (np.concatenate([lo, hi]) if len(q["marks"][n]) == 4 else (lo + hi) / 2), c[:, 2].mean() / f

    def error(p):
        return np.concatenate([seen(p, n)[0] - m for n, m in q["marks"].items()] + [p * (.5, .5, .5, .05, .05, .05, 3.)])
    p, lam = np.zeros(7), 1.
    e = error(p)
    for _ in range(400):
        J = np.array([(error(p + d) - e) / 1e-6 for d in np.eye(7) * 1e-6]).T
        M = J.T @ J
        n = p + np.linalg.solve(M + lam * np.diag(np.diag(M)), -J.T @ e)
        e2 = error(n)
        if e2 @ e2 < e @ e:
            done = e @ e - e2 @ e2 < 1e-7
            p, e, lam = n, e2, max(lam * .3, 1e-9)
            if done:
                break
        else:
            lam *= 5
            if lam > 1e12:
                break
    off = {}
    for n, m in q["marks"].items():
        s, scale = seen(p, n)
        d = (s - m).reshape(-1, 2)
        off[n] = [round(float(v), 1) for v in d.ravel()] + [round(float(np.linalg.norm(d, axis=1).mean() * scale * 100), 1)]
    return view(p), off


def dress(q):
    """Same colours as the car in the photo, so only the shape is left to compare."""
    for name in q.get("hide", []):  # collections with the scheme of our car, when the real one wears another
        bpy.data.collections[name].hide_render = True
    for name in ("paint", "paint_dark", *q.get("same", [])):
        if name not in bpy.data.materials:
            continue
        b = bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs
        for link in list(b["Base Color"].links):
            bpy.data.materials[name].node_tree.links.remove(link)
        b["Base Color"].default_value, b["Specular Tint"].default_value, b["IOR"].default_value = (*q["paint"], 1), (1, 1, 1, 1), 1.2
    for name in ("wheel", "caliper"):
        bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*q[name], 1)


def stage():
    for o in list(bpy.data.collections["Studio"].objects):
        if o.type != "CAMERA":
            bpy.data.objects.remove(o)
    sc = bpy.context.scene
    t = sc.world.node_tree
    grad, sky = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeValToRGB")
    part = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(grad.outputs["Generated"], part.inputs[0])
    t.links.new(part.outputs[2], sky.inputs[0])
    sky.color_ramp.elements[0].color, sky.color_ramp.elements[1].color = (.36, .38, .40, 1), (.95, .97, 1, 1)
    sky.color_ramp.elements[1].position = .55
    t.links.new(sky.outputs[0], t.nodes["Background"].inputs[0])
    t.nodes["Background"].inputs[1].default_value = 1.25
    sun = bpy.data.objects.new("Study_sun", bpy.data.lights.new("Study_sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 2.4, .35, (math.radians(28), math.radians(12), 0)
    m = bpy.data.materials.new("Study_ground")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value = (.20, .205, .21, 1), .9
    me = bpy.data.meshes.new("Study_ground")
    me.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    for o in (sun, bpy.data.objects.new("Study_ground", me)):
        bpy.data.collections["Studio"].objects.link(o)


def gpu(sc):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = "GPU"
            return
        except TypeError:
            pass


def main():
    sc, c = bpy.context.scene, bpy.context.scene.camera
    stage()
    gpu(sc)
    sc.cycles.samples, sc.render.film_transparent = int(A[2]) if len(A) > 2 else 64, False
    ground, report = bpy.data.objects["Study_ground"], {}
    for k in (A[3].split(",") if len(A) > 3 else D):
        q = D[k]
        (R, C, f), off = solve(q)
        W, H = q["size"]
        c.matrix_world = Matrix.Translation(Vector(C)) @ Matrix((R[0], -R[1], -R[2])).transposed().to_4x4()
        c.data.sensor_fit, c.data.sensor_width, c.data.lens = "HORIZONTAL", 36, f / W * 36
        c.data.shift_x = c.data.shift_y = 0
        c.data.clip_end = 300
        dress(q)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
        sc.render.filepath = f"{A[1]}/{k}_render.png"
        bpy.ops.render.render(write_still=True)
        # Cut-out of the car alone, for the outline over the photo
        ground.hide_render, sc.render.film_transparent, n = True, True, sc.cycles.samples
        sc.cycles.samples, sc.render.filepath = 16, f"{A[1]}/{k}_mask.png"
        bpy.ops.render.render(write_still=True)
        ground.hide_render, sc.render.film_transparent, sc.cycles.samples = False, False, n
        report[k] = {"off": off, "mean_cm": round(float(np.mean([v[-1] for v in off.values()])), 1), "camera": [round(float(v), 2) for v in C], "f": round(float(f))}
        print("STUDY", k, report[k])
        json.dump(report[k], open(f"{A[1]}/{k}.json", "w"))


main()
