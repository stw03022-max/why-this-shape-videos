import cv2,numpy as np,json
r=np.random.default_rng(2)
def grain(m,g=5): h,w=m.shape[:2];return (m+r.normal(0,g,(h,w,1))+cv2.resize(r.normal(0,1,(h//6,w//6)),(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*3).clip(0,255)
v=cv2.imread("g/rent.png",-1).astype("f4");h,w=v.shape[:2];b=np.full((h,w,3),(226,232,234),"f4")
for y in range(0,h,64): cv2.line(b,(0,y),(w,y),(188,196,200),3)
a=v[...,3:]/255;sh=cv2.GaussianBlur(np.roll(a[...,0],(26,18),(0,1)),(0,0),12)[...,None]*.35;cv2.imwrite("g/rent_in.png",grain((b*(1-sh))*(1-a)+v[...,:3]*a))
W,H=832,1216;m=np.full((H,W,3),(40,112,236),"f4")
for x in(96,W-96): cv2.line(m,(x,0),(x,H),(24,84,190),5)
for y in range(0,H,152): cv2.line(m,(0,y),(W,y),(30,96,206),4)
cv2.rectangle(m,(0,120),(W,196),(30,28,28),-1);cv2.rectangle(m,(0,1010),(W,1086),(30,28,28),-1);cv2.rectangle(m,(372,104),(470,212),(52,50,50),-1);cv2.rectangle(m,(372,994),(470,1102),(52,50,50),-1)
s=np.zeros((H,W),"f4");cv2.rectangle(s,(112,372),(732,846),1,-1);s=cv2.GaussianBlur(s,(0,0),14)[...,None];m=m*(1-s*.35);cv2.rectangle(m,(104,360),(724,832),(240,243,244),-1)
for x in range(116,716,16): cv2.line(m,(x,374),(x+9,374),(150,150,155),3);cv2.line(m,(x,818),(x+9,818),(150,150,155),3)
for y in range(376,816,16): cv2.line(m,(118,y),(118,y+9),(150,150,155),3);cv2.line(m,(710,y),(710,y+9),(150,150,155),3)
cv2.imwrite("g/label_in.png",grain(m))
t=np.full((H,W,3),(214,176,70),"f4")
for x in range(0,W,52): cv2.line(t,(x,0),(x,H),(234,204,116),2)
for y in range(0,H,52): cv2.line(t,(0,y),(W,y),(234,204,116),2)
cv2.rectangle(t,(96,0),(150,H),(130,70,24),-1);yy,xx=np.mgrid[0:H,0:W].astype("f4");c=0
for k in range(5): p=r.uniform(0,6.28,4);f=r.uniform(.028,.05,2);c=c+np.sin(xx*f[0]+2.2*np.sin(yy*f[1]*.7+p[0])+p[1])*np.sin(yy*f[1]+2.2*np.sin(xx*f[0]*.6+p[2])+p[3])
c=np.exp(-(c/.32)**2)[...,None];t=cv2.remap(t,xx+6*np.sin(yy/34),yy+6*np.sin(xx/41),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);cv2.imwrite("g/top_in.png",grain(t*(1-c*.6)+np.array([255,252,238])*c*.6))
q=", raw photo, realistic, highly detailed, sharp"
json.dump([dict(n="rent",i="g/rent_in.png",f=.5,s=3,p="photo of many colorful orange yellow red and blue life jackets hanging in rows on metal rails against a white wooden wall at a water park rental shop, foam life vests with black straps, bright summer sunlight, no people"+q),
dict(n="label",i="g/label_in.png",f=.55,s=3,p="close-up photo of the inside of an orange life jacket, blank white fabric label with stitched edges sewn on orange nylon fabric, black webbing straps with buckles, soft daylight, nothing written"+q),
dict(n="top",i="g/top_in.png",f=.58,s=3,p="top-down photo of clear bright blue swimming pool water with white sunlight caustics rippling over small light blue tiles and a dark blue lane line, summer, empty, no people"+q)],open("j8.json","w"))
