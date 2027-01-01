"""A Blender file to watch: the car comes in, brakes, and then its film plays, all on one timeline. Press space.

blender -b car.blend -P cars/shared/tools/watch.py -- <atelier script> <out.blend> car=<slug>

Every lamp, the camera and the car get keyframes, taken from film.py and show.py, so it is the same film as on the site.
The model it starts from is never changed. The entrance takes ENTER / 2 frames, because the film has 30 pictures a second and the
entrance has 60. The file opens in Eevee, which plays at once; for the quality of the site, change the render engine to Cycles."""
import os
import sys
import tempfile

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film  # noqa: E402

LAST = {}


def key(owner, path, frame):
    """A keyframe only when the value is another one: they all hold until the next."""
    value = owner.path_resolve(path)
    value = tuple(value) if hasattr(value, "__len__") else value
    if LAST.get((owner, path)) != value:
        LAST[owner, path] = value
        owner.keyframe_insert(path, frame=frame)


def curves(action):
    """Every curve of an action: an object and its data share one, each with its own slot, and action.fcurves only has the first."""
    return [c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]


def hold(owner):
    for curve in curves(owner.animation_data.action):
        for k in curve.keyframe_points:
            k.interpolation = "CONSTANT"


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    room, out = film.load(f"{HERE}/turntable.py").load(a[0]), os.path.abspath(a[1])
    slug = next(x[4:] for x in a if x.startswith("car="))
    still = film.load(f"{HERE}/turntable.py").STILL
    show = film.load(f"{HERE}/show.py")
    sc, objects = bpy.context.scene, bpy.data.objects
    room.clear()
    car = [o for o in objects if o.type not in ("CAMERA", "LIGHT")]
    room.atelier()
    sc.view_settings.look = "AgX - Medium High Contrast"
    cam, switch = sc.camera, objects["Light_switch"]
    cam.data.clip_start, cam.data.clip_end = .02, 200

    entrance = film.enter(car, room.MID, still, {**film.STYLES[""], **film.STYLES.get(slug, {})})
    first = entrance // 2 + 1  # where the film begins
    for action in bpy.data.actions:
        for curve in curves(action):
            for k in curve.keyframe_points:
                k.co.x = k.co.x / 2 + 1
            curve.update()
    sc.frame_set(first)
    bpy.context.view_layer.update()
    place, turn, shift = cam.location.copy(), cam.rotation_euler.copy(), (cam.data.shift_x, cam.data.shift_y)
    glow = [m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"] for m in bpy.data.materials if m.name.startswith(("Atelier_glow", "Atelier_ring_light"))]
    air = sc.world.node_tree.nodes["Background"].inputs[1]

    def record(frame):
        for o in objects:
            if o.type == "LIGHT" and not o.name.startswith(("Low_beam", "Cabin")):
                key(o.data, "energy", frame)
        bar = objects.get("Show_bar")
        if bar:
            bar.hide_viewport = bar.hide_render
            for path in ("location", "hide_render", "hide_viewport"):
                key(bar, path, frame)
        for socket in glow + [air]:
            key(socket, "default_value", frame)
        for path in ("location", "rotation_euler"):
            key(cam, path, frame)
        for path in ("lens", "shift_x", "shift_y", "dof.use_dof", "dof.aperture_fstop", "dof.focus_distance"):
            key(cam.data, path, frame)
        key(sc, "view_settings.exposure", frame)
        for name in ("low_beam", "brake"):
            key(switch, f'["{name}"]', frame)

    class Recorder:
        """Stands in for film.py: where that would take a picture, this writes the keyframes down."""
        bounds, smooth = staticmethod(film.bounds), staticmethod(film.smooth)
        load = staticmethod(film.load)

        @staticmethod
        def shoot(_, __, ___, i):
            for o in objects:  # a hidden lamp has no energy, so that Eevee shows the same
                if o.type == "LIGHT" and o.hide_render and o.name != "Show_bar":
                    o.data.energy = 0
                    o.hide_render = False
            record(first + i)

    # The entrance: the room with everything lit
    before = cam.data.lens
    switch["low_beam"] = 0.
    key(switch, '["low_beam"]', 1)
    record(1)
    LAST.clear()
    cam.data.shift_x = cam.data.shift_y = 0
    total = len(show.pictures(slug))
    show.main(Recorder, room, tempfile.mkdtemp(), slug, 64, 1920, range(total))
    # show.py clears the camera before it begins, and its own lamps did not exist in the entrance
    LAST.clear()
    for o in objects:
        if o.name.startswith("Show_") and o.type == "LIGHT":
            o.data.energy = 0 if o.name != "Show_bar" else o.data.energy
            o.hide_render = o.hide_viewport = o.name == "Show_bar"
            if o.name == "Show_bar":
                key(o, "hide_render", 1), key(o, "hide_viewport", 1)
            else:
                key(o.data, "energy", 1)
    cam.location, cam.rotation_euler = place, turn
    cam.data.lens, cam.data.shift_x, cam.data.shift_y, cam.data.dof.use_dof = before, *shift, False
    for path in ("location", "rotation_euler"):
        cam.keyframe_insert(path, frame=1)
    for path in ("lens", "shift_x", "shift_y", "dof.use_dof"):
        cam.data.keyframe_insert(path, frame=1)
    for owner in {o for o in [cam, cam.data, sc, switch, objects["Show_bar"], sc.world.node_tree]} | {o.data for o in objects if o.type == "LIGHT"} | {s.id_data for s in glow}:
        if owner.animation_data and owner.animation_data.action:
            hold(owner)

    for m in bpy.data.materials:  # Eevee shows what is behind the glass only when it is told to
        shader = m.node_tree and m.node_tree.nodes.get("Principled BSDF")
        if shader and shader.inputs["Transmission Weight"].default_value > .3:
            m.use_raytrace_refraction = True
    sc.timeline_markers.new("Entrada", frame=1)
    sc.timeline_markers.new("Filme", frame=first)
    sc.frame_start, sc.frame_end, sc.render.fps = 1, first + total - 1, 30
    sc.sync_mode = "FRAME_DROP"  # the right speed matters more than every picture
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.use_raytracing, sc.eevee.taa_samples = True, 8
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
    sc.render.film_transparent = False
    sc.render.use_border = False
    sc.cycles.samples, sc.cycles.use_denoising = 128, True
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.type, space.overlay.show_overlays, space.show_gizmo = "RENDERED", False, False
                space.region_3d.view_perspective = "CAMERA"
    sc.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
    print("WATCH", out, sc.frame_end, "frames", flush=True)


if __name__ == "__main__":
    main()
