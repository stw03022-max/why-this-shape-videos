"""낙하산 편 장면. 각 장면은 u(0~1)를 받아 그 순간을 만든다. TM[0]=장면 안에서 흐른 초
python ep4_scenes.py 폴더 --shots 구멍,메움 [--u .5 --size 360x640 --spp 6]"""
import sys,os,math,argparse,time,warnings,numpy as np;warnings.filterwarnings("ignore");H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
from ep4_kit import *
from ep3_scenes import digits
import bpy,clean3d as C,burst_tank as B
TM=[None];sec=lambda u,d:TM[0] if TM[0] is not None else u*d
FL=os.environ.get("FLOW",H+"/flow");_F={}
def flow(k):
    if k not in _F:
        z=np.load(f"{FL}/{k}.npz");L=z["L"][:,0].astype(float);q=np.exp(-np.linspace(-2,2,29)**2);q/=q.sum();s=np.convolve(np.pad(L,14,mode="edge"),q,"valid");_F[k]=(z["P"].astype("f4"),z["W"].astype("f4"),s)
    return _F[k]
def start(exp=0.):
    s=C.reset();s.view_settings.view_transform="AgX";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=exp;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=2;s.cycles.transmission_bounces=4;s.cycles.adaptive_threshold=.05;return s,pal()
def sky(sun=(5,9,2.2),p=7.,seed=2.,top=(.010,.032,.10),low=(.42,.19,.10),fill=.8,cs=1.7,cloud=.34,warm=(1.,.62,.34),under=None):
    """노을 하늘: 지평선만 빛나고 위아래는 어둡다"""
    C.day(top=top,low=low,sun=sun,power=p,cscale=cs,seed=seed,cloud=cloud,warm=warm,fill=fill);w=bpy.context.scene.world.node_tree;n=w.nodes;r=[x for x in n if x.type=="VALTORGB"][0];l=r.inputs[0].links[0].from_socket;m=n.new("ShaderNodeMapRange");m.inputs[1].default_value=-1.;m.inputs[2].default_value=1.;w.links.new(l,m.inputs[0]);w.links.new(m.outputs[0],r.inputs[0]);e=r.color_ramp.elements;u=under or tuple(np.array(top)*.55+np.array(low)*.05);mid=tuple(np.array(top)*.75+np.array(low)*.28);e[0].position=.22;e[0].color=(*u,1);e[1].position=.76;e[1].color=(*top,1)
    for q,c in((.36,mid),(.485,low),(.56,tuple(np.array(low)*.62+np.array(top)*.5))): z=e.new(q);z.color=(*c,1)
    x=[z for z in n if z.type=="MIX"][0];x.inputs[7].default_value=(*tuple(np.array((.55,.50,.52))*.8+np.array(low)*.4),1)
def dark(key=(-5,-7,8),e=1500,fill=.5):
    """원리 그림용 어두운 방: 한 줄기 빛"""
    w=bpy.data.worlds.new("w");bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes["Background"];b.inputs[0].default_value=(.012,.020,.036,1);b.inputs[1].default_value=fill;C.light("AREA",key,e,(1.,.82,.62),2.);C.light("AREA",(7,5,4),900,(.35,.6,1.),3.);C.light("AREA",(-6,7,2),500,(.3,.5,1.),3.)
def haze(k,col):
    B.FOG=col
    for m in bpy.data.materials:
        if m.users and m.node_tree and any(x.type=="OUTPUT_MATERIAL" and x.inputs[0].links for x in m.node_tree.nodes) and not m.name.startswith(("햇빛","숫자")): B.fog(m,k)
OG=((.25,.031),(.45,.031),(.65,.031),(.85,.031))          # 보이는 틈(진짜보다 크게)
swing=lambda t,a,T=2.5,ph=0.: a*math.sin(2*PI*t/T+ph)
def jumper(P,M,z):
    """줄에 매달린 사람(요즘)"""
    p=M@Matrix.Translation((0,0,z));cords("멜빵",[[(0,0,0),(-.22,0,-.62)],[(0,0,0),(.22,0,-.62)]],.02,P["cord"],p);person(P,p@Matrix.Translation((0,0,-2.10)),arms="hold",coat="coat",leg=.6)
# ---- 장면 ----
def s_vent(u,sun=False,close=0.,mats="new"):
    """아래에서 올려다본 낙하산. 꼭대기 구멍으로 다가간다"""
    s,P=start(.25);q=u*u*(3-2*u);sky((.6,1.0,9),6.,3.,top=(.02,.075,.24),low=(.10,.16,.30),fill=1.0,cs=2.,cloud=.45,warm=(1.,.84,.62));v=.13*(1-close);M=pose(0,0,(0,0,0),spin=.13+.10*u);canopy(P,M,mats,vent=max(v,.001) if v>.002 else 0.,L=4.2,lr=.008,t=sec(u,4),wob=.12+.5*close)
    if v>.01:
        sundisc((.35,.55,16.),.62 if sun else .40,(1.,.80,.50),30. if sun else 14.)
        g=C.glow("빛기둥",(1.,.80,.50),.55 if sun else .30,.05,rim=False);r=3.5*math.sin(v*A0);C.surf("빛기둥",lambda a,b:((r+.7*a)*math.cos(2*PI*b)-.6*a,(r+.7*a)*math.sin(2*PI*b)-.9*a,3.0-7*a),2,40,g,cv=True)
    if sun: C.cam((.25-.5*u,-.9+.3*u,-5.6+1.2*q),(0,.0,2.),20+8*q,roll=.10*u)
    elif close: C.cam((.1,-.35,-.6-.5*u),(0,0,2.6),30,roll=.10+.06*u)
    else: C.cam(tuple(mix((.35,-1.0,-6.6),(.1,-.35,-.6),q)),(0,.0,2.4),mix(20,30,q),roll=-.25+.35*q)
def s_old(u,amp=(20,44),near=False,side=0):
    """막힌 옛 낙하산이 하늘에서 마구 흔들린다"""
    s,P=start(.2);t=sec(u,3.);sky(seed=4.);a=math.radians(mix(*amp,u));M=pose(swing(t,a,2.1,.6),.25*math.sin(t*2.3),(0,0,0));e=canopy(P,M,"old",wob=.55,t=t);basket(P,M,-1.95*3.5,1.25,wave=math.sin(t*9));C.cam(*((tuple(mix((-3.6,-19.5,-5.5),(-1.,-17.5,-7.),u)),(0,0,-2.0),32) if near else (tuple(mix((-5.,-21.5,-3.5),(-1.5,-20.5,-6.),u)),(0,0,-1.8),32)),roll=.10*math.sin(t*2))
def s_rise(u):
    """1797년 파리 공원: 접힌 낙하산과 바구니를 매단 기구가 떠오른다"""
    s,P=start(.35);sky((-7,16,2.6),6.5,5.,low=(.62,.28,.13),cloud=.4);park(P,seed=2,near=12);z=2.6+7.5*max(u,0)**1.25;y=17.;M=Matrix.Translation((.3*math.sin(u*3),y,z+12.4))@Matrix.Rotation(.03*math.sin(u*5),4,"Y");balloon(P,M,4.3);T=M@Matrix.Translation((0,0,-8.4-.2-3.5*.86));canopy(P,T,"old",full=0.,L=1.35,t=u*3);basket(P,T,-1.35*3.5,1.,wave=math.sin(u*14));cords("줄",[[(0,0,-8.3),(0,0,-8.7)]],.05,P["cord"],M)
    rg=np.random.default_rng(6);A=["wave","up","point","wave","down","up","wave","point"]
    for i in range(16): x=-6.3+.82*i+rg.uniform(-.2,.2);yy=rg.uniform(3.4,7.5);person(P,Matrix.Translation((x*(1+.10*yy),yy,0))@Matrix.Rotation(-math.atan2(x,12),4,"Z"),arms=A[i%8],hat=i%3!=1,skirt=i%3==1,sway=math.sin(u*16+i*2),coat=("coat","coat2","coat3")[i%3],s=rg.uniform(.93,1.05))
    haze(.0045,(.30,.15,.085));C.cam((mix(-1.6,-.6,u).item(),-3.2,1.55),(0,17,mix(8.4,13.2,u).item()),27)
def s_cut(u):
    """줄이 끊어진다: 기구는 위로 튀고 바구니는 떨어진다"""
    s,P=start(.2);t=sec(u,2.);sky((6,8,2.),7.,6.);k=max(0.,u-.34)/.66;f=9.5*k**1.9;M=Matrix.Translation((0,0,10.4+3.2*k**1.3));balloon(P,M,4.4);T=Matrix.Translation((0,0,-2.45-f))@Matrix.Rotation(.10*math.sin(k*5),4,"Y");canopy(P,T,"old",full=0.,L=1.35,t=t*2,wob=.25*k,slack=.035*float(sm(0,.5,k)));basket(P,T,-1.35*3.5,1.15,wave=1.);b=float(10.4-8.6)
    if u<.34: cords("줄",[[(0,0,b),(.01*math.sin(u*90),0,1.3),(0,0,.5)]],.045,P["cord"])
    else:
        w=np.linspace(0,1,14);cords("줄",[np.c_[.30*w*np.sin(w*7+k*18),.2*w*np.cos(w*6+k*15),b+3.2*k**1.3-.62*w],np.c_[.28*w*np.sin(w*6-k*16),.2*w*np.sin(w*5+k*12),.45-f+.65*w]],.045,P["cord"])
        if k<.22: rg=np.random.default_rng(2);d=rg.normal(0,1,(90,3));c=B.cloud("보풀",C.mat("보풀",(1.,.72,.35),emit=3.,var=0.));B.setc(c,np.array((0,0,1.15))+d*k*2.4,np.full(90,.016*(1-k/.22)+.001))
    C.cam((-2.3-.5*u,-5.6,-13.2-1.1*u-4.5*k**2),(0,0,float(mix(-4.4,-7.6,k))),24,roll=.10-.22*k);C.light("AREA",(-6,-8,-12),900,(1.,.72,.5),3.,(0,0,-7))
def s_open(u):
    """확 펴지고, 곧 그네처럼 흔들린다"""
    s,P=start(.2);t=sec(u,3.8);sky((6,8,2.4),8.,4.);full=float(sm(.0,.26,u));g=float(sm(.24,.62,u));M=pose(swing(max(0,t-1.0),math.radians(50)*g,2.2),.20*g*math.sin(t*2),(0,0,1.8*(1-full)));canopy(P,M,"old",full=min(1.,full*1.02),wob=.7*(1-abs(2*full-1))+.35,t=t,slack=.035*(1-full)**2);basket(P,M,-1.95*3.5,1.25,wave=math.sin(t*9));q=float(sm(.2,.6,u));C.cam(tuple(mix((-3.,-12.5,-7.5),(-3.0,-23.5,-5.),q)),tuple(mix((0,0,-1.2),(0,0,-1.8),q)),30,roll=.08*math.sin(t*2.8)*g)
def s_down(u):
    """바구니에서 내려다본 공원이 기운다"""
    s,P=start(.35);t=sec(u,1.7);sky((5,-7,5),5.,4.,low=(.35,.22,.16));g=C.mat("들",(.040,.075,.018),.95,var=.25,bump=.3);r=C.mat("길",(.34,.26,.16),.9,var=.1);T=(C.mat("줄기",(.03,.02,.01),.9),C.mat("잎",(.020,.045,.010),.9,var=0.));z=-120;mesh("땅",[(-900,-900,z),(900,-900,z),(900,900,z),(-900,900,z)],[(0,1,2,3)],g)
    for a in np.arange(8)*PI/4: d=np.array((math.cos(a),math.sin(a)));n=np.array((-d[1],d[0]));mesh("길",[(*(d*9+n*2.2),z+.1),(*(d*300+n*2.2),z+.1),(*(d*300-n*2.2),z+.1),(*(d*9-n*2.2),z+.1)],[(0,1,2,3)],r)
    f=np.linspace(0,2*PI,49)
    for a,b in((8,12),(44,48)): mesh("둥근길",[(q*math.cos(x),q*math.sin(x),z+.12) for q in(a,b) for x in f],[(i,i+1,i+50,i+49) for i in range(48)],r)
    rg=np.random.default_rng(3);p=rg.uniform(-150,150,(170,2));k=np.hypot(p[:,0],p[:,1]);aa=np.arctan2(p[:,1],p[:,0])%(PI/4);ok=(k>18)&(np.abs(k-46)>6)&(np.minimum(aa,PI/4-aa)*k>5);p=p[ok];q=np.repeat(np.c_[p,np.full(len(p),z+3.5)],40,0)+rg.normal(0,1,(len(p)*40,3))*(1.9,1.9,1.4);c=B.cloud("나무",T[1]);c.visible_shadow=True;B.setc(c,q,rg.uniform(.5,1.2,len(q)));n=700;a=rg.uniform(0,2*PI,n);rr=12+22*np.sqrt(rg.random(n));w=.35*np.sin(t*7+a*9);c=B.cloud("사람들",C.mat("사람들",(.5,.36,.24),.9,var=0.));c.visible_shadow=True;B.setc(c,np.c_[rr*np.cos(a)+w,rr*np.sin(a),np.full(n,z+1.)],np.full(n,.55))
    for i in range(46): a=rg.uniform(0,2*PI);d=rg.uniform(170,420);w,h=rg.uniform(8,16,2);x,y=d*math.cos(a),d*math.sin(a);C.prism("집",C.rrect(w*2,h*2,.5,1),z,z+rg.uniform(9,16),C.mat("집",(.24,.19,.15) if i%2 else (.12,.13,.16),.8),lambda u_,v,e,x=x,y=y:(x+u_,y+v,e))
    M=Matrix.Translation((0,0,1.2))@Matrix.Rotation(swing(t,.62,1.9,-.5),4,"Y")@Matrix.Rotation(.16*math.sin(t*3),4,"X");basket(P,M@Matrix.Translation((0,.35,1.55)),0,1.25,wave=math.sin(t*9));haze(.0008,(.20,.15,.13));q=M@V((.5,-2.3,2.7));l=M@V((.0,1.0,-1.6));C.cam(tuple(q),tuple(l),21);o=bpy.context.scene.camera;up=M.to_3x3()@V((0,1,0));d=(l-q).normalized();x=d.cross(up).normalized();o.rotation_euler=Matrix((x,x.cross(d),-d)).transposed().to_euler()
def s_crowd(u):
    """구경꾼들: 비명, 주저앉는 사람"""
    s,P=start(.3);t=sec(u,2.4);sky((3,14,2.),7.,5.,low=(.66,.28,.12),cloud=.42);park(P,seed=4,near=14,n=26,gap=9);M=pose(swing(t,.85,2.),0,(-.6,30,20.5));canopy(P,M,"old",wob=.6,t=t,lr=.03);basket(P,M,-1.95*3.5,1.5);rg=np.random.default_rng(9);A=["head","up","mouth","point","up","head","mouth","up","head"]
    for i in range(15):
        x=-3.9+.56*i+rg.uniform(-.1,.1);yy=rg.uniform(3.6,7.0)
        if abs(x-.9)<.85 and yy<5.2: yy=6.2
        person(P,Matrix.Translation((x*(1+.09*yy),yy,.04*abs(math.sin(t*8+i))))@Matrix.Rotation(-math.atan2(x,18)+rg.uniform(-.3,.3),4,"Z"),arms=A[i%9],hat=i%2==0,skirt=i%2==1,sway=math.sin(t*10+i),coat=("coat","coat2","coat3")[i%3],s=rg.uniform(.93,1.05))
    k=float(sm(.15,.75,u));F=Matrix.Translation((1.25,4.0,.0))@Matrix.Rotation(1.05*k,4,"Y")@Matrix.Rotation(-.15*k,4,"X");P["pale"]=C.mat("흰드레스",(.55,.47,.38),.85,var=.06);person(P,F,arms="mouth" if k<.3 else "down",skirt=True,coat="pale");person(P,Matrix.Translation((2.45,4.15,0))@Matrix.Rotation(1.35,4,"Z")@Matrix.Rotation(-.30*k,4,"X"),arms="rein",hat=True,coat="coat3");C.light("AREA",(-3,-2,5),170,(1.,.70,.45),2.,(1,4,.8));haze(.004,(.32,.15,.08));C.cam(tuple(mix((-.9,-3.7,1.75),(.2,-2.9,1.6),u)),(.25,9,float(mix(4.3,3.9,u))),27)
def s_horse(u):
    """말을 타고 공원으로 돌아온다. 사람들이 모자를 흔든다"""
    s,P=start(.3);t=sec(u,3.4);sky((-2.6,16,2.2),7.5,7.,low=(.72,.32,.13),cloud=.4);park(P,seed=5,near=12,n=26,gap=8);w=C.mat("돌기둥",(.30,.25,.19),.85,var=.12,bump=.4,bscale=9);y=11.5-7.2*u;x=.35-.25*u;rider(P,Matrix.Translation((x,y,0))@Matrix.Rotation(PI+.32,4,"Z"),t*1.25,math.sin(t*6))
    for sg in(-1,1): C.prism("기둥",[(-.6,0),(.6,0),(.6,4.6),(-.6,4.6)],-.6,.6,w,lambda a,b,d,sg=sg:(sg*3.9+a,14+d,b),.06);C.surf("기둥공",lambda a,b,sg=sg:(sg*3.9+.5*math.sin(PI*a)*math.cos(2*PI*b),14+.5*math.sin(PI*a)*math.sin(2*PI*b),5.1+.5*math.cos(PI*a)),14,24,w,cv=True)
    rg=np.random.default_rng(4)
    for i in range(14): sg=-1 if i%2 else 1;yy=3.2+i*.72;person(P,Matrix.Translation((sg*(1.95+.10*yy+rg.uniform(0,.5)),yy,0))@Matrix.Rotation(sg*1.2,4,"Z"),arms=("wave","up","wave")[i%3],hat=i%3==0,skirt=i%3==1,sway=math.sin(t*9+i*1.7),coat=("coat","coat2","coat3")[i%3],s=rg.uniform(.93,1.05))
    n=500;q=rg.random((n,3));a=(q[:,0]+t*.4)%1;c=B.cloud("먼지",C.mat("먼지",(.9,.55,.28),emit=.35,var=0.));B.setc(c,np.c_[x+(q[:,1]-.5)*1.6*(1+a),y+.6+2.4*a,.03+.7*a*q[:,2]],.003+.004*q[:,1]);C.light("AREA",(-3,-1.5,4.5),620,(1.,.74,.50),2.,(0,5,1.5));haze(.0045,(.36,.17,.085));C.cam(tuple(mix((-1.3,-2.4,1.25),(-.6,-2.,1.45),u)),(.15,8,float(mix(2.5,2.0,u))),34)
def parts(kind,f,R=3.5,M=None,ghost=3,sz=.034,inside=0.):
    """계산한 공기 알갱이: 오른쪽으로 도는 것은 주황, 왼쪽은 파랑, 나머지는 흐린 흰색"""
    Pz,W,L=flow(kind);f=float(np.clip(f,ghost,len(Pz)-2));i=int(f);k=f-i;D=[(C.mat("공기흰",(.45,.68,.85),emit=.62,var=0.),lambda w:np.abs(w)<=2.2,.55),(C.mat("공기주황",(1.,.27,.03),emit=2.1,var=0.),lambda w:w>2.2,1.),(C.mat("공기파랑",(.05,.38,1.),emit=2.3,var=0.),lambda w:w<-2.2,1.)]
    X=[];Z=[];w0=W[i].copy()
    if inside>0:   # 안에 붙잡힌 공기를 노랗게
        q=Pz[i];r=np.abs(q[:,0]);z=q[:,1];h=.80*(np.cos(np.arcsin(np.clip(r,0,.999)))-math.cos(A0));w0[(r<.985)&(z>-.12)&(z<h-.02)]=99;D[0]=(D[0][0],D[0][1],.55);D[1]=(D[1][0],lambda w:(w>2.2)&(w<90),1.);D.append((C.mat('공기노랑',(1.,.62,.08),emit=.5+2.2*inside,var=0.),lambda w:w>90,.8+.5*inside))
    for g in range(ghost+1):
        a,b=Pz[i-g],Pz[i-g+1];ok=np.abs(b-a).max(1)<.6;p=a+(b-a)*k;p[~ok]=(0,-99);X.append(p);Z.append(np.full(len(p),(1-g/(ghost+1))**.8))
    p=np.vstack(X);z=np.concatenate(Z);w=np.tile(w0,ghost+1);ok=p[:,1]>-90;dy=np.tile(np.random.default_rng(1).normal(0,.035,len(w0)),ghost+1)*R
    for m,c,q in D: j=ok&c(w);o=B.cloud("공기",m);B.setc(o,np.c_[p[j,0]*R,dy[j],p[j,1]*R],sz*q*z[j]*R/3.5);o.matrix_world=M if M is not None else Matrix()
def section(P,M,gaps=(),vent=0.,mats="old",R=3.5,open_=1.,col=(1.,.62,.22),t=0.,load=True):
    """반으로 자른 낙하산: 뒤쪽 반만 남기고 잘린 자리는 빛난다"""
    a=PI*.5*(1-open_);canopy(P,M,mats,R=R,vent=vent,gaps=gaps,clip=(-a if open_<1 else 0.,PI+a),t=t,wob=.06,n=24,cross=False);K=dict(R=R,hr=.80,n=24,full=1.,inv=0.,billow=0.,wob=0.,t=0.);g=C.mat("단면빛",col,emit=1.6*open_+.05,var=0.);b=vent;S=[]
    for x,y in sorted((g_-h,g_+h) for g_,h in gaps if g_-h>vent): S.append((b,x));b=y
    S.append((b,1.));cords("단면",[shape(np.linspace(x,y,max(6,int(60*(y-x)))),np.full(max(6,int(60*(y-x))),f),**K) for x,y in S for f in(0.,PI)],.045*R/3.5,g,M,3)
    if load: (basket(P,M,-1.95*R,1.25) if mats=="old" else jumper(P,M,-1.95*R))
TILT=lambda k,f,a=.26:float(a*np.clip(np.interp(f,np.arange(len(flow(k)[2])),flow(k)[2])/(1.6*flow("막힘")[2].std()+1e-9),-1.3,1.3))
def s_slice(u,kind="막힘",f0=60,rate=24,mode="열기"):
    """반으로 잘라 본 공기. mode 열기: 앞쪽 천이 열린다 / 갇힘: 안으로 다가간다 / 번갈아: 넘치는 쪽 화살표"""
    s,P=start(.2);t=sec(u,3.5);dark();f=f0+t*rate;op=float(sm(.0,.38,u)) if mode=="열기" else 1.;a=TILT(kind,f)*(.5 if mode not in("번갈아","넘침") else 1.);M=pose(a,0,(0,0,0));gp=() if kind!="틈" else ((.25,.062),(.45,.062),(.65,.062),(.85,.062));section(P,M,gp,0. if kind=="막힘" else .07,"old" if kind=="막힘" else "new",open_=op,t=t,load=mode!="갇힘");parts(kind,f,M=M,ghost=3,inside={"열기":op,"갇힘":1.,"넘침":.8,"번갈아":.6}.get(mode,0.))
    if mode=="번갈아":
        L=flow(kind)[2];q=float(np.interp(f,np.arange(len(L)),L)/(1.6*L.std()))
        for sg in(-1,1):
            k=max(0.,sg*q)
            if k>.12: arrow("미는힘",[(sg*x,-.7,z) for x,z in((5.3-1.9*min(1,k)-.2,1.4),(4.9-1.9*min(1,k)-.1,1.4),(4.35-.0*k,1.4))][::1] if 0 else [(-sg*(5.9),-.7,1.5),(-sg*(5.9-.5*k),-.7,1.5),(-sg*(5.9-1.3*k),-.7,1.5)],.13*min(1,k)**.5,C.mat("힘빛",(1.,.10,.03),emit=2.2*min(1,k),var=0.))
    C.cam(*{"열기":(tuple(mix((-6.5,-17.5,2.5),(0,-19.,1.2),op)),(0,0,-.2),32),"갇힘":(tuple(mix((0,-15.,.4),(.4,-9.8,.8),u)),tuple(mix((0,0,.7),(0,0,1.5),u)),32),"넘침":(tuple(mix((-4.2,-11.,1.8),(3.6,-11.,2.4),float(sm(.35,.95,u)))),tuple(mix((-2.0,0,.9),(1.9,0,1.2),float(sm(.35,.95,u)))),32),"번갈아":(tuple(mix((1.6,-14.5,2.6),(-.6,-20.5,2.6),float(sm(0,.35,u)))),(0,0,1.6),32),"샘":(tuple(mix((-2.,-16.5,3.),(1.,-18.5,3.2),u)),(0,0,2.2),32)}[mode])
def cocking(P,M,R=3.9,rim=0.,wob=.12,t=0.,car=True):
    """거꾸로 된 원뿔: 나무 테 셋, 아래로 매단 작은 바구니"""
    canopy(P,M,"cone",R=R,inv=1.,n=20,wob=wob,t=t,rim=rim,L=.95,vent=.10,cross=False,lines=False);K=dict(R=R,hr=.8,n=20,full=1.,inv=1.,billow=0.,wob=wob,t=t,rim=rim);f=np.linspace(0,2*PI,121);cords("테",[shape(np.full(121,q),f,**K) for q in(.12,.55,1.)],.05,P["wood"],M,3);z=-.95*R;a=np.arange(10)*2*PI/10;cords("매단줄",[[tuple(shape(np.array([.55]),np.array([x]),**K)[0]),(0,0,z)] for x in a],.016,P["cord"],M)
    if car: basket(P,M,z,1.15,man=False)
def s_flip(u):
    """둥근 낙하산이 훌렁 뒤집혀 거꾸로 된 우산이 된다"""
    s,P=start(.25);t=sec(u,3.4);sky((6,8,2.4),8.,8.,low=(.34,.18,.14));x=np.clip((u-.42)/.30,0,1);k=float(1-math.exp(-5.5*x)*math.cos(9*x)) if x>0 else -.05*float(sm(.30,.42,u));sw=swing(t,.42*(1-float(sm(.3,.5,u))),2.1)
    M=pose(sw,.38*float(sm(.35,.7,u)) if 0 else 0,(0,0,0));c=min(max(k,0.),1.25);P["old"]=P["old"] if c<.5 else P["cone"];canopy(P,M,"old",inv=c,wob=.35+.9*math.sin(PI*min(1,x))**2,t=t,L=1.95,n=20,vent=0.);basket(P,M,-1.95*3.5,1.25,man=False);C.cam(tuple(mix((-4.6,-17.2,-4.),(-3.6,-17.,2.8),float(sm(.3,.8,u)))),tuple(mix((0,0,-2.6),(0,0,-2.2),u)),31)
def s_cone(u):
    """1837년: 기구 아래 매달린 거꾸로 된 우산"""
    s,P=start(.25);t=sec(u,3.);sky((-8,7,1.8),7.5,9.,low=(.50,.22,.12));M=Matrix.Translation((0,0,13.2));balloon(P,M,5.2);T=Matrix.Translation((.15*math.sin(t),0,0))@Matrix.Rotation(.035*math.sin(t*1.7),4,"Y");cocking(P,T,t=t);cords("줄",[[(0,0,3.2),(3.9*1.0*math.cos(a),3.9*math.sin(a),2.05)] for a in np.arange(10)*PI/5],.02,P["cord"],T);C.cam(tuple(mix((-6.,-15.,3.6),(-2.5,-13.,-3.2),u)),tuple(mix((0,0,2.6),(0,0,-.2),u)),31)
def s_break(u):
    """테가 휘어 찌그러지는 데까지만. 사람은 그리지 않는다"""
    s,P=start(.15);t=sec(u,2.4);sky((-8,7,1.6),6.,9.5,low=(.30,.14,.11),top=(.008,.02,.06));k=float(sm(.12,1.,u));M=pose(.10*math.sin(t*7)*k,.12*k,(0,0,0),pv=.1,R=3.9);cocking(P,M,rim=.95*k,wob=.12+.75*k,t=t*1.7);j=.10*k;C.cam((-5.2+2.2*u+j*math.sin(t*41),-11.5+1.6*u,5.4-1.2*u+j*math.sin(t*37)),(0,0,.4),31,roll=.14*u)
def s_empty(u):
    """빈 하늘에 천 조각 하나"""
    s,P=start(.0);t=sec(u,2.6);sky((-8,9,1.2),4.,11.,low=(.26,.12,.09),top=(.006,.016,.05),cs=1.3,cloud=.5);X=np.linspace(-1,1,26);x,y=np.meshgrid(X,X,indexing="ij");z=.28*np.sin(2.2*x+t*2.4)+.18*np.sin(3.1*y-t*3)+.10*np.sin(4*x+3*y+t*4);Q=1.35*np.stack((x*(1.+.25*np.sin(3*y)+.05*np.sin(19*y)*(np.abs(x)>.9)),y*.8*(1+.06*np.sin(17*x)),z),-1).reshape(-1,3);i=np.arange(25)[:,None];k=np.arange(25)[None];F=np.stack((i*26+k,i*26+k+1,(i+1)*26+k+1,(i+1)*26+k),-1).reshape(-1,4);mesh("조각",Q,F,P["cone"][0],M=Matrix.Translation((-.9+1.5*u,0,1.9-2.6*u))@Matrix.Rotation(.9+t*.5,4,"X")@Matrix.Rotation(t*.6,4,"Y"));C.cam((0,-10,-.8),(0,0,.6+.3*u),32)
def jet(P,M,v,k,t,R=3.5,n=1500,ring=None,h=5.5,seed=3):
    """구멍이나 틈으로 솟는 공기"""
    rg=np.random.default_rng(seed);q=rg.random((n,4));a=(q[:,0]+t*1.15)%1;a=a[:] ;f=2*PI*q[:,1]+.5*a
    if ring is None: r0=R*math.sin(v*A0)*np.sqrt(q[:,2]);X=np.c_[r0*(1+.9*a)*np.cos(f),r0*(1+.9*a)*np.sin(f),R*.80*(math.cos(v*A0)-math.cos(A0))-.5+h*a]
    else: s=ring;r0=R*math.sin(s*A0);z0=R*.80*(math.cos(s*A0)-math.cos(A0));o=h*a;X=np.c_[(r0+o*math.sin(s*A0)*.55)*np.cos(f),(r0+o*math.sin(s*A0)*.55)*np.sin(f),z0+o*(.45+.55*math.cos(s*A0))]
    m=C.mat("솟는공기",(.10,.55,1.),emit=2.6,var=0.);n=n//3;D=[]
    for j in range(n):   # 알갱이마다 지나온 길을 짧게 남긴다
        b=np.linspace(max(0,a[j]-.13),a[j],7);w=.10*np.sin(b*9+j)*b
        if ring is None: rr=R*math.sin(v*A0)*math.sqrt(q[j,2])*(1+1.1*b**1.5);z=R*.80*(math.cos(v*A0)-math.cos(A0))-.5+h*b
        else: rr=r0+h*b*math.sin(ring*A0)*.55;z=z0+h*b*(.45+.55*math.cos(ring*A0))
        ph=2*PI*q[j,1]+.35*b;D.append((np.c_[rr*np.cos(ph)+w,rr*np.sin(ph)+w,z],float(np.minimum(1,a[j]*8)*(1-a[j])**.6*k*(.5+q[j,3]))))
    for lo,hi,r in((.05,.4,.005),(.4,.8,.009),(.8,2.,.013)):
        E=[d for d,s in D if lo<=s<hi]
        if E: cords("솟음",E,r,m,M,0)
def s_pop(u):
    """꼭대기가 팽팽해지다가 뻥 뚫리고 공기가 솟는다"""
    s,P=start(.2);t=sec(u,3.4);sky((5,8,2.6),7.5,4.,top=(.008,.024,.08));b=.56;k=np.clip((u-b)/.10,0,1);v=.17*float(1-math.exp(-4*k)*math.cos(6*k)) if u>b else 0.;pre=float(sm(.10,b,u))*(u<=b);M=pose(.10*math.sin(t*2.6)*(1-k),0,(0,0,0));canopy(P,M,"old",vent=v,wob=.25+.5*pre*(1-k),t=t*1.4,cross=False);basket(P,M,-1.95*3.5,1.25)
    if u<=b: g=C.glow("눌린공기",(.10,.50,1.),.5*pre,.025*pre+.001,rim=False);C.surf("눌림",lambda a,c:tuple(M@V(tuple(shape(np.array([.30*a]),np.array([2*PI*c]),3.5,.8,24,1.,0.,.0,0.,0.)[0]*np.array((1,1,1+.030*pre)))))[:3],8,40,g,cv=True)
    else: jet(P,M,.17,min(1.,(u-b)*12),(u-b)*2.8 if (u-b)<.35 else (u-b)*2.8,n=2600);C.light("POINT",(0,0,3.4),240*float(math.exp(-(u-b)*9))+30,(.45,.75,1.),.3)
    q=float(sm(.05,b,u));w=float(sm(b,1,u));C.cam(tuple(np.array(mix((-7.,-11.,9.),(-2.6,-5.4,8.2),q))*(1-w)+np.array((-4.6,-9.6,9.6))*w),tuple(mix((0,0,.8),(0,0,2.4),q)*(1-w)+np.array((0,0,2.6))*w),32,roll=.02*math.sin(t*30)*pre)
def gauge(cx,cz,r,deg,col,y=-.9,lim=45,num=None,size=1.):
    """기운 각도 눈금"""
    m=C.mat("눈금",(.55,.70,.85),emit=.7,var=0.);h=C.mat("각도",col,emit=1.8,var=0.);d=math.radians(deg);p=lambda a,q:(cx+q*math.sin(a),y,cz-q*math.cos(a));cords("눈금",[[p(math.radians(a),r*.965),p(math.radians(a),r*(1.03 if a%30==0 else 1.))] for a in range(-lim,lim+1,5)]+[[p(a,r) for a in np.linspace(-math.radians(lim),math.radians(lim),60)]],.020,m)
    if deg>.2: F=[];X=[(cx,y+.02,cz)]+[p(a,r) for a in np.linspace(-d,d,40)];g=C.glow("부채",col,.8,.10,rim=False);mesh("부채",X,[(0,i,i+1) for i in range(1,40)],g,smooth=False);cords("각도선",[[p(-d,r*.10),p(-d,r)],[p(d,r*.10),p(d,r)],[p(a,r) for a in np.linspace(-d,d,40)]],.045,h)
    if num: digits(num,(cx,y-.1,cz-r-1.1*size),1.6*size,(1.,.13,.01),.75)
def s_one(u):
    """구멍 하나 있는 사람용 낙하산: 여전히 30도 넘게 흔들린다"""
    s,P=start(.2);t=sec(u,5.4);sky((6,8,3.),7.,12.,top=(.01,.04,.13),low=(.24,.16,.16));k=float(sm(.22,.45,u));a=math.radians(32)*(.35+.65*k);M=pose(swing(t,a,2.4),0,(0,0,0),pv=.35);canopy(P,M,"new",vent=.09,wob=.25,t=t);jumper(P,M,-1.95*3.5);jet(P,M,.09,.8,t*.9,n=500,h=3.5)
    if u>.42: g=float(sm(.42,.55,u));gauge(0,.35*3.5,8.0,32*g,(1.,.22,.03));g>.6 and digits("30°",(6.15,-1.2,-1.3),2.3,(1.,.13,.01),.75)
    q=float(sm(.15,.45,u));C.cam(tuple(mix((-3.5,-11.,8.5),(.9,-24.,-3.),q)),tuple(mix((0,0,1.6),(.9,0,-3.0),q)),31)
def s_big(u):
    """구멍이 너무 크면 제대로 펴지지 않고 흐물거린다"""
    s,P=start(.2);t=sec(u,4.);sky((6,8,3.),7.,12.,top=(.01,.04,.13),low=(.24,.16,.16));v=.09+.47*float(sm(.10,.42,u));k=float(sm(.46,.85,u));M=pose(swing(t,.22,2.4)+.16*k*math.sin(t*5),.12*k,(0,0,0));canopy(P,M,"new",vent=v,full=1-.47*k,wob=.25+1.1*k,t=t*1.5,cross=v<.12);jet(P,M,v,1.,t,n=1800,h=5.);jumper(P,M,-1.95*3.5);C.cam(tuple(mix((-3.2,-11.5,8.2),(-3.,-16.,2.5),float(sm(.3,.8,u)))),tuple(mix((0,0,1.4),(0,0,-1.6),float(sm(.3,.8,u)))),31)
def s_slots(u):
    """작은 틈이 위에서부터 차례로 열린다"""
    s,P=start(.2);t=sec(u,3.2);sky((6,8,3.),7.5,12.,top=(.01,.04,.13),low=(.24,.16,.16));M=pose(swing(t,.20*(1-u),2.4),0,(0,0,0),spin=.25*u);G=[];Q=[]
    for i,(g,h) in enumerate(OG):
        x=np.clip((u-.46-i*.085)/.07,0,1);o=float(1-math.exp(-4*x)*math.cos(6*x)) if x>0 else 0.
        if o>.02: G.append((g,h*o));Q.append((g,x))
    canopy(P,M,"new",vent=.07,gaps=G,wob=.18,t=t);jumper(P,M,-1.95*3.5);jet(P,M,.07,.8,t,n=350,h=2.6)
    for g,x in Q: jet(P,M,0,float(x),t+g,ring=g,n=700,h=2.0,seed=int(g*100))
    C.cam(tuple(mix((-4.2,-12.5,9.2),(-2.6,-9.6,6.6),u)),(0,0,.95),31)
def s_pair(u,ring=False):
    """흔들림 비교: 천 하나짜리 30도 / 틈을 낸 것 3도"""
    s,P=start(.2);t=sec(u,3.);sky((6,8,3.),7.,12.,top=(.01,.04,.13),low=(.24,.16,.16));d=3 if ring else 32;M=pose(swing(t,math.radians(d),2.4),0,(0,0,0),pv=.35);canopy(P,M,"new",vent=.07,gaps=OG if ring else (),wob=.08 if ring else .25,t=t);jumper(P,M,-1.95*3.5);gauge(0,.35*3.5,7.2,d,(.08,1.,.35) if ring else (1.,.22,.03));digits("3°" if ring else "30°",(4.85 if ring else 6.3,-1.2,-1.0 if ring else -1.2),2.5 if ring else 2.6,(.02,.85,.22) if ring else (1.,.13,.01),.75);C.cam((0,-23.,-1.5),(.55,0,-2.45),50)
def sea(P,z,k=.02,col=(.006,.020,.035)):
    m=C.mat("바다",col,.16,var=0.);n=m.node_tree.nodes;l=m.node_tree.links;g=n.new("ShaderNodeNewGeometry");w=n.new("ShaderNodeTexNoise");w.inputs["Scale"].default_value=.32;w.inputs["Detail"].default_value=9;w.inputs["Roughness"].default_value=.62;l.new(g.outputs["Position"],w.inputs["Vector"]);b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=.9;b.inputs["Distance"].default_value=1.3;l.new(w.outputs[0],b.inputs["Height"]);l.new(b.outputs[0],n["Principled BSDF"].inputs["Normal"]);mesh("바다",[(-900,-120,z),(900,-120,z),(900,1500,z),(-900,1500,z)],[(0,1,2,3)],m)
def s_apollo(u):
    """달에서 돌아온 우주선: 틈이 난 낙하산 셋"""
    s,P=start(.25);t=sec(u,4.6);sky((-5,14,2.4),7.5,14.,low=(.55,.26,.14),top=(.010,.040,.13));z=13.-8.6*u;K=V((0,0,z));R=5.2;m=C.mat("캡슐",(.34,.27,.21),.42,metal=.55,var=.25,bump=.25,bscale=14);hs=C.mat("바닥판",(.07,.045,.03),.8,var=.3);w=C.mat("캡슐창",(.02,.03,.04),.06,coat=1.,var=0.);T=Matrix.Translation(K)@Matrix.Rotation(.05*math.sin(t*1.3),4,"Y")@Matrix.Rotation(.42,4,"X")
    pr=[(0,2.05),(.42,2.0),(.55,1.75),(1.95,-.75),(1.98,-.95)];Pp=np.array(pr);u_=np.linspace(0,1,40);rr=np.interp(u_,np.linspace(0,1,5),Pp[:,0]);zz=np.interp(u_,np.linspace(0,1,5),Pp[:,1]);C.surf("캡슐",lambda a,b:tuple(T@V((np.interp(a,u_,rr)*math.cos(2*PI*b),np.interp(a,u_,rr)*math.sin(2*PI*b),np.interp(a,u_,zz)))),40,64,m,cv=True);C.surf("열막이",lambda a,b:tuple(T@V((1.98*math.sin(a*PI/2)*math.cos(2*PI*b),1.98*math.sin(a*PI/2)*math.sin(2*PI*b),-.95-.42*math.cos(a*PI/2)))),12,64,hs,cv=True)
    for q in(-2.0,-1.25): C.surf("창",lambda a,b,q=q:tuple(T@V(((1.26+.02+.10*math.sin(2*PI*b)*a*-.56)*math.cos(q+.12*a*math.cos(2*PI*b)),(1.26+.02+.10*math.sin(2*PI*b)*a*-.56)*math.sin(q+.12*a*math.cos(2*PI*b)),.48+.17*a*math.sin(2*PI*b)))),6,24,w,cv=True)
    top=T@V((0,0,2.0));con=top+V((0,0,3.2));cords("멜빵",[[tuple(top),tuple(con)]],.05,P["wcord"])
    for i,(dx,dy) in enumerate(((-.46,.05),(.46,-.02),(.02,.42))):
        ax=V((dx,dy,1.)).normalized();rot=V((0,0,1)).rotation_difference(ax).to_matrix().to_4x4();M=Matrix.Translation(con)@rot@Matrix.Rotation(.03*math.sin(t*1.5+i*2),4,"Y")@Matrix.Rotation(i*.9,4,"Z")@Matrix.Translation((0,0,2.35*R));canopy(P,M,"new",R=R,vent=.06,gaps=((.16,.012),(.28,.012),(.40,.012),(.52,.012),(.66,.012),(.82,.012)),L=2.35,n=28,wob=.10,t=t+i,lr=.014,check=True)
    sea(P,0.);haze(.0035,(.26,.14,.09));C.cam(tuple(mix((-7.,-31.,5.5),(-3.,-29.,2.6),u)),(0,0,float(mix(z+6.6,z+6.9,u))),31)
def s_sunset(u):
    """노을 속으로 흔들림 없이 똑바로 내려온다"""
    s,P=start(.25);t=sec(u,4.);sky((-.6,20,1.5),6.,16.,low=(.90,.34,.10),top=(.02,.035,.11),fill=.9,cloud=.45);g=C.mat("들",(.020,.022,.012),.95,var=.2,bump=.6,bscale=3);mesh("땅",[(-900,-60,0),(900,-60,0),(900,1500,0),(-900,1500,0)],[(0,1,2,3)],g);T=(C.mat("줄기",(.02,.012,.008),.9),C.mat("잎",(.016,.020,.008),.9,var=0.));rg=np.random.default_rng(8)
    for i in range(16): tree(P,(rg.uniform(-60,60),rg.uniform(70,130),0),rg.uniform(6,10),i,T)
    sundisc((-6,170,13.),8.,(1.,.42,.12),9.);M=pose(.035*math.sin(t*1.3),0,(.4,14,18.5-6.2*u));canopy(P,M,"new",vent=.08,gaps=OG,wob=.07,t=t);jumper(P,M,-1.95*3.5);haze(.0028,(.62,.24,.09));C.cam((float(mix(-.8,.2,u)),-11.,2.1),(0,14,float(mix(12.2,10.4,u))),31)
SH=dict(구멍=(s_vent,.55),메움=(lambda u:s_vent(u,close=max(.001,float(sm(.05,.75,u))),mats=os.environ.get("MEUM") or ("new" if u<.35 else "old")),.45),난리=(s_old,.45),떠오름=(s_rise,.55),끊음=(s_cut,.62),펴짐=(s_open,.75),내려다봄=(s_down,.45),구경꾼=(s_crowd,.7),말=(s_horse,.6),왜=(lambda u:s_old(u,(44,40),True),.3),자름=(s_slice,.7),갇힘=(lambda u:s_slice(u,f0=150,mode="갇힘"),.7),넘침=(lambda u:s_slice(u,f0=50,rate=24.6,mode="넘침"),.7),번갈아=(lambda u:s_slice(u,f0=50+3.65*24.6,rate=24.6,mode="번갈아"),.2),뒤집기=(s_flip,.62),원뿔=(s_cone,.6),부서짐=(s_break,.6),빈하늘=(s_empty,.5),뚫림=(s_pop,.72),한구멍=(s_one,.75),큰구멍=(s_big,.75),틈=(s_slots,.8),샘=(lambda u:s_slice(u,"틈",80,24,"샘"),.6),비교위=(s_pair,.4),비교아래=(lambda u:s_pair(u,True),.4),우주선=(s_apollo,.6),올려다봄=(lambda u:s_vent(u,True),.6),노을=(s_sunset,.6))
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--shots",default=",".join(SH));a.add_argument("--u",type=float);a.add_argument("--size",default="360x640");a.add_argument("--spp",type=int,default=6);a=a.parse_args();os.makedirs(a.out,exist_ok=True)
    for n in a.shots.split(","):
        t=time.time();f,u=SH[n]
        try: f(a.u if a.u is not None else u);t1=time.time();C.render(f"{a.out}/{n}.png",tuple(map(int,a.size.split("x"))),a.spp);print(n,"만들기",round(t1-t,1),"굽기",round(time.time()-t1,1),flush=True)
        except Exception as x: import traceback;print(n,"오류");traceback.print_exc()
if __name__=="__main__": main()
