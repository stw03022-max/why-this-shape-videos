"""'잘못 고르면' 1편 둘러보기형 목소리(0,4,5,6 은 hr1 것을 다시 씀). python hr1b_voice.py 폴더 문장번호들 후보수 (모델 폴더에서)"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ep6_voice as E
from ep6_voice import *
L=["눈을 떴는데, 교실입니다. 무릎까지 물이 찼고, 창밖은, 바닷속입니다.",
"시험지가, 왜 다, 이쪽으로 올까?",
"천장에도 문이 있는데, 물이 떨어집니다.",
"설마, 위에도, 물인가?",
"칠판에, 글이 있습니다. 벨이 울리면, 물이 빨라진다.",
"나가는 문은,",
"여기서, 끊겼습니다.",
"그때 앞문 밑으로, 쪽지가 떠내려옵니다.",
"여긴 물 없어요. 문 여세요.",
"누가, 문을 두드립니다.",
"벨이, 울립니다!",
"일 번, 앞문. 이 번, 천장 문.",
"몇 번으로, 나갈까요?"]
SP={1:1.12,3:1.08,5:1.05,6:1.12,8:1.0,9:1.08,10:1.15,12:1.08}
E3.N+=[("1번","일번"),("2번","이번"),("2개","두개"),("7판","칠판")]
if __name__=="__main__":
    out=sys.argv[1];os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=1)
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(int(sys.argv[3])):
            np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.22));w,_=librosa.effects.trim(np.squeeze(w),top_db=50);w=tight(w,SR);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio();f=fade(w,SR);q=(f>=.08,round(min(r,.97),2),min(f,.12),span(w,SR))
            if B is None or q>B[3]: B=(r,w,h,q,s,f)
        r,w,h,q,s,f=B;sf.write(f"{out}/v{i}.wav",warm(w,SR),SR);print(i,"길이",round(len(w)/SR,2),"말끝",round(f,2),"일치",round(r,2),h,flush=True)
