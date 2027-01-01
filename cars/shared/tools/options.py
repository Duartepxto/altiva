"""Every picture of the configurator, for one car.

blender -b car.blend -P cars/shared/tools/options.py -- <atelier script> <out dir> car=<slug> stage=<turn|near> [paints=a,b] [steps=144] [samples=40] [wide=1920] [only=paint,wheel,cabin]

The car is rendered whole once in each paint. Other wheels, calipers, seats and trims are rendered once, only where they
show, and the page lays them over any paint: masks says where. That is how a car can have hundreds of combinations.

turn  the walk round the car        <out>/paint/<paint>/turn/000.png, <out>/wheel/<wheel>-<caliper>/turn, <out>/cabin/<cabin>/turn, <out>/mask/turn
near  the close-ups and the cabin   <out>/paint/<paint>/near/<view>.png, ...; the cabin views have the paint as the layer

In a mask, red is wheels, green is what is inside the car, blue is paint. Pictures that exist are kept, and the Blender file is never saved."""
import importlib.util
import json
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import choices  # noqa: E402

NEAR = {  # close-ups, then cabin views
    "porsche-911-gt3-rs": (("headlight", "wheel", "wing", "tail"), ("cockpit", "steering", "seats", "console")),
    "ferrari-296-gt3": (("detail-headlight", "detail-wheel", "detail-wing", "detail-tail"), ("interior-cockpit", "interior-steering", "interior-harness", "interior-switches")),
    "bmw-m2-cs": (("detail-headlight", "detail-wheel", "detail-tail", "detail-exhaust"), ("interior-cockpit", "interior-steering", "interior-seats", "interior-gear")),
    "bmw-m2-m-performance": (("detail-front-corner", "detail-wheel", "detail-wing", "detail-tail"), ("interior-cockpit", "interior-steering", "interior-seats", "interior-gear")),
    "honda-nsx-r": (("detail-headlight", "detail-wheel", "detail-wing", "detail-tail"), ("interior-cockpit", "interior-steering", "interior-seats", "interior-gear")),
    "honda-s2000-cr": (("detail-headlight", "detail-wheel", "detail-tail"), ("interior-cockpit", "interior-steering", "interior-seats", "interior-gear")),
    "honda-accord-tourer": (("detail-headlight", "detail-wheel", "detail-tail"), ("interior-cockpit", "interior-steering", "interior-seats", "interior-rear-seats")),
}


def load(path, cut=None):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3] + "_module", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    if cut:  # a script that runs by itself: everything but its last line
        exec(compile(open(path, encoding="utf8").read().rsplit(cut, 1)[0], path, "exec"), m.__dict__)
    else:
        spec.loader.exec_module(m)
    return m


def shoot(path, box=None):
    """One picture, whole or only inside box (left, right, bottom, top, from 0 to 1). True when it had to be made."""
    if os.path.exists(path):
        return False
    r = bpy.context.scene.render
    r.use_border = box is not None
    if box is not None:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box
    os.makedirs(os.path.dirname(path), exist_ok=True)
    r.filepath = path + ".part.png"
    begin = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".part.png", path)
    print("DONE", path.replace("\\", "/").split("/", 1)[1][-60:], f"{time.time() - begin:.1f}s", flush=True)
    return True


class Masks:
    """Flat colours in place of every material, with everything that can be on the car at the same time."""

    def __init__(self, car):
        self.car = car
        self.flat = {}
        for name, blue in (("Mask", 0), ("Mask_paint", 1)):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            t = m.node_tree
            t.nodes.clear()
            info, parts, whole, glow, out = (t.nodes.new(f"ShaderNode{n}") for n in ("ObjectInfo", "SeparateColor", "CombineColor", "Emission", "OutputMaterial"))
            t.links.new(info.outputs["Color"], parts.inputs[0])
            for k in (0, 1):
                t.links.new(parts.outputs[k], whole.inputs[k])
            whole.inputs[2].default_value = blue
            t.links.new(whole.outputs[0], glow.inputs[0])
            t.links.new(glow.outputs[0], out.inputs[0])
            self.flat[name] = m
        m = bpy.data.materials.new("Mask_clear")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        t.links.new(t.nodes.new("ShaderNodeBsdfTransparent").outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
        self.flat["clear"] = m
        self.slots = [(s, s.material) for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") for s in o.material_slots if s.material]
        for s, _ in self.slots:
            s.link = "OBJECT"
        wheels, inside = set(car.rims), set(car.of("Interior"))
        for (kind, _), (objects, _) in car.swaps.items():
            (wheels if kind == "wheel" else inside).update(objects)
        for o in bpy.data.objects:
            o.color = (float(o in wheels), float(o in inside), 0, 1)

    def begin(self):
        """Every wheel and every seat at once: a layer has to cover the parts it takes the place of."""
        self.car.wear()
        sc, view, cycles = bpy.context.scene, bpy.context.scene.view_settings, bpy.context.scene.cycles
        self.hidden = [o for o in (*self.car.rims, *self.car.seats, *(x for objects, _ in self.car.swaps.values() for x in objects)) if o.hide_render]
        for o in self.hidden:
            o.hide_render = False
        self.now = [(s, s.material) for s, _ in self.slots]
        for s, m in self.slots:
            name = m.name.lower()
            clear = name == "lexan" or any(w in name for w in ("glass", "window", "windscreen"))
            s.material = self.flat["clear" if clear else "Mask_paint" if name.startswith("paint") else "Mask"]
        self.sky = sc.world.node_tree.nodes["Background"].inputs[1]
        self.was = view.look, view.exposure, cycles.samples, self.sky.default_value

    def shoot(self, path):
        """The scripts that place the camera also set the light, so all that is undone before every picture."""
        view, cycles = bpy.context.scene.view_settings, bpy.context.scene.cycles
        self.lamps = [o for o in bpy.data.objects if o.type == "LIGHT" and not o.name.startswith("Fill")]
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                o.hide_render = True
        view.view_transform, view.look, view.exposure = "Raw", "None", 0
        cycles.samples, cycles.use_denoising, cycles.use_adaptive_sampling, self.sky.default_value = 24, False, False, 0
        shoot(path)

    def end(self):
        view, cycles = bpy.context.scene.view_settings, bpy.context.scene.cycles
        view.view_transform = "AgX"
        view.look, view.exposure, cycles.samples, self.sky.default_value = self.was
        cycles.use_denoising = cycles.use_adaptive_sampling = True
        for o in self.lamps:
            o.hide_render = False
        for s, m in self.now:
            s.material = m
        for o in self.hidden:
            o.hide_render = True


def where(path, channel):
    """The part of the picture that has something in one colour of a mask, a little larger, or None."""
    image = bpy.data.images.load(path)
    w, h = image.size
    a = np.empty(w * h * image.channels, np.float32)
    image.pixels.foreach_get(a)
    bpy.data.images.remove(image)
    rows, cols = np.nonzero(a.reshape(h, w, -1)[:, :, channel] > .02)
    if len(rows) < 60:
        return None
    return max(0, cols.min() / w - .006), min(1, cols.max() / w + .008), max(0, rows.min() / h - .01), min(1, rows.max() / h + .012)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    option = dict(x.split("=", 1) for x in a if "=" in x)
    a = [x for x in a if "=" not in x]
    slug, stage, out = option["car"], option.get("stage", "turn"), os.path.abspath(a[1])
    room, showroom = load(a[0]), load(f"{HERE}/showroom.py")
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    steps, wide = int(option.get("steps", 144)), int(option.get("wide", 1920))
    only = option.get("only", "paint,wheel,cabin").split(",")
    room.clear()
    showroom.showroom(room.MID)
    room.studio.gpu(sc)
    sc.render.use_persistent_data = True
    sc.cycles.samples = int(option.get("samples", 40 if stage == "turn" else 144))
    sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = True, .02 if stage == "turn" else .01
    sc.cycles.use_denoising, sc.cycles.denoiser, sc.cycles.denoising_use_gpu = True, "OPENIMAGEDENOISE", True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = wide, wide * 9 // 16, 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.look = "AgX - Medium High Contrast"
    cam.data.clip_start, cam.data.clip_end = .02, 200
    film, edit, views = load(f"{HERE}/film.py"), load(f"{HERE}/edit.py"), load(f"{HERE}/views.py", "\nmain()")
    turn = load(f"{HERE}/turntable.py")
    car = choices.Car(slug)
    masks = Masks(car)
    first = next(iter(car.paints))
    paints = option["paints"].split(",") if "paints" in option else [*car.paints]
    paints.sort(key=lambda p: [*car.paints].index(p))

    if stage == "turn":
        if hasattr(room, "CABIN"):
            sc.view_settings.exposure = turn.EXPOSURE
        place, target, lens = turn.SHOW
        room.studio.aim((room.MID + place[0], *place[1:]), (room.MID + target[0], *target[1:]), lens)
        cam.data.shift_x = 0
        bpy.context.view_layer.update()
        rest, middle = cam.matrix_world.copy(), Matrix.Translation((room.MID, 0, 0))
        spots = [int(x) for x in option["at"].split(",")] if "at" in option else range(steps)

        def go(name, i):
            cam.matrix_world = middle @ Matrix.Rotation(2 * math.pi * i / steps, 4, "Z") @ middle.inverted() @ rest
        inside, known = lambda n: False, None
    else:
        if slug.startswith("porsche"):
            edit.cool()
        known, close = edit.views(film, room, slug)
        spots = [n for part in NEAR[slug] for n in part]
        if "at" in option:
            spots = option["at"].split(",")
        inside = lambda n: n in NEAR[slug][1]

        def go(name, _):
            at, to, lens = known[name]
            views.daylight(showroom, room, slug, inside(name))
            room.studio.aim(at, to, lens)
            far = (views.Vector(to) - views.Vector(at)).length
            cam.data.dof.use_dof, cam.data.dof.focus_distance = far > .9, far - (.12 if far < 4 else .9)
            cam.data.dof.aperture_fstop = 5.6 if far < 4 else 9.
    name = lambda s: f"{s:03d}" if isinstance(s, int) else s
    folder = lambda kind, key: f"{out}/{kind}/{key}/{stage}"
    # Masks first: they say which part of each picture a layer needs
    boxes, path = {}, lambda s: f"{out}/mask/{stage}/{name(s)}.png"
    missing = [s for s in spots if not os.path.exists(path(s))]
    if missing:
        masks.begin()
        for s in missing:
            sc.view_settings.view_transform = "AgX"
            go(name(s), s)
            masks.shoot(path(s))
        masks.end()
    for s in spots:
        boxes[s] = [where(path(s), c) for c in range(3)]
    if stage == "turn":
        with open(f"{out}/mask/boxes.json", "w") as f:
            json.dump(boxes, f)
    # The car as it is, then its other wheels and cabins, and last the other paints
    combos = [(w, c) for w in car.wheels for c in car.calipers][1:]
    cabins = [*car.cabins][1:]

    def every(kind, key, todo, channel, wear):
        """All the pictures of one layer: whole where channel is None, else only the part the mask shows."""
        car.wear(**wear)
        for s in todo:
            if channel is None:
                if not os.path.exists(f"{folder(kind, key)}/{name(s)}.png"):
                    go(name(s), s)
                    shoot(f"{folder(kind, key)}/{name(s)}.png")
            elif boxes[s][channel] and not os.path.exists(f"{folder(kind, key)}/{name(s)}.png"):
                go(name(s), s)
                shoot(f"{folder(kind, key)}/{name(s)}.png", boxes[s][channel])
    outside, cabin = [s for s in spots if not inside(s)], [s for s in spots if inside(s)]
    if "paint" in only and first in paints:
        every("paint", first, outside, None, {})
    if "wheel" in only:
        for w, c in combos:
            every("wheel", w if c == "serie" else f"{w}-{c}", outside, 0, {"wheel": w, "caliper": c})
    if "cabin" in only:
        for k in cabins:
            every("cabin", k, outside, 1, {"cabin": k})
        for k in car.cabins:
            every("cabin", k, cabin, None, {"cabin": k})
    if "paint" in only:
        for p in paints:
            if p != first:
                car.paint(p)
                every("paint", p, outside, None, {})
                every("paint", p, cabin, 2, {})
    print("ALL DONE", slug, stage, flush=True)


main()
