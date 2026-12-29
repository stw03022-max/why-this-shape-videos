"""구명조끼 편 목소리. python ep12_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["의사가, 일부러 마취를 받고, 수영장에 던져졌습니다!",
"숨은, 목까지 넣은, 관 하나로 쉬면서요!",
"구명조끼를 입고도, 바다에서 숨진, 비행기 대원들 때문이었습니다.",
"그런데 멀쩡한 사람은, 저절로 고개를 듭니다. 그래서, 정말로 정신을 잃은 몸이, 필요했던 겁니다!",
"몸에 두르는 고리를 입히자, 뜨긴 뜨는데, 얼굴이 물속이었습니다!",
"물은 밀어 올리기만 하지, 어디가 얼굴인지는 모르니까요. 앞뒤로 똑같이 뜨면, 엎드린 채로, 그냥 멈춥니다.",
"다른 조끼는, 머리를 못 받쳐서, 자꾸 물에 잠겼죠.",
"답은, 가슴 쪽을 더 뜨게 하는 겁니다. 그러면 가슴이 위로 올라오면서, 몸이 빙글, 뒤집힙니다!",
"목 뒤까지 받쳐 주면, 얼굴이 물 밖으로 나오죠.",
"그런데, 물놀이장에서 빌리는 조끼 중엔, 이게 안 되는 게 많습니다!",
"안쪽에, 부력보조복이라고 적혀 있으면, 뜨게는 해 줘도, 뒤집어 주지는 않습니다."]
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
