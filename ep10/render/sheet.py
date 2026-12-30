import cv2,glob,numpy as np,sys
f=sorted(glob.glob(sys.argv[1]));w=int(sys.argv[3]);n=int(sys.argv[4]);print(len(f))
I=[]
for x in f:
    a=cv2.resize(cv2.imread(x),(w,w*16//9),interpolation=3);cv2.putText(a,x.split('/')[-1][:-4],(5,w*16//9-6),0,.7,(0,255,255),2);I.append(a)
while len(I)%n: I.append(I[0]*0)
for k in range(0,len(I),2*n):
    cv2.imwrite(f'{sys.argv[2]}{k//(2*n)}.jpg',np.vstack([np.hstack(I[j:j+n]) for j in range(k,min(k+2*n,len(I)),n)]))
