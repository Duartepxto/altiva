"""Puts numbered pictures together as a video of 60 pictures a second, or 30 while only every other picture is there. A clip.json
next to the pictures may name another speed ("fps").

blender -b --factory-startup -P cars/shared/tools/video.py -- <dir> <out.webm|out.mp4> clear|opaque|drag

blender -b --factory-startup -P cars/shared/tools/video.py -- <film.mp4> <out.mp4> small

clear   VP9 with transparency        opaque  H.264, which every browser plays        drag  H.264 in which every picture stands alone, to go back and forth in it
small   the same film for phones, 1280 wide and much lighter"""
import json
import os
import sys

import bpy

folder, out, see = sys.argv[sys.argv.index("--") + 1:]
folder = os.path.abspath(folder)
small = see == "small"
names = [] if small else sorted(f for f in os.listdir(folder) if f.endswith(".png") and ".part" not in f)
sc = bpy.context.scene
strips = sc.sequence_editor_create().sequences
strip = strips.new_movie("film", os.path.abspath(folder), 1, 1) if small else strips.new_image("film", os.path.join(folder, names[0]), 1, 1)
for n in names[1:]:
    strip.elements.append(n)
strip.blend_type = "REPLACE"
sc.frame_start, sc.frame_end = 1, strip.frame_final_duration if small else len(names)
r = sc.render
r.fps, r.resolution_percentage = 30 if len(names) > 1 and all(int(n[:-4]) % 2 == 0 for n in names) else 60, 100
if os.path.exists(f"{folder}/clip.json"):
    with open(f"{folder}/clip.json") as j:
        r.fps = json.load(j).get("fps", r.fps)
r.resolution_x, r.resolution_y = strip.elements[0].orig_width, strip.elements[0].orig_height
if small:
    r.fps, r.resolution_x, r.resolution_y = round(strip.fps), 1280, 720
    strip.transform.scale_x = strip.transform.scale_y = 1280 / strip.elements[0].orig_width
sc.view_settings.view_transform = "Standard"  # the pictures are finished: no look on top
r.image_settings.file_format = "FFMPEG"
f = r.ffmpeg
f.format, f.codec = ("WEBM", "WEBM") if see == "clear" else ("MPEG4", "H264")
f.constant_rate_factor, f.ffmpeg_preset = "HIGH" if see == "clear" else "PERC_LOSSLESS", "GOOD" if see == "clear" else "BEST"
if small or see == "drag":
    f.constant_rate_factor, f.ffmpeg_preset = "MEDIUM", "GOOD"
f.gopsize, f.audio_codec = 1 if see == "drag" else 30, "NONE"
r.image_settings.color_mode = "RGBA" if see == "clear" else "RGB"  # only once the codec can carry it
r.filepath, r.use_file_extension = os.path.abspath(out), False
bpy.ops.render.render(animation=True)
