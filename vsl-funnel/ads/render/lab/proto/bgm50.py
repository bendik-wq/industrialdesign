import sys; B='/tmp/claude-0/s/215722619794/scratchpad/'; sys.path.insert(0,B+'research/src/bgmv2')
import torch,cv2,numpy as np,time,resource
from model import MattingRefine
torch.set_num_threads(1)
m=MattingRefine('resnet50',.25,'sampling',80000,3); print(m.load_state_dict(torch.load(B+'research/models/bgm/pytorch_resnet50.pth',map_location='cpu',weights_only=True),strict=False)); m.eval()
f=lambda p:torch.from_numpy(cv2.imread(p)[...,::-1].copy()).permute(2,0,1)[None].float()/255
b=f(B+'depth/plate.jpg')
for fr in sys.argv[1:]:
    s=f(B+f'depth/_plate/{fr}.png')
    with torch.no_grad(): m(s,b); c=time.process_time(); r=m(s,b); print('BGMv2 r50 1080p cpu %.1fs peak %.1fGB'%(time.process_time()-c,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6))
    np.save(B+f'research/out/a_bgm50_{fr}.npy',r[0][0,0].numpy())
