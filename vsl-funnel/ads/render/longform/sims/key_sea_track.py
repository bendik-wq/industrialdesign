"""How the handheld camera drifts, for ink that stands behind a real pane (kind live without a 3D solve): anchors from `platebuild.py track` (every frame or only some), then optical flow of every frame against one reference frame.
    python3 key_sea_track.py W N     (W of N workers)    then    python3 key_sea_track.py join    -> $LF/track_glass.npz (M: frame -> reference, 960 px)"""
import sys, os; sys.path[:0]=[''+os.path.dirname(os.path.abspath(__file__))+'/..']
import cv2, numpy as np, json, os, pv; cv2.setNumThreads(1)
LF=os.environ['LF']
if sys.argv[1]=='join': import glob; np.savez(LF+'/track_glass.npz',M=np.concatenate([np.load(f) for f in sorted(glob.glob(LF+'/tmp/dense_*.npy'))])); sys.exit()
 a_,b_=os.environ.get('FPS','24000/1001').split('/'); F=int(a_)/int(b_); st=json.load(open(LF+'/story.json')); N=st['total']; RUN=[(a+o,b+o) for a,b,o in st['src']]
M=np.concatenate([np.load(f'{LF}/room/tk_{i}.npz')['M'] for i in range(4)]); ok=np.isfinite(M[:,0,0]); S=M.copy()
r=max(RUN,key=lambda r:r[1]-r[0]); REF=r[0]+(r[1]-r[0])//2
for a,b in RUN:
    x=np.arange(a,b); k=ok[a:b]
    for i in range(6): S[a:b].reshape(-1,6)[:,i]=np.interp(x,x[k],M[a:b].reshape(-1,6)[k,i])
R=next(pv.frames(REF/F,1)); g0=cv2.cvtColor(R[1],cv2.COLOR_BGR2GRAY); ma=np.uint8(cv2.dilate(np.uint8(R[2]>.05),np.ones((25,25),np.uint8))==0)*255; ma[:, -8:]=0
p0=cv2.goodFeaturesToTrack(g0,420,.004,9,mask=ma); D=S.copy(); n=[]; f0=0; W,NW=int(sys.argv[1]),int(sys.argv[2]); A,B=N*W//NW,N*(W+1)//NW
for f,im,m in pv.frames(A/F,B-A):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); inv=cv2.invertAffineTransform(S[f]); g1=np.float32(cv2.transform(p0,inv)); q,s,e=cv2.calcOpticalFlowPyrLK(g0,g,p0,g1.copy(),winSize=(21,21),maxLevel=2,flags=cv2.OPTFLOW_USE_INITIAL_FLOW,criteria=(3,30,.005))
    mm=cv2.dilate(np.uint8(m>.05),np.ones((17,17),np.uint8)); xy=q[:,0]; i=np.clip(xy.astype(int),0,(959,539)); good=(s[:,0]>0)&(mm[i[:,1],i[:,0]]==0)&(np.abs(xy-g1[:,0]).max(1)<14)
    if good.sum()<25: n.append(0); continue
    X,inl=cv2.estimateAffinePartial2D(q[good],p0[good],ransacReprojThreshold=.8,maxIters=3000,confidence=.999)
    if X is not None and inl.sum()>=20: D[f]=X; n.append(int(inl.sum()))
    else: n.append(0)
np.save(f'{LF}/tmp/dense_{W}.npy',D[A:B]); n=np.array(n); print(W,'frames',B-A,'weak',(n==0).sum(),'inliers',np.median(n),'worst move from sparse px',np.round(np.abs((D[A:B]-S[A:B]) @ np.array((480,270,1.))).max(),2),'median',np.round(np.median(np.abs((D[A:B]-S[A:B])@np.array((480,270,1.)))),2))
