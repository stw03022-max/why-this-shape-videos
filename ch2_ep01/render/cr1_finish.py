"""새 1편 마무리: 색 보정, 자막, 선택 상자. python cr1_finish.py 그림폴더 나올.mp4 몇번째 몇개 | still 그림폴더 장 나올.png"""
import sys,os,json,subprocess as sp,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
from PIL import Image,ImageDraw,ImageFont;import fastgrade
J=json.load(open(H+"/cr1_caps.json"));PL=json.load(open(H+"/cr1_time.json"));FPS=24;NF=PL[-1][2];AT=J["at"];BX=J["box"];W,Hh=1080,1920;F=os.environ.get("FT","/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf");ft={z:ImageFont.truetype(F,z) for z in(50,58,60,68,69)}
CUT=[p[1]/FPS for p in PL];LUT=(255*(np.arange(256)/255)**.72).round().astype('u1')          # 휴대폰에서도 보이게 어두운 곳을 들어 올린다
def cap(g,t):
    for i,(s,d,r,c,q) in enumerate(J["cap"]):
        e=min([s+d+.35]+[x for x in CUT if x>s+d-.03][:1]+[J["cap"][i+1][0]-.03 if i+1<len(J["cap"]) else 1e9])
        if s==AT["두문끝"]: e=J["dur"]+1
        if not s-.03<=t<e: continue
        c=c if isinstance(c,str) else c[0 if t<s+d*q else 1];f=ft[69];L=lambda x:sum(g.textlength(k,font=f) for k in x.split("*"));ls=[c]
        if L(c)>840:
            w=c.split(" ");k=min(range(1,len(w)),key=lambda k:abs(L(" ".join(w[:k]))-L(" ".join(w[k:])))+(1e5 if " ".join(w[:k]).count("*")%2 else 0));ls=[" ".join(w[:k])," ".join(w[k:])]
        for j,l in enumerate(ls):
            x=max(60,472-L(l)/2)
            for m,k in enumerate(l.split("*")): g.text((x,300+j*87),k,font=f,fill=(178,244,232) if r=="문뒤" else (255,208,64) if m%2 else (255,255,255),stroke_width=6,stroke_fill=(0,0,0));x+=g.textlength(k,font=f)
        return
def choose(g,t):
    a=AT["두문끝"]
    for j,(k,x,c) in enumerate((("1","앞문",(222,58,48)),("2","천장",(32,160,112)))):
        q=t-a-BX[j]
        if q<0: continue
        z=1+.10*max(0,1-q/.18);y=1120+j*140;w=360*z;h=112*z;u=130-(w-360)/2;v=y-(h-112)/2;g.rounded_rectangle((u,v,u+w,v+h),30,fill=(8,14,16),outline=c,width=6);g.ellipse((152,y+20,224,y+92),fill=c);g.text((188,y+56),k,font=ft[58],fill=(255,255,255),anchor="mm");g.text((250,y+56),x,font=ft[60],fill=(255,255,255),anchor="lm")
    if t>=a+BX[2]: g.rounded_rectangle((130,1404,570,1496),24,fill=(8,14,16));g.text((350,1450),"댓글에 1 또는 2",font=ft[50],fill=(255,208,64),anchor="mm")
def frame(a,f):
    t=f/FPS;a=fastgrade.grade(LUT[a],f,.007);d=AT["암전"]-t
    if 0<d<.55 and np.sin(d*61)+np.sin(d*37+1)>.4: a=(a*.30).astype("u1")          # 꺼지기 직전 손전등이 깜빡인다
    I=Image.fromarray(a).resize((W,Hh),Image.LANCZOS)
    if t<.45:         # 눈꺼풀
        k=np.interp(t,[0,.10,.40],[.46,.60,1.5]);yy,xx=np.mgrid[0:Hh,0:W].astype("f4");m=np.clip(1-(np.abs(yy-880)/960-(k-.14*((xx-540)/540)**2))/.12,0,1)[...,None];I=Image.fromarray((np.asarray(I)*m).astype("u1"))
    g=ImageDraw.Draw(I);cap(g,t);choose(g,t);return I
if __name__=="__main__":
    st=int(os.environ.get("STEP","1"));rd=lambda d,f:np.asarray(Image.open(f"{d}/{f//st*st:05d}.png").convert("RGB"))
    if sys.argv[1]=="still": frame(rd(sys.argv[2],int(sys.argv[3])),int(sys.argv[3])).save(sys.argv[4]);sys.exit()
    d,o,i,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{Hh}","-r","24","-i","-","-threads","1","-c:v","libx264","-crf",os.environ.get("CRF","15"),"-preset","veryfast","-pix_fmt","yuv420p",o],stdin=sp.PIPE)
    for f in range(NF*i//n,NF*(i+1)//n): p.stdin.write(np.asarray(frame(rd(d,f),f)).tobytes())
    p.stdin.close();p.wait();print(i,"완료",NF*(i+1)//n-NF*i//n,"장")
