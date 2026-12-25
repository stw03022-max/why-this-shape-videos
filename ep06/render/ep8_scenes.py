"""운전대 편 장면. 짓기() -> 움직이기(u 0~1, 초). 사람은 나오지 않고 회색 시험 인형만 나온다"""
from ep8_kit import *
def st(exp=.40): start(exp);return mats8()
hands=lambda R,a=.12:[R.rim(-PI/2+a),R.rim(PI/2-a)]
def shake(q,th,a=.05): return a*math.exp(-max(q-th,0)*6)*math.sin(q*82)*(q>=th)
VX=7.5;DD=.62
def shift(t): return VX*t if t<0 else DD*(1-math.exp(-VX*t/DD))        # 부딪힌 뒤 초 -> 차가 더 나아간 거리(=찌그러진 길이)
class Crash:
    """벽에 부딪히는 자른 차 한 대. at(부딪힌 뒤 초, 기둥이 밀린 길이, 짧아진 길이, 허리 앞으로, 기울기, 목)"""
    def __init__(s,m,old=True,net=False,wallon=True):
        s.e,s.cr,s.roll=half(m,old);s.D=Dummy(m);s.R=Rod(m,old,net=net);s.R2=.205
        if wallon: barrier(m,2.12);s.deb=debris(m,46,5,4.2,[m["glass"],m["chrome"],m["teal" if old else "new"]]);s.sp=sparks6(m,40)
        else: s.deb=s.sp=None
    def at(s,t,back=0.,cut=0.,hx=0.,lean=-.06,neck=.05,up=0.,crush=None,wfwd=0.,hz=0.):
        X=shift(t);d=max(X,0) if crush is None else crush;s.X=X;s.e.matrix_basis=T(X,0,.012*math.sin(X*5) if t<0 else 0)@Ry(.030*ss(t,0,.06)*math.exp(-max(t,0)*3));s.cr(d);s.roll(X);o=V((X,0,0));G=o+GB-V((back+cut,0,0))*1.+V((0,0,.02*back/.36));W=o+WH-V((back,0,-up))+V((wfwd,0,-wfwd*.48));u=s.R.set(G,W,cut);s.D.set(o+HIP+V((hx,0,hz)),lean,neck,hands(s.R),[o+f for f in FEET])
        if s.deb: s.deb(t*1.25,(2.0,.5,.7));s.sp(0<t<.06,(2.05,-.05,.55),t*4,.55)
        return X
def bar(k): return clamp(k)
# ---- 0 찌름 ----
def s_hook():
    m=st(.45);room8(m,"old");K_=Crash(m);TH=.86
    def p(u,q):
        t=(q-TH) if q<TH else (q-TH)*.16;b=ss(t,.012,.115);X=K_.at(t,.375*b,0,.075*ss(t,0,.06)-.035*ss(t,.085,.16),-.04+.15*ss(t,0,.07)-.20*ss(t,.085,.18),.05+.42*ss(t,.03,.10),.05*b);k=ease((q-.98)/.85);s_=shake(q,TH,.06);Xc=X if q<TH else X*.6;j=ss(q,.35,TH)
        scam((lerp(Xc+lerp(.15,-.10,j),.62,k),lerp(-4.7,-2.75,k),lerp(1.66,1.38,k)+s_),(lerp(Xc+lerp(.72,1.02,j),.62,k),.25,lerp(.80,.86,k)+s_),lerp(lerp(41,37,j),45,k))
    return p
# ---- 1 느리게 ----
def s_slow():
    m=st(.45);room8(m,"old");K_=Crash(m)
    def p(u,q):
        t=lerp(-.012,.135,clamp(q/3.7)**1.15);b=ss(t,.008,.115);K_.at(t,.375*b,0,.075*ss(t,0,.06)-.03*ss(t,.09,.14),-.04+.15*ss(t,0,.07)-.16*ss(t,.09,.14),.05+.35*ss(t,.03,.10),.05*b);k=ease(u);scam((lerp(2.75,1.55,k),lerp(-2.9,-2.35,k),lerp(1.75,1.50,k)),(lerp(1.25,.66,k),.25,lerp(.70,.86,k)),lerp(43,45,k))
    return p
# ---- 2 쇠막대만 / 창 ----
def s_ghost():
    """차체가 비치고 쇠막대 하나만 남는다. 빛이 앞쪽까지 타고 간다"""
    m=st(.45);room8(m);K_=Crash(m,wallon=False);keep=("자른금",);F_=fader([o for o in K_.e.children_recursive if not o.name.startswith(keep)]);r=torus(.045,.011,m["tipr"]);r2=C.light("POINT",(0,-.2,1),0,(1.,.25,.05),.05)
    def p(u,q):
        K_.at(0,crush=0.);F_(.93*ss(q,.05,.75));w=ss(q,.55,1.75);c=WH.lerp(GB,w);r.matrix_basis=frame(c,c+K_.R.u,1.);show(r,.45<q<2.2);r2.location=c+V((0,-.2,.1));r2.data.energy=5*(.45<q<2.2);k=ease(q/3.0);scam((lerp(.35,1.05,k),lerp(-3.4,-4.1,k),lerp(1.50,1.62,k)),(lerp(.25,.70,k),.3,lerp(.92,.78,k)),lerp(48,45,k))
    return p
def noroof(all_=True):
    """지붕과 앞기둥을 치운다: 자막 자리에 흰 지붕선이 지나가지 않게"""
    for o in C.bpy.data.objects:
        if o.type in("MESH","CURVE") and not o.hide_render:
            z=[(o.matrix_world@V(c)) for c in o.bound_box];hi=max(v.z for v in z);lo=min(v.z for v in z)
            if (all_ and o.name.startswith("지붕")) or (o.name.startswith("자른금") and lo>1.3) or (all_ and hi>1.25 and lo>.8 and o.name.split(".")[0] in("앞기둥","기둥","유리")): o.hide_render=True
def s_spear():
    """기둥 앞쪽에서 인형 쪽을 본다. 운전대가 사라지고 끝이 뾰족한 창이 된다"""
    m=st(.45);room8(m);K_=Crash(m,wallon=False);F_=fader([o for o in K_.e.children_recursive if not o.name.startswith("자른금")]);W_=fader(list(K_.R.w.children_recursive));noroof(False);tip=cyl(.034,m["col"],.0015);dot,_=grp(lambda:[torus(a,.0045,m["sens"]) for a in(.030,.062)])
    def p(u,q):
        K_.at(0,crush=0.,lean=-.02);F_(.93);w=ss(q,.45,1.0);W_(w);G=GB;U=K_.R.u;between(tip,WH-U*.02,WH+U*(.03+.21*ss(q,.6,1.25)));show(tip,q>.45);c=K_.D.chest();dot.matrix_basis=T(*(c+V((.012,0,.03))))@Ry(PI/2)@S1(.95+.14*math.sin(q*9));show(dot,q>.95)
        h=[V((.10,.12,.72)),V((.10,.56,.72))];hh=hands(K_.R);K_.D.set(HIP,-.02,.05,[a.lerp(b,ease((q-.3)/.8)) for a,b in zip(hh,h)],FEET);k=ease(u);scam((lerp(1.75,1.20,k),lerp(-1.9,-1.05,k),lerp(1.10,.98,k)),(lerp(.45,.18,k),.32,lerp(.86,.93,k)),lerp(42,46,k))
    return p
# ---- 3 접히면 ----
GS=V((.40,0,-.17));WS=V((-.36,0,.17))
def s_idea():
    m=st(.40);studio8(at=(0,0,0));R=Rod(m);r=torus(.034,.006,m["sens"]);r2=torus(.034,.006,m["sens"])
    def p(u,q):
        c=.24*(ss(q,.80,1.15)-ss(q,1.35,1.65)+ss(q,1.72,2.02));U=(WS-GS).normalized();G=GS+U*c;R.set(G,WS,c+1e-3);md=G.lerp(WS,.5)
        for o,s_ in((r,-1),(r2,1)): o.matrix_basis=frame(md+U*s_*(.055+.04*(1-c/.24)),md+U*s_*2,1.)@S1(1+.08*math.sin(q*12));show(o,q>.35)
        k=ease(u);scam((lerp(-.70,.15,k),lerp(-1.75,-1.80,k),lerp(.45,.32,k)),(lerp(-.08,-.04,k),0,lerp(.02,.02,k)),lerp(43,45,k))
    return p
# ---- 4 옛 발명 ----
def gadgets(m):
    """세 가지 접히는 장치 모형(가위, 통, 용수철). 길이 방향 x. set(번호, 눌린 정도)"""
    E=[];L=.46;b=m["brs"];S_=[]
    def base(): box((0,0,-.030),(.62,.15,.022),m["wood"],bv=.005);[box((s_*.265,0,.005),(.022,.085,.07),b,bv=.004) for s_ in(-1,1)] if 0 else None
    for i in range(3):
        e,_=grp(base);E.append(e);z=.022;P=dict(e=e,l=cyl(.0135,m["col"]),r=cyl(.0135,m["col"]),d1=cyl(.034,b),d2=cyl(.034,b),x=[])
        if i==0: P["x"]=[box((0,0,0),(1,.007,.011),m["spr"],bv=0) for _ in range(12)]+[cyl(.006,b) for _ in range(6)]
        if i==1: P["x"]=[cyl(.030,b),cyl(.022,m["chrome"])]
        if i==2: c=bpy.data.curves.new("용수철","CURVE");c.dimensions="3D";c.bevel_depth=.0052;c.bevel_resolution=3;q=c.splines.new("POLY");q.points.add(219);c.materials.append(m["spr"]);o=bpy.data.objects.new("용수철",c);bpy.context.collection.objects.link(o);P["x"]=[o]
        for o in[P["l"],P["r"],P["d1"],P["d2"]]+P["x"]: o.parent=e;o.matrix_parent_inverse=Matrix()
        S_.append(P)
    def put(i,k):
        P=S_[i];z=.018;a=-.11+.0*k;b_=lerp(.16,-.005,k);xr=b_+.15;X=lambda o,p,q:setattr(o,"matrix_basis",frame(p,q));X(P["l"],(-.29,0,z),(a,0,z));X(P["r"],(b_,0,z),(xr,0,z));X(P["d1"],(a-.006,0,z),(a+.006,0,z));X(P["d2"],(b_-.006,0,z),(b_+.006,0,z));w=b_-a-.012
        if i==0:
            n=6;dx=w/n;h=math.sqrt(max(.072**2-dx**2,1e-5))
            for j in range(n):
                x=a+.006+dx*(j+.5)
                for s_ in(0,1): o=P["x"][2*j+s_];o.matrix_basis=T(x,(-.006,.006)[s_],z)@Ry((1,-1)[s_]*math.atan2(h,dx))@Matrix.Diagonal((.072,1,1,1))
                X(P["x"][12+j],(x,-.013,z),(x,.013,z))
        if i==1: X(P["x"][0],(a,0,z),(a+.15,0,z));X(P["x"][1],(a+.02,0,z),(b_,0,z))
        if i==2: t=np.linspace(0,1,220);y=a+.006+w*t;P["x"][0].data.splines[0].points.foreach_set("co",np.c_[y,.027*np.cos(t*2*PI*9),z+.027*np.sin(t*2*PI*9),1+0*t].astype("f4").ravel());P["x"][0].data.update_tag()
    return E,put
def plan(m,at,w=.70,h=.27,rot=0.):
    """장치 밑에 깔린 옛 도면"""
    def f():
        K.mesh("종이",[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m["paper"],smooth=False);a=w/2-.015;b=h/2-.015;K.cords("선",[[(-a,-b,.001),(a,-b,.001),(a,b,.001),(-a,b,.001),(-a,-b,.001)],[(-a,-b+.022,.001),(a*.55,-b+.022,.001)],[(-.31,b-.018,.001),(-.05,b-.018,.001)],[(-.31,b-.030,.001),(-.12,b-.030,.001)]],.0011,m["ink"],res=0)
    e,_=grp(f);e.matrix_basis=T(*at)@Rz(rot);return e
def lampdesk(k=1.): night((.045,.034,.026),(.020,.016,.016),(.008,.007,.009),1.);C.light("AREA",(-.7,-.35,1.15),19*k,(1.,.76,.48),.28,(0,.1,0));C.light("AREA",(.9,.7,.8),7*k,(.45,.62,1.),.4,(0,.1,0));C.light("AREA",(.1,-1.1,.5),5*k,(1.,.80,.60),.4,(0,.1,0))
def s_patent():
    m=st(.40);lampdesk();box((0,0,-.10),(6,6,.1),m["desk"],bv=0);E,put=gadgets(m);Y=(-.27,.03,.33);[(e.__setattr__("matrix_basis",T(0,y,.0)),plan(m,(0.02,y+.01,-.0485),rot=r)) for e,y,r in zip(E,Y,(.03,-.025,.02))];haze(.02,(.05,.04,.03))
    def p(u,q):
        for i in range(3): a=.25+.50*i;put(i,ss(q,a,a+.24)-.93*ss(q,a+.42,a+.75))
        k=ease(q/2.3);scam((lerp(-.42,.30,k),lerp(-1.10,-1.02,k),lerp(.86,1.02,k)),(lerp(-.02,.02,k),lerp(-.02,.06,k),0),lerp(43,45,k))
    return p
def s_drawer():
    """서랍에 넣고 닫는다. 그 뒤로 낮과 밤이 여러 번 지나간다"""
    m=st(.40);lampdesk(1.05);w=m["desk"];TH=.86
    [box((sx*.60,.45,-.42),(.10,1.,.84),w,bv=.01) for sx in(-1,1)];box((0,.45,.27),(1.30,1.,.10),w,bv=.012);box((0,.45,-.52),(1.10,.9,.62),w,bv=.0);box((0,-.045,-.36),(1.06,.03,.24),w,bv=.012);K.cords("손잡이",[[(-.09,-.085,-.36),(.09,-.085,-.36)]],.010,m["brs"],res=3);box((0,.95,.0),(1.1,.03,.5),m["dark"],bv=0)
    def dr():
        box((0,0,.0),(1.06,.03,.38),w,bv=.012);box((0,.42,-.16),(1.02,.82,.02),m["wood"],bv=0);[box((sx*.50,.42,-.02),(.02,.82,.28),m["wood"],bv=0) for sx in(-1,1)];box((0,.83,-.02),(1.02,.02,.28),m["wood"],bv=0);K.cords("손잡이",[[(-.11,-.075,.02),(.11,-.075,.02)],[(-.11,-.075,.02),(-.11,0,.02)],[(.11,-.075,.02),(.11,0,.02)]],.011,m["brs"],res=3);E,put=gadgets(m);[(put(i,.02),setattr(e,"matrix_basis",T(0,.16+.24*i,-.10)@Rz((.04,-.03,.05)[i])),plan(m,(.02,.17+.24*i,-.147),.74,.23,(.03,-.05,.04)[i])) for i,e in enumerate(E)]
    e,_=grp(dr);sun=C.light("AREA",(-1.2,-1.2,.9),0,(1.,.66,.34),.20,(0,0,.0));cars=[]
    for i,(c1,c2) in enumerate((((.03,.25,.27),(.80,.76,.64)),((.42,.03,.03),(.75,.70,.60)),((.62,.40,.08),(.10,.10,.11)),((.10,.16,.36),(.80,.78,.72)))): q_=tcar(m,test=False,lights=False,col=(C.mat("작은차%d"%i,c1,.26,coat=.9,var=.02),C.mat("작은지붕%d"%i,c2,.3,coat=.8,var=.02)));cars.append((q_[0],q_[2]))
    dust=[ball((0,0,-9),.0035,m["snow"],seg=6) for _ in range(40)];rg=np.random.default_rng(3);dv=[(rg.uniform(-.55,.55),rg.uniform(-.5,-.05),rg.uniform(.02,.30)) for _ in dust];T1=1.05
    def p(u,q):
        z=1-ss(q,.45,T1)**1.6;e.matrix_basis=T(0,-.045-.70*z,.0)
        for o,(a,b,c) in zip(dust,dv): g=max(q-T1,0);show(o,0<g<1.0);o.matrix_basis=T(a+.1*b*g,-.10+b*(1-math.exp(-g*4)),-.18+c*(1-math.exp(-g*5))-.10*g)@S1(max(.1,1-g))
        for i,(o,ro) in enumerate(cars): x=-1.05-.62*i+1.02*max(q-T1+.35,0);o.matrix_basis=T(x,.22,.322)@S1(.088);ro(x/.088);show(o,abs(x)<.95)
        g=max(q-T1-.1,0);a=g*8.5;sun.data.energy=70*max(math.sin(a),0)*(g>0);sun.location=(-1.5*math.cos(a),-1.0,.55+.6*abs(math.sin(a)));sun.rotation_euler=(V((0,0,0))-sun.location).to_track_quat("-Z","Y").to_euler();k=ease(q/2.6);s_=shake(q,T1,.012);scam((lerp(-.22,.10,k),lerp(-1.80,-2.15,k),lerp(1.55,.62,k)+s_),(0,lerp(-.25,.0,k),lerp(-.06,.10,k)+s_),lerp(42,46,k))
    return p
# ---- 5 둘로, 그물 ----
def s_net():
    m=st(.40);studio8();R=Rod(m,net=True);U=(WS-GS).normalized();N0=R.net
    def p(u,q):
        g=.13*ss(q,2.0-.55,2.0+.05)*(1-ss(q,2.55,2.95));G,W=GS-U*g,WS+U*g*.6;R.set(G,W,0);L=(WS-GS).length;md=GS.lerp(WS,.5);d=.055*(1-ss(q,1.35,2.0));between(R.a,G,md-U*(g*.55-.10*(g<=0)-.02+.0));between(R.b,md+U*(g*.55-.02),W);w=1-(1-clamp((q-2.35)/.55))**3;c=(md-U*.18).lerp(md-U*.18,1);n=c+V((.75*(1-w),-.30*(1-w)**2,-.33*(1-w)));N0.o.hide_render=q<2.30;N0.o.matrix_basis=frame(n,n+U,1.)@Rz((1-w)*5);N0.set(.36,0.)
        k=ease(q/4.);scam((lerp(-.50,.34,k),lerp(-1.55,-1.05,k),lerp(.46,.26,k)),(lerp(-.06,.0,k),0,lerp(.03,.01,k)),lerp(46,52,k))
    return p
# ---- 6 구겨짐 ----
def ramblock(m):
    def f(): soft(box((.16,0,0),(.32,.30,.30),m["head"],bv=.02));[K.mesh("빗금",[(x,-.151,-.10),(x+.03,-.151,-.10),(x+.09,-.151,.10),(x+.06,-.151,.10)],[(0,1,2,3)],m["yel"],smooth=False) for x in np.arange(.02,.24,.06)]
    return grp(f)[0]
def s_crumple(T0=.72,TH=2.18):
    def f():
        m=st(.40);studio8();R=Rod(m,net=True);U=(WS-GS).normalized();h=ramblock(m);sp=sparks6(m,26);M=frame(GS,GS-U,1.)
        def p(u,q):
            v=q-TH;c=.075*ss(q,T0,T0+.62)+(.160*(1-(1-clamp(v/.30))**2.4) if v>0 else 0);x=max(T0-q,0)*1.5;G=GS+U*c;R.set(G,WS,c+1e-4);R.g.matrix_basis=T(0,0,-9);h.matrix_basis=frame(G-U*x,G-U*(x+1),1.)@Ry(-PI/2)@T(0,0,0);sp(0<v<.12 or 0<q-T0<.1,tuple(G),q,.12);s_=shake(q,TH,.016)+shake(q,T0,.006)*(q<TH);k=ease(q/3.4);scam((lerp(.62,-.12,k),lerp(-1.18,-.95,k),lerp(.30,.30,k)+s_),(lerp(.08,-.050,k),0,lerp(.0,.045,k)+s_),lerp(50,55,k))
        return p
    return f
# ---- 7 비스듬히 ----
def s_bind():
    m=st(.40);studio8();R=Rod(m,net=True);U=(WS-GS).normalized();h=ramblock(m);n=V((U.z,0,-U.x)).normalized();n=n if n.z<0 else -n;hot=torus(.047,.007,m["tipr"]);l=C.light("POINT",(0,-.12,0),0,(1.,.15,.04),.03);sp=sparks6(m,24);TH=.84
    def p(u,q):
        v=q-TH;b=0 if v<0 else ss(v,0,.22);j=.0035*math.sin(q*75)*(v>.12)*(1-ss(v,1.6,2.1));c=.028*b;md=GS.lerp(WS,.5)+n*(-.012*b)+U*c*.5;G=GS+U*c+n*(-.0)-n*(-.17*b)+n*j;R.kink(G,md+n*(.045*b),WS,.36-.02*b,.16*b);R.g.matrix_basis=T(0,0,-9);d=(G-md).normalized();dd=(d-n*.55).normalized();x=.62*max(-v,0)/.42 if v<0 else 0;x=min(x,1.2);dr=(-U-n*(-.75)).normalized();h.matrix_basis=frame(G+dr*x,G+dr*(x+1),1.)@Ry(-PI/2)
        on=v>.10;show(hot,on and int(q*7)%2==0);at_=md+n*.045*b;l.location=at_+V((0,-.10,.02));l.data.energy=(1.1+.6*math.sin(q*30))*on;hot.matrix_basis=frame(at_,at_+(d*-1.),1.)@S1(1+.05*math.sin(q*30));sp(on and v<1.7 and int(q*8)%3<2,tuple(at_+V((0,-.05,0))),q,.09);s_=shake(q,TH,.012)+(.003*math.sin(q*70) if on and v<1.7 else 0);k=ease(q/3.4);scam((lerp(.70,.22,k),lerp(-1.40,-1.05,k),lerp(.26,.20,k)+s_),(lerp(.12,.05,k),0,lerp(-.05,-.03,k)+s_),lerp(46,52,k))
    return p
# ---- 8 얼굴 ----
def s_face():
    m=st(.45);room8(m,"old");K_=Crash(m,net=True);TH=1.52
    def p(u,q):
        t=(q-TH)*.9+.055 if q<.4 else 0;t=lerp(-.02,.16,clamp(q/2.6));w=ss(q,.45,TH);h=q>=TH;r=.030*math.exp(-max(q-TH,0)*7)*abs(math.sin(max(q-TH,0)*16));K_.at(t,.02,.17*ss(q,.15,.9),lerp(0,.175,w)-r,lerp(-.04,.68,w)-r*.8,lerp(.05,.22,w)-(.55*ss(q,TH,TH+.10) if h else 0));k=ease(q/2.5);X=K_.X;s_=shake(q,TH,.018);scam((X+lerp(1.50,.98,k),lerp(-2.2,-1.45,k),lerp(1.55,1.38,k)+s_),(X+lerp(.28,.36,k),.30,lerp(1.0,1.08,k)+s_),lerp(42,46,k))
    return p
# ---- 9~10 에어백 ----
def bagcar(m,wallon=True,R=.335,D=.28):
    K_=Crash(m,old=False,net=True,wallon=wallon);B_=Bag(m,R,D);fl=flaps(m);[setattr(o,"parent",None) for o in ()];return K_,B_,fl
def s_air():
    """그 사이에 공기를 채운다"""
    m=st(.45);room8(m,"new");K_,B_,fl=bagcar(m);T1=1.28;T2=1.80
    def p(u,q):
        t=lerp(-.015,.12,clamp(q/2.2));w=.30*ss(q,.25,1.3)+.70*ss(q,1.5,3.3);h=lerp(0,.14,w);K_.at(t,0,.12*ss(q,.2,1.0),h,lerp(-.04,.44,w),lerp(.05,.30,w));k=clamp((q-T1)/(T2-T1));k=1-(1-k)**2;W=K_.R.w.matrix_basis;fl(W,ss(q,T1-.06,T1+.08));c,r=K_.D.head();ch=K_.D.M@V((.02,0,.30));B_.set(k,W,((c,r),(ch,.135)),q,.3);e=ease(q/3.2);X=K_.X;scam((X+lerp(.72,.58,e),lerp(-2.55,-1.62,e),lerp(1.42,1.32,e)),(X+lerp(.24,.20,e),.32,lerp(.98,1.05,e)),lerp(44,45,e))
    return p
def s_burst():
    """운전자 어깨 너머에서 본 아주 느린 화면. 덮개가 갈라지고 천이 쏟아져 나온다"""
    m=st(.45);room8(m,"new");K_,B_,fl=bagcar(m,False);noroof();show(K_.D.T,1);C.light("AREA",(-.5,-.9,1.7),16,(1.,.90,.76),.3,(.3,.34,1.))
    def p(u,q):
        K_.at(0,crush=0.,cut=0,lean=-.16,hx=-.03);K_.D.set(HIP-V((.03,0,0)),-.16,.05,hands(K_.R,-.95),FEET);W=K_.R.w.matrix_basis;fl(W,ss(q,.12,.75));k=.02+.98*clamp((q-.28)/2.5)**1.25;c,r=K_.D.head();B_.set(k if q>.28 else 0,W,((c,r),),q*.22,.1);e=ease(q/3.);scam((lerp(-.28,-.42,e),lerp(-.72,-1.02,e),lerp(1.34,1.42,e)),(lerp(.34,.24,e),.33,lerp(.98,1.02,e)),lerp(40,36,e))
    return p
# ---- 11 너무 셌다 ----
def s_strong():
    m=st(.45);room8(m,"new");K_,B_,fl=bagcar(m,False,.35,.36);[o.__setattr__("hide_render",True) for o in ()];D=Dummy(m,.84,"dsh");dz=D.set;big=K_.D;big.set((0,0,-9));T1=1.24
    def p(u,q):
        K_.at(0,crush=0.);fw=1-ss(q,.05,.75);big.set((0,0,-9));v=q-T1;g=ss(v,.02,.20);back=.17*g-.03*ss(v,.4,1.);W=K_.R.w.matrix_basis;hip=V((.055-back-.21*fw,.34,.645));lean=lerp(.10-.10*fw,-.32,g)+.08*ss(v,.45,1.1);nk=.05-.62*ss(v,.0,.13)+.42*ss(v,.30,.9);a=ss(v,.03,.25);hh=hands(K_.R,.25);fr=[V((.12,.02,1.18)),V((.12,.66,1.18))];dn=[V((.22,.06,.86)),V((.22,.62,.86))];H=[p_.lerp(f_,a).lerp(d_,ss(v,.5,1.2)) for p_,f_,d_ in zip(hh,fr,dn)];D.set(hip,lean,nk,H,FEET);fl(W,ss(v,-.05,.05));k=clamp(v/.17);c,r=D.head();B_.set(1-(1-k)**2 if v>0 else 0,W,((c,r),(D.M@V((.02,0,.30)),.115)),q,.2);e=ease(q/4.);s_=shake(q,T1,.022);scam((lerp(1.10,.62,e),lerp(-2.05,-1.98,e),lerp(1.42,1.40,e)+s_),(lerp(.20,.10,e),.32,lerp(1.0,1.02,e)+s_),lerp(46,45,e))
    return p
def s_power():
    """빈자리에서 터뜨려 본다. 공을 멀리 날려 버릴 만큼 세다"""
    m=st(.45);room8(m,"new");K_,B_,fl=bagcar(m,False,.36,.40);T1=.42;b=ball((0,0,-9),.115,m["yel"],seg=40);e_=grp(lambda:[torus(.1155,.004,m["blk"]),cyl_((0,0,-.62),(0,0,-.115),.012,m["chrome"]),cyl_((0,0,-.64),(0,0,-.62),.10,m["dark"])])[0];rg=np.random.default_rng(5);D_=[ball((0,0,-9),.006,m["snow"],seg=6) for _ in range(46)];dv=[(rg.normal(0,1),rg.normal(0,1),rg.uniform(.2,1.)) for _ in D_]
    def p(u,q):
        K_.at(0,crush=0.);K_.D.set((0,0,-9));v=q-T1;W=K_.R.w.matrix_basis;fl(W,ss(v,-.05,.04));k=clamp(v/.13);w=max(v-.02,0);wb=.02*math.sin(w*34)*math.exp(-w*4);B_.set((1-(1-k)**2)*(1+wb) if v>0 else 0,W,(),q*.5,.2);c=V((.06-1.9*w,.34,1.12+1.15*w-2.6*w*w));b.matrix_basis=T(*c)@Ry(-w*9);e_.matrix_basis=T(.06,.34,1.12)@T(0,0,-.62)@Ry(-1.0*ss(w,0,.30))@T(0,0,.62)
        for o,(a,d,g) in zip(D_,dv): show(o,0<v<1.);n=1-math.exp(-max(v,0)*5);o.matrix_basis=W@T(a*.32*n,d*.32*n,.10+g*.62*n)@S1(max(.1,1-v))
        e=ease(q/1.5);s_=shake(q,T1,.035);scam((lerp(.95,.80,e),lerp(-2.05,-2.15,e),lerp(1.32,1.40,e)+s_),(lerp(.16,.02,e),.32,lerp(1.02,1.08,e)+s_),44)
    return p
# ---- 12 세기를 바꾼다 ----
def s_tune():
    """앞에 앉은 인형에는 약하게, 뒤에 앉은 인형에는 크게"""
    m=st(.45);room8(m,"new");Z=[];TM=(2.30,2.72)
    for i,(y,dx,sc,sh,rr,dd) in enumerate(((-.62,.13,.86,"dsh",.215,.150),(.62,-.10,1.,None,.345,.310))):
        se=seat8(m,(dx-.24,y,0));D=Dummy(m,sc,sh);R=Rod(m,False,net=True);B_=Bag(m,rr,dd);fl=flaps(m);box((1.10,y,.24),(.42,.42,.48),m["engine"],bv=.04);K.cords("길",[[(-.75,y+s_*.17,.27),(.62,y+s_*.17,.27)] for s_ in(-1,1)],.016,m["chrome"],res=2);ln=cyl(.007,m["sens"]);dt=ball((0,0,-9),.024,m["sens"]);Z.append((y,dx,sc,se,D,R,B_,fl,ln,dt))
    def p(u,q):
        for i,(y,dx,sc,se,D,R,B_,fl,ln,dt) in enumerate(Z):
            o=V((0,y-.34,0));W=WH+o;R.set(V((1.0,y,.62)),W);sl=(1-ss(q,.0,.75))*(-.16 if i==0 else .14);se.matrix_basis=T(dx-.24+sl,y,0);v=q-TM[i];w=ss(v,.05,.45);hip=V((dx-.17+sl+.05*w,y,.655));k=1-(1-clamp(v/.26))**2 if v>0 else 0;W_=R.w.matrix_basis;fl(W_,ss(v,-.05,.06));dn=[V((hip.x+.30,y-.22,.80)),V((hip.x+.30,y+.22,.80))];h=[a.lerp(b,ss(v,.0,.3)) for a,b in zip(hands(R),dn)];D.set(hip,-.03+(.13 if i==0 else .26)*w,.05+.16*w,h,[V((min(.50,hip.x+.66),y-.10,.42)),V((min(.50,hip.x+.66),y+.10,.42))]);c,r=D.head();B_.set(k,W_,((c,r),(D.M@V((.02,0,.30)),.13*sc)),q,.2)
            g=ss(q,.95+.2*i,1.6+.2*i);a=V((hip.x,y-.262,.52));b=a.lerp(V((W.x,y-.262,.52)),g);between(ln,a,b if (b-a).length>.01 else a+V((.01,0,0)));show(ln,.95<q and v<.1);dt.matrix_basis=T(*b);show(dt,.95<q and v<.1)
        e=ease(u);scam((lerp(1.75,1.15,e),lerp(-3.7,-3.35,e),lerp(2.15,1.95,e)),(lerp(.10,.08,e),lerp(-.05,0,e),lerp(.86,.92,e)),lerp(42,43,e))
    return p
# ---- 13 끝 ----
def s_last():
    """첫 장면과 같은 자리. 이제 기둥이 먼저 줄고 에어백이 받는다"""
    m=st(.45);room8(m,"new");K_,B_,fl=bagcar(m);TH=.86
    def p(u,q):
        t=(q-TH) if q<TH else (q-TH)*.075;v=q-TH;w=ss(v,.45,1.85);K_.at(t,0,.21*ss(v,.22,1.05),.15*w-.02*ss(v,2.0,3.0),-.04+.42*w-.05*ss(v,2.0,3.0),.05+.26*w,wfwd=.06*ss(v,1.1,2.0));k=clamp((v-.62)/.50);W=K_.R.w.matrix_basis;fl(W,ss(v,.54,.70));c,r=K_.D.head();B_.set(1-(1-k)**2 if k>0 else 0,W,((c,r),(K_.D.M@V((.02,0,.30)),.135)),q*.6,.3);X=K_.X;k=ease((q-.98)/1.0);s_=shake(q,TH,.06);Xc=X if q<TH else X*.6;j=ss(q,.35,TH);y=ease((q-1.6)/2.7)
        scam((lerp(Xc+lerp(.15,-.10,j),.88,k)+.30*y,lerp(-4.7,-2.95,k)+.45*y,lerp(1.66,1.40,k)+s_),(lerp(Xc+lerp(.72,1.02,j),.80,k)-.18*y,.25,lerp(.80,.88,k)+.06*y+s_),lerp(lerp(41,37,j),45,k))
    return p
SH=dict(찌름=s_hook,느리게=s_slow,막대만=s_ghost,창=s_spear,접힘=s_idea,발명=s_patent,서랍=s_drawer,그물=s_net,구김=s_crumple(),걸림=s_bind,얼굴=s_face,공기=s_air,터짐=s_burst,힘=s_power,셈=s_strong,세기=s_tune,끝=s_last)
