"""장면을 순서대로 이어 글자 없는 영상으로: python asm.py 재료폴더(장면/장.png) 나올.mp4 [가로] [첫 장-끝 장]"""
import json,sys,os,glob,subprocess as sp,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));ORD=[("hook",195),("3",115),("4a",92),("4b",66),("5",83),("6a",41),("6b",65),("7",99),("8a",46),("8b",51),("9",101),("10",66),("11",83),("12",177),("13",65),("end",37)]
at={};n=0
for k,m in ORD: at[k]=n;n+=m
HT=[2.02,2.86,3.68];json.dump(dict(NF=n,at=at,hits=HT,endhit=.30),open(HERE+"/edl.json","w"))
if len(sys.argv)<2: print(n,n/24,{k:round(v/24,2) for k,v in at.items()});sys.exit()
src,out=sys.argv[1:3];W=int(sys.argv[3]) if len(sys.argv)>3 else 1080;H=W*16//9;A,B=(map(int,sys.argv[4].split("-")) if len(sys.argv)>4 else (0,n))
os.chdir(HERE+"/..");sys.path.insert(0,".");import shot9 as S;S.load();S.bgs()
def nine(t):
    if t<1.80: return S.frame(int(107+t*24),False)
    if t<2.60: return S.ride(t-1.80,HT[0]-1.80,(.30+(0 if t<HT[0] else (t-HT[0])*1.5),1480,400),1.7).clip(0,255).astype("u1")
    if t<3.42: return S.ride(t-2.60,HT[1]-2.60,(.75+(0 if t<HT[1] else (t-HT[1])*2.6),1420,255),3.0).clip(0,255).astype("u1")
    return S.ride(t-3.42,HT[2]-3.42,(.28+(0 if t<HT[2] else (t-HT[2])*2.4-.24*S.ss(t,HT[2],HT[2]+.25)),1640,620),2.4).clip(0,255).astype("u1")
def get(k,i):
    if k=="hook": return S.frame(i,False)
    if k=="9": return nine(i/24)
    if k=="end": t=i/24;return S.ride(t,.30,(.5+(0 if t<.30 else (t-.30)*2.6),1440,330),3.0).clip(0,255).astype("u1")
    if k!="12":
        for f in sorted(glob.glob(f"{HERE}/pt/{k}_*.mp4"),reverse=True):      # 나눠 뽑은 조각: 이름 뒤 숫자가 첫 장
            st=int(f[-8:-4])
            if i>=st:
                if VC.get("f")!=(f,i-1): VC["c"]=cv2.VideoCapture(f);VC["c"].set(cv2.CAP_PROP_POS_FRAMES,i-st)
                ok,q=VC["c"].read();VC["f"]=(f,i);assert ok,(f,i);return q
    p=(HERE+"/fr" if k=="12" else f"{src}/{k}")+f"/{i:04d}.png";assert os.path.exists(p),p;return cv2.imread(p)
VC={}
if __name__=="__main__":
    p=sp.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-","-vf","unsharp=5:5:.35,scale=out_color_matrix=bt709","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-crf","13","-preset","veryfast","-pix_fmt","yuv420p",out],stdin=sp.PIPE);m=0
    for k,c in ORD:
        for i in range(c):
            if A<=m<B:
                f=get(k,i);f=f if f.shape[1]==W else cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4 if f.shape[1]<W else cv2.INTER_AREA);p.stdin.write(f.tobytes())
            m+=1
    p.stdin.close();assert p.wait()==0;print(out,B-A,"장")
