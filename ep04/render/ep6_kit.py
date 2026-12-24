"""가드레일 편 재료: 물결 철판, 말뚝, 빈 시험차, 쇠머리, 말려 나오는 띠, 노을 도로. 단위는 미터. 차는 +x 로 달리고 철판은 x>=0 에 있다"""
from ep5_kit import *
from ep4_scenes import sky
A_=np.array
def ss(x,a=0.,b=1.): return ease((x-a)/(b-a))
def mats6():
    m=mats();m.update(rail=C.mat("철판",(.50,.52,.55),.34,.92,var=.10,bump=.10,bscale=18),post=C.mat("말뚝",(.17,.095,.050),.8,var=.16,bump=.5,bscale=12),head=C.mat("쇠머리",(.40,.42,.45),.38,.85,var=.08),yel=C.mat("노랑",(.95,.52,.02),.5,emit=.10,var=.03),blk=C.mat("까망",(.012,.012,.014),.5),body=C.mat("차몸",(.80,.80,.78),.28,coat=.9,var=.02),org=C.mat("주황",(.90,.20,.02),.35,coat=.6,var=.02),tire=C.mat("바퀴고무",(.018,.018,.020),.75),rim=C.mat("바퀴쇠",(.42,.43,.45),.3,.9),seat=C.mat("좌석",(.10,.115,.15),.85,var=.08),asph=C.mat("아스팔트",(.052,.054,.060),.62,var=.12,bump=.25,bscale=20),line=C.mat("흰줄길",(.80,.80,.76),.6,var=.05),grass=C.mat("풀밭",(.060,.070,.024),.95,var=.30,bump=.9,bscale=3),lampw=C.mat("전조등",(1.,.90,.70),emit=5.,var=0.),lampr=C.mat("뒷등",(1.,.03,.015),emit=1.6,var=0.),inner=C.mat("차속",(.055,.058,.065),.8),hot=C.mat("끝빨강",(1.,.05,.02),.5,emit=.9,var=0.))
    m["glass"]=C.water("차창",(.62,.72,.80),.02,.02);return m
# ---- 물결 철판 ----
NS=25;S_=np.linspace(-1,1,NS)
def prof(k):
    """k 0 물결, 1 납작. (앞뒤 깊이, 높이)"""
    w=np.cos(2*PI*S_);w=np.sign(w)*np.abs(w)**.75;return -.0415*w*(1-k),S_*(.156+(.235-.156)*k)
def sweep(P,tw=0.,k=0.,up=(0,0,1.)):
    """길 P 를 따라 철판 단면을 놓는다. tw 비틀림(라디안), k 납작함"""
    P=np.asarray(P,float);n=len(P);tw=np.broadcast_to(tw,n);k=np.broadcast_to(k,n);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-12;u0=np.broadcast_to(np.asarray(up,float),(n,3));nn=np.cross(u0,t);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;u=np.cross(t,nn);c,s=np.cos(tw)[:,None],np.sin(tw)[:,None];u,nn=u*c+nn*s,nn*c-u*s;d=np.array([prof(q) for q in k]);return P[:,None]+nn[:,None]*d[:,0][...,None]+u[:,None]*d[:,1][...,None]
def beam(P,tw=0.,k=0.,m=None,th=.014):
    V_=sweep(P,tw,k);n=len(V_);I=np.arange(n*NS).reshape(n,NS);F=np.stack((I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]),-1).reshape(-1,4);o=K.mesh("철판",V_.reshape(-1,3),F,m);s=o.modifiers.new("s","SOLIDIFY");s.thickness=th;s.offset=0;return o
class Beam:
    """장마다 모양만 바뀌는 철판"""
    def __init__(s,P,m,tw=0.,k=0.,th=.014): s.o=beam(P,tw,k,m,th);s.n=len(P)
    def set(s,P,tw=0.,k=0.): s.o.data.vertices.foreach_set("co",sweep(P,tw,k).astype("f4").ravel());s.o.data.update()
def line(x0,x1,z=.60,y=0.,step=.12): n=max(3,int(abs(x1-x0)/step)+1);x=np.linspace(x0,x1,n);return np.c_[x,0*x+y,0*x+z]
def post(m,x,y=.16,h=.82,mt="post",w=.16):
    """손잡이가 땅에 있는 말뚝(부러지면 돌린다)"""
    e,_=grp(lambda:(box((0,0,h/2-.10),(w*.75,w,h+.20),m[mt],bv=.012),box((0,-.10,.60),(w*.7,.06,.30),m[mt],bv=.01)));e.matrix_basis=T(x,y,0);e["x"]=x;e["y"]=y;return e
def posts(m,X,**k): return [post(m,x,**k) for x in X]
def fell(p,a,dx=0.,side=0.): p.matrix_basis=T(p["x"]+dx,p["y"]+side,0)@Ry(a)
# ---- 시험차 ----
def arch(b):
    """차 몸 재질에 바퀴 자리(둥근 검은 곳)를 새긴다"""
    if b.name.endswith("+"): return b
    b=b.copy();b.name+="+";n=b.node_tree.nodes;l=b.node_tree.links;o=[x for x in n if x.type=="OUTPUT_MATERIAL"][0];src=o.inputs[0].links[0].from_socket;tc=n.new("ShaderNodeTexCoord");sp=n.new("ShaderNodeSeparateXYZ");l.new(tc.outputs["Object"],sp.inputs[0])
    def M(op,a,c=None):
        q=n.new("ShaderNodeMath");q.operation=op
        for k,v in enumerate((a,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[k].default_value=v
            else: l.new(v,q.inputs[k])
        return q.outputs[0]
    dz=M("SUBTRACT",sp.outputs[2],.33);d=[M("SQRT",M("ADD",M("POWER",M("ABSOLUTE",M("SUBTRACT",sp.outputs[0],wx)),2.),M("POWER",M("ABSOLUTE",dz),2.))) for wx in(-1.30,1.32)];f=M("MULTIPLY",M("LESS_THAN",M("MINIMUM",d[0],d[1]),.405),M("GREATER_THAN",M("ABSOLUTE",sp.outputs[1]),.45));k=n.new("ShaderNodeBsdfDiffuse");k.inputs[0].default_value=(.006,.006,.007,1);x=n.new("ShaderNodeMixShader");l.new(f,x.inputs[0]);l.new(src,x.inputs[1]);l.new(k.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return b
LX=[-2.08,-2.02,-1.80,-1.35,-.6,.2,.9,1.35,1.75,1.98,2.08]
def _st(x): 
    top=np.interp(x,[-2.08,-2.0,-1.75,-1.45,.95,1.4,1.85,2.03,2.08],[.70,.86,.93,.945,.93,.87,.78,.68,.56]);bot=np.interp(x,[-2.08,-1.9,1.85,2.08],[.40,.24,.22,.36]);w=np.interp(x,[-2.08,-1.95,-1.5,.9,1.6,1.95,2.08],[.70,.80,.86,.86,.84,.76,.62]);return top,bot,w
def shell(m,half=False,small=1.):
    """차 몸통. 지붕 아래는 뚫려 있어 빈 좌석이 보인다"""
    X=np.unique(np.r_[np.linspace(-2.08,-1.9,6),np.linspace(-1.9,1.8,52),np.linspace(1.8,2.08,9)]);N=56;a=np.linspace(0,2*PI,N+1)[:-1];p=4.6;V_=[];F=[]
    for x in X:
        t,b,w=_st(x);c,s=np.cos(a),np.sin(a);y=w*np.sign(c)*np.abs(c)**(2/p);z=(t+b)/2+(t-b)/2*np.sign(s)*np.abs(s)**(2/p);y=y*(1-.07*np.clip((z-.62)/.35,0,1));V_.append(np.c_[0*y+x,y,z])
    V_=np.array(V_)
    for i in range(len(X)-1):
        for j in range(N):
            q=(V_[i,j]+V_[i+1,(j+1)%N])/2;ab=(a[j]+PI/N)
            if -1.32<q[0]<.72 and math.sin(ab)>.55 and abs(q[1])<.75: continue
            if half and q[1]<-.001: continue
            F.append((i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N))
    n=len(X)*N;V2=V_.reshape(-1,3)
    E=[];[E.append((r*N+j,r*N+(j+1)%N,r*N+(-j-2)%N,r*N+(-j-1)%N)) for r in(0,len(X)-1) for j in range(N//2-1) if not half or V_[r,j,1]>0]
    o=K.mesh("차체",V2,F+([] if half else E),m["shell"]);s=o.modifiers.new("s","SOLIDIFY");s.thickness=.022;s.offset=-1;return o
RF=[(-1.52,.93,.70),(-1.12,1.36,.585),(-.95,1.41,.57),(.10,1.40,.565),(.28,1.355,.575),(.98,.92,.70)]   # 지붕 옆선: x, z, 반폭
def cabin(m,half=False):
    P=A_(RF);sd=(1,) if half else (-1,1)
    for y in sd:
        L=[(x,y*w,z) for x,z,w in RF];K.cords("기둥",[L],.030,m["body"],res=3);K.cords("기둥",[[(-.42,y*.57,1.405),(-.40,y*.71,.92)]],.030,m["body"],res=2)
        g=[(-1.40,.945),(-1.08,1.335),(.08,1.375),(.24,1.33),(.86,.935)];W_=lambda z:lerp(.70,.575,clamp((z-.93)/.45));K.mesh("옆창",[(x,y*(W_(z)-.004),z) for x,z in g],[(0,1,2),(0,2,3),(0,3,4)],m["glass"],smooth=False)
    a,b=(0.,1) if half else (-1,1);n=9;V_=[];Y=np.linspace(a,b,n)
    for x,z,w in RF[1:5]: V_+=[(x,w*q,z+.022*(1-q*q)) for q in Y]
    I=np.arange(4*n).reshape(4,n);o=K.mesh("지붕",V_,np.stack((I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]),-1).reshape(-1,4),m["org"]);s=o.modifiers.new("s","SOLIDIFY");s.thickness=.035
    for p,q in(() if half else ((RF[4],RF[5]),(RF[1],RF[0]))): K.mesh("유리",[(p[0],a*p[2],p[1]),(p[0],b*p[2],p[1]),(q[0],b*q[2],q[1]),(q[0],a*q[2],q[1])],[(0,1,2,3)],m["glass"],smooth=False)
    for y in((.34,) if half else (-.34,.34)):
        for x,h in((-.18,1.),(-.98,.92)): box((x+.02,y,.50),(.52,.48,.16),m["seat"],bv=.05);box((x-.27,y,.82*h),(.15,.48,.62*h),m["seat"],(0,-.20,0),.05);box((x-.36,y,1.20*h),(.10,.26,.18),m["seat"],(0,-.20,0),.04)
    box((.72,.33 if half else 0,.86),(.30,.62 if half else 1.34,.20),m["inner"],bv=.05);yw=.36;K.cords("핸들",[[(.44+.05*math.sin(t),yw+.18*math.cos(t),.94+.17*math.sin(t)) for t in np.linspace(0,2*PI,26)]],.016,m["inner"],res=2)
    if half: box((-.2,.40,.30),(3.2,.78,.05),m["inner"],bv=0);box((1.42,.30,.56),(.62,.50,.36),m["rim"],bv=.05)
    else: box((-.2,0,.30),(3.2,1.5,.05),m["inner"],bv=0)
def target(m,x,y,z,r=.13,ax="y",s=1):
    """충돌 시험 표지: 네 조각 동그라미"""
    for k in range(4):
        V_=[(0,0)]+[(r*math.cos(t),r*math.sin(t)) for t in np.linspace(k*PI/2,(k+1)*PI/2,9)];Q=[(x+a*(1 if ax=="y" else 0),y+(a if ax!="y" else 0),z+b) if ax=="y" else (x+a,y+b,z) for a,b in V_];K.mesh("표지",Q,[(0,i,i+1) for i in range(1,9)],m["yel" if k%2 else "blk"],smooth=False)
def tcar(m,half=False,test=True,col=None,lights=True):
    """빈 시험차(앞이 +x). 손잡이, 앞 찌그러짐 함수를 돌려준다"""
    if col: m=dict(m,body=col[0],org=col[1])
    m=dict(m,shell=arch(m["body"]))
    wh=[]
    def f():
        shell(m,half);cabin(m,half);sd=(1,) if half else (-1,1)
        for y in sd:
            for x in(-1.30,1.32):
                def w():
                    for r,d,mt,yy in((.325,.21,"tire",0),(.205,.225,"rim",0),(.07,.24,"blk",0)): bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=r,depth=d);o=bpy.context.object;o.data.materials.append(m[mt]);o.matrix_basis=Matrix.Rotation(PI/2,4,"X")
                    for k in range(5): box((.13*math.cos(k*2*PI/5),y*.115,.13*math.sin(k*2*PI/5)),(.06,.012,.06),m["blk"],(0,-k*2*PI/5,0),.01)
                e,_=grp(w);e.matrix_basis=T(x,y*.775,.33);wh.append((e,x,y*.775))
            box((2.00,y*.56,.62),(.10,.26,.12),m["lampw"] if lights else m["rim"],(0,-.25,-y*.25),.03);box((-2.05,y*.60,.74),(.06,.24,.11),m["lampr"],bv=.02);box((.70,y*.86,.98),(.13,.16,.11),m["org"],bv=.03)
        box((2.06,.30 if half else 0,.40),(.10,.58 if half else 1.30,.16),m["blk"],bv=.04)
        box((2.045,.20 if half else 0,.63),(.05,.36 if half else .74,.10),m["blk"],bv=.02)
        if test:
            for y in(sd if not half else ()): target(m,-.42,y*.868,.62,.15);target(m,.95,y*.868,.66,.10);target(m,-1.62 if 0 else -1.02,y*.868,.62,.0001) if 0 else None;box((.25,y*.868,.42),(1.5,.008,.05),m["org"],bv=0)
            if not half: box((1.35,0,.872),(.55,.20,.012),m["org"],(0,.12,0),0)
    e,_=grp(f);ms=[]
    for o in e.children_recursive:
        if o.type=="MESH" and o.parent==e: v=np.empty(len(o.data.vertices)*3,"f4");o.data.vertices.foreach_get("co",v);M=np.array(o.matrix_basis);ms.append((o,v.reshape(-1,3)@M[:3,:3].T+M[:3,3],np.linalg.inv(M)))
    rg=np.random.default_rng(4);ph=rg.uniform(0,6,6)
    def crush(d,yc=0.,wd=9.):
        """앞을 d 만큼 접는다. wd 가 작으면 가운데만"""
        for o,v,Mi in ms:
            if v[:,0].max()<2.1-3.2*d-.05 and d>0: continue
            w=np.clip((v[:,0]-(2.1-3.0*max(d,.01)))/(3.0*max(d,.01)),0,1)**1.5*np.exp(-((v[:,1]-yc)/wd)**2);q=v.copy();q[:,0]-=d*w;a=min(d,.5)*.20*w;q[:,2]+=a*np.sin(v[:,0]*17+ph[0]+v[:,1]*5)+a*.5*np.sin(v[:,1]*14+ph[1]);q[:,1]+=a*.6*np.sin(v[:,0]*13+v[:,2]*9+ph[2]);q=q@Mi[:3,:3].T+Mi[:3,3];o.data.vertices.foreach_set("co",q.astype("f4").ravel());o.data.update()
    def roll(x):
        for w,a,b in wh: w.matrix_basis=T(a,b,.33)@Ry(x/.33)
    return e,crush,roll
def headlamps(e,k=1.,rng=None):
    for y in(-.56,.56): d=bpy.data.lights.new("전조등","SPOT");d.energy=1100*k;d.color=(1.,.90,.72);d.spot_size=.85;d.spot_blend=.7;d.shadow_soft_size=.05;o=bpy.data.objects.new("전조등",d);bpy.context.collection.objects.link(o);o.parent=e;o.matrix_parent_inverse=Matrix();o.matrix_basis=T(2.16,y,.62)@Matrix.Rotation(-PI/2+.05,4,"Y")
# ---- 쇠머리 ----
def clip(P,a,b,c):
    """a*x+b*y<=c 쪽만 남긴다"""
    R=[]
    for i in range(len(P)):
        p,q=P[i],P[(i+1)%len(P)];dp,dq=a*p[0]+b*p[1]-c,a*q[0]+b*q[1]-c
        if dp<=0: R.append(p)
        if dp*dq<0: t=dp/(dp-dq);R.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return R
def chev(m,w,h,x,n=5):
    """노랑·까망 빗금판(-x 를 본다)"""
    st=(w+h)/n
    for k in range(n*2):
        P=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];o=-(w+h)/2;P=clip(P,1,1,o+(k+1)*st/2);P=clip(P,-1,-1,-(o+k*st/2)) if P else P
        if len(P)>2: K.mesh("빗금",[(x,a,b+.60) for a,b in P],[(0,i+1,i) for i in range(1,len(P)-1)],m["yel" if k%2==0 else "blk"],smooth=False)
HX=.62         # 머리 앞판에서 좁은 틈까지
def rhead(m,open_=False,zc=.60):
    """앞판 x=0, 뒤로 철판을 무는 통로. open_ 이면 위 뚜껑을 떼어 속을 보인다"""
    def f():
        h=m["head"];box((.02,0,zc),(.05,.56,.80),h,bv=.012);chev(m,.52,.76,-.009)
        box((.30,.20,zc-.27),(.56,.05,.06),h,bv=.01);box((.30,.20,zc+.27),(.56,.05,.06),h,bv=.01);box((.30,.23,zc),(.60,.04,.54),h,bv=.01)
        # 위아래 판
        pl=[(.03,-.20),(.55,-.26),(HX+.10,-.10),(HX+.46,-.10),(HX+.46,.12),(HX+.1,.12),(.55,.24),(.03,.24)]
        for z in((-.29,) if open_ else (-.29,.27)): C.prism("판",pl,zc+z,zc+z+.022,h,bev=.004)
        # 좁은 틈: 양쪽 턱
        for s in(-1,1): o=C.prism("턱",[(HX-.10,s*.022),(HX+.10,s*.022),(HX+.46,s*.095),(HX+.46,s*.12),(HX-.10,s*.12)][::s],zc-.265,zc+.265,h,bev=.006)
        # 뒤 안내 홈
        for z in(-.21,.21): 
            if open_ and z>0: continue
            box((HX+1.0,0,zc+z),(1.15,.15,.018),h,bv=.004);[box((HX+1.0,s*.07,zc+z*.86),(1.15,.014,.075),h,bv=.004) for s in(-1,1)]
        C.surf("휨판",lambda u,v:(.30+.30*math.cos(-PI*.02-u*PI*.0)-.0,0,0),2,2,h) if 0 else None
    e,_=grp(f);return e
def curl(h,s,L_=16.,z=.60,x1=None,n0=130):
    """머리가 h 에 있고 s 만큼 먹었을 때 철판의 길. 돌려주는 것: P, 납작함. 띠는 -y 로 나와 안으로 말린다"""
    x1=x1 if x1 is not None else L_;xt=h+HX;D=.007;n1=int(24.5/D);a=np.arange(0,n1)*D
    a0=min(s+.02,24.);na=170;q=np.linspace(0,1,na)*max(a0,.03)           # 틈에서 나온 띠
    ds=q[1]-q[0];r0=.20;t1=r0*PI*.54;G_=[]
    S2=np.linspace(0,24.2,2600);dS=S2[1];th=np.where(S2<t1,S2/r0,0);R=np.maximum(.66-.045*(S2-t1-.95),.20);kap=np.where(S2<t1,1/r0,np.where(S2<t1+.95,0,1/R));ang=np.r_[0,np.cumsum((kap[1:]+kap[:-1])/2*dS)]
    # 처음 방향 -x, 왼쪽(-y)으로 휜 뒤 반대로 돌며 말린다
    dx=-np.cos(ang);dy=-np.sin(ang);X=np.r_[0,np.cumsum((dx[1:]+dx[:-1])/2*dS)];Y=np.r_[0,np.cumsum((dy[1:]+dy[:-1])/2*dS)]
    px=np.interp(q,S2,X)+xt-.10;py=np.interp(q,S2,Y);B_=np.c_[px,py,z-.012*q][::-1]
    g=np.r_[np.linspace(xt-.09,xt+.55,40),np.linspace(xt+.6,max(x1,xt+.9),n0)];Q=np.c_[g,0*g,0*g+z];P=np.r_[B_,Q];k=np.r_[np.ones(na),1-ss1((g-xt-.08)/.42)];return P,k
def ss1(x): x=np.clip(x,0,1);return x*x*(3-2*x)
def debris(m,n=60,seed=3,sp=6.,mt=None):
    """부딪힌 순간 튀는 조각. set(초)"""
    rg=np.random.default_rng(seed);O=[];mt=mt or [m["body"],m["glass"],m["rail"],m["org"]]
    for i in range(n): r=rg.uniform(.012,.05);o=box((0,0,-9),(r*2,r*1.3,r*.5),mt[i%len(mt)],bv=0);O.append((o,V((-rg.uniform(-.1,1.)*sp*.7,rg.normal(0,.38)*sp,rg.uniform(.1,.85)*sp)),rg.uniform(-9,9,3)))
    def put(t,at):
        for o,v,w in O:
            o.hide_render=t<=0
            if t>0: q=t;z=at[2]+v.z*q-4.9*q*q;hit=z<.02;x=at[0]+v.x*min(q,.9)*(1-.25*min(q,.9));o.matrix_basis=T(x,at[1]+v.y*min(q,.9)*.8,max(z,.02))@Euler(tuple(w*min(q,.9))).to_matrix().to_4x4()
    return put
def sparks6(m,n=60,seed=1,mt=None):
    rg=np.random.default_rng(seed);mt=mt or C.mat("불꽃",(1.,.45,.09),emit=14.,var=0.);E_=[]
    for k in range(4):
        def f():
            X=[]
            for _ in range(n): v=V((-rg.uniform(.0,1.6),rg.normal(-.2,.6),rg.uniform(-.25,.9)));q=v*rg.uniform(.1,.8);X.append([q,q+v*.13+V((0,0,-.02))])
            K.cords("불꽃",X,.0065,mt,res=0)
        E_.append(grp(f)[0])
    def put(on,at,q,s=1.):
        for k,e in enumerate(E_): show(e,on and int(q*24)%4==k);e.matrix_basis=T(*at)@Matrix.Scale(s,4)
    return put
# ---- 도로 ----
def flat(m,V2,z,mt): return K.mesh("바닥",[(x,y,z) for x,y in V2],[(0,1,2,3)],mt,smooth=False)
def road6(m,old=False,trees=True,rail_y=0.,seed=4):
    """곧은 도로. 철판(y=0)은 길가, 차는 y=0 쪽으로 벗어나 온다"""
    flat(m,[(-300,-300),(300,-300),(300,300),(-300,300)],-.03,m["grass"]);flat(m,[(-200,-9.6),(200,-9.6),(200,.85),(-200,.85)],-.012,m["asph"]);flat(m,[(-200,-.95),(200,-.95),(200,-.80),(-200,-.80)],-.006,m["line"]);[flat(m,[(x,-4.75),(x+3.,-4.75),(x+3.,-4.60),(x,-4.60)],-.006,m["line"]) for x in np.arange(-90,120,8)];flat(m,[(-200,-8.7),(200,-8.7),(200,-8.55),(-200,-8.55)],-.006,m["line"])
    rg=np.random.default_rng(seed);V_=[];F=[]
    for r,(y,h) in enumerate(((95,8),(140,17))):
        x=np.linspace(-220,220,90);z=h*(.45+.35*np.sin(x*.021+r*2)+.2*np.sin(x*.057+r)+.08*np.sin(x*.19));b=len(V_);V_+=[(a,y,-1) for a in x]+[(a,y,q) for a,q in zip(x,z)];F+=[(b+i,b+i+1,b+91+i,b+90+i) for i in range(89)]
    K.mesh("산",V_,F,C.mat("먼산",(.035,.040,.055),1.,var=.05),smooth=False)
    if trees:
        lf=[C.mat("나무잎%d"%i,c,.9,var=.3,bump=.8,bscale=4) for i,c in enumerate(((.030,.050,.018),(.060,.062,.016),(.085,.045,.014)))];tk=[]
        for i in range(46):
            x=rg.uniform(-60,70);y=rg.uniform(9,40);h=rg.uniform(2.2,4.6);tk.append([(x,y,0),(x,y,h)])
            for j in range(3): ball((x+rg.normal(0,.7),y+rg.normal(0,.5),h+rg.uniform(-.4,1.1)),rg.uniform(.9,1.6),lf[i%3],(1,1,rg.uniform(.8,1.2)),12)
        K.cords("줄기",tk,.12,m["post"],res=1)
def dusk(k=1.,az=(-7,5,2.6),seed=2.):
    """낮은 해가 옆뒤에서 드는 노을. 앞은 부드러운 하늘빛"""
    sky(sun=az,p=5.2*k,seed=seed,top=(.045,.115,.30),low=(.95,.46,.22),fill=.85*k,cloud=.42,warm=(1.,.66,.38))
def fillL(x=0.,k=1.): C.light("AREA",(x-3,-9,6),900*k,(.70,.82,1.),6.,(x,0,.6));C.light("AREA",(x+4,-7,2.4),260*k,(1.,.74,.46),3.,(x,0,.6))
def testlab():
    """밤 시험장: 검푸른 방"""
    night((.030,.042,.066),(.016,.024,.042),(.006,.010,.020),1.);f=C.mat("시험장바닥",(.040,.046,.056),.26,var=.10,bump=.15,bscale=8);box((0,0,-.06),(400,400,.1),f,bv=0)
def key(x=0.,k=1.): C.light("AREA",(x-5,-8,7),1300*k,(1.,.84,.64),3.,(x,0,.5));C.light("AREA",(x+7,-5,5),620*k,(.40,.64,1.),4.,(x,0,.5));C.light("AREA",(x,7,6),700*k,(.45,.66,1.),4.,(x,0,.5))
def scam(loc,look,lens=40.,roll=0.,sh=.06): cam(loc,look,lens,roll,sh)
