"""문장 시각과 장면 바뀔 말의 시각 → times.json, words.json"""
import librosa,json
from faster_whisper import WhisperModel
m=WhisperModel("../../tts/w",device="cpu",compute_type="int8",cpu_threads=4);T=[];W=[];t=0
REST={1:.45,2:.40,5:.40,6:.40,9:.30,10:.55,11:.25,12:.40};ID=[0,1,2,4,5,6,7,8,9,10,11,12,13]
for i in ID:
    x,_=librosa.load("vt/vf/v0.wav" if i==12 else f"vf/v{i}.wav",sr=16000);d=len(x)/16000;g,_=m.transcribe(x,language="ko",beam_size=3,word_timestamps=True);w=[(q.word.strip(),round(float(q.start),2),round(float(q.end),2)) for s in g for q in s.words];T.append([i,round(t,3),round(t+d,3)]);W.append(w);print(i,round(t,2),round(t+d,2),[(a,b) for a,b,_ in w]);t+=d+REST.get(i,.35)
json.dump(T,open("times.json","w"));json.dump(W,open("words.json","w"),ensure_ascii=False)
