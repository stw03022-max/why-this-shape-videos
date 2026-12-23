"""물속에서 금속이 갈라져 터지는 소리(직접 합성). python burst_sound.py 나올.wav [전체초 갈라지기시작 터짐]"""
import sys,numpy as np,scipy.signal as sg,scipy.io.wavfile as wf
sr=48000;rg=np.random.default_rng(5)
def bp(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,hi],"band",fs=sr,output="sos"),x)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,fs=sr,output="sos"),x)
def make(T=6.5,c=2.08,b=3.42):
    n=int(T*sr);t=np.arange(n)/sr;y=np.zeros((n,2));nz=lambda:rg.normal(0,1,n)
    def put(x,at,g=1.,pan=0.):
        i=int(at*sr);m=min(len(x),n-i)
        if m>0: y[i:i+m,0]+=x[:m]*g*(1-pan*.5);y[i:i+m,1]+=x[:m]*g*(1+pan*.5)
    N=lambda x:x/(np.abs(x).max()+1e-9)
    # 깊은 물 울림: 좌우가 조금 다르다. 조여 올수록 커지고 터지기 직전 숨을 죽인다
    for k in(0,1): r=N(bp(nz(),28,150))*(.10+.13*np.clip(t/b,0,1)**2)*(1-.75*np.clip((t-b+.14)/.05,0,1)*(t<b));y[:,k]+=r+.018*N(bp(nz(),200,900))
    put(N(np.sin(2*np.pi*np.cumsum(70-34*np.exp(-np.arange(int(.9*sr))/sr*3))/sr)*np.hanning(int(.9*sr))),0,.22)   # 첫 순간 잠기는 울림
    for at,f,d,g in((.75,132,1.0,.13),(1.55,96,.9,.17),(2.3,170,.9,.16),(2.85,118,.55,.22)):   # 쇠가 우는 소리
        q=np.arange(int(d*sr))/sr;w=f*(1+.10*np.sin(2*np.pi*3.1*q+f)+.16*q/d);p=2*np.pi*np.cumsum(w)/sr;x=sum(np.sin(p*h+rg.uniform(0,6))*a for h,a in((1,1),(2.03,.55),(2.97,.42),(4.41,.22)));x=np.tanh(2.2*x*(1+.5*N(lp(rg.normal(0,1,len(q)),30))));put(N(lp(x,1100))*np.sin(np.pi*q/d)**1.3,at,g,rg.uniform(-.6,.6))
    k=0;at=c
    while at<b-.03:   # 못 구멍에서 구멍으로 뛰는 금: 점점 빨라진다
        L=int(.09*sr);q=np.arange(L)/sr;x=np.exp(-q*70)*bp(rg.normal(0,1,L),500,3200)+.9*np.exp(-q*38)*np.sin(2*np.pi*(210+40*rg.random())*q);put(N(x),at,.16+.20*(at-c)/(b-c),rg.uniform(-.5,.5));at+=.23*(1-(at-c)/(b-c))+.045
    q=np.arange(int(2.6*sr))/sr;boom=np.sin(2*np.pi*np.cumsum(34+62*np.exp(-q*9))/sr)*np.exp(-q*2.1);put(np.tanh(1.9*boom),b,.62)
    x=bp(rg.normal(0,1,len(q)),90,700)*np.exp(-q*5.5);put(N(x),b,.42)
    q=np.arange(int(.55*sr))/sr;x=bp(rg.normal(0,1,len(q)),260,2300)*np.exp(-q*6)*(1+.9*sg.square(2*np.pi*(46-26*q/.55)*q));put(N(lp(x,2400)),b-.02,.34,.2)   # 찢기는 소리
    q=np.arange(int((T-b)*sr))/sr
    for pn in(-.7,.7): x=bp(rg.normal(0,1,len(q)),240,1300)*(1-np.exp(-q*9))*np.exp(-q*1.15);put(N(x),b+.03,.17,pn)
    for _ in range(210):   # 꾸르륵 올라가는 거품
        a=b+.05+rg.gamma(1.6,.55);f=rg.uniform(170,900);d=rg.uniform(.03,.09);q=np.arange(int(d*sr))/sr;put(np.sin(2*np.pi*np.cumsum(f*(1+.8*q/d))/sr)*np.sin(np.pi*q/d)**2,min(a,T-.1),rg.uniform(.02,.07)*np.exp(-(a-b)*.35),rg.uniform(-.9,.9))
    for _ in range(26): a=rg.uniform(.1,b);f=rg.uniform(260,900);d=rg.uniform(.03,.07);q=np.arange(int(d*sr))/sr;put(np.sin(2*np.pi*np.cumsum(f*(1+.7*q/d))/sr)*np.sin(np.pi*q/d)**2,a,.028,rg.uniform(-.8,.8))
    y=np.stack([lp(y[:,k],5200) for k in(0,1)],1);y=np.tanh(y*1.25);y*=.80/np.abs(y).max();f=int(.35*sr);y[-f:]*=np.linspace(1,0,f)[:,None]**1.3;return y
if __name__=="__main__":
    a=[float(x) for x in sys.argv[2:]];y=make(*a);wf.write(sys.argv[1],sr,(y*32767).astype("i2"))
