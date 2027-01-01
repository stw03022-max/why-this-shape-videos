import json,re,numpy as np,soundfile as sf,librosa,cv2
from PIL import Image,ImageDraw,ImageFont
R="/home/user/why-this-shape-videos/ep11";T=[(0,4.196),(4.546,7.216),(7.566,12.162),(12.512,15.844),(16.194,20.35),(20.7,26.746),(27.096,30.407),(30.757,35.286),(35.636,39.433),(39.783,47.948),(48.298,52.408)]
L=[l.split("|")[2].strip() for l in open("/home/user/옛사람채널/47_기어순서편_대본.md") if re.match(r"\| \d+ \|",l)];assert len(L)==11
s,_=sf.read("s.wav");v,sr=sf.read("vo.wav");v=librosa.resample(v,orig_sr=sr,target_sr=48000);n=len(s);a=int(4.546*48000);b=int(7.216*48000)
# 첫 장면 속 말 크기에 나머지 목소리를 맞춤
v0,q=sf.read(R+"/voice/v1.wav");r=lambda x:np.sqrt((x**2).mean());g=r(s[a:b])/r(v[a:b]);print("맞춤",round(float(g),3));o=np.concatenate([s,v[n:]*g]);print("봉우리",abs(o).max());sf.write("all.wav",np.clip(o,-.97,.97),48000)
F=lambda z:ImageFont.truetype(R+"/render/NanumSquareB.ttf",z);f=open("list.txt","w")
for i in range(2,11):
    im=Image.new("RGB",(1080,1920),(22,28,36));d=ImageDraw.Draw(im);d.text((540,300),"여기부터 목소리만 (화면은 다음 단계)",font=F(44),fill=(140,150,160),anchor="mm");ls=[];c=""
    for w in L[i].split():
        if d.textlength(c+" "+w,F(66))>900: ls.append(c);c=w
        else: c=(c+" "+w).strip()
    ls.append(c);y=900-len(ls)*48
    for l in ls: d.text((540,y),l,font=F(66),fill=(255,255,255),anchor="mm");y+=96
    im.save(f"card{i}.png");st=7.416667 if i==2 else T[i][0];en=T[i+1][0] if i<10 else 53.2;f.write(f"file card{i}.png\nduration {en-st:.4f}\n")
f.write("file card10.png\n")
