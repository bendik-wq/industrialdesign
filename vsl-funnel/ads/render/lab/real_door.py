"""REAL DOOR: a piece of the real, filmed wall is cut out with real thickness and swings on hinges, in full daylight. Notes: real_door.md, first reel: ../reels_motion/r_hundred.py
    import real_door as D
    w = D.Wall('tower')                                      a flat photographed surface: its plane in the solved street and one clean picture of it (../longform/sims/real_door_flat.py makes both)
    g = D.Door(w, [(u, v), ...], hinge='l', d=2.)            what is cut out (units on the wall, anticlockwise from outside), on which side it hangs (l r t b or two points), how thick
    with g.inside(c): c.path(...)                            anything drawn here shows only in the hole; first g.room(c) = the dark behind it
    g.rim(c)                                                 the cut wall round the hole
    g.leaf(c, th, outer=fn, inner=fn)                        the slab at angle th (radians, 0 = shut). fn(at) draws what hangs on that side: at(u, v, off) -> world point, at.R = its turn
All of it is nailed to the street by world.py, stands behind him, and real twigs in front of it stay in front (Wall.front)."""
import contextlib, math, os
import cv2, numpy as np
import motion as M
from motion import ease, lerp, cl, WH, GRN, RED, CARD
_world = lambda: __import__('world').get()
LUM = lambda n: 1.                                                           # how much light a face with this normal gets, compared with a wall that stands as filmed: set per place, fn(normal, wall normal) -> (b, g, r)
_CAM = {}
@contextlib.contextmanager
def front(name):
    """inside this block the camera is the one measured on a real front (../longform/sims/real_door_pose.py), front point = (u, 0, v). For one house far away it is ten times steadier than the solve of the whole street"""
    W = _world(); keep = W.__dict__.get('cam')
    if name:
        if name not in _CAM: d = np.load(f'{M.LF}/sims/rd_cam_{name}.npz'); _CAM[name] = int(d['f0']), d['Q'], d['q']
        f0, Q, q = _CAM[name]; W.cam = lambda f: (Q[int(np.clip(f - f0, 0, len(Q) - 1))], q[int(np.clip(f - f0, 0, len(Q) - 1))], W.K[W.runs[f]])
    try: yield W
    finally:
        if name: W.__dict__.pop('cam', None); keep is not None and W.__dict__.__setitem__('cam', keep)
def eye(T): W = _world(); Q, q, K = W.cam(M.SRCF(T)); return -Q.T @ q
def rays(T, X, Y, src=False):
    """canvas px (or source px) -> eye and directions in the world (any shape)"""
    W = _world(); Q, q, K = W.cam(M.SRCF(T)); v = np.eye(3) if src else M.VIEW(T); a = ((X - v[0, 2]) / v[0, 0] / 4 - K[1]) / K[0]; b = ((Y - v[1, 2]) / v[1, 1] / 4 - K[2]) / K[0]; x, y = a, b
    for _ in range(3): r = 1 + K[3] * np.minimum(1.2, x * x + y * y); x, y = a / r, b / r
    return -Q.T @ q, np.stack([x, np.ones_like(x), -y], -1) @ Q
def shape(T, P): q, y = _world().canvas(T, np.asarray(P, float).reshape(-1, 3)); return q, y
def dense(P, n=10): P = np.asarray(P, float); return np.concatenate([P[i] + (P[(i + 1) % len(P)] - P[i]) * np.linspace(0, 1, n, endpoint=False)[:, None] for i in range(len(P))])
def mask(sz, polys, K, off=(0, 0)):
    m = np.zeros((sz[1], sz[0]), np.uint8)
    for q in polys: cv2.fillPoly(m, [np.round((np.clip(np.asarray(q), -2e4, 2e4) * K - off) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m
def box(polys, K, w, h, pad=6):
    q = np.concatenate(polys) * K; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - pad, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + pad, (w, h)); return (x0, y0, x1, y1) if x1 > x0 + 1 and y1 > y0 + 1 else None
class Tex:
    """a flat picture on a plane: t[y, x] = (u, v) with x = (u - u0) * k, y = (v1 - v) * k. Smaller copies are kept, the right one is picked by how small it is seen"""
    def __init__(s, t, u0, v1, k): s.t = [t]; s.u0, s.v1, s.k = u0, v1, k; [s.t.append(cv2.resize(s.t[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)) for _ in range(4) if min(s.t[-1].shape[:2]) > 24]
    def warp(s, T, K, bx, o, x, up, n, wrap=False, src=False):
        """what is seen of it in the canvas box bx when it lies on the plane (o, x, up)"""
        x0, y0, x1, y1 = bx; st = 8; gx, gy = np.arange(x0, x1 + st, st, float), np.arange(y0, y1 + st, st, float); X, Y = np.meshgrid(gx / K, gy / K); e, d = rays(T, X, Y, src); q = d @ n; q = np.where(np.abs(q) < 1e-6, 1e-6, q); l = ((o - e) @ n) / q; P = e + d * l[..., None] - o; u, v = P @ x, P @ up; bad = l <= 0; u[bad] = -1e4; v[bad] = -1e4
        i = np.unravel_index(int(np.argmin(np.hypot(gx.mean() - gx[None], gy.mean() - gy[:, None]))), u.shape); i = (min(i[0], u.shape[0] - 2), min(i[1], u.shape[1] - 2)); z = math.sqrt(abs((u[i[0], i[1] + 1] - u[i]) * (v[i[0] + 1, i[1]] - v[i]) - (u[i[0] + 1, i[1]] - u[i]) * (v[i[0], i[1] + 1] - v[i]))) / st * s.k; lv = int(np.clip(round(math.log2(max(z, 1e-3)) - .1), 0, len(s.t) - 1)); k = s.k / 2 ** lv
        w, h = x1 - x0, y1 - y0; A = np.float32([[1 / st, 0, 0], [0, 1 / st, 0]]); mp = lambda z: cv2.warpAffine(np.float32(z), A, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); return cv2.remap(s.t[lv], mp((u - s.u0) * k - .5), mp((s.v1 - v) * k - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT if wrap == 'mirror' else cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE)
def section(n=48, k=24, seed=4):
    """what a cut wall looks like inside: grey blocks in courses between two skins of plaster. One block high = 1 unit along, 1 = the thickness"""
    g = np.random.default_rng(seed); L = np.zeros((n * k, k * 2, 3), np.float32); blur = lambda a, s_: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s_)
    for i in range(n): c = 158 + g.normal(0, 9); L[i * k:(i + 1) * k] = np.float32((c * 1.0, c * .985, c * .96)); L[i * k:i * k + 3] = (104, 104, 104); h = int(k * (.62 + .22 * (i % 2))); L[i * k:(i + 1) * k, h:h + 2] = (120, 120, 118)
    nz = blur(g.normal(0, 1, L.shape[:2]), .7) * 13 + blur(g.normal(0, 1, L.shape[:2]), 3.) * 34; L += nz[..., None]; L[:, :4] = 214; L[:, -4:] = 206; L += blur(g.normal(0, 1, L.shape[:2]), .6)[..., None] * 5; return blur(L, .6).clip(0, 255).astype(np.uint8)
SEC = None
class Wall:
    def __init__(s, name=None, **k):
        d = k or dict(np.load(f'{M.LF}/sims/rd_{name}.npz')); s.name = name; s.o, s.x, s.up, s.n = (np.asarray(d[q], float) for q in ('o', 'x', 'up', 'n')); s.tex = Tex(np.asarray(d['tex']), float(d['u0']), float(d['v1']), float(d['k'])); s.nudge = np.asarray(d['nudge']) if 'nudge' in d else None; s.f0 = int(d.get('f0', 0)); s.R = np.stack([s.x, -s.n, s.up], 1); s.front = None; s.s = 1.
    def moved(s, o, x, up, n, size):
        """the same real wall set up somewhere else: (0, 0) at world point o, one of its units = size world units"""
        w = Wall.__new__(Wall); w.__dict__.update(s.__dict__); w.o, w.x, w.up, w.n = (np.asarray(q, float) for q in (o, x, up, n)); w.s = size; w.R = np.stack([w.x, -w.n, w.up], 1); w.front = None; w.nudge = None; return w
    def at(s, u, v, off=0.): u, v, off = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(off, float)); return s.o + (u[..., None] * s.x + v[..., None] * s.up + off[..., None] * s.n) * s.s
    def paint(s, c, poly, tone=1., soft=1.2):
        """the clean wall itself, inside this outline (u, v): for a wall that is set up, or to carry a real one on above the picture"""
        T = c.T; P3 = s.at(*dense(poly, 10).T)
        def f(im):
            if im.shape[1] <= M.LW: return
            Door._face(s, im, T, im.shape[1] / M.W, P3, s.tex, (s.o, s.x / s.s, s.up / s.s, s.n), np.broadcast_to(np.float32(tone), 3), soft, wrap=s.wrap)
        c._do(f)
    def plain(s, box, tone=1.):
        """a wall of nothing but this bare patch (u0, v0, u1, v1) of the real one, endless in all directions"""
        u0, v0, u1, v1 = box; t, k = s.tex.t[0], s.tex.k; q = t[int((s.tex.v1 - v1) * k):int((s.tex.v1 - v0) * k), int((u0 - s.tex.u0) * k):int((u1 - s.tex.u0) * k)].astype(np.float32); q = (q - cv2.GaussianBlur(q, (0, 0), 40)) * .4 + q.mean((0, 1)); w = s.moved(s.o, s.x, s.up, s.n, s.s); w.tex = Tex((q * tone).clip(0, 255).astype(np.uint8), u0, v1, k); w.wrap = 'mirror'; return w
    wrap = False
    def clean(s, T, K, bx): return s.tex.warp(T, K, bx, s.o, s.x / s.s, s.up / s.s, s.n)
    def off(s, T): return np.zeros(2) if s.nudge is None else s.nudge[int(np.clip(M.SRCF(T) - s.f0, 0, len(s.nudge) - 1))]
    @contextlib.contextmanager
    def on(s, c):
        """W.on(c) with the last pixel put right: the small step between solve and picture that real_door_flat.py measured in every frame"""
        W = _world(); d = s.off(c.T); keep = W.K; W.K = keep.copy(); W.K[W.runs[M.SRCF(c.T)], 1:3] += d / 4
        try:
            with W.on(c): yield s
        finally: W.K = keep
    def twigs(s, poly, z=.5, lo=.045, hi=1.2):
        """real things in front of the wall stay in front of the slab: how much of the light of the clean wall (and of the clean sky above it) still gets through, 0..1. poly = outline of the front (u, v)"""
        import giant_ink as G; C = {}
        def f(T, K, bx):
            k = (M.SRCF(T), round(K, 3))
            if C.get('k') != k:
                r = G._src(T)
                if r is None: return None
                im, S = r[3], r[2]; w = int(3840 * z); h = w * 9 // 16; a = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); S = cv2.resize(S, (w, h), interpolation=cv2.INTER_LINEAR); W = _world(); gy, gx = np.mgrid[0:h, 0:w]; v = M.VIEW(T); q, _ = W.src(T, s.at(*dense(poly, 10).T)); m = mask((w, h), [q], w / 3840.).astype(np.float32) / 255; t = s.tex.warp(T, w / 3840., (0, 0, w, h), s.o, s.x / s.s, s.up / s.s, s.n, src=True).astype(np.float32); ok = (m > .98) & (t.min(2) > 60); g = np.median(a[ok] / t[ok], 0) if ok.sum() > 500 else 1.; g = np.clip(g, .8, 1.25); cl_ = S * (1 - m[..., None]) + t * g * m[..., None]; l = np.float32((.35, .45, .2)); q = (a @ l + 6) / (cl_ @ l + 6); q = cv2.GaussianBlur(q, (0, 0), .8); C['r'] = np.clip(1 - (1 - q - lo) * hi, .1, 1).astype(np.float32); C['k'] = k; C['A'] = np.diag([K, K, 1.]) @ v @ np.diag([3840 / w, 3840 / w, 1.])
            x0, y0, x1, y1 = bx; A = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]]) @ C['A']; return cv2.warpAffine(C['r'], np.float32(A[:2]), (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1.)[..., None]
        s.front = f
class Door:
    def __init__(s, wall, poly, hinge='l', d=2., soft=1.6, cut='block'):
        global SEC
        s.w, s.P, s.d, s.soft = wall, np.asarray(poly, float), d, soft; P = s.P; a = P[:, 0] @ np.roll(P[:, 1], -1) - P[:, 1] @ np.roll(P[:, 0], -1); s.P = P if a > 0 else P[::-1]; P = s.P; (u0, v0), (u1, v1) = P.min(0), P.max(0); s.box = (u0, v0, u1, v1)
        h = dict(l=((u0, v0), (u0, v1)), r=((u1, v1), (u1, v0)), t=((u0, v1), (u1, v1)), b=((u1, v0), (u0, v0)))[hinge] if isinstance(hinge, str) else hinge; s.h = np.asarray(h, float); a = s.h[1] - s.h[0]; s.a2 = a / np.linalg.norm(a); s.e2 = np.array((s.a2[1], -s.a2[0]))      # along the hinge, from the hinge into the leaf
        if SEC is None: SEC = Tex(section(), 0., 48., 24.)
    def frame(s, th):
        """the leaf at angle th: fn(u, v, off) -> world, with .x .up .n .R"""
        w = s.w; A = s.a2[0] * w.x + s.a2[1] * w.up; E = s.e2[0] * w.x + s.e2[1] * w.up; c, q = math.cos(th), math.sin(th); E1 = E * c + w.n * q; N = w.n * c - E * q; O = w.at(*s.h[0]); X = s.a2[0] * A + s.e2[0] * E1; U = s.a2[1] * A + s.e2[1] * E1; h0 = s.h[0]
        def at(u, v, off=0.): u, v, off = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(off, float)); return O + ((u - h0[0])[..., None] * X + (v - h0[1])[..., None] * U + off[..., None] * N) * w.s
        at.x, at.up, at.n, at.R, at.o = X, U, N, np.stack([X, -N, U], 1), O - (h0[0] * X + h0[1] * U) * w.s; return at
    # ---- the hole
    def outline(s, T, off=0., n=10): return shape(T, s.w.at(*dense(s.P, n).T, off))[0]
    @contextlib.contextmanager
    def inside(s, c):
        keep, q = c.q, []; c.q = q; yield s; c.q = keep; T = c.T
        def f(im):
            h, w = im.shape[:2]; K = w / M.W; q_ = s.outline(T); bx = box([q_], K, w, h)
            if bx is None: return
            b = im.copy(); [g(b, *a) for g, a in q]; x0, y0, x1, y1 = bx; r_ = s.w.front(T, K, bx) if s.w.front is not None and w > M.LW else None
            if r_ is not None: b[y0:y1, x0:x1] = (b[y0:y1, x0:x1] * (.35 + .65 * r_) + im[y0:y1, x0:x1] * (.10 * (1 - r_))).clip(0, 255).astype(np.uint8)
            m = mask((x1 - x0, y1 - y0), [q_], K, (x0, y0)); m = cv2.GaussianBlur(m, (0, 0), max(.4, s.soft * K)).astype(np.float32) / 255; r = im[y0:y1, x0:x1]; r[:] = cv2.blendLinear(b[y0:y1, x0:x1], r, m, 1 - m)
        c._do(f)
    def room(s, c, deep=(20, 15, 12), near=(74, 68, 62), reach=.55):
        """the dark behind the hole: a little daylight falls in at the edge we look past, further in it is night"""
        T = c.T
        def f(im):
            h, w = im.shape[:2]; K = w / M.W; q = s.outline(T); bx = box([q], K, w, h)
            if bx is None: return
            x0, y0, x1, y1 = bx; im[y0:y1, x0:x1] = deep
        c._do(f)
    def _face(s, im, T, K, P3, tex, frame, tone, soft, alpha=1., wrap=False, grad=None, clip=None):
        """one flat face: outline P3 (world), picture tex on the plane frame = (o, x, up, n), tone = colour factors"""
        h, w = im.shape[:2]; q, y = shape(T, P3)
        if (y < .3).any(): return
        bx = box([q], K, w, h)
        if bx is None: return
        x0, y0, x1, y1 = bx; t = tex.warp(T, K, bx, *frame, wrap=wrap).astype(np.float32) * np.float32(tone); m = mask((x1 - x0, y1 - y0), [q], K, (x0, y0)).astype(np.float32) / 255
        if grad is not None: t *= grad(T, K, bx)[..., None]
        if clip is not None: m = np.minimum(m, mask((x1 - x0, y1 - y0), [clip], K, (x0, y0)).astype(np.float32) / 255)      # what lies behind the sill is not seen
        if soft * K > .35: m = cv2.GaussianBlur(m, (0, 0), soft * K)
        w_ = getattr(s, 'w', s)
        if w_.front is not None: r_ = w_.front(T, K, bx); t = t * r_ if r_ is not None else t
        r = im[y0:y1, x0:x1]; m = m * alpha; r[:] = (r * (1 - m[..., None]) + t.clip(0, 255) * m[..., None] + .5).astype(np.uint8)
    def _edges(s, T, at, hole, th=9.):
        """the cut faces that are seen: (corner points, plane, normal, length, from the hinge?)"""
        e = eye(T); o = []; n = len(s.P)
        for i in range(n):
            a, b = s.P[i], s.P[(i + 1) % n]; t = b - a; L = np.linalg.norm(t); t = t / L; m = np.array((t[1], -t[0])) * (-1 if hole else 1); N = m[0] * at.x + m[1] * at.up; A = at(*a)
            if (e - A) @ N <= 0 or not hole and (th < .03 or th < math.pi / 2 and max(abs((q - s.h[0]) @ s.e2) for q in (a, b)) < 1e-6): continue
            D_ = t[0] * at.x + t[1] * at.up; u = np.linspace(0, 1, 9)[:, None]; P3 = np.concatenate([at(*(a + (b - a) * u).T, 0.), at(*(a + (b - a) * u[::-1]).T, -s.d)]); k = s.w.s; o.append((P3, (A, at.n * -1 / (s.d * k), D_ / (s.course * k), N), N, L, float(np.linalg.norm(e - at(*((a + b) / 2), -s.d / 2)))))
        return sorted(o, key=lambda q: -q[4])
    course = 1.6
    def _tone(s, N): t = LUM(N) if LUM.__code__.co_argcount == 1 else LUM(N, s.w.n); return np.broadcast_to(np.float32(t), 3)
    def rim(s, c, dark=.62):
        """the thickness of the wall round the hole"""
        T = c.T; at = lambda u, v, off=0.: s.w.at(u, v, off); at.x, at.up, at.n = s.w.x, s.w.up, s.w.n
        def f(im):
            if im.shape[1] <= M.LW: return
            K = im.shape[1] / M.W
            for P3, fr, N, L, _ in s._edges(T, at, True): s._face(im, T, K, P3, SEC, fr2(fr), s._tone(N) * dark, .5, wrap=True, clip=s.outline(T))
        c._do(f)
    def leaf(s, c, th, outer=None, inner=None, back=.50, shade=None, ink=None):
        """the slab"""
        T = c.T; at = s.frame(th); e = eye(T); P0 = at(*s.P.mean(0)); front = (e - P0) @ at.n > 0; q2 = dense(s.P, 8)
        if not front and outer: outer(at)
        if front and inner: inner(at)
        def f(im):
            if im.shape[1] <= M.LW: return
            K = im.shape[1] / M.W
            for P3, fr, N, L, _ in s._edges(T, at, False, th): s._face(im, T, K, P3, SEC, fr2(fr), s._tone(N), s.soft, wrap=True)
            if front: s._face(im, T, K, at(*q2.T, 0.), s.w.tex, (at.o, at.x / s.w.s, at.up / s.w.s, at.n), s._tone(at.n), s.soft, grad=shade)
            elif ink is not None: q = shape(T, at(*q2.T, -s.d))[0]; cv2.fillPoly(im, [np.round(np.clip(q, -2e4, 2e4) * K * 16).astype(np.int32)], tuple(float(v) for v in ink), cv2.LINE_AA, 4)
            elif (e - at(*s.P.mean(0), -s.d)) @ at.n < 0: s._face(im, T, K, at(*q2.T, -s.d), s.w.tex, (at.o - at.n * s.d * s.w.s, at.x / s.w.s, at.up / s.w.s, at.n), s._tone(-at.n) * back, s.soft, grad=shade)
        c._do(f)
        if front and outer: outer(at)
        if not front and inner: inner(at)
        return at
def fr2(fr):
    """plane of a cut face for Tex.warp: axes may be scaled (u = depth in thicknesses, v = courses)"""
    o, x, up, n = fr; return o, x, up, n
