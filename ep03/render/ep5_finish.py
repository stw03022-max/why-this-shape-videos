"""롤러코스터 편 마무리. ep3_finish 의 도구를 그대로 쓴다.
python ep5_finish.py sound 목소리폴더 나올.wav | caps 나올.json | unpack 조각폴더 그림폴더 | film 그림폴더 - 소리.wav 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4(움직이는 콘티)"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import ep5_film as E,ep3_finish as F;A=E.A;FPS=24;DUR=E.NF/FPS
CAP=[[("*롤러코스터* 고리는",0),("*동그랗지* 않습니다",.90)],
[("진짜 *동그랗게*",0),("만들었더니",.80),("사람들이 *목을*",1.34),("다쳤거든요",2.28)],
[("*1895년*",0),("뉴욕의 바닷가",1.10),("놀이공원",2.12),("*거꾸로* 도는",2.90),("열차가 나타납니다!",3.52)],
[("*앞뒤로* 둘이 타고",0),("*언덕*을 내려와",1.0),("*고리로* 뛰어듭니다",1.66),("순간",2.90),("몸이 의자에",3.46),("*콱* 박힙니다!",4.12)],
[("*목*이 아프다",0),("*허리*가 아프다",.88),("한 번 탄 손님은",1.62),("좀처럼 *다시*",2.70),("오지 않았죠",3.46)],
[("도대체 *왜* 아팠을까요?",0),("동그란 고리는",1.44),("들어서자마자",2.08),("길이 *확* 꺾입니다",2.92),("하필",3.76),("*제일 빠른* 순간에요",4.34)],
[("그럼 *천천히* 달리면",0),("되잖아요?",.96),("그러면 꼭대기에서",1.64),("*뚝* 떨어집니다",2.52)],
[("겨우 *안 떨어질* 만큼만",0),("달려도",1.24),("*맨 아래*에선",1.74),("몸무게의 *여섯 배*가",2.52),("짓누릅니다",3.84)],
[("그럼 고리를 *크게*",0),("만들면 되잖아요?",.93),("이것도 *소용없습니다*",1.98),("고리가 커지면",3.14),("그만큼 *더 빨라야*",3.90),("넘거든요",4.94),("결과는",5.74),("똑같이 *여섯 배!*",6.14)],
[("*느려도* 안 되고",0),("*커져도* 안 되고",.86),("범인은",1.90),("*속도*도 *크기*도",2.54),("아니었습니다",3.30),("*동그라미*였죠!",4.32)],
[("*6년 뒤*",0),("동그란 고리를",.56),("만들던 *발명가*가",1.40),("*동그라미*를",2.54),("버립니다",3.18),("*빠른 아래쪽*은",3.84),("*크고* 완만하게",4.56),("*느려지는 위쪽*은",5.54),("*작고* 둥글게!",6.54)],
[("*거꾸로* 매달린",0),("*물방울*이 됩니다",.96),("힘도 *한꺼번에*",2.0),("덮치지 않고",2.82),("*절반* 가까이",3.40),("줄어들죠",4.24)],
[("그런데 이번엔",0),("*타는 사람*이",.92),("*없었습니다!*",1.64),("한 번에",2.52),("*작은 차* 한 대뿐",3.00),("오히려",4.08),("돈 내고 *구경하는*",4.50),("자리까지",5.66),("생겼거든요",6.16)],
[("결국 고리는",0),("놀이공원에서",.74),("*사라집니다*",1.62)],
[("그리고 *1976년*",0),("*물방울* 고리가",1.58),("*긴 열차*를 태우고",2.62),("*돌아옵니다!*",3.68)],
[("*고속도로* 굽은 길도",0),("비슷합니다",1.18),("처음엔 *완만*하다가",2.14),("*조금씩* 더 꺾이죠",3.08),("그래서 *핸들*을",4.44),("*천천히* 돌려도",5.08),("되는 겁니다",6.08)],
[("다음에 *롤러코스터*를",0),("보면",1.10),("고리를 *한번*",1.34),("올려다보세요",2.16),("*위로* 갈수록",3.22),("*작아집니다*",4.04)],
[("*동그라미*를",0),("버린 덕분에",.62),("*웃으면서*",1.38),("내릴 수 있습니다",1.96)]]
PUN=[(0,.92),(1,1.80),(2,2.92),(3,4.12),(4,.02),(5,3.18),(5,4.40),(6,2.54),(8,6.60),(9,4.32),(11,3.42),(13,1.64),(14,2.66),(16,4.06)]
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
    s(A(2,.1),A(2,4.7),"코니아일랜드 · 플립 플랩 · 높이 약 7.6미터");s(A(5,3.72),A(6,-.1),"화살표는 몸을 누르는 힘");s(A(7,1.8),A(8,-.1),"마찰을 빼고 직접 계산한 값");s(A(10,.1),A(10,4.2),"1901년 프레스콧의 특허 · 이해를 돕는 그림");s(A(11,2.1),A(12,-.1),"마찰을 빼고 직접 계산한 값");s(A(12,.1),A(12,3.9),"루프 더 루프 · 코니아일랜드");s(A(14,1.9),A(14,4.5),"그레이트 아메리칸 레볼루션");C[-1]["y"]=790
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
        if i and E.PL[i][1] not in("꺾임","박힘","힘","똑같이","모양"): swell(c-.22,c+.03,250,1500,.09);boom(c,.36)
    def roll(a,b,g=.2,r=15,f=260,up=0):      # 쇠길 위를 구르는 소리: 낮은 울림 + 이음매를 지나는 딱딱 소리
        wind(a,b,70,360,g);wind(a,b,500,1700,g*.22);c=a;k=0
        while c<b-.04: tick(c,g*.30,f*(1+.2*(k%2)),-.3+.6*((c-a)/max(b-a,.1)));q=(c-a)/max(b-a,.1);c+=1/(r*(1+up*q));k+=1
    def chain(a,b,g=.09):
        c=a
        while c<b: tick(c,g,420);c+=.115
    def scratch(a,b,g=.16): m=int((b-a)*SR);q=np.linspace(0,1,m);put(N(bp(nz(m),1200,3800))*np.sin(np.pi*q)**.5*(.7+.3*np.sin(q*(b-a)*70)),a,g)
    a,b=S["고리"];roll(a,b,.12,16);wind(a,b,140,700,.10);bell(A(0,.92),.07,392)
    a,b=S["변신"];creak(a+.15,.10,120,.55);creak(a+.55,.10,150,.5);swell(a,b,100,700,.20);a,b=S["꺾임"];c=A(1,1.80);roll(a,c,.26,18);boom(c,.95,46,1.);puff(c,.40,300,2200,16,.4);creak(c+.05,.14,200,.5);roll(c,b,.20,14)
    a,b=S["옛공원"];wind(a,b,120,600,.13);chain(a+.2,b);[bell(a+.3+k*.42,.030,f,1.) for k,f in enumerate((392,494,587,494,659,587))];a,b=S["거꾸로"];roll(a,b,.24,17);wind(a,b,200,1200,.22,2.);boom(A(2,2.92),.5)
    a,b=S["언덕"];roll(a,b,.28,11,240,1.2);swell(a,b,150,1300,.34,1.5);a,b=S["박힘"];c=A(3,4.10);roll(a,c,.26,19);swell(a,c,120,900,.24,2.);boom(c,1.,44,1.1);puff(c,.45,260,2000,15,.4);creak(c+.04,.15,190,.6);creak(c+.35,.08,150,.4);roll(c,b,.18,13)
    a,b=S["아픈손님"];wind(a,b,120,500,.11);[puff(a+.12+k*.37,.13,150,900,26,.2,(-.3,.3)[k%2]) for k in range(4)];boom(A(4,.02),.35);boom(A(4,.90),.35);a,b=S["빈차"];wind(a,b,110,420,.15);creak(a+.6,.06,110,.6);creak(a+1.6,.05,95,.7)
    a,b=S["왜"];roll(a,A(5,2.95),.16,13);c=A(5,3.18);boom(c,.8,50,.8);creak(c,.10,190,.4);roll(c,b,.18,13);a,b=S["힘"];swell(a,A(5,4.40),70,420,.26,1.6);boom(A(5,4.40),.85,44,1.)
    a,b=S["느림"];roll(a,A(6,2.2),.17,13,220,-.6);creak(A(6,2.0),.07,120,.5);c=A(6,2.54);puff(c,.3,200,1400,12,.4);swell(c,c+.95,140,1000,.22,1.4);boom(c+.98,.8,48,.9)
    a,b=S["여섯배"];roll(a,b,.12,9)
    for k in range(5): c=A(7,1.70)+(A(7,3.20)-A(7,1.70))*((.30+k*.085+.055-.28)/.42);boom(c,.42+.09*k,64-4*k,.5);tick(c,.10,380-30*k)
    a,b=S["커짐"];roll(a,b,.13,12);swell(A(8,.45),A(8,1.9),80,600,.24,1.2);swell(A(8,3.2),A(8,5.2),70,600,.28,1.3);creak(A(8,.9),.07,110,.6);creak(A(8,3.7),.07,90,.7);a,b=S["똑같이"];c=A(8,6.18);roll(a,c,.26,20);boom(c,.8,46,.8);creak(c,.12,190,.4);boom(A(8,6.60),1.,42,1.1)
    a,b=S["둘실패"];roll(a,b,.13,12);boom(A(9,.44),.45);boom(A(9,1.44),.5);a,b=S["범인"];c=A(9,4.30);wind(a,c-.15,50,240,.20);swell(a+.6,c-.10,60,500,.34,2.)
    puff(c,.9,300,3000,8,1.);boom(c,1.,46,1.1)
    for k in range(16): tick(c+.55+rg.uniform(0,.55),.10,rg.uniform(500,1100),rg.uniform(-.7,.7))
    a,b=S["도면"];wind(a,b,90,340,.08);scratch(a+.05,a+1.9,.13);scratch(A(10,2.50),A(10,2.82),.26);scratch(A(10,2.92),A(10,3.25),.26);boom(A(10,3.2),.45);scratch(A(10,3.42),A(10,4.2),.18);a,b=S["모양"];roll(a,b,.13,13);swell(a,a+1.1,120,700,.14);bell(A(10,4.60),.08,294,1.8);bell(A(10,6.10),.09,587,1.8)
    a,b=S["물방울"];wind(a,b,70,360,.14);q=T_(.5);put(np.sin(2*np.pi*np.cumsum(420+900*q/.5)/SR)*np.exp(-q*9)*np.minimum(1,q*60),A(11,.98),.16);boom(A(11,2.10),.5);boom(A(11,3.42),.75);bell(A(11,3.42),.11,587,2.);bell(A(11,3.54),.07,880,1.8)
    a,b=S["한대뿐"];roll(a,b,.15,12);wind(a,b,110,420,.12);creak(a+2.6,.04,100,.6);a,b=S["구경"];roll(a,b,.12,13);wind(a,b,250,900,.12,.47);wind(a,b,500,1500,.07,.31,1.);[puff(A(12,5.2)+k*.13,.09,700,1900,12,.3,rg.uniform(-.8,.8)) for k in range(12)]
    a,b=S["꺼짐"];wind(a,b,70,320,.15)
    for k in range(14): c=a+(b-a)*(.12+.70*k/14);tick(c,.13,340-9*k,rg.uniform(-.5,.5));boom(c,.10,70,.2)
    a,b=S["돌아옴"];roll(a,b,.17,22,250,.4);swell(a,A(14,.9),90,700,.22,1.5);boom(a+.05,.9,44,1.);wind(a+.4,b,140,800,.15,2.6);[bell(a+.1+k*.10,.05,f,1.4) for k,f in enumerate((294,392,494,587))]
    a,b=S["굽은길"];wind(a,b,60,420,.24);wind(a,b,300,1000,.07,3.1);a,b=S["핸들"];wind(a,b,55,300,.28);creak(a+.7,.02,80,.6);tick(a+.5,.05,900);tick(a+1.0,.05,900);tick(a+1.5,.05,900)
    a,b=S["올려다봄"];roll(a,b,.13,13);wind(a,b,140,700,.12);bell(A(16,4.04),.10,784,2.);a,b=S["끝"];roll(a,b,.12,14);wind(a,DUR,90,450,.13);bell(A(17,1.40),.10,587,2.6);bell(A(17,2.0),.08,440,2.6);bell(A(17,2.1),.06,880,2.4);[puff(a+.6+k*.21,.07,700,1900,12,.3,rg.uniform(-.8,.8)) for k in range(14)]
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];z=(A(10,4.1),A(12,-.2),A(14,-.1))
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if z[0]<q<z[1] or q>z[2] else ch)[int(q/2.0)%4]),2.0);B=A(9,4.28);hush=1-.90*np.clip((t-(B-.20))/.05,0,1)*(t<B)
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
