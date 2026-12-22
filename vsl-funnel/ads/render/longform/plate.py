"""The empty office, sharp: every frame's background is locked to one reference and the median kept, on a canvas wider than any single frame.
    python3 plate.py grab W/N | merge    -> $LF/room/plate.png (CW x CH; canvas px = 4 * reference px + OFF), hole.png"""
import os, sys, subprocess as sp, warnings, numpy as np, cv2, pv
LF, SRC = os.environ['LF'], os.environ['SRC']; F = pv.F; CW, CH, OX, OY = 4640, 2640, 240, 200; K = [float(x) for x in open(LF + '/keys.txt').read().split()]; cv2.setNumThreads(1)
if sys.argv[1] == 'grab':
    w, n = map(int, sys.argv[2].split('/')); sift = cv2.SIFT_create(4000, contrastThreshold=.01); bf = cv2.BFMatcher()
    def feat(im, a): g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); return sift.detectAndCompute(g, np.uint8(cv2.dilate(np.uint8(a > .05), np.ones((13, 13), np.uint8)) == 0) * 255)
    R = next(pv.frames(28, 1)); kr, dr = feat(R[1], R[2]); I, A = [], []
    for t in K[1:][w::n]:
        f, im, m = next(pv.frames(t, 1)); k, d = feat(im, m); g = [p for p, q in bf.knnMatch(d, dr, k=2) if p.distance < .78 * q.distance]; M, inl = cv2.estimateAffinePartial2D(np.float32([k[z.queryIdx].pt for z in g]), np.float32([kr[z.trainIdx].pt for z in g]), ransacReprojThreshold=.8, maxIters=8000, confidence=.9999)
        if M is None or inl.sum() < 40: continue
        r = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{t:.4f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout
        if len(r) != 3840 * 2160 * 3: continue
        X = M.copy(); X[:, 2] = 4 * M[:, 2] + (OX, OY) + (M[:, :2] @ np.array((-1.5, -1.5)) + 1.5); I.append(cv2.warpAffine(np.frombuffer(r, np.uint8).reshape(2160, 3840, 3), X, (CW, CH), flags=cv2.INTER_CUBIC)); q = np.uint8(m > .03); q = cv2.dilate(q, np.ones((21, 21), np.uint8)); q = cv2.copyMakeBorder(q[2:-2, 2:-2], 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=1); Y = M.copy(); Y[:, 2] += (OX / 4, OY / 4); A.append(cv2.warpAffine(q, Y, (CW // 4, CH // 4), flags=cv2.INTER_NEAREST, borderValue=1))
    np.save(f'{LF}/room/gi{w}.npy', np.array(I)); np.save(f'{LF}/room/ga{w}.npy', np.array(A)); print(w, len(I))
else:
    warnings.simplefilter('ignore'); w, n = map(int, sys.argv[2].split('/')); I = [np.load(f'{LF}/room/gi{k}.npy', mmap_mode='r') for k in range(4)]; A = np.concatenate([np.load(f'{LF}/room/ga{k}.npy') for k in range(4)]); Y = list(range(0, CH, 80))[w::n]
    for y in Y:
        q = np.concatenate([i[:, y:y + 80] for i in I]).astype(np.float32); a = np.stack([cv2.resize(m[y // 4:y // 4 + 20], (CW, 80), interpolation=cv2.INTER_NEAREST) for m in A]) > 0; q[a] = np.nan; md = np.nanmedian(q, 0); d = np.abs(q - md).sum(-1); d[np.isnan(d)] = 1e9; k = np.argsort(d, 0)[:9]; v = np.take_along_axis(q, k[..., None], 0); v[np.take_along_axis(d, k, 0) > 40] = np.nan; b = np.nanmean(v, 0); b = np.where(np.isnan(b), md, b); np.savez(f'{LF}/room/row_{y:04d}.npz', p=np.nan_to_num(b).clip(0, 255).astype(np.uint8), h=np.isnan(md[..., 0]))
