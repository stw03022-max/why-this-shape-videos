"""첫 장면 합치기. python shot.py 나갈폴더 [장 번호,...]"""
import cv2,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24;TC=1.72;END=3.62;rd=lambda f,k=1:cv2.imread(f,k).astype("f4");rng=np.random.default_rng(7)
ss=lambda x:(lambda q:q*q*(3-2*q))(min(1,max(0,x)))
def put(o,im,a,x,y,s=1.,r=0.,cx=None,cy=None):
    """im 의 (cx,cy) 를 화면 (x,y) 에"""
    h,w=im.shape[:2];cx=w/2 if cx is None else cx;cy=h/2 if cy is None else cy;c,n=math.cos(r)*s,math.sin(r)*s;M=np.float32([[c,-n,x-c*cx+n*cy],[n,c,y-n*cx-c*cy]])
    A=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_LINEAR)[...,None];return o*(1-A)+cv2.warpAffine(im*1.,M,(W,H),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*A
grade=lambda x,g=1.,c=1.,t=(0,0,0):((x-128)*c+128)*g+np.array(t)
# 사람
m=rd("o/M55.png");q=cv2.imread("g/man.png",-1)[...,3];bg=cv2.GaussianBlur(np.where(cv2.dilate(q,np.ones((45,45)))[...,None]>0,184.,m),(0,0),25);d=np.abs(m-bg).max(2);near=cv2.dilate((q>40).astype("u1"),np.ones((41,41)));mk=((d>26)&(near>0)).astype("u1");mk=cv2.morphologyEx(mk,cv2.MORPH_CLOSE,np.ones((7,7)))
nl,lb,st,_=cv2.connectedComponentsWithStats(mk);mk=(lb==1+np.argmax(st[1:,4])).astype("f4");MA=cv2.GaussianBlur(cv2.erode(mk,np.ones((3,3))),(0,0),1.);MAN=grade(m,1.06,1.04)
# 기차 가까이
C=rd("o/C45.png");c3=cv2.imread("g/cars.png",-1).astype("f4");CA=cv2.GaussianBlur(cv2.erode((c3[...,3]>128).astype("f4"),np.ones((3,3))),(0,0),.9);CA[:700,200:320]=0
wh=np.zeros(CA.shape,"f4");wh[685:738,200:318]=c3[685:738,200:318,3]/255;C=np.where(wh[...,None]>.05,c3[...,:3]*1.25+8,C);z=np.zeros_like(CA);z[685:800,200:318]=1;CA=np.where(z>0,np.maximum(np.where(c3[...,3]>128,1.,0.),wh),CA).astype("f4");C=grade(C,.98,1.10)
# 풍경
b2=rd("o/bg2.png")[:,:1180];b1=rd("o/bg1.png")[34:742,70:1395]
def scape(b,yl,s,top,t,v,gv):
    """yl: 들판이 시작되는 줄(그림 기준). 위는 v, 들판은 gv 로 흐른다"""
    B=cv2.resize(b,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);h,w=B.shape[:2];B=np.hstack([B,B[:,::-1]]);w*=2;x=int(v*t)%w;o=np.roll(B,-x,1)[:,:W];
    f=np.zeros((H,W,3),"f4");f[:]=o[0].mean(0);y0=max(0,top);src=o[max(0,-top):];n=min(H-y0,len(src));f[y0:y0+n]=src[:n]
    if y0: f[:y0]=cv2.resize(o[:60],(W,y0+1))[:y0][::-1];
    g0=top+int(yl*s);g=b[yl:];G=cv2.resize(np.hstack([g,g[:,::-1]]),(int(w*1.1),H-g0),interpolation=cv2.INTER_LINEAR);k=int(gv/FPS*.9);G=np.roll(G,-int(gv*t)%G.shape[1],1);G=np.hstack([G,G[:,:W]]);G=cv2.blur(G[:,:W+k+1],(k,1))[:,k//2:k//2+W]
    e=np.clip((np.arange(H-g0)/60.),0,1)[:,None,None];f[g0:]=f[g0:]*(1-e)+G*e;return f
FL=[(rng.uniform(0,1),rng.uniform(0,1),rng.uniform(.4,1.)) for _ in range(150)]
def snow(o,t,v,big):
    l=np.zeros((H,W),"f4")
    for x,y,z in FL:
        s=z*z*v;X=(x*1300-s*t)%1300-110;Y=(y*2000+260*z*t+20*math.sin(t*3+x*20))%2000-40;L=s/FPS*.6;cv2.line(l,(int(X*8),int(Y*8)),(int((X+L)*8),int((Y-L*.12)*8)),.30+.45*z,max(1,int(big*z*z)),cv2.LINE_AA,3)
    l=cv2.GaussianBlur(l,(0,0),1.3)[...,None];return o*(1-l*.75)+np.array([238,238,236.])*l*.75
# 멀리서 본 기차
w_=rd("o/W45.png")[96:544];w3=cv2.imread("g/wide.png",-1).astype("f4");wa=(w3[...,3]>110).astype("u1");wa=cv2.morphologyEx(wa,cv2.MORPH_CLOSE,np.ones((5,5))).astype("f4");WA=cv2.GaussianBlur(wa,(0,0),.7);w_=grade(w_,.95,1.12);P0=672
w_=np.hstack([w_[:,:P0]]*3);WA=np.hstack([WA[:,:P0]]*3)   # 한 칸 폭 = 672
R=[cv2.imread(f"g/r{i}.png",-1).astype("f4") for i in range(8)]
def shotA(t):
    q=t/TC;sh=3*math.sin(t*41)+2*math.sin(t*67);zm=1.03+.10*q;o=scape(b2,640,1.95,-330,t+.6,300,1500);cx,cy=540,900
    o=put(o,C,CA,540+(0-0)*zm+sh*.4,960+sh-(cy-960)*(zm-1),1920/1344*zm)
    u=.20+.62*q;x=350+360*u;y=842-95*4*u*(1-u)+40*u;o=put(o,MAN,MA,540+(x-540)*zm,960+(y-960)*zm,.92*zm,-.10+.22*u,455,410);return snow(o,t,1500,7)
def shotB(t):
    q=(t-TC)/(END-TC);S=2.25;pm=1344/(2*11.55)*S;o=scape(b1,618,2.05,-40,t,110,900);hz=np.exp(-((np.arange(H)-930)/230.)**2)[:,None,None]*.72;o=o*(1-hz)+np.array([206,203,199.])*hz;yt=1050;top=yt-int((409)*S)+0
    xm=300+470*q;wx=2.6+(t-TC)*4.3;off=xm-(wx%11.55)*pm   # 사람이 선 자리와 칸을 맞춘다
    edge=int(P0*S);X0=off;b_=2*math.sin(t*23)
    big=cv2.resize(w_,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC);bA=cv2.resize(WA,None,fx=S,fy=S);sft=X0-336*S*0-edge
    ry=int(yt+(376-147)*S);sd=np.zeros((H,W),'f4');sd[ry-40:ry+26]=1;sd=cv2.GaussianBlur(sd,(0,0),18)[...,None];o=o*(1-.6*sd);o[ry-3:ry+9]=(62,64,70)
    o=put(o,big,bA,sft,yt-147*S+b_,1.,0,0,0)
    # 지붕 발판: 그림 y=242(전체 448) / 칸 틈에서는 살짝 뜬다
    g=((wx%11.55)-GX)/1.5;hop=.55*max(0,1-g*g) if abs(g)<1 else 0;f=R[int(t*11.5)%8] if not hop else R[2];k=pm/(320/2.6);o=put(o,f[...,:3]*1.1,f[...,3]/255,xm,yt+b_-hop*pm,k,0,160,294);return snow(o,t,1000,4)
GX=5.77
F=ImageFont.truetype("NanumSquareB.ttf",82);CAP=[(0,1.25,"옛날 화물 기차는",(3,5)),(1.25,2.15,"사람이 지붕 위를",(4,8)),(2.15,END,"달려서 세웠습니다",(0,3))]
def cap(o,t):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im)
    for a,b,s,(i,j) in CAP:
        if a<=t<b:
            x=(W-d.textlength(s,F))/2
            for p,k in((s[:i],0),(s[i:j],1),(s[j:],0)): d.text((x,300),p,font=F,fill=(255,214,64) if k else (255,255,255),stroke_width=7,stroke_fill=(16,18,24));x+=d.textlength(p,F)
    return np.asarray(im)[...,::-1]
def frame(n): t=n/FPS;return cap(shotA(t) if t<TC else shotB(t),t)
if __name__=="__main__":
    o=sys.argv[1];os.makedirs(o,exist_ok=True)
    for n in ([int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else range(int(END*FPS))): cv2.imwrite(f"{o}/{n:04d}.png",frame(n))
