"""The reel "wheel": a machine made of one man, busy, and nothing moves. A drum with twenty live prints of him turns by exactly one print a frame, so it seems to stand; it tires, smears, dies; one of the twenty speaks on; a click, and everything stands still again at full speed = the first frame.
Machine, lamp and lens: ../lab/wheel_room.py (traced); law of the wheel: ../lab/wheel.py, wheel.md.
    python3 r_wheel.py pics W/N                      the prints from the take (room behind him taken down, 1400 wide) -> $LF/pics
    python3 r_wheel.py cut W/N                       his full-size cut-out for the shot in front of the dead wheel -> $LF/cutw
    python3 r_wheel.py still OUT.jpg N [N ...]       SIZE=540 smaller; SPP=16
    python3 r_wheel.py strip OUT.jpg N0 N1 COUNT COLS
    python3 r_wheel.py draft W/N ; draftjoin OUT.mp4    silent, quarter size, frame numbers
    python3 r_wheel.py part W/N ; join OUT.mp4       1080 x 1920 with his voice (resumable, 24 frames a piece)
    python3 r_wheel.py voice OUT.wav ; map           sound alone ; list of interrupts and the longest gaps"""
import functools, json, math, os, subprocess as sp, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab', HERE + '/../longform']
import cv2, numpy as np, wheel as WL, wheel_room as R, grade as GR, study as Y
cv2.setNumThreads(1); LF = os.environ['LF']; F = 24000 / 1001; SRCV = os.environ['SRC']
# ---------------------------------------------------------------- cut: frames of clean.mp4 (edges read on the sound, 40 ms steps)
PRE = 5                                                                     # he looks at us before he speaks; the take runs on from the last frame of the reel, so the loop has no seam
SEG = [(874, 874 + PRE), (330, 479), (17, 82), (94, 137), (183, 230), (251, 278), (479, 670), (672, 696), (702, 745), (776, 873)]
S0 = np.cumsum([0] + [b - a for a, b in SEG]).tolist(); NF = S0[-1]; SRC = [f for a, b in SEG for f in range(a, b)]; A_, B1, B2, C1, C2, D_, Q_, E_, F_ = S0[1:10]      # first frames of the pieces; Q_ = his pause
def at(f, seg): """frame of the take, in piece seg -> frame of the reel"""; return S0[seg] + f - SEG[seg][0]
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * u * (u * (6 * u - 15) + 10)
lerp = lambda a, b, u: a + (b - a) * u
# ---------------------------------------------------------------- speed of the drum, in prints a frame
T1, T2, T3, BURN, DEAD, CLICK, LOCK = D_ + 8, D_ + 42, D_ + 76, D_ + 122, D_ + 182, F_ + 62, F_ + 69      # tired / more tired / more tired / burn out / stands / starts / full speed
_, V = WL.speeds([(0, 1.), (T1, 1.), (T1 + 10, .985), (T2, .985), (T2 + 8, .965), (T3, .965), (T3 + 10, .94), (BURN, .94), (BURN + 12, .08), (BURN + 40, .045), (DEAD, 0.), (CLICK, 0.), (LOCK - 1, .95), (LOCK, 1.), (NF, 1.)]); V = V[:NF]
SW1, SW2 = BURN + 6, LOCK - 3                                               # here a whole print passes in one open shutter: the strip can change unseen
PHI = np.zeros(NF); PHI[1:SW1] = np.cumsum(V[:SW1 - 1]); PHI[SW1:SW2] = np.cumsum(np.r_[0, V[SW1:SW2 - 1]]); PHI[SW1:SW2] += 1000 - PHI[DEAD]; PHI[SW2:] = np.cumsum(np.r_[0, V[SW2:NF - 1]]); PHI[SW2:] += NF - 1 - PHI[NF - 1]      # at rest print 1000 stands upright in front; at the end print n in frame n
STILL = 648; STEPJ = 3                                                      # the dead prints: him in the sentence that killed the wheel
def content(n):
    """strip number -> frame of the take, for the strip that hangs on the drum in frame n"""
    if n < SW1:
        I = np.interp; js = PHI[:SW1]
        def c(j):
            if j < 0: return SEG[-1][1] + PRE - 5 + int(j) if False else max(776, 873 + int(j) + 1)      # what came before the first frame: the end of the reel
            m = int(round(float(I(j, js, np.arange(SW1))))) if j <= js[-1] else SW1 - 1 + int(round(j - js[-1])); return SRC[min(m, Q_ - 1)]
        return c
    if n < SW2: return lambda j: SRC[n] if (n >= F_ and j == 1000) else int(np.clip(STILL + STEPJ * (j - 1000), 600, 669))
    return lambda j: SRC[int(j)] if j < NF else 874 + min(int(j) - NF, 7)
# ---------------------------------------------------------------- prints
CW, CH, CX0, CY0 = 2803, 2060, 548, 64; PW, PH = 1400, 1029
lin = lambda a: Y.S.lin(a.astype(np.float32) / 255)
def small(f, kind):
    i = 0 if f < 240 else 1 if f < 480 else 2 if f < 686 else 3; c = _cap.get((kind, i)) or _cap.setdefault((kind, i), cv2.VideoCapture(f'{LF}/px/{kind}_{i}.mp4')); a = (0, 240, 480, 686)[i]
    if int(c.get(1)) != f - a: c.set(1, f - a)
    return c.read()[1]
_cap = {}
def guided(I, p, r, e):
    b = lambda x: cv2.blur(x, (2 * r + 1,) * 2); mi, mp = b(I), b(p); a = (b(I * p) - mi * mp) / (b(I * I) - mi * mi + e); return np.clip(b(a) * I + b(mp - a * mi), 0, 1)
def make(im, f, w, h):
    """one print: crop of the 4K picture, he as he is, the bright room behind him taken down and calmed (its marble must not shine like gold)"""
    c = cv2.resize(im[CY0:CY0 + CH, CX0:CX0 + CW], (w, h), interpolation=cv2.INTER_AREA if w < CW else cv2.INTER_LINEAR); m = small(f, 'a')[..., 1].astype(np.float32) / 255; k = 4.; m = cv2.warpAffine(m, np.float32([[w / CW * k, 0, -CX0 * w / CW], [0, h / CH * k, -CY0 * h / CH]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; m = guided(g, np.clip(m, 0, 1), max(2, round(6 * w / 1400)), 2e-3)[..., None]; x = lin(c); l = (x @ Y.LUM)[..., None]; r = (l + (x - l) * .62); r = r * .40 / (1 + 2.2 * l); return R.u8(x * .92 * m + r * (1 - m))
def big(f):
    """frame f of the take at 4K; reads on when the next one is asked for"""
    s = _cap.get('4k')
    if s is None or not (s[1] <= f < s[1] + 40):
        if s: s[0].stdout.close(); s[0].terminate(); s[0].wait()
        s = _cap['4k'] = [sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, f / F - .004):.4f}', '-threads', '1', '-i', SRCV, '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=3840 * 2160 * 3), f, None]
    while s[1] <= f: s[2] = s[0].stdout.read(3840 * 2160 * 3); s[1] += 1
    return np.frombuffer(s[2], np.uint8).reshape(2160, 3840, 3)
@functools.lru_cache(24)
def pic(f):
    p = f'{LF}/pics/{f:04d}.jpg'
    if not os.path.exists(p): os.makedirs(LF + '/pics', exist_ok=True); cv2.imwrite(p + '.t.jpg', make(big(f), f, PW, PH), [cv2.IMWRITE_JPEG_QUALITY, 93]); os.replace(p + '.t.jpg', p)
    a = cv2.imread(p); h = cv2.resize(a, (PW // 2, PH // 2), interpolation=cv2.INTER_AREA); return [None, a, h, cv2.resize(h, (PW // 4, PH // 4), interpolation=cv2.INTER_AREA)]
def need(): return sorted({content(n)(j) for n in range(NF) for j in range(round(PHI[n]) - 7, round(PHI[n]) + 8)})
def prints(n, fine):
    """the prints that can be seen, the front one from the full 4K picture when the lens is close"""
    c = content(n); b = round(PHI[n]); o = {}
    for j in range(b - 7, b + 8): q = pic(c(j)); o[j] = [None, q[1] if abs(j - b) <= 3 else None, q[2], q[3]]
    if fine: f = c(b); o[b][0] = make(big(f), f, CW, CH)
    elif all(v[0] is None for v in o.values()): o = {j: v[1:] for j, v in o.items()}
    return o
# ---------------------------------------------------------------- lens. Every view: yaw, pitch, dist, f, cx, cy, iris, looked-at point
VIEW = dict(object=dict(yaw=30., pitch=-3., dist=4.4, f=1720., cx=345., cy=1192., ap=.035, at=(0, 0, R.R0)),
            him=dict(yaw=0., pitch=0., dist=4.2, f=9080., cx=610., cy=960., ap=.02, at=(0, 0, R.R0)),
            him2=dict(yaw=0., pitch=0., dist=4.2, f=8880., cx=535., cy=960., ap=.02, at=(0, 0, R.R0)),
            machine=dict(yaw=31., pitch=7., dist=12.5, f=2430., cx=590., cy=1045., ap=.045, at=(.2, -.1, .8)),
            axle=dict(yaw=36., pitch=-12., dist=5.6, f=1500., cx=560., cy=1000., ap=.05, at=(.6, .5, 1.7)),
            tired=dict(yaw=-27., pitch=-3., dist=3.7, f=1510., cx=705., cy=1197., ap=.035, at=(0, 0, R.R0)),
            behind=dict(yaw=-24., pitch=6., dist=6.2, f=1500., cx=640., cy=700., ap=.16, at=(0, .3, R.R0 - 1.)),
            alone=dict(yaw=0., pitch=0., dist=3.6, f=5200., cx=528., cy=960., ap=.02, at=(0, 0, R.R0)))
def mix(a, b, u):
    a, b = VIEW[a], VIEW[b]; return {k: (tuple(lerp(p, q, u) for p, q in zip(a[k], b[k])) if k == 'at' else math.exp(lerp(math.log(a[k]), math.log(b[k]), u)) if k in ('f', 'dist') else lerp(a[k], b[k], u)) for k in a}
YEAR, PUSH, NEAR, PULL, WIDE, END = at(386, 1), 98, 138, C1 - 6, C2 + 4, at(809, 9)      # END: "doing what they've been doing", back at the wheel, the camera of the first frame
def view(n):
    if n < B1: u = ez(n, PUSH, NEAR); c = mix('object', 'him', u); g = .012 * sm(n, 0, PUSH) * (1 - u)
    elif n < B2: c = mix('axle', 'axle', 0.); c['yaw'] -= 5 * (n - B1) / (B2 - B1); g = .03 * (n - B1) / (B2 - B1)
    elif n < T3: u = ez(n, PULL, WIDE); c = mix('him2', 'machine', u); g = .022 * min(1., (n - B2) / (PULL - B2)) * (1 - u) + .03 * sm(n, WIDE, T3 + 40)
    elif n < Q_: c = mix('tired', 'tired', 0.); g = .04 * sm(n, T3 - 20, Q_ + 20)
    elif n < E_: c = mix('machine', 'machine', 0.); g = .03 + .01 * (n - Q_) / (E_ - Q_)                      # the same place as before, and nothing turns any more
    elif n < F_: c = mix('behind', 'behind', 0.); g = .02 * (n - E_) / (F_ - E_)
    elif n < END: c = mix('alone', 'alone', 0.); g = .025 * (n - F_) / (END - F_)
    else: c = mix('object', 'object', 0.); g = .012 * (1 - sm(n, END, LOCK + 6))
    c['f'] *= 1 + g; return c
def near(n):
    """1 = he alone fills the picture, 0 = the wheel"""
    return ez(n, PUSH, NEAR) if n < B1 else 0. if n < B2 else 1 - ez(n, PULL, WIDE) if n < T3 else 1. if F_ <= n < END else 0.
# ---------------------------------------------------------------- light
def light(n):
    """one lamp. It tires with the wheel, stays low while it is dead and comes back print by print"""
    u = near(n); m = PULL <= n < T3 or Q_ <= n < E_; W_ = dict(lpow=1.30, lsig=.95, amb=.046, wallg=2.6, lamp=(1.75, 2.75, 5.8)) if m else dict(lpow=1.42, lsig=.70, amb=.045, wallg=2.0, lamp=R.LIGHT['lamp']); H_ = dict(lpow=1.30, lsig=.345, amb=.014, wallg=.45, lamp=R.LIGHT['lamp'])
    L = {k: tuple(lerp(a, b, u) for a, b in zip(W_[k], H_[k])) if k == 'lamp' else lerp(W_[k], H_[k], u) for k in W_}; L.update(bounce=.012, aim=(0., -.10, R.R0))
    if B1 <= n < B2: L.update(lpow=1.35, amb=.044, lsig=1.1, wallg=2.0, lamp=(3., 2.4, 4.8))
    if T3 <= n < Q_: L['lamp'] = (-1.35, 2.2, R.R0 + 2.4)
    if n < Q_: L['lpow'] *= 1 - .20 * sm(n, T1, BURN) - .16 * sm(n, BURN, DEAD)
    if Q_ <= n < E_: L.update(lpow=.92, wallg=2.2)
    if E_ <= n < F_: L.update(lsig=.60, amb=.020, wallg=.5, lpow=.42, lamp=(-1.55, 2.2, R.R0 + 2.3))
    return L
def middle(P_, w):
    """the middle tones of the machine two fifths up: wood, spokes, edge of the floor. What is black stays black, what is white hardly moves"""
    if w <= 0: return P_
    l = cv2.GaussianBlur((P_ @ Y.LUM).astype(np.float32), (0, 0), max(.8, P_.shape[1] / 540)); g = np.clip((l - .0028) / .0095, 0, 1); g = g * g * (3 - 2 * g); h = np.clip((l - .08) / .35, 0, 1); return P_ * (1 + w * g * (1 - .65 * h * h * (3 - 2 * h)))[..., None]
COUNT = [END + k for k in (5, 10, 15, 20)]                           # "doing what they've been doing": one print after the other gets light
def gain(n):
    """light of the single prints: the one in front carries the picture (the lamp hangs above and would favour the one over it); at the end they come back one after the other"""
    b = round(PHI[n]); g = {b + i: .70 + .30 * math.exp(-((b + i - PHI[n]) / .62) ** 2) for i in range(-10, 11)}
    if F_ <= n < SW2:
        for i in range(1, 11):
            for s in (-1, 1): g[b + s * i] *= .07 + .93 * sm(n, COUNT[i - 1], COUNT[i - 1] + 9) if i <= 4 else 1.
    return g
def haze(P_, cam, L, W, H, a=.0011):
    """dust in the beam: how much lamp the ray meets on its way (twelve steps, an eighth of the size)"""
    w, h = W // 8, H // 8; x, y = np.meshgrid((np.arange(w) * 8 + 4 - cam['cx']) / cam['f'], (np.arange(h) * 8 + 4 - cam['cy']) / cam['f']); d = cam['ez'] + x[..., None] * cam['ex'] - y[..., None] * cam['ey']; d /= np.linalg.norm(d, axis=-1, keepdims=True); La = np.float64(L.get('lamp', R.LIGHT['lamp'])); ax = np.float64(R.LIGHT['aim']) - La; nrm = np.linalg.norm(ax); ax /= nrm; o = np.zeros((h, w)); far = cam['fd'] + 1.
    for i in range(12): t = (i + .5) / 12 * far; v = cam['pos'] + d * t - La; r = np.linalg.norm(v, axis=-1) + 1e-6; c = np.arccos(np.clip(v @ ax / r, -1, 1)) / L['lsig']; o += np.exp(-c * c) * nrm * nrm / (r * r + .6) * far / 12
    o = cv2.resize(cv2.GaussianBlur((o * a * L['lpow']).astype(np.float32), (0, 0), 2), (W, H), interpolation=cv2.INTER_CUBIC); return P_ + np.maximum(o, 0)[..., None] * np.float32((.80, .92, 1.))
# ---------------------------------------------------------------- he in front of the dead wheel
def sm_(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def cut(w, k):
    os.environ['RVMQ'] = 'r50'; import matte; d = LF + '/cutw'; os.makedirs(d, exist_ok=True); a, b = SEG[8]; fr = list(range(a, b)); fr = fr[len(fr) * w // k:len(fr) * (w + 1) // k]
    if all(os.path.exists(f'{d}/{f:04d}.png') for f in fr): return
    M = matte.Matte(); P = np.load(LF + '/face.npz')['p']; s = max(686, fr[0] - 8)
    for f in range(s, fr[-1] + 1):
        im = big(f); m = M(im)
        if f < fr[0]: continue
        i = matte.clean_edge(im, dict(matte=m, L=.45)); m = np.clip(m, 0, 1).astype(np.float32); t = P[f, 10]; X, Y_ = np.meshgrid(np.arange(3840, dtype=np.float32), np.arange(2160, dtype=np.float32)); c = np.exp(-((X - t[0]) / 330) ** 4) * np.clip((t[1] - 20 - Y_) / 60, 0, 1); m = m + (sm_(m, .06, .62) - m) * c      # the crown stands before a ceiling lamp and half drowns in its glare: the net is right about its shape, not about its thickness
        E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2); m = m + (cv2.morphologyEx(m, cv2.MORPH_CLOSE, E(13)) - m) * c; i = (i * (1 - .60 * c * np.clip((t[1] - 130 - Y_) / 80, 0, 1) * sm_(cv2.GaussianBlur(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (0, 0), 1.2).astype(np.float32), 80, 190))[..., None]).astype(np.uint8); y = np.arange(2160, dtype=np.float32)[:, None]; e = P[f, 33, 1]; z = np.clip((y - e + 20) / 60, 0, 1)      # below the eyes nothing of him is thinner than a finger: bright veins of the old wall at ear and shoulder go
        o_ = cv2.dilate(cv2.morphologyEx(cv2.copyMakeBorder(m, 0, 60, 0, 0, cv2.BORDER_REPLICATE), cv2.MORPH_OPEN, E(24))[:2160], E(3)); m = m * (1 - z) + np.minimum(m, cv2.GaussianBlur(cv2.erode(np.minimum(m, o_), E(3)), (0, 0), 1.6)) * z; cv2.imwrite(f'{d}/{f:04d}.jpg', i, [cv2.IMWRITE_JPEG_QUALITY, 95]); cv2.imwrite(f'{d}/{f:04d}.png', (m * 255 + .5).astype(np.uint8))
def front(P_, n, W, H):
    """he, live, large, lit by the same lamp from the upper left; the picture ends below him, so no edge of the take is seen"""
    f = SRC[n]; p = f'{LF}/cutw/{f:04d}'; I = cv2.imread(p + '.jpg')
    if I is None: return P_
    m = cv2.imread(p + '.png', 0); s = .66 * (1 + .02 * (n - E_) / (F_ - E_)) * W / 1080; x, y = 540 * W / 1080 - 1985 * s, H - 2160 * s + 12 * W / 1080; q = 1. if s > .5 else .5; I, m = (cv2.resize(v, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) for v in (I, m)) if q != 1 else (I, m); I = cv2.GaussianBlur(I, (0, 0), max(.01, .42 * q / s)) if s / q < .8 else I; m = cv2.GaussianBlur(m, (0, 0), max(.01, .42 * q / s)) if s / q < .8 else m
    T = np.float32([[s / q, 0, x], [0, s / q, y]]); I = cv2.warpAffine(I, T, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = cv2.warpAffine(m, T, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)[..., None] / 255; yy = np.linspace(0, 1920, H, dtype=np.float32)[:, None, None]; xx = np.linspace(0, 1080, W, dtype=np.float32)[None, :, None]; e = (1 - .84 * np.clip((yy - 1260) / 600, 0, 1) ** 1.1) * (1 - .35 * np.clip((xx - 520) / 560, 0, 1)); I = lin(I); l = (I @ Y.LUM)[..., None]; c = np.clip((I[..., :1] - I[..., 1:2]) / (.10 * l + .004), 0, 1) * .55 * np.clip((1.16 - I[..., 2:] / (I[..., 1:2] + 1e-4)) / .08, 0, 1); I = I + (l - I) * c; return P_ * (1 - m) + I * .86 * e * m      # the blue of the old window goes out of hair and wool, skin and lips are left alone
# ---------------------------------------------------------------- words: (from, to, text, foot of the line, size)
w_ = lambda f, seg: at(f, seg) - 1
TOP, WOOL = 272, 1560                                                       # two seats: over the wheel in the dark, or on his chest when he alone is there. Never on a face, never on an edge
CAP = [(A_ + 3, w_(384, 1), 'they keep doing things', TOP, 51.), (w_(388, 1), PUSH + 5, 'year after year after year', TOP, 51.), (NEAR - 10, B1 - 2, 'and nothing changes', WOOL, 51.),
       (w_(18, 2), w_(50, 2), 'most of the practice owners', TOP, 51.), (w_(50, 2), B2 - 4, 'that I speak to', TOP, 51.), (w_(96, 3), PULL + 4, 'are in this limbo', WOOL, 51.),
       (WIDE - 1, T1 - 2, 'across many small businesses', TOP, 51.), (T1, T2 - 4, 'tired', TOP, 60.), (T2 + 1, T3, 'more tired', TOP, 60.), (T3 + 1, T3 + 27, 'more tired', TOP, 60.),
       (w_(601, 6), w_(626, 6), 'they burn out', TOP, 60.), (w_(626, 6), w_(648, 6), 'and they have to sell', TOP, 51.), (w_(649, 6), Q_ - 4, 'or close down', TOP, 51.),
       (w_(703, 8), F_ - 1, 'because they don\u2019t understand', WOOL, 51.),
       (F_, END, 'they\u2019re not going to|break through their ceiling', WOOL, 51.), (END, CLICK - 1, 'doing what they\u2019ve been doing', TOP, 51.), (CLICK + 1, NF - 3, 'for the last 20 years', TOP, 51.)]
def captions(O, n):
    H, W = O.shape[:2]; k = W / 1080; todo = [c for c in CAP if c[0] <= n < c[1]]
    if not todo: return O
    a, b, t, y, z = todo[-1]; e = lambda u: u * u * (3 - 2 * u); q = e(min(1., (n - a + 1) / 6)) * e(min(1., (b - n) / 6)); L = t.split('|'); z = min([z] + [860 / Y.width(l, 'caption', 100., 1.4) * 100 for l in L]); S_ = np.zeros((H, W), np.float32)      # | = second line, the last one stands on the seat
    for i, l in enumerate(L): A, y0, x0 = Y.mask(l, 'caption', z, 540., y - 78 * (len(L) - 1 - i), 1.4); A = A.astype(np.float32); T = np.float32([[k, 0, x0 * k], [0, k, y0 * k]]); S_ = np.maximum(S_, cv2.warpAffine(cv2.GaussianBlur(A, (0, 0), .42 / k) if k < .9 else A, T, (W, H), flags=cv2.INTER_LINEAR))
    A = S_; g = cv2.GaussianBlur(A, (0, 0), 16 * k); O = O * (1 - .42 * q * np.clip(g * 2.2, 0, 1))[..., None]; return O * (1 - q * A[..., None]) + q * A[..., None] * Y.IVORY
# ---------------------------------------------------------------- one frame
_room = None
def frame(n, W=None, words=True, spp=None):
    global _room; W = W or int(os.environ.get('SIZE', 1080)); H = W * 16 // 9; _room = _room or R.Room(); v = view(n); cam = R.look(size=(W, H), focus=None if B1 <= n < B2 or E_ <= n < F_ else (0, 0, R.R0), **v); L = light(n); k = WL.smear(V[n]); k *= .45 if V[n] > .93 else lerp(.45, 1., sm(V[n], .09, .2)); mid = PHI[n]; open_ = k > .3; fine = W >= 720 and v['f'] / v['dist'] > 1150
    P_ = _room.render((W, H), cam, prints(n, fine), mid, k, phir=mid, kr=max(V[n], 0.), light=L, gain=gain(n), spp=spp or int(os.environ.get('SPP', 20)) * (3 if open_ else 1), tol=.02, seed=n)
    P_ = haze(P_, cam, L, W, H, .0007 / max(1., (L['lsig'] / .5) ** 2) * (1 + .5 * sm(v['dist'], 7., 11.)))
    P_ = middle(P_, .55 * (1 - near(n)) * (.6 if E_ <= n < F_ else 1.))
    if E_ <= n < F_: P_ = front(P_, n, W, H)
    if near(n) > 0: z = sm(math.log(v['f'] / v['dist']), math.log(700), math.log(1500)); yy = np.linspace(0, 1920, H, dtype=np.float32)[:, None, None]; P_ = P_ * (1 - .72 * z * np.clip((yy - 1180) / 640, 0, 1) ** 1.3)      # near him the light dies towards the table: ground for the words
    P_ = np.where(P_ > .62, .62 + .36 * (1 - np.exp(-np.maximum(P_ - .62, 0) / .36)), P_); O = GR.grade(Y.S.enc(P_).astype(np.float32), n, scene_='office'); O = captions(O, n) if words else O; return (np.clip(O, 0, 1) * 255 + np.random.default_rng(n).random(O.shape, np.float32)).clip(0, 255).astype(np.uint8)
# ---------------------------------------------------------------- sound: his voice and the tone of the room
def voice(path):
    w = wave.open(LF + '/final.wav'); sr = w.getframerate(); ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); n = round(NF / F * sr); y = np.zeros((n, ch), np.float32); r = round(.012 * sr)
    for (a, b), s in zip(SEG, S0):
        i, j, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); lo, hi = max(0, i - r // 2), min(len(x), j + r // 2); p = x[lo:hi].copy(); q = np.sin(np.linspace(0, np.pi / 2, r))[:, None]; p[:r] *= q; p[-r:] *= q[::-1]; k0 = k - (i - lo); c = max(0, -k0); p = p[c:]; k0 = max(0, k0); p = p[:n - k0]; y[k0:k0 + len(p)] += p
    o = wave.open(path, 'wb'); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); o.close()
# ---------------------------------------------------------------- pieces, resumable
def pieces(w, k, d, step, size, draw, crf, preset):
    os.makedirs(d, exist_ok=True)
    for a in list(range(0, NF, step))[w::k]:
        p = f'{d}/{a:05d}.mp4'
        if os.path.exists(p): continue
        e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-profile:v', 'high', '-preset', preset, '-threads', '1', '-g', str(step), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
        for i in range(a, min(NF, a + step)): e.stdin.write(draw(i).tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
def glue(d, step, out, sound):
    gone = [a for a in range(0, NF, step) if not os.path.exists(f'{d}/{a:05d}.mp4')]; gone and sys.exit(f'STOP: pieces are missing: {gone}'); l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, NF, step))); v = d + '/v.wav'
    if not sound: sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', '-movflags', '+faststart', out], check=True); return
    voice(v); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i']); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', v, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{NF / F:.5f}', out], check=True)
# ---------------------------------------------------------------- map of interrupts
EVENTS = [(0, 'the wheel, alive, he looks at us'), (A_, 'a cut in the talk runs round the ring'), (A_ + 3, 'words'), (YEAR, 'words'), (PUSH, 'push in until only he is left'), (NEAR - 10, 'words'), (B1, 'cut: hub and spokes, close'), (w_(50, 2), 'words'), (B2, 'cut: he, close, eyes open, words'), (PULL, 'pull back round the machine: spokes, axle'), (C2, 'a cut runs round the ring, the machine stands whole'), (T1, 'spokes and prints creep backwards'), (T2, 'faster, words'), (T3, 'cut: close, from the other side, prints slide down'), (BURN, 'smear'), (BURN + 12, 'paper'), (w_(626, 6), 'words'), (w_(649, 6), 'words, it stops'), (Q_, 'the dead machine, silence'), (E_, 'he speaks, in front of it'), (F_, 'one print lives'), (END, 'cut: back at the wheel, one of twenty is lit, print after print follows'), (CLICK, 'click'), (LOCK, 'lock: stands at full speed')]
def imap():
    print(NF, 'frames', round(NF / F, 2), 's'); e = sorted(EVENTS)
    for (a, t), (b, _) in zip(e, e[1:] + [(NF, '')]): print(f'{a:4d} {a / F:6.2f} s  {t:52s} {(b - a) / F:5.2f} s', '  <-- over 2.5 s' if (b - a) / F > 2.5 else '')
    print('drum: front print at the end of the dead time', PHI[DEAD], PHI[CLICK], '| last frame', PHI[NF - 1], '| .2-.88 without an open shutter:', WL.shutter_check(V, WL.smear))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'pics': w, k = map(int, sys.argv[2].split('/')); q = need(); [pic(f) for f in q[len(q) * w // k:len(q) * (w + 1) // k]]; print(len(q), 'prints')
    elif m == 'cut': cut(*map(int, sys.argv[2].split('/')))
    elif m == 'still': I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack(I), [cv2.IMWRITE_JPEG_QUALITY, 94])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = []
        for x in np.linspace(a, b, c).round().astype(int): i = frame(x, 270); cv2.putText(i, str(x), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
    elif m == 'draft':
        def d(n): i = frame(n, 270).copy(); os.environ.get('CLEAN') or cv2.putText(i, str(n), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); return i
        pieces(*map(int, sys.argv[2].split('/')), LF + '/tmp/draft', 24, (270, 480), d, 16, 'medium')
    elif m == 'draftjoin': glue(LF + '/tmp/draft', 24, sys.argv[2], False)
    elif m == 'part': pieces(*map(int, sys.argv[2].split('/')), LF + '/final', 24, (1080, 1920), frame, 14, 'slow')
    elif m == 'join': glue(LF + '/final', 24, sys.argv[2], True)
    elif m == 'voice': voice(sys.argv[2])
    elif m == 'map': imap()
