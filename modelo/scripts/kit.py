"""Modelling tools: panels cut from the master surface, solids, lettering and textures."""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import surface
from surface import FRONT_AXLE, REAR_AXLE

FRONT_R, REAR_R = .350, .367
MATS, MASTER = {}, {}


# ---------------------------------------------------------------- helpers
def material(name, color, rough=.5, metal=0., coat=0., alpha=1., emit=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*color, 1)
    b["Roughness"].default_value, b["Metallic"].default_value = rough, metal
    b["Coat Weight"].default_value, b["Coat Roughness"].default_value = coat, .03
    b["Alpha"].default_value = alpha
    if emit:
        b["Emission Color"].default_value, b["Emission Strength"].default_value = (*color, 1), emit
    m.diffuse_color = (*color, alpha)
    MATS[name] = m


def collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def add(name, verts, faces, mat, col, angle=35, origin=None):
    o3 = Vector(origin or (0, 0, 0))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(Vector(v) - o3) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(angle))
    me.materials.append(MATS[mat])
    o = bpy.data.objects.new(name, me)
    o.location = o3
    collection(col).objects.link(o)
    return o


def bevel(o, width, segments=2):
    m = o.modifiers.new("Bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = width, segments, "ANGLE", math.radians(35)
    m.harden_normals = True
    return o


def rounded(poly, r, n=8):
    """Polygon with filleted corners. r is one radius or one per corner."""
    if not isinstance(r, (list, tuple)):  # neighbouring curves often share an end point
        poly = [p for i, p in enumerate(poly) if (Vector(p) - Vector(poly[i - 1])).length > 1e-6]
    out, k = [], len(poly)
    rs = r if isinstance(r, (list, tuple)) else [r] * k
    assert len(rs) == k, (len(rs), k)
    for i, rad in enumerate(rs):
        p, a, b = (Vector(poly[j % k]) for j in (i, i - 1, i + 1))
        u, w = (a - p), (b - p)
        ang = u.angle(w)
        if rad <= 0 or ang > 3.1:
            out.append(tuple(p))
            continue
        d = min(rad / math.tan(ang / 2), u.length * .49, w.length * .49)
        s, e = p + u.normalized() * d, p + w.normalized() * d
        out += [tuple(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t) for t in np.linspace(0, 1, n)]
    return out


def loop(poly, n=6):
    """Smooth closed curve through the points."""
    p, k = [Vector(q) for q in poly], len(poly)
    return [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            for a, b, c, d in ((p[i - 1], p[i], p[(i + 1) % k], p[(i + 2) % k]) for i in range(k)) for t in np.linspace(0, 1, n, endpoint=False)]


def curve(pts, n=6):
    """Smooth open curve through the points."""
    p, out = [Vector(q) for q in pts], []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        out += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.linspace(0, 1, n, endpoint=False)]
    return out + [p[-1]]


def outset(poly, g):
    k, area = len(poly), sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))
    out = []
    for i in range(k):
        a, b = Vector(poly[i - 1]), Vector(poly[(i + 1) % k])
        t = (b - a).normalized()
        n = Vector((t.y, -t.x)) * (1 if area > 0 else -1)
        out.append(tuple(Vector(poly[i]) + n * g))
    return out


def sym(poly):
    """Closes a half outline given as (along, y), from centre line to centre line."""
    return poly + [(a, -y) for a, y in reversed(poly) if y > 1e-6]


def prism(poly, axis, lo, hi):
    at = {"y": lambda a, b, h: (a, h, b), "z": lambda a, b, h: (a, b, h), "x": lambda a, b, h: (h, b, a)}[axis]
    k = len(poly)
    v = [at(a, b, lo) for a, b in poly] + [at(a, b, hi) for a, b in poly]
    f = [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
    return v, f


def slab(name, poly, axis, lo, hi, mat, col, bev=.004, both=False, **kw):
    v, f = prism(poly, axis, lo, hi)
    objs = [bevel(add(name + ("_R" if both else ""), v, f, mat, col, **kw), bev)]
    if both:
        objs.append(bevel(add(name + "_L", flip(v), f, mat, col, **kw), bev))
    return objs


def flip(v):
    return [(x, -y, z) for x, y, z in v]


def tube(name, path, r, mat, col, sides=12, closed=False):
    """r is one radius or a (width, height) pair per section."""
    v, f, n = [], [], len(path)
    pts = [Vector(p) for p in path]
    for i, p in enumerate(pts):
        a, b = pts[(i - 1) % n if closed else max(i - 1, 0)], pts[(i + 1) % n if closed else min(i + 1, n - 1)]
        q = (b - a).to_track_quat("Z", "Y")
        for k in range(sides):
            t = 2 * math.pi * k / sides
            v.append(p + q @ Vector((r * math.cos(t), r * math.sin(t), 0)))
    for i in range(n if closed else n - 1):
        for k in range(sides):
            j, l = (i + 1) % n, (k + 1) % sides
            f.append((i * sides + k, i * sides + l, j * sides + l, j * sides + k))
    if not closed:
        f += [tuple(range(sides)), tuple(range((n - 1) * sides, n * sides))]
    return add(name, v, f, mat, col, 40)


def lathe(name, profile, mat, col, seg=96, closed=True, origin=None, angle=30):
    """Turns a (radius, y) profile around the y axis."""
    o, k, v, f = Vector(origin or (0, 0, 0)), len(profile), [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        v += [o + Vector((r * math.cos(t), y, r * math.sin(t))) for r, y in profile]
    for i in range(seg):
        for j in range(k if closed else k - 1):
            a, b, i2 = j, (j + 1) % k, (i + 1) % seg
            f.append((i * k + a, i * k + b, i2 * k + b, i2 * k + a))
    return add(name, v, f, mat, col, angle, origin)


# ---------------------------------------------------------------- body panels
def temp(v, f, cut):
    me = bpy.data.meshes.new("tmp")
    me.from_pydata([tuple(p) for p in v], [], f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MATS["cut" if cut else "paint"])
    o = bpy.data.objects.new("tmp", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def boolean(target, cutter, op):
    """Exact boolean. An unlucky alignment can empty the result, so retry with the cutter moved by a hair."""
    for k in range(6):
        cutter.location = [(k * 7919 % 13 - 6) * 1.3e-5 * bool(k), (k * 104729 % 11 - 5) * 1.1e-5 * bool(k), (k * 15485863 % 17 - 8) * .9e-5 * bool(k)]
        me = boolean_once(target, cutter, op, k % 2 == 1)
        area = sum(p.area for p in me.polygons)
        if area > (.85 * sum(p.area for p in target.data.polygons) if op == "DIFFERENCE" else 1e-6):
            break
    return me


def boolean_once(target, cutter, op, tolerant):
    m = target.modifiers.new("b", "BOOLEAN")
    m.operation, m.object, m.solver, m.material_mode = op, cutter, "EXACT", "TRANSFER"
    m.use_hole_tolerant = m.use_self = tolerant
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    target.modifiers.remove(m)
    return me


class Body:
    def __init__(self):
        v, f = surface.mesh_data(nx=260, ns=131)
        self.o = temp(v, f, False)
        me = self.o.data
        me.shade_smooth()
        MASTER["bvh"] = BVHTree.FromPolygons([p.co.copy() for p in me.vertices], [tuple(p.vertices) for p in me.polygons])
        MASTER["n"] = [n.vector.copy() for n in me.vertex_normals]
        MASTER["co"] = [p.co.copy() for p in me.vertices]
        MASTER["f"] = [tuple(p.vertices) for p in me.polygons]

    def cut(self, poly, axis, lo, hi, name=None, mat="paint", col="Body", both=False, gap=.002, thick=.008, solid=None, origin=None):
        """Takes a panel out of the body along the outline, leaving a shut line."""
        def solids(g):
            v, f = solid(g) if solid else prism(outset(poly, g) if g else poly, axis, lo, hi)
            return v, f
        made = []
        if name:
            v, f = solids(-gap)
            c = temp(v, f, True)
            made.append(panel(boolean(self.o, c, "INTERSECT"), name + ("_R" if both else ""), mat, col, thick, origin))
            bpy.data.objects.remove(c)
            if both:
                made.append(mirrored(made[0], name + "_L"))
        v, f = solids(gap if name else 0)
        v = [tuple(p) for p in v]
        if both:
            k = len(v)
            v, f = v + flip(v), f + [tuple(i + k for i in q) for q in f]
        c = temp(v, f, True)
        self.o.data = boolean(self.o, c, "DIFFERENCE")
        area = sum(p.area for p in self.o.data.polygons)
        if area < .9 * getattr(self, "area", area) or (name and not len(made[0].data.polygons)):
            print("BADCUT", name, poly and poly[0], round(area, 2))
        self.area = area
        bpy.data.objects.remove(c)
        return made

    def finish(self):
        me = self.o.data.copy()
        bpy.data.objects.remove(self.o)
        return panel(me, "body_shell", "paint", "Body", .010)


def panel(me, name, mat, col, thick, origin=None):
    """Keeps only the outer skin of a boolean result and gives it thickness."""
    bm = bmesh.new()
    bm.from_mesh(me)
    names = [m.name if m else "" for m in me.materials]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index] == "cut"], context="FACES")
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    for f in bm.faces:
        f.material_index, f.smooth = 0, True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MATS[mat])
    o = bpy.data.objects.new(name, me)
    collection(col).objects.link(o)
    if thick:
        s = o.modifiers.new("s", "SOLIDIFY")
        s.thickness, s.offset = thick, -1
        if mat in ("paint", "carbon"):
            me.materials.append(MATS["inner"])
            s.material_offset = s.material_offset_rim = 1
        dg = bpy.context.evaluated_depsgraph_get()
        o.data = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
    o.data.name = name
    master_normals(o.data)
    if origin:
        o3 = Vector(origin)
        o.data.transform(Matrix.Translation(-o3))
        o.location = o3
    return o


def master_normals(me):
    """Copies the shading of the uncut surface, so cuts leave no ripples."""
    me.set_sharp_from_angle(angle=math.radians(40))
    vn = []
    for v in me.vertices:
        p, _, i, d = MASTER["bvh"].find_nearest(v.co)
        if d > 2e-4:
            vn.append(None)
            continue
        ids = MASTER["f"][i]
        w = [1 / max((MASTER["co"][k] - p).length, 1e-6) ** 2 for k in ids]
        vn.append(sum((MASTER["n"][k] * a for k, a in zip(ids, w)), Vector()).normalized())
    out = [Vector((0, 0, 0))] * len(me.loops)
    for f in me.polygons:
        for li in f.loop_indices:
            n = vn[me.loops[li].vertex_index]
            if n and n.dot(f.normal) > .7:
                out[li] = n
    me.normals_split_custom_set(out)


def mirrored(o, name):
    me = o.data
    x = Vector(o.location)
    v = [tuple(p.co + x) for p in me.vertices]
    n = bpy.data.meshes.new(name)
    n.from_pydata([(a - x.x, -b + x.y, c - x.z) for a, b, c in v], [], [tuple(reversed(p.vertices)) for p in me.polygons])
    n.shade_smooth()
    for m in me.materials:
        n.materials.append(m)
    n.polygons.foreach_set("material_index", [p.material_index for p in me.polygons])
    q = bpy.data.objects.new(name, n)
    q.location = (x.x, -x.y, x.z)
    for k in n.vertices:
        k.co.y += 0
    n.transform(Matrix.Translation((0, 0, 0)))
    o.users_collection[0].objects.link(q)
    # vertex world position must be the mirror image of the right-hand part
    for a, b in zip(n.vertices, me.vertices):
        a.co = (b.co.x, -b.co.y, b.co.z)
    q_loc = q.location.copy()
    q.location = (0, 0, 0)
    n.transform(Matrix.Translation(q_loc))
    master_normals(n)
    n.transform(Matrix.Translation(-q_loc))
    q.location = q_loc
    return q


def surf(origin, direction):
    p, *_ = MASTER["bvh"].ray_cast(Vector(origin), Vector(direction).normalized())
    return p


def side_y(x, z):
    p = surf((x, 2, z), (0, -1, 0))
    return p.y if p else .9


def top_z(x, y):
    p = surf((x, y, 3), (0, 0, -1))
    return p.z if p else .9


# ---------------------------------------------------------------- textures
def texture(name, rgba):
    h, w, _ = rgba.shape
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set(np.asarray(rgba, np.float32).ravel())
    im.pack()
    return im


def textured(mat, image, alpha=False, normal=None):
    nt = MATS[mat].node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = image
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if normal:
        n, m = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
        n.image = normal
        normal.colorspace_settings.name = "Non-Color"
        m.inputs["Strength"].default_value = .35
        nt.links.new(n.outputs["Color"], m.inputs["Color"])
        nt.links.new(m.outputs["Normal"], b.inputs["Normal"])



def hex_mesh(n=96, wall=.13):
    """One repeat of a honeycomb, 1 x sqrt(3), with see-through cells."""
    h = int(n * 1.732)
    y, x = np.mgrid[0:h, 0:n] / n
    d = np.full(x.shape, 9.)
    for cx, cy in ((0, 0), (1, 0), (.5, .866), (0, 1.732), (1, 1.732)):
        a, b = np.abs(x - cx), np.abs(y - cy)
        d = np.minimum(d, np.maximum(a, a * .5 + b * .866))
    c = np.full(x.shape, .012)
    return np.stack([c, c, c, (d > .5 - wall / 2).astype(float)], -1)


def perforated(base, dot, n=48):
    """Dark cloth with staggered coloured pinholes; one repeat holds two dots."""
    y, x = np.mgrid[0:n, 0:n] / n
    d = np.minimum(np.hypot(x - .25, y - .25), np.hypot(x - .75, y - .75))
    a = np.clip((.15 - d) * 14, 0, 1)[..., None]
    c = (np.array(base) * (1 - a) + np.array(dot) * a) ** (1 / 2.2)
    return np.concatenate([c, np.ones_like(a)], -1)


def uv_box(o, size, aspect=1.):
    """Projects texture coordinates from the side each face looks at."""
    me = o.data
    uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    loc = o.location
    for f in me.polygons:
        n = [abs(k) for k in f.normal]
        i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
        for li in f.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co + loc
            uv.data[li].uv = (c[i] / size, c[j] / size / aspect)


# ---------------------------------------------------------------- lettering
GLYPHS = {  # strokes on a unit box, drawn for this model
    "P": [[(0, 0), (0, 1), (1, 1), (1, .42), (0, .42)]],
    "O": [[(.5, 0), (0, 0), (0, 1), (1, 1), (1, 0), (.5, 0)]],
    "R": [[(0, 0), (0, 1), (1, 1), (1, .42), (0, .42)], [(.55, .42), (1, 0)]],
    "S": [[(1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0)]],
    "C": [[(1, 1), (0, 1), (0, 0), (1, 0)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.9, .5)]],
    "G": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, .5), (.5, .5)]],
    "T": [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]],
    "3": [[(0, 1), (1, 1), (1, .52), (.3, .52)], [(.98, .52), (1, .5), (1, 0), (0, 0)]],
    "0": [[(.5, 0), (0, 0), (0, 1), (1, 1), (1, 0), (.5, 0)]],
    "1": [[(.2, .8), (.6, 1), (.6, 0)]],
    "4": [[(.8, 0), (.8, 1), (0, .3), (1, .3)]],
    "5": [[(1, 1), (0, 1), (0, .55), (1, .55), (1, 0), (0, 0)]],
    "6": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, .5), (0, .5)]],
    "7": [[(0, 1), (1, 1), (.35, 0)]],
    "8": [[(0, .5), (0, 1), (1, 1), (1, 0), (0, 0), (0, .5), (1, .5)]],
    "9": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, .5), (1, .5)]],
    "M": [[(0, 0), (0, 1), (.5, .35), (1, 1), (1, 0)]],
    "I": [[(.15, 0), (.15, 1)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "U": [[(0, 1), (0, 0), (1, 0), (1, 1)]],
    "2": [[(0, 1), (1, 1), (1, .5), (0, .5), (0, 0), (1, 0)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "K": [[(0, 0), (0, 1)], [(1, 1), (.08, .5), (1, 0)]],
    "Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]],
    "B": [[(.5, 0), (0, 0), (0, 1), (.9, 1), (.9, .52), (0, .52)], [(.9, .52), (1, .5), (1, 0), (.5, 0)]],
    "A": [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]],
    "/": [[(.15, 0), (.85, 1)]],
}


def ribbons(name, paths, lay, weight, mat, col, corner=.02):
    """Flat strokes with rounded bends. lay(u, v) turns drawing coordinates in metres into a 3D point."""
    v, f = [], []
    for st in paths:
        pts = [Vector(p) for p in st]
        path = [pts[0]]
        for p, q, r in zip(pts, pts[1:], pts[2:]):
            d = min(corner, (p - q).length * .49, (r - q).length * .49)
            s, e = q + (p - q).normalized() * d, q + (r - q).normalized() * d
            path += [s * (1 - t) ** 2 + q * 2 * t * (1 - t) + e * t * t for t in np.linspace(0, 1, 7)]
        path.append(pts[-1])
        fine = [path[0]]
        for p in path[1:]:
            if (p - fine[-1]).length > 1e-6:
                b, k = fine[-1], max(1, math.ceil((p - fine[-1]).length / min(.012, max(weight, .0015))))
                fine += [b.lerp(p, (i + 1) / k) for i in range(k)]
        n0 = len(v)
        for i, p in enumerate(fine):
            t = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
            ext = t * weight / 2 * (-1 if i == 0 else 1 if i == len(fine) - 1 else 0)
            n = Vector((-t.y, t.x)) * weight / 2
            v += [lay(*(p + ext - n)), lay(*(p + ext + n))]
        f += [(n0 + 2 * i, n0 + 2 * i + 1, n0 + 2 * i + 3, n0 + 2 * i + 2) for i in range(len(fine) - 1)]
    return add(name, v, f, mat, col)


def lettering(name, text, lay, height, width, weight, mat, col, gap=.35, shear=0., corner=.22):
    """Centred line of text drawn with the glyph strokes."""
    adv = [(.0 if c == " " else (.3 if c == "I" else 1.)) * width + (gap * width) for c in text]
    u, paths = -(sum(adv) - gap * width) / 2, []
    for ch, a in zip(text, adv):
        paths += [[(u + x * width + shear * y * height, y * height) for x, y in st] for st in GLYPHS.get(ch, [])]
        u += a
    return ribbons(name, paths, lay, weight, mat, col, corner * height)


def lift(p, h):
    """Nearest point of the body surface, raised by h along its normal."""
    c, n, *_ = MASTER["bvh"].find_nearest(Vector(p))
    return c + n * (h if n.dot(c - Vector((c.x, 0, .5))) > 0 else -h)


def seam(name, pts, mat="decal", col="Body", w=.0028):
    """Shut line through 3D points, on both sides of the car."""
    pts = [Vector(p) for p in pts]
    fine = curve(pts, 8)
    fine, v = [lift(p, .0007) for p in fine], []
    for i, p in enumerate(fine):
        t = fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]
        n = t.cross(lift(p, .01) - p).normalized() * w / 2
        v += [tuple(p - n), tuple(p + n)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(fine) - 1)]
    for nm, q in (("R", v), ("L", flip(v))):
        add(f"{name}_{nm}", q, f, mat, col)


def patch(name, poly, lay, mat, col, step=.012):
    """Fills an outline with a grid that follows the surface underneath."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((a, b, 0)) for a, b in poly])
    lo, hi = np.min(poly, 0), np.max(poly, 0)
    for k, no in ((0, (1, 0, 0)), (1, (0, 1, 0))):
        for c in np.arange(lo[k] + step, hi[k], step):
            co = [0, 0, 0]
            co[k] = float(c)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bm.verts.index_update()
    v, f = [lay(p.co.x, p.co.y) for p in bm.verts], [tuple(q.index for q in p.verts) for p in bm.faces]
    bm.free()
    return add(name, v, f, mat, col)


# ---------------------------------------------------------------- generic solids
SIDES = ((1, "R"), (-1, "L"))


def ring(k, r1, r2=None):
    r2 = r2 or r1
    return [(math.cos(t) * r1, math.sin(t) * r2) for t in np.linspace(0, 2 * math.pi, k, endpoint=False)]


def flip_out(o, s, axis=1):
    """Makes the faces of a patch look away from the car."""
    if s * sum(f.normal[axis] * f.area for f in o.data.polygons) < 0:
        o.data.flip_normals()


def loft(name, rows, mat, col, closed=False, caps=False, angle=40):
    """Skin over sections that all have the same number of points."""
    n, v = len(rows[0]), [tuple(p) for r in rows for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
    if caps:
        f += [tuple(range(n)), tuple(range(len(v) - n, len(v)))]
    return add(name, v, f, mat, col, angle)


def revolve(name, c, axis, prof, mat, col, k=40, angle=35):
    """Round part around an axis: prof lists (radius, height along the axis)."""
    c, w = Vector(c), Vector(axis).normalized()
    a = w.orthogonal().normalized()
    e = w.cross(a)
    return loft(name, [[c + (a * x + e * y) * r + w * h for x, y in ring(k, 1)] for r, h in prof], mat, col, True, True, angle)


def solidify(o, t, offset=-1):
    m = o.modifiers.new("Solidify", "SOLIDIFY")
    m.thickness, m.offset = t, offset
    return o


# Lettering and emblem outlines traced from straight photos. Units of the letter height, or of the shield.
MARKS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "marks.json")))
LOGO_LENGTH, LOGO_LINE = 9.92, .072


def closed(poly):
    """The outline as a stroke that ends where it began, in the middle of a side."""
    m = ((poly[0][0] + poly[-1][0]) / 2, (poly[0][1] + poly[-1][1]) / 2)
    return [m, *[tuple(q) for q in poly], m]


def logo(name, lay, length, mat, col, h=.0003, outline=None, parts=("gt3", "rs")):
    """Solid GT3 and outlined RS. lay(u, v, h) places it from the lower left corner; outline draws a contour below."""
    k = length / LOGO_LENGTH
    size = lambda loop_: [(x * k, y * k) for x, y in loop_]
    rs = [closed(size(MARKS["rs"]))]
    for i, letter in enumerate(MARKS["gt3"] if "gt3" in parts else []):
        if outline:
            ribbons(f"{name}_contour_{'GT3'[i]}", [closed(size(letter))], lambda a, b: lay(a, b, h), .115 * k, outline, col, .004 * k)
        patch(f"{name}_{'GT3'[i]}", size(letter), lambda a, b: lay(a, b, h * 2), mat, col, max(.012, k * .4))
    if "rs" in parts:
        if outline:
            ribbons(f"{name}_contour_RS", rs, lambda a, b: lay(a, b, h), (LOGO_LINE + .115) * k, outline, col, .10 * k)
        ribbons(f"{name}_RS", rs, lambda a, b: lay(a, b, h * 2), LOGO_LINE * k, mat, col, .10 * k)


def rounded_path(st, corner, step):
    """Evenly spaced points along a line with softened bends."""
    pts = [Vector(p) for p in st]
    path = [pts[0]]
    for p, q, r in zip(pts, pts[1:], pts[2:]):
        d = min(corner, (p - q).length * .49, (r - q).length * .49)
        s, e = q + (p - q).normalized() * d, q + (r - q).normalized() * d
        path += [s * (1 - t) ** 2 + q * 2 * t * (1 - t) + e * t * t for t in np.linspace(0, 1, 9)]
    path.append(pts[-1])
    run = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(path, path[1:])])])
    at = np.linspace(0, run[-1], max(2, round(run[-1] / step)))
    return [Vector((float(np.interp(k, run, [p.x for p in path])), float(np.interp(k, run, [p.y for p in path])))) for k in at]


STITCH_LINES = [("G", [(2.86, .925), (1.90, .90), (1.20, .77), (.55, .54), (.27, .30), (.43, .13), (.85, .08), (1.45, .10), (2.02, .21), (2.30, .37), (2.50, .56)]), ("G", [(1.42, .45), (1.70, .52), (2.42, .55)]),
                ("T", [(3.02, .925), (4.90, .92)]), ("T", [(3.88, .82), (3.62, .42), (3.27, .02)]),
                ("3", [(4.95, .90), (5.60, .925), (6.02, .90), (6.18, .77), (5.96, .62), (5.12, .57)]), ("3", [(5.95, .60), (6.18, .36), (5.90, .16), (5.30, .085), (4.32, .10)])]


def embroidery(name, lay, length, mat, col, pitch=.00050):
    """The logo in satin stitch: one arched thread after the other across each stroke."""
    k, v, f = length / LOGO_LENGTH, [], []

    def across(poly, p, n, reach):
        """How far the stroke extends from p to each side along n."""
        hit = [reach, reach]
        for a, b in zip(poly, poly[1:] + poly[:1]):
            e, d = b - a, a - p
            den = n.x * e.y - n.y * e.x
            if abs(den) > 1e-12 and 0 <= (d.x * n.y - d.y * n.x) / den <= 1:
                r = (d.x * e.y - d.y * e.x) / den
                i = 0 if r > 0 else 1
                hit[i] = min(hit[i], abs(r))
        return hit

    def satin(path, w, h, poly=None):
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            n = Vector((-t.y, t.x))
            l, r = across(poly, p, n, .24 * k) if poly else (w / 2, w / 2)
            if l + r < .0008:
                continue
            c0, slant = p + n * (l - r) / 2, t * (l + r) * .10
            j0 = len(v)
            for e in (-1, -.72, 0, .72, 1):
                c = c0 + (n * (l + r) / 2 + slant) * e
                up = h * (1 - e ** 4) ** .5
                for a, b in ((-.52, 0), (0, .00022), (.52, 0)):
                    g = c + t * pitch * a
                    v.append(lay(g.x, g.y, up + b * (1 - abs(e) ** 6) - .0001))
            f.extend((j0 + 3 * r_ + j, j0 + 3 * r_ + j + 1, j0 + 3 * r_ + j + 4, j0 + 3 * r_ + j + 3) for r_ in range(4) for j in range(2))
    for letter, st in STITCH_LINES:
        satin(rounded_path([(x * k, y * k) for x, y in st], .15 * k, pitch), 0, .00085, [Vector(q) * k for q in MARKS["gt3"]["GT3".index(letter)]])
    satin(rounded_path(closed([(x * k, y * k) for x, y in MARKS["rs"]]), .10 * k, pitch), .095 * k, .00055)
    return add(name, v, f, mat, col, 80)


def honeycomb(name, poly, lay, mat, col, cell=.011, wire=.0014, depth=.006, aspect=1., clip=None):
    """Modelled grille: a honeycomb of thin walls that fills an outline.

    lay(a, b, d) places a point d behind the front face. cell is the distance between cell centres,
    aspect stretches the cells along the first axis."""
    lo, hi = np.min(poly, 0) - cell, np.max(poly, 0) + cell
    s, w = cell / math.sqrt(3), wire / 2
    nodes, edges = {}, set()
    ca = cell * aspect
    for j in range(int((hi[1] - lo[1]) / (1.5 * s)) + 2):
        for i in range(int((hi[0] - lo[0]) / ca) + 2):
            cx, cy = lo[0] + (i + .5 * (j % 2)) * ca, lo[1] + j * 1.5 * s
            ks = []
            for k in range(6):
                q = math.radians(60 * k + 30)
                a, b = cx + s * math.cos(q) * aspect, cy + s * math.sin(q)
                key = (round(a * 2e5 / 20), round(b * 2e5 / 20))
                key = next((kk for kk in ((key[0] + dx, key[1] + dy) for dx in (0, -1, 1) for dy in (0, -1, 1)) if kk in nodes), key)
                nodes.setdefault(key, (a, b))
                ks.append(key)
            edges |= {tuple(sorted((ks[k], ks[(k + 1) % 6]))) for k in range(6) if ks[k] != ks[(k + 1) % 6]}
    edges = sorted(edges)
    mid = np.array([[(nodes[a][0] + nodes[b][0]) / 2, (nodes[a][1] + nodes[b][1]) / 2] for a, b in edges])
    v, f = [], []
    for (p, q), ok in zip(edges, inside(poly, mid)):
        if not ok:
            continue
        a, b = Vector(nodes[p]), Vector(nodes[q])
        n = Vector((-(b - a).y, (b - a).x)).normalized() * w
        k = len(v)
        v += [lay(*(e + n * h), d) for e in (a, b) for h, d in ((-1, depth), (-1, w * .5), (-.5, 0), (.5, 0), (1, w * .5), (1, depth))]
        f += [(k + i, k + i + 1, k + i + 7, k + i + 6) for i in range(5)]
    return add(name, v, f, mat, col, 30)


def recess(name, rim, inward, depth, wall, floor_, taper=.9, both=False, col="Body", soft=.004):
    """Closed pocket behind an opening: rim is a ring of 3D points, inward the direction of its depth."""
    rim = [Vector(p) for p in rim]
    c, d = sum(rim, Vector()) / len(rim), Vector(inward).normalized()
    side = lambda q: (q - c) - d * (q - c).dot(d)
    rows = [[q + d * h - side(q) * (1 - k) for q in rim] for h, k in ((0, 1), (soft * .3, .996), (soft, .985), (depth * .6, (1 + taper) / 2 - .01), (depth, taper))]
    v = [tuple(p) for r in rows for p in r]
    n = len(rim)
    walls = [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(4) for j in range(n)]
    v2 = [tuple(p) for p in rows[-1]] + [tuple(c + d * depth)]
    for s, nm in SIDES if both else ((1, ""),):
        t = f"_{nm}" if nm else ""
        add(f"{name}_wall{t}", v if s > 0 else flip(v), walls, wall, col, 50)
        add(f"{name}_floor{t}", v2 if s > 0 else flip(v2), [(j, (j + 1) % n, n) for j in range(n)], floor_, col, 50)


# ---------------------------------------------------------------- sheets with holes, text, surface grain
def inside(poly, pts):
    """Which points lie inside a polygon."""
    p, x, y = np.asarray(poly, float), pts[:, 0], pts[:, 1]
    r = np.zeros(len(pts), bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        c = (y0 > y) != (y1 > y)
        r ^= c & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-15) + x0)
    return r


def resample(poly, step):
    out = []
    for a, b in zip(poly, list(poly[1:]) + [poly[0]]):
        k = max(1, math.ceil(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    return out


def sheet(name, outer, holes, lay, mat, col, step=.008):
    """Fills an outline, leaving holes open, with triangles small enough to follow a curved surface."""
    rings = [resample(r, step) for r in [outer, *holes]]
    pts, edges = [], []
    for r in rings:
        n = len(pts)
        pts += r
        edges += [(n + i, n + (i + 1) % len(r)) for i in range(len(r))]
    lo, hi, edge = np.min(outer, 0), np.max(outer, 0), np.array(pts)
    g = np.array([(x + step * .5 * (j % 2), y) for j, y in enumerate(np.arange(lo[1], hi[1], step * .87)) for x in np.arange(lo[0], hi[0], step)])
    ok = inside(outer, g)
    for h in holes:
        ok &= ~inside(h, g)
    g = g[ok]
    if len(g):
        g = g[np.min(np.hypot(g[:, None, 0] - edge[None, :, 0], g[:, None, 1] - edge[None, :, 1]), 1) > step * .5]
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts + [tuple(p) for p in g]], edges, [], 0, 1e-6)
    c = np.array([np.mean([v[i][:] for i in t], 0) for t in f])
    ok = inside(outer, c)
    for h in holes:
        ok &= ~inside(h, c)
    # Slivers along the border have no usable texture direction and leave bright spots
    ok &= np.array([abs((v[j] - v[i]).cross(v[k] - v[i])) for i, j, k in f]) > step * step * .01
    return add(name, [lay(p.x, p.y) for p in v], [tuple(t) for t, k in zip(f, ok) if k], mat, col, 50)


def text(name, body, lay, height, mat, col, align="CENTER"):
    """Flat label in Blender's built-in font. height is the height of a capital letter."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.align_x, cu.resolution_u = body, align, 2
    o = bpy.data.objects.new(name, cu)
    me = bpy.data.meshes.new_from_object(o)
    k = height / .70
    v, f = [lay(p.co.x * k, p.co.y * k - height / 2) for p in me.vertices], [tuple(p.vertices) for p in me.polygons]
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)
    return add(name, v, f, mat, col)


def normals(h, depth):
    """Normal map of a tileable height field; depth is in pixels."""
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * depth / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * depth / 2
    n = np.sqrt(dx ** 2 + dy ** 2 + 1)
    return np.stack([-dx / n * .5 + .5, -dy / n * .5 + .5, .5 / n + .5, np.ones_like(h)], -1)





def faded_cloth(base, dot, w, h, pitch, along):
    """Dotted weave whose coloured dots fade out along one axis; pitch in pixels."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    row = np.floor(y / (pitch / 2))
    dx, dy = (x + (row % 2) * pitch / 2) % pitch - pitch / 2, y % (pitch / 2) - pitch / 4
    a = np.clip((.30 * pitch - np.hypot(dx * .85, dy * 1.5)) * .9, 0, 1)
    t = np.clip((y / h if along == 1 else x / w) * 1.35 - .34, 0, 1)
    t = (t * t * (3 - 2 * t))[..., None]
    weave = (.8 + .4 * ((x.astype(int) // 2 + y.astype(int) // 2) % 2))[..., None]
    c = np.array(base) * weave * (1 - .9 * t) + np.array(dot) * .055 * t * weave
    c = c * (1 - a[..., None]) + (np.array(dot) * .62 * t + np.array(base) * 2.2 * (1 - t)) * a[..., None]
    return np.concatenate([np.clip(c, 0, 1) ** (1 / 2.2), np.ones((h, w, 1))], -1)


def bumped(mat, image, strength):
    """Adds a normal map to a material."""
    nt = MATS[mat].node_tree
    n, m = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
    n.image = image
    image.colorspace_settings.name = "Non-Color"
    m.inputs["Strength"].default_value = strength
    nt.links.new(n.outputs["Color"], m.inputs["Color"])
    nt.links.new(m.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


def uv_set(o, fn):
    """Texture coordinates from a function of the vertex index."""
    uv = o.data.uv_layers.new(name="UVMap") if not o.data.uv_layers else o.data.uv_layers[0]
    for l in o.data.loops:
        uv.data[l.index].uv = fn(l.vertex_index)
