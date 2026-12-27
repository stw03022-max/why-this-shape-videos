"""스키 리프트 편 목소리. python ep11_voice.py 폴더 문장번호들 후보수 [첫씨앗] (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,SM,TTS,WhisperModel
L=["이 사람은 지금, 트럭에 매달린 의자에, 일부러 치이는 중입니다!",
"한여름에, 롤러스케이트까지 신고요. 장난이 아닙니다!",
"지금도 겨울마다 타는, 스키장 의자 리프트를, 처음 만드는 중이거든요.",
"그때는 흔히, 움직이는 밧줄을, 손으로 붙잡고 올라갔습니다. 새 장갑도, 하루를 못 버틸 정도로요!",
"그럼, 의자에 앉혀서 올리면 되잖아요? 그런데 상사는, 그 그림을 보고 비웃었습니다!",
"그러자 그는, 설계도를 다른 서류 사이에, 몰래 끼워 넣었다고 합니다!",
"덕분에 뽑혔는데, 문제가 하나 남았습니다. 의자를 세울 수가 없다는 겁니다. 한 줄에 매달려서, 하나를 세우면, 전부 멈추니까요.",
"그래서, 움직이는 의자가 뒤에서 와서, 사람을 떠 가게 했습니다.",
"그럼 얼마나 빨라야, 편하게 앉을까요? 눈이 없는 여름이라, 롤러스케이트를 신고, 직접 치이면서, 재 본 겁니다!",
"답은, 빨리 걷는 정도였습니다.",
"그래서 지금도 의자는, 뒤에서 와서, 무릎 뒤를 툭 칩니다. 우리도 겨울마다, 일부러 치이고 있는 겁니다!"]
SAY={}
SP={0:1.20,1:1.22}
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
