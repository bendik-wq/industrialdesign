import numpy as np,cv2,time,sys
src=open('/tmp/claude-0/s/215722619794/scratchpad/research/proto/planes.py').read(); src=src[:src.index("def lamp2")].replace("rng.choice(len(F),260,p=pr_)","rng.choice(len(F),70,p=pr_)")
i=src.index("t0=time.process_time(); fc=P[F].mean(1)"); src=src[:i]+"P0,F0=P,F; F=F[::9]\n"+src[i:]; exec(src); F=F0
import json; Wj=json.load(open(B+'lfx/R/uniform/world.json')); k0=[q for q in Wj if q.isdigit()][0]; A=np.array(Wj[k0]['A']); up=A[:,2]/np.linalg.norm(A[:,2])
def hatch(im,TP=8.5,ang=38.,dim=.34):
    I,m,G=load(im); Z,_=raster(P,F,G,f,cx,cy,W,H); ok=Z<1e8; y,x=np.mgrid[0:H,0:W].astype(np.float32); ray=np.stack([(x-cx)/f,(y-cy)/f,np.ones_like(x)],-1); e=-G[:,:3].T@G[:,3]; rw=ray@G[:,:3]; L=cv2.bilateralFilter(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY),9,30,7).astype(np.float32)/255
    bd=np.full((H,W),.05); wid=np.full((H,W),-1); S=np.zeros((H,W)); RH=np.ones((H,W)); c=time.process_time()
    for n,(pn,pd) in enumerate(planes):
        if (pd-pn@e)<0: pn,pd=-pn,-pd
        den=rw@pn; z=(pd-pn@e)/np.where(np.abs(den)<1e-6,1e-6,den); r=np.abs(z/Z-1); u=(r<bd)&(z>0)&ok; bd[u]=r[u]; wid[u]=n
        ax=np.cross(up,pn); ax=ax/np.linalg.norm(ax) if np.linalg.norm(ax)>.3 else np.cross(pn,[1.,0,0]); ax/=np.linalg.norm(ax); ay=np.cross(pn,ax); d=ax*np.cos(np.radians(ang))+ay*np.sin(np.radians(ang)); X=e+rw*z[...,None]; s=X@d; g=np.hypot(np.gradient(s,axis=1),np.gradient(s,axis=0)); S[u]=s[u]; RH[u]=g[u]
    wid=cv2.medianBlur(wid.astype(np.float32),5); l=np.log2(TP*np.maximum(RH,1e-6)); k=np.floor(l); fr=l-k; sp=2.**k; j=np.round(S/sp); dpx=np.abs(S-j*sp)/RH; tone=np.clip((L-.13)/.62,0,1)**.9; w=TP*.62*tone*np.where(j%2==0,1.,1-fr); a=np.clip(w/2-dpx+.5,0,1)*(wid>=0)*np.clip(w*1.5,0,1)
    t=time.process_time()-c; lin=(I/255.)**2.2*dim; o=lin*(1-a[...,None]*.9)+a[...,None]*np.array([.86,.88,.9])*.62; o=np.clip(o,0,1)**(1/2.2)*255; al=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]; return (o*al+I*(1-al)).astype(np.uint8),t
hatch(ims[58]); r=[]; ts=[]
for n in (58,62,74,118): o,t=hatch(ims[n]); r.append(o); ts.append(t)
print('hatching cpu %.2fs per frame at 960x540 in plain numpy'%np.mean(ts)); cv2.imwrite(O+'hatch.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]),[1,93])
