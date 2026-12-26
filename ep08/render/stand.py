"""골대 전체(옆에서). 0-: 주저앉음 / 9: 받침 보강.  python stand.py 8|9 폴더 장|a-b [표본] [크기%]"""
import sys;S_,OUTD,FR=sys.argv[1:4];SPP=int(sys.argv[4]) if len(sys.argv)>4 else 12;PC=int(sys.argv[5]) if len(sys.argv)>5 else 75
sys.argv=["hoop.py","lib","x","1080","1920"];exec(open("hoop.py").read())
import random;FPS=24;ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
from bpy_extras.object_utils import world_to_camera_view as wc
def emp(p): o=bpy.data.objects.new("e",None);o.location=p;sc.collection.objects.link(o);return o
def par(objs,e):
    for o in objs: o.location=V(o.location)-V(e.location);o.parent=e
def new(f):
    a=set(bpy.data.objects);f();return [o for o in bpy.data.objects if o not in a]
RD=mat("red",(.62,.03,.02),.4,.4);HOT=mat("hot",(1.,.16,.03),.4,0,5);CH=mat("chrome",(.62,.64,.67),.22,.95);YL=mat("yl",(.90,.52,.03),.4,.3)
P0=V((0,3.62,3.32));PIV=emp(P0)
def upper():
    rim()
    for z in(BB,BB+1.07): box((0,BY+.015,z),(1.87,.055,.045),STL,.004)
    for x in(-.915,.915): box((x,BY+.015,BB+.535),(.045,.055,1.07),STL,.004)
    box((0,BY+.03,BB-.035),(1.87,.09,.055),PAD,.02)
    for x in(-.62,.62): rod((x,BY+.05,BB+.10),(x*.25,1.3,BB+.35),.035,STL);rod((x,BY+.05,BB+.95),(x*.25,1.3,BB+.55),.035,STL)
    box((0,2.38,BB+.42),(.30,2.4,.32),PAD,.04)
    w=mat("line",(.9,.9,.88),.6);z0=RZ+.02
    for s in(-1,1): box((s*.29,BY+.005,z0+.225),(.05,.004,.50),w)
    for z in(0.,.45): box((0,BY+.005,z0+z),(.53,.004,.05),w)
    g=bpy.data.materials.new("gl");g.use_nodes=True;t=g.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;o=N("ShaderNodeOutputMaterial");tr=N("ShaderNodeBsdfTransparent");tr.inputs[0].default_value=(.90,.96,.96,1);gs=N("ShaderNodeBsdfGlossy");gs.inputs["Roughness"].default_value=.08;m=N("ShaderNodeMixShader");m.inputs[0].default_value=.10;L(tr.outputs[0],m.inputs[1]);L(gs.outputs[0],m.inputs[2]);L(m.outputs[0],o.inputs[0]);p=box((0,BY+.015,BB+.535),(1.8,.010,1.03),g)
par(new(upper),PIV)
bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.13,depth=.46,location=P0,rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(CH);smooth(bpy.context.object)
F0=V((0,5.0,.45));d=F0-P0;box((P0+F0)/2,(.34,.40,d.length),PAD,.04,d.to_track_quat('Z','Y').to_euler())
box((0,4.95,.36),(1.3,1.9,.62),PAD,.07);box((0,4.95,.06),(1.1,1.7,.10),STL,.02)
# 비스듬히 받치는 쇠: 가운데에서 부러진다
A0,A1=V((0,4.42,1.55)),V((0,2.05,3.14));MID=A0.lerp(A1,.46);dr=(A1-A0).normalized()
LOW=emp(A0);UP=emp(A1)
for s in(-1,1):
    par(new(lambda:rod(A0+V((s*.12,0,0)),MID-dr*.012+V((s*.12,0,0)),.050,RD)),LOW);par(new(lambda:rod(A1+V((s*.12,0,0)),MID+dr*.012+V((s*.12,0,0)),.050,RD)),UP)
def ends():
    rng=random.Random(3);o=[]
    for s in(-1,1):
        for sg,e in((-1,LOW),(1,UP)):
            def f():
                for i in range(7): a=i/7*6.283;q=dr.to_track_quat('Z','Y')@V((.034*math.cos(a),.034*math.sin(a),0));l=rng.uniform(.03,.085);c0=MID+V((s*.12,0,0))+q;bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=.019,radius2=.002,depth=l,location=c0-dr*sg*l*.5);bpy.context.object.rotation_euler=(-dr*sg).to_track_quat('Z','Y').to_euler();bpy.context.object.data.materials.append(HOT)
            n=new(f);par(n,e);o+=n
    return o
END=ends()
for p in(A0,A1): bpy.ops.mesh.primitive_cylinder_add(vertices=30,radius=.075,depth=.36,location=p,rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(CH);smooth(bpy.context.object);(par([bpy.context.object],PIV) if p is A1 else None)
bpy.context.view_layer.update()
_m=UP.matrix_world.copy();UP.location=UP.location-PIV.location;UP.parent=PIV
# 바닥
def floor():
    x=bpy.data.materials.new("fl");x.use_nodes=True;t=x.node_tree;b=t.nodes["Principled BSDF"];b.inputs["Roughness"].default_value=.22;N=t.nodes.new;L=t.links.new;tc=N("ShaderNodeTexCoord");mp=N("ShaderNodeMapping");mp.inputs["Scale"].default_value=(1,1,1);L(tc.outputs["Object"],mp.inputs[0]);br=N("ShaderNodeTexBrick");br.inputs["Scale"].default_value=1;br.inputs["Brick Width"].default_value=1.3;br.inputs["Row Height"].default_value=.075;br.inputs["Mortar Size"].default_value=.0025;br.inputs["Color1"].default_value=(.50,.27,.105,1);br.inputs["Color2"].default_value=(.40,.205,.075,1);br.inputs["Mortar"].default_value=(.13,.06,.02,1);L(mp.outputs[0],br.inputs["Vector"]);L(br.outputs["Color"],b.inputs["Base Color"]);bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0),rotation=(0,0,math.pi/2));bpy.context.object.data.materials.append(x)
    w=mat("ln",(.85,.85,.82),.35);r=mat("pt",(.045,.075,.20),.3)
    def pl(x0,x1,y0,y1,m,z): bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(y0+y1)/2,z));q=bpy.context.object;q.scale=(x1-x0,y1-y0,1);q.data.materials.append(m)
    pl(-2.44,2.44,-4.2,1.6,r,.002);pl(-9,9,1.575,1.625,w,.004)
    for s in(-1,1): pl(s*2.44-.025,s*2.44+.025,-4.2,1.6,w,.004)
    pl(-2.44,2.44,-4.225,-4.175,w,.004)
floor()
# 먼지
def dustmat():
    x=bpy.data.materials.new("d");x.use_nodes=True;t=x.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new;o=N("ShaderNodeOutputMaterial");e=N("ShaderNodeEmission");e.inputs[0].default_value=(.75,.72,.68,1);e.inputs[1].default_value=.8;tr=N("ShaderNodeBsdfTransparent");m=N("ShaderNodeMixShader");tc=N("ShaderNodeTexCoord");g=N("ShaderNodeTexGradient");g.gradient_type="SPHERICAL";L(tc.outputs["Object"],g.inputs[0]);mu=N("ShaderNodeMath");mu.operation="MULTIPLY";v=N("ShaderNodeObjectInfo");L(g.outputs["Fac"],mu.inputs[0]);L(v.outputs["Alpha"],mu.inputs[1]);L(mu.outputs[0],m.inputs[0]);L(tr.outputs[0],m.inputs[1]);L(e.outputs[0],m.inputs[2]);L(m.outputs[0],o.inputs[0]);return x
DM=dustmat();RR_=random.Random(8);DU=[]
for i in range(26): bpy.ops.mesh.primitive_plane_add(size=2);q=bpy.context.object;q.data.materials.append(DM);q.visible_shadow=False;DU.append((q,RR_.uniform(-1.2,1.2),RR_.uniform(-.7,.7),RR_.uniform(.5,1.),RR_.uniform(.7,1.3)))
SPK=mat("spk",(1.,.55,.15),.4,0,14);SP=[(ball((0,0,-9),.011,SPK),V((RR_.gauss(0,1.3),RR_.gauss(0,1.3),RR_.uniform(-.3,2.4)))) for _ in range(44)]
# 보강(9번): 굵은 노란 받침과 볼트
NEW=[]
if S_=="9":
    [setattr(o,'hide_render',True) for e in(LOW,UP) for o in e.children]
    for o in END: o.hide_render=True
    for s in(-1,1):
        def f():
            a,b=A0+V((s*.13,-.02,0)),A1+V((s*.13,0,0));q=(b-a).to_track_quat('Z','Y').to_euler();box((a+b)/2,(.13,.17,(b-a).length+.10),YL,.02,q)
            for p in(a,b): bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.055,depth=.05,location=p+V((s*.09,0,0)),rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(CH)
        e=emp((0,0,0));par(new(f),e);NEW.append((e,s))
    def f2(): box((0,3.90,2.72),(.44,.16,1.15),YL,.02,((F0-P0).to_track_quat('Z','Y').to_euler()))
    e=emp((0,0,0));par(new(f2),e);NEW.append((e,0))
w=sc.world.node_tree.nodes["Background"];w.inputs[1].default_value=.42
for p_,e_,s_,col in(((-5,-2,6.5),520,1.4,(1,.93,.82)),((4,7,6.),420,1.2,(.75,.86,1)),((-3.5,5.5,2.8),130,.8,(1,.9,.78))):
    l=bpy.data.lights.new("a","AREA");l.energy=e_;l.size=s_;l.color=col;o=bpy.data.objects.new("a",l);sc.collection.objects.link(o);o.visible_glossy=False;o.location=p_;o.rotation_euler=(V((0,2.6,2.))-V(p_)).to_track_quat("-Z","Y").to_euler()
THM=.99;TH_=.95          # 바닥에 닿을 때의 꺾임, 닿는 때(초)
def setup(n):
    t=n/FPS
    if S_=="8":
        a=THM*min(1,((t+.12)/(TH_+.12)))**2.2;q=max(0,t-TH_)
        if q>0: a=THM-.06*abs(math.sin(q*9))*math.exp(-q*5)
        LOW.rotation_euler=(.80*ss(t,.0,.6)+.04*math.exp(-max(0,t-.6)*4)*math.sin(t*14),0,0);UP.rotation_euler=(.62*ss(t,.05,.75)+.10*math.exp(-q*3)*math.sin(q*9),0,0)
        k1=ss(t,1.75,3.0);p=V((-5.6,-3.7,1.75)).lerp(V((-3.5,.75,1.62)),k1);l=V((.05,2.2,1.75)).lerp(V((0,3.02,1.66)),k1);c.lens=27+11*k1
        s=math.exp(-q*6)*(q>0);p=p+V((0,.02*s*math.sin(q*60),.05*s*math.cos(q*75)))
        for o,x,y,r,sp in DU:
            if q<=0: o.hide_render=True;continue
            o.hide_render=False;u=1-math.exp(-q*2.2*sp);o.location=(x*(1+.9*u),.95+y*(1+1.2*u)-.4*u,.10+.35*u*r);o.scale=(r*(.25+.75*u),)*3;o.color=(1,1,1,.34*math.exp(-q*1.5)*min(1,q*12));o.rotation_euler=(p-o.location).to_track_quat('Z','Y').to_euler()
        for o,v in SP: g=t+.02;o.location=MID+v*g+V((0,0,-4.9*g*g));o.scale=(max(.01,1-g*1.5),)*3
        hot=max(0,2.2-t*1.2)+3.6*ss(t,2.6,3.1)*(.75+.25*math.sin(t*7));HOT.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=.35+.45*hot
    else:
        a=0;k1=ss(t,0,2.4);p=V((-3.9,-.5,1.55)).lerp(V((-3.5,.15,1.75)),k1);l=V((0,3.05,2.25));c.lens=33
        [setattr(o,'hide_render',True) for o,*_ in DU]
        for i,(e,s) in enumerate(NEW):
            T0=.30+.28*i;u=ss(t,T0,T0+.30);e.location=((s or -.0)*1.6*(1-u)-(0 if s else 0),0,(0 if s else 1.6*(1-u)));[setattr(o,'hide_render',u<=0) for o in e.children]
            kk=math.exp(-max(0,t-T0-.30)*14)*(t>T0+.30);p=p+V((0,0,.012*kk*math.cos(t*90)))
    PIV.rotation_euler=(a,0,0);co.location=p;co.rotation_euler=(l-p).to_track_quat("-Z","Y").to_euler();bpy.context.view_layer.update()
    import json;r=lambda v:(lambda q:(round(q.x*1080,1),round((1-q.y)*1920,1)))(wc(sc,co,V(v)));json.dump(dict(hz=r(p+V((0,1,0))*0+(V((l.x-p.x,l.y-p.y,0))).normalized()*50),brk=r(LOW.matrix_world@(V(MID)-A0)),board=r(PIV.matrix_world@(V((0,BY,BB+.5))-P0))),open(f"{OUTD}/{n:04d}.json","w"))
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.25;sc.cycles.samples=SPP;sc.render.resolution_percentage=PC;sc.cycles.transparent_max_bounces=30;sc.cycles.max_bounces=4;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.05;sc.render.use_persistent_data=True
os.makedirs(OUTD,exist_ok=True)
for n in([int(x) for x in FR.split(",")] if "," in FR or "-" not in FR else range(*[int(x) for x in FR.split("-")])):
    f_=os.path.abspath(f"{OUTD}/{n:04d}.png")
    if os.path.exists(f_): continue
    setup(n);sc.render.filepath=f_;bpy.ops.render.render(write_still=True);print("장",n,flush=True)
