"""Turns the finished PNG pictures into the ones the site loads.

python cars/shared/tools/pictures.py <slug> <site/public/carros> [show=<dir>] [cut=<dir>] [card=<dir>] [profile=<png>]

show   the configurator: <dir>/<paint>/turn and <dir>/<paint>/close, with small ones for the buttons
cut    the car alone, from the four sides
profile  the big side view that opens the page of the car
card   the short walk of the camera on the car's page

python cars/shared/tools/pictures.py emblems <site/public/marcas> from=<dir>    the brand emblems, in colour and as a relief
python cars/shared/tools/pictures.py pages <site/public/carros>    the pictures of every presentation page, from data/carros.json"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageChops, ImageFilter


def save(src, dst, width, quality):
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
        return
    im = Image.open(src).convert("RGB")
    if im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, quality=quality, method=6)


SIDES = {"000": "lado", "022": "frente-lado", "036": "frente", "108": "traseira"}
CABIN = ("cockpit", "steering", "seats", "console")


def cut(src, dst):
    """Same frame for every car, so they keep their real proportions. The far end of the shadow is faded out."""
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
        return
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    im = im.crop((round(w * .06), round(h * .20), round(w * .94), round(h * .84)))
    im.putalpha(im.getchannel("A").point(lambda v: max(0, round((v - 64) * 255 / 191))))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS).save(dst, quality=84, method=6)


def profile(src, dst):
    """The side view with the shadow fading out before the picture ends."""
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    a = im.getchannel("A").point(lambda v: max(0, round((v - 40) * 255 / 215)))
    fade = Image.new("L", (w, 1))
    fade.putdata([round(255 * min(1, x / (w * .035), (w - 1 - x) / (w * .035))) for x in range(w)])
    low = Image.new("L", (1, h))
    low.putdata([round(255 * min(1, (h - 1 - y) / (h * .12))) for y in range(h)])
    im.putalpha(ImageChops.multiply(ImageChops.multiply(a, fade.resize((w, h))), low.resize((w, h))))
    im = im.crop((0, round(h * .07), w, h))
    im.resize((2560, round(im.height * 2560 / w)), Image.LANCZOS).save(dst, quality=88, method=6)


def emblems(folder, out):
    os.makedirs(out, exist_ok=True)
    for f in sorted(os.listdir(folder)):
        im, dst = Image.open(f"{folder}/{f}"), f"{out}/{f[:-4]}.webp"
        if f.endswith("-relevo.png"):
            # The wall itself becomes white, so only the relief is left when the page multiplies it over a colour
            im = im.convert("L")
            w, h = im.size
            corners = Image.new("L", (2, 2))
            corners.putdata([im.crop((x, y, x + 40, y + 40)).resize((1, 1), Image.BOX).getpixel((0, 0)) for y in (0, h - 40) for x in (0, w - 40)])
            wall = corners.resize((w * 2, h * 2), Image.BILINEAR).crop((w // 2, h // 2, w // 2 + w, h // 2 + h))
            im = Image.frombytes("L", (w, h), bytes(min(255, a * 255 // max(1, b)) for a, b in zip(im.tobytes(), wall.tobytes())))
            edge = Image.new("L", (w, h), 0)
            edge.paste(255, (w // 12, h // 12, w - w // 12, h - h // 12))
            im = Image.composite(im, Image.new("L", (w, h), 255), edge.filter(ImageFilter.GaussianBlur(w // 30)))
            im.resize((1200, 1200), Image.LANCZOS).convert("RGB").save(dst, quality=84, method=6)
        else:
            im = im.crop(im.getchannel("A").getbbox())
            im.thumbnail((900, 900), Image.LANCZOS)
            im.save(dst, quality=90, method=6)


RENDERED = 144  # steps of a full turn as rendered; a car can use fewer, evenly spaced


def show(folder, out):
    car = next(c for c in json.load(open("data/carros.json", encoding="utf8"))["carros"] if out.endswith(c["slug"]))
    gap = RENDERED // car["volta"]["passos"]
    ready = {o["id"] for c in car["categorias"] if c["id"] == "pintura" for o in c["opcoes"] if o.get("pronta")}
    jobs = []
    for paint in sorted(ready):
        for f in sorted(os.listdir(f"{folder}/{paint}/turn")):
            if f.endswith(".png") and ".part" not in f and int(f[:-4]) % gap == 0:
                n = int(f[:-4]) // gap
                jobs.append((f"{folder}/{paint}/turn/{f}", f"{out}/{paint}/volta/{n}.webp", 1920, 78))
        for f in sorted(os.listdir(f"{folder}/{paint}/close")):
            if f.endswith(".png") and ".part" not in f:
                n = f[:-4]
                name = f"{out}/interior/{n}" if n in CABIN else f"{out}/{paint}/{n}"
                jobs += [(f"{folder}/{paint}/close/{f}", name + ".webp", 1920, 82), (f"{folder}/{paint}/close/{f}", name + "-p.webp", 480, 76)]
    return jobs


def pages(site):
    jobs = []
    for car in json.load(open("data/carros.json", encoding="utf8"))["carros"]:
        names = {"atelier-side", "atelier-rear34", *(h["imagem"] for h in car["destaques"]), *(g["id"] for g in car["galeria"])}
        jobs += [(f"{car['fonte']}/{n}.jpg", f"{site}/{car['slug']}/pagina/{n}.webp", 1600, 80) for n in sorted(names)]
    return jobs


def main():
    slug, site = sys.argv[1:3]
    jobs = pages(site) if slug == "pages" else []
    out = f"{site}/{slug}"
    for a in sys.argv[3:]:
        kind, src = a.split("=", 1)
        if kind == "show":
            jobs += show(src, out)
        elif kind == "cut":
            for n, side in SIDES.items():
                cut(f"{src}/{n}.png", f"{out}/recorte/{side}.webp")
        elif kind == "profile":
            profile(src, f"{out}/perfil.webp")
        elif kind == "from":
            emblems(src, site)
        elif kind == "card":
            jobs += [(f"{src}/{f}", f"{out}/catalogo/{i}.webp", 1440, 76) for i, f in enumerate(sorted(f for f in os.listdir(src) if f.endswith(".png")))]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda j: save(*j), jobs))
    print(slug, len(jobs), "pictures")


main()
