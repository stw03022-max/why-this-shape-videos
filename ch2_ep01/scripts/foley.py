"""실감 나는 효과음을 계산으로 만든다(녹음 파일을 쓰지 않는다).
물소리: 물속 공기 방울이 떨리는 소리(반지름 r[m] → 약 3/r Hz, 작을수록 빨리 꺼짐)를 수백~수만 개 겹친다. 나머지: 쇠붙이의 고유 울림, 난류 잡음, 방 울림
모두 SR=48000, 한 줄(mono) 배열을 돌려준다. room() 만 두 줄(stereo)"""
import numpy as np;from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
SR=48000
def N(a): return a/(np.abs(a).max()+1e-9)
def bp(a,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,SR*.49)],"band",fs=SR,output="sos"),a)
def lp(a,f,o=2): return sosfilt(butter(o,f,"low",fs=SR,output="sos"),a)
def hp(a,f,o=2): return sosfilt(butter(o,f,"high",fs=SR,output="sos"),a)
def tt(d): return np.arange(int(d*SR))/SR
def add(x,a,at,g=1.):
    j=int(at*SR)
    if j<0: a=a[-j:];j=0
    m=min(len(a),len(x)-j)
    if m>0: x[j:j+m]+=a[:m]*g
    return x
def drift(rg,n,hz,lo=0.,hi=1.):
    """천천히 흔들리는 값(물살이 고르지 않게)"""
    k=max(4,int(n/SR*hz)+3);return np.interp(np.arange(n),np.linspace(0,n,k),rg.uniform(lo,hi,k))
def bubble(r,xi=.10,ph=0.):
    """공기 방울 하나. xi 가 크면 끝이 '뽁' 하고 올라간다"""
    f=3./r;d=.13/r+.0072*r**-1.5;t=tt(min(.5,7./d));return np.sin(2*np.pi*f*(t+xi*d*t*t/2)+ph)*np.exp(-d*t)*np.minimum(1,t*f*1.5)
def bubbles(rg,dur,rate,rlo=.0006,rhi=.006,pw=1.6,xi=(0,.12),big=1.3):
    """방울 무리. rate: 초당 개수(숫자 또는 시각->개수). 반지름은 작은 것이 많다"""
    x=np.zeros(int((dur+.5)*SR));f=rate if callable(rate) else (lambda t:rate+0*t);g=np.linspace(0,dur,400);c=np.r_[0,np.cumsum((f(g)[1:]+f(g)[:-1])/2*np.diff(g))];n=rg.poisson(c[-1]);T=np.interp(rg.uniform(0,c[-1],n),c,g);q=1-pw;R=(rlo**q+rg.uniform(0,1,n)*(rhi**q-rlo**q))**(1/q)
    for t,r in zip(T,R): add(x,bubble(r,rg.uniform(*xi) if rg.random()<.35 else 0.,rg.uniform(0,6.28)),t,(r/rlo)**big*rg.uniform(.1,1)**1.5)
    return x
def drip(rg,r=.0021,g_tail=1.):
    """물방울 하나: 닿는 '톡' 뒤 0.01~0.03초에 '뽁'"""
    x=np.zeros(int(.5*SR));t=tt(.006);add(x,hp(rg.normal(0,1,len(t)),1800)*np.exp(-t*1500),0,.10);d=rg.uniform(.010,.028);add(x,bubble(r,.16),d,1.);add(x,bubble(r*.62,.2),d+rg.uniform(.02,.05),.30*g_tail)
    for _ in range(3): add(x,bubble(rg.uniform(.0007,.0013),.1),d+rg.uniform(.05,.18),.10*g_tail)
    return N(x)
def splash(rg,size=1.,dur=1.3):
    """첨벙: 물을 때리는 소리 → 물이 갈라지는 쏴 → 되돌아 덮는 꿀렁 → 튄 방울이 떨어짐"""
    x=np.zeros(int((dur+.8)*SR));t=tt(dur);n=lambda:rg.normal(0,1,len(t));s=size
    add(x,N(lp(n(),240/s**.4))*np.exp(-t*22/s),0,.75*s**.4);add(x,N(bp(n(),350,2600))*np.exp(-t*17/s)*np.minimum(1,t*500),0,.50);w=N(bp(n(),900,6500))*(1-np.exp(-t*55))*np.exp(-t*7.5/s)*drift(rg,len(t),38,.35,1.);add(x,w,0,.42)
    add(x,N(bubbles(rg,dur*.75,lambda q:2600*s*np.exp(-q*6/s),.0006,.0060*s**.5,1.5)),.02,.55);[add(x,bubble(rg.uniform(.007,.014)*s**.4,.12),.07+rg.uniform(0,.22),rg.uniform(.10,.26)) for _ in range(int(5*s)+1)]
    add(x,N(bubbles(rg,dur*.9,lambda q:240*s*(q>.12)*np.exp(-np.maximum(0,q-.12)*3.2),.0006,.0021,1.4,(.05,.2))),.05,.22);return N(x)
def slosh(rg,dur=.9,s=1.):
    """물을 헤치고 걷는 한 걸음"""
    t=tt(dur);e=np.sin(np.pi*np.clip(t/dur,0,1))**1.4*np.exp(-t*1.2);x=np.zeros(int((dur+.6)*SR));add(x,N(bp(rg.normal(0,1,len(t)),260,5200,1))*e*drift(rg,len(t),30,.2,1),0,.60);add(x,N(bubbles(rg,dur,lambda q:2600*s*np.sin(np.pi*np.clip(q/dur,0,1))**1.2,.0006,.0065,1.7,(0,.12),.7)),0,.80);return N(x)
def flow(rg,dur,rate=lambda t:0*t+3500,lo=.0006,hi=.0060,hiss=.55,low=.16,big=.55):
    """이어지는 물살(콸콸). rate 를 키우면 거세진다. 진짜 물 붓는 녹음처럼 500~4000Hz 가 중심이고 잘게 부서진다"""
    n=int(dur*SR);t=np.arange(n)/SR;k=np.sqrt(rate(t)/np.max(rate(t)));R=lambda a:a/(np.sqrt((a*a).mean())+1e-9)
    a=R(bubbles(rg,dur,rate,lo,hi,1.75,(0,.10),big)[:n]);g=.45+.55*drift(rg,n,9);c=np.abs(lp(rg.normal(0,1,n),70,1));c/=c.mean()                        # 물줄기가 잘게 끊기며 부딪히는 소리
    x=a*g+hiss*R(bp(rg.normal(0,1,n),650,7500,1)*c)*k*g+low*R(bp(rg.normal(0,1,n),110,520))*k*drift(rg,n,8,.3,1);return x/np.percentile(np.abs(x),99.9)
def glug(rg,dur,rate=9,r=(.004,.015)):
    """물속에서 들리는 꾸르륵: 방울이 떼로 올라오고 사이사이 물 밀리는 소리"""
    n=int(dur*SR);x=np.zeros(n+SR);T=np.sort(rg.uniform(0,dur,rg.poisson(rate*dur)))
    for t in T:
        q=rg.uniform(*r);m=rg.integers(3,14);u=t
        for k in range(m): add(x,bubble(q*rg.uniform(.35,1.1),rg.uniform(.05,.25),rg.uniform(0,6)),u,rg.uniform(.2,1.)*np.sin(np.pi*(k+.7)/(m+.7)));u+=rg.exponential(.018)+.004
    x=N(x);w=rg.normal(0,1,n);add(x,N(bp(w,70,700,1))*drift(rg,n,5,.2,1),0,.30);return N(lp(x[:n+SR//2],1500,1))
def under(x,f=520): 
    """머리가 물에 잠겼을 때: 높은 소리가 사라짐"""
    return lp(x,f,3)
def modal(F,A,K,d,rg=None,hit=.0016):
    t=tt(d);x=sum(a*np.sin(2*np.pi*f*t+(rg.uniform(0,6) if rg is not None else i))*np.exp(-k*t) for i,(f,a,k) in enumerate(zip(F,A,K)));h=max(2,int(hit*SR));return N(fftconvolve(x,np.hanning(h))[:len(t)])
def bell(rg,dur=1.7,f=1036.,rate=20.,tail=1.2):
    """학교 전기종: 망치가 쇠종을 1초에 스무 번 두드린다(소리 맞히기 AI 가 '전기 종'으로 듣는 값). 끊기면 여운이 남는다"""
    x=np.zeros(int((dur+tail)*SR));H=np.array((1,1.013,2.06,2.71,2.74,3.93,5.18,5.23,6.9,8.6,10.3));i=np.arange(11);A=np.exp(-((np.log2(H)-1.9)/.887)**2)*(1,.9,.6,1,.8,.7,.9,.6,.7,.6,.5);one=[modal(f*H,A*rg.uniform(.5,1.1,11),8.64*(1+.318*i),1.4,rg,.0004) for _ in range(7)];t=0.;j=0
    while t<dur: add(x,one[j%7],t,rg.uniform(.6,1.));w=tt(.012);add(x,bp(rg.normal(0,1,len(w)),1500,11000)*np.exp(-w*400),t,.48);t+=1/rate*rg.uniform(.9,1.1);j+=1
    return N(x)
def metal(rg,f=300.,d=.9,damp=1.):
    """쇠 사다리를 디디는 소리: 짧은 부딪힘 + 관과 이음매의 엇갈린 울림"""
    H=[1,1.38,2.756,3.61,4.4,5.404,6.7,8.933,11.2,13.34];x=modal([f*h*rg.uniform(.97,1.03) for h in H],[.35,.4,.8,.6,.55,.7,.5,.5,.35,.3],[damp*(9+3.2*i) for i in range(10)],d,rg,.0005);t=tt(.05);add(x,N(bp(rg.normal(0,1,len(t)),500,7000))*np.exp(-t*150),0,.8);add(x,thud(rg,95,.2,.6),0,.5);return N(x)
def clank(rg,d=.32):
    """젖은 신발이 쇠 발판을 디디는 소리: 음이 잡히지 않게 촘촘한 울림을 짧게 + 신발 바닥 툭 + 사다리 덜컹"""
    t=tt(d);F=np.exp(rg.uniform(np.log(380),np.log(6200),46));x=sum(rg.uniform(.3,1)*np.sin(2*np.pi*f*t+rg.uniform(0,6))*np.exp(-t*(26+f*.012)) for f in F);y=N(x)*np.minimum(1,t*2500);add(y,N(lp(rg.normal(0,1,len(t)),420)*np.exp(-t*42)),0,.9);add(y,N(bp(rg.normal(0,1,len(t)),900,5000)*np.exp(-t*70)),.055,.28);return N(y)
def wood(rg,lo=152,hi=935,n=36,d0=22.6,d1=.013,nz=.99,kn=.46,lpf=3450):
    """나무 문을 두드리는 소리. 음이 잡히지 않게 촘촘한 울림 + 낮은 쿵 + 손마디 똑(소리 맞히기 AI 가 '노크 .89'로 들은 값)"""
    t=tt(.35);F=np.exp(rg.uniform(np.log(lo),np.log(hi),n));x=sum(rg.uniform(.3,1)*(f/lo)**-.35*np.sin(2*np.pi*f*t+rg.uniform(0,6))*np.exp(-t*(d0+f*d1)) for f in F);y=N(x)*np.minimum(1,t*3000);add(y,N(lp(rg.normal(0,1,len(t)),300)*np.exp(-t*45)),0,nz);k=tt(.02);add(y,N(bp(rg.normal(0,1,len(k)),900,5000))*np.exp(-k*300),0,kn);return N(lp(y,lpf,1))
def buzz(rg,d=.32):
    """형광등이 지직거린다: 120Hz 의 배음이 끊겼다 이어지고 작은 불꽃 튀는 소리가 섞인다"""
    t=tt(d);x=sum(np.sin(2*np.pi*120*h*t+h*h)/h**.7 for h in range(1,24));g=(np.sin(2*np.pi*15*t)+np.sin(2*np.pi*9.7*t+1)+.5*rg.normal(0,1,len(t)).cumsum()/200>-.1).astype(float);g=np.convolve(g,np.ones(60)/60,"same");c=np.zeros(len(t))
    for _ in range(16): k=tt(.004);add(c,hp(rg.normal(0,1,len(k)),2500)*np.exp(-k*1200),rg.uniform(0,d-.01),rg.uniform(.2,1))
    return N(N(x)*g*.55+c*.6)*np.minimum(1,(d-t)/.03)
def thud(rg,f=52.,d=.7,dirt=.35): t=tt(d);return N(np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t*30)))/SR)*np.exp(-t*4.6/d)+dirt*N(bp(rg.normal(0,1,len(t)),90,900))*np.exp(-t*26))
def creak(rg,d=.8,f=95.,up=.6):
    """나무문·쇠가 버티는 끼이익: 붙었다 미끄러지기를 되풀이"""
    n=int(d*SR);t=np.arange(n)/SR;q=f*(1+up*t/d)*(1+.12*(drift(rg,n,9,-1,1)));p=np.cumsum(q)/SR;s=np.diff(np.floor(p),prepend=0)>0;y=np.zeros(n);y[s]=rg.uniform(.5,1,s.sum());B=sum(a*bp(y,c*.93,c*1.07,1) for c,a in((410,1.),(870,.8),(1430,.5),(2300,.3)));return N(B*np.sin(np.pi*t/d)**.6)
def burst(rg,dur=1.9):
    """문이 터지고 물이 덮친다"""
    n=int(dur*SR);t=np.arange(n)/SR;x=np.zeros(n+SR);add(x,thud(rg,38,1.2,.8),0,1.);c=tt(.10);add(x,hp(rg.normal(0,1,len(c)),300)*np.exp(-c*60),0,.30)
    for k in range(9): add(x,modal([rg.uniform(170,520)*h for h in(1,1.83,2.9)],(1,.6,.3),(38,60,90),.16,rg),rg.uniform(0,.22),rg.uniform(.15,.4))   # 나무 조각
    e=(1-np.exp(-t*20))*np.exp(-np.maximum(0,t-.5)*1.5);add(x,N(lp(rg.normal(0,1,n),190))*e*drift(rg,n,9,.6,1),0,1.);add(x,N(bp(rg.normal(0,1,n),250,3800))*e*drift(rg,n,22,.55,1),0,.75)
    add(x,flow(rg,dur,lambda q:200+7000*np.exp(-q*1.3),.0007,.012,.0,.0),0,.7);[add(x,splash(rg,rg.uniform(1.2,2.),1.),rg.uniform(.05,.9),.45) for _ in range(6)];return N(np.tanh(1.7*N(x)))
def train(rg,dur,v0=11.,v1=14.,L=18.7):
    """달리는 지하철 안. 소리 맞히기 AI 가 '기차'로 듣는 값(2026-12-24 에 131번 바꿔 가며 찾음). v 는 초속 미터"""
    n=int(dur*SR);t=np.arange(n)/SR;v=v0+(v1-v0)*t/dur;s=np.cumsum(v)/SR;R=lambda a:a/np.sqrt((a*a).mean());w=lambda:rg.normal(0,1,n);D=lambda h:1-.245*drift(rg,n,h)
    x=R(bp(w(),30,110,2))*D(5)+.88*R(bp(w(),110,380,2))*D(9)+.106*R(bp(w(),380,1300,2))*D(13);x*=1+.17*np.sin(2*np.pi*np.cumsum(v/2.7)/SR);m=np.cumsum(15.9*v)/SR;x+=.163*sum(np.sin(2*np.pi*m*h+h)*g for h,g in((1,1),(2,.6),(3,.4),(5,.3)))+.28*bp(w(),2350,2450,1)*D(3)
    for j in range(int(s[-1]/L)+2):
        for o,g in((0,1.),(2.1,.8),(L*.45,.35),(L*.45+2.1,.3)):
            i=np.searchsorted(s,j*L+o+2.)
            if i<n: q=tt(.25);c=N(bp(rg.normal(0,1,len(q)),50,334,2))*np.exp(-q*39)*np.minimum(1,q*250)+.27*modal([330,620,1180,2050],(1,.8,.5,.3),(30,38,55,80),.25,rg);add(x,c,i/SR,8.6*g*rg.uniform(.8,1.1))
    return x/np.percentile(np.abs(x),99.7)
def whale(rg,d=3.2,f=150.):
    """멀리서 우는 고래: 길게 휘는 낮은 울음"""
    t=tt(d);u=t/d;q=f*(1+.55*np.sin(np.pi*u**.7)-.35*u)*(1+.012*np.sin(2*np.pi*5.2*t));p=np.cumsum(q)/SR;x=sum(np.sin(2*np.pi*p*h+h)*a for h,a in((1,1),(2,.55),(3,.30),(4,.12)));x+=.25*bp(rg.normal(0,1,len(t)),120,500);return N(x*np.sin(np.pi*u)**1.2*(.8+.2*np.sin(2*np.pi*2.1*t)))
def room(x,rg,rt=1.1,wet=.3,pan=0.,bright=5200,size=.012):
    """방 울림을 입혀 두 줄로. pan -1 왼쪽 ~ 1 오른쪽(귀에 닿는 시각 차이까지)"""
    n=int(rt*1.2*SR);t=np.arange(n)/SR;D=int(.00062*SR*abs(pan));dl=np.r_[np.zeros(D if pan>0 else 0),x][:len(x)];dr=np.r_[np.zeros(D if pan<0 else 0),x][:len(x)];o=[]
    for ch,(d,g) in enumerate(((dl,1-.55*max(0,pan)),(dr,1+.55*min(0,pan)))):
        h=lp(rg.normal(0,1,n),bright,1)*np.exp(-6.9*t/rt)*np.minimum(1,t/.02)*.55+lp(rg.normal(0,1,n),900,1)*np.exp(-6.9*t/(rt*1.25))*np.minimum(1,t/.03)
        for k in range(7): j=int((size*(k+1)*rg.uniform(.8,1.25)+.002)*SR);h[j]+=rg.choice((-1,1))*22*.72**k
        h/=np.sqrt((h**2).sum());w=fftconvolve(np.r_[x,np.zeros(n)],h)[:len(x)+n];y=wet*w;y[:len(d)]+=d*g;o.append(y)
    return np.stack(o,1)
