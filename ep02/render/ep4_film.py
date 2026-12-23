"""낙하산 편 전체 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python ep4_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8]   |   --plan 으로 시간표만 본다"""
import sys,os,argparse,time,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=[4.119,2.252,5.463,3.875,2.763,2.81,6.96,8.541,5.805,5.111,5.477,5.448,4.156,2.887,3.68,4.029,5.388,3.829]     # 문장 길이
G=[.22,0.6127,.30,.24,.28,.40,.24,.36,.26,.55,.34,.30,.26,.32,.36,.32,.28,1.6]                                          # 문장 뒤 쉼
T0=[];t=.06
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS));A=lambda i,x:T0[i]+x;E_=lambda i:T0[i]-.05
# (시작 시각, 장면, [(시각,u)...]) 말의 낱말에 움직임을 맞춘다
PL=[(0,"구멍",[(0,0),(A(0,2.84),.86),(E_(1),1)]),
 (E_(1),"메움",[(E_(1),0),(A(1,.75),1)]),
 (A(1,.75),"난리",[(A(1,.75),0),(E_(2),1)]),
 (E_(2),"떠오름",[(E_(2),0),(A(2,3.95),1)]),
 (A(2,3.95),"끊음",[(A(2,3.95),0),(A(2,4.58),.34),(E_(3),1)]),
 (E_(3),"펴짐",[(E_(3),0),(A(3,.9),.26),(A(3,2.78),1)]),
 (A(3,2.78),"내려다봄",[(A(3,2.78),0),(E_(4),1)]),
 (E_(4),"구경꾼",[(E_(4),0),(A(4,1.30),.15),(A(4,2.3),.75),(E_(5),1)]),
 (E_(5),"말",[(E_(5),0),(E_(6),1)]),
 (E_(6),"왜",[(E_(6),0),(A(6,1.48),1)]),
 (A(6,1.48),"자름",[(A(6,1.48),0),(A(6,4.32),1)]),
 (A(6,4.32),"갇힘",[(A(6,4.32),0),(E_(7),1)]),
 (E_(7),"넘침",[(E_(7),0),(A(7,3.60),1)]),
 (A(7,3.60),"번갈아",[(A(7,3.60),0),(E_(8),1)]),
 (E_(8),"뒤집기",[(E_(8),0),(A(8,2.7),.42),(A(8,3.90),1)]),
 (A(8,3.90),"원뿔",[(A(8,3.90),0),(E_(9),1)]),
 (E_(9),"부서짐",[(E_(9),0),(A(9,3.05),1)]),
 (A(9,3.05),"빈하늘",[(A(9,3.05),0),(E_(10),1)]),
 (E_(10),"둘실패",[(E_(10),0),(A(10,1.80),1)]),
 (A(10,1.80),"뚫림",[(A(10,1.80),0),(A(10,4.14),.56),(E_(11),1)]),
 (E_(11),"한구멍",[(E_(11),0),(A(11,1.95),.25),(A(11,3.7),.55),(E_(12),1)]),
 (E_(12),"큰구멍",[(E_(12),0),(A(12,1.7),.42),(E_(13),1)]),
 (E_(13),"틈",[(E_(13),0),(A(13,1.24),.46),(A(13,2.5),.86),(E_(14),1)]),
 (E_(14),"샘",[(E_(14),0),(A(14,1.40),1)]),
 (A(14,1.40),"비교",[(A(14,1.40),0),(E_(15),1)]),
 (E_(15),"우주선",[(E_(15),0),(E_(16),1)]),
 (E_(16),"올려다봄",[(E_(16),0),(E_(17),1)]),
 (E_(17),"노을",[(E_(17),0),(NF/FPS,1)])]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
PAIR=dict(둘실패=("왜","부서짐"),비교=("비교위","비교아래"))
def at(f):
    i=max(k for k in range(len(PL)) if CUT[k]<=f);t=f/FPS;k=PL[i][2];return PL[i][1],float(np.interp(t,[x[0] for x in k],[x[1] for x in k])),i
def draw(Z,p,n,u,ts,W,Hh,spp):
    """한 장을 굽는다. 둘로 나눈 장면은 위아래를 따로 구워 붙인다"""
    from PIL import Image;Z.TM[0]=ts;tmp=p[:-4]+"_t.png"
    if n in PAIR:
        I=Image.new("RGB",(W,Hh),(4,6,9));h=(Hh-6)//2//2*2
        for k,z in enumerate(PAIR[n]):
            Z.SH[z][0](.45+.4*u if n=="둘실패" and k else u)
            if n=="둘실패": Z.C.cam(*(((-3.,-19.,-6.),(0,0,-1.9),56) if k==0 else ((-3.5,-12.5,4.6),(0,0,.5),50)))
            Z.C.render(tmp,(W,h),spp);I.paste(Image.open(tmp).convert("RGB"),(0,k*(Hh-h)))
        I.save(p);os.remove(tmp)
    else: Z.SH[n][0](u);Z.C.render(tmp,(W,Hh),spp);os.replace(tmp,p)
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan:
        print(NF,"장",round(NF/FPS,2),"초");[print(i,p[1],CUT[i],CUT[i+1],round((CUT[i+1]-CUT[i])/FPS,2),"초") for i,p in enumerate(PL)];return
    import ep4_scenes as Z;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"));L=[int(q) for q in a.list.split(",")] if a.list else range(x,min(y,NF),a.step)
    for f in L:
        p=f"{a.out}/{f:05d}.png";n,u,i=at(f)
        if os.path.exists(p): continue
        t=time.time();draw(Z,p,n,u,(f-CUT[i])/FPS,W,Hh,a.spp);print(f,n,round(u,3),round(time.time()-t,1),"초",flush=True)
if __name__=="__main__": main()
