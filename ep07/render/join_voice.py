import soundfile as sf,numpy as np,json
R="/home/user/why-this-shape-videos/ep07/"
G=[.6,.18,.25,.2,.35,.3,.45,.22,.18,.2,.8];o=[];t=0;T=[]
for i in range(11):
    w,sr=sf.read(R+f"voice/v{i}.wav");n=int(.01*sr);w[:n]*=np.linspace(0,1,n);w[-n:]*=np.linspace(1,0,n);T.append((round(t,3),round(t+len(w)/sr,3)));o+=[w,np.zeros(int(G[i]*sr))];t+=len(w)/sr+G[i]
sf.write("vo.wav",np.concatenate(o),sr);json.dump(T,open(R+"voice/times.json","w"));print(round(t,2),T)
