"""Cabin and detail pictures of the GT3 RS, in the same room as the full views.

blender -b gt3rs.blend -P cars/porsche-911-gt3-rs/code/closeups.py -- <out dir> <view,view|all> [samples] [width] [height] [room=showroom] [paint=red]"""
import importlib.util
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes  # noqa: E402
import studio  # noqa: E402

DETAIL = {  # position, target, focal length
    "headlight": ((-1.35, 1.95, 1.02), (.42, .62, .62), 62),
    "wheel": ((.25, 3.35, .62), (.99, .90, .37), 78),
    "wing": ((6.9, 2.5, 1.62), (4.05, .10, 1.02), 58),
    "tail": ((7.6, 1.5, .98), (4.35, .05, .72), 62),
}
CABIN = {
    "cockpit": ((2.66, -.02, 1.10), (1.55, -.02, .74), 17),
    "steering": ((2.40, -.37, .98), (1.75, -.37, .78), 26),
    "seats": ((1.93, 0, 1.00), (2.75, 0, .72), 15.5),
    "console": ((2.42, -.10, 1.03), (1.92, .05, .56), 26),
}


def shared(name):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../shared/tools", name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def cabin(on):
    """Soft light under the headliner; hidden from the camera and from reflections."""
    for name, x, z, power in (("Cabin_front", 2.15, 1.12, 3.2), ("Cabin_rear", 2.65, 1.12, 2.4), ("Cabin_feet", 1.75, .62, .6)):
        o = bpy.data.objects.get(name)
        if not o:
            d = bpy.data.lights.new(name, "AREA")
            d.shape, d.size, d.size_y, d.energy = "RECTANGLE", .45, .8, power
            o = bpy.data.objects.new(name, d)
            o.location = (x, 0, z)
            o.visible_camera = o.visible_glossy = o.visible_transmission = False
            bpy.data.collections["Studio"].objects.link(o)
        o.hide_render = not on


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    option = dict(x.split("=", 1) for x in a if "=" in x)
    a = [x for x in a if "=" not in x]
    bright = option.get("room") == "showroom"
    out, names = os.path.abspath(a[0]), [*DETAIL, *CABIN] if a[1] == "all" else a[1].split(",")
    sc = bpy.context.scene
    scenes.clear()
    if bright:
        shared("showroom").showroom(scenes.MID)
    else:
        scenes.atelier()
    if "paint" in option:
        shared("turntable").repaint(option["paint"])
    studio.gpu(sc)
    sc.render.use_persistent_data = True
    sc.cycles.samples = int(a[2]) if len(a) > 2 else 96
    sc.render.resolution_x, sc.render.resolution_y = (int(a[3]), int(a[4])) if len(a) > 4 else (1200, 675)
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.camera.data.clip_start, sc.camera.data.clip_end = .02, 200
    for n in names:
        inside = n in CABIN
        cabin(inside)
        sc.view_settings.exposure = 1.6 if inside else 0
        if bright:  # the big lamps would show as white panels through the glass
            for o in bpy.data.objects:
                if o.name.startswith(("Show_long", "Show_low", "Show_end", "Show_top")):
                    o.visible_glossy = not inside
                    o.visible_transmission = not inside
        else:
            bpy.data.objects["Key"].visible_glossy = n not in ("wing", "tail", "seats")  # it would fill the rear side glass with white
            bpy.data.objects["Key"].hide_render = n == "seats"  # and leave a white patch on the shell of the seats
            bpy.data.objects["Tail"].hide_render = n in ("seats", "cockpit")  # seen as a white panel through the rear window and in the mirror
        studio.aim(*(CABIN if inside else DETAIL)[n])
        sc.render.filepath = f"{out}/{n}.png"
        bpy.ops.render.render(write_still=True)
        print("VIEW", n, flush=True)


if __name__ == "__main__":
    main()
