"""사진 세 장을 움직이는 장면으로. python anim.py 폴더 [장 번호,...]"""
import cv2,numpy as np,sys,os,math
W,H=1080,1920;I=lambda n:cv2.imread(f"in/{n}.png").astype("f4");pre,cr,wh=I("pre"),I("crash"),I("wheel");h,w=pre.shape[:2];k=w/800
FPS=24;TH=.86
ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
# 차만 오려내기(800 기준 좌표)
P=[(-5,370),(100,366),(250,372),(360,384),(398,398),(412,420),(506,530),(560,536),(640,552),(700,572),(730,598),(737,640),(734,690),(744,720),(764,790),(760,812),(700,826),(668,830),(664,870),(640,915),(590,932),(540,930),(490,900),(462,850),(456,828),(90,814),(88,835),(60,856),(-5,862)]
m=np.zeros((h,w),"u1");cv2.fillPoly(m,[np.int32(np.array(P)*k)],255);
# 유리창은 비운다(뒤 풍경은 그대로)
for G in([(-5,420),(36,424),(38,470),(34,538),(-5,540)],[(74,446),(130,446),(132,536),(76,542)],[(164,444),(330,446),(342,470),(342,498),(300,540),(240,545),(232,506),(166,510)],[(376,470),(420,522),(376,535)],[(406,424),(498,526),(440,520)]): cv2.fillPoly(m,[np.int32(np.array(G)*k)],0)
M=cv2.GaussianBlur(m.astype("f4")/255,(0,0),1.3)[...,None]
# 차 없는 빈 자리
bg=pre.copy();y0,y1=int(486*k),int(536*k);hs=int(505*k),int(714*k)
st=pre[y0:y1,int(515*k):int(712*k)];st=np.hstack([st,st[:,::-1]]);st=np.hstack([st]*4)[:,:int(716*k)];
back=cv2.imread("back.png").astype("f4");sk=pre[:int(364*k),:int(716*k)]
b=bg[:, :int(716*k)];b[int(300*k):y0]=cv2.resize(sk[int(180*k):int(300*k)],(b.shape[1],y0-int(300*k)))
b[y0:y1]=st
gt=pre[int(955*k):int(1130*k),int(0*k):int(560*k)];gt=np.hstack([gt,gt[:,::-1]])[:,:b.shape[1]];n=int(950*k)-y1;g2=np.vstack([gt[::-1],gt])[-n:] if 2*gt.shape[0]>=n else cv2.resize(gt,(b.shape[1],n));b[y1:int(950*k)]=cv2.resize(g2,(b.shape[1],n))*np.linspace(1.06,1.0,n)[:,None,None]
for y in(int(300*k),y1,int(950*k)):   # 이음매 풀기
    r=24;z=b[y-r:y+r].copy();b[y-r:y+r]=cv2.GaussianBlur(z,(0,0),9)
bg[:, :int(716*k)]=b
q0,q1,dy=int(585*k),int(835*k),int(262*k);x0=int(715*k);a_=np.ones((q1-q0,1,1),'f4');a_[-40:,0,0]=np.linspace(1,0,40);a_[:30,0,0]=np.linspace(0,1,30);bg[q0:q1,x0:]=bg[q0-dy:q1-dy,x0:].copy()*a_+bg[q0:q1,x0:]*(1-a_)
shd=np.zeros((h,w),"f4");cv2.ellipse(shd,(int(330*k),int(880*k)),(int(430*k),int(46*k)),0,0,360,1.,-1);shd=cv2.GaussianBlur(shd,(0,0),26)[...,None]
def shift(a,dx,dy=0.,s=1.,c=(0,0)): return cv2.warpAffine(a,np.float32([[s,0,c[0]*(1-s)+dx],[0,s,c[1]*(1-s)+dy]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def road(d):
    """d: 벽까지 남은 거리(800 기준 px). 흔들림 번짐은 여러 장을 겹쳐 만든다"""
    o=0;N=7;v=26. if d>0 else 0
    for i in range(N):
        x=-(d+v*(i/(N-1)-.5))*k;a=shift(M,x);a=a[...,None] if a.ndim==2 else a;s_=shift(shd,x);s_=s_[...,None] if s_.ndim==2 else s_;c=shift(pre,x);q=bg*(1-.62*s_);o=o+(q*(1-a)+c*a)/N
    return o
# 튀는 조각: 하늘 쪽 차이만
df=np.abs(cr-pre).max(2);z=np.zeros((h,w),"f4");cv2.fillPoly(z,[np.int32(np.array([(600,240),(716,240),(716,560),(640,560),(590,480)])*k)],1.);dm=cv2.GaussianBlur(((df>26)*z).astype("f4"),(0,0),1.2)[...,None].clip(0,1);cr0=cr*(1-dm)+pre*dm
rg=np.random.default_rng(5);BI=[(rg.uniform(560,735),rg.uniform(420,760),rg.uniform(-420,-60),rg.uniform(-560,-60),rg.uniform(3,10),rg.uniform(0,6),rg.uniform(-9,9),[(150,180,205),(120,130,135),(70,72,76),(205,205,200)][rg.integers(0,4)]) for _ in range(46)]
def crash(t):
    """부딪힌 뒤 t 초"""
    e=1-math.exp(-t*5);s=.55+.62*e+.05*t;c=(735*k,640*k);a=shift(dm,0,0,s,c);a=a[...,None];o=cr0*(1-a)+shift(cr,0,0,s,c)*a
    ts=.35*t+.16*(1-math.exp(-t*6))      # 느린 화면
    for x,y,vx,vy,r,p,wv,col in BI:
        X=(x+vx*ts)*k;Y=(y+vy*ts+520*ts*ts)*k;an=p+wv*ts*2;pt=np.array([[math.cos(an+q)*r*k*f,math.sin(an+q)*r*k*f*abs(math.cos(p+wv*ts))+0.] for q,f in((0,1),(1.7,.7),(2.9,1.1),(4.4,.6))])+[X,Y];cv2.fillPoly(o,[np.int32(pt*8)],[float(q) for q in col],cv2.LINE_AA,3)
    d=np.zeros((h//8,w//8),"f4")
    for x,y,r in((730,690,70),(715,600,90),(690,800,60),(740,520,70)): cv2.circle(d,(int((x-60*e)*k/8),int((y-90*e)*k/8)),int(r*(.5+1.1*e)*k/8),1.,-1)
    d=cv2.resize(cv2.GaussianBlur(d,(0,0),12),(w,h))[...,None]*.55*math.exp(-t*1.3);return o*(1-d)+np.array([196,200,204.])*d
def view(a,cx,cy,z,rot=0.):
    """800 기준 (cx,cy) 를 가운데로 z 배 확대해 1080x1920"""
    s=W/(800*k)*z;c,n=math.cos(rot)*s,math.sin(rot)*s;hw=400/z;hh=711/z;cx=min(max(cx,hw+4*abs(rot)*100),800-hw-4*abs(rot)*100);cy=min(max(cy,hh+3),1422-hh-3);X,Y=cx*k,cy*k
    return cv2.warpAffine(a,np.float32([[c,-n,W/2-c*X+n*Y],[n,c,H/2-n*X-c*Y]]),(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def glow(a,u,dim):
    """기둥만 살리고 나머지는 어둡게, 빛이 앞으로 타고 간다"""
    g=a.mean(2,keepdims=True);o=(a*.35+g*.65)*(1-.45*dim);A0=np.array((352,566.));B0=np.array((596,728.));q=A0+(B0-A0)*u;L=np.zeros((h,w),"f4");pt=lambda v:tuple(int(x*k*8) for x in v)
    cv2.line(L,pt(A0),pt(q),1.,int(15*k),cv2.LINE_AA,3);core=cv2.GaussianBlur(L,(0,0),2)[...,None];hal=cv2.GaussianBlur(cv2.resize(L,(w//4,h//4)),(0,0),9);hal=cv2.resize(hal,(w,h))[...,None]
    sh=np.zeros((h,w),"f4");cv2.line(sh,pt(A0+[2,-4]),pt(q+[2,-4]),1.,int(4*k),cv2.LINE_AA,3);sh=cv2.GaussianBlur(sh,(0,0),3)[...,None]
    c=np.array([18,60,245.]);o=o*(1-core)+c*core+np.array([90,150,255.])*sh*.55+c*hal*.55;return o.clip(0,255)
def frame(f):
    t=f/FPS;sway=lambda a,b:a*math.sin(t*b)
    if t<.48:
        u=t/.48;return view(wh,400,870-40*u,1.02+.20*u*u,.010-.02*u)
    if t<TH: return view(road(330*(TH-t)/(TH-.48)),430,700,1.06+.05*(t-.48),0)
    if t<2.62:
        q=t-TH;z=ss(q,.42,1.55);sk=26*math.exp(-q*6);return view(crash(q),430+sk*math.sin(q*85)*.5-100*z,700+sk*math.cos(q*71)*.6-104*z,1.08+.05*math.exp(-q*7)+.42*z+.03*q)
    q=t-7.375;u=ss(q,.25,1.25);return view(glow(pre,u,ss(q,0,.35)),395+70*ss(q,0,1.6),655,1.36+.10*q)
AI=list(range(0,63))+list(range(177,215))
if __name__=="__main__":
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for f in ([int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else AI): cv2.imwrite(f"{o}/{f:05d}.png",frame(f).clip(0,255).astype("u1"))
