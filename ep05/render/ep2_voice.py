"""비행기 창문 편 목소리. python ep2_voice.py 문장번호들 (모델 폴더에서). 문장마다 파일로 저장"""
import re,sys,numpy as np,soundfile as sf,librosa,json;from supertonic import TTS;from faster_whisper import WhisperModel;from difflib import SequenceMatcher as SM
L=["여기, 창문이 네모난 비행기가 있습니다.", "천구백오십사 년 일월, 로마를 떠난 여객기 칠팔일 편입니다. 이십 분 뒤, 조종사의 말이 중간에 뚝 끊겼죠. 하늘에서, 부서진 겁니다!", "회사는 의심 가는 곳을 모조리 고치고, 다시 띄웠죠.", "그런데 다시 난 지 십육 일 만에, 나폴리 앞바다에서 또 한 대가 부서집니다!", "조사관들은, 비행기 몸통을 통째로 물에 담갔습니다.", "물을 밀어 넣었다 빼며 비행을 흉내 내자, 네모난 창 모서리가 터졌죠!", "그런데 왜 하필, 창문 모서리였을까요?", "높이 올라가면, 비행기 몸통은 풍선처럼 부풀어 팽팽해집니다.", "이 당기는 힘은, 둥근 창에선 부드럽게 돌아 나가지만, 네모난 창에선 모서리에서 급하게 꺾이며 한 점에 몰리죠!", "게다가 그 자리엔, 판을 잇는 리벳 구멍까지 뚫려 있었죠. 철사를 자꾸 구부리면 끊어지듯, 비행할 때마다 조금씩 갈라진 겁니다.", "이 단서로 이탈리아 엘바섬 앞바다를 다시 뒤지자, 몇 시간 만에 처음 찢어진 조각이 나왔습니다. 거기에도, 네모난 창이 있었죠!", "그럼 회사는 시험을 안 했을까요? 만 육천 번이나 했습니다!", "그런데 미리 두 배 압력을 넣어 본 탓에, 그 모서리만 단단해져 있었죠.", "시험이 약점을 찾아낸 게 아니라, 가려 버린 겁니다.", "진짜 비행기는, 천삼백 번도 못 버텼습니다!", "그래서 지금 비행기 창문엔, 모서리가 없습니다.", "다음에 비행기를 타면, 창문을 한번 보세요.", "두 번의 사고가 남긴 그 둥근 선이, 오늘도 우리를 지켜 주고 있습니다."]
SP={2:1.08,5:1.20,8:1.14,9:1.16,10:1.22,14:1.04,16:1.00,17:.98}   # 문장별 빠르기: 설명은 빠르게, 반전과 마지막은 천천히
def blend(T,a,b,k):
    """두 목소리 성격을 섞는다"""
    import copy
    x,y=T.get_voice_style(voice_name=a),T.get_voice_style(voice_name=b);z=copy.copy(x)
    for n,v in vars(x).items():
        if isinstance(v,np.ndarray): setattr(z,n,(v*(1-k)+getattr(y,n)*k).astype(v.dtype))
    return z
def warm(w,sr,low=.45,pres=.30,mid=.30):
    """가슴 울림을 올리고 얇은 대역을 줄이고 크기를 고르게"""
    from scipy.signal import butter,sosfilt,sosfiltfilt
    b=lambda lo,hi,x:sosfiltfilt(butter(1,[lo,hi],"band",fs=sr,output="sos"),x);w=sosfilt(butter(2,60,"high",fs=sr,output="sos"),w);w=w+low*b(85,230,w)-mid*b(900,1900,w)+pres*b(2400,4200,w)-.25*b(5500,9000,w)
    n=int(.015*sr);e=np.sqrt(np.convolve(w*w,np.ones(n)/n,"same")+1e-9);r=np.sqrt((w*w).mean());g=np.convolve(np.where(e>r*.7,(e/(r*.7))**(-.40),1.),np.ones(n)/n,"same");w=w*g;w=w/np.sqrt((w*w).mean())*.11;return np.tanh(w*1.6)/1.6
def span(w,sr): h=librosa.pyin(w,fmin=65,fmax=400,sr=sr,hop_length=1024)[0];h=h[~np.isnan(h)];return 12*np.log2(np.percentile(h,95)/np.percentile(h,5))
def tail(w,sr):
    """말끝이 잘렸나: (마지막 20ms 크기 dB, 마지막 소리 덩어리 길이 초). 잘린 '띄웠죠'는 (-9, .08), 정상은 (-25 아래, .12 이상)"""
    n=int(sr*.02);e=np.array([np.sqrt((w[max(0,k-n):k]**2).mean()) for k in range(len(w),n,-n)]);d=20*np.log10(e/e.max()+1e-6);j=0
    while j<len(d) and d[j]<-24: j+=1
    k=j
    while k<len(d) and d[k]>=-24: k+=1
    return d[0],(k-j)*.02
if __name__=="__main__":
    out=sys.argv[1];T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5);m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=2);k=lambda s:re.sub("[^가-힣]","",s.replace("16,000","만육천").replace("1,300","천삼백").replace("1300","천삼백").replace("2배","두배").replace("2대","두대").replace("16000","만육천").replace("16일","십육일").replace("1954년 1월","천구백오십사년일월").replace("781","칠팔일").replace("20분","이십분").replace("1만 6천","만육천").replace("1만6천","만육천"))
    for i in map(int,sys.argv[2].split(",")):
        B=None
        for s in range(int(sys.argv[3]) if len(sys.argv)>3 else 3):
            np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=SP.get(i,1.13));w,_i=librosa.effects.trim(np.squeeze(w),top_db=40)
            g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=3);h="".join(a.text for a in g);r=SM(None,k(L[i]),k(h)).ratio()
            a,b=tail(w,SR);q=(a<-22 and b>=.12,round(min(r,.985),2),round(min(b,.22),2),span(w,SR));print('  후보',s,'끝',round(a),round(b,2),'일치',round(r,2),flush=True)   # 발음이 맞는 것 가운데 높낮이가 가장 넓은 것
            if B is None or q>B[3]:B=(r,w,h,q)
        r,w,h,q=B;assert q[0],f'{i}번 문장: 말끝이 잘림. 후보 수나 빠르기를 바꿀 것';w=warm(w,SR);sf.write(f"{out}/v{i}.wav",w,SR);print(i+1,"길이",round(len(w)/SR,2),"초당",round(len(k(L[i]))/len(w)*SR,1),"높낮이",round(q[3],1),"일치",round(r,3),h,flush=True)
