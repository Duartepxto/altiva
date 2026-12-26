"""A bright showroom that is finished on every side, and the empty white space used to cut the cars out.

Both replace the atelier inside turntable.py. Nothing here is saved to the car's file."""
import math

import bpy
from mathutils import Matrix, Vector


def paint(name, color, rough, metal=0., emit=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = (*color, 1)
    p["Roughness"].default_value, p["Metallic"].default_value = rough, metal
    if emit:
        p["Emission Color"].default_value, p["Emission Strength"].default_value = (*color, 1), emit
    return m


def block(name, size, matrix, mat):
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.matrix_world = matrix
    bpy.context.scene.collection.objects.link(o)
    return o


def lamp(name, place, target, sx, sy, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, "AREA")
    d.shape, d.size, d.size_y, d.energy, d.color = "RECTANGLE", sx, sy, power, color
    o = bpy.data.objects.new(name, d)
    o.matrix_world = Matrix.Translation(place) @ (Vector(target) - Vector(place)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    o.visible_camera = False
    bpy.context.scene.collection.objects.link(o)
    return o


def world(color, strength):
    w = bpy.context.scene.world.node_tree.nodes["Background"].inputs
    w[0].default_value, w[1].default_value = (*color, 1), strength


def floor(mid, shiny=True):
    """Pale concrete in big slabs, with a soft worn shine."""
    me = bpy.data.meshes.new("Ground")
    s = 40
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    m = paint("Showroom_floor", (.30, .31, .33), .32)
    t = m.node_tree
    n, l, p = t.nodes, t.links, t.nodes["Principled BSDF"]
    where = n.new("ShaderNodeTexCoord").outputs["Object"]
    cloud = n.new("ShaderNodeTexNoise")
    cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value = .7, 9
    l.new(where, cloud.inputs["Vector"])
    slab = n.new("ShaderNodeTexBrick")
    slab.offset = 0
    for k, v in {"Scale": 1., "Mortar Size": .006, "Brick Width": 2.4, "Row Height": 2.4, "Color1": (.27, .28, .30, 1), "Color2": (.33, .34, .36, 1), "Mortar": (.07, .07, .08, 1)}.items():
        slab.inputs[k].default_value = v
    l.new(where, slab.inputs["Vector"])
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "OVERLAY"
    mix.inputs["Factor"].default_value = .35
    l.new(slab.outputs["Color"], mix.inputs["A"])
    l.new(cloud.outputs["Fac"], mix.inputs["B"])
    l.new(mix.outputs["Result"], p.inputs["Base Color"])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = .20, .42
    l.new(cloud.outputs["Fac"], ramp.inputs["Value"])
    l.new(ramp.outputs["Result"], p.inputs["Roughness"])
    me.materials.append(m)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Ground", me))


def lights(mid, power=1.):
    """The same soft light on both long sides, and at both ends, so no side of the car is the dark one."""
    for s in (-1, 1):
        lamp("Show_long", (mid, s * 5.6, 3.9), (mid, 0, .5), 8.5, 1.5, 420 * power, (.97, .985, 1))
        lamp("Show_low", (mid, s * 7.6, 1.2), (mid, 0, .5), 9., .35, 90 * power)
        lamp("Show_end", (mid + s * 7.4, 0, 2.7), (mid + s * 2, 0, .5), 4., 1.1, 190 * power)
    lamp("Show_top", (mid, 0, 5.2), (mid, 0, 0), 5.2, 1.5, 260 * power)


def showroom(mid):
    world((.80, .87, 1.), .07)
    floor(mid)
    middle = Matrix.Translation((mid, 0, 0))
    pale, dark, steel = paint("Showroom_wall", (.80, .82, .86), .55), paint("Showroom_dark", (.018, .019, .022), .5), paint("Showroom_steel", (.10, .105, .115), .35, .8)
    tube = paint("Showroom_tube", (.92, .96, 1.), .5, emit=9.)
    n, far, high = 24, 13.5, 6.4
    wide = 2 * far * math.tan(math.pi / n)
    for k in range(n):  # a ring of tall panels; every fourth one opens to a dark bay with a line of light
        at = middle @ Matrix.Rotation(2 * math.pi * k / n, 4, "Z") @ Matrix.Translation((0, -far, 0))
        if k % 4 == 2:
            block("Show_bay", (wide, .1, high), at @ Matrix.Translation((0, -1.4, high / 2)), dark)
            for x in (-1, 1):
                block("Show_jamb", (.12, 1.5, high), at @ Matrix.Translation((x * wide / 2, -.7, high / 2)), steel)
            block("Show_line", (.05, .05, high * .82), at @ Matrix.Translation((wide * .28, -1.2, high / 2)), tube)
        else:
            for j in range(2):
                block("Show_panel", (wide - .05, .12, high / 2 - .05), at @ Matrix.Translation((0, 0, high / 4 + j * high / 2)), pale)
    for k in range(6):  # beams and tubes overhead, all pointing at the middle
        turn = middle @ Matrix.Rotation(math.pi * (k + .5) / 3, 4, "Z")
        block("Show_beam", (.22, 8.4, .34), turn @ Matrix.Translation((0, 9.2, high - .3)), steel)
        block("Show_tube", (.07, 5.4, .05), turn @ Matrix.Translation((0, 7.4, high - .62)), tube)
    for k in range(8):
        turn = middle @ Matrix.Rotation(2 * math.pi * k / 8, 4, "Z")
        place, target = turn @ Vector((0, -10.2, high - .5)), turn @ Vector((0, -far, 1.6))
        o = lamp("Show_wash", place, target, 6., .3, 260, (.95, .975, 1.))
        o.visible_glossy = False
    lights(mid, .36)


def cutout(mid):
    """Nothing but the car, its light and a soft shadow on a transparent picture."""
    sc = bpy.context.scene
    world((1., 1., 1.), .26)
    me = bpy.data.meshes.new("Ground")
    s = 40
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(paint("Cut_floor", (.8, .8, .8), .6))
    o = bpy.data.objects.new("Ground", me)
    o.is_shadow_catcher = True
    sc.collection.objects.link(o)
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    lights(mid, .34)
