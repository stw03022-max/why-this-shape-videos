"""완성 처리를 구간별로: python ep4_seg.py 그림폴더 시작 끝 나올.mp4"""
import sys,os,subprocess as sp,numpy as np;from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import ep3_finish as F,ep4_finish as G,burst_finish,fastgrade;burst_finish.grade=fastgrade.grade
F.E,F.A,F.CAP,F.captions,F.DUR=G.E,G.A,G.CAP,G.captions,G.DUR
F.PUN=[(0,2.42),(1,1.2),(2,4.58),(3,.74),(4,1.34),(6,5.7),(8,2.8),(9,2.18),(10,4.14),(11,3.72),(14,2.02),(17,2.86)]
if __name__=="__main__":
    d,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r","24","-i","-","-threads","1","-c:v","libx264","-crf","15","-preset","veryfast","-pix_fmt","yuv420p",o],stdin=sp.PIPE)
    for f in range(a,b): p.stdin.write(F.finish((f,np.asarray(Image.open(f"{d}/{f:05d}.png").convert("RGB")))))
    p.stdin.close();p.wait();print(a,b,"완료")
