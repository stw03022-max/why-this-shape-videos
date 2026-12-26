"""원리 장면(3D). python p3d.py 나갈폴더 장면 장번호,장번호.. [표본 수] [크기%]  → 투명 배경 그림 + 자리표(json)
장면 a: 관을 잇고 공기를 넣음 / b: 관이 터져 다 풀림 / c: 거꾸로 / d: 공기통 / e: 터지면 통이 열려 잡음"""
import bpy,math,sys,json,os,random;from mathutils import Vector as V
out,SH,fr=sys.argv[1:4];SPP=int(sys.argv[4]) if len(sys.argv)>4 else 12;PC=int(sys.argv[5]) if len(sys.argv)>5 else 100;os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;FPS=24
A_={"a":17.918,"b":24.404,"c":34.735,"d":40.349,"e":45.446,"h":8.95}[SH]     # 문장이 시작되는 때
ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))));mx=lambda a,b,k:a+(b-a)*k
def mat(n,c,r=.6,m=0,e=0,a=1):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r;b.inputs["Metallic"].default_value=m
    if e: b.inputs["Emission Color"].default_value=(*c,1);b.inputs["Emission Strength"].default_value=e
    return x
def noisy(x,sc_=14,amt=.35,bump=.15):      # 때 낀 얼룩과 거친 결
    t=x.node_tree;b=t.nodes["Principled BSDF"];n=t.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=sc_;n.inputs["Detail"].default_value=6;co=t.nodes.new("ShaderNodeTexCoord");t.links.new(co.outputs["Object"],n.inputs["Vector"])
    c=b.inputs["Base Color"].default_value[:3];r=t.nodes.new("ShaderNodeValToRGB");r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.72;r.color_ramp.elements[0].color=(*[v*(1-amt) for v in c],1);r.color_ramp.elements[1].color=(*[min(1,v*(1+amt)) for v in c],1)
    t.links.new(n.outputs["Fac"],r.inputs["Fac"]);t.links.new(r.outputs["Color"],b.inputs["Base Color"]);u=t.nodes.new("ShaderNodeBump");u.inputs["Strength"].default_value=bump;t.links.new(n.outputs["Fac"],u.inputs["Height"]);t.links.new(u.outputs["Normal"],b.inputs["Normal"]);return x
def glass(n):
    x=bpy.data.materials.new(n);x.use_nodes=True;t=x.node_tree;t.nodes.clear();o=t.nodes.new("ShaderNodeOutputMaterial");m=t.nodes.new("ShaderNodeMixShader");a=t.nodes.new("ShaderNodeBsdfTransparent");g=t.nodes.new("ShaderNodeBsdfGlossy");g.inputs["Roughness"].default_value=.12;f=t.nodes.new("ShaderNodeLayerWeight");f.inputs["Blend"].default_value=.30
    a.inputs["Color"].default_value=(.90,.94,.97,1);t.links.new(f.outputs["Facing"],m.inputs[0]);t.links.new(a.outputs[0],m.inputs[1]);t.links.new(g.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],o.inputs[0]);return x
IR=noisy(mat("iron",(.075,.072,.07),.48,.75),22,.4,.12);RAIL=mat("rail",(.30,.29,.28),.28,.9);RIM=mat("rim",(.42,.41,.40),.25,.95);BRS=noisy(mat("brass",(.52,.34,.11),.32,.9),18,.25,.08);RD=noisy(mat("red",(.36,.055,.03),.55),16,.35,.12);SHOE=noisy(mat("shoe",(.30,.13,.06),.6,.4),20,.4,.2);WD=[noisy(mat(f"w{i}",c,.85),9,.45,.3) for i,c in enumerate(((.20,.088,.047),(.235,.105,.058),(.165,.075,.042)))]
WIM=mat("wim",(.2,.1,.05),.85);_t=WIM.node_tree;_i=_t.nodes.new("ShaderNodeTexImage");_i.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"g/wood_t.png"));_b=_t.nodes["Principled BSDF"];_t.links.new(_i.outputs[0],_b.inputs["Base Color"]);_u=_t.nodes.new("ShaderNodeBump");_u.inputs["Strength"].default_value=.35;_t.links.new(_i.outputs[0],_u.inputs["Height"]);_t.links.new(_u.outputs["Normal"],_b.inputs["Normal"])
SNW=noisy(mat("snow",(.74,.77,.82),.9),3,.10,.5);TIE=noisy(mat("tie",(.085,.06,.045),.9),12,.5,.4);GL=glass("glass");BL=mat("blue",(.0,.13,1.),.3,0,1.35);BL2=mat("blue2",(.45,.80,1.),.3,0,5);OR=mat("or",(1.,.11,.0),.3,0,1.45);OR2=mat("or2",(1.,.72,.30),.3,0,7);HOSE=mat("hose",(.03,.03,.032),.55);HOT=mat("hot",(1.,.25,.03),.4,0,0)
def ob(m,par=None):
    o=bpy.context.object;o.data.materials.clear();o.data.materials.append(m)
    if par: o.parent=par
    return o
def box(c,s,m,bv=.012,par=None,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=ob(m,par);o.scale=s;bpy.context.view_layer.update()
    if rot: o.rotation_euler=rot
    if bv: bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);b=o.modifiers.new("b","BEVEL");b.width=bv;b.segments=2
    return o
def rod(p,q,r,m,par=None,v=28):
    p,q=V(p),V(q);d=q-p;bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d.length,location=(p+q)/2);o=ob(m,par);o.rotation_euler=d.to_track_quat("Z","Y").to_euler();[setattr(f,"use_smooth",len(f.vertices)==4) for f in o.data.polygons];return o
def tor(c,R,r,m,par=None,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=R,minor_radius=r,major_segments=56,minor_segments=14);o=ob(m,par);o.rotation_euler=rot;bpy.ops.object.shade_smooth();return o
def emp(c=(0,0,0)): o=bpy.data.objects.new("e",None);o.location=c;sc.collection.objects.link(o);return o
NEW=SH in "de" or SH=="c";D=4.7;N=4;R=.60;ZP=1.86;Y=-.95;ZC=.66;ZV=1.24
NX={"a":range(-1,5),"b":range(-1,2),"c":range(-1,2),"d":range(0,6),"e":range(-1,2),"h":range(-1,2)}[SH];U={}
class F:      # 채워지는 관: 끝에서부터 길이가 변한다
    def __init__(s,p,q,r,m,g=True):
        s.p,s.q=V(p),V(q);s.o=rod(p,q,r*.80,m);s.L=(s.q-s.p).length;s.g=rod(p,q,r,GL) if g else None
    def set(s,a,b):
        a,b=max(0,min(1,a)),max(0,min(1,b));s.o.hide_render=b-a<.004;s.o.scale=(1,1,max(.001,b-a));s.o.location=s.p+(s.q-s.p)*((a+b)/2)
def unit(k):
    x=k*D;u=dict(x=x);U[k]=u;n=int(D*.9/.235)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,Y+.25,3.45+.25),rotation=(math.pi/2,0,0));o=ob(WIM);o.scale=(D*.9,2.8,1);box((x,Y+.33,3.7),(D*.9,.12,2.8),WD[0])
    box((x,Y+.24,2.36),(D*.9+.04,.10,.16),WD[2]);box((x,.55,2.24),(D*.9,2.6,.20),WD[2]);box((x,Y+.10,2.20),(D*.92,.12,.14),IR)
    u["w"]=[]
    for sx in(-1,1):
        e=emp((x+sx*1.27,Y,R));u["w"].append(e);tor((0,0,0),R-.055,.062,RIM,e);tor((0,-.03,0),R-.125,.03,RD,e);rod((0,-.10,0),(0,.10,0),.115,RD,e);rod((0,-.13,0),(0,-.09,0),.06,BRS,e)
        for i in range(8): a=i*math.pi/4;rod((.1*math.cos(a),0,.1*math.sin(a)),((R-.12)*math.cos(a),0,(R-.12)*math.sin(a)),.030,RD,e,12)
        rod((x+sx*1.27,Y+.1,R),(x+sx*1.27,1.1,R),.06,IR);box((x+sx*1.27,Y+.22,1.42),(.34,.10,1.55),IR)
    F1=lambda *a:F(*a);u["cg"]=rod((x-.33,Y,ZC),(x+.33,Y,ZC),.20,GL)
    u["ends"]=[tor((x+s_*.33,Y,ZC),.20,.028,BRS,None,(0,math.pi/2,0)) for s_ in(-1,1)];box((x,Y+.26,ZC),(.5,.22,.12),IR);box((x,Y+.36,1.4),(.12,.08,1.6),IR)
    u["cb"]=F((x-.31,Y,ZC),(x+.31,Y,ZC),.19,BL,False);u["co"]=F((x-.31,Y,ZC),(x+.31,Y,ZC),.19,OR,False)
    u["pis"]=[];u["shoe"]=[]
    for s_ in(-1,1):
        e=emp((x,0,0));u["pis"].append((s_,e));rod((s_*.05,Y,ZC),(s_*.10,Y,ZC),.165,RIM,e);rod((s_*.10,Y,ZC),(s_*.44,Y,ZC),.035,RIM,e)
        b=[]
        for j in range(-3,4):      # 바퀴 곡면을 따라 굽은 쇠토막
            a=j*.14;c=V((s_*(1.27-(R+.075)*math.cos(a)),Y,R+(R+.075)*math.sin(a)));o=box(c,(.115,.17,.098),SHOE,.008,e);o.rotation_euler=(0,s_*a,0);b.append(o)
        box((s_*.465,Y,ZC),(.07,.13,.22),IR,.01,e)
        u["shoe"]+=b
    ln=[(x-D/2+.42,Y,ZP),(x+D/2-.42,Y,ZP)];u["pipe"]=F(*ln,.088,BL);[tor((p[0],Y,ZP),.088,.026,BRS,None,(0,math.pi/2,0)) for p in ln]
    for q in(-1.35,1.35): box((x+q,Y+.13,ZP+.12),(.05,.26,.30),IR)
    if not NEW: u["dn"]=F((x,Y,ZP-.08),(x,Y,ZC+.19),.055,BL);tor((x,Y,ZP),.10,.03,BRS,None,(0,math.pi/2,0))
    else:
        u["d1"]=F((x,Y,ZP-.08),(x,Y,ZV+.13),.055,BL);u["d2"]=F((x,Y,ZV-.13),(x,Y,ZC+.19),.055,OR);box((x,Y,ZV),(.26,.24,.26),BRS,.03);u["sl"]=box((x,Y-.135,ZV),(.09,.03,.09),IR,.01)
        t=emp((x,0,0));u["tank"]=t;rod((-1.02,Y,ZV+.05),(-.40,Y,ZV+.05),.225,GL,t);[bpy.context.object.scale for _ in()]
        for q in(-1.02,-.40): tor((q,Y,ZV+.05),.215,.032,BRS,t,(0,math.pi/2,0));rod((q-.012,Y,ZV+.05),(q+.012,Y,ZV+.05),.215,IR,t)
        for q in(-.84,-.58): tor((q,Y,ZV+.05),.228,.014,BRS,t,(0,math.pi/2,0))
        rod((-.38,Y,ZV),(-.12,Y,ZV),.05,BRS,t);u["tk"]=rod((x-1.0,Y,ZV+.05),(x-.42,Y,ZV+.05),.19,OR)
    # 칸 사이 고무관
    e=[];X=x+D/2
    for h in(0,1):
        cu=bpy.data.curves.new("h","CURVE");cu.dimensions="3D";cu.bevel_depth=.075;cu.bevel_resolution=5;sp=cu.splines.new("BEZIER");sp.bezier_points.add(1);o=bpy.data.objects.new("h",cu);cu.materials.append(HOSE);sc.collection.objects.link(o);e.append(o)
    u["hose"]=e;u["cp"]=box((X,Y,ZP-.30),(.13,.17,.17),BRS,.02);rod((x+D*.45,.2,1.95),(X,.2,1.95),.07,IR);rod((X,.2,1.95),(x+D*.55,.2,1.95),.07,IR);box((X,.2,1.95),(.3,.22,.24),IR)
def hose(u,g):    # g: 0 이어짐, 1 끊겨 늘어짐
    X=u["x"]+D/2
    for h,o in enumerate(u["hose"]):
        s_=(-1,1)[h];p,q=o.data.splines[0].bezier_points;w=.06*math.sin(g*20)*(1-g);p.co=(X+s_*.42,Y,ZP);q.co=(X+s_*(.0+.20*g),Y-.05*g,ZP-.30-.22*g+w)
        for b,l,r in((p,(-s_*-.1,0,0),(-s_*.20,0,-.02)),(q,(s_*(.16-.10*g),0,.02+.14*g),(0,0,-.1))): b.handle_left_type=b.handle_right_type="FREE";b.handle_left=b.co+V(l);b.handle_right=b.co+V(r)
        q.handle_left=q.co+V((s_*(.17-.12*g),0,.02+.14*g));p.handle_right=p.co+V((-s_*.20,0,-.03));p.handle_left=p.co;q.handle_right=q.co
    u["cp"].hide_render=g>.02
for k in NX: unit(k)
if SH=="h":      # 손 브레이크: 세로 쇠막대에 감긴 사슬이 쇠토막을 당긴다
    for k,u in U.items():
        for o in [u["pipe"].o,u["pipe"].g,u["dn"].o,u["dn"].g,u["cg"],u["cb"].o,u["co"].o,u["cp"]]+u["hose"]+u["ends"]: o.location.z-=90
    for o in list(bpy.data.objects):
        if o.type=="MESH" and o.name.startswith("Torus") and o.parent is None: o.location.z-=90
    for sg,e in U[0]["pis"]:
        for o in e.children:
            if o not in U[0]["shoe"]: o.location.z-=90
    for sg,e in U[-1]["pis"]+U[1]["pis"]:
        for o in e.children: o.location.z-=90
    HX=2.12;PR=emp();RT=emp((HX,Y-.20,0));rod((.62,Y-.20,R),(HX-.42,Y-.20,R),.030,IR,PR);box((.60,Y-.10,R),(.09,.22,.16),IR,.01,PR);rod((0,0,.35),(0,0,2.35),.045,IR,RT);box((HX,Y-.02,.95),(.16,.30,.08),IR);box((HX,Y-.02,1.75),(.16,.30,.08),IR)
    CH=[tor((HX-.42+i*.066,Y-.20,R),.040,.013,IR,PR,(0,0,0) if i%2 else (math.pi/2,0,0)) for i in range(6)]
    for o in CH: o.scale=(1.35,.8,1)
    for i in range(5): tor((0,0,R-.09+i*.045),.062,.020,IR,RT,(0,0,0))
g=box((0,20,-.20),(160,60,.1),SNW,0);[box((0,y,.0-.055),(160,.07,.11),RAIL,.01) for y in(Y,.9)];ties=[box((i*.62,0,-.15),(.24,2.9,.10),TIE,.02) for i in range(-30,60)];lum=[]
rg=random.Random(3)
for i in range(70): bpy.ops.mesh.primitive_ico_sphere_add(radius=rg.uniform(.05,.16),subdivisions=2,location=(rg.uniform(-18,30),rg.choice((rg.uniform(-3.4,-1.6),rg.uniform(1.8,7))),-.15));o=ob(SNW);o.scale.z=.5;bpy.ops.object.shade_smooth();lum.append((o,o.location.x))
blob=[(lambda o:o)(bpy.data.objects.new("b",None)) for _ in()]
for i in range(26): bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,segments=12,ring_count=8);o=ob(BL2);o.scale.x=2.2;blob.append(o)
c=bpy.data.cameras.new("c");cam=bpy.data.objects.new("c",c);sc.collection.objects.link(cam);sc.camera=cam;c.sensor_fit="VERTICAL";c.sensor_height=36
wo=bpy.data.worlds.new("w");sc.world=wo;wo.use_nodes=True;wo.node_tree.nodes["Background"].inputs[0].default_value=(.60,.67,.76,1);wo.node_tree.nodes["Background"].inputs[1].default_value=.75
for ty,en,rot,col in(("SUN",2.4,(48,0,-34),(1,.93,.84)),("SUN",.8,(70,0,50),(.75,.86,1))): s=bpy.data.lights.new("s",ty);s.energy=en;s.angle=.25;s.color=col;so=bpy.data.objects.new("s",s);so.rotation_euler=[math.radians(v) for v in rot];sc.collection.objects.link(so)
# ---------- 때맞춤. q = 문장 시작부터 지난 초
def st(q):
    """돌려줌: 관 채움(k→a,b), 통 채움 파랑/주황, 조임 s, 달린 거리, 터짐(어느 틈, 얼마나), 카메라"""
    Z=dict(pipe={},cb={},co={},s={},tank={},d1={},d2={},burst=None,g=0,slide=0,flow=1)
    if SH=="h":
        w=ss(q,.05,.80)
        for k in NX: Z["pipe"][k]=(0,0);Z["cb"][k]=0;Z["s"][k]=w if k==0 else 0;Z["d1"][k]=(0,0)
        Z["turn"]=w;Z["dist"]=dist(q,1.35,1.0,3.2);z=ss(q,0,1.2);Z["cam"]=(V((1.25,mx(-4.5,-4.0,z),1.25)),V((1.42,0,.92)),29)
    elif SH=="a":
        fx=mx(-7.5,22,ss(q,1.80,3.25));sq=ss(q,3.30,3.75);sn=ss(q,5.05,5.40);grow=mx(-1.2,4.6,ss(q,.55,1.60))
        for k in NX: b=(fx-(k*D-D/2))/D;Z["pipe"][k]=(0,b);cl=min(1,max(0,b-.6))*.10+.9*ss(q,4.55+.02*k,5.10+.02*k);Z["cb"][k]=max(.10*min(1,max(0,b)),cl);Z["s"][k]=ss(q,4.60,5.15);Z["d1"][k]=(0,min(1,max(0,(b-.5)*4)))
        Z["grow"]=grow;Z["dist"]=dist(q,5.0,.8);k=ss(q,2.0,4.3);kk=ss(q,0,2.1)
        p=V((mx(-1.0,3.0,kk),mx(-6.3,-6.0,kk),1.6));t=V((mx(-.1,5.0,kk),0,1.45));Z["cam"]=(p.lerp(V((-4.5,-6.5,2.5)),k),t.lerp(V((3.0,-.2,1.55)),k),mx(28,35,k))
    elif SH=="b":
        B=.80;g_=ss(q,B,B+.16);lk=ss(q,1.35,2.5)
        for k in NX: Z["pipe"][k]=(lk,1) if k>0 else (0,1-lk);Z["cb"][k]=1-ss(q,1.9,2.8);Z["s"][k]=1-ss(q,2.25,2.9);Z["d1"][k]=(0,1-ss(q,1.7,2.4))
        Z["burst"]=(0,g_,q-B);Z["dist"]=max(0,q-2.4)**2*1.6 if q<3.6 else 1.2**2*1.6+(q-3.6)*3.84;k=ss(q,1.35,2.2)
        Z["cam"]=(V((2.30-.10*q,-4.7,1.75)).lerp(V((.35,-5.9,1.5)),k),V((2.35,0,1.62)).lerp(V((.05,0,1.30)),k),mx(38,27,k))
    elif SH=="c":     # 공기가 있으면 달리고(파랑 가득) → 빠지면 선다
        dr=ss(q,3.30,4.05);cl=ss(q,3.95,4.45);ch=1
        for k in NX: Z["pipe"][k]=(dr,1);Z["d1"][k]=(dr,1);Z["cb"][k]=0;Z["co"][k]=cl;Z["d2"][k]=(0,cl);Z["s"][k]=cl;Z["tank"][k]=0
        Z["slide"]=ss(q,3.75,4.0);Z["dist"]=dist(q,4.4,.7);k=ss(q,0,5.2);Z["dim"]=1;Z["cam"]=(V((mx(-1.9,.45,k),mx(-6.5,-5.7,k),mx(2.0,1.55,k))),V((mx(-.1,.0,k),0,mx(1.45,1.27,k))),mx(27,30,k))
    elif SH=="d":
        for k in NX: Z["pipe"][k]=(0,0);Z["d1"][k]=(0,0);Z["co"][k]=1;Z["cb"][k]=0;Z["d2"][k]=(0,1);Z["s"][k]=1;Z["tank"][k]=ss(q,2.95+.30*k,3.22+.30*k)
        Z["slide"]=1;Z["dist"]=0;k=ss(q,2.05,2.95);z=ss(q,0,2.1);Z["cam"]=(V((mx(-.15,.10,z),mx(-3.9,-3.2,z),1.05)).lerp(V((-5.4+.15*ss(q,2.95,5),-4.1,1.95)),k),V((.02,0,mx(.95,.90,z))).lerp(V((3.6,-.55,1.22)),k),mx(36,34+2*ss(q,3,5),k))
    else:
        B=.62;g_=ss(q,B,B+.14);dr=ss(q,.75,1.25);cl=ss(q,1.45,2.35)
        for k in NX: Z["pipe"][k]=(0,1-dr) if k<=0 else (dr,1);Z["d1"][k]=(0,1-dr);Z["cb"][k]=0;Z["d2"][k]=(0,ss(q,1.30,1.60));Z["co"][k]=cl;Z["s"][k]=ss(q,1.55,2.45);Z["tank"][k]=1-.45*cl
        Z["slide"]=ss(q,1.05,1.35);Z["burst"]=(0,g_,q-B);Z["dist"]=dist(q,2.75,1.1);k=ss(q,.80,1.45);Z["cam"]=(V((2.1,-4.5,1.72)).lerp(V((.40-.10*(q-1.4),mx(-5.6,-4.9,ss(q,1.4,3.6)),1.45)),k),V((1.95,0,1.60)).lerp(V((.0,0,1.20)),k),mx(38,27+4*ss(q,1.2,3.4),k))
    return Z
def dist(q,stop,br,v=4.2):      # stop 초에 멈춘다. br 초 동안 느려짐
    if q<stop-br: return v*q
    r=min(q,stop)-(stop-br);return v*(stop-br)+v*r-v*r*r/(2*br)
def P2(p):
    from bpy_extras.object_utils import world_to_camera_view as f;w=f(sc,cam,V(p));return [round(w.x*1080,1),round((1-w.y)*1920,1),round(1080/w.z*c.lens/36*1.7778,1) if w.z>0 else 0]
sc.render.engine="CYCLES";sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=10;sc.cycles.glossy_bounces=2;sc.cycles.diffuse_bounces=2;sc.cycles.caustics_reflective=sc.cycles.caustics_refractive=False;sc.render.use_persistent_data=True;sc.render.threads_mode="FIXED";sc.render.threads=4
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1080,1920,PC;sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA";sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
n0,n1=(fr.split("-")+[None])[:2] if "-" in fr else (None,None);FR=range(int(n0),int(n1)) if n1 else [int(v) for v in fr.split(",")]
import time
print('준비',round(time.process_time()),flush=True)
for f in FR:
    T0=time.time()
    if os.path.exists(f"{out}/{f:04d}.png"): continue
    q=f/FPS-A_;Z=st(q);dd=Z["dist"];bi=0
    [setattr(o,"hide_render",True) for o in blob]
    for i,o in enumerate(ties): o.location.x=(i-30)*.62-(dd%.62)
    for o,x0 in lum: o.location.x=(x0-dd+18)%48-18
    for k,u in U.items():
        s_=Z["s"][k];a,b=Z["pipe"][k];u["pipe"].set(a,b)
        for e in u["w"]: e.rotation_euler=(0,dd/R+k*.7,0)
        for sg,e in u["pis"]: e.location.x=u["x"]+sg*.135*s_
        for h,F_ in((Z["cb"].get(k,0),u["cb"]),(Z["co"].get(k,0),u["co"])): w=.16+.36*s_ if h>.01 else 0;F_.set(.5-w*min(1,h*3)/2*1.55,.5+w*min(1,h*3)/2*1.55)
        if NEW:
            u["d1"].set(1-(Z["d1"][k][1]-Z["d1"][k][0]) if 0 else 0,Z["d1"][k][1]-Z["d1"][k][0]);u["d2"].set(*Z["d2"][k]);tk=Z["tank"][k];v=min(1,tk*1.6) if SH=="d" else 1;u["tank"].scale=(v,)*3 if v>.01 else (.001,)*3;u["tank"].location=(u["x"],Y*(1-v),ZV*(1-v))
            u["tk"].hide_render=tk<.35;[setattr(o,"hide_render",tk<.02) for o in u["tank"].children];r=.45+.55*tk;u["tk"].scale=(r,r,1);u["sl"].location.z=ZV+.05-.10*Z["slide"]
        else: u["dn"].set(*Z["d1"][k])
        if "grow" in Z:      # 관이 뒤로 이어져 나감
            on=Z["grow"]>k-.5;[setattr(o,"hide_render",not on) for o in [u["pipe"].g]+u["hose"]+[u["cp"]]]
        if SH=="h": PR.location.x=.135*Z["turn"];RT.rotation_euler.z=-Z["turn"]*4.4
        bu=Z["burst"];hose(u,bu[1] if bu and bu[0]==k else 0)
        if "grow" in Z and Z["grow"]<=k-.5: u["cp"].hide_render=True
        for i in range(4):       # 흐르는 알갱이
            if bi<len(blob) and b-a>.15:
                w=((i/4+q*.9*(1 if SH=="a" else (1 if k<=0 else -1)))%1);o=blob[bi];bi+=1
                if a+.04<w<b-.04: o.hide_render=False;o.location=u["pipe"].p+(u["pipe"].q-u["pipe"].p)*w+V((0,-.03,0))
    p,t,l=Z["cam"];sh=(.006 if dd and Z["s"][list(NX)[0]]<.98 else 0);cam.location=p+V((0,0,sh*math.sin(q*61)));cam.rotation_euler=(t-p).to_track_quat("-Z","Y").to_euler();c.lens=l
    bpy.context.view_layer.update();J=dict(s=Z["s"][0],wheel=[P2((k*D+sg*1.27-sg*R*.98,Y-.1,R)) for k in NX for sg in(-1,1)],hoz=P2((p.x,4000,p.z))[1],gnd=P2((0,30,-.15))[1],tank=[P2((k*D-.71,Y-.2,ZV+.05)) for k in NX],tv=[Z["tank"].get(k,0) for k in NX],dist=dd)
    if Z["burst"]: J["burst"]=P2((D/2,Y-.1,ZP-.35))+[Z["burst"][2]]
    json.dump(J,open(f"{out}/{f:04d}.json","w"));sc.render.filepath=f"{out}/{f:04d}.png";bpy.ops.render.render(write_still=True);print('장',f,round(time.time()-T0,1),flush=True)
