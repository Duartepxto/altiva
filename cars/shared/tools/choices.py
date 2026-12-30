"""What can be chosen on each car in the configurator, and how the model changes for it. Used by options.py.

The factory colours and equipment, with their sources, are in docs/CONFIGURADOR.md. Colours are linear."""
import os
import sys

import bpy
from mathutils import Matrix, Vector

CARS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))

# colour, roughness, metal. None leaves the car as it was modelled
PAINTS = {
    "porsche-911-gt3-rs": {"azul": None, "branco": ((.76, .76, .75), .30, 0.), "preto": ((.0035, .0035, .004), .25, 0.), "vermelho": ((.50, .010, .008), .28, 0.),
                           "amarelo": ((.80, .45, .004), .28, 0.), "verde-python": ((.085, .36, .045), .28, 0.), "prata": ((.40, .405, .41), .30, .75)},
    "ferrari-296-gt3": {"vermelho": None, "amarelo": ((.84, .50, .008), .30, 0.), "branco": ((.76, .76, .75), .30, 0.), "azul": ((.008, .050, .21), .30, 0.)},
    "bmw-m2-cs": {"velvet": None, "preto": ((.0022, .0026, .0042), .30, 0.), "cinzento": ((.165, .176, .19), .32, .45), "portimao": ((.012, .105, .36), .32, .50)},
    "bmw-m2-m-performance": {"branco": None, "preto": ((.0022, .0026, .0042), .30, 0.), "cinzento": ((.165, .176, .19), .32, .45), "zandvoort": ((.022, .165, .36), .30, 0.), "vermelho": ((.36, .008, .010), .32, .45)},
    "honda-nsx-r": {"vermelho": None, "branco": ((.79, .77, .68), .30, 0.), "preto": ((.002, .002, .002), .30, 0.), "prata": ((.42, .43, .45), .32, .70),
                    "amarelo": ((.80, .44, .005), .30, 0.), "monte-carlo": ((.005, .030, .20), .32, .40), "midnight": ((.0065, .0060, .021), .32, .40)},
    "honda-s2000-cr": {"preto": None, "apex": ((.005, .052, .30), .32, .40), "branco": ((.77, .77, .75), .30, 0.), "amarelo": ((.80, .44, .005), .30, 0.)},
    "honda-accord-tourer": {"preto": None, "branco": ((.75, .75, .72), .32, .05), "prata": ((.50, .51, .515), .32, .72), "grafite": ((.075, .080, .088), .32, .60),
                            "vermelho": ((.105, .004, .007), .32, .45), "cobalto": ((.005, .016, .088), .32, .50)},
}
WHEELS = {  # colour, roughness, metal; or the name of a function that brings other wheels
    "porsche-911-gt3-rs": {"cinza": None, "preto": ((.008, .008, .009), .42, .30), "prata": ((.56, .565, .575), .30, .88), "indigo": ((.012, .040, .20), .34, .65)},
    "ferrari-296-gt3": {"cinza": None, "preto": ((.012, .012, .013), .36, .40), "dourado": ((.52, .33, .12), .34, .88)},
    "bmw-m2-m-performance": {"ouro": None, "jet": "m2_wheels", "prata": "m2_wheels_silver"},
}
CALIPERS = {"porsche-911-gt3-rs": {"amarelas": None, "vermelhas": (.50, .008, .010), "pretas": (.006, .006, .007)}}
CABINS = {
    "porsche-911-gt3-rs": {f"{s}-{c}": (s, c) for s in ("baquets", "desportivos") for c in ("azul", "prata", "vermelho")},
    "bmw-m2-m-performance": {"sport-preto": None, "sport-cognac": "cognac", "carbono": "m_carbon"},
    "honda-nsx-r": {"preto": None, "vermelho": "red_recaro"},
    "honda-accord-tourer": {"bege": None, "preto": "black_leather"},
}


def shader(m):
    return m.node_tree.nodes["Principled BSDF"]


def plain(m, color, rough=None, metal=None):
    """Gives a material one colour, whatever it had."""
    p = shader(m)
    for link in list(p.inputs["Base Color"].links):
        m.node_tree.links.remove(link)
    p.inputs["Base Color"].default_value = (*color, 1)
    if rough is not None:
        p.inputs["Roughness"].default_value = rough
    if metal is not None:
        p.inputs["Metallic"].default_value = metal


def dye(m, color):
    """Another colour for leather or cloth: the picture of its grain keeps its light and dark."""
    t, p = m.node_tree, shader(m)
    slot = p.inputs["Base Color"]
    if not slot.links:
        return plain(m, color)
    source, mean = slot.links[0].from_socket, sum(slot.default_value[:3]) / 3
    grey, scale = t.nodes.new("ShaderNodeRGBToBW"), t.nodes.new("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs[0].default_value = [c / mean for c in color]
    t.links.new(source, grey.inputs[0])
    t.links.new(grey.outputs[0], scale.inputs["Scale"])
    t.links.new(scale.outputs[0], slot)


def turned(m, hue, strength):
    """Moves the hue of a printed cloth."""
    t, slot = m.node_tree, shader(m).inputs["Base Color"]
    n = t.nodes.new("ShaderNodeHueSaturation")
    n.inputs["Hue"].default_value, n.inputs["Saturation"].default_value = hue, strength
    t.links.new(slot.links[0].from_socket, n.inputs["Color"])
    t.links.new(n.outputs[0], slot)


def bring(blend, wanted):
    """Objects of another car's file, by name, in the open file. They share its materials wherever the names agree."""
    have = {m.name for m in bpy.data.materials}
    old = set(bpy.data.objects)
    with bpy.data.libraries.load(f"{CARS}/{blend}") as (there, here):
        here.objects = [n for n in there.objects if wanted(n)]
    new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.name not in bpy.context.scene.objects:
            bpy.context.scene.collection.objects.link(o)
        for s in o.material_slots:
            base = s.material and s.material.name.rpartition(".")[0]
            if base in have and base != "wheel":
                s.material = bpy.data.materials[base]
    return new


FRONT_SEAT = lambda n: n.startswith("seat_") and "rear" not in n


class Car:
    """The open model, ready to change. Every option shows some objects, hides others and lends its own materials."""

    def __init__(self, slug):
        self.slug = slug
        self.paints, self.wheels = PAINTS[slug], WHEELS.get(slug, {"serie": None})
        self.calipers, self.cabins = CALIPERS.get(slug, {"serie": None}), CABINS.get(slug, {"serie": None})
        self.body = [m for m in (bpy.data.materials.get(n) for n in ("paint", "paint_dark")) if m]
        self.first = {m.name: m.copy() for m in self.body}
        self.swaps = {}  # option -> (objects of its own, material -> material)
        self.stock = {}
        self.of = lambda name: [o for o in bpy.data.collections[name].all_objects]
        self.seats = [o for o in self.of("Interior") if FRONT_SEAT(o.name)]
        self.rims = self.of("Wheels")
        made = {}
        for kind, table in (("wheel", self.wheels), ("caliper", self.calipers), ("cabin", self.cabins)):
            for key, how in table.items():
                if how is None:
                    self.swaps[kind, key] = ([], {})
                elif isinstance(how, str):
                    self.swaps[kind, key] = getattr(self, how)(made)
                elif kind == "cabin":
                    self.swaps[kind, key] = self.rs_cabin(*how, made)
                else:
                    name, look = ("wheel", how) if kind == "wheel" else ("caliper", (how, None, None))
                    m = bpy.data.materials[name].copy()
                    plain(m, *look)
                    table_ = {name: m}
                    if kind == "caliper" and key == "pretas":
                        table_["caliper_letters"] = bpy.data.materials["caliper_letters"].copy()
                        plain(table_["caliper_letters"], (.72, .72, .70))
                    if self.slug.startswith("ferrari"):  # the inner faces of the arms are a shade darker
                        table_["wheel_dark"] = bpy.data.materials["wheel_dark"].copy()
                        plain(table_["wheel_dark"], [c * .5 for c in how[0]], how[1], how[2])
                    self.swaps[kind, key] = ([], table_)
        self.extra = {k: v for k, v in made.items()}
        self.slots = [(s, s.material) for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") for s in o.material_slots if s.material]
        for s, m in self.slots:
            s.link = "OBJECT"
            s.material = m

    # ---- other parts
    def m2_wheels(self, made, silver=False):
        """The wheels the M2 leaves the factory with, in place of the M Performance ones."""
        if "wheels" not in made:
            names = {o.name for o in self.rims}
            made["wheels"] = bring("bmw-m2/m2.blend", lambda n: n in names or n.startswith(("rim_", "spokes_", "tyre_", "wheel_", "nut_well", "valve_", "brake_", "caliper_")))
        own = next(m for o in made["wheels"] if o.type == "MESH" for m in o.data.materials if m and m.name.startswith("wheel."))
        table = {}
        if silver:
            table[own.name] = own.copy()
            plain(table[own.name], (.50, .505, .515), .28, .85)
        return made["wheels"], table

    def m2_wheels_silver(self, made):
        return self.m2_wheels(made, True)

    def m_carbon(self, made):
        """The M Carbon bucket seats: those of the CS, with the M2 emblem in the place of its letters."""
        new = bring("bmw-m2/m2_cs.blend", lambda n: FRONT_SEAT(n) and (not n.startswith("seat_badge_") or n.startswith(("seat_badge_rim_", "seat_badge_plate_"))))
        middle = lambda o: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
        for tag in "LR":
            own, other = bpy.data.objects[f"seat_badge_plate_{tag}"], next(o for o in new if o.name.startswith(f"seat_badge_plate_{tag}"))
            a, b = middle(own), middle(other)
            move = Matrix.Translation(b + Vector((-.0012, 0, 0))) @ Matrix.Scale(.86, 4) @ Matrix.Translation(-a)
            for o in self.seats:
                if o.name.startswith(f"seat_badge_{tag}"):
                    c = o.copy()
                    c.matrix_world = move @ o.matrix_world
                    bpy.context.scene.collection.objects.link(c)
                    new.append(c)
        return new, {}

    def cognac(self, made):
        m = bpy.data.materials["leather"].copy()
        dye(m, (.135, .046, .017))
        thread = bpy.data.materials["stitch"].copy()
        plain(thread, (.20, .080, .032))
        where = lambda o: o.name.startswith(("seat_", "door_trim_leather", "rear_"))
        return [], {("leather", where): m, ("stitch", where): thread}

    def red_recaro(self, made):
        table = {}
        where = lambda o: o.name.startswith("seat_")
        for name, color in (("suede", (.20, .004, .007)), ("knit", (.18, .004, .006)), ("leather_punched", (.18, .004, .006)), ("leather", (.17, .004, .006))):
            m = bpy.data.materials[name].copy()
            dye(m, color)
            table[name, where] = m
        return [], table

    def black_leather(self, made):
        """Black leather and grey roof lining: everything that is beige changes."""
        table = {}
        for name, color in (("beige_leather", (.0150, .0150, .0160)), ("beige_perforated", (.0140, .0140, .0150)), ("beige_plastic", (.0180, .0180, .0190)), ("beige_thread", (.16, .165, .17)),
                            ("beige_carpet", (.0130, .0130, .0130)), ("beige_belt", (.020, .020, .021)), ("headliner", (.27, .275, .28))):
            table[name] = bpy.data.materials[name].copy()
            dye(table[name], color)
        return [], table

    def rs_cabin(self, seat, color, made):
        new = []
        if seat == "desportivos":
            if "seats" not in made:
                sys.path.insert(0, f"{CARS}/{self.slug}/code")
                import sport_seats
                made["seats"] = sport_seats.build()
            new = made["seats"]
        if color == "azul":
            return new, {}
        if color not in made:
            grey = color == "prata"
            made[color] = table = {}
            for name, c in (("thread", (.46, .47, .48) if grey else (.55, .010, .012)), ("accent", (.30, .305, .31) if grey else (.42, .008, .010)), ("belt", (.030, .030, .032) if grey else (.40, .008, .010))):
                table[name] = bpy.data.materials[name].copy()
                dye(table[name], c)
            for name in ("seat_cloth", "door_cloth", "cushion_cloth"):
                table[name] = bpy.data.materials[name].copy()
                turned(table[name], .5 if grey else .945, 0. if grey else 1.05)
        return new, made[color]

    # ---- what is on the car
    def paint(self, key):
        look = self.paints[key]
        for m in self.body:
            p, was = shader(m), shader(self.first[m.name])
            if look is None:
                raise_ = [k for k in ("Base Color", "Roughness", "Metallic", "Specular Tint", "Specular IOR Level") if p.inputs[k].default_value != was.inputs[k].default_value]
                assert not raise_ or not hasattr(self, "painted"), "the original paint comes first"
                continue
            self.painted = True
            color, rough, metal = look
            plain(m, color, rough, metal)
            p.inputs["Specular Tint"].default_value = (1, 1, 1, 1)
            dark = max(color) < .05
            p.inputs["Specular IOR Level"].default_value = .5 if metal else .08 if dark else .3
            for link in list(p.inputs["Normal"].links):
                m.node_tree.links.remove(link)

    def wear(self, wheel=None, caliper=None, cabin=None):
        """Puts one option of each kind on the car; None is the first of its kind."""
        pick = {"wheel": wheel or next(iter(self.wheels)), "caliper": caliper or next(iter(self.calipers)), "cabin": cabin or next(iter(self.cabins))}
        shown, table = set(), {}
        for kind, key in pick.items():
            objects, mats = self.swaps[kind, key]
            shown.update(objects)
            table.update(mats)
            for o in {"wheel": self.rims, "cabin": self.seats}.get(kind, []):
                o.hide_render = bool(objects)
        for objects, _ in self.swaps.values():
            for o in objects:
                o.hide_render = o not in shown
        exact = {k: v for k, v in table.items() if isinstance(k, str)}
        some = [(k[0], k[1], v) for k, v in table.items() if not isinstance(k, str)]
        for s, m in self.slots:
            new = exact.get(m.name) or next((v for n, where, v in some if n == m.name and where(s.id_data)), m)
            if s.material != new:
                s.material = new
