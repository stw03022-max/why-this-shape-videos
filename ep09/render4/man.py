# ---------- 1930년대 사람(첫 장면과 같은 옷) ----------
def knit(n,c,sc_=60):
    x=mat(n,c,.85,noise=.10,scale=9);t=x.node_tree;b=t.nodes["Principled BSDF"];co=t.nodes.new("ShaderNodeTexCoord");w=t.nodes.new("ShaderNodeTexWave");w.inputs["Scale"].default_value=sc_;w.inputs["Distortion"].default_value=1.2;w.bands_direction="Z" if 0 else "DIAGONAL";t.links.new(co.outputs["Object"],w.inputs["Vector"]);u=t.nodes.new("ShaderNodeBump");u.inputs["Strength"].default_value=.35;u.inputs["Distance"].default_value=.006;t.links.new(w.outputs[1],u.inputs["Height"]);t.links.new(u.outputs[0],b.inputs["Normal"]);return x
RED=knit("red",(.66,.045,.018));IVO=knit("ivo",(.74,.70,.60),70);OLV=mat("olv",(.125,.115,.065),.8,noise=.2,scale=9,bump=.12);LEA=mat("lea",(.20,.075,.025),.45,noise=.25,scale=12,bump=.1,coat=.2);WOO=mat("woo",(.42,.22,.085),.45,noise=.25,scale=6,coat=.3);SKN=mat("skn",(.66,.36,.24),.5,noise=.06,scale=20);TAN=mat("tan",(.45,.25,.10),.6,noise=.2,scale=25,bump=.15);GLS=mat("gls",(.02,.025,.03),.08,.3,coat=1)
IRN=mat("irn",(.10,.11,.12),.42,.8,noise=.25,scale=14,bump=.05);NAV=knit("nav",(.03,.06,.16));GRN=knit("grn",(.03,.16,.10));MUS=knit("mus",(.62,.33,.04));GRY=mat("gry",(.16,.16,.17),.8,noise=.2,bump=.1)
HERO=dict(jk=RED,pn=OLV,hat=IVO,sc=RED,sock=IVO,bt=LEA,gl=TAN,ski=WOO);K2=dict(HERO,jk=NAV,hat=MUS,sc=NAV,pn=GRY);K3=dict(HERO,jk=GRN,hat=RED,sc=RED,pn=OLV);K4=dict(HERO,jk=MUS,hat=NAV,sc=NAV,pn=GRY)
def ik(a,h,l1,l2,hint):
    d=h-a;L=min(d.length,l1+l2-.004);u=d.normalized();k=(l1*l1-l2*l2+L*L)/(2*L);q=math.sqrt(max(0,l1*l1-k*k));n=V(hint)-u*V(hint).dot(u);n.normalize();return a+u*k+n*q,a+u*L
class Man:
    def __init__(s,k=HERO,loc=(0,0,0),yaw=0,pit=0): s.e=emp(loc);s.e.rotation_mode="ZYX";s.k=k;s.o=[];s.at(loc,yaw,pit)
    def at(s,loc,yaw=0,pit=0): s.e.location=loc;s.e.rotation_euler=(0,-pit,yaw)
    def set(s,hz=.965,hx=-.02,lean=.10,th=(.10,.10),sh=(-.14,-.14),hands=((.36,-.24,1.13),(.36,.24,1.13)),look=0,nod=0,gear="ski",poles=True,tip=0.,hat=True,toe=(0,0),gnd=False):
        if gnd: hz=.151+max(.42*math.cos(a)+.40*math.cos(b) for a,b in zip(th,sh))
        for o in s.o: bpy.data.objects.remove(o,do_unlink=True)
        A=set(bpy.data.objects);e=s.e;K=s.k;hp=V((hx,0,hz));up=V((math.sin(lean),0,math.cos(lean)));ch=hp+up*.42;S=hp+up*.50
        blob(cap(hp+up*.06,ch,.158,.166)+cap(ch+V((0,-.10,0)),ch+V((0,.10,0)),.145)+cap(S+V((0,-.13,0)),S+V((0,.13,0)),.098)+cap(hp+up*.02+V((0,-.07,0)),hp+up*.02+V((0,.07,0)),.150),K["jk"],.017,e,"jk",.022)
        blob(cap(S+up*.04,S+up*.14,.098,.090),K["sc"],.012,e,"bf",.010)
        h=emp(S+up*.15+V((.02,0,.13)),e);h.rotation_euler=(0,.05-lean*.2+nod,look)
        def ball(r,l,m,sc_=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=r,location=l);o=ob(m,h);o.scale=sc_;return o
        ball(.112,(.0,0,.0),SKN,(1.02,.90,1.10));ball(.104,(.022,0,-.062),K["sc"],(1.04,.96,.86));ball(.026,(.108,0,-.006),SKN,(1,.8,1.1))
        for q in(-1,1): rod((.090,q*.043,.022),(.122,q*.047,.022),.036,LEA,h,32);rod((.112,q*.046,.022),(.1245,q*.0475,.022),.030,GLS,h,32)
        bpy.ops.mesh.primitive_torus_add(location=(-.004,0,.022),major_radius=.110,minor_radius=.008);o=ob(LEA,h);o.scale=(1.03,.93,2.0)
        if hat:
            blob([(V((-.012,0,.060)),.120),(V((-.02,0,.095)),.108)],K["hat"],.010,h,"ht",.004);bpy.ops.mesh.primitive_torus_add(location=(-.008,0,.062),major_radius=.108,minor_radius=.021);o=ob(K["hat"],h);o.scale=(1.04,.98,1.2);blob([(V((-.03,0,.222)),.042)],K["hat"],.007,h,"pp",.022)
        L=[];SK=[];B=[]
        for i,q in enumerate((-1,1)):
            h0=hp+V((0,q*.105,-.02));kn=h0+V((math.sin(th[i]),q*.03,-math.cos(th[i])))*.42;d=V((math.sin(sh[i]),0,-math.cos(sh[i])));an=kn+d*.40;L+=cap(h0,kn,.108,.084)+cap(kn,kn+d*.14,.084,.072);SK+=cap(kn+d*.13,an,.062,.056);t=sh[i]*.0+toe[i];f=V((math.cos(t),0,math.sin(t)));n=V((-f.z,0,f.x));B+=cap(an+V((0,0,.03)),an-n*.05,.064,.058)+cap(an-n*.055-f*.02,an-n*.070+f*.15,.050,.044)
            if gear=="ski":
                sk=emp(an-n*.125+f*.05,e);sk.rotation_euler=(0,-t-tip,0);box((0,0,0),(1.45,.082,.018),K["ski"],sk,.006);box((.82,0,.055),(.24,.078,.014),K["ski"],sk,.005,rot=(0,-.50,0));box((-.02,0,.024),(.30,.07,.03),LEA,sk,.01)
            s1=S+V((0,q*.185,-.02));el,hn=ik(s1,V(hands[i]),.27,.26,(-.35,q*.55,-1));blob(cap(s1,el,.076,.066)+cap(el,hn,.064,.052),K["jk"],.013,e,f"ar{q}",.012);u=(hn-el).normalized();blob(cap(hn-u*.02,hn+u*.06,.050)+cap(hn+u*.05+V((0,-q*.012,.012)),hn+u*.08+V((0,-q*.03,.035)),.028),K["gl"],.010,e,f"gl{q}",.004)
            if poles:
                pt=hn+u*.05;a_=V((-.10 if hz>.8 else .52,q*.10,-1)).normalized();rod(pt+a_*-.10,pt+a_*(1.02 if hz>.8 else .92),.010,K["ski"],e,12)
        blob(L+cap(hp+V((0,-.08,0)),hp+V((0,.08,0)),.145),K["pn"],.016,e,"pn",.018);blob(SK,K["sock"],.012,e,"so",.006);blob(B,K["bt"],.011,e,"bt",0);s.o=[o for o in bpy.data.objects if o not in A];return s
    def stand(s,k=0.,**w):      # k: 0 서기 ~ 1 앉기
        d=dict(hz=mx(.965,.68,k),hx=mx(-.02,0,k),lean=mx(.10,-.10,k),th=(mx(.10,1.42,k),)*2,sh=(mx(-.14,.10,k),)*2,hands=((mx(.36,.44,k),-.24,mx(1.13,.98,k)),(mx(.36,.44,k),.24,mx(1.13,.98,k))));d.update(w);d['hz']=max(d['hz'],.151+.42*math.cos(d['th'][0])+.40*math.cos(d['sh'][0])) if k<.6 else d['hz'];return s.set(**d)
def pack(objs,name):      # 여러 물건을 한 묶음으로 만들어 여러 곳에 놓기
    c=bpy.data.collections.new(name);seen=set()
    def add(o):
        if o in seen: return
        seen.add(o);c.objects.link(o)
        for k in list(o.users_collection):
            if k is not c: k.objects.unlink(o)
        for h in o.children: add(h)
    bpy.context.view_layer.update();[add(o) for o in objs];return c
def put(c,loc=(0,0,0),rot=(0,0,0)): o=bpy.data.objects.new("i",None);o.instance_type="COLLECTION";o.instance_collection=c;o.location=loc;o.rotation_euler=rot;sc.collection.objects.link(o);return o
def oldchair(sd=1):      # 1936년식 한 사람 의자: 밧줄에 볼트로 꽉 물린 쇠집게
    g=emp();u=dict(g=g)
    for q in(-1,1):
        box((0,q*.050,-.005),(.26,.034,.15),IRN,g,.010);[rod((x,q*.064,z),(x,q*.082,z),.019,STL,g,6) for x in(-.085,.085) for z in(-.055,.052)]
    box((0,0,.080),(.20,.13,.022),IRN,g,.006);box((0,0,-.105),(.07,.10,.10),IRN,g,.01);rod((0,-.075,-.115),(0,.075,-.115),.022,STL,g)
    h=emp((0,0,-.115),g);u["ch"]=h;Z=-H+.115;y=sd*.36;tube([(0,0,-.0),(0,0,-.55),(-.10,y,-1.05),(-.10,y,Z+.52),(.36,y,Z+.47)],.024,IRN,h,bend=.18)
    tube([(-.10,y,Z+.92),(-.10,-y,Z+.92),(-.06,-y,Z+.50),(.38,-y,Z+.47)],.017,IRN,h,bend=.09);tube([(-.10,-y,Z+.74),(.26,-y,Z+.74),(.30,-y,Z+.48)],.014,IRN,h,bend=.07);rod((-.03,-.36,Z+.485),(-.03,.36,Z+.485),.016,IRN,h);rod((.34,-.36,Z+.462),(.34,.36,Z+.462),.016,IRN,h)
    for i in range(4): box((.00+i*.112,0,Z+.512-i*.006),(.095,.70,.026),WOO,h,.007)
    for z in(.70,.85): box((-.085,0,Z+z),(.022,.70,.085),WOO,h,.007,rot=(0,-.08,0))
    return u
def seto(u,x,z=0.,sw=0.,pit=0.,y=0.): u["g"].location=(x,y,H+z);u["g"].rotation_euler=(0,-pit,0);u["ch"].rotation_euler=(0,sw+pit,0)
_bd=[None]
def bk(p,q,**k):
    if _bd[0]: bpy.data.objects.remove(_bd[0])
    _bd[0]=backdrop(p,q,**dict(dict(d=80,w=150,dz=-10),**k))
