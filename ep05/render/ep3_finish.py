"""비행기 창문 편 마무리. python ep3_finish.py sound 목소리폴더 나올.wav | caps 나올.json | unpack 조각폴더 그림폴더 | film 그림폴더 물속그림폴더 소리.wav 나올.mp4"""
import sys,os,json,glob,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import ep3_film as E;A=E.A;FPS=24;DUR=E.NF/FPS
# 자막: 목소리 그대로. (글, 그 문장 안에서 시작하는 시각)
CAP=[[("비행기 창문엔",0),("*모서리*가",.8),("하나도 없습니다",1.28),("그런데 처음엔",2.3),("*네모*났습니다",3.15)],
[("세계 첫 제트 여객기",0),("*코멧*입니다",1.36),("높이 나는 비행기는",2.34),("숨 쉴 공기를",3.28),("안에 *꽉* 채우거든요",4.0),("그래서",5.36),("하늘에 오를 때마다",5.6),("몸통이",6.6),("*풍선처럼* 부풀죠",7.28)],
[("그런데 *1954년* 1월",0),("코멧 한 대가",1.66),("하늘에서",2.44),("*부서집니다*",2.82)],
[("그럼 의심 가는 데를",0),("*싹* 고치면 되잖아요?",1.0),("고쳤습니다",2.44),("그런데 다시 난 지",3.2),("*16일 만*에",3.94),("또 *부서집니다!*",4.70)],
[("그럼 튼튼한지",0),("*시험*부터 했어야죠?",.76),("했습니다",1.82),("만 번만 버티면 되는데",2.48),("*만 6천 번*을",3.5),("버텼거든요",4.38)],
[("고쳐도 부서지고",0),("시험은 멀쩡하고",.8),("앞뒤가 *꽉* 막힌 겁니다",1.88)],
[("그래서 조사관들은",0),("비행기를 *통째로*",.9),("*물에* 담가 버립니다!",2.14)],
[("공기로 부풀리면",0),("터질 때 *폭발*하지만",.74),("*물*은",1.98),("그냥 찢어지고",2.58),("끝나거든요",3.34)],
[("물을 밀어 넣었다가",0),("뺍니다",.98),("이게 *비행 한 번*입니다",1.86),("그렇게 모두",3.16),("*3천 번*쯤 됐을 때",3.68)],
[("네모난 창문 *모서리*가",0),("*쩍!*",1.34),("갈라집니다!",1.76)],
[("당기는 힘은",0),("*물살처럼* 흐르거든요",.70),("*둥근 창*은",2.16),("부드럽게 돌아 나가는데",2.76),("*네모난 창*은",3.92),("모서리에서",4.76),("*확* 꺾입니다",5.26),("힘이",6.18),("그 *한 점*에",6.5),("몰리는 거죠",7.12)],
[("그런데 이상하죠",0),("회사 시험에선",.94),("왜 *만 6천 번*이나",1.70),("버텼을까요?",2.78)],
[("그 비행기는 시험 전에",0),("평소 *두 배*로",1.16),("세게 부풀린 적이",2.1),("있었습니다",3.0),("그때 모서리가",3.84),("늘어나면서",4.46),("오히려",5.14),("*단단해진* 겁니다!",5.62)],
[("하필 *그 한 대*로만",0),("시험을 한 거죠",.82)],
[("손님을 태운",0),("*진짜* 비행기는",.62),("*천삼백 번*도",1.46),("못 버텼습니다",2.54)],
[("그래서 모서리를",0),("*아예* 없앱니다",.60),("힘이 몰릴 자리를",1.70),("*지워* 버린 거죠",2.66)],
[("다음에 창가에 앉으면",0),("창문을 따라",1.24),("*손가락*을",2.24),("한번 돌려 보세요",2.90),("어디서도",4.12),("*안 걸립니다*",4.52)],
[("*두 번의 사고*가 남긴",0),("*둥근 선*입니다",1.16)]]
def captions():
    C=[]
    for i,q in enumerate(CAP):
        e=min(A(i,E.D[i])+.35,(E.T0[i+1]-.04) if i<17 else DUR-.5)
        for k,(x,t) in enumerate(q): C.append(dict(t=[round(max(0,A(i,t)-.03) if (i or k) else 0,3),round(A(i,q[k+1][1])-.03 if k<len(q)-1 else e,3)],pos="top",ko=x,en="-"))
    s=lambda a,b,x:C.append(dict(t=[round(a,2),round(b,2)],pos="mid",ko=x,en="-",small=True))
    s(A(1,.1),A(1,3.2),"드 해빌랜드 코멧 · 영국");s(A(1,5.4),A(2,-.1),"부푸는 모습은 크게 과장한 것");s(A(2,.3),A(3,-.1),"781편 · 이탈리아 엘바섬 앞바다");s(A(3,3.5),A(4,-.1),"201편 · 이탈리아 나폴리 앞바다");s(A(8,.1),A(8,3.1),"진짜 비행 횟수까지 더한 숫자");s(A(10,.1),A(10,7.7),"이해를 돕는 그림");s(A(14,1.4),A(14,3.6),"미국 연방항공청(FAA) 자료")
    return C
def sound(vd,out):
    import soundfile as sf,mix,burst_sound as BS;from scipy.signal import butter,sosfilt,resample_poly
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(3);x=np.zeros((n,2));v=np.zeros(n);TT=[]
    N=lambda a:a/(np.abs(a).max()+1e-9);bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),a);nz=lambda m:rg.normal(0,1,m)
    for i in range(18):
        w,sr=sf.read(f"{vd}/v{i}.wav");w=w if w.ndim==1 else w.mean(1)
        if sr!=SR: w=resample_poly(w,SR,sr)
        j=int(E.T0[i]*SR);v[j:j+len(w)]+=w[:n-j];TT.append((E.T0[i],E.T0[i]+len(w)/SR))
    v*=.9/np.abs(v).max()
    def put(a,at,g=1.,pan=0.):
        j=int(at*SR);
        if j<0: a=a[-j:];j=0
        m=min(len(a),n-j)
        if m>0: x[j:j+m,0]+=a[:m]*g*(1-pan*.5);x[j:j+m,1]+=a[:m]*g*(1+pan*.5)
    def boom(at,g=.5,f=44,d=.9): q=np.arange(int(d*SR))/SR;put(np.tanh(1.8*np.sin(2*np.pi*np.cumsum(f+70*np.exp(-q*22))/SR)*np.exp(-q*4.2/d))+.30*N(bp(nz(len(q)),90,900))*np.exp(-q*24),at,g)
    def tick(at,g=.10,f=900,pan=0): q=np.arange(int(.05*SR))/SR;put(np.sin(2*np.pi*f*q)*np.exp(-q*110)+.5*N(bp(nz(len(q)),700,2600))*np.exp(-q*140),at,g,pan)
    def bell(at,g=.1,f=523,d=1.6): q=np.arange(int(d*SR))/SR;put(sum(np.sin(2*np.pi*f*h*q)*a*np.exp(-q*k) for h,a,k in((1,1,3),(2.01,.35,5),(3.02,.12,8)))*np.minimum(1,q*200),at,g)
    def swell(a,b,lo,hi,g,up=1.6): m=int((b-a)*SR);q=np.linspace(0,1,m);[put(N(bp(nz(m),lo,hi))*q**up*np.minimum(1,(1-q)*30),a,g,p) for p in(-.6,.6)]
    def bedn(a,b,lo,hi,g,mod=0): m=int((b-a)*SR);q=np.arange(m)/SR;e=np.minimum(1,np.minimum(q/.25,(q[-1]-q)/.25));[put(N(bp(nz(m),lo,hi))*e*(1+.35*np.sin(q*mod+p)),a,g,p) for p in(-.6,.6)]
    cut=[c/FPS for c in E.CUT[:-1]]
    for i,c in enumerate(cut):          # 장면이 바뀔 때마다 쓸고 지나가는 바람과 낮은 쿵
        if i and E.PL[i][1]!="물속": swell(c-.22,c+.03,250,1500,.09);boom(c,.42)
    for i,o,g in((0,.82,.35),(0,3.2,.65),(1,1.38,.5),(1,4.22,.4),(1,7.3,.55),(2,1.34,.35),(2,2.84,.95),(3,1.02,.4),(3,2.46,.5),(3,3.96,.45),(3,5.0,.95),(4,1.84,.45),(4,2.5,.3),(4,3.52,.6),(4,4.4,.4),(5,.34,.45),(5,1.28,.4),(5,2.42,.7),(6,1.6,.55),(6,2.42,.7),(7,2.0,.35),(8,.32,.35),(8,1.0,.35),(8,2.32,.4),(10,.72,.35),(10,2.78,.3),(10,5.28,.8),(10,6.68,.65),(11,.2,.4),(11,1.9,.5),(11,2.8,.5),(12,1.7,.7),(12,2.46,.4),(12,4.48,.45),(12,5.64,.75),(13,.28,.5),(14,.64,.4),(14,1.48,.8),(14,2.56,.5),(15,.62,.6),(15,2.68,.55),(16,2.26,.3),(16,4.54,.4),(17,.12,.35),(17,1.18,.5)): boom(A(i,o)-.01,g*.8,40 if g>.6 else 48,1.1 if g>.6 else .7)
    S={};[S.setdefault(p[1],(cut[i],(cut+[DUR])[i+1])) for i,p in enumerate(E.PL)]
    a,b=S["창"];bedn(a,b,60,420,.10);q=np.arange(int(.5*SR))/SR;put(N(bp(nz(len(q)),120,700))*np.sin(np.pi*q/.5),A(0,2.9),.18)
    a,b=S["비행"];bedn(a-.2,b+.1,70,600,.26);[put(np.sin(2*np.pi*f*np.arange(int((b-a)*SR))/SR)*np.hanning(int((b-a)*SR)),a,.03) for f in(184,277,922)]
    for k in("부풂1",): a,b=S[k];swell(a+.4,b-.2,60,500,.24,1.2)
    a=cut[15];swell(a,a+3.0,60,600,.30,1.4)
    for k,g in(("레이더",0),("레이더2",1)):
        a,b=S[k];c=A(2,2.84) if not g else A(3,5.0);q=a+.1
        while q<c-.1: bell(q,.045,784,.5);q+=.62
        q=np.arange(int(.35*SR))/SR;put(N(bp(nz(len(q)),200,1100))*np.exp(-q*9),c,.16)
    a,b=S["고침"];[(tick(a+(.08+i*.10)*(b-a),.22,520,.4*(-1)**i),bell(a+(.10+i*.10)*(b-a),.05,660+40*i,.5)) for i in range(7)]
    a,b=S["시험장"];bedn(a,b,50,260,.13,7.);c=a+.3
    while c<A(4,4.4): tick(c,.09,700,rg.uniform(-.5,.5));c+=.11 if c<A(4,1.8) else .055
    a,b=S["둘"];bedn(a,b,40,160,.18)
    a,b=S["물채움"];bedn(a,b+.2,150,800,.22,3.);bedn(a,b,50,220,.16)
    a,b=S["풍선"];c=A(7,1.26);q=np.arange(int(.5*SR))/SR;put(N(bp(nz(len(q)),150,2200))*np.exp(-q*26),c,.50);boom(c,.8,52,.8);bedn(c+.7,b,250,850,.12,9.)
    a,b=S["넣고빼기"];m=int((b-a)*SR);q=np.arange(m)/SR;e=.5-.5*np.cos(q/(b-a)*2*np.pi*3);put(N(bp(nz(m),90,700))*e,a,.24,-.3);[tick(a+k*(b-a)/22,.07,640) for k in range(22)]
    a,b=S["물속"];y=BS.make(5.9,50/FPS,82/FPS);j=int(a*SR);m=min(len(y),n-j);x[j:j+m]+=y[:m]*np.minimum(1,np.arange(m)/(.2*SR))[:,None]*.95
    a,b=S["흐름둥근"];bedn(a,b,160,900,.12,2.2);a,b=S["흐름네모"];bedn(a,b,160,900,.13,6.);swell(a,A(10,6.7),50,300,.30);c=A(10,5.3);q=np.arange(int(.6*SR))/SR;put(np.tanh(2*sum(np.sin(2*np.pi*f*q*(1+.1*q)) for f in(138,281,411)))*np.exp(-q*6)*np.minimum(1,q*60),c,.10)
    a,b=S["단단"];[put(np.tanh(2*np.sin(2*np.pi*np.cumsum(f*(1+.25*np.arange(int(.45*SR))/SR))/SR))*np.hanning(int(.45*SR)),a+.4+.38*k,.07) for k,f in enumerate((110,132,150))];bell(A(12,5.64),.13,587,1.4)
    a,b=S["횟수"];[tick(a+1.9*(k/30)**.7,.09,560) for k in range(30)]
    a,b=S["둥글게"];swell(A(15,.62),A(15,1.55),200,1200,.12);bell(A(15,2.72),.11,659,1.6)
    a,b=S["창가"];bedn(a,DUR,60,380,.12);m=int((A(16,4.6)-A(16,1.4))*SR);q=np.linspace(0,1,m);put(N(bp(nz(m),500,1800))*np.sin(np.pi*q)**.5*(.7+.3*np.sin(q*50)),A(16,1.4),.05);bell(A(16,4.54),.10,784,1.8);bell(A(17,1.18),.10,587,2.6);bell(A(17,1.3),.06,880,2.4)
    # 바탕음: 어두운 화음 -> 답 뒤에는 밝은 화음
    ch=[(147,175,220,294),(117,147,175,233),(131,165,196,262),(110,139,165,220)];mj=[(147,185,220,294),(196,247,294,392),(165,196,247,330),(110,165,220,277)];z=A(15,.6)
    mu=mix.bed(n,SR,lambda q:(lambda c:(c[0]/2,*c[1:]))((mj if q>z else ch)[int(q/2.0)%4]),2.0);B=cut[11]+82/FPS;hush=1-.92*np.clip((t-(B-.16))/.05,0,1)*(t<B)
    bg=np.stack([mix.under((x[:,k]*.9+mu*.16)*hush,v,TT,SR,talk=18.6,rest=9.,top=2600) for k in(0,1)],1);y=bg+v[:,None];y*=np.minimum(1,(DUR-t)/.8)[:,None]**.7
    y/=np.abs(y).max();y=np.tanh(y*1.1)/np.tanh(1.1);sf.write(out,y,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;I=float(r.split("Summary")[1].split("I:")[1].split()[0])
    y*=min(10**((-13.8-I)/20),.89/np.abs(y).max());sf.write(out,y,SR);sf.write(out[:-4]+"_bg.wav",bg,SR);sf.write(out[:-4]+"_vo.wav",v,SR);print("소리",round(n/SR,2),mix.report(bg.mean(1),v,TT,SR))
def unpack(parts,out):
    """part_시작_끝.mp4 를 장 번호 그림으로 푼다. 짧은 조각(고친 것)이 나중에 덮어쓴다"""
    from PIL import Image;os.makedirs(out,exist_ok=True)
    def one(p):
        a,b=[int(x) for x in os.path.basename(p)[5:-4].split("_")];N=[f for f in range(a,b) if E.at(f)[0]!="물속"];w,h=map(int,sp.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",p],capture_output=True,text=True).stdout.strip().split(","));q=sp.Popen(["ffmpeg","-v","error","-i",p,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=sp.PIPE)
        for f in N: Image.frombytes("RGB",(w,h),q.stdout.read(w*h*3)).save(f"{out}/{f:05d}.png",compress_level=1)
        assert not q.stdout.read(1),p;print(os.path.basename(p),len(N))
    for p in sorted(glob.glob(parts+"/part_*.mp4"),key=lambda p:-int(p[-9:-4])+int(p[-15:-10])): one(p)
def frames(d,burst):
    from PIL import Image;a=E.CUT[11]
    for f in range(E.NF): yield f,np.asarray(Image.open(f"{burst}/{min(155,f-a):04d}.png" if E.at(f)[0]=="물속" else f"{d}/{f:05d}.png").convert("RGB"))
PUN=[(0,3.2),(1,1.38),(1,7.3),(2,2.84),(3,5.0),(4,3.52),(5,2.42),(6,2.42),(7,1.26),(10,5.28),(10,6.68),(12,1.7),(12,5.64),(14,1.48),(15,2.72),(17,1.18)]
def move(a,f):
    """강조하는 말에서 화면을 살짝 당겼다 놓는다. 위아래 두 칸 장면은 말에 맞춰 칸이 들어온다"""
    from PIL import Image;t=f/FPS;I=Image.fromarray(a);W,H=I.size;n,_,_i=E.at(f);z=1.;dx=dy=0.
    if n=="둘":
        q=t-A(5,0);h=H//2;O=Image.new("RGB",(W,H),(4,6,9));e=lambda x:1-(1-min(1,max(0,x/.22)))**3
        p,k=e(q+.06),e(q-.80);g=1+.05*max(0,q-.2)*.6
        for i,(y,u) in enumerate(((0,p),(h+3,k))):
            c=I.crop((0,y,W,y+h-3));w=W/g;hh=(h-3)/g;c=c.resize((W,h-3),Image.BICUBIC,box=((W-w)/2,(h-3-hh)/2,(W+w)/2,(h-3+hh)/2));m=min(1,max(0,(q-2.40)/.15))
            if m>0: x=np.asarray(c).astype("f4");l=x.mean(2,keepdims=True);c=Image.fromarray((x*(1-.62*m)+l*np.array((.62,.16,.12))*.75*m).clip(0,255).astype("u1"))
            O.paste(c,(int((1-u)*W*(1 if i else -1)),y))
        I=O
    if n=="시험장2":   # 숫자가 자막에 닿지 않게 화면을 서서히 내린다(위쪽은 어두운 벽을 뒤집어 채움)
        k=int(62*min(1,max(0,(t-A(11,0))/2.6)))
        if k: a=np.asarray(I);I=Image.fromarray(np.concatenate([a[1:k+1][::-1],a[:H-k]]))
    for i,o in PUN:
        d=t-A(i,o)
        if 0<=d<1.2: z+=.055*min(1,d/.06)*np.exp(-d*4.2)
    if z>1.0005 or n in("시험장","시험장2","횟수"):
        w,h=W/z,H/z;I=I.resize((1080,1920),Image.LANCZOS,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
    else: I=I.resize((1080,1920),Image.LANCZOS)
    return np.asarray(I)
CI=None
def finish(q):
    global CI
    import shorts;from PIL import Image;from burst_finish import grade
    f,a=q
    if CI is None: CI=[[c,None] for c in captions()]
    A_=grade(move(a,f),f,.006).copy();t=f/FPS
    for q in CI:
        c=q[0];s,e=c["t"]
        if s<=t<e:
            if q[1] is None: im=shorts.draw(c,"ko");ys=np.nonzero(im[...,3].any(1))[0];q[1]=(ys[0],ys[-1]+1,im[ys[0]:ys[-1]+1].copy())
            y0,y1,im=q[1];k=min(1,(t-s)/.10+.55) if s>0 else 1;al=im[...,3:]/255*k;A_[y0:y1]=(A_[y0:y1]*(1-al)+im[...,:3]*al).astype("u1")
        elif t>=e: q[1]=None
    return A_.tobytes()
def film(parts,burst,wav,out):
    from multiprocessing import Pool
    p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-i",wav,"-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",out],stdin=sp.PIPE);k=0
    with Pool(4) as P:
        it=frames(parts,burst)
        while True:
            b=[x for _,x in zip(range(32),it)]
            if not b: break
            for r in P.imap(finish,b): p.stdin.write(r);k+=1
    p.stdin.close();p.wait();print(k,"장")
if __name__=="__main__":
    m,*a=sys.argv[1:]
    if m=="caps": import shorts;C=captions();json.dump(C,open(a[0],"w"),ensure_ascii=False,indent=0);shorts.check(C,("ko",))
    else: dict(sound=sound,film=film,unpack=unpack)[m](*a)
