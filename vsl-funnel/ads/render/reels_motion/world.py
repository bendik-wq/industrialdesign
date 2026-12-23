"""Ink that stands in the real, moving place. The camera is in his hand, solve.py knows where it was in every frame, and everything drawn inside `with W.on(c):` is nailed to the world: it slides, turns and grows with the street exactly as the real walls do.
    python3 world.py fit [units]           after solve.py join (solve.py all does it): finds which way is up (from the upright edges in the pictures), sets the size (median background = `units` away, default 20) -> $LF/world.json
    python3 world.py show T,T,T OUT.jpg    the ground grid and the upright axis drawn into the real pictures (T = reel seconds): they must not slide
World axes: x right, y away from the lens at the start of the run, z up; 1 unit = 200 canvas px when it stands 11 to 14 units away (about 25 cm). Origin = under the first camera at its height (z = 0 is eye height of the lens).
In a shot:
    W = world.get()
    with W.on(c): c.say('SOLD', (2, 18, 3), 1.2); B.draw(c, [...])      any tool of the engine, now world-locked (use flow.shutter for fast ink as always)
    pl = W.wall(T, [(x, y), ...])         a real flat surface: the plane through the solved points inside this outline (source pixels 3840x2160 at reel second T). pl.at(u, v, off) -> world point (u right, v up, in units), pl.R = rotation for say/icon/cube so they lie on it
    W.pick(T, (x, y), pl)                 the world point where the line of sight through a source pixel meets the plane
    with W.behind(c, mask): ...           real things in front hold the ink out. mask = fn(im, T) -> float picture, 1 where the ink may be seen (sky(...), or your own polygon through W.src)
    W.src(T, P)                           world points -> source pixels (3840x2160), W.canvas(T, P) -> canvas pixels
Lens drift is off on this stage: c.orbit() would tear the ink off the street."""
import contextlib, json, math, os, sys
import cv2, numpy as np
LF = os.environ.get('LF', '.'); _W = {}
def get():
    if 'w' not in _W: _W['w'] = World()
    return _W['w']
class Plane:
    """n·P = d in world units; o = middle, x = right along it (level), up = its upward direction, R columns = (x, -n, up) so that a drawing made for the lens lies flat on it"""
    def __init__(s, o, n, x=None):
        n = np.asarray(n, float) / np.linalg.norm(n); s.o = np.asarray(o, float); z = np.array((0, 0, 1.)); x = np.cross(z, -n) if x is None else np.asarray(x, float)
        if np.linalg.norm(x) < .2: x = np.array((1., 0, 0))
        x = x - n * (x @ n); s.x = x / np.linalg.norm(x); s.n = n; s.up = np.cross(s.x, -n); s.up = s.up / np.linalg.norm(s.up); s.R = np.stack([s.x, -s.n, s.up], 1); s.d = float(s.n @ s.o)
    def at(s, u, v, off=0.): u, v = np.asarray(u, float), np.asarray(v, float); return s.o + u[..., None] * s.x + v[..., None] * s.up + off * s.n
class World:
    def __init__(s):
        d = np.load(LF + '/world.npz'); s.Rs, s.ts, s.K, s.runs, s.ok, s.err = d['R'], d['t'], d['K'], d['run'], d['ok'], d['err']; s.pts, s.rgb, s.pr = d['pts'], d['rgb'], d['pr']; s.J = json.load(open(LF + '/world.json')) if os.path.exists(LF + '/world.json') else {}; s._c = {}; s.surf = []
    def ax(s, r): j = s.J[str(int(r))]; return np.array(j['A']), np.array(j['o']), float(j['s'])     # sfm = s * A @ world + o
    def cam(s, f):
        """world point -> (x right, y away, z up) in front of the lens: d = Q @ P + q"""
        if f not in s._c: r = s.runs[f]; A, o, k = s.ax(r); J = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]); s._c[f] = (J @ s.Rs[f] @ A, J @ (s.Rs[f] @ o + s.ts[f]) / k, s.K[r])
        return s._c[f]
    def cloud(s, r): A, o, k = s.ax(r); i = s.pr == r; return (s.pts[i] - o) @ A / k, s.rgb[i]
    def src(s, T, P, f=None):
        import motion as M; f = M.SRCF(T) if f is None else f; Q, q, K = s.cam(f); d = np.asarray(P, float).reshape(-1, 3) @ Q.T + q; y = np.maximum(d[:, 1], .05); u = np.stack([d[:, 0] / y, -d[:, 2] / y], 1); u = u * (1 + K[3] * np.minimum(1.2, (u ** 2).sum(1, keepdims=True))); return (u * K[0] + K[1:3]) * 4, d[:, 1]
    def canvas(s, T, P): import motion as M; q, y = s.src(T, P); v = M.VIEW(T); return q * (v[0, 0], v[1, 1]) + v[:2, 2], y
    def ray(s, T, p, f=None):
        """eye and direction (world) of the line of sight through a source pixel"""
        import motion as M; f = M.SRCF(T) if f is None else f; Q, q, K = s.cam(f); u = (np.asarray(p, float) / 4 - K[1:3]) / K[0]; v = u.copy()
        for _ in range(4): v = u / (1 + K[3] * (v ** 2).sum())
        return -Q.T @ q, Q.T @ np.array((v[0], 1., -v[1]))
    def pick(s, T, p, pl, f=None): e, d = s.ray(T, p, f); return e + d * ((pl.d - pl.n @ e) / (pl.n @ d))
    def wall(s, T, poly, f=None, tol=.35, name=None, level=None):
        """best plane through the solved points that lie inside this outline. level=True forces it upright (walls), level=False flat (ground)"""
        import motion as M; f = M.SRCF(T) if f is None else f; X, _ = s.cloud(s.runs[f]); u, y = s.src(T, X, f); c = np.float32(poly); i = np.array([cv2.pointPolygonTest(c, (float(a), float(b)), False) >= 0 for a, b in u]) & (y > .2); X = X[i]; g = np.random.default_rng(1); best = (0, None); z = np.array((0, 0, 1.))
        if len(X) < 3: raise ValueError(f'only {len(X)} solved points inside that outline')
        for _ in range(600):
            a = X[g.choice(len(X), 3, replace=False)]; n = np.cross(a[1] - a[0], a[2] - a[0]) if level is None else (np.r_[np.cross(np.r_[(a[1] - a[0])[:2], 0], z)[:2], 0] if level else z); m = np.linalg.norm(n)
            if m < 1e-6: continue
            n = n / m; k = np.abs((X - a[0]) @ n) < tol; best = max(best, (int(k.sum()), (k, n)), key=lambda q: q[0])
        k, n = best[1]; Y = X[k]; o = np.median(Y, 0)
        if level is None and len(Y) >= 6: n = np.linalg.svd(Y - Y.mean(0))[2][2]
        elif level: v = np.linalg.svd((Y - Y.mean(0))[:, :2])[2][1]; n = np.array((v[0], v[1], 0.))
        e = s.ray(T, (1920, 1080), f)[0]; n = n if n @ (e - o) > 0 else -n; pl = Plane(o, n); pl.count = int(k.sum()); pl.of = len(X); m = Plane(o, n); ce = s.pick(T, np.mean(poly, 0), m, f); pl = Plane(ce, n); pl.count, pl.of, pl.name = int(k.sum()), len(X), name
        if name: s.surf = [q for q in s.surf if q[0] != name] + [(name, pl, [s.pick(T, p, pl, f) for p in poly])]
        return pl
    def planes(s, f):
        """the named walls in the form the light and shadow tools read (room.L_): n·X = 1 in front of the lens, outline in plate pixels"""
        import room; o = []
        for name, pl, P in s.surf:
            Q, q, K = s.cam(f); n = Q @ pl.n; d = pl.d + n @ q; n = n / d; J = np.array((n[0], -n[2], n[1])); u, y = s.src(0, np.array(P), f)
            if (y < .3).any(): continue
            g = room.FOC / (4 * K[0]); J = np.array((J[0] / g, J[1] / g, J[2])) if abs(g - 1) > 1e-3 else J; o.append(dict(name=name, n=J, c=np.zeros(3), poly=u + (room.OX, room.OY), tex=None, mv=np.zeros(3), tn=(0, 0), o=.5))
        return o
    def depth(s, D, N, f, V, size):
        import room
        for l in s.planes(f):
            A = np.diag([size[0] / 2160, size[1] / 3840, 1.]) @ V; q = np.c_[l['poly'] - (room.OX, room.OY), np.ones(len(l['poly']))] @ A.T; m = np.zeros(D.shape, np.uint8); cv2.fillPoly(m, [np.int32(q[:, :2])], 1); iv = room.KI @ np.array([[1, 0, room.OX], [0, 1, room.OY], [0, 0, 1.]]) @ np.linalg.inv(A); yy, xx = np.nonzero(m); w = l['n'] @ iv; z = 1 / np.maximum(w[0] * xx + w[1] * yy + w[2], 1e-3); D[yy, xx] = z.clip(1, 200); N[yy, xx] = -l['n'] / np.linalg.norm(l['n'])
    @contextlib.contextmanager
    def on(s, c, T=None):
        import motion as M; keep = c.cp, c.cr, c.cf, c.oR, c.oP, c.pp, c.k1; f = M.SRCF(c.T if T is None else T); Q, q, K = s.cam(f); v = M.VIEW(c.T if T is None else T); c.oR, c.oP, c.cr, c.cp = np.eye(3), np.zeros(3), Q, -Q.T @ q; c.cf = 4 * K[0] * v[0, 0] / (M.Z * M.D); p = np.array((4 * K[1] * v[0, 0] + v[0, 2], 4 * K[2] * v[1, 1] + v[1, 2])); c.pp = (p[0] - M.W / 2, p[1] - M.H / 2); c.k1 = float(K[3])
        try: yield s
        finally: c.cp, c.cr, c.cf, c.oR, c.oP, c.pp, c.k1 = keep
    @contextlib.contextmanager
    def behind(s, c, mask):
        keep, q = c.q, []; c.q = q; yield; c.q = keep; T = c.T
        def f(im):
            import motion as M; b = im.copy(); [g(b, *a) for g, a in q]; O = M.office(); src = O.im; m = mask(src, T); v = M.VIEW(T); k = 3840 / m.shape[1]; K = im.shape[1] / M.W; A = np.diag([K, K, 1.]) @ v @ np.diag([k, k, 1.]); m = cv2.warpAffine(m.astype(np.float32), np.float32(A[:2]), (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im[:] = cv2.blendLinear(b, im, m, 1 - m)
        c._do(f)
def key(im, lo, hi, ch='luma'):
    """a soft key: 0 below lo, 1 above hi (luma, or 'blue' = blue minus red). Thin branches in front of a bright sky come out clean"""
    x = im.astype(np.float32); x = x @ np.float32((.114, .587, .299)) if ch == 'luma' else x[..., 0] - x[..., 2]; u = np.clip((x - lo) / (hi - lo), 0, 1); return u * u * (3 - 2 * u)
def upright(r, d, RUN, n=14):
    """which way is up in this run: the direction that all upright edges of the pictures share, close to the top of the frame"""
    sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../longform']; import pv; a, b = RUN[r]; K = d['K'][r]; Ns, Ws = [], []; g = np.zeros(3); L = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
    for f in np.linspace(a, b - 1, n).astype(int):
        _, im, m = next(pv.frames(int(f) / pv.F, 1)); R = d['R'][f]; g += -R[1]; z = L.detect(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))[0]
        if z is None: continue
        mk = cv2.dilate(np.uint8(m > .05), np.ones((9, 9), np.uint8))
        for x0, y0, x1, y1 in z.reshape(-1, 4):
            l = math.hypot(x1 - x0, y1 - y0); xm, ym = int(np.clip((x0 + x1) / 2, 0, 959)), int(np.clip((y0 + y1) / 2, 0, 539))
            if l < 45 or mk[ym, xm]: continue
            p, q = (np.array(((x - K[1]) / K[0], (y - K[2]) / K[0], 1.)) for x, y in ((x0, y0), (x1, y1))); v = np.cross(p, q); v /= np.linalg.norm(v); Ns.append(R.T @ v); Ws.append(l)
    g /= np.linalg.norm(g); N, w = np.array(Ns), np.array(Ws); best = (0, g); rg = np.random.default_rng(2)
    for _ in range(3000):
        i, j = rg.choice(len(N), 2, replace=False); v = np.cross(N[i], N[j]); k = np.linalg.norm(v)
        if k < .05: continue
        v = v / k; v = v if v @ g > 0 else -v
        if v @ g < math.cos(math.radians(28)): continue
        sc = w[np.abs(N @ v) < .012].sum(); best = max(best, (sc, v), key=lambda q: q[0])
    k = np.abs(N @ best[1]) < .015; v = np.linalg.svd(N[k] * w[k, None])[2][2] if k.sum() > 4 else best[1]; v = v if v @ g > 0 else -v; return v, float(np.degrees(np.arccos(np.clip(v @ g, -1, 1)))), int(k.sum())
if __name__ == '__main__':
    st = json.load(open(LF + '/story.json')); RUN = [tuple(map(int, q)) for q in np.load(LF + '/world.npz')['sub']]
    if sys.argv[1] == 'fit':
        un = float(sys.argv[2]) if len(sys.argv) > 2 else 20.; d = np.load(LF + '/world.npz'); J = {}
        for r, (a, b) in enumerate(RUN):
            if not (d['pr'] == r).any():                                     # a camera that stood still: a plain stage in front of it
                f = a + (b - a) // 2; R = d['R'][f]; A = R.T @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); J[r] = dict(A=A.tolist(), o=[0, 0, 0], s=1.); print('scene', r, 'still camera: x right, y away, z up from the middle picture; stand things 8 to 25 units away'); continue
            up, tilt, n = upright(r, d, RUN); f = int(a + np.argmax(d['ok'][a:b])); R, t = d['R'][f], d['t'][f]; C = -R.T @ t; fw = R[2]; y = fw - up * (fw @ up); y /= np.linalg.norm(y); x = np.cross(y, up); A = np.stack([x, y, up], 1); X = d['pts'][d['pr'] == r]; z = (X @ R.T + t)[:, 2]; s = float(np.median(z[z > 0]) / un); J[r] = dict(A=A.tolist(), o=C.tolist(), s=s); print('scene', r, f'up from {n} upright edges, {tilt:.1f} degrees from the frame\'s own; 1 unit = {s:.3f} of the solve')
        json.dump(J, open(LF + '/world.json', 'w'), indent=1)
    elif sys.argv[1] == 'show':
        os.environ['VERT'] = '1'; import vert, motion as M, pv; vert.load(st['name'], design=False); W = get(); I = []
        for T in map(float, sys.argv[2].split(',')):
            f = M.SRCF(T); _, im, m = next(pv.frames(f / pv.F, 1)); im = im.copy(); X, _ = W.cloud(W.runs[f]); zg = np.percentile(X[:, 2], 3)
            def line(P, col, w=1):
                q, y = W.src(T, P); [cv2.line(im, tuple(int(v / 4 * 16) for v in q[i]), tuple(int(v / 4 * 16) for v in q[i + 1]), col, w, cv2.LINE_AA, 4) for i in range(len(q) - 1) if y[i] > .5 and y[i + 1] > .5 and np.abs(q[i]).max() < 2e4 and np.abs(q[i + 1]).max() < 2e4]
            for k in range(-20, 21, 4): line(np.array([(k, y, zg) for y in np.linspace(2, 60, 40)]), (90, 230, 90)); line(np.array([(x, k + 24, zg) for x in np.linspace(-30, 30, 40)]), (90, 230, 90))
            for x in (-8, 0, 8): line(np.array([(x, 20, z) for z in np.linspace(zg, zg + 16, 20)]), (60, 80, 255), 2)
            k = m[..., None] * .75; im = (im * k + im * (1 - k)).astype(np.uint8); cv2.putText(im, f'{T:.2f} scene {W.runs[f]} err {W.err[f]:.2f}', (8, 24), 0, .7, (255, 255, 255), 2); I.append(cv2.resize(im, (720, 405), interpolation=cv2.INTER_AREA))
        I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[i:i + 3]) for i in range(0, len(I), 3)]))
