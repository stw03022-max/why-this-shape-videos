"""첫 장면 소리: 울리는 실내 수영장, 휙, 풍덩, 물속 먹먹함과 거품, 고무주머니 숨소리. python snd12.py v0.wav v1.wav 나갈.wav"""
import soundfile as sf,numpy as np,sys
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from shot12 import HIT,REL,TA,TB_,V2,END
sr=48000;N=int(END*sr);t=np.arange(N)/sr;rng=np.random.default_rng(4);vo=np.zeros(N)
for f,at in((sys.argv[1],0),(sys.argv[2],V2)):
    w,r=sf.read(f);w=resample_poly(w,sr,r) if r!=sr else w;i=int(at*sr);vo[i:i+len(w)]+=w[:N-i]
vo*=.85/np.abs(vo).max()
bp=lambda x,lo,hi:(lambda y:y/(y.std()+1e-9))(sosfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),x));nz=lambda n:rng.normal(0,1,n)
a=np.zeros(N);u=np.zeros(N)
def at(b,s,x,g): i=int(s*sr);n=min(len(x),N-i);b[i:i+n]+=x[:n]*g
q=np.arange(int(1.6*sr))/sr
at(a,REL-.08,bp(nz(int(.5*sr)),300,1400)*np.sin(np.pi*np.linspace(0,1,int(.5*sr)))**2,.028)                        # 휙
at(a,HIT,np.sin(2*np.pi*(120*q-46*q*q))*np.exp(-q*11),.27);at(a,HIT,bp(nz(len(q)),250,5200)*np.minimum(1,q/.012)*np.exp(-q*4.2),.062);at(a,HIT+.10,bp(nz(len(q)),900,7000)*np.minimum(1,q/.12)*np.exp(-q*3.2),.030)   # 풍덩
for k in range(26): d=np.arange(int(.05*sr))/sr;f=rng.uniform(700,2300);at(a,HIT+.45+rng.uniform(0,1.)**1.3,np.sin(2*np.pi*(f*d+f*4*d*d))*np.exp(-d*85),.022)       # 물방울
ir=nz(int(1.1*sr))*np.exp(-np.arange(int(1.1*sr))/sr*5.5);ir/=np.sqrt((ir**2).sum());a+=.42*fftconvolve(a,ir)[:N];a+=bp(nz(N),150,900)*.0035*(1+.4*np.sin(t*4.1))
lap=bp(nz(N),300,1300)*np.clip(np.sin(2*np.pi*.75*t+1),0,1)**3*.010;a+=lap
at(u,TA,np.sin(2*np.pi*(74*q-14*q*q))*np.exp(-q*3.4),.30);u+=bp(nz(N),60,260)*.022                                    # 물속
for k in range(75): d=np.arange(int(.09*sr))/sr;f=rng.uniform(230,900);at(u,TA+.02+2.0*rng.uniform(0,1)**1.9,np.sin(2*np.pi*(f*d+f*3.2*d*d))*np.exp(-d*42),.034*rng.uniform(.4,1))
br=np.sin((t-TB_)*2*np.pi/1.3-1.0);h=bp(nz(N),500,2100)*np.clip(br,0,1)**1.5*.016+bp(nz(N),300,1100)*np.clip(-br,0,1)**1.5*.008                              # 주머니 숨
win=lambda x0,x1,f=.03:np.clip((t-x0)/f,0,1)*np.clip((x1-t)/f,0,1)
lp=sosfilt(butter(2,500,"low",fs=sr,output="sos"),a);e=a*(win(-1,TA)+win(TB_,99)*.6)+(u+lp*.5)*win(TA,TB_)+h*win(TB_,99)
w=np.convolve(np.abs(vo),np.ones(int(.08*sr))/(.08*sr),"same");o=vo+e*(1-.40*np.clip(w/.06,0,1));o*=np.minimum(1,np.minimum(t/.008,(END-t)/.12));sf.write(sys.argv[3],np.tanh(o*1.1)/1.1*.95,sr);print("봉우리",round(float(np.abs(o).max()),2))
if len(sys.argv)>4: sf.write(sys.argv[4],(e*(1-.40*np.clip(w/.06,0,1))*np.minimum(1,np.minimum(t/.008,(END-t)/.12))/.85).astype("f4"),sr,subtype="FLOAT")
