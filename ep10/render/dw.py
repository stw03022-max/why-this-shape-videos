"""다른 조끼 장면 다시: 인형 색(hw_) + 높이(hz_, 16비트) . python dw.py 첫 끝 걸음 배율"""
import sys;A=sys.argv[1:];sys.argv=["x"]
from doll import *
import doll as D
def ss7():
    D.sun(3.4,38,-28);D.fill(.5);D.body(1);D.shell("yel");D.pad(1,"yel");D.pad(-1,"yel");D.strap(1.10,.205,.205)
W7=((.42,1.),(1.72,1.),(2.9,.8))
def fr(u):
    s=ss(u,.35,1.05);b=math.sin(2*math.pi*(u-.25)/1.3)
    D.head(-14-34*s-9*s*b);D.pose(5*math.sin(u*2.4),-3*s+2.5*b*s,-.02+.03*math.sin(2*math.pi*(u+.1)/1.3),yaw=48-5*u);D.camera((-.20,-2.75+.10*u,2.75-.08*u),(-.13,-.10,0),64)
a,b,st=map(int,A[:3]);k=float(A[3]);D.reset();sc=D.sc;ss7();r=sc.render;r.resolution_x,r.resolution_y=1080,1920;r.resolution_percentage=int(100*k);r.threads_mode="FIXED";r.threads=1
m=bpy.data.materials.new("z");m.use_nodes=True;N=m.node_tree;N.nodes.clear();g=N.nodes.new("ShaderNodeNewGeometry");x=N.nodes.new("ShaderNodeSeparateXYZ");mr=N.nodes.new("ShaderNodeMapRange");mr.inputs[1].default_value=-.5;mr.inputs[2].default_value=.5;e=N.nodes.new("ShaderNodeEmission");o=N.nodes.new("ShaderNodeOutputMaterial");N.links.new(g.outputs["Position"],x.inputs[0]);N.links.new(x.outputs["Z"],mr.inputs[0]);N.links.new(mr.outputs[0],e.inputs["Color"]);N.links.new(e.outputs[0],o.inputs["Surface"])
out=os.environ.get("DD","d")
vl=sc.view_layers[0]
for i in range(a,min(b,82),st):
    fr(i/24);bpy.context.view_layer.update();q={}
    for kk,c in KEY.items(): v=wc(sc,sc.camera,(D.hd.matrix_world@(V(c)-V((0,0,1.46)))) if kk in("face","head") else D.root.matrix_world@(V(c)-V((0,0,1.15))));q[kk]=(round(v.x*1080,1),round((1-v.y)*1920,1))
    json.dump(q,open(f"{out}/hw_{i:04d}.json","w"))
    if os.path.exists(f"{out}/hz_{i:04d}.png"): continue
    xs,ys=[],[]
    for ob in sc.objects:
        if ob.type=="MESH":
            for c in ob.bound_box: v=wc(sc,sc.camera,ob.matrix_world@V(c));xs.append(v.x);ys.append(v.y)
    r.use_border=True;r.use_crop_to_border=False;r.border_min_x,r.border_max_x=max(0,min(xs)-.02),min(1,max(xs)+.02);r.border_min_y,r.border_max_y=max(0,min(ys)-.015),min(1,max(ys)+.015)
    vl.material_override=None;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.cycles.samples=14;sc.cycles.use_denoising=True;r.image_settings.color_mode="RGBA";r.image_settings.color_depth="8";r.filepath=f"{out}/hw_{i:04d}.png";bpy.ops.render.render(write_still=True)
    vl.material_override=m;sc.view_settings.look="None";sc.view_settings.view_transform="Raw";sc.cycles.samples=2;sc.cycles.use_denoising=False;r.image_settings.color_depth="16";r.filepath=f"{out}/hz_{i:04d}.png";bpy.ops.render.render(write_still=True);print(i,flush=True)
