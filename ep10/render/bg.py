"""정면 수영장, 물속 배경 밑그림 (832x1216)"""
import cv2,numpy as np,json
W,H=832,1216;r=np.random.default_rng(1)
def fin(m,n,g=5):
    z=r.normal(0,g,(H,W,1))+cv2.resize(r.normal(0,1,(H//6,W//6)),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*3;cv2.imwrite(f"g/{n}_in.png",(m+z).clip(0,255))
m=np.zeros((H,W,3),"f4");m[:]=(214,222,224);m[:70]=(150,158,160)
m[400:612]=(150,172,128)                                                     # 아래쪽 초록 타일
for y in range(80,612,18): cv2.line(m,(0,y),(W,y),(188,198,198) if y<400 else (126,148,106),1)
for x in range(0,W,18): cv2.line(m,(x,80),(x,400),(192,202,202),1);cv2.line(m,(x,400),(x,612),(128,150,108),1)
cv2.rectangle(m,(0,392),(W,404),(110,130,92),-1)
wl=np.zeros((H,W),"u1")
for cx in(140,416,692):
    cv2.rectangle(wl,(cx-72,205),(cx+72,372),255,-1);cv2.ellipse(wl,(cx,205),(72,72),0,180,360,255,-1)
fr=cv2.dilate(wl,np.ones((17,17)));m[fr>0]=(196,204,206);m[wl>0]=(252,248,240)
for cx in(140,416,692):
    for x in(-36,0,36): cv2.line(m,(cx+x,135 if x==0 else 143),(cx+x,372),(150,160,162),4)
    for y in(205,260,316): cv2.line(m,(cx-72,y),(cx+72,y),(150,160,162),4)
    cv2.rectangle(m,(cx-84,372),(cx+84,384),(226,232,234),-1)
m[612:712]=np.linspace(176,206,100)[:,None,None]*np.array([.97,.99,1.0])       # 물가 바닥
for i in range(-30,31): cv2.line(m,(int(416+i*34),612),(int(416+i*50),712),(158,166,170),1)
for y in(628,648,676): cv2.line(m,(0,y),(W,y),(158,166,170),1)
m[704:716]=(232,238,240);m[716:733]=(176,170,120)
t=np.linspace(0,1,H-733)[:,None,None];m[733:]=np.array([168,158,72])*(1-t)+np.array([150,132,40])*t                     # 물
for cx in(140,416,692):
    for y in range(740,1150,7): d=(y-733)/420;w=int(70*(1-.5*d)*r.uniform(.4,1.1));x=int(cx+r.normal(0,10));cv2.line(m,(x-w,y),(x+w,y),tuple(float(v) for v in m[y,5]*(.35+.4*d)+np.array([245,244,236])*(.65-.4*d)),3)
for _ in range(420): y=int(733+470*r.random()**.8);w=int(8+50*(y-733)/470);x=int(r.uniform(0,W));cv2.line(m,(x-w,y),(x+w,y),tuple(float(v) for v in m[y,3]*r.choice([.84,1.16])),1+int((y-733)/200))
fin(m,"pool")
y=np.linspace(0,1,H)[:,None,None];u=(np.array([225,214,130])*(1-y)**2+np.array([176,142,38])*(1-(1-y)**2))*np.ones((1,W,1));u=u.astype("f4").copy()
for i in range(9): x=r.uniform(-50,W+50);l=np.zeros((H,W),"f4");cv2.fillPoly(l,[np.int32([(x,0),(x+45,0),(x+150-300*(x/W<.5)*0,H*.8),(x+20,H*.8)])],1);u+=cv2.GaussianBlur(l,(0,0),14)[...,None]*22*(1-y)
for k in range(150): yy=int(130*r.random()**1.4);x=int(r.uniform(0,W));w=int(20+60*r.random());cv2.ellipse(u,(x,yy),(w,3+int(yy/22)),r.uniform(-6,6),0,360,(252,250,232) if r.random()<.6 else (206,186,96),-1)
u[:135]=cv2.GaussianBlur(u,(0,0),2)[:135]
fl=965;q=np.linspace(0,1,H-fl)[:,None,None];u[fl:]=np.array([172,150,66])*(1-q)+np.array([196,182,112])*q
for i in range(-26,27): cv2.line(u,(int(416+i*30),fl),(int(416+i*92),H),(158,138,60),2)
for i in range(9): yy=int(fl+(H-fl)*(i/8)**1.8);cv2.line(u,(0,yy),(W,yy),(158,138,60),2)
cv2.fillPoly(u,[np.int32([(404,fl),(428,fl),(462,H),(370,H)])],(92,70,30));fin(u,"under",4)
D=json.load(open("j4.json"));D=[d for d in D if d["n"] not in("pool","under")]
q="raw photo, film photography, realistic, highly detailed, no people"
json.dump([dict(n="pool",i="g/pool_in.png",f=.6,s=3,p="photo of an old 1940s british indoor swimming pool hall, straight-on front view, white and green ceramic tiled wall, three tall arched windows with soft daylight, white tiled pool deck, calm turquoise water with window reflections, "+q),dict(n="under",i="g/under_in.png",f=.62,s=3,p="underwater photo inside an empty old swimming pool, bright rippling water surface above, sun rays through clear turquoise water, white tiled floor with a dark lane line, "+q)]+D,open("j4.json","w"));print([d["n"] for d in json.load(open("j4.json"))])
