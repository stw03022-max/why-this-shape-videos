"""첫 장면 소리: 여름 매미, 옛 트럭 엔진, 의자에 '퍽', 스프링 튕김, 바퀴 굴러감. python snd9.py 나갈.wav"""
import soundfile as sf,numpy as np,sys
from scipy.signal import butter,sosfilt,resample_poly
from shot9 import HITS,END,V2
sr=48000;N=int(END*sr);t=np.arange(N)/sr;rng=np.random.default_rng(4);vo=np.zeros(N)
for f,at in(("v/v0_2.wav",0),("v/v1_5.wav",V2)):
    w,r=sf.read(f);w=resample_poly(w,sr,r) if r!=sr else w;i=int(at*sr);vo[i:i+len(w)]+=w[:N-i]
vo*=.85/np.abs(vo).max()
bp=lambda x,lo,hi:(lambda y:y/y.std())(sosfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),x))
e=bp(rng.normal(0,1,N),4200,6800)*(.5+.5*np.sin(2*np.pi*7*t)**2)*.006                 # 매미
p=2*np.pi*(27*t+.4*np.sin(t*3));e+=np.tanh(2.2*(np.sin(p)+.6*np.sin(2*p+1)+.4*np.sin(3*p)))*.045+bp(rng.normal(0,1,N),120,700)*(.6+.4*np.sin(p))*.012     # 엔진
def at(s,x,g): i=int(s*sr);n=min(len(x),N-i);e[i:i+n]+=x[:n]*g
q=np.arange(int(.9*sr))/sr
for h in HITS:
    at(h,np.sin(2*np.pi*(95*q-60*q*q))*np.exp(-q*16)+.4*bp(rng.normal(0,1,len(q)),200,1500)*np.exp(-q*38),.36)      # 퍽
    b=q[:int(.55*sr)];at(h+.05,np.sin(2*np.pi*(150*b+9*np.sin(2*np.pi*17*b)*np.exp(-b*4)))*np.exp(-b*6),.13)               # 띠용
    at(h+.1,sum(np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,d in((910,14),(1490,19),(2210,26))),.022)                          # 쇠사슬
w=np.convolve(np.abs(vo),np.ones(int(.08*sr))/(.08*sr),"same");o=vo+e*(1-.35*np.clip(w/.06,0,1));o*=np.minimum(1,np.minimum(t/.008,(END-t)/.12));sf.write(sys.argv[1],np.tanh(o*1.1)/1.1*.95,sr);print("봉우리",round(float(np.abs(o).max()),2))
