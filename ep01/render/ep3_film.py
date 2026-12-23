"""비행기 창문 편 전체 시간표와 굽기. 같은 번호의 장은 어느 컴퓨터에서 구워도 같다.
python ep3_film.py 폴더 --frames 0:480 [--step 1 --size 648x1152 --spp 8]   |   --plan 으로 시간표만 본다"""
import sys,os,argparse,time,json,numpy as np;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+"/../scripts",H]
FPS=24
D=[4.259,8.549,3.738,5.780,5.188,3.411,3.320,4.145,5.172,2.496,7.857,3.648,6.637,1.637,3.541,3.727,5.376,2.299]     # 문장 길이
G=[.22,.30,.34,.36,.22,.40,.26,.20,.12,1.15,.30,.20,.24,.24,.34,.34,.28,1.5]                                          # 문장 뒤 쉼
T0=[];t=.06
for a,b in zip(D,G): T0.append(round(t,3));t+=a+b
NF=int(round(t*FPS))
A=lambda i,x:T0[i]+x
# (시작 시각, 장면, [(시각,u)...]) 말의 낱말에 움직임을 맞춘다
PL=[(0,"창",[(0,0),(A(0,2.35),.40),(A(0,3.75),.66),(A(1,0),1)]),
 (A(1,-.05),"비행",[(A(1,-.05),0),(A(1,3.25),1)]),
 (A(1,3.25),"부풂1",[(A(1,3.25),0),(A(1,6.6),.30),(A(1,8.2),.78),(A(2,-.05),1)]),
 (A(2,-.05),"레이더",[(A(2,-.05),0),(A(2,2.84),.55),(A(3,-.05),1)]),
 (A(3,-.05),"고침",[(A(3,-.05),0),(A(3,3.2),1)]),
 (A(3,3.2),"레이더2",[(A(3,3.2),0),(A(3,5.0),.55),(A(4,-.05),1)]),
 (A(4,-.05),"시험장",[(A(4,-.05),0),(A(4,1.84),.10),(A(4,3.2),.625),(A(4,4.3),1),(A(5,-.05),1.0)]),
 (A(5,-.05),"둘",[(A(5,-.05),0),(A(6,-.05),1)]),
 (A(6,-.05),"물채움",[(A(6,-.05),0),(A(6,3.1),.9),(A(7,-.05),1)]),
 (A(7,-.05),"풍선",[(A(7,-.05),0),(A(7,1.26),.45),(A(8,-.05),1)]),
 (A(8,-.05),"넣고빼기",[(A(8,-.05),0),(A(9,1.40)-82/FPS,1)]),
 (A(9,1.40)-82/FPS,"물속",[(A(9,1.40)-82/FPS,0),(A(9,1.40)+74/FPS,1)]),
 (A(10,-.05),"흐름둥근",[(A(10,-.05),0),(A(10,3.9),1)]),
 (A(10,3.9),"흐름네모",[(A(10,3.9),0),(A(10,5.28),.45),(A(10,7.2),.85),(A(11,-.05),1)]),
 (A(11,-.05),"시험장2",[(A(11,-.05),0),(A(12,-.05),1)]),
 (A(12,-.05),"부풂",[(A(12,-.05),.15),(A(12,2.1),.35),(A(12,2.9),.85),(A(12,3.85),.95)]),
 (A(12,3.85),"단단",[(A(12,3.85),0),(A(12,4.5),.22),(A(12,5.2),.55),(A(12,5.9),.85),(A(13,-.05),1)]),
 (A(13,-.05),"한대",[(A(13,-.05),.1),(A(14,-.05),.9)]),
 (A(14,-.05),"횟수",[(A(14,-.05),0),(A(14,2.7),.62),(A(15,-.05),1)]),
 (A(15,-.05),"둥글게",[(A(15,-.05),0),(A(15,.62),.40),(A(15,1.5),.64),(A(16,-.05),1)]),
 (A(16,-.05),"창가",[(A(16,-.05),0),(A(16,1.3),.10),(A(16,4.6),.90),(A(17,-.05),1)]),
 (A(17,-.05),"노을",[(A(17,-.05),0),(NF/FPS,1)])]
CUT=[int(round(p[0]*FPS)) for p in PL]+[NF]
def at(f):
    i=max(k for k in range(len(PL)) if CUT[k]<=f);t=f/FPS;k=PL[i][2];return PL[i][1],float(np.interp(t,[x[0] for x in k],[x[1] for x in k])),i
def main():
    a=argparse.ArgumentParser();a.add_argument("out");a.add_argument("--frames",default=f"0:{NF}");a.add_argument("--step",type=int,default=1);a.add_argument("--size",default="648x1152");a.add_argument("--spp",type=int,default=8);a.add_argument("--plan",action="store_true");a=a.parse_args()
    if a.plan:
        print(NF,"장",round(NF/FPS,2),"초");[print(i,p[1],CUT[i],CUT[i+1],round((CUT[i+1]-CUT[i])/FPS,2),"초") for i,p in enumerate(PL)];return
    import ep3_scenes as Z;from PIL import Image;C=Z.C;W,Hh=map(int,a.size.split("x"));os.makedirs(a.out,exist_ok=True);x,y=map(int,a.frames.split(":"))
    for f in range(x,min(y,NF),a.step):
        p=f"{a.out}/{f:05d}.png";n,u,i=at(f);Z.W[0]=(f-CUT[i])/(CUT[i+1]-CUT[i])
        if os.path.exists(p) or n=="물속": continue          # 물속 장면은 burst_tank.py 로 따로 굽는다
        t=time.time();tmp=p[:-4]+"_t.png"
        if n=="둘":   # 위는 고친 비행기, 아래는 시험 비행기
            I=Image.new("RGB",(W,Hh),(4,6,9))
            for k,(z,v) in enumerate((("고침",.80+.15*u),("시험장",1.))):
                (Z.SH[z][0](v) if k==0 else Z.s_test(.02+.12*u,True));q=bpy_cam(Z);q.lens*=1. if k else 1.05;h=(Hh-6)//2;C.render(tmp,(W,h//2*2),a.spp);I.paste(Image.open(tmp).convert("RGB"),(0,k*(Hh//2+3)))
            I.save(p);os.remove(tmp)
        else: Z.SH[n][0](u);C.render(tmp,(W,Hh),a.spp);os.replace(tmp,p)
        print(f,n,round(u,3),round(time.time()-t,1),"초",flush=True)
def bpy_cam(Z): return Z.bpy.context.scene.camera.data
if __name__=="__main__": main()
