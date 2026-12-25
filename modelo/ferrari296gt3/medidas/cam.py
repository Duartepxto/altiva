"""Projection, triangulation and rays. Everything in thousandths of the photo width; x from the front axle."""
import json,numpy as np
K=json.load(open("cams.json"))
def proj(c,p):
    k=K[c];q=(np.asarray(p,float)-k["C"])@np.array(k["R"]).T
    return np.stack([500+k["pp"][0]+k["f"]*q[...,0]/q[...,2],k["H"]/2+k["pp"][1]+k["f"]*q[...,1]/q[...,2]],-1)
def ray(c,x,y):
    k=K[c];d=np.array(k["R"]).T@np.array([x-500-k["pp"][0],y-k["H"]/2-k["pp"][1],k["f"]]);return np.array(k["C"]),d/np.linalg.norm(d)
def tri(*o):
    """o: (view, x, y[, side]) ; side -1 mirrors the ray to the right side"""
    M=np.zeros((3,3));b=np.zeros(3);rs=[]
    for c,x,y,*s in o:
        C,d=ray(c,x,y)
        if s and s[0]<0:C=C*[1,-1,1];d=d*[1,-1,1]
        k=np.eye(3)-np.outer(d,d);M+=k;b+=k@C;rs.append((C,k))
    p=np.linalg.solve(M,b);return p,[round(float(np.linalg.norm(k@(p-C)))*1000) for C,k in rs]
def on(c,x,y,ax,v):
    C,d=ray(c,x,y);i="xyz".index(ax);return C+d*(v-C[i])/d[i]
