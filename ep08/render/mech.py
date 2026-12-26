"""원리 장면(옆에서 자른 그림). python mech.py 장면(2|6|8) 나갈폴더 장|a-b [표본] [크기%]
2: 림이 유리에 바로 박힘 / 6: 스프링 림 / 8: 유리 구멍을 지나 뒤쪽 쇠에 바로 붙임"""
import sys;S_,OUTD,FR=sys.argv[1:4];SPP=int(sys.argv[4]) if len(sys.argv)>4 else 12;PC=int(sys.argv[5]) if len(sys.argv)>5 else 75
sys.argv=["hoop.py","lib","x","1080","1920"];exec(open("hoop.py").read())
import random;DROP=os.environ.get('DROP')=='1';SWAP=os.environ.get('SWAP')=='1';FPS=24;ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))));mx=lambda a,b,k:a+(b-a)*k
def noisy(x,sc_=40,amt=.3,bump=.10):
    t=x.node_tree;b=t.nodes["Principled BSDF"];n=t.nodes.new("ShaderNodeTexNoise");n.inputs["Scale"].default_value=sc_;n.inputs["Detail"].default_value=6;co_=t.nodes.new("ShaderNodeTexCoord");t.links.new(co_.outputs["Object"],n.inputs["Vector"])
    k=b.inputs["Base Color"].default_value[:3];r=t.nodes.new("ShaderNodeValToRGB");r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.70;r.color_ramp.elements[0].color=(*[v*(1-amt) for v in k],1);r.color_ramp.elements[1].color=(*[min(1,v*(1+amt)) for v in k],1)
    t.links.new(n.outputs["Fac"],r.inputs["Fac"]);t.links.new(r.outputs["Color"],b.inputs["Base Color"]);u=t.nodes.new("ShaderNodeBump");u.inputs["Strength"].default_value=bump;t.links.new(n.outputs["Fac"],u.inputs["Height"]);t.links.new(u.outputs["Normal"],b.inputs["Normal"]);return x
RIMM=noisy(mat("rimm",(.78,.14,.025),.34,.25),30,.22);STE=noisy(mat("ste",(.50,.52,.55),.30,.9),35,.18);DK=noisy(mat("dk",(.05,.06,.075),.45,.5),30,.3);SPR=mat("spr",(.80,.62,.10),.25,.85);BLT=mat("blt",(.72,.73,.75),.22,1.);NV=noisy(mat("nv",(.045,.075,.19),.45,.2),25,.25)
HOT=mat("hot",(1.,.10,.02),.4,0,9);BEAD=mat("bead",(1.,.30,.05),.4,0,16);ARW=mat("arw",(1.,.03,.02),.45,0,.75)
def emp(p=(0,0,0),par=None): o=bpy.data.objects.new("e",None);o.location=p;sc.collection.objects.link(o);o.parent=par;return o
def pt(o,par): o.parent=par;o.location=V(o.location)-V(par.location);return o
def gbox(c,s,m,bv=.004): return box(c,s,m,bv)
X0=.055;GT=.050;GY=.40      # 자른 자리, 유리 두께(크게 그림), 유리 가운데 y
def glassmat(cs):
    x=bpy.data.materials.new("g");x.use_nodes=True;t=x.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
    o=N("ShaderNodeOutputMaterial");tr=N("ShaderNodeBsdfTransparent");tr.inputs[0].default_value=(.955,.99,.985,1);gs=N("ShaderNodeBsdfGlossy");gs.inputs["Roughness"].default_value=.05;fr=N("ShaderNodeFresnel");fr.inputs[0].default_value=1.5;m1=N("ShaderNodeMixShader");_g=N("ShaderNodeNewGeometry");_m=N("ShaderNodeMath");_m.operation="MULTIPLY_ADD";_m.inputs[1].default_value=-1;_m.inputs[2].default_value=1;L(_g.outputs["Backfacing"],_m.inputs[0]);_n=N("ShaderNodeMath");_n.operation="MULTIPLY";L(_m.outputs[0],_n.inputs[0]);L(fr.outputs[0],_n.inputs[1]);L(_n.outputs[0],m1.inputs[0]);L(tr.outputs[0],m1.inputs[1]);L(gs.outputs[0],m1.inputs[2])
    g=N("ShaderNodeNewGeometry");ds=[]
    for c_ in cs:
        d=N("ShaderNodeVectorMath");d.operation="DISTANCE";d.inputs[1].default_value=c_;L(g.outputs["Position"],d.inputs[0]);ds.append(d.outputs["Value"])
    a=ds[0]
    for b in ds[1:]: q=N("ShaderNodeMath");q.operation="MINIMUM";L(a,q.inputs[0]);L(b,q.inputs[1]);a=q.outputs[0]
    R=N("ShaderNodeValue");R.name="R";R.outputs[0].default_value=0
    dv=N("ShaderNodeMath");dv.operation="DIVIDE";L(a,dv.inputs[0]);L(R.outputs[0],dv.inputs[1]);ra=N("ShaderNodeValToRGB");e=ra.color_ramp.elements;e[0].position=0;e[0].color=(1,1,1,1);e[1].position=1;e[1].color=(0,0,0,1);L(dv.outputs[0],ra.inputs[0])
    si=N("ShaderNodeMath");si.operation="SINE";mu=N("ShaderNodeMath");mu.operation="MULTIPLY";mu.inputs[1].default_value=150;L(a,mu.inputs[0]);L(mu.outputs[0],si.inputs[0]);ad=N("ShaderNodeMath");ad.operation="MULTIPLY_ADD";ad.inputs[1].default_value=.22;ad.inputs[2].default_value=.62;L(si.outputs[0],ad.inputs[0]);st=N("ShaderNodeMath");st.operation="MULTIPLY";L(ra.outputs[0],st.inputs[0]);L(ad.outputs[0],st.inputs[1])
    em=N("ShaderNodeEmission");em.inputs[0].default_value=(1,.06,.02,1);em.inputs[1].default_value=2.2;m2=N("ShaderNodeMixShader");L(st.outputs[0],m2.inputs[0]);L(m1.outputs[0],m2.inputs[1]);L(em.outputs[0],m2.inputs[2])
    vo=N("ShaderNodeTexVoronoi");vo.feature="DISTANCE_TO_EDGE";vo.inputs["Scale"].default_value=34;L(g.outputs["Position"],vo.inputs["Vector"]);lt=N("ShaderNodeMath");lt.operation="LESS_THAN";lt.inputs[1].default_value=.055;L(vo.outputs["Distance"],lt.inputs[0]);C=N("ShaderNodeValue");C.name="C";C.outputs[0].default_value=0;l2=N("ShaderNodeMath");l2.operation="LESS_THAN";L(a,l2.inputs[0]);L(C.outputs[0],l2.inputs[1]);cr=N("ShaderNodeMath");cr.operation="MULTIPLY";L(lt.outputs[0],cr.inputs[0]);L(l2.outputs[0],cr.inputs[1]);wh=N("ShaderNodeEmission");wh.inputs[0].default_value=(.95,1,1,1);wh.inputs[1].default_value=1.6;m3=N("ShaderNodeMixShader");L(cr.outputs[0],m3.inputs[0]);L(m2.outputs[0],m3.inputs[1]);L(wh.outputs[0],m3.inputs[2]);L(m3.outputs[0],o.inputs[0]);return x
BZ=(3.085,2.965) if S_!="6" else (3.13,2.86)
HB=[(X0-.012,GY,z) for z in BZ]
G=glassmat(HB if S_!="8" else [(X0,GY,9)]);EDGE=mat("edge",(.16,.44,.40),.3,0,.18)
if S_!="8":
    gbox((X0-.5,GY,3.0),(1.,GT,2.2),G,0)
else:
    for z,h in((3.56,.9),(2.40,.9)): gbox((X0-.5,GY,z),(1.,GT,h),G,0)      # 가운데 구멍(3.11~2.85)
    gbox((X0-.62,GY,2.98),(.76,GT,.26),G,0)
for z,h in(((3.0,2.2),) if S_!="8" else((3.56,.9),(2.40,.9))): gbox((X0+.002,GY,z),(.004,GT,h),EDGE,0)
def bolt(y0,y1,z,par=None,x=X0-.012,m=BLT):      # 단단한 볼트: 머리, 몸, 너트
    o=[rod((x,y0,z),(x,y1,z),.010,m)]
    for y,r in((y0-.004,.021),(y1+.004,.021)): bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=r,depth=.018,location=(x,y,z),rotation=(math.pi/2,0,0));q=bpy.context.object;q.data.materials.append(m);o.append(q)
    if par: [pt(q,par) for q in o]
    return o
ROOT=emp((0,.30 if S_=="6" else GY-GT/2-.02,RZ))
def ring(par):
    bpy.ops.mesh.primitive_torus_add(location=(0,0,RZ),major_radius=RR,minor_radius=.0125,major_segments=96,minor_segments=16);o=bpy.context.object;o.data.materials.append(RIMM);smooth(o);pt(o,par)
    for s in(-1,1): pt(rod((s*.05,ye,RZ-.004),(s*.13,.185,RZ-.004),.0125,RIMM),par);pt(rod((s*.045,ye,RZ-.075),(s*.09,.205,RZ-.012),.009,RIMM),par)
    n=12
    for i in range(n):
        for s in(-1,1):
            P=[]
            for j in range(5): a=2*math.pi*(i+s*j*.5)/n;r=RR*(1-.16*j/4*(1.6-.4*j/4)*1.2);P.append(V((r*math.cos(a),r*math.sin(a),RZ-.014-.10*j)))
            for p,q in zip(P,P[1:]): pt(rod(p,q,.0045,NET),par)
SPC=None
if S_=="2":
    ye=GY-GT/2-.02;ring(ROOT);pt(box((0,ye+.006,RZ-.025),(.17,.024,.21),RIMM,.006),ROOT)
    for z in BZ: bolt(GY-GT/2-.034,GY+GT/2+.012,z)
    box((0,GY+GT/2+.006,RZ-.025),(.15,.012,.20),STE,.003)
elif S_=="6":
    _b4=set(sc.collection.all_objects);ye=.30;ring(ROOT);pt(box((0,.235,RZ-.012),(.15,.13,.022),RIMM,.005),ROOT);box((0,GY-GT/2-.012,2.995),(.18,.024,.38),STE,.006)
    for s in(-1,1): box((s*.082,.325,RZ-.005),(.014,.07,.075),STE,.004)
    rod((-.10,.30,RZ),(.10,.30,RZ),.013,BLT)
    box((0,.265,2.862),(.13,.20,.018),STE,.004);box((0,.33,2.835),(.03,.09,.06),STE,.003)
    for z in BZ: bolt(GY-GT/2-.030,GY+GT/2+.012,z)
    rod((0,.215,2.87),(0,.215,2.92),.012,BLT)
    PLATE=[(o,o.location.y) for o in sc.collection.all_objects if o not in _b4 and o is not ROOT and o.parent is None]
    cu=bpy.data.curves.new("s","CURVE");cu.dimensions="3D";cu.bevel_depth=.0105;cu.bevel_resolution=6;sp=cu.splines.new("POLY");NS=220;sp.points.add(NS-1);SPC=bpy.data.objects.new("s",cu);cu.materials.append(SPR);sc.collection.objects.link(SPC)
else:
    ye=GY-GT/2-.02
    CAR=ROOT;ring(ROOT);pt(box((0,ye+.05,RZ-.05),(.17,.13,.20),RIMM,.006),ROOT);pt(box((0,ye+.105,RZ-.05),(.17,.02,.20),RIMM,.004),ROOT)
    box((-.0,GY+.27,2.98),(.26,.34,.36),NV,.012);box((0,GY+.095,2.98),(.30,.022,.42),STE,.005)
    for s,z in((1,3.075),(1,2.915)): bolt(ye+.09,GY+.14,z,ROOT,x=.06)
    box((0,1.6,2.98),(.22,2.4,.30),NV,.012)
def spring(top):
    b=2.872;r=.046
    for i in range(NS): u=i/(NS-1);a=u*2*math.pi*5.5;SPC.data.splines[0].points[i].co=(r*math.cos(a),.215+r*math.sin(a),b+(top-b)*min(1,max(0,(u*5.5-.3)/4.9)),1)
# 빨간 화살표(당기는 힘)
AR=emp((0,-RR-.01,RZ-.10));_s=rod((0,-RR-.01,RZ-.05),(0,-RR-.01,RZ-.26),.020,ARW);pt(_s,AR);bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.052,radius2=0,depth=.10,location=(0,-RR-.01,RZ-.31),rotation=(math.pi,0,0));_c=bpy.context.object;_c.data.materials.append(ARW);pt(_c,AR)
# 힘이 흐르는 구슬
NB=16;BD=[ball((0,0,-9),.0095,BEAD) for _ in range(NB)]
def along(P,u):
    L=[(P[i+1]-P[i]).length for i in range(len(P)-1)];d=u*sum(L)
    for i,l in enumerate(L):
        if d<=l: return P[i].lerp(P[i+1],d/l)
        d-=l
    return P[-1]
def beads(P,t,on,sp=.55):
    for i,b in enumerate(BD):
        u=(i/NB+t*sp)%1;b.location=along(P[i%len(P)],u) if on>.02 else (0,0,-9);k=on*(.6+.6*math.sin(math.pi*u));b.scale=(k,k,k)
CA={"2":((1.75,-.95,3.42),(1.40,-.76,3.36),(0,.08,2.99),(0,.13,3.0)),"6":((1.55,-.80,3.36),(1.30,-.66,3.26),(0,.12,2.96),(0,.14,2.95)),"8":((1.95,-.72,3.48),(1.80,-.66,3.42),(0,.16,2.97),(0,.18,2.96))}[S_]
c.lens=44;LEN={"2":4.75,"6":6.5,"8":4.5}[S_]
for p_,e_,s_,col in(((2.6,-1.6,4.4),46,.8,(1,.95,.88)),((1.2,-2.2,2.2),16,.7,(.8,.9,1)),((-1.2,2.4,4.0),60,1.,(1,.9,.8)),((2.5,1.6,3.0),22,.6,(1,1,1))):
    l=bpy.data.lights.new("a","AREA");l.energy=e_;l.size=s_;l.color=col;o=bpy.data.objects.new("a",l);sc.collection.objects.link(o);o.location=p_;o.rotation_euler=(V((0,.2,3.))-V(p_)).to_track_quat("-Z","Y").to_euler()
gn=G.node_tree.nodes;HX=X0-.012
def hang(a): m=ROOT.matrix_world;return m@V((0,-ROOT.location.y-RR,0))
def setup(n):
    t=n/FPS;k=ss(t,0,LEN);p=V(CA[0]).lerp(V(CA[1]),k);l=V(CA[2]).lerp(V(CA[3]),k);on=0;g=0;cr=0;th=0
    if S_=="2":
        on=ss(t,2.25,2.6);th=.018*on+.006*on*math.sin(t*9);g=.44*ss(t,2.9,4.2);cr=.30*ss(t,4.05,4.6);AR.scale=(on,)*3 if on>.01 else (1e-4,)*3
        y0=ROOT.location.y;P=[[V((s*RR*.0+s*.02,-RR,RZ+.0)),V((s*.17,-.12,RZ)),V((s*.13,.17,RZ)),V((HX if s>0 else -.05,y0-.01,RZ-.0)),V((HX if s>0 else -.05,GY,z)),V((HX-.03 if s>0 else -.12,GY,z+dz))] for s,z,dz in((1,BZ[0],.40),(-1,BZ[0],.34),(1,BZ[1],-.40),(-1,BZ[1],-.34))]
    elif S_=="6":
        if t<2.45: th=.50*ss(t,.15,1.25)
        elif t<4.0: q=t-2.45;th=.50*math.exp(-q*4.2)*math.cos(q*17)
        else: th=.46*ss(t,4.05,5.0)
        th=max(th,-.05);on=ss(t,.10,.5)*(1-ss(t,2.36,2.44)) if t<3 else ss(t,4.0,4.4);AR.scale=(on,)*3 if on>.01 else (1e-4,)*3
        c_=max(0,th)/.5;SPR.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1,.28,.02,1);SPR.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=1.5*c_*(1. if t>4 else .5)
        dn=.085*math.sin(max(-.05,th));spring(RZ-.024-dn-.004);P=None
    else:
        s_=1-ss(t,.35,1.55);ROOT.location.y=GY-GT/2-.02-.42*s_;on=ss(t,2.5,2.9);th=.012*on*(1+.4*math.sin(t*9));AR.scale=(on,)*3 if on>.01 else (1e-4,)*3
        P=[[V((s*.02,-RR,RZ)),V((s*.17,-.12,RZ)),V((s*.13,.17,RZ)),V((s*.06,.36,RZ-.03)),V((s*.09,.50,z)),V((s*.135,.62,z)),V((s*.135,1.2,z+.02))] for s,z in((1,3.09),(1,2.98),(1,2.88),(1,3.03))]
        kk=math.exp(-max(0,t-1.55)*12)*(t>1.55);p=p+V((0,0,.012*kk*math.cos(t*90)))
    if DROP:       # 떼어 온 스프링이 림 밑에 끼워진다
        u=ss(t,.0,.42);w_=max(0,t-.42);th=.05*math.exp(-w_*7)*math.sin(w_*34)*(w_>0);AR.scale=(1e-4,)*3;on=0;P=None;spring(RZ-.024-.085*math.sin(th)-.004);SPC.location=(.75*(1-u),-.9*(1-u),.32*(1-u));SPR.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1,.55,.05,1);SPR.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=.45*math.exp(-w_*2);p=V((1.75,-.92,3.42)).lerp(V(CA[0]),ss(t,0,1.35));l=V(CA[2])
    if SWAP:
        TS=float(os.environ.get('TS','2.0'));s_=1-ss(t,.0,.62);sl=-.75*s_
        for o,y in PLATE: o.location.y=y+sl
        ROOT.location.y=.30+sl;u=ss(t,TS,TS+.42);w_=max(0,t-TS-.42);h_=max(0,t-.62)
        th=(.16*ss(t,.62,.95)+.03*math.exp(-h_*6)*math.sin(h_*24))*(1-ss(t,TS+.30,TS+.46))+.05*math.exp(-w_*7)*math.sin(w_*34)*(w_>0)
        AR.scale=(1e-4,)*3;on=0;P=None;spring(RZ-.024-.085*math.sin(max(th,-.05))-.004 if u>=1 else RZ-.028);SPC.location=(.75*(1-u),-.9*(1-u),.32*(1-u)) if t>TS else (0,0,-9)
        SPR.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value=(1,.55,.05,1);SPR.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=.45*math.exp(-w_*2)
        k=ss(t,0,3.62);p=V((1.95,-1.02,3.48)).lerp(V(CA[0]),k);l=V((0,.02,2.99)).lerp(V(CA[2]),k)
    ROOT.rotation_euler=(th,0,0);bpy.context.view_layer.update()
    if S_=="6":
        m=ROOT.matrix_world;q=lambda x,y,z=0:m@V((x,y-.30,z));P=[[q(s*.02,-RR),q(s*.17,-.12),q(s*.13,.17),q(s*.04,.215,-.02),V((s*.045,.215,2.96)),V((s*.045,.215,2.89))] for s in(1,-1,1,1)];on2=on*(t>4);beads(P,t,on2)
    else: beads(P,t,on)
    a=hang(0);AR.location=(0,a.y,a.z-.05) ;gn["R"].outputs[0].default_value=max(1e-4,g);gn["C"].outputs[0].default_value=cr
    co.location=p;co.rotation_euler=(l-p).to_track_quat("-Z","Y").to_euler()
    from bpy_extras.object_utils import world_to_camera_view as f
    r=lambda v:(lambda q:(round(q.x*1080,1),round((1-q.y)*1920,1)))(f(sc,co,V(v)));import json;json.dump(dict(rim=r((0,a.y+.1,a.z)),bolt=r((HX,GY-.05,BZ[0])),glass=r((X0,GY,3.35)),spring=r((0,.215,2.93)),steel=r((.13,.70,2.98)),on=on),open(f"{OUTD}/{n:04d}.json","w"))
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.1;sc.cycles.samples=SPP;sc.render.resolution_percentage=PC;sc.cycles.transparent_max_bounces=10;sc.cycles.max_bounces=4;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.05;sc.render.use_persistent_data=True
os.makedirs(OUTD,exist_ok=True)
for n in([int(x) for x in FR.split(",")] if "," in FR or "-" not in FR else range(*[int(x) for x in FR.split("-")])):
    f_=os.path.abspath(f"{OUTD}/{n:04d}.png")
    if os.path.exists(f_): continue
    setup(n);sc.render.filepath=f_;bpy.ops.render.render(write_still=True);print("장",n,flush=True)
