"""농기계에서 스프링을 떼는 장면. python farm3.py x 폴더 장|a-b [표본] [크기%]"""
import sys;S_,OUTD,FR=sys.argv[1:4];SPP=int(sys.argv[4]) if len(sys.argv)>4 else 12;PC=int(sys.argv[5]) if len(sys.argv)>5 else 75
sys.argv=["hoop.py","lib","x","1080","1920"];exec(open("hoop.py").read());FPS=24;ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
def rust(n_,c0,c1,r0=.5,m=.6,sc_=9):
    x=bpy.data.materials.new(n_);x.use_nodes=True;t=x.node_tree;b=t.nodes["Principled BSDF"];b.inputs["Roughness"].default_value=r0;b.inputs["Metallic"].default_value=m;N=t.nodes.new;L=t.links.new;tc=N("ShaderNodeTexCoord");n=N("ShaderNodeTexNoise");n.inputs["Scale"].default_value=sc_;n.inputs["Detail"].default_value=9;L(tc.outputs["Object"],n.inputs["Vector"]);r=N("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.46;e[0].color=(*c0,1);e[1].position=.60;e[1].color=(*c1,1);L(n.outputs["Fac"],r.inputs[0]);L(r.outputs[0],b.inputs["Base Color"]);bu=N("ShaderNodeBump");bu.inputs["Strength"].default_value=.25;L(n.outputs["Fac"],bu.inputs["Height"]);L(bu.outputs[0],b.inputs["Normal"]);return x
RDM=rust("rd",(.42,.035,.02),(.20,.075,.035));ST2=rust("st2",(.22,.21,.20),(.15,.075,.04),.4,.9);BLT=mat("blt",(.6,.6,.6),.3,1.);SPR=mat("spr",(.80,.62,.10),.25,.85);SOIL=rust("soil",(.055,.030,.016),(.11,.062,.034),1.,0,5)
def coil(m,x,z0,z1,y=0,r=.052,w=.0125,k=7):
    cu=bpy.data.curves.new("s","CURVE");cu.dimensions="3D";cu.bevel_depth=w;cu.bevel_resolution=6;sp=cu.splines.new("POLY");n=260;sp.points.add(n-1)
    for i in range(n): u=i/(n-1);a=u*2*math.pi*k;h=min(1,max(0,(u*k-.4)/(k-.8)));sp.points[i].co=(r*math.cos(a),r*math.sin(a),(z1-z0)*(h-.5),1)
    o=bpy.data.objects.new("s",cu);cu.materials.append(m);sc.collection.objects.link(o);o.location=(x,y,(z0+z1)/2);return o
def curve(P,w,m):
    cu=bpy.data.curves.new("c","CURVE");cu.dimensions="3D";cu.bevel_depth=w;cu.bevel_resolution=5;sp=cu.splines.new("BEZIER");sp.bezier_points.add(len(P)-1)
    for b,p in zip(sp.bezier_points,P): b.co=p;b.handle_left_type=b.handle_right_type="AUTO"
    o=bpy.data.objects.new("c",cu);cu.materials.append(m);sc.collection.objects.link(o);o.scale=(1,1,1);return o
box((0,0,1.0),(4.2,.10,.10),RDM,.010);box((0,.95,1.03),(4.2,.10,.10),RDM,.010)
for x in(-1.5,-.25,1.2): box((x,.48,1.07),(.09,1.05,.05),RDM,.008)
SPS=[]
for i,x in enumerate((-.86,-.02,.82)):
    box((x,-.03,1.0),(.13,.20,.15),ST2,.010);box((x,-.16,.93),(.10,.16,.03),ST2,.005)
    for s in(-1,1): bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.018,depth=.04,location=(x+s*.045,-.135,1.05),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(BLT)
    curve([V((x,-.06,.96)),V((x,.22,.86)),V((x,.38,.55)),V((x,.20,.24)),V((x,-.12,.06))],.030,ST2)
    o=box((x,-.16,.05),(.20,.16,.018),ST2,.006,(.45,0,0))
    rod((x,-.20,1.20),(x,-.20,.88),.014,BLT);box((x,-.20,1.215),(.10,.10,.018),ST2,.004);SPS.append(coil(SPR if i==1 else ST2,x,.955,1.20,-.20))
import random;R=random.Random(4)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=220,y_subdivisions=220,size=9,location=(0,2.2,0));g=bpy.context.object;g.data.materials.append(SOIL);smooth(g)
from mathutils import noise
for v_ in g.data.vertices: q=v_.co;q.z=.07*math.sin(q.x*7.3)+.10*noise.noise(q*1.7)+.05*noise.noise(q*6)+.025*noise.noise(q*15)-.05
sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.55,.45,.36,1);sc.world.node_tree.nodes["Background"].inputs[1].default_value=.40
for p_,e_,s_,col in(((3.2,4.5,2.6),420,.7,(1,.66,.33)),((-3,-2.5,3.2),150,1.6,(1,.88,.74)),((.4,-2.4,1.6),30,.6,(1,.95,.88))):
    l=bpy.data.lights.new("a","AREA");l.energy=e_;l.size=s_;l.color=col;o=bpy.data.objects.new("a",l);sc.collection.objects.link(o);o.location=p_;o.rotation_euler=(V((0,0,.9))-V(p_)).to_track_quat("-Z","Y").to_euler()
c.lens=40;B0=V(SPS[1].location)
def setup(n):
    t=n/FPS;k=ss(t,0,1.35);p=V((-.95,-2.35,1.55)).lerp(V((-.62,-1.75,1.42)),k);l=V((0,0,.92)).lerp(V((0,-.12,1.03)),k)
    a=ss(t,.32,.58);u=max(0,t-.58);SPS[1].location=B0+V((0,-.03*a,.30*a+1.6*u*u+.25*u))+V((-.25,-.85,0))*(u*.9);SPS[1].rotation_euler=(1.6*u,-2.4*u,0);SPS[1].scale=(1,1,1+.22*a-.16*math.exp(-u*9)*math.sin(u*30)*(u>0))
    s=SPR.node_tree.nodes["Principled BSDF"];s.inputs["Emission Color"].default_value=(1,.55,.05,1);s.inputs["Emission Strength"].default_value=.10+.35*ss(t,.05,.3)
    co.location=p;co.rotation_euler=(l-p).to_track_quat("-Z","Y").to_euler()
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.1;sc.cycles.samples=SPP;sc.render.resolution_percentage=PC;sc.cycles.max_bounces=3;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.05;sc.render.use_persistent_data=True
os.makedirs(OUTD,exist_ok=True)
for n in([int(x) for x in FR.split(",")] if "," in FR or "-" not in FR else range(*[int(x) for x in FR.split("-")])):
    f_=os.path.abspath(f"{OUTD}/{n:04d}.png")
    if os.path.exists(f_): continue
    setup(n);sc.render.filepath=f_;bpy.ops.render.render(write_still=True);print("장",n,flush=True)
