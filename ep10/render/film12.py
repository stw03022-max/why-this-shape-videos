"""구명조끼 편 뒷부분(6.45초부터). 첫 장면은 shot12. python film12.py 나갈폴더 칸,칸"""
from shot12 import *
import shot12 as S1,json
SZ=dict(face=1)
def img(n): return cv2.imread(f"o/{n}.png")
def fit(m,cx,cy,z,sh=0,w=W,h=H):
    """그림에서 가운데 (cx,cy 0~1), 확대 z(1=화면 꽉)로 잘라 화면에"""
    s=max(w/m.shape[1],h/m.shape[0])*z;x=min(max(cx*m.shape[1]*s,w/2),m.shape[1]*s-w/2);y=min(max(cy*m.shape[0]*s,h/2),m.shape[0]*s-h/2)
    o=cv2.warpAffine(m,np.float32([[1/s,0,(x-w/2)/s],[0,1/s,(y-h/2)/s]]),(w,h),flags=(cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT).astype("f4");return cv2.GaussianBlur(o,(0,0),sh) if sh else o
YY,XX=np.mgrid[0:H,0:W].astype("f4");B2={};ZPRE=False
def over(o,l,a): a=a[...,None] if a.ndim==2 else a;return o*(1-a)+np.array(l,"f4")*a if not isinstance(l,np.ndarray) or l.ndim<3 else o*(1-a)+l*a
def txt(o,x,y,s,size,col=(255,255,255),a=1.,sw=5,anc="mm",box=None):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);l=Image.new("RGBA",im.size,(0,0,0,0));d=ImageDraw.Draw(l);f=F(size)
    if box: b=d.textbbox((x,y),s,font=f,anchor=anc);d.rounded_rectangle((b[0]-22,b[1]-14,b[2]+22,b[3]+14),16,fill=box+(int(225*a),));d.text((x,y),s,font=f,fill=col+(int(255*a),),anchor=anc)
    else: d.text((x,y),s,font=f,fill=col+(int(255*a),),anchor=anc,stroke_width=sw,stroke_fill=(16,18,24,int(255*a)))
    im=Image.alpha_composite(im.convert("RGBA"),l).convert("RGB");return np.asarray(im)[...,::-1].astype("f4")
def arrow(o,x0,y0,x1,y1,w=26,col=(60,190,255),a=1.):
    """도톰한 화살표(그림자, 밝은 줄)"""
    L=math.hypot(x1-x0,y1-y0)
    if L<w*1.2 or a<=0: return o
    ux,uy=(x1-x0)/L,(y1-y0)/L;hl=min(L*.6,w*2.1);nx,ny=-uy,ux;q=lambda t,s:((x0+ux*t+nx*s)*8,(y0+uy*t+ny*s)*8);P=np.int32([q(0,-w/2),q(L-hl,-w/2),q(L-hl,-w*1.15),q(L,0),q(L-hl,w*1.15),q(L-hl,w/2),q(0,w/2)])
    l=np.zeros((H,W),"f4");cv2.fillPoly(l,[P],1,cv2.LINE_AA,3);l=cv2.GaussianBlur(l,(0,0),1.2);sd=cv2.GaussianBlur(np.roll(l,(9,5),(0,1)),(0,0),9)*.45*a;o=o*(1-sd[...,None]);g=np.clip(((XX-x0)*nx+(YY-y0)*ny)/(w*1.15),-1,1);c=np.array(col,"f4")*(1.02-.26*g[...,None])+26*np.clip(1-np.abs(g+.45)*3,0,1)[...,None];return over(o,c.clip(0,255),l*a)
def ring_(o,x,y,r,a,w=9,col=(64,214,255)): l=np.zeros((H,W),"f4");cv2.ellipse(l,(int(x),int(y)),(int(r),int(r)),0,-90,-90+360*a,1,w,cv2.LINE_AA);sd=cv2.GaussianBlur(l,(0,0),6)*.5;o=o*(1-sd[...,None]);return over(o,col,cv2.GaussianBlur(l,(0,0),.8))
DD=os.environ.get("DD","d")
def zoom(o,cx,cy,z): return cv2.warpAffine(o.astype("f4"),np.float32([[z,0,W/2-cx*z],[0,z,H/2+30-cy*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def doll(n,u):
    i=int(round(u*24))
    while not os.path.exists(f"{DD}/{n}_{i:04d}.png") and i>0: i-=1
    m=cv2.imread(f"{DD}/{n}_{i:04d}.png",-1).astype("f4")
    if m.shape[0]!=H: m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)
    return m[...,:3],np.clip(m[...,3]/255,0,1),json.load(open(f"{DD}/{n}_{i:04d}.json"))
def wl(y,u,a=1.): return y+a*(7*np.sin(XX/57+u*3.1)+4*np.sin(XX/23-u*4.3)+3*np.sin(XX/140+u*1.7))
def split(top,bot,m,a,u,y=960,tint=(150,120,50),k=.30,amp=1.):
    """물 높이에 맞춘 반반 화면. 물 아래쪽 몸은 물빛으로"""
    e=wl(y,u,amp);b=np.clip((YY-e)/3,0,1)[...,None];o=top*(1-b)+bot*b;yy=np.clip((YY-e)/260,0,1)[...,None]
    dx=(5*np.sin(YY/31+u*4)*b[...,0]).astype("f4");m2=cv2.remap(m,XX+dx,YY,cv2.INTER_LINEAR);a2=cv2.remap(a,XX+dx,YY,cv2.INTER_LINEAR)[...,None]
    c=m2*(1-b*k*(.7+.5*yy))+np.array(tint,"f4")*b*k*(.7+.5*yy);ca=np.clip(np.sin(XX/38+2.2*np.sin(YY/45+u*1.3)+u*1.9)*np.sin(YY/33+2*np.sin(XX/52-u*1.1))*1.6-.75,0,1)[...,None]*b*np.exp(-yy*1.2);c=c+ca*48;o=o*(1-a2)+c*a2
    g=np.exp(-((YY-e)/5)**2)*.85+np.exp(-((YY-e-12)/16)**2)*.20;return over(o,(250,248,236),g)
def studio(u):
    if "st" not in B2: y=(YY/H)[...,None];B2["st"]=((np.array([206,196,182.])*(1-y)+np.array([232,226,216.])*y)*np.ones((H,W,1)),(np.array([150,122,46.])*(1-np.clip((y-.5)*2,0,1))+np.array([78,52,16.])*np.clip((y-.5)*2,0,1))*np.ones((H,W,1)))
    t,b=B2["st"];r=np.clip(np.sin(XX/150-YY/420+u*.35)*np.sin(XX/93-YY/300-u*.25),0,1)[...,None]*np.exp(-np.clip((YY-960)/520,0,9))[...,None];return t.astype("f4"),(b+r*30).astype("f4")
def motes(o,u,y0=990,s=3):
    R=np.random.default_rng(s);l=np.zeros((H,W),"f4")
    for _ in range(46): x,y,r,v=R.uniform(0,W),R.uniform(0,900),R.uniform(1.5,5),R.uniform(14,46);yy=y0+(y-v*u)%900;cv2.circle(l,(int(x+8*math.sin(u*2+y)),int(yy)),int(r),.42,-1,cv2.LINE_AA)
    return over(o,(250,244,226),cv2.GaussianBlur(l,(0,0),1.1))
# ---- 장면들 (u = 그 장면 시작부터 초)
def c_crew(u): return fit(img("crew"),.5,.56-.02*u,1.06+.085*u)
def vest_(): v=cv2.imread('d/vest0.png',-1).astype('f4');k=(v[...,:3].max(2)<110);k[:480]=False;k=cv2.GaussianBlur(cv2.dilate(k.astype('f4'),el(2)),(0,0),1.);v[...,3]*=1-.8*k;B2['vest']=v;return v
def c_sea(u):
    """빈 조끼만 떠다님. 위에서 비스듬히 본 바다"""
    m=img("sea");o=fit(m,.5+.012*u,.62,1.12+.035*u);o=water(o,700,u*.8,5.);v=B2.get("vest");v=vest_() if v is None else v;x,y=W/2+60+18*math.sin(u*1.1),1150+22*math.sin(u*1.9+.4);r=-8+7*math.sin(u*1.5);s=1.75*(1+.05*u)
    M=cv2.getRotationMatrix2D((450,450),r,s);M[:,2]+=(x-450,y-450);M=np.diag([1,.80]).astype("f8")@M;M[1,2]+=.20*y;a=cv2.warpAffine(v[...,3]/255,M,(W,H));c=cv2.warpAffine(v[...,:3],M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);c=grade(c,.86,1.0,(6,0,-6))
    ys=np.nonzero(a.max(1)>.5)[0];lo=ys.max()-34;e=lo+9*np.sin(XX/70+u*2.6)+5*np.sin(XX/23-u*3.4);sh=cv2.GaussianBlur(np.roll(a,(34,10),(0,1)),(0,0),20)[...,None]*.5;o=o*(1-sh)
    k=np.clip((YY-e)/9,0,1);A=a*(1-.85*k);o=over(o,c,A);n=cv2.resize(cv2.GaussianBlur(np.random.default_rng(3).random((H//7,W//7)).astype("f4"),(0,0),1.3),(W,H));n=np.clip((cv2.remap(n,XX+14*np.sin(YY/60+u*2),YY+10*np.sin(XX/70-u*1.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)-.42)*7,0,1)
    ed=np.clip(cv2.GaussianBlur((a>.6).astype('f4'),(0,0),9)*2.0,0,1)*(1-A)*np.clip((YY-ys.min()-.35*(lo-ys.min()))/120,0,1);o=over(o,(214,212,204),ed*n*.6);return grade(o,.97,1.02)
def head_cut():
    m=img("awake").astype("f4");h,w=m.shape[:2];yy,xx=np.mgrid[0:h,0:w]/float(w);A=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1).reshape(-1,6);bd=((yy<.55)&((xx<.12)|(xx>.88)))|(yy<.04);s=np.nonzero(bd.ravel())[0][::13];b=(A@np.linalg.lstsq(A[s],m.reshape(-1,3)[s],rcond=None)[0]).reshape(h,w,3);d=np.abs(m-b).max(2)
    G=np.full((h,w),cv2.GC_PR_BGD,"u1");G[d>26]=cv2.GC_PR_FGD;G[d>70]=cv2.GC_FGD;G[bd]=cv2.GC_BGD;cv2.grabCut(m.astype("u1"),G,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK);k=((G==1)|(G==3)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,el(5));l,lb,st,_=cv2.connectedComponentsWithStats(k);k=(lb==1+np.argmax(st[1:,4])).astype("u1");n,lb,st,_=cv2.connectedComponentsWithStats(1-k);k[np.isin(lb,[z for z in range(1,n) if st[z,4]<3000])]=1
    return m,cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))).astype("f4"),(0,0),1.)
POP=1.42
def c_awake(u):
    b=cv2.imread("old/pool.png");o=fit(b,.62,.60,1.42+.03*u,2.2);Y=1210;o=water(o,1010,u,6.,(W/2,Y+40,u-POP) if u>POP else None);w0=o.copy();o=S1.splash(o,W/2,Y,(u-POP)*.9+.03,.72) if u>POP else o
    if "aw" not in B2: B2["aw"]=head_cut()
    m,a=B2["aw"];s=.98;q=max(0,u-POP);up=1-math.exp(-9*q)*math.cos(8.5*q) if q>0 else 0;y=Y+470-20*ss(u,0,.9)+6*math.sin(u*9)*(q<=0)-up*620+7*math.sin(u*2.2);r=(5*math.sin(q*21)*math.exp(-3.2*q)) if q>0 else 3*math.sin(u*7);x=W/2+10*math.sin(u*2)
    M=cv2.getRotationMatrix2D((448,448),r,s*(1+.03*q));M[:,2]+=(x-448,y-448);A=cv2.warpAffine(a,M,(W,H));I=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);o=over(o,I,A);e=wl(Y+30,u,1.5)+(26*np.sin(XX/60-q*16)*math.exp(-3*q)*np.exp(-((XX-x)/360)**2) if q>0 else 0)
    k=np.clip((YY-e)/7,0,1)*np.clip(.62+(YY-e)/300,0,.96);o=over(o,w0,k);g=np.exp(-((YY-e)/7)**2)*.6*np.exp(-((XX-x)/390)**4);o=over(o,(250,248,238),g);l=np.zeros((H,W),"f4");R=np.random.default_rng(5)
    if q<=.25:   # 부글부글
        for _ in range(60): p=R.uniform(0,1);v=(u*R.uniform(1.4,2.6)+p)%1;cv2.circle(l,(int(x+R.normal(0,120)),int(Y+46+R.normal(0,22)-10*v)),int(4+22*v*R.uniform(.4,1)),.75*(1-v)**.5,2 if v>.35 else -1,cv2.LINE_AA)
        o=over(o,(250,248,238),cv2.GaussianBlur(l,(0,0),1.))
    if q>0:
        d=np.zeros((H,W),"f4")
        for _ in range(90):
            an,v,r_,dl=R.choice([-1,1])*R.uniform(.7,1.4),R.uniform(500,1500),R.uniform(1.5,5),R.uniform(0,.10);p=q-dl
            if p<=0: continue
            f=lambda p:(x+math.sin(an)*v*.62*p+an*150,Y-math.cos(an)*v*p+1900*p*p-60);(x1,y1),(x0,y0)=f(p),f(max(0,p-.013))
            if y1<Y+70: cv2.line(d,(int(x0),int(y0)),(int(x1),int(y1)),.85,max(1,int(r_*(1.1-.4*p))),cv2.LINE_AA)
        o=over(o,(252,250,244),cv2.GaussianBlur(d,(0,0),.9))
    return o
ARMP=np.float32([(74,238),(150,212),(236,186),(258,214),(238,262),(190,282),(120,304),(74,304)])*1152/700
DROP=.98
def c_arm(u):
    """들었다 놓으면 축 떨어지는 팔"""
    z=1.0+.05*u;o=fit(img("room") if os.path.exists("o/room.png") else img("pool"),.5,.52,1.03*z,1.4);Zm=436*z;fl=1500+20*u;top=fl-.865*Zm;X0=W/2+40
    if "slpb" not in B2:
        m,a,px,ox,oy=P["slp"];k=np.zeros(a.shape,"u1");cv2.fillPoly(k,[np.int32(ARMP)],1);k=cv2.GaussianBlur(k.astype("f4"),(0,0),1.);P["slpb"]=(m,a*(1-k),px,ox,oy);P["slpa"]=(m,a*k,px,ox,oy);B2["slpb"]=1
        t=cv2.imread("o/trol.png") if os.path.exists("o/trol.png") else cv2.imread("g/trol_in.png");ta=cv2.resize(cv2.imread("g/trol.png",-1)[...,3],(t.shape[1],t.shape[0])).astype("f4")/255;P["trol"]=(t.astype("f4"),ta,t.shape[1]/2.2,t.shape[1]/2,t.shape[0]/2+.50*t.shape[1]/2.2)
    q=u-DROP;at=(-.17,.93);bx,by=X0,top+.03*Zm;PV=(-.150,1.262);px=bx-(PV[1]-at[1])*Zm;py=by-(PV[0]-at[0])*Zm;v=max(0,q-.17);UP=-82
    ang=UP+1.8*math.sin(u*8) if q<0 else UP+(97-UP)*(q/.17)**2 if q<.17 else 97+34*math.exp(-2.3*v)*math.sin(7.6*v)
    l=np.zeros((H,W),"f4");cv2.ellipse(l,(int(X0),int(fl)),(int(1.05*Zm),int(.055*Zm)),0,0,360,1,-1);o=o*(1-cv2.GaussianBlur(l,(0,0),14)[...,None]*.5)
    hx,hy=px+.325*Zm*math.cos(math.radians(UP)),py+.325*Zm*math.sin(math.radians(UP));k=.90;o=put(o,"rb",hx+8,hy+(4*math.sin(u*8) if q<0 else -10*ss(q,0,.2)),Zm*k,.0,at=(.715,1.385))
    o=put(o,"trol",X0,fl,Zm*1.13);o=put(o,"slpb",bx,by-(7*math.exp(-9*v)*math.sin(30*v) if q>.17 else 0),Zm,math.pi/2,at=at);return put(o,"slpa",px,py,Zm,math.radians(90+72-ang),at=PV)
def c_ring(u):
    m,a,k=doll("r5",u);b=img("up");o=fit(b,.5,.5-.04*u/4,1.10+.05*u);o=cv2.remap(o,XX+9*np.sin(YY/80+u*2.6),YY+8*np.sin(XX/95-u*2.2),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);x,y=k["ring"]
    if .28<u<2.6: o=bubbles(o,x,y,(u-.28)*.75,430,.9)
    m=grade(m,.96,1.05)*.80+np.array([176,150,70.])*.20;ca=np.clip(np.sin(XX/44+2*np.sin(YY/50+u*1.2)+u*1.7)*np.sin(YY/38+2*np.sin(XX/60-u))*1.6-.8,0,1)[...,None]*34;o=over(o,m+ca,a);o=motes(o,u,500)
    if u>2.45: f=k["face"];o=ring_(o,f[0]-10,f[1],150+4*math.sin(u*6),ss(u,2.45,2.9),10);o=txt(o,f[0]+10,f[1]+215,"얼굴",58,(255,214,64),ss(u,2.7,2.95))
    return o
def c_even(u):
    m,a,k=doll("p6",u);t,b=studio(u);o=motes(split(t,b,m,a,u,k=.22),u)
    pts=[k["head"],k["chest"],k["hip"],k["knee"]];x0,x1=k["head"][0]+10,k["knee"][0]
    for i in range(5):
        x=x0+(x1-x0)*i/4;g=ss(u,.32+.07*i,.75+.07*i);y=1262+7*math.sin(u*4.2+i*.0);o=arrow(o,x,y+150*g,x,y-10,24,(52,186,255),g)
    f=k["face"];q=ss(u,1.25,1.5)
    if q>0: o=txt(o,f[0]-20,790-8*math.sin(u*5),"얼굴?",70,(255,214,64),q);o=ring_(o,f[0]-4,f[1]-12,92,ss(u,1.25,1.7),8)
    return zoom(o,455+12*u,960,1.20+.02*u)
def c_axis(u):
    m,a,k=doll("q6",u);t,b=studio(u+3);o=motes(split(t,b,m,a,u+2,k=.20),u,s=8);g=ss(u,.0,.3);n=.5+.5*math.sin(u*4.2)
    for s,x in((-1,k["sl"][0]),(1,k["sr"][0])): xx=W/2+s*385;o=arrow(o,xx,1360,xx,1090+8*n,44,(52,186,255),g)
    for nm,p in(("등",k["back"]),("가슴",k["chest"])): vx,vy=p[0]-W/2,p[1]-k["ring"][1];L=math.hypot(vx,vy)+1e-3;o=txt(o,W/2+vx/L*(L+118),k["ring"][1]+vy/L*(L+118),nm,68,(255,255,255),g,5)
    if u>2.95: q=ss(u,2.95,3.15);o=txt(o,W/2,1540,"앞뒤가 같아 안 뒤집힘",66,(255,214,64),q)
    return zoom(o,540,975,1.06+.012*u)
def c_other(u):
    """노란 조끼: 가슴은 뜨는데 머리만 파도에 잠김. 몸 높이(hz)와 물 높이를 견주어 잠긴 곳을 물빛으로"""
    n=min(81,int(round(u*24)))
    while not os.path.exists(f"{DD}/hz_{n:04d}.png") and n>0: n-=1
    m=cv2.imread(f"{DD}/hw_{n:04d}.png",-1).astype("f4");z=cv2.imread(f"{DD}/hz_{n:04d}.png",-1).astype("f4");kp=json.load(open(f"{DD}/hw_{n:04d}.json"))
    if m.shape[0]!=H: m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC);z=cv2.resize(z,(W,H),interpolation=cv2.INTER_LINEAR)
    a=np.clip(m[...,3]/255,0,1);za=np.maximum(z[...,3]/65535,1e-3);z=(z[...,0]/65535)/za*(1 if ZPRE else za)-.5
    o=fit(img("deep"),.40,.66-.012*u,1.45+.05*u,.8);o=water(o,300,u*.9,7.)
    X,Y=(XX-W/2)/420,(YY-960)/420;w=.026*np.sin(3.1*X+5.2*Y-4.6*u)+.016*np.sin(-6.3*X+3.4*Y-5.8*u)+.008*np.sin(13*X+9*Y+7*u)
    c=1.35*X*-.35+Y   # 파도 마루가 화면 위에서 아래로 지나감
    for t0,h in((.55,.085),(1.80,.10),(3.0,.07)): w=w+h*np.exp(-((c-(-.9+1.55*(u-t0)))/.42)**2)
    d=w-z;sub=1/(1+np.exp(-d/.006));dep=np.clip(d/.26,0,1)*sub
    q=np.clip(sub*(.50+.62*dep),0,.93)[...,None];dx=(9*sub*np.sin(YY/26+u*5)).astype("f4");dy=(6*sub*np.sin(XX/31-u*4)).astype("f4");mm=cv2.remap(m,XX+dx,YY+dy,cv2.INTER_LINEAR);aa=np.where(sub>.5,mm[...,3]/255,a)
    sh=cv2.GaussianBlur(np.roll(a,(46,16),(0,1)),(0,0),26)[...,None]*.42;o=o*(1-sh);bg=o.copy();col=mm[...,:3]*(1-q)+(bg*.75+np.array([92,84,30.])*.25)*q;o=over(o,col,np.clip(aa,0,1))
    nz=B2.get("fz")
    if nz is None: R=np.random.default_rng(8);nz=cv2.resize(cv2.GaussianBlur(R.random((H//6,W//6)).astype("f4"),(0,0),1.5),(W,H),interpolation=cv2.INTER_CUBIC);nz=(nz-nz.mean())/nz.std();B2["fz"]=nz
    n2=cv2.remap(nz,XX+16*np.sin(YY/70+u*2.2),YY+14*np.sin(XX/80-u*1.7)-60*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    ds=cv2.GaussianBlur(np.where(a>.5,d,0),(0,0),2.5);G=np.hypot(cv2.Sobel(ds,5,1,0,scale=.125),cv2.Sobel(ds,5,0,1,scale=.125))+2.5e-4;ed=np.exp(-(d/G/7)**2)*(a>.5)*np.clip(.75+n2*.35,.25,1);ed=cv2.GaussianBlur(ed.astype("f4"),(0,0),2.2);wide=np.clip(cv2.GaussianBlur(ed,(0,0),13)*2.6,0,1)*np.clip(.5+n2*.9,0,1);o=over(o,(244,242,234),np.clip(ed*.9+wide*.6,0,.9))
    hx,hy=kp["head"];f=ss(u,.95,1.2)*(1-ss(u,3.0,3.2))
    if f>0: b=14*math.sin(u*7);o=arrow(o,hx-120,hy-190+b,hx-120,hy-50+b,40,(40,190,255),f)
    o=o*(1-.38*np.exp(-((YY-300)/170)**2))[...,None];return grade(o,1.02,1.18)
def c_turn(u):
    m,a,k=doll("t8",u);t=fit(img("pool"),.5,.10,1.30+.02*u,4);b=B2.setdefault("und",fit(img("under"),.5,.42,1.15,2));bb=cv2.remap(b,XX+7*np.sin(YY/70+u*3),YY+6*np.sin(XX/85-u*2.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    o=motes(split(t,bb,m,a,u+1,k=.24,amp=1+.8*math.exp(-abs(u-4.4)*1.4)),u,s=5);c,bk=k["chest"],k["back"];g=ss(u,.5,1.5);f=1-ss(u,2.9,3.4)
    if f>0:
        o=arrow(o,c[0],c[1]+90+230*g+0*u,c[0],c[1]+64+6*math.sin(u*5),26+24*g,(40,170,255),min(1,u/.3)*f)
        if u<2.6: o=txt(o,c[0],c[1]+410,"가슴 쪽만 두껍게",62,(255,214,64),g*(1-ss(u,2.35,2.6)))
    if 2.5<u<5.0:   # 도는 방향
        q=ss(u,2.55,4.3);l=np.zeros((H,W),"f4");cx,cy=int(k["ring"][0]),int(k["ring"][1]);rx,ry=125,300;e=math.radians(120-300*q);cv2.ellipse(l,(cx,cy),(rx,ry),0,120,120-300*q,1,20,cv2.LINE_AA);tx,ty=cx+rx*math.cos(e),cy+ry*math.sin(e);dx,dy=rx*math.sin(e),-ry*math.cos(e);L=math.hypot(dx,dy);dx/=L;dy/=L
        if q>.05: cv2.fillPoly(l,[np.int32([(tx-dy*38,ty+dx*38),(tx+dy*38,ty-dx*38),(tx+dx*62,ty+dy*62)])],1,cv2.LINE_AA)
        fa=.95*(1-ss(u,4.6,5.0))*ss(u,2.5,2.7);sd=cv2.GaussianBlur(l,(0,0),9)*.45*fa;o=o*(1-(sd*(1-a*.85))[...,None]);o=over(o,(64,214,255),cv2.GaussianBlur(l,(0,0),.9)*(1-a*.88)*fa)
    if u>4.75: p=k["face"];o=ring_(o,p[0],p[1]+26,108,ss(u,4.75,5.15),9)
    return zoom(o,585,960,1.16+.012*u)
def c_neck(u):
    m,a,k=doll("n9",u);t=fit(img("sea"),.5,.16,1.3+.02*u,5);t=grade(t,1.12);q_=np.clip((YY-900)/900,0,1)[...,None];b=(np.array([128,112,52.])*(1-q_)+np.array([58,44,16.])*q_).astype("f4");b=b+np.clip(np.sin(XX/170-YY/380+u*.4)*np.sin(XX/88-YY/260-u*.3),0,1)[...,None]*np.exp(-q_*2.4)*26;e=k["nape"];o=motes(split(t,b,m,a,u,k=.30,tint=(120,98,44),amp=1.6),u,s=9);q=ss(u,1.65,2.2)
    if q>0:   # 기울기
        h,p=k["hip"],k["head"];dx,dy=p[0]-h[0],p[1]-h[1];x=h[0]+dx*(960-h[1])/dy if abs(dy)>1 else h[0];an=math.degrees(math.atan2(-dy,-dx if dx<0 else dx));l=np.zeros((H,W),"f4");cv2.ellipse(l,(int(x),960),(250,250),0,180,180+an*q,1,9,cv2.LINE_AA);cv2.line(l,(int(x),960),(int(x-330),960),1,6,cv2.LINE_AA);cv2.line(l,(int(x),960),(int(x-330*math.cos(math.radians(an))),int(960-330*math.sin(math.radians(an)))),1,6,cv2.LINE_AA);o=over(o,(64,214,255),cv2.GaussianBlur(l,(0,0),.8)*q);o=txt(o,x-250,1022,"약 45도",60,(255,214,64),q)
    return zoom(o,545,930,1.10+.02*u)

def icon(o,x,y,r,q,a=1.):
    """안 뒤집힘 표시: 도는 화살표에 빗금"""
    l=np.zeros((H,W),"f4");d=np.zeros((H,W),"f4");cv2.circle(d,(int(x),int(y)),int(r*1.32),1,-1,cv2.LINE_AA);o=over(o,(30,26,20),d*.62*a);cv2.ellipse(l,(int(x),int(y)),(int(r*.72),int(r*.72)),0,-40,215,1,int(r*.17),cv2.LINE_AA);an=math.radians(-40);px,py=x+r*.72*math.cos(an),y+r*.72*math.sin(an);cv2.fillPoly(l,[np.int32([(px-r*.36,py-r*.02),(px+r*.30,py+r*.12),(px+r*.10,py-r*.46)])],1,cv2.LINE_AA);o=over(o,(255,255,255),l*a)
    if q>0: l=np.zeros((H,W),"f4");e=2*q-1;cv2.line(l,(int(x-r),int(y-r)),(int(x+r*e),int(y+r*e)),1,int(r*.24),cv2.LINE_AA);o=over(o,(60,60,235),l*a)
    return o
RX=((.17,.50),(.39,.52),(.61,.50),(.83,.52))
VS=[(.413,.690),(.502,.505),(.647,.690),(.412,.310),(.617,.505),(.647,.310)]
def c_rent(u):
    """옆으로 훑다가 멈추고 표시를 찍음"""
    m=img("rent");z=1.50+.012*u+.035*ss(u,2.3,2.7);cx=.17+.345*ss(u,-.5,2.55)+.004*u;cy=.405;o=fit(m,cx,cy,z);v=.36*abs(ss(u+.02,-.5,2.55)-ss(u-.02,-.5,2.55))/.04
    sc=max(W/m.shape[1],H/m.shape[0])*z;f=lambda x,y:(x*m.shape[1]*sc-min(max(cx*m.shape[1]*sc,W/2),m.shape[1]*sc-W/2)+W/2,y*m.shape[0]*sc-min(max(cy*m.shape[0]*sc,H/2),m.shape[0]*sc-H/2)+H/2)
    for k,p in enumerate(VS):
        t0=2.62+.17*k;q=ss(u,t0,t0+.10)
        if q>0: x,y=f(*p);o=icon(o,x,y+8,88*(1.35-.35*q),ss(u,t0+.08,t0+.24),q)
    return o
def quad(p): return np.float32(p)
LB=[(104,360),(724,360),(726,833),(106,833)]      # 이름표 네 귀(그림 점). 그림을 보고 맞춤
def c_label(u):
    m=img("label").copy()
    if "lab" not in B2:
        w,h=940,717;t=Image.new("L",(w,h),0);d=ImageDraw.Draw(t);d.text((w/2,h*.33),"부력보조복",font=F(158),fill=255,anchor="mm");d.text((w/2,h*.62),"BUOYANCY AID",font=F(70),fill=205,anchor="mm");d.line((90,h*.75,w-90,h*.75),fill=150,width=4);d.text((w/2,h*.86),"수영할 줄 아는 사람용",font=F(52),fill=190,anchor="mm");M=cv2.getPerspectiveTransform(quad([(0,0),(w,0),(w,h),(0,h)]),quad(LB));k=cv2.warpPerspective(np.asarray(t),M,(m.shape[1],m.shape[0]),flags=cv2.INTER_AREA).astype("f4")/255
        hy=np.zeros((h,w),"f4");B2["lM"]=M;m=m.astype("f4");B2["lab"]=m*(1-k[...,None]*.86)+np.array([44,34,30.])*k[...,None]*.86
    x=B2["lab"].copy();q=ss(u,.55,1.15)
    if q>0:
        w,h=940,717;t=np.zeros((h,w),"f4");cv2.line(t,(70,int(h*.478)),(int(70+800*q),int(h*.473)),1,26);t=cv2.warpPerspective(t,B2["lM"],(x.shape[1],x.shape[0]));t=t[...,None];x=x*(1-t)+x*np.array([.30,.86,1.])*t
    return cv2.warpAffine(fit(x,.498,.49+.13*(1-ss(u,-.1,.5)),1.0+.06*ss(u,.2,2.4)),np.float32([[1,0,0],[0,1,-112]]),(W,H),borderMode=cv2.BORDER_REFLECT)
def c_safe(u):
    m,a,k=doll("m11",u);o=fit(img("top"),.5+.02*u,.5,1.12);o=cv2.remap(o,XX+8*np.sin(YY/60+u*2.6),YY+8*np.sin(XX/75-u*2.2),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);sh=cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,70],[0,1,95]]),(W,H)),(0,0),16)*.42;o=over(o,(120,80,20),sh)
    ed=cv2.dilate((a>.5).astype("u1"),el(9)).astype("f4");o=over(o,(255,252,240),cv2.GaussianBlur(np.clip(ed-a,0,1),(0,0),5)*.6);o=over(o,m,a)
    if u>.95: q=ss(u,.95,1.15);o=icon(o,W/2,1590,92,ss(u,1.25,1.5),q)
    return o
CUTS=[(6.45,"crew"),(8.02,"sea"),(10.72,"awake"),(13.52,"arm"),(16.95,"ring"),(21.03,"even"),(24.09,"axis"),(27.86,"other"),(31.14,"turn"),(37.18,"neck"),(40.36,"rent"),(44.80,"label"),(47.06,"safe"),(50.40,None)]
END=50.40;FADE={6.45:.20,16.95:.18,40.36:.20}
CAPS=[(6.55,7.56,"*구명조끼*를 입고도"),(7.56,8.52,"바다에서 숨진"),(8.52,9.42,"비행기 대원들"),(9.42,10.5,"때문이었습니다"),(10.86,12.10,"그런데 멀쩡한 사람은"),(12.10,13.5,"저절로 *고개를 듭니다*"),(13.62,14.36,"그래서 정말로"),(14.36,15.45,"*정신을 잃은 몸*이"),(15.45,16.8,"필요했던 겁니다!"),
(17.00,18.48,"몸에 두르는 *고리*를 입히자"),(18.48,19.18,"뜨긴 뜨는데"),(19.18,20.9,"얼굴이 *물속*이었습니다!"),(21.02,22.38,"물은 *밀어 올리기만* 하지"),(22.38,23.34,"어디가 *얼굴*인지는"),(23.34,24.0,"모르니까요"),(24.18,25.32,"앞뒤로 *똑같이* 뜨면"),(25.32,27.7,"엎드린 채로 *그냥 멈춥니다*"),
(28.0,29.1,"다른 조끼는 *머리*를"),(29.1,29.75,"못 받쳐서"),(29.75,31.05,"자꾸 물에 잠겼죠"),(31.28,31.75,"답은"),(31.75,32.80,"*가슴 쪽*을 더 뜨게"),(32.80,33.5,"하는 겁니다"),(33.50,34.26,"그러면 가슴이"),(34.26,35.1,"위로 올라오면서"),(35.1,37.0,"몸이 빙글 *뒤집힙니다!*"),(37.26,38.5,"*목 뒤*까지 받쳐 주면"),(38.5,40.25,"얼굴이 물 밖으로 나오죠"),
(40.5,41.84,"그런데 물놀이장에서"),(41.84,42.94,"빌리는 조끼 중엔"),(42.94,44.7,"이게 *안 되는* 게 많습니다!"),(44.95,46.44,"안쪽에 *부력보조복*이라고"),(46.44,47.10,"적혀 있으면"),(47.10,47.98,"뜨게는 해 줘도"),(47.98,50.4,"*뒤집어 주지는* 않습니다")]
SMALL=[(8.2,10.6,"제2차 세계 대전, 영국"),(17.2,20.9,"해군의 고리 모양 구명대 (시험 인형)")]
def shot(t):
    i=max(j for j,(s,_) in enumerate(CUTS) if s<=t+1e-6);s,n=CUTS[i];o=globals()["c_"+n](t-s)
    if s in FADE and t-s<FADE[s] and i: f=(t-s)/FADE[s];p=CUTS[i-1];o=o*f+globals()["c_"+p[1]](t-p[0])*(1-f)
    if i==0 and t-s<.2: f=(t-s)/.2;o=o*f+S1.shotC(t-S1.TB_)*(1-f)
    return o
def ff(n):
    t=n/24;o=shot(t);o=cap(o,t,CAPS)
    for a,b,s in SMALL:
        if a<=t<b: o=txt(o,W/2,440,s,42,(235,238,242),1,4)
    return np.clip(o,0,255).astype("u1")
