"""낙하산 편 재료: 천, 낙하산(둥근 것, 구멍, 틈, 뒤집힌 원뿔, 접힘), 사람, 말, 기구, 공원. 단위는 미터"""
import sys,os,math,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
import bpy,clean3d as C,burst_tank as B
from mathutils import Vector as V,Matrix
from functools import lru_cache
PI=math.pi;sm=B.sm;mix=lambda a,b,u:np.array(a,float)*(1-u)+np.array(b,float)*u;A0=1.62
def mesh(name,P,F,mats,idx=None,smooth=True,M=None):
    me=bpy.data.meshes.new(name);P=np.asarray(P,"f4");F=np.asarray(F,"i4");n=F.shape[1];me.vertices.add(len(P));me.vertices.foreach_set("co",P.ravel());me.loops.add(F.size);me.loops.foreach_set("vertex_index",F.ravel());me.polygons.add(len(F));me.polygons.foreach_set("loop_start",np.arange(0,F.size,n,dtype="i4"))
    for m in(mats if isinstance(mats,(list,tuple)) else [mats]): me.materials.append(m)
    if idx is not None: me.polygons.foreach_set("material_index",np.asarray(idx,"i4"))
    me.polygons.foreach_set("use_smooth",np.full(len(F),smooth));me.update();me.validate();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    if M is not None: o.matrix_world=M
    return o
def cords(name,PP,r,m,M=None,res=1):
    """여러 가닥의 줄을 한 물체로"""
    c=bpy.data.curves.new(name,"CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=res
    for P in PP: P=np.asarray(P,"f4");s=c.splines.new("POLY");s.points.add(len(P)-1);s.points.foreach_set("co",np.c_[P,np.ones(len(P))].ravel())
    c.materials.append(m);o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o)
    if M is not None: o.matrix_world=M
    return o
def silk(name,col,tr=.5,rough=.55,stain=.10):
    """햇빛이 비쳐 드는 천: 앞은 천 색, 뒤에서 빛을 받으면 환해진다"""
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();g=n.new("ShaderNodeTexCoord");t=n.new("ShaderNodeTexNoise");t.inputs["Scale"].default_value=.9;t.inputs["Detail"].default_value=8;l.new(g.outputs["Object"],t.inputs["Vector"]);r=n.new("ShaderNodeMapRange");r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=1-stain*2;r.inputs[4].default_value=1+stain*.5;l.new(t.outputs[0],r.inputs[0]);h=n.new("ShaderNodeHueSaturation");h.inputs["Color"].default_value=(*col,1);l.new(r.outputs[0],h.inputs["Value"])
    w=n.new("ShaderNodeTexNoise");w.inputs["Scale"].default_value=5.;w.inputs["Detail"].default_value=5;w.inputs["Distortion"].default_value=1.2;l.new(g.outputs["Object"],w.inputs["Vector"]);b=n.new("ShaderNodeBump");b.inputs["Strength"].default_value=.35;b.inputs["Distance"].default_value=.06;l.new(w.outputs[0],b.inputs["Height"])
    d=n.new("ShaderNodeBsdfDiffuse");q=n.new("ShaderNodeBsdfTranslucent");s=n.new("ShaderNodeBsdfGlossy");s.inputs["Roughness"].default_value=rough;s.inputs[0].default_value=(.8,.8,.8,1);[l.new(h.outputs[0],z.inputs[0]) for z in(d,q)];[l.new(b.outputs[0],z.inputs["Normal"]) for z in(d,q,s)];x=n.new("ShaderNodeMixShader");x.inputs[0].default_value=tr;l.new(d.outputs[0],x.inputs[1]);l.new(q.outputs[0],x.inputs[2]);y=n.new("ShaderNodeMixShader");y.inputs[0].default_value=.05;l.new(x.outputs[0],y.inputs[1]);l.new(s.outputs[0],y.inputs[2]);o=n.new("ShaderNodeOutputMaterial");l.new(y.outputs[0],o.inputs[0]);return m
def pal():
    return dict(old=[silk("옛천",(.80,.70,.52)),silk("옛천2",(.70,.58,.40))],new=[silk("흰천",(.86,.86,.84)),silk("주황천",(.95,.21,.03))],cone=[silk("원뿔천",(.72,.66,.55)),silk("원뿔천2",(.13,.20,.24))],cord=C.mat("줄",(.42,.35,.25),.8,var=0.),seam=C.mat("솔기",(.36,.28,.18),.8,var=0.),wcord=C.mat("흰줄",(.75,.74,.70),.7,var=0.),wick=C.mat("바구니",(.36,.20,.085),.75,var=.12,bump=.8,bscale=26),wood=C.mat("나무테",(.30,.16,.07),.5,var=.1),coat=C.mat("옷",(.045,.05,.07),.85,var=.1),coat2=C.mat("옷2",(.16,.055,.04),.85,var=.1),coat3=C.mat("옷3",(.20,.17,.12),.85,var=.1),skin=C.mat("살",(.55,.33,.22),.6,var=0.),dark=C.mat("모자",(.012,.012,.014),.5,var=0.),horse=C.mat("말",(.10,.045,.02),.42,var=.1))
def pose(ang=0.,side=0.,at=(0,0,0),pv=.4,R=3.5,spin=0.):
    """천 바로 아래를 축으로 기우는 자세"""
    p=V((0,0,pv*R));return Matrix.Translation(V(at)+p)@Matrix.Rotation(ang,4,"Y")@Matrix.Rotation(side,4,"X")@Matrix.Rotation(spin,4,"Z")@Matrix.Translation(-p)
def shape(s,f,R,hr,n,full,inv,billow,wob,t,rim=0.):
    """천의 자리. s 꼭대기 0 -> 가장자리 1, f 둘레 각"""
    a=s*A0;g=np.abs(np.sin(n*f/2))**.75;r=R*np.sin(a)*(1+billow*g*s**.8);z=R*hr*(np.cos(a)-math.cos(A0))+.055*R*g*sm(.72,1,s)
    if inv: ri=R*(.06+.98*s)*(1+.015*g);zi=R*(-.10+.62*s);r=r*(1-inv)+ri*inv;z=z*(1-inv)+zi*inv
    if full<1:
        k=sm(0,1,np.clip(full*1.9-(s)*.9,0,1));fo=.62+.30*np.cos(7*f+1.6*np.sin(3*f+2*s))+.16*np.cos(17*f+2*s);rc=R*(.025+.17*np.sqrt(s)*(1-.45*s)+.035*np.exp(-((s-.93)/.05)**2))*fo;zc=R*(hr+.06-1.38*s);r=r*k+rc*(1-k);z=z*k+zc*(1-k)
    if wob: q=s**1.6;r=r+wob*R*q*(.05*np.sin(5*f+9*t+4*s)+.035*np.sin(11*f-13*t)+.03*np.sin(3*f-6*t));z=z+wob*R*q*(.05*np.sin(4*f-8*t)+.04*np.sin(9*f+11*t+5*s))
    if rim: q=s**2;r=r*(1-rim*q*(.34*np.cos(2*f+.6)+.10*np.cos(5*f)));z=z+R*rim*q*(.36*np.cos(2*f+.6)+.12*np.cos(3*f+1))
    return np.stack((r*np.cos(f),r*np.sin(f),z),-1)
def canopy(P,M,mats="old",R=3.5,hr=.80,n=24,vent=0.,gaps=(),full=1.,inv=0.,billow=.055,wob=0.,t=0.,L=1.95,clip=None,lines=True,seam=True,rim=0.,load=None,lr=.012,nl=None,cross=True,slack=0.,check=False):
    """낙하산 하나. gaps=[(가운데,반너비)...] 고리 틈, clip=(a,b) 남길 둘레. 줄이 모이는 자리를 돌려준다"""
    c=P[mats];m=6;a0,a1=clip or(0,2*PI);nf=int(round(n*m*(a1-a0)/(2*PI)));f=np.linspace(a0,a1,nf+1);E=[max(vent,0)];K=dict(R=R,hr=hr,n=n,full=full,inv=inv,billow=billow,wob=wob,t=t,rim=rim)
    G=[(max(vent,0),None)];cut=sorted((g-h,g+h) for g,h in gaps if h>1e-3 and g+h>vent);S=[];b=max(vent,0)
    for x,y in cut: S.append((b,x));b=y
    S.append((b,1.))
    for j,(x,y) in enumerate(S):
        if y-x<1e-3: continue
        ns=max(4,int((y-x)*46));s=np.linspace(x,y,ns);SS,FF=np.meshgrid(s,f,indexing="ij");Q=shape(SS,FF,**K)
        if gaps: Q=Q+np.stack((np.cos(FF),np.sin(FF),0*FF),-1)*(R*.022*np.sin(PI*(SS-x)/(y-x))[...,None])
        i=np.arange(ns-1)[:,None];k=np.arange(nf)[None];w=nf+1;F=np.stack((i*w+k,i*w+k+1,(i+1)*w+k+1,(i+1)*w+k),-1).reshape(-1,4);ix=((np.broadcast_to(k,(ns-1,nf))//m)+(j if check else 0))%2;mesh("천",Q.reshape(-1,3),F,c,ix.ravel(),M=M)
        for q in(x,y):
            if q>.01: cords("테두리",[shape(np.full(nf+1,q),f,**K)],.010*R/3.5,P["seam"] if mats!="new" else P["wcord"],M)
    fi=np.arange(n)*2*PI/n;fi=fi[(fi>=a0-1e-6)&(fi<=a1+1e-6)];mt=P["seam"] if mats!="new" else P["wcord"]
    if seam: cords("솔기",[shape(np.linspace(max(vent,.004),1,40),np.full(40,q),**K)*(1.002,1.002,1.002) for q in fi],.007*R/3.5,mt,M,0)
    if vent>.01 and cross: cords("구멍줄",[np.stack((shape(np.array([vent]),np.array([q]),**K)[0],shape(np.array([vent]),np.array([q+PI]),**K)[0])) for q in fi if q<PI-1e-6],.006*R/3.5,P["wcord"],M,0)
    z=-L*R;end=np.array((0,0,z))
    if lines:
        e=shape(np.ones(len(fi)),fi,**K);O=[]
        for p in e: u=np.linspace(0,1,10)[:,None];q=p*(1-u)+end*u;h=np.hypot(p[0],p[1])+1e-6;b=slack*R*np.sin(u[:,0]*PI)*(.7+.3*math.sin(p[0]*40+p[1]*23));q[:,0]+=b*p[0]/h;q[:,1]+=b*p[1]/h;O.append(q)   # 무게가 걸리면 곧고, 자유낙하 때만 살짝 바깥으로 불룩(꼬이지 않는다)
        cords("줄",O,lr,P["cord"] if mats!="new" else P["wcord"],M,1)
    return M@V(end)
def basket(P,M,z,s=1.,man=True,wave=0.):
    """버들 바구니와 탄 사람"""
    p=M@Matrix.Translation((0,0,z));f=np.linspace(0,2*PI,49);h=np.linspace(0,1,9);HH,FF=np.meshgrid(h,f,indexing="ij");r=(.42+.10*HH)*s*(1+.02*np.sin(FF*24+HH*40));Q=np.stack((r*np.cos(FF),r*np.sin(FF),(-1.75+.85*HH)*s),-1);i=np.arange(8)[:,None];k=np.arange(48)[None];F=np.stack((i*49+k,i*49+k+1,(i+1)*49+k+1,(i+1)*49+k),-1).reshape(-1,4);mesh("바구니",Q.reshape(-1,3),F,P["wick"],M=p);d=[(.42*s*math.cos(a),.42*s*math.sin(a),-1.74*s) for a in f[:-1]];mesh("바닥",d,[list(range(48))],P["wick"],M=p)
    for zz,rr in((-.90,.525),(-1.32,.475),(-1.74,.43)): cords("테",[[(rr*s*math.cos(a),rr*s*math.sin(a),zz*s) for a in f]],.028*s,P["wood"],p,3)
    cords("바구니줄",[[(0,0,0),(.52*s*math.cos(a),.52*s*math.sin(a),-.9*s)] for a in np.arange(8)*PI/4+.2],.012*s,P["cord"],p)
    if man: person(P,p@Matrix.Translation((0,0,-1.72*s)),arms="hold",hat=True,s=.92*s,sway=wave)
def cap(p,a,b,ra,rb):
    """끝마다 굵기가 다른 막대까지의 거리"""
    a=np.array(a,"f4");b=np.array(b,"f4");d=b-a;h=np.clip(((p-a)@d)/(d@d+1e-9),0,1);return np.linalg.norm(p-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
@lru_cache(None)
def blob(parts,k=.05,v=.035):
    """막대들을 부드럽게 이어 붙여 살 붙은 모양으로"""
    from skimage.measure import marching_cubes as mc
    E=np.array([x for q in parts for x in(q[0],q[1])]);r=max(max(q[2],q[3]) for q in parts)+.08;lo=E.min(0)-r;hi=E.max(0)+r;ax=[np.arange(lo[i],hi[i]+v,v,dtype="f4") for i in range(3)];p=np.stack(np.meshgrid(*ax,indexing="ij"),-1);d=None
    for q in parts:
        e=cap(p,*q)
        if d is None: d=e
        else: h=np.clip(.5+.5*(d-e)/k,0,1);d=d*(1-h)+e*h-k*h*(1-h)
    a,f,_,_=mc(d,0.,spacing=(v,)*3);return a+lo,f
R3=lambda q:tuple(tuple(round(float(x),2) for x in y) if isinstance(y,(tuple,list,np.ndarray)) else y for y in q)
def person(P,M,arms="down",hat=False,skirt=False,s=1.,sway=0.,coat="coat",leg=0.,v=.035):
    """멀리서 보이는 옛날 사람"""
    y=.10+.0;Q=[((-.09,leg*.3,.05),(-.09,0,.85),.06,.10),((.09,-leg*.3,.05),(.09,0,.85),.06,.10),((0,0,.85),(0,0,1.32),.17,.19),((0,0,.60),(0,0,1.0),.20 if not skirt else .30,.17),((0,0,1.42),(0,0,1.50),.06,.06)]
    if skirt: Q[0]=((0,0,.12),(0,0,.95),.36,.16);Q[1]=((0,0,.12),(0,0,.5),.36,.26)
    w=round(sway*5)/5;Ar=dict(down=[((.25,.02,1.03),(.28,-.05,.78))]*2,up=[((.36,-.05,1.62+.06*w),(.30,-.10,1.92+.06*w))]*2,head=[((.38,-.12,1.44),(.12,-.16,1.66))]*2,hold=[((.34,.0,1.36),(.40,0,1.62))]*2,point=[((.25,.02,1.03),(.28,-.05,.78)),((.30,.25,1.52),(.36,.55,1.78))],mouth=[((.27,.12,1.16),(.06,.17,1.55))]*2,wave=[((.25,.02,1.03),(.28,-.05,.78)),((.36,0,1.66),(.34+.12*w,0,1.98))],rein=[((.24,.12,1.10),(.10,.36,1.10))]*2)[arms]
    for sg,(e,h) in zip((-1,1),Ar): Q+= [((sg*.19,0,1.36),(sg*e[0],e[1],e[2]),.065,.052),((sg*e[0],e[1],e[2]),(sg*h[0],h[1],h[2]),.052,.045)]
    a,f=blob(tuple(R3(q) for q in Q),.06,v);M=M@Matrix.Scale(s,4);mesh("사람",a,f[:,::-1],P[coat],M=M);a,f=blob((R3(((0,.01,1.60),(0,.0,1.68),.095,.105)),),.02,.03);mesh("머리",a,f[:,::-1],P["skin"],M=M)
    if hat:
        t=np.linspace(0,2*PI,24)[:-1]
        for r0,r1,z0,z1 in((.21,.21,1.72,1.74),(.115,.125,1.73,1.93)): n=23;X=[(r0*math.cos(a),r0*math.sin(a),z0) for a in t]+[(r1*math.cos(a),r1*math.sin(a),z1) for a in t]+[(0,0,z1)];mesh("모자",X,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],P["dark"],M=M);mesh("모자위",X,[(n+i,n+(i+1)%n,2*n) for i in range(n)],P["dark"],M=M)
    else: a,f=blob((R3(((0,-.02,1.66),(0,-.03,1.73),.105,.10)),),.02,.03);mesh("머리칼",a,f[:,::-1],P["horse"],M=M)
def horse(P,M,ph=0.):
    """걷는 말(앞이 +y). ph 0~1 한 걸음"""
    ph=round(ph*16)/16;Q=[((0,-.55,1.12),(0,.50,1.16),.29,.27),((0,.55,1.25),(0,1.02,1.80),.22,.13),((0,1.02,1.84),(0,1.42,1.56),.125,.065),((0,-.62,1.18),(0,-.55,1.12),.28,.28),((-.05,1.0,1.94),(-.06,.98,2.04),.03,.015),((.05,1.0,1.94),(.06,.98,2.04),.03,.015),((0,-.90,1.28),(0,-1.08,.75),.06,.09),((0,.62,1.50),(0,.98,1.96),.05,.05)]
    for x,y,o in((-.14,.45,0.),(.14,.45,.5),(-.14,-.62,.75),(.14,-.62,.25)):
        a=.42*math.sin(2*PI*(ph+o));l=.26*max(0,math.cos(2*PI*(ph+o)));kn=(x,y+.45*math.sin(a),1.02-.45*math.cos(a));b=a-(1.1*l if y>0 else -.2)-(0 if y>0 else 1.0*l);ft=(x,kn[1]+.52*math.sin(b),max(.06,kn[2]-.52*math.cos(b)));Q+= [((x,y,1.05),kn,.125,.065),(kn,ft,.06,.05)]
    a,f=blob(tuple(R3(q) for q in Q),.10,.04);mesh("말",a,f[:,::-1],P["horse"],M=M)
def rider(P,M,ph,wave=0.):
    horse(P,M,ph);b=.03*math.sin(4*PI*ph);Q=[((-.30,.12,.75),(-.24,.05,1.36),.06,.10),((.30,.12,.75),(.24,.05,1.36),.06,.10),((0,-.02,1.42),(0,.02,1.98),.18,.18),((0,.02,2.08),(0,.02,2.14),.06,.06),((-.19,.02,1.98),(-.26,.22,1.70),.065,.05),((-.26,.22,1.70),(-.08,.50,1.68),.05,.045),((.19,.02,1.98),(.36,.04,2.24),.065,.05),((.36,.04,2.24),(.32+.10*round(wave*4)/4,.04,2.58),.05,.045)]
    a,f=blob(tuple(R3(q) for q in Q),.06,.035);T=M@Matrix.Translation((0,0,b));mesh("탄사람",a,f[:,::-1],P["coat"],M=T);a,f=blob((R3(((0,.03,2.24),(0,.03,2.32),.10,.108)),),.02,.03);mesh("머리",a,f[:,::-1],P["skin"],M=T);a,f=blob((R3(((0,.0,2.30),(0,-.01,2.38),.108,.10)),),.02,.03);mesh("머리칼",a,f[:,::-1],P["horse"],M=T)
    t=np.linspace(0,2*PI,24)[:-1];X=[(.32+.10*wave+.17*math.cos(a),.04+.17*math.sin(a),2.66) for a in t];mesh("든모자",X+[(x,y,z+.03) for x,y,z in X],[(i,(i+1)%23,23+(i+1)%23,23+i) for i in range(23)],P["dark"],M=T);mesh("든모자위",X,[list(range(23))],P["dark"],M=T);C_=[(.32+.10*wave+.10*math.cos(a),.04+.10*math.sin(a),2.68+.16*q) for q in(0,1) for a in t];mesh("든모자통",C_,[(i,(i+1)%23,23+(i+1)%23,23+i) for i in range(23)],P["dark"],M=T);mesh("든모자통위",C_[23:],[list(range(23))],P["dark"],M=T)
def balloon(P,M,R=4.6):
    """옛 기구: 줄무늬 비단, 그물, 아래로 모이는 줄"""
    a=silk("기구천",(.035,.10,.27),.35);b=silk("기구천2",(.86,.62,.22),.35);n=16;f=np.linspace(0,2*PI,n*6+1);s=np.linspace(0,1,40);SS,FF=np.meshgrid(s,f,indexing="ij");z=np.cos(SS*PI);r=R*np.sin(SS*PI)*(1+.10*np.clip(z,-1,0)*-1*-1)*(1+.012*np.abs(np.sin(n*FF/2)));zz=R*z*np.where(z<0,1.18,1.);Q=np.stack((r*np.cos(FF),r*np.sin(FF),zz),-1);i=np.arange(39)[:,None];k=np.arange(n*6)[None];w=n*6+1;F=np.stack((i*w+k,i*w+k+1,(i+1)*w+k+1,(i+1)*w+k),-1).reshape(-1,4);mesh("기구",Q.reshape(-1,3),F,[a,b],((np.broadcast_to(k,(39,n*6))//6)%2).ravel(),M=M)
    N=[];q=np.linspace(.02,.62,26)
    for d in(-1,1):
        for j in range(24): t=j*2*PI/24+d*q*2.2;N.append(np.stack((R*1.012*np.sin(q*PI)*np.cos(t),R*1.012*np.sin(q*PI)*np.sin(t),R*1.012*np.cos(q*PI)*np.where(q>.5,1.18,1.)),-1))
    cords("그물",N,.018,P["cord"],M,0);E=[x[-1] for x in N[:24]];cords("기구줄",[[e,(0,0,-R*1.95)] for e in E],.018,P["cord"],M,0)
def tree(P,at,h,seed,mats):
    rg=np.random.default_rng(seed);T=Matrix.Translation(at);cords("줄기",[[(0,0,0),(.1,0,h*.35),(0,.1,h*.6)]],h*.028,mats[0],T);p=rg.normal(0,1,(26,3));p/=np.linalg.norm(p,axis=1)[:,None];p*=rg.uniform(.25,1,(26,1))**.5;o=B.cloud("잎",mats[1]);o.matrix_world=T;o.visible_shadow=True;q=np.repeat(p*(h*.24,h*.24,h*.30)+(0,0,h*.68),60,0)+rg.normal(0,h*.052,(1560,3));B.setc(o,q,rg.uniform(.012,.030,1560)*h)
def park(P,ground=True,seed=1,near=9,far=60,n=34,gap=6.5,town=True):
    """공원: 잔디, 길, 나무, 멀리 파리 지붕"""
    g=C.mat("잔디",(.035,.050,.018),.95,var=.22,bump=.8,bscale=3.);r=C.mat("길",(.22,.16,.10),.9,var=.12);t=(C.mat("나무줄기",(.035,.022,.015),.9,var=0.),C.mat("나뭇잎",(.030,.045,.014),.9,var=0.));rg=np.random.default_rng(seed)
    mesh("땅",[(-400,-60,0),(400,-60,0),(400,700,0),(-400,700,0)],[(0,1,2,3)],g);mesh("길",[(-3.2,-60,.01),(3.2,-60,.01),(1.8,140,.01),(-1.8,140,.01)],[(0,1,2,3)],r)
    for i in range(n): sd=-1 if i%2 else 1;y=near+(far-near)*(i/n);tree(P,(sd*(gap+rg.uniform(0,2.5)+(i%6)*3.2),y+rg.uniform(-1,1),0),rg.uniform(7,11),i+seed*50,t)
    if town:
        w=C.mat("벽",(.30,.25,.19),.9,var=.1);k=C.mat("지붕",(.055,.065,.085),.5,var=.1);e=C.mat("창빛",(1.,.55,.18),emit=2.2,var=0.);x=-150
        while x<150:
            b=rg.uniform(9,17);h=rg.uniform(11,18);y=rg.uniform(150,175);C.prism("집",[(x,0),(x+b,0),(x+b,h),(x,h)],y,y+12,w,lambda u,v,d:(u,d,v));C.prism("지붕",[(x-.4,h),(x+b+.4,h),(x+b-2.4,h+5),(x+2.4,h+5)],y-.4,y+12,k,lambda u,v,d:(u,d,v));F=[];X=[]
            for a in np.arange(x+1.6,x+b-1.2,2.3):
                for c in np.arange(2.5,h-1,3.4):
                    if rg.random()<.32: j=len(X);X+=[(a,y-.05,c),(a+.9,y-.05,c),(a+.9,y-.05,c+1.6),(a,y-.05,c+1.6)];F.append((j,j+1,j+2,j+3))
            if F: mesh("창",X,F,e)
            x+=b+rg.uniform(-.2,.6)
def sundisc(at,r,col=(1.,.55,.22),e=26.,halo=3.2):
    """눈에 보이는 해와 번짐"""
    o=C.surf("해",lambda a,b:tuple(np.array(at)+r*np.array((math.sin(PI*a)*math.cos(2*PI*b),math.sin(PI*a)*math.sin(2*PI*b),math.cos(PI*a)))),16,32,C.mat("햇빛",col,emit=e,var=0.),cv=True);o.visible_shadow=False;o.visible_diffuse=False;return o
def arrow(name,P,r,m,head=2.6):
    P=np.asarray(P,float);C.tube(name,[tuple(p) for p in P],r,m,3);d=P[-1]-P[-3];d/=np.linalg.norm(d);a=np.cross(d,(0,1,.01));a/=np.linalg.norm(a);b=np.cross(d,a);C.surf(name+"촉",lambda s,t:tuple(P[-1]+d*r*head*2.1*s+r*head*(1-s)*(a*math.cos(2*PI*t)+b*math.sin(2*PI*t))),4,16,m,cv=True)
