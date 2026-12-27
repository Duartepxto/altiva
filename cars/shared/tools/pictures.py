"""Turns the finished PNG pictures into the ones the site loads.

python cars/shared/tools/pictures.py <slug> <site/public/carros> <kind>=<dir> ...

show     the configurator: <dir>/<paint>/turn and <dir>/<paint>/close, with small ones for the buttons
cut      the car alone, from the four sides
profile  the big side view: a picture instead of a folder
nose     the car turning from its nose to three quarters, steps 216 to 132 of 864 (turntable.py)
card     the picture that goes with a link
drive    the launch (film.py)
park     the car rolling in and pulling away, as a see-through video (film.py)
enter    the car coming in fast and braking, as a see-through video (film.py)
lines    the car as a line drawing, from four sides (blueprint.py)
clip     the film with cuts, as a video (film.py)
views    the cabin all round and the white drawings (views.py)
photos   the pictures of the sale (views.py), and small ones

python cars/shared/tools/pictures.py smoke <site/public> <dir>    the smoke of the tyres (smoke.py)"""
import json
import os
import shutil
import subprocess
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


def nose(folder, out):
    """The same frame as cut, a little smaller."""
    os.makedirs(f"{out}/giro", exist_ok=True)

    def one(i):
        cut(f"{folder}/{216 - i:03d}.png", f"{out}/giro/{i}.webp", 1120, 80)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, range(85)))


def clean(im):
    """The denoiser of Blender leaves the transparency alone, so a window seen against the page is full of grain. The grain goes, the edges stay."""
    a = im.getchannel("A")
    even = a.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1))
    glass = ImageChops.multiply(ImageChops.difference(a, even).point([255 if v < 48 else 0 for v in range(256)]), even.point([255 if 24 < v < 236 else 0 for v in range(256)]))
    return Image.composite(Image.merge("RGBA", [c.filter(ImageFilter.MedianFilter(7)) for c in im.split()[:3]] + [even]), im, glass)


def soft(im):
    """A film from the side: the faint veil of shadow over the whole floor goes, and nothing ends in a straight line."""
    im = clean(im)
    w, h = im.size
    a = im.getchannel("A").point([round(v * (lambda k: k * k * (3 - 2 * k))(min(1, max(0, (v - 6) / 90)))) for v in range(256)])
    low = Image.new("L", (1, h))
    low.putdata([round(255 * min(1, max(0, (.92 - y / h) / .08))) for y in range(h)])
    im.putalpha(ImageChops.multiply(a, low.resize((w, h))))
    return im.crop((0, round(h * .30), w, round(h * .92)))


def drive(folder, out):
    """The launch (film.py). Prints where the tyres touch the floor."""
    os.makedirs(f"{out}/arranque", exist_ok=True)

    def one(i):
        soft(Image.open(f"{folder}/{i:03d}.png").convert("RGBA")).save(f"{out}/arranque/{i}.webp", quality=84, method=4)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, range(160)))
    print(json.dumps({"arranque": {k: [round(n, 5) for n in v] if isinstance(v, list) else v for k, v in json.load(open(f"{folder}/drive.json")).items()}}))


def lines(folder, out):
    """The line drawings (blueprint.py)."""
    os.makedirs(f"{out}/desenho", exist_ok=True)
    for n, name in (("side", "lado"), ("front", "frente"), ("back", "tras"), ("top", "cima")):
        Image.open(f"{folder}/{n}.png").convert("RGBA").save(f"{out}/desenho/{name}.webp", quality=80, alpha_quality=88, method=6)


def film(kind, folder, out):
    """The car parking, or the film with cuts, as a video. Blender does the coding, so nothing else has to be installed."""
    names = sorted(f for f in os.listdir(folder) if f.endswith(".png") and ".part" not in f)
    os.makedirs(out, exist_ok=True)
    if kind == "clip":
        with open(f"{folder}/clip.json") as f:
            cover = json.load(f)["capa"]
        Image.open(f"{folder}/{cover:03d}.png").convert("RGB").save(f"{out}/video.webp", quality=82, method=6)
        ready, dst, see = folder, f"{out}/video.mp4", "opaque"
    else:
        ready, dst, see = f"{folder}/ready", f"{out}/{'entrada' if kind == 'enter' else 'chegada'}.webm", "clear"
        os.makedirs(ready, exist_ok=True)
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda n: soft(Image.open(f"{folder}/{n}").convert("RGBA")).save(f"{ready}/{n}", compress_level=1), names))
    blender = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe")
    subprocess.run([blender, "-b", "--factory-startup", "-P", os.path.join(os.path.dirname(os.path.abspath(__file__)), "video.py"), "--", ready, dst, see], check=True, stdout=subprocess.DEVNULL)


def views(folder, out):
    """What is seen from inside, and the white drawings (views.py)."""
    os.makedirs(f"{out}/desenho", exist_ok=True)
    if os.path.exists(f"{folder}/inside.png"):
        Image.open(f"{folder}/inside.png").convert("RGB").save(f"{out}/dentro.webp", quality=88, method=6)
    if not os.path.exists(f"{folder}/side.png"):
        return
    for n, name, width in (("side", "lado", 2200), ("front", "frente", 1100)):
        im = Image.open(f"{folder}/{n}.png").convert("RGBA")
        im.putalpha(im.getchannel("A").point([round(v * min(1, max(0, (v - 20) / 60))) for v in range(256)]))
        im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(f"{out}/desenho/{name}.webp", quality=88, method=6)


def smoke(site, folder):
    os.makedirs(f"{site}/fumo", exist_ok=True)

    def one(i):
        im = Image.open(f"{folder}/{i:03d}.png").convert("RGBA")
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
        low.putdata([round(255 * min(1, max(0, (y / h - .72) / .18)) * min(1, max(0, (104 - i) / 32))) for y in range(h)])
        fade = ImageChops.multiply(fade, ImageChops.invert(ImageChops.multiply(ahead.resize((w, h)), low.resize((w, h)))))
        im.putalpha(ImageChops.multiply(ImageChops.multiply(im.getchannel("A"), fade), side.resize((w, h))))
        # The denoiser leaves the transparency alone; smoke has no hard edges, so a small blur takes its grain and nothing else
        im.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(w / 1200)))
        # Empty places are black under their transparency, which would draw a dark line round the thinnest smoke
        seen = im.getchannel("A").filter(ImageFilter.MinFilter(5)).point(lambda v: min(255, v * 8))
        clear = Image.composite(im.convert("RGB"), Image.new("RGB", (w, h), (214, 216, 219)), seen)
        clear.putalpha(im.getchannel("A").point(lambda v: max(0, round((v - 3) * 255 / 252))))
        clear.resize((1600, 800), Image.LANCZOS).save(f"{site}/fumo/{i}.webp", quality=72, alpha_quality=80, method=6)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, range(120)))


RENDERED = 144  # steps of a full turn as rendered; a car can use fewer, evenly spaced


def show(folder, out):
    car = next(c for c in json.load(open("data/carros.json", encoding="utf8"))["carros"] if out.endswith(c["slug"]))
    gap = RENDERED // car["volta"]["passos"]
    ready = {o["id"] for c in car["categorias"] if c["id"] == "pintura" for o in c["opcoes"] if o.get("pronta")}
    jobs = []
    for paint in sorted(ready):
        walk = f"{out}/{paint}/volta"
        if os.path.isdir(walk) and len(os.listdir(walk)) != car["volta"]["passos"]:  # another number of steps: the old pictures have the same names
            for f in os.listdir(walk):
                os.remove(f"{walk}/{f}")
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


def main():
    slug, site = sys.argv[1:3]
    if slug == "smoke":
        return smoke(site, sys.argv[3])
    jobs = []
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
        elif kind == "drive":
            drive(src, out)
        elif kind == "lines":
            lines(src, out)
        elif kind in ("park", "enter", "clip"):
            film(kind, src, out)
        elif kind == "tunnel":
            os.makedirs(f"{out}/tunel", exist_ok=True)
            Image.open(f"{src}/full.png").convert("RGB").save(f"{out}/tunel/fundo.webp", quality=88, method=6)
            Image.open(f"{src}/mask.png").getchannel("A").resize((1920, 1080), Image.LANCZOS).convert("RGB").save(f"{out}/tunel/carro.webp", quality=80, method=6)
            shutil.copyfile(f"{src}/air.bin", f"{out}/tunel/ar.bin")
        elif kind == "views":
            views(src, out)
        elif kind == "photos":
            for f in sorted(f for f in os.listdir(src) if f.endswith(".png")):
                jobs += [(f"{src}/{f}", f"{out}/fotos/{f[:-4]}.webp", 3200, 86), (f"{src}/{f}", f"{out}/fotos/{f[:-4]}-p.webp", 480, 78)]
        elif kind == "nose":
            nose(src, out)
        elif kind == "card":
            jobs += [(f"{src}/{f}", f"{out}/catalogo/{i}.webp", 1440, 76) for i, f in enumerate(sorted(f for f in os.listdir(src) if f.endswith(".png")))]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda j: save(*j), jobs))
    print(slug, len(jobs), "pictures")


if __name__ == "__main__":
    main()
