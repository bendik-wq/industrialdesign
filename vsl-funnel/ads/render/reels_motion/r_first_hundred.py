"""The reel "first_hundred": an open guest book with 100 empty lines on his desk at night. The first line takes for ever, chores bury the book, then a second book, already full, comes over the desk and pushes it off. Room ../lab/club_aura.py, desk ../lab/study.py, books ../lab/guest_book.py (light and ink apart), grade ../lab/grade.py.
    python3 r_first_hundred.py still OUT.jpg N [N ...]   frames (K=.5 smaller) ;  strip OUT.jpg N0 N1 COUNT COLS
    python3 r_first_hundred.py frames                    frames of the take that are needed ;  cut W/N A-B ...
    python3 r_first_hundred.py map ; check ; part W/N ; join OUT.mp4 ; draft W/N ; draftjoin OUT.mp4 ; voice OUT.wav
With LOOSE=1 missing cut-outs and renders are replaced by the small copy of the take and by the nearest render."""
import functools, json, os, subprocess as sp, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab', HERE + '/../longform']; LF = os.environ['LF']; HOUSE = os.environ.get('HOUSE', os.path.dirname(LF) + '/pro_impossible/tmp')      # the layers of the room, built once, shared
for k, v in (('ROOM', '/club'), ('CLUB', '/club'), ('AURA', '/aura')): os.environ.setdefault(k, HOUSE + v)
import cv2, numpy as np, studio as S, study as Y, neon as N, studio_cut as C, grade as GR, club_aura as A, guest_book as B
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(1); F = 24000 / 1001; Q = S.Q; W, H = 1080, 1920; OW, OH = W * Q, H * Q; lerp = N.lerp; LOOSE = bool(os.environ.get('LOOSE')); bgr = S.bgr
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u ** 3 * (u * (6 * u - 15) + 10)
# ---------------------------------------------------------------- the cut, in frames of clean.mp4; edges read on the spectrogram
FR = [(118, 208), (16, 117), (209, 341), (373, 533)]        # the first hundred, the hardest | cut through ... setting up | skip that, (silence), buy your competitors | an existing company ... the processes, and .2 s of the room
AT = np.cumsum([0] + [b - a for a, b in FR]).tolist(); NF = AT[-1]; SRC = [f for a, b in FR for f in range(a, b)]; A0, B0, C0, D0 = AT[:4]
at = lambda f: next(s + f - a for (a, b), s in zip(FR, AT) if a <= f < b)
HIRE, ADV, SET = B0 + 42, B0 + 64, B0 + 87                  # a sheet lies still on its word
STAND = at(304); GO = STAND - B.PUSH; T1, T2 = at(491), at(511)      # the thick book stands on "Buy"; a page starts to turn on "systems", on "processes"
# ---------------------------------------------------------------- shots. s = his size, te = far edge of the desk, book = view of guest_book.VIEWS, px = his place, blur = how far he is out of focus, big = how much nearer the lens comes to the book
SHOT = [(A0, dict(name='empty', s=(.465, .472), te=930, book='desk', big=(1., 1.012))),
    (A0 + 46, dict(name='line1', book='near', big=(1., 1.05))),
    (B0, dict(name='face', s=(.735, .75), te=1415)),
    (B0 + 29, dict(name='bury', s=(.465, .47), te=930, book='desk', big=(1., 1.01))),
    (C0, dict(name='medium', s=(.66, .675), te=1330)),
    (C0 + 45, dict(name='push', s=(.465, .477), te=930, book='push', big=(1., 1.02))),
    (D0, dict(name='company', s=(.735, .755), te=1420, px=(560, 540))),
    (D0 + 56, dict(name='lamp', s=(.465, .47), te=930, book='desk', big=(1., 1.01))),
    (D0 + 87, dict(name='edge', s=(.42, .424), te=837, book='edge', blur=5., big=(1., 1.03))),
    (at(490), dict(name='turn', s=(.477, .465), te=930, book='turn', big=(1.02, 1.))), (NF, {})]
def shot(n): i = max(k for k, x in enumerate(SHOT[:-1]) if n >= x[0]); return SHOT[i][0], SHOT[i + 1][0], SHOT[i][1]
LIFT = dict(desk=-85., push=-85., turn=-85., edge=-108., near=0.)      # the lens is shifted, so a book that stands higher in the picture is the same render moved up: the captions must stay above the part that the app covers
ROW = 2150                                                  # row of the take that lies on the edge of the desk
_fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[:, C.OVAL, 0], 1)
for a, b in FR: q = PX[a:b]; q[~np.isfinite(q)] = np.nanmedian(q); PX[a:b] = gaussian_filter1d(q, 20, mode='nearest')
def pair(v): return v if isinstance(v, tuple) else (v, v)
def camera(n):
    a, b, o = shot(n); u = (n - a) / max(1, b - a); s0, s1 = pair(o.get('s', .485)); s = lerp(s0, s1, u); r = s / s0; big = lerp(*pair(o.get('big', 1.)), u); te = 960 + (o.get('te', 1015) - 960) * (big if 'book' in o else 1 + 1.2 * (r - 1)); foot = te + (2160 - ROW) * s; px = float(lerp(*pair(o.get('px', 540)), u)); return dict(s=s, px=px, tx=0., tz=Y.HE * (1 - .625 / max(s, .55)) * .6, te=te, foot=foot, face=(px, foot - 1360 * s), dx=0., dy=0., big=big)
# ---------------------------------------------------------------- light, frame by frame
def run(n):
    """the lamp that goes down the written lines: its place on the page, 0 far end .. 1 near end, None = the whole page is lit"""
    a = D0 + 56; return lerp(-.25, 1.35, (n - a) / 34.) if a <= n < D0 + 87 else None
def state(n):
    st = dict(X=.460, strip=1., city=1., win=1., lamp=1., soft=1., wall=1., fill=.10, mirror=.30); nm = shot(n)[2]['name']
    if nm == 'bury': q = .30 * (sm(n, HIRE - 4, HIRE + 4) + sm(n, ADV - 4, ADV + 4) + sm(n, SET - 4, SET + 4)) / 1.0; st.update(strip=1 - .8 * q, lamp=1 - .55 * q, soft=1 - .5 * q, city=1 - .4 * q)      # with every sheet the room loses some light
    if nm == 'push': q = 1 - sm(n, STAND - 5, STAND + 12); st.update(strip=1 - .72 * q, lamp=1 - .5 * q, soft=1 - .45 * q, city=1 - .36 * q)      # with the full book it comes back
    if nm == 'lamp': st.update(strip=.45, lamp=.55, soft=.6, city=.7)
    return st
def expose(n): return {'empty': .74, 'face': .84, 'bury': .70, 'medium': .82, 'push': .72, 'company': .84, 'lamp': .60, 'edge': .56, 'turn': .74}.get(shot(n)[2]['name'], .8)
def book_light(n):
    nm = shot(n)[2]['name']; w = dict(key=1.05, rake=.55, cold=.30, front=.50, env=.10)
    if nm == 'line1': w.update(key=1.0, rake=.35, cold=.25, front=.45, env=.08)
    if nm == 'lamp': w.update(key=.26, rake=.2, cold=.35, front=.22, env=.05)
    if nm == 'edge': w.update(key=.75, rake=1.3, cold=.55, front=.55, env=.05)
    if nm == 'bury': k = 1 - .30 * sm(n, HIRE - 4, SET + 4); w = {a: b * k for a, b in w.items()}
    if nm == 'push': k = lerp(lerp(.70, LOWL, sm(n, GO - 14, GO + 10)), 1., sm(n, STAND - 5, STAND + 12)); w = {a: b * k for a, b in w.items()}
    return w
TINT = dict(key=bgr(1., .885, .76), rake=bgr(1., .92, .82), front=bgr(1., .90, .80), cold=bgr(.55, .74, 1.), env=np.float32((1., 1., 1.)))
# ---------------------------------------------------------------- the book on the desk
def written(n):
    """metres of the name in line 1 that stand there"""
    L = B.length(B.first()); return L * (lerp(.30, .40, n / 46.) if n < A0 + 46 else lerp(.40, .62, (n - A0 - 46) / 44.))
def view_light(D, w): return sum(D[k] * (a * TINT[k]) for k, a in w.items())
def up2(a, h, w): return a if a.shape[:2] == (h, w) else cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
_b = {}
def bare(view, f):
    k = (view, f)
    if k not in _b: D = B.load(*k); _b[k] = {q: cv2.GaussianBlur(D[q], (0, 0), 6) + 1e-4 for q in B.LAMPS}
    return _b[k]
def load(view, f):
    p = f'{B.T}/{view}/{f:05d}.npz'
    if not os.path.exists(p): assert LOOSE, f'missing: {p}'; g = [int(x[:5]) for x in os.listdir(f'{B.T}/{view}') if x.endswith('.npz')]; f = min(g, key=lambda q: abs(q - f))
    return B.load(view, f)
def ground(v, z=0.):
    """for every pixel of the layout the place on a level z above the desk: right, away (metres from the middle of the book)"""
    yy, xx = np.mgrid[v['y'][0]:v['y'][1], 0:1080].astype(np.float32) + .5; d = v['f'] * (v['e'] - z) / np.maximum(yy - v['hz'], 1); return (xx - 540) * d / v['f'] + v.get('x', 0.), d - v['D'] + v.get('cy', 0.)
def pages(nm, n):
    p = {1: ['rule0'], 2: ['rule1'], 11: ['sheet0'], 12: ['sheet1'], 13: ['sheet2'], 5: ['rule0', 'full0'], 6: ['rule1', 'full1']}
    if nm == 'turn':                                        # what lies there: first spread, second, third
        g = lambda q: [f'rule{q}' if q < 2 else 'lines', f'full{q}']; k = 0 if n < T1 + B.TURN else 2; p.update({5: g(k), 6: g(k + 3 if n >= (T2 if k else T1) else k + 1), 3: g(k + 1), 4: g(k + 2)})
        if n >= T2 + B.TURN: p[5] = g(4)
    return p
def lay_book(P, n, c, o):
    """the books on the finished desk: their light, their ink, the shadow they throw on the wood"""
    nm, view = o['name'], o['book']; v = B.VIEWS['pen' if nm == 'empty' else 'turn' if view == 'turn' else view]; h, w = v['y'][1] - v['y'][0], 1080; wt = book_light(n); pg = pages(nm, n); ppm = 4200; mot = 0.
    if view == 'desk': src = ('pen', 0) if nm == 'empty' else ('desk', 6) if nm == 'lamp' else ('desk', 1 if n < HIRE else 3 if n < ADV else 4 if n < SET else 5)
    elif view == 'push': k = n - GO; src = ('push', min(B.PUSH, max(0, k))); X, E = B.way(); mot = (X[min(B.PUSH, k + 1)] - X[k]) if 0 <= k < B.PUSH else 0.
    elif view == 'turn': src = ('turn', n - T1) if T1 <= n < T1 + B.TURN else ('turn', n - T2) if T2 <= n < T2 + B.TURN else ('turn', B.TURN)
    elif view == 'near': src = ('near', 0); ppm = 9600
    else: src = ('edge', 0)
    D = load(*src); L = view_light(D, wt)
    if nm in ('empty', 'bury', 'push', 'line1'): t, tip = B.written(written(n) if nm in ('empty', 'line1') else B.length(B.first()) * .62, ppm); pg[1] = pg[1] + [t]
    K = B.ink(D, pg, ppm); h1, w1 = K.shape[:2]; L = up2(L, h1, w1); idd = D['id']; half = lambda m: cv2.resize(m.astype(np.float32), (w1, h1), interpolation=cv2.INTER_AREA)
    I = np.maximum(L * K, 0); al = half(idd > 0)
    if nm == 'lamp':                                        # a narrow light wanders down the lines
        u = run(n); vv = 1 - half(D['uv'][..., 1] * (idd > 0)) / np.maximum(half(idd > 0), 1e-3); g = np.exp(-((vv - u) / .17) ** 2) * half(np.isin(idd, (5, 6))); g = cv2.GaussianBlur(g, (0, 0), 4); I = I * (1 + 3.1 * g[..., None])
    b = None if view == 'near' else bare('edge', 1) if view == 'edge' else bare('desk', 0)
    if b is not None and h != 960 and view != 'edge': k0 = round((h - 960) * next(iter(b.values())).shape[1] / 1080); b = {q: np.pad(x, ((k0, 0), (0, 0), (0, 0)), mode='edge') for q, x in b.items()}      # the empty desk starts lower: above it there is no desk to be seen
    if b is not None: num = sum((up2(D[k], h1, w1) * (a * TINT[k])) for k, a in wt.items()); den = sum((up2(b[k], h1, w1) * (a * TINT[k])) for k, a in wt.items()); sh = np.clip(num / den, 0, 1.15)
    else: sh = None
    if nm == 'bury': I, al, sh = sheets(n, I, al, sh, wt, v, pg)
    if nm == 'line1':                                       # no room here: the wood of the desk lies in the same picture
        T_, pp = Y.desk_tex(); X, Y_ = ground(v); g = cv2.remap(T_, np.float32((X + .9) * pp), np.float32((.55 - Y_) * pp), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); I = I * al[..., None] + up2(np.float32(np.clip(g, .2, 2.) ** 1.35 * Y.hx('#3C2618') * 1.5), h1, w1) * L * (1 - al[..., None]); al = np.ones_like(al)
    if nm in ('empty', 'line1'): I, al = with_pen(I, al, n, view, v, wt, tip)
    if nm == 'line1':                                       # the lamp is on the point of the pen, the empty lines run out of its light and out of focus
        yy, xx = np.mgrid[0:h1, 0:w1].astype(np.float32) * 1080 / w1; I = I * (.16 + .84 * np.exp(-(np.hypot((xx - 470) * .8, yy - 960) / 640) ** 2.4))[..., None]; k1 = np.clip((yy - 1180) / 300, 0, 1)[..., None]; k2 = np.clip((yy - 1480) / 400, 0, 1)[..., None]; k0 = np.clip((640 - yy) / 500, 0, 1)[..., None]; I = I * (1 - np.maximum(k1, k0)) + cv2.GaussianBlur(I, (0, 0), 2.2) * np.maximum(k1, k0); I = I * (1 - k2) + cv2.GaussianBlur(I, (0, 0), 5.) * k2
    if mot:                                                 # the shutter, each book with its own speed: the thin one is sharp until it is touched
        gx, _ = ground(v, .01); right = up2(np.clip((gx - (X[k] - B.PW - .011)) / .003, 0, 1).astype(np.float32), h1, w1); O_, N_ = 0., 0.
        for dx, m in ((mot, right), (E[min(B.PUSH, k + 1)] - E[k], 1 - right)): kx = int(abs(dx) * v['f'] / v['D'] * SHUT * w1 / 1080) | 1; m = m * al; bl = lambda a: cv2.blur(cv2.blur(a, (kx, 1)), (kx // 2 | 1, 1)) if kx > 2 else a; O_ = O_ + bl(I * m[..., None]); N_ = N_ + bl(m)      # open and shut like a real shutter: soft ends, no double line
        I, al = O_ / np.maximum(N_, 1e-3)[..., None], np.minimum(N_, 1.)
    k = c['big']; q = w1 / 1080.; M = np.float32([[k * Q / q, 0, (540 - 540 * k) * Q + (k / q - 1) * .5 * Q], [0, k * Q / q, (960 + (v['y'][0] + LIFT[view] - 960) * k) * Q]]); W_ = lambda a, bd=0.: cv2.warpAffine(a, M, (OW, OH), flags=cv2.INTER_CUBIC if k * Q / q > .95 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE if bd else cv2.BORDER_CONSTANT)
    a_ = np.clip(W_(al), 0, 1)[..., None]
    if sh is not None: yy = (np.arange(OH, dtype=np.float32) / Q)[:, None, None]; s_ = W_(np.where(al[..., None] < .5, sh, 1.).astype(np.float32), 1); P = np.where(yy >= c['te'], P * np.clip(s_, .05, 1.15), P)
    return P * (1 - a_) + np.maximum(W_(np.float32(I * al[..., None])), 0) * GAIN
LOWL = float(os.environ.get('LOWL', .46))      # the full book comes in half light and gets its lamp when it stands: also calmer for the eyes, print that slides past flickers less
GAIN = 1.22; SHUT = float(os.environ.get('SHUT', .45))      # SHUT: how long the shutter stays open during the push, half of the blur in frames
def sheets(n, I, al, sh, wt, v, pg):
    """the next paper comes over the desk and lies down: cut out of the picture in which it lies, moved along the plane"""
    for i, t in enumerate((HIRE, ADV, SET)):
        if not t - 15 <= n < t: continue
        u = 1 - sm(n, t - 17, t) ** .8; D = load('desk', 3 + i); h1, w1 = I.shape[:2]; K = B.ink(D, pg); J = up2(view_light(D, wt), h1, w1) * K; m = cv2.resize((D['id'] == 11 + i).astype(np.float32), (w1, h1), interpolation=cv2.INTER_AREA); z = .022; X, Y_ = ground(v, z); dx, dy = ((-.62, .10), (.62, .06), (-.64, -.10))[i]; X, Y_ = X - dx * u, Y_ - dy * u; d = Y_ - v.get('cy', 0.) + v['D']; q = w1 / 1080.; mx = (540 + (X - v.get('x', 0.)) * v['f'] / d) * q - .5; my = (v['hz'] + v['f'] * (v['e'] - z) / d - v['y'][0]) * q - .5; mx, my = (up2(a.astype(np.float32), h1, w1) for a in (mx, my)); W_ = lambda a: cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); m1 = W_(m); J1 = W_(J * m[..., None]); high = 1 + 1.5 * u
        s_ = cv2.GaussianBlur(cv2.warpAffine(m1, np.float32([[1, 0, 9 * high * q], [0, 1, 7 * high * q]]), (w1, h1)), (0, 0), 5 * high * q) * .55 * (1 - m1); I = I * (1 - s_[..., None]) * (1 - m1[..., None]) + J1; sh = sh * (1 - s_[..., None]); al = np.maximum(al, m1)
    return I, al, sh
def with_pen(I, al, n, view, v, wt, tip):
    """the pen stands where the line ends: its picture and its shadow, moved with the point"""
    A_, D = (load('near', 0), load('near', 1)) if view == 'near' else (load('pen', 0), load('pen', 1)); h1, w1 = I.shape[:2]; q = w1 / 1080.; pen = cv2.resize((D['id'] == PEN).astype(np.float32), (w1, h1), interpolation=cv2.INTER_AREA); L0, L1 = (up2(view_light(x, wt), h1, w1) for x in (A_, D)); s_ = np.clip(L1 / np.maximum(L0, 1e-3), 0, 1.02)
    def at_(x, y): xm, ym = x - B.PW, B.PH / 2 - y; z = .0036 + float(B.rise(B.PW - x, B.BOOK['thin'])); d = ym - v.get('cy', 0.) + v['D']; return 540 + v['f'] * (xm - v.get('x', 0.)) / d, v['hz'] + v['f'] * (v['e'] - z) / d
    x0, y0 = B.cell(0); r = at_(x0 + .0145 + (.021 if view == 'near' else .030), y0 - .003); p = at_(*tip); M = np.float32([[1, 0, (p[0] - r[0]) * q], [0, 1, (p[1] - r[1]) * q]]); W_ = lambda a, b: cv2.warpAffine(a, M, (w1, h1), flags=cv2.INTER_LINEAR, borderMode=b); m = W_(pen, cv2.BORDER_REPLICATE); s_ = np.where(pen[..., None] > .02, np.nan, s_); s_ = fill(s_, pen); s2 = s_
    if view == 'near':                                      # the shadow on the page goes on to the edge of the page: above it, in the picture it comes from, lies the desk
        pg = cv2.resize((A_['id'] == 1).astype(np.uint8), (w1, h1), interpolation=cv2.INTER_NEAREST) > 0; j = np.argmax(pg, 0) + 4; s2 = np.where((np.arange(h1)[:, None] < j[None])[..., None], s_[np.minimum(j, h1 - 1), np.arange(w1)][None], s_); s_ = np.where(pg[..., None], W_(s2.astype(np.float32), cv2.BORDER_REPLICATE), W_(s_, cv2.BORDER_REPLICATE))
    else: s_ = W_(s_, cv2.BORDER_REPLICATE)
    J = W_(L1 * (2.2 if view == 'near' else 1.), cv2.BORDER_REPLICATE); return I * s_ * (1 - m[..., None]) + J * m[..., None], np.maximum(al, m)
def fill(s_, pen):
    k = np.float32(pen <= .02); a = np.nan_to_num(s_) * k[..., None]; g = lambda x: cv2.GaussianBlur(x, (0, 0), 5); return np.where(k[..., None] > 0, a, g(a) / np.maximum(g(k), 1e-3)[..., None]).astype(np.float32)
PEN = 20
# ---------------------------------------------------------------- him
_px = {}
def small(f):
    """frame f of the small copy (960 x 540), read on in one go as long as the frames follow each other"""
    import pv
    if _px.get('f') != f:
        if not 0 <= f - _px.get('n', -9) < 4: _px.pop('g', None); _px['g'] = pv.frames((f + .01) / F, 568 - f)
        while True:
            g, im, a = next(_px['g'])
            if g >= f: break
        assert g == f, (g, f); _px.update(f=f, n=f + 1, v=(im.copy(), a.copy()))
    return _px['v']
def him(n):
    f = SRC[n]
    for d, k in (('/cut_full', 1.), ('/cut', C.S)):
        p = f'{LF}{d}/{f:05d}'
        if os.path.exists(p + '.png') and not os.environ.get('SMALL'): return (cv2.imread(p + '.jpg'), cv2.imread(p + '.png', -1).astype(np.float32) / 255, np.load(p + '.npy')), k
    if not LOOSE: sys.exit(f'STOP: no cut-out for frame {n} (frame {f} of the take)')
    im, a = small(f); return (im, a, (0., 0.)), .25
def cutout(w, fr):
    """studio_cut.py for this take: the veins of the marble behind him hang on to ear and neck as thin threads. Beside the face, from the eyes down to the collar, nothing thinner than a finger is his. Not where a hand is"""
    q, pl, K = C.cut, C.plate, {}
    def plate(im, a, f): K['p'] = pl(im, a, f); return K['p']
    def cut(im, a, f, face=None, hands=None, dbg=None):
        F_, al, (x0, y0) = q(im, a, f, face, hands, dbg); s = C.S; h, w_ = al.shape; u = s / .75; P_ = face * s - (x0, y0); l, r, t, b = P_[:, 0].min(), P_[:, 0].max(), P_[:, 1].min(), P_[:, 1].max(); fw, fh = r - l, b - t; y, x = np.ogrid[0:h, 0:w_]; cl = lambda v: np.clip(v, 0, 1)
        m = (cl((y - t - .30 * fh) / (.10 * fh)) * cl((b + .32 * fh - y) / (.08 * fh)) * np.maximum(cl((l - x) / (.03 * fw)) * cl((x - l + .75 * fw) / (.08 * fw)), cl((x - r + .16 * fw * cl((y - b + .40 * fh) / (.10 * fh))) / (.03 * fw)) * cl((r + .75 * fw - x) / (.08 * fw)))).astype(np.float32); hm = np.zeros((h, w_), np.uint8)
        for h_ in (hands if hands is not None else ()):
            h_ = h_[np.isfinite(h_[:, 0])] * s - (x0, y0)
            if len(h_) > 4: cv2.fillConvexPoly(hm, cv2.convexHull(np.round(h_).astype(np.int32)), 1)
        a0 = al.copy()
        if hm.any(): m *= 1 - cv2.GaussianBlur(cv2.dilate(hm, C.E(60 * s)).astype(np.float32), (0, 0), 12 * s)
        f3 = np.float32(cv2.resize(im, (round(3840 * s), round(2160 * s)), interpolation=cv2.INTER_AREA)[y0:y0 + h, x0:x0 + w_]); pad = cv2.copyMakeBorder(al, 0, 60, 0, 0, cv2.BORDER_REPLICATE); op = cv2.dilate(cv2.morphologyEx(pad, cv2.MORPH_OPEN, C.E(21 * u)), C.E(3 * u))[:h]; al = al * (1 - m) + np.minimum(al, C.G(op, 1.5 * u)) * m; haze = m * np.clip(C.G(cv2.dilate(np.float32(a0 < .1), C.E(30 * u)), 6 * u) * 1.5, 0, 1); al = al * (1 - haze) + np.minimum(al, np.clip((al - .34) / .5, 0, 1)) * haze      # half believed wall between ear and hair goes too
        Bl = cv2.dilate(cv2.GaussianBlur(K['p'][0][y0:y0 + h, x0:x0 + w_].min(2), (0, 0), 2 * u), C.E(8 * u)); lamp = cv2.morphologyEx(np.uint8((Bl > 170) & (cv2.GaussianBlur(f3, (0, 0), 1.5 * u).min(2) > 226)), cv2.MORPH_OPEN, C.E(3 * u)); k_, lb, st_, _ = cv2.connectedComponentsWithStats(np.uint8((lamp > 0) & (a0 > .4) & (y < t))); hit = [i for i in range(1, k_) if st_[i, 4] > 1100 * u * u]      # a ceiling lamp of the real room right behind the top of his hair, taken for hair: it goes, and what stands up beside it
        if hit:
            i0, i1 = min(st_[i, 0] for i in hit), max(st_[i, 0] + st_[i, 2] for i in hit); L_ = C.G(np.float32(cv2.dilate(np.uint8(np.isin(lb, hit)), C.E(4 * u))), 2.2 * u); a1 = al * (1 - np.clip(L_ * 1.3, 0, 1)); z_ = np.clip((x - i0 + 120 * u) / (40 * u), 0, 1) * np.clip((i1 + 120 * u - x) / (40 * u), 0, 1) * cl((t - .02 * fh - y) / (.06 * fh)); al = a1 * (1 - z_) + np.minimum(a1, C.G(cv2.morphologyEx(a1, cv2.MORPH_OPEN, C.E(46 * u)), 2.5 * u)) * z_
        sk = np.uint8((f3[..., 2] - f3[..., 0] > 26) & (f3.mean(2) > 92)); sk = cv2.morphologyEx(sk, cv2.MORPH_OPEN, C.E(14 * u))
        z2 = m * cl((t + .66 * fh - y) / (.05 * fh)); al = al * (1 - z2) + np.minimum(al, C.G(cv2.dilate(cv2.morphologyEx(al, cv2.MORPH_OPEN, C.E(10 * u)), C.E(1)), 1.2 * u)) * z2      # single threads at the lower end of the hair. By shape only: colour cannot tell marble from an ear
        if os.environ.get('DBG'): np.savez(f'{LF}/tmp/dbg{f}.npz', a0=a0, al=al, m=m, op=op, sk=sk, im=f3, lamp=lamp)
        lost = int(((a0 - al) * sk).sum()); lost > 60 and print('SKIN LOST', f, lost, flush=True); al = np.where(cv2.dilate(sk, C.E(2 * u)) > 0, a0, al).astype(np.float32); return F_, al, (x0, y0)
    C.cut, C.plate = cut, plate; C.run(fr, *w)
SIDE = {374: (373, 378), 375: (373, 378), 409: (408, 414), 410: (408, 414), 411: (408, 414), 412: (408, 414), 429: (427, 432), 430: (427, 432), 466: (464, 472), 467: (464, 472), 468: (464, 472), 237: (236, 242), 238: (236, 242), 239: (236, 242), 240: (236, 242), 40: (39, 43), 41: (39, 43), 42: (39, 43), 71: (69, 73), 72: (69, 73), 81: (79, 83), 82: (79, 83)}      # seen on the contact sheet: here the vein touches the cheek. How wide his face is there, the clean frames before and after say
def tidy(fr):
    """after all cut-outs (kept as they were in $LF/cut0): 1 where he turns so far that the ear is hidden, nothing beside the far cheek is his: a vein of the marble stood there. 2 a hole that is in one frame only is closed from the frames before and after"""
    os.makedirs(LF + '/cut0', exist_ok=True); p = lambda f, d='cut': f'{LF}/{d}/{f:05d}.png'; sh = {}
    for f in fr:
        if not os.path.exists(p(f, 'cut0')): sp.run(['cp', '-p', p(f), p(f, 'cut0')], check=True)
    def full(f, d):                                         # on the grid of the whole picture, so that frames can be laid on each other
        a = cv2.imread(p(f, d), -1).astype(np.float32) / 255; o = np.load(f'{LF}/cut/{f:05d}.npy'); A_ = np.zeros((1620 + 4, 2880 + 4), np.float32); A_[o[1]:o[1] + len(a), o[0]:o[0] + a.shape[1]] = a; return A_, o, a.shape
    for f in fr:
        A_, o, z = full(f, 'cut0'); B0_ = A_.copy(); q = _fc[f] * C.S; turn = (q[454, 0] - q[1, 0]) / (q[454, 0] - q[234, 0]); say = []
        ok = [g for g in (f - 1, f + 1) if os.path.exists(p(g)) and np.abs(PX[g] - PX[f]) < 60]
        if len(ok) == 2:
            N_ = []
            for g in ok: d = (np.nanmean(_fc[f], 0) - np.nanmean(_fc[g], 0)) * C.S; N_.append(cv2.warpAffine(full(g, 'cut0' if os.path.exists(p(g, 'cut0')) else 'cut')[0], np.float32([[1, 0, d[0]], [0, 1, d[1]]]), A_.shape[::-1]))
            t, b = q[C.OVAL, 1].min(), q[C.OVAL, 1].max(); hole = np.uint8(np.minimum(*N_) - A_ > .35); hole[int(t + .6 * (b - t)):] = 0; hole = cv2.morphologyEx(hole, cv2.MORPH_OPEN, C.E(7))
            if hole.sum() > 500: w = C.G(np.float32(cv2.dilate(hole, C.E(12))), 4); A_ = np.maximum(A_, np.minimum(*N_) * np.clip(w * 1.6, 0, 1)); say.append(f'hole {int(hole.sum())}'); sh[f] = 1
        k = 1 - sm(turn, .31, .36); top = lerp(.585, .47, k)      # with the ear in sight: only below the lobe
        if turn < .75:
            Fg = cv2.imread(f'{LF}/cut/{f:05d}.jpg'); br = np.zeros(A_.shape, np.uint8); br[o[1]:o[1] + z[0], o[0]:o[0] + z[1]] = Fg.max(2) > 78; br = br * np.uint8(A_ > .3); keep = cv2.morphologyEx(br, cv2.MORPH_OPEN, C.E(12)); _, lb, st_, _ = cv2.connectedComponentsWithStats(keep); big = st_[:, 4] > 30000; big[0] = False; keep = cv2.dilate(np.uint8(big[lb]), C.E(5)); keep = C.G(keep.astype(np.float32), 1.5)      # cheek and collar are bright and wide: they stay as they are. Dark, or bright and narrow, is the wall
            t, b = q[C.OVAL, 1].min(), q[C.OVAL, 1].max(); fh = b - t; y, x = np.ogrid[0:A_.shape[0], 0:A_.shape[1]]; I = np.clip((y - t - top * fh) / (.04 * fh), 0, 1) * np.clip((b - .165 * fh - y) / (.03 * fh), 0, 1) * (x > q[1, 0] + .12 * (q[454, 0] - q[234, 0])) * np.clip((q[454, 0] + .5 * fh - x) / 30, 0, 1); out = np.zeros(A_.shape, np.uint8); cv2.fillConvexPoly(out, cv2.convexHull(np.round(q[C.OVAL]).astype(np.int32)), 1); I = I * (1 - cv2.erode(out, C.E(9))); lost = A_ * (1 - np.clip(keep * 1.4, 0, 1)) * I
            if lost.sum() > 350: A_ = A_ - lost; say.append(f'cheek {int(lost.sum())}')
        if f in SIDE:
            t, b = q[C.OVAL, 1].min(), q[C.OVAL, 1].max(); fh = b - t; W_ = []
            for g in SIDE[f]: d = (np.nanmean(_fc[f][C.OVAL], 0) - np.nanmean(_fc[g][C.OVAL], 0)) * C.S; W_.append(cv2.warpAffine(full(g, 'cut')[0], np.float32([[1, 0, d[0]], [0, 1, d[1]]]), A_.shape[::-1]))
            y, x = np.ogrid[0:A_.shape[0], 0:A_.shape[1]]; I = np.clip((y - t - .42 * fh) / (.05 * fh), 0, 1) * np.clip((t + .82 * fh - y) / (.04 * fh), 0, 1) * (x > q[1, 0] + .12 * (q[454, 0] - q[234, 0])); lim = C.G(cv2.dilate(np.maximum(*W_), C.E(3)), 1.); lost = np.maximum(A_ - lim, 0) * I; A_ = A_ - lost; say.append(f'side {int(lost.sum())}')
        if say:
            cv2.imwrite(p(f) + '.t.png', (A_[o[1]:o[1] + z[0], o[0]:o[0] + z[1]] * 255 + .5).astype(np.uint8)); os.replace(p(f) + '.t.png', p(f)); print(f, f'turn {turn:.2f}', *say, flush=True)
            if f in sh:                                     # the colour in the hole comes from the take
                r = sp.run(['ffmpeg', '-v', 'error', '-ss', f'{f / F - .004:.4f}', '-i', LF + '/clean.mp4', '-frames:v', '1', '-vf', f'scale={round(3840 * C.S)}:{round(2160 * C.S)}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; I0 = cv2.copyMakeBorder(np.frombuffer(r, np.uint8).reshape(round(2160 * C.S), round(3840 * C.S), 3), 0, 4, 0, 4, cv2.BORDER_REPLICATE)[o[1]:o[1] + z[0], o[0]:o[0] + z[1]]; Fg = cv2.imread(f'{LF}/cut/{f:05d}.jpg'); w = np.clip((A_ - B0_)[o[1]:o[1] + z[0], o[0]:o[0] + z[1]] * 3, 0, 1)[..., None]; cv2.imwrite(f'{LF}/cut/{f:05d}.jpg', (Fg * (1 - w) + I0 * w).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
# ---------------------------------------------------------------- words
def on(n, a, b, i=5, o=5):
    if not a <= n < b: return 0.
    e = lambda u: u * u * (3 - 2 * u); return e(min(1., (n - a + 1) / i) if i else 1.) * e(min(1., (b - n) / (o + 1)) if o else 1.)
LOW = 1520
CAPS = [(0, A0 + 46, 'your first hundred clients', LOW, 0, 0), (A0 + 46, B0, 'always the hardest', 300, 4, 0, 425), (B0, B0 + 29, 'cut through the bullsh*t', LOW, 2, 0), (C0 + 47, GO + 8, 'just skip that', LOW, 4, 6), (STAND, D0, 'buy your competitors', LOW, 4, 0), (D0 + 20, D0 + 56, 'an existing company', LOW, 4, 0), (D0 + 58, D0 + 87, 'already set up', LOW, 4, 0), (D0 + 88, at(490), 'the foundation in place', LOW, 4, 0), (T1, T2 - 1, 'the systems', LOW, 4, 3), (T2, NF, 'the processes', LOW, 4, 0)]
def captions(O, n):
    for a, b, t, y, i, o, *x in CAPS:
        q = on(n, a, b, i, o)
        if q: O = Y.caption(O, Y.mask(t, 'caption', 53., x[0] if x else 540, y, 1.4), q)
    return O
# ---------------------------------------------------------------- frames
def frame(n, w=True):
    n = int(n); a, b, o = shot(n); c = camera(n); st = state(n); e = expose(n)
    if o['name'] == 'line1': P = lay_book(np.zeros((OH, OW, 3), np.float32), n, c, o)
    else:
        move = camera(max(a, n - .25)), camera(min(b - .01, n + .25)); R = A.room(st, c, 38 + n * 103 * 6 / NF, None, move, e); h, cs = him(n); px = float(PX[SRC[n]])
        def desk(P, te, tb):
            r = o.get('blur', 0.); P = A.disc(P, r * Q) if r else P; return lay_book(P, n, c, o) if 'book' in o else P
        Fg, al, of = h; P = Y.stage(R, (Fg, al, (px * cs - of[0], 2160 * cs - of[1])), c, c['te'], c['px'], c['foot'], c['s'], cs, st, c['face'], e, contact=.20, wrap=.10, letters=desk)
    O = Y.tone(P)
    if not os.environ.get('NOGRADE'): O = GR.grade(O.astype(np.float32), n + 1000, scene_='office')
    if w: O = captions(O, n)
    return S.finish(O, n, 0.)
# ---------------------------------------------------------------- his voice, joined on the sample, each join over 10 ms
def voice(path):
    w = wave.open(LF + '/final.wav'); sr, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); w.close(); N_ = round(NF / F * sr); y = np.zeros((N_, ch), np.float32); r = round(.012 * sr); up = np.sin(np.linspace(0, np.pi / 2, r))[:, None]
    for i, ((a, b), s) in enumerate(zip(FR, AT)):           # the last join is the loop: what hangs over the end is laid on the start
        i0, i1, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); p = x[i0 - r // 2:i1 + r - r // 2].copy(); p[:r] *= up; p[-r:] *= up[::-1]; j = (np.arange(len(p)) + k - r // 2) % N_; np.add.at(y, j, p)
    w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); w.close()
# ---------------------------------------------------------------- the map of interrupts
MAP = [(0, 'the empty book, the pen writes line 1'), (A0 + 46, 'close: line 1 crawls, 2 3 4 5 are waiting (size)'), (B0, 'his face alone (size)'), (B0 + 29, 'wide again: a sheet, hiring (object)'), (ADV - 12, 'sheet: advertising'), (SET - 12, 'sheet: setting up, the book is gone'), (C0, 'he, no book (place)'), (C0 + 45, 'the buried book, words: just skip that'), (GO, 'THE PUSH, his silence'), (STAND, 'it stands, words: buy your competitors, hold'), (D0, 'he, close, into the lens'), (D0 + 20, 'words: an existing company'), (D0 + 56, 'dark, one light runs down the full lines (light)'), (D0 + 87, 'low: how thick it is (material)'), (T1, 'a page turns, the next is full too (depth)'), (T2, 'again'), (T2 + B.TURN, 'it lies still'), (NF, 'loop: same place, empty')]
_q = {}
def quarter(n):
    n = n if os.environ.get('FULL') or GO <= n < STAND + 2 or T1 <= n or n in [q[0] for q in SHOT] or B0 + 29 <= n < C0 else n - n % 2
    if n not in _q: _q.clear(); _q[n] = quarter_(n)
    return _q[n]
def quarter_(n): i = cv2.resize(frame(n), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(n), (6, 18), 0, .45, (0, 255, 255), 1, cv2.LINE_AA) if not os.environ.get('PLAIN') else 0; return i
def pieces(w, k, d, step, size, draw, crf, only=None):
    os.makedirs(d, exist_ok=True)
    for a in only or list(range(0, NF, step))[w::k]:
        p = f'{d}/{a:05d}.mp4'
        if os.path.exists(p): continue
        e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-profile:v', 'high', '-preset', 'slow', '-threads', '1', '-g', str(step), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
        for i in range(a, min(NF, a + step)): e.stdin.write(draw(i).tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
def glue(d, step, out):
    gone = [a for a in range(0, NF, step) if not os.path.exists(f'{d}/{a:05d}.mp4')]; gone and sys.exit(f'STOP: pieces are missing: {gone}'); l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, NF, step)))
    v = d + '/v.wav'; voice(v); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i']); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', v, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{NF / F:.5f}', out], check=True)
NEED = [('desk', range(7)), ('near', range(2)), ('edge', range(2)), ('push', range(B.PUSH + 1)), ('turn', range(B.TURN + 1)), ('pen', range(2))]
def check():
    c = sorted({SRC[n] for n in range(NF) if shot(n)[2]['name'] != 'line1' and not any(all(os.path.exists(f'{LF}/{d}/{SRC[n]:05d}{e}') for e in ('.png', '.jpg', '.npy')) for d in ('cut', 'cut_full'))}); c and print(f'MISSING {len(c)} cut-outs of him'); g = [(v, f) for v, fr in NEED for f in fr if not os.path.exists(f'{B.T}/{v}/{f:05d}.npz')]; g and print('MISSING renders:', g); return not c and not g
if __name__ == '__main__':
    m = sys.argv[1]; k = float(os.environ.get('K', 1))
    if m == 'still': I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]), [cv2.IMWRITE_JPEG_QUALITY, 94])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = [quarter_(int(x)) for x in np.linspace(a, b, c).round()]; O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
    elif m == 'frames':
        q = sorted({SRC[n] for n in range(NF) if shot(n)[2]['name'] != 'line1'}); r = []
        for f in q: r[-1].__setitem__(1, f) if r and f == r[-1][1] + 1 else r.append([f, f])
        print(' '.join(f'{a}-{b}' for a, b in r))
    elif m == 'cut': os.environ.setdefault('RVMQ', 'r50'); cutout(tuple(map(int, sys.argv[2].split('/'))), [f for r in sys.argv[3:] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)])
    elif m == 'tidy': tidy([f for r in sys.argv[2:] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)])
    elif m == 'map':
        for (a, t), (b, _) in zip(MAP, MAP[1:]): print(f'{a / F:5.1f} s  {a:4d}  {(b - a) / F:4.1f} s  {t}' + ('   <-- LONG' if (b - a) / F > 2.5 else ''))
        for a, b, t, *_ in CAPS: print(f'{(b - a) / F / len(t.split()):.2f} s a word  {a}-{b}  {t}')
        print(NF, 'frames', round(NF / F, 1), 's')
    elif m == 'check': sys.exit(0 if check() else 1)
    elif m == 'voice': voice(sys.argv[2])
    elif m == 'part': L_ = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; L_ or check() or LOOSE or sys.exit('STOP: something is missing'); pieces(*map(int, sys.argv[2].split('/')), os.environ.get('DIR') or LF + '/part', 48, (OW, OH), frame, 14, L_)
    elif m == 'join': glue(os.environ.get('DIR') or LF + '/part', 48, sys.argv[2])
    elif m == 'draft': os.environ['SMALL'] = '1'; pieces(*map(int, sys.argv[2].split('/')), LF + '/tmp/draft', 27, (270, 480), quarter, 18)
    elif m == 'draftjoin': glue(LF + '/tmp/draft', 27, sys.argv[2])
