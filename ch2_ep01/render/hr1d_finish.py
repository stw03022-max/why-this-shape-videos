"""'잘못 고르면' 1편 마무리. python hr1d_finish.py sound 목소리폴더 나올.wav | caps 나올.json | rew 그림폴더 | seg 그림폴더 시작 끝 나올.mp4 | conti 그림폴더 소리.wav 나올.mp4"""
import sys,os,json,subprocess as sp,numpy as np;H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+"/../scripts",H_]
import hr1b_film as E,ep3_finish as F;A,Z_=E.A,E.Z_;FPS=24;DUR=E.NF/FPS
# 해설 없이 주인공 혼잣말만. (장면 시각은 hr1b_film 그대로) 번호, 시작(초), 크기(dB), 자막
S_={p[1]:E.CUT[i]/FPS for i,p in enumerate(E.PL)}
# (파일, 시작, 크기dB, 자막, 숨 섞기 0~1, 떨림 0~1): 뒤로 갈수록 숨이 섞이고 떨린다
LN=[("c0",1.24,-1,"교실에 *왜 물이* 있지?",.12,.1),("c1",3.02,0,"창밖이 *바닷속*이야?",.12,.15),("c2",S_["종이옴"]+.26,-.5,"시험지가 왜 다 *이쪽으로* 오지?",.12,.15),("c3",S_["천장물"]+.72,0,"천장에 *문*이 있어?",.14,.2),("d4",S_["천장물"]+2.60,-1.5,"설마… *위에도* 물인가?",.22,.3),
("d5",S_["칠판"]+.76,-.5,"벨이 울리면… *물이 빨라진다*",.14,.2),("c6",S_["끊긴글"]+.02,-1,"나가는 문은…",.16,.25),("c7",S_["끊긴글"]+1.56,0,"왜 여기서 *끊겼어*?",.16,.3),("d8",S_["쪽지"]+1.10,-1,"저, *저건* 뭐야?",.2,.4),("d9",S_["쪽지"]+2.62,-1.5,"*“여긴 물 없어요… 문 여세요?”*",.24,.45),
("d10",E.KNOCK[2]+1.20,-3,"*누구세요?*",.42,.7),("d11",S_["차오름"]+.05,2,"어떡해! 물이 *빨라졌어!*",.12,.6),("d12",S_["앞문W"]+.02,0,"*1번* 앞문?",.2,.6),("d13",S_["천장"]+.36,.5,"아니면 *2번* 천장?",.2,.6),("d14",S_["두문"]+.40,1.5,"어디로, *어디로* 나가야 돼!",.18,.7)]
# 숨: (이름, 시작, 대사보다 몇 dB)
BR=[("깨어남",.04,-4),("들이킴",S_["천장물"]+2.12,-11),("짧은한숨",S_["칠판"]+.02,-8),("들이킴",S_["끊긴글"]+1.12,-11),("떨숨",S_["쪽지"]+.04,-8),
("숨멈춤",E.KNOCK[0]-.80,-6),("떨숨",E.KNOCK[2]+.12,-6),("헉",E.RING+.16,-1),("헐떡1",E.RING+.76,-4),("헐떡1",S_["차오름"]+1.64,-4),("들이킴",S_["앞문W"]+.80,-8),("들이킴",S_["천장"]+1.36,-7),("끝숨",DUR-1.06,-3)]
CAP=[[(q[3],0)] for q in LN];LD={}
def lens(vd): import soundfile as sf;[LD.__setitem__(q[0],(lambda i:i.frames/i.samplerate)(sf.info(f"{vd}/{q[0]}.wav"))) for q in LN]
lens(os.environ.get("VO",H_+"/../voice_d"))
def captions():
    C=[]
    for i,(k,a,g,x,*_) in enumerate(LN):
        e=min(a+LD[k]+.40,LN[i+1][1]-.05 if i<len(LN)-1 else DUR)
        z=min(c/FPS for c in E.CUT if c/FPS>a+LD[k]-.06);e=min(e,max(z,a+LD[k]))      # 자막이 다음 장면으로 넘어가지 않게
        if i==len(LN)-1: e=DUR
        C.append(dict(t=[round(a-.03,3),round(e,3)],pos="top",ko=x,en="-"))
    C.append(dict(t=[round(LN[-1][1]-.03,2),round(DUR,2)],pos="top",y=402,ko="1번 또는 2번, 댓글로 골라 주세요",en="-",small=True));return C
def sound(vd,out):
    import soundfile as sf,mix,foley as Y;from scipy.signal import resample_poly,sosfiltfilt,butter
    SR=48000;n=int(DUR*SR);t=np.arange(n)/SR;rg=np.random.default_rng(11);x=np.zeros((n,2));v=np.zeros(n);tr=np.zeros((n,2));dp=np.zeros((n,2));TT=[];cut=[c/FPS for c in E.CUT];S={p[1]:(cut[i],cut[i+1]) for i,p in enumerate(E.PL)}
    import librosa
    def scared(w,br,tr_,sd):
        """겁먹은 목소리: 말의 음색을 따라가는 숨(속삭임)을 섞고, 높낮이와 크기를 6~7Hz 로 불규칙하게 떤다"""
        r=np.random.default_rng(sd);M=librosa.stft(w,n_fft=2048,hop_length=480);A_=np.abs(M);from scipy.ndimage import gaussian_filter1d as G_
        en=np.exp(G_(np.log(A_+1e-6),14,axis=0));N_=librosa.stft(r.normal(0,1,len(w)),n_fft=2048,hop_length=480);f=np.linspace(0,24000,1025);W_=en*N_*np.clip((f-350)/900,.0,1.)[:,None];q=librosa.istft(W_,hop_length=480,length=len(w));q*=np.sqrt((w**2).mean()/(q**2).mean());y=(1-.55*br)*w+br*q
        p=np.cumsum(6.6*(1+.5*(Y.drift(r,len(w),2.5)-.5)))/SR;s=np.sin(2*np.pi*p);i=np.arange(len(w))+np.cumsum(.013*tr_*s);return np.interp(i,np.arange(len(w)),y)*(1-.10*tr_*(1+s)/2)
    bs=np.zeros(n);TB=[]
    for i,(k,a_,g,_,br_,te) in enumerate(LN):      # 줄마다 크기를 맞춘 뒤 감정만큼 올리고 내린다. 교실 울림을 조금 섞어 방 안에서 말하는 소리로
        w,sr=sf.read(f"{vd}/{k}.wav");w=w if w.ndim==1 else w.mean(1);w=resample_poly(w,SR,sr) if sr!=SR else w;w=scared(w,br_,te,i)
        e=np.abs(w);w=w/np.sqrt((w[e>e.max()*.1]**2).mean())*10**(g/20);j=int(a_*SR);TT.append((a_,a_+len(w)/SR));r=Y.room(np.r_[w,np.zeros(int(.5*SR))],rg,.75,.13,0,5200).mean(1);r=r/np.sqrt((r[:len(w)]**2).mean())*np.sqrt((w**2).mean());v[j:j+len(r)]+=r[:n-j]
    for k,a_,g in BR:
        w,sr=sf.read(f"{vd}/b_{k}.wav");w=Y.lp(w,5000,1);e=np.abs(w);w=w/np.sqrt((w[e>e.max()*.1]**2).mean())*10**(g/20);nx=min([q[1] for q in LN if q[1]>a_]+[9e9])-a_-.05;c_=int(nx*SR)
        if c_<len(w): w=w[:c_].copy();f_=min(len(w),int(.12*SR));w[-f_:]*=np.linspace(1,0,f_)      # 말하면서 숨 쉬지 않는다
        w=Y.room(np.r_[w,np.zeros(int(.3*SR))],rg,.6,.08,0,7000).mean(1);j=int(a_*SR);m_=min(len(w),n-j);bs[j:j+m_]+=w[:m_];TB.append((a_,min(DUR,a_+m_/SR-.3)))
    bs*=.9/np.abs(v).max()
    v*=.9/np.abs(v).max();key=np.zeros((n,2))
    def put(a,at,g=1.,pan=0.,wet=.25,rt=1.15,bus=None,bright=5200):
        """소리 하나를 방 울림과 함께 놓는다"""
        b=x if bus is None else bus;y=Y.room(a,rg,rt,wet,pan,bright);j=int(at*SR);y=y[-j:] if j<0 else y;j=max(0,j);m=min(len(y),n-j)
        if m>0: b[j:j+m]+=y[:m]*g
    def env(a,b,fi=.15,fo=.2): m=int((b-a)*SR);q=np.arange(m)/SR;return np.minimum(1,np.minimum(q/fi,(q[-1]-q)/fo))
    def fit(a,m): return a[:m] if len(a)>=m else np.r_[a,np.zeros(m-len(a))]
    def layer(a,b,s,g,wet=.12,pan=0.,fi=.15,fo=.25,rt=.9,bright=5200): e=env(a,b,fi,fo);put(fit(s,len(e))*e,a,g,pan,wet,rt,None,bright)
    W=lambda f:np.sqrt((3.04-f)/4.9);n1=lambda s:rg.normal(0,1,int(s*SR));R0=n1(DUR)      # W: 물방울이 떨어지는 시간
    layer(0,DUR,Y.N(Y.lp(R0,95,3))*(.7+.3*Y.drift(rg,len(R0),.8)),.07,.05,0,.05,.05)                                                   # 물에 눌린 방의 낮은 웅웅거림
    layer(0,E.RING,Y.flow(rg,E.RING+.1,lambda q:0*q+500,.0008,.0060,.30,.10),.085,.35,.45,.1,.2)                                       # 앞문 쪽에서 새는 물(오른쪽)
    # 물방울: 화면 속 방울이 물에 닿는 때. 벨이 울린 뒤에도 빠르기와 크기가 그대로다(힌트)
    up=lambda c:any(S[k][0]-.1<c<S[k][1] for k in("천장물","천장그대로","천장"))
    for ph,g,p,r in((0.,1.,.1,.0024),(.52,.45,.3,.0017),(.80,.35,-.1,.0020)):
        for wz,a,b in((.58,0,S["차오름"][0]),(.80,S["차오름"][1],DUR-.3)):
            c=W(wz)-ph
            while c<b:
                if c>a: k=2.6 if up(c) else .35 if S["쪽지"][0]<c<E.RING else .8;put(Y.drip(rg,r*rg.uniform(.9,1.12)),c,.30*g*k,p,.55,1.7,dp)
                c+=1.15
    put(Y.splash(rg,.9,.8),0.,.42,0,.3);put(Y.slosh(rg,1.0),.12,.30,-.2);put(Y.slosh(rg,.9,.8),1.42,.17,.2);put(Y.slosh(rg,1.0,.9),2.62,.24,-.3);put(Y.lp(Y.whale(rg,3.0,150),900),A(0,2.62),.10,-.7,.75,2.6)
    a,b=S["종이옴"];[put(Y.slosh(rg,.70,.9),a+k,.30,p) for k,p in((.05,-.2),(.80,.2),(1.55,-.2))]
    for k in(.35,1.1,1.8): m=int(.5*SR);q=np.arange(m)/SR;put(Y.N(Y.bp(rg.normal(0,1,m),1100,5200))*np.sin(np.pi*q/.5)**2*(.5+.5*Y.drift(rg,m,30)),a+k,.075,.2,.3)                    # 젖은 종이가 스치는 소리
    a,b=S["천장물"];put(Y.slosh(rg,.8),a+.10,.32,-.1);put(Y.lp(Y.creak(rg,1.3,46,.25),1300),Z_(3)-.05,.42,.1,.6,2.0)                       # 위에서 무언가 눌리는 소리
    a,b=S["칠판"];[put(Y.slosh(rg,.80,.9),a-.10+k*.72,.36*(1-.06*k),(-.25,.25)[k%2],.3) for k in range(5)]
    # 쪽지: 문 밑에서 스르륵, 물에 뽁 떠오름, 뒤이어 조용해진다
    a,b=S["쪽지"];m=int(.9*SR);q=np.arange(m)/SR;put(Y.N(Y.bp(rg.normal(0,1,m),700,4200))*np.sin(np.pi*q/.9)**2*(.4+.6*Y.drift(rg,m,24)),a+.10,.22,.45,.3);put(Y.glug(rg,.8,9,(.004,.010)),a+.55,.30,.4,.3);put(Y.slosh(rg,.8),a+1.5,.26,0);put(Y.lp(Y.creak(rg,1.2,40,.2),900),Z_(7)-.1,.30,.5,.6,1.9)
    # 노크: 나무 문을 두드리는 소리(물이 찬 뒤쪽이라 둔하게 울림)
    def knock(g,at): put(Y.wood(np.random.default_rng(3+int(at*10)%5)),at,g,.12,.18,1.3,key,3800)
    for k,g in zip(E.KNOCK,(1.05,.95,1.20)): knock(g,k);put(Y.lp(Y.thud(rg,62,.4,.5),300),k,.18,.12);put(Y.slosh(rg,.5,.7),k+.16,.07,.2)
    for k in(DUR-.98,DUR-.62,DUR-.26): knock(1.25,k)                                                                                     # 마지막에 한 번 더, 더 급하게
    for (k,_),g in zip(DIM,(.16,.20,.26,.24)): put(Y.buzz(rg),k,g,-.2,.3)                                                          # 형광등이 지직거림
    # 종
    a=E.RING;L=S["차오름"][1]-a-.10;put(Y.bell(rg,L),a,1.05,.35,.32,1.5,key,7800);put(Y.thud(rg,58,.5,.6),a,.35)
    a,b=S["차오름"];a-=.75;m=b-a+.5;layer(a,b+.3,Y.flow(rg,m,lambda q:900+5200*np.clip(q/m,0,1),.0006,.0075,.50,.30),.55,.2,.35,.7,.6);layer(a,b+.3,Y.N(Y.lp(n1(m),130,2)),.34,.1,0,.6,.4);[put(Y.splash(rg,.8,.8),a+k,.25,p) for k,p in((.85,-.6),(1.25,.4),(1.62,-.2))]
    a,b=S["천장그대로"][0]-.2,DUR;q_=lambda q:2300+2600*np.clip((q-(S["두문"][0]-a))/2.5,0,1);layer(a,b,Y.flow(rg,b-a,q_,.0006,.0070,.40,.10),.17,.25,.62,.3,.05);[put(Y.slosh(rg,.8,.8),q,.20,p) for q,p in((S["앞문W"][0]+.1,.2),(S["천장"][0]+.1,-.3),(S["두문"][0]+.1,.1))];put(Y.creak(rg,1.0,66,.5),S["앞문W"][0]+.25,.30,.5,.45)
    q=np.arange(int(1.5*SR))/SR;put(Y.N(Y.lp(rg.normal(0,1,len(q)),140,2))*(q/1.5)**2,DUR-1.5,.22,0,.05)                              # 끝으로 갈수록 조여 온다
    dr=mix.bed(n,SR,lambda q:(55,82.4,110,116.5) if q<E.T0[7] else (51.9,77.8,103.8,110),2.6);x+=(dr*np.interp(t,[0,E.T0[7],DUR],[.018,.030,.050]))[:,None]
    # 말하는 동안 효과음을 물리고, 말소리 자리(1~4kHz)를 비운다. 종과 터짐(key)은 덜 물린다
    k_=int(.09*SR);m=mix.mask(n,SR,TT);w=np.hanning(k_);m=np.clip(np.convolve(m,w/w.sum(),"same"),0,1);ref=np.sqrt((v[m>.5]**2).mean())
    mb=mix.mask(n,SR,TB);mb=np.clip(np.convolve(mb,w/w.sum(),'same'),0,1);m0=m;m=np.maximum(m,.45*mb)          # 숨이 들리게 주변 소리를 반쯤 물린다
    def duck(b,talk,free,dip):
        r=mix.rms(b.mean(1),SR,.25);cap=ref*10**(-(talk*m+free*(1-m))/20);g=np.minimum(1,cap/r);w=np.hanning(int(.05*SR));g=np.convolve(g,w/w.sum(),"same");s=sosfiltfilt(butter(2,[900,4400],"bandstop",fs=SR,output="sos"),b,axis=0);return (b*(1-m*dip)[:,None]+s*(m*dip)[:,None])*g[:,None]
    if os.environ.get('RAW'): np.save(out[:-4]+'_raw.npy',(x+key+tr).astype('f4'))
    x=duck(x,20.5,4.,.965);key=duck(key,23.5,-3.,.97);tr=duck(tr,20.,7.,.6);dp=duck(dp,19.,8.,.94);bg=x+key+tr+dp;y=bg+(v+bs)[:,None];y*=np.minimum(1,(DUR-t)/.06)[:,None]
    sf.write(out[:-4]+"_bg.wav",bg/max(1,np.abs(bg).max()),SR);sf.write(out[:-4]+"_vo.wav",v,SR);sf.write(out[:-4]+"_br.wav",bs,SR);y/=ref*10;I=0
    for _ in range(3):      # -14 LUFS 로 맞추고, 튀는 봉우리는 둥글게
        z=np.tanh(y*1.0/.92)*.92;sf.write(out,z,SR);r=sp.run(["ffmpeg","-hide_banner","-i",out,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("Summary")[1];I=float(r.split("I:")[1].split()[0]);y*=10**((-14.-I)/20)
    print("소리",round(n/SR,2),"크기",I,"봉우리",r.split("Peak:")[1].split()[0],mix.report(bg.mean(1),v,TT,SR))
PUN=[(8,0.),(11,0.),(11,.86),(12,.0)]
DIM=[(E.CUT[2]/FPS+.75,.96),(E.CUT[4]/FPS+.05,.92),(E.Z_(8)+.30,.86),(E.KNOCK[2]+.55,.80)]
def move(a,f):
    from PIL import Image;t=f/FPS;n,u,i=E.at(f);H,W=a.shape[:2];z=1.
    for k,o in PUN:
        d=t-A(k,o)
        if 0<=d<1.2: z+=.045*min(1,d/.06)*np.exp(-d*4.2)
    lv,d=1.,9.                               # 힌트가 나올 때마다 형광등이 지직거리고 조금씩 어두워진다
    for x,v in DIM:
        if t>=x: d=t-x;lv0,lv=lv,v
    if d<.30: lv=(lv0 if np.sin(d*95)+np.sin(d*61)>-.2 else lv*.62)
    if lv<1: yy,xx=np.mgrid[-1:1:H*1j,-1:1:W*1j].astype("f4");a=(a*np.clip(lv*(1-(1-lv)*1.1*(xx*xx*.6+yy*yy*.55)),0,1)[...,None]).astype("u1")
    if t>=E.RING and n not in("두문",):     # 벨이 울리면 형광등이 깜빡인다
        q=t-E.RING;k=1-.42*(np.sin(q*37)+np.sin(q*23.3+1)>1.05)*(q<E.CEIL-E.RING);a=(a*k).astype("u1")
    if n=="두문": q=DUR-t;k=1-.55*((q<.95) and (np.sin(q*41)+np.sin(q*17)>.7));a=(a*k).astype("u1")      # 마지막에 불이 나갈 듯 깜빡인다
    I=Image.fromarray(a);w,h=W/z,H/z;I=I.resize((1080,1920),Image.LANCZOS,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
    if t>=LN[-1][1]-.03:   # 작은 글씨 뒤를 살짝 어둡게
        y=np.arange(1920);m=1-.42*np.cos(np.pi/2*np.clip(np.abs(y-365)/260,0,1))**2*min(1,(t-LN[-1][1]+.03)/.15);I=Image.fromarray((np.asarray(I)*m[:,None,None]).astype('u1'))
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
    else: dict(sound=sound,seg=seg,conti=conti)[m](*a)
