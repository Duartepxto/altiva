"""The presentation film of a car: a camera that hardly moves, the car always in the middle, and lights that do the cutting.

It is what film.py does when it is asked for "clip" and the car has a film here; a car without one gets the older kind in edit.py.

A shot: view, beats, move, cues, lamps.
  move   push or pull (closer or away), left or right (a slow slide round the car), still,
         back (the end: from close by to the whole car, slower and slower until it stops). Always slow, never by hand.
  cues   what is lit and when, in beats: "rim0 key1.5 -rim3" has the light from behind from the start, the main light from
         1.5 and no light from behind after 3. Groups: see GROUPS; "bar" is a strip of light that runs over the car once.
  lamps  one letter for every half beat, the last one goes on: x low beams, b brakes too, . off
A beat has 24 pictures, at 30 a second. No shot blinks: a lamp that comes on stays on for a while."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edit  # noqa: E402

BEAT = 24
FILMS = {
    # Its own lamps first, then three lamps overhead, one after the other. At the end the camera
    # goes back slowly until the whole car shows, with everything lit, and rests there
    "porsche-911-gt3-rs": [
        ("front", 3.5, "push", "rim:2.2", "..xxxxx"),
        ("front34", 4.5, "left", "spot1:.4 spot2:1.2 spot3:2 side:2.8", "x"),
        ("side", 4.5, "still", "rim:0 bar:0", "."),
        ("headlight", 2.5, "push", "spot1:0 nose:1.2", ".x"),
        ("wheel", 2, "right", "side:0 key:.8", "x"),
        ("tail", 2.5, "right", "rim:.2 tail:1", "x"),
        ("rear", 3.5, "push", "rim:1.8", "..bbbbbb"),
        ("rear34", 3.5, "right", "rim:0 tail:.4 key:1 room:1.6", "b"),
        ("front34", 8, "back", "all:0", "x")],
    # Waiting in the pits: the wing first, then the whole car under the lamps
    "ferrari-296-gt3": [
        ("rear", 3, "push", "rim:0 tail:1", ".bbbbb"),
        ("detail-wing", 2.5, "right", "rim:0 tail:.3 key:1", "."),
        ("side", 4, "still", "rim:0 bar:0", "."),
        ("detail-wheel", 2, "right", "side:0 key:.8", "x"),
        ("detail-louvres", 2.5, "left", "key:0 nose:.8", "x"),
        ("front", 3.5, "push", "rim:0 spot1:1.4 side:2.2", "..xxxxx"),
        ("rear34", 3.5, "right", "rim:0 tail:.4 key:1 room:1.6", "b"),
        ("front34", 8, "back", "all:0", "x")],
    # The lamps of the car, then the light runs over it
    "bmw-m2-cs": [
        ("front", 3.5, "push", "rim:0 spot1:1 side:2", ".xxxxxx"),
        ("detail-headlight", 2.5, "right", "spot1:0 nose:1", "x"),
        ("side", 4, "still", "rim:0 bar:0", "."),
        ("detail-wheel", 2, "right", "side:0 key:.8", "x"),
        ("detail-exhaust", 2.5, "push", "rim:0 tail:.2", ".b"),
        ("rear", 3, "push", "rim:0 tail:.8 room:1.6", ".bbbbb"),
        ("front34", 4, "left", "spot1:.4 spot2:1.2 spot3:2 side:2.6", "x"),
        ("front34", 8, "back", "all:0", "x")],
    # From behind to the front, with the engine in the middle
    "honda-nsx-r": [
        ("rear34", 3.5, "right", "rim:0 tail:.8 room:2", ".bbbbbb"),
        ("detail-wing", 2.5, "right", "rim:0 tail:.4 key:1.2", "."),
        ("detail-engine", 2.5, "push", "rim:0 spot3:.4 key:1", "."),
        ("side", 4, "still", "rim:0 bar:0", "."),
        ("detail-wheel", 2, "right", "side:0 key:.8", "x"),
        ("detail-headlight", 2.5, "push", "spot1:0 nose:1.2", ".x"),
        ("front", 3.5, "push", "rim:0 spot1:.6 side:1.8", "x"),
        ("front34", 8, "back", "all:0", "x")],
    # The parts first, the car afterwards
    "bmw-m2-m-performance": [
        ("detail-front-corner", 2.5, "push", "spot1:0 nose:1", ".x"),
        ("detail-wing", 2.5, "right", "rim:0 tail:.4 key:1.2", "."),
        ("detail-exhaust", 2.5, "push", "rim:0 tail:.8", ".b"),
        ("side", 4, "still", "rim:0 bar:0", "."),
        ("detail-wheel", 2, "right", "side:0 key:.8", "x"),
        ("front", 3.5, "push", "rim:0 spot1:.8 side:2", "..xxxxx"),
        ("rear34", 3.5, "right", "rim:0 tail:.4 key:1 room:1.6", "b"),
        ("front34", 8, "back", "all:0", "x")],
    # A black car: the light draws its outline before anything else
    "honda-s2000-cr": [
        ("side", 4, "still", "rim:0 bar:0", "."),
        ("detail-headlight", 2.5, "push", "spot1:0 nose:1.2", ".x"),
        ("front", 3.5, "push", "rim:0 spot1:.6 side:1.8", "x"),
        ("detail-wheel", 2, "right", "side:0 key:.8", "x"),
        ("rear", 3, "push", "rim:0 tail:.6 room:1.4", ".bbbbb"),
        ("detail-tail", 2.5, "right", "rim:.2 tail:1", "b"),
        ("front34", 4, "left", "spot1:.1 spot3:.8 side:1.6 room:2.4", "x"),
        ("front34", 8, "back", "all:0", "x")],
    # The calmest one: longer shots and more of the room
    "honda-accord-tourer": [
        ("front34", 4.5, "left", "spot1:.2 spot2:1.2 spot3:2 side:2.8", ".xxxxxxxx"),
        ("detail-headlight", 3, "right", "spot1:0 nose:1", "x"),
        ("side", 4.5, "still", "rim:0 bar:0", "."),
        ("detail-wheel", 2, "right", "side:0 key:.8", "x"),
        ("detail-tail", 3, "right", "rim:.2 tail:1", "x"),
        ("rear34", 4, "right", "rim:0 tail:.4 key:1 room:1.6", "b"),
        ("front34", 8, "back", "all:0", "x")],
}
GROUPS = {"key": ("Key",), "side": ("Side",), "nose": ("Nose",), "tail": ("Tail", "Tail_low"), "rim": ("Rim",), "room": ("Wall_",), "spot1": ("Show_1",), "spot2": ("Show_2",), "spot3": ("Show_3",)}

# The lamps from above and in front are for the blue of the GT3 RS: red and white would lose their colour under them and black would turn grey
SOFT = {"ferrari-296-gt3": .28, "honda-nsx-r": .28, "bmw-m2-m-performance": .3, "bmw-m2-cs": .55, "honda-s2000-cr": .6, "honda-accord-tourer": .6}


def level(cues, group, k):
    """How far a group is lit on picture k, 0 to 1. It comes on quickly, as a lamp does, and dies more slowly."""
    v = 0.
    for cue in cues.split():
        name, at = cue.lstrip("-").split(":")
        if name in (group, "all") and (name != "all" or not group.startswith("spot")):
            t = (k - float(at) * BEAT)
            if cue[0] == "-":
                v *= 1 if t < 0 else math.exp(-t / 5)
            elif t >= 0:
                v = 1 if at == "0" else 1 - math.exp(-(t + 1) / 3)
    return v if v > .004 else 0.


def lamps(pattern, k):
    low = brake = 0.
    for i in range(k + 1):
        c = pattern[min(len(pattern) - 1, i * 2 // BEAT)]
        low += ((1. if c in "xb" else 0.) - low) * (.45 if c in "xb" else .25)
        brake += ((1. if c == "b" else 0.) - brake) * (.6 if c == "b" else .3)
    return low, brake


def pictures(slug):
    return [(s, k, round(shot[1] * BEAT)) for s, shot in enumerate(FILMS[slug]) for k in range(round(shot[1] * BEAT))]


def camera(view, move, k, n, inside):
    """An even, slow move. The place it looks at stays where it is, so the car stays in the middle."""
    place, target, lens = Vector(view[0]), Vector(view[1]), view[2]
    way, u = place - target, k / (n - 1) - .5
    much = n / BEAT / 4  # the same speed in a short shot and in a long one
    if move in ("left", "right"):
        turn = (5 if inside or way.length > 4 else 7) * much * u * (1 if move == "left" else -1)
        way = Matrix.Rotation(math.radians(turn), 3, "Z") @ way
    elif move == "back":
        t = min(1, k / (n - 1) / .92)  # the last moments stand still
        way = way * (.58 + .47 * (1 - (1 - t) ** 2.4 * (1 + 1.4 * t)))
    elif move != "still":
        way = way * (1 - (.07 if not inside else .05) * much * u * (1 if move == "push" else -1))
    return target + way, target, lens


def main(film, room, out, slug, samples, width, todo):
    sc, objects = bpy.context.scene, bpy.data.objects
    shots, every = FILMS[slug], pictures(slug)
    known, close = edit.views(film, room, slug)
    missing = {s[0] for s in shots} - set(known)
    if missing:
        raise SystemExit(f"{slug}: no view called {missing}")
    print("CLIP", len(every), "pictures", flush=True)
    low, high = film.bounds([o for o in objects if o.name.startswith("tyre_")])
    long = high[0] - low[0]
    for i, x in enumerate((low[0] + .1, (low[0] + high[0]) / 2, high[0] - .1)):  # three lamps in a row over the car
        room.area(f"Show_{i + 1}", (x, .25, 3.3), (x, 0, .5), 1.5, .9, 95, (.96, .98, 1.), hidden=True)
        objects[f"Show_{i + 1}"].data.spread = math.radians(75)
    room.area("Show_bar", (0, .5, 2.75), (0, .5, 0), .22, 4.6, 330, (.95, .97, 1.), hidden=True)
    bar = objects["Show_bar"]
    bar.rotation_euler = (0, 0, 0)
    lights = [o for o in objects if o.type == "LIGHT" and not o.name.startswith(("Low_beam", "Cabin", "Show_bar"))]
    power = {o.name: o.data.energy for o in lights}
    group = {n: next((g for g, starts in GROUPS.items() if n.startswith(starts)), None) for n in power}
    lost = [n for n, g in group.items() if not g]
    if lost:
        print("CLIP lights without a group stay off:", lost, flush=True)
    glow = {m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]: 0 for m in bpy.data.materials if m.name.startswith(("Atelier_glow", "Atelier_ring_light"))}
    glow = {s: s.default_value for s in glow}
    halo, world = edit.glass(sc), sc.world.node_tree.nodes["Background"].inputs[1]
    halo.mute, air = True, world.default_value
    ends = shots[-1][2] == "back"
    with open(f"{out}/clip.json", "w") as f:
        json.dump({"capa": len(every) - 1 if ends else len(every) // 2, "fps": 30}, f)
    for n in ("Rim", "Tail", "Tail_low"):  # gold light would turn blue paint green in the dark, where nothing else balances it
        if n in objects:
            objects[n].data.color = (.93, .96, 1.)
    edit.cool()  # the same goes for the paint
    # As careful as the photographs
    sc.cycles.adaptive_threshold = .01
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.transparent_max_bounces = 16, 8, 24
    sc.render.use_motion_blur = False  # nothing moves fast enough
    switch, cam, before = objects["Light_switch"], sc.camera, None
    cam.animation_data_clear()
    for i in todo:
        if i >= len(every) or os.path.exists(f"{out}/{i:03d}.png"):
            continue
        s, k, n = every[i]
        name, _, move, cues, pattern = shots[s]
        if s != before:
            before, (exposure, inside) = s, edit.dress(room, close, name)
        for o in lights:
            soft = SOFT.get(slug, 1) if group[o.name] in ("spot1", "spot2", "spot3", "nose") else 1
            o.data.energy = power[o.name] * soft * level(cues, group[o.name], k) if group[o.name] else 0
            o.hide_render = o.data.energy == 0
        lit_room = level(cues, "room", k)
        for q, v in glow.items():
            q.default_value = v * lit_room
        world.default_value = air * (.15 + .85 * lit_room)
        runs = "bar:" in cues
        bar.hide_render = not runs
        bar.location.x = low[0] - 1.5 + (long + 3.) * k / (n - 1)
        if inside:  # the cabin has soft lamps of its own; the room outside stays dark
            sc.view_settings.exposure = exposure - 7 * (1 - level(cues, "cabin", k))
        else:
            sc.view_settings.exposure = exposure + .25 * (1 - lit_room)
        switch["low_beam"], switch["brake"] = lamps(pattern, k)
        switch.update_tag()
        at, to, mm = camera(known[name], move, k, n, inside)
        cam.location, cam.rotation_euler, cam.data.lens = at, (to - at).to_track_quat("-Z", "Y").to_euler(), mm
        cam.data.dof.use_dof = not inside
        cam.data.dof.aperture_fstop, cam.data.dof.focus_distance = 5.6, (to - at).length - (0 if mm > 60 else .1)
        if not ends:
            sc.view_settings.exposure -= 9 * film.smooth((i - len(every) + 14) / 14)
        film.shoot(sc, out, "clip", i)
