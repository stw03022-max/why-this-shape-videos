"""스키 리프트 편 3~11번 문장 장면. python film9.py 나갈폴더 장,장..   (첫 장면은 shot9.py)"""
import shot9 as S,json;from shot9 import *
TT=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"times.json"))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),"times.json")) else [[0,4.0],[4.35,7.82],[8.17,12.2],[12.55,19.],[19.35,25.3],[25.65,30.],[30.35,39.],[39.35,43.4],[43.75,51.],[51.35,53.5],[53.85,61.]]
TT=[r[:2]+[c+.12 for c in r[2:]] for r in TT]
mx=lambda a,b,k:a+(b-a)*k;IM={}
def hue(m,a,h):      # 스웨터 색만 바꾼 다른 사람
    q=cv2.cvtColor(m.clip(0,255).astype("u1"),cv2.COLOR_BGR2HSV);k=((q[...,0]<9)|(q[...,0]>170))&(q[...,1]>120);r=q.copy();r[...,0]=np.where(k,h,q[...,0]);r[...,1]=np.where(k,q[...,1]*.62,q[...,1]);return cv2.cvtColor(r,cv2.COLOR_HSV2BGR).astype("f4"),a
def init():
    load();S.bgs();from rig import S as R
    if "clean" not in P:
        for k,n,g in(("stski","stski","stski"),("siski","siski","siski"),("tow","tow","tow"),("stmod","stmod","stskim"),("simod","simod","siskim"),("wa","wa","wab"),("wb","wb","wbb"),("hand","hand","hand"),("tower",None,"tower")):
            f,(x,z),w,a,b=R[g[:-1] if g not in R else g];px=max(a,b)/w
            if n: m,al=cut(n,g)
            else: q=cv2.imread(f"g/{g}.png",-1).astype("f4");m,al=q[...,:3]*.85,q[...,3]/255
            if k=='stmod':
                Q=np.ones(al.shape,'u1');Q[500:545,290:327]=0;cv2.fillPoly(Q,[((np.array([(1140,478),(1285,478),(1295,503),(1230,550),(1140,602)])-[847,0])/2.76+[204,409]).astype('i4')],0);al=al*Q
            if k=='siski': al[580:608,335:446]=0
            if k=='simod': al[584:602,340:425]=0
            P[k]=(grade(m,1.04,1.06,(-3,0,4)),al,px*m.shape[1]/a,m.shape[1]/2-x*px,m.shape[0]/2+z*px*math.cos(math.radians(4)))
        for k,s,h in(("si2","siski",62),("si3","siski",100),("si4","siski",22),("tow2","tow",62),("tow3","tow",105),("tow4","tow",20)): m,a=hue(*P[s][:2],h);m=(m*.40+m.mean(2,keepdims=True)*.60)*.80 if 30<h<90 else m;P[k]=(m,a)+P[s][2:]
        m,a,px,ox,oy=P["bust"];h=np.zeros(a.shape,"f4");cv2.fillPoly(h,[(np.array([(350,75),(362,64),(385,61),(410,66),(422,85),(425,110),(448,126),(470,150),(485,178),(493,200),(498,232),(470,227),(445,212),(415,207),(385,213),(355,231),(322,236),(322,215),(328,190),(335,165),(345,130),(352,110)])*1.0575).astype("i4")],1);h=h*(a>.4);P["hat"]=(m,cv2.GaussianBlur(h,(0,0),1),px,433.,180.);P["clean"]=1
    for k,z in(("mount",(640,1536,3)),("snow",(1024,1024,3)),("boss",(1216,832,3)),("glove",(1216,832,3)),("desk",(1216,832,3)),("stack",(1216,832,3))):
        q=cv2.imread(f"o/{k}.png");IM[k]=q.astype("f4") if q is not None else np.full(z,150,"f4")
    IM["mount"]=grade(IM["mount"],1.05,1.05);IM["snow"]=grade(IM["snow"],1.24,.95).clip(0,250);b=IM["boss"];IM["boss"]=np.vstack([cv2.GaussianBlur(b[:130][::-1],(0,0),3),b]);q=IM["stack"];e_=cv2.GaussianBlur(cv2.resize(q[:,:60],(490,1216),interpolation=cv2.INTER_CUBIC),(0,0),2)*1.;f_=np.clip((np.arange(60)/59.),0,1)[None,:,None];IM["stack"]=np.hstack([e_[:,:430],e_[:,430:]*(1-f_)+q[:,:60]*f_,q[:,60:]*1.]).astype(q.dtype);IM["draw"]=drawing()
def street(cam): return S.back(cam)
def snow(cam,far=.05,hz=.34,z0=None):
    cx,cg,Z=cam;y0=int(cg-hz*Z);o=np.zeros((H,W,3),"f4");w=IM["mount"];s=max((max(y0,1)+20)/600,1.6);L=w.shape[1];n=max(1,min(H,y0));xs=((np.arange(W,dtype="f4")-W/2)/s+cx*Z*far/s+L*.70);xs=np.clip(np.abs(((xs+L)%(2*L))-L),0,L-1.01);ys=np.clip(610-(y0-np.arange(n,dtype="f4"))/s,0,638)
    o[:n]=cv2.remap(w,np.repeat(xs[None],n,0),np.repeat(ys[:,None],W,1),cv2.INTER_CUBIC)
    if y0<H:
        r=IM["snow"];q=np.arange(H-max(0,y0),dtype="f4")+max(0,-y0);d=1/(.16+q/(1.25*Z));X=(np.arange(W,dtype="f4")-W/2)[None]*d[:,None]*430/Z*.84+cx*344+500;Y=(d*430)[:,None]*1.2+0*X;m=lambda v:np.abs(v%2046-1023).astype("f4");g=cv2.remap(r,m(X),m(Y),cv2.INTER_AREA);e=np.clip(q/(.10*Z),0,1)[:,None,None];o[max(0,y0):]=np.array([236,230,226.],'f4')*(1-e)+g*e
        if y0>90:      # 숲 아래 눈 둔덕
            xx=((np.arange(W)-W/2)+cx*Z*.4)*300/Z+540;hh=(26+13*np.sin(xx*.011)+9*np.sin(xx*.027+1)+5*np.sin(xx*.061))*Z/300;yy=np.arange(y0-90,y0+1)[:,None];k=np.clip((yy-(y0-hh[None]))/7+.5,0,1)[...,None].astype('f4');o[y0-90:y0+1]=o[y0-90:y0+1]*(1-k)+np.array([236,230,226.],'f4')*k
    return o
rr=np.random.default_rng(2);FL=[(rr.uniform(0,1),rr.uniform(0,1),rr.uniform(.4,1.4),rr.uniform(0,6)) for _ in range(90)]
def flakes(o,t,v=0.,k=1.):
    l=np.zeros((H,W),"f4")
    for a,b,c,p in FL: cv2.circle(l,(int(((a*W+22*math.sin(t*1.3+p)-v*t*c*300)%W)),int((b*H+t*190*c)%H)),max(1,int(3.2*c)),.85,-1,cv2.LINE_AA)
    l=cv2.GaussianBlur(l,(0,0),1.2)[...,None]*k;return o*(1-l)+255*l
def tilt(o,deg,z=1.22,cy=1100): return cv2.warpAffine(o,cv2.getRotationMatrix2D((W/2,cy),deg,z),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def cable(o,z,cam,w=.022): cx,cg,Z=cam;y=cg-z*Z;return line(o,(0,y),(W,y),(52,50,48),max(2,w*Z))
def line(o,p,q,c,w):
    l=np.zeros((H,W),"f4");cv2.line(l,(int(p[0]*8),int(p[1]*8)),(int(q[0]*8),int(q[1]*8)),1,int(max(1,w)),cv2.LINE_AA,3);l=l[...,None];return o*(1-l)+np.array(c,"f4")*l
def seat(o,k,x,z,cam,sw=0.,r=0.,dx=0.,dz=-.03):
    """의자(원점=엉덩이 자리)와 앉은 사람을 매단 곳을 축으로 함께 흔든다"""
    c,n=math.cos(sw),math.sin(sw);h=2.95
    def hang(q,ax,az,ro=0): return thing(o,q,x+ax*c-(az-h)*n*-1*-1,z+h+(az-h)*c+ax*n,cam,-sw-ro)
    o=hang("chair",0,0)
    if k: o=hang(k,dx,dz,r)
    return o
def drawing():
    """설계도: 3D 모형의 윤곽을 연필 선으로"""
    p=np.full((1100,800,3),(196,216,228),"f4")+cv2.GaussianBlur(np.random.default_rng(3).normal(0,30,(1100,800,1)).astype("f4"),(0,0),3)[...,None]*1.5
    for i in range(0,800,40): p[:,i:i+1]-=9
    for i in range(0,1100,40): p[i:i+1]-=9
    l=np.zeros((1100,800),"f4")
    for g,(x,z),w in(("chair",(0,1.35),3.6),("siski",(.36,.10),2.8)):
        q=cv2.imread(f"g/{g}.png",-1);px=max(q.shape[:2])/w;s=260/px;im=cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY);im[q[...,3]<128]=255;e=np.maximum(cv2.Canny(cv2.GaussianBlur(im,(0,0),1.6),18,50),cv2.Canny(q[...,3],90,200));M=np.float32([[s,0,330-s*(q.shape[1]/2-x*px)],[0,s,840-s*(q.shape[0]/2+z*px)]]);l=np.maximum(l,cv2.warpAffine(cv2.dilate(e,np.ones((3,3),"u1")).astype("f4")/255,M,(800,1100),flags=cv2.INTER_AREA))
    cv2.line(l,(30,72),(770,72),1,4,cv2.LINE_AA);[cv2.circle(l,(x,72),14,1,3,cv2.LINE_AA) for x in(150,650)]
    for a,b in(((560,480),(560,930)),((90,960),(520,960))): cv2.arrowedLine(l,a,b,.8,2,cv2.LINE_AA,tipLength=.04);cv2.arrowedLine(l,b,a,.8,2,cv2.LINE_AA,tipLength=.04)
    for y,x1 in((1010,360),(1034,300),(1010,700),(1034,640),(560,700),(584,680),(608,710)): cv2.line(l,(x1-230 if y>900 else 590,y),(x1,y),.55,3)
    l=np.clip(cv2.GaussianBlur(l,(0,0),.8),0,1)[...,None];p=p*(1-l*.86)+np.array([70,46,34.])*l*.86;p[:6]*=.8;return p.clip(0,255)
def paper(o,x,y,s,r,stamp=0.):
    d=IM["draw"].copy()
    if stamp>0:
        q=Image.new("L",(420,210));g=ImageDraw.Draw(q);g.rounded_rectangle((12,12,408,198),20,outline=255,width=12);g.text((210,104),"통 과",font=F(110),fill=255,anchor="mm");q=np.asarray(q).astype("f4")/255*(.72+.28*(np.random.default_rng(1).random((210,420))>.16));M=cv2.getRotationMatrix2D((210,105),13,1);M[:,2]+=(330,480);a=cv2.warpAffine(q,M,(800,1100))[...,None]*.92;d=d*(1-a)+np.array([32,28,196.])*a
    a=np.ones(d.shape[:2],"f4");sh=np.zeros_like(d);o=put(o,sh,cv2.GaussianBlur(a*.5,(0,0),2),x+16,y+22,s,r,400,550);return put(o,d,a,x,y,s,r,400,550)
def fit(im,z,x=.5,y=.5,sx=0,sy=0):     # 그림 한 장을 화면에 채움
    h,w=im.shape[:2];s=max(W/w,H/h)*z;ox=(w*s-W)*x+sx;oy=(h*s-H)*y+sy;ox=min(max(ox,0),w*s-W);oy=min(max(oy,0),h*s-H);return cv2.warpAffine(im,np.float32([[s,0,-ox],[0,s,-oy]]),(W,H),flags=cv2.INTER_CUBIC)
def label(o,s,x,y,z=54,c=(255,255,255),bg=(20,24,32)):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im);f=F(z);w=d.textlength(s,f);d.rounded_rectangle((x-w/2-26,y-z*.72,x+w/2+26,y+z*.72),18,fill=bg);d.text((x,y),s,font=f,fill=c,anchor="mm");return np.asarray(im)[...,::-1].astype("f4")
def arrow(o,p,q,w=20,c=(20,120,255)):
    l=np.zeros((H,W),"f4");p,q=np.array(p,"f4"),np.array(q,"f4");d=(q-p)/np.linalg.norm(q-p);n=np.array([-d[1],d[0]]);e=q-d*w*2.4;pts=np.array([p+n*w/2,e+n*w/2,e+n*w*1.5,q,e-n*w*1.5,e-n*w/2,p-n*w/2]);cv2.fillPoly(l,[(pts*8).astype("i4")],1,cv2.LINE_AA,3);b=cv2.GaussianBlur(cv2.dilate(l,np.ones((9,9))),(0,0),2)[...,None];l=l[...,None];return (o*(1-b*.75)+20*b*.75)*(1-l)+np.array(c,"f4")*l
def bust(o,hx,hy,Z,r=0.): m,a,px,ox,oy=P["bust"];return put(o,m,a,hx,hy,Z/px,r,ox,oy)
CABZ=2.95
def liftline(u,cam,off,people,tw=(4.2,),hgt=.75,sw=None,gap=2.3):
    """눈밭 위 밧줄에 매달린 의자들. off: 밧줄이 움직인 거리"""
    o=snow(cam);cx,cg,Z=cam
    for x in tw: o=thing(o,"tower",x,0,cam) if 0 else put(o,*P["tower"][:2],W/2+(x-cx)*Z,cg,Z/P["tower"][2]*(hgt+CABZ)/3.62,0,*P["tower"][3:5])
    o=cable(o,hgt+CABZ,cam)
    for i,k in enumerate(people):
        x=(i-len(people)//2)*gap+off
        if abs(x-cx)*Z<W*.5+Z*1.2: o=seat(o,k,x,hgt,cam,(sw(i) if sw else .03*math.sin(u*2.2+i*1.7)))
    return o
def s2(t,u,D):       # 지금도 겨울마다 타는 → 눈 덮인 산으로
    k=ss(u,.55,1.15);z=ss(u,1.3,3.4);Z=mx(400,215,z);cam=(mx(.15,.3,z),mx(1430,1330,z),Z);v=1.5
    a=None
    if k<1:
        c2=(v*u+.15,)+cam[1:];a=street(c2);a=shade(a,v*u+.75,2.5,c2,.5,.13);a=thing(a,"truck",v*u-.05,.012*math.sin(t*19),c2)
        for q in(-.75,2.35): a=thing(a,"wheel",v*u-.05+q,.41,c2,v*u/.40)
        a=seat(a,"sit",v*u,.70,c2,.03*math.sin(u*3))
    if k>0:
        c2=(v*u+cam[0],)+cam[1:];b=snow(c2);h=.75
        for i in range(-1,4): b=put(b,*P["tower"][:2],W/2+(i*5.2+2.4-c2[0])*Z,cam[1],Z/P["tower"][2]*(h+CABZ)/3.62,0,*P["tower"][3:5])
        b=cable(b,h+CABZ,cam)
        for i,p in((-2,"si3"),(-1,"si2"),(1,"si4"),(2,"si2"),(0,"siski")): b=seat(b,p,v*u+i*2.3,mx(.70,h,k),c2,.03*math.sin(u*3+i))
        b=flakes(b,u,.2)
        if a is None: return b
        x=W*(1.25-1.5*k);w=np.clip((np.arange(W)-x)/110+.5,0,1)[None,:,None].astype("f4");e=np.exp(-((np.arange(W)-x)/60)**2)[None,:,None];return (a*(1-w)+b*w)*(1-e*.7)+255*e*.7
    return a
def s3(t,u,D):       # 밧줄 붙잡고 끌려 올라감 / 해진 장갑
    c=TT[3][2]-.10 if len(TT[3])>2 else D*.56
    if u<c:
        z=ss(u,0,c);Z=mx(400,215,ss(u,.3,c-.4));v=2.6;cam=(v*u+mx(.1,.15,z),1330,Z);o=snow(cam);rz=1.10
        for i,p in((-2,"tow3"),(-1,"tow2"),(1,"tow4"),(2,"tow3"),(0,"tow")):
            j=.030*math.sin(u*23)+.02*math.sin(u*37);x=v*u+i*1.95;o=shade(o,x+.1,.9,cam,.30,.06);o=line(o,(0,cam[1]-(1.07+.02+j*.5)*Z),(W,cam[1]-(1.07+.02+j*.5)*Z),(82,122,160),.034*Z) if i==-2 else o;o=thing(o,p,x,.02+j*.5,cam);o=dust2(o,x-.7,u+i*.37,cam)
        return flakes(tilt(o,11),u,.8)
    q=u-c;L=D-c;k=q/max(.1,L);sh=(1-.3*k);o=fit(IM["glove"],1.06+.16*k,.5,.45,5*math.sin(q*61)*sh,7*math.sin(q*47)*sh)
    g=np.random.default_rng(9);im=o.copy()
    for i in range(26):      # 튀어 나가는 실밥
        t0=g.uniform(-.2,L*.9);w=q-t0;a=g.uniform(-2.6,-.5);v=g.uniform(300,900);x0,y0=W*g.uniform(.35,.65),H*g.uniform(.38,.60)
        if 0<w<.9: x=x0+math.cos(a)*v*w;y=y0+math.sin(a)*v*w+900*w*w;b=w*9+i;im=line(im,(x,y),(x+26*math.cos(b),y+26*math.sin(b)),(70,104,146) if i%3 else (190,205,214),6)
    return im
def dust2(o,x,t,cam):    # 눈가루
    cx,cg,Z=cam;l=np.zeros((H,W),"f4")
    for i,(a,b,c,r) in enumerate(DU): w=(t*1.7+i/16)%1;cv2.circle(l,(int(W/2+(x-w*.9*c+a*.3-cx)*Z),int(cg-(w*(1-w)*1.1*c)*Z)),int(r*(.25+.5*w)*Z),.42*(1-w),-1)
    l=np.clip(cv2.GaussianBlur(l,(0,0),.04*Z),0,.8)[...,None];return o*(1-l)+250*l
def s4(t,u,D):       # 그림 / 비웃는 상사 / 무표정
    c=TT[4][2]-.05 if len(TT[4])>2 else D*.42;e=mx(c,D,.60)
    if u<c: k=ss(u,0,.35);z=u/c;o=fit(IM["desk"],1.15+.05*z)*.85;return paper(o,W/2+20,mx(2700,1120,k),1.10+.10*z,-.05+.03*z)
    if u<e: k=(u-c)/(e-c);j=abs(math.sin(u*17));return fit(IM["boss"],1.85+.17*ss(k),.57,0,3*math.sin(u*40),9*j)
    q=u-e;j=abs(math.sin(u*17));o=cv2.GaussianBlur(fit(IM["boss"],1.5,1,0,3*math.sin(u*40),9*j),(0,0),5);return bust(o,W*.72,2330+30*q,1300+60*q)
def s5(t,u,D):       # 서류 사이에 몰래
    IMs=IM["stack"];k=ss(u,-.25,1.95);h,w=IMs.shape[:2];sc=H/h*1.06;ox=350;oy=(h*sc-H)*.6;o=cv2.warpAffine(IMs,np.float32([[sc,0,-ox],[0,sc,-oy]]),(W,H),flags=cv2.INTER_CUBIC)*1.12;ye=.535*h*sc-oy;xe=(430+132)*sc-ox
    x=mx(-160,xe+560,k)+(5*math.sin(u*31) if .1<u<1.95 else 0);y=ye+4*math.sin(u*11);d=IM["draw"].transpose(1,0,2)[:,::-1];hh,ww=d.shape[:2];w0=720;h0=250
    p1=np.float32([[x-w0+110,y-h0*.5],[x,y-h0*.42],[x-40,y+h0*.42],[x-w0,y+h0*.5]]);M=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),p1);a=cv2.warpPerspective(np.ones((hh,ww),"f4"),M,(W,H),flags=cv2.INTER_LINEAR);q=cv2.warpPerspective(d,M,(W,H),flags=cv2.INTER_AREA)
    ys=np.arange(H);ed=np.convolve(np.pad(np.array([(lambda z:z[0] if len(z) else W)(np.nonzero(r_>95)[0]) for r_ in cv2.GaussianBlur(o,(0,0),2)[:,:,1]*(np.arange(W)>420)],'f4'),2,'edge'),np.ones(5)/5,'valid')+3;a=a*np.clip((ed[:,None]-np.arange(W)[None])/3+.5,0,1).astype("f4");m=o
    s_=np.roll(np.roll(a,26,0),-8,1);s_=cv2.GaussianBlur(s_,(0,0),12)[...,None]*.55;m=m*(1-s_);a=cv2.GaussianBlur(a,(0,0),.8)[...,None];m=m*(1-a)+q*a*.92
    hx=x-w0+150-1000*ss(u,2.0,2.4)
    if hx>-300: m0,a0,px,ox_,oy_=P["hand"];m=put(m,m0,a0,hx,y+30,900/px,-.03,ox_,oy_)
    r=ss(u,2.2,2.6)-ss(u,3.75,4.05)*.0
    if r>0: m=bust(m,W*.30+5*math.sin(u*3),mx(3600,2480,r),1500,.0)
    return m
def s6(t,u,D):       # 통과 도장 / 지나가 버리는 의자 / 모두 멈춤
    C=TT[6][2:] if len(TT[6])>2 else [1.7,5.0];c1,c2=C[0]-.08,C[1]-.05
    if u<c1: k=u-.55;o=fit(IM["desk"],1.15)*.85;j=10*math.exp(-9*k)*math.sin(k*60) if k>0 else 0;return paper(o,W/2+20+j,1100+j,1.16+.02*u,-.04,1 if k>0 else 0)
    if u<c2:         # 기다리는 사람 앞을 의자가 그냥 지나감
        q=u-c1;Z=330;cam=(.45,1420,Z);v=2.0;o=snow(cam);h=.60;o=put(o,*P["tower"][:2],W/2+(1.9-cam[0])*Z,cam[1],Z/P["tower"][2]*(h+CABZ)/3.62,0,*P["tower"][3:5]);o=cable(o,h+CABZ,cam);o=shade(o,.35,.9,cam,.3,.05);o=thing(o,"stski",.35,0,cam,.02*math.sin(q*7))
        for i in range(-6,3): o=seat(o,None,v*q+i*2.35+.2,h,cam,.03*math.sin(q*3+i))
        return flakes(o,u)
    q=u-c2;st=TT[6][4]-c2 if len(TT[6])>4 else (D-c2)*.55;v=1.5;off=v*q if q<st else v*st+.0;f=lambda i:.03*math.sin(q*2.2+i*1.7) if q<st else .20*math.exp(-1.3*(q-st))*math.sin((q-st)*5.4+i*.12);Z=mx(215,170,ss(q,0,D-c2));cam=(.2,1430,Z);o=liftline(q,cam,off-1.6,["si4","si2","si3","siski","si2","si4","siski","si3","si2","siski","si4"],(-4.6,-.9,2.8),.95,f);return flakes(tilt(o,8,1.16),u)
def s7(t,u,D):       # 뒤에서 와서 떠 간다
    tc=2.66;v=1.15;q=u-tc;Z=mx(250,440,ss(u,.5,tc));xc=-.20+v*q;cam=(mx(-.75,.15,ss(u,.3,tc)) if q<0 else .15+v*q*.75,1450,Z);h=.60+(0 if q<0 else .10*ss(q,0,.5)+.28*max(0,q-.3));sw=0 if q<0 else -.18*math.exp(-2.2*q)*math.sin(q*6.2);o=snow(cam)
    o=cable(o,3.55+(h-.60)*.9,cam)
    if q<0: o=seat(o,None,xc,h,cam);o=shade(o,.1,.9,cam,.3,.05);o=thing(o,"stski",0,0,cam,.015*math.sin(u*9));cx,cg,Z=cam;x=W/2+(xc-cx)*Z;o=arrow(o,(x-.95*Z,cg-.62*Z),(x-.38*Z,cg-.62*Z),24) if q<-.1 else o
    else: o=seat(o,"siski",xc,h,cam,sw,-.34*math.exp(-5*q),0,-.03+.22*math.exp(-5*q)*abs(math.cos(q*12)))
    return flakes(o,u)
def s8(t,u,D):       # 속도 시험: 느리게 / 빠르게 / 여름 / 직접
    c=TT[8][2] if len(TT[8])>2 else D*.42;c3=TT[8][3] if len(TT[8])>3 else D*.68;a=c*.45
    if u<a:          # 너무 느림: 밀리기만 함
        v=.75;tc=.45;q=u-tc;xc=-.20+v*q;x0=0 if q<0 else v*q;cam=(.35,1480,400);o=street(cam);o=shade(o,xc+.75,2.5,cam,.5,.13);o=thing(o,"truck",xc-.05,.012*math.sin(t*19),cam)
        for w in(-.75,2.35): o=thing(o,"wheel",xc-.05+w,.41,cam,xc/.40)
        o=seat(o,None,xc,.60,cam,-.05*ss(q,0,.5));o=shade(o,x0,.3,cam,.55,.05);o=thing(o,"stand",x0,0,cam,-.05*ss(q,0,.3)+.05*math.sin(q*9)*(q>0));return label(o,"너무 느리면, 밀리기만",W/2,470,56)
    if u<c-.06:      # 너무 빠름: 화면 밖으로
        q0=u-a;tc=.30;v=7.5;q=q0-tc;xc=-.20+v*q;cam=(.35,1480,330);o=street(cam);o=shade(o,xc+.75,2.5,cam,.5,.13);o=thing(o,"truck",xc-.05,.02*math.sin(t*23),cam,blur=v/24*cam[2]*.5)
        for w in(-.75,2.35): o=thing(o,"wheel",xc-.05+w,.41,cam,xc/.40,blur=v/24*cam[2]*.5)
        if q<0: o=seat(o,None,xc,.60,cam);o=thing(o,"stand",0,0,cam)
        else: o=seat(o,"fly",xc,.75+.4*min(q,1),cam,-.55*ss(q,0,.2),-.3,.03,.3);o=dust(dust(o,0,q,cam,2.),.6,q*.9,cam,2.)
        if q>.37:       # 사람이 나간 뒤 모자만 되돌아와 툭 떨어진다
            m,al,px,ox,oy=P["hat"];w=(q-.37)/.38;k=min(w,1);b=max(0,w-1);x=2.05-1.55*k-.10*ss(b,0,.5);zz=.13+(1.25*(1-k)+1.5*k*(1-k)) if w<1 else .13+.13*abs(math.sin(min(b,.5)*2*math.pi))*(b<.5);n=2*math.pi*(1-k)*1.0
            o=shade(o,x,.24,cam,.45,.04) if zz<.6 else o;o=put(o,m,al,W/2+(x-cam[0])*cam[2],cam[1]-zz*cam[2],1.7*cam[2]/px,n,ox,oy)
        return label(o,"너무 빠르면…",W/2,470,56)
    if u<c3-.05:     # 한여름 땡볕
        q=u-c;Z=1500+60*q;o=cv2.GaussianBlur(street((.8,1900,700)),(0,0),8);o=o*1.06+np.array([0,10,22.]);y,x=np.mgrid[0:H,0:W].astype("f4");l=np.exp(-(((x-930)**2+(y-120)**2)/(2*(330+20*math.sin(q*5))**2)))[...,None];o=o*(1-l*.8)+np.array([190,240,255.])*l*.95;o=bust(o,W/2-60,2085,Z,.01*math.sin(q*3));return sweat(o,q,Z)
    q=u-c3;return ride(q,.42,(.32 if q<.42 else .32+VT*(q-.42)*.93,1480,500))
def sweat(o,q,Z):
    s=Z/853.3;f=lambda x,y:(W/2-60+(x-P["bust"][3])*s*1.,2085+(y-P["bust"][4])*s)
    for i,(x,y) in enumerate(((385,262),(498,300),(392,322),(488,250))):
        w=(q*.55+i*.29)%1;X,Y=f(x,y+70*w*w);r=9+5*w
        for c,d in(((235,220,200),r),((255,250,245),r*.4)): cv2.ellipse(o,(int(X-(r-d)*.3),int(Y-(r-d)*.4)),(int(d*.72),int(d)),0,0,360,c,-1,cv2.LINE_AA)
    return o
def s9(t,u,D):       # 빨리 걷는 정도
    v=1.9;cam=(v*u+.45,1480,370);o=street(cam);x=v*u;o=shade(o,x+.75,2.5,cam,.5,.13);o=thing(o,"truck",x-.05,.012*math.sin(t*19),cam)
    for w in(-.75,2.35): o=thing(o,"wheel",x-.05+w,.41,cam,x/.40)
    o=seat(o,"sit",x,.70,cam,.03*math.sin(u*3));p=(u*3.9)%2;o=shade(o,x+1.22,.35,cam,.5,.05);o=thing(o,"wb" if p<1 else "wa",x+1.22,.03*abs(math.sin(math.pi*p)),cam,.02);return label(o,"시속 6~8km",W/2,470,58)
def s10(t,u,D):      # 지금 스키장: 무릎 뒤를 툭 / 모두 함께
    c=TT[10][2]-.08 if len(TT[10])>2 else D*.52;tc=3.02;v=1.7
    if u<c:
        q=u-tc;z=ss(u,.2,tc-.1)*(1-ss(q,-.02,.22));Z=mx(420,640,z);xc=-.20+v*q;cam=(mx(.2,.02,z)+(0 if q<0 else v*q*.8),mx(1450,1600,z),Z);h=.60+(0 if q<0 else .30*max(0,q-.2));o=snow(cam);o=cable(o,3.55+(h-.6),cam);sw=0 if q<0 else -.15*math.exp(-2.5*q)*math.sin(q*6.5)
        if q<0: o=seat(o,None,xc,h,cam);o=shade(o,.1,.9,cam,.3,.05);o=thing(o,"stmod",0,0,cam)
        else: o=seat(o,"simod",xc,h,cam,sw,-.25*math.exp(-6*q),0,-.03+.18*math.exp(-5*q)*abs(math.cos(q*12)))
        return flakes(o,u)
    q=u-c;L=D+1.0-c;k=ss(q,L*.42,L*.75);v=1.1
    if k<1: Z=mx(225,300,q/L);cam=(.2,1430,Z);a=liftline(q,cam,v*q-1.7,["simod","si2","simod","si3","siski","simod","si4","simod","si2"],(-1.5,2.9),.95);a=flakes(tilt(a,8,1.16),u)
    if q<L*.45: return a
    w=q-L*.45;Z=1420+70*w;hx=W/2-60;hy=2060+8*math.sin(w*4);o=cv2.GaussianBlur(snow((1.1*w,2100,620)),(0,0),6);C=(0,hy+.60*Z,Z);o=thing(o,"chair",(hx-W/2)/Z,.60,C,.012*math.sin(w*3));return flakes(bust(o,hx,hy,Z,.012*math.sin(w*3)),u,.2)
SC=[None,None,s2,s3,s4,s5,s6,s7,s8,s9,s10];ENDT=TT[10][1]+1.0;NF=int(ENDT*FPS)
def frame(n):
    t=n/FPS;b=[TT[i][0]-(.12 if i>1 else 0) for i in range(11)]+[ENDT]
    if t<b[2]: return S.frame(n,False)
    i=max(j for j in range(2,11) if t>=b[j]);return SC[i](t,t-b[i],b[i+1]-b[i]).clip(0,255).astype("u1")
if __name__=="__main__":
    init();o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for n in [int(x) for x in sys.argv[2].split(",")]: cv2.imwrite(f"{o}/{n:04d}.png",frame(n))
