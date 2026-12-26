"""기차 편 밑그림들. python props.py roof|roofman|loco|lwheel|crank|crankw|bridge|station|run"""
import sys,math;K=sys.argv[1]
src=open("base2.py").read().split("RZ=1.1+H+.49;x=")[0].replace("kind,out=sys.argv[1:3];part=sys.argv[3] if len(sys.argv)>3 else \"all\"","kind,out,part='side','','x'");exec(src)
RZ=1.1+H+.49;BR=mat("brass",(.55,.36,.10),.3,.9);BK=mat("black",(.02,.021,.022),.42,.5);RD=mat("red",(.24,.035,.02),.6);GL=mat("glass",(.10,.12,.13),.2);BRK=mat("brick",(.26,.10,.065));STN=mat("stone",(.30,.28,.25));LT=mat("lt",(.45,.38,.28))
def cyl(c,r,d,m,ax="Z",r2=None,v=40):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d,location=c);o=bpy.context.object;o.rotation_euler={"Z":(0,0,0),"X":(0,math.pi/2,0),"Y":(math.pi/2,0,0)}[ax];o.data.materials.append(m);bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object,"shade_auto_smooth") else bpy.ops.object.shade_smooth();return o
def ring(c,R,r,m,ax="Y"):
    bpy.ops.mesh.primitive_torus_add(location=c,major_radius=R,minor_radius=r,major_segments=64);o=bpy.context.object;o.rotation_euler={"Y":(math.pi/2,0,0),"Z":(0,0,0)}[ax];o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def spoked(c,R,n,m,hub=.12):
    ring(c,R-.05,.055,m);ring(c,R-.12,.035,m);cyl(c,hub,.16,m,"Y")
    for i in range(n): u=2*math.pi*i/n;cap((c[0]+hub*math.cos(u),c[1],c[2]+hub*math.sin(u)),(c[0]+(R-.1)*math.cos(u),c[1],c[2]+(R-.1)*math.sin(u)),.03,m)
def loco(x=0):
    y=-.95
    cyl((x+5.0,0,2.35),.72,5.0,BK,"X");cyl((x+7.75,0,2.35),.80,1.0,BK,"X");cyl((x+8.28,0,2.35),.74,.08,IR,"X")     # 보일러, 연실
    for a in(3.2,4.4,5.6,7.2): cyl((x+a,0,2.35),.745,.07,BR,"X")
    cyl((x+7.75,0,3.5),.20,1.0,BK);cyl((x+7.75,0,4.25),.22,.6,BK,r2=.62);cyl((x+7.75,0,4.72),.62,.34,BK,r2=.40)      # 굴뚝
    for a,r in((4.1,.36),(5.9,.30)): cyl((x+a,0,3.25),r,.6,BR);bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x+a,0,3.55));bpy.context.object.data.materials.append(BR)
    cyl((x+4.95,0,3.25),.05,.5,BR);ring((x+4.95,0,3.55),.17,.03,BR);cyl((x+4.95,0,3.45),.13,.2,BR,r2=.20)               # 종
    box((x+8.35,0,3.35),(.42,.5,.5),BK,.03);cyl((x+8.6,0,3.35),.2,.08,BR,"X")                                          # 앞등
    box((x+1.55,0,2.65),(2.0,2.5,1.9),RD,.03);box((x+1.5,0,3.68),(2.6,2.9,.12),BK,.04)                                    # 운전실
    for a in(1.05,2.0): box((x+a,-1.26,2.95),(.72,.04,.85),GL);box((x+a,-1.27,2.95),(.8,.03,.05),BR)
    box((x+4.6,0,1.42),(8.0,1.5,.16),IR);box((x+4.6,-1.05,1.60),(6.4,.5,.07),BK);box((x+8.75,0,1.15),(.25,2.3,.3),RD,.02)
    for i in range(9): cap((x+8.85,-1.05+i*.26,1.05),(x+9.75,-.45+i*.11,.22),.035,RD)                                      # 앞 쇠살
    box((x+9.75,0,.2),(.1,1.2,.1),RD);cyl((x+7.65,y-.12,1.05),.30,.95,BR,"X");cyl((x+7.65,y-.12,1.45),.2,.8,BK,"X")
    for a in(2.55,4.55): spoked((x+a,y,.88),.88,14,RD)
    for a in(7.0,8.3): spoked((x+a,y,.42),.42,10,RD,.08)
    cap((x+2.55,y-.14,.62),(x+4.55,y-.14,.62),.05,IR);cap((x+4.55,y-.18,.62),(x+7.2,y-.18,1.0),.045,IR)
    box((x-2.4,0,1.95),(4.3,2.4,1.25),RD,.04);box((x-2.4,0,2.62),(4.4,2.5,.10),BK);box((x-2.4,0,1.15),(4.7,2.2,.2),IR)       # 탄수차
    for i in range(40): bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(.16,.32),subdivisions=1,location=(x-2.4+random.uniform(-1.7,1.7),random.uniform(-.9,.9),2.75+random.uniform(0,.25)));bpy.context.object.data.materials.append(BK)
    for a in(-3.9,-3.0,-1.8,-.9): spoked((x+a,y,.45),.45,8,IR,.09)
    cap((x-.3,0,1.2),(x+.6,0,1.2),.07,IR);cap((x-5.2,0,.95),(x-4.7,0,.95),.07,IR)
import random;random.seed(4)
c=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",c);sc.collection.objects.link(co);sc.camera=co
def look(p,t,lens): co.location=p;co.rotation_euler=(V(t)-V(p)).to_track_quat("-Z","Y").to_euler();c.lens=lens;c.sensor_fit="VERTICAL";c.sensor_height=36
def orth(x,z,w,dy=4.2): c.type="ORTHO";c.ortho_scale=w;co.location=(x,-40,z+dy);co.rotation_euler=(math.radians(84),0,0)
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.62,.68,.75,1);w.node_tree.nodes["Background"].inputs[1].default_value=.9
s=bpy.data.lights.new("s","SUN");s.energy=2.2;s.angle=.35;s.color=(1,.95,.88);so=bpy.data.objects.new("s",s);so.rotation_euler=(math.radians(52),math.radians(12),math.radians(40 if K in("roof","roofman","roof2","roofman2","bridge") else -28));sc.collection.objects.link(so)
sc.render.engine="CYCLES";sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.view_settings.view_transform="AgX";sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA"
def go(n,a,b): sc.render.resolution_x,sc.render.resolution_y=a,b;sc.render.filepath=f"g/{n}.png";bpy.ops.render.render(write_still=True)
def P2(p):
    from bpy_extras.object_utils import world_to_camera_view as f;bpy.context.view_layer.update();q=f(sc,co,V(p));return round(q.x,4),round(1-q.y,4),round(q.z,2)
BACK=((-4.3,-.75,6.75),(3.4,0,4.55),30)
def lie(x0):   # 발판 위에 납작 엎드린 사람(머리가 +x)
    z=RZ+.13;cap((x0,0,z+.05),(x0+.52,0,z+.09),.17,CO,.19);cap((x0-.05,0,z+.04),(x0-.30,0,z+.02),.19,CO,.20);cap((x0+.62,0,z+.12),(x0+.68,0,z+.13),.06,SK)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.112,location=(x0+.80,0,z+.13));bpy.context.object.data.materials.append(SK);cap((x0+.79,0,z+.18),(x0+.80,0,z+.215),.118,CO,.105)
    for y,k in((-.10,0),(.10,.12)): cap((x0-.1,y,z),(x0-.52+k,y*1.7,z),.09,TR,.07);cap((x0-.52+k,y*1.7,z),(x0-.95+k,y*1.6,z-.01),.07,TR,.052);cap((x0-.98+k,y*1.6,z),(x0-1.08+k,y*1.8,z-.06),.055,BT,.05)
    for y in(-1,1): cap((x0+.45,y*.2,z+.08),(x0+.62,y*.42,z+.02),.062,CO,.054);cap((x0+.62,y*.42,z+.02),(x0+.92,y*.29,z),.054,CO,.045);cap((x0+.92,y*.29,z),(x0+1.0,y*.27,z),.045,SK,.04)
if K in("roof2","roofman2"):
    x=-L-GAP/2
    if K=="roof2": [car(x+k*(L+GAP)) for k in range(0,5)]
    else: lie(1.35)
    look((-2.3,-.42,4.95),(4,0,4.30),26);r=sc.render
    if K=="roofman2": bpy.context.view_layer.update();r.use_border=r.use_crop_to_border=True;r.resolution_percentage=300;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.25,.65,.2664,.495;a=[P2((.0,-.6,RZ+.1)),P2((.0,.6,RZ+.1)),P2((2.6,0,RZ+.5))];print("MAN",a)
    go(K,768,1344);print("AX",P2((60,0,5.1)),P2((20,0,5.1)))
elif K in("roof","roofman"):
    x=-L-GAP/2
    for k in range(-1,6 if K=="roof" else -1): car(x+k*(L+GAP))
    if K=="roofman":
        for o in bpy.data.objects:
            if o.type=="MESH": o.is_holdout=False;o.hide_render=True
        lie(1.3)
    look(*BACK)
    if K=="roofman": r=sc.render;r.use_border=r.use_crop_to_border=True;r.resolution_percentage=300;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.20,.80,.16,.16+.6*768/1344
    go(K,768,1344);print('MAN',P2((.2,0,RZ+.1)),P2((2.3,0,RZ+.3)));print("WHEELS",[P2((x+k*(L+GAP)+L+.1,-.62,1.1+H+1.05)) for k in range(0,6)])
elif K=="loco": loco();orth(2.3,2.35,17.2);go("loco",1344,448);print("PX/M",1344/17.2,[P2((a,-.95,z)) for a,z in((2.55,.88),(4.55,.88),(7.0,.42),(8.3,.42),(-3.9,.45),(-3.0,.45),(-1.8,.45),(-.9,.45),(7.75,0),(4.95,3.6),(5.5,3.4),(-5.2,.95),(9.75,.2))])
elif K=="lwheel":
    for n,R,s_,m,h in(("lw_big",.88,14,RD,.12),("lw_small",.45,8,IR,.09)):
        for o in list(bpy.data.objects):
            if o.type=="MESH": bpy.data.objects.remove(o,do_unlink=True)
        spoked((0,0,0),R,s_,m,h);cap((0,-.12,0),(R*.42,-.12,0),.07,BR);orth(0,0,2*R*1.06);go(n,256,256)
elif K in("crank","crankw"):
    x=-L-GAP/2;X=x+L+.10;y=-.62;z=1.1+H+1.05
    if K=="crank":
        car(x);car(x+L+GAP);o=(X-.62,y-.02,RZ+.50+.42)
        P=lambda a,b,c_:(o[0]+a,o[1]+b,o[2]+c_)
        cap(P(0,0,0),P(.24,0,.46),.17,CO,.19);cap(P(-.01,0,-.02),P(-.07,0,-.40),.19,CO,.27);cap(P(.29,0,.57),P(.33,0,.64),.06,SK);bpy.ops.mesh.primitive_uv_sphere_add(radius=.112,location=P(.38,0,.73),segments=24,ring_count=16);bpy.context.object.data.materials.append(SK);bpy.ops.object.shade_smooth()
        cap(P(.355,0,.805),P(.37,0,.835),.118,CO,.105);box(P(.47,0,.78),(.12,.16,.02),CO,rot=(0,.25,0))
        for b,k,f in((-.12,.16,.30),(.12,-.10,-.28)): cap(P(0,b,-.05),P(k,b*1.2,-.47),.092,TR,.072);cap(P(k,b*1.2,-.47),P(f,b*1.3,-.86),.07,TR,.052);cap(P(f,b*1.3,-.89),P(f+.17,b*1.4,-.89),.055,BT,.045)
        for b,hx,hy in((-1,-.08,-.21),(1,.05,.22)): h=(X+hx,y+hy,z+.02);e=P(.30,b*.33,.20);cap(P(.22,b*.2,.42),e,.062,CO,.054);cap(e,h,.054,CO,.045);cap(h,(h[0]+.03,h[1],h[2]),.05,SK,.045)
        look((1.9,-5.0,5.75),(-.95,0,4.55),50);go("crank",768,1344);print("W",P2((X,y,z)))
    else:
        look((1.9,-5.0,5.75),(-.95,0,4.55),50)
        for f in range(10):
            for q in list(bpy.data.objects):
                if q.type=="MESH": bpy.data.objects.remove(q,do_unlink=True)
            ring((X,y,z),.23,.022,IR,"Z")
            for t in range(3): u=t*math.pi/3+f*math.pi/30;cap((X+.23*math.cos(u),y+.23*math.sin(u),z),(X-.23*math.cos(u),y-.23*math.sin(u),z),.013,IR)
            cap((X,y,z-.02),(X,y,z+.05),.035,IR);go(f"cw{f}",768,1344)
elif K=="bridge":
    for y in(-1,1):
        for i in range(9):
            for j in range(4): box((random.uniform(-.05,.05),y*(4.0+.05+j*1.1+(.5 if i%2 else 0)),.35+i*.72),(2.4,1.06,.68),STN,.03)
    for z in(6.55,7.75): box((-1.1,0,z),(.25,15,.28),IR);
    for i in range(16): a=-7.0+i*.93;cap((-1.1,a,6.55),(-1.1,a+.93*(1 if i%2 else 0)+0*.1,7.75),.05,IR);cap((-1.1,a,7.75 if i%2 else 6.55),(-1.1,a+.93,6.55 if i%2 else 7.75),.06,IR)
    box((0,0,6.45),(2.6,15,.18),W[2]);box((0,0,7.95),(2.8,15,.10),SN)
    look((-26,0,5.4),(0,0,5.0),70);go("bridge",1152,768);print("B",P2((-1.2,0,6.45)),P2((-1.2,-3.45,3)),P2((-1.2,3.45,3)))
elif K=="station":
    box((-7,1.2,3.2),(14,8,6.4),BRK);box((-7,1.2,6.55),(14.6,8.8,.3),STN);a=math.atan2(2.2,4.4)
    box((-7,-1.0,7.6),(14.8,5.0,.18),SN,rot=(a,0,0));box((-7,3.4,7.6),(14.8,5.0,.18),SN,rot=(-a,0,0));box((-7,-2.9,.5),(14.2,.2,1.0),STN)
    for i in range(5): X=-12.6+i*2.75;box((X,-2.83,3.1),(1.25,.10,2.6),GL);cyl((X,-2.84,4.4),.625,.11,GL,"Y");box((X,-2.90,3.1),(.07,.05,2.6),LT);box((X,-2.90,3.3),(1.25,.05,.07),LT);box((X,-2.90,1.72),(1.6,.25,.16),STN)
    for X in(-14,-11.2,-8.45,-5.7,-2.95,-.2): box((X,-2.86,3.2),(.45,.2,6.4),BRK)
    for i in range(38): box((.0+i*.30,0,-.12),(.27,6.4,.22),W[i%4])
    for i in range(6):
        for y in(-2.9,2.9): cyl((.6+i*2.05,y,-1.9),.17,3.6,W[2])
    box((5.6,-3.1,-.42),(11.4,.16,.34),W[0]);box((-7,-1,-1.9),(14.2,5,3.6),STN)
    for y in(-.75,.75): box((-1,y,.05),(23,.07,.12),IR)
    orth(-1.6,2.3,25.6);go("station",1344,768);print("PX/M",1344/25.6,P2((0,-3,0)),P2((11.2,-3,0)),P2((0,-3,-2)))
