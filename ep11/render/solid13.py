"""기어 순서 편 뒤쪽 입체 장면. python solid13.py 이름 나갈폴더 장들(0,5,9 | 0-79) 크기% 샘플 [실]
macro 글자판 훑기 / lever 레버가 한 칸 더 / swap 글자 옮겨 끼우기 / power 엔진 힘이 끊김 / spring 제자리로 돌아오는 기어"""
import bpy,math,sys,os,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import dial as D
from dial import mat,obj,cyl,rod,rad
ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))));FPS=24;FONT=os.path.dirname(os.path.abspath(__file__))+"/NanumSquareB.ttf"
def look(c,p,t,lens=None,f=None,ap=None):
    c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler()
    if lens: c.data.lens=lens
    if f: c.data.dof.focus_distance=f
    if ap: c.data.dof.aperture_fstop=ap
def base(sky=((.05,.045,.04),(.62,.72,.85)),pw=.55):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes["Background"];tc=nt.nodes.new("ShaderNodeTexCoord");sp=nt.nodes.new("ShaderNodeSeparateXYZ");cr=nt.nodes.new("ShaderNodeValToRGB");mr=nt.nodes.new("ShaderNodeMapRange");mr.inputs[1].default_value=-1
    nt.links.new(tc.outputs["Generated"],sp.inputs[0]);nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=.36;e[0].color=(*sky[0],1);e[1].position=.62;e[1].color=(*sky[1],1);nt.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=pw
    C=bpy.data.cameras.new("c");cam=bpy.data.objects.new("c",C);bpy.context.collection.objects.link(cam);S.camera=cam;C.sensor_fit="VERTICAL";C.sensor_height=36;C.dof.use_dof=True;return S,cam
def area(loc,to,sz,pw,col=(1,1,1)):
    L=bpy.data.lights.new("a","AREA");L.size=sz;L.energy=pw;L.color=col;o=bpy.data.objects.new("a",L);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
def box(x0,y0,z0,x1,y1,z1,m,bev=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));o=bpy.context.object;o.scale=(x1-x0,y1-y0,z1-z0);bpy.ops.object.transform_apply(location=False,scale=True);o.data.materials.append(m)
    if bev: d=o.modifiers.new("b","BEVEL");d.width=bev;d.segments=4;d.limit_method="ANGLE";bpy.ops.object.shade_smooth_by_angle(angle=rad(35))
    return o
def txt(s,loc,size,m,rot=(90,0,0),ex=.012,par=None):
    t=bpy.data.curves.new("t","FONT");t.body=s;t.font=bpy.data.fonts.load(FONT,check_existing=True);t.size=size;t.align_x=t.align_y="CENTER";t.extrude=ex;t.bevel_depth=.004;o=bpy.data.objects.new("t",t);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=[rad(a) for a in rot];o.data.materials.append(m)
    if par: o.parent=par
    return o
def cx(r,x0,x1,m,y=0,z=0,bev=.02,n=96):
    """x축으로 누운 원통"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=x1-x0,location=((x0+x1)/2,y,z),rotation=(0,rad(90),0));o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.transform_apply(location=False,rotation=True);bpy.ops.object.shade_smooth_by_angle(angle=rad(35))
    if bev: d=o.modifiers.new("b","BEVEL");d.width=bev;d.segments=3;d.limit_method="ANGLE"
    return o
def P2(S,cam,p): bpy.context.view_layer.update();v=w2c(S,cam,Vector(p));return [round(v.x*1080,1),round((1-v.y)*1920,1)]
def setup(S,pct,smp,thr,tr): D.setup(S,pct,smp,thr);S.render.film_transparent=tr
# ── 3번: 글자판을 비스듬히 훑어 맨 끝 L, R로. 0~43 훑기, 44 L만 켬, 45 둘 다 켬
def macro():
    S,cam=D.build("PNDLR",0,"",wheel=False);st={"lit":""}
    def go(f):
        lit="" if f<44 else "L" if f==44 else "LR"
        if lit!=st["lit"]: nonlocal_build(lit)
        k=ss(min(f,43)/43);a=rad(D.ANG(.0+3.5*k));t=(1.0*math.cos(a),-.06,1.0*math.sin(a));c=S.camera
        look(c,(t[0]-1.15+1.9*k*.55,-2.25+.25*k,t[2]-.95+.35*k),(t[0]+.02,t[1],t[2]-.02),58,2.6,.9);c.rotation_euler.rotate_axis("Z",rad(-10+4*k))
        return {"L":P2(S,c,(1.04*math.cos(rad(72)),-.09,1.04*math.sin(rad(72)))),"R":P2(S,c,(1.04*math.cos(rad(54)),-.09,1.04*math.sin(rad(54))))}
    def nonlocal_build(l):
        nonlocal S
        S,_=D.build("PNDLR",0,l,wheel=False);setup(S,*ARG,True);st["lit"]=l
    return (lambda:S),go,True
# ── 4번: 레버 가까이. D에서 L을 지나 R까지
def leverpos(t): return 2+1.0*ss(t,.25,.60)+1.0*ss(t,.86,1.06)+.03*math.exp(-14*max(0,t-1.06))*math.sin(max(0,t-1.06)*70)*(t>1.06)
def lever():
    st={}
    def go(f):
        p=leverpos(f/FPS);lit="L" if 2.8<p<3.25 else "R" if p>3.75 else "";S,cam=D.build("PNDLR",p,lit,wheel=False);setup(S,*ARG,True);st["S"]=S;l=rad(D.LEV(p));look(cam,(1.5,-5.6,-.15),(.50,0,.28),62,5.7,1.6);return {"k":P2(S,cam,(1.08*math.cos(l),-.37,1.08*math.sin(l))),"o":P2(S,cam,(.45*math.cos(l),-.06,.45*math.sin(l)))}
    return (lambda:st["S"]),go,True
# ── 7번: 작업대 위 글자 타일. R을 뽑아 P 옆으로, 나머지는 한 칸씩 밀림
def swap():
    """세로 레일. 위에서부터 P N D L R → P R N D L"""
    S,cam=base(((.10,.07,.05),(.85,.78,.66)),.42);iv=mat("iv",(.80,.72,.55),.32,0,0,.02,.6);ink=mat("ink",(.03,.03,.035),.45);brass=mat("brass",(.62,.38,.12),.22,1.);wood=mat("wd",(.16,.065,.025),.5,0,0,.15);org=mat("org",(.80,.12,.01),.35,0,.06,0,.6);grn=mat("grn",(.015,.30,.10),.35,0,.03,0,.6);gry=mat("gry",(.16,.20,.25),.35,0,.0,0,.6);felt=mat("felt",(.02,.04,.036),.9)
    box(-.66,-2.75,-.20,.66,2.75,.0,wood,.05);box(-.47,-2.55,-.02,.47,2.55,.03,felt,.01)
    for x in(-.53,.53): box(x-.045,-2.55,-.02,x+.045,2.55,.13,brass,.02)
    T={}
    for i,c in enumerate("PNDLR"):
        m={"R":org,"N":gry,"D":grn,"L":grn}.get(c,iv);e=box(-.43,-.43,.0,.43,.43,.20,m,.06);txt(c,(0,0,.205),.66,iv if c!="P" else ink,(0,0,0),.02,e);T[c]=e
    Y=lambda i:1.96-.98*i
    def go(f):
        t=f/FPS;u=ss(t,.10,.50);v=ss(t,.50,1.15);w=ss(t,1.18,1.42);q=max(0,t-1.42);s=ss(t,.55,1.10)
        for i,c in enumerate("PNDL"): T[c].location=(0,Y(i)-(.98*s if i else 0)+(.03*math.exp(-9*q)*math.sin(34*q) if c=="P" and q else 0),.03)
        T["R"].location=(1.05*math.sin(math.pi*v)**.8 if 0<v<1 else 0,Y(4)+(Y(1)-Y(4))*v,.03+1.05*(u-w)+.02*math.exp(-9*q)*abs(math.sin(30*q)));T["R"].rotation_euler=(rad(-14*math.sin(math.pi*v)),rad(20*(u-w)),rad(-10*math.sin(2*math.pi*v)))
        k=ss(t,1.5,3.2);look(cam,(-1.5+.9*ss(t,0,1.5)-.1*k,-3.9+.3*k,8.2-.9*k),(.16*(1-k),-.12+.55*k,.1),52,9.0-1.0*k,2.6);return {c:P2(S,cam,T[c].location+Vector((.50,0,.2))) for c in "PRNDL"}
    area((-3,2.5,5),(0,0,0),1.4,330,(1,.88,.70));area((4,-2,3),(0,0,0),2,90,(.70,.84,1));return (lambda:S),go,True
# ── 8번: 엔진과 바퀴 사이 판이 벌어져 힘이 끊김
def ptime(t): return ss(t,1.85,2.15)
def power():
    S,cam=base(((.03,.035,.045),(.42,.52,.66)),.6);st=mat("st",(.60,.62,.65),.25,1.);dk=mat("dk",(.10,.11,.13),.4,.6);cast=mat("cast",(.24,.29,.32),.45,.4,0,.25);hot=mat("hot",(1.,.42,.05),.35,.0,1.5);hot2=mat("hot2",(1.,.42,.05),.35,.0,1.5);rub=mat("rub",(.022,.022,.024),.75,0,0,.3);wh=mat("wh",(.80,.77,.70),.4);mint=mat("mt",(.22,.50,.38),.3,0,0,0,.7);cu=mat("cu",(.60,.32,.16),.4,.7);fl=mat("fl",(.10,.115,.135),.55)
    box(-9,-5,-1.56,9,7,-1.45,fl,0)
    # 엔진: 몸통, 덮개, 네 기둥이 오르내림
    box(-3.9,-.62,-.75,-1.75,.62,.30,cast,.08);box(-3.9,-.70,-.95,-1.75,.70,-.70,cast,.05);pis=[]
    for i in range(4): cz=-3.60+.52*i;cyl_=cz;bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.20,depth=.5,location=(cz,-.05,.45));o=bpy.context.object;o.data.materials.append(st);bpy.ops.object.shade_smooth_by_angle(angle=rad(35));d=o.modifiers.new("b","BEVEL");d.width=.03;d.segments=3;d.limit_method="ANGLE";pis.append(o)
    A=bpy.data.objects.new("A",None);B=bpy.data.objects.new("B",None);[bpy.context.collection.objects.link(q) for q in(A,B)]
    def grp(o,p): o.parent=p;return o
    grp(cx(.13,-1.8,-.55,hot),A);grp(cx(.62,-1.62,-1.45,dk),A)
    for i in range(10): a=rad(36*i);grp(cx(.045,-1.44,-1.38,st,.48*math.cos(a),.48*math.sin(a),.008,24),A)
    # 이쪽 판 셋은 엔진, 저쪽 판 셋은 바퀴에 물림
    grp(cx(.80,-.62,-.50,st),A);DA=[grp(cx(.74,0,.05,cu,bev=.008),A) for _ in range(1)];grp(cx(.13,.30,2.55,hot2),B);DB=bpy.data.objects.new("DB",None);bpy.context.collection.objects.link(DB);DB.parent=B;grp(cx(.74,-.44,-.38,cu,bev=.008),DB);grp(cx(.80,-.38,-.24,st),DB);grp(cx(.26,-.24,.42,dk),DB)
    for pl,g,xx in((A,A,-.56),(DB,DB,-.31)):
        for i in range(6): a=rad(60*i+10);grp(box(xx-.075,.74*math.cos(a)-.07,.74*math.sin(a)-.07,xx+.075,.74*math.cos(a)+.07,.74*math.sin(a)+.07,hot if pl is A else dk,.02),g)
    DA[0].location.x=-.475
    # 바퀴
    t=bpy.ops.mesh.primitive_torus_add(major_radius=1.02,minor_radius=.36,major_segments=128,minor_segments=40,location=(2.75,0,0),rotation=(0,rad(90),0));o=bpy.context.object;o.data.materials.append(rub);bpy.ops.object.shade_smooth();grp(o,B)
    grp(cx(.80,2.50,2.92,mint,bev=.06),B);grp(cx(.34,2.40,2.56,st,bev=.05),B)
    for i in range(5): a=rad(72*i);grp(cx(.06,2.42,2.52,st,.55*math.cos(a),.55*math.sin(a),.015,24),B)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.02,minor_radius=.30,major_segments=128,minor_segments=24,location=(2.70,0,0),rotation=(0,rad(90),0));o=bpy.context.object;o.scale=(1,1,1);o.data.materials.append(wh);bpy.ops.object.shade_smooth();o.hide_render=True
    for i in range(36): a=rad(10*i);e=box(2.5,1.34*math.cos(a)-.05,1.34*math.sin(a)-.05,3.0,1.34*math.cos(a)+.05,1.34*math.sin(a)+.05,rub,.02);e.rotation_euler=(a,0,0);grp(e,B)
    bh=hot2.node_tree.nodes["Principled BSDF"];area((-3,-4,5),(0,0,0),2,520,(1,.94,.86));area((4,-3,3),(1,0,0),2,260,(.72,.85,1));area((0,4,4),(0,0,0),3,260,(1,.8,.6))
    def go(f):
        t=f/FPS;o=ptime(t);a=t*7.5;tt=min(t,1.95);b=tt*7.5+(3.2*(1-math.exp(-2.3*(t-1.95))) if t>1.95 else 0);A.rotation_euler=(a,0,0);B.rotation_euler=(b,0,0);DB.location=(.52*o,0,0)
        for i,p in enumerate(pis): p.location.z=.42+.13*math.sin(a*2+i*math.pi*[0,1,1,0][i]+(0 if i in(0,3) else math.pi))
        bh.inputs["Emission Strength"].default_value=1.5*(1-o);c=(1-o);col=(.60*o+1*c,.62*o+.42*c,.65*o+.05*c,1);bh.inputs["Base Color"].default_value=col
        k=ss(t,0,4.9);look(cam,(-3.7+1.5*k,-8.6+.1*k,4.3-.7*k),(-.05,0,.95),40,9.6,4);return {"e":P2(S,cam,(-2.8,0,1.0)),"w":P2(S,cam,(2.75,0,1.5)),"g":P2(S,cam,(-.25,0,1.0))}
    return (lambda:S),go,True
# ── 10번 앞: 밀어도 가운데로 돌아오는 요즘 기어
def sp(t):
    """-1 앞으로 밀기 ~ 0 제자리. 두 번 밀고 놓는다"""
    r=0
    for a in(.30,1.75):
        b=a+.62
        if t>=a: r-=ss(t,a,a+.26) if t<b else math.exp(-9*(t-b))*math.cos(30*(t-b))
    return r
def spring():
    S,cam=base(((.02,.025,.035),(.34,.46,.62)),.5);blk=mat("blk",(.014,.015,.018),.16,0,0,0,.9);lea=mat("lea",(.03,.028,.027),.55,0,0,.5);al=mat("al",(.70,.72,.75),.25,1.);_g=mat("gl",(.30,.68,1.),.4,0,3.);off=mat("of",(.45,.48,.52),.5,0,.1)
    box(-1.55,-2.6,-.25,1.55,2.6,0,blk,.12);box(-1.9,-2.9,-.45,-1.5,2.9,.12,lea,.12);box(1.5,-2.9,-.45,1.9,2.9,.12,lea,.12);box(-.62,-.95,-.02,.62,.95,.035,al,.03);box(-.52,-.85,.0,.52,.85,.045,lea,.02);Ls=[txt(c,(1.02,1.05-.70*i,.012),.34,off,(0,0,0),.006) for i,c in enumerate("PRND")]
    R=bpy.data.objects.new("R",None);bpy.context.collection.objects.link(R);R.location=(0,0,-.35)
    bpy.ops.mesh.primitive_cone_add(vertices=96,radius1=.30,radius2=.17,depth=.75,location=(0,0,.70));o=bpy.context.object;o.data.materials.append(lea);bpy.ops.object.shade_smooth();o.parent=R
    k=box(-.30,-.25,1.0,.30,.27,1.85,blk,.19);k.modifiers["b"].segments=10;k.parent=R;q=box(-.305,-.10,1.30,.305,.12,1.52,al,.06);q.parent=R;q=box(-.16,-.14,1.83,.16,.16,1.865,al,.03);q.parent=R
    area((-3,-2,5),(0,0,0),1.8,300,(1,.95,.9));area((3.5,2.5,3),(0,0,.5),1.5,240,(.55,.75,1));area((0,4,1.5),(0,0,.5),2.5,120,(.5,.7,1))
    def go(f):
        t=f/FPS;R.rotation_euler=(rad(20*sp(t)),0,0);k=ss(t,0,3.3);look(cam,(-1.9+1.5*k,-6.0+.2*k,4.3),(.25,.02,.62),50,7.3,2.);return {"k":P2(S,cam,(0,0,1.75)),"top":P2(S,cam,(0,.6,1.75))}
    return (lambda:S),go,True
if __name__=="__main__":
    n,o,fr=sys.argv[1:4];ARG=(int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6]) if len(sys.argv)>6 else 4);os.makedirs(o,exist_ok=True);S,go,tr=globals()[n]();J={}
    if n!="lever": setup(S(),*ARG,True)
    F=[int(x) for x in fr.split(",")] if "-" not in fr else list(range(int(fr.split("-")[0]),int(fr.split("-")[1])+1))
    for f in F:
        if os.path.exists(f"{o}/{f:04d}.png"): continue
        J[f]=go(f);S().render.filepath=f"{o}/{f:04d}.png";bpy.ops.render.render(write_still=True);json.dump(J[f],open(f"{o}/{f:04d}.json","w"))
