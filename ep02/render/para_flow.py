"""낙하산 둘레의 공기 흐름을 실제로 계산한다(2차원 격자 볼츠만). 낙하산에서 본 흐름: 공기가 아래에서 위로 분다.
python para_flow.py 막힘|구멍|틈 결과.npz  -> 옆으로 미는 힘(lift)과 공기 알갱이 길(P: 장 x 개수 x 2, W: 도는 방향)"""
import sys,time,numpy as np,numba as nb
nb.set_num_threads(2)
NX,NY,DD=288,460,68;U=.095;RE=420.;NU=U*DD/RE;CX,CY=NX/2,130;EV=62;NF=430;WARM=15000
c=np.array([[0,0],[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[-1,-1],[1,-1]]);w=np.array([4/9]+[1/9]*4+[1/36]*4,dtype=np.float32);op=np.array([0,3,4,1,2,7,8,5,6])
PROF=lambda s:(DD/2*np.sin(s*1.62),DD/2*.80*(np.cos(s*1.62)-np.cos(1.62)))      # 꼭대기 s=0, 가장자리 s=1
def gaps(kind): return [] if kind=="막힘" else [(-.07,.07)] if kind=="구멍" else [(-.07,.07)]+[(g-.062,g+.062) for q in(.25,.45,.65,.85) for g in(q,-q)]
def solid(kind):
    m=np.zeros((NX,NY),np.bool_)
    for s in np.linspace(-1,1,3000):
        if any(a<s<b for a,b in gaps(kind)): continue
        x,y=PROF(abs(s));x=CX+np.sign(s)*x;y=CY+y
        for dx in(-1,0,1):
            for dy in(-1,0,1): m[int(round(x+dx)),int(round(y+dy))]=True
    return m
@nb.njit(parallel=True,fastmath=True,cache=True)
def step(f,g,m,F,cx,cy,w,op,tau0,U):
    NX,NY=m.shape
    for x in nb.prange(NX):
        E=np.empty(9,np.float32)
        for y in range(NY):
            if m[x,y]: continue
            r=0.;a=0.;b=0.
            for i in range(9): v=f[i,x,y];r+=v;a+=v*cx[i];b+=v*cy[i]
            a/=r;b/=r
            if y==0: a=0.;b=U;r=1.
            q=1.5*(a*a+b*b);xx=0.;yy=0.;xy=0.
            for i in range(9):
                e=3*(cx[i]*a+cy[i]*b);E[i]=w[i]*r*(1+e+.5*e*e-q);d=f[i,x,y]-E[i];xx+=d*cx[i]*cx[i];yy+=d*cy[i]*cy[i];xy+=d*cx[i]*cy[i]
            Q=(xx*xx+yy*yy+2*xy*xy)**.5;tau=.5*(tau0+(tau0*tau0+18*1.414*.0196*Q/r)**.5);om=1/tau
            for i in range(9):   # 정칙화한 충돌(작은 점성에서도 안정)
                H=cx[i]*cx[i]*xx+cy[i]*cy[i]*yy+2*cx[i]*cy[i]*xy-(xx+yy)/3;v=E[i]+(1-om)*4.5*w[i]*H
                if y==0: v=E[i]
                X=(x+cx[i])%NX;Y=y+cy[i]
                if Y<0 or Y>=NY: continue
                if m[X,Y]: g[op[i],x,y]=v;F[x,0]+=2*v*cx[i];F[x,1]+=2*v*cy[i]
                else: g[i,X,Y]=v
        g[4,x,NY-1]=g[4,x,NY-2];g[7,x,NY-1]=g[7,x,NY-2];g[8,x,NY-1]=g[8,x,NY-2]
def macro(f): r=f.sum(0);return np.stack((np.tensordot(c[:,0].astype("f4"),f,1),np.tensordot(c[:,1].astype("f4"),f,1)))/r
def run(kind):
    m=solid(kind);rg=np.random.default_rng(3);f=np.repeat(w[:,None,None],NX,1).repeat(NY,2).astype("f4");e=3*c[:,1]*U
    f*=(1+e+.5*e*e-1.5*U*U).astype("f4")[:,None,None];f[1,:,CY:CY+60]*=1.02;g=f.copy();cx,cy=c[:,0].astype("i4"),c[:,1].astype("i4");V=[];L=[];t=time.time();tau0=np.float32(3*NU+.5)
    for k in range(WARM+NF*EV):
        F=np.zeros((NX,2),"f4");step(f,g,m,F,cx,cy,w,op,tau0,np.float32(U));f,g=g,f
        if k>=WARM: L.append(F.sum(0))
        if k>=WARM and k%EV==0: v=macro(f);v[:,m]=0;V.append(v.astype("f4"))
        if k%8000==0: print(kind,k,round(time.time()-t),"초",flush=True)
    return m,np.array(V),np.array(L)
def bil(A,p):
    x=np.clip(p[:,0],0,NX-1.01);y=np.clip(p[:,1],0,NY-1.01);i=x.astype(int);j=y.astype(int);a=x-i;b=y-j;return A[...,i,j]*(1-a)*(1-b)+A[...,i+1,j]*a*(1-b)+A[...,i,j+1]*(1-a)*b+A[...,i+1,j+1]*a*b
def tracks(m,V,n=9000):
    """알갱이를 흐름에 띄운다. 나가거나 천에 닿으면 아래에서 다시 넣는다"""
    rg=np.random.default_rng(5);p=np.c_[rg.uniform(CX-78,CX+78,n),rg.uniform(20,430,n)];O=[];Z=[]
    pre=170
    for k in range(pre+len(V)):
        v=V[min(max(k-pre,0),len(V)-1)] if k>=pre else V[(k*1)%60]
        for _ in range(10): p=p+bil(v,p).T*EV/10
        hit=bil(m.astype("f4"),p)>.5;p[hit]-=bil(v,p[hit]).T*EV/5
        o=(p[:,1]>430)|(p[:,0]<5)|(p[:,0]>NX-6);h=rg.random((n,2));p[o]=np.c_[CX-78+156*h[o,0],20+16*h[o,1]]
        if k>=pre: wz=np.gradient(v[1],axis=0)-np.gradient(v[0],axis=1);O.append(((p-(CX,CY))/(DD/2)).astype("f4"));Z.append((bil(wz,p)*DD/U).astype("f4"))
    return np.array(O),np.array(Z)
if __name__=="__main__":
    k=sys.argv[1];m,V,L=run(k);P,Z=tracks(m,V);S=L[:,0];print(k,"옆 힘 흔들림",round(float(S.std()),4),"끄는 힘",round(float(L[:,1].mean()),4),"비율",round(float(S.std()/L[:,1].mean()),3));np.savez_compressed(sys.argv[2],P=P.astype("f2"),W=Z.astype("f2"),L=L[::EV],V=V[::40].astype("f2"),m=m)
