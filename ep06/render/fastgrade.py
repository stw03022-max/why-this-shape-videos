"""burst_finish.grade 와 같은 색 보정을 빠르게: 소수 자리를 줄이고, 번짐은 작은 그림에서 계산, 비네트는 한 번만"""
import numpy as np;from scipy.ndimage import gaussian_filter as gf;from PIL import Image
_V={};A1=np.array((-.010,.004,.010),"f4");A2=np.array((.016,.010,-.006),"f4")
_x=np.linspace(0,1,4096,dtype="f4");LUT=(_x*.35+.65*(_x**1.35*(1+.35*(1-_x)*_x*4*.5))).astype("f4");_m=np.linspace(0,1,256);TL=np.where(_m>.70,.70+.22*(1-np.exp(-(_m-.70)/.22)),_m)/np.maximum(_m,1e-4);TL=TL.astype("f4")
def grade(a,f=0,g=.012):
    h,w=a.shape[:2];x=a.astype("f4")/255;x*=TL[a.max(2)][...,None]
    q=4;s=np.clip(x-.62,0,1)
    if s.max()>0:
        d=s[:h//q*q,:w//q*q].reshape(h//q,q,w//q,q,3).mean((1,3));d=gf(d,(w/45/q,w/45/q,0));x+=np.stack([np.asarray(Image.fromarray(d[...,c]).resize((w,h),Image.BILINEAR)) for c in range(3)],-1)*.6
    l=x.mean(2,keepdims=True);np.clip(x,0,1,out=x);x=LUT[(x*4095+.5).astype("i4")];x+=A1*(1-l)+A2*l*np.sqrt(np.maximum(l,0))
    if (h,w) not in _V: yy,xx=np.mgrid[0:h,0:w];_V[h,w]=(1-.34*np.clip((((xx/w-.5)/.72)**2+((yy/h-.5)/.70)**2),0,1)[...,None]**1.3).astype("f4")
    x*=_V[h,w];x+=np.random.default_rng(f).standard_normal((h,w,1),dtype="f4")*g;np.clip(x,0,1,out=x);return (x*255+.5).astype("u1")
