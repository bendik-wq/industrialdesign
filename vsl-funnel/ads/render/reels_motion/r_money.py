"""The reel "money": five steel letters on his desk at night. MONEY turns a quarter and reads OWNER. Room ../lab/club_aura.py, desk ../lab/study.py, letters ../lab/steel_light.py (every lamp a picture of its own), grade ../lab/grade.py.
    python3 r_money.py still OUT.jpg N [N ...]   frames (K=.5 smaller) ;  strip OUT.jpg N0 N1 COUNT COLS
    python3 r_money.py frames                    frames of the take that are needed (for ../lab/studio_cut.py)
    python3 r_money.py cut W/N A-B ...           his cut-outs (needs platebuild.py track + plate, ISNET); 501-557 once more with CUTS=1 CUTDIR=$LF/cut_full
    python3 r_money.py map                       what happens when, and stretches of more than 2.5 s without an interrupt
    python3 r_money.py check ; part W/N ; join OUT.mp4 ; draft W/N ; draftjoin OUT.mp4 ; voice OUT.wav
The picture of him: $LF/cut (studio_cut.py) ; if missing, with LOOSE=1: $LF/cut_t/FRAME.npz (test cut) or the small copy of the take."""
import functools, json, os, subprocess as sp, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab', HERE + '/../longform']; LF = os.environ['LF']; HOUSE = os.environ.get('HOUSE', os.path.dirname(LF) + '/pro_impossible/tmp')      # the layers of the room, built once, shared
for k, v in (('ROOM', '/club'), ('CLUB', '/club'), ('AURA', '/aura')): os.environ.setdefault(k, HOUSE + v)
import cv2, numpy as np, studio as S, study as Y, neon as N, studio_cut as C, studio_tower as TW, grade as GR, club_aura as A
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(1); F = 24000 / 1001; Q = S.Q; W, H = 1080, 1920; OW, OH = W * Q, H * Q; lerp = N.lerp; hx = Y.hx; LOOSE = bool(os.environ.get('LOOSE')); bgr = S.bgr
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u ** 3 * (u * (6 * u - 15) + 10)
# ---------------------------------------------------------------- the cut, in frames of clean.mp4; edges read on the spectrogram
FR = [(311, 494), (501, 558), (562, 616), (623, 768), (800, 845), (849, 918), (16, 302)]                     # a thing / throw it out / investors / last resort / debt / acquire / the medium ... in general
AT = np.cumsum([0] + [b - a for a, b in FR]).tolist(); TALK = AT[-1]; NF = TALK + 50                           # then he is silent: the room, the turn back
_t = np.arange(NF - TALK); _w = 299.5 + 2.5 * np.cos(np.pi * _t / 20.)                                        # he sits in the dark and says nothing (299 to 302 there and back), the last nine frames are the real ones before his first word
SRC = [f for a, b in FR for f in range(a, b)] + [int(311 - (NF - TALK - t)) if NF - TALK - t <= 9 else int(round(_w[t])) for t in _t]
A0, B0, C0, D0, F0, G0, H0 = AT[:7]
# ---------------------------------------------------------------- shots. s = his size, te = far edge of the desk, view = letters of steel_light.VIEWS, L = their size, feet = where they stand, px = his place, blur = how far he is out of focus
SHOT = [(0, dict(name='money', s=(.745, .775), te=1296, view='front', L=.955, feet=1400, ease=(0, 100))),
    (93, dict(name='town', s=(.60, .625), te=1262, view='front', L=.80, feet=1345, px=(384, 372), tx=(.080, .096), tower=28., X=.60)),
    (A0 + 183, dict(name='face', s=(.965, 1.0), te=1392, row=1585)),
    (C0, dict(name='chair', s=(.60, .62), te=1262, view='back', L=.90, feet=1370, closed=True)),
    (333, dict(name='last', s=(.70, .735), te=1296, view='front', L=.90, feet=1395)),
    (F0, dict(name='debt', s=(.80, .815), te=1310, view='paper', L=.985, feet=1405)),
    (G0, dict(name='contact', s=(.90, .915), te=1060, view='close', L=1., feet=1330, blur=6.)),
    (H0, dict(name='wait', s=(.90, .91), te=1072, view='macro', L=1., feet=1500, px=770, blur=8.)),
    (H0 + 34, dict(name='turn', s=(.70, .735), te=1296, view='front', L=.925, feet=1400, px=505, X=.52)),
    (H0 + 190, dict(name='owner', s=(.835, .745), te=(1330, 1296), view='front', L=(.985, .955), feet=(1412, 1400), px=(540, 540), travel=(H0 + 236, NF - 6))), (NF, {})]
def shot(n): i = max(k for k, x in enumerate(SHOT[:-1]) if n >= x[0]); return SHOT[i][0], SHOT[i + 1][0], SHOT[i][1]
ROW = 1612                                                                                                   # row of the take that lies on the edge of the desk: from 1620 down there are titles in the picture
_fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[:, C.OVAL, 0], 1)
for a, b in FR + [(299, 311)]: q = PX[a:b]; q[~np.isfinite(q)] = np.nanmedian(q); PX[a:b] = gaussian_filter1d(q, 16, mode='nearest')
def pair(v): return v if isinstance(v, tuple) else (v, v)
def camera(n):
    a, b, o = shot(n); u = (n - a) / max(1, b - a); e = ez(n, *o['travel']) if 'travel' in o else (lambda w: w * w / (.12 * (2 - .12)) if w < .12 else (2 * w - .12) / (2 - .12))(u) if a == 0 else u      # the first shot starts from rest, the last one ends in it
    s0 = pair(o['s'])[0]; s = lerp(*pair(o['s']), e); r = s / s0 if 'travel' not in o else 1.; te, L, feet = (float(lerp(*pair(o.get(k, 1.)), e)) for k in ('te', 'L', 'feet')); te = 960 + (te - 960) * (1 + 1.2 * (r - 1)); kl = 1 + 1.55 * (r - 1); feet = 960 + (feet - 960) * kl
    foot = te + (2160 - o.get('row', ROW)) * s; px = float(lerp(*pair(o.get('px', 540)), e)); return dict(s=s, px=px, tx=lerp(*pair(o.get('tx', 0.)), e), tz=Y.HE * (1 - .625 / s), te=te, foot=foot, face=(px, foot - 1360 * s), dx=px - 540, dy=0., L=L * kl, feet=feet)
# ---------------------------------------------------------------- light, frame by frame
T0 = H0 + 72; BACK = NF - 43                                # first frame of the turn (on "transfer"), first frame of the way back
def turned(n):
    """picture of the turn that stands at frame n: 0 MONEY, 42 OWNER"""
    return int(min(42, max(0, n - T0))) if n < BACK else int(min(42, max(0, NF - 1 - n)))
ASK = (H0 + 238, H0 + 244, BACK - 1)                        # the request: comes, stands, goes
def night(n):
    """how far the room has gone down for the word on the desk: 0 = normal"""
    return max(sm(n, 392, 412) * (n < F0), sm(n, H0 + 224, H0 + 244) * (1 - sm(n, NF - 20, NF - 3)))
def state(n):
    st = dict(X=.460, strip=1., city=1., win=1., lamp=1., soft=1., wall=1., fill=.10, mirror=.42); q = night(n)
    if n < 93: d = sm(n, 50, 62); st.update(strip=1 - .55 * d, lamp=1 - .75 * d, soft=1 - .5 * d, city=1 + .1 * d)
    elif n < B0: st.update(X=.60, strip=.4, city=.25, lamp=.5)
    elif C0 <= n < 333: l = chair_light(n); st.update(X=.003, lamp=.50 + .75 * l, wall=.85 + .35 * l, fill=.12, show_lamp=0., strip=0., city=0., soft=.3)
    if q: st.update(strip=lerp(1., .10, q), lamp=lerp(1., .12, q), soft=lerp(1., .25, q), city=lerp(1., .45, q), fill=lerp(.10, .02, q))
    return st
def chair_light(n): return sm(n, C0 + 31, C0 + 40) * (1 - sm(n, 316, 327))
def expose(n):
    """his light: one number for the whole cut-out"""
    q = night(n); v = .86
    if n < 93: v = lerp(.86, .34, sm(n, 50, 62))
    elif n < B0: v = .74
    if n >= H0 + 190: return lerp(.86, .085, q)
    return lerp(v, .22, q) if q else v
def letters_light(n):
    """strength of every lamp on the steel, and a factor for every letter"""
    base = dict(key=5.5, lens=.17, side=8., right=4., cold=1.6, rim=.0, env=1.); g = np.ones(5); p = None; b = 7.
    if n < 93: p = lerp(-.15, .27, ez(n, -4, 46)); d = sm(n, 50, 62); base.update(key=2.2 * (1 - .97 * d), lens=.13 * (1 - .97 * d), side=5 * (1 + .6 * d), right=3.2 * (1 + .8 * d), cold=1.2 + 1.6 * d, rim=8. * d); b *= 1 - d
    elif n < B0: p = lerp(-.05, .20, (n - 93) / 90); base.update(key=1.3, lens=.07); b = 1.1
    elif n < 333: l = chair_light(n); p = -.1; b = .6; base.update(key=.7, lens=.03, side=2.5, right=2.5, cold=1.6 + 1.2 * l, rim=3 + 6 * l)
    elif n < F0:
        p = lerp(-.34, .22, ez(n, 338, 392)); g = np.array([1 - .985 * sm(n, 392 + 4.5 * i, 400 + 4.5 * i) for i in range(4)] + [1.]); z = sm(n, 405, 416); base.update(key=lerp(2.2, 3., z), lens=lerp(.13, .20, z))
    elif n < G0: p = lerp(-.22, .02, (n - F0) / 45); base.update(top=1.)
    elif n < H0: p = lerp(-.30, -.06, (n - G0) / 69); b = 1.5; base.update(key=1.2, lens=.06, behind=11. * sm(n, G0 - 4, G0 + 10), top=lerp(1., .06, sm(n, G0 - 4, G0 + 10)))
    elif n < H0 + 34: p = lerp(-.34, -.20, (n - H0) / 34); b = 4.; base.update(key=5., lens=.20, cold=.7)
    elif n < H0 + 190:                                      # the turn: every letter mirrors the cold window once as it goes by; what has arrived stands in more light than before
        z = sm(n, T0 + 10, T0 + 46); p = lerp(-.12, .02, sm(n, T0, T0 + 46)) if n < H0 + 126 else lerp(-.33, .24, ez(n, H0 + 127, H0 + 185)); b = lerp(4.5, 2., sm(n, T0 - 6, T0 + 4)) + 2.5 * z * (1 - sm(n, H0 + 116, H0 + 126)) + 5. * sm(n, H0 + 126, H0 + 136); base.update(cold=lerp(1.6, .42, sm(n, T0 - 6, T0 + 4)) + .5 * sm(n, T0 + 40, T0 + 60), key=lerp(5.5, 8., z), lens=lerp(.17, .32, z), side=lerp(8., 9., z), right=lerp(4., 5., z))
    else:                                                   # OWNER in full light, the room goes; on the way back everything arrives at the light of the first frame
        q = night(n); z = ez(n, BACK - 2, NF); f0 = letters_light(0); full = dict(base, key=lerp(8., 10.5, q), lens=lerp(.30, .42, q), side=9., right=5.); p = lerp(lerp(-.10, .10, sm(n, H0 + 190, H0 + 300)), f0[1], z); base = {k: lerp(full[k], f0[0][k], z) for k in base}; b = lerp(6.5, f0[2], z)
    cover = np.array([0, 0, .12, .42, .62]) * ((1 - sm(n, 4, 26)) if n < 93 else ez(n, BACK - 2, NF) if n >= BACK - 2 else 0.); g = g + cover      # the first frame is the cover: its last letters must be read at 6 cm, before the lamp has reached them
    if n >= T0: g = g + np.array([0, 0, 0, .26, .30]) * sm(n, T0 + 32, T0 + 46) * (1 - sm(n, BACK - 2, BACK + 10))      # the bars of the E and the R in the shade of the word: OWNER is read at once
    return base, p, b, g
WARM, NEAR, COOL, WHITE = bgr(1., .87, .74), bgr(1., .94, .87), bgr(.50, .70, 1.), bgr(.97, .98, 1.); TINT = dict(key=WARM, side=WARM, right=COOL, cold=COOL, rim=WARM, lens=WHITE, behind=WARM, top=WHITE, env=np.float32((1, 1, 1)))
@functools.lru_cache(1)
def steel(view, f):
    p = f'{LF}/tmp/steel/{view}/{f:05d}.npz'
    if not os.path.exists(p):
        assert LOOSE, f'missing: {p}'; d = os.path.dirname(p); g = [int(x[:5]) for x in os.listdir(d) if x.endswith('.npz')] if os.path.isdir(d) else []
        if not g: return None
        p = f'{d}/{min(g, key=lambda q: abs(q - f)):05d}.npz'
    return SL.unpack(np.load(p))
def softclip(P, t): m = P.max(-1, keepdims=True); return P / (1 + np.maximum(m - t * .5, 0) / t)
import steel_light as SL
def word(P, n, c, o):
    """the letters on the desk: their picture under the lamps of this moment, what they hide, what the polish gives back"""
    view = o['view']; v = SL.VIEWS[view]; D = steel(view, turned(n) if view == 'front' else 0)
    if D is None: return P
    w, p, b, g = letters_light(n); h_, w_ = D['key'].shape[:2]; q = w_ / 1080.; al = np.clip(sum(D[f'L{i}'] for i in range(5)), 0, 1); yy = (np.arange(h_, dtype=np.float32) + .5) / q + v['y'][0]; xx = (np.arange(w_, dtype=np.float32) + .5) / q
    def lit(D, al):
        I = np.zeros((h_, w_, 3), np.float32)
        for k, a in w.items():
            if a > 1e-4 and k in D: I += softclip(D[k] * a, .55) * TINT[k] * (al[..., None] if k == 'env' else 1.)
        if b > 1e-3 and 'band1' in D: u = np.clip((p - SL.BAND[0]) / (SL.BAND[1] - SL.BAND[0]), 0, 5.999); i = int(u); t = u - i; t = t * t * (3 - 2 * t); i, j_ = (min(4, max(1, q_)) if 'band0' not in D else q_ for q_ in (i, i + 1)); I += softclip((softclip(D[f'band{i}'], .45) * (1 - t) + softclip(D[f'band{j_}'], .45) * t) * b, .80) * NEAR
        return I
    I = lit(D, al)
    if (g != 1).any(): cs = [v['cx'] + (i - 2) * 121 * 2.787 / v['d'] for i in range(5)]; x_ = np.interp(xx, np.float32(sum(([a - 79, a + 79] for a in cs), [])), np.repeat(g, 2)); I *= x_[None, :, None].astype(np.float32)
    d = np.clip((yy - v['feet']) / 215, 0, 1)[:, None]; pa = D['paper'] * (1 - al); fade = (1 - (1 - np.maximum(al, pa)[..., None]) * (d ** .9)[..., None] * .92) * (1 - (1 - np.maximum(al, pa)[..., None]) * (.86 * low(n) * Y.sm((c['feet'] + (yy - v['feet']) * c['L'] - LINE + 85) / 45))[:, None, None]) * np.clip((v['y'][1] - yy) / 90, 0, 1)[:, None, None]; fade = np.maximum(fade, 0).astype(np.float32); I *= fade
    r = np.zeros_like(al); j = np.round((2 * v['feet'] - yy - v['y'][0]) * q - .5).astype(int); ok = (j >= 0) & (j < h_) & (yy > v['feet'] - 2); r[ok] = al[j[ok]]; r = cv2.GaussianBlur(r, (0, 0), 3 * q) * np.clip(1.25 - d, 0, 1)
    k = c['L']; M = np.float32([[k * Q / q, 0, (540 - 540 * k) * Q + (k / q - 1) * .5 * Q], [0, k * Q / q, (c['feet'] - (v['feet'] - v['y'][0]) * k) * Q]]); fl = cv2.INTER_CUBIC if k * Q / q > .95 else cv2.INTER_AREA; W_ = lambda a: cv2.warpAffine(a, M, (OW, OH), flags=fl)
    if view in ('paper', 'close'):
        u = 1 - ez(n, F0 + 14, F0 + 30) if view == 'paper' else 0.
        if u > 0:                                           # the sheet comes over the desk from the lower right and stops at the steel
            E_ = steel('front', 0); E_ = E_ if E_['key'].shape[:2] == (h_, w_) else {k_: cv2.resize(a_, (w_, h_), interpolation=cv2.INTER_AREA) for k_, a_ in E_.items()}; I0 = lit(E_, al) * fade; e, dd = v['eye'], v['d']; hz = v['feet'] - e * SL.PXM / dd; gy, gx = np.meshgrid(yy, xx, indexing='ij'); z = e * SL.PXM / np.maximum(gy - hz, 1); x = (gx - 540) * z / SL.PXM; z1, x1 = z + .52 * u, x - .50 * u; mx = ((x1 * SL.PXM / z1 + 540) * q - .5).astype(np.float32); my = ((e * SL.PXM / z1 + hz - v['y'][0]) * q - .5).astype(np.float32); vis = np.float32(gy > hz + 4); rm = lambda a: cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * (vis if a.ndim == 2 else vis[..., None]); p2 = rm(pa) * (1 - al); I = I0 + rm(I * pa[..., None]) * (1 - al[..., None]); pa = p2
        hide = np.clip(al + pa + .9 * r, 0, 1)
    else: hide = np.clip(al + .9 * r, 0, 1)
    P = P * (1 - np.clip(W_(hide), 0, 1))[..., None] + np.maximum(W_(I), 0); return P
# ---------------------------------------------------------------- the town: forty rooms
_J = np.random.default_rng(8).random((8, 5))
def tower(n, c, st):
    f, b = np.mgrid[0:8, 0:5]; k = np.random.default_rng(21).permutation(40).reshape(8, 5); t = np.where(k < 12, 96 + k * 1.5, np.where(k < 24, 122 + (k - 12) * 1.4, 152 + (k - 24) * 1.25)) + 1.5 * (_J - .5); u = np.clip((n - t) / 4., 0, 1); return TW.tower(u * u * (3 - 2 * u), dict(tz=c['tz'], tx=c['tx'], dx=c['dx']), off=28., city=st['city'] * .9, gain=1.45)
# ---------------------------------------------------------------- him
_px = {}
def small(f):
    """frame f of the small copy (960 x 540), read on in one go as long as the frames follow each other"""
    import pv
    if _px.get('f') != f:
        if not 0 <= f - _px.get('n', -9) < 4: _px.pop('g', None); _px['g'] = pv.frames((f + .01) / F, 933 - f)
        while True:
            g, im, a = next(_px['g'])
            if g >= f: break
        assert g == f, (g, f); _px.update(f=f, n=f + 1, v=(im.copy(), a.copy()))
    return _px['v']
def cutout(w, fr):
    """studio_cut.py for this take. Its third look finds gaps between arm and body; here the black shirt under a raised arm was taken for one and he had a hole in his chest; and the still-picture net bit pieces out of his shoulder. From the mouth down the video net has the last word"""
    k, q, L = C.shape, C.cut, {}
    def shape(im, a, face, hands=None): L['a'] = a; y = face[:, 1].max() - 230; return np.maximum(k(im, a, face, hands), a * np.clip((np.arange(len(a), dtype=np.float32)[:, None] - y) / 60, 0, 1))
    def cut(im, a, f, face=None, hands=None, dbg=None):
        """beside the cheeks, from the eyes down, nothing stands farther out than the video net says: a window frame of the real room was left there as a grey strip. Not where a hand is"""
        F_, al, (x0, y0) = q(im, a, f, face, hands, dbg); s = C.S; h, w_ = al.shape; g = cv2.resize(L['a'], (round(3840 * s), round(2160 * s)), interpolation=cv2.INTER_AREA)[y0:y0 + h, x0:x0 + w_]; g = np.clip(cv2.GaussianBlur(cv2.dilate(g, C.E(2 * s / .75)), (0, 0), 1.2 * s / .75) * 1.15, 0, 1); P_ = face * s - (x0, y0); l, r, t, b = P_[:, 0].min(), P_[:, 0].max(), P_[:, 1].min(), P_[:, 1].max(); fw, fh = r - l, b - t; y, x = np.ogrid[0:h, 0:w_]; m = (np.clip((y - t - .34 * fh) / (.08 * fh), 0, 1) * np.clip((b + .1 * fh - y) / (.1 * fh), 0, 1) * np.clip((x - l + .3 * fw) / (.06 * fw), 0, 1) * np.clip((r + .3 * fw - x) / (.06 * fw), 0, 1)).astype(np.float32); hm = np.zeros((h, w_), np.uint8)
        for h_ in (hands if hands is not None else ()):
            h_ = h_[np.isfinite(h_[:, 0])] * s - (x0, y0)
            if len(h_) > 4: cv2.fillConvexPoly(hm, cv2.convexHull(np.round(h_).astype(np.int32)), 1)
        if hm.any(): m *= 1 - cv2.GaussianBlur(cv2.dilate(hm, C.E(60 * s)).astype(np.float32), (0, 0), 12 * s)
        return F_, np.minimum(al, g) * m + al * (1 - m), (x0, y0)
    C.shape, C.cut = shape, cut; C.run(fr, *w)
def him(n):
    f = SRC[n]; p = f'{LF}/cut_full/{f:05d}'            # frames of the big face (CUTS=1 CUTDIR=$LF/cut_full)
    if os.path.exists(p + '.png'): return (cv2.imread(p + '.jpg'), cv2.imread(p + '.png', -1).astype(np.float32) / 255, np.load(p + '.npy')), 1.
    p = f'{LF}/cut/{f:05d}'
    if os.path.exists(p + '.png'): Fg, a, o = cv2.imread(p + '.jpg'), cv2.imread(p + '.png', -1).astype(np.float32) / 255, np.load(p + '.npy'); return (Fg, a, o), C.S
    if not LOOSE: sys.exit(f'STOP: no cut-out for frame {n} (frame {f} of the take)')
    t = f'{LF}/cut_t/{f}.npz'
    if os.path.exists(t) and not os.environ.get('SMALL'): z = np.load(t); return (z['F'], z['a'].astype(np.float32) / 255, (0., 0.)), 1.
    im, a = small(f); return (im, a, (0., 0.)), .25
# ---------------------------------------------------------------- words
def on(n, a, b, i=5, o=5):
    if not a <= n < b: return 0.
    e = lambda u: u * u * (3 - 2 * u); return e(min(1., (n - a + 1) / i) if i else 1.) * e(min(1., (b - n) / (o + 1)) if o else 1.)
LINE = 1500                                                 # foot of every line on the desk: Instagram covers the lowest 380 px, nothing written below y 1530
CAPS = [(0, 50, 'is just a thing.', LINE, 0, 8), (100, 160, 'a lot of people', LINE, 6, 5), (B0 + 25, C0, 'throw it out there.', LINE, 4, 0), (C0 + 33, 316, 'investors', 300, 6, 6), (404, F0, 'the last resort', LINE, 6, 0), (F0 + 16, G0, 'focus on debt', 300, 5, 0), (G0 + 24, H0, 'to acquire companies', 822, 5, 0)]
def low(n):
    """how much a line stands on the desk at frame n: there the mirror of the letters sinks, so that the words stay crisp. Before the loop closes it is already down"""
    return max([on(n, a, b, i, o) for a, b, _, y, i, o in CAPS if y == LINE] + [on(n, ASK[0], BACK + 5, ASK[1] - ASK[0], 6), sm(n, NF - 14, NF - 2)])
def captions(O, n):
    for a, b, t, y, i, o in CAPS:
        q = on(n, a, b, i, o)
        if q: O = Y.caption(O, Y.mask(t, 'caption', 51., 540, y, 1.4), q)
    q = on(n, ASK[0], BACK + 5, ASK[1] - ASK[0], 6)
    if q: O = Y.caption(O, Y.mask('Comment', 'caption', 58., 540, 1112, 1.4), q); O = Y.caption(O, Y.mask('to implement my acquisitions system', 'caption', 34., 540, LINE - 2, 1.4), q)
    return O
# ---------------------------------------------------------------- frames
def frame(n, w=True):
    n = int(n); a, b, o = shot(n); c = camera(n); st = state(n); e = expose(n); st['X'] = o.get('X', st['X']); back = o['name'] == 'chair'; tw = tower(n, c, st) if 'tower' in o else None; move = camera(max(a, n - .25)), camera(min(b - .01, n + .25)); c2 = dict(c)
    if back: c2['face'] = (540, 640.)
    R = A.room(st, c2, 38 + n * 103 * 9 / NF, tw, move, 1.6 + 3.2 * chair_light(n) if back else e, **({} if not back else {}))
    if back: h, cs, px = (np.zeros((540, 960, 3), np.uint8), np.zeros((540, 960), np.float32), (0., 0.)), .25, 1860.
    else: h, cs = him(n); px = float(PX[SRC[n]])
    def desk(P, te, tb):
        r = o.get('blur', 0.)
        if r: P = cv2.GaussianBlur(P, (0, 0), 1.2 * Q) if r < 2 else A.disc(P, r * Q)
        return word(P, n, c, o) if 'view' in o else P
    Fg, al, of = h; st['fill'] = st.get('fill', .1); P = Y.stage(R, (Fg, al, (px * cs - of[0], 2160 * cs - of[1])), c, c['te'], c['px'], c['foot'], c['s'], cs, st, c2['face'], e, contact=.20, wrap=.10, letters=desk); O = Y.tone(P)
    if not os.environ.get('NOGRADE'): O = GR.grade(O.astype(np.float32), n + 1000, scene_='city' if o['name'] == 'town' else 'table' if back else 'office')
    if w: O = captions(O, n)
    return S.finish(O, n, 0.)
# ---------------------------------------------------------------- his voice, and the room while he says nothing
TONE = [(12.585, 12.96), (32.04, 32.42), (37.28, 37.62), (33.12, 33.42), (38.16, 38.60), (35.16, 35.46), (11.02, 11.36), (12.585, FR[0][0] / F)]      # seconds of the take in which nobody speaks: first what really follows his last word, at the end what really comes before his first
def voice(path):
    w = wave.open(LF + '/final.wav'); sr, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); w.close(); y = np.zeros((round(NF / F * sr), ch), np.float32); r = round(.010 * sr); X = round(.10 * sr); up = lambda k: np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    for i, ((a, b), s) in enumerate(zip(FR, AT)):
        i0, i1, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); p = x[i0 - r // 2:i1 + r // 2].copy(); lo = k - r // 2
        if i: p[:r] *= up(r)
        p[-r:] *= up(r)[::-1]; c = max(0, -lo); y[max(0, lo):lo + len(p)] += p[c:]
    t0, n = round(TALK / F * sr) - r // 2, len(y); at = t0; need = n - t0; L = [x[round(p * sr):round(q * sr)].copy() for p, q in TONE]; over = sum(map(len, L)) - X * (len(L) - 1) - need; assert over >= 0, over / sr
    for j in (4, 1, 2, 6, 3, 5):                                  # what is too much goes from the middle ones
        c = min(over, max(0, len(L[j]) - 5 * X // 2)); L[j] = L[j][:len(L[j]) - c]; over -= c
    assert over == 0, over
    for j, c in enumerate(L):
        c[:r if j == 0 else X] *= up(r if j == 0 else X)
        if j < len(L) - 1: c[-X:] *= up(X)[::-1]
        c = c[:n - at]; y[at:at + len(c)] += c; at += len(c) - X
    w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); w.close()
# ---------------------------------------------------------------- the map of interrupts
MAP = [(0, 'the word, a lamp wanders over it'), (50, 'the lamp swings behind: dark lumps with bright edges (hint)'), (93, 'farther away, rooms of the town light up (scale)'), (122, 'second wave, on "this planet"'), (152, 'third wave, until all forty burn'), (B0, 'his face alone (size)'), (B0 + 25, 'words: throw it out there'), (C0, 'the other side of the desk, an empty chair in the dark (place)'), (C0 + 33, 'the lamp finds the chair (gaze)'), (318, 'the chair goes out (taking away)'), (333, 'back to him, the lamp runs over the word'), (392, 'letter after letter goes dark, the last one stays'), (F0, 'light again, closer (contrast)'), (F0 + 14, 'a sheet of paper comes over the desk (object)'), (G0, 'low and close: the shadow of the word on the paper (contact)'), (G0 + 24, 'words: to acquire companies'), (H0, 'the first letter alone, nothing moves (wait)'), (H0 + 34, 'wide, calm'), (T0, 'THE TURN, 42 frames'), (H0 + 131, 'one light runs over OWNER'), (H0 + 190, 'closer to him (size)'), (H0 + 226, 'the room goes down, OWNER stays'), (ASK[0], 'the request'), (BACK, 'the turn back'), (NF, 'loop')]
_q = {}
def quarter(n):
    n = n if os.environ.get('FULL') or 615 <= n < 675 or n > NF - 46 or n in [q[0] for q in SHOT] else n - n % 2      # every second frame is enough for a draft, except at the turns
    if n not in _q: _q.clear(); _q[n] = quarter_(n)
    return _q[n]
def quarter_(n): i = cv2.resize(frame(n), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(n), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); return i
def pieces(w, k, d, step, size, draw, crf, only=None):
    os.makedirs(d, exist_ok=True)
    for a in only or list(range(0, NF, step))[w::k]:
        p = f'{d}/{a:05d}.mp4'
        if os.path.exists(p): continue
        e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-profile:v', 'high', '-preset', 'slow', '-threads', '1', '-g', str(step), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
        for i in range(a, min(NF, a + step)): e.stdin.write(draw(i).tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
def glue(d, step, out, sound):
    gone = [a for a in range(0, NF, step) if not os.path.exists(f'{d}/{a:05d}.mp4')]; gone and sys.exit(f'STOP: pieces are missing: {gone}'); l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, NF, step)))
    if not sound: sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', '-movflags', '+faststart', out], check=True); return
    v = d + '/v.wav'; voice(v); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i']); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', v, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{NF / F:.5f}', out], check=True)
def check():
    c = sorted({SRC[n] for n in range(NF) if shot(n)[2]['name'] != 'chair' and not all(os.path.exists(f'{LF}/cut{"_full" if shot(n)[2]["name"] == "face" else ""}/{SRC[n]:05d}{e}') for e in ('.png', '.jpg', '.npy'))}); c and print(f'MISSING {len(c)} cut-outs of him'); g = [(v, f) for v, fr in (('front', range(43)), ('back', [0]), ('paper', [0]), ('close', [0]), ('macro', [0])) for f in fr if not os.path.exists(f'{LF}/tmp/steel/{v}/{f:05d}.npz')]; g and print('MISSING letters:', g); return not c and not g
if __name__ == '__main__':
    m = sys.argv[1]; k = float(os.environ.get('K', 1))
    if m == 'still': I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]), [cv2.IMWRITE_JPEG_QUALITY, 94])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = []
        for x in np.linspace(a, b, c).round().astype(int): i = cv2.resize(frame(x), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(x), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
    elif m == 'frames':
        q = sorted({SRC[n] for n in range(NF) if shot(n)[2]['name'] != 'chair'}); r = []
        for f in q: r[-1].__setitem__(1, f) if r and f == r[-1][1] + 1 else r.append([f, f])
        print(' '.join(f'{a}-{b}' for a, b in r))
    elif m == 'cut': os.environ.setdefault('RVMQ', 'r50'); cutout(tuple(map(int, sys.argv[2].split('/'))), [f for r in sys.argv[3:] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)])
    elif m == 'map':
        for (a, t), (b, _) in zip(MAP, MAP[1:]): print(f'{a / F:5.1f} s  {a:4d}  {(b - a) / F:4.1f} s  {t}' + ('   <-- LONG' if (b - a) / F > 2.5 else ''))
        print(NF, 'frames', round(NF / F, 1), 's')
    elif m == 'check': sys.exit(0 if check() else 1)
    elif m == 'voice': voice(sys.argv[2])
    elif m == 'part':                                      # with a list of first frames (0,48,96): only these pieces, as soon as what they need is there
        L_ = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; L_ or check() or LOOSE or sys.exit('STOP: something is missing'); pieces(*map(int, sys.argv[2].split('/')), os.environ.get('DIR') or LF + '/part', 48, (OW, OH), frame, 14, L_)
    elif m == 'join': glue(os.environ.get('DIR') or LF + '/part', 48, sys.argv[2], True)
    elif m == 'draft': os.environ['SMALL'] = '1'; pieces(*map(int, sys.argv[2].split('/')), LF + '/tmp/draft', 27, (270, 480), quarter, 18)
    elif m == 'draftjoin': glue(LF + '/tmp/draft', 27, sys.argv[2], False)
