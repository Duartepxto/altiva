"""Materials that only the M2 CS has, and the ones it repaints."""
import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS
from looks import TILE, image, put, rgba, socket, suede, tint

VELVET_BLUE = (.036, .0050, .180)
GOLD_BRONZE = (.560, .375, .175)


def twill(n=512, tows=16, over=2, seed=5):
    """Carbon weave: each tow passes over two and under two, a step further on every row. Height, and how light each tow looks."""
    y, x = np.mgrid[0:n, 0:n] / n * tows
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    warp = ((i + j) % (2 * over)) < over
    u, v = x % 1 - .5, y % 1 - .5
    h = np.where(warp, 1 - (2 * abs(u)) ** 4, 1 - (2 * abs(v)) ** 4)
    fibre = np.where(warp, np.sin(u * 2 * np.pi * 5), np.sin(v * 2 * np.pi * 5))
    r = np.random.default_rng(seed).uniform(.90, 1.10, (2, tows))
    tone = np.where(warp, 1.75 * r[0][i % tows], .38 * r[1][j % tows]) * (.35 + .65 * np.clip(h, 0, 1)) * (1 + .10 * fibre)
    return h, tone


def repaint(name, color, rough, metal=0., coat=0.):
    b = MATS[name].node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*color, 1)
    b["Roughness"].default_value, b["Metallic"].default_value, b["Coat Weight"].default_value = rough, metal, coat
    MATS[name].diffuse_color = (*color, 1)


def fabrics():
    """Carbon under gloss and matt lacquer, and Alcantara."""
    material("carbon", (.02, .02, .022), .34, .25, 1)
    material("carbon_matt", (.02, .02, .022), .42, .25, .25)
    h, tone = twill()
    n = normals(h, 1.6)
    for m in ("carbon", "carbon_matt"):
        put(m, rgba(tint((.034, .0345, .037), tone)), n, .45)
    socket("carbon", Coat_Roughness=.012)
    n, c = suede((.0100, .0100, .0106))
    material("alcantara", (.015, .015, .016), .92)
    put("alcantara", c, n, .5)
    socket("alcantara", Sheen_Weight=.16, Sheen_Roughness=.4)
    TILE.update(carbon=.032, carbon_matt=.032, alcantara=.040)


def materials():
    repaint("paint", VELVET_BLUE, .34, .45, 1)
    repaint("wheel", GOLD_BRONZE, .42, .85, 0)
    socket("wheel", Coat_Weight=0.)
    material("tip_matt", (.016, .016, .018), .48, .6)
    material("bare_metal", (.62, .53, .40), .22, 1)
    material("steel_dark", (.115, .108, .100), .38, 1)
    material("lip_matt", (.0100, .0102, .0110), .50)
    material("badge_red", (.62, .010, .016), .30, 0, .6)
    fabrics()
    material("leather_blue", (.012, .060, .190), .42)
    material("leather_red", (.42, .008, .012), .42)
    material("glow_cs", (.90, .012, .020), .4, emit=.55)
    material("glow_dim", (.30, .006, .010), .5, emit=.10)
    TILE.update(leather_blue=.150, leather_red=.150, red_leather=.150)
    for m in ("leather_blue", "leather_red"):
        put(m, normal=bpy.data.images["leather_normal"], strength=.22)
