"""기차 지붕 편 목소리. python ep9_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["옛날 화물 기차는, 사람이 지붕 위를 달려서 세웠습니다.",
"칸마다, 브레이크가 따로 있었거든요. 기적이 울리면 올라가서, 쇠바퀴를 하나씩, 손으로 돌려 잠갔죠.",
"눈이 와도 달렸고, 머리 위로는, 낮은 다리가 지나갔습니다.",
"그럼, 기관차만 세우면 되잖아요? 뒤칸들이, 그대로 밀고 들어옵니다!",
"그래서 맨 뒤까지 긴 관을 잇고, 공기를 밀어 넣습니다. 이제 기관사 혼자서, 모든 바퀴를 한 번에 잡죠.",
"그런데, 이 관이 터지면요? 공기가 새면서, 브레이크가 전부 풀려 버립니다.",
"실제로 비슷한 브레이크가 말을 안 들어서, 기차가 역을 뚫고, 강에 빠진 일도 있었습니다!",
"해결은, 거꾸로였습니다. 공기를 넣어야 서는 게 아니라, 공기가 빠지면, 서게 만든 겁니다.",
"공기가 빠졌는데, 무슨 힘으로 서냐고요? 칸마다, 공기통을 하나씩 달아 뒀거든요.",
"관이 터지는 순간, 이 통이 열리면서, 바퀴를 꽉 잡습니다.",
"그래서 달리던 기차가 두 동강 나도, 떨어진 칸은, 스스로 멈춥니다."]
SAY={}
SP={0:1.20,6:1.24,7:1.22,10:1.14}
E3.N+=[("1번에","한번에"),("2동강","두동강"),("뒷칸","뒤칸")]
k=E3.k
def fade(w,sr):
    h=int(sr*.01);n=len(w)//h;e=20*np.log10(np.sqrt((w[:n*h].reshape(n,h)**2).mean(1))+1e-7);e-=np.percentile(e,95);q=np.nonzero(e>-8)[0][-1];r=e[q:];z=np.nonzero(r<-30)[0];return (z[0] if len(z) else len(r))*.01
if __name__=="__main__":
    out=sys.argv[1];os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=1);s0=int(sys.argv[4]) if len(sys.argv)>4 else 0
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(s0,s0+int(sys.argv[3])):
            np.random.seed(s);w,_=T.synthesize(SAY.get(i,L[i]),voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.27));w,_=librosa.effects.trim(np.squeeze(w),top_db=50);w=tight(w,SR);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio();f=fade(w,SR);q=(f>=.08,round(min(r,.97),2),min(f,.12),span(w,SR))
            if B is None or q>B[3]: B=(r,w,h,q,s,f)
        r,w,h,q,s,f=B;w=warm(w,SR);sf.write(f"{out}/v{i}.wav",w,SR);print(i,"씨앗",s,"말끝",round(f,2),"길이",round(len(w)/SR,2),"초당",round(len(k(L[i]))/len(w)*SR,1),"높낮이",round(q[3],1),"일치",round(r,2),h,flush=True)
