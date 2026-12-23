import sys,os; B='/tmp/claude-0/s/215722619794/scratchpad/'; sys.path[:0]=[B+'research/src/cvg__GeoCalib',B+'research/pylib']
import torch,time,resource,glob,numpy as np
torch.set_num_threads(1)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f=None,*a,**k: f
# weights are a known project's file; load tensors only
_l=torch.load
def safe(*a,**k): k['weights_only']=True; return _l(*a,**k)
torch.load=safe
from geocalib import GeoCalib
m=GeoCalib(weights=B+'research/models/geocalib/geocalib-pinhole.tar')
fs=sorted(glob.glob(B+'lfx/R/uniform/solve/im/0/*.jpg'))
import pycolmap
r=pycolmap.Reconstruction(B+'lfx/R/uniform/solve/sfm/0/best'); byn={i.name:i for i in r.images.values()}
fs=[f for f in fs if os.path.basename(f) in byn]; pick=fs[::max(1,len(fs)//8)][:8]; up=[]; F=[]
for f in pick:
    im=m.load_image(f); c=time.process_time(); o=m.calibrate(im); c=time.process_time()-c
    cam,g=o['camera'],o['gravity']; fx=float(cam.f[0,1]); d=g.vec3d[0].numpy(); R=byn[os.path.basename(f)].cam_from_world().rotation.matrix(); up.append(R.T@d); F.append(fx)
    print(os.path.basename(f),'focal %.0f (COLMAP 618)'%fx,'cpu %.1fs'%c,flush=True)
up=np.array(up); mean=up.mean(0); mean/=np.linalg.norm(mean); a=np.degrees(np.arccos(np.clip(up@mean,-1,1)))
print('median focal %.0f, error %.1f%%'%(np.median(F),100*(np.median(F)/618.09-1)),'gravity spread between frames (COLMAP rotations taken out): median %.2f deg, max %.2f deg'%(np.median(a),a.max()),'peak %.1fGB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
import json
W=json.load(open(B+'lfx/R/uniform/world.json')); k=[q for q in W if q.isdigit()][0]; A=np.array(W[k]['A']); upw=A[:,2]/np.linalg.norm(A[:,2])
ang=lambda a,b:np.degrees(np.arccos(np.clip(abs(a@b),-1,1)))
print('mean gravity vs bench up axis: %.2f deg (no prior)'%ang(mean,upw)); U=[]
for f in pick:
    im=m.load_image(f); o=m.calibrate(im,priors={'focal':torch.tensor(618.09)}); R=byn[os.path.basename(f)].cam_from_world().rotation.matrix(); U.append(R.T@o['gravity'].vec3d[0].numpy())
U=np.array(U); me=U.mean(0); me/=np.linalg.norm(me); a=np.degrees(np.arccos(np.clip(U@me,-1,1))); print('with true focal: spread median %.2f max %.2f deg, vs bench up %.2f deg'%(np.median(a),a.max(),ang(me,upw)))
