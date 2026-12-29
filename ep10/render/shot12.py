"""구명조끼 편 첫 장면. python shot12.py 나갈폴더 [장,장..]
A 두 동료가 잠든 의사를 흔들어 물에 던짐 / B 물속으로 풍덩 / C 떠서 자는 얼굴에서 관을 따라 올라가면 동료가 주머니를 누름"""
import cv2,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24;ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))));el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
grade=lambda x,g=1.,c=1.,t=(0,0,0):((x-128)*c+128)*g+np.array(t,"f4")
rng=np.random.default_rng(4)
def cut(n,bg):
    """밑그림 모양을 길잡이로 배경색과 다른 곳만 오린다"""
    p=f"o/{n}.png";q_=cv2.imread(p if os.path.exists(p) else f"g/{n}_in.png");m=q_.astype("f4");h,w=m.shape[:2];q=cv2.resize(cv2.imread(f"g/{n}.png",-1)[...,3],(w,h))
    near=cv2.dilate((q>40).astype("u1"),el(22));yy,xx=np.mgrid[0:h,0:w]/float(w);A=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1).reshape(-1,6);s=np.nonzero(near.ravel()==0)[0][::37]
    b=(A@np.linalg.lstsq(A[s],m.reshape(-1,3)[s],rcond=None)[0]).reshape(h,w,3);d=np.abs(m-b).max(2)
    G=np.full((h,w),cv2.GC_PR_BGD,"u1");G[(near>0)&(d>16)]=cv2.GC_PR_FGD;G[(near>0)&(d>45)]=cv2.GC_FGD;G[cv2.erode((q>128).astype("u1"),el(18))>0]=cv2.GC_FGD;G[near==0]=cv2.GC_BGD;G[(d<5)&(cv2.erode((q>128).astype("u1"),el(12))==0)]=cv2.GC_BGD
    cv2.grabCut(q_,G,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);k=((G==1)|(G==3)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,el(2))
    l,lb,st,_=cv2.connectedComponentsWithStats(k);k[np.isin(lb,[z for z in range(1,l) if st[z,4]<900])]=0;l,lb,st,_=cv2.connectedComponentsWithStats(1-k);k[np.isin(lb,[z for z in range(1,l) if st[z,4]<120])]=1
    return m,cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))).astype("f4"),(0,0),1.)
P={};INFO=dict(ha=(.08,.88,2.0),hb=(.08,.88,2.0),ra=(.12,.90,2.0),rb=(.12,.90,2.0),slp=(-.08,.90,2.05),fly=(-.14,.90,2.05),bust=(.10,1.50,.95),pump=(.15,.60,1.45))
def load():
    for n,(cx,cz,w) in INFO.items():
        m,a=cut(n,0);px=max(m.shape[:2])/w;dk=n in("slp","fly","bust");yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]
        if n=="bust": a=a*(1-((xx-(m.shape[1]/2-cx*px))/px>TCUT))
        P[n]=(grade(m,1.06 if dk else 1.04,1.05),a,px,m.shape[1]/2-cx*px,m.shape[0]/2+cz*px)   # 원점: x=0,z=0 이 그림 어디인지
def put(o,n,x,y,Z,r=0.,flip=False,at=(0,0),tint=None,blur=0,mask=None):
    """그림 n 의 (at) 자리를 화면 (x,y) 에. Z = 1m 가 몇 점, r = 도는 각(시계 반대)"""
    m,a,px,ox,oy=P[n];s=Z/px;cx,cy=ox+at[0]*px,oy-at[1]*px;c,k=math.cos(r)*s,math.sin(r)*s;f=-1 if flip else 1
    M=np.float32([[c*f,k,x-(c*f)*cx-k*cy],[-k*f,c,y+(k*f)*cx-c*cy]])
    A=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR);I=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if blur>2: b=int(blur);I=cv2.blur(I*A[...,None],(1,b));A=cv2.blur(A,(1,b));I=I/np.maximum(A,.01)[...,None]
    if tint is not None: I=I*(1-tint[1])+np.array(tint[0],"f4")*tint[1]
    if mask is not None: A=A*mask
    return o*(1-A[...,None])+I*A[...,None]
F=lambda s:ImageFont.truetype("/home/user/why-this-shape-videos/ep10/render/NanumSquareB.ttf",s)
def cap(o,t,C):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im)
    for a,b,s in C:
        if a<=t<b:
            ps=s.split("*");f=F(82);x=(W-sum(d.textlength(p,f) for p in ps))/2
            for i,p in enumerate(ps): d.text((x,300),p,font=f,fill=(255,214,64) if i%2 else (255,255,255),stroke_width=7,stroke_fill=(16,18,24));x+=d.textlength(p,f)
    return np.asarray(im)[...,::-1].astype("f4")
BG={}
def bgs():
    for n in("pool","under"):
        p=f"o/{n}.png";m=cv2.imread(p) if os.path.exists(p) else np.full((1216,832,3),(170,150,90),"u1");BG[n]=cv2.resize(m,(int(m.shape[1]*2112/m.shape[0]),2112),interpolation=cv2.INTER_CUBIC).astype("f4")
V2,TA,TB_,END=3.81,1.66,3.81,6.45;REL,HIT=.40,.92;DECK,WL,HY=1105,1190,1440   # 동료 발밑, 물가, 떨어지는 자리(화면 y)
def water(o,y0,t,amp=5.,ring=None):
    """물 부분만 일렁이게"""
    yy,xx=np.mgrid[y0:H,0:W].astype("f4");k=np.clip((yy-y0)/260,.12,1.6);dx=amp*k*(np.sin(yy/23/k+t*5.1)+.6*np.sin(xx/61+yy/37-t*3.7));dy=amp*.7*k*np.sin(xx/97/k+yy/19-t*4.3)
    if ring:
        x,y,q=ring;d=np.hypot((xx-x),(yy-y)*2.6);R=q*620;w=np.exp(-((d-R)/90)**2)*np.exp(-q*1.1)*26;dy+=w*np.sin((d-R)/28);dx+=w*.5*np.cos((d-R)/28)
    r=cv2.remap(o,xx+dx,yy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if ring: r=r+(w*np.sin((d-R)/28)*2.4)[...,None]
    o=o.copy();o[y0:]=r;return o
DR=[(rng.normal(0,1),rng.uniform(.35,1.),rng.uniform(2,8.5),rng.uniform(0,.10)) for _ in range(420)]
FO=[(rng.normal(0,.5),rng.uniform(.25,1.),rng.uniform(22,58)) for _ in range(230)]
def splash(o,x,y,q,s=1.):
    """기둥처럼 솟는 하얀 물보라 + 흩어지는 물방울"""
    if q<=0 or q>1.6: return o
    l=np.zeros((H,W),"f4")
    for a,v,r in FO:
        v=v*math.exp(-1.1*a*a);z=(2050*v*q-2300*q*q)*s
        if z>-20: cv2.circle(l,(int(x+a*(150+300*q)*s),int(y-z*.8)),int(r*(1+1.1*q)*s),float(.62*max(0,1-q/.85)),-1)
    l=cv2.GaussianBlur(l,(0,0),9*s);tex=cv2.GaussianBlur(np.random.default_rng(int(q*24)).random((H//4,W//4)).astype("f4"),(0,0),2);tex=cv2.resize((tex-tex.mean())/tex.std(),(W,H));l=np.clip(l*(1+.30*tex),0,.96)
    o=o*(1-l[...,None])+np.array([250,248,240.])*l[...,None];d=np.zeros((H,W),"f4")
    for a,v,r,de in DR:
        p=q-de
        if p<=0: continue
        f=lambda p:(x+a*300*p*s+a*60*s,y-(1900*v*math.exp(-.5*a*a)*p-2100*p*p)*s);(x1,y1),(x0,y0)=f(p),f(max(0,p-.022))
        if y1<y+90*s: cv2.line(d,(int(x0),int(y0)),(int(x1),int(y1)),.9,max(1,int(r*s*(1.2-.5*p))),cv2.LINE_AA)
    d=cv2.GaussianBlur(d,(0,0),1.1)[...,None];return o*(1-d)+np.array([252,250,244.])*d
def shotA(t):
    b=BG["pool"];z=1+.035*t;s=1/z;x0=(b.shape[1]-W)/2;M=np.float32([[s,0,x0+W/2*(1-s)],[0,s,POOLY+1100*(1-s)]]);o=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    o=water(o,WL,t,4.5,(W/2,HY,t-HIT) if t>HIT else None);Z=362*z;C=W/2;XL,XR=C-1.10*Z,C+1.10*Z;sw=ss(t,.0,REL);hold=t<REL
    for x in(XL,XR):
        l=np.zeros((H,W),"f4");cv2.ellipse(l,(int(x),DECK),(int(.33*Z),int(.05*Z)),0,0,360,1,-1);o=o*(1-cv2.GaussianBlur(l,(0,0),9)[...,None]*.5)
    k=.05*math.sin(t*3)*0;j=.05*(1-ss(t,REL,REL+.5)) if not hold else -.05+.10*sw
    n=("ha","hb") if hold else ("ra","rb");o=put(o,n[0],XL,DECK,Z,-j,False);o=put(o,n[1],XR,DECK,Z,j,True)
    if hold:   # 흔들: 몸이 앞으로 오면서 커지고 살짝 올라감
        u=sw;y=DECK-.93*Z-26*math.sin(u*math.pi*.5)+34*math.sin(u*math.pi);o=put(o,"slp",C,y,Z*(.97+.09*u),math.pi/2,at=(0,.75))
    elif t<HIT+.16:
        u=(t-REL)/(HIT-REL);y0=DECK-.93*Z-26;y=y0-560*u*(1-u)*1.25+(HY-y0)*u**1.5;mk=None
        if t>HIT-.06: yy=np.arange(H,dtype="f4")[:,None];mk=np.clip((HY+10-yy)/16,0,1)*np.ones((1,W),"f4")
        o=put(o,"fly",C,y,Z*(1.06+.42*u),math.pi/2-.38*u+.12,at=(0,.80),blur=20*abs(u-.25),mask=mk)
    return splash(o,C,HY,t-HIT,1.12)
BU=[(rng.normal(0,.42),rng.normal(0,.36),rng.uniform(2,17)**1.0,rng.uniform(.5,1.6),rng.uniform(0,6.3)) for _ in range(330)]
def bubbles(o,x,y,q,Z,grow=1.):
    l=np.zeros((H,W),"f4");h_=np.zeros((H,W),"f4")
    for a,b,r,v,p in BU:
        X=x+(a*(1+.6*q)+.05*math.sin(p+q*7))*Z;Y=y+(b*(1+.5*q)-v*q*.55)*Z*1.0-.15*Z;r=max(1,r*grow*(1-.25*q));k=min(1,q*9)*max(0,1-q/2.6)
        if k<=0: continue
        cv2.circle(l,(int(X),int(Y)),int(r),.42*k,-1,cv2.LINE_AA);cv2.circle(h_,(int(X-r*.3),int(Y-r*.35)),max(1,int(r*.34)),.9*k,-1,cv2.LINE_AA)
    l=cv2.GaussianBlur(l,(0,0),1.6)[...,None];h_=cv2.GaussianBlur(h_,(0,0),1.)[...,None];o=o*(1-l)+np.array([250,244,226.])*l;return o*(1-h_)+255*h_
def shotB(u):
    b=BG["under"];z=1.05+.05*u;M=np.float32([[1/z,0,(b.shape[1]-W)/2+W/2*(1-1/z)],[0,1/z,70+30*u]]);o=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    yy,xx=np.mgrid[0:H,0:W].astype("f4");o=cv2.remap(o,xx+7*np.sin(yy/70+u*3),yy+6*np.sin(xx/85-u*2.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    Z=505;q=max(0,u-.04);y=330+640*(1-math.exp(-3.4*q))-70*ss(u,.95,2.1);x=W/2-20+14*math.sin(u*1.7);r=math.pi/2+.30*math.exp(-1.6*q)+.05*math.sin(u*2.1)
    o=bubbles(o,x,y-60,q*.8,Z,1.0);o=put(o,"fly",x,y,Z,r,at=(0,.86),tint=((150,128,62),.27),blur=34*math.exp(-6*q));l=np.exp(-q*3.2)
    c=np.zeros((H,W),"f4");[cv2.circle(c,(int(x+a*1.2*Z*.7),int(y-120+b*Z*.8-260*q)),int(18+r_*3.2),.5,-1) for a,b,r_,_,_ in BU[:90]];c=np.clip(cv2.GaussianBlur(c,(0,0),13),0,.85)[...,None]*l;o=o*(1-c)+np.array([252,247,232.])*c
    return o
def tube(o,pts,r,col=(34,36,40)):
    """고무관: 부드러운 곡선 + 가운데 빛줄기"""
    p=np.array(pts,"f4");n=len(p);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);C=[]
    for i in range(n-1):
        a,b,c,d=q[i:i+4]
        for s in np.linspace(0,1,24,endpoint=False): C.append(.5*(2*b+(c-a)*s+(2*a-5*b+4*c-d)*s*s+(3*b-a-3*c+d)*s**3))
    C=(np.array(C+[p[-1]])*8).astype("i4");o=o.astype("f4").copy();l=np.zeros((H,W),"f4");cv2.polylines(l,[C],False,1,int(2*r),cv2.LINE_AA,3);l=cv2.GaussianBlur(l,(0,0),1.)[...,None];g=np.zeros((H,W),"f4");cv2.polylines(g,[C-np.int32([int(r*.3*8),int(r*.3*8)])],False,1,max(2,int(r*.45)),cv2.LINE_AA,3);g=cv2.GaussianBlur(g,(0,0),r*.22)[...,None]*l
    return (o*(1-l)+np.array(col,"f4")*l)*(1-g*.5)+np.array([190,188,182.])*g*.5
POOLY=80;EDGE=WL+POOLY
def bulge(o,x,y,R,k):
    """주머니가 부풀었다 줄었다"""
    x0,x1,y0,y1=[int(v) for v in(max(0,x-R),min(W,x+R),max(0,y-R),min(H,y+R))]
    if x1-x0<4 or y1-y0<4: return o
    yy,xx=np.mgrid[y0:y1,x0:x1].astype("f4");d=np.hypot(xx-x,yy-y)/R;f=1-k*np.clip(1-d*d,0,1)**1.5;o=np.ascontiguousarray(o);r=cv2.remap(o,x+(xx-x)*f,y+(yy-y)*f,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);o[y0:y1,x0:x1]=r;return o
PF=750;ZP=830;XP=415;MOUTH=(.10,1.605);TCUT=.19
def shotC(u):
    """얼굴에서 시작해 관을 따라 위로"""
    Z=1000;br=.5+.5*math.sin(u*2*math.pi/1.3-1.0);Y0=1180+1060*ss(u,.70,2.0);X0=512+6*math.sin(u*1.9);Y0+=7*math.sin(u*2.3);s=1.75;b=BG["pool"];yf=Y0-PF
    M=np.float32([[1/s,0,(b.shape[1]-W/s)/2],[0,1/s,EDGE-(yf+34)/s]]);o=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);o=cv2.GaussianBlur(o,(0,0),2.5)
    y1=int(min(H-8,max(0,yf+60)));o=water(o,y1,u,6.) if y1<H-20 else o;w0=o.copy()
    if yf>-60: l=np.zeros((H,W),"f4");cv2.ellipse(l,(XP-10,int(yf)),(int(.36*ZP),int(.05*ZP)),0,0,360,1,-1);o=o*(1-cv2.GaussianBlur(l,(0,0),12)[...,None]*.5);o=put(o,"pump",XP,yf,ZP,.012*math.sin(u*4.8));o=bulge(o,XP+.56*ZP,yf-.66*ZP,.21*ZP,-.10+.24*br)
    Z*=1+.010*br;o=put(o,"bust",X0,Y0,Z,math.pi/2,at=MOUTH);yl=Y0+118;yy,xx=np.mgrid[0:H,0:W].astype("f4");e=yl+7*np.sin(xx/53+u*3.4)+5*np.sin(xx/21-u*4.1);k=np.clip((yy-e)/5,0,1)*np.clip(.60+(yy-e)/420,0,.93);o=o*(1-k[...,None])+w0*k[...,None];g=np.exp(-((yy-e)/4.5)**2)*.55;o=o*(1-g[...,None])+np.array([250,248,238.])*g[...,None]
    bx,by=XP+.61*ZP,yf-.42*ZP;tx,ty=X0,Y0-(TCUT-MOUTH[0])*Z
    return tube(o,[(tx,ty+14),(tx+4,ty-60),(tx+70+10*math.sin(u*2),ty-190),(tx+270,ty-330),(bx+30,(ty+by)/2-120),(bx+18,by+90),(bx,by)],17)
CAPS=[(0,.46,"의사가"),(.46,1.76,"일부러 *마취*를 받고"),(1.76,3.66,"수영장에 *던져졌습니다!*"),(3.81,4.23,"숨은"),(4.23,4.91,"목까지 넣은"),(4.91,6.45,"*관 하나*로 쉬면서요!")]
def frame(n,caps=True):
    t=n/FPS;o=shotA(t) if t<TA else shotB(t-TA) if t<TB_ else shotC(t-TB_)
    if caps: o=cap(o,t,CAPS)
    return np.asarray(o).clip(0,255).astype("u1")
if __name__=="__main__":
    load();bgs();o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for n in ([int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(int(END*FPS))): cv2.imwrite(f"{o}/{n:04d}.jpg",frame(n))
