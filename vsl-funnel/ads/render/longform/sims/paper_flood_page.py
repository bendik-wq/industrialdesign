"""The real page in his hand becomes a drawn one.  python3 paper_flood_page.py [SHEET.jpg]   -> $LF/sims/pf_page.npz
For every frame in which he holds up a page: which pixels are paper (by its colour, so his fingers stay in front of it), its outline (his hand and the edge of the picture do not count as paper edge), and how the page
itself moves (its texture is followed), so that new writing sticks to it. Nothing that is written on it can be read afterwards."""
import cv2, numpy as np, os, subprocess as sp, sys
LF, SRC = os.environ['LF'], os.environ['SRC']; F = 24000 / 1001; PASS = ((337, 383, 366), (404, 431, 420), (431, 459, 444)); F0, F1 = 330, 462; w, h = 1920, 1080      # (first, last + 1, the picture in which the writing is laid out), source frames
EXTRA = {430: [(600, 222), (900, 285), (1185, 357), (1260, 435), (1317, 525), (1330, 645), (1317, 780), (1293, 862), (1245, 810), (1132, 705), (1132, 660), (1110, 578), (1080, 552), (1028, 543), (855, 435), (690, 322), (600, 252)], 431: [(1192, 600), (1238, 627), (1282, 682), (1317, 780), (1330, 837), (1314, 860), (1278, 810), (1230, 735), (1197, 660)]}      # two pictures in which the page turns and its shaded side takes the colour of the room
def frames(a, n):
    p = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a / F - .004:.4f}', '-threads', '2', '-i', SRC, '-frames:v', str(n), '-vf', f'scale={w}:{h}:flags=area,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
    for i in range(n): yield a + i, np.frombuffer(p.stdout.read(w * h * 3), np.uint8).reshape(h, w, 3).copy()
    p.wait()
def paper(im, f=0):
    """cool white in the light, clearly blue in the shade: nothing else in that room is"""
    b = cv2.GaussianBlur(im, (0, 0), 1.6).astype(np.float32); B, G, R = b[..., 0], b[..., 1], b[..., 2]; L = .114 * B + .587 * G + .299 * R; m = np.uint8((B - R > 24) & (L > 64) | (L > 186) & (B - R > 9)); m[:, :300] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); sk = cv2.morphologyEx(np.uint8((R - B > 14) & (L > 60)), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); m[sk > 0] = 0
    if f in EXTRA: k = np.zeros_like(m); cv2.fillPoly(k, [np.int32(EXTRA[f])], 1); m |= k * (sk == 0)
    n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8)) if f in EXTRA else m, connectivity=4)
    if n < 2 or st[1:, 4].max() < 6000: return None, sk
    m = np.uint8(lb == 1 + int(np.argmax(st[1:, 4]))) * m; cs, _ = cv2.findContours(1 - m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    for c in cs:                                                             # holes in the page are writing, not hand
        if cv2.contourArea(c) < 5000: k = np.zeros_like(m); cv2.drawContours(k, [c], -1, 1, -1); m[(k > 0) & (sk == 0)] = 1
    return m, sk * np.uint8(L > 84)
if __name__ == '__main__':
    fc = np.load(LF + '/face.npz'); print({k: fc[k].shape for k in fc.files}); M_, C, FL, Cp, G = {}, [], [], [0], {}
    for f, im in frames(F0, F1 - F0):
        G[f] = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m, sk = paper(im, f)
        if m is None or not any(a <= f < b for a, b, _ in PASS): M_[f] = np.zeros((540, 960), np.uint8); Cp.append(Cp[-1]); continue
        M_[f] = cv2.resize(m * 255, (960, 540), interpolation=cv2.INTER_AREA); q = cv2.GaussianBlur(M_[f], (0, 0), 1.2); cs, _ = cv2.findContours(np.uint8(q > 110), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)[:, 0].astype(float)
        n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.resize(sk, (960, 540), interpolation=cv2.INTER_NEAREST), connectivity=8); hx = np.load(LF + '/head.npz')['h'][f] / 4; keep = np.zeros(n, bool)      # skin that is not his face is his hand
        for i in range(1, n):
            cx = st[i, 0] + st[i, 2] / 2; keep[i] = st[i, 4] > 500 and not (st[i, 0] < hx[0] and cx < hx[3])
        hand = cv2.dilate(np.uint8(keep[lb]), np.ones((11, 11), np.uint8)); s = np.stack([np.convolve(np.pad(c[:, i], 4, 'wrap'), np.ones(9) / 9, 'valid') for i in (0, 1)], 1); p = np.clip(c.astype(int), 0, (959, 539)); fl = (hand[p[:, 1], p[:, 0]] == 0) & (c[:, 0] > 3) & (c[:, 0] < 956) & (c[:, 1] > 3) & (c[:, 1] < 536); C.append(s * 4); FL.append(fl); Cp.append(Cp[-1] + len(s))
    H = {}; lk = dict(winSize=(31, 31), maxLevel=4, criteria=(3, 40, .01))
    for a, b, r in PASS:                                                     # the page followed from the picture in which it lies best, outwards both ways
        H[r] = np.eye(3)
        for step in (1, -1):
            f = r
            while a <= f + step < b:
                g = f + step; mk = cv2.erode(cv2.resize(M_[f], (w, h)), np.ones((9, 9), np.uint8)); p = cv2.goodFeaturesToTrack(G[f], 400, .004, 8, mask=mk); A_ = np.eye(3); n = 0
                if p is not None and len(p) >= 8:
                    q, s1, _ = cv2.calcOpticalFlowPyrLK(G[f], G[g], p, None, **lk); o, s2, _ = cv2.calcOpticalFlowPyrLK(G[g], G[f], q, None, **lk); ok = (s1[:, 0] > 0) & (s2[:, 0] > 0) & (np.abs(o - p).max((1, 2)) < 1.5)
                    if ok.sum() >= 8:
                        X, inl = cv2.findHomography(p[ok], q[ok], cv2.RANSAC, 3.); n = int(inl.sum()) if inl is not None else 0
                        if n < 25: X2, i2 = cv2.estimateAffine2D(p[ok], q[ok], method=cv2.RANSAC, ransacReprojThreshold=4.); X = np.vstack([X2, [0, 0, 1]]) if X2 is not None else None; n = int(i2.sum()) if i2 is not None else 0
                        A_ = X if X is not None and n >= 6 else A_
                if n < 6: break
                H[g] = A_ @ H[f]; f = g
        print('pass', a, b, 'followed', sorted(k for k in H if a <= k < b)[0], sorted(k for k in H if a <= k < b)[-1])
    S2 = np.diag([2., 2., 1.]); fr = np.arange(F0, F1); HH = np.array([S2 @ H[f] @ np.linalg.inv(S2) if f in H else np.zeros((3, 3)) for f in fr]); os.makedirs(LF + '/sims', exist_ok=True); np.savez_compressed(LF + '/sims/pf_page.npz', f=fr, m=np.array([M_[f] for f in fr]), C=np.concatenate(C).astype(np.float32), FL=np.concatenate(FL), Cp=np.array(Cp), H=HH, PASS=np.array(PASS))
    if len(sys.argv) > 1:
        I = []; R = {r: (a, b) for a, b, r in PASS}
        for f, im in frames(F0, F1 - F0):
            if f % 5 or f not in H: continue
            r = next(r for a, b, r in PASS if a <= f < b); v = cv2.resize(im, (960, 540)); x, y = np.nonzero(M_[r].T > 128); g = np.float32([(a_, b_) for a_ in np.linspace(x.min(), x.max(), 9)[1:-1] for b_ in np.linspace(y.min(), y.max(), 7)[1:-1]]) * 2; q = cv2.perspectiveTransform(g[None], H[f])[0] / 2; [cv2.circle(v, (int(a_), int(b_)), 5, (0, 0, 255), -1) for a_, b_ in q if abs(a_) < 5e3 and abs(b_) < 5e3]; cv2.putText(v, str(f), (8, 24), 0, .8, (0, 220, 255), 2); v[M_[f] > 128] = (v[M_[f] > 128] * .5).astype(np.uint8); I.append(cv2.resize(v, (480, 270)))
        I += [I[0] * 0] * (-len(I) % 6); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[i:i + 6]) for i in range(0, len(I), 6)]))
