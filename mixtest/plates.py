import cv2,numpy as np
p=cv2.imread("in/pre.png");k=1536/800
# 하늘: 차 위쪽 / 지평선: 앞유리와 벽 사이 띠
sky=p[0:int(360*k),0:int(705*k)];sky=np.hstack([sky,sky[:,::-1]]);sky=np.hstack([sky,sky])
tr=p[int(490*k):int(536*k),int(520*k):int(712*k)];print(tr.shape)
W=sky.shape[1];t2=np.hstack([tr,tr[:,::-1]]);t2=np.hstack([t2]*(W//t2.shape[1]+1))[:,:W]
# 하늘 아래 끝에서 띠 위 색으로 부드럽게 잇기
mid=cv2.resize(sky[-40:],(W,170),interpolation=cv2.INTER_CUBIC);b=np.linspace(0,1,170)[:,None,None];mid=(mid*(1-b)+cv2.GaussianBlur(t2[:6].mean(0,keepdims=True).repeat(170,0).astype("f4"),(0,0),25)*b)
# 띠를 원래 비율로: 가로로 조금 늘려 반복이 덜 보이게
out=np.vstack([sky.astype("f4"),mid.astype("f4"),t2.astype("f4")]);cv2.imwrite("back.png",out.clip(0,255).astype("u1"));print("back",out.shape,"띠",t2.shape[0])
g=p[int(1185*k):int(1420*k),int(160*k):int(640*k)].astype("f4");lo=cv2.GaussianBlur(g,(0,0),90);g=(g-lo+lo.mean((0,1))).clip(0,255);g=cv2.resize(g,(1024,1024),interpolation=cv2.INTER_CUBIC);cv2.imwrite("asph.png",g.astype("u1"));print("바닥색",g.mean((0,1)))
