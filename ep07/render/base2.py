"""밑그림: 지붕 위에서 칸 사이를 뛰는 제동수. python base.py side|back 출력.png"""
import bpy,math,sys;from mathutils import Vector as V
kind,out=sys.argv[1:3];part=sys.argv[3] if len(sys.argv)>3 else "all";bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c,r=.9,m=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r;b.inputs["Metallic"].default_value=m;return x
W=[mat(f"w{i}",c) for i,c in enumerate(((.17,.075,.04),(.20,.09,.05),(.14,.065,.036),(.22,.105,.06)))];SN=mat("snow",(.78,.80,.84));IR=mat("iron",(.035,.033,.032),.5,.6);CO=mat("coat",(.018,.019,.024));TR=mat("trou",(.03,.03,.034));SK=mat("skin",(.55,.33,.24));BT=mat("boot",(.05,.028,.016));PL=mat("plank",(.32,.24,.17));RF=mat("roof",(.13,.10,.085));HL=mat("hill",(.42,.46,.52));PN=mat("pine",(.05,.075,.07));SM=mat("smoke",(.75,.75,.76))
def box(c,s,m,bv=0,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.scale=s;o.data.materials.append(m)
    if rot:o.rotation_euler=rot
    if bv: b=o.modifiers.new("b","BEVEL");b.width=bv;b.segments=2
    return o
def cap(p,q,r,m,r2=None):
    p,q=V(p),V(q);d=q-p;bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r2 or r,depth=d.length,location=(p+q)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();o.data.materials.append(m);bpy.ops.object.shade_smooth()
    for a,k in((p,r),(q,r2 or r)): bpy.ops.mesh.primitive_uv_sphere_add(radius=k,location=a,segments=20,ring_count=12);bpy.context.object.data.materials.append(m);bpy.ops.object.shade_smooth()
L,GAP,H,WD=10.4,1.15,2.3,2.7   # 옛 화차 길이, 틈, 벽 높이, 폭 (m)
def car(x0):
    n=int(L/.24)
    for y in(-1,1):
        for i in range(n): box((x0+(i+.5)*L/n,y*WD/2,H/2+1.1),(L/n-.012,.05,H),W[(i*7+3)%4])
        for x in(0,.27,.5,.73,1): box((x0+.06+x*(L-.12),y*(WD/2+.04),H/2+1.1),(.13,.05,H),W[2])
        for z in(1.14,1.1+H-.06): box((x0+L/2,y*(WD/2+.045),z),(L,.05,.14),W[0])
        box((x0+L/2,y*(WD/2+.07),H/2+1.05),(1.9,.05,H-.25),W[3]);box((x0+L/2,y*(WD/2+.10),1.1+H-.12),(4.2,.03,.06),IR)
    for e in(0,L):
        for i in range(12): box((x0+e,-WD/2+(i+.5)*WD/12,H/2+1.1),(.05,WD/12-.012,H),W[(i*5)%4])
    a=math.atan2(.34,WD/2)
    for y in(-1,1): box((x0+L/2,y*WD/4*1.04,1.1+H+.19),(L+.16,WD/2/math.cos(a)*1.08,.05),SN if y else RF,rot=(-y*a,0,0));box((x0+L/2,y*WD*.535,1.1+H-.0),(L+.2,.03,.07),RF)
    for k in(-1,0,1): box((x0+L/2,k*.17,1.1+H+.47),(L+.5,.155,.035),PL)
    for i in range(9): box((x0+.4+i*(L-.8)/8,0,1.1+H+.41),(.07,.62,.09),W[2])
    X=x0+L+.10;y=-.62;cap((X,y,1.4),(X,y,1.1+H+1.05),.022,IR)   # 브레이크 쇠바퀴
    bpy.ops.mesh.primitive_torus_add(location=(X,y,1.1+H+1.05),major_radius=.23,minor_radius=.022);bpy.context.object.data.materials.append(IR)
    for t in range(3): u=t*math.pi/3;cap((X+.23*math.cos(u),y+.23*math.sin(u),1.1+H+1.05),(X-.23*math.cos(u),y-.23*math.sin(u),1.1+H+1.05),.013,IR)
    for bx in(1.7,L-1.7):
        for dx in(-.75,.75):
            for y in(-.75,.75): bpy.ops.mesh.primitive_cylinder_add(radius=.42,depth=.12,location=(x0+bx+dx,y,.42),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(IR)
        box((x0+bx,0,.62),(2.2,1.9,.22),IR)
    box((x0+L/2,0,.98),(L,WD,.22),W[2]);cap((x0+L,0,.9),(x0+L+GAP,0,.9),.07,IR)
def man(o,f=1):
    """o: 골반 자리. +x 로 뛴다"""
    P=lambda x,y,z:(o[0]+f*x,o[1]+y,o[2]+z)
    cap(P(0,0,0),P(.13,0,.50),.165,CO,.185);cap(P(-.0,0,-.02),P(-.16,0,-.36),.19,CO,.25)          # 몸통, 외투 자락
    cap(P(.16,0,.62),P(.18,0,.70),.06,SK);bpy.ops.mesh.primitive_uv_sphere_add(radius=.112,location=P(.21,0,.80),segments=24,ring_count=16);bpy.context.object.data.materials.append(SK);bpy.ops.object.shade_smooth()
    cap(P(.185,0,.875),P(.20,0,.905),.118,CO,.105);box(P(.30,0,.86),(.12,.16,.02),CO,rot=(0,.15,0))
    cap(P(.05,-.10,-.04),P(.47,-.12,-.16),.092,TR,.072);cap(P(.47,-.12,-.16),P(.72,-.12,-.52),.07,TR,.052);cap(P(.73,-.12,-.57),P(.90,-.12,-.50),.052,BT,.045)
    cap(P(-.02,.10,-.06),P(-.36,.11,-.36),.092,TR,.072);cap(P(-.36,.11,-.36),P(-.80,.11,-.30),.07,TR,.052);cap(P(-.85,.11,-.30),P(-.92,.11,-.47),.052,BT,.045)
    cap(P(.10,-.21,.45),P(-.17,-.27,.27),.062,CO,.054);cap(P(-.17,-.27,.27),P(-.40,-.25,.40),.054,CO,.045);cap(P(-.40,-.25,.40),P(-.47,-.25,.44),.042,SK,.035)
    cap(P(.14,.21,.46),P(.40,.27,.36),.062,CO,.054);cap(P(.40,.27,.36),P(.60,.24,.56),.054,CO,.045);cap(P(.60,.24,.56),P(.65,.24,.62),.042,SK,.035)
RZ=1.1+H+.49;x=-L-GAP/2
for k in range(-1,6 if kind=="back" else 2):
    if part!="man": car(x+k*(L+GAP))
if part!="cars": box((0,0,-.1),(600,600,.1),SN)
import random;random.seed(4)
for y in(-.75,.75): box((0,y,.0),(300,.07,.12),IR)
side=kind=="side"
if part=="man": [setattr(o,"hide_render",True) for o in bpy.data.objects]
for i in range(9 if part=="all" else 0): bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=random.uniform(60,110),depth=random.uniform(40,85),location=((-220+i*62,190+random.uniform(0,60),0) if side else (random.uniform(170,300),-240+i*60,0)));bpy.context.object.data.materials.append(HL)
for i in range(130 if part=="all" else 0):
    h=random.uniform(5,11);p=((random.uniform(-90,90),random.uniform(28,120)) if side else (random.uniform(5,150),random.choice((-1,1))*random.uniform(9,60)));bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=h*.22,depth=h,location=(*p,h/2));bpy.context.object.data.materials.append(PN)
if side and part=="cars": cam,tgt,lens=(1.4,-7.6,5.5),(.15,0,4.62),34
elif side: man((.05,-.05,RZ+1.12));cam,tgt,lens=(1.4,-7.6,5.5),(.15,0,4.62),34
else: man((.15,0,RZ+1.12));cam,tgt,lens=(-4.3,-.75,6.75),(3.4,0,4.55),30
if part=="man": cam,tgt,lens=(1.0,-7.6,5.6),(.05,0,5.05),92
if part!="all": sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA"
if not side:
    lx=x+6*(L+GAP);cap((lx-4,0,3),(lx+4,0,3),1.0,IR);cap((lx+3,0,3.8),(lx+3,0,5.4),.28,IR,.4)
    for i in range(16): bpy.ops.mesh.primitive_ico_sphere_add(radius=.7+i*.22,subdivisions=3,location=(lx+2-i*1.4,1.2+i*.5+random.uniform(-.5,.5),6+i*.75));bpy.context.object.data.materials.append(SM)
c=bpy.data.cameras.new("c");co=bpy.data.objects.new("c",c);sc.collection.objects.link(co);co.location=cam;co.rotation_euler=(V(tgt)-V(cam)).to_track_quat("-Z","Y").to_euler();c.lens=lens;c.sensor_fit="VERTICAL";c.sensor_height=36;sc.camera=co
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.62,.68,.75,1);w.node_tree.nodes["Background"].inputs[1].default_value=.9
s=bpy.data.lights.new("s","SUN");s.energy=2.2;s.angle=.35;s.color=(1,.93,.84);so=bpy.data.objects.new("s",s);so.rotation_euler=(math.radians(52),math.radians(12),math.radians(-28 if side else 40));sc.collection.objects.link(so)
sc.render.engine="CYCLES";sc.cycles.samples=24 if part=='all' else 16;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=(896,896) if part=='man' else (768,1344);sc.view_settings.view_transform="AgX";sc.render.filepath=out;bpy.ops.render.render(write_still=True)
