import sys,os,cv2,film13 as f
k,n=int(sys.argv[1]),int(sys.argv[2]);cv2.setNumThreads(1);f.load()
for i in range(178+k,1296,n):
    p=f"fr/{i:04d}.jpg"
    if not os.path.exists(p): cv2.imwrite("fr/t%d.jpg"%k,f.ff(i),[1,95]);os.replace("fr/t%d.jpg"%k,p)
