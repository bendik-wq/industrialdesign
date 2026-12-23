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
STARE = 24                                                                  # so many frames his real look at the empty shirt is held (source frame 1334: mouth closed, eyes on it)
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
cam(0, .9, .40, d=0); cam(.85, .9, .73, 1.35); cam(3.1, .9, .64, 1.4)
cam(tB, .9, .69, d=0)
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
BX = 655.                                                                   # where it stands in the picture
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
# ---------------------------------------------------------------- the shots
import cloth_ink as C
V.CAPY.append((0, tS, 590))
@shot(-1, tB, dim=.5)
def boss(c, t):
    if c.T >= tB: return
    with W.on(c): k = C.take('ci_boss_a'); k.rod = PR; k.draw(c, w=16, real=pipe_mask(c.T), over=('l',))
