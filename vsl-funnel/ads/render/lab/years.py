"""Ten years pass in a real room while he goes on talking. The filmed picture stays the room; only its light is multiplied, never him.
A real high window lets a computed sun in: its patch wanders over the real wall, everything that stands on that wall throws its true shadow like the hand of a sundial, night has its own faint blue.
    import years as Y;  G = Y.Room(ref points ...)          the room solved from two vanishing points, metres, origin in the corner under the window
    G.px(s, t, h)                                            wall coordinates -> reference pixels (s along the wall toward us, t away from the wall, h up)
    Y.install(G, clock, ...)                                 takes over motion.compose: real picture + continued ceiling + light of clock(T) + ink + him
clock(T) -> days since the start (fraction = time of day, .25 sunrise, .5 noon, .75 sunset). The picture is exposed for a third of a second, so fast days melt into one glow instead of flickering.
How-to and numbers: years.md"""
import math, os, sys
import cv2, numpy as np
sys.path[:0] = [p for p in [os.path.dirname(os.path.abspath(__file__)) + '/../longform'] if p not in sys.path]
import motion as M
from motion import cl, ease, lerp
LF, F = M.LF, M.F; A = lambda *v: np.array(v[0] if len(v) == 1 else v, float); sst = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
class Room:
    def __init__(s, vpa, vpb, corner, ceil, pane, bar, depth=3.5, c=(1920., 1080.)):
        """vpa / vpb: vanishing points of the sun wall and of the window wall; corner: where the window ledge meets the sun wall; ceil: a point on the edge sun wall / ceiling; pane: lower left corner of the glass; bar: (x left, x right) of the mullion along the ledge line, both reference pixels"""
        s.c = A(c); s.vpa, s.vpb = A(vpa), A(vpb); s.f = math.sqrt(-((s.vpa - s.c) @ (s.vpb - s.c))); n = lambda v: v / np.linalg.norm(v); s.e1 = -n(A(*(s.vpa - s.c), s.f)); s.e2 = -n(A(*(s.vpb - s.c), s.f)); s.e3 = np.cross(s.e1, s.e2); s.e3 = s.e3 * -np.sign(s.e3[1]); s.E = np.stack([s.e1, s.e2, s.e3], 1); r = s.ray(corner); s.O = r * depth / r[2]
        q = s.hit(ceil, 1, 0.); s.sw, s.hc = q[0], q[2]; s.t0 = s.hit(pane, 0, s.sw)[1]; yb = lambda x: (lambda a, b: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))(s.px(0, .1, 0), s.px(0, 1.5, 0)); s.bar = [s.hit((x, yb(x)), 0, s.sw)[1] for x in bar]
    def ray(s, p): return A((p[0] - s.c[0]) / s.f, (p[1] - s.c[1]) / s.f, 1.)
    def px(s, *p):
        """(s, t, h) or N x 3 -> reference pixels"""
        q = np.asarray(p if len(p) == 3 and np.ndim(p[0]) == 0 else p[0], float); X = q @ s.E.T + s.O; z = np.maximum(X[..., 2:], .15); return X[..., :2] / z * s.f + s.c
    def k(s, *p): """reference pixels per metre at that place"""; return s.f / float((A(*p) @ s.E.T + s.O)[2])
    def hit(s, p, axis, v): """the point behind a pixel where coordinate `axis` (0 s, 1 t, 2 h) is v"""; r = s.E.T @ s.ray(p); o = s.E.T @ s.O; u = (v + o[axis]) / r[axis]; return r * u - o
# ---------------------------------------------------------------- the sun
NIGHT, DAWN, DAY = A(.235, .165, .115), A(.55, .62, .82), A(.875, .885, .895)      # BGR gain of the whole room
WARM, NOON = A(.30, .62, 1.0), A(.80, .90, .96)
def sun(d, season=0.):
    """day -> (ds, dt, dh) of the light, its colour gain, the room's gain, the sky's gain"""
    p = d % 1.; u = (p - .25) / .5; up = math.sin(math.pi * u) if 0 < u < 1 else -math.sin(math.pi * ((p - .75) % 1.) / .5); hi = float(sst(up / .45 + .08)); r = lerp(2.4, .80, cl(u) ** .8); e = .10 + (.50 + .22 * season) * max(0., up); day = float(sst(up / .42 + .42)); tw = math.exp(-((up - .02) / .24) ** 2)
    amb = NIGHT * (1 - day) + DAY * day; amb = amb * (1 - .55 * tw) + DAWN * (.55 * tw); col = (WARM * (1 - hi) + NOON * hi) * float(sst((up - .015) / .16)) * .60; sky = A(.27, .17, .12) * (1 - day) + A(1., 1., 1.) * day; sky = sky * (1 - .6 * tw) + A(.55, .72, 1.02) * .6 * tw; return A(r, -1., -e), col, amb, sky
def clockwork(keys, d0, stop=None):
    """keys [(T, days per second), ...] -> clock(T): the speed glides from key to key (evenly in its logarithm), the days are its sum. stop: [(T, time of day)]: at this moment the clock stands at that hour (the missing hours are hidden in the fastest stretch before it)"""
    n = 96; T0, T1 = keys[0][0], keys[-1][0]; t = np.linspace(T0, T1, int((T1 - T0) * n) + 1); lv = np.log([max(v, 1e-3) for _, v in keys]); v = np.zeros(len(t))
    for (a, _), (b, _), p, q in zip(keys, keys[1:], lv, lv[1:]): i = (t >= a) & (t <= b); u = (t[i] - a) / max(1e-6, b - a); v[i] = np.exp(p + (q - p) * u * u * (3 - 2 * u))
    last = T0
    for Ts, hour in stop or []:
        i = (t > last) & (t <= Ts); D = d0 + np.sum(v[t <= Ts]) / n; miss = (hour - D) % 1.; w = v[i] ** 2; v[i] += w / w.sum() * miss * n; last = Ts
    d = d0 + np.r_[0, np.cumsum(v[1:] + v[:-1]) / 2 / n]; return lambda T: float(np.interp(T, t, d) + min(0, T - T0) * keys[0][1])
class Light:
    """the light of one frame, averaged over the open shutter"""
    def __init__(s, G, clock, season=lambda d: math.sin(2 * math.pi * d / 365.), shutter=.33): s.G, s.clock, s.season, s.sh = G, clock, season, shutter; s.mood = lambda T: (0., 1., 1.); s._o = None; s.cuts = []
    def since(s, T): """when the shutter opened: never before a cut"""; return min(T, max([T - s.sh] + [x for x in s.cuts if x <= T + 1e-6]))
    def open(s, T):
        """0..1: how far the shutter is on its way to a whole day (it opens and closes softly, over about a third of a second)"""
        if s._o is None: import vert as V; t = np.arange(V.R['n'] + 1) / F; v = np.array([s.clock(x) - s.clock(s.since(x)) for x in t]); k = np.float32(v > .42); q = np.hanning(int(.52 * F) | 1); s._o = np.convolve(np.pad(k, len(q) // 2, 'edge'), q / q.sum(), 'valid')
        return float(sst(np.interp(T * F, np.arange(len(s._o)), s._o)))
    def map(s, T, *a, **k):
        o = s.open(T); x = s._map(T, 1, *a, **k) if o > .004 else None; y = s._map(T, 0, *a, **k) if o < .996 else None
        return x if y is None else y if x is None else tuple(p * o + q * (1 - o) for p, q in zip(x, y))
    def _map(s, T, whole, H, size, S=None, shelf=None, ghosts=(), delta=.15, wall=None):
        """gain picture (h, w, 3) for the room at this size; H: reference pixels -> this picture. S: silhouette 0..1 of everything standing `delta` in front of the wall. ghosts: [(polygon list in (s, t, h))] throw a shadow only"""
        w, h = size; d1 = s.clock(T); d0 = s.clock(s.since(T)); span = d1 - d0; span = max(1., span) if whole else min(.45, span);      # as soon as days get too short to follow, the shutter stays open for a whole one: no flicker
        n = 1 if span < .004 else int(np.clip(math.ceil(span * 26), 4, 26)); pr = lambda P: cv2.perspectiveTransform(np.float32(s.G.px(P))[None], H)[0]
        if whole: span = max(1., round(span)); ds = d1 - (np.arange(n) + .5) / n * 1. ; se = [s.season(d1 - span * (k + .5) / n) for k in range(n)]      # many days: every hour of the day once
        else: ds = d1 - (np.arange(n) + .5) / n * span; se = [s.season(d) for d in ds]
        amb = np.zeros(3); sky = np.zeros(3); acc = np.zeros((h, w, 3), np.float32); G = s.G; tt = [(G.t0, G.bar[0]), (G.bar[1], 2.9)]; Q = [(-.2, 0, -1.6), (2.4, 0, -1.6), (2.4, 0, 1.), (-.2, 0, 1.)]
        high, gs, ga = s.mood(T); many = float(whole); br = math.sin(2 * math.pi * 1.45 * T); gs *= 1 + 1.5 * many; tint = 1 + many * (.24 + .10 * br * A(.55, .95, 1.25) - .05 * A(-1., 0., 1.) * -br)      # days that melt together: an open shutter gathers light, and it breathes from winter to summer
        go = [(d, sn, 1.) for d, sn in zip(ds, se)] + ([((.27 + .46 * ((T * 1.9) % 1.)) + math.floor(d1), 0., n * .42)] if whole else [])      # inside the blur one sun keeps running, so the shadows still sweep
        for d, sn, ex in go:
            v, col, a, k = sun(d, sn); col = col * gs * (ex if ex != 1. else 1. if not whole else .62); a = a * ga * tint
            if ex == 1.: amb += a / n; sky += k / n * (1.22 if whole else 1.)
            else: col = col / 2.5
            if col.max() < .01: continue
            m = np.zeros((h, w), np.uint8); r, _, e = v; e = -e
            for a_, b_ in tt: P = A([(G.sw + t * r, 0, z - t * e) for t, z in ((a_, 0.02), (b_, 0.02), (b_, G.hc * .93 + high), (a_, G.hc * .93 + high))]); cv2.fillPoly(m, [np.int32(pr(P) * 16)], 255, cv2.LINE_AA, 4)
            m = m.astype(np.float32) / 255
            if S is not None: q = A(Q); B = cv2.getPerspectiveTransform(pr(q), pr(q + A(-r * delta, delta, e * delta))); m *= 1 - cv2.warpPerspective(S, B, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
            if shelf is not None:
                s0, s1, z0, z1, dp = shelf; P = np.concatenate([A([(x, 0, z), (x + r * dp, 0, z - e * dp)]) for x in (s0, s1) for z in (z0, z1)]); sm = np.zeros((h, w), np.uint8); cv2.fillPoly(sm, [np.int32(cv2.convexHull(pr(P))[:, 0] * 16)], 255, cv2.LINE_AA, 4); m *= 1 - sm.astype(np.float32) / 255
            for polys in ghosts:                                             # something outside, on the sill: polygons with their own t
                gm = np.zeros((h, w), np.uint8); [cv2.fillPoly(gm, [np.int32(pr(A([(x + t * r, 0, z - t * e) for x, t, z in P])) * 16)], 255, cv2.LINE_AA, 4) for P in polys]; m *= 1 - cv2.GaussianBlur(gm, (0, 0), w / 540 * 1.6).astype(np.float32) / 255
            acc += m[..., None] * np.float32(col / n)
        acc = cv2.GaussianBlur(acc, (0, 0), w / 540 * (1.3 if n == 1 else 2.2)); acc = acc if wall is None else acc * wall[..., None]
        bounce = acc.mean((0, 1)) * .5; return acc + np.float32(amb + bounce), sky, amb
# ---------------------------------------------------------------- the picture
STATE = {}
def solve(W, N, G, ref, step=4):
    """the stand's head turns after him: how the camera was turned in every 4th frame, from the room's own details (three angles, he is masked) -> years_W.npz"""
    import pv; from scipy.optimize import least_squares; sift = cv2.SIFT_create(3000, contrastThreshold=.008); bf = cv2.BFMatcher(); total = __import__('json').load(open(LF + '/story.json'))['total']; Kq = A([[G.f / 4, 0, G.c[0] / 4], [0, G.f / 4, G.c[1] / 4], [0, 0, 1]]); Ki = np.linalg.inv(Kq)
    def feat(im, a): g = cv2.createCLAHE(3., (8, 8)).apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); return sift.detectAndCompute(g, np.uint8(cv2.dilate(np.uint8(a > .05), np.ones((13, 13), np.uint8)) == 0) * 255)
    r0 = next(iter(pv.frames(ref / F, 1))); kr, dr = feat(r0[1], r0[2]); o = []; fs = list(range(0, total, step)); fs = fs[len(fs) * W // N:len(fs) * (W + 1) // N]; x0 = np.zeros(3)
    for f in fs:
        _, im, m = next(iter(pv.frames(f / F, 1))); k, d = feat(im, m); g = [p for p, q in bf.knnMatch(d, dr, k=2) if p.distance < .8 * q.distance] if d is not None and len(k) > 12 else []
        if len(g) < 12: o.append((f, *[np.nan] * 4)); continue
        a, b = np.float32([k[z.queryIdx].pt for z in g]), np.float32([kr[z.trainIdx].pt for z in g]); X, i = cv2.findHomography(a, b, cv2.USAC_MAGSAC, 2.5)
        if X is None or i.sum() < 10: o.append((f, *[np.nan] * 4)); continue
        i = i.ravel() > 0; a, b = a[i], b[i]; h = np.c_[a, np.ones(len(a))] @ Ki.T
        def e(v): q = h @ cv2.Rodrigues(np.float64(v))[0].T @ Kq.T; return (q[:, :2] / q[:, 2:] - b).ravel()
        z = least_squares(e, x0, loss='soft_l1', f_scale=.5); o.append((f, *z.x, float(np.median(np.abs(z.fun)))))
    np.savez(f'{LF}/room/years_{W}.npz', o=np.array(o)); print(W, len(o), 'frames, median error', np.nanmedian(np.array(o)[:, 4]), flush=True)
def turns():
    """source pixels of frame f -> reference pixels, as a turn of the camera"""
    if 'V' not in STATE:
        import glob, json; p = sorted(glob.glob(LF + '/room/years_*.npz'))
        if not p: STATE['V'] = None; return None
        from scipy.signal import savgol_filter; from scipy.ndimage import median_filter; o = np.concatenate([np.load(x)['o'] for x in p]); o = o[np.argsort(o[:, 0])]; st = json.load(open(LF + '/story.json')); v = np.zeros((st['total'], 3))
        for a, b, d in st['src']:
            a, b = a + d, b + d; k = (o[:, 0] >= a) & (o[:, 0] < b) & np.isfinite(o[:, 1]) & (o[:, 4] < 1.2)
            for j in range(3): y = np.interp(np.arange(a, b), o[k, 0], median_filter(o[k, 1 + j], 3, mode='nearest')); v[a:b, j] = savgol_filter(y, 13, 2) if b - a > 13 else y
        STATE['V'] = v
    return STATE['V']
def turn(T):
    G = CFG['G']; v = turns(); f = int(M.SRCF(T))
    if v is None: return np.eye(3)
    K = A([[G.f, 0, G.c[0]], [0, G.f, G.c[1]], [0, 0, 1]]); H = K @ cv2.Rodrigues(np.float64(v[min(f, len(v) - 1)]))[0] @ np.linalg.inv(K); return H / H[2, 2]
def place(T):
    """reference pixels -> canvas pixels (3840 high) at this moment"""
    return M.VIEW(T) @ np.linalg.inv(turn(T))
def locked(T, s, left, bottom=2125.):
    """source pixels -> canvas pixels so that the room itself stands still (the turning of the camera is taken out): s canvas pixels per reference pixel, `left` the reference column at the frame's left edge"""
    H = turn(T); r = A([(left + x * 1600, y) for x in (0, .25, .5, .75, 1.) for y in (60, 350, 700, 1100)]); q = cv2.perspectiveTransform(r[None], np.linalg.inv(H))[0]; X = cv2.estimateAffinePartial2D(q, r, method=cv2.LMEDS)[0] if False else fit(q, r); return A([[s, 0, -left * s], [0, s, 3840 - bottom * s], [0, 0, 1.]]) @ X
def fit(a, b):
    """best similarity a -> b"""
    ma, mb = a.mean(0), b.mean(0); x, y = a - ma, b - mb; d = (x * x).sum(); c = (x * y).sum() / d; k = (x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]).sum() / d; R_ = A([[c, -k], [k, c]]); return np.vstack([np.c_[R_, mb - R_ @ ma], [0, 0, 1]])
def above(bg, V, H, G, split=2205.):
    """the room goes on above the picture: wall, ceiling and window frame are continued along their true lines from the picture's own top rows. bg is changed in place; V: source -> bg, H: reference -> bg"""
    h, w = bg.shape[:2]; k = float(np.hypot(V[0, 0], V[1, 0])); L_, R_ = (np.linalg.inv(V) @ (x, V[1, 2], 1) for x in (-8, w + 8)); y0 = max((V @ (q[0], 10, 1))[1] for q in (L_, R_)); n = int(math.ceil(y0)) + 2
    if n <= 1: return bg
    n = min(n, h); xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(n, dtype=np.float32)); Vi = np.linalg.inv(V); sy = Vi[1, 0] * xx + Vi[1, 1] * yy + Vi[1, 2]; Hi = np.linalg.inv(H); zz = Hi[2, 0] * xx + Hi[2, 1] * yy + Hi[2, 2]; rx, ry = (((Hi[i, 0] * xx + Hi[i, 1] * yy + Hi[i, 2]) / zz).astype(np.float32) for i in (0, 1))
    N = w; xs = np.linspace(L_[0], R_[0], N); seam = np.zeros((N, 3), np.float32)                                # the picture's top rows, read along its own (slightly tilted) edge
    for r in (5, 9, 13): q = V[:2, :2] @ np.stack([xs, np.full(N, float(r))]) + V[:2, 2:]; seam += cv2.remap(bg, np.float32(q[0].clip(0, w - 1))[None], np.float32(q[1])[None], cv2.INTER_LINEAR)[0].astype(np.float32) / 3
    a_, b_ = (lambda q: (q / q[:, 2:])[:, :2])((Hi @ V @ np.stack([[L_[0], 8, 1], [R_[0], 8, 1]], 1).astype(float)).T); d = b_ - a_; nn = A(-d[1], d[0]); c0 = nn @ a_; par = lambda X, Y_: (((X - a_[0]) * d[0] + (Y_ - a_[1]) * d[1]) / (d @ d) * (N - 1)).clip(0, N - 1).astype(np.float32); take = lambda src, u: cv2.remap(np.repeat(src[None], 3, 0), u, np.ones_like(u), cv2.INTER_LINEAR)
    e = G.px(A([(G.sw, 0, G.hc), (3., 0, G.hc)])); edge = e[0][1] + (rx - e[0][0]) * (e[1][1] - e[0][1]) / (e[1][0] - e[0][0]); ce = 1 / (1 + np.exp(np.clip((ry - edge) / 5., -30, 30)))      # 1 = ceiling
    wx = np.minimum(rx, split - 60.); wall = take(cv2.GaussianBlur(seam[None], (0, 0), max(1., w / 40))[0], par(wx, a_[1] + (wx - a_[0]) * d[1] / d[0])) * (1 - .05 * np.exp(-np.abs(ry - edge) / 60.))[..., None]
    vx, vy = G.vpb; lam = (c0 - nn[0] * rx - nn[1] * ry) / (nn[0] * (vx - rx) + nn[1] * (vy - ry)); X, Y_ = rx + lam * (vx - rx), ry + lam * (vy - ry); lim = split + 60.; Xc = np.maximum(X, lim); c = take(seam, par(Xc, a_[1] + (Xc - a_[0]) * d[1] / d[0])) * (1 - .10 * np.clip((lim - X) / 900., 0, 1) - .03 * np.clip(-ry / 700., 0, 1))[..., None]
    o = wall * (1 - ce[..., None]) + c * ce[..., None]; o += np.random.default_rng(3).normal(0, .8, (n, w, 1)); t = np.clip((9 - sy) / 7., 0, 1)[..., None]; bg[:n] = (o * t + bg[:n] * (1 - t)).clip(0, 255).astype(np.uint8); return bg
def glass(G, H, size):
    """the panes, 0..1, at this size"""
    m = np.zeros((size[1], size[0]), np.uint8)
    l0, l1 = G.px(0, 0, 0), G.px(0, 1.5, 0)
    for a, b in ((G.t0, G.bar[0]), (G.bar[1], 3.4)): P = G.px(A([(G.sw, a, 0), (G.sw, b, 0), (G.sw, b, G.hc * .86), (G.sw, a, G.hc * .86)])); P[:2, 1] = l0[1] + (P[:2, 0] - l0[0]) * (l1[1] - l0[1]) / (l1[0] - l0[0]); cv2.fillPoly(m, [np.int32(cv2.perspectiveTransform(np.float32(P)[None], H)[0] * 16)], 255, cv2.LINE_AA, 4)      # the ledge in front hides the sill
    return m.astype(np.float32) / 255
CFG = {}
def install(G, clock, mix, cast=None, shelf=None, ghosts=lambda T: (), wall=None, delta=.15, night=None, season=None):
    """CFG['light'].mood = T -> (how much taller the window counts, sun gain, room gain) for one special hour. clock(T): days. mix(T) 0..1: how much of the computed light is on (0 = the untouched picture). cast(c): draws everything that stands on the shelf (its silhouette becomes the shadow); shelf = (s0, s1, h low, h high, depth)"""
    CFG.update(G=G, clock=clock, mix=mix, cast=cast, shelf=shelf, ghosts=ghosts, wall=wall, delta=delta, light=Light(G, clock, **({} if season is None else dict(season=season))))
    if 'old' not in CFG: CFG['old'] = M.compose; CFG['lit'] = M.lit
    M.compose = compose; M.lit = lambda t: min(.99, max(CFG["lit"](t), dark(t)))      # (from .996 on the bench drops the untouched picture)
def dark(T):
    """0 day .. 1 night, for the edge of his hair"""
    c = CFG['mix'](T)
    if c < .01: return 0.
    v = [float(sun(CFG['clock'](T - x))[2].mean()) for x in (0, .11, .22, .33)]; return c * float(np.clip((.80 - np.mean(v)) / .62, 0, 1))
KEY = (255, 0, 255)
def silhouette(T, H4, size, f=None):
    """everything the reel draws on the wall as one flat shape 0..1 (it is drawn once more, small, on a colour the pen never uses)"""
    K = size[1] / 3840; im = np.empty((size[1], size[0], 3), np.uint8); im[:] = KEY; c = M.Canvas(im, T, K, int(T * 4) % 3); c.shadow = True; (f or CFG['cast'])(c); d = np.abs(im.astype(np.int16) - np.int16(KEY)).max(2); return np.clip(d.astype(np.float32) / 90, 0, 1)
def compose(im, m, T, K, raw=None):
    """one finished frame (same contract as motion.compose), without the dark set: the real picture in another light, ink on it, him untouched in front"""
    h, w = im.shape[:2]; G = CFG['G']; busy = M.VERT and M.WIDE(T) > 0 or any(s['t0'] <= T <= s['t1'] + .45 for s in M.SHOTS); a = CFG['mix'](T)
    if not busy or m is None: return im
    bg = (im if raw is None else raw).copy(); D = np.diag([K, K, 1.]); V = D @ M.VIEW(T); H = D @ place(T); above(bg, V, H, G); lw, lh = 540, 960; L = np.diag([lw / w, lh / h, 1.]) @ H; cx = CFG
    S = silhouette(T, None, (lw, lh)) * max([ease((T - s['t0'] + .03) / .34) for s in M.SHOTS if s['t0'] <= T <= s['t1']] or [0.]) if cx['cast'] else None      # shadows come with the ink, not before it
    if a > .003:
        wm = np.zeros((lh, lw), np.uint8); P = cv2.perspectiveTransform(np.float32(cx['wall'])[None], L)[0]; cv2.fillPoly(wm, [np.int32(P * 16)], 255, cv2.LINE_AA, 4); wm = cv2.GaussianBlur(wm, (0, 0), 1.2).astype(np.float32) / 255; g, sky, amb = cx['light'].map(T, L, (lw, lh), S, cx['shelf'], cx['ghosts'](T), cx['delta'], wm); pane = glass(G, L, (lw, lh))[..., None]; g = g * (1 - pane) + np.float32(sky) * pane
        g = 1 + (g - 1) * a if a < 1 else g
    else: g = np.ones((lh, lw, 3), np.float32)
    if S is not None:                                                      # the soft shadow of a bright room: always there, or the drawings would float
        q = cv2.warpAffine(S, np.float32([[1, 0, -5], [0, 1, 11]]), (lw, lh)); q = cv2.GaussianBlur(q, (0, 0), 9) * .30 + cv2.GaussianBlur(S, (0, 0), 3) * .16; g = g * (1 - q * (wm if a > .003 else 1.))[..., None]
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); x = bg.astype(np.float32) * g; hi = np.maximum(x - 225, 0); bg = np.where(x > 225, 225 + 30 * (1 - np.exp(-hi / 30)), x).clip(0, 255).astype(np.uint8) if a > .003 else x.clip(0, 255).astype(np.uint8)
    cx['bg'] = bg; cu = cx['light'].cuts; lo, hi_ = max([x for x in cu if x <= T + 1e-6] or [-9.]), min([x for x in cu if x > T + 1e-6] or [1e9]) - 1e-3; safe = lambda x: min(hi_, max(lo, x))      # the open shutter never sees over a cut
    ma, mb = (np.uint8(M._small(safe(T + d / F)).max(2) > 60) for d in (-.25, .25)); fast = (mb & (1 - cv2.dilate(ma, np.ones((3, 3), np.uint8)))).sum() / max(60, mb.sum()); TS = [safe(T + ((k + .5) / 6 - .5) * .5 / F) for k in range(6)] if fast > .05 else None
    later = M.draw(bg, T, K, TS); im = cv2.blendLinear(im, bg, m, 1 - m); M.over(im, later); return im
if __name__ == '__main__':
    W_, N_ = map(int, sys.argv[2].split('/')); import importlib.util as iu; g = eval(open(os.path.dirname(os.path.abspath(__file__)) + '/../reels_motion/r_' + sys.argv[3] + '.py').read().split('G = Y.')[1].split('\n')[0]); solve(W_, N_, g, int(sys.argv[4]))     # python3 years.py track W/N REEL REFFRAME
