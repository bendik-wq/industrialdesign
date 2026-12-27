"""python3 contract3d_ink.py FRAMES OUTDIR: the shine on the fresh signature is too strong at 4K (broad strokes look hollow and ribbed). The ink is laid on again where it already stands, through the exact page map; not under the pen, so the wet end at the nib keeps its shine. No render: hero4k/finale -> OUTDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import contract3d as C, cv2, numpy as np
cv2.setNumThreads(1); lin = lambda y: np.where(y <= .04045, y / 12.92, ((y + .055) / 1.055) ** 2.4); enc = lambda y: np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055)
D = cv2.imread(C.T + '/sigd.png', -1).astype(np.float32) / 65535; TM = cv2.imread(C.T + '/sigt.png', -1).astype(np.float32) / 65535 * 3; out = sys.argv[2]; os.makedirs(out, exist_ok=True); W, H = 2160, 3840; G = np.array([[1 / 30, 0, C.SGO[0] + .5 / 30], [0, 1 / 30, C.SGO[1] + .5 / 30], [0, 0, 1]]); MM = np.array([[.001, 0, -.105], [0, -.001, .1485], [0, 0, 1]]); HALF = np.array([[1, 0, -.5], [0, 1, -.5], [0, 0, 1.]])
def pen(f):
    """where the pen itself stands, its true thickness, during the shutter"""
    m = np.zeros((960, 540), np.uint8)
    for t in np.linspace(f - .25, f + .25, 7):
        o = C.state('finale', float(t)); g = o['pen']
        if not g: continue
        le, tu = np.radians(g['lean']), np.radians(g['turn']); ax = np.array([np.cos(tu) * np.sin(le), np.sin(tu) * np.sin(le), np.cos(le)]); M = C.camera(o, 540, 960); u = np.cross(ax, (0, 0, 1.)); u /= np.linalg.norm(u); v = np.cross(ax, u)
        for z0, z1, r0, r1 in ((.0005, .0205, .0004, .0044), (.0205, .047, .0049, .0066), (.047, .145, .0066, .0072)):
            X = np.array([np.array(g['p']) + ax * z + (u * np.cos(a) + v * np.sin(a)) * r for z, r in ((z0, r0), (z1, r1)) for a in np.arange(12) * np.pi / 6]); q = M @ np.c_[X, np.ones(len(X))].T; cv2.fillConvexPoly(m, cv2.convexHull(np.round(np.clip((q[:2] / q[2]).T, -9000, 9000)).astype(np.int32)), 1)
    return m.astype(np.float32)
C.path()
for f in C.frames(sys.argv[1]):
    a = cv2.imread(f'{C.LF}/hero4k/finale/{f:05d}.jpg'); o = C.state('finale', float(f)) if C.PATH is not None else (C.path(), C.state('finale', float(f)))[1]; P, _ = C.page_to_frame('finale', f, W, H); m = np.clip(D * 1.3, 0, 1) * np.clip((o['sign'] - TM) * 120, 0, 1)
    m = sum(cv2.warpPerspective(m.astype(np.float32), HALF @ C.page_to_frame('finale', f + d, W, H)[0] @ MM @ G, (W, H), flags=cv2.INTER_LINEAR) for d in (-.2, -.1, 0, .1, .2)) / 5  # half a shutter, as the camera runs
    m = cv2.GaussianBlur(m, (0, 0), 2.2); c = cv2.resize(cv2.GaussianBlur(pen(f), (0, 0), 2.2), (W, H)); k = .90 * (1 - float(C.smooth(851, 858, f))); m *= (1 - np.clip(c * 1.5, 0, 1)) * k
    ys, xs = np.nonzero(m > .004)
    if len(ys): y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = m[y0:y1, x0:x1, None]; p = lin(a[y0:y1, x0:x1].astype(np.float32) / 255); p = p * (1 - q) + np.minimum(p, .0075) * q; r = np.random.default_rng(f); a[y0:y1, x0:x1] = np.clip(enc(p) * 255 + r.random(p.shape) - .5 + .5, 0, 255).astype(np.uint8)
    cv2.imwrite(f'{out}/{f:05d}.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); print(f, len(ys), flush=True)
