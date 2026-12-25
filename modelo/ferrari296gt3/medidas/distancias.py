import bpy,re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
S={o.name for o in bpy.data.collections["Studio"].objects}
objs=[o for o in bpy.data.objects if o.type=="MESH" and o.name not in S]
T=[(o.name,BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])) for o in objs]
for l in open(__import__("os").path.join(__import__("os").path.dirname(__file__), "pontos_resolvidos.txt")):
    m=re.match(r"PT (\w+)\s+\[([^\]]+)\]",l)
    if m:
        p=Vector([float(q) for q in m[2].split()])
        d=min((t.find_nearest(p)[3] or 9,n) for n,t in T);print("HIT",m[1],[round(q,3) for q in p],round(d[0]*1000,1),"mm",d[1])
