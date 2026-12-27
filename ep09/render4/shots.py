SLOW=.75
def shotA():      # 0~3초. 1.55초쯤 놓는다
    light(-62,34);T0=1.95;st=station(0,9,True);g=carrier();b=carrier();ground(lambda X,Y:np.where(X<-3,-.10*(-3-X)**1.05,0));random.seed(2);trees([(x,y,-.10*(-3-x)**1.05,s) for x,y,s in((random.uniform(-44,-14),random.choice((-1,1))*random.uniform(6,14),random.uniform(.7,1.2)) for _ in range(26))])
    def X(t): a=.55;return -VR*(T0-t) if t<T0 else (VR*(t-T0)-(VR-SLOW)*(t-T0)**2/(2*a) if t<T0+a else VR*a-(VR-SLOW)*a/2+SLOW*(t-T0-a))
    path=lambda x:H-DROP*ss(x,.12,.95);bd=[None]
    def step(t,f):
        x=X(t);op=ss(t,T0+.02,T0+.24);setc(g,x,op,0,-.10*math.sin((t-T0)*4)*math.exp(-(t-T0)*1.2)*(t>T0));setc(b,x-7.5,0);rope(path,-14,9.5,VR*(t-T0),cl((t-T0-.1)*4))
        for i,q in enumerate(st): q.rotation_euler=(0,t*SLOW/.19,0)
        k=ss(t,T0+.3,3.0);d=V((1.10,-.80,.0));p=V((x,0,H))+d*mx(1.22,1.10,k)+V((0,0,mx(-.10,.03,k)));q=(x-.05,-.05,H+.07);look(p,q,mx(46,50,k));dof(p,(x+.12,-.05,H+.05),mx(4,4,k))
        if bd[0]: bpy.data.objects.remove(bd[0])
        bd[0]=backdrop(p,(x-.05,-.02,H),d=75,w=150,dz=-22)
    return step
def shotB():
    light(-150+110,34);st=station(-3.2,6,True);g=carrier();s=Skier();s2=Skier(mat("j3",(.05,.30,.42),.6,noise=.1,bump=.1),JK2,DRK,1.0)
    ground();random.seed(5);trees([(random.uniform(-26,-8),random.uniform(-3,22),0,random.uniform(.8,1.3)) for _ in range(26)]);bd=[None]
    TT=.80;xs=0.
    def step(t,f):
        x=xs-SLOW*(TT-t)-.30;setc(g,x,1,0,.02*math.sin(t*3));path=lambda x:H-DROP;rope(path,-14,8,VR*t,1)
        for q in st: q.rotation_euler=(0,t*SLOW/.19,0)
        k=ss(t,TT,TT+.62);hx=xs+SLOW*max(0,t-TT)-.0*k;s.e.location.y=-.35;s.pose(mx(xs,x-.30+.33,k) if t>TT else xs,k,.02*(k),look=-.45*(1-ss(t,TT-.2,TT+.3)) if 0 else -.62*(1-ss(t,TT+.05,TT+.5)),lean=.12*math.sin(cl((t-TT)/.3)*pi))
        p=V((3.6,-3.5,1.45));q=V((.25,-.05,1.88));look(p,q,34);dof(p,(0,-.35,1.2),1.2)
        if bd[0]: bpy.data.objects.remove(bd[0])
        bd[0]=backdrop(p,q,d=80,w=150,dz=-10)
    return step
def shotC():
    light(-62,34);T0=.44;st=station(-9,0,True);g=carrier();ground();bd=[None]
    def step(t,f):
        x=-.55+SLOW*t if t<T0 else -.55+SLOW*T0+SLOW*(t-T0)+4.5*max(0,t-T0-.12)**2;op=1-ss(t,T0-.05,T0+.06);path=lambda q:H-DROP*(1-ss(q,x-1.0,x-.17)*1)*(1 if t<T0-.08 else 1-ss(t,T0-.14,T0));rope(path,-10,8,VR*t,1-ss(t,T0,T0+.1));setc(g,x,op)
        for q in st: q.rotation_euler=(0,t*1.6/.19,0)
        p=V((x+1.16,-.84,H-.02));look(p,(x-.03,-.05,H+.07),50);dof(p,(x+.12,-.05,H+.05),4)
        if bd[0]: bpy.data.objects.remove(bd[0])
        bd[0]=backdrop(p,(x,0,H),d=75,w=150,dz=-22)
    return step
def shotD():
    light(-28,34);SL=.42;gz=lambda x:SL*max(0,x-3)-0;ground(lambda X,Y:np.where(X>3,SL*(X-3),0));g=carrier();b=carrier();s=Skier();s.e.location.y=-.35;random.seed(8);trees([(x,y,gz(x),random.uniform(.8,1.3)) for x,y in((random.uniform(7,58),random.choice((-1,1))*random.uniform(4.5,18)) for _ in range(46))]);bd=[None]
    zz=lambda x:H+SL*max(0,x-1.2)+.25*0
    for X in(17,): rod((X,1.6,gz(X)-1),(X,1.6,zz(X)+.55),.24,GAL);box((X,.6,zz(X)+.52),(.24,2.6,.24),GAL);[rod((X+dx,-.05,zz(X)-.16+dx*SL),(X+dx,.05,zz(X)-.16+dx*SL),.17,RUB) for dx in(-.8,-.4,0,.4,.8)];box((X,.12,zz(X)-.16),(1.9,.05,.10),GAL,None,.01,rot=(0,-math.atan(SL),0));box((X,.2,zz(X)+.2),(.16,.1,.7),GAL)
    def step(t,f):
        x=2.0+3.0*t+.75*t*t;pit=math.atan(SL);z=zz(x)-H;rope(zz,-8,58,x,0);setc(g,x,0,z,-.05*math.cos(t*3),pit);setc(b,x+15,0,zz(x+15)-H,0,pit);s.pose(x-.30+.33,1,z+.02,look=0,swing=.12*math.sin(t*5))
        p=V((-2.4+x*.50,-2.7,1.75+z*.45));q=V((x+1.2,.05,zz(x)-1.45));look(p,q,32);dof(p,(x-.3,0,zz(x)-2),2)
        if bd[0]: bpy.data.objects.remove(bd[0])
        bd[0]=backdrop(p,q,d=95,w=240,dz=2)
    return step
