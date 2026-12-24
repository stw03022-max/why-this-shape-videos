"""젓가락 편 목소리. python ep7_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["납작한 한국 젓가락은, 조상의 지혜가 아닙니다.",
"공장에서, 한 번에 찍기 편해서, 이렇게 된 겁니다.",
"천구백오십 년대까지, 많이 쓰던 놋젓가락은, 네모났습니다. 놋쇠는, 두드리면 모양이 잡히거든요.",
"그런데 천구백육십 년대, 정부가 식당의 나무젓가락을, 금지합니다.",
"그럼, 플라스틱을 쓰면 되잖아요? 정부도, 그걸 권했죠.",
"그런데 밥상을 차지한 건, 스테인리스였습니다.",
"문제는, 이 쇠가 너무 단단하다는 겁니다. 놋쇠처럼 두드려서는, 모양이 잘 안 나옵니다.",
"그래서 얇은 판을 깔고, 위에서, 꽝! 판을 그대로 잘라 냈으니, 납작할 수밖에 없죠.",
"도톰하게, 만들 수도 있었습니다. 대신 여러 번 찍어야 하고, 그만큼 돈이 더 듭니다.",
"그렇게 몇십 년. 만들기 제일 쉬운 모양이, 제일 당연한 모양이 됐습니다.",
"그런데 천오백 년 전, 백제 왕의 무덤에서도, 납작한 젓가락이 나왔습니다!",
"조선 왕실에는, 둥근 것도, 각진 것도, 납작한 것도 있었거든요. 공장이, 그중 하나만 남긴 겁니다.",
"그러니까 젓가락질이 서툴렀다면, 절반은, 젓가락 탓입니다."]
SAY={2:"천구백오십 년대까지, 많이 쓰던 녿쩌까락은, 네모났습니다. 녿쐬는, 두드리면 모양이 잡히거든요."}   # 소리 나는 대로 적어 준 문장
SP={0:1.20,1:1.22,5:1.20,9:1.22,12:1.12}
E3.N+=[("1950년대","천구백오십년대"),("1960년대","천구백육십년대"),("1500년","천오백년"),("1,500년","천오백년")]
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
