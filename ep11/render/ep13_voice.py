"""기어 순서 편 목소리. python ep13_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["앞으로 가려던 차가, 갑자기 뒤로 튀어 나가, 벽을 들이받았습니다!",
"운전자는, 전진 기어에, 넣은 줄 알았거든요.",
"옛날 자동 기어는, 맨 끝에, 전진인 엘과 후진인 알이, 딱 붙어 있었습니다!",
"손이 한 칸만 더 내려가도, 차는 정반대로 달린 겁니다.",
"게다가 수동차를 몰던 사람들은, 레버를 아래로 내려서, 출발했으니까요.",
"그런데 이 순서, 일부러 고른 거였습니다! 진흙에 빠지면, 앞뒤로 흔들어 나오기, 편했거든요.",
"결국, 전진과 후진 사이에, 중립을 끼워 넣었습니다!",
"이제는 손이 한 칸 빗나가도, 엔진 힘이 끊길 뿐, 반대로 튀어 나가진 않죠.",
"우리나라 규칙에도, 중립은 전진과 후진 사이라고, 적혀 있습니다.",
"그런데, 손을 놓으면 제자리로 돌아오는 기어가 나오자, 사람들이 또 속았습니다! 주차에 넣은 줄 알고 내렸는데, 차가 굴러간 겁니다.",
"그래서 이번엔, 사람이 깜빡해도, 차가 알아서, 주차로 바꾸게 했죠."]
SAY={}
SP={0:1.20,1:1.22}
E3.N+=[]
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
