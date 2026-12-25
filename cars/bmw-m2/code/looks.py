"""Materials and their textures. Everything is plain Principled plus image textures, so it survives a glTF export."""
import math

import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS

YELLOW = (.530, .610, .008)  # Sao Paulo Yellow: a solid yellow with a strong green cast
JET = (.0042, .0043, .0048)  # Jet Black of the wheels
srgb = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
# Size in metres of one texture repeat, for parts without their own coordinates
TILE = {"paint": .100, "leather": .150, "wheel_leather": .100, "dash_skin": .100, "leather_punched": .054, "soft_plastic": .030, "plastic": .030, "headliner": .030, "carpet": .040, "mat": .040, "boot_felt": .05, "belt": .0125,
        "black_satin": .030, "lip": .030, "seal": .030, "inner": .040, "rubber": .040, "panel": .022, "suede": .040, "suede_door": .040}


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


def suede(color=(.0095, .0095, .0100), n=512):
    """Synthetic suede: soft nap in large, faint patches."""
    h = noise(n, 1.1, 73) * .5 + noise(n, 4, 74) * .3
    return normals(h, .9), rgba(tint(color, np.clip(1 + .10 * noise(n, 26, 75) + .09 * noise(n, 1.3, 76), .3, 2)))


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


def materials():
    dark, soft = (.0095, .0096, .0102), (.0095, .0096, .0102)
    for name, *a in (  # name, colour, roughness, metal, clear coat
        ("paint", YELLOW, .32, .0, 1), ("cut", (1, 0, 1)), ("black", (.003, .003, .0035), .75), ("black_satin", (.0105, .0108, .0115), .46), ("lip", (.0085, .0087, .0092), .55), ("seal", (.0045, .0045, .0050), .50),
        ("trim", (.0045, .0045, .0055), .10, 0, .8), ("wing", (.0060, .0060, .0068), .20, 0, .9), ("decal", (.004, .004, .0045), .5), ("chrome", (.80, .81, .82), .07, 1), ("chrome_satin", (.42, .425, .43), .30, 1), ("badge_black", (.23, .235, .245), .16, 1),
        ("mirror", (.82, .84, .86), .0, 1), ("wheel", JET, .22, .0, 1), ("wheel_black", (.010, .010, .011), .35), ("nut", (.014, .014, .015), .30, .7), ("plate", (.012, .012, .013), .35, 0, .4), ("plate_text", (.55, .56, .57), .35),
        ("lamp_dusk", (.075, .078, .084), .24, .8), ("lamp_satin", (.36, .365, .37), .30, .9), ("lamp_dark", (.012, .012, .014), .22), ("reflector", (.90, .905, .915), .055, 1),
        ("steel", (.42, .41, .40), .30, 1), ("tip", (.030, .030, .032), .16, .9), ("soot", (.010, .0095, .009), .85), ("disc", (.36, .355, .35), .30, .85), ("caliper", (.50, .006, .008), .28, .0, .8), ("badge_blue", (.010, .20, .56), .16, 0, 1), ("badge_white", (.78, .79, .80), .22, 0, 1), ("m_light", (.06, .33, .72), .25, 0, .8), ("m_blue", (.012, .035, .22), .25, 0, .8), ("m_red", (.62, .010, .018), .25, 0, .8), ("radiator", (.030, .031, .033), .42, .6), ("cast", (.24, .24, .245), .5, .8), ("wire", (.20, .070, .035), .5),
        ("rubber", (.0135, .0135, .0140), .72), ("tyre_text", (.036, .036, .038), .40), ("tyre_band", (.0125, .0125, .0130), .50), ("frit", (.0022, .0022, .0026), .9), ("inner", (.010, .010, .011), .85),
        ("leather", soft, .37), ("dash_skin", dark, .46), ("leather_punched", dark, .5), ("soft_plastic", (.0140, .0142, .0150), .60), ("plastic", (.0145, .0147, .0155), .52), ("thread", (.62, .40, .035), .6), ("thread_grey", (.30, .30, .29), .6), ("headliner", (.0170, .0172, .0185), .95),
        ("carpet", (.0125, .0125, .0132), 1.), ("mat", (.0125, .0125, .0132), 1.), ("rug_edge", (.0100, .0100, .0105), .9), ("boot_felt", (.0180, .0180, .0190), 1.), ("belt", (.100, .102, .108), .55), ("suede", (.015, .015, .016), .9), ("suede_door", (.017, .017, .018), .9),
        ("panel", (.0230, .0232, .0245), .42), ("button", (.019, .019, .020), .42), ("mark", (.62, .63, .64), .5), ("mark_dim", (.20, .20, .21), .5), ("stitch", (.24, .245, .25), .6), ("mark_blue", (.02, .16, .55), .5), ("mark_red", (.60, .015, .012), .5),
        ("gauge", (.0035, .0035, .0040), .5), ("screen", (.006, .006, .007), .10, 0, .8), ("window_black", (.004, .004, .0045), .08, 0, .8), ("drum", (.008, .008, .009), .4), ("display", (.075, .082, .070), .25, 0, .5),
        ("red", (.42, .008, .01), .3), ("red_plastic", (.50, .010, .012), .30, 0, .5), ("wheel_leather", (.0125, .0125, .0132), .40), ("spoke", (.0135, .0135, .0145), .36, .35), ("brass", (.62, .42, .18), .25, 1), ("alu", (.62, .625, .635), .25, 1), ("ball", (.66, .665, .67), .30, 1), ("sill_plate", (.40, .405, .41), .34, 1)):
        material(name, *a)
    socket("frit", Specular_IOR_Level=0.)
    for name in ("paint", "wheel", "trim", "wing"):
        socket(name, Coat_Roughness=.010)
    socket("paint", Specular_IOR_Level=.25)
    orange_peel(("paint",))
    glazing("glass", (.80, .90, .87), light=(.84, .90, .88))
    glazing("glass_rear", (.70, .81, .78), light=(.74, .82, .80))
    glazing("lens", (.975, .98, .985))
    glazing("lens_smoke", (.80, .77, .77))
    material("guide", (.86, .88, .90), .16, .25, 1)
    material("lamp_smoke", (.055, .050, .052), .10, .55, 1)
    material("lamp_red_off", (.16, .004, .005), .20, .2, .5)
    glazing("lens_red_dark", (.42, .010, .012), .01)
    glazing("lens_amber", (.98, .42, .035), .02)
    glazing("cover", (.97, .97, .975))
    material("lens_core", (.30, .31, .33), .03, .60, 1)
    material("lens_clear", (.74, .76, .79), .07, .45, 1)
    material("indicator", (.95, .24, .008), .12, .60, 1, emit=.03)
    material("lamp_red", (.80, .010, .014), .16, .20, 1, emit=.10)
    material("lamp_red_ring", (.50, .006, .009), .10, .65, 1)
    material("gauge_red", (.80, .010, .004), .5, emit=.34)
    material("gauge_orange", (.90, .110, .002), .5, emit=.30)
    material("gauge_white", (.95, .93, .85), .5, emit=.45)
    material("gauge_off", (.045, .010, .008), .5)
    material("gauge_red_dim", (.42, .010, .012), .5, emit=.35)
    material("mark_blue_light", (.35, .52, .75), .5, emit=.10)
    material("tell_red", (.45, .05, .05), .4)
    material("tell_green", (.02, .45, .10), .4)
    material("tell_amber", (.60, .26, .02), .4)
    material("door_light", (1., .88, .70), .4, emit=.0)

    # Cabin of the M2: matt Dark Graphite trim, screens and the lit door pattern
    material("graphite", (.050, .052, .056), .34, .75)
    material("pearl", (.16, .163, .17), .30, .6)
    material("button_gloss", (.008, .008, .009), .14, 0, .6)
    material("vent_blade", (.030, .030, .032), .32, .3)
    material("red_leather", (.42, .008, .012), .42)
    material("steel_brushed", (.55, .555, .56), .28, 1)
    material("badge_lit", (.75, .85, .95), .4, emit=.45)
    for name, c, e in (("screen_night", (.002, .004, .010), .20), ("screen_map", (.004, .008, .016), .35), ("screen_street", (.035, .055, .085), .40), ("screen_panel", (.004, .012, .032), .40), ("screen_white", (.80, .83, .86), .40),
                       ("screen_grey", (.24, .27, .31), .35), ("screen_blue", (.002, .060, .42), .75), ("screen_ice", (.040, .30, .66), .55), ("screen_red", (.62, .002, .006), .60), ("screen_pink", (.62, .06, .06), .40),
                       ("m_glow_red", (.55, .002, .006), .30), ("m_glow_blue", (.003, .025, .30), .40), ("m_glow_ice", (.06, .28, .60), .28)):
        material(name, c, .5, emit=e)
    material("display", (.0030, .0030, .0036), .05, 0, .8)

    n, c = hide(soft, 1024, 153, folds=1.3)
    put("leather", c, n, .22)
    n, c = hide(dark, cells=88)
    put("dash_skin", c, n, .22)
    n, c = hide((.0090, .0090, .0095), cells=110)
    put("wheel_leather", c, n, .36)
    n, c = hide(dark, cells=54, holes=9)
    put("leather_punched", c, n, .2)
    n, c = loops((.0120, .0120, .0128))
    put("carpet", c, n, .8)
    n, c = cobbles()
    put("mat", c, n, .8)
    n, c = loops((.0180, .0180, .0190))
    put("boot_felt", c, n, .7)
    n, c = strap((.040, .041, .044))
    put("belt", c, n, .5)
    n, c = suede()
    put("suede", c, n, .5)
    n, c = suede((.0115, .0115, .0122))
    put("suede_door", c, n, .5)
    n, c = loops((.0170, .0172, .0185), 256)
    put("headliner", normal=image("headliner_normal", n, True), strength=.25)
    grain = image("plastic_grain", normals(noise(256, 1.5, 41), .8), True)
    for mat, k in (("black_satin", .22), ("lip", .3), ("seal", .25), ("inner", .5), ("rubber", .45), ("soft_plastic", .40), ("plastic", .45), ("panel", .14)):
        put(mat, normal=grain, strength=k)
    put("disc", steel())
    y, x = np.mgrid[0:64, 0:64] / 64
    put("tyre_band", normal=image("tyre_ribs", normals(np.abs(((x * 8 + y * 2) % 1) * 2 - 1) ** 1.5, 3.2), True), strength=.9)
    for name, w, r in (("carpet", .07, .5), ("mat", .06, .5), ("boot_felt", .08, .5), ("belt", .15, .4), ("headliner", .25, .5), ("suede", .14, .4), ("suede_door", .14, .4)):
        socket(name, Sheen_Weight=w, Sheen_Roughness=r)


def coordinates():
    """Box projection for every part whose material needs a texture and that has no coordinates yet."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and not o.data.uv_layers:
            for name, size in TILE.items():
                if o.data.materials[0] == MATS[name]:
                    uv_box(o, size)
