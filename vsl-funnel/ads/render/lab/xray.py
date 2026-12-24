"""xray: a lamp whose light shows what is inside a real building.  How to use it, cost and lessons: xray.md.  Reel: ../reels_motion/r_fund_asset.py
    import xray as X;  X.install()
    X.BEAMS = lambda T: [X.Beam(...), ...]              where the light falls at reel second T (a pure function; the room, the glass and the ink all read it)
    X.GLASS = lambda T: canvas polygon                  the part of the real place that turns to glass when light falls on it
    X.behind(c, lambda c, T: ..., W)                    whatever is painted here (in the units of the place) is seen only through lit glass
Outside the light the real place lies in dusk (the engine's dim), inside the light it is the untouched daylight picture, and where the light meets the building the wall is glass."""
import contextlib, math, os, sys
import cv2, numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + '/../longform/sims')      # the measured places (xray_alley.py)
import motion as M
from motion import WH, GRN, RED, CARD, cl, ease, lerp, mix
BEAMS = lambda T: []; GLASS = lambda T: None; SELF = lambda T: []; OPEN = lambda T: None; CLEAR = lambda T: 1.           # CLEAR: how much of a glass the lit wall is just now (0 = in the light it is only a wall). SELF: [(canvas polygon, 0..1)] rooms that shine by themselves. OPEN: canvas polygon, how far the glass has opened (a circle that grows on the real wall), None = all of it
PAPER = np.float32((40, 33, 29))                                             # the dark inside the wall, a little lighter than the pen's own paper: there is light in there
class Beam:
    """a wedge of light on the canvas. a, b = the two ends of the lamp's rim, d = angle of its axis (radians, 0 = right, + = down), half = half opening angle, k = strength 0..1, col = tint of its edge and air, reach = canvas px"""
    halo = None                                                              # (centre, radius, strength) when it looks at us
    def __init__(s, a, b, d, half=.42, k=1., col=WH, reach=7000.): s.a, s.b, s.d, s.half, s.k, s.col, s.reach = np.asarray(a, float), np.asarray(b, float), d, half, k, col, reach
    def poly(s): u = lambda g: np.array((math.cos(g), math.sin(g))) * s.reach; return np.stack([s.a, s.a + u(s.d - s.half), s.b + u(s.d + s.half), s.b])
def _fill(poly, w, h, K, soft):
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.round(np.asarray(poly) * K * 16))], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; return cv2.GaussianBlur(m, (0, 0), soft * K) if soft * K > .4 else m
_GR = {}
def _grid(w, h, K):
    if (w, h) not in _GR: y, x = np.mgrid[0:h, 0:w].astype(np.float32); _GR[w, h] = (np.float32((x + .5) / K), np.float32((y + .5) / K))
    return _GR[w, h]
_LT = {}
def _kept(key, make, n=10):
    if key not in _LT:
        _LT[key] = make()
        while len(_LT) > n: _LT.pop(next(iter(_LT)))
    return _LT[key]
def _small(w, h, K): s = max(1, w // 540); return s, w // s, h // s, K / s      # light is soft: it is worked out at most 540 wide
_up = lambda m, w, h: m if m.shape[1] == w else cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
def light(T, w, h, K, soft=16.):
    """how much light reaches every spot (0..1)"""
    s_, w2, h2, k = _small(w, h, K)
    def make():
        o = np.zeros((h2, w2), np.float32); X, Y = _grid(w2, h2, k)
        for b in BEAMS(T):
            if b.k <= .004: continue
            m = _fill(b.poly(), w2, h2, k, soft); cx, cy = map(float, (b.a + b.b) / 2); d = np.hypot(X - cx, Y - cy); o = np.maximum(o, m * float(b.k) * (1. - .30 * np.clip(d / 3000., 0, 1)))
        return o
    return _up(_kept(('light', T, w2, soft), make), w, h)
def _shut(T): return [T + ((k + .5) / 6 - .5) * .55 / M.F for k in range(6)]
def _moves(T): A, B = BEAMS(T - .4 / M.F), BEAMS(T + .4 / M.F); return len(A) != len(B) or any(np.abs(p.poly()[:2] - q.poly()[:2]).max() > 60 or np.abs(p.a - q.a).max() > 4 for p, q in zip(A, B))
def lit_map(T, w, h, K):
    """the same through the open shutter: a lamp that swings leaves a soft edge"""
    s_, w2, h2, k = _small(w, h, K); TS = _shut(T) if _moves(T) else [T]; return _up(np.float32(sum(light(t, w2, h2, k) for t in TS) / len(TS)), w, h)
def glass_mask(T, w, h, K):
    s_, w2, h2, k = _small(w, h, K)
    def make(): p, o = GLASS(T), OPEN(T); m = np.zeros((h2, w2), np.float32) if p is None else _fill(p, w2, h2, k, 2.); return m if o is None else m * _fill(o, w2, h2, k, 10.)
    return _up(_kept(('glass', T, w2), make), w, h)
def day(T, w, h, V=None): return M.office().view(M.SRCF(T), buf=False, size=(w, h), V=M.VIEW(T) if V is None else V)[0]
def ring(W, T, y, z, r, x=3., n=72):
    """a true circle on the wall x = const round (y, z), radius r units -> canvas polygon"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); return W.canvas(T, np.c_[np.full(n, x), np.maximum(.7, y + r * np.cos(a)), z + r * np.sin(a)])[0]
def joints(c, W, y, z, r, band=1.1, a=1., x=3., course=.81, block=1.62, z0=3.45, y0=3.615, ylim=(1.0, 4.41), zlim=(-2., 13.), w=8., col=WH, sky=(700., 1000.)):
    """the real mortar joints in chalk, only near the rim of that circle: the wall shows what it is made of before it clears. sky = canvas heights between which they fade away upwards (free for the caption)"""
    if a <= .02 or r <= .05: return
    S = []; k0, k1 = math.floor((zlim[0] - z0) / course), math.ceil((zlim[1] - z0) / course)
    for k in range(k0, k1 + 1):
        zz = z0 + k * course; S += [((u, zz), (min(ylim[1], u + .27), zz), k * 31 + j) for j, u in enumerate(np.arange(ylim[0], ylim[1] - .05, .27))]
        for j, u in enumerate(np.arange(y0 - 4 * block + (k % 2) * block / 2, ylim[1] + .01, block)):
            if u > ylim[0]: S += [((u, zz + q * course / 3), (u, zz + (q + 1) * course / 3), k * 57 + j * 3 + q) for q in range(3)]
    L = []
    for (ya, za), (yb, zb), sd in S:
        d = math.hypot((ya + yb) / 2 - y, (za + zb) / 2 - z) - r; q = a * max(0., 1 - abs(d + .25 * band) / band) ** .8
        if q > .05: p, yy = W.canvas(c.T, np.array([(x, ya, za), (x, yb, zb)])); q = q * cl((float(p[:, 1].mean()) - sky[0]) / (sky[1] - sky[0])); yy.min() > .5 and q > .05 and L.append((q, p, w * (.6 + .4 * q) * 14 / float(yy.mean()) * .6, sd))
    if not L: return
    def f(im):                                                              # chalk is laid over the stone, it does not darken it
        m = np.zeros(im.shape[:2], np.uint8); k = c.K * 16
        for q, p, t, sd in sorted(L, key=lambda l: l[0]): u = np.linspace(-.02, 1.02, 7)[:, None]; e = p[1] - p[0]; n = np.array((-e[1], e[0])) / (np.hypot(*e) + 1e-6); g = p[0] + e * u + n * (1.6 * np.sin(u * 5 + sd * 2.4 + c.v)); cv2.polylines(m, [np.int32(np.round(g * k))], False, int(255 * min(1., q)), max(1, int(round(t * c.K))), cv2.LINE_AA, 4)
        m = m[..., None].astype(np.uint16); im[:] = ((im * (255 - m) + np.uint16(col) * m + 127) // 255).astype(np.uint8)
    c._do(f)
def on_room(bg, ctx):
    T, K = ctx['T'], ctx['K']; w, h = ctx['size']
    if ctx['L'] < .02 or not any(b.k > .004 or b.halo for b in BEAMS(T)): return bg
    m = lit_map(T, w, h, K) * (1 - glass_mask(T, w, h, K) * float(CLEAR(T))); o = cv2.blendLinear(day(T, w, h, ctx['view']), bg, m, 1 - m); s_, w2, h2, k = _small(w, h, K); X, Y = _grid(w2, h2, k); air = np.zeros((h2, w2, 3), np.float32)
    for b in BEAMS(T):
        if b.halo: (cx, cy), r_, k_ = b.halo; air = np.maximum(air, (float(k_) * .26 * np.exp(-(np.maximum(0, np.hypot(X - float(cx), Y - float(cy)) - .8 * float(r_)) / (.45 * float(r_))) ** 1.2))[..., None] * np.float32(mix(WH, b.col, .7)))
        if b.k > .004: cx, cy = map(float, (b.a + b.b) / 2); d = np.hypot(X - cx, Y - cy); q = _fill(b.poly(), w2, h2, k, 26.); air = np.maximum(air, (q * float(b.k) * np.exp(-d / 1500.) * (.26 - .10 * (float(max(b.col)) - float(min(b.col))) / 200.))[..., None] * np.float32(b.col))
    return np.clip(o + _up(air, w, h) + .5, 0, 255).astype(np.uint8)
_IN = {}
def behind(c, draw, W, tag='', tex=.13, paper=PAPER, soft=16.):
    """what lives behind the wall: draw(c, T) paints it, it is seen only where light falls on open glass. Painted once a frame and kept, so a lamp that swings over it costs next to nothing.
    tex = how much of the real wall stays visible in the glass"""
    T = c.T; Tq = round(T * M.F) / M.F
    def f(im):
        h, w = im.shape[:2]; K = c.K; s_, w2, h2, k2 = _small(w, h, K); m = light(T, w2, h2, k2, soft) * float(CLEAR(T)) * glass_mask(T, w2, h2, k2)
        for p, k in SELF(T): m = np.maximum(m, _fill(p, w2, h2, k2, 5.) * float(k)) if k > .004 else m
        if m.max() < .01: return
        m = _up(m, w, h)
        key = (tag, round(T * M.F), w, h, c.v)
        if key not in _IN:
            o = np.zeros((h, w, 3), np.uint8)
            if w > M.LW:
                D = day(Tq, w, h); q = max(1, w // 135); lo = cv2.GaussianBlur(cv2.resize(D, (w // q, h // q), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 60 * K / q); X, Y = _grid(w // q, h // q, K / q); near = np.zeros((h // q, w // q), np.float32)
                for b in BEAMS(Tq): cx, cy = map(float, (b.a + b.b) / 2); near = np.maximum(near, float(b.k) * np.exp(-np.hypot(X - cx, Y - cy) / 900.))
                o[:] = np.clip(D * np.float32(tex) + _up(np.float32(paper) * (.86 + .9 * near[..., None]) - lo * (.55 * tex), w, h), 0, 255).astype(np.uint8)
            q = M.Canvas(o, Tq, K, c.v)
            with W.on(q): draw(q, Tq)
            _IN[key] = (o, q.tips)
            while len(_IN) > 4: _IN.pop(next(iter(_IN)))
        o, tips = _IN[key]; c.tips.extend(tips); im[:] = cv2.blendLinear(o, im, m, 1 - m)
    c._do(f)
@contextlib.contextmanager
def in_light(c, soft=16.):
    """ink on the outside of the wall that only shows where light falls"""
    keep, q = c.q, []; c.q = q; yield; c.q = keep; T = round(c.T * M.F) / M.F
    def f(im):
        if not q: return
        h, w = im.shape[:2]; m = light(T, w, h, c.K, soft); o = im.copy(); [g(o, *a) for g, a in q]; im[:] = cv2.blendLinear(o, im, m, 1 - m)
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
def pendulum(P, L=1., damp=1.1, g=26., hz=Track.HZ, lim=1.1, feel=1.):
    """P (n, 2) = path of the nail (x, z) at hz steps a second -> the angle of what hangs from it, L units below. A jump in the path is a cut: it hangs still again"""
    v = np.diff(P, axis=0, prepend=P[:1]); jump = np.hypot(*v.T) > .5; v[jump] = 0; a = np.gradient(v, axis=0) * hz * hz * feel; k = max(1, hz // 26); a = np.stack([np.convolve(np.pad(a[:, i], k, 'edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in (0, 1)], 1); th = w = 0.; o = np.empty(len(P)); dt = 1. / hz
    for i in range(len(P)):
        if jump[i]: th = w = 0.
        w += (-(g + a[i, 1]) / L * math.sin(th) - a[i, 0] / L * math.cos(th) - damp * w) * dt; th = min(lim, max(-lim, th + w * dt)); o[i] = th
    return o
# ---------------------------------------------------------------- the lamp
def _unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def frame3(o, ez, k=1., side=None):
    """3x4 matrix that stands a model at o with its z axis along ez; k = size, or (x, y, z) sizes"""
    ez = _unit(ez); s_ = np.array((0, 1., 0)) if side is None else np.asarray(side, float); ex = np.cross(s_, ez); ex = np.array((1., 0, 0)) if np.linalg.norm(ex) < 1e-3 else _unit(ex); ey = np.cross(ez, ex); return np.c_[np.stack([ex, ey, ez], 1) * (np.asarray(k, float) if np.ndim(k) else k), np.asarray(o, float)]
_SV = {}
def _solved(c, I, w, key):
    """blend_ink's geometry step, kept for the other passes over the same moment"""
    import blend_ink as B; k = (key, c.v, tuple(c.cp), c.cr.tobytes(), c.cf, c.pp, w)
    if k not in _SV:
        _SV[k] = B.solve(c, I, w, tol=.05)
        while len(_SV) > 12: _SV.pop(next(iter(_SV)))
    return _SV[k]
class Lamp:
    """a lamp that looks at things. track gives x, y = its neck on the reference picture (canvas px of a camera `ref` = (size, left, top)), a = where it looks on the screen (radians, 0 right, + down), tip = towards us (-) or away (+), k = light 0..1, f = half opening of its light (optional)
    base = where its foot is clamped in the real place (None: it hangs on a cord from above, 'left': it reaches in from the edge of the frame)"""
    spill = .42                                                              # how much of the bulb's colour the engine may throw on the real walls (they keep their own colours)
    def __init__(s, W, track, depth=5.5, base=None, model='xr_lamp', size=1., arms=(4.6, 4.1), rim=1.12, neck=1.5, half=.42, ref=(.9, 1440., 1896.), sign=None, col=lambda T: WH, seed=0):
        s.W, s.t, s.depth, s.base, s.model, s.size, s.arms, s.rim, s.nk, s.half, s.ref, s.sign, s.col, s.seed = W, track, depth, base, model, size, arms, rim * size, neck * size, half, ref, sign, col, seed; s._sw = None; s._m = {}
    def world(s, x, y, depth=None):
        """a point of the reference picture -> the real place, `depth` units down the alley"""
        k, l, t = s.ref; e, d = s.W.ray(0, (x / k + l, (y - t) / k), f=0); return e + d * (((s.depth if depth is None else depth) - e[1]) / d[1])
    def pose(s, T):
        """everything about it at second T: neck, axis, middle of the rim, elbow"""
        if T in s._m: return s._m[T]
        q = s.t(T); n = s.world(q['x'], q['y'], q.get('D')); Q = s.W.cam(0)[0]; ct, st = math.cos(q['tip']), math.sin(q['tip']); e = Q @ n; ax = _unit(np.array((math.cos(q['a']) * ct + e[0] / e[1] * st, st, -math.sin(q['a']) * ct + e[2] / e[1] * st))) @ Q; r = n + ax * s.nk; o = dict(q, neck=n, axis=ax, mid=r, elbow=None)      # (e: the way a point travels on the picture when it comes towards us is taken out, so `a` is the angle one sees)
        if isinstance(s.base, str): o['elbow'] = s.world(-900., q['y'] + 40., q.get('D'))
        elif s.base is not None:
            b = np.asarray(s.base, float); d = n - b; L = np.linalg.norm(d); a, c = s.arms; m = min(L, (a + c) * .995); u = (a * a - c * c + m * m) / (2 * m); h = math.sqrt(max(0., a * a - u * u)); p = _unit(np.cross(d, (0, 1., 0))); p = p if p[0] < 0 else -p; o['elbow'] = b + _unit(d) * u + p * h
        if len(s._m) > 60: s._m.clear()
        s._m[T] = o; return o
    def matrix(s, o): return frame3(o['mid'], -o['axis'], s.size, side=s.W.cam(0)[0][1])
    def ring(s, T, n=40, r=1., up=0.):
        """points of the rim on the canvas"""
        o = s.pose(T); m = s.matrix(o); a = np.linspace(0, 2 * math.pi, n, endpoint=False); R = s.rim / s.size * r; P = np.stack([np.cos(a) * R, np.sin(a) * R, np.full(n, up / s.size)], 1) @ m[:, :3].T + m[:, 3]; return s.W.canvas(T, P)[0]
    def beam(s, T):
        o = s.pose(T); q, y = s.W.canvas(T, np.stack([o['mid'], o['mid'] + o['axis'] * .6])); d = q[1] - q[0]; g = math.atan2(d[1], d[0]); n = np.array((math.sin(g), -math.cos(g))); r = s.ring(T); u = (r - q[0]) @ n; B_ = Beam(r[u.argmax()], r[u.argmin()], g, o.get('f', s.half), o['k'], s.col(T)); e = ease((abs(o['tip']) - .80) / .35)
        if e > 0: B_.halo = (q[0], float(np.ptp(u)) / 2, e * o['k']); B_.k = o['k'] * (1 - e)
        return B_
    def swing(s, T):
        if s._sw is None:
            hz = 60; ts = np.arange(len(s.t.X) * hz // Track.HZ) / hz; N = np.array([s.nail(s.pose(t))[[0, 2]] for t in ts]); s._sw = pendulum(N, L=.9, damp=2.4, hz=hz, lim=.5, feel=.55)
        u = min(max(T * 60, 0), len(s._sw) - 1.001); i = int(u); return s._sw[i] * (1 - u + i) + s._sw[i + 1] * (u - i)
    def nail(s, o): return o['neck'] if o['elbow'] is None else o['elbow'] + (o['neck'] - o['elbow']) * .84
    def draw(s, c, w=14, p=1.):
        """inside `with W.on(c):`"""
        import blend_ink as B; T = c.T; o = s.pose(T); m = s.matrix(o)[None]; k = o['k']; col = np.array(s.col(T), float); I = []; lit = tuple(np.float32(CARD) * (1 - k) + np.float32(col) * k)
        I += [B.item(s.model, at=m, p=p, hide=('bulb',), paper=(26, 21, 18), seed=3 + s.seed), B.item(s.model, at=m, p=p, hide=('shade', 'cap'), paper=lit, seed=5 + s.seed, col=tuple(col) if k > .3 else None)]
        rod = lambda a, b, r, sd: B.item('xr_rod', at=frame3(a, b - a, (r, r, np.linalg.norm(b - a)))[None], p=p, seed=sd + s.seed); J = lambda q, r, sd: B.item('xr_joint', at=np.c_[np.eye(3) * r, q][None], p=p, seed=sd + s.seed)
        if isinstance(s.base, str): I += [rod(o['elbow'], o['neck'], 1.1, 13), J(o['neck'], 1.15, 19)]
        elif s.base is not None: b = np.asarray(s.base, float); I += [rod(b, o['elbow'], 1.25, 11), rod(o['elbow'], o['neck'], 1.1, 13), J(o['elbow'], 1.25, 17), J(o['neck'], 1.15, 19), B.item('xr_clamp', at=np.c_[np.eye(3), b - (0, 0, .62)][None], p=p, seed=23)]
        us = o['tip'] < -.95; s.sign and us and s.plate(c, T, o, w)              # when it looks at us its name hangs behind it
        if us: B.draw(c, I[2:], w=w, key=('arm', s.seed, round(T * 960)), tol=.05); I = I[:2]      # and its arm too
        S = _solved(c, I, w, ('lamp', s.seed, round(T * 960))); nf = B.model(s.model).nf; glass = tuple(float(v) for v in np.float32(CARD) * (1 - k) + col.astype(np.float32) * k)
        def f(im):                                                              # paper, then the bulb as one flat shape, then the pen
            B._paper(im, S['ib'], S['zb'], S['N'], S['pa'], 0, np.zeros((0, 4)), np.zeros((0, 4)), c.K, B.RS, S['F'], float(M.W), float(M.H)); ys, xs = np.nonzero((S['ib'] >= nf) & (S['ib'] < 2 * nf))
            if len(ys) > 12:
                y0, y1, x0, x1 = max(0, ys.min() - 3), ys.max() + 4, max(0, xs.min() - 3), xs.max() + 4; z = c.K / B.RS; m = np.float32((S['ib'][y0:y1, x0:x1] >= nf) & (S['ib'][y0:y1, x0:x1] < 2 * nf)); X0, Y0 = int(round(x0 * z)), int(round(y0 * z)); m = cv2.resize(m, (max(1, int(round(m.shape[1] * z))), max(1, int(round(m.shape[0] * z)))), interpolation=cv2.INTER_LINEAR); m = np.clip((cv2.GaussianBlur(m, (0, 0), max(.6, 1.6 * z / 2)) - .5) * 3 + .5, 0, 1); r = im[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]; m = m[:r.shape[0], :r.shape[1], None]; r[:] = (r * (1 - m) + np.float32(glass) * (1. if im.shape[1] > M.LW else s.spill) * m + .5).astype(np.uint8)
            B._ink(im, S['cap'], S['cc'], len(S['cap']), S['tab'], np.array(CARD, float), c.K)
        c._do(f)
        if s.base is None: 
            a = c.px(o['neck'])[0]; top = np.array((a[0] * .94 + 60, 690.)); n = 14                 # a cord that comes out of the dark
            if a[1] > 760: [c.pen([a + (top - a) * (j / n) + (16 * math.sin(math.pi * j / n), 0), a + (top - a) * ((j + 1.15) / n) + (16 * math.sin(math.pi * (j + 1) / n), 0)], mix((22, 20, 19), WH, p * (1 - j / n) ** .8), w * .75, seed=31 + s.seed + j, wob=.2) for j in range(n)]
        if s.sign and not us: s.plate(c, T, o, w)
        return S
    def plate(s, c, T, o, w):
        """its name on a small board that hangs from the arm: always upright, always a beat behind"""
        a = s.swing(T); n = s.nail(o); ca, sa = math.cos(a), math.sin(a); X = np.array((ca, 0, sa)); Z = np.array((-sa, 0, ca)); f = lambda x, z: n + X * x + Z * z; hw, hh, dr = .90, .37, .40
        for x in (-.55, .55): c.path([f(x * .55, .02), f(x, -dr)], WH, w * .6, seed=41)
        q = [f(-hw, -dr), f(hw, -dr), f(hw, -dr - 2 * hh), f(-hw, -dr - 2 * hh)]; P = c.px(q); c.fill(P, CARD); [c.path([q[i], q[(i + 1) % 4]], WH, w * .95, seed=43 + i) for i in range(4)]; m = P.mean(0); c.words(s.sign, [m + (v - m) * .84 for v in P], 1, WH, fit=True)
class Section:
    """a flat cut through the building: (x, z) in units from its corner -> the real place. It is also the `view` that game_ink.figure() wants"""
    def __init__(s, W, o, at=None): s.W, s.o, s.T, s.k, s.w = W, np.asarray(o, float), 0., 1., 1.; s.y = 0.      # k = how big a unit is, w = how thick the pen is there (a closer look makes it only a little thicker)
    def __call__(s, T, y=0., near=(3., 1.)): v = Section(s.W, s.o); v.T, v.y = T, y; q = v.px([near, (near[0] + .5, near[1])]); v.k = float(np.hypot(*(q[1] - q[0]))) / 100.; v.w = 1.38 * v.k ** .5; return v
    def P(s, Q, y=None): Q = np.asarray(Q, float).reshape(-1, 2); return np.c_[Q[:, 0], np.full(len(Q), s.y if y is None else y), Q[:, 1]] + s.o
    def px(s, Q): return s.W.canvas(s.T, s.P(Q))[0]
# ---------------------------------------------------------------- the stream: one liquid, drawn with few lines, that obeys volume
def _round(P, r=.3, n=11):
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
        c.fill(np.r_[pa, pb[::-1]], mix(CARD, col, tone)); kk = v.w; c.pen(pa, col, w * kk, seed=seed + 1, wob=.5); c.pen(pb, col, w * kk, seed=seed + 2, wob=.5)
        if d1 < s.L - .01: c.pen(np.r_[pa[-7:], pb[-7:][::-1]], col, w * kk, seed=seed + 3, wob=.3)
        if flecks:                                                              # short bright strokes that travel with the water: the eye reads speed from them
            T0, T1 = q[0], q[-1]; per = .42; j0 = math.floor((T0 - t) / per); j1 = math.ceil((T1 - t) / per)
            for j in range(j0, j1 + 1):
                g = (j * .618034) % 1.; a = t + (j + .5 * g) * per; b = a + .16 + .10 * g; a, b = max(a, T0), min(b, T1 - .03)
                if b - a < .03: continue
                u = np.interp(np.linspace(a, b, 16), s.tm, s.s); lane = (((j * .7548777) % 1.) - .5) * 1.1; P = np.stack([np.interp(u, s.s, s.Q[:, m] + s.N[:, m] * s.width(s.s) * k * .5 * lane) for m in (0, 1)], 1); c.pen(v.px(P), mix(col, WH, .72), w * kk * .8, seed=j % 97, wob=.2)
