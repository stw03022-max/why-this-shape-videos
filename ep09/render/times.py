"""문장 사이 쉼을 넣어 시작·끝 시각을 정하고, 장면이 바뀔 말의 시각을 받아쓰기로 찾는다"""
import librosa,json,soundfile as sf
from faster_whisper import WhisperModel
m=WhisperModel("../tts/w",device="cpu",compute_type="int8",cpu_threads=3);T=[];CAPW=[];t=0
REST={1:.45,2:.40,5:.40,6:.40,9:.75};CUE={3:["새"],4:["그런데"],6:["의자를","한","하나를"],8:["눈이","직접"],10:["우리도"]}
for i in range(11):
    x,_=librosa.load(f"vf/v{i}.wav",sr=16000);d=len(x)/16000;g,_=m.transcribe(x,language="ko",beam_size=3,word_timestamps=True);w=[(q.word.strip(),round(float(q.start),2)) for s in g for q in s.words];row=[round(t,3),round(t+d,3)]
    for c in CUE.get(i,[]): row.append(next(b for a,b in w if a.startswith(c) and b>.6 if not(c=="한" and a!="한")))
    T.append(row);CAPW.append(w);t+=d+REST.get(i,.35);print(i,row,w)
json.dump(T,open("times.json","w"));json.dump(CAPW,open("words.json","w"),ensure_ascii=False)
