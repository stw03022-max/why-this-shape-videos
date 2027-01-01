"""비행기 창문 편 새 대본(막다른 길 -> 뒤집기 -> 두 번째 수수께끼) 목소리. ep2_voice 의 도구를 그대로 쓴다. python ep3_voice.py 폴더 문장번호들 [후보수] (모델 폴더에서)"""
import re,sys,os,numpy as np,soundfile as sf,librosa;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ep2_voice import blend,warm,span,tail,SM,TTS,WhisperModel
L=["비행기 창문엔, 모서리가 하나도 없습니다. 그런데 처음엔, 네모났습니다.",
"세계 첫 제트 여객기, 코멧입니다. 높이 나는 비행기는 숨 쉴 공기를 안에 꽉 채우거든요. 그래서 하늘에 오를 때마다, 몸통이 풍선처럼 부풀죠.",
"그런데 천구백오십사 년 일월, 코멧 한 대가 하늘에서 부서집니다.",
"그럼 의심 가는 데를 싹 고치면 되잖아요? 고쳤습니다. 그런데 다시 난 지 십육 일 만에, 또 부서집니다!",
"그럼 튼튼한지 시험부터 했어야죠? 했습니다. 만 번만 버티면 되는데, 만 육천 번을 버텼거든요.",
"고쳐도 부서지고, 시험은 멀쩡하고. 앞뒤가 꽉 막힌 겁니다.",
"그래서 조사관들은, 비행기를 통째로 물에 담가 버립니다!",
"공기로 부풀리면 터질 때 폭발하지만, 물은 그냥 찢어지고 끝나거든요.",
"물을 밀어 넣었다가, 뺍니다. 이게 비행 한 번입니다. 그렇게 모두 삼천 번쯤 됐을 때,",
"네모난 창문 모서리가, 쩍 갈라집니다!",
"당기는 힘은 물살처럼 흐르거든요. 둥근 창은 부드럽게 돌아 나가는데, 네모난 창은 모서리에서 확 꺾입니다. 힘이 그 한 점에 몰리는 거죠.",
"그런데 이상하죠. 회사 시험에선, 왜 만 육천 번이나 버텼을까요?",
"그 비행기는 시험 전에, 평소 두 배로 세게 부풀린 적이 있었습니다. 그때 모서리가 늘어나면서, 오히려 단단해진 겁니다!",
"하필 그 한 대로만, 시험을 한 거죠.",
"손님을 태운 진짜 비행기는, 천삼백 번도 못 버텼습니다.",
"그래서 모서리를 아예 없앱니다. 힘이 몰릴 자리를, 지워 버린 거죠.",
"다음에 창가에 앉으면, 창문을 따라 손가락을 한번 돌려 보세요. 어디서도 안 걸립니다.",
"두 번의 사고가 남긴, 둥근 선입니다."]
SP={0:1.24,2:1.22,6:1.24,9:1.06,14:1.18,16:1.22,17:1.04}
N=[("16,000","만육천"),("16000","만육천"),("1만 6천","만육천"),("1만6천","만육천"),("10,000","만"),("1만","만"),("1,300","천삼백"),("1300","천삼백"),("3,000","삼천"),("3000","삼천"),("2배","두배"),("1대","한대"),("2번","두번"),("1번","한번"),("16일","십육일"),("1954년","천구백오십사년"),("1월","일월")]
def k(s):
    for a,b in N: s=s.replace(a,b)
    return re.sub("[^가-힣]","",s)
def tight(w,sr,mx=.20):
    """문장 안의 쉼을 mx 초로 줄인다(잘된 영상은 거의 안 쉰다)"""
    n=int(sr*.01);e=np.array([np.sqrt((w[i:i+n]**2).mean()) for i in range(0,len(w)-n,n)]);q=e<e.max()*.02;out=[];i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]: j+=1
        a,b=i*n,j*n
        if q[i] and b-a>mx*sr: h=int(mx*sr/2);x=np.r_[w[a:a+h],w[b-h:b]]
        else: x=w[a:b]
        out.append(x);i=j
    out.append(w[len(q)*n:]);return np.concatenate(out)
if __name__=="__main__":
    out=sys.argv[1];T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=2)
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(int(sys.argv[3]) if len(sys.argv)>3 else 3):
            np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.27));w,_=librosa.effects.trim(np.squeeze(w),top_db=40);w=tight(w,SR);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio();a,b=tail(w,SR);q=(a<-22 and b>=.12,round(min(r,.985),2),round(min(b,.22),2),span(w,SR))
            if B is None or q>B[3]: B=(r,w,h,q)
        r,w,h,q=B;w=warm(w,SR);sf.write(f"{out}/v{i}.wav",w,SR);print(i,"끝안잘림",q[0],"길이",round(len(w)/SR,2),"초당",round(len(k(L[i]))/len(w)*SR,1),"높낮이",round(q[3],1),"일치",round(r,2),h,flush=True)
