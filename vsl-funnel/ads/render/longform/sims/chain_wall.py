"""A real wall, laid flat, from footage in which somebody sits in front of it: about twenty frames far apart are put on one another by the wall itself (homography, his outline left out), the middle value of every pixel is kept, and the perspective is taken out with two directions read from the picture.
    . env.sh one_email; python3 chain_wall.py            -> $LF/sims/chain_wall_one_email.npz (picture, what was never seen, pixels per unit), then chain_wall.py look OUT.jpg
Used by ../../lab/chain.py (Photo): the wall is the last and biggest stone of the row."""
import os, sys, subprocess as sp, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/..', HERE + '/../../lab']
import cv2, numpy as np
LF, SRC = os.environ['LF'], os.environ['SRC']; F = 24000 / 1001; warnings.simplefilter('ignore'); cv2.setNumThreads(1); OUT = LF + '/sims/chain_wall_one_email.npz'
REF = 440; FR = [264, 280, 296, 312, 328, 344, 356, 368, 380, 392, 404, 414, 424, 434, 440, 446, 452, 458]; FR2 = [2, 8, 14, 20, 26, 32, 38, 44, 50]      # the second list looks further to the right
FOC, S = 1200., 2                                                           # focal length at 1920 pixels
# the two directions of the wall as the reference frame sees them (x right, y down, z away): upright and level
un = lambda v: v / np.linalg.norm(v); U = un(np.array((-.0365, -.99, .136))); HX = np.array((1, -.036, -.156)); HX = un(HX - U * (HX @ U)); D = 2.2
PPM = 760; X0, X1, Z0, Z1 = -2.3, 1.75, -1.0, 1.5
def grab(f):
    r = sp.run(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{max(0, f / F - .004):.4f}', '-i', SRC, '-frames:v', '1', '-vf', 'scale=1920:1080:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=area,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE).stdout; return np.frombuffer(r, np.uint8).reshape(1080, 1920, 3)
def him(f, grow): import pv; m = next(pv.frames(f / F, 1))[2]; return cv2.dilate(np.uint8(cv2.resize(m, (1920, 1080), interpolation=cv2.INTER_LINEAR) > .03), np.ones((grow, grow), np.uint8))
def bake():
    sift = cv2.SIFT_create(6000, contrastThreshold=.006); bf = cv2.BFMatcher(); feat = lambda im, m: sift.detectAndCompute(cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)), np.uint8(m == 0) * 255); R = grab(REF); kr, dr = feat(R, him(REF, 25))
    A = np.stack([HX, U, np.array((0, 0, D))], 1); W, H = int((X1 - X0) * PPM), int((Z1 - Z0) * PPM); FL = np.array([[FOC, 0, 960], [0, FOC, 540], [0, 0, 1]]) @ A @ np.array([[1 / PPM, 0, X0], [0, -1 / PPM, Z1], [0, 0, 1]]); I, N = [], []      # flat pixel -> reference pixel
    for f in FR + FR2:
        im = grab(f); m = him(f, 31)
        if f == REF: G = np.eye(3); n = 0
        else:
            k, d = feat(im, m); g = [p for p, q in bf.knnMatch(d, dr, k=2) if p.distance < .72 * q.distance]; G, ok = cv2.findHomography(np.float32([k[z.queryIdx].pt for z in g]), np.float32([kr[z.trainIdx].pt for z in g]), cv2.RANSAC, 1.6, maxIters=6000, confidence=.9995); n = int(ok.sum())
        if G is None or (f != REF and n < 25): print(f, 'left out', n); continue
        X = np.linalg.inv(FL) @ G; q = cv2.warpPerspective(im, X, (W, H), flags=cv2.INTER_CUBIC); m = cv2.copyMakeBorder(m[3:-3, 3:-3], 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=1); a = cv2.warpPerspective(m, X, (W, H), flags=cv2.INTER_NEAREST, borderValue=1); I.append(q); N.append(a); print(f, n, flush=True)
    I, N = np.array(I), np.array(N); one = len(FR); med = []
    for j0, j1 in ((0, one), (one, len(I))):                                   # the main view, then the one that looks further right
        out = np.full((H, W, 3), np.nan, np.float32)
        for y in range(0, H, 100): q = I[j0:j1, y:y + 100].astype(np.float32); q[N[j0:j1, y:y + 100] > 0] = np.nan; q[:, (~np.isnan(q[..., 0])).sum(0) < 3] = np.nan; out[y:y + 100] = np.nanmedian(q, 0)
        med.append(out)
    P, Q = med; ok, o2 = ~np.isnan(P[..., 0]), ~np.isnan(Q[..., 0]); both = (ok & o2).astype(np.float32); df = np.nan_to_num(P - Q) * both[..., None]; sm = lambda v: cv2.resize(cv2.GaussianBlur(cv2.resize(v, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 16), (W, H)); g = sm(df) / (sm(both)[..., None] + 1e-4)      # brightness of the second taken over to the first, softly, so there is no seam
    out = np.where(ok[..., None], P, Q + g); never = np.uint8(~(ok | o2)) * 255; np.savez_compressed(OUT, im=np.nan_to_num(out).clip(0, 255).astype(np.uint8), never=never, ppm=PPM, box=(X0, X1, Z0, Z1)); print('wall', W, H, 'never seen', f'{(never > 0).mean():.0%}')
def dress():
    """the flat picture -> one clean object: upright lines upright, seams gone, what he hides filled from right next to it, a frame round it, the door open (alpha 0)"""
    d = np.load(OUT); im, never = d['im'].astype(np.float32), d['never'] > 0; H, W = never.shape; q = np.float32([(786, 50), (680, 1860), (2426, 220), (2406, 1840)]); t = np.float32([(728, 66), (728, 1876), (2416, 202), (2416, 1822)]); G = cv2.getPerspectiveTransform(q, t)
    im = cv2.warpPerspective(im, G, (W, H), flags=cv2.INTER_CUBIC); no = cv2.warpPerspective(np.uint8(never), G, (W, H), flags=cv2.INTER_NEAREST, borderValue=1) > 0; no = cv2.dilate(np.uint8(no), np.ones((7, 7), np.uint8)) > 0
    J0, J1, K0, K1 = LAY['jl'][0], LAY['jl'][1], LAY['jr'][0], LAY['jr'][1]
    def up(x0, x1, y0, y1, src):                                               # a frame goes on downward: rows from higher up, back and forth
        n = y1 - y0; h = src[1] - src[0]; r = np.abs((np.arange(n) + h) % (2 * h) - h); s_ = im[src[0]:src[1], x0:x1][np.clip(h - 1 - r, 0, h - 1)]; im[y0:y1, x0:x1] = s_; no[y0:y1, x0:x1] = False
    def side(x0, x1, y0, y1, sgn):                                             # a pane: mirrored from next door
        w_ = x1 - x0; im[y0:y1, x0:x1] = im[y0:y1, x1:x1 + w_][:, ::-1] if sgn > 0 else im[y0:y1, x0 - w_:x0][:, ::-1]; no[y0:y1, x0:x1] = False
    side(K1, LAY['pr'], LAY['ys'], H, 1); side(LAY['pl'], J0, LAY['ys'], H, -1); up(J0, J1, LAY['yj'], H, (LAY['yj'] - 280, LAY['yj'])); up(K0, K1, LAY['yk'], H, (LAY['yk'] - 400, LAY['yk']))
    # the top: every column goes on with its own colours
    for x in range(0, W, 2):
        c = np.nonzero(~no[:H // 2, x])[0]
        if len(c) and c[0] > 0: y = c[0] + 6; im[:y, x:x + 2] = im[y:y + 40, x:x + 2].mean((0, 1)); no[:y, x:x + 2] = False
    im[:260] = cv2.GaussianBlur(im[:260], (0, 0), 1.2) * .5 + im[:260] * .5
    up(LAY['pa'][0], LAY['pa'][1], 1640, H, (1300, 1620)); up(LAY['pb'][0], LAY['pb'][1], 1700, H, (1300, 1680))
    for y in range(LAY['yk'], LAY['ys']):                                      # behind his head: every row of the glass goes on from the right
        c = np.nonzero(~no[y, K1:K1 + 420])[0]
        if len(c) and c[0] > 0: n = c[0] + 10; im[y, K1:K1 + n] = im[y, K1 + n:K1 + n + 14].mean(0); no[y, K1:K1 + n] = False
    im[LAY['yk']:LAY['ys'], K1:K1 + 260] = cv2.GaussianBlur(im[LAY['yk']:LAY['ys'], K1:K1 + 260], (0, 0), 2.2)
    no[:, J1:K0] = False; f, wt = im * (~no)[..., None], np.float32(~no); fill = im.copy(); left = no.copy()                                       # what is still missing: spread from its neighbours, near ones first
    for sg in (3, 8, 20, 50, 120):
        k = max(1, sg // 3); z = lambda v: cv2.resize(v, (W // k, H // k), interpolation=cv2.INTER_AREA); a = cv2.resize(cv2.GaussianBlur(z(wt), (0, 0), sg / k), (W, H)); c = cv2.resize(cv2.GaussianBlur(z(f), (0, 0), sg / k), (W, H)) / (a[..., None] + 1e-6); q = left & (a > .06); fill[q] = c[q]; left &= ~q
    g = cv2.GaussianBlur(np.float32(no), (0, 0), 3)[..., None]; fill = np.where(no[..., None], cv2.GaussianBlur(fill, (0, 0), 4), fill); im = im * (1 - np.maximum(g, no[..., None])) + fill * np.maximum(g, no[..., None])
    dark = np.interp(np.arange(H), (1080, 1800), (1., .42)); cols = np.ones(W); cols[J0:K1] = 0; cols[LAY['pa'][0]:LAY['pa'][1]] = 0; cols[LAY['pb'][0]:LAY['pb'][1]] = 0; im *= (1 - (1 - dark[:, None]) * cv2.GaussianBlur(cols[None].astype(np.float32), (0, 0), 3))[..., None]       # the glass gets darker toward the floor: nothing in it asks to be looked at
    x0, x1, y0, y1 = LAY['box']; b = LAY['beam']; P = im[LAY['yk'] - 400:LAY['yk'], K0:K1]; bw = J1 - J0; post = np.concatenate([P, P[::-1]] * 4)[:y1 - y0]; beam = np.rot90(np.concatenate([P, P[::-1]] * 6)[:x1 - x0])       # frame: made from his own door frame
    beam = cv2.resize(beam, (x1 - x0, b), interpolation=cv2.INTER_AREA); post = cv2.resize(post, (b, y1 - y0), interpolation=cv2.INTER_AREA); o = im[y0:y1, x0:x1].copy(); o[:, -b:] = post * .97 if x1 > 2500 else o[:, -b:]; o[:, :b] = post * .9; o[:b] = beam * .86; hd = LAY['head']; o[hd - y0 - b:hd - y0, J1 - x0 - 4:K0 - x0 + 4] = cv2.resize(beam[:, :K0 - J1 + 8], (K0 - J1 + 8, b)) * .80
    al = np.full(o.shape[:2], 255, np.uint8); al[hd - y0:, J1 - x0:K0 - x0] = 0; tex = np.dstack([o.clip(0, 255).astype(np.uint8), al]); cv2.imwrite(OUT[:-4] + '.png', tex); h, w = al.shape; print('slab', w, h, 'door u', round((J1 - x0) / w, 4), round((K0 - x0) / w, 4), 'v', round(1 - (hd - y0) / h, 4))
LAY = dict(jl=(1078, 1222), jr=(1740, 1840), pr=2104, pl=976, ys=1290, yj=1285, yk=640, box=(100, 2456, 0, 1850), beam=76, head=330, pa=(672, 800), pb=(2380, 2452))      # in pixels of the flat picture: left and right frame of the door, how far he hides the panes, the slab, its frame, top of the door
def shoulder(f0, f1, fr, at_):
    """a place on his shirt, followed by the folds of the cloth (optical flow on lifted shadows, he and nothing else), forwards and backwards from frame fr -> $LF/sims/chain_shoulder.npz (f, x, y in source pixels)"""
    n = f1 - f0; r = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '2', '-ss', f'{max(0, f0 / F - .004):.4f}', '-i', SRC, '-frames:v', str(n), '-vf', 'scale=1920:1080:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE); G = [np.frombuffer(r.stdout.read(1920 * 1080), np.uint8).reshape(1080, 1920) for _ in range(n)]; lift = np.uint8(255 * (np.arange(256) / 255.) ** .45); eq = cv2.createCLAHE(4., (12, 12)); G = [eq.apply(cv2.GaussianBlur(cv2.LUT(g, lift), (0, 0), 1.4)) for g in G]; P = np.full((n, 2), np.nan); j0 = fr - f0; P[j0] = A0 = np.array(at_, float) / 2; T = {}
    for sgn in (1, -1):
        p = A0.copy(); j = j0
        while 0 <= j + sgn < n:
            g = np.stack(np.meshgrid(np.arange(-90, 91, 15), np.arange(10, 121, 11)), -1).reshape(-1, 2) + p; g = g[(g[:, 0] > 8) & (g[:, 0] < 1912) & (g[:, 1] < 1072)].astype(np.float32); m = him(f0 + j, 1) if j not in T else T[j]; T[j] = m; g = g[m[g[:, 1].astype(int), g[:, 0].astype(int)] > 0]
            if len(g) < 10: break
            q, ok, _ = cv2.calcOpticalFlowPyrLK(G[j], G[j + sgn], g, None, winSize=(41, 41), maxLevel=5); b, ok2, _ = cv2.calcOpticalFlowPyrLK(G[j + sgn], G[j], q, None, winSize=(41, 41), maxLevel=5); e = np.abs(b - g).max(1); k = (ok[:, 0] > 0) & (ok2[:, 0] > 0) & (e < 1.2); k = k if k.sum() >= 8 else (ok[:, 0] > 0) & (e < 5)
            if k.sum() < 5: print('lost at', f0 + j, int(k.sum())); break
            d = q[k] - g[k]; w = np.median(d, 0); d = d[np.abs(d - w).max(1) < 3]; p = p + d.mean(0); j += sgn; P[j] = p
    i = np.nonzero(np.isfinite(P[:, 0]))[0]; P = np.stack([np.interp(np.arange(n), i, P[i, k]) for k in (0, 1)], 1); g = np.exp(-.5 * (np.arange(-6, 7) / 2.2) ** 2); g /= g.sum(); P = np.stack([np.convolve(np.pad(P[:, k], 6, 'edge'), g, 'valid') for k in (0, 1)], 1); np.savez(LF + '/sims/chain_shoulder.npz', f=np.arange(f0, f1), p=P * 2); print('followed', len(i), 'of', n, np.round(P[::12] * 2).astype(int).tolist())
if __name__ == '__main__':
    if sys.argv[1:2] == ['shoulder']: shoulder(1684, 1844, 1766, (1330, 1590))                  # one_email: from "it is the energy" to the end
    elif sys.argv[1:2] == ['dress']: dress()
    elif sys.argv[1:2] == ['look']: d = np.load(OUT); im = d['im'].copy(); im[d['never'] > 0] = (60, 20, 90); cv2.imwrite(sys.argv[2], cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    else: bake()
