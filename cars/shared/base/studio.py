"""Test hall shared by the new cars. The views follow the length of the car and the eyes of its driver. Used to review the model: polished floor, one bright wall, strip lights above the car."""
import math

import bpy
import numpy as np
from mathutils import Vector

import spec

CAR = spec.load()
LENGTH, EYE = CAR["m"]["comprimento"], CAR["eye"]
K = LENGTH / 4.12  # the views were drawn for a car of this length and grow with it


def far(p):
    return tuple(c * K for c in p)


def near(p):
    """A place in the cabin, given for a driver whose eyes are at (2.42, -.37, 1.06)."""
    side = 1 if EYE[1] < 0 else -1
    return p[0] - 2.42 + EYE[0], side * p[1], p[2] - 1.06 + EYE[2]


VIEWS_ = {  # position, target, focal length
    "front34": ((-3.9, 4.4, 1.35), (2.15, 0, .66), 58),
    "rear34": ((9.2, 4.4, 1.75), (2.75, 0, .68), 56),
    "nose": ((-2.6, 2.2, .95), (.55, .25, .55), 62),
    "tail": ((7.6, 2.6, 1.35), (4.1, .1, .75), 58),
    "side": ((2.06, 16, .85), (2.06, 0, .70), 108),
    "front": ((-9, 0, .95), (0, 0, .70), 120),
    "rear": ((13.7, 0, 1.05), (4.6, 0, .74), 120),
    "hero": ((-3.75, 3.95, 1.08), (1.72, .0, .60), 62),
    "top": ((2.06, .001, 15), (2.06, 0, 0), 96),
}
INSIDE_ = {
    "interior": ((2.72, 0, 1.13), (1.5, 0, .72), 20),
    "driver": ((2.40, -.30, 1.10), (1.62, -.27, .78), 20),
    "seats": ((1.86, -.02, 1.17), (2.8, 0, .62), 15),
    "rear_seats": ((2.72, 0, 1.20), (3.5, 0, .60), 16),
    "console": ((2.45, .16, 1.02), (1.95, -.01, .56), 24),
    "instruments": ((2.02, -.376, 1.03), (1.63, -.376, .87), 26),
    "door": ((2.42, .10, 1.02), (1.98, -.85, .66), 18),
}
VIEWS = {n: (far(a), far(b), c) for n, (a, b, c) in VIEWS_.items()} | {n: tuple(v) for n, v in CAR.get("vistas", {}).items() if not n.startswith("interior")}
INSIDE = {n: (near(a), near(b), c) for n, (a, b, c) in INSIDE_.items()} | {n: tuple(v) for n, v in CAR.get("vistas", {}).items() if n.startswith("interior")}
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
    for name, x, power in (("Cabin_front", 2.20, 2.6), ("Cabin_rear", 2.66, 2.4), ("Cabin_feet", 1.72, .5)):
        o = bpy.data.objects.get(name)
        if not o:
            d = bpy.data.lights.new(name, "AREA")
            d.shape, d.size, d.size_y, d.energy = "RECTANGLE", .45, .8, power
            o = bpy.data.objects.new(name, d)
            o.location = near((x, 0, 1.175 if name != "Cabin_feet" else .47))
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
