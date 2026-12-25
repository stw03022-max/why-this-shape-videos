"""젓가락 편 장면. 짓기() -> 움직이기(u 0~1, 초). 손은 그리지 않고 젓가락이 스스로 움직인다"""
from ep7_kit import *
def st0(exp=.4): s,_=start(exp);return mats7()
def sceneset(m):
    """밥상 위 반찬들"""
    dish(m,(0,0,0),1.5,.46);ricebowl(m,(-3.3,1.6,0));bowl(m,(3.2,2.3,0),1.25,.9);ball((3.2,2.3,.55),1.1,C.mat("국",(.36,.09,.02),.12,coat=.8,var=.2),(1,1,.18),32);dish(m,(.3,4.2,0),1.3,.4);rg=np.random.default_rng(4)
    k=[C.mat("김치%d"%i,c,.30,coat=.6,var=.25) for i,c in enumerate(((.55,.06,.015),(.70,.30,.10),(.40,.03,.01)))]
    for i in range(16): box((.3+rg.normal(0,.38),4.2+rg.normal(0,.38),.30+rg.uniform(0,.35)),(.55,.40,.12),k[i%3],tuple(rg.uniform(-.5,.5,3)),.04)
# ---- 0 콩이 튕긴다 ----
def s_slip():
    m=st0(.45);warmroom(1.);table(m);sceneset(m);beans(m,(0,0,0),44,1.0,2,.28);a,b=stick(m["st"],"flat",deco=m["dark"]),stick(m["st"],"flat",deco=m["dark"]);tg=bean(m,(0,0,0),.20)
    t2=bean(m,(0,0,0),.20);TH=1.02;TH2=2.36
    def one(q,th,o,sx):
        """한 번 집으려다 놓친다. (젓가락 끝, 벌어진 정도)"""
        if q<th: r=q-th+1.02;zc=lerp(1.75,.80,ease(r/.42));lf=.62*ss(r,.52,.98);gap=lerp(.86,.40,ss(r,.36,.52));tp=V((0,-.1,zc+lf));B_=V((0,-.1,.79+lf)) if r>.36 else V((0,-.10,.74))
        else: w=q-th;gap=lerp(.40,.05,min(w/.05,1));tp=V((0,-.1,1.42));B_=V((sx*w,-.1-5.2*w,1.45+3.6*w-5.2*w*w))
        o.matrix_basis=T(*B_)@Rx(-max(q-th,0)*14)@Matrix.Diagonal((1.15,1.,.92,1));return tp,gap
    def p(u,q):
        tp,gap=one(q,TH,tg,.25);tq,g2=one(q,TH2,t2,-1.6);w=ss(q,1.34,1.62);tp=tp.lerp(tq,w);gap=lerp(gap,g2,w);h=min(x for x in(q-TH,q-TH2,9) if x>=0) if q>=TH else 0;wob=.02*math.sin(q*60)*math.exp(-h*7)*(q>TH)
        if q<1.34: t2.matrix_basis=T(0,.18,.70)@Matrix.Diagonal((1.15,1.,.92,1))
        pair(a,b,tp+V((0,0,wob)),tp+V((4.0,.9,3.5)),gap,.62,.95);k=ease(q/3.);scam((lerp(-1.3,-.8,k),lerp(-5.9,-5.2,k),lerp(3.0,2.5,k)),(.55,.2,lerp(1.16,1.30,k)),lerp(41,44,k))
    return p
# ---- 1 꽝 ----
def ramz(q,th,up=4.2,rise=.9):
    """머리 높이: th 에 바닥을 친다"""
    if q<th: k=clamp((th-q)/.30);return up*(1-(1-k)**2.2) if q>th-.30 else up
    return min(up,.0+rise*0+up*ss(q-th,.14,.95))
def s_stamp(TH=1.0,after=True,lit=False):
    def f():
        m=st0(.35);factory(1.,m=m);e=press(m);a=sheet(m);b=sheet(m,True);O=blanks(m,m["cut"] if lit else None);sp=sparks6(m,90);put=debris(m,24,5,3.5,[m["st"],m["iron"]]);haze(.006,(.05,.07,.09))
        def p(u,q):
            z=ramz(q,TH);h=q>=TH;e.matrix_basis=T(0,0,z+.035);a.hide_render=h;b.hide_render=not h;w=q-TH
            for o in O:
                i=o["i"];show(o,h);r=ss(w,.35+.04*i,1.15+.04*i);o.matrix_basis=blankM(i,.9*r,.85*r*math.sin(i+1.),0,-.55*r)
            for s_ in(-1,1): pass
            sp(h and w<.35,(0,-1.75,.15),q,1.5);put(w,(0,-1.7,.1));sh=.10*math.exp(-max(w,0)*7)*math.sin(q*85)*h;k=ease(u);scam((lerp(-5.8,-4.4,k),lerp(-10.6,-9.2,k),lerp(2.8,4.9,k)+sh),(0,-.2,lerp(1.5,.75,k)+sh),lerp(34,36,k))
        return p
    return f
# ---- 2 놋젓가락, 두드림 ----
def s_brass():
    """손잡이 단면이 네모난 놋젓가락"""
    m=st0(.45);warmroom(.9);table(m);bowl(m,(-1.9,2.7,0),1.6,1.25,"brass");ricetop(m,(-1.9,2.7,1.02),1.36);bowl(m,(2.0,3.4,0),1.3,1.,"brass");O=[stick(m["brass"],"square",cap=m["cut"]) for _ in range(2)]
    for o,y in zip(O,(-.28,.28)): o.matrix_basis=T(2.7,y,.16)@Rz(PI)
    b=[bpy.data.objects[o["cap"]] for o in O];R=box((1.4,0,.045),(.35,1.3,.09),m["porc"],bv=.03)
    def p(u,q):
        for c in b: c.hide_render=u<.40
        k=ease(u);scam((lerp(2.0,-5.2,k),lerp(-4.9,-1.9,k),lerp(2.6,1.15,k)),(lerp(.7,-2.2,k),lerp(.3,0,k),lerp(.45,.26,k)),lerp(37,46,k))
    return p
def s_forge(kind="brass",near=False):
    """놋쇠는 때릴 때마다 모양이 잡힌다. 스텐은 그대로다"""
    def f():
        m=st0(.40);factory(.8,m=m);C.light("POINT",(-2.5,-2.5,1.6),160,(1.,.42,.10),.5);anvil(m);br=kind=="brass";S=Stick(m["brass" if br else "st"],"round");S.o.matrix_basis=T(-2.6,0,.13);tk=lambda w,h,p_:[(-.004,a_,b_) for a_,b_ in sect(w*.94,h*.94,p_)];cp=K.mesh("끝단면",tk(.20,.20,2.),[(0,j+1,j) for j in range(1,NR-1)],m["cut"],smooth=False);cp.parent=S.o;cp.matrix_parent_inverse=Matrix();S.set((.230,.230,2.,.20,.20));cp.hide_render=not near;hm=hammer(m);sp=sparks6(m,46);haze(.006,(.06,.055,.05));HT=[.42,1.0,1.58,2.16,2.74,3.32];XH=[-1.75,-1.35,-1.05,-1.6,-1.2,-1.5] if near else [-.7,.2,.9,-.2,.6,-.9]
        def p(u,q):
            n=sum(q>=h for h in HT);d=min(abs(q-h) for h in HT);pw=max([h for h in HT if h<=q] or [-9]);nx=min([h for h in HT if h>q] or [99]);w=q-pw;v=nx-q
            a=1.15*(1-ss(.30-v,0,.30)) if v<.30 else (1.15*ss(w,0,.26) if br else 1.45*(1-math.exp(-w*13)));a=min(a,1.45)
            r=clamp(n/4.) if br else 0.
            if br: K_=(lerp(.230,.200,r),lerp(.230,.200,r),lerp(2.,9.,r),lerp(.20,.17,r),lerp(.20,.17,r));S.set(K_);cp.data.vertices.foreach_set("co",A_(tk(K_[3],K_[4],K_[2]),"f4").ravel());cp.data.update()
            x=XH[max(n-1,0)%6] if v>.30 else XH[n%6];hm.matrix_basis=hamM((x,0,.24),a);j=0 if br else .10*math.exp(-w*9)*abs(math.sin(w*30))*(pw>0);S.o.matrix_basis=T(-2.6,0,.13+j)@Rx(0 if br else 0);sp(w<.16 and pw>0,(x,-.1,.25),q,.8 if br else 1.25);sh=.05*math.exp(-w*12)*math.sin(q*90)*(pw>0);k=ease(u);scam((lerp(-4.2,-3.4,k),lerp(-6.6,-5.8,k),lerp(2.6,2.2,k)+sh),(lerp(.1,-.1,k),0,.45+sh),lerp(41,44,k)) if not near else scam((lerp(-5.9,-5.2,k),lerp(-3.4,-2.7,k),lerp(1.55,1.25,k)+sh),(lerp(-1.5,-1.75,k),0,.34+sh),lerp(38,46,k))
        return p
    return f
# ---- 3~5 식당 ----
ROW=[(-2.5,.4),(2.5,.9),(-2.5,6.4),(2.5,6.9),(-2.5,12.4),(2.5,12.9)]
def hall(m,x=0):
    warmroom(1.05);[box((sx*2.5,6.5,-.3),(4.2,19,.5),m["tab"],bv=.06) for sx in(-1,1)];C.light("AREA",(0,9,9),1100,(1.,.72,.42),3.,(0,8,0));box((0,0,-3.2),(80,80,.4),m["conc"],bv=0)
def s_ban():
    """식당 나무젓가락 통에 금지 도장"""
    m=st0(.45);hall(m);G=[];rd=C.mat("금지빨강",(.62,.008,.006),.38,coat=.7,emit=.22,var=0.)
    for i,(x,y) in enumerate(ROW): cup(m,(x,y,-.05));G.append(bundle(m,m["wd"],(x,y,0),"round",15,i))
    def sg():
        a=np.linspace(0,2*PI,72);K.cords("고리",[[(2.0*math.cos(t),0,2.0*math.sin(t)) for t in a]],.20,rd,res=4);K.cords("빗금",[[(-1.42,0,1.42),(1.42,0,-1.42)]],.20,rd,res=4)
    e,_=grp(sg);TH=3.18
    def p(u,q):
        h=q>=TH;w=q-TH;show(e,q>TH-.12);z=lerp(3.2,1.,clamp((q-TH+.12)/.12));e.matrix_basis=T(0,-1.9,2.35)@S1(.82*z*(1+.05*math.exp(-max(w,0)*9)*math.sin(w*40)*h))
        for i,g in enumerate(G): d=ss(w,.18+.07*i,.56+.07*i);x,y=ROW[i];g.matrix_basis=T(x,y,-5.2*d);show(g,d<.999)
        k=ease(q/4.3);sh=.07*math.exp(-max(w,0)*9)*math.sin(q*80)*h;k=1-(1-clamp(q/3.0))**2.2;scam((lerp(-1.1,0,k),lerp(-4.6,-9.6,k),lerp(4.4,3.3,k)+sh),(lerp(-1.6,0,k),lerp(1.2,3.,k),lerp(2.6,1.95,k)+sh),36)
    return p
def s_plastic():
    """빈 통에 알록달록한 플라스틱이 꽂힌다"""
    m=st0(.45);hall(m);G=[]
    for i,(x,y) in enumerate(ROW): cup(m,(x,y,-.05));G.append(bundle(m,m["pl"],(x,y,0),"round",15,i+9))
    gn=C.mat("권함초록",(.01,.42,.09),.38,coat=.7,emit=.22);e,_=grp(lambda:K.cords("고리",[[(2.0*math.cos(t),0,2.0*math.sin(t)) for t in np.linspace(0,2*PI,72)]],.20,gn,res=4));TH=1.86
    def p(u,q):
        for i,g in enumerate(G): t=q-(.30+.16*i);d=clamp(t/.30);b=.22*math.exp(-max(t-.30,0)*8)*abs(math.sin(max(t-.30,0)*16));x,y=ROW[i];show(g,t>0);g.matrix_basis=T(x,y,7*(1-d**1.6)+b)
        h=q>=TH;w=q-TH;show(e,q>TH-.12);e.matrix_basis=T(0,-1.9,2.35)@S1(.82*lerp(3.2,1.,clamp((w+.12)/.12))*(1+.05*math.exp(-max(w,0)*9)*math.sin(w*40)*h));k=ease(u);scam((lerp(0,.25,k),lerp(-10.2,-9.2,k),lerp(3.3,3.2,k)),(lerp(0,-.1,k),3.,lerp(1.95,1.8,k)),36)
    return p
def s_steel():
    """스테인리스가 플라스틱을 밀어내고 밥상을 차지한다"""
    m=st0(.45);warmroom(1.);table(m);rg=np.random.default_rng(8);PL=[];ST=[]
    for i in range(12): y=-1.6+i*.62;o=stick(m["pl"][i%4],"round");PL.append((o,y,rg.uniform(-.10,.10)))
    for i in range(12): y=-1.6+i*.62;o=stick(m["st"],"flat",deco=m["dark"]);ST.append((o,y))
    ricebowl(m,(-4.4,4.5,0));ricebowl(m,(4.9,5.6,0));TH=.66
    def p(u,q):
        for i,(o,y,_) in enumerate(PL): t=max(q-TH-.045*i,0);d=min(t/.22,1);v=8.5*t*d;o.matrix_basis=T(-2.7-v,y,.09+.5*math.sin(min(t*4,PI))*.6)@Rz(rg_(i)*t*3+.05*math.sin(i*2.))@Rx(t*9)
        for i,(o,y) in enumerate(ST): t=(q-TH+.10-.045*i)/.30;k=1-(1-clamp(t))**3;o.matrix_basis=T(lerp(9.5,-2.7,k),y,.035)
        k=ease(u);scam((lerp(-2.6,-1.9,k),lerp(-6.6,-7.2,k),lerp(5.2,6.0,k)),(0,1.0,lerp(.3,.0,k)),36)
    return p
def rg_(i): return [1.,-.7,.5,-1.1,.8,-.4][i%6]
# ---- 7 판, 잘림 ----
def s_feed():
    """얇은 판이 들어온다"""
    m=st0(.35);factory(1.,m=m);e=press(m);o=sheet(m,L=13,x0=-6.5);haze(.006,(.05,.07,.09));r=[K.cords("굴림대",[[(x,-1.8,-.30),(x,1.8,-.30)]],.22,m["chrome"],res=4) for x in(-4.6,-5.6,-6.6,-7.6)]
    def p(u,q): e.matrix_basis=T(0,0,4.2);k=ease(q/1.35);o.matrix_basis=T(lerp(-10.5,3.2,k),0,0) if 0 else T(lerp(-10.2,0.,k),0,0);w=ease(u);scam((lerp(-7.4,-5.6,w),lerp(-7.0,-8.4,w),lerp(1.7,2.5,w)),(lerp(-2.0,0,w),0,lerp(.4,1.2,w)),lerp(36,34,w))
    return p
def s_slab():
    """잘려 나온 젓가락과 판. 단면이 납작하게 빛난다"""
    m=st0(.40);factory(1.,m=m);box((0,0,-.40),(40,40,.6),m["iron"],bv=0);sh=sheet(m,True);O=blanks(m,m["cut"]);haze(.005,(.05,.07,.09))
    def p(u,q):
        k=ease(u*1.15)
        for o in O: i=o["i"];r=ss(q,.05+.05*i,.75+.05*i);o.matrix_basis=blankM(i,1.25*r,.22*r*math.sin(i*1.3))
        scam((lerp(-1.8,-7.4,k),lerp(-7.6,-3.3,k),lerp(4.4,2.15,k)),(lerp(0,-1.6,k),0,lerp(.4,1.05,k)),lerp(36,42,k))
    return p
# ---- 8 한 번, 여러 번 ----
def s_cost():
    m=st0(.40);factory(.9,m=m);box((0,0,-.40),(60,60,.6),m["iron"],bv=0);haze(.005,(.05,.07,.09));A=Stick(m["st"],"flat",3.2);B=Stick(m["st"],"flat",3.2);HT=[1.75,2.35,2.95,3.55];H=[]
    for x in(-1.55,1.55):
        def f(): box((0,0,.55),(1.1,3.7,1.1),m["iron"],bv=.05);box((0,0,2.2),(1.35,3.9,2.2),m["mach"],bv=.08);K.cords("밀대",[[(0,0,3),(0,0,12)]],.28,m["chrome"],res=4);K.mesh("띠",[(-.68,-1.956,1.5),(.68,-1.956,1.5),(.68,-1.956,1.85),(-.68,-1.956,1.85)],[(0,1,2,3)],m["yel"],smooth=False)
        H.append((grp(f)[0],x))
    c1=coins(m,(-2.15,-1.2,-.10),1);c2=coins(m,(2.20,-1.2,-.10),16);sp=sparks6(m,40)
    def z_(q,T_): 
        if not T_: return 4.2
        v=min([t-q for t in T_ if t>=q] or [9]);w=min([q-t for t in T_ if t<=q] or [9]);return min(4.2,4.2*(1-(1-clamp(v/.20))**2) if v<.20 else 4.2,1.7*ss(w,.06,.30) if v<.35 else 4.2*ss(w,.06,.5))
    def p(u,q):
        n=sum(q>=t for t in HT);r=n/4.;A.o.matrix_basis=T(-1.55,1.6,.02)@Rz(-PI/2)@S1(1.6);A.set("flat");d=[lerp(a,b,r) for a,b in zip(KD["flat"],(.30,.24,2.6,.13,.115))];B.set(d);B.o.matrix_basis=T(1.55,1.6,.02+.10*r)@Rz(-PI/2)@S1(1.6)
        for (e,x),t in zip(H,([.42],HT)): e.matrix_basis=T(x,0,z_(q,t)+.10+(.12*r if x>0 else 0))
        c1(q>.50);c2(int(16*clamp((q-1.72)/2.7)+.5));w=min([q-t for t in HT+[.42] if q>=t] or [9]);xh=-1.55 if q<1 else 1.55;sp(w<.18,(xh,-1.7,.15),q,1.);sh=.05*math.exp(-w*12)*math.sin(q*90);k=ease(u);scam((lerp(-.5,.35,k),lerp(-10.8,-10.0,k),lerp(4.9,4.3,k)+sh),(0,-.6,.25+sh),36)
    return p
# ---- 9 쌓임 ----
def s_pile():
    """납작한 젓가락이 끝없이 깔린다"""
    m=st0(.40);factory(1.,m=m);box((0,0,-.40),(200,200,.6),m["iron"],bv=0);o0=stick(m["st"],"flat");o0.hide_render=True;rg=np.random.default_rng(6);O=[];N=78
    for r in range(14):
        for i in range(N):
            o=bpy.data.objects.new("줄",o0.data);bpy.context.collection.objects.link(o);x=-2.75+(r%2)*0+rg.normal(0,.03);y=(i-24)*.30;c=(r-6.5)*6.0;O.append((o,c+x,y,rg.normal(0,.02),.028*abs(i-24)+.12*abs(r-6.5)+rg.uniform(0,.12)))
    haze(.006,(.05,.07,.09))
    def p(u,q):
        for o,x,y,a,t in O: w=clamp((q+.18-t*1.6)/.28);o.hide_render=w<=0;o.matrix_basis=T(x,y,.0+3.2*(1-w)**2)@Rz(a)@Rx((1-w)*2.)
        k=ease(q/5.6);scam((lerp(-1.6,0,k),lerp(-5.6,-13.0,k),lerp(3.0,13.5,k)),(0,lerp(.4,1.2,k),0),lerp(38,34,k))
    return p
# ---- 10 왕의 무덤 ----
def chainlink(m,a,b,n=9,r=.10):
    for i in range(n): c=V(a).lerp(V(b),(i+.5)/n);c.z-=.35*math.sin(PI*(i+.5)/n);t=np.linspace(0,2*PI,18);ax=(0,1) if i%2 else (0,2);P=[];[P.append((c.x+math.cos(q)*r*1.35,c.y+(math.sin(q)*r if i%2 else 0),c.z+(0 if i%2 else math.sin(q)*r))) for q in t];K.cords("고리줄",[P],.026,m["bronze"],res=3)
def s_tomb():
    m=st0(.55);night((.020,.022,.030),(.012,.014,.020),(.006,.007,.010),1.);bricks(m,22,13,6.);box((0,0,-.4),(60,60,.8),m["soil"],bv=0);[box((sx*8.,0,4),(1.,16,14),m["brick"],bv=0) for sx in(-1,1)]
    box((0,.5,.28),(7.4,3.4,.56),m["brick"],bv=.08);cl=C.mat("비단",(.105,.010,.008),.75,var=.15,bump=.4,bscale=20);box((0,.45,.59),(6.6,2.6,.06),cl,bv=.02);k=(.24,.075,6.,.13,.06);O=[stick(m["bronze"],k,5.3,cap=m["cut"]) for _ in range(2)]
    for o,y in zip(O,(.02,.62)): o.matrix_basis=T(-2.9,y,.67)
    for y in(.02,.62): t=np.linspace(0,2*PI,30);K.cords("고리",[[(2.52+.17*math.cos(q),y+.17*math.sin(q),.70) for q in t]],.032,m["bronze"],res=3)
    ln=C.light("SPOT",(-5.5,-4.5,9),5200,(1.,.74,.42),.25,(0,.4,.6));ln.data.spot_size=.55;ln.data.spot_blend=.6;R=C.light("AREA",(5,-3,3),260,(.40,.62,1.),2.,(0,.4,.6));C.light("AREA",(0,-2,10),420,(1.,.66,.36),2.4,(0,6,5));haze(.022,(.055,.042,.030));cp=[bpy.data.objects[o["cap"]] for o in O]
    for c in cp: c.hide_render=True
    def p(u,q): w=ss(q,.10,.9);ln.data.energy=15000*w;k=ease(u);scam((lerp(-3.0,5.0,k),lerp(-7.4,-3.7,k),lerp(3.6,2.6,k)),(lerp(-.2,1.35,k),lerp(.8,.30,k),lerp(1.35,.66,k)),lerp(36,44,k))
    return p
# ---- 11 세 모양, 하나만 ----
def s_three():
    m=st0(.45);night((.040,.030,.030),(.022,.018,.022),(.008,.008,.012),1.);box((0,0,-.4),(60,60,.8),m["tab"],bv=0);O=[];TM=(.95,1.80,2.62)
    mt=C.mat("은",(.80,.80,.78),.27,.60,var=.04);BG=dict(round=(.42,.42,2.,.20,.20),square=(.38,.38,9.,.20,.20),flat=(.54,.155,7.,.28,.12))
    for i,k in enumerate(("round","square","flat")): o=stick(mt,BG[k],LEN,cap=m["cut"]);o.matrix_basis=T((i-1)*1.35,3.6,.55)@Rz(-PI/2);l=C.light("SPOT",((i-1)*1.35,-3.5,7.),0,(1.,.80,.54),.3,((i-1)*1.35,.4,.4));l.data.spot_size=.34;l.data.spot_blend=.5;O.append((o,bpy.data.objects[o["cap"]],l))
    C.light("AREA",(5,5,6),620,(.45,.62,1.),3.,(0,1,.5));C.light("AREA",(-5,1,7),560,(1.,.70,.42),3.,(0,1,.5));haze(.006,(.05,.04,.04));OFF=3.55
    def p(u,q):
        for i,(o,c,l) in enumerate(O):
            on=clamp((q-TM[i])/.10);fl=ss(q,OFF+.0+i*.12,OFF+.75+i*.12) if i<2 else 0;l.data.energy=2300*on*(1-fl)+(900*ss(q,OFF+.4,OFF+1.) if i==2 else 0);c.hide_render=on<=0 or fl>.05;w=ss(q,OFF+.9,OFF+1.8) if i==2 else 0;o.matrix_basis=T((i-1)*1.35*(1-w)+0*w,3.6-1.2*w,.55+.25*w-6*fl*fl)@Rz(-PI/2)@Ry(-.5*fl)
        k=ease(q/5.8);scam((lerp(-1.8,1.2,k),lerp(-7.9,-7.0,k),lerp(3.6,3.0,k)),(0,-.2,lerp(.75,.65,k)),36)
    return p
# ---- 12 끝 ----
def s_end():
    """납작한 것은 놓치고 도톰한 것은 집는다. 마지막은 첫 장면의 밥상으로"""
    m=st0(.45);warmroom(1.);table(m);sceneset(m);beans(m,(0,0,0),44,1.0,2,.28);a,b=[stick(m["st"],"flat",deco=m["dark"]) for _ in range(2)];KF=(.27,.20,1.7,.13,.12);c,d=[stick(m["st"],KF,cap=None) for _ in range(2)];tg=bean(m,(0,0,0),.20);T1=1.05;T2=2.35
    def p(u,q):
        sw=ss(q,1.55,2.05)
        for o in(a,b): show(o,sw<.98)
        for o in(c,d): show(o,sw>.02)
        # 납작한 벌
        g=lerp(.86,.40,ss(q,.25,.50)) if q<T1 else lerp(.40,.05,min((q-T1)/.05,1));lf=.55*ss(q,.52,T1);tp=V((0,-.1,.80+lf+.0+3.*sw));pair(a,b,tp,tp+V((4.0,.9,3.5)),g,.62,.95)
        g2=lerp(.95,.44,ss(q,T2-.35,T2));lf2=1.05*ss(q,T2+.15,T2+1.3);tq=V((0,-.1,.80+lf2+3.2*(1-sw)));pair(c,d,tq,tq+V((4.0,.9,3.5)),g2,.66,.95)
        if q<T1: B_=V((0,-.1,.79+lf)) if q>.25 else V((0,-.1,.74))
        elif q<1.55: w=q-T1;z=1.34+.9*w-6*w*w;B_=V((0,-.1-.25*w,max(z,.78)))
        else: B_=V((0,-.1,.79+lf2)) if q>T2 else V((0,-.12,.78))
        tg.matrix_basis=T(*B_)@Matrix.Diagonal((1.15,1.,.92,1));k=ease(u);scam((lerp(-1.6,-1.1,k),lerp(-6.2,-5.7,k),lerp(3.2,2.6,k)),(.62,.2,lerp(1.22,1.62,k)),lerp(38,39,k))
    return p
SH=dict(튕김=s_slip,꽝=s_stamp(.88),놋=s_brass,망치=s_forge("brass",True),금지=s_ban,플라스틱=s_plastic,쇠상=s_steel,안됨=s_forge("steel"),안됨2=s_forge("steel",True),판=s_feed,꽝2=s_stamp(.62,lit=True),잘림=s_slab,비용=s_cost,쌓임=s_pile,무덤=s_tomb,세모양=s_three,끝=s_end)
