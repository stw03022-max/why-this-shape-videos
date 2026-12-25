"""운전대 편 마무리. ep3_finish 의 도구를 그대로 쓴다.
python ep8_finish.py sound 목소리폴더 나올.wav | caps 나올.json | unpack 조각폴더 그림폴더 | film 그림폴더 - 소리.wav 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4(움직이는 콘티)"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import ep8_film as E,ep3_finish as F;A=E.A;FPS=24;DUR=E.NF/FPS
CAP=json.load(open(H_+'/ep8_caps.json'))
PUN=[(0,1.52),(1,2.98),(2,4.54),(3,.80),(4,4.56),(5,2.50),(6,2.20),(7,1.80),(8,1.58),(9,2.48),(10,1.32),(11,2.66),(12,2.36),(13,2.16)]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(A(i,E.D[i])+.35,(E.T0[i+1]-.04) if i<13 else DUR-.12)
        for k,(x,t) in enumerate(q): C.append(dict(t=[round(max(0,A(i,t)-.03) if (i or k) else 0,3),round(A(i,q[k+1][1])-.03 if k<len(q)-1 else e,3)],pos="top",ko=x,en="-"))
    ln=lambda c:len(c["ko"].replace("*",""));RT=8.95
    for _ in range(6):   # 읽기 빠른 토막은 다음 토막을 조금(0.15초까지) 늦춰 숨을 준다
        for p,q in zip(C,C[1:]):
            need=ln(p)/RT-(p["t"][1]-p["t"][0]);room=(q["t"][1]-q["t"][0])-ln(q)/RT
            if need>0 and room>0 and q["t"][0]-p["t"][1]<.05: m=round(min(need+.005,room,.18-q.get("late",0)),3);p["t"][1]=round(p["t"][1]+m,3);q["t"][0]=round(q["t"][0]+m,3);q["late"]=q.get("late",0)+m
            elif need>0 and q["t"][0]-p["t"][1]>=.05: p["t"][1]=round(min(p["t"][1]+need+.005,q["t"][0]-.02),3)
    s=lambda a,b,x,y=402:C.append(dict(t=[round(a,2),round(b,2)],pos="mid",y=y,ko=x,en="-",small=True))
    s(A(0,.0),A(1,1.6),"빈 시험차와 시험 인형으로 만든 그림");s(A(4,.0),A(4,2.05),"옛 특허에 나온 방식을 모형으로 그림");s(A(6,2.45),A(6,3.9),"최대 약 21cm");s(A(10,.3),A(10,2.9),"약 0.03~0.04초");s(A(12,2.4),A(12,3.95),"가까우면 약하게, 멀면 세게")
    return C
def sound(vd,out):
    import soundfile as sf,mix;from scipy.signal import butter,sosfilt,resample_poly
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n);TT=[]
    N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
    for i in range(14):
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
        if i and E.PL[i][1] not in("창",): swell(c-.22,c+.03,250,1500,.09);boom(c,.34)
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
    def thud(at,g=.5): boom(at,.8*g,62,.35);puff(at,.35*g,150,900,22,.18)     # 몸이 닿는 둔한 소리
    def burst(at,g=.8): boom(at,.75*g,58,.5);puff(at,.95*g,260,3600,12,.5);puff(at+.05,.35*g,900,5000,5,.8);flap(at+.05,at+.40,.10*g,26)
    def servo(a,b,g=.05,f=300): m=int((b-a)*SR);q=np.linspace(0,1,m);put(np.sin(2*np.pi*np.cumsum(f*(1+.5*q))/SR)*np.minimum(1,np.minimum(q*20,(1-q)*20)),a,g)
    a,b=S["찌름"];eng(a,a+.86,70,96,.30);wind(a,a+.86,200,1400,.16);crash(a+.86,1.);scrape(a+.95,a+1.50,.13);swell(a+1.0,a+1.56,90,700,.20,1.6);thud(a+1.58,1.)
    a,b=S["느리게"];boom(a+.36,.8,36,1.6);puff(a+.36,.30,120,900,2.2,1.6);creak(a+.7,.13,70,1.4);creak(a+1.7,.12,58,1.5);swell(a+1.2,a+3.2,60,420,.20,1.3);thud(a+3.35,.7);[tick(a+.5+rg.uniform(0,2.5),.05,rg.uniform(900,2300),rg.uniform(-.7,.7)) for _ in range(16)]
    a,b=S["막대만"];room("막대만",.07);swell(a,a+.75,400,2600,.08,.7);swell(a+.5,a+1.75,300,1800,.13,1.4);bell(a+1.75,.09,392,1.8);ring(a+2.02,.07,300,1.4)
    a,b=S["창"];room("창",.07);swell(a+.35,a+1.0,500,3000,.08,.8);swell(a+.55,a+1.24,200,1800,.18,1.8);ring(a+1.24,.20,620,1.6);boom(a+1.24,.45,50,.8);[tick(a+1.45+.35*k,.10,520) for k in range(3)]
    a,b=S["접힘"];room("접힘",.06);[(tick(a+t+.30,.20,700),scrape(a+t,a+t+.30,.09)) for t in(.82,1.72)];swell(a+1.35,a+1.65,300,1500,.06);bell(a+2.02,.07,587,1.2)
    a,b=S["발명"];room("발명",.07);[(clink(a+.44+.5*i,.13,1500+250*i,-.3+.3*i),scrape(a+.25+.5*i,a+.47+.5*i,.07),wood(a+.47+.5*i,.10,500)) for i in range(3)];[creak(a+1.27+.06*k,.05,420+60*k,.10) for k in range(4)]
    a,b=S["서랍"];room("서랍",.07);scrape(a+.45,a+1.02,.17);swell(a+.45,a+1.04,120,700,.16,1.3);boom(a+1.05,.9,66,.5);wood(a+1.05,.30,300);[tick(a+1.25+.12*k,.085,1500 if k%2 else 1200,(-.3,.3)[k%2]) for k in range(14)]
    def vroom(c,g,f,w=1.1):      # 작은 차 한 대가 왼쪽에서 오른쪽으로 지나간다
        q=np.arange(int(w*SR))/SR;l=q/w;e=np.sin(np.pi*l)**1.6;h=sum(np.sin(2*np.pi*np.cumsum(f*(1.06-.12*l))/SR*k)*z for k,z in((1,1),(2,.55),(3,.3)))*.35+N(bp(nz(len(q)),160,1100))*.7;j=int((c-w/2)*SR);m=min(len(q),n-j);pn=2*l-1;x[j:j+m,0]+=(h*e*g*(1-.6*pn.clip(0)))[:m];x[j:j+m,1]+=(h*e*g*(1+.6*pn.clip(-1,0)))[:m]
    [vroom(a+1.73+.61*i,.15,f) for i,f in enumerate((92,108,84,100)) if a+1.73+.61*i<b+.1]
    a,b=S["그물"];room("그물",.06);scrape(a+1.45,a+1.95,.11);clink(a+1.46,.13,1700);swell(a+2.30,a+2.88,400,2600,.13,1.3);[clink(a+2.40+.05*k,.05,1900+130*(k%4),.6-.1*k) for k in range(9)];tick(a+2.90,.24,640);ring(a+2.90,.10,480,1.);clink(a+2.95,.12,2000)
    a,b=S["구김"];room("구김",.06);boom(a+.72,.55,60,.4);creak(a+.74,.15,130,.55);[clink(a+.75+.06*k,.045,rg.uniform(1300,2300),rg.uniform(-.5,.5)) for k in range(9)];swell(a+1.85,a+2.18,200,1500,.16,1.6);boom(a+2.18,.95,48,.8);puff(a+2.18,.40,300,2600,16,.35);creak(a+2.19,.20,210,.32);[clink(a+2.19+.03*k,.07,rg.uniform(1200,2400),rg.uniform(-.6,.6)) for k in range(10)];ring(a+2.5,.09,420,1.)
    a,b=S["걸림"];room("걸림",.06);boom(a+.84,.80,56,.6);ring(a+.85,.16,250,1.2);creak(a+.95,.17,95,.55);[(creak(a+1.55+.42*k,.16,120+14*k,.30),tick(a+1.55+.42*k,.14,420)) for k in range(4)];boom(a+1.80,.45,70,.3)
    a,b=S["얼굴"];room("얼굴",.06);creak(a+.2,.12,150,.5);swell(a+.75,a+1.50,120,1000,.22,1.7);thud(a+1.52,1.1);ring(a+1.53,.15,340,1.2);tick(a+1.53,.22,540)
    a,b=S["공기"];room("공기",.06);swell(a+.6,a+1.25,150,1200,.14,1.6);tick(a+1.25,.22,900);burst(a+1.28,.75);thud(a+2.55,.35);bell(a+2.5,.09,587,1.6)
    a,b=S["터짐"];wind(a,b,50,220,.16);creak(a+.10,.14,80,.7);swell(a+.30,b-.1,120,1500,.20,1.1);flap(a+.35,b-.2,.14,9);boom(a+.12,.45,40,1.4)
    a,b=S["힘"];room("힘",.06);tick(a+.38,.20,900);burst(a+.42,1.1);thud(a+.47,.9);swell(a+.5,a+.95,500,2600,.13,.5);ring(a+.50,.10,700,.8)
    a,b=S["셈"];room("셈",.06);scrape(a+.08,a+.70,.09);tick(a+.72,.16,520);burst(a+1.24,1.1);thud(a+1.30,1.);creak(a+1.45,.10,170,.4)
    a,b=S["세기"];room("세기",.06);servo(a+.02,a+.72,.030,190);tick(a+.76,.18,560);[(servo(a+.95+.2*i,a+1.6+.2*i,.028,620+160*i),bell(a+1.62+.2*i,.05,784+200*i,.8)) for i in range(2)];burst(a+2.30,.45);burst(a+2.72,.85)
    a,b=S["끝"];eng(a,a+.86,70,96,.28);wind(a,a+.86,200,1400,.15);crash(a+.86,.85);creak(a+1.10,.18,190,.5);[clink(a+1.1+.07*k,.055,rg.uniform(1300,2300),rg.uniform(-.5,.5)) for k in range(10)];boom(a+1.90,.40,64,.4);burst(a+1.48,.55);thud(a+2.3,.40);bell(A(13,2.2),.10,440,2.8);bell(A(13,2.7),.09,587,2.8);bell(A(13,2.75),.05,880,2.4)
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];z=(A(13,-.1),DUR,A(13,-.1))
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if z[0]<q<z[1] or q>z[2] else ch)[int(q/2.0)%4]),2.0);B=A(0,1.56);hush=1-.0*np.clip((t-(B-.20))/.05,0,1)*(t<B)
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
