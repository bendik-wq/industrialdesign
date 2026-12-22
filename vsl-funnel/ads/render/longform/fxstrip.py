"""python3 fxstrip.py OUT.jpg cols T,T,T"""
import sys, cv2, numpy as np, motion as M, pv, time
M.load(); I = []
for t in map(float, sys.argv[3].split(',')):
    for f, im, m in pv.frames(t, 1): a = time.time(); i = M.compose(im, m, f / M.F, pv.K).copy(); i = cv2.resize(i, (640, 360), interpolation=cv2.INTER_AREA); cv2.putText(i, f'{t:.2f} {int((time.time() - a) * 1000)}ms', (6, 352), 0, .45, (0, 220, 255), 1, cv2.LINE_AA); I.append(i)
c = int(sys.argv[2]); I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 90])
