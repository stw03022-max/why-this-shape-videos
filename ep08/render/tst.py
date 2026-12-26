import sys;sys.path.insert(0,"/home/user/why-this-shape-videos/ep08/render");import comp8 as c,cv2,numpy as np,os
_l=c.layer
def layer(k,i):
    try: return _l(k,i)
    except Exception:
        d={"F5":"t5s","F6b":"t6","F8b":"t8","F9a":"t5b","F2":"t1","F4":"t4","F10":"t2","F8a":"t7","R9":"m8","R7":"m6","F6c":"t5"}[k];f=sorted(x for x in os.listdir(d) if x.endswith("png"));g=min(f,key=lambda x:abs(int(x[:4])-i));a=cv2.imread(d+"/"+g,-1).astype("f4");a=cv2.resize(a,(1080,1920));return a[...,:3]*a[...,3:]/255,a[...,3:]/255
c.layer=layer;_j=c.J
import json
def J(k,i):
    try: return _j(k,i)
    except Exception:
        d={"F8b":"t8","F9a":"t5b","R9":"m8","R7":"m6","F6c":"t5"}[k];f=sorted(x for x in os.listdir(d) if x.endswith("json"));return json.load(open(d+"/"+min(f,key=lambda x:abs(int(x[:4])-i))))
c.J=J
r=[cv2.resize(c.frame(int(x)),(360,640),interpolation=3) for x in sys.argv[1].split(",")];cv2.imwrite("q.png",np.hstack(r))
