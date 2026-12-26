"""The name of a car in solid letters, standing on the floor behind it. One picture per angle.

blender -b -P cars/shared/tools/letters.py -- <out dir> [samples] [width] [slugs] [a:b:c]

The camera is the one of the big side view (PROFILE in turntable.py) with a frame WIDER times as wide, so the letters
and the car share the same floor and the same perspective when the page lays one over the other.
Every letter turns on its own foot, from -TURN to TURN degrees in STEPS pictures. The text is `letras` in data/carros.json."""
import json
import math
import os
import sys

import bpy

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
STEPS, TURN, WIDER = 41, 30, 1.5
BEHIND, DEEP = 1.75, .42  # metres from the middle of the car, and thickness of the letters
WIDEST, TALLEST, GAP = 7.3, 2.2, .07


def linear(hexa):
    v = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v]


def paint(tone):
    """The colour of the page, deeper: the letters belong to the wall behind them."""
    c = linear(tone)
    grey = sum(c) / 3
    m = bpy.data.materials.new("Letters")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*[max(0, grey + (v - grey) * 2.6) * .55 for v in c], 1)
    p.inputs["Roughness"].default_value = .38
    p.inputs["Coat Weight"].default_value = .25
    return m


def lay(text, width):
    """The letters of one width of the font, not yet scaled: object, place, left, width, foot, top."""
    font = bpy.data.fonts.load(os.path.abspath(f"{ROOT}/cars/shared/fonts/archivo-{width}.ttf"))
    made, x = [], 0
    for ch in text:
        if ch == " ":
            x += .16
            continue
        c = bpy.data.curves.new(ch, "FONT")
        c.body, c.font, c.resolution_u = ch, font, 24
        o = bpy.data.objects.new(ch, c)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        xs, ys = [v[0] for v in o.bound_box], [v[1] for v in o.bound_box]
        made.append((o, x, min(xs), max(xs) - min(xs), min(ys), max(ys)))
        x += max(xs) - min(xs) + GAP
    return made, x - GAP


def write(text, material):
    """Letters side by side, each one its own object with its origin at the middle of its foot. The font is as wide as fits."""
    for width in (125, 100, 87, 75, 62):
        made, x = lay(text, width)
        tall = max(m[5] for m in made)
        k = min(WIDEST / x, TALLEST / tall)
        if k * tall > TALLEST * .99 or width == 62:
            break
        for m in made:
            bpy.data.objects.remove(m[0])
    grow = min(1.22, TALLEST / (k * tall))  # what is still missing in height
    print("LETTERS", text, width, round(k * tall * grow, 2), "m", flush=True)
    out = []
    for o, at, left, wide, low, high in made:
        c = o.data
        c.size = k
        c.bevel_depth, c.bevel_resolution = .012, 4  # an offset would break the faces of the S
        c.extrude = DEEP / 2 - .012
        c.materials.append(material)
        foot = bpy.data.objects.new("Foot", None)
        bpy.context.scene.collection.objects.link(foot)
        foot.location = ((at + wide / 2 - x / 2) * k, BEHIND, 0)
        o.parent, o.rotation_euler, o.scale = foot, (math.pi / 2, 0, 0), (1, grow, 1)
        o.location = (-(left + wide / 2) * k, 0, 0 if o.name[0] == "-" else -min(0, low) * k * grow)
        out.append(foot)
    return out


def light(at, to, size, power):
    from mathutils import Vector
    d = bpy.data.lights.new("Light", "AREA")
    d.shape, d.size, d.size_y, d.energy = "RECTANGLE", *size, power
    o = bpy.data.objects.new("Light", d)
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def scene(samples, width):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", samples, True
    sc.cycles.denoiser, sc.cycles.denoising_use_gpu = "OPENIMAGEDENOISE", True
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = width, width * 9 // 16
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    cam.data.lens, cam.location = 113 / WIDER, (0, -17, .95)
    cam.rotation_euler = (math.pi / 2 - math.atan2(.95 - .62, 17), 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    w = bpy.data.worlds.new("World")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .55
    sc.world = w
    light((-7, -5, 7), (0, BEHIND, 1), (3, 3), 900)
    light((6, 0, 5), (0, BEHIND, 1), (1.5, 4), 260)
    me = bpy.data.meshes.new("Floor")
    me.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new("Floor", me)
    floor.is_shadow_catcher = True
    sc.collection.objects.link(floor)
    return sc


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out, samples, width = os.path.abspath(a[0]), int((a + [""])[1] or 48), int((a + ["", ""])[2] or 1920)
    only = a[3].split(",") if len(a) > 3 and a[3] else None
    todo = range(*[int(v) for v in a[4].split(":")]) if len(a) > 4 else range(STEPS)
    with open(f"{ROOT}/data/carros.json", encoding="utf8") as f:
        cars = json.load(f)["carros"]
    for car in cars:
        if only and car["slug"] not in only:
            continue
        sc = scene(samples, width)
        feet = write(car["letras"], paint(car["tom"]))
        for i in todo:
            for foot in feet:
                foot.rotation_euler = (0, 0, math.radians(TURN * (2 * i / (STEPS - 1) - 1)))
            sc.render.filepath = f"{out}/{car['slug']}/{i:02d}.png"
            bpy.ops.render.render(write_still=True)


main()
