import soundfile as sf,numpy as np
from scipy.signal import butter,sosfilt
v,sr=sf.read("/home/user/why-this-shape-videos/ep07/voice/v0.wav");N=int(3.625*sr);rng=np.random.default_rng(1);o=np.zeros(N);o[:min(N,len(v))]=v[:N];t=np.arange(N)/sr
f=lambda lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),rng.normal(0,1,N))
b=f(45,160);b/=b.std();w=f(300,1100);w/=w.std();bed=b*.020*(1+.3*np.sin(t*9))+w*.005*(1+.5*np.sin(t*1.7))
for k in np.arange(.05,3.6,.62):
    for d,g in((0,1),(.13,.8)):
        i=int((k+d)*sr);n=min(int(.09*sr),N-i)
        if n>0: q=np.arange(n)/sr;bed[i:i+n]+=g*.05*np.exp(-q*55)*(np.sin(2*np.pi*95*q)+.5*rng.normal(0,1,n)*np.exp(-q*120))
fd=np.minimum(1,np.minimum(t/.03,(t[-1]-t)/.12));sf.write("s.wav",np.tanh((o+bed)*fd*1.3)/1.3,sr)
