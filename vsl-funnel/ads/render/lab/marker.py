"""marker: the real marker strokes on a real whiteboard come off the board and act. How-to: marker.md

1  LIFT    ink = lift(picture, guides)                    every stroke -> a Stroke: its centre line, and the real ink along it as a ribbon (how much light it lets through, per colour)
2  TRACK   python3 marker.py track W/N                    where the board stands in every frame (it wobbles when he writes on it) -> $LF/room/board.npz
3  CLEAN   python3 marker.py clean F,F,F ...              the empty board from frames in which nothing is written, seen as one picture -> $LF/room/board_clean.png
4  DRAW    B.wipe(boxes) in daylight takes the real ink away and leaves his shadow and the reflections; B.put(c, stroke, path) lays the same real ink along any new path:
           blue on white by day (it multiplies, like ink does), chalk white or money green when the room is dark"""
import json, os, sys, math
import cv2, numpy as np
cv2.setNumThreads(1); LF, SRC = os.environ.get('LF', '.'), os.environ.get('SRC'); HALF = 13      # half the width of a ribbon in pixels of the 4K picture: a stroke is 7 to 11 wide


# ---------------------------------------------------------------- 1 lift
def density(im, keep=None, size=41):
    """picture (BGR, 4K) -> how much light the ink lets through (h, w, 3; 1 = bare board) and the bare board behind it. The board is smooth: it is worked out at a quarter of the size"""
    H, W = im.shape[:2]; n = (W // 4, H // 4); f = im.astype(np.float32) + 1; r = f[..., 2]; mx = cv2.resize(cv2.dilate(r, np.ones((5, 5), np.uint8)), n, interpolation=cv2.INTER_AREA); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size // 4 | 1,) * 2); close = cv2.GaussianBlur(cv2.erode(cv2.dilate(mx, e), e), (0, 0), 1.5); up = lambda v: cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)
    ink = (r / up(close) < .93).astype(np.uint8); w = (cv2.dilate(ink, np.ones((9, 9), np.uint8)) == 0).astype(np.float32); w = w if keep is None else w * keep; ws = cv2.resize(w, n, interpolation=cv2.INTER_AREA); fs = cv2.resize(f * w[..., None], n, interpolation=cv2.INTER_AREA); bg = np.zeros_like(fs); done = np.zeros_like(ws)
    for sg in (2.2, 5.5, 15.): b = cv2.GaussianBlur(ws, (0, 0), sg); c = cv2.GaussianBlur(fs, (0, 0), sg) / (b[..., None] + 1e-6); g = np.clip((b - .02) / .1, 0, 1) * (1 - done); bg += c * g[..., None]; done += g
    bg += close[..., None] * (1 - done[..., None]); bg = up(bg); return np.clip(f / bg, .02, 1.06), bg


def trace(T, pts, closed=False, step=2., soft=2, dense=False):
    """centre line of one stroke: the way of least resistance through the ink from guide point to guide point, then pulled onto the ridge and smoothed. dense: the guide points already are the line"""
    from skimage.graph import route_through_array
    d = np.clip(1 - T[..., 2], 0, 1); d = cv2.GaussianBlur(d, (0, 0), 1.6); P = np.asarray(pts, float); P = np.r_[P, P[:1]] if closed else P; x0, y0 = np.floor(P.min(0)).astype(int) - 40; x1, y1 = np.ceil(P.max(0)).astype(int) + 40; x0, y0 = max(0, x0), max(0, y0); q = d[y0:y1, x0:x1]; cost = 1 / (.02 + q / (q.max() + 1e-6)) ** 2; way = []
    for a, b in zip(P, P[1:]):
        if dense: way += [tuple(a), tuple(b)]; continue
        r, _ = route_through_array(cost, (int(round(a[1] - y0)), int(round(a[0] - x0))), (int(round(b[1] - y0)), int(round(b[0] - x0))), fully_connected=True, geometric=True); way += [(x + x0, y + y0) for y, x in r][1 if way else 0:]
    c = resample(np.array(way, float), 1.); c = smooth(c, soft + 1)
    for k in range(3):                                                     # pull it onto the darkest line across the stroke
        n = normals(c); o = np.arange(-5, 5.01, .5); X = c[:, None] + n[:, None] * o[None, :, None]; v = cv2.remap(d, np.float32(X[..., 0]), np.float32(X[..., 1]), cv2.INTER_LINEAR) ** 2 + 1e-4; c = smooth(c + n * ((v * o).sum(1) / v.sum(1))[:, None] * .8, soft)
    return resample(c, step)


def resample(c, step): L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; keep = np.r_[True, np.diff(L) > 1e-6]; L, c = L[keep], c[keep]; n = max(2, int(round(L[-1] / step)) + 1); u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, c[:, 0]), np.interp(u, L, c[:, 1])], 1)
def smooth(c, s):
    if len(c) < 5: return c
    k = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum(); m = 3 * s; a = 2 * c[0] - c[1:m + 1][::-1] if len(c) > m else np.repeat(c[:1], m, 0); b = 2 * c[-1] - c[-m - 1:-1][::-1] if len(c) > m else np.repeat(c[-1:], m, 0); q = np.r_[a, c, b]; return np.stack([np.convolve(q[:, i], k, 'valid') for i in (0, 1)], 1)
def normals(c): d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; return np.stack([-d[:, 1], d[:, 0]], 1)


class Stroke:
    """c = centre line on the board (n, 2), t = the real ink: (along, across, 3) share of light that comes through, L = length in board pixels, h = half its width"""
    def __init__(s, c, t, h=HALF): s.c, s.t, s.h = np.asarray(c, np.float32), np.asarray(t, np.float32), float(h); s.L = float(np.hypot(*np.diff(s.c, axis=0).T).sum()); s._p = {}
    def level(s, k):
        """the ink made smaller for a small picture, so that a thin stroke stays a thin even stroke"""
        i = int(np.clip(round(-math.log2(max(k, 1e-3))), 0, 3))
        if i not in s._p: h, w = s.t.shape[:2]; s._p[i] = s.t if i == 0 else cv2.resize(s.t, (max(3, w >> i | 1), max(2, h >> i)), interpolation=cv2.INTER_AREA)
        return s._p[i]
    def core(s):
        """how wide the ink is at half its strength, in board pixels"""
        if 'w' not in s._p: d = 1 - s.t.min(2); n = len(d) // 6; m = np.median(d[n:len(d) - n] if n else d, 0); i = np.nonzero(m >= m.max() / 2)[0]; s._p['w'] = (i[-1] - i[0] + 1) * (2 * s.h + 1) / len(m)
        return s._p['w']
    def bold(s, w):
        """the same ink, w times as wide, with an edge as crisp as before (a stroke that is only stretched goes soft)"""
        k = round(w * 20) / 20
        if k <= 1: return s
        if ('b', k) not in s._p: d = 1 - s.t; m = np.maximum(d.max((1, 2), keepdims=True), .05); m = cv2.GaussianBlur(np.repeat(m[:, :, 0], 3, 1), (0, 0), 6)[:, :1, None]; g = 1 + .9 * (k - 1); lum = d.max(2, keepdims=True); z = np.clip((lum / m - .5) * g + .5, 0, 1) * m; s._p['b', k] = Stroke(s.c, 1 - d * (z / np.maximum(lum, 1e-3)), s.h)
        return s._p['b', k]
    def part(s, a, b): """a piece of it, a..b in shares of its length"""; n = len(s.c) - 1; i, j = int(round(a * n)), max(int(round(a * n)) + 1, int(round(b * n))); h = s.t.shape[0] - 1; return Stroke(s.c[i:j + 1], s.t[int(round(a * h)):max(int(round(a * h)) + 2, int(round(b * h)) + 1)], s.h)


def ribbon(T, c, others=None):
    """the ink along a centre line. Where another stroke crosses it, the ink is taken from just before and after the crossing"""
    c = resample(c, 1.); n = normals(c); o = np.arange(-HALF, HALF + 1.); X = c[:, None] + n[:, None] * o[None, :, None]; t = np.stack([cv2.remap(T[..., k], np.float32(X[..., 0]), np.float32(X[..., 1]), cv2.INTER_CUBIC) for k in range(3)], 2)
    side = np.abs(o) > 7.5; bad = (t[:, side, 2].min(1) < .86); e = 4; bad[:e] = bad[-e:] = False; bad = cv2.dilate(bad.astype(np.uint8)[:, None], np.ones((9, 1), np.uint8))[:, 0] > 0; good = np.nonzero(~bad)[0]
    if bad.any() and len(good) > 3:
        i = np.arange(len(t)); f = t.reshape(len(t), -1); f = np.stack([np.interp(i, good, f[good, k]) for k in range(f.shape[1])], 1).reshape(t.shape); t = np.where(bad[:, None, None], f, t)
    fade = np.clip((HALF + .5 - np.abs(o)) / 5, 0, 1)[None, :, None]; return np.clip(1 - (1 - t) * fade, .02, 1.02)


def lift(im, guides, keep=None):
    """im = one full-size picture (or the mean of a few), guides = {name: [(x, y), ...]} a few points along each stroke in pixels of that picture, first one where the pen touched down. One point = a dot. ['dense', (x, y), ...] = the points are the line itself (where strokes run into each other). ('box', x0, y0, x1, y1) = a word, kept as one piece
    -> {name: Stroke}, bare board"""
    T, bg = density(im, keep); o = {}
    for k, g in guides.items():
        if g[0] == 'box': x0, y0, x1, y1 = g[1:]; h = (y1 - y0) / 2; q = np.clip(T[y0:y1 + 1, x0:x1 + 1], 0, 1).transpose(1, 0, 2).copy(); e = np.minimum(1, np.minimum(np.arange(q.shape[0]), np.arange(q.shape[0])[::-1]) / 6)[:, None, None] * np.minimum(1, np.minimum(np.arange(q.shape[1]), np.arange(q.shape[1])[::-1]) / 6)[None, :, None]; d = 1 - q; d = np.where(d.max(2, keepdims=True) < .05, 0, d); o[k] = Stroke([(x0, y0 + h), (x1, y0 + h)], 1 - d * e, h); continue
        if len(g) == 1: x, y = map(int, g[0]); n = HALF; q = T[y - n:y + n + 1, x - n:x + n + 1].transpose(1, 0, 2); e = np.arange(-n, n + 1); r = np.clip((n - np.hypot(e[:, None], e[None])) / 4, 0, 1)[..., None]; o[k] = Stroke([(x - n, y), (x + n, y)], np.clip(1 - (1 - q) * r, .02, 1)); continue
        dn = g[0] == 'dense'; g = g[1:] if dn else g; c = trace(T, g, closed=len(g) > 2 and tuple(g[0]) == tuple(g[-1]), dense=dn, soft=1 if dn else 2); o[k] = Stroke(c, ribbon(T, c))
    return o, bg


def save(path, ink): np.savez_compressed(path, **{f'{k}|c': s.c for k, s in ink.items()}, **{f'{k}|t': np.round(s.t * 250).clip(0, 255).astype(np.uint8) for k, s in ink.items()}, **{f'{k}|h': s.h for k, s in ink.items()})
def load(path): d = np.load(path); return {k[:-2]: Stroke(d[k], d[k[:-2] + '|t'].astype(np.float32) / 250, float(d[k[:-2] + '|h'])) for k in d.files if k.endswith('|c')}


# ---------------------------------------------------------------- 4 draw one ribbon along any path
import numba as nb
@nb.njit(cache=True, fastmath=True)
def _lay(im, q, S, tex, k, h, day, col, a, M, tint, bare, has):
    """nearest point on the line for every pixel near it, then the ink of that place"""
    H, W = im.shape[:2]; x0 = max(0, int(q[:, 0].min() - h - 1)); y0 = max(0, int(q[:, 1].min() - h - 1)); x1 = min(W, int(q[:, 0].max() + h + 2)); y1 = min(H, int(q[:, 1].max() + h + 2)); w_, h_ = x1 - x0, y1 - y0
    if w_ < 1 or h_ < 1: return
    B = np.full((h_, w_), np.float32(1e9)); U = np.zeros((h_, w_), np.float32); V = np.zeros((h_, w_), np.float32); th, tw = tex.shape[0], tex.shape[1]; hh = h * h
    for i in range(len(q) - 1):
        ax, ay = q[i, 0], q[i, 1]; dx, dy = q[i + 1, 0] - ax, q[i + 1, 1] - ay; l2 = dx * dx + dy * dy
        if l2 < 1e-9: continue
        l = math.sqrt(l2)
        for y in range(max(y0, int(min(ay, ay + dy) - h)), min(y1, int(max(ay, ay + dy) + h) + 2)):
            for x in range(max(x0, int(min(ax, ax + dx) - h)), min(x1, int(max(ax, ax + dx) + h) + 2)):
                rx, ry = x - ax, y - ay; raw = (rx * dx + ry * dy) / l2; u = min(1., max(0., raw)); ex, ey = rx - u * dx, ry - u * dy; g = ex * ex + ey * ey
                if g < B[y - y0, x - x0] and g <= hh: cr = (dx * ry - dy * rx) / l; B[y - y0, x - x0] = g; U[y - y0, x - x0] = S[i] + (S[i + 1] - S[i]) * u; V[y - y0, x - x0] = cr if raw == u else (math.sqrt(g) if cr >= 0 else -math.sqrt(g))
    for y in range(h_):
        for x in range(w_):
            if B[y, x] > hh: continue
            v = (V[y, x] / h * .5 + .5) * (tw - 1); u = U[y, x] * (th - 1); i = min(int(u), th - 2); j = min(max(int(v), 0), tw - 2); fu, fv = u - i, v - j; t0, t1, t2 = 0., 0., 0.
            for di, wi in ((0, 1 - fu), (1, fu)):
                for dj, wj in ((0, 1 - fv), (1, fv)): z = wi * wj; t0 += tex[i + di, j + dj, 0] * z; t1 += tex[i + di, j + dj, 1] * z; t2 += tex[i + di, j + dj, 2] * z
            if tint: b, g, r = 1 - t0, 1 - t1, 1 - t2; t0, t1, t2 = 1 - (M[0, 0] * b + M[0, 1] * g + M[0, 2] * r), 1 - (M[1, 0] * b + M[1, 1] * g + M[1, 2] * r), 1 - (M[2, 0] * b + M[2, 1] * g + M[2, 2] * r)
            al = min(1., max(0., (1 - min(t0, t1, t2)) * 2.3)) * a
            for c, t in ((0, t0), (1, t1), (2, t2)):
                p = float(im[y + y0, x + x0, c]); d = p * (1 - a * (1 - min(1.02, max(.02, t)))) if not has else min(p, float(bare[y + y0, x + x0, c]) * (1 - a * (1 - min(1.02, max(.02, t))))); n = p * (1 - al) + col[c] * al; o = d * day + n * (1 - day); im[y + y0, x + x0, c] = np.uint8(min(255., max(0., o + .5)))


_I3 = np.eye(3, dtype=np.float32)
def coat(im, q, s, k, w=1., p0=0., p1=1., day=1., col=(248, 252, 252), a=1., tint=None, bare=None):
    """im = picture (BGR uint8), q = the new centre line in its pixels, s = Stroke, k = pixels of im per board pixel, w = extra width. p0..p1 = the part that is drawn.
    day 1: it multiplies like real ink. day 0: it glows in col like chalk. tint = 3x3 that turns the blue ink into another marker (GREEN_INK, RED_INK)"""
    if p1 <= p0 or a <= 0: return
    q = np.asarray(q, np.float32); L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    if L[-1] < .3: return
    if p0 > 0 or p1 < 1: u = np.linspace(L[-1] * p0, L[-1] * p1, max(2, int(len(q) * (p1 - p0)) + 2)); q = np.stack([np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1])], 1).astype(np.float32); S = u / L[-1]
    else: S = L / L[-1]
    n = max(2, min(len(q), int(L[-1] / max(1.2, 3. * k)) + 2))                # no more pieces than the picture can show
    if n < len(q): u = np.linspace(S[0], S[-1], n); q = np.stack([np.interp(u, S, q[:, 0]), np.interp(u, S, q[:, 1])], 1).astype(np.float32); S = u
    _lay(im, q, S.astype(np.float32), s.level(k * w), float(k), float(s.h * k * w), float(day), np.float32(col), float(a), _I3 if tint is None else np.float32(tint), tint is not None, im if bare is None else bare, bare is not None and bare.shape == im.shape)


GREEN_INK = [[0, 0, .86], [0, 0, .36], [0, 0, 1.12]]                          # what a green marker does to b, g, r when a blue one is known
RED_INK = [[.15, .85, 0], [.15, .85, 0], [0, .12, .02]]


# ---------------------------------------------------------------- 3 the board inside the engine (motion.py, vert.py)
class Board:
    """B = Board(ink)             ink: {name: Stroke} in pixels of the reference frame
    B.own(names, t0, t1=1e9)      from t0 on these real strokes are ours: they vanish from the picture, now it is up to you to draw them
    B.foreign(mask, f0, f1)       other writing in source frames f0..f1 (a mask from writing()) that has to go
    B.put(c, name or Stroke, path=None, **k)   path in board pixels; None = where he drew it. least = thinnest line in pixels of the finished picture
    B.fill(c, poly)               the bare board inside a shape: what is behind it is hidden (paper)"""
    def __init__(s, ink):
        s.ink = dict(ink); s.P = np.load(LF + '/room/board.npz')['P']; s.mine, s.other = [], []; s._m = {}; s._t = {}; s.bare = s.sky = None; import motion as M; s.M = M; M.HOOKS['room'].append(s.room); s.day = lambda T: 1 - M.lit(T)
    def own(s, names, t0, t1=1e9): s.mine += [(n, t0, t1) for n in (names.split() if isinstance(names, str) else names)]
    def foreign(s, mask, f0, f1): s.other.append((mask, f0, f1))
    # -- places
    def pose(s, T): f = s.M.SRCF(T); return np.r_[s.P[f], [[0, 0, 1]]]
    def mat(s, T): return s.M.VIEW(T) @ s.pose(T)
    def px(s, T, q): """board pixels -> canvas pixels"""; A = s.mat(T); return np.asarray(q, float) @ A[:2, :2].T + A[:2, 2]
    def size(s, T): return math.sqrt(abs(np.linalg.det(s.mat(T)[:2, :2])))
    # -- pen
    def put(s, c, st, path=None, w=1., p0=0., p1=1., col=(248, 252, 252), a=1., tint=None, green=False, least=5.5):
        st = s.ink[st] if isinstance(st, str) else st; q = s.px(c.T, st.c if path is None else path); small = c.K < .2; d = 0. if small else s.day(c.T); k = s.size(c.T) * c.K; q = q * c.K
        if least and st.h < 20: g = max(1., least / (st.core() * w * s.size(c.T) * .5)); w, st = w * g, st.bold(g)      # never thinner than this on the finished picture (1080 wide)
        if green: tint = GREEN_INK; col = (128, 226, 70)
        if q[:, 0].max() < -40 or q[:, 1].max() < -40 or q[:, 0].min() > s.M.W * c.K + 40 or q[:, 1].min() > s.M.H * c.K + 40: return
        c._do(lambda im: coat(im, q, st, k, w, p0, p1, d, col, a, tint, None if small else s.bare))
    def fill(s, c, poly, a=1., grow=0.):
        q = s.px(c.T, poly) * c.K; bare = s.bare if c.K >= .2 else None
        def f(im):
            x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (im.shape[1], im.shape[0]))
            if x1 <= x0 or y1 <= y0: return
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((q - (x0, y0)) * 16).astype(np.int32)], int(255 * a), cv2.LINE_AA, 4); r = im[y0:y1, x0:x1]; b = np.zeros_like(r) if bare is None else bare[y0:y1, x0:x1]; m = m[..., None].astype(np.uint16); r[:] = ((r * (255 - m) + b * m + 127) // 255).astype(np.uint8)
        c._do(f)
    def thing(s, c, name, x, y, ang=0., k=1., dim=1., shade=1.):
        """a real thing cut out of the footage ($LF/room/NAME.npz: rgb, a, sh = the shadow it throws, at = its middle) laid on the board at x, y, turned by ang degrees"""
        if name not in s._t: d = np.load(f'{LF}/room/{name}.npz'); s._t[name] = (d['rgb'].astype(np.float32), d['a'].astype(np.float32) / 255, d['sh'].astype(np.float32) / 250, d['at'] - d['o'])
        rgb, al, sh, o = s._t[name]; A = np.diag([c.K, c.K, 1.]) @ s.mat(c.T); r = math.radians(ang); q = np.array([[math.cos(r), -math.sin(r), x], [math.sin(r), math.cos(r), y], [0, 0, 1]]) @ np.diag([k, k, 1.]) @ np.array([[1, 0, -o[0]], [0, 1, -o[1]], [0, 0, 1]]); X = A @ q; day = s.day(c.T) if c.K >= .2 else 0.
        def f(im):
            h, w = al.shape; p = np.array([(0, 0), (w, 0), (w, h), (0, h)], float) @ X[:2, :2].T + X[:2, 2]; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, (im.shape[1], im.shape[0]))
            if x1 - x0 < 2 or y1 - y0 < 2: return
            Y = X.copy(); Y[0, 2] -= x0; Y[1, 2] -= y0; sz = (int(x1 - x0), int(y1 - y0)); z = X[0, 0] ** 2 + X[1, 0] ** 2; fl = cv2.INTER_LINEAR; g = (lambda v: cv2.GaussianBlur(v, (0, 0), .45 / math.sqrt(z))) if z < .6 else (lambda v: v); W_ = lambda v, b: cv2.warpAffine(g(v), np.float32(Y[:2]), sz, flags=fl, borderMode=cv2.BORDER_CONSTANT, borderValue=b); a = W_(al, 0)[..., None]; t = W_(sh, (1, 1, 1)); i = W_(rgb * al[..., None], (0, 0, 0)); r_ = im[y0:y1, x0:x1]; b = r_.astype(np.float32) * (1 - (1 - t) * shade); lum = dim if day > .5 else dim * .95; r_[:] = (b * (1 - a) + i * lum + .5).clip(0, 255).astype(np.uint8)
        c._do(f)
    # -- the real ink goes away
    def mask(s, T):
        """everything that has to go at this moment, in half-size reference pixels"""
        f = s.M.SRCF(T); key = (tuple(n for n, a, b in s.mine if a <= T < b), tuple(i for i, (m, a, b) in enumerate(s.other) if a <= f <= b))
        if key not in s._m:
            m = np.zeros((1080, 1920), np.uint8)
            for i in key[1]: m = np.maximum(m, s.other[i][0])
            for n in key[0]:
                q = s.ink[n].c; cv2.polylines(m, [np.round(q * 8).astype(np.int32)], False, 255, 13, cv2.LINE_AA, 4)
                if np.hypot(*(q[0] - q[-1])) < .12 * s.ink[n].L and s.ink[n].L > 200: cv2.fillPoly(m, [np.round(q * 8).astype(np.int32)], 255, cv2.LINE_AA, 4)      # a closed shape goes as a whole: between its lines the soft edge of the ink would stay
            if len(s._m) > 40: s._m.clear()
            s._m[key] = cv2.GaussianBlur(m, (0, 0), .8)
        return s._m[key]
    def room(s, bg, ctx):
        T, K = ctx['T'], ctx['K']; L = ctx['L']; s.M.FX = L > .5; m0 = s.mask(T)
        if L < .996 and m0.any():
            h, w = bg.shape[:2]; A = np.diag([K, K, 1.]) @ s.mat(T) @ np.diag([2., 2., 1.]); m = cv2.warpAffine(m0, np.float32(A[:2]), (w, h), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR)
            if m.any():
                y, x = np.nonzero(m); e = int(60 * K * 4); x0, x1, y0, y1 = max(0, x.min() - e), min(w, x.max() + e), max(0, y.min() - e), min(h, y.max() + e); r = bg[y0:y1, x0:x1].astype(np.float32); k = m[y0:y1, x0:x1]; him = ctx['matte'][y0:y1, x0:x1]
                n = max(1, int(round(8 * K))); sz = (max(1, (x1 - x0) // n), max(1, (y1 - y0) // n)); g = max(3, int(12 * K * s.size(T)) | 1); wt = ((cv2.dilate(k, np.ones((g, g), np.uint8)) < 8) & (cv2.dilate(him, np.ones((g, g), np.uint8)) < .15)).astype(np.float32); ws = cv2.resize(wt, sz, interpolation=cv2.INTER_AREA); rs = cv2.resize(r * wt[..., None], sz, interpolation=cv2.INTER_AREA); fl = np.zeros_like(rs); dn = np.zeros_like(ws); u = 8 * K * s.size(T) / n
                for sg in (2.2, 6., 18.): b = cv2.GaussianBlur(ws, (0, 0), sg * u); c = cv2.GaussianBlur(rs, (0, 0), sg * u) / (b[..., None] + 1e-6); q = np.clip((b - .03) / .12, 0, 1) * (1 - dn); fl += c * q[..., None]; dn += q
                fl += r.mean((0, 1)) * (1 - dn[..., None]); fl = cv2.resize(fl, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR); t = (r + 1) / (fl + 1); blue = np.clip((t[..., 0] - t[..., 2] - .012) / .025, 0, 1); near = np.clip((.10 - np.abs(t - 1).max(2)) / .04, 0, 1); far = cv2.erode((him < .3).astype(np.float32), np.ones((max(3, int(80 * K * s.size(T)) | 1),) * 2, np.uint8)); go = cv2.GaussianBlur(np.maximum(np.maximum(blue, near), far), (0, 0), max(.5, 1.2 * K * 2)) * (k / 255.) * (1 - L); e = K * s.size(T); el = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(d * e) | 1),) * 2)
                # what is really him: skin, dark hair and shirt, every hole closed (the cut-out has one where the blue cap of his pen is). In there nothing is ever touched.
                # Next to it the cut-out is often wrong: it takes the bare board between fresh lines and his fist for a part of him. There it goes to zero, so that the clean board and the drawing show
                true = (him > .5) & ((r[..., 2] - r[..., 0] > 14) | (r.max(2) < 95)); hand = cv2.morphologyEx(np.uint8(true), cv2.MORPH_CLOSE, el(64)); soft = lambda v: cv2.GaussianBlur(v.astype(np.float32), (0, 0), max(.5, 1.5 * e)); go = go * (1 - soft(cv2.erode(hand, el(3)))); him *= 1 - (k / 255.) * (1 - soft(cv2.dilate(hand, el(9)))); bg = bg.copy(); bg[y0:y1, x0:x1] = (r * (1 - go[..., None]) + fl * go[..., None] + .5).clip(0, 255).astype(np.uint8)
        V_ = s.M.VIEW(T); y0 = V_[1, 2] * K
        if y0 > .5 and L < .996:                                          # above the upper edge of his picture the wall goes on
            if s.sky is None: q = cv2.imread(LF + '/room/top.png'); s.sky = q if q is not None else np.zeros((720, 3840, 3), np.uint8) + 200
            q = s.sky; A = np.diag([K, K, 1.]) @ V_ @ np.array([[1, 0, 0], [0, 1, -float(len(q))], [0, 0, 1]]); n = int(math.ceil(y0)); up = cv2.warpAffine(q, np.float32(A[:2]), (bg.shape[1], n), flags=cv2.INTER_AREA if A[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); bg = bg.copy(); bg[:n] = up if L <= .004 else cv2.addWeighted(up, 1 - L, bg[:n], L, 0)
        s.bare = bg.copy(); return bg


# ---------------------------------------------------------------- a drawn man of nine strokes gets up
class Man:
    """a stick man out of real strokes: head, hair, eyeL, eyeR, mouth, body, arm (one stroke for both), legL, legR. With the pose left alone he stands exactly as he was drawn.
    man.curves(**pose) -> {name: line in board pixels};  man.draw(B, c, **pose)
    x y s rot       hip on the board, size, turned as a whole (degrees)        lean bend bl    body: angle, bow, length
    tilt nx ny sx sy   head: angle, shifted, squashed                          fx fy           where he looks, -1..1 (the face slides in the head: that is the whole trick)
    eye lid ex ey smile mw mo mx my   size of the dots, 1 = shut, the dots alone look somewhere (-1..1), mouth 1 as drawn .. 0 flat .. -1 down, its width, 1 = open, shifted      hair hx    hair standing up, blown aside
    hlx hly hrx hry el er al    hands from the shoulder, which way the elbows point, arm length (all, alr: one arm only)       flx fly frx fry kl kr ll    feet from the hip, which way the knees point, leg length
    brow ba         eyebrows: 0 none, angle"""
    REST = dict(x=0., y=0., s=1., rot=0., lean=0., bend=0., bl=1., tilt=0., nx=0., ny=0., sx=1., sy=1., fx=0., fy=0., eye=1., lid=0., ex=0., ey=0., smile=1., mw=1., mo=0., mx=0., my=0., hair=1., hx=0., hlx=0., hly=0., hrx=0., hry=0., el=1., er=-1., al=1., all=1., alr=1., flx=0., fly=0., frx=0., fry=0., kl=1., kr=1., ll=1., brow=0., ba=0., sweat=0.)
    def __init__(m, ink):
        m.ink = I = ink; c = lambda k: np.asarray(I[k].c, float); b = c('body'); m.N, m.H = b[0].copy(), b[-1].copy(); m.res = {}; a = c('arm'); i = np.abs(a[:, 0] - (m.N[0] + m.H[0]) / 2 - 2).argmin(); m.S0 = a[i]; m.us = (m.H[1] - m.S0[1]) / (m.H[1] - m.N[1]); q = i / (len(a) - 1); m.st = dict(armL=I['arm'].part(0, q), armR=I['arm'].part(q, 1)); m.hand = dict(L=a[0] - m.S0, R=a[-1] - m.S0); lL, lR = c('legL'), c('legR'); m.foot = dict(L=lL[-1] - m.H, R=lR[-1] - m.H); m.la = dict.fromkeys('LR', min(np.hypot(*v) for v in m.hand.values())); m.ll = dict.fromkeys('LR', min(np.hypot(*v) for v in m.foot.values()))      # two arms, two legs of one length: what is longer in the drawing is a stretched one
        m.st['armL'] = Stroke(m.st['armL'].c[::-1], m.st['armL'].t[::-1, ::-1]); m.st.update({k: I[k] for k in ('head', 'hair', 'eyeL', 'eyeR', 'mouth', 'body', 'legL', 'legR')}); m.st['body'] = Stroke(I['body'].c[::-1], I['body'].t[::-1, ::-1])
        for k, p, r in (('body', m.H, m.N), ('armL', m.S0, a[0]), ('armR', m.S0, a[-1]), ('legL', m.H, lL[-1]), ('legR', m.H, lR[-1])):          # what makes his line his: how far it wanders from a straight one
            q = np.asarray(m.st[k].c, float); d = r - p; l = np.hypot(*d); d = d / l; n = np.array((-d[1], d[0])); u = np.linspace(0, 1, len(q)); w = q - (p + d * l * u[:, None]); m.res[k] = np.stack([w @ d, w @ n], 1)
        q = np.asarray(m.st['body'].c, float); m.dS = m.S0 - q[int(round(m.us * (len(q) - 1)))]      # his arms do not cross the body exactly on its middle line
        h = c('head'); m.hc = h.mean(0); m.eye0 = {k: np.array(c(k).mean(0)) for k in ('eyeL', 'eyeR')}; e = m.eye0['eyeR'] - m.eye0['eyeL']; m.ax = e / np.hypot(*e); m.ay = np.array((-m.ax[1], m.ax[0])); m.dash = I['small'] if 'small' in I else I['legR']
    def _limb(m, k, p, r, l, sign, corner=.09):
        """from joint to end point through an elbow or a knee"""
        d = r - p; D = np.hypot(*d) + 1e-6; n = len(m.res[k]); u = np.linspace(0, 1, n); h = math.sqrt(max(0., (l / 2) ** 2 - (D / 2) ** 2)); e = (p + r) / 2 + np.array((-d[1], d[0])) / D * h * sign; q = np.where(u[:, None] < .5, p + (e - p) * u[:, None] * 2, e + (r - e) * (u[:, None] * 2 - 1))
        if h > 1: g = max(1, int(corner * n)); q = smooth(q, g)
        t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; return q + t * m.res[k][:, :1] + np.stack([-t[:, 1], t[:, 0]], 1) * m.res[k][:, 1:]
    def curves(m, **pose):
        p = dict(m.REST); p.update(pose); o = {}; rad = math.radians; Ro = lambda a: np.array([[math.cos(rad(a)), -math.sin(rad(a))], [math.sin(rad(a)), math.cos(rad(a))]]); H, N = m.H, m.N; Lb = np.hypot(*(N - H)); d0 = (N - H) / Lb
        d = Ro(p['lean']) @ d0; n = np.array((-d[1], d[0])); u = np.linspace(0, 1, len(m.res['body'])); q = H + d * (Lb * p['bl'] * u)[:, None] + n * (p['bend'] * 4 * u * (1 - u))[:, None]; t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; q = q + t * m.res['body'][:, :1] + np.stack([-t[:, 1], t[:, 0]], 1) * m.res['body'][:, 1:]; o['body'] = q; sh = q[int(round(m.us * (len(q) - 1)))]; top = q[-1]; nd = t[-1]
        sh = sh + Ro(p['lean']) @ m.dS; o['armL'] = m._limb('armL', sh, sh + m.hand['L'] + (p['hlx'], p['hly']), m.la['L'] * p['al'] * p['all'], p['el']); o['armR'] = m._limb('armR', sh, sh + m.hand['R'] + (p['hrx'], p['hry']), m.la['R'] * p['al'] * p['alr'], p['er'])
        o['legL'] = m._limb('legL', H, H + m.foot['L'] + (p['flx'], p['fly']), m.ll['L'] * p['ll'], p['kl']); o['legR'] = m._limb('legR', H, H + m.foot['R'] + (p['frx'], p['fry']), m.ll['R'] * p['ll'], p['kr'])
        R = Ro(p['tilt'] + p['lean'] + math.degrees(math.atan2(nd[0] * d[1] - nd[1] * d[0], nd @ d)) * -.6); A = R @ np.stack([m.ax, m.ay], 1) @ np.diag([p['sx'], p['sy']]) @ np.stack([m.ax, m.ay]); hp = lambda v: (np.asarray(v, float) - N) @ A.T + top + (p['nx'], p['ny'])
        o['head'] = hp(m.st['head'].c); hc = np.asarray(m.st['hair'].c, float); z = np.array((np.interp(hc[:, 0], [hc[:, 0].min(), hc[:, 0].max()], [393, 358]))); up = np.maximum(0, z - hc[:, 1]); hc = hc + np.stack([up * p['hx'] - p['fx'] * 9 * 1., -up * (p['hair'] - 1) + p['fy'] * 5], 1); o['hair'] = hp(hc)
        # the face slides over the head like over a ball
        sq = 1 - .22 * abs(p['fx']); off = m.ax * p['fx'] * 44 + m.ay * p['fy'] * 27; f = lambda v: (np.asarray(v, float) - m.hc) @ np.stack([m.ax, m.ay], 1) @ np.diag([sq, 1 - .15 * abs(p['fy'])]) @ np.stack([m.ax, m.ay]) + m.hc + off
        for k in ('eyeL', 'eyeR'):
            e = m.eye0[k] + m.ax * p['ex'] * 15 + m.ay * p['ey'] * 11; lid = p['lid']; w = 13 * p['eye'] if lid < .5 else 11.; v = np.stack([e - m.ax * w, e, e + m.ax * w]); v[1] += m.ay * (4. if lid > .5 else 0); o[k] = hp(f(v if lid < .5 else resample(smooth(resample(v, 2.), 2), 2.)))
        M = np.asarray(m.st['mouth'].c, float); g = np.linspace(-1, 1, len(M)); mc = M.mean(0) + m.ay * -6; a = p['smile']; line = mc + m.ax * (g * 34 * p['mw'])[:, None] + m.ay * ((1 - g * g) * 15 * (a if a < 0 else 0) + (g * g) * 0)[:, None]; q = line if a <= 0 else M * a + line * (1 - a) if p['mw'] == 1 else (mc + (M - mc) * (1 - (1 - p['mw']) * np.outer(np.ones(len(M)), np.abs(m.ax)))) * a + line * (1 - a)
        if p['mo'] > 0: th = np.linspace(-math.pi * .5, math.pi * 1.5, len(M)); ring = mc + m.ay * 2 + m.ax * (np.sin(th) * 15 * p['mw'])[:, None] + m.ay * (-np.cos(th) * 13)[:, None]; q = q * (1 - p['mo']) + ring * p['mo']
        o['mouth'] = hp(f(q + m.ax * p['mx'] + m.ay * p['my']))
        if p['brow'] > 0:
            for k, sg in (('eyeL', -1), ('eyeR', 1)): e = m.eye0[k] - m.ay * (20 + 8 * p['fy']) + m.ax * sg * 3; w = 13 * p['brow']; r = math.radians(p['ba'] * -sg); v = np.stack([e - (m.ax * math.cos(r) + m.ay * math.sin(r)) * w, e + (m.ax * math.cos(r) + m.ay * math.sin(r)) * w]); o['brow' + k[-1]] = hp(f(resample(v, 2.)))
        G = Ro(p['rot']) * p['s']; pv = H - (0, 0); at = np.array((H[0] + p['x'], H[1] + p['y'])); m.last = p; return {k: (v - pv) @ G.T + at for k, v in o.items()}
    def draw(m, B, c, a=1., w=1., paper=True, col=(248, 252, 252), skip=(), green=False, least=7.5, **pose):
        o = m.curves(**pose); p = m.last; z = dict(col=col, a=a, green=green, least=least); th = w * float(np.clip(p['s'] ** .28, .62, 1.3))                  # the same marker draws a small man, only a little finer
        for k in ('legL', 'legR', 'armL', 'body', 'armR'):
            if k not in skip: B.put(c, m.st[k], o[k], w=th, **z)
        if paper and 'head' not in skip: B.fill(c, o['head'], a)
        for k in ('head', 'hair', 'mouth', 'eyeL', 'eyeR', 'browL', 'browR'):
            if k not in o or k in skip: continue
            if k[:3] == 'eye' and p['lid'] < .5: B.put(c, m.st[k], o[k], w=max(p['eye'] * p['s'], p['eye'] * least * 1.75 / (8. * B.size(c.T) * .5)), **{**z, 'least': 0})
            elif k[:3] == 'eye' or k[:4] == 'brow': B.put(c, m.dash, o[k], w=th * .8, **z)
            else: B.put(c, m.st[k], o[k], w=th, **z)
        return o


class Act:
    """acting, pose to pose: a = Act(x=.., ..);  a.go(t, d, ease, **pose) moves these values from wherever they are to the new ones between t and t + d;  a(t) -> pose. A pure function of time"""
    E = dict(io=lambda x: x ** 3 * (x * (6 * x - 15) + 10), out=lambda x: 1 - (1 - x) ** 3, into=lambda x: x ** 3, lin=lambda x: x, back=lambda x: 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2, snap=lambda x: 1 - (1 - x) ** 5, hop=lambda x: math.sin(math.pi * x))
    def __init__(self, /, **start): self.k = {k: [(-1e9, 0, v, 'lin')] for k, v in start.items()}
    def go(self, t, d=.3, ease='io', /, **p):
        for k, v in p.items(): self.k.setdefault(k, [(-1e9, 0, Man.REST.get(k, 0.), 'lin')]).append((t, d, v, ease))
        return self
    def __call__(s, t):
        o = {}
        for k, L in s.k.items():
            v = L[0][2]
            for t0, d, q, e in L[1:]:
                if t < t0: break
                v = q if d <= 0 or t >= t0 + d else v + (q - v) * s.E[e]((t - t0) / d)
            o[k] = v
        return o


def writing(im, P, him=None, thr=.93, grow=7):
    """a mask of all the ink on a full-size picture, in half-size reference pixels (for Board.foreign). P = pose of that frame, him = his cut-out"""
    T, bg = density(im, None if him is None else (cv2.dilate(him, np.ones((25, 25), np.uint8)) < .03).astype(np.float32)); t = T; m = ((t[..., 2] < thr) & (t[..., 0] - t[..., 2] > .035)).astype(np.uint8)
    if him is not None: m[cv2.dilate(him, np.ones((21, 21), np.uint8)) > .03] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); keep = np.zeros(n, np.uint8); keep[1:] = st[1:, 4] > 60; m = cv2.dilate(keep[l], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1,) * 2)) * 255
    A = np.linalg.inv(np.r_[P, [[0, 0, 1]]]); return cv2.warpAffine(m, np.float32((np.diag([.5, .5, 1.]) @ A)[:2]), (1920, 1080), flags=cv2.INTER_AREA)


# ---------------------------------------------------------------- 2 where the board stands in every frame
def track(a=0, b=None, ref=641, rails=((4, 100, 1570, 3130), (60, 2150, 1560, 1660), (60, 2150, 3020, 3130), (1930, 2150, 3060, 3320)), clean_ink=(0, 1172)):
    """rails = boxes (y0, y1, x0, x1) of the 4K picture that hold the board's frame, clean_ink = frames that show the same drawing as ref (its ink helps then). -> P[f]: 2x3, reference pixels -> pixels of frame f"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../longform'); import pv
    b = pv.PT[-1][1] if b is None else b; g = cv2.createCLAHE(3., (4, 4)); gr = lambda im: g.apply(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); _, R, mr = next(pv.frames(ref / pv.F, 1)); r = gr(R); m = np.zeros(r.shape, np.uint8)
    for y0, y1, x0, x1 in rails: m[y0 // 4:y1 // 4, x0 // 4:x1 // 4] = 255
    him = cv2.dilate(np.uint8(mr > .05), np.ones((9, 9), np.uint8)); m[him > 0] = 0; p = cv2.goodFeaturesToTrack(r, 260, .004, 5, mask=m, blockSize=5); inside = np.zeros_like(m); inside[70:460, 425:750] = 255; inside[him > 0] = 0; q = cv2.goodFeaturesToTrack(r, 160, .02, 6, mask=inside, blockSize=5); pts = np.r_[p, q]; own = np.r_[np.zeros(len(p), bool), np.ones(len(q), bool)]
    lk = dict(winSize=(17, 17), maxLevel=2, criteria=(3, 40, .003)); P = np.full((b - a, 2, 3), np.nan); E = np.zeros((b - a, 2)); last = pts.copy()
    for f, im, mt in pv.frames(a / pv.F, b - a):
        i = gr(im); z, s, _ = cv2.calcOpticalFlowPyrLK(r, i, pts, last.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk); w, s2, _ = cv2.calcOpticalFlowPyrLK(i, r, z, None, **lk); u = z[:, 0]; xi = np.clip(np.round(u).astype(int), 0, (959, 539)); hid = cv2.dilate(np.uint8(mt > .04), np.ones((13, 13), np.uint8))[xi[:, 1], xi[:, 0]] > 0
        ok = (s[:, 0] > 0) & (s2[:, 0] > 0) & (np.abs(w - pts).max((1, 2)) < .15) & (np.abs(u - pts[:, 0]).max(1) < 8) & ~hid & (~own | (clean_ink[0] <= f <= clean_ink[1]))
        if ok.sum() < 12: continue
        A, B = pts[ok, 0], u[ok]; X, j = cv2.estimateAffinePartial2D(A, B, ransacReprojThreshold=.45, maxIters=3000, confidence=.999)
        if X is None: continue
        k = j[:, 0] > 0; c = A[k].mean(0); D = np.c_[A[k] - c, np.ones(k.sum())]; Y = B[k]; S = X[:, :2]; W_ = np.diag([(60. ** 2) * 2, (60. ** 2) * 2, 0])          # a full affine that leans on the simple one where he hides half of the frame
        M = np.linalg.solve(D.T @ D + W_, D.T @ Y + W_ @ np.r_[S.T, [[0, 0]]]).T; P[f - a] = np.c_[M[:, :2], 4 * (M[:, 2] - M[:, :2] @ c)]; e = np.abs(A[k] @ M[:, :2].T + M[:, 2] - M[:, :2] @ c - B[k]).max(1); E[f - a] = k.sum(), np.median(e) * 4; P[f - a, :, 2] += (np.eye(2) - M[:, :2]) @ (1.5, 1.5)
    return P, E


if __name__ == '__main__' and sys.argv[1] == 'track':
    W, n = map(int, sys.argv[2].split('/')); st = json.load(open(LF + '/story.json')); N = st['total']; a, b = N * W // n, N * (W + 1) // n; P, E = track(a, b); np.savez(f'{LF}/room/bd_{W}.npz', P=P, E=E); print(W, 'lost', int(np.isnan(P[:, 0, 0]).sum()), 'points', int(np.median(E[:, 0])), 'error of 4K px', round(float(np.median(E[:, 1])), 2), 'worst', round(float(np.percentile(E[:, 1], 98)), 2))
elif __name__ == '__main__' and sys.argv[1] == 'join':
    from scipy.signal import savgol_filter; import glob; st = json.load(open(LF + '/story.json')); F_ = sorted(glob.glob(LF + '/room/bd_*.npz'), key=lambda f: int(f.split('_')[-1][:-4])); P = np.concatenate([np.load(f)['P'] for f in F_]); E = np.concatenate([np.load(f)['E'] for f in F_]); Q = P.copy()
    for a, b, o in st['src']:
        a, b = a + o, b + o; c = np.array([(1600, 60, 1), (3100, 60, 1), (1600, 2100, 1), (3100, 2100, 1)], float).T; ok = np.isfinite(P[a:b, 0, 0]); x = np.arange(b - a); lin = np.median(P[a:b][ok][:, :, :2], 0); mid = np.array((2300., 900.)); t = np.stack([np.interp(x, x[ok], (P[a:b][ok] @ np.r_[mid, 1])[:, k]) for k in (0, 1)], 1); L = np.stack([np.interp(x, x[ok], P[a:b][ok][:, i, j]) for i in (0, 1) for j in (0, 1)], 1)
        t = savgol_filter(t, 5, 2, axis=0) if len(t) > 5 else t; L = savgol_filter(L, 31, 1, axis=0) if len(L) > 31 else np.repeat(L.mean(0)[None], len(L), 0); L = L.reshape(-1, 2, 2); Q[a:b] = np.concatenate([L, (t - (L @ mid))[..., None]], 2); print(a, b, 'lost', int((~ok).sum()), 'moves (px of 4K)', np.round(np.ptp(t, axis=0), 1).tolist())
    np.savez(LF + '/room/board.npz', P=Q, E=E)
