"""농구 골대 편 목소리. python ep10_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["덩크 한 번에, 골대 유리가 통째로 터졌습니다!",
"림이, 유리에 꽉 박혀 있었거든요. 매달리는 힘이, 유리로 그대로 간 겁니다.",
"경기는 한참 멈췄는데, 같은 선수가 삼 주 만에, 또 깼습니다.",
"결국 골대를 깨면, 벌금에 출전 정지까지 주기로 했죠.",
"그럼, 나무판으로 바꾸면 되잖아요? 그러면 골대 뒤에 앉은 사람은, 경기가 안 보입니다.",
"그런데 답은 이미, 한 농부가 만들어 뒀습니다. 밭 가는 기계에서, 스프링을 떼어 온 겁니다!",
"힘껏 당기면, 림이 아래로 꺾이고, 놓으면 튕겨 올라옵니다. 유리 대신, 스프링이 힘을 받는 거죠.",
"그런데 이번엔, 골대가 통째로 주저앉았습니다! 유리가 아니라, 받치던 쇠가 부러진 겁니다.",
"그래서 받침을 더 튼튼하게 바꾸고, 지금 큰 경기장에선, 림을 유리가 아니라, 뒤쪽 쇠에 바로 답니다.",
"이제는 온몸으로 매달려도, 림만 살짝, 꺾였다 돌아옵니다."]
SAY={}
SP={0:1.18,5:1.24,7:1.24,9:1.16}
E3.N+=[('1번에','한번에'),('3주','삼주'),('벌금의','벌금에')]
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
