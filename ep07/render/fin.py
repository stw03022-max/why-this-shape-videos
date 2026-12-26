"""기차 지붕 편 마무리. python fin.py seg 나올.mp4 시작 끝 | sound 나올.wav | caps | film 글자없는.mp4 소리.wav 나올.mp4"""
import sys,os,json,subprocess as sp,numpy as np;R_=os.environ.get("REPO","/home/user/why-this-shape-videos");sys.path[:0]=[R_+"/ep06/scripts",os.path.dirname(os.path.abspath(__file__))]
W,H,FPS,NF=1080,1920,24,1311;DUR=NF/FPS;TT=json.load(open(R_+"/ep07/voice/times.json"));A=lambda i,x:TT[i][0]+x
CAP=[[("옛날 화물 기차는",0),("사람이 *지붕 위*를",1.12),("*달려서* 세웠습니다",2.24)],
[("칸마다 *브레이크*가",0),("따로 있었거든요",1.22),("*기적*이 울리면 올라가서",2.26),("*쇠바퀴*를 하나씩",3.50),("*손으로* 돌려 잠갔죠",4.64)],
[("눈이 와도 달렸고",0),("머리 위로는",1.04),("*낮은 다리*가 지나갔습니다",1.74)],
[("그럼 *기관차만* 세우면 되잖아요?",0),("뒤칸들이 그대로",2.04),("*밀고 들어옵니다!*",2.92)],
[("그래서 맨 뒤까지",0),("긴 *관*을 잇고",1.04),("*공기*를 밀어 넣습니다",1.90),("이제 기관사 혼자서",3.22),("모든 바퀴를 *한 번에* 잡죠",4.34)],
[("그런데 이 *관이 터지면요?*",0),("공기가 새면서",1.46),("브레이크가 *전부 풀려 버립니다*",2.24)],
[("실제로 비슷한 브레이크가",0),("말을 안 들어서",1.56),("기차가 *역을 뚫고*",2.42),("*강에 빠진* 일도 있었습니다!",3.76)],
[("해결은 *거꾸로*였습니다",0),("공기를 넣어야 서는 게 아니라",1.57),("공기가 *빠지면* 서게 만든 겁니다",3.32)],
[("공기가 빠졌는데",0),("*무슨 힘*으로 서냐고요?",1.04),("칸마다 *공기통*을",2.48),("하나씩 달아 뒀거든요",3.54)],
[("관이 터지는 순간",0),("이 통이 *열리면서*",.95),("바퀴를 *꽉* 잡습니다",2.08)],
[("그래서 달리던 기차가",0),("*두 동강* 나도",1.24),("떨어진 칸은",2.04),("*스스로 멈춥니다*",3.02)]]
SM=[(0,1.70,"1800년대 미국"),(15.30,17.85,"이해를 돕기 위해 칸 사이를 크게 그림"),(18.95,21.05,"실제로는 여객 열차에 먼저 달림"),(31.25,34.40,"1876년 미국 뉴저지 여객 열차, 사망자 없음")]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(TT[i][1]+.30,TT[i+1][0]-.04) if i<10 else DUR-.10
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
    import film,cv2;cv2.setNumThreads(1);p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-threads","1","-crf","11","-preset","veryfast","-pix_fmt","yuv420p","-g","12",out],stdin=sp.PIPE)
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
    for i in range(11):
        w,sr=sf.read(f"{R_}/ep07/voice/v{i}.wav");w=w if w.ndim==1 else w.mean(1);w=resample_poly(w,SR,sr) if sr!=SR else w;j=int(TT[i][0]*SR);assert abs(len(w)/SR-(TT[i][1]-TT[i][0]))<.03,i;v[j:j+len(w)]+=w[:n-j]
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
    # 1. 지붕 위
    roll(0,4.02,1.65,1.65,.46);wind(0,4.1,280,1300,.13);puff(.02,.16,300,1500,6,.5);swell(.35,1.45,250,1500,.12,1.5);wood(1.55,.34,300);boom(1.55,.45,80,.25);steps(1.80,4.0,.20)
    roll(4.0,6.30,1.65,1.65,.30);wind(4.0,6.3,200,1100,.18);[(clink(4.52+.24*i,.17-.018*i,1250+170*i,.1*i),ring(4.52+.24*i,.05,620+80*i,.5)) for i in range(5)]
    whistle(6.30,7.25,.42);hiss(6.30,7.3,.16,.8,700,4000);roll(6.28,7.2,1.65,1.65,.22)
    roll(7.2,10.14,1.65,1.55,.26);wind(7.2,8.9,250,1100,.12);[(tick(c,.15,760),clink(c,.07,900)) for c in np.arange(7.40,8.86,.135)];[creak(c,.10,150,.34) for c in(7.45,7.95,8.45)]
    [clink(c,.10,1050) for c in np.arange(9.0,9.72,.09)];creak(9.05,.12,110,.6);clamp(9.72,.75);screech(9.74,10.14,.13)
    roll(10.12,13.68,1.75,1.75,.32);wind(10.12,13.7,160,800,.26);steps(10.2,11.18,.11);thud(11.24,.7);swell(12.15,12.99,70,900,.42,2.2);boom(12.98,1.,40,.9);puff(12.98,.5,100,800,7,.7);swell(13.0,13.1,300,1500,.05)
    # 2. 기관차만 세우면
    roll(13.66,15.5,1.7,.35,.30);screech(14.12,15.55,.17,880);hiss(15.4,16.2,.10,2.2);[(crash(13.66+h,.98-.10*i),swell(13.66+h-.35,13.66+h,90,700,.16,1.8)) for i,h in enumerate((2.55,2.98,3.40))];creak(17.35,.12,90,.5)
    # 3. 공기 관
    a=17.918;roll(a,a+4.7,1.3,1.3,.16);roll(a+4.6,a+5.1,1.2,.2,.16);[clink(a+.55+.26*i,.13,1100+140*i,-.4+.2*i) for i in range(5)];hiss(a+1.75,a+3.3,.17,-.3,500,3200);swell(a+1.75,a+3.25,140,900,.14,1.1);[clamp(a+4.60+.09*i,.65-.05*i) for i in range(5)];screech(a+4.65,a+5.1,.14,840);thud(a+5.12,.6);bell(a+5.4,.06,392,.9)
    a=24.404;burst(a+.80,1.05);hiss(a+1.2,a+2.7,.18,1.6);[(clink(a+2.25+.13*i,.13,900-70*i),thud(a+2.25+.13*i,.32)) for i in range(5)];roll(a+2.5,a+4.36,.5,1.9,.34);swell(a+2.4,a+4.3,60,420,.20,1.4)
    # 4. 강에 빠진 기차
    a=28.75;roll(a,a+2.45,1.9,2.4,.42);wind(a,a+2.4,220,1300,.20);[puff(c,.24,120,900,16,.2) for c in np.arange(a+.05,a+2.4,.17)];whistle(a+1.25,a+2.2,.26)
    a=31.2;roll(a,a+.95,2.2,2.5,.26);swell(a+.05,a+.95,60,700,.42,1.7);crash(a+.95,1.15);puff(a+.95,.8,200,3000,5,1.);[wood(a+.98+rg.uniform(0,.9)**1.2,.18*rg.uniform(.5,1.),rg.uniform(260,700),rg.uniform(-.8,.8)) for _ in range(34)];creak(a+1.95,.24,70,.7);swell(a+2.0,a+2.62,80,700,.22,1.6);boom(a+2.64,.95,38,1.2);puff(a+2.64,1.,160,3600,3.4,1.2);puff(a+2.85,.45,700,5000,3,1.)
    # 5. 거꾸로
    a=34.735;boom(a,.30,52,.6);wind(a,a+5.6,130,480,.05);bell(a+.48,.08,440,1.2);roll(a+.1,a+4.3,1.3,1.1,.13);hiss(a+3.28,a+4.2,.24,1.3);[clamp(a+3.98+.10*i,.62) for i in range(4)];screech(a+4.0,a+4.5,.12,840);bell(a+4.62,.08,523,1.3)
    a=40.349;wind(a,a+5.1,130,480,.06);tick(a+1.02,.13,520);swell(a+2.0,a+2.95,160,1300,.14,1.4);[(bell(a+2.95+.30*k,.10,392*2**(2*k/12),1.1),thud(a+2.95+.30*k,.30)) for k in range(5)]
    a=45.446;roll(a,a+.7,1.4,1.4,.18);burst(a+.62,1.);tick(a+1.12,.26,820);clink(a+1.14,.16,1500);hiss(a+1.30,a+2.35,.16,-.2,400,2600);swell(a+1.30,a+2.2,120,800,.18,1.3);[clamp(a+2.08+.08*i,.72) for i in range(4)];screech(a+1.95,a+2.75,.16,860);thud(a+2.76,.7)
    # 6. 두 동강
    a=49.12;roll(a,a+1.36,1.75,1.75,.42);wind(a,a+1.6,250,1300,.15);crash(a+1.34,.72);burst(a+1.36,.72);roll(a+1.4,a+3.9,1.6,.25,.34);screech(a+1.62,a+3.90,.17,900);thud(a+3.92,.8);creak(a+3.98,.13,85,.6);hiss(a+4.05,a+5.3,.08,2.6);bell(A(10,3.05),.09,440,2.4);bell(A(10,3.6),.08,587,2.4);bell(A(10,3.65),.045,880,2.)
    for c in(17.79,24.27,28.62,34.58,40.21,45.32,49.12): swell(c-.18,c+.03,250,1500,.07)
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)]
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if q>A(7,-.1) else ch)[int(q/2.0)%4]),2.0)
    bg=np.stack([mix.under(x[:,k]*.9+mu*.15,v,TT,SR,talk=19.5,rest=8.5,top=1900) for k in(0,1)],1);y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.45)[:,None]**.7
    y/=np.abs(y).max();y=np.tanh(y*1.1)/np.tanh(1.1);sf.write(out,y,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;I=float(r.split("Summary")[1].split("I:")[1].split()[0])
    y*=min(10**((-13.8-I)/20),.89/np.abs(y).max());sf.write(out,y,SR);sf.write(out[:-4]+"_bg.wav",bg,SR);print("소리",round(n/SR,2),mix.report(bg.mean(1),v,TT,SR))
if __name__=="__main__":
    m,*a=sys.argv[1:];dict(sound=sound,caps=check,seg=seg,film=film)[m](*a)
