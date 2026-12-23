import sys; B='/tmp/claude-0/s/215722619794/scratchpad/'; sys.path.insert(0,B+'research/pylib')
import numpy as np,cv2,time
from pymatting.foreground.estimate_foreground_ml import estimate_foreground_ml
im=cv2.imread(B+'depth/_plate/003.png').astype(np.float64)/255; a=np.load(B+'research/out/a_rvm_003.npy').astype(np.float64)
estimate_foreground_ml(im[:200,:200],a[:200,:200]); t=time.process_time(); F=estimate_foreground_ml(im,a); print('foreground colours 1080p cpu %.2fs'%(time.process_time()-t))
x0,y0,w,h=690,290,330,330; r=[]
for q in (im,F): c=q*a[...,None]+np.array([.09,.085,.08])*(1-a[...,None]); r.append(cv2.resize((np.clip(c[y0:y0+h,x0:x0+w],0,1)*255).astype(np.uint8),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
cv2.imwrite(B+'research/out/fg.jpg',np.hstack(r),[1,93])
