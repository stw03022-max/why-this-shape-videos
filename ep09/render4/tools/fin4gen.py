"""fin9.py(자막·소리·합치기 도구)에서 새 판용 fin4.py 를 만든다"""
s=open("../fin9.py").read()
a,b=s.index("CAP=[["),s.index("T2=[r[:2]")
CAP='''W_=json.load(open("words.json"));q=lambda i,w:next(b for a,b,_ in W_[i] if a.startswith(w))
CUT=json.load(open("edl.json"));NF=CUT["NF"];DUR=NF/FPS;G={k:v/FPS for k,v in CUT["at"].items()}
CAP=[[("이 사람은 *지금*",0),("트럭에 매달린 *의자*에",q(0,"트럭")),("*일부러 치이는* 중입니다!",q(0,"일부러"))],
[("*한여름*에",0),("*롤러스케이트*까지 신고요",q(1,"롤러")),("장난이 *아닙니다!*",q(1,"장난"))],
[("지금도 *겨울마다* 타는",0),("*스키장 의자 리프트*를",q(2,"스키장")),("*처음* 만드는 중이거든요",q(2,"처음"))],
[("그때는 흔히",0),("*움직이는 밧줄*을",q(3,"움직")),("*손*으로 붙잡고 올라갔습니다",q(3,"손으로")),("새 장갑도",q(3,"새")),("*하루를 못 버틸* 정도로요!",q(3,"하루"))],
[("그래서 *의자*에 앉으려는데",0),("의자가 *멈추질 않습니다!*",q(4,"의자가"))],
[("전부 *밧줄 하나*에 물려 있어서",0),("하나를 세우면",q(5,"하나를")),("*다 같이* 멈추거든요",q(5,"다"))],
[("그래서 움직이는 의자가",0),("*뒤에서* 와서",q(6,"뒤에서")),("사람을 *떠 가게* 했습니다",q(6,"사람을"))],
[("그런데 *빠르면*",0),("사람을 *세게 치고*",q(7,"사람")),("*느리면*",q(7,"느리")),("줄이 *줄지를* 않습니다",q(7,"줄이"))],
[("*눈 대신*",0),("*롤러스케이트*를 신고",q(8,"롤러")),("*직접 치이면서*",q(8,"직접")),("재 본 겁니다!",q(8,"재"))],
[("답은",0),("*빨리 걷기*와 *뛰기*",q(9,"빨리")),("*딱 그 사이*였습니다",q(9,"딱"))],
[("*두 배*나 빠른",0),("요즘 *고속 리프트*는",q(10,"요즘")),("왜 *안 아플까요?*",q(10,"왜"))],
[("*승강장*에 들어오면",0),("의자가 밧줄을 *놓아 버립니다!*",1.20),("*천천히* 사람을 태우고",3.62),("다시 *꽉* 물고 올라가죠",5.14)],
[("의자는 *여전히*",0),("*뒤에서* 와서",q(12,"뒤에서")),("무릎 뒤를 *툭* 칩니다",q(12,"무릎"))]]
'''
s=s[:a]+CAP+s[b:]
s=s.replace('TT=json.load(open("times.json"));NF=int((TT[10][1]+1.0)*24);DUR=NF/FPS','TT=[r[1:] for r in json.load(open("times.json"))]').replace("if i<10 else DUR-.10","if i<12 else TT[12][1]+.25").replace("range(11)","range(13)")
a=s.index("SM=[(");s=s[:a]+'''SM=[(0,2.2,"1936년 여름, 미국 (재연)")]
LB=[(G["8a"]+.1,G["8b"]-.04,"너무 빠르면",540,1500),(G["8b"]+.05,G["9"]-.04,"너무 느리면",540,1500),(G["10"]+.35,G["11"]-.04,"빨리 걷기",250,1530),(G["10"]+.35,G["11"]-.04,"뛰기",850,1530),(G["10"]+1.15,G["11"]-.04,"시속 6~8km",540,1640)]
def tag(s,x,y,z=52):
    from PIL import Image,ImageDraw;im=Image.new("RGBA",(W,H));d=ImageDraw.Draw(im);f=fnt(z);w=f.getlength(s);d.rounded_rectangle((x-w/2-26,y-16,x+w/2+26,y+z+20),20,fill=(18,22,32,215));d.text((x-w/2,y),s,font=f,fill=(255,255,255,255));return np.asarray(im).astype("f4")
'''+s[s.index("def captions"):]
g='    return np.asarray(im).astype("f4"),z\ndef check';assert g in s
s=s.replace(g,'''    from PIL import ImageFilter
    m=im.getchannel("A").filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(20)).point(lambda v:int(v*.60));g=Image.new("RGBA",(W,H),(10,14,24,0));g.putalpha(m);im=Image.alpha_composite(g,im)
    return np.asarray(im).astype("f4"),z
def check''')
s=s.replace("for a,b,s in SM];","for a,b,s in SM]+[(a,b,tag(s,x,y)) for a,b,s,x,y in LB];")
import re
s=s.replace('w,sr=sf.read(f"vf/v{i}.wav")','w,sr=sf.read("vt/vf/v0.wav" if ID[i]==12 else f"vf/v{ID[i]}.wav")').replace("def sound(out):","ID=[0,1,2,4,5,6,7,8,9,10,11,12,13]\ndef sound(out):",1)
a,b=s.index("    # 1~2 거리"),s.index("    ch=[(147")
s=s[:a]+open("snd.txt").read()+s[b:]
s=s.replace("thud(A(6,.43),1.);clamp(A(6,TT[6][4]-TT[6][0]-0 if 0 else TT[6][4])+.02,.8);wood(A(4,.23),.4,300);","clamp(st,.8);clamp(L_+1.99,.8);clamp(L_+5.523,1.);")
s=s.replace("room,.14)","room,.24)");open("fin4.py","w").write(s)
