"""One line that never lifts and never crosses: differential growth in 2D round obstacles, numba, one thread"""
import numpy as np,cv2,numba as nb,time,sys
@nb.njit(fastmath=True,cache=True)
def step(p,n,D,gx,gy,R,d0,H,W,rng):
    cs=R; cw=int(W/cs)+2; ch=int(H/cs)+2; head=np.full(cw*ch,-1,np.int32); nx=np.empty(n,np.int32); f=np.zeros((n,2),np.float32); mx=0.
    for i in range(n): c=int(p[i,1]/cs)*cw+int(p[i,0]/cs); nx[i]=head[c]; head[c]=i
    for i in range(n):
        x,y=p[i]; a=int(x/cs); b=int(y/cs); fx=fy=0.
        for v in range(max(0,b-1),min(ch,b+2)):
            for u in range(max(0,a-1),min(cw,a+2)):
                j=head[v*cw+u]
                while j>=0:
                    k=abs(j-i); k=min(k,n-k)
                    if k>1:
                        ex=x-p[j,0]; ey=y-p[j,1]; e=ex*ex+ey*ey
                        if 0<e<R*R: e=np.sqrt(e); w=(R-e)/R/e*(.35 if k<5 else 1.); fx+=ex*w; fy+=ey*w
                    j=nx[j]
        l=p[(i-1)%n]; r=p[(i+1)%n]; sx=(l[0]+r[0])*.5-x; sy=(l[1]+r[1])*.5-y; fx=fx*.9+sx*.38; fy=fy*.9+sy*.38
        yi=int(y); xi=int(x); d=D[yi,xi]
        if d<R: fx+=gx[yi,xi]*(R-d)/R*2.2; fy+=gy[yi,xi]*(R-d)/R*2.2
        m=np.sqrt(fx*fx+fy*fy); 
        if m>1.1: fx*=1.1/m; fy*=1.1/m
        f[i,0]=fx; f[i,1]=fy
    for i in range(n): p[i,0]=min(max(p[i,0]+f[i,0],2),W-3); p[i,1]=min(max(p[i,1]+f[i,1],2),H-3)
@nb.njit(cache=True)
def split(p,n,q,mx,rate):
    k=0
    for i in range(n):
        q[k]=p[i]; k+=1; j=(i+1)%n; e=(p[i,0]-p[j,0])**2+(p[i,1]-p[j,1])**2
        if (e>mx*mx or np.random.random()<rate) and k<len(q)-2: q[k,0]=(p[i,0]+p[j,0])*.5; q[k,1]=(p[i,1]+p[j,1])*.5; k+=1
    return k
if __name__=='__main__':
    W,H=540,960; free=np.zeros((H,W),np.uint8)+255; cv2.ellipse(free,(270,560),(82,108),0,0,360,0,-1); cv2.ellipse(free,(270,910),(215,260),0,0,360,0,-1); cv2.rectangle(free,(70,90),(180,170),0,-1)
    free[:6]=free[-6:]=0; free[:,:6]=free[:,-6:]=0; D=cv2.distanceTransform(free,cv2.DIST_L2,5); G=cv2.GaussianBlur(D,(0,0),2); gy,gx=np.gradient(G); M=60000; p=np.zeros((M,2),np.float32); q=np.zeros((M,2),np.float32)
    t=np.linspace(0,2*np.pi,60,endpoint=False); n=60; p[:n]=np.c_[400+22*np.cos(t),240+22*np.sin(t)]; R=11.; step(p,n,D,gx.astype(np.float32),gy.astype(np.float32),R,4.,H,W,0); split(p,n,q,5.5,0.); gx=gx.astype(np.float32);gy=gy.astype(np.float32); c=time.process_time(); shots=[]; it=0; last=0
    while it<2600:
        step(p,n,D,gx,gy,R,4.,H,W,0); it+=1
        if it%2==0: n=split(p,n,q,5.2,.012 if n<30000 else 0.); p,q=q,p
        if it in (250,700,1300,2600):
            im=np.zeros((H*2,W*2,3),np.uint8)+np.uint8([38,34,32]); cv2.polylines(im,[np.int32(p[:n]*32)],True,(242,242,242),5,cv2.LINE_AA,4); o=cv2.resize(255-free,(W*2,H*2)); im[o>0]=(70,62,58); shots.append(im); print('step',it,'nodes',n,'cpu %.1fs'%(time.process_time()-c),flush=True)
    cv2.imwrite(sys.argv[1],cv2.resize(np.hstack(shots),None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA))
