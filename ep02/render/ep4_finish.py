"""낙하산 편 마무리. ep3_finish 의 도구를 그대로 쓴다.
python ep4_finish.py sound 목소리폴더 나올.wav | caps 나올.json | unpack 조각폴더 그림폴더 | film 그림폴더 - 소리.wav 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4(움직이는 콘티)"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import ep4_film as E,ep3_finish as F;A=E.A;FPS=24;DUR=E.NF/FPS
CAP=[[("떨어지지 말라고",0),("쓰는 *낙하산*인데",.76),("꼭대기에",1.86),("*일부러* 구멍을",2.42),("뚫어 놓습니다",3.22)],
[("*꽉* 막아 놨더니",0),("하늘에서",.78),("*난리*가 났거든요",1.2)],
[("*1797년* 파리",0),("한 남자가",1.74),("기구를 타고",2.36),("하늘로 올라가더니",3.06),("*줄을* 끊어 버립니다!",4.02)],
[("낙하산은 *활짝*",0),("펴졌습니다",.74),("그런데 바구니가",1.44),("*그네처럼*",2.32),("마구 *흔들립니다*",2.82)],
[("구경꾼들은",0),("*비명*을 지르고",.56),("*기절*한 사람까지",1.34),("나왔죠",2.14)],
[("다행히 남자는",0),("*멀쩡히* 내려서",.76),("*말을 타고*",1.6),("돌아옵니다",2.16)],
[("도대체 *왜* 흔들렸을까요?",0),("낙하산은 *공기*를",1.52),("*꽉* 붙잡아서",2.36),("천천히 내려오거든요",3.18),("그런데",4.36),("붙잡힌 공기는",4.80),("*나갈 데*가",5.7),("없습니다",6.38)],
[("그래서 가장자리로",0),("넘치는데",.98),("양쪽이 *똑같이*",1.56),("안 넘칩니다",2.88),("*왼쪽*으로 한 번",3.74),("*오른쪽*으로 한 번",4.76),("그때마다 낙하산이",5.82),("이리저리",6.94),("*떠밀리는* 겁니다",7.54)],
[("그럼 *모양*을 바꾸면",0),("되잖아요?",.86),("*40년 뒤*",1.62),("진짜로 *뒤집은*",2.2),("사람이 나옵니다",3.18),("*우산*을 거꾸로 편",3.94),("모양이었죠",5.12)],
[("그런데 너무 *무겁고*",0),("약해서",.94),("공중에서",1.4),("*부서집니다*",2.18),("그 사람은",3.12),("끝내",3.66),("돌아오지 못했죠",4.0)],
[("막아도 *흔들리고*",0),("뒤집어도 *안 되고*",.94),("답은 *정반대*에",1.84),("있었습니다",3.0),("*공기*를",3.72),("그냥 *보내 주는* 겁니다!",4.14)],
[("그런데 구멍 *하나*로는",0),("*모자랐*습니다",1.1),("사람이 타는",2.0),("낙하산이",2.7),("여전히 *30도 넘*게",3.3),("흔들렸거든요",4.52)],
[("그럼 *더 크게* 뚫으면",0),("되잖아요?",.96),("*너무* 크면",1.74),("이번엔 제대로",2.28),("*펴지질* 않습니다",2.92)],
[("그래서 *큰 구멍* 하나 대신",0),("*작은 틈*을",1.24),("*온몸*에 냅니다!",2.0)],
[("공기가 *골고루*",0),("새어 나가니까",.76),("흔들림이",1.42),("*3도* 안쪽으로",2.02),("줄어듭니다",2.84)],
[("*달*에서 돌아온",0),("우주선도",.70),("이렇게 *틈*이 난",1.26),("낙하산을 타고",2.06),("*바다*에 내렸습니다",2.96)],
[("다음에 *둥근 낙하산*을",0),("보면",1.16),("*꼭대기*를",1.38),("한번 올려다보세요",2.06),("구멍 사이로",3.32),("*하늘*이 보일 겁니다",4.08)],
[("*꽉* 붙잡지 않고",0),("*조금* 놓아줘야",.84),("*똑바로* 내려오는",1.84),("*낙하산*입니다",2.86)]]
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
    s(A(2,.1),A(2,3.9),"파리 몽소 공원 · 가르느랭");s(A(6,1.6),A(6,6.9),"공기 흐름은 직접 계산한 것");s(A(7,.1),A(8,-.2),"공기 흐름은 직접 계산한 것");s(A(8,3.95),A(9,-.1),"1837년 · 로버트 코킹의 낙하산");s(A(13,1.3),A(14,-.1),"틈은 잘 보이게 크게 그린 것");s(A(14,1.45),A(15,-.1),"미 해군 낙하산 설계 교본");s(A(15,.1),A(15,4.0),"아폴로 우주선");C[-1]["y"]=1010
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
        if i and E.PL[i][1] not in("떠오름","갇힘","넘침","번갈아","빈하늘"): swell(c-.22,c+.03,250,1500,.09);boom(c,.36)
    a,b=S["구멍"];wind(a,b,180,900,.16);swell(a,A(0,2.84),120,700,.16);boom(A(0,2.42),.5);bell(A(0,3.2),.06,392)
    a,b=S["메움"];flap(a,b,.22,16);boom(A(1,.70),.5);a,b=S["난리"];wind(a,b,160,1100,.30,2.1);flap(a,b,.16);creak(a+.3,.05);creak(a+1.,.05,170)
    a,b=S["떠오름"];wind(a-.75,a+1.1,140,900,.30);wind(a-.5,b,120,600,.14);[bell(a+.5+k*.9,.028,f,1.2) for k,f in enumerate((294,349,440,392))];creak(a+1.2,.03);creak(a+2.7,.03,120)
    a,b=S["끊음"];c=A(2,4.58);creak(a+.05,.10,210,.5);puff(c,.6,500,3200,45,.2);boom(c,.7,60,.5);swell(c+.05,b,200,1300,.28,.8)
    a,b=S["펴짐"];flap(a,A(3,.8),.30,18);c=A(3,.78);puff(c,.7,90,900,7);boom(c,.85,48,1.);wind(c+.3,b,160,1100,.32,2.2);[creak(c+.6+k*.7,.06,130+20*k) for k in range(2)]
    a,b=S["내려다봄"];wind(a,b,150,1300,.36,1.9);creak(a+.3,.08);creak(a+.9,.08,175)
    a,b=S["구경꾼"];wind(a,b,250,900,.12,.45);wind(a,b,500,1500,.07,.31,1.);boom(A(4,1.9),.4);[puff(A(4,.56)+k*.16,.10,700,1900,9,.4,rg.uniform(-.8,.8)) for k in range(5)]
    a,b=S["말"];c=a+.05;k=0
    while c<b-.05: q=T_(.09);put(np.sin(2*np.pi*(430+90*(k%2))*q)*np.exp(-q*70)+.7*N(bp(nz(len(q)),200,900))*np.exp(-q*60),c,.13,-.2+.4*(k%2));c+=.20 if k%2 else .22;k+=1
    a,b=S["왜"];wind(a,b,160,1100,.26,2.1);a,b=S["자름"];wind(a,b,130,700,.14);bell(a+.1,.06,330);a,b=S["갇힘"];wind(a,b,60,320,.24);swell(a,b,60,260,.20);boom(A(6,5.7),.4)
    a,b=S["넘침"];wind(a,b,130,800,.16);a,b=S["번갈아"];wind(a,b,130,800,.14)
    for k,c in enumerate((A(7,3.74),A(7,4.76),A(7,5.80),A(7,6.84))): sg=-1 if k%2==0 else 1;swell(c-.1,c+.62,160,1200,.34,1.1,sg);boom(c+.55,.38,52,.5)
    a,b=S["뒤집기"];wind(a,A(8,2.7),160,1000,.18,2.1);c=A(8,2.72);swell(c-.5,c,300,1800,.22);puff(c+.05,.6,120,1500,9);boom(c+.05,.8,56,.8);flap(c+.1,c+.9,.22,14);a,b=S["원뿔"];wind(a,b,120,600,.14);creak(a+.5,.05,110,.5);creak(a+1.4,.05,100,.5)
    a,b=S["부서짐"];wind(a,b,120,1000,.24,.9);flap(a+.3,b,.26,13);[creak(a+q,.10+.03*k,150-14*k,.36) for k,q in enumerate((.4,1.,1.5,1.95,2.3))];c=A(9,2.2);boom(c,.8,46,.9);puff(c,.4,400,2400,18,.4)
    a,b=S["빈하늘"];wind(a,b,110,420,.16);bell(a+.5,.05,220,2.4)
    a,b=S["둘실패"];wind(a,b,160,1000,.2,1.9);boom(A(10,.38),.4);boom(A(10,1.46),.5)
    a,b=S["뚫림"];c=A(10,4.16);wind(a,c-.2,50,240,.22);swell(a+.8,c-.12,60,420,.36,2.);puff(c,1.,140,2200,3.2,1.4);boom(c,1.,50,1.1);wind(c+.05,b,300,1200,.20);bell(c+.05,.12,587,1.8);bell(c+.18,.08,880,1.6)
    a,b=S["한구멍"];wind(a,b,160,1000,.22,2.4);boom(A(11,1.12),.4);boom(A(11,3.72),.6);[tick(A(11,2.5)+k*.09,.07,560) for k in range(12)]
    a,b=S["큰구멍"];wind(a,b,150,800,.17);swell(a+.4,A(12,1.7),160,900,.18);flap(A(12,1.8),b,.17,12);boom(A(12,2.94),.5);creak(A(12,3.2),.05)
    a,b=S["틈"];wind(a,b,160,900,.14);c0,c1=A(13,1.24),A(13,2.5)
    for k in range(4): c=c0+(c1-c0)*(.085*k+.02)/.40;puff(c,.45,250,2200,11,.6,(-.4,.4)[k%2]);boom(c,.42,58,.4);bell(c,.07,(392,494,587,784)[k],1.2)
    a,b=S["샘"];wind(a,b,150,750,.13);a,b=S["비교"];wind(a,b,140,650,.11,2.4);bell(A(14,2.02),.09,494,1.8);bell(A(14,2.14),.05,740,1.4)
    a,b=S["우주선"];wind(a,b,70,420,.24,3.);wind(a,b,300,900,.07,4.3);bell(a+.7,.05,294,2.4);a,b=S["올려다봄"];wind(a,b,140,700,.12);bell(A(16,4.08),.10,784,2.);a,b=S["노을"];wind(a,DUR,90,450,.12);bell(A(17,1.84),.09,587,2.6);bell(A(17,2.86),.10,440,2.6);bell(A(17,2.98),.06,880,2.4)
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];z=(A(10,4.1),A(11,0),A(13,1.2))
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if z[0]<q<z[1] or q>z[2] else ch)[int(q/2.0)%4]),2.0);B=A(10,4.12);hush=1-.90*np.clip((t-(B-.20))/.05,0,1)*(t<B)
    bg=np.stack([mix.under((x[:,k]*.9+mu*.16)*hush,v,TT,SR,talk=18.6,rest=9.,top=2600) for k in(0,1)],1);y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.8)[:,None]**.7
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
    F.PUN=[(0,2.42),(1,1.2),(2,4.58),(3,.74),(4,1.34),(6,5.7),(8,2.8),(9,2.18),(10,4.14),(11,3.72),(14,2.02),(17,2.86)]
    if m=="caps": import shorts;C=captions();json.dump(C,open(a[0],"w"),ensure_ascii=False,indent=0);shorts.check(C,("ko",))
    else: dict(sound=sound,film=F.film,unpack=F.unpack,conti=conti)[m](*a)
