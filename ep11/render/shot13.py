"""기어 순서 편 첫 장면. python shot13.py 나갈폴더 [장,장..]  (gr 폴더에서)
A 앞을 보던 차가 뒤로 쑥 멀어짐 / A2 꽁무니가 카메라로 달려듦 / B 벽 안쪽에서 벽돌이 터짐(3D) / C 앞만 보는 운전자 / D 글자판 바늘이 R"""
import cv2,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24;ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))));el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
T1,T2,T3,T4,END=1.36,2.46,4.36,5.80,7.42;N0=5
def cutout(p,guide=None,lo=10):
    """밋밋한 바탕의 물건을 오린다 → (그림, 투명도, 네모)"""
    q=cv2.imread(p);h,w=q.shape[:2];m=q.astype("f4");yy,xx=np.mgrid[0:h,0:w]/float(w);A=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1).reshape(-1,6);e=np.ones((h,w),bool);e[int(h*.10):int(h*.97),int(w*.07):int(w*.93)]=0;s=np.nonzero(e.ravel())[0][::11]
    b=(A@np.linalg.lstsq(A[s],m.reshape(-1,3)[s],rcond=None)[0]).reshape(h,w,3);d=np.abs(m-b).max(2);G=np.full((h,w),cv2.GC_PR_BGD,"u1");G[d>lo*2]=cv2.GC_PR_FGD;G[d>60]=cv2.GC_FGD;G[e]=cv2.GC_BGD
    if guide is not None: g=cv2.resize(guide,(w,h));G[g>200]=cv2.GC_FGD;G[g<5]=cv2.GC_BGD
    cv2.grabCut(q,G,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK);k=((G==1)|(G==3)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,el(5));l,lb,st,_=cv2.connectedComponentsWithStats(k);k=(lb==1+np.argmax(st[1:,4])).astype("u1");c,_=cv2.findContours(k,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);k[:]=0;cv2.drawContours(k,c,-1,1,-1)
    return m,cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))).astype("f4"),(0,0),1.)
fit=lambda p,h=2112:(lambda m:cv2.resize(m,(int(m.shape[1]*h/m.shape[0]),h),interpolation=cv2.INTER_CUBIC).astype("f4"))(cv2.imread(p))
def plate(b,z,cx,cy,dx=0,dy=0,bl=0):
    """배경을 (cx,cy) 중심으로 z 배"""
    M=np.float32([[1/z,0,b.shape[1]/2-W/2+cx-cx/z-dx/z],[0,1/z,(b.shape[0]-H)/2+cy-cy/z-dy/z]]);o=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);return cv2.GaussianBlur(o,(0,0),bl) if bl else o
def put(o,I,A,x,y,s,ax,ay,r=0.,tint=None):
    c,k=math.cos(r)*s,math.sin(r)*s;M=np.float32([[c,k,x-c*ax-k*ay],[-k,c,y+k*ax-c*ay]]);f=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC;a=cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_LINEAR)[...,None];i=cv2.warpAffine(I,M,(W,H),flags=f,borderMode=cv2.BORDER_REPLICATE)
    if tint: i=i*(1-tint[1])+np.array(tint[0],"f4")*tint[1]
    return o*(1-a)+i*a
rng=np.random.default_rng(4)
def noise(seed,s): r=np.random.default_rng(seed);return sum(cv2.resize(r.random((max(2,H//(s>>i)),max(2,W//(s>>i)))).astype("f4"),(W,H),interpolation=cv2.INTER_CUBIC)*.5**(i+1) for i in range(4))
NZ=[noise(i,360) for i in range(3)]
def smoke(o,P,col=(214,216,218)):
    """뭉게뭉게 연기. P = [(x,y,반지름,짙기,씨앗)]"""
    l=np.zeros((H,W),"f4")
    for x,y,r,d,k in P:
        x0,x1,y0,y1=[int(v) for v in(max(0,x-r*1.5),min(W,x+r*1.5),max(0,y-r*1.5),min(H,y+r*1.5))]
        if x1-x0<3 or y1-y0<3 or d<=0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1].astype("f4");n=NZ[k%3];ix=((xx-x)*220/r+500+k*97).astype(int)%W;iy=((yy-y)*220/r+700+k*53).astype(int)%H;q=np.hypot(xx-x,yy-y)/r+(n[iy,ix]-.47)*1.9;v=np.clip(1.05-q,0,1)**1.2*d;l[y0:y1,x0:x1]=1-(1-l[y0:y1,x0:x1])*(1-np.clip(v,0,.95))
    l=cv2.GaussianBlur(l,(0,0),2.)[...,None];sh=.80+.28*NZ[1][...,None];return o*(1-l)+np.array(col,"f4")*sh*l
I={}
def load():
    
    for k,p in(("f","front"),("r","rear")): m=cv2.copyMakeBorder(cv2.imread(f"g/{p}.png",-1),12,12,12,12,cv2.BORDER_REPLICATE).astype("f4");a=m[...,3]/255;a[:12]=a[-12:]=0;a[:,:12]=a[:,-12:]=0;I[k]=(m[...,:3],a)
    for k in "fr": a=I[k][1];x=np.nonzero(a.max(0)>.5)[0];y=np.nonzero(a.max(1)>.5)[0];I[k]+=((x[0],x[-1],y[0],y[-1]),)
    for n,p in(("wall","wall2"),("street","street1"),("dash","dash1"),("dr","dr1")):
        if os.path.exists(f"o/{p}.png"): I[n]=fit(f"o/{p}.png")
    m=cv2.resize(cv2.imread("o/in1.png"),(1315,1920),interpolation=cv2.INTER_CUBIC)[:,117:1197];I["garage"]=m.astype("f4");I["drbg"]=cv2.imread("g/dr_bg.png").astype("f4");I["dr0"]=cv2.imread("o/dr1.png").astype("f4");I["drbg2"]=cv2.imread("g/dr_bg2.png").astype("f4");I["hat"]=cv2.imread("g/hat.png",-1).astype("f4")
    for k,p in(("d0","dR0"),("d1","dR1")):
        if os.path.exists(f"g/{p}.png"): I[k]=cv2.imread(f"g/{p}.png",-1).astype("f4")
CARW=1.95
def car(o,k,Z,gy,F,x=W/2,jx=0,jy=0,r=0.,hy=None):
    """거리 Z(m)에 차를 놓는다. 카메라 높이 1.05m, hy 지평선"""
    m,a,(x0,x1,y0,y1)=I[k];s=F*CARW/Z/(x1-x0);y=hy+1.05*F/Z;sh=np.zeros((H,W),"f4");cv2.ellipse(sh,(int(x),int(y-4*s)),(int(.53*F*CARW/Z),int(.11*F/Z)),0,0,360,1,-1);o=o*(1-cv2.GaussianBlur(sh,(0,0),max(2,.05*F/Z))[...,None]*.72)
    return put(o,m,a,x+jx,y+jy,s,(x0+x1)/2,y1,r),y
FA=1500;HYA=930
def zA(t): u=max(0,t-.17);return 3.05+3.5*u*u if u<1.3 else 99
SM=[(rng.choice([-1,1]),rng.uniform(0,.5),rng.uniform(.5,1.2),rng.uniform(0,1.15),i) for i in range(46)]
def shotA(t):
    b=I["wall"];z=1.02+.02*t;o=plate(b,z,W/2,HYA);Z=zA(t);go=t>.17;v=7*max(0,t-.17);j=(3+4*min(v,4)/4) if go else 1.5;r=.006*math.sin(t*61)*go;dip=-10*math.exp(-((t-.30)/.10)**2)
    o,y=car(o,"f",Z,0,FA,jx=j*math.sin(t*88),jy=j*.6*math.sin(t*113)+dip,r=r,hy=HYA)
    if go:   # 뒷바퀴에서 난 연기가 그 자리에 남아 앞으로 흘러나옴
        P=[]
        for s,a,k,b0,i in SM:
            e=t-.17-b0
            if e<0: continue
            z0=zA(.17+b0)+1.2*a;Zs=max(1.2,z0-.5*e);P.append((W/2+s*(.72+.35*a+.5*e)*FA/Zs,HYA+(1.0-.25*e*k)*FA/Zs,(.16+.42*e*k)*FA/Zs,.50*min(1,e*9)*(1-ss(e,.5,1.3)),i))
        o=smoke(o,P)
    return o
FB=1500;HYB=900
def shotA2(u):
    b=I["street"];o=plate(b,1.03,W/2,HYB,5*math.sin(u*70),4*math.sin(u*83),0);Z=1.55+6.9*(1-u/(T2-T1))**1.0*(1-.12*u);P=[]
    for s,a,k,b0,i in SM[:34]: Zs=Z+3.2+2.5*a+3*b0;P.append((W/2+s*(.35+.7*a+.3*k)*FB/Zs,HYB+(.95-.45*k*b0)*FB/Zs,(.35+.35*k)*FB/Zs,.42,i))
    o=smoke(o,P);o,y=car(o,"r",Z,0,FB,jx=6*math.sin(u*90),jy=5*math.sin(u*117),r=.010*math.sin(u*47),hy=HYB);d=min(1,max(0,(Z-1.55)/1.2));return o*(.35+.65*ss(d,0,.35)) if d<.35 else o
GR=[(rng.normal(0,.9),rng.uniform(-.2,1.),rng.uniform(.4,1.3),i) for i in range(40)]
WB={}
def wl(n,m=""): p=f"wb/{m}{n:04d}.png";q=cv2.imread(p,-1);return cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC).astype("f4")
def shotB(u):
    """사진 차고 + 계산으로 무너지는 벽돌. m.png = 물건이 덮은 자리, 나머지 어두움은 그림자"""
    n=int(u*24+.001);b=I["garage"];e=u-N0/24
    if n<N0: o=b.copy()
    else:
        if "T0" not in WB: z,c=wl(0),wl(0,"m")[...,3]/255;t0=cv2.GaussianBlur(np.where(c>.02,1,1-z[...,3]/255).astype("f4"),(0,0),3);WB["T0"]=np.clip(t0,.15,1)
        z,c=wl(n),np.clip(wl(n,"m")[...,3]/255,0,1);k=np.clip(z[...,3]/255,0,1);c=np.minimum(c,k);r=np.where(c<.97,(1-k)/np.maximum(1-c,.03),1);r=np.minimum(1,cv2.GaussianBlur(np.minimum(r,1),(0,0),1.2)/WB["T0"]);o=z[...,:3]*k[...,None]+b*((1-c)*r)[...,None]
    if e>0:   # 벽돌 먼지
        P=[(W/2+x*(260+520*(1-math.exp(-3.2*e))),1290-y*330*(1-math.exp(-2.4*e))-60*e,90+330*(1-math.exp(-3*e))*k,.30*min(1,e*12)*(1-ss(e,.20,1.2)),i) for x,y,k,i in GR];o=smoke(o,P,(138,160,186))
    dx,dy=(jolt(e,22) if e>0 else (0,0));z=1.035+.03*u;M=np.float32([[z,0,W/2*(1-z)+dx],[0,z,1150*(1-z)+dy]]);return cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def jolt(u,a=26): return a*math.exp(-6*u)*math.sin(u*38),a*.8*math.exp(-6*u)*math.cos(u*31)
def shotC(u):
    """앞만 보던 운전자. 모자가 스르르 내려와 눈을 덮는다"""
    d=ss(u,.34,.50);q=max(0,u-.50);y=135*d-9*math.exp(-9*q)*math.sin(q*30)*(q>0);M=cv2.getRotationMatrix2D((430,225),-3.*d,1+.05*d);M[:,2]+=(6*d,y);dx,dy=jolt(u,16);z=1.60*(1.03+.035*u);Z=np.float32([[z,0,W/2-430*z+dx],[0,z,870-340*z+dy],[0,0,1]]);B=I["drbg"] if d>0 else I["dr0"]
    if d>0: k=np.clip((y+205-np.mgrid[0:1216,0:832][0])/8,0,1)[...,None]*min(1,d*3);B=B*(1-k)+I["drbg2"]*k
    o=cv2.warpAffine(B.astype("f4"),Z[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);yy=np.mgrid[0:H,0:W][0];top=int(Z[1,2])
    if top>0: r=cv2.GaussianBlur(cv2.warpAffine(I['drbg'],Z[:2],(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),(0,0),22);k=np.clip((top+14-yy)/28,0,1)[...,None];o=o*(1-k)+r*k
    h=cv2.warpAffine(I["hat"],(Z@np.vstack([M,[0,0,1]]))[:2],(W,H),flags=cv2.INTER_LINEAR);k=h[...,3:]/255*(d>0);return o*(1-k)+h[...,:3]*k
def shotD(u):
    """바늘은 R. 불이 켜지며 답이 보인다"""
    b=plate(I["dash"],1.12+.03*u,W/2,960,bl=17);on=ss(u,.60,.68);z=(1+.10*ss(u,0,1.7))/1.1;jx,jy=1.3*math.sin(u*71),1.1*math.sin(u*83);M=np.float32([[z,0,W/2-594*z+jx-42*ss(u,0,1.7)],[0,z,960-1056*z+jy+90]]);f=lambda m:cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_AREA);g=I["d0"]*(1-on)+I["d1"]*on;k=f(g[...,3:]/255.)[...,None] if 0 else f(g[...,3]/255.)[...,None];c=f(g[...,:3]*(g[...,3:]/255.));sh=cv2.GaussianBlur(k,(0,0),26)[...,None];o=b*.60*(1-.45*sh)*(1-k)+c
    if on>0:
        x,y=(f2(M,856,636));yy,xx=np.mgrid[0:H,0:W].astype("f4");gl=np.exp(-((xx-x)**2+(yy-y)**2)/(2*62**2))[...,None]*on*.5;o=o+gl*np.array([30,120,235.]);im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im);ft=F_(62);d.text((x-4,y-172-14*(1-on)),"후진",font=ft,fill=(255,214,64),stroke_width=6,stroke_fill=(16,18,24),anchor="mm");o=np.asarray(im)[...,::-1].astype("f4")
    return o
f2=lambda M,x,y:(M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2])
F_=lambda s:ImageFont.truetype("/home/user/why-this-shape-videos/ep11/render/NanumSquareB.ttf",s)
CAPS=[(0,1.34,"*앞으로* 가려던 차가"),(1.36,2.72,"갑자기 *뒤로* 튀어 나가"),(2.74,4.36,"*벽*을 들이받았습니다!"),(4.56,5.20,"운전자는"),(5.20,6.10,"*전진 기어*에"),(6.10,7.42,"넣은 줄 알았거든요")]
def cap(o,t,C=CAPS):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im)
    for a,b,s in C:
        if a<=t<b:
            ps=s.split("*");f=F_(82);x=(W-sum(d.textlength(p,f) for p in ps))/2
            for i,p in enumerate(ps): d.text((x,300),p,font=f,fill=(255,214,64) if i%2 else (255,255,255),stroke_width=7,stroke_fill=(16,18,24));x+=d.textlength(p,f)
    return np.asarray(im)[...,::-1].astype("f4")
def frame(n,caps=True):
    t=n/FPS;o=shotA(t) if t<T1 else shotA2(t-T1) if t<T2 else shotB(t-T2) if t<T3 else shotC(t-T3) if t<T4 else shotD(t-T4);return np.asarray(cap(o,t) if caps else o).clip(0,255).astype("u1")
if __name__=="__main__":
    load();o=sys.argv[1];os.makedirs(o,exist_ok=True);cv2.setNumThreads(1)
    for n in ([int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(int(END*FPS))): cv2.imwrite(f"{o}/{n:04d}.jpg",frame(n),[1,93])
