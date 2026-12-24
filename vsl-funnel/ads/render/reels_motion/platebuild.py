"""The empty room, from footage on a stand or a following gimbal: every frame is locked to one reference by the room itself (he is masked), then the middle value of many frames is kept wherever he was not.
    python3 platebuild.py track W/N     where every frame points (four workers)
    python3 platebuild.py plate         -> $LF/room/plate.png, hole.png (never seen: always behind him), track.npz (f, M, cut), $LF/stage.json (one flat wall; put real planes in by hand, see ../longform/stage.py)
    python3 platebuild.py grid OUT.jpg  the plate with the 1740-wide coordinates that planes are written in"""
import json, os, subprocess as sp, sys, warnings
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../longform']; LF, SRC = os.environ['LF'], os.environ['SRC']; F = (lambda a, b: int(a) / int(b))(*os.environ.get('FPS', '24000/1001').split('/')); w, h = 960, 540; cv2.setNumThreads(1); st = json.load(open(LF + '/story.json')); N = st['total']; RUN = [(a + o, b + o) for a, b, o in st["src"]]; mode = sys.argv[1]; REF = int(os.environ.get('REF', max(RUN, key=lambda r: r[1] - r[0])[0] + (lambda r: (r[1] - r[0]) // 2)(max(RUN, key=lambda r: r[1] - r[0]))))
if mode == 'track':
    import pv; W, n = map(int, sys.argv[2].split('/')); sift = cv2.SIFT_create(3500, contrastThreshold=.008); bf = cv2.BFMatcher()
    def feat(im, a): g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); return sift.detectAndCompute(g, np.uint8(cv2.dilate(np.uint8(a > .05), np.ones((13, 13), np.uint8)) == 0) * 255)
    R = next(pv.frames(REF / F, 1)); kr, dr = feat(R[1], R[2]); a, b = N * W // n, N * (W + 1) // n; M = np.full((b - a, 2, 3), np.nan); E = np.zeros(b - a, int)
    for f, im, m in pv.frames(a / F, b - a):
        k, d = feat(im, m)
        if d is None or len(k) < 12: continue
        g = [p for p, q in bf.knnMatch(d, dr, k=2) if p.distance < .75 * q.distance]
        if len(g) < 12: continue
        X, i = cv2.estimateAffinePartial2D(np.float32([k[z.queryIdx].pt for z in g]), np.float32([kr[z.trainIdx].pt for z in g]), ransacReprojThreshold=1.2, maxIters=4000, confidence=.9995)
        if X is not None and i.sum() >= 10: M[f - a] = X; E[f - a] = int(i.sum())
    np.savez(f'{LF}/room/tk_{W}.npz', M=M, n=E); print(W, 'frames', b - a, 'lost', int(np.isnan(M[:, 0, 0]).sum()), 'matches', int(np.median(E)))
elif mode == 'plate':
    from scipy.signal import savgol_filter; from scipy.ndimage import median_filter; d = [np.load(f'{LF}/room/tk_{i}.npz') for i in range(4)]; M = np.concatenate([x['M'] for x in d]); n = np.concatenate([x['n'] for x in d]); cut = np.array([a for a, _ in RUN]); still = []
    for a, b in RUN:
        q = M[a:b].reshape(-1, 6); ok = np.isfinite(q[:, 0]); x = np.arange(b - a)
        if not ok.any(): raise SystemExit(f'frames {a}-{b}: the room was never recognised; set REF to a frame that shows the same wall')
        q = np.stack([np.interp(x, x[ok], q[ok, k]) for k in range(6)], 1); q = np.stack([median_filter(q[:, k], 5, mode='nearest') for k in range(6)], 1); c = np.array([(480, 270, 1), (0, 0, 1), (960, 540, 1)]).T; P = (q.reshape(-1, 2, 3) @ c).reshape(len(q), -1); sp_ = np.ptp(P, axis=0).max(); still.append(round(float(sp_), 2))
        if np.percentile(np.abs(P - np.median(P, 0)), 98) < .45: q[:] = np.median(q, 0)      # on a stand: one place for the whole take
        elif len(q) > 13: q = savgol_filter(q, 11, 2, axis=0)
        M[a:b] = q.reshape(-1, 2, 3)
    c = np.array([(0, 0, 1), (960, 0, 1), (0, 540, 1), (960, 540, 1)]).T; P = 4 * (M @ c); x0, y0 = np.floor(P.min((0, 2)) / 8).astype(int) * 8 - 40; x1, y1 = np.ceil(P.max((0, 2)) / 8).astype(int) * 8 + 40; ox, oy, cw, ch = int(-x0), int(-y0), int(x1 - x0), int(y1 - y0); print('room moves at most', still, 'px (of 960) inside the takes | canvas', cw, ch)
    import pv; T = np.unique(np.concatenate([np.linspace(a + 2, b - 3, max(4, round(52 * (b - a) / N))).astype(int) for a, b in RUN])); I, A = [], []
    for t in T:
        r = sp.run(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{max(0, t / F - .004):.4f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout
        if len(r) != 3840 * 2160 * 3: continue
        X = M[t].copy(); X[:, 2] = 4 * M[t][:, 2] + (ox, oy) + (M[t][:, :2] @ np.array((-1.5, -1.5)) + 1.5); m = next(pv.frames(t / F, 1))[2]; I.append(cv2.warpAffine(np.frombuffer(r, np.uint8).reshape(2160, 3840, 3), X, (cw, ch), flags=cv2.INTER_CUBIC)); q = cv2.dilate(np.uint8(m > .03), np.ones((19, 19), np.uint8)); q = cv2.copyMakeBorder(q[1:-1, 1:-1], 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1); Y = M[t].copy(); Y[:, 2] += (ox / 4, oy / 4); A.append(cv2.warpAffine(q, Y, (cw // 4, ch // 4), flags=cv2.INTER_NEAREST, borderValue=1))
    warnings.simplefilter('ignore'); I, A = np.array(I), np.array(A); out = np.zeros((ch, cw, 3), np.uint8); hole = np.zeros((ch, cw), np.uint8)
    for y in range(0, ch, 80):
        q = I[:, y:y + 80].astype(np.float32); a = np.stack([cv2.resize(m[y // 4:(y + 80) // 4], (cw, q.shape[1]), interpolation=cv2.INTER_NEAREST) for m in A]) > 0; q[a] = np.nan; md = np.nanmedian(q, 0); d_ = np.abs(q - md).sum(-1); d_[np.isnan(d_)] = 1e9; k = np.argsort(d_, 0)[:7]; v = np.take_along_axis(q, k[..., None], 0); v[np.take_along_axis(d_, k, 0) > 36] = np.nan; b = np.nanmean(v, 0); b = np.where(np.isnan(b), md, b); out[y:y + 80] = np.nan_to_num(b).clip(0, 255).astype(np.uint8); hole[y:y + 80] = 255 * np.isnan(md[..., 0])
    s = 4; sm = cv2.resize(out, (cw // s, ch // s), interpolation=cv2.INTER_AREA); hs = cv2.dilate(cv2.resize(hole, (cw // s, ch // s), interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8)); f = sm.astype(np.float32); wt = (hs == 0).astype(np.float32); fill = f.copy(); done = wt > 0       # behind him: what is known round about, coarse to fine
    for sg in (4, 10, 24, 60, 150, 400):
        b = cv2.GaussianBlur(wt, (0, 0), sg); c = cv2.GaussianBlur(f * wt[..., None], (0, 0), sg) / (b[..., None] + 1e-6); q = ~done & (b > .02); fill[q] = c[q]; done |= q
    fill = np.where(hs[..., None] > 0, cv2.GaussianBlur(fill, (0, 0), 5), fill); big = cv2.resize(fill, (cw, ch), interpolation=cv2.INTER_CUBIC).clip(0, 255); hb = cv2.dilate(hole, np.ones((5, 5), np.uint8)) > 0; out[hb] = big[hb]; m = cv2.GaussianBlur(cv2.dilate(hole, np.ones((13, 13), np.uint8)), (0, 0), 5)[..., None] / 255.; out = (out * (1 - m) + big * m).clip(0, 255).astype(np.uint8); cv2.imwrite(LF + '/room/plate.png', out); cv2.imwrite(LF + '/room/hole.png', hole); np.savez(LF + '/room/track.npz', f=np.arange(N), M=M, cut=cut)
    old = json.load(open(LF + '/stage.json')) if os.path.exists(LF + '/stage.json') else {}; json.dump({**old, 'kind': 'plate', 'cw': cw, 'ch': ch, 'ox': ox, 'oy': oy, 'foc': old.get('foc', 2240.)}, open(LF + '/stage.json', 'w'), indent=1); print(len(I), 'frames, never seen', f'{(hole > 0).mean():.0%}')
elif mode == 'grid':
    p = cv2.imread(LF + '/room/plate.png'); s = 1740 / p.shape[1]; p = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    for x in range(0, 1740, 100): cv2.line(p, (x, 0), (x, p.shape[0]), (0, 255, 255) if x % 500 == 0 else (90, 160, 160), 1); cv2.putText(p, str(x), (x + 2, 12), 0, .4, (0, 255, 255), 1)
    for y in range(0, p.shape[0], 100): cv2.line(p, (0, y), (1740, y), (0, 255, 255) if y % 500 == 0 else (90, 160, 160), 1); cv2.putText(p, str(y), (2, y + 12), 0, .4, (0, 255, 255), 1)
    cv2.imwrite(sys.argv[2], p)
