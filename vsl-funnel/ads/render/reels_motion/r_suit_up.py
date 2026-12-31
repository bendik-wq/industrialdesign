"""The reel "suit_up": a great library at night; on "before I even had business ... before I had anything" it is taken away piece by piece and what is left is the bright cafe he was really filmed in. The calls build the office up again. The plastic chair was there all the time.
    python3 r_suit_up.py still OUT.jpg N [N ...]   frames (K=.5 smaller) ;  strip OUT.jpg N0 N1 COUNT COLS
    python3 r_suit_up.py frames                    frames of the take that need a cut-out ;  cut W/N A-B ...
    python3 r_suit_up.py map ; check ; part W/N ; join OUT.mp4 ; draft W/N ; draftjoin OUT.mp4 ; voice OUT.wav
Two pictures of every moment, him at exactly the same place in both: L = the set (club_aura, study), W = the room as it was filmed (bare_room) with the table he sits at. world(n) says which of its pieces stands, how bright the day is, and what never goes: he, the telephone, the chair (props_office)."""
import functools, json, os, subprocess as sp, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab', HERE + '/../longform']; LF = os.environ['LF']; HOUSE = os.environ.get('HOUSE', os.path.dirname(LF) + '/pro_impossible/tmp')
for k, v in (('ROOM', '/club'), ('CLUB', '/club'), ('AURA', '/aura')): os.environ.setdefault(k, HOUSE + v)
import cv2, numpy as np, studio as S, study as Y, neon as N, studio_cut as C, grade as GR, club_aura as A, bare_room as BR, props_office as PO
from scipy.ndimage import gaussian_filter1d
BR.OFF = (-.16, -.10)                                       # measured for the cut-outs of studio_cut.py (d1/s_align.py: phase correlation on his face); with the test cut of the module it was -.79
cv2.setNumThreads(1); F = 24000 / 1001; Q = S.Q; W, H = 1080, 1920; OW, OH = W * Q, H * Q; lerp = N.lerp; LOOSE = bool(os.environ.get('LOOSE')); bgr = S.bgr; LUM = S.LUM; PXM = Y.PXM
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u ** 3 * (u * (6 * u - 15) + 10)
def G(a, s, sy=None): return cv2.GaussianBlur(a, (0, 0), s, sigmaY=sy or s)
# ---------------------------------------------------------------- the cut, in frames of clean.mp4; edges read on the spectrogram
FR = [(368, 562), (16, 67), (82, 151), (213, 321), (572, 597), (616, 654), (706, 756), (819, 863), (896, 940), (951, 995), (1033, 1081)]
# every day before ... the calls | pop the suit on | what does he look like | and then you look at | hello | the owner, please | you get better and better | you realize | go out there | I don't know enough | you just learn
AT = np.cumsum([0] + [b - a for a, b in FR]).tolist(); TALK = AT[-1]; NF = TALK + 96; P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 = AT[:11]
_t = np.arange(NF - TALK); SRC = [f for a, b in FR for f in range(a, b)] + [int(round(v)) for v in 1003.5 - 7. * np.cos(np.pi * _t / 26.)]     # at the end he says nothing and looks at us: 996 to 1011, there and back
_fc = np.load(LF + '/face.npz')['p']; FX = np.nanmean(_fc[:, C.OVAL, 0], 1)
ROW = 2150                                                  # row of the take that lies on the far edge of the table he sits at: just below the front edge of the table behind him
# ---------------------------------------------------------------- the pieces of the set, how they go (first frame, last frame), all inside one unmoved picture
GO = dict(town=(40, 48), books=(55, 68), wood=(71, 80), lamp=(83, 90), seat=(92, 99), desk=(99, 113)); DAY = (39, 124)      # had business | -iness | even before | (breath) | I had | anything
ROWS = [('u', i) for i in (2, 1, 0)] + [('l', i) for i in range(7, -1, -1)]                                                 # shelves from the top down
NIGHT, LAMP_ON = P5, P5 - 1                                # his hand is a telephone for only half a second: the light must be there
# ---------------------------------------------------------------- shots. s = his size, te = far edge of the table, px = his place, fx = a fixed place of the take (nothing swims), hall = side of the room, alone = the lens is nearer than the telephone: it is not in the picture
SHOT = [(0, dict(name='library', s=(.645, .66), px=650, te=1336, ease=(-12, 36))),
    (P2, dict(name='pop', alone=True, s=(.76, .775), px=470, te=1430)),
    (P3, dict(name='like', s=(.62, .625), px=700, te=1330)),
    (P3 + 26, dict(name='slick', alone=True, s=(.98, 1.0), px=520, te=1690)),
    (P4, dict(name='look', alone=True, s=(.70, .71), px=560, te=1480)),
    (P4 + 37, dict(name='near', s=.66, px=345, te=1287, view='phone_near')),
    (P5, dict(name='hello', alone=True, s=(.625, .63), px=452, te=1345, hall=18)),
    (P6, dict(name='owner', s=(.68, .695), px=610, te=1336, hall=12)),
    (P7, dict(name='better', s=(.63, .645), px=580, te=1340, hall=15)),
    (P8, dict(name='good', alone=True, s=(.62, .635), px=(420, 430), te=1333, hall=15)),
    (P9, dict(name='go', alone=True, s=(.84, .862), px=470, te=1440)),
    (P10, dict(name='enough', alone=True, s=(.72, .74), px=560, te=1436, hall=5)),
    (P11, dict(name='learn', alone=True, s=(.82, .805), px=560, te=1446)),
    (TALK, dict(name='end', s=.645, px=650, te=1336)), (NF, {})]
def shot(n): i = max(k for k, x in enumerate(SHOT[:-1]) if n >= x[0]); return SHOT[i][0], SHOT[i + 1][0], SHOT[i][1]
def pair(v): return v if isinstance(v, tuple) else (v, v)
@functools.lru_cache(64)
def anchor(a, b, name): return 1800. if name in ('library', 'end') else float(np.nanmean(FX[SRC[a:b]]))
def camera(n):
    a, b, o = shot(n); e = ez(n, *o['ease']) if 'ease' in o else (n - a) / max(1, b - a); s0, s1 = pair(o['s']); s = lerp(s0, s1, e); r = s / s0; te = 960 + (o['te'] - 960) * (1 + 1. * (r - 1)); foot = te + (2160 - ROW) * s; px = float(lerp(*pair(o['px']), e))
    return dict(s=s, px=px, fx=anchor(a, b, o['name']), tx=float(lerp(*pair(o.get('tx', 0.)), e)), tz=Y.HE * (1 - .62 / s) * .8, te=te, foot=foot, face=(px, foot - 1080 * s), dx=float(o.get('hall', px - 628)), dy=0.)
# ---------------------------------------------------------------- what stands, what shines
def world(n):
    """town, wood, lamp, seat, desk: (is it there 0..1, how far has it slid, its speed); rows: is it there, is it lit; day = 0 night of the set .. 1 the day outside; q = how far he himself stands in that day"""
    w = {k: [1., 0., 0.] for k in ('town', 'wood', 'lamp', 'seat', 'desk')}; w['rows'] = np.ones(len(ROWS)); w['lit'] = np.ones(len(ROWS)); st = dict(X=.62, strip=1., city=1., win=1., lamp=1., soft=1., fill=.10, mirror=.42); w.update(st=st, day=0., mode='set', him=LIT, key=1.)
    if n < P2:                                              # taken away
        def off(k, L, p=2.1):
            a, b = GO[k]; f = lambda t: L * max(0., min(1.1, (t - a) / (b - a))) ** p
            w[k] = [float(n < b), f(n), f(n + .5) - f(n - .5)]
        off('town', 1330.); off('wood', -2150.); off('lamp', -420.); off('seat', 900.); a, b = GO['desk']; te = camera(n)['te']; y_ = lambda t: te + (1930 - te) * max(0., min(1., (t - a) / (b - a))) ** 1.35; u_ = lambda t: 1.45 - 1.45 * (te - 960) / (y_(t) - 960); w['desk'] = [float(n < b), u_(n), u_(n + .5) - u_(n - .5)]      # its edge comes down the picture almost evenly: no jump in brightness at the end
        a, b = GO['books']
        for i in range(len(ROWS)): w['rows'][i] = 1 - sm(n, a + i * (b - a - 3) / (len(ROWS) - 1), a + 3 + i * (b - a - 3) / (len(ROWS) - 1))
        u = min(1., max(0., (n - DAY[0]) / (DAY[1] - DAY[0]))); w['day'] = .6 * u + .4 * u * u * (3 - 2 * u); w['mode'] = 'day' if n > DAY[1] else 'mix' if n > GO['town'][0] else 'set'
    if P2 <= n < NIGHT: w.update(day=1., mode='day')
    if NIGHT <= n: w['mode'] = 'night'
    if NIGHT <= n < TALK:                                   # built again: every piece is found by the light, where it always stood
        up = lambda a, k=9: sm(n, a, a + k); on = up(LAMP_ON, 5); st.update(lamp=on, soft=.25 + .75 * up(P8 + 2, 16)); w['lamp'][0] = max(.55, on); w['him'] = lerp(.13, LIT, on)
        t = up(P6 + 12, 12); t2 = up(P8 + 12, 18); w['town'][0] = max(t, t2); st['city'] = .30 * t + .70 * t2; st['win'] = t2; w['one'] = t * (1 - t2)
        w['seat'][0] = up(P7 + 2, 10); T = [P7 + 16 + 5 * i for i in range(6)] + [P8 + 2 + 3 * i for i in range(5)]          # one shelf for every few words, from below
        for i in range(len(ROWS)): v = up(T[len(ROWS) - 1 - i], 6); w['lit'][i] = v; w['rows'][i] = max(v, up(P7 + 4, 14))      # the dark shelves stand, then they light up
        w['wood'][0] = up(P7 + 4, 14); w['desk'][0] = up(P8 + 1, 12)
    if n >= TALK: q = sm(n, ASK[0] - 12, ASK[0] + 6) * (1 - sm(n, NF - 15, NF - 2)); st.update(strip=lerp(1., .16, q), lamp=lerp(1., .22, q), soft=lerp(1., .4, q), city=lerp(1., .5, q), fill=lerp(.1, .03, q)); w.update(him=lerp(LIT, .30, q), key=lerp(1., .3, q), ask=sm(n, ASK[0] - 3, ASK[0] + 8) * (1 - sm(n, NF - 18, NF - 9)), dark=sm(n, ASK[0] - 14, ASK[0] - 2) * (1 - sm(n, NF - 10, NF - 1)))      # the telephone is gone before the word comes, and back after it
    return w
LIT = 1.02                                                  # his light in the finished room
ASK = (TALK + 16, NF - 9)
# ---------------------------------------------------------------- the set, plane by plane
_L = {}
def kept(key, f):
    """the last few heavy layers stay in memory as long as the camera stands"""
    if key not in _L:
        while len(_L) > 8: _L.pop(next(k for k in _L if k != 'slim'))
        _L[key] = f()
    return _L[key]
def slim():
    """at 1080 the layers that were rendered for 4K are kept at layout size: the process stays under 1.5 GB"""
    if Q > 1 or 'slim' in _L: return
    _L['slim'] = 1
    for q in ('chair_lamp', 'chair_key', 'chair_soft', 'lamp_on', 'lamp_soft'): a = A.exr(q); A._M[q, 0.] = cv2.resize(a, (A.FW, A.FH), interpolation=cv2.INTER_AREA); del a
def ck(c, *k): return tuple(round(float(c[q]), 3) for q in ('tx', 'tz', 'dx', 'dy')) + k
def rowmask(c):
    """for every shelf where its books stand: soft in y and x -> (rows, OH), (rows, OW)"""
    k, sx, sy = (float(v) for v in A.seat(A.YE, c)); s = PXM / A.YE; y = (np.arange(OH) + .5) / Q; x = (np.arange(OW) + .5) / Q; fy = lambda z: 760 + (960 - s * (z - 1.05) - 760) * k + sy; fx = lambda X: 540 + s * X * k + sx; Y_, X_ = [], []
    for w, i in ROWS:
        z = .10 + .355 * i if w == 'l' else A.GZ + .15 + .355 * i; a, b = fy(z + .355 - .040), fy(z + .008); Y_.append(np.clip((y - a) / 7 + .5, 0, 1) * np.clip((b - y) / 7 + .5, 0, 1)); m = np.zeros(OW)
        for p, q in ((-1.50, -.62), (-.50, .055)): p = max(p, -.90) if w == 'u' else p; m = np.maximum(m, np.clip((x - fx(p)) / 8 + .5, 0, 1) * np.clip((fx(q) - x) / 8 + .5, 0, 1))
        X_.append(m)
    return np.float32(Y_), np.float32(X_)
def shift(a, dx, dy, border=cv2.BORDER_CONSTANT): return cv2.warpAffine(a, np.float32([[1, 0, dx * Q], [0, 1, dy * Q]]), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=border)
def smear(a, v, ax):
    """what the shutter makes of a piece that slides"""
    k = int(min(150, abs(v) * .55) * Q) | 1; return cv2.blur(a, (k, 1) if ax == 'x' else (1, k), borderType=cv2.BORDER_REPLICATE) if k > 2 else a
def scenery(n, c, w):
    """what stands behind him -> (light, already times its cover ; cover)"""
    slim(); st = w['st']; B = Y.bench(); g = lambda k: st.get(k, 1.)
    def hall(): a, b = A.graze(), A.exr('hall_soft', A.GAIN['blur']); z = A.zmap(); return A.far(np.concatenate([A.soft(a[..., :3] * A.GAIN['strip'], .16) * bgr(1.10, .77, .80) * 1.35, b[..., 3:]], -1), z, c), A.far(b[..., :3], z, c) * A.GAIN['soft'], A.far(A.lampfar(), z, c) * A.GAIN['lamp']
    # the town
    t = w['town']; Gb = B.GAIN
    def town(): l = lambda a: a * np.where(a @ LUM > .14, (.14 + .18 * (1 - np.exp(-np.maximum(a @ LUM - .14, 0) / .20))) / np.maximum(a @ LUM, 1e-4), 1.)[..., None]; a, b = A.npy('city2') * Gb['city'], A.npy('rooms2') * Gb['win']; return B.sheet(l(a), c, B.D['city']), B.sheet(l(a + b), c, B.D['city'])
    P = np.zeros((OH, OW, 3), np.float32); cov = np.zeros((OH, OW), np.float32)
    if t[0] > 0:
        a, b = kept(ck(c, 'town'), town); T = (a + (b - a) * st['win']) * st['city'] * 1.2; T = A.beacon(T, st, c, n)
        if w.get('one', 0) > 0: x, y = ONE; k_, sx, sy = A.seat(95., c); A.spots(T, [(540 + (x - 540) * k_ + sx, 760 + (y - 760) * k_ + sy, 11., bgr(1., .70, .42) * (.42 * w['one']))])
        cv = np.full((OH, OW), t[0], np.float32); T = T * t[0]
        if t[1] > 0: T = smear(shift(T, 0, t[1]), t[2], 'y'); cv = smear(shift(cv, 0, t[1]), t[2], 'y')
        if w['mode'] == 'night': a = np.clip(kept(ck(c, 'hall'), hall)[0][..., 3], 0, 1); T, cv = T * (1 - a)[..., None], cv * (1 - a)      # built again it stands in its window from the start
        P, cov = T, cv
    # the library: books lit from under their boards, the wood, the lamp's reach
    if w['wood'][0] > 0 or w['rows'].any():
        a, b, l = kept(ck(c, 'hall'), hall); My, Mx = kept(ck(c, 'rows'), lambda: rowmask(c)); inb = np.einsum('ry,rx->yx', My, Mx); lit = np.einsum('ry,rx->yx', My * np.float32(w['lit'])[:, None], Mx) + (1 - inb) * w['wood'][0]; keep = np.einsum('ry,rx->yx', My * np.float32(w['rows'])[:, None], Mx) + (1 - inb) * w['wood'][0]
        h = a[..., :3] * (lit * g('strip'))[..., None] + b * g('soft') + l * st['lamp']; al = np.clip(a[..., 3], 0, 1) * keep; h = h * keep[..., None]; d = w['wood']
        if d[1]: h, al = smear(shift(h, 0, d[1]), d[2], 'y'), smear(shift(al, 0, d[1]), d[2], 'y')
        P = P * (1 - al[..., None]) + np.maximum(h, 0); cov = cov * (1 - al) + al
    # the lamp
    d = w['lamp']
    if d[0] > 0:
        def lamp(): q = lambda v: B.sheet(v, c, B.D['lamp']); o = A.lampl('lamp_on')[..., :3] * bgr(1., 1.02, 1.75) * Gb['lamp']; s_ = A.lampl('lamp_soft'); return q(o), q(np.concatenate([s_[..., :3] * Gb['lamp_soft'], s_[..., 3:]], -1))
        o, s_ = kept(ck(c, 'lamp'), lamp); v = np.maximum(o * st['lamp'] + s_[..., :3] * g('soft'), 0); al = np.clip(s_[..., 3], 0, 1); f = min(1., d[0])
        if d[1]: v, al = smear(shift(v, d[1], 0), d[2], 'x'), smear(shift(al, d[1], 0), d[2], 'x')
        a = cv2.resize(v, (270, 480), interpolation=cv2.INTER_AREA) * bgr(1., .74, .62); a = Y.up(G(a, 5) * .10 + G(a, 26) * .16); P = (P + .75 * a * f) * (1 - f * al[..., None]) + v * f + .25 * a * f; cov = cov * (1 - f * al) + f * al
    # his chair
    d = w['seat']; pl = plastic(c)
    if pl is not None: P, cov, w['_chair'] = put_chair(P, cov, pl, w, d)
    if d[0] > 0:
        def seat(): q = lambda k: A.exr(k); L_ = lambda k: A.lay(np.concatenate([q(k)[..., :3], np.maximum(q('chair_lamp')[..., 3:], q('chair_key')[..., 3:])], -1), A.CH, {**c, 'dx': c['dx'] + SEAT[0] * c['s'] / .62}, SEAT[1] + c['face'][1] - (760 + (A.FY0 - 760) * A.seat(A.CH, c)[0])); return L_('chair_lamp'), L_('chair_key'), L_('chair_soft')
        a, b, s_ = kept(ck(c, 'seat', round(c['face'][1], 2)), seat); v = np.maximum(a[..., :3] * bgr(1., .92, 1.25) * (st['lamp'] * A.GAIN['ch_lamp']) + b[..., :3] * (.86 * w['key'] * min(1., w['him'] / .5) * A.GAIN['ch_key']) + s_[..., :3] * (g('soft') * max(.05, st['city']) ** .5 * A.GAIN['ch_soft']), 0); al = np.clip(a[..., 3], 0, 1)
        if d[1]: v, al = smear(shift(v, 0, d[1]), d[2], 'y'), smear(shift(al, 0, d[1]), d[2], 'y')
        P = P * (1 - d[0] * al[..., None]) + d[0] * v; cov = cov * (1 - d[0] * al) + d[0] * al
        if w.get('_chair') is not None: w['_chair'] = w['_chair'] * (1 - al * d[0])
    return P, cov
ONE = (750., 430.); SEAT = (112., 0.)
# ---------------------------------------------------------------- what never goes: the telephone and the plastic chair (props_office.py)
@functools.lru_cache(3)
def prop(view):
    p = f'{LF}/tmp/props/{view}.npz'
    if not os.path.exists(p):
        assert LOOSE, f'missing: {p}'; return None
    z = np.load(p); D = {k: z[k].astype(np.float32) / (255 if z[k].dtype == np.uint8 else 1) for k in z.files}; h, w = D['a'].shape; y, x = np.mgrid[0:h, 0:w]; e = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / 70., 0, 1); e = np.float32(e * e * (3 - 2 * e))
    for k in D:                                             # the shadow ends inside its picture ; no spark of a lamp in the polish
        if k[:2] == 's_': r = np.float32(np.median(np.concatenate([D[k][-12:].ravel(), D[k][:, :12].ravel()]))); D[k] = 1 - np.clip(1 - D[k] / max(r, .5), 0, 1) * e
        if k[:2] == 'm_': D[k] = np.minimum(D[k], .35)
    return D
def shine(w, day, view=''):
    """strength of every lamp on them -> {lamp: colour}"""
    st = w['st']; a = dict(lamp=bgr(1., .66, .40) * .8 * st['lamp'], cold=bgr(.42, .62, 1.) * .27 * st['city'], rim=bgr(1., .78, .56) * .30 * (.15 + .85 * st['lamp']), key=bgr(1., .86, .74) * .30 * w['him'] / LIT * w['key'], day=bgr(1., 1., 1.) * 0, win=bgr(1., 1., 1.) * 0, env=bgr(.9, .95, 1.) * .012)
    if view != 'chair' and w.get('dark', 0) > 0: a = {k: v * (1 - .985 * w['dark']) for k, v in a.items()}      # the request stands in front of the telephone: it goes into the dark
    return dict(lamp=a['lamp'] * 0, cold=a['cold'] * 0, rim=a['rim'] * 0, key=bgr(1., .98, .96) * .25, day=bgr(1., 1., 1.02) * (.85 if view == 'chair' else .42), win=bgr(.95, .98, 1.04) * .8, env=bgr(1., 1., 1.) * (.75 if view == 'chair' else .30)) if day else a
def place(view, c, o):
    """where the render stands in this shot: it belongs to the take, so it grows with him about the edge of the table -> matrix"""
    v = PO.VIEWS[view]; x0, y0, _, _ = v['box']; s0 = 1.; d = prop(view); f = d['a'].shape[1] / (v['box'][2] - x0)
    if view == 'phone_near': k = 1.; X, Y0 = x0, y0
    else: k = c['s'] / .66; mx, my = o.get('phone', (0, 0)) if view == 'phone' else (0, 0); X = c['px'] + (x0 + (0 if view == 'chair' else 0) - 650) * k + mx; Y0 = c['te'] + (y0 - (1408 if view == 'phone' else 1420)) * k + my
    return S.place_(k / f, X, Y0)
def warp(a, M): return cv2.warpAffine(a.astype(np.float32), M, (OW, OH), flags=cv2.INTER_LINEAR if M[0, 0] <= 1.05 else cv2.INTER_CUBIC)
def lit(D, L, pre=''): return np.maximum(sum(D[pre + k] * v for k, v in L.items() if v.any() and pre + k in D), 0)
def phone(P, W_, c, o, w, focus=0.):
    """on both tables: its shadow, its picture in the polish, itself. -> P, W, its cover"""
    view = o.get('view', 'phone'); D = prop(view)
    if D is None or o.get('alone'): return P, W_, np.zeros((OH, OW), np.float32)
    M = place(view, c, o); a = warp(D['a'], M); r = []; te = int(c['te'] * Q); a = A.disc(a, focus * Q) if focus else a
    for I, day in ((P, 0), (W_, 1)):
        if I is None: r.append(None); continue
        L = shine(w, day); g = {k: float(v @ LUM) for k, v in L.items()}; g = {k: v * {'day': 1., 'win': .35, 'env': .5, 'key': .5}.get(k, 1.) for k, v in g.items()}; s = sum(g.values()) + 1e-6; sh = warp(1 - sum(D['s_' + k] * v for k, v in g.items()) / s, M) if 's_day' in D else a * 0; sh[:te] = 0; I = I * (1 - np.clip(sh, 0, 1) * (.92 if day else .85))[..., None]
        if 'ma' in D: m = lit(D, L, 'm_'); mm = warp(m, M); ma = warp(D['ma'], M); mm[:te] = 0; ma[:te] = 0; b = 7. if day else 3.2; rf = .07 if day else .30; I = I * (1 - rf * np.clip(G(ma, b, b * 2), 0, 1))[..., None] + G(mm, b, b * 2) * rf
        X = warp(lit(D, L), M); X = A.disc(X, focus * Q) if focus else X; r.append(I * (1 - a[..., None]) + X)
    return r[0], r[1], a
def plastic(c):
    D = prop('chair')
    return None if D is None else D
def put_chair(P, cov, D, w, seat):
    c = w['_c']; M = place('chair', c, {}); a = A.disc(warp(D['a'], M), 4.5 * Q); X = A.disc(warp(lit(D, shine(w, 0, 'chair')), M), 4.5 * Q); a[int(c['te'] * Q):] = 0; return P * (1 - a[..., None]) + X * CHAIR_NIGHT, cov * (1 - a) + a, a
CHAIR_NIGHT = 1.
# ---------------------------------------------------------------- him, and the take behind him
_px = {}; _big = {}
def small(f):
    import pv
    if _px.get('f') != f:
        if not 0 <= f - _px.get('n', -9) < 4: _px.pop('g', None); _px['g'] = pv.frames((f + .01) / F, 1095 - f)
        while True:
            g, im, a = next(_px['g'])
            if g >= f: break
        assert g == f, (g, f); _px.update(f=f, n=f + 1, v=(im.copy(), a.copy()))
    return _px['v']
def big(f):
    """frame f of the 4K take, read on in one go as long as the frames follow each other"""
    if os.environ.get('SMALL'): return cv2.resize(small(f)[0], (3840, 2160), interpolation=cv2.INTER_LINEAR)
    if _big.get('f') != f:
        if not 0 < f - _big.get('f', -99) < 30:
            if 'p' in _big: _big['p'].stdout.close(); _big['p'].kill(); _big['p'].wait()
            _big['p'] = sp.Popen(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', f'{max(0, f / F - .004):.4f}', '-i', LF + '/clean.mp4', '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE, stderr=sp.DEVNULL); _big['f'] = f - 1
        while _big['f'] < f: b = _big['p'].stdout.read(3840 * 2160 * 3); _big['f'] += 1
        _big['v'] = np.frombuffer(b, np.uint8).reshape(2160, 3840, 3)
    return _big['v']
def web(F_, al, o, f):
    """between the fingers of a fast hand the nets keep the pale wall. That wall is known (the empty room, ../reels_motion/platebuild.py) and has no colour, skin has: how far a pixel is on the way from one to the other is how much of it is hand"""
    if 'plate' not in _big: st = json.load(open(LF + '/stage.json')); _big['plate'] = (cv2.imread(LF + '/room/plate.png'), (st['ox'], st['oy']), np.load(LF + '/room/track.npz')['M'], cv2.dilate(cv2.imread(LF + '/room/hole.png', 0), C.E(6)))
    P, oo, MM, HO = _big['plate']; h, w = al.shape; cs = C.S; M = MM[f]; X = M.copy(); X[:, 2] = 4 * M[:, 2] + oo + (M[:, :2] @ np.array((-1.5, -1.5)) + 1.5); X = np.float64(X); X[:, 2] += X[:, :2] @ (np.array(o, float) / cs); X[:, :2] /= cs
    B = cv2.warpAffine(P, X, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); x0, y0_ = int(o[0]), int(o[1]); I = cv2.resize(big(f), (2880, 1620), interpolation=cv2.INTER_AREA)[y0_:y0_ + h, x0:x0 + w].astype(np.float32); Ib = cv2.GaussianBlur(I, (0, 0), 1.2); cb = B[..., 2] - B[..., 0]; ci = Ib[..., 2] - Ib[..., 0]; pale = np.clip((B.mean(2) - 165) / 25, 0, 1) * np.clip((26 - np.abs(cb)) / 8, 0, 1); pale = pale * (1 - cv2.GaussianBlur(cv2.dilate(np.uint8(np.ptp(B, axis=2) > 34), C.E(16)).astype(np.float32), (0, 0), 3))      # not beside the flowers in the window
    P_ = _fc[f][C.OVAL] * cs - np.array(o); face = np.zeros((h, w), np.uint8); cv2.fillConvexPoly(face, np.round(P_).astype(np.int32), 1); face[:int(np.clip(P_[:, 1].mean(), 0, h))] = cv2.dilate(face, C.E(45))[:int(np.clip(P_[:, 1].mean(), 0, h))]; face = cv2.dilate(face, C.E(7))
    skin_ = (ci > 26) & (al > .95) & (face == 0); n_ = cv2.dilate(cv2.resize(np.float32(skin_), (w // 8, h // 8), interpolation=cv2.INTER_AREA), C.E(14)); near = cv2.resize(cv2.GaussianBlur(np.clip(n_ * 3, 0, 1), (0, 0), 2), (w, h)); y0 = P_[:, 1].min() - .1 * np.ptp(P_[:, 1]); reg = near * pale * (1 - cv2.GaussianBlur(face.astype(np.float32), (0, 0), 3)) * np.clip((np.arange(h, dtype=np.float32)[:, None] - y0) / 40, 0, 1)
    ho = cv2.warpAffine(HO, X, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32) / 255; same = np.clip((24 - np.abs(Ib - B).mean(2)) / 12, 0, 1) * np.clip((B.mean(2) - 110) / 30, 0, 1) * (1 - np.clip(ho * 2, 0, 1)) * np.float32(np.arange(w) > P_[:, 0].max() - .1 * np.ptp(P_[:, 0]))[None]; chip = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(np.uint8((same > .5) & (al > .4) & (ci < 24)), cv2.MORPH_OPEN, C.E(3)), C.E(7)).astype(np.float32), (0, 0), 1.2) * np.clip((Ib.mean(2) - 78) / 25, 0, 1); same = np.maximum(same, chip); al = al * (1 - same * (1 - reg) * (1 - cv2.GaussianBlur(face.astype(np.float32), (0, 0), 2)) * np.float32(ci < 24))      # a chip of the window beside his hair: it is the empty room to the last pixel
    ly = np.arange(h, dtype=np.float32)[:, None]; lx = np.arange(w, dtype=np.float32)[None]; side = np.clip((lx - P_[:, 0].max() - 8) / 8, 0, 1) * np.clip((ly - P_[:, 1].min() - 10) / 20, 0, 1) * np.clip((P_[:, 1].max() - .15 * np.ptp(P_[:, 1]) - ly) / 20, 0, 1) * np.clip((P_[:, 0].max() + .42 * np.ptp(P_[:, 0]) - lx) / 20, 0, 1); al = al * (1 - side * np.clip((Ib.mean(2) - 92) / 26, 0, 1) * np.clip((22 - ci) / 8, 0, 1))      # beside his temple nothing of him is pale: leaves and window behind the hair
    if skin_.sum() < 2000 or reg.max() < .3: return F_, al
    cs_ = float(np.percentile(ci[skin_], 25)); t = np.clip((ci - cb) / np.maximum(cs_ - cb, 12), 0, 1); S_ = np.percentile(Ib[skin_], 55, axis=0); ts = np.clip((cv2.GaussianBlur(ci, (0, 0), 3.6) - cb) / np.maximum(cs_ - cb, 12), 0, 1); t = np.where(t < .5, np.minimum(ts, .5) * .85 + t * .15, t); r_ = (Ib - (B + t[..., None] * (S_ - B))) @ np.float32((.114, .587, .299)); d = np.maximum(np.clip((r_ - 22) / 14, 0, 1) * np.clip((ci - cb - 7) / 8, 0, 1), np.clip((-r_ - 38) / 26, 0, 1)); a = np.clip((t - .20) / .54, 0, 1)      # what is brighter than wall and skin mixed is a finger nail, what is much darker is cloth or hair: there the nets are right
    a = a * a * (3 - 2 * a) * np.clip((Ib[..., 2] - Ib[..., 1] - 1) / 5, 0, 1) * np.clip((np.abs(Ib - B).mean(2) - 9) / 9, 0, 1); l_ = Ib @ np.float32((.114, .587, .299)); him_ = np.clip((float(S_ @ np.float32((.114, .587, .299))) + 3 - l_) / 14, 0, 1);      # the wall is brighter than skin: what is darker is he
    a2 = np.maximum(np.maximum(a, him_), al * d) * reg + al * (1 - reg); A = np.maximum(a2, .15)[..., None]; G_ = np.clip((I - (1 - A) * B) / A, 0, 255); G_ = np.minimum(G_, I + 6); u = (np.clip((a2 - .22) / .5, 0, 1) * np.float32(1.) + him_ * (1 - np.clip((a2 - .22) / .5, 0, 1)))[..., None]; G_ = np.float32(S_) * .96 * (1 - u) + G_ * u; k = (np.clip(reg * 1.5, 0, 1) * np.float32((a2 < .98) | (al < .98)))[..., None]; k = cv2.GaussianBlur(k, (0, 0), .8)[..., None]; return np.clip(F_ * (1 - k) + G_ * k, 0, 255).astype(np.uint8), np.clip(a2, 0, 1).astype(np.float32)
def him(n):
    f = SRC[n]; p = f'{LF}/cut/{f:05d}'
    if os.path.exists(p + '.png') and not os.environ.get('SMALL'): o = np.load(p + '.npy'); return (*web(cv2.imread(p + '.jpg'), cv2.imread(p + '.png', -1).astype(np.float32) / 255, o, f), o), C.S
    if world(n)['mode'] == 'day': im, a = small(f); return (im, a, (0., 0.)), .25      # by day the take itself is the picture, his outline is only needed for shadow and blur
    if not LOOSE: sys.exit(f'STOP: no cut-out for frame {n} (frame {f} of the take)')
    t = f'{LF}/cut_t/{f}.npz'
    if os.path.exists(t) and not os.environ.get('SMALL'): z = np.load(t); return (z['F'], z['a'].astype(np.float32) / 255, (0., 0.)), 1.
    im, a = small(f); return (im, a, (0., 0.)), .25
# people, posters, signs in the take: (x0, y0, x1, y1, how far out of focus), pixels of the 4K picture
HIDE = [(-60, 1290, 1740, 1960, 8.), (1130, 1420, 1500, 1740, 26.), (500, 1620, 800, 1960, 24.), (-80, 1080, 330, 1700, 26.), (320, 1420, 580, 1700, 24.), (820, 1480, 1040, 1820, 19.), (1000, 1420, 1220, 1560, 20.), (1050, 1340, 1160, 1400, 12.), (2030, 750, 2330, 1180, 7.)]
def privacy(im, a):
    """the far end of the cafe a good deal out of focus; whoever sits there and whatever is written there beyond knowing. He is not in the blur, and it does not touch him"""
    q = 4; s = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA).astype(np.float32); m = cv2.dilate(cv2.resize(a, (960, 540), interpolation=cv2.INTER_AREA), C.E(3)); fr = np.clip(1 - m * 1.6, 0, 1); o = im
    for x0, y0, x1, y1, r in HIDE:
        X0, Y0, X1, Y1 = max(0, x0 - 60), max(0, y0 - 60), min(3840, x1 + 60), min(2160, y1 + 60); sl = slice(Y0 // q, -(-Y1 // q)), slice(X0 // q, -(-X1 // q)); big_ = slice(sl[0].start * q, sl[0].stop * q), slice(sl[1].start * q, sl[1].stop * q); pad = int(r / q * 3) + 4; e = slice(max(0, sl[0].start - pad), sl[0].stop + pad), slice(max(0, sl[1].start - pad), sl[1].stop + pad)
        w = fr[e][..., None] + 1e-3; b = A.disc(s[e] * w, r / q) / A.disc(w[..., 0], r / q)[..., None]; b = G(b, .8); b = b[sl[0].start - e[0].start:, sl[1].start - e[1].start:][:sl[0].stop - sl[0].start, :sl[1].stop - sl[1].start]; s[sl] = s[sl] + (b - s[sl]) * 0; b = cv2.resize(b, None, fx=q, fy=q, interpolation=cv2.INTER_CUBIC)
        yy, xx = np.mgrid[big_[0], big_[1]].astype(np.float32); f = 45.; k = np.clip(np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)) / f + .5, 0, 1); k = k * k * (3 - 2 * k) * (1 - a[big_])
        if o is im: o = im.copy()
        o[big_] = np.clip(o[big_] * (1 - k[..., None]) + b * k[..., None], 0, 255)
    return o
def cloth(F_):
    """the light of the take: the glass door behind him lies as a pale veil over everything dark, blue on one shoulder. In the night of the set the veil goes (one black point for all of him, a little less colour), and the black shirt is black"""
    f = F_.astype(np.float32); V = np.float32((.114, .587, .299)); sk = G(np.clip(S.skin(F_) * 1.6, 0, 1), 3.); l = f @ V; k = np.clip((125 - l) / 45, 0, 1) * (1 - sk); kb = np.clip((190 - l) / 60, 0, 1) * (1 - sk) * np.clip((f[..., 0] - f[..., 2] - 2) / 12, 0, 1); k = np.maximum(k, kb); f = np.maximum(f - 13., 0) * (255 / 242.); l = np.maximum(l - 13, 0) * (255 / 242.); f = l[..., None] + (f - l[..., None]) * (.93 - .86 * k * np.clip((f[..., 0] - f[..., 2] + 6) / 10, 0, 1))[..., None]; t = l * (.52 + .26 * np.clip((l - 20) / 90, 0, 1) * (1 - kb)); g = np.where(l > .5, (l + (t - l) * k) / np.maximum(l, .5), 1.); return np.clip(f * g[..., None], 0, 255).astype(np.uint8)
def cafe(n, c, A_=None):
    """the take in the frame, untouched where he is -> linear"""
    f = SRC[n]; im = big(f); (Fg, a, of), cs = him(n) if not (LOOSE and os.environ.get('SMALL')) else ((None, small(f)[1], (0., 0.)), .25); a4 = np.zeros((2160, 3840), np.float32)
    if cs < 1 and of[0] == 0 and of[1] == 0: a4 = cv2.resize(a, (3840, 2160), interpolation=cv2.INTER_LINEAR)
    elif cs == 1.: a4 = a
    else: M = np.float32([[1 / cs, 0, of[0] / cs + (1 / cs - 1) / 2], [0, 1 / cs, of[1] / cs + (1 / cs - 1) / 2]]); a4 = cv2.warpAffine(a, M, (3840, 2160), flags=cv2.INTER_LINEAR)
    return S.lin(BR.raw(privacy(im, np.clip(a4, 0, 1)), c['fx'], c['s'], c['px'], c['foot'], size=(OW, OH)).astype(np.float32) / 255)
# ---------------------------------------------------------------- the table he sits at: pale laminate, the same as the one behind him
@functools.lru_cache(1)
def board(): ppm = 900 * Q; h, w = int(.92 * ppm), int(1.9 * ppm); f = Y.field; return (1 + .016 * f(h, w, .0016 * ppm, .10 * ppm, 3) + .010 * f(h, w, .008 * ppm, .30 * ppm, 4) + .016 * f(h, w, .0009 * ppm, .02 * ppm, 5) + .009 * f(h, w, .05 * ppm, .5 * ppm, 6)).astype(np.float32), ppm
PALE = S.lin(np.float32((214, 229, 243)) / 255)             # measured on the table in the take
def laminate(I, Al, c, w, day):
    """I = the picture above it (linear), Al = his cover. -> rows from te down"""
    te = c['te']; tb = int(round(te * Q)); y = (np.arange(tb, OH, dtype=np.float32) + .5) / Q; h = len(y); dy = np.maximum(y - te, 0); far = 1.45; hz = 960. if c.get('hz') is None else c['hz']; d = (far * (te - 960) / np.maximum(y - 960, 1))[:, None]; x = ((np.arange(OW, dtype=np.float32) + .5) / Q)[None]; u = (x - 540 - c['dx']) * d / PXM; T, ppm = board(); g = cv2.remap(T, np.float32((u + .95) * ppm), np.repeat(np.float32((far - d) * ppm), OW, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    soft = np.clip((dy - 150) / 330, 0, 1)[:, None]; g = g * (1 - soft) + G(g, 5. * Q) * soft; w4, h4 = W // 4, max(2, h // (4 * Q)); s4 = lambda a: cv2.resize(a, (w4, H // 4), interpolation=cv2.INTER_AREA); i = np.clip(np.round(2 * te / 4 - (te / 4 + np.arange(h4)) - 1).astype(int), 0, H // 4 - 1); mir = s4(I)[i]; ha = s4(Al)[i]; t = (np.arange(h4) * 4 + 2.)[:, None]; k = np.clip(t / 120, 0, 1); bl = lambda a: G(a, 2.5, 4) * (1 - (k if a.ndim == 2 else k[..., None])) + G(a, 7, 16) * (k if a.ndim == 2 else k[..., None]); up = lambda a: cv2.resize(a.astype(np.float32), (OW, h), interpolation=cv2.INTER_CUBIC); mir = up(bl(mir)); ha = up(bl(ha)); touch = np.exp(-dy / 16.)[:, None] * .34 * np.clip(ha * 1.2, 0, 1) + np.exp(-dy / 90.)[:, None] * .20 * ha
    if day: E = (1.02 - .13 * np.clip(dy / 480, 0, 1)[:, None] + .05 * np.clip((x - 540) / 540, -1, 1)); P = PALE * (g * E * (1 - touch))[..., None]; rf = .17 * np.exp(-dy / 420.)[:, None, None]; P = P * (1 - rf) + mir * rf; P = np.minimum(P, .97)
    else:
        L = w['st']['lamp']; r2 = (u - Y.LAMP[0]) ** 2 + (d - Y.LAMP[2]) ** 2; z = Y.LAMP[1] - Y.DESK[1]; E = z / (r2 + z * z) ** 1.5; P = PALE * (g * (1 - touch * .8))[..., None] * ((L * .170 * E ** 1.5)[..., None] * bgr(1., .70, .44) + bgr(.6, .8, 1.) * (.0035 + .006 * w['st']['city']) + bgr(1., .86, .72) * .006 * w['him'] / LIT); P = P + mir * .13 * np.exp(-dy / 260.)[:, None, None]
        k_, sx, _ = Y.seat(Y.LAMP[2], c); xl = 540 + (100 - 540) * k_ + sx; P = P + (L * .060 * np.exp(-((x - xl) / 110) ** 2 - np.maximum(1660 - y[:, None], 0) / 330.) * (1 - .8 * ha))[..., None] * bgr(1., .80, .60)
    edge = np.exp(-((dy - 1.2) / 1.6) ** 2)[:, None, None]; return P * (1 + .05 * edge), tb
def night_room(Wr, c, st):
    """the cafe after closing time: street light in its windows, blue in its depth, and what the one lamp gives to ceiling and wall"""
    k, sx, sy = Y.seat(Y.LAMP[2], c); lx, ly = 540 + (100 - 540) * k + sx, 760 + (640 - 760) * k + sy; y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8 + 4; r = np.hypot(x - lx, (y - ly) * .9); up_ = .75 + .25 * np.clip((ly - y) / 260 + .5, 0, 1); g = Y.up((np.exp(-r / 150.) * .9 + np.exp(-r / 420.) * .55) * up_)[..., None]; l = Wr @ LUM; far = Y.up(np.exp(-((y - (c['te'] - 330 * c['s'] / .62)) / 170) ** 2))[..., None]
    return Wr ** 1.45 * bgr(.52, .80, 1.24) * (.024 + .085 * far) + Wr ** 1.15 * bgr(1., .66, .40) * g * (.17 * st['lamp'])
def pulled(D, tb, c, u, v):
    """the walnut top drawn towards the lens, u metres: what lies at depth d now lay at d + u -> picture, cover"""
    h = len(D); te = c['te'] * Q
    if u <= 0: return D, np.ones((h, 1), np.float32)
    y = np.arange(h) + tb + .5; d = 1.45 * (te - 960 * Q) / (y - 960 * Q); s = d + u; ys = 960 * Q + 1.45 * (te - 960 * Q) / s; al = np.clip((1.45 - s) / .012 + .5, 0, 1)[:, None].astype(np.float32); R = cv2.remap(D, np.repeat(np.arange(OW, dtype=np.float32)[None], h, 0), np.repeat(np.float32(ys - tb - .5)[:, None], OW, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = int(min(90, abs(v) * 900) * Q * np.clip(1., 0, 1)) | 1; return (cv2.blur(R * al[..., None], (1, k), borderType=cv2.BORDER_REPLICATE), cv2.blur(np.repeat(al, 3, 1), (1, k), borderType=cv2.BORDER_REPLICATE)[:, :1]) if k > 2 else (R * al[..., None], al)
# ---------------------------------------------------------------- words
def on(n, a, b, i=5, o=5):
    if not a <= n < b: return 0.
    e = lambda u: u * u * (3 - 2 * u); return e(min(1., (n - a + 1) / i) if i else 1.) * e(min(1., (b - n) / (o + 1)) if o else 1.)
INK = np.float32((.115, .10, .095))
# (from, to, words, middle, foot, comes, goes): they lie on the table in front of him, where no hand comes; ivory on the dark wood, ink on the pale top. Only in the two big faces they stand on his shirt
CAPS = [(0, 23, 'every day', 540, 1510, 0, 5), (26, 57, 'before I even had business', 540, 1512, 5, 4), (59, 100, 'before I had anything', 540, 1510, 5, 5), (138, 164, 'I suited up.', 540, 1510, 5, 5), (168, P2, 'I made the calls.', 540, 1512, 5, 0),
    (P2 + 34, P3, 'a deal maker', 540, 1514, 5, 0), (P3 + 3, P3 + 26, 'What does he look like?', 540, 1510, 4, 0), (P3 + 30, P3 + 52, 'He looks f*cking slick', 540, 1470, 4, 3), (P3 + 53, P4, 'he looks sexy.', 540, 1470, 4, 0),
    (P5 + 2, P6, 'Hello.', 452, 1470, 4, 0), (P6 + 3, P6 + 20, "I'd like to speak", 540, 1506, 5, 2), (P6 + 22, P7, 'to the owner, please.', 540, 1506, 3, 0), (P7 + 26, P8, 'better and better', 540, 1512, 5, 0), (P8 + 4, P9, 'how good you can be', 540, 1500, 6, 0),
    (P9 + 2, P9 + 27, 'You just go out there', 540, 1511, 4, 4), (P9 + 32, P10, 'f*ck it.', 540, 1511, 4, 0), (P10 + 3, P10 + 21, "I don't know enough", 540, 1511, 4, 3), (P10 + 22, P11, 'but I know enough.', 540, 1511, 4, 0), (P11 + 3, TALK, 'You just learn as you go.', 540, 1511, 5, 0)]
def lines(c):
    """a caption -> [(words, cap height, middle, foot)], never nearer than 96 pixels to the edge"""
    _, _, t, x, y, _, _ = c; L = t.split('|'); cap = 47.; w = max(Y.width(l, 'caption', cap, 1.2) for l in L); cap = min(cap, cap * 760 / w); h = w * cap / 47. / 2; x = min(W - 96 - h, max(96 + h, x)); return [(l, cap, x, y + 60 * i) for i, l in enumerate(L)]
def ink(O, m, q): m = Y.full(m)[..., None] * q; return O * (1 - m) + m * INK
def captions(O, n):
    for c in CAPS:
        q = on(n, c[0], c[1], c[5], c[6])
        if q:
            pale = world(n)['mode'] != 'night' and 116 < n and shot(n)[2]['name'] != 'slick'
            for l, cap, x, y in lines(c): m = Y.mask(l, 'caption', cap, x, y, 1.2); O = ink(O, m, q) if pale else Y.caption(O, m, q)
    for a, b, t, i, o in ((P4 + 39, P4 + 66, ('What does he', 'actually do?'), 5, 6), (P4 + 79, P5, ('He makes', 'the calls.'), 5, 0)):      # on the pale wall beside him
        q = on(n, a, b, i, o)
        for j, l in enumerate(t if q else ()): O = ink(O, Y.mask(l, 'caption', 33., 694, 610 + 64 * j, 1., 'l'), q)
    q = on(n, ASK[0] + 6, ASK[1], 8, 7)
    if q: O = Y.caption(O, Y.mask('Comment', 'caption', 54., 540, 1166, 1.4), q); O = Y.caption(O, Y.mask('to implement', 'caption', 45., 540, 1454, 1.4), q); O = Y.caption(O, Y.mask('my acquisitions system', 'caption', 45., 540, 1513, 1.4), q)
    return O
def hands():
    """is a hand in the words? every caption, every frame, by the skin in the picture itself (the hand tracker loses fast hands)"""
    bad = {}
    for c in CAPS:
        for n in range(c[0], c[1]):
            q = camera(n); k = q['s'] * 4; im, a = small(SRC[n]); sk = S.skin(im) * a; b = [(mx - Y.width(l, 'caption', cap, 1.2) / 2 - 14, foot - cap - 14, mx + Y.width(l, 'caption', cap, 1.2) / 2 + 14, min(foot + 18, q['te'])) for l, cap, mx, foot in lines(c)]
            for x0, y0, x1, y1 in b:
                if y1 <= y0: continue
                u = lambda x: int(np.clip((q['fx'] + (x - q['px']) / q['s']) / 4, 0, 959)); v = lambda y: int(np.clip((2160 + (y - q['foot']) / q['s']) / 4, 0, 539))
                if (sk[v(y0):v(y1) + 1, u(x0):u(x1) + 1] > .5).sum() > 3: bad.setdefault(c[2], []).append(n); break
    return bad
LOW = 1530                                                  # below it stands the text of the post
def lowest():
    """for every caption: its lowest and highest row of ink, how far it is from the edges, how near it comes to the telephone and to the edge of the table"""
    r = []; M = [(c[0] + 1, c[1] - 1, c[2], [Y.mask(l, 'caption', cap, x, y, 1.2) for l, cap, x, y in lines(c)]) for c in CAPS] + [(P4 + 45, P4 + 60, 'What does he actually do?', [Y.mask(l, 'caption', 33., 694, 610 + 64 * j, 1., 'l') for j, l in enumerate(('What does he', 'actually do?'))]), (P4 + 84, P5 - 1, 'He makes the calls.', [Y.mask(l, 'caption', 33., 694, 610 + 64 * j, 1., 'l') for j, l in enumerate(('He makes', 'the calls.'))]), (ASK[0] + 16, ASK[1] - 9, 'the request', [Y.mask('Comment', 'caption', 54., 540, 1166, 1.4), Y.mask('OWNER', 'claim', 118., 540, 1374, 5.), Y.mask('to implement', 'caption', 45., 540, 1454, 1.4), Y.mask('my acquisitions system', 'caption', 45., 540, 1513, 1.4)])]
    for a, b, t, m in M:
        f = np.max([Y.full(q) for q in m], 0) > .08; ys, xs = np.nonzero(f); d = cv2.distanceTransform(np.uint8(~f), cv2.DIST_L2, 5); near = 9999
        for n in (a, (a + b) // 2, b):
            o = shot(n)[2]; D = prop(o.get('view', 'phone'))
            if o.get('alone') or D is None: continue
            ph = warp(D['a'], place(o.get('view', 'phone'), camera(n), o)) > .3; near = min(near, float(d[ph].min()) if ph.any() else 9999)
        r.append((t, int(ys.max()) // Q, int(ys.min()) // Q, int(xs.min()) // Q, W - 1 - int(xs.max()) // Q, round(near) if near < 9999 else None, round(max(camera(a)['te'], camera(b)['te']))))
    return r
# ---------------------------------------------------------------- frames
def focus(n):
    """the near shot: first he is sharp, then the telephone -> (blur of him, blur of the telephone)"""
    u = ez(n, P4 + 62, P4 + 78); return 15. * u, 17. * (1 - u)
def frame(n, w_=True, parts=None):
    n = int(n); a, b, o = shot(n); c = camera(n); w = world(n); w['_c'] = c; st = w['st']; te = c['te']; tb = int(round(te * Q)); near = o['name'] == 'near'; Wd = None; L = None; mode = w['mode']; keep = None; yy = ((np.arange(OH, dtype=np.float32) + .5) / Q)[:, None]
    (Fg, al, of), cs = him(n); Fg = Fg if mode == 'day' else cloth(Fg); X0, Y0 = (c['px'] - (c['fx'] * cs - of[0]) * c['s'] / cs) * Q, (c['foot'] - (2160 * cs - of[1]) * c['s'] / cs) * Q; Al = np.clip(S.put(al, c['s'] / cs * Q, X0, Y0), 0, 1); Al[tb:] = 0
    if mode != 'set':                                       # the room as it was filmed, the table, what stands there
        Wr = cafe(n, c)
        if mode == 'night': NV = night_room(Wr, c, st)
        else:
            fo = focus(n) if near else (0., 0.)
            if near: Wr = A.disc(Wr, fo[0] * Q) if fo[0] > .6 else Wr
            pl = plastic(c); ch = None
            if pl is not None and not near: M = place('chair', c, {}); ch = A.disc(warp(pl['a'], M), 2.5 * Q) * (1 - Al); X = A.disc(warp(lit(pl, shine(w, 1, 'chair')), M), 2.5 * Q); Wr = Wr * (1 - ch[..., None]) + X * (1 - Al)[..., None]
            T, _ = laminate(Wr, Al, c, w, True); Wr[tb:] = T * (lerp(.45, 1., sm(n, GO['desk'][0], DAY[1])) if mode == 'mix' else 1.); _, Wd, ph = phone(None, Wr, c, o, w, fo[1]); keep = np.maximum(Al, ph); keep = keep if ch is None else np.maximum(keep, ch)
    if mode == 'day': O = S.enc(Wd)
    else:
        P, cov = scenery(n, c, w); P[tb:] = P[tb:]
        if mode == 'night': P = P + NV * (1 - cov)[..., None]
        P = Y.stage(P, (Fg, al, (c['fx'] * cs - of[0], 2160 * cs - of[1])), c, 1920., c['px'], c['foot'], c['s'], cs, st, c['face'], w['him'], contact=.20, wrap=.10); D, _ = Y.desk(P, P * Al[..., None], Al, te, c, st); d = w['desk']
        if mode == 'night': T, _ = laminate(P, Al, c, w, False); P[tb:] = T * (1 - d[0]) + D * d[0]
        else: D, dc = pulled(D, tb, c, d[1] if d[0] else 9., d[2]); P[tb:] = D; cov = np.maximum(cov * (1 - Al), 0); cov[tb:] = dc
        P, _, ph2 = phone(P, None, c, o, w)
        P0 = P; P = Y.block(P.copy(), 'OWNER', 'claim', 118., 540, 1374, w['ask'] * .95, track=5., reflect=.05) if w.get('ask', 0) > .01 else P
        T0 = Y.tone(P0); O = T0 if os.environ.get('NOGRADE') else GR.grade(T0.astype(np.float32), n + 1000, scene_='office')
        if P is not P0: O = O + (Y.tone(P) - T0)            # the letters come after the grade: film would give them a halo
        if mode == 'mix':
            q = w['day']; e = .017 ** (1 - q); L = S.lin(np.clip(O, 0, 1)); B_ = L + Wd ** (1 + .5 * (1 - q)) * bgr(1 - .25 * (1 - q), 1., 1 + .25 * (1 - q)) * (e * (1 - np.clip(cov, 0, 1)))[..., None]; Hm = np.exp((1 - q) * np.log(L + .0015) + q * np.log(Wd + .0015)) - .0015 * (1 - q) - .0015 * q
            if w.get('_chair') is not None: keep = np.maximum(np.maximum(Al, ph), w['_chair'] * (1 - Al) * (yy[:, 0] < te)[:, None])
            O = S.enc(np.clip(B_ * (1 - keep[..., None]) + np.maximum(Hm, 0) * keep[..., None], 0, 1))
    if w_: O = captions(O.astype(np.float32), n)
    return S.finish(O, n, 0. if mode == 'set' else .6 if mode == 'day' else .3 + .3 * w['day'])
# ---------------------------------------------------------------- his voice, and the room while he says nothing
TONE = [(41.45, 42.46), (39.28, 39.74), (6.30, 6.54), (2.95, 3.49), (27.15, 27.70), (20.00, 20.42), (28.42, 28.70), (22.08, 22.40), (27.78, 28.15), (20.58, 20.96), (8.44, 8.76), (37.12, 37.42)]      # seconds of the take in which nobody speaks or breathes
IN, OUT = {3: (.020, .014), 6: (.0, .050)}, {2: (.024, .014), 6: (.020, .034)}      # (later or longer, fade) coming in, going out: a false start "wh-" before "and then you look at" stays away ; a click of the lips before "You just do it" ; "better" runs into the next word, it ends in the small gap 20 ms after the picture
def voice(path):
    w = wave.open(LF + '/final.wav'); sr, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); w.close(); y = np.zeros((round(NF / F * sr), ch), np.float32); r = round(.010 * sr); X = round(.10 * sr); up = lambda k: np.sin(np.linspace(0, np.pi / 2, k))[:, None]
    for i, ((a, b), s) in enumerate(zip(FR, AT)):
        i0, i1, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); z, g = OUT.get(i, (0., .010)); g, f = round(g * sr), round(IN.get(i, (0., .010))[1] * sr); d0 = round(IN.get(i, (0., .010))[0] * sr); p = x[i0 - r // 2:i1 + r // 2 + round(z * sr)].copy(); lo = k - r // 2; p[:d0] = 0; p[d0:d0 + f] *= up(f); p[-g:] *= up(g)[::-1];      # "better" runs into the next word: it ends in the small gap 20 ms after the picture
        c = max(0, -lo); y[max(0, lo):lo + len(p)] += p[c:]
    at = round(TALK / F * sr) - r // 2; n = len(y); L = [x[round(p * sr):round(q * sr)].copy() for p, q in TONE]
    for j, c in enumerate(L):
        c[:r if j == 0 else X] *= up(r if j == 0 else X); c[-X:] *= up(X)[::-1] if j < len(L) - 1 else 1.; c = c[:n - at]; y[at:at + len(c)] += c; at += len(c) - X
        if at >= n - X: break
    assert at >= n - X, 'the room tone is too short'
    w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); w.close()
# ---------------------------------------------------------------- the map of interrupts
MAP = [(0, 'library, slow push, "every day"'), (25, 'words: before I even had business'), (GO['town'][0], 'the town falls (taking away)'), (GO['books'][0], 'shelf after shelf goes'), (GO['wood'][0], 'gallery and woodwork fly up'), (GO['lamp'][0], 'the lamp leaves'), (GO['seat'][0], 'the leather chair sinks'), (GO['desk'][0], 'the walnut is pulled away: the cafe (BIG, hold)'), (138, 'words: I suited up.'), (168, 'words: I made the calls.'), (P2, 'closer: pop the suit on (size)'), (P2 + 34, 'words: a deal maker'), (P3, 'wide, plastic chair beside him (truth)'), (P3 + 26, 'big: he looks slick, T-shirt, plain cafe (joke by contrast)'), (P3 + 53, 'words: he looks sexy'), (P4, 'half size: and then you look at'), (P4 + 37, 'the telephone near, him sharp behind it (depth)'), (P4 + 62, 'focus moves to the telephone (gaze, wait)'), (P4 + 79, 'words: he makes the calls'), (P5, 'night, his hand is a telephone, the lamp comes on alone (light)'), (P6, 'closer'), (P6 + 12, 'one far window (depth)'), (P7, 'the leather chair (object)'), (P7 + 16, 'shelves from below, one after another'), (P8, 'wide: gallery, walnut'), (P8 + 12, 'the town, full (scale)'), (P9, 'his face, big (size)'), (P9 + 32, 'words: f*ck it'), (P10, 'half size'), (P10 + 22, 'words: but I know enough'), (P11, 'closer: you just learn as you go'), (TALK, 'wide and still, he looks at us, the plastic chair is there (answer)'), (ASK[0] + 6, 'OWNER on the desk, the request'), (NF, 'loop')]
_q = {}
def quarter(n):
    """every second frame is enough for a draft, except in the reveal and at the cuts"""
    m = n if os.environ.get('FULL') or 36 <= n < 130 or NIGHT <= n < NIGHT + 14 or n in [x[0] for x in SHOT] else n - n % 2
    if m not in _q: _q.clear(); _q[m] = quarter_(m)
    return _q[m]
def quarter_(n): i = cv2.resize(frame(n), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(n), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); return i
def pieces(w, k, d, step, size, draw, crf):
    os.makedirs(d, exist_ok=True)
    for a in list(range(0, NF, step))[w::k]:
        p = f'{d}/{a:05d}.mp4'
        if os.path.exists(p): continue
        e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', str(crf), '-profile:v', 'high', '-preset', 'slow', '-threads', '1', '-g', str(step), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
        for i in range(a, min(NF, a + step)): e.stdin.write(draw(i).tobytes())
        e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
def glue(d, step, out, sound):
    gone = [a for a in range(0, NF, step) if not os.path.exists(f'{d}/{a:05d}.mp4')]; gone and sys.exit(f'STOP: pieces are missing: {gone}'); l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, NF, step)))
    if not sound: sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-c', 'copy', '-movflags', '+faststart', out], check=True); return
    v = d + '/v.wav'; voice(v); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i']); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', v, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{NF / F:.5f}', out], check=True)
def wanted(): return sorted({SRC[n] for n in range(NF) if world(n)['mode'] != 'day'})
def check(): c = [f for f in wanted() if not os.path.exists(f'{LF}/cut/{f:05d}.png')]; c and print(f'MISSING {len(c)} cut-outs of him'); g = [v for v in PO.VIEWS if not os.path.exists(f'{LF}/tmp/props/{v}.npz')]; g and print('MISSING props:', g); return not c and not g
if __name__ == '__main__':
    m = sys.argv[1]; k = float(os.environ.get('K', 1))
    if m == 'still':
        I = []
        for x in sys.argv[3:]: i = frame(int(x)); I.append(cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i)
        cv2.imwrite(sys.argv[2], np.hstack(I), [cv2.IMWRITE_JPEG_QUALITY, 94])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = [quarter_(int(x)) for x in np.linspace(a, b, c).round()]; O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
    elif m == 'frames':
        r = []
        for f in wanted(): r[-1].__setitem__(1, f) if r and f == r[-1][1] + 1 else r.append([f, f])
        print(' '.join(f'{a}-{b}' for a, b in r), len(wanted()))
    elif m == 'cut':
        import onnxruntime as ort; IS = ort.InferenceSession; ort.InferenceSession = lambda p, o=None, **k: (setattr(o, 'enable_cpu_mem_arena', False), setattr(o, 'enable_mem_pattern', False), IS(p, o, **k))[-1] if o is not None else IS(p, **k)      # the arena keeps a gigabyte for nothing
        os.environ.setdefault('RVMQ', 'r50'); kk = C.shape; C.shape = lambda im, a, face, hands=None: (lambda s, y: np.maximum(s, a * np.clip((np.arange(len(a), dtype=np.float32)[:, None] - y) / 60, 0, 1)))(kk(im, a, face, hands), face[:, 1].max() + 60)      # under the chin the video net has the last word (r_money.py)
        kc = C.cut
        def cut(im4, a4, f, face=None, hands=None, dbg=None):
            """between the fingers of a raised hand the net keeps pieces of the red refrigerator, they have the colour of skin: what looks exactly like the empty room there is the empty room"""
            g = {}; F_, al, o = kc(im4, a4, f, face, hands, g); d = cv2.GaussianBlur(np.abs(g['I'] - g['B']).mean(2), (0, 0), 1.5); h, w = al.shape; x = np.arange(w, dtype=np.float32)[None] + o[0]; y = np.arange(h, dtype=np.float32)[:, None] + o[1]; l, r, b = face[:, 0].min() * C.S, face[:, 0].max() * C.S, face[:, 1].max() * C.S; z = np.maximum(np.clip((l - 210 - x) / 60, 0, 1), np.clip((x - r - 330) / 60, 0, 1)) * np.clip((y - b + 260) / 60, 0, 1) * g['T'] * np.float32(g['I'].max(2) > 70); q = z * (1 - np.clip((d - 13) / 13, 0, 1)); m = np.uint8(q > .4); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, C.E(6)); k_, lb, st, _ = cv2.connectedComponentsWithStats(m); out_ = cv2.dilate(np.uint8(al < .3), C.E(4)); keep_ = [i for i in range(1, k_) if st[i, 4] > 500 and out_[lb == i].any()]; m = cv2.dilate(np.uint8(np.isin(lb, keep_)), C.E(7)); a2 = al * (1 - q * cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5))      # only whole pieces that touch the outside: skin that happens to have the colour of the room stays
            a2 = np.maximum(a2, np.minimum(cv2.morphologyEx(a2, cv2.MORPH_CLOSE, C.E(5)), al) * np.float32(z > .5)); return F_, a2, o
        C.cut = cut; W_, n_ = map(int, sys.argv[2].split('/')); C.run([f for r in sys.argv[3:] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)], W_, n_)
    elif m == 'map':
        for (a, t), (b, _) in zip(MAP, MAP[1:]): print(f'{a / F:5.1f} s  {a:4d}  {(b - a) / F:4.1f} s  {t}' + ('   <-- LONG' if (b - a) / F > 2.5 else ''))
        print(NF, 'frames', round(NF / F, 1), 's')
    elif m == 'hands': print({k: (min(v), max(v), len(v)) for k, v in hands().items()} or 'no hand in any caption')
    elif m == 'low':
        for r in lowest(): print(f'{r[0]:28s} lowest y {r[1]}  highest {r[2]}  edges {r[3]} {r[4]}  telephone {r[5]}  table from {r[6]}' + ('   <-- TOO LOW' if r[1] > LOW else ''))
    elif m == 'check': sys.exit(0 if check() else 1)
    elif m == 'voice': voice(sys.argv[2])
    elif m == 'part': check() or LOOSE or sys.exit('STOP: something is missing'); pieces(*map(int, sys.argv[2].split('/')), os.environ.get('DIR') or LF + '/part', 48, (OW, OH), frame, 14)
    elif m == 'join': glue(os.environ.get('DIR') or LF + '/part', 48, sys.argv[2], True)
    elif m == 'draft': os.environ['SMALL'] = '1'; pieces(*map(int, sys.argv[2].split('/')), LF + '/tmp/draft', 27, (270, 480), quarter, 18)
    elif m == 'draftjoin': glue(LF + '/tmp/draft', 27, sys.argv[2], True)
