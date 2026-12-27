"""농구 골대 편: 3D 조각과 AI 배경을 합친다(글자는 fin.py 가 넣음). python comp8.py 나올.png 장,장,..."""
import cv2,numpy as np,os,sys,math,json;from PIL import Image,ImageDraw,ImageFont
D_=os.path.dirname(os.path.abspath(__file__));H8=os.environ.get("H8","/tmp/claude-0/s/884718978746/scratchpad/h");PL=D_+"/../plates/";PT=D_+"/../parts/"
W,H,FPS=1080,1920,24;ss=lambda x,a=0.,b=1.:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))));cv2.setNumThreads(1)
SH=[("F1",0,74),("F2",74,137),("R3",137,251),("F4",251,339),("F5",339,510),("R6",510,598),("R7",598,763),("F8a",763,795),("F8b",795,912),("F9a",912,969),("R9",969,1077),("F10",1077,1196)]
rd=lambda n:cv2.imread(PL+n+".png").astype("f4")
def soft(b): l=b.max(2,keepdims=True)*1.35;return b*np.where(l>120,(120+75*(1-np.exp(-(l-120)/75)))/np.maximum(l,1),1)
_c={}
def bg(k):
    if k in _c: return _c[k]
    if k=="B": b=rd("bgB");b=cv2.resize(b,(1240,int(1240*b.shape[0]/b.shape[1])),interpolation=2);b=soft(cv2.GaussianBlur(b,(0,0),7))*1.35
    elif k=="R":      # 다른 경기장처럼 보이게: 뒤집고 따뜻한 색
        b=bg("B")[:,::-1]*np.array([.80,.92,1.16],"f4")
    elif k=="M": b=rd("bgB");b=cv2.resize(b[120:1150],(1080,1448),interpolation=2);b=cv2.copyMakeBorder(b,0,472,0,0,cv2.BORDER_REFLECT);b=soft(cv2.GaussianBlur(b,(0,0),26))*1.15+np.array([20,14,8.])
    elif k=="A":      # 바닥 높이에서 본 관중석. 그림에 있던 골대는 옆을 덮어 지운다
        b=rd("arena");w=b.shape[1];a0,a1=int(w*.26),int(w*.74);h1=int(b.shape[0]*.165);p=b[:h1].copy();m=(a0+a1)//2;p[:,a0:m]=p[:,a0-(m-a0):a0][:,::-1] if a0>=m-a0 else cv2.resize(p[:,:a0],(m-a0,h1))[:,::-1];p[:,m:a1]=cv2.resize(p[:,a1:],(a1-m,h1))[:,::-1];b[:h1]=p
        q=int(b.shape[0]*.385);b=cv2.GaussianBlur(cv2.resize(b[:q],(1500,int(1500*q/w)),interpolation=2),(0,0),9)*1.25
    elif k=="G": b=cv2.GaussianBlur(cv2.resize(rd("game3"),(1280,2304),interpolation=2),(0,0),3.4)*1.06
    elif k=="S": b=cv2.GaussianBlur(cv2.resize(rd("soil"),(1300,int(1300*1344/768)),interpolation=2),(0,0),12)
    elif k=="V": b=np.fromfunction(lambda y,x:1-.30*(((x-W/2)/(W*.75))**2+((y-H*.45)/(H*.72))**2),(H,W)).clip(.3,1)[...,None].astype("f4")
    _c[k]=b.astype("f4");return _c[k]
def place(b,z,cx,cy,ax,ay,dx=0,dy=0): return cv2.warpAffine(b,np.float32([[z,0,cx-z*ax+dx],[0,z,cy-z*ay+dy]]),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT)
_v={}
def cut_(k,i):     # 나눠 구운 조각 이름과 그 안의 장
    if k=="F5" and i>=139: return "F5u",i-139
    if k=="R7" and i>=157: return "R7u",i-157
    if k=="R6": return ("R6a","R6b","R6c")[min(2,i//30)],i-30*min(2,i//30)
    return k,i
def layer(k,i):       # (색*투명도, 투명도)
    k,i=cut_(k,i)
    if k in("R3","F1"):
        c=cv2.imread(f"{H8}/{k}/{i:04d}.png",-1).astype("f4");a=c[...,3:]/255;c=np.dstack([c[...,:3]*a,a*255])
    else:
        if _v.get(k,(0,-9))[1]!=i-1:
            A,B=cv2.VideoCapture(PT+k+"_c.mp4"),cv2.VideoCapture(PT+k+"_m.mp4")
            for _ in range(i): A.grab();B.grab()
        else: A,B=_v[k][0]
        x,p=A.read();y,q=B.read();assert x and y,(k,i);_v[k]=((A,B),i);c=np.dstack([p,q[...,0]]).astype("f4")
    c=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255);return c[...,:3],c[...,3:]/255
over=lambda b,f:b*(1-f[1])+f[0]
def J(k,i):
    k,i=cut_(k,i)
    if k=="R3": return json.load(open(f"{H8}/{k}/{i:04d}.json"))
    if k not in _c: _c[k]=json.load(open(PT+k+".json"))
    return _c[k][i]
FT=lambda z:ImageFont.truetype(D_+"/NanumSquareB.ttf",z)
def label(o,s,p,q,a,col=(255,214,64)):    # 이름표: p 를 가리키고 q 에 글
    if a<=.01: return o
    S=2;im=Image.new("RGBA",(W*S,H*S));d=ImageDraw.Draw(im);f=FT(58*S);w=d.textlength(s,f);x,y=q[0]*S,q[1]*S;d.line([(p[0]*S,p[1]*S),(x,y)],fill=(255,255,255,255),width=5*S);d.ellipse([p[0]*S-10*S,p[1]*S-10*S,p[0]*S+10*S,p[1]*S+10*S],fill=(*col,255),outline=(255,255,255,255),width=3*S)
    d.rounded_rectangle([x-w/2-24*S,y-45*S,x+w/2+24*S,y+45*S],20*S,fill=(16,20,30,235),outline=(*col,255),width=4*S);d.text((x,y),s,font=f,fill=(255,255,255,255),anchor="mm");e=np.asarray(im.resize((W,H),Image.LANCZOS)).astype("f4");k=e[...,3:]/255*a;return o*(1-k)+e[...,2::-1]*k
def stamp(o,s,x,y,t,rot):
    if t<0: return o
    z=1+1.3*(1-ss(t,0,.10));al=ss(t,0,.05);f=FT(150);im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im);w=d.textlength(s,f);d.rounded_rectangle([W/2-w/2-46,H/2-112,W/2+w/2+46,H/2+112],26,fill=(150,14,12,215),outline=(255,240,235,255),width=11);d.text((W/2,H/2-4),s,font=f,fill=(255,244,240,255),anchor="mm")
    e=np.asarray(im).astype("f4");e[...,:3]*=e[...,3:]/255;e=cv2.warpAffine(e,np.vstack([cv2.getRotationMatrix2D((W/2,H/2),rot,z)])+np.float32([[0,0,x-W/2],[0,0,y-H/2]]),(W,H),flags=1);k=e[...,3:]/255*al;return o*(1-k)+e[...,2::-1]*al
_f=[]
def fans(o,t):        # 앞줄 관중: 목을 빼고 기웃거린다
    if not _f:
        m=cv2.imread(PL+"fans_cut.png",-1).astype("f4");n=json.load(open(PL+"fans.json"));[_f.append(np.dstack([m[:,a:b,:3]*m[:,a:b,3:]/255,m[:,a:b,3:]])) for a,b in n]
    k=ss(t,1.8,4.4);z0=1.0-.10*k
    for i,(x,y,s) in enumerate(((215,1640,1.36),(870,1660,1.36),(545,1800,1.56))):
        c=_f[i%len(_f)];h,w=c.shape[:2];s=s*z0*560/h;a=ss(t,2.0+.15*i,2.6+.15*i)*(1-ss(t,6.15,6.6));q=math.sin((t-2)*2.5+i*2.1);r=a*7*q;M=cv2.getRotationMatrix2D((w/2,h),r,s);M[0,2]+=x+a*46*q-w/2;M[1,2]+=y+75*k+a*-34*max(0,math.sin((t-2.3)*2.3+i*1.4))+6*math.sin(t*2.6+i)+s*h*.5-h
        e=cv2.warpAffine(c,M,(W,H),flags=1);e=cv2.GaussianBlur(e,(0,0),2.2);l=e[...,3:]/255;o=o*(1-l)+e[...,:3]*np.array([.46,.40,.38],"f4")
    return o
rngN=lambda n:np.random.default_rng(1000+n).normal(0,2.2,(H,W,1)).astype("f4")
def grade(o,warm=0):
    hi=np.clip(o-185,0,None);s=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA);o=o+cv2.resize(cv2.GaussianBlur(s,(0,0),5.5),(W,H))*.75+cv2.GaussianBlur(hi,(0,0),5)*.25;o=o*bg("V");return (o-88)*1.16+103
def shake(q,g=1.): k=math.exp(-max(0,q)*7)*(q>0)*g;return 14*k*math.sin(q*70),16*k*math.cos(q*83)
def frame(n):
    k,a,b=next(s for s in SH if s[1]<=n<s[2]);i=n-a;t=i/FPS;add=0
    if k in("F1","F2","F10","F8a","F4"):
        q=t-.5 if k in("F1","F2") else (t-.42)*1.;g=1. if k in("F1","F2") else (.45 if k=="F8a" else .18 if k=="F10" else 0);dx,dy=shake(q,g);z=1+.035*t;f=layer(k,i)
        if k=="F2": f=(f[0][:,::-1],f[1][:,::-1]);z=1.25+.05*t
        if k=="F10": z=1+.10*ss(t,.2,2.8)
        if k=="F4": z=1.18+.03*t
        B=bg("R" if k=="F2" else "B");o=over(place(B,z,W/2,H/2,620,B.shape[0]*.47,dx,dy),f)
        if k=="F8a": dy=shake(t-.75,.5)[1];o=place(o,1.02,W/2,H/2,W/2,H/2,0,dy)
        if k in("F1","F2") and 0<q<.16: add=.30*(1-q/.16)
        o=grade(o)
        if k=="F4": o=stamp(o,"벌금",350,1130,t-1.17,7);o=stamp(o,"출전 정지",650,1420,t-1.71,-6);s=max(shake(t-1.27,1.)[1],shake(t-1.81,1.)[1],key=abs);o=place(o,1.0,W/2,H/2,W/2,H/2,0,s*.8)
    elif k in("R3","R7","R9","R6"):
        t_=t;t=t-88/FPS if k=="R6" else t
        B=bg("M");o=grade(over(place(B,1.06+.02*t,W/2,H/2,W/2,960,-14*t),layer(k,i)));j=J(k,i)
        if k=="R3": o=label(o,"림",j["rim"],(220,690),ss(t,.0,.12)*(1-ss(t,2.05,2.25)));o=label(o,"유리",j["glass"],(700,600),ss(t,.45,.6)*(1-ss(t,2.75,2.95)))
        if k=="R7": o=label(o,"스프링",j["spring"],(720,1330),ss(t,4.55,4.7),(255,190,60))
        if k=="R9": o=label(o,"뒤쪽 쇠",(min(985,j["steel"][0]),j["bolt"][1]+45),(850,1290),ss(t,2.0,2.15),(120,170,255));o=label(o,"유리",j["glass"],(620,610),ss(t,.95,1.1)*(1-ss(t,1.9,2.05)))
    elif k in("F8b","F9a"):
        j=J(k,i);hy=j["hz"][1];B=bg("A");o=place(B,1.0,j["hz"][0]*.35+W/2*.65,hy+14,B.shape[1]/2,B.shape[0]);yy=np.arange(H,dtype="f4")[:,None,None];c,m=layer(k,i);c=deglare(c) if k=="F8b" else c;fg=ss_arr((yy-hy)/26);m2=m.copy();o=over(o,(c,m2))
        h=np.exp(-((yy-hy)/60)**2)*.28;o=o*(1-h)+np.array([70,58,52.])*h;o=over(o,(c,m2*(np.abs(yy-hy)>0)*0)) if 0 else o;o=grade(o)
    elif k=="F5":
        B=bg("G");dy=shake(t-1.42,.9)[1];u=ss(t,1.8,4.4);o=place(B,.94-.03*u+.004*t,W/2+16*math.sin(t*1.3),975+10*abs(math.sin(t*4.2)),640,1040,0,dy);Y=np.arange(H,dtype="f4")[:,None,None];o=o*(1-.52*ss_arr((560-Y)/90));o=over(o,layer(k,i));o=o*(1-.30*np.exp(-((Y-350)/95)**4));o=fans(o,t);o=grade(o)
    elif k=="farm":
        if "fm" not in _c: _c["fm"]=cv2.imread(PL+"farm3.jpg").astype("f4")
        B=_c["fm"];z=.87+.10*ss(t,-.6,3.3);o=place(B,z,W/2,540,648,868,-3+3*t);r=np.random.default_rng(6)
        l=np.zeros((H//2,W//2),"f4")
        for _ in range(60):
            x0,y0,v,s,w=r.uniform(0,1),r.uniform(.25,1),r.uniform(.04,.13),r.uniform(1.2,3.4),r.uniform(0,6);x=((x0+v*t)%1)*W/2;y=(y0-.03*t+.012*math.sin(t*2+w))*H/2;cv2.circle(l,(int(x*8),int(y*8)),int(s*8),float(r.uniform(.25,.8)),-1,cv2.LINE_AA,3)
        l=cv2.resize(cv2.GaussianBlur(l,(0,0),1.6),(W,H))[...,None];o=o+l*np.array([70,130,175.]);o=grade(o)
    elif k=="F6b": o=grade(over(place(bg("S"),1.05+.05*t,W/2,700,650,bg("S").shape[0]*.20),layer(k,i)))
    if add: o=o+(255-o)*add
    if a and i<2: o=o+(255-o)*(.10 if i==0 else .04)
    return (o+rngN(n)).clip(0,255).astype("u1")
def deglare(c):      # 바닥에 하얗게 탄 조명 반사를 옆 마룻바닥으로 덮음
    q=c.astype("f4").copy();y0=1600;d=345;r=q[y0:,:735].copy();src=q[y0:,d:d+735];l=cv2.erode(cv2.GaussianBlur(r.min(2),(0,0),5),np.ones((37,37)))
    u=ss_arr((l-195)/35);u[:,:120]=0;u[:,660:]=0
    if u.max()<=.02: return c
    u=cv2.GaussianBlur(cv2.dilate(u,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(151,151))),(0,0),16)[...,None];q[y0:,:735]=r*(1-u)+np.minimum(255,src*1.03+np.array([34,30,18.])*u)*u;return q
def ss_arr(x): q=np.clip(x,0,1);return q*q*(3-2*q)
if __name__=="__main__":
    r=[cv2.resize(frame(int(x)),(360,640),interpolation=3) for x in sys.argv[2].split(",")];cv2.imwrite(sys.argv[1],np.hstack(r))
