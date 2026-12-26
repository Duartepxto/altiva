"""Single pictures of a car that are not photographs of the atelier.

blender -b car.blend -P cars/shared/tools/views.py -- <atelier script> <out dir> <inside,side,front | photos:view,view> [samples] [width of a whole turn] [car=<slug>]

inside  everything the driver can see without getting up, by daylight: the page wraps it round the visitor. Its middle is
        straight ahead. A whole turn would be 12288 wide.
side    the car in plain white, from the side and from the front, without perspective: it goes with its measures. views.json
front   says how many metres each picture is wide. Not in the same run as inside.
photos  the pictures of the sale, in the showroom by day: views the scripts of the car know, 3200 wide.

The Blender file is never saved."""
import importlib.util
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
EYES = {  # of the driver
    "porsche-911-gt3-rs": (2.42, -.37, 1.07), "ferrari-296-gt3": (1.30, -.36, .94), "bmw-m2-cs": (2.48, -.37, 1.16), "bmw-m2-m-performance": (2.52, -.37, 1.15),
    "bmw-m2": (2.52, -.37, 1.15), "honda-nsx-r": (2.46, .36, 1.00), "honda-s2000-cr": (2.50, -.365, 1.06), "honda-accord-tourer": (2.46, -.376, 1.10),
}
FILL = {"ferrari-296-gt3": 2.6, "honda-accord-tourer": .3}  # how much light the cabin needs besides the day: bare black swallows it, beige throws it back
GATE = ("tailgate", "rear_window", "boot_cover", "badge_", "plate_", "rear_wiper", "tail_lamp_inner", "tail_housing_inner", "tail_bowl_inner", "tail_field_inner", "tail_diodes", "reversing_", "spoiler", "brake_light_high")
PANO = 12288  # width of the whole turn; only what a driver can see is kept: see SEEN
SEEN = (.02, .98, .16, .93)  # left, right, bottom and top of it; the page has the same numbers (site/lib/cars.ts)
WIDE = {"side": 5.4, "front": 2.7}


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3] + "_module", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def daylight(showroom, room, slug, inside=True):
    """A bright morning in the showroom: the open sky, low sun through the windscreen, and what the pale walls throw back."""
    sc = bpy.context.scene
    if inside:
        load(f"{HERE}/cabin.py").ready(EYES[slug])
    if "Ground" not in bpy.data.objects:
        showroom.showroom(room.MID)
    showroom.world((.78, .87, 1.), 1.1 if inside else .22)
    for o in bpy.data.objects:  # the big lamps would show as white panels through the glass
        if o.name.startswith(("Show_long", "Show_low", "Show_end", "Show_top")):
            o.visible_glossy = o.visible_transmission = not inside
    light = bpy.data.lights.get("Sun") or bpy.data.lights.new("Sun", "SUN")
    light.energy, light.angle, light.color = 6.5 if inside else 3., math.radians(1.2), (1., .93, .82)
    sun = bpy.data.objects.get("Sun") or sc.collection.objects.link(bpy.data.objects.new("Sun", light)) or bpy.data.objects["Sun"]
    side = 1 if EYES[slug][1] < 0 else -1  # over the shoulder of the passenger, so that it draws on the dashboard
    sun.rotation_euler = Vector((.62, -.55 * side, -.72)).to_track_quat("-Z", "Y").to_euler()
    # Daylight goes through the windows as through air: Cycles would lose most of it in the glass
    for o in bpy.data.objects:
        if o.type == "MESH" and any(s.material and any(w in s.material.name.lower() for w in ("glass", "window", "windscreen")) for s in o.material_slots):
            o.visible_shadow = o.visible_diffuse = not inside
    # A photographer would hold a white sheet over the seats: a little light from everywhere, seen by nobody
    x, y, z = EYES[slug]
    for name, place, size, power in (("Fill_middle", (x - .05, 0, z - .06), .30, 9.), ("Fill_feet", (x - .75, y, z - .42), .12, 1.6)):
        if name in bpy.data.objects:
            bpy.data.objects[name].hide_render = not inside
            continue
        d = bpy.data.lights.new(name, "POINT")
        d.shadow_soft_size, d.energy, d.color = size, power * FILL.get(slug, 1), (1., .97, .93)
        o = bpy.data.objects.new(name, d)
        o.location = place
        o.visible_camera = o.visible_glossy = o.visible_transmission = False
        o.hide_render = not inside
        sc.collection.objects.link(o)
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.transparent_max_bounces = 16, 8, 24
    sc.view_settings.look, sc.view_settings.exposure = "AgX - Medium High Contrast", (.45 if slug.startswith("honda-accord") else .9) if inside else -.35 if slug.startswith("porsche") else .1


def photos(film, room, slug, out, names, wide):
    """The pictures of the sale: the views the scripts of the car know, in the showroom by day."""
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    edit = load(f"{HERE}/edit.py")
    known, close = edit.views(film, room, slug)
    edit.cool()
    showroom = load(f"{HERE}/showroom.py")
    sc.render.resolution_x, sc.render.resolution_y = wide, wide * 9 // 16
    for name in names:
        path = f"{out}/{name}.png"
        if os.path.exists(path):
            continue
        at, to, lens = known[name]
        daylight(showroom, room, slug, name in close.CABIN or name.startswith("interior-"))
        for o in bpy.data.objects:
            if hasattr(room, "OVER_ENGINE") and o.name.startswith(room.OVER_ENGINE):
                o.hide_render = name == "detail-engine"
            if slug.startswith("honda-accord") and o.name.startswith(GATE):  # the load bay is seen through the open tailgate
                o.hide_render = name == "interior-boot"
        room.studio.aim(at, to, lens)
        far = (Vector(to) - Vector(at)).length
        cam.data.dof.use_dof, cam.data.dof.focus_distance = far > .9, far - (.12 if far < 4 else .9)
        cam.data.dof.aperture_fstop = 5.6 if far < 4 else 9.
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("PHOTO", name, flush=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    slug = next(x[4:] for x in a if x.startswith("car="))
    a = [x for x in a if "=" not in x]
    film, room, out = load(f"{HERE}/film.py"), load(a[0]), os.path.abspath(a[1])
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    os.makedirs(out, exist_ok=True)
    room.clear()
    car = [o for o in bpy.data.objects if o.type not in ("CAMERA", "LIGHT")]
    low, high = film.bounds([o for o in car if o.type == "MESH" and "antenna" not in o.name])
    room.studio.gpu(sc)
    sc.cycles.samples, sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = int(a[3]) if len(a) > 3 else 256, True, .01
    sc.cycles.denoiser, sc.cycles.denoising_use_gpu = "OPENIMAGEDENOISE", True
    sc.render.image_settings.file_format, sc.render.resolution_percentage = "PNG", 100
    sc.view_settings.look = "AgX - Medium High Contrast"
    cam.data.clip_start, cam.data.clip_end = .02, 200
    with open(f"{out}/views.json", "w") as f:
        json.dump({"wide": WIDE, "low": low, "high": high, "mid": room.MID}, f)
    if a[2].startswith("photos"):
        return photos(film, room, slug, out, a[2].partition(":")[2].split(","), int(a[4]) if len(a) > 4 else 3200)
    for kind in a[2].split(","):
        if kind == "inside":
            daylight(load(f"{HERE}/showroom.py"), room, slug)
            cam.data.type = "PANO"
            holder = cam.data if hasattr(cam.data, "panorama_type") else cam.data.cycles
            holder.panorama_type = "EQUIRECTANGULAR"
            cam.location, cam.rotation_euler = EYES[slug], (math.pi / 2, 0, math.pi / 2)
            wide = int(a[4]) if len(a) > 4 else PANO
            sc.render.resolution_x, sc.render.resolution_y = wide, wide // 2
            sc.render.use_border = sc.render.use_crop_to_border = True
            sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = SEEN
        else:
            load(f"{HERE}/showroom.py").cutout(room.MID) if "Cut_floor" not in bpy.data.materials else None
            white = bpy.data.materials.get("View_white") or load(f"{HERE}/showroom.py").paint("View_white", (.74, .745, .76), .45)
            for o in car:
                for slot in o.material_slots:
                    slot.link = "OBJECT"
                    slot.material = white
            cam.data.type, cam.data.ortho_scale = "ORTHO", WIDE[kind]
            sc.view_settings.exposure = -.25
            tall = .36 if kind == "side" else .72
            sc.render.resolution_x = 2600 if kind == "side" else 1300
            sc.render.resolution_y = round(sc.render.resolution_x * tall)
            z = WIDE[kind] * tall / 2 - .12
            cam.location = (room.MID, 20, z) if kind == "side" else (low[0] - 15, 0, z)
            cam.rotation_euler = (math.pi / 2, 0, math.pi) if kind == "side" else (math.pi / 2, 0, -math.pi / 2)
        sc.render.filepath = f"{out}/{kind}.png"
        bpy.ops.render.render(write_still=True)
        print("VIEW", kind, flush=True)


main()
