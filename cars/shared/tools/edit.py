"""The film with cuts of every car, in the way of the edits people post: cuts on the beat, light signals, flashes, whip pans.

It is what film.py does when it is asked for "clip". All cars share the same tricks and the same beat (150 a minute, 24 pictures),
so any music at that speed fits; each car has a cut of its own in CUTS.

A shot: view, beats, move of the camera, light, lamps.
  light  day, night, sweep (night, with a bar of light that runs over the car), +day or +night (it comes in with a flash)
  lamps  one letter for every quarter of a beat, the last one goes on: x low beams, b brakes too, . off
At most three flashes in any second, so that nobody is harmed by them: see calm()."""
import json
import math
import os

import bpy
from mathutils import Matrix, Vector

BEAT = 24
CUTS = {
    # Light signal in the dark, then round the car in one go
    "porsche-911-gt3-rs": [
        ("front", 3, "push", "night", "....x.x....."), ("headlight", 1, "punch", "night", "xxxx"), ("front34", 3, "orbit+", "+day", "x"),
        ("wheel", 1, "whip+", "day", "x"), ("wing", 1, "whip+", "day", "x"), ("cockpit", 1.5, "push", "day", "x"), ("steering", .5, "punch", "day", "x"),
        ("tail", 2, "snap", "+day", "x"), ("side", 3, "hold", "sweep", "."), ("rear", 2, "push", "night", "..b.bbbb"), ("low", 2, "roll+", "+day", "x"),
        ("headlight", .5, "whip-", "day", "x"), ("wheel", .5, "whip-", "day", "x"), ("wing", 1, "crane", "day", "x"), ("rear34", 2, "orbit-", "day", "b"),
        ("front", 3, "push", "night", "x.x.....x...")],
    # A race start: buttons, brakes, very short cuts
    "ferrari-296-gt3": [
        ("interior-display", 1.5, "push", "day", "."), ("interior-switches", .5, "punch", "day", "."), ("rear", 2, "push", "night", "..b..b.."), ("front", 2, "snap", "+day", "x"),
        ("detail-wheel", .5, "whip+", "day", "x"), ("detail-louvres", .5, "whip+", "day", "x"), ("detail-side-intake", .5, "whip+", "day", "x"), ("detail-wing", .5, "whip+", "day", "x"),
        ("rear34", 2, "orbit+", "day", "b"), ("interior-cockpit", 1, "roll-", "day", "."), ("interior-steering", 1, "punch", "day", "."), ("front34", 3, "crane", "sweep", "."),
        ("detail-nose", 1, "jump", "+day", "x"), ("detail-diffuser", 1, "whip-", "day", "b"), ("detail-engine-cover", 1, "whip-", "day", "x"), ("side", 1, "punch", "day", "x"),
        ("rear34-left", 2, "roll+", "day", "b"), ("detail-headlight", 1, "push", "night", "x..x"), ("front34", 3, "orbit-", "night", "x.......x...")],
    # Slow in the dark first; everything comes at once
    "bmw-m2-cs": [
        ("side", 3, "hold", "sweep", "."), ("detail-badge", 1, "push", "sweep", "."), ("front", 2, "push", "night", "..x.xxxx"), ("front34", 2, "roll+", "+day", "x"),
        ("detail-wheel", 1, "punch", "day", "x"), ("detail-mirror", .5, "whip-", "day", "x"), ("detail-nose", .5, "whip-", "day", "x"), ("interior-seat-back", 1.5, "crane", "day", "."),
        ("interior-steering", .5, "punch", "day", "."), ("rear34", 2, "snap", "+day", "b"), ("detail-exhaust", 1, "jump", "day", "b"), ("detail-headlight", 2, "push", "night", "x.x....."),
        ("high", 2, "orbit+", "+day", "x"), ("detail-wheel-rear", .5, "whip+", "day", "x"), ("detail-tail", .5, "whip+", "day", "b"), ("rear34-left", 2, "orbit-", "day", "b"),
        ("rear", 3, "push", "night", "b.b.....b...")],
    # The parts, one hit each
    "bmw-m2-m-performance": [
        ("detail-headlight", 2, "push", "night", "..x.x..."), ("detail-wing", 1, "whip+", "+day", "x"), ("detail-front-corner", 1, "whip+", "day", "x"), ("detail-exhaust", 1, "punch", "day", "b"),
        ("detail-wheel", 1, "roll-", "day", "x"), ("front34", 2.5, "snap", "+day", "x"), ("interior-cockpit", 1, "push", "day", "."), ("interior-trim", .5, "whip-", "day", "."),
        ("interior-steering", .5, "whip-", "day", "."), ("rear34-left", 3, "orbit+", "sweep", "...........b"), ("detail-wing", 1, "jump", "+day", "x"), ("detail-strap", 1, "punch", "day", "x"),
        ("high", 2, "crane", "day", "x"), ("side", 1, "punch", "day", "x"), ("rear34", 2, "roll+", "day", "b"), ("detail-wheel-rear", 1, "whip-", "day", "x"),
        ("front", 3, "push", "night", "x...x...xxx.")],
    # It winks at whoever is looking
    "bmw-m2": [
        ("front34", 2.5, "push", "night", "..x..x...."), ("front34", 2.5, "orbit-", "+day", "x"), ("detail-nose", 1, "jump", "day", "x"), ("detail-wheel", .5, "whip-", "day", "x"),
        ("detail-wheel-rear", .5, "whip-", "day", "x"), ("rear", 2, "snap", "day", "b"), ("interior-display", 1, "push", "day", "."), ("interior-gear", 1, "punch", "day", "."),
        ("interior-steering", 1, "roll+", "day", "."), ("rear34", 3, "hold", "sweep", "........b..."), ("detail-headlight", 1, "snap", "+day", "x"), ("detail-mirror", 1, "whip+", "day", "x"),
        ("detail-tail", 1, "whip+", "day", "b"), ("side", 2, "punch", "day", "x"), ("high", 2, "orbit+", "day", "x"), ("front", 3, "push", "night", "x.x.......x.")],
    # Japan at night: the bar of light, the gear lever, the engine
    "honda-nsx-r": [
        ("interior-instruments", 1.5, "push", "day", "."), ("interior-gear", .5, "punch", "day", "."), ("side", 3, "hold", "sweep", "..........x."), ("front34", 2, "snap", "+day", "x"),
        ("detail-engine", 1.5, "crane", "day", "x"), ("detail-wheel", .5, "whip+", "day", "x"), ("detail-wing", 1, "whip+", "day", "b"), ("rear", 2, "push", "night", "..b.b..."),
        ("rear34-left", 2, "orbit+", "+day", "b"), ("interior-cockpit", 1, "roll-", "day", "."), ("interior-gear", .5, "whip-", "day", "."), ("detail-badge", .5, "whip-", "day", "x"),
        ("detail-headlight", 1, "jump", "day", "x"), ("front", 2, "roll+", "+day", "x"), ("detail-tail", 1, "punch", "day", "b"), ("rear34", 2, "orbit-", "day", "b"),
        ("front34", 3, "push", "night", "x...x.......")],
    # The revs climb: every cut is shorter than the one before, until it goes
    "honda-s2000-cr": [
        ("interior-instruments", 2, "push", "day", "."), ("rear34", 2, "push", "night", "...b.b.."), ("detail-headlight", 1.5, "roll-", "+day", "x"), ("detail-wheel", 1.5, "punch", "day", "x"),
        ("interior-gear", 1, "whip+", "day", "."), ("detail-tail", 1, "whip+", "day", "b"), ("interior-steering", .5, "whip+", "day", "."), ("front", .5, "whip+", "day", "x"),
        ("detail-wheel", .5, "whip+", "day", "x"), ("interior-instruments", .5, "punch", "day", "."), ("front34", 3, "orbit+", "+day", "x"), ("side", 3, "hold", "sweep", "."),
        ("rear", 2, "snap", "+day", "b"), ("interior-cockpit", 1, "push", "day", "."), ("detail-tail", 1, "jump", "day", "b"), ("rear34-left", 2, "roll+", "day", "b"),
        ("front34", 3, "push", "night", "x.x.........")],
    # The family car gets the same treatment as the others
    "honda-accord-tourer": [
        ("interior-rear-seats", 1.5, "push", "day", "."), ("interior-seats", 1, "crane", "day", "."), ("interior-instruments", .5, "punch", "day", "."), ("front", 2, "push", "night", "..x.x..."),
        ("front34", 2.5, "snap", "+day", "x"), ("detail-headlight", 1, "whip-", "day", "x"), ("detail-wheel", .5, "whip-", "day", "x"), ("side", 1, "whip-", "day", "x"),
        ("interior-cockpit", 1, "roll+", "day", "."), ("interior-gear", 1, "punch", "day", "."), ("rear34", 3, "orbit+", "sweep", "........b..."), ("detail-tail", 1, "jump", "+day", "b"),
        ("interior-steering", 1, "roll-", "day", "."), ("rear34-left", 2, "orbit-", "day", "b"), ("detail-wheel", .5, "whip+", "day", "x"), ("detail-headlight", .5, "whip+", "day", "x"),
        ("front34", 2, "crane", "day", "x"), ("rear", 3, "push", "night", "b.b.....b...")],
}
BLACK = ("honda-s2000-cr", "honda-accord-tourer")  # black paint needs more light at night
# What the first car has no name for
MORE = {"front": ((-6.9, .9, 1.05), (1.0, 0, .66), 92), "rear": ((11.4, .7, 1.15), (4.2, 0, .76), 94), "rear34-left": ((8.9, -4.4, 1.40), (2.65, 0, .70), 52)}


def views(film, room, slug):
    """Every view the scripts of the car know, and the script that has its cabin."""
    close = film.load(f"{os.path.dirname(os.path.abspath(room.__file__))}/closeups.py") if slug.startswith("porsche") else room
    if close is not room:
        return {**MORE, **room.VIEWS["atelier"], **close.DETAIL, **close.CABIN}, close
    known = {**room.VIEWS, **room.CABIN}
    if bpy.data.objects.get("wing") and hasattr(room, "MP_VIEWS"):
        known.update({**room.MP_VIEWS, **room.MP_CABIN})
    if bpy.data.objects.get("trim_tray"):
        known.update(room.CS_CABIN)
    return {k.replace("atelier-", ""): v for k, v in known.items()}, close


def dress(room, close, name):
    """The light of every view, as its own script has it."""
    objects = bpy.data.objects
    inside = name in close.CABIN or name in getattr(room, "CS_CABIN", {}) and bool(objects.get("trim_tray")) or name in getattr(room, "MP_CABIN", {}) and bool(objects.get("wing"))
    key, tail, behind = objects["Key"], objects["Tail"], name.startswith("rear")
    if close is not room:
        close.cabin(inside)
        level = 1.6 if inside else 0
        key.visible_glossy = not behind and name not in ("wing", "tail", "seats")
        tail.hide_render = name in ("seats", "cockpit")
    else:
        room.studio.cabin(inside)
        level = getattr(room, "LIGHTER", {}).get(name, {"interior-instruments": 1.35}.get(name, 1.95) if hasattr(room, "OVER_ENGINE") else 1.22) if inside else .75
        key.visible_glossy = not behind and name not in ("detail-tail", "detail-wing", "detail-diffuser", "detail-engine-cover")
        if objects.get("trim_tray"):
            tail.visible_glossy = name != "detail-badge"
        for o in objects:
            if hasattr(room, "OVER_ENGINE") and o.name.startswith(room.OVER_ENGINE):
                o.hide_render = name == "detail-engine"
            if o.name.startswith("Atelier_ring") and room.MID < 1.5:  # its mirror image would cover the windscreen of the Ferrari
                o.visible_glossy = o.visible_transmission = behind
    return level, inside


def camera(view, move, n, k, take, inside):
    """Where the camera is on picture k of a shot, what it looks at, how it leans, its lens, and how hard the last beat hit."""
    place, target, lens = Vector(view[0]), Vector(view[1]), view[2]
    u, way, small = k / (n - 1), place - target, .35 if inside else 1
    far = way.length
    side, wide, near = way.cross(Vector((0, 0, 1))).normalized(), far * 36 / lens, min(far, 5)
    # Fast at both cuts and slow in between, so that there is time to look
    go = .30 * u + .35 * (1 - (1 - u) ** 5) + .35 * u ** 5 - .5
    hit = math.exp(-(k % BEAT) / 5) if k >= 0 else 0
    kind, sign = move.rstrip("+-"), -1 if move.endswith("-") else 1
    slide = rise = closer = look = roll = 0.
    zoom = 1 + .03 * hit
    if kind == "whip":  # it comes in from one side and leaves through the other
        look = sign * .8 * (max(0, u) ** 7 - max(0, 1 - u) ** 7) * (.6 if inside else 1)
        slide = .16 * go * sign
    elif kind == "orbit":  # only a little on the far side, where the arches stand
        way = Matrix.Rotation(math.radians((16 if place.y < -3 else 46 if far > 4 else 24) * small * go * sign), 3, "Z") @ way
        rise, closer = .05 * go, .10
    elif kind == "push":
        closer = .30 * small
    elif kind == "punch":
        zoom, closer = 1 + .20 * hit, .10 * small
    elif kind == "crane":
        rise, closer = .36 * small, .10 * small
    elif kind == "roll":
        roll, closer = sign * 16 * max(0, 1 - u) ** 3, .22 * small
    elif kind == "jump":
        zoom = (1, 1.32, 1.75)[min(2, max(0, k * 3 // n))]
    elif kind == "snap":
        zoom, closer = 1 - .42 * math.exp(-max(0, k) / 4.5), .08 * small
    else:
        slide = .10
    hand = [sum(w * math.sin(2 * math.pi * q * k / 60 + take * 2.4 + axis * 1.7 + q * 5) for q, w in ((.6, .5), (1.4, .3), (3.1, .16))) for axis in range(2)]
    shake = math.exp(-max(0, k) / 4) * math.sin(k * 2.4 + take)
    tight = .5 if place.y < -3 or far > 10 else 0  # an arch or the wall is right behind the camera: it only comes closer
    at = target + way * (1 - closer * (go + tight) * (1 - .8 * tight) - .06 * tight) + side * (slide * go * near + hand[0] * wide * .005) + Vector((0, 0, rise * go * near + hand[1] * wide * .005))
    to = target + side * (look * wide + shake * wide * .010) + Vector((0, 0, shake * wide * .012))
    at.z = max(at.z, .14)
    return at, to, roll, lens * zoom, math.exp(-max(0, k) / 4)


def lamps(pattern, k):
    """Low beams and brakes, 0 to 1: they come on at once and die a little slower, like a real bulb."""
    low = brake = 0.
    for i in range(k + 1):
        c = pattern[min(len(pattern) - 1, i * 4 // BEAT)]
        low = 1. if c in "xb" else low * .62
        brake = 1. if c == "b" else brake * .62
    return low, brake


def film_of(slug):
    """Every picture of the film: shot, picture of the shot, and its length."""
    return [(s, k, round(shot[1] * BEAT)) for s, shot in enumerate(CUTS[slug]) for k in range(round(shot[1] * BEAT))]


def calm(slug):
    """The most flashes in any second: full screen ones, and the lamps in the dark."""
    starts, at = [], 0
    for _, beats, _, light, pattern in CUTS[slug]:
        n = round(beats * BEAT)
        if light[0] == "+":
            starts.append(at)
        if light in ("night", "sweep"):
            on = [pattern[min(len(pattern) - 1, k * 4 // BEAT)] != "." for k in range(n)]
            starts += [at + k for k in range(n) if on[k] and (k == 0 or not on[k - 1])]
        at += n
    return max(sum(a <= b < a + 60 for b in starts) for a in starts)


def cool():
    """The shine that suits a blue paint under the white lamps of the turn becomes a yellow stain beside a headlamp or in the sun."""
    for m in bpy.data.materials:
        shader = m.node_tree and m.node_tree.nodes.get("Principled BSDF")
        tint = shader and shader.inputs["Specular Tint"]
        if tint and not tint.is_linked and tint.default_value[2] < .3 < tint.default_value[1]:
            r, g, b, a = tint.default_value
            tint.default_value = (.35 * r, g, .95, a)


def glass(sc):
    """Halo round the lamps, and the colours that come apart for a moment when the beat hits."""
    sc.use_nodes = True
    t = sc.node_tree
    t.nodes.clear()
    a, g, d, c = (t.nodes.new(f"CompositorNode{n}") for n in ("RLayers", "Glare", "Lensdist", "Composite"))
    g.glare_type, g.quality = "BLOOM", "HIGH"
    for k, v in (("Threshold", 2.2), ("Strength", .30), ("Size", .5)):
        if k in g.inputs:
            g.inputs[k].default_value = v
    for x, y in ((a, g), (g, d), (d, c)):
        t.links.new(x.outputs[0], y.inputs[0])
    return d


def main(film, room, out, slug, samples, width, todo):
    sc, objects = bpy.context.scene, bpy.data.objects
    pictures, shots = film_of(slug), CUTS[slug]
    if calm(slug) > 3:
        raise SystemExit(f"{slug}: {calm(slug)} flashes in one second")
    known, close = views(film, room, slug)
    missing = {s[0] for s in shots} - set(known)
    if missing:
        raise SystemExit(f"{slug}: no view called {missing}")
    print("CLIP", len(pictures), "pictures", flush=True)
    bar = bpy.data.lights.new("Sweep", "AREA")
    bar.shape, bar.size, bar.size_y, bar.color = "RECTANGLE", .22, 4.6, (.95, .97, 1.)
    sweep = objects.new("Sweep", bar)
    sc.collection.objects.link(sweep)
    sweep.visible_camera = False
    power = {o.data: o.data.energy for o in objects if o.type == "LIGHT" and not o.name.startswith(("Low_beam", "Sweep", "Cabin"))}
    glow = {m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]: 0 for m in bpy.data.materials if m.name.startswith(("Atelier_glow", "Atelier_ring_light"))}
    glow = {s: s.default_value for s in glow}
    lens, night = glass(sc), .16 if slug in BLACK else .07
    # The still picture of the film: the whole car, a moment after the first flash
    best = next(i for i, (s, k, n) in enumerate(pictures) if shots[s][3] == "+day" and shots[s][1] >= 2 and k == n // 2)
    with open(f"{out}/clip.json", "w") as f:
        json.dump({"capa": best - best % 2}, f)
    sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, .6
    switch, cam, before = objects["Light_switch"], sc.camera, None
    cam.animation_data_clear()
    low, high = film.bounds([o for o in objects if o.name.startswith("tyre_")])
    for i in todo:
        if i >= len(pictures) or os.path.exists(f"{out}/{i:03d}.png"):
            continue
        s, k, n = pictures[i]
        name, _, move, light, pattern = shots[s]
        if s != before:
            before, (level, inside) = s, dress(room, close, name)
        dark = light.lstrip("+") != "day"
        for d, v in power.items():
            d.energy = v * (night if dark else 1)
        for q, v in glow.items():
            q.default_value = v * (.16 if dark else 1)
        t = film.smooth(k / (n - 1))
        bar.energy = 330 if light == "sweep" else 0
        sweep.matrix_world = Matrix.Translation((low[0] - 1.6 + (high[0] - low[0] + 3.2) * t, .5, 2.75))
        switch["low_beam"], switch["brake"] = lamps(pattern, k)
        switch.update_tag()
        for f in (1, -1, 0):  # the picture before and the one after, for the blur
            at, to, roll, mm, hit = camera(known[name], move, n, k + f, s, inside)
            turn = ((to - at).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()
            if f != 1:
                turn.make_compatible(first)  # the same turn written another way would blur the whole picture
            cam.location, cam.rotation_euler = at, turn
            first = turn
            cam.keyframe_insert("location", frame=10 + f)
            cam.keyframe_insert("rotation_euler", frame=10 + f)
        sc.frame_set(10)
        cam.data.lens = mm
        cam.data.dof.use_dof = not inside
        cam.data.dof.aperture_fstop, cam.data.dof.focus_distance = 4, (Vector(known[name][1]) - at).length - (0 if known[name][2] > 60 else .1)
        flash = 3.4 * math.exp(-k / 3.2) if light[0] == "+" else 0
        fade = 6 * (1 - film.smooth(i / 20)) + 7 * film.smooth((i - len(pictures) + 26) / 26)
        sc.view_settings.exposure = level + (.55 if dark else 0) + flash - fade
        loose = .05 * hit if light[0] == "+" or move.startswith(("punch", "jump", "snap")) else 0
        lens.mute = loose < .003
        for q in lens.inputs:
            if q.name.startswith("Dispersion"):
                q.default_value = loose
        film.shoot(sc, out, "clip", i)
