"""롤러코스터 편 목소리. python ep5_voice.py 폴더 문장번호들 후보수 (모델 폴더에서). 말끝이 0.08초보다 빨리 꺼지는 후보는 버린다"""
import re,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,tail,SM,TTS,WhisperModel
L=["롤러코스터 고리는, 동그랗지 않습니다.",
"진짜 동그랗게 만들었더니, 사람들이 목을 다쳤거든요.",
"천팔백구십오 년, 뉴욕의 바닷가 놀이공원. 거꾸로 도는 열차가 나타납니다!",
"앞뒤로 둘이 타고, 언덕을 내려와, 고리로 뛰어듭니다. 순간, 몸이 의자에 콱 박힙니다!",
"목이 아프다, 허리가 아프다. 한 번 탄 손님은, 좀처럼 다시 오지 않았죠.",
"도대체 왜 아팠을까요? 동그란 고리는, 들어서자마자 길이 확 꺾입니다. 하필, 제일 빠른 순간에요.",
"그럼 천천히 달리면 되잖아요? 그러면 꼭대기에서, 뚝 떨어집니다.",
"겨우 안 떨어질 만큼만 달려도, 맨 아래에선 몸무게의 여섯 배가 짓누릅니다.",
"그럼 고리를 크게 만들면 되잖아요? 이것도 소용없습니다. 고리가 커지면, 그만큼 더 빨라야 넘거든요. 결과는, 똑같이 여섯 배!",
"느려도 안 되고, 커져도 안 되고. 범인은 속도도, 크기도 아니었습니다. 동그라미였죠!",
"육 년 뒤, 동그란 고리를 만들던 발명가가, 동그라미를 버립니다. 빠른 아래쪽은 크고 완만하게. 느려지는 위쪽은, 작고 둥글게!",
"거꾸로 매달린, 물방울이 됩니다. 힘도 한꺼번에 덮치지 않고, 절반 가까이 줄어들죠.",
"그런데 이번엔, 타는 사람이 없었습니다! 한 번에 작은 차 한 대뿐. 오히려, 돈 내고 구경하는 자리까지 생겼거든요.",
"결국 고리는, 놀이공원에서 사라집니다.",
"그리고 천구백칠십육 년. 물방울 고리가, 긴 열차를 태우고 돌아옵니다!",
"고속도로 굽은 길도, 비슷합니다. 처음엔 완만하다가, 조금씩 더 꺾이죠. 그래서 핸들을, 천천히 돌려도 되는 겁니다.",
"다음에 롤러코스터를 보면, 고리를 한번 올려다보세요. 위로 갈수록, 작아집니다.",
"동그라미를 버린 덕분에, 웃으면서 내릴 수 있습니다."]
SP={0:1.22,1:1.24,2:1.24,3:1.26,9:1.24,13:1.18,14:1.24,16:1.24,17:1.12}
E3.N+=[("1895년","천팔백구십오년"),("1976년","천구백칠십육년"),("6년","육년"),("6배","여섯배"),("한번","한번")]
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
