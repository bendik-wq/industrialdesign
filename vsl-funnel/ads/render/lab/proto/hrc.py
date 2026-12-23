"""Holographic radiance cascades (Freeman, Sannikov, Margel 2025) in numba, one thread. Recurrences checked against the MIT TypeGPU port."""
import numpy as np, numba as nb, time, sys, math, cv2
F=np.float32
@nb.njit(fastmath=True,cache=True)
def trace(E,A,n):                                     # E (3,H,W) emission per pixel length, A (H,W) extinction: level n intervals by DDA
    H,W=A.shape; s=1<<n; C=-(-W//s); T=np.zeros((C,s+1,4,H),np.float32)
    for k in range(s+1):
        dx=float(s); dy=float(2*k-s); L=math.sqrt(dx*dx+dy*dy); cx=L/dx; cy=L/max(abs(dy),1e-5); sy=1 if dy>=0 else -1
        for c in range(C):
            for y in range(H):
                px=c*s; py=y; nx=cx*.5; ny=cy*.5; d=0.; r0=r1=r2=0.; t=1.
                for _ in range(2*s+1):
                    if px>=W or py<0 or py>=H or d>=L: break
                    e=min(L,min(nx,ny)); l=e-d; a=A[py,px]; tr=math.exp(-a*l); g=(1-tr)/a if a>1e-5 else l
                    r0+=t*E[0,py,px]*g; r1+=t*E[1,py,px]*g; r2+=t*E[2,py,px]*g; t*=tr
                    if nx<=e: px+=1; nx+=cx
                    if ny<=e: py+=sy; ny+=cy
                    d=e
                T[c,k,0,y]=r0; T[c,k,1,y]=r1; T[c,k,2,y]=r2; T[c,k,3,y]=t
    return T
@nb.njit(fastmath=True,cache=True)
def over(o,w,n,f,off,H):                              # o += w * (n over f shifted by off in y); f None-like when missing is handled by caller
    a=max(0,-off); b=min(H,H-off)
    if b<=a: a=b=0
    for ch in range(3):
        nr=n[ch]; nt=n[3]; oc=o[ch]
        for y in range(H): oc[y]+=w*nr[y]
        if b>a:
            fr=f[ch][a+off:b+off]; o2=oc[a:b]; t2=nt[a:b]
            for i in range(b-a): o2[i]+=w*t2[i]*fr[i]
    nt=n[3]; ot=o[3]
    for y in range(0,a): ot[y]+=w*nt[y]
    for y in range(b,H): ot[y]+=w*nt[y]
    if b>a:
        ft=f[3][a+off:b+off]; o2=ot[a:b]; t2=nt[a:b]
        for i in range(b-a): o2[i]+=w*t2[i]*ft[i]
@nb.njit(fastmath=True,cache=True)
def up(P,n,W,H):
    s=1<<n; p=s>>1; C=-(-W//s); PC=P.shape[0]; T=np.zeros((C,s+1,4,H),np.float32); emp=np.zeros((4,H),np.float32); emp[3]=1
    for c in range(C):
        x0=2*c; x1=2*c+1
        for l in range(p+1):
            off=2*l-p; near=P[x0,l] if x0<PC else emp; far=P[x1,l] if x1<PC else emp
            over(T[c,2*l],1.,near,far,off,H)
            if l<p:
                far2=P[x1,l+1] if x1<PC else emp; near2=P[x0,l+1] if x0<PC else emp
                over(T[c,2*l+1],.5,near,far2,off,H); over(T[c,2*l+1],.5,near2,far,off+2,H)
    return T
@nb.njit(fastmath=True,cache=True)
def down(T0,T1,U,top,n,W,H):                          # R at level n from intervals n, n+1 and R at level n+1
    s=1<<n; C=-(-W//s); UC=U.shape[0]; R=np.zeros((C,s,3,H),np.float32)
    for x in range(C):
        ev=x%2==0
        for d in range(s):
            for h in range(2):
                b=d+h; u=2*d+h; s0=(2*u-2*s)/(2.*s); s1=(2*(u+1)-2*s)/(2.*s); ang=(math.atan(s1)-math.atan(s0))/(2*math.pi)
                seg=T1[x//2,2*b] if ev else T0[x,b]; off=(2*b-s)*(2 if ev else 1); w=.5 if ev else 1.; ux=x//2+1
                lo=max(0,-off); hi=min(H,H-off)
                for ch in range(3):
                    o=R[x,d,ch]; sr=seg[ch]
                    for y in range(H): o[y]+=w*ang*sr[y]
                    if (not top) and ux<UC and hi>lo:
                        f=U[ux,u,ch][lo+off:hi+off]; o2=o[lo:hi]; t2=seg[3][lo:hi]
                        for i in range(hi-lo): o2[i]+=w*t2[i]*f[i]
                    if ev and (not top):
                        f=U[x//2,u,ch]
                        for y in range(H): o[y]+=.5*f[y]
    return R
def quad(E,A,traced=3):
    H,W=A.shape; L=math.ceil(math.log2(W)); T=[]
    for n in range(L+1): T.append(trace(E,A,n) if n<traced else up(T[-1],n,W,H))
    U=np.zeros((1,1,3,H),F)
    for n in range(L-1,-1,-1): U=down(T[n],T[n+1],U,n==L-1,n,W,H)
    out=np.zeros((3,H,W),F); out[:,:,:W-1]=U[1:,0].transpose(1,2,0); return out
def hrc(E,A):
    """E (3,H,W) linear light per pixel, A (H,W) extinction -> mean radiance (3,H,W)"""
    o=np.zeros_like(E)
    for q in range(4):
        e=np.ascontiguousarray(np.rot90(E,q,(1,2))); a=np.ascontiguousarray(np.rot90(A,q)); o+=np.rot90(quad(e,a),-q,(1,2))
    return o
def scene(W,H):
    S=4; im=np.zeros((H,W,3),np.uint8); occ=np.zeros((H,W),np.uint8); k=W/540.
    P=lambda *p:[(int(a*k*16),int(b*k*16)) for a,b in p]
    def ln(img,p,col,w):
        cv2.polylines(img,[np.int32(P(*p))],False,col,max(1,int(w*k)),cv2.LINE_AA,4)
    ln(im,[(120,300),(160,220),(210,300),(120,300)],(60,150,255),5)                 # a drawn lamp shade, warm (BGR)
    ln(im,[(400,180),(430,260),(480,150)],(90,255,120),6)                             # a green tick
    ln(im,[(300,120),(330,120),(330,150),(300,150),(300,120)],(255,255,255),4)
    cv2.ellipse(occ,(int(270*k),int(560*k)),(int(75*k),int(100*k)),0,0,360,255,-1); cv2.ellipse(occ,(int(270*k),int(900*k)),(int(210*k),int(260*k)),0,0,360,255,-1)
    for i in range(6): cv2.line(occ,(int((60+i*80)*k),int(395*k)),(int((60+i*80)*k),int(450*k)),255,max(1,int(8*k)))
    return im,occ
if __name__=='__main__':
    nb.set_num_threads(1)
    for (W,H) in [(64,96),(270,480),(540,960)]:
        im,occ=scene(W,H); E=(im.astype(F)/255.)[...,::-1].transpose(2,0,1)**2.2; A=np.where(im.max(2)>40,.6,0).astype(F)+(occ.astype(F)/255)*2.; E=np.ascontiguousarray(E*A*(540/W)**0*6)
        t=time.process_time(); w=time.time(); o=hrc(E,A); print(W,H,'cpu %.2fs wall %.2fs'%(time.process_time()-t,time.time()-w),flush=True)
    wall=np.array([.55,.53,.50],F)[:,None,None]; amb=.035; L=wall*(amb+o*3.2); L[:,occ>0]=.015; L=L+E/ np.maximum(A,1e-3)*(A>0)*(occ==0)*.25
    L=L/(1+L*.35); img=(np.clip(L,0,1)**(1/2.2)*255).astype(np.uint8).transpose(1,2,0)[...,::-1]; cv2.imwrite(sys.argv[1],img)
