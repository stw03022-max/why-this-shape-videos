"""첫 장면 합치기. python comp1.py 3D폴더 나갈폴더 장수"""
import cv2,numpy as np,sys,os,math,json
from PIL import Image,ImageDraw,ImageFont
I,O,NF=sys.argv[1],sys.argv[2],sys.argv[3];os.makedirs(O,exist_ok=True);W,H,FPS,TB=1080,1920,24,.50;rng=np.random.default_rng(2)
bg=cv2.imread("o/bgB.png").astype("f4");bg=cv2.resize(bg,(1240,int(1240*bg.shape[0]/bg.shape[1])),interpolation=cv2.INTER_CUBIC);bg=cv2.GaussianBlur(bg,(0,0),7);_l=bg.max(2,keepdims=True)*1.35;bg*=np.where(_l>120,(120+75*(1-np.exp(-(_l-120)/75)))/np.maximum(_l,1),1)
vg=np.fromfunction(lambda y,x:1-.30*(((x-W/2)/(W*.75))**2+((y-H*.45)/(H*.72))**2),(H,W)).clip(.3,1)[...,None].astype("f4")
F=ImageFont.truetype("NanumSquareB.ttf",84);G=ImageFont.truetype("NanumSquareB.ttf",36);CAP=json.load(open("cap1.json"))   # [[시작,끝,글,[노란 시작,끝]]]
def cap(o,t):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im)
    for a,b,s,(i,j) in CAP:
        if a<=t<b:
            x=(W-d.textlength(s,F))/2
            for p,k in((s[:i],0),(s[i:j],1),(s[j:],0)): d.text((x,300),p,font=F,fill=(255,214,64) if k else (255,255,255),stroke_width=7,stroke_fill=(16,18,24));x+=d.textlength(p,F)
    s="1979년 미국 프로농구";d.text(((W-d.textlength(s,G))/2,415),s,font=G,fill=(232,234,238),stroke_width=4,stroke_fill=(16,18,24));return np.asarray(im)[...,::-1]
def frame(n):
    t=n/FPS;q=t-TB;z=1+.035*t;k=math.exp(-max(0,q)*7)*(q>0);M=np.float32([[z,0,W/2-z*620+14*k*math.sin(q*70)],[0,z,H/2-z*bg.shape[0]*.47+16*k*math.cos(q*83)]]);b=cv2.warpAffine(bg,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*1.35
    c=cv2.imread(f"{I}/{n:04d}.png",-1).astype("f4");c=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255);a=c[...,3:]/255;o=b*(1-a)+c[...,:3]*a
    hi=np.clip(o-185,0,None);o=o+cv2.GaussianBlur(hi,(0,0),22)*.75+cv2.GaussianBlur(hi,(0,0),5)*.25;o=o*vg;o=(o-88)*1.16+103
    if 0<q<.16: o=o+(255-o)*.30*(1-q/.16)
    return cap(o+rng.normal(0,2.2,(H,W,1)),t)
if __name__=="__main__":
    for n in ([int(x) for x in NF.split(",")] if "," in NF else range(int(NF))): cv2.imwrite(f"{O}/{n:04d}.png",frame(n))
