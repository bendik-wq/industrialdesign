"""Words as physical objects, drawings with feelings. Every letter is the set of real pen strokes inside the approved lettering (its skeleton, with the pressure of the brush), so a word can bend, bow, walk, wrap round him,
run along the real ceiling, be pulled out into one thread and be written again as another word.
    import type_ink as ti;  T = ti.Text('HOPE YOU\\'VE BEEN WELL', .9);  T.draw(c, (0, 0, 5))            see lab/type_ink.md for the recipes
Everything takes the Canvas of ../longform/motion.py, is a pure function of time, and draws behind him unless inside c.front()."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform',) if p not in sys.path]
import cv2, numpy as np
import motion as M
from motion import WH, GRN, RED, CARD, cl, lerp, ease, out, into, seg, spring, back, keys, mix, rot, bez
pi, sn, cs = math.pi, math.sin, math.cos; I3 = np.eye(3)
# ------------------------------------------------------------------ 1  the letters as strokes
EM = 420; _G, _FT = {}, None
def _font():
    global _FT
    if _FT is None: from PIL import ImageFont; _FT = ImageFont.truetype(M.FONT, EM)
    return _FT
CAP = None                                                                 # cap height in font pixels
def _cap():
    global CAP
    if CAP is None: CAP = -_font().getbbox('H', anchor='ls')[1]
    return CAP
def _smooth(q, s):
    if len(q) < 5: return q
    r = int(3 * s) + 1; k = np.exp(-np.arange(-r, r + 1) ** 2 / (2. * s * s)); k /= k.sum(); p = np.concatenate([2 * q[0] - q[1:r + 1][::-1] if len(q) > r else np.repeat(q[:1], r, 0), q, 2 * q[-1] - q[-r - 1:-1][::-1] if len(q) > r else np.repeat(q[-1:], r, 0)]); o = np.stack([np.convolve(p[:, i], k, 'valid') for i in range(q.shape[1])], 1); o[0], o[-1] = q[0], q[-1]; return o
def glyph(ch):
    """one letter -> (strokes, advance): strokes = [(P (n, 2), w (n,))], cap height = 1, baseline z = 0. Built once, cached in $LF/type"""
    if ch in _G: return _G[ch]
    f = f'{M.LF}/type/sk2_{ord(ch):04x}.json'
    if not os.path.exists(f):
        from PIL import Image, ImageDraw; from skimage.morphology import skeletonize; from scipy.ndimage import distance_transform_edt
        ft, H = _font(), _cap(); im = Image.new('L', (EM * 2, EM * 2)); ImageDraw.Draw(im).text((EM * .5, EM * 1.4), ch, font=ft, fill=255, anchor='ls'); m = np.asarray(im) > 127; dt = distance_transform_edt(m); st = []
        P = {(int(y), int(x)) for y, x in np.argwhere(skeletonize(m))}; nb = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in P]; left = set(P); last = None
        while left:                                                        # like a hand: start at a loose end, go straight through crossings, lift only when there is nowhere to go
            ends = [p for p in left if sum(q in left for q in nb(p)) <= 1] or list(left); cur = min(ends, key=lambda p: p[0] * .9 + p[1]) if last is None else min(ends, key=lambda p: math.hypot(p[0] - last[0], p[1] - last[1])); s = [cur]; hist = nb(cur); d = (0., 0.)
            j = [q for q in hist if q not in left]
            if j and last is not None: s = [j[0], cur]; d = (cur[0] - j[0][0], cur[1] - j[0][1])
            left.discard(cur)
            while True:
                k = [q for q in nb(cur) if q in left]
                if not k:
                    j = [q for q in nb(cur) if q in P and q not in s[-6:]]
                    if j and len(s) > 12: s.append(j[0])                    # close onto the stroke it meets
                    break
                nx = max(k, key=lambda q: (q[0] - cur[0]) * d[0] + (q[1] - cur[1]) * d[1]); d = (.82 * d[0] + nx[0] - cur[0], .82 * d[1] + nx[1] - cur[1]); cur = nx; s.append(cur); left.discard(cur)
            last = cur; st.append(np.array(s, float))
        o = []; big = max(len(s) for s in st)
        for s in st:
            w = np.array([dt[int(a), int(b)] for a, b in s]) * 2
            if len(s) < max(8, .75 * np.median(w)) and len(s) < big: continue     # a spur of the skeleton, not a stroke
            q = np.c_[(s[:, 1] - EM * .5), (EM * 1.4 - s[:, 0]), w]; q = _smooth(q, 7.) if len(q) > 20 else q; L = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; n = max(3, int(L[-1] / 11) + 1); u = np.linspace(0, L[-1], n); q = np.stack([np.interp(u, L, q[:, i]) for i in range(3)], 1) / H; o.append(q.round(4).tolist())
        os.makedirs(M.LF + '/type', exist_ok=True); t = f'{f}.{os.getpid()}'; json.dump(dict(s=o, adv=ft.getlength(ch) / H), open(t, 'w')); os.replace(t, f)
    d = json.load(open(f)); _G[ch] = ([(np.array(s)[:, :2], np.array(s)[:, 2]) for s in d['s']], d['adv']); return _G[ch]
_RIM = 0.
def rimmed(draw, px=16):
    """draw() with a dark edge round its brush strokes, so lettering stays readable where it stands in front of other white lines"""
    global _RIM
    _RIM = px
    try: draw()
    finally: _RIM = 0.
    draw()
def stroke(c, q, w, col=WH, p=1., p0=0., seed=0, boil=1.):
    """one brush stroke in frame pixels with its own pressure w (n,), drawn from p0 to p. The heart of everything here"""
    if p <= p0 or len(q) < 2: return
    if _RIM: w, col = np.asarray(w, float) + 2 * _RIM, CARD
    lo, hi = q.min(0), q.max(0)
    if hi[0] < -100 or lo[0] > M.W + 100 or hi[1] < -100 or lo[1] > M.H + 100: return
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; T = L[-1]
    if T < 1.5: return
    n = int(min(260, max(3, T * (p - p0) / 14))); u = np.linspace(T * p0, T * p, n); x, y, ww = np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1]), np.interp(u, L, w)
    if boil: ph = seed * 2.399 + c.v * .9; k = boil * min(1., float(ww.max()) / 16); x = x + k * 1.7 * np.sin(u / 62 + ph); y = y + k * 1.7 * np.cos(u / 71 + ph * 1.7)
    if p < 1: ww = ww * (1 - .35 * np.exp(-(T * p - u) / 26))
    dx, dy = np.gradient(x), np.gradient(y); g = np.hypot(dx, dy) + 1e-6; nx, ny = -dy / g * ww / 2, dx / g * ww / 2; A, B = np.c_[x + nx, y + ny], np.c_[x - nx, y - ny]; tip = (x[-1], y[-1])
    def f(im):
        k = c.K * 16; a, b = np.round(A * k).astype(np.int32), np.round(B * k).astype(np.int32); m = 14
        for i in range(0, n - 1, m): j = min(n, i + m + 2); cv2.fillPoly(im, [np.ascontiguousarray(np.r_[a[i:j], b[i:j][::-1]])], col, cv2.LINE_AA, 4)          # short pieces, so a stroke may cross itself
        for i in (0, -1): cv2.circle(im, (int(x[i] * k), int(y[i] * k)), max(1, int(ww[i] / 2 * k)), col, -1, cv2.LINE_AA, 4)
    c._do(f); LOG = getattr(type(c), 'LOG', None)                          # lab/flow_meter.py listens here
    if LOG is not None and not _RIM: LOG.append(('pen', seed, q, float(p0), float(min(1, p)), float(np.mean(w)), col, c.q is not None))
    if .02 < p < .985 and T * p > 40 and not _RIM: c.tips.append((*tip, 14, col))
class Text:
    """a line of writing made of strokes. size = cap height in units. .w = width, .L = letters: dict(ch, x (left edge), adv, i, word, S=[(P, w)])"""
    def __init__(s, text, size=1., track=0., heavy=1.):
        s.text, s.size, s.L, x, k = text.upper(), size, [], 0., 0
        for ch in s.text:
            if ch == ' ': x += .30 * size + track; k += 1; continue
            S, adv = glyph(ch); s.L.append(dict(ch=ch, x=x, adv=adv * size, i=len(s.L), word=k, S=[(P * size + (x, 0), w * size * heavy) for P, w in S])); x += adv * size + track
        s.w = x - track; s.n = len(s.L); a = 0.; s.words = [[l for l in s.L if l['word'] == j] for j in range(k + 1)]
        for l in s.L: l['a'] = a; a += sum(_len(P) for P, _ in l['S']) + .12 * size; l['b'] = a
        s.len = a
        for l in s.L: l['a'] /= a; l['b'] /= a
    def span(s, j): """left and right edge of word j"""; W = s.words[j]; return W[0]['x'], W[-1]['x'] + W[-1]['adv']
    def draw(s, c, pos=(0, 0, 0), p=1., col=WH, R=None, align='c', f=None, shape=None, p0=0., wk=1., boil=1., only=None, seed=0):
        """pos = middle of the baseline (align l/c/r). f(letter) -> None (skip) or dict(d=(dx,dy,dz), R=, k=scale, p=, p0=, col=, piv=(x,z), wk=pen weight, bend=radians it bows over, sq=squash) moves whole letters; shape(P, letter) -> (n, 3) room points bends the strokes themselves (pos and R are then ignored)"""
        o = {'c': -s.w / 2, 'l': 0., 'r': -s.w}[align]; pos = np.asarray(pos, float)
        for l in s.L:
            if only is not None and l['word'] not in (only if hasattr(only, '__len__') else (only,)): continue
            k = f(l) if f else {}
            if k is None: continue
            pp = k.get('p', cl((p - l['a']) / (l['b'] - l['a'] + 1e-9)) if p < 1 else 1.); q0 = k.get('p0', cl((p0 - l['a']) / (l['b'] - l['a'] + 1e-9)) if p0 > 0 else 0.)
            if pp <= q0: continue
            S = l['S']; t = [_len(P) for P, _ in S]; tot = sum(t); a = 0.; kk = k.get('k', 1.); RR = R if R is not None else I3
            for j, (P, w) in enumerate(S):
                if 'bend' in k or 'sq' in k: m0 = np.array((l['x'] + l['adv'] / 2, 0.)); P = bend(squash(P - m0, k.get('sq', 1.)), k.get('bend', 0.), .08 * s.size, .95 * s.size) + m0
                if shape: X = shape(P, l)
                else: pv = np.array(k.get('piv', (l['x'] + l['adv'] / 2, s.size / 2))); Q = (P - pv) * kk; X = np.c_[Q[:, 0], np.zeros(len(Q)), Q[:, 1]]; X = X @ np.asarray(k['R']).T if 'R' in k else X; X = (X + (pv[0] + o, 0, pv[1]) + k.get('d', (0, 0, 0))) @ RR.T + pos
                q, y = c._p(X); sc = np.clip(M.D / y * c.cf, .05, 4.) * M.Z * (kk if not shape else 1.) * wk * k.get('wk', 1.); stroke(c, q, w * sc, k.get('col', col), cl((pp * tot - a) / t[j]), cl((q0 * tot - a) / t[j]), seed + l['i'] * 7 + j, boil); a += t[j]
        return s.w
_len = lambda P: float(np.hypot(*np.diff(P, axis=0).T).sum())
# ------------------------------------------------------------------ 2  bending things
def bend(P, a, z0=0., z1=1., side=0.):
    """bow: everything above z0 curls over by a radians by the time it reaches z1 (P = (x, z), x measured from the hinge). keeps lengths, so it looks like a body and not like a slant"""
    if abs(a) < 1e-4: return P
    h = P[:, 1] - z0; Hh = z1 - z0; t = np.clip(h / Hh, 0, None) * a; tc = np.minimum(np.abs(t), abs(a)) * np.sign(a); hb = np.clip(h, 0, Hh); ov = np.maximum(h - Hh, 0); cx = Hh / a * (1 - np.cos(tc)) + ov * np.sin(tc); cz = Hh / a * np.sin(tc) + ov * np.cos(tc); up = h > 0; x = P[:, 0] - side; return np.c_[np.where(up, side + cx + x * np.cos(tc), P[:, 0]), np.where(up, z0 + cz - x * np.sin(tc), P[:, 1])]
def squash(P, k, x0=0., z0=0.): """k < 1 flat and wide, k > 1 tall and thin, same amount of ink"""; return np.c_[x0 + (P[:, 0] - x0) / math.sqrt(k), z0 + (P[:, 1] - z0) * k]
class Path:
    """a curve in the room measured by length: at(s) -> points, tangents. s may run past the ends (goes on straight)"""
    def __init__(s, P): s.P = np.asarray(P, float); s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.len = s.L[-1]
    def at(s, u):
        u = np.asarray(u, float); X = np.stack([np.interp(u, s.L, s.P[:, i]) for i in range(3)], -1); i = np.clip(np.searchsorted(s.L, u, 'right') - 1, 0, len(s.L) - 2); d = s.P[i + 1] - s.P[i]; T = d / (np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9); return X + T * np.where(u < 0, u, np.where(u > s.len, u - s.len, 0.))[..., None], T
def onpath(path, s0=0., up=(0, 0, 1.), stiff=True, loop=False):
    """shape function: writing that follows a curve. s0 = where the line starts along it. stiff: letters keep their form and turn with the curve; stiff=False bends the strokes along it. up = direction letters stand, or fn(points, tangents) -> ups"""
    def f(P, l):
        w = (lambda u: np.mod(u, path.len)) if loop else (lambda u: u)
        if stiff:
            m = l['x'] + l['adv'] / 2; X, T = path.at(w(np.array([s0 + m]))); _, T2 = path.at(w(np.array([s0 + m - l['adv'] * .3, s0 + m + l['adv'] * .3]))); T = T2.mean(0, keepdims=True); T /= np.linalg.norm(T); U = np.asarray(up(X, T) if callable(up) else np.array([up]), float); U = U - (U * T).sum(-1, keepdims=True) * T; U /= np.linalg.norm(U, axis=-1, keepdims=True); return X + (P[:, :1] - m) * T + P[:, 1:] * U
        X, T = path.at(w(s0 + P[:, 0])); U = np.asarray(up(X, T) if callable(up) else np.array([up]), float); U = U - (U * T).sum(-1, keepdims=True) * T; U /= np.linalg.norm(U, axis=-1, keepdims=True); return X + P[:, 1:] * U
    return f
# ------------------------------------------------------------------ 3  one thread: a sentence is a single line that can be pulled out and written again
class Thread:
    """the whole line of writing as one continuous line: q(n, 3) room points, w pressure (0 where the pen would be in the air), s = length along it"""
    def __init__(s, T, pos, align='c', step=.05, only=None, R=None, skip=()):
        o = {'c': -T.w / 2, 'l': 0., 'r': -T.w}[align]; Q, W, last = [], [], None
        for l in T.L:
            if (only is not None and l['word'] not in only) or l['i'] in skip: continue
            for P, w in l['S']:
                P = P + (o, 0)
                if last is not None: n = max(2, int(math.hypot(*(P[0] - last)) / step)); u = np.linspace(0, 1, n + 1)[1:-1, None]; Q.append(last * (1 - u) + P[0] * u); W.append(np.zeros(len(u)))
                n = max(3, int(_len(P) / step)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, L[-1], n); Q.append(np.c_[np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1])]); W.append(np.interp(u, L, w)); last = P[-1]
        q = np.concatenate(Q); s.w = np.concatenate(W); s.q = np.c_[q[:, 0], np.zeros(len(q)), q[:, 1]] @ (I3 if R is None else R).T + np.asarray(pos, float); s.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.q, axis=0), axis=1))]; s.len = s.s[-1]
    @staticmethod
    def join(*T):
        """several lines of writing as one thread"""
        o = Thread.__new__(Thread); Q, W = [], []
        for t in T:
            if Q: n = max(2, int(np.linalg.norm(t.q[0] - Q[-1][-1]) / .05)); v = np.linspace(0, 1, n + 1)[1:-1, None]; Q.append(Q[-1][-1] * (1 - v) + t.q[0] * v); W.append(np.zeros(len(v)))
            Q.append(t.q); W.append(t.w)
        o.q, o.w = np.concatenate(Q), np.concatenate(W); o.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o.q, axis=0), axis=1))]; o.len = o.s[-1]; return o
    def at(s, a): return np.array([np.interp(a, s.s, s.q[:, i]) for i in range(3)])
    def part(s, a, b):
        """the stretch from a to b: points, pressure, and which stroke of the writing each point belongs to (so a stroke keeps its own wobble while its neighbours leave)"""
        if not hasattr(s, 'id'): on = s.w > .004; s.id = np.cumsum(on & ~np.r_[False, on[:-1]])
        i = (s.s >= a) & (s.s <= b); return s.q[i], s.w[i], s.id[i]
def _runs(c, q, w, col, wk, seed, id=None):
    """draw a line whose pressure goes to zero in places (pen in the air)"""
    if len(q) < 2: return
    on = w > .004; i = 0; Q, y = c._p(q); sc = np.clip(M.D / y * c.cf, .05, 4.) * M.Z * wk; n = len(q)
    while i < n:
        if not on[i]: i += 1; continue
        j = i
        while j + 1 < n and on[j + 1]: j += 1
        if j - i >= 1: stroke(c, Q[i:j + 1], (w * sc)[i:j + 1], col, seed=seed + (int(id[i]) if id is not None else i % 97))
        i = j + 1
def rewrite(c, A, B, u, col=WH, col2=None, sag=1.6, thin=.07, t=0., bow=(0, -1.2, 0), lag=.0):
    """the ink of thread A runs out of its letters, along one live line, and writes B. u 0..1. Nothing is added: the same line says it again, shorter. returns the two ends of the live line (room points)"""
    a = A.len * cl(u * 1.0) ; b = B.len * cl((u - lag) / (1 - lag)) if lag < 1 else 0.; col2 = col2 or col; q, w, n = A.part(a, A.len); _runs(c, q, w, col, 1., 600, n); q, w, n = B.part(0, b); _runs(c, q, w, col2, 1., 700, n)
    if 0 < u < 1:
        P, Q_ = np.mean([A.at(min(A.len, max(0, a + k))) for k in (-.5, -.25, 0, .25, .5)], 0), B.at(b); d = np.linalg.norm(Q_ - P); v = np.linspace(0, 1, 44)[:, None]; mid = (P + Q_) / 2 + np.array(bow) * sag; X = (1 - v) ** 2 * P + 2 * v * (1 - v) * mid + v * v * Q_
        # what has just left a letter still remembers its curls, then the pull straightens it
        i = np.interp(a - np.linspace(0, 2.6, 44), A.s, np.arange(len(A.s))).astype(int); mem = (A.q[i] - A.q[max(0, i[0])]) * np.exp(-np.linspace(0, 5.5, 44))[:, None] * .55; X = X + mem * np.sin(np.pi * np.minimum(1, v * 6 + .02)); X[:, 2] += (.10 * np.sin(v[:, 0] * 21 - t * 26) * np.sin(np.pi * v[:, 0]))
        w = np.full(44, thin); _runs(c, X, w, mix(col, col2, .5), 1., 9); return P, Q_
    return None
def pull(c, A, a, to, col=WH, thin=.07, t=0., curl=1., slack=0.):
    """unravel: the first a units of thread A have been pulled out toward room point `to`; the rest still stands. a may grow past A.len (then the last end flies after it)"""
    to = np.asarray(to, float); q, w, n = A.part(a, A.len); _runs(c, q, w, col, 1., 600, n); P = A.at(min(a, A.len)); 
    if a <= 0: return P
    gone = max(0., a - A.len); D_ = np.linalg.norm(to - P); n = 60; v = np.linspace(min(1., gone / max(D_, 1e-3)), 1, n)[:, None]
    if v[0, 0] >= 1: return to
    X = P * (1 - v) + to * v; X[:, 2] -= slack * 4 * (v * (1 - v))[:, 0]; dist = v[:, 0] * D_; i = np.interp(np.maximum(0, min(a, A.len) - dist), A.s, np.arange(len(A.s))).astype(int); mem = A.q[i] - A.q[i[0]]; mem = mem - np.linspace(0, 1, n)[:, None] * mem[-1]; k = curl * np.exp(-dist / 1.6) * np.minimum(1, dist * 3) * .6; X = X + mem * k[:, None]; X[:, 2] += .05 * np.sin(dist * 5 - t * 30) * np.exp(-dist / 5) * np.minimum(1, dist)
    wd = np.interp(np.arange(n), [0, 8], [float(np.interp(min(a, A.len), A.s, A.w)) or thin, thin]); _runs(c, X, np.maximum(wd, thin * .8), col, 1., 9); return P
# ------------------------------------------------------------------ 4  writing on the real room
class Surface:
    """a real wall, beam or floor of his office as a sheet to write on. a, b = two points of the 1740-wide plate (see room.L_) between which the baseline runs. (u, v) in room lengths: u along the baseline, v toward the top of the picture (so writing always stands upright to the reader). Follows the tracked shot, the push and the orbit exactly as the room does"""
    def __init__(s, name, a, b, flip=False):
        import room; O = M.office(); l = next(l for l in O.L if l['name'] == name); e = room.EXT / room.Q; ray = lambda p: room.KI @ np.array((p[0] * room.Q, (p[1] + e) * room.Q, 1.)); X = lambda p: ray(p) / (l['n'] @ ray(p)); s.O, s.room = O, room; s.A, B = X(a), X(b); s.len = float(np.linalg.norm(B - s.A)); s.u = (B - s.A) / s.len; n = l['n'] / np.linalg.norm(l['n']); s.v = np.cross(n, s.u); s.n = n; P = lambda X: (X / X[2])[1]; s.v = s.v * (1 if (P(s.A + s.v * .1) < P(s.A)) != flip else -1)
    def frame(s, c):
        T = c.T; L = M.lit(T); st = M.room_state(T); r = s.room; f = M.SRCF(T); yaw = (st['yaw'] + .34 * c.oy) * L; pit = -(st['pitch'] + .34 * c.op_) * L; R = r.Ry(yaw) @ r.Rx(-pit); piv = np.array((0, .4, 17.)); s.R, s.t = R, piv - R @ piv - np.array((st['side'] * L, 0, st['dolly'] * L)); s.F = (np.diag([M.W / 2160, M.H / 3840, 1.]) @ M.VIEWR(T) @ np.diag([4., 4., 1.]) if M.VERT else np.diag([4., 4., 1.])) @ s.O.pose(f) @ r.KC
    def px(s, c, uv, off=0.):
        """(n, 2) surface points -> frame pixels and pixels per unit there. off = lifted off the surface toward the lens side"""
        if getattr(s, '_T', None) != (c.T, c.oy, c.op_): s.frame(c); s._T = (c.T, c.oy, c.op_)
        uv = np.asarray(uv, float).reshape(-1, 2); X = s.A + uv[:, :1] * s.u + uv[:, 1:] * s.v - s.n * off; Y = X @ s.R.T + s.t; q = Y @ s.F.T; z = np.maximum(Y[:, 2], .5); return q[:, :2] / np.maximum(q[:, 2:], 1e-3), s.F[0, 0] / z
    def text(s, c, T, u=0., v=0., p=1., col=WH, p0=0., wk=1., f=None, seed=0, squeeze=1.):
        """a Text laid on the surface; u, v = left end of its baseline"""
        for l in T.L:
            pp, q0 = cl((p - l['a']) / (l['b'] - l['a'])) if p < 1 else 1., cl((p0 - l['a']) / (l['b'] - l['a'])) if p0 > 0 else 0.; k = f(l) if f else {}
            if pp <= q0 or k is None: continue
            t = [_len(P) for P, _ in l['S']]; tot = sum(t); a = 0.
            for j, (P, w) in enumerate(l['S']):
                q, sc = s.px(c, P * (squeeze, 1) + (u + k.get('du', 0.), v + k.get('dv', 0.))); g = np.gradient(q, axis=0); 
                n = np.c_[-g[:, 1], g[:, 0]] / (np.hypot(*g.T)[:, None] + 1e-6)                    # pressure measured on the surface, seen from here
                q2, _ = s.px(c, P * (squeeze, 1) + (u + k.get('du', 0.) + .01, v + k.get('dv', 0.))); q3, _ = s.px(c, P * (squeeze, 1) + (u + k.get('du', 0.), v + k.get('dv', 0.) + .01)); J = np.hypot(((q2 - q) * n).sum(1), ((q3 - q) * n).sum(1)) * 100
                stroke(c, q, w * J * wk, k.get('col', col), cl((pp * tot - a) / t[j]), cl((q0 * tot - a) / t[j]), seed + l['i'] * 7 + j); a += t[j]
    def line(s, c, uv, col=WH, w=.06, p=1., p0=0., seed=0): q, sc = s.px(c, uv); stroke(c, q, np.full(len(q), w) * sc, col, p, p0, seed)
def front_blur(c, draw, n=14, shut=.55):
    """the engine only blurs what is behind him. draw(T) paints something that passes IN FRONT of him; this gives it the same shutter"""
    if n < 2 or c.K < .2:
        with c.front(): draw(c.T)
        return
    keep, Q, T0 = c.q, [], c.T; x = c.T * M.F
    if not -.002 <= x - round(x) < .07: return                                 # of the engine's own eight shutter pictures only the middle one keeps what lies in front
    T0 = round(x) / M.F
    for j in range(n): c.q = []; draw(T0 + ((j + .5) / n - .5) * shut / M.F); Q.append(c.q)
    c.q = keep
    def f(im):
        acc = np.zeros(im.shape, np.uint16)
        for q in Q: k = im.copy(); [g(k, *a) for g, a in q]; acc += k
        im[:] = (acc // n).astype(np.uint8)
    c.later.append((f, ()))
# ------------------------------------------------------------------ 5  acting: feet that do not slide, a letter with a face, two people
def gait(dist, S=.9, off=0., st=.58, lift=.3):
    """one foot of a walker who has travelled dist: (x of the foot relative to the body, height). planted feet stay exactly where they were put down"""
    ph = dist / S + off; n = math.floor(ph); fr = ph - n; x0 = S * (n + st / 2 - off)
    if fr < st: return x0 - dist, 0.
    u = (fr - st) / (1 - st); return x0 + S * ease(u) - dist, lift * sn(pi * u)
def limb(a, b, L, side=1.):
    """two bones of total length L from a to b (x, z): the joint bends to `side`, softly, as a pen would draw it"""
    a, b = np.asarray(a, float), np.asarray(b, float); v = b - a; d = math.hypot(*v) + 1e-6; d2 = min(d, L * .999); b = a + v / d * d2; h = math.sqrt(max(0, (L / 2) ** 2 - (d2 / 2) ** 2)); k = (a + b) / 2 + np.array((-v[1], v[0])) / d * h * side; u = np.linspace(0, 1, 9)[:, None]; return (1 - u) ** 2 * a + 2 * u * (1 - u) * (k * 1.5 - (a + b) * .25) + u * u * b
def _eye(c, q, r, look, lid=0., wide=1., col=WH, mood=1.):
    """q = centre in frame pixels, r in pixels. white of the eye + pupil; lid closes from above"""
    r = r * wide
    if lid > .86:
        u = np.linspace(-1, 1, 9); c.pen(np.c_[q[0] + u * r * 1.05, q[1] + mood * r * .5 * (1 - u * u) - mood * r * .1], col, r * .42, seed=3); return
    a = np.linspace(0, 2 * pi, 26); e = np.c_[np.cos(a), np.sin(a)]; z = e.copy(); z[:, 1] = np.maximum(z[:, 1], -1 + 2 * lid); c.fill(q + z * r * 1.24, CARD); c.fill(q + z * r, col); p = np.array((look[0], -look[1])) * r * .46; pp = e * r * .47 + p; pp[:, 1] = np.maximum(pp[:, 1], r * (-1 + 2 * lid)); c.fill(q + pp, CARD)
    if lid > .12: h = math.sqrt(max(0, 1 - (-1 + 2 * lid) ** 2)); c.pen([(q[0] - r * h * 1.12, q[1] + r * (-1 + 2 * lid)), (q[0] + r * h * 1.12, q[1] + r * (-1 + 2 * lid))], col, r * .3, seed=4)
def aitch(c, pos, s=1., look=(0, 0), lid=0., wink=0., wide=1., brow=.5, browz=0., mouth=.5, open_=0., bow=0., sq=1., lean=0., dist=None, S=.8, lift=.3, leg=.42, hands=None, col=WH, R=None, d=1, p=1., eyes=1., toe=False, yaw=0., feet=None, arms=.5):
    """THE CHARACTER: the letter H. Its two uprights carry the eyes, its crossbar is the mouth. Every line in this story starts with it (HOPE, HI, HOW, HAVE).
    pos = the ground under it. s = cap height. look = where it looks (-1..1). brow + worried, - sure. mouth -1..1. bow = bends over (radians, to its front d). sq = squash/stretch. dist = distance walked (moves the feet). leg = length of the legs (0 = just the letter). hands = [(x, z[, how far out 0..1]) or None, ...] targets in units of s from the feet. returns useful points"""
    G = glyph('H')[0]; pos = np.asarray(pos, float); R = rot(yaw=yaw) if R is None else R; h0 = leg * (1 + (sq - 1) * .8)
    def tf(P): P = np.asarray(P, float).reshape(-1, 2) - (.42, 0.); P = squash(P, sq); P = bend(P * (d, 1), bow, .12, .95) * (d, 1); P = P + np.c_[P[:, 1] * lean, np.zeros(len(P))]; return P + (0, h0)
    rm = lambda P: np.c_[P[:, 0] * s, np.zeros(len(P)), P[:, 1] * s] @ R.T + pos
    def dr(P, w, seed, col=col, p=1.): q, y = c._p(rm(P)); k = np.clip(M.D / y * c.cf, .05, 4.) * M.Z * s; stroke(c, q, np.broadcast_to(w, len(P)) * k, col, p, seed=seed); return q
    if leg > .02:
        for i, (x, ph) in enumerate(((.23, 0.), (.63, .5))):
            hip = tf([(x, .1)])[0]; fx, fz = gait(dist / s, S, ph, lift=lift) if dist is not None else (0., 0.); f = np.array((hip[0] * .92 + fx * d, fz)) if feet is None else np.array(feet[i], float); L_ = limb(hip, f, max(leg + .12, math.hypot(*(hip - f)) * 1.02), -d); t = f + ((.06 * d, -.10) if toe else (.17 * d, 0.)); dr(np.r_[L_, [t]], .075, 60 + i)
    for i, (P, w) in enumerate(G[:2]): P = P * (1, .93); dr(tf(P), w * .94, i, p=p)
    P, w = G[2]; u = np.linspace(-1, 1, len(P)); z = P[:, 1] - .01 - mouth * .15 * (1 - u ** 2) + mouth * .05
    if open_ > .02: lo = np.c_[P[:, 0], z - open_ * .30 * (1 - u ** 2) - .02]; c.fill(c.px(rm(tf(np.r_[np.c_[P[:, 0], z], lo[::-1]]))), CARD); dr(tf(lo), w * .55, 8)
    dr(tf(np.c_[P[:, 0], z]), w * .92, 2, p=p); E = []
    if eyes > .02:
        for i, x in enumerate((.20, .70)):
            q = c.px(rm(tf([(x, 1.02 + .02 * i)])))[0]; r = .165 * s * M.Z * c.scale(pos) * eyes; E.append(q); _eye(c, q, r, look, max(lid, wink * i), wide, col)
            if abs(brow) + abs(browz) > .02: g = 1 if i == 0 else -1; b = tf([(x - .15 * g, 1.31 + browz * .14 - .06 * brow), (x, 1.345 + browz * .14 + .015 * brow), (x + .15 * g, 1.31 + browz * .14 + .10 * brow)]); dr(b, .058, 20 + i)
    Hn = []
    if hands:
        for i, h in enumerate(hands):
            if h is None or (len(h) > 2 and h[2] < .04): continue
            a = tf([((.2, .66)[i], .40)])[0]; h = a + (np.array(h[:2]) - a) * (h[2] if len(h) > 2 else 1.); A = limb(a, h, max(arms * min(1, math.hypot(*(np.array(h) - a)) * 1.6), math.hypot(*(np.array(h) - a)) * 1.03), (1 if i == 0 else -1)); dr(A, .062, 30 + i); Hn.append(rm(np.array([h]))[0])
    return dict(eyes=E, hands=Hn, top=rm(tf([(.42, 1.3)]))[0], head=rm(tf([(.42, .6)]))[0])
def walker(c, ch, pos, s=1., feet=((-.2, 0.), (.2, 0.)), leg=.42, sq=1., bow=0., lean=0., col=WH, d=1, toe=False, seed=0):
    """any letter on two legs. pos = ground point under its middle, feet = where its feet are, in units of s from there"""
    S, adv = glyph(ch); pos = np.asarray(pos, float); h0 = leg * (1 + (sq - 1) * .8); lo = min(P[:, 1].min() for P, _ in S)
    def tf(P): P = np.asarray(P, float) - (adv / 2, 0.); P = squash(P, sq); P = bend(P * (d, 1), bow, .12, .95) * (d, 1); return P + np.c_[P[:, 1] * lean, np.zeros(len(P))] + (0, h0)
    def dr(P, w, sd): q, y = c._p(pos + np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]] * s); k = np.clip(M.D / y * c.cf, .05, 4.) * M.Z * s; stroke(c, q, np.broadcast_to(w, len(P)) * k, col, seed=seed + sd)
    for i, f in enumerate(feet):
        x = adv * ({'P': (.30, .40), 'F': (.30, .40), 'Y': (.36, .46), 'T': (.44, .54), 'V': (.40, .50)}.get(ch, (.34, .62))[i]); al = np.concatenate([P for P, _ in S]); z = al[np.abs(al[:, 0] - x) < .10]; hip = tf([(x, (z[:, 1].min() if len(z) and ch not in 'PFTYV' else lo) + .03)])[0]; f = np.asarray(f, float); L_ = limb(hip, f, max(leg + .10, math.hypot(*(hip - f)) * 1.02), -d); dr(np.r_[L_, [f + ((.06 * d, -.10) if toe else (.17 * d, 0.))]], .075, 60 + i)
    for j, (P, w) in enumerate(S): dr(tf(P), w, j)
def doll(c, pos, s=1., d=1, spine=0., tilt=0., crouch=0., feet=((-.22, 0), (.22, 0)), hands=((-.5, .95), (.5, .95)), look=(0, 0), brow=0., lid=0., mouth=None, tie=False, hair=0, col=WH, w=15, elbow=(1, -1), sit=False, eyes=True, back_=None, hr=.42, tash=False):
    """a person in a dozen lines, 3.1 units tall at s=1. spine = curl of the back (+ hangs forward to d), tilt = the head on its neck, crouch lowers the hips, hands and feet are targets from the ground point (x to its front); a hand may be 'ear' (holds a phone there, follows the head). hair 1 = tidy parting (owner), 2 = a loose strand (sender), 3 = long hair, 0 = bald. tash = a moustache. back_ = fn called after the legs and before the body, to put something behind it"""
    pos = np.asarray(pos, float); hipz = 1.02 - crouch; hip = np.array((-.10 * abs(spine) * 1.2, hipz)); th = np.linspace(0, 1, 8); ang = spine * th; st = np.c_[np.sin(ang), np.cos(ang)] * (1.0 / 7); sp = hip + np.r_[[(0, 0)], np.cumsum(st[1:], 0)]; ne = sp[-1]; a2 = spine + tilt; hd = ne + np.array((sn(a2), cs(a2))) * (hr + .04)
    rm = lambda P: np.asarray(pos) + np.c_[np.asarray(P)[:, 0] * s * d, np.zeros(len(P)), np.asarray(P)[:, 1] * s]; W_ = w * (.5 + .5 * s); L = lambda P, k=1., sd=0: c.path(rm(np.asarray(P, float)), col, W_ * k, seed=sd)
    if not sit:
        for i, f in enumerate(feet): f = np.asarray(f, float); q = limb(hip, f, 1.14, 1.); L(np.r_[q, [q[-1] + (.17, 0)]], 1, 40 + i)
    if back_: back_()
    sh = sp[-2]; hands = [hd + np.array((cs(a2), -sn(a2))) * -.54 + np.array((sn(a2), cs(a2))) * -.20 if isinstance(h, str) else h for h in hands]
    L(sp, 1.05, 44)
    for i, h in enumerate(hands):
        if h is not None: L(limb(sh, h, 1.10, elbow[i]), .95, 46 + i)
    a = np.linspace(.4, .4 + 2 * pi, 30); H_ = hd + np.c_[np.cos(a), np.sin(a)] * hr; c.fill(c.px(rm(H_))); L(H_, 1, 48); u, v = np.array((cs(a2), -sn(a2))), np.array((sn(a2), cs(a2)))
    if hair == 1: L([hd + v * hr * .98 - u * hr * .55, hd + v * hr * 1.18 + u * .02, hd + v * hr * .82 + u * hr * .72], .9, 50); L([hd + v * hr * .98 - u * hr * .55, hd + v * hr * .55 - u * hr * .92], .9, 51)
    if hair == 2: L([hd + v * hr * 1.0, hd + v * hr * 1.35 + u * .10, hd + v * hr * 1.22 + u * .30], .75, 50); L([hd + v * hr * 1.0 - u * .06, hd + v * hr * 1.42 - u * .02], .7, 51)
    if hair == 3:
        for g in (-1, 1): L([hd + v * hr * 1.10 + u * .02 * g, hd + v * hr * .98 + u * g * hr * .62, hd + v * hr * .35 + u * g * hr * 1.16, hd - v * hr * .55 + u * g * hr * 1.20, hd - v * hr * 1.22 + u * g * hr * 1.10, hd - v * hr * 1.36 + u * g * hr * 1.46], 1.0, 58 + (g > 0))
        L([hd + v * hr * .60 - u * hr * .80, hd + v * hr * .74 - u * hr * .1, hd + v * hr * .50 + u * hr * .84], .8, 60)
    if tie: t = sh + (.03, -.02); q = np.array([t, t + (.12, -.16), t + (.16, -.60), t + (.04, -.72), t + (-.04, -.58), t + (.02, -.16), t]); c.fill(c.px(rm(q)), RED if tie == 2 else CARD); L(q, .7, 52)
    if eyes:
        for i, x in enumerate((-.10, .20)):
            e = hd + u * (x + look[0] * .10) + v * (.02 + look[1] * .10)
            if lid > .8: L([e - u * .08 + v * .02, e - v * .03, e + u * .08 + v * .02], .75, 53 + i)
            else: c.fill(c.px(rm([e + np.array((cs(b) * .055, sn(b) * .085 * (1 - lid))) for b in np.linspace(0, 6.28, 12)])), col)
            if brow: g = 1 if i == 0 else -1; b = e + v * .19; L([b - u * .095 - v * brow * .06 * g, b + u * .095 + v * brow * .06 * g], .7, 55 + i)
        if tash: m = hd - v * .13 + u * (.05 + look[0] * .08); L([m - u * .24 - v * .07, m - u * .10 + v * .03, m + v * .00, m + u * .10 + v * .03, m + u * .24 - v * .07], 1.5, 61)
        if mouth is not None: m = hd - v * (.20 + .05 * bool(tash)) + u * (.05 + look[0] * .08); L([m - u * .11 + v * mouth * .06, m - v * mouth * .05, m + u * .11 + v * mouth * .06], .7, 57)
    return dict(turn=a2, hands=[None if h is None else rm([h])[0] for h in hands], head=rm([hd])[0], neck=rm([ne])[0], hip=rm([hip])[0])
def marker(c, tip, ang=.9, s=1., col=RED, ln=2.6, lift=0.):
    """the visible pen, nib on `tip` (room point); ang = lean from upright to the right. lift raises it off the paper"""
    t = c.px(np.asarray(tip, float))[0]; k = M.Z * c.scale(tip) * s; u = np.array((sn(ang), -cs(ang))); v = np.array((u[1], -u[0])); t = t + u * lift * k; P = lambda a, b: t + (u * a + v * b) * k; W_ = 13 * min(1.3, .4 + .6 * s)
    c.fill([P(.0, .05), P(.0, -.05), P(.2, -.10), P(.2, .10)], col); c.fill([P(.2, .13), P(.2, -.13), P(.52, -.24), P(ln, -.24), P(ln, .24), P(.52, .24)]); c.pen([P(.2, .13), P(.52, .24), P(ln, .24), P(ln, -.24), P(.52, -.24), P(.2, -.13), P(.2, .13)], WH, W_, seed=70); c.pen([P(.52, .24), P(.52, -.24)], WH, W_ * .8, seed=71); c.pen([P(.95, .24), P(.95, -.24)], col, W_ * 1.5, seed=72); c.pen([P(ln - .45, .24), P(ln - .45, -.24)], WH, W_ * .8, seed=73)
def strike(c, x0, x1, z, p, y=-.02, col=RED, w=.15, seed=0, wild=1.):
    """a line through words from x0 to x1, with the speed and overshoot of a hand; returns the nib"""
    u = np.linspace(0, 1, 26); g = np.random.default_rng(seed + 3); a, b = g.uniform(-.07, .07, 2) * wild; X = np.c_[x0 - .16 + u * (x1 - x0 + .36), np.full(26, y), z + a * (1 - u) + b * u + .035 * np.sin(u * 7 + seed)]; q, d = c._p(X); k = np.clip(M.D / d * c.cf, .05, 4) * M.Z; stroke(c, q, w * k * (1.08 - .3 * u), col, p, seed=seed); i = p * 25; return np.array([np.interp(i, range(26), X[:, j]) for j in range(3)])
def through(t, K):
    """a hand that never stops dead: position at t on a smooth path through K = [(second, point, velocity), ...]"""
    if t <= K[0][0]: return np.array(K[0][1], float)
    for (a, p, v), (b, q, w) in zip(K, K[1:]):
        if t < b: h = b - a; u = (t - a) / h; p, q, v, w = (np.asarray(z, float) for z in (p, q, v, w)); return (1 + 2 * u) * (1 - u) ** 2 * p + u * (1 - u) ** 2 * h * v + u * u * (3 - 2 * u) * q + u * u * (u - 1) * h * w
    return np.array(K[-1][1], float)
def pop(t, a, d=.34, k=.28):
    """arrival of a thing with weight: (scale, squash). small, overshoots tall, lands flat, settles"""
    x = (t - a) / d
    if x <= 0: return 0., 1.
    return min(1., out(x * 1.8, 2)), 1 + k * math.exp(-3.2 * x) * cs(7.5 * x - .3)
_HD = {}
def finger(T, i=8, hand=None, soft=3):
    """his real fingertip in the room (4 thumb, 8 index, 20 little finger; 0 wrist), from the hand tracking, steadied over a few frames and never across a cut. None when no hand is seen: a drawn line can start in his hand"""
    if 'p' not in _HD: _HD['p'] = np.concatenate([np.load(f'{M.LF}/hands_{k}.npz')['p'] for k in range(4)])
    f = M.SRCF(T); f0 = M.CLIP0(T); Q = []; W = []
    for k in range(-soft * 2, soft * 2 + 1):
        if f + k < f0 or f + k >= len(_HD['p']): continue
        q = _HD['p'][f + k][:, i]; q = q[np.isfinite(q[:, 0])]
        if len(q): Q.append(q[q[:, 0].argmin()] if hand is None else q[0]); W.append(math.exp(-k * k / (2. * soft * soft)))
    if not Q: return None
    x, y = np.average(Q, 0, W); v = M.VIEW(T) if M.VERT else np.eye(3); return M.at(v[0, 0] * x + v[0, 2], v[1, 1] * y + v[1, 2])
def cord(c, a, b, via, col=WH, coils=9, r=.20, w=11, p=1., pulse=(), t=0., grow=1.):
    """a curly telephone cord from a to b, hanging through `via`. pulse = [(position 0..1, colour)]: what is being said runs along it"""
    u = np.linspace(0, 1, 420); X = np.stack([np.asarray(a, float) * 1.] * 420) * ((1 - u) ** 3)[:, None]; V = [np.asarray(a, float), *[np.asarray(v, float) for v in via], np.asarray(b, float)]; n = len(V) - 1; X = sum(math.comb(n, i) * ((1 - u) ** (n - i) * u ** i)[:, None] * V[i] for i in range(n + 1)); T_ = np.gradient(X, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True) + 1e-9; N = np.c_[-T_[:, 2], np.zeros(420), T_[:, 0]]; e = np.clip((u - .30) / .10, 0, 1) * np.clip((.80 - u) / .10, 0, 1); e = e * e * (3 - 2 * e); ph = 2 * pi * coils * np.clip((u - .30) / .5, 0, 1); X = X + N * (e * r * np.sin(ph))[:, None] + T_ * (e * r * 1.05 * (1 - np.cos(ph)))[:, None]; q, y = c._p(X); k = c.scale(X[210]); stroke(c, q, np.full(420, w * k), col, p, seed=77, boil=.6)
    for pu, cc in pulse:
        if 0 < pu < 1: m = np.abs(u - pu) < .045; i = np.nonzero(m)[0]; stroke(c, q[i], w * k * (1 + 1.6 * np.cos((u[i] - pu) / .045 * pi / 2) ** 2), cc, seed=78, boil=0)
    return X
def wire(c, P, tip=1e9, coil=(0., 0.), n=9, r=.2, w=12, col=WH, pulse=(), seed=77, y0=None):
    """a telephone line along any path P (room points), laid down as far as `tip` units from its start: it can grow, stop, run on, pull back. curly between coil[0] and coil[1] units. pulse = [(units from the start, colour)]: what is being said runs along it. returns path length and where the tip is"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T_ = L[-1]; m = 620; s = np.linspace(0, T_, m); X = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1); k = np.exp(-np.arange(-14, 15) ** 2 / 60.); k /= k.sum(); X = np.stack([np.convolve(np.r_[np.full(14, v[0]), v, np.full(14, v[-1])], k, 'valid') for v in X.T], 1); base = X.copy(); tip = min(tip, T_)
    if coil[1] > coil[0]:
        d = np.gradient(X, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; N = np.c_[-d[:, 2], np.zeros(m), d[:, 0]]; g = (coil[1] - coil[0]) / n; e = np.clip((s - coil[0]) / g, 0, 1) * np.clip((coil[1] - s) / g, 0, 1); e = e * e * (3 - 2 * e); ph = 2 * pi * np.clip((s - coil[0]) / g, 0, n); X = X + N * (e * r * np.sin(ph))[:, None] + d * (e * r * 1.05 * (1 - np.cos(ph)))[:, None]
    q, y = c._p(X); kk = c.scale(X[m // 2]); j = int(np.searchsorted(s, tip)); j = max(0, min(m, j))
    for a in range(0, j - 1, 150): b = min(j, a + 153); stroke(c, q[a:b], np.full(b - a, w * kk), col, seed=seed, boil=0)          # in pieces, so the loops stay round
    for pu, cc in pulse:
        if 0 < pu < tip: i = np.nonzero(np.abs(s[:j] - pu) < .55)[0]; len(i) > 2 and stroke(c, q[i], w * kk * (1 + 1.5 * np.cos((s[i] - pu) / .55 * pi / 2) ** 2), cc, seed=seed + 1, boil=0)
    return T_, np.array([np.interp(tip, s, base[:, i]) for i in range(3)])
# ------------------------------------------------------------------ 6  letters as drawn boxes in true perspective (thin lines, dark paper, never fat 3D)
_O = {}
def outline(ch):
    """contours of a letter, cap height 1: [(n, 2)], outer ones and holes"""
    if ch not in _O:
        from PIL import Image, ImageDraw; im = Image.new('L', (EM * 2, EM * 2)); ImageDraw.Draw(im).text((EM * .5, EM * 1.4), ch, font=_font(), fill=255, anchor='ls'); m = cv2.GaussianBlur(np.asarray(im), (0, 0), 5); C, _ = cv2.findContours(np.uint8(m > 127), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); _O[ch] = [np.c_[q[:, 0] - EM * .5, EM * 1.4 - q[:, 1]] / _cap() for q in (cv2.approxPolyDP(k, 3.2, True)[:, 0].astype(float) for k in C if len(k) > 40)]
    return _O[ch]
class Blocks:
    """drawn boxes in the shape of words. draw(c, pos, R=rot(yaw), depth=.6, f=per letter motion as in Text)"""
    def __init__(s, text, size=1., track=.06):
        s.size, s.L, x = size, [], 0.
        for i, ch in enumerate(text.upper()):
            if ch == ' ': x += .3 * size; continue
            a = glyph(ch)[1] * size; s.L.append(dict(i=len(s.L), ch=ch, x=x, adv=a, C=[q * size for q in outline(ch)])); x += a + track * size
        s.w = x; s.n = len(s.L)
    def draw(s, c, pos, R=None, depth=.6, col=WH, side=None, w=11, f=None, align='c', p=1., paper=CARD, hatch=0.):
        R = I3 if R is None else R; o = {'c': -s.w / 2, 'l': 0, 'r': -s.w}[align]; pos = np.asarray(pos, float); J = []
        for l in s.L:
            k = f(l) if f else {}
            if k is None: continue
            Rl = R @ np.asarray(k.get('R', I3)); m = np.array((l['adv'] / 2, 0, s.size / 2)); ce = pos + R @ (np.array((o + l['x'], 0, 0)) + m) + np.asarray(k.get('d', (0, 0, 0)), float); J.append((-c._p(ce)[1][0], l['i'], l, k, Rl, ce, m))
        for _, _, l, k, Rl, ce, m in sorted(J, key=lambda z: z[:2]):
            kk = k.get('k', 1.); cc = k.get('col', col); pp = k.get('p', p); F_, B_, V_ = [], [], []
            for C in l['C']: X = (np.c_[C[:, 0], np.zeros(len(C)), C[:, 1]] - m) * kk; F_.append(c.px((X - (0, depth / 2, 0)) @ Rl.T + ce)); B_.append(c.px((X + (0, depth / 2, 0)) @ Rl.T + ce)); V_.append(c._p(X @ Rl.T + ce)[1])
            wd = w * min(1.4, c.scale(ce) * (.6 + .4 * s.size)) * k.get('wk', 1.); fr = (Rl @ np.array((0, -1., 0))) @ (ce - s_cam(c)) < 0; Q = []; near, far = (F_, B_) if fr else (B_, F_)
            for a, b, y in zip(near, far, V_):
                n = len(a); ar = np.array([_area(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]); vis = ar > 0 if fr else ar < 0
                for i in range(n):
                    if vis[i]: Q.append((-(y[i] + y[(i + 1) % n]), a[i], a[(i + 1) % n], b[(i + 1) % n], b[i], _corner(a, i) or not vis[i - 1], _corner(a, (i + 1) % n) or not vis[(i + 1) % n], i))
            for _, a0, a1, b1, b0, e0, e1, i in sorted(Q, key=lambda z: z[0]):
                if pp > .5: c.fill([a0, a1, b1, b0], paper)
                sc_ = mix(CARD, side or cc, .62); c.pen([b0, b1], sc_, wd * .7, cl(pp * 2 - 1), seed=i)
                if e0: c.pen([a0, b0], sc_, wd * .7, cl(pp * 2 - 1), seed=i + 40)
                if e1: c.pen([a1, b1], sc_, wd * .7, cl(pp * 2 - 1), seed=i + 80)
            if pp > .5: _fillh(c, near, paper)
            for j, a in enumerate(near): c.pen(np.r_[a, a[:1]], cc, wd, cl(pp * 1.6), seed=j + l['i'] * 5)
        return s.w
_area = lambda *q: sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))
def _corner(a, i): u, v = a[i] - a[i - 1], a[(i + 1) % len(a)] - a[i]; return abs(u[0] * v[1] - u[1] * v[0]) > .72 * np.hypot(*u) * np.hypot(*v)
def s_cam(c): return (c.cp - c.oP) @ c.oR + c.oP                              # where the lens is, in room units, including the orbit
def _fillh(c, Q, col):
    def f(im): cv2.fillPoly(im, [np.ascontiguousarray(np.round(q * c.K * 16).astype(np.int32)) for q in Q], col, cv2.LINE_AA, 4)
    c._do(f)
# ------------------------------------------------------------------ 7  plain captions, native look, better manners (drop-in for vert.caption)
_WEAK = set("a an the of to and or but with for in on at from by as is are was were am i i'm we we're you your you've my it's its it that this these those how what if so just about because have has had like".split())
def caption_groups(words, cen=None, most=22, cuts=(), keep=()):
    """lines of 2 to 5 words cut where he breathes or where the sense breaks, never leaving 'of' or 'well' alone on screen. cuts = seconds of the clip cuts (never read across one), keep = phrases that must stay whole: [(from, to, [(word, from, to), ...])]"""
    import re; cen = cen or {}; W = []; fix = lambda x: re.sub(r"[A-Za-z']+", lambda k: cen.get(k[0].lower(), k[0]), x)
    for a, b, w in [(a + (b - a) * i / len(w.split()), a + (b - a) * (i + 1) / len(w.split()), x) for a, b, w in words for i, x in enumerate(w.split())]:
        if w[0] in ',-%' and W: W[-1] = (W[-1][0], b, W[-1][2] + w); continue
        W.append((a, b, w))
    n = len(W); stop = lambda i: bool(re.search(r'[.?!]$', W[i][2])); best = [0.] + [1e9] * n; frm = [0] * (n + 1); nm = [re.sub(r"[^a-z0-9$]", '', x[2].lower()) for x in W]; no = set(); whole = set()
    for q in keep:
        q = [re.sub(r"[^a-z0-9$]", '', x.lower()) for x in q.split()]
        for i in range(n - len(q) + 1):
            if nm[i:i + len(q)] == q: no |= {i + k for k in range(1, len(q))}; len(q) > 3 and whole.add((i, i + len(q)))
    hard = lambda k: W[k + 1][0] - W[k][1] > .5 or W[k + 1][0] - W[k][0] > .95 or stop(k) or any(W[k][0] + .02 < z <= W[k + 1][0] + .06 for z in cuts)
    for j in range(1, n + 1):
        for i in range(max(0, j - 5), j):
            g = W[i:j]; t = ' '.join(x[2] for x in g); c = 0.
            if j - i > 1 and ((len(t) > most and (i, j) not in whole) or any(hard(k) and k + 1 not in no for k in range(i, j - 1))): continue
            last = re.sub(r"[^a-z']", '', g[-1][2].lower()); end_ = j == n or hard(j - 1); dur = (W[j][0] if j < n else g[-1][1] + .4) - g[0][0]
            c += 1.0 + .012 * (len(t) - 16) ** 2 * (len(t) < 16) + 2.2 * (last in _WEAK and not end_) - .6 * (g[-1][2][-1] in ',.?!') + 9. * max(0, .6 - dur) + 5. * sum(min(.3, W[k + 1][0] - W[k][1]) for k in range(i, j - 1)) + 1.2 * (j - i == 1 and not (end_ and (i == 0 or hard(i - 1)))) + 4 * (j in no) - 1.5 * ((i, j) in whole) + .4 * sum(W[k][2][-1] == ',' for k in range(i, j - 1))
            if best[i] + c < best[j]: best[j], frm[j] = best[i] + c, i
    o = []; j = n
    while j > 0: o.append((frm[j], j)); j = frm[j]
    o = o[::-1]; G = []
    for k, (i, j) in enumerate(o):
        nx = W[o[k + 1][0]][0] if k + 1 < len(o) else W[-1][1] + .6; a = max(0., W[i][0] - .05); a = 0. if a < .3 else a; b = W[j - 1][1] + .45; b = nx - .05 if nx - b < .3 else b; ws = [(fix(x[2]), x[0], x[1]) for x in W[i:j]]; ws[-1] = (ws[-1][0].rstrip('.,'), *ws[-1][1:]); G.append((a, b, ws))
    return G
KEEP = []                                                                  # phrases a reel wants on one line, even across a breath: ti.KEEP.append('because you\'re')
def captions(V, soon=.42, notes=(), keep=('see you later', 'you know')):
    """vert.caption = type_ink.captions(vert). Same font, size and place as before. What changed: lines break on sense, words he has not said yet wait at `soon` strength and come up as he says them, so the eye rides his voice, and the shadow is tight.
    notes = [('John', nth)]: that word gets crossed out by the pen the moment he drops it"""
    C = {}
    def caption(im, T, K):
        if C.get('n') != V.R['name']: C.clear(); C.update(n=V.R['name'], g=caption_groups(V.R['words'], V.CEN, cuts=[a / M.F for a, *_ in V.R['seg'][1:]], keep=(*keep, *KEEP)))
        for a, b, ws in C['g']:
            if not a <= T < b: continue
            key = (a, K)
            if key not in C:
                from PIL import Image, ImageDraw, ImageFont; ft = ImageFont.truetype(V.FONT, round(116 * K)); sp = ft.getlength(' '); w, h = im.shape[1], int(280 * K); x = (w - sum(ft.getlength(t) for t, *_ in ws) - sp * (len(ws) - 1)) / 2; A, X = [], []
                for t, *_ in ws: q = Image.new('L', (w, h)); ImageDraw.Draw(q).text((x, h / 2), t, font=ft, fill=255, anchor='lm'); A.append(np.asarray(q, np.float32) / 255); X.append((x, x + ft.getlength(t))); x += ft.getlength(t) + sp
                q = np.max(A, 0); sh = np.clip(cv2.GaussianBlur(q, (0, 0), 7 * K) * .85 + cv2.GaussianBlur(q, (0, 0), 20 * K) * .7, 0, .62); C[key] = (A, sh[..., None], X)
            A, sh, X = C[key]; al = np.max([m * (soon + (1 - soon) * ease((T - t0 + .05) / .10)) for m, (_, t0, _) in zip(A, ws)], 0)[..., None]; y = int(np.clip(V.capy(T) * K - al.shape[0] / 2, 0, im.shape[0] - al.shape[0])); im = im.copy(); r = im[y:y + al.shape[0]].astype(np.float32) * (1 - sh); im[y:y + al.shape[0]] = (r * (1 - al) + 255 * al + .5).astype(np.uint8)
            for (t, t0, t1), (x0, x1) in zip(ws, X):
                if any(t.lower().strip(',.?!') == q.lower() for q in notes) and T > t1: p = ease((T - t1) / .16); c = M.Canvas(im, T, K); u = np.linspace(0, 1, 14); stroke(c, np.c_[x0 - 10 * K + (x1 - x0 + 20 * K) * u, y + al.shape[0] / 2 + (6 - 10 * u + 5 * np.sin(u * 6)) * K] / K, np.full(14, 17.), RED, p)
            break
        return im
    return caption
