"""Test hall used to review the model: polished floor, one bright wall, strip lights above the car."""
import math

import bpy
import numpy as np
from mathutils import Vector

VIEWS = {  # position, target, focal length
    "front34": ((-4.1, 4.6, 1.35), (2.25, 0, .66), 56),
    "rear34": ((9.6, 4.6, 1.75), (2.95, 0, .68), 54),
    "nose": ((-2.6, 2.3, .95), (.55, .25, .55), 58),
    "tail": ((8.0, 2.8, 1.35), (4.4, .1, .75), 56),
    "side": ((2.29, 16, .85), (2.29, 0, .72), 98),
    "front": ((-9, 0, .95), (0, 0, .70), 110),
    "rear": ((14.1, 0, 1.05), (5.0, 0, .74), 110),
    "hero": ((-3.9, 4.1, 1.08), (1.85, .0, .62), 60),
    "top": ((2.29, .001, 15), (2.29, 0, 0), 88),
    "wheel": ((.25, 3.6, .55), (.845, .80, .34), 105),
    "wheel_rear": ((3.2, 3.6, .55), (3.592, .80, .34), 105),
    "mirror": ((.9, 2.3, 1.25), (1.9, .92, 1.0), 110),
    "lamp": ((-1.35, 1.95, .95), (.36, .68, .69), 85),
    "taillamp": ((5.9, 1.75, 1.05), (4.30, .62, .78), 80),
}
INSIDE = {
    "interior": ((2.52, 0, 1.17), (1.70, 0, .78), 17),
    "driver": ((2.62, -.30, 1.14), (1.80, -.20, .84), 22),
    "seats": ((1.98, -.02, 1.14), (2.9, 0, .74), 16),
    "rear_seats": ((2.72, 0, 1.24), (3.5, 0, .66), 15),
    "console": ((2.60, .10, 1.10), (2.08, 0, .62), 28),
    "instruments": ((2.36, -.30, 1.10), (1.84, -.22, .93), 24),
    "door": ((2.32, -.12, 1.10), (2.18, .80, .74), 20),
    "steering": ((2.45, -.34, 1.06), (2.05, -.370, .905), 34),
    "selector": ((2.50, -.06, .90), (2.12, .00, .665), 40),
    "roof": ((2.75, .10, .95), (2.05, 0, 1.28), 18),
    "corner": ((2.25, .0, 1.08), (1.66, .62, .99), 30),
    "rear_side": ((2.80, -.35, 1.10), (3.25, .70, .90), 17),
    "seat": ((1.82, .28, 1.12), (2.42, -.42, .72), 19),
}
X0, X1, Y0, Y1, H = -12., 17., -7.5, 18., 6.2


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


def setup(w=1100, h=620, samples=48):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = samples, True
    sc.cycles.max_bounces, sc.cycles.transmission_bounces, sc.cycles.transparent_max_bounces = 14, 12, 16
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 6
    gpu(sc)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    col = bpy.data.collections.new("Studio")
    sc.collection.children.link(col)
    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.50, .56, .66, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = .10
    sc.world = world
    hall(col)
    lights(col)
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    col.objects.link(cam)
    sc.camera = cam
    aim(*VIEWS["front34"])


def surface(name, color, rough, emit=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value = (*color, 1), rough
    b["Emission Color"].default_value, b["Emission Strength"].default_value = (*color, 1), emit
    return m


def concrete(n=1024):
    """Sealed concrete slabs, 3 x 3 m per repeat: colour and roughness."""
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    r = np.random.default_rng(2)

    def cloud(s):
        h = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * np.exp(-2 * (math.pi * f * s) ** 2)).real
        return (h - h.mean()) / h.std()
    big, mid, fine = cloud(60), cloud(14), cloud(1.2)
    y, x = np.mgrid[0:n, 0:n] / n
    slab = np.kron(np.array([[1, .93], [.95, 1.04]]), np.ones((n // 2, n // 2)))
    gap = np.minimum(np.minimum(np.abs((x * 2) % 1 - .5), .5) * -1 + .5, np.minimum(np.abs((y * 2) % 1 - .5), .5) * -1 + .5) < .0022
    c = .118 * slab * (1 + .025 * big + .022 * mid + .025 * fine) * np.where(gap, .30, 1)
    rough = np.clip(.25 + .012 * big + .010 * mid + .012 * fine + .45 * gap, .12, 1)
    one = np.ones_like(c)
    return np.stack([c, c * 1.015, c * 1.05, one], -1), np.stack([rough, rough, rough, one], -1)


def hall(col):
    def plane(name, corners, mat, uv=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(corners, [], [(0, 1, 2, 3)])
        me.materials.append(mat)
        if uv:
            layer = me.uv_layers.new(name="UVMap")
            for i, l in enumerate(me.loops):
                p = me.vertices[l.vertex_index].co
                layer.data[i].uv = (p.x / uv, p.y / uv)
        o = bpy.data.objects.new(name, me)
        col.objects.link(o)
        return o
    floor = surface("Ground", (.12, .12, .125), .3)
    nt = floor.node_tree
    for (px, name, space), target in zip(zip(concrete(), ("floor_color", "floor_roughness"), ("sRGB", "Non-Color")), ("Base Color", "Roughness")):
        if space == "sRGB":
            px[..., :3] = np.clip(px[..., :3], 0, 1) ** (1 / 2.2)
        im = bpy.data.images.new(name, *px.shape[1::-1])
        im.colorspace_settings.name = space
        im.pixels.foreach_set(px.astype(np.float32).ravel())
        im.pack()
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs[target])
    plane("Ground", [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], floor, 3.)
    white, dark, joint = surface("Hall_white", (.62, .635, .66), .55), surface("Hall_dark", (.060, .063, .070), .5), surface("Hall_joint", (.02, .02, .022), .8)
    plane("Hall_back", [(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, H), (X0, Y0, H)], joint)
    plane("Hall_rear", [(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, H), (X1, Y0, H)], dark)
    plane("Hall_front", [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, H), (X0, Y0, H)], joint)
    plane("Hall_near", [(X0, Y1, 0), (X1, Y1, 0), (X1, Y1, H), (X0, Y1, H)], dark)
    plane("Hall_ceiling", [(X0, Y0, H), (X1, Y0, H), (X1, Y1, H), (X0, Y1, H)], dark)
    # Panelled cladding: bright towards the front of the hall, dark behind the car
    w, h, g = 2.38, 1.52, .018
    for i in range(12):
        for k in range(4):
            x, z = X0 + .1 + i * (w + g), .10 + k * (h + g)
            if x + w < X1:
                plane(f"Hall_panel_{i}_{k}", [(x, Y0 + .03, z), (x + w, Y0 + .03, z), (x + w, Y0 + .03, z + h), (x, Y0 + .03, z + h)], white)
    for i in range(10):
        for k in range(4):
            y, z = Y0 + .1 + i * (w + g), .10 + k * (h + g)
            plane(f"Hall_side_{i}_{k}", [(X0 + .03, y, z), (X0 + .03, y + w, z), (X0 + .03, y + w, z + h), (X0 + .03, y, z + h)], white)


def lights(col):
    def area(name, loc, target, sx, sy, power, color=(1, 1, 1)):
        d = bpy.data.lights.new(name, "AREA")
        d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", sx, sy, power, color
        o = bpy.data.objects.new(name, d)
        o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        col.objects.link(o)
        return o
    cool = (.90, .95, 1)
    for s, nm in ((1, "R"), (-1, "L")):
        area(f"Strip_top_{nm}", (2.3, s * 1.15, 5.2), (2.3, s * .5, 0), 8.5, .16, 115, cool)
        area(f"Strip_{nm}", (2.3, s * 2.7, 4.7), (2.3, 0, .4), 8.5, .28, 170, cool)
        area(f"Side_{nm}", (2.2, s * 6.8, 2.3), (2.3, 0, .55), 8.0, .75, 190, cool)
    area("Front_box", (-6.8, -2.2, 2.6), (.6, 0, .5), 3.6, .8, 150, cool)
    area("Rear_box", (11.5, 2.4, 2.8), (4.2, 0, .6), 3.6, .8, 170, cool)
    for i, x in enumerate((-9.2, -5.2, -1.2)):  # washes the bright wall
        area(f"Wall_{i + 1}", (x, Y0 + 1.7, 5.7), (x, Y0, 1.6), 3.4, .25, 105, cool)
    for i, x in enumerate((4.5, 9.5, 14.0)):
        area(f"Wall_dark_{i + 1}", (x, Y0 + 1.2, 5.8), (x, Y0, 1.2), 4.2, .2, 120, cool)


def cabin(on=True):
    """Soft light under the headliner for interior pictures; hidden from the camera and from reflections."""
    for name, x, power in (("Cabin_front", 2.35, 4.6), ("Cabin_rear", 3.05, 3.4), ("Cabin_feet", 1.75, 1.2)):
        o = bpy.data.objects.get(name)
        if not o:
            d = bpy.data.lights.new(name, "AREA")
            d.shape, d.size, d.size_y, d.energy = "RECTANGLE", .45, .8, power
            o = bpy.data.objects.new(name, d)
            o.location = (x, 0, 1.30 if name != "Cabin_feet" else .47)
            o.visible_camera = o.visible_glossy = o.visible_transmission = False
            bpy.data.collections["Studio"].objects.link(o)
        o.hide_render = o.hide_viewport = not on


def aim(loc, target, lens):
    cam = bpy.context.scene.camera
    cam.location, cam.data.lens = loc, lens
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if abs(loc[0] - target[0]) < .01 and loc[2] > 10:
        cam.rotation_euler = (0, 0, math.pi)


def render(out, names):
    roof = [o for o in bpy.data.objects if o.name == "Hall_ceiling"]
    sc = bpy.context.scene
    sc.camera.data.clip_start = .02
    for n in names:
        cabin(n in INSIDE)
        sc.view_settings.exposure = 1.6 if n in INSIDE else .60
        aim(*(INSIDE.get(n) or VIEWS[n]))
        for o in roof:
            o.hide_render = sc.camera.location.z > H
        sc.render.filepath = f"{out}/{n}.png"
        bpy.ops.render.render(write_still=True)
    cabin(False)
    sc.view_settings.exposure = .60
