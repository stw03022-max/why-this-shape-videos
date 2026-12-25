"""롤러코스터 편 재료: 고리 길, 쇠길, 차, 손님, 밤 놀이공원. 장면은 한 번만 짓고 차와 카메라만 움직인다. 단위는 미터"""
import sys,os,math,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import bpy,clean3d as C,burst_tank as B,ep4_kit as K
from mathutils import Vector as V,Matrix,Euler
from ep4_scenes import start,haze
PI=math.pi;sm=B.sm;G=9.81;GZ=-.75
FONT=next((p for p in("/usr/share/fonts/truetype/nanum/NanumSquareB.ttf",H_+"/NanumSquareB.ttf") if os.path.exists(p)),None)
clamp=lambda x,a=0.,b=1.:max(a,min(b,x));lerp=lambda a,b,u:a+(b-a)*u
def ease(u): u=clamp(u);return u*u*(3-2*u)
def T(*p): return Matrix.Translation(p)
def Ry(a): return Matrix.Rotation(a,4,"Y")
def Rz(a): return Matrix.Rotation(a,4,"Z")
# ---- 묶음 ----
def grp(fn,*a,**k):
    """fn 이 만든 물체를 한 손잡이에 매단다"""
    old=set(bpy.data.objects);r=fn(*a,**k);e=bpy.data.objects.new("손잡이",None);bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects)-old-{e}:
        if o.parent is None: M=o.matrix_basis.copy();o.parent=e;o.matrix_parent_inverse=Matrix();o.matrix_basis=M
    return (e,r)
def drop(e):
    for o in list(e.children_recursive)+[e]:
        d=o.data;bpy.data.objects.remove(o)
        if d is not None and d.users==0: (bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.curves if isinstance(d,bpy.types.Curve) else bpy.data.lights).remove(d)
def show(e,on):
    for o in list(e.children_recursive)+[e]: o.hide_render=not on
def box(c,d,m,rot=(0,0,0),bv=.01):
    x,y,z=[q/2 for q in d];P=[(a*x,b*y,c_*z) for a in(-1,1) for b in(-1,1) for c_ in(-1,1)];o=K.mesh("상자",P,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False)
    if bv: b=o.modifiers.new("b","BEVEL");b.width=bv;b.segments=2
    o.matrix_basis=T(*c)@Euler(rot).to_matrix().to_4x4();return o
def ball(c,r,m,s=(1,1,1),seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r);o=bpy.context.object;o.data.materials.append(m);o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons));o.matrix_basis=T(*c)@Matrix.Diagonal((*s,1));return o
def bl(q,m,k=.05,v=.022):
    f=lambda x:tuple(round(float(z),3) for z in x) if hasattr(x,"__len__") else x
    a,F=K.blob(tuple(tuple(f(y) for y in x) for x in q),k,v);return K.mesh("살",a,F[:,::-1],m)
def text(t,size,m,align="CENTER",ex=.02):
    c=bpy.data.curves.new("숫자","FONT");c.body=t;c.size=size;c.align_x=align;c.align_y="CENTER";c.extrude=ex;c.font=bpy.data.fonts.load(FONT,check_existing=True) if FONT else c.font;o=bpy.data.objects.new("숫자",c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def cam(loc,look,lens=40.,roll=0.,sh=.05):
    """sh: 화면을 아래로 내려 위쪽 자막 자리를 비운다"""
    C.cam(loc,look,lens,roll=roll);bpy.context.scene.camera.data.shift_y=sh
def sign3(t,size,mt,at,ex=.05):
    """공간에 선 큰 글씨(카메라 쪽 -y 를 본다)"""
    o=text(t,size,mt,ex=ex);o.matrix_basis=T(*at)@Matrix.Rotation(PI/2,4,"X");o.visible_shadow=False;return o
def hud(t,x,y,size,m,z=-9.):
    """카메라에 붙은 큰 글씨(화면 자리 고정)"""
    o=text(t,size,m,ex=.0);s=bpy.context.scene.camera;o.parent=s;o.matrix_parent_inverse=Matrix();o.matrix_basis=T(x,y,z);o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;return o
# ---- 재료 ----
def mats():
    m=dict(steel=C.mat("쇠길",(.36,.045,.03),.32,.5,coat=.4,var=.05),wood=C.mat("나무",(.20,.105,.050),.7,var=.14,bump=.4,bscale=14),car=C.mat("차",(.02,.13,.20),.46,coat=.15),gold=C.mat("금테",(.85,.55,.18),.3,.9),dark=C.mat("검정",(.02,.02,.022),.5),bulb=C.mat("전구",(1.,.58,.20),emit=15.,var=0.),leather=C.mat("가죽",(.20,.05,.02),.5),skin=C.mat("살색",(.62,.38,.26),.6),hair=C.mat("머리칼",(.035,.018,.010),.6),eye=C.mat("눈",(.008,.006,.006),.15),
     white=C.mat("흰쇠",(.70,.71,.73),.35,.3,coat=.3,var=.04),red=C.mat("빨강차",(.55,.02,.02),.25,coat=.8),chrome=C.mat("은테",(.7,.7,.72),.18,1.),ground=C.mat("바닥",(.075,.060,.052),.28,var=.12,bump=.25,bscale=5))
    m["cl"]=[C.mat("옷%d"%i,c,.85) for i,c in enumerate(((.10,.09,.085),(.32,.26,.19),(.055,.075,.12),(.24,.07,.05),(.42,.38,.30),(.08,.12,.09)))]
    m["shirt"]=C.mat("셔츠",(.62,.60,.54),.8);m["tie"]=[C.mat("넥타이%d"%i,c,.6) for i,c in enumerate(((.35,.04,.03),(.03,.05,.12),(.03,.10,.06)))];m["hat"]=[C.mat("모자%d"%i,c,.8) for i,c in enumerate(((.035,.030,.028),(.30,.20,.10),(.12,.12,.13)))];m["warn"]=C.mat("빨간빛",(1.,.030,.012),emit=.95,var=0.);m["amber"]=C.mat("호박빛",(1.,.36,.03),emit=1.05,var=0.);m["cyan"]=C.mat("파란빛",(.03,.45,1.),emit=1.05,var=0.);m["snow"]=C.mat("흰빛",(1.,.93,.82),emit=1.2,var=0.);return m
# ---- 길 ----
class Track:
    """점들을 잇는 길. at(거리) -> 자리, 앞, 옆, 위(고리 안쪽)"""
    def __init__(s,P,i0,i1):
        s.P=np.asarray(P,float);s.d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))];s.i0,s.i1=i0,i1;t=np.gradient(s.P,axis=0);s.t=t/np.linalg.norm(t,axis=1)[:,None];b=np.array((0,1.,0));u=np.cross(s.t,b);s.u=u/np.linalg.norm(u,axis=1)[:,None]*1.;s.b=np.cross(s.u,s.t)
        a=np.unwrap(np.arctan2(s.t[:,2],s.t[:,0]));k=np.gradient(a)/np.maximum(np.gradient(s.d),1e-9);q=np.ones(5)/5;s.k=np.convolve(np.pad(k,2,mode="edge"),q,"valid");s.top=int(np.argmax(s.P[i0:i1,2]))+i0;s.D0,s.D1,s.DT,s.L=s.d[i0],s.d[i1-1],s.d[s.top],s.d[-1]
    def ip(s,A,x): return np.array([np.interp(x,s.d,A[:,j]) for j in range(3)])
    def M(s,x,up=0.):
        p,t,u=s.ip(s.P,x),s.ip(s.t,x),s.ip(s.u,x);t/=np.linalg.norm(t);b=np.cross(u,t);b/=np.linalg.norm(b);u=np.cross(t,b);p=p+u*up;return Matrix(((t[0],b[0],u[0],p[0]),(t[1],b[1],u[1],p[1]),(t[2],b[2],u[2],p[2]),(0,0,0,1)))
    def ride(s,vtop=None):
        """꼭대기를 vtop 으로 넘는 차의 시각표: (시각, 거리). 마찰 없음"""
        vt=vtop or math.sqrt(G/abs(s.k[s.top]));x=np.linspace(0,s.L,6000);z=np.interp(x,s.d,s.P[:,2]);v=np.sqrt(np.maximum(vt*vt+2*G*(s.P[s.top,2]-z),.05));t=np.r_[0,np.cumsum(np.diff(x)/((v[1:]+v[:-1])/2))];t0=np.interp(s.D0,x,t);return t-t0,x,v
    def g(s,x,vtop=None):
        """그 자리에서 몸을 누르는 힘(몸무게의 몇 배)"""
        vt2=vtop*vtop if vtop else G/abs(s.k[s.top]);z=np.interp(x,s.d,s.P[:,2]);k=np.interp(x,s.d,s.k);tx=np.interp(x,s.d,s.t[:,0]);return (vt2+2*G*(s.P[s.top,2]-z))*k/G+tx
def path(w=1.,H=9.,y=.75,run=20.,hill=0.,n=420,p=1.9,exit=None):
    """w 1 물방울, 0 동그라미, 사이는 섞은 모양. hill>0 이면 왼쪽이 언덕"""
    s=np.linspace(0,1,n);k=np.minimum(s,1-s)**p+.006;k/=k.mean();k=k*w+(1-w)*np.ones(n);th=np.r_[0,np.cumsum((k[1:]+k[:-1])/2)];th=th/th[-1]*2*PI;x=np.r_[0,np.cumsum(np.cos((th[1:]+th[:-1])/2))];z=np.r_[0,np.cumsum(np.sin((th[1:]+th[:-1])/2))];q=H/z.max();x*=q;z*=q;x-=x[n//2];Y=y*np.sin(np.linspace(-PI/2,PI/2,n));m=int(run/.12);L=np.linspace(-run,0,m)[:-1];hz=0*L
    if hill: f=np.clip((-L-2.5)/(run-6.5),0,1);hz=hill*(f*f*(3-2*f))
    R=-L[::-1] if exit is None else np.linspace(0,exit,int(exit/.12))[1:];P=np.r_[np.c_[x[0]+L,0*L-y,hz],np.c_[x,Y,z],np.c_[x[-1]+R,0*R+y,0*R]];return Track(P,m-1,m-1+n)
def rails(tk,m,bulb=True,st="steel",sc=1.,step=.42,spine=True,a=0,b=None,res=2):
    b=b or len(tk.P);P,t,u,s=tk.P[a:b],tk.t[a:b],tk.u[a:b],tk.b[a:b];M=m[st]
    for q in(-.42,.42): K.cords("레일",[P+s*q*sc],.052*sc,M,res=res)
    if spine: K.cords("등뼈",[P-u*.42*sc],.075*sc,M,res=res)
    d=tk.d[a:b];S=[int(np.searchsorted(d,x)) for x in np.arange(d[0]+.1,d[-1]-.05,step*sc)];K.cords("가로대",[[P[k]-s[k]*.42*sc,P[k]+s[k]*.42*sc] for k in S],.033*sc,M,res=1)
    if spine: K.cords("빗대",[[P[k]+s[k]*q*sc,P[k]-u[k]*.42*sc] for k in S for q in(-.42,.42)],.024*sc,M,res=1)
    if bulb: return bulbs(m,[P[k]-u[k]*.54*sc-s[k]*.30*sc for k in S],.060*sc,"bulb" if bulb is True else bulb)
def bulbs(m,Q,r=.06,mt="bulb"):
    """전구들을 한 물체로(빠르게)"""
    N,R_=(14,5);a=np.arange(N)*2*PI/N;U=[(0,0,1)]+[(math.sin(f)*math.cos(q),math.sin(f)*math.sin(q),math.cos(f)) for f in PI*np.arange(1,R_+1)/(R_+1) for q in a]+[(0,0,-1)];F=[];e=N*R_+1
    for i in range(N):
        j=(i+1)%N;F+=[(0,1+i,1+j),(e,1+N*(R_-1)+j,1+N*(R_-1)+i)]+[t for h in range(0,N*(R_-1),N) for t in((1+h+i,1+N+h+i,1+N+h+j),(1+h+i,1+N+h+j,1+h+j))]
    U=np.array(U)*r;F=np.array(F);Q=np.array([tuple(q) for q in Q]);return K.mesh("전구",(Q[:,None]+U[None]).reshape(-1,3),(F[None]+np.arange(len(Q))[:,None,None]*(e+1)).reshape(-1,3),m[mt] if isinstance(mt,str) else mt)
def timber(m,hx,zt,front=False,y=1.75):
    """고리를 붙드는 나무 받침"""
    w=m["wood"]
    for yy in((-y,y) if front else (y,)):
        for x in(-hx,hx): box((x,yy,zt/2+GZ/2+.2),(.20,.20,zt-GZ+.6),w)
        for z in np.arange(1.6,zt+.9,1.7): box((0,yy,z),(2*hx,.10,.16),w)
        K.cords("엇대",[[(-hx,yy+.1,k*2.6),(hx,yy+.1,k*2.6+2.6)] for k in range(int(zt/2.6))]+[[(hx,yy+.1,k*2.6),(-hx,yy+.1,k*2.6+2.6)] for k in range(int(zt/2.6))],.05,w,res=1)
def legs(tk,m,a,b,step=1.6,mt="wood",sc=1.):
    """길 아래 다리. 높으면 X자로 엮는다"""
    x=a;X=[]
    while x<b:
        p=tk.ip(tk.P,x)
        for q in(-.5,.5): X.append([(p[0],p[1]+q*(1 if p[2]<2 else 1.0),GZ),(p[0],p[1]+q,p[2]-.12)])
        if p[2]>1.2:
            for z in np.arange(GZ+.3,p[2]-.6,1.9): X+=[[(p[0],p[1]-.5,z),(p[0],p[1]+.5,min(z+1.5,p[2]-.2))]]
            pn=tk.ip(tk.P,min(x+step,b))
            for z in np.arange(GZ+.3,min(p[2],pn[2])-.6,1.9): X+=[[(p[0],p[1]-.5,z),(pn[0],pn[1]-.5,z+1.4)]]
        x+=step
    K.cords("다리",X,.065*sc,m[mt],res=0)
# ---- 손님과 차 ----
def head(m,i=0,hat=True):
    """원점이 목 아래. 앞이 +x"""
    sk=m["skin"];bl((((.0,0,.10),(.006,0,.185),.094,.110),),sk,.02,.018);bl((((-.024,0,.165),(-.018,0,.215),.108,.104),),m["hair"],.02,.018);ball((.110,0,.130),.018,sk,(1.,.8,1.),12);bl((((0,0,-.05),(0,0,.07),.058,.054),),sk,.02,.02)
    for y in(-.040,.040): ball((.094,y,.165),.0135,m["eye"],(.7,1,1.25),12);ball((-.005,y*2.6,.135),.024,sk,(1,.5,1.3),12);ball((.098,y,.192),.020,m["hair"],(.5,1,.22),10)
    bl((((.098,-.018,.088),(.098,.018,.088),.007,.006),),C.mat("입",(.25,.07,.05),.6),.01,.006)
    if hat:
        h=m["hat"][i%len(m["hat"])];ball((-.005,0,.222),.178,h,(1.,.92,.10),28);bl((((-.012,0,.235),(-.004,0,.298),.098,.095),),h,.02,.018);ball((-.005,0,.243),.1095,m["dark"],(1.,.97,.20),24)
def rider(m,i=0,arms="hold",hat=True,s=1.):
    """앉은 사람. 허리와 목이 따로 굽는다. (허리 손잡이, 목 손잡이)"""
    cl=m["cl"][i%6];sk=m["skin"]
    def body():
        A=((.24,.215,.24),(.47,.13,.28)) if arms=="hold" else ((.06,.30,.68),(.10,.27,.95))
        q=[((0,0,.05),(0,0,.14),.145,.15),((0,0,.16),(0,0,.40),.145,.165)]
        for y in(-1,1): e=(A[0][0],A[0][1]*y,A[0][2]);h=(A[1][0],A[1][1]*y,A[1][2]);q+=[((0,.18*y,.42),e,.062,.050),(e,h,.050,.040)];ball(h,.047,sk,seg=12)
        bl(q,cl,.05,.024);n,_=grp(head,m,i,hat);n.matrix_basis=T(0,0,.55);return n
    h,n=grp(body);return h,n
def bend(r,a,b):
    """허리 a, 목 b 라디안 앞으로"""
    r[0].matrix_basis=r[2]@Ry(a);r[1].matrix_basis=T(0,0,.55)@Ry(b)
def cart(m,n=2,style=0,arms="hold",hat=True,seed=0):
    """앞뒤로 앉는 1895년 차(style 0) / 나란히 앉는 요즘 열차 칸(style 1)"""
    c=m["car"] if style==0 else m["red"];g=m["gold"] if style==0 else m["chrome"];R=[]
    w=.34 if style==0 else .56;pf=[(-.95,.02),(1.0,.02),(1.22,.22),(1.20,.46),(.98,.54),(.78,.36),(-.70,.36),(-.86,.82),(-1.0,.82),(-1.04,.10)] if style==0 else [(-.92,.02),(.86,.02),(1.02,.16),(1.0,.40),(.80,.50),(.55,.34),(-.45,.34),(-.62,.92),(-.86,.92),(-.98,.12)]
    for y in(-w,w): o=C.prism("옆판",pf,0,.04,c,bev=.012);o.matrix_basis=T(0,y+.02,0)@Matrix.Rotation(PI/2,4,"X");K.cords("금줄",[[(a,y+(-.032 if y<0 else .032),b) for a,b in pf+[pf[0]]]],.014,g,res=1)
    x0,x1=pf[0][0],pf[1][0];box(((x0+x1)/2,0,.05),(x1-x0,2*w,.05),c);box((pf[2][0]-.05,0,.32),(.06,2*w,.34),c,(0,.1,0));box((.88 if style==0 else .70,0,.46),(.34,2*w,.05),c,(0,.45,0))
    for x in(-.62,.62):
        for y in(-.44,.44): bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.13,depth=.06);o=bpy.context.object;o.data.materials.append(g);o.matrix_basis=T(x,y,-.05)@Matrix.Rotation(PI/2,4,"X")
    if style==0: S=[(-.55,0),(.18,0)]
    else: S=[(-.34,-.26),(-.34,.26)]
    for j,(x,y) in enumerate(S):
        yw=.60 if style==0 else .48;box((x+.05,y,.22),(.46,yw,.12),m["leather"],bv=.03);box((x-.20,y,.48),(.09,yw,.50),m["leather"],(0,-.12,0),.03);K.cords("손잡이",[[(x+.47,y-.24,.56),(x+.47,y+.24,.56)]],.018,g)
        if j<n:
            h,nk=rider(m,seed+j,arms,hat);L=T(x,y,.30);h.matrix_basis=L;R.append((h,nk,L))
            bl((((x,y-.09,.33),(x+.36,y-.10,.36),.085,.07),((x,y+.09,.33),(x+.36,y+.10,.36),.085,.07)),m["dark"],.03,.03)
    return R
def person(m,i=0,arms="down",s=1.):
    """서 있는 사람(앞이 +x). 얼굴은 멀리서만 보인다"""
    c,tr,sk=m["cl"][i%6],m["cl"][(1,2,0,0,2,1)[i%6]],m["skin"];sd=i%3==1
    Ar=dict(down=((.02,.25,1.10),(.08,.25,.86)),neck=((.16,.27,1.36),(.02,.10,1.52)),up=((.05,.32,1.64),(.03,.27,1.92)),point=((.05,.25,1.12),(.08,.25,.86)))[arms];Q=[((0,0,.98 if sd else .82),(0,0,1.32),.15,.185)]
    if sd: bl((((0,0,.10),(0,0,.90),.27,.15),),tr,.05,.035)
    else: bl((((0,-.09,.06),(0,-.09,.88),.06,.10),((0,.09,.06),(0,.09,.88),.06,.10)),tr,.05,.03)
    for y in(-1,1): e,h=[(a[0],a[1]*y,a[2]) for a in Ar];Q+=[((0,.19*y,1.38),e,.062,.05),(e,h,.05,.042)];ball(h,.05,sk,seg=12)
    if not sd:
        n_=36;q_=np.linspace(0,2*PI,n_+1)[:-1];Z_=((1.09,.120,.155),(1.0,.166,.204),(.92,.176,.216),(.80,.186,.228),(.70,.196,.240),(.70,.180,.222),(.90,.150,.19));V_=[(rx*math.cos(t),ry*math.sin(t),z) for z,rx,ry in Z_ for t in q_];K.mesh("옷자락",V_,[(k*n_+h,k*n_+(h+1)%n_,(k+1)*n_+(h+1)%n_,(k+1)*n_+h) for k in range(len(Z_)-1) for h in range(n_)],c)
        ball((.012,0,1.455),.088,m["shirt"],(1.,1.05,.42),24);[ball((.166+.012*k,0,1.16-.11*k),.014,m["gold"],(.6,1,1),10) for k in range(4)]
        for y in(-.09,.09): bl((((-.02,y,.04),(.10,y,.03),.055,.050),),m["dark"],.02,.02)
    bl(Q,c,.05,.028);n,_=grp(head,m,i,i%5!=1);n.matrix_basis=T(0,0,1.50)
    if sd and i%5==1: ball((0,0,1.735),.21,m["hat"][i%3],(1,1,.10),20);bl((((0,0,1.75),(0,0,1.79),.10,.09),),m["hat"][i%3],.02,.022)
def crowd(m,Q,arms=("down",),kinds=6):
    """사람들을 여러 자리에 복사. Q: (x,y,z,각도)"""
    P=[]
    for i in range(kinds): e,_=grp(person,m,i,arms[i%len(arms)]);e.matrix_basis=T(0,0,-60);P.append(e)
    for k,(x,y,z,a) in enumerate(Q):
        s=.94+.1*((k*37)%10)/10
        for o in P[(k*7+k//3)%kinds].children_recursive:
            if o.data is None: continue
            q=bpy.data.objects.new("사람",o.data);bpy.context.collection.objects.link(q);q.matrix_world=T(x,y,z)@Rz(a)@Matrix.Scale(s,4)@(o.matrix_basis if o.parent in P else o.parent.matrix_basis@o.matrix_basis)
# ---- 밤 ----
def night(low=(.10,.055,.06),mid=(.030,.032,.065),top=(.004,.009,.026),fill=1.):
    s=bpy.context.scene;w=bpy.data.worlds.new("w");s.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;b=n["Background"];g=n.new("ShaderNodeTexCoord");x=n.new("ShaderNodeSeparateXYZ");l.new(g.outputs["Generated"],x.inputs[0]);r=n.new("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.0;e[0].color=(*low,1);e[1].position=.55;e[1].color=(*top,1);q=e.new(.18);q.color=(*mid,1);l.new(x.outputs[2],r.inputs[0]);l.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=fill;return b
def fair(m,wheel=(-7.5,30,7.5),far=9,seed=6,col=("bulb",)):
    """멀리 큰 바퀴와 불빛 줄. 큰 바퀴 손잡이를 돌려준다"""
    rg=np.random.default_rng(seed);box((0,20,GZ-.05),(160,110,.1),m["ground"],bv=0);c=V(wheel);R=6.8
    def w():
        K.cords("큰바퀴",[[(q*math.cos(a),0,q*math.sin(a)) for a in np.linspace(0,2*PI,60)] for q in(R,R*.91)]+[[(0,0,0),(R*math.cos(a),0,R*math.sin(a))] for a in np.arange(16)*PI/8],.07,m["dark"],res=1);bulbs(m,[(R*math.cos(a),-.2,R*math.sin(a)) for a in np.linspace(0,2*PI,41)[:-1]],.13)
    e,_=grp(w);e.matrix_basis=T(*c);K.cords("다리",[[c,c+V((sx,0,-c.z+GZ))] for sx in(-3,3)],.10,m["dark"],res=1)
    for j in range(far): x0=rg.uniform(-18,16);L=rg.uniform(3,7);h=rg.uniform(1.4,4.2);bulbs(m,[(x0+L*u,26+j*.2,h-.9*math.sin(PI*u)) for u in np.linspace(0,1,13)],.10,col[j%len(col)])
    for j in range(7): x0=-20+j*6+rg.uniform(-1,1);h=rg.uniform(1.6,3.6);box((x0,34,h/2+GZ),(4.2,3,h),m["dark"],bv=0);bulbs(m,[(x0+a,32.4,h*.5) for a in np.linspace(-1.5,1.5,5)],.09,col[j%len(col)])
    return e
def lamps(zt=9.,k=1.):
    C.light("AREA",(-6,-9,7),700*k,(.45,.62,1.),4.);C.light("AREA",(5,-8,3),520*k,(1.,.62,.30),2.5,(0,0,3));C.light("POINT",(0,1.2,zt*.5),420*k,(1.,.55,.22),.8)
def studio():
    """원리 그림용 어두운 방"""
    night((.020,.030,.050),(.012,.019,.034),(.006,.010,.020),1.);f=C.mat("어두운바닥",(.020,.026,.036),.22,var=.04);box((0,0,GZ-.35),(400,400,.1),f,bv=0);C.light("AREA",(-7,-10,9),1500,(1.,.80,.58),3.,(0,0,3));C.light("AREA",(9,-6,7),800,(.35,.6,1.),4.,(0,0,3));C.light("AREA",(0,9,9),700,(.4,.6,1.),4.,(0,0,3))
def arrow(m,mt="warn"):
    """길이를 바꿀 수 있는 화살표(아래로). (손잡이, 몸통, 촉)"""
    def f():
        b=K.cords("몸",[[(0,0,0),(0,0,-1)]],.075,m[mt],res=4);bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=.20,depth=.36);c=bpy.context.object;c.data.materials.append(m[mt]);c.matrix_basis=T(0,0,-1)@Matrix.Rotation(PI,4,"X");return b,c
    e,(b,c)=grp(f);return e,b,c
def aset(a,L): L=max(L,.05);a[1].matrix_basis=Matrix.Diagonal((1,1,L,1));a[2].matrix_basis=T(0,0,-L)@Matrix.Rotation(PI,4,"X")
def sparks(m,n=70,seed=3):
    """바퀴 불꽃: 시각마다 새 자리"""
    rg=np.random.default_rng(seed)
    def f():
        X=[]
        for _ in range(n): q=V((rg.uniform(-.7,.7),rg.choice([-.44,.44]),-.02));v=V((-rg.uniform(.2,2.4),rg.normal(0,.35),rg.uniform(-.05,.7)));X.append([q+v,q+v*1.09+V((-.05,0,-.02))])
        K.cords("불꽃",X,.006,C.mat("불꽃",(1.,.42,.08),emit=13.,var=0.),res=0)
    return grp(f)[0]
