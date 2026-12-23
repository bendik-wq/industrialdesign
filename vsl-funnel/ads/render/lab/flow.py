"""Transitions that are ideas, camera moves, curves that feel alive. Everything is a pure function of time and draws with the Canvas of ../longform/motion.py.
  CURVES      glide (through poses without stopping), antic, land, follow (a thing dragged by another), stagger, toss
  BECOME      one outline unrolls into a line and rolls up as the next drawing: Loop, become, loft
  CAMERA      aim (put a room point on a screen point at a distance: key THAT, not xyz), npath (lines that pass the lens cleanly), rig + lift (crane his whole picture), nest (endless zoom: a scene inside a detail of the scene before)
  CROWD       field (a thousand small drawings that stand in depth, in one call)
  PANEL       revolve (a wall that turns and has something else on its back)
  SHUTTER     shutter(f): real motion blur for thin fast ink, no combs"""
import contextlib, math, sys
import numpy as np, cv2
import motion as M
from motion import *
# ---------------------------------------------------------------- curves
def _h5(u, h, p, q, v, w): """quintic from p to q with speeds v, w and no acceleration at the ends"""; a = q - p; return p + v * h * u + (10 * a - 6 * v * h - 4 * w * h) * u ** 3 + (-15 * a + 8 * v * h + 7 * w * h) * u ** 4 + (6 * a - 3 * v * h - 3 * w * h) * u ** 5
def glide(t, *k):
    """like keys(), but it flows THROUGH the poses in between and only stops at the ends and where a value repeats. (time, value) or (time, value, 'stop')"""
    if t <= k[0][0]: return np.array(k[0][1], float) if np.ndim(k[0][1]) else float(k[0][1])
    if t >= k[-1][0]: return np.array(k[-1][1], float) if np.ndim(k[-1][1]) else float(k[-1][1])
    T = np.array([q[0] for q in k], float); P = np.array([np.atleast_1d(np.asarray(q[1], float)) for q in k]); i = int(np.searchsorted(T, t, 'right')) - 1
    def v(j):
        if j in (0, len(k) - 1) or len(k[j]) > 2: return np.zeros(P.shape[1])
        h0, h1 = T[j] - T[j - 1], T[j + 1] - T[j]; d0, d1 = (P[j] - P[j - 1]) / h0, (P[j + 1] - P[j]) / h1; w0, w1 = 2 * h1 + h0, h1 + 2 * h0; ok = d0 * d1 > 0; return np.where(ok, (w0 + w1) / np.where(ok, w0 / np.where(ok, d0, 1) + w1 / np.where(ok, d1, 1), 1), 0.)
    h = T[i + 1] - T[i]; o = _h5((t - T[i]) / h, h, P[i], P[i + 1], v(i), v(i + 1)); return o if np.ndim(k[0][1]) else float(o[0])
def antic(x, k=.10, a=.26): """0..1 with a small step back first: it gathers itself, then goes""" ; x = cl(x); return -k * ease(x / a) if x < a else -k + (1 + k) * ease((x - a) / (1 - a))
def land(t, d=.6, over=.05, n=1.): """0..1: travels for d seconds, passes the mark by `over`, sits down. For things with weight that are carried, not dropped"""; return glide(t, (0, 0.), (d, 1 + over, 0), (d + .22 * n, 1 - over * .22, 0), (d + .42 * n, 1.))
def follow(f, t, lag=.09, z=.45, n=20):
    """what a loose thing does when its holder moves as f(t): it is late, then swings past and settles (second-order follow-through). lag = seconds, z below 1 = it overshoots"""
    w = 1.6 / max(lag, 1e-3); T = 5.2 / (z * w); s = (np.arange(n) + .5) / n * T; wd = w * math.sqrt(max(1e-4, 1 - z * z)); g = np.exp(-z * w * s) * np.sin(wd * s); g /= g.sum(); return sum(np.asarray(f(t - a), float) * b for a, b in zip(s, g))
def stagger(i, n, total, power=.75): """start of the i-th of n arrivals inside `total` seconds: first one alone, the rest gather pace (power < 1) or trickle out (> 1)"""; return total * (i / max(1, n - 1)) ** power
def toss(p, q, u, h=1.2, turn=0.): """thrown from p to q, u 0..1 in real time: straight across, a true parabola up and down"""; p, q = np.asarray(p, float), np.asarray(q, float); return p + (q - p) * u + np.array((0, 0, 4 * h * u * (1 - u)))
def bell(x): x = cl(x); return 16 * x * x * (1 - x) * (1 - x)
# ---------------------------------------------------------------- outlines that turn into each other
def resample(P, n): P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, P[:, i]) for i in range(P.shape[1])], 1)
def rect(w, h, r=0.):
    """clockwise from the middle of the bottom edge; r = corner radius"""
    w, h = w / 2, h / 2; r = min(r, w, h); a = [(0, -h)]
    for cx, cz, s in ((-w + r, -h + r, 270), (-w + r, h - r, 180), (w - r, h - r, 90), (w - r, -h + r, 0)): a += [(cx + r * math.cos(math.radians(s - g)), cz + r * math.sin(math.radians(s - g))) for g in (np.linspace(0, 90, 9) if r > 0 else (0,))]
    return np.array(a + [(0, -h)])
def pin(h=1.): """a map pin, tip at (0, 0), clockwise from the tip; h = height"""; r = .31; cz = 1 - r; a = math.asin(r / (cz + .06)); R = [(r * math.cos(b), cz + r * math.sin(b)) for b in np.linspace(math.pi + a, -a, 40)]; return np.array([(0, 0), *R, (0, 0)]) * h
def circle(r, n=60): a = np.linspace(-math.pi / 2, -math.pi * 2.5, n); return np.c_[np.cos(a) * r, np.sin(a) * r]
def house(w, h, roof=.36): w = w / 2; return np.array([(0, 0), (-w, 0), (-w, h * (1 - roof)), (0, h), (w, h * (1 - roof)), (w, 0), (0, 0)])
class Loop:
    """an outline as its own movement: direction and length along the way, instead of points. That is why it can unroll. pts (n, 2) in shape units, closed or open; start = where it opens"""
    def __init__(s, pts, n=260): P = resample(pts, n); d = np.diff(P, axis=0); s.n = n; s.L = float(np.hypot(*d.T).sum()); s.th = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); s.c = (P[1:] + P[:-1]).mean(0) / 2; s.P = P; s.closed = np.hypot(*(P[0] - P[-1])) < 1e-6 * s.L + 1e-9
def become(A, B, u, mid=None, wave=.34, line=0., whip=.0, sym=True, direct=False):
    """the pen line between drawing A (u=0) and drawing B (u=1): (n, 2) points about their own middle. It opens at the start point, runs straight, closes again.
    mid = length of the straight line (units), line = its angle, whip = a ripple that runs along it, sym = both ends open together (calm) or one end after the other (a rope), direct = no straight line in between, A bends into B"""
    n = A.n - 1; s = (np.arange(n) + .5) / n; k = 1 - np.abs(2 * s - 1) if sym else s; e5 = lambda x: (lambda x: x ** 3 * (x * (6 * x - 15) + 10))(np.clip(x, 0, 1)); off = 2 * math.pi * round((np.median(A.th) - np.median(B.th)) / (2 * math.pi)); tb = B.th + off
    if direct: b = e5((u - wave * k) / (1 - wave)); th = A.th * (1 - b) + tb * b; L = lerp(A.L, B.L, ease(u))
    else:
        ln = line + 2 * math.pi * round((np.median(A.th) - line) / (2 * math.pi)); a = e5((u / .56 - wave * k) / (1 - wave)); b = e5(((u - .44) / .56 - wave * (1 - k if sym else k)) / (1 - wave)); th = (A.th * (1 - a) + ln * a) * (1 - b) + tb * b; L = glide(u, (0, A.L), (.5, mid or (A.L + B.L) / 2), (1, B.L))
        if whip: th = th + whip * np.sin(7.5 * s - 9 * u) * bell(u)
    P = np.r_[np.zeros((1, 2)), np.cumsum(np.c_[np.cos(th), np.sin(th)] * (L / n), axis=0)]
    if A.closed and B.closed: g = P[-1] * (ease(1 - u * 5) if u < .5 else ease(u * 5 - 4)) if not direct else P[-1]; P = P - np.linspace(0, 1, n + 1)[:, None] * g     # what little it misses when it closes is shared by the whole line
    return P - (P[1:] + P[:-1]).mean(0) / 2
def loft(Q, pos, R=None, k=1.): """flat points (x, z) -> room points at pos"""; Q = np.asarray(Q, float); P = np.c_[Q[:, 0] * k, np.zeros(len(Q)), Q[:, 1] * k]; return (P if R is None else P @ R.T) + np.asarray(pos, float)
def paper(c, P3, a=1., col=CARD): """dark paper inside a closed line"""; a > .02 and c.fill(c.px(P3), col, a)
# ---------------------------------------------------------------- camera
def aim(c, P, sx, sz, dist, yaw=0., pitch=0.):
    """point the drawings' camera so that room point P is seen at screen place (sx, sz) (units from the middle of the frame, as on the stage) from `dist` units away. At dist 14 one unit is one unit. Key sx, sz, dist (as a power!), yaw, pitch and the move is always framed"""
    P = (np.asarray(P, float) - c.oP) @ c.oR.T + c.oP; R = rot(yaw, pitch); d = np.array((sx / D * dist, dist, sz / D * dist)); q = P - R @ d; c.cam((q[0], q[1] + D, q[2]), yaw, pitch)
def zoomto(a, b, e): """distance between a and b so that the picture grows evenly"""; return a * (b / a) ** e
def npath(c, P, col=WH, w=14, p=1., p0=0., seed=0, near=1.6, wmax=2.4):
    """a stroke that may pass the lens: cut at the near plane, never smeared across the picture"""
    P = np.asarray(P, float); d = ((P - c.oP) @ c.oR.T + c.oP - c.cp) @ c.cr.T; ok = d[:, 1] > near
    if not ok.any(): return
    if ok.all(): q, y = c._p(P); c.pen(q, col, w * float(np.clip(D / np.median(y) * c.cf, .1, wmax)), p, seed, p0); return
    P = resample(P, 160) if len(P) < 160 else P; d = ((P - c.oP) @ c.oR.T + c.oP - c.cp) @ c.cr.T; ok = d[:, 1] > near; i = 0
    while i < len(P):
        if not ok[i]: i += 1; continue
        j = i
        while j < len(P) and ok[j]: j += 1
        if j - i > 2: q, y = c._p(P[i:j]); c.pen(q, col, w * float(np.clip(D / np.median(y), .1, wmax)), 1, seed + i)
        i = j
LIFT = []                                     # crane keys: (reel second, units up, seconds)
def lift(t, z, d=1.): """from second t the whole camera rises to z units (he sinks out of the bottom of the frame, the set above comes down). Needs rig()"""; LIFT.append((t, z, d))
def lifted(T):
    z = 0.
    for t, z1, d in sorted(LIFT):
        if T >= t: z += (z1 - z) * (ease((T - t) / d) if d > 0 else 1.)
    return z
def rig(room=.72):
    """call once at the top of a reel file: lets lift() move his picture and the room behind it with true parallax. The drawings follow by themselves when the shot calls lens(c) or aim()"""
    import vert; LIFT.clear(); CLOSE.clear(); TAME.clear(); v0, r0 = getattr(vert, '_flow', (vert.view, vert.viewr)); vert._flow = (v0, r0); nm = vert.R['name']
    def soft(T):                                                                 # the stage switches from following his head to standing still within three frames; inside a closeup() it takes the whole move
        g = [M.ease((T - a) / i) * (1 - M.ease((T - b) / o)) for a, b, i, o in CLOSE if a <= T <= b + o]
        if not g or vert.R['name'] != nm: return v0(T)
        w = vert.wide; vert.wide = lambda t: 1 - g[0]
        try: return v0(T)
        finally: vert.wide = w
    def v(T): q = soft(T); z = lifted(T) if vert.R['name'] == nm else 0.; return q if z == 0 else np.array([[1, 0, 0], [0, 1, z * 200.], [0, 0, 1]]) @ q
    def r(T): q = r0(T); z = lifted(T) if vert.R['name'] == nm else 0.; return q if z == 0 or vert.camera(T)[0] >= vert.S0 else np.array([[1, 0, 0], [0, 1, z * 200. * (room - 1)], [0, 0, 1]]) @ q      # viewr starts from his view, which is lifted already: the room rises less than he sinks
    l0 = M._flow_lit = getattr(M, '_flow_lit', M.lit); M.lit = lambda T: l0(T) * (1 - day(T)) if CLOSE and vert.R['name'] == nm else l0(T)
    if _tame not in M.HOOKS['room']: M.HOOKS['room'].append(_tame); M.HOOKS['ink'].append(_tame_glow)
    vert.view = v; M.VIEW, M.VIEWR = v, r
LAMP = {}
CLOSE = []                                    # (in, out, seconds in, seconds out)
def closeup(a, b, back=1., i=.5, o=.5, lamp=(.1, .8)):
    """a short close-up in daylight in the middle of drawn shots: at a the camera goes in to his face and the room lights up, at b it comes out again to size `back`. Shots that call with_him() let their drawings pass overhead on the way in and bring them back on the way out. lamp = when the light comes up on the way in (start, length; parts of i): late, (.62, .5), where the footage cuts his hair off, so the edge stays in the dark"""; import vert; vert.cam(a, vert.S0, d=i); vert.cam(b, back, d=o); CLOSE.append((a, b, i, o)); LAMP[a] = lamp
def day(T): return max([0.] + [M.ease((T - a - LAMP[a][0] * i) / (LAMP[a][1] * i)) * (1 - M.ease((T - b) / (.75 * o))) for a, b, i, o in CLOSE])
def with_him(c, T):
    """call at the top of a shot that touches a closeup(): everything it draws is carried by the camera on him, whatever camera the shot itself uses"""
    for a, b, i, o in CLOSE:
        if a < T < b + o:
            v, p, q = M.VIEW(T), M.VIEW(a), M.VIEW(b + o); u = M.ease((T - a - i) / max(.05, b - a - i)); y = lambda m: m[1, 2] + 640 * m[0, 0]; s0 = p[0, 0] * (q[0, 0] / p[0, 0]) ** u; k = v[0, 0] / s0; yr = lerp(y(p), y(q), u); f0 = type(c)._p.__get__(c)
            def f(P): q_, d = f0(P); return np.c_[(q_[:, 0] - M.W / 2) * k + M.W / 2, (q_[:, 1] - yr) * k + y(v)], d / k
            c._p = f; return k
    c.__dict__.pop('_p', None); return 1.
def clear_band(c, keep, T, up=110, down=150, soft=110):
    """what was just drawn melts away where his caption stands; keep = c.im before it was drawn"""
    import vert; y = np.arange(c.im.shape[0], dtype=np.float32) / c.K - vert.capy(T); m = np.clip((y + up + soft) / soft, 0, 1) * np.clip((down + soft - y) / soft, 0, 1); j = np.nonzero(m > 0)[0]
    if len(j): m = (m * m * (3 - 2 * m))[j, None, None]; c.im[j] = (c.im[j] * (1 - m) + keep[j] * m).astype(np.uint8)
TAME = []
def tame(a, b, k=.33, f=.7):
    """between reel seconds a and b the green light of the drawings on the room is k weaker (the ink itself stays)"""; TAME.append((a, b, k, f))
def _k(T): return max([0.] + [k * M.ease((T - a) / f) * (1 - M.ease((T - b) / f)) for a, b, k, f in TAME])
_LG = np.float32(M.GRN) / max(M.GRN)
def _tame(bg, x):
    k = _k(x['T'])
    if k < .01: return bg
    q = bg.astype(np.float32); g = np.maximum(0, q[..., 1] - np.maximum(q[..., 0], q[..., 2])) * (k / (1 - max(_LG[0], _LG[2]))); return np.clip(q - g[..., None] * _LG, 0, 255).astype(np.uint8)
def _tame_glow(bg, x):
    k = _k(x['T'])
    if k < .01: return bg
    return cv2.subtract(bg, cv2.resize((cv2.GaussianBlur(x['light'], (0, 0), 26) * .22 * k).clip(0, 255).astype(np.uint8), (bg.shape[1], bg.shape[0]), interpolation=cv2.INTER_LINEAR))
def hide_cuts(a=.055, d=.9, close=1.45):
    """call last in a reel file. Every cut in his take that has no camera move over it gets a small one, already running when the cut comes, in the direction in which his head changes size there: the jump reads as the camera's. Returns the cuts it covered"""
    import vert; R = vert.R; h = np.load(M.LF + '/head.npz')['h']; w = h[:, 3] - h[:, 2]; K = sorted(vert.CAM); o = []
    for n0, fa, fb, _ in R['seg'][1:]:
        t = n0 / M.F; p = [k for k in K if k[0] <= t]; q = [k for k in K if k[0] > t]; s = vert.camera(t)[0]
        if (p and t < p[-1][0] + p[-1][3] * .8) or (q and q[0][0] - t < .3) or s > close: continue
        f0 = R['fr'][n0 - 1]; g = np.nanmedian(w[fa:fa + 6]) / max(1., np.nanmedian(w[max(0, f0 - 6):f0 + 1])); k = 1 + a * (1 if g >= 1 else -1); s1 = s * k if .8 < s * k < 1.3 else s / k; x = vert.camera(t)[1]; vert.CAM.append((t - d * .42, s1, x, d)); o.append((round(t, 2), round(g, 2), round(s1, 2)))
    return o
# ---------------------------------------------------------------- many small drawings that stand in depth
def field(c, strokes, P, size, col=WH, w=13, a=1., fill=True, order=None, wmin=1.):
    """the same small drawing (list of (x, z) strokes, foot at z=0) standing at every point of P. size and a (how bright) may be arrays. Far ones first. About 15 ms per 1,000"""
    q, y = c._p(P); n = len(q); sz = np.broadcast_to(np.asarray(size, float), n); al = np.broadcast_to(np.asarray(a, float), n); k = D / y * c.cf; h = sz * k * Z; ok = (q[:, 0] > -h) & (q[:, 0] < M.W + h) & (q[:, 1] > -h * .2) & (q[:, 1] - h * 1.3 < M.H) & (al > .03) & (y > 1.2) & (h > 3); i = np.nonzero(ok)[0]; i = i[np.argsort(-y[i])]; S_ = [np.asarray(s, float) * (1, -1) for s in strokes]; C = np.asarray(col, float); C = np.broadcast_to(C, (n, 3)) if C.ndim == 1 else C
    def f(im):
        for j in i:
            b = q[j] * c.K; g = h[j] * c.K; cc = tuple(CARD[m] + (C[j][m] - CARD[m]) * al[j] for m in range(3)); th = max(int(wmin), int(round(w * k[j] * c.K * min(1.4, .5 + .5 * sz[j])))); I = [np.ascontiguousarray(np.round((s * g + b) * 16).astype(np.int32)) for s in S_]
            if fill and g > 5: cv2.fillPoly(im, [I[0]], CARD, cv2.LINE_AA, 4)
            cv2.polylines(im, I if g > 9 else I[:1], False, cc, th, cv2.LINE_AA, 4)
    c._do(f)
# ---------------------------------------------------------------- a wall that turns
@contextlib.contextmanager
def turned(c, pivot, R):
    """everything drawn inside is turned about pivot as one piece: people, icons, lettering, solids. with turned(c, P, rot(yaw)): ..."""
    k = c.oR, c.oP; c.oR = R; c.oP = np.asarray(pivot, float); yield; c.oR, c.oP = k
def set_turn(c, pos, ang, front, back):
    """a whole little stage set on a turntable wall: front() in view, or back() once it has swung round (drawn as if it stood facing the lens at pos)"""
    v = np.asarray(pos, float) - c.cp; n = rot(ang) @ np.array((0, -1., 0)); f = n @ v < 0
    with turned(c, pos, rot(ang if f else ang - math.pi)): (front if f else back)()
def revolve(c, pos, ang, front, back, R0=None):
    """a panel turning about its own upright axis. front(R) and back(R) draw on it with the rotation they get; only the side that looks at the lens is drawn, and the back is not mirrored"""
    pos = np.asarray(pos, float); R = rot(ang) if R0 is None else R0 @ rot(ang); n = R @ np.array((0, -1., 0)); v = pos - (c.cp - c.oP) @ c.oR - c.oP; (front(R) if n @ v < 0 else back(R @ rot(math.pi)))
# ---------------------------------------------------------------- shutter
def shutter(k=4):
    """decorator under @shot: when the engine blurs a frame it takes 8 pictures; ink that moves more than its own width between two of them shows as a comb. This takes k more in between. Costs only on the fast frames"""
    def deco(f):
        def g(c, t):
            x = c.T * M.F; mid = abs(x - round(x)) > .012 and c.im.shape[0] != M.LH
            if not mid: return f(c, t)
            keep = c.im.copy(); acc = np.zeros(keep.shape, np.uint16); T0 = c.T; st = .55 / M.F / 8 / k; L = len(c.later); F_ = len(c.fx); tp = len(c.tips)
            for j in range(k):
                c.im[:] = keep; del c.later[L:], c.fx[F_:], c.tips[tp:]; c.T = T0 + (j - (k - 1) / 2) * st; c.n = 0; c.orbit(); c.cam(); f(c, max(0., t + (j - (k - 1) / 2) * st)); acc += c.im
            c.im[:] = (acc // k).astype(np.uint8); c.T = T0
        g.__name__ = f.__name__; g.__module__ = f.__module__; return g
    return deco
# ---------------------------------------------------------------- small helpers that every reel needs
def still(c): """no built-in drift: the shot's own camera is exact, so the next shot can take over to the pixel"""; c.oR = np.eye(3)
def ride(c, T, t0, k=1.):
    """the drawings travel with his picture when the camera goes in or out (true dolly: what stands beside him grows and leaves the frame with him). starts at reel second t0, nothing changes before it. k below 1 = they stand further back and move less"""
    if T <= t0: return
    v, w = M.VIEW(T), M.VIEW(t0); a = (v[0, 0] / w[0, 0]) ** k; y0 = v[1, 2] + 640 * v[0, 0]; h0 = w[1, 2] + 640 * w[0, 0]; c.cam((0, 0, 0), 0, 0, a); yb = (y0 - M.H / 2) - (h0 - M.H / 2) * a; c.cp = c.cp + np.array((0, 0, yb / (M.Z * a)))
@contextlib.contextmanager
def only_above(c, z, y=0.):
    """what is drawn inside cannot be seen below height z (behind a counter, out of a slot, under the edge of a frame)"""
    j = int(np.clip(c.px((0, y, z))[0, 1] * c.K, 0, c.im.shape[0])); keep = c.im[j:].copy(); yield; c.im[j:] = keep
def flat(k): """squash everything drawn inside turned() to k of its height: a set that folds shut"""; return np.diag([1., 1., max(k, 1e-3)])
def above(P, z0):
    """the pieces of a line that stick out above height z0 (something coming up out of a slot)"""
    P = np.asarray(P, float); P = resample(P, max(60, len(P))); ok = P[:, 2] > z0; o = []; i = 0
    while i < len(P):
        if not ok[i]: i += 1; continue
        j = i
        while j < len(P) and ok[j]: j += 1
        if j - i > 1: o.append(P[i:j])
        i = j
    return o
def smooth(P, n=2):
    """rounds the corners of a rough outline (Chaikin)"""
    P = np.asarray(P, float); cl_ = np.allclose(P[0], P[-1])
    for _ in range(n): a, b = P[:-1], P[1:]; q = np.empty((2 * len(a), P.shape[1])); q[0::2], q[1::2] = .75 * a + .25 * b, .25 * a + .75 * b; P = np.r_[P[:1], q, P[-1:]] if not cl_ else np.r_[q[:1] * .5 + q[-1:] * .5, q, q[:1] * .5 + q[-1:] * .5]
    return P
HANDSET = smooth([(0, .30), (-1.0, .22), (-1.2, -.5), (-2.3, -.55), (-2.45, .2), (-2.0, .86), (-1.0, 1.08), (0, 1.12), (1.0, 1.08), (2.0, .86), (2.45, .2), (2.3, -.55), (1.2, -.5), (1.0, .22), (0, .30)])
def coil(a, b, r=.16, n=12, sag=.8, p=1.):
    """telephone cord from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); s = np.linspace(0, p, max(12, int(n * 14 * p))); X = a + (b - a) * s[:, None]; X[:, 2] -= sag * 4 * s * (1 - s); e = np.minimum(1, np.minimum(s, 1 - s) * 9); w = 2 * math.pi * n * s; return X + np.c_[np.sin(w) * r * .9 * e, 0 * s, (np.cos(w) - 1) * r * e]
def voice(T, d=0.):
    """how loud he really is at reel second T - d (0..1): his own voice can move the drawing"""
    import vert
    if vert.R.get('_env') is None: q, sr = vert.sound(); q = np.abs(q.astype(np.float32)).mean(1); h = sr // 100; e = q[:len(q) // h * h].reshape(-1, h).mean(1); e = np.convolve(e, np.hanning(7) / np.hanning(7).sum(), 'same'); vert.R['_env'] = np.clip(e / np.percentile(e, 97), 0, 1)
    e = vert.R['_env']; return np.interp((np.asarray(T, float) - d) * 100, np.arange(len(e)), e)
