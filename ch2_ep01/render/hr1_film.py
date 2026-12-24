"""'잘못 고르면' 1편(물 찬 교실) 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python hr1_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8] | --plan"""
import sys,os,argparse,time,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=[4.434,3.305,1.033,1.103,1.242,4.270,1.916,1.451,4.122,2.151,2.554,4.219,1.300,1.161]     # 문장 길이
G=[.36,.10,.22,.95,1.30,.86,.95,1.15,.16,.34,.42,.22,.22,1.05]                               # 문장 뒤 쉼(종, 터짐, 가라앉음은 소리 자리로 길게)
T0=[];t=.06
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS));A=lambda i,x:T0[i]+x;E_=lambda i:T0[i]-.05;Z_=lambda i:T0[i]+D[i]
RING=Z_(3)+.16;BURST=Z_(6)+.10;SINK=BURST+.52;REW=Z_(7)+.72        # 종이 울리는 때, 문이 터지는 때, 물에 잠기는 때, 되감는 때
PL=[(0,"눈뜸"),(E_(1),"칠판"),(E_(2),"끊긴글"),(RING,"벨"),(A(4,1.22),"차오름"),(E_(5),"앞문"),(A(5,2.02),"천장"),(E_(6),"터짐"),(SINK,"물속"),(REW,"되감기"),(E_(8),"시험지"),(E_(9),"문틈"),(E_(10),"오름"),(A(10,1.40),"솟음"),(A(11,.98),"승강장문"),(A(11,2.46),"옆칸"),(E_(12),"손잡이"),(E_(13),"끝")]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
def at(f): i=max(k for k in range(len(PL)) if CUT[k]<=f);return PL[i][1],(f-CUT[i])/max(1,CUT[i+1]-CUT[i]-1),i
def rew(f):
    """되감기: 물속 끝에서 문이 터지기 전까지 거꾸로 훑는다"""
    i=9;u=(f-CUT[i])/max(1,CUT[i+1]-CUT[i]-1);return int(round(np.interp(u,[0,.45,1],[CUT[9]-1,int(BURST*FPS),CUT[6]+4])))
def bake(Z,out,i,F,W,Hh,spp):
    n=PL[i][1];P_=lambda f,x="":f"{out}/{f:05d}{x}.png";F=[f for f in F if not os.path.exists(P_(f))]
    if not F or n=="되감기": return
    Z.T_[0]=CUT[i]/FPS;Z.BT[0]=BURST-CUT[7]/FPS;t=time.time();fn=Z.SH[n]();print(n,"짓기",round(time.time()-t,1),flush=True)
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
