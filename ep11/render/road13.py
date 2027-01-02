# film13.py 가 불러 쓰는 찻길 장면들(위에서 본 차, 수동차, 진흙, 따라오는 차, 바퀴)
def cen(k):
    a=I[k][1];x=np.nonzero(a.max(0)>.5)[0];y=np.nonzero(a.max(1)>.5)[0];return x[0],x[-1],y[0],y[-1]
SPK=[(S1.rng.uniform(-1,1),S1.rng.uniform(.3,1.),S1.rng.uniform(.4,1.),S1.rng.uniform(0,1),i) for i in range(140)]
def shadow(o,x,y,rx,ry,k=.6,b=14): s=np.zeros((H,W),"f4");cv2.ellipse(s,(int(x),int(y)),(int(max(1,rx)),int(max(1,ry))),0,0,360,1,-1);return o*(1-k*cv2.GaussianBlur(s,(0,0),b))[...,None]
def top(t,u):
    """위에서 본 차. 앞(위쪽)으로 가려 했는데 아래로 쏜살같이"""
    x0,x1,y0,y1=cen("topcar");s=430/(x1-x0);g=max(0,u-.42);y=760+620*min(1.25,g*1.15)**1.9;dx,dy=(6*math.sin(u*80),4*math.sin(u*97)) if g>0 else (0,0);o=plate(I["toplot"],1.06+.02*u,W/2,960,dx*.5,dy*.5)
    L=(y1-y0)*s
    if g>0:   # 바퀴 자국
        m=np.zeros((H,W),"f4")
        for e in(-1,1): cv2.rectangle(m,(int(W/2+e*150-20),int(760-.30*L)),(int(W/2+e*150+20),int(y-.30*L)),1,-1)
        o=o*(1-.62*cv2.GaussianBlur(m,(0,0),4)[...,None]*(.7+.3*NZ[1][...,None]))
    o=shadow(o,W/2+26,y+20,215,L*.49,.55,22);m,a=I["topcar"];o=put(o,m,a,W/2+dx,y+dy,s,(x0+x1)/2,(y0+y1)/2,.012*math.sin(u*50)*(g>0))
    if g>0: P=[(W/2+e*(160+60*k),760-.20*L+q*260*min(1,g)+(i%5)*18,60+120*min(1,g*1.5)*a_,.42*min(1,g*8)*(1-ss(g,.7,1.6)),i) for e,a_,k,q,i in [(1 if i%2 else -1,a_,k,q,i) for _,a_,k,q,i in SPK[:18]]];o=smoke(o,P,(205,208,210))
    def f(d):
        k=ss(u,.02,.25);arrow(d,(165,1000),(165,560),GRN,20,k,60);lab(d,165,1070,"가려던 쪽",52,GRN,(u-.1)/.14)
        if g>0: arrow(d,(925,720),(925,1260),ORG,26,ss(g,0,.25),76);lab(d,905,655,"실제로",60,ORG,g/.14)
    return draw(o,f)
WS=None
def manual(t,u):
    """수동차 운전석. 손이 레버를 아래로 당기고, 그제야 앞길이 흐른다"""
    v=ss(t,18.95,19.5);d_=max(0,t-18.95);o=road(I["cab"],u,d_,v);pl=ss(t,18.05,18.62);pv=CAB["pv"];r=math.radians(CAB["a0"]+(CAB["a1"]-CAB["a0"])*pl);L=CAB["len"];k=(pv[0]+L*math.cos(r),pv[1]+L*math.sin(r));sx,sy=(2.2*math.sin(u*70)*(1+v),2.*math.sin(u*91)*(1+v));o=shift(o,sx,sy,1.015)
    o=draw(o,lambda d:[d.line([pv,k],fill=c,width=w) for w,c in((34,(18,20,22,255)),(26,(150,154,160,255)),(9,(236,238,240,255)))]+[d.ellipse([k[0]-44,k[1]-44,k[0]+44,k[1]+44],fill=(16,16,18,255))]);c=1-ss(u,.25,.85);o=hand(o,"hand2",(k[0]+520*c,k[1]+420*c),CAB["hs"],math.radians(CAB["hr"]+14*pl),KN["hand2"])
    def f(d):
        if 17.9<t<19.6: e=ss(t,18.0,18.55);arrow(d,(k[0]-170,pv[1]-170),(k[0]-170,pv[1]-170+330),GOLD,20,e,60);lab(d,k[0]-175,pv[1]-235,"1단 = 아래",62,GOLD,(t-17.95)/.14)
        if t>19.3: lab(d,W/2,620,"출발!",92,GRN,(t-19.3)/.14)
    return draw(o,f)
def mudx(u): return 0 if u<.2 else (30+70*ss(u,.3,2.2))*math.sin((u-.2)*6.1) if u<2.85 else (30+70)*math.sin(2.65*6.1)-1500*max(0,u-2.85)**2*1.5
def mud(t,u):
    """진흙에 빠진 차가 앞뒤로 흔들흔들하다 빠져나옴. 왼쪽이 앞"""
    X=mudx(u);V=(mudx(u+.02)-mudx(u-.02))/.04;out=ss(u,2.85,3.2);z=1.10;o=plate(I["mud"],z+.02*u,W/2,MUD["y"]);x0,x1,y0,y1=cen("side");s=MUD["w"]/(x1-x0);cx=W/2+20+X;dip=MUD["dip"]*(1-out*.75);yb=MUD["y"]+dip+5*math.sin(u*40);til=-.030*math.sin((u-.2)*6.1+.9)*(1-out)*(u>.2);o=shadow(o,cx,MUD["y"]+6,MUD["w"]*.47,26,.7,16)
    m,a=I["side"];lay=np.zeros((H,W,3),"f4");A=np.zeros((H,W),"f4");bg=o.copy();o=put(o,m,a,cx,yb,s,(x0+x1)/2,y1,til)
    for wx,wy,wr in MUD["wh"]:     # 바퀴 돌리기
        ca,sa=math.cos(-til),math.sin(-til);px,py=(wx-(x0+x1)/2)*s,(wy-y1)*s;qx,qy=cx+px*math.cos(til)+py*math.sin(til),yb-px*math.sin(til)+py*math.cos(til);sp=(X*1.0/(wr*s))+ (-1 if V<0 else 1)*0;M=cv2.getRotationMatrix2D((wx,wy),0,1);ang=(u*13*(-1 if V<0 else 1))
        R=np.float32([[s*math.cos(ang),-s*math.sin(ang),0],[s*math.sin(ang),s*math.cos(ang),0]]);R[0,2]=qx-R[0,0]*wx-R[0,1]*wy;R[1,2]=qy-R[1,0]*wx-R[1,1]*wy;wi=cv2.warpAffine(m,R,(W,H),flags=cv2.INTER_LINEAR);k=np.zeros((H,W),"f4");cv2.circle(k,(int(qx),int(qy)),int(wr*s*.93),1,-1);k=cv2.GaussianBlur(k,(0,0),1.5)[...,None]*a_top(qy,wr*s,yb);o=o*(1-k)+wi*k
    # 바퀴 아래를 진흙이 덮음
    yy=np.mgrid[0:H,0:W][0].astype("f4");ed=MUD["y"]-8+10*(NZ[2]-.5)*6+4*np.sin(np.mgrid[0:H,0:W][1]/37.+u*5);k=np.clip((yy-ed)/10,0,1)[...,None];mu=bg*.80+np.array((22,34,48),"f4")*.2;o=o*(1-k*(1-.9*0))+mu*k
    def f(d):
        if abs(V)>60 or out>0:
            di=1 if V<0 else -1     # 흙탕물은 가는 쪽 반대로
            for wx,wy,wr in MUD["wh"]:
                qx=cx+(wx-(x0+x1)/2)*s
                for a_,b_,c_,ph,i in SPK[:70]:
                    q=(u*2.6+ph)%1.;e=min(1,abs(V)/380);px=qx+di*(40+q*(260+240*b_)*e)+a_*30;py=MUD["y"]-20-(q*(430*c_)-q*q*560*c_)*e*1.15+a_*14;r=(3+10*b_*(1-q*.6))*(.6+.6*e);cc=[(70,50,34),(92,68,46),(52,37,26)][i%3];d.ellipse([px-r,py-r*.8,px+r,py+r*.8],fill=(*cc,int(235*(1-q**3))))
        on="L" if V<0 else "R";R=row(d,W/2,640,"PNDLR",{on:GRN if on=="L" else ORG} if u>.2 else {},104,16);c=GRN if on=="L" else ORG
        if u>.2: (arrow(d,(W/2+150,770),(W/2-150,770),c,18,1,56) if on=="L" else arrow(d,(W/2-150,770),(W/2+150,770),c,18,1,56));d.text((R[on][0],545),"앞으로" if on=="L" else "뒤로",font=F(54),fill=(*c,255),stroke_width=5,stroke_fill=(*INK,255),anchor="mm")
    return draw(o,f)
def a_top(qy,r,yb): return 1.
CAB={"pv":(640,1180),"len":330,"a0":-22,"a1":24,"hs":1.,"hr":0,"win":None,"vp":(540,800)};MUD={"y":1420,"w":960,"dip":46,"wh":[]}
def road(b,u,d,v):
    o=plate(b,1.04+.015*u,W/2,960)
    if v<=0 or CAB["win"] is None: return o
    k=(d*1.25*v)%1;A,B=[plate(b,1.04+.015*u+.0,W/2,960)]*2;vx,vy=CAB["vp"];Z=lambda z:cv2.warpAffine(o,np.float32([[z,0,vx*(1-z)],[0,z,vy*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);a=Z(1+.55*k);c=Z(1+.55*((k+.5)%1));w=abs(2*k-1);r=a*(1-w)+c*w
    if "wm" not in CAB: m=np.zeros((H,W),"f4");cv2.fillPoly(m,[np.int32(CAB["win"])],1);CAB["wm"]=cv2.GaussianBlur(m,(0,0),3)[...,None]
    return o*(1-CAB["wm"]*min(1,v*3))+r*CAB["wm"]*min(1,v*3)
DIS={"q":(200,760,880,1120)}
def again(t,u):
    """차 안 계기판: 사람은 P인 줄, 차는 아직 D"""
    o=plate(I["clus"],1.10+.07*u/1.75,W/2,DIS["c"][1] if "c" in DIS else 960);z=(1.10+.07*u/1.75)/1.10;X,Y=DIS.get("c",(540,960));bl=(u*3.2)%1<.62 or u>1.1
    def f(d):
        R=row(d,X,Y,"PRND",{"D":ORG} if bl else {},int(DIS.get("s",120)*z),int(18*z));x,y=R["P"];k=ss(u,.02,.2);lab(d,x+10,y-170,"넣은 줄 안 곳",54,WHT,u/.14);arrow(d,(x,y-130),(x,y-80),WHT,10,k,30)
        if u>.55: x,y=R["D"];lab(d,x-30,y+185,"아직 전진!",84,ORG,(u-.55)/.14);arrow(d,(x,y+130),(x,y+80),ORG,12,1,34)
    return draw(o,f)
def creep(t,u):
    """장 본 봉투를 안고 걸어오는 사람. 뒤에서 빈 차가 슬금슬금"""
    b=I["drive"];o=plate(b,1.05+.015*u,W/2,DR["h"]);hy=DR["h"];x0,x1,y0,y1=cen("suv");Z=15-2.0*min(u,1.45)*0-(max(0,u-.95)**1.5)*3.1;Z=max(4.9,Z);F_2=1500;w=1.9*F_2/Z;yg=hy+1.35*F_2/Z;xc=W/2+150*(Z/15)+40;o=shadow(o,xc,yg-3,w*.5,w*.07,.7,max(2,w*.02));m,a=I["suv"];o=put(o,m,a,xc,yg+1.5*math.sin(u*9),w/(x1-x0),(x0+x1)/2,y1)
    x0,x1,y0,y1=cen("walk");Zp=4.6-.34*u;h=1.76*F_2/Zp;yf=hy+1.35*F_2/Zp;ph=u*2*math.pi*1.75/2;bob=abs(math.sin(ph))*13;sw=12*math.sin(ph);xp=W/2-150+sw;o=shadow(o,xp+10,yf-6,h*.15,h*.022,.65,12);m,a=I["walk"];o=put(o,m,a,xp,yf-bob,h/(y1-y0),(x0+x1)/2,y1,.020*math.sin(ph))
    def f(d):
        k=ss(u,1.5,1.7)
        if k>0: lab(d,min(900,xc+w*.25),yg-w*.95,"빈 차",66,ORG,k)
    return draw(o,f)
DR={"h":900}
def rollx(t): return 1500-1060*(1-(1-ss(t,48.12,49.98)*.42)) if t<49.98 else None
def wheel_(t,u,X,bad):
    dx,dy=bad;o=plate(I["low"],1.06,W/2,LOW["y"],dx,dy);yg=LOW["y"];r=LOW["r"];x0,x1,y0,y1=cen("shoe");h=LOW["sh"];m,a=I["shoe"];o=shadow(o,LOW["sx"],yg-4,(x1-x0)*h/(y1-y0)*.5,20,.7,12);o=put(o,m,a,LOW["sx"]+dx,yg+dy,h/(y1-y0),(x0+x1)/2,y1)
    x0,x1,y0,y1=cen("tire");cx,cy=(x0+x1)/2,(y0+y1)/2;s=2*r/(y1-y0);o=shadow(o,X,yg-2,r*.62,24,.85,14);m,a=I["tire"];return put(o,m,a,X+dx,yg-r+dy,s,cx,cy,-(X-1500)/r)
LOW={"y":1500,"r":430,"sh":760,"sx":250}
def roll(t,u): X=1560-430*(u/1.86)**1.15;return wheel_(t,u,X,(0,0))
def stop(t,u):
    v=1-math.exp(-7*u);X=1130-250*v+16*math.exp(-5*max(0,u-.35))*math.sin(26*max(0,u-.35))*(u>.35);o=wheel_(t,u,X,jolt(u-.33,7))
    def f(d):
        e=u-.42;k=ss(e,0,.16)
        if e>0: z=150*(.7+.3*k+.12*math.sin(min(1,e/.2)*math.pi));x,y=780,640;d.rounded_rectangle([x-z*.72,y-z*.72,x+z*.72,y+z*.72],34,fill=(*GOLD,255),outline=(255,255,255,255),width=7);d.text((x,y),"P",font=F(int(z)),fill=(*INK,255),anchor="mm");lab(d,x,y+175,"저절로 주차",64,GOLD,(e-.1)/.14)
    return draw(o,f)
def auto(t,u):
    """문이 열리자 글자가 저절로 P로"""
    z=1.06+.05*u;o=plate(I["door"],z,W/2,960)*.72;fl=ss(t,50.95,51.15)
    def f(d):
        on={"P":GOLD} if fl>.5 else {"D":ORG};d.rounded_rectangle([190,1010,890,1330],44,fill=(12,16,22,232),outline=(150,165,185,255),width=5);R=row(d,W/2,1215,"PRND",on,130,20)
        d.text((W/2,1085),"문 열림" if fl<.5 else "자동 주차",font=F(52),fill=(*(ORG if fl<.5 else GOLD),255),anchor="mm");x=R["D"][0]+(R["P"][0]-R["D"][0])*ss(t,50.35,51.05);d.polygon([(x,1292),(x-18,1322),(x+18,1322)],fill=(*GOLD,255))
    return draw(o,f)
