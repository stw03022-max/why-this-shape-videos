"""젓가락 편 재료: 젓가락(납작·네모·동그란·도톰), 콩, 그릇, 밥상, 찍는 기계, 망치, 무덤. 1 단위 = 4센티미터. 젓가락은 끝이 x=0, 손잡이가 +x"""
from ep6_kit import *
import bmesh
from ep4_scenes import sky
A_=np.array;Rx=lambda a:Matrix.Rotation(a,4,"X");S1=lambda s:Matrix.Scale(s,4)
LEN=5.5
KD=dict(flat=(.215,.062,7.,.115,.050),square=(.150,.150,9.,.085,.085),round=(.165,.165,2.,.080,.080),fat=(.215,.150,2.6,.095,.085))   # 손잡이 너비·두께, 모난 정도, 끝 너비·두께
def mats7():
    m=mats6();m.update(
     st=C.mat("스텐",(.74,.76,.79),.27,.72,var=.06,bump=.05,bscale=40),st2=C.mat("스텐판",(.56,.58,.61),.32,.80,var=.08,bump=.05,bscale=30),brass=C.mat("놋",(.83,.52,.16),.26,1.,var=.10,bump=.08,bscale=26),wd=C.mat("나무젓가락",(.78,.55,.30),.62,var=.12,bump=.20,bscale=18),
     pl=[C.mat("플라스틱%d"%i,c,.30,coat=.6,var=.02) for i,c in enumerate(((.75,.05,.04),(.04,.35,.18),(.88,.55,.05),(.10,.22,.55)))],
     tab=C.mat("밥상",(.150,.062,.026),.30,coat=.35,var=.20,bump=.12,bscale=7),bean=C.mat("콩",(.022,.012,.012),.16,coat=1.,var=.10),porc=C.mat("백자",(.78,.78,.74),.18,coat=.8,var=.02),rice=C.mat("밥",(.86,.84,.78),.42,var=.04,bump=.9,bscale=9),
     mach=C.mat("기계",(.030,.085,.075),.42,.3,var=.16,bump=.15,bscale=6),iron=C.mat("무쇠",(.075,.075,.080),.42,.85,var=.16,bump=.35,bscale=9),conc=C.mat("공장바닥",(.055,.052,.050),.38,var=.18,bump=.25,bscale=4),
     cut=C.mat("단면빛",(1.,.20,.012),emit=.95,var=0.),gold=C.mat("동전",(.90,.62,.18),.24,1.,var=.06),bronze=C.mat("청동",(.17,.30,.20),.62,.45,var=.35,bump=.6,bscale=14),brick=C.mat("벽돌",(.115,.088,.070),.9,var=.30,bump=.8,bscale=6),soil=C.mat("돌바닥",(.085,.070,.058),.95,var=.25,bump=.9,bscale=5));return m
# ---- 젓가락 ----
NR=28
def sect(w,t,p,n=NR):
    a=np.linspace(0,2*PI,n+1)[:-1]+PI/n;c,s=np.cos(a),np.sin(a);return np.c_[w/2*np.sign(c)*np.abs(c)**(2/p),t/2*np.sign(s)*np.abs(s)**(2/p)]
def stickV(k="flat",L=LEN,n=26):
    W,H,p,w1,h1=KD[k] if isinstance(k,str) else k;x=np.linspace(0,1,n);V_=[]
    for q in x: u=ss1(np.array(q*1.25));V_.append(np.c_[np.full(NR,q*L),sect(w1+(W-w1)*u,h1+(H-h1)*u,p)])
    return np.array(V_).reshape(-1,3)
def stickF(n=26):
    F=[(i*NR+j,i*NR+(j+1)%NR,(i+1)*NR+(j+1)%NR,(i+1)*NR+j) for i in range(n-1) for j in range(NR)]
    for r,d in((0,1),(n-1,-1)): F+=[tuple((r*NR+q) for q in((j,(-j-1)%NR,(-j-2)%NR,j+1)[::d])) for j in range(NR//2-1)]
    return F
def stick(m,k="flat",L=LEN,cap=None,deco=None):
    """젓가락 하나. cap: 손잡이 단면을 빛내는 재질"""
    o=K.mesh("젓가락",stickV(k,L),stickF(),m);o.data.set_sharp_from_angle(angle=.55)
    if cap:
        W,H,p=(KD[k] if isinstance(k,str) else k)[:3];q=sect(W*.93,H*.90,p);c=K.mesh("단면",[(L+.004,a,b) for a,b in q],[(0,j,j+1) for j in range(1,NR-1)],cap,smooth=False);c.parent=o;c.matrix_parent_inverse=Matrix();o["cap"]=c.name
    if deco:                                              # 손잡이 무늬
        t=(KD[k][1] if isinstance(k,str) else k[1])/2+.0015;w=(KD[k][0] if isinstance(k,str) else k[0])*.30;V_=[];F=[]
        for s in(-1,1):
            for i in range(9): x=L-.35-i*.17;b=len(V_);V_+=[(x-.055,0,s*t),(x,-w,s*t),(x+.055,0,s*t),(x,w,s*t)];F.append((b,b+1,b+2,b+3) if s>0 else (b+3,b+2,b+1,b))
        d=K.mesh("무늬",V_,F,deco,smooth=False);d.parent=o;d.matrix_parent_inverse=Matrix()
    return o
class Stick:
    """장마다 모양이 바뀌는 막대"""
    def __init__(s,m,k,L=LEN): s.o=stick(m,k,L);s.L=L
    def set(s,k): s.o.data.vertices.foreach_set("co",stickV(k,s.L).astype("f4").ravel());s.o.data.update()
def aim(tip,back,roll=0.):
    """끝이 tip, 손잡이가 back 쪽을 보는 자세"""
    t=V(tip);x=(V(back)-t).normalized();y=V((0,0,1)).cross(x);y=y.normalized() if y.length>1e-4 else V((0,1,0));z=x.cross(y);return Matrix(((x.x,y.x,z.x,t.x),(x.y,y.y,z.y,t.y),(x.z,y.z,z.z,t.z),(0,0,0,1)))@Rx(roll)
def pair(a,b,tip,back,gap,sp=.55,roll=0.):
    """젓가락 한 벌이 tip 을 사이에 두고 gap 만큼 벌어진다"""
    x=(V(back)-V(tip)).normalized();y=V((0,0,1)).cross(x).normalized()
    for o,s in((a,-1),(b,1)): t=V(tip)+y*s*gap/2;bk=V(back)+y*s*sp/2;o.matrix_basis=aim(t,bk,roll)
# ---- 그릇 ----
def rev(P,m,at=(0,0,0),n=72):
    """옆선 P[(반지름,높이)] 을 돌린 그릇"""
    P=A_(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];d/=d[-1]
    def F(u,v): return (np.interp(v,d,P[:,0])*math.cos(2*PI*u)+at[0],np.interp(v,d,P[:,0])*math.sin(2*PI*u)+at[1],np.interp(v,d,P[:,1])+at[2])
    return C.surf("그릇",F,n,46,m,cu=True)
def dish(m,at,r=1.15,h=.42,mt="porc"): return rev([(.001,.05),(r*.45,.05),(r*.72,.13),(r*.98,h),(r,h+.015),(r*1.02,h),(r*.78,.09),(r*.52,.0),(.001,.0)],m[mt],at)
def bowl(m,at,r=1.15,h=1.05,mt="st"): return rev([(.001,.07),(r*.55,.09),(r*.86,.30),(r*.95,h),(r*.98,h+.02),(r*1.01,h),(r*.93,.28),(r*.62,.02),(.001,.0)],m[mt],at)
def bean(m,at,r=.17,s=(1.15,1.,.92)): return ball(at,r,m["bean"],s,20)
def beans(m,at,n=46,R=.78,seed=1,top=.30):
    rg=np.random.default_rng(seed);O=[]
    for i in range(n): a=i*2.4;q=R*math.sqrt((i+.5)/n);z=at[2]+.22+top*(1-(q/R)**2)+rg.uniform(-.04,.04);o=bean(m,(at[0]+q*math.cos(a),at[1]+q*math.sin(a),z));o.matrix_basis=T(*o.matrix_basis.translation)@Euler(tuple(rg.uniform(-1,1,3))).to_matrix().to_4x4()@Matrix.Diagonal((1.15,1,.92,1));O.append(o)
    return O
def ricetop(m,c,R,n=900,seed=3):
    """봉긋한 밥: 밥알을 촘촘히 뿌린다"""
    ball(c,R*.985,m["rice"],(1,1,.42),40);g=ball((0,0,-50),.052,m["rice"],(2.1,1.,.9),10);rg=np.random.default_rng(seed)
    for i in range(n):
        z=1-(i+.5)/n*.92;a=i*2.39996;q=math.sqrt(1-z*z);o=bpy.data.objects.new("밥알",g.data);bpy.context.collection.objects.link(o);o.matrix_basis=T(c[0]+R*q*math.cos(a)+rg.normal(0,.02),c[1]+R*q*math.sin(a)+rg.normal(0,.02),c[2]+R*.42*z+rg.uniform(-.012,.02))@Euler((0,math.asin(min(q,1))*.42,a)).to_matrix().to_4x4()@Rz(rg.uniform(0,3.1))@Matrix.Diagonal((2.1,1.,.9,1))
def ricebowl(m,at,mt="st"): bowl(m,at,1.2,1.1,mt);ricetop(m,(at[0],at[1],at[2]+.92),1.06)
def cup(m,at,r=.62,h=1.75,mt="porc"): return rev([(.001,.08),(r*.80,.10),(r*.88,h),(r*.94,h+.03),(r,h),(r*.92,.05),(r*.85,.0),(.001,.0)],m[mt],at)
def bundle(m,mt,at,kind="round",n=14,seed=1,R=.42,L=LEN*.9):
    """통에 꽂힌 젓가락 묶음(손잡이). mt 는 재질 또는 목록"""
    rg=np.random.default_rng(seed)
    def f():
        for i in range(n): a=i*2.4;q=R*math.sqrt((i+.5)/n);b=(q*.55*math.cos(a),q*.55*math.sin(a),.12);t=(q*1.45*math.cos(a)+rg.normal(0,.06),q*1.45*math.sin(a)+rg.normal(0,.06),LEN*.9+rg.uniform(-.12,.12));o=stick(mt[i%len(mt)] if isinstance(mt,list) else mt,kind,L);o.matrix_basis=aim(b,t,rg.uniform(0,3))
    e,_=grp(f);e.matrix_basis=T(*at);return e
def table(m,z=0.,w=60): box((0,0,z-.4),(w,w,.8),m["tab"],bv=.02)
def warmroom(k=1.,x=0.,wall=True,m=None):
    """따뜻한 밥집 불빛"""
    night((.055,.036,.026),(.030,.020,.016),(.012,.009,.008),1.);C.light("AREA",(x-4,-3,8),1500*k,(1.,.76,.48),2.4,(x,0,.3));C.light("AREA",(x+7,4,5),620*k,(1.,.55,.28),2.2,(x,0,.5));C.light("AREA",(x-6,8,4),420*k,(.42,.60,1.),4.,(x,0,.5))
    if wall:
        for i,(a,b,c) in enumerate(((-7.5,17,5.2),(-3.2,24,7.2),(4.6,19,6.0),(9,25,8.4),(-13,22,8.0))): ball((a,b,c),.24,C.mat("먼등%d"%i,(1.,.34,.06),emit=.8,var=0.),seg=16)
def factory(k=1.,x=0.,m=None):
    """어두운 공장: 위에서 떨어지는 차가운 빛과 옆의 주황빛"""
    night((.030,.045,.055),(.018,.028,.036),(.008,.012,.016),1.);C.light("AREA",(x-3,-4,9),1900*k,(.82,.92,1.),2.2,(x,0,.3));C.light("AREA",(x+7,-2,4),900*k,(1.,.50,.18),2.,(x,0,.5));C.light("AREA",(x,9,6),700*k,(.35,.62,1.),4.,(x,0,.5))
    box((0,0,-3.4),(120,120,.4),m["conc"],bv=0)
    for i,(a,b,c) in enumerate(((-10,22,9),(-3,26,10),(5,23,9),(12,27,10.5))): box((a,b,c),(3.2,.4,.35),C.mat("형광등%d"%i,(.75,.90,1.),emit=4.,var=0.),bv=0)
    for a in(-13,-7,8,14): box((a,19,3),(1.0,1.0,16),m["iron"],bv=.05)
# ---- 찍는 기계 ----
def press(m,w=5.4,d=3.6):
    """(위아래로 움직이는 머리 손잡이). 찍는 자리는 z=0, 머리 밑면이 손잡이 원점"""
    box((0,0,-1.75),(w+1.6,d+1.,3.1),m["mach"],bv=.10);box((0,0,-.12),(w+.4,d+.3,.22),m["iron"],bv=.03)
    for sx in(-1,1):
        for sy in(-1,1): K.cords("기둥",[[(sx*(w/2+.15),sy*(d/2+.10),-.2),(sx*(w/2+.15),sy*(d/2+.10),9)]],.20,m["chrome"],res=4)
    box((0,0,9.2),(w+2.2,d+1.6,2.4),m["mach"],bv=.12)
    def f():
        box((0,0,.30),(w-.5,d-.5,.60),m["iron"],bv=.03);box((0,0,1.35),(w+.9,d+.9,1.5),m["mach"],bv=.08);n=12
        for i in range(n): x0=-(w+.9)/2+i*(w+.9)/n;K.mesh("줄",[(x0,-(d+.9)/2-.006,.68),(x0+(w+.9)/n*.55,-(d+.9)/2-.006,.68),(x0+(w+.9)/n*.95,-(d+.9)/2-.006,1.02),(x0+(w+.9)/n*.40,-(d+.9)/2-.006,1.02)],[(0,1,2,3)],m["yel"],smooth=False)
        K.cords("밀대",[[(0,0,2),(0,0,9)]],.55,m["chrome"],res=5)
    e,_=grp(f);return e
NS7=6;PIT=.46
def slotY(i): return (i-(NS7-1)/2)*PIT
def sheet(m,holes=False,L=6.6,W=3.05,th=.062,x0=-3.3):
    """쇠판. holes 면 젓가락 모양으로 뚫린다"""
    o=box((x0+L/2,0,0),(L,W,th),m["st2"],bv=0)
    if holes:
        for i in range(NS7):
            f=1 if i%2 else -1;a,b,p,w1,_=KD["flat"];q=[(-LEN/2,w1/2),(LEN/2,a/2),(LEN/2,-a/2),(-LEN/2,-w1/2)];c=C.prism("칼",[(f*x,f*y+slotY(i)) for x,y in q],-1,1,m["iron"]);C.cut(o,c)
    return o
def blanks(m,cap=None):
    """판에서 떨어져 나온 납작한 젓가락들"""
    O=[]
    for i in range(NS7): s=stick(m["st"],"flat",cap=cap);s["i"]=i;s["f"]=1 if i%2 else -1;O.append(s)
    return O
def blankM(i,z=0.,turn=0.,x=0.,y=0.): f=1 if i%2 else -1;return T(x,slotY(i)+y,z)@Rx(turn)@Rz(0 if f>0 else PI)@T(-LEN/2,0,0)
# ---- 망치·모루 ----
def hammer(m):
    """원점이 때리는 면. 자루는 +x"""
    def f(): box((0,0,.48),(.62,.62,.96),m["iron"],bv=.07);box((0,0,.03),(.52,.52,.06),m["chrome"],bv=.02);K.cords("자루",[[(.0,0,.55),(5.2,0,.62)]],.15,m["wood"],res=4)
    e,_=grp(f);return e
def hamM(at,a): return T(*at)@T(5.2,0,.6)@Ry(a)@T(-5.2,0,-.6)
def anvil(m):
    box((0,0,-.55),(4.6,1.5,1.1),m["iron"],bv=.08);box((0,0,-1.7),(2.2,1.1,1.6),m["iron"],bv=.12);box((0,0,-2.8),(4.,1.9,.8),m["iron"],bv=.12);K.cords("뿔",[[(-2.2,0,-.42),(-4.2,0,-.36)]],.36,m["iron"],res=4)
def coins(m,at,n):
    """n 닢까지 쌓이는 동전. set(몇 닢)"""
    O=[]
    for i in range(n): bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.40,depth=.105);o=bpy.context.object;o.data.materials.append(m["gold"]);b=o.modifiers.new("b","BEVEL");b.width=.014;b.segments=2;o.matrix_basis=T(at[0]+.03*math.sin(i*2.1),at[1]+.03*math.cos(i*1.7),at[2]+.055+i*.115);O.append(o)
    def put(k):
        for i,o in enumerate(O): o.hide_render=i>=k
    return put
def bricks(m,w=16,h=12,y=5.):
    """벽돌 벽: 눕힌 줄과 세운 줄을 번갈아(무령왕릉처럼)"""
    V_=[];F=[];rg=np.random.default_rng(2)
    def b(c,d):
        k=len(V_);x,yy,z=[q/2 for q in d];V_.extend([(c[0]+a*x,c[1]+e*yy,c[2]+g*z) for a in(-1,1) for e in(-1,1) for g in(-1,1)]);F.extend([(k+a,k+e,k+g,k+i) for a,e,g,i in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))])
    z=0.;r=0
    while z<h:
        if r%5==4: [b((x+.12,y+rg.uniform(-.03,.03),z+.62),(.26,1.,1.20)) for x in np.arange(-w/2,w/2,.30)];z+=1.26
        else: [b((x+(r%2)*.65,y+rg.uniform(-.04,.04),z+.14),(1.24,1.,.26)) for x in np.arange(-w/2,w/2,1.30)];z+=.31
        r+=1
    o=K.mesh("벽",V_,F,m["brick"],smooth=False);return o
