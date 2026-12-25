"""운전대 편 목소리. python ep8_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["자동차 운전대는, 운전자를 찔렀습니다.",
"앞이 부딪히면, 운전대 기둥이 통째로, 운전석까지 밀려왔거든요.",
"이 기둥이, 차 앞쪽까지 이어진, 긴 쇠막대였습니다. 운전자 가슴 앞에, 창이 하나 서 있던 거죠.",
"그럼, 부딪힐 때, 접히게 만들면 되잖아요?",
"그런 발명은, 천구백삼십 년대에, 이미 있었습니다. 그런데 삼십 년 가까이, 차에 달리지 않았죠!",
"천구백육십칠 년에야, 기둥을 둘로 나누고, 쇠그물로 감쌉니다.",
"부딪히면, 그물이 구겨지면서, 기둥이 쑥! 짧아집니다.",
"그런데 비스듬히 부딪히면, 기둥이 걸려서, 안 접히기도 했습니다.",
"접혀도, 얼굴은 여전히, 운전대에 부딪혔고요.",
"그래서 이번엔, 그 사이에 공기를 채웁니다. 에어백이죠!",
"눈 한 번 깜빡이는 것보다, 빨리 부풀어야 합니다.",
"그런데 너무 강했습니다. 바짝 붙어 앉은 사람은, 에어백에 다치기도 했죠.",
"그래서 힘을 줄이고, 앉은 자리까지 살펴서, 세기를 바꿉니다.",
"운전자를 찌르던 기둥이, 이제는, 먼저 물러납니다."]
SAY={2:"이 기둥이, 차 앞쪽까지 이어진, 긴 쐬막때였습니다. 운전자 가슴 앞에, 창이 하나 서 있던 거죠."}   # 소리 나는 대로
SP={0:1.20,3:1.24,13:1.14}
E3.N+=[("1930년대","천구백삼십년대"),("1967년","천구백육십칠년"),("30년","삼십년")]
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
