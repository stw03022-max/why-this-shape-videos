"""말끝 후보 여러 개. python recand.py 문장번호 씨앗시작 씨앗끝 나올폴더"""
import sys,os,numpy as np;sys.path.insert(0,sys.argv[5]);import ep4_voice as V4
from ep3_voice import *
import soundfile as sf,librosa
def fade(w,sr):
    h=int(sr*.01);n=len(w)//h;e=20*np.log10(np.sqrt((w[:n*h].reshape(n,h)**2).mean(1))+1e-7);e-=np.percentile(e,95);k=np.nonzero(e>-8)[0][-1];r=e[k:];z=np.nonzero(r<-30)[0];return (z[0] if len(z) else len(r))*.01
i,a,b=map(int,sys.argv[1:4]);o=sys.argv[4];os.makedirs(o,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5)
for s in range(a,b):
    for sp in (1.20,1.27):
        np.random.seed(s);w,_=T.synthesize(V4.L[i],voice_style=V,lang="ko",total_steps=16,speed=sp);w,_=librosa.effects.trim(np.squeeze(w),top_db=50);w=tight(w,SR);f=fade(w,SR)
        print(i,s,sp,"꺼지는시간",round(f,2),"길이",round(len(w)/SR,2),"높낮이",round(span(w,SR),1),flush=True)
        if f>=.08: sf.write(f"{o}/{i}_{s}_{sp}.wav",warm(w,SR),SR)
