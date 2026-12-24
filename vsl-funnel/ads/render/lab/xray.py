"""xray: a lamp whose light shows what is inside a real building.  How to use it, cost and lessons: xray.md.  Reel: ../reels_motion/r_fund_asset.py
    import xray as X;  X.install()
    X.BEAMS = lambda T: [X.Beam(...), ...]              where the light falls at reel second T (a pure function; the room, the glass and the ink all read it)
    X.GLASS = lambda T: canvas polygon                  the part of the real place that turns to glass when light falls on it
    with X.inside(c): ...                               whatever is drawn here is seen only through lit glass
Outside the light the real place lies in dusk (the engine's dim), inside the light it is the untouched daylight picture, and where the light meets the building the wall is glass."""
import contextlib, math
import cv2, numpy as np
import motion as M
from motion import WH, GRN, RED, CARD, cl, ease, lerp, mix
BEAMS = lambda T: []; GLASS = lambda T: None; SELF = lambda T: []; CLEAR = lambda T: 1.           # CLEAR: how much of a glass the lit wall is just now (0 = in the light it is only a wall). SELF: [(canvas polygon, 0..1)] rooms that shine by themselves
PAPER = np.float32((40, 33, 29))                                             # the dark inside the wall, a little lighter than the pen's own paper: there is light in there
class Beam:
    """a wedge of light on the canvas. a, b = the two ends of the lamp's rim, d = angle of its axis (radians, 0 = right, + = down), half = half opening angle, k = strength 0..1, col = tint of its edge and air, reach = canvas px"""
    def __init__(s, a, b, d, half=.42, k=1., col=WH, reach=7000.): s.a, s.b, s.d, s.half, s.k, s.col, s.reach = np.asarray(a, float), np.asarray(b, float), d, half, k, col, reach
    def poly(s): u = lambda g: np.array((math.cos(g), math.sin(g))) * s.reach; return np.stack([s.a, s.a + u(s.d - s.half), s.b + u(s.d + s.half), s.b])
def _fill(poly, w, h, K, soft):
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.asarray(poly) * K * 16))], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; return cv2.GaussianBlur(m, (0, 0), soft * K) if soft * K > .4 else m
_GR = {}
def _grid(w, h, K):
    if (w, h) not in _GR: y, x = np.mgrid[0:h, 0:w].astype(np.float32); _GR[w, h] = (np.float32((x + .5) / K), np.float32((y + .5) / K))
    return _GR[w, h]
def light(T, w, h, K, soft=16.):
    """how much light reaches every spot (0..1), one map per call"""
    o = np.zeros((h, w), np.float32); X, Y = _grid(w, h, K)
    for b in BEAMS(T):
        if b.k <= .004: continue
        m = _fill(b.poly(), w, h, K, soft); cx, cy = map(float, (b.a + b.b) / 2); d = np.hypot(X - cx, Y - cy); o = np.maximum(o, m * float(b.k) * (1. - .30 * np.clip(d / 3000., 0, 1)))
    return o
def _shut(T): return [T + ((k + .5) / 6 - .5) * .55 / M.F for k in range(6)]
def _moves(T): A, B = BEAMS(T - .4 / M.F), BEAMS(T + .4 / M.F); return len(A) != len(B) or any(np.abs(p.poly()[:2] - q.poly()[:2]).max() > 60 or np.abs(p.a - q.a).max() > 4 for p, q in zip(A, B))
def lit_map(T, w, h, K):
    """the same through the open shutter: a lamp that swings leaves a soft edge"""
    s = max(1, w // 540); w2, h2 = w // s, h // s; TS = _shut(T) if _moves(T) else [T]; m = sum(light(t, w2, h2, K / s) for t in TS) / len(TS); return cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR) if s > 1 else m
def glass_mask(T, w, h, K):
    p = GLASS(T); return np.zeros((h, w), np.float32) if p is None else _fill(p, w, h, K, 2.)
def day(T, w, h, V=None): return M.office().view(M.SRCF(T), buf=False, size=(w, h), V=M.VIEW(T) if V is None else V)[0]
def on_room(bg, ctx):
    T, K = ctx['T'], ctx['K']; w, h = ctx['size']
    if ctx['L'] < .02 or not any(b.k > .004 for b in BEAMS(T)): return bg
    m = lit_map(T, w, h, K); g = glass_mask(T, w, h, K) * float(CLEAR(T)); D = day(T, w, h, ctx['view']); a = (m * (1 - g))[..., None]; X, Y = _grid(w, h, K); o = bg.astype(np.float32) * (1 - a) + D.astype(np.float32) * a; air = np.zeros((h, w, 3), np.float32)
    for b in BEAMS(T):
        if b.k > .004: cx, cy = map(float, (b.a + b.b) / 2); d = np.hypot(X - cx, Y - cy); q = _fill(b.poly(), w // 2, h // 2, K / 2, 26.); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR); air = np.maximum(air, (q * float(b.k) * np.exp(-d / 1500.) * .26)[..., None] * np.float32(b.col))
    return (o + air).clip(0, 255).astype(np.uint8)
@contextlib.contextmanager
def inside(c, tex=.13, paper=PAPER, soft=16.):
    """ink that lives behind the wall: seen only where light falls on the glass. tex = how much of the real wall stays visible in the glass"""
    keep, q = c.q, []; c.q = q; yield; c.q = keep; T = c.T
    def f(im):
        h, w = im.shape[:2]; K = c.K; m = light(T, w, h, K, soft) * float(CLEAR(T))
        for p, k in SELF(T): m = np.maximum(m, _fill(p, w, h, K, 5.) * float(k)) if k > .004 else m
        m = m * glass_mask(T, w, h, K)
        if m.max() < .01: return
        o = np.empty_like(im)
        if w <= M.LW: o[:] = 0
        else:
            D = day(T, w, h).astype(np.float32); D = D - cv2.GaussianBlur(D, (0, 0), 60 * K) * .55; X, Y = _grid(w, h, K); near = np.zeros((h, w), np.float32)
            for b in BEAMS(T): cx, cy = map(float, (b.a + b.b) / 2); near = np.maximum(near, float(b.k) * np.exp(-np.hypot(X - cx, Y - cy) / 900.))
            o[:] = (np.float32(paper) * (.86 + .9 * near[..., None]) + D * tex).clip(0, 255).astype(np.uint8)
        [g(o, *a) for g, a in q]; im[:] = cv2.blendLinear(o, im, m, 1 - m)
    c._do(f)
def install():
    if on_room not in M.HOOKS['room']: M.HOOKS['room'].append(on_room)
# ---------------------------------------------------------------- acting: poses in, movement with weight out
class Track:
    """keys = [(second, {channel: target, ...}[, {channel: (beats a second, damping)} or 'cut' = simply there])]. Every channel is a spring that is pulled to its latest target: it starts, overshoots and settles by itself. Big moves gather themselves first.
    Worked out once for the whole reel, so t(T) is a plain look-up and every frame can be drawn alone"""
    HZ = 240
    def __init__(s, start, keys, end, how, wind=.09):
        s.ch = list(start); n = int((end + 1.) * s.HZ); X = np.zeros((n, len(s.ch))); x = np.array([start[c] for c in s.ch], float); v = np.zeros(len(x)); tg = x.copy(); hw = {c: how.get(c, (1.4, .72)) for c in s.ch}; cur = dict(start); ev = []
        for k in sorted(keys, key=lambda q: q[0]):
            t, d = k[:2]; h = k[2] if len(k) > 2 else {}
            for c, y in d.items():
                if h == 'cut': ev.append((t, c, y, None)); cur[c] = y; continue
                g = y - cur[c]; w0 = wind if c in ('x', 'y', 'a') else 0.
                if w0 and abs(g) > (.25 if c == 'a' else 160): ev.append((t - .15, c, cur[c] - g * w0, (2.6, .9)))
                ev.append((t, c, y, h.get(c, h.get('all', hw[c])))); cur[c] = y
        ev.sort(key=lambda q: q[0]); i = 0; f = np.array([hw[c][0] for c in s.ch]); z = np.array([hw[c][1] for c in s.ch]); dt = 1. / s.HZ
        for j in range(n):
            t = j * dt
            while i < len(ev) and ev[i][0] <= t:
                q = s.ch.index(ev[i][1]); tg[q] = ev[i][2]
                if ev[i][3] is None: x[q], v[q] = tg[q], 0.; f[q], z[q] = how.get(ev[i][1], (1.4, .72))
                else: f[q], z[q] = ev[i][3]
                i += 1
            w = 2 * math.pi * f; v += (w * w * (tg - x) - 2 * z * w * v) * dt; x += v * dt; X[j] = x
        s.X = X
    def __call__(s, T): u = min(max(T * s.HZ, 0.), len(s.X) - 1.001); i = int(u); r = s.X[i] * (1 - u + i) + s.X[i + 1] * (u - i); return dict(zip(s.ch, map(float, r)))
def pendulum(P, L=1., damp=1.1, g=26., hz=Track.HZ, lim=1.1):
    """P (n, 2) = path of the nail (x, z) at hz steps a second -> the angle of what hangs from it, L units below"""
    a = np.gradient(np.gradient(P, axis=0), axis=0) * hz * hz; k = 9; a = np.stack([np.convolve(np.pad(a[:, i], k, 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in (0, 1)], 1); th = w = 0.; o = np.empty(len(P)); dt = 1. / hz
    for i in range(len(P)): w += (-(g + a[i, 1]) / L * math.sin(th) - a[i, 0] / L * math.cos(th) - damp * w) * dt; th = min(lim, max(-lim, th + w * dt)); o[i] = th
    return o
# ---------------------------------------------------------------- the lamp
def _unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def frame3(o, ez, k=1., side=None):
    """3x4 matrix that stands a model at o with its z axis along ez; k = size, or (x, y, z) sizes"""
    ez = _unit(ez); s_ = np.array((0, 1., 0)) if side is None else np.asarray(side, float); ex = np.cross(s_, ez); ex = np.array((1., 0, 0)) if np.linalg.norm(ex) < 1e-3 else _unit(ex); ey = np.cross(ez, ex); return np.c_[np.stack([ex, ey, ez], 1) * (np.asarray(k, float) if np.ndim(k) else k), np.asarray(o, float)]
class Lamp:
    """a lamp that looks at things. track gives x, y = its neck on the reference picture (canvas px of a camera `ref` = (size, left, top)), a = where it looks on the screen (radians, 0 right, + down), tip = towards us (-) or away (+), k = light 0..1, f = half opening of its light (optional)
    base = where its foot is clamped in the real place (None: it hangs on a cord from above)"""
    def __init__(s, W, track, depth=5.5, base=None, model='xr_lamp', size=1., arms=(4.6, 4.1), rim=1.12, neck=1.5, half=.42, ref=(.9, 1440., 1896.), sign=None, col=lambda T: WH, seed=0):
        s.W, s.t, s.depth, s.base, s.model, s.size, s.arms, s.rim, s.nk, s.half, s.ref, s.sign, s.col, s.seed = W, track, depth, base, model, size, arms, rim * size, neck * size, half, ref, sign, col, seed; s._sw = None; s._m = {}
    def world(s, x, y, depth=None):
        """a point of the reference picture -> the real place, `depth` units down the alley"""
        k, l, t = s.ref; e, d = s.W.ray(0, (x / k + l, (y - t) / k), f=0); return e + d * (((s.depth if depth is None else depth) - e[1]) / d[1])
    def pose(s, T):
        """everything about it at second T: neck, axis, middle of the rim, elbow"""
        if T in s._m: return s._m[T]
        q = s.t(T); n = s.world(q['x'], q['y'], q.get('D')); Q = s.W.cam(0)[0]; ct, st = math.cos(q['tip']), math.sin(q['tip']); e = Q @ n; ax = _unit(np.array((math.cos(q['a']) * ct + e[0] / e[1] * st, st, -math.sin(q['a']) * ct + e[2] / e[1] * st))) @ Q; r = n + ax * s.nk; o = dict(q, neck=n, axis=ax, mid=r, elbow=None)      # (e: the way a point travels on the picture when it comes towards us is taken out, so `a` is the angle one sees)
        if s.base is not None:
            b = np.asarray(s.base, float); d = n - b; L = np.linalg.norm(d); a, c = s.arms; m = min(L, (a + c) * .995); u = (a * a - c * c + m * m) / (2 * m); h = math.sqrt(max(0., a * a - u * u)); p = _unit(np.cross(d, (0, 1., 0))); p = p if p[0] < 0 else -p; o['elbow'] = b + _unit(d) * u + p * h
        if len(s._m) > 60: s._m.clear()
        s._m[T] = o; return o
    def matrix(s, o): return frame3(o['mid'], -o['axis'], s.size, side=s.W.cam(0)[0][1])
    def ring(s, T, n=40, r=1., up=0.):
        """points of the rim on the canvas"""
        o = s.pose(T); m = s.matrix(o); a = np.linspace(0, 2 * math.pi, n, endpoint=False); R = s.rim / s.size * r; P = np.stack([np.cos(a) * R, np.sin(a) * R, np.full(n, up / s.size)], 1) @ m[:, :3].T + m[:, 3]; return s.W.canvas(T, P)[0]
    def beam(s, T):
        o = s.pose(T); q, y = s.W.canvas(T, np.stack([o['mid'], o['mid'] + o['axis'] * .6])); d = q[1] - q[0]; g = math.atan2(d[1], d[0]); n = np.array((math.sin(g), -math.cos(g))); r = s.ring(T); u = (r - q[0]) @ n; return Beam(r[u.argmax()], r[u.argmin()], g, o.get('f', s.half), o['k'], s.col(T))
    def swing(s, T):
        if s._sw is None:
            hz = 60; ts = np.arange(len(s.t.X) * hz // Track.HZ) / hz; N = np.array([s.nail(s.pose(t))[[0, 2]] for t in ts]); s._sw = pendulum(N, L=.9, damp=1.7, hz=hz)
        u = min(max(T * 60, 0), len(s._sw) - 1.001); i = int(u); return s._sw[i] * (1 - u + i) + s._sw[i + 1] * (u - i)
    def nail(s, o): return o['neck'] if o['elbow'] is None else o['elbow'] + (o['neck'] - o['elbow']) * .74
    def draw(s, c, w=14, p=1.):
        """inside `with W.on(c):`"""
        import blend_ink as B; T = c.T; o = s.pose(T); m = s.matrix(o)[None]; k = o['k']; col = np.array(s.col(T), float); I = []; lit = tuple(np.float32(CARD) * (1 - k) + np.float32(col) * k * 1.22)
        I += [B.item(s.model, at=m, p=p, hide=('bulb',), paper=(26, 21, 18), seed=3 + s.seed), B.item(s.model, at=m, p=p, hide=('shade', 'cap'), paper=lit, seed=5 + s.seed, col=tuple(col) if k > .3 else None)]
        rod = lambda a, b, r, sd: B.item('xr_rod', at=frame3(a, b - a, (r, r, np.linalg.norm(b - a)))[None], p=p, seed=sd + s.seed); J = lambda q, r, sd: B.item('xr_joint', at=np.c_[np.eye(3) * r, q][None], p=p, seed=sd + s.seed)
        if s.base is not None: b = np.asarray(s.base, float); I += [rod(b, o['elbow'], 1.25, 11), rod(o['elbow'], o['neck'], 1.1, 13), J(o['elbow'], 1.25, 17), J(o['neck'], 1.15, 19), B.item('xr_clamp', at=np.c_[np.eye(3), b - (0, 0, .62)][None], p=p, seed=23)]
        S = B.draw(c, I, w=w, key=('lamp', s.seed, round(T * 960)), lamps=[(o['mid'] + o['axis'] * -.35 * s.size, 1.5 * s.size, tuple(col), 1.5 * k)] if k > .02 else (), tol=.05)
        if s.base is None: u = np.linspace(0, 1, 24)[:, None]; top = s.world(o['x'] * .94 + 60, -900.); c.path(o['neck'] * (1 - u) + top * u + np.c_[np.sin(u[:, 0] * math.pi) * .25, 0 * u[:, 0], 0 * u[:, 0]], WH, w * .8, seed=31 + s.seed)
        if s.sign: s.plate(c, T, o, w)
        return S
    def plate(s, c, T, o, w):
        """its name on a small board that hangs from the arm: always upright, always a beat behind"""
        a = s.swing(T); n = s.nail(o); ca, sa = math.cos(a), math.sin(a); X = np.array((ca, 0, sa)); Z = np.array((-sa, 0, ca)); f = lambda x, z: n + X * x + Z * z; hw, hh, dr = 1.02, .42, .42
        for x in (-.62, .62): c.path([f(x * .55, .02), f(x, -dr)], WH, w * .6, seed=41)
        q = [f(-hw, -dr), f(hw, -dr), f(hw, -dr - 2 * hh), f(-hw, -dr - 2 * hh)]; P = c.px(q); c.fill(P, CARD); [c.path([q[i], q[(i + 1) % 4]], WH, w * .95, seed=43 + i) for i in range(4)]; m = P.mean(0); c.words(s.sign, [m + (v - m) * .84 for v in P], 1, WH, fit=True)
class Section:
    """a flat cut through the building: (x, z) in units from its corner -> the real place. It is also the `view` that game_ink.figure() wants"""
    def __init__(s, W, o, at=None): s.W, s.o, s.T, s.k = W, np.asarray(o, float), 0., 1.; s.y = 0.
    def __call__(s, T, y=0., near=(3., 1.)): v = Section(s.W, s.o); v.T, v.y = T, y; q = v.px([near, (near[0] + .5, near[1])]); v.k = float(np.hypot(*(q[1] - q[0]))) / 100.; return v
    def P(s, Q, y=None): Q = np.asarray(Q, float).reshape(-1, 2); return np.c_[Q[:, 0], np.full(len(Q), s.y if y is None else y), Q[:, 1]] + s.o
    def px(s, Q): return s.W.canvas(s.T, s.P(Q))[0]
# ---------------------------------------------------------------- the stream: one liquid, drawn with few lines, that obeys volume
def _round(P, r=.3, n=6):
    """a route with rounded corners"""
    P = np.asarray(P, float); o = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]): u, v = a - b, c - b; k = min(r, np.linalg.norm(u) / 2, np.linalg.norm(v) / 2); p, q = b + _unit(u) * k, b + _unit(v) * k; o += [(1 - e) ** 2 * p + 2 * e * (1 - e) * b + e * e * q for e in np.linspace(0, 1, n)]
    return np.array(o + [P[-1]])
class Stream:
    """a route (x, z) in the cut through the building. wid = width along the way: [(corner number or distance, units)], it runs faster where it is thin"""
    def __init__(s, P, wid, r=.28, step=.06, speed=2.4):
        Q = _round(P, r); L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; n = int(L[-1] / step) + 2; s.s = np.linspace(0, L[-1], n); s.Q = np.stack([np.interp(s.s, L, Q[:, i]) for i in (0, 1)], 1); s.L = L[-1]; t = np.gradient(s.Q, axis=0); t /= np.hypot(*t.T)[:, None]; s.N = np.c_[-t[:, 1], t[:, 0]]; s.wid = wid; w = s.width(s.s); s.tm = np.r_[0, np.cumsum(np.diff(s.s) * (w[1:] + w[:-1]) / 2)] / speed    # seconds a drop needs to get there
    def width(s, d): a = np.array(s.wid, float); return np.interp(d, a[:, 0], a[:, 1])
    def where(s, t): """how far the front has come t seconds after it was let in"""; return float(np.interp(t, s.tm, s.s))
    def draw(s, c, v, t, d1=None, d0=0., k=1., col=GRN, w=9, seed=0, flecks=.55, tone=.62):
        """v = the Section. d0..d1 = the part that is wet, k = swell (1 = as designed), t = seconds (moves the flecks)"""
        d1 = s.L if d1 is None else d1; i = np.flatnonzero((s.s >= d0) & (s.s <= d1))
        if len(i) < 4: return
        S = s.s[i]; h = s.width(S) * k / 2; e = np.minimum(1, (d1 - S) / .34); h = h * (np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)) if d1 < s.L - .01 else 1.); q = np.interp(S, s.s, s.tm); wob = .10 * h * np.sin(q * 9. - t * 9. + seed) + .06 * h * np.sin(q * 17. - t * 17. + 2 * seed); A, B_ = s.Q[i] + s.N[i] * (h + wob)[:, None], s.Q[i] - s.N[i] * (h - wob)[:, None]; pa, pb = v.px(A), v.px(B_)
        c.fill(np.r_[pa, pb[::-1]], mix(CARD, col, tone)); kk = v.k; c.pen(pa, col, w * kk, seed=seed + 1, wob=.5); c.pen(pb, col, w * kk, seed=seed + 2, wob=.5)
        if d1 < s.L - .01: c.pen(np.r_[pa[-7:], pb[-7:][::-1]], col, w * kk, seed=seed + 3, wob=.3)
        if flecks:                                                              # short bright strokes that travel with the water: the eye reads speed from them
            T0, T1 = q[0], q[-1]; per = .42; j0 = math.floor((T0 - t) / per); j1 = math.ceil((T1 - t) / per)
            for j in range(j0, j1 + 1):
                g = (j * .618034) % 1.; a = t + (j + .5 * g) * per; b = a + .16 + .10 * g; a, b = max(a, T0), min(b, T1 - .03)
                if b - a < .03: continue
                u = np.interp(np.linspace(a, b, 7), s.tm, s.s); lane = (((j * .7548777) % 1.) - .5) * 1.1; P = np.stack([np.interp(u, s.s, s.Q[:, m] + s.N[:, m] * s.width(s.s) * k * .5 * lane) for m in (0, 1)], 1); c.pen(v.px(P), mix(col, WH, .72), w * kk * .8, seed=j % 97, wob=.2)
