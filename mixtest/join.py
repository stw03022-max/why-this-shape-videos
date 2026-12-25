"""사진 장면 + 3D 장면 + 자막 + 소리"""
import sys,os,subprocess as sp,numpy as np,cv2
R="/home/user/why-this-shape-videos/ep06/render";sys.path[:0]=[R,"/home/user/video-studio/skills/video-studio/scripts"]
import shorts,ep8_finish as G
NF=263;C=G.captions();CI=[[c,None] for c in C];rg=np.random.default_rng(1);GR=[cv2.GaussianBlur(rg.normal(0,1,(1920,1080)).astype("f4"),(0,0),.8)*3.4 for _ in range(6)]
yy,xx=np.mgrid[0:1920,0:1080];vg=(1-.16*(((xx-540)/760)**2+((yy-960)/1350)**2)).astype("f4")[...,None]
def look(a,real):
    if not real:
        a=cv2.resize(a,(1080,1920),interpolation=cv2.INTER_LANCZOS4).astype("f4");b=cv2.GaussianBlur(a,(0,0),1.6);a=a+.7*(a-b);x=(a/255).clip(0,1);a=(x*.55+(x*x*(3-2*x))*.45)*255*.97
    else: a=a.astype("f4")
    return a*vg
def frame(f):
    p=f"FA/{f:05d}.png";real=os.path.exists(p);a=cv2.imread(p if real else f"F/{f:05d}.png");a=look(a,real)+GR[f%6][...,None];a=a.clip(0,255).astype("u1")[...,::-1].copy();t=f/24
    for q in CI:
        s,e=q[0]["t"]
        if s<=t<e:
            if q[1] is None: im=shorts.draw(q[0],"ko");ys=np.nonzero(im[...,3].any(1))[0];q[1]=(ys[0],ys[-1]+1,im[ys[0]:ys[-1]+1].copy())
            y0,y1,im=q[1];k=min(1,(t-s)/.10+.55) if s>0 else 1;al=im[...,3:]/255*k;a[y0:y1]=(a[y0:y1]*(1-al)+im[...,:3]*al).astype("u1")
    return a
if __name__=="__main__":
    if len(sys.argv)>2:
        for f in map(int,sys.argv[2].split(",")): cv2.imwrite(f"{sys.argv[1]}_{f:05d}.png",frame(f)[...,::-1])
    else:
        w="/home/user/옛사람채널/24_운전대편_완성본.mp4";D=NF/24;p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-i",w,"-map","0:v","-map","1:a","-t",str(D),"-af",f"afade=t=out:st={D-.10:.3f}:d=0.1","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",sys.argv[1]],stdin=sp.PIPE)
        for f in range(NF): p.stdin.write(frame(f).tobytes())
        p.stdin.close();p.wait();print("완료")
