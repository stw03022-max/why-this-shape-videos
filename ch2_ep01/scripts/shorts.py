"""세로 영상(쇼츠·릴스) 도구: 안전 구역, 언어별 자막.  글자 없는 원본 하나 → 여러 언어판.
자막 파일(JSON): [{"t":[시작,끝],"pos":"top|mid","ko":"..","en":"..","small":false}, ...]  줄바꿈은 \\n, 강조는 *단어*
python shorts.py 원본.mp4 자막.json ko 결과.mp4 | --check 자막.json"""
import sys,json,subprocess,numpy as np;from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
SAFE=(65,288,888,1248)          # 왼·위·오른·아래. 구글(위288 아래672 오른192)과 메타(위269 아래672 옆65) 안내를 겹친 구역
F="/usr/share/fonts/truetype/nanum/NanumSquareRoundEB.ttf";F2="/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"
CPS={"ko":9.,"en":17.}          # 초당 읽을 수 있는 글자 수(경험값)
def font(z):
    for f in(F,F2):
        try:return ImageFont.truetype(f,z)
        except OSError:pass
    raise SystemExit("한글 글꼴 없음: fonts-nanum")
def layout(c,lang):
    s=c[lang];z=40 if c.get("small") else 72;L=s.split("\n");w=SAFE[2]-SAFE[0]
    while max(font(z).getlength(l.replace("*","")) for l in L)>w-20: z-=2
    h=int(z*1.28)*len(L);y=SAFE[1]+10 if c["pos"]=="top" else SAFE[3]-h-10;y=c.get("y",y);return L,z,y,h
def draw(c,lang):
    L,z,y,h=layout(c,lang);im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im);f=font(z)
    for i,l in enumerate(L):
        x=SAFE[0]+(SAFE[2]-SAFE[0]-f.getlength(l.replace("*","")))/2
        for k,p in enumerate(l.split("*")):
            d.text((x,y+i*int(z*1.28)),p,font=f,fill=(255,214,92,255)if k%2 else(255,255,255,255),stroke_width=max(3,z//12),stroke_fill=(18,14,12,235));x+=f.getlength(p)
    return np.asarray(im).astype("f4")
def check(C,langs=("ko","en")):
    ok=True
    for c in C:
        for g in langs:
            L,z,y,h=layout(c,g);n=len(c[g].replace("\n","").replace("*",""));cps=n/(c["t"][1]-c["t"][0]);b=y>=SAFE[1] and y+h<=SAFE[3] and (z>=44 or c.get("small")) and (cps<=CPS[g] or bool(c.get("small")));ok&=bool(b)
            if not b: print("문제:",g,c[g].replace("\n"," / "),f"글자 {z}px, 초당 {cps:.1f}자, 세로 {y}~{y+h}")
    for g in langs:
        for p in("top","mid"):
            Q=sorted(c["t"] for c in C if c["pos"]==p)
            for a,b in zip(Q,Q[1:]):
                if b[0]<a[1]-1e-6: print("자막 겹침",a,b);ok=False
    print("자막 합격" if ok else "자막 불합격");return ok
def burn(src,C,lang,out):
    r=subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=r_frame_rate","-of","csv=p=0",src],capture_output=True,text=True).stdout.strip();a,b=r.split("/");fps=int(a)/int(b)
    R=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",f"scale={W}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    E=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",r,"-i","-","-i",src,"-map","0:v","-map","1:a?","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",out],stdin=subprocess.PIPE)
    I=[draw(c,lang) for c in C];n=0
    while True:
        q=R.stdout.read(W*H*3)
        if len(q)<W*H*3: break
        t=n/fps;A=np.frombuffer(q,np.uint8).reshape(H,W,3)
        for c,im in zip(C,I):
            s,e=c["t"];k=min((t-s)/.15+.4 if s>0 else 1,(e-t)/.15,1)
            if t<s or t>=e or k<=0: continue
            ys=np.nonzero(im[...,3].any(1))[0];y0,y1=ys[0],ys[-1]+1;A=A.copy() if not A.flags.writeable else A;al=im[y0:y1,:,3:]/255*k;A[y0:y1]=(A[y0:y1]*(1-al)+im[y0:y1,:,:3]*al).astype(np.uint8)
        E.stdin.write(A.tobytes());n+=1
    E.stdin.close();assert E.wait()==0;print(out,n,"장")
if __name__=="__main__":
    if sys.argv[1]=="--check": raise SystemExit(0 if check(json.load(open(sys.argv[2]))) else 1)
    burn(sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3],sys.argv[4])
