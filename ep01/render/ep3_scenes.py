"""비행기 창문 편(새 화풍) 장면. 각 장면은 u(0~1)를 받아 그 순간을 만든다.
python ep3_scenes.py 폴더 --shots 창,비행,부풂 [--u .5 --size 360x640 --spp 6]"""
import sys,os,math,argparse,time,warnings,numpy as np;warnings.filterwarnings("ignore");H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
import bpy,bmesh,clean3d as C,ep2_model as E,burst_tank as B
from mathutils import Vector as V,Matrix
R=E.R;PI=math.pi;sm=B.sm;mix=lambda a,b,u:np.array(a)*(1-u)+np.array(b)*u
SQ=(.40,.42,.055);RD=(.285,.42,.135)
def start(exp=0.):
    s=C.reset();s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=exp;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.adaptive_threshold=.05;return s,E.mats()
def alu(o,rust=.10):
    """껍질을 새 비행기 알루미늄으로: 자리(z)로 파란 줄을 칠해 구멍을 뚫어도 어긋나지 않는다"""
    m=o.data.materials[0];B.metal(m);n=m.node_tree.nodes;l=m.node_tree.links;r=[x for x in n if x.type=="VALTORGB"]
    for k,q in enumerate(r[:3]):
        for e in q.color_ramp.elements: b=.40<e.position<.46;e.color=[(.004,.018,.085,1) if b else (.60,.61,.62,1),(.3,.3,.3,1),(0,0,0,1) if b else (.92,.92,.92,1)][k]
    r[3].color_ramp.elements[1].color=(rust,)*3+(1,)
    a=[x for x in n if x.type=="ATTRIBUTE"][0];g=n.new("ShaderNodeNewGeometry");x=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Position"],x.inputs[0]);[l.new(x.outputs[2],k.to_socket) for k in list(a.outputs["Fac"].links)]
def dusk(sun=(-6,-5,1.6),p=5.,seed=2.,top=(.010,.030,.095),low=(.30,.16,.13),fill=.75,cs=1.6): C.day(top=top,low=low,sun=sun,power=p,cscale=cs,seed=seed,cloud=.30,warm=(1.,.66,.40),fill=fill)
def hall(M,key=(-4,-5,6),e=2600):
    """어두운 시험장: 한 줄기 빛, 뒤는 어둠"""
    B.FOG=(.010,.016,.026);f=C.mat("시험장바닥",(.10,.11,.12),.32,var=.10,bump=.12,bscale=9);w=C.mat("시험장벽",(.10,.12,.14),.8,var=.12)
    C.prism("바닥판",[(-40,-30),(40,-30),(40,30),(-40,30)],-2.35,-2.3,f);C.prism("벽",[(-40,-3),(40,-3),(40,14),(-40,14)],8,8.2,w,lambda u,v,d:(u,d,v))
    for x in np.arange(-24,25,4): C.prism("벽기둥",[(-.25,-2.3),(.25,-2.3),(.25,14),(-.25,14)],7.6,8.,w,lambda u,v,d,x=x:(x+u,d,v));C.tube("등",[(x+1.2,7.7,5.2),(x+2.8,7.7,5.2)],.05,C.mat("등빛",(1.,.72,.42),emit=14.,var=0.))
    w=bpy.data.worlds.new("w");bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.03,.05,.08,1);b.inputs[1].default_value=.6
    C.light("AREA",key,e,(1.,.80,.58),1.6);C.light("AREA",(6,3,5),1100,(.40,.66,1.),3.)
def haze(k=.03):
    for m in bpy.data.materials:
        if m.users and m.node_tree and any(x.type=="OUTPUT_MATERIAL" and x.inputs[0].links for x in m.node_tree.nodes): B.fog(m,k)
def caps(M,x):
    for q in(-x,x): C.surf("막음",lambda u,v:(q+(.5 if q>0 else -.5)*math.cos(u*PI/2),-R*math.sin(u*PI/2)*math.cos(2*PI*v),R*math.sin(u*PI/2)*math.sin(2*PI*v)),20,96,M["alu"],cv=True)
def cradle(M,xs=(-2.3,0,2.3),col=(.62,.20,.03)):
    o=C.mat("받침",col,.42,coat=.3,var=.06,bump=.1)
    for x in xs:
        P=[(-1.5,-2.3),(1.5,-2.3)]+[(1.56*math.sin(t),-1.56*math.cos(t)) for t in np.linspace(1.05,-1.05,30)];C.prism("받침대",P,-.09,.09,o,lambda u,v,d,x=x:(x+d,u,v),.015)
def digits(txt,loc,size,col,e=6.,rot=(PI/2,0,0)):
    c=bpy.data.curves.new("숫자","FONT");c.body=txt;c.size=size;c.align_x="CENTER";c.align_y="CENTER";c.extrude=.01
    f=next((p for p in("/usr/share/fonts/truetype/nanum/NanumSquareB.ttf",H+"/NanumSquareB.ttf") if os.path.exists(p)),None)
    if f: c.font=bpy.data.fonts.load(f)
    o=bpy.data.objects.new("숫자",c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;c.materials.append(C.mat("숫자빛",col,emit=e,var=0.));return o
# ---- 장면 ----
W=[0.]   # 장면 안에서 흐른 시간 비율(카메라용)
def s_window(u,rev=False):
    """0번: 둥근 창 -> 네모 창 / 15번(rev): 네모 창 -> 둥근 창"""
    s,M=start(.1);M['glass']=C.mat('유리',(.55,.26,.09),.08,coat=1.,emit=.55,var=0.);k=float(sm(.42,.62,u));k=1-k if rev else k;w=tuple(mix(RD,SQ,k));o,_=E.hull(M,-2.4,2.4,w,a=(-1.2,1.75),wins=[-1.12,0.,1.12],thick=.012);alu(o,.04);dusk();q=1-(1-u)**1.8
    if rev:
        g=1-float(sm(.66,.76,W[0]));m=C.glow("붉은점",(1.,.03,.005),1.3*g*(1+.8*float(sm(.60,.68,W[0]))),.85*g+.001,rim=False);j=.026*(1+1.6*float(sm(.64,.76,W[0])))
        for sx in(-1,1):
            for sy in(-1,1): p=B.hu(sx*.185,sy*.195+.0,.02);C.surf("붉은점",lambda a,b:tuple(p+j*np.array((math.sin(PI*a)*math.cos(2*PI*b),math.sin(PI*a)*math.sin(2*PI*b),math.cos(PI*a)))),10,16,m,cv=True)
        w=W[0];C.cam(tuple(mix((1.0,-3.1,.80),(-.75,-2.45,.42),w)),(0,-1.48,.32),46)
    else: C.cam(tuple(mix((-.32,-2.35,.40),(-1.25,-3.35,.80),q)),tuple(mix((0,-1.5,.31),(.12,-1.45,.33),q)),42)
def s_fly(u):
    s,M=start(.15);E.jet(M);dusk((-8,-7,4),7.,1.3,cs=1.5,top=(.008,.04,.15),low=(.11,.16,.27));C.cam(tuple(mix((-31,-9,-4.),(-24,-19,5.5),u)),tuple(mix((-6,-1,.2),(-3.8,-1.5,-.2),u)),40,roll=.42-.75*u)
def s_swell(u,water=False,near=False):
    """몸통이 비치며 속에 공기가 차고 부푼다(움직임은 크게 과장)"""
    s,M=start(.1);k=float(sm(.25,.8,u)) if not water else .5-.5*math.cos(u*2*PI*3);B.FOG=(.01,.03,.06);g=C.glow("껍질빛",(.12,.45,.9),.7,.10);F=lambda r:(lambda a,b:(-3.4+6.8*a,-(r*(1+.13*k*math.sin(PI*a)**.5))*math.cos(2*PI*b),(r*(1+.13*k*math.sin(PI*a)**.5))*math.sin(2*PI*b)));C.surf("비친껍질",F(R),40,96,g,cv=True)
    for x in np.arange(-3.06,3.2,.51): r=R*(1+.13*k*math.sin(PI*(x+3.4)/6.8)**.5)-.02;C.tube("뼈대",[(x,-r*math.cos(t),r*math.sin(t)) for t in np.linspace(0,2*PI,72)],.022,M["alud"],2)
    rg=np.random.default_rng(2);ka=float(sm(0,.32,u)) if not water else k;n=int(150+2050*ka);x=rg.uniform(-3.2,3.2,2200)[:n];r=R*(1+.13*k)*.93*np.sqrt(rg.random(2200)[:n]);t=rg.uniform(0,2*PI,2200)[:n]+u*2;c=B.cloud("공기",C.mat("공기알",(.20,.62,1.),emit=1.1,var=0.));B.setc(c,np.c_[x,r*np.cos(t),r*np.sin(t)],np.full(n,.016))
    ar=C.mat("화살",(1.,.26,.02),emit=1.1,var=0.)
    for a in np.linspace(-.6,3.7,9):
        for x in(-1.9,0,1.9):
            r=R*(1+.13*k)+.10;L=.12+.34*k;d=np.array((0,-math.cos(a),math.sin(a)));p=np.array((x,0,0));C.tube("화살",[tuple(p+d*r),tuple(p+d*(r+L))],.022,ar,2);z=C.surf("화살촉",lambda A,Q:tuple(p+d*(r+L+.13*(1-A))+.06*A*(np.array((1,0,0))*math.cos(2*PI*Q)+np.array((0,math.sin(a),math.cos(a)))*math.sin(2*PI*Q))),4,16,ar,cv=True)
    if water:
        digits(f"{int(1230+1830*u):,}",(0,-.6,2.75),.85,(.40,.75,1.),1.6)
        for x in(-1,1): C.tube("호스",[(x*3.4,0,0),(x*4.3,-.3,-.3),(x*4.7,-.6,-1.4),(x*5.2,-1.,-3.)],.12,M["rub"],4)
    dusk((-6,-5,4),2.2,4.,low=(.10,.20,.36),fill=.35);w=min(1.,W[0]/.72);q=w*w*(3-2*w);C.cam(*((tuple(mix((-3.3,-3.5,.35),(-5.6,-8.4,1.4),q)),tuple(mix((.6,-.3,.25),(0,0,0),q)),36) if near else (tuple(mix((-7.8,-6.6,3.0),(-5.6,-8.4,1.4),u)),(0,0,.55 if water else 0),36)))
def s_radar(u,two=False):
    """점 하나가 꺼진다. 사고 모습은 그리지 않는다"""
    s,M=start(0.);g=C.mat("초록",(.05,1.,.35),emit=2.2,var=0.);d=C.mat("화면",(.002,.012,.008),.12,coat=1.,var=0.);C.prism("판",[(2.2*math.cos(t),2.2*math.sin(t)) for t in np.linspace(0,2*PI,96)[:-1]],-.05,0,d);C.ring("테",[(2.42*math.cos(t),2.42*math.sin(t)) for t in np.linspace(0,2*PI,96)[:-1]],[(2.2*math.cos(t),2.2*math.sin(t)) for t in np.linspace(0,2*PI,96)[:-1]],-.2,.12,M["alud"],None,.03)
    for r in(.55,1.1,1.65,2.17): C.tube("고리",[(r*math.cos(t),r*math.sin(t),.004) for t in np.linspace(0,2*PI,90)],.005,g,1)
    for a in(0,PI/2): C.tube("줄",[(-2.17*math.cos(a),-2.17*math.sin(a),.004),(2.17*math.cos(a),2.17*math.sin(a),.004)],.004,g,1)
    a0=-2*PI*u*1.6+2.2
    for i in range(46):
        a=a0+i*.022;m=C.glow("빛줄기",(.05,1.,.35),1.0*(1-i/46)**2,.55*(1-i/46)**1.5+.001,rim=False);C.prism("빛줄기",[(0,0),(2.16*math.cos(a),2.16*math.sin(a)),(2.16*math.cos(a+.023),2.16*math.sin(a+.023))],.006,.007,m)
    P=[np.array(((-1.3+1.1*x,-.75+1.0*x+.2*math.sin(x*3),.012) if not two else (1.35-1.05*x,-.9+.95*x+.15*math.sin(x*3),.012))) for x in np.linspace(0,1,40)];k=min(u/.55,1.);j=max(2,int(k*39));al=1. if u<.55 else max(0.,1-(u-.55)/.10)*(1 if int(u*90)%2 else .4);C.tube("길",[tuple(p) for p in P[:j]],.007,C.mat("길빛",(.9,.55,.1),emit=1.4,var=0.),1)
    if al>.01: C.surf("점",lambda a,b:tuple(P[j-1]+.055*np.array((math.sin(PI*a)*math.cos(2*PI*b),math.sin(PI*a)*math.sin(2*PI*b),.4*math.cos(PI*a)))),10,20,C.mat("점빛",(1.,.75,.3),emit=16*al,var=0.),cv=True)
    else:
        t=(u-.65)/.35
        for q in(.0,.33): r=.06+.55*((t+q)%1);C.tube("꺼짐",[(P[-1][0]+r*math.cos(z),P[-1][1]+r*math.sin(z),.01) for z in np.linspace(0,2*PI,60)],.008,C.mat("꺼짐빛",(1.,.10,.05),emit=5*(1-(t+q)%1),var=0.),1)
    w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.01,.015,.02,1);C.light("AREA",(-4,3,4),90,(.6,.8,1.),2.);C.cam(tuple(mix((.6 if two else -.6,-3.6,3.4),(.35 if two else -.35,-1.5,2.3),u)),tuple(mix((-.1,0,0),P[-1],float(sm(.1,.9,u)))),40,roll=.05)
def s_test(u,again=False):
    """회사 시험장: 횟수가 만을 넘어 만 육천까지"""
    s,M=start(.25);o,_=E.hull(M,-3.4,3.4,SQ,thick=.012);alu(o,.05);caps(M,3.4);cradle(M);hall(M)
    for x in(-1,1): C.tube("호스",[(x*3.7,-.2,-.2),(x*4.4,-.5,-.7),(x*4.7,-1.,-1.7),(x*4.5,-1.8,-2.22),(x*3.6,-6.,-2.22)],.08,M["rub"],4)
    for q in [q for q in bpy.data.objects if q.name.startswith('등')]: q.location.z+=40 if again else 1.5
    if 1: n=16000 if again else int(16000*u**1.0);digits(f"{n:,}",(0,-1.2,2.75),.95,(1.,.34,.04) if n>=10000 else (.45,.70,1.),1.6)
    haze(.024);C.cam(*((tuple(mix((-6.6,-9.2,2.2),(-3.6,-9.8,1.0),u)),(0,-.2,.45),34) if not again else (tuple(mix((3.6,-9.6,.9),(-1.2,-8.0,.5),u)),(0,-.2,.85),34)))
def s_fill(u):
    """물이 차오르며 몸통이 잠긴다"""
    s,M=start(.25);o,_=E.hull(M,-3.4,3.4,SQ,thick=.012);alu(o,.10);caps(M,3.4);cradle(M,col=(.14,.15,.16));hall(M,(-4,-5,7),3400);k=C.mat("수조",(.12,.15,.17),.45,metal=.5,var=.08);z=-2.25+4.4*float(sm(.02,.92,u))
    C.prism("수조뒤",[(-5,-2.3),(5,-2.3),(5,2.7),(-5,2.7)],2.6,2.8,k,lambda a,b,d:(a,d,b),.02);[C.prism("수조옆",[(-2.8,-2.3),(2.8,-2.3),(2.8,2.7),(-2.8,2.7)],x-.1,x+.1,k,lambda a,b,d:(d,a,b),.02) for x in(-5,5)];[C.tube("수조테",[(-5,-2.8,q),(5,-2.8,q)],.07,k,3) for q in(-2.25,2.7)]
    w=C.water("물",(.26,.66,.74),.10,.35);bm=bmesh.new();N,Q=90,46;T=[[bm.verts.new((-4.9+9.8*i/(N-1),-2.75+5.3*j/(Q-1),z+.035*math.sin(i*.27+u*30)*math.cos(j*.23-u*22)+.018*math.sin(i*.5-u*41+j*.6))) for j in range(Q)] for i in range(N)];[bm.faces.new((T[i][j],T[i+1][j],T[i+1][j+1],T[i][j+1])) for i in range(N-1) for j in range(Q-1)];b=[bm.verts.new((-4.9+9.8*i/(N-1),-2.75,-2.28)) for i in range(N)];[bm.faces.new((b[i],b[i+1],T[i+1][0],T[i][0])) for i in range(N-1)];C.link("물",bm,w)
    wm=C.mat("물줄기",(.75,.92,.95),.1,emit=.25,trans=.5,var=0.);rg=np.random.default_rng(int(u*1000));P=[]
    for x in(-4.2,4.2):
        C.tube("관",[(x,2.7,3.4),(x,1.9,3.4),(x,1.5,3.15)],.16,k,4);t=np.linspace(0,1,1400);y=1.5-.9*t+rg.normal(0,.05+.05*t,1400);zz=3.1-(5.4*t**1.7);P.append(np.c_[np.full(1400,x)+rg.normal(0,.05+.05*t,1400),y,zz]);P.append(np.c_[x+rg.normal(0,.5,700),.8+rg.normal(0,.5,700),z+np.abs(rg.normal(0,.10,700))])
    P=np.vstack(P);P=P[P[:,2]>z-.35];c=B.cloud("물알",B.bubble("물알",.5,.5));B.setc(c,P,rg.uniform(.012,.045,len(P)));haze(.02);C.cam(tuple(mix((-7.2,-8.6,3.9),(-4.6,-8.8,2.4),u)),(0,0,-.05),34)
def s_repair(u):
    """의심 가는 곳을 모조리 고친다: 고친 자리마다 불이 켜진다"""
    s,M=start(.3);E.jet(M);B.FOG=(.010,.016,.026);f=C.mat("격납고바닥",(.10,.11,.12),.22,var=.10,bump=.08,bscale=5);C.prism("바닥",[(-90,-70),(90,-70),(90,60),(-90,60)],-3.5,-3.4,f);w=C.mat("격납고벽",(.09,.11,.13),.8,var=.1);C.prism("벽",[(-90,-4),(90,-4),(90,40),(-90,40)],26,26.4,w,lambda a,b,d:(a,d,b))
    for x in np.arange(-60,61,9): C.prism("벽기둥",[(-.5,-3.4),(.5,-3.4),(.5,40),(-.5,40)],25,26,w,lambda a,b,d,x=x:(x+a,d,b));C.tube("등",[(x+3,24.8,13),(x+6,24.8,13)],.14,C.mat("등빛",(1.,.70,.40),emit=10.,var=0.))
    for x,q in((-9.5,1.2),(-1.5,1.6),(5.,1.2)): C.prism("받침대",[(-q,-3.4),(q,-3.4),(q*.62,-1.25),(-q*.62,-1.25)],-.16,.16,C.mat("받침",(.62,.20,.03),.42),lambda a,b,d,x=x:(x+d,a,b),.03)
    P=[(-3.6,-2.0,-.68),(-3.1,-3.2,-.68),(.6,-9.,-.05),(11.9,-3.4,1.1),(13.2,0,4.),(-12.3,-1.0,.35),(3.5,-1.5,.2)]
    for i,p in enumerate(P):
        k=float(sm(.08+i*.10,.14+i*.10,u))
        if k<=0: continue
        g=C.mat("고친빛",(.03,1.,.32),emit=2.4*k,var=0.);r=1.05+.9*(1-k);C.tube("고친고리",[(p[0]+r*math.cos(t),p[1]-.9,p[2]+r*math.sin(t)) for t in np.linspace(0,2*PI,48)],.085,g,2);C.tube("고친표",[(p[0]-.5,p[1]-.92,p[2]+.04),(p[0]-.12,p[1]-.92,p[2]-.38),(p[0]+.58,p[1]-.92,p[2]+.48)],.11,g,2);C.light("POINT",(p[0],p[1]-1.6,p[2]),60*k,(.2,1.,.5),.3)
    w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.03,.05,.08,1);b.inputs[1].default_value=.6;C.light("AREA",(-16,-20,17),16000,(1.,.80,.58),5.);C.light("AREA",(18,8,14),7000,(.40,.66,1.),8.);haze(.008);C.cam(tuple(mix((-29,-18,2.6),(-19,-27,7.),u)),tuple(mix((-4.5,0,0),(-1.,0,.2),u)),36)
def s_balloon(u):
    """공기와 물의 차이: 공기 풍선은 펑, 물 풍선은 주르륵"""
    s,M=start(.2);B.FOG=(.01,.016,.026);f=C.mat("바닥",(.07,.08,.10),.25,var=.05);C.prism("바닥",[(-20,-20),(20,-20),(20,20),(-20,20)],-1.6,-1.55,f);rg=np.random.default_rng(4);k=u-.45;b_=max(k,0)/.55;h={}
    for z,nm,col in((.95,"공기",(.85,.10,.03)),(-.62,"물",(.02,.22,.60))):
        m=C.mat("풍선"+nm,col,.16,coat=1.,trans=.12,var=0.);rr=.62+.10*float(sm(0,.45,u));sph=lambda a,b,q=1.:np.array((math.sin(PI*a)*math.cos(2*PI*b)*rr*q,math.sin(PI*a)*math.sin(2*PI*b)*rr*q,z+math.cos(PI*a)*rr*1.12*q))
        if k<0: C.surf("풍선"+nm,lambda a,b:tuple(sph(a,b)),40,64,m,cv=True);C.tube("바늘",[(1.9-2.4*u,-.1,z+.1),(3.2-2.4*u,-.3,z+.25)],.018,M["alud"],3);continue
        if nm=="공기":   # 조각이 사방으로
            for i in range(44):
                a,b=rg.uniform(.1,.9),rg.random();c=sph(a,b);d=(c-np.array((0,0,z)))/rr;q=c+d*1.7*(1-math.exp(-5*b_))+np.array((0,0,-1.3*b_**2));Q=Matrix.Rotation(b_*rg.uniform(-14,14),3,V(rg.normal(0,1,3)));w_=rg.uniform(.10,.24);C.prism("조각",[tuple(w_*rg.uniform(.6,1.2)*np.array((math.cos(t),math.sin(t)))) for t in np.linspace(0,2*PI,8)[:-1]],-.006,.006,m,lambda x,y,e,q=q,Q=Q:tuple(np.array(Q@V((x,y,e+.6*(x*x+y*y))))+q))
            r=.62+.45*(1-math.exp(-6*b_))
            fd=max(0,1-b_/.24)**1.3;gm=C.glow("바람",(1.,.50,.20),.5,.05*fd);[setattr(q.inputs[4],"default_value",fd) for q in gm.node_tree.nodes if q.type=="MAP_RANGE"]
            if b_<.24: C.surf("바람",lambda a,b:(math.sin(PI*a)*math.cos(2*PI*b)*r,math.sin(PI*a)*math.sin(2*PI*b)*r,z+math.cos(PI*a)*r),30,48,gm,cv=True)
        else:   # 쭉 찢어지고 물이 흘러내린다
            q=1-.55*float(sm(0,.9,b_));op=.10+.50*float(sm(0,.5,b_));C.surf("풍선물",lambda a,b:tuple(sph(a,op/2+(1-op)*b,q)+np.array((0,0,-.35*(1-q)))),40,64,m);n=2600;t=rg.random(n);P=np.c_[.62+.55*t*b_*1.5+rg.normal(0,.10,n),-.25+rg.normal(0,.22,n),z+.35-.4*t-1.5*(t*b_*1.4)**2+rg.normal(0,.05,n)];P[:,2]=np.maximum(P[:,2],-1.53);j=P[:,2]<-1.5;P[j,:2]+=rg.normal(0,.5*b_,(int(j.sum()),2));c=B.cloud("물알",C.mat("물알",(.20,.55,.80),.08,trans=.6,emit=.12,var=0.));B.setc(c,P,rg.uniform(.02,.055,n))
    w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.02,.035,.06,1);b.inputs[1].default_value=.8;C.light("AREA",(-3,-3,4),420,(1.,.82,.62),1.2);C.light("AREA",(3.5,2,3),420,(.35,.6,1.),1.5);C.cam(tuple(mix((-.5,-5.3,.8),(.35,-4.7,.4),u)),(.08,0,.14),42)
def field(w,seeds,L=1.25):
    """판을 양쪽에서 당길 때 힘이 흐르는 길: 이해를 돕는 그림(직접 계산한 값이 아님). 설명란에 밝힌다"""
    W,Hh,r=w;out=[]
    def sd(x,y): qx,qy=abs(x)-W/2+r,abs(y)-Hh/2+r;return math.hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)-r
    for x0 in seeds:
        P=[];x=x0
        for y in np.linspace(-L,L,150):
            d=sd(x0,y);need=x0;Y=abs(y);hx=W/2+.012
            # 창 옆을 지날 때 창 폭만큼 비켜난다: 모서리가 각질수록 급히 꺾인다
            e=max(0.,(abs(x0)/ (W/2+.36)));tgt=math.copysign(hx+(abs(x0))*(1-(hx)/(W/2+.60)),x0);k=1/(1+math.exp((Y-Hh/2-(.02 if r<.08 else .05))/(.018+.16*(abs(x0)/.6)+ (0 if r<.08 else .055))));x=x0*(1-k)+tgt*k;P.append((x,y))
        out.append(np.array(P))
    return out
def s_flow(u,which="둥근"):
    s,M=start(.15);w=RD if which=="둥근" else SQ;m=C.mat("판",(.13,.15,.17),.34,metal=.85,var=.08,bump=.06);I=C.rrect(*w,24);O=[];hs=1.3
    for a,b in I: k=max(abs(a),abs(b))/hs;O.append((a/k,b/k))
    C.ring("판",O,I,-.03,.0,m,lambda a,b,d:(a,-d,b),0.);C.ring("테",C.rrect(w[0]+.035,w[1]+.035,w[2]+.017,24),I,-.03,.02,M["alud"],lambda a,b,d:(a,-d,b),.004)
    seeds=[q for q in np.r_[-np.linspace(.03,.62,11)[::-1],np.linspace(.03,.62,11)]];F=field(w,seeds);hot=1.6 if which=="둥근" else 1.
    for q in F:
        dx=np.gradient(q[:,0],q[:,1]);bend=np.abs(dx);near=np.exp(-np.abs(np.abs(q[:,0])-w[0]/2)/.05);sharp=near*np.exp(-np.abs(np.abs(q[:,1])-w[1]/2+w[2]*.4)/.045) if which!="둥근" else near*.18*np.exp(-np.abs(q[:,1])/.14)
        C.tube("길",[(x,-.018,y) for x,y in q],.0030,C.mat("길",(.05,.30,.65),emit=.55,var=0.),1)
        for z in range(9):
            t=((u*2.2+z/9)%1);i=int(t*148);a=q[i];h=float(sharp[i]);col=mix((.10,.62,1.),(1.,.10,.01),min(1,h*1.5));L=max(0,i-7);C.tube("빛",[(x,-.024,y) for x,y in q[L:i+2]],.0065+.010*h,C.mat("빛",tuple(col),emit=1.5+2.2*h,var=0.),1)
    if which!="둥근":
        k=float(sm(.25,.8,u))
        for sx in(-1,1):
            for sy in(-1,1): p=(sx*(w[0]/2-.012),-.03,sy*(w[1]/2-.012));C.light("POINT",(p[0]*1.1,-.12,p[2]*1.1),2.4*k,(1.,.10,.02),.02);C.surf("붉은",lambda a,b:(p[0]+.034*k*math.sin(PI*a)*math.cos(2*PI*b),p[1]+.02*math.sin(PI*a)*math.sin(2*PI*b),p[2]+.034*k*math.cos(PI*a)),10,16,C.glow("붉은",(1.,.05,.005),1.6,.75,rim=False),cv=True)
    w_=bpy.data.worlds.new("w");s.world=w_;w_.use_nodes=True;w_.node_tree.nodes["Background"].inputs[0].default_value=(.02,.03,.045,1);C.light("AREA",(-1.6,-2,1.8),42,(1.,.84,.66),.8);C.light("AREA",(1.8,-1.4,-.6),22,(.35,.6,1.),.8);c=(.10,0,.12) if which!="둥근" else (0,0,0);C.cam(tuple(mix((-.65,-2.9,.40),(.30,-2.05,.20) if which!="둥근" else (.35,-2.5,.05),u)),tuple(mix((0,0,0),c,u)),52)
def s_hard(u):
    """두 배로 부풀렸을 때 모서리가 늘어나며 단단해진다"""
    s,M=start(.15);M['glass']=C.mat('유리',(.01,.014,.02),.10,var=0.);o,_=E.hull(M,-1.6,1.6,SQ,a=(-1.1,1.6),wins=[-1.02,0.,1.02],thick=.012);alu(o,.04);k=float(sm(.2,.6,u));h=float(sm(.55,.85,u))
    m=C.mat("단단",tuple(mix((1.,.08,.005),(.02,.28,1.),h)),emit=(.3+.6*k),var=0.)
    for sx in(-1,1):
        for sy in(-1,1):
            for i in range(5):
                r=.055+.026*i;L=[tuple(B.hu(sx*(.145+r*math.cos(t)),sy*(.155+r*math.sin(t)),.014)) for t in np.linspace(.05,PI/2-.05,14)]
                if k*5.2>i: C.tube("늘어남",L,.0050-.0005*i,m,2)
            p=B.hu(sx*.24,sy*.25,.10);C.light("POINT",tuple(p),1.5*k,tuple(mix((1.,.2,.05),(.2,.6,1.),h)),.03)
    dusk((-5,-5,3.4),3.2,5.,low=(.10,.13,.20),fill=.55);a=.010*math.sin(u*70)*k*(1-h);C.cam((float(-.45+.50*u)+a,-3.75+.55*u,.86-.12*u),(.02,-1.46,.32+a),46)
def s_row(u):
    """줄지어 선 비행기 가운데 한 대만 시험했다"""
    s,M=start(.25);hall(M,(-6,-8,9),3200);T=C.mat("시험한것",(.03,.32,1.),.25,metal=.5,coat=.5,emit=.55*float(sm(.2,.6,u)),var=0.);X=[]
    for i in range(7):
        y=-1.2+i*3.6 if i else -1.2;m=T if i==2 else M["alu"];x=(i%2)*.0;L=5.2;C.surf("몸",lambda a,b:(-L/2*1.3+L*1.3*a,y-1.2*min(1,(6*min(a,1-a)+.001)**.5)*math.cos(2*PI*b),-.9+1.2*min(1,(6*min(a,1-a)+.001)**.5)*math.sin(2*PI*b)),50,72,m,cv=True)
        for q in np.arange(-2.3,2.4,.62): f=lambda a,b,d,q=q:(q+a,y-(1.2+d)*math.cos(.2+b/1.2),-.9+(1.2+d)*math.sin(.2+b/1.2));C.prism("창",C.rrect(.24,.25,.035),-.01,.012,M["glass"],f);C.ring("테",C.rrect(.30,.31,.05),C.rrect(.24,.25,.035),-.01,.02,M["alud"],f)
    if u>.2: C.light("SPOT",(0,6.,9.),2600*float(sm(.2,.6,u)),(.4,.7,1.),.4,(0,6.,-1))
    for q in [q for q in bpy.data.objects if q.name.startswith(("벽","등"))]: q.location.y+=22
    haze(.012);C.cam(tuple(mix((-7.5,-8.5,4.2),(-5.5,-9.0,6.4),u)),(0,4.6,-1.2),32)
def s_bars(u):
    """견딘 횟수 비교(FAA 자료): 시험 비행기 16,000 / 진짜 비행기 1,290 과 900"""
    s,M=start(.2);hall(M,(-4,-6,6),1900)
    for q in [q for q in bpy.data.objects if q.name.startswith('등')]: q.location.z+=40
    k=1-(1-min(1,u/.55))**2.5
    for x,n,col,nm in((-1.35,16000,(.03,.32,1.),"시험 비행기"),(.25,1290,(1.,.16,.02),"진짜 비행기 두 대"),(1.55,900,(1.,.16,.02),"")):
        h=max(.02,3.9*n/16000*k);C.prism("막대",C.rrect(1.0,1.0,.08),-2.3,-2.3+h,C.mat("막대",col,.25,coat=.6,emit=.35,var=0.),lambda a,b,d,x=x:(x+a,b,d),.02);digits(f"{int(n*k):,}",(x,-.55,-2.3+h+.50),.40 if n>9999 else .42,(1.,1.,1.),1.2);digits(nm,(x+(.65 if n==1290 else 0),-.55,-2.3+h+1.02),.33,col if n>9999 else (1.,.30,.10),1.2)
    haze(.02);C.cam(tuple(mix((-1.6,-9.6,1.3),(.7,-9.4,.6),u)),(.10,0,.62),36)
def s_cabin(u,out=False):
    """창가 자리: 둥근 창틀을 따라 빛이 한 바퀴 돈다 / out: 노을을 보며 물러난다"""
    s,M=start(.25);w=C.mat("객실벽",(.60,.58,.55),.5,var=.03,bump=.05,bscale=70);o=C.prism("벽",[(-2.6,-1.6),(2.6,-1.6),(2.6,2.2),(-2.6,2.2)],-1.60,-1.50,w,lambda a,b,d:(a,d,b));X=(-1.12,-.56,0,.56,1.12)
    for x in X: C.cut(o,C.prism("구멍",C.rrect(.33,.465,.155),-1.9,-1.2,M["dark"],lambda a,b,d,x=x:(x+a,d,.306+b)))
    for x in X: f=lambda a,b,d,x=x:(x+a,-1.5+d,.306+b);C.ring("창틀",C.rrect(.40,.535,.19),C.rrect(.325,.46,.152),-.02,.016,C.mat("테",(.72,.71,.69),.3,coat=.3,var=0.),f,.007);C.ring("창고무",C.rrect(.335,.47,.157),C.rrect(.285,.42,.135),-.09,-.075,M["rub"],f,.003)
    C.prism("날개",[(-3.6,-4.5),(1.6,-4.5),(-.9,-19.),(-2.6,-19.)],-2.35,-2.15,C.mat("바깥날개",(.60,.62,.65),.3,metal=.8,var=.02),None,.03);C.day(top=(.012,.045,.16),low=(1.1,.42,.16),sun=(-4,-7,1.5),power=6.,cscale=2.2,seed=7.,cloud=.6,warm=(1.,.55,.25),fill=1.0)
    for x in(-.84,.0+.28,1.4): C.prism("등받이",C.rrect(.46,.95,.13),-.62,-.50,M["seat"],lambda a,b,d,x=x:(x+d+.5,-1.18+a,-.42+b),.05) if not x==.28 else None
    if not out:
        P=np.array(C.rrect(.365,.50,.172,22));P=P[::-1];n=len(P);j=int((u*1.25-.1)*n);j=max(1,min(j,n));g=C.mat("도는빛",(1.,.50,.10),emit=2.6,var=0.);Q=[(a,-1.476,.306+b) for a,b in P]
        if u>.09: C.tube("도는빛",Q[:j+1] if j<n else Q+[Q[0]],.0055,g,3);q=Q[min(j,n-1)];C.surf("손끝",lambda a,b:(q[0]+.014*math.sin(PI*a)*math.cos(2*PI*b),q[1]+.014*math.sin(PI*a)*math.sin(2*PI*b),q[2]+.014*math.cos(PI*a)),12,18,g,cv=True);C.light("POINT",(q[0],q[1]+.06,q[2]),.45,(1.,.5,.15),.02)
        C.cam(tuple(mix((.46,-.10,.46),(.16,-.42,.36),u)),(0,-1.5,.31),42)
    else: C.cam(tuple(mix((.14,-.55,.35),(.72,.80,.52),u)),tuple(mix((0,-1.5,.31),(.0,-1.5,.30),u)),38)
SH=dict(창=(s_window,.5),둥글게=(lambda u:s_window(u,True),.2),비행=(s_fly,.5),부풂=(s_swell,.75),부풂1=(lambda u:s_swell(u,near=True),.75),넣고빼기=(lambda u:s_swell(u,True),.5),레이더=(s_radar,.4),레이더2=(lambda u:s_radar(u,True),.4),시험장2=(lambda u:s_test(u,True),.5),시험장=(s_test,.7),물채움=(s_fill,.55),고침=(s_repair,.8),풍선=(s_balloon,.55),흐름둥근=(s_flow,.5),흐름네모=(lambda u:s_flow(u,"네모"),.7),단단=(s_hard,.75),한대=(s_row,.8),횟수=(s_bars,.8),창가=(s_cabin,.6),노을=(lambda u:s_cabin(u,True),.6))
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--shots",default=",".join(SH));a.add_argument("--u",type=float);a.add_argument("--size",default="360x640");a.add_argument("--spp",type=int,default=6);a=a.parse_args();os.makedirs(a.out,exist_ok=True)
    for n in a.shots.split(","):
        t=time.time();f,u=SH[n]
        try: f(a.u if a.u is not None else u);t1=time.time();C.render(f"{a.out}/{n}.png",tuple(map(int,a.size.split("x"))),a.spp);print(n,"만들기",round(t1-t,1),"굽기",round(time.time()-t1,1),flush=True)
        except Exception as x: import traceback;print(n,"오류");traceback.print_exc()
if __name__=="__main__": main()
