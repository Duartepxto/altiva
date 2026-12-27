"""The car in the wind tunnel, from the side. The air is not in the picture: airflow.py works it out from the outline and the page draws it.

blender -b car.blend -P cars/shared/tools/tunnel.py -- <scene script of the car> <out dir> [samples] [width] [mask] car=<slug>

Without -b the first picture renders in a window, to watch; "mask" then makes only the second one

full.png   the car in the tunnel
mask.png   only where the car is, by the same camera
section.png   a thin slice through the car beside its middle, for airflow.py: no wheels and no stays of the wing in the way
tunnel.json   how many metres the picture is wide and high, and where the floor, the nose and the rake are in it

The camera stands far away and level, so a metre is as long everywhere on the plane through the middle of the car. The
nose points to the right and the air comes from there. The Blender file is never saved."""
import importlib.util
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
WIDE, FAR = 8.4, 26.  # metres across the picture, and from the camera to the middle of the car
HIGH = WIDE * 9 / 16
FLOOR = .235  # of the height of the picture is below the point where the car stands
AHEAD = 1.6  # metres from the nose to the right edge
RAKE = 1.05  # metres from the nose to the rake with the nozzles
NOZZLES = .045, .19, .36, .56, .79, 1.05  # their heights; the air of the lowest one goes under the car


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3] + "_module", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def rod(name, a, b, r, mat):
    a, b = Vector(a), Vector(b)
    n = 20
    turn = (b - a).to_track_quat("Z", "Y").to_matrix()
    ring = [turn @ Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([a + p for p in ring] + [b + p for p in ring], [], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))])
    me.materials.append(mat)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(40))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def room(kit, mid, nose):
    """A long dark hall: a steel floor with the round plate the car stands on, panelled walls and a row of lights above."""
    at = lambda x, y, z: Matrix.Translation((x, y, z))
    wall, rib, floor = kit.paint("Tunnel_wall", (.017, .020, .025), .38), kit.paint("Tunnel_rib", (.014, .016, .019), .5), kit.paint("Tunnel_floor", (.022, .024, .028), .16, .35)
    plate, steel = kit.paint("Tunnel_plate", (.034, .037, .042), .13, .55), kit.paint("Tunnel_steel", (.42, .43, .45), .22, 1.)
    line = kit.paint("Tunnel_line", (.80, .90, 1.), .5, emit=2.2)
    kit.world((.5, .65, .9), .012)
    kit.block("Tunnel_ground", (60, 40, .1), at(mid, 0, -.0515), floor)
    n = 160  # the plate, a hair above the floor, and the gap round it
    for name, r, z, mat in (("Tunnel_gap", 3.02, -.0012, rib), ("Tunnel_plate", 3., -.0004, plate)):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(mid + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)], [], [tuple(range(n))])
        me.materials.append(mat)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))
    back = -4.6
    for i in range(-12, 13):  # panels with a dark joint between them
        kit.block("Tunnel_panel", (1.86, .12, 2.42), at(mid + i * 1.9, back, 1.37), wall)
        kit.block("Tunnel_panel", (1.86, .12, 2.6), at(mid + i * 1.9, back, 4.02), wall)
    kit.block("Tunnel_back", (60, .1, 8), at(mid, back - .16, 4), rib)
    kit.block("Tunnel_skirting", (60, .16, .10), at(mid, back + .08, .05), rib)
    kit.block("Tunnel_strip", (60, .03, .022), at(mid, back + .03, 2.65), line)
    kit.block("Tunnel_ceiling", (60, 12, .1), at(mid, 0, 5.6), rib)
    # The rake: one upright with a nozzle for every line of smoke
    x = nose - RAKE
    rod("Rake", (x - .16, 0, 0), (x - .16, 0, NOZZLES[-1] + .10), .016, steel)
    kit.block("Rake_foot", (.34, .24, .018), at(x - .16, 0, .009), steel)
    for z in NOZZLES:
        rod("Rake_nozzle", (x - .17, 0, z), (x, 0, z), .014, steel)
    # Light: long soft boxes over the car and one behind the camera, low, for the flank
    for y, power, wide in ((2.1, 250, 3.4), (-1.9, 260, .7)):
        kit.lamp("Tunnel_top", (mid, y, 5.1), (mid, y * .3, .6), 9., wide, power, (.93, .97, 1.)).visible_glossy = y < 0  # the front one whitens the glass
    kit.lamp("Tunnel_side", (mid + .5, 9., 3.2), (mid, 0, .5), 9., 3.4, 330, (.95, .98, 1.))
    kit.lamp("Tunnel_nose", (nose - 5.5, 1.8, 2.6), (nose + .6, 0, .6), 2.2, .5, 120, (1., 1., 1.))
    kit.lamp("Tunnel_wash", (mid, back + 1.5, 5.2), (mid, back, 1.2), 14., .3, 130, (.62, .78, 1.))


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    a = [x for x in a if "=" not in x]
    scene, out = load(a[0]), os.path.abspath(a[1])
    samples, width = [int(v) for v in ([x for x in a[2:] if x != "mask"] + ["512", "3200"][len([x for x in a[2:] if x != "mask"]):])]
    os.makedirs(out, exist_ok=True)
    kit, film = load(f"{HERE}/showroom.py"), load(f"{HERE}/film.py")
    load(f"{HERE}/edit.py").cool()
    scene.clear()
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    car = [o for o in bpy.data.objects if o.type == "MESH"]
    low, high = film.bounds([o for o in car if "antenna" not in o.name])
    nose, tail = low[0], high[0]
    room(kit, (nose + tail) / 2, nose)
    middle = nose - AHEAD + WIDE / 2
    z = HIGH * (.5 - FLOOR)
    cam.data.type, cam.data.lens, cam.data.sensor_width = "PERSP", 36 * FAR / WIDE, 36
    cam.location, cam.rotation_euler = (middle, FAR, z), (math.pi / 2, 0, math.pi)
    cam.data.dof.use_dof, cam.data.shift_x, cam.data.shift_y = False, 0, 0
    cam.data.clip_start, cam.data.clip_end = .1, 200
    scene.studio.gpu(sc)
    sc.cycles.samples, sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = samples, True, .01
    sc.cycles.use_denoising, sc.cycles.denoiser, sc.cycles.denoising_use_gpu = True, "OPENIMAGEDENOISE", True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, width * 9 // 16, 100
    sc.render.use_border, sc.render.film_transparent = False, False
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = "PNG", "RGB"
    sc.view_settings.look, sc.view_settings.exposure = "AgX - Medium High Contrast", .35
    with open(f"{out}/tunnel.json", "w") as f:
        json.dump({"wide": WIDE, "high": HIGH, "floor": FLOOR, "ahead": AHEAD, "rake": RAKE, "nozzles": NOZZLES, "long": tail - nose, "tall": high[2]}, f)
    sc.render.filepath = f"{out}/full.png"
    if not bpy.app.background:  # somebody wants to watch: the picture appears in a window of its own, and Blender stays open
        bpy.context.preferences.view.render_display_type = "WINDOW"
        # A copy to watch, so that saving in the window cannot write over the car
        bpy.ops.wm.save_as_mainfile(filepath=f"{out}/watch.blend", copy=False, check_existing=False)
        bpy.context.preferences.use_preferences_save = False  # only for this window

        def begin():
            with bpy.context.temp_override(window=bpy.context.window_manager.windows[0]):
                bpy.ops.render.render("INVOKE_DEFAULT", write_still=True)

        bpy.app.timers.register(begin, first_interval=3)
        return
    if "mask" not in sys.argv:
        bpy.ops.render.render(write_still=True)
    for o in bpy.data.objects:
        if o.name.startswith(("Tunnel", "Rake")):
            o.hide_render = True
    sc.render.film_transparent, sc.cycles.film_transparent_glass = True, False
    sc.render.image_settings.color_mode, sc.cycles.samples, sc.cycles.use_denoising = "RGBA", 64, False
    sc.render.filepath = f"{out}/mask.png"
    bpy.ops.render.render(write_still=True)
    cam.data.clip_start, cam.data.clip_end = FAR - .10, FAR - .04
    sc.render.filepath, sc.cycles.samples = f"{out}/section.png", 16
    bpy.ops.render.render(write_still=True)
    print("TUNNEL", low, high, flush=True)


main()
