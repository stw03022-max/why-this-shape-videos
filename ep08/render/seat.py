"""관중석에서 본 골대 뒤. python seat.py x 폴더 장|a-b [표본] [크기%]"""
import sys;S_,OUTD,FR=sys.argv[1:4];SPP=int(sys.argv[4]) if len(sys.argv)>4 else 12;PC=int(sys.argv[5]) if len(sys.argv)>5 else 75
sys.argv=["hoop.py","lib","x","1080","1920"];exec(open("hoop.py").read());FPS=24;ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
def emp(p): o=bpy.data.objects.new("e",None);o.location=p;sc.collection.objects.link(o);return o
def new(f): a=set(bpy.data.objects);f();return [o for o in bpy.data.objects if o not in a]
def par(objs,e):
    for o in objs: o.location=V(o.location)-V(e.location);o.parent=e
rim()
for z in(BB,BB+1.07): box((0,BY+.015,z),(1.87,.055,.045),STL,.004)
for x in(-.915,.915): box((x,BY+.015,BB+.535),(.045,.055,1.07),STL,.004)
for s in(-1,1): rod((s*.62,BY+.06,BB+.95),(s*.10,BY+.34,BB+.10),.030,STL);rod((s*.62,BY+.06,BB+.12),(s*.10,BY+.34,BB-.10),.030,STL)
box((0,BY+.42,1.45),(.26,.22,3.0),PAD,.04)
ln=mat("line",(.9,.9,.88),.6)
for s in(-1,1): box((s*.29,BY+.0,RZ+.245),(.05,.004,.50),ln)
for z in(0.,.45): box((0,BY+.0,RZ+.02+z),(.53,.004,.05),ln)
def wood():
    x=bpy.data.materials.new("wd");x.use_nodes=True;t=x.node_tree;b=t.nodes["Principled BSDF"];b.inputs["Roughness"].default_value=.42;N=t.nodes.new;L=t.links.new;tc=N("ShaderNodeTexCoord");mp=N("ShaderNodeMapping");mp.inputs["Scale"].default_value=(1.1,1,17);L(tc.outputs["Object"],mp.inputs[0]);n=N("ShaderNodeTexNoise");n.inputs["Scale"].default_value=2.4;n.inputs["Detail"].default_value=9;n.inputs["Distortion"].default_value=.7;L(mp.outputs[0],n.inputs["Vector"]);r=N("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.36;e[0].color=(.16,.062,.018,1);e[1].position=.66;e[1].color=(.52,.27,.10,1);L(n.outputs["Fac"],r.inputs[0]);oi=N("ShaderNodeObjectInfo");hs=N("ShaderNodeHueSaturation");mr=N("ShaderNodeMapRange");mr.inputs["To Min"].default_value=.72;mr.inputs["To Max"].default_value=1.15;L(oi.outputs["Random"],mr.inputs["Value"]);L(mr.outputs["Result"],hs.inputs["Value"]);L(r.outputs[0],hs.inputs["Color"]);L(hs.outputs[0],b.inputs["Base Color"]);bu=N("ShaderNodeBump");bu.inputs["Strength"].default_value=.18;L(n.outputs["Fac"],bu.inputs["Height"]);L(bu.outputs[0],b.inputs["Normal"]);return x
WD=wood();WE=emp((0,BY+.03,BB+.535))
def pan():
    for i in range(6): box((0,BY+.035,BB+.02+.0875+i*.1755),(1.80,.035,.172),WD,.006)
    for s in(-1,1): box((s*.5,BY+.065,BB+.535),(.09,.03,1.0),WD,.006)
par(new(pan),WE)
# 앞줄 관중은 합칠 때 그림으로 넣는다
HD=[]
sc.world.node_tree.nodes["Background"].inputs[1].default_value=.45
for p_,e_,s_,col in(((-2.5,3.6,6),130,1.2,(1,.93,.84)),((3,-2,6),260,1.6,(.95,.96,1)),((0,-3,2.2),60,1.5,(1,.86,.66))):
    l=bpy.data.lights.new("a","AREA");l.energy=e_;l.size=s_;l.color=col;o=bpy.data.objects.new("a",l);sc.collection.objects.link(o);o.location=p_;o.rotation_euler=(V((0,1.,3.1))-V(p_)).to_track_quat("-Z","Y").to_euler()
T1=1.42;c.lens=34
def setup(n):
    t=n/FPS;u=min(1,max(0,(t-1.05)/(T1-1.05)))**2;q=max(0,t-T1);WE.location=(0,BY+.03+.10*(1-u),BB+.535+1.9*(1-u)+.035*abs(math.sin(q*17))*math.exp(-q*9));lf=min(1,max(0,(t-6.02)/.46));lf=lf*lf*(1.6-.6*lf);WE.location=(0,WE.location.y+.06*min(1,lf*8),WE.location.z+1.95*lf);[setattr(o,'hide_render',t<1.03 or t>6.49) for o in WE.children]
    k=ss(t,1.8,4.4);p=V((.0,3.75,3.62)).lerp(V((0,4.30,3.78)),k);l=V((0,.2,3.30)).lerp(V((0,.2,3.16)),k);s=math.exp(-q*8)*(q>0);p=p+V((0,0,.02*s*math.cos(q*80)))
    for i,(e,b) in enumerate(HD):
        a=ss(t,2.0+.12*i,2.6+.12*i);w_=math.sin((t-2.0)*2.6+i*1.9);tilt=a*(.26*w_);e.rotation_euler=(.05*math.sin(t*2+i),tilt,0);e.location=b+V((a*.10*w_,0,.012*math.sin(t*3.1+i*2)+a*.05*max(0,math.sin((t-2.4)*2.2+i))))
    co.location=p;co.rotation_euler=(l-p).to_track_quat("-Z","Y").to_euler()
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.2;sc.cycles.samples=SPP;sc.render.resolution_percentage=PC;sc.cycles.max_bounces=3;sc.cycles.caustics_reflective=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.05;sc.render.use_persistent_data=True
os.makedirs(OUTD,exist_ok=True)
for n in([int(x) for x in FR.split(",")] if "," in FR or "-" not in FR else range(*[int(x) for x in FR.split("-")])):
    f_=os.path.abspath(f"{OUTD}/{n:04d}.png")
    if os.path.exists(f_): continue
    setup(n);sc.render.filepath=f_;bpy.ops.render.render(write_still=True);print("장",n,flush=True)
