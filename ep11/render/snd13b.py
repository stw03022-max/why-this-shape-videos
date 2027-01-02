"""기어 순서 편 소리와 자막 검사. gr 폴더에서 python snd13b.py 나올.wav"""
import sys,json,subprocess as sp,numpy as np,soundfile as sf
R_="/home/user/why-this-shape-videos";sys.path[:0]=[R_+"/ep06/scripts"];import mix
from scipy.signal import butter,sosfilt,resample_poly
from film13 import CUTS,CAPS,END,F
SR=48000;DUR=END;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n);G={k:s for s,k in CUTS if k};TT=json.load(open(R_+"/ep11/voice/times.json"))
N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
for i in range(11):
    w,sr=sf.read(R_+f"/ep11/voice/v{i}.wav");w=resample_poly(w,SR,sr) if sr!=SR else w;j=int(TT[i][0]*SR);v[j:j+len(w)]+=w[:n-j]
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

def drops(a,b,k,g=.04,lo=700,hi=2300):
    for c in rg.uniform(a,b,k): q=T_(.06);f=rg.uniform(lo,hi);put(np.sin(2*np.pi*(f*q+f*4*q*q))*np.exp(-q*75),c,g*rg.uniform(.4,1),rg.uniform(-.6,.6))
def waves(a,b,g=.12,r=.42):
    m=int((b-a)*SR);q=np.arange(m)/SR;[put(N(bp(nz(m),180,1500))*env(m,.2,.2)*(.25+.75*(.5+.5*np.sin(2*np.pi*r*q+p))**2),a,g,p-.5) for p in(0,1.1)]
def splash(at,g=1.): boom(at,.42*g,70,.5);puff(at,.55*g,300,4200,6.5,.9);puff(at+.09,.22*g,900,6000,4,1.);drops(at+.25,at+1.4,16,.05*g)
def under_(a,b,g=.2): m=int((b-a)*SR);put(N(bp(nz(m),50,230))*env(m,.06,.1),a,g);drops(a,b,int(9*(b-a)),.05,230,850)
def flop(at,g=1.): puff(at,.5*g,150,1300,24,.2);boom(at,.5*g,90,.25)
def skid(a,b,g=.06,f=820): m=int((b-a)*SR);q=np.arange(m)/SR;p=2*np.pi*np.cumsum(f*(1-.15*q/(b-a))+24*np.sin(q*45)+12*np.sin(q*113))/SR;put((np.sin(p)*.55+.35*np.sin(2.02*p)+.5*N(bp(nz(m),900,3800)))*env(m,.03,.25),a,g)
def spray(at,g=.2): puff(at,g,220,2600,9,.45);drops(at+.05,at+.5,6,.05*g/.2,300,1100)
def chk(at,g=.1): tick(at,g,1180);tick(at+.03,g*.7,700);boom(at,g*.8,180,.12)
g=G;AC=[]
a=g["macro"];bell(a+2.0,.07,523,1.1);bell(a+2.95,.08,392,1.2);swell(a+3.1,a+3.6,300,2000,.10,1.2);engine(a,g["lever"],.05,31);AC.append((lambda:chk(g["macro"]+2.0,.10),));AC.append((lambda:chk(g["macro"]+2.95,.12),))
a=g["lever"];engine(a,g["top"],.07,32);AC.append((lambda:chk(g["lever"]+.58,.16),));AC.append((lambda:chk(g["lever"]+1.04,.30),));bell(a+1.1,.08,247,.9)
a=g["top"];engine(a,a+.42,.08,34);engine(a+.42,g["manual"],.20,60,1.0);skid(a+.44,a+1.45,.10);swell(a+.42,a+1.5,200,1400,.14,1.1)
a=g["manual"];engine(a,18.95,.08,28);engine(18.9,g["blue"],.19,34,.9);wind(18.95,g["blue"],200,900,.09);creak(18.1,.06,160,.4);AC.append((lambda:chk(18.60,.26),))
a=g["blue"];swell(a-.1,a+.2,900,5000,.10,1.)
m_=int(.85*SR);q_=np.arange(m_)/SR;put(N(bp(nz(m_),1800,7000))*env(m_,.05,.1)*(.6+.4*np.sin(q_*38)),a+1.2,.09);bell(a+2.05,.07,587,1.2)
a=g["mud"];engine(a,a+2.9,.13,44);engine(a+2.85,g["swap"],.20,46,.8);wind(a,g["swap"],250,900,.03)
for k in range(6):
    z=a+.2+(k+.1)*np.pi/6.1
    if z<a+2.9: spray(z,.14+.03*k);creak(z+.1,.05,110,.3)
AC.append((lambda:splash(g["mud"]+2.95,.45),))
a=g["swap"];swell(a+.15,a+.72,400,2600,.10,1.2);swell(a+1.45,a+2.2,300,2200,.14,1.1);AC.append((lambda:(wood(g["swap"]+2.30,.34,420),boom(g["swap"]+2.30,.34,105,.25)),));[wood(a+1.62+.16*k,.08,600+50*k) for k in range(3)];bell(a+2.42,.09,784,1.5);bell(a+2.56,.06,988,1.3)
a=g["power"];engine(a,32.5,.13,36);engine(32.45,g["rule"],.045,48);AC.append((lambda:chk(31.83,.16),));AC.append((lambda:clamp(32.55,.18),));hiss(32.55,33.4,.10,2.);bell(34.45,.08,330,1.1)
a=g["rule"];bell(a+1.14,.08,659,1.1);bell(a+1.64,.06,784,1.1);bell(a+2.16,.06,523,1.1);swell(38.3,38.8,1500,6000,.06,.8)
a=g["spring"]
for z in(.30,1.75): creak(a+z,.03,210,.2);AC.append((lambda z=z:chk(g["spring"]+z+.66,.16),));boing(a+z+.62,.06,150,.5)
a=g["again"];[bell(a+z,.06,880,.35) for z in(.02,.34,.66)];bell(a+.62,.09,196,1.2)
a=g["creep"];wind(a,g["auto"],250,800,.035);[AC.append((lambda c=c:(puff(c,.07,300,1600,40,.1),boom(c,.05,110,.08)),)) for c in np.arange(a+.28,g["roll"],.571)]
m_=int((g["auto"]-a-1.3)*SR);put(N(bp(nz(m_),60,420))*env(m_,.5,.2)*np.linspace(.4,1,m_),a+1.3,.16)
a=g["auto"];bell(a+.05,.05,880,.35);bell(a+.38,.05,880,.35);AC.append((lambda:chk(51.05,.28),));bell(51.08,.08,1047,1.3)
a=g["stop"];skid(a+.0,a+.34,.05,1200);AC.append((lambda:thud(g["stop"]+.34,.42),));creak(a+.45,.05,150,.4);bell(a+.5,.09,784,1.9);wind(a,DUR,250,800,.03)
sp.run([sys.executable,R_+"/ep11/render/snd13.py",R_+"/ep11/voice/v0.wav",R_+"/ep11/voice/v1.wav","s.wav","se.wav"],check=True,capture_output=True);e,_=sf.read("se.wav")
T2=[r[:2] for r in TT];ch=[(147,185,220,294),(131,165,196,262),(123,147,185,247),(110,139,165,220)];mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))(ch[int(q/2.4)%4]),2.4);mu*=np.clip((t-7.3)/.9,0,1)
bg=np.stack([mix.under(x[:,k]*.9+mu*.15,v,T2,SR,talk=19.5,rest=8.5,top=1700) for k in(0,1)],1);x[:]=0;[f[0]() for f in AC];acc=sosfilt(butter(4,4200,fs=SR,output="sos"),x,axis=0);acc=acc/np.abs(acc).max()*.34
vm=mix.mask(n,SR,T2);acc*=(1-.45*vm)[:,None];y=bg+acc+v[:,None];y[:len(e)]+=e[:,None]*.9;y*=np.minimum(1,(DUR-t)/.45)[:,None]**.7
y/=np.abs(y).max();y=np.tanh(y*1.1)/np.tanh(1.1);out=sys.argv[1]
def lufs(): r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;return float(r.split("Summary")[1].split("I:")[1].split()[0])
sf.write(out,y,SR);I=lufs();y*=min(10**((-13.8-I)/20),.87/np.abs(y).max());sf.write(out,y,SR);print("크기",I,"→",lufs(),"봉우리",round(float(np.abs(y).max()),2));mix.report(bg.mean(1),v,T2,SR)
ok=True
for a,b,s in CAPS:
    k=s.replace("*","");w=F(82).getlength(k);c=len(k)/(b-a);bad=c>9.6 or w>980;ok&=not bad
    if bad: print("자막 문제",a,b,k,round(c,1),"자/초",round(w))
print("자막",ok)
