import numpy as np,cv2,time,sys
src=open('/tmp/claude-0/s/215722619794/scratchpad/research/proto/lampplate.py').read(); a=src.index("t=[];ps=[]"); b=src.index("@nb.njit(fastmath=True)\ndef shadow"); exec(src[:a]+src[b:src.index("im=ims[58]; _,_,G=load(im); C=")])
t0=time.process_time(); fc=P[F].mean(1); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); ar=np.linalg.norm(fn,axis=1); fn/=ar[:,None]+1e-12; cen=np.mean([-G[:,:3].T@G[:,3] for _,_,G in KF],0); dist=np.linalg.norm(fc-cen,axis=1); wgt=ar/np.maximum(dist,1)**2; fn*=np.where(((cen-fc)*fn).sum(1)>0,1,-1)[:,None]
rng=np.random.default_rng(3); free=np.ones(len(F),bool); planes=[]
for _ in range(14):
    pr_=wgt*free; pr_/=pr_.sum(); best=(0,None)
    for i in rng.choice(len(F),260,p=pr_):
        n=fn[i]; d=np.abs((fc-fc[i])@n); ok=free&(d<.028*dist)&(np.abs(fn@n)>.72); s=wgt[ok].sum()
        if s>best[0]: best=(s,ok)
    if best[0]<.012*wgt.sum(): break
    ok=best[1]
    for _ in range(4): c=np.average(fc[ok],axis=0,weights=wgt[ok]); n=np.linalg.svd((fc[ok]-c)*np.sqrt(wgt[ok])[:,None],full_matrices=False)[2][2]; ok=free&(np.abs((fc-c)@n)<.028*dist)&(np.abs(fn@n)>.6)
    planes.append((n,n@c)); free&=~(np.abs((fc-c)@n)<.034*dist)
print('planes',len(planes),'cover %.0f%% of what the camera sees, cpu %.1fs'%(100*(1-(wgt*free).sum()/wgt.sum()),time.process_time()-t0),flush=True)
def lamp2(im,L,colr,power,dim=.3):
    I,m,G=load(im); Z,_=raster(P,F,G,f,cx,cy,W,H); ok=Z<1e8; y,x=np.mgrid[0:H,0:W].astype(np.float32); ray=np.stack([(x-cx)/f,(y-cy)/f,np.ones_like(x)],-1); e=-G[:,:3].T@G[:,3]; rw=ray@G[:,:3]
    b=lambda q:cv2.boxFilter(q,-1,(15,15)); iz=np.where(ok,1/Z,0).astype(np.float32); iz=cv2.bilateralFilter(iz,9,float(np.median(iz[ok]))*.05,5); mx,my,mi=b(x),b(y),b(iz); gx=(b(x*iz)-mx*mi)/(b(x*x)-mx*mx); gy=(b(y*iz)-my*mi)/(b(y*y)-my*my); n=np.stack([gx*f,gy*f,iz-gx*(x-cx)-gy*(y-cy)],-1); N=(-n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9))@G[:,:3]
    Zs=1/np.maximum(iz,1e-6); Zn=Zs.copy(); Nn=N.copy(); bd=np.full((H,W),.05)
    for pn,pd in planes:
        den=rw@pn; z=(pd-pn@e)/np.where(np.abs(den)<1e-6,1e-6,den); r=np.abs(z/Zs-1)+.03*(1-np.abs(N@pn)); u=(r<bd)&(z>0)&ok&(np.abs(N@pn)>.45); bd[u]=r[u]; Zn[u]=z[u]; Nn[u]=pn*np.sign(-(rw[u]@pn))[:,None]
    X=(ray*Zn[...,None]-G[:,3])@G[:,:3]; N=cv2.GaussianBlur(Nn,(0,0),1.); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; sh=shadow(X.astype(np.float64)+N*vs*2.5,N.astype(np.float64),ok,V,Wt,lo.astype(np.float64),vs,np.asarray(L,float),9.); sh=cv2.GaussianBlur(cv2.medianBlur(sh.astype(np.float32),5),(0,0),2.2)
    d=np.asarray(L)-X; r=np.linalg.norm(d,axis=-1); nl=np.maximum((d/r[...,None]*N).sum(-1),0); li=power*nl*sh/(r*r+30); lin=(I/255.)**2.2; o=lin*(dim+li[...,None]*np.array(colr)); o=(np.clip(o,0,1)**(1/2.2)*255); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; return (o*a+I*(1-a)).astype(np.uint8),G
_,_,G=load(ims[58]); pt=lambda u,vv,z:(np.array([(u-cx)/f*z,(vv-cy)/f*z,z])-G[:,3])@G[:,:3]
r=[]; lamp2(ims[58],pt(330,190,24.),(.55,.8,1.),1.); c=time.process_time()
for n,p in ((58,pt(640,150,26.)),(66,pt(640,150,26.)),(74,pt(840,150,24.)),(110,pt(180,330,20.))):
    o,g=lamp2(ims[n],p,(.55,.8,1.),1000.); q_=p@g[:,:3].T+g[:,3]; u=(q_[:2]/q_[2]*f+[cx,cy]).astype(int); m=load(ims[n])[1]
    if 0<=u[0]<W and 0<=u[1]<H and m[u[1],u[0]]: cv2.circle(o,tuple(int(k) for k in u),9,(255,255,255),2,cv2.LINE_AA)
    r.append(o)
print('lamp on snapped surfaces: cpu %.2fs per frame'%((time.process_time()-c)/4)); cv2.imwrite(O+'lamp2.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]),[1,92])
