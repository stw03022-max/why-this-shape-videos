import cv2,json,sys,re,numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
D="/home/user/why-this-shape-videos/ep08/";L=eval(re.search(r"^L=(\[.*?\])\nSAY",open(D+"render/ep10_voice.py").read(),re.S|re.M)[1]);T=json.load(open(D+"voice/times.json"))
b=cv2.GaussianBlur(cv2.imread("C1/0081.png"),(0,0),30)//3;F=ImageFont.truetype("NanumSquareB.ttf",62);G=ImageFont.truetype("NanumSquareB.ttf",38);o=open("pv.txt","w")
for i in range(1,10):
    im=Image.fromarray(b[...,::-1].copy());d=ImageDraw.Draw(im);d.text((540,420),"여기부터는 목소리만 들어 보세요",font=G,fill=(200,205,212),anchor="mm");ln=[];c=""
    for w in L[i].split():
        if d.textlength((c+" "+w).strip(),F)>900: ln.append(c);c=w
        else: c=(c+" "+w).strip()
    ln.append(c)
    for k,s in enumerate(ln): d.text((540,860+k*96-len(ln)*40),s,font=F,fill="white",anchor="mm")
    im.save(f"pv{i}.png");e=T[i+1][0] if i<9 else T[9][1]+.8;o.write(f"file 'pv{i}.png'\nduration {e-(T[i][0] if i>1 else 3.417):.3f}\n")
o.write("file 'pv9.png'\n");o.close()
v,sr=sf.read("vo.wav");s,_=sf.read("s1.wav");v=v.copy();n=min(len(s),int(T[1][0]*sr));v[:n]=s[:n];sf.write("pv.wav",v,sr)
