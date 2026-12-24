"""가드레일 편 마무리. ep3_finish 의 도구를 그대로 쓴다.
python ep6_finish.py sound 목소리폴더 나올.wav | caps 나올.json | unpack 조각폴더 그림폴더 | film 그림폴더 - 소리.wav 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4(움직이는 콘티)"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import ep6_film as E,ep3_finish as F;A=E.A;FPS=24;DUR=E.NF/FPS
CAP=[[("*가드레일 끝*은",0),("차를 *꿰뚫었습니다*",.84)],
[("*옆*에서 받으면",0),("*벽*인데",.66),("*끝*에서 받으면",1.12),("*창*이 되거든요",2.08)],
[("*옛날*엔 이 끝을",0),("그냥 *뭉툭하게*",1.14),("뒀습니다",2.04),("*끝까지*는",2.74),("신경을 *안* 쓴 거죠",3.32)],
[("차가 *달려와* 받으면",0),("*긴 철판*이 그대로",1.08),("*차 안*까지",2.40),("들어왔습니다",3.06)],
[("그럼 *끝*을",0),("*땅에* 묻으면 되잖아요?",.54)],
[("*1960년대*엔 정말로",0),("철판을 *비틀어*",1.50),("*땅에* 눕힙니다",2.32),("*찌를 끝*이",3.22),("사라졌죠!",3.92)],
[("그런데 이번엔",0),("차가 *날아갑니다!*",.80),("*비스듬히* 올라오는",2.02),("철판이",2.94),("*점프대*가 된 겁니다",3.46)],
[("그럼 부딪힐 때",0),("*꺾이게* 만들면요?",.88),("이번엔 *작은 차*가",1.70),("*또* 찔리기도",2.86),("했습니다",3.50)],
[("세워 두면 *찌르고*",0),("묻으면 *날아가고*",1.24),("꺾어도 *찌르고*",2.30)],
[("그때 *텍사스*의",0),("한 *연구소*가",.92),("*거꾸로* 생각합니다",1.70),("끝을 *숨기지 말고*",2.74),("차가 *밀고*",3.96),("*들어오게* 하자!",4.90)],
[("끝에 커다란",0),("*쇠머리*를 씌웁니다",.92),("차가 받으면",2.08),("이 *머리*가",2.74),("철판을 따라",3.26),("*쭉* 밀려가죠",3.92)],
[("머리 안에는",0),("*좁은 틈*이 있습니다",.56),("*구불구불한* 철판이",1.98),("이 *틈*을 지나면서",3.10),("*납작한 띠*로",4.20),("짜여 나옵니다!",5.24)],
[("*치약*을 짜는 것과",0),("비슷합니다",1.02),("다만 *쇠*를",1.82),("눌러 펴려면",2.42),("*힘이 엄청나게* 들죠",3.00)],
[("*그 힘*을",0),("달려오던 차가",.44),("*다* 써 버립니다",1.20),("그래서",2.12),("*멈추는* 겁니다!",2.42)],
[("*1991년 3월*",0),("텍사스 *고속도로*",1.30),("*한 차*가",2.36),("이 끝을 *처음으로*",3.00),("*들이받습니다*",4.10)],
[("*운전자*는",0),("*다친 데 없이*",.56),("*걸어* 나왔습니다",1.26)],
[("다음에 *고속도로*를 타면",0),("*가드레일*이",1.36),("*시작되는 곳*을",2.12),("보세요",2.90)],
[("차를 *꿰뚫던* 끝이",0),("이제는 *차 대신*",1.24),("*먼저* 찌그러집니다",2.38)]]
PUN=[(0,.98),(1,2.10),(3,2.42),(5,3.94),(6,.82),(7,3.08),(9,1.72),(10,1.44),(11,5.0),(13,1.24),(13,2.86),(14,4.12),(15,1.28),(17,2.42)]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(A(i,E.D[i])+.35,(E.T0[i+1]-.04) if i<17 else DUR-.5)
        for k,(x,t) in enumerate(q): C.append(dict(t=[round(max(0,A(i,t)-.03) if (i or k) else 0,3),round(A(i,q[k+1][1])-.03 if k<len(q)-1 else e,3)],pos="top",ko=x,en="-"))
    ln=lambda c:len(c["ko"].replace("*",""));RT=8.95
    for _ in range(6):   # 읽기 빠른 토막은 다음 토막을 조금(0.15초까지) 늦춰 숨을 준다
        for p,q in zip(C,C[1:]):
            need=ln(p)/RT-(p["t"][1]-p["t"][0]);room=(q["t"][1]-q["t"][0])-ln(q)/RT
            if need>0 and room>0 and q["t"][0]-p["t"][1]<.05: m=round(min(need+.005,room,.18-q.get("late",0)),3);p["t"][1]=round(p["t"][1]+m,3);q["t"][0]=round(q["t"][0]+m,3);q["late"]=q.get("late",0)+m
            elif need>0 and q["t"][0]-p["t"][1]>=.05: p["t"][1]=round(min(p["t"][1]+need+.005,q["t"][0]-.02),3)
    s=lambda a,b,x:C.append(dict(t=[round(a,2),round(b,2)],pos="top",y=402,ko=x,en="-",small=True))
    s(A(3,.1),A(3,3.9),"빈 시험차를 반으로 자른 그림");s(A(5,.1),A(5,3.1),"1960년대 미국");s(A(6,2.1),A(7,-.1),"1990년, 미국은 차 많고 빠른 도로에서 이 방식을 막음");s(A(9,.1),A(9,3.8),"텍사스 A&M 교통연구소 · 1980년대");s(A(11,.1),A(12,-.1),"속이 보이게 위 뚜껑을 연 그림");s(A(13,.1),A(14,-.1),"정면으로 받았을 때");s(A(14,.1),A(15,-.1),"텍사스 35번 고속도로 · 상상해서 그린 그림");s(A(16,.1),A(17,-.1),"생김새는 도로마다 조금씩 다름")
    return C
def sound(vd,out):
    import soundfile as sf,mix;from scipy.signal import butter,sosfilt,resample_poly
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n);TT=[]
    N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
    for i in range(18):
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
        if i and E.PL[i][1] not in("창","다가감","묻힘","작은차","들어와","밀림","띠"): swell(c-.22,c+.03,250,1500,.09);boom(c,.34)
    def eng(a,b,f0,f1,g=.12):     # 달리는 차: 낮은 엔진 + 바퀴 소리
        m=int((b-a)*SR);q=np.linspace(0,1,m);p=np.cumsum(f0+(f1-f0)*q)/SR;w=sum(np.sin(2*np.pi*p*h)*z for h,z in((1,1),(2,.5),(3,.25),(.5,.6)));e=np.minimum(1,np.minimum(q*12,(1-q)*25));put(w*.35*e+N(bp(nz(m),90,650))*.8*e,a,g)
    def ring(at,g=.10,f=410,d=1.1): q=T_(d);put(sum(np.sin(2*np.pi*f*h*q+k)*z*np.exp(-q*(4+3*k)) for k,(h,z) in enumerate(((1,1),(2.76,.6),(5.40,.35),(8.93,.18))))*np.minimum(1,q*400),at,g)   # 철판이 울리는 소리
    def crash(at,g=1.): boom(at,.95*g,46,1.);puff(at,.62*g,300,3400,11,.55);ring(at+.01,.13*g,330,1.2);creak(at+.05,.15*g,190,.5);[tick(at+.18+rg.uniform(0,.5),.09*g,rg.uniform(700,1900),rg.uniform(-.7,.7)) for _ in range(14)]
    def scrape(a,b,g=.2): m=int((b-a)*SR);q=np.linspace(0,1,m);put((N(bp(nz(m),700,3000))+.6*N(bp(nz(m),200,600)))*(.75+.25*np.sin(q*(b-a)*95))*np.minimum(1,q*14)*np.minimum(1,(1-q)*6),a,g)
    def peel(a,b,g=.2): scrape(a,b,g);m=int((b-a)*SR);q=T_(b-a)[:m];put(np.tanh(2*np.sin(2*np.pi*np.cumsum(95+22*np.sin(q*9))/SR))*np.minimum(1,q*8)*np.minimum(1,(b-a-q).clip(0)*6),a,g*.32)
    amb=lambda n_,g=.10:wind(*S[n_],110,480,g)
    a,b=S["꿰뚫음"];c=.98;eng(a,c,70,96,.24);swell(a,c,150,1500,.22,1.6);crash(c);scrape(c+.05,c+.75,.22);amb("꿰뚫음")
    a,b=S["벽"];eng(a,b,80,76,.15);scrape(a+.10,b-.05,.20);ring(a+.12,.09,300);a,b=S["창"];swell(a,A(1,2.08),90,700,.20,1.5);boom(A(1,2.10),.55);ring(A(1,2.12),.08,620,1.4)
    a,b=S["옛도로"];amb("옛도로",.14);eng(a,b,58,64,.06);a,b=S["다가감"];eng(a,b,66,96,.17);swell(a,b,140,1200,.26,1.8)
    a,b=S["반쪽차"];c=A(3,.74);eng(a,c,80,92,.14);crash(c,.7);scrape(c+.1,A(3,3.1),.16);swell(c+.3,A(3,2.44),80,600,.18);boom(A(3,2.44),.5)
    a,b=S["비틂"];amb("비틂",.12);creak(A(5,1.5),.10,120,.7);creak(A(5,2.1),.09,150,.6);boom(A(5,2.95),.6);puff(A(5,2.95),.18,120,900,12,.4);amb("묻힘",.12)
    a,b=S["날아감"];eng(a,A(6,.5),78,110,.18);scrape(A(6,.42),A(6,1.08),.20);boom(A(6,.45),.5);swell(A(6,.9),A(6,2.0),160,1300,.26,1.2);puff(A(6,1.12),.28,200,1500,9,.6)
    a,b=S["점프대"];eng(a,A(6,3.3),64,88,.11);swell(A(6,3.2),b,90,760,.17,1.);boom(A(6,3.50),.5)
    a,b=S["꺾임"];c=A(7,.62);eng(a,c,74,90,.13);boom(c,.7,50,.8);puff(c,.4,240,1900,16,.35);ring(c,.08,360);tick(c+.12,.16,300);tick(c+.36,.14,260);a,b=S["작은차"];c=A(7,3.02);scrape(a+.2,c,.07);swell(a+.3,c,150,1200,.20,1.7);crash(c,.85)
    a,b=S["셋"];crash(A(8,.55),.55);swell(A(8,1.0),A(8,1.7),150,1200,.20);boom(A(8,1.60),.5);crash(A(8,2.62),.5)
    a,b=S["시험장"];wind(a,b,60,260,.14)
    for k in range(4): tick(a+.25+k*.38,.22,420-30*k,-.4+.27*k);boom(a+.26+k*.38,.22,70,.35)
    bell(A(9,1.72),.09,294,2.2);a,b=S["들어와"];eng(a,b,60,88,.17);swell(a,b,90,700,.18,1.5)
    a,b=S["씌움"];swell(a,A(10,1.40),120,800,.13);c=A(10,1.44);boom(c,.75,52,.7);ring(c,.12,250,1.);a,b=S["밀림"];c=A(10,2.44);eng(a,c,72,84,.14);boom(c,.8,48,.8);ring(c,.09,280);peel(c+.05,b,.17)
    a,b=S["틈"];wind(a,b,70,300,.12);boom(A(11,.58),.4);bell(A(11,.60),.06,392,1.5);a,b=S["띠"];peel(A(11,3.2),b,.14);bell(A(11,4.24),.09,587,1.8)
    a,b=S["치약"];wind(a,b,90,380,.09);puff(a+.3,.10,160,900,3,1.2);puff(a+1.0,.08,160,900,4,.7);a,b=S["눌러폄"];swell(a,A(12,3.9),45,260,.32,1.3);creak(A(12,2.5),.10,90,.9);creak(A(12,3.3),.12,75,.9)
    a,b=S["멈춤"];c=A(13,2.85);eng(a,c,92,30,.17);peel(a,c,.17);boom(A(13,1.22),.4);[tick(a+k,.13,280) for k in(.35,.80,1.35,2.05)];boom(c,.65,44,1.);bell(c+.05,.08,440,2.2)
    a,b=S["첫충돌"];wind(a,b,80,340,.13);c=A(14,4.12);eng(a+.4,c,58,94,.20);swell(A(14,2.4),c,130,1200,.24,1.9);boom(c,.95,46,1.);puff(c,.45,280,2600,12,.5);ring(c,.10,260);peel(c+.05,b+.2,.18)
    a,b=S["걸어나옴"];wind(a,b,70,300,.12);bell(A(15,.56),.08,392,2.4);bell(A(15,1.28),.09,587,2.4);[puff(a+.12+k*.543,.13,140,900,28,.18,-.2+.1*k) for k in range(6)]
    a,b=S["차창"];wind(a,b,60,420,.26);eng(a,b,64,64,.05);swell(A(16,1.9),A(16,2.9),200,1500,.12,1.);a,b=S["끝"];amb("끝",.13);c=a+2.40;eng(a+.9,c,62,88,.18);boom(c,.7,48,.9);ring(c,.09,260);peel(c+.05,c+2.0,.15);bell(c+.4,.09,440,2.6);bell(c+1.0,.07,587,2.6);bell(c+1.05,.05,880,2.4)
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];z=(A(9,1.7),A(14,-.2),A(15,-.1))
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if z[0]<q<z[1] or q>z[2] else ch)[int(q/2.0)%4]),2.0);B=A(9,1.70);hush=1-.90*np.clip((t-(B-.20))/.05,0,1)*(t<B)
    bg=np.stack([mix.under((x[:,k]*.9+mu*.16)*hush,v,TT,SR,talk=20.,rest=9.,top=2600) for k in(0,1)],1);y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.8)[:,None]**.7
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
