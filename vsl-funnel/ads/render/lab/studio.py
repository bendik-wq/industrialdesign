"""The stage: his cut-out in the night room (studio_room.py), behind a black table, with the light of the letters really on his shirt and on the table. How-to: studio.md
OUT=2 in the environment: 2160 x 3840. All places and sizes stay in the pixels of the 1080 x 1920 layout; only arrays are bigger (W, H = output, Q = scale). Light maps are 135 x 240 always.
Everything float32, BGR. Room and him are mixed in linear light, layers are laid down display-referred (0..1), one tone curve for all."""
import os
import cv2, numpy as np
LF = os.environ['LF']; Q = int(os.environ.get('OUT', 1)); W, H = 1080 * Q, 1920 * Q; ROOM = os.environ.get('ROOM', LF + '/tmp/room'); cv2.setNumThreads(1)
def lin(x): x = np.maximum(x, 0); return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32)
_L8 = lin(np.arange(256, dtype=np.float32) / 255); _E = None
def enc(x):
    """linear 0..1 -> display 0..1 (table, 16 bit in square root steps)"""
    global _E
    if _E is None: v = (np.arange(4096, dtype=np.float32) / 4095) ** 2; _E = np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
    p = np.sqrt(np.clip(x, 0, 1)) * 4095; i = p.astype(np.int32); i = np.minimum(i, 4094); r = p - i; return _E[i] * (1 - r) + _E[i + 1] * r
def G(a, s, sy=None): return cv2.GaussianBlur(a, (0, 0), s, sigmaY=sy or s)
def bgr(r, g, b): return np.float32((b, g, r))
LUM = np.float32((.0722, .7152, .2126))
def place_(s, x, y):
    """picture pixel -> output pixel: s layout pixels per picture pixel, its corner at x, y (layout)"""
    return np.float32([[s * Q, 0, x * Q + (s * Q - 1) / 2], [0, s * Q, y * Q + (s * Q - 1) / 2]])
# ---------------------------------------------------------------- room
PASS = ('city', 'sky', 'warm', 'lamp', 'glow', 'soft', 'wall'); _R = {}
def load(k):
    """linear picture of one light, 810 x 1440 (1.25 x the frame at .6)"""
    if k not in _R:
        p = f'{ROOM}/{k}.npy'
        if not os.path.exists(p): import OpenEXR; c = OpenEXR.File(f'{ROOM}/{k}.exr').channels(); a = (c.get('RGB') or c.get('RGBA')).pixels[..., 2::-1].astype(np.float32); np.save(p, cv2.resize(a, (810, 1440), interpolation=cv2.INTER_AREA if a.shape[1] > 810 else cv2.INTER_CUBIC).astype(np.float16))
        r = np.load(p).astype(np.float32)
        if k == 'city': l = np.maximum(r @ LUM, 1e-5)[..., None]; r = np.maximum(l + (r - l) * 1.2, 0); w = np.clip((r[..., 2:] / (r[..., :1] + 1e-4) - 1.2) / 1.2, 0, 1); r = r * (1 - w + w * np.float32((.95, .80, 1.06))) * np.clip((l / .20) ** .62, .14, 2.2)       # a night exposure: walls sink, lit windows stay
        if k == 'lamp': r = r * bgr(1.12, .80, .55)
        _R[k] = r
    return _R[k]
# how much of each light; glow and wall take a colour (linear). ex = exposure of the room
MOOD = dict(
    blue=dict(city=1.05, sky=.55, warm=.45, lamp=0., glow=.12, glowc=(.45, .62, 1.), soft=.75, wall=0., ex=.80),
    red=dict(city=.85, sky=.34, warm=.30, glow=.55, glowc=(1., .035, .05), soft=.05, wall=0., ex=.80),
    green=dict(city=.80, sky=.55, warm=.40, glow=.50, glowc=(.08, .95, .30), soft=.08, wall=0., ex=.80),
    violet=dict(city=.72, sky=.50, warm=.35, glow=.55, glowc=(.40, .12, 1.), soft=.06, wall=0., ex=.80),
    calm=dict(city=.62, sky=.42, warm=1.1, lamp=1.5, glow=.05, glowc=(1., .6, .3), soft=.20, wall=0., ex=.92),
    dim=dict(city=.13, sky=.10, warm=.08, glow=.03, glowc=(.4, .55, 1.), soft=.03, wall=0., ex=.80),
    wallred=dict(city=0, sky=0, warm=0, glow=0, glowc=(1, 1, 1), soft=0, wall=.95, wallc=(1., .012, .02), ex=.80),
    wallblue=dict(city=0, sky=0, warm=0, glow=0, glowc=(1, 1, 1), soft=0, wall=.80, wallc=(.02, .16, 1.), ex=.80),
    wallgreen=dict(city=0, sky=0, warm=0, glow=0, glowc=(1, 1, 1), soft=0, wall=.70, wallc=(.01, .75, .30), ex=.80),
    wallviolet=dict(city=0, sky=0, warm=0, glow=0, glowc=(1, 1, 1), soft=0, wall=.85, wallc=(.20, .03, 1.), ex=.80))
def mix(a, b, p):
    """mood between two moods (names or dicts)"""
    a, b = (MOOD[x] if isinstance(x, str) else x for x in (a, b)); o = {}
    for k in {*a, *b}:
        u, v = a.get(k, b.get(k)), b.get(k, a.get(k)); o[k] = tuple(x * (1 - p) + y * p for x, y in zip(u, v)) if isinstance(u, (tuple, list)) else u * (1 - p) + v * p
    return o
def room(m, z=1., x=540., y=700., dx=0., dy=0.):
    """linear room, W x H. z = scale round the point (x, y) of the frame, dx dy = slide in pixels"""
    r = np.zeros((1440, 810, 3), np.float32)
    for k in PASS:
        g = m.get(k, 0)
        if g > .001: c = {'glow': m.get('glowc'), 'wall': m.get('wallc', (1, 1, 1))}.get(k); r += load(k) * (g if c is None else bgr(*c) * g)
    s = z / .6; ox, oy = -135., -240.; M = place_(s, x - (x - ox) * z + dx, y - (y - oy) * z + dy); return np.maximum(cv2.warpAffine(r * m.get('ex', 1.), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0)
# ---------------------------------------------------------------- him
GRADE = dict(ex=.88, wb=(1.12, .935, .885), con=1.24, piv=.22, sat=1.22, cloth=2.3)
def grade(F, g=GRADE):
    """him as a whole: exposure, white balance, contrast round middle grey, nothing local. display 0..255 uint8 -> linear"""
    x = _L8[F] * (bgr(*g['wb']) * g['ex']); l = (x @ LUM)[..., None]; x = l + (x - l) * g['sat']; x = np.maximum(x, 1e-5); l = np.maximum(l, 1e-4); k = (l / g['piv']) ** (g['con'] - 1); return x * k
def skin(F):
    """1 = skin, 0 = cloth or hair, soft"""
    f = F.astype(np.float32); r, b = f[..., 2], f[..., 0]; s = np.clip((r - b - 14) / 22, 0, 1) * np.clip((r - 50) / 45, 0, 1); return s
def put(P, s, x, y, w=W, h=H, flags=cv2.INTER_LINEAR):
    """warp a cut-out piece: s = frame pixels per piece pixel, (x, y) = where its corner lands; reduced with an area filter first when it shrinks a lot"""
    if s < .72: k = .5 if s < .52 else None; q = s if k is None else .5; n = (max(1, round(P.shape[1] * q)), max(1, round(P.shape[0] * q))); sx, sy = n[0] / P.shape[1], n[1] / P.shape[0]; P = cv2.resize(P, n, interpolation=cv2.INTER_AREA); M = np.float32([[s / sx, 0, x], [0, s / sy, y]])
    else: M = np.float32([[s, 0, x], [0, s, y]])
    M[0, 2] += (M[0, 0] - 1) / 2; M[1, 2] += (M[1, 1] - 1) / 2; return cv2.warpAffine(P, M, (w, h), flags=flags, borderMode=cv2.BORDER_CONSTANT)
def crisp(X, A, k, amount=.42):
    """a little of what the lens and the enlargement took: unsharp mask on brightness, radius of one source pixel, limited to a few per cent so that no halo can grow, not at his outline"""
    l = np.sqrt(np.maximum(X @ LUM, 0)); sg = max(.8, .72 * k); d = np.clip(l - G(l, sg), -.022, .022) * amount * np.clip((G(A, 2.) - .9) / .1, 0, 1); return X * (np.maximum(l + d, 0) / np.maximum(l, 1e-3))[..., None] ** 2
# ---------------------------------------------------------------- frame
def up(a): return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
def over(o, l):
    """glow by screen, then the piece"""
    g = l.get('glow')
    if g is not None: g = np.maximum(up(g) if g.shape[0] != H else g, 0); o += g * (1 - np.minimum(o, 1))
    r = l.get('rgba')
    if r is not None: b = l.get('box') or (0, 0, W, H); x0, y0, x1, y1 = (int(v) for v in b); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1); s = (slice(y0, y1), slice(x0, x1)); q = r[s]; o[s] = o[s] * (1 - q[..., 3:]) + q[..., :3]
    return o
def frame(him, layers=(), mood='blue', s=.62, x=540., y=1404., table=1398., rz=1., rx=0., ry=0., n=0, face=(540, 640), key=1., dimhim=1., grain=1., roompic=None, rim=0., soft=0., tint=None, gloss=1., cs=.75, lip=None):
    """him = (F uint8, alpha, (fx, fy)): cut-out at .75 of 4K, (fx, fy) = pixel of the piece that lands on (x, y). s = frame pixels per 4K pixel. table = height of the far table edge. rz rx ry = the room's own scale and slide. face = where his face is (light falls off from there). layers from the type kit"""
    m = MOOD[mood] if isinstance(mood, str) else mood; layers = [l for l in layers if l]; Z = lambda z: [l for l in layers if l.get('z', 'front') == z]; tb = int(round(table * Q)); yy = ((np.arange(H, dtype=np.float32) + .5) / Q - .5)[:, None]; xx = ((np.arange(W, dtype=np.float32) + .5) / Q - .5)[None]
    R = room(m, rz, face[0], face[1], rx, ry) if roompic is None else roompic.copy(); back = Z('back')
    if back: d = enc(R); [over(d, l) for l in back]; R = lin(np.clip(d, 0, 1))
    A = np.zeros((H, W), np.float32); X = np.zeros((H, W, 3), np.float32); SK = A
    if him is not None:
        F, a, (fx, fy) = him; k = s / cs; g = grade(F) * a[..., None]; kq = k * Q; X0_, Y0_ = (x - fx * k) * Q, (y - fy * k) * Q; fl = cv2.INTER_LINEAR if Q == 1 else cv2.INTER_CUBIC
        ry_ = (np.arange(len(F), dtype=np.float32)[:, None] * k + y - fy * k - face[1]) / (s / .62); lm = cv2.resize(cv2.resize(F, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32).max(2), F.shape[1::-1]); c = (np.clip(1 - 1.6 * skin(F), 0, 1) * np.clip((86 - lm) / 34, 0, 1) * np.clip((ry_ - 60) / 190, 0, 1))[..., None]; g = g + ((g @ LUM)[..., None] * bgr(1.02, .98, 1.06) - g) * (.55 * c); g *= 1 + (GRADE['cloth'] - 1) * c      # his black shirt a little more open, as under a soft box
        X = put(g, kq, X0_, Y0_, flags=fl); A = put(a, kq, X0_, Y0_, flags=fl); SK = put(skin(F) * a, kq, X0_, Y0_)
        if Q > 1: X = np.maximum(X, 0); A = np.clip(A, 0, 1); X = crisp(X, A, kq)
        # light on him: soft from the front, a little less at the sides and lower down
        d = np.hypot((xx - face[0]) / 620, (yy - face[1]) / 900); f = 1 - .52 * np.clip((d - .30) / .85, 0, 1) ** 1.2; X *= (f * key * dimhim)[..., None]
        # the letters' light on his shirt: folds stay (his own shading), raised and tinted; skin nearly nothing
        fr = Z('front'); Lm = np.zeros((240, 135, 3), np.float32)
        for l in fr:
            if l.get('light') is not None: Lm += l['light']
        if Lm.max() > .002:
            Lm = Lm * .8 + G(Lm, 16, 20) * .75
            o = X @ LUM; q = cv2.resize(o, (270, 480), interpolation=cv2.INTER_AREA); aq = cv2.resize(A, (270, 480), interpolation=cv2.INTER_AREA); mean = up(G(q, 14) / (G(aq, 14) + .02)); fold = np.clip((o + .0012) / (mean + .0012), .35, 2.6) ** .75; cl = np.clip(A - SK, 0, 1); X += up(Lm) * (.030 * fold * cl + .012 * SK)[..., None]
        if tint is not None: X *= bgr(*tint)                          # the light of the whole scene on him (dark, warm), never on his face alone
        if rim > 0:                                                   # what shines behind him draws his edge: shoulders and hair, hardly skin
            Lb = np.zeros((240, 135, 3), np.float32)
            for l in back:
                if l.get('light') is not None: Lb += l['light']
            if Lb.max() > .001:
                a2 = cv2.resize(A, (W // 2, H // 2), interpolation=cv2.INTER_AREA); a2 = np.maximum(a2, cv2.morphologyEx(a2, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (30 * Q + 1,) * 2)) * (np.arange(H // 2)[:, None] * 2 / Q > face[1] + 330));      # no light edge in the small gaps under his arms
                b1 = np.clip((1 - G(a2, 5 * Q)) * 1.9, 0, 1) * a2; b2 = np.clip((1 - G(a2, 1.8 * Q)) * 1.9, 0, 1) * a2; wd = .0 if rim < 2 else .05 * np.clip((1 - G(a2, 9 * Q)) * 1.8, 0, 1) * a2; e = cv2.resize((.35 * b1 ** 1.6 + .75 * b2 + wd)[..., None], (W, H), interpolation=cv2.INTER_LINEAR); o = X @ LUM; e *= np.clip((table - 14 - yy) / 40, 0, 1)[..., None] if e.ndim == 3 else np.clip((table - 14 - yy) / 40, 0, 1); tx = np.clip(o / (up(G(cv2.resize(o, (270, 480), interpolation=cv2.INTER_AREA), 5)) + .002), .4, 2.2); X += up(G(Lb, 5, 6) + .5 * G(Lb, 22, 24)) * (rim * .55 * e * tx * (1 - .82 * SK / np.maximum(A, .05)))[..., None]
        if soft > .5: from studio_deep import disc; q = disc(np.dstack([X, A]), soft * Q); X, A = q[..., :3], q[..., 3]
        # contact: the room is a little darker right round him, and its light wraps on his edge
        q = cv2.resize(A, (135, 240), interpolation=cv2.INTER_AREA); sh = up(G(cv2.warpAffine(q, np.float32([[1, 0, 0], [0, 1, 2]]), q.shape[::-1], borderMode=cv2.BORDER_REPLICATE), 6)); R *= (1 - .42 * np.clip(sh, 0, 1))[..., None]
        wr = np.clip(G(1 - A, 2.2 * Q) * 1.1, 0, 1) * A; Rb = cv2.resize(G(cv2.resize(R, (270, 480), interpolation=cv2.INTER_AREA), 5), (W, H), interpolation=cv2.INTER_LINEAR); X += Rb * (.38 * wr)[..., None]
    P = R * (1 - A[..., None]) + X
    # table: near black, glossy; what stands behind it comes back upside down, softer the farther it stands from the edge
    h = H - tb
    if h > 0:
        src = P[max(0, tb - h):tb][::-1]; src = np.vstack([src, np.repeat(src[-1:], h - len(src), 0)]) if len(src) < h else src
        gl = np.zeros((H, W, 3), np.float32)
        for l in layers:
            if l.get('light') is not None: gl += up(l['light'])
        gs = gl[max(0, tb - h):tb][::-1]; gs = np.vstack([gs, np.repeat(gs[-1:], h - len(gs), 0)]) if len(gs) < h else gs
        q = cv2.resize(src + gs * .09, (270, max(2, h // (4 * Q))), interpolation=cv2.INTER_AREA); b = [G(q, 3, 4), G(q, 7, 14), G(q, 14, 34)]; b = [cv2.resize(v, (W, h), interpolation=cv2.INTER_CUBIC) for v in b]; t = (np.arange(h, dtype=np.float32) / Q / 520)[:, None, None]; c1 = np.clip(t / .16, 0, 1); c2 = np.clip((t - .16) / .4, 0, 1); rf = (b[0] * (1 - c1) + b[1] * c1) * (1 - c2) + b[2] * c2
        fr = (.115 * np.exp(-t * 2.6) + .012) * gloss; base = bgr(.0030, .0024, .0034) * (1.0 - .45 * np.clip(t, 0, 1)); amb = cv2.resize(G(cv2.resize(R[max(0, tb - 500 * Q):tb], (54, 25), interpolation=cv2.INTER_AREA), 6), (W, h)); tab = base + rf * fr + amb.mean(0, keepdims=True) * .05 * np.exp(-t * 1.2)
        ed = np.exp(-((np.arange(h, dtype=np.float32) / Q - 1.2) / 1.5) ** 2)[:, None, None]; ed = ed if lip is None else np.exp(-((np.arange(h, dtype=np.float32) / Q - 1.6) / 2.6) ** 2)[:, None, None] * lip * (.12 + .88 * (1 - cv2.resize(G(cv2.resize(A[max(0, tb - 60 * Q):tb], (270, 8), interpolation=cv2.INTER_AREA).mean(0, keepdims=True), 9, .01), (W, 1)))[..., None])      # lip: the edge of the table gives back only what is really behind it there, softer
        tab += ed * (amb.mean((0), keepdims=True) * .50 + .0022)
        P[tb:] = tab if h == H - tb else P[tb:]; P[tb - 1:tb] = P[tb - 1:tb] * .5 + tab[:1] * .5
    v = 1 - .30 * np.clip(np.hypot((xx - 540) / 700, (yy - 900) / 1250) - .55, 0, 1) ** 1.5; P *= v[..., None]
    P = P / (1 + np.maximum(P - .75, 0)) ; O = enc(P)
    for l in Z('front'): over(O, l)
    return finish(O, n, grain)
_N = {}
def finish(O, n=0, g=1.):
    """one grain on everything (more in the middle tones, none in pure white), dither -> uint8"""
    if 'z' not in _N: r = np.random.default_rng(5); z = r.standard_normal((H + 256, W + 256)).astype(np.float32); z = G(z, .75 if Q == 1 else 1.05); _N['z'] = z / z.std(); _N['u'] = r.random((H + 256, W + 256, 3)).astype(np.float32)
    a, b = (n * 97) % 256, (n * 151) % 256; O = np.clip(O, 0, 1); l = O @ np.float32((.11, .59, .30)); k = (.0022 + .0042 * l * (1 - l) * 2.2) * g * (1 if Q == 1 else 1.35); O = O + (_N['z'][a:a + H, b:b + W] * k)[..., None]; return np.clip(O * 255 + _N['u'][b:b + H, a:a + W], 0, 255).astype(np.uint8)
