import sys;from film12 import *
load();bgs()
for a in sys.argv[1:]:
    n,u=a.split(':');cv2.imwrite(f't/{n}_{u}.jpg',np.clip(globals()['c_'+n](float(u)),0,255).astype('u1'))
