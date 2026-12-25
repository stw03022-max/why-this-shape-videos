"""시험: python t9.py 나올폴더 장면:초:u ..."""
import sys,time,warnings;warnings.filterwarnings("ignore");import ep8_scenes as Z
o=sys.argv[1];last=None
for a in sys.argv[2:]:
    n,q,u=a.split(":")
    if n!=last: fn=Z.SH[n]();last=n
    t=time.time();fn(float(u),float(q));Z.C.render(f"{o}/{n}_{float(q):05.2f}.png",(324,576),6);print(n,q,round(time.time()-t,1),flush=True)
