"""스키 리프트 편 밑그림. python rig.py 이름,이름 → g/이름.png (옆모습, 1m = PX)"""
import bpy,math,sys;from mathutils import Vector as V
def mat(n,c,r=.7,m=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r;b.inputs["Metallic"].default_value=m;return x
def start():
    global sc,M;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    M=dict(gv=mat('gv',(.42,.22,.085),.55),sw=mat("sw",(.50,.035,.03)),pt=mat("pt",(.10,.085,.07)),sk=mat("sk",(.55,.34,.25)),so=mat("so",(.62,.58,.50)),bt=mat("bt",(.10,.045,.02),.45),hat=mat("hat",(.60,.56,.48)),gog=mat("gog",(.02,.02,.022),.2),ir=mat("ir",(.16,.165,.17),.35,.8),wh=mat("wh",(.30,.08,.05),.4),bam=mat("bam",(.45,.28,.10)),wd=mat("wd",(.30,.16,.07)),gr=mat("gr",(.035,.085,.07),.3),bl=mat("bl",(.02,.02,.022),.5),gl=mat("gl",(.22,.28,.30),.1),cr=mat("cr",(.5,.5,.5),.2,1),lw=mat("lw",(.42,.26,.12)))
    w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.82,.92,1);w.node_tree.nodes["Background"].inputs[1].default_value=.8
    s=bpy.data.lights.new("s","SUN");s.energy=3.2;s.angle=.05;s.color=(1,.95,.86);o=bpy.data.objects.new("s",s);o.rotation_euler=(math.radians(48),math.radians(8),math.radians(-26));sc.collection.objects.link(o)
    sc.render.engine="CYCLES";sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.render.film_transparent=True;sc.render.image_settings.color_mode="RGBA"
def add(m): o=bpy.context.object;o.data.materials.append(M[m]);return o
def ball(c,r,m,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,segments=40,ring_count=24);o=add(m);o.scale=s;bpy.ops.object.shade_smooth();return o
def cap(p,q,r,m,r2=None):
    p,q=V(p),V(q);r2=r if r2 is None else r2;d=q-p;bpy.ops.mesh.primitive_cone_add(vertices=36,radius1=r,radius2=r2,depth=d.length,location=(p+q)/2);o=add(m);o.rotation_euler=d.to_track_quat("Z","Y").to_euler();bpy.ops.object.shade_smooth();ball(p,r,m);ball(q,r2,m)
def box(c,s,m,ry=0,bv=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=add(m);o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler=(0,ry,0);b=o.modifiers.new("b","BEVEL");b.width=bv;b.segments=3;return o
def cyl(c,r,d,m,ax="Y"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=c);o=add(m);o.rotation_euler=dict(Y=(math.pi/2,0,0),X=(0,math.pi/2,0),Z=(0,0,0))[ax];b=o.modifiers.new("b","BEVEL");b.width=.008;b.segments=2;return o
def skate(a,ang,y):       # a: 발목, ang: 발끝이 들린 각도
    c,s=math.cos(ang),math.sin(ang);L=lambda x,z:(a[0]+x*c-z*s,y,a[2]+x*s+z*c)
    cap(L(-.05,-.055),L(.15,-.075),.052,"bt",.045);cap(L(0,.0),L(0,.13),.056,"bt",.060);o=box(L(.05,-.135),(.30,.085,.016),"ir",-ang)
    for x in(-.055,.155):
        for dy in(-.045,.045): p=L(x,-.182);cyl((p[0],y+dy,p[2]),.036,.035,"wh")
    for x in(-.055,.155): cap(L(x,-.135),L(x,-.18),.014,"ir")
FT='skate';MIT=0
def ski(a,ang,y):
    c,s=math.cos(ang),math.sin(ang);L=lambda x,z:(a[0]+x*c-z*s,y,a[2]+x*s+z*c)
    cap(L(-.05,-.055),L(.15,-.075),.055,"bt",.047);cap(L(0,0),L(0,.13),.058,"bt",.062);o=box(L(.05,-.135),(1.75,.085,.022),"lw",-ang);cap(L(.90,-.132),L(1.02,-.075),.024,"lw",.012);box(L(.05,-.118),(.30,.09,.014),"ir",-ang)
def man(hip,sh,head,legs,arms,poles=(),face=0):
    hip,sh=V(hip),V(sh);cap(hip,hip+(sh-hip)*.35,.150,"pt",.140);cap(hip+(sh-hip)*.30,sh,.150,"sw",.165);n=V(head);cap(sh+(n-sh)*.35,n,.058,"sk");cap(sh+(n-sh)*.30,sh+(n-sh)*.52,.082,"sw")
    ball(n,.112,"sk",(1,.86,1.12));f=lambda x,z:(n[0]+x*math.cos(face)-z*math.sin(face),0,n[2]+x*math.sin(face)+z*math.cos(face))
    ball(f(.112,-.012),.024,"sk");ball(f(-.012,.058),.119,"hat",(1.02,.92,.82));cap(f(-.10,.035),f(.095,.045),.034,"hat");ball(f(-.03,.185),.045,"hat")
    ball(f(.075,.022),.052,"gog",(.8,1.35,.75));cap(f(-.10,.020),f(.05,.022),.018,"gog")
    for y,(kn,an,ang) in zip((-.10,.10),legs):
        h=(hip[0],y,hip[2]);k=(kn[0],y,kn[1]);a=(an[0],y,an[1]);cap(h,k,.098,"pt",.078);cap(k,(k[0]*.62+a[0]*.38,y,k[2]*.62+a[2]*.38),.076,"pt",.066);cap((k[0]*.60+a[0]*.40,y,k[2]*.60+a[2]*.40),a,.058,"so",.046);dict(ski=ski,skate=skate,shoe=shoe)[FT](a,ang,y)
    for y,(el,ha) in zip((-.20,.20),arms):
        s=(sh[0],y*.85,sh[2]-.03);e=(el[0],y,el[1]);h=(ha[0],y,ha[1]);cap(s,e,.064,"sw",.054);cap(e,h,.054,"sw",.042);d=(V(h)-V(e)).normalized();(ball(V(h)+d*.045,.046,"sk") if not MIT else (cap(V(h)-d*.045,V(h)+d*.02,.060,"gv",.056),ball(V(h)+d*.065,.066,"gv",(1.15,.9,.95)),cap(V(h)+d*.045+V((0,-.045,.035)),V(h)+d*.105+V((0,-.05,.045)),.024,"gv"))) if MIT<2 else (cap(V(h),V(h)+d*.03,.036,"sk"),ball(V(h)+d*.062,.050,"sk",(1.05,.9,1.0)),[cap(V(h)+d*(.035+i*.021)+V((0,-.045,.030)),V(h)+d*(.035+i*.021)+V((0,-.048,-.022)),.0125,"sk") for i in range(4)])
    for y,(p,q) in zip((-.24,.24),poles):
        P,Q=V((p[0],y,p[1])),V((q[0],y,q[1]));cap(P,Q,.0115,"bam");u=(Q-P).normalized();cap(P,P+u*.12,.018,"bt");b=Q-u*.10;bpy.ops.mesh.primitive_torus_add(location=b,major_radius=.075,minor_radius=.007);o=add("bam");o.rotation_euler=u.to_track_quat("Z","Y").to_euler()
def stand():  # 엉덩이를 쑥 빼고 기다린다
    man((-.20,0,.90),(.12,0,1.36),(.27,0,1.60),[((.20,.60),(.02,.245),0),((.24,.60),(.10,.245),0)],[((.30,1.10),(.56,1.20)),((.34,1.14),(.60,1.26))],[((.62,1.32),(-.42,.62)),((.66,1.36),(-.36,.70))])
def fly():    # 의자에 떠밀려 두 다리가 번쩍
    man((0,0,.0),(-.20,0,.52),(-.18,0,.80),[((.44,.20),(.84,.42),.75),((.42,.08),(.86,.14),.45)],[((.02,.78),(.12,1.06)),((-.46,.72),(-.58,.98))],[((.10,1.02),(.98,1.46)),((-.52,1.06),(-1.42,1.30))],face=.16)
def sit():    # 아무 일 없다는 듯
    man((0,0,.0),(-.06,0,.55),(.02,0,.82),[((.46,.03),(.50,-.36),-.12),((.46,.03),(.42,-.36),-.05)],[((.12,.26),(.38,.20)),((.14,.26),(.40,.20))],[((.42,.28),(.52,-.78)),((.46,.28),(.60,-.76))])
def withski(f):
    def g(): global FT;FT="ski";f();FT="skate"
    return g
def tow():     # 밧줄을 붙잡고 몸을 뒤로 젖힌 채 끌려감
    man((-.12,0,.80),(-.26,0,1.32),(-.24,0,1.60),[((.18,.56),(.04,.215),0),((.26,.58),(.16,.215),0)],[((.02,1.10),(.34,1.06)),((.08,1.14),(.46,1.08))]);cap((-1.4,-.03,1.05),(1.5,-.03,1.09),.020,"bam")
def grip(m):     # 가까이: 밧줄 없이 꽉 쥔 손 (밧줄은 나중에 뒤로 그림)
    def f():
        global MIT,FT;MIT=m;FT="ski";man((-.12,0,.80),(-.26,0,1.32),(-.24,0,1.60),[((.18,.56),(.04,.215),0),((.26,.58),(.16,.215),0)],[((.02,1.10),(.30,1.055)),((.08,1.14),(.46,1.075))]);MIT=0;FT="skate"
    return f
def towg():
    global MIT,FT;MIT=1;FT="ski";tow();MIT=0;FT="skate"
def walk(k):
    def f():
        a=[((.22,.52),(.42,.14),.35),((-.06,.48),(-.40,.22),-.55)] if k else [((.02,.48),(.02,.075),0),((.20,.56),(-.08,.34),-.5)];b=[((-.22,1.12),(-.08,.92)),((.24,1.14),(.42,1.30))] if k else [((-.04,1.08),(.10,.90)),((.06,1.08),(.24,.98))]
        global FT;FT="shoe";man((0,0,.92),(.06,0,1.42),(.12,0,1.68),a,b);FT="skate"
    return f
def shoe(a,ang,y): c,s=math.cos(ang),math.sin(ang);L=lambda x,z:(a[0]+x*c-z*s,y,a[2]+x*s+z*c);cap(L(-.05,-.03),L(.17,-.045),.045,"bl",.036)
def hand():    # 빨간 소매의 손이 종이를 쥐고 밀어 넣음 (옆에서)
    cap((-1.0,0,.12),(-.42,0,.05),.11,"sw",.085);cap((-.42,0,.05),(-.34,0,.04),.060,"sk",.058);ball((-.22,0,.03),.092,"sk",(1.25,.9,.72));[cap((-.18,-.06+i*.04,.05),(-.04,-.06+i*.04,.035),.024,"sk") for i in range(4)];cap((-.20,-.08,-.02),(-.05,-.07,.0),.026,"sk")
def chair():  # 원점 = 엉덩이 자리
    for y in(-.24,.24): cap((-.22,y,-.13),(.30,y,-.13),.018,"ir");cap((-.22,y,-.13),(-.27,y,.42),.018,"ir");cap((-.25,y,.18),(.24,y,.18),.016,"ir");cap((.24,y,.18),(.28,y,-.13),.016,"ir")
    for i in range(5): box((-.15+i*.10,0,-.115),(.085,.50,.024),"lw")
    for i in range(3): box((-.225-.02*i,0,.06+i*.13),(.022,.50,.095),"lw",-.09)
    cap((-.27,.24,.42),(-.18,.24,1.0),.022,"ir");cap((-.18,.24,1.0),(0,.24,1.35),.022,"ir");cap((0,.24,1.35),(0,.24,2.98),.022,"ir")
def tower():   # 리프트 기둥. 밧줄 높이 z=3.6
    cap((0,.6,-.2),(0,.6,3.95),.085,"ir",.065);cap((0,.6,3.9),(0,-.5,3.9),.05,"ir");[cyl((x,-.2,3.72),.11,.06,"bl") for x in(-.26,.26)];cap((-.36,-.2,3.78),(.36,-.2,3.78),.035,"ir");[cap((-.11,.52,.4+i*.35),(.11,.52,.4+i*.35),.014,"ir") for i in range(9)];cap((0,.6,3.0),(0,-.3,3.85),.03,"ir")
def truck():  # 앞이 +x. 바닥 z=0, 원점은 짐칸 한가운데
    for x in(-.75,2.35): cyl((x,-.80,.40),.40,.17,"bl");cyl((x,-.89,.40),.25,.03,"lw");cyl((x,-.91,.40),.07,.05,"cr")
    box((.95,-.2,.62),(4.7,1.1,.14),"bl");box((-.55,-.62,1.00),(2.10,.10,.52),"gr",0,.03);box((-.55,-.68,1.24),(2.14,.05,.06),"gr");[box((-1.35+i*.40,-.68,.99),(.05,.03,.46),"gr") for i in range(5)]
    box((1.10,-.45,1.10),(1.12,.5,.72),"gr",0,.08);box((1.06,-.45,1.62),(1.00,.5,.62),"gr",0,.13);box((1.02,-.71,1.62),(.60,.02,.38),"gl",0,.04);box((1.02,-.70,1.02),(.80,.02,.60),"gr",0,.05);cap((.72,-.73,1.22),(.84,-.73,1.22),.014,"cr")
    box((2.15,-.45,1.16),(1.20,.45,.44),"gr",0,.13);[box((1.85+i*.10,-.69,1.14),(.03,.02,.24),"bl") for i in range(7)]
    for x,R in((2.35,.52),(-.75,.50)):
        for i in range(12): a=math.radians(12+i*14);b=math.radians(12+(i+1)*14);cap((x+R*math.cos(a),-.80,.42+R*math.sin(a)),(x+R*math.cos(b),-.80,.42+R*math.sin(b)),.045,"gr")
    box((.95,-.86,.52),(1.7,.24,.05),"bl",0,.02);cyl((2.72,-.60,1.12),.13,.0,"cr","X") if 0 else ball((2.70,-.72,1.16),.13,"cr",(1.15,1,1));box((2.95,-.4,.58),(.08,1.1,.12),"cr",0,.03)
    for x in(-1.30,.20): box((x,-.55,2.35),(.12,.12,2.40),"wd")     # 나무틀
    box((-.55,-.55,3.52),(1.75,.14,.14),"wd");cap((-1.28,-.55,2.5),(-.85,-.55,3.48),.05,"wd");cap((.18,-.55,2.5),(-.25,-.55,3.48),.05,"wd");box((-.45,-.95,3.62),(.13,1.0,.12),"wd")
def wheel():
    bpy.ops.mesh.primitive_torus_add(location=(0,0,0),major_radius=.335,minor_radius=.068,major_segments=72);o=add("bl");o.rotation_euler=(math.pi/2,0,0);bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(location=(0,-.03,0),major_radius=.262,minor_radius=.020,major_segments=72);o=add("lw");o.rotation_euler=(math.pi/2,0,0);cyl((0,.05,0),.27,.02,"bl")
    for i in range(10): a=i*math.pi/5;cap((0,-.03,0),(.26*math.cos(a),-.03,.26*math.sin(a)),.021,"lw")
    cyl((0,-.06,0),.07,.06,"cr")
S=dict(towg=(towg,(.05,.90),2.6,1024,1024),tcg=(grip(1),(.02,1.12),1.72,896,1216),tcb=(grip(2),(.02,1.12),1.72,896,1216),tower=(tower,(0,1.9),4.6,512,1024),stski=(withski(stand),(.12,.95),2.4,1024,1024),siski=(withski(sit),(.36,.10),2.8,1024,1024),tow=(withski(tow),(.05,.90),2.6,1024,1024),wa=(walk(0),(.05,.92),2.0,896,896),wb=(walk(1),(.05,.92),2.0,896,896),hand=(hand,(-.45,.05),1.15,896,512),wheel=(wheel,(0,0),.84,512,512),feet=(stand,(.10,.30),.90,896,896),bust=(sit,(.02,.62),1.05,896,896),stand=(stand,(.05,.95),2.1,896,896),fly=(fly,(-.08,.62),2.75,1024,1024),sit=(sit,(.10,.15),2.2,896,896),chair=(chair,(0,1.35),3.6,512,1280),truck=(truck,(.90,1.80),5.0,1344,1024))
VAR=dict(m=dict(sw=(.02,.12,.35),pt=(.03,.03,.035),so=(.03,.03,.035),bt=(.7,.7,.72),hat=(.75,.76,.78),lw=(.02,.25,.35),bam=(.2,.2,.2)),b=dict(sw=(.09,.075,.06),pt=(.09,.075,.06),so=(.09,.075,.06),hat=(.12,.08,.05),gog=(.55,.34,.25)))
if __name__=="__main__":
    for n in sys.argv[1].split(","):
        start();n,_,V_=n.partition(':');[M.__setitem__(k,mat(k+'x',c,.6)) for k,c in VAR.get(V_,{}).items()];f,(x,z),w,a,b=S[n];f();c=bpy.data.cameras.new("c");o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);sc.camera=o;c.type="ORTHO";c.ortho_scale=w;t=math.radians(4);o.location=(x,-30,z+30*math.tan(t));o.rotation_euler=(math.pi/2-t,0,0)
        sc.render.resolution_x,sc.render.resolution_y=a,b;sc.render.filepath=f"g/{n}{V_}.png";bpy.ops.render.render(write_still=True);print(n,"px/m",max(a,b)/w,flush=True)
