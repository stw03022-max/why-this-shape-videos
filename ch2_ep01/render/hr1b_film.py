"""'잘못 고르면' 1편(물 찬 교실, 둘러보기형) 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python hr1b_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8] | --plan"""
import sys,os,argparse,time,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=[4.434,1.834,2.322,1.456,3.305,1.033,1.103,2.415,1.939,1.312,0.929,1.927,1.360]     # 문장 길이
G=[.34,.55,.22,.85,.10,.22,.40,.80,2.10,1.30,2.75,.40,1.55]                               # 문장 뒤 쉼(물방울, 노크, 벨은 소리 자리로 길게)
T0=[];t=.06
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS));A=lambda i,x:T0[i]+x;E_=lambda i:T0[i]-.05;Z_=lambda i:T0[i]+D[i]
KNOCK=[round(Z_(8)+.62+k,3) for k in(0,.42,.84)];RING=Z_(9)+.34;RISE=Z_(10)+.10;CEIL=RISE+1.25;SECOND=[.80]      # 두드림, 종, 물이 거세짐, 천장(물방울은 그대로)
PL=[(0,"눈뜸"),(E_(1)-.10,"종이옴"),(E_(2),"천장물"),(E_(4),"칠판"),(E_(5),"끊긴글"),(E_(7)-.12,"쪽지"),(KNOCK[0]-.25,"노크"),(RING,"벨"),(RISE,"차오름"),(CEIL,"천장그대로"),(E_(11),"앞문W"),(A(11,SECOND[0]),"천장"),(E_(12),"두문")]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
def at(f): i=max(k for k in range(len(PL)) if CUT[k]<=f);return PL[i][1],(f-CUT[i])/max(1,CUT[i+1]-CUT[i]-1),i
def bake(Z,out,i,F,W,Hh,spp):
    n=PL[i][1];P_=lambda f,x="":f"{out}/{f:05d}{x}.png";F=[f for f in F if not os.path.exists(P_(f))]
    if not F : return
    Z.T_[0]=CUT[i]/FPS;Z.KN[:]=[k-CUT[6]/FPS for k in KNOCK];t=time.time();fn=Z.SH[n]();print(n,"짓기",round(time.time()-t,1),flush=True)
    for f in F: t=time.time();fn(at(f)[1],(f-CUT[i])/FPS);Z.C.render(P_(f,"_w"),(W,Hh),spp);os.replace(P_(f,"_w"),P_(f));print(f,n,round(time.time()-t,1),"초",flush=True)
def main():
    a=argparse.ArgumentParser();a.add_argument("out",nargs="?",default="x");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--threads",type=int,default=0);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan:
        print(NF,"장",round(NF/FPS,2),"초");[print(i,p[1],CUT[i],CUT[i+1],round((CUT[i+1]-CUT[i])/FPS,2),"초") for i,p in enumerate(PL)];return
    import hr1_scenes as Z;R=Z.C.reset
    def reset():
        s=R()
        if a.threads: s.render.threads_mode="FIXED";s.render.threads=a.threads
        return s
    Z.C.reset=reset;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"));L=[int(q) for q in a.list.split(",")] if a.list else list(range(x,min(y,NF),a.step))
    for i in range(len(PL)): bake(Z,a.out,i,[f for f in L if CUT[i]<=f<CUT[i+1]],W,Hh,a.spp)
if __name__=="__main__": main()
