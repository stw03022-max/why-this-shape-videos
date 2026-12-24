"""'잘못 고르면' 1편 장면들: 물 찬 교실 → 지하철. 단위는 미터. 교실은 +y 가 앞(칠판), 왼쪽 창밖은 바다"""
from hr2_rooms import *
from ep4_scenes import haze
X,Y,H=3.,7.4,3.1;hx,hy,hq=.62,4.25,.46;DX=1.72;T_=[0.]      # T_[0]: 이 장면이 시작하는 전체 시각(종이가 장면을 넘어 이어서 떠가게)
W0,W1=.58,.80
SX=2*X
# ---- 모양 도구 ----
def limb(P,R,m,n=18,flat=None):
    """점을 잇는 굵기가 다른 관(팔, 다리, 고래)"""
    P=np.asarray(P,float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];up=np.array((0,1.,0)) if abs(t[0][1])<.8 else np.array((0,0,1.));a=np.arange(n)*2*PI/n;V_=[]
    for p,d,r in zip(P,t,R):
        s=np.cross(d,up);s/=np.linalg.norm(s);u=np.cross(s,d);rx,ry=r if hasattr(r,"__len__") else (r,r);V_+=[p+s*rx*math.cos(q)+u*ry*math.sin(q) for q in a]
    k=len(V_);F=[f for l in range(len(P)-1) for j in range(n) for f in((l*n+j,l*n+(j+1)%n,(l+1)*n+(j+1)%n),(l*n+j,(l+1)*n+(j+1)%n,(l+1)*n+j))];o=(len(P)-1)*n;V_+=[P[0],P[-1]];return K.mesh("팔다리",V_,F+[(k,(j+1)%n,j) for j in range(n)]+[(k+1,o+j,o+(j+1)%n) for j in range(n)],m)
def spline(P,n=9):
    P=np.asarray(P,float);k=np.linspace(0,1,len(P));q=np.linspace(0,1,n);from scipy.interpolate import PchipInterpolator as I;return I(k,P)(q)
ICO=None
def balls(P,R,m,st=None,name="방울들"):
    """공 여러 개를 한 덩어리로. st: 늘어난 방향(빠르게 튀는 물방울)"""
    global ICO
    if ICO is None:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1.);o=bpy.context.object;ICO=(np.array([v.co for v in o.data.vertices]),np.array([list(p.vertices) for p in o.data.polygons]));bpy.data.objects.remove(o)
    v,f=ICO;P=np.asarray(P,float);R=np.asarray(R,float);n=len(P)
    if not n: return None
    Q=v[None]*R[:,None,None]
    if st is not None: st=np.asarray(st,float);l=np.linalg.norm(st,axis=1)[:,None];d=st/np.maximum(l,1e-6);Q=Q+(Q@d[...,None])*d[:,None]*np.minimum(l[:,None]*.35,3.)
    return K.mesh(name,(P[:,None]+Q).reshape(-1,3),(f[None]+len(v)*np.arange(n)[:,None,None]).reshape(-1,3),m)
def mp():
    M=C.mat;return dict(co=M("웃옷",(.46,.105,.035),.92,var=.12,bump=.3,bscale=70),pt=M("바지",(.030,.045,.085),.95,var=.14,bump=.25,bscale=90),hr=M("머리칼",(.012,.009,.008),.6,var=.1),sk=M("살",(.50,.30,.21),.6),sh=M("신발",(.70,.68,.62),.7),bg=M("가방",(.045,.050,.055),.8,var=.1,bump=.2,bscale=60))
def man(m,arms,legs,lean=0.):
    """사람(뒷모습). arms/legs: 왼쪽, 오른쪽의 (팔꿈치, 손) / (무릎, 발) 자리. 골반이 (0,0,.88)"""
    def body():
        loft([(0,0,.80,.172,.122),(0,0,.86,.186,.134),(0,0,1.02,.176,.126),(0,0,1.20,.190,.130),(0,0,1.33,.200,.122),(0,0,1.41,.160,.105),(0,0,1.46,.080,.078)],m["co"]);loft([(0,.01,1.42,.052,.055),(0,.012,1.53,.050,.055)],m["sk"]);loft([(0,-.045,1.36,.110,.050),(0,-.055,1.42,.125,.070),(0,-.040,1.475,.098,.070)],m["co"]);ball((0,.015,1.615),1.,m["sk"],(.074,.090,.110),28);ball((0,-.006,1.640),1.,m["hr"],(.084,.098,.105),28);[ball((s*.080,.02,1.605),1.,m["sk"],(.012,.020,.028),12) for s in(-1,1)]
        box((0,-.17,1.17),(.27,.13,.36),m["bg"],bv=.05);box((0,-.245,1.09),(.20,.04,.17),m["bg"],bv=.02)
        for s,(e,h) in zip((-1,1),arms): limb(spline([(s*.165,0,1.40),(s*.215,0,1.34),tuple(e),tuple(h)],10),np.linspace(.066,.040,10),m["co"]);ball(h,1.,m["sk"],(.036,.040,.046),16)
    a,_=grp(body);a.matrix_basis=T(0,0,.88)@Matrix.Rotation(lean,4,"X")@T(0,0,-.88)
    def low():
        for s,(k,f) in zip((-1,1),legs): limb(spline([(s*.085,0,.90),((s*.085+k[0])/2,k[1]/2,(.88+k[2])/2),tuple(k),((k[0]+f[0])/2,(k[1]+f[1])/2,(k[2]+f[2])/2),(f[0],f[1],f[2]+.07)],12),np.linspace(.100,.052,12),m["pt"]);ball((f[0],f[1]+.05,f[2]+.03),1.,m["sh"],(.052,.125,.045),20)
    b,_=grp(low);r=bpy.data.objects.new("사람",None);bpy.context.collection.objects.link(r)
    for o in(a,b): B_=o.matrix_basis.copy();o.parent=r;o.matrix_parent_inverse=Matrix();o.matrix_basis=B_
    return r
# ---- 바다 ----
def seamat(k=2.6):
    sea=bpy.data.materials.new("바다");sea.use_nodes=True;n,l=sea.node_tree.nodes,sea.node_tree.links;n.clear();tc=n.new("ShaderNodeNewGeometry");sp=n.new("ShaderNodeSeparateXYZ");l.new(tc.outputs["Position"],sp.inputs[0]);mr=n.new("ShaderNodeMapRange");mr.inputs[1].default_value=-6;mr.inputs[2].default_value=11;l.new(sp.outputs[2],mr.inputs[0]);cr=n.new("ShaderNodeValToRGB");e=cr.color_ramp.elements;e[0].color=(.002,.030,.055,1);e[1].color=(.16,.72,.80,1);q=e.new(.45);q.color=(.012,.20,.29,1);l.new(mr.outputs[0],cr.inputs[0]);em=n.new("ShaderNodeEmission");em.inputs[1].default_value=k;l.new(cr.outputs[0],em.inputs[0]);o=n.new("ShaderNodeOutputMaterial");l.new(em.outputs[0],o.inputs[0]);return sea
def whale():
    """혹등고래 비슷한 그림자. +y 로 헤엄친다. 길이 약 10m"""
    m=C.mat("고래",(.004,.020,.030),.8,var=0.);P=[(-5.2,.10,.06,.05),(-4.2,.08,.20,.24),(-3.0,.03,.42,.52),(-1.6,0,.78,.92),(0,0,1.02,1.10),(1.6,-.03,1.05,1.08),(3.0,-.05,.92,.92),(4.2,-.08,.66,.62),(4.9,-.10,.36,.34),(5.2,-.10,.10,.10)]
    def f():
        limb([(0,y,z) for y,z,_,_ in P],[(a,b) for _,_,a,b in P],m,28)
        for s in(-1,1): limb([(s*.8,1.9,-.45),(s*1.7,1.0,-1.0),(s*2.5,-.1,-1.35)],[(.10,.42),(.08,.34),(.03,.10)],m,14);limb([(0,-4.9,.10),(s*.8,-5.5,.16),(s*1.55,-6.0,.12)],[(.09,.42),(.07,.36),(.02,.06)],m,14)
        limb([(0,-1.7,.80),(0,-2.1,1.12),(0,-2.5,1.18)],[(.06,.40),(.04,.20),(.01,.04)],m,10)
    return grp(f)[0]
def fishes(n,seed):
    g=np.random.default_rng(seed);m=C.mat("물고기",(.02,.06,.08),.4,.3,var=0.);P=np.c_[g.uniform(-1.2,1.2,n),g.uniform(-2.4,2.4,n),g.uniform(-.7,.7,n)];return P,g.uniform(.7,1.3,n),g.uniform(0,6,n),m
def school_of(F,at,t):
    P,s,ph,m=F;V_=[];Q=[]
    for p,k,h in zip(P,s,ph):
        w=.05*math.sin(t*9+h);c=np.array(at)+p+np.array((.10*math.sin(t*1.3+h),.15*math.sin(t*.9+h),.08*math.sin(t+h)));L=.17*k;o=len(V_)
        for x,y,z in((0,1,0),(.18,.25,0),(0,.25,.36),(-.18,.25,0),(0,.25,-.36),(w*6,-.75,0),(w*12,-1.15,.34),(w*12,-1.15,-.34)): V_.append(c+L*np.array((x,y,z)))
        Q+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+1),(o+5,o+2,o+1),(o+5,o+3,o+2),(o+5,o+4,o+3),(o+5,o+1,o+4),(o+5,o+6,o+7)]
    return K.mesh("물고기떼",V_,Q,m,smooth=False)
# ---- 교실 ----
def paint(o,*a): return o
class Room:
    def __init__(s,hatch=0.,door=True,fill=1.,surface=True,desks=True,sea=2.6):
        C.reset();s.tmp=[];g=np.random.default_rng(3)
        wall=M("교실벽",(.74,.76,.68),.8,var=.16,bump=.2,bscale=20);low=M("교실아래",(.10,.20,.19),.5,var=.14);wood=M("책상나무",(.42,.23,.09),.4,coat=.4,var=.18);st=M("쇠다리",(.20,.22,.24),.35,.9);bd=M("칠판",(.018,.065,.045),.75,var=.22,bump=.05);ch=M("분필",(.88,.90,.84),.9,emit=.55,var=.12);fr=M("창틀",(.30,.32,.31),.5);s.dr=dr=M("앞문",(.30,.145,.06),.45,var=.18,bump=.15,bscale=18);ce=M("교실천장",(.80,.82,.78),.9,var=.10);drk=M("검정",(.006,.008,.010),.6);rust=M("녹쇠",(.20,.12,.075),.6,.5,var=.25,bump=.35,bscale=22);wet=M("물때",(.40,.44,.37),.35,var=.22);gl=M("문유리",(.02,.05,.06),.1);cur=M("커튼",(.55,.60,.50),.9,var=.12);wh=M("흰판",(.82,.82,.78),.6);red=M("종빨강",(.42,.02,.015),.35,coat=.6);cp=M("종쇠",(.62,.60,.55),.22,1.);lamp=M("형광등",(.86,1.,.95),emit=2.6,var=0.)
        s.m=dict(wall=wall,st=st,rust=rust,dr=dr,cp=cp,drk=drk)
        # 벽: 앞문 자리는 뚫어 둔다
        boxes([(((-X+DX-.50)/2,Y+.05,H/2),(DX-.50+X,.1,H)),((( X+DX+.50)/2,Y+.05,H/2),(X-DX-.50,.1,H)),((DX,Y+.05,(2.08+H)/2),(1.0,.1,H-2.08)),((X+.05,Y/2-1,H/2),(.1,Y+4,H))],wall)
        boxes([((-X-.05,Y/2-1,.45),(.1,Y+4,.9)),((-X-.05,Y/2-1,2.85),(.1,Y+4,.5))]+[((-X-.05,y,1.75),(.1,.35,1.8)) for y in(-1.1,1.1,3.3,5.5,7.35)],wall)
        boxes([((-X,y,1.75),(.09,.05,1.75)) for y in(0,2.2,4.4,6.45)]+[((-X,Y/2-1,z),(.09,Y+4,.05)) for z in(.92,1.75,2.58)],fr);boxes([((0,Y-.004,.45),(2*X,.01,.98)),((X-.004,Y/2-1,.45),(.01,Y+4,.98))],wet)
        for y in(1.1,3.3,5.5):
            yy=np.linspace(-.30,.30,40);zz=np.linspace(.96,2.66,10);P=[(-X+.10+.035*math.sin(a*42+y),y+a*(1+.10*math.sin(b*3)),b) for a in yy for b in zz];K.mesh("커튼",P,[(i*10+j,(i+1)*10+j,(i+1)*10+j+1,i*10+j+1) for i in range(39) for j in range(9)],cur)
        q=hq;boxes([((0,(hy-q-3)/2,H+.05),(2*X,hy-q+3,.1)),((0,(hy+q+Y)/2,H+.05),(2*X,Y-hy-q,.1)),(((-X+hx-q)/2,hy,H+.05),(hx-q+X,2*q,.1)),(((X+hx+q)/2,hy,H+.05),(X-hx-q,2*q,.1))],ce);boxes([((x,Y/2-1,H-.004),(.02,Y+4,.012)) for x in np.arange(-2.4,2.9,.6)]+[((0,y,H-.004),(2*X,.02,.012)) for y in np.arange(-.6,7.3,.6) if abs(y-hy)>q],M("천장줄",(.42,.45,.42),.9))
        boxes([((x,y,H-.05),(.16,1.2,.07)) for x in(-1.7,) for y in(1.0,3.4,5.8)]+[((1.9,y,H-.05),(.16,1.2,.07)) for y in(1.6,5.6)],wh);boxes([((-1.7,y,H-.095),(.05,1.12,.03)) for y in(1.0,5.8)],lamp)
        # 천장 문
        boxes([((hx+a*(q+.03),hy,H-.02),(.07,2*q+.13,.06)) for a in(-1,1)]+[((hx,hy+a*(q+.03),H-.02),(2*q+.13,.07,.06)) for a in(-1,1)],rust)
        def hat():
            box((0,-q,0),(2*q,2*q,.05),rust,bv=.012);boxes([((0,-q,-.035),(2*q-.10,.06,.03)),((0,-q,-.035),(.06,2*q-.10,.03))],rust);t=np.linspace(0,2*PI,33);K.cords("바퀴",[[(.15*math.cos(a),-q+.15*math.sin(a),-.12) for a in t],[(-.15,-q,-.12),(.15,-q,-.12)],[(0,-q-.15,-.12),(0,-q+.15,-.12)],[(0,-q,-.12),(0,-q,-.03)]],.014,st,res=3)
        s.hat,_=grp(hat);s.hatch(hatch)
        glow=M("위빛",(.92,1.,.97),emit=9.,var=0.);s.up=[box((hx,hy,H+1.5),(2*q,2*q,.02),glow,bv=0),boxes([((hx+a*q,hy,H+.80),(.03,2*q,1.45)) for a in(-1,1)]+[((hx,hy+a*q,H+.80),(2*q,.03,1.45)) for a in(-1,1)],wall)]
        if hatch>0: C.light("AREA",(hx,hy,H+1.3),70.,(.88,1.,.96),.8,(hx,hy,0))
        K.cords("사다리",[[(hx+a*.20,hy-.28,.1),(hx+a*.20,hy-.28,H+(.7 if hatch else -.02))] for a in(-1,1)]+[[(hx-.20,hy-.28,z),(hx+.20,hy-.28,z)] for z in np.arange(.4,H+(.6 if hatch else -.1),.30)],.018,st,res=3)
        # 칠판
        box((-.75,Y-.03,1.86),(3.2,.05,1.25),bd,bv=.01);boxes([((-.75,Y-.05,z),(3.3,.07,.05)) for z in(1.22,2.50)]+[((-.75+a*1.625,Y-.05,1.86),(.05,.07,1.30)) for a in(-1,1)],wood)
        for t,z in(("벨이 울리면 물이 차오른다",2.27),("벨은 세 번 울린다",1.93),("나가는 문은",1.56)): lab(t,.285,ch,(-2.22,Y-.062,z),align="LEFT",pen=True,ex=0)
        K.cords("분필자국",[[(-1.20,Y-.064,1.52),(-1.02,Y-.064,1.51),(-.86,Y-.064,1.44),(-.76,Y-.064,1.32),(-.72,Y-.064,1.255)]],.008,ch,res=3);K.cords("체크",[[(-2.30,Y-.064,z+.02),(-2.27,Y-.064,z-.05),(-2.21,Y-.064,z+.09)] for z in(2.27,1.93)],.007,ch,res=2)
        # 벽시계, 종, 게시판
        box((2.62,Y-.02,2.20),(.36,.05,.36),wh,bv=.04);K.cords("바늘",[[(2.62,Y-.052,2.20),(2.62,Y-.052,2.33)],[(2.62,Y-.052,2.20),(2.715,Y-.052,2.20)]],.009,drk,res=1)
        def bell(): box((0,.02,.17),(.13,.09,.12),red,bv=.012);ball((0,0,0),.135,cp,(1,.42,1),40);ball((0,-.055,0),.026,st,(1,.6,1))
        s.bell,_=grp(bell);s.bell.matrix_basis=T(1.00,Y-.07,2.50);s.ham,_=grp(lambda:(K.cords("망치대",[[(0,0,.12),(.0,0,0)]],.008,st,res=2),ball((0,0,0),.028,st)));s.ham.matrix_basis=T(1.17,Y-.075,2.50)
        box((X-.02,3.2,1.75),(.03,2.2,1.0),M("게시판",(.16,.28,.19),.9,var=.12),bv=0);[box((X-.04,2.4+k*.42,1.75+g.uniform(-.2,.2)),(.004,.26,.34),wh,(g.uniform(-.1,.1),0,0),0) for k in range(5)]
        # 앞문: 경첩은 오른쪽
        def dor(): box((-.48,-.03,1.045),(.96,.055,2.03),dr,bv=.012);box((-.48,-.062,1.60),(.50,.012,.42),gl,bv=0);boxes([((-.48,-.066,1.60+a*.22),(.56,.014,.03)) for a in(-1,1)]+[((-.48+a*.265,-.066,1.60),(.03,.014,.47)) for a in(-1,1)],wood);ball((-.86,-.10,1.0),.034,st);box((-.86,-.062,1.0),(.06,.012,.20),st,bv=.004)
        s.door,_=grp(dor);s.door.matrix_basis=T(DX+.48,Y,0);s.n1=lab("1",.40,M("번호1",R1,emit=5.,var=0.),(DX,Y-.07,2.34),ex=.01);C.light("POINT",(DX,Y-.25,2.34),1.,R1,.08);s.back=box((DX,Y+.35,1.),(1.6,.04,2.6),drk,bv=0)
        s.n2=lab("2",.40,M("번호2",G2,emit=5.,var=0.),(hx-q-.30,hy-q,H-.24),ex=.01);C.light("POINT",(hx-q-.30,hy-q-.2,H-.24),.7,G2,.08)
        # 책상
        if desks:
            for i,x in enumerate((-2.0,-.75,1.95)):
                for j,y in enumerate((2.0,3.5,5.1)):
                    if (x==-.75 and y==2.0) or (x==1.95 and y>5): continue
                    def f(): box((0,0,.72),(.62,.42,.03),wood,bv=.008);boxes([((a*.28,b*.18,.36),(.025,.025,.72)) for a in(-1,1) for b in(-1,1)]+[((0,0,.60),(.56,.36,.02))],st);box((0,-.50,.44),(.38,.36,.025),wood,bv=.008);box((0,-.67,.78),(.38,.02,.24),wood,bv=.008);boxes([((a*.17,-.67,.62),(.022,.022,.5)) for a in(-1,1)],st)
                    e,_=grp(f);e.matrix_basis=T(x+g.uniform(-.1,.1),y+g.uniform(-.1,.1),g.uniform(-.03,.04))@Rz(g.uniform(-.35,.35))@Ry(g.uniform(-.05,.05))
        s.chair,_=grp(lambda:(box((0,0,0),(.40,.36,.03),wood,bv=.008),box((0,-.17,.32),(.38,.02,.22),wood,bv=.008),boxes([((a*.17,b*.15,-.2),(.022,.022,.4)) for a in(-1,1) for b in(-1,1)]+[((a*.17,-.17,.2),(.022,.022,.42)) for a in(-1,1)],st)))
        # 떠 있는 시험지: 앞문에서 부채꼴로 멀어진다(r²이 일정하게 늘어남 = 물이 퍼지는 모양)
        pp=M("시험지",(.86,.85,.78),.85,emit=.10,var=.05);ink=M("시험글",(.10,.12,.14),.9);rk=M("채점",(.75,.03,.02),.8);s.P=[]
        for k in range(34):
            def f():
                box((0,0,0),(.21,.297,.0015),pp,bv=0);boxes([((-.02+g.uniform(-.01,.01),.10-i*.028,.0014),(.13+g.uniform(-.03,.02),.005,.0006)) for i in range(8)],ink)
                if k%3==0: lab(("30","45","12","60","0","88")[k//3%6],.085,rk,(.045,.115,.0022),(0,0,0),pen=True,ex=0)
            e,_=grp(f);a=g.uniform(PI*1.04,PI*1.62);s.P.append((e,a if k<22 else PI*(1.13+.30*((k*.618)%1.)),.20+3.0*((k*.618)%1.)**.9 if k<22 else 3.6+3.6*((k-22)/12.)**.8,g.uniform(0,6),g.uniform(-.35,.35),g.uniform(.8,1.2)))
        s.hl=[]
        # 물
        s.wm=C.water("교실물",(.26,.72,.76),.17,.55);s.nx,s.ny=96,150;s.xy=np.meshgrid(np.linspace(-X,X,s.nx),np.linspace(-1.6,Y+.02,s.ny),indexing="ij");I=np.arange(s.nx*s.ny).reshape(s.nx,s.ny);s.w=K.mesh("물",np.stack((*s.xy,0*s.xy[0]),-1).reshape(-1,3),np.stack((I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]),-1).reshape(-1,4),s.wm);s.w.hide_render=not surface;box((0,Y/2-1,-.05),(2*X,Y+4,.1),M("교실바닥",(.74,.86,.80),.5,var=.14,emit=.10),bv=0);boxes([((x,Y/2-1,.002),(.014,Y+4,.004)) for x in np.arange(-2.7,3,.6)]+[((0,y,.002),(2*X,.014,.004)) for y in np.arange(-.9,7.4,.6)],M("바닥줄",(.20,.27,.24),.8))
        # 창밖
        K.mesh("바다판",[(-17,-10,-9),(-17,50,-9),(-17,50,17),(-17,-10,17)],[(0,1,2,3)],seamat(sea),smooth=False);s.wl=whale();s.fs=fishes(34,4);s.fo=None
        for y in(1.1,3.3,5.4): C.light("AREA",(-X-.4,y,1.9),95.*fill,(.50,.92,.97),1.5,(1.,y,.6))
        C.light("AREA",(.4,-.4,2.9),92.*fill,(.80,.97,.95),1.4,(-.4,6.,1.4));world((.20,.30,.30),fill)
    def hatch(s,k): s.hat.matrix_basis=T(hx,hy+hq,H-.01)@Matrix.Rotation(k,4,"X")
    def paper(s,i,t,wz):
        e,a,r0,ph,w,k=s.P[i];r=math.sqrt(r0*r0+.34*k*(t%16));x=DX-.05+r*math.cos(a);y=Y-.10+r*math.sin(a);x=max(-X+.2,min(X-.2,x));return x,y,s.h(x,y,t,wz)+.016
    def h(s,x,y,t,wz):
        d=np.sqrt((x-DX)**2+(y-Y)**2);z=wz+.007*np.sin(x*4.1+y*2.3+t*1.9)+.006*np.sin(y*6.3-x*3.1-t*2.6)+.004*np.sin(x*9.+t*3.4)+.020*np.exp(-d*.75)*np.sin(d*13-t*9.)*s.push
        q=np.sqrt((x-hx+.30)**2+(y-hy+.42)**2)
        for k in range(2): a=(t-.35)%1.15+k*1.15;z=z+.022*np.exp(-a*2.2)*np.sin((q-a*.75)*30)*np.exp(-((q-a*.75)*6)**2)
        return z
    push=1.
    def go(s,t,wz,pt=None,rough=0.):
        """t 전체 시각. 물, 종이, 물고기, 고래, 떠 있는 걸상을 옮긴다"""
        for o in s.tmp: drop(o)
        s.tmp=[];x,y=s.xy;z=s.h(x,y,t,wz)
        if rough: z=z+rough*(np.sin(x*3.3+t*7)*np.sin(y*2.7-t*8)*.6+np.sin(x*7.1-t*11+y*5)*.3)
        s.w.data.vertices.foreach_set("co",np.stack((x,y,z),-1).astype("f4").ravel());s.w.data.update();pt=t if pt is None else pt
        for i,(e,a,r0,ph,w,k) in enumerate(s.P): px,py,pz=s.paper(i,pt,wz);e.matrix_basis=T(px,py,pz)@Rz(ph+w*pt)@Euler((.05*math.sin(pt*2+ph),.05*math.sin(pt*2.4+ph),0)).to_matrix().to_4x4()
        s.chair.matrix_basis=T(-.32,2.75+.02*t,float(s.h(-.32,2.75,t,wz))+.02)@Euler((1.75+.06*math.sin(t*1.7),.35+.05*math.sin(t*1.3),.5+.05*t)).to_matrix().to_4x4()
        s.wl.matrix_basis=T(-10.2,-7.0+2.1*(t%30),2.35+.25*math.sin(t*.5))@Matrix.Rotation(.05*math.sin(t*.8),4,"X");s.tmp.append(school_of(s.fs,(-6.0,-1.+1.5*(t%12),1.9+.2*math.sin(t*.7)),t))
    def ring(s,t,on=True): a=(1 if int(t*24)%2 else -1) if on else 0;s.ham.matrix_basis=T(1.17+a*.016,Y-.075,2.50)@Ry(a*.12);s.bell.matrix_basis=T(1.00+a*.003,Y-.07,2.50)@Ry(-a*.02)
    def drips(s,t,wz,m):
        P=[];R=[];S_=[]
        for k,(dx,dy,ph) in enumerate(((-.30,-.42,0.),(.34,-.40,.52),(.05,.42,.80))):
            a=(t+ph)%1.15;z=H-.06-4.9*a*a
            if z>wz: P.append((hx+dx,hy+dy,z));R.append(.0075);S_.append((0,0,-9.8*a*.5))
            b=(t+ph-.62)%1.15
            if b<.16: [ (P.append((hx+dx+.10*b/.16*math.cos(c),hy+dy+.10*b/.16*math.sin(c),wz+.9*b-5*b*b+.01)),R.append(.006),S_.append((0,0,0))) for c in np.arange(0,6.28,1.05)]
        o=balls(P,R,m,S_)
        if o: s.tmp.append(o)
def bob(t,k=1.): return .010*k*math.sin(t*3.1),.016*k*math.sin(t*2.3+1),.007*k*math.sin(t*2.7)
def eye(a,b,u,l0=23.,l1=23.,r0=0.,r1=0.,t=0.,k=1.,sh=.0,e=None):
    """보는 사람의 눈: (자리, 보는 곳) a -> b, 숨 쉬듯 흔들림"""
    u=ease(u) if e is None else e;p=[lerp(x,y,u) for x,y in zip(a[0],b[0])];q=[lerp(x,y,u) for x,y in zip(a[1],b[1])];x,z,r=bob(t,k);cam((p[0]+x,p[1],p[2]+z),(q[0]+x*.4,q[1],q[2]+z*.4),lerp(l0,l1,u),lerp(r0,r1,u)+r,sh)
wet=lambda: C.mat("물방울",(.80,.94,.96),.12,emit=.12,var=0.)
def foam():
    """터져 나온 물: 흰 거품과 푸른 물이 얼룩진다"""
    m=bpy.data.materials.new("거품물");m.use_nodes=True;n,l=m.node_tree.nodes,m.node_tree.links;p=n["Principled BSDF"];t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=5.5;t.inputs["Detail"].default_value=12;t.inputs["Roughness"].default_value=.78;t.inputs["Distortion"].default_value=.25;tc=n.new("ShaderNodeTexCoord");mp=n.new("ShaderNodeMapping");l.new(tc.outputs["Object"],mp.inputs[0]);l.new(mp.outputs[0],t.inputs["Vector"]);r=n.new("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.33;e[0].color=(.012,.16,.19,1);e[1].position=.56;e[1].color=(.90,.97,.97,1);q=e.new(.45);q.color=(.14,.48,.52,1);l.new(t.outputs[0],r.inputs[0]);l.new(r.outputs[0],p.inputs["Base Color"]);p.inputs["Roughness"].default_value=.28;p.inputs["Emission Color"].default_value=(.4,.8,.85,1);p.inputs["Emission Strength"].default_value=.10;b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=.9;b.inputs["Distance"].default_value=.10;l.new(t.outputs[0],b.inputs["Height"]);l.new(b.outputs[0],p.inputs["Normal"]);return m,mp
def gush(t,m,aim,sp=9.5):
    """문에서 뿜어 나오는 물 덩어리. t: 터진 뒤 초"""
    nu,nv=90,130;u,v=np.meshgrid(np.linspace(-1,1,nu),np.linspace(-1,1,nv),indexing="ij");D=np.array((DX,Y,1.03));d=np.array(aim)-D;d/=np.linalg.norm(d);L=sp*t*(1-.35*min(t,1.));r=np.sqrt(np.abs(u)**2.6+np.abs(v)**2.6);prof=np.clip(1-r**3.2,0,1)**.62;W=1+.62*L**.85*prof
    nz=.55*np.sin(u*5+t*21)*np.sin(v*7-t*17)+.32*np.sin(u*13-t*30+2)*np.sin(v*17+t*26)+.20*np.sin(u*29+v*23+t*41)+.12*np.sin(u*53-v*47-t*60);a=prof*L*(.82+.30*nz)
    P=np.stack((D[0]+u*.48*W+d[0]*a,D[1]+d[1]*a+0*u,D[2]+v*1.0*W*(1-.10*prof)+d[2]*a-1.3*(a/sp)**2*4.9*.5),-1);P[...,2]=np.maximum(P[...,2],.02);I=np.arange(nu*nv).reshape(nu,nv);return K.mesh("덮치는물",P.reshape(-1,3),np.stack((I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]),-1).reshape(-1,4),m)
SP=None
def spray(t,m,aim,n=5200,sp=10.):
    global SP
    if SP is None:
        g=np.random.default_rng(7);D=np.array((DX,Y,1.03));d=np.array(aim)-D;d/=np.linalg.norm(d);v=d[None]*g.uniform(.45,1.25,n)[:,None]*sp+g.normal(0,1,(n,3))*np.array((2.0,.9,1.9));SP=(D+np.c_[g.uniform(-.45,.45,n),0*v[:,0],g.uniform(-.95,.95,n)],v,.0025+.017*g.random(n)**3.5,g.uniform(0,.30,n))
    P,v,R,t0=SP;a=t-t0;k=a>0;p=P+v*a[:,None]+np.array((0,0,-4.9))*a[:,None]**2;k&=p[:,2]>.05;k&=np.linalg.norm(p-np.array((.12,4.1,1.66)),axis=1)>1.3;w=v+np.array((0,0,-9.8))*a[:,None];return balls(p[k],R[k],m,w[k]*.55)
SH={}
def shot(f): SH[f.__name__]=f;return f
WZ=lambda t:W0
@shot
def 눈뜸():
    s=Room()
    def go(u,t):
        g=T_[0]+t;s.go(g,W0);k=ease((t-2.55)/.75);a=ease(t/1.3);p=(lerp(.10,.02,a),lerp(-.85,-.10,ease(t/4.5)),lerp(1.10,1.60,a));q=[lerp(x,y,k) for x,y in zip((lerp(.9,-.15,a),7.,lerp(1.75,1.35,a)),(-6.2,5.6,1.95))];x,z,r=bob(g);cam((p[0]+x,p[1]+k*1.2,p[2]+z),(q[0],q[1],q[2]+z),lerp(21,24,k),lerp(.20,0,a)+r+.03*math.sin(k*PI),0.)
    return go
@shot
def 칠판():
    s=Room()
    def go(u,t): g=T_[0]+t;s.go(g,W0);eye(((-.6,1.9,1.62),(-.85,7.4,1.62)),((-1.28,3.95,1.72),(-1.36,7.4,1.74)),u,23,24,t=g,k=.8)
    return go
@shot
def 끊긴글():
    s=Room()
    def go(u,t): g=T_[0]+t;s.go(g,W0);eye(((-1.50,5.00,1.70),(-1.50,7.4,1.90)),((-1.60,5.25,1.64),(-1.62,7.4,1.84)),u,22,21.8,t=g,k=.8)
    return go
@shot
def 벨():
    s=Room()
    def go(u,t): g=T_[0]+t;s.go(g,W0);s.ring(g);j=.010;cam((.60+j*math.sin(t*61),lerp(6.02,6.42,ease(u)),2.10+j*math.sin(t*47)),(1.02,7.4,2.42),36,.05+.012*math.sin(t*53),0.)
    return go
@shot
def 차오름():
    s=Room();w=wet()
    def go(u,t):
        g=T_[0]+t;z=lerp(W0,W1,u**.8);s.push=2.2;s.go(g,z,rough=.012);s.ring(g);s.drips(g,z,w);x,b,r=bob(g,1.4);cam((-1.62+.25*u+x,1.15+.45*u,z+.27+b),(-.55,7.4,z+.42),21,.04+r,0.)
    return go
@shot
def 앞문():
    s=Room();w=wet()
    def go(u,t): g=T_[0]+t;s.push=2.;s.go(g,W1,pt=3.5+t*1.6);s.drips(g,W1,w);eye(((.80,3.30,1.70),(1.35,7.4,1.02)),((1.20,4.45,1.62),(1.60,7.4,1.44)),u,23,25,t=g)
    return go
@shot
def 천장():
    s=Room();w=wet()
    def go(u,t): g=T_[0]+t;s.push=2.;s.go(g,W1);s.drips(g,W1,w);k=ease(t/.55);eye(((.75,2.35,1.55),(1.3,7.,1.7)),((.30,2.42,1.42),(.50,4.35,3.02)),0,22,21,t=g,e=lerp(k,1.0,0)) if k<1 else eye(((.30,2.42,1.42),(.50,4.35,3.02)),((.38,2.72,1.36),(.54,4.30,3.05)),(t-.55)/1.8,21,22,t=g)
    return go
BT=[.85]      # 문이 터지는 때(장면 시작부터 초). hr1_film 이 말에 맞춰 바꾼다
@shot
def 터짐():
    s=Room();w=wet();f,mp_=foam();m=mp();aim=(.15,3.6,1.55);sea=box((DX,Y+.30,1.0),(1.2,.05,2.3),M("문너머물",(.05,.45,.50),.3,emit=.8,var=.2),bv=0);st_=[None]
    def go(u,t):
        g=T_[0]+t;q=t-BT[0];s.push=2.4;s.go(g,W1+max(0,q)*.25,rough=.012 if q<0 else .05);sea.hide_render=q<0;s.back.hide_render=q>=0
        for o in list(st_[0] and [st_[0]] or []): drop(o)
        r=ease(t/(BT[0]-.10));wk=math.sin(t*7)*.04*(1-r);st_[0]=e=man(m,(((-.27,-.02,1.12),(-.25,.05,.86)),((.27,.12+.10*r,lerp(1.12,1.14,r)),(lerp(.26,.02,r),lerp(.05,.47,r),lerp(.86,1.03,r)))),(((-.09,.05+wk,.48),(-.09,.02,.02)),((.09,.02-wk,.48),(.09,-.04,.02))),lean=-.05*r+(max(0,q)*2.2 if q>0 else 0));e.matrix_basis=T(1.42+(-.8*q if q>0 else 0),lerp(5.95,6.72,r)-(5.*q if q>0 else 0),0)@Rz(-.06)
        if q>0:
            k=min(1.,q/.12);s.door.matrix_basis=T(DX+.48,Y-.03,0)@Rz(1.75*k)@Ry(.10*k);mp_.inputs[1].default_value=(0,q*3.,0);s.tmp.append(gush(q,f,aim));o=spray(q,w,aim);o and s.tmp.append(o)
        j=.05*math.exp(-max(0,q)*3) if q>0 else 0;x,b,r_=bob(g,.7);cam((.12+x+j*math.sin(t*71),4.15+.12*t-(.35*q if q>0 else 0),1.66+b+j*math.sin(t*59)),(1.42,7.3,1.36),24,r_+j*.5*math.sin(t*43),0.)
    return go
@shot
def 물속():
    s=Room(surface=False,fill=.55,sea=3.4);s.door.matrix_basis=T(DX+.48,Y-.03,0)@Rz(1.9);s.back.hide_render=True;g_=np.random.default_rng(5);n=900;B0=np.c_[g_.uniform(-1.6,2.6,n),g_.uniform(2.,7.3,n),g_.uniform(-1.,3.2,n)];R=.003+.016*g_.random(n)**3;bm=C.mat("기포",(.75,.95,1.),.12,emit=.25,var=0.);K.mesh("문밖바다",[(-8,24,-7),(12,24,-7),(12,24,13),(-8,24,13)],[(0,1,2,3)],seamat(4.2),smooth=False);C.light("AREA",(DX,Y+1.6,1.6),260.,(.45,.95,1.),1.6,(.6,3.,1.));wl=whale()
    for k,(e,*_) in enumerate(s.P): pass
    haze(.115,(.010,.115,.145))
    def go(u,t):
        g=T_[0]+t;s.go(g,1.);wl.matrix_basis=T(-5.5+2.2*t,14.5,2.0)@Rz(-PI/2+.10)
        for i,(e,a,r0,ph,w,k) in enumerate(s.P): e.matrix_basis=T(-1.2+3.6*((i*.618)%1),3.2+3.6*((i*.383)%1)-.35*t,.5+2.0*((i*.271)%1)+.12*math.sin(t*2+ph))@Euler((ph+t*1.1,ph*2+t*.8,ph)).to_matrix().to_4x4()
        z=(B0[:,2]+1+t*(.55+R*22))%4.2-1;p=np.c_[B0[:,0]+.06*np.sin(t*6+B0[:,1]*9),B0[:,1]-.4*t,z];s.tmp.append(balls(p,R,bm));cam((.55+.05*math.sin(t*1.4),4.55-.25*t,1.52-.24*t),(1.55-.05*t,7.4,1.30+.20*t),22,.16*ease(t/1.8)+.03*math.sin(t*2),0.)
    return go
def arrows(s,t,wz,k,m):
    """시험지가 온 길: 빛나는 꼬리와 화살촉"""
    o=[]
    for i in s.pick:
        a=[s.paper(i,t-d,wz) for d in np.linspace(min(6.5*k,t-.05),.02,26)]
        if k<.05: continue
        P=np.array(a);P[:,2]=wz+.045;o.append(K.cords("꼬리",[P],.0085,m,res=3));d=P[-1]-P[-2];d/=np.linalg.norm(d)+1e-9;n=np.array((-d[1],d[0],0));c=P[-1]+d*.03;o.append(K.mesh("촉",[c+d*.075,c+n*.050-d*.03,c-n*.050-d*.03],[(0,1,2)],m,smooth=False))
    return o
@shot
def 시험지():
    s=Room(desks=True);am=M("화살",(1.,.20,.05),emit=4.5,var=0.);s.n2.hide_render=True;s.n1.hide_render=True
    s.pick=[i for i in range(len(s.P)) if 1.1<math.sqrt(s.P[i][2]**2+.34*s.P[i][5]*8)<3.2 and s.P[i][1]>PI*1.12][:10]
    def go(u,t):
        g=T_[0]+t;q=5.0+t*1.4;s.push=1.6;s.go(g,W1,pt=q)
        for a in arrows(s,q,W1,ease((t-1.55)/.8),am): s.tmp.append(a)
        k=ease(t/3.8);x,b,r=bob(g,.6);cam((lerp(.10,.38,k)+x,lerp(4.25,4.45,k),lerp(2.50,2.86,k)),(lerp(1.10,1.02,k),lerp(6.55,6.20,k),.44),21,r,0.)
    return go
@shot
def 문틈():
    s=Room(surface=True,fill=1.2,sea=3.,desks=False);s.chair.hide_render=True;[setattr(o,"hide_render",True) for o in s.chair.children_recursive];g_=np.random.default_rng(9);n=2600;x0=g_.uniform(-.46,.46,n);R=.0016+.0065*g_.random(n)**3;ph=g_.uniform(0,1,n);sp=g_.uniform(.8,1.6,n);an=g_.normal(0,.26,n);jm=C.mat("물줄기",(.75,1.,1.),.2,emit=.30,var=0.);gm=M("틈빛",(.50,1.,.98),emit=1.8,var=0.);box((DX,Y-.066,.030),(.94,.012,.040),gm,bv=0);C.light("AREA",(DX-.2,Y-1.2,.86),11.,(.85,1.,.97),.6,(DX,Y,.4));C.light("AREA",(DX,Y-.22,.07),6.,(.45,1.,.97),.4,(DX,Y-1.8,.1));haze(.10,(.020,.19,.215))
    def go(u,t):
        g=T_[0]+t;s.push=1.2;s.go(g,1.02,pt=5.+4.4*1.4+t);a=(ph+t*.95*sp)%1.;d=2.1*a**.62;p=np.c_[DX+x0+d*np.sin(an),Y-.08-d*np.cos(an),.035+.42*a**1.8+.03*np.sin(a*20+ph*9)];v=np.c_[np.sin(an),-np.cos(an),.35*a]*((1.5-a)[:,None])*7;s.tmp.append(balls(p,R*(1+.9*a),jm,v));eye(((.95,5.15,.62),(1.62,7.4,.52)),((1.22,5.70,.50),(1.70,7.4,.30)),u,21,22,t=g,k=.8)
    return go
@shot
def 오름():
    s=Room(hatch=1.95);w=wet();m=mp();st_=[None]
    def go(u,t):
        g=T_[0]+t;s.push=2.;s.go(g,.95,rough=.012);st_[0] and drop(st_[0]);c=t*1.55;z=.95+.62*c;ph=c*PI*1.0;a=math.sin(ph);A_=lambda k:(1.62+.17*k)
        e=man(m,(((-.24,.16,1.42+.16*a),(-.17,.27,A_(a)+.12)),((.24,.16,1.42-.16*a),(.17,.27,A_(-a)+.12))),(((-.13,.24,.60-.10*a),(-.11,.22,.16-.14*a)),((.13,.24,.60+.10*a),(.11,.22,.16+.14*a))),lean=-.06);e.matrix_basis=T(hx,hy-.56,z-.55);st_[0]=e
        dr=[(hx+x_,hy-.56+y_,z+.1-((t*1.3+q)%1.)**2*2.2) for x_,y_,q in((-.15,0,.1),(.12,-.05,.4),(-.05,.06,.7),(.18,.03,.9),(0,-.1,.25))];s.tmp.append(balls(dr,[.010]*5,w,[(0,0,-3)]*5));x,b,r=bob(g,.7);cam((-.30+x,2.35+.10*t,1.28+.12*t+b),(.58,4.2,lerp(2.35,2.85,ease(u))),21,.03+r,0.)
    return go
# ---- 지하철 ----
TILT=.33     # 손잡이가 뒤(-y)로 기운 각. 속도를 올리는 중이라는 단서
class Sub:
    def __init__(s,side=False):
        C.reset();wl=M("칸벽",(.62,.64,.62),.35,var=.06);fl=M("칸바닥",(.15,.16,.17),.28,var=.14);ce=M("칸천장",(.55,.57,.56),.6);seat=M("의자",(.05,.24,.21),.8,var=.12,bump=.2,bscale=60);stl=M("봉",(.62,.64,.66),.18,1.);lt=M("칸등",(.92,1.,.95),emit=3.2,var=0.);dk=M("고무",(.02,.02,.022),.6);dr=M("칸문",(.48,.50,.51),.28,.8,var=.06);s.st=[];W_=1.40;H_=2.35;y0,L=-2.2,10.8;P=5.2;d0=3.4;s.d0=d0;yc=y0+L/2;Z1=y0+L
        s.fl=[boxes([((0,(y0-.5)/2-.05,-.04),(2*W_,abs(y0)+.4-.0,.08)),((0,(.5+Z1)/2,-.04),(2*W_,Z1-.5,.08)),((-.95,0,-.04),(.9,1.0,.08)),((.95,0,-.04),(.9,1.0,.08))],fl)]
        box((0,yc,H_+.04),(2*W_,L,.08),ce,bv=0);A=[];Dx=[];Gk=[];Sx=[];win=[]
        for a in(-1,1):
            x=a*W_;A+=[((x,yc,.42),(.07,L,.84)),((x,yc,2.16),(.07,L,.40))]
            for k in(-1,0,1):
                y=d0+k*P
                if y+.9<y0 or y-.9>Z1: continue
                A+=[((x,y+e*.78,1.4),(.09,.16,2.0)) for e in(-1,1)]
                Dx+=[((x-a*.012,y+e*.345,.42),(.05,.68,.84)) for e in(-1,1)]+[((x-a*.012,y+e*.345,1.90),(.05,.68,.26)) for e in(-1,1)]+[((x-a*.012,y+e*.63,1.3),(.05,.10,1.)) for e in(-1,1)]+[((x-a*.012,y+e*.07,1.3),(.05,.12,1.)) for e in(-1,1)];Gk.append(((x-a*.03,y,1.0),(.03,.014,2.0)))
                for e in(-1,1): K.cords("봉",[[(a*.90,y+e*.95,.0),(a*.90,y+e*.95,H_)]],.017,stl,res=3)
                if y+P/2<Z1: A.append(((x,y+P/2,1.35),(.08,.14,1.2)));Sx+=[((a*(W_-.27),y+P/2,.43),(.46,3.5,.12)),((a*(W_-.08),y+P/2,.72),(.10,3.5,.50)),((a*(W_-.20),y+P/2,.20),(.30,3.4,.34))]
        boxes(A,wl);boxes(Dx,dr);boxes(Gk,dk);boxes(Sx,seat);K.cords("긴봉",[[(a*.62,y0,1.98),(a*.62,Z1,1.98)] for a in(-1,1)],.017,stl,res=3);s.m=(dk,wl)
        s.ys=[y for y in np.arange(-1.2,Z1-.4,.42)]
        # 앞 끝: 옆 칸으로 가는 문(캄캄함)
        boxes([((a*.93,Z1,1.18),(.94,.08,2.36)) for a in(-1,1)]+[((0,Z1,2.22),(.95,.08,.26))],wl);box((0,Z1-.02,1.04),(.92,.05,2.06),dr,bv=.01);box((0,Z1-.05,1.40),(.60,.012,1.02),M("캄캄유리",(.004,.006,.009),.08),bv=0);box((.36,Z1-.07,1.02),(.04,.05,.26),stl,bv=.006)
        s.n2=lab("2",.62,M("번호2",G2,emit=5.,var=0.),(0,Z1-.075,1.46),ex=.008);C.light("POINT",(0,Z1-.4,1.5),2.2,G2,.08)
        box((-W_+.02+.08,d0,2.12),(.05,.42,.30),dk,bv=.02);s.n1=lab("1",.27,M("번호1",R1,emit=5.,var=0.),(-W_+.135,d0,2.115),(PI/2,0,PI/2),ex=.008);C.light("POINT",(-W_+.32,d0,2.1),1.4,R1,.05)
        boxes([((a*.30,y,H_-.01),(.14,1.9,.03)) for a in(-1,1) for y in np.arange(-1.,Z1,2.4)],lt)
        for y in np.arange(-1.,Z1,2.4): C.light("AREA",(0,y,H_-.06),12.,(.86,1.,.94),.8,(0,y,0))
        # 왼쪽 창밖: 불 켜진 승강장(가만히 있다)
        tl=M("타일",(.80,.84,.78),.25,var=.08,coat=.4);bl_=M("띠",(.05,.32,.55),.4);yl=M("노란점자",(.85,.60,.04),.6);pl=M("승강장바닥",(.42,.42,.40),.35,var=.10);wa=M("승강장등",(1.,.90,.68),emit=6.,var=0.);bn=M("벤치",(.45,.22,.08),.5);px=-6.2
        box((-4.0,yc,-.06),(4.9,L+16,.12),pl,bv=0);box((-1.95,yc,.004),(.30,L+16,.012),yl,bv=0);box((px,yc,1.6),(.1,L+16,3.6),tl,bv=0);box((px+.06,yc,2.15),(.02,L+16,.26),bl_,bv=0);boxes([((px+.056,y,1.2),(.012,.012,2.4)) for y in np.arange(-9,19,.40)]+[((px+.056,yc,z),(.012,L+16,.010)) for z in np.arange(.2,2.,.30)],M("줄눈",(.45,.48,.44),.9));box((-4.,yc,3.3),(4.9,L+16,.1),ce,bv=0);boxes([((-3.6,y,3.2),(.30,1.7,.06)) for y in np.arange(-7,18,2.6)],wa);boxes([((-3.2,y,1.6),(.42,.42,3.2)) for y in(-2.6,6.6,12.)],tl);boxes([((-5.6,4.6,.46),(.46,1.9,.06)),((-5.6,3.9,.22),(.4,.08,.44)),((-5.6,5.3,.22),(.4,.08,.44))],bn);box((px+.08,3.3,1.62),(.03,1.3,.55),M("빈안내판",(.88,.90,.86),.5,emit=1.2),bv=.01)
        for y in(-1.,3.4,7.6): C.light("AREA",(-3.6,y,3.1),120.,(1.,.90,.70),1.5,(-3.6,y,0))
        C.light("AREA",(-2.0,d0,2.2),34.,(1.,.90,.70),1.,(0,d0,.6))
        # 오른쪽 창밖: 캄캄한 굴
        box((3.0,yc,1.2),(.1,L+16,4.),M("굴",(.012,.014,.018),.9,var=.2),bv=0);world((.05,.062,.07))
    def go(s,t,k=1.):
        """손잡이: 뒤로 기운 채 아주 조금 떨린다"""
        for o in s.st: drop(o)
        dk,wl=s.m;S_=[];R=[];q=np.linspace(0,2*PI,17)
        for a in(-1,1):
            for j,y in enumerate(s.ys):
                w=TILT*k+.012*math.sin(t*7+j*1.7)+.010*math.sin(t*11.3+j);c,sn=math.cos(w),math.sin(w);f=lambda x,z:(a*.62+x,y-z*sn,1.965-z*c);S_.append([f(0,0),f(0,.27)]);R.append([(a*.62,y+.066*math.cos(b)*c-(.335+.070*math.sin(b))*sn,1.965-(.335+.070*math.sin(b))*c-.066*math.cos(b)*sn) for b in q])
        s.st=[K.cords("끈",S_,.011,dk,res=2),K.cords("고리",R,.010,wl,res=2)]
@shot
def 솟음():
    s=Sub()
    def go(u,t): g=T_[0]+t;s.go(g);k=ease(t/1.05);x,b,r=bob(g);cam((.0+x,lerp(-.05,.35,k),lerp(.16,1.56,k)+b),(lerp(.25,-.05,k),9.,lerp(1.15,1.45,k)),21,lerp(.10,0,k)+r,0.)
    return go
@shot
def 승강장문():
    s=Sub()
    def go(u,t): g=T_[0]+t;s.go(g);k=ease(t/.85);eye(((.0,.45,1.56),(-.05,9.,1.45)),((.34,1.75,1.56),(-1.75,4.15,1.62)),0,21,21.5,t=g,e=k)
    return go
@shot
def 옆칸():
    s=Sub()
    def go(u,t): g=T_[0]+t;s.go(g);k=ease(t/.55);j=ease((t-.4)/1.8);eye(((.34,1.75,1.56),(-1.75,4.15,1.62)),((lerp(.10,.03,j),lerp(2.6,5.2,j),1.55),(0.,10.,1.52)),0,21.5,23,t=g,e=k)
    return go
@shot
def 손잡이():
    s=Sub()
    def go(u,t): g=T_[0]+t;s.go(g);eye(((.55,2.62,1.50),(-1.4,2.95,1.72)),((.46,3.05,1.50),(-1.4,3.30,1.74)),u,21,22.5,t=g,k=.7)
    return go
@shot
def 끝():
    s=Sub()
    def go(u,t): g=T_[0]+t;s.go(g);eye(((.87,.05,1.48),(-1.15,5.0,1.72)),((.85,.36,1.48),(-1.15,5.05,1.73)),u,17.6,18.2,t=g,k=.8)
    return go
# ---- 1편 둘러보기형(힌트를 하나씩 찾고, 마지막에 문을 고른다) ----
@shot
def 종이옴():
    """시험지가 앞문 쪽에서 보는 사람 쪽으로 떠내려온다"""
    s=Room();s.n1.hide_render=False
    def go(u,t): g=T_[0]+t;s.push=1.4;s.go(g,W0,pt=2.6+t*1.5);eye(((1.42,2.75,1.62),(1.22,6.8,.98)),((1.32,3.15,1.50),(1.12,6.1,.90)),u,20.5,21,t=g,k=.8,r1=.02)
    return go
@shot
def 천장물():
    """천장 문을 올려다보고, 떨어지는 물방울 가까이로 다가간다"""
    s=Room();w=wet()
    def go(u,t):
        g=T_[0]+t;s.go(g,W0);s.drips(g,W0,w);k=ease(t/.6);j=ease((t-.6)/3.4);eye(((1.15,2.70,1.50),(1.1,6.4,1.2)),((lerp(.22,.34,j),lerp(2.35,3.22,j),lerp(1.50,1.58,j)),(lerp(.50,.60,j),4.30,lerp(3.0,3.02,j))),0,21.5,22,t=g,e=k)
    return go
def note(s):
    """앞문 밑으로 들어온 쪽지"""
    def f():
        box((0,0,0),(.42,.30,.002),M("쪽지",(.93,.86,.62),.85,emit=.16,var=.05),bv=0);ik=M("쪽지글",(.03,.03,.05),.8,var=0.)
        for q,y in(("여긴 물 없어요",.045),("문 여세요",-.090)): [lab(q,.086,ik,(dx,y+dy,.0022),(0,0,0),pen=True,ex=0) for dx,dy in((0,0),(.0016,.0008),(-.0012,.0012))]
    return grp(f)[0]
@shot
def 쪽지():
    s=Room();e=note(s);[setattr(o,'hide_render',True) for i,p in enumerate(s.P) if i%3==0 for o in p[0].children_recursive];s.P=[p for i,p in enumerate(s.P) if i%3]
    def go(u,t):
        g=T_[0]+t;s.push=1.8;s.go(g,W0,pt=6.+t*1.2)
        q=np.clip((t-.25)/1.9,0,1);q=1-(1-q)**2;x,y=lerp(DX-.04,1.44,q),lerp(Y+.24,5.92,q);d=.42*max(0,1-max(0,t-.25)/.75)**1.5;e.matrix_basis=T(x,y,float(s.h(x,y,g,W0))+.040-d)@Rz(lerp(-.75,.02,ease(q*1.05))+.03*math.sin(t*1.6))@Euler((.05*math.sin(t*2.1)+.25*(d>0)*d,.05*math.sin(t*2.6),0)).to_matrix().to_4x4()
        k=ease((t-1.35)/1.15);b=ease((t-2.6)/3.);x_,z_,r=bob(g,.6);cam((lerp(1.02,1.40,k)+x_,lerp(4.35,5.12,k),lerp(1.62,lerp(1.46,1.50,b),k)+z_),(lerp(1.62,1.44,k),lerp(7.0,5.98,k),lerp(.50,.66,k)),lerp(22,lerp(27,31,b),k),r,0.)
    return go
KN=[.25,.67,1.09]      # 두드리는 때(장면 시작부터 초)
@shot
def 노크():
    """문을 두드린다: 문짝이 튀고 물결이 인다"""
    s=Room();b0=s.door.matrix_basis.copy()
    def f():
        m_=M("유리너머",(.002,.004,.005),.9,var=0.);q=np.linspace(0,2*PI,49)[:-1];P=[(.108*np.sign(math.cos(a))*abs(math.cos(a))**.72,0,max(0.,.075+.092*np.sign(math.sin(a))*abs(math.sin(a))**.80)) for a in q];K.mesh("등받이",[(0,0,.075)]+P,[(0,i+1,(i+1)%48+1) for i in range(48)],m_,smooth=False)
    sh=grp(f)[0];sh.parent=s.door;sh.matrix_parent_inverse=Matrix()
    def go(u,t):
        g=T_[0]+t;a=sum(math.exp(-(t-k)*17)*math.cos((t-k)*62) for k in KN if t>=k);n=sum(1 for k in KN if t>=k);s.push=1.6+1.5*min(1,n)*math.exp(-max(0,t-KN[0])*.6);s.go(g,W0,pt=9.+t*1.2);s.door.matrix_basis=b0@T(0,-.020*a,0)@Ry(.006*a);q=ease((t-.45)/1.5);sh.matrix_basis=T(-.50+.03*math.sin(t*.9),-.0760,1.396)@Matrix.Diagonal((1.15,1.,max(.01,1.85*q),1.));x,z,r=bob(g,.5);j=.010*a;bk=ease((t-1.15)/1.1)
        cam((1.42+x+j,5.62-.55*bk,1.52+z+j*.6),(1.70,7.4,lerp(1.60,1.82,bk)),25,.02+r+j*.6,0.)
    return go
@shot
def 앞문W():
    s=Room();w=wet()
    def go(u,t): g=T_[0]+t;s.push=2.4;s.go(g,W1,pt=3.5+t*2.4);s.drips(g,W1,w);eye(((.95,3.70,1.66),(1.45,7.4,1.36)),((1.22,4.45,1.62),(1.60,7.4,1.44)),u,24,25,t=g)
    return go
@shot
def 천장그대로():
    """벨이 울린 뒤에도 천장 물방울은 아까와 똑같이 떨어진다"""
    s=Room();w=wet()
    def go(u,t): g=T_[0]+t;s.push=2.2;s.go(g,W1,rough=.008);s.drips(g,W1,w);eye(((.34,3.02,1.62),(.60,4.30,3.0)),((.36,3.16,1.62),(.61,4.32,3.0)),u,22,23,t=g,k=1.2)
    return go
@shot
def 두문():
    """두 문이 한 화면에: 왼쪽 위 2번, 오른쪽 1번"""
    s=Room();w=wet()
    def go(u,t): g=T_[0]+t;z=lerp(W1,W1+.10,min(1,t/3.));s.push=2.4;s.go(g,z,pt=5.+t*2.4,rough=.010);s.drips(g,z,w);eye(((.30,.62,1.50),(.86,7.,2.22)),((.40,.95,1.52),(.92,7.,2.52)),min(1,t/3.),21,22,t=g,k=1.3)
    return go
if __name__=="__main__":
    n,t,u,o,w,spp=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6]);bpy.context.scene.render.threads_mode="FIXED";T_[0]=float(sys.argv[7]) if len(sys.argv)>7 else 1.;f=SH[n]();r=bpy.context.scene.render;r.threads_mode="FIXED";r.threads=1;f(u,t);C.render(o,(w,w*16//9),spp);print(n,"완료",flush=True)
