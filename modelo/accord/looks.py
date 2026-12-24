"""Materials and their textures. Everything is plain Principled plus image textures, so it survives a glTF export."""
import math

import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS

BLACK = (.0035, .0036, .0045)  # Crystal Black Pearl
BEIGE = (.485, .425, .335)
srgb = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
# Size in metres of one texture repeat, for parts without their own coordinates
TILE = {"paint": .110, "beige_leather": .040, "beige_perforated": .0085, "beige_soft": .030, "beige_plastic": .030, "beige_carpet": .040, "headliner": .030, "dark_leather": .036, "dark_plastic": .030, "carpet": .040,
        "beige_belt": .0125, "black_satin": .030, "inner": .040, "rubber": .040}


def noise(n, scale, seed):
    """Tileable blurred noise with zero mean and unit spread; scale is the blur in pixels."""
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    h = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).standard_normal((n, n))) * np.exp(-2 * (math.pi * f * scale) ** 2)).real
    return (h - h.mean()) / h.std()


def rgba(c):
    return np.concatenate([srgb(c), np.ones((*c.shape[:2], 1))], -1)


def tint(color, k):
    return np.array(color)[None, None] * k[..., None]


# ---------------------------------------------------------------- texture maps
def flakes(n=512, cell=2):
    """Metal flakes: small facets, each tilted its own way."""
    r = np.random.default_rng(11)
    m = n // cell
    a, t = r.uniform(0, 2 * math.pi, (m, m)), np.abs(r.normal(0, .30, (m, m)))
    nx, ny = (np.kron(q, np.ones((cell, cell))) for q in (np.cos(a) * t, np.sin(a) * t))
    k = np.sqrt(nx ** 2 + ny ** 2 + 1)
    return np.stack([nx / k * .5 + .5, ny / k * .5 + .5, .5 / k + .5, np.ones_like(nx)], -1)


def hide(color, n=512, cells=34):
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
    return normals(h + noise(n, 1.2, 10) * .035, 4.5), rgba(tint(color, .80 + .20 * h + .025 * noise(n, 24, 12)))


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


# ---------------------------------------------------------------- node set-up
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


def glazing(name, color, rough=0.):
    """Real glass. Cycles gets a second output that lets light through, otherwise the cabin would be in its shadow."""
    material(name, color, rough)
    socket(name, Transmission_Weight=1., IOR=1.45)
    nt = MATS[name].node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    out.target = "EEVEE"
    cy = nt.nodes.new("ShaderNodeOutputMaterial")
    cy.target = "CYCLES"
    mix, clear, ray = nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeLightPath")
    clear.inputs[0].default_value = (*color, 1)
    nt.links.new(ray.outputs["Is Shadow Ray"], mix.inputs[0])
    nt.links.new(b.outputs[0], mix.inputs[1])
    nt.links.new(clear.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], cy.inputs[0])


def materials():
    for name, *a in (  # name, colour, roughness, metal, clear coat
        ("paint", BLACK, .38, .0, 1), ("cut", (1, 0, 1)), ("black", (.003, .003, .0035), .75), ("black_satin", (.0105, .0108, .0115), .48),
        ("trim", (.004, .004, .005), .12, 0, .6), ("decal", (.006, .006, .007), .32), ("chrome", (.74, .75, .77), .10, 1), ("chrome_satin", (.42, .425, .43), .30, 1),
        ("mirror", (.82, .84, .86), .0, 1), ("silver", (.46, .47, .48), .30, .85, .6), ("wheel", (.47, .475, .485), .27, .80, 1), ("plate", (.012, .012, .013), .35, 0, .4),
        ("plate_text", (.55, .56, .57), .35), ("lamp_dark", (.012, .012, .014), .22), ("lamp_inner", (.78, .79, .81), .24, .75), ("steel", (.30, .295, .29), .38, 1), ("disc", (.36, .355, .35), .30, .85),
        ("caliper", (.16, .16, .165), .42, .6), ("rubber", (.0135, .0135, .0140), .74), ("tyre_text", (.024, .024, .025), .6), ("inner", (.010, .010, .011), .85),
        ("beige_leather", BEIGE, .46), ("beige_perforated", BEIGE, .50), ("beige_soft", BEIGE, .62), ("beige_plastic", tuple(c * .95 for c in BEIGE), .60), ("beige_carpet", tuple(c * .62 for c in BEIGE), 1.), ("beige_belt", tuple(c * .80 for c in BEIGE), .55),
        ("beige_thread", tuple(c * .86 for c in BEIGE), .5), ("headliner", (.52, .485, .42), .95), ("dark_leather", (.0150, .0150, .0158), .44), ("dark_plastic", (.0165, .0165, .0175), .58),
        ("dark_soft", (.0135, .0135, .0145), .70), ("carpet", (.0125, .0125, .0132), 1.), ("piano", (.0035, .0035, .004), .06, 0, 1), ("silver_trim", (.40, .405, .41), .40, .75, .15), ("gauge", (.006, .006, .007), .25),
        ("button", (.018, .018, .019), .45), ("mark", (.62, .63, .64), .5), ("red", (.42, .008, .01), .3), ("needle", (.85, .05, .02), .4)):
        material(name, *a)
    socket("paint", Specular_IOR_Level=.25)
    for name in ("paint", "wheel", "piano"):
        socket(name, Coat_Roughness=.012)
    glazing("glass", (.80, .86, .84))
    glazing("glass_dark", (.10, .11, .11))
    glazing("lens", (.96, .97, .98))
    glazing("lens_red", (.62, .010, .014), .04)
    material("lens_core", (.20, .23, .29), .02, .25, 1)
    material("lens_flutes", (.60, .62, .66), .10, .6, 1)
    material("drl", (.93, .96, 1), .3, emit=1.6)
    material("indicator", (.95, .42, .010), .25, 0, 1, emit=.08)
    material("light_red", (.42, .002, .004), .12, 0, 1, emit=.35)
    material("lamp_red", (.36, .004, .007), .10, 0, 1)
    material("reflector_red", (.30, .003, .005), .16, .1, 1)
    material("screen", (.018, .024, .022), .10, 0, 1)
    material("screen_text", (.80, .90, .92), .4, emit=.9)
    material("gauge_text", (.90, .92, .95), .4, emit=.8)
    material("gauge_blue", (.10, .35, .95), .4, emit=.9)
    material("gauge_red", (.85, .02, .02), .4, emit=.6)

    put("paint", normal=image("flakes", flakes(), True), strength=.30)
    n, c = hide(BEIGE)
    put("beige_leather", c, n, .20)
    n, c = hide((.0150, .0150, .0158))
    put("dark_leather", c, n, .30)
    n, c = loops(tuple(k * .62 for k in BEIGE))
    put("beige_carpet", c, n, .8)
    n, c = loops((.0125, .0125, .0132))
    put("carpet", c, n, .9)
    n, c = strap(tuple(k * .80 for k in BEIGE))
    put("beige_belt", c, n, .5)
    put("beige_perforated", perforated(BEIGE, tuple(k * .16 for k in BEIGE)))
    n, c = loops((.52, .485, .42), 256)
    put("headliner", normal=image("headliner_normal", n, True), strength=.25)
    grain = image("plastic_grain", normals(noise(256, 1.5, 41), .8), True)
    for mat, k in (("black_satin", .22), ("inner", .5), ("rubber", .45), ("beige_soft", .40), ("beige_plastic", .45), ("dark_plastic", .5)):
        put(mat, normal=grain, strength=k)
    put("disc", steel())
    for name, w, r in (("carpet", .20, .5), ("beige_carpet", .25, .5), ("beige_belt", .15, .4), ("headliner", .25, .5)):
        socket(name, Sheen_Weight=w, Sheen_Roughness=r)


def coordinates():
    """Box projection for every part whose material needs a texture and that has no coordinates yet."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and not o.data.uv_layers:
            for name, size in TILE.items():
                if o.data.materials[0] == MATS[name]:
                    uv_box(o, size)
