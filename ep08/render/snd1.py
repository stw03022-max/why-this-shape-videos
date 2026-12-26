"""첫 장면 소리. 림 '쾅' + 유리 깨짐 + 쏟아지는 조각 + 관중. python snd1.py 말.wav 나갈.wav 길이"""
import soundfile as sf,numpy as np,sys
from scipy.signal import butter,sosfilt
v,sr=sf.read(sys.argv[1]);D=float(sys.argv[3]);N=int(D*sr);rng=np.random.default_rng(4);t=np.arange(N)/sr;TB=.50
f=lambda lo,hi,x=None:(lambda y:y/y.std())(sosfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),rng.normal(0,1,N) if x is None else x))
def at(o,s,x,g): i=int(s*sr);n=min(len(x),N-i);o[i:i+n]+=x[:n]*g
e=np.zeros(N);q=np.arange(int(.9*sr))/sr
at(e,.42,sum(a*np.sin(2*np.pi*fr*q+k)*np.exp(-q*d) for k,(fr,a,d) in enumerate(((187,1,9),(431,.7,11),(688,.5,14),(1130,.35,18),(1760,.2,24)))),.10)      # 림
at(e,.42,np.sin(2*np.pi*(62*q-20*q*q))*np.exp(-q*11),.34)                                                                                                    # 묵직한 쿵
b=f(1800,9500)*np.where(t>TB,np.exp(-(t-TB)*13),0);b2=f(900,5200)*np.where(t>TB+.05,np.exp(-(t-TB-.05)*5),0);e+=b*.15+b2*.045
def ping(): fr=rng.uniform(2300,8200);d=rng.uniform(28,90);x=np.arange(int(.12*sr))/sr;return (np.sin(2*np.pi*fr*x)+.5*np.sin(2*np.pi*fr*1.47*x))*np.exp(-x*d)
for s in np.r_[TB+rng.exponential(.10,130),rng.uniform(TB+.25,D-.1,240)]:
    if s<D-.02: at(e,s,ping(),rng.uniform(.004,.022)*(1.4 if s<TB+.3 else .55))
crowd=f(260,1500)*(1+.25*np.sin(t*5+np.sin(t*2.3)));e+=crowd*(.010+.024*np.clip((t-TB-.1)/.5,0,1)*np.exp(-np.clip(t-TB-1,0,9)*.5))
at_=int(.0*sr);vo=np.zeros(N);vo[:min(N,len(v))]=v[:N];env=np.convolve(np.abs(vo),np.ones(int(.08*sr))/(.08*sr),"same");duck=1-.45*np.clip(env/.06,0,1)*(t>TB+.35)
o=vo+e*duck*.9;o*=np.minimum(1,np.minimum(t/.01,(D-t)/.10));sf.write(sys.argv[2],np.tanh(o*1.15)/1.15*.97,sr);print("봉우리",round(float(np.abs(o).max()),2))
