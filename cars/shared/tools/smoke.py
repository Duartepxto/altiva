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
BURN = 52  # the tyre stops making smoke here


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
    frames, samples, width, res = [int(v) for v in (a[1:] + ["120", "96", "1920", "150"][len(a[1:]):])]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, frames, 30

    room = box("Domain", (-1.6, -1.3, 0), (4.6, 1.3, 2.9))  # the camera looks from +y, so left of the picture is +x
    d = fluid(room, "DOMAIN").domain_settings
    d.domain_type, d.resolution_max = "GAS", res
    d.use_adaptive_domain, d.use_noise = False, False  # finer noise laid over it looks like fur
    d.vorticity = .2
    d.alpha, d.beta = 0, .006  # hardly warmer than the air: it rolls along the floor and rises slowly
    d.use_dissolve_smoke, d.dissolve_speed, d.use_dissolve_smoke_log = True, 95, True
    d.cache_type, d.cache_frame_start, d.cache_frame_end = "ALL", 1, frames
    d.time_scale, d.cfl_condition = 1.3, 4
    d.cache_directory = tempfile.mkdtemp(prefix="smoke")
    for side in ("front", "back", "right", "left", "top"):
        setattr(d, f"use_collision_border_{side}", False)

    # Where the rubber leaves the floor: wide and very flat, and it starts with hardly any smoke. A small or a sudden one blows a round ball
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(.30, 0, .035), scale=(.42, .34, .03))
    puff = bpy.context.object
    puff.hide_render = True
    f = fluid(puff, "FLOW").flow_settings
    f.flow_type, f.flow_behavior, f.density, f.temperature = "SMOKE", "INFLOW", 3., 1.
    f.use_initial_velocity, f.velocity_coord = True, (3.4, 0, .75)
    noise = bpy.data.textures.new("Puffs", "CLOUDS")
    noise.noise_scale = .12
    f.use_texture, f.noise_texture, f.texture_size = True, noise, .3
    f.texture_map_type = "AUTO"
    for frame in range(1, frames + 1, 2):
        f.texture_offset = frame * .055
        f.keyframe_insert("texture_offset", frame=frame)
    for frame, speed in ((1, 3.0), (12, 6.0), (30, 7.6), (40, 5.6), (BURN, 1.8)):
        f.velocity_coord = (speed, 0, .04 + speed * .035)
        f.keyframe_insert("velocity_coord", frame=frame)
    for frame, thick in ((1, .25), (20, 1.4), (34, 1.3), (BURN, .2)):
        f.density = thick
        f.keyframe_insert("density", frame=frame)
    f.use_inflow = True
    f.keyframe_insert("use_inflow", frame=1)
    f.use_inflow = False
    f.keyframe_insert("use_inflow", frame=BURN)

    # Air is never still: this curls the smoke into rolls. The tyre itself is not in the way of it, because an obstacle that nearly
    # touches the floor breaks the simulation; the page draws the car over that place anyway.
    bpy.ops.object.effector_add(type="TURBULENCE", location=(1.5, 0, .5))
    air = bpy.context.object
    air.field.strength, air.field.size, air.field.flow, air.field.noise = 1.1, .4, 0, 0
    for frame in (1, frames):
        air.location.x = 1.5 + frame * .012
        air.keyframe_insert("location", frame=frame)

    with bpy.context.temp_override(object=room, active_object=room, selected_objects=[room]):
        bpy.ops.fluid.bake_all()
    print("SMOKE baked", flush=True)

    m = bpy.data.materials.new("Smoke")
    m.use_nodes = True
    n = m.node_tree.nodes
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumePrincipled")
    v.inputs["Color"].default_value = (.90, .905, .915, 1)
    v.inputs["Anisotropy"].default_value = .25
    m.cycles.volume_interpolation = "CUBIC"  # the cells of the simulation must not show
    link = m.node_tree.links.new
    link(v.outputs[0], n["Material Output"].inputs["Volume"])
    # The simulation makes the rolls; the frayed detail inside and along the edge is drawn over it, and drifts and boils along
    dense, place, move, fray, cut, much, most = [n.new("ShaderNode" + k) for k in ("Attribute", "TexCoord", "Mapping", "TexNoise", "MapRange", "Math", "Math")]
    dense.attribute_name = "density"
    link(place.outputs["Object"], move.inputs["Vector"])
    link(move.outputs[0], fray.inputs["Vector"])
    fray.noise_dimensions = "4D"
    fray.inputs["Scale"].default_value, fray.inputs["Detail"].default_value = 3.4, 6  # finer than this is smaller than a pixel
    fray.inputs["Roughness"].default_value, fray.inputs["Distortion"].default_value = .6, .5
    for frame in (1, frames):
        t = frame / 30
        move.inputs["Location"].default_value = (-.75 * t, 0, -.18 * t)
        move.inputs["Location"].keyframe_insert("default_value", frame=frame)
        fray.inputs["W"].default_value = .35 * t
        fray.inputs["W"].keyframe_insert("default_value", frame=frame)
    # Where the smoke is thin the noise eats it away, where it is thick it only makes it lighter and darker
    cut.inputs["From Min"].default_value, cut.inputs["From Max"].default_value = .30, .72
    cut.inputs["To Min"].default_value, cut.inputs["To Max"].default_value = -.55, 1.15
    cut.clamp = False
    link(fray.outputs[0], cut.inputs["Value"])
    much.operation, most.operation = "MULTIPLY_ADD", "MULTIPLY"
    link(cut.outputs[0], much.inputs[0])
    much.inputs[1].default_value = .55
    link(dense.outputs["Fac"], much.inputs[2])
    much.use_clamp = False
    floor = n.new("ShaderNodeMath")
    floor.operation = "MAXIMUM"
    floor.inputs[1].default_value = 0
    link(much.outputs[0], floor.inputs[0])
    there = n.new("ShaderNodeMapRange")  # no smoke where the simulation has none
    there.inputs["From Max"].default_value = .25
    link(dense.outputs["Fac"], there.inputs["Value"])
    link(floor.outputs[0], most.inputs[0])
    link(there.outputs[0], most.inputs[1])
    strong = n.new("ShaderNodeMath")
    strong.operation, strong.inputs[1].default_value = "MULTIPLY", 26.
    link(most.outputs[0], strong.inputs[0])
    v.inputs["Density Attribute"].default_value = ""
    link(strong.outputs[0], v.inputs["Density"])
    room.data.materials.append(m)

    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "OPTIX"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", samples, True
    sc.cycles.denoiser, sc.cycles.volume_bounces, sc.cycles.volume_step_rate = "OPENIMAGEDENOISE", 5, 2.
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
        sc.render.filepath = f"{out}/{i - 1:03d}.png"
        if os.path.exists(sc.render.filepath):
            continue
        sc.frame_set(i)
        bpy.ops.render.render(write_still=True)
        print("SMOKE", i, flush=True)


main()
