"""Him, cut out against the room that is known behind him (the camera hardly moves, so the empty room can be rebuilt: ../reels_motion/platebuild.py track + plate).
    cut(im, a, f) -> (F, alpha) at S x 4K. im = source picture (2160, 3840, 3) uint8, a = net matte at the same size, f = source frame (for the plate's position)
1 the plate is laid under the frame: tracked position, then a soft optical flow and a soft colour correction, both learnt only where he is not
2 net matte -> sure him, sure room, a band between (wide at the hair, narrow at arms and hands)
3 in the band: closed-form matting, held by what the plate says (how far is this pixel on the way from room colour to his colour)
4 the old light is taken out: F = (I - (1 - a) B) / a, leaning to his sure colours next door the thinner the edge is; at the hair never brighter than hair"""
import json, os, warnings
import cv2, numpy as np, scipy.sparse as sp
LF = os.environ['LF']; S = float(os.environ.get('CUTS', '.75')); _c = {}
def G(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def E(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * int(r) + 1,) * 2)
def norm(v, w, s): q = G(w, s); return G(v * (w[..., None] if v.ndim == 3 else w), s) / ((q[..., None] if v.ndim == 3 else q) + 1e-5), q
def shape(im4, a4, face, hands=None):
    """the video net (steady, knows hands) and a still-picture net on a close crop of head and shoulders (ISNet from npm @imgly/background-removal-node, 1024 px on 1300: true hair line, clean shoulders before black gym gear), joined below the chest and round raised hands"""
    if 'n' not in _c: import onnxruntime as o; so = o.SessionOptions(); so.intra_op_num_threads = int(os.environ.get('THR', 1)); so.inter_op_num_threads = 1; _c['n'] = o.InferenceSession(os.environ.get('ISNET', LF + '/tmp/net/models_medium.onnx'), so, providers=['CPUExecutionProvider'])
    l, r, t, b = face[:, 0].min(), face[:, 0].max(), face[:, 1].min(), face[:, 1].max(); fh = max(b - t, (r - l) * 1.1); n = int(np.clip(fh * 2.05, 1000, 1500)); x0 = int(np.clip((l + r) / 2 - n / 2, 0, 3840 - n)); y0 = int(np.clip(t - .46 * fh, 0, 2160 - n)); q = cv2.resize(im4[y0:y0 + n, x0:x0 + n], (1024, 1024), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32); m = _c['n'].run(['output'], {'input': ((q - 128) / 256).transpose(2, 0, 1)[None]})[0][0, 0].astype(np.float32); m = cv2.resize(m, (n, n), interpolation=cv2.INTER_CUBIC).clip(0, 1)
    y = np.arange(n, dtype=np.float32)[:, None] / n; x = np.arange(n, dtype=np.float32)[None] / n; w = np.clip((.90 - y) / .16, 0, 1) * np.ones((1, n), np.float32); w *= np.where(y > .45, np.clip(np.minimum(x, 1 - x) / .06, 0, 1), np.clip(np.minimum(x, 1 - x) / .02, 0, 1)); r_ = a4[y0:y0 + n, x0:x0 + n]
    if hands is not None:
        hm = np.zeros((n // 4, n // 4), np.uint8)
        for h in hands:
            h = h[np.isfinite(h[:, 0])]
            if len(h) > 4: cv2.fillConvexPoly(hm, cv2.convexHull(np.round((h - (x0, y0)) / 4).astype(np.int32)), 1)
        if hm.any(): d = G(cv2.dilate(hm, E(n // 4 * .16)).astype(np.float32), 9); d = cv2.resize(d, (n, n)); w *= 1 - d * (y > .42); r_ = r_ * (1 - w * 0)
    qs = cv2.GaussianBlur(q, (0, 0), 1.5); ks = np.float32((qs[..., 0] - qs[..., 2] > 6) & (qs.mean(2) > 42)); t_ = cv2.morphologyEx(np.uint8((cv2.resize(ks, (n // 4, n // 4)) > .5) & (cv2.resize(r_, (n // 4, n // 4)) > .9) & (cv2.resize(m, (n // 4, n // 4)) < .7)), cv2.MORPH_OPEN, E(4)); w *= 1 - cv2.resize(np.clip(G(cv2.dilate(t_, E(5)).astype(np.float32), 2) * 1.3, 0, 1), (n, n)) * (y > .45)      # skin the video net is sure of is his hand, whatever the other one says
    mx = m * w + r_ * (1 - w); mx = np.maximum(mx, r_ * np.clip((y - .70) / .08, 0, 1)); out = a4.copy(); out[y0:y0 + n, x0:x0 + n] = mx
    c = int(np.clip((l + r) / 2 - 1080, 0, 1680)); q = cv2.resize(im4[:, c:c + 2160], (1024, 1024), interpolation=cv2.INTER_AREA); old = _c.pop('g', None)
    if old is not None and old[1] == c // 40: g = old[0]              # arms move little: every second frame is enough for the gaps
    else: g = _c['n'].run(['output'], {'input': ((q[..., ::-1].astype(np.float32) - 128) / 256).transpose(2, 0, 1)[None]})[0][0, 0].astype(np.float32); _c['g'] = (g, c // 40)
    f = q.astype(np.float32); fb = cv2.GaussianBlur(f, (0, 0), 1.3); lum = f @ np.float32((.114, .587, .299)); sk = np.float32((fb[..., 2] - fb[..., 0] > 5) & (fb.mean(2) > 40))      # the gaps between arm and body: a third look, at the whole of him
    ng = np.zeros((1024, 1024), np.uint8)
    for h in (hands if hands is not None else ()):
        h = h[np.isfinite(h[:, 0])]
        if len(h) > 4: cv2.fillConvexPoly(ng, cv2.convexHull(np.round((h - (c, 0)) * 1024 / 2160).astype(np.int32)), 1); cv2.circle(ng, tuple(int(v) for v in (h[0] - (c, 0)) * 1024 / 2160), 46, 1, -1)      # with the bracelet
    q0 = np.uint8((g < .5) & (cv2.dilate(np.uint8(cv2.morphologyEx(sk, cv2.MORPH_OPEN, E(2))), E(1)) == 0) & (cv2.dilate(ng, E(26)) == 0)); q0[:int((y0 + .55 * n) / 2160 * 1024)] = 0; q0 = cv2.morphologyEx(q0, cv2.MORPH_OPEN, E(3)); k, lb, st, _ = cv2.connectedComponentsWithStats(q0, connectivity=4); lg = G(lum, 2); gap = np.zeros((1024, 1024), np.float32)      # a gap is taken whole or not at all
    for i in range(1, k):
        if st[i, 4] > 700: z = lb == i; gap[z & True] = 1. if (lg[z] > 30).mean() > .30 and lg[z].mean() < 112 else 0.
    gap = G(cv2.morphologyEx(gap, cv2.MORPH_CLOSE, E(9)) * np.float32(g < .75), 1.2)
    out[:, c:c + 2160] *= 1 - cv2.resize(gap, (2160, 2160), interpolation=cv2.INTER_LINEAR); return out
def plate(im, a, f):
    """the empty room under frame f, float32 at S x 4K, and how far it can be trusted (0..1)"""
    if 'p' not in _c: st = json.load(open(LF + '/stage.json')); _c.update(p=cv2.imread(LF + '/room/plate.png'), h=cv2.imread(LF + '/room/hole.png', 0), o=(st['ox'], st['oy']), M=np.load(LF + '/room/track.npz')['M'])
    h, w = im.shape[:2]; M = _c['M'][f]; X = M.copy(); X[:, 2] = 4 * M[:, 2] + _c['o'] + (M[:, :2] @ np.array((-1.5, -1.5)) + 1.5); X[:, :2] /= S
    B = cv2.warpAffine(_c['p'], X, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); H = cv2.warpAffine(_c['h'], X, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) / 255.
    q = 1 / (S * 4); sz = (960, 540); i, b = cv2.resize(im, sz, interpolation=cv2.INTER_AREA), cv2.resize(B, sz, interpolation=cv2.INTER_AREA); m = cv2.resize(a, sz, interpolation=cv2.INTER_AREA); hs = cv2.resize(np.float32(H), sz, interpolation=cv2.INTER_AREA); free = np.float32((cv2.dilate(m, E(5)) < .03) & (hs < .05))
    i2 = np.where(free[..., None] > 0, i, b).astype(np.uint8); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl = d.calc(cv2.cvtColor(i2, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None); fl = np.clip(fl, -12, 12); g = np.hypot(cv2.Sobel(np.float32(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)), 5, 1, 0), cv2.Sobel(np.float32(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)), 5, 0, 1)); wt = free * np.clip(g / 60, .02, 1); f1, q1 = norm(fl, wt, 16); f2, _ = norm(fl, wt, 60); k = np.clip(q1 * 6, 0, 1)[..., None]; fl = f1 * k + f2 * (1 - k)
    big = cv2.resize(fl, (w, h), interpolation=cv2.INTER_LINEAR) / q; y, x = np.mgrid[0:h, 0:w].astype(np.float32); B = cv2.remap(B, x + big[..., 0], y + big[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    b = cv2.resize(B, sz, interpolation=cv2.INTER_AREA); r = np.clip(i.astype(np.float32) - b, -40, 40); r1, q1 = norm(r, free, 10); r2, _ = norm(r, free, 60); k = np.clip(q1 * 8, 0, 1)[..., None]; r = r1 * k + r2 * (1 - k); B += cv2.resize(r, (w, h), interpolation=cv2.INTER_LINEAR)
    e = np.abs(i - cv2.resize(B, sz, interpolation=cv2.INTER_AREA)).mean(2); e1, q1 = norm(e, free, 8); e2, _ = norm(e, free, 40); e = np.where(q1 > .05, e1, e2); T = np.clip((26 - e) / 16, 0, 1) * np.clip(1 - G(hs, 3) * 2, 0, 1); return np.clip(B, 0, 255), cv2.resize(np.float32(T), (w, h), interpolation=cv2.INTER_LINEAR)
def cut(im4, a4, f, face=None, hands=None, dbg=None):
    h, w = round(2160 * S), round(3840 * S); im = cv2.resize(im4, (w, h), interpolation=cv2.INTER_AREA); a = cv2.resize(a4, (w, h), interpolation=cv2.INTER_AREA); u = S / .75
    ys, xs = np.nonzero(a[::4, ::4] > .02); x0, x1, y0 = max(0, xs.min() * 4 - 40), min(w, xs.max() * 4 + 44), max(0, ys.min() * 4 - 60); Bf, Tf = plate(im, a, f); sl = (slice(y0, h), slice(x0, x1)); I, a, B, Tr = im[sl].astype(np.float32), a[sl], Bf[sl], Tf[sl]; H, W = a.shape
    hr = np.zeros((H, W), np.float32)
    if face is not None:                                    # hair zone: from above the head down to the lower end of the ears, not the face
        P = face * S - (x0, y0); l, r, t, b = P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(); fw, fh = r - l, b - t; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); hr = np.clip((t + .62 * fh - Y) / (.12 * fh), 0, 1) * np.clip((X - l + .5 * fw) / (.1 * fw), 0, 1) * np.clip((r + .5 * fw - X) / (.1 * fw), 0, 1)
    ib = cv2.GaussianBlur(I, (0, 0), 1.6); sk = (ib[..., 2] - ib[..., 0] > 9) & (ib.mean(2) > 62); hm = np.zeros((H, W), np.uint8)      # moving hands: the video net sees them half transparent. Skin that is not what the empty room shows there is solid
    for h_ in (hands if hands is not None else ()):
        h_ = h_[np.isfinite(h_[:, 0])] * S - (x0, y0)
        if len(h_) > 4: cv2.fillConvexPoly(hm, cv2.convexHull(np.round(h_).astype(np.int32)), 1)
    df = np.abs(ib - B).mean(2); so = np.uint8((hr <= 0) & ((sk & (((df > 20) & (Tr > .35)) | ((hm > 0) & (df > 9))) & (a > .02)) | ((ib.mean(2) > 96) & (ib[..., 2] - ib[..., 0] > 0) & (a > .22)) | (sk & (a > .35)))); so = cv2.morphologyEx(cv2.morphologyEx(so, cv2.MORPH_OPEN, E(4 * u)), cv2.MORPH_CLOSE, E(9 * u)); n, lb, st, _ = cv2.connectedComponentsWithStats(so); hit = np.unique(lb[(a > .9) & (so > 0)]); so = np.float32(np.isin(lb, hit[hit > 0])); a = np.maximum(a, G(cv2.erode(so, E(2 * u)), 1.5 * u))
    er = lambda m, r: cv2.erode(cv2.copyMakeBorder(np.uint8(m), 0, r, 0, 0, cv2.BORDER_REPLICATE), E(r))[:H] > 0
    if face is not None:                                    # the black thing that stands behind his neck in that room: half believed by the net, so it goes
        nz = np.clip((Y - t - .50 * fh) / (.06 * fh), 0, 1) * np.clip((t + 1.0 * fh - Y) / (.05 * fh), 0, 1) * np.clip((l + .06 * fw - X) / 8, 0, 1) * np.clip((X - l + .42 * fw) / 20, 0, 1) * np.clip((62 - G(I, 1.5).mean(2)) / 14, 0, 1); a = a * (1 - nz) + np.clip((a - .88) / .10, 0, 1) * nz
    fg = np.where(hr > .5, er(a > .95, int(8 * u)), er(a > .95, int(4 * u))); bg = np.where(hr > .5, er(a < .04, int(11 * u)), er(a < .04, int(4 * u)))
    lum = np.float32((.114, .587, .299)); FC = None                                                # his colour next door: near first, then farther
    sure = np.float32(fg); acc = np.zeros((H, W, 3), np.float32); left = np.ones((H, W), np.float32)
    s4 = cv2.resize(sure, (W // 2, H // 2), interpolation=cv2.INTER_AREA); i4 = cv2.resize(I, (W // 2, H // 2), interpolation=cv2.INTER_AREA); acc = np.zeros_like(i4); left = np.ones_like(s4)
    for s in (3, 6, 12, 25, 60): v, q = norm(i4, s4, s * u); k = np.clip(q * 30, 0, 1) * left; acc += v * k[..., None]; left -= k
    FC = cv2.resize(acc + left[..., None] * 30, (W, H), interpolation=cv2.INTER_LINEAR)
    D = FC - B; n2 = (D * D).sum(2) + 1; e = I - B; t = np.clip((e * D).sum(2) / n2, 0, 1); off = np.sqrt(np.maximum((e * e).sum(2) - t * t * n2, 0)); cf = np.clip((np.sqrt(n2) - 45) / 70, 0, 1) * np.clip(1.5 - off / 30, 0, 1) * Tr
    gb = cv2.cvtColor(B.astype(np.uint8), cv2.COLOR_BGR2GRAY); gb = cv2.dilate(np.abs(cv2.Laplacian(gb, cv2.CV_32F, ksize=3)), np.ones((3, 3), np.uint8)); cf *= np.clip(1.5 - gb / 60, .1, 1); cf *= np.where(hr > .5, 1., .5); cf = cv2.medianBlur(cf.astype(np.float32), 3); ins = (hr > .5) & fg & (cf > .45) & (t < .55) & (cv2.dilate(np.uint8(a < .3), E(34 * u)) > 0); ins = cv2.dilate(cv2.morphologyEx(np.uint8(ins), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), E(3)) > 0; fg = fg & ~ins      # the bright room between two strands
    un = ~(fg | bg)
    from pymatting.laplacian.cf_laplacian import cf_laplacian as _q  # noqa
    near = np.clip(1 - (np.sqrt(n2) - 25) / 60, 0, 1) * hr      # black hair before a black room: nobody can tell from colours, the net can
    al = solve(I / 255., fg, bg, np.where(cf > .05, t, a), .014 * cf + .004 + .03 * near * (cf <= .05), un)
    al = np.clip((al - .07) / .86, 0, 1); al[fg] = 1; al[bg] = 0
    n, lb, st, _ = cv2.connectedComponentsWithStats(np.uint8(al > .3), connectivity=8)               # crumbs that hang on nothing go
    if n > 2: big = st[1:, 4] > 6000 * u * u; keep = np.concatenate([[False], big]); ok = G(cv2.dilate(np.uint8(keep[lb]), E(3)).astype(np.float32), 1.2); al *= np.clip(ok * 1.3, 0, 1)
    op = cv2.dilate(cv2.morphologyEx(cv2.copyMakeBorder(al, 0, 12, 0, 0, cv2.BORDER_REPLICATE), cv2.MORPH_OPEN, E(7 * u))[:H], E(1)); al = np.where(hr > 0, al, np.minimum(al, G(op, .8)))      # arms, hands, shoulders have no hairs: what sticks out thinner than a finger is old room
    A = al[..., None]; F = (I - (1 - A) * B) / np.maximum(A, .08); lo, hi = np.minimum(I, FC) - 12, np.maximum(I, FC) + 12; F = np.clip(F, lo, hi); k = np.clip((A - .10) / .55, 0, 1); k = k * (.35 + .65 * Tr[..., None]) + (1 - Tr[..., None]) * .65 * np.clip((A - .6) / .35, 0, 1); k = k * np.where(hr[..., None] > 0, 1, .35); F = np.where(A > .985, I, F * k + FC * (1 - k)); F = np.where(A > .02, np.minimum(F, I / np.maximum(A, .05) + 5), FC)      # he cannot have been brighter than the picture allows
    L, LF_ = F @ lum, np.maximum(FC @ lum, 14); z = np.clip(G(np.float32(un), 2) * 1.5, 0, 1) * hr; dark = np.clip((95 - LF_) / 40, 0, 1); lim = LF_ * 1.35 + 14; g = np.where(L > lim, lim / np.maximum(L, 1), 1.); F *= (1 + (g - 1) * z * dark * np.clip(1.6 - al * 1.0, 0, 1))[..., None]
    if dbg is not None: dbg.update(B=B, T=Tr, t=t, cf=cf, un=un, FC=FC, I=I, a=a, hr=hr)
    return np.clip(F, 0, 255), al.astype(np.float32), (x0, y0)
def specks(F, a, top):
    """single bright points on the black cloth (old daylight through a hole between sleeve and body, lint) go to the cloth next door"""
    q = cv2.resize(F, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); l = q.max(2); o = cv2.morphologyEx(l, cv2.MORPH_OPEN, E(9)); b = np.uint8((l - o > 30) & (cv2.dilate(o, E(12)) < 62)); n, lb, st, _ = cv2.connectedComponentsWithStats(b); b = np.float32(np.isin(lb, [i for i in range(1, n) if st[i, 4] < 60 and max(st[i, 2], st[i, 3]) < 14])); w = cv2.dilate(b, E(3)); w = cv2.resize(G(w, 1), F.shape[1::-1]); w[:max(0, int(top))] = 0; w = w[..., None]; c = cv2.resize(cv2.morphologyEx(q, cv2.MORPH_OPEN, E(9)), F.shape[1::-1]); return F * (1 - w) + c * w
def files(f): d = os.environ.get('CUTDIR', LF + '/cut'); return f'{d}/{f:05d}.jpg', f'{d}/{f:05d}.png'
def read(f):
    p, q = files(f); F, a = cv2.imread(p), cv2.imread(q, -1); x0, y0 = np.load(p[:-4] + '.npy'); return F, a.astype(np.float32) / 255, (float(x0), float(y0))
def run(fr, W=0, n=1):
    """cut the listed source frames (every worker takes its own stretch, the video net warms up 12 frames before it) and keep them small on disk: colour as JPEG 97, edge as PNG"""
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../longform'); os.environ.setdefault('RVMQ', 'r50'); import matte
    os.makedirs(os.path.dirname(files(0)[0]), exist_ok=True); P = np.load(LF + '/face.npz')['p']; HN = np.concatenate([np.load(LF + f'/hands_{i}.npz')['p'] for i in range(4)]); fr = sorted(set(fr)); fr = fr[len(fr) * W // n:len(fr) * (W + 1) // n]; i = 0
    while i < len(fr):
        j = i
        while j + 1 < len(fr) and fr[j + 1] == fr[j] + 1: j += 1
        _c.pop('g', None); want = [f for f in fr[i:j + 1] if not os.path.exists(files(f)[1])]; i = j + 1
        if not want: continue
        a0 = max(0, want[0] - 12); p = matte.reader(a0, want[-1] - a0 + 1); M = matte.Matte()
        for f in range(a0, want[-1] + 1):
            b = p.stdout.read(3840 * 2160 * 3)
            if len(b) < 3840 * 2160 * 3: break
            im = np.frombuffer(b, np.uint8).reshape(2160, 3840, 3); a = M(im)
            if f < want[0]: continue
            # a hand the tracker lost for a moment is taken from the frames around
            face = P[f] if np.isfinite(P[f]).all() else P[max(0, f - 3):f + 4][np.isfinite(P[max(0, f - 3):f + 4]).all((1, 2))][0]; face = face[OVAL]; hs = HN[f] if np.isfinite(HN[f][:, 0, 0]).all() else HN[max(0, f - 3):f + 4].reshape(-1, 21, 2); F, al, o = cut(im, shape(im, a, face, hs), f, face, HN[f]); F = specks(F.astype(np.float32), al, face[:, 1].max() * S - o[1] + 40); u, v = files(f); cv2.imwrite(u, F.astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); np.save(u[:-4] + '.npy', np.int32(o)); cv2.imwrite(v[:-4] + '.t.png', (al * 255 + .5).astype(np.uint8)); os.replace(v[:-4] + '.t.png', v)
        p.stdout.close(); p.terminate()
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
def solve(I, fg, bg, d, lam, un, eps=1e-5):
    """closed-form matting (Levin) on the band only, pulled to d with weight lam"""
    from pymatting import cf_laplacian; from scipy.sparse.linalg import cg
    H, W = un.shape; near = cv2.dilate(np.uint8(un), np.ones((5, 5), np.uint8)) > 0; out = np.where(fg, 1., np.where(bg, 0., d)); n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(np.uint8(un), np.ones((9, 9), np.uint8)), connectivity=8)
    known = ~un; L = cf_laplacian(I.astype(np.float64), eps, 1, known.ravel().reshape(H, W)); u = np.nonzero(un.ravel())[0]; k = np.nonzero((near & ~un).ravel())[0]; Lr = L[u]; A = Lr[:, u] + sp.diags(lam.ravel()[u].astype(np.float64)); b = lam.ravel()[u] * d.ravel()[u] - Lr[:, k] @ out.ravel()[k]; dg = A.diagonal(); P = sp.diags(1 / np.maximum(dg, 1e-8)); x, _ = cg(A, b, x0=out.ravel()[u].astype(np.float64), M=P, rtol=1e-5, maxiter=180); o = out.ravel().copy(); o[u] = x; return np.clip(o.reshape(H, W), 0, 1).astype(np.float32)
if __name__ == '__main__':                                 # python3 studio_cut.py W/N 355-400 611-620 ...
    import sys; W, n = map(int, sys.argv[1].split('/')); run([f for r in sys.argv[2:] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)], W, n)
