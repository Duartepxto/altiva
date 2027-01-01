"""Turns the finished PNG pictures into the ones the site loads.

python cars/shared/tools/pictures.py <slug> <site/public/carros> <kind>=<dir> ...

config   the configurator, as options.py leaves it: the paints whole, wheels and cabins as layers, and a small picture of every
         option. Where the layers go is written to data/camadas.json
cut      the car alone, from the four sides
profile  the big side view: a picture instead of a folder
nose     the car turning from its nose to three quarters, steps 216 to 132 of 864 (turntable.py)
card     the picture that goes with a link
drive    the launch (film.py)
park     the car rolling in and pulling away, as a see-through video (film.py), and the one for phones
arrive   only the one for phones, from a folder that park has already been through
enter    the car coming in fast and braking, as a see-through video (film.py)
lines    the car as a line drawing, from four sides (blueprint.py)
clip     the film with cuts, as a video (film.py)
views    the cabin all round and the white drawings (views.py)
photos   the pictures of the sale (views.py), small ones, and a size for phones

python cars/shared/tools/pictures.py smoke <site/public> <dir>    the smoke of the tyres (smoke.py)"""
import itertools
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
    for job in [(ready, dst, see)] + ([(dst, f"{out}/video-p.mp4", "small")] if kind == "clip" else []):
        subprocess.run([blender, "-b", "--factory-startup", "-P", os.path.join(os.path.dirname(os.path.abspath(__file__)), "video.py"), "--", *job], check=True, stdout=subprocess.DEVNULL)


STEPS, REACH = 121, 0.8  # pictures in the film for phones, and how far from its place the car is at both ends, in picture widths


def stacked(folder, out):
    """The same arrival for phones, where a finger drags the car: the pictures are not spread over time but over the road, so that every
    one is the same step further (Arrivals.tsx counts on that). iPhones do not play see-through video, so this is a plain one: the car on
    black above, and below it how solid every point is (stacked.ts)."""
    both = f"{folder}/drag"
    shutil.rmtree(both, ignore_errors=True)
    os.makedirs(both)
    names = sorted(f for f in os.listdir(f"{folder}/ready") if f.endswith(".png"))
    wide = 1440

    def small(n):
        im = Image.open(f"{folder}/ready/{n}")
        return im.resize((wide, im.height * wide // im.width // 2 * 2), Image.LANCZOS)

    def ends(n):
        """Where the tail and the nose are."""
        box = small(n).getchannel("A").point(lambda v: 255 if v > 150 else 0).getbbox()
        return (box[0], box[2]) if box else None

    with ThreadPoolExecutor(6) as pool:
        seen = list(pool.map(ends, names))
    tail, nose = seen[len(seen) * 4 // 7]  # standing in its place
    # Coming in only the nose is in the picture, and going out only the tail
    road = {n: e[1] - nose if e[1] < wide else e[0] - tail for n, e in zip(names, seen) if e and (e[1] < wide or e[0] > 0)}

    def pair(k):
        at = (2 * k / (STEPS - 1) - 1) * REACH * wide
        n = min(road, key=lambda n: abs(road[n] - at))
        im = small(n)
        sheet = Image.new("RGB", (wide, 2 * im.height))
        off = round(at - road[n])
        sheet.paste(im, (off, 0), im)
        sheet.paste(im.getchannel("A").convert("RGB"), (off, im.height))
        sheet.save(f"{both}/{k:03}.png", compress_level=1)
        return abs(off)

    with ThreadPoolExecutor(6) as pool:
        print("moved at most", max(pool.map(pair, range(STEPS))), "points")
    with open(f"{both}/clip.json", "w") as j:
        json.dump({"fps": 30}, j)
    blender = os.environ.get("BLENDER", "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe")
    tool = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video.py")
    subprocess.run([blender, "-b", "--factory-startup", "-P", tool, "--", both, f"{out}/arrasto.mp4", "drag"], check=True, stdout=subprocess.DEVNULL)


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


PARTS = {"rodas": ("wheel", 0), "interior": ("cabin", 1), "pintura": ("paint", 2)}  # part, its folder in the renders and its colour in the masks
CROPS = {"travoes": (.13, .24, .43, .72), "bancos": (.02, 0, .52, .90), "interior": (.0, .02, .50, .92)}  # the part of a picture that shows an option


def layer(mask, channel):
    """What a layer covers, or None when there are only a few dots of it, as in options.py."""
    m = mask.split()[channel].point([0 if v < 6 else min(255, round(v * 1.25)) for v in range(256)])
    return m if sum(m.histogram()[1:]) >= 60 else None


def config(folder, out):
    """The configurator (options.py). A layer is cut to the box of its mask, which is the same for all the layers of a part."""
    with open("data/carros.json", encoding="utf8") as f:
        car = next(c for c in json.load(f)["carros"] if out.endswith(c["slug"]))
    groups, layers = {c["id"]: [o["id"] for o in c["opcoes"]] for c in car["categorias"]}, car.get("camadas", {})
    names = lambda part: ["-".join(x) for x in itertools.product(*(groups[c] for c in layers[part]))] if part in layers else []
    paints, wheels, cabins = groups["pintura"], names("rodas"), names("interior")
    inside, close = [p["id"] for p in car["interior"]], [p["id"] for p in car["detalhes"]]
    steps = car["volta"]["passos"]
    places = [("turn", f"{i * 144 // steps:03d}", f"volta/{i}", str(i)) for i in range(steps)] + [("near", n, n, n) for n in close + inside]
    boxes = {part: {} for part in PARTS}
    missing = []

    def there(path):
        if not os.path.exists(path):
            missing.append(path)
        return os.path.exists(path)

    def one(place):
        stage, name, file, key = place
        whole = lambda kind, o: f"{folder}/{kind}/{o}/{stage}/{name}.png"
        if not there(f"{folder}/mask/{stage}/{name}.png"):
            return
        mask = Image.open(f"{folder}/mask/{stage}/{name}.png").convert("RGB")
        if key in inside:
            for o in filter(lambda o: there(whole("cabin", o)), cabins or ["serie"]):
                save(whole("cabin", o), f"{out}/interior/{o}/{file}.webp", 1920, 84)
        else:
            for o in filter(lambda o: there(whole("paint", o)), paints):
                save(whole("paint", o), f"{out}/{o}/{file}.webp", 1920, 78 if stage == "turn" else 84)
        for part, options in (("pintura", paints[1:]),) if key in inside else (("rodas", wheels[1:]), ("interior", cabins[1:])):
            kind, channel = PARTS[part]
            seen = layer(mask, channel) if options else None
            if not seen:
                continue
            box = seen.getbbox()
            boxes[part][key] = box[:2]
            for o in options:
                dst = f"{out}/{'' if part == 'pintura' else part + '/'}{o}/{file}.webp"
                if not there(whole(kind, o)) or os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(whole(kind, o)):
                    continue
                im = Image.open(whole(kind, o)).convert("RGB")
                im.putalpha(seen)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                im.crop(box).save(dst, quality=78 if stage == "turn" else 84, alpha_quality=90, method=6)
    with ThreadPoolExecutor(8) as pool:
        list(pool.map(one, places))
    if missing:
        print(len(missing), "not rendered yet, such as", missing[0])

    first = {c: o[0] for c, o in groups.items()}
    os.makedirs(f"{out}/opcoes", exist_ok=True)
    for c in car["categorias"]:
        for o in c["opcoes"] if len(c["opcoes"]) > 1 else []:
            if "cor" in o:
                continue
            part = next(p for p, ids in layers.items() if c["id"] in ids)
            name = "-".join({**first, c["id"]: o["id"]}[x] for x in layers[part])
            view = f"{c['imagem']}.png"
            src = f"{folder}/cabin/{name}/near/{view}" if part == "interior" else f"{folder}/paint/{paints[0]}/near/{view}"
            if not os.path.exists(src):
                continue
            im = Image.open(src).convert("RGB")
            if part == "rodas":
                seen = layer(Image.open(f"{folder}/mask/near/{view}").convert("RGB"), 0)
                if name != wheels[0]:
                    im.paste(Image.open(f"{folder}/wheel/{name}/near/{view}").convert("RGB"), (0, 0), seen)
                (a, b, r, d), k = seen.getbbox(), CROPS.get(c["id"], (0, 0, 1, 1))
                box = (a + k[0] * (r - a), b + k[1] * (d - b), a + k[2] * (r - a), b + k[3] * (d - b)) if c["id"] in CROPS else (a, b, r, d)
            else:
                k = CROPS[c["id"]]
                box = (k[0] * im.width, k[1] * im.height, k[2] * im.width, k[3] * im.height)
            im = im.crop([round(v) for v in box])
            im.thumbnail((420, 420), Image.LANCZOS)
            im.save(f"{out}/opcoes/{c['id']}-{o['id']}.webp", quality=84, method=6)

    path = "data/camadas.json"
    every = json.load(open(path, encoding="utf8")) if os.path.exists(path) else {}
    every[car["slug"]] = {p: dict(sorted(b.items(), key=lambda x: (not x[0].isdigit(), int(x[0]) if x[0].isdigit() else 0, x[0]))) for p, b in boxes.items() if b}
    with open(path, "w", encoding="utf8", newline="\n") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in every.items()) + "\n}\n")


def main():
    slug, site = sys.argv[1:3]
    if slug == "smoke":
        return smoke(site, sys.argv[3])
    jobs = []
    out = f"{site}/{slug}"
    for a in sys.argv[3:]:
        kind, src = a.split("=", 1)
        if kind == "config":
            config(src, out)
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
            if kind == "park":
                stacked(src, out)
        elif kind == "arrive":
            stacked(src, out)
        elif kind == "tunnel":
            os.makedirs(f"{out}/tunel", exist_ok=True)
            Image.open(f"{src}/full.png").convert("RGB").save(f"{out}/tunel/fundo.webp", quality=88, method=6)
            Image.open(f"{src}/mask.png").getchannel("A").resize((1920, 1080), Image.LANCZOS).convert("RGB").save(f"{out}/tunel/carro.webp", quality=80, method=6)
            shutil.copyfile(f"{src}/air.bin", f"{out}/tunel/ar.bin")
        elif kind == "views":
            views(src, out)
        elif kind == "photos":
            for f in sorted(f for f in os.listdir(src) if f.endswith(".png")):
                jobs += [(f"{src}/{f}", f"{out}/fotos/{f[:-4]}.webp", 3200, 86), (f"{src}/{f}", f"{out}/fotos/{f[:-4]}-p.webp", 480, 78), (f"{src}/{f}", f"{out}/fotos/{f[:-4]}-m.webp", 1280, 82)]
        elif kind == "nose":
            nose(src, out)
        elif kind == "card":
            jobs += [(f"{src}/{f}", f"{out}/catalogo/{i}.webp", 1440, 76) for i, f in enumerate(sorted(f for f in os.listdir(src) if f.endswith(".png")))]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda j: save(*j), jobs))
    print(slug, len(jobs), "pictures")


if __name__ == "__main__":
    main()
