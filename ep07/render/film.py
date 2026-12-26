"""기차 지붕 편 화면 합치기. python film.py 나갈폴더 장번호,.. | 시작-끝   (글자 없는 그림)"""
import cv2,numpy as np,sys,os,math,json,glob
W,H,FPS=1080,1920,24;NF=1311;P=os.environ.get("PH",".");sin,cos,pi=math.sin,math.cos,math.pi
rd=lambda f,k=1:cv2.imread(f"{P}/{f}",k).astype("f4");cl=lambda x:min(1,max(0,x))
def ss(x,a=0,b=1): q=cl((x-a)/(b-a));return q*q*(3-2*q)
mx=lambda a,b,k:a+(b-a)*k
grade=lambda x,g=1.,c=1.,t=(0,0,0):((x-128)*c+128)*g+np.array(t,"f4")
def warp(im,M,cub=True,s=1.): return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if s<.6 else (cv2.INTER_CUBIC if cub else cv2.INTER_LINEAR),borderMode=cv2.BORDER_REPLICATE if im.ndim==3 else cv2.BORDER_CONSTANT)
def put(o,S,x,y,s=1.,r=0.,cx=0.,cy=0.,k=1.):
    """S=(그림,비침). (cx,cy)를 화면 (x,y)에"""
    im,a=S[:2];c,n=cos(r)*s,sin(r)*s;M=np.float32([[c,-n,x-c*cx+n*cy],[n,c,y-n*cx-c*cy]]);A=warp(a,M,False,s)[...,None]*k;return o*(1-A)+warp(im,M,True,s)*A
sm=lambda a,e=3,g=.9:cv2.GaussianBlur(cv2.erode(a.astype("f4"),np.ones((e,e))),(0,0),g)
def matte(o,g,man=False,th=24,grow=31,keep=None):
    """사진 질감 그림에서 물체만. 밝은 곳(눈, 널)은 3D 모양 그대로, 사람과 쇠는 배경과 다른 곳만"""
    A3=(g[...,3]>110);bgc=np.median(np.concatenate([o[:12].reshape(-1,3),o[:,:8].reshape(-1,3)]),0);far=cv2.GaussianBlur(np.where(cv2.dilate(A3.astype("u1"),np.ones((grow+20,)*2))[...,None]>0,bgc,o),(0,0),20);d=np.abs(o-far).max(2)
    dyn=(d>th)&(cv2.dilate(A3.astype("u1"),np.ones((grow,grow)))>0)
    if man: m=cv2.morphologyEx(dyn.astype("u1"),cv2.MORPH_CLOSE,np.ones((7,7)));n,l,st,_=cv2.connectedComponentsWithStats(m);m=l==1+np.argmax(st[1:,4]);inv=(~m).astype("u1");n,l,st,_=cv2.connectedComponentsWithStats(inv);m=m|np.isin(l,[i for i in range(1,n) if st[i,4]<120]);return sm(m)
    L=g[...,:3].mean(2);base=A3&((L>105)|(g[...,2]>g[...,0]*1.35));return sm(base|cv2.morphologyEx(dyn.astype("u1"),cv2.MORPH_CLOSE,np.ones((3,3))).astype(bool))
g4=lambda n:cv2.imread(f"{P}/g/{n}.png",-1).astype("f4")
def pad(a,n,m): return a[:n,:m]
_c={}
def once(f):
    def w(*a):
        k=(f.__name__,)+a
        if k not in _c: _c[k]=f(*a)
        return _c[k]
    return w
@once
def LOCO():
    o=rd("o/loco.png");a=sm(g4("loco")[...,3]>110);return grade(o,1.0,1.08),a
@once
def LTEN(): o,a=LOCO();x=int((6.3-.30)*78.14);b=a.copy();b[:,x:]=0;return o,b
@once
def LENG(): o,a=LOCO();x=int((6.3-.30)*78.14);b=a.copy();b[:,:x]=0;return o,b
@once
def LW(big): g=g4("lw_big" if big else "lw_small");return grade(g[...,:3],.95),sm(g[...,3]>100,1,.6)
@once
def CAR():
    o=rd("o/W45.png")[96:544];a=cv2.morphologyEx((g4("wide")[...,3]>110).astype("u1"),cv2.MORPH_CLOSE,np.ones((5,5))).astype("f4");o,a=grade(o,.95,1.12),cv2.GaussianBlur(a,(0,0),.7);a=a[:,340:1006].copy();a[395:]=0;return o[:,340:1006],a
@once
def RUN(i): o=rd(f"o/R{i}.png");return grade(o,1.08,1.05),matte(o,g4(f"R{i}"),True,20)
@once
def MAN(): o=rd("o/M55.png");return grade(o,1.06,1.04),matte(o,g4("man"),True,26,41)
@once
def NEAR():
    C=rd("o/C45.png");c3=g4("cars");A=sm(c3[...,3]>128);A[:700,200:320]=0;w=np.zeros(A.shape,"f4");w[685:738,200:318]=c3[685:738,200:318,3]/255;C=np.where(w[...,None]>.05,c3[...,:3]*1.25+8,C);z=np.zeros_like(A);z[685:800,200:318]=1
    return grade(C.astype("f4"),.98,1.10),np.where(z>0,np.maximum((c3[...,3]>128).astype("f4"),w),A).astype("f4")
@once
def PL(n,man=False):
    o=rd(f"o/{n}.png") if n!="crank" else rd("o/crank21.png");g=g4(n)
    if n=="crank": m=np.zeros(o.shape[:2],"f4");m[730:1020,325:535]=1;m=cv2.GaussianBlur(m,(0,0),6)[...,None]*np.clip((60-cv2.GaussianBlur(o,(0,0),1)[...,:1])/20,0,1)*(o[...,2:]<120);o=o*(1-m)+o.mean(2,keepdims=True)*.8*m;o[1000:,690:]=o[1000:,690:]
    o=o[:g.shape[0],:g.shape[1]];return grade(o,1.02,1.08),matte(o,g,man)
@once
def SPOKE(i): g=g4(f"cw{i}");y,x=np.nonzero(g[...,3]>60);b=(y.min()-3,y.max()+4,x.min()-3,x.max()+4);g=g[b[0]:b[1],b[2]:b[3]];return g[...,:3]*1.15+6,g[...,3]/255,b
@once
def BG(i): return rd("o/bg2.png")[:,:1180] if i==2 else rd("o/bg1.png")[34:742,70:1395]
@once
def SCB(i,s):
    b=BG(i);B=cv2.resize(b,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);return np.hstack([B,B[:,::-1],B[:,:W]])
@once
def SCG(i,s,yl,st=1.9): b=BG(i);w_=b.shape[1];g=b[yl:] if i==2 else b[yl:,int(.17*w_):int(.80*w_)];h=int(g.shape[0]*s*st);G=cv2.resize(np.hstack([g,g[:,::-1]]),(int(g.shape[1]*2*s*1.5),h),interpolation=cv2.INTER_LINEAR);G=np.vstack([G,G[::-1],G,G[::-1]]);return np.hstack([G,G[:,:W+400]])
def scape(i,yl,s,gy,xb,xg,bl):
    """gy: 들판이 시작되는 화면 줄. xb, xg: 먼 풍경과 들판이 흘러간 양(px). bl: 들판 번짐"""
    B=SCB(i,s);w=B.shape[1]-W;x=int(xb)%w;top=gy-int(yl*s);f=np.empty((H,W,3),"f4");o=B[:,x:x+W];y0=max(0,top);src=o[max(0,-top):];n=min(H-y0,len(src));f[y0:y0+n]=src[:n]
    if y0: q=cv2.GaussianBlur(cv2.resize(o[:50],(W,y0+2))[::-1],(0,0),12);f[:y0]=q[:y0]
    if y0+n<H: f[y0+n:]=f[y0+n-1]
    G=SCG(i,s,yl,1.9 if BG(i).shape[0]-yl>150 else 4.2);w=G.shape[1]-W-400;x=int(xg)%w;k=max(1,int(bl));g=G[:H-gy,x:x+W+k];g=cv2.blur(g,(k,1))[:,k//2:k//2+W] if k>1 else g[:,:W];e=np.clip(np.arange(len(g))/50.,0,1)[:,None,None].astype("f4");f[gy:gy+len(g)]=f[gy:gy+len(g)]*(1-e)+g*e;return f
_r=np.random.default_rng(7);FL=[(_r.uniform(0,1),_r.uniform(0,1),_r.uniform(.4,1.)) for _ in range(420)]
def snow(o,t,v,big,n=150,al=.75):
    l=np.zeros((H,W),"f4")
    for x,y,z in FL[:n]:
        s=z*z*v;X=(x*1300-s*t)%1300-110;Y=(y*2000+260*z*t+20*sin(t*3+x*20))%2000-40;L=max(1.5,s/FPS*.6);cv2.line(l,(int(X*8),int(Y*8)),(int((X+L)*8),int((Y-L*.12)*8)),.30+.45*z,max(1,int(big*z*z)),cv2.LINE_AA,3)
    l=cv2.GaussianBlur(l,(0,0),1.3)[...,None]*al;return o*(1-l)+np.array([238,238,236.],"f4")*l
def snowz(o,t,vx,vy,n=170,sp=1.5):      # 앞에서 날아오는 눈
    l=np.zeros((H,W),"f4")
    for i,(x,y,z) in enumerate(FL[:n]):
        d=(1-((t*sp*z+y)%1))*9+.35;a=x*2*pi+i;R=260*(.6+z*1.8);p=lambda d:(vx+R*cos(a)*1.6/d,vy+R*sin(a)*1.6/d);A,B=p(d),p(d+.16*sp);cv2.line(l,tuple(int(v*8) for v in A),tuple(int(v*8) for v in B),.55,max(1,min(9,int(3.6/d))),cv2.LINE_AA,3)
    l=cv2.GaussianBlur(l,(0,0),1.4)[...,None]*.8;return o*(1-l)+np.array([240,240,238.],"f4")*l
def puffs(o,L,col,k=1.,tex=0.):
    """L: (x,y,반지름,진하기). 연기, 눈가루, 새는 공기"""
    q=6;d=np.zeros((H//q,W//q),"f4")
    for x,y,r,a in L:
        if a<=.01 or not(-r*2<x<W+r*2): continue
        c=np.zeros_like(d);cv2.circle(c,(int(x/q),int(y/q)),max(1,int(r/q)),1.,-1);g=max(1.,r/q*.42);b0=max(0,int((y-r*2.6)/q));b1=int((y+r*2.6)/q)+1;c[b0:b1]=cv2.GaussianBlur(c[b0:b1],(0,0),g) if c[b0:b1].size else 0;d=1-(1-d)*(1-np.clip(c*a,0,1))
    A=cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC)[...,None].clip(0,1)*k;sh=cv2.resize(cv2.GaussianBlur(d,(0,0),3)-cv2.GaussianBlur(np.roll(d,5,0),(0,0),3),(W,H))[...,None];return o*(1-A)+(np.array(col,"f4")+sh*60)*A
def smoke(o,x,y,t,v,s=1.,n=16,col=(92,90,90),al=.5,life=1.3):     # 굴뚝 연기: v 로 뒤로 밀림
    L=[]
    for i in range(n): a=((t/life+i/n)%1)*life;e=a/life;j=i*2.4+int(t/life+i/n)*1.7;L.append((x-v*a*.75+18*s*sin(j)*e,y-150*s*e**.6+16*s*cos(j*1.3)*e,(16+88*e)*s,al*(1-e)**1.2*min(1,e*12)))
    return puffs(o,L,col)
def sparks(o,x,y,t,n=26,dx=-1,s=1.,seed=0,pw=1.):
    r=np.random.default_rng(int(t*FPS)*7+seed);l=np.zeros((H,W),"f4")
    for _ in range(n): a=r.uniform(0,1);an=r.uniform(.05,.75);R=r.uniform(15,190)*s*a**.5;X=x+dx*R*cos(an);Y=y-R*sin(an)+60*s*a*a;L=r.uniform(8,30)*s;cv2.line(l,(int(X*8),int(Y*8)),(int((X+dx*L*cos(an))*8),int((Y-L*sin(an)*(1-1.6*a))*8)),float(r.uniform(.5,1)),max(1,int(3*s)),cv2.LINE_AA,3)
    g=cv2.GaussianBlur(cv2.resize(l,(W//4,H//4)),(0,0),5);g=cv2.resize(g,(W,H))[...,None];return o+(l[...,None]*np.array([120,215,255.],"f4")+g*np.array([20,120,255.],"f4")*2.2)*pw
def view(o,z=1.,cx=540,cy=960,dx=0,dy=0,r=0):
    c,n=cos(r)*z,sin(r)*z;return cv2.warpAffine(o,np.float32([[c,-n,cx+dx-c*cx+n*cy],[n,c,cy+dy-n*cx-c*cy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
haze=lambda o,y,w,k,c=(206,203,199.):(lambda h:o*(1-h)+np.array(c,"f4")*h)((np.exp(-((np.arange(H)-y)/w)**2)[:,None,None]*k).astype("f4"))
# ---- 옆에서 본 세계(미터)
def track(o,yr,k):
    sd=np.zeros((H,1),"f4");sd[yr-int(.35*k):yr+int(.25*k)]=1;sd=cv2.GaussianBlur(sd,(1,0) if 0 else (0,0),18)[...,None][:,:1];o=o*(1-.6*sd);o[yr-2:yr+max(5,int(.10*k))]=(62,64,70);return o
def dloco(o,X0,cx,k,yr,dist,parts="both",rot=0.,dy=0.,piv=None,cr=0.):
    s=k/78.14;sx=lambda X:540+(X-cx)*k
    for nm,S in(("ten",LTEN()),("eng",LENG())):
        if parts not in("both",nm): continue
        px,pz=(0,0) if piv is None else piv;Z=lambda X,z:(sx(X0+px)+((X-px)*cos(rot)+(z-pz)*sin(rot))*k,yr+dy-pz*k-((z-pz)*cos(rot)-(X-px)*sin(rot))*k)
        o=put(o,S,sx(X0+px),yr+dy-pz*k,s,rot,(px+6.3)*78.14,414-pz*78.14)
        for X,z,R,b in(((-3.9,.45,.45,0),(-3.0,.45,.45,0),(-1.8,.45,.45,0),(-.9,.45,.45,0)) if nm=="ten" else ((2.55,.88,.88,1),(4.55,.88,.88,1),(7.0,.42,.42,0),(8.3,.42,.42,0))):
            x,y=Z(X,z);o=put(o,LW(b),x,y,k*2*R*1.06/256,rot+dist/R,128,128)
    return o
def dcar(o,Xl,cx,k,yr,dist,dy=0.,rot=0.):
    s=k/58.2;x=540+(Xl-cx)*k;S=CAR();o=put(o,S,x+306*s,yr+dy,s,rot,26+306,376)
    for u in(58,146,466,553): o=put(o,LW(0),x+u*s+ (rot*24*s),yr+dy-24*s-rot*-(u-306)*s,k*.84*1.06/256,rot+dist/.42,128,128)
    return o
def rock(t,a=1.): return a*(2.2*sin(t*23)+1.2*sin(t*41))
# ---- 장면들. t = 전체 시각
def s0a(t):
    q=t/1.72;sh=3*sin(t*41)+2*sin(t*67);zm=1.03+.10*q;o=scape(2,640,1.95,918,300*t+180,1500*t,56);o=put(o,NEAR(),540+sh*.4,960+sh-0,1920/1344*zm,0,384,672);u=.20+.62*q;x=350+360*u;y=842-95*4*u*(1-u)+40*u
    return snow(put(o,MAN(),540+(x-540)*zm,960+(y-960)*zm,.92*zm,-.10+.22*u,455,410),t,1500,7)
def runside(t,S,wx,xm,yt,v,sn,big,n,hz=.72):
    """지붕 위를 달린다. wx: 칸 위에서 사람 자리(m), xm: 화면에서 사람 자리"""
    k=58.2*S;D=11.55;o=scape(1,618,2.05,1226+(yt-1050),110*t,v*t,v/FPS*.9);o=haze(o,930+(yt-1050),230,hz);b=rock(t);yr=int(yt+(376-147)*S);o=track(o,yr,k)
    for j in range(-2,3): o=dcar(o,xm/k-(wx%D)+j*D,540/k,k,yr,v/k*t*.55,b)
    g=((wx%D)-11.03)/1.45;g2=((wx%D)+.52)/1.45;g=min((g,g2),key=abs);hop=.55*(1-g*g) if abs(g)<1 else 0;f=RUN(2 if hop else int(t*11.5)%8);o=put(o,f,xm,yt+b-hop*k,k/246,0,320,588);return snow(o,t,sn,big,n)
def s0b(t): q=(t-1.72)/2.28;return runside(t,2.25,7.4+(t-1.72)*4.3,300+470*q,1050,900,1000,4,150)
@once
def FWD(s): return cv2.resize(rd("o/fwd.png"),None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
def fwd(t,vx,vy,s=2.0,sp=1.3):
    F=FWD(s);h,w=F.shape[:2];px,py=.475*w,.50*h;o=np.zeros((H,W,3),"f4");b=warp(F,np.float32([[1,0,vx-px],[0,1,vy-py]]),False)
    for j in(0,1):
        p=(t*sp+j*.5)%1;z=1+.55*p;a=1-abs(2*p-1);y=0
        for e in(0,.03,.06): zz=z*(1+e);y=y+warp(F,np.float32([[zz,0,vx-zz*px],[0,zz,vy-zz*py]]),False)/3
        o+=y*a
    r=np.clip((np.arange(H)-vy-20)/160.,0,1)[:,None,None].astype("f4");return b*(1-r)+o*r
WHL=[(.5818,.7261,4.3),(.6292,.3928,15.36),(.637,.3385,26.42),(.6401,.3162,37.47),(.6418,.3041,48.53)]
def s1a(t):
    q=t-4.0;VX,VY=.646*W,.272*H;o=fwd(t,VX,VY,1.95);o=haze(o,VY,120,.55);o=put(o,PL("roof"),0,0,W/768,0,0,0)
    for i,(x,y,d) in enumerate(WHL):       # 칸마다 하나씩 반짝
        a=t-(4.52+.24*i)
        if a<0: continue
        r=.255/d*30/36*H*1.45;p=1+.8*math.exp(-a*9);l=np.zeros((H,W),"f4");cv2.ellipse(l,(int(x*W*8),int(y*H*8)),(int(max(16,r)*p*8),int(max(9,r*.46)*p*8)),0,0,360,1.,max(3,int(r*.09)),cv2.LINE_AA,3);g=cv2.resize(cv2.GaussianBlur(cv2.resize(l,(W//4,H//4)),(0,0),4),(W,H));k=min(1,a*12);o=o*(1-l[...,None]*k)+np.array([80,214,255.],"f4")*l[...,None]*k+g[...,None]*np.array([30,130,190.],"f4")*k*1.4
    o=snowz(o,t,VX,VY,120,1.1);return view(o,1.02+.13*ss(q,0,2.3),VX,VY+260,rock(t,.7),rock(t+.3,1.))
@once
def HERO(): return grade(rd("o/hero.png"),1.0,1.05)
def s1b(t):
    q=t-6.28;z=1.42+.16*ss(q,0,1.);ox=max(1080-768*z,min(0,560-448*z));o=warp(HERO(),np.float32([[z,0,ox],[0,z,1180-800*z]]));e=cl((t-6.32)/.12);x,y=ox+395*z,1180+(655-800)*z
    L=[]
    for i in range(26):
        a=((t*2.1+i/26)%1);j=i*2.39;L.append((x+(-60+ 210*sin(j)*.35)*a*2.0,y-430*a**.75,(14+120*a),.85*(1-a)**1.1*e))
    o=puffs(o,L,(244,244,242));return snow(view(o,1,540,960,4*sin(t*70)*e,3*sin(t*83)*e),t,420,5,120)
def s1c(t):
    q=t-7.2;w=max(0,t-7.35);an=w*2.2+.35*sin(w*5.2);o=scape(2,640,1.95,1010,260*t,1300*t,48);S=PL("crank");s=W/768;o=put(o,S,0,0,s)
    im,a,b=SPOKE(int(an/(pi/30))%10);o=put(o,(im,a),b[2]*s,b[0]*s,s);b_=None
    # 두 손은 바퀴 위로 다시
    m=np.zeros(S[1].shape,"f4");cv2.ellipse(m,(int(.455*768),int(.555*1344)),(26,22),0,0,360,1.,-1);cv2.ellipse(m,(int(.632*768),int(.552*1344)),(24,20),0,0,360,1.,-1);d=S[0];skin=((d[...,2]>d[...,0]*1.22)&(d[...,2]>70)|(d.mean(2)<34)).astype("f4");o=put(o,(d,cv2.GaussianBlur(m*skin,(0,0),1.)*S[1]),0,0,s)
    r=.016*sin(w*5.2);return snow(view(o,1.05+.15*ss(q,0,1.9),560,430,rock(t,.8)+7*sin(w*5.2),62+rock(t+.4,.9),r),t,1300,7)
def s2a(t): q=t-10.12;return runside(t,2.95,1.2+q*4.4,430+150*q,1075,1500,1900,8,420,.80)
@once
def LIE():
    o=rd("o/roofman2.png")[:921,:921];return grade(o,1.05,1.05),matte(o,g4("roofman2"),True,22,41)
def s2b(t):
    s=W/768;VX,VY,f=.5765*W,.424*H,1387.;TP=12.98;d=(TP-t)*15.;o=fwd(t,VX,VY,1.95,1.6);o=haze(o,VY,110,.5)
    if d>.35:
        for e in((0,) if d>7 else (0,.25,.5)):
            D=max(.3,d+e);S=PL("bridge");q=put(o,S,VX+f*(-.42)/D*1.,VY+f*(4.95-5.15)/D,f/D/60,0,576,297.7);acc=q if e==0 else acc+q
        o=acc/(1 if d>7 else 3)
    o=put(o,PL("roof2"),0,0,s);o=put(o,LIE(),.25*W,.505*H,s/3);dk=math.exp(-((t-TP)/.075)**2)*.88+.30*math.exp(-((t-TP+.12)/.10)**2);o=o*(1-dk)+np.array([20,19,20.],"f4")*dk;j=14*math.exp(-abs(t-TP)*7)
    o=snowz(o,t,VX,VY,170,1.7);return view(o,1.03+.05*ss(t,11.2,13.6),VX,VY+200,rock(t)+j*sin(t*90),rock(t+.2)+j*cos(t*77))
def s3(t):
    q=t-13.66;v=10.;T1,T2=.45,1.70;tr=min(q,T2)-T1;x=v*q if q<T1 else v*T1+v*tr-v*tr*tr/(2*(T2-T1));HT=(2.55,2.98,3.40);push=sum(1.05*(1-math.exp(-max(0,q-h)*5)) for h in HT);X=x+push;c=ss(q,1.55,2.45);k=mx(84,47,c);cx=x+mx(3.2,-12.2,c)+1.0*ss(q,2.6,4.1);yr=1330
    imp=max([math.exp(-(q-h)*7) if q>=h else 0 for h in HT]);vv=max(0,v*(1-cl((q-T1)/(T2-T1))));o=scape(1,618,2.05,1225,cx*14+300,cx*k,vv*k/FPS*.8);o=haze(o,1035,230,.60);o=track(o,yr,k);sp=X-5.75-10.5;car=[]
    for i,h in enumerate(HT):
        base=sp-i*11.65;off=0 if q>=h else -(h-q)*8.5;lift=30*math.exp(-(q-h)*5)*abs(sin((q-h)*16)) if q>=h else 0;car.append((base+off,lift,(q-h)))
    for i,(xx,l,a) in enumerate(car): o=dcar(o,xx,cx,k,yr,xx,-l+rock(t+i,.6),-.045*math.exp(-max(0,a)*4)*abs(sin(a*13)) if a>0 else 0)
    o=dloco(o,X,cx,k,yr,X,dy=rock(t,.4)*(q<T2));sx=lambda z:540+(z-cx)*k;o=smoke(o,sx(X+7.75),yr-4.95*k,t,vv*k,k/60,18,al=.55)
    if T1<q<T2: 
        for z in(2.55,4.55,8.3): o=sparks(o,sx(X+z)-10,yr-4,t,18,-1,.8,int(z*9))
    for i,h in enumerate(HT):
        a=q-h
        if 0<=a<.9: xj=sx(sp-i*11.65+10.5+.55);o=sparks(o,xj,yr-1.0*k,t,int(90*math.exp(-a*7)),(-1,1)[int(t*FPS)%2],1.6,i);o=puffs(o,[(xj+u*(30+230*a**.6),yr-.8*k-w*80*a**.6,24+80*a,.60*math.exp(-a*3.2)) for u in(-1,-.4,.3,1) for w in(0,1,2.2)],(236,235,233))
    o=snow(o,t,700,4,150);return view(o,1.05,540,1150,24*imp*sin(t*88),16*imp*cos(t*71))
# ---- 원리 장면(3D) 얹기
_v={}
def part(f):
    for p in _v.get("L") or _v.setdefault("L",[(int(os.path.basename(x)[:4]),int(os.path.basename(x)[5:9]),x) for x in sorted(glob.glob(f"{P}/parts/*.json")) if not x.endswith("1030_1088.json")][::-1]):
        if p[0]<=f<p[1]: break
    else: return None
    b=p[2][:-5]
    if _v.get("b")!=b: _v.update(b=b,c=cv2.VideoCapture(b+"_c.mp4"),m=cv2.VideoCapture(b+"_m.mp4"),n=p[0],J=json.load(open(p[2])))
    if _v["n"]!=f:
        if f<_v["n"] or f-_v["n"]>12: _v["c"].set(1,f-p[0]);_v["m"].set(1,f-p[0]);_v["n"]=f
        while _v["n"]<f: _v["c"].grab();_v["m"].grab();_v["n"]+=1
    c=_v["c"].read()[1];m=_v["m"].read()[1];_v["n"]+=1;r=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC).astype("f4");return r(c),r(m)[...,:1].clip(0,255)/255,_v["J"][str(f)]
def d3(t):
    f=int(round(t*FPS-.5));R=part(f)
    if R is None: return np.full((H,W,3),120.,"f4")
    c,m,J=R;gy=int(min(1500,max(700,J["gnd"])))+6;o=scape(1,618,2.0,gy,J["dist"]*26+ (0 if t<28.75 else 700),J["dist"]*200,2);o=cv2.GaussianBlur(o,(0,0),3.2);o=haze(o,gy-150,260,.45);o=o*(1-m)+c
    if "burst" in J:
        x,y,s,a=J["burst"]
        if a>0:
            L=[]
            for i in range(30):
                b=a-i*.055
                if 0<b<.85: j=i*2.4;sg=(-1,1)[i%2];L.append((x+sg*(30+260*b**.6)*(.6+.4*abs(sin(j))),y+20+(150*sin(j*1.7))*b+120*b*b,30+150*b**.7,.95*math.exp(-b*2.6)*max(0,1-a*.35)))
            o=puffs(o,L,(250,196,138));kk=max(0,1-a*.5);l=np.zeros((H,W),"f4");r_=np.random.default_rng(f*3+1)
            for i in range(int(90*kk)):      # 뿜어 나오는 줄기
                sg=(-1,1)[i%2];an=r_.uniform(.15,1.25);d_=r_.uniform(10,330)*(.5+.5*kk);le=r_.uniform(30,110);X=x+sg*(26+d_*cos(an));Y=y+30+d_*sin(an);cv2.line(l,(int(X*8),int(Y*8)),(int((X+sg*le*cos(an))*8),int((Y+le*sin(an))*8)),float((1-d_/360)*r_.uniform(.4,1)),int(r_.integers(2,7)),cv2.LINE_AA,3)
            l=cv2.GaussianBlur(l,(0,0),2.2)[...,None]*.9*kk;o=o*(1-l)+np.array([255,226,190.],"f4")*l
            if a<.12: o=sparks(o,x,y,t,50,(-1,1)[f%2],1.6)
    if J["s"]>.45 and _v["J"].get(str(f+1),J)["dist"]-J["dist"]>.012:
        for x,y,s in J["wheel"]:
            if -50<x<W+50: o=sparks(o,x,y+.2*s,t,14,1 if x<540 else -1,s/330,int(x))
    o=snow(o,t,500 if t>40 and J["dist"]==0 else 900,4,110,.6);z=1+.16*ss(t,22.6,24.6) if t<24.27 else 1.;return view(o,z,380,1120) if z>1 else o
def s6a(t):
    q=t-28.75;v=15.;X=v*q;z=ss(q,.6,2.4);k=82;cx=X+2.9;yr=1320;o=scape(2,640,1.95,1215,330*t,v*k*q,60);o=haze(o,1040,220,.45);o=track(o,yr,k);o=dloco(o,X,cx,k,yr,X,dy=rock(t,1.3));o=smoke(o,540+(7.75-2.9)*k,yr-4.95*k,t,900,1.2,26,al=.62,life=1.0);o=snow(o,t,1500,6,170);return view(o,1.04+.34*z,600,1240,rock(t,1.),rock(t+.3,1.4))
@once
def STA():
    o,a=PL("station");o=grade(cv2.GaussianBlur(o,(0,0),.5),.93,1.12);b=a.copy();r=np.random.default_rng(2);Y=np.arange(196,522);bite=(46+18*np.interp(Y,np.linspace(196,522,24),r.uniform(-1,1,24))+10*np.interp(Y,np.linspace(196,522,60),r.uniform(-1,1,60)))*np.interp(Y,[196,250,500,522],[.1,1,1,.6])
    for y,w in zip(Y,bite): b[y,int(756-w):762]=0
    return o,a,cv2.GaussianBlur(b,(0,0),.8)
@once
def RIV(): b=grade(rd("o/river.png"),.98,.92);g=b.mean(2,keepdims=True);b=g*.62+b*.38;return b*np.array([1.03,1.0,.97],"f4")
@once
def WAT(): return grade(rd("o/water.png"),1.25,.95,(18,16,12))
@once
def CHIP():
    o=STA()[0];r=np.random.default_rng(3);L=[]
    for i in range(24):
        w=int(r.integers(7,22));h=int(r.integers(40,170));x=int(r.integers(300,560));y=int(r.integers(330,500-min(h,150)));c=cv2.resize(o[y:y+min(h,150),x:x+w],(w*3,h*3),interpolation=cv2.INTER_CUBIC)
        if i%3==0: g=c.mean(2,keepdims=True);c=g*np.array([.72,.92,1.12],"f4")*1.25
        c=c*r.uniform(.6,1.15);a=np.ones(c.shape[:2],"f4")
        for e in(0,1):       # 부러진 끝
            n=np.interp(np.arange(w*3),np.linspace(0,w*3,7),r.uniform(0,34,7)).astype(int)
            for q in range(w*3): a[(slice(0,n[q]) if e==0 else slice(h*3-n[q],None)),q]=0
        a=cv2.copyMakeBorder(a,3,3,3,3,cv2.BORDER_CONSTANT,value=0.);c=cv2.copyMakeBorder(c,3,3,3,3,cv2.BORDER_REPLICATE);L.append((c.astype("f4"),cv2.GaussianBlur(a,(0,0),1.)))
    return L
_d=np.random.default_rng(11);DEB=[(_d.uniform(.2,4.8),_d.uniform(3,21),_d.uniform(-1,9),_d.uniform(.10,.34),_d.uniform(.5,3.2),_d.uniform(0,6),_d.uniform(-11,11),[(52,66,128),(44,56,108),(66,84,142),(60,78,98),(150,150,150)][_d.integers(0,5)],_d.uniform(0,.12)) for _ in range(150)]
def s6b(t):
    q=t-31.2;TB=.95;k=66.;cx=mx(-3.2,9.6,ss(q,.60,2.35));z0=900;yr=1130;wl=yr+int(3.35*k);sx=lambda X:540+(X-cx)*k
    R=RIV();s=2.05;w=R.shape[1]*s;o=warp(R,np.float32([[s,0,-(cx+8)*k*.18-250],[0,s,wl-70-.615*768*s]]),True)
    b=q-TB;X0=-9.8+(15.*b if b<0 else 15.*b-2.3*b*b) ;rot=0;dy=0;piv=None;rmb=ss(q,.05,.9)*(b<0);sh=16*math.exp(-max(0,b)*4)*(b>=0)+3.5*rmb
    TT=1.02
    if b>TT: e=b-TT;rot=min(1.02,1.75*e*e);piv=(4.2,0);dy=k*(4.9*max(0,e-.18)**2*1.15);X0=min(X0,-9.8+15*TT-2.3*TT*TT+7.*e-2.6*e*e)
    tx=min(X0,-9.8+15*1.0-2.3+0.55*(1-math.exp(-max(0,b-1.0)*4)));sink=max(0,b-TT-.72);dy+=0
    if b>=0 or True: o=dloco(o,tx,cx,k,yr,tx,"ten");o=dloco(o,X0,cx,k,yr,X0*(1 if b<TT else 1),"eng",rot,min(dy,k*3.3+k*.55*(1-math.exp(-sink*2))),piv)
    im,a0,a1=STA();vib=1.6*sin(t*95)*rmb;o=put(o,(im,a1 if b>=0 else a0),sx(0)+vib,yr+vib*.6,k/52.5,0,756,520)
    if 0<=b<1.6: o=puffs(o,[(sx(.3+u*5.5*(1-math.exp(-b*3))),yr-k*(.6+w_*(1.0+.9*b)),50+190*b**.7,.72*math.exp(-b*2.1)) for u in(0,.25,.5,.8,1.) for w_ in(0,1,2.1,3.3)],(178,186,196))
    if b>=0:
        for di,(z,vx,vz,h,l,p,wv,col,dl) in enumerate(DEB):
            a=b-dl
            if a<=0: continue
            X=.1+vx*a*(1-.12*a);Z=z+vz*a-4.9*a*a;lim=0.05 if X<11.3 else -3.4
            if Z<lim:
                if lim<0: continue
                Z=lim;wv*=.0;X=min(X,.1+vx*.9)
            f=CHIP()[di%24];hh,ww=f[0].shape[:2];sc=k*(l*.62 if di%3 else .35)/hh;sq=.35+.65*abs(cos(p*2+wv*a*1.3));x,y=sx(X),yr-Z*k
            if not(-90<x<W+90): continue
            c_=p+wv*a;cc,sn=cos(c_)*sc,sin(c_)*sc;M=np.float32([[cc*sq,-sn,0],[sn*sq,cc,0]]);R_=int(max(hh,ww)*sc*.62)+4;x0,x1,y0,y1=max(0,int(x-R_)),min(W,int(x+R_)),max(0,int(y-R_)),min(H,int(y+R_))
            if x1-x0<2 or y1-y0<2: continue
            M[0,2]=x-x0-M[0,0]*ww/2-M[0,1]*hh/2;M[1,2]=y-y0-M[1,0]*ww/2-M[1,1]*hh/2;al=cv2.warpAffine(f[1],M,(x1-x0,y1-y0),flags=cv2.INTER_AREA)[...,None];im_=cv2.warpAffine(f[0],M,(x1-x0,y1-y0),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
            if a<.5: al=cv2.GaussianBlur(al,(0,0),2.2*(1-a*2)+.01)[...,None]
            o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-al)+im_*al
    # 앞쪽 강물
    G=WAT();gs=1.5;y=np.arange(H-wl+14);wv=6*np.sin(np.arange(W)/70.+t*2.2)+3*np.sin(np.arange(W)/23.-t*3.1);w2=cv2.warpAffine(G,np.float32([[gs,0,-(cx+6)*k%300-300-22*sin(t*.8)],[0,.72,0]]),(W,H-wl+14),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);A=np.clip((y[:,None]-14-wv[None])/7.,0,1)[...,None].astype("f4");fade=np.clip(y/260.,0,1)[:,None,None].astype("f4");w2=w2*(.72+.28*fade)+(1-fade)*np.array([44,42,38.],"f4");o[wl-14:]=o[wl-14:]*(1-A)+w2*A
    hs=TT+.62;a=b-hs
    if a>=0:      # 물보라
        x0=sx(X0+7.0);q_=np.random.default_rng(9);l=np.zeros((H,W),"f4");l2=l.copy()
        for i in range(2600):
            jet=q_.integers(0,17);u=(jet-8)/8+q_.normal(0,.055);pw=(1-.55*abs(u))*(.45+.55*((jet*7%17)/17));v=q_.uniform(.25,1)**.6*13.5*pw;vx=u*5.2*q_.uniform(.7,1.1);d0=q_.uniform(0,.30);e=a-d0;sz=q_.uniform(0,1)
            if e<=0: continue
            dr=1/(1+.55*e);X=x0+vx*e*dr*k;Z=(v*e*dr-4.9*e*e)*k
            if Z<-6: continue
            vz=(v-9.8*e)*k/FPS*.55;p1=(int(X*8),int((wl-Z)*8));p2=(int((X-vx*k/FPS*.55)*8),int((wl-Z+vz)*8));cv2.line(l if sz>.22 else l2,p1,p2,float(.35+.6*sz) if sz>.22 else 1.,1+int(3.4*sz**4*2) if sz>.22 else int(9+22*sz),cv2.LINE_AA,3)
        mist=cv2.resize(cv2.GaussianBlur(cv2.resize(l+l2,(W//6,H//6)),(0,0),7),(W,H));A=np.clip(cv2.GaussianBlur(l,(0,0),.9)+.42*cv2.GaussianBlur(l2,(0,0),6)+mist*.55,0,.96)[...,None]*min(1,1.9-a if a>.9 else 1);o=o*(1-A)+np.array([242,240,236.],"f4")*A
        o=puffs(o,[(x0+u*k*(1.2+4.8*(1-math.exp(-a*2))),wl+12,40+50*a,.55*math.exp(-a*.9)) for u in np.linspace(-1,1,9)],(236,236,232))
    o=snow(o,t,260,4,110,.6);return view(o,1.05,540,1000,sh*sin(t*91),sh*.8*cos(t*83))
def s10(t):
    q=t-49.12;v=12.;TS=1.34;TE=3.90;k=74;yr=1330;a=max(0,q-TS);ar=min(a,TE-TS);br=v/(TE-TS);XB=v*min(q,TS)+v*ar-br*ar*ar/2;XA=v*q-1.15*a*a;u=ss(q,1.7,3.0);cx=mx(XB+11.1,XB+5.6,u);k=mx(70,80,u);vv=v*(1-ar/(TE-TS));dc=(v*q if q<1.7 else cx)
    o=scape(1,618,2.05,1225,cx*16+500,cx*k,vv*k/FPS*.85);o=haze(o,1035,230,.55);o=track(o,yr,k);sx=lambda z:540+(z-cx)*k
    for j in(1,0): o=dcar(o,XA+11.65*(1+j),cx,k,yr,XA,rock(t+j,.8)*(vv>.2))
    for j in(0,-1): o=dcar(o,XB+11.65*j,cx,k,yr,XB,rock(t+2+j,.8)*min(1,vv/6),-.010*ss(vv,2,8)*(a>0)*(a<2))
    gl=ss(q,1.55,1.85)     # 칸 밑 공기통
    if gl>0:
        for j in(0,-1):
            x,y=sx(XB+11.65*j+5.25),yr-.62*k;l=np.zeros((H,W),"f4");cv2.line(l,(int(x-.75*k),int(y)),(int(x+.75*k),int(y)),1.,int(.42*k),cv2.LINE_AA);g=cv2.resize(cv2.GaussianBlur(cv2.resize(l,(W//4,H//4)),(0,0),7),(W,H))[...,None];sh=np.zeros((H,W),"f4");cv2.line(sh,(int(x-.7*k),int(y-.09*k)),(int(x+.7*k),int(y-.09*k)),1.,int(.07*k),cv2.LINE_AA);l=cv2.GaussianBlur(l,(0,0),1.)[...,None];o=o*(1-l*gl)+np.array([38,120,240.],"f4")*l*gl+(g*np.array([10,60,130.],"f4")+cv2.GaussianBlur(sh,(0,0),2)[...,None]*110)*gl
    if a>0:
        xg=(sx(XB+10.5)+sx(XA+11.65))/2;e=a
        if e<.16: o=sparks(o,xg,yr-1.0*k,t,70,(-1,1)[int(t*FPS)%2],1.5)
        if e<1.0: o=puffs(o,[(sx(XB+11.1)+s_*(20+190*e**.6)*h,yr-.8*k+30*e+h*24,24+100*e**.7,.66*math.exp(-e*3.2)) for s_ in(-1,1) for h in(.2,.6,1.)],(255,238,218))
        if vv>.35:
            for j in(0,-1):
                for m_ in(1.42,2.93,8.42,9.92): x=sx(XB+11.65*j+m_)-.42*k;o=sparks(o,x,yr-6,t,int(6+16*vv/v),-1,.85,int(m_*10)+j)
    j=12*math.exp(-a*8)*(a>0);o=snow(o,t,120+90*vv,4,170);return view(o,1.05+.05*ss(q,3.9,5.6),540,1080,j*sin(t*90),j*cos(t*77))
_hk={}
def s1d(t):      # 쇠바퀴를 돌리면 아래에서 사슬이 쇠토막을 당긴다
    f=int(round(t*FPS-.5));g=cv2.imread(f"{P}/k/h/{f:04d}.png",-1)
    if g is None: return np.full((H,W,3),120.,"f4")
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC).astype("f4");a=g[...,3:]/255;J=json.load(open(f"{P}/k/h/{f:04d}.json"));gy=int(J["gnd"])+6;o=cv2.GaussianBlur(scape(1,618,2.0,gy,J["dist"]*26+300,J["dist"]*200,2),(0,0),3.2);o=haze(o,gy-150,260,.45);o=o*(1-a)+g[...,:3]*a
    if J["s"]>.45: x,y,s=[p for p in J["wheel"] if 0<p[0]<700][0] if [p for p in J["wheel"] if 0<p[0]<700] else (300,1100,300);o=sparks(o,x,y+.25*s,t,26,-1,1.1,5)
    return snow(o,t,900,5,110,.6)
CUT=[(0,s0a),(1.72,s0b),(4.0,s1a),(6.28,s1b),(7.2,s1c),(8.90,s1d),(10.12,s2a),(11.20,s2b),(13.66,s3),(427/24,d3),(690/24,s6a),(31.2,s6b),(830/24,d3),(1180/24,s10)]
def finish(o,n):
    yy,xx=np.mgrid[0:H,0:W].astype("f4");v=1-.16*(((xx-540)/760)**2+((yy-960)/1350)**2) if "v" not in _c else _c["v"];_c["v"]=v;r=np.random.default_rng(n);g=cv2.resize(r.normal(0,1,(H//2,W//2)).astype("f4"),(W,H))*2.0;return (o*v[...,None]+g[...,None]).clip(0,255).astype("u1")
def frame(n):
    t=(n+.5)/FPS;f=[c[1] for c in CUT if int(round(c[0]*FPS))<=n][-1];return finish(f(t),n)
if __name__=="__main__":
    o,F=sys.argv[1:3];os.makedirs(o,exist_ok=True);cv2.setNumThreads(1)
    for n in (range(*map(int,F.split("-"))) if "-" in F else [int(x) for x in F.split(",")]): cv2.imwrite(f"{o}/{n:05d}.png",frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
