import cv2,numpy as np
rng=np.random.default_rng(3)
m=cv2.imread("g/man.png",-1).astype("f4");a=m[...,3:]/255;cv2.imwrite("g/man_in.png",m[...,:3]*a+np.array([190,186,182.])*(1-a))
c=cv2.imread("g/cars.png",-1).astype("f4");a=c[...,3:]/255;H,W=a.shape[:2]
n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype("f4"),(0,0),1.2,sigmaY=26);n/=n.std();b=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype("f4"),(0,0),22);b/=b.std()  # 낡은 널빤지 결과 얼룩
red=((c[...,2]>c[...,0]*1.35)).astype("f4")[...,None];x=c[...,:3]*(1+red*(.09*n+.09*b)[...,None])*(1-.18*red)
cv2.imwrite("g/cars_in.png",(x*a+np.array([205,201,197.])*(1-a)).clip(0,255))
