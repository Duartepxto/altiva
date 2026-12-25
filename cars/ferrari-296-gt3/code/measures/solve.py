import json,sys,importlib
import numpy as np
sys.path.insert(0,'.')
from marks import *
CAMS=[c for c in VIEW if c not in (sys.argv[1].split(',') if len(sys.argv)>1 else [])];NM=list(GUESS);N=9*len(CAMS)
def rot(r):
    t=np.linalg.norm(r)+1e-12;k=r/t;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def look(p,t,up):
    f=np.array(t,float)-p;f/=np.linalg.norm(f);r=np.cross(f,up);r/=np.linalg.norm(r);return np.array([r,-np.cross(r,f),f])
R0=[look(np.array(START[c][0],float),START[c][1],[0,0,1] if c!="P5" else [0,-1,0]) for c in CAMS]
C0=np.array([START[c][0] for c in CAMS],float);f0=np.array([F0[c] for c in CAMS],float);P0=np.array([GUESS[n] for n in NM],float).ravel()
W=[(i,NM.index(m[0]),m[1],*(((m[2]-640)/VIEW[c][0]+VIEW[c][1]-500),((m[3]-400)/VIEW[c][0]+VIEW[c][2]-VIEW[c][3]/2)),m[4] if len(m)>4 else 1.) for i,c in enumerate(CAMS) for m in M[c]]
ci,ni=np.array([w[0] for w in W]),np.array([w[1] for w in W]);sg=np.array([w[2] for w in W],float);px=np.array([w[3:5] for w in W]);wt=np.array([w[5] if isinstance(w[5],tuple) else (w[5],)*2 for w in W])
sc=np.array([VIEW[c][0] for c in CAMS])[ci][:,None]
FIX=np.full((len(NM),3),np.nan);FW=np.zeros((len(NM),3))
for n,v,w in (("rimF",(0,1.015,.336),(400,10,300)),("rimR",(2.66,1.010,.350),(400,10,300))):FIX[NM.index(n)]=v;FW[NM.index(n)]=w
for n,x,z in (("wF",-.05,.62),("wR",2.98,.55)):FIX[NM.index(n)]=(x,1.025,z);FW[NM.index(n)]=(30,1000,30)
for n in ("ant1","ant2","nbadge"):FIX[NM.index(n),1]=0;FW[NM.index(n),1]=300
ok=~np.isnan(FIX)
PP=np.zeros((len(CAMS),2));PW=np.array([[1,1] if c=='F17' else [30,30] for c in CAMS])
def unpack(p):
    q=p[:N].reshape(-1,9);PP[:]=q[:,7:9]*100;return np.array([rot(q[i,:3])@R0[i] for i in range(len(CAMS))]),C0+q[:,3:6],f0*np.exp(q[:,6]),p[N:].reshape(-1,3)
def res(p):
    R,C,f,X=unpack(p);Y=X[ni].copy();Y[:,1]*=sg
    v=np.einsum('ijk,ik->ij',R[ci],Y-C[ci]);e=(f[ci][:,None]*v[:,:2]/v[:,2:]+PP[ci]-px)*wt*sc
    return np.concatenate([e.ravel(),(p[N:]-P0)*1.,(p[:N].reshape(-1,9)*np.concatenate([np.array([[.05]*3+([20.]*3 if c=='F17' else [.05]*3)+[.4] for c in CAMS]),PW],1)).ravel(),((X-FIX)*FW)[ok]])
p=np.concatenate([np.zeros(N),P0]);lam=1.;e=res(p);D=8.
cost=lambda e:np.where(abs(e)<D,e*e,2*D*abs(e)-D*D).sum()
for it in range(600):
    J=np.array([(res(p+d)-e)/1e-6 for d in np.eye(len(p))*1e-6]).T;w=np.where(abs(e)>D,np.sqrt(D/np.maximum(abs(e),1e-9)),1);A=J*w[:,None];Q=A.T@A
    q=p+np.linalg.solve(Q+lam*np.diag(np.diag(Q)+1e-9),-A.T@(e*w));e2=res(q)
    if cost(e2)<cost(e):
        dn=cost(e)-cost(e2)<1e-3;p,e,lam=q,e2,max(lam*.4,1e-9)
        if dn:break
    else:
        lam*=4
        if lam>1e10:break
Rm,C,f,X=unpack(p);n=len(W);E2=e[:2*n].reshape(-1,2)
for i,c in enumerate(CAMS):print("CAM",c,C[i].round(2),"f",round(f[i]),"pp",PP[i].round(1),"rms px",np.sqrt((E2[ci==i]**2).mean()).round(1))
print("cost",cost(e).round(),"rms",np.sqrt((E2**2).mean()).round(2),"med",np.median(abs(E2)).round(2))
for w,r in zip(W,E2):
    if max(abs(r))>5:print("OFF",CAMS[w[0]],NM[w[1]],w[2],r.round(1))
for a,b in zip(NM,X):print("PT",a,b.round(3))
json.dump({c:{"R":Rm[i].tolist(),"C":C[i].tolist(),"f":f[i],"H":VIEW[c][3],"pp":PP[i].tolist()} for i,c in enumerate(CAMS)},open("cams.json","w"))
