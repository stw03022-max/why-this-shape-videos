"""가드레일 편 전체 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python ep6_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8]   |   --plan 으로 시간표만 본다"""
import sys,os,argparse,time,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=[2.067, 3.158, 4.555, 3.971, 1.741, 4.802, 4.989, 4.253, 3.332, 5.716, 5.278, 6.144, 4.241, 3.555, 5.053, 2.717, 3.483, 3.773]     # 문장 길이
G=[.16,.36,.18,.30,.22,.30,.34,.26,.42,.34,.18,.42,.30,.55,.30,.42,.26,1.8]                                             # 문장 뒤 쉼
T0=[];t=.05
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS));A=lambda i,x:T0[i]+x;E_=lambda i:T0[i]-.05
# (시작 시각, 장면, [(시각,u)...]) 말의 낱말에 움직임을 맞춘다
PL=[(0,"꿰뚫음",[(0,0),(E_(1),1)]),
 (E_(1),"벽",[(E_(1),0),(A(1,1.08),1)]),
 (A(1,1.08),"창",[(A(1,1.08),0),(A(1,2.30),.80),(E_(2),1)]),
 (E_(2),"옛도로",[(E_(2),0),(A(2,2.68),1)]),
 (A(2,2.68),"다가감",[(A(2,2.68),0),(E_(3),1)]),
 (E_(3),"반쪽차",[(E_(3),0),(A(3,.72),.16),(A(3,3.10),.78),(E_(4),1)]),
 (E_(4),"비틂",[(E_(4),0),(A(4,.50),.10),(A(4,1.45),.32),(A(5,1.45),.38),(A(5,2.95),.90),(A(5,3.18),1)]),
 (A(5,3.18),"묻힘",[(A(5,3.18),0),(E_(6),1)]),
 (E_(6),"날아감",[(E_(6),0),(A(6,.42),.34),(A(6,1.10),.56),(A(6,2.02),1)]),
 (A(6,2.02),"점프대",[(A(6,2.02),0),(A(6,3.30),.36),(E_(7),1)]),
 (E_(7),"꺾임",[(E_(7),0),(A(7,.62),.30),(A(7,1.72),1)]),
 (A(7,1.72),"작은차",[(A(7,1.72),0),(A(7,3.02),.30),(E_(8),1)]),
 (E_(8),"셋",[(E_(8),0),(E_(9),1)]),
 (E_(9),"시험장",[(E_(9),0),(A(9,3.93),1)]),
 (A(9,3.93),"들어와",[(A(9,3.93),0),(E_(10),1)]),
 (E_(10),"씌움",[(E_(10),0),(A(10,1.44),.62),(A(10,2.06),1)]),
 (A(10,2.06),"밀림",[(A(10,2.06),0),(A(10,2.44),.16),(A(10,3.90),.50),(E_(11),1)]),
 (E_(11),"틈",[(E_(11),0),(A(11,1.10),.60),(A(11,1.96),1)]),
 (A(11,1.96),"띠",[(A(11,1.96),0),(A(11,3.46),.14),(A(11,4.22),.34),(E_(12),1)]),
 (E_(12),"치약",[(E_(12),0),(A(12,1.84),1)]),
 (A(12,1.84),"눌러폄",[(A(12,1.84),0),(A(12,2.44),.10),(E_(13),1)]),
 (E_(13),"멈춤",[(E_(13),0),(A(13,2.85),.80),(E_(14),1)]),
 (E_(14),"첫충돌",[(E_(14),0),(A(14,4.12),.62),(E_(15),1)]),
 (E_(15),"걸어나옴",[(E_(15),0),(E_(16),1)]),
 (E_(16),"차창",[(E_(16),0),(A(16,2.14),.62),(A(16,2.95),.86),(E_(17),1)]),
 (E_(17),"끝",[(E_(17),0),(NF/FPS,1)])]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
PAIR=dict(셋=("셋0","셋1","셋2"));TOP=252/1152;ON=(0,1.20,2.26)      # 셋: 위는 자막 자리로 비우고 세 칸을 차례로 밝힌다
def at(f):
    i=max(k for k in range(len(PL)) if CUT[k]<=f);t=f/FPS;k=PL[i][2];return PL[i][1],float(np.interp(t,[x[0] for x in k],[x[1] for x in k])),i
def bake(Z,out,i,F,W,Hh,spp):
    """장면 하나를 한 번만 짓고 그 안의 장들을 굽는다. 셋으로 나눈 장면은 칸을 따로 구워 붙인다"""
    from PIL import Image;n=PL[i][1];P_=lambda f,x="":f"{out}/{f:05d}{x}.png";F=[f for f in F if not os.path.exists(P_(f))]
    if not F: return
    y0=int(Hh*TOP);h=(Hh-y0-12)//3//2*2
    def go(name,k=None):
        t=time.time();fn=Z.SH[name]();print(name,"짓기",round(time.time()-t,1),flush=True)
        for f in F:
            x="_t" if k is None else f"_{k}"
            if k is not None and os.path.exists(P_(f,x)): continue
            t=time.time();u=at(f)[1];fn(u,(f-CUT[i])/FPS);Z.C.render(P_(f,"_w"),(W,Hh if k is None else h),spp);os.replace(P_(f,"_w"),P_(f,x if k is not None else ""));print(f,name,round(u,3),round(time.time()-t,1),"초",flush=True)
    if n in PAIR:
        for k,z in enumerate(PAIR[n]): go(z,k)
        for f in F:
            I=Image.new("RGB",(W,Hh),(4,6,9));q=(f-CUT[i])/FPS-.05
            for k in range(3): g=.38+.62*min(max((q-ON[k]+.10)/.12,0),1);I.paste(Image.open(P_(f,f"_{k}")).convert("RGB").point([int(v*g) for v in range(256)]*3),(0,y0+k*(h+6)))
            I.save(P_(f,"_w"),"PNG");os.replace(P_(f,"_w"),P_(f));[os.remove(P_(f,f"_{k}")) for k in range(3)]
    else: go(n)
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan:
        print(NF,"장",round(NF/FPS,2),"초");[print(i,p[1],CUT[i],CUT[i+1],round((CUT[i+1]-CUT[i])/FPS,2),"초") for i,p in enumerate(PL)];return
    import ep6_scenes as Z;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"));L=[int(q) for q in a.list.split(",")] if a.list else list(range(x,min(y,NF),a.step))
    for i in range(len(PL)): bake(Z,a.out,i,[f for f in L if CUT[i]<=f<CUT[i+1]],W,Hh,a.spp)
if __name__=="__main__": main()
