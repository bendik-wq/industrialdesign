"""I quit over a uniform. His new manager picked on him for the uniform, so the uniform is the manager: a shirt and tie with nobody in it, leaning over the real red pipe of the garage.
It points, picks and folds its arms; it is asked one question, opens its collar, has no answer, and what is left is a shirt on a hanger. He takes it off the hook with his real fingers, a small drawn him jumps from his real hand, and the same shirt opens above him.
Cloth: ../lab/cloth_ink.py, baked by ../longform/sims/cloth_ink_uniform.py (python3 cloth_ink_uniform.py [name])."""
import os, sys, math
import numpy as np, cv2
import vert as V, motion as M, world, flow
from motion import *
from vert import at, end, cam
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float)
W = world.get()
# ---------------------------------------------------------------- the cut: his silence is part of the joke
STARE = 32                                                                  # so many frames his real look at the empty shirt is held (source frame 1334: mouth closed, eyes on it)
def recut():
    """three quiet frames more after 'answer', then his stare is held, and the studio starts eight quiet frames early. Every picture is a real frame of him"""
    R = V.R; F_ = F; seg = R['seg']; k = next(j for j, (n0, fa, fb, i) in enumerate(seg) if fa <= 1320 < fb); S, new = [], 0
    for j, (n0, fa, fb, i) in enumerate(seg):
        if j == k: S += [(fa, 1335, i, None)] + [(1334, 1335, i, 'hold')] * STARE
        elif j == k + 1: S.append((fa - 8, fb, i, None))
        else: S.append((fa, fb, i, None))
    words = []; fr, cl, sg, hx, md = [], [], [], [], []; h = R['_h']; old = {i: (n0, fa) for n0, fa, fb, i in seg}; oseg = list(seg)
    for fa, fb, i, tag in S:
        n = len(fr); sg.append((n, fa, fb, i)); fr += range(fa, fb); cl += [len(sg) - 1] * (fb - fa); q = h[fa:fb, 0]
        if tag: hx += [hx[-1]]; md += [md[-1]]
        else: kn = np.hanning(49); hx += list(np.convolve(np.pad(q, 24, 'edge'), kn / kn.sum(), 'valid')); md += [np.median(q)] * (fb - fa)
        if not tag:
            for n0, a, b, i0 in oseg:
                if a < fb and b > fa and i0 == i: words += [(x[0] - n0 / F_ + (n + a - fa) / F_, x[1] - n0 / F_ + (n + a - fa) / F_, x[2]) for x in R['words'] if n0 / F_ - .02 <= x[0] < (n0 + b - a) / F_ - .02]
    fr = np.array(fr); R.update(fr=fr, cl=np.array(cl), seg=sg, words=words, n=len(fr), len=len(fr) / F_, hx=np.array(hx), md=np.array(md), top=h[fr, 1])
recut(); T_ = lambda f: next((n0 + f - fa) / F for n0, fa, fb, _ in V.R['seg'] if fa <= f < fb)      # source frame -> reel second
HOLD = (T_(1334) + 1 / F, T_(1334) + (STARE + 1) / F)                        # while he stares
_snd = V.sound
def sound(a=0, b=None):
    """under the held stare: the quiet of the same garage, not a stutter"""
    q, sr = _snd(0, V.R['n']); q = q.copy(); i, j = (round(t * sr) for t in HOLD); quiet = q[round((HOLD[0] - .10) * sr):round((HOLD[0] - .015) * sr)].astype(np.float32); g = np.random.default_rng(3); k = len(quiet); w = np.hanning(k)[:, None]; z = np.zeros((j - i + 2 * k, q.shape[1]), np.float32); e = np.zeros((len(z), 1), np.float32)
    for p in range(0, len(z) - k, k // 3): r = np.roll(quiet, int(g.integers(k)), 0) * (1 if g.random() < .5 else -1); z[p:p + k] += r * w; e[p:p + k] += w ** 2
    z = (z / np.sqrt(np.maximum(e, .05)))[k // 2:k // 2 + j - i]; f = int(.012 * sr); m = np.ones((j - i, 1), np.float32); m[:f, 0] = np.linspace(0, 1, f); m[-f:, 0] = np.linspace(1, 0, f); q[i:j] = (z * m + q[i:j] * (1 - m) * 0 + .5).clip(-32768, 32767).astype(np.int16); b = V.R['n'] if b is None else b; return q[round(a * 1001 / 24000 * sr):round(b * 1001 / 24000 * sr)], sr
V.sound = sound
# ---------------------------------------------------------------- the source is a finished edit: two titles are burned into it. That patch of floor is filled from its own surroundings
TITLES = [(1472, 1511, (120, 1100)), (1540, 1650, (120, 1425))]
def patch(im, f):
    for a, b, (x0, x1) in TITLES:
        if a <= f < b:
            q = im.shape[1] / 3840; X0, X1, Y0, Y1 = (int(v * q) for v in (x0, x1, 1600, 2000)); p = int(110 * q); ax, bx, ay, by = max(0, X0 - p), min(im.shape[1], X1 + p), Y0 - p, min(im.shape[0], Y1 + p); r = im[ay:by, ax:bx]; s = max(1, int(24 * q)); z = cv2.resize(r, (max(8, r.shape[1] // s), max(8, r.shape[0] // s)), interpolation=cv2.INTER_AREA); m = np.zeros(z.shape[:2], np.uint8); m[(Y0 - ay) // s:-(-(Y1 - ay) // s) + 1, (X0 - ax) // s:-(-(X1 - ax) // s) + 1] = 255; z = cv2.GaussianBlur(cv2.inpaint(z, m, 4, cv2.INPAINT_TELEA), (0, 0), 1.1); z = cv2.resize(z, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32); k = np.zeros(r.shape[:2], np.float32); k[Y0 - ay:Y1 - ay, X0 - ax:X1 - ax] = 1; k = cv2.GaussianBlur(k, (0, 0), 14 * q)[..., None]; k = np.clip(k * 1.6, 0, 1); im = im.copy(); im[ay:by, ax:bx] = (r * (1 - k) + (z + np.random.default_rng(f).normal(0, 2.2, (*z.shape[:2], 1))) * k).clip(0, 255).astype(np.uint8)
    return im
_frame = V.frame
def frame(im, m, T, K): return _frame(patch(im, V.srcf(T)), m, T, K)
V.frame = frame
# ---------------------------------------------------------------- times, all from his words
CUT = lambda phrase, after=0.: max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= at(phrase, 0, after) + .1)
tB = CUT('My response'); tC = CUT("And he couldn't"); tS = HOLD[1]            # second garage clip, the question, the studio
# ---------------------------------------------------------------- his place in the frame. While he walks he drifts across the picture; the frame drifts with him, so the left half stays free for the boss
tFace = at("I'm your") - .07, at('Why do') - .28                             # his face alone, no ink
cam(-9, .9, .41, d=0); cam(.85, .9, .74, 1.35); cam(3.1, .9, .66, 1.4)
cam(tB, .9, .69, d=0); cam(tFace[0], 1.9, .5, d=0); cam(tFace[1], .9, .745, d=0); cam(HOLD[0] - .15, .97, .735, d=1.2)
tKite, tLeap, tBack, tTeam = CUT('I was destined to go'), CUT('And I took the leap'), CUT("didn't look back"), CUT('when I quit')
cam(tS, 1.78, .5, d=0); cam(tKite, .92, .665, d=0); cam(tLeap, 1.5, .5, d=0); cam(tLeap + 1.15, .95, .62, d=1.05)
# ---------------------------------------------------------------- light: dusk while the ink is there, daylight for his face. It switches on the frame of a cut
LIGHT = [(-9., .5, 0), (tFace[0], 0., 0), (tFace[1], .5, 0), (HOLD[0] - .1, .74, .5), (tS, 0., 0), (tKite, .42, 0), (tLeap, 0., 0), (tLeap + 1.3, .5, .9)]
def lit(T):
    v = 0.
    for t, x, d in LIGHT:
        if T >= t: v = v + (x - v) * (ease((T - t) / d) if d else 1.)
    return v
M.lit = lit
# ---------------------------------------------------------------- the real red pipe: one straight line in the solved garage, fitted to its red pixels in 71 frames (middle error 0.57 px of 960)
PA, PB, PR = A(-8., 14.261, 4.276), A(14., 11.424, 4.826), .19
pipe = lambda x: PA + (PB - PA) * (x - PA[0]) / (PB[0] - PA[0])
def pipe_at(T, cx):
    """place along the pipe that stands at canvas x = cx"""
    xs = np.linspace(-34, 26, 241); q, y = W.canvas(T, np.array([pipe(x) for x in xs])); k = y > 1; return float(np.interp(cx, q[k, 0], xs[k]))
def red(im):
    """the red of the pipe, soft at its edges (im at any size)"""
    x = im.astype(np.float32); d = x[..., 2] - np.maximum(x[..., 0], x[..., 1]); return np.clip((d - 13) / 16, 0, 1) * np.clip((x[..., 2] - 42) / 20, 0, 1)
def pipe_mask(T):
    """where the real pipe stands in front of the ink: its red pixels, inside a narrow band round the fitted line"""
    def f(im):
        src = M.office().im; h, w = src.shape[:2]; q, y = W.src(T, np.array([pipe(x) for x in np.linspace(-34, 26, 61)])); k = y > 1.; q, y = q[k] * w / 3840, y[k]; r = 4 * W.K[2][0] * PR * 1.5 / y * w / 3840; n = 960; s = max(1, w // n); band = np.zeros((h // s, w // s), np.uint8); a, b = q - np.c_[0 * r, r + 2], q + np.c_[0 * r, r + 2]; cv2.fillPoly(band, [np.int32(np.round(np.r_[a, b[::-1]] / s * 16))], 255, cv2.LINE_AA, 4)
        small = src if s == 1 else cv2.resize(src, (w // s, h // s), interpolation=cv2.INTER_AREA); m = red(small) * band.astype(np.float32) / 255; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); m = cv2.GaussianBlur(m, (0, 0), .8); v = M.VIEW(T); K = im.shape[1] / M.W; g = 3840 / m.shape[1]; A_ = np.diag([K, K, 1.]) @ v @ np.diag([g, g, 1.]); return cv2.warpAffine(m, np.float32(A_[:2]), (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)
    return f
# ---------------------------------------------------------------- the boss: where it stands
def _smooth(fn, t0, t1, sig, dt=.05): t = np.arange(t0 - 3 * sig, t1 + 3 * sig, dt); v = np.array([fn(min(t1, max(t0, x))) for x in t]); k = np.exp(-.5 * (np.arange(-60, 61) * dt / sig) ** 2); k /= k.sum(); v = np.convolve(np.pad(v, 60, 'edge'), k, 'valid'); return lambda T: float(np.interp(T, t, v))
SA, SB = 3.15, 4.05                                                         # its size (world units per pattern unit), in the first and the second clip
BX = 735.                                                                   # where it stands in the picture
_bx = {}
def boss_x(T):
    """it follows him along the pipe, a little late"""
    k = int(T >= tB)
    if k not in _bx: _bx[k] = _smooth(lambda t: pipe_at(t, BX), *((0., tB - .05) if k == 0 else (tB, tS - .05)), .55)
    return _bx[k](T)
_by = {}
def lens_yaw(T):
    """which way the lens looks, smoothed: the boss stands square to it"""
    k = int(T >= tB)
    if k not in _by: _by[k] = _smooth(lambda t: (lambda f: math.atan2(-f[0], f[1]))(W.cam(M.SRCF(t))[0].T @ A(0, 1., 0)), *((0., tB - .05) if k == 0 else (tB, tS - .05)), .5)
    return _by[k](T)
def there(T, px, dist):
    """the world point that is seen at canvas pixel px, dist units from the lens"""
    v = M.VIEW(T); e, d = W.ray(T, ((px[0] - v[0, 2]) / v[0, 0], (px[1] - v[1, 2]) / v[1, 1])); return e + d / np.linalg.norm(d) * dist
_hr = {}
def hair(T):
    """the top of his real hair, steadied: (x, y) on the canvas"""
    if 'y' not in _hr:
        n = int(tS * F) + 1; h = V.R['_h'][V.R['fr'][:n]]; k = np.hanning(9); k /= k.sum(); f = lambda v: np.convolve(np.pad(v, 4, 'edge'), k, 'valid'); _hr['x'], _hr['y'] = f(h[:, 0]), f(h[:, 1])
    i = V._i(T); i = min(i, len(_hr['x']) - 1); v = M.VIEW(T); return v[0, 0] * _hr['x'][i] + v[0, 2], v[1, 1] * _hr['y'][i] + v[1, 2]
# ---------------------------------------------------------------- the target it holds up: every time he hits it, it goes higher
HIT = (at('hit all') + .06, at('all my') + .06, at('targets.') + .08); tBoard = at('And I hit') - .12
def board(T):
    """middle of the target, in pattern units from the neck of the boss"""
    z = [.02, .60, 1.06]; x = [-.12, .03, -.02]; u = [ease((T - (HIT[0] + .13)) / .24), ease((T - (HIT[1] + .05)) / .16)]; up = ease((T - tBoard) / .34); q = A(x[0] + (x[1] - x[0]) * u[0] + (x[2] - x[1]) * u[1], -.62, (z[0] + (z[1] - z[0]) * u[0] + (z[2] - z[1]) * u[1]) * up - 1.9 * (1 - up)); return q + A(-.10, 0, .13) * sum(math.exp(-13 * (T - h)) * math.sin(26 * (T - h)) * 1.6 for h in HIT if 0 < T - h < .7)
# ---------------------------------------------------------------- the shots
import cloth_ink as C, type_ink as ti
ti.KEEP += ['It was like a month in', 'I quit my job after', "and he'd start", 'or my lack thereof']
V.CAPY.append((0, tFace[0], 590)); V.CAPY.append((tFace[1], tS, 590))
def cut(a, b):
    """a shot that begins and ends on a cut: full from its first frame, gone on its last"""
    def d(f):
        def g(c, t):
            if a <= c.T < b or (a <= 0 and c.T < b): f(c, c.T)
        g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .5, t1=b, fn=g, blur=False, dim=.5, name=f.__name__, mod=f.__module__)); return f
    return d
def boss_ink(c, name, **k): q = C.take(name); q.rod = PR; return q.draw(c, w=16, real=pipe_mask(c.T), **k)
@cut(0, tB)
def boss(c, T):
    with W.on(c): boss_ink(c, 'ci_boss_a', over=('r',) if T < 1.2 or at("he'd") - .1 < T < at('for', after=7.) + .1 else ())      # the cuff comes down in front of his hair
def crown(c, k, col=GRN, w=16):
    """it floats where a head would be"""
    O, R, S = k['neck'], k['axes'], C.take('ci_ceo').S; r, h = .37, .34; P = lambda q: c.px(O + (np.asarray(q, float) * S) @ R.T); n = 5; b = np.linspace(0, 2 * math.pi, 41); ring = lambda z, q=1.: [(r * q * math.sin(x), -r * q * math.cos(x) * .8, z) for x in b]; top = []
    for i in range(2 * n + 1): x = 2 * math.pi * i / (2 * n) + math.pi / n / 2; top.append((r * (1.16 if i % 2 == 0 else 1.) * math.sin(x), -r * (1.16 if i % 2 == 0 else 1.) * math.cos(x) * .8, .66 + (h if i % 2 == 0 else .10)))
    front = [p for p in top if p[1] < .06]; front.sort(key=lambda p: p[0]); lo = [p for p in ring(.62) if p[1] <= .02]; lo.sort(key=lambda p: -p[0]); z = np.r_[P(front), P(lo)]; c.fill(z); ti.stroke(c, np.r_[z, z[:1]], np.full(len(z) + 1, w), col, seed=300); ti.stroke(c, P([(x * .99, y, .74) for x, y, _ in lo]), np.full(len(lo), w * .7), col, seed=301)
def suit(line, on, X, lw):
    """lapels and one button: the same cloth, cut for somebody higher up"""
    for g in (-1, 1): line(on([(g * (.34 - .02 * i), -.10 - .02 * i) for i in range(2)] + [(g * x, z) for x, z in ((.44, -.42), (.36, -.52), (.42, -.60), (.28, -1.02), (.06, -1.52))]), lw * .85, 320 + g, near=None, patch=[0])
    a = np.linspace(0, 2 * math.pi, 9); line(on(np.c_[.04 * np.cos(a), -1.66 + .04 * np.sin(a)]), lw * .7, 324, near=None, patch=[0]); line(on([(.0, z) for z in np.linspace(-1.76, -2.5, 14)]), lw * .6, 325, near=None, patch=[0])
CEO = (at('CEO') - .36, at("I'm wearing.", nth=1) + .06)
def target(c, T, k, S):
    """rings on dark paper, held up in both cuffs; the middle turns green when he has hit it"""
    O, R = k['neck'], C.take('ci_boss_b').ch('R', T); m = O + S * R @ board(T); f = R @ rotv_z(0); r = .55; b = np.linspace(0, 2 * math.pi, 40); P = lambda q: c.px(m + S * (np.c_[r * q * np.cos(b), 0 * b, r * q * np.sin(b)] @ R.T)); n = sum(T >= h for h in HIT); g = ease((T - HIT[0]) / .08); c.fill(P(1.)); ti.stroke(c, P(1.), np.full(40, 17.), WH, seed=330); ti.stroke(c, P(.66), np.full(40, 13.), WH, seed=331); z = P(.32); c.fill(z, mix(RED, GRN, g)); ti.stroke(c, z, np.full(40, 12.), WH, seed=332)
    for i, h in enumerate(HIT):                                              # the arrows come from him
        fl = .15
        if T < h - fl: continue
        e = A((-.10, -.12, .02), (.12, -.12, -.09), (.0, -.12, .13))[i] if False else [A(-.09, -.02, .03), A(.11, -.02, -.07), A(.01, -.02, .11)][i]; tip = m + S * R @ (e * 1.); d = A((.62, -.25, -.74), 0)[0] if False else unit3(A(.62 - .22 * i, -.30, -.74)); u = min(1., (T - h + fl) / fl); x, y = hair(h); st = there(h, (x - 30, y + 160), 15.); q = 0. if T < h else .16 * math.exp(-9 * (T - h)) * math.sin(52 * (T - h)); d = unit3(d + A(q, 0, q)); L = .92 * S; a = tip if u >= 1 else st + (tip - st) * u ** 1.05; bk = a + d * L if u >= 1 else a + unit3(st - tip) * L; ti.stroke(c, c.px([a, bk]), A(13., 11.), WH, seed=340 + i); s_ = np.cross(unit3(bk - a), A(0, 1., 0)); [ti.stroke(c, c.px([a + (bk - a) * v, a + (bk - a) * (v + .12) + s_ * g_ * .10 * S]), A(10., 8.), WH, seed=350 + 6 * i + j) for j, (v, g_) in enumerate(((.80, 1), (.80, -1), (.88, 1), (.88, -1)))]
unit3 = lambda v: v / np.linalg.norm(v)
rotv_z = lambda a: C.rotv((0, 0, 1), a)
@cut(tB, tFace[0])
def boss_of_boss(c, T):
    with W.on(c):
        k = C.take('ci_boss_b'); S = k.S; hold = tBoard <= T
        if CEO[0] - .1 < T < CEO[1] + .5: q = boss_ink(c, 'ci_ceo', tie=GRN, tag=None, wire=False, buttons=False, dress=suit, move=(0, 1.2, 0)); q and crown(c, q)
        q = boss_ink(c, 'ci_boss_b'); hold and q and target(c, T, q, S)
@cut(tFace[1], tS)
def no_answer(c, T):
    with W.on(c): boss_ink(c, 'ci_boss_b')

# ---------------------------------------------------------------- the studio: the camera stands still, so ink lives in plain picture units (1 unit = 200 px, middle of the frame = 0)
def track(ids, T0, T1, sig=1.6):
    """the middle of these points of his real hand, frame by frame, gaps bridged, steadied -> fn(T) in room units"""
    P = np.concatenate([np.load(f'{V.LF}/hands_{k}.npz')['p'] for k in range(4)]); i0, i1 = V._i(T0), V._i(T1); q = []
    for i in range(i0, i1 + 1): h = P[V.R['fr'][i]][:, ids].mean(1); h = h[np.isfinite(h[:, 0])]; q.append(h[h[:, 0].argmin()] if len(h) else (np.nan, np.nan))
    q = np.array(q, float); ok = np.isfinite(q[:, 0]); x = np.arange(len(q)); q = np.stack([np.interp(x, x[ok], q[ok, j]) for j in (0, 1)], 1); r = int(4 * sig); k = np.exp(-.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum(); q = np.stack([np.convolve(np.pad(q[:, j], r, 'edge'), k, 'valid') for j in (0, 1)], 1); first, last = (i0 + x[ok][0]) / F, (i0 + x[ok][-1]) / F
    def f(T): u = np.clip(T * F - i0, 0, len(q) - 1.001); a = int(u); p = q[a] * (1 - u + a) + q[a + 1] * (u - a); v = M.VIEW(T); return A((v[0, 0] * p[0] + v[0, 2] - M.W / 2) / 200, 0, (M.H / 2 - v[1, 1] * p[1] - v[1, 2]) / 200)
    f.seen = (first, last); return f
_tr = {}
def pinched(T):
    """where thumb and first finger meet"""
    if 'k' not in _tr: _tr['k'] = track([4, 8], tKite + .05, tLeap - .06)
    return _tr['k'](max(tKite + .05, min(T, tLeap - .06)))
S2 = 2.55                                                                   # the kite
_kt = {}
def kite_top(T):
    """the kite follows his hand late, like anything on a string"""
    if 'f' not in _kt:
        f0, f1 = _tr['k'].seen if 'k' in _tr else (pinched(tKite), _tr['k'].seen)[1]; dt = 1 / 240.; ts = np.arange(tKite - 1.6, tLeap + .2, dt); fo = C.Follow(A(-3.2, 0, -9.6), .62, .52, .9); o = []
        for t in ts: p = pinched(t); up = ease((t - f0 + .10) / .5); goal = A(p[0] * .62 + .55, 0, p[2] * .45 + 5.05) * up + A(p[0], 0, p[2] - 5.5) * (1 - up); o.append(fo(goal, dt))
        _kt['f'] = (ts, np.array(o))
    ts, o = _kt['f']; return np.array([np.interp(T, ts, o[:, j]) for j in range(3)])
def kite_hands(T): p, t = pinched(T), kite_top(T); return p + (t - p) * .40
def kite_open(T): f0 = (pinched(T), _tr['k'].seen[0])[1]; return flow.land(T - f0 - .30, .30, .14) if T > f0 + .30 else 0.
def kite_roll(T): p, t = pinched(T), kite_top(T); return .55 * math.atan2(t[0] - p[0] - .9, t[2] - p[2])
@cut(tKite, tLeap)
def kite(c, T):
    """the empty shirt on two strings in his real fingers"""
    k = C.take('ci_kite'); k.draw(c, w=16, wire=False); X = k.at(T); p = pinched(T); G = k.G
    with c.front():
        for g in (-1, 1): a = X[G.cuff[g]].mean(0); m = (a + p) / 2 + A(.10 * g + .05 * math.sin(T * 7 + g), 0, -.10); ti.stroke(c, c.px(C.curve([a, m, p], 8)), np.full(17, 9.), WH, seed=400 + g)
