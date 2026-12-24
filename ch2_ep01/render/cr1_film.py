"""새 1편 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python cr1_film.py 폴더 --frames 0:480 [--list 1,2 --size 648x1152 --spp 8] | --plan"""
import sys,os,argparse,time,json;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24;PL=json.load(open(H+"/cr1_time.json"));NF=PL[-1][2]
if PL[-1][0]=="두문2": AT_=PL[-1][1]/FPS+PL[-1][3];PL[-2][2]=NF;PL.pop()      # 마지막 두 장면은 한 번에 이어 찍는다
def bake(Z,out,p,F,W,Hh,spp):
    n,a,b,s,d,sp=p;P_=lambda f,x="":f"{out}/{f:05d}{x}.png";F=[f for f in F if not os.path.exists(P_(f))]
    if not F: return
    if n=="암전":
        from PIL import Image;[Image.new("RGB",(W,Hh)).save(P_(f)) for f in F];return
    Z.TT=a/FPS;Z.T_[0]=a/FPS;Z.INFO.update(s=s,d=d,sp=sp);Z.AT["노크끝"]=AT_;t=time.time();fn=Z.CS[n]();print(n,"짓기",round(time.time()-t,1),flush=True)
    for f in F: t=time.time();fn((f-a)/max(1,b-a-1),(f-a)/FPS);Z.C.render(P_(f,"_w"),(W,Hh),spp);os.replace(P_(f,"_w"),P_(f));print(f,n,round(time.time()-t,1),"초",flush=True)
def main():
    a=argparse.ArgumentParser();a.add_argument("out",nargs="?",default="x");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--list");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--threads",type=int,default=0);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan: print(NF,"장");[print(*p,round((p[2]-p[1])/FPS,2),"초") for p in PL];return
    import cr1_scenes as Z;R=Z.C.reset
    def reset():
        s=R()
        if a.threads: s.render.threads_mode="FIXED";s.render.threads=a.threads
        return s
    Z.O.C.reset=reset;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"));L=[int(q) for q in a.list.split(",")] if a.list else list(range(x,min(y,NF),a.step))
    for p in PL: bake(Z,a.out,p,[f for f in L if p[1]<=f<p[2]],W,Hh,a.spp)
if __name__=="__main__": main()
