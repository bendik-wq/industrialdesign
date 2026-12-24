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
# ---------------------------------------------------------------- the source is a finished edit: two titles are burned into it
# A dark glass plate (corner radius 34, rim 3 px, a wide soft shadow) that slid up by whole pixels while it faded in. Its shape is known to the pixel, so every pixel is an equation: seen = picture x keep + add.
# It is solved before anything else sees the frame, the cut-out included: his cheek behind the glass is his real cheek, nothing is painted there. Only what lies under the letters is filled, from what is right next to it
import matte as SRC; from PIL import Image as _I, ImageDraw as _D
PLATE = [(1470, 1514, 923), (1538, 1650, 1247)]                             # source frames, width; it stands at 150, 1630 and is 341 high
GLASS, RIM, SHADE = (.222, np.float32((13.9, 11.7, 10.75))), (.8187, np.float32((47.1, 46.2, 46.0))), (.619, 37.7, 17)      # keep, add; shadow: strength, softness, how much lower. Measured over 99 frames, and against the frames just before it came
LATE = {1480: (17, 0), 1481: (17, 0), 1482: (13, 0), 1483: (6, 24), 1484: (6, 24), 1547: (17, 0), 1548: (13, 0), 1549: (9, 0), 1550: (6, 24)}          # frames in which a line of letters is only fading in: how many rows lower the small and the big line still stand
_ti = {}; _raw = SRC.reader; full = lambda r: np.frombuffer(r.stdout.read(SRC.W * SRC.H * 3), np.uint8).reshape(SRC.H, SRC.W, 3)
def plate(j, dy, q, pad=24, far=116):
    """at this picture size: where the plate is, its rim, its glass, its shadow"""
    if (j, dy, q) not in _ti:
        w, h = PLATE[j][2], 341; M_ = []
        for o in ({'outline': 255, 'width': 3}, {'fill': 255}): i = _I.new('L', (w + 2 * pad, h + 2 * pad)); _D.Draw(i).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], radius=34, **o); M_.append(np.array(i) > 0)
        x0, y0 = 150 - pad, 1630 - pad + dy; k = (round(x0 * q), round(y0 * q), round((x0 + w + 2 * pad) * q), round((y0 + h + 2 * pad) * q)); r = lambda m: m.astype(np.float32) if q == 1 else cv2.resize(m.astype(np.float32), (k[2] - k[0], k[3] - k[1]), interpolation=cv2.INTER_AREA)
        rim, inn = M_[0], M_[1] & ~M_[0]; R1, G1 = r(rim), r(inn); all_ = np.float32(R1 + G1 > .5); K = lambda v: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(v * q)) + 1,) * 2); ero = lambda v: cv2.erode(np.float32(G1 > .98), K(v)); dil = lambda v: cv2.dilate(all_, K(v))
        # how far a pixel can be trusted near the rim: the video codec smeared it over a few rows, and inside the glass that is multiplied by five
        sure = 1 - .6 * (dil(2) - all_) - .75 * (R1 > .02) - .99 * np.maximum(0, np.float32(G1 > .02) - ero(4)) - .8 * np.maximum(0, ero(4) - ero(8)); edge = cv2.GaussianBlur(np.float32((dil(3) - ero(9)) > 0), (0, 0), max(.4, 1.6 * q)).clip(0, 1)
        X0, Y0 = round((150 - far) * q), round((1630 + dy - far) * q); X1, Y1 = round((150 + w + far) * q), round((1971 + dy + far) * q); P_ = np.vectorize(lambda v: .5 * (1 + math.erf(v / math.sqrt(2)))); A_, sg, oy = SHADE; bx, by = (P_((c / q - a) / sg) - P_((c / q - b) / sg) for c, a, b in ((np.arange(X0, X1) + .5, 150, 150 + w), (np.arange(Y0, Y1) + .5, 1630 + dy + oy, 1971 + dy + oy))); sh = np.float32(A_ * by[:, None] * bx[None])[..., None]
        _ti[j, dy, q] = (k, R1[..., None], G1[..., None], sure.clip(.01, 1)[..., None], edge[..., None], ero(6), np.maximum(0, ero(8) - ero(18)), dil(12) - dil(3), np.exp(-cv2.distanceTransform(np.uint8(G1 > .02), cv2.DIST_L2, 5) / (34 * q))[..., None], (X0, Y0, X1, Y1), sh)
    return _ti[j, dy, q]
def knit(v, k, n=7):
    """fill the holes (k = 0) from their surroundings, near ones first"""
    P = [(v * k, k)]
    while len(P) < n and min(P[-1][1].shape[:2]) > 8: x, w = P[-1]; x, w = cv2.pyrDown(x), cv2.pyrDown(w)[..., None]; g = np.minimum(1, w * 4) / np.maximum(w, 1e-4); P.append((x * g, w * g))
    o = P[-1][0] / np.maximum(P[-1][1], 1e-4)
    for x, w in P[-2::-1]: u = cv2.pyrUp(o, dstsize=(x.shape[1], x.shape[0])); o = x + u * (1 - w)
    return o
def patch(im, f):
    for j, (a, b, _) in enumerate(PLATE):
        if not a <= f < b: continue
        if 'z' not in _ti: p = V.LF + '/sims/ci_titles.npz'; _ti['z'] = dict(np.load(p)) if os.path.exists(p) else {}
        if f's{j}' not in _ti['z'] or (s := float(_ti['z'][f's{j}'][f - a])) <= 0: continue
        q = im.shape[1] / 3840; (X0, Y0, X1, Y1), R_, G, sure, edge, solid, ins, out, near, (x0, y0, x1, y1), sh = plate(j, int(_ti['z'][f'y{j}'][f - a]), q); sg = lambda v: max(.4, v * q); B = lambda v, g: cv2.GaussianBlur(v, (0, 0), g); nb = lambda v, w, g: B(v * w, g) / np.maximum(B(w[..., 0], g), 1e-3)[..., None]
        raw_ = im[y0:y1, x0:x1].astype(np.float32); un = raw_ / (1 - s * sh); i_ = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); r = raw_[i_]; S_ = 1 - sh[i_]; add = s * (G * GLASS[1] + R_ * RIM[1]); keep = 1 - s + s * S_ * (1 - G - R_ + G * GLASS[0] + R_ * RIM[0]); o = (r - add) / keep
        # the letters: brighter than anything can be behind this glass. While they are only fading in: their known shape, where it stands in that frame
        k = np.uint8((((r - s * GLASS[1]).max(2) > (1 - s + s * .19) * 255 + 6)) * solid); k = cv2.dilate(k, np.ones((2 * max(1, round(6 * q)) + 1,) * 2, np.uint8))
        if f in LATE and f'l{j}' in _ti['z']:
            L_ = _ti['z'][f'l{j}']; u = np.zeros_like(L_); dy = int(_ti['z'][f'y{j}'][f - a])
            for d, (r0, r1) in zip(LATE[f], ((0, 149), (149, len(L_)))):
                if d: d -= dy; h = min(r1 + d, len(L_)) - r0 - d; u[r0 + d:r0 + d + h] = np.maximum(u[r0 + d:r0 + d + h], L_[r0:r0 + h])
            k = np.maximum(k, np.uint8(cv2.resize(cv2.dilate(u, np.ones((9, 9), np.uint8)), (r.shape[1], r.shape[0]), interpolation=cv2.INTER_AREA) > 40) * np.uint8(solid > 0))
        free = (1 - k.astype(np.float32))[..., None]
        # what is left of a step between inside and outside goes near the rim (the glass was frosted, so there the outside had bled in); the rim itself is knitted together from both sides
        z = max(1, round(8 * q)); sz = (max(4, r.shape[1] // z), max(4, r.shape[0] // z)); mean = lambda m: (cv2.resize(o * m[..., None], sz, interpolation=cv2.INTER_AREA), cv2.resize(m, sz, interpolation=cv2.INTER_AREA)); I, O = (tuple(B(v, 1.6) for v in mean(m)) for m in (ins * free[..., 0], out)); w = np.minimum(I[1], O[1]); d = O[0] / np.maximum(O[1], 1e-4)[..., None] - I[0] / np.maximum(I[1], 1e-4)[..., None]
        loc = B(d.clip(-60, 60) * w[..., None], 2.) / np.maximum(B(w, 2.), 1e-3)[..., None]; o = o + cv2.resize(loc, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR) * near * G
        # nothing sharp to lose behind frosted glass, and the grain of the division goes. In the dark parts the codec kept hardly any colour: what it did keep is noise times ten, so only strong colour counts there
        Y_ = (o @ np.float32((.114, .587, .299)))[..., None]; C_ = nb(o - Y_, free, sg(9)); Y_ = (B(Y_ * free, sg(3.2)) / np.maximum(B(free[..., 0], sg(3.2)), 1e-3))[..., None]; tau = 1.6 / keep * np.clip((95 - Y_) / 45, 0, 1); C_ = C_ * np.maximum(0, 1 - tau / np.maximum(np.abs(C_).max(2, keepdims=True), 1e-3)); o = o + (Y_ + C_ - o) * G * free
        o = knit(o, free); un[i_] = o + (nb(o, sure, sg(3.4)) - o) * edge; im = im.copy(); im[y0:y1, x0:x1] = (un + .5).clip(0, 255).astype(np.uint8)
    return im
class reader:
    """the source without the titles, for the cut-out and the final picture"""
    def __init__(s, a, n): s.r, s.f, s.stdout = _raw(a, n), a, s
    def read(s, n): q = s.r.stdout.read(n); s.f += 1; return patch(np.frombuffer(q, np.uint8).reshape(SRC.H, SRC.W, 3), s.f - 1).tobytes() if len(q) == SRC.W * SRC.H * 3 and any(a <= s.f - 1 < b for a, b, _ in PLATE) else q
    def wait(s): return s.r.wait()
SRC.reader = reader
def fit_titles():
    """once: where the plate stands and how far it has faded in, in every single frame -> $LF/sims/ci_titles.npz"""
    o = {}
    for j, (a, b, w) in enumerate(PLATE):
        rd = _raw(a, b - a); S, Y = np.zeros(b - a), np.zeros(b - a, int)
        for i in range(b - a):
            q = full(rd); g = q[1600:1700, 200:1000].astype(np.float32).mean(2); d = np.abs(np.diff(g, axis=0)).mean(1); k = int(np.argmax(d[:-3] + d[3:]))
            if d[k] + d[k + 3] < 12: continue
            Y[i] = k - 29; (x0, y0, x1, y1), sh = plate(j, int(Y[i]), 1.)[-2:]; r = q[y0:y1, x0:x1].astype(np.float32); t, n = 1630 + Y[i] - y0, 1971 + Y[i] - y0; m = lambda p, u, v: np.array([p[u:v, x:x + 24].mean((0, 1)) for x in range(170, w, 24)]); P_ = [[(m(r, *z), m(1 - sh, *z)) for z in Z] for Z in (((t + 6, t + 14), (t - 10, t - 3), (t, t + 3)), ((n - 14, n - 6), (n + 3, n + 10), (n - 3, n)))]
            def off(s_): return np.median(np.concatenate([np.abs(y - (O_ / (1 - s_ + s_ * So) * (1 - s_ + s_ * kp * Sy) + s_ * c)).ravel() for (I_, Si), (O_, So), (B_, Sb) in P_ for y, Sy, (kp, c) in ((I_, Si, GLASS), (B_, Sb, RIM))]))
            z = np.linspace(.02, 1, 197); S[i] = z[int(np.argmin([off(v) for v in z]))]
            if i == (1496, 1562)[j] - a: o[f'l{j}'] = cv2.copyMakeBorder(cv2.dilate(np.uint8(q[1640:1961, 160:140 + w].max(2) > 70) * 255, np.ones((5, 5), np.uint8)), 34, 34, 34, 34, cv2.BORDER_CONSTANT)
        rd.wait(); on = np.nonzero(S)[0]; print('title', j, [(a + int(i), int(Y[i]), round(float(S[i]), 3)) for i in on[:16]]); S[on[Y[on] == 0]] = 1.; o[f's{j}'], o[f'y{j}'] = S.clip(0, 1), Y
    np.savez_compressed(V.LF + '/sims/ci_titles.npz', **o)
def corner(bg, ctx):
    """room only, never him: the lower left falls into the dark while a title is there, and so does the ceiling right above his head where his hair leaves the top of the source picture (black hair into black, no line)"""
    T = ctx['T']; e = ease((T - DARK[0]) / .5) * (T < DARK[1]); h, w = bg.shape[:2]
    if 'cut' not in _ti: n = np.arange(V.R['n']); t = n / F; g = np.hanning(21); _ti['cut'] = np.where(t >= tTeam, np.convolve(np.clip((34 - V.R['top']) / 16, 0, 1) * (t >= tTeam) * (t < tOwn), g / g.sum(), 'same'), np.where(t < tB, .85 * (1 - np.cos(math.pi * np.clip((t - 1.9) / .9, 0, 1))) / 2, np.where(t < tFace[0], .85, 0.)))      # (in the first two clips it comes once and stays: light that breathes would be worse than the line)
    u = float(_ti['cut'][V._i(T)]) if T < tFace[0] or tTeam <= T < tOwn else 0.; wd = (760, 980) if T >= tTeam else (400, 640)
    if e <= 0 and u < .01: return bg
    x, y = np.linspace(0, 2160, w, dtype=np.float32)[None], np.linspace(0, 3840, h, dtype=np.float32)[:, None]; k = 1 - e * .90 * np.clip((y - 3072) / 346, 0, 1) ** 1.2 * np.clip((1555 - x) / 648, 0, 1)
    if u >= .01: H_ = M.head(T); S_ = lambda v: (v := np.clip(v, 0, 1)) * v * (3 - 2 * v); k = k * (1 - .90 * u * S_((x - H_['left'] + wd[0]) / wd[1]) * (1 - S_((y - 1930) / 760)))          # one wide soft fall of light from the upper right, never a patch
    return (bg * k[..., None]).astype(np.uint8)
M.HOOKS['room'].append(corner)
_frame = V.frame
def frame(im, m, T, K): return _frame(im if im.shape[1] == SRC.W else patch(im, V.srcf(T)), m, T, K)
V.frame = frame
# ---------------------------------------------------------------- times, all from his words
CUT = lambda phrase, after=0.: max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= at(phrase, 0, after) + .1)
tB = CUT('My response'); tC = CUT("And he couldn't"); tS = HOLD[1]            # second garage clip, the question, the studio
# ---------------------------------------------------------------- his place in the frame. While he walks he drifts across the picture; the frame drifts with him, so the left half stays free for the boss
tFace = at("I'm your") - .07, at('Why do') - .28                             # his face alone, no ink
cam(-9, .9, .41, d=0); cam(.85, .9, .74, 1.35); cam(3.1, .9, .66, 1.4)
cam(tB, .9, .69, d=0); cam(tFace[0], 1.9, .5, d=0); cam(tFace[1], .9, .745, d=0); cam(HOLD[0] - .15, .97, .735, d=1.2)
tOwn = CUT('now I own', after=50.); tSmile = at("we're doing") - .10, at("I've got more") - 1.05                 # his own smile gets the screen
tKite, tLeap, tBack, tTeam = CUT('I was destined to go'), CUT('And I took the leap'), CUT("didn't look back"), CUT('when I quit')
cam(tS, 1.78, .5, d=0); cam(tKite, .92, .665, d=0); cam(tLeap, 1.62, .5, d=0); cam(tLeap + 1.15, .95, .62, d=1.05); cam(tTeam, .9, .80, d=0); cam(tTeam + .5, .9, .69, 1.6); cam(tOwn, .95, .64, d=0); cam(tSmile[0], 1.86, .5, d=0); cam(tSmile[1], .95, .64, d=0)
# ---------------------------------------------------------------- light: dusk while the ink is there, daylight for his face. It switches on the frame of a cut
LIGHT = [(-9., .5, 0), (tFace[0], 0., 0), (tFace[1], .5, 0), (HOLD[0] - .1, .74, .5), (tS, 0., 0), (tKite, .42, 0), (tLeap, 0., 0), (tLeap + 1.2, .5, .9), (tTeam, .58, 0), (tOwn - .75, .86, .5), (tOwn, .5, 0), (tSmile[0], 0., 0), (tSmile[1], .5, 0)]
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
        src = getattr(M.office(), 'im', None)
        if src is None: return None                                          # (a measuring tool draws without footage)
        h, w = src.shape[:2]; q, y = W.src(T, np.array([pipe(x) for x in np.linspace(-34, 26, 61)])); k = y > 1.; q, y = q[k] * w / 3840, y[k]; r = 4 * W.K[2][0] * PR * 1.5 / y * w / 3840; n = 960; s = max(1, w // n); band = np.zeros((h // s, w // s), np.uint8); a, b = q - np.c_[0 * r, r + 2], q + np.c_[0 * r, r + 2]; cv2.fillPoly(band, [np.int32(np.round(np.r_[a, b[::-1]] / s * 16))], 255, cv2.LINE_AA, 4)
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
V.CAPY.append((0, tFace[0], 590)); V.CAPY.append((tFace[1], tS, 590)); V.CAPY.append((tKite, tLeap, 590)); V.CAPY.append((tLeap + 1.35, tSmile[0], 590)); V.CAPY.append((tSmile[1], 999, 590))
tEnd = 1e9
def cut(a, b):
    """a shot that begins and ends on a cut: full from its first frame, gone on its last"""
    def d(f):
        def g(c, t):
            if a <= c.T < b or (a <= 0 and c.T < b): f(c, c.T)
        g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .5, t1=b, fn=g, blur=False, dim=.5, name=f.__name__, mod=f.__module__)); return f
    return d
def boss_ink(c, name, **k): q = C.take(name); q.rod = PR; return q.draw(c, w=16, real=pipe_mask(c.T), **k)
@cut(0, tB)
@flow.shutter(3)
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
@flow.shutter(3)
def boss_of_boss(c, T):
    with W.on(c):
        k = C.take('ci_boss_b'); S = k.S; hold = tBoard <= T
        if CEO[0] - .1 < T < CEO[1] + .5: q = boss_ink(c, 'ci_ceo', tie=GRN, tag=None, wire=False, buttons=False, dress=suit, move=(0, 1.2, 0)); q and crown(c, q)
        q = boss_ink(c, 'ci_boss_b'); hold and q and target(c, T, q, S)
@cut(tFace[1], tS)
@flow.shutter(3)
def no_answer(c, T):
    with W.on(c): boss_ink(c, 'ci_boss_b')

DARK = (T_(1470), T_(1633) + 1 / F)                                         # while a title is burned in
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
        f0, f1 = _tr['k'].seen if 'k' in _tr else (pinched(tKite), _tr['k'].seen)[1]; dt = 1 / 240.; ts = np.arange(tKite - 1.6, tLeap + .2, dt); fo = C.Follow(A(-3.2, 0, -9.6), .66, .66, .7); o = []
        for t in ts: p = pinched(t); up = ease((t - f0 + .10) / .5); goal = A(p[0] * .60 + .50, 0, p[2] * .42 + 4.45) * up + A(p[0], 0, p[2] - 5.5) * (1 - up); o.append(fo(goal, dt))
        _kt['f'] = (ts, np.array(o))
    ts, o = _kt['f']; return np.array([np.interp(T, ts, o[:, j]) for j in range(3)])
def kite_hands(T): p, t = pinched(T), kite_top(T); return p + (t - p) * .33
def kite_open(T): f0 = (pinched(T), _tr['k'].seen[0])[1]; return flow.land(T - f0 - .30, .30, .14) if T > f0 + .30 else 0.
def kite_roll(T): p, t = pinched(T), kite_top(T); return .55 * math.atan2(t[0] - p[0] - .9, t[2] - p[2])
@cut(tKite, tLeap)
def kite(c, T):
    """the empty shirt on two strings in his real fingers"""
    k = C.take('ci_kite'); k.draw(c, w=16, wire=False, tag_at=(.62, -1.62), tag_w=.62); X = k.at(T); p = pinched(T); G = k.G
    with c.front():
        for g in (-1, 1): a = X[G.cuff[g]].mean(0); m = (a + p) / 2 + A(.10 * g + .05 * math.sin(T * 7 + g), 0, -.10); ti.stroke(c, c.px(C.curve([a, m, p], 8)), np.full(17, 9.), WH, seed=400 + g)

# ---------------------------------------------------------------- the leap: a small drawn him stands on his real fingertip and is thrown up by it
SM, S3 = 1.02, 1.60                                                         # the small man; the shirt that carries him
tEnd = CUT('now I own', after=50.); tJump = at('jumped,') + .10; tCatch = tJump + .50; tNone = at('nothing.') + .04; LINE = 1.95 * S3
PLOP = (at('team.') + .10, at('heads,') + .08, at('there, done') + .06)      # three old heads land
def tip(T):
    """the ends of his first two fingers"""
    if 'f' not in _tr: _tr['f'] = track([8, 12], tJump - .62, tJump + .40, 1.3)
    x = _tr['f'].seen[0] + .03 - T; return _tr['f'](T) - A(0, 0, 16 * max(0., x))      # (comes up with the hand)
def air(T):
    """how much air is in it: 1 wide open"""
    x = T - tCatch; return .92 + .10 * math.sin(T * 1.7) * (x < 0) + (.10 + .22 * math.exp(-5 * x) * math.sin(11 * x) if x > 0 else 0.) - .62 * ease((T - tNone) / .55) + .62 * flow.land(T - PLOP[0], .20, .14)
def swing(T):
    """he hangs like the weight of a clock"""
    x = T - tCatch; f = ease((T - tNone) / .6) * (1 - ease((T - PLOP[0]) / .6)); return 0. if x < 0 else .40 * math.exp(-.42 * x) * math.sin(2.7 * x) + .05 * math.sin(1.35 * T) * ease(x / 2.) + .10 * f * math.sin(5.2 * T)
def shirt_top(T):
    """where the collar floats: alone it drifts; his weight pulls it down with a bounce; on 'nothing' it sinks; every old head gives it a dip, and together they lift it"""
    x = T - tCatch; z = 5.15 + .10 * math.sin(1.9 * T); hit = lambda t, k: -k * math.exp(-5.5 * (T - t)) * math.sin(11 * (T - t)) if T > t else 0.
    if x > 0: z -= .95 * (1 - math.exp(-4.2 * x) * math.cos(7.5 * x)) + .05 * x
    z += -1.35 * ease((T - tNone) / 2.0) + .55 * ease((T - PLOP[0] - .1) / 2.4) + sum(hit(t, k) for t, k in zip(PLOP, (.75, .55, .55))); return A(-.70 + .30 * math.sin(.9 * T + 1.2) * (1 - ease(x / 1.)) - 1.35 * ease(x / 2.2) + .16 * math.sin(.8 * T) * ease(x / 2.), 0, z)
def man(T):
    """his hands: on the fingertip, through the air, on the cuffs"""
    up = A(0, 0, 3.02 * SM); held = lambda t: shirt_top(t) + LINE * A(math.sin(swing(t)), 0, -math.cos(swing(t)))
    if T >= tCatch: return held(T)
    if T <= tJump: return tip(T) + up
    p, q, u = tip(tJump) + up, held(tCatch), (T - tJump) / (tCatch - tJump); return A(p[0] + (q[0] - p[0]) * u, 0, p[2] + (q[2] - p[2]) * (1 - (1 - u) ** 2))
def cuffs(T):
    """the sleeves: loose in the wind until he has them"""
    x = T - tCatch; f = lambda g: shirt_top(T) + A(g * (.95 + .25 * math.sin(2.2 * T + g)) - .15 * math.sin(1.3 * T), .1 * g, -LINE * .93 + .18 * math.sin(2.9 * T + 2 * g)); e = ease((x + .10) / .10); m = man(T) if e > 0 else A(0, 0, 0.); return np.array([f(-1) * (1 - e) + m * e, f(1) * (1 - e) + m * e])
def shirt_roll(T): f = ease((T - tNone) / .6) * (1 - ease((T - PLOP[0]) / .5)); return -.75 * swing(T) + .10 * math.sin(1.4 * T) * (T < tCatch) + .20 * f + .10 * f * math.sin(4.1 * T)
def quiff(c, h, r, a, w, col=WH):
    """his hair: short at the sides, swept up and back from the forehead"""
    u, v = A(math.cos(a), 0, -math.sin(a)), A(math.sin(a), 0, math.cos(a)); L = lambda P, n=5: C.curve([h + (u * x + v * z) * r for x, z in P], n); P = L([(-.98, -.12), (-1.12, .46), (-.92, 1.02), (-.30, 1.48), (.45, 1.66), (1.10, 1.42), (1.26, 1.00), (.98, .72), (.92, .42), (.66, .66), (.10, .80), (-.42, .62), (-.70, .28), (-.74, -.10), (-.98, -.12)]); c.fill(c.px(P)); c.path(P, col, w, seed=500); [c.path(L(q, 4), col, w * .6, seed=501 + i) for i, q in enumerate((((-.62, .72), (-.05, 1.16), (.86, 1.22)), ((-.84, .34), (-.60, .84), (.02, 1.36))))]
def him(c, H, sw=0., kick=0., look=(.1, .3), mouth=.3, brow=.4, pockets=(0., 0.), s=SM, w=15, ground=False, squat=0., apart=0.):
    """the small him, both hands at H. sw = how far he swings, kick = his legs, apart = arms wide, pockets = turned inside out"""
    with flow.turned(c, H, rot(roll=-sw)):
        p = H - A(0, 0, 3.02 * s); f = ((-.20, 0.), (.22, 0.)) if ground else ((-.26 - .26 * kick, .10 + .12 * abs(kick)), (.20 + .34 * kick, .02 + .18 * max(0, kick)))
        q = ti.doll(c, p, s, 1, spine=.02 + .05 * kick, tilt=0., crouch=squat, feet=f, hands=(None, None), look=look, brow=brow, mouth=mouth, hair=0, w=w, hr=.44); quiff(c, A(q['head']), .44 * s, q['turn'], w); sh, hp = A(q['neck']) - A(0, 0, .14) * s, A(q['hip'])
        for g in (-1, 1):                                                    # his arms go up round his head
            h = H + A(g * (.11 + .62 * apart), -.05, -.02 - .10 * apart) * s; e = (sh + h) / 2 + A(g * (.60 + .16 * apart), -.05, -.20 - .10 * apart) * s; c.path(C.curve([sh, e, h], 9), WH, w * (.5 + .5 * s), seed=505 + g)
        for g, u in zip((-1, 1), pockets):
            if u > .02: a = hp + A(g * .05, -.05, .16) * s; e = back(min(1., u)); L_ = [(0, .10), (.22, .06), (.46, -.18), (.50, -.44), (.34, -.52), (.18, -.40), (.06, -.10), (0, .10)]; z = C.curve([a + A(g * x * e, 0, q_ * e) * s for x, q_ in L_], 4); c.fill(c.px(z), WH); c.path(z, WH, w * .5, seed=510 + g)
    return q
_sh = {}
def shake(T):
    """his hand holds the camera: the small tremble of the real picture, passed on to ink that floats in the air"""
    k = V.R['cl'][V._i(T)]; n0, fa, fb, _ = V.R['seg'][k]
    if k not in _sh:
        # step by step (where does the point that was here one frame ago go?), so a wide pan cannot carry the point out of the picture; only the tremble is kept, softly limited
        t = (n0 + np.arange(fb - fa)) / F; h_ = np.array((820., 1250.)); st = np.array([np.zeros(2)] + [W.canvas(float(v), there(float(u), h_, 15.)[None])[0][0] - h_ for u, v in zip(t, t[1:])]); st = np.where(np.isfinite(st), st, 0.).clip(-160, 160); a = np.cumsum(st, 0); g = np.exp(-.5 * (np.arange(-40, 41) / 7.) ** 2); g /= g.sum(); q_ = np.exp(-.5 * (np.arange(-4, 5) / 1.1) ** 2); q_ /= q_.sum()
        f = lambda v, w, r: np.stack([np.convolve(np.pad(v[:, j], r, 'reflect', reflect_type='odd') if len(v) > r + 1 else np.pad(v[:, j], r, 'edge'), w, 'valid') for j in (0, 1)], 1); d = f(a, q_, 4) - f(a, g, 40); e = np.minimum(1, np.minimum(np.arange(len(a)), np.arange(len(a))[::-1]) / 5.)[:, None] if len(a) > 12 else 1.; _sh[k] = 46 * np.tanh(.7 * d / 46) * e
    i = min(V._i(T) - n0, fb - fa - 1); return _sh[k][max(0, i)]

def old_head(c, p, r, kind, a=0., look=(0., 0.), lid=0., smile=1., w=13, tie=False):
    """somebody who has been there. 0 white beard and round glasses, 1 big moustache and heavy brows, 2 bun and glasses"""
    u, v = A(math.cos(a), 0, -math.sin(a)), A(math.sin(a), 0, math.cos(a)); P = lambda L, n=6: C.curve([p + (u * x + v * z) * r for x, z in L], n) if n else A([p + (u * x + v * z) * r for x, z in L]); b = np.linspace(0, 2 * math.pi, 30); O = lambda x, z, q, e=1.: A([p + (u * (x + q * math.cos(t)) + v * (z + q * e * math.sin(t))) * r for t in b])
    if kind == 2: z = O(0., 1.20, .34); c.fill(c.px(z), WH)
    head = O(0, 0, 1., 1.06); c.fill(c.px(head)); c.path(head, WH, w, seed=520 + kind)
    for g in (-1, 1): c.path(P([(g * .98, .22), (g * 1.17, .16), (g * 1.12, -.12), (g * .97, -.10)], 4), WH, w * .8, seed=523 + g)
    if kind == 0:
        z = P([(-.96, .02), (-.78, -.34), (-.40, -.30), (0, -.42), (.40, -.30), (.78, -.34), (.96, .02), (.92, -.72), (.52, -1.32), (0, -1.62), (-.52, -1.32), (-.92, -.72), (-.96, .02)], 5); c.fill(c.px(z), WH); c.path(P([(-.24, -.66 + .06 * smile), (0, -.74 - .04 * smile), (.24, -.66 + .06 * smile)], 5), CARD, w * .9, seed=526)
        for g in (-1, 1): z = P([(g * .98, .30), (g * 1.12, .62), (g * .78, .80), (g * .74, .46), (g * .98, .30)], 4); c.fill(c.px(z), WH)
    if kind == 1:
        z = P([(0, -.16), (.34, -.12), (.74, -.40), (.98, -.30), (.62, -.68), (.20, -.58), (0, -.46), (-.20, -.58), (-.62, -.68), (-.98, -.30), (-.74, -.40), (-.34, -.12), (0, -.16)], 5); c.fill(c.px(z), WH); c.path(P([(-.20, -.80 + .03 * smile), (0, -.86), (.20, -.80 + .03 * smile)], 4), WH, w * .6, seed=527)
        z = P([(-1.02, .46), (-.95, .92), (-.30, 1.16), (.45, 1.14), (.98, .86), (1.02, .46), (1.42, .40), (.3, .52), (-1.02, .46)], 5); c.fill(c.px(z)); c.path(z, WH, w * .9, seed=528)
    if kind == 2:
        z = P([(-1.0, .05), (-1.02, .70), (-.42, 1.10), (.42, 1.10), (1.02, .70), (1.0, .05), (.72, .52), (.05, .74), (-.66, .52), (-1.0, .05)], 5); c.fill(c.px(z), WH); c.path(P([(-.30, -.52 + .10 * smile), (0, -.62 - .04 * smile), (.30, -.52 + .10 * smile)], 5), WH, w * .8, seed=529)
    for i, x in enumerate((-.36, .36)):
        e = p + (u * (x + look[0] * .09) + v * (.14 + look[1] * .09)) * r
        if lid > .6: c.path(A([e + (u * q * .15 + v * (.05 - .22 * (1 - (q) ** 2) * .5)) * r for q in np.linspace(-1, 1, 7)]), WH, w * .75, seed=530 + i)
        else: c.fill(c.px(A([e + (u * math.cos(t) * .095 + v * math.sin(t) * .14 * (1 - lid)) * r for t in b[::3]])), WH)
        if kind in (0, 2): c.path(O(x, .13, .29), WH, w * .62, seed=532 + i)
        if kind == 1: c.path(P([(x - .24, .40 + (.05 if i else .12)), (x, .52), (x + .24, .40 + (.12 if i else .05))], 4), WH, w * 1.5, seed=534 + i)
    if kind in (0, 2): c.path(P([(-.08, .16), (0, .21), (.08, .16)], 3), WH, w * .6, seed=536)
def heads_on(c, T, k, X, top, axes, S):
    """each one comes over the edge of the picture in one low arc (under his words, over his real hair), lands, bounces once and sits"""
    R_ = .47 * S; seats = [(top + axes @ A(0, -.05, .56) * S, 0), (k.on(X, [(-.86, -.13)])[0] + A(0, 0, .43) * S, 1), (k.on(X, [(.86, -.13)])[0] + A(0, 0, .43) * S, 2)]; a0 = math.atan2(axes[0, 2], axes[2, 2])
    for i, (t, (q, kind)) in enumerate(zip(PLOP, seats)):
        x = T - t; far, high = ((-4.8, .95), (-3.9, .80), (6.6, 1.15))[i]
        if x < -.46: continue
        u = max(0., -x) / .46; z = 4 * high * u * (1 - u) + .25 * u if x < 0 else .22 * abs(math.sin(9. * x)) * math.exp(-7 * x); sq = .16 * math.exp(-11 * max(0, x)) * math.cos(20 * x) if x > 0 else 0.; blink = 1. if (T * .9 + i * .37) % 1 < .07 else 0.; go = -math.copysign(1, far) * (u > 0)
        old_head(c, q + A(far * u, 0, z - .1 * sq), R_ * (.92 if i else 1.), kind, a0 + (.07 * math.sin(T * 2.1 + i * 2) if x > .4 else go * .5 * u), look=(.9 * go if u > 0 else .25 * math.sin(T * 1.3 + i), -.6 if .3 < x < 1.6 or u > 0 else 0.), lid=blink)
def chute(c, T):
    k = C.take('ci_chute'); tie = mix(RED, GRN, ease((T - PLOP[0]) / .25)); q = k.draw(c, w=15, wire=False, tag='MANAGER' if T < PLOP[0] else None, tag_at=(.62, -1.62), tag_w=.62, tie=tie); X = k.at(T); H = man(T); on_hand = T < tJump; free = tJump <= T < tCatch; fall = ease((T - tNone) / .5) * (1 - ease((T - PLOP[0]) / .4)); x = T - tCatch
    kick = math.sin(T * 9.) * .85 * fall + .55 * math.exp(-1.6 * x) * math.sin(7 * x) if x > 0 else 0.; pk = (cl((T - at('money,') - .04) / .22), cl((T - at('savings,') - .04) / .22)); pk = tuple(p * (1 - ease((T - PLOP[0] - .3) / .3)) for p in pk); u = cl((T - tJump) / .52); ap = 1. if on_hand else 1 - ease((u - .55) / .4) if free else 0.
    him(c, H, swing(T) if x > 0 else 0., .9 * math.sin(math.pi * min(1, u * 1.1)) if free else kick, look=(0., 1. if T > PLOP[0] - .1 or on_hand or free else -.9 if pk[0] > .1 else .1), mouth=.9 if T > PLOP[0] or 0 < x < 1.6 else -.6 if T > at('money,') else .4, brow=.9 if fall > .3 else .2, pockets=pk, ground=on_hand, squat=.42 * ease((T - tJump + .24) / .13) * (1 - ease((T - tJump + .05) / .07)) if on_hand else 0., apart=ap)
    q and heads_on(c, T, k, X, q['neck'], q['axes'], k.S)
def with_picture(c, T, tref):
    """ink that belongs to his picture: it grows and moves with it when the camera pulls back"""
    v, w = M.VIEW(T), M.VIEW(tref); a = v[0, 0] / w[0, 0]; c.cf = a; c.pp = (float(v[0, 2] - a * w[0, 2] - M.W / 2 * (1 - a)), float(v[1, 2] - a * w[1, 2] - M.H / 2 * (1 - a)))
@cut(tLeap + 1.1, tTeam)
@flow.shutter(3)
def leap(c, T): T < tLeap + 2.4 and with_picture(c, T, tLeap + 2.4); chute(c, T)
@cut(tTeam, tEnd)
@flow.shutter(3)
def team(c, T): d = shake(T); c.pp = (float(d[0]), float(d[1])); chute(c, T); c.pp = (0., 0.)

# ---------------------------------------------------------------- the last picture answers the first: the same shirt, in the same place, as big as then. Now there is a head in it, and it holds up his two clinics
import blend_ink as B
S4 = 2.5; tOne, tTwo, tMore, tBoil = at('own', after=52.), at('two', after=52.), at('more deals') + .06, at('boil.')
QUIET = (118, 124, 124)
CROSS_R, CROSS_Y, CROSS_Z = .60, -.18, 2.90                                # on the gable, in the model's own units
def house(c, base, k, yaw, p=1., quiet=False, tilt=0.):
    """a clinic standing on base (room point), k = size. White, with one solid green cross: the only colour that has to be read. quiet = not finished yet, no cross"""
    B.draw(c, [B.item('clinic', pos=base, rot=(0, tilt, yaw), scale=k, p=p, col=QUIET if quiet else None, dim=.8 if quiet else 1., hide=('sign',), pc={} if quiet else dict(window=WH, door=WH, frame=WH, bars=WH))], w=15 if quiet else 20, key=('h', round(float(base[0]), 3), quiet)); u = ease((p - .62) / .38)
    if quiet or u < .02: return
    R = B.mat(base, (0, tilt, yaw), k); r, b = CROSS_R * u, CROSS_R * .34 * u; P = A([(x, CROSS_Y, CROSS_Z + z) for x, z in ((-b, -r), (b, -r), (b, -b), (r, -b), (r, b), (b, b), (b, r), (-b, r), (-b, b), (-r, b), (-r, -b), (-b, -b))]); c.fill(c.px(P @ R[:, :3].T + R[:, 3]), GRN)
def steam(c, p, T, a):
    """something is cooking"""
    for i in range(3):
        u = np.linspace(0, 1, 14); ph = (T * .55 + i / 3) % 1; z = [p + A((.20 * (i - 1) + .13 * math.sin(6.5 * v + T * 3 + i * 2) * (.3 + v)), 0, .12 + (ph * .16 + v * .42)) for v in u]; c.path(z, mix(CARD, WH, .75 * a * math.sin(math.pi * ph) ** .5), 9, seed=600 + i)
def giant(c, T):
    k = C.take('ci_giant'); X = k.at(T); wr = k.ch('wr', T); G = k.G; S = k.S; q = k.draw(c, w=16, wire=False, tag=None, tie=GRN); O, R = q['neck'], q['axes']; a = math.atan2(R[0, 2], R[2, 2]); more = T - tMore
    x1, x2 = ease((T - tOne + .02) / .20), ease((T - tTwo + .02) / .20); lk = (-.7 if tOne - .1 < T < tTwo - .12 or tSmile[1] + .1 < T < tMore - .3 else .7 if tTwo - .1 < T < tTwo + .5 else .25, .9 if T > tMore - .25 else .15 if T < tTwo + .5 else -.7)
    if more > -.22:                                                          # the next one draws itself on top of its head: not finished yet, and it steams
        x3 = ease((more + .22) / .30); h = O + R @ A(0, -.05, 1.04) * S + A(0, 0, .14 * abs(math.sin(9 * max(0, more))) * math.exp(-6 * max(0, more))); house(c, h, .29 * (.6 + .4 * x3), .35, p=x3, quiet=True, tilt=.05 * math.sin(4 * T) * (more > .2)); more > 0 and steam(c, h + A(.16, -.1, 1.10), T, ease((T - tBoil + .25) / .4))
    old_head(c, O + R @ A(0, -.05, .56) * S, .47 * S, 0, a, look=lk, lid=1. if (T * .8) % 1 < .05 else 0., w=16)
    for g, x, yw, sd in ((0, x1, .38, -1), (1, x2, -.38, 1)):
        if x > .01: house(c, wr[g] + A(0, -.05, .16 * S), .50 * (.6 + .4 * x), yw, p=x)
@cut(tOwn, tSmile[0])
@flow.shutter(3)
def two_clinics(c, T): giant(c, T)
@cut(tSmile[1], V.R['len'] + .1)
def on_the_boil(c, T): giant(c, T)
