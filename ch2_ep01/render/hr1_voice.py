"""'잘못 고르면' 1편(물 찬 교실) 목소리. python hr1_voice.py 폴더 문장번호들 후보수 (모델 폴더에서)"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ep6_voice as E
from ep6_voice import *
L=["눈을 떴는데, 교실입니다. 무릎까지 물이 찼고, 창밖은, 바닷속입니다.",
"칠판에, 글이 있습니다. 벨이 울리면, 물이 빨라진다.",
"나가는 문은,",
"여기서, 끊겼습니다.",
"그때, 벨이 울립니다!",
"문은 두 개. 일 번, 앞문. 이 번, 물방울이 떨어지는, 천장 문.",
"일 번을 열자, 문이 터지듯 열립니다.",
"문 너머는, 바다였습니다.",
"힌트는, 떠 있던 시험지였죠. 전부 앞문에서, 멀어지고 있었습니다.",
"물이, 그 문틈으로 들어오고 있었거든요.",
"이 번, 천장 문으로 올라가면, 지하철입니다.",
"또, 문이 두 개. 일 번, 불 켜진 승강장. 이 번, 캄캄한 옆 칸.",
"손잡이를, 잘 보세요.",
"몇 번으로, 갈까요?"]
SP={2:1.05,3:1.12,7:1.12,12:1.12,13:1.12}
E3.N+=[("1번","일번"),("2번","이번"),("2개","두개"),("7판","칠판")]
if __name__=="__main__":
    out=sys.argv[1];os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=1)
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(int(sys.argv[3])):
            np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.22));w,_=librosa.effects.trim(np.squeeze(w),top_db=50);w=tight(w,SR);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio();f=fade(w,SR);q=(f>=.08,round(min(r,.97),2),min(f,.12),span(w,SR))
            if B is None or q>B[3]: B=(r,w,h,q,s,f)
        r,w,h,q,s,f=B;sf.write(f"{out}/v{i}.wav",warm(w,SR),SR);print(i,"길이",round(len(w)/SR,2),"말끝",round(f,2),"일치",round(r,2),h,flush=True)
