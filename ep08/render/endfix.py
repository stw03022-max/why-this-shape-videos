"""말끝이 뚝 끊기지 않는 후보만 고른다. python endfix.py 나갈폴더 문장번호 첫씨앗 개수 빠르기 (tts 폴더에서)
soft: 마지막 울림(-14dB)에서 -38dB 까지 꺼지는 시간. 0.10초 이상이어야 자연스럽다. drop: 끝부분에서 0.03초 사이 가장 크게 떨어진 폭"""
import sys;from ep10_voice import *
def ends(w,sr):
    h=int(sr*.01);n=len(w)//h;e=20*np.log10(np.sqrt((w[-n*h:].reshape(n,h)**2).mean(1))+1e-7);e-=np.percentile(e,95);j=np.nonzero(e>-14)[0][-1];z=np.nonzero(e[j:]<-38)[0]
    soft=(z[0] if len(z) else 0)*.01;t=np.maximum(e[-45:],-50);drop=max(t[i]-t[i+3] for i in range(len(t)-3) if t[i]>-24) if (t>-24).any() else 99
    k=j
    while k>0 and e[k]>-20:k-=1
    return round(soft,2),round(float(drop),1),round((j-k)*.01,2)
def pit(w,sr):          # 높낮이 폭(반음). librosa pyin 이 멈추는 일이 있어 직접 잰다
    x=librosa.resample(w,orig_sr=sr,target_sr=8000);o=[];N=400;r0=np.sqrt((x**2).mean())
    for i in range(0,len(x)-2*N,160):
        a=x[i:i+2*N]
        if np.sqrt((a**2).mean())<r0*.5: continue
        a=a-a.mean();c=np.correlate(a,a,"full")[2*N-1:];q=c[20:124]/c[0];j=int(np.argmax(q))
        if q[j]>.5:o.append(8000/(20+j))
    return 12*np.log2(np.percentile(o,95)/np.percentile(o,5))
if __name__=="__main__":
    out,i,s0,n,sp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]);os.makedirs(out,exist_ok=True);T=TTS(model_dir="model",auto_download=False);SR=T.sample_rate;V=blend(T,"M1","M5",.5)
    for s in range(s0,s0+n):
        np.random.seed(s);w,_=T.synthesize(L[i],voice_style=V,lang="ko",total_steps=16,speed=sp);w=np.squeeze(w);a,_=librosa.effects.trim(w,top_db=50);b=int(np.argmax(np.abs(w)>1e-4));_,(p,q)=librosa.effects.trim(w,top_db=60);w=tight(w[p:q],SR);w=warm(w,SR);so,dr,la=ends(w,SR)
        if so<.09 or dr>26: print(i,s,"버림",so,dr,la,flush=True);continue
        sf.write(f"{out}/v{i}_{s}.wav",w,SR);print(i,s,"통과",so,dr,la,"길이",round(len(w)/SR,2),"높낮이",round(pit(w,SR),1),flush=True)
