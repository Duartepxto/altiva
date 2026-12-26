"""Checks a built car, one stage at a time.

blender -b car.blend -P cars/shared/base/check.py -- <car folder> <stage> <result.json> [out.glb]

stage: surface, panels, wheels, cabin or final. Each stage also runs the checks of the ones before it. The result has one
entry per check: ok, what was found, and what to do about it. The sizes come from carro.json, so the script is the same for all
cars. holes.py and the comparison with photographs are run by the skill, next to this one."""
import json
import math
import os
import re
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

A = sys.argv[sys.argv.index("--") + 1:]
FOLDER, STAGE, OUT = os.path.abspath(A[0]), A[1], A[2]
sys.path[:0] = [os.path.join(FOLDER, "code"), os.path.dirname(os.path.abspath(__file__))]
import spec  # noqa: E402

ORDER = ("surface", "panels", "wheels", "cabin", "final")
SIZE_OFF, FIT_WORST, FIT_MEAN = .005, .020, .010  # metres
FOLD = 2e-6  # square metres: smaller faces than this only turn back at the very ends, where the caps close, and cuts survive it
CAR = spec.load(FOLDER)
STUDIO = {o.name for o in bpy.data.collections["Studio"].objects}
car = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in STUDIO]
RESULT = {}


def note(name, bad, found, advice):
    """carro.json can accept a finding that was looked at and has a reason: "aceites": {"leaks": "why"}."""
    why = CAR.get("aceites", {}).get(name) if bad else None
    RESULT[name] = {"ok": not bad or bool(why), "found": found, "advice": advice if bad and not why else "", **({"accepted": why} if why else {})}
    print("OK   " if not bad else "ACCEPTED" if why else "FAIL ", name, found)


def box(objs):
    p = np.array([(o.matrix_world @ v.co)[:] for o in objs for v in o.data.vertices])
    return p.min(0), p.max(0)


def without(pattern):
    """The official sizes leave out mirrors, number plates and the aerial."""
    return [o for o in car if not re.search(pattern, o.name) and len(o.data.vertices)]


def compare(name, rows, advice):
    found = {k: {"model": round(v * 1000), "official": round(o * 1000)} for k, v, o in rows if o}
    note(name, [k for k, v, o in rows if o and abs(v - o) > SIZE_OFF + 1e-6], found, advice)


def sizes():
    m = CAR["m"]
    skip = r"^(plate|number_plate|aerial|antenna)"
    (x0, *_), (x1, *_) = box(without(skip))
    low, high = box(without(skip + r"|mirror"))
    compare("sizes", [("length", x1 - x0, m.get("comprimento")), ("width", high[1] - low[1], m.get("largura")), ("height", high[2], m.get("altura"))],
            "Mais de 5 mm da medida oficial: corrigir as linhas em surface.py. Se as fotografias contradisserem a ficha, escrever em PENDENTES.md e em carro.json (aceites).")


def wheels():
    m, at = CAR["m"], {}
    for k in ("FL", "FR", "RL", "RR"):
        o = [o for o in car if o.name == f"tyre_{k}"]
        if not o:
            return note("wheels", True, f"tyre_{k} missing", "Os pneus chamam-se tyre_FL, tyre_FR, tyre_RL e tyre_RR.")
        lo, hi = box(o)
        at[k] = (lo + hi) / 2
    compare("wheels", [("wheelbase", at["RL"][0] - at["FL"][0], m.get("eixos")), ("track front", at["FR"][1] - at["FL"][1], m.get("viaFrente")), ("track rear", at["RR"][1] - at["RL"][1], m.get("viaTras"))],
            "Rodas fora do sítio: ver FRONT_AXLE e REAR_AXLE em surface.py e as vias em carro.json.")


def hubs():
    """The films of the site turn everything that hangs from wheel_FL and the others, except the calipers."""
    lost = [f"wheel_{k}" for k in ("FL", "FR", "RL", "RR") if f"wheel_{k}" not in bpy.data.objects or not bpy.data.objects[f"wheel_{k}"].children]
    note("hubs", lost, lost or "all", "Pendurar o pneu, a jante e o disco de cada roda num objeto wheel_FL, wheel_FR, wheel_RL ou wheel_RR, no centro da roda.")


def master():
    import surface
    v, f = surface.mesh_data()
    return np.asarray(v, float), [tuple(int(k) for k in q) for q in f]


def folds():
    """Neighbouring faces that turn back on each other. A fold of 3 mm is enough to make a cut fail."""
    v, f = master()
    q = np.array([c + (c[-1],) * (4 - len(c)) for c in f])
    n = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
    size = np.linalg.norm(n, axis=1)
    n /= np.maximum(size, 1e-15)[:, None]
    edges, bad = {}, []
    for i, c in enumerate(f):
        for a, b in zip(c, c[1:] + c[:1]):
            edges.setdefault((min(a, b), max(a, b)), []).append(i)
    for (a, b), t in edges.items():
        if len(t) == 2 and min(size[t[0]], size[t[1]]) > FOLD and n[t[0]] @ n[t[1]] < -.3:
            bad.append((v[a] + v[b]) / 2)
    note("folds", bad, {"edges": len(bad), "near": sorted({tuple(round(float(k), 1) for k in p) for p in bad})[:8]},
         "A superfície dobra sobre si nestes sítios: espalhar os pontos das linhas antes de alisar.")


def fit():
    """Distance from the points measured in the photographs to the body surface."""
    path = f"{FOLDER}/medidas/cameras.json"
    skin = CAR.get("pele", [])
    if not skin or not os.path.exists(path):
        return note("fit", True, "no measured points", "Pôr em carro.json (pele) os pontos de medidas/pontos.json que estão na chapa.")
    with open(path, encoding="utf-8") as f:
        points = json.load(f)["points"]
    lost = [n for n in skin if n not in points]
    v, f = master()
    tree = BVHTree.FromPolygons([tuple(p) for p in v], f)
    off = {n: tree.find_nearest(Vector(points[n]))[3] for n in skin if n in points}
    worst = sorted(off.items(), key=lambda k: -k[1])[:8]
    mean = sum(off.values()) / max(1, len(off))
    note("fit", lost or len(off) < 12 or mean > FIT_MEAN or worst[0][1] > FIT_WORST,
         {"points": len(off), "mean_mm": round(mean * 1000, 1), "worst_mm": {n: round(d * 1000, 1) for n, d in worst}, "not_in_cameras": lost},
         "Precisa de 12 pontos na chapa, média até 10 mm e nenhum acima de 20 mm. Corrigir as linhas junto aos piores.")


def empty():
    bad = [o.name for o in car if not o.data.polygons]
    note("empty", bad, bad or len(car), "Peças sem faces: o corte falhou ou o contorno não toca na carroçaria.")


def emblems():
    bad = [o.name for o in car if re.match(r"(badge|name|logo|crest|emblem)_", o.name)]
    note("emblems", bad and not CAR.get("emblemas"), {"allowed": bool(CAR.get("emblemas")), "found": bad[:12]},
         "Os emblemas estão desligados: fazê-los só com `if frame.EMBLEMS:`, ou o utilizador pede-os e carro.json passa a ter emblemas: true.")


def packed():
    bad = [i.name for i in bpy.data.images if i.source != "VIEWER" and not i.packed_file and i.users]
    note("textures packed", bad, bad or "all", "Texturas fora do ficheiro: usar texture() ou image(), que as guardam lá dentro.")
    bare = [o.name for o in car for m in o.data.materials[:1] if m and m.use_nodes and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes) and not o.data.uv_layers]
    note("texture coordinates", bare, bare or "all", "Juntar o material a TILE em looks.py ou dar coordenadas à peça.")


def fills():
    """Faces drawn over their own outline, like a hook that becomes a solid blade: some triangles turn over and lie on others."""
    bad, dg = [], bpy.context.evaluated_depsgraph_get()
    for o in car:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        m.calc_loop_triangles()
        got = {}
        for t in m.loop_triangles:
            if t.normal.dot(m.polygons[t.polygon_index].normal) < -.05:
                got[t.polygon_index] = got.get(t.polygon_index, 0) + t.area
        if any(a > 1e-4 for a in got.values()):  # below 1 cm2 it is a crumb left by a cut, that nobody sees
            bad.append(o.name)
        e.to_mesh_clear()
    note("fills", bad, bad or "none", "Contornos mal preenchidos: usar patch() ou sheet() em vez de uma face só.")


def poking():
    """Parts of the cabin that stick out through the skin."""
    inside = bpy.data.collections.get("Interior")
    v, f = master()
    up = CAR["m"].get("subir", 0)
    tree, bad = BVHTree.FromPolygons([tuple(p) for p in v], f), {}
    for o in inside.objects if inside else ():
        for p in o.data.vertices if o.type == "MESH" else ():
            c = o.matrix_world @ p.co - Vector((0, 0, up))
            q, n, _, d = tree.find_nearest(c)
            if d > .004 and (c - q).dot(n) > 0 and c.z > .25:
                bad[o.name] = max(bad.get(o.name, 0), round(d * 1000))
    note("poking", bad or not inside, bad or ("none" if inside else "no Interior collection"), "Peças do interior que furam a chapa (em mm), ou interior por fazer.")


def leaks(n=5000):
    """Rays from inside the cabin that leave the car without crossing a window."""
    for o in bpy.data.objects:
        if o.name in STUDIO:
            o.hide_viewport = True
    bpy.context.view_layer.update()
    d, sc, found, k = bpy.context.evaluated_depsgraph_get(), bpy.context.scene, {}, math.pi * (3 - math.sqrt(5))
    x, y, z = CAR["eye"]
    spots = CAR.get("dentro") or [(x, 0, z), (x, y, z), (x, -y, z), (x - .65, y, z - .55), (x - .65, -y, z - .55)]  # head height, then the footwells
    for origin in spots:
        for i in range(n):
            c = 1 - 2 * (i + .5) / n
            r = math.sqrt(1 - c * c)
            v = Vector((r * math.cos(i * k), r * math.sin(i * k), c))
            if not sc.ray_cast(d, Vector(origin), v)[0]:
                found.setdefault(str([round(q, 2) for q in origin]), []).append([round(q, 2) for q in v])
    for o in bpy.data.objects:
        if o.name in STUDIO:
            o.hide_viewport = False
    note("leaks", found, {o: {"rays": len(v), "directions": v[:5]} for o, v in found.items()} or "none", "Dali vê-se a rua sem passar por um vidro: fechar o interior nessa direção.")


def export(path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in car:
        o.hide_viewport = False
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_apply=True)
    size = os.path.getsize(path) / 1e6
    note("glb", size < .1, f"{size:.1f} MB", "A exportação para a Web saiu vazia.")


def main():
    at = ORDER.index(STAGE)
    for first, *checks in (("surface", sizes, folds, fit, emblems), ("panels", empty), ("wheels", wheels, hubs), ("cabin", packed, fills, poking, leaks)):
        for check in checks if ORDER.index(first) <= at else ():
            try:
                check()
            except Exception as e:  # one broken check must not hide the others
                note(check.__name__, True, f"{type(e).__name__}: {e}", "A verificação falhou: ver o erro.")
    if STAGE == "final" and len(A) > 3:
        export(A[3])
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(RESULT, f, ensure_ascii=False, indent=1)


main()
