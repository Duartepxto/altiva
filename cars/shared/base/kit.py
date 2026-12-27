"""Modelling tools shared by the new cars: panels cut from the master surface, solids, lettering and textures.

The folder of the car comes first on sys.path, so "surface" is the surface of that car. Cars finished before this file
existed keep their own copy of it."""
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from mathutils.geometry import delaunay_2d_cdt

import surface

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
    if isinstance(r, tuple) and len(r) == 2 and n != 2:
        r = [r] * n
    pts = [Vector(p) for p in path]
    for i, p in enumerate(pts):
        a, b = pts[(i - 1) % n if closed else max(i - 1, 0)], pts[(i + 1) % n if closed else min(i + 1, n - 1)]
        q = (b - a).to_track_quat("Z", "Y")
        rx, ry = r[i] if isinstance(r, list) else (r, r)
        for k in range(sides):
            t = 2 * math.pi * k / sides
            v.append(p + q @ Vector((rx * math.cos(t), ry * math.sin(t), 0)))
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


def skin_area(me):
    """Area of the outer skin, without the walls that a cutter leaves behind."""
    cut = {i for i, m in enumerate(me.materials) if m and m.name == "cut"}
    return sum(p.area for p in me.polygons if p.material_index not in cut)


def boolean(target, cutter, op, expect=None, first=0, strict=False, loss=.15):
    """Exact boolean. An unlucky alignment can empty the result, so retry with the cutter moved by a hair.

    expect is the skin area that must remain; without it a cut may take at most 15 %."""
    whole = skin_area(target.data)
    for k in range(first, 6):
        if k == 2:  # slivers left by an earlier cut can upset the solver
            bm = bmesh.new()
            bm.from_mesh(target.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
            bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges)
            bm.to_mesh(target.data)
            print("CLEANED", len([e for e in bm.edges if not e.is_manifold]), "open edges")
            bm.free()
        cutter.location = [(k * 7919 % 13 - 6) * 1.3e-5 * bool(k), (k * 104729 % 11 - 5) * 1.1e-5 * bool(k), (k * 15485863 % 17 - 8) * .9e-5 * bool(k)]
        me = boolean_once(target, cutter, op, k % 2 == 1)
        area = skin_area(me)
        if op == "INTERSECT":
            good = area > 1e-6
        else:
            good = abs(area - expect) < .012 * whole if expect else area > (1 - loss) * whole
        if good:
            return me
    if strict:
        return None
    print("BADCUT", op, "area", round(area, 3), "expected", expect and round(expect, 3), "of", round(whole, 3))
    return me


def boolean_once(target, cutter, op, tolerant):
    m = target.modifiers.new("b", "BOOLEAN")
    m.operation, m.object, m.solver, m.material_mode = op, cutter, "EXACT", "TRANSFER"
    m.use_hole_tolerant = m.use_self = tolerant
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    target.modifiers.remove(m)
    return me


def arch_normals(me, rounds=14):
    """Vertex normals, blurred around the wheel arches: the crest crosses the grid at an angle there and would leave a jagged highlight."""
    n = np.array([k.vector[:] for k in me.vertex_normals])
    co = np.array([p.co[:] for p in me.vertices])
    e = np.array([k.vertices[:] for k in me.edges])
    e = np.concatenate([e, e[:, ::-1]])
    count = np.maximum(np.bincount(e[:, 0], minlength=len(n)), 1)[:, None]
    ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    w = np.zeros(len(n))
    inner = getattr(surface, "ARCH_INNER", co[:, 1].max() - .21)  # half width where the wings begin
    for ax, z, r0 in (surface.ARCH_F, surface.ARCH_R):
        r = np.hypot(co[:, 0] - ax, co[:, 2] - z)
        w = np.maximum(w, ease((r0 + .37 - r) / .14) * ease((z + .52 - co[:, 2]) / .08) * ease((np.abs(co[:, 1]) - inner) / .08))
    w = w[:, None] * .6
    for _ in range(rounds):
        a = np.stack([np.bincount(e[:, 0], n[e[:, 1], k], len(n)) for k in range(3)], 1) / count
        n += w * (a - n)
        n /= np.linalg.norm(n, axis=1)[:, None]
    return [Vector(k) for k in n]


class Body:
    def __init__(self):
        v, f = surface.mesh_data(nx=170, ns=81) if os.environ.get("DRAFT") else surface.mesh_data()  # DRAFT: coarser and three times faster
        self.o = temp(v, f, False)
        me = self.o.data
        me.shade_smooth()
        MASTER["bvh"] = BVHTree.FromPolygons([p.co.copy() for p in me.vertices], [tuple(p.vertices) for p in me.polygons])
        MASTER["n"] = arch_normals(me)
        MASTER["co"] = [p.co.copy() for p in me.vertices]
        MASTER["f"] = [tuple(p.vertices) for p in me.polygons]

    def cut(self, poly, axis, lo, hi, name=None, mat="paint", col="Body", both=False, gap=.002, thick=.008, solid=None, origin=None, loss=.15):
        """Takes a panel out of the body along the outline, leaving a shut line."""
        def solids(g):
            v, f = solid(g) if solid else prism(outset(poly, g) if g else poly, axis, lo, hi)
            return v, f
        made, t0 = [], time.time()
        v, f = solids(gap if name else 0)
        v = [tuple(p) for p in v]
        if both:
            k = len(v)
            v, f = v + flip(v), f + [tuple(i + k for i in q) for q in f]
        hole = temp(v, f, True)
        if name:
            v, f = solids(-gap)
            c = temp(v, f, True)
            rest = None
            for k in range(6):  # the piece and the hole must add up to the whole, or the solver lost part of the panel
                piece = boolean(self.o, c, "INTERSECT", first=k)
                taken = skin_area(piece) * (2 if both else 1)
                rest = boolean(self.o, hole, "DIFFERENCE", skin_area(self.o.data) - taken, strict=True) if taken > 1e-4 else None
                if rest:
                    break
            if not rest:
                print("BADPANEL", name, round(taken, 4))
                rest = boolean(self.o, hole, "DIFFERENCE")
            made.append(panel(piece, name + ("_R" if both else ""), mat, col, thick, origin))
            bpy.data.objects.remove(c)
            if both:
                made.append(mirrored(made[0], name + "_L"))
        else:
            rest = boolean(self.o, hole, "DIFFERENCE", loss=loss)
        self.o.data = rest
        bpy.data.objects.remove(hole)
        if time.time() - t0 > 2.5:
            print("SLOWCUT", name, round(time.time() - t0, 1))
        return made

    def finish(self, thick=.010):
        me = self.o.data.copy()
        bpy.data.objects.remove(self.o)
        return panel(me, "body_shell", "paint", "Body", thick)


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
        if mat == "paint":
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


def master_normals(me, tol=2e-4):
    """Copies the shading of the uncut surface, so cuts leave no ripples."""
    me.set_sharp_from_angle(angle=math.radians(40))
    vn = []
    for v in me.vertices:
        p, _, i, d = MASTER["bvh"].find_nearest(v.co)
        if d > tol:
            vn.append(None)
            continue
        ids = MASTER["f"][i]
        w = poly_3d_calc([MASTER["co"][k] for k in ids], p)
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
GLYPHS = {
    "P": [[(0, 0), (0, 1), (1, 1), (1, 0.42), (0, 0.42)]],
    "O": [[(0.5, 0), (0, 0), (0, 1), (1, 1), (1, 0), (0.5, 0)]],
    "R": [[(0, 0), (0, 1), (1, 1), (1, 0.42), (0, 0.42)], [(0.55, 0.42), (1, 0)]],
    "S": [[(1, 1), (0, 1), (0, 0.5), (1, 0.5), (1, 0), (0, 0)]],
    "C": [[(1, 1), (0, 1), (0, 0), (1, 0)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.5), (0.9, 0.5)]],
    "F": [[(1, 1), (0, 1), (0, 0)], [(0, 0.5), (0.85, 0.5)]],
    "G": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, 0.5), (0.5, 0.5)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "3": [[(0, 1), (1, 1), (1, 0.52), (0.3, 0.52)], [(0.98, 0.52), (1, 0.5), (1, 0), (0, 0)]],
    "0": [[(0.5, 0), (0, 0), (0, 1), (1, 1), (1, 0), (0.5, 0)]],
    "1": [[(0.2, 0.8), (0.6, 1), (0.6, 0)]],
    "4": [[(0.8, 0), (0.8, 1), (0, 0.3), (1, 0.3)]],
    "5": [[(1, 1), (0, 1), (0, 0.55), (1, 0.55), (1, 0), (0, 0)]],
    "6": [[(1, 1), (0, 1), (0, 0), (1, 0), (1, 0.5), (0, 0.5)]],
    "7": [[(0, 1), (1, 1), (0.35, 0)]],
    "8": [[(0, 0.5), (0, 1), (1, 1), (1, 0), (0, 0), (0, 0.5), (1, 0.5)]],
    "9": [[(0, 0), (1, 0), (1, 1), (0, 1), (0, 0.5), (1, 0.5)]],
    "M": [[(0, 0), (0, 1), (0.5, 0.35), (1, 1), (1, 0)]],
    "I": [[(0.15, 0), (0.15, 1)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "U": [[(0, 1), (0, 0), (1, 0), (1, 1)]],
    "2": [[(0, 1), (1, 1), (1, 0.5), (0, 0.5), (0, 0), (1, 0)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "X": [[(0, 0), (1, 1)], [(0, 1), (1, 0)]],
    "-": [[(0.1, 0.48), (0.9, 0.48)]],
    ".": [[(0.05, 0.02), (0.25, 0.02)]],
    ":": [[(0.05, 0.26), (0.25, 0.26)], [(0.05, 0.74), (0.25, 0.74)]],
    "A": [[(0, 0), (0, 1), (1, 1), (1, 0)], [(0, 0.45), (1, 0.45)]],
    "Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]],
    "D": [[(0, 0), (0, 1), (0.7, 1), (1, 0.75), (1, 0.25), (0.7, 0), (0, 0)]],
    "B": [[(0, 0), (0, 1), (1, 1), (1, 0.5), (0, 0.5)], [(1, 0.5), (1, 0), (0, 0)]],
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "K": [[(0, 0), (0, 1)], [(1, 1), (0.08, 0.5), (1, 0)]],
    "/": [[(0.15, 0), (0.85, 1)]],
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
        rim = [[], []]  # vertex numbers along either edge
        old = [None, None]
        for i, p in enumerate(fine):
            t = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
            ext = t * weight / 2 * (-1 if i == 0 else 1 if i == len(fine) - 1 else 0)
            n = Vector((-t.y, t.x)) * weight / 2
            for k, q in enumerate((p + ext - n, p + ext + n)):
                if old[k] is not None and (q - old[k]).dot(t) <= 1e-6:
                    rim[k].append(rim[k][-1])  # inside of a tight bend: wait instead of folding back
                    continue
                old[k] = q
                rim[k].append(len(v))
                v.append(lay(*q))
        for i in range(len(fine) - 1):
            q = list(dict.fromkeys((rim[0][i], rim[1][i], rim[1][i + 1], rim[0][i + 1])))
            if len(q) > 2:
                f.append(tuple(q))
    return add(name, v, f, mat, col)


def lettering(name, text, lay, height, width, weight, mat, col, gap=.35, shear=0., corner=.22):
    """Centred line of text drawn with the glyph strokes."""
    adv = [(.0 if c == " " else (.3 if c in "I.:" else 1.)) * width + (gap * width) for c in text]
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
    if len({len(r) for r in rows}) != 1:
        raise ValueError(f"uneven rows in {name}")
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


class Facing:
    """Drawing plane that looks along d: u runs horizontally, z is up. Used for parts that wrap around a corner."""
    def __init__(self, d, reach=.30):
        self.d, self.reach = Vector(d).normalized(), reach
        self.r = Vector((-self.d.y, self.d.x, 0))

    def uv(self, p):
        return Vector(p).dot(self.r), p[2]

    def at(self, u, z, h=0.):
        o = self.r * u + Vector((0, 0, z))
        p = surf(o + self.d * 7, -self.d)
        return (p or o) + self.d * h

    def solid(self, poly):
        near = min(self.at(*p).dot(self.d) for p in poly) - self.reach

        def make(g):
            q = outset(poly, g) if g else poly
            k = len(q)
            v = [self.r * u + Vector((0, 0, z)) + self.d * h for h in (near, near + 3) for u, z in q]
            return v, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]
        return make


def clip(poly, a, b):
    """Part of a polygon on the left of the line from a to b."""
    side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    out = []
    for p, q in zip(poly, list(poly[1:]) + [poly[0]]):
        s, t = side(p), side(q)
        if s >= 0:
            out.append(tuple(p))
        if (s > 0 > t) or (s < 0 < t):
            k = s / (s - t)
            out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
    return out


def plaque(name, poly, holes, lay, t, mat, col, step=.006, bev=.25):
    """Raised emblem or letter: flat top, chamfered edge. lay(u, v, h)."""
    rows = lambda ring_, s: [[lay(*p, 0) for p in ring_], [lay(*p, t * (1 - bev)) for p in ring_], [lay(*p, t) for p in outset(ring_, -s * t * bev)]]
    o = [sheet(name, outset(poly, -t * bev), [outset(h, t * bev) for h in holes], lambda u, v: lay(u, v, t), mat, col, step)]
    for i, (r, s) in enumerate([(poly, 1)] + [(h, -1) for h in holes]):
        o.append(loft(f"{name}_edge{i or ''}", rows(r, s), mat, col, True, angle=60))
    return o


def bars(name, poly, lay, zs, height, depth, mat, col, lean=0., step=.03):
    """Horizontal blades that end at the outline poly, given as (y, z). lay(y, z, d) places a point d behind the front."""
    v, f = [], []
    for z in zs:
        xs = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(poly, list(poly[1:]) + [poly[0]]) if (a[1] > z) != (b[1] > z))
        for a, b in zip(xs[::2], xs[1::2]):
            n, k = max(2, int((b - a) / step) + 1), len(v)
            for y in np.linspace(a, b, n):
                y = float(y)
                v += [lay(y, z - height / 2, .001), lay(y, z - height / 5, 0), lay(y, z + height / 5, 0), lay(y, z + height / 2, .001), lay(y, z + height / 2 + lean, depth), lay(y, z - height / 2 + lean, depth)]
            f += [(k + i * 6 + j, k + i * 6 + (j + 1) % 6, k + i * 6 + 6 + (j + 1) % 6, k + i * 6 + 6 + j) for i in range(n - 1) for j in range(6)] + [tuple(range(k, k + 6)), tuple(range(k + n * 6 - 6, k + n * 6))]
    return add(name, v, f, mat, col, 40)


# ---------------------------------------------------------------- grilles
def honeycomb(name, poly, lay, mat, col, cell=.011, wire=.0014, depth=.006, aspect=1., clip=None, gaps=()):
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
        if not ok or any(math.hypot((nodes[p][0] + nodes[q][0]) / 2 - g[0], (nodes[p][1] + nodes[q][1]) / 2 - g[1]) < g[2] for g in gaps):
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


def raised(name, poly, h0, h1, mat, bev, lay, col="Interior"):
    """Key or plate that follows the surface."""
    rows = [[lay(*p, h0) for p in poly], [lay(*p, h1 - bev) for p in poly], [lay(*p, h1) for p in outset(poly, -bev)]]
    c, size = np.mean(poly, 0), np.max(np.ptp(poly, 0))
    rows += [[lay(*(c + (np.array(p) - c) * k), h1) for p in poly] for k in ((.8, .6, .4, .2, .0005) if size > .03 else (.0005,))]
    return loft(name, rows, mat, col, True, False, 40)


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


def thicken(o, thick):
    """Gives a panel its thickness along the smooth normals of the uncut surface: thin slivers have unreliable normals of their own."""
    me = o.data
    co, own = [v.co.copy() for v in me.vertices], [v.normal.copy() for v in me.vertices]
    n = []
    for p, q in zip(co, own):
        c, _, i, d = MASTER["bvh"].find_nearest(p)
        ids = MASTER["f"][i]
        w = poly_3d_calc([MASTER["co"][k] for k in ids], c)
        n.append(sum((MASTER["n"][k] * a for k, a in zip(ids, w)), Vector()).normalized() if d < 5e-4 else q)
    k, faces = len(co), [tuple(p.vertices) for p in me.polygons]
    count = {}
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            count.setdefault((min(a, b), max(a, b)), []).append((a, b))
    rim = [e[0] for e in count.values() if len(e) == 1]
    paint = me.materials[0].name == "paint"
    mats = list(me.materials) + ([MATS["inner"]] if paint else [])
    new = bpy.data.meshes.new(me.name)
    new.from_pydata([p[:] for p in co] + [(p - q * thick)[:] for p, q in zip(co, n)], [], faces + [tuple(i + k for i in reversed(f)) for f in faces] + [(b, a, a + k, b + k) for a, b in rim])
    for m in mats:
        new.materials.append(m)
    new.polygons.foreach_set("material_index", [0] * len(faces) + [1 if paint else 0] * (len(faces) + len(rim)))
    new.shade_smooth()
    o.data = new
    bpy.data.meshes.remove(me)
