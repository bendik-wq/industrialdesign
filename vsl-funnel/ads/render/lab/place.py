"""place: the real place as something you can draw with. From a solved handheld clip (reels_motion/solve.py, world.py) it makes, per scene and in WORLD units:
the long real edges as clean 3D pen strokes (the garage, the shopfront, the street draws itself) and one steady surface (ink stands behind real things, feet stand on real ground).
    python3 lab/place.py build [SCENE]            -> $LF/place/   (about a minute a scene; the slow part, the depth pictures, is kept, so a second run is quick)
    python3 lab/place.py show T,T OUT.jpg         the strokes on the real pictures, numbered, for pick=
    python3 lab/place.py warm T0 T1               bake the fine depth pictures hold() needs between two reel seconds (1 s a frame, once)
IN A SHOT (kind live only; P works on the scene that is on screen at c.T)
    import place; P = place.get()
    P.trace(c, p)                                 the place draws itself, p 0..1. start = world point or source pixel (3840x2160) the ink spreads from, order = 'near' | 'up' | 'down' | 'left' | 'right' | 'long' | fn(stroke) -> number,
                                                  pick = indices, or fn(stroke) -> bool, e = 0..1 takes it away again in the same order, col, w
    P.strokes(T)                                  the strokes you can see at T: dicts i, a, b (world ends), L (length), dir ('up' | 'level' | 'slope'), score, px (its ends in source pixels). P.find(T, poly=, dir=, long=, n=) -> indices for pick
    with P.hold(c, dist): ...                     ink drawn inside stands dist units from the lens (number or fn(T)); every real thing nearer than that hides it, with a soft clean edge
    P.depth(T, size=None)                         real distance from the lens in units (along the view), as a source picture 540x960 or, with size=(w, h), as the canvas sees it
    P.surface(T, (x, y))                          the real surface under a source pixel, as a world.Plane: .o the point, .n its normal, .at(u, v, off), .R
    P.ground(T, (x, y)=None)                      the level ground as a world.Plane, .o under that source pixel (default: in front of the lens)
Everything is fixed in the world and every stroke keeps its own seed, so it does not flicker; what a stroke loses behind a nearer real thing is decided once in the build and glides between key pictures."""
import contextlib, glob, json, math, os, sys
import cv2, numpy as np
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform', HERE + '/../reels_motion', HERE) if p not in sys.path]
LF = os.environ.get('LF', '.'); S = LF + '/solve'; OUT = LF + '/place'; w, h = 960, 540; FAR = 400.; VER = 2
NET = os.environ.get('DEPTH', os.environ.get('LFX', '.') + '/../models/depth_anything_v2_vits.onnx')
# ================================================================ cameras: world point -> 960x540 pixel, always the smoothed camera the ink is drawn with
def scenes(W):
    """[(scene, take, folder of the solve or None, first frame, last + 1)]"""
    p = S + '/sub.json'
    if os.path.exists(p): return [(r, s['r'], s['dir'], s['a'], s['b']) for r, s in enumerate(json.load(open(p))['sub'])]
    return [(int(r), int(r), f'{S}/sfm/{int(r)}/best', int(np.nonzero(W.runs == r)[0][0]), int(np.nonzero(W.runs == r)[0][-1]) + 1) for r in np.unique(W.runs)]      # a solve from before there were several scenes in a take
def proj(cam, P):
    """world points -> pixels of the 960 picture, distance"""
    Q, q, K = cam; d = np.asarray(P, float).reshape(-1, 3) @ Q.T + q; y = np.maximum(d[:, 1], .05); u = np.stack([d[:, 0] / y, -d[:, 2] / y], 1); return u * (1 + K[3] * np.minimum(1.2, (u ** 2).sum(1, keepdims=True))) * K[0] + K[1:3], d[:, 1]
def rays(cam, p):
    """pixels -> directions in front of the lens (x, 1, z)"""
    u = (np.asarray(p, float).reshape(-1, 2) - cam[2][1:3]) / cam[2][0]; v = u.copy()
    for _ in range(4): v = u / (1 + cam[2][3] * (v ** 2).sum(1, keepdims=True))
    return np.stack([v[:, 0], np.ones(len(v)), -v[:, 1]], 1)
def lift(cam, p, z): Q, q, _ = cam; return (rays(cam, p) * np.asarray(z, float).reshape(-1, 1) - q) @ Q                           # pixels + distance -> world
# ================================================================ depth: the network sees the shape, the solved points give it its size
_N = {}
def net(im):
    """relative inverse depth of a picture, 518x518"""
    if 's' not in _N: import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1; _N['s'] = ort.InferenceSession(NET, o, providers=['CPUExecutionProvider']); _N['i'] = _N['s'].get_inputs()[0].name
    x = cv2.resize(im, (518, 518), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; x = ((x - np.float32((.485, .456, .406))) / np.float32((.229, .224, .225))).transpose(2, 0, 1)[None]; return _N['s'].run(None, {_N['i']: np.ascontiguousarray(x)})[0][0]
def netf(f, im=None):
    """the same for a frame of clean.mp4, kept on disk"""
    p = f'{OUT}/net/{f:05d}.npz'
    if os.path.exists(p):
        try: d = np.load(p); return d['a'].astype(np.float32) * float(d['k'])
        except Exception: pass
    if im is None: import pv; im = next(pv.frames(f / pv.F, 1))[1]
    a = net(im); k = float(a.max()) / 65535 + 1e-12; os.makedirs(OUT + '/net', exist_ok=True); t = p + f'.{os.getpid()}.npz'; np.savez_compressed(t, a=(a / k).clip(0, 65535).astype(np.uint16), k=k); os.replace(t, p); return a
@njit(cache=True, fastmath=True)
def _local(L, C, pu, pl, pc, pr, st, sx, sl, sc):                          # smooth correction of log distance from what is known at the points: near in the picture AND alike in depth and in brightness
    H, W = L.shape; o = np.zeros((-(-H // st), -(-W // st)), np.float32)
    for a in range(o.shape[0]):
        for b in range(o.shape[1]):
            y = min(H - 1, a * st); x = min(W - 1, b * st); l = L[y, x]; c = C[y, x]; s = .12; t = 0.
            for k in range(len(pl)):
                e = ((pu[k, 0] - x) ** 2 + (pu[k, 1] - y) ** 2) / (2 * sx * sx)
                if e > 9: continue
                e += (pl[k] - l) ** 2 / (2 * sl * sl) + (pc[k] - c) ** 2 / (2 * sc * sc)
                if e < 9: g = math.exp(-e); s += g; t += g * pr[k]
            o[a, b] = t / s
    return o
LV = np.linspace(math.log(1.5), math.log(FAR), 72)
def curve(t, z, wt, n=30, lam=1.6):
    """the network's inverse depth t (0 .. about 1) against known distances: the best falling curve through them, blind to points on mirrored glass and in thin branches. A solve with little parallax squashes
    distance, so a straight line is not enough. Where nothing is known it goes on like true perspective"""
    T = (np.arange(n) + .5) / n * 1.05; b = np.clip((t / 1.05 * n).astype(int), 0, n - 1); C = np.zeros((n, len(LV)))
    for i in range(n):
        k = b == i
        if k.any(): C[i] = (np.minimum(np.abs(np.log(z[k])[:, None] - LV[None]), .45) * wt[k][:, None]).sum(0)
    d = LV[None] - LV[:, None]; A = C[0].copy(); B = []                     # d[i, j]: from level i to level j
    for i in range(1, n): e = -math.log((T[i] + .012) / (T[i - 1] + .012)); q = A[:, None] + lam * np.abs(d - e) + np.where(d > 1e-9, 1e6, 0); j = q.argmin(0); B.append(j); A = q[j, np.arange(len(LV))] + C[i]
    j = int(A.argmin()); o = [j]
    for q in B[::-1]: j = int(q[j]); o.append(j)
    l = LV[np.array(o[::-1])]; l = np.convolve(np.pad(l, 1, 'edge'), (.25, .5, .25), 'valid'); return T, l
def scaled(a, im, u, z, big=.035):
    """network picture + picture + known points (pixels, distance) -> distance picture 960x540, median error at the points that are not mirrors"""
    d = cv2.resize(a, (w, h), interpolation=cv2.INTER_LINEAR); C = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.).astype(np.float32) / 255; p = np.clip(u.astype(int), 0, (w - 1, h - 1)); k = (z > 1.2) & (z < FAR); p, z = p[k], z[k]
    if len(z) < 25: return None, 9.
    v = d[p[:, 1], p[:, 0]].astype(float); top = float(np.percentile(d, 99)) + 1e-9; lo = float(np.percentile(v, 98)) if len(v) else top; t = v / lo; sky = .012; cell = p[:, 0] // 40 + 100 * (p[:, 1] // 40); wt = 1 / np.bincount(cell)[cell]; k = t > sky
    if k.sum() < 15: return None, 9.
    T, l = curve(t[k], z[k], wt[k]); td = d / lo; L = np.interp(td, T, l).astype(np.float32); L = np.where(td > T[-1], l[-1] - np.log(np.maximum(td, 1e-6) / T[-1]), L).astype(np.float32); L[td < sky] = math.log(FAR)
    q = L[p[:, 1], p[:, 0]].astype(float); e = np.log(z) - q; ok = (e < .33) & (e > -2.6); m = np.abs(e) < .33; err = float(np.median(np.abs(np.expm1(e[m])))) if m.sum() > 8 else 9.
    D2 = np.hypot(p[:, None, 0] - p[None, :, 0], p[:, None, 1] - p[None, :, 1]); ag = ((D2 < 60) & (np.abs(np.log(z)[:, None] - np.log(z)[None]) < .22)).sum(1) > 3; ok &= m | ag          # a lone point that disagrees with the picture is a mistake of the solve
    if ok.sum() < 12: return None, 9.
    G = cv2.resize(_local(L, C, p[ok].astype(float), q[ok], C[p[ok, 1], p[ok, 0]].astype(float), e[ok], 6, 70., .18, .16), (w, h), interpolation=cv2.INTER_LINEAR); L = L + G; e2 = np.log(z[m]) - L[p[m, 1], p[m, 0]]; return np.exp(np.clip(L, 0, math.log(FAR))).astype(np.float32), float(np.median(np.abs(np.expm1(e2)))) if m.sum() > 8 else err
# ================================================================ one surface: a grid that is fine round the camera's way and grows with distance, so a garage and a street both fit
def axis(lo, hi, a, b, v, m):
    """cell edges: step v from lo - m to hi + m, then every step a little longer, out to a .. b"""
    c = np.arange(lo - m, hi + m + v, v); k = 1 + v / m; o, i = [c[-1]], [c[0]]; s = v
    while o[-1] < b: s *= k; o.append(o[-1] + s)
    s = v
    while i[-1] > a: s *= k; i.append(i[-1] - s)
    return np.r_[np.array(i[1:][::-1]), c, np.array(o[1:])].astype(np.float32)
@njit(cache=True, fastmath=True)
def _fuse(V, G, X, Y, Z, Q, q, K, D, E):
    H, W = D.shape; nx, ny, nz = V.shape
    for a in range(nx):
        for b in range(ny):
            for c in range(nz):
                y = Q[1, 0] * X[a] + Q[1, 1] * Y[b] + Q[1, 2] * Z[c] + q[1]
                if y < .4: continue
                x = (Q[0, 0] * X[a] + Q[0, 1] * Y[b] + Q[0, 2] * Z[c] + q[0]) / y; z = -(Q[2, 0] * X[a] + Q[2, 1] * Y[b] + Q[2, 2] * Z[c] + q[2]) / y; r = x * x + z * z
                if r > 1.2: continue
                u = int((x * (1 + K[3] * r)) * K[0] + K[1]); v = int((z * (1 + K[3] * r)) * K[0] + K[2])
                if u < 0 or v < 0 or u >= W or v >= H or E[v, u] <= 0: continue
                d = D[v, u]; s = max(X[min(a + 1, nx - 1)] - X[max(a - 1, 0)], Y[min(b + 1, ny - 1)] - Y[max(b - 1, 0)]) * .5; m = max(3 * s, .035 * d); e = d - y
                if e < -m: continue
                g = E[v, u] / (d * d + 4); t = min(1., e / m); n = G[a, b, c] + g; V[a, b, c] = (V[a, b, c] * G[a, b, c] + t * g) / n; G[a, b, c] = n
@njit(cache=True, fastmath=True)
def _raster(P, F, Q, q, K, W, H):
    """mesh -> inverse distance picture, number of the face"""
    Z = np.zeros((H, W), np.float32); I = np.full((H, W), -1, np.int32); n = len(P); X = np.empty((n, 3), np.float32)
    for i in range(n):
        a, b, c = P[i]; y = Q[1, 0] * a + Q[1, 1] * b + Q[1, 2] * c + q[1]
        if y < .3: X[i, 2] = -1; continue
        x = (Q[0, 0] * a + Q[0, 1] * b + Q[0, 2] * c + q[0]) / y; z = -(Q[2, 0] * a + Q[2, 1] * b + Q[2, 2] * c + q[2]) / y; r = min(1.2, x * x + z * z); X[i, 0] = x * (1 + K[3] * r) * K[0] + K[1] - .5; X[i, 1] = z * (1 + K[3] * r) * K[0] + K[2] - .5; X[i, 2] = 1 / y
    for k in range(len(F)):
        a, b, c = X[F[k, 0]], X[F[k, 1]], X[F[k, 2]]
        if a[2] < 0 or b[2] < 0 or c[2] < 0: continue
        x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]); y0, y1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        if x1 < 0 or y1 < 0 or x0 > W - 1 or y0 > H - 1: continue
        ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(ar) < 1e-9: continue
        for y in range(max(0, int(math.ceil(y0))), min(H - 1, int(y1)) + 1):
            for x in range(max(0, int(math.ceil(x0))), min(W - 1, int(x1)) + 1):
                g = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / ar; e = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / ar; f = 1 - g - e
                if f < -1e-4 or g < -1e-4 or e < -1e-4: continue
                z = f * a[2] + g * b[2] + e * c[2]
                if z > Z[y, x]: Z[y, x] = z; I[y, x] = k
    return Z, I
def raster(M, cam, s=2):
    """inverse distance picture of the surface, 960/s wide (0 = nothing there)"""
    Q, q, K = cam; k = np.array((K[0] / s, K[1] / s, K[2] / s, K[3])); return _raster(M[0], M[1], Q, q, k, w // s, h // s)
def surface(KF):
    """key pictures (camera, distance picture, where it may be trusted) -> vertices, faces in world units"""
    from skimage.measure import marching_cubes; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    C = np.array([-Q.T @ q for (Q, q, _), _, _ in KF]); lo, hi = C.min(0), C.max(0); near = float(np.median([np.percentile(D[E > 0], 12) for _, D, E in KF])); m = np.clip(near, 5., 14.); v = m / 34
    far = float(np.clip(np.percentile(np.concatenate([D[::9, ::9][E[::9, ::9] > 0] for _, D, E in KF]), 97), 40, 260)); X, Y = axis(lo[0], hi[0], lo[0] - far, hi[0] + far, v, m), axis(lo[1], hi[1], lo[1] - far, hi[1] + far, v, m); Z = axis(lo[2], hi[2], lo[2] - 24, hi[2] + min(far, 90), v, m)
    V, G = np.ones((len(X), len(Y), len(Z)), np.float32), np.zeros((len(X), len(Y), len(Z)), np.float32)
    for (Q, q, K), D, E in KF: _fuse(V, G, X, Y, Z, Q, q, np.asarray(K, float), D, E)
    P, F, _, _ = marching_cubes(V, 0., mask=G > 0); P = np.stack([np.interp(P[:, i], np.arange(len(A)), A) for i, A in enumerate((X, Y, Z))], 1).astype(np.float32); F = F.astype(np.int32)
    n, lab = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(P), len(P))), False); k = np.bincount(lab[F[:, 0]], minlength=n) > 400; F = F[k[lab[F[:, 0]]]]; u, i = np.unique(F, return_inverse=True); return P[u], i.reshape(-1, 3).astype(np.int32), V.shape
# ================================================================ lines: every long real edge as one 3D stroke
@njit(cache=True, fastmath=True)
def _evid(X, st, Q, q, K, gx, gy, mk, Zi, val, seen, bz, rt):
    """for every point of every candidate line in one picture: is it in view (seen 1), hidden by something nearer (2) or not to be judged (0), and how strong is an edge that runs along the line there (val), how busy the picture is beside it (bz: leaves, bricks), and its distance against the surface there (rt > 1: behind it, a mirror image in glass)"""
    H, W = gx.shape; zh, zw = Zi.shape; s = W / zw; m6 = np.zeros(6)
    for l in range(len(st) - 1):
        a, b = st[l], st[l + 1]; px = py = 0.
        for i in range(a, b):
            y = Q[1, 0] * X[i, 0] + Q[1, 1] * X[i, 1] + Q[1, 2] * X[i, 2] + q[1]
            if y < .6: continue
            x = (Q[0, 0] * X[i, 0] + Q[0, 1] * X[i, 1] + Q[0, 2] * X[i, 2] + q[0]) / y; z = -(Q[2, 0] * X[i, 0] + Q[2, 1] * X[i, 1] + Q[2, 2] * X[i, 2] + q[2]) / y; r = x * x + z * z
            if r > 1.2: continue
            u = x * (1 + K[3] * r) * K[0] + K[1] - .5; v = z * (1 + K[3] * r) * K[0] + K[2] - .5
            j = i + 1 if i + 1 < b else i - 1; y2 = Q[1, 0] * X[j, 0] + Q[1, 1] * X[j, 1] + Q[1, 2] * X[j, 2] + q[1]
            if y2 < .3 or u < 3 or v < 3 or u > W - 4 or v > H - 4 or not mk[int(v), int(u)]: continue
            dx = (Q[0, 0] * X[j, 0] + Q[0, 1] * X[j, 1] + Q[0, 2] * X[j, 2] + q[0]) / y2 - x; dz = -(Q[2, 0] * X[j, 0] + Q[2, 1] * X[j, 1] + Q[2, 2] * X[j, 2] + q[2]) / y2 - z; n = math.sqrt(dx * dx + dz * dz) + 1e-12; nx, ny = -dz / n, dx / n; best = 0.
            for k in range(-3, 4):
                e = k * .5; uu = u + nx * e; vv = v + ny * e; iu = int(uu); iv = int(vv); fu = uu - iu; fv = vv - iv
                g = (gx[iv, iu] * (1 - fu) + gx[iv, iu + 1] * fu) * (1 - fv) + (gx[iv + 1, iu] * (1 - fu) + gx[iv + 1, iu + 1] * fu) * fv; t = (gy[iv, iu] * (1 - fu) + gy[iv, iu + 1] * fu) * (1 - fv) + (gy[iv + 1, iu] * (1 - fu) + gy[iv + 1, iu + 1] * fu) * fv
                c = abs(g * nx + t * ny); m = math.sqrt(g * g + t * t) + 1e-9
                if c > .9 * m and c > best: best = c
            for k in range(6):
                e = (-10., -7., -4.5, 4.5, 7., 10.)[k]; iu = min(W - 1, max(0, int(u + nx * e + .5))); iv = min(H - 1, max(0, int(v + ny * e + .5))); c = math.sqrt(gx[iv, iu] ** 2 + gy[iv, iu] ** 2); t = k
                while t > 0 and m6[t - 1] > c: m6[t] = m6[t - 1]; t -= 1
                m6[t] = c
            bz[i] = min(255., (m6[2] + m6[3]) * 2)
            a0 = int(u / s); b0 = int(v / s); near = 1e9
            for dv in range(-1, 2):
                for du in range(-1, 2): near = min(near, Zi[min(zh - 1, max(0, b0 + dv)), min(zw - 1, max(0, a0 + du))])
            val[i] = min(255., best * 4); rt[i] = min(255., near * y * 50) if near < 1e8 else 0.; seen[i] = 2 if near * y > 1.14 and best < 5 else 1
def _solve(ob, X0, wp, it=4):
    """ob = rows (n, d, weight, ...): planes through the lens and the seen segment. The line that lies in all of them, held softly along the line of sight where parallax says nothing. X0 = its two ends as first guessed, wp = 3x3 for each"""
    n, d, g = ob[:, :3], ob[:, 3], ob[:, 4]; X = X0.copy(); k = np.ones(len(ob))
    for _ in range(it):
        o = []
        for i in (0, 1): A = (n * (g * k)[:, None]).T @ n + wp[i]; o.append(np.linalg.solve(A, n.T @ (g * k * d) + wp[i] @ X0[i]))
        X = np.array(o); e = np.abs(n @ X.T - d[:, None]).max(1) * np.sqrt(g); k = 1 / (1 + (e / 1.2) ** 2)
    return X, e
class _L:
    __slots__ = ('X', 'X0', 'wp', 'ob', 'ks', 'last', 'dirty')
def _ext(cam, X, p):
    """where along the 3D line X[0]..X[1] (0..1, may lie outside) the lines of sight through the pixels p pass it"""
    Q, q, _ = cam; C = -Q.T @ q; r = rays(cam, p) @ Q; d = X[1] - X[0]; o = []
    for v in r: n = np.cross(v, np.cross(d, v)); o.append(float((C - X[0]) @ n / (d @ n + 1e-12)))
    return o
def _track(PIC, pic, Zs):
    """follow every segment from picture to picture by where its 3D line must appear"""
    lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD); L = []
    for k, (f, cam) in enumerate(PIC):
        im, mk = pic(k); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); s = lsd.detect(g)[0]; s = np.zeros((0, 4)) if s is None else s.reshape(-1, 4).astype(float) + .5; ln = np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1]); s = s[ln > 20]; t = np.linspace(.03, .97, 7)[None, :, None]; m = s[:, None, :2] * (1 - t) + s[:, None, 2:] * t; i = np.clip(m.astype(int), 0, (w - 1, h - 1)); s = s[mk[i[..., 1], i[..., 0]].all(1)]
        if not len(s): continue
        Q, q, K = cam; f0 = K[0]; C = -Q.T @ q; ra, rb = rays(cam, s[:, :2]), rays(cam, s[:, 2:]); A, B = ra[:, [0, 2]] * f0, rb[:, [0, 2]] * f0; sl = np.hypot(*(B - A).T); n = np.cross(ra, rb) @ Q; n /= np.linalg.norm(n, axis=1)[:, None]; own = np.full(len(s), -1); act = [i for i, l in enumerate(L) if k - l.last < 40]
        if act:
            X = np.array([L[i].X for i in act]); e = X @ Q.T + q; y = e[..., 1]; ok = y.max(1) > .8                               # cut what lies behind the lens
            for a, b in ((0, 1), (1, 0)): c = y[:, a] < .6; t = np.where(c, (.6 - y[:, a]) / (y[:, b] - y[:, a] + 1e-9), 0)[:, None]; e[:, a] = e[:, a] + (e[:, b] - e[:, a]) * t
            P = e[..., [0, 2]] / np.maximum(e[..., 1:2], .3) * f0; d = P[:, 1] - P[:, 0]; pl = np.hypot(*d.T) + 1e-6; d = d / pl[:, None]; nx = np.c_[-d[:, 1], d[:, 0]]
            pa, pb = (np.abs(((Z[:, None] - P[None, :, 0]) * nx[None]).sum(2)) for Z in (A, B)); ta, tb = (((Z[:, None] - P[None, :, 0]) * d[None]).sum(2) for Z in (A, B)); gap = np.maximum(np.minimum(ta, tb) - pl, -np.maximum(ta, tb)); ang = np.abs(((B - A)[:, None] * nx[None]).sum(2)) / sl[:, None]
            new = np.array([len(L[i].ks) < 4 for i in act]); co = np.maximum(pa, pb); co = np.where(ok[None] & (co < np.where(new, 4.2, 2.6)[None]) & (ang < .06) & (gap < np.maximum(26, .22 * pl)[None]), co + np.maximum(0, gap) * .02 + 3 * (pl[None] < 14), 1e9); j = co.argmin(1); hit = co[np.arange(len(s)), j] < 1e8; own[hit] = np.array(act)[j[hit]]
        for i in np.nonzero(own >= 0)[0]:
            l = L[own[i]]; z = max(.6, float((Q @ l.X.mean(0) + q)[1])); l.ob.append((*n[i], n[i] @ C, (f0 / z) ** 2 * min(1.5, sl[i] / 60), k, *s[i])); l.dirty = True; l.last = k
            if not l.ks or l.ks[-1] != k: l.ks.append(k)
        for i in np.nonzero(own < 0)[0]:
            if sl[i] < 26: continue
            t = np.linspace(.06, .94, 11)[:, None]; m = s[i, :2] * (1 - t) + s[i, 2:] * t; v = s[i, 2:] - s[i, :2]; v = np.array((-v[1], v[0])) / np.hypot(*v); zz = []
            for o in (-4., 4.): u = np.clip(((m + v * o) / 2).astype(int), 0, (w // 2 - 1, h // 2 - 1)); zz.append(Zs[k][u[:, 1], u[:, 0]])
            zz = np.array(zz); zz = zz[np.median(zz, 1).argmax()]; c = zz > 0
            if c.sum() < 6: continue
            c = np.polyfit(t[c, 0], zz[c], 1) if np.ptp(zz[c]) < .25 * np.median(zz[c]) else (0., np.median(zz[c])); y = 1 / np.clip((c[1], c[0] + c[1]), 1 / FAR, 2.); l = _L(); l.X0 = l.X = lift(cam, s[i].reshape(2, 2), y); r = (l.X0 - C); r /= np.linalg.norm(r, axis=1)[:, None]; v = l.X0[1] - l.X0[0]; v /= np.linalg.norm(v) + 1e-9
            l.wp = np.array([np.outer(a, a) / (.07 * b) ** 2 + np.outer(v, v) * 4. + np.eye(3) * 1e-6 for a, b in zip(r, y)]); l.ob = [(*n[i], n[i] @ C, (f0 / y.mean()) ** 2 * min(1.5, sl[i] / 60), k, *s[i])]; l.ks = [k]; l.last = k; l.dirty = False; L.append(l)
        for l in L:
            if l.dirty and (len(l.ks) < 12 or len(l.ks) % 5 == 0): l.X, _ = _solve(np.array(l.ob[-60:]), l.X0, l.wp, 2); l.dirty = False
    return L
def _merge(L, PIC):
    """two lines that fall on each other in every picture are one line"""
    n = len(L); X = np.array([l.X for l in L]); ok = np.zeros((n, n)); al = np.zeros((n, n)); lk = [set(l.ks) for l in L]
    for k in np.unique(np.linspace(0, len(PIC) - 1, 28).astype(int)):
        Q, q, K = PIC[k][1]; e = X @ Q.T + q; vis = np.array([any(abs(k - j) < 14 for j in (l.ks[0], l.ks[-1])) or l.ks[0] <= k <= l.ks[-1] for l in L]) & (e[..., 1].min(1) > .7); i = np.nonzero(vis)[0]
        if len(i) < 2: continue
        P = e[i][..., [0, 2]] / e[i][..., 1:2] * K[0]; d = P[:, 1] - P[:, 0]; l_ = np.hypot(*d.T) + 1e-6; d /= l_[:, None]; nx = np.c_[-d[:, 1], d[:, 0]]; D = np.max([np.abs(((P[None, :, j] - P[:, None, 0]) * nx[:, None]).sum(2)) for j in (0, 1)], 0); t = [((P[None, :, j] - P[:, None, 0]) * d[:, None]).sum(2) for j in (0, 1)]; gap = np.maximum(np.minimum(*t) - l_[:, None], -np.maximum(*t)); a = np.abs(d @ nx.T)
        same = (D < 3.2) & (a < .045) & (gap < np.maximum(40, .3 * l_[:, None])); far = l_[:, None] < l_[None]; ix = np.ix_(i, i); w_ = ~far; ok[ix] += w_; al[ix] += w_ & same             # judged from the longer of the two
    ok, al = ok + ok.T, al + al.T; J = (ok >= 1) & (al > .75 * ok); np.fill_diagonal(J, False); from_ = np.argsort([-len(l.ks) for l in L]); own = np.full(n, -1); G = []
    for i in from_:
        if own[i] >= 0: continue
        own[i] = len(G); G.append([i])
        for j in np.nonzero(J[i])[0]:
            if own[j] < 0: own[j] = own[i]; G[-1].append(j)
    o = []
    for g in G:
        l = L[g[0]]
        if len(g) > 1:
            l.ob = sum((L[j].ob for j in g), []); l.ks = sorted(set(sum((L[j].ks for j in g), [])))
        o.append(l)
    return o
def _align(L, up):
    """the three directions the place is built along (upright, and two level ones that most long edges run toward), judged by vanishing direction, so a badly known distance does no harm. Lines that follow one are set
    exactly parallel to it, which also settles how far away they are. kind: 0 upright, 1 along the building, 2 anything else"""
    O = [np.array(l.ob) for l in L]; wt = np.array([np.sum(np.hypot(o[:, 8] - o[:, 6], o[:, 9] - o[:, 7])) for o in O]) ** .7; sl = np.array([np.median(np.hypot(o[:, 8] - o[:, 6], o[:, 9] - o[:, 7])) for o in O]); lim = np.radians(1.1 + 55 / np.maximum(sl, 22)); dev = lambda d: np.array([np.median(np.abs(o[:, :3] @ d)) for o in O])
    D = [up]; E = [dev(up)]; free = E[0] > lim
    for _ in range(2):
        A = np.radians(np.arange(0, 180, 1.5)); T = np.array([dev(np.array((math.cos(a), math.sin(a), 0.))) for a in A]); v = ((T < lim) * wt * free).sum(1)
        for d in D[1:]: v[np.abs((np.degrees(A) - math.degrees(math.atan2(d[1], d[0])) + 90) % 180 - 90) < 20] = 0
        if v.max() <= 0: break
        a = A[int(v.argmax())]; F = [(((dev(np.array((math.cos(x), math.sin(x), 0.))) < lim * .6) * wt * free).sum(), x) for x in a + np.radians(np.linspace(-1.5, 1.5, 9))]; a = max(F)[1]; d = np.array((math.cos(a), math.sin(a), 0.)); D.append(d); E.append(dev(d)); free &= E[-1] > lim
    E = np.array(E); k = E.argmin(0); K = np.where(E.min(0) < lim, np.minimum(k, 1), 2)
    for i, l in enumerate(L):
        if K[i] == 2: continue
        o = O[i]; d = D[k[i]]; m = l.X.mean(0); n, c, g = o[:, :3], o[:, 3], o[:, 4]; h = np.linalg.norm(l.X[1] - l.X[0]) / 2; W = l.wp.mean(0); r = np.ones(len(o))
        for _ in range(5): X = np.linalg.solve((n * (g * r)[:, None]).T @ n + W, n.T @ (g * r * c) + W @ m); e = np.abs(np.stack([n @ (X - d * h) - c, n @ (X + d * h) - c])).max(0) * np.sqrt(g); r = 1 / (1 + (e / 1.2) ** 2)
        s_ = 1 if (l.X[1] - l.X[0]) @ d > 0 else -1
        if np.median(e) < 1.1: l.X = np.array([X - d * h * s_, X + d * h * s_])
    return K, D
def _runs(on): on = np.r_[False, on, False].astype(int); d = np.diff(on); return list(zip(np.nonzero(d > 0)[0], np.nonzero(d < 0)[0]))
def _strokes(L, K_, PIC, pic, Zs):
    """lines without ends -> the strokes an illustrator would choose. Each line is walked along in every picture: where an edge is really there the stroke runs, small holes are closed, places nobody could see are bridged"""
    f0 = PIC[0][1][2][0]; TX, st, info = [], [0], []
    for l in L:
        o = np.array(l.ob); t = np.concatenate([_ext(PIC[int(q[5])][1], l.X, q[6:10].reshape(2, 2)) for q in o]); lo, hi = np.percentile(t, 2), np.percentile(t, 98); n = np.linalg.norm(l.X[1] - l.X[0]); z = float(np.median([(PIC[int(k)][1][0] @ l.X.mean(0) + PIC[int(k)][1][1])[1] for k in l.ks])); z = max(z, .8); e = min(.35 * (hi - lo), 60 * z / f0 / n); lo, hi = lo - e, hi + e; m = int(np.clip((hi - lo) * n / (3 * z / f0), 8, 420)); T = np.linspace(lo, hi, m)
        TX.append(l.X[0] + (l.X[1] - l.X[0]) * T[:, None]); st.append(st[-1] + m); info.append((n * (hi - lo) / (m - 1), z))
    X, st = np.concatenate(TX), np.array(st); V, N = np.zeros((len(PIC), len(X)), np.uint8), np.zeros((len(PIC), len(X)), np.uint8); B, Rt = V.copy(), V.copy(); val, bz, rt, seen = np.zeros(len(X)), np.zeros(len(X)), np.zeros(len(X)), np.zeros(len(X), np.int64)
    for k, (f, (Q, q, K)) in enumerate(PIC):
        im, mk = pic(k); g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), .8).astype(np.float32); gx, gy = (cv2.Scharr(g, cv2.CV_32F, a, 1 - a) / 32 for a in (1, 0)); val[:] = 0; seen[:] = 0; bz[:] = 0; rt[:] = 0; _evid(X, st, Q, q, np.asarray(K, float), gx, gy, mk, Zs[k], val, seen, bz, rt); V[k], N[k], B[k], Rt[k] = val, seen, bz, rt
    V = V / 4.; o = []
    for j, l in enumerate(L):
        a, b = st[j], st[j + 1]; ds, z = info[j]; v, s = V[:, a:b], N[:, a:b] == 1; ok = s & (v > 0); th = max(1.5, .4 * float(np.median(v[ok]))) if ok.any() else 9.; c = s.sum(0); hit = (s & (v > th)).sum(0) / np.maximum(c, 1); hit = np.convolve(np.pad(hit, 2, 'edge'), np.ones(5) / 5, 'valid'); unk = c < max(2, .04 * c.max()); on = (hit > .42) & ~unk; R = _runs(on)
        if not R: continue
        px = z / f0 / ds; G = [list(R[0])]                                    # samples per pixel of the 960 picture
        for x, y in R[1:]:
            gap = x - G[-1][1]; blind = unk[G[-1][1]:x].mean(); have = y - G[-1][0] - gap; lim = max(14 * px, .16 * have) if blind < .6 else max(60 * px, .5 * have)
            if gap <= lim: G[-1][1] = y
            else: G.append([x, y])
        for x, y in G:
            if (y - x) / px < 24: continue
            sup = float(hit[x:y].mean()); pk = s[:, x:y].mean(1); lp = np.array([(y - x) * p for p in pk]) / px; con = float(np.median(v[:, x:y][s[:, x:y] & (v[:, x:y] > th)]))
            if (pk > .3).sum() < max(4, min(7, .05 * len(PIC))): continue
            sq = s[:, x:y]; r = Rt[:, a + x:a + y][sq & (Rt[:, a + x:a + y] > 0)] / 50.
            if len(r) > 9 and np.median(r) > 1.22: continue                  # it lies behind the surface: a street mirrored in a shop window
            o.append(dict(kind=int(K_[j]), busy=float(np.median(B[:, a + x:a + y][sq & (v[:, x:y] > th)]) / 4 / con), X=X[[a + x, a + y - 1]], sup=sup, con=con, px=float(np.percentile(lp[pk > .2], 85)), n=int((pk > .3).sum()), ks=(int(np.nonzero(pk > .05)[0][0]), int(np.nonzero(pk > .05)[0][-1])), z=z))
    return o
def _views(o, PIC, n=30):
    """ends of all strokes in a number of pictures: positions, length, which are in the picture at all"""
    X = np.array([s['X'] for s in o]); R = []
    for k in np.unique(np.linspace(0, len(PIC) - 1, n).astype(int)):
        Q, q, K = PIC[k][1]; e = X @ Q.T + q; y = e[..., 1]; bad = y.max(1) < .8
        for a, b in ((0, 1), (1, 0)): c = y[:, a] < .6; t = np.where(c, (.6 - y[:, a]) / (y[:, b] - y[:, a] + 1e-9), 0)[:, None]; e[:, a] = e[:, a] + (e[:, b] - e[:, a]) * t
        P = e[..., [0, 2]] / np.maximum(e[..., 1:2], .3) * (K[0], -K[0]) + K[1:3]; t = np.linspace(0, 1, 9)[None, :, None]; m = P[:, None, 0] * (1 - t) + P[:, None, 1] * t; ins = ((m > -4) & (m < (w + 4, h + 4))).all(2).mean(1); R.append((k, P, np.hypot(*(P[:, 1] - P[:, 0]).T) + 1e-6, np.where(bad, 0, ins)))
    return R
def _choose(o, PIC, most=42, other=9):
    """long, sure edges that follow the building first; a weaker line that runs close beside a stronger one gives way; loose lines have to be long and are few"""
    kind = np.array([s['kind'] for s in o]); con = np.array([s['con'] for s in o]); px = np.array([s['px'] for s in o]); i = np.argsort(con); c = np.cumsum(px[i]); c7 = con[i][np.searchsorted(c, .7 * c[-1])]
    sc = np.minimum(px, 420) ** 1.25 * np.array([s['sup'] ** 1.5 * min(1, s['n'] / 10) ** .5 * np.clip((.8 - s['busy']) / .45, .02, 1) for s in o]) * np.clip((con / c7 - .22) / .55, .06, 1) * np.array((1.2, 1.15, .4))[kind]
    crumb = (46, 46, 105); VW = _views(o, PIC); keep = []; cnt = np.zeros((2, len(VW))); oc = np.zeros((len(VW), h // 4, w // 4), np.uint8)
    for j in np.argsort(-sc):                                               # a stroke has to bring something to an empty part of the picture: that keeps bonnets, bricks and shelves from turning into a hairball
        see = [i for i, (_, P, l, ins) in enumerate(VW) if ins[j] > .25]
        cr = crumb[kind[j]]
        if not see or o[j]['px'] < cr: continue
        g, full = [], 0
        for i in see:
            _, P, l, ins = VW[i]; m = max(3, int(l[j] / 7)); e = min(.25, 13 / l[j]); t = np.linspace(e, 1 - e, m)[:, None]; q = P[j, 0] * (1 - t) + P[j, 1] * t; c = (q / 4).astype(int); k = (c[:, 0] >= 0) & (c[:, 1] >= 0) & (c[:, 0] < w // 4) & (c[:, 1] < h // 4); full += cnt[0, i] >= most or (kind[j] == 2 and cnt[1, i] >= other)
            if k.any(): g.append(1 - oc[i][c[k, 1], c[k, 0]].mean())
        if not g or np.median(g) < .66 or np.median(g) * o[j]['px'] < cr * .8 or full > .5 * len(see): continue
        keep.append(j)
        for i in see: cnt[0, i] += 1; cnt[1, i] += kind[j] == 2; P = VW[i][1][j] / 4; cv2.line(oc[i], tuple(np.int32(P[0].clip(-4e3, 4e3) * 16)), tuple(np.int32(P[1].clip(-4e3, 4e3) * 16)), 1, 5, cv2.LINE_8, 4)
    top = np.percentile(sc[keep], 92) if keep else 1.; return [dict(o[j], score=float(sc[j] / top)) for j in keep if sc[j] > .1 * top]
def _corners(o, PIC):
    """an end that nearly meets another edge runs exactly to it: corners close, beams end on the edge that carries them. Only where the two cross at the same place in every picture"""
    f0 = PIC[0][1][2][0]
    for rnd in range(2):
        VW = _views(o, PIC, 16); X = np.array([s['X'] for s in o]); Y = [(X @ PIC[k][1][0].T + PIC[k][1][1])[..., 1] for k, *_ in VW]; new = X.copy(); used = {}
        for i in range(len(o)):
            for ei in (0, 1):
                if (i, ei) in used: continue
                best = None
                for j in range(len(o)):
                    if i == j: continue
                    T = []
                    for n, (_, P, l, ins) in enumerate(VW):
                        if ins[i] < .15 or ins[j] < .15 or Y[n][[i, j]].min() < .7: continue
                        a, b = P[i], P[j]; da, db = (a[1] - a[0]) / l[i], (b[1] - b[0]) / l[j]; cr = da[0] * db[1] - da[1] * db[0]
                        if abs(cr) < .2: continue
                        r = b[0] - a[0]; ta = (r[0] * db[1] - r[1] * db[0]) / cr; tb = (r[0] * da[1] - r[1] * da[0]) / cr; T.append((ta / l[i], tb / l[j], abs(ta - ei * l[i]), min(abs(tb), abs(tb - l[j])), 0 if tb < l[j] / 2 else 1, (tb > -4) & (tb < l[j] + 4), n))
                    if len(T) < 1: continue
                    T = np.array(T); da, db = np.median(T[:, 2]), np.median(T[:, 3]); on = np.mean(T[:, 5]) > .5
                    if da > 30 or not (db < 30 or on): continue
                    to3 = lambda s_, y: s_ * y[0] / (s_ * y[0] + (1 - s_) * y[1]); ta = np.array([to3(t[0], Y[int(t[6])][i]) for t in T]); tb = np.array([to3(t[1], Y[int(t[6])][j]) for t in T]); pi, pj = (1 / max(1e-9, np.linalg.norm(X[q][1] - X[q][0]) / (o[q]['z'] / f0)) for q in (i, j))
                    if np.median(np.abs(ta - np.median(ta))) > 5 * pi or (db < 30 and np.median(np.abs(tb - np.median(tb))) > 6 * pj): continue          # they only seem to meet from some places
                    c = da + .3 * min(db, 30)
                    if best is None or c < best[0]: best = (c, j, int(np.median(T[:, 4])), float(np.median(ta)), float(np.median(tb)), db)
                if best is None: continue
                _, j, ej, ta, tb, db = best; new[i, ei] = X[i, 0] + (X[i, 1] - X[i, 0]) * ta; used[i, ei] = (j, ej)
                if db < 30 and (j, ej) not in used: new[j, ej] = X[j, 0] + (X[j, 1] - X[j, 0]) * tb; used[j, ej] = (i, ei)
        for i, s in enumerate(o): s['X'] = new[i]; s['join'] = {e: used[i, e] for e in (0, 1) if (i, e) in used}
    return o
def _join(o, PIC):
    """pieces of one edge (in line, end to end or a little past each other, whatever interrupts them) become one stroke"""
    n = 0
    while True:
        VW = _views(o, PIC, 18); best = None
        for i in range(len(o)):
            for j in range(len(o)):
                if i == j or o[i]['px'] < o[j]['px']: continue
                R = []
                for _, P, l, ins in VW:
                    if ins[i] < .12 or ins[j] < .12 or l[i] < 12 or l[j] < 8: continue
                    a, b = P[i], P[j]; d = (a[1] - a[0]) / l[i]; nx = np.array((-d[1], d[0])); v = (b[1] - b[0]) / l[j]; e = np.abs((b - a[0]) @ nx).max(); t = (b - a[0]) @ d; ov = min(l[i], t.max()) - max(0, t.min()); R.append((abs(v @ nx) < .055 and e < 7.5 and ov < .55 * l[j] and -ov < max(44, .14 * (l[i] + l[j])), e + max(0, -ov) * .1, 0 if t.mean() < l[i] / 2 else 1, v @ d > 0))
                if len(R) < 2 or np.mean([r[0] for r in R]) < .7: continue
                c = np.median([r[1] for r in R])
                if best is None or c < best[0]: best = (c, i, j, int(np.median([r[2] for r in R])), np.mean([r[3] for r in R]) > .5)
        if best is None: return o, n
        _, i, j, side, same = best; A, B = o[i]['X'].copy(), o[j]['X'] if same else o[j]['X'][::-1]; A[side] = B[side]; o[i] = dict(o[i], X=A, px=o[i]['px'] + o[j]['px'] * .8, score=o[i]['score'] + .5 * o[j]['score'], n=max(o[i]['n'], o[j]['n']), con=min(o[i]['con'], o[j]['con'])); o.pop(j); n += 1
def _watch(o, PIC, pic, Zs, m=64):
    """the finished strokes once more in every picture: hidden by something nearer, seen, and is the edge really there (conf). Also finds stubs that would only ever stick out of his hair like an antenna"""
    t = np.linspace(0, 1, m)[None, :, None]; E = np.array([s['X'] for s in o]); X = (E[:, None, 0] * (1 - t) + E[:, None, 1] * t).reshape(-1, 3); st = np.arange(len(o) + 1) * m; V, N = np.zeros((len(PIC), len(X)), np.uint8), np.zeros((len(PIC), len(X)), np.uint8); val, bz, rt, seen = np.zeros(len(X)), np.zeros(len(X)), np.zeros(len(X)), np.zeros(len(X), np.int64); sharp = []; stub = np.zeros((2, len(o)))
    for k, (f, cam) in enumerate(PIC):
        Q, q, K = cam; im, mk = pic(k); g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), .8).astype(np.float32); gx, gy = (cv2.Scharr(g, cv2.CV_32F, a, 1 - a) / 32 for a in (1, 0)); sharp.append(float(np.percentile(np.hypot(gx, gy)[::2, ::2][mk[::2, ::2]], 97)) if mk.any() else 1.); val[:] = 0; seen[:] = 0; bz[:] = 0; rt[:] = 0; _evid(X, st, Q, q, np.asarray(K, float), gx, gy, mk, Zs[k], val, seen, bz, rt); V[k], N[k] = val, seen
        u, y = proj(cam, X); u = u.reshape(-1, m, 2); ok = (y.reshape(-1, m) > .6) & (u > 0).all(2) & (u < (w, h)).all(2); c = np.clip(u.astype(int), 0, (w - 1, h - 1)); him = ok & ~mk[c[..., 1], c[..., 0]]; fr = ok & ~him
        for i in np.nonzero(fr.sum(1) > 1)[0]:
            a = u[i][fr[i]]; stub[0, i] += 1
            if him[i].any(): b = u[i][him[i]]; stub[1, i] += np.hypot(*(a.max(0) - a.min(0))) < 95 and a[:, 1].max() < b[:, 1].min() + 6
    V = V / 4.; keep = []
    for i, s in enumerate(o):
        v, c = V[:, i * m:(i + 1) * m], N[:, i * m:(i + 1) * m]; see = c == 1; th = max(1.5, .4 * s['con']); s.update(hid=c == 2, see=see, conf=np.array([(a[b] > th).mean() if b.sum() >= 6 else np.nan for a, b in zip(v, see)]))
        if stub[1, i] <= .4 * max(1, stub[0, i]): keep.append(s)
    sharp = np.array(sharp); med = np.array([np.median(sharp[max(0, i - 14):i + 15]) for i in range(len(sharp))]); return keep, sharp < .62 * med
def _hidden(o, PIC, blur, n=17):
    """how much of each stroke is covered by something nearer, at n places along it and in every picture: 0 free .. 1 hidden. Where nobody could tell, the nearest picture that can decides; short blinks are smoothed away"""
    H = np.zeros((len(o), len(PIC), n), np.float32); f = np.array([p[0] for p in PIC]); 
    for i, s in enumerate(o):
        hid, see = s['hid'], s['see']; m = hid.shape[1]; e = np.linspace(0, m, n + 1).astype(int)
        for j in range(n):
            a, b = e[j], max(e[j] + 1, e[j + 1]); a_, b_ = max(0, a - m // n), min(m, b + m // n); k = hid[:, a_:b_].sum(1); c = k + see[:, a_:b_].sum(1); ok = c > .25 * (b_ - a_)
            if ok.sum() < 2: continue
            v = np.interp(f, f[ok], k[ok] / c[ok]); v = np.convolve(np.pad(v, 3, 'edge'), np.array((1, 2, 3, 4, 3, 2, 1)) / 16, 'valid'); H[i, :, j] = v
        c = s['conf']; k = np.isfinite(c) & ~blur                                    # and where the picture no longer shows the edge at all, the stroke lets go
        if k.any(): c = np.interp(f, f[k], np.clip((c[k] / max(.5, np.percentile(c[k], 70)) - .48) / .22, 0, 1)); c = np.convolve(np.pad(c, 3, 'edge'), np.array((1, 2, 3, 4, 3, 2, 1)) / 16, 'valid'); H[i] = np.maximum(H[i], 1 - c[:, None])
        H[i] = cv2.blur(H[i], (3, 1), borderType=cv2.BORDER_REPLICATE)
    return H
def _pics(W, tk, a, b, most=180): f = [q for q in sorted(int(os.path.basename(x)[:5]) for x in glob.glob(f'{S}/im/{tk}/*.jpg')) if a <= q < b and W.ok[q]]; k = max(1, math.ceil(len(f) / most)); f = f[::k]; return f, (lambda i: (cv2.imread(f'{S}/im/{tk}/{f[i]:05d}.jpg'), cv2.imread(f'{S}/mk/{tk}/{f[i]:05d}.jpg.png', 0) > 0))
def known(W, m, r, f, im):
    """the solved points this picture really sees: pixels, distance"""
    A, o, s = W.ax(r); X = np.array([m.points3D[p.point3D_id].xyz for p in im.points2D if p.has_point3D()]).reshape(-1, 3); u, z = proj(W.cam(f), (X - o) @ A / s); k = (z > .3) & (u > 1).all(1) & (u < (w - 2, h - 2)).all(1); return u[k], z[k]
def stamp(): return ' '.join(f'{os.path.getmtime(LF + "/" + q):.0f}' for q in ('world.npz', 'world.json')) + f' v{VER}'
def build(only=None):
    import pycolmap, time, world; W = world.get(); os.makedirs(OUT + '/net', exist_ok=True)
    for r, tk, d, a, b in scenes(W):
        if only is not None and r != only: continue
        if not d or not (W.pr == r).any(): print('scene', r, 'has no solved points: skipped', flush=True); continue
        t = time.process_time(); m = pycolmap.Reconstruction(d); by = {int(os.path.basename(i.name)[:5]): i for i in m.images.values() if i.has_pose}; f, pic = _pics(W, tk, a, b); have = [i for i, q in enumerate(f) if q in by]; ks = sorted({have[int(j)] for j in np.linspace(0, len(have) - 1, min(len(have), int(np.clip((b - a) / 10, 24, 56))))}); KF, er = [], []
        for i in ks:
            im, mk = pic(i); u, z = known(W, m, r, f[i], by[f[i]]); D, e = scaled(netf(f[i], im), im, u, z)
            if D is None: continue
            g = np.log(D); g = np.maximum(np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)), np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))) / 8; KF.append((W.cam(f[i]), D, ((mk > 0) & (cv2.dilate(g, np.ones((3, 3), np.uint8)) < .035)).astype(np.float32))); er.append(e)
        if len(KF) < 4: print('scene', r, 'too few usable pictures: skipped', flush=True); continue
        t1 = time.process_time(); P, F, sh = surface(KF); t2 = time.process_time(); PIC = [(q, W.cam(q)) for q in f]; Zs = [raster((P, F), c)[0] for _, c in PIC]; L = [l for l in _track(PIC, pic, Zs) if len(l.ks) >= 4]
        for l in L: l.X, _ = _solve(np.array(l.ob), l.X0, l.wp, 5)
        L = _merge(L, PIC)
        for l in L: l.X, _ = _solve(np.array(l.ob), l.X0, l.wp, 6)
        K_, D_ = _align(L, np.array((0, 0, 1.))); o = _corners(_choose(_strokes(L, K_, PIC, pic, Zs), PIC), PIC); o = [s for s in o if s['px'] > (120, 120, 160)[s['kind']] or len(s['join']) > (s['kind'] == 2) or (s['kind'] < 2 and s['px'] > 60)]
        o, nj = _join(o, PIC); o, blur = _watch(_corners(o, PIC) if nj else o, PIC, pic, Zs); H = _hidden(o, PIC, blur); FL = np.array([f[s['ks'][0]] for s in o]), np.array([f[s['ks'][1]] for s in o])
        np.savez_compressed(f'{OUT}/s{r}.npz', P=P, F=F, X=np.array([s['X'] for s in o], np.float32).reshape(-1, 2, 3), score=np.array([s['score'] for s in o]), kind=np.array([s['kind'] for s in o]), px=np.array([s['px'] for s in o]), info=np.array([(s['sup'], s['con'], s['busy'], s['n'], len(s['join'])) for s in o]), z=np.array([s['z'] for s in o]), t0=FL[0], t1=FL[1], hid=(H * 255).astype(np.uint8), f=np.array(f), stamp=stamp(), err=np.median(er)); print(f'scene {r}: {len(o)} strokes, {sum(len(s["join"]) for s in o)} corners, {nj} pieces joined, surface {len(F)} faces, depth error {100 * np.median(er):.1f}% | cpu depth {t1 - t:.0f} s, surface {t2 - t1:.0f} s, lines {time.process_time() - t2:.0f} s', flush=True)
def show(T, out):
    """every stroke of the scene with its number, on the real picture"""
    os.environ['VERT'] = '1'; import vert, motion as M, pv; vert.load(json.load(open(LF + '/story.json'))['name'], design=False); P = get(); I = []
    for t in T:
        f = M.SRCF(t); _, im, m = next(pv.frames(f / pv.F, 1)); im = (im * .55).astype(np.uint8); src = im.copy(); s = P._s(f)
        if s is None: I.append(im); continue
        for i in range(len(s['X'])):
            u = np.linspace(0, 1, 40)[:, None]; q, y = proj(P.W.cam(f), s['X'][i, 0] * (1 - u) + s['X'][i, 1] * u); k = (y > .6) & (P._hid(s, f, i, u[:, 0]) < .5)
            for a, b in _runs(k):
                if b - a > 1: cv2.polylines(im, [np.int32(q[a:b] * 16)], False, (250, 250, 250), 2, cv2.LINE_AA, 4)
            k = np.nonzero(k & (q > 12).all(1) & (q < (w - 30, h - 8)).all(1))[0]
            if len(k): x, y_ = q[k[len(k) // 2]]; cv2.putText(im, str(i), (int(x) + 3, int(y_) - 2), 0, .42, (60, 210, 255), 1, cv2.LINE_AA)
        im = (im * (1 - m[..., None]) + next(pv.frames(f / pv.F, 1))[1] * m[..., None]).astype(np.uint8); cv2.putText(im, f'{t:.2f}  scene {P.W.runs[f]}', (8, 24), 0, .7, (120, 255, 120), 2, cv2.LINE_AA); I.append(im)
    I += [I[0] * 0] * (-len(I) % 2); cv2.imwrite(out, np.vstack([np.hstack(I[i:i + 2]) for i in range(0, len(I), 2)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
# ================================================================ in a shot
_P = {}
def get():
    if 'p' not in _P: _P['p'] = Place()
    return _P['p']
class Place:
    def __init__(s): import world; s.W = world.get(); s.sc = {}; s._z = {}
    def _s(s, f):
        """what was built for the scene of this source frame, or None"""
        r = int(s.W.runs[f])
        if r not in s.sc:
            p = f'{OUT}/s{r}.npz'; s.sc[r] = None
            if os.path.exists(p):
                d = np.load(p); s.sc[r] = {k: d[k] for k in d.files}; s.sc[r]['r'] = r
                if str(d['stamp']) != stamp(): print(f'place: scene {r} is older than the camera solve. Run: python3 lab/place.py build {r}', file=sys.stderr)
            elif (s.W.pr == r).any(): print(f'place: scene {r} is not built. Run: python3 lab/place.py build {r}', file=sys.stderr)
        return s.sc[r]
    def _hid(s, d, f, i, u):
        """0..1 how hidden stroke i is at places u (0..1) along it, gliding between key pictures"""
        F = d['f']; k = int(np.clip(np.searchsorted(F, f) - 1, 0, len(F) - 2)); e = float(np.clip((f - F[k]) / max(1, F[k + 1] - F[k]), 0, 1)); H = d['hid'][i]; v = H[k] * (1 - e) + H[k + 1] * e; n = len(v); return np.interp(np.asarray(u, float) * n - .5, np.arange(n), v) / 255
    def _list(s, d):
        if 'L' not in d:
            X = d['X'].astype(float); v = X[:, 1] - X[:, 0]; L = np.linalg.norm(v, axis=1); d['L'] = [dict(i=i, a=X[i, 0], b=X[i, 1], L=float(L[i]), dir=('up', 'level', 'slope')[int(d['kind'][i])], score=float(d['score'][i]), dist=float(d['z'][i])) for i in range(len(X))]
        return d['L']
    def strokes(s, T):
        """the strokes in view at reel second T, best first, with px = their two ends in source pixels (3840x2160)"""
        import motion as M; f = M.SRCF(T); d = s._s(f); o = []
        for q in (s._list(d) if d else []):
            u = np.linspace(0, 1, 25); X = q['a'] + (q['b'] - q['a']) * u[:, None]; m, y = proj(s.W.cam(f), X); k = (y > .6) & (m > 0).all(1) & (m < (w, h)).all(1) & (s._hid(d, f, q['i'], u) < .5)
            if k.sum() > 2: j = np.nonzero(y > .6)[0]; o.append(dict(q, px=m[j[[0, -1]]] * 4, seen=float(np.hypot(*(m[k][-1] - m[k][0])) * 4)))
        return sorted(o, key=lambda q: -q['score'])
    def find(s, T, poly=None, dir=None, long=None, n=None):
        """numbers of the strokes in view at T: poly = whose middle lies inside this outline (source pixels), dir = 'up' | 'level' | 'slope', long = at least this many units, n = only the best n. For pick="""
        o = s.strokes(T); o = [q for q in o if (dir is None or q['dir'] in dir) and (long is None or q['L'] >= long) and (poly is None or cv2.pointPolygonTest(np.float32(poly), tuple(map(float, q['px'].mean(0))), False) >= 0)]; return [q['i'] for q in o[:n]]
    def _order(s, d, ids, start, order):
        """for every stroke: when it begins, how long it takes (both in units of p), and whether it is written from its second end. Depends only on the place, never on the moment, so it cannot jump"""
        key = (d['r'], tuple(ids), order if isinstance(order, str) else id(order), None if start is None else tuple(np.round(start, 3)))
        if key in s._z: return s._z[key]
        X = d['X'][ids].astype(float); ln = np.sqrt(np.clip(d['px'][ids], 40, 500)); Q, q, _ = s.W.cam(int(d['f'][len(d['f']) // 2])); e = X @ Q.T + q; u = e[..., [0, 2]] / np.maximum(e[..., 1:2], .6)       # left, right, up, down as seen from the middle of the scene
        if callable(order): v = np.array([float(order(s._list(d)[i])) for i in ids]); v = np.stack([v, v + 1e-6], 1)
        elif order == 'long': v = -np.stack([d['px'][ids], d['px'][ids] - 1e-3], 1).astype(float)
        elif order in ('up', 'down', 'left', 'right'): v = {'up': u[..., 1], 'down': -u[..., 1], 'right': u[..., 0], 'left': -u[..., 0]}[order]
        else: c = np.asarray(start, float) if start is not None else X[int(np.argmax(d['score'][ids]))].mean(0); v = np.log1p(np.linalg.norm(X - c, axis=2) / 6)
        rv = v[:, 0] > v[:, 1]; m = v.min(1); i = np.argsort(m, kind='stable'); D = .30 * (.5 + .5 * ln / np.median(ln)).clip(.6, 1.5); t = np.zeros(len(ids)); c = np.cumsum(ln[i]); t[i] = .75 * (c - ln[i]) / max(1e-9, c[-1] - ln[i[-1]]) + .25 * (m[i] - m[i[0]]) / max(1e-9, m[i[-1]] - m[i[0]]); t *= 1 - D
        if len(s._z) > 200: s._z.clear()
        s._z[key] = t, D, rv; return s._z[key]
    def at(s, T, px): """the world point under a source pixel at reel second T (for start=)"""; return s.surface(T, px).o
    def trace(s, c, p=1., start=None, order='near', pick=None, col=None, w=13., e=0., detail=1.):
        """the real place draws itself with the marker. p 0..1 writes it, spreading from start (a world point, or (T, (x, y)) = the source pixel at that reel second; default: its strongest edge). e 0..1 takes it away in the same order.
        order 'near' (from start outward) | 'up' | 'down' | 'left' | 'right' | 'long' | fn(stroke) -> number;  pick = numbers (see find, show) or fn(stroke) -> bool;  detail 0..1 = only the best share of the strokes;
        col = colour or fn(stroke) -> colour;  w = pen width of something 14 units away: near edges are a little bolder, far ones finer. Returns how many strokes were drawn"""
        import motion as M; f = M.SRCF(c.T); d = s._s(f)
        if d is None or p <= 0 or e >= 1 or not len(d['X']): return 0
        L = s._list(d); ids = [q['i'] for q in L if d['score'][q['i']] >= (0 if detail >= 1 else np.quantile(d['score'], 1 - max(detail, .02)))]
        if pick is not None: ids = [i for i in ids if pick(L[i])] if callable(pick) else [i for i in ids if i in set(int(x) for x in pick)]
        if not ids: return 0
        if start is not None and len(start) == 2:
            if np.ndim(start[1]) == 0: raise ValueError('start: a world point (x, y, z), or (T, (x, y)) = the source pixel at that reel second')
            start = s.at(float(start[0]), start[1])
        t, D, rv = s._order(d, ids, start, order); n = 0; u = np.linspace(0, 1, 33); X = d['X'][ids].astype(float); cam = s.W.cam(f); y = (X @ cam[0].T + cam[1])[..., 1]
        with s.W.on(c):
            for k, i in enumerate(ids):
                a, b = M.cl((p - t[k]) / D[k]), M.cl((e - t[k]) / D[k]) if e > 0 else 0.
                if a <= b + .002 or y[k].max() < .7: continue
                a, b = 1 - (1 - a) ** 1.6, 1 - (1 - b) ** 1.6; A, B = (X[k, 1], X[k, 0]) if rv[k] else (X[k, 0], X[k, 1]); P_ = A + (B - A) * u[:, None]; q, z = c._p(P_); zz = (P_ @ cam[0].T + cam[1])[:, 1]; hv = s._hid(d, f, i, 1 - u if rv[k] else u); ok = np.where(zz > .7, .94 - .88 * u - hv, -1.)      # a stroke that is lost as a whole is taken back from its far end, as if unwritten, never switched off
                g = np.nonzero(zz > .7)[0]; g0, g1 = g[0], g[-1] + 1
                if g1 - g0 < 2: continue
                q, uu, ok = q[g0:g1], u[g0:g1], ok[g0:g1]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; T = l[-1]
                if T < 8 or (q[:, 0].max() < -150 or q[:, 0].min() > M.W + 150 or q[:, 1].max() < -150 or q[:, 1].min() > M.H + 150): continue
                wd = w * float(np.clip((M.D / np.median(z) * c.cf) ** .62, .40, 1.5)); C = col(L[i]) if callable(col) else col or M.WH; n += 1
                for x, y_ in _runs(ok > 0):                                 # the seen pieces; their ends slide between two sample points instead of jumping from one to the next
                    lo = uu[x] if x == 0 else uu[x - 1] + (uu[x] - uu[x - 1]) * (-ok[x - 1] / (ok[x] - ok[x - 1])) if ok[x - 1] > -.9 else uu[x]; hi = uu[y_ - 1] if y_ == len(uu) else uu[y_ - 1] + (uu[y_] - uu[y_ - 1]) * (ok[y_ - 1] / (ok[y_ - 1] - ok[y_])) if ok[y_] > -.9 else uu[y_ - 1]
                    full = np.interp((lo, hi), uu, l); lo, hi = max(lo, b), min(hi, a)
                    if hi <= lo: continue
                    p0, p1 = np.interp((lo, hi), uu, l) / T; wk = wd * M.ease((full[1] - full[0] - 40) / 110)                # a scrap that is nearly gone gets thin, it does not blink
                    if wk < .6: continue
                    m = len(c.tips); near = g0 > 0
                    if near: c.pen(q[::-1], C, wk, 1 - p0, 1000 * d['r'] + i, 1 - p1)                                        # measured from the far end when the near one is behind the lens
                    else: c.pen(q, C, wk, p1, 1000 * d['r'] + i, p0)
                    if a >= .985 or hi < a - 1e-6: del c.tips[m:]            # only the end that is being written shines
        return n
if __name__ == '__main__':
    A = sys.argv[1:]
    if A[:1] == ['build']: build(int(A[1]) if len(A) > 1 else None)
    elif A[:1] == ['show']: show([float(x) for x in A[1].split(',')], A[2])
    else: print(__doc__)
