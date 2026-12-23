"""낙하산 편 목소리. ep3_voice 의 도구를 그대로 쓴다. python ep4_voice.py 폴더 문장번호들 [후보수] (모델 폴더에서)"""
import re,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,soundfile as sf,librosa
import ep3_voice as E3
from ep3_voice import tight,blend,warm,span,tail,SM,TTS,WhisperModel
L=["떨어지지 말라고 쓰는 낙하산인데, 꼭대기에 일부러 구멍을 뚫어 놓습니다.",
"꽉 막아 놨더니, 하늘에서 난리가 났거든요.",
"천칠백구십칠 년 파리. 한 남자가 기구를 타고 하늘로 올라가더니, 줄을 끊어 버립니다!",
"낙하산은 활짝 펴졌습니다. 그런데 바구니가, 그네처럼 마구 흔들립니다.",
"구경꾼들은 비명을 지르고, 기절한 사람까지 나왔죠.",
"다행히 남자는 멀쩡히 내려서, 말을 타고 돌아옵니다.",
"도대체 왜 흔들렸을까요? 낙하산은 공기를 꽉 붙잡아서, 천천히 내려오거든요. 그런데 붙잡힌 공기는, 나갈 데가 없습니다.",
"그래서 가장자리로 넘치는데, 양쪽이 똑같이 안 넘칩니다. 왼쪽으로 한 번, 오른쪽으로 한 번. 그때마다 낙하산이, 이리저리 떠밀리는 겁니다.",
"그럼 모양을 바꾸면 되잖아요? 사십 년 뒤, 진짜로 뒤집은 사람이 나옵니다. 우산을 거꾸로 편 모양이었죠.",
"그런데 너무 무겁고 약해서, 공중에서 부서집니다. 그 사람은, 끝내 돌아오지 못했죠.",
"막아도 흔들리고, 뒤집어도 안 되고. 답은 정반대에 있었습니다. 공기를, 그냥 보내 주는 겁니다!",
"그런데 구멍 하나로는 모자랐습니다. 사람이 타는 낙하산이, 여전히 삼십 도 넘게 흔들렸거든요.",
"그럼 더 크게 뚫으면 되잖아요? 너무 크면, 이번엔 제대로 펴지질 않습니다.",
"그래서 큰 구멍 하나 대신, 작은 틈을 온몸에 냅니다!",
"공기가 골고루 새어 나가니까, 흔들림이 삼 도 안쪽으로 줄어듭니다.",
"달에서 돌아온 우주선도, 이렇게 틈이 난 낙하산을 타고 바다에 내렸습니다.",
"다음에 둥근 낙하산을 보면, 꼭대기를 한번 올려다보세요. 구멍 사이로, 하늘이 보일 겁니다.",
"꽉 붙잡지 않고 조금 놓아줘야, 똑바로 내려오는 낙하산입니다."]
SP={0:1.24,2:1.24,9:1.18,10:1.24,13:1.24,16:1.22,17:1.12}
E3.N+=[("1797년","천칠백구십칠년"),("40년","사십년"),("30도","삼십도"),("3도","삼도")]
k=E3.k
if __name__=="__main__":
    out=sys.argv[1];os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=2)
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(int(sys.argv[3]) if len(sys.argv)>3 else 3):
            np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.27));w,_=librosa.effects.trim(np.squeeze(w),top_db=40);w=tight(w,SR);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio();a,b=tail(w,SR);q=(a<-22 and b>=.12,round(min(r,.985),2),round(min(b,.22),2),span(w,SR))
            if B is None or q>B[3]: B=(r,w,h,q)
        r,w,h,q=B;w=warm(w,SR);sf.write(f"{out}/v{i}.wav",w,SR);print(i,"끝안잘림",q[0],"길이",round(len(w)/SR,2),"초당",round(len(k(L[i]))/len(w)*SR,1),"높낮이",round(q[3],1),"일치",round(r,2),h,flush=True)
