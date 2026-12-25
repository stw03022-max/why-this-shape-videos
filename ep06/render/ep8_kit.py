"""운전대 편 재료: 회색 시험 인형, 옆을 자른 차, 운전대와 기둥, 쇠그물, 에어백, 서랍. 차 안은 미터 단위, 가까이 보는 장면은 1 단위 = 10센티미터. 차는 +x 로 달린다"""
from ep7_kit import *
from ep6_kit import _st
UP=V((0,0,1))
def mats8():
    m=mats7();m.update(
     dum=C.mat("인형",(.40,.42,.44),.46,coat=.25,var=.05,bump=.04,bscale=30),dj=C.mat("인형마디",(.045,.047,.052),.6),dsh=C.mat("인형옷",(.60,.60,.56),.85,var=.06,bump=.25,bscale=22),
     col=C.mat("기둥주황",(1.,.19,.012),.34,coat=.5,emit=.42,var=0.),col2=C.mat("기둥속",(.80,.80,.82),.25,1.,var=.05),tipr=C.mat("닿는곳",(1.,.035,.015),.5,emit=1.1,var=0.),mesh=C.mat("쇠그물",(1.,.42,.05),.30,.7,emit=.16,var=.04),
     cream=C.mat("옛테",(.80,.72,.55),.28,coat=.8,var=.03),pad=C.mat("요즘운전대",(.030,.031,.034),.55,var=.05,bump=.12,bscale=60),teal=C.mat("옛차",(.03,.25,.27),.26,coat=.95,var=.02),roofc=C.mat("옛지붕",(.80,.76,.64),.3,coat=.8,var=.02),new=C.mat("새차",(.50,.030,.022),.24,coat=.95,var=.02),newr=C.mat("새지붕",(.42,.022,.018),.24,coat=.95,var=.02),
     cutl=C.mat("자른금",(1.,.80,.48),.5,emit=.75,var=0.),wall=C.mat("시험벽",(.30,.31,.33),.85,var=.12,bump=.5,bscale=3),paper=C.mat("도면",(.72,.64,.47),.8,var=.06,bump=.1,bscale=8),ink=C.mat("먹선",(.05,.07,.14),.7,var=0.),desk=C.mat("책상",(.16,.070,.030),.32,coat=.4,var=.18,bump=.12,bscale=5),brs=C.mat("황동",(.75,.46,.14),.25,1.,var=.06),spr=C.mat("용수철",(.62,.64,.68),.22,1.,var=.04),
     bag=K.silk("에어백",(.84,.84,.82),.30,.5,.03),sens=C.mat("감지기",(.02,.75,.95),emit=1.1,var=0.),engine=C.mat("엔진",(.13,.14,.15),.42,.8,var=.15,bump=.2,bscale=9));return m
# ---- 막대 ----
def cyl(r,mt,r2=None,n=28,caps=True,bv=0.):
    """z 0->1, 반지름 r 인 막대. between 으로 두 점 사이에 놓는다"""
    a=np.arange(n)*2*PI/n;r2=r if r2 is None else r2;V_=[(r*math.cos(t),r*math.sin(t),0) for t in a]+[(r2*math.cos(t),r2*math.sin(t),1) for t in a];F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)];o=K.mesh("막대",V_,F,mt)
    if caps:
        c=K.mesh("막대끝",V_,[(0,i+1,i) for i in range(1,n-1)]+[(n,n+i,n+i+1) for i in range(1,n-1)],mt,smooth=False);c.parent=o;c.matrix_parent_inverse=Matrix()
    return o
def frame(p,q,s=None):
    """p 에서 q 로 향하는 z축. s 를 주면 길이를 그만큼 늘린다"""
    p,q=V(p),V(q);d=q-p;L=max(d.length,1e-5);z=d/L;x=V((0,1,0)).cross(z);x=x.normalized() if x.length>1e-3 else V((1,0,0));y=z.cross(x);L=L if s is None else s
    return Matrix(((x.x,y.x,z.x*L,p.x),(x.y,y.y,z.y*L,p.y),(x.z,y.z,z.z*L,p.z),(0,0,0,1)))
def between(o,p,q): o.matrix_basis=frame(p,q)
def torus(R,r,mt,n=64,k=14):
    a=np.linspace(0,2*PI,n+1)[:-1];b=np.linspace(0,2*PI,k+1)[:-1];V_=[((R+r*math.cos(t))*math.cos(s),(R+r*math.cos(t))*math.sin(s),r*math.sin(t)) for s in a for t in b];F=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)];return K.mesh("고리",V_,F,mt)
def disc4(m,at,r,nrm=(0,-1,0)):
    """네 조각 시험 표지"""
    M=frame(at,V(at)+V(nrm),1.)
    for k in range(4): K.mesh("표지",[tuple(M@V((0,0,0)))]+[tuple(M@V((r*math.cos(t),r*math.sin(t),0))) for t in np.linspace(k*PI/2,(k+1)*PI/2,9)],[(0,i,i+1) for i in range(1,9)],m["yel" if k%2 else "blk"],smooth=False)
# ---- 시험 인형 ----
class Dummy:
    """앉은 시험 인형. set(허리자리, 몸 기울기, 목 기울기, 손 자리 둘, 발 자리)"""
    def __init__(s,m,sc=1.,shirt=None):
        s.sc=sc;s.m=m;d,j=m["dum"],m["dj"];sh=m[shirt] if shirt else d
        def tor():
            bl((((0,-.06,.02),(0,.06,.02),.105,.105),((0,0,.10),(.01,0,.26),.110,.125),((.012,-.06,.33),(.012,.06,.33),.112,.112),((-.005,-.135,.415),(-.005,.135,.415),.058,.058)),sh,.05,.018);[ball((-.005,y*.195,.415),.058,j) for y in(-1,1)];disc4(m,(.0,-.250,.415),.040);[cyl_((0,0,.455+k*.022),(0,0,.468+k*.022),.050 if k%2 else .044,j) for k in range(4)]
            if not shirt:
                for k in range(3): K.cords("갈비",[[(.125*math.cos(t)+.018,.175*math.sin(t),.22+k*.060) for t in np.linspace(-1.35,1.35,24)]],.0042,j,res=1)
        def hd():
            bl((((-.012,0,.115),(.012,0,.120),.098,.092),((.030,0,.045),(.045,0,.052),.058,.050)),d,.05,.014);ball((.108,0,.085),.017,d,(1.,.8,1.35),14);bl((((.094,-.050,.120),(.094,.050,.120),.011,.011),),d,.01,.006)
            for y in(-.036,.036): ball((.093,y,.104),.013,j,(.45,1.1,.8),14)
            K.cords("입금",[[(.098-.35*q*q,q,.028) for q in np.linspace(-.030,.030,9)]],.0030,j,res=1);K.cords("이음",[[(-.012+.099*math.cos(t),.0962*math.cos(0)*(1 if 0 else 0)+0,.118+.099*math.sin(t)) for t in np.linspace(.35,PI+.5,40)]],.0030,j,res=1);disc4(m,(-.004,-.0975,.118),.036);disc4(m,(-.004,.0975,.118),.036,(0,1,0))
        s.T,_=grp(tor);s.H,_=grp(hd);s.pel=ball((0,0,0),.115,j,(1.05,1.35,.80));s.L=[]
        for y in(-1,1):
            A=dict(y=y,ua=cyl(.044,d,.038),fa=cyl(.037,d,.028),el=ball((0,0,-9),.041,j),ha=ball((0,0,-9),.040,d,(1.25,.75,1.)),th=cyl(.076,d,.058),sh=cyl(.052,d,.036),kn=ball((0,0,-9),.061,j),ft=box((0,0,-9),(.235,.085,.075),j,bv=.025),an=ball((0,0,-9),.040,j));s.L.append(A)
        for o in(s.T,s.H): pass
    def set(s,hip,lean=0.,neck=0.,hands=None,feet=None,twist=0.,neck2=0.):
        c=s.sc;S_=Matrix.Scale(c,4);M=T(*hip)@Ry(lean)@Rz(twist)@S_;s.T.matrix_basis=M;N_=M@T(.0,0,.545)@Ry(neck)@Matrix.Rotation(neck2,4,"X");s.H.matrix_basis=N_;s.pel.matrix_basis=T(*hip)@S_@T(0,0,-.005)@Matrix.Diagonal((1.05,1.35,.80,1));s.M=M;s.N=N_
        for i,A in enumerate(s.L):
            y=A["y"];p=M@V((-.005,y*.195,.415));q=V(hands[i]) if hands else M@V((.22,y*.2,.12));a,b=.285*c,.265*c;d=q-p;L=min(d.length,(a+b)*.995);q=p+d.normalized()*L;u=d.normalized();h=(a*a-b*b+L*L)/(2*L);r=math.sqrt(max(a*a-h*h,0));w=(V((-.25,y*.55,-1.))-u*u.dot(V((-.25,y*.55,-1.)))).normalized();e=p+u*h+w*r
            between(A["ua"],p,e);between(A["fa"],e,q);A["el"].matrix_basis=T(*e)@S_;A["ha"].matrix_basis=T(*q)@S_@Matrix.Diagonal((1.25,.75,1.,1))
            for k,z in((A["ua"],c),(A["fa"],c)): B_=k.matrix_basis;k.matrix_basis=B_@Matrix.Diagonal((c,c,1,1))
            p=V(hip)+V((.04*c,y*.085*c,0));q=V(feet[i]) if feet else V(hip)+V((.72,y*.1,-.26));a,b=.42*c,.42*c;d=q-p;L=min(d.length,(a+b)*.99);u=d.normalized();q=p+u*L;h=L/2;r=math.sqrt(max(a*a-h*h,0));w=(UP-u*u.dot(UP)).normalized();e=p+u*h+w*r
            between(A["th"],p,e);between(A["sh"],e,q);[setattr(k,"matrix_basis",k.matrix_basis@Matrix.Diagonal((c,c,1,1))) for k in(A["th"],A["sh"])];A["kn"].matrix_basis=T(*e)@S_;A["an"].matrix_basis=T(*q)@S_;A["ft"].matrix_basis=T(q.x+.065*c,q.y,q.z-.035*c)@Ry(-.45)@S_
    def chest(s): return s.M@V((.125,0,.32))
    def face(s): return s.N@V((.10,0,.09))
    def head(s): return s.N@V((0,0,.11)),.105*s.sc
def cyl_(p,q,r,mt): o=cyl(r,mt);between(o,p,q);return o
# ---- 운전대와 기둥 ----
def wheel(m,old=True):
    """원점이 가운데, +z 가 운전자 쪽"""
    def f():
        if old:
            torus(.205,.0125,m["cream"]);[cyl_((0,0,-.012),(.20*math.cos(a),.20*math.sin(a),0),.0085,m["chrome"]) for a in(PI/2,-PI/2,PI)];torus(.105,.0045,m["chrome"]);ball((0,0,-.006),.038,m["chrome"],(1,1,.55));ball((0,0,.008),.022,m["cream"],(1,1,.5))
        else: torus(.180,.0175,m["pad"]);[K.cords("살",[[(.05*math.cos(a),.05*math.sin(a),-.012),(.175*math.cos(a),.175*math.sin(a),0)]],.018,m["pad"],res=3) for a in(PI/2+.12,-PI/2-.12,PI)]
    return grp(f)[0]
class Rod:
    """운전대 기둥. set(앞끝, 운전대자리, 짧아진 길이) 앞토막과 뒤토막이 겹친다"""
    def __init__(s,m,old=True,mt="col",net=False,r=.017,L=None):
        s.w=wheel(m,old);s.a=cyl(r,m[mt]);s.b=cyl(r*1.42,m[mt]);s.g=box((0,0,-9),(.16,.11,.13),m["engine"],bv=.02);s.net=Net(m["mesh"],r*2.45,8,.0042) if net else None;s.r=r;s.k=.52
    def set(s,G,W,cut=0.,wv=0.,box_=True):
        G,W=V(G),V(W);u=(W-G).normalized();L=(W-G).length;L0=L+cut;a=G+u*(L0*s.k+.02);b=W-u*(L0*(1-s.k)+.02);between(s.a,G,a if cut>1e-4 or s.net else W);between(s.b,b if s.net or cut>1e-4 else G.lerp(W,.42),W);s.w.matrix_basis=frame(W,W+u,1.)@Rz(wv);s.g.matrix_basis=T(*G) if box_ else T(0,0,-9)
        if s.net: n0=G+u*(L*.5-.17+cut*.40);s.net.o.matrix_basis=frame(n0,n0+u,1.);s.net.set(max(.36-cut,.08),clamp(cut/.21))
        s.u=u;s.W=W;return u
    def kink(s,G,J,W,net=.36,k=.25):
        """가운데 J 에서 꺾여 걸린 기둥"""
        G,J,W=V(G),V(J),V(W);u=(W-J).normalized();v=(J-G).normalized();between(s.a,G,J+v*.05);between(s.b,J-u*.03,W);s.w.matrix_basis=frame(W,W+u,1.);s.g.matrix_basis=T(*G);z=(v+u).normalized();n=J-z*net/2;s.net.o.matrix_basis=frame(n,n+z,1.);s.net.set(net,k,.03)
    def rim(s,a): return s.w.matrix_basis@V((0,0,0))+(s.w.matrix_basis.to_3x3()@V((math.cos(a),math.sin(a),0)))*.20
class Net:
    """마름모 쇠그물 통. set(길이, 구겨진 정도)"""
    def __init__(s,mt,R=.040,n=9,r=.0030,turn=.62,N=84,rows=None):
        s.R,s.n,s.N,s.turn=R,n,N,turn;c=bpy.data.curves.new("쇠그물","CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=1
        for i in range(2*n+5): q=c.splines.new("POLY");q.points.add(N-1)
        c.materials.append(mt);s.o=bpy.data.objects.new("쇠그물",c);bpy.context.collection.objects.link(s.o);s.set(1,0)
    def rad(s,u,k): return s.R*(1+k*(.62*np.abs(np.sin(PI*5*u))**.8-.12))
    def set(s,L,k,bend=0.):
        u=np.linspace(0,1,s.N);e=np.linspace(0,2*PI,s.N);S_=s.o.data.splines
        def P(u,t):
            r=s.rad(u,k)*(1+.05*k*np.sin(3*t+9*u));z=L*(u+.028*k*np.sin(2*PI*5*u+2*t));return np.c_[r*np.cos(t)+bend*np.sin(PI*u)*L,r*np.sin(t),z,1+0*u]
        for i in range(s.n):
            for j,d in enumerate((1,-1)): S_[2*i+j].points.foreach_set("co",P(u,2*PI*i/s.n+d*s.turn*2*PI*u).astype("f4").ravel())
        for j in range(5): S_[2*s.n+j].points.foreach_set("co",P(0*e+(0,.012,.5,.988,1)[j],e).astype("f4").ravel())
        s.o.data.update_tag()
# ---- 에어백 ----
class Bag:
    """원점이 운전대 가운데, +z 로 부푼다. set(부푼 정도, 파고든 공들[(자리, 반지름)], 초)"""
    def __init__(s,m,R=.31,D=.27,nu=96,nv=56):
        s.R,s.D,s.nu,s.nv=R,D,nu,nv;s.u,s.v=np.meshgrid(np.arange(nu)*2*PI/nu,np.linspace(.0015,.988,nv),indexing="ij");i=np.arange(nu)[:,None];j=np.arange(nv-1)[None];w=nv;F=np.stack((i*w+j,((i+1)%nu)*w+j,((i+1)%nu)*w+j+1,i*w+j+1),-1).reshape(-1,4);s.o=K.mesh("에어백",s.co(1.,0.).reshape(-1,3),F,m["bag"]);K.cords
    def co(s,k,t):
        u,v=s.u,s.v;e=ss1(np.array(k));a=PI*v;f=.5-.5*np.cos(a);ro=np.sin(a)**.80;R=s.R*(.20+.80*k**.75);D=s.D*(.12+.88*k**.9);seam=np.exp(-((v-.5)/.07)**2);ro=ro*(1-.050*seam*(.5+.5*np.cos(26*u))-.012*np.cos(13*u+3)*np.sin(a)**2)
        z=D*(1-f)*1.0;w=(1-k)*.34+.010;ro=ro*(1+w*(.5*np.sin(3*u+5*v+t*21)+.3*np.sin(7*u-9*v-t*33)+.22*np.sin(12*u+15*v+t*17)));z=z*(1+w*(.6*np.sin(4*u-t*27+6*v)+.4*np.sin(9*u+t*19)))+.006*np.cos(26*u)*seam
        return np.stack((R*ro*np.cos(u),R*ro*np.sin(u),z+.012),-1)
    def set(s,k,M,balls=(),t=0.,g=0.):
        show(s.o,k>.004)
        if k<=.004: return
        P=s.co(k,t).reshape(-1,3);A_M=np.array(M);W=P@A_M[:3,:3].T+A_M[:3,3];W[:,2]-=g*(P[:,2]/max(s.D,.01))**2*.10
        for c,r in balls:
            c=np.array(c,float);d=W-c;l=np.linalg.norm(d,axis=1)+1e-6;q=r+.012;ax=A_M[:3,2]/np.linalg.norm(A_M[:3,2])
            for _ in range(1):
                h=d@ax;pr=d-h[:,None]*ax;rr=np.linalg.norm(pr,axis=1);lim=np.where(rr<q*1.9,-np.sqrt(np.clip(q*q-np.minimum(rr,q)**2,0,None))+np.clip(rr-q*.92,0,None)*1.7,9.);ex=h-lim;W=W-np.where((ex>0)&(P[:,2]>.02),np.minimum(ex,.4),0)[:,None]*ax
        s.o.matrix_basis=Matrix();s.o.data.vertices.foreach_set("co",W.astype("f4").ravel());s.o.data.update()
def flaps(m):
    """운전대 가운데 덮개 두 짝. set(열린 정도)"""
    E=[]
    for s_ in(-1,1):
        e,_=grp(lambda:box((-s_*.035,0,0),(.066,.115,.020),m["pad"],bv=.008));E.append((e,s_))
    def put(M,k):
        for e,s_ in E: e.matrix_basis=M@T(s_*.070,0,.012)@Ry(s_*2.0*k)
    return put
# ---- 옆을 자른 차 ----
_ph=np.random.default_rng(4).uniform(0,6,6)
def crushV(v,d,wd=9.):
    """tcar 의 찌그러짐과 같은 식"""
    v=np.asarray(v,float);w=np.clip((v[:,0]-(2.1-3.0*max(d,.01)))/(3.0*max(d,.01)),0,1)**1.5;q=v.copy();q[:,0]-=d*w;a=min(d,.5)*.20*w;q[:,2]+=a*np.sin(v[:,0]*17+_ph[0]+v[:,1]*5)+a*.5*np.sin(v[:,1]*14+_ph[1]);q[:,1]+=a*.6*np.sin(v[:,0]*13+v[:,2]*9+_ph[2]);return q
def soft(o):
    """모서리가 매끈한 상자"""
    if o.type=="MESH" and o.name.startswith("상자"):
        for b in o.modifiers:
            if b.type=="BEVEL": b.segments=5;b.harden_normals=True;o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    return o
def half(m,old=True,lines=True):
    """옆을 자른 차. (손잡이, 찌그러짐, 바퀴). 운전대와 기둥은 따로 만든다"""
    e,cr,roll=tcar(m,half=True,test=False,col=(m["teal"],m["roofc"]) if old else (m["new"],m["newr"]),lights=True)
    for o in list(e.children_recursive):
        if o.name.startswith("핸들"): bpy.data.objects.remove(o);continue
        c_=o.matrix_basis.translation
        if o.name.startswith("상자") and ((c_-V((.72,.33,.86))).length<.02 or (c_-V((1.42,.30,.56))).length<.02): o.hide_render=True;o["hid"]=1   # 기둥을 가리는 것은 치운다
        soft(o)
    for q in(soft(box((.80,.60,.88),(.26,.20,.18),m["inner"],bv=.05)),soft(box((1.36,.60,.55),(.66,.26,.40),m["engine"],bv=.05)),box((1.36,.58,.77),(.40,.16,.06),m["chrome"],bv=.02)): q.parent=e;q.matrix_parent_inverse=Matrix()
    x=np.linspace(-2.07,2.07,90);t=np.array([_st(a)[:2] for a in x]);A=[];B_=[]
    A.append(np.c_[x[x<-1.32],0*x[x<-1.32],t[x<-1.32,0]]);A.append(np.c_[x[x>.72],0*x[x>.72],t[x>.72,0]]);A.append(np.c_[x,0*x,t[:,1]]);A+=[np.array([(2.075,0,z) for z in np.linspace(.36,.56,4)]),np.array([(-2.075,0,z) for z in np.linspace(.40,.70,4)]),np.array([(a,0,z+.03) for a,z,_ in RF[1:5]])]
    c=[K.cords("자른금",[a],.011,m["cutl"],res=1) for a in A] if lines else []
    for o in c: o.parent=e;o.matrix_parent_inverse=Matrix()
    def crush(d,**k):
        cr(d,0.,9.)
        for o,a in zip(c,A): q=crushV(a,d);o.data.splines[0].points.foreach_set("co",np.c_[q,np.ones(len(q))].astype("f4").ravel());o.data.update_tag()
    return e,crush,roll
GB=V((1.42,.34,.47));WH=V((.37,.34,.965));HIP=V((-.17,.34,.655));FEET=[V((.50,.24,.42)),V((.50,.44,.42))]      # 기둥 앞끝, 운전대, 허리, 발
def barrier(m,x,h=1.75,y0=-.55,y1=1.5):
    """부딪히는 벽(앞면이 x)"""
    box((x+.6,(y0+y1)/2,h/2),(1.2,y1-y0,h),m["wall"],bv=.03);n=9
    for k in range(n): a=y0+(y1-y0)*k/n;b=(y1-y0)/n;K.mesh("빗금",[(x-.004,a,h-.42),(x-.004,a+b*.5,h-.42),(x-.004,a+b,h-.10),(x-.004,a+b*.5,h-.10)],[(0,1,2,3)],m["yel"],smooth=False)
    for k in range(7): a=x+1.2*k/7;K.mesh("빗금",[(a,y0-.004,h-.42),(a+.085,y0-.004,h-.42),(a+.17,y0-.004,h-.10),(a+.085,y0-.004,h-.10)],[(0,1,2,3)],m["yel"],smooth=False)
LOOK=dict(old=((.150,.088,.045),(.34,.23,.13),(.062,.050,.040),(1.,.72,.42)),blue=((.050,.075,.105),(.13,.20,.27),(.045,.052,.062),(1.,.80,.55)),new=((.018,.105,.100),(.075,.27,.25),(.040,.058,.060),(.75,.95,1.)))      # 벽, 모눈, 바닥, 등
def room8(m,look="blue",k=1.,x=0.):
    """충돌 시험장: 검푸른 바닥과 멀리 늘어선 등"""
    night((.034,.050,.072),(.018,.028,.046),(.006,.011,.022),1.);f=C.mat("시험장바닥",LOOK[look][2],.24,var=.10,bump=.12,bscale=8);box((0,0,-.06),(400,400,.1),f,bv=0);C.light("AREA",(x-3.2,-5.5,4.6),620*k,(1.,.86,.68),2.2,(x,.3,.8));C.light("AREA",(x+4.5,-3.5,3.4),260*k,(.42,.66,1.),2.6,(x,.3,.8));C.light("AREA",(x-1,5.5,4.5),460*k,(.45,.68,1.),3.,(x,.3,.7))
    backw(m,LOOK[look])
def backw(m,lk,y=3.1,h=6.5):
    """거리를 재는 모눈 벽"""
    box((0,y+.1,h/2),(60,.1,h),C.mat("뒷벽",lk[0],.7,var=.10,bump=.1,bscale=2),bv=0);g=C.mat("모눈",lk[1],.7,var=0.);[box((x,y+.045,h/2),(.018,.01,h),g,bv=0) for x in np.arange(-15,15,.5)];[box((0,y+.045,z),(60,.01,.018),g,bv=0) for z in np.arange(.5,h,.5)]
    for k in range(60): a=-15+k*.5;K.mesh("빗금",[(a,y+.03,.10),(a+.25,y+.03,.10),(a+.40,y+.03,.32),(a+.15,y+.03,.32)],[(0,1,2,3)],m["yel"],smooth=False)
    for i,x in enumerate(np.arange(-9,10,3.)): box((x,y-.02,4.6),(1.5,.06,.10),C.mat("벽등%d"%i,lk[3],emit=2.2,var=0.),bv=0);C.light("AREA",(x,y-.35,4.4),42,lk[3],.5,(x,y+.1,2.0))
def studio8(k=1.,at=(0,0,0),fl=-.42):
    """가까이 보는 어두운 방(미터)"""
    c=V(at);night((.034,.048,.070),(.018,.027,.044),(.006,.010,.020),1.);f=C.mat("어두운바닥",(.034,.042,.054),.22,var=.05);box((c.x,c.y,c.z+fl-.05),(60,60,.1),f,bv=0);L=lambda p,e,q,z:C.light("AREA",tuple(c+V(p)),e*k,q,z,tuple(c));L((-.6,-.9,.9),25,(1.,.85,.66),.34);L((.9,-.5,.35),9,(.40,.66,1.),.4);L((0,.9,.6),12,(.45,.68,1.),.5);L((-.9,.5,.1),5,(1.,.55,.25),.3)
    g=C.mat("모눈",(.10,.16,.23),.7,var=0.);w=C.mat("뒷벽",(.040,.060,.088),.7,var=.10,bump=.1,bscale=4);y=c.y+1.5;z0=c.z+fl;box((c.x,y+.05,z0+1.5),(12,.1,3),w,bv=0);[box((c.x+x,y-.002,z0+1.5),(.007,.004,3),g,bv=0) for x in np.arange(-3,3.01,.2)];[box((c.x,y-.002,z0+q),(12,.004,.007),g,bv=0) for q in np.arange(.2,3,.2)]
    for i,x in enumerate((-1.2,0,1.2)): box((c.x+x,y-.03,z0+1.75),(.6,.03,.045),C.mat("벽등%d"%i,(1.,.80,.55) if i%2 else (.55,.78,1.),emit=2.2,var=0.),bv=0);C.light("AREA",(c.x+x,y-.16,z0+1.68),14,(1.,.80,.58) if i%2 else (.55,.78,1.),.25,(c.x+x,y+.1,z0+.7))
def fader(objs):
    """물체들을 서서히 비치게 한다. set(0 그대로 ~ 1 사라짐)"""
    N_=[];mm={}
    for o in objs:
        if not hasattr(o.data,"materials"): continue
        for i,m in enumerate(o.data.materials):
            if m is None or not m.node_tree: continue
            if m.name not in mm:
                q=m.copy();n=q.node_tree.nodes;l=q.node_tree.links;z=[x for x in n if x.type=="OUTPUT_MATERIAL"][0]
                if not z.inputs[0].links: continue
                src=z.inputs[0].links[0].from_socket;t=n.new("ShaderNodeBsdfTransparent");x=n.new("ShaderNodeMixShader");l.new(src,x.inputs[1]);l.new(t.outputs[0],x.inputs[2]);l.new(x.outputs[0],z.inputs[0]);x.inputs[0].default_value=0;mm[m.name]=q;N_.append(x)
            o.data.materials[i]=mm[m.name]
    def put(k):
        for x in N_: x.inputs[0].default_value=k
        for o in objs: o.hide_render=k>.995 or bool(o.get("hid"))
    return put
def seat8(m,at=(0,0,0)):
    def f(): soft(box((.10,0,.50),(.54,.50,.17),m["seat"],bv=.055));soft(box((-.20,0,.83),(.16,.50,.64),m["seat"],(0,-.20,0),.055));soft(box((-.29,0,1.24),(.11,.27,.19),m["seat"],(0,-.20,0),.045));box((.06,-.17,.33),(.62,.05,.05),m["chrome"]);box((.06,.17,.33),(.62,.05,.05),m["chrome"])
    e,_=grp(f);e.matrix_basis=T(*at);return e
