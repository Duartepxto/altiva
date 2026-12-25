"""Turns the finished PNG pictures into the ones the site loads.

python cars/shared/tools/pictures.py <slug> <site/public/carros> [turn=<dir>] [close=<dir>] [card=<dir>]

turn   every step twice: a light one for while the car moves and a sharp one for when it stops
close  details and cabin, with a small one for the buttons
card   the catalogue picture and the short turn it makes under the mouse

python cars/shared/tools/pictures.py pages <site/public/carros>    the pictures of every presentation page, from data/carros.json"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image


def save(src, dst, width, quality):
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(src):
        return
    im = Image.open(src).convert("RGB")
    if im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, quality=quality, method=6)


def pages(site):
    jobs = []
    for car in json.load(open("data/carros.json", encoding="utf8"))["carros"]:
        names = {"atelier-side", "atelier-rear34", *(h["imagem"] for h in car["destaques"]), *(g["id"] for g in car["galeria"])}
        jobs += [(f"{car['fonte']}/{n}.jpg", f"{site}/{car['slug']}/pagina/{n}.webp", 1600, 80) for n in sorted(names)]
    return jobs


def main():
    slug, site = sys.argv[1:3]
    jobs = pages(site) if slug == "pages" else []
    for a in sys.argv[3:]:
        kind, folder = a.split("=", 1)
        names = sorted(f[:-4] for f in os.listdir(folder) if f.endswith(".png") and ".part" not in f)
        for i, n in enumerate(names):
            src, out = f"{folder}/{n}.png", f"{site}/{slug}"
            if kind == "turn":
                jobs += [(src, f"{out}/volta/{int(n)}.webp", 1600, 70), (src, f"{out}/volta/{int(n)}g.webp", 2560, 76)]
            elif kind == "close":
                jobs += [(src, f"{out}/{n}.webp", 2560, 80), (src, f"{out}/{n}-p.webp", 400, 74)]
            elif kind == "card":
                jobs.append((src, f"{out}/catalogo/{i}.webp", 1440, 76))
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(lambda j: save(*j), jobs))
    print(slug, len(jobs), "pictures")


main()
