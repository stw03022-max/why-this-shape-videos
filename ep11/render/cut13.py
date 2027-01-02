"""요즘 차, 걷는 사람, 바퀴, 다리 오리기와 다듬기. gr 폴더에서"""
import cv2,numpy as np,sys
sys.path.insert(0,"/home/user/why-this-shape-videos/ep11/render");import shot13 as S
def sv(n,m,a): cv2.imwrite(f"g/{n}.png",np.dstack([m,np.clip(a,0,1)*255]).clip(0,255).astype("u1"))
def cut(f,c,lo): q=cv2.imread(f);cv2.imwrite("g/_p.png",cv2.copyMakeBorder(q,c,c,c,c,cv2.BORDER_REPLICATE));return S.cutout("g/_p.png",lo=lo)
def hole(m,a,box,bg,tol=17):
    """안쪽에 남은 밋밋한 바탕을 뚫는다"""
    x0,y0,x1,y1=box;k=np.zeros(a.shape,"u1");k[y0:y1,x0:x1]=(np.abs(m[y0:y1,x0:x1]-np.array(bg)).max(2)<tol);k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)));return a*(1-cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3))).astype("f4"),(0,0),.8))
med=lambda m,x,y:np.median(m[y-6:y+6,x-6:x+6].reshape(-1,3),0)
# 차: 바퀴 사이 바닥은 그늘로
m,a=cut("g/suv_.png",110,9);h,w=a.shape;x=np.nonzero(a.max(0)>.5)[0];y=np.nonzero(a.max(1)>.5)[0];X0,X1,Y1=x[0],x[-1],y[-1];W_=X1-X0;yy,xx=np.mgrid[0:h,0:w]
g=((xx>X0+.168*W_)&(xx<X1-.168*W_)&(yy>Y1-.150*W_)).astype("f4");lum=m.mean(2);g*=(lum>42);g=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9))),(0,0),2.);a=a*(1-g);a[int(Y1-.018*W_):]=0;ed=((yy>Y1-.11*W_)&(lum>88)).astype("u1");a=a*(1-cv2.GaussianBlur(cv2.dilate(ed,np.ones((5,5))).astype("f4"),(0,0),.8));sv("suv",m,a)
# 걷는 사람: 다리 사이, 손잡이 사이
m,a=cut("o/walk.png",100,7);bg=[med(m,120,y) for y in(300,1100)];b=np.median(m[1050:1110,150:190].reshape(-1,3),0);h,w=a.shape;print("사람",h,w)
for x0,y0,x1,y1,sx,sy in((371,1070,441,1214,410,1150),(300,796,356,846,330,815)): a=hole(m,a,(x0,y0,x1,y1),med(m,sx,sy),24)
sv("walk",m,a)
# 바퀴: 둥글게, 살 사이는 어둡게
m,a=cut("o/tire.png",90,9);h,w=a.shape;yy,xx=np.mgrid[0:h,0:w];cx,cy,r=522.3,524.6,345.;d=np.hypot(xx-cx,yy-cy);c=med(m,int(cx),150);k=((np.abs(m-cv2.GaussianBlur(m,(0,0),9)).max(2)<7)&(m.mean(2)>168)&(m.max(2)-m.min(2)<12)&(d<r*.76)&(d>r*.28)).astype("u1");k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((7,7)));k=cv2.GaussianBlur(cv2.dilate(k,np.ones((7,7))).astype("f4"),(0,0),1.5)[...,None]*0
m=m*(1-k)+np.array((34,32,30))*k;sv("tire",m,np.clip(r-d,0,1))
# 다리: 왼쪽을 보게 뒤집기
m,a=cut("o/shoe.png",80,7);h,w=a.shape;f=m;ch=f[...,2]-f[...,0];bgm=cv2.GaussianBlur(f,(0,0),2);z=np.zeros((h,w),"u1");z[80:660,300:560]=((bgm[...,2]-bgm[...,0])[80:660,300:560]<20)&(bgm.mean(2)[80:660,300:560]>150);z[:190]=0;z=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((9,9)));a=a*(1-cv2.GaussianBlur(cv2.dilate(z,np.ones((5,5))).astype("f4"),(0,0),.9));l,lb,st,_=cv2.connectedComponentsWithStats((a>.5).astype("u1"));a=a*cv2.GaussianBlur(cv2.dilate((lb==1+np.argmax(st[1:,4])).astype("u1"),np.ones((3,3))).astype("f4"),(0,0),.6);m=m[:,::-1].copy();a=a[:,::-1].copy();kk=np.zeros((h,w),"u1");kk[683:718,512:562]=1;m=cv2.inpaint(m.astype("u1"),kk,5,cv2.INPAINT_TELEA);sv("shoe",m,a)
r=[]
for n in("suv","walk","tire","shoe"):
    i=cv2.imread(f"g/{n}.png",-1).astype("f4");A=i[...,3:]/255;v=(i[...,:3]*A+np.array((60,120,90))*(1-A)).astype("u1");z=800/v.shape[0];r.append(cv2.resize(v,(int(v.shape[1]*z),800),interpolation=3))
cv2.imwrite("t.png",np.hstack(r)[:,:3178])
