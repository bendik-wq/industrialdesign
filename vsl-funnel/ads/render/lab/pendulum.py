"""A row of metronomes on one board that really fall in and out of step, and every arm writes its own history: chalk at the tip, paper running upward.
In step = a curtain of parallel waves. Out of step = the waves tangle, and because the past stands above the present, ONE still shows before and after. A stop is a straight line, a leaver is a line that ends.
    import pendulum as P
    sim = P.bake('name', spec)            physics once (some seconds), cached in $LF/sims. spec: see bake()
    st = P.Stage(o, k)                    where the board stands; every drawing below takes it
    P.board(c, st, ...); P.lines(c, st, ...); P.metronome(c, st, x, th, ...)
Physics: every metronome is a van der Pol oscillator (that is what an escapement does: Pantaleone, Am. J. Phys. 70, 2002) with its own natural beat. They feel each other through the board, and they can bump arms.
A disturbed one is nervous: it ticks faster and wider for a while, and nerves travel to its neighbours. Nobody is keyframed, only the one hero arm is directed (swing())."""
import contextlib, hashlib, json, math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform',) if p not in sys.path]
import motion as M
from motion import WH, GRN, RED, CARD, cl, lerp, ease, mix
sn, cs, pi = math.sin, math.cos, math.pi; LF = os.environ.get('LF', '.'); HZ = 96
# ------------------------------------------------------------------ the hero arm: directed like an actor, moving like a pendulum
def swing(t, K):
    """angle (or any value) through its turning points K = [(time, value), ...]: half a cosine between two turning points is exactly what a swinging weight does. Two equal ones in a row = it waits"""
    if t <= K[0][0]: return float(K[0][1])
    for (a, p), (b, q) in zip(K, K[1:]):
        if t < b: return p + (q - p) * (1 - cs(pi * (t - a) / (b - a))) / 2
    return float(K[-1][1])
def track(K, t0, t1, f=1.): return np.array([swing(t0 + i / HZ, K) for i in range(int((t1 - t0) * HZ) + 2)]) * f
# ------------------------------------------------------------------ the crowd
KINDS = [(1.7, .8), (.8, 1.9), (2.3, .45), (1.25, 1.6), (.9, .10), (1.45, 1.25), (2.0, .7), (.7, 1.5)]      # how people take it at full nerves: (beat x, swing x). One rushes, one overdoes it, one trembles, one freezes
def bake(name, s, hz=192):
    """s = dict(t0=, t1= seconds, X=(n, N) places on the board at HZ (they may be shoved: the shove swings their arms), L=arm, hp=pivot height, P=period of a calm one, A=calm swing (rad), seed=,
         hero=dict(x=, L=, hp=, th=(n,))                      (L and hp may be (n,) too) the directed arm: the crowd's arms cannot pass through it
         K=[(t, coupling)], nerve=[(t, contagion)], calm=[(t, recovery)]     schedules, straight between the points
         look=[(t0, t1, angle)]                               all stop and lean towards the hero, the near ones first, and go on together at t1
         stop={i: t}, act=[(i, t0, t1, angle)], kinds=[(beat, swing)], push=(n,) sideways jolt of the whole board (rad/s2), hit=[(t, i or None, kick)])
    -> dict(t0, th (n, N), nerve (n, N))"""
    enc = lambda a: np.round(np.asarray(a, float), 3).tolist(); k = hashlib.md5(json.dumps(s, sort_keys=True, default=enc).encode()).hexdigest()[:10]; f = f'{LF}/sims/pend_{name}_{k}.npz'
    if os.path.exists(f): d = np.load(f); return {q: d[q] for q in d.files}
    g = np.random.default_rng(s.get('seed', 1)); XX = np.asarray(s['X'], float); N = XX.shape[1]; L, hp, t0 = s['L'], s['hp'], s['t0']; w0 = 2 * pi / s['P']; A = s['A']; dt = 1 / hz; n = int((s['t1'] - t0) * hz); H = s.get('hero'); own = g.uniform(-1, 1, N); own -= own.mean(); odd, wide = (np.array(q, float) for q in zip(*[s.get('kinds', KINDS)[i % len(s.get('kinds', KINDS))] for i in range(N)]))
    AX = np.gradient(np.gradient(XX, axis=0), axis=0) * HZ * HZ; AX = np.stack([np.convolve(q, np.hanning(9) / np.hanning(9).sum(), 'same') for q in AX.T], 1); order = np.argsort(XX[0]); inv = np.argsort(order); tl = np.array([[abs(inv[i] - inv[j]) == 1 for j in range(N)] for i in range(N)], float); deg = np.maximum(tl.sum(1), 1)
    th = np.full(N, A * .98); om = np.zeros(N); nv = np.zeros(N); nz = np.zeros(N); G_ = g.normal(0, 1, (n, N)) * 7. * math.sqrt(dt / 192); O, NV = [], []; tt = t0 + np.arange(n) * dt; S_ = {k_: np.interp(tt, *zip(*s[k_])) if s.get(k_) else np.zeros(n) for k_ in ('K', 'nerve', 'calm', 'hurt')}; hits = sorted(s.get('hit', []), key=lambda q: q[0]); stop = {int(i): v for i, v in s.get('stop', {}).items()}
    for q in range(n):
        t = t0 + q * dt; j = min(len(XX) - 1, int((t - t0) * HZ)); X = XX[j]
        if q % (hz // HZ) == 0: O.append(th.copy()); NV.append(nv.copy())
        K = S_['K'][q]; w = w0 * (1 + .015 * own + nv * (odd - 1)); a = np.maximum(.02, A * (1 + nv * (wide - 1))) / 2; nz += -nz * 3 * dt + G_[q]
        acc = -w * w * np.sin(th) - 1.1 * w0 * np.minimum((th / a) ** 2 - 1, 7) * om + K * w0 * (tl @ om - deg * om) + K * .5 * w0 * w0 * (tl @ th - deg * th) + nv * nz * 90. - np.clip(AX[j] / L, -60, 60) * np.cos(th)
        if s.get('push') is not None: acc = acc + float(s['push'][min(len(s['push']) - 1, j)]) * np.cos(th)
        tip = X + L * np.sin(th); d = np.diff(tip[order]) - s.get('gap', .34); c = np.minimum(0, d)                              # arms that meet push each other away, and it makes them nervous
        if (c < 0).any(): acc[order[:-1]] += c * 320; acc[order[1:]] -= c * 320; b = np.nonzero(c < 0)[0]; nv[order[b]] = np.minimum(1, nv[order[b]] + 3.6 * dt); nv[order[b + 1]] = np.minimum(1, nv[order[b + 1]] + 3.6 * dt)
        if H:
            a_, HL, Hh = (float(v[min(len(v) - 1, j)]) if np.ndim(v) else v for v in (H['th'], H['L'], H['hp'])); z = hp + L * np.cos(th); xa = H['x'] + (z - Hh) * math.tan(max(-1.35, min(1.35, a_))); side = np.sign(X - H['x']); on = (z < Hh + HL * cs(a_) + .1) & (np.sign(a_) == side); gap = (tip - xa) * side - .22; k = (gap < 0) & on
            acc = acc - np.where(k, np.maximum(gap, -.6) * 520 * side, 0) - np.where(k, 6 * om, 0); nv = np.where(k, np.minimum(1, nv + dt * 9 * S_['hurt'][q]), nv)
        nv = np.clip(nv + dt * (S_['nerve'][q] * np.maximum(0, (tl @ nv) / deg - .12) * (1 - nv) - S_['calm'][q] * nv), 0, 1)
        while hits and hits[0][0] <= t: _, i, v = hits.pop(0); om = om + (v if i is None else np.where(np.arange(N) == i, v, 0))
        for u0, u1, an in s.get('look', []):
            if u0 <= t <= u1 + s['P'] / 2:
                side = np.sign(X); near = np.argsort(np.argsort(np.abs(X))) // 2; e = np.clip((t - u0 - .06 * near) / .14, 0, 1) * (t < u1 + (side < 0) * s['P'] / 2)      # (the left half joins half a beat later: then all are in step again)
                acc = acc * (1 - e) + e * (-170 * (th + side * an * (1 - .05 * near)) - 21 * om)
        for i, u0, u1, an in s.get('act', []):                              # one of them does something on purpose
            if u0 <= t < u1: e = min(1, (t - u0) / .12); acc[i] = acc[i] * (1 - e) + e * (-130 * (th[i] - an) - 17 * om[i])
        for i, ts in stop.items():
            if t > ts: acc[i] = -45 * th[i] - 5.5 * om[i]
        om = om + acc * dt; th = th + om * dt
    assert np.isfinite(O[-1]).all(), 'the physics blew up'; d = dict(t0=t0, th=np.array(O, np.float32), nerve=np.array(NV, np.float32)); os.makedirs(LF + '/sims', exist_ok=True); tmp = f'{f}.{os.getpid()}.npz'; np.savez_compressed(tmp, **d); os.replace(tmp, f); return d
# ------------------------------------------------------------------ where the board stands
class Stage:
    """board coordinates (x right, y back, z up from the top of the board, in units) -> canvas pixels. o = the room point of its middle, k = size, x = which place of the board stands in the middle, A = 2x3 matrix on canvas pixels (nailed to a moving picture)"""
    def __init__(s, o=(0, 0, -1.9), k=1., x=0., A=None): s.o, s.k, s.x, s.A = np.asarray(o, float), k, x, A
    def __call__(s, P): return (np.asarray(P, float).reshape(-1, 3) - (s.x, 0, 0)) * s.k + s.o
    def px(s, c, P): q = c.px(s(P)); return q if s.A is None else q @ s.A[:, :2].T + s.A[:, 2]
    def g(s, c): return c.scale(s.o) * s.k * (1. if s.A is None else float(np.hypot(s.A[0, 0], s.A[1, 0])))
def dim(col, a): return tuple(float(v * a + p * (1 - a)) for v, p in zip(col, (10, 8, 6)))
# ------------------------------------------------------------------ drawing
def metronome(c, st, x, th, k=1., col=WH, L=1.7, hp=.2, w=11, a=1., tilt=0., z=0., y=0., wcol=None, body=(.47, .21, 1.05), wt=(.66, .175, .10, .27), side=False, marks=0, p=1.):
    """one metronome standing at x on the board, arm at angle th (0 = upright, + = right). k = its size, tilt = the whole thing tips over its corner (rad, + = right), z = lifted, a = how bright, p = how much of it the pen has drawn, side = its flank too. -> tip (board)"""
    b, t, h = (v * k for v in body); L, hp = L * k, hp * k; dp = .34 * k; C = dim(col, a); S = lambda P: st.px(c, P); g = st.g(c); pw = lambda v: v * max(.3, min(2.6, g * (.55 + .45 * k)))
    ct, sn_ = cs(-tilt), sn(-tilt); px = b * (1 if tilt > 0 else -1)
    def F(P): P = np.asarray(P, float).reshape(-1, 3); u, w_ = P[:, 0] - px, P[:, 2]; return np.stack([x + px + u * ct - w_ * sn_, y + P[:, 1], z + u * sn_ + w_ * ct], 1)         # local (right, back, up) -> board, tipped over its corner
    f = S(F([(-b, 0, 0), (-t, 0, h), (t, 0, h), (b, 0, 0)])); r = S(F([(-b * .92, dp, 0), (-t, dp * .6, h), (t, dp * .6, h), (b * .92, dp, 0)]))
    if f[:, 0].max() < -300 or f[:, 0].min() > M.W + 300: return F([(sn(th) * L, 0, hp + cs(th) * L)])[0]
    if p > .5: c.fill(f)
    if side:                                                                # the flank that looks at the lens
        for q in ((0, 1), (3, 2)):
            s_ = np.array([f[q[0]], f[q[1]], r[q[1]], r[q[0]]]); ar = sum(s_[i - 1][0] * s_[i][1] - s_[i][0] * s_[i - 1][1] for i in range(4)); ar = ar if q[0] == 0 else -ar
            if ar < -30: p > .5 and c.fill(s_, (13, 11, 9)); c.pen([s_[1], s_[2]], C, pw(w * .7), cl(p * 3 - 1.6), 3); c.pen([s_[2], s_[3]], C, pw(w * .7), cl(p * 3 - 1.7), 4)
    sd = int(abs(x) * 37) % 50
    for i, (m, n_) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))): c.pen([f[m], f[n_]], C, pw(w), cl(p * 4.2 - i * .55), sd + i)
    q = lambda u, v: F([(u * (b + (t - b) * v / h), -.01, v)]); band = h * .2; c.pen(np.r_[S(q(-1, band)), S(q(1, band))], C, pw(w * .7), cl(p * 4.2 - 2.1), sd + 5)
    if marks and p > .8:                                                    # the scale on its face
        for i in range(marks): v = h * (.34 + .56 * i / max(1, marks - 1)); c.pen(np.r_[S(F([(-.07 * k, -.01, v)])), S(F([(.07 * k, -.01, v)]))], dim(col, a * .55), pw(w * .5), 1, sd + 9 + i)
    d, n_ = np.array((sn(th), cs(th))), np.array((cs(th), -sn(th))); at = lambda l, o=0.: (d[0] * l + n_[0] * o, -.05 * k, hp + d[1] * l + n_[1] * o)
    e = cl(p * 4.2 - 3.1); arm = S(F([at(-.02 * k), at(L * .5), at(L)])); c.pen(arm, C, pw(w * 1.05), e, sd + 7, wob=.25)
    if e > .8:
        v, u0, u1, h_ = wt; v = v * L; q = S(F([at(v - h_ * k / 2, -u1 * k), at(v + h_ * k / 2, -u0 * k), at(v + h_ * k / 2, u0 * k), at(v - h_ * k / 2, u1 * k)])); W_ = dim(wcol or col, a); c.fill(q, W_); c.outline(q, W_, pw(w * .55), 1, sd + 11)
        c._do(lambda im, o=S(F([at(0)]))[0]: cv2.circle(im, (int(o[0] * c.K * 16), int(o[1] * c.K * 16)), max(1, int(pw(w * .8) * c.K * 16)), C, -1, cv2.LINE_AA, 4))
    return F([at(L)])[0]
def tip(x, th, k=1., L=1.7, hp=.2, b=.47, tilt=0., z=0.):
    """where the chalk of a metronome is (arrays welcome) -> x, z on the board"""
    u, w, px = np.sin(th) * L * k, (hp + L * np.cos(th)) * k, b * k * np.where(np.asarray(tilt) > 0, 1, -1); ct, s_ = np.cos(tilt), -np.sin(tilt); return x + px + (u - px) * ct - w * s_, z + (u - px) * s_ + w * ct
def board(c, st, x0=-9., x1=9., th=.3, col=WH, w=12, a=1., give=None):
    """the one thing they all stand on. give(x) = how far it bends there (up is +)"""
    xs = np.linspace(x0, x1, 2 if give is None else 61); g_ = np.zeros(len(xs)) if give is None else np.array([give(x) for x in xs]); t = st.px(c, np.c_[xs, np.full(len(xs), -.3), g_]); u = st.px(c, np.c_[xs, np.full(len(xs), -.3), g_ - th]); c.fill(np.r_[t, u[::-1]]); C = dim(col, a); g = st.g(c)
    c.pen(t, C, w * g, 1, 71); c.pen(u, C, w * g * .8, 1, 72); c.pen([t[0], u[0]], C, w * g * .8, 1, 73); c.pen([t[-1], u[-1]], C, w * g * .8, 1, 74)
def lines(c, st, X, Z, t, v=1.5, top=8., col=WH, w=8., a=1., on=None, fade=(.6, 1.), step=2, relax=0., zt=0., rim=0., now=None):
    """what the tips have written: X, Z = (n, N) tip places on the board at HZ, t = seconds since the first row. The paper runs up at v units a second, everything above `top` is gone. on = (n, N) pen down?
    a, w may be one per arm. relax, zt = a wide arm dips at its turning points: within `relax` seconds its line is pulled straight to a clean wave as if written at height zt. fade = from where to where (share of the height) a line melts into the dark. rim = dark edge that lifts it off the lines behind"""
    n, N = X.shape; now = t * HZ; m = int((top + 1) / v * HZ / step); i0 = math.floor(now / step) * step; idx = np.r_[now, i0 - np.arange(0, m) * step]; idx = idx[idx >= 0]; age = (now - idx) / HZ
    if len(idx) < 3: return
    j = np.minimum(n - 2, idx.astype(int)); u = (idx - j).clip(0, 1); B = lambda q, i: q[j, i] * (1 - u) + q[j + 1, i] * u; pick = lambda q, i: float(q[i]) if isinstance(q, (list, np.ndarray)) else q; g = st.g(c); Q = []
    for i in np.argsort([pick(a, i) for i in range(N)]):                    # quiet ones first
        al = pick(a, i)
        if al <= .02: continue
        x, z = B(X, i), B(Z, i); z = z + (zt - z) * (1 - np.exp(-(age / relax) ** 2)) if relax else z; z = z + v * age; ok = z < top + .3; ok = ok & (on[j, i] > .5) if on is not None else ok; e = np.nonzero(np.diff(np.r_[0, ok.astype(int), 0]))[0]
        for p, q in zip(e[::2], e[1::2]):
            if q - p > 1: Q.append((st.px(c, np.stack([x[p:q], np.full(q - p, -.02), z[p:q]], 1)), al, pick(w, i) * g))
    y0, y1 = (float(st.px(c, (0, 0, top * f))[0, 1]) for f in (fade[1], fade[0]))
    if not Q: return
    def f(im):
        k = c.K; mk = np.zeros(im.shape[:2], np.uint8); mr = np.zeros(im.shape[:2], np.uint8) if rim else None
        for P, al, wd in Q:
            q = np.ascontiguousarray(np.round(P * k * 16).astype(np.int32)); th = max(1, int(round(wd * k)))
            if rim: cv2.polylines(mr, [q], False, int(255 * al), th + 2 * max(1, int(round(rim * g * k))), cv2.LINE_AA, 4)
            cv2.polylines(mk, [q], False, int(255 * al), th, cv2.LINE_AA, 4)
        ys = np.nonzero(mk.any(1))[0]
        if not len(ys): return
        a0, a1 = ys[0], ys[-1] + 1; r = im[a0:a1]; h = np.clip((np.arange(a0, a1) / k - y0) / max(1., y1 - y0), 0, 1); h = np.float32(h * h * (3 - 2 * h))[:, None] / 255.
        if rim: d = mr[a0:a1] * h; r[:] = (r * (1 - d * .9)[..., None] + .5).astype(np.uint8)
        d = (mk[a0:a1] * h)[..., None]; r[:] = (r * (1 - d) + np.float32(col) * d + .5).astype(np.uint8)
    c._do(f)
@contextlib.contextmanager
def above(c, st, z=0.):
    """whatever is drawn inside is hidden below this height of the board: things that come up from behind it"""
    keep, q = c.q, []; c.q = q; yield; c.q = keep; y = float(st.px(c, (0, 0, z))[0, 1])
    def f(im): i = int(np.clip(round(y * c.K), 0, im.shape[0])); b = im[i:].copy(); [g(im, *a) for g, a in q]; im[i:] = b
    c._do(f)
def ink(c, P, col, w, b=1.):
    """a smooth chalk line through canvas points, b = how bright. Lighter than pen(): made for thousands of points"""
    C = tuple(float(v) for v in col)
    def f(im):
        q = np.ascontiguousarray(np.round(P * c.K * 16).astype(np.int32)); t = max(1, int(round(w * c.K)))
        if b >= .985: cv2.polylines(im, [q], False, C, t, cv2.LINE_AA, 4); return
        x0, y0 = np.maximum(q.min(0) // 16 - t - 1, 0); x1, y1 = np.minimum(q.max(0) // 16 + t + 2, (im.shape[1], im.shape[0]))
        if x1 <= x0 or y1 <= y0: return
        r = im[y0:y1, x0:x1]; m = np.zeros(r.shape[:2], np.uint8); cv2.polylines(m, [q - np.int32((x0, y0)) * 16], False, 255, t, cv2.LINE_AA, 4); m = m[..., None].astype(np.float32) * (b / 255); r[:] = (r * (1 - m) + np.float32(C) * m + .5).astype(np.uint8)
    c._do(f)
