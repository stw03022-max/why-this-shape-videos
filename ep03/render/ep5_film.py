"""롤러코스터 편 전체 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python ep5_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8]   |   --plan 으로 시간표만 본다"""
import sys,os,argparse,time,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=[2.009,3.123,4.781,5.133,4.255,5.636,3.666,4.609,7.290,5.242,7.641,4.973,7.206,2.368,4.375,6.748,5.002,3.216]     # 문장 길이
G=[.16,.42,.18,.34,.36,.16,.26,.16,.34,.42,.18,.42,.36,.55,.36,.34,.26,1.8]                                             # 문장 뒤 쉼
T0=[];t=.05
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS));A=lambda i,x:T0[i]+x;E_=lambda i:T0[i]-.05
# (시작 시각, 장면, [(시각,u)...]) 말의 낱말에 움직임을 맞춘다
PL=[(0,"고리",[(0,0),(E_(1),1)]),
 (E_(1),"변신",[(E_(1),0),(A(1,1.34),1)]),
 (A(1,1.34),"꺾임",[(A(1,1.34),0),(A(1,1.80),.356),(E_(2),1)]),
 (E_(2),"옛공원",[(E_(2),0),(A(2,2.86),1)]),
 (A(2,2.86),"거꾸로",[(A(2,2.86),0),(E_(3),1)]),
 (E_(3),"언덕",[(E_(3),0),(A(3,2.86),1)]),
 (A(3,2.86),"박힘",[(A(3,2.86),0),(A(3,4.10),.33),(E_(4),1)]),
 (E_(4),"아픈손님",[(E_(4),0),(A(4,1.60),1)]),
 (A(4,1.60),"빈차",[(A(4,1.60),0),(E_(5),1)]),
 (E_(5),"왜",[(E_(5),0),(A(5,2.95),.62),(A(5,3.68),1)]),
 (A(5,3.68),"힘",[(A(5,3.68),0),(A(5,4.34),.37),(E_(6),1)]),
 (E_(6),"느림",[(E_(6),0),(A(6,2.52),.60),(E_(7),1)]),
 (E_(7),"여섯배",[(E_(7),0),(A(7,1.70),.28),(A(7,3.20),.70),(E_(8),1)]),
 (E_(8),"커짐",[(E_(8),0),(A(8,.45),.04),(A(8,1.9),.50),(A(8,3.2),.60),(A(8,5.2),.97),(A(8,5.70),1)]),
 (A(8,5.70),"똑같이",[(A(8,5.70),0),(A(8,6.18),.454),(A(8,6.60),.60),(E_(9),1)]),
 (E_(9),"둘실패",[(E_(9),0),(A(9,1.88),1)]),
 (A(9,1.88),"범인",[(A(9,1.88),0),(E_(10),1)]),
 (E_(10),"도면",[(E_(10),0),(A(10,2.50),.10),(A(10,3.25),.37),(A(10,3.40),.44),(A(10,4.25),.94),(A(10,4.32),1)]),
 (A(10,4.32),"모양",[(A(10,4.32),0),(E_(11),1)]),
 (E_(11),"물방울",[(E_(11),0),(E_(12),1)]),
 (E_(12),"한대뿐",[(E_(12),0),(A(12,3.98),1)]),
 (A(12,3.98),"구경",[(A(12,3.98),0),(E_(13),1)]),
 (E_(13),"꺼짐",[(E_(13),0),(E_(14),1)]),
 (E_(14),"돌아옴",[(E_(14),0),(E_(15),1)]),
 (E_(15),"굽은길",[(E_(15),0),(A(15,4.34),1)]),
 (A(15,4.34),"핸들",[(A(15,4.34),0),(E_(16),1)]),
 (E_(16),"올려다봄",[(E_(16),0),(E_(17),1)]),
 (E_(17),"끝",[(E_(17),0),(NF/FPS,1)])]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
PAIR=dict(둘실패=("느림","큰고리"))
def at(f):
    i=max(k for k in range(len(PL)) if CUT[k]<=f);t=f/FPS;k=PL[i][2];return PL[i][1],float(np.interp(t,[x[0] for x in k],[x[1] for x in k])),i
def bake(Z,out,i,F,W,Hh,spp):
    """장면 하나를 한 번만 짓고 그 안의 장들을 굽는다. 둘로 나눈 장면은 위아래를 따로 구워 붙인다"""
    from PIL import Image;n=PL[i][1];P_=lambda f,x="":f"{out}/{f:05d}{x}.png";F=[f for f in F if not os.path.exists(P_(f))]
    if not F: return
    def go(name,k=None):
        t=time.time();fn=Z.SH[name]();h=(Hh-6)//2//2*2;print(name,"짓기",round(time.time()-t,1),flush=True)
        for f in F:
            x="_t" if k is None else f"_{k}"
            if k is not None and os.path.exists(P_(f,x)): continue
            t=time.time();u=at(f)[1];q=(f-CUT[i])/FPS
            if k==0: fn(.36+.64*u,q);Z.cam((1.2,-12.6,2.4),(0,0,3.2),44,sh=0)
            elif k==1: fn(u,q);Z.cam((3,-47,9),(0,0,13.4),44,sh=0)
            else: fn(u,q)
            Z.C.render(P_(f,"_w"),(W,Hh if k is None else h),spp);os.replace(P_(f,"_w"),P_(f,x if k is not None else ""));print(f,name,round(u,3),round(time.time()-t,1),"초",flush=True)
        return h
    if n in PAIR:
        for k,z in enumerate(PAIR[n]): h=go(z,k)
        for f in F:
            I=Image.new("RGB",(W,Hh),(4,6,9))
            for k in(0,1): I.paste(Image.open(P_(f,f"_{k}")).convert("RGB"),(0,k*(Hh-h)))
            I.save(P_(f,"_w"));os.replace(P_(f,"_w"),P_(f));[os.remove(P_(f,f"_{k}")) for k in(0,1)]
    else: go(n)
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan:
        print(NF,"장",round(NF/FPS,2),"초");[print(i,p[1],CUT[i],CUT[i+1],round((CUT[i+1]-CUT[i])/FPS,2),"초") for i,p in enumerate(PL)];return
    import ep5_scenes as Z;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"));L=[int(q) for q in a.list.split(",")] if a.list else list(range(x,min(y,NF),a.step))
    for i in range(len(PL)): bake(Z,a.out,i,[f for f in L if CUT[i]<=f<CUT[i+1]],W,Hh,a.spp)
if __name__=="__main__": main()
