"""구멍 뚫린 판을 당길 때 힘이 몰리는 곳을 실제로 푼다(평면응력 유한요소, 구멍 모양에 맞춘 격자).
solve(w,h,r,sx,sy) -> 격자점 X,Y(nt×nr), 폰미제스 응력/멀리 떨어진 곳의 응력"""
import numpy as np,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
def outline(w,h,r,n):
    P=[];N=4000
    for sx,sy,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        t=np.radians(a+90*np.linspace(0,1,N//4));P.append(np.c_[sx*(w/2-r)+r*np.cos(t),sy*(h/2-r)+r*np.sin(t)])
    P=np.concatenate(P);P=np.r_[P,P[:1]];d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    k=np.linspace(0,1,8001);c=np.interp(k*d[-1],d,np.arange(len(d)));Q=np.c_[np.interp(k*d[-1],d,P[:,0]),np.interp(k*d[-1],d,P[:,1])]
    cor=np.array([[sx*(w/2),sy*(h/2)] for sx in(-1,1) for sy in(-1,1)]);g=np.min(np.hypot(Q[:,None,0]-cor[None,:,0],Q[:,None,1]-cor[None,:,1]),1);W=1+6*np.exp(-(g/(.10*min(w,h)+r*.6))**2);s=np.r_[0,np.cumsum((W[1:]+W[:-1])/2)];s/=s[-1];u=np.interp(np.arange(n)/n,s,k)
    return np.c_[np.interp(u,k,Q[:,0]),np.interp(u,k,Q[:,1])]
def solve(w,h,r,sx=.5,sy=1.,L=2.2,nt=320,nr=70,nu=.33,full=False):
    B=outline(w,h,r,nt);a=np.arctan2(B[:,1],B[:,0]);k=np.maximum(np.abs(np.cos(a)),np.abs(np.sin(a)));O=np.c_[np.cos(a),np.sin(a)]/k[:,None]*L;q=(np.linspace(0,1,nr)**2.2)[None,:,None];G=B[:,None]*(1-q)+O[:,None]*q;P=G.reshape(-1,2);id=lambda i,j:(i%nt)*nr+j
    I,J=np.meshgrid(np.arange(nt),np.arange(nr-1),indexing="ij");E=np.stack([id(I,J),id(I,J+1),id(I+1,J+1),id(I+1,J)],-1).reshape(-1,4);D=1/(1-nu*nu)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]]);X=P[E];K=np.zeros((len(E),8,8));gp=1/3**.5
    def Bm(xi,et):
        dN=.25*np.array([[-(1-et),1-et,1+et,-(1+et)],[-(1-xi),-(1+xi),1+xi,1-xi]]);Jc=np.einsum("ak,ekb->eab",dN,X);det=np.linalg.det(Jc);d=np.einsum("eab,bk->eak",np.linalg.inv(Jc),dN);b=np.zeros((len(E),3,8));b[:,0,0::2]=d[:,0];b[:,1,1::2]=d[:,1];b[:,2,0::2]=d[:,1];b[:,2,1::2]=d[:,0];return b,det
    for x in(-gp,gp):
        for y in(-gp,gp): b,d=Bm(x,y);K+=np.einsum("eia,ij,ejb,e->eab",b,D,b,np.abs(d))
    e=np.stack([E*2,E*2+1],-1).reshape(-1,8);n=len(P)*2;A=sp.csr_matrix((K.ravel(),(np.repeat(e,8,1).ravel(),np.tile(e,(1,8)).ravel())),(n,n)).tolil();f=np.zeros(n)
    for i in range(nt): # 바깥 둘레를 일정한 힘으로 당김
        p,q2=id(i,nr-1),id(i+1,nr-1);v=P[q2]-P[p];nx=np.array([v[1],-v[0]]);t=np.array([sx*nx[0],sy*nx[1]])/2;f[2*p:2*p+2]+=t;f[2*q2:2*q2+2]+=t
    A=A.tocsr();A=A+sp.diags(np.full(n,1e-9*A.diagonal().max()));u=spsolve(A.tocsc(),f);b,_=Bm(0,0);s=np.einsum("ij,eja,ea->ei",D,b,u[e]);vm=np.sqrt(s[:,0]**2-s[:,0]*s[:,1]+s[:,1]**2+3*s[:,2]**2);num=np.zeros(len(P));c=np.zeros(len(P));np.add.at(num,E.ravel(),np.repeat(vm,4));np.add.at(c,E.ravel(),1);far=np.sqrt(sx*sx-sx*sy+sy*sy)
    if full:
        T=[]
        for k in range(3): q=np.zeros(len(P));np.add.at(q,E.ravel(),np.repeat(s[:,k],4));T.append((q/c).reshape(nt,nr))
        return G[...,0],G[...,1],(num/c).reshape(nt,nr)/far,T
    return G[...,0],G[...,1],(num/c).reshape(nt,nr)/far
def field(win,L=.62,N=768,lines=26,**k):
    """그림용 표: [세기, 힘줄 자국, 힘줄 위상]. 힘줄은 가장 세게 당기는 방향을 따라 그은 선"""
    from scipy.interpolate import LinearNDInterpolator as LI
    X,Y,v,(a,b,t)=solve(*win,L=L*1.6,full=True,**k);P=np.c_[X.ravel(),Y.ravel()];g=np.linspace(-L,L,N);gx,gy=np.meshgrid(g,g);I=LI(P,np.c_[v.ravel(),a.ravel(),b.ravel(),t.ravel()],fill_value=0.)(gx,gy).astype("f4")
    w,h,r=win;q=np.maximum(np.abs(gx)-(w/2-r),0),np.maximum(np.abs(gy)-(h/2-r),0);hole=(np.hypot(*q)<r)|((np.abs(gx)<w/2-r)&(np.abs(gy)<h/2))|((np.abs(gy)<h/2-r)&(np.abs(gx)<w/2))
    th=.5*np.arctan2(2*I[...,3],I[...,1]-I[...,2]);M=np.zeros((N,N),"f4");F=np.zeros((N,N),"f4");st=.6*2*L/N;K=np.arange(-5,6);kx,ky=np.meshgrid(K,K);kk=np.exp(-(kx**2+ky**2)/3.2)
    for x0 in np.linspace(-L,L,lines*2+1)[1::2]:
        for sg in(1,):
            p=np.array([x0,-L+1e-3]);d=np.array([0.,1.]);s=0.
            for _ in range(int(3*L/st)):
                i,j=(np.array(p)+L)/(2*L)*(N-1);i,j=int(round(i)),int(round(j))
                if not(6<=i<N-6 and 0<=j<N): break
                if hole[j,i]: # 구멍 가장자리에 닿으면 바깥으로 살짝 밀어 가장자리를 따라간다
                    p=p+np.array([np.sign(p[0])or 1,0])*st;s+=st;continue
                e=np.array([np.cos(th[j,i]),np.sin(th[j,i])]);e*=1 if e@d>=0 else -1
                if e@d<.5: e=d
                d=.75*d+.25*e;d/=np.hypot(*d);p=p+d*st;s+=st
                if 6<=j<N-6: Z=M[j-5:j+6,i-5:i+6];u=kk>Z;Z[u]=kk[u];F[j-5:j+6,i-5:i+6][u]=s
    v=I[...,0];v[hole]=0
    return np.stack([v,M*~hole,F],-1)
if __name__=="__main__":
    import time
    t=time.time();_,_,v=solve(.4,.4,.2-1e-4,1,0);print("검산: 둥근 구멍을 한쪽으로 당기면 이론값 3.00배, 계산",round(v[:,0].max(),2))
    for n,a in(("모서리 구멍",(.40,.42,.05)),("둥근 구멍",(.30,.42,.14))): print(n,"최대",round(solve(*a)[2].max(),2),"배",round(time.time()-t,1),"초")
