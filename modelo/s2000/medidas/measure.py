"""m.py cams 'name|crop|x,y x,y|y=-.8'  or  'name|crop,x,y crop,x,y' (triangulate) ; output x from the nose"""
import json,os,sys,numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D=json.load(open(os.path.join(HERE,"cams.json")));W,H=D["size"];SH=.801
C=D["crops"]
C["E"]=["E",0,0,1,1064,798];C["e8"]=["E",0,76.5/798,1,1064,798];C["G"]=["G",0,80/798,1,1064,798]
C["TL"]=["T",0,350/2400,.5,1280,960];C["TR"]=["T",.5,350/2400,.5,1280,960];C["SR"]=["S",.5,600/2400,.5,1280,960];C["SL"]=["S",0,600/2400,.5,1280,960]
for _k in "STFBCDEG":C[_k.lower()]=[_k,0,0,1,1280,960]
q=1600/2660
C["FL"]=["F",0,750/1995,q,1280,960];C["BL"]=["B",0,350/1995,q,1280,960]
def ray(crop,x,y):
    cam,x0,y0,w,cw,ch=C[crop];k=D["cameras"][cam]
    d=np.array(k["R"]).T@np.array([W*(x0+x/cw*w)-W/2,H*(y0+y/ch*w)-H/2,k["f"]]);return np.array(k["C"]),d/np.linalg.norm(d)
def main(args):
    for g in args:
        p=g.split("|")
        if len(p)==2:
            M,b,rs=np.zeros((3,3)),np.zeros(3),[]
            for t in p[1].split():
                c,x,y,*m=t.split(",");o,d=ray(c,float(x),float(y))
                if m:o,d=o*[1,-1,1],d*[1,-1,1]   # mirrored mark
                k=np.eye(3)-np.outer(d,d);M+=k;b+=k@o;rs.append((o,k))
            v=np.linalg.solve(M,b);print("TRI",p[0],"(%.3f, %.3f, %.3f)"%(v[0]+SH,v[1],v[2]),"miss mm",[round(float(np.linalg.norm(k@(v-o)))*1000) for o,k in rs])
        else:
            i,v="xyz".index(p[3][0]),float(p[3][2:]);v-=SH*(i==0);out=[]
            for t in p[2].split():
                x,y=map(float,t.split(","));o,d=ray(p[1],x,y);h=o+d*(v-o[i])/d[i];out.append("(%.3f, %.3f, %.3f)"%(h[0]+SH,h[1],h[2]))
            print("AT",p[0],*out)
if __name__=="__main__":main(sys.argv[1:])
