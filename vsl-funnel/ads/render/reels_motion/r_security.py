"""You want my f*cking security? A banker protects himself: helmet, vest, armbands, ring, then a second vest over everything, until he is a ball as big as the garage and out of the ball comes one mitten with a form: YOUR HOUSE.
Against him stands a deal that needs none of it. He looks at the bricks, the air goes out, and what is left is a small friendly man in gloves three sizes too big.
Rubber and air: ../lab/inflate.py, baked by ../longform/sims/inflate_security.py (python3 inflate_security.py [name])."""
import math, os, sys
import cv2, numpy as np
import vert as V, motion as M, flow, type_ink as ti, inflate as I
from motion import *
from vert import at, end, cam
from motion import F
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float); pi = math.pi; sn, cs = math.sin, math.cos
sys.path.insert(0, V.HERE + '/../longform/sims'); from inflate_security import HEAD, HELM, K, GROUND, beats
R = V.R; tEnd = R['len']; GREY = (150, 156, 158); DIM = (96, 101, 104)
# ---------------------------------------------------------------- the cut: the silence after his big line belongs to the joke
HELD = (1455, 30)                                                           # this real frame of him, mouth shut, eyes on the banker, stays for so many frames
def recut():
    """the half second between 'security?' and 'And by the way' comes back in, and his stare is held. Every picture is a real frame of him"""
    R_ = V.R; h = R_['_h']; words = R_['words']; seg_ = R_['seg']; S, W_ = [], []; j = next(j for j, (n0, fa, fb, i) in enumerate(seg_) if fa <= 1440 < fb); hf, hn = HELD
    for q, (n0, fa, fb, i) in enumerate(seg_):
        if q == j: S += [(fa, hf + 1, i, n0, fa, 0)] + [(hf, hf + 1, i, None, 0, 1)] * hn
        elif q == j + 1: S.append((hf + 1, fb, i, n0, fa, 1))
        else: S.append((fa, fb, i, n0, fa, 0))
    fr, cl_, sg, hx, md = [], [], [], [], []
    for fa, fb, i, n0, f0, same in S:
        n = len(fr); v = h[fa:fb, 0]; kn = np.hanning(49); w = np.convolve(np.pad(v, 24, 'edge'), kn / kn.sum(), 'valid'); m_ = m_ if same else float(np.median(h[fa:fb, 0])); sg.append((n, fa, fb, i))          # (one take: the framing does not jump)
        fr += range(fa, fb); cl_ += [len(sg) - 1] * (fb - fa); hx += list(w); md += [m_] * (fb - fa)
        if n0 is not None:
            a, b = n0 / F, next(n1 + fb1 - fa1 for n1, fa1, fb1, _ in seg_ if n1 == n0) / F; W_ += [(x[0] - a + (n + f0 - fa) / F, x[1] - a + (n + f0 - fa) / F, x[2]) for x in words if a - .02 <= x[0] < b - .02]
    fr = np.array(fr); R_.update(fr=fr, cl=np.array(cl_), seg=sg, words=W_, n=len(fr), len=len(fr) / F, hx=np.array(hx), md=np.array(md), top=h[fr, 1])
F_OF = lambda f: float(np.nonzero(V.R['fr'] == f)[0][0]) / F                 # source frame -> reel second
recut(); tEnd = V.R['len']; HOLD = (F_OF(HELD[0]) + 1 / F, F_OF(HELD[0]) + (HELD[1] + 1) / F)
_snd = V.sound
def sound(a=0, b=None):
    """his voice in one piece, and under the held stare the quiet of the same garage, not a stutter"""
    import wave; w = wave.open(V.LF + '/final.wav'); sr, ch = w.getframerate(), w.getnchannels(); raw = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); fr = V.R['fr']; n = V.R['n']; out_ = np.zeros((round(n / F * sr), ch), np.float32); i = 0; g = np.random.default_rng(3); p = lambda f: round(f / F * sr); r = round(.012 * sr)
    while i < n:                                                             # runs of frames that follow each other
        j = i + 1
        while j < n and fr[j] == fr[j - 1] + 1: j += 1
        a0, a1 = round(i / F * sr), round(j / F * sr)
        if j - i > 1: s0 = p(fr[i]); e0 = max(0, s0 - r); q = raw[e0:e0 + a1 - a0 + 2 * r].copy(); rm = np.sin(np.linspace(0, pi / 2, 2 * r))[:, None]; q[:2 * r] *= rm; q[-2 * r:] *= rm[::-1]; b0 = a0 - (s0 - e0); t0 = max(0, -b0); q = q[t0:]; b0 = max(0, b0); q = q[:len(out_) - b0]; out_[b0:b0 + len(q)] += q; i = j; continue
        while j < n and fr[j] == fr[i]: j += 1
        a1 = round(j / F * sr); s0 = p(fr[i] - 5); quiet = raw[s0:s0 + round(.16 * sr)]; k = len(quiet); wn = np.hanning(k)[:, None]; z = np.zeros((a1 - a0 + 2 * k, ch), np.float32); e = np.zeros((len(z), 1), np.float32)
        for q0 in range(0, len(z) - k, k // 3): z[q0:q0 + k] += np.roll(quiet, int(g.integers(k)), 0) * (1 if g.random() < .5 else -1) * wn; e[q0:q0 + k] += wn ** 2
        z = (z / np.sqrt(np.maximum(e, .05)))[k - r:k + a1 - a0 + r]; rm = np.sin(np.linspace(0, pi / 2, 2 * r))[:, None]; z[:2 * r] *= rm; z[-2 * r:] *= rm[::-1]; out_[a0 - r:a0 - r + len(z)] += z; i = j
    b = n if b is None else b; return out_[round(a / F * sr):round(b / F * sr)].clip(-32768, 32767).astype(np.int16), sr
V.sound = sound
# ---------------------------------------------------------------- the source is a finished edit: two titles are burned into it (method and measurements: r_uniform.py)
# A dark glass plate with a thin rim and a wide soft shadow, its shape known to the pixel: seen = picture x keep + add. Solved before anything else sees the frame; only what lies under the letters is filled from right next to it
import matte as SRC; from PIL import Image as _I, ImageDraw as _D
PLATE = [(1000, 1092, 813, 1630, 341), (1100, 1472, 1297, 1442, 529)]           # source frames, width, top, height; the left edge stands at 150
GLASS, RIM, SHADE = (.222, np.float32((13.9, 11.7, 10.75))), (.8187, np.float32((47.1, 46.2, 46.0))), (.619, 37.7, 17)      # keep, add; shadow: strength, softness, how much lower. Measured over 99 frames, and against the frames just before it came
_ti = {}; _raw = SRC.reader; full = lambda r: np.frombuffer(r.stdout.read(SRC.W * SRC.H * 3), np.uint8).reshape(SRC.H, SRC.W, 3)
def plate(j, dy, q, pad=24, far=116):
    """at this picture size: where the plate is, its rim, its glass, its shadow"""
    if (j, dy, q) not in _ti:
        w, top_, h = PLATE[j][2:]; M_ = []
        for o in ({'outline': 255, 'width': 3}, {'fill': 255}): i = _I.new('L', (w + 2 * pad, h + 2 * pad)); _D.Draw(i).rounded_rectangle([pad, pad, pad + w - 1, pad + h - 1], radius=34, **o); M_.append(np.array(i) > 0)
        x0, y0 = 150 - pad, top_ - pad + dy; k = (round(x0 * q), round(y0 * q), round((x0 + w + 2 * pad) * q), round((y0 + h + 2 * pad) * q)); r = lambda m: m.astype(np.float32) if q == 1 else cv2.resize(m.astype(np.float32), (k[2] - k[0], k[3] - k[1]), interpolation=cv2.INTER_AREA)
        rim, inn = M_[0], M_[1] & ~M_[0]; R1, G1 = r(rim), r(inn); all_ = np.float32(R1 + G1 > .5); K = lambda v: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(1, round(v * q)) + 1,) * 2); ero = lambda v: cv2.erode(np.float32(G1 > .98), K(v)); dil = lambda v: cv2.dilate(all_, K(v))
        # how far a pixel can be trusted near the rim: the video codec smeared it over a few rows, and inside the glass that is multiplied by five
        sure = 1 - .6 * (dil(2) - all_) - .75 * (R1 > .02) - .99 * np.maximum(0, np.float32(G1 > .02) - ero(4)) - .8 * np.maximum(0, ero(4) - ero(8)); edge = cv2.GaussianBlur(np.float32((dil(3) - ero(9)) > 0), (0, 0), max(.4, 1.6 * q)).clip(0, 1)
        X0, Y0 = round((150 - far) * q), round((top_ + dy - far) * q); X1, Y1 = round((150 + w + far) * q), round((top_ + h + dy + far) * q); P_ = np.vectorize(lambda v: .5 * (1 + math.erf(v / math.sqrt(2)))); A_, sg, oy = SHADE; bx, by = (P_((c / q - a) / sg) - P_((c / q - b) / sg) for c, a, b in ((np.arange(X0, X1) + .5, 150, 150 + w), (np.arange(Y0, Y1) + .5, top_ + dy + oy, top_ + h + dy + oy))); sh = np.float32(A_ * by[:, None] * bx[None])[..., None]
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
    for j, (a, b, *_) in enumerate(PLATE):
        if not a <= f < b: continue
        if 'z' not in _ti: p = V.LF + '/sims/if_titles.npz'; _ti['z'] = dict(np.load(p)) if os.path.exists(p) else {}
        if f's{j}' not in _ti['z'] or (s := float(_ti['z'][f's{j}'][f - a])) <= 0: continue
        q = im.shape[1] / 3840; (X0, Y0, X1, Y1), R_, G, sure, edge, solid, ins, out, near, (x0, y0, x1, y1), sh = plate(j, int(_ti['z'][f'y{j}'][f - a]), q); sg = lambda v: max(.4, v * q); B = lambda v, g: cv2.GaussianBlur(v, (0, 0), g); nb = lambda v, w, g: B(v * w, g) / np.maximum(B(w[..., 0], g), 1e-3)[..., None]
        raw_ = im[y0:y1, x0:x1].astype(np.float32); un = raw_ / (1 - s * sh); i_ = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); r = raw_[i_]; S_ = 1 - sh[i_]; add = s * (G * GLASS[1] + R_ * RIM[1]); keep = 1 - s + s * S_ * (1 - G - R_ + G * GLASS[0] + R_ * RIM[0]); o = (r - add) / keep
        # the letters: brighter than anything can be behind this glass. While they are only fading in: their known shape, where it stands in that frame
        k = np.uint8((((r - s * GLASS[1]).max(2) > (1 - s + s * .19) * 255 + 6)) * solid); k = cv2.dilate(k, np.ones((2 * max(1, round(6 * q)) + 1,) * 2, np.uint8))
        if f'l{j}' in _ti['z']: k = np.maximum(k, np.uint8(cv2.resize(cv2.dilate(_ti['z'][f'l{j}'], np.ones((9, 9), np.uint8)), (r.shape[1], r.shape[0]), interpolation=cv2.INTER_AREA) > 40) * np.uint8(solid > 0))          # all letters, also while they are only fading in
        free = (1 - k.astype(np.float32))[..., None]
        # what is left of a step between inside and outside goes near the rim (the glass was frosted, so there the outside had bled in); the rim itself is knitted together from both sides
        z = max(1, round(8 * q)); sz = (max(4, r.shape[1] // z), max(4, r.shape[0] // z)); mean = lambda m: (cv2.resize(o * m[..., None], sz, interpolation=cv2.INTER_AREA), cv2.resize(m, sz, interpolation=cv2.INTER_AREA)); I, O = (tuple(B(v, 1.6) for v in mean(m)) for m in (ins * free[..., 0], out)); w = np.minimum(I[1], O[1]); d = O[0] / np.maximum(O[1], 1e-4)[..., None] - I[0] / np.maximum(I[1], 1e-4)[..., None]
        loc = B(d.clip(-60, 60) * w[..., None], 2.) / np.maximum(B(w, 2.), 1e-3)[..., None]; o = o + cv2.resize(loc, (r.shape[1], r.shape[0]), interpolation=cv2.INTER_LINEAR) * near * G
        # nothing sharp to lose behind frosted glass, and the grain of the division goes. In the dark parts the codec kept hardly any colour: what it did keep is noise times ten, so only strong colour counts there
        Y_ = (o @ np.float32((.114, .587, .299)))[..., None]; C_ = nb(o - Y_, free, sg(24)); Y_ = (B(Y_ * free, sg(3.2)) / np.maximum(B(free[..., 0], sg(3.2)), 1e-3))[..., None]; tau = 1.6 / keep * np.clip((95 - Y_) / 45, 0, 1); C_ = C_ * np.maximum(0, 1 - tau / np.maximum(np.abs(C_).max(2, keepdims=True), 1e-3)); o = o + (Y_ + C_ - o) * G * free
        o = knit(o, free); un[i_] = o + (nb(o, sure, sg(3.4)) - o) * edge; im = im.copy(); im[y0:y1, x0:x1] = (un + .5).clip(0, 255).astype(np.uint8)
    return im
class reader:
    """the source without the titles, for the cut-out and the final picture"""
    def __init__(s, a, n): s.r, s.f, s.stdout = _raw(a, n), a, s
    def read(s, n): q = s.r.stdout.read(n); s.f += 1; return patch(np.frombuffer(q, np.uint8).reshape(SRC.H, SRC.W, 3), s.f - 1).tobytes() if len(q) == SRC.W * SRC.H * 3 and any(a <= s.f - 1 < b for a, b, *_ in PLATE) else q
    def wait(s): return s.r.wait()
SRC.reader = reader
def fit_titles():
    """once: where the plate stands and how far it has faded in, in every single frame -> $LF/sims/if_titles.npz"""
    o = {}
    for j, (a, b, w, top_, h_) in enumerate(PLATE):
        rd = _raw(a, b - a); S, Y = np.zeros(b - a), np.zeros(b - a, int)
        for i in range(b - a):
            q = full(rd); g = q[top_ - 30:top_ + 70, 200:900].astype(np.float32).mean(2); d = np.abs(np.diff(g, axis=0)).mean(1); k = int(np.argmax(d[:-3] + d[3:]))
            if d[k] + d[k + 3] < 12: continue
            Y[i] = k - 29; (x0, y0, x1, y1), sh = plate(j, int(Y[i]), 1.)[-2:]; r = q[y0:y1, x0:x1].astype(np.float32); t, n = top_ + Y[i] - y0, top_ + h_ + Y[i] - y0; m = lambda p, u, v: np.array([p[u:v, x:x + 24].mean((0, 1)) for x in range(170, w, 24)]); P_ = [[(m(r, *z), m(1 - sh, *z)) for z in Z] for Z in (((t + 6, t + 14), (t - 10, t - 3), (t, t + 3)), ((n - 14, n - 6), (n + 3, n + 10), (n - 3, n)))]
            def off(s_): return np.median(np.concatenate([np.abs(y - (O_ / (1 - s_ + s_ * So) * (1 - s_ + s_ * kp * Sy) + s_ * c)).ravel() for (I_, Si), (O_, So), (B_, Sb) in P_ for y, Sy, (kp, c) in ((I_, Si, GLASS), (B_, Sb, RIM))]))
            z = np.linspace(.02, 1, 197); S[i] = z[int(np.argmin([off(v) for v in z]))]
            if i == (1050, 1430)[j] - a: o[f'l{j}'] = cv2.copyMakeBorder(cv2.dilate(np.uint8(q[top_ + 10:top_ + h_ - 10, 160:140 + w].max(2) > 70) * 255, np.ones((5, 5), np.uint8)), 34, 34, 34, 34, cv2.BORDER_CONSTANT)
        rd.wait(); on = np.nonzero(S)[0]; print('title', j, [(a + int(i), int(Y[i]), round(float(S[i]), 3)) for i in on[:16]]); S[on[Y[on] == 0]] = 1.; o[f's{j}'], o[f'y{j}'] = S.clip(0, 1), Y
    np.savez_compressed(V.LF + '/sims/if_titles.npz', **o)
def fit_fade():
    """once, after fit_titles: how far each title has gone while it fades out, read off its own white letters"""
    p = V.LF + '/sims/if_titles.npz'; o = dict(np.load(p))
    for j, (a, b, w, top_, h_) in enumerate(PLATE):
        ref = (1050, 1430)[j]; box = (slice(top_, top_ + h_), slice(150, 150 + w)); rd = _raw(ref, 1); q = full(rd)[box].astype(np.float32); rd.wait(); core = cv2.erode(np.uint8(q.min(2) > 232), np.ones((3, 3), np.uint8)) > 0; f0 = (1066, 1452)[j]; rd = _raw(f0, b - f0); v = []
        for i in range(b - f0): q = full(rd)[box].astype(np.float32).min(2); r = q[core]; g = cv2.dilate(np.uint8(core), np.ones((25, 25), np.uint8)) - cv2.dilate(np.uint8(core), np.ones((13, 13), np.uint8)); u = np.median(q[g > 0]); v.append((float(np.median(r)), float(u)))
        rd.wait(); v = np.array(v); s_ = np.clip((v[:, 0] - v[:, 1]) / (v[0, 0] - v[0, 1]), 0, 1); s_ = np.where(s_ > .97, 1, np.where(s_ < .05, 0, s_)); k = np.nonzero(s_ == 0)[0]; k.size and s_.__setitem__(slice(k[0], None), 0); o[f's{j}'][f0 - a:] = s_; print('fade', j, [(f0 + i, round(float(x), 2)) for i, x in enumerate(s_) if x < 1][:14])
    np.savez_compressed(p, **o)
_frame = V.frame
def frame(im, m, T, K_): return _frame(im if im.shape[1] == SRC.W else patch(im, V.srcf(T)), m, T, K_)
V.frame = frame
# ---------------------------------------------------------------- stage units -> the picture (1 unit = 200 px, middle of the frame = 0)
class Stage:
    """where the drawn stage sits in the picture at this moment"""
    def __init__(s, x=0., z=0., k=1., turn=0.): s.o, s.k, s.c, s.s = A(x, z), k, cs(turn), sn(turn)
    def __call__(s, P): P = np.asarray(P, float).reshape(-1, 2) * s.k; return np.c_[1080 + 200 * (s.o[0] + s.c * P[:, 0] - s.s * P[:, 1]), 1920 - 200 * (s.o[1] + s.s * P[:, 0] + s.c * P[:, 1])]
def line(c, q, w=15., col=WH, seed=0, p=1., p0=0., boil=1.): q = np.asarray(q, float); len(q) > 1 and ti.stroke(c, q, np.broadcast_to(np.asarray(w, float), (len(q),)).copy(), col, p, p0, seed, boil)
def curve(P, n=8):
    """a smooth line through a few points"""
    P = np.asarray(P, float); q = np.r_[2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]; u = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * u + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * u ** 2 + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * u ** 3) for i in range(1, len(q) - 2)]; return np.r_[np.concatenate(o), P[-1:]]
def closed(q): return np.r_[q, q[:1]]
def inside(q, d):
    """a closed line moved inwards by d pixels (q anticlockwise in stage units = clockwise on the screen)"""
    t = np.roll(q, -2, 0) - np.roll(q, 2, 0); n = np.c_[t[:, 1], -t[:, 0]] / (np.hypot(*t.T)[:, None] + 1e-6); s = np.sign(((q.mean(0) - q) * n).sum(1).mean()); return q + n * s * np.asarray(d, float).reshape(-1, 1)
# ---------------------------------------------------------------- rubber
PARTS = ('crown', 'hoodL', 'hoodR', 'bellyL', 'bellyR', 'bellyC', 'sleeveL', 'sleeveR')
def rubber(c, S, P, pr, seed, w=17., tight=1., col=WH, seams=(), dark=CARD, mod=None, bag=None):
    """one cushion: dark skin, a firm outline, the welded seam where nothing touches it, one glint if it is tight, creases if it is not. Details follow its size"""
    P0 = P; P = I.round_(square(P, *bag) if bag else P); q = S(P); q = mod(q) if mod else q; n = len(q); pr = np.interp(np.arange(n) / 3, np.arange(len(pr) + 1), np.r_[pr, pr[:1]]); u_ = float(np.clip(math.sqrt(abs(I.area(q))) / 640, .16, 1.)); w = w * (.62 + .38 * u_) if u_ < 1 else w
    u_ > .3 and c.fx.append(('rubber', q, 1.)); bag and bag[1] in VALVE and u_ > .44 and tight > .3 and valve(c, S, P, bag[0], bag[1], seed + 90, mod, min(1., .2 + 3 * (u_ - .44))); c.fill(q, dark); free = pr < 2e-4; j = int(np.argmax(np.convolve(np.r_[pr, pr, pr], np.ones(9), 'same')[n:2 * n])); m_ = q.mean(0)
    for k_, (a, b) in enumerate(seams):                                      # quilting: a seam runs over the round front
        a, b = q[a * 3 % n], q[b * 3 % n]; d = b - a; l = math.hypot(*d); sag = A(-d[1], d[0]) / (l + 1e-6) * l * .10 * (1 if d[0] > 0 or abs(d[0]) < abs(d[1]) else -1); u = np.linspace(.03, .97, 14)[:, None]; line(c, a + d * u + sag * 4 * u * (1 - u) * (1 if abs(d[0]) > abs(d[1]) else np.sign((a + b)[0] / 2 - m_[0]) * -1), 8 * (.55 + .45 * u_) + 2, DIM if u_ > .5 else GREY, seed + 20 + k_, boil=.5)
    q_ = np.roll(q, -j, 0); f_ = np.roll(free, -j); line(c, closed(q_), w, col, seed)
    if bag: stitched(c, S, P0, P, q_, u_, tight, bag, seed, mod)
    elif tight > .3 and u_ > .45:                                            # the longest stretch that touches nothing
        best = (0, 0); i = 0
        while i < n:
            if f_[i]:
                e = i
                while e < n and f_[e]: e += 1
                best = max(best, (e - i, i)); i = e
            else: i += 1
        m, i0 = best
        if m > 30: g = int(m * .10); idx = np.arange(i0 + g, i0 + m - g); z = inside(q_, 46 * u_)[idx]; u = np.linspace(0, 1, len(z)); line(c, z, 7.5 * np.clip(np.minimum(u, 1 - u) * 9, .25, 1), DIM, seed + 50, boil=.5)
    if tight < .75 and u_ > .3:                                              # the air is going: creases that belong to the skin, not to the frame
        for k_ in range(9): i = int((k_ + .5) * n / 9 + 5 * math.sin(k_ * 2.4)) % n; z = np.stack([inside(q, d)[i] for d in np.linspace(2, (60 + 90 * ((k_ * 5) % 3) / 2) * (1 - tight) * u_, 5)]); z = z + np.linspace(0, 1, 5)[:, None] ** 2 * A(10 * math.sin(k_), 14) * (1 - tight); line(c, z, np.linspace(10, 3, 5), GREY, seed + 30 + k_, boil=.4)
    if tight > .5:                                                           # the glint: always up on the left, it does not turn with the rubber
        t = (q - m_) @ A(-.55, -.84); i = int(np.argmax(t)); z = inside(q, (100 if u_ > .45 else 74) * u_); h_ = 9 if u_ > .45 else 7; idx = (i + np.arange(-h_, h_ + 1)) % n; dirc = 1 if z[idx[-1], 0] > z[idx[0], 0] else -1; z = z[idx[::dirc]]; l = float(np.hypot(*np.diff(z, axis=0).T).sum()); m = int(len(z) * .66); o_ = q[idx[::dirc]]; lo = float(np.hypot(*np.diff(o_, axis=0).T).sum()); t0 = z[2] - z[0]; t1 = z[-1] - z[-3]; turn_ = abs(math.atan2(t0[0] * t1[1] - t0[1] * t1[0], float(t0 @ t1)))
        if l > 24 and l > .55 * lo and turn_ < 1.25: u = np.linspace(0, 1, m); line(c, z[:m], max(6, 15 * u_) * np.sin(pi * np.clip(u * .94 + .03, .08, .94)) ** .5, WH, seed + 60, boil=.6); u_ > .3 and line(c, z[m + 2:m + 5], max(5, 13 * u_), WH, seed + 61, boil=.6)
# what an air cushion has and a petal has not: welded corners, a stitched seam, a valve with its cap, a strap, a word printed on it. Everything is laid out once on the skin as it lies at REF, from there on the rubber carries it
REF = dict(if_s1=0., if_s2=.6, if_s4=(lambda b: b['s5'] - b['s4'] - .05)(beats()), if_s5=.05, if_s6=.1, if_s8=99.)
LEFT = dict(if_s2={'sleeveL': -2.62})                                       # what stands in front of a cushion there (the man and his dog): the word begins next to it
PRINT = dict(crown=('SECURITY', 3.5, .10, 0., .05), sleeveL=('GUARANTEE', 3.3, .02, .05, .05), hoodR=('PROPERTY', 2.9, -.02, .10, .06))        # word, widest, how much above the middle (of the height), lean, bow
VALVE = dict(hoodL=.42, hoodR=.60, bellyL=.40, bellyR=.60); STRAP = dict(hoodL=-.10, bellyC=.30)            # where on the outline, seen from the face (.5 = straight out); where along the way out
_BR, _TX = {}, {}; INK = [1.]                                               # INK: the words leave when the picture goes close to his face
def row(P, z, lo=-5.25, hi=5.25):
    """from where to where a cushion reaches at height z, inside the picture"""
    x0, z0 = P.T; x1, z1 = np.roll(P, -1, 0).T; j = (z0 > z) != (z1 > z)
    if not j.any(): return 0., 0.
    x = x0[j] + (z - z0[j]) / (z1[j] - z0[j]) * (x1[j] - x0[j]); return max(lo, x.min()), min(hi, x.max())
def laid(k, n):
    """a cushion at REF: outline, middle, the way out from his face, corners, and where the word goes"""
    if (k.name, n) in _BR: return _BR[k.name, n]
    t = min(REF[k.name], k.len); q = k.at(t); P = q[n]; m = P.mean(0); o = m - q['head'].mean(0); o = o / np.hypot(*o); s_ = A(-o[1], o[0]); L = (P - m) @ np.c_[o, s_]; L = L / np.abs(L).max(0); e = np.abs(np.sin(2 * np.arctan2(L[:, 1], L[:, 0]))) ** 4 * (L[:, 0] > 0); d = dict(P=P, m=m, o=o, s=s_, corner=e, L=L)
    if n in PRINT:
        tx, w, up, lean, bow = PRINT[n]; T_ = _TX.setdefault(tx, ti.Text(tx, 1., .05)); z = m[1] + up * np.ptp(P[:, 1]); h = .30; lo = LEFT.get(k.name, {}).get(n, -5.25); a = [row(P, z + v, lo) for v in (-h, 0, h)]; x0, x1 = max(v[0] for v in a), min(v[1] for v in a); w = min(w, x1 - x0 - .68); d.update(word=T_, w=w, at=A((x0 + x1) / 2, z), lean=lean, bow=bow)
    _BR[k.name, n] = d; return d
def carried(k, n, P, t):
    """a place on the skin at REF -> where it is now. A cushion may roll between its neighbours; what is printed on it leans no more than a word can and still be read"""
    d = laid(k, n); A_, b, a = I.rigid(d['P'], P); h = (lambda x: I.rigid(HEAD, x['head'])[2]); r = a - h(k.at(t)) + h(k.at(min(REF[k.name], k.len))); r = (r + pi) % (2 * pi) - pi; r = .30 * math.tanh(r / .30) - r; A_ = A([(cs(r), -sn(r)), (sn(r), cs(r))]) @ A_; t = P.mean(0) - A_ @ d['m']; return lambda X: np.asarray(X, float).reshape(-1, 2) @ A_.T + t
def square(P, k, n, t):
    """where nothing presses on it a cushion shows its welded corners. The bake stays as it is"""
    i = t * F; a, b = int(max(0, i - 7)), int(min(len(k.P), i + 8)); u, v = k.n[n][:2]; fr = np.float64(k.P[a:b, u:v] < 2e-4).mean(0) if b > a else np.zeros(len(P)); h = np.hanning(15); h /= h.sum(); fr = np.convolve(np.r_[fr[-7:], fr, fr[:7]], h, 'valid'); d = laid(k, n); m = P.mean(0); Q = m + (P - m) * (1 + .17 * d['corner'] * fr)[:, None]; lim = lambda j, g, w: np.minimum(g * Q[:, j], np.maximum(g * P[:, j], w)) * g
    Q[:, 1] = lim(1, 1, 6.45); Q[:, 0] = lim(0, -1, 5.33); return Q
def printed(c, S, P, k, n, t, a_=1., mod=None):
    """a word in the marker's hand, printed on the skin: it goes wherever the rubber goes, and is squeezed when the skin is"""
    if INK[0] < .02: return
    d = laid(k, n); T_ = d['word']; g = d['w'] / T_.w; f = carried(k, n, P, t); co, si = cs(d['lean']), sn(d['lean']); c0 = f(d['at'])[0]; dx = f(d['at'] + (.5, 0))[0] - f(d['at'] - (.5, 0))[0]; sz = math.sqrt(abs(np.linalg.det(np.stack([dx, f(d['at'] + (0, .5))[0] - f(d['at'] - (0, .5))[0]])))); a = row(P, c0[1], -5.4, 5.4); fit = 1.
    if abs(dx[0]) > .8 * math.hypot(*dx) and a[1] > a[0]: r = d['w'] / 2 * abs(dx[0]); fit = min(1., max(.2, (min(a[1] - c0[0], c0[0] - a[0]) - .20) / r))
    ink = a_ * INK[0] * float(np.clip((fit - .72) / .16, 0, 1)); col = tuple(int(v * ink + w * (1 - ink)) for v, w in zip(WH, CARD))
    if d['w'] * sz * fit < .75 or ink < .02: return
    for l in T_.L:
        for j, (X, pw) in enumerate(l['S']): u = (X[:, 0] - T_.w / 2) * g; v = (X[:, 1] - .5) * g - d['bow'] * u * u; q = S(f(d['at'] + np.c_[(u * co - v * si) * fit, u * si + v * co])); q = mod(q) if mod else q; ti.stroke(c, q, pw * g * sz * (.45 + .55 * fit) * 200 * S.k, col, 1., 0., 5000 + 7 * l['i'] + j, .5)
def valve(c, S, Q, k, n, seed, mod=None, big=1.):
    """a rubber valve with its cap, standing on the outline"""
    d = laid(k, n); a = np.arctan2(d['L'][:, 1], d['L'][:, 0]); i = int(np.argmin(np.abs(a - (.5 - VALVE[n]) * pi))) * len(Q) // len(d['P']); w = 6; big *= cl((5.33 - abs(Q[i, 0]) - .05) / .45)              # no room for it at the edge of the picture
    if big < .1: return
    p, r = Q[(i - w) % len(Q)], Q[(i + w) % len(Q)]; x = (r - p) / np.hypot(*(r - p)); y = A(x[1], -x[0]); o = Q[i]; y = y if (o - Q.mean(0)) @ y > 0 else -y; f = lambda X: (lambda z: mod(z) if mod else z)(S(o + A(X) * big @ np.stack([x, y])))
    for j, e in enumerate(([(-.17, -.06), (-.15, .22), (.15, .22), (.17, -.06)], [(-.27, .22), (-.27, .46), (-.20, .52), (.20, .52), (.27, .46), (.27, .22), (-.27, .22)])): z = f(e); c.fill(z, CARD); line(c, z, 12 * S.k ** .5, WH, seed + j, boil=.5)
def strap(c, S, Q, k, n, P, t, seed, mod=None):
    """webbing with a buckle, right across a cushion: it holds the whole parcel together"""
    d = laid(k, n); f = carried(k, n, P, t); h = STRAP[n] * np.abs((d['P'] - d['m']) @ d['o']).max(); g = np.linspace(-6, 6, 241); q_ = np.float32(Q); X = f(d['m'] + d['o'] * h + d['s'] * g[:, None]); in_ = np.array([cv2.pointPolygonTest(q_, (float(x), float(z)), True) > .02 for x, z in X]); j = np.nonzero(in_)[0]
    if len(j) < 12: return
    a, b = g[j[0]], g[j[-1]]; u = np.linspace(-1, 1, 24); m = (a + b) / 2; l = (b - a) / 2; F2 = lambda y, x: (lambda z: mod(z) if mod else z)(S(f(d['m'] + d['o'] * (h + np.asarray(y)[:, None] + .16 * (1 - (np.asarray(x) / l)[:, None] ** 2)) + d['s'] * (m + np.asarray(x))[:, None]))); e = [F2(np.full(24, v), u * l) for v in (-.15, .15)]; c.fill(np.r_[e[0], e[1][::-1]], CARD); [line(c, z, 9 * S.k ** .5, WH, seed + i, boil=.5) for i, z in enumerate(e)]
    r = F2([-.28, .28, .28, -.28, -.28], [-.40, -.40, .40, .40, -.40]); c.fill(r, CARD); line(c, r, 12 * S.k ** .5, WH, seed + 3, boil=.5); [line(c, F2([v, v], [-.16, .40]), 8 * S.k ** .5, WH, seed + 5 + i, boil=.5) for i, v in enumerate((-.10, .10))]; line(c, F2([-.28, .28], [-.16, -.16]), 8 * S.k ** .5, WH, seed + 8, boil=.5)
def stitched(c, S, P, Q, q, u_, tight, bag, seed, mod):
    """P the skin in the bake, Q with its corners, q the same on the picture"""
    k, n, t = bag
    if u_ < .42 or tight < .3: return
    z = closed(inside(q, 40 * u_)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(z, axis=0).T))]; m = max(8, round(L[-1] / (62 * S.k ** .5)))
    for i in range(m): a = np.linspace((i + .22) / m, (i + .78) / m, 4) * L[-1]; line(c, np.c_[np.interp(a, L, z[:, 0]), np.interp(a, L, z[:, 1])], 7, GREY, seed + 50, boil=0.)
    INK[0] > .02 and u_ > .5 and n in STRAP and strap(c, S, Q, k, n, P, t, seed + 70, mod); n in PRINT and printed(c, S, P, k, n, t, cl((u_ - .44) / .12), mod)
def affine(P, Q): A_, t, a = I.rigid(P, Q); return lambda X: np.asarray(X, float).reshape(-1, 2) @ A_.T + t
def turned(P, Q):
    """only place and turn, no squash"""
    P, Q = np.asarray(P), np.asarray(Q); _, _, a = I.rigid(P, Q); m, o = Q.mean(0), P.mean(0); co, si = cs(a), sn(a); return lambda X: (np.asarray(X, float).reshape(-1, 2) - o) @ A([(co, si), (-si, co)]) + m
def ell(x, z, a, b, n=26, t0=90.): t = np.radians(t0) + np.linspace(0, 2 * pi, n, endpoint=False); return np.c_[x + a * np.cos(t), z + b * np.sin(t)]
def head(c, S, q, st, seed=900):
    """his face: two eyes, two brows, a nose, a mouth; the helmet; a visor that fogs up. q = bodies of a bake, st = what he feels: gaze (x, z), lid, brow (height, worry), smile, open, wide, visor 0 down .. 1 up, fog"""
    st = dict(gaze=(0, 0), lid=0., brow=(0., 0.), smile=.4, open=0., wide=1., visor=None, fog=0., wipe=0., puff=0., helmet=True) | st; F_ = affine(HEAD, q['head']); H = turned(HELM, q['helmet']) if 'helmet' in q else F_; f = lambda X: S(F_(A(X) * K)); h = lambda X: S(H(A(X) * K)); k = S.k; w = 14 * k
    sq = np.linalg.svd(np.stack([F_((1, 0))[0] - F_((0, 0))[0], F_((0, 1))[0] - F_((0, 0))[0]]))[1][1]
    P = S(I.round_(q['head'])); c.fill(P, CARD); line(c, closed(np.roll(P, 60, 0)), 14 * k, WH, seed)
    gx, gz = st['gaze']; yw = .05 * st.get('yaw', 0.); f1 = f; f = lambda X: f1(A(X).reshape(-1, 2) + (yw, 0))
    for g in (-1, 1):                                                        # eyes: white, with the lid as a straight edge
        x0, z0, a, b = g * .215, -.02, .125, .155; top = z0 + b - 2 * b * min(1., st['lid'] + (.0 if not st['puff'] else .3 * st['puff'])); e = ell(x0, z0, a, b); e[:, 1] = np.minimum(e[:, 1], top + .02 * np.cos((e[:, 0] - x0) / a * 1.4))
        if st['lid'] < .86: c.fill(f(e), WH); p = ell(x0 + gx * .055, z0 + gz * .065, .062, .074, 18); p[:, 1] = np.minimum(p[:, 1], top); c.fill(f(p), CARD)
        else: line(c, f(curve([(x0 - .12, z0 - .02), (x0, z0 - .07), (x0 + .12, z0 - .02)])), 11 * k, WH, seed + 5 + g)
        bh, bw = st['brow']; line(c, f(curve([(g * .09, .215 + bh * .10 + bw * .07), (g * .22, .245 + bh * .11), (g * .35, .20 + bh * .10 - bw * .07)])), 13 * k, WH, seed + 9 + g)
    line(c, f(curve([(-.045, -.17), (-.03, -.225), (.03, -.225), (.05, -.165)])), 9 * k, WH, seed + 14)
    sm, op, wd = st['smile'], st['open'], st['wide'] * min(1., sq * 1.02); z0 = -.40
    if op > .05: c.fill(f(ell(0, z0, .07 + .06 * wd, .02 + .10 * op)), (30, 26, 60)); line(c, closed(f(ell(0, z0, .07 + .06 * wd, .02 + .10 * op))), 10 * k, WH, seed + 16)
    else: line(c, f(curve([(-.15 * wd, z0 + .05 * sm), (0, z0 - .045 * sm), (.15 * wd, z0 + .05 * sm)])), 11 * k, WH, seed + 16)
    if sq < .93 or st['puff'] > .05: b_ = max(st['puff'], (1 - sq) * 3); [line(c, f(curve([(g * .30, -.27), (g * (.235 - .02 * b_), -.38), (g * .29, -.49)])), 9 * k, WH, seed + 18 + g) for g in (-1, 1)]
    f = f1
    if not st['helmet']: return f, h
    out_ = [(-.55, -.17), (-.69, -.13), (-.725, .12), (-.67, .42), (-.47, .70), (-.18, .84), (0, .86), (.18, .84), (.47, .70), (.67, .42), (.725, .12), (.69, -.13), (.55, -.17)]; arch = [(.535, .08), (.46, .27), (.25, .375), (0, .40), (-.25, .375), (-.46, .27), (-.535, .08)]; o, r_ = curve(out_), curve([out_[-1]] + arch + [out_[0]])
    c.fill(h(np.r_[o, r_]), CARD); line(c, h(o), 16 * k, WH, seed + 20); line(c, h(r_), 12 * k, WH, seed + 21)
    for g in (-1, 1): line(c, h(curve([(g * .10, .41), (g * .115, .62), (g * .10, .835)])), 8 * k, GREY, seed + 23 + g); line(c, h(curve([(g * .33, .47), (g * .37, .60)])), 9 * k, GREY, seed + 26 + g); line(c, np.r_[h([(g * .60, -.17)]), f([(g * .44, -.50), (g * .20, -.72)])], 8 * k, GREY, seed + 28 + g)
    if st['visor'] is not None:                                              # it turns about its two hinges
        u = st['visor']; up = lambda X: A([(x, .16 + (z - .16) * cs(u * 2.05) + .60 * sn(u * 2.05) * (1 - (x / .72) ** 2 * .55)) for x, z in X]); lo = curve([(-.655, .14), (-.62, -.16), (-.36, -.30), (0, -.335), (.36, -.30), (.62, -.16), (.655, .14)]); hi = curve([(.655, .14), (.45, .30), (0, .405), (-.45, .30), (-.655, .14)])
        z = h(np.r_[up(lo), up(hi)]); c.fill(z, (120, 116, 110), .20); line(c, h(up(lo)), 11 * k, WH, seed + 30)
        if st['fog'] > .01 and u < .3: fo = st['fog']; m = A(0, -.36 + .10 * fo); v = A([(m[0] + .62 * min(1, fo * 1.25) * cs(a) * (1 + .05 * sn(3 * a + 5)), max(-.33 + .10 * abs(cs(a)) ** 2, m[1] + .60 * fo * sn(a))) for a in np.linspace(0, 2 * pi, 40)]); c.fill(h(v), (236, 238, 238), .80)
        if st.get('mirror', 0) > 0:                                          # in the glass: the three stacks he is looking at, true to scale
            for j, (x_, h_, col_) in enumerate(((.26, .40, (190, 194, 194)), (.37, .052, (190, 194, 194)), (.48, .16, GRN))): e_ = h(up([(x_ - .042, -.17), (x_ - .042, -.17 + h_), (x_ + .042, -.17 + h_), (x_ + .042, -.17), (x_ - .042, -.17)])); line(c, e_, 4.2 * k, col_, seed + 40 + j, st['mirror'])
        else:
            for g, x in enumerate((.30, .42)): line(c, h(up([(x + .05, .20), (x - .05, -.08)])), 8 * k, WH, seed + 32 + g)
        for g in (-1, 1): c.fill(h(ell(g * .675, .14, .05, .05)), WH)
    return f, h
def collar(c, S, q, seed=800):
    """the first ring round his neck, squeezed between him and the cushions: a tube with creases"""
    P = I.round_(q['collar']); H_ = np.r_[I.round_(q['head']), I.round_(q['helmet'])]; m = q['head'].mean(0) + A(0, .08); an = np.arctan2(*(P - m).T[::-1]); d = H_ - m; ah = np.arctan2(d[:, 1], d[:, 0]); r = np.hypot(*d.T); inn = []
    for a in an: w = np.abs((ah - a + pi) % (2 * pi) - pi) < .16; inn.append(r[w].max() if w.any() else .8)
    inn = np.array(inn); k = np.hanning(25); inn = np.convolve(np.r_[inn[-12:], inn, inn[:12]], k / k.sum(), 'valid') + .05; Q_ = m + np.c_[np.cos(an), np.sin(an)] * inn[:, None]; o, i_ = S(P), S(Q_); c.fill(o, CARD); line(c, closed(o), 9, GREY, seed); n = len(o)
    for j in range(14): a = int((j + .5) * n / 14); u = .30 + .10 * ((j * 7) % 3); z = o[a] + (i_[a] - o[a]) * np.linspace(0, u, 6)[:, None]; line(c, z, np.linspace(8, 4, 6), DIM, seed + 2 + j)
    return i_
def mitten(c, S, wr, ang, k=1., seed=700, flip=1, cuff=True, col=WH, grip=0.):
    """a round safety glove. wr = wrist (stage units), ang = where the fingers point (radians), flip = which side the thumb is, grip 0..1 closes it"""
    co, si = cs(ang), sn(ang); f = lambda X: S(A(wr) + (np.asarray(X, float) * (1, flip) * k) @ A([(co, si), (-si, co)])); g = grip
    pal = curve([(0, -.17), (.20, -.25), (.52 - .08 * g, -.25 + .03 * g), (.70 - .14 * g, -.10 + .06 * g), (.70 - .16 * g, .10), (.52 - .08 * g, .21), (.36, .20), (.30, .19), (.12, .19), (0, .17)]); th = curve([(.10, .17), (.17, .30 - .02 * g), (.29 + .05 * g, .40 - .08 * g), (.40 + .06 * g, .36 - .10 * g), (.39 + .05 * g, .25 - .06 * g), (.32, .17)]); z = f(th); c.fill(z, CARD); line(c, z, 13 * S.k, col, seed + 1); z = f(pal); c.fill(z, CARD); line(c, z, 14 * S.k, col, seed); line(c, f(curve([(.30, .19), (.27, .10), (.30, .03)])), 8 * S.k, col, seed + 2)
    if cuff: q_ = A([(-.16, -.21), (.02, -.21), (.02, .21), (-.16, .21)]); c.fill(f(q_), CARD); [line(c, f([a, b]), 13 * S.k, col, seed + 3 + j) for j, (a, b) in enumerate(zip(q_, np.roll(q_, -1, 0)))]
    return f
def form(c, S, p, ang, k=1., seed=600, sway=0., strike=0., tick=0., a=1.):
    """the paper: a small house, YOUR HOUSE, a line to sign on. p = middle of its upper edge"""
    co, si = cs(ang), sn(ang); w, h = 1.02, 2.55; f = lambda X: S(A(p) + (np.asarray([(x + sway * (z / h) ** 2 * .5, z) for x, z in np.asarray(X, float).reshape(-1, 2)]) * k) @ A([(co, si), (-si, co)])); E = [f(curve(q, 6)) for q in ([(-w, 0), (0, .02), (w, 0)], [(w, 0), (w, -h / 2), (w, -h)], [(w, -h), (0, -h), (-w, -h)], [(-w, -h), (-w, -h / 2), (-w, 0)])]
    c.fill(np.concatenate(E), CARD); [line(c, e, 14 * S.k, WH, seed + i) for i, e in enumerate(E)]; H = [[(-.42, -.98), (-.42, -.58), (0, -.24), (.42, -.58), (.42, -.98), (-.42, -.98)], [(-.12, -.98), (-.12, -.70), (.12, -.70), (.12, -.98)]]; [line(c, f(z), 11 * S.k, WH, seed + 5 + i) for i, z in enumerate(H)]
    q = f([(-.86, -1.10), (.86, -1.10), (.86, -1.46), (-.86, -1.46)]); c.words('YOUR HOUSE', q, 1, RED, fit=True)
    line(c, f([(-.72, -1.72), (.72, -1.72)]), 6 * S.k, GREY, seed + 9); line(c, f([(-.72, -1.92), (.40, -1.92)]), 6 * S.k, GREY, seed + 10); line(c, f([(-.72, -2.30), (.76, -2.30)]), 8 * S.k, WH, seed + 11); [line(c, f(z), 8 * S.k, WH, seed + 12 + i) for i, z in enumerate(([(-.70, -2.24), (-.56, -2.08)], [(-.70, -2.08), (-.56, -2.24)]))]
    strike > 0 and line(c, f([(-.92, -1.20), (.1, -1.30), (.94, -1.36)]), 20 * S.k, WH, seed + 20, strike); tick > 0 and line(c, f(curve([(-.50, -.98), (-.12, -1.62), (.18, -1.05), (.74, -.06)])), 34 * S.k, GRN, seed + 21, tick)
    return f
def tie(c, S, p, sw=0., k=1., seed=650, turn=0.):
    f = lambda X: S(A(p) + (A([(x + sw * (z / 1.5) ** 2, z) for x, z in X]) * k) @ A([(cs(turn), sn(turn)), (-sn(turn), cs(turn))])); b = f([(-.10, -.20), (-.21, -1.12), (0, -1.42), (.21, -1.12), (.10, -.20)]); c.fill(b, CARD); line(c, closed(b), 12 * S.k, WH, seed); kn = f([(-.15, .02), (.15, .02), (.10, -.22), (-.10, -.22)]); c.fill(kn, CARD); line(c, closed(kn), 12 * S.k, WH, seed + 1); [line(c, f([(-.15 + .02 * j, -.62 - .22 * j), (.13 + .02 * j, -.46 - .22 * j)]), 8 * S.k, GREY, seed + 2 + j) for j in range(2)]
def chest(c, S, q, sw=.1, turn=0., front=None, suit=True):
    """his shoulders in the suit and the tie, stuck between the cushions. front() = the cushion that lies in front of his chest"""
    if not suit: return tie(c, S, q['head'].mean(0) + A(0, -1.02), sw)
    f = turned(HEAD, q['head']); g = lambda X: S(f((A(X) - (0, 2.74)) * K)); z = S(f(I.round_(REST['body']) - A(0, 2.74) * K)); c.fill(z, CARD); line(c, closed(z), 14, WH, 440); c.fill(g([(-.20, 2.07), (.20, 2.07), (0, 1.45)]), (70, 74, 76)); [line(c, g(curve([(s_ * .20, 2.07), (s_ * .13, 1.78), (s_ * .02, 1.42)])), 11, WH, 445 + s_) for s_ in (-1, 1)]; tie(c, S, q['head'].mean(0) + A(1.02 * sn(turn), -1.02 * cs(turn)), sw, turn=turn); front and front()
def arm_free(c, S, q, g=-1, wr=(2.75, .95), ang=.42, wag=0., turn=0., e=1.):
    """an arm that sticks out between two cushions, the hand wide open. g = -1 his left on the picture, 1 his right; e = how far it is out"""
    if e < .04: return
    m = q['head'].mean(0); co, si = cs(turn), sn(turn); b = A(.62, -1.15); w = b + (A(wr) + (0, .22 * wag) - b) * e; mid = b * .52 + w * .48 + A(.10, -.12); R_ = lambda p: m + A(co * p[0] * g - si * p[1], si * p[0] * g + co * p[1]); an = ang + .30 * wag; tube(c, S, [R_(b), R_(mid), R_(w)], .16, 680 + 30 * g); mitten(c, S, R_(w), (an if g > 0 else pi - an) + turn, 1., 740 + 20 * g, flip=g, grip=.1)
def ball(c, S, k, t, st, order=PARTS, tight=None, mod=None, sw=.1, suit=True):
    """the whole second vest with his face in it"""
    q = k.at(t); m = q['head'].mean(0); c.fill(S(ell(*m, 2.4, 2.6)), CARD)
    for j, n in enumerate(order): rubber(c, S, q[n], k.press(n, t), 100 + j * 70, tight=1. if tight is None else tight.get(n, 1.), mod=mod, bag=(k, n, t))
    collar(c, S, q); chest(c, S, q, sw, suit=suit, front=lambda: rubber(c, S, q['bellyC'], k.press('bellyC', t), 100 + 70 * PARTS.index('bellyC'), mod=mod, bag=(k, 'bellyC', t)) if 'bellyC' in order else None); return q, head(c, S, q, st)
def tube(c, S, P, r, seed, w=14., cap=False):
    """an arm or a leg: a sleeve round a bone"""
    z = S(curve(P, 6)); d = np.gradient(z, axis=0); n = np.c_[-d[:, 1], d[:, 0]] / (np.hypot(*d.T)[:, None] + 1e-6) * r * 200 * S.k; a, b = z + n, z - n; c.fill(np.r_[a, b[::-1]], CARD); line(c, a, w, WH, seed); line(c, b, w, WH, seed + 1); cap and line(c, [a[-1], b[-1]], w, WH, seed + 2)
def shoe(c, S, p, g, seed, turn=0.):
    f = lambda X: S(A(p) + (A(X) * (g, 1) * K) @ A([(cs(turn), sn(turn)), (-sn(turn), cs(turn))])); q = f(curve([(-.13, .10), (-.15, -.05), (-.10, -.14), (.18, -.14), (.31, -.13), (.33, -.05), (.22, .03), (.13, .10), (-.13, .10)])); c.fill(q, CARD); line(c, q, 14, WH, seed)
def small(c, S, k, t, st, hat=0., hold=None):
    """the banker as he is: a suit, a tie, a set of flat straps that turn out to be cushions. hat = how high above his head the helmet still is"""
    q = k.at(t) if k else hold; pr = (lambda n: k.press(n, t)) if k else (lambda n: np.zeros(8)); f = affine(REST['body'], q['body'])
    for j, n in enumerate('LR'):
        g = (-1, 1)[j]; a = q['leg' + n]; tube(c, S, a, .13 * K, 400 + 9 * j); d = a[-1] - a[-2]; shoe(c, S, a[-1], g, 410 + j, math.atan2(d[1], d[0]) + pi / 2)
    [tube(c, S, q['arm' + n], .115 * K, 420 + 9 * j) for j, n in enumerate('LR')]
    B_ = S(I.round_(q['body'])); c.fill(B_, CARD); line(c, closed(B_), 14, WH, 440); u = lambda X: S(f(A(X) * K))
    c.fill(u([(-.20, 2.07), (.20, 2.07), (0, 1.45)]), CARD); [line(c, u(curve([(g * .20, 2.07), (g * .13, 1.78), (g * .02, 1.42)])), 11, WH, 445 + g) for g in (-1, 1)]; [line(c, u([(0, 1.30 - .22 * j), (.004, 1.295 - .22 * j)]), 15, WH, 449 + j) for j in range(2)]; tie(c, S, f(A(0, 2.02) * K)[0], .05, .62)
    for j, n in enumerate(('kneeL', 'kneeR', 'ring', 'vestL', 'vestR', 'bandL', 'bandR')): n in q and rubber(c, S, q[n], pr(n), 460 + 70 * j, 17, tight=st.get('tight_' + n[:4], 0.) or .8 * (st.get('tight_' + n[:4], 1.) == 0), seams=k.n[n][3])
    return q
class _Rest:
    """how his body was built, for the drawing on it"""
    def __getitem__(s, n):
        if not hasattr(s, 'b'): import inflate_security as D; a = I.Air(); D.Man(a).gear('vest'); s.b = {k: b['rest'].copy() for k, b in a.B.items()}
        return s.b[n]
REST = _Rest()
def hands(c, S, q, u=None, k=.92):
    """his gloves at the ends of his arms"""
    for j, n in enumerate('LR'):
        a = q['arm' + n]; d = a[-1] - a[-2]; mitten(c, S, a[-1], math.atan2(d[1], d[0]), k, 700 + 20 * j, flip=(1, -1)[j] if d[1] < .3 else (1, -1)[j], grip=(u or {}).get(n, .2))
def aim(focus, scr=(0, 0), k=1.): """the stage point `focus` is seen at stage point `scr`, k times as big"""; return Stage(scr[0] - focus[0] * k, scr[1] - focus[1] * k, k)
_PP = np.load(V.LF + '/sims/if_pipes.npz'); PIPE, PF0, PILLAR = _PP['P'], int(_PP['a0']), _PP['C']; LASTP = _PP['E']      # longform/sims/inflate_pipes.py: where the real things are, frame by frame
# ---------------------------------------------------------------- the garage goes on above the picture
def pillar_px(T): v = M.VIEW(T); return v[0, 0] * float(PILLAR[int(np.clip(M.SRCF(T) - PF0, 0, len(PILLAR) - 1))]) + v[0, 2]
def pillar_x(T): """the real white pillar's left edge on the stage"""; return (pillar_px(T) - 1080) / 200
PILLAR_TONE = (112, 106, 105)
def pillar_up(bg, T, K_, y0):
    """the pillar goes on above the picture, in its own colour"""
    x = pillar_px(T) * K_; h, w = bg.shape[:2]; xi = int(x)
    if xi >= w - 2: return bg
    n = int(y0 + 330 * K_); col = np.float32(PILLAR_TONE); g_ = np.random.default_rng(int(T * 24) + 5).normal(0, 1.2, (n, w, 1)).astype(np.float32); y = np.arange(n, dtype=np.float32); f = (.62 + .38 * np.clip(y / max(1, y0), 0, 1)) * (1 - np.clip((y - (y0 + 120 * K_)) / (200 * K_), 0, 1)); a = np.clip(np.arange(w, dtype=np.float32) - x + .5, 0, 1)[None, :, None] * (1 - np.clip((y - (y0 + 120 * K_)) / (200 * K_), 0, 1))[:, None, None]; bg = bg.copy(); bg[:n] = (bg[:n] * (1 - a) + (col[None, None] * (.62 + .38 * np.clip(y / max(1, y0), 0, 1))[:, None, None] + g_) * a + .5).clip(0, 255).astype(np.uint8); return bg
def alone_(T): """the silence after his line is a cut to the banker alone: his own picture lies below the frame for these two seconds"""; return B_['sec'] + .04 - 1e-4 <= round(T * F) / F + 1e-6 < GAS - .04
_view = V.view
def view(T):
    v = _view(T)
    if alone_(T): v = v.copy(); v[1, 2] = 4100.
    return v
V.view = M.VIEW = view; M.VIEWR = V.viewr
def above(bg, ctx):
    """the engine lets the place sink into black above his picture. Here the real ceiling goes on: the tone of the picture's own upper edge, falling off slowly. And the rubber stands in the room: it takes the light off whatever is close behind it"""
    T, K_ = ctx['T'], ctx['K']; y0 = M.VIEW(T)[1, 2] * K_; h, w = bg.shape[:2]
    if y0 > h: return (bg * 0 + 14).astype(np.uint8)
    if y0 > 40 * K_:
        n = int(y0 + 60 * K_); r = bg[n:n + max(3, int(24 * K_))].astype(np.float32).mean(0); m = 1 - np.clip(cv2.dilate(ctx['matte'][n:n + 3].max(0)[None], np.ones((1, max(3, w // 30) | 1), np.uint8)) * 3, 0, 1)[0] + 1e-3; G = lambda v, sg: cv2.GaussianBlur(v[None], (0, 0), w * sg)[0]; wide = G(r * m[:, None], .22) / G(m, .22)[:, None]; near = G(r * m[:, None], .05) / G(m, .05)[:, None]; l = float((wide @ np.float32((.114, .587, .299))).mean()); wide = wide * max(1., 74. / max(l, 8.)) ** .7
        u = (np.arange(n, dtype=np.float32) / y0).clip(0, 1)[:, None, None]; f = .46 + .54 * u ** 1.2; up = (near[None] * u ** 4 + wide[None] * (1 - u ** 4)) * f; up += np.random.default_rng(int(T * 24)).normal(0, 1.3, (n, w, 1)).astype(np.float32); a = 1 - np.clip((np.arange(n) - (y0 - 20 * K_)) / (80 * K_), 0, 1)[:, None, None].astype(np.float32); bg = bg.copy(); bg[:n] = (up * a + bg[:n] * (1 - a) + .5).clip(0, 255).astype(np.uint8)
    if y0 > 40 * K_ and M.lit(T) > .1 and V._cut_hair()[V._i(T)]:                # his hair leaves the original picture: the light falls off right above his head, black hair on black
        hd = M.head(T); x = (np.arange(w, dtype=np.float32) / K_ - hd['x']) / 760; y = (np.arange(h, dtype=np.float32) - y0) / K_; y = np.where(y < 0, y / 560, y / 210); g = 1 - .96 * np.exp(-(np.abs(x) ** 2.6)[None] * 1.3 - (np.abs(y) ** 1.7)[:, None]); bg = (bg * g[..., None] + .5).astype(np.uint8)
    if B_['s5'] <= T < B_['s5e']: bg = pillar_up(bg, T, K_, y0)
    if (B_['s5'] <= T < B_['s5e'] or B_['w5'] <= T < JC) and M.lit(T) > .1:                                 # the real pipe keeps its daylight: it is part of the cast
        Y = pipe_y(T, [0, 2160]) * K_; q = np.zeros((h, w), np.uint8); cv2.line(q, (0, int(Y[0] * 16)), (w * 16, int(Y[1] * 16)), 255, max(2, int(62 * M.VIEW(T)[0, 0] / .8 * K_)), cv2.LINE_AA, 4); m = (cv2.GaussianBlur(red(ctx['him']) * q.astype(np.float32) / 255, (0, 0), 3 * K_ + .3) * .9)[..., None]; hr = ctx['him'].astype(np.float32); hr = hr * (1 + np.float32((.12, .14, .85)) * (1 - hr[..., 2:3] / 215.).clip(0, 1)); bg = (bg * (1 - m) + hr.clip(0, 255) * m + .5).astype(np.uint8)
    P = [f_ for f_ in ctx['fx'] if f_[0] == 'rubber']
    if P:
        sh = np.zeros((h // 8 + 1, w // 8 + 1), np.float32)
        for _, q, a in P: cv2.fillPoly(sh, [np.int32(np.round((q + A(14, 34)) * K_ / 8 * 16))], float(a), cv2.LINE_AA, 4)
        g = cv2.GaussianBlur(sh, (0, 0), 46 * K_ / 8 + .6) * .42 + cv2.GaussianBlur(sh, (0, 0), 190 * K_ / 8 + .6) * .30; g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]; bg = (bg * (1 - g.clip(0, .72)) + .5).astype(np.uint8)
    return bg
V.DUSK[0] = 0.
M.HOOKS['room'].append(above)
def crown_of_hair(im, ctx):
    """his hair often leaves the original picture. In a wide shot the cut-out then ended in a straight line; here its upper edge is an arc over the width of the cut, black hair into the dark behind it. Nothing of him is changed, a corner of the cut-out is left out"""
    T, K_, m = ctx['T'], ctx['K'], ctx['matte']
    if not V.wide(T) > .5: return im
    y0 = M.VIEW(T)[1, 2] * K_; n = int(max(0, y0 + 26 * K_)); hd = M.head(T); w = m.shape[1]; a, b = int(max(0, (hd['left'] - 160) * K_)), int(min(w, (hd['right'] + 160) * K_)); r = m[min(n + int(70 * K_), m.shape[0] - 1), a:b] > .5; top = R_TOP(T)
    if r.sum() < 12 * K_ or top <= .01: return im
    x = np.nonzero(r)[0]; xa, xb = a + x[0], a + x[-1]; xc, hw = (xa + xb) / 2, max(8., (xb - xa) / 2 * 1.04); H_ = min(.50 * hw, 210 * K_) * top; u = np.clip(np.abs(np.arange(a, b) - xc) / hw, 0, 1); edge = y0 + H_ * (1 - np.sqrt(np.maximum(0, 1 - u ** 2.4))); rows = np.arange(int(max(0, y0 - 4)), int(min(m.shape[0], y0 + H_ + 60 * K_)))[:, None]; k = np.clip((rows - edge[None]) / (46 * K_ * (.35 + .65 * top)), 0, 1); k = k * k * (3 - 2 * k); m[rows[0, 0]:rows[-1, 0] + 1, a:b] *= (1 - top * (1 - k)).astype(np.float32); return im
_rt = {}
def R_TOP(T):
    """0..1: how much of his hair is missing at the top of the original picture (steadied)"""
    if 'v' not in _rt: t = np.clip((16 - V.R['top']) / 14, 0, 1); k = np.hanning(9); _rt['v'] = np.convolve(np.pad(t, 4, 'edge'), k / k.sum(), 'valid')
    return float(_rt['v'][V._i(T)])
M.HOOKS['him'].append(crown_of_hair)
# ---------------------------------------------------------------- the reel
B_ = beats(); [V.CAPY.append((a, b, 385)) for a, b in ((B_['c2'] - .02, B_['s2'] - .02), (B_['butno'] - .02, B_['w4'] - .02), (B_['s5e'], B_['w5'] - .02), (B_['tell'] - .10, B_['sec'] + .04), (B_['job'] + .10, B_['nothing'] - .85))]; V.CAPY.append((0, 1e9, 500))
V.CAPY[:0] = [(V.at('money from the banks') - .08, B_['s2'] - .02, 3390), (B_['s4'] - .02, B_['w4'] - .02, 3330)]; V.MUTE.append((B_['s5e'], V.at('How do we avoid giving') - .06))      # his forehead reaches the top there: the words stand on his jacket, never on his face
cam(-9, .8, .36, d=0); cam(B_['c2'] - .02, 1.78, .5, d=0); cam(B_['s2'] - .02, .8, .44, d=0); cam(B_['butno'] - .02, 1.78, .5, d=0); cam(B_['s4'] - .02, 1.78, .3, d=0); cam(B_['w4'] - .75, 1.78, .2, .4); cam(B_['w4'] - .02, .8, .33, d=0); cam(B_['blow1'], .8, .42, 1.6); cam(B_['s5'], .8, .5, d=0); cam(B_['s5e'], 1.78, .5, d=0); cam(B_['w5'] - .02, 1.12, .71, d=0); cam((V._i(B_['lookat'] - .25) - .5) / F, .8, .68, d=0); cam(B_['tell'] - .10, 1.78, .5, d=0); cam(B_['sec'] + .04, .8, .68, d=0); cam(B_['job'] + .10, 1.78, .5, d=0); cam(B_['nothing'] - .85, .8, .62, d=0)
DIMS = .5
def arm_out(c, S, k, t, wr, ang=.1, base=(.62, -1.15), fr=(.45, -.12), fa=-.04, turn=0., grip=.5, big=1., fk=1.):
    """his right arm squeezes out between the cushions and holds out the form. wr, base: from the middle of his face"""
    q = k.at(t); m = q['head'].mean(0); co, si = cs(turn), sn(turn); R_ = lambda p: m + A(co * p[0] - si * p[1], si * p[0] + co * p[1]); w = R_(wr); b = R_(base); mid = R_((base[0] * .45 + wr[0] * .55, .7 * min(base[1], wr[1]) + .3 * max(base[1], wr[1]) - .10)); tube(c, S, [b, mid, w], .16, 690); f = form(c, S, R_((wr[0] + fr[0], wr[1] + fr[1])), fa + turn, fk); mitten(c, S, w, ang + turn, big, flip=1, grip=grip); return f
def closer(T, foc, *k):
    """the drawn stage comes closer to `foc`: keys (T, how much, screen x, screen z)"""
    v = keys(T, *[(a, (math.log(b), x, z)) for a, b, x, z in k]); return aim(foc, (v[1], v[2]), math.exp(v[0]))
def face1(T):
    b = B_; g = keys(T, (0., (.45, -.95)), (3.0, (.45, -.95)), (3.2, (0, -.2)), (4.2, (0, -.2)), (4.4, (.5, -.95)), (7.4, (.5, -.95)), (7.7, (-.1, -.9))); s = dict(gaze=g, smile=-.55, visor=0., fog=0., brow=(.45, 1.))
    for x in (.9, 2.6, 4.32, 6.9): s['lid'] = max(s.get('lid', 0), math.exp(-((T - x) / .05) ** 2))
    q = max([0.] + [math.exp(-(T - x - .1) / .16) for x in (0., b['need1'], b['need1'] + .26, b['need2'], b['need2'] + .26) if T > x + .1]); s['brow'] = (.45 + .5 * q, 1.); s['open'] = .30 * q if q > .3 else 0.
    if T > b['blah'][0]: s['open'] = max(.18 + .45 * abs(sn(15.7 * (T - b['blah'][0]))) * (T < b['blah'][3] + .3), .45 * abs(sn(12. * (T - b['allthis']))) * (T > b['allthis'])); s['fog'] = min(1., .22 * sum(T > x for x in b['blah']) * 1. + .5 * seg(T, b['allthis'], .6)) - .10 * abs(sn(8 * T)) * (T < b['blah'][3] + .3); s['brow'] = (.2, .5)
    return s
@shot(-.5, B_['c2'], dim=DIMS)
@flow.shutter(3)
def wedged(c, t):
    T = c.T; b = B_
    if T >= b['c2'] - .02: return
    k = I.take('if_s1'); f = k.at(T)['head'].mean(0); S = closer(T, f, (b['blah'][0] - .30, 1., f[0], f[1]), (b['blah'][0] + .10, 2.15, 0., 1.05)); INK[0] = 1 - seg(T, b['blah'][0] - .30, .25); q, _ = ball(c, S, k, T, face1(T), sw=.1 * sn(2 * T)); INK[0] = 1.; re = .30 * jrk(T, .10) + .34 * jrk(T, b['need1']) + .34 * jrk(T, b['need2']); arm_out(c, S, k, T, (2.55 + .30 * re, .10 - .75 * re), .1 - .25 * re, fa=-.04 + .05 * sn(1.9 * T)); arm_free(c, S, q, -1, wag=sn(2.6 * T) * .5 + re)
def jrk(T, t0): import inflate_security as D; return D.jerk(T, t0 + .05)
# ---------------------------------------------------------------- the average Joe
def joe(c, S, x, z, st, seed=300):
    """a man with a cap who holds up what he has"""
    f = lambda X: S(A(X) * K + (x, z)); up = st['up']
    for g in (-1, 1): tube(c, S, A([(g * .17, 1.0), (g * .19, .55), (g * .20, .16)]) * K + (x, z), .13 * K, seed + 2 * g + 4); shoe(c, S, A(g * .20, .14) * K + (x, z), g, seed + 8 + g)
    for g in (-1, 1): h = A((g * .52, 1.05) if up < .01 else (g * (.62 - .06 * up), 1.05 + 2.28 * up)); tube(c, S, A([(g * .40, 1.78), (g * (.70 + .04 * up), 1.40 + .95 * up), h]) * K + (x, z), .10 * K, seed + 12 + 3 * g); c.fill(f(ell(*h, .13, .13, 14)), CARD); line(c, closed(f(ell(*h, .13, .13, 14))), 12, WH, seed + 18 + g)
    b = f(curve([(-.40, .95), (-.42, 1.5), (-.40, 1.85), (-.15, 1.98), (.15, 1.98), (.40, 1.85), (.42, 1.5), (.40, .95), (-.40, .95)])); c.fill(b, CARD); line(c, b, 14, WH, seed + 21); hd = f(ell(0, 2.55, .47, .55)); c.fill(hd, CARD); line(c, closed(hd), 14, WH, seed + 22)
    gx, gz = st['gaze']
    for g in (-1, 1): c.fill(f(ell(g * .17, 2.55, .10, .13)), WH) if st['lid'] < .8 else line(c, f([(g * .17 - .1, 2.53), (g * .17 + .1, 2.53)]), 10, WH, seed + 24 + g); st['lid'] < .8 and c.fill(f(ell(g * .17 + gx * .045, 2.55 + gz * .055, .05, .06, 14)), CARD); line(c, f([(g * .08, 2.75 + st['brow'] * .09), (g * .28, 2.74 - st['brow'] * .02)]), 11, WH, seed + 27 + g)
    m = st['smile']; line(c, f(curve([(-.12, 2.27 + .04 * m), (0, 2.27 - .04 * m), (.12, 2.27 + .04 * m)])), 10, WH, seed + 31); cp = f(curve([(-.50, 2.80), (-.44, 3.08), (-.10, 3.20), (.30, 3.12), (.48, 2.82), (.78, 2.76), (.74, 2.70), (-.50, 2.80)])); c.fill(cp, CARD); line(c, cp, 14, WH, seed + 33)
def cottage(c, S, P, seed=340):
    """his house: roof, door, window, chimney. P = its outline in the bake"""
    import inflate_security as D; h = A([(-.8, -.75), (.8, -.75), (.8, .25), (0, .95), (-.8, .25)]); f0 = turned(I.even(h * D.HS, 40), P); f = lambda X: S(f0(A(X) * D.HS)); ch = f([(.34, .55), (.34, 1.05), (.58, 1.05), (.58, .35)]); c.fill(ch, CARD); line(c, ch, 12, WH, seed); w = f(h); c.fill(w, CARD); line(c, closed(w), 14, WH, seed + 1); line(c, f([(-.98, .10), (0, .97), (.98, .10)]), 15, WH, seed + 2); line(c, f([(-.20, -.75), (-.20, -.12), (.16, -.12), (.16, -.75)]), 11, WH, seed + 3); line(c, f([(.34, -.10), (.62, -.10), (.62, .18), (.34, .18), (.34, -.10)]), 10, WH, seed + 4); line(c, f([(.09, -.45), (.10, -.44)]), 13, WH, seed + 5)
def dog(c, S, x, z, st, k=1., seed=370):
    """a small dog that belongs to the house"""
    f = lambda X: S(A(X) * k * A(st.get('g', 1), 1) + (x, z)); wg = st['wag']; b = f(curve([(-.42, .30), (-.40, .55), (-.10, .60), (.22, .58), (.30, .82), (.48, .92), (.66, .82), (.80, .68), (.74, .56), (.52, .52), (.44, .30), (.40, .02), (.28, .02), (.26, .28), (-.18, .28), (-.22, .02), (-.36, .02), (-.42, .30)])); c.fill(b, CARD); line(c, b, 12, WH, seed); line(c, f(curve([(-.41, .50), (-.62, .66 + .12 * wg), (-.68, .92 + .10 * wg)])), 12, WH, seed + 1); line(c, f(curve([(.40, .88), (.30, .72), (.36, .60)])), 11, WH, seed + 2); c.fill(f(ell(.55, .76, .035, .04, 10)), WH); c.fill(f(ell(.80, .67, .05, .045, 10)), WH)
@shot(B_['s2'] - .5, B_['butno'], dim=DIMS)
@flow.shutter(3)
def average_joe(c, t):
    T = c.T; b = B_
    if not b['s2'] - .02 <= T < b['butno']: return
    k = I.take('if_s2'); u = T - b['s2']; S = Stage(); q = k.at(u); go = b['look'] - .10; m = q['head'].mean(0); tk = b['avg'] - .05; line(c, S([(-5.6, GROUND), (-2.2, GROUND)]), 12, GREY, 380)
    looks = keys(T, (b['s2'], (-1, -.55)), (go, (-1, -.55)), (go + .5, (-.6, -.7)), (b['house'], (-.6, -.7)), (b['house'] + .2, (-1, -.95)), (b['right'], (-1, -.95)), (b['right'] + .25, (-.75, -.85))); st = dict(visor=0., gaze=looks, smile=.7 + .5 * seg(T, go + .5, .3), brow=(.2, .1), lid=max(math.exp(-((T - x) / .05) ** 2) for x in (15.0, go + .75, b['right'] + .1)))
    in_ = T > go + .30; dg = b['house'] - .02; dogin = T > dg + .42
    in_ or T < go and None
    if in_: cottage(c, S, q['house'])
    dx = keys(T, (dg - .25, -3.55), (dg + .05, -3.35), (dg + .42, -1.25)); dz = GROUND + .75 * math.sin(pi * seg(T, dg, .42)) + .55 * seg(T, dg, .42)
    if dogin and T < dg + .62: dog(c, S, dx + .8 * seg(T, dg + .42, .2), dz + .2, dict(wag=sn(30 * T)), .95)
    ball(c, S, k, u, st, sw=.08); arm_free(c, S, q, 1, (2.35, .95), wag=.4 * sn(3 * T))
    if not in_: cottage(c, S, q['house'])
    if T > go + .62 and T < go + 1.1: s = seg(T, go + .62, .45); [line(c, S(curve([p + A(0, .1), p + A(.10 * (1 if j else -1), .35), p + A(0, .60)]) + A(0, .25 * s)), 8 * (1 - s), GREY, 395 + j) for j, p in enumerate((A(-.55, 1.35), A(-.30, 1.5)))]
    sad = seg(T, go + .30, .25); st2 = dict(up=1 - ease((T - go - .55) / .45), gaze=keys(T, (go + .2, (.8, .6)), (go + .7, (1, .1)), (dg, (.4, -1)), (dg + .3, (1, 0)), (b['right'], (1, 0)), (b['right'] + .2, (0, -.4))), lid=max(math.exp(-((T - x) / .05) ** 2) for x in (15.3, go + .5, b['right'] + .32)), brow=.4 + 1. * sad, smile=.8 - 1.6 * sad); joe(c, S, -4.35, GROUND, st2)
    if not dogin: dog(c, S, dx, dz if T > dg else GROUND, dict(wag=sn((26 if T < go else 6) * T) * (1 if T < go else .3)), .95)
    wr = keys(T, (tk - .1, (-2.3, .75 + .12 * sn(7 * T))), (tk + .25, (-4.9, 3.55)), (tk + .60, (-4.75, 3.95)), (go, (-3.9, 1.75)), (go + .32, (-2.2, .7)), (go + .6, (-1.5, .3))); base = (-.62, -1.15); a_, w_ = m + A(base), m + A(wr); d = w_ - a_; T < go + .55 and (tube(c, S, [a_, a_ + d * .5 + A(0, .10), w_], .16, 690), mitten(c, S, w_, math.atan2(d[1], d[0]), 1.05, flip=-1, grip=.6 * seg(T, tk + .2, .15)))
def face4(T):
    """what he feels while he puts it all on"""
    b = B_; s = dict(gaze=(-.75, -.75), smile=.45, lid=0., brow=(0., 0.), visor=None); K_ = lambda *k: keys(T, *k); v = b['vest']
    s['gaze'] = K_((b['w4'], (0., .7)), (b['helm'] + .15, (0., .6)), (b['helm'] + .3, (-.8, -.7)), (v - .35, (-.8, -.7)), (v - .2, (0, -1.)), (v + .25, (0, -1.)), (v + .45, (-.7, -.5)), (b['bandL'] - .05, (-.7, -.4)), (b['bandL'] + .04, (-1, -.2)), (b['bandR'] + .02, (-1, -.2)), (b['bandR'] + .12, (1, -.2)), (b['bandR'] + .55, (1, -.2)), (b['bandR'] + .7, (-.8, -.8)), (b['ring'] - .02, (-.8, -.8)), (b['ring'] + .1, (0, -1.)), (b['ring'] + .5, (0, -1.)), (b['ring'] + .65, (-.8, -.8)), (b['lend'] - .3, (-.8, -.8)), (b['lend'], (1, -.3)), (b['money'] + .1, (1, -.3)), (b['money'] + .5, (.4, -1.)), (b['breath'] - .2, (.2, -1.)), (b['breath'], (0, .4)), (b['blow3'] + .5, (0, .4)), (b['blow3'] + .62, (-.5, -.9)))
    pops = [v, b['bandL'], b['bandR'], b['ring'], b['knee']]; h = max([0.] + [math.exp(-(T - x) / .22) for x in pops if T >= x]); s['brow'] = (1.3 * h + .3 * seg(T, b['money'] + .1, .15) * (1 - seg(T, b['breath'], .2)), .9 * seg(T, b['money'] + .1, .2) * (1 - seg(T, b['breath'], .2)))
    s['smile'] = .5 + .8 * seg(T, v + .5, .3) - 1.5 * seg(T, b['money'] + .1, .2) + 1.3 * seg(T, b['blow3'] + .55, .2); s['open'] = .45 * h; s['wide'] = 1. + .25 * seg(T, v + .5, .3)
    for x in (b['helm'] + .02, v + .42, b['yes'] + .15, b['do'] + .18, b['lend'] - .4, b['breath'] - .32): s['lid'] = max(s['lid'], math.exp(-((T - x) / .05) ** 2))
    p = seg(T, b['breath'] + .05, .5) * (1 - seg(T, b['blow3'] + .45, .15)); s['puff'] = p; blow = max(seg(T, x, .06) * (1 - seg(T, x + .30, .08)) for x in (b['blow1'], b['blow2'], b['blow3']))
    if p > .3: s['open'] = .16 + .1 * blow; s['wide'] = .25; s['lid'] = max(s['lid'], .62 * blow); s['brow'] = (.9 * p, .5 * blow)
    return s
def note(c, S, p, a, k=1., seed=560): f = lambda X: S(A(p) + (A(X) * k) @ A([(cs(a), sn(a)), (-sn(a), cs(a))])); q = f([(-.46, -.23), (.46, -.23), (.46, .23), (-.46, .23)]); c.fill(q, (24, 44, 18)); line(c, closed(q), 13, GRN, seed); line(c, closed(f(ell(0, 0, .13, .13, 16))), 10, GRN, seed + 1)
@shot(B_['w4'] - .5, B_['s5e'], dim=.5)
@flow.shutter(3)
def begin(c, t):
    b = B_; T = c.T; 
    if not b['w4'] - .02 <= T < b['s5e']: return
    k = I.take('if_s4'); u = T - b['s4']; q0 = k.at(u); L = seg(T, b['blow1'], .1); hd = q0['head'].mean(0); z = 1 + .85 * ease((T - b['breath'] + .1) / .5) * (1 - ease((T - b['blow1'] - .05) / .80)); S = aim(hd, hd + (A(.35, 1.0) - hd) * min(1, (z - 1) / .85) * .8, z)
    g = 1 - ease((T - b['blow2']) / .3); g > .01 and line(c, S([(-1.2, GROUND), (4.9, GROUND)]), 13 * g, GREY, 380, ease((T - b['w4'] + .3) / .4))
    st = face4(T); st.update({'tight_' + n: seg(T, b[e], .1) for n, e in (('vest', 'vest'), ('band', 'bandR'), ('ring', 'ring'), ('knee', 'knee'))}); hat = .95 * K * (1 - ease((T - (b['helm'] - .30)) / .30)); q = small(c, S, k, u, st)
    if T > b['blow1'] - .02:
        if T < b['s5']: [rubber(c, S, q[n], k.press(n, u), 100 + j * 70, bag=(k, n, u)) for j, n in enumerate(PARTS)]
        else: held(c, S, q, k, u, T); x_ = pillar_px(T); line(c, [(x_, 250), (x_, 2470)], 13, WH, 395)
        collar(c, S, q); T > b['blow1'] + .5 and chest(c, S, q, front=lambda: None if T >= b['s5'] else rubber(c, S, q['bellyC'], k.press('bellyC', u), 100 + 70 * PARTS.index('bellyC'), bag=(k, 'bellyC', u)))
    elif T < b['breath'] + 9: hands(c, S, q)
    if b['lend'] - .4 < T < b['money'] + 2.: e = seg(T, b['money'] + .12, 1.5); p = q['armR'][-1] + A(.62, .10); p = p + A(-.9 * e + .5 * math.sin(5 * e) * e, -4.6 * e ** 1.6); T < b['money'] + 1.6 and note(c, S, p, .15 + 1.1 * math.sin(6 * e) * e)
    if hat > .01: q = {**q, 'helmet': q['helmet'] + A(0, hat)}
    if hat > .2: hair(c, S, q)
    head(c, S, q, {**st, 'helmet': True})
    if T > b['blow1'] + .5: e = back(seg(T, b['blow2'] + .1, .35)); [arm_free(c, S, q, g_, (2.75, .95) if g_ < 0 else (2.45, .25), .42 if g_ < 0 else .15, wag=.5 * sn(5 * T + g_), e=e) for g_ in (-1, 1)]
def hair(c, S, q, seed=880, flat=0.):
    """a side parting, very neat"""
    f = affine(HEAD, q['head']); h = lambda X: S(f(A(X) * K)); o = curve([(-.54, .10), (-.58, .38), (-.42, .66), (-.10, .78), (.26, .74), (.50, .50), (.55, .10), (.47, .22), (.38, .34), (.10, .36), (-.22, .47), (-.44, .28), (-.54, .10)]); c.fill(h(o), (70, 74, 76)); line(c, h(o), 13, WH, seed); line(c, h(curve([(-.22, .47), (.02, .60), (.26, .62)])), 8, WH, seed + 1)

# ---------------------------------------------------------------- nailed to the garage: the green exit sign is seen in every picture, the thin red pipe runs above it
def _tr(T): i = int(np.clip(M.SRCF(T) - PF0, 0, len(PIPE) - 1)); u = T * F - round(T * F); j = int(np.clip(i + (1 if u > 0 else -1), 0, len(PIPE) - 1)); return PIPE[i] * (1 - abs(u)) + PIPE[j] * abs(u) if V.R['fr'][min(V.R['n'] - 1, V._i(T) + (1 if u > 0 else -1))] != V.R['fr'][V._i(T)] else PIPE[i]
def anchor(T): p = _tr(T); v = M.VIEW(T); return A(v[0, 0] * p[0] + v[0, 2], v[1, 1] * p[1] + v[1, 2])
def pipe_y(T, X): """canvas height of the real thin pipe at canvas x"""; p = _tr(T); v = M.VIEW(T); x = (np.asarray(X, float) - v[0, 2]) / v[0, 0]; return v[1, 1] * (p[2] + p[3] * (x - p[0])) + v[1, 2]
_nl = {}
def nail(T):
    """how far the garage has moved in the picture since the deal began (stage units at size .8). Until he lands the three stacks stay whole in the picture: sideways only the tremble of the hand; from the landing on he is nailed to the pipe"""
    if 'v' not in _nl:
        n = np.arange(V.R['n']); p = np.stack([_tr(i / F) for i in n])[:, :2]; p = np.stack([np.convolve(np.pad(p[:, j], 2, 'edge'), (.1, .2, .4, .2, .1), 'valid') for j in (0, 1)], 1); r = V._i(44.); d = (p - p[r]) * .8 / 200 * A(1, -1); k = np.exp(-.5 * (np.arange(-40, 41) / 14.) ** 2); k /= k.sum(); i0, i1 = V._i(B_['w5']), V._i(LAND); x = d[:, 0]; lo = np.convolve(np.pad(x, 40, 'edge'), k, 'valid'); a = np.clip((n - V._i(B_['tell'])) / 6, 0, 1); hx = x * (1 - a) + (x - lo + lo[V._i(B_['tell'])] * .0) * a; hx[i1:] = hx[i1] + .85 * np.tanh((x[i1:] - x[i1]) / .85); zp = np.array([(1920 - float(pipe_y8(i / F, 1080 + 200 * (-3.65 + hx[i])))) / 200 for i in range(V._i(B_['w5']) - 2, i1 + 60)]); z = np.zeros(len(n)); j0 = V._i(B_['w5']) - 2; z[j0:j0 + len(zp)] = zp; z[j0 + len(zp):] = zp[-1]; z[:j0] = zp[0]; k3 = np.array((.1, .2, .4, .2, .1)); z = np.convolve(np.pad(z, 2, 'edge'), k3, 'valid'); _nl['Z0'] = float(z[r]); _nl['v'] = np.c_[hx, z - z[r]]
    u = min(V.R['n'] - 1.001, max(0., T * F)); i = int(u + 1e-6); f = u - i; q = _nl['v']; return q[i] * (1 - f) + q[min(i + 1, len(q) - 1)] * f
def pipe_y8(T, X): """the same at the size the deal is played in (.8), whatever the camera does just now"""; p = _tr(T); md = V.R['md'][V._i(B_['ask'])]; x = (X - .68 * 2160) / .8 + md; return .8 * (p[2] + p[3] * (x - p[0])) + 3840 - 2160 * .8
def pipe_stage(T, x): """height of the real pipe on the nailed stage where he will stand"""; nail(T); return _nl['Z0']
def red(im): x = im.astype(np.float32); d = x[..., 2] - np.maximum(x[..., 0], x[..., 1]); return np.clip((d - 12) / 14, 0, 1) * np.clip((x[..., 2] - 40) / 18, 0, 1)
HW = 17.                                                                    # half the pipe on the canvas at size .8
def pipe_mask(im, T):
    """1 where ink may be seen: not on the red pixels of the real pipe"""
    h, w = im.shape[:2]; p = _tr(T); k = w / 3840; band = np.zeros((h, w), np.uint8); cv2.line(band, (0, int((p[2] - p[3] * p[0]) * k * 16)), (int((w - 1) * 16), int((p[2] + p[3] * (3840 - p[0])) * k * 16)), 255, max(2, int(70 * k)), cv2.LINE_AA, 4); m = red(im) * band.astype(np.float32) / 255; return 1 - cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((max(3, int(14 * k)) | 1,) * 2, np.uint8)), (0, 0), max(.6, 2.4 * k))
def pinch(T, deep=52.):
    """the outline of a cushion gives way where the real pipe holds it, and swells on both sides"""
    z = M.VIEW(T)[0, 0] / .8
    def f(q): d = (q[:, 1] - pipe_y(T, q[:, 0])) / z; g = deep * np.exp(-(d / 46) ** 2) - deep * .40 * np.exp(-((np.abs(d) - 124) / 56) ** 2); s = np.sign(q[:, 0].mean() - q[:, 0]) * np.clip(np.abs(q[:, 0].mean() - q[:, 0]) / 90, 0, 1); return q + np.c_[s * g, 0 * g]
    return f
def groove(c, T, polys):
    """the rubber closes over both edges of the pipe"""
    hw = HW * M.VIEW(T)[0, 0] / .8
    for i, q in enumerate(polys):
        q_ = np.float32(q); X = np.linspace(q[:, 0].min() - 4, q[:, 0].max() + 4, 90); Y = pipe_y(T, X); in_ = np.array([cv2.pointPolygonTest(q_, (float(x), float(y)), False) > 0 for x, y in zip(X, Y)]); j = np.nonzero(in_)[0]
        if len(j) < 8: continue
        x, y = X[j[0]:j[-1] + 1], Y[j[0]:j[-1] + 1]; u = np.linspace(0, 1, len(x)); b = np.sin(pi * u) ** .6
        for g in (-1, 1): line(c, np.c_[x, y + g * (hw + 5 + 9 * (1 - b))], 6 + 8 * b, WH, 1500 + 10 * i + g, boil=.5)
def behind_pipe(c):
    """what is drawn inside stays behind the real pipe (a measuring tool that draws without footage sees it all)"""
    import contextlib, world; return world.get().behind(c, pipe_mask) if getattr(M.office(), 'im', None) is not None else contextlib.nullcontext()
def held(c, S, q, k, u, T, names=PARTS, tight=None, back_=True):
    """the cushions behind the real pipe: its pixels stay in front, the rubber gives way and closes over its edges"""
    md = pinch(T); f = q['head'].mean(0)
    with behind_pipe(c):
        back_ and c.fill(S(ell(*f, 2.3, 2.4)), CARD)
        for v in names: rubber(c, S, q[v], k.press(v, u), 100 + 70 * PARTS.index(v), tight=1. if tight is None else tight[v], mod=md, bag=(k, v, u))
    groove(c, T, [md(S(I.round_(q[v]))) for v in names if v[:5] in ('belly', 'sleev')])
CUT5 = (V._i(B_['lookat'] - .25) - .5) / F                                  # between two frames, so that no open shutter sees both shots
# ---------------------------------------------------------------- no
def feet(c, S, q, turn=0.):
    """two small shoes, squeezed out at the bottom"""
    for j, (n, g) in enumerate((('bellyL', -1), ('bellyR', 1))): a, b = q[n], q['bellyC']; d = np.hypot(*(a[:, None] - b[None]).transpose(2, 0, 1)); co, si = cs(turn), sn(turn); low = (a @ A(si, -co)) - 40 * (d.min(1) > .16); i = int(np.argmax(low)); shoe(c, S, a[i] + A(g * .02 * co + .10 * si, -.10 * co), g, 1450 + j, turn)
def turn_of(q): return I.rigid(HEAD, q['head'])[2]
def sign_no(c, S, P, w, h, seed):
    import inflate_security as D; f0 = turned(D.plate(w, h), P); f = lambda X: S(f0(X)); q = f(I.round_(D.plate(w, h))); c.fill(q, CARD); line(c, closed(q), 17, RED, seed); m = .62; X = A([(-w * m / 2, h * .37), (w * m / 2, h * .37), (w * m / 2, -h * .37), (-w * m / 2, -h * .37)]); e = f([(-1, 0), (1, 0)]); X = -X if w < 3 and e[1][0] < e[0][0] else X; c.words('NO', f(X), 1, RED, fit=True)      # upside down a NO reads ON: the first block tumbles over, its word is printed the other way up then
@shot(B_['w5'] - .5, B_['lookat'] - .25, dim=DIMS)
@flow.shutter(3)
def no_(c, t):
    T = c.T; b = B_
    if not b['w5'] - .02 <= T < CUT5: return
    k = I.take('if_s5'); u = T - b['w5']; q = k.at(u); S = Stage(); hit = (b['no'] + .05, b['fk'] + .06); a = turn_of(q); h = max([0.] + [math.exp(-(T - x) / .20) for x in hit if T >= x]); st = dict(visor=0., gaze=keys(T, (hit[0] - .2, (.7, -.8)), (hit[0] - .05, (.6, -1)), (hit[0] + .5, (.6, -1)), (hit[0] + .7, (.7, -.8))), smile=.7 - 1.2 * h, open=.5 * h if h > .3 else 0., lid=max([.96 * (h > .35)] + [math.exp(-((T - x) / .05) ** 2) for x in (hit[0] + .62, hit[1] + 1.28)]), brow=(.2 + .3 * h, .2 + .9 * h))
    held(c, S, q, k, u, T); collar(c, S, q); chest(c, S, q, .1, a); head(c, S, q, st); arm_free(c, S, q, -1, wag=h + .3 * sn(3 * T), turn=a); arm_out(c, S, k, u, (2.55 + .35 * h, .10 - .2 * h), .1, turn=a)
    feet(c, S, q, a)
    for i, (w, h_) in enumerate(((2.5, 1.45), (3.3, 1.9))): T > hit[i] - .24 and T < hit[i] + 1.1 and sign_no(c, S, q[f'no{i}'], w, h_, 1300 + 20 * i)
# ---------------------------------------------------------------- the deal
def bricks(c, S, x, z, n, col=WH, seed=0, per=4, a=1.):
    """n equal bricks, four across, laid from the bottom left. x = left edge, z = the line they stand on"""
    bw, bh = .5, .25; full, rest = divmod(n, per); H_ = full * bh; E = [(x, z), (x + per * bw, z), (x + per * bw, z + H_)] + ([(x + rest * bw, z + H_), (x + rest * bw, z + H_ + bh), (x, z + H_ + bh)] if rest else [(x, z + H_)]); thin = tuple(int(v * .42) for v in col); c.fill(S(E), CARD)
    for r in range(1, full + (1 if rest else 0)): line(c, S([(x + .03, z + r * bh), (x + per * bw - .03, z + r * bh)]), 5.5, thin, seed + r, boil=.4)
    for r in range(full + (1 if rest else 0)):
        for q in range(1, per if r < full else rest): sh = .06 * (1 if r % 2 else -1); line(c, S([(x + q * bw + sh, z + r * bh + .02), (x + q * bw + sh, z + (r + 1) * bh - .02)]), 5.5, thin, seed + 60 + 5 * r + q, boil=.4)
    e = S(E + E[:1]); [line(c, e[i:i + 2], 15, col, seed + 200 + i) for i in range(len(E))]
def label(c, S, text, x, z, p, col=WH, size=.5, sub=None): p > 0 and ti.Text(text, size).draw(c, (S.o[0] + S.k * x, 0, S.o[1] + S.k * z), p, col); sub and p > .6 and ti.Text(sub, size * .5).draw(c, (S.o[0] + S.k * x, 0, S.o[1] + S.k * (z - size * .72)), cl(p * 2.5 - 1.5), col)
def dropin(T, t0, h=9.): """something heavy comes down and sits after one small hop"""; u = (T - t0) / .34; return h * (1 - u * u) if u < 1 else .16 * abs(math.sin(min(pi, (u - 1) * 4.6)))
X10, X13, X4 = -2.0, .22, 2.44                                             # left edges of the three stacks: ten million, 1.3 a year, 4 a year. All in the same bricks
def face6(T):
    b = B_; land = LAND; up = (.95, .75); stare = (.95, -.85); G = [(b['lookat'], (.7, -.8)), (b['lookat'] + .3, (1, -.1)), (b['ask'] + .6, (1, .2)), (b['ten'] + .2, up), (b['ten'] + 1., up), (b['ten'] + 1.3, stare), (b['m13'] - .15, stare), (b['m13'] + .05, up), (b['m13'] + .4, (1, -.2)), (b['yr13'] + .5, (1, -.2)), (b['yr13'] + .8, stare), (b['m4'] - .1, stare), (b['m4'] + .1, up), (b['m4'] + .4, (1, .1)), (b['profit'], (1, -.25)), (b['free'] - .1, (1, -.2)), (b['free'] + .1, (1, .15)), (b['flow'] - .15, (1, .15)), (b['flow'] + .05, (1, .35)), (b['tell'], (1, .4)), (b['sec'] + .16, (0, 0)), (b['sec'] + .30, (1, .10)), (b['sec'] + .80, (1, .10)), (b['sec'] + .92, (0, -.05)), (b['sec'] + 1.38, (0, -.05)), (b['sec'] + 1.50, (1, .10)), (b['sec'] + 1.76, (1, .10)), (b['sec'] + 1.86, (0, -.05)), (GAS - .1, (0, -.05)), (GAS + .5, (.6, -.8)), (land - 1.0, (.3, -1.)), (land + .10, (0, -1.)), (land + .26, (.95, -.30)), (land + .80, (.95, -.30)), (land + .95, (0, -1.)), (land + 1.55, (0, -1.)), (land + 1.68, (.95, -.30)), (land + 4, (.95, -.30))]
    s = dict(gaze=keys(T, *G), smile=.6, visor=0., lid=0., brow=(.15, .15)); s['lid'] = max(math.exp(-((T - x) / .055) ** 2) for x in (b['ask'], b['ten'] + 1.15, b['yr13'] + .7, b['free'] + .45, b['flow'] + .35, b['sec'] + .90, b['sec'] + 1.53, land + .20, land + .62)); rise = seg(T, b['free'], .2) * .5 + seg(T, b['flow'], .2) * .6; s['brow'] = (.15 + rise, .15 + .5 * rise)
    s['smile'] = .6 - .9 * seg(T, b['flow'] - .2, .4) + .5 * seg(T, land + .25, .25) + .7 * seg(T, land + 1.62, .2); s['visor'] = back(seg(T, GAS - .42, .24)); s['yaw'] = keys(T, *[(t_ + .05, g_[0]) for t_, g_ in G]) * (.35 + .65 * seg(T, b['sec'], .1)); s['open'] = .14 * seg(T, b['flow'] + .2, .2) * (1 - seg(T, GAS, .3)); sg_ = seg(T, GAS + .1, .5) * (1 - seg(T, land - .1, .3)); s['lid'] = max(s['lid'], .34 * sg_); s['brow'] = (s['brow'][0] - .3 * sg_, s['brow'][1] + .5 * sg_); return s
import inflate_security as BK; GAS = BK.GAS(B_); V.MUTE.append((B_['sec'] + .04, B_['btw'] - .06)); LAND = GAS + BK.BREATH; JC = B_['job'] + .10
@shot(B_['lookat'] - .75, JC, dim=DIMS)
@flow.shutter(3)
def deal(c, t):
    T = c.T; b = B_; T0 = b['lookat'] - .25
    if not CUT5 <= T < JC or b['tell'] - .10 <= T < b['sec'] + .04: return
    k = I.take('if_s6'); u = T - T0; q = k.at(u); n = nail(T) * ease((T - T0) / .8); near = alone_(T); f = q['head'].mean(0)
    S = aim(f, (-1.30, .75), 3.0) if near else Stage(*n); st = face6(T); tight = {k_: 1 - .9 * seg(T, GAS + d, .9) for k_, d in BK.ORDER.items()}
    names = [v for v in PARTS if abs(I.area(q[v])) > .22]
    if near: c.fill([(-50, -50), (2210, -50), (2210, 3890), (-50, 3890)], CARD); kp = c.im.copy(); INK[0] = 0.; ball(c, S, k, u, {**st, 'mirror': 1 - seg(T, GAS - .46, .1)}, order=names, sw=.06 * sn(2 * T), suit=False); INK[0] = 1.; line(c, S([(X10, -7), (X10, 9)]), 15, WH, 1399); bricks(c, S, X10, GROUND, 100, WH, 2000); T > b['btw'] - .1 and flow.clear_band(c, kp, T); return
    if T > GAS + .5: small(c, S, k, u, {**st, **{'tight_' + v: 0. for v in ('vest', 'band', 'ring', 'knee')}})
    held(c, S, q, k, u, T, names, tight, T < GAS + .6)
    if T < GAS + 1.6: feet(c, S, q)
    if T < GAS + 2.3: collar(c, S, q)
    if T < GAS + 2.4: chest(c, S, q, .06 * sn(2 * T))
    arm_free(c, S, q, -1, wag=.3 * sn(3 * T), e=1 - ease((T - b['lookat'] - .1) / .7))
    tk = ease((T - GAS - 1.5) / 1.4); wr = keys(T, (b['lookat'] + .2, (2.55, .10)), (b['lookat'] + 1.0, (.62, -2.15))); fr = keys(T, (b['lookat'] + .2, (.45, -.12)), (b['lookat'] + 1.0, (.12, -.52))); bs = A(.62, -1.15)
    if tk <= 0: arm_out(c, S, k, u, wr, keys(T, (b['lookat'] + .2, .1), (b['lookat'] + 1.0, -1.2)), base=bs, fr=fr, fa=-.04 + .03 * sn(2.2 * T))
    head(c, S, q, st)
    if tk > 0:                                                               # the form is the last thing he holds in front of him. Then he lets it go
        p1 = q['body'].mean(0) + A(0, .52); p0 = f + A(wr) + A(fr); fk = 1 - .26 * tk; fl = max(0., T - DROP); pf = p0 + (p1 - p0) * tk + A(.30 * math.sin(5 * fl) * min(1, fl * 3), -3.4 * fl ** 1.7); fl < 1.2 and form(c, S, pf, (-.04 + .03 * sn(2.2 * T)) * (1 - tk) + .5 * math.sin(6 * fl) * min(1, fl * 2), fk)
        op = ease(fl / .25); g_ = lambda k_, s_: mitten(c, S, q['arm' + k_][-1] + A(s_ * .12 * (1 - op), 0), (0. if s_ < 0 else pi) * (1 - op) + (-pi / 2 + s_ * .35) * op + s_ * .25 * (1 - op), 1.30, 700 + 20 * (s_ > 0), flip=1 if s_ < 0 else -1, grip=.6 * (1 - op)); g_('L', -1); e_ = ease((T - GAS - 1.5) / .55); (g_('R', 1) if e_ >= 1 else mitten(c, S, (f + A(wr)) * (1 - e_) + (q['armR'][-1] + A(.12, 0)) * e_, -1.2 * (1 - e_) + (-pi + .25) * e_, 1 + .30 * e_, 720, flip=1 if e_ < .5 else -1, grip=.55))
    if GAS - .02 < T < GAS + BK.BREATH - .2:                                 # the air, out of the valve on his shoulder
        e0 = 1 - seg(T, GAS + 2.6, .9)
        for j_ in range(3): e = (T * 2.2 + j_ / 3) % 1; p0 = f + A(-1.0, 1.25); d = A(-.45 - .2 * j_, .80 - .14 * j_); z = curve([p0 + d * (.4 + 1.1 * e), p0 + d * (.62 + 1.1 * e) + A(-.07, -.05), p0 + d * (.85 + 1.1 * e)]); line(c, S(z), 9 * math.sin(pi * e) * e0, GREY, 1700 + j_)
    sl = 9. * (1 - ease((T - b['lookat'] - .05) / 1.35)) if T < b['lookat'] + 1.4 else 0.
    tw = 5.6 + (X10 - 5.6) * ease((T - b['lookat'] - .05) / 1.35); line(c, S([(tw, GROUND), (max(tw, 5.6), GROUND)]), 15, WH, 1400); bricks(c, S, tw, GROUND, 100, WH, 2000); label(c, S, '10M', tw + 1.0, GROUND + 6.45, seg(T, b['ten'] - .10, .45), WH, .62)
    if T > b['m4'] - .34: bricks(c, S, X4, GROUND + dropin(T, b['m4']), 40, GRN, 2600); label(c, S, '4M', X4 + 1.0, GROUND + 2.5 + 1.05, seg(T, b['m4'] + .25, .4), GRN, .62, 'A YEAR')
    if T > b['m13'] - .34:                                                   # the block of one year walks over and lies down in the four: once, twice, three times
        L_ = WALK; up = .8125; x = keys(T, (L_[0] - .62, X13), (L_[0] - .10, X4), (L_[3], X4), (L_[3] + .55, X13)); lv = up * (ease((T - L_[1] + .34) / .30) + ease((T - L_[2] + .34) / .30)) * (1 - ease((T - L_[3]) / .5)); hop = .30 * math.sin(pi * seg(T, L_[0] - .62, .62)) + .16 * sum(math.sin(pi * seg(T, x_ - .34, .34)) for x_ in L_[1:3]) + .30 * math.sin(pi * seg(T, L_[3], .55))
        for i_ in range(3): p_ = seg(T, L_[i_], .10); z_ = GROUND + up * i_; p_ > 0 and [line(c, S(e), 17, WH, 2900 + 5 * i_ + m_) for m_, e in enumerate(([(X4, z_), (X4 + 2, z_)], [(X4 + 2, z_), (X4 + 2, z_ + up)], [(X4 + 2, z_ + up), (X4, z_ + up)], [(X4, z_ + up), (X4, z_)]))]
        bricks(c, S, x, GROUND + dropin(T, b['m13']) + lv + hop, 13, WH, 2300); label(c, S, '1.3M', X13 + 1.0, GROUND + .85 + 1.05, seg(T, b['m13'] + .25, .45), WH, .62, 'A YEAR')
DROP = LAND + 1.30
WALK = (V.at('year', 0, B_['yr4']) + .04, B_['profit'] + .06, B_['free'] + .06, B_['flow'] + .16)
# ---------------------------------------------------------------- he goes home, the vest stays
def standing(x, z, T, walk=0., stride=.0, turn=0.):
    """his body without any gear, as the bakes would give it. walk = steps taken so far, stride = how far apart the feet go (his own measure)"""
    o = A(x, z); bob = .035 * abs(math.sin(pi * walk)) * (stride > 0); q = {}
    for n in ('body', 'head'): q[n] = (REST[n] / K @ A([(cs(turn), sn(turn)), (-sn(turn), cs(turn))]) + A(0, bob)) * K + o
    for j, (n, g) in enumerate((('L', -1), ('R', 1))):
        ph = pi * (walk + j); fx = stride * math.cos(ph); fz = .20 * max(0., math.sin(ph)) * (stride > 0); hip = A(g * .20, 1.0 + bob); ft = A(g * .16 + fx, .14 + fz); kn = (hip + ft) / 2 + A(-.10 * (stride > 0) * (1 if fz > 0 else .3), .02); q['leg' + n] = A([hip, kn, kn * .4 + ft * .6, ft]) * K + o
        sw = -stride * .9 * math.cos(ph); q['arm' + n] = A([(g * .50, 1.88 + bob), (g * .66 + sw * .3, 1.55 + bob), (g * .72 + sw * .6, 1.28 + bob), (g * .74 + sw, 1.02 + bob)]) * K + o
    return q
def bag(c, S, p, seed=1600): f = lambda X: S(A(p) + A(X) * K); q = f([(-.34, -.10), (.34, -.10), (.34, -.56), (-.34, -.56)]); c.fill(q, CARD); line(c, closed(q), 13, WH, seed); line(c, f(curve([(-.13, -.10), (-.12, .03), (.12, .03), (.13, -.10)])), 11, WH, seed + 1); line(c, f([(-.34, -.30), (.34, -.30)]), 8, GREY, seed + 2); line(c, f([(0, -.27), (.01, -.33)]), 13, WH, seed + 3)
THEY = B_['they']; TB = B_['nothing'] - .85
def last_y(T, X):
    """canvas height of the real pipe of the last scene at canvas x"""
    e = LASTP[int(np.clip(M.SRCF(T) - PF0, 0, len(LASTP) - 1))]; v = M.VIEW(T); xs = (np.asarray(X, float) - v[0, 2]) / v[0, 0]; return v[1, 1] * (e[0] + (e[1] - e[0]) * (xs - 298) / 1250) + v[1, 2]
_hk = {}
def hook(T):
    """the place on that pipe where he left his vest, in stage units: it moves with the garage"""
    if 'P' not in _hk: import world; W = world.get(); f1 = 1661; T1 = F_OF(f1); X = 900.; v = M.VIEW(T1); src = ((X - v[0, 2]) / v[0, 0], (float(last_y(T1, X)) - v[1, 2]) / v[1, 1]); e, d = W.ray(T1, src, f1); _hk['P'] = e + d * 16; _hk['T'] = [F_OF(1657), F_OF(1659)]; _hk['x'] = [float(W.canvas(t, _hk['P'])[0][0, 0]) for t in _hk['T']]
    import world; t0, t1 = _hk['T']; x = float(world.get().canvas(max(T, t0), _hk['P'])[0][0, 0]); x = x if T >= t0 else x - (t0 - T) * (_hk['x'][1] - _hk['x'][0]) / (t1 - t0); return A((x - 1080) / 200, (1920 - float(last_y(T, x))) / 200)
def vest_flat(c, S, p, sw, seed=1640):
    """what he wore, empty, on its hanger"""
    f = lambda X: S(A(p) + (A(X) * K) @ A([(cs(sw), sn(sw)), (-sn(sw), cs(sw))]))
    line(c, f(curve([(0, -.02), (.05, .06), (0, .10), (-.05, .05)])), 10, WH, seed + 9); line(c, f([(-.42, -.24), (0, -.02), (.42, -.24)]), 12, WH, seed + 8)
    for j, g in enumerate((-1, 1)): q = f([(g * u, v - 2.18) for u, v in A(REST['vest' + 'LR'[j]]) / K * A(g, 1)]); q = I.round_(q); c.fill(q, CARD); line(c, closed(q), 13, WH, seed + j); [line(c, f(curve([(g * .06, z), (g * .26, z - .03), (g * .46, z)])), 7, GREY, seed + 2 + 3 * j + i) for i, z in enumerate((-.52, -.82))]
def helm_alone(c, S, p, a, seed=1660): helmet_only(c, S, HELM @ A([(cs(a), sn(a)), (-sn(a), cs(a))]) + A(p), seed)
def helmet_only(c, S, H_, seed):
    h = lambda X: S(turned(HELM, H_)(A(X) * K)); k = S.k; out_ = [(-.55, -.17), (-.69, -.13), (-.725, .12), (-.67, .42), (-.47, .70), (-.18, .84), (0, .86), (.18, .84), (.47, .70), (.67, .42), (.725, .12), (.69, -.13), (.55, -.17)]; arch = [(.535, .08), (.46, .27), (.25, .375), (0, .40), (-.25, .375), (-.46, .27), (-.535, .08)]; o, r_ = curve(out_), curve([out_[-1]] + arch + [out_[0]]); vis = curve([(-.60, .10), (-.56, -.18), (-.32, -.31), (0, -.34), (.32, -.31), (.56, -.18), (.60, .10)]); c.fill(h(np.r_[vis, curve(arch)]), (34, 31, 28)); line(c, h(vis), 10 * k, WH, seed + 7); c.fill(h(np.r_[o, r_]), CARD); line(c, h(o), 15 * k, WH, seed); line(c, h(r_), 12 * k, WH, seed + 1); line(c, h([(.30, .22), (.20, -.10)]), 7 * k, GREY, seed + 8); line(c, h(curve([(-.05, .86), (-.10, 1.02), (.10, 1.02), (.05, .86)])), 9 * k, WH, seed + 9); [line(c, h(curve([(g * .10, .41), (g * .115, .62), (g * .10, .835)])), 8 * k, GREY, seed + 3 + g) for g in (-1, 1)]
@shot(TB - .5, tEnd + .2, dim=DIMS)
@flow.shutter(3)
def home(c, t):
    T = c.T; b = B_
    if T < TB - .02: return
    S = Stage(); k = I.take('if_s8'); u = T - (THEY - .5); H0 = hook(T); on = T > THEY - .05; go = TB + .30; w_ = max(0., T - go); w_ = w_ - .20 * (1 - math.exp(-w_ / .20)); x = -2.1 - 3.15 * w_; z = (1920 - float(last_y(T, 1080 + 200 * x))) / 200 - .02
    if u >= 0 and T < THEY + .55: sw = .16 * sn(5 * T) * (1 if not on else .4); vest_flat(c, S, H0 + A(0, .02), sw); helm_alone(c, S, H0 + A(1.15, -1.05), -.15 + sw)
    if x > -7.3:
        q = standing(x, z, T, w_ * 2.1, .27 * min(1, w_ * 6)); wv = seg(T, TB - .1, .1) * (1 - seg(T, go + .75, .2))
        if wv > 0: a_ = .9 + .40 * sn(12 * T); p = A([(.50, 1.88), (.80, 1.86), (1.02, 2.12), (1.02 + .34 * cs(a_ + .5), 2.12 + .40 * sn(a_ + .5))]) * K + A(x, z); q['armR'] = q['armR'] * (1 - wv) + p * wv
        st = dict(visor=None, helmet=False, gaze=keys(T, (go + .55, (.95, -.25)), (go + .75, (-1, -.1))), yaw=keys(T, (go + .55, .9), (go + .78, -1.)), smile=1., brow=(.25, .1), lid=math.exp(-((T - go - .62) / .05) ** 2)); small(c, S, None, 0, st, hold=q); bag(c, S, q['armL'][-1]); hands(c, S, q, k=1.30); hair(c, S, q); head(c, S, q, st)
    if on:
        Q = k.at(u); f = Q['head'].mean(0); cg = seg(T, THEY + .25, .3); names = [n for n in PARTS if abs(I.area(Q[n])) > .10]; names and c.fill(S(ell(*f, 2.3 * cg, 2.4 * cg)), CARD); [rubber(c, S, Q[n], k.press(n, u), 100 + 70 * PARTS.index(n), bag=(k, n, u)) for n in names]
        if cg > .4: inn = collar(c, S, Q); c.fill(inn, (9, 7, 5))
        up = back(seg(T, tEnd - .42, .26))
        if up > .02:                                                         # and he is in it again: next working day
            d_ = A(0, -2.1 * (1 - up)); H_ = {'head': Q['head'] + d_, 'helmet': Q['helmet'] + d_}; fr_ = lambda: rubber(c, S, Q['bellyC'], k.press('bellyC', u), 100 + 70 * PARTS.index('bellyC'), bag=(k, 'bellyC', u)); chest(c, S, H_, 0., front=fr_); head(c, S, H_, dict(visor=0., gaze=(.45, -.95), smile=-.55, brow=(.45, 1.))); up < .97 and fr_(); ar = ease(seg(T, tEnd - .20, .17)); ar > .05 and arm_out(c, S, k, u, (1.45 + 1.10 * ar, -.30 + .40 * ar), .1, fk=.25 + .75 * ar); arm_free(c, S, H_, -1, e=ar)
