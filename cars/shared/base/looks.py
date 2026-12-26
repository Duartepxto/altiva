"""Textures and materials shared by the new cars. Everything is plain Principled plus image textures, so it survives a glTF export."""
import math

import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS

srgb = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)


def noise(n, scale, seed):
    """Tileable blurred noise with zero mean and unit spread; scale is the blur in pixels."""
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    h = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n))) * np.exp(-2 * (math.pi * f * scale) ** 2)).real
    return (h - h.mean()) / h.std()


def rgba(c):
    return np.concatenate([srgb(c), np.ones((*c.shape[:2], 1))], -1)


def tint(color, k):
    return np.array(color)[None, None] * k[..., None]


def hide(color, n=1024, cells=102, holes=0, folds=0.):
    """Leather: height of the pebbles and a colour map that is darker in the creases."""
    r = np.random.default_rng(3)
    jit = r.uniform(.08, .92, (cells, cells, 2))
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = (x + noise(n, 7, 8) * .0035) * cells, (y + noise(n, 7, 9) * .0035) * cells
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    a = b = np.full((n, n), 9.)
    for di in range(-2, 3):
        for dj in range(-2, 3):
            q = jit[(j + dj) % cells, (i + di) % cells]
            d = np.hypot(i + di + q[..., 0] - x, j + dj + q[..., 1] - y) / cells
            a, b = np.minimum(a, d), np.where(d < a, a, np.minimum(b, d))
    h = np.clip((b - a) * cells * 1.5, 0, 1) ** .55
    h, k = h + noise(n, 1.2, 10) * .035, .88 + .12 * h + .010 * noise(n, 90, 12)
    if folds:  # soft creases where the hide has been worked, in some places only
        line = np.exp(-(noise(n, n * .030, 14) / .10) ** 2) * np.clip(noise(n, n * .07, 15) + .2, 0, 1)
        h, k = h - folds * line + folds * .8 * noise(n, n * .025, 16), k * (1 - .10 * line)
    if holes:  # perforation: staggered rows, holes per side of the tile
        y, x = np.mgrid[0:n, 0:n] / n * holes
        near = lambda dx, dy: np.hypot((x + dx) % 1 - .5, (y + dy) % 1 - .5)
        d = np.minimum(near(0, 0), near(.5, .5))
        edge = np.clip((d - .062) / .030, 0, 1)
        h, k = h * edge - 1.6 * (1 - np.clip((d - .062) / .075, 0, 1)), k * (.20 + .80 * edge)
    return normals(h, 4.5), rgba(tint(color, k))


def loops(color, n=512):
    """Carpet: dense tufts."""
    h = noise(n, 2.6, 21) + .6 * noise(n, 1.2, 22)
    return normals(h, 1.5), rgba(tint(color, np.clip(1 + .30 * h, .35, 1.9)))


def strap(color, n=256):
    """Belt: fine ribs with a herringbone, 8 ribs per repeat."""
    y, x = np.mgrid[0:n, 0:n] / n
    rib = np.abs(np.sin(8 * math.pi * x)) ** .7
    slope = np.sin(2 * math.pi * (8 * y + 2 * np.abs((4 * x) % 2 - 1)))
    h = rib * (.75 + .25 * slope)
    return normals(h, 9), rgba(tint(color, .62 + .40 * h))


def steel(n=256):
    """Brake disc: fine turned rings with a little wear."""
    r = np.random.default_rng(31)
    line = np.repeat(r.uniform(.85, 1.1, n // 2), 2)[:, None]
    return rgba(tint((.36, .355, .35), line * (1 + .05 * noise(n, 9, 32))))


def image(name, px, data=False):
    im = texture(name, px)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


def put(mat, color=None, normal=None, strength=1.):
    if color is not None:
        textured(mat, image(f"{mat}_color", color))
    if normal is not None:
        bumped(mat, normal if isinstance(normal, bpy.types.Image) else image(f"{mat}_normal", normal, True), strength)


def socket(mat, **values):
    b = MATS[mat].node_tree.nodes["Principled BSDF"].inputs
    for k, v in values.items():
        b[k.replace("_", " ")].default_value = v


def glazing(name, color, rough=0., light=None):
    """Real glass. Cycles gets a second output that lets light through, otherwise the cabin would be in its shadow."""
    material(name, color, rough)
    socket(name, Transmission_Weight=1., IOR=1.45)
    nt = MATS[name].node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    out.target = "EEVEE"
    cy = nt.nodes.new("ShaderNodeOutputMaterial")
    cy.target = "CYCLES"
    mix, clear, ray = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeLightPath")
    clear.inputs[0].default_value = (*(light or color), 1)
    nt.links.new(ray.outputs["Is Shadow Ray"], mix.inputs[0])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(clear.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], cy.inputs[0])


def knit(n=512, cells=16):
    """Centre cloth of the CR seats: short yellow floats in staggered rows over a black ground."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    row = np.floor(y)
    u, v = (x * .5 + .5 * (row % 2)) % 1 - .5, y % 1 - .5
    bar = np.clip(1 - (np.abs(u) / .38) ** 4 - (v / .31) ** 2, 0, 1) ** .5
    dot = np.clip(1 - ((np.abs(u) - .5) / .09) ** 2 - (v / .30) ** 2, 0, 1) ** .5
    h = bar + .55 * dot + .05 * noise(n, 1.0, 71)
    k, d = np.clip(bar, 0, 1)[..., None], np.clip(dot, 0, 1)[..., None]
    c = np.array((.012, .011, .009)) + (np.array((.34, .212, .030)) - .012) * k * (1 + .10 * noise(n, 1.2, 72))[..., None] + np.array((.16, .13, .06)) * d
    return normals(h, 5), rgba(np.clip(c, 0, 1))


def suede(color=(.0095, .0095, .0100), n=512):
    """Synthetic suede: soft nap in large, faint patches."""
    h = noise(n, 1.1, 73) * .5 + noise(n, 4, 74) * .3
    return normals(h, .9), rgba(tint(color, np.clip(1 + .10 * noise(n, 26, 75) + .09 * noise(n, 1.3, 76), .3, 2)))


def weave(n=256, cells=8):
    """Metal-look film with a pressed weave, on the console and the radio lid."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    warp = (np.floor(x) + np.floor(y)) % 2 == 0
    u, v = x % 1 - .5, y % 1 - .5
    a, b = np.where(warp, u, v), np.where(warp, v, u)
    h = np.sqrt(np.clip(1 - (a * 1.9) ** 2, 0, 1)) * (.6 + .4 * np.cos(b * math.pi))
    return normals(h, 4), rgba(tint((.40, .405, .41), np.where(warp, 1.0, .62) * (.35 + .65 * h)))


def cobbles(n=512, cells=6):
    """Carpet mat with short, dense tufts."""
    h = noise(n, 1.5, 81) + .5 * noise(n, 4, 82)
    return normals(h, 2.2), rgba(tint((.0125, .0125, .0132), np.clip(1 + .35 * h, .2, 2)))


def orange_peel(names, n=512):
    """The faint waviness of sprayed lacquer, only in the clear coat: reflections stop looking like a computer mirror."""
    im = image("orange_peel", normals(noise(n, 26, 91), 2.4), True)
    for name in names:
        nt = MATS[name].node_tree
        t, m = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
        t.image, m.inputs["Strength"].default_value = im, .012
        nt.links.new(t.outputs["Color"], m.inputs["Color"])
        nt.links.new(m.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Coat Normal"])


def prisms(n=256, cells=8, ribs=False):
    """Moulded optics on the inside of a lamp lens: small pyramids, or upright flutes."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    tri = lambda t: np.abs(t % 1 - .5) * 2
    return normals((tri(x) if ribs else np.maximum(tri(x), tri(y))) * n / cells / 2, .55)


def flakes(n=512, cell=2):
    """Metal flakes: small facets, each tilted its own way."""
    r = np.random.default_rng(11)
    m = n // cell
    a, t = r.uniform(0, 2 * math.pi, (m, m)), np.abs(r.normal(0, .30, (m, m)))
    nx, ny = (np.kron(q, np.ones((cell, cell))) for q in (np.cos(a) * t, np.sin(a) * t))
    k = np.sqrt(nx ** 2 + ny ** 2 + 1)
    return np.stack([nx / k * .5 + .5, ny / k * .5 + .5, .5 / k + .5, np.ones_like(nx)], -1)


def twill(hi=.0225, lo=.0070, tone=(1, 1.01, 1.04), n=512):
    """2x2 twill, 4 x 4 tows. Fibres run along each tow, which bulges in the middle and dives under its neighbours."""
    y, x = np.mgrid[0:n, 0:n] / n * 4
    warp = ((np.floor(x) + np.floor(y)) % 4) < 2
    across = np.where(warp, x % 1, y % 1) - .5
    along = np.where(warp, (y + np.floor(x)) % 4, (x + np.floor(y)) % 4)
    run = np.where(warp, (along % 4) / 2 % 1, ((along + 2) % 4) / 2 % 1) - .5
    line = np.kron(np.random.default_rng(4).uniform(-1, 1, n // 4), np.ones(4))
    fibre = np.where(warp, line[None, :], line[:, None])
    c = np.where(warp, hi, lo) * (1 - 1.5 * across ** 2) * (1 + .16 * fibre) * (1 - .55 * np.abs(2 * run) ** 6)
    c *= 1 - .75 * np.clip((np.abs(across) - .455) / .045, 0, 1)
    s, l = across * .80 + fibre * .05, run * .30
    nx, ny = np.where(warp, s, l), np.where(warp, l, s)
    k = np.sqrt(nx ** 2 + ny ** 2 + 1)
    return rgba(np.stack([c * t for t in tone], -1)), np.stack([nx / k * .5 + .5, ny / k * .5 + .5, .5 / k + .5, np.ones_like(nx)], -1)


def crumple(n=512):
    """Heat-shield foil: a net of soft creases."""
    h = np.abs(noise(n, 9, 51)) + .5 * np.abs(noise(n, 4, 52))
    return normals(h, 5)


def ceramic(n=512):
    """Carbon ceramic brake disc: chopped fibres in a grey matrix."""
    r = np.random.default_rng(31)
    c = np.full((n, n), .185)
    y, x = np.mgrid[-20:21, -20:21]
    for _ in range(1500):
        a, l, w = r.uniform(0, math.pi), r.uniform(8, 19), r.uniform(.9, 2.4)
        u, v = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        k = (np.abs(u) < l) & (np.abs(v) < w)
        cy, cx = r.integers(0, n, 2)
        c[(y[k] + cy) % n, (x[k] + cx) % n] = r.choice([.120, .155, .225, .290])
    return rgba(np.stack([c, c, c * 1.03], -1))


def aramid(n=512, cells=8):
    """Back of the seat shells: carbon and aramid yarns woven one over the other, under clear resin."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    warp = (i + j) % 2 == 0
    u, v = x % 1 - .5, y % 1 - .5
    across, along = np.where(warp, u, v), np.where(warp, v, u)
    h = np.sqrt(np.clip(1 - (across * 1.95) ** 2, 0, 1)) * (.55 + .45 * np.cos(along * math.pi))
    fibre = 1 + .10 * np.sin(across * 60) + .08 * noise(n, 1.2, 77)
    c = np.where(warp[..., None], np.array((.25, .205, .055)), np.array((.012, .012, .013))) * (.30 + .70 * h * fibre)[..., None]
    return normals(h, 5), rgba(np.clip(c, 0, 1))


def coordinates():
    """Box projection for every part whose material needs a texture and that has no coordinates yet."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and not o.data.uv_layers:
            for name, size in TILE.items():
                if o.data.materials[0] == MATS.get(name):
                    uv_box(o, size)


# Size in metres of one texture repeat, for parts without their own coordinates
TILE = {"paint": .100, "leather": .150, "wheel_leather": .100, "dash_skin": .100, "leather_punched": .054, "soft_plastic": .030, "plastic": .030, "headliner": .030, "carpet": .040, "mat": .040, "boot_felt": .05, "belt": .0125,
        "black_satin": .030, "lip": .030, "seal": .030, "inner": .040, "rubber": .040, "panel": .022, "knit": .0480, "suede": .040, "suede_door": .040, "weave": .0160}

BASE = {  # colour, roughness, metal, clear coat: a neutral start. The colours of the car itself go in its own looks.py
    "paint": ((.3, .3, .3), .3, .0, 1),
    "cut": ((1, 0, 1),),
    "black": ((.003, .003, .0035), .75),
    "black_satin": ((.0105, .0108, .0115), .46),
    "lip": ((.0085, .0087, .0092), .55),
    "seal": ((.0045, .0045, .005), .5),
    "trim": ((.0045, .0045, .0055), .1, 0, .8),
    "decal": ((.004, .004, .0045), .5),
    "chrome": ((.8, .81, .82), .07, 1),
    "chrome_satin": ((.42, .425, .43), .3, 1),
    "mirror": ((.82, .84, .86), .0, 1),
    "wheel": ((.33, .335, .35), .3, .75, 1),
    "wheel_black": ((.01, .01, .011), .35),
    "nut": ((.014, .014, .015), .3, .7),
    "plate": ((.012, .012, .013), .35, 0, .4),
    "plate_text": ((.55, .56, .57), .35),
    "lamp_dusk": ((.075, .078, .084), .24, .8),
    "lamp_satin": ((.36, .365, .37), .3, .9),
    "lamp_dark": ((.012, .012, .014), .22),
    "reflector": ((.9, .905, .915), .055, 1),
    "steel": ((.42, .41, .4), .3, 1),
    "tip": ((.72, .72, .73), .1, 1),
    "soot": ((.01, .0095, .009), .85),
    "disc": ((.36, .355, .35), .3, .85),
    "caliper": ((.115, .115, .118), .45, .5),
    "cast": ((.24, .24, .245), .5, .8),
    "wire": ((.2, .07, .035), .5),
    "rubber": ((.0135, .0135, .014), .72),
    "tyre_text": ((.036, .036, .038), .4),
    "tyre_band": ((.0125, .0125, .013), .5),
    "frit": ((.0022, .0022, .0026), .9),
    "inner": ((.01, .01, .011), .85),
    "leather": ((.0095, .0096, .0102), .37),
    "dash_skin": ((.0095, .0096, .0102), .46),
    "leather_punched": ((.0095, .0096, .0102), .5),
    "soft_plastic": ((.014, .0142, .015), .6),
    "plastic": ((.0145, .0147, .0155), .52),
    "thread": ((.62, .4, .035), .6),
    "headliner": ((.017, .0172, .0185), .95),
    "carpet": ((.0125, .0125, .0132), 1.0),
    "mat": ((.0125, .0125, .0132), 1.0),
    "boot_felt": ((.018, .018, .019), 1.0),
    "belt": ((.1, .102, .108), .55),
    "panel": ((.023, .0232, .0245), .42),
    "button": ((.019, .019, .02), .42),
    "mark": ((.62, .63, .64), .5),
    "mark_dim": ((.2, .2, .21), .5),
    "stitch": ((.05, .05, .054), .6),
    "mark_red": ((.6, .015, .012), .5),
    "gauge": ((.0035, .0035, .004), .5),
    "screen": ((.006, .006, .007), .1, 0, .8),
    "display": ((.075, .082, .07), .25, 0, .5),
    "red": ((.42, .008, .01), .3),
    "red_plastic": ((.5, .01, .012), .3, 0, .5),
    "wheel_leather": ((.0125, .0125, .0132), .4),
    "alu": ((.62, .625, .635), .25, 1),
}
LAMPS = {  # colour, roughness, metal, clear coat, transparency, glow
    "lens_core": ((.30, .31, .33), .03, .60, 1), "lens_clear": ((.74, .76, .79), .07, .45, 1), "indicator": ((.95, .24, .008), .12, .60, 1, 1., .03),
    "lamp_red": ((.62, .008, .010), .10, .65, 1),
}
GLASS = {"glass": ((.80, .90, .87), 0., (.84, .90, .88)), "glass_rear": ((.70, .81, .78), 0., (.74, .82, .80)), "lens": ((.975, .98, .985),), "cover": ((.97, .97, .975),),
         "lens_red_dark": ((.42, .010, .012), .01), "lens_amber": ((.98, .42, .035), .02)}


def base_materials(paint, metallic=0., **changes):
    """Everything a car needs to be built and looked at. changes replaces single rows of BASE, for example wheel=((.02, .02, .02), .3).

    Textures come after this, in the looks.py of the car: put("leather", colour, normal)."""
    for name, a in {**BASE, "paint": (paint, .30, metallic, 1), **changes}.items():
        material(name, *a)
    for name, a in LAMPS.items():
        material(name, *a)
    for name, a in GLASS.items():
        glazing(name, *a)
    socket("frit", Specular_IOR_Level=0.)
    for name in ("paint", "wheel", "trim"):
        socket(name, Coat_Roughness=.010)
    orange_peel(("paint",))
