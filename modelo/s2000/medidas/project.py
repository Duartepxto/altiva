"""Projects points of the model (x from the nose) into a solved photograph."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json,numpy as np
D=json.load(open(os.path.join(HERE,"cams.json")));SH=.801
def proj(v,p):
    k=D["cameras"][v];p=np.asarray(p,float)-[SH,0,0]
    q=(p-np.array(k["C"]))@np.array(k["R"]).T
    return np.stack([640+k["f"]*q[...,0]/q[...,2],480+k["f"]*q[...,1]/q[...,2]],-1)
