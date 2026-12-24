"""젓가락 편 전체 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python ep7_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8]   |   --plan 으로 시간표만 본다"""
import sys,os,argparse,time,json,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=json.load(open(H+"/ep7_len.json"))                                   # 문장 길이
G=[.16,.62,.26,.26,.16,.34,.20,.28,.34,.50,.26,.36,.95]                 # 문장 뒤 쉼
T0=[];t=.05
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS));N_=len(D);A=lambda i,x:T0[i]+x;E_=lambda i:T0[i]-.05
# (시작 시각, 장면). 장면 안의 움직임은 장면이 시작한 뒤의 초로 맞춘다
PL=[(0,"튕김"),(E_(1),"꽝"),(E_(2),"놋"),(A(2,D[2]-2.30),"망치"),(E_(3),"금지"),(E_(4),"플라스틱"),(E_(5),"쇠상"),(E_(6),"안됨"),(A(6,2.30),"안됨2"),(E_(7),"판"),(A(7,1.40),"꽝2"),(A(7,2.58),"잘림"),(E_(8),"비용"),(E_(9),"쌓임"),(E_(10),"무덤"),(E_(11),"세모양"),(E_(12),"끝")]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
def at(f):
    i=max(k for k in range(len(PL)) if CUT[k]<=f);return PL[i][1],(f-CUT[i])/max(CUT[i+1]-CUT[i]-1,1),i
def bake(Z,out,i,F,W,Hh,spp):
    """장면 하나를 한 번만 짓고 그 안의 장들을 굽는다"""
    n=PL[i][1];P_=lambda f,x="":f"{out}/{f:05d}{x}.png";F=[f for f in F if not os.path.exists(P_(f))]
    if not F: return
    t=time.time();fn=Z.SH[n]();print(n,"짓기",round(time.time()-t,1),flush=True)
    for f in F: t=time.time();u=at(f)[1];fn(u,(f-CUT[i])/FPS);Z.C.render(P_(f,"_w"),(W,Hh),spp);os.replace(P_(f,"_w"),P_(f));print(f,n,round(u,3),round(time.time()-t,1),"초",flush=True)
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan:
        print(NF,"장",round(NF/FPS,2),"초");[print(i,p[1],CUT[i],CUT[i+1],round((CUT[i+1]-CUT[i])/FPS,2),"초") for i,p in enumerate(PL)];return
    import ep7_scenes as Z;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"));L=[int(q) for q in a.list.split(",")] if a.list else list(range(x,min(y,NF),a.step))
    for i in range(len(PL)): bake(Z,a.out,i,[f for f in L if CUT[i]<=f<CUT[i+1]],W,Hh,a.spp)
if __name__=="__main__": main()
