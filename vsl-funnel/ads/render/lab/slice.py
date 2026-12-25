"""SLICE: the running video is a pie. A round piece of the real picture lies on the table as a solid, thick pie: its top is the live footage (room and light keep running), its rim a drawn crust, its inside green with coins. It can be cut into wedges, and every wedge is a real solid in 3D that slides out, hangs on a fork, is bitten off, comes back, while its own piece of the room keeps running on top of it. He is never cut: he stands in front, whole.
    import slice as SL;  SL.install();  P = SL.Pie(1080, 2830, 930)
    P.dish(c);  P.rest(c, [0, 1, 1, 0, ...]);  P.piece(c, i, SL.G(d=(x, y, z), rot=.., tilt=.., k=..), bite=.3)
Space of the pie: canvas px about its middle, x right, y up, z toward us (0 = the video, -th = the dish). See slice.md"""
import math, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../longform', HERE + '/../longform/sims', HERE]
import motion as M; from motion import cl, ease, lerp
import blend_ink as B, giant_ink as GI, giant_ink_parts as P, slice_cast as S
WH, GRN, RED, CARD = M.WH, M.GRN, M.RED, M.CARD; pi = math.pi; V3 = P.V3
LF = M.LF; F0, SIG = 5200., .62; NOW = {}; ON = [lambda T: True]            # ON[0](T): is the picture a pie now (else the untouched footage)
# ---------------------------------------------------------------- the picture of this moment without him
_PL = {}
def plate(T, size):
    """the empty room exactly behind the running picture"""
    if 'p' not in _PL: _PL['p'] = cv2.imread(LF + '/room/plate.png')
    import room; O = M.office(); K = size[0] / 2160; H = np.diag([K, K, 1.]) @ M.VIEW(T) @ np.diag([4., 4., 1.]) @ O.pose(M.SRCF(T)) @ np.array([[1., 0, 0], [0, 1, room.EXT], [0, 0, 1]]); p = _PL['p']; q = (.5, 'h') if K < .3 else (1, 'p')
    if q[1] not in _PL: _PL['h'] = cv2.resize(p, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); 
    if q[1] == 'h': return cv2.warpPerspective(_PL['h'], H @ np.array([[4., 0, 1.5], [0, 4., 1.5], [0, 0, 1]]), size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.warpPerspective(p, H, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def _room(bg, ctx):
    T = ctx['T']; NOW.clear()
    if not ON[0](T): NOW['raw'] = bg.copy(); return bg
    im, m, sz = RAW[0] if RAW[0].shape == bg.shape else ctx['him'], ctx['matte'], ctx['size']; K = ctx['K']      # (the untouched picture: the work on his hair has coloured the wall beside it)
    e = max(3, int(26 * K) | 1); a = cv2.dilate(np.uint8(m > .03), np.ones((e, e), np.uint8)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), 7 * K); p = plate(T, sz)
    # the plate takes over the light of this very frame (auto exposure, clouds): the ratio is measured where both are seen, very soft
    s = 8; q = (sz[0] // s, sz[1] // s); d = lambda v: cv2.resize(v, q, interpolation=cv2.INTER_AREA); w = np.float32(d(a) < .02); y0 = int(max(0, M.VIEW(T)[1, 2] * K / s)) + 1; w[:y0] = 0; A_, B_ = d(im).astype(np.float32), d(p).astype(np.float32); g = lambda v: cv2.GaussianBlur(v, (0, 0), 200 * K / s * 1.4); n = g(w) + 1e-3; r = (g(A_ * w[..., None]) + .5) / (g(B_ * w[..., None]) + .5) * 1.; r = np.where(n[..., None] > .02, r, 1.).clip(.8, 1.25); p = (p * cv2.resize(np.float32(r), sz)).clip(0, 255).astype(np.uint8)
    NOW.update(im=cv2.blendLinear(p, im, a, 1 - a), sz=sz, K=K); o = np.zeros_like(bg); o[:] = PAPER; return o
PAPER = (13, 10, 8)
def _ink(bg, ctx):
    if 'im' in NOW: NOW['dark'] = 1 - np.clip((cv2.resize(bg, (bg.shape[1] // 8, bg.shape[0] // 8), interpolation=cv2.INTER_AREA).max(2).astype(np.float32) - 60) / 90, 0, 1)
    return bg
def _him(im, ctx):
    """where a piece of the room is gone it is black behind him: the light of the white wall comes out of the fringe of his hair there"""
    if 'dark' not in NOW: return im
    k = cv2.GaussianBlur(NOW['dark'], (0, 0), max(.6, 36 * ctx['K'] / 8))
    if k.max() < .05: return im
    import matte; i2 = matte.clean_edge(im, {**ctx, 'L': 1.}); k = cv2.resize(k, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR); return cv2.blendLinear(i2, im, k, 1 - k)
def _final(im, ctx): return NOW['raw'] if 'raw' in NOW else im
RAW = [None]
def _compose(im, m, T, K, raw=None): RAW[0] = im if raw is None else raw; return _old(im, m, T, K, raw)
_old = M.compose
def install(): M.compose = _compose; M.FX = False; M.DRIFT = 0.; M.HOOKS['room'].append(_room); M.HOOKS['ink'].append(_ink); M.HOOKS['him'].append(_him); M.HOOKS['final'].append(_final)
# ---------------------------------------------------------------- the solid
class G:
    """where a wedge is: d = shift (x right, y up, z toward us), turn = flat turn (anticlockwise), tilt = about its own long axis, tip = tip down / up, k = size; it turns about `piv` (distance from the middle along the wedge, 0..1 of R)"""
    def __init__(s, d=(0, 0, 0), turn=0., tilt=0., tip=0., k=1., piv=.6): s.d, s.turn, s.tilt, s.tip, s.k, s.piv = np.array(d, float), turn, tilt, tip, k, piv
def _rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def _ax(u, a): return P.rot_about(u, a)
_TX = {}
class Pie:
    def __init__(s, cx, cy, R, w=92., th=200., n=8, a0=pi / 8, crust=CARD): s.cx, s.cy, s.R, s.w, s.th, s.n, s.a0, s.crust = cx, cy, R, w, th, n, a0, crust; s.da = 2 * pi / n; s.nb = 7; s.o = np.zeros(3); s.rot = 0.
    def ang(s, i): return s.a0 + i * s.da
    def prj(s, X): X = np.asarray(X, float).reshape(-1, 3) + s.o; k = F0 / (F0 - np.minimum(X[:, 2], F0 * .8)); return np.stack([s.cx + X[:, 0] * k, s.cy - (X[:, 1] + SIG * X[:, 2]) * k], 1)
    def pol(s, r, a, z=0.): r, a, z = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float), np.asarray(z, float)); return np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    def mover(s, i, g):
        """G -> function that carries points of wedge i"""
        if g is None: return lambda X: np.asarray(X, float)
        am = s.ang(i) + s.da / 2; u = np.array((math.cos(am), math.sin(am), 0)); v = np.array((-u[1], u[0], 0)); R_ = _rz(g.turn) @ _ax(v, g.tip) @ _ax(u, g.tilt); p = u * g.piv * s.R + (0, 0, -s.th * .5); return lambda X: (np.asarray(X, float) - p) @ R_.T * g.k + p + g.d
    def scallop(s, a, r=None):
        """radius of the outer edge of the crust: every slice carries whole crimps"""; u = (np.asarray(a) - s.a0) / s.da * s.nb; return s.R + s.w * (.80 + .26 * np.abs(np.sin(pi * u)) ** .8)
    def _bite(s, i, a, bite): return np.zeros_like(a) if bite <= 0 else s.R * bite * (1 + .10 * np.abs(np.sin((a - s.ang(i)) / s.da * pi * 2.5)) - .05 + .06 * np.cos((a - s.ang(i)) / s.da * pi * 2))
    # -- faces
    def face(s, K):
        """the inside: a slab of real room on top (its colours are put in live), coins in the filling, a crust round the outside and below"""
        if K in _TX: return _TX[K]
        k = max(.3, K) * 1.; L, H = s.R + s.w * .9, s.th; W_, H_ = int(L * k), int(H * k); q = np.zeros((H_, W_, 3), np.uint8); q[:] = CARD; m = lambda *p: tuple(int(round(v * k * 16)) for v in p); g = np.random.default_rng(5); r = 27.
        for row, y in ((0, 78), (1, 118)):
            for x in np.arange(40 + 24 * row, s.R - 16, 49.): x_, y_ = x + g.uniform(-5, 5), y + g.uniform(-4, 4); cv2.circle(q, m(x_, y_), int(r * k * 16), CARD, -1, cv2.LINE_AA, 4); cv2.circle(q, m(x_, y_), int(r * k * 16), GRN, max(1, round(6.5 * k)), cv2.LINE_AA, 4); cv2.ellipse(q, m(x_, y_), (int(r * .55 * k * 16),) * 2, 0, 200, 290, GRN, max(1, round(4 * k)), cv2.LINE_AA, 4)
        line = np.array([(0, H - 40), (s.R - 40, H - 40), (s.R - 4, H - 62), (s.R + 6, 60), (s.R + 6, 40)]); cv2.fillPoly(q, [np.int32(np.r_[line, [(L + 9, 40), (L + 9, H + 9), (-9, H + 9)]] * k * 16)], CARD, cv2.LINE_AA, 4); cv2.polylines(q, [np.int32(line * k * 16)], False, WH, max(1, round(7 * k)), cv2.LINE_AA, 4)
        _TX[K] = (q, k); return _TX[K]
    def slab(s, X0, X1, top, n=64):
        """colours of the real picture along a cut, a little darker: the thickness of the room"""
        K = NOW['K']; im = NOW['im']; u = np.linspace(0, 1, n)[:, None]; q = s.prj0(X0 * (1 - u) + X1 * u) * K; return cv2.remap(cv2.GaussianBlur(im, (0, 0), 6 * K) if False else im, np.float32(q[:, 0])[None], np.float32(q[:, 1])[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def prj0(s, X): o, s.o = s.o, np.zeros(3); q = s.prj(X); s.o = o; return q
    def wall(s, c, mv, a, r0=0., dim=1., flip=False, slab=40.):
        """the cut face along angle a (from r0 to the crust)"""
        L = s.R + s.w * .9; Q = mv(np.concatenate([s.pol(r0, a, 0), s.pol(L, a, 0), s.pol(L, a, -s.th), s.pol(r0, a, -s.th)]).reshape(-1, 3)); q = s.prj(Q); ar = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        if (ar if flip else -ar) <= 0: return
        def f(im):
            t, k = s.face(c.K); t = t.copy(); n = t.shape[1]; h = int(slab * k)
            if 'im' in NOW and NOW['im'].shape[1] == im.shape[1]: e = int(s.R * k); t[:h, :e] = cv2.resize((s.slab(np.array((0., 0, 0)), s.pol(s.R, a)[None] if np.ndim(a) else s.pol(s.R, a), None).astype(np.float32) * .80).astype(np.uint8), (e, h), interpolation=cv2.INTER_LINEAR)
            else: t[:h, :int(s.R * k)] = 175
            t = t[:, min(n - 2, int(r0 * k)):]; z = q * c.K; x0, y0 = np.maximum(np.floor(z.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(z.max(0)).astype(int) + 3, (im.shape[1], im.shape[0]))
            if x1 - x0 < 2 or y1 - y0 < 2: return
            H = cv2.getPerspectiveTransform(np.float32([[0, 0], [t.shape[1], 0], [t.shape[1], t.shape[0]], [0, t.shape[0]]]), np.float32(z - (x0, y0))); w = cv2.warpPerspective(t, H, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_AREA if c.K < .3 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.int32((z - (x0, y0)) * 16)], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; r = im[y0:y1, x0:x1]; r[:] = cv2.blendLinear(w, r.copy(), m, 1 - m)
        c._do(f); c.pen(q[[3, 2]], WH, 10, seed=5); c.pen(q[[1, 2]], WH, 9, seed=6)
    def rim(s, c, mv, a0, a1, g=None):
        """the outside of the crust, where we look at it from the front"""
        n = max(2, int((a1 - a0) / .03)); a = np.linspace(a0, a1, n); r = s.R + s.w * .84; T_, B_ = s.prj(mv(s.pol(r, a, -10))), s.prj(mv(s.pol(r * .965, a, -s.th))); e = np.diff(T_, axis=0); d = (B_ - T_)[:-1]; vis = e[:, 0] * d[:, 1] - e[:, 1] * d[:, 0] > 0
        i = 0
        while i < n - 1:
            if not vis[i]: i += 1; continue
            j = i
            while j < n - 1 and vis[j]: j += 1
            c.fill(np.r_[T_[i:j + 1], B_[i:j + 1][::-1]], s.crust); c.pen(B_[i:j + 1], WH, 11, seed=8)
            for x in np.arange(math.ceil((a[i] - s.a0) / s.da * s.nb * 1. - .5) + .5, (a[j] - s.a0) / s.da * s.nb, 1.): v = s.a0 + x * s.da / s.nb; q = s.prj(mv(np.array([s.pol(r, v, -42.), s.pol(r * .985, v + .012, -s.th * .62)]))); c.pen(q, CARD, 7, seed=int(x) % 50)
            i = j
    def top(s, c, mv, a0, a1, i=0, bite=0., lum=1.):
        """the video on it and the crimped edge"""
        n = max(3, int((a1 - a0) / .02)); a = np.linspace(a0, a1, n); full = a1 - a0 > 2 * pi - .01; r0 = s._bite(i, a, bite); inn = s.pol(r0, a); edge = s.pol(s.R + 6, a); poly = s.prj(mv(edge if full else np.r_[inn[::-1] if bite > 0 else np.zeros((1, 3)), edge]))
        sq = np.array([(-s.R, -s.R, 0), (s.R, -s.R, 0), (s.R, s.R, 0), (-s.R, s.R, 0)], float); A, B_ = s.prj0(sq), s.prj(mv(sq)); ident = np.abs(A - B_).max() < .01
        def f(im):
            K = c.K; z = poly * K; x0, y0 = np.maximum(np.floor(z.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(z.max(0)).astype(int) + 3, (im.shape[1], im.shape[0]))
            if x1 - x0 < 2 or y1 - y0 < 2: return
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.int32(np.round((z - (x0, y0)) * 16))], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; r = im[y0:y1, x0:x1]; src = NOW.get('im')
            if src is None or src.shape[1] != im.shape[1]: r[:] = (r * (1 - m[..., None]) + 200 * m[..., None]).astype(np.uint8); return
            if ident: w = src[y0:y1, x0:x1]
            else: H = cv2.getPerspectiveTransform(np.float32(A * K), np.float32(B_ * K - (x0, y0))); w = cv2.warpPerspective(src, H, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            if lum != 1: w = (w * np.float32(lum)).clip(0, 255).astype(np.uint8)
            r[:] = cv2.blendLinear(w, r.copy(), m, 1 - m)
        c._do(f); n2 = max(6, int((a1 - a0) / .008)); b = np.linspace(a0, a1, n2); out = s.pol(s.scallop(b), b, 8.); ins = s.pol(s.R + 5 * np.sin((b - s.a0) / s.da * s.nb * 2 * pi), b); qo, qi = s.prj(mv(out)), s.prj(mv(ins)); c.fill(np.r_[qo, qi[::-1]], s.crust); c.pen(qo, WH, 14, seed=2, wob=.5); c.pen(qi, CARD, 8, seed=3, wob=.4)
        for j in range(int(round((a1 - a0) / s.da * s.nb)) + 1):
            v = a0 + j * s.da / s.nb
            if full and j == 0 or (not full and j in (0, int(round((a1 - a0) / s.da * s.nb)))): continue
            u = np.linspace(0, 1, 7); q = s.prj(mv(s.pol(s.R + s.w * (.80 - .62 * u), v + .030 * np.sin(u * 2.4), 8.))); c.pen(q, CARD, 9, seed=j)
        if not full:
            for v in (a0, a1): c.pen(s.prj(mv(np.array([s.pol(s.R, v), s.pol(s.R + s.w * .80, v, 8.)]))), WH, 9, seed=4)
        if bite > 0: c.pen(s.prj(mv(inn)), CARD, 9, seed=9)
    def dish(s, c, a=1.):
        r = s.R + s.w * 1.32; b = np.linspace(0, 2 * pi, 90); q = s.prj(s.pol(r, b, -s.th - 6)); c.fill(q, mix(PAPER, (30, 25, 21), 1.)); c.pen(q, mix(PAPER, WH, .75 * a), 11, seed=1, wob=.4); q = s.prj(s.pol(r * .82, b, -s.th - 6)); c.pen(q, mix(PAPER, WH, .22 * a), 6, seed=1, wob=.4)
    def runs(s, have):
        """neighbouring slices that were never touched are one piece"""
        n = s.n; o = []
        if all(have): return [(s.a0, s.a0 + 2 * pi)]
        for i in range(n):
            if have[i] and not have[i - 1]:
                j = i
                while have[j % n]: j += 1
                o.append((s.ang(i), s.ang(j)))
        return o
    def rest(s, c, have):
        """what is still in the dish: walls first (they stand in the gaps), then every top"""
        I = lambda X: np.asarray(X, float); Rn = s.runs(have)
        for a0, a1 in Rn:
            if a1 - a0 < 2 * pi - .01: s.wall(c, I, a1); s.wall(c, I, a0, flip=True)
            s.rim(c, I, a0, a1)
        for a0, a1 in Rn: s.top(c, I, a0, a1)
    def piece(s, c, i, g, bite=0., lum=1., back=False):
        """one wedge anywhere in space"""
        mv = s.mover(i, g); a0, a1 = s.ang(i), s.ang(i + 1); q = s.prj(mv(np.array([s.pol(0, a0), s.pol(s.R, a0), s.pol(s.R, a1)]))); up = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0]) < 0
        def bottom(): b = np.linspace(a0, a1, 24); L = s.pol(s.R + s.w * .8, b, -s.th); q = s.prj(mv(np.r_[s.pol(s.R * bite, (a0 + a1) / 2, -s.th)[None], L])); c.fill(q, s.crust); c.pen(np.r_[q, q[:1]], WH, 13, seed=3)
        up or s.top(c, mv, a0, a1, i, bite, lum)
        if up: bottom() if False else None
        if bite > 0: b = np.linspace(a0, a1, 16); r = s._bite(i, b, bite); q0, q1 = s.prj(mv(s.pol(r, b))), s.prj(mv(s.pol(r, b, -s.th))); c.fill(np.r_[q0, q1[::-1]], CARD); c.pen(q1, WH, 9, seed=2)
        r0 = float(s._bite(i, np.array([a0]), bite)[0]); s.rim(c, mv, a0, a1); s.wall(c, mv, a1, r0); s.wall(c, mv, a0, r0, flip=True)
        if up: s.top(c, mv, a0, a1, i, bite, lum)
        else: bottom()
    def tip_at(s, i, g, r=0., z=0.): """canvas point of wedge i at radius r (0..1) in the state g"""; am = s.ang(i) + s.da / 2; return s.prj(s.mover(i, g)(s.pol(r * s.R, am, z)[None]))[0]
    def crack(s, c, a, p, w=9.):
        """the knife has gone through here: a dark line from the rim (p = 0) to the middle (1)"""
        if p > 0: q = s.prj(np.array([s.pol(s.R + s.w, a, 8.), s.pol((s.R + s.w) * (1 - p), a)])); c.pen(q, CARD, w, seed=7, wob=.3)
mix = M.mix
# ---------------------------------------------------------------- people and cutlery
def bar(s, u, away=(0, 1, 0)):
    """turn of a fist round a handle: s = 1 the hand on the right of the picture, u = where the tool points (body space)"""
    x = -s * P.unit(np.array(u, float)); a = np.array(away, float); a = P.unit(a - x * (a @ x)); return np.stack([x, a, np.cross(x, a)], 1)
FIST = ((1.15, 1.45, .8),) * 4; GRIP = V3(0, .30, .80)
class Man:
    """a figure at a place on the canvas: (px, py) = the middle of his head, hw = half the width of his head, both in canvas px; y = depth of his body in room units"""
    def __init__(s, c, px, py, hw, y=4., rig=None): s.c, s.y, s.rig = c, y, rig or S.investor; s.k = hw / M.Z * (M.D + y) / M.D; s.pos = M.at(px, py, y) - np.array((0, 0, 7.55)) * s.k
    def at(s, x, y, yb=-1.6): """body point that appears at canvas (x, y), yb in front of him (body units)"""; return (M.at(x, y, s.y + yb * s.k) - s.pos) / s.k
    def px(s, X): return s.c.px(np.asarray(X, float) * s.k + s.pos)[0]
    def hold(s, x, y, u, sd, yb=-1.8, g=1.15, away=(0, 1, 0)):
        """hand sd (1 = right of the picture) closed round a handle at canvas (x, y) that points along u -> dict for the pose"""; R = bar(sd, u, away); n = 'l' if sd > 0 else 'r'; return {'h' + n: s.at(x, y, yb) - R @ (GRIP * g), f'h{n}_R': R, 'curl_' + n: FIST, 'thumb_' + n: (.95, .9), 'hand': g}
    def pose(s, **kw): s.R = s.rig(**kw); return s.R
    def draw(s, only=None, w=12., paper=CARD, key=None, hide=()):
        """faces and hands are light paper with black lines, suits dark paper with white lines (a black face with white eyes on a black ground is a caricature nobody wants: never go back to that)"""
        R, c = s.R, s.c; inv = R.get('inv'); lid = R['q']['lid']; hs = set(hide) | ({'hat', 'band0', 'band1', 'mline_l', 'mline_r', 'nose'} if inv else set()); nap = inv and R['n']['napkin'] > .01
        for j, n in enumerate('rl'): hs |= {f'{k}_{n}' for k in ('eye', 'pupil', 'lid', 'lidline')} if lid[j] > .9 else {f'shut_{n}'} | ({f'lid_{n}', f'lidline_{n}'} if lid[j] < .03 else set())
        if nap: hs |= {'hanky', 'pocket'}
        if nap and R['n']['napkin'] > .97: hs |= {f'{k}_{n}' for k in ('edge', 'collar') for n in 'lr'} | {'shirt', 'tie', 'knot'}
        if inv and not nap: hs |= {'bib', 'ear2_l', 'ear2_r', 'neckband', 'fold0', 'fold1', 'fold2'}
        if inv and not R['n']['mono']: hs |= {'monocle', 'cord'}
        it = []; base = lambda n: n.split('_')[0]
        def add(model, parts, want, ink, fill):
            m = B.model(model) if model != 'gi_line' else GI.model(model); v = dict(parts); ok = [q for q in m.names if want(base(q)) and q not in hs and (only is None or only(q))]
            if ok: it.append(B.item(model, verts=np.concatenate([v[q] for q in m.names]), hide=set(m.names) - set(ok), pos=s.pos, scale=s.k, col=ink, paper=tuple(float(x) for x in fill), seed=3))
        fw = P.headframe(R['q'])[0] @ V3(0, -.13, 0); out_ = lambda L: [(n, np.asarray(v, float) + fw * (.85 if base(n) == 'mouth' else 1)) if base(n) in ('eye', 'pupil', 'lid', 'lidline', 'mouth') else (n, v) for n, v in L]; d, wt, ln = (out_(R[k]) for k in ('dark', 'white', 'line'))      # the eyes stand a little out of the face: a whole black outline round the white
        add('gi_dark', d, lambda n: n in FLESH, INK, SKIN); add('gi_dark', d, lambda n: n in ('mouth', 'pupil'), INK, INK); add('gi_dark', d, lambda n: n not in FLESH + ('mouth', 'pupil', 'tongue'), WH, paper)
        add('gi_white', wt, lambda n: n == 'eye', INK, GI.WHITE); add('gi_white', wt, lambda n: n == 'must', INK, INK); add('gi_white', wt, lambda n: n not in ('eye', 'must'), WH, GI.WHITE)
        add('gi_line', ln, lambda n: n in ('brow', 'shut', 'lidline') or n.startswith('nail'), INK, paper); add('gi_line', ln, lambda n: n == 'mline', SKIN, paper); add('gi_line', ln, lambda n: n not in ('brow', 'shut', 'lidline', 'mline') and not n.startswith('nail'), WH, paper)
        if inv: add('sl_dark', R['sdark'], lambda n: True, WH, paper); add('sl_white', R['swhite'], lambda n: True, WH, LINEN); add('sl_line', R['sline'], lambda n: n.startswith('comb'), WH, paper); add('sl_line', R['sline'], lambda n: n == 'cord', (128, 134, 138), paper); add('sl_line', R['sline'], lambda n: n in ('monocle', 'noseline') or n.startswith('fold'), INK, paper)
        GI.ink(c, it, w=GI.px(c, s.pos + np.array((0, 0, 7.5)) * s.k, w), key=key)
INK, SKIN, LINEN = (22, 17, 14), (222, 234, 241), (198, 206, 210); FLESH = ('head', 'ear', 'nose', 'lid', 'palm', 'thumb', 'f0', 'f1', 'f2', 'f3')
HAND = ('palm', 'thumb', 'f0', 'f1', 'f2', 'f3', 'nail0', 'nail1', 'nail2', 'nail3', 'cuff')
def hands(*sides, arm=False): return lambda n: n.split('_')[0] in HAND + (('arm',) if arm else ()) and n.split('_')[-1] in sides
def tool(c, kind, x, y, u, L=900., w=120., fill=CARD, p0=0., lw=13):
    """fork or knife in canvas px: (x, y) = its tip (between the tines), u = direction it points (x right, y down), L = whole length"""
    u = np.array(u, float); u /= np.hypot(*u); n = np.array((-u[1], u[0])); at = lambda a, b: np.array((x, y)) - u * a + n * b; Q = lambda P_: np.array([at(a, b) for a, b in P_])
    if kind == 'fork':
        W_ = w / 2; hd = [(w * 1.05, -W_), (w * 1.45, -W_), (w * 1.95, -W_ * .55), (w * 2.45, -W_ * .20), (L * .97, -W_ * .30), (L, 0), (L * .97, W_ * .30), (w * 2.45, W_ * .20), (w * 1.95, W_ * .55), (w * 1.45, W_), (w * 1.05, W_)]
        for i in range(4): b = -W_ + (i + .5) * w / 4; t = w * .085; q = Q([(w * 1.12, b - t), (w * .10, b - t * .8), (0, b), (w * .10, b + t * .8), (w * 1.12, b + t)]); c.fill(q, fill); c.pen(q, WH, lw * .75, seed=i, wob=.4)
        q = Q(P.curve(np.array(hd), 46)); c.fill(q, fill); c.pen(np.r_[q, q[:1]], WH, lw, seed=9, wob=.5)
    else:
        W_ = w / 2; bl = L * .60; q = Q(P.curve(np.array([(0, -W_ * .55), (w * .10, W_ * .25), (w * .55, W_ * .85), (w * 1.3, W_), (bl * .8, W_ * .95), (bl, W_ * .55)]), 30)); q = np.r_[Q([(bl, -W_ * .6), (w * .4, -W_ * .75)]), q]; c.fill(q, fill); c.pen(q, WH, lw, seed=2, wob=.5); h = P.curve(np.array([(bl - 4, W_ * .42), (bl + w * .3, W_ * .30), (L * .9, W_ * .55), (L, 0), (L * .9, -W_ * .55), (bl + w * .3, -W_ * .30), (bl - 4, -W_ * .42)]), 30); h = Q(h); c.fill(h, fill); c.pen(h, WH, lw, seed=3, wob=.5)
