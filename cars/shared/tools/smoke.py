"""Smoke of a tyre that spins, seen from the side: a simulation, one transparent picture per moment.

blender -b --factory-startup -P cars/shared/tools/smoke.py -- <out dir> [frames] [samples] [width] [resolution]

The tyre touches the floor at the origin and the car drives to the right. The tyre throws the smoke to the left along
the floor, where it piles up, rolls and widens; it rises slowly, and a low cloud stays behind when the car has gone.
The picture shows FRAME metres and is the same for every car."""
import math
import os
import sys
import tempfile

import bpy

LEFT, RIGHT, HIGH = 4.2, 1.2, 2.7  # what the picture shows, in metres from the point where the tyre touches
BURN = 66  # the tyre stops making smoke here


def box(name, low, high):
    v = [(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def fluid(o, kind):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("Fluid", "FLUID")
    m.fluid_type = kind
    return m


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.abspath(a[0])
    frames, samples, width, res = [int(v) for v in (a[1:] + ["120", "48", "1280", "160"][len(a[1:]):])]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, frames, 30

    room = box("Domain", (-1.6, -1.3, 0), (4.6, 1.3, 2.9))  # the camera looks from +y, so left of the picture is +x
    d = fluid(room, "DOMAIN").domain_settings
    d.domain_type, d.resolution_max = "GAS", res
    d.use_adaptive_domain, d.use_noise = False, True
    d.noise_scale, d.noise_strength, d.vorticity = 2, 1.3, .06
    d.alpha, d.beta = -.04, .17  # heavy and hardly warmer than the air: it rises slowly
    d.use_dissolve_smoke, d.dissolve_speed, d.use_dissolve_smoke_log = True, 160, True
    d.cache_type, d.cache_frame_start, d.cache_frame_end = "ALL", 1, frames
    d.time_scale, d.cfl_condition = 1.3, 4
    d.cache_directory = tempfile.mkdtemp(prefix="smoke")
    for side in ("front", "back", "right", "left", "top"):
        setattr(d, f"use_collision_border_{side}", False)

    # Where the rubber leaves the floor, round and flat: a box would show as a slab
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(.09, 0, .045), scale=(.17, .15, .04))
    puff = bpy.context.object
    puff.hide_render = True
    f = fluid(puff, "FLOW").flow_settings
    f.flow_type, f.flow_behavior, f.density, f.temperature = "SMOKE", "INFLOW", 2.2, 1.
    f.use_initial_velocity, f.velocity_coord = True, (3.4, 0, .75)
    noise = bpy.data.textures.new("Puffs", "CLOUDS")
    noise.noise_scale = .12
    f.use_texture, f.noise_texture, f.texture_size = True, noise, .3
    f.texture_map_type = "AUTO"
    for frame in range(1, frames + 1, 2):
        f.texture_offset = frame * .055
        f.keyframe_insert("texture_offset", frame=frame)
    for frame, speed in ((1, 1.2), (20, 3.6), (45, 3.), (BURN, 1.4)):
        f.velocity_coord = (speed, 0, .10 + speed * .07)
        f.keyframe_insert("velocity_coord", frame=frame)
    f.use_inflow = True
    f.keyframe_insert("use_inflow", frame=1)
    f.use_inflow = False
    f.keyframe_insert("use_inflow", frame=BURN)

    # The tyre is in the way: the smoke rolls round it
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.34, depth=.3, location=(-.02, 0, .345), rotation=(math.pi / 2, 0, 0))
    tyre = bpy.context.object
    solid = fluid(tyre, "EFFECTOR").effector_settings
    solid.surface_distance = .01
    for frame, there in ((1, True), (BURN - 6, False)):  # the car takes its tyre along, and nothing stays trapped below it
        solid.use_effector = there
        solid.keyframe_insert("use_effector", frame=frame)
    tyre.hide_render = True

    with bpy.context.temp_override(object=room, active_object=room, selected_objects=[room]):
        bpy.ops.fluid.bake_all()
    print("SMOKE baked", flush=True)

    m = bpy.data.materials.new("Smoke")
    m.use_nodes = True
    n = m.node_tree.nodes
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (.90, .905, .915, 1)
    v.inputs["Density"].default_value = 9.
    v.inputs["Anisotropy"].default_value = .25
    m.node_tree.links.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    room.data.materials.append(m)

    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "OPTIX"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", samples, True
    sc.cycles.denoiser, sc.cycles.volume_bounces, sc.cycles.volume_step_rate = "OPENIMAGEDENOISE", 5, 1.5
    sc.render.film_transparent, sc.render.image_settings.color_mode = True, "RGBA"
    sc.view_settings.view_transform = "Standard"
    wide = LEFT + RIGHT
    sc.render.resolution_x, sc.render.resolution_y = width, round(width * HIGH / wide)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", wide
    cam.location, cam.rotation_euler = ((LEFT - RIGHT) / 2, 12, HIGH / 2), (math.pi / 2, 0, math.pi)
    sc.collection.objects.link(cam)
    sc.camera = cam
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .62  # little light from below, so the cloud has a grey underside and shows on a light page
    sc.world = w
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 3., .3, (-.5, .3, 0)
    sc.collection.objects.link(sun)
    for i in range(1, frames + 1, int(os.environ.get("EVERY", 1))):  # EVERY=12: a quick look
        sc.frame_set(i)
        sc.render.filepath = f"{out}/{i - 1:03d}.png"
        bpy.ops.render.render(write_still=True)
        print("SMOKE", i, flush=True)


main()
