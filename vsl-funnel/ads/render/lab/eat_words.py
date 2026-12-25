"""eat_words: text as food. Letters are small grains with friction; they are swallowed, fall into a belly whose skin is a real soft line (length, air, weight), slosh, push it out, come up again, spill over his real shoulder.
Everything here lives in the pixels of his picture (3840x2160, y down, y < 0 = above the picture), so ink is nailed to the place whatever the camera does. Notes: eat_words.md
    b = Belly(neck=(2900, 300), wide=150, per=3000, floor=2100, n=1400)          bake
    b.run(9.9, each, 'eat_c')        each(b, t) once a frame: b.gulp(n), b.per, b.air, b.gx, b.push, b.neck, b.spill(...)
    k = take('eat_c'); s = Set(c); s.belly(k, t)                                   draw
    man(s, dict(...))                 the eater: round glasses, a jaw that really chews"""
import ctypes, math, os, subprocess, sys
import cv2, numpy as np
import motion as M
from motion import ease, cl, lerp
HERE = os.path.dirname(os.path.abspath(__file__)); LF, F = M.LF, M.F; A = np.array; pi = math.pi
INK, PAPER, GREEN, GREY = (26, 20, 18), (250, 251, 250), (72, 176, 52), (120, 116, 114)
def _lib():
    so = LF + '/sims/eat_words.so'; src = HERE + '/eat_words.c'; os.makedirs(LF + '/sims', exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', src, '-o', so + '.tmp', '-lm'], check=True); os.replace(so + '.tmp', so)
    return ctypes.CDLL(so)
_L = _lib(); _p = lambda a, t=ctypes.c_float: a.ctypes.data_as(ctypes.POINTER(t)); _f = ctypes.c_float
# ---------------------------------------------------------------- the letters: how often they stand in a book
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; FREQ = A([8.2, 1.5, 2.8, 4.3, 12.7, 2.2, 2, 6.1, 7, .6, .8, 4, 2.4, 6.7, 7.5, 1.9, .5, 6, 6.3, 9.1, 2.8, 1, 2.4, .5, 2, .4]); CELL, SP = 64, 10.
def atlas():
    if 'a' not in _AT:
        from PIL import Image, ImageDraw, ImageFont; o = []; ft = ImageFont.truetype(M.FONT, 330)
        for ch in ABC: q = Image.new('L', (512, 512)); ImageDraw.Draw(q).text((256, 256), ch, font=ft, fill=255, anchor='mm'); q = cv2.dilate(np.uint8(np.asarray(q) > 127), np.ones((9, 9), np.uint8)); b = cv2.boundingRect(q); q = cv2.warpAffine(q, np.float32([[1, 0, 256 - b[0] - b[2] / 2], [0, 1, 256 - b[1] - b[3] / 2]]), (512, 512)); d = cv2.distanceTransform(q, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - q, cv2.DIST_L2, 5); o.append(cv2.resize((128 + d * CELL / 512 * 127 / SP).clip(0, 255).astype(np.float32), (CELL, CELL), interpolation=cv2.INTER_AREA).astype(np.uint8))
        _AT['a'] = np.ascontiguousarray(np.stack(o))
    return _AT['a']
_AT = {}
# ---------------------------------------------------------------- bake
class Belly:
    def __init__(s, neck, wide, per, floor, n=800, r=24., m=90, seed=1, seat=None):
        """neck = middle of his collar, wide = half his shoulders, per = length of his shirt all round, floor = what he sits on"""
        s.g = np.zeros((n, 7), np.float32); s.stv = s.g[:, 6:].view(np.int32); g = s.rng = np.random.default_rng(seed); s.g[:, 5] = r * g.choice([.86, 1., 1.14], n); s.gl = g.choice(26, n, p=FREQ / FREQ.sum()).astype(np.uint8); s.g[:, 4] = g.uniform(-3, 3, n); s.neck, s.wide, s.per, s.floor = A(neck, float), wide, per, floor; s.m = m; s.used = 0; s.seat = seat; s.r0 = s.g[:, 5].copy(); s.born = np.full(n, -9.); s.t = 0.
        s.air, s.give, s.bend, s.grav, s.gx, s.sub, s.it, s.drag, s.mu, s.vmax = .92, .9, .22, 3200., 0., 8, 6, .995, .35, 2600.; s.push = []; s.hf = None; s.skin = np.zeros((m, 5), np.float32)
        R = per / 2 / pi; h = floor - neck[1]; a = np.linspace(0, 2 * pi, m, endpoint=False) - pi / 2; cx, cy = neck[0], neck[1] + min(h, 2 * R) / 2; s.skin[:, 0] = cx + R * np.cos(a); s.skin[:, 1] = cy + min(h, 2 * R) / 2 * np.sin(a); s.skin[:, 2:4] = s.skin[:, :2]; s.skin[:, 4] = 1; s.pins()
    def pins(s):
        """four points of the skin hang on him: two at the collar, two at the shoulders"""
        w, (x, y) = s.wide, s.neck; h = s.m // 2
        for i in (-2, -1, 0, 1, 2):                                      # what he sits on (seat = where, None = he hangs free)
            if s.seat: s.skin[h + i, :2] = s.seat[0] - i * s.per / s.m, s.seat[1]; s.skin[h + i, 2:4] = s.skin[h + i, :2]; s.skin[h + i, 4] = 0
            else: s.skin[h + i, 4] = 1
        for i, (dx, dy) in ((0, (.12 * w, 0)), (1, (.55 * w, .10 * w)), (2, (w, .42 * w)), (-1, (-.12 * w, 0)), (-2, (-.55 * w, .10 * w)), (-3, (-w, .42 * w))): s.skin[i, :2] = x + dx, y + dy; s.skin[i, 2:4] = s.skin[i, :2]; s.skin[i, 4] = 0
    def gulp(s, k, v=900., spread=.35):
        """k letters drop through his collar"""
        for i in range(s.used, min(len(s.g), s.used + k)): a = s.rng.uniform(-1, 1, 3); s.g[i, 0] = s.neck[0] + a[0] * s.wide * spread; s.g[i, 1] = s.neck[1] + s.wide * (.35 + .3 * a[1]); s.g[i, 2] = s.g[i, 0] - a[2] * 2; s.g[i, 3] = s.g[i, 1] - v / F / s.sub; s.stv[i] = 1
        s.used = min(len(s.g), s.used + k)
    def up(s, k):
        """the k letters nearest to his collar leave upwards -> their numbers"""
        q = np.nonzero(s.stv[:, 0] == 1)[0]; q = q[np.argsort(np.hypot(s.g[q, 0] - s.neck[0], s.g[q, 1] - s.neck[1]))[:k]]; s.stv[q] = 0; return q
    def spill(s, k, mouth, v=(-300., 100.), spread=40.):
        """k letters fall out of his mouth into the world"""
        q = s.up(k)
        for i in q: a = s.rng.uniform(-1, 1, 4); s.g[i, :2] = mouth[0] + a[0] * spread, mouth[1] + a[1] * spread * .4; s.g[i, 2:4] = s.g[i, :2] - (A(v) + a[2:] * (160, 90)) / F / s.sub; s.stv[i] = 2; s.born[i] = s.t
    def step(s):
        s.g[:, 5] = s.r0 * np.clip(.12 + (s.t - s.born) * 1.7, .12, 1); s.pins(); P = np.array(s.push, np.float32).reshape(-1, 3); hf, x0, hs = s.hf if s.hf else (np.zeros(1, np.float32), 0., 1.); hf = np.ascontiguousarray(hf, np.float32); R = s.per / 2 / pi
        _L.step(s.g.ctypes.data_as(ctypes.c_void_p), len(s.g), _p(s.skin), s.m, _f(s.per / s.m), _f(s.air * pi * R * R), _f(s.give), _f(s.bend), _f(s.grav), _f(s.gx), s.sub, s.it, _f(s.drag), _f(s.mu), _p(hf), _f(x0), _f(hs), len(hf) if s.hf else 0, _f(s.floor), _p(P), len(P), _f(s.vmax))
    def run(s, T, each, name, pre=0.):
        L, S, K, N = [], [], [], []
        for f in range(-round(pre * F), round(T * F) + 2):
            s.t = f / F; each(s, s.t); s.step()
            if f >= 0: L.append(s.g[:, [0, 1, 4]].copy()); K.append(np.c_[s.skin[:, :2]].copy()); S.append(s.stv[:, 0].astype(np.uint8).copy()); N.append(s.neck.copy())
        ok = np.isfinite(L[-1]).all(); np.savez(f'{LF}/sims/{name}.npz', L=A(L, np.float32), K=A(K, np.float32), S=A(S), N=A(N), r=s.r0, gl=s.gl); print(name, len(L), 'frames', 'in him', int((s.stv == 1).sum()), 'out', int((s.stv == 2).sum()), 'ok' if ok else 'BROKEN')
def _rest(L, S, n=5, near=5.):
    """what lies, lies still: every letter is averaged with its own next frames, but only with those where it is in nearly the same place"""
    o, w = L.astype(np.float32).copy(), np.ones(L.shape[:2] + (1,), np.float32); N = len(L)
    for d in [d for d in range(-n, n + 1) if d]:
        j = np.clip(np.arange(N) + d, 0, N - 1); D = L[j] - L; k = np.exp(-((D[..., :2] ** 2).sum(2) / near ** 2 + (D[..., 2] / .5) ** 2))[..., None] * (S[j] == S)[..., None]; o += D * k + L * k; w += k
    return o / w
_TK = {}
class Take:
    def __init__(s, n): d = np.load(f'{LF}/sims/{n}.npz'); s.L, s.K, s.S, s.N, s.r, s.gl = (d[k] for k in ('L', 'K', 'S', 'N', 'r', 'gl')); s.K = _calm(s.K); s.L = _rest(s.L, s.S)
    def at(s, t, st=1):
        """letters (x y angle r glyph alpha) in state st, the skin, the collar"""
        f = min(len(s.L) - 1.001, max(0., t * F)); a = int(f); u = f - a; q = (s.S[a] == st); o = np.zeros((int(q.sum()), 6), np.float32); same = (s.S[a + 1][q] == st)[:, None]; o[:, :3] = s.L[a][q] * (1 - u * same) + s.L[a + 1][q] * u * same; o[:, 3] = s.r[q] * 1.62; o[:, 4] = s.gl[q]; o[:, 5] = 1; return o, s.K[a] * (1 - u) + s.K[a + 1] * u, s.N[a] * (1 - u) + s.N[a + 1] * u
def _calm(K):
    """a line that breathes, not one that trembles: averaged over five frames and along the skin (the collar stays)"""
    k = A([1, 2, 3, 2, 1], np.float32) / 9; P = np.concatenate([K[:1]] * 2 + [K] + [K[-1:]] * 2); Q = sum(P[i:len(P) - 4 + i] * k[i] for i in range(5)); m = Q.shape[1]; S = sum(np.roll(Q, d, 1) * w for d, w in ((-2, .1), (-1, .25), (0, .3), (1, .25), (2, .1))); e = np.clip((np.minimum(np.arange(m), m - np.arange(m)) - 2) / 3, 0, 1)[None, :, None]; return Q + (S - Q) * e
def take(n):
    if n not in _TK: _TK[n] = Take(n)
    return _TK[n]
# ---------------------------------------------------------------- draw, in pixels of his picture
def smooth(q, k=3, closed=True):
    q = np.asarray(q, float); n = len(q)
    if closed: q = np.concatenate([q[-3:], q, q[:4]])
    o = [];
    for i in range(1 if not closed else 3, len(q) - 2 if not closed else n + 3):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        for u in np.linspace(0, 1, k, endpoint=False): o.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    return A(o + ([o[0]] if closed else [q[-2]]))
def tube(p, w0, w1=None):
    """a soft tube along points p -> closed outline"""
    p = np.asarray(p, float); w = np.linspace(w0, w0 if w1 is None else w1, len(p))[:, None]; d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; n = np.c_[-d[:, 1], d[:, 0]]; return np.r_[p + n * w, (p - n * w)[::-1]]
def bezier(a, b, c, n=16): u = np.linspace(0, 1, n)[:, None]; return (1 - u) ** 2 * A(a, float) + 2 * u * (1 - u) * A(b, float) + u * u * A(c, float)
def arc(x, y, rx, ry, a0, a1, n=22): a = np.radians(np.linspace(a0, a1, n)); return np.c_[x + rx * np.cos(a), y + ry * np.sin(a)]
class Set:
    """canvas in his picture's pixels. Marker lines are given in final widths (canvas pixels), so they never get thin or fat with the camera"""
    def __init__(s, c, V): s.c = c; v = V.view(c.T); s.s, s.o = v[0, 0], v[:2, 2]; s.small = c.K < .2 and not c.im.any()
    def q(s, p): return np.asarray(p, float).reshape(-1, 2) * s.s + s.o
    def col(s, c): return (248, 250, 250) if s.small and sum(c) < 200 else M.CARD if s.small and sum(c) > 600 else c
    def pen(s, p, w=13, col=INK, u=1., seed=3, u0=0.): s.c.pen(s.q(p), s.col(col), w, u, seed, u0)
    def fill(s, p, col=PAPER, a=1.): s.small and a < 1 or s.c.fill(s.q(p), s.col(col), a)
    def shape(s, p, col=PAPER, w=13, seed=3, a=1., ink=INK): p = np.asarray(p, float); s.fill(p, col, a); w and s.pen(np.r_[p, p[:max(2, len(p) // 8)]], w, ink, seed=seed)
    def letters(s, L, col=INK, a=1.):
        """L: x y angle r glyph alpha"""
        if not len(L): return
        L = np.ascontiguousarray(L, np.float32).copy(); k = s.c.K; L[:, 0] = (L[:, 0] * s.s + s.o[0]) * k; L[:, 1] = (L[:, 1] * s.s + s.o[1]) * k; L[:, 3] *= s.s * k; at_ = atlas(); co = A(s.col(col), np.float32)
        def f(im): h, w = im.shape[:2]; b = np.ascontiguousarray(im); _L.ink(_p(b, ctypes.c_ubyte), h, w, _p(L), len(L), _p(at_, ctypes.c_ubyte), CELL, _f(SP), _p(co), _f(a)); b is im or im.__setitem__(slice(None), b)
        s.c._do(f)
    def tt(s, t):
        """letters are thin: with the whole shutter open their blur falls apart into stripes, so for them it is open a third as long"""
        d = s.c.T - round(s.c.T * F) / F; return t - d * .64
    def belly(s, k, t, w=15, st=1, glass=.30, buttons=True):
        L, S, N = k.at(s.tt(t), st); q = smooth(S, 3); s.fill(q, PAPER, glass); s.letters(L); s.pen(np.r_[q, q[:3]], w); c = q.mean(0); r = np.ptp(q[:, 0]) / 2
        # glass: two short lights that follow the shape
        i = np.argmin(q[:, 0]); n = len(q); ix = lambda a, b: (q[np.arange(i + a, i + b) % n] - c) * .90 + c
        s.pen(ix(int(n * .035), int(n * .15)), w * .62, INK); s.pen(ix(int(n * .172), int(n * .19)), w * .62, INK); return q, N

# ---------------------------------------------------------------- the eater. One head, 2 units high, that chews, swells, turns to stone
def head(s, pos, S, turn=0., tilt=0., jaw=0., side=0., cheek=(0, 0), swell=0., stone=0., lid=.12, gaze=(0, 0), brow=(0, 0), smile=.3, lip=1., w=15, hold=None, seed=0, sink=0., teeth=True):
    """pos = middle of his head, S = half its height. turn -1..1, tilt radians, jaw 0..1 open, side = the jaw slides (a cow), cheek = left and right full, swell = the brain grows, stone 0..1 = a square block, lid 0 open..1 shut, brow (height, slope), smile -1..1
    hold = something drawn between his teeth, called when the mouth is there and the face is not finished. Returns places: mouth, collar, hands may want"""
    c_, s_ = math.cos(tilt), math.sin(tilt); R = A([[c_, -s_], [s_, c_]]); P = lambda p: A(pos, float) + (np.asarray(p, float).reshape(-1, 2) @ R.T) * S; k = stone; n = 2 + 7 * k ** 1.5; a = np.linspace(0, 2 * pi, 96, endpoint=False); cs, sn = np.cos(a), np.sin(a); f = lambda v: np.sign(v) * np.abs(v) ** (2 / n); X, Y = f(cs), f(sn)
    jw = .70 + .15 * (lambda z: z * z * (3 - 2 * z))(np.clip((Y + .7) / 1.3, 0, 1)); jw = jw * (1 - k) + .82 * k; X = X * jw; up = np.clip(-Y, 0, 1) ** .6 * swell; X *= 1 + .74 * up; Y = Y * (1 + .84 * up); dn = np.clip((Y - .05) / .9, 0, 1) * (1 - k); Y = Y + dn * jaw * .42; X = X + dn * side * .30; g = 1 / (1 + ((sn - .40) / .46) ** 4); X = X + g * (np.maximum(cs, 0) ** .7 * cheek[1] - np.maximum(-cs, 0) ** .7 * cheek[0]) * .40; O = np.c_[X, Y]; tx = turn * .26
    for sd in (-1, 1):                                                    # ears
        if k < .6: e = arc(sd * (.72 + .10 * swell) + tx * -.25, -.10, .13, .19, 0, 360, 20); s.shape(P(e), PAPER, w * .9, seed=seed + 1)
    if k > .02:                                                           # the block has a side and a top
        d = A((.20, -.16)) * k; q = A([(.80, -.98), (.80, .98), (-.80, -.98)]); s.shape(P([q[0], q[0] + d, q[1] + d, q[1]]), (178, 174, 172), w * .9); s.shape(P([q[2], q[2] + d, q[0] + d, q[0]]), (232, 230, 228), w * .9)
    s.shape(P(O), tuple(int(p + (v - p) * k) for p, v in zip(PAPER, (214, 211, 208))), w, seed=seed + 2)
    top = float(Y.min())
    for i, x0 in enumerate((-.34, -.08, .20)):                            # three hairs, combed with care
        if k < .5: s.pen(P(bezier((x0 * (1 + .4 * swell), top + .05 + .10 * abs(x0)), (x0 + .02, top - .30 + .06 * i), (x0 + .42, top - .06 - .05 * i))), w * .75, seed=seed + 4 + i)
        else: s.pen(P(bezier((x0, -.99), (x0 + .03, -1.12), (x0 + .16, -1.13))), w * .75, seed=seed + 4)
    if k > .3:
        for i, z in enumerate((((-.80, -.52), (-.62, -.44), (-.60, -.30), (-.50, -.24)), ((.80, .50), (.62, .44), (.60, .60), (.46, .70)), ((-.30, .99), (-.26, .86), (-.36, .78)))): s.pen(P(z), w * .55, u=ease((k - .4) / .5), seed=i)
    my = .47 + .14 * jaw * (1 - k) - .05 * swell; mx = tx + side * .30; mw = (.36 - .06 * abs(turn)) * lip                                                                                  # mouth
    if k > .9 and jaw <= .04:                                             # stone chews too: the lower slab grinds sideways, the crack is his mouth
        x0, d, g_ = side * .32, A((.20, -.16)), (214, 211, 208); f0 = A([(-.84, .40), (-.3, .36), (.2, .42), (.84, .38), (.84, 1.02), (-.84, 1.02)]) + (x0, 0)
        s.shape(P([f0[3], f0[3] + d, f0[4] + d, f0[4]]), (178, 174, 172), w * .9); x0 > .02 and s.fill(P([f0[2] + (.3, 0), f0[3], f0[3] + d, (.84 + d[0], .38 + d[1])]), (150, 146, 144)); s.shape(P(f0), g_, w, seed=seed + 8); s.pen(P(f0[:4]), w * 1.15, seed=seed + 8); s.pen(P(A([(-.40, 1.0), (-.34, .84), (-.46, .74)]) + (x0, 0)), w * .55)
    elif jaw > .04:
        h = .05 + .40 * jaw * (1 - .6 * k); u = np.linspace(0, 2 * pi, 40, endpoint=False); q = np.c_[mx + mw * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .8, my + h * np.sin(u) * (1 if k < .5 else 1)]; s.shape(P(q), INK, w * .8, seed=seed + 8)
        if hold: hold(P)
        if teeth and jaw > .15: t = np.linspace(-.80, .80, 14); yt = my - h * np.sqrt(np.maximum(0, 1 - (np.abs(t)) ** 2.4)); b = np.c_[mx + mw * t, yt + .015]; e = np.c_[mx + mw * t, np.minimum(yt + .02 + .11 * np.sqrt(1 - .6 * np.abs(t)), my + h * .5)]; s.fill(P(np.r_[b, e[::-1]]), PAPER); [s.pen(P([(mx + mw * z, my - h * .95), (mx + mw * z, my - h * .95 + .11)]), w * .4) for z in (-.27, .27, 0)]
    else: s.pen(P(bezier((mx - mw, my - .16 * smile), (mx + side * .1, my + .34 * smile), (mx + mw, my - .16 * smile))), w, seed=seed + 8)
    for sd, q in ((-1, cheek[0]), (1, cheek[1])):
        if q > .25: s.pen(P(arc(sd * (.62 + .22 * q) + side * .15, .40, .20, .26, 180 - 60 if sd > 0 else -60, 180 + 60 if sd > 0 else 60)), w * .6, u=min(1, q * 1.5), seed=seed + 9)
    s.pen(P(A([(-.02, .02), (.09, .10), (.10, .20), (0, .25), (-.10, .20)]) + (tx * 1.35, -.04)), w * .8, seed=seed + 10)                                                        # nose
    ey = -.20 - .10 * swell; r = .255
    for i, sd in enumerate((-1, 1)):                                      # round glasses, eyes with lids
        ex = sd * .31 * (1 + .12 * swell) + tx; g = arc(ex, ey, r, r, 0, 360, 34)[:-1]; s.fill(P(g), (255, 255, 255)); l = lid[i] if np.ndim(lid) else lid; px, py = ex + gaze[0] * .11, ey + gaze[1] * .11 + .02; s.fill(P(arc(px, py, .085, .095, 0, 360, 18)), INK)
        if l > .02: yl = ey - r + 2 * r * min(1, l); u = np.degrees(np.arcsin(np.clip((yl - ey) / r, -1, 1))); s.fill(P(arc(ex, ey, r * .97, r * .97, 180 - u, 360 + u, 26)), (222, 220, 218)); s.pen(P([(ex - r * math.cos(math.radians(u)), yl), (ex, yl + .03), (ex + r * math.cos(math.radians(u)), yl)]), w * .8, seed=seed + 11)
        s.pen(P(np.r_[g, g[:1]]), w * .9, seed=seed + 12 + i); b = brow[0]; z = brow[1] * sd; s.pen(P([(ex - .20, ey - .40 - b * .16 + z * .10), (ex, ey - .45 - b * .16), (ex + .20, ey - .40 - b * .16 - z * .10)]), w * 1.25, seed=seed + 14)
    s.pen(P(bezier((-.31 + r + tx, ey), (tx, ey - .07), (.31 - r + tx, ey))), w * .9)
    return dict(mouth=P((mx, my))[0], chin=P((side * .2, 1 + .42 * jaw))[0], P=P)
def tie(s, p, S, w=13):
    """a bow tie, the one solid thing on him"""
    p = A(p, float); s.shape(p + A([(0, 0), (-.42, -.20), (-.42, .20), (0, 0), (.42, -.20), (.42, .20)]) * S, INK, w); s.shape(p + arc(0, 0, .10, .12, 0, 360, 12) * S, INK, w, ink=(200, 198, 196))
def hand(s, p, S, ang=0., flip=1, point=0., grip=0., w=13):
    """a cartoon hand: palm, thumb, three fingers. ang = direction of the fingers"""
    c, q = math.cos(ang), math.sin(ang); R = A([[c, -q], [q, c]]); T = lambda v: A(p, float) + (np.asarray(v, float) * (1, flip)) @ R.T * S; L = .62 * (1 - .55 * grip)
    s.shape(T(tube(bezier((.0, -.30), (.25, -.62), (.44, -.60), 6), .115, .10)), PAPER, w)
    for i, y in enumerate((-.24, .02, .27)): l = L * (1 + .35 * point if i == 0 else 1 - .62 * point); f = tube([(.2, y), (.35 + l * .5, y * 1.12), (.35 + l, y * 1.1)], .135, .115); s.shape(T(smooth(f, 2)), PAPER, w)
    s.shape(T(arc(.05, 0, .42, .42, 60, 300, 20)), PAPER, w); s.fill(T(arc(.12, 0, .33, .36, 0, 360, 20)), PAPER)
def arm(s, a, b, S, bend=.5, flip=1, w=15, thick=.17, **k):
    """a rubber hose from shoulder a to hand b"""
    a, b = A(a, float), A(b, float); d = b - a; n = A([-d[1], d[0]]) * bend * flip; p = bezier(a, (a + b) / 2 + n, b, 20); t = p[-1] - p[-4]; o = tube(p, thick * S, thick * .85 * S); u = p[0] - p[2]; u = math.degrees(math.atan2(u[1], u[0])); o = np.r_[o, arc(*p[0], thick * S, thick * S, u + 90, u - 90, 10)[1:-1]]
    s.shape(o, PAPER, w); an = k.pop('ang', None); hand(s, b, S * .54, math.atan2(t[1], t[0]) if an is None else an, w=w * .85, **k)
def shoe(s, p, S, flip=1, w=13): s.shape(A(p, float) + smooth(A([(-.30, -.16), (.05, -.20), (.42, -.02), (.46, .16), (-.30, .16)]) * (flip, 1), 4) * S, INK, w)
# ---------------------------------------------------------------- the other one: small, solid, says nothing
def doer(s, p, S, l=None, r=None, walk=None, look=(0, 0), face=0., nod=0., smile=.5, blink=0., w=9):
    """p = where he stands, S = his height, l and r = his hands (places), walk = steps gone (one step = 1), face -1..1 where he looks"""
    x, y = p; P = lambda u, v: A((x + u * S, y - v * S)); up = 0. if walk is None else .012 * abs(math.sin(walk * pi))
    for i, sd in enumerate((-1, 1)):
        a = 0. if walk is None else math.sin(walk * pi + i * pi); lift = 0. if walk is None else max(0., math.cos(walk * pi + i * pi)) * .07
        s.shape(tube(bezier(P(sd * .055, .34 + up), P(sd * .06 + a * .05, .18 + lift), P(sd * .075 + a * .11, .03 + lift), 8), .05 * S), INK, 3, ink=INK); s.shape(P(sd * .075 + a * .11 + face * .03, .025 + lift) + arc(0, 0, .075, .035, 0, 360, 14) * S, INK, 3)
    b = smooth([P(-.13, .33 + up), P(-.135, .52 + up), P(-.10, .655 + up), P(0, .68 + up), P(.10, .655 + up), P(.135, .52 + up), P(.13, .33 + up)], 3); s.shape(b, INK, 4)
    for sd, h in ((-1, l), (1, r)):
        a = P(sd * .105, .62 + up); h = P(sd * .19, .36 + up) if h is None else A(h, float); d = h - a; L = math.hypot(*d) + 1e-6; b_ = max(.02, .42 - L / S) * .9; n = A((-d[1], d[0])) / L * -sd; q = bezier(a, (a + h) / 2 + n * b_ * S, h, 12); s.pen(q, .10 * S * s.s, (226, 226, 226) if 0 else INK, seed=2); s.shape(h + arc(0, 0, .042, .042, 0, 360, 14) * S, PAPER, w * .8)
    c = P(face * .02, .82 + up - nod * .02); s.shape(c + arc(0, 0, .125, .135, 0, 360, 30) * S, PAPER, w); s.fill(c + A(list(arc(0, 0, .13, .14, 178, 362, 20)) + [(.09, -.045), (0, -.075), (-.09, -.045)]) * S, INK)
    for sd in (-1, 1): e = c + A((sd * .045 + face * .05 + look[0] * .012, .015 + look[1] * .015)) * S; s.fill(e + arc(0, 0, .015, .021 * (1 - .85 * blink), 0, 360, 12) * S, INK)
    s.pen(c + bezier((-.035 + face * .05, .065), (face * .05, .065 + .035 * smile), (.035 + face * .05, .065), 8) * S, w * .7)
def key(s, p, S, ang=0., w=11, col=GREEN):
    """p = the hole in its ring, S = its length, ang 0 = hanging down"""
    c, q = math.cos(ang), math.sin(ang); T = lambda v: A(p, float) + np.asarray(v, float).reshape(-1, 2) @ A([[c, q], [-q, c]]) * S
    b = A([(-.06, .30), (.06, .30), (.06, .66), (.24, .66), (.24, .76), (.06, .76), (.06, .84), (.24, .84), (.24, .96), (-.06, .96)]); s.shape(T(b), col, w); s.shape(T(arc(0, .12, .20, .20, 0, 360, 28)), col, w); s.shape(T(arc(0, .10, .085, .085, 0, 360, 18)), PAPER, w * .8)
# ---------------------------------------------------------------- books
def bitten(w, h, n, corner=1):
    """outline of a cover w x h (origin = middle) with n bites out of its upper corner: every bite is a row of teeth marks"""
    q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    if n <= 0: return A(q, float), np.zeros((0, 2))
    r = min(w, h) * (.16 + .15 * n); c = A((corner * w / 2, -h / 2)); a = np.linspace(0, pi / 2, 5 + int(n * 1.5)); e = []
    for u, v in zip(a, a[1:]):
        p, t = (c + r * A((-corner * math.cos(x), math.sin(x))) for x in (u, v)); m = (p + t) / 2 + (c - (p + t) / 2) / r * -.0; d = (t - p); nrm = A((-d[1], d[0])) * -corner; e += [p + d * z + nrm * -.42 * math.sin(pi * z) for z in np.linspace(0, 1, 7)[:-1]]
    e = A(e + [c + (0, r)]); return (np.r_[A([(-w / 2, -h / 2)]), e[:], A([(w / 2, h / 2), (-w / 2, h / 2)])] if corner > 0 else np.r_[A([(w / 2, -h / 2)]), e, A([(-w / 2, h / 2), (w / 2, h / 2)])]), e
def book(s, p, w, h, ang=0., bites=0, corner=1, lw=15, col=INK, thick=.09, seed=5):
    """a closed book from the front, black cover, white pages, a title that is only two bars"""
    c, q = math.cos(ang), math.sin(ang); R = A([[c, -q], [q, c]]); T = lambda v: A(p, float) + np.asarray(v, float).reshape(-1, 2) @ R.T; o, e = bitten(w, h, bites, corner); d = A((w * thick * -corner, h * thick * .55))
    s.shape(T(o + d), col, lw, seed); o1, e1 = bitten(w * .985, h * .985, bites * 1.03, corner); s.shape(T(o1 + d * .55), PAPER, lw * .8, seed); s.pen(T(o1[-3:] + d * .3), lw * .4); s.shape(T(o), col, lw, seed)
    li = (225, 224, 222); x0 = -corner * w * .36; s.pen(T([(x0, -h / 2 + h * .02), (x0, h / 2 - h * .02)]), lw * .6, li); s.pen(T([(-w * .22, h * .10), (w * .30, h * .10)] if corner > 0 else [(-w * .30, h * .10), (w * .22, h * .10)]), lw * 1.5, li); s.pen(T([(-w * .10, h * .22), (w * .18, h * .22)]), lw * 1.0, li)
    if len(e): s.pen(T(e), lw * 2.2, INK); s.pen(T(e), lw * 1.35, PAPER)
    return T
class Pile:
    """a mountain of exactly sum(n) books, lying flat on top of each other"""
    def __init__(s, x0, dx, n, base, th=26., wide=150., seed=4):
        g = np.random.default_rng(seed); s.b = []
        for i, k in enumerate(n):
            t = g.uniform(.72, 1.28, k); t *= th / t.mean(); y = base; drift = 0.
            for j in range(k): drift = drift * .8 + g.uniform(-9, 9); s.b.append((x0 + dx * i + drift, y - t[j], wide * g.uniform(.80, 1.08), t[j], int(g.choice([0, 0, 0, 1, 1, 2])), g.uniform(-.012, .012), i, j)); y -= t[j]
        s.n = len(s.b); s.top = [min(b[1] for b in s.b if b[6] == i) for i in range(len(n))]
    def draw(s, S, left=None, w=5., off=(0, 0)):
        """left = how many books are still there in every stack"""
        for x, y, W_, t, kind, a, i, j in s.b:
            if left is not None and j >= left[i]: continue
            x, y = x + off[0], y + off[1]; d = A((W_ / 2, a * W_ / 2)); q = A([(x - d[0], y - d[1]), (x + d[0], y + d[1]), (x + d[0], y + d[1] + t), (x - d[0], y - d[1] + t)]); S.fill(q, INK); m = 2.6 / S.s; r = A([(m, m), (-m, m), (-m, -m), (m, -m)]); S.fill(q + r, (INK, PAPER, (196, 192, 190))[(1, 0, 2)[kind]])
            z = x - W_ * .30; S.fill(A([(z, y + m), (z + W_ * .07, y + m), (z + W_ * .07, y + t - m), (z, y + t - m)]), PAPER if kind == 1 else INK)
