"""'잘못 고르면' 1편 겁먹은 주인공. python hr1d_voice.py 폴더 번호들 후보수 | 폴더 breath 씨앗수   (모델 폴더에서)
숨과 한숨은 Supertonic 3 의 <breath>, <sigh> 표시로 뽑는다. 하나만 넣으면 무시될 때가 많아 세 번 겹쳐 넣는다."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ep6_voice import *
def span_(w,SR):
    try: return min(span(w,SR),12)
    except Exception: return 0
L=[("여기, 교실이야? 왜, 물이 있어?",1.05),("창밖이... 바닷속이야?",.95),("시험지가... 왜 다, 이쪽으로 오지?",1.05),("천장에... 문이 있어?",.95),("설마... 위에도, 물인가?",.92),("벨이 울리면... 물이, 빨라진다.",1.0),("나가는, 문은...",.92),("왜... 끊겼어?",.95),("저, 저건 뭐야?",1.0),("여긴, 물 없어요... 문, 여세요?",.95),("누, 누구세요?",.85),("어떡해! 물이, 빨라졌어!",1.2),("앞문?",.98),("아니면, 천장?",1.12),("어디로, 어디로 나가야 돼!",1.15)]
if __name__=="__main__":
    out=sys.argv[1];os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=T.get_voice_style("M1")
    if sys.argv[2]=="breath":
        for s in range(int(sys.argv[3])):
            for n,x in (("b3","<breath><breath><breath>"),("s1","<sigh>"),("b5","<breath><breath><breath><breath><breath>"),("s2","<sigh><breath><sigh>")):
                np.random.seed(s+7);w,_=T.synthesize(x,voice_style=V,lang="ko",total_steps=16,speed=(.85,1.0,1.15)[s%3]);sf.write(f"{out}/{n}_{s}.wav",np.squeeze(w),SR)
        print("숨 끝");sys.exit()
    m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=1)
    for i in map(int,sys.argv[2].split(",")):
        x,sp=L[i];B=None
        for s in range(int(sys.argv[3])):
            np.random.seed(s+40);w,_=T.synthesize(x,voice_style=V,lang="ko",total_steps=16,speed=sp);w,_=librosa.effects.trim(np.squeeze(w),top_db=50);g,_=m.transcribe(librosa.resample(w,orig_sr=SR,target_sr=16000),language="ko",beam_size=2);h="".join(a.text for a in g);r=SM(None,k(x),k(h)).ratio();f=fade(w,SR);q=(round(min(r,.88),2)+(.15 if f>=.07 else 0)+.02*span_(w,SR))
            if B is None or q>B[0]: B=(q,w,h,r,f)
        q,w,h,r,f=B;sf.write(f"{out}/d{i}.wav",w,SR);print(i,"길이",round(len(w)/SR,2),"말끝",round(f,2),"일치",round(r,2),"출렁",round(span_(w,SR),1),h,flush=True)
