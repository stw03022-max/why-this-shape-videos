"""비행기 창문은 왜 둥글까: 모형. python ep2_model.py 폴더 --shots 창,제트,물통,힘 [--size 360x640 --spp 16]"""
import sys,os,math,argparse,time,random,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
import bpy,bmesh,clean3d as C,plate_fem as F
from mathutils import Vector as V,Matrix
R=1.53;PI=math.pi;_rr=C.rrect
def rrect(w,h,r,n=10):
    """곧은 변 네 개에도 점을 넣어 둥근 동체에 딱 붙게(점 개수는 크기와 상관없이 같다)"""
    P=_rr(w,h,r,n);Q=[]
    for i,a in enumerate(P):
        b=P[(i+1)%len(P)];m=14 if i%(n+1)==n else 1;Q+=[(a[0]+(b[0]-a[0])*k/m,a[1]+(b[1]-a[1])*k/m) for k in range(m)]
    return Q
C.rrect=rrect
def mats():
    return dict(white=C.mat("흰도장",(.86,.87,.88),.28,coat=.6,var=.015),blue=C.mat("파란줄",(.015,.075,.30),.25,coat=.8,var=.02),alu=C.mat("알루미늄",(.70,.72,.75),.24,metal=1.,var=.03),alud=C.mat("틀",(.52,.54,.57),.34,metal=1.,var=.04),dark=C.mat("틈",(.03,.032,.036),.7,var=0.),rub=C.mat("고무",(.025,.026,.028),.55,var=0.),
        glass=C.mat("유리",(.10,.14,.19),.05,coat=1.,var=0.),inn=C.mat("안벽",(.82,.80,.76),.6,var=.02),seat=C.mat("의자",(.03,.11,.33),.75,var=.05,bump=.25),wood=C.mat("바닥",(.30,.31,.34),.6),frame=C.mat("뼈대",(.30,.52,.30),.45,metal=.2,var=.05),steel=C.mat("물통",(.90,.62,.10),.42,coat=.3,var=.03),conc=C.mat("콘크리트",(.55,.54,.52),.9,var=.08,bump=.3,bscale=40))
def skin(name,edges):
    """속성 h 의 높이에 따라 알루미늄/파랑/흰색. edges=[(h,'white'|'blue'|'alu'),...] 낮은 것부터"""
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n["Principled BSDF"];a=n.new("ShaderNodeAttribute");a.attribute_name="h";q=n.new("ShaderNodeMapRange");q.inputs[1].default_value=-2;q.inputs[2].default_value=2;l.new(a.outputs["Fac"],q.inputs[0])
    V_={"white":((.86,.87,.88),.28,0.),"blue":((.015,.075,.30),.25,0.),"alu":((.70,.72,.75),.30,1.)}
    def ramp(f):
        c=n.new("ShaderNodeValToRGB");c.color_ramp.interpolation="CONSTANT";e=c.color_ramp.elements
        while len(e)<len(edges): e.new(.5)
        for i,(h,k) in enumerate(edges): e[i].position=(h+2)/4;x=f(V_[k]);e[i].color=(*x,1) if isinstance(x,tuple) else (x,x,x,1)
        l.new(q.outputs[0],c.inputs[0]);return c.outputs[0]
    l.new(ramp(lambda v:v[0]),p.inputs["Base Color"]);l.new(ramp(lambda v:v[1]),p.inputs["Roughness"]);l.new(ramp(lambda v:v[2]),p.inputs["Metallic"]);p.inputs["Coat Weight"].default_value=.5;p.inputs["Coat Roughness"].default_value=.06;return m
def paint(o,m,f):
    o.data.materials.clear();o.data.materials.append(m);o.data.polygons.foreach_set("material_index",[0]*len(o.data.polygons));a=o.data.attributes.new("h","FLOAT","POINT");a.data.foreach_set("value",[f(v.co) for v in o.data.vertices])
def onhull(x0,a0,r=R): return lambda u,v,d:(x0+u,-(r+d)*math.cos(a0+v/r),(r+d)*math.sin(a0+v/r))
def hull(M,x0,x1,win,a0=.20,pitch=1.02,wins=None,thick=.03,a=(-PI,PI),rivet=True,seams=True,skip=()):
    """동체 껍데기. win=(너비,높이,모서리). a 는 남길 각도 범위(정면이 0, 위가 +)"""
    full=a[1]-a[0]>2*PI-.01;n=240;o=C.surf("동체",lambda u,v:(x0+(x1-x0)*u,-R*math.cos(a[0]+(a[1]-a[0])*v),R*math.sin(a[0]+(a[1]-a[0])*v)),int((x1-x0)*6)+2,n,[M["white"],M["blue"],M["alu"]],cv=full,thick=thick)
    paint(o,skin("동체칠",[(-2,"alu"),(-.20,"blue"),(-.04,"white"),(.62,"blue"),(.68,"white")]),lambda c:max(-1.99,min(1.99,c.z)))
    xs=[x for x in np.arange(math.ceil(x0/pitch)*pitch,x1,pitch) if x0+.3<x<x1-.3] if wins is None else wins;w,h,r=win;cs=[]
    for i,x in enumerate(xs):
        f=onhull(x,a0);cs.append(C.prism("구멍",C.rrect(w,h,r),-.2,.2,M["dark"],f))
        if x in skip: continue
        C.ring("창틀",C.rrect(w+.075,h+.075,r+.037),C.rrect(w-.012,h-.012,max(r-.006,.004)),-.045,.007,M["alud"],f,.004);C.ring("창고무",C.rrect(w-.012,h-.012,max(r-.006,.004)),C.rrect(w-.05,h-.05,max(r-.025,.004)),-.05,-.012,M["rub"],f,.003);C.prism("창유리",C.rrect(w-.04,h-.04,max(r-.02,.004)),-.04,-.028,M["glass"],f)
    if cs: # 구멍들을 한 덩어리로 합쳐 한 번에 뚫는다
        bm=bmesh.new()
        for c in cs: bm.from_mesh(c.data);bpy.data.objects.remove(c)
        q=C.link("구멍",bm,M["dark"]);C.cut(o,q)
        while len(o.modifiers)>1 and o.modifiers[0].name!="cut": bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_move_to_index(modifier="cut",index=0);break
    if rivet:
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=5,radius=.0065);pr=C.link("못",bm,M["white"]);pr.location=(0,0,-99);T=[]
        for x in np.arange((math.ceil(x0/pitch)+.5)*pitch,x1-.1,pitch):
            for dx in(-.022,.022):
                for t in np.arange(-.9,1.25,.032): T.append((x+dx,t))
        for x in xs:
            P=np.array(C.rrect(w+.13,h+.13,r+.06,14));d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.r_[P,P[:1]],axis=0).T))]
            for s in np.arange(0,d[-1],.034): k=min(np.searchsorted(d,s,"right")-1,len(P)-1);q=(s-d[k])/max(d[k+1]-d[k],1e-9);u=P[k]*(1-q)+P[(k+1)%len(P)]*q;T.append((x+u[0],a0+u[1]/R))
        Q=[]
        for x,t in T:
            if a[0]<t<a[1]: Q.append(Matrix.Translation((x,-R*math.cos(t),R*math.sin(t)))@Matrix.Diagonal((1,.35,1,1)))
        C.scatter("못",pr,Q)
    if seams:
        for x in np.arange((math.ceil(x0/pitch)+.5)*pitch,x1-.1,pitch): C.tube("이음",[(x,-(R+.0002)*math.cos(t),(R+.0002)*math.sin(t)) for t in np.linspace(max(a[0],-1.5),min(a[1],1.55),60)],.0028,M["dark"],1)
    return o,xs
SQ=(.40,.42,.055);RD=(.285,.42,.135)
def jet(M):
    """세계 첫 제트 여객기의 비례: 날렵한 코, 날개 뿌리에 묻힌 엔진, 네모난 창"""
    L=[(-14.,.02,-.25),(-13.7,.30,-.22),(-13.2,.62,-.16),(-12.4,.98,-.08),(-11.4,1.28,-.02),(-10.,1.5,0),(-8.5,R,0),(3.5,R,0),(6.5,1.38,.10),(9.5,.98,.32),(12.,.52,.55),(13.8,.16,.70),(14.2,.02,.74)];X,Y,Z=map(np.array,zip(*L));k=np.linspace(-14,14.2,170)
    from scipy.interpolate import PchipInterpolator as P;ry,rz=P(X,Y),P(X,Z);o=C.surf("몸",lambda u,v:(-14+28.2*u,-ry(-14+28.2*u)*math.cos(2*PI*v),rz(-14+28.2*u)+ry(-14+28.2*u)*math.sin(2*PI*v)),260,360,[M["white"],M["blue"],M["alu"]],cv=True)
    def hh(c):
        h=c.z-float(rz(c.x))*.6;top=max(.012,.56*min(1,max(0,(c.x+12.6)/3.2)));return max(-1.99,min(1.99,h if h<=.04 else .04+(h-.04)*.56/top))
    paint(o,skin("비행기칠",[(-2,"alu"),(.04,"blue"),(.60,"white")]),hh);M=dict(M,wing=C.mat("날개",(.74,.76,.79),.36,metal=1.,var=0.))
    f=lambda x:onhull(x,.21)
    for sg in(1,-1):
        for x in np.arange(-9.2,5.2,1.05): g=f(x);C.prism("창",C.rrect(.40,.42,.06),-.01,.012,M["glass"],lambda u,v,d,g=g:(lambda p:(p[0],p[1]*sg,p[2]))(g(u,v,d)));C.ring("창틀",C.rrect(.47,.49,.08),C.rrect(.39,.41,.055),-.01,.018,M["alud"],lambda u,v,d,g=g:(lambda p:(p[0],p[1]*sg,p[2]))(g(u,v,d)))
        for a0,a1,xx in((.52,.80,-12.05),(.52,.86,-11.55)): # 조종석 창
            r0=float(ry(xx));C.prism("앞창",C.rrect(.40,.30,.05),-.03,.02,M["glass"],lambda u,v,d,xx=xx:(xx+u,-sg*(float(ry(xx+u))+d)*math.cos(.62+v/1.1),float(rz(xx+u))+(float(ry(xx+u))+d)*math.sin(.62+v/1.1)))
        def wing(n,xr,yr,zr,cr,xt,yt,zt,ct,th,m,vert=False):
            def G(u,v):
                a=2*PI*v;c=cr+(ct-cr)*u;s=.5*(1-math.cos(a));t=th*c*5*(.2969*math.sqrt(s)-.126*s-.3516*s*s+.2843*s**3-.1036*s**4)*(1 if a<PI else -1);x=xr+(xt-xr)*u+s*c;y=yr+(yt-yr)*u;z=zr+(zt-zr)*u
                return (x,y+t,z) if vert else (x,sg*-y,z+t)
            return C.surf(n,G,24,60,m,cv=True)
        wing("날개",-4.6,1.0,-.75,9.2,3.9,17.3,.55,1.9,.105,M["wing"]);wing("꼬리날개",10.4,.3,.75,3.2,12.9,6.3,1.35,1.3,.09,M["wing"])
        for y in(1.95,3.15): # 날개 뿌리에 묻힌 엔진 흡입구와 배기구
            C.surf("흡입구",lambda u,v,y=y:(-3.75+(y-1)*.52+u*7.6,sg*-(y+.42*math.cos(2*PI*v)*(1-.25*u)),-.68+.31*math.sin(2*PI*v)*(1-.25*u)),12,40,M["alu"],cv=True);C.surf("흡입구속",lambda u,v,y=y:(-3.55+(y-1)*.52,sg*-(y+.39*u*math.cos(2*PI*v)),-.68+.28*u*math.sin(2*PI*v)),6,40,M["dark"],cv=True)
    c=[(9.0,1.05),(10.8,1.15),(12.2,5.6),(14.3,5.6),(13.9,.75)];C.prism("수직꼬리",c,-.09,.09,M["white"],lambda u,v,d:(u,d,v),.05,4)
def tank(M,wet=True):
    """물통: 앞을 연 강철 수조 + 옆구리를 걷어 낸 몸통"""
    a,b=-4.2,4.2;hh=2.25;dd=2.3
    C.prism("바닥",[(a-.2,-dd),(b+.2,-dd),(b+.2,dd),(a-.2,dd)],-hh-.18,-hh,M["steel"],None,.02);C.prism("뒤",[(a-.2,-hh-.18),(b+.2,-hh-.18),(b+.2,hh+.35),(a-.2,hh+.35)],dd,dd+.14,M["steel"],lambda u,v,d:(u,d,v),.02)
    for x in np.arange(a,b+.1,1.05): C.prism("기둥",C.rrect(.14,.2,.01,2),-hh-.18,hh+.35,M["steel"],lambda u,v,d,x=x:(x+u,dd-.02+v*.6,d),.01)
    for z in(-hh-.09,hh+.3): C.tube("테",[(a-.2,-dd,z),(b+.2,-dd,z)],.07,M["steel"])
    if not wet: return
    w=C.water("물")
    def top(u,v): x=a+(b-a)*u;y=-dd+2*dd*v;return x,y,hh-.15+.035*math.sin(x*2.3+y*1.1)+.025*math.sin(y*4.1-x*1.7)
    bm=bmesh.new();N,Q=70,40;T=[[bm.verts.new(top(i/(N-1),j/(Q-1))) for j in range(Q)] for i in range(N)];B=[[bm.verts.new((*top(i/(N-1),j/(Q-1))[:2],-hh+.01)) for j in range(Q)] for i in range(N)]
    for i in range(N-1):
        for j in range(Q-1): bm.faces.new((T[i][j],T[i+1][j],T[i+1][j+1],T[i][j+1]));bm.faces.new((B[i][j],B[i][j+1],B[i+1][j+1],B[i+1][j]))
    for i in range(N-1): bm.faces.new((T[i][0],B[i][0],B[i+1][0],T[i+1][0]));bm.faces.new((T[i][-1],T[i+1][-1],B[i+1][-1],B[i][-1]))
    for j in range(Q-1): bm.faces.new((T[0][j],T[0][j+1],B[0][j+1],B[0][j]));bm.faces.new((T[-1][j],B[-1][j],B[-1][j+1],T[-1][j+1]))
    C.link("물",bm,w)
RAMP=[(0.,(.02,.10,.42)),(.28,(.02,.42,.62)),(.5,(.20,.70,.30)),(.70,(.98,.78,.08)),(.86,(.98,.30,.03)),(1.,(.90,.02,.02))]
def heat(x):
    x=np.clip(x,0,1);k=[a for a,_ in RAMP];return np.stack([np.interp(x,k,[c[i] for _,c in RAMP]) for i in range(3)],-1)
def stress(M,win,x0,frame=None,L=.62,lo=.5,hi=4.0,name="힘판"):
    """유한요소로 푼 힘의 크기를 색으로 입힌 판"""
    X,Y,v=F.solve(*win,L=L/1.0,nt=360,nr=64);nt,nr=X.shape;bm=bmesh.new();f=frame or(lambda u,w,d:(x0+u,d,w));G=[[bm.verts.new(f(X[i,j],Y[i,j],0)) for j in range(nr)] for i in range(nt)];cl=bm.loops.layers.float_color.new("힘");c=heat((v-lo)/(hi-lo))
    for i in range(nt):
        for j in range(nr-1):
            q=bm.faces.new((G[i][j],G[(i+1)%nt][j],G[(i+1)%nt][j+1],G[i][j+1]))
            for lp,(a,b) in zip(q.loops,((i,j),((i+1)%nt,j),((i+1)%nt,j+1),(i,j+1))): lp[cl]=(*c[a,b],1)
    m=C.mat("힘색",(1,1,1),.38,coat=.4,var=0.);n=m.node_tree.nodes;a=n.new("ShaderNodeVertexColor");a.layer_name="힘";m.node_tree.links.new(a.outputs[0],n["Principled BSDF"].inputs["Base Color"]);m.node_tree.links.new(a.outputs[0],n["Principled BSDF"].inputs["Emission Color"]);n["Principled BSDF"].inputs["Emission Strength"].default_value=.25
    o=C.link(name,bm,m);s=o.modifiers.new("s","SOLIDIFY");s.thickness=.03;s.offset=1 if frame is None else -1;return o,float(v.max())
def shot(n,M):
    if n=="창":   # 요즘 둥근 창, 바깥에서 가까이
        hull(M,-3.2,3.2,RD,pitch=.56,a=(-1.2,1.75));C.day(top=(.04,.20,.60),low=(.38,.64,.92),sun=(3,-6,6),power=3.6,cscale=1.7,seed=3.);C.cam((-1.25,-3.35,.75),(.12,-1.4,.36),40,2.0,2.25)
    if n=="제트":
        jet(M);C.day(top=(.03,.16,.52),low=(.30,.58,.88),sun=(-6,-9,10),power=3.8,cscale=1.6,seed=1.3,cloud=.95);C.cam((-34,-28,10.5),(-1.6,-.2,.4),42,roll=.42)
    if n=="물통":
        hull(M,-3.4,3.4,SQ,rivet=False);tank(M)
        for x in(-3.4,3.4): C.surf("막음",lambda u,v:(x+(.35 if x>0 else -.35)*math.cos(u*PI/2),-R*math.sin(u*PI/2)*math.cos(2*PI*v),R*math.sin(u*PI/2)*math.sin(2*PI*v)),20,80,M["alu"],cv=True)
        C.studio((.62,.78,.90),power=1.25);C.cam((-9.5,-8.2,4.6),(.1,.1,-.25),38)
    if n=="힘":
        for w,z in((SQ,.66),(RD,-.66)): print(w,"최대",round(stress(M,w,0,lambda u,v,d,z=z:(u,-.03+d,z+v))[1],2),"배")
        C.studio((.70,.82,.92),power=1.1);C.cam((-.55,-4.6,.25),(0,0,0),62)
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--shots",default="창,제트,물통,힘");a.add_argument("--size",default="360x640");a.add_argument("--spp",type=int,default=16);a=a.parse_args();os.makedirs(a.out,exist_ok=True)
    for n in a.shots.split(","):
        C.reset();M=mats();t=time.time();shot(n,M);t1=time.time();C.render(f"{a.out}/{n}.png",tuple(map(int,a.size.split("x"))),a.spp);print(n,"만들기",round(t1-t,1),"굽기",round(time.time()-t1,1),"초",flush=True)
if __name__=="__main__": main()
