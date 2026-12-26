"""농구 골대 편 마무리. python fin.py seg 나올.mp4 시작 끝 | sound 나올.wav | caps | film 글자없는.mp4 소리.wav 나올.mp4"""
import sys,os,json,subprocess as sp,numpy as np;R_=os.environ.get("REPO","/home/user/why-this-shape-videos");sys.path[:0]=[R_+"/ep06/scripts",os.path.dirname(os.path.abspath(__file__))]
W,H,FPS,NF=1080,1920,24,1196;DUR=NF/FPS;TT=json.load(open(R_+"/ep08/voice/times.json"));A=lambda i,x:TT[i][0]+x
CAP=[[("*덩크* 한 번에",0),("*골대 유리*가",.80),("*통째로* 터졌습니다!",1.48)],
[("*3주 뒤엔* 같은 선수가",0),("*또* 깼습니다!",1.28)],
[("*림*이 유리에",0),("*꽉* 박혀 있었거든요",.88),("매달리는 힘이",2.24),("*유리로* 그대로 간 겁니다",2.96)],
[("결국 골대를 *깨면*",0),("*벌금*에",1.12),("*출전 정지*까지",1.66),("주기로 했죠",2.46)],
[("그럼 *나무판*으로",0),("바꾸면 되잖아요?",.98),("그러면 *골대 뒤*에",2.08),("앉은 사람은",3.0),("*경기가 안 보입니다*",3.8)],
[("그런데 답은 이미",0),("*한 농부*가 만들어 뒀습니다",1.0),("*농기계*에서",2.86),("*스프링*을",3.50),("떼어 온 겁니다!",4.02)],
[("*힘껏* 당기면",0),("림이 아래로 *꺾이고*",1.02),("놓으면 *튕겨 올라옵니다*",2.32),("유리 대신",4.0),("*스프링*이 힘을 받는 거죠",4.56)],
[("그런데 이번엔",0),("골대가 통째로",.80),("*주저앉았습니다!*",1.98),("유리가 아니라",3.1),("*받치던 쇠*가",3.64),("부러진 겁니다",4.80)],
[("그래서 *받침*을",0),("더 *튼튼하게* 바꾸고",.86),("지금 큰 경기장에선",2.04),("림을 유리가 아니라",3.32),("*뒤쪽 쇠*에 바로 답니다",4.52)],
[("이제는 *온몸으로*",0),("매달려도",.92),("*림만* 살짝",1.56),("꺾였다 *돌아옵니다*",2.50)]]
SM=[(0,3.05,"1979년 미국 프로농구"),(A(2,0),A(2,2.1),"옆에서 반으로 자른 그림"),(A(4,0),A(4,2.05),"골대 뒤 관중석에서 본 모습"),(A(5,1.0),A(5,2.84),"1976년 특허 신청"),(A(7,0),A(7,3.0),"1993년 미국 프로농구"),(A(7,3.64),A(7,5.9),"받침 모양은 단순하게 그림")]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(TT[i][1]+.30,TT[i+1][0]-.04) if i<9 else DUR-.10
        for k,(x,t) in enumerate(q): C.append([max(0,A(i,t)-.03) if (i or k) else 0,A(i,q[k+1][1])-.03 if k<len(q)-1 else e,x])
    ln=lambda s:len(s.replace("*",""))
    for _ in range(5):
        for p,q in zip(C,C[1:]):
            need=ln(p[2])/9-(p[1]-p[0]);room=(q[1]-q[0])-ln(q[2])/9
            if need>0 and room>0 and q[0]-p[1]<.05: m=min(need+.005,room,.10);p[1]+=m;q[0]+=m
    return [[round(a,3),round(b,3),s] for a,b,s in C]
def fnt(z): from PIL import ImageFont;return ImageFont.truetype(R_+"/ep06/render/NanumSquareB.ttf",z)
def draw(s,z=82,y=300):
    from PIL import Image,ImageDraw;im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im);p=s.replace("*","")
    while fnt(z).getlength(p)>960: z-=2
    f=fnt(z);x=(W-f.getlength(p))/2
    for k,q in enumerate(s.split("*")): d.text((x,y+(82-z)/2 if y==300 else y),q,font=f,fill=(255,214,64,255) if k%2 else (255,255,255,255),stroke_width=max(4,z//12),stroke_fill=(16,18,24,255));x+=f.getlength(q)
    return np.asarray(im).astype("f4"),z
def check():
    C=captions();ok=True
    for a,b,s in C: n=len(s.replace("*",""));v=n/(b-a);z=draw(s)[1];bad=v>9.6 or z<66;ok&=not bad;print(f"{a:6.2f}~{b:6.2f} {v:4.1f}자/초 {z}px {s}","<- 문제" if bad else "")
    for p,q in zip(C,C[1:]): ok&=q[0]>=p[1]-1e-6
    print("자막 합격" if ok else "자막 불합격");return ok
def seg(out,a,b):
    import comp8 as film,cv2;cv2.setNumThreads(1);p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-threads","1","-crf","11","-preset","veryfast","-pix_fmt","yuv420p","-g","12",out],stdin=sp.PIPE)
    for n in range(int(a),int(b)): p.stdin.write(film.frame(n).tobytes())
    p.stdin.close();assert p.wait()==0;print(out,"끝",flush=True)
def film(src,wav,out):
    R=sp.Popen(["ffmpeg","-v","error","-i",src,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE);E=sp.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-i",wav,"-c:v","libx264","-crf","20","-preset","fast","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart","-shortest",out],stdin=sp.PIPE)
    I=[(a,b,draw(s)[0]) for a,b,s in captions()]+[(a,b,draw(s,42,408)[0]) for a,b,s in SM];I=[(a,b,(lambda ys:(ys[0],ys[-1]+1,i[ys[0]:ys[-1]+1]))(np.nonzero(i[...,3].any(1))[0])) for a,b,i in I];n=0
    while True:
        q=R.stdout.read(W*H*3)
        if len(q)<W*H*3: break
        t=n/FPS;F=np.frombuffer(q,np.uint8).reshape(H,W,3).copy()
        for a,b,(y0,y1,i) in I:
            if a<=t<b: k=min(1,(t-a)/.08+.5) if a>0 else 1;l=i[...,3:]/255*k;F[y0:y1]=(F[y0:y1]*(1-l)+i[...,:3]*l).astype("u1")
        E.stdin.write(F.tobytes());n+=1
    E.stdin.close();assert E.wait()==0;print(out,n,"장")
def sound(out):
    import soundfile as sf,mix;from scipy.signal import butter,sosfilt,resample_poly
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n)
    N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
    for i in range(10):
        w,sr=sf.read(f"{R_}/ep08/voice/v{i}.wav");w=w if w.ndim==1 else w.mean(1);w=resample_poly(w,SR,sr) if sr!=SR else w;j=int(TT[i][0]*SR);assert abs(len(w)/SR-(TT[i][1]-TT[i][0]))<.03,i;v[j:j+len(w)]+=w[:n-j]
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
    # 1. 터지고, 또 터진다
    crowd(0,3.2,.16);rimhit(.40,1.);glass(.50,1.05,2.6);crowd(.75,3.1,.26,.5)
    a=3.083;swell(a-.18,a+.40,200,1500,.13);crowd(a,a+2.6,.16);rimhit(a+.40,1.);glass(a+.50,1.05,2.0);crowd(a+.8,a+2.6,.28,.5)
    # 2. 유리에 박힌 림
    a=5.708;boom(a,.22,55,.5);clink(a+.98,.16,900);clink(a+1.10,.12,1100);swell(a+2.2,a+4.0,70,700,.34,1.6);creak(a+2.35,.14,95,.5);creak(a+3.1,.16,110,.5);[clink(a+4.02+rg.uniform(0,.6),.07,rg.uniform(2400,5200),rg.uniform(-.6,.6)) for _ in range(26)]
    # 3. 벌금
    a=10.458;ref(a+.06,.40);[(swell(a+.10+.24*i,a+.42+.24*i,600,3800,.15,1.3),wood(a+.42+.24*i,.16,420)) for i in range(3)];[(boom(a+h,.80,70,.35),wood(a+h,.30,260)) for h in(1.17,1.71)];crowd(a,a+3.7,.07)
    # 4. 나무판
    a=14.125;crowd(a,a+1.4,.20);[wood(c,.10,330) for c in(a+.35,a+.62,a+.95)];swell(a+1.03,a+1.42,120,900,.20,1.8);thud(a+1.42,1.1);wood(a+1.42,.45,210);wood(a+1.50,.20,260);crowd(a+1.5,a+5.75,.09);ref(a+4.4,.18,.05)
    # 5. 농부의 스프링
    a=19.875;wind(a,a+3.0,200,1000,.10);[tick(a+c,.035,3400,.4) for c in np.r_[np.arange(.2,2.8,.09)]];creak(a+3.05,.18,150,.35);clink(a+3.33,.22,1300);boing(a+3.58,.30,210,.7);swell(a+3.6,a+4.2,300,2200,.16,1.3);clamp(a+4.55,.62);boing(a+4.55,.26,165,.6)
    # 6. 꺾였다 튕기는 림
    a=25.292;creak(a+.25,.13,120,.9);swell(a+.2,a+1.25,90,700,.20,1.3);thud(a+1.25,.5);boing(a+2.45,.42,150,1.1);clink(a+2.62,.14,1000);creak(a+4.1,.13,120,.8);bell(a+4.9,.08,523,1.2)
    # 7. 주저앉는 골대
    a=31.792;crowd(a,a+1.4,.18);rimhit(a+.40,.95);creak(a+.62,.22,75,.7);[clink(a+1.33+.03*k,.22,700+160*k) for k in range(4)];boom(a+1.34,.6,70,.5);creak(a+1.45,.26,62,.8);swell(a+1.4,a+2.26,60,700,.40,1.8);crash(a+2.28,1.2);puff(a+2.3,.7,150,2200,4,1.);creak(a+2.7,.14,80,.5);crowd(a+2.3,a+4.4,.20);bell(a+4.55,.07,330,1.2);[clink(a+4.5+.2*k,.05,1800) for k in range(3)]
    # 8. 보강, 뒤쪽 쇠
    a=38.0;[(swell(a+.30+.28*i-.02,a+.60+.28*i,200,1300,.13,1.5),clamp(a+.60+.28*i,.85)) for i in range(3)]
    a=40.375;swell(a+.35,a+1.5,140,1100,.20,1.6);clamp(a+1.55,1.);ring(a+1.55,.12,240,1.);creak(a+2.6,.09,120,.5);bell(a+3.0,.07,523,1.3)
    # 9. 림만 꺾인다
    a=44.875;crowd(a,a+4.9,.17);rimhit(a+.40,.9);boing(a+.42,.16,140,.6);creak(a+1.2,.09,120,.5);creak(a+2.1,.08,130,.5);boing(a+3.0,.42,150,1.2);ring(a+3.02,.10,187,.9);thud(a+3.62,.6);crowd(a+3.0,a+4.95,.24,.4);bell(A(9,3.4),.08,587,2.2)
    for c in(5.708,10.458,14.125,19.875,25.292,31.792,38.0,44.875): swell(c-.18,c+.03,250,1500,.07)
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)]
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if q>A(8,-.1) or A(5,-.1)<q<A(7,-.1) else ch)[int(q/2.0)%4]),2.0)
    bg=np.stack([mix.under(x[:,k]*.9+mu*.15,v,TT,SR,talk=19.5,rest=8.5,top=1900) for k in(0,1)],1);y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.45)[:,None]**.7
    y/=np.abs(y).max();y=np.tanh(y*1.1)/np.tanh(1.1);sf.write(out,y,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;I=float(r.split("Summary")[1].split("I:")[1].split()[0])
    y*=min(10**((-13.8-I)/20),.89/np.abs(y).max());sf.write(out,y,SR);sf.write(out[:-4]+"_bg.wav",bg,SR);print("소리",round(n/SR,2),mix.report(bg.mean(1),v,TT,SR))
if __name__=="__main__":
    m,*a=sys.argv[1:];dict(sound=sound,caps=check,seg=seg,film=film)[m](*a)
