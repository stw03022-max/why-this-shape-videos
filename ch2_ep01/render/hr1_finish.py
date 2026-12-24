"""'잘못 고르면' 1편 마무리. python hr1_finish.py sound 목소리폴더 나올.wav | caps 나올.json | rew 그림폴더 | seg 그림폴더 시작 끝 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import hr1_film as E,ep3_finish as F;A,Z_=E.A,E.Z_;FPS=24;DUR=E.NF/FPS
CAP=[[("눈을 떴는데 *교실*입니다",0),("*무릎까지* 물이 찼고",1.52),("*창밖*은",2.68),("*바닷속*입니다",3.26)],
[("*칠판*에 글이 있습니다",0),("벨이 울리면 *물이 빨라진다*",1.62)],
[("나가는 문은…",0)],
[("여기서 *끊겼습니다*",0)],
[("그때",0),("*벨*이 울립니다!",.28)],
[("문은 *두 개*",0),("*1번* 앞문",.88),("*2번*",2.08),("*물방울*이 떨어지는",2.42),("*천장 문*",3.42)],
[("*1번*을 열자",0),("문이 *터지듯* 열립니다",.72)],
[("문 너머는",0),("*바다*였습니다",.62)],
[("*힌트*는",0),("떠 있던 *시험지*였죠",.54),("전부 *앞문*에서",1.98),("*멀어지고* 있었습니다",2.80)],
[("물이 그 *문틈*으로",0),("*들어오고* 있었거든요",1.00)],
[("*2번* 천장 문으로 올라가면",0),("*지하철*입니다",1.48)],
[("또 문이 *두 개*",0),("*1번*",1.08),("*불 켜진* 승강장",1.40),("*2번*",2.50),("*캄캄한* 옆 칸",2.90)],
[("*손잡이*를 잘 보세요",0)],
[("*몇 번*으로 갈까요?",0)]]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(Z_(i)+.35,(E.T0[i+1]-.04) if i<13 else DUR)
        if i==13: e=DUR
        for k,(x,t) in enumerate(q): C.append(dict(t=[round(max(0,A(i,t)-.03) if (i or k) else 0,3),round(A(i,q[k+1][1])-.03 if k<len(q)-1 else e,3)],pos="top",ko=x,en="-"))
    s=lambda a,b,x:C.append(dict(t=[round(a,2),round(b,2)],pos="top",y=402,ko=x,en="-",small=True))
    s(E.T0[13],DUR,"1번 불 켜진 승강장 · 2번 캄캄한 옆 칸");return C
def sound(vd,out):
    import soundfile as sf,mix,foley as Y;from scipy.signal import resample_poly,sosfiltfilt,butter
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(11);x=np.zeros((n,2));v=np.zeros(n);tr=np.zeros((n,2));dp=np.zeros((n,2));TT=[];cut=[c/FPS for c in E.CUT];S={p[1]:(cut[i],cut[i+1]) for i,p in enumerate(E.PL)}
    for i in range(14):
        w,sr=sf.read(f"{vd}/v{i}.wav");w=w if w.ndim==1 else w.mean(1);assert abs(len(w)/sr-E.D[i])<.02,i
        if sr!=SR: w=resample_poly(w,SR,sr)
        j=int(E.T0[i]*SR);v[j:j+len(w)]+=w[:n-j];TT.append((E.T0[i],E.T0[i]+len(w)/SR))
    v*=.9/np.abs(v).max();key=np.zeros((n,2))
    def put(a,at,g=1.,pan=0.,wet=.25,rt=1.15,bus=None,bright=5200):
        """소리 하나를 방 울림과 함께 놓는다"""
        b=x if bus is None else bus;y=Y.room(a,rg,rt,wet,pan,bright);j=int(at*SR);y=y[-j:] if j<0 else y;j=max(0,j);m=min(len(y),n-j)
        if m>0: b[j:j+m]+=y[:m]*g
    def env(a,b,fi=.15,fo=.2): m=int((b-a)*SR);q=np.arange(m)/SR;return np.minimum(1,np.minimum(q/fi,(q[-1]-q)/fo))
    def fit(a,m): return a[:m] if len(a)>=m else np.r_[a,np.zeros(m-len(a))]
    def layer(a,b,s,g,wet=.12,pan=0.,fi=.15,fo=.25,rt=.9,bright=5200): e=env(a,b,fi,fo);put(fit(s,len(e))*e,a,g,pan,wet,rt,None,bright)
    W=lambda f:np.sqrt((3.04-f)/4.9)      # 물방울이 떨어지는 시간
    a0,a1=0,E.SINK;R0=rg.normal(0,1,int((a1)*SR))
    layer(0,a1,Y.N(Y.lp(R0,95,3))*(.7+.3*Y.drift(rg,len(R0),.8)),.07,.05,0,.05,.05)                                                  # 물에 눌린 방의 낮은 웅웅거림
    layer(0,E.RING,Y.flow(rg,E.RING+.1,lambda q:0*q+500,.0008,.0060,.30,.10),.085,.35,.45,.1,.2)                                       # 앞문 쪽에서 새는 물(오른쪽)
    # 물방울: 화면 속 방울이 물에 닿는 때
    for ph,g,p,r in((0.,1.,.1,.0024),(.52,.45,.3,.0017),(.80,.35,-.1,.0020)):
        for wz,a,b in((.58,0,S["차오름"][0]),(.80,S["차오름"][1],E.BURST-.3)):
            c=W(wz)-ph
            while c<b:
                if c>a: k=2.6 if S["천장"][0]<c<S["천장"][1] else .85 if c>S["앞문"][0] or c<2.4 else .55;put(Y.drip(rg,r*rg.uniform(.9,1.12)),c,.30*g*k,p,.55,1.7,dp)
                c+=1.15
    put(Y.splash(rg,.9,.8),0.,.42,0,.3);put(Y.slosh(rg,1.0),.12,.30,-.2);put(Y.slosh(rg,.9,.8),1.42,.17,.2);put(Y.slosh(rg,1.0,.9),2.62,.24,-.3)
    put(Y.lp(Y.whale(rg,3.0,150),900),A(0,2.62),.10,-.7,.75,2.6)
    a,b=S["칠판"];[put(Y.slosh(rg,.80,.9),a-.20+k*.72,.40*(1-.06*k),(-.25,.25)[k%2],.3) for k in range(5)]
    a,b=S["끊긴글"];put(Y.lp(Y.creak(rg,1.0,62,.3),1600),A(3,.75),.13,.5,.6,1.8)
    # 종: 말하기 전에 먼저 울리고, 말이 끝나면 다시 크게 들린다
    a=E.RING;L=S["차오름"][1]-a-.12;put(Y.bell(rg,L),a,1.05,.35,.32,1.5,key,7800);put(Y.thud(rg,58,.5,.6),a,.35)
    a,b=S["차오름"];a-=.75;m=b-a+.5;layer(a,b+.5,Y.flow(rg,m,lambda q:900+5200*np.clip(q/m,0,1),.0006,.0075,.50,.30),.55,.2,.35,.7,.6);layer(a,b+.3,Y.N(Y.lp(rg.normal(0,1,int((m)*SR)),130,2)),.34,.1,0,.6,.4);[put(Y.splash(rg,.8,.8),a+k,.25,p) for k,p in((.85,-.6),(1.25,.4),(1.62,-.2))]
    a,b=S["앞문"][0],E.BURST-.05;layer(a,b,Y.flow(rg,b-a,lambda q:0*q+2300,.0006,.0070,.40,.10),.13,.25,.55,.2,.05);put(Y.creak(rg,.9,74,.25),A(5,1.18),.15,.5,.45);[put(Y.slosh(rg,.8,.8),q,.16,p) for q,p in((A(5,.35),.2),(A(5,2.12),-.3))]
    # 문: 다가감 → 손잡이 → 버티는 소리 → 아주 짧은 고요 → 터짐
    a=S["터짐"][0];[put(Y.slosh(rg,.75),a+k,.26,.15) for k in(.10,.72)];B=E.BURST;c=Y.metal(rg,900,.12,4.);put(c,B-.62,.20,.3,.3);put(c,B-.50,.14,.3,.3);put(Y.creak(rg,.95,58,1.1),B-1.02,.62,.35,.35);put(Y.creak(rg,.6,120,.9),B-.66,.28,.35,.35);layer(B-.95,B-.04,Y.N(Y.lp(rg.normal(0,1,SR),75,2))*np.linspace(0,1,SR)**2,.55,.1,0,.05,.02)
    q=Y.room(Y.burst(rg,2.3),rg,1.2,.22,.15);q2=Y.room(Y.burst(np.random.default_rng(4),2.3),rg,1.2,.22,-.35);m=min(len(q),len(q2));q=q[:m]+.55*q2[:m];k=int((E.SINK-B)*SR);w=np.clip((np.arange(m)-k)/(.05*SR),0,1)[:,None];lo=np.stack([Y.lp(q[:,c],330,3) for c in(0,1)],1);q=q*(1-w)+lo*w*1.25*np.exp(-np.maximum(0,np.arange(m)-k)/SR*1.1)[:,None];j=int(B*SR);m=min(m,n-j);key[j:j+m]+=q[:m]*.92
    # 물속: 먹먹함, 꾸르륵, 가까워진 고래
    a,b=S["물속"];layer(a,b,Y.glug(rg,b-a+.1,13),.62,.12,-.1,.04,.12,.7,1200);layer(a+.15,b,Y.glug(np.random.default_rng(8),b-a,7,(.008,.022)),.42,.1,.4,.1,.12,.7,900);layer(a,b,Y.N(Y.lp(rg.normal(0,1,int((b-a)*SR)),85,3)),.55,.05,0,.05,.12);put(Y.lp(Y.whale(rg,2.4,120),700),a+.45,.50,.4,.7,2.2);[put(Y.lp(Y.thud(rg,48,.3,.1),160),a+.35+k,.55,0,.05) for k in(0,.24,.86,1.10,1.72)]
    # 되감기: 방금 소리를 거꾸로 빠르게
    a,b=S["되감기"];j=int((B-.1)*SR);z=(key+x)[j:int(a*SR)][::-1];q=np.linspace(0,1,int((b-a)*SR))**.8*(len(z)-1);z=np.stack([np.interp(q,np.arange(len(z)),z[:,c]) for c in(0,1)],1);j=int(a*SR);x[int((a)*SR):int((a+2.5)*SR)]*=0;key[int(a*SR):int((a+2.5)*SR)]*=0;x[j:j+len(z)]+=z/np.abs(z).max()*.42;f=np.linspace(300,1500,len(z));x[j:j+len(z)]+=(np.sin(2*np.pi*np.cumsum(f)/SR)*.05*np.linspace(0,1,len(z)))[:,None];put(Y.thud(rg,60,.5,.5),b,.40)
    # 힌트: 잔잔한 물, 종이가 밀리는 소리, 화살표가 뻗는 소리
    a,b=S["시험지"];layer(a,b+.1,Y.flow(rg,b-a+.1,lambda q:0*q+650,.0008,.0060,.28,.10),.12,.35,.4,.1,.1);[put(Y.drip(rg,r),a+k,.20,p,.55,1.7) for k,p,r in((.5,-.3,.0021),(1.65,.4,.0017),(2.9,-.1,.0024),(3.7,.3,.0018))]
    m=int(.75*SR);q=np.arange(m)/SR;put(Y.N(Y.bp(rg.normal(0,1,m),900,5200))*np.sin(np.pi*q/.75)**2,a+1.60,.12,.2,.3);[put(Y.modal([f,f*2.01,f*3.02],(1,.3,.1),(4,7,10),1.2,rg,.004),A(8,2.72)+k*.09,.07,0,.4) for k,f in enumerate((392,587))]
    a,b=S["문틈"];s=Y.flow(rg,b-a+.1,lambda q:0*q+5200,.0006,.0090,.75,.35);layer(a,b,Y.lp(s,4200,1),.62,.10,.2,.04,.08,.6,5000);layer(a,b,Y.glug(rg,b-a+.1,13,(.003,.010)),.46,.1,-.2,.05,.08,.7,1400);put(Y.splash(rg,1.,.6),a-.03,.30)
    # 사다리
    a,b=S["오름"];put(Y.splash(rg,1.1,1.),a-.04,.36,.1);layer(a,b,Y.flow(rg,b-a+.1,lambda q:0*q+1600,.0007,.0070,.35,.2),.15,.3,.2,.05,.1);[put(Y.clank(rg),a+k,g*1.1,p,.25,1.1) for k,f,g,p in((.10,205,.34,.1),(.42,262,.22,-.1),(.74,198,.34,.1),(1.06,255,.22,-.1),(1.30,205,.25,0))];[put(Y.drip(rg,.0018),a+k,.40,p,.5,1.5,dp) for k,p in((.3,.3),(.62,-.2),(.95,.1),(1.2,.4))]
    # 지하철: 달리는 소리(점점 빨라짐), 고리 달그락, 몸에서 떨어지는 물
    a=S["솟음"][0];L=DUR-a;s=Y.train(rg,L+.1);e=env(a,DUR,.35,.02);s2=Y.train(np.random.default_rng(21),L+.1);y=np.stack([s,.8*s+.2*s2],1)[:len(e)]*e[:,None];j=int(a*SR);m=min(len(y),n-j);tr[j:j+m]+=y[:m]*.50;put(Y.thud(rg,85,.25,.9),a+.12,.40);put(Y.thud(rg,80,.25,.9),a+.62,.32);put(Y.metal(rg,150,.6,1.6),a+.14,.07,0,.2,.5)
    c=a+.9
    while c<DUR-.1: put(Y.metal(rg,rg.uniform(1500,2300),.10,5.),c,.014*rg.uniform(.5,1.2)*(2.5 if S["손잡이"][0]<c<S["손잡이"][1] else 1),rg.uniform(-.7,.7),.15,.4);c+=rg.uniform(.12,.34)
    [put(Y.lp(Y.drip(rg,.0014),3500),a+k,.10,p,.12,.4) for k,p in((.9,.2),(1.4,-.2),(2.3,.1),(3.4,-.1))];put(Y.lp(Y.creak(rg,.8,88,.3),2200),S["손잡이"][0]+.1,.05,-.3,.2,.5);put(Y.lp(Y.creak(rg,.7,80,.3),2200),S["끝"][0]+.9,.05,.3,.2,.5)
    q=np.arange(int(1.5*SR))/SR;put(Y.N(Y.lp(rg.normal(0,1,len(q)),140,2))*(q/1.5)**2,DUR-1.5,.14,0,.05)                              # 끝으로 갈수록 빨라지는 느낌
    dr=mix.bed(n,SR,lambda q:(55,82.4,110,116.5) if q<S["솟음"][0] else (49,73.4,98,103.8),2.6);x+=(dr*np.where(t<S['솟음'][0],.030,.008))[:,None]
    # 말하는 동안 효과음을 물리고, 말소리 자리(1~4kHz)를 비운다. 종과 터짐(key)은 덜 물린다
    k_=int(.09*SR);m=mix.mask(n,SR,TT);w=np.hanning(k_);m=np.clip(np.convolve(m,w/w.sum(),"same"),0,1);ref=np.sqrt((v[m>.5]**2).mean())
    def duck(b,talk,free,dip):
        r=mix.rms(b.mean(1),SR,.25);cap=ref*10**(-(talk*m+free*(1-m))/20);g=np.minimum(1,cap/r);w=np.hanning(int(.05*SR));g=np.convolve(g,w/w.sum(),"same");s=sosfiltfilt(butter(2,[900,4400],"bandstop",fs=SR,output="sos"),b,axis=0);return (b*(1-m*dip)[:,None]+s*(m*dip)[:,None])*g[:,None]
    if os.environ.get('RAW'): np.save(out[:-4]+'_raw.npy',(x+key+tr).astype('f4'))
    x=duck(x,20.5,4.,.965);key=duck(key,23.5,-3.,.97);tr=duck(tr,20.,7.,.6);dp=duck(dp,19.,8.,.94);bg=x+key+tr+dp;y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.06)[:,None]
    sf.write(out[:-4]+"_bg.wav",bg/max(1,np.abs(bg).max()),SR);sf.write(out[:-4]+"_vo.wav",v,SR);y/=ref*10;I=0
    for _ in range(3):      # -14 LUFS 로 맞추고, 튀는 봉우리는 둥글게
        z=np.tanh(y*1.0/.92)*.92;sf.write(out,z,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("Summary")[1];I=float(r.split("I:")[1].split()[0]);y*=10**((-14.-I)/20)
    print("소리",round(n/SR,2),"크기",I,"봉우리",r.split("Peak:")[1].split()[0],mix.report(bg.mean(1),v,TT,SR))
def rewind(d):
    """되감기 장을 앞서 구운 장에서 뽑는다"""
    import shutil
    for f in range(E.CUT[9],E.CUT[10]): shutil.copy(f"{d}/{E.rew(f):05d}.png",f"{d}/{f:05d}.png")
PUN=[(5,.90),(5,2.10),(10,1.50),(11,1.10),(11,2.52)]
def move(a,f):
    from PIL import Image;t=f/FPS;n,u,i=E.at(f);H,W=a.shape[:2];z=1.
    for k,o in PUN:
        d=t-A(k,o)
        if 0<=d<1.2: z+=.045*min(1,d/.06)*np.exp(-d*4.2)
    if n=="물속":      # 물속 일렁임과 가라앉으며 어두워짐
        y=np.arange(H);s=(5*np.sin(y/47+t*5.2)+3*np.sin(y/19-t*7)).astype(int);a=a[y[:,None],(np.arange(W)[None]+s[:,None])%W];k=np.clip((t-E.REW+.75)/.65,0,1);a=(a*(1-.86*k**1.5)).astype("u1");z=max(z,1.025)
    if n=="되감기":    # 테이프 되감는 줄과 색 어긋남
        g=np.random.default_rng(f);a=a.copy();a[...,0]=np.roll(a[...,0],9,1);a[...,2]=np.roll(a[...,2],-9,1)
        for _ in range(5): y=g.integers(0,H-60);h=g.integers(8,46);a[y:y+h]=np.clip(np.roll(a[y:y+h],g.integers(-60,60),1)*1.2+26,0,255)
        a[::4]=(a[::4]*.72).astype("u1");z=1.02
    I=Image.fromarray(a);w,h=W/z,H/z;I=I.resize((1080,1920),Image.LANCZOS,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
    if t>=E.T0[13]:   # 작은 글씨 뒤를 살짝 어둡게
        y=np.arange(1920);m=1-.55*np.clip(1-np.abs(y-365)/150,0,1)**.6*min(1,(t-E.T0[13])/.15);I=Image.fromarray((np.asarray(I)*m[:,None,None]).astype('u1'))
    if t<1.5:         # 눈꺼풀: 반쯤 뜬 눈이 열리고 한 번 깜빡인다
        k=np.interp(t,[0,.10,.42,.80,.88,.98,1.2],[.46,.50,1.02,1.05,.30,1.1,1.6]);yy,xx=np.mgrid[0:1920,0:1080].astype("f4");d=np.abs(yy-960)/960-(k-.16*((xx-540)/540)**2);m=np.clip(1-d/.10,0,1)[...,None];I=Image.fromarray((np.asarray(I)*m).astype("u1"))
    return np.asarray(I)
def seg(d,a,b,o):
    from PIL import Image;import burst_finish,fastgrade;burst_finish.grade=fastgrade.grade
    a,b=int(a),int(b);p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-threads","1","-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p",o],stdin=sp.PIPE)
    for f in range(a,b): p.stdin.write(F.finish((f,np.asarray(Image.open(f"{d}/{f:05d}.png").convert("RGB")))))
    p.stdin.close();p.wait();print(a,b,"완료")
def conti(d,wav,out):
    import ep6b_finish as G;G.E,G.captions,G.DUR=E,captions,DUR;G.conti(d,wav,out)
if __name__=="__main__":
    m,*a=sys.argv[1:];F.E,F.A,F.CAP,F.captions,F.DUR,F.PUN,F.move=E,A,CAP,captions,DUR,PUN,move
    if m=="caps": import shorts;C=captions();json.dump(C,open(a[0],"w"),ensure_ascii=False,indent=0);shorts.check(C,("ko",))
    else: dict(sound=sound,rew=rewind,seg=seg,conti=conti)[m](*a)
