"""기어 순서 편 7.42초부터 끝까지. gr 폴더에서 쓴다. ff(n) = n번째 칸"""
import cv2,numpy as np,math,json,os,sys
from PIL import Image,ImageDraw,ImageFont
import shot13 as S1
from shot13 import W,H,ss,plate,put,smoke,fit,cutout,F_ as F,NZ
FPS=24;END=54.0;GOLD=(255,214,64);WHT=(255,255,255);INK=(16,18,24);ORG=(255,128,40);GRN=(70,225,120);GRY=(170,182,196)
CUTS=[(7.41,"macro"),(12.33,"lever"),(14.02,"top"),(16.02,"manual"),(20.53,"blue"),(23.22,"mud"),(26.92,"swap"),(30.58,"power"),(35.46,"rule"),(39.61,"spring"),(42.85,"again"),(44.60,"creep"),(48.12,"roll"),(49.98,"auto"),(51.60,"stop")]
CAPS=[(7.55,8.70,"옛날 *자동 기어*는"),(8.70,9.36,"맨 끝에"),(9.36,10.14,"전진인 *L*과"),(10.14,10.85,"후진인 *R*이"),(10.85,12.33,"딱 붙어 있었습니다!"),(12.36,13.92,"손이 *한 칸*만 더 내려가도"),(13.92,16.02,"차는 *정반대*로 달린 겁니다"),(16.05,17.03,"게다가 *수동차*를"),(17.03,17.83,"몰던 사람들은"),(17.83,19.05,"레버를 *아래로* 내려서"),(19.05,20.53,"출발했으니까요"),(20.69,21.74,"그런데 이 순서"),(21.74,23.20,"*일부러* 고른 거였습니다!"),(23.34,24.15,"진흙에 빠지면"),(24.15,25.10,"*앞뒤로* 흔들어"),(25.10,26.90,"나오기 편했거든요"),(27.08,28.62,"결국 전진과 후진 사이에"),(28.62,30.56,"*중립*을 끼워 넣었습니다!"),(30.62,32.22,"이제는 손이 한 칸 빗나가도"),(32.22,33.42,"*엔진 힘*이 끊길 뿐"),(33.42,35.44,"반대로 튀어 나가진 않죠"),(35.48,36.55,"우리나라 규칙에도"),(36.55,38.30,"중립은 *전진과 후진 사이*라고"),(38.30,39.60,"적혀 있습니다"),(39.77,41.05,"그런데 손을 놓으면"),(41.05,42.02,"*제자리로* 돌아오는"),(42.02,42.85,"기어가 나오자"),(42.85,44.58,"사람들이 *또* 속았습니다!"),(44.60,46.14,"*주차*인 줄 알고 내렸는데"),(46.14,48.10,"차가 굴러간 겁니다"),(48.28,49.05,"그래서 이번엔"),(49.05,50.05,"사람이 깜빡해도"),(50.05,50.90,"차가 *알아서*"),(50.90,52.70,"*주차*로 바꾸게 했죠")]
I={};C3={}
def rgba(d,n):
    k=(d,n)
    if k not in C3:
        if len(C3)>6: C3.pop(next(iter(C3)))
        q=cv2.resize(cv2.imread(f"b/{d}/{n:04d}.png",-1),(W,H),interpolation=cv2.INTER_CUBIC).astype("f4");a=np.clip(q[...,3:]/255,0,1);C3[k]=(np.clip(q[...,:3],0,255)*a,a[...,0],json.load(open(f"b/{d}/{n:04d}.json")))
    return C3[k]
def over(o,d,n,z=1.,cx=W/2,cy=H/2,dx=0,dy=0,sh=.5,sb=26,sd=(0,18)):
    """입체로 구운 것을 배경에 얹는다(그림자까지). 자리 바꾸는 함수도 돌려준다"""
    c,a,J=rgba(d,n);M=np.float32([[z,0,cx-cx*z+dx],[0,z,cy-cy*z+dy]])
    if z!=1 or dx or dy: c=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR);a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)
    if sh: s=cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,sd[0]],[0,1,sd[1]]]),(W,H)),(0,0),sb);o=o*(1-sh*s)[...,None]
    return o*(1-a[...,None])+c,lambda p:(M[0,0]*p[0]+M[0,2],M[1,1]*p[1]+M[1,2]),J
def draw(o,fn):
    im=Image.fromarray(o.clip(0,255).astype("u1")[...,::-1]);fn(ImageDraw.Draw(im,"RGBA"));return np.asarray(im)[...,::-1].astype("f4")
def lab(d,x,y,s,size=58,c=WHT,k=1.,anc="mm"):
    """튀어나오는 이름표"""
    if k<=0: return
    z=size*(.6+.4*min(1,k)+.12*math.sin(min(1,k)*math.pi));d.text((x,y),s,font=F(int(z)),fill=(*c,int(255*min(1,k*2))),stroke_width=max(4,int(z*.10)),stroke_fill=(*INK,int(255*min(1,k*2))),anchor=anc)
def note(d,s,k=1.,y=1600,size=42): d.text((W/2,y),s,font=F(size),fill=(235,238,242,int(235*k)),stroke_width=4,stroke_fill=(*INK,int(235*k)),anchor="mm")
def arrow(d,p,q,c,w=16,k=1.,head=46):
    x0,y0=p;x1,y1=q;x1,y1=x0+(x1-x0)*k,y0+(y1-y0)*k;l=math.hypot(x1-x0,y1-y0)
    if l<8: return
    u=((x1-x0)/l,(y1-y0)/l);h=min(head,l);bx,by=x1-u[0]*h,y1-u[1]*h;n=(-u[1],u[0])
    for e,cc in((7,(*INK,255)),(0,(*c,255))): d.line([(x0,y0),(bx,by)],fill=cc,width=w+2*e);d.polygon([(x1+u[0]*e*1.6,y1+u[1]*e*1.6),(bx+n[0]*(h*.62+e*1.6)-u[0]*e,by+n[1]*(h*.62+e*1.6)-u[1]*e),(bx-n[0]*(h*.62+e*1.6)-u[0]*e,by-n[1]*(h*.62+e*1.6)-u[1]*e)],fill=cc)
def glow(o,x,y,r,c,k): yy,xx=np.ogrid[0:H,0:W];return o+(np.exp(-((xx-x)**2+(yy-y)**2)/(2.*r*r))[...,None]*k*np.array(c[::-1],"f4")).astype("f4")
def jolt(u,a): return S1.jolt(u,a) if u>0 else (0,0)
def shift(o,dx,dy,z=1.): return cv2.warpAffine(o,np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def grad(a,b): k=np.linspace(0,1,H)[:,None,None];return np.repeat((np.array(a[::-1],"f4")*(1-k)+np.array(b[::-1],"f4")*k),W,1).astype("f4")
def row(d,x,y,word,on,s=92,gap=16,vert=False,dim=.35,pad=None):
    """기어 글자 한 줄. on={글자:색}"""
    n=len(word);R={}
    for i,c in enumerate(word):
        px,py=(x,y+(i-(n-1)/2)*(s+gap)) if vert else (x+(i-(n-1)/2)*(s+gap),y);col=on.get(c);d.rounded_rectangle([px-s/2,py-s/2,px+s/2,py+s/2],s*.2,fill=(*(col or (38,44,54)),255 if col else 225),outline=(255,255,255,210 if col else 80),width=4);d.text((px,py),c,font=F(int(s*.66)),fill=(*(INK if col else (190,198,208)),255),anchor="mm");R[c]=(px,py)
    return R
def load():
    S1.load();I["dash"]=S1.I["dash"]
    for k,p in(("toplot","toplot2"),("cab","cab40"),("mud","mud2"),("bench","bench"),("cons","cons"),("drive","drive"),("low","low"),("door2","door"),("clus","clus")):
        if os.path.exists(f"o/{p}.png"): I[k]=fit(f"o/{p}.png")
        elif k in("mud","toplot"): I[k]=fit(f"g/{k}_in.png")
        elif k=="door2": I[k]=fit("o/door.png")
    for k in("hand1","hand2","pencil","topcar","side","suvside","walk","suv","tire","shoe"):
        if os.path.exists(f"g/{k}.png"): m=cv2.imread(f"g/{k}.png",-1).astype("f4");I[k]=(m[...,:3],m[...,3]/255)
    I["dark"]=grad((40,52,58),(10,13,17));I["lab"]=grad((74,92,112),(26,33,42));bp()
def bp():
    """설계도: 파란 종이에 흰 줄로 그린 글자판"""
    w,h=2400,2400;p=np.zeros((h,w,3),"f4")+np.array((104,58,22),"f4");p*=(.90+.20*cv2.resize(NZ[0],(w,h)))[...,None]
    for st,g in((50,.10),(250,.22)):
        for x in range(0,w,st): p[:,x:x+2]=p[:,x:x+2]*(1-g)+255*g
        for y in range(0,h,st): p[y:y+2]=p[y:y+2]*(1-g)+255*g
    im=Image.fromarray(p.clip(0,255).astype("u1")[...,::-1]);d=ImageDraw.Draw(im,"RGBA");c=(232,242,252,235);cx,cy=1200,1420
    for r,z in((860,6),(820,3),(470,6),(430,3),(300,6),(90,5)): (d.arc([cx-r,cy-r,cx+r,cy+r],214 if r>400 else 0,326 if r>400 else 360,fill=c,width=z))
    for a in(214,326): q=math.radians(a);d.line([(cx+430*math.cos(q),cy+430*math.sin(q)),(cx+860*math.cos(q),cy+860*math.sin(q))],fill=c,width=6)
    I["bpL"]={}
    for i,ch in enumerate("PNDLR"): q=math.radians(-126+18*i);x,y=cx+680*math.cos(q),cy+680*math.sin(q);t=Image.new("RGBA",(260,260));ImageDraw.Draw(t).text((130,130),ch,font=F(150),fill=c,anchor="mm");t=t.rotate(36-18*i,resample=Image.BICUBIC);im.paste(t,(int(x-130),int(y-130)),t);d.line([(cx+520*math.cos(q),cy+520*math.sin(q)),(cx+570*math.cos(q),cy+570*math.sin(q))],fill=c,width=6);I["bpL"][ch]=(x,y)
    d.line([(cx,cy+360),(cx,cy-920)],fill=(232,242,252,90),width=2);d.line([(cx-900,cy),(cx+900,cy)],fill=(232,242,252,90),width=2);I["bp"]=np.asarray(im.filter(__import__("PIL.ImageFilter",fromlist=["x"]).GaussianBlur(.8)))[...,::-1].astype("f4")
# ── 장면. t=영상 시각, u=장면 안 시각
def macro(t,u):
    k=u/1.85;o=plate(I["dash"],1.25+.06*k,W/2-120+60*k,980,bl=24)*.42;n=min(43,int(43*min(1,k))) if t<9.62 else 44 if t<10.42 else 45;z=1+.05*ss(t,9.3,10.8)+.17*ss(t,10.85,12.3);o,q,J=over(o,"macro",n,z,620,820,0,-8*ss(t,10.85,12.3));L,R=q(J["L"]),q(J["R"]);a=ss(t,9.62,9.72);b=ss(t,10.42,10.52)
    if n>=44: o=glow(o,*L,120,GRN,.22*a);o=glow(o,*R,120,ORG,.30*b)
    def f(d):
        lab(d,L[0]-20,L[1]-235*z+40,"전진",74,GRN,(t-9.55)/.16);lab(d,R[0]+10,R[1]-215*z+30,"후진",74,ORG,(t-10.35)/.16);k=ss(t,10.95,11.15)
        if k>0: m=((L[0]+R[0])/2,(L[1]+R[1])/2+215*z);w=150*z*k;arrow(d,(m[0],m[1]),(m[0]-w,m[1]-w*.30),GOLD,10,1,30);arrow(d,(m[0],m[1]),(m[0]+w,m[1]+w*.30),GOLD,10,1,30);lab(d,m[0]-20,m[1]+95,"딱 한 칸",70,GOLD,(t-11.1)/.16)
        if t>9.55: note(d,"1950년대 미국 일부 차 · L은 천천히 힘 있게 가는 전진",ss(t,9.55,9.8))
    return draw(o,f)
def lever(t,u):
    n=min(34,int(u*24));e=u-1.06;dx,dy=jolt(e,12);o=plate(I["dash"],1.5,W/2+150,1150,bl=20)*.5;z=1.06+.04*u;o,q,J=over(o,"lever",n,z,560,900,dx,dy);k=q(J["k"])
    o=hand(o,"hand2",k,.90*z,math.radians(30+14*(n/34)),KN["hand2"])
    def f(d):
        if u<1.02: lab(d,770,690,"전진까지만…",56,GRN,(u-.45)/.14)
        else: lab(d,770,690,"후진!",86,ORG,e/.10)
    return draw(o,f)
KN={"hand1":(300,420),"hand2":(395,455),"pencil":(449,573)}
def hand(o,k,p,s,r,a,tint=None): m,A=I[k];return put(o,m,A,p[0],p[1],s,a[0],a[1],-r,tint)
def swap(t,u):
    K=[(0,0),(.70,.46),(1.42,.60),(2.30,1.42),(3.66,3.28)];a=next(x for x in zip(K,K[1:]) if u<=x[1][0] or x[1] is K[-1]);v=(u-a[0][0])/(a[1][0]-a[0][0]);at=a[0][1]+(a[1][1]-a[0][1])*v;n=min(79,int(at*24));o=plate(I["bench"],1.04+.03*u/3.6,W/2,H/2) if "bench" in I else I["lab"].copy();dx,dy=jolt(u-2.30,7);o,q,J=over(o*.82,"swap",n,.86,W/2,H/2,dx,dy+135,.62,20,(26,26));X=lambda c:q(J[c])
    def f(d):
        e=u-2.42
        if u<1.0: lab(d,X("R")[0]+125,X("R")[1],"후진",60,ORG,1-ss(u,.35,.5))
        if e>0:
            for c,s,cc,w in(("R","후진",ORG,0),("N","중립",GOLD,.14),("D","전진",GRN,.28)): lab(d,X(c)[0]+135,X(c)[1],s,80 if c=="N" else 64,cc,(e-w)/.14)
    return draw(o,f)
def power(t,u):
    n=min(117,int(u*24));o=I["lab"].copy();o,q,J=over(o,"power",n,1.10,420,1060,0,60,0);off=ss(t,32.43,32.73);E,Wl,G=q(J["e"]),q(J["w"]),q(J["g"]);sl=ss(t,31.55,31.85)
    def f(d):
        R=row(d,W/2,560,"PRNDL",{"N" if sl>.5 else "D":GOLD if sl>.5 else GRN},118,18);x=R["D"][0]+(R["N"][0]-R["D"][0])*sl+ (8*math.sin(u*60)*(0<sl<1));d.polygon([(x,640),(x-26,690),(x+26,690)],fill=(*GOLD,255),outline=(*INK,255))
        lab(d,max(150,E[0]),E[1]-70,"엔진",62,WHT,(u-.25)/.16);lab(d,min(930,Wl[0]),Wl[1]-60,"바퀴",62,WHT,(u-.40)/.16)
        if off>0: lab(d,G[0]+40,G[1]-90,"힘이 끊김",72,GOLD,(t-32.55)/.16)
        k=ss(t,33.5,33.8)
        if k>0:
            arrow(d,(900,1440),(560,1440),ORG,18,k,56);lab(d,730,1625,"뒤로 돌진",66,ORG,k)
            z=ss(t,34.35,34.5)
            if z>0:
                for a,b in(((590,1345),(870,1565)),((870,1345),(590,1565))): p=(a[0]+(b[0]-a[0])*z,a[1]+(b[1]-a[1])*z);d.line([a,p],fill=(*INK,255),width=38);d.line([a,p],fill=(255,70,60,255),width=24)
    return draw(o,f)
def spring(t,u):
    n=min(77,int(u*24));o=plate(I["cons"],1.35,W/2,1100,bl=22)*.6 if "cons" in I else I["dark"].copy();z=1.10+.03*u;o,q,J=over(o,"spring",n,z,520,1000,0,150,.3);k=q(J["k"])
    def f(d):
        for a in(.92,2.37):
            e=u-a
            if 0<e<.95: s=ss(e,0,.16);arrow(d,(k[0]+205,k[1]-190),(k[0]+205,k[1]-190+190*s),GOLD,18,1,54);lab(d,k[0]+255,k[1]-95,"제자리로",66,GOLD,e/.14,"lm")
            elif -.62<e<=0: lab(d,k[0]+255,k[1]-95,"밀면",66,WHT,(e+.62)/.14,"lm");arrow(d,(k[0]+205,k[1]),(k[0]+205,k[1]-190),WHT,14,ss(e,-.55,-.3),46)
    return draw(o,f)
def rule(t,u):
    o=plate(I["cons"],1.06+.05*u/4,W/2,960) if "cons" in I else I["dark"].copy();o=o*.62;on={}
    if t>36.6: on["N"]=GOLD
    if t>37.1: on["D"]=GRN
    if t>37.62: on["R"]=ORG
    if t>38.3: on={"N":GOLD}|{k:v for k,v in on.items() if k!="N"}
    def f(d):
        R=row(d,350,900,"PRND",on,176,26,True)
        for c,s,cc,a in(("N","중립",GOLD,36.6),("D","전진",GRN,37.1),("R","후진",ORG,37.62)): lab(d,R[c][0]+150,R[c][1],s,84 if c=="N" else 70,cc,(t-a)/.14,"lm")
        k=ss(t,37.95,38.15)
        if k>0: y=1440+40*(1-k);d.rounded_rectangle([90,y-105,990,y+125],22,fill=(244,240,228,int(245*k)),outline=(120,100,70,int(255*k)),width=4);d.text((W/2,y-52),"자동차 규칙 제13조",font=F(40),fill=(120,70,30,int(255*k)),anchor="mm");d.text((W/2,y+32),"중립위치는 전진위치와 후진위치 사이에 있을 것",font=F(44),fill=(30,30,34,int(255*k)),anchor="mm");z=ss(t,38.35,38.8);d.line([(140,y+78),(140+800*z,y+78)],fill=(220,60,40,int(255*k)),width=8) if z>0 else None
    return draw(o,f)
def blue(t,u):
    z=1.04+.10*ss(u,.0,2.6);cx,cy=(I["bpL"]["L"][0]+I["bpL"]["R"][0])/2,(I["bpL"]["L"][1]+I["bpL"]["R"][1])/2;k=ss(u,0,1.0);px,py=1200+(cx-60-1200)*k,1060+(cy+130-1060)*k;r=math.radians(-4);M=np.float32([[z*math.cos(r),-z*math.sin(r),0],[z*math.sin(r),z*math.cos(r),0]]);M[0,2]=W/2-M[0,0]*px-M[0,1]*py;M[1,2]=960-M[1,0]*px-M[1,1]*py;o=cv2.warpAffine(I["bp"],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);yy,xx=np.ogrid[0:H,0:W];o=o*(1.10-.45*np.clip(np.hypot((xx-430)/900,(yy-800)/1300),0,1)**2)[...,None];q=lambda p:(M[0,0]*p[0]+M[0,1]*p[1]+M[0,2],M[1,0]*p[0]+M[1,1]*p[1]+M[1,2])
    e=ss(u,1.20,2.05);P=[q((cx+215*math.cos(a)*(1+.03*math.sin(3*a)),cy+140*math.sin(a))) for a in np.linspace(-2.4,-2.4+6.7*e,max(2,int(70*e)))]
    def f(d):
        if e>0: d.line(P,fill=(*GOLD,255),width=15,joint="curve");[d.ellipse([x-7,y-7,x+7,y+7],fill=(*GOLD,255)) for x,y in(P[0],P[-1])]
    o=draw(o,f);tip=P[-1] if e>0 else (P[0][0]+260*(1-ss(u,.6,1.2)),P[0][1]+420*(1-ss(u,.6,1.2)))
    if e>=1: g=ss(u,2.15,2.6);tip=(tip[0]+160*g,tip[1]+260*g)
    if "pencil" in I: o=hand(o,"pencil",tip,1.25,math.radians(6*math.sin(u*9)*(0<e<1)),KN["pencil"])
    return o
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"road13.py")).read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),"road13.py")) else None
def raw(t):
    a,k=[c for c in CUTS if c[0]<=t+1e-6][-1];return globals()[k](t,t-a)
def ff(n):
    t=n/FPS;return np.asarray(S1.cap(raw(t),t,CAPS)).clip(0,255).astype("u1")
