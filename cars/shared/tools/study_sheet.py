"""Puts photo, model, outline and half-and-half in one sheet per view. Number plates are blurred.

python cars/shared/tools/study_sheet.py marks.json photos_dir renders_dir out_dir      photos_dir holds <view>.png"""
import json
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

marks, photos, renders, out = sys.argv[1:]
W, GAP, BAR = 960, 8, 34
font = ImageFont.truetype("arial.ttf", 18)
for k, q in json.load(open(marks, encoding="utf-8")).items():
    photo = Image.open(f"{photos}/{k}.png").convert("RGB")
    for b in q.get("blur", []):
        photo.paste(photo.crop(b).filter(ImageFilter.GaussianBlur(14)), b[:2])
    render, cut = Image.open(f"{renders}/{k}_render.png").convert("RGB"), Image.open(f"{renders}/{k}_mask.png").convert("RGBA")
    flat = Image.new("RGB", cut.size, (150, 150, 150))
    flat.paste(cut, mask=cut.split()[3])
    edge = flat.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 45 else 0)
    ImageDraw.Draw(edge).rectangle((0, 0, edge.width - 1, edge.height - 1), outline=0, width=2)
    line = photo.copy()
    line.paste((255, 0, 200), mask=edge)
    half, m = photo.copy(), photo.width // 2
    half.paste(render.crop((m, 0, photo.width, photo.height)), (m, 0))
    ImageDraw.Draw(half).line((m, 0, m, photo.height), fill=(230, 205, 160), width=3)
    h = W * photo.height // photo.width
    sheet = Image.new("RGB", (2 * W + GAP, 2 * (h + BAR) + GAP), (14, 13, 12))
    d = ImageDraw.Draw(sheet)
    for i, (im, name) in enumerate(((photo, "Fotografia do carro real"), (render, "O nosso modelo, visto do mesmo ponto"), (line, "Linhas do modelo por cima da fotografia"), (half, "Metade fotografia, metade modelo"))):
        x, y = i % 2 * (W + GAP), i // 2 * (h + BAR + GAP)
        sheet.paste(im.resize((W, h), Image.LANCZOS), (x, y))
        d.text((x + 10, y + h + 6), name, font=font, fill=(222, 212, 196))
    sheet.save(f"{out}/{k}.jpg", quality=88, optimize=True)
