"""Three films of a car, one finished picture per frame, for the site.

blender -b car.blend -P cars/shared/tools/film.py -- <atelier script> <out dir> drive|park|enter|clip [frames] [samples] [width] [a,b,c | a:b:c] [car=<slug>]

drive  the car leaves: it stands still, the driven wheels spin, the tail squats and it goes away in front of a camera that
       does not move, until only its tail is left. Transparent, with real motion blur. Every car leaves in its own way: see STYLES.
       drive.json says where the driven tyre touches the floor and how many metres the picture is wide there,
       when the car starts to move ("parte"), and when the smoke starts and how thick it is ("fumo").
enter  the same camera, for opening the page of a car: it comes in fast, brakes hard with its brake lights on, dives, settles and
       stops exactly where "drive" begins. Always ENTER frames, 60 a second.
park   the same camera: the car rolls in, brakes, stops in the middle, and then pulls away. Always PARK frames, 60 a second.
clip   a short film with cuts on a beat, light signals and flashes, another one for every car: see show.py and edit.py. [frames] is not used.

Pictures that already exist are kept. The Blender file is never saved. video.py turns park, enter and clip into videos."""
import importlib.util
import json
import math
import os
import re
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view as seen
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
LENS = 46
# The arches of our cars stand 25 to 35 mm over the tyres: the most the body may come down there, and the most degrees it leans
ROOM, LEAN, AXLE = .014, .8, 1.3
LAUNCH_SHUTTER = .75  # the wheels turn into discs and the car streaks as it goes; standing still it stays sharp
ENTER = (66, 42)  # frames coming in and braking, and settling on its springs
DRIFT = 2e-5  # metres per frame: with a car that stands perfectly still Cycles puts the wheels in the wrong place for a frame
PARK = (156, 42, 140)  # frames rolling in, settling on its springs, and pulling away

# How each car leaves. Times are parts of the film.
#   stand  the car has not moved yet        spin   degrees per frame of the driven wheels, on top of the road, for 96 frames
#   grip   how long they go on slipping     power  1 would be steady speed; more is a slower start and a faster end
#   squat  degrees the nose goes up         sway   degrees the tail steps out, and how many times it swings
#   hop    metres the body jumps            shake  how much the body trembles; 1 is about 6 mm   shifts  moments of a gear change
STYLES = {
    "": dict(stand=.2, spin=46, grip=.45, power=1.9, squat=.75, sway=(0, 1), hop=0, shake=1., shifts=()),
    "porsche-911-gt3-rs": dict(stand=.12, spin=62, grip=.28, power=1.55, shifts=(.6,)),
    "ferrari-296-gt3": dict(stand=.05, spin=62, grip=.14, power=1.35, squat=.3, shake=1.3, shifts=(.42, .68)),
    "bmw-m2-cs": dict(stand=.38, spin=66, grip=.5, power=2.1, squat=.9, sway=(1.8, 3), shake=1.1),
    "honda-nsx-r": dict(stand=.09, spin=24, grip=.12, power=1.65, squat=.5, shake=.7, shifts=(.55,)),
    "bmw-m2-m-performance": dict(stand=.16, spin=50, grip=.3, power=1.8, squat=1., hop=.016, shifts=(.62,)),
    "honda-s2000-cr": dict(stand=.3, spin=52, grip=.3, power=2., squat=.7, hop=.012, shake=1.4, late=.6),
    "bmw-m2": dict(stand=.22, spin=58, grip=.6, power=1.75, squat=.75, sway=(17, 1)),
    "honda-accord-tourer": dict(stand=.04, spin=0, grip=.1, power=1.55, squat=.45, shake=.5, front=True),
}


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3] + "_module", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def smooth(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


# Parts that are not in the group of their wheel in every car: what sits on the hub, and what runs from the hub to the car
BRAKES = re.compile(r"brake_(caliper|bleeder|pad|line|shield)|caliper|hub_carrier|upright")
ARMS = re.compile(r"(lower_arm|upper_arm|tie_rod|damper|damper_rod|spring)_(front|rear)|drive_shaft")


def tremble(f, much):
    """How a body shakes on its springs: metres up and degrees at the nose. Fast, never the same twice, and seen from ten metres."""
    a = .5 * math.sin(f * 2.13) + .32 * math.sin(f * 1.31 + 1.7) + .28 * math.sin(f * 2.77 + .6)
    b = .5 * math.sin(f * 1.73 + 2.1) + .35 * math.sin(f * 2.51 + .3) + .2 * math.sin(f * .83 + 4.)
    return .0062 * much * a, .13 * much * b


def bounds(objects):
    corners = [o.matrix_world @ Vector(c) for o in objects if o.type == "MESH" for c in o.bound_box]
    return [min(c[i] for c in corners) for i in range(3)], [max(c[i] for c in corners) for i in range(3)]


def rig(car, mid, still, front=False):
    """Hangs the car on its springs and on its wheels, and puts the camera beside it. The nose looks to -x, the camera stands at +y."""
    sc = bpy.context.scene
    low, high = bounds(car)
    empty = lambda name: sc.collection.objects.link(bpy.data.objects.new(name, None)) or bpy.data.objects[name]
    whole, body = empty("Film_car"), empty("Film_body")
    body.parent = whole
    wheels, steer = [], []
    hubs = [bpy.data.objects[f"wheel_{end}"] for end in ("FL", "FR", "RL", "RR")]
    fixed = []
    for o in car:
        if o.parent is None:
            if BRAKES.match(o.name):
                fixed.append(o)
            else:  # wheel_housing and the steering wheel are parts of the body too
                o.parent = whole if o in hubs or ARMS.match(o.name) else body
    # When the body moves there is more room round the wheels: a dark wall behind them, or the page would show through
    dark = bpy.data.materials.new("Film_dark")
    dark.use_nodes = True
    dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.004, .004, .004, 1)
    dark.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    for end in ("FL", "FR", "RL", "RR"):
        a, b = bounds([bpy.data.objects[f"tyre_{end}"]])
        r, x, y = (b[2] - a[2]) / 2, (a[0] + b[0]) / 2, (.42 if a[1] > 0 else -.42)
        me = bpy.data.meshes.new("Film_wall")
        me.from_pydata([(x - r * .8, y, r * .2), (x + r * .8, y, r * .2), (x + r * .9, y, r * .8), (x + r * .75, y, 2 * r + .06), (x - r * .75, y, 2 * r + .06), (x - r * .9, y, r * .8)], [], [(0, 1, 2, 3, 4, 5)])
        me.materials.append(dark)
        wall = bpy.data.objects.new("Film_wall", me)
        sc.collection.objects.link(wall)
        wall.parent = body
    for end in ("FL", "FR", "RL", "RR"):
        hub, tyre = bpy.data.objects[f"wheel_{end}"], bpy.data.objects[f"tyre_{end}"]
        a, b = bounds([tyre])
        if end[0] == "F":
            steer.append(hub)
        turn = empty(f"Film_turn_{end}")
        turn.parent = hub
        for o in list(hub.children):
            if o is not turn and not o.name.startswith(still):
                o.parent = turn
        wheels.append((turn, (b[2] - a[2]) / 2, (end[0] == "F") == front))
    # What holds the wheel steers with it, but it does not turn, and it does not lean with the body
    bpy.context.view_layer.update()
    for o in fixed:
        a, b = bounds([o])
        hub = min(hubs, key=lambda h: math.hypot((a[0] + b[0]) / 2 - h.matrix_world.translation.x, (a[1] + b[1]) / 2 - h.matrix_world.translation.y))
        o.parent, o.matrix_parent_inverse = hub, hub.matrix_world.inverted()

    cam = sc.camera
    cam.location, cam.rotation_euler, cam.data.lens = (mid, 10, .95), (math.pi / 2, 0, math.pi), LENS
    cam.data.shift_x, cam.data.shift_y = 0, .014
    return whole, body, wheels, steer, low, high


def steady(objects):
    for o in objects:
        for curve in o.animation_data.action.fcurves:
            for k in curve.keyframe_points:
                k.interpolation = "LINEAR"
    sc = bpy.context.scene
    sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, .25  # sharp enough to see the car, soft enough to feel the speed


def lean(body, pivot, degrees, lift, f):
    """The body goes up at the nose by so many degrees; less than 0 is a dive. It never comes down onto a tyre."""
    degrees = LEAN * math.tanh(degrees / LEAN)
    lift = max(lift, AXLE * math.sin(math.radians(abs(degrees))) - ROOM)
    m = pivot @ Matrix.Rotation(math.radians(degrees), 4, "Y") @ pivot.inverted()
    body.location, body.rotation_euler = m.translation + Vector((0, 0, lift)), m.to_euler()
    body.keyframe_insert("location", frame=f)
    body.keyframe_insert("rotation_euler", frame=f)


def drive(car, mid, still, frames, how):
    """The car leaves."""
    sc, cam = bpy.context.scene, bpy.context.scene.camera
    front, late = how.get("front", False), how.get("late", 0)  # late: the part of standing still before the wheels spin
    whole, body, wheels, steer, low, high = rig(car, mid, still, front)
    far = .475 * 36 / LENS * 9.6 + high[0] - mid
    rear = bpy.data.objects["wheel_RR"].matrix_world.translation
    pivot = Matrix.Translation((rear.x, 0, rear.z))
    nose = Matrix.Translation((bpy.data.objects["wheel_FR"].matrix_world.translation.x, 0, 0))
    stand = how["stand"]
    slip, rate = 0, 0
    for f in range(frames):
        t = f / (frames - 1)
        go = max(0, (t - stand) / (1 - stand))
        away = far * go ** how["power"]
        rate = how["spin"] * smooth((t - stand * late) / (stand * .8 * (1 - late))) * (1 - smooth((t - stand) / how["grip"])) * 96 / frames
        slip += math.radians(rate)
        for turn, radius, pulls in wheels:
            turn.rotation_euler = (0, -(away / radius + (slip if pulls else 0)), 0)
            turn.keyframe_insert("rotation_euler", frame=f)
        wide, swings = how["sway"]
        u = min(1, max(0, (t - stand * .6) / .62))  # the tail steps out and comes back in line
        yaw = math.radians(wide) * math.sin(math.pi * u) ** 1.5 * (1 if swings == 1 else math.cos(math.pi * swings * u))
        m = Matrix.Translation((-away - DRIFT * f, 0, 0)) @ nose @ Matrix.Rotation(-yaw, 4, "Z") @ nose.inverted()
        whole.location, whole.rotation_euler = m.translation, m.to_euler()
        whole.keyframe_insert("location", frame=f)
        whole.keyframe_insert("rotation_euler", frame=f)
        for hub in steer:  # the front wheels keep pointing where the car goes
            hub.rotation_euler.z = yaw
            hub.keyframe_insert("rotation_euler", frame=f)
        grip = smooth((t - stand * .7) / .05) * (1 - smooth((t - stand - .12) / .16))
        # The engine and the tyres shake it before it goes and hardest as it breaks loose; later only the road does
        hard = smooth(t / .05) * (.45 + .55 * smooth((t - stand * .5) / .08)) * (1 - .6 * smooth((t - stand - .1) / .3))
        up, tilt = tremble(f, how["shake"] * hard)
        shake = up + how["hop"] * abs(math.sin(f * .55)) * grip
        change = max([math.exp(-((t - s) / .022) ** 2) for s in how["shifts"]] or [0])
        squat = smooth((t - max(0, stand - .17)) / .2) * (1 - .45 * smooth((t - .5) / .5)) * (1 - .8 * change)
        lean(body, pivot, how["squat"] * squat + tilt, shake - .016 * squat, f)
    steady([whole, body] + steer + [w[0] for w in wheels])
    sc.render.motion_blur_shutter = LAUNCH_SHUTTER
    sc.frame_set(0)
    hub = bpy.data.objects["wheel_FR" if front else "wheel_RR"].matrix_world.translation
    other = bpy.data.objects["wheel_FL" if front else "wheel_RL"].matrix_world.translation
    spot = lambda p: seen(sc, cam, Vector((p.x, p.y, 0)))
    near, back = spot(hub), spot(other)
    metre = lambda p: seen(sc, cam, Vector((p.x - 1, p.y, 0))).x - seen(sc, cam, Vector((p.x, p.y, 0))).x
    return {"perto": [near.x, 1 - near.y, metre(hub)], "longe": [back.x, 1 - back.y, metre(other)]}


def park(car, mid, still, how):
    """The car rolls in from the left, brakes softly and stops; then it pulls away to the right. Real distances and speeds."""
    whole, body, wheels, _, low, high = rig(car, mid, still)
    half = .5 * 36 / LENS * 11  # half of what the camera sees, on the far side of the car
    come, go = half + mid - low[0] + .15, half + high[0] - mid + .15
    rolls, rests, leaves = PARK
    pivot = Matrix.Translation((mid, 0, .45))
    # The way it goes: speed first, so that braking and pulling away have no jerks
    speed = [1 - smooth((f / rolls - .12) / .88) for f in range(rolls)] + [0] * rests + [smooth(f / leaves / .8) for f in range(leaves)]
    total_in, total_out = sum(speed[:rolls]), sum(speed[rolls + rests:])
    place, places = -come, []
    for f, v in enumerate(speed):
        place += v * (come / total_in if f < rolls else go / total_out)
        places.append(place)
    pull = [0] + [b - a for a, b in zip(places, places[1:])]
    push = [0] + [b - a for a, b in zip(pull, pull[1:])]
    push[0] = push[1] = push[2]
    angle, turning = 0., 0.
    for f, away in enumerate(places):
        whole.location = (-away - DRIFT * f, 0, 0)
        whole.keyframe_insert("location", frame=f)
        for turn, radius, _ in wheels:
            turn.rotation_euler = (0, -away / radius, 0)
            turn.keyframe_insert("rotation_euler", frame=f)
        for _ in range(4):  # the body on its springs: it dives while braking, rocks back when it stops, squats when it goes
            turning += (700 * push[f] - angle) * .0045 - turning * .035
            angle += turning
        if f == 0:
            angle, turning = 700 * push[0], 0.
        up, tilt = tremble(f, how["shake"] * (.5 * min(1, 3 * speed[f]) + (.35 * smooth((f - rolls - rests + 12) / 20) if f > rolls else 0)))
        lean(body, pivot, angle + tilt, up - .004 * abs(angle), f)
    steady([whole, body] + [w[0] for w in wheels])
    return len(places)


def enter(car, mid, still, how):
    """The car comes in fast from the left, brakes as hard as it can and stops. The last picture is the first of the launch."""
    whole, body, wheels, _, low, _ = rig(car, mid, still)
    come = .5 * 36 / LENS * 11 + mid - low[0] + .15
    brakes, rests = ENTER
    # Full speed for a moment and then an even, hard braking that lets go just before the end
    speed = [1 - smooth((f / brakes - .10) / .12) * min(1, max(0, (f / brakes - .16) / .84)) ** .92 for f in range(brakes)] + [0] * rests
    total, place, places = sum(speed), -come, []
    for v in speed:
        place += v * come / total
        places.append(place)
    pivot = Matrix.Translation((mid, 0, .45))
    pull = [places[1] - places[0]] + [b - a for a, b in zip(places, places[1:])]
    push = [0] + [b - a for a, b in zip(pull, pull[1:])]
    angle = turning = 0.
    switch = bpy.data.objects["Light_switch"]
    for f, away in enumerate(places):
        whole.location = (-away - DRIFT * f, 0, 0)
        whole.keyframe_insert("location", frame=f)
        for turn, radius, _ in wheels:
            turn.rotation_euler = (0, -away / radius, 0)
            turn.keyframe_insert("rotation_euler", frame=f)
        for _ in range(4):  # braking pushes the nose down; when it stops the body rocks back and calms down
            turning += (450 * push[f] - angle) * .0052 - turning * .042
            angle += turning
        calm = 1 - smooth((f - brakes - rests * .45) / (rests * .5))
        moves = min(1, 2.5 * speed[f])
        up, tilt = tremble(f, how["shake"] * (.55 * moves + .75 * moves * smooth((f / brakes - .16) / .1)))
        lean(body, pivot, (angle + tilt) * calm, (up - .006 * abs(angle)) * calm, f)
        switch["brake"] = 1 if brakes * .10 < f < brakes + rests - 9 else 0
        switch.keyframe_insert('["brake"]', frame=f)
    steady([whole, body] + [w[0] for w in wheels])
    return len(places)


def shoot(sc, out, kind, i):
    """One picture. It only gets its name when it is whole, so a film that was interrupted can go on."""
    path = f"{out}/{i:03d}.png"
    sc.render.filepath = path + ".part.png"
    begin = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".part.png", path)
    print("FILM", kind, i, f"{time.time() - begin:.1f}s", flush=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    turntable = load(f"{HERE}/turntable.py")
    room, out, kind = turntable.load(a[0]), os.path.abspath(a[1]), a[2]
    slug = next((x[4:] for x in a if x.startswith("car=")), "")
    how = {**STYLES[""], **STYLES.get(slug, {})}
    a = [x for x in a[3:] if "=" not in x]
    frames, samples, width = [int(v) for v in (a + ["96", "48", "1920"][len(a):])[:3]]
    frames = {"park": sum(PARK), "enter": sum(ENTER)}.get(kind, frames)
    todo = range(frames)
    if len(a) > 3:
        todo = range(*[int(v) for v in a[3].split(":")]) if ":" in a[3] else [int(v) for v in a[3].split(",")]
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    room.clear()
    car = [o for o in bpy.data.objects if o.type not in ("CAMERA", "LIGHT")]
    if kind != "clip":
        load(f"{HERE}/showroom.py").cutout(room.MID)
    else:
        room.atelier()
    room.studio.gpu(sc)
    sc.render.use_persistent_data = True
    sc.cycles.samples, sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = samples, True, .02
    sc.cycles.denoiser, sc.cycles.denoising_use_gpu = "OPENIMAGEDENOISE", True
    sc.cycles.film_transparent_glass = kind != "clip"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, width * 9 // 16, 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.camera.data.clip_start, sc.camera.data.clip_end = .02, 200
    if hasattr(room, "CABIN"):
        sc.view_settings.exposure = turntable.EXPOSURE
    if kind == "drive":
        with open(f"{out}/drive.json", "w") as f:
            spots = drive(car, room.MID, turntable.STILL, frames, how)
            json.dump({**spots, "parte": how["stand"], "fumo": [how["stand"] * how.get("late", 0), min(1, how["spin"] / 58)]}, f)
    elif kind == "park":
        park(car, room.MID, turntable.STILL, how)
    elif kind == "enter":
        enter(car, room.MID, turntable.STILL, how)
    else:
        show = load(f"{HERE}/show.py")
        return (show if slug in show.FILMS else load(f"{HERE}/edit.py")).main(sys.modules[__name__], room, out, slug, samples, width, todo if len(a) > 3 else range(5000))
    # nothing above or below the car
    sc.render.use_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = 0, 1, .06, .72
    for i in todo:
        if not os.path.exists(f"{out}/{i:03d}.png"):
            sc.frame_set(i)
            shoot(sc, out, kind, i)


if __name__ == "__main__":
    main()
