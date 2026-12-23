"""A pen line with a memory: rest angles between pen segments = the drawing. |x(i+1)-x(i)-R(i)(x(i)-x(i-1))|^2 is quadratic, so one implicit step is one banded solve (any stiffness, no blow-up)."""
import numpy as np,cv2,time,sys
from scipy.linalg import solveh_banded
def res(p,h): p=np.asarray(p,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=int(s[-1]/h)+1; t=np.linspace(0,s[-1],n); return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
draw=[(-1.6,0),(0,0),(0,.62),(-.14,.52),(.6,1.15),(1.34,.52),(1.2,.62),(1.2,0),(.86,0),(.86,.42),(.60,.42),(.60,0),(.48,0),(.48,.30),(.2,.30),(.2,.44),(.48,.44),(.48,0),(2.6,0)]
P=res(draw,.018); n=len(P); l=np.linalg.norm(np.diff(P,axis=0),axis=1).mean(); e=np.diff(P,axis=0); R=np.zeros((n,2,2))
for i in range(1,n-1):
    a,b=e[i-1],e[i]; c,s=(a@b)/(a@a),(a[0]*b[1]-a[1]*b[0])/(a@a); R[i]=[[c,-s],[s,c]]
x=np.c_[np.linspace(-1.6,-1.6+l*(n-1),n),np.zeros(n)]; x[:,1]+=.004*np.sin(np.arange(n)*.9); shift=(x[-1,0]-P[-1,0])/2; x[:,0]-=shift; v=np.zeros_like(x); h=1/240; KS=6e4; g=np.array([0,-3.2]); I=np.eye(2)
def build(kb,ks):
    U=6; A=np.zeros((U,2*n))                                            # upper banded, bandwidth 5
    def add(i,j,B):
        for p in range(2):
            for q in range(2):
                r,c=2*i+p,2*j+q
                if c>=r: A[U-1-(c-r),c]+=B[p,q]
    for i in range(n): add(i,i,I/h**2*(1+3.0*h))
    for i in range(n-1): add(i,i,ks*I); add(i+1,i+1,ks*I); add(i,i+1,-ks*I)
    for i in range(1,n-1):
        G=[R[i],-I-R[i],I]
        for a in range(3):
            for b in range(a,3): add(i-1+a,i-1+b,kb*G[a].T@G[b])
    return A
stage=[]; T=2.6; c0=None; steps=int(T/h); last=-1; ts=0; A=None
for k in range(steps):
    t=k*h; u=np.clip((t-.25)/.9,0,1); q=round(u*u*(3-2*u)*40)
    if q!=last: A=build(6e8*(q/40)**4,KS); last=q
    c=time.process_time(); y=x+h*v+h*h*g; b=y/h**2+3.0/h*x
    z=x+h*v
    for _ in range(3):
        d=np.diff(z,axis=0); d*=(l/np.maximum(np.linalg.norm(d,axis=1),1e-9))[:,None]; w=b.copy(); w[1:]+=KS*d; w[:-1]-=KS*d; z=solveh_banded(A,w.ravel(),check_finite=False).reshape(n,2)
    pass; fl=z[:,1]<0; z[fl,1]=0; z[fl,0]=x[fl,0]+(z[fl,0]-x[fl,0])*.6; v=(z-x)/h; x=z; ts+=time.process_time()-c
    if k in [int(s/h) for s in (.2,.62,.8,.98,1.2,2.5)]: stage.append(x.copy())
print('nodes',n,'physics %.1f ms per film frame (8 steps, plain scipy)'%(1000*ts/steps*8)); o=[]
for s in stage:
    im=np.zeros((300,620,3),np.uint8)+np.uint8([38,34,32]); q=np.c_[(s[:,0]-s[:,0].mean())*135+310,262-s[:,1]*150]; cv2.polylines(im,[np.int32(q*16)],False,(242,242,242),3,cv2.LINE_AA,4); o.append(im)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[:3]),np.hstack(o[3:])]))
F=stage[-1]; a=F-F.mean(0); b=P-P.mean(0); U_,_,V_=np.linalg.svd(a.T@b); print('final shape differs from the drawing by %.3f of its height'%(np.abs(a@U_@V_-b).max()/1.15))
