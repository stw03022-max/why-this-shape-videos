"""가드레일 편 목소리. python ep6_voice.py 폴더 문장번호들 후보수 (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import re,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,tail,SM,TTS,WhisperModel
L=["가드레일 끝은, 차를 꿰뚫었습니다.",
"옆에서 받으면 벽인데, 끝에서 받으면, 창이 되거든요.",
"옛날엔 이 끝을, 그냥 뭉툭하게 뒀습니다. 끝까지는, 신경을 안 쓴 거죠.",
"차가 달려와 받으면, 긴 철판이 그대로, 차 안까지 들어왔습니다.",
"그럼, 끝을 땅에 묻으면 되잖아요?",
"천구백육십 년대엔 정말로, 철판을 비틀어 땅에 눕힙니다. 찌를 끝이, 사라졌죠!",
"그런데 이번엔, 차가 날아갑니다! 비스듬히 올라오는 철판이, 점프대가 된 겁니다.",
"그럼, 부딪힐 때 꺾이게 만들면요? 이번엔 작은 차가, 또 찔리기도 했습니다.",
"세워 두면 찌르고, 묻으면 날아가고, 꺾어도 찌르고.",
"그때 텍사스의 한 연구소가, 거꾸로 생각합니다. 끝을 숨기지 말고, 차가 밀고 들어오게 하자!",
"끝에, 커다란 쇠머리를 씌웁니다. 차가 받으면, 이 머리가 철판을 따라, 쭉 밀려가죠.",
"머리 안에는, 좁은 틈이 있습니다. 구불구불한 철판이, 이 틈을 지나면서, 납작한 띠로 짜여 나옵니다!",
"치약을 짜는 것과, 비슷합니다. 다만 쇠를 눌러 펴려면, 힘이 엄청나게 들죠.",
"그 힘을, 달려오던 차가 다 써 버립니다. 그래서, 멈추는 겁니다!",
"천구백구십일 년 삼월, 텍사스 고속도로. 한 차가 이 끝을, 처음으로 들이받습니다.",
"운전자는, 다친 데 없이, 걸어 나왔습니다.",
"다음에 고속도로를 타면, 가드레일이 시작되는 곳을 보세요.",
"차를 꿰뚫던 끝이, 이제는 차 대신, 먼저 찌그러집니다."]
SP={0:1.22,1:1.24,8:1.2,15:1.16,16:1.24,17:1.12}
E3.N+=[("1960년","천구백육십년"),("1991년","천구백구십일년"),("3월","삼월")]
k=E3.k
def fade(w,sr):
    h=int(sr*.01);n=len(w)//h;e=20*np.log10(np.sqrt((w[:n*h].reshape(n,h)**2).mean(1))+1e-7);e-=np.percentile(e,95);q=np.nonzero(e>-8)[0][-1];r=e[q:];z=np.nonzero(r<-30)[0];return (z[0] if len(z) else len(r))*.01
if __name__=="__main__":
    out=sys.argv[1];os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=1)
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(int(sys.argv[3]) if len(sys.argv)>3 else 5):
            np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.27));w,_=librosa.effects.trim(np.squeeze(w),top_db=50);w=tight(w,SR);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio();f=fade(w,SR);q=(f>=.08,round(min(r,.97),2),min(f,.12),span(w,SR))
            if B is None or q>B[3]: B=(r,w,h,q,s,f)
        r,w,h,q,s,f=B;w=warm(w,SR);sf.write(f"{out}/v{i}.wav",w,SR);print(i,"씨앗",s,"말끝",round(f,2),"길이",round(len(w)/SR,2),"초당",round(len(k(L[i]))/len(w)*SR,1),"높낮이",round(q[3],1),"일치",round(r,2),h,flush=True)
