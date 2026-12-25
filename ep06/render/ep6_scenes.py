"""가드레일 편 장면. 짓기() -> 움직이기(u, 초). 부딪히는 차는 모두 빈 시험차"""
from ep6_kit import *
FOG=(.30,.20,.17)
def on_road(exp=.1,k=1.,fog=.004,**kw):
    s,_=start(exp);m=mats6();dusk(k,**kw);road6(m);fillL();return s,m
# ---- 1 꿰뚫음 ----
def pierce(xc,end=0.,L=17.,d=0.):
    """차 앞이 xc 에 있을 때 철판: 차 안에서는 위로 비껴 뒤창으로 나온다"""
    x=np.linspace(end,L,190);f=xc-d*.6;z=.60+.50*ss1((f-x)/2.6)*(x<f)+.0*x;return np.c_[x,0*x,z]
def s_spear(tight=False):
    def f():
        s,m=on_road(.45);b=Beam(line(0,17,step=17/189),m["rail"]);TP=Beam(line(-.01,.16,step=.02),m["hot"],th=.022);nt=len(line(-.01,.16,step=.02));ps=posts(m,[.45+1.9*i for i in range(9)]);e,crush,roll=tcar(m);headlamps(e,.5);put=debris(m,80);sp=sparks6(m,50);haze(.0035,FOG)
        def p(u,q):
            th=.98;v=7.
            if q<th: xf=-(th-q)*v
            else: xf=4.75*(1-math.exp(-(q-th)*3.4))
            h=q>=th;d=.42*(1-math.exp(-max(q-th,0)*9));xc=xf-2.1+d*.6;e.matrix_basis=T(xc,0,0 if not h else .03*math.exp(-(q-th)*4)*math.sin((q-th)*30))@Ry(.035*h*math.exp(-(q-th)*2.5));crush(d,0.,.95);roll(xc);Pc=pierce(xf if h else -9,0,17,0);b.set(Pc);tx=np.linspace(-.01,.16,nt);TP.set(np.c_[tx,0*tx,np.interp(tx,Pc[:,0],Pc[:,2])])
            for i,o in enumerate(ps): w=clamp((xf-o["x"]+.15)/.8) if h else 0;fell(o,w*1.45,w*.4,.25*w)
            put(q-th,(max(xf,0)*.0,0,.7));sp(h and q-th<.42,(xf,-.1,.7),q);k=ease((q-.10)/1.75);sh=.05*math.exp(-max(q-th,0)*5)*math.sin(q*80)*h
            scam((lerp(-13.4,-4.3,k),lerp(-3.5,-4.4,k),lerp(1.9,2.2,k)+sh),(lerp(-4.2,.75,k),lerp(-.15,0,k),lerp(.72,.82,k)+sh),lerp(37,37,k))
        return p
    return f
# ---- 2 벽, 창 ----
def s_wall():
    """옆에서 받으면 미끄러져 돌아 나간다"""
    s,m=on_road(.45);b=Beam(line(-9,16,step=.13),m["rail"]);X0=line(-9,16,step=.13);ps=posts(m,[-8+1.9*i for i in range(13)]);e,crush,roll=tcar(m);sp=sparks6(m,60);haze(.0035,FOG)
    def p(u,q):
        x=lerp(-4.6,5.2,u**.95);t=(x+.2)/3.;a=.30*(1-ss(x,-2.4,1.6))-.13*ss(x,1.,4.5);y=-1.02-.9*ss(-x,.6,6.)-.75*ss(x,2.,7.5);e.matrix_basis=T(x,y,0)@Rz(a);roll(x);c=x+1.6;dent=.17*np.exp(-((X0[:,0]-c)/1.5)**2)*ss(x,-3.2,-1.2)*(1-ss(x,2.5,4.5))+.10*np.exp(-((X0[:,0]-.9)/1.9)**2)*ss(x,-1.,1.5);P=X0.copy();P[:,1]+=dent;b.set(P);sp(-2.<x<2.2,(x+1.7,-.12,.62),q,.9);scam((x*.75-2.6,-7.4,3.0),(x*.85+.5,-.5,.62),38)
    return p
def s_lance():
    """카메라가 옆에서 끝으로 돌아가면 벽이 창으로 바뀐다"""
    s,_=start(.40);m=mats6();testlab();key(1.);b=Beam(line(0,14),m["rail"]);posts(m,[.55+1.9*i for i in range(8)]);tip=Beam(line(-.006,.16,step=.02),m["hot"],th=.020);L=C.light("POINT",(-.5,-.5,.7),24,(1.,.12,.05),.2)
    def p(u,q):
        k=ease(u);a=lerp(-1.25,-.13,k);r=lerp(8.6,3.1,k);tip.o.hide_render=u<.30;L.data.energy=30*ss(u,.3,.5);c=V((lerp(3.2,.1,k),0,.62));scam((c.x-r*math.cos(a),r*math.sin(a),lerp(1.7,.92,k)),c,lerp(36,44,k))
    return p
# ---- 3 옛 도로 ----
def s_old():
    s,m=on_road(.45,az=(-6,7,1.8),seed=5.);rs=C.mat("녹슨철판",(.34,.26,.21),.55,.75,var=.22,bump=.35,bscale=14);b=Beam(line(0,30,step=.16),rs);posts(m,[.45+1.9*i for i in range(16)]);cr=C.mat("옛차",(.10,.20,.22),.3,coat=.8);e,_,roll=tcar(m,test=False,col=(cr,C.mat("옛지붕",(.72,.68,.58),.35,coat=.6)));headlamps(e,.6);haze(.004,FOG)
    def p(u,q): x=lerp(30,-14,u);e.matrix_basis=T(x,-6.6,0)@Rz(PI);roll(-x);k=ease(u);scam((lerp(2.6,-2.2,k),lerp(-4.4,-2.3,k),lerp(1.9,1.05,k)),(lerp(1.2,.22,k),0,.60),lerp(36,42,k))
    return p
def s_toward():
    """차 앞에서 본 뭉툭한 끝"""
    s,m=on_road(.45,az=(6,7,2.2),seed=5.);b=Beam(line(0,60,step=.2),m["rail"]);posts(m,[.45+1.9*i for i in range(31)]);tip=Beam(line(-.006,.10,step=.02),m["hot"],th=.020);haze(.004,FOG)
    def p(u,q): scam((lerp(-15.,-1.7,u**1.25),lerp(-1.3,-.16,ease(u)),lerp(1.25,.98,u)+.012*math.sin(q*37)),(4.,lerp(-.4,.0,u),lerp(.75,.62,u)),36)
    return p
# ---- 4 차를 반으로 ----
def s_half():
    s,_=start(.40);m=mats6();testlab();key(0.);b=Beam(line(0,14,step=14/189),m["rail"]);e,crush,roll=tcar(m,half=True);edge=C.mat("자른면",(.9,.30,.05),.5,emit=.25,var=0.);gl=C.glow("빈자리",(1.,.35,.08),1.2,.35);C.light("AREA",(-.5,-4.5,1.6),190,(1.,.86,.68),1.2,(-.4,.2,.8));sp=sparks6(m,40);tip=Beam(line(-.01,.18,step=.02),m["hot"],th=.022)
    def p(u,q):
        xf=lerp(-1.1,3.35,1-(1-u)**1.7);h=xf>0;d=.30*ss(xf,0,1.);xc=xf-2.1+d*.6;e.matrix_basis=T(xc,0,0);crush(d,0,.9);roll(xc);P=pierce(xf if h else -9,0,14);P[:,1]=.06;P[:,2]-=.10*ss1((xf-P[:,0])/2.6)*(P[:,0]<xf);b.set(P);tip.set(np.c_[np.linspace(-.01,.18,len(line(-.01,.18,step=.02))),0*np.linspace(0,1,len(line(-.01,.18,step=.02)))+.06,np.interp(np.linspace(-.01,.18,len(line(-.01,.18,step=.02))),P[:,0],P[:,2])]);sp(h and u<.55,(xf,0,.62),q,.6);k=ease(u);cx=xc+lerp(1.5,-.45,k);scam((cx+1.9,lerp(-5.6,-4.7,k),lerp(1.7,1.75,k)),(cx+.05,.2,.78),38)
    return p
# ---- 5 땅에 묻기 ----
def turned(k=1.,L=16.,n=190,a=5.2):
    """k 0 곧음 -> 1 끝이 비틀려 땅에 눕는다"""
    x=np.linspace(0,L,n);w=1-ss1(x/a);z=.60-(.585)*k*w;return np.c_[x,0*x,z],PI/2*k*(1-ss1(x/(a*.72)))
def s_twist():
    s,m=on_road(.45);P,t=turned(0);b=Beam(P,m["rail"],t);ps=posts(m,[5.6+1.9*i for i in range(6)]);q0=posts(m,[.45,2.35,4.0]);haze(.0035,FOG);tip=Beam(line(-.006,.12,step=.02),m["hot"],th=.02);nt=len(line(-.006,.12,step=.02))
    def p(u,q):
        k=ease((u-.10)/.80);P,t=turned(k);b.set(P,t);tip.set(np.c_[np.linspace(-.006,.12,nt),np.zeros(nt),np.interp(np.linspace(0,.12,nt),P[:,0],P[:,2])],PI/2*k);w=ease((u-.06)/.35)
        for o in q0: o.matrix_basis=T(o["x"],o["y"]+.02,-1.0*w)
        w=ease(q/5.2);scam((lerp(-1.2,-3.3,w),lerp(-5.6,-3.3,w),lerp(1.25,1.8,w)),(lerp(.9,1.1,w),0,lerp(.6,.36,w)),38)
    return p
def s_buried():
    s,m=on_road(.45);P,t=turned(1);b=Beam(P,m["rail"],t);posts(m,[5.6+1.9*i for i in range(6)]);dirt=C.mat("흙",(.16,.095,.050),.95,var=.25,bump=.9,bscale=9);ball((-.05,0,-.05),.42,dirt,(1.3,1.,.32),24);haze(.0035,FOG)
    def p(u,q): k=ease(u);scam((lerp(3.6,-2.2,k),lerp(-4.8,-3.2,k),lerp(1.9,1.0,k)),(lerp(2.0,.60,k),0,lerp(.36,.18,k)),lerp(36,42,k))
    return p
# ---- 6 날아감 ----
def fly(x):
    """차 가운데 x 에서의 높이·앞들림·옆구름"""
    x0=-.6;x1=4.0;v=9.5
    if x<x0: return 0,0,0
    if x<x1: k=(x-x0)/(x1-x0);return .72*k**1.7,-.17*ss(k,0,.4)-.02*k,.16*k
    t=(x-x1)/v;return .72+2.6*t-1.75*t*t,-.19+.34*t,.16+2.9*t
def s_fly():
    s,m=on_road(.45);P,t=turned(1,22.,240);b=Beam(P,m["rail"],t);ps=posts(m,[5.6+1.9*i for i in range(9)]);e,_,roll=tcar(m);headlamps(e,.35);sp=sparks6(m,50);put=debris(m,36,7,2.6,[m["grass"],m["rail"]]);haze(.0035,FOG)
    def p(u,q):
        x=float(np.interp(u,(0,.34,.56,1),(-9.5,.2,4.6,12.0)));z,a,r=fly(x);z=max(z,0);e.matrix_basis=T(x,-.12-.10*max(x-4,0),z+.62)@Rz(-.05*max(x-3,0)*.4)@Ry(a)@Matrix.Rotation(r,4,"X")@T(0,0,-.62);roll(x);sp(.0<x<4.6,(x-.2,-.3,.35+z*.5),q,.8);put((u-.38)*1.6,(2.,0,.2));k=ease((u-.12)/.75);scam((x*.80-1.6,lerp(-7.6,-9.6,k),lerp(.75,1.2,k)),(x*.96+.3,0,lerp(.95,.35+z*.62,k)),36,roll=-.03*k)
    return p
def s_ramp():
    """점프대: 붉게 물든 비탈과 차가 지나간 길"""
    s,_=start(.40);m=mats6();testlab();key(4.);P,t=turned(1,18.);b=Beam(P,m["rail"],t);posts(m,[5.6+1.9*i for i in range(7)]);N=60;hs=Beam(turned(1,5.2,N)[0]+A_((0,-.0,.012)),m["hot"],turned(1,5.2,N)[1],th=.03);e,_,roll=tcar(m);bx=[None]
    Xs=np.linspace(-6,11.5,180);Zs=np.array([max(fly(x)[0],0)+.62 for x in Xs])
    def p(u,q):
        if bx[0]: drop(bx[0])
        w=ss(u,0,.30);x=float(np.interp(u,(0,.25,1),(-5.,-2.0,8.2)));z,a,r=fly(x);r*=.55;e.matrix_basis=T(x,-.12,max(z,0)+.62)@Ry(a)@Matrix.Rotation(r,4,"X")@T(0,0,-.62);roll(x);n=max(2,int(N*1.));i=max(2,int(np.searchsorted(Xs,x)));bx[0],_=grp(lambda:K.cords("지나온길",[np.c_[Xs[:i],0*Xs[:i]-1.15,Zs[:i]]],.05,m["amber"],res=3));hs.o.hide_render=u<.10;scam((lerp(-2.4,-.6,ease(u)),lerp(-8.6,-11.8,ease(u)),lerp(1.6,2.3,u)),(lerp(-.6,5.1,ease(u)),0,lerp(.9,1.4,u)),36)
    return p
# ---- 7 꺾임 ----
def s_break():
    """말뚝이 부러지고 철판이 꺾여 비켜난다"""
    s,m=on_road(.45);X0=np.linspace(0,18,200);b=Beam(np.c_[X0,0*X0,0*X0+.6],m["rail"]);ps=posts(m,[.45+1.9*i for i in range(9)]);e,crush,roll=tcar(m);headlamps(e,.4);sp=sparks6(m,40);put=debris(m,50,5,4.,[m["post"]]);haze(.0035,FOG)
    def bend_(xf):
        """끝에서부터 꺾여 뒤(+y)로 젖혀진 길"""
        c=max(xf,0)+.9*ss(xf,-.05,.6);a=1.45*ss(xf,0,1.6);s_=X0;P=np.c_[s_,0*s_,0*s_+.6]
        if xf<=0: return P
        l=np.clip(c-s_,0,None);w=np.minimum(l/.5,1);P[:,0]=np.where(s_<c,c-l*math.cos(a),s_);P[:,1]=np.where(s_<c,l*math.sin(a),0);return P
    def p(u,q):
        xf=float(np.interp(u,(0,.30,1),(-4.6,0,6.2)));h=xf>0;d=.16*ss(xf,0,1.);e.matrix_basis=T(xf-2.1+d*.6,-.15,0)@Rz(-.05*ss(xf,1,6));crush(d,.2,.9);roll(xf);b.set(bend_(xf))
        for o in ps: w=clamp((xf-o["x"]+.25)/.9) if h else 0;fell(o,w*1.4,w*.7,.35*w)
        sp(h and u<.7,(xf,0,.6),q,.7);put((u-.33)*2.0,(.5,0,.4));k=ease(u);scam((lerp(-5.6,7.6,k),lerp(-6.0,-6.6,k),lerp(2.2,3.6,k)),(lerp(-2.0,4.9,k),.5*k,.6),36)
    return p
def s_small():
    """작은 차: 꺾인 자리가 옆문을 찌른다"""
    s,m=on_road(.45,az=(-4,7,2.4));sm_=(C.mat("작은차",(.10,.30,.42),.28,coat=.9),C.mat("작은지붕",(.80,.78,.72),.3,coat=.8));e,crush,roll=tcar(m,col=sm_);X0=np.linspace(0,18,200);b=Beam(np.c_[X0,0*X0,0*X0+.6],m["rail"]);ps=posts(m,[1.6+1.9*i for i in range(8)]);sp=sparks6(m,60);put=debris(m,60,9,3.6,[sm_[0],m["glass"],m["rail"]]);haze(.0035,FOG);SC=.80;hot=Beam(line(0,.2,step=.02),m["hot"],th=.022);nh=len(line(0,.2,step=.02))
    def p(u,q):
        k=1-(1-clamp((u-.30)/.55))**2.2;h=u>.30;x=lerp(-4.3,-.75,clamp(u/.30));in_=.72*k;yaw=lerp(.35,1.42,ss(u,.0,.34));c=V((x+in_,lerp(-.75,.10,ss(u,0,.32)),0));e.matrix_basis=T(*c)@Rz(yaw)@Matrix.Scale(SC,4);roll(x);P=np.c_[X0,0*X0,0*X0+.6];b.set(P);b.o.matrix_basis=T(-.55 if 0 else 0,0,0);hot.set(np.c_[np.linspace(-.01,.2,nh),np.zeros(nh),np.zeros(nh)+.6]);sp(h and u<.62,(0,-.05,.62),q,.8);put((u-.32)*1.7,(0,-.2,.7));q_=ease(u);sh=.04*math.sin(q*70)*math.exp(-max(u-.3,0)*14)*h;scam((lerp(1.2,3.1,q_),lerp(-6.4,-4.2,q_),lerp(1.4,2.35,q_)+sh),(lerp(-1.0,.10,q_),0,.60+sh),38)
    return p
# ---- 9 셋 (위아래로 나눠 굽는다) ----
def tri(k):
    def f():
        g=(s_spear(),s_fly,s_break if 0 else s_small)[k]()
        def p(u,q):
            if k==0: g(0,.98+(q-.55)*(1. if q<.55 else .62));w=clamp((q-.4)/1.2);scam((lerp(-6.4,-4.4,ease(w)),lerp(-7.4,-5.0,ease(w)),lerp(1.6,2.0,w)),(lerp(-1.6,1.0,ease(w)),0,.75),62,sh=0)
            elif k==1: v=.10+.42*q/1.6 if q<1.6 else .52+(q-1.6)*.24;g(v,q);x=float(np.interp(v,(0,.34,.56,1),(-9.5,.2,4.6,12.)));scam((x-.6,-9.0,1.4),(x+.2,0,1.15),62,sh=0)
            else: v=.30*q/2.6 if q<2.6 else .30+(q-2.6)*.55;g(v,q);w=ss(q,1.2,2.8);scam((lerp(1.6,3.1,w),lerp(-7.4,-4.8,w),lerp(1.6,2.2,w)),(lerp(-1.6,.05,w),0,.62),58,sh=0)
        return p
    return f
# ---- 10 시험장 ----
def s_lab():
    s,_=start(.35);m=mats6();testlab();h=rhead(m);h.matrix_basis=T(0,0,0);P,k=curl(0,0,14.,x1=14.);b=Beam(P,m["rail"],0,k);posts(m,[1.9+1.9*i for i in range(7)]);L=[];tw=C.mat("등",(1.,.88,.68),emit=20.,var=0.);of=C.mat("꺼진등",(.05,.05,.05),.4,var=0.);G_=[]
    for i,x in enumerate((9,6,3,0)):
        for y in(-3.6,3.6): K.cords("등대",[[(x,y,0),(x,y,2.25)]],.05,m["dark"],res=1);a=box((x,y*.97,2.30),(.42,.24,.12),tw,bv=.02);c=box((x,y*.97,2.30),(.42,.24,.12),of,bv=.02);l=C.light("AREA",(x,y*.9,3.9),0,(1.,.84,.60),.8,(x*.8,0,.4));L.append((i,l));G_.append((i,a,c))
    R=C.light("AREA",(-3.2,-2.6,2.6),0,(1.,.82,.58),1.2,(0,0,.6));C.light("AREA",(4,8,5),260,(.35,.6,1.),4.,(0,0,.5));haze(.012,(.030,.040,.060))
    def p(u,q):
        for i,l in L: l.data.energy=170*clamp((q-.25-i*.38)/.10)
        for i,a,c in G_: on=q>.25+i*.38;a.hide_render=not on;c.hide_render=on
        R.data.energy=330*clamp((q-1.6)/.3);scam((lerp(-7.6,-3.5,ease(u)),lerp(-2.2,-1.5,ease(u)),lerp(1.7,1.05,ease(u))),(lerp(2.4,.4,ease(u)),0,lerp(.95,.66,u)),lerp(34,40,u))
    return p
def s_invite():
    """쇠머리 뒤에서: 전조등이 다가온다"""
    s,_=start(.35);m=mats6();testlab();h=rhead(m);P,k=curl(0,0,14.,x1=14.);b=Beam(P,m["rail"],0,k);posts(m,[1.9+1.9*i for i in range(7)]);e,_,roll=tcar(m);headlamps(e,1.6);C.light("AREA",(3,-4,4),330,(1.,.82,.58),1.6,(0,0,.6));C.light("AREA",(-2,6,5),420,(.40,.64,1.),4.,(-2,0,.5));haze(.012,(.030,.040,.060))
    def p(u,q): x=lerp(-15,-2.35,u**.9);e.matrix_basis=T(x,0,0);roll(x);scam((lerp(3.4,2.6,ease(u)),lerp(-2.3,-3.6,ease(u)),lerp(1.5,1.7,u)),(lerp(-1.6,-.55,u),0,.68),33)
    return p
# ---- 11 쇠머리 ----
def s_cap():
    s,_=start(.40);m=mats6();testlab();key(.6);h=rhead(m);b=Beam(line(HX-.05,12),m["rail"]);posts(m,[1.9+1.9*i for i in range(6)]);C.light("AREA",(-3.5,-3,2.2),190,(1.,.84,.6),1.,(0,0,.6))
    def p(u,q): k=ss(u,.0,.62);bn=.03*math.exp(-max(u-.62,0)*18)*math.sin((u-.62)*60) if u>.62 else 0;h.matrix_basis=T(lerp(-2.6,0,k)+bn,0,.25*(1-k)**2);a=lerp(-.95,-.42,ease(u));r=lerp(5.0,3.7,u);scam((.3-r*math.cos(a),r*math.sin(a),lerp(1.5,1.2,u)),(lerp(-.2,.35,u),0,.62),40)
    return p
def extr(m,X,L_=20.,lab=True,test=True,**kw):
    """쇠머리를 밀고 가는 차 한 벌. go(먹은 길이, 초)"""
    h=rhead(m);P,k=curl(0,0,L_,x1=L_);b=Beam(P,m["rail"],0,k);ps=posts(m,X);e,crush,roll=tcar(m,test=test,**kw);sp=sparks6(m,40);put=debris(m,30,11,2.4,[m["post"]])
    def go(xf,q,cr=.16):
        """xf: 차 앞의 자리(0이면 막 닿음)"""
        s_=max(xf,0);d=cr*ss(xf,0,.8);h.matrix_basis=T(s_,0,0);e.matrix_basis=T(xf-2.1+d*.75,0,0)@Ry(.02*ss(xf,0,.3));crush(d);roll(xf);P,k=curl(s_,s_,L_,x1=L_);b.set(P,0,k)
        for o in ps: w=clamp((s_+HX+.35-o["x"]+.2)/.7) if s_>0 else 0;fell(o,w*1.50,w*.55,.12*w);o.location.z-=.06*w
        return s_
    return go,sp,put,e
def s_push():
    s,_=start(.40);m=mats6();testlab();key(2.);go,sp,put,e=extr(m,[1.9+1.9*i for i in range(9)]);headlamps(e,.5)
    def p(u,q): xf=float(np.interp(u,(0,.16,1),(-3.6,0,6.4)));s_=go(xf,q);sp(s_>0,(s_+.55,-.30,.6),q,.55);k=ease(u);scam((lerp(-2.6,s_+2.2,k),lerp(-6.6,-6.8,k),lerp(2.0,3.0,k)),(lerp(-.7,s_+.55,ease(u*1.6)),-.55,.52),36)
    return p
# ---- 12 좁은 틈 ----
def s_gap():
    """뚜껑을 연 쇠머리: 물결이 틈으로"""
    s,_=start(.40);m=mats6();testlab();key(1.);hd=rhead(m,True);b=Beam(curl(0,0,12.,x1=12.)[0],m["rail"],0,curl(0,0,12.,x1=12.)[1]);C.light("AREA",(1.2,-1.6,3.0),150,(1.,.86,.66),.8,(.8,0,.6))
    mk=[box((HX,s_*.055,.875),(.24,.022,.05),m["hot"],bv=.006) for s_ in(-1,1)]
    def p(u,q): P,k=curl(0,.12+.25*u,12.,x1=12.);b.set(P,0,k);v=.5+.5*math.sin(q*9);[setattr(o,"hide_render",u<.35) for o in mk];kk=ease(u);scam((lerp(2.9,1.35,kk),lerp(-2.3,-1.0,kk),lerp(2.2,2.35,kk)),(lerp(1.35,.72,kk),lerp(0,-.02,kk),.62),lerp(40,46,kk))
    return p
def s_ribbon():
    """물결 철판이 들어가 납작한 띠로 나온다"""
    s,_=start(.40);m=mats6();testlab();key(1.);hd=rhead(m,True);P,k=curl(0,.4,12.,x1=12.);b=Beam(P,m["rail"],0,k);C.light("AREA",(.8,-2.6,3.0),230,(1.,.86,.66),1.,(.6,-.5,.6));mk=[]
    dots=[ball((0,0,-5),.030,m["amber"],seg=10) for _ in range(26)]
    def p(u,q):
        s_=.4+4.6*u;P,k=curl(0,s_,12.,x1=12.);b.set(P,0,k);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];top=.156+.079*k
        for i,o in enumerate(dots): w=i*.42+.21;o.location=[float(np.interp(w,d,c)) for c in(P[:,0],P[:,1],P[:,2]+top+.01)] if w<d[-1] else (0,0,-5)
        kk=ease(u);scam((lerp(2.6,3.2,kk),lerp(-3.4,-4.7,kk),lerp(2.8,3.3,kk)),(lerp(.85,1.15,kk),lerp(-.35,-.62,kk),.50),40)
    return p
# ---- 13 치약, 눌러 펴기 ----
def s_paste():
    s,_=start(.35);m=mats6();testlab();key(0.,.8);tb=C.mat("치약통",(.86,.88,.90),.25,coat=.7,var=.02);bd=C.mat("치약띠",(.02,.28,.50),.3,coat=.6,var=0.);cp=C.mat("주둥이",(.02,.20,.38),.35,coat=.5);pa=C.mat("치약",(.90,.95,.97),.30,coat=.6,var=0.);b=[None];rl=[]
    def F(k):
        """k 만큼 뒤에서부터 눌린 통(길이 3)"""
        def f(u,v):
            x=-1.5+3*u;a=2*PI*v;r=.52*min(1,(1-u)*6+.32) if u>.86 else .52;fl=ss(-1.5+3*k+.30-x,0,.55) if k>0 else 0;fl=max(fl,ss(-1.0-x,0,.5));ry=lerp(r,r*1.42,fl);rz=lerp(r,.035,fl);return (x,ry*math.cos(a),.62+rz*math.sin(a))
        return f
    for z in(-1,1):
        def w(): bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.30,depth=2.2);o=bpy.context.object;o.data.materials.append(m["head"]);o.matrix_basis=Matrix.Rotation(PI/2,4,"X");[box((.26*math.cos(a),y,.26*math.sin(a)),(.10,.02,.05),m["org"],(0,-a,0),0) for a in np.arange(4)*PI/2 for y in(-1.11,)]
        rl.append((grp(w)[0],z))
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.17,depth=.34);o=bpy.context.object;o.data.materials.append(cp);o.matrix_basis=T(1.62,0,.62)@Ry(PI/2)
    def p(u,q):
        if b[0]: drop(b[0])
        k=lerp(.10,.60,ease(u*.95+.03))
        def g():
            o=C.surf("통",F(k),60,48,tb,cv=True);C.surf("띠",lambda a,c:(lambda P:(P[0],P[1]*1.006,.62+(P[2]-.62)*1.012+0))(F(k)(.62+.12*a,c)),8,48,bd,cv=True);l=.2+3.4*(k-.10)/.5;t=np.linspace(0,l,40);X=1.70+np.where(t<.5,t,.5+.55*np.sin((t-.5)/.55*.9)/1.);Z=.62-.0*t;W=[(1.72+min(a,.7)+(.0 if a<.7 else .28*math.sin((a-.7)*3.2)*.9),(.0 if a<.7 else .30*math.sin((a-.7)*2.1)),max(.62-.55*ss(a,.15,.95),.13)+.0) for a in t];K.cords("치약",[W],.125,pa,res=5)
        b[0],_=grp(g);x=-1.5+3*k-.02
        for e,z in rl: e.matrix_basis=T(x,0,.62+z*.335)@Ry(z*k*9)
        scam((lerp(5.4,5.0,u),lerp(-4.6,-4.9,u),lerp(2.9,2.6,u)),(lerp(.55,.70,u),0,.50),38)
    return p
def s_flat():
    """앞에서 본 물결 단면을 눌러 편다"""
    s,_=start(.40);m=mats6();testlab();key(0.);SC=5.;X=line(-.25,.25,0,step=.05);b=Beam(X,m["rail"],th=.014);b.o.matrix_basis=T(0,0,1.75)@Rz(PI/2)@Matrix.Rotation(0,4,"X")@Matrix.Scale(SC,4)
    bl_=[box((0,0,0),(.50,2.2,2.9),m["head"],bv=.05) for _ in range(2)];ar=[]
    for sd in(-1,1): a=arrow(m);ar.append((a,sd))
    C.light("AREA",(0,-6,3.4),420,(1.,.86,.66),2.,(0,0,1.7))
    def p(u,q):
        k=ease((u-.08)/.80);tr=.012*math.sin(q*50)*(.1<u<.9);b.set(X,0,k*.97);g=.0415*SC*(1-k*.97)+.06
        for o,sd in zip(bl_,(-1,1)): o.matrix_basis=T(sd*(g+.26)+tr,0,1.75)
        for a,sd in ar: L=lerp(.35,1.0,k);aset(a,L);a[0].matrix_basis=T(sd*(g+.62+L+.18+.0),-1.3,1.75)@Ry(sd*PI/2)@Matrix.Scale(1.,4)
        scam((lerp(.9,.5,u),-8.0,lerp(2.4,2.1,u)),(0,0,1.66),36)
    return p
# ---- 14 멈춤 ----
def s_stop():
    s,_=start(.40);m=mats6();testlab();key(5.);C.light("AREA",(10,-8,6),900,(1.,.84,.64),4.,(8,0,.5));go,sp,put,e=extr(m,[1.9+1.9*i for i in range(9)],22.);headlamps(e,.5);cam((0,-9,2),(0,0,1.4),40);bg=hud("",0,0,.3,m["dark"]);tx=hud("속도",-1.02,2.28,.30,m["snow"])
    def bar(w,x,y,h,mt,z=-9.): o=K.mesh("숫자막대",[(0,-h/2,0),(1,-h/2,0),(1,h/2,0),(0,h/2,0)],[(0,1,2,3)],mt,smooth=False);c=bpy.context.scene.camera;o.parent=c;o.matrix_parent_inverse=Matrix();o.matrix_basis=T(x,y,z)@Matrix.Diagonal((w,1,1,1));o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;return o
    dk=C.mat("숫자바탕",(.05,.06,.08),emit=.12,var=0.);bar(2.0,-.62,2.28,.20,dk,-9.02);f=bar(2.0,-.62,2.28,.20,m["amber"])
    def p(u,q):
        w=clamp(u/.80);xf=1.2+7.2*(1-(1-w)**2);v=1-w;s_=go(xf,q,.22);sp(v>.04,(s_+.55,-.30,.6),q,.55*(.4+.6*v));f.matrix_basis=T(-.62,2.28,-9.)@Matrix.Diagonal((max(2.0*v,.001),1,1,1));k=ease(u);scam((s_+lerp(-2.6,2.6,k),lerp(-6.8,-6.4,k),lerp(2.0,2.5,k)),(s_+lerp(-.2,.15,k),-.35,lerp(.72,.62,k)),36)
    return p
# ---- 15, 16 1991 ----
def s_night(after=False):
    def f():
        s,_=start(.75);m=mats6();night((.050,.044,.060),(.020,.028,.055),(.005,.010,.026),1.1);road6(m);C.light("SUN",(0,0,50),1.1,(.50,.66,1.),.1,(-30,30,0))
        for i in range(-3,8):
            x=i*11.;C.light("POINT",(x,.3,6.8),330,(1.,.70,.40),.3)
            if i<1 and not after: continue   # 차가 지나칠 가로등은 글씨를 가려서 불빛만 남긴다
            K.cords("가로등",[[(x,2.2,0),(x,2.2,6.6),(x,.4,7.1)]],.07,m["dark"]);ball((x,.4,7.0),.16,m["bulb"],seg=12)
        C.light("AREA",(1.5,-8,6),900,(.62,.74,1.),4.,(1.,0,.6));C.light("AREA",(-3.5,-5,2.6),190,(1.,.74,.46),1.4,(0,-.3,.6))
        col=(C.mat("밤차",(.16,.035,.030),.28,coat=.9),C.mat("밤지붕",(.15,.033,.028),.28,coat=.9));go,sp,put,e=extr(m,[1.9+1.9*i for i in range(16)],34.,test=False,col=col);headlamps(e,1.5)
        if after:
            M=man6(m);dr,_=grp(lambda:(C.prism("문",[(-.50,.36),(.50,.36),(.50,.90),(-.50,.90)],0,.04,col[0],bev=.012),K.cords("문틀",[[(-.48,.90,.02),(-.40,1.34,.02),(.0,1.36,.02),(.48,.92,.02)]],.022,col[0],res=2)));go(6.6,0.,.24);C.light("AREA",(3.6,-6.5,3.4),210,(1.,.78,.52),1.4,(3.,-1.6,.8));C.light("AREA",(9,-3,3.),150,(.5,.7,1.),2.,(4.5,-1.5,.8));haze(.006,(.040,.038,.055))
            dr.matrix_basis=T(4.95,-.86,0)@Rz(-1.05)@T(-.5,0,0)@Matrix.Rotation(PI/2,4,"X")
            def p(u,q): x=lerp(3.9,6.6,u);y=lerp(-2.0,-3.5,u);M(T(x,y,0)@Rz(math.atan2(-1.5,2.7)),q*1.0);scam((lerp(.2,1.7,u),lerp(-5.9,-6.9,u),lerp(1.5,1.6,u)),(lerp(4.7,6.35,u),lerp(-1.6,-2.2,u),.84),35)
            return p
        haze(.006,(.040,.038,.055))
        def p(u,q):
            xf=float(np.interp(u,(0,.62,.80,1),(-34,0,3.4,5.2)));s_=go(xf,q,.20);sp(xf>0,(s_+.55,-.3,.6),q,.7);k=ease((u-.44)/.34);scam((lerp(xf-9.6,2.6+.6*s_,k),lerp(-3.3,-6.2,k),lerp(2.0,2.2,k)),(lerp(xf+1.5,-.1+.9*s_,k),lerp(-.1,-.4,k),lerp(.75,.62,k)),lerp(36,33,k))
        return p
    return f
def man6(m):
    """걸어가는 요즘 사람. M(자리, 초)"""
    jk=C.mat("웃옷",(.42,.30,.16),.85,var=.08);jn=C.mat("바지",(.045,.065,.13),.9,var=.1);sk=m["skin"];R,_=grp(lambda:(bl((((0,0,.94),(0,0,1.34),.125,.178),((0,-.155,1.375),(0,.155,1.375),.078,.075),((0,0,.80),(0,0,1.0),.130,.178)),jk,.05,.022),bl((((0,0,1.40),(0,0,1.50),.055,.052),),sk,.02,.02)));hd,_=grp(head,m,0,False);hd.parent=R;hd.matrix_basis=T(0,0,1.50);P_=[]
    def leg(): bl((((0,0,0),(.0,0,-.42),.082,.066),),jn,.02,.02)
    def shin(): bl((((0,0,0),(0,0,-.40),.062,.050),),jn,.02,.018);bl((((-.03,0,-.45),(.13,0,-.46),.045,.040),),m["dark"],.02,.016)
    def arm(): bl((((0,0,0),(0,0,-.27),.055,.050),),jk,.02,.018)
    def fore(): bl((((0,0,0),(.0,0,-.24),.045,.040),),jk,.02,.016);ball((0,0,-.29),.045,sk,(1,.7,1.2),12)
    for y in(-1,1):
        a,_=grp(leg);b,_=grp(shin);b.parent=a;c,_=grp(arm);d,_=grp(fore);d.parent=c;[setattr(o,"parent",R) for o in(a,c)];P_.append((y,a,b,c,d))
    def M(Mx,q):
        w=q*2*PI*.92;R.matrix_basis=Mx@T(0,0,.018*math.cos(2*w)-.01)@Ry(.03)
        for y,a,b,c,d in P_:
            t=w+(0 if y>0 else PI);a.matrix_basis=T(0,y*.085,.90)@Ry(-.42*math.sin(t));b.matrix_basis=T(0,0,-.42)@Ry(.12+.55*max(0,math.cos(t))**1.3);c.matrix_basis=T(0,y*.215,1.38)@Matrix.Rotation(y*.10,4,"X")@Ry(.36*math.sin(t));d.matrix_basis=T(0,0,-.27)@Ry(-.30)
    return M
# ---- 17 차창 밖 ----
def s_window():
    s,m=on_road(.45,az=(8,6,2.6),seed=8.);U=[]
    for x0 in(0.,46.):
        def f(): h=rhead(m);P,k=curl(0,0,30.,x1=30.);beam(P,0,k,m["rail"]);posts(m,[1.9+1.9*i for i in range(15)])
        e,_=grp(f);e.matrix_basis=T(x0,0,0)
    beam(line(-44,-10.5,step=.25),0,0,m["rail"]);posts(m,[-44+1.9*i for i in range(18)])
    dk=C.mat("차안",(.030,.030,.034),.6,bump=.2,bscale=40)
    def fr(): K.cords("창틀",[[(-1.15,0,.02),(-.95,0,.80),(.62,0,.84),(1.30,0,.05),(-1.15,0,.02)]],.055,dk,res=4);box((0,.02,-.42),(3.6,.10,.86),dk,bv=.04);box((-.1,-.10,-.02),(2.6,.24,.07),dk,bv=.03);box((0,.02,1.22),(3.6,.10,.76),dk,bv=.04);box((-1.75,.02,.4),(1.2,.10,1.6),dk,bv=.04);box((1.95,.02,.4),(1.2,.10,1.6),dk,bv=.04)
    e,_=grp(fr);haze(.0035,FOG)
    def p(u,q):
        x=float(np.interp(u,(0,.55,.80,1),(-15,-3.4,-.9,.4)));b=.008*math.sin(q*23);e.matrix_basis=T(x+.02,-3.0,.80+b)@Matrix.Scale(1.0,4);scam((x-.10,-3.88,1.20+b*.6),(x+.75+.25*u,0,.92),24,sh=.0)
    return p
# ---- 18 끝: 첫 장면과 같은 자리 ----
def s_end():
    s,m=on_road(.45);go,sp,put,e=extr(m,[1.9+1.9*i for i in range(8)],17.);headlamps(e,.5);haze(.0035,FOG)
    def p(u,q):
        th=2.40
        if q<th: xf=-(th-q)*9.
        else: xf=5.2*(1-math.exp(-(q-th)*1.55))
        s_=go(xf,q,.20);v=math.exp(-max(q-th,0)*1.55);sp(xf>0 and v>.10,(s_+.55,-.3,.6),q,.6*v+.15);a=ease((q-.7)/1.5);k=ease((q-1.5)/2.4);X=lambda x,y,z:lerp(lerp(x,y,a),z,k);scam((X(-3.0,-3.2,s_+3.0),X(-3.9,-7.0,-6.9),X(1.25,1.7,2.4)),(X(.35,.45,s_-.05),-.3*k,X(.66,.72,.62)),36)
    return p
SH=dict(꿰뚫음=s_spear(),벽=s_wall,창=s_lance,옛도로=s_old,다가감=s_toward,반쪽차=s_half,비틂=s_twist,묻힘=s_buried,날아감=s_fly,점프대=s_ramp,꺾임=s_break,작은차=s_small,셋0=tri(0),셋1=tri(1),셋2=tri(2),시험장=s_lab,들어와=s_invite,씌움=s_cap,밀림=s_push,틈=s_gap,띠=s_ribbon,치약=s_paste,눌러폄=s_flat,멈춤=s_stop,첫충돌=s_night(),걸어나옴=s_night(True),차창=s_window,끝=s_end)
if __name__=="__main__":   # python ep6_scenes.py 장면 u들 폴더 [크기 spp 길이]
    import time;n=sys.argv[1];U=[float(x) for x in sys.argv[2].split(",")];W,Hh=map(int,(sys.argv[4] if len(sys.argv)>4 else "324x576").split("x"));t=time.time();f=SH[n]();D=float(sys.argv[6]) if len(sys.argv)>6 else 3.;print(n,"짓기",round(time.time()-t,1),flush=True)
    for u in U: t=time.time();f(u,u*D);C.render(f"{sys.argv[3]}/{n}_{int(u*100):03d}.png",(W,Hh),int(sys.argv[5]) if len(sys.argv)>5 else 8);print(n,u,round(time.time()-t,1),flush=True)
