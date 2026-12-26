import cv2,numpy as np
rng=np.random.default_rng(3);c=cv2.imread("g/wide.png",-1).astype("f4");a=c[...,3:]/255;H,W=a.shape[:2]
n=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype("f4"),(0,0),.8,sigmaY=12);n/=n.std();b=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype("f4"),(0,0),14);b/=b.std();r=(c[...,2]>c[...,0]*1.35).astype("f4")[...,None]
x=c[...,:3]*(1+r*(.10*n+.12*b)[...,None])*(1-.18*r);o=(x*a+np.array([205,201,197.])*(1-a)).clip(0,255);p=np.full((640,1344,3),(205,201,197),"u1");p[96:544]=o.astype("u1");cv2.imwrite("g/wide_in.png",p)
