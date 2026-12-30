"""회색 시험 인형 + 구명대 네 가지. python doll.py 장면 첫칸 끝칸 걸음 [배율] → d/장면_0000.png
몸은 세워서 만들고(앞=+x, 위=+z, 가운데 z=1.15) 눕혀 띄운다. 물 높이 z=0"""
import bpy,math,sys,os
from mathutils import Vector as V,Matrix as X,noise
ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
R=math.radians
def mat(n,c,r=.6,noise_=0,sc=60,bump=.0):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;b=N.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r
    if bump: t=N.nodes.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=sc;t.inputs["Detail"].default_value=4;k=N.nodes.new("ShaderNodeBump");k.inputs["Strength"].default_value=bump;k.inputs["Distance"].default_value=.01;N.links.new(t.outputs["Fac"],k.inputs["Height"]);N.links.new(k.outputs["Normal"],b.inputs["Normal"])
    return m
def reset():
    global sc,M,root,hd;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    M=dict(g=mat("g",(.23,.24,.26),.55,bump=.12,sc=220),d=mat("d",(.05,.05,.055),.5),y=mat("y",(.85,.55,.03),.45),bk=mat("bk",(.015,.015,.017),.4),ring=mat("ring",(.70,.30,.05),.5,bump=.35,sc=26),kh=mat("kh",(.36,.30,.14),.8,bump=.4,sc=30),org=mat("org",(.95,.21,.02),.55,bump=.35,sc=24),red=mat("red",(.80,.03,.04),.6,bump=.3,sc=30),yel=mat("yel",(.95,.62,.03),.6,bump=.3,sc=30))
    root=bpy.data.objects.new("root",None);hd=bpy.data.objects.new("hd",None);sc.collection.objects.link(root);sc.collection.objects.link(hd);hd.parent=root;hd.location=(0,0,1.46-1.15)
    w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.72,.86,.95,1);w.node_tree.nodes["Background"].inputs[1].default_value=.75
    sc.render.engine="CYCLES";sc.cycles.samples=14;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA";sc.render.use_persistent_data=True;sc.render.image_settings.compression=30
def sun(e,rx,ry,a=.08,c=(1,.96,.88)): s=bpy.data.lights.new("s","SUN");s.energy=e;s.angle=a;s.color=c;o=bpy.data.objects.new("s",s);o.rotation_euler=(R(rx),R(ry),0);sc.collection.objects.link(o)
def fin(o,m,p,off=(0,0,1.15)):
    o.data.materials.clear();o.data.materials.append(M[m]);bpy.ops.object.shade_smooth();o.parent=p
    o.matrix_parent_inverse=X.Translation(V((0,0,0)));o.location=V(o.location)-V(off);return o
def ball(p,r,s=(1,1,1),q=3): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=q,radius=r,location=p);o=bpy.context.object;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return o
def cap(a,b,r,r2=None):
    a,b=V(a),V(b);r2=r2 or r;bpy.ops.mesh.primitive_cone_add(vertices=28,radius1=r,radius2=r2,depth=(b-a).length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler();P=[o,ball(a,r),ball(b,r2)];return join(P)
def join(P):
    bpy.ops.object.select_all(action="DESELECT");[o.select_set(True) for o in P];bpy.context.view_layer.objects.active=P[0]
    if len(P)>1: bpy.ops.object.join()
    o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
def blob(P,v=.013,it=10):
    o=join(P);m=o.modifiers.new("r","REMESH");m.mode="VOXEL";m.voxel_size=v;s=o.modifiers.new("s","SMOOTH");s.iterations=it;s.factor=.6;return o
def band(a,b,r,t=.5,w=.018,p=None):  # 관절 띠
    a,b=V(a),V(b);c=a+(b-a)*t;d=(b-a).normalized();bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=w,location=c);o=bpy.context.object;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);fin(o,"d",p or root)
def body(arm=0):
    """arm 0=아래로 늘어짐(앞쪽), 1=옆으로"""
    A=[ball((0,0,.93),.15,(.95,1.12,.9)),cap((0,-.05,1.0),(0,-.06,1.33),.115),cap((0,.05,1.0),(0,.06,1.33),.115),cap((0,-.155,1.375),(0,.155,1.375),.068),cap((0,0,1.36),(0,0,1.50),.064)]
    J=[]
    for y in(-1,1):
        s=(0,y*.19,1.375);e=(.12,y*.36,1.20) if not arm else (.02,y*.42,1.24);h=(.34,y*.40,1.10) if not arm else (.06,y*.62,1.10)
        A+=[cap(s,e,.050,.042),cap(e,h,.041,.032),ball(V(h)+(V(h)-V(e)).normalized()*.05,.042,(1,.7,1.15))];J+=[(e,h,.047,.03),(s,e,.054,.18)]
        a,k,f=(0,y*.085,.88),(.05,y*.11,.48),(-.02,y*.12,.10);A+=[cap(a,k,.082,.055),cap(k,f,.055,.036),cap(f,(.13,y*.13,.045),.038,.030)];J+=[(k,f,.062,.02),(a,k,.090,.10)]
    fin(blob(A),"g",root)
    for a,b,r,t in J: band(a,b,r,t)
    H=[ball((.0,0,1.675),.100,(1.0,.86,1.18)),ball((.035,0,1.60),.068,(1,.85,.8)),cap((0,0,1.47),(0,0,1.58),.063),cap((.098,0,1.70),(.122,0,1.665),.013,.019),ball((-.005,-.088,1.665),.024,(.8,.5,1.2)),ball((-.005,.088,1.665),.024,(.8,.5,1.2))]
    o=blob(H,.0075,5);fin(o,"g",hd,(0,0,1.46))
    for y in(-1,1):   # 감은 눈, 옆머리 시험 표시
        q=cap((.090,y*.022,1.700),(.080,y*.052,1.698),.0045);fin(q,"d",hd,(0,0,1.46))
        for k in range(4):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.030,depth=.012,location=(-.045,y*.0665,1.735));c=bpy.context.object;c.rotation_euler=(R(90),0,0);bpy.ops.object.transform_apply(rotation=True)
            me=c.data;import bmesh;b=bmesh.new();b.from_mesh(me);cx=-.0;[bmesh.ops.delete(b,geom=[f for f in b.faces if 0],context="FACES")];b.to_mesh(me);b.free();c.scale=(.0001 if k>1 else 1,)*3 if 0 else (1,1,1)
            if k>0: bpy.data.objects.remove(c);continue
            fin(c,"y",hd,(0,0,1.46))
        for sx,sz in((1,1),(-1,-1)): bpy.ops.mesh.primitive_cube_add(size=.021,location=(-.045+sx*.0105,y*.0705,1.735+sz*.0105));c=bpy.context.object;c.scale=(1,.35,1);bpy.ops.object.transform_apply(scale=True);fin(c,"bk",hd,(0,0,1.46))
    q=cap((.092,-.022,1.622),(.092,.022,1.622),.0045);fin(q,"d",hd,(0,0,1.46))
def torus(z,ax,ay,r,m):
    bpy.ops.mesh.primitive_torus_add(location=(0,0,z),major_radius=1,minor_radius=.001,major_segments=72,minor_segments=20);bpy.data.objects.remove(bpy.context.object)
    P=[(ax*math.cos(t*math.pi/24),ay*math.sin(t*math.pi/24),z) for t in range(49)];o=blob([cap(a,b,r) for a,b in zip(P,P[1:])],.012,14);return fin(o,m,root)
def strap(z,ax,ay,w=.03,m="bk"):
    P=[(ax*math.cos(t*math.pi/20),ay*math.sin(t*math.pi/20)) for t in range(41)];v=[(x,y,z+s*w/2) for x,y in P for s in(-1,1)];f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(40)];me=bpy.data.meshes.new("s");me.from_pydata(v,[],f);o=bpy.data.objects.new("s",me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action="DESELECT");o.select_set(True);k=o.modifiers.new("t","SOLIDIFY");k.thickness=.008;return fin(o,m,root)
def box(p,d): bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
def pad(side,m,h=(.985,1.365),w=.150,t=.075):
    """가슴(+1)·등(-1) 쿠션. 두께는 scale.x 로. 가운데 지퍼 골"""
    z=(h[0]+h[1])/2;L=h[1]-h[0];o=blob([box((side*t/2,s*(w/2+.004),z),(t,w-.012,L)) for s in(-1,1)],.0095,16);o=fin(o,m,root);o.location=(side*.105,0,-1.15);return o
def shell(m,h=(.975,1.36)):   # 몸을 감싸는 조끼 천 + 어깨끈
    A=[cap((0,-.05,h[0]+.06),(0,-.06,h[1]-.06),.128),cap((0,.05,h[0]+.06),(0,.06,h[1]-.06),.128)];o=fin(blob(A,.012,8),m,root)
    for y in(-1,1):
        P=[(.12,y*.10,1.33),(.07,y*.115,1.425),(0,y*.12,1.452),(-.07,y*.115,1.425),(-.12,y*.10,1.33)];o=blob([cap(a,b,.028) for a,b in zip(P,P[1:])],.010,5);fin(o,m,root)
def neck(m,r=.060):
    P=[(.115,-.120,1.36),(.05,-.150,1.44),(-.05,-.135,1.52),(-.115,-.06,1.57),(-.115,.06,1.57),(-.05,.135,1.52),(.05,.150,1.44),(.115,.120,1.36)];o=blob([cap(a,b,r) for a,b in zip(P,P[1:])],.011,8);o=fin(o,m,root);o.data.transform(X.Translation((.05,0,-1.48)));o.location=(-.05,0,.33);return o
def pose(roll,pitch=0,z=0,x=0,yaw=0): root.matrix_world=X.Translation((x,0,z))@X.Rotation(R(yaw),4,"Z")@X.Rotation(R(pitch),4,"Y")@X.Rotation(R(roll),4,"X")@X.Rotation(R(-90),4,"Y")   # roll 0=얼굴 위, 180=엎드림, pitch>0=머리 들림
def camera(p,t,lens=50,roll=0):
    if not sc.camera: c=bpy.data.cameras.new("c");o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);sc.camera=o
    o=sc.camera;o.data.lens=lens;o.data.sensor_width=36;o.data.sensor_fit="VERTICAL";o.data.sensor_height=36;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler();o.rotation_euler.rotate_axis("Z",R(roll))
def head(a): hd.rotation_euler=(0,R(a),0)      # +면 얼굴 쪽(앞)으로 숙임
def damp(u,a,f=1.1,k=1.6): return a*math.exp(-k*u)*math.cos(2*math.pi*f*u) if u>0 else a
from bpy_extras.object_utils import world_to_camera_view as wc
import json
def fill(e=1.1): sun(e,180-25,15,.5,(.75,.92,1))        # 물 아래에서 되비치는 빛
def kick(u,t0,a,f=.62,k=1.25): v=u-t0;return 0 if v<=0 else a*math.sin(2*math.pi*f*v)*math.exp(-k*v)*ss(v,0,.12)
def s5(): sun(3.4,25,-15);fill(1.6);body();torus(1.17,.185,.225,.062,"ring");head(22)
def f5(u):
    pose(180+kick(u,.1,9),3*math.sin(u*2.1),-.02+.75*(1-ss(u,0,.32))-.34*math.exp(-3.2*max(0,u-.3))*math.sin(min(9,max(0,u-.3)*4.2)));k=ss(u,1.35,3.3);p=V((.35,-2.1,-2.75)).lerp(V((-1.45,-.85,-1.25)),k);camera(p,V((-.02,0,-.02)).lerp(V((-.50,.0,-.16)),k),37+7*k)
def s6(): sun(3.4,35,-18);fill();body();torus(1.17,.185,.225,.062,"ring");head(22)
def f6(u): pose(180,1.6*math.sin(u*2.2),-.02+.012*math.sin(u*2.9));camera((-1.95+.5*u/3,-4.6+.2*u,0),(-.13,0,0),56)
def f6b(u): pose(180+kick(u,.35,62)-kick(u,1.95,50,.66,1.5),0,-.02+.01*math.sin(u*2.9));camera((-3.0+.1*u,-.0,0),(0,0,0),62)
def grid(n=150,L=9.):
    global WG;v=[((i/n-.5)*L,(j/n-.5)*L,0) for j in range(n+1) for i in range(n+1)];f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)];me=bpy.data.meshes.new("w");me.from_pydata(v,[],f);WG=bpy.data.objects.new("w",me);sc.collection.objects.link(WG);[setattr(p,"use_smooth",True) for p in me.polygons]
    m=mat("wat",(.012,.10,.125),.06,bump=.25,sc=5);m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=.80;me.materials.append(m)
def hw(x,y,u,w): return .018*math.sin(5.1*x+2.0*y-4.4*u)+.013*math.sin(-3.1*x+6.3*y-5.2*u)+.010*math.sin(9.*x-4*y+6*u)+sum(a*math.exp(-((x*.93+y*.36-(-2.2+1.55*(u-t0)))/.22)**2) for t0,a in w)
def wave(u,w=()): 
    me=WG.data
    for v in me.vertices: v.co.z=hw(v.co.x,v.co.y,u,w)
    me.update()
def s7(): sun(3.2,48,-30);body(1);shell("kh");pad(1,"kh");pad(-1,"kh");strap(1.10,.205,.205);grid()
W7=((-.15,.13),(1.15,.17))
def f7(u): wave(u,W7);k=ss(u,.25,1.0);z=hw(-.3,0,u,W7)*.55;head(-46*k-5*math.sin(u*5)*k);pose(0+5*math.sin(u*2.4),-3*k+3*math.sin(u*3),-.045-.02*k+z);camera((-2.45,-2.05,1.60-.10*u),(-.50,-.02,-.03),54)
def s8(): global P1;sun(3.4,35,18);fill();body();shell("org");P1=pad(1,"org");strap(1.06,.158,.200,.026);strap(1.27,.158,.200,.026);head(22)
def f8(u):
    g=ss(u,.45,1.55)+.10*math.sin(u*9)*(1 if .5<u<1.6 else 0);P1.scale.x=.30+1.55*g;k=ss(u,2.45,4.75);over=11*math.sin((u-4.75)*4.6)*math.exp(-2.1*(u-4.75)) if u>4.75 else 0;r=180-180*k-over-7*g*(1-k)*math.sin(u*2.2);head(22*(1-k)-6*k);pose(r,2+7*k,-.04+.03*g-.03*k+.012*math.sin(u*2.7));camera((-1.75+.35*ss(u,2.2,5),4.55-.3*u/3,0),(-.17,0,0),58)
def s9(): global P1,N1;sun(3.2,42,-25);fill(.9);body();shell("org");P1=pad(1,"org");P1.scale.x=1.85;N1=neck("org");strap(1.06,.158,.200,.026);strap(1.27,.158,.200,.026)
def f9(u): g=ss(u,.12,.95);N1.scale=(.45+.62*g,.62+.40*g,.62+.40*g);k=ss(u,.35,1.75);head(-30*(1-k)+4*k);pose(0,7+36*k+1.5*math.sin(u*2.6),-.05-.02*k+.012*math.sin(u*3));camera((-1.35,-3.5+.12*u,0),(-.22,0,.0),50)
def s11(): sun(3.6,28,-20);body(1);shell("red");pad(1,"red");pad(-1,"red");strap(1.07,.205,.205);strap(1.20,.205,.205);head(20)
def f11(u): pose(180+kick(u,.25,58,.62,1.25)-kick(u,1.75,34,.7,1.7),0,0,yaw=62-7*u);camera((0,-1.2,5.0),(0,0,0),50)
SC=dict(r5=(s5,f5,4.08),p6=(s6,f6,3.06),q6=(s6,f6b,3.88),h7=(s7,f7,3.38),t8=(s8,f8,5.98),n9=(s9,f9,3.24),m11=(s11,f11,3.60))
KEY=dict(face=(.115,0,1.67),chest=(.17,0,1.18),back=(-.17,0,1.18),head=(0,0,1.80),nape=(-.13,0,1.55),hip=(0,0,.95),foot=(0,0,.10),knee=(.05,0,.5),ring=(0,0,1.17),sl=(0,.2,1.17),sr=(0,-.2,1.17))
if __name__=="__main__" and len(sys.argv)>2 and sys.argv[1] in SC:
    n,a,b,st=sys.argv[1],*map(int,sys.argv[2:5]);k=float(sys.argv[5]) if len(sys.argv)>5 else 1;su,fr,D=SC[n];reset();su();sc.render.resolution_x,sc.render.resolution_y=1080,1920;sc.render.resolution_percentage=int(100*k);sc.render.threads_mode="FIXED";sc.render.threads=int(os.environ.get("TH","2"));pt={}
    for i in range(a,min(b,int(D*24)+1),st):
        p=f"d/{n}_{i:04d}.png";fr(i/24);bpy.context.view_layer.update()
        q={}
        for kk,c in KEY.items(): v=wc(sc,sc.camera,(hd.matrix_world@(V(c)-V((0,0,1.46)))) if kk in("face","head") else root.matrix_world@(V(c)-V((0,0,1.15))));q[kk]=(round(v.x*1080,1),round((1-v.y)*1920,1))
        json.dump(q,open(f"d/{n}_{i:04d}.json","w"))
        if os.path.exists(p): continue
        sc.render.use_persistent_data=True
        if n!="h7":
            xs,ys=[],[]
            for ob in sc.objects:
                if ob.type in("MESH","CURVE") and not ob.hide_render:
                    for c in ob.bound_box: v=wc(sc,sc.camera,ob.matrix_world@V(c));xs.append(v.x);ys.append(v.y)
            sc.render.use_border=True;sc.render.use_crop_to_border=False;sc.render.border_min_x,sc.render.border_max_x=max(0,min(xs)-.02),min(1,max(xs)+.02);sc.render.border_min_y,sc.render.border_max_y=max(0,min(ys)-.015),min(1,max(ys)+.015)
        sc.render.filepath=p;bpy.ops.render.render(write_still=True);print(n,i,round(sc.render.border_max_y-sc.render.border_min_y,2),flush=True)
