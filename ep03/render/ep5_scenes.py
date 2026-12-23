"""롤러코스터 편 장면. 각 장면은 짓기() -> 움직이기(u, 초) 를 돌려준다"""
from ep5_kit import *
def pose(root,tk,x,up=.20): root.matrix_basis=tk.M(x,up)
def riders(R,g,t=0.,jit=1.):
    """힘 g 를 받아 숙여지는 몸. 1이면 똑바로"""
    q=clamp((g-1.2)/4.8);j=.02*jit*math.sin(t*31)+.015*jit*math.sin(t*47+1)
    for k,r in enumerate(R): bend(r,-.04+.42*q+j*q,.02+.95*q+j*1.5*(.3+q)+.02*k)
def crowdline(m,x0,x1,y,n,ang,z=GZ,arms=("down","down","point"),seed=1,rows=2):
    rg=np.random.default_rng(seed);crowd(m,[(lerp(x0,x1,(i+rg.uniform(-.25,.25))/max(n-1,1)),y-r*.75+rg.uniform(-.15,.15),z,ang+rg.uniform(-.25,.25)) for r in range(rows) for i in range(n)],arms)
# ---- 1, 18 ----
def s_loop(last=False):
    def f():
        s,_=start(.15);m=mats();night();wh=fair(m);tk=path(1.,9.);rails(tk,m);timber(m,3.75,9.);legs(tk,m,1.,tk.D0-1);legs(tk,m,tk.D1+1,tk.L-1);root,R=grp(cart,m,2,0,"up" if last else "hold");lamps();t,x,v=tk.ride(3.6 if last else 3.0);tt=np.interp(tk.DT,x,t)
        if last: crowdline(m,-3.4,4.6,-4.6,8,PI/2,arms=("up","down","up"),rows=1)
        haze(.006,(.035,.028,.045))
        def p(u,q):
            tm=(tt-.42+q*.62) if not last else (-1.15+q*1.05);d=np.interp(tm,t,x);pose(root,tk,d);riders(R,1. if last else tk.g(d,3.)*.5,q,.4);wh.matrix_basis=T(-7.5,30,7.5)@Ry(q*.10)
            if last: cam((lerp(.6,1.6,u),lerp(-17.5,-25.5,ease(u)),lerp(1.0,3.6,ease(u))),(0,0,lerp(4.4,4.6,u)),44)
            else: cam((lerp(2.6,1.2,ease(u)),lerp(-15.8,-19.2,ease(u)),lerp(3.6,2.4,u)),(0,0,lerp(5.4,4.25,ease(u))),44)
        return p
    return f
# ---- 2 ----
def s_morph():
    s,_=start(.15);m=mats();night();wh=fair(m);timber(m,3.75,9.);lamps();haze(.006,(.035,.028,.045));tk=path(1.,9.);root,R=grp(cart,m,2);box_=[None]
    for k in("steel","bulb","car","gold","leather","skin","dark"): pass
    def p(u,q):
        if box_[0]: drop(box_[0])
        k=clamp((u-.10)/.62);e=ease(k);e=e+.10*math.sin(k*PI)*(1-k);w=1-e;tk=path(w,lerp(9.,7.0,e));box_[0],_=grp(rails,tk,m)
        for o in box_[0].children:
            o.visible_shadow=False
        d=tk.D0-lerp(9.,1.6,u);pose(root,tk,d);riders(R,1.);cam((1.2-.6*u,lerp(-19.2,-16.6,ease(u)),lerp(2.4,1.7,u)),(lerp(0,-.35,u),0,lerp(4.25,3.45,ease(u))),lerp(44,40,u))
    return p
def close(m,arrowon=False): pass
def s_hit():
    """들이받듯 고리에 들어가 고개가 꺾인다"""
    s,_=start(.15);m=mats();night();fair(m);tk=path(0.,7.);rails(tk,m);timber(m,4.1,7.);lamps(7.);root,R=grp(cart,m,2);sp=[sparks(m,60,k) for k in range(4)]
    for e in sp: e.parent=root
    t,x,v=tk.ride(3.);L=C.light("AREA",(0,-4,4),150,(1.,.78,.55),.8);haze(.006,(.035,.028,.045))
    def p(u,q):
        tm=lerp(-.30,.34,u**.8);d=float(np.interp(tm,t,x));pose(root,tk,d);h=clamp((tm+.02)/.13);g=lerp(1.,6.,h);riders(R,g*(1+.12*math.sin(q*26)*(1-u)*h),q)
        for k,e in enumerate(sp): show(e,h>.1 and int(q*24)%4==k)
        o=tk.M(d).translation;sh=.05*h*(1-u)*math.sin(q*70);cam((o.x+2.0,o.y-4.9,o.z+2.0+sh),(o.x+.15,o.y,o.z+.80+sh),44,roll=-.06-.10*u);L.location=(o.x+1.5,o.y-3.2,o.z+3.)
    return p
# ---- 3 ----
def park95(m,people=True,H=7.,exit=9.,timb=True):
    tk=path(0.,H,run=30.,hill=9.5,exit=exit);rails(tk,m);legs(tk,m,1.,tk.D0-2.5);legs(tk,m,tk.D1+1,tk.L);timber(m,4.1,H)
    return tk
def s_park():
    s,_=start(.2);m=mats();night();wh=fair(m,(9.,34,8.),11);tk=park95(m);lamps(7.);root,R=grp(cart,m,2);crowdline(m,-3.5,9.,-5.2,13,PI/2,rows=2);C.light("AREA",(-14,-10,14),1500,(.45,.62,1.),6.,(-10,0,3));C.light("POINT",(3,-6.5,3.2),220,(1.,.62,.3),.5);C.light("AREA",(-22,-7,13),700,(1.,.66,.36),2.,(-18,0,7))
    def sign():
        for i,ch in enumerate("FLIP-FLAP"): o=text(ch,1.05,m["bulb"]);o.matrix_basis=T((i-4)*.86,0,0)@Matrix.Rotation(PI/2,4,"X")
        box((0,.12,0),(8.0,.12,1.5),m["wood"])
    e,_=grp(sign);e.matrix_basis=T(0,.2,9.6);haze(.006,(.035,.028,.045))
    def p(u,q):
        pose(root,tk,lerp(.8,4.2,u));riders(R,1.);k=ease(u);wh.matrix_basis=T(9,34,8)@Ry(q*.12);cam((lerp(-9.,2.6,k),lerp(-30.,-25.,k),lerp(9.5,1.5,k)),(lerp(-7.,-.2,k),0,lerp(4.4,5.0,k)),40)
    return p
def s_round(): 
    """거꾸로 한 바퀴"""
    s,_=start(.15);m=mats();night();wh=fair(m);tk=path(0.,7.,run=26.,hill=8.);rails(tk,m);timber(m,4.1,7.);lamps(7.);root,R=grp(cart,m,2);t,x,v=tk.ride(3.2);crowdline(m,-3.,4.,-3.6,6,PI/2,arms=("point","down","up"),rows=1);haze(.006,(.035,.028,.045))
    def p(u,q): d=float(np.interp(lerp(-.55,1.55,u),t,x));pose(root,tk,d);riders(R,tk.g(d,3.2)*.8,q);cam((lerp(-3.6,1.5,u),-15.2,lerp(.9,1.5,u)),(lerp(-.4,.1,u),0,lerp(3.3,3.8,u)),40)
    return p
# ---- 4 ----
def s_hill():
    """차 뒤에서 함께 내려간다"""
    s,_=start(.2);m=mats();night();fair(m,(14.,34,9.),10);tk=park95(m);lamps(7.);root,R=grp(cart,m,2);t,x,v=tk.ride(3.);crowdline(m,-6.,6.,-5.0,12,PI/2,rows=1);C.light("AREA",(-16,-9,14),1300,(1.,.68,.40),4.,(-12,0,3));C.light("AREA",(-20,8,16),900,(.4,.6,1.),5.,(-14,0,4)).visible_glossy=False;haze(.006,(.035,.028,.045));L=C.light("AREA",(0,0,0),45,(1.,.74,.5),.6);a=9.2
    for j in range(9): bulbs(m,[(16+j*3.5+3*0,lerp(-14,12,w)+j%2,2.6+(j%3)*1.1-1.0*math.sin(PI*(w*4%1))) for w in np.linspace(0,1,33)],.10)
    for j in range(8): box((52,-22+j*6.5,1.2+(j%3)),(3,5.,4+2*(j%3)),m["dark"],bv=0);bulbs(m,[(50.3,-22+j*6.5+a_,1.+(j%3)) for a_ in(-1.6,-.5,.6,1.7)],.12)
    def p(u,q):
        d=lerp(a,tk.D0-1.6,u**1.75);pose(root,tk,d);riders(R,1.+.3*math.sin(q*5)**2,q,1.5);M=tk.M(d);M2=tk.M(max(d-3.4,.1));o=M2.translation+V((0,-.55,2.15+.05*math.sin(q*29)*u));f=tk.M(min(d+5.,tk.D0+2.5)).translation+V((0,.2,lerp(1.0,2.2,u)));cam(o,f,27,roll=.03*math.sin(q*9));L.location=o+V((1.2,-1.,1.2));L.rotation_euler=(M.translation+V((0,0,.8))-L.location).to_track_quat("-Z","Y").to_euler()
    return p
def s_slam():
    """옆에서 크게: 몸이 콱 눌린다"""
    s,_=start(.2);m=mats();night();fair(m);tk=path(0.,7.);rails(tk,m);timber(m,4.1,7.);lamps(7.,.8);root,R=grp(cart,m,2,seed=2);sp=[sparks(m,50,k+9) for k in range(4)]
    for e in sp: e.parent=root
    t,x,v=tk.ride(3.);L=C.light("AREA",(0,-4,4),120,(1.,.78,.55),.7);haze(.006,(.035,.028,.045))
    def p(u,q):
        tm=np.interp(u,(0,.34,.50,1),(-.34,0.,.10,.40));d=float(np.interp(tm,t,x));pose(root,tk,d);h=clamp((u-.33)/.14);g=lerp(1.,6.,h);riders(R,g*(1+.10*math.sin(q*30)*(1-u)*h),q)
        for k,e in enumerate(sp): show(e,h>.1 and int(q*24)%4==k)
        o=tk.M(d).translation;sh=.06*h*(1-u)*math.sin(q*75);cam((o.x+.9,o.y-3.7,o.z+1.25+sh),(o.x-.05,o.y,o.z+.88+sh),50,roll=-.04-.16*u);L.location=(o.x+1.2,o.y-2.8,o.z+2.6)
    return p
# ---- 5 ----
def s_neck():
    s,_=start(.2);m=mats();night();fair(m);tk=path(0.,7.);rails(tk,m);timber(m,4.1,7.);lamps(7.);P_=[grp(person,m,i,"neck")[0] for i in(0,5,3)];C.light("AREA",(3.2,-9.6,3.2),130,(1.,.74,.48),1.,(.4,-6.6,1));C.light("AREA",(-4,-7,4),170,(.4,.6,1.),2.,(0,-6,1));haze(.006,(.035,.028,.045))
    def p(u,q):
        for k,e in enumerate(P_):
            w=q*(.62-.07*k)+k*1.7;e.matrix_basis=T(-.95+q*(.42-.04*k)-k*.95,-6.6+k*1.15,GZ+.03*abs(math.sin(w*4.2)))@Rz(-.75)@Ry(.20+.03*math.sin(w*4.2))@Matrix.Rotation(.05*math.sin(w*4.2),4,"X")
        cam((lerp(1.5,1.9,u),-10.4,lerp(.75,.9,u)),(lerp(-.75,-.1,u),-5.9,.62),46)
    return p
def s_empty():
    s,_=start(.1);m=mats();night(fill=.8);wh=fair(m,far=6);tk=path(0.,7.,run=26,exit=8.);rails(tk,m);timber(m,4.1,7.);lamps(7.,.75);root,_=grp(cart,m,0);box((-6.2,-2.3,GZ+.2),(7.,1.9,.4),m["wood"]);[box((x,-3.1,GZ+.85),(.08,.08,.95),m["wood"]) for x in np.arange(-9.4,-2.6,.95)];box((-6.1,-3.1,GZ+1.32),(6.9,.07,.09),m["wood"]);C.light("AREA",(-4.6,-5.,4.),150,(1.,.72,.42),.8,(-6,-.7,.4));haze(.006,(.035,.028,.045))
    def p(u,q): pose(root,tk,tk.D0-3.2);wh.matrix_basis=T(-7.5,30,7.5)@Ry(q*.1);cam((lerp(-3.4,-2.2,u),lerp(-8.2,-11.6,ease(u)),lerp(1.35,1.9,u)),(lerp(-3.7,-2.4,ease(u)),0,lerp(.75,2.3,ease(u))),36)
    return p
# ---- 6 ----
def s_why():
    """곧은 길에서 갑자기 꺾이는 자리"""
    s,_=start(.2);m=mats();studio();tk=path(0.,7.);rails(tk,m,bulb=False,st="white");root,R=grp(cart,m,2)
    N=60;i0=tk.i0;g1,_=grp(lambda:K.cords("곧은길",[tk.P[i0-75:i0]+np.array((0,-.56,.0))],.055,m["cyan"]));g2,_=grp(lambda:K.cords("굽은길",[tk.P[i0:i0+105]+np.array((0,-.56,.0))],.055,m["warn"]));t,x,v=tk.ride(3.)
    def p(u,q):
        d=np.interp(u,(0,.62,1),(tk.D0-5.8,tk.D0-.4,tk.D0+2.6));pose(root,tk,d);riders(R,lerp(1,6,clamp((d-tk.D0)/.8)),q);show(g2,u>.40);cam((lerp(-2.6,.4,ease(u)),lerp(-14.5,-9.4,ease(u)),lerp(2.2,1.7,u)),(lerp(-1.6,.55,ease(u)),0,lerp(2.3,1.75,u)),40)
    return p
def s_force():
    """힘 화살표가 갑자기 커진다(아주 느리게)"""
    s,_=start(.2);m=mats();studio();tk=path(0.,7.);rails(tk,m,bulb=False,st="white");root,R=grp(cart,m,2);a=arrow(m);a[0].parent=root
    def p(u,q):
        d=tk.D0+lerp(-1.5,2.3,u);pose(root,tk,d);h=clamp((d-tk.D0+.1)/.55);g=lerp(1.,6.,h)*(1-.06*u);riders(R,g*(1+.06*math.sin(q*22)*h*(1-u)),q);aset(a,.22*g);a[0].matrix_basis=T(-.10,-.05,1.42+.22*g);o=tk.M(d).translation;cam((o.x+1.3,-7.4,o.z+1.25),(o.x-.05,0,o.z+1.05),42,roll=-.05*u)
    return p
# ---- 7 ----
def s_slow():
    """느리면 꼭대기에서 떨어진다(빈 차)"""
    s,_=start(.2);m=mats();studio();tk=path(0.,7.);rails(tk,m,bulb=False,st="white");root,_=grp(cart,m,0)
    X=tk.DT-1.05;M0=tk.M(X,.20);o=M0.translation;ln=tk.D0-5.
    def p(u,q):
        k=.60
        if u<k: d=lerp(ln,X,1-(1-u/k)**2.1);root.matrix_basis=tk.M(d,.20)
        else:
            f=(u-k)*D_["느림"];z=max(o.z-.5*G*f*f*.62,-.10+.55);hit=z<=.46;y=-.0;a=min(f*2.4,1.75);root.matrix_basis=T(o.x-1.5*min(f,1.05)+0,o.y-1.55*min(f/.9,1),z)@Ry(a)@Matrix.Rotation(PI*1.0,4,"Y")@T(0,0,0) if 0 else T(o.x-.9*min(f,1.1),o.y-1.7*min(f/.8,1),z)@(Ry(-1.4*min(f,1.05))@M0.to_3x3().to_4x4())
        cam((lerp(2.2,1.2,u),-16.2,lerp(1.4,2.4,u)),(0,0,lerp(3.1,3.4,u)),40)
    return p
D_={"느림":3.}
def s_six():
    """몸무게의 여섯 배: 맨 아래에서 다섯 사람이 더 얹힌다"""
    s,_=start(.2);m=mats();studio();tk=path(0.,7.);rails(tk,m,bulb=False,st="white");root,R=grp(cart,m,1);gm=C.mat("얹힌사람",(1.,.30,.05),.5,emit=.42,var=0.);gs=[]
    def ghost():
        bl((((0,0,.05),(0,0,.14),.145,.15),((0,0,.16),(0,0,.36),.145,.165),((0,.09,.06),(.34,.10,.08),.085,.07),((0,-.09,.06),(.34,-.10,.08),.085,.07),((.36,.10,.07),(.40,.10,-.22),.06,.05),((.36,-.10,.07),(.40,-.10,-.22),.06,.05),((0,.19,.36),(.12,.26,.14),.06,.05),((0,-.19,.36),(.12,-.26,.14),.06,.05)),gm,.05,.028);bl((((0,0,.50),(0,0,.58),.092,.105),((0,0,.38),(0,0,.46),.05,.05)),gm,.02,.022)
    for k in range(5): e,_=grp(ghost);e.parent=root;gs.append(e)
    cam((0,-9,2),(0,0,1.4),40);n=[hud("%d배"%k,1.02,.55,1.05,m["amber"] if k<6 else m["warn"]) for k in range(1,7)]
    def p(u,q):
        d=tk.D0+float(np.interp(u,(0,.27,.40,1),(-6.0,-1.15,-.35,1.15)));pose(root,tk,d);c=0
        for k,e in enumerate(gs):
            a=.30+k*.085;w=clamp((u-a)/.06);c+=w>=1;show(e,u>a);sq=1-.05*c;e.matrix_basis=T(-.55,0,.98+k*.60+2.6*(1-w)**2+0)@Matrix.Diagonal((1,1,.94,1))
        q6=clamp((u-.28)/.45);bend(R[0],.10+.30*q6+.02*math.sin(q*33)*q6,.10+.75*q6)
        for k,o in enumerate(n): o.hide_render=(k!=c)
        o=tk.M(d).translation;cam((o.x+.9,-10.4,o.z+lerp(1.9,2.5,u)),(o.x+.12,0,o.z+lerp(1.5,2.15,ease(u*1.4))),42)
    return p
# ---- 9 ----
def s_grow():
    """작은 고리는 그대로 두고 그 자리에서 고리가 네 배로 커진다"""
    s,_=start(.2);m=mats();studio();b=[None];root,R=grp(cart,m,2);t0=path(0.,7.,y=.5,run=26);rails(t0,m,False,"steel",1.,.5);L=C.light("AREA",(0,-20,20),3000,(1.,.85,.65),10.);rg=np.random.default_rng(3);crowd(m,[(-3.6-i*.95,-1.7+rg.uniform(-.3,.3),GZ,rg.uniform(0,6)) for i in range(4)]+[(3.4+i*.95,-1.7+rg.uniform(-.3,.3),GZ,rg.uniform(0,6)) for i in range(4)],("point","down"))
    t,x,v=t0.ride(3.)
    def p(u,q):
        if b[0]: drop(b[0])
        k=ease(u*1.05);H=7.05*4.0**k;tk=path(0.,H,y=.75+.7*k,run=22+20*k);b[0],_=grp(rails,tk,m,False,"white",lerp(1.,2.1,k),.55);S=lerp(1.,1.45,k);root.matrix_basis=tk.M(tk.D0+.8,.20)@Matrix.Scale(S,4);f_=(q*.42+.02)%1;f_+=.061*math.sin(2*PI*f_);X_=tk.D0+(tk.D1-tk.D0)*f_;root.matrix_basis=tk.M(X_,.20)@Matrix.Scale(S,4);riders(R,.5+5.5*(.5+.5*math.cos(2*PI*f_)),q)
        L.location=(0,-20-10*k,H*.8);L.data.energy=2500*(1+5*k);Y=16.8*(H/7.)**1.0;cam((lerp(1.5,4.,u),-Y,H*.26),(0,0,H*.48),38)
    return p
def s_same():
    """큰 고리도 맨 아래는 똑같이 여섯 배"""
    s,_=start(.2);m=mats();studio();tk=path(0.,28.,y=1.1,run=36);rails(tk,m,False,"white",1.,.5);root,R=grp(cart,m,2);a=arrow(m);a[0].parent=root;cam((0,-9,2),(0,0,1.4),40);n=hud("6배",1.0,.95,1.25,m["warn"]);sp=[sparks(m,50,k+3) for k in range(4)]
    for e in sp: e.parent=root
    def p(u,q):
        d=tk.D0+lerp(-9.,5.5,1-(1-u)**1.6);pose(root,tk,d);h=clamp((d-tk.D0)/.8);g=lerp(1.,6.,h);riders(R,g*(1+.07*math.sin(q*25)*h),q);aset(a,.22*g);a[0].matrix_basis=T(-.10,-.05,1.42+.22*g);n.hide_render=u<.60
        for k,e in enumerate(sp): show(e,h>.5 and int(q*24)%4==k)
        o=tk.M(d).translation;s_=1+.5*max(0,1-(u-.62)/.08) if u>.62 else 1.;n.scale=(s_,s_,1);cam((o.x+2.2,-9.4,o.z+1.5),(o.x+.55,0,o.z+1.35),40)
    return p
# ---- 10 ----
def s_two(big=False):
    def f():
        if big: return s_same_static()
        return s_slow()
    return f
def s_same_static():
    s,_=start(.2);m=mats();studio();tk=path(0.,28.,y=1.4,run=40);rails(tk,m,False,"white",1.8,.55);root,R=grp(cart,m,2);rails(path(0.,7.,y=.5,run=26),m,False,"steel",1.3,.5);C.light("AREA",(0,-24,24),9000,(1.,.85,.65),10.,(0,0,12))
    def p(u,q): root.matrix_basis=tk.M(tk.D0+lerp(-6.,14.,u),.25)@Matrix.Scale(1.7,4);riders(R,6.,q);cam((3,-60,9),(0,0,13.8),46,sh=0)
    return p
def s_culprit():
    """범인은 동그라미: 빨간 고리가 깨져 떨어진다"""
    s,_=start(.15);m=mats();studio();tk=path(0.,7.,y=0.);N=44;P=tk.P[tk.i0:tk.i1];rg=np.random.default_rng(2);seg=[];c=P.mean(0);hot=C.mat("달아오름",(.6,.62,.66),.35,.3,emit=.02,var=0.);b_=[x for x in hot.node_tree.nodes if x.type=="BSDF_PRINCIPLED"][0]
    for k in range(N):
        a,b=int(k*len(P)/N),int((k+1)*len(P)/N)+1;Q=P[a:b];o0=Q.mean(0);o=K.cords("조각",[Q-o0],.13,hot,res=3);seg.append((o,o0,rg.normal(0,1,3),rg.uniform(0,.35)))
    def p(u,q):
        f=q-D_["범인깨짐"];h=ease((q-.25)/max(D_["범인깨짐"]-.45,.1));b_.inputs["Base Color"].default_value=(lerp(.6,1.,h),lerp(.62,.03,h),lerp(.66,.012,h),1);b_.inputs["Emission Color"].default_value=(1.,.03,.012,1);b_.inputs["Emission Strength"].default_value=.95*h
        for o,o0,r,dl in seg:
            g=max(0,f-dl*.8);v=(o0-c)*np.array((.35,1,.25));z=max(o0[2]+v[2]*g-4.9*g*g,GZ+.0);w=min(g,.9);o.matrix_basis=T(o0[0]+v[0]*min(g,1.3)+r[0]*.25*w,r[1]*1.1*w-(.0),z)@Euler(tuple(r*2.2*w)).to_matrix().to_4x4()
        k=1+.05*math.sin(q*9)*(f<0);cam((lerp(1.5,-.6,ease(u)),lerp(-17.5,-14.,ease(u)),lerp(2.6,3.2,u)),(0,0,3.3),42)
    return p
# ---- 11 ----
def s_paper():
    """1901년 설계도: 동그라미를 지우고 물방울을 그린다"""
    s,_=start(.1);m=mats();night((.012,.012,.016),(.008,.009,.014),(.004,.005,.009),1.);tb=C.mat("책상",(.095,.045,.020),.35,coat=.3,var=.14,bump=.3,bscale=8);pp=C.mat("종이",(.66,.55,.38),.9,var=.10,bump=.12,bscale=30);ink=C.mat("먹",(.02,.015,.012),.6);red=C.mat("빨강",(.55,.03,.015),.6);yl=C.mat("연필",(.80,.40,.05),.4,coat=.4);box((0,0,-.12),(30,30,.2),tb,bv=0);box((0,0,-.005),(8.4,11.6,.02),pp,bv=0)
    def curve(w,H,oy): tk=path(w,H,y=0.,run=2.2 if w<.5 else 2.0);P=tk.P;return np.c_[P[:,0],P[:,2]+oy,0*P[:,0]+.022],tk
    P0,_=curve(0.,3.5,-1.6);P1,_=curve(1.,5.0,-2.0);blue=C.mat("새잉크",(.01,.05,.30),.5)
    def ln(t,x,y,sz): o=text(t,sz,ink,ex=.002);o.matrix_basis=T(x,y,.012)
    ln("No. 667,455",0,4.9,.42);ln("CENTRIFUGAL RAILWAY",0,4.35,.36);ln("1901",0,-4.9,.40);K.cords("테두리",[[(-3.8,-5.4,.012),(3.8,-5.4,.012),(3.8,5.4,.012),(-3.8,5.4,.012),(-3.8,-5.4,.012)]],.014,ink)
    def pen():
        bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.13,depth=3.4);o=bpy.context.object;o.data.materials.append(yl);o.matrix_basis=T(0,0,2.15);bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=.13,depth=.46);o=bpy.context.object;o.data.materials.append(pp);o.matrix_basis=T(0,0,.23)@Matrix.Rotation(PI,4,"X");ball((0,0,.03),.035,ink)
    e,_=grp(pen);b=[None];C.light("AREA",(-4.5,3.5,6.),520,(1.,.72,.42),.9,(0,0,0));C.light("AREA",(6,-6,6),110,(.4,.6,1.),3.)
    X=[[(-1.9,-1.75,.03),(1.9,1.95,.03)],[(1.9,-1.75,.03),(-1.9,1.95,.03)]]
    def part(P,k): n=max(2,int(len(P)*k));return P[:n]
    def p(u,q):
        if b[0]: drop(b[0])
        t0=ease(u/.085)*.75+.25;a=clamp((u-.10)/.115);c=clamp((u-.255)/.115);d=clamp((u-.44)/.50);k=ease(d)*.999;A_=np.array
        def f():
            K.cords("옛고리",[part(P0,t0)],.030,ink)
            for w,z in zip((a,c),X):
                if w>0: K.cords("지움",[[z[0],tuple(A_(z[0])*(1-w)+A_(z[1])*w)]],.055,red)
            if d>0: K.cords("새고리",[part(P1,k)],.055,blue)
        b[0],_=grp(f);mv=lambda x,y,w:A_(x)*(1-ease(w))+A_(y)*ease(w)+A_((0,0,.5*math.sin(PI*clamp(w))))
        if d>0: t=P1[int((len(P1)-1)*k)]
        elif u>=.37: t=mv(X[1][1],P1[0],(u-.37)/.07)
        elif c>0: t=mv(X[1][0],X[1][1],0)*(1-c)+A_(X[1][1])*c
        elif a>=1: t=mv(X[0][1],X[1][0],(u-.215)/.04)
        elif a>0: t=A_(X[0][0])*(1-a)+A_(X[0][1])*a
        elif u>.085: t=mv(P0[-1],X[0][0],(u-.085)/.015)
        else: t=P0[int((len(P0)-1)*t0)]
        e.matrix_basis=T(*t)@Euler((-.30,.55,0)).to_matrix().to_4x4();cam((lerp(-1.2,.8,u),lerp(-8.6,-6.4,ease(u)),lerp(12.6,11.6,u)),(0,lerp(.55,.5,u),0),40)
    return p
def osc(tk,i,m,mt,r=.05,y=-.5):
    """그 자리에 딱 맞는 원"""
    R=1/abs(tk.k[i]);c=tk.P[i]+tk.u[i]*R;return R,c
def s_shape():
    """아래는 큰 원의 일부, 위는 작은 원의 일부"""
    s,_=start(.2);m=mats();studio();tk=path(1.,9.);rails(tk,m,False,"white");root,R=grp(cart,m,2);t,x,v=tk.ride(3.);n=tk.i1-tk.i0;ib=tk.i0+int(n*.27);it=tk.top;Rb,cb=osc(tk,ib,m,0);Rt,ct=osc(tk,it,m,0);b=[None]
    K.cords("아래",[tk.P[tk.i0+int(n*.10):tk.i0+int(n*.36)]+np.array((0,-.62,0))],.07,m["amber"]);K.cords("위",[tk.P[tk.i0+int(n*.40):tk.i0+int(n*.60)]+np.array((0,-.62,0))],.07,m["cyan"]);U=D_["모양둘"]
    def ring(c,r,a0,w,mt): return K.cords("원",[[(c[0]+r*math.cos(a0+q),-1.15,c[2]+r*math.sin(a0+q)) for q in np.linspace(0,.075*PI/ max(1,r/2.2),4)+k] for k in np.arange(0,2*PI*w+1e-3,2*PI/(26 if r<3 else 60))],.045,m[mt])
    def p(u,q):
        if b[0]: drop(b[0])
        w1=ease(u/.30);w2=ease((u-U)/.18);b[0],_=grp(lambda:(ring(cb,Rb,-PI/2,w1,"amber"),ring(ct,Rt,PI/2,w2,"cyan") if w2>0 else 0));d=float(np.interp(lerp(-.4,1.75,u),t,x));pose(root,tk,d);riders(R,tk.g(d,3.),q);k=ease((u-U+.12)/.3);cam((lerp(4.6,.8,k),lerp(-28.,-17.5,k),lerp(3.6,5.2,k)),(lerp(1.4,0,k),0,lerp(5.6,5.7,k)),42)
    return p
def s_drop():
    """물 한 방울이 거꾸로 뒤집혀 고리에 들어맞고, 힘은 6 -> 3"""
    s,_=start(.15);m=mats();studio();night((.05,.06,.10),(.018,.026,.050),(.006,.010,.022));tk=path(1.,9.,y=.75);rails(tk,m);root,R=grp(cart,m,2);t,x,v=tk.ride(3.);P=tk.P[tk.i0:tk.i1];h=P[len(P)//2:];cr=int(np.argmin(np.abs(h[len(h)//3:,0])))+len(h)//3;pr=[(abs(q[0])*.90,q[2]*.95+.18) for q in h[:cr+1][::4]];pr[0]=(0,pr[0][1]);pr.append((0,h[cr][2]+.30));zc=(pr[0][1]+pr[-1][1])/2
    def F(a,v): k=a*(len(pr)-1);i=min(int(k),len(pr)-2);r=pr[i][0]+(pr[i+1][0]-pr[i][0])*(k-i);z=pr[i][1]+(pr[i+1][1]-pr[i][1])*(k-i);return(r*math.cos(2*PI*v),.55*r*math.sin(2*PI*v),z-zc)
    wt=C.water("물",(.62,.88,1.),.07,.10);o=C.surf("물방울",F,len(pr),72,wt,cv=True);o.visible_shadow=False;n6=sign3("6배",1.9,m["warn"],(0,-.9,zc+.2));n3=sign3("3배",2.1,m["cyan"],(0,-.9,zc+.2));U=D_["절반"];W=D_["물방울끝"]
    def p(u,q):
        d=float(np.interp(lerp(-1.15,2.5,u),t,x));pose(root,tk,d);riders(R,tk.g(d,3.)*.8,q);f=ease(u/(W*.72));g=1-ease((u-W)/.08);wob=1+.03*math.sin(q*8);o.matrix_basis=T(0,0,zc)@Ry(PI*(1-f))@Matrix.Diagonal((wob*max(g,.001),1,(2-wob)*max(g,.001),1));o.hide_render=g<=.01
        n6.hide_render=not(W+.05<u<U);n3.hide_render=u<U;k=1+.45*max(0,1-(u-U)/.05) if u>=U else 1;n3.scale=(k,k,1);cam((lerp(-3.2,2.4,u),lerp(-17.8,-19.8,u),lerp(3.,4.,u)),(0,0,lerp(4.6,4.7,u)),42)
    return p
# ---- 13 ----
def s_lonely():
    s,_=start(.15);m=mats();night();wh=fair(m);tk=path(1.,9.,run=24,exit=10);rails(tk,m);timber(m,3.75,9.);lamps();root,R=grp(cart,m,1);t,x,v=tk.ride(2.7);legs(tk,m,1,tk.D0-1);box((-6.2,-2.3,GZ+.2),(7.,1.9,.4),m["wood"]);[box((x_,-3.1,GZ+.85),(.08,.08,.95),m["wood"]) for x_ in np.arange(-9.4,-2.6,.95)];box((-6.1,-3.1,GZ+1.32),(6.9,.07,.09),m["wood"]);C.light("AREA",(-4.6,-5.,4.),120,(1.,.72,.42),.8,(-6,-.7,.4));haze(.006,(.035,.028,.045))
    def p(u,q): d=float(np.interp(lerp(-.9,2.6,u),t,x));pose(root,tk,d);riders(R,tk.g(d,2.7)*.7,q);wh.matrix_basis=T(-7.5,30,7.5)@Ry(q*.12);cam((lerp(-9.8,-4.4,u),lerp(-13.2,-17.,u),lerp(.7,1.9,u)),(lerp(-1.5,-.5,u),0,lerp(3.4,4.2,u)),36)
    return p
def s_watch():
    """구경하는 자리는 북적"""
    s,_=start(.2);m=mats();night();wh=fair(m);tk=path(1.,9.,run=24,exit=16);rails(tk,m);timber(m,3.75,9.);lamps();root,R=grp(cart,m,2);t,x,v=tk.ride(3.);z0=GZ+.9
    for r in range(3): box((0,-7.2-r*1.0,GZ+.45+r*.18),(13,1.0,.9+r*.36),m["wood"])
    rg=np.random.default_rng(4);crowd(m,[(-5.6+i*.80+rg.uniform(-.12,.12),-7.2-r*1.0+rg.uniform(-.1,.1),GZ+.9+r*.36,PI/2+rg.uniform(-.25,.25)) for r in range(3) for i in range(15)],("down","point","down","up","down","down"));[box((x_,-6.65,GZ+1.45),(.07,.07,1.1),m["wood"]) for x_ in np.arange(-6.4,6.5,1.)];box((0,-6.65,GZ+2.0),(13,.08,.10),m["wood"]);bulbs(m,[(x_,-6.7,3.35-.35*math.sin(PI*((x_+6.4)%3.2)/3.2)) for x_ in np.arange(-6.4,6.5,.4)],.055);[box((x_,-6.7,GZ+2.05),(.09,.09,4.1),m["wood"]) for x_ in np.arange(-6.4,6.5,3.2)];C.light("AREA",(0,-8.4,5.6),330,(1.,.70,.40),5.,(0,-7.8,0));haze(.006,(.035,.028,.045))
    def p(u,q): d=float(np.interp(lerp(-.5,2.3,u),t,x));pose(root,tk,d);riders(R,tk.g(d,3.)*.7,q);wh.matrix_basis=T(-7.5,30,7.5)@Ry(q*.12);cam((lerp(3.4,1.6,u),lerp(-15.8,-14.4,u),lerp(2.7,3.3,ease(u))),(lerp(.2,0,u),0,lerp(3.3,4.0,u)),33)
    return p
# ---- 14 ----
def s_off():
    s,_=start(.12);m=mats();b=night();far=fair(m);tk=path(1.,9.);H_=[];P=tk.P;rails(tk,m,bulb=False);timber(m,3.75,9.);S=[int(np.searchsorted(tk.d,x)) for x in np.arange(.1,tk.L-.05,.42)];Q=[P[k]-tk.u[k]*.54-tk.b[k]*.30 for k in S];n=14;gs=[]
    order=np.argsort([-q[2] for q in Q]);C.light("AREA",(-6,-9,7),260,(.45,.62,1.),4.);L=[C.light("AREA",(5,-8,3),520,(1.,.62,.30),2.5,(0,0,3)),C.light("POINT",(0,1.2,4.5),420,(1.,.55,.22),.8)];E0=[l.data.energy for l in L];dm=C.mat("꺼진전구",(.05,.04,.035),.2,var=0.)
    for k in range(n): I=order[k::n] if 0 else order[int(k*len(Q)/n):int((k+1)*len(Q)/n)];gs.append((bulbs(m,[Q[i] for i in I]),bulbs(m,[Q[i] for i in I],mt=dm)))
    fb=[x for x in m["bulb"].node_tree.nodes if x.type=="BSDF_PRINCIPLED"][0];wrap=m["bulb"].copy();w2=[x for x in wrap.node_tree.nodes if x.type=="BSDF_PRINCIPLED"][0]
    for o in bpy.data.objects:
        if o.type=="MESH" and o.data.materials and o.data.materials[0]==m["bulb"] and o not in [g[0] for g in gs]: o.data.materials[0]=wrap
    haze(.006,(.030,.026,.042))
    def p(u,q):
        k=clamp((u-.12)/.70);on=n*(1-k)
        for i,(a,c) in enumerate(gs): lit=(n-i)<=on+1e-6 if 0 else i>=n*k;a.hide_render=not lit;c.hide_render=lit
        for l,e in zip(L,E0): l.data.energy=e*(1-k)**1.3+2
        w2.inputs["Emission Strength"].default_value=15*max(0,1-clamp((u-.3)/.5));b.inputs[1].default_value=lerp(1.,.45,k);cam((1.2,lerp(-18.,-22.5,u),lerp(2.4,3.4,u)),(0,0,4.4),44)
    return p
# ---- 15 ----
def modern(m,H=17.,run=52,exit=None,hill=0.):
    tk=path(1.,H,y=1.3,run=run,p=1.5,hill=hill,exit=exit);rails(tk,m,False,"white",1.35,.62);S=[int(np.searchsorted(tk.d,x)) for x in np.arange(.1,tk.L-.05,.8)];bulbs(m,[tk.P[k]-tk.u[k]*.78-tk.b[k]*.42 for k in S],.085,"bulb");C_=m["white"];x0=np.ptp(tk.P[tk.i0:tk.i1,0])/2+1.3
    K.cords("기둥",[[(q*x0*1.5,3.2,GZ),(q*x0*.99,1.9,H*.62)] for q in(-1,1)]+[[(q*x0*1.5,3.2,GZ),(q*x0*.55,1.9,H*.93)] for q in(-1,1)],.24,C_,res=3)
    for y in np.arange(2.,tk.D0-3,4.5): p=tk.ip(tk.P,y);K.cords("기둥",[[(p[0],p[1],GZ),(p[0],p[1],p[2]-.6)]],.16,C_)
    return tk
def train(m,n=5,arms="up"): return [grp(cart,m,2,1,arms,False,k*2) for k in range(n)]
def s_back(chase=False):
    def f():
        s,_=start(.2);m=mats();cl=C.mat("파랑불",(.12,.45,1.),emit=14.,var=0.);pk=C.mat("분홍불",(1.,.10,.30),emit=11.,var=0.);m["b2"]=cl;m["b3"]=pk;b=night((.10,.05,.085),(.030,.030,.075),(.004,.008,.028));wh=fair(m,(-16,48,12),10,9,("bulb","b2","b3"));tk=modern(m);tr=train(m);t,x,v=tk.ride(5.2);C.light("AREA",(-12,-18,14),3800,(.45,.62,1.),6.,(0,0,7));C.light("AREA",(12,-16,6),2800,(1.,.62,.34),4.,(0,0,6));C.light("AREA",(0,6,3),1500,(1.,.3,.5),3.,(0,0,8)).visible_glossy=False;haze(.0035,(.040,.028,.055))
        def p(u,q):
            s.view_settings.exposure=lerp(-4.5,.2,ease(q/.55)**.6);tm=lerp(-.05,2.35,u);d0=float(np.interp(tm,t,x))
            for k,(e,R) in enumerate(tr): d=d0-k*2.15*1.35;e.matrix_basis=tk.M(max(d,.1),.25)@Matrix.Scale(1.35,4);riders(R,1.+.5*math.sin(q*6+k)**2,q+k,1.5)
            wh.matrix_basis=T(-16,48,12)@Ry(q*.15);cam((lerp(-7.5,4.,ease(u)),lerp(-15.,-31.,ease(u)),lerp(1.2,2.6,u)),(lerp(-3.4,0,ease(u)),0,lerp(3.2,8.4,ease(u))),38)
        return p
    return f
# ---- 16 ----
def road(m):
    """곧다가 조금씩 더 굽는 길(위에서 봄)"""
    n=900;s=np.linspace(0,1,n);L=190;k=np.clip((s-.30)/.42,0,1)/34.;k=np.where(s>.72,1/34.,k);th=np.r_[0,np.cumsum((k[1:]+k[:-1])/2)*L/(n-1)];x=np.r_[0,np.cumsum(np.sin(th[1:]))*L/(n-1)];y=np.r_[0,np.cumsum(np.cos(th[1:]))*L/(n-1)];P=np.c_[x,y];N_=np.c_[np.cos(th),-np.sin(th)];as_=C.mat("아스팔트",(.030,.032,.036),.55,var=.10,bump=.2,bscale=20);wl=C.mat("흰줄길",(.8,.8,.76),.6,emit=.25,var=0.);ye=C.mat("노란줄",(.85,.55,.06),.6,emit=.25,var=0.)
    def strip(a,b,z,mt,dash=0):
        V_=[];F=[]
        for i in range(0,n,3): V_+=[(*(P[i]+N_[i]*a),z),(*(P[i]+N_[i]*b),z)]
        for i in range(len(V_)//2-1):
            if not dash or (i//4)%2==0: F.append((2*i,2*i+1,2*i+3,2*i+2))
        K.mesh("길",V_,F,mt,smooth=False)
    strip(-5.6,5.6,.0,as_);strip(-5.2,-5.0,.012,wl);strip(5.0,5.2,.012,wl);strip(-.10,.10,.012,wl,1);return P,N_,th,s,L
def car_(m,c):
    b=C.mat("승용차",c,.25,coat=1.);gl=C.mat("차창",(.01,.012,.016),.08);C.surf("차체",lambda u,v:((.90-.05*abs(2*v-1)**4)*(2*u-1),(2*v-1)*2.2,.62+.05*math.cos((2*u-1)*1.4)),8,16,b,thick=.0);box((0,0,.52),(1.78,4.35,.46),b,bv=.16);box((0,-.15,.92),(1.52,2.2,.50),gl,bv=.20)
    for x in(-.62,.62): box((x,2.17,.58),(.34,.06,.12),m["snow"]);box((x,-2.17,.62),(.34,.06,.11),m["warn"])
    for x in(-.82,.82):
        for y in(-1.35,1.35): bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.33,depth=.22);o=bpy.context.object;o.data.materials.append(m["dark"]);o.matrix_basis=T(x,y,.33)@Ry(PI/2)
    for x in(-.6,.6): d=bpy.data.lights.new("전조등","SPOT");d.energy=900;d.color=(1.,.90,.72);d.spot_size=.75;d.spot_blend=.6;o=bpy.data.objects.new("전조등",d);bpy.context.collection.objects.link(o);o.matrix_basis=T(x,2.3,.7)@Matrix.Rotation(PI/2-.10,4,"X")@Matrix.Rotation(0,4,"Y")
def s_road():
    s,_=start(.75);m=mats();night((.05,.045,.06),(.020,.026,.050),(.006,.012,.030),1.2);gr=C.mat("풀밭",(.018,.030,.016),.95,var=.25,bump=.8,bscale=3);box((60,60,-.08),(500,500,.1),gr,bv=0);P,N_,th,S,L=road(m);e,_=grp(car_,m,(.55,.03,.02));f2,_=grp(car_,m,(.4,.42,.45));b=[None]
    def lamp(p,nn): K.cords("가로등",[[(p[0]+nn[0]*7.2,p[1]+nn[1]*7.2,0),(p[0]+nn[0]*7.2,p[1]+nn[1]*7.2,7.),(p[0]+nn[0]*5.2,p[1]+nn[1]*5.2,7.4)]],.09,m["dark"]);ball((p[0]+nn[0]*5.2,p[1]+nn[1]*5.2,7.3),.22,m["bulb"]);C.light("POINT",(p[0]+nn[0]*5.0,p[1]+nn[1]*5.0,7.0),520,(1.,.66,.34),.3)
    for i in range(60,900,95): lamp(P[i],-N_[i])
    C.light("SUN",(0,0,50),2.6,(.55,.70,1.),.1,(-30,25,0));tr=C.mat("나무잎",(.020,.055,.025),.9,var=.3,bump=.8,bscale=4);rg=np.random.default_rng(5)
    for i in range(20,890,17):
        for sd in(-1,1): p_=P[i]+N_[i]*sd*rg.uniform(11,26);r=rg.uniform(1.6,3.);ball((p_[0],p_[1],r*.9),r,tr,(1,1,rg.uniform(.9,1.4)),12)
    g=np.stack((P[:,0]+N_[:,0]*2.6,P[:,1]+N_[:,1]*2.6,0*P[:,0]+.05),1);haze(.0012,(.03,.03,.045))
    def at_(q,off,z=0.): i=clamp(q)*899;j=int(min(i,898));w=i-j;p=P[j]*(1-w)+P[j+1]*w;nn=N_[j];t_=th[j]*(1-w)+th[j+1]*w;return p[0]+nn[0]*off,p[1]+nn[1]*off,t_
    def p(u,q):
        if b[0]: drop(b[0])
        k=lerp(.16,.86,u);x,y,a=at_(k,2.6);e.matrix_basis=T(x,y,0)@Rz(-a);x2,y2,a2=at_(max(k-.17,0.),2.6);f2.matrix_basis=T(x2,y2,0)@Rz(-a2);j=int(k*899);b[0],_=grp(lambda:K.cords("지나온길",[g[60:max(j-12,63)]],.22,m["amber"]));c=V((x,y,0))*.72+V((18.,lerp(38,66,u),0))*.28;cam((c.x+6,c.y-40,lerp(48.,56.,u)),(c.x+2,c.y+3,0),lerp(40,36,u))
    return p
def s_wheel():
    """핸들을 천천히"""
    s,_=start(.3);m=mats();night((.05,.045,.06),(.020,.026,.050),(.006,.012,.030),1.2);gr=C.mat("풀밭",(.018,.030,.016),.95,var=.25,bump=.8,bscale=3);box((60,60,-.08),(500,500,.1),gr,bv=0);P,N_,th,S,L=road(m)
    for i in range(20,900,60): p=P[i]-N_[i]*5.4;ball((p[0],p[1],7.3),.24,m["bulb"]);q=P[i]-N_[i]*7.2;K.cords("가로등",[[(q[0],q[1],0),(q[0],q[1],7.),(p[0],p[1],7.4)]],.09,m["dark"])
    for i in range(20,900,120): p=P[i]-N_[i]*5.;C.light("POINT",(p[0],p[1],7.),700,(1.,.66,.34),.3)
    for i in range(0,900,14): p=P[i]+N_[i]*5.9;ball((p[0],p[1],.65),.07,m["amber"],seg=8)
    dk=C.mat("계기판",(.022,.022,.025),.55,bump=.2,bscale=40);lt=C.mat("핸들가죽",(.030,.028,.028),.42,bump=.35,bscale=60);sk=m["skin"]
    def cab():
        box((.0,.95,.88),(1.9,.55,.34),dk,(-.12,0,0),.08);K.cords("앞기둥",[[(-.92,.75,1.0),(-.72,.05,1.62)],[(.92,.75,1.0),(.72,.05,1.62)],[(-.72,.05,1.62),(.72,.05,1.62)]],.028,dk,res=3)
        for k,x in enumerate((-.13,.13)): K.cords("바늘판",[[(x-.36+.085*math.cos(a),.668,1.045+.085*math.sin(a)) for a in np.linspace(-.6,PI+.6,30)]],.005,m["cyan"])
        for l in(-.6,.6): d=bpy.data.lights.new("전조등","SPOT");d.energy=2200;d.color=(1.,.90,.72);d.spot_size=.9;d.spot_blend=.6;o=bpy.data.objects.new("전조등",d);bpy.context.collection.objects.link(o);o.matrix_basis=T(l,2.4,.7)@Matrix.Rotation(PI/2-.08,4,"X")
    def wh():
        K.cords("핸들",[[(.19*math.cos(a),0,.19*math.sin(a)) for a in np.linspace(0,2*PI,90)]],.0165,lt,res=5);bl((((-.03,0,-.01),(.03,0,-.01),.058,.058),),lt,.02,.012)
        K.cords("살",[[(0,0,0),(.185*math.cos(a),0,.185*math.sin(a))] for a in(0,PI,-PI/2)],.013,lt,res=3)
        for a in(.35,PI-.35): x,z=.19*math.cos(a),.19*math.sin(a);sg=1 if x>0 else -1;bl((((x,-.018,z-.02),(x,-.018,z+.035),.034,.032),((x-sg*.012,.018,z-.01),(x-sg*.012,.018,z+.03),.020,.018)),sk,.02,.009);
    c,_=grp(cab);w,_=grp(wh);w.parent=c;L2=C.light("AREA",(0,0,0),9.,(.75,.82,1.),.6);L2.parent=c;L2.matrix_basis=T(-.25,-.35,1.60)@Matrix.Rotation(.75,4,"X");haze(.0012,(.03,.03,.045));kk=np.clip((S-.30)/.42,0,1)
    arm=[]
    for sg in(-1,1): a_,_=grp(lambda:bl((((0,0,.02),(0,0,.48),.040,.058),((0,0,0),(0,0,.05),.043,.043)),m["cl"][2],.02,.018));a_.parent=c;arm.append((sg,a_))
    def p(u,q):
        k=lerp(.24,.60,u);i=k*899;j=int(i);f=i-j;x=P[j]*(1-f)+P[j+1]*f+N_[j]*2.6;a=th[j]*(1-f)+th[j+1]*f;M=T(x[0],x[1],0)@Rz(-a);c.matrix_basis=M;w.matrix_basis=T(-.36,.40,1.0)@Matrix.Rotation(-.38,4,"X")@Ry(-(-1.5)*np.interp(k,S,kk))
        for sg,a_ in arm:
            g_=.35 if sg>0 else PI-.35;h_=w.matrix_basis@V((.19*math.cos(g_),-.05,.19*math.sin(g_)-.02));el=V((-.36+sg*.34,-.02,.70));z_=(el-h_).normalized();a_.matrix_basis=T(*h_)@z_.to_track_quat("Z","Y").to_matrix().to_4x4()
        o=M@V((-.30,-.52,1.40+.004*math.sin(q*11)));cam(o,M@V((-.24+.5*u,3.,.52)),25)
    return p
# ---- 17 ----
def s_up():
    s,_=start(.2);m=mats();night();fair(m);tk=path(1.,9.);rails(tk,m);timber(m,3.75,9.);lamps();root,R=grp(cart,m,2,0,"up");t,x,v=tk.ride(3.2);P_,_=grp(person,m,0,"down");P_.matrix_basis=T(-.35,-4.6,GZ)@Rz(PI/2-.2);C.light("AREA",(2.5,-7.5,3.),90,(1.,.72,.45),.8,(.3,-5.2,.6));n=tk.i1-tk.i0;b=[None];haze(.006,(.035,.028,.045))
    def p(u,q):
        d=float(np.interp(lerp(-1.6,2.6,u),t,x));pose(root,tk,d);riders(R,1.,q);k=ease(u);cam((lerp(1.9,1.1,k),lerp(-10.4,-9.0,k),lerp(.15,-.1,k)),(lerp(.1,0,k),lerp(-2.,0,k),lerp(2.4,5.4,k)),lerp(30,27,k))
    return p
SH=dict(고리=s_loop(),변신=s_morph,꺾임=s_hit,옛공원=s_park,거꾸로=s_round,언덕=s_hill,박힘=s_slam,아픈손님=s_neck,빈차=s_empty,왜=s_why,힘=s_force,느림=s_slow,여섯배=s_six,커짐=s_grow,똑같이=s_same,큰고리=s_same_static,범인=s_culprit,도면=s_paper,모양=s_shape,물방울=s_drop,한대뿐=s_lonely,구경=s_watch,꺼짐=s_off,돌아옴=s_back(),굽은길=s_road,핸들=s_wheel,올려다봄=s_up,끝=s_loop(True))
D_.update(느림=3.4,범인깨짐=2.42,모양둘=.42,절반=.655,물방울끝=.38)
if __name__=="__main__":   # python ep5_scenes.py 장면 u들 폴더 [크기 spp]
    import time;n=sys.argv[1];U=[float(x) for x in sys.argv[2].split(",")];W,Hh=map(int,(sys.argv[4] if len(sys.argv)>4 else "324x576").split("x"));t=time.time();f=SH[n]();print(n,"짓기",round(time.time()-t,1),flush=True)
    for u in U: t=time.time();f(u,u*3.);C.render(f"{sys.argv[3]}/{n}_{int(u*100):03d}.png",(W,Hh),int(sys.argv[5]) if len(sys.argv)>5 else 8);print(n,u,round(time.time()-t,1),flush=True)
