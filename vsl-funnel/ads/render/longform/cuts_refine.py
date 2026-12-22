"""find the exact frame of every framing jump between two track samples -> $LF/room/tr_x.npz (extra samples right before and after the cut)"""
import os, numpy as np, cv2, pv, sys
LF = os.environ['LF']; d = [np.load(f'{LF}/room/tr_{i}.npz') for i in range(4)]; f = np.concatenate([x['f'] for x in d]); M = np.concatenate([x['M'] for x in d]); s = np.hypot(M[:, 0, 0], M[:, 1, 0]); J = [j for j in range(len(f) - 1) if abs(s[j] - s[j + 1]) > .02 or np.abs(M[j, :, 2] - M[j + 1, :, 2]).max() > 4]; w, n = map(int, sys.argv[1].split('/')); F, X = [], []
for j in J[w::n]:
    g = [cv2.cvtColor(cv2.resize(im, (160, 90), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(float) for _, im, _ in pv.frames(f[j] / pv.F, int(f[j + 1] - f[j]) + 1)]; e = [np.abs(b[:45] - a[:45]).mean() for a, b in zip(g, g[1:])]; c = int(f[j]) + int(np.argmax(e)); F += [c, c + 1]; X += [M[j], M[j + 1]]
np.savez(f'{LF}/room/trx_{w}.npz', f=np.array(F), M=np.array(X)); print(w, len(F) // 2, 'cuts')
