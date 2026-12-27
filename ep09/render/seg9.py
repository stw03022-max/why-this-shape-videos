import sys,subprocess as sp,cv2;cv2.setNumThreads(1)
import film9
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];film9.init()
p=sp.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","24","-i","-","-c:v","libx264","-crf","13","-preset","veryfast","-pix_fmt","yuv420p","-threads","1","-vf","scale=out_color_matrix=bt709","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",o],stdin=sp.PIPE)
for n in range(a,b): p.stdin.write(film9.frame(n).tobytes())
p.stdin.close();assert p.wait()==0;print(o,b-a,"완료")
