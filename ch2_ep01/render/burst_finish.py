"""굽은 그림들 -> 색 마무리 + 소리 -> 영상. python burst_finish.py 그림폴더 소리.wav 나올.mp4 [--fps 24]"""
import sys,glob,subprocess as sp,numpy as np;from PIL import Image
import numpy as np;from scipy.ndimage import gaussian_filter as gf
def grade(a,f=0,g=.012):
    x=a.astype("f4")/255;h,w=x.shape[:2];m=x.max(2,keepdims=True);t=np.where(m>.70,.70+.22*(1-np.exp(-(m-.70)/.22)),m);x=x*t/np.maximum(m,1e-4);b=gf(np.clip(x-.62,0,1),(w/45,w/45,0));x=x+b*.6
    l=x.mean(2,keepdims=True);x=np.clip(x,0,1);x=x*.35+.65*(x**1.35*(1+.35*(1-x)*x*4*.5));x=x+(np.array((-.010,.004,.010))*(1-l)+np.array((.016,.010,-.006))*l**1.5)
    yy,xx=np.mgrid[0:h,0:w];v=1-.34*np.clip((((xx/w-.5)/.72)**2+((yy/h-.5)/.70)**2),0,1)[...,None]**1.3;x=x*v+np.random.default_rng(f).normal(0,g,(h,w,1))
    return (np.clip(x,0,1)*255+.5).astype("u1")
def one(a): i,f=a;return grade(np.asarray(Image.open(f).convert("RGB").resize((1080,1920),Image.LANCZOS)),i).tobytes()
if __name__=="__main__":
    from multiprocessing import Pool
    d,w,o=sys.argv[1:4];F=sorted(glob.glob(d+"/*.png"));fps=sys.argv[5] if len(sys.argv)>5 else "24"
    p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",fps,"-i","-","-i",w,"-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",o],stdin=sp.PIPE)
    with Pool(4) as P:
        for b in P.imap(one,enumerate(F),4): p.stdin.write(b)
    p.stdin.close();p.wait();print(len(F),"장")
