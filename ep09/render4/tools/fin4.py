"""스키 리프트 편 마무리. python fin9.py caps | sound 나올.wav | film 글자없는.mp4 소리.wav 나올.mp4"""
import sys,os,json,subprocess as sp,numpy as np;R_=os.environ.get("REPO","/home/user/why-this-shape-videos");sys.path[:0]=[R_+"/ep06/scripts"]
W,H,FPS=1080,1920,24;TT=[r[1:] for r in json.load(open("times.json"))];A=lambda i,x:TT[i][0]+x
W_=json.load(open("words.json"));q=lambda i,w:next(b for a,b,_ in W_[i] if a.startswith(w))
CUT=json.load(open("edl.json"));NF=CUT["NF"];DUR=NF/FPS;G={k:v/FPS for k,v in CUT["at"].items()}
CAP=[[("이 사람은 *지금*",0),("트럭에 매달린 *의자*에",q(0,"트럭")),("*일부러 치이는* 중입니다!",q(0,"일부러"))],
[("*한여름*에",0),("*롤러스케이트*까지 신고요",q(1,"롤러")),("장난이 *아닙니다!*",q(1,"장난"))],
[("지금도 *겨울마다* 타는",0),("*스키장 의자 리프트*를",q(2,"스키장")),("*처음* 만드는 중이거든요",q(2,"처음"))],
[("그때는 흔히",0),("*움직이는 밧줄*을",q(3,"움직")),("*손*으로 붙잡고 올라갔습니다",q(3,"손으로")),("새 장갑도",q(3,"새")),("*하루를 못 버틸* 정도로요!",q(3,"하루"))],
[("그래서 *의자*에 앉으려는데",0),("의자가 *멈추질 않습니다!*",q(4,"의자가"))],
[("전부 *밧줄 하나*에 물려 있어서",0),("하나를 세우면",q(5,"하나를")),("*다 같이* 멈추거든요",q(5,"다"))],
[("그래서 움직이는 의자가",0),("*뒤에서* 와서",q(6,"뒤에서")),("사람을 *떠 가게* 했습니다",q(6,"사람을"))],
[("그런데 *빠르면*",0),("사람을 *세게 치고*",q(7,"사람")),("*느리면*",q(7,"느리")),("줄이 *줄지를* 않습니다",q(7,"줄이"))],
[("*눈 대신*",0),("*롤러스케이트*를 신고",q(8,"롤러")),("*직접 치이면서*",q(8,"직접")),("재 본 겁니다!",q(8,"재"))],
[("답은",0),("*빨리 걷기*와 *뛰기*",q(9,"빨리")),("*딱 그 사이*였습니다",q(9,"딱"))],
[("*두 배*나 빠른",0),("요즘 *고속 리프트*는",q(10,"요즘")),("왜 *안 아플까요?*",q(10,"왜"))],
[("*승강장*에 들어오면",0),("의자가 밧줄을 *놓아 버립니다!*",1.20),("*천천히* 사람을 태우고",3.62),("다시 *꽉* 물고 올라가죠",5.14)],
[("의자는 *여전히*",0),("*뒤에서* 와서",q(12,"뒤에서")),("무릎 뒤를 *툭* 칩니다",q(12,"무릎"))]]
T2=[r[:2] for r in TT]
SM=[(0,2.2,"1936년 여름, 미국 (재연)")]
LB=[(G["8a"]+.1,G["8b"]-.04,"너무 빠르면",540,436),(G["8b"]+.05,G["9"]-.04,"너무 느리면",540,436),(G["10"]+.35,G["11"]-.04,"빨리 걷기",205,640),(G["10"]+.35,G["11"]-.04,"뛰기",885,640),(G["10"]+1.15,G["11"]-.04,"의자: 시속 6~8km",540,436)]
def tag(s,x,y,z=52):
    from PIL import Image,ImageDraw;im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im);f=fnt(z);w=f.getlength(s);d.rounded_rectangle((x-w/2-26,y-16,x+w/2+26,y+z+20),20,fill=(18,22,32,215));d.text((x-w/2,y),s,font=f,fill=(255,255,255,255));return np.asarray(im).astype("f4")
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(TT[i][1]+.30,TT[i+1][0]-.04) if i<12 else TT[12][1]+.25
        for k,(x,t) in enumerate(q): C.append([max(0,A(i,t)-.03) if (i or k) else 0,A(i,q[k+1][1])-.03 if k<len(q)-1 else e,x])
    ln=lambda s:len(s.replace("*",""))
    for _ in range(5):
        for p,q in zip(C,C[1:]):
            need=ln(p[2])/9-(p[1]-p[0]);room=(q[1]-q[0])-ln(q[2])/9
            if need>0 and room>0 and q[0]-p[1]<.05: m=min(need+.005,room,.24);p[1]+=m;q[0]+=m
    return [[round(a,3),round(b,3),s] for a,b,s in C]
def fnt(z): from PIL import ImageFont;return ImageFont.truetype(R_+"/ep06/render/NanumSquareB.ttf",z)
def draw(s,z=82,y=300):
    from PIL import Image,ImageDraw;im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im);p=s.replace("*","")
    while fnt(z).getlength(p)>960: z-=2
    f=fnt(z);x=(W-f.getlength(p))/2
    for k,q in enumerate(s.split("*")): d.text((x,y+(82-z)/2 if y==300 else y),q,font=f,fill=(255,214,64,255) if k%2 else (255,255,255,255),stroke_width=max(4,z//12),stroke_fill=(16,18,24,255));x+=f.getlength(q)
    from PIL import ImageFilter
    m=im.getchannel("A").filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.60));g=Image.new("RGBA",(W,H),(10,14,24,0));g.putalpha(m);im=Image.alpha_composite(g,im)
    return np.asarray(im).astype("f4"),z
def check():
    C=captions();ok=True
    for a,b,s in C: n=len(s.replace("*",""));v=n/(b-a);z=draw(s)[1];bad=v>9.6 or z<66;ok&=not bad;print(f"{a:6.2f}~{b:6.2f} {v:4.1f}자/초 {z}px {s}","<- 문제" if bad else "")
    for p,q in zip(C,C[1:]): ok&=q[0]>=p[1]-1e-6
    print("자막 합격" if ok else "자막 불합격");return ok
def film(src,wav,out):
    R=sp.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE);E=sp.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-i",wav,"-c:v","libx264","-crf","20","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart","-shortest",out],stdin=sp.PIPE)
    I=[(a,b,draw(s)[0]) for a,b,s in captions()]+[(a,b,draw(s,42,408)[0]) for a,b,s in SM]+[(a,b,tag(s,x,y)) for a,b,s,x,y in LB];I=[(a,b,(lambda ys:(ys[0],ys[-1]+1,i[ys[0]:ys[-1]+1]))(np.nonzero(i[...,3].any(1))[0])) for a,b,i in I];n=0
    while True:
        q=R.stdout.read(W*H*3)
        if len(q)<W*H*3: break
        t=n/FPS;F=np.frombuffer(q,np.uint8).reshape(H,W,3).copy()
        for a,b,(y0,y1,i) in I:
            if a<=t<b: k=min(1,(t-a)/.08+.5) if a>0 else 1;l=i[...,3:]/255*k;F[y0:y1]=(F[y0:y1]*(1-l)+i[...,:3]*l).astype("u1")
        E.stdin.write(F.tobytes());n+=1
    E.stdin.close();assert E.wait()==0;print(out,n,"장")
ID=[0,1,2,4,5,6,7,8,9,10,11,12,13]
def sound(out):
    import soundfile as sf,mix;from scipy.signal import butter,sosfilt,resample_poly
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n)
    N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
    for i in range(13):
        w,sr=sf.read("vt/vf/v0.wav" if ID[i]==12 else f"vf/v{ID[i]}.wav");w=w if w.ndim==1 else w.mean(1);w=resample_poly(w,SR,sr) if sr!=SR else w;j=int(TT[i][0]*SR);assert abs(len(w)/SR-(TT[i][1]-TT[i][0]))<.03,i;v[j:j+len(w)]+=w[:n-j]
    v*=.9/np.abs(v).max()
    def put(a,at,g=1.,pan=0.):
        j=int(at*SR)
        if j<0: a=a[-j:];j=0
        m=min(len(a),n-j)
        if m>0: x[j:j+m,0]+=a[:m]*g*(1-pan*.5);x[j:j+m,1]+=a[:m]*g*(1+pan*.5)
    T_=lambda d:np.arange(int(d*SR))/SR
    def boom(at,g=.5,f=44,d=.9): q=T_(d);put(np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f+70*np.exp(-q*22))/SR)*np.exp(-q*4.2/d))+.30*N(bp(nz(len(q)),90,900))*np.exp(-q*24),at,g)
    def tick(at,g=.10,f=900,pan=0): q=T_(.05);put(np.sin(2*np.pi*f*q)*np.exp(-q*110)+.5*N(bp(nz(len(q)),700,2600))*np.exp(-q*140),at,g,pan)
    def bell(at,g=.1,f=523,d=1.6): q=T_(d);put(sum(np.sin(2*np.pi*f*h*q)*a*np.exp(-q*k) for h,a,k in((1,1,3),(2.01,.35,5),(3.02,.12,8)))*np.minimum(1,q*200),at,g)
    def swell(a,b,lo,hi,g,up=1.6,pan=None): m=int((b-a)*SR);q=np.linspace(0,1,m);[put(N(bp(nz(m),lo,hi))*q**up*np.minimum(1,(1-q)*30),a,g,p) for p in((-.6,.6) if pan is None else (pan,))]
    def puff(at,g=.5,lo=120,hi=1400,k=9,d=.7,pan=0.): q=T_(d);put(N(bp(nz(len(q)),lo,hi))*np.exp(-q*k)*np.minimum(1,q*150),at,g,pan)
    def creak(at,g=.10,f=140,d=.32): q=T_(d);p=np.cumsum(f*(1+.5*q/d)+18*np.sin(q*70))/SR;put(np.tanh(3*np.sign(np.sin(2*np.pi*p))*np.abs(np.sin(2*np.pi*p))**6)*np.hanning(len(q)),at,g)
    def ring(at,g=.10,f=410,d=1.1): q=T_(d);put(sum(np.sin(2*np.pi*f*h*q+k)*z*np.exp(-q*(4+3*k)) for k,(h,z) in enumerate(((1,1),(2.76,.6),(5.40,.35),(8.93,.18))))*np.minimum(1,q*400),at,g)   # 철판이 울리는 소리
    def scrape(a,b,g=.2): m=int((b-a)*SR);q=np.linspace(0,1,m);put((N(bp(nz(m),700,3000))+.6*N(bp(nz(m),200,600)))*(.75+.25*np.sin(q*(b-a)*95))*np.minimum(1,q*14)*np.minimum(1,(1-q)*6),a,g)
    def clink(at,g=.10,f=2300,pan=0.): q=T_(.40);put(sum(np.sin(2*np.pi*f*h*q+k)*z*np.exp(-q*(13+9*k)) for k,(h,z) in enumerate(((1,1),(1.52,.6),(2.41,.35))))*np.minimum(1,q*900),at,g,pan)   # 쇠젓가락이 부딪는 소리
    def wood(at,g=.10,f=620,pan=0.): q=T_(.09);put(np.sin(2*np.pi*f*q)*np.exp(-q*75)+.35*N(bp(nz(len(q)),500,2200))*np.exp(-q*90),at,g,pan)
    def thud(at,g=.5): boom(at,.8*g,62,.35);puff(at,.35*g,150,900,22,.18)     # 몸이 닿는 둔한 소리
    def env(m,a=.12,b=.12): q=np.arange(m)/SR;return np.minimum(1,np.minimum(q/a,(m/SR-q)/b)).clip(0)
    def wind(a,b,lo,hi,g): m=int((b-a)*SR);q=np.arange(m)/SR;[put(N(bp(nz(m),lo,hi))*env(m,.2,.2)*(.75+.25*np.sin(q*2.3+k*2)),a,g,p) for k,p in enumerate((-.7,.7))]
    def roll(a,b,s0,s1,g=.3,k=1.):      # 달리는 기차: 낮은 울림 + 덜컹덜컹. s 는 초당 레일 이음매 수
        m=int((b-a)*SR);u=np.linspace(0,1,m);s=s0+(s1-s0)*u;put(N(bp(nz(m),40,170))*env(m,.05,.08)*(s/max(s0,s1))**.6,a,g);put(N(bp(nz(m),300,1100))*env(m,.05,.08)*(s/max(s0,s1)),a,g*.22);p=np.cumsum(s)/SR;c0=0
        for z in range(int(p[-1])+1):
            i=int(np.searchsorted(p,z+.15))
            if i>=m: break
            for d,h in((0,1.),(.12*1.6/max(s[i],.5),.8)): boom(a+i/SR+d,g*.62*h*k,95,.13);tick(a+i/SR+d,g*.20*h*k,420)
    def screech(a,b,g=.1,f=900):       # 쇠가 바퀴를 무는 소리
        m=int((b-a)*SR);q=np.arange(m)/SR;p=2*np.pi*np.cumsum(f*(1-.18*q/(b-a))+14*np.sin(q*37))/SR;put((np.sin(p)*.6+np.sin(2.01*p)*.25+N(bp(nz(m),700,2600))*.7)*env(m,.12,.35),a,g)
    def hiss(a,b,g=.2,k=1.5,lo=1200,hi=6500): m=int((b-a)*SR);u=np.linspace(0,1,m);[put(N(bp(nz(m),lo,hi))*np.exp(-u*k)*env(m,.01,.15),a,g,p) for p in(-.4,.4)]
    def whistle(a,b,g=.2):
        m=int((b-a)*SR);q=np.arange(m)/SR;f=1+.012*np.sin(q*34)-.05*np.exp(-q*14);put((sum(np.sin(2*np.pi*np.cumsum(h*f)/SR+h)*z for h,z in((311,1),(370,.8),(466,.8),(622,.45),(740,.3)))/3+.35*N(bp(nz(m),500,3500)))*env(m,.05,.25),a,g)
    def clamp(at,g=.3): thud(at,g);ring(at,.22*g,310,.5);clink(at+.02,.12*g,1300)
    def crash(at,g=1.): boom(at,.95*g,46,1.);puff(at,.60*g,200,2600,10,.6);ring(at+.01,.16*g,250,1.3);creak(at+.05,.14*g,120,.5);[clink(at+.05+rg.uniform(0,.4),.05*g,rg.uniform(1100,2200),rg.uniform(-.7,.7)) for _ in range(9)]
    def steps(a,b,g=.16,r=2.88): [ (wood(c,g*rg.uniform(.8,1.1),rg.uniform(300,380)),boom(c,g*.9,105,.10)) for c in np.arange(a,b,1/r)]
    def burst(at,g=1.): boom(at,.85*g,54,.7);puff(at,1.0*g,300,4200,9,.6);hiss(at+.02,at+1.1,.42*g,2.6)
    def glass(at,g=1.,d=2.2,k=230):      # 유리가 터지고 쏟아지는 소리
        q=T_(.9);put(N(bp(nz(len(q)),1800,9000))*np.exp(-q*13),at,.62*g);put(N(bp(nz(len(q)),900,5000))*np.exp(-q*5),at+.05,.26*g)
        for c in np.r_[at+rg.exponential(.10,k//2),rg.uniform(at+.2,at+d,k)]:
            f=rg.uniform(2300,8000);q=T_(.12);put((np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.47*q))*np.exp(-q*rg.uniform(28,90)),c,g*rg.uniform(.012,.06)*(1.3 if c<at+.3 else .6*max(.15,1-(c-at)/d)),rg.uniform(-.8,.8))
    def rimhit(at,g=1.): boom(at,.62*g,62,.4);ring(at,.20*g,187,.8);clink(at+.01,.08*g,1130)
    def crowd(a,b,g=.1,rise=0.): m=int((b-a)*SR);q=np.arange(m)/SR;[put(.42*N(bp(nz(m),180,900))*env(m,.12,.25)*(1+.25*np.sin(q*5+np.sin(q*2.3)+p))*((q/(b-a))**rise if rise else 1),a,g,p) for p in(-.6,.6)]
    def ref(at,d=.45,g=.16): m=int(d*SR);q=np.arange(m)/SR;p=2*np.pi*np.cumsum(2550+170*np.sign(np.sin(2*np.pi*31*q)))/SR;put((np.sin(p)+.35*np.sin(2*p*.76)+.35*N(bp(nz(m),2000,5000)))*env(m,.02,.06),at,g)
    def boing(at,g=.2,f=170,d=.7): q=T_(d);put(np.sin(2*np.pi*np.cumsum(f*(1+.45*np.exp(-q*6)*np.sin(q*2*np.pi*13)))/SR)*np.exp(-q*5.5)+.35*np.sin(2*np.pi*f*3.02*q)*np.exp(-q*11),at,g)
    # 장면 소리
    def cicada(a,b,g=.05): m=int((b-a)*SR);q=np.arange(m)/SR;[put(N(bp(nz(m),4200,6800))*(.5+.5*np.sin(2*np.pi*7*q+p)**2)*env(m,.1,.15),a,g,p) for p in(-.6,.6)]
    def engine(a,b,g=.16,f=27,up=0.): m=int((b-a)*SR);q=np.arange(m)/SR;p=2*np.pi*np.cumsum(f*(1+up*q/(b-a)))/SR;put(np.tanh(2.2*(np.sin(p)+.6*np.sin(2*p+1)+.4*np.sin(3*p)))*env(m,.12,.2),a,g);put(N(bp(nz(m),120,700))*(.6+.4*np.sin(p))*env(m,.12,.2),a,g*.6)
    AC=[]
    def bonk(at,g=1.): AC.append((at,g))
    def _bonk(at,g=1.): boom(at,.62*g,80,.4);puff(at,.32*g,200,1500,34,.2);boing(at+.05,.26*g,150,.6);[clink(at+.08+.07*k,.05*g,1100+300*k) for k in range(3)]
    B=[max(0,TT[i][0]-.12) for i in range(13)]+[DUR]
    g=G;K=json.load(open("cue.json"))
    # 1~2 거리 (첫 장면 그대로)
    cicada(0,g["3"]+.3,.05);engine(0,4.35,.15);engine(4.35,g["3"]+.2,.09);bonk(.62,1.);swell(1.86,2.05,300,1800,.12);bonk(2.86,1.);creak(4.6,.08,130,.5);creak(5.5,.07,150,.5);boing(6.62,.10,220,.5)
    a=g["3"];swell(a-.5,a+.05,300,5200,.26,1.3);wind(a-.1,g["4a"]+.2,250,900,.12);bell(a+.05,.10,784,1.8);bell(a+.2,.07,988,1.8);[creak(a+.6+1.1*k,.05,170,.4) for k in range(4)]
    a=g["4a"];wind(a,g["5"],200,900,.10);scrape(a,g["4b"],.09);[creak(a+.4+.75*k,.10,95+12*k,.45) for k in range(4)]
    a=g["4b"];r=a+K["4b"]["off"];[scrape(a+.29*k,a+.29*k+.32,.08+.035*k) for k in range(6)];[puff(a+.12+.17*k,.10+.02*k,500,3200,30,.12) for k in range(9)];hiss(r-.06,r+.22,.34,2.2,700,5200);creak(r-.05,.18,210,.22);swell(r,r+.62,250,2600,.24,.7);[puff(r+.10+.11*k,.10,900,3600,34,.09) for k in range(6)]
    a=g["5"];wind(a,g["6a"],250,900,.08)
    for k in range(5):      # 의자가 휙휙 지나감
        z=a+(.2-(-30+8+1.7-0)-4.1*5)/4.6+k*4.1/4.6
        if a<=z<g["6a"]-.2: swell(z-.34,z+.10,200,1700,.26,1.5);swell(z+.10,z+.42,1700,250,.0,.4) if 0 else puff(z+.08,.22,180,1300,9,.35);creak(z,.08,150,.25)
    a=g["6a"];clamp(a+.06,.8);creak(a+.5,.08,120,.5);wind(a,g["7"],250,900,.08);roll(a,g["6b"],3.2,3.2,.10)
    st=g["6b"]+K["6b"]["stop"];roll(g["6b"],st,3.2,3.0,.10);screech(st-.10,st+.40,.16,820);[creak(st+.30+.42*k,.12,105+14*k,.45) for k in range(4)]
    a=g["7"];h=a+K["7"]["hit"];wind(a,g["8a"],200,800,.09);swell(a+.2,h,120,1000,.24,1.7);bonk(h,.75);creak(h+.35,.09,140,.5);bell(h+.55,.07,659,1.6)
    a=g["8a"];h=a+K["8a"]["hit"];swell(a+.35,h,180,3600,.44,2.2);bonk(h,1.25);swell(h+.02,h+.42,900,4200,.20,.4);[tick(h+.18+.12*k,.07,700+90*k) for k in range(4)]
    a=g["8b"];wind(a,g["9"],220,700,.11);creak(a+.15,.12,80,.8);creak(a+1.1,.12,76,.9);[wood(a+.25+.5*k,.12,900 if k%2 else 760) for k in range(4)]
    a=g["9"];cicada(a,g["10"],.05);engine(a,g["10"],.14);creak(a+.3,.08,130,.5);[bonk(a+z,w) for z,w in zip(CUT["hits"],(.9,1.05,1.2))]
    a=g["10"];wind(a,g["11"],250,900,.05);steps(a+.02,g["11"]-.05,.13,2.24);steps(a+.12,g["11"]-.05,.18,2.84)
    a=g["11"];wind(a,g["12"],250,900,.08);swell(a+.5,g["12"]+.10,120,2600,.50,2.4);roll(a+.6,g["12"],6,11,.16)
    L_=g["12"];R0=1.95;C_=[L_+77/24,L_+122/24,L_+146/24];swell(L_+.9,L_+R0,200,1500,.16,1.6)
    m=int((R0+.1)*SR);roll_=N(bp(nz(m),90,420))*(.7+.3*np.sin(np.arange(m)/SR*2*np.pi*9))*env(m,.1,.05);put(roll_,L_,.18)
    creak(L_+R0+.02,.10,150,.25);hiss(L_+R0+.05,L_+R0+.6,.10,2.5);wind(L_+R0+.1,C_[1],500,1500,.05);[tick(L_+R0+.35+.23*k,.10,300) for k in range(16)];bonk(C_[0]+.82,.75);creak(C_[0]+1.25,.08,150,.45)
    a=C_[1];[tick(a+.1*k,.09,300) for k in range(5)];swell(a+.5,C_[2]+.25,180,1900,.26,1.5);wind(C_[2]-.1,g["13"],300,1100,.14);[tick(C_[2]+.25*k,.05,240) for k in range(4)];bell(C_[2]+.15,.07,784,1.6)
    a=g["13"];h=a+K["13"]["hit"];[tick(a+.23*k,.07,300) for k in range(11)];swell(a+.8,h,150,900,.14,1.8);bonk(h,.85)
    a=g["end"];cicada(a,DUR,.05);engine(a,DUR,.15);bonk(a+CUT["endhit"],1.15);bell(a+CUT["endhit"]+.18,.08,587,1.4)
    for c in ("4a","6a","7","8a","8b","9","10","11"): swell(g[c]-.14,g[c]+.02,300,1700,.05)
    ch=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))(ch[int(q/2.0)%4]),2.0)
    bg=np.stack([mix.under(x[:,k]*.9+mu*.15,v,T2,SR,talk=19.5,rest=8.5,top=1900) for k in(0,1)],1);x0=x.copy();x[:]=0;[_bonk(*q) for q in AC];clamp(st,.8);clamp(L_+1.99,.8);clamp(L_+5.523,1.);from_=sosfilt(butter(4,2600,fs=SR,output='sos'),x,axis=0);acc=from_/np.abs(from_).max()*.42;y=bg+acc+v[:,None];y*=np.minimum(1,(DUR-t)/.45)[:,None]**.7
    y/=np.abs(y).max();y=np.tanh(y*1.1)/np.tanh(1.1);sf.write(out,y,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;I=float(r.split("Summary")[1].split("I:")[1].split()[0])
    y*=min(10**((-13.8-I)/20),.89/np.abs(y).max());sf.write(out,y,SR);sf.write(out[:-4]+"_bg.wav",bg,SR);print("소리",round(n/SR,2),mix.report(bg.mean(1),v,T2,SR))
if __name__=="__main__":
    m,*a=sys.argv[1:];dict(sound=sound,caps=check,film=film)[m](*a)
