"""첫 장면 소리: 시동 걸린 차, 바퀴 미끄러짐, 뒤로 돌진, 벽돌 벽이 무너지는 소리, 김 새는 소리, 딸깍. python snd13.py v0.wav v1.wav 나갈.wav [효과음만.wav]"""
import soundfile as sf,numpy as np,sys
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from shot13 import T1,T2,T3,T4,END,N0
V2=4.546;HIT=T2+N0/24;sr=48000;N=int(END*sr);t=np.arange(N)/sr;rng=np.random.default_rng(4);vo=np.zeros(N)
for f,at_ in((sys.argv[1],0),(sys.argv[2],V2)):
    w,r=sf.read(f);w=resample_poly(w,sr,r) if r!=sr else w;i=int(at_*sr);vo[i:i+len(w)]+=w[:N-i]
vo*=.85/np.abs(vo).max()
bp=lambda x,lo,hi:(lambda y:y/(y.std()+1e-9))(sosfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),x));nz=lambda n:rng.normal(0,1,n);a=np.zeros(N)
def at(s,x,g): i=int(s*sr);n=min(len(x),N-i);a[i:i+n]+=x[:n]*g
T=lambda d:np.arange(int(d*sr))/sr
def motor(s,e,f0,f1,g,up=1.):
    q=T(e-s);u=q/(e-s);p=2*np.pi*np.cumsum(f0+(f1-f0)*u**.8)/sr;x=np.tanh(1.9*(np.sin(p)+.7*np.sin(2*p+1)+.5*np.sin(4*p+.4)+.3*np.sin(6.02*p)))+.25*bp(nz(len(q)),150,900)*(.6+.4*np.sin(p));at(s,x*np.minimum(1,np.minimum(q/.03,(e-s-q)/.03))*(1+(up-1)*u),g)
motor(0,.17,38,40,.05);motor(.15,T1,62,150,.085,.55);motor(T1,HIT,95,175,.05,2.6)
q=T(1.05);p=2*np.pi*np.cumsum(820*(1-.12*q)+26*np.sin(q*45)+14*np.sin(q*113))/sr;at(.17,(np.sin(p)*.55+.35*np.sin(2.02*p)+.22*bp(nz(len(q)),900,3800))*np.minimum(1,q/.03)*np.exp(-q*1.5),.085)   # 바퀴 미끄러짐
q=T(HIT-T1);at(T1,bp(nz(len(q)),200,1500)*(q/q[-1])**2,.05)                                     # 달려드는 바람
q=T(1.3);at(HIT,np.sin(2*np.pi*(105*q-34*q*q))*np.exp(-q*6.5),.50);at(HIT,bp(nz(len(q)),140,3200)*np.exp(-q*8),.15);at(HIT,bp(nz(len(q)),1800,7500)*np.exp(-q*17),.05)
for h,z in((211,1),(397,.7),(655,.5),(1130,.3)): at(HIT+.008,np.sin(2*np.pi*h*q)*np.exp(-q*(5+h/180)),.045*z)                                               # 철판
for k in range(70):                                                                          # 벽돌이 쏟아짐
    s=HIT+.06+1.35*rng.uniform(0,1)**1.6;d=T(.10);f=rng.uniform(170,620);at(min(s,END-.2),(np.sin(2*np.pi*f*d)*np.exp(-d*60)+.35*bp(nz(len(d)),500,3200)*np.exp(-d*75)),.050*rng.uniform(.35,1)*(1-.6*(s-HIT)/1.4))
ir=nz(int(.6*sr))*np.exp(-T(.6)*9);ir/=np.sqrt((ir**2).sum());a+=.22*fftconvolve(a,ir)[:N]
q=T(END-T3-.05);at(T3,bp(nz(len(q)),2500,7000)*np.minimum(1,q/.1)*np.exp(-q*.5)*(.8+.2*np.sin(q*9)),.008)                                                  # 김
for s,f,g in((T3+.42,520,.05),(T3+.45,300,.05)): d=T(.12);at(s,(np.sin(2*np.pi*f*d)+.4*bp(nz(len(d)),400,2200))*np.exp(-d*55),g)                                # 모자가 내려앉음
for s in(T4+.62,): d=T(.5);at(s,(np.sin(2*np.pi*1180*d)*np.exp(-d*60)+.5*bp(nz(len(d)),1500,6000)*np.exp(-d*120)),.07);at(s,np.sin(2*np.pi*196*d)*np.exp(-d*7),.07)
q=T(END-T4);p=2*np.pi*np.cumsum(33+2*np.sin(q*9))/sr;at(T4,np.tanh(2*(np.sin(p)+.6*np.sin(2*p)))*np.minimum(1,q/.05),.018)
w=np.convolve(np.abs(vo),np.ones(int(.08*sr))/(.08*sr),"same");m=(1-.42*np.clip(w/.06,0,1))*np.minimum(1,np.minimum(t/.006,(END-t)/.10));e=a*m;o=vo+e;o*=np.minimum(1,(END-t)/.06);sf.write(sys.argv[3],np.tanh(o*1.1)/1.1*.95,sr);print("봉우리",round(float(np.abs(o).max()),2))
for s,z in((0,T1),(T1,HIT),(HIT,T3),(T3,END)): i,j=int(s*sr),int(z*sr);print(round(s,2),"말",round(20*np.log10(vo[i:j].std()+1e-6),1),"효과음",round(20*np.log10(e[i:j].std()+1e-6),1))
if len(sys.argv)>4: sf.write(sys.argv[4],(e/.85).astype("f4"),sr,subtype="FLOAT")
