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
BEAMS = lambda T: []; GLASS = lambda T: None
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
    m = lit_map(T, w, h, K); g = glass_mask(T, w, h, K); D = day(T, w, h, ctx['view']); a = (m * (1 - g))[..., None]; X, Y = _grid(w, h, K); o = bg.astype(np.float32) * (1 - a) + D.astype(np.float32) * a; air = np.zeros((h, w, 3), np.float32)
    for b in BEAMS(T):
        if b.k > .004: cx, cy = map(float, (b.a + b.b) / 2); d = np.hypot(X - cx, Y - cy); q = _fill(b.poly(), w // 2, h // 2, K / 2, 26.); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_LINEAR); air = np.maximum(air, (q * float(b.k) * np.exp(-d / 1500.) * .26)[..., None] * np.float32(b.col))
    return (o + air).clip(0, 255).astype(np.uint8)
@contextlib.contextmanager
def inside(c, tex=.13, paper=PAPER, soft=16.):
    """ink that lives behind the wall: seen only where light falls on the glass. tex = how much of the real wall stays visible in the glass"""
    keep, q = c.q, []; c.q = q; yield; c.q = keep; T = c.T
    def f(im):
        h, w = im.shape[:2]; K = c.K; m = light(T, w, h, K, soft) * glass_mask(T, w, h, K)
        if m.max() < .01: return
        o = np.empty_like(im)
        if w <= M.LW: o[:] = 0
        else: D = day(T, w, h).astype(np.float32); D = D - cv2.GaussianBlur(D, (0, 0), 60 * K) * .55; o[:] = (np.float32(paper) + D * tex).clip(0, 255).astype(np.uint8)
        [g(o, *a) for g, a in q]; im[:] = cv2.blendLinear(o, im, m, 1 - m)
    c._do(f)
def install():
    if on_room not in M.HOOKS['room']: M.HOOKS['room'].append(on_room)
