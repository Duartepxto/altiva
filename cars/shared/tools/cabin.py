"""What a cabin needs to look real from the seat of the driver: suede with fine fibres, and mirrors that show what is behind.

views.py uses it for every picture of a cabin. It only changes materials in memory: the car in the Blender file stays as it is."""
import bpy
import numpy as np
from mathutils import Vector

SUEDE = ("alcantara", "suede", "race_tex")


def colour(material):
    """The average colour a material has now, from its picture or its value."""
    socket = material.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    source = socket.links[0].from_node if socket.links else None
    if source and source.type == "TEX_IMAGE" and source.image and len(source.image.pixels):
        p = np.empty(len(source.image.pixels), np.float32)
        source.image.pixels.foreach_get(p)
        c = p.reshape(-1, 4)[:, :3].mean(0)
        if source.image.colorspace_settings.name == "sRGB" and not source.image.is_float:
            c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
        return tuple(float(v) for v in c)
    return tuple(socket.default_value[:3])


def suede(material):
    """Short fibres, about half a millimetre, that lie a little differently from place to place. Measured in the room and not on the
    surface, so nothing is stretched over an edge."""
    base, tree = colour(material), material.node_tree
    n, link = tree.nodes, tree.links
    shader = n["Principled BSDF"]
    for name in ("Base Color", "Normal", "Roughness"):
        for l in list(shader.inputs[name].links):
            link.remove(l)
    place = n.new("ShaderNodeNewGeometry").outputs["Position"]

    def noise(scale, detail, rough, squeeze=(1, 1, 1), warp=0.):
        m, t = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise")
        m.inputs["Scale"].default_value = squeeze
        for k, v in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", warp)):
            t.inputs[k].default_value = v
        link.new(place, m.inputs["Vector"])
        link.new(m.outputs[0], t.inputs["Vector"])
        return t.outputs[0]

    def to(value, low, high, start=.3, end=.7):
        r = n.new("ShaderNodeMapRange")
        for k, v in enumerate((start, end, low, high)):
            r.inputs[k + 1].default_value = v
        link.new(value, r.inputs[0])
        return r.outputs[0]

    def times(a, b):
        m = n.new("ShaderNodeMath")
        m.operation = "MULTIPLY"
        link.new(a, m.inputs[0])
        link.new(b, m.inputs[1])
        return m.outputs[0]

    fibre = noise(1500, 3, .65, (.45, 1, 1), .6)
    tuft = noise(420, 2, .6, (.7, 1, 1), .4)
    brushed = noise(26, 3, .55, (.6, 1, 1), 1.2)  # where a hand went over it: hardly more than a hint
    shade = times(times(to(fibre, .55, 1.5), to(tuft, .82, 1.18)), to(brushed, .93, 1.07))
    mix = n.new("ShaderNodeVectorMath")
    mix.operation = "SCALE"
    mix.inputs[0].default_value = base
    link.new(shade, mix.inputs["Scale"])
    link.new(mix.outputs[0], shader.inputs["Base Color"])
    under = None
    for value, deep, strength in ((tuft, .00022, .35), (fibre, .00016, .55)):
        b = n.new("ShaderNodeBump")
        b.inputs["Distance"].default_value, b.inputs["Strength"].default_value = deep, strength
        link.new(value, b.inputs["Height"])
        if under:
            link.new(under, b.inputs["Normal"])
        under = b.outputs[0]
    link.new(under, shader.inputs["Normal"])
    for k, v in (("Roughness", 1.), ("Specular IOR Level", .12), ("Coat Weight", 0.), ("Sheen Weight", .55), ("Sheen Roughness", .32), ("Sheen Tint", (.80, .82, .86, 1))):
        shader.inputs[k].default_value = v


def aim(o, eye, middle):
    """Turns what a mirror shows, not the mirror: seen from the driver it reflects the road behind, as if somebody had set it."""
    v = [o.matrix_world @ p.co for p in o.data.vertices]
    centre = sum(v, Vector()) / len(v)
    outside = abs(centre.y - middle) > .5
    behind = Vector((1, .13 * (1 if centre.y > middle else -1), -.05)) if outside else Vector((1, -(centre.y - middle), -.015))
    normal = ((eye - centre).normalized() + behind.normalized()).normalized()
    m = bpy.data.materials.new(f"Seen_{o.name}")
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links
    shader = n["Principled BSDF"]
    for k, x in (("Base Color", (.86, .88, .89, 1)), ("Metallic", 1.), ("Roughness", 0.)):
        shader.inputs[k].default_value = x
    if outside:  # those glasses are a little round, to show more
        place, off, part, add = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeVectorMath")
        off.operation, part.operation, add.operation = "SUBTRACT", "SCALE", "ADD"
        off.inputs[1].default_value, part.inputs["Scale"].default_value, add.inputs[1].default_value = centre, 1 / 1.4, normal
        link.new(place.outputs["Position"], off.inputs[0])
        link.new(off.outputs[0], part.inputs[0])
        link.new(part.outputs[0], add.inputs[0])
        unit = n.new("ShaderNodeVectorMath")
        unit.operation = "NORMALIZE"
        link.new(add.outputs[0], unit.inputs[0])
        link.new(unit.outputs[0], shader.inputs["Normal"])
    else:
        c = n.new("ShaderNodeCombineXYZ")
        for k in range(3):
            c.inputs[k].default_value = normal[k]
        link.new(c.outputs[0], shader.inputs["Normal"])
    for slot in o.material_slots:
        slot.link = "OBJECT"
        slot.material = m


def ready(eye):
    """Once for every file. Says what it found, so that a car without mirrors or suede does not go unnoticed."""
    if bpy.context.scene.get("cabin_ready"):
        return
    bpy.context.scene["cabin_ready"] = True
    cloth = [m for m in bpy.data.materials if m.use_nodes and m.name.lower().startswith(SUEDE) and "Principled BSDF" in m.node_tree.nodes]
    for m in cloth:
        suede(m)
    glass = [o for o in bpy.data.objects if o.type == "MESH" and "mirror" in o.name and "glass" in o.name]
    for o in glass:
        aim(o, Vector(eye), 0.)
    print("CABIN suede", [m.name for m in cloth], "mirrors", [o.name for o in glass], flush=True)
