"""Materials and their textures. Everything is plain Principled plus image textures, so it survives a glTF export."""
import math

import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS

RED = (.500, .0030, .0110)  # New Formula Red, a solid colour
WHITE = (.80, .79, .75)  # Championship White of the wheels
srgb = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
# Size in metres of one texture repeat, for parts without their own coordinates
TILE = {"paint": .100, "lens_red": .032, "lamp_red": .032, "leather": .150, "wheel_leather": .100, "dash_skin": .100, "leather_punched": .054, "soft_plastic": .030, "plastic": .030, "headliner": .030, "carpet": .040, "mat": .032, "boot_felt": .05, "belt": .0125,
        "black_satin": .030, "inner": .040, "rubber": .040, "panel": .022, "knit": .0240, "suede": .032, "aramid": .0320, "boot_mesh": .016, "gauge": .0180, "engine_red": .020, "console": .05}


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


def knit(color, light, n=384, cells=8):
    """Mesh jersey of the seats: staggered raised knots with small dark holes between them."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    row = np.floor(y)
    u, v = (x + .5 * (row % 2)) % 1 - .5, y % 1 - .5
    knot = np.clip(1 - np.hypot(u * 1.75, v * 1.85) ** 2 * 1.5, 0, 1) ** .6
    strand = .55 * np.clip(1 - np.abs((x + y * .5) % 1 - .5) * 5, 0, 1)
    h = np.maximum(knot, strand) + .04 * noise(n, 1.0, 71)
    k = np.clip(h, 0, 1)[..., None]
    return normals(h, 6), rgba(np.array(color) * (.45 + .55 * k) + (np.array(light) - np.array(color)) * k ** 3)


def suede(n=512, holes=8):
    """Punched suede: a soft nap with staggered pinholes."""
    y, x = np.mgrid[0:n, 0:n] / n * holes
    near = lambda dx, dy: np.hypot((x + dx) % 1 - .5, (y + dy) % 1 - .5)
    d = np.minimum(near(0, 0), near(.5, .5))
    pit = np.clip((d - .05) / .05, 0, 1)
    h = noise(n, 1.1, 73) * .10 + noise(n, 5, 74) * .10 + pit
    k = (1 + .07 * noise(n, 26, 75) + .06 * noise(n, 1.3, 76)) * (.35 + .65 * pit)
    return normals(h, 3), rgba(tint((.0070, .0070, .0076), np.clip(k, .2, 2)))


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


def carbon(n=256, cells=4):
    """Carbon-look gauge face: a printed basket weave in two greys."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    warp = (np.floor(x) + np.floor(y)) % 2 == 0
    u, v = x % 1, y % 1
    k = np.where(warp, .55 + .45 * np.sin(u * math.pi), .40 + .32 * np.sin(v * math.pi))
    return rgba(tint((.040, .041, .046), k))


def loops_mat(color, n=512, cells=8):
    """Floor mat of the Type R: a coarse twill of thick loops."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    row = np.floor(y)
    u, v = (x + .25 * row) % 1 - .5, y % 1 - .5
    h = np.clip(1 - (u * 1.8) ** 2 - (v * 1.9) ** 2, 0, 1) ** .5 + .12 * noise(n, 1.2, 81)
    return normals(h, 7), rgba(tint(color, np.clip(.35 + .75 * h, .2, 1.4)))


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


def materials():
    dark, soft = (.0085, .0086, .0092), (.0088, .0089, .0094)
    for name, *a in (  # name, colour, roughness, metal, clear coat
        ("paint", RED, .36, .0, 1), ("cut", (1, 0, 1)), ("black", (.003, .003, .0035), .75), ("black_satin", (.0105, .0108, .0115), .46),
        ("trim", (.0045, .0045, .0055), .10, 0, .8), ("wing", (.0060, .0060, .0068), .22, 0, .9), ("decal", (.004, .004, .0045), .5), ("frame", (.0060, .0062, .0068), .30), ("chrome", (.80, .81, .82), .07, 1), ("chrome_satin", (.42, .425, .43), .30, 1),
        ("mirror", (.82, .84, .86), .0, 1), ("wheel", WHITE, .28, 0, 1), ("wheel_red", (.42, .006, .012), .25, 0, .8), ("wheel_black", (.010, .010, .011), .35), ("nut", (.020, .020, .021), .32, .7), ("plate", (.012, .012, .013), .35, 0, .4), ("plate_text", (.55, .56, .57), .35),
        ("lamp_white", (.74, .735, .71), .20, .10, 1), ("lamp_dark", (.012, .012, .014), .22), ("lamp_chrome", (.86, .87, .88), .10, 1), ("reflector", (.90, .905, .915), .07, 1), ("tail_cell", (.62, .055, .050), .22, .35), ("tail_grid", (.44, .020, .022), .30, .2),
        ("steel", (.42, .41, .40), .30, 1), ("tip", (.72, .72, .73), .10, 1), ("soot", (.010, .0095, .009), .85), ("disc", (.36, .355, .35), .30, .85), ("caliper", (.030, .030, .032), .45, .4), ("cast", (.24, .24, .245), .5, .8),
        ("rubber", (.0135, .0135, .0140), .72), ("tyre_text", (.036, .036, .038), .40), ("tyre_band", (.0125, .0125, .0130), .50), ("frit", (.0022, .0022, .0026), .9), ("inner", (.010, .010, .011), .85),
        ("engine_red", (.36, .008, .012), .55), ("engine_black", (.013, .013, .014), .5), ("engine_text", (.70, .70, .71), .3, .7),
        ("leather", soft, .36), ("dash_skin", dark, .45), ("leather_punched", dark, .5), ("soft_plastic", (.0140, .0142, .0150), .60), ("plastic", (.0145, .0147, .0155), .52), ("thread", (.040, .040, .043), .6), ("headliner", (.0170, .0172, .0185), .95),
        ("carpet", (.30, .004, .010), 1.), ("mat", (.32, .004, .010), 1.), ("boot_felt", (.045, .045, .048), 1.), ("belt", (.10, .105, .115), .55), ("knit", (.018, .018, .020), .85), ("suede", (.015, .015, .016), .9), ("aramid", (.2, .16, .03), .35, 0, 1), ("boot_mesh", (.018, .018, .019), .8),
        ("console", (.33, .335, .345), .27, .92), ("lid", (.40, .405, .415), .20, .95), ("titanium", (.50, .485, .46), .30, 1), ("panel", (.0230, .0232, .0245), .42), ("button", (.0105, .0105, .0115), .42), ("mark", (.62, .63, .64), .5), ("mark_dim", (.20, .20, .21), .5), ("stitch", (.050, .050, .054), .6),
        ("gauge_plate", (.085, .086, .092), .42, .3), ("gauge", (.04, .04, .045), .45), ("gauge_ring", (.46, .006, .018), .16, .2, 1), ("needle_cap", (.006, .006, .007), .3), ("screen", (.030, .004, .005), .10, 0, .8), ("window_black", (.004, .004, .0045), .08, 0, .8), ("drum", (.008, .008, .009), .4),
        ("red", (.42, .008, .01), .3), ("red_plastic", (.50, .010, .012), .30, 0, .5), ("momo", (.75, .52, .02), .4), ("wheel_leather", (.0090, .0090, .0095), .33), ("spoke", (.0135, .0135, .0145), .36, .35), ("brass", (.62, .42, .18), .25, 1), ("alu", (.62, .625, .635), .25, 1), ("sill_plate", (.012, .012, .013), .5), ("rug_edge", (.25, .006, .010), .9)):
        material(name, *a)
    socket("frit", Specular_IOR_Level=0.)
    for name in ("paint", "wheel", "trim", "wing"):
        socket(name, Coat_Roughness=.012)
    socket("paint", Specular_IOR_Level=.10)
    glazing("glass", (.80, .90, .87), light=(.84, .90, .88))
    glazing("glass_rear", (.66, .78, .75), light=(.70, .78, .76))
    orange_peel(("paint",))
    glazing("lens", (.975, .98, .985))
    glazing("lens_red", (.90, .040, .036), .015)
    glazing("lens_amber", (1., .36, .02), .02)
    glazing("lens_rose", (.93, .55, .50), .06)
    glazing("cover", (.97, .97, .975))
    material("lens_core", (.20, .21, .23), .03, .60, 1)
    material("lens_clear", (.74, .76, .79), .07, .45, 1)
    material("indicator", (.95, .17, .004), .14, .55, 1, emit=.05)
    material("reflector_red", (.30, .003, .005), .16, .1, 1)
    material("lamp_red", (.40, .006, .009), .12, 0, 1)
    material("gauge_text", (1., .105, .002), .5, emit=.42)
    material("needle", (.95, .78, .02), .4, emit=.25)
    material("tell_red", (.45, .05, .05), .4)
    material("tell_green", (.02, .30, .26), .4)
    material("key_glow", (1., .42, .10), .4, emit=1.2)
    material("door_light", (1., .88, .70), .4, emit=.0)

    n, c = hide(soft, 1024, 153, folds=1.3)
    put("leather", c, n, .22)
    n, c = hide(dark, cells=88)
    put("dash_skin", c, n, .22)
    n, c = hide((.0090, .0090, .0095), cells=110)
    put("wheel_leather", c, n, .42)
    n, c = hide(dark, cells=54, holes=9)
    put("leather_punched", c, n, .2)
    n, c = loops((.30, .004, .010))
    put("carpet", c, n, .9)
    n, c = loops_mat((.34, .004, .010))
    put("mat", c, n, .9)
    n, c = loops((.045, .045, .048))
    put("boot_felt", c, n, .7)
    n, c = strap((.115, .12, .13))
    put("belt", c, n, .5)
    n, c = knit((.0050, .0050, .0056), (.085, .086, .092))
    put("knit", c, n, .85)
    n, c = suede()
    put("suede", c, n, .55)
    n, c = aramid()
    put("aramid", c, n, .45)
    n, c = knit((.007, .007, .0075), (.038, .038, .041), 256, 4)
    put("boot_mesh", c, n, .9)
    put("gauge", carbon())
    n, c = loops((.0170, .0172, .0185), 256)
    put("headliner", normal=image("headliner_normal", n, True), strength=.25)
    grain = image("plastic_grain", normals(noise(256, 1.5, 41), .8), True)
    for mat, k in (("black_satin", .22), ("inner", .5), ("rubber", .45), ("soft_plastic", .40), ("plastic", .45), ("panel", .14)):
        put(mat, normal=grain, strength=k)
    put("engine_red", normal=image("crackle", normals(np.abs(noise(256, 2.4, 43)), 2.0), True), strength=.6)
    brushed = np.repeat(np.random.default_rng(5).normal(0, 1, (1, 256)), 256, 0) * .4 + noise(256, .8, 44) * .5
    put("console", normal=image("brushed", normals(brushed, .35), True), strength=.035)
    flute = image("lens_flutes", prisms(ribs=True), True)
    put("lens_red", normal=flute, strength=.35)
    put("lamp_red", normal=image("lens_prisms", prisms(), True), strength=.45)
    put("disc", steel())
    y, x = np.mgrid[0:64, 0:64] / 64
    put("tyre_band", normal=image("tyre_ribs", normals(np.abs(((x * 8 + y * 2) % 1) * 2 - 1) ** 1.5, 3.2), True), strength=.9)
    for name, w, r in (("carpet", .08, .5), ("mat", .06, .5), ("boot_felt", .3, .5), ("belt", .15, .4), ("headliner", .25, .5), ("knit", .08, .5), ("suede", .14, .40)):
        socket(name, Sheen_Weight=w, Sheen_Roughness=r)
    for name in ("carpet", "mat"):
        socket(name, Sheen_Tint=(1, .12, .12, 1))


def coordinates():
    """Box projection for every part whose material needs a texture and that has no coordinates yet."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and not o.data.uv_layers:
            for name, size in TILE.items():
                if o.data.materials[0] == MATS[name]:
                    uv_box(o, size)
