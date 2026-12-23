"""light the flow meter cannot see: brightness of 24 room tiles, frame by frame. a flicker is a tile that jumps and jumps back.
    python3 light_lens_check.py REEL FROM TO      (2 to 4 seconds at a time, about 0.3 s a frame)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../reels_motion')
import vert as V, motion as M, numpy as np, cv2
V.load(sys.argv[1]); a,b=float(sys.argv[2]),float(sys.argv[3]); f0,f1=V._i(a),V._i(b); B=[]
HK=[]
def grab(bg,ctx): HK.append(cv2.resize(cv2.cvtColor(bg,cv2.COLOR_BGR2GRAY)[:300],(4,6),interpolation=cv2.INTER_AREA).astype(float)); return bg
M.HOOKS['room'].append(grab)
for i,im,m in V.proxies(f0,f1-f0):
    n=len(HK); V.frame(im,m,i/M.F,.125)
    B.append(HK[-1] if len(HK)>n else np.full((6,4),np.nan))
B=np.array(B); d=np.diff(B,axis=0); T=(f0+np.arange(len(B)))/M.F
fl=np.minimum(np.abs(d[:-1]),np.abs(d[1:]))*(d[:-1]*d[1:]<0); print(f'{a}-{b}: worst there-and-back {np.nanmax(fl):.2f} grey levels at {T[1+int(np.nanargmax(np.nanmax(fl,(1,2))))]:.2f}s; biggest step {np.nanmax(np.abs(d)):.1f} at {T[1+int(np.nanargmax(np.nanmax(np.abs(d),(1,2))))]:.2f}s')
