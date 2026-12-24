"""'잘못 고르면' 1편 새 장면: 손전등만 켠 어두운 교실. 물은 발목 → 무릎 → 가슴으로 한 시간표(WL)를 따라 오른다"""
import hr1_scenes as O
from hr1_scenes import *
TT=0.;INFO=dict(s=.15,d=3.,sp=.45);AT={}      # TT: 이 장면이 시작하는 전체 시각, INFO: 말이 시작하는 때·길이·나뉘는 자리, AT: 소리 때
def WL(T):
    a=ease((T-18.2)/6.4);b=ease((T-56.2)/4.4);return .12+.38*a+.75*b+.07*max(0,min(1,(T-60.6)/14))
def glassmat():
    m=bpy.data.materials.new("뿌연빛");m.use_nodes=True;n,l=m.node_tree.nodes,m.node_tree.links;p=n["Principled BSDF"];p.inputs["Base Color"].default_value=(.015,.025,.025,1);p.inputs["Roughness"].default_value=.62;p.inputs["Specular IOR Level"].default_value=.12;a=n.new("ShaderNodeAttribute");a.attribute_name="빛";l.new(a.outputs["Color"],p.inputs["Emission Color"]);p.inputs["Emission Strength"].default_value=.20;return m
def P1(m): return m.node_tree.nodes.get("Principled BSDF")
class Dark(O.Room):
    def __init__(s,man_=False,fill=.085,sea=.25,power=1.,fig=True,**k):
        super().__init__(fill=fill,sea=sea,**k);m={x.name.split(".")[0]:x for x in bpy.data.materials}
        for n,e in(("형광등",.015),("분필",.10),("시험지",.015),("교실바닥",0.),("번호1",3.2),("번호2",3.2)):
            if n in m: P1(m[n]).inputs["Emission Strength"].default_value=e
        for n in m["교실물"].node_tree.nodes:
            if n.type=="BSDF_TRANSPARENT": n.inputs[0].default_value=(.34,.56,.52,1)
            if n.type=="BSDF_DIFFUSE": n.inputs[0].default_value=(.020,.062,.060,1)
            if n.type=="MIX_SHADER" and not n.inputs[0].links: n.inputs[0].default_value=.64
        world((.05,.09,.10),.10)
        for x in bpy.data.materials["교실벽"].node_tree.nodes:      # 벽 얼룩: 연기처럼 크지 않게, 잘고 옅게
            if x.type=="TEX_NOISE" and abs(x.inputs["Scale"].default_value-2.2)<.01: x.inputs["Scale"].default_value=7.5;x.inputs["Roughness"].default_value=.68
            if x.type=="MAP_RANGE" and x.inputs[3].default_value>.5: x.inputs[3].default_value=.80;x.inputs[4].default_value=1.06
        # 앞문의 "미세요": 복도 쪽으로 미는 문
        pl=M("문패",(.80,.80,.74),.5,var=.10);ik=M("문패글",(.03,.03,.035),.7,var=0.);a=box((-.48,-.066,1.235),(.40,.012,.165),pl,bv=.004);b=lab("미세요",.118,ik,(-.48,-.0735,1.232),ex=0)
        for o in(a,b): B_=o.matrix_basis.copy();o.parent=s.door;o.matrix_parent_inverse=Matrix();o.matrix_basis=B_
        # 뿌연 유리: 너머의 빛과 그림자를 점마다 밝기로 그린다(가장자리가 번져 보인다)
        s.gx,s.gz=np.meshgrid(np.linspace(-.245,.245,84),np.linspace(-.205,.205,72),indexing="ij");n_=84*72;I=np.arange(n_).reshape(84,72);s.gl=K.mesh("뿌연유리",np.stack((s.gx-.48,0*s.gx-.0700,s.gz+1.60),-1).reshape(-1,3),np.stack((I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]),-1).reshape(-1,4),glassmat());s.gl.parent=s.door;s.gl.matrix_parent_inverse=Matrix();s.gl.data.color_attributes.new("빛","FLOAT_COLOR","POINT")
        g_=np.random.default_rng(4);from scipy.ndimage import gaussian_filter as gf;s.dirt=1+.55*gf(g_.standard_normal((84,72)),5)*5*.5+.10*gf(g_.standard_normal((84,72)),(1,9))*6*.5;s.gb=1.;s.figure(-1)
        d=bpy.data.lights.new("손전등","SPOT");d.energy=150.*power;d.color=(1.,.93,.80);d.spot_size=math.radians(56);d.spot_blend=.75;d.shadow_soft_size=.03;s.fl=bpy.data.objects.new("손전등",d);bpy.context.collection.objects.link(s.fl);s.fp=150.*power;s.db=s.door.matrix_basis.copy()
        s.w_=wet();s.man_=None;s.mm=mp() if man_ else None
        if man_:
            for q,c_ in(("웃옷",(.017,.020,.028)),("바지",(.022,.026,.036)),("가방",(.020,.018,.016))):
                for x in bpy.data.materials[q].node_tree.nodes:
                    if x.type=="HUE_SAT": x.inputs["Color"].default_value=(*c_,1)
    def figure(s,k,tilt=0.,dx=.035,near=0.):
        """k: 0 안 보임 → 1 유리 앞에 섬. 키가 커서 이마가 문틀 위로 잘린다. near: 유리에 바싹 다가섬"""
        x,z=s.gx-dx,s.gz;k=max(0.,k);h=lerp(-.42,.085,ease(k));c,q=math.cos(tilt),math.sin(tilt);px,pz=x,z-(h-.17);X_=c*px-q*pz;Z_=q*px+c*pz-.17;b=lerp(.034,.018,near)      # b: 번지는 폭
        sm=lambda d: 1/(1+np.exp(np.clip(d/(b*.36),-40,40)));w=1+.16*near;hd=(np.sqrt((X_/(.083*w))**2+((Z_-.01)/(.122*w))**2)-1)*.095;nk=np.maximum(np.abs(X_)-.040*w,np.maximum(Z_,-Z_-.24));zz=z-(h-.215);sh=np.maximum(np.abs(x)-.25*w,zz+1.5*np.maximum(0,np.abs(x)-.05)**1.6);m=1-(1-sm(hd))*(1-sm(nk))*(1-sm(sh))
        v=s.gb*s.dirt*(.75+.5*(z+.2)/.4)*(1-.975*m);col=np.stack((v*.30,v*1.0,v*.84,0*v+1),-1).astype("f4");s.gl.data.color_attributes["빛"].data.foreach_set("color",col.ravel());s.gl.data.update()
    def step(s,t,pt=None,rough=0.,push=1.4,drip=True):
        g=TT+t;z=WL(g);s.push=push;s.go(g,z,pt=5.+t*1.2 if pt is None else pt,rough=rough)
        if z<.32: s.chair.matrix_basis=T(-.32,2.75,.24)@Euler((1.62,.10,.7)).to_matrix().to_4x4()
        if drip: s.drips(g,z,s.w_)
        return g,z
    def torch(s,p,q,k=1.): s.fl.location=p;s.fl.rotation_euler=(V(q)-V(p)).to_track_quat("-Z","Y").to_euler();s.fl.data.energy=s.fp*k
    def look(s,p,q,l=23.,r=0.,g=0.,k=1.,lit=1.,aim=None,j=0.):
        """1인칭: 눈과 손전등이 함께 움직인다. 손전등은 눈보다 조금 늦고 떨린다"""
        x,z,rr=bob(g,k);p=(p[0]+x+j*math.sin(g*71),p[1],p[2]+z+j*math.sin(g*59));cam(p,(q[0]+x*.4,q[1],q[2]+z*.4),l,r+rr+j*.5*math.sin(g*43),0.);a=aim or q;L_=(V(a)-V(p)).length
        s.torch((p[0]+.17,p[1]+.04,max(p[2]-.20,WL(g)+.36)),(a[0]+L_*(.020*math.sin(g*1.3)+.006*math.sin(g*9.1)),a[1],a[2]+L_*(.018*math.sin(g*1.7+1)+.006*math.sin(g*8.3))),lit)
    def hero(s,x,y,rot,arms,lean=0.,dz=0.):
        if s.man_: drop(s.man_)
        s.man_=man(s.mm,arms,(((-.10,.03,.48),(-.10,.02,.02)),((.10,-.01,.48),(.10,-.03,.02))),lean=lean);s.man_.matrix_basis=T(x,y,dz)@Rz(rot)@Matrix.Diagonal((.90,.92,1.,1.))
        # 모자를 쓴 뒷모습
        hd=grp(lambda:loft([(0,-.030,1.34,.165,.095),(0,-.034,1.395,.125,.092),(0,-.026,1.445,.088,.088),(0,-.016,1.50,.092,.104),(0,-.010,1.56,.112,.124),(0,-.008,1.625,.120,.132),(0,-.008,1.69,.106,.118),(0,-.006,1.735,.074,.084),(0,-.004,1.760,.034,.040)],s.mm["co"]))[0];hd.parent=s.man_;hd.matrix_parent_inverse=Matrix()
        # 옷 주름: 몸에 붙은 채로 울퉁불퉁하게, 풍선처럼 매끈하지 않게
        tx=bpy.data.textures.get("주름") or bpy.data.textures.new("주름","CLOUDS");tx.noise_scale=.085;tx.noise_depth=2;tx.noise_type="HARD_NOISE"
        for o in s.man_.children_recursive:
            if o.type!="MESH" or not o.data.materials or o.data.materials[0].name.split(".")[0] not in("웃옷","바지"): continue
            a=o.modifiers.new("면","SUBSURF");a.levels=a.render_levels=2;d=o.modifiers.new("주름","DISPLACE");d.texture=tx;d.texture_coords="LOCAL";d.strength=.018;d.mid_level=.62
            [setattr(p,"use_smooth",True) for p in o.data.polygons]
        return s.man_
HOLD=lambda a=0.:(((-.27,-.02,1.12),(-.25,.08,.88)),((.27,.06,1.13),(.20,.36,1.16+a)))       # 오른손에 손전등
UP=lambda a=0.:(((-.33,.06,1.36+a),(-.37,.28,1.52+a)),((.31,.12,1.37),(.26,.42,1.52)))
fw=lambda x,y,r,d,z,off=.20:(x+off*math.cos(r)-d*math.sin(r),y+off*math.sin(r)+d*math.cos(r),z)     # 사람 앞쪽 d, 오른쪽 off
mix_=lambda a,b,k: tuple(lerp(x,y,k) for x,y in zip(a,b))
kn=lambda t,L: sum(math.exp(-(t-k)*17)*math.cos((t-k)*62) for k in L if t>=k)
CS={}
def cs(f): CS[f.__name__]=f;return f
@cs
def 눈뜸():
    s=Dark(sea=.42,fill=.12,power=1.5)
    def go(u,t):
        c=INFO["s"]+INFO["d"]*INFO["sp"]-.10;g,z=s.step(t);a=ease(t/1.2);k=ease((t-c)/.75);b=ease((t-c)/3.6)
        p=(lerp(.10,-.05,a)-.55*b,lerp(-.60,.35,ease(t/3.))+.9*b,lerp(.95,1.60,a));q=mix_((lerp(.7,-.10,a),7.,lerp(2.0,1.45,a)),(-6.2,5.4,1.95),k);s.wl.matrix_basis=T(-10.2,-1.5+1.7*(t-c),2.2)
        s.look(p,q,lerp(20.5,23.,k),.22*(1-a)+.03*math.sin(k*PI),g,1.2,lit=(1. if t>.30 or int(t*24)%3 else .25)*lerp(1.,.35,k))
    return go
@cs
def 창밖():
    """창 앞에 선 뒷모습, 창밖으로 고래가 지나간다"""
    s=Dark(True,sea=.55,fill=.10)
    def go(u,t):
        g,z=s.step(t);s.wl.matrix_basis=T(-9.6,-1.2+1.5*t,2.0+.1*math.sin(t));x,y,r=-1.55,3.25,PI/2+.12;s.hero(x,y,r,HOLD(.02*math.sin(t*2)),lean=.02*math.sin(t*1.4));s.torch(fw(x,y,r,.42,1.16),(-3.,3.9,.8+.1*math.sin(t*1.2)),.35)
        x_,z_,rr=bob(g,.5);cam((lerp(1.35,1.0,ease(u))+x_,3.05,1.42+z_),(-3.,3.42,1.62),24,rr,0.)
    return go
@cs
def 칠판():
    s=Dark()
    def go(u,t): g,z=s.step(t);k=ease(u);s.look(mix_((-.30,1.7,1.60),(-.72,3.1,1.64),k),mix_((-.60,7.4,1.55),(-.75,7.4,1.92),k),lerp(22,22.5,k),0,g,.9)
    return go
@cs
def 읽기():
    """읽는 줄을 따라 손전등과 눈이 움직인다"""
    s=Dark()
    def go(u,t):
        a,d,q=INFO["s"],INFO["d"],INFO["sp"];g,z=s.step(t);h=np.clip((t-a)/(d*q),0,1);k=ease((t-a-d*q+.18)/.45);h2=np.clip((t-a-d*q)/(d*(1-q)),0,1);x1=lerp(-1.55,-.05,h);x2=lerp(-1.75,-.75,h2)
        s.look(mix_((lerp(-.95,-.70,h),3.75,1.70),(-1.12,4.35,1.68),k),mix_((lerp(-.98,-.72,h),7.4,2.10),(-1.18,7.4,1.92),k),lerp(22,23,k),.01,g,.8,aim=mix_((x1,7.4,2.22),(x2,7.4,1.94),k))
    return go
def _bell():
    s=Dark(power=.20)
    def go(u,t):
        g,z=s.step(t,rough=.006);on=t>=INFO["s"];s.ring(g,on);j=.012*on;s.look((.62,lerp(5.95,6.30,ease(u)),2.08),(1.02,7.4,2.42),34,.05,g,.6,j=j)
    return go
@cs
def 벨(): return _bell()
@cs
def 벨_2(): return _bell()
@cs
def 차오름():
    """물이 밀려든다: 물 바로 위에서"""
    s=Dark()
    def go(u,t):
        g,z=s.step(t,pt=3.+t*2.4,rough=.016,push=2.8);s.ring(g,t<.5);k=ease(t/.6);s.look(mix_((1.35,3.3,1.62),(-.35+.2*u,1.55+.5*u,z+.42),k),mix_((1.1,7.4,2.2),(.35,7.2,z+.25),k),lerp(24,20.5,k),.05*k,g,2.0,aim=mix_((1.1,7.4,2.2),(.8,6.0,.3),k),j=.006)
    return go
@cs
def 차오름2():
    """무릎까지 잠긴 뒷모습. 뒤의 '가슴'과 같은 자리에서 본다"""
    s=Dark(True,fill=.22);C.light("AREA",(-2.6,3.6,1.6),16.,(.45,.90,1.),.8,(.1,3.5,.6))
    def go(u,t):
        g,z=s.step(t,pt=6.+t*1.6,rough=.014,push=2.6);x,y,r=.10,3.55,-.12;s.hero(x,y,r,HOLD(-.05+.02*math.sin(t*5)),lean=-.10*ease(t/1.2));s.torch(fw(x,y,r,.50,1.14),(1.30,6.6,.35),1.);x_,z_,rr=bob(g,1.);cam((lerp(-.50,-.38,u)+x_,lerp(1.05,1.40,ease(u)),1.30+z_),(.34,5.6,.82),22.5,.02+rr,0.)
    return go
@cs
def 두문():
    s=Dark()
    def go(u,t):
        g,z=s.step(t);a=INFO["s"];k=ease((t-a-1.15)/.50);h=ease((t-a-2.30)/.50);p=mix_(mix_((.15,1.0,1.60),(.55,2.2,1.60),k),(.25,2.30,1.52),h);q=mix_(mix_((.45,7.2,1.75),(1.62,7.4,1.55),k),(.58,4.30,3.05),h);s.look(p,q,lerp(lerp(20.5,25,k),21.5,h),0,g,1.)
    return go
@cs
def 종이():
    """시험지가 앞문 쪽에서 떠내려온다 → 천장에서 물이 떨어진다"""
    s=Dark()
    def go(u,t):
        g,z=s.step(t,pt=2.4+t*1.7,push=1.8);k=ease((t-INFO["s"]-INFO["d"]*INFO["sp"]+.12)/.50);j=ease((t-2.2)/2.6);s.look(mix_((lerp(1.30,1.18,t/2.2),lerp(2.9,3.2,t/2.2),1.52),(lerp(.24,.33,j),lerp(2.45,3.05,j),1.52),k),mix_((1.18,6.2,.70),(lerp(.52,.60,j),4.30,3.02),k),lerp(21,22,k),0,g,.9)
    return go
def _door(p0,p1,q0,q1,l0,l1,fig,KN_=(),tilt=lambda t:0.,k=.6,near=0.,ez=None,lit=.62,rough=0.,j=0.):
    s=Dark()
    def go(u,t):
        a=kn(t,KN_);g,z=s.step(t,pt=8.+t*1.1,rough=rough,push=1.5+1.5*bool(KN_)*math.exp(-max(0,t-.1)*.6));s.door.matrix_basis=s.db@T(0,-.020*a,0)@Ry(.006*a);s.figure(fig(t),tilt(t),near=near);e=ease(u) if ez is None else ez(t);s.look(mix_(p0,p1,e),mix_(q0,q1,e),lerp(l0,l1,e),0,g,k,lit=lit,j=.008*a+j)
    return go
@cs
def 노크(): b=INFO["s"];return _door((1.30,5.05,1.58),(1.34,5.20,1.60),(1.70,7.4,1.50),(1.72,7.4,1.55),24,25,lambda t:0.,[b,b+.42,b+.84])
@cs
def 노크3(): return _door((1.18,4.65,1.60),(1.40,5.45,1.60),(1.66,7.4,1.50),(1.72,7.4,1.58),24,25,lambda t:0.,k=1.3,lit=.7)
@cs
def 문유리(): return _door((1.50,5.75,1.60),(1.60,6.05,1.60),(1.72,7.4,1.40),(1.72,7.4,1.47),25,27,lambda t:ease((t-.05)/1.5),k=.7,lit=.36)
@cs
def 노크5():
    """문 앞에 선 뒷모습 어깨너머"""
    s=Dark(True,fill=.11)
    def go(u,t):
        g,z=s.step(t,pt=9.+t);s.figure(1.);x,y,r=1.34,5.95,-.24;s.hero(x,y,r,HOLD(.10),lean=.03+.03*ease(t/1.5));s.torch(fw(x,y,r,.44,1.24),(1.72,7.4,1.52),.26);x_,z_,rr=bob(g,.6);cam((lerp(.50,.62,u)+x_,lerp(4.15,4.35,u),1.52+z_),(1.55,7.2,1.42),24.5,rr,0.)
    return go
@cs
def 문유리2(): return _door((1.42,5.80,1.42),(1.60,6.10,1.62),(1.72,7.4,1.22),(1.72,7.4,1.46),27,28,lambda t:1.,k=.7,lit=.36,ez=lambda t:ease((t-1.25)/1.1))
@cs
def 문유리3(): return _door((1.62,6.15,1.61),(1.68,6.42,1.62),(1.72,7.4,1.52),(1.72,7.4,1.54),27,29,lambda t:1.,tilt=lambda t:-.30*ease((t-INFO["s"]-INFO["d"]*.60)/1.1),k=.4,lit=.20,near=1.)
@cs
def 가슴():
    """가슴까지 찬 물 속의 뒷모습"""
    s=Dark(True,fill=.12)
    def go(u,t):
        g,z=s.step(t,pt=6.+t*2.,rough=.016,push=2.6);x,y,r=.10,3.55,-.12;s.hero(x,y,r,UP(.02*math.sin(t*4)),lean=-.03+.02*math.sin(t*2.2));s.torch(fw(x,y,r,.50,1.54),(1.35,7.4,1.55),.9);x_,z_,rr=bob(g,1.3);cam((lerp(-.55,-.42,u)+x_,lerp(1.35,1.75,ease(u)),1.66+z_),(.42,6.0,1.22),22.5,.02+rr,0.)
    return go
@cs
def 문유리4(): return _door((1.36,5.45,1.60),(1.58,5.95,1.63),(1.70,7.4,1.34),(1.72,7.4,1.42),25,27,lambda t:1.,tilt=lambda t:-.30,near=1.,k=1.1,lit=.42,rough=.010)
@cs
def 두문0():
    s=Dark()
    def go(u,t): g,z=s.step(t,rough=.010);s.look(mix_((.22,2.55,1.60),(.33,3.0,1.62),ease(u)),(.60,4.30,3.02),21.5,.02,g,1.3)
    return go
@cs
def 두문끝():
    """두 문이 한 화면에"""
    s=Dark(fill=.12);b=[AT.get("노크끝",99)-TT+x for x in(.25,.70,1.15)]
    def go(u,t):
        a=kn(t,b);g,z=s.step(t,pt=5.+t*1.6,rough=.010,push=2.2);s.figure(1.);s.door.matrix_basis=s.db@T(0,-.020*a,0)@Ry(.006*a);k=ease(t/5.7);s.look(mix_((.42,.35,1.62),(.52,.75,1.62),k),(.62,7.,1.62),20.5,0,g,1.2,lit=2.8,aim=(1.05,6.6,2.05),j=.004*a)
    return go
CS["두문2"]=두문끝
