"""관중석 배경 선수의 옷: 글자를 지운 자리를 천과 주름으로 다시 칠함"""
import cv2,numpy as np
P="../plates/game2.png";i=cv2.imread(P);S=4;x0,y0=160,330;c=cv2.resize(i[y0:680,x0:460],None,fx=S,fy=S,interpolation=2).astype("f4");k=S/2.5;h,w=c.shape[:2]
def poly(p,b=5): m=np.zeros((h,w),"f4");cv2.fillPoly(m,[np.int32(np.array(p)*k)],1.);return cv2.GaussianBlur(m,(0,0),b)[...,None]
yy,xx=np.mgrid[0:h,0:w].astype("f4")/k
u=np.clip((xx-262)/(585-262),0,1);sh=.80+.24*np.sin(np.pi*np.clip(u*.92+.06,0,1))**.7-.16*np.clip((u-.72)/.28,0,1)**1.5
sh+=.035*np.sin(xx*.085+yy*.030)+.025*np.sin(xx*.19-yy*.045+1)+.03*np.sin(yy*.05+xx*.02)*np.clip((yy-480)/130,0,1)
q=lambda x,y:np.median(c[int((y-12)*k):int((y+12)*k),int((x-9)*k):int((x+9)*k)].reshape(-1,3),0);print(q(290,520),q(400,640),q(555,300));cloth=(.5*q(290,520)+.5*q(400,640))*1.02*sh[...,None]/.98
rg=np.random.default_rng(1).normal(0,1,(h,w)).astype("f4");cloth+=cv2.GaussianBlur(rg,(0,0),3)[...,None]*14
c=c*(1-(m:=poly([(322,352),(432,356),(492,356),(588,350),(594,428),(580,520),(566,585),(562,625),(306,625),(312,520),(320,425)],14)))+cloth*m
skin=np.array([62,84,128.])*(1+.05*np.sin(xx*.1))[...,None]*(1-.10*np.clip((yy-340)/50,0,1))[...,None]
c=c*(1-(m:=poly([(428,350),(496,350),(464,392)],3)))+skin*m
for a,b in(((424,344),(464,398)),((500,344),(464,398))):
    l=np.zeros((h,w),"f4");cv2.line(l,tuple(int(v*k) for v in a),tuple(int(v*k) for v in b),1.,int(9*k),cv2.LINE_AA);l=cv2.GaussianBlur(l,(0,0),2)[...,None];c=c*(1-l)+np.array([84,92,92.])*l
i[y0:680,x0:460]=cv2.resize(c,(300,350),interpolation=3).clip(0,255);cv2.imwrite(P.replace("game2","game3"),i)
cv2.imwrite("/tmp/claude-0/s/884718978746/scratchpad/h/q.png",cv2.resize(i[y0:680,x0:460],None,fx=2.5,fy=2.5))
