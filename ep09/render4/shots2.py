sl=lambda s,x0=0:(lambda x:s*max(0,x-x0))
def hill(s,x0): return lambda X,Y:np.where(X>x0,s*(X-x0),0)
def rows(n,seed,x,y,gz,s=(.8,1.3)): r=random.Random(seed);trees([(a,b,gz(a),r.uniform(*s)) for a,b in((r.uniform(*x),r.choice((-1,1))*r.uniform(*y)) for _ in range(n))])
def chairman(k,sd=1,**w):      # 옛 의자에 앉은 사람 한 벌
    u=oldchair(sd);m=Man(k);m.stand(1,hz=.70,**w);m.e.parent=u["ch"];m.e.location=(-.02,0,-H+.115);return u,m
def s_3(Q):       # 지금의 스키장: 산 아래에서 줄줄이 올라오는 의자를 위에서 봄
    SL=.40;light(60,36);gz=sl(SL,-60);g0=lambda x:SL*x;ground(lambda X,Y:SL*X);rows(60,11,(-24,16),(4.6,20),g0);pit=math.atan(SL)
    cs=[]
    for i,(a,b) in enumerate(((JKT,JK2),(GRN,RED),(NAV,MUS))):
        c=carrier();ob_=[c["g"]]
        for q,j in((-1,a),(1,b)): s=Skier(j,PNT if q<0 else GRY,(HEL,ORG,BLU)[i] if q<0 else (BLU,WHT,HEL)[i]);s.pose(0,1,0,look=.35*q*(-1)**i,swing=.10*q);s.e.parent=c["ch"];s.e.location=(.33,q*.35,-H+.02)
        setc(c,0,0);cs.append(pack([c["g"]],f"c{i}"))
    # 묶음은 비탈에 맞춰 옮긴다(의자는 곧게 매달림)
    I=[put(cs[k%3]) for k in range(6)]
    for X in(-13,): rod((X,1.7,SL*X-1),(X,1.7,H+SL*X+.55),.24,GAL);box((X,.7,H+SL*X+.52),(.24,2.6,.24),GAL);[rod((X+dx,-.05,H+SL*X-.16+dx*SL),(X+dx,.05,H+SL*X-.16+dx*SL),.17,RUB) for dx in(-.8,-.4,0,.4,.8)];box((X,.2,H+SL*X+.2),(.16,.1,.7),GAL)
    def step(t,f):
        for i,o in enumerate(I): x=-3.2-i*6.5+2.6*t;o.location=(x,0,SL*x)
        rope(lambda x:H+SL*x,-40,14,2.6*t,0)
        p=V((4.6-.25*t,-3.6,H+SL*4.6-1.0-.1*t));q=V((-5.0,.2,H+SL*-5-1.35));look(p,q,42);dof(p,(-1,0,1),4);bk(p,q,d=110,w=230,dz=-52)
        if f>=67:                # 뒤 절반: 같은 의자를 바로 앞에서 따라감
            b=t-67/24;x=-3.2-6.5+2.6*t;z=SL*x;p=V((x+1.9-.32*b,-2.9+.06*b,z+1.62-.05*b));q=V((x+.12,.0,z+1.42));look(p,q,40);dof(p,(x+.2,0,z+1.1),2.8);bk(p,q)
    return step
def tow(S0,h=1.13): return lambda x:S0*x+h
def s_4a(Q):      # 움직이는 밧줄을 손으로 붙잡고 끌려 올라감
    global RB,RK;RB=[.34,.22,.11];RK=[.34,.22,.11];S0=.27;light(-46,30);ground(lambda X,Y:S0*X);rows(50,21,(-14,46),(5.5,20),lambda x:S0*x);pit=math.atan(S0);m=Man(HERO);n=Man(K2,(0,0,0));n.set(hz=.90,hx=-.12,lean=-.12,th=(.42,.34),sh=(-.10,-.02),hands=((.22,-.18,1.09),(.07,-.18,1.09)),poles=False);n2=Man(K4);n2.set(hz=.90,hx=-.12,lean=-.12,th=(.40,.44),sh=(-.06,-.08),hands=((.22,-.18,1.09),(.07,-.18,1.09)),poles=False)
    for X in(9.5,): rod((X,.55,S0*X-1),(X,.55,S0*X+1.75),.09,WOO);box((X,.30,S0*X+1.05),(.10,.55,.09),WOO)
    def step(t,f):
        v=1.75;x=v*t-1.2;w=math.sin(t*9)*.018+math.sin(t*4.3)*.03;y=.18
        m.set(gnd=True,hz=.89+w*.6,hx=-.12+.02*math.sin(t*3.1),lean=-.12+.05*math.sin(t*3.1+.5),th=(.52-w*2,.40+w*2),sh=(-.02,.02),hands=((.23,-.18,1.09),(.07,-.18,1.09)),look=.10-.55*ss(t,1.3,1.7)*(1-ss(t,2.9,3.3)),poles=False);m.at((x,y,S0*x),0,pit)
        n.at((x+4.2,y,S0*(x+4.2)),0,pit);n2.at((x+8.3,y,S0*(x+8.3)),0,pit);rope(tow(S0),-14,34,(v+.35)*t,.12,R=.026)
        p=V((x+2.35+.1*t,-2.35,S0*x+1.55));q=V((x+.30,.2,S0*x+1.02));look(p,q,37);dof(p,(x,0,S0*x+1),2.2);bk(p,q,dz=-24,w=190,d=95)
    return step
def holed(n,c):      # 닳아서 구멍이 뚫리는 가죽: TH 를 올리면 구멍이 커진다
    x=mat(n,c,.6,noise=.22,scale=25,bump=.2);t=x.node_tree;b=t.nodes["Principled BSDF"];out_=[a for a in t.nodes if a.type=="OUTPUT_MATERIAL"][0];co=t.nodes.new("ShaderNodeTexCoord");no=t.nodes.new("ShaderNodeTexNoise");no.inputs["Scale"].default_value=22;no.inputs["Detail"].default_value=5;no.inputs["Roughness"].default_value=.62;t.links.new(co.outputs["Object"],no.inputs["Vector"])
    v=t.nodes.new("ShaderNodeValue");v.name="TH";v.outputs[0].default_value=0;s=t.nodes.new("ShaderNodeMath");s.operation="SUBTRACT";t.links.new(no.outputs[0],s.inputs[0]);t.links.new(v.outputs[0],s.inputs[1])
    r=t.nodes.new("ShaderNodeValToRGB");r.color_ramp.interpolation="CONSTANT";r.color_ramp.elements[0].color=(0,0,0,1);r.color_ramp.elements[1].position=.001;r.color_ramp.elements[1].color=(1,1,1,1);t.links.new(s.outputs[0],r.inputs[0]);tr=t.nodes.new("ShaderNodeBsdfTransparent");mxs=t.nodes.new("ShaderNodeMixShader");t.links.new(r.outputs[0],mxs.inputs[0]);t.links.new(tr.outputs[0],mxs.inputs[1])
    lk=b.inputs["Base Color"].links[0].from_socket;e=t.nodes.new("ShaderNodeMapRange");e.inputs[1].default_value=0;e.inputs[2].default_value=.022;t.links.new(s.outputs[0],e.inputs[0]);mc=t.nodes.new("ShaderNodeMixRGB");mc.inputs[1].default_value=(.75,.62,.42,1);t.links.new(e.outputs[0],mc.inputs[0]);t.links.new(lk,mc.inputs[2]);t.links.new(mc.outputs[0],b.inputs["Base Color"]);t.links.new(b.outputs[0],mxs.inputs[2]);t.links.new(mxs.outputs[0],out_.inputs[0]);return x
def fist(par,m,g=0.,cuff=True):      # 밧줄(x 방향)을 감싸 쥔 손. g 만큼 두꺼움(장갑)
    B=[];R=.034
    for i in range(4):
        x=-.046+.031*i;r=(.0125,.0135,.013,.0115)[i]+g
        for a in np.linspace(math.radians(10),math.radians(262),26): B.append((V((x,R*math.cos(a)*1.05,R*math.sin(a)*1.05)),r))
    B+=cap((-.050,.040,-.012),(.046,.040,-.012),.026+g)+cap((-.045,.030,-.034),(.040,.028,-.034),.020+g);B+=[(V((.052+.004*k,.026-.011*k,-.036-.0015*k)),.0122+g) for k in range(6)]
    o=blob(B,m,.0036,par,"fs",0,3);q=None
    if cuff: q=blob(cap((-.055,.040,-.030),(-.115,.052,-.072),.034+g,.040+g),m,.0036,par,"cf",0,3)
    return [o,q]
def openhand(par,m):
    B=cap((-.040,0,.0),(.040,0,.0),.024)+cap((-.034,0,-.045),(.030,0,-.045),.026)+cap((0,0,-.05),(0,0,-.12),.027,.026)
    for i,(x,a,l) in enumerate(((-.042,-.30,.060),(-.015,-.08,.075),(.014,.10,.078),(.042,.32,.066))): B+=cap((x,0,.012),(x+math.sin(a)*l,-.006*i,.012+math.cos(a)*l),.0125,.0105)
    B+=cap((-.036,0,-.045),(-.086,-.012,-.004),.0145,.0118);return blob(B,m,.0036,par,"oh",0,4)
def s_4b(Q):      # 장갑이 닳고 찢겨 밧줄을 따라 혼자 올라감
    global RB,RK;RB=[.40,.26,.13];RK=[.40,.26,.13];T1=Q["off"];light(-52,30);S0=.16;ground(lambda X,Y:S0*X);rows(46,31,(-10,46),(4.5,20),lambda x:S0*x);gm=holed("gh",(.27,.12,.04));TH=gm.node_tree.nodes["TH"].outputs[0];hz=tow(S0)
    G=emp();a=emp((0,0,0),G);b=emp((0,0,0),G);fist(a,SKN,-.0005);fist(b,gm,.0028);sl_=blob(cap((-.112,.052,-.070),(-.50,.10,-.34),.046,.066),RED,.006,a,"sl",.006);blob(cap((-.105,.050,-.065),(-.135,.056,-.086),.050,.052),RED,.005,a,"cu",.004)
    O=emp();openhand(O,SKN);blob(cap((0,0,-.115),(-.05,.05,-.50),.044,.066),RED,.006,O,"sl2",.006);blob(cap((0,0,-.105),(-.004,.004,-.135),.049,.051),RED,.005,O,"cu2",.004)
    r=random.Random(7);BT=[(r.uniform(.1,T1+.15),r.uniform(-.05,.05),r.uniform(.4,1.3),r.uniform(-.5,.1),r.uniform(.2,.9),r.uniform(.004,.011),r.uniform(0,6)) for _ in range(80)];bits=[]
    for q in BT: o=rod((-q[5],0,0),(q[5],0,0),.0011,TAN if q[6]<4 else WOO,None,6);bits.append(o)
    ang=-math.atan(S0)
    def step(t,f):
        w=ss(t,.15,T1);TH.default_value=mx(.20,.475,w**.8)+.02*ss(t,T1,T1+.1);v=mx(1.5,2.3,w);ph=1.5*t+.25*t*t;j=(.0015+.004*w)*(t<T1);x=.12*w-.03+.02*math.sin(t*13)*w;jx,jz=math.sin(f*2.1)*j,math.cos(f*2.9)*j
        rope(tow(S0),-9,30,ph,.10,R=.021);G.location=(x+jx,0,hz(x)+jz);G.rotation_euler=(0,ang,0);k=t-T1
        if k<0: b.location=(0,0,0);O.location=(0,0,-50);a.location=(0,0,0)
        else:
            a.location=(0,0,-50);d=.35*k+.75*k*k;b.location=(d,0,0);b.rotation_euler=(.35*math.sin(k*8),0,0);e_=1-math.exp(-k*7);O.location=(x-.10*e_,-.11*e_,hz(x)-.10*e_+.01*math.sin(k*42)*math.exp(-k*1.0));O.rotation_euler=(0,-.25+.10*math.sin(k*38)*math.exp(-k*.8),.25)
        for o,(t0,x0,vx,vy,vz,_,h) in zip(bits,BT):
            u=t-t0;o.hide_render=not(0<u<.9)
            if 0<u<.9: xx=x+x0+vx*u;o.location=(xx,-.04+vy*u,hz(x)+.03+vz*u-2.2*u*u);o.rotation_euler=(h+u*9,h*2+u*7,u*11)
        z=ss(t,T1-.05,T1+.75);p=V((x*.5+mx(.10,-.10,z),mx(-.60,-1.35,z),hz(0)+mx(.085,.20,z)));q=V((x*.5+mx(-.005,.15,z),0,hz(0)+mx(-.004,.0,z)));look(p,q,mx(52,42,z));dof(p,(x,-.03,hz(0)),mx(4,6,z));bk(p,q,dz=-24,w=190,d=95)
    return step
def s_5(Q):       # 앉으려는데 의자가 휙휙 지나가 버림
    light(-40,32);ground();rows(40,41,(-24,30),(7,24),lambda x:0);u=oldchair(-1);seto(u,0,sw=-.10);C=pack([u["g"]],"oc");I=[put(C) for _ in range(9)];m=Man(HERO);gap=4.1;V0=4.6
    for X in(-7.5,): rod((X,1.5,-1),(X,1.5,H+.9),.15,IRN);box((X,.7,H+.5),(.14,1.9,.14),IRN);rod((X,-.03,H-.22),(X,.03,H-.22),.18,IRN)
    def step(t,f):
        for i,o in enumerate(I): o.location=(-30+i*gap+(V0*t+1.7)%gap+(14 if 0 else 8),0,0)
        rope(lambda x:H,-26,18,V0*t+1.7,.5);u_=((V0*t+1.7+.0)%gap)/gap      # 의자가 바로 앞을 지나는 때 = xc 0
        xc=min((o.location.x for o in I),key=lambda q:abs(q-.2));fz=(xc-.2)/gap;near=math.exp(-(fz*5.5)**2);tr=ss(fz,-.42,-.16)*(1-ss(fz,-.10,.02));k=.46*tr
        look_=mx(1.15,-1.15,ss(fz,-.45,.40)) if fz<.42 else -1.15+2.3*ss(fz,.42,.5)
        m.stand(k,hx=-.02-.05*tr,hands=((.30,-.30-.12*tr,1.0+.10*near),(.30,.30+.12*tr,1.0+.10*near)),look=look_,lean=.10-.10*near);m.at((.35,-.92+.12*tr-.14*near,0),.0)
        p=V((3.7,-3.1,1.42+.03*t));q=V((.10,-.42,1.42));look(p,q,34);dof(p,(.35,-1.0,1.2),1.8);bk(p,q)
    return step
def s_6a(Q):      # 쇠집게가 밧줄을 볼트로 꽉 물고 있음
    global RB,RK;RK=RB;light(-58,34);SL=.12;ground(lambda X,Y:SL*X);rows(60,51,(-14,40),(2.6,20),lambda x:SL*x);u,m_=chairman(HERO,look=-.5);path=lambda x:H+SL*x
    def step(t,f):
        x=2.4*t;seto(u,x,SL*x,0,math.atan(SL));u["ch"].rotation_euler=(.0,math.atan(SL)+.02*math.sin(t*5),0);rope(path,-10,26,2.4*t,0);k=ss(t,0,1.9);k=ss(t,.35,1.75);p=V((x+mx(.42,2.1,k),mx(-.62,-3.1,k),H+SL*x+mx(.10,-.55,k)));q=V((x-.02,0,H+SL*x+mx(-.035,-1.30,k)));look(p,q,mx(46,46,k));dof(p,(x+.05,-.06,H+SL*x),5);bk(p,q,dz=-24,w=170,d=85)
    return step
def s_6b(Q):      # 하나를 세우면 산 위까지 모두 멈춰 대롱대롱
    T0=Q["stop"];SL=.36;light(-32,34);gz=lambda x:SL*x;ground(lambda X,Y:SL*X);rows(56,61,(-8,56),(5,22),gz);W=[]
    for i in range(7):
        k=(HERO,K2,K3,K4)[i%4];u=oldchair(1);m=Man(k);m.stand(1,hz=.70,poles=i%2==0,look=(-1)**i*.35,sh=(.10+.25*(i%3-1),.10-.25*(i%3-1)));m.e.parent=u["ch"];m.e.location=(-.02,0,-H+.115);W.append(u)
    for X in(12.5,31): rod((X,1.5,gz(X)-1),(X,1.5,H+gz(X)+.8),.15,IRN);box((X,.75,H+gz(X)+.55),(.14,1.8,.14),IRN);rod((X,-.03,H+gz(X)-.22),(X,.03,H+gz(X)-.22),.18,IRN);box((X,.1,H+gz(X)+.15),(.10,.08,.8),IRN)
    pit=math.atan(SL)
    def step(t,f):
        v=2.2;d=v*min(t,T0)+ (0 if t<T0 else .06*(1-math.exp(-(t-T0)*20)));rope(lambda x:H+SL*x,-12,52,d,0)
        for i,u in enumerate(W):
            x=-3.4+i*4.6+d;u_=t-T0-.03*i;sw=0 if u_<0 else -.42*math.sin(u_*4.6)*math.exp(-u_*.55);b=0 if u_<0 else .06*math.sin(u_*9+i)*math.exp(-u_*1.6);seto(u,x,SL*x+b,0,pit);u["ch"].rotation_euler=(0,sw+pit,0)
        k=ss(t,0,2.7);p=V((-3.9+.3*k,-4.3,1.55));q=V((5.0,0,H+SL*5-.95));look(p,q,41);dof(p,(1,0,2),4);bk(p,q,dz=-6,w=330,d=110)
    return step
def s_7(Q):       # 뒤에서 온 의자가 무릎 뒤에 닿고 → 앉고 → 떠오름 (느린 화면)
    T0=Q["hit"];light(38,30);ground(lambda X,Y:np.where(X>2.2,-.0*(X),0));rows(46,71,(-34,10),(6,24),lambda x:0);u=oldchair(-1);m=Man(HERO)
    v=.62;zu=lambda x:.55*max(0,x-.70)**1.35
    def step(t,f):
        x=-.36+v*(t-T0);z=zu(x) ;seto(u,x,z,.05*math.sin(max(0,t-T0)*5)*math.exp(-max(0,t-T0)*2));rope(lambda q:H+zu(q),-22,9,v*t,.0);k=ss(t,T0,T0+.62);X=0 if t<T0 else mx(0,x+.36-.02,1)
        m.stand(k*1.0,hz=mx(.965,.70,k),look=(.75*(1-ss(t,T0-.35,T0+.1))) if 1 else 0,lean=mx(.10,-.10,k)+.22*math.sin(cl((t-T0)/.35)*pi),sh=(mx(-.14,.10,k)+.35*math.sin(cl((t-T0-.35)/1.6)*2*pi)*ss(t,T0+.3,T0+.6),mx(-.14,.10,k)-.2*math.sin(cl((t-T0-.35)/1.6)*2*pi)*ss(t,T0+.3,T0+.6)));m.at((mx(0,x-.02,k) if t>T0 else 0,0,z),0)
        a=.87+.13*ss(t,.2,T0+.5);p=V((mx(1.75,2.55,a),mx(2.05,2.75,a),mx(.62,1.05,a)));q=V((mx(-.22,.10,a)+.25*max(0,t-T0),0,mx(.66,1.05,a)+z*.6));look(p,q,mx(40,36,a));dof(p,(-.02,.1,.8),1.6);bk(p,q)
    return step
def s_8a(Q):      # 너무 빠르면: 모자만 남음
    T0=Q["hit"];light(-128,32);ground();rows(50,81,(-44,-4),(3.2,20),lambda x:0);u=oldchair(1);m=Man(HERO);V1=11.;hh=emp()
    blob([(V((0,0,0)),.120),(V((-.008,0,.035)),.108)],IVO,.010,hh,"ht",.004);bpy.ops.mesh.primitive_torus_add(location=(.004,0,.002),major_radius=.108,minor_radius=.021);o=ob(IVO,hh);o.scale=(1.04,.98,1.2);blob([(V((-.018,0,.162)),.042)],IVO,.007,hh,"pp",.022)
    pl=[emp(),emp()];[rod((0,0,-1.02),(0,0,.12),.010,WOO,q,12) for q in pl]
    for X in(-9,-22): rod((X,1.5,-1),(X,1.5,H+.9),.15,IRN);box((X,.7,H+.5),(.14,1.9,.14),IRN);rod((X,-.03,H-.22),(X,.03,H-.22),.18,IRN)
    def step(t,f):
        x=-.36+V1*(t-T0);seto(u,x,0,-.10 if t<T0 else -.35*math.exp(-(t-T0)*3));rope(lambda q:H,-60,16,V1*t,1);b=t-T0;hh.hide_render=False
        if b<0: m.stand(0,look=.0+.9*ss(t,T0-.55,T0-.25),hands=((.36,-.24,1.13),(.36,.24,1.13)));m.at((0,0,0));hh.location=(0,0,-9);[setattr(q,"location",(0,0,-9)) for q in pl]
        else:
            k=ss(b,0,.12);m.stand(max(.5,k),hz=.72,hat=False,lean=-.35,th=(1.75,1.55),sh=(1.0,1.25),hands=((.30,-.55,1.55),(.30,.55,1.60)),poles=False);m.at((x-.02+.05,0,.06))
            z=1.80+1.35*b-2.0*b*b if b<.62 else 1.80+1.35*.62-2*.62**2-1.6*(b-.62);hh.location=(-.02+.10*b,0,max(.12,z));hh.rotation_euler=(.42*math.sin(b*8),.30*math.sin(b*6+.6),b*3)
            for q,s in zip(pl,(-1,1)): a=ss(b,.25,.95);q.location=(.40,s*.27,1.0-.55*a*a);q.rotation_euler=(-s*1.25*a*a,.15*a,0)
        p=V((mx(4.5,3.8,ss(t,0,1.9)),-1.55,1.30));q=V((-.1,.02,1.36));look(p,q,37);dof(p,(0,0,1.3),2.2);bk(p,q)
    return step
def s_8b(Q):      # 너무 느리면: 끝없는 줄
    light(-60,34);ground();rows(60,91,(-60,2),(4.5,24),lambda x:0);u=oldchair(1);CO=[];r=random.Random(4)
    for i,k in enumerate((K2,K3,K4,HERO)):
        m=Man(k);m.stand(0,look=(.5,-.6,.2,-.2)[i],lean=(.02,.12,.22,.06)[i],nod=(0,.1,.35,0)[i],hands=(((.36,-.24,1.13),(.36,.24,1.13)),((.12,-.36,.98),(.12,.36,.98)),((.30,-.20,1.02),(.30,.20,1.02)),((.36,-.24,1.13),(.36,.24,1.13)))[i]);CO.append(pack([m.e],f"q{i}"))
    qs=[]
    for i in range(44): x=-1.9-i*1.55;qs.append((put(CO[i%3]),x,.10*math.sin(i*1.7)+.9*math.sin(max(0,i-3)*.24),r.uniform(0,6),r.uniform(-.12,.12)))
    h=Man(HERO);h.stand(1,hz=.70);h.e.parent=u["ch"];h.e.location=(-.02,0,-H+.115)
    def step(t,f):
        seto(u,.10+.16*t,0,.015*math.sin(t*2));rope(lambda x:H,-70,14,.16*t,0)
        for o,x,y,a,yaw in qs: o.location=(x,y,0);o.rotation_euler=(.035*math.sin(t*2.2+a),0,yaw+.05*math.sin(t*1.3+a))
        k=ss(t,.05,2.1);p=V((mx(2.6,3.9,k),mx(-2.3,-2.9,k),mx(1.5,4.6,k)));q=V((mx(-1.6,-5.5,k),0,mx(1.2,.7,k)));look(p,q,mx(34,31,k));dof(p,(-1.5,0,1.2),5);bk(p,q,dz=-14,w=190,d=100)
    return step
def gait(m,ph,A,kn,hz,lean,arm,run):
    th=[A*math.sin(ph+q*pi)+(.10 if run else .02) for q in(0,1)];sh=[a-kn*max(0,math.sin(ph+q*pi+(2.2 if run else 2.0)))-.06 for a,q in zip(th,(0,1))];hn=[]
    for q,s in((1,-1),(0,1)): a=arm*math.sin(ph+q*pi);hn.append((.10+.30*math.sin(a+.25),s*(.27 if run else .29),(1.13 if run else .98)+.18*max(0,math.sin(a))+(0 if not run else .03)))
    b=abs(math.cos(ph));m.set(hz=hz+(.035 if run else .018)*b,lean=lean,th=th,sh=sh,hands=hn,gear="shoe",poles=False,toe=[min(.2,max(-.75,(x+.25)*.8)) for x in sh])
def s_10(Q):      # 빨리 걷는 사람 · 의자 · 뛰는 사람
    light(-140,33);ground();rows(56,101,(-60,-6),(4.2,22),lambda x:0);u=oldchair(1);a=Man(K2);b=Man(K4);h=Man(HERO);h.stand(1,hz=.70,gear="ski");h.e.parent=u["ch"];h.e.location=(-.02,0,-H+.115);v=2.0
    for X in(-14,-2,10): rod((X,1.9,-1),(X,1.9,H+.9),.13,IRN);box((X,.95,H+.5),(.14,2.1,.14),IRN);rod((X,-.03,H-.22),(X,.03,H-.22),.18,IRN)
    def step(t,f):
        c=v*t-6;seto(u,c,0,.03*math.sin(t*3));rope(lambda x:H,-60,16,v*t,0);xa=c+.55-.50*t;xb=c-.75+.62*t
        gait(a,t*2*pi*1.12,.44,.62,.945,.10,.55,False);a.at((xa,-1.02,0));gait(b,t*2*pi*1.42,.66,1.25,.93,.20,.8,True);b.at((xb,1.02,0))
        p=V((c+5.9,-.35,1.62));q=V((c,.0,1.42));look(p,q,37);dof(p,(c,0,1.2),4);bk(p,q)
    return step
def s_11(Q):      # 요즘 고속 리프트: 뒤에서 무섭게 달려옴
    SL=.10;light(-125,33);ground();rows(60,111,(-70,-4),(3.6,22),lambda x:0);c1=carrier();setc(c1,0,0);C=pack([c1["g"]],"cc");I=[put(C) for _ in range(5)];s=Skier()
    for X in(-16,-40): rod((X,1.9,-1),(X,1.9,H+1.15),.26,GAL);box((X,.8,H+1.0),(.26,2.8,.26),GAL);[rod((X+dx,-.05,H-.20),(X+dx,.05,H-.20),.17,RUB) for dx in(-.8,-.4,0,.4,.8)];box((X,.2,H+.4),(.18,.1,1.2),GAL)
    def step(t,f):
        v=10.4;D=3.38
        for i,o in enumerate(I): o.location=(-1.4+v*(t-D)-i*17,0,0)
        rope(lambda q:H,-90,14,v*t,1);k=ss(t,1.0,1.4);w=.02*math.sin(t*46)*ss(t,2.0,3.3);s.e.location.y=-.35;s.pose(0,0,0,look=1.30*ss(t,.35,.70)*(1-ss(t,1.7,1.95))+w*3,lean=w+.03*math.sin(t*2.4)+.05*ss(t,2.2,2.8))
        z=ss(t,.2,3.4);p=V((mx(3.9,2.9,z),1.15,mx(1.45,1.35,z)));q=V((-4.0,-.85,mx(1.85,2.0,z)));look(p,q,mx(38,31,z));dof(p,(0,-.5,1.5),2.8);bk(p,q,dz=-10,w=200)
    return step
def s_13(Q):      # 의자 쪽에서 본 무릎 뒤 → 툭
    T0=Q["hit"];light(-96,33);ground();rows(50,121,(6,46),(3.5,20),lambda x:0);st=station(-6,7,True);g=carrier();s=Skier();s.e.location.y=-.35;v=.95
    def step(t,f):
        x=-.22-v*(T0-t) if t<T0 else -.22+v*(t-T0)*.8;setc(g,x,1,0,.0);rope(lambda q:H-DROP,-14,10,3.*t,1)
        for q in st: q.rotation_euler=(0,t*v/.19,0)
        k=.9*ss(t,T0,T0+.38);s.pose(0 if t<T0 else mx(x+.22,x-.0,k),k,0,look=0,lean=-.18*math.sin(cl((t-T0)/.3)*pi));z=ss(t,0,T0);zx=(x if t<T0 else -.22+.25*(t-T0));p=V((zx+.02,-2.25,mx(.92,.80,z)));q=V((zx+.13,-.35,mx(.66,.54,z)));look(p,q,mx(40,52,z));dof(p,(0,-.45,.6),2.8);bk(p,q)
    return step
