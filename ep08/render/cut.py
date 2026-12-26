"""AI 선수 그림을 오려 낸다. python cut.py 그림이름"""
import cv2,numpy as np,sys
m=cv2.imread(f"o/{sys.argv[1]}.png").astype("f4");q=cv2.resize(cv2.imread("g/manc.png",-1)[...,3],m.shape[1::-1]);H,W=q.shape
near=cv2.dilate((q>40).astype("u1"),np.ones((43,43)));g=np.full((H,W),cv2.GC_BGD,"u1");g[near>0]=cv2.GC_PR_BGD;g[cv2.dilate((q>40).astype("u1"),np.ones((9,9)))>0]=cv2.GC_PR_FGD;g[cv2.erode((q>40).astype("u1"),np.ones((25,25)))>0]=cv2.GC_FGD
a=np.zeros((1,65));b=a.copy();cv2.grabCut(m.astype("u1"),g,None,a,b,8,cv2.GC_INIT_WITH_MASK);k=((g==1)|(g==3)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3)));n,l,s,_=cv2.connectedComponentsWithStats(k);k=(l==1+np.argmax(s[1:,4])).astype("f4");al=cv2.GaussianBlur(cv2.erode(k,np.ones((3,3))),(0,0),1.1)
x=((m-118)*1.08+118)*.92*np.array([1.03,1.,.98]);full=np.zeros((2688,1536,4),"f4");full[1056:2688,436:1252]=cv2.resize(np.dstack([x.clip(0,255),al*255]),(816,1632),interpolation=cv2.INTER_CUBIC).clip(0,255);cv2.imwrite("g/man_cut.png",full.astype("u1"))
cv2.imwrite("q.png",np.hstack([m,x*al[...,None]+np.array([60,40,30.])*(1-al[...,None])]).clip(0,255).astype("u1"))
