"""Turns the finished PNG pictures into the ones the site loads.

python cars/shared/tools/pictures.py <slug> <site/public/carros> [show=<dir>] [cut=<dir>] [card=<dir>] [profile=<png>] [wheels=<dir>] [nose=<dir>]

show   the configurator: <dir>/<paint>/turn and <dir>/<paint>/close, with small ones for the buttons
cut    the car alone, from the four sides
profile  the big side view that opens the page of the car
wheels  the two wheels in every position of a turn, one sheet each (turntable.py with spin=60). Prints where they are
nose   the car turning from its nose to three quarters, steps 36 to 22 of cut
card   the short walk of the camera on the car's page

python cars/shared/tools/pictures.py smoke <site/public> <dir>    the smoke of the tyres (smoke.py)
python cars/shared/tools/pictures.py pages <site/public/carros>    the pictures of every presentation page, from data/carros.json"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageChops, ImageDraw, ImageFilter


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


def cut(src, dst, width=1400, quality=84):
    """Same frame for every car, so they keep their real proportions. The far end of the shadow is faded out."""
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
        return
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    im = im.crop((round(w * .06), round(h * .20), round(w * .94), round(h * .84)))
    im.putalpha(im.getchannel("A").point(lambda v: max(0, round((v - 64) * 255 / 191))))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(dst, quality=quality, method=6)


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


def wheels(folder, out):
    """Two sheets of 10 x 6 round pictures. Their edge is soft and lies inside the tyre, which looks the same at any angle."""
    os.makedirs(f"{out}/rodas", exist_ok=True)
    places, cell, inside, where = json.load(open(f"{folder}/wheels.json")), 256, .965, {}
    for end, name in (("FR", "frente"), ("RR", "tras")):
        sheet = Image.new("RGBA", (cell * 10, cell * 6))
        big = Image.new("L", (cell * 4, cell * 4))
        ImageDraw.Draw(big).ellipse((10, 10, cell * 4 - 11, cell * 4 - 11), fill=255)
        mask = big.resize((cell, cell), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
        for i in range(60):
            im = Image.open(f"{folder}/{i:03d}.png")
            w, h = im.size
            x, y, r = places[end][0] * w, places[end][1] * h, places[end][2] * w * inside
            one = im.convert("RGBA").resize((cell, cell), Image.LANCZOS, box=(x - r, y - r, x + r, y + r))
            one.putalpha(mask)
            sheet.paste(one, (i % 10 * cell, i // 10 * cell))
        sheet.save(f"{out}/rodas/{name}.webp", quality=82, method=6)
        where[name] = [round(places[end][0], 5), round((places[end][1] - .07) * h / w, 5), round(places[end][2] * inside, 5)]
    print(json.dumps({"rodas": where}))


def nose(folder, out):
    """The same frame as cut, a little smaller."""
    os.makedirs(f"{out}/giro", exist_ok=True)

    def one(i):
        cut(f"{folder}/{36 - i:03d}.png", f"{out}/giro/{i}.webp", 1120, 80)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, range(15)))


def smoke(site, folder):
    os.makedirs(f"{site}/fumo", exist_ok=True)

    def one(i):
        im = Image.open(f"{folder}/{i:02d}.png").convert("RGBA")
        w, h = im.size
        fade = Image.new("L", (w, h), 255)  # nothing ends in a straight line
        draw = ImageDraw.Draw(fade)
        for k in range(round(h * .16)):
            draw.line((0, k, w, k), fill=round(255 * k / (h * .16)))
        for k in range(round(h * .06)):  # and it does not stand on the floor like a box
            draw.line((0, h - 1 - k, w, h - 1 - k), fill=round(255 * k / (h * .06)))
        side = Image.new("L", (w, 1))
        side.putdata([round(255 * min(1, x / (w * .12))) for x in range(w)])
        # Where it is born, right under the tyre, it starts softly
        ahead, low = Image.new("L", (w, 1)), Image.new("L", (1, h))
        ahead.putdata([round(255 * min(1, max(0, (x / w - .725) / .06))) for x in range(w)])
        low.putdata([round(255 * min(1, max(0, (y / h - .72) / .18)) * min(1, max(0, (52 - i) / 16))) for y in range(h)])
        fade = ImageChops.multiply(fade, ImageChops.invert(ImageChops.multiply(ahead.resize((w, h)), low.resize((w, h)))))
        im.putalpha(ImageChops.multiply(ImageChops.multiply(im.getchannel("A"), fade), side.resize((w, h))))
        im.resize((960, 480), Image.LANCZOS).save(f"{site}/fumo/{i}.webp", quality=66, method=6)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, range(60)))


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
    if slug == "smoke":
        return smoke(site, sys.argv[3])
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
        elif kind == "wheels":
            wheels(src, out)
        elif kind == "nose":
            nose(src, out)
        elif kind == "card":
            jobs += [(f"{src}/{f}", f"{out}/catalogo/{i}.webp", 1440, 76) for i, f in enumerate(sorted(f for f in os.listdir(src) if f.endswith(".png")))]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda j: save(*j), jobs))
    print(slug, len(jobs), "pictures")


main()
