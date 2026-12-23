"""1) an empty plate for any handheld frame, from real pixels of other frames through the mesh   2) a drawn lamp that lights the real place, shadows marched through the TSDF"""
import numpy as np,cv2,time,sys,numba as nb,pycolmap
B='/tmp/claude-0/s/215722619794/scratchpad/'; S=B+'lfx/R/uniform/solve/'; O=B+'research/out/'; W,H=960,540
q=np.load(O+'mesh.npz'); P,F,(f,cx,cy)=q['P'],q['F'],q['K']; v=np.load(O+'vol.npz'); V,Wt,lo,vs=v['V'],v['Wt'],v['lo'],float(v['vs'])
src=open(B+'research/proto/fuse2.py').read(); a=src.index("@nb.njit(cache=True)\ndef raster"); exec(src[a:src.index("e2=[]; t0")].replace("cache=True",""))
R=pycolmap.Reconstruction(S+'sfm/0/best'); ims=sorted(R.images.values(),key=lambda i:i.name); key=ims[::4]
load=lambda im:(cv2.imread(S+'im/0/'+im.name),cv2.imread(S+'mk/0/'+im.name+'.png',0)>0,im.cam_from_world().matrix())
KF=[load(i) for i in key]; ZF=[raster(P,F,G,f,cx,cy,W,H)[0] for _,_,G in KF]; er=np.ones((11,11),np.uint8); KM=[cv2.erode(m.astype(np.uint8),er) for _,m,_ in KF]
def plate(im,skip=None,best=7):
    I,m,G=load(im); Z,_=raster(P,F,G,f,cx,cy,W,H); y,x=np.mgrid[0:H,0:W].astype(np.float32); X=np.stack([(x-cx)/f*Z,(y-cy)/f*Z,Z],-1); X=(X-G[:,3].astype(np.float32))@G[:,:3].astype(np.float32); c0=-G[:,:3].T@G[:,3]
    order=np.argsort([np.linalg.norm(-g[:,:3].T@g[:,3]-c0)+20*np.degrees(np.arccos(np.clip(g[2,:3]@G[2,:3],-1,1)))/60 for _,_,g in KF]); acc=np.zeros((H,W,3),np.float32); w=np.zeros((H,W),np.float32)
    ref=cv2.GaussianBlur(I.astype(np.float32),(0,0),25)
    for j in order:
        if skip is not None and abs(key.index(key[j])-skip)<1: continue
        J,mj,g=KF[j]; c=X@g[:,:3].T.astype(np.float32)+g[:,3].astype(np.float32); z=c[...,2]; mx=c[...,0]/z*f+cx; my=c[...,1]/z*f+cy; col=cv2.remap(J,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR).astype(np.float32)
        ok=(cv2.remap(KM[j],mx.astype(np.float32),my.astype(np.float32),cv2.INTER_NEAREST)>0)&(np.abs(cv2.remap(ZF[j],mx.astype(np.float32),my.astype(np.float32),cv2.INTER_NEAREST)/z-1)<.05)&(z>.05)&(Z<1e8)
        k=(ok&(w<best)).astype(np.float32)*np.exp(-w*.7); 
        both=ok&m
        if both.sum()>4000: r=(np.median(I[both].astype(np.float32),0)+1)/(np.median(col[both],0)+1); col*=np.clip(r,.6,1.6)
        acc+=col*k[...,None]; w+=k
        if (w[Z<1e8]>1.5).mean()>.995: break
    return I,m,G,Z,acc/np.maximum(w,1e-6)[...,None],w>0
t=[];ps=[];cov=[];out=[]
plate(ims[2])
for n in (6,58,110,154):
    im=ims[n]; c=time.process_time(); I,m,G,Z,E,ok=plate(im); t.append(time.process_time()-c); hid=~m; cov.append((ok&hid).sum()/hid.sum()); g=ok&(cv2.erode(m.astype(np.uint8),np.ones((9,9)))>0); ps.append(10*np.log10(255**2/np.mean((E[g]-I[g])**2))); E[~ok]=0; out.append(np.hstack([I,np.clip(E,0,255).astype(np.uint8)]))
print('empty plate: cpu %.1fs per frame, %.0f%% of what he hides is filled with real pixels, %.1f dB against the visible background'%(np.mean(t),100*np.mean(cov),np.mean(ps)),[round(float(x),2) for x in cov])
cv2.imwrite(O+'plate_ibr.jpg',cv2.resize(np.vstack(out),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,92])
@nb.njit(fastmath=True)
def shadow(X,N,ok,V,Wt,lo,vs,L,k):
    H,W=ok.shape; o=np.zeros((H,W),np.float32); D=V.shape
    for y in range(H):
        for x in range(W):
            if not ok[y,x]: continue
            p=X[y,x]+N[y,x]*vs*2.2; d=L-p; dist=np.sqrt((d*d).sum()); d=d/dist; s=1.; t=vs*2.
            while t<dist-vs*2:
                g=((p+d*t)-lo)/vs; i,j,l=int(g[0]),int(g[1]),int(g[2])
                if i<0 or j<0 or l<0 or i>=D[0]-1 or j>=D[1]-1 or l>=D[2]-1: t+=vs*2; continue
                if Wt[i,j,l]<=1e-4: t+=vs; continue
                a,b,c=g[0]-i,g[1]-j,g[2]-l; h=0.
                for aa in range(2):
                    for bb in range(2):
                        for cc in range(2): h+=V[i+aa,j+bb,l+cc]*(a if aa else 1-a)*(b if bb else 1-b)*(c if cc else 1-c)
                s=min(s,.5+.5*h*5*vs*k/t); 
                if s<=0: s=0.; break
                t+=max(vs*.7,h*4*vs)
            o[y,x]=max(0.,s)
    return o
def lamp(im,L,colr,power,dim=.33):
    I,m,G=load(im); Z,_=raster(P,F,G,f,cx,cy,W,H); ok=Z<1e8; iz=np.where(ok,1/Z,0).astype(np.float32); y,x=np.mgrid[0:H,0:W].astype(np.float32); iz=cv2.bilateralFilter(iz,9,float(np.median(iz[ok]))*.05,5)
    b=lambda q:cv2.boxFilter(q,-1,(15,15)); mx,my=b(x),b(y); mi=b(iz); vx=b(x*x)-mx*mx; vy=b(y*y)-my*my; gx=(b(x*iz)-mx*mi)/vx; gy=(b(y*iz)-my*mi)/vy; n=np.stack([gx*f,gy*f,iz-gx*(x-cx)-gy*(y-cy)],-1); n=-n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
    z=1/np.maximum(iz,1e-6); X=np.stack([(x-cx)/f*z,(y-cy)/f*z,z],-1); X=((X-G[:,3])@G[:,:3]).astype(np.float64); N=(n@G[:,:3]).astype(np.float64); sh=shadow(X,N,ok,V,Wt,lo.astype(np.float64),vs,np.asarray(L,float),9.); sh=cv2.GaussianBlur(sh,(0,0),1.6)
    d=np.asarray(L)-X; r=np.linalg.norm(d,axis=-1); nl=np.maximum((d/r[...,None]*N).sum(-1),0); li=power*nl*sh/(r*r); lin=(I/255.)**2.2; o=lin*(dim+li[...,None]*np.array(colr)); o=(np.clip(o,0,1)**(1/2.2)*255); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; return (o*a+I*(1-a)).astype(np.uint8),G
im=ims[58]; _,_,G=load(im); C=-G[:,:3].T@G[:,3]; 
pt=lambda u,vv,z:(np.array([(u-cx)/f*z,(vv-cy)/f*z,z])-G[:,3])@G[:,:3]
L1=pt(330,120,24.); r=[]; lamp(im,L1,(.55,.8,1.),1.); c=time.process_time(); 
for n,p in ((58,L1),(66,L1),(74,pt(840,60,20.)),(110,pt(180,330,20.))):
    o,g=lamp(ims[n],p,(.55,.8,1.),900.); q_=p@g[:,:3].T+g[:,3]; u=(q_[:2]/q_[2]*f+[cx,cy]).astype(int); m=load(ims[n])[1]
    if 0<=u[0]<W and 0<=u[1]<H and m[u[1],u[0]]: cv2.circle(o,tuple(int(k) for k in u),9,(255,255,255),2,cv2.LINE_AA)
    r.append(o)
print('drawn lamp on the real place: cpu %.2fs per frame at 960x540'%((time.process_time()-c)/4)); cv2.imwrite(O+'lamp.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]),[1,92])
