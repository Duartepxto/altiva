"""Materials and their textures. Everything is plain Principled plus image textures, so it survives a glTF export."""
import math

import bpy
import numpy as np

from kit import *  # noqa: F403
from kit import MATS

ROSSO = (.46, .0050, .0040)  # Rosso Corsa of the presentation car
srgb = lambda c: np.clip(c, 0, 1) ** (1 / 2.2)
# Size in metres of one texture repeat, for parts without their own coordinates
TILE = {"paint": .100, "carbon": .0145, "carbon_matt": .0145, "carbon_dark": .0145, "plastic": .030, "rubber": .040, "inner": .040, "black_satin": .030, "suede": .040, "belt": .0125, "belt_red": .0125, "mesh_cloth": .012,
        "carpet": .040, "foam": .030, "heat": .050, "net": .0125, "cloth": .010, "hose_dark": .02, "cast": .030, "panel": .022, "bodyblack": .100, "grip": .012}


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


def loops(color, n=512):
    h = noise(n, 2.6, 21) + .6 * noise(n, 1.2, 22)
    return normals(h, 1.5), rgba(tint(color, np.clip(1 + .30 * h, .35, 1.9)))


def strap(color, n=256):
    """Belt: fine ribs with a herringbone, 8 ribs per repeat."""
    y, x = np.mgrid[0:n, 0:n] / n
    rib = np.abs(np.sin(8 * math.pi * x)) ** .7
    slope = np.sin(2 * math.pi * (8 * y + 2 * np.abs((4 * x) % 2 - 1)))
    h = rib * (.75 + .25 * slope)
    return normals(h, 9), rgba(tint(color, .62 + .40 * h))


def spacer(color=(.0125, .0125, .0135), n=256, cells=8):
    """Open spacer cloth of the seat pads: staggered holes over a dark ground."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    near = lambda dx, dy: np.hypot((x + dx) % 1 - .5, (y + dy) % 1 - .5)
    d = np.minimum(near(0, 0), near(.5, .5))
    h = np.clip((d - .16) / .12, 0, 1)
    return normals(h, 6), rgba(tint(color, .18 + .95 * h + .05 * noise(n, 1.2, 5)))


def suede(color=(.0095, .0095, .0100), n=512):
    h = noise(n, 1.1, 73) * .5 + noise(n, 4, 74) * .3
    return normals(h, .9), rgba(tint(color, np.clip(1 + .10 * noise(n, 26, 75) + .09 * noise(n, 1.3, 76), .3, 2)))


def steel(n=256):
    """Brake disc: fine turned rings with a little wear."""
    r = np.random.default_rng(31)
    line = np.repeat(r.uniform(.85, 1.1, n // 2), 2)[:, None]
    return rgba(tint((.36, .355, .35), line * (1 + .05 * noise(n, 9, 32))))


def crumple(n=512):
    """Heat-shield foil: a net of soft creases."""
    h = np.abs(noise(n, 9, 51)) + .5 * np.abs(noise(n, 4, 52))
    return normals(h, 5)


def prisms(n=256, cells=8, ribs=False):
    """Moulded optics on the inside of a lamp lens: small pyramids, or upright flutes."""
    y, x = np.mgrid[0:n, 0:n] / n * cells
    tri = lambda t: np.abs(t % 1 - .5) * 2
    return normals((tri(x) if ribs else np.maximum(tri(x), tri(y))) * n / cells / 2, .55)


# ---------------------------------------------------------------- node set-up
def image(name, px, data=False):
    im = texture(name, px)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


def put(mat, color=None, normal=None, strength=1.):
    if color is not None:
        textured(mat, color if isinstance(color, bpy.types.Image) else image(f"{mat}_color", color))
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


def orange_peel(names, n=512):
    """The faint waviness of sprayed lacquer, only in the clear coat: reflections stop looking like a computer mirror."""
    im = image("orange_peel", normals(noise(n, 26, 91), 2.4), True)
    for name in names:
        nt = MATS[name].node_tree
        t, m = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
        t.image, m.inputs["Strength"].default_value = im, .012
        nt.links.new(t.outputs["Color"], m.inputs["Color"])
        nt.links.new(m.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Coat Normal"])


def materials():
    for name, *a in (  # name, colour, roughness, metal, clear coat
        ("paint", ROSSO, .30, .0, 1), ("cut", (1, 0, 1)), ("black", (.003, .003, .0035), .75), ("black_satin", (.0105, .0108, .0115), .46), ("bodyblack", (.0070, .0072, .0080), .33, 0, .55), ("trim", (.0045, .0045, .0055), .10, 0, .8), ("decal", (.0042, .0042, .0048), .42, 0, .6),
        ("carbon", (.02, .02, .021), .38, 0, 1), ("carbon_matt", (.02, .02, .021), .42, 0, .35), ("carbon_dark", (.010, .010, .011), .45, 0, .5),
        ("white", (.78, .78, .77), .30, 0, .9), ("green", (.004, .245, .060), .30, 0, .9), ("red_vinyl", (.52, .006, .006), .30, 0, .9), ("grey_vinyl", (.30, .30, .31), .35, 0, .8), ("yellow", (.86, .52, .004), .32, 0, .8), ("pale_blue", (.27, .43, .56), .42, 0, .6),
        ("chrome", (.80, .81, .82), .07, 1), ("chrome_satin", (.42, .425, .43), .30, 1), ("mirror", (.82, .84, .86), .0, 1), ("wheel", (.40, .405, .415), .29, .92, .25), ("wheel_dark", (.115, .117, .122), .34, .85, .2), ("wheel_edge", (.42, .425, .43), .22, 1), ("nut", (.060, .061, .064), .28, .85), ("nut_blue", (.02, .09, .36), .28, .8),
        ("lamp_dusk", (.018, .0185, .020), .24, .4), ("lamp_dark", (.008, .008, .009), .22), ("reflector", (.90, .905, .915), .055, 1), ("bezel", (.010, .010, .0112), .12, .2, .6),
        ("steel", (.42, .41, .40), .30, 1), ("inconel", (.30, .262, .225), .26, 1), ("tip", (.50, .47, .44), .20, 1), ("soot", (.010, .0095, .009), .85), ("disc", (.36, .355, .35), .30, .85), ("caliper", (.40, .405, .41), .34, .85), ("cast", (.24, .24, .245), .5, .8), ("wire", (.30, .285, .26), .34, .9), ("mesh", (.34, .325, .30), .34, .95), ("mesh_black", (.012, .012, .013), .42, .3),
        ("rubber", (.0125, .0125, .0130), .74), ("tyre_text", (.88, .56, .012), .48), ("frit", (.0022, .0022, .0026), .9), ("inner", (.0100, .0100, .0110), .72),
        ("plastic", (.0145, .0147, .0155), .52), ("panel", (.0170, .0172, .0185), .42), ("screw", (.50, .505, .51), .30, 1), ("bolt_black", (.020, .020, .021), .36, .8), ("alu", (.62, .625, .635), .28, 1), ("alu_dark", (.20, .202, .208), .32, .95), ("gold", (.78, .52, .16), .25, 1), ("brass", (.62, .42, .18), .25, 1), ("titan", (.34, .32, .30), .30, 1),
        ("cage", (.36, .365, .38), .36, .55, .35), ("tub", (.33, .335, .35), .42, .45, .25), ("alu_painted", (.40, .40, .405), .38, .6, .1), ("dash", (.0085, .0085, .0090), .80), ("wheel_face", (.0105, .0105, .0110), .44, 0, .15), ("wheel_grip", (.0110, .0110, .0115), .50), ("steel_dark", (.080, .081, .084), .30, .9), ("knob_silver", (.44, .445, .45), .34, .75), ("gold_anod", (.72, .33, .03), .26, .9), ("column", (.46, .455, .44), .24, .9), ("display_case", (.0125, .0128, .0135), .46, .2), ("hose_dark", (.020, .020, .021), .75), ("floor_black", (.010, .010, .0105), .55), ("cloth", (.0115, .0115, .0125), .92), ("label_yellow", (.80, .47, .008), .55), ("orange", (.72, .16, .008), .32, .5), ("cast_black", (.018, .018, .019), .45, .3), ("led_off", (.10, .10, .105), .4), ("suede", (.010, .010, .0105), .92), ("belt", (.010, .010, .011), .55), ("belt_red", (.50, .006, .008), .55), ("mesh_cloth", (.0125, .0125, .0135), .88), ("foam", (.012, .012, .013), .95), ("net", (.010, .010, .011), .7), ("grip", (.014, .014, .015), .85), ("heat", (.70, .705, .71), .24, 1), ("carpet", (.0125, .0125, .0132), 1.),
        ("mark", (.62, .63, .64), .5), ("mark_red", (.60, .015, .012), .5), ("mark_yellow", (.80, .50, .01), .5), ("mark_white", (.72, .73, .74), .5), ("mark_green", (.02, .52, .10), .5), ("mark_blue", (.02, .09, .75), .5), ("mark_orange", (.78, .30, .03), .5), ("red", (.52, .008, .008), .30, 0, .5), ("red_anod", (.50, .010, .012), .24, .9), ("blue_anod", (.015, .10, .46), .24, .9), ("hose", (.10, .10, .105), .5, .5), ("hose_blue", (.02, .10, .42), .4, .2, .3), ("hose_red", (.48, .02, .02), .4, .2, .3), ("yellow_box", (.75, .46, .01), .5), ("extinguisher", (.55, .010, .010), .28, 0, .9), ("screen", (.004, .004, .005), .08, 0, .8)):
        material(name, *a)
    socket("frit", Specular_IOR_Level=0.)
    socket("dash", Specular_IOR_Level=.18)
    for name in ("paint", "carbon", "white", "green", "red_vinyl", "trim"):
        socket(name, Coat_Roughness=.012)
    socket("paint", Specular_IOR_Level=.05)
    orange_peel(("paint",))
    glazing("glass", (.86, .92, .90), light=(.90, .93, .92))
    glazing("lexan", (.80, .82, .83), .004, light=(.84, .86, .87))
    glazing("lens", (.955, .96, .97))
    glazing("smoke", (.20, .185, .19), .01, light=(.30, .27, .27))
    material("reflector_dark", (.40, .37, .37), .18, .9)
    glazing("lens_red", (.62, .012, .012), .01)
    glazing("cover", (.94, .945, .95), .01)
    material("drl", (.80, .82, .85), .16, .15, 1)
    material("lens_core", (.30, .31, .33), .03, .60, 1)
    material("lamp_red", (.70, .010, .012), .16, .20, 1)
    material("rain_red", (.70, .012, .012), .16, .20, 1)
    for name, c, e in (("display", (.008, .010, .013), .0), ("lcd_white", (.90, .93, .95), .95), ("lcd_green", (.012, .46, .05), .75), ("lcd_red", (.62, .010, .010), .75), ("lcd_yellow", (.85, .50, .010), .75), ("lcd_blue", (.008, .13, .62), .75), ("lcd_grey", (.12, .13, .14), .5), ("lcd_dark", (.018, .019, .022), .15)):
        material(name, c, .35, emit=e)
    for name, c in (("btn_red", (.62, .010, .010)), ("btn_green", (.010, .36, .050)), ("btn_blue", (.012, .10, .52)), ("btn_yellow", (.82, .50, .010)), ("btn_white", (.74, .745, .75)), ("btn_orange", (.80, .20, .008)), ("btn_black", (.012, .012, .013)), ("btn_purple", (.20, .03, .42)), ("btn_cyan", (.03, .42, .62)), ("btn_pink", (.72, .08, .30))):
        material(name, c, .34, 0, .3)

    for mat, args, k in (("carbon", (), .55), ("carbon_matt", (.0260, .0085), .55), ("carbon_dark", (.0115, .0040), .45)):
        c, n = twill(*args)
        put(mat, c, n, k)
    n, c = strap((.0105, .0105, .0115))
    put("belt", c, n, .5)
    put("net", c, n, .6)
    n, c = strap((.50, .006, .008))
    put("belt_red", c, n, .5)
    n, c = spacer()
    put("mesh_cloth", c, n, .7)
    put("cloth", c, n, .6)
    n, c = suede()
    put("suede", c, n, .5)
    n, c = loops((.0120, .0120, .0128))
    put("carpet", c, n, .8)
    put("heat", normal=crumple(), strength=.8)
    grain = image("plastic_grain", normals(noise(256, 1.5, 41), .8), True)
    for mat, k in (("black_satin", .22), ("inner", .4), ("rubber", .45), ("plastic", .45), ("panel", .14), ("foam", .8), ("cast", .5), ("grip", .9)):
        put(mat, normal=grain, strength=k)
    put("disc", steel())
    for name, w, r in (("cloth", .10, .5), ("net", .10, .4), ("carpet", .07, .5), ("belt", .10, .4), ("belt_red", .10, .4), ("mesh_cloth", .10, .5), ("suede", .14, .4)):
        socket(name, Sheen_Weight=w, Sheen_Roughness=r)


def coordinates():
    """Box projection for every part whose material needs a texture and that has no coordinates yet."""
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and not o.data.uv_layers:
            for m in o.data.materials:
                size = next((s for name, s in TILE.items() if m == MATS[name]), None)
                if size:
                    uv_box(o, size)
                    break
