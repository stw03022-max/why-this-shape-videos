"""농구 골대 편 3D. python hoop.py man|block 나갈그림 [너비 높이]"""
import bpy,math,sys,os;from mathutils import Vector as V
K,OUT=sys.argv[1:3];W,H=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (768,1344)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c,r=.6,m=0,e=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r;b.inputs["Metallic"].default_value=m
    if e: b.inputs["Emission Color"].default_value=(*c,1);b.inputs["Emission Strength"].default_value=e
    return x
SK=mat("skin",(.17,.075,.04),.45);JR=mat("jersey",(.75,.72,.66),.8);SH=mat("short",(.75,.72,.66),.8);SO=mat("sock",(.75,.75,.73),.9);SHO=mat("shoe",(.72,.70,.68),.7);HR=mat("hair",(.012,.010,.009),.95)
OR=mat("rim",(.80,.13,.02),.35,.3);PAD=mat("pad",(.03,.045,.10),.55);STL=mat("steel",(.42,.43,.45),.35,.8);WH=mat("white",(.85,.85,.83),.5);NET=mat("net",(.82,.82,.80),.9)
def smooth(o): [setattr(p,"use_smooth",True) for p in o.data.polygons]
def box(c,s,m,bv=0,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.scale=s;o.data.materials.append(m)
    if rot:o.rotation_euler=rot
    if bv: bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);b=o.modifiers.new("b","BEVEL");b.width=bv;b.segments=2
    return o
def cap(p,q,r,m,r2=None):
    p,q=V(p),V(q);d=q-p;bpy.ops.mesh.primitive_cone_add(vertices=28,radius1=r,radius2=r2 or r,depth=d.length,location=(p+q)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();o.data.materials.append(m);smooth(o)
    for a,k in((p,r),(q,r2 or r)): ball(a,k,m)
def ball(c,r,m,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=28,ring_count=16);o=bpy.context.object;o.scale=s;o.data.materials.append(m);smooth(o);return o
def rod(p,q,r,m): p,q=V(p),V(q);d=q-p;bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=d.length,location=(p+q)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();o.data.materials.append(m);smooth(o);return o
RZ,RR,BY,BB=3.05,.2286,.38,2.90     # 림 높이, 림 반지름, 유리판 앞면 자리, 유리판 아래끝
def rim(net=True):
    bpy.ops.mesh.primitive_torus_add(location=(0,0,RZ),major_radius=RR,minor_radius=.010,major_segments=72,minor_segments=12);bpy.context.object.data.materials.append(OR)
    box((0,BY-.012,RZ-.02),(.15,.02,.13),OR,.004)
    for s in(-1,1): rod((s*.055,BY-.02,RZ-.005),(s*.12,.19,RZ-.005),.010,OR);rod((s*.05,BY-.02,RZ-.07),(s*.10,.20,RZ-.01),.007,OR)
    if net:
        n=12
        for i in range(n):
            for s in(-1,1):
                P=[]
                for j in range(5): a=2*math.pi*(i+s*j*.5)/n;r=RR*(1-.16*j/4*(1.6-.4*j/4)*1.2);P.append(V((r*math.cos(a),r*math.sin(a),RZ-.01-.105*j)))
                for p,q in zip(P,P[1:]): rod(p,q,.0042,NET)
def man():
    y=-.20;hz=RZ+.0
    for s in(-1,1):
        h=V((s*.20,-.13,hz));e=V((s*.31,-.27,hz-.30));sh=V((s*.205,-.30,hz-.60));cap(h-V((0,0,.03)),e,.036,SK,.048);cap(e,sh,.050,SK,.070)
        ball(h+V((0,-.01,-.015)),.048,SK,(1,.7,.9))
        for i in range(4):      # 림을 감아쥔 손가락
            u=(i-1.5)*.024;b=h+V((u,-.035,.004));t=h+V((u,-.012,.036));w=h+V((u,.022,.012));cap(b,t,.0125,SK);cap(t,w,.0118,SK)
        hip=V((s*.10,-.36,hz-1.20));kn=V((s*.20,-.18 if s>0 else -.40,hz-1.58));an=V((s*.17,-.62 if s>0 else -.80,hz-1.80 if s>0 else hz-1.88))
        cap(hip,kn,.098,SK,.066);cap(hip,hip+(kn-hip)*.5,.125,SH,.125);cap(kn,an,.064,SK,.042);cap(an+(kn-an)*.40,an,.053,SO,.047);cap(an,an+V((s*.02,-.03 ,-.20)),.052,SHO,.045)
    for z,r,m in((-.62,.13,JR),): pass
    ball((0,-.30,hz-.68),.20,JR,(1.12,.66,.70));ball((0,-.33,hz-.90),.18,JR,(1.0,.66,1.5));ball((0,-.36,hz-1.14),.175,SH,(1.06,.75,.85))
    cap((0,-.29,hz-.56),(0,-.27,hz-.46),.058,SK);ball((0,-.24,hz-.36),.105,SK,(.86,1,1.12));ball((0,-.27,hz-.32),.128,HR,(1,.95,1))
def frame():
    for z in(BB,BB+1.07): box((0,BY+.015,z),(1.87,.055,.045),STL,.004)
    for x in(-.915,.915): box((x,BY+.015,BB+.535),(.045,.055,1.07),STL,.004)
    box((0,BY+.03,BB-.035),(1.87,.09,.055),PAD,.02)
    for x in(-.62,.62): rod((x,BY+.05,BB+.10),(x*.35,1.5,BB+.35),.035,STL);rod((x,BY+.05,BB+.95),(x*.35,1.5,BB+.55),.035,STL)
    box((0,2.6,BB+.40),(.32,2.4,.34),PAD,.04)
    d=V((0,1.5,-3.5));box(V((0,3.6,BB+.45))+d/2,(.36,.42,d.length),PAD,.04,d.to_track_quat('Z','Y').to_euler());box((0,4.9,.35),(1.5,2.0,.7),PAD,.06)
c=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",c);sc.collection.objects.link(co);sc.camera=co;c.sensor_fit="VERTICAL";c.sensor_height=36;c.lens=30
CAM,LOOK=V((-.62,-3.35,1.30)),V((-.02,.05,2.72));co.location=CAM;co.rotation_euler=(LOOK-CAM).to_track_quat("-Z","Y").to_euler()
def light():
    w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.30,.34,.42,1);b.inputs[1].default_value=.55
    for p,e,s,col in(((-3,-3.5,7),420,1.2,(1,.94,.84)),((3.5,-1,7),380,1.2,(1,.95,.88)),((1.5,5,6.5),520,1.,(.85,.92,1))):
        l=bpy.data.lights.new("a","AREA");l.energy=e;l.size=s;l.color=col;o=bpy.data.objects.new("a",l);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(V((0,0,2.8))-V(p)).to_track_quat("-Z","Y").to_euler()
light();sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.view_settings.view_transform="AgX";sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA";sc.render.resolution_x,sc.render.resolution_y=W,H
if __name__=="__main__" and K in("man","block"):
    if K=="block": rim();frame()
    man();sc.render.filepath=os.path.abspath(OUT);bpy.ops.render.render(write_still=True)
