import cv2,numpy as np,json
m=cv2.imread("o/fans.png");P="/home/user/why-this-shape-videos/ep08/plates/";H,W=m.shape[:2];lab=cv2.cvtColor(m,cv2.COLOR_BGR2LAB).astype("f4")
bg=cv2.GaussianBlur(lab,(0,0),3);col=np.array([np.r_[lab[max(0,0):30,x].mean(0)] for x in range(W)])
d=np.sqrt(((lab-lab[20:21,:,:].mean(1,keepdims=True))**2*np.array([.25,1,1])).sum(2))
g=np.full((H,W),cv2.GC_PR_BGD,"u1");g[d>16]=cv2.GC_PR_FGD;g[:22]=0;g[:,:14]=0;g[:,-60:]=0
for x,y,r in((235,110,55),(190,360,110),(500,120,55),(520,380,120),(895,160,45),(910,420,110)): cv2.circle(g,(x,y),r,1,-1)
for a,b,y in((345,352,300),(690,740,500),(330,420,150),(600,790,150),(1062,1152,640)): g[:y,a:b]=0
a_=np.zeros((1,65));b_=a_.copy();cv2.grabCut(m,g,None,a_,b_,6,cv2.GC_INIT_WITH_MASK);k=((g==1)|(g==3)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)));k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((5,5)));k=cv2.erode(k,np.ones((3,3)))
al=cv2.GaussianBlur(k.astype("f4"),(0,0),1.1)*255;o=np.dstack([m,al])[:540];cv2.imwrite(P+"fans_cut.png",o.astype("u1"));json.dump([[30,350],[348,692],[735,1065]],open(P+"fans.json","w"))
l=o[...,3:]/255.;v=o[...,:3]*l+np.array([60,30,160])*(1-l)
for x in(30,350,348,692,735,1065): v[:,x]=255
cv2.imwrite("q.png",v)
