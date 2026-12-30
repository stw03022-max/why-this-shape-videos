"""python all12.py k 전체갯수 : 155번 칸부터 끝까지 나눠 굽기 (있으면 건너뜀)"""
import sys;from film12 import *
k,m=map(int,sys.argv[1:3]);load();bgs();cv2.setNumThreads(1)
for n in range(k,int(round(END*24)),m):
    if os.environ.get('SKIP') and 27.6<n/24<31.4: continue
    p=f"fr/{n:04d}.jpg"
    if os.path.exists(p): continue
    cv2.imwrite(p+".tmp.jpg",ff(n) if n/24>=CUTS[0][0] else S1.frame(n),[1,95]);os.replace(p+".tmp.jpg",p)
