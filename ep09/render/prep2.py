"""넓은 그림에서 얼굴과 발을 잘라 같은 사람으로 가까운 그림을 만든다"""
import cv2,numpy as np,json
def crop(n,c0,w0,c1,w1,out):
    m=cv2.imread(f"o/{n}.png");px=m.shape[1]/w0;x=m.shape[1]/2+(c1[0]-c0[0])*px;y=m.shape[0]/2-(c1[1]-c0[1])*px;h=w1*px/2;M=np.float32([[896/(2*h),0,-(x-h)*896/(2*h)],[0,896/(2*h),-(y-h)*896/(2*h)]]);cv2.imwrite(f"g/{out}_in.png",cv2.warpAffine(m,M,(896,896),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE))
crop("st50",(.05,.95),2.1,(.10,.30),.90,"feet");crop("si50",(.10,.15),2.2,(.02,.62),1.05,"bust")
J=[dict(n="bu50",i="g/bust_in.png",f=.45,p="photo portrait of a 1930s man with a blank deadpan face staring at the camera, cream knit hat with pompom, red knitted wool turtleneck sweater, skin texture, plain light grey background, sharp, realistic film photography",s=3),
dict(n="fe50",i="g/feet_in.png",f=.45,p="close-up photo of old brown leather roller skates with four wooden wheels, metal plate, cream wool socks, brown wool knickers, side view, plain light grey background, sharp, realistic film photography",s=3)]
json.dump(J,open("j3.json","w"))
