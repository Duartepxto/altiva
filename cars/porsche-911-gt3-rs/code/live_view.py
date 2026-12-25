"""Run in the Blender window: reloads the open file when the build script saves it.

It never reloads over unsaved changes made by hand.
"""
import os
import bpy

seen = {"t": os.path.getmtime(bpy.data.filepath)}


def frame():
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.shading.type = "MATERIAL"
                space.overlay.show_overlays = False
                space.region_3d.view_perspective = "CAMERA"


def check():
    path = bpy.data.filepath
    if path and os.path.exists(path):
        t = os.path.getmtime(path)
        if t != seen["t"] and not bpy.data.is_dirty:
            seen["t"] = t
            bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
            frame()
    return 2.0


bpy.app.timers.register(frame, first_interval=1)
bpy.app.timers.register(check, first_interval=3, persistent=True)
