"""목소리가 묻히지 않게 배경음을 섞는다.
bed(...): 부드러운 배경 화음 | under(배경, 목소리, 말하는 시각, SR): 말하는 동안 배경을 목소리보다 일정 dB 아래로 묶음 | report(...): 합격 검사"""
import numpy as np;from scipy.signal import butter,sosfiltfilt
def lp(x,f,SR,o=2): return sosfiltfilt(butter(o,f,"low",fs=SR,output="sos"),x)
def rms(x,SR,w=.20): n=int(w*SR);c=np.cumsum(np.r_[0,x*x]);i=np.arange(len(x));a=np.clip(i-n//2,0,len(x));b=np.clip(i+n//2,0,len(x));return np.sqrt((c[b]-c[a])/np.maximum(b-a,1)+1e-12)
def bed(n,SR,chords,bar):
    """느리게 피어나는 화음. chords(초)->주파수들. 튕기는 소리와 높은 배음이 없다"""
    y=np.zeros(n);L=int(bar*1.9*SR);t=np.arange(L)/SR;e=np.sin(np.pi*np.arange(L)/L)**1.3
    for k in range(int(n/SR/bar)+1):
        a=int((k-.35)*bar*SR);z=np.zeros(L)
        for j,h in enumerate(chords(max(0,a/SR))): z+=(np.sin(2*np.pi*h*t+j)+.5*np.sin(2*np.pi*h*1.003*t)+.18*np.sin(4*np.pi*h*t))/(1+.35*j)
        i0,i1=max(0,a),min(n,a+L)
        if i1>i0: y[i0:i1]+=(z*e)[i0-a:i1-a]
    return y/np.abs(y).max()
def mask(n,SR,T):
    m=np.zeros(n)
    for a,b in T: m[max(0,int((a-.12)*SR)):int((b+.10)*SR)]=1
    k=int(.12*SR);return np.clip(np.convolve(m,np.ones(k)/k,"same"),0,1)
def under(bg,v,T,SR,talk=22.,rest=17.,top=2200):
    m=mask(len(bg),SR,T);bg=lp(bg,top,SR);s=lp(bg,900,SR);bg=bg*(1-m)+(s+.25*(bg-s))*m           # 말하는 동안 말소리 음역을 비운다
    ref=np.sqrt((v[m>.5]**2).mean());cap=ref*10**(-(talk*m+rest*(1-m))/20);g=np.minimum(1,cap/rms(bg,SR));k=int(.06*SR);w=np.hanning(k);return bg*np.convolve(g,w/w.sum(),"same")
def report(bg,v,T,SR):
    f=lambda x:sosfiltfilt(butter(4,[1000,4000],"band",fs=SR,output="sos"),x);R=lambda x:10*np.log10((x*x).mean()+1e-12);B,V=f(bg),f(v);ok=True
    for a,b in T:
        i,j=int(a*SR),int(b*SR);d,q=R(v[i:j])-R(bg[i:j]),R(V[i:j])-R(B[i:j]);z=d>=18 and q>=25;ok&=bool(z);print(f"  {a:.1f}초 목소리가 배경보다 {d:.0f}dB, 말소리 음역 {q:.0f}dB","" if z else "<- 묻힘")
    print("배경음 합격" if ok else "배경음 불합격");return ok
