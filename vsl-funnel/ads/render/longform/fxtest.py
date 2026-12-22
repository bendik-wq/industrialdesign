import sys, cv2, numpy as np, motion as M, pv, time
M.load(); I=[]
for t in map(float, sys.argv[2].split(',')):
    row=[]
    for fx in (False, True):
        M.FX=fx
        for f, im, m in pv.frames(t,1): a=time.time(); row.append(M.compose(im,m,f/M.F,pv.K).copy()); print(t,fx,round(time.time()-a,3))
    I.append(np.hstack(row))
cv2.imwrite(sys.argv[1], np.vstack(I), [1, 92])
