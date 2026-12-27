"""새 판 시험 장면(의자가 밧줄을 놓는 곳) 마무리: python fint.py  → ta.wav, 그림이 있으면 clip.mp4"""
import soundfile as sf,numpy as np,json,sys,os,glob,subprocess as sp
w,sr=sf.read("vf/v11.wav");w=w if w.ndim==1 else w.mean(1);h=int(sr*.01);e=np.array([np.abs(w[i*h:i*h+h]).max() for i in range(len(w)//h)])
def quiet(a,b): k=np.arange(int(a*100),int(b*100));return k[np.argmin(np.convolve(e,np.ones(3)/3,"same")[k])]/100
c1,c2=quiet(2.96,3.32),quiet(4.36,4.62);print("쉼 자리",c1,c2,"크기",e[int(c1*100)],e[int(c2*100)]);z=lambda s:np.zeros(int(s*sr));i,j=int(c1*sr),int(c2*sr)
x=np.concatenate([z(.05),w[:i],z(.30),w[i:j],z(.30),w[j:]]);os.makedirs("vt/vf",exist_ok=True);sf.write("vt/vf/v0.wav",x,sr);D=len(x)/sr;json.dump([[0,D]],open("vt/times.json","w"));print("말 길이",D)
s=open("../fin9.py").read();NF=177
a,b=s.index("CAP=[["),s.index("T2=[r[:2]");s=s[:a]+'''CAP=[[("*승강장*에 들어오면",0),("의자가 밧줄을 *놓아 버립니다!*",1.20),("*천천히* 사람을 태우고",3.62),("다시 *꽉* 물고 올라가죠",5.14)]]\n'''+s[b:]
s=s.replace("NF=int((TT[10][1]+1.0)*24)","NF=177").replace("if i<10 else DUR-.10","if i<0 else DUR-.05").replace("range(11)","range(1)");a=s.index("SM=[(0,");s=s[:a]+"SM=[]\n"+s[s.index("def captions"):]
a,b=s.index("    # 1~2 거리"),s.index("    ch=[(147");s=s[:a]+'''    R0=1.95;C_=[77/24,122/24,146/24];wind(0,3.2,250,900,.13);swell(.9,R0,200,1500,.20,1.6)
    m=int((R0+.1)*SR);roll_=N(bp(nz(m),90,420))*(.7+.3*np.sin(np.arange(m)/SR*2*np.pi*9))*env(m,.1,.05);put(roll_,0,.20)      # 밧줄에 매달려 달려오는 울림
    clamp(R0+.04,.9);creak(R0+.02,.10,150,.25);hiss(R0+.05,R0+.6,.10,2.5);wind(R0+.1,C_[1],500,1500,.05);[tick(R0+.35+.23*k,.10,300) for k in range(16)]
    bonk(C_[0]+.82,.85);creak(C_[0]+1.25,.08,150,.45);[puff(C_[0]+1.15+.2*k,.10,900,4000,20,.15) for k in range(2)]
    a=C_[1];[tick(a+.1*k,.09,300) for k in range(5)];clamp(a+.44,1.3);thud(a+.44,.8);swell(a+.5,C_[2]+.25,180,1900,.26,1.5);wind(C_[2]-.1,DUR,300,1100,.16);[tick(C_[2]+.25*k,.05,240) for k in range(4)];bell(C_[2]+.15,.07,784,1.6)
'''+s[b:]
s=s.replace("thud(A(6,.43),1.);clamp(A(6,TT[6][4]-TT[6][0]-0 if 0 else TT[6][4])+.02,.8);wood(A(4,.23),.4,300);","clamp(R0+.04,.8);clamp(C_[1]+.44,1.);")
s=s.replace("{k:.0f}","{k:.0f}");open("vt/fin.py","w").write(s)
