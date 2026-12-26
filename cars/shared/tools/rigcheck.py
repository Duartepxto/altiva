"""Checks the wheels in every picture of a film from the side, without rendering any.

blender -b car.blend -P cars/shared/tools/rigcheck.py -- <atelier script> <out dir> enter|drive <frames> 1 640 0:0 car=<name>

The brakes may not move from their wheel, and the body may not come down onto a tyre. Parts of the body that cover the top of a
rear tyre from outside show less than 0 mm at rest too: only what shrinks far below its number at rest needs a look."""
import bpy,sys,os,math,importlib.util
import numpy as np
S=os.path.dirname(os.path.abspath(__file__))
sp=importlib.util.spec_from_file_location('film',S+'/film.py'); film=importlib.util.module_from_spec(sp); sys.modules['film']=film; sp.loader.exec_module(film)
film.main()
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
ob=bpy.data.objects; n=int(max(c.range()[1] for c in ob['Film_car'].animation_data.action.fcurves))
hubs={e:ob['wheel_'+e] for e in ('FL','FR','RL','RR')}
held=[o for o in ob if film.BRAKES.match(o.name)]
def up(o):
    while o.parent:
        if o.parent.name in ('wheel_FL','wheel_FR','wheel_RL','wheel_RR'): return o.parent
        o=o.parent
def world(o):
    e=o.evaluated_get(dg); m=e.to_mesh(); v=np.empty(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); e.to_mesh_clear(); return v.reshape(-1,3)
sc.frame_set(0); dg=bpy.context.evaluated_depsgraph_get()
body=ob['Film_body']
T={}
for e,h in hubs.items():
    t=ob['tyre_'+e]; M=np.array(t.matrix_world); v=world(t)@M[:3,:3].T+M[:3,3]; a,b=v.min(0),v.max(0); T[e]=(h.matrix_world.inverted(),(a+b)/2,(b[2]-a[2])/2,a,b)
arcs={e:[] for e in T}
for o in ob:
    if o.type!='MESH' or o.name.startswith('Film_'): continue
    p=o
    while p and p is not body: p=p.parent
    if not p: continue
    M=np.array(o.matrix_world); v=world(o)
    if not len(v): continue
    v=v@M[:3,:3].T+M[:3,3]
    for e,(_,c,r,a,b) in T.items():
        k=(v[:,1]>a[1]+.01)&(v[:,1]<b[1]-.0)&(np.hypot(v[:,0]-c[0],v[:,2]-c[2])<r+.15)&(np.hypot(v[:,0]-c[0],v[:,2]-c[2])>r-.03)&(v[:,2]>c[2]+r*.4)
        if k.any(): arcs[e].append((o.name,v[k]))
B0=np.array(body.matrix_world); H0={e:np.array(h.matrix_world) for e,h in hubs.items()}
rel0={}; worst=0; wa=0; low={}; first={}
for f in range(n+1):
    sc.frame_set(f)
    for o in held:
        h=up(o)
        if h is None: print('RIG NOT ON A WHEEL',o.name); continue
        m=h.matrix_world.inverted()@o.matrix_world
        if f==0: rel0[o.name]=m.copy()
        d=rel0[o.name].inverted()@m; worst=max(worst,(rel0[o.name].translation-m.translation).length); wa=max(wa,abs(m.to_quaternion().rotation_difference(rel0[o.name].to_quaternion()).angle))
    B=np.array(body.matrix_world)@np.linalg.inv(B0)
    for e,(_,c,r,a,b) in T.items():
        H=np.array(hubs[e].matrix_world)@np.linalg.inv(H0[e]); W=np.linalg.inv(H)@B
        for name,v in arcs[e]:
            q=v@W[:3,:3].T+W[:3,3]; d=float((np.hypot(q[:,0]-c[0],q[:,2]-c[2])-r).min())*1000
            if f==0: first[(e,name)]=d
            if d<low.get((e,name),(1e9,0))[0]: low[(e,name)]=(d,f)
print(f'RIG {len(held)} held parts, frames 0-{n}: moved {worst*1000:.4f} mm, turned {math.degrees(wa):.4f} deg')
for (e,name),(d,f) in sorted(low.items(),key=lambda x:x[1][0]):
    if d<12: print(f'RIG {e} {name}: {first[(e,name)]:.0f} mm at rest, {d:.0f} mm in picture {f}')
