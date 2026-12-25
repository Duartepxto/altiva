"""Turns the car on the platform of the atelier and takes one finished picture per step.

blender -b car.blend -P cars/shared/tools/turntable.py -- <atelier script> <out dir> [steps] [samples] [width] [height] [a,b,c | a:b:c] [card]

The room, its lights and the camera stay still; only the car turns. Step 0 has the nose to the right of the picture
and every next step turns the car clockwise seen from above. Pictures that already exist are kept, so it can be
stopped and started again. The Blender file is never saved."""
import importlib.util
import math
import os
import sys

import bpy
from mathutils import Matrix

EXPOSURE = .75  # what every atelier uses, except the first one (GT3 RS), which has no cabin pictures and stays at 0
CAMERA = ((0., 8.3, 1.42), (0., 0., .74), 41)  # position, target, focal length; along x counted from the middle of the car
CARD = ((0., 8.3, 1.42), (0., 0., .66), 47)  # the same place, with the car in the middle: pictures for the catalogue
SHIFT = .125  # moves the car to the left of the picture, so the choices fit on the right


def load(path):
    spec = importlib.util.spec_from_file_location("atelier_scene", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    room, out = load(a[0]), os.path.abspath(a[1])
    steps, samples, w, h = [int(v) for v in (a[2:6] + ["72", "96", "1920", "1080"][len(a[2:6]):])]
    if len(a) > 6 and ":" in a[6]:
        todo = range(*[int(v) for v in a[6].split(":")])
    elif len(a) > 6:
        todo = [int(v) for v in a[6].split(",")]
    else:
        todo = range(steps)
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio = {o.name for o in bpy.data.collections["Studio"].objects}
    car = [o for o in bpy.data.objects if o.parent is None and o.name not in studio]
    room.clear()
    room.atelier()
    room.studio.gpu(sc)
    sc.render.use_persistent_data = True
    sc.cycles.samples = samples
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.camera.data.clip_start, sc.camera.data.clip_end = .02, 200
    card = a[-1] == "card"
    place, target, lens = CARD if card else CAMERA
    if hasattr(room, "CABIN"):
        sc.view_settings.exposure = EXPOSURE
    room.studio.aim((room.MID + place[0], *place[1:]), (room.MID + target[0], *target[1:]), lens)
    sc.camera.data.shift_x = 0 if card else SHIFT
    bpy.context.view_layer.update()
    rest = [(o, o.matrix_world.copy()) for o in car]
    middle = Matrix.Translation((room.MID, 0, 0))
    for i in todo:
        path = f"{out}/{i:03d}.png"
        if os.path.exists(path):
            continue
        turn = middle @ Matrix.Rotation(-2 * math.pi * i / steps, 4, "Z") @ middle.inverted()
        for o, m in rest:
            o.matrix_world = turn @ m
        sc.render.filepath = path + ".part.png"
        bpy.ops.render.render(write_still=True)
        os.replace(path + ".part.png", path)
        print("TURN", i, flush=True)


main()
