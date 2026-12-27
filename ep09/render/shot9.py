"""스키 리프트 편 첫 장면. python shot9.py 나갈폴더 [장,장..]  / 'cut' 이면 오려낸 모양만 확인"""
import cv2,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24;ss=lambda x,a=0,b=1:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
grade=lambda x,g=1.,c=1.,t=(0,0,0):((x-128)*c+128)*g+np.array(t,"f4")
def cut(n,g):
    """사진 질감 그림에서 사람이나 물건만 오려 낸다: 밑그림 모양을 길잡이로 GrabCut"""
    q_=cv2.imread(f"o/{n}.png");q_=q_ if q_ is not None else cv2.imread(f"g/{g}_in.png");m=q_.astype("f4");h,w=m.shape[:2];q=cv2.resize(cv2.imread(f"g/{g}.png",-1)[...,3],(w,h));el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
    F_=g in("bust","feet");E1=70 if F_ else 20;near=cv2.dilate((q>40).astype("u1"),el(40 if F_ else 16));far=1-near;yy,xx=np.mgrid[0:h,0:w]/float(w);A=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1);s=np.nonzero(far.ravel())[0][::37];b=(A.reshape(-1,6)@np.linalg.lstsq(A.reshape(-1,6)[s],m.reshape(-1,3)[s],rcond=None)[0]).reshape(h,w,3);d=np.abs(m-b).max(2)
    G=np.full((h,w),cv2.GC_PR_BGD,"u1");G[(near>0)&(d>14)]=cv2.GC_PR_FGD;G[(q>128)&(d>(12 if F_ else 9))]=cv2.GC_PR_FGD;G[(near>0)&(d>45)]=cv2.GC_FGD;G[cv2.erode((q>128).astype("u1"),el(E1))>0]=cv2.GC_FGD;G[far>0]=cv2.GC_BGD;G[(d<(7 if F_ else 4))&(cv2.erode((q>128).astype("u1"),el(50 if F_ else 12))==0)]=cv2.GC_BGD
    if g=="bust": pts=(np.array([(240,165),(262,145),(310,130),(360,137),(388,165),(398,215),(405,240),(450,275),(490,315),(515,370),(545,420),(553,490),(545,555),(520,595),(508,625),(490,690),(470,740),(300,730),(232,655),(235,610),(205,590),(185,540),(178,470),(200,420),(205,370),(235,300),(250,245),(238,210)])/2+[250,0]).astype("i4");Q=np.zeros((h,w),"u1");cv2.fillPoly(Q,[pts],1);G[:308][Q[:308]==0]=cv2.GC_BGD;G[Q>0]=cv2.GC_FGD
    cv2.grabCut(q_,G,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);k=((G==1)|(G==3)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,el(2))
    l,lb,st,_=cv2.connectedComponentsWithStats(k);k[np.isin(lb,[z for z in range(1,l) if st[z,4]<500])]=0;l,lb,st,_=cv2.connectedComponentsWithStats(1-k);k[np.isin(lb,[z for z in range(1,l) if st[z,4]<120])]=1
    return m,cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))).astype("f4"),(0,0),1.0)
def put(o,im,a,x,y,s=1.,r=0.,cx=0,cy=0,blur=0):
    c,n=math.cos(r)*s,math.sin(r)*s;M=np.float32([[c,-n,x-c*cx+n*cy],[n,c,y-n*cx-c*cy]]);f=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC
    A=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR);I=cv2.warpAffine(im,M,(W,H),flags=f,borderMode=cv2.BORDER_REPLICATE)
    if s>1.6: A=np.clip((cv2.GaussianBlur(A,(0,0),s*.9)-.5)*1.6+.5,0,1)
    if blur>2: k=int(blur);P=cv2.blur(I*A[...,None],(k,1));A=cv2.blur(A,(k,1));return o*(1-A[...,None])+P
    return o*(1-A[...,None])+I*A[...,None]
# 그림마다: 1m 가 몇 점인지, 원점(발밑 또는 엉덩이 자리)이 그림 어디인지
P={}
def driver(m,al):
    """빈 창에 어두운 실내와 운전하는 동료를 그려 넣는다"""
    x0,y0,x1,y1=WIN;w,h=x1-x0,y1-y0;f=cv2.imread("o/drv.png")[14:424,96:904][:,::-1];f=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA).astype("f4")*.84
    r=np.zeros((h,w),"u1");R=9;cv2.rectangle(r,(R,0),(w-R,h),1,-1);cv2.rectangle(r,(0,R),(w,h-R),1,-1);[cv2.circle(r,c,R,1,-1) for c in((R,R),(w-R,R),(R,h-R),(w-R,h-R))]
    r=cv2.GaussianBlur(r.astype("f4"),(0,0),.8)[...,None];m=m.copy();m[y0:y1,x0:x1]=m[y0:y1,x0:x1]*(1-r)+f*r;al=al.copy();al[y0:y1,x0:x1]=np.maximum(al[y0:y1,x0:x1],r[...,0]);return m,al
def load():
    from rig import S
    for k,n,g in(("stand","st50","stand"),("fly","fl50","fly"),("sit","si50","sit"),("truck","tr64","truck"),("feet","fe50","feet"),("bust","bu50","bust"),("chair",None,"chair"),("wheel",None,"wheel")):
        f,(x,z),w,a,b=S[g];px=max(a,b)/w
        if n: m,al=cut(n,g)
        else: q=cv2.imread(f"g/{g}.png",-1).astype("f4");m,al=q[...,:3],q[...,3]/255;m=m*.8
        if k=="sit": al[547:590,335:445]=0
        if k=="truck": m,al=driver(m,al)
        P[k]=(grade(m,1.04,1.08,(-4,0,5)),al,px*m.shape[1]/a,m.shape[1]/2-x*px,m.shape[0]/2+z*px*math.cos(math.radians(4)))
def thing(o,k,x,z,cam,r=0.,blur=0,dz=0):
    m,a,px,ox,oy=P[k];cx,cg,Z=cam;return put(o,m,a,W/2+(x-cx)*Z,cg-z*Z,Z/px,r,ox,oy-dz*px,blur)
def back(cam,z=1.,far=.38):
    """옆에서 본 벽(천천히 흐름) + 위에서 본 길을 눕힌 바닥(가까울수록 빨리 흐름). 땅끝은 발밑보다 조금 위"""
    cx,cg,Z=cam;y0=int(cg-.34*Z);o=np.zeros((H,W,3),"f4");w=BG["wall"];s=Z/100*.72;L=w.shape[1];xs=(np.arange(W,dtype="f4")-W/2)/s+cx*100*far+L*.42;xs=np.clip(np.abs((xs%(2*L))-L),0,L-1.01)
    n=max(1,min(H,y0));ys=np.clip(w.shape[0]-2-(y0-np.arange(n,dtype="f4"))/s,0,w.shape[0]-2);o[:n]=cv2.remap(w,np.repeat(xs[None],n,0),np.repeat(ys[:,None],W,1),cv2.INTER_CUBIC)
    t0=int(y0-(w.shape[0]-10)*s)
    if t0>0:      # 지붕 위 여름 하늘
        S=BG["sky"];h_=int(W*1.5*S.shape[0]/S.shape[1]);S=cv2.resize(S,(int(W*1.5),h_),interpolation=cv2.INTER_CUBIC);x=int(np.clip(60+cx*12,0,W*.5-1));o[:t0]=S[max(0,h_-t0):h_,x:x+W][:t0] if h_>=t0 else cv2.resize(S[:,x:x+W],(W,t0));o[t0-int(.10*Z):t0]=(96,104,112);o[t0:t0+int(.05*Z)]*=.6
    if y0<H:
        r=BG["road"];n=np.arange(H-y0,dtype="f4");d=1/(.16+n/(1.25*Z));X=(np.arange(W,dtype="f4")-W/2)[None]*d[:,None]*430/Z*1.05*.8+cx*430*.8+500;Y=(d*430)[:,None]*1.2+0*X;m=lambda v:np.abs(v%2046-1023);g=cv2.remap(r,m(X).astype("f4"),m(Y).astype("f4"),cv2.INTER_AREA);g=g*(1-.22*np.exp(-n/60))[:,None,None];o[max(0,y0):]=g
        e=int(.10*Z);k=np.arange(max(0,y0-e),min(H,y0+e));o[max(0,y0-e):min(H,y0+e)]=cv2.GaussianBlur(o[max(0,y0-e*2):min(H,y0+e*2)],(0,0),1.5)[len(range(max(0,y0-e*2),max(0,y0-e))):][:len(k)]
    return o
def shade(o,x,w,cam,k=.45,h=.10):
    cx,cg,Z=cam;l=np.zeros((H,W),"f4");cv2.ellipse(l,(int(W/2+(x-cx)*Z),int(cg+.02*Z)),(int(w*Z),int(h*Z)),0,0,360,1,-1);return o*(1-cv2.GaussianBlur(l,(0,0),.05*Z)[...,None]*k)
rng=np.random.default_rng(5);DU=[(rng.uniform(-.3,.3),rng.uniform(0,.25),rng.uniform(.6,1.4),rng.uniform(.10,.24)) for _ in range(16)]
def dust(o,x,t,cam,v=1.):
    if not 0<t<1.1: return o
    cx,cg,Z=cam;l=np.zeros((H,W),"f4")
    for a,b,c,r in DU: cv2.circle(l,(int(W/2+(x+a*(1+2.4*t)*v-cx)*Z),int(cg-(b*(1+1.4*t)+.02)*Z)),int(r*(.5+1.6*t)*Z),.35*c*(1-t/1.1),-1)
    l=np.clip(cv2.GaussianBlur(l,(0,0),.07*Z),0,.75)[...,None];return o*(1-l)+np.array([176,200,214.])*l
VT=2.15;SW=2.35    # 트럭 빠르기(m/s), 의자가 매달린 높이
def ride(t,tc,cam,vt=VT,x0=0.):
    """tc 에 의자가 무릎 뒤에 닿는다. 사람은 x0 에 서 있다"""
    q=t-tc;xc=x0-.20+vt*q;zc=.60+(.0 if q<0 else .10*ss(q,0,.5));sw=0 if q<0 else -.22*math.exp(-2.2*q)*math.sin(q*6.2)*(1 if q<.05 else 1);bo=.012*math.sin(t*19)+.008*math.sin(t*31)
    o=back(cam);o=shade(o,xc+.75,2.5,cam,.5,.13);o=thing(o,"truck",xc-.05,bo,cam,blur=vt/FPS*cam[2]*.25 if q<0 else 0)
    for a in(-.75,2.35): o=thing(o,"wheel",xc-.05+a,.41,cam,xc/.40,blur=vt/FPS*cam[2]*.25 if q<0 else 0)
    px=xc+math.sin(sw)*0;pz=zc+2.95;hx=xc-0
    # 매단 곳을 축으로 흔들린다
    def hang(k,dx,dz,r=0.):
        c,n=math.cos(sw),math.sin(sw);X=xc+(dx*c-(dz-2.95)*n*-1*-1);Z_=pz+((dz-2.95)*c+dx*n);return thing(o,k,X,Z_,cam,-sw-r)
    o=hang("chair",0,0)
    if q<0: k=.012*math.sin(t*9);o=shade(o,x0,.30,cam,.55,.05);o=thing(o,"stand",x0,k*.6,cam,-.012+k)
    elif q<.72: u=q/.72;o=hang("fly",.03,.10+.26*math.sin(math.pi*min(1,u*1.05)),-.20+.36*u)
    else: u=q-.72;o=hang("sit",.0,-.03-.05*math.exp(-6*u)*math.cos(u*22))
    return dust(o,x0,q,cam)
F=lambda s:ImageFont.truetype("NanumSquareB.ttf",s)
def cap(o,t,C):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im)
    for a,b,s in C:
        if a<=t<b:
            ps=s.split("*");f=F(82);x=(W-sum(d.textlength(p,f) for p in ps))/2
            for i,p in enumerate(ps): d.text((x,300),p,font=f,fill=(255,214,64) if i%2 else (255,255,255),stroke_width=7,stroke_fill=(16,18,24));x+=d.textlength(p,f)
    return np.asarray(im)[...,::-1]
BG={};WL=560;WIN=(626,537,801,626)
T1,H1,T2,H2,V2,T3,T4,END=0,.62,2.02,2.86,4.35,4.35,6.55,7.90;HITS=(H1,H2)
CAPS=[(0,.80,"이 사람은 지금"),(.80,2.28,"트럭에 매달린 *의자*에"),(2.28,4.32,"*일부러 치이는* 중입니다!"),(4.32,4.93,"*한여름*에"),(4.93,6.68,"*롤러스케이트*까지 신고요"),(6.68,END,"*장난이 아닙니다!*")]
def frame(n,caps=True):
    t=n/FPS
    if t<T2: q=t-H1;cx=.32 if q<0 else .32+VT*q*.93;o=ride(t,H1,(cx,1500,430*(1+.05*t)))
    elif t<T3: u=t-T2;tc=H2-T2;v=3.3;cx=.9+(0 if u<tc else (u-tc)*v*.85);o=ride(u,tc,(cx,1400,245),v)
    elif t<T4:      # 발 가까이: 땅에 닿을 듯 말 듯 매달려 흔들리는 롤러스케이트
        u=t-T3;Z=1950+90*u;cam=(VT*u,1560,Z);o=cv2.GaussianBlur(back((VT*u,1560,1000)),(0,0),7);m,a,px,ox,oy=P["feet"];o=put(o,m,a,W/2-90+16*math.sin(u*5),1430+12*math.sin(u*7.3),Z/px,.06*math.sin(u*5),ox,oy)
    else:           # 아무 일 없다는 듯한 얼굴
        u=t-T4;Z=1500+110*u;hy=2085+9*math.sin(u*9)+60*u;hx=W/2-60;o=cv2.GaussianBlur(back((VT*u*1.4,2085+.5*Z,760)),(0,0),9);C=(0,hy+.60*Z,Z);o=thing(o,"truck",(hx-W/2)/Z-.05+.01*math.sin(u*13),0,C);o=cv2.GaussianBlur(o,(0,0),4);o=thing(o,"chair",(hx-W/2)/Z,.60,C,.015*math.sin(u*4));m,a,px,ox,oy=P["bust"];o=put(o,m,a,hx,hy,Z/px,.015*math.sin(u*4),ox,oy)
    if caps: o=cap(o,t,CAPS)
    return o.clip(0,255).astype("u1")
def bgs():
    g_=lambda n,z:cv2.imread(f"o/{n}.png").astype("f4") if os.path.exists(f"o/{n}.png") else np.full(z,170,"f4");BG["sky"]=grade(cv2.imread("o/bgB.png")[:250,430:900].astype("f4"),1.1,1.0);q=np.float32([[0,140],[995,0],[995,380],[0,330]])*1.542;BG["wall"]=cv2.GaussianBlur(cv2.warpPerspective(grade(g_("wall",(640,1536,3)),1.20,1.05,(-2,4,10)),cv2.getPerspectiveTransform(q,np.float32([[0,0],[2400,0],[2400,560],[0,560]])),(2400,560),flags=cv2.INTER_CUBIC),(0,0),1.1);BG["road"]=grade(g_("road",(1024,1024,3)),1.05,.9)
if __name__=="__main__":
    load();bgs()
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for n in ([int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(int(END*FPS))): cv2.imwrite(f"{o}/{n:04d}.png",frame(n))
