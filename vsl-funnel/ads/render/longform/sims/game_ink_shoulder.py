"""His real shoulder as ground for the reel r_boss_level.py: the outline of shirt and neck on the left of the picture, and how it moves with him in every frame. python3 game_ink_shoulder.py -> $LF/sims/boss_shoulder.npz (source pixels, one row per reel frame)"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../reels_motion']
import numpy as np, cv2, vert as V; V.load('boss_level', design=False); import motion as M
K5 = V.at('You remember'); a = max(n0 for n0, *_ in V.R['seg'] if n0 / M.F <= K5); b = max(n0 for n0, *_ in V.R['seg'] if n0 / M.F <= V.at("you're up to the boss") + .1); XS = np.arange(1040, 1960, 8)      # source columns from the sleeve to the neck
YS = np.arange(1000, 1640, 8); edge = np.full((b - a, len(YS)), np.nan); prof = np.full((b - a, len(XS)), np.nan); sh = np.zeros((b - a, 2)); ref = None; cl0 = -1; lk = dict(winSize=(31, 31), maxLevel=3, criteria=(3, 40, .003))
for i, im, m in V.proxies(a, b - a):
    m = V.alone(m, V.srcf(i / M.F), im); g = cv2.createCLAHE(4., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); cl = V.R['cl'][i]
    if cl != cl0:                                                                # folds of the shirt on that shoulder, followed from the first frame of the take
        cl0, ref = cl, g; k = np.zeros_like(g); k[405:500, 285:420] = 255; k[cv2.erode(np.uint8(m > .9), np.ones((9, 9), np.uint8)) == 0] = 0; p0 = cv2.goodFeaturesToTrack(g, 60, .01, 6, mask=k); p = p0.copy()
    p, ok, _ = cv2.calcOpticalFlowPyrLK(ref, g, p0, p.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk); q = (p - p0)[:, 0][ok[:, 0] > 0]; d = np.median(q, 0); q = q[np.hypot(*(q - d).T) < 2.5]; d = q.mean(0) if len(q) > 4 else d; sh[i - a] = d * 4; p = p0 + d.astype(np.float32)
    for k, y in enumerate(YS):                                                   # jaw and neck, seen from the shoulder: the first of him to the right of column 1440
        r_ = m[y // 4, 360:]; j = int(np.argmax(r_ > .5))
        if r_[j] > .5: u = (r_[j] - .5) / max(1e-3, r_[j] - r_[j - 1]) if j else 0.; edge[i - a, k] = (360 + j - u + .5) * 4
    for k, x in enumerate(XS):
        c = m[:, min(959, x // 4)]; y = 539
        if c[500:].max() < .5: continue
        y = 500 + int(np.flatnonzero(c[500:] > .5)[-1])
        while y > 1 and c[y] > .5: y -= 1
        u = (c[y + 1] - .5) / max(1e-3, c[y + 1] - c[y]); prof[i - a, k] = (y + 1 - u + .5) * 4
cl = V.R['cl'][a:b]; G = np.zeros_like(prof)
for q in np.unique(cl):
    j = np.flatnonzero(cl == q); s = np.stack([cv2.GaussianBlur(sh[j, k][:, None].astype(np.float32), (1, 0), 0, sigmaY=1.2, borderType=cv2.BORDER_REPLICATE)[:, 0] if len(j) > 4 else sh[j, k] for k in (0, 1)], 1); sh[j] = s
    al = np.array([np.interp(XS, XS - s[n, 0], prof[j[n]] - s[n, 1]) for n in range(len(j))]); md = np.nanmedian(al, 0); G[j] = md; print('clip', q, 'frames', len(j), 'shift range', np.ptp(s, axis=0).round(1), 'outline noise', np.nanmedian(np.nanstd(al, 0)).round(2), 'px')
E_ = edge.copy()
for q in np.unique(cl): j = np.flatnonzero(cl == q); z = edge[j]; w = np.exp(-np.arange(-3, 4) ** 2 / 3.); E_[j] = np.stack([np.nansum([w[d + 3] * z[np.clip(np.arange(len(j)) + d, 0, len(j) - 1)] for d in range(-3, 4)], 0) / w.sum()])[0]
np.savez_compressed(M.LF + '/sims/boss_shoulder.npz', ys=YS, edge=E_.astype(np.float32), a=a, xs=XS, ground=G.astype(np.float32), shift=sh.astype(np.float32), cl=cl)
