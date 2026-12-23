"""The real edges of the place as 3D strokes: 2D segments (OpenCV LSD) in keyframes -> depth from the fused mesh -> merge over views -> refine on reprojection -> check on frames never used."""
import numpy as np,cv2,time,sys,numba as nb,pycolmap
from scipy.optimize import least_squares
B='/tmp/claude-0/s/215722619794/scratchpad/'; S=B+'lfx/R/uniform/solve/'; O=B+'research/out/'; sys.path.insert(0,B+'research/proto')
q=np.load(O+'mesh.npz'); P,F,(f,cx,cy)=q['P'],q['F'],q['K']; W,H=960,540
src=open(B+'research/proto/fuse2.py').read(); a=src.index("@nb.njit(cache=True)\ndef raster"); exec(src[a:src.index("e2=[]; t0")].replace("cache=True",""))
R=pycolmap.Reconstruction(S+'sfm/0/best'); ims=sorted(R.images.values(),key=lambda i:i.name); key=ims[::4]; test=[i for k,i in enumerate(ims) if k%4==2]
lsd=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
def segs(im,L=28):
    g=cv2.imread(S+'im/0/'+im.name,0); m=cv2.erode((cv2.imread(S+'mk/0/'+im.name+'.png',0)>0).astype(np.uint8),np.ones((13,13)))>0; s=lsd.detect(g)[0]; s=np.zeros((0,4)) if s is None else s.reshape(-1,4); s=s[np.hypot(s[:,2]-s[:,0],s[:,3]-s[:,1])>L]
    t=np.linspace(0,1,7)[None,:,None]; p=s[:,None,:2]*(1-t)+s[:,None,2:]*t; i=np.clip(p.astype(int),0,[W-1,H-1]); return s[m[i[...,1],i[...,0]].all(1)],m
def pr(G,X): c=X@G[:,:3].T+G[:,3]; return c[...,:2]/c[...,2:]*f+[cx,cy],c[...,2]
def perp(a,b,p): d=b-a; n=np.array([-d[1],d[0]])/(np.linalg.norm(d)+1e-9); return (p-a)@n
t0=time.process_time(); raw=[]; Gs=[]
for k,im in enumerate(key):
    G=im.cam_from_world().matrix(); Gs.append(G); s,m=segs(im); Z,_=raster(P,F,G,f,cx,cy,W,H)
    for a in s:
        p0,p1=a[:2],a[2:]; d=(p1-p0)/np.linalg.norm(p1-p0); n=np.array([-d[1],d[0]]); t=np.linspace(.04,.96,13)[:,None]; c=p0*(1-t)+p1*t; z=[]
        for o in (-3,3): i=np.clip((c+n*o).astype(int),0,[W-1,H-1]); z.append(Z[i[:,1],i[:,0]])
        z=np.array(z); z=z[np.median(z,1).argmin()]; g=z<1e8
        if g.sum()<9: continue
        A=np.c_[t[g,0],np.ones(g.sum())]; w=np.ones(g.sum()); y=1/z[g]                               # a straight 3D line has linear inverse depth along the picture
        for _ in range(6): h=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0]; r=np.abs(A@h-y)/y; w=1/np.sqrt(1+(r/.02)**2)
        if np.median(r)>.03: continue
        e=1/np.array([h[1],h[0]+h[1]]); 
        if (e<=0).any() or e.max()>400: continue
        X=np.array([np.r_[(p-[cx,cy])/f*zz,zz] for p,zz in zip((p0,p1),e)]); raw.append((k,a,(X-G[:,3])@G[:,:3]))
raw.sort(key=lambda r:-np.linalg.norm(r[1][2:]-r[1][:2])); cl=[]
for r in raw:
    G=Gs[r[0]]; best=None
    for c in cl:
        u,z=pr(G,c['X'])
        if (z<.1).any(): continue
        e=max(abs(perp(u[0],u[1],r[1][:2])),abs(perp(u[0],u[1],r[1][2:])))
        if e>5: continue
        d=c['X'][1]-c['X'][0]; L=np.linalg.norm(d); d=d/L; t=np.sort((r[2]-c['X'][0])@d); off=np.linalg.norm(np.cross(r[2]-c['X'][0],d),axis=1).max()
        if t[1]<-.15*L or t[0]>1.15*L or off>.12*z.mean() : continue
        if best is None or e<best[0]: best=(e,c)
    if best: best[1]['s'].append(r)
    else: cl.append(dict(X=r[2],s=[r]))
out=[]
for c in cl:
    if len({r[0] for r in c['s']})<5: continue
    X=c['X']; d=X[1]-X[0]; L=np.linalg.norm(d); d/=L; a=np.cross(d,[0,0,1.]) if abs(d[2])<.9 else np.cross(d,[1.,0,0]); a/=np.linalg.norm(a); b=np.cross(d,a)
    def fun(v):
        Y=np.array([X[0]+v[0]*a+v[1]*b,X[1]+v[2]*a+v[3]*b]); o=[]
        for r in c['s']: u,_=pr(Gs[r[0]],Y); o+=[perp(u[0],u[1],r[1][:2]),perp(u[0],u[1],r[1][2:])]
        return np.array(o)
    s=least_squares(fun,np.zeros(4),loss='soft_l1',f_scale=1.,x_scale=L*.02); v=s.x; Y=np.array([X[0]+v[0]*a+v[1]*b,X[1]+v[2]*a+v[3]*b]); e=np.median(np.abs(fun(v)))
    if e>1.5: continue
    d=Y[1]-Y[0]; d/=np.linalg.norm(d); t=np.array([np.sort((r[2]-Y[0])@d) for r in c['s']]); out.append((np.array([Y[0]+d*np.percentile(t[:,0],12),Y[0]+d*np.percentile(t[:,1],88)]),len(c['s'])))
print('segments',len(raw),'-> 3D strokes',len(out),'cpu %.0fs for %d keyframes'%(time.process_time()-t0,len(key)),flush=True)
E=[];seen=0
for im in test:
    G=im.cam_from_world().matrix(); s,m=segs(im,22); dir_=np.arctan2(s[:,3]-s[:,1],s[:,2]-s[:,0])
    for X,_ in out:
        u,z=pr(G,X)
        if (z<.1).any(): continue
        t=np.linspace(0,1,9)[:,None]; p=u[0]*(1-t)+u[1]*t; g=(p[:,0]>3)&(p[:,0]<W-3)&(p[:,1]>3)&(p[:,1]<H-3)
        if g.sum()<5: continue
        i=p[g].astype(int)
        if not m[i[:,1],i[:,0]].all(): continue
        seen+=1; an=np.arctan2(*(u[1]-u[0])[::-1]); da=np.abs((dir_-an+np.pi/2)%np.pi-np.pi/2); mid=(s[:,:2]+s[:,2:])/2; e=np.abs(np.array([perp(u[0],u[1],q) for q in mid])) if len(mid) else np.array([9.]); d=(u[1]-u[0])/np.linalg.norm(u[1]-u[0]); al=(mid-u[0])@d; ok=(da<np.radians(3.5))&(e<8)&(al>-5)&(al<np.linalg.norm(u[1]-u[0])+5) if len(mid) else np.array([False])
        if ok.any(): E.append(e[ok].min())
E=np.array(E); print('on %d unused frames: %d of %d visible strokes find their real edge, error median %.2f px, 90%% under %.2f px (960 wide)'%(len(test),len(E),seen,np.median(E),np.percentile(E,90)))
np.savez(O+'lines3d.npz',X=np.array([o[0] for o in out]),n=np.array([o[1] for o in out]))
r=[]
for im in (test[2],test[len(test)//3],test[2*len(test)//3],test[-2]):
    G=im.cam_from_world().matrix(); a=cv2.imread(S+'im/0/'+im.name); m=cv2.imread(S+'mk/0/'+im.name+'.png',0)>0; Z,_=raster(P,F,G,f,cx,cy,W,H); ink=np.zeros((H,W),np.uint8)
    for X,_ in out:
        t=np.linspace(0,1,60)[:,None]; Y=X[0]*(1-t)+X[1]*t; c=Y@G[:,:3].T+G[:,3]
        if (c[:,2]<.1).any(): continue
        u=c[:,:2]/c[:,2:]*f+[cx,cy]
        for k in range(59):
            x,y=int(u[k,0]),int(u[k,1])
            if 0<=x<W and 0<=y<H and c[k,2]<Z[max(0,y-2):y+3,max(0,x-2):x+3].max()*1.06: cv2.line(ink,tuple(np.int32(u[k]*16)),tuple(np.int32(u[k+1]*16)),255,2,cv2.LINE_AA,4)
    al=(ink/255.*m)[...,None]; r.append(np.clip(a*.8*(1-al)+255*al,0,255).astype(np.uint8))
cv2.imwrite(O+'lines3d.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]),[1,92])
