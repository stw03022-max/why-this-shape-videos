import cv2,numpy as np
rng=np.random.default_rng(3)
def f(n,wood=.09,size=None,bg=(205,201,197.)):
    c=cv2.imread(f"g/{n}.png",-1).astype("f4")
    if size: c=cv2.resize(c,size,interpolation=cv2.INTER_AREA)
    a=c[...,3:]/255;H,W=a.shape[:2];k=lambda x,y:(lambda q:q/q.std())(cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype("f4"),(0,0),x,sigmaY=y))
    r=(c[...,2]>c[...,0]*1.35).astype("f4")[...,None];x=c[...,:3]*(1+r*(wood*k(1.,20)+wood*k(20,20))[...,None])*(1-.15*r);x=x*(1+.05*k(3,3)[...,None])
    o=(x*a+np.array(bg)*(1-a)).clip(0,255);print(n,o.shape);h=(-H)%64;w=(-W)%64;o=np.pad(o,((0,h),(0,w),(0,0)),mode="edge");cv2.imwrite(f"g/{n}_in.png",o.astype("u1"))
for n in("roof","crank","station","bridge","loco"): f(n)
f("roofman",.0)
for i in range(8): f(f"R{i}",0,bg=(190,186,182.))
