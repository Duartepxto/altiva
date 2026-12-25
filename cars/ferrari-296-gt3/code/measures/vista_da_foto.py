"""blender -b x.blend -P peek.py -- outdir key,key|name:x,y,z:tx,ty,tz:lens ...   Renders over the solved photo cameras or a free camera."""
import bpy,sys,json,math,os
from mathutils import Matrix,Vector
a=sys.argv[sys.argv.index("--")+1:];out=os.path.abspath(a[0]);os.makedirs(out,exist_ok=True)
W=os.path.dirname(os.path.abspath(__file__));K=json.load(open(W+"/cams.json"))
sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.samples=int(os.environ.get("SPP",24));sc.cycles.use_denoising=True
p=bpy.context.preferences.addons["cycles"].preferences;p.compute_device_type="OPTIX";p.get_devices()
for d in p.devices:d.use=d.type=="OPTIX"
sc.cycles.device="GPU";sc.cycles.max_bounces=10;sc.cycles.transparent_max_bounces=16;sc.render.film_transparent=True
sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
for o in list(sc.objects):
    if o.type in("LIGHT","CAMERA"):bpy.data.objects.remove(o)
w=bpy.data.worlds.new("w");w.use_nodes=True;sc.world=w
t=w.node_tree;tc=t.nodes.new("ShaderNodeTexCoord");s=t.nodes.new("ShaderNodeSeparateXYZ");r=t.nodes.new("ShaderNodeValToRGB");t.links.new(tc.outputs["Generated"],s.inputs[0]);t.links.new(s.outputs[2],r.inputs[0]);t.links.new(r.outputs[0],t.nodes["Background"].inputs[0])
e=r.color_ramp;e.elements[0].position=0;e.elements[0].color=(.05,.05,.055,1);e.elements[1].position=1;e.elements[1].color=(.55,.57,.6,1);x=e.elements.new(.02);x.color=(.35,.36,.38,1)
def area(loc,to,size,power):
    l=bpy.data.lights.new("a","AREA");l.shape="RECTANGLE";l.size,l.size_y=size;l.energy=power;o=bpy.data.objects.new("a",l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
area((1.2,0,5),(1.2,0,0),(6,1.0),420);area((1.2,6,2.6),(1.2,0,.6),(7,.8),420);area((1.2,-6,2.6),(1.2,0,.6),(7,.8),420);area((-6,2,2.5),(0,0,.5),(3,.8),260);area((9,-2,2.5),(2.6,0,.5),(3,.8),260)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c"));sc.collection.objects.link(c);sc.camera=c;c.data.sensor_width=36;c.data.clip_start=.02
for v in a[1:]:
    q=v.split(":")
    if len(q)==1:
        k=K[v];R=k["R"];c.matrix_world=Matrix.Translation(k["C"])@Matrix([[R[0][i],-R[1][i],-R[2][i]] for i in range(3)]).to_4x4()
        c.data.lens=k["f"]*.036;c.data.shift_x=-k["pp"][0]/1000;c.data.shift_y=k["pp"][1]/1000;sc.render.resolution_x=1280;sc.render.resolution_y=round(1.28*k["H"]);n=v;sc.render.film_transparent=True
    else:
        n=q[0];l=[float(z) for z in q[1].split(",")];t2=[float(z) for z in q[2].split(",")];c.location=l;c.rotation_euler=(Vector(t2)-Vector(l)).to_track_quat("-Z","Y").to_euler();c.data.lens=float(q[3]);c.data.shift_x=c.data.shift_y=0;sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.film_transparent=False
    sc.render.filepath=out+"/"+n+".png";bpy.ops.render.render(write_still=True)
