import numpy as np,cv2,time,sys,numba as nb,pycolmap,resource
B='/tmp/claude-0/s/215722619794/scratchpad/'; S=B+'lfx/R/uniform/solve/'; O=B+'research/out/'
q=np.load(O+'fuse_in.npz'); D,T,M,C,(f,cx,cy)=q['D'],q['T'],q['M'],q['C'],q['K']; n,H,W=D.shape
R=pycolmap.Reconstruction(S+'sfm/0/best'); X=np.array([p.xyz for p in R.points3D.values() if len(p.track.elements)>=8]); rng=np.random.default_rng(1); held=rng.random(len(X))<.25
def proj(G,X): c=X@G[:,:3].T+G[:,3]; z=c[:,2]; return c[:,:2]/np.where(np.abs(z)<1e-6,1e-6,z)[:,None]*f+[cx,cy],z
def vis(i,X,tol=.35):
    u,z=proj(T[i],X); ok=(z>.05)&(u[:,0]>2)&(u[:,0]<W-3)&(u[:,1]>2)&(u[:,1]<H-3); j=np.nonzero(ok)[0]; p=u[j].astype(int); g=M[i][p[:,1],p[:,0]]&(np.abs(D[i][p[:,1],p[:,0]]/z[j]-1)<tol); return j[g],u[j[g]],z[j[g]]
@nb.njit(fastmath=True,cache=True)
def local(L,pu,pl,pr,st,sx,sl):                       # smooth correction of log depth from sparse residuals, close in the picture AND in depth
    H,W=L.shape; o=np.zeros((-(-H//st),-(-W//st)),np.float32)
    for a in range(o.shape[0]):
        for b in range(o.shape[1]):
            y=min(H-1,a*st); x=min(W-1,b*st); l=L[y,x]; s=.15; t=0.
            for k in range(len(pl)):
                e=((pu[k,0]-x)**2+(pu[k,1]-y)**2)/(2*sx*sx)+(pl[k]-l)**2/(2*sl*sl)
                if e<9: w=np.exp(-e); s+=w; t+=w*pr[k]
            o[a,b]=t/s
    return o
t0=time.process_time(); e0=[];e1=[]
for i in range(n):
    j,u,z=vis(i,X[~held]); p=u.astype(int); L=np.log(D[i]); l=L[p[:,1],p[:,0]].astype(np.float64); r=np.clip(np.log(z)-l,-.3,.3); g=cv2.resize(local(L,u,l,r,8,90.,.12),(W,H),interpolation=cv2.INTER_LINEAR)
    j2,u2,z2=vis(i,X[held]); p2=u2.astype(int); e0+=list(np.abs(D[i][p2[:,1],p2[:,0]]/z2-1)); D[i]=np.exp(L+g); e1+=list(np.abs(D[i][p2[:,1],p2[:,0]]/z2-1))
print('held-out points: error before local fit %.1f%%, after %.1f%%'%(100*np.median(e0),100*np.median(e1)),'cpu %.1fs per keyframe'%((time.process_time()-t0)/n),flush=True)
cen=np.array([-G[:,:3].T@G[:,3] for G in T]); near=np.linalg.norm(X-cen.mean(0),axis=1); far=np.percentile(near,92); Xs=X[near<far*1.05]; lo,hi=np.percentile(Xs,1.5,axis=0),np.percentile(Xs,98.5,axis=0); pad=.06*(hi-lo).max(); lo-=pad; hi+=pad; vs=(hi-lo).max()/230; dim=np.ceil((hi-lo)/vs).astype(int); print('grid',dim,'voxel %.4f, median distance of points %.2f'%(vs,np.median(near)))
@nb.njit(fastmath=True,cache=True)
def integrate(V,Wt,Ct,lo,vs,G,D,M,I,f,cx,cy,mu):
    X,Y,Z=V.shape; H,W=D.shape
    for a in range(X):
        for b in range(Y):
            for c in range(Z):
                px=lo[0]+a*vs; py=lo[1]+b*vs; pz=lo[2]+c*vs
                z=G[2,0]*px+G[2,1]*py+G[2,2]*pz+G[2,3]
                if z<.05: continue
                u=int((G[0,0]*px+G[0,1]*py+G[0,2]*pz+G[0,3])/z*f+cx+.5); v=int((G[1,0]*px+G[1,1]*py+G[1,2]*pz+G[1,3])/z*f+cy+.5)
                if u<1 or v<1 or u>=W-1 or v>=H-1 or not M[v,u]: continue
                d=D[v,u]; m=mu*(.5+.5*d); s=(d-z)
                if s<-m: continue
                e=abs(D[v,u+1]-D[v,u-1])+abs(D[v+1,u]-D[v-1,u])
                w=1./(d*d)*(1. if e<.08*d else .05); t=min(1.,s/m); q=Wt[a,b,c]+w; V[a,b,c]=(V[a,b,c]*Wt[a,b,c]+t*w)/q
                for k in range(3): Ct[a,b,c,k]=(Ct[a,b,c,k]*Wt[a,b,c]+I[v,u,k]*w)/q
                Wt[a,b,c]=q
V=np.ones(dim,np.float32); Wt=np.zeros(dim,np.float32); Ct=np.zeros((*dim,3),np.float32); t0=time.process_time()
for i in range(n): integrate(V,Wt,Ct,lo,vs,T[i],D[i],cv2.erode(M[i].astype(np.uint8),np.ones((9,9)))>0,C[i].astype(np.float32),f,cx,cy,5*vs)
from skimage.measure import marching_cubes
Vm=np.where(Wt>0,V,np.nan); v,fa,no,_=marching_cubes(np.where(np.isnan(Vm),1,Vm).astype(np.float32),0,mask=(Wt>1e-4))
print('fusion cpu %.1fs for %d keyframes, mesh %d faces'%(time.process_time()-t0,n,len(fa)),'peak %.1fGB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
P=(v*vs+lo).astype(np.float32); col=Ct[tuple(np.round(v).astype(int).T)]
@nb.njit(cache=True)
def raster(P,F,G,f,cx,cy,W,H):
    Zb=np.full((H,W),1e9,np.float32); Id=np.full((H,W),-1,np.int32); q=np.empty((len(P),3),np.float32)
    for i in range(len(P)):
        for r in range(3): q[i,r]=G[r,0]*P[i,0]+G[r,1]*P[i,1]+G[r,2]*P[i,2]+G[r,3]
    for k in range(len(F)):
        a,b,c=q[F[k,0]],q[F[k,1]],q[F[k,2]]
        if a[2]<.05 or b[2]<.05 or c[2]<.05: continue
        ax,ay=a[0]/a[2]*f+cx,a[1]/a[2]*f+cy; bx,by=b[0]/b[2]*f+cx,b[1]/b[2]*f+cy; dx,dy=c[0]/c[2]*f+cx,c[1]/c[2]*f+cy; ar=(bx-ax)*(dy-ay)-(by-ay)*(dx-ax)
        if abs(ar)<1e-9: continue
        for y in range(max(0,int(min(ay,by,dy))),min(H-1,int(max(ay,by,dy))+1)+1):
            for x in range(max(0,int(min(ax,bx,dx))),min(W-1,int(max(ax,bx,dx))+1)+1):
                w1=((x-ax)*(dy-ay)-(y-ay)*(dx-ax))/ar; w2=((bx-ax)*(y-ay)-(by-ay)*(x-ax))/ar; w0=1-w1-w2
                if w0<-1e-4 or w1<-1e-4 or w2<-1e-4: continue
                z=1/(w0/a[2]+w1/b[2]+w2/c[2])
                if z<Zb[y,x]: Zb[y,x]=z; Id[y,x]=k
    return Zb,Id
e2=[]; t0=time.process_time(); raster(P,fa.astype(np.int32),T[0],f,cx,cy,W,H); t0=time.process_time(); Zs=[]
for i in range(n): Zs.append(raster(P,fa.astype(np.int32),T[i],f,cx,cy,W,H))
print('depth from mesh cpu %.2fs per frame at 960x540'%((time.process_time()-t0)/n))
for i in range(n):
    u,z=proj(T[i],X[held]); ok=(z>.05)&(u[:,0]>2)&(u[:,0]<W-3)&(u[:,1]>2)&(u[:,1]<H-3); p=u[ok].astype(int); zz=Zs[i][0][p[:,1],p[:,0]]; g=(zz<1e8)&M[i][p[:,1],p[:,0]]; r=zz[g]/z[ok][g]-1; e2+=list(np.abs(r[np.abs(r)<.35]))
print('fused mesh vs held-out points: median error %.1f%%'%(100*np.median(e2)))
np.savez_compressed(O+'mesh.npz',P=P,F=fa.astype(np.int32),col=col,T=T,K=q['K'])
np.savez(O+'vol.npz',V=V,Wt=Wt,lo=lo,vs=vs)
r=[]
for i in (0,n//3,2*n//3,n-1):
    Z,Id=Zs[i]; nrm=np.cross(P[fa[:,1]]-P[fa[:,0]],P[fa[:,2]]-P[fa[:,0]]); nrm/=np.linalg.norm(nrm,axis=1,keepdims=True)+1e-12; nn=(nrm@T[i][:,:3].T)[Id]; nn*=np.where(nn[...,2:]>0,-1,1); vis_=((nn*[1,-1,-1]*.5+.5)*255); vis_[Id<0]=0; r.append(cv2.resize(np.hstack([C[i],vis_.astype(np.uint8)[...,::-1]]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
cv2.imwrite(O+'fused.jpg',np.vstack(r))
