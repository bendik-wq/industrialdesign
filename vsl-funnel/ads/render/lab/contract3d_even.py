"""python3 contract3d_even.py OUTDIR: pictures of few samples keep faint pink or green clouds in the paper (2 to 3 per cent). The colour bare paper has at each brightness is taken from five finished shots, slow drifts from it are divided out; print, ink and light stay. hero4k/finale 900, hero4k/last 1 2 -> OUTDIR"""
import os, sys, cv2, numpy as np
cv2.setNumThreads(1); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); L = lambda s, f: cv2.imread(f"{os.environ['LF']}/hero4k/{s}/{f:05d}.jpg")
lin=lambda y: np.where(y<=.04045,y/12.92,((y+.055)/1.055)**2.4).astype(np.float32); enc=lambda y: np.where(y<=.0031308,y*12.92,1.055*np.maximum(y,1e-9)**(1/2.4)-.055).astype(np.float32)
def field(s,f):
    """colour of the bare paper over the frame, ratio B/G and R/G, 1/8 size, nan where there is print or dark"""
    a=lin(cv2.resize(L(s,f),(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)/255); g=a[...,1]; sat=(a.max(2)-a.min(2))/np.maximum(a.max(2),1e-4); ok=(g>.10)&(sat<.30)&(g>cv2.GaussianBlur(g,(0,0),4)*.93); return a,ok
def low(a,ok,sig=11):
    w=cv2.GaussianBlur(ok.astype(np.float32),(0,0),sig); return [cv2.GaussianBlur(np.where(ok,np.log(np.maximum(a[...,c],1e-4)/np.maximum(a[...,1],1e-4)),0).astype(np.float32),(0,0),sig)/np.maximum(w,.02) for c in (0,2)],w
pool=[field(*q) for q in (('stamp',26),('verso',638),('finale',862),('finale',900),('last',2))]; G_=np.concatenate([a[...,1][ok] for a,ok in pool]); E_=np.quantile(G_,np.linspace(0,1,14)); CUR={c:[np.median(np.log(np.maximum(np.concatenate([a[...,c][ok] for a,ok in pool]),1e-4)/G_)[(G_>=x)&(G_<=y)]) for x,y in zip(E_[:-1],E_[1:])] for c in (0,2)}
for s,f in (('finale',900),('last',1),('last',2)):
    a,ok=field(s,f); g=a[...,1]; res=[]; n=np.interp(0,[0],[0])
    for c in (0,2):
        q=np.log(np.maximum(a[...,c],1e-4)/np.maximum(g,1e-4)); e,m=E_,CUR[c]; q=np.where(ok,q-np.interp(g,(e[:-1]+e[1:])/2,m),0).astype(np.float32); w=cv2.GaussianBlur(ok.astype(np.float32),(0,0),9); res.append(cv2.GaussianBlur(q,(0,0),9)/np.maximum(w,.10)*np.clip(w*4,0,1))
    i=L(s,f); H_,W_=i.shape[:2]; r=np.random.default_rng(f)
    print(s,f,'stain before, B and R, per cent:',[round(float(np.percentile(np.abs(x[ok]),95)*100),2) for x in res])
    for y in range(0,H_,480):                                  # in strips, little memory
        t=lin(i[y:y+480].astype(np.float32)/255)
        for c,x in zip((0,2),res):
            M=np.float32([[W_/270,0,W_/540-.5],[0,H_/480,H_/960-.5-y]]); t[...,c]*=np.exp(-cv2.warpAffine(x,M,(W_,t.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
        i[y:y+480]=np.clip(enc(t)*255+r.random(t.shape,np.float32)-.5+.5,0,255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/{s}_{f}.jpg',i,[1,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
