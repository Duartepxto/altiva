"""Materials and their textures. Everything is plain Principled plus image textures, so it survives a glTF export."""
import math

import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS

# Sky blue with a gold pearl, after Peelclear's Stable Blue. The gold only shows where the light bounces off.
BLUE, BLACK, PEARL = (.016, .310, .580), (.010, .010, .012), (.62, .82, .02)
srgb = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
# Size in metres of one texture repeat, for parts without their own coordinates
TILE = {"paint": .110, "paint_dark": .110, "carbon": .013, "leather": .036, "alcantara": .060, "carpet": .040, "belt": .0125, "black_satin": .030, "inner": .040, "disc": .055, "rubber": .040, "cage": .030, "dark_metal": .030, "chrome_satin": .030, "titanium": .030, "soft_black": .024}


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


def sparks(color, n=512, cell=2, share=.016):
    """Base colour with a few gold flakes in it, on the same grid as the facets."""
    r = np.random.default_rng(12)
    m = n // cell
    k = np.where(r.random((m, m)) < share, r.uniform(.35, .9, (m, m)), 0)
    k = np.kron(k, np.ones((cell, cell)))[..., None]
    return rgba(np.array(color) * (1 - k) + np.array((.80, .68, .30)) * k)


def twill(n=512):
    """2x2 twill, 4 x 4 tows. Fibres run along each tow, which bulges in the middle and dives under its neighbours."""
    y, x = np.mgrid[0:n, 0:n] / n * 4
    warp = ((np.floor(x) + np.floor(y)) % 4) < 2
    across = np.where(warp, x % 1, y % 1) - .5
    along = np.where(warp, (y + np.floor(x)) % 4, (x + np.floor(y)) % 4)
    run = np.where(warp, (along % 4) / 2 % 1, ((along + 2) % 4) / 2 % 1) - .5
    r = np.random.default_rng(4)
    line = np.kron(r.uniform(-1, 1, n // 4), np.ones(4))
    fibre = np.where(warp, line[None, :], line[:, None])
    c = np.where(warp, .0270, .0085) * (1 - 1.5 * across ** 2) * (1 + .16 * fibre) * (1 - .55 * np.abs(2 * run) ** 6)
    c *= 1 - .75 * np.clip((np.abs(across) - .455) / .045, 0, 1)
    s, l = across * .80 + fibre * .05, run * .30
    nx, ny = np.where(warp, s, l), np.where(warp, l, s)
    k = np.sqrt(nx ** 2 + ny ** 2 + 1)
    return rgba(np.stack([c, c * 1.02, c * 1.07], -1)), np.stack([nx / k * .5 + .5, ny / k * .5 + .5, .5 / k + .5, np.ones_like(nx)], -1)


def hide(n=512, cells=34):
    """Leather: height of the pebbles and a colour map that is darker in the creases."""
    r = np.random.default_rng(3)
    c = (np.stack(np.meshgrid(np.arange(cells), np.arange(cells)), -1).reshape(-1, 2) + r.uniform(.08, .92, (cells ** 2, 2))) / cells
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = x + noise(n, 7, 8) * .0035, y + noise(n, 7, 9) * .0035
    a = b = np.full((n, n), 9.)
    for cx, cy in c:
        d = np.hypot((x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5)
        a, b = np.minimum(a, d), np.where(d < a, a, np.minimum(b, d))
    h = np.clip((b - a) * cells * 1.5, 0, 1) ** .55
    return normals(h + noise(n, 1.2, 10) * .035, 4.5), rgba(tint((.0150, .0150, .0158), .62 + .38 * h + .05 * noise(n, 24, 12)))


def nap(n=512):
    """Alcantara: short fibres brushed into soft light and dark patches."""
    h = noise(n, 1.3, 5) + .5 * noise(n, 4, 6)
    return normals(h, .50), rgba(tint((.0200, .0200, .0215), 1 + .17 * noise(n, 22, 7) + .13 * noise(n, 1.1, 5)))


def loops(n=512):
    """Carpet: dense tufts."""
    h = noise(n, 2.6, 21) + .6 * noise(n, 1.2, 22)
    return normals(h, 1.5), rgba(tint((.0125, .0125, .0132), np.clip(1 + .42 * h, .25, 2.2)))


def strap(n=256):
    """Belt: fine ribs with a herringbone, 8 ribs per repeat."""
    y, x = np.mgrid[0:n, 0:n] / n
    rib = np.abs(np.sin(8 * math.pi * x)) ** .7
    slope = np.sin(2 * math.pi * (8 * y + 2 * np.abs((4 * x) % 2 - 1)))
    h = rib * (.75 + .25 * slope)
    return normals(h, 9), rgba(tint((.026, .285, .520), .55 + .50 * h))


def streaks(n=256):
    """Fine parallel scratches of brushed metal."""
    f = np.hypot(np.fft.fftfreq(n)[:, None] * .7, np.fft.fftfreq(n)[None, :] * 22)
    h = np.fft.ifft2(np.fft.fft2(np.random.default_rng(51).standard_normal((n, n))) * np.exp(-2 * (math.pi * f) ** 2)).real
    return (h - h.mean()) / h.std()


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
        ("paint", BLUE, .24, 0, 1), ("paint_dark", tuple(c * .6 for c in BLUE), .26, 0, 1), ("cut", (1, 0, 1)), ("black", (.003, .003, .0035), .75),
        ("black_satin", (.0105, .0108, .0115), .48), ("soft_black", (.0098, .0100, .0106), .43), ("trim", (.004, .004, .005), .14, 0, .5), ("decal", (.006, .006, .007), .32), ("caliper_letters", (.008, .008, .009), .35), ("letters", (.05, .052, .056), .30, .4),
        ("carbon", (.01, .01, .011), .42, 0, 1), ("chrome", (.68, .69, .71), .07, 1), ("mirror", (.82, .84, .86), .0, 1),
        ("chrome_satin", (.32, .325, .335), .34, 1), ("dark_metal", (.055, .057, .062), .42, .85), ("titanium", (.34, .315, .29), .22, 1), ("gold", (.66, .43, .13), .28, .85), ("gold_brushed", (.78, .58, .30), .42, .75), ("red", (.42, .008, .01), .3), ("plate", (.72, .72, .70), .28, 0, .6),
        ("lamp_dark", (.012, .012, .014), .22), ("lamp_gloss", (.0035, .0035, .0045), .06, 0, 1), ("lamp_inner", (.050, .053, .060), .18, .9),
        ("wheel", (.165, .169, .180), .34, .92, .35), ("disc", (.12, .12, .123), .30, .25), ("caliper", (.88, .50, .006), .30, 0, 1), ("rubber", (.0135, .0135, .0140), .74),
        ("tyre_text", (.034, .034, .035), .55), ("tyre_print", (.42, .42, .43), .5), ("leather", (.0150, .0150, .0158), .44), ("alcantara", (.020, .020, .0215), .95), ("accent", BLUE, .55), ("thread", (.040, .400, .690), .42),
        ("inner", (.010, .010, .011), .85), ("carpet", (.021, .021, .022), 1.), ("accent_dark", (.012, .10, .17), .8), ("piping", (.008, .008, .009), .5), ("door_cloth", (.014, .014, .016), .85),
        ("cushion_cloth", (.014, .014, .016), .95), ("belt", (.026, .285, .520), .52), ("seat_cloth", (.014, .014, .016), .85), ("cage", (.011, .011, .012), .26, 0, .5), ("gauge", (.008, .008, .009), .22)):
        material(name, *a)
    for name in ("paint", "paint_dark", "carbon", "wheel", "caliper", "lamp_gloss"):
        socket(name, Coat_Roughness=.012)
    socket("carbon", Specular_IOR_Level=.22)
    glazing("glass", (.80, .86, .85))
    glazing("lens", (.96, .97, .98))
    material("lens_core", (.20, .23, .29), .02, .25, 1)
    material("drl", (.93, .96, 1), .3, emit=2.6)
    material("light_white", (1, .97, .92), .3, emit=1.6)
    material("light_clear", (.34, .345, .36), .10, .85, 1)
    material("indicator", (.95, .42, .010), .25, 0, 1, emit=.5)
    material("plate_blue", (.01, .06, .42), .3, 0, .6)
    material("light_red", (.48, .002, .004), .12, 0, 1, 1, .9)
    material("lamp_red", (.20, .002, .004), .10, 0, 1)
    material("reflector_red", (.30, .003, .005), .16, .1, 1)
    for name, color, emit in (("screen_ui", (.55, .75, .95), 1.2), ("screen_red", (.85, .02, .03), 1.), ("screen_green", (.10, .75, .20), 1.), ("screen_dim", (.10, .16, .24), .5), ("screen_accent", (.95, .72, .05), 1.2)):
        material(name, color, .3, emit=emit)
    material("screen", (.004, .008, .018), .05, 0, 1, emit=.25)
    material("screen_tile", (.012, .020, .036), .1, 0, 1, emit=.5)

    flake = image("flakes", flakes(), True)
    for mat, k in (("paint", 1.), ("paint_dark", .6)):
        put(mat, sparks(tuple(c * k for c in BLUE)), flake, .60)
        socket(mat, IOR=2.05, Specular_Tint=(*PEARL, 1))
    put("wheel", normal=flake, strength=.35)
    put("carbon", *twill(), .55)
    for mat, (n, c), k in (("leather", hide(), .32), ("alcantara", nap(), .55), ("carpet", loops(), .9), ("belt", strap(), .6)):
        put(mat, c, n, k)
    plastic = image("plastic_grain", normals(noise(256, 1.5, 41), .8), True)
    put("black_satin", normal=plastic, strength=.34)
    put("soft_black", normal=plastic, strength=.07)
    put("cage", normal=plastic, strength=.13)  # powder coat
    brush = image("metal_brush", normals(streaks(), 1.1), True)
    for mat, k in (("chrome_satin", .30), ("titanium", .35), ("dark_metal", .08)):
        put(mat, normal=brush, strength=k)
    put("inner", normal=plastic, strength=.5)
    put("rubber", normal=plastic, strength=.45)
    put("disc", ceramic())
    put("seat_cloth", faded_cloth(BLACK, BLUE, 768, 1024, 14, 1))
    put("door_cloth", faded_cloth(BLACK, BLUE, 1024, 384, 11, 0))
    put("cushion_cloth", perforated((.015, .015, .0162), (.004, .004, .004)))
    # Soft rim of light that short fibres show at a flat angle
    for name, w, r in (("alcantara", .45, .35), ("cushion_cloth", .35, .35), ("seat_cloth", .20, .4), ("door_cloth", .20, .4), ("carpet", .20, .5), ("belt", .15, .4), ("thread", .25, .3)):
        socket(name, Sheen_Weight=w, Sheen_Roughness=r)


def coordinates():
    """Box projection for every part whose material needs a texture and that has no coordinates yet."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and not o.data.uv_layers:
            for name, size in TILE.items():
                if o.data.materials[0] == MATS[name]:
                    uv_box(o, size)
