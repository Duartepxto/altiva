"""Makes the light versions of a car for the site. The original file is never changed.

blender -b car.blend -P cars/shared/tools/web.py -- <out dir> <slug>

Writes <slug>-hall.glb (seen from across the garage) and <slug>-close.glb (standing next to it).
Every object is joined by material, so the site can find each zone by the name of its material."""
import os
import sys

import bmesh
import bpy
import numpy as np

OUT, SLUG = sys.argv[sys.argv.index("--") + 1:][:2]
HALL_TRIS = 170_000
SKIP = ("Studio", "Scene_set")
KEEP = ("paint",)  # smooth panels carry the reflections, so they lose the fewest triangles


def tris(me):
    return len(me.loops) - 2 * len(me.polygons)


def used(me):
    slots = np.empty(len(me.polygons), "i")
    me.polygons.foreach_get("material_index", slots)
    return [int(i) for i in np.unique(slots)]


def parts():
    """Real meshes of everything that belongs to the car, with modifiers applied, as (mesh, matrix, inside, name)."""
    dg, out = bpy.context.evaluated_depsgraph_get(), []
    for o in bpy.context.scene.objects:
        groups = {c.name for c in o.users_collection}
        if o.type not in {"MESH", "CURVE", "FONT", "SURFACE"} or groups & set(SKIP) or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if me and me.polygons:
            out.append((me, o.matrix_world.copy(), any("nterior" in g or "abin" in g for g in groups), o.name))
    return out


def smooth(o, angle=.6):
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    o.data.set_sharp_from_angle(angle=angle)


def one_uv(me):
    """Joined meshes need the same layer name, or the textures of some of them are lost."""
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    if me.uv_layers:
        me.uv_layers[0].name = "UV"
    else:
        me.uv_layers.new(name="UV")
    for a in [a.name for a in me.color_attributes]:
        me.color_attributes.remove(me.color_attributes[a])


def thin(o, ratio):
    m = o.modifiers.new("thin", "DECIMATE")
    m.ratio = ratio
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    smooth(o)


def level(source, name, limit):
    sc = bpy.data.scenes.new(name)
    bpy.context.window.scene = sc
    total = sum(tris(m) for m, *_ in source)
    objs = []
    for me, mat, inside, label in source:
        n, slots = tris(me), {s.name for s in me.materials if s}
        if limit:
            size = abs(mat.to_scale().x)
            co = np.empty(len(me.vertices) * 3, "f")
            me.vertices.foreach_get("co", co)
            if np.ptp(co.reshape(-1, 3), axis=0).max() * size < (.10 if inside else .02):
                continue
        o = bpy.data.objects.new(label, me.copy())
        o.matrix_world = mat
        sc.collection.objects.link(o)
        one_uv(o.data)
        objs.append((o, n, inside, bool(slots & set(KEEP))))
    bpy.context.view_layer.update()
    if limit:
        body = sum(n for _, n, _, k in objs if k)
        rest = sum(n for _, n, _, k in objs if not k)
        keep = min(1, limit * .4 / max(body, 1))
        other = min(1, (limit - body * keep) / max(rest, 1))
        for o, n, inside, k in objs:
            r = keep if k else other * (.6 if inside else 1.15)
            if n > 60 and r < .98:
                thin(o, max(r, 40 / n))
    groups = {}
    for o, _, inside, _ in objs:
        me = o.data
        me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0:
            me.flip_normals()
        o.matrix_world.identity()
        for i in used(me):
            m = me.materials[i] if i < len(me.materials) else None
            groups.setdefault(("inside" if inside else "outside", m.name if m else "none"), []).append((o, i))
    made = []
    for (side, mat), members in sorted(groups.items()):
        copies = []
        for o, i in members:
            me = o.data
            if len(used(me)) > 1:
                b = bmesh.new()
                b.from_mesh(me)
                bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index != i], context="FACES")
                me = me.copy()
                b.to_mesh(me)
                b.free()
            else:
                me = me.copy()
            me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), "i"))
            me.materials.clear()
            if mat != "none":
                me.materials.append(bpy.data.materials[mat])
            c = bpy.data.objects.new("part", me)
            sc.collection.objects.link(c)
            copies.append(c)
        with bpy.context.temp_override(object=copies[0], active_object=copies[0], selected_objects=copies, selected_editable_objects=copies):
            if len(copies) > 1:
                bpy.ops.object.join()
        copies[0].name = copies[0].data.name = f"{side}__{mat}"
        made.append(copies[0])
    for o, *_ in objs:
        bpy.data.objects.remove(o)
    path = os.path.join(OUT, f"{SLUG}-{name}.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_active_scene=True, export_apply=False, export_animations=False,
                              export_cameras=False, export_lights=False, export_image_format="WEBP", export_image_quality=80,
                              export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
                              export_draco_position_quantization=15, export_draco_normal_quantization=12, export_draco_texcoord_quantization=12)
    print(f"WEB {SLUG}-{name}: {total} -> {sum(tris(o.data) for o in made)} triangles, {len(made)} parts, {os.path.getsize(path) / 1e6:.1f} MB")


os.makedirs(OUT, exist_ok=True)
switch = bpy.data.objects.get("Light_switch")
if switch:
    switch["low_beam"], switch["brake"] = 0.0, 0.0
    switch.update_tag()
bpy.context.view_layer.update()
print("GROUPS", [c.name for c in bpy.data.collections])
everything = parts()
level(everything, "hall", HALL_TRIS)
level(everything, "close", 0)
