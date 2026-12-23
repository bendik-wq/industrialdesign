"""Room mesh from a handheld clip that already has a camera solve: mono depth per keyframe -> fit to solved points -> TSDF -> mesh. One thread."""
import numpy as np,cv2,glob,os,time,sys,numba as nb,onnxruntime as ort,pycolmap,resource
B='/tmp/claude-0/s/215722619794/scratchpad/'; S=B+'lfx/R/uniform/solve/'; O=B+'research/out/'; N=int(sys.argv[1]) if len(sys.argv)>1 else 36
R=pycolmap.Reconstruction(S+'sfm/0/best'); K=R.cameras[1].params; f,cx,cy,k1=K; W,H=960,540
ims=sorted(R.images.values(),key=lambda i:i.name); ims=ims[::max(1,len(ims)//N)]
so=ort.SessionOptions(); so.intra_op_num_threads=1; s=ort.InferenceSession(B+'models/depth_anything_v2_vits.onnx',so,providers=['CPUExecutionProvider'])
P={i:p.xyz for i,p in R.points3D.items() if len(p.track.elements)>=8}
D=[];T=[];M=[];C=[]; err=[]; t0=time.process_time()
rng=np.random.default_rng(0)
for im in ims:
    a=cv2.imread(S+'im/0/'+im.name); m=cv2.imread(S+'mk/0/'+im.name+'.png',0); x=cv2.resize(a[...,::-1],(518,518),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]; d=s.run(None,{'l_x_':x})[0][0]; d=cv2.resize(d,(W,H),interpolation=cv2.INTER_LINEAR)
    G=im.cam_from_world().matrix(); ids=[p.point3D_id for p in im.points2D if p.has_point3D() and p.point3D_id in P]; X=np.array([P[i] for i in ids]); q=X@G[:,:3].T+G[:,3]; z=q[:,2]; u=q[:,:2]/z[:,None]*f+[cx,cy]
    ok=(z>0)&(u[:,0]>2)&(u[:,0]<W-3)&(u[:,1]>2)&(u[:,1]<H-3); u,z=u[ok],z[ok]; v=d[u[:,1].astype(int),u[:,0].astype(int)]; keep=m[u[:,1].astype(int),u[:,0].astype(int)]>0 if m.mean()>127 or True else None; u,z,v=u[keep],z[keep],v[keep]
    if len(z)<60: continue
    tr=rng.random(len(z))<.7; A=np.c_[v,np.ones_like(v)]; w=np.ones(tr.sum()); y=1/z
    for _ in range(12): c=np.linalg.lstsq(A[tr]*w[:,None],y[tr]*w,rcond=None)[0]; r=np.abs(A[tr]@c-y[tr])/y[tr]; w=1/np.sqrt(1+(r/.05)**2)
    e=np.abs(1/np.maximum(A[~tr]@c,1e-6)-z[~tr])/z[~tr]; err.append(np.median(e)); D.append((1/np.maximum(c[0]*d+c[1],1e-4)).astype(np.float32)); T.append(G); M.append(m>0); C.append(a)
print('keyframes',len(D),'depth cpu %.1fs each'%((time.process_time()-t0)/len(D)),'median depth error on held-out solved points %.1f%%'%(100*np.median(err)),flush=True)
np.savez(O+'fuse_in.npz',D=np.array(D),T=np.array(T),M=np.array(M),C=np.array(C),K=np.array([f,cx,cy]))
