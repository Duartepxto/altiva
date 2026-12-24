"""Vectorised copy of tools/solve_cameras.py (numpy only)."""
import json,sys,numpy as np
D=json.load(open(sys.argv[1])); W,H=D["size"]
CAMS,NAMES=list(D["start"]),list(D["guess"]); N=7*len(CAMS)
def rot(r):
    t=np.linalg.norm(r)+1e-12;k=r/t
    K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def look(p,t):
    f=np.array(t,float)-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r)
    return np.array([r,-np.cross(r,f),f])
R0=np.array([look(np.array(D["start"][c][0],float),D["start"][c][1]) for c in CAMS])
C0=np.array([D["start"][c][0] for c in CAMS],float);F0=np.array([D["start"][c][2] for c in CAMS],float)
P0=np.array([D["guess"][n] for n in NAMES],float).ravel()
def pixel(crop,x,y):
    _,x0,y0,w,cw,ch=D["crops"][crop];return [W*(x0+x/cw*w),H*(y0+y/ch*w)]
MK=D["marks"]
ci=np.array([CAMS.index(D["crops"][m[0]][0]) for m in MK]);ni=np.array([NAMES.index(m[1]) for m in MK]);sg=np.array([m[2] for m in MK],float)
px=np.array([pixel(m[0],m[3],m[4]) for m in MK]);wt=np.array([(m[5] if isinstance(m[5],list) else [m[5]]*2) if len(m)>5 else [1.,1.] for m in MK])
FX=[(NAMES.index(n)*3+k,v,w[k] if isinstance(w,list) else w) for n,(*xyz,w) in D["fixed"].items() for k,v in enumerate(xyz) if v is not None]
fi=np.array([f[0] for f in FX]);fv=np.array([f[1] for f in FX]);fw=np.array([f[2] for f in FX])
def unpack(p):
    q=p[:N].reshape(-1,7)
    return np.array([rot(q[i,:3])@R0[i] for i in range(len(CAMS))]),C0+q[:,3:6],F0*np.exp(q[:,6]),p[N:].reshape(-1,3)
def res(p):
    R,C,f,X=unpack(p);Y=X[ni].copy();Y[:,1]*=sg
    v=np.einsum('ijk,ik->ij',R[ci],Y-C[ci])
    e=(f[ci][:,None]*v[:,:2]/v[:,2:]+[W/2,H/2]-px)*wt
    return np.concatenate([e.ravel(),(p[N:]-P0)*1.5,p[:N]*np.array([([.05]*5+[15. if c in 'ST' else .05]+[8.]) for c in CAMS]).ravel(),(p[N:][fi]-fv)*fw])
p,lam=np.concatenate([np.zeros(N),P0]),.1;e=res(p)
cost=lambda e:np.where(abs(e)<4,e*e,8*abs(e)-16).sum()
for _ in range(400):
    J=np.array([(res(p+d)-e)/1e-6 for d in np.eye(len(p))*1e-6]).T
    w=np.where(abs(e)>4,np.sqrt(4/np.maximum(abs(e),1e-9)),1);A=J*w[:,None];M=A.T@A;b=A.T@(e*w)
    q=p+np.linalg.solve(M+lam*np.diag(np.diag(M)+1e-9),-b);e2=res(q)
    if cost(e2)<cost(e):
        dn=cost(e)-cost(e2)<1e-4;p,e,lam=q,e2,max(lam*.4,1e-9)
        if dn:break
    else:
        lam*=4
        if lam>1e9:break
R,C,f,X=unpack(p)
for i,c in enumerate(CAMS):print("CAMERA",c,C[i].round(2),"f",round(f[i]))
print("cost",cost(e),"rms",np.sqrt(np.mean(e[:2*len(MK)]**2)).round(2))
for i,m in enumerate(MK):
    if max(abs(e[2*i:2*i+2]))>3:print("CHECK",m[0],m[1],m[2],e[2*i:2*i+2].round(1))
for n,x in zip(NAMES,X):print("POINT",n,x.round(3))
json.dump({"size":[W,H],"crops":D["crops"],"cameras":{c:{"R":R[i].tolist(),"C":C[i].tolist(),"f":f[i]} for i,c in enumerate(CAMS)}},open(sys.argv[2],"w"))
