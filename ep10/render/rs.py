import cv2,numpy as np,sys
A=[]
for n in sys.argv[2:]:
    m=cv2.imread(n,-1).astype("f4");a=m[...,3:]/255 if m.shape[2]==4 else 1;m=m[...,:3]*a+np.array([150,130,90])*(1-a);h=int(sys.argv[1]);A.append(cv2.resize(m,(int(m.shape[1]*h/m.shape[0]),h),interpolation=cv2.INTER_AREA))
cv2.imwrite("ref.jpg",np.hstack(A))
