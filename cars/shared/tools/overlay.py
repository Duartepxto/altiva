"""Lays the outlines of the model over the reference views. References stay outside the repository.

python overlay.py renders_dir references_dir crop,crop sheet.jpg
"""
import sys

from PIL import Image, ImageFilter

renders, refs, crops, out = sys.argv[1:]
W, rows = 1000, []
for k in crops.split(","):
    m = Image.open(f"{renders}/m{k}.png").convert("RGBA")
    photo = Image.open(f"{refs}/{k}.png").convert("RGB").resize(m.size)
    model = Image.new("RGB", m.size, (150, 150, 150))
    model.paste(m, mask=m.split()[3])
    edges = model.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 42 else 0)
    photo.paste((255, 0, 200), mask=edges)
    rows.append((photo, model))
h = W * rows[0][0].height // rows[0][0].width
sheet = Image.new("RGB", (2 * W, h * len(rows)))
for i, pair in enumerate(rows):
    for j, im in enumerate(pair):
        sheet.paste(im.resize((W, h)), (W * j, h * i))
sheet.save(out)
