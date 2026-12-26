"""후보를 받아써서 대본과 맞는지 본다. python hear.py 파일들 (tts 폴더에서)"""
import sys,re,os,soundfile as sf,librosa;from ep10_voice import L,k,SM,WhisperModel
m=WhisperModel("w",device="cpu",compute_type="int8",cpu_threads=3)
for f in sys.argv[1:]:
    w,sr=sf.read(f);i=int(re.search(r"v(\d+)",os.path.basename(f))[1]);g,_=m.transcribe(librosa.resample(w.astype("float32"),orig_sr=sr,target_sr=16000),language="ko",beam_size=3);h="".join(x.text for x in g);print(os.path.basename(f),round(SM(None,k(L[i]),k(h)).ratio(),2),h,flush=True)
