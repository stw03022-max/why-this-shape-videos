"""젓가락 편 마무리. ep3_finish 의 도구를 그대로 쓴다.
python ep7_finish.py sound 목소리폴더 나올.wav | caps 나올.json | unpack 조각폴더 그림폴더 | film 그림폴더 - 소리.wav 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4(움직이는 콘티)"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import ep7_film as E,ep3_finish as F;A=E.A;FPS=24;DUR=E.NF/FPS
CAP=json.load(open(H_+'/ep7_caps.json'))
PUN=[(0,1.40),(1,.84),(2,2.40),(3,3.18),(4,2.28),(5,1.24),(6,1.04),(7,2.0),(8,2.65),(9,2.55),(10,2.54),(11,4.6),(12,2.62)]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(A(i,E.D[i])+.35,(E.T0[i+1]-.04) if i<12 else DUR-.12)
        for k,(x,t) in enumerate(q): C.append(dict(t=[round(max(0,A(i,t)-.03) if (i or k) else 0,3),round(A(i,q[k+1][1])-.03 if k<len(q)-1 else e,3)],pos="top",ko=x,en="-"))
    ln=lambda c:len(c["ko"].replace("*",""));RT=8.95
    for _ in range(6):   # 읽기 빠른 토막은 다음 토막을 조금(0.15초까지) 늦춰 숨을 준다
        for p,q in zip(C,C[1:]):
            need=ln(p)/RT-(p["t"][1]-p["t"][0]);room=(q["t"][1]-q["t"][0])-ln(q)/RT
            if need>0 and room>0 and q["t"][0]-p["t"][1]<.05: m=round(min(need+.005,room,.18-q.get("late",0)),3);p["t"][1]=round(p["t"][1]+m,3);q["t"][0]=round(q["t"][0]+m,3);q["late"]=q.get("late",0)+m
            elif need>0 and q["t"][0]-p["t"][1]>=.05: p["t"][1]=round(min(p["t"][1]+need+.005,q["t"][0]-.02),3)
    s=lambda a,b,x,y=402:C.append(dict(t=[round(a,2),round(b,2)],pos="mid",y=y,ko=x,en="-",small=True))
    s(A(1,1.75),A(1,3.3),"업계가 말하는 가장 유력한 설명",720);s(A(7,2.75),A(7,5.3),"업계가 말하는 가장 유력한 설명");s(A(3,.3),A(3,4.0),"1960년대 식당");s(A(10,1.25),A(10,4.4),"공주 무령왕릉에서 나온 청동 젓가락");s(A(11,.1),A(11,3.8),"굵기는 알아보기 쉽게 키운 그림")
    return C
def sound(vd,out):
    import soundfile as sf,mix;from scipy.signal import butter,sosfilt,resample_poly
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n);TT=[]
    N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
    for i in range(13):
        w,sr=sf.read(f"{vd}/v{i}.wav");w=w if w.ndim==1 else w.mean(1);assert abs(len(w)/sr-E.D[i])<.02,i
        if sr!=SR: w=resample_poly(w,SR,sr)
        j=int(E.T0[i]*SR);v[j:j+len(w)]+=w[:n-j];TT.append((E.T0[i],E.T0[i]+len(w)/SR))
    v*=.9/np.abs(v).max()
    def put(a,at,g=1.,pan=0.):
        j=int(at*SR)
        if j<0: a=a[-j:];j=0
        m=min(len(a),n-j)
        if m>0: x[j:j+m,0]+=a[:m]*g*(1-pan*.5);x[j:j+m,1]+=a[:m]*g*(1+pan*.5)
    T_=lambda d:np.arange(int(d*SR))/SR
    def boom(at,g=.5,f=44,d=.9): q=T_(d);put(np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f+70*np.exp(-q*22))/SR)*np.exp(-q*4.2/d))+.30*N(bp(nz(len(q)),90,900))*np.exp(-q*24),at,g)
    def tick(at,g=.10,f=900,pan=0): q=T_(.05);put(np.sin(2*np.pi*f*q)*np.exp(-q*110)+.5*N(bp(nz(len(q)),700,2600))*np.exp(-q*140),at,g,pan)
    def bell(at,g=.1,f=523,d=1.6): q=T_(d);put(sum(np.sin(2*np.pi*f*h*q)*a*np.exp(-q*k) for h,a,k in((1,1,3),(2.01,.35,5),(3.02,.12,8)))*np.minimum(1,q*200),at,g)
    def swell(a,b,lo,hi,g,up=1.6,pan=None): m=int((b-a)*SR);q=np.linspace(0,1,m);[put(N(bp(nz(m),lo,hi))*q**up*np.minimum(1,(1-q)*30),a,g,p) for p in((-.6,.6) if pan is None else (pan,))]
    def wind(a,b,lo,hi,g,T=0,ph=0.):   # 그네처럼 오가는 바람: 흔들리는 박자에 맞춰 커졌다 작아지고 좌우로 옮겨 간다
        m=int((b-a)*SR);q=np.arange(m)/SR;e=np.minimum(1,np.minimum(q/.25,(q[-1]-q)/.25));w=N(bp(nz(m),lo,hi))*e;s=np.sin(2*np.pi*q/T+ph) if T else 0*q;k=.35+.65*np.abs(np.cos(2*np.pi*q/T+ph)) if T else .8;j=int(a*SR);l=min(m,n-j);x[j:j+l,0]+=(w*k*g*(1-.6*s))[:l];x[j:j+l,1]+=(w*k*g*(1+.6*s))[:l]
    def puff(at,g=.5,lo=120,hi=1400,k=9,d=.7,pan=0.): q=T_(d);put(N(bp(nz(len(q)),lo,hi))*np.exp(-q*k)*np.minimum(1,q*150),at,g,pan)
    def creak(at,g=.10,f=140,d=.32): q=T_(d);p=np.cumsum(f*(1+.5*q/d)+18*np.sin(q*70))/SR;put(np.tanh(3*np.sign(np.sin(2*np.pi*p))*np.abs(np.sin(2*np.pi*p))**6)*np.hanning(len(q)),at,g)
    def flap(a,b,g=.2,r=11):
        c=a
        while c<b: puff(c,g*rg.uniform(.5,1),160,1100,38,.12,rg.uniform(-.6,.6));c+=1/r*rg.uniform(.7,1.4)
    cut=[c/FPS for c in E.CUT[:-1]];S={p[1]:(cut[i],(cut+[DUR])[i+1]) for i,p in enumerate(E.PL)}
    for i,c in enumerate(cut):
        if i and E.PL[i][1] not in("망치","안됨2","꽝2","잘림"): swell(c-.22,c+.03,250,1500,.09);boom(c,.34)
    def eng(a,b,f0,f1,g=.12):     # 달리는 차: 낮은 엔진 + 바퀴 소리
        m=int((b-a)*SR);q=np.linspace(0,1,m);p=np.cumsum(f0+(f1-f0)*q)/SR;w=sum(np.sin(2*np.pi*p*h)*z for h,z in((1,1),(2,.5),(3,.25),(.5,.6)));e=np.minimum(1,np.minimum(q*12,(1-q)*25));put(w*.35*e+N(bp(nz(m),90,650))*.8*e,a,g)
    def ring(at,g=.10,f=410,d=1.1): q=T_(d);put(sum(np.sin(2*np.pi*f*h*q+k)*z*np.exp(-q*(4+3*k)) for k,(h,z) in enumerate(((1,1),(2.76,.6),(5.40,.35),(8.93,.18))))*np.minimum(1,q*400),at,g)   # 철판이 울리는 소리
    def crash(at,g=1.): boom(at,.95*g,46,1.);puff(at,.62*g,300,3400,11,.55);ring(at+.01,.13*g,330,1.2);creak(at+.05,.15*g,190,.5);[tick(at+.18+rg.uniform(0,.5),.09*g,rg.uniform(700,1900),rg.uniform(-.7,.7)) for _ in range(14)]
    def scrape(a,b,g=.2): m=int((b-a)*SR);q=np.linspace(0,1,m);put((N(bp(nz(m),700,3000))+.6*N(bp(nz(m),200,600)))*(.75+.25*np.sin(q*(b-a)*95))*np.minimum(1,q*14)*np.minimum(1,(1-q)*6),a,g)
    def peel(a,b,g=.2): scrape(a,b,g);m=int((b-a)*SR);q=T_(b-a)[:m];put(np.tanh(2*np.sin(2*np.pi*np.cumsum(95+22*np.sin(q*9))/SR))*np.minimum(1,q*8)*np.minimum(1,(b-a-q).clip(0)*6),a,g*.32)
    def clink(at,g=.10,f=2300,pan=0.): q=T_(.40);put(sum(np.sin(2*np.pi*f*h*q+k)*z*np.exp(-q*(13+9*k)) for k,(h,z) in enumerate(((1,1),(1.52,.6),(2.41,.35))))*np.minimum(1,q*900),at,g,pan)   # 쇠젓가락이 부딪는 소리
    def wood(at,g=.10,f=620,pan=0.): q=T_(.09);put(np.sin(2*np.pi*f*q)*np.exp(-q*75)+.35*N(bp(nz(len(q)),500,2200))*np.exp(-q*90),at,g,pan)
    def hit(at,g=.6,brass=True): boom(at,.55*g,70,.35);ring(at,(.20 if brass else .10)*g,520 if brass else 900,.55 if brass else .85);puff(at,.30*g,400,3200,34,.12)
    def room(n_,g=.06): wind(*S[n_],140,520,g)
    def mill(n_,g=.09):
        a,b=S[n_];wind(a,b,50,240,g*1.5);m=int((b-a)*SR);q=np.arange(m)/SR;put(np.sin(2*np.pi*58*q)*(.6+.4*np.sin(2*np.pi*2.1*q))*np.minimum(1,np.minimum(q/.2,(q[-1]-q)/.2)),a,g*.55)
    def stamp(c,g=1.): boom(c,.98*g,42,1.1);boom(c+.02,.45*g,80,.4);puff(c,.55*g,250,3200,14,.45);ring(c+.01,.15*g,290,1.3);[clink(c+.10+rg.uniform(0,.35),.05*g,rg.uniform(1500,2600),rg.uniform(-.6,.6)) for _ in range(7)];puff(c+.32,.20*g,900,4200,5,.7)
    a,b=S["튕김"];room("튕김",.07);clink(a+.50,.12,2100);swell(a+.45,a+1.02,300,1600,.12,1.8);c=a+1.04;clink(c,.26,2500);tick(c,.22,760);swell(c,c+.45,400,2400,.16,.5);wood(c+.80,.16,480,.4);wood(c+1.0,.09,520,.5)
    a,b=S["꽝"];mill("꽝");swell(a+.35,a+.88,120,1300,.26,1.7);stamp(a+.88,1.);[clink(a+.88+.42+.10*i,.055,1900+110*i,-.5+.2*i) for i in range(6)]
    a,b=S["놋"];room("놋",.08);bell(a+.5,.05,392,2.4);bell(A(2,2.40),.09,523,1.8)
    a,b=S["망치"];mill("망치",.05);[hit(a+h,.75) for h in(.42,1.0,1.58,2.16) if a+h<b-.02]
    a,b=S["금지"];room("금지",.09);[wood(a+rg.uniform(.2,2.6),.05,rg.uniform(450,700),rg.uniform(-.6,.6)) for _ in range(8)];c=a+3.18;swell(c-.5,c,140,1100,.24,1.8);boom(c,.95,48,.9);puff(c,.40,200,1800,14,.4);[(wood(c+.30+.07*i,.12,560-30*i,-.5+.2*i),puff(c+.25+.07*i,.09,200,900,12,.3)) for i in range(6)]
    a,b=S["플라스틱"];room("플라스틱",.08);[[wood(a+.60+.16*i+.02*k,.10,980+60*((i*3+k)%5),(-.4,.4)[i%2]) for k in range(4)] for i in range(6)];boom(a+1.86,.6,62,.5);bell(a+1.88,.08,659,1.4)
    a,b=S["쇠상"];room("쇠상",.07);swell(a+.2,a+.72,300,2200,.16,1.5);[(clink(a+.72+.045*i,.10,1700+90*(i%5),-.6+.1*i),wood(a+.74+.05*i,.06,900,.6-.1*i)) for i in range(12)];boom(a+.74,.45,60,.6)
    a,b=S["안됨"];mill("안됨",.06);[hit(a+h,.8,False) for h in(.42,1.0,1.58,2.16) if a+h<b-.02]
    a,b=S["안됨2"];mill("안됨2",.06);[hit(a+h,.85,False) for h in(.42,1.0,1.58,2.16,2.74) if a+h<b-.02]
    a,b=S["판"];mill("판",.08);scrape(a+.05,a+1.25,.17);boom(a+1.28,.35,90,.3)
    a,b=S["꽝2"];mill("꽝2",.08);swell(a+.1,a+.62,120,1300,.26,1.7);stamp(a+.62,1.05)
    a,b=S["잘림"];mill("잘림",.06);[clink(a+.10+.07*i,.07,1800+140*i,-.5+.2*i) for i in range(6)];bell(A(7,3.92),.09,587,1.8)
    a,b=S["비용"];mill("비용",.06);boom(a+.42,.7,58,.5);ring(a+.42,.08,420);bell(a+.55,.05,1318,.5)
    for h in(1.75,2.35,2.95,3.55): boom(a+h,.62,58,.45);ring(a+h,.09,420,.8);[bell(a+h+.10+.06*k,.035,1318+90*k,.45) for k in range(4)]
    a,b=S["쌓임"];mill("쌓임",.07);[clink(a+.15+3.3*(k/60)**.8,.045*rg.uniform(.6,1.2),rg.uniform(1500,2700),rg.uniform(-.7,.7)) for k in range(60)];swell(a+1.,b,70,500,.16,1.1)
    a,b=S["무덤"];wind(a,b,60,260,.20);swell(a,a+.9,90,800,.16,1.2);boom(a+.12,.55,40,1.2);bell(A(10,1.26),.08,294,2.8);bell(A(10,2.54),.09,440,2.6)
    a,b=S["세모양"];wind(a,b,70,300,.10);[(tick(a+h,.22,420),boom(a+h,.30,72,.4),bell(a+h+.02,.07,f,1.4)) for h,f in((.95,392),(1.80,440),(2.62,523))];[(swell(a+3.6+.12*i,a+4.2+.12*i,120,700,.09,.7),clink(a+4.25+.12*i,.05,1500)) for i in range(2)]
    a,b=S["끝"];room("끝",.07);clink(a+.42,.11,2100);clink(a+1.06,.22,2500);wood(a+1.45,.10,480);clink(a+2.36,.10,1500);bell(a+2.75,.08,440,2.6);bell(A(12,3.0),.08,587,2.6);bell(A(12,3.05),.05,880,2.4)
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];z=(A(12,-.1),DUR,A(12,-.1))
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if z[0]<q<z[1] or q>z[2] else ch)[int(q/2.0)%4]),2.0);B=A(7,2.0);hush=1-.90*np.clip((t-(B-.20))/.05,0,1)*(t<B)
    bg=np.stack([mix.under((x[:,k]*.9+mu*.16)*hush,v,TT,SR,talk=20.,rest=9.,top=2600) for k in(0,1)],1);y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.5)[:,None]**.7
    y/=np.abs(y).max();y=np.tanh(y*1.1)/np.tanh(1.1);sf.write(out,y,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;I=float(r.split("Summary")[1].split("I:")[1].split()[0])
    y*=min(10**((-13.8-I)/20),.89/np.abs(y).max());sf.write(out,y,SR);sf.write(out[:-4]+"_bg.wav",bg,SR);sf.write(out[:-4]+"_vo.wav",v,SR);print("소리",round(n/SR,2),mix.report(bg.mean(1),v,TT,SR))
def conti(d,wav,out,fps=12,W=540):
    """움직이는 콘티: 뽑아 둔 그림만으로 목소리와 자막을 맞춰 본다"""
    import shorts,glob;from PIL import Image;Hh=W*16//9;K=sorted(int(os.path.basename(p)[:5]) for p in glob.glob(d+"/?????.png"));C=[[c,None] for c in captions()];p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{Hh}","-r",str(fps),"-i","-","-i",wav,"-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=sp.PIPE);last=None
    for j in range(int(DUR*fps)):
        t=(j+.5)/fps;f=int(t*FPS);i=E.at(f)[2];k=[q for q in K if q<=f and E.at(q)[2]==i] or [min(K,key=lambda q:abs(q-f))]
        if k[-1]!=last: last=k[-1];I=np.asarray(Image.open(f"{d}/{last:05d}.png").convert("RGB").resize((W,Hh),Image.LANCZOS))
        O=I.astype("f4")
        for q in C:
            if q[0]["t"][0]<=t<q[0]["t"][1]:
                if q[1] is None: q[1]=np.asarray(Image.fromarray(shorts.draw(q[0],"ko").clip(0,255).astype("u1")).resize((W,Hh),Image.LANCZOS)).astype("f4")
                a=q[1][...,3:]/255;O=O*(1-a)+q[1][...,:3]*a
            elif t>=q[0]["t"][1]: q[1]=None
        p.stdin.write(O.clip(0,255).astype("u1").tobytes())
    p.stdin.close();p.wait();print(out,j+1,"장")
if __name__=="__main__":
    m,*a=sys.argv[1:];F.E,F.A,F.CAP,F.captions,F.DUR=E,A,CAP,captions,DUR
    F.PUN=PUN
    if m=="caps": import shorts;C=captions();json.dump(C,open(a[0],"w"),ensure_ascii=False,indent=0);shorts.check(C,("ko",))
    else: dict(sound=sound,film=F.film,unpack=F.unpack,conti=conti)[m](*a)
