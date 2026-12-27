"""Version 4 of the reel "impossible" (pro4.txt; forty windows of a tower; WINDOWS=0: the tunnel of light instead): one contract carries the film, the end runs into the beginning (idea and shot plan: treat/pro2.txt; cut: pro2_cut.py). He stands in the room in depth (../lab/studio_deep.py), the contract, the counter, the shop and the line of money come as finished pictures from $LF/hero/NAME/FFFFF.png; what is not there yet is a grey board with its name.
    python3 r_pro2_impossible.py still OUT.jpg N [N ...]      frames (K=.5 smaller)
    python3 r_pro2_impossible.py strip OUT.jpg N0 N1 COUNT COLS
    python3 r_pro2_impossible.py check ; part W/N (W from 0) ; join OUT.mp4 ; small MASTER.mp4 OUT.mp4 ; OUT=2 for 4K"""
import json, functools, glob, os, sys, subprocess as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab']
import cv2, numpy as np, pro2_cut as P, studio as S, studio_deep as Z, neon as N, studio_cut as C, studio_tower as TW
from scipy.ndimage import gaussian_filter1d
F = P.F; LF = os.environ['LF']; W, H = 1080, 1920; Q = S.Q; OW, OH = W * Q, H * Q; NF = 972; WIN = os.environ.get('WINDOWS', '1') == '1'     # layout pixels; output is Q times that (OUT=2: the 4K master)
WIDE, MID, CLOSE = .625, .71, .82; lerp = N.lerp
def ez(u): u = min(1., max(0., u)); return u * u * u * (u * (6 * u - 15) + 10)                                 # starts and lands softly
def go(n, a, b): return ez((n - a) / max(1, b - a))
# ---------------------------------------------------------------- pictures: (from, kind, dict)
# him: s = size from -> to, px = his place, tx = metres the camera travels sideways, tilt = looks down (pixels), mood, wave = (frame it starts, mood, origin, pixels a frame), tint = light on him
RED = dict(S.MOOD['red'], lamp=.10, city=.10, sky=.10, warm=.05, glow=3.2, air=.085, airc=(1., .012, .02)); NIGHT = dict(S.MOOD['blue'], lamp=.14, city=1.15, sky=.6, soft=.9); GREEN = dict(S.MOOD['green'], lamp=.10, city=.70, sky=.30, glow=2.0, air=.050, airc=(.02, 1., .30))
CALM = dict(S.MOOD['calm'], city=.60, warm=1.5, lamp=1.8, soft=.35); BLACK = dict(S.MOOD['dim'], city=.035, sky=.02, warm=.01, lamp=.0, glow=0., soft=0.); DIM = dict(S.MOOD['dim'], city=.10, sky=.06); DUSK = dict(S.MOOD['blue'], lamp=.0, city=.30, sky=.17, warm=.10, soft=.16, glow=.03)
SHOT = [(0, 'hero', dict(name='stamp')),
    (36, 'him', dict(s=(.795, .83), even=True, low=1850, cover=(446, 440), dy=(235, 240), mood='wallred', fall_red=(64, 68), lip=.38)),
    (68, 'him', dict(s=(.735, .765), low=1505, tx=(.02, -.015), travel=(84, 129), mood=NIGHT, soft=[(96, 0), (101, 1.8), (110, 1.8), (118, 0.)])),
    (129, 'hero', dict(name='counter')),
    (182, 'him', dict(s=(.68, .70), px=(715, 700), settle=(190, 20), gloss=1.9, tx=(.03, -.01), prop='counter_table', mood=NIGHT, wave=(166, GREEN, (372, 1500), 110.))),
    (205, 'him', dict(s=(.605, .70), tx=(.21, -.17), px=(585, 520), drop=(20, 112), mood=GREEN, travel=(205, 268))),
    (279, 'him', dict(s=(.66, .70), tx=(-.05, .0), mood=GREEN, wave=(276, NIGHT, (-200, 400), 130.))),
    (297, 'hero', dict(name='line')),
    (339, 'hero', dict(name='slide')),
    (373, 'him', dict(s=(.80, .815), tx=(.03, .015), mood=dict(CALM, city=.8, lamp=.6))),
    (395, 'him', dict(s=(.60, .655), px=(372, 352), tx=(.045, -.025), mood=DUSK, travel=(388, 490), rim=1.5, gloss=1.7, tint=(.80, .84, .92), tower=168., foff=250.) if WIN else dict(s=(.60, .655), px=(372, 352), tx=(.17, -.07), mood=dict(DIM, city=.007, sky=.012, warm=0., glow=0., soft=.012), travel=(388, 490), rim=3.2, gloss=2.2, tint=(.80, .84, .92))),
    (476, 'hero', dict(name='held')),
    (519, 'him', dict(s=(.80, .80), mood=dict(DUSK, warm=.12, lamp=.0) if WIN else dict(CALM, city=.25, warm=.35, lamp=.0, soft=.1), breath=True, rim=1.2, tower=95., foff=150.)),
    (545, 'him', dict(s=(.84, .84), mood=CALM, lamp_on=True, rim=.9, tower=110., foff=150.)),
    (561, 'him', dict(s=(.88, 1.00), low=1800, tx=(-.05, .05), mood=CALM, slow=(561, 631), lamp_on=True, tint=(1.03, .99, .95), tower=150., foff=150.)),
    (638, 'him', dict(s=(.66, .67), mood=dict(CALM, city=.8), **(dict(tower=60., foff=120.) if WIN else {}))),
    (661, 'him', dict(s=(.665, .70), px=(352, 372), tx=(-.08, .05), prop='shop_table', travel=(658, 712), gloss=2., mood=NIGHT)),
    (694, 'hero', dict(name='shop')),
    (733, 'him', dict(s=(.73, .75), cover=(132, 132), gloss=2., mood=NIGHT)),
    (755, 'hero', dict(name='time')),
    (806, 'hero', dict(name='finale')), (NF, 'end', {})]
def shot(n): i = max(k for k, x in enumerate(SHOT) if n >= x[0]); return i, SHOT[i][0], SHOT[i + 1][0], SHOT[i][1], SHOT[i][2]
_fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[P.SRC][:, C.OVAL, 0], 1)
for a, b in zip(P.START, P.START[1:]): q = PX[a:b]; q[~np.isfinite(q)] = np.nanmedian(q); PX[a:b] = gaussian_filter1d(q, 16, mode='nearest')
DROP = float(2160 - np.nanmedian(np.nanmax(_fc[P.SRC][:, C.OVAL, 1], 1)))
def pair(v): return v if isinstance(v, tuple) else (v, v)
def camera(n):
    i, a, b, _, o = shot(n); u = (n - a) / max(1, b - a); tr = o.get('travel'); e = go(n, *tr) if tr else u; sl = o.get('slow')
    if sl: v = min(1., (n - sl[0]) / (sl[1] - sl[0])); g = .06; e = u = v / (1 - g / 2) if v < 1 - g else 1 - (1 - v) ** 2 / (2 * g * (1 - g / 2))      # one even way, brakes in the last few frames, then stands dead still
    s0, s1 = pair(o['s']); s = lerp(s0, s1, e) * (1 if tr or sl or o.get('even') else 1 - .022 * np.exp(-(n - a) / 3.2)); px = lerp(*pair(o.get('px', 540)), e); tx = lerp(*pair(o.get('tx', 0.)), e if tr else u); f = o.get('fall'); tilt = lerp(*pair(o.get('tilt', 0.)), go(n, *f) if f else u); st = o.get('settle'); tilt += st[0] * (1 - min(1., (n - a + .5) / st[1])) ** 3 if st else 0.      # settle: arrives looking at the table and comes up to him
    base = o.get('low', 868 + (s0 - WIDE) * 330 + DROP * s0); fy = base - (DROP + 400) * s0; foot = fy + (base - fy) * s / s0 - tilt + lerp(*pair(o.get('drop', 0.)), e); fy += lerp(*pair(o.get('drop', 0.)), e); table = foot - lerp(*pair(o.get('cover', 0.)), u); tz = Z.HE * (1 - WIDE / s); return dict(s=s, px=px, tx=tx, tz=tz, tilt=tilt, table=table, foot=foot, face=(px, fy - tilt), dx=px - 540, foff=o.get('foff', 0.), dy=-tilt + lerp(*pair(o.get('dy', 0.)), u) + .6 * lerp(*pair(o.get('drop', 0.)), e))
# ---------------------------------------------------------------- words, graphics
def quiet(n, a, b, text, **k): return [N.quiet((n - a) / F, (b - a) / F, text, **{**dict(cap=54, cy=1060, power=.55, nin=5), **k})] if a <= n < b else []
def big(n, a, b, fn, *v, **k): return [fn((n - a) / F, (b - a) / F, *v, **k)] if a <= n < b else []
def stand(l, y, k=.34, fade=150., fix=False):
    """puts a piece down on the line y, whatever its height; what stands on the table shows in the table: the piece upside down under its foot, weaker and softer with the way down"""
    a = np.nonzero((l['rgba'][..., 3] > .75).sum(1) > 12 * Q)[0]; y = int(round(y * Q)) if Q > 1 else int(y)
    if len(a) and abs(y - a[-1] - 1) > 0 and not fix:
        d = y - int(a[-1]) - 1; l['rgba'], l['glow'] = (np.roll(l[q], d, 0) for q in ('rgba', 'glow')); l['light'] = np.roll(l['light'], round(d / 8 / Q), 0)
    r = l['rgba']; h = min(OH - y, y, 420 * Q); m = r[y - h:y][::-1].copy(); t = np.arange(h, dtype=np.float32)[:, None, None] / Q; a, b = Z.disc(m, 2. * Q), Z.disc(m, 9. * Q); q = np.clip(t / 110, 0, 1); m = (a * (1 - q) + b * q) * k * np.exp(-t / fade); r[y:y + h] = m * (1 - r[y:y + h, :, 3:]) + r[y:y + h]; l['box'] = (0, 0, OW, OH); return l
def rack(l, r):
    """a piece that is not in focus yet: the true disc of the lens"""
    if r > .6: a = Z.disc(l['rgba'], r * Q); g = np.where(l['rgba'][..., 3:] > .5, l['rgba'][..., :3] * .55, l['glow']); l['glow'] = Z.disc(g, r * Q) * (1 - a[..., 3:]); l['rgba'] = a; l['box'] = (0, 0, OW, OH)
    return l
def rrdist(x, y, w, h, r):
    """distance of every point to the line of a rounded rectangle round 0, 0"""
    qx, qy = np.abs(x) - w / 2 + r, np.abs(y) - h / 2 + r; return np.abs(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)
def hot(R, cx, cy, w, h, r, sg, b):
    """the hot core of one tube at full output size: only the pixels round its line are touched"""
    m = r + 5 * sg + 2; bands = ((-w / 2 - m, w / 2 + m, -h / 2 - m, -h / 2 + m), (-w / 2 - m, w / 2 + m, h / 2 - m, h / 2 + m), (-w / 2 - m, -w / 2 + m, -h / 2 + m, h / 2 - m), (w / 2 - m, w / 2 + m, -h / 2 + m, h / 2 - m)) if min(w, h) > 2 * m + 1 else ((-w / 2 - m, w / 2 + m, -h / 2 - m, h / 2 + m),)
    for x0, x1, y0, y1 in bands:
        X0, X1, Y0, Y1 = (int(round(v * Q)) for v in (cx + x0, cx + x1, cy + y0, cy + y1)); X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(OW, X1), min(OH, Y1)
        if X1 <= X0 or Y1 <= Y0: continue
        y, x = np.mgrid[Y0:Y1, X0:X1].astype(np.float32); c = np.exp(-(rrdist((x + .5) / Q - .5 - cx, (y + .5) / Q - .5 - cy, w, h, r) / sg) ** 2)[..., None] * b; R[Y0:Y1, X0:X1] += c * .5 * S.bgr(.16, .42, 1.) + c * c / max(b, 1e-6) * 1.5 * S.bgr(.86, .93, 1.)
@functools.lru_cache(2)
def tunnel(n):
    """forty tubes of light, bent to frames, one every 62 cm from two metres to the far end: a hot thin core, light that falls off softly with the distance, haze that takes the far ones. They come on one after another, 30 and 40 on his words; on 40 a wave runs through all of them. -> linear light picture, small number, light map"""
    c = camera(n); xv = 800 + c['tx'] * Z.PXM * .30; yv, yc = 575., 790.; lit = np.interp(n, (398, 408, 421, 427, 433), (0., 10., 30., 30.9, 40.)); z = c['tz']; k = 2; y, x = np.mgrid[0:H // k, 0:W // k].astype(np.float32) * k + (k - 1) / 2; P_ = np.zeros((H // k, W // k, 3), np.float32); cores = []; run = (n - 431) * 1.75 - 2
    for i in range(39, -1, -1):
        d = 1.92 + .62 * i - z * .9; q = Z.HE / d; cx, cy = xv + (c['px'] - xv) * q, yv + (yc - yv) * q; m = Z.PXM / d; w, h, r = 1.06 * m, 1.92 * m, .035 * m
        on = float(N.ease((lit - i) / 1.3)); new = float(np.exp(-max(0., lit - i - 1) / 1.8)) * on; wave = float(np.exp(-((i - run) / 2.6) ** 2)) if n >= 431 else 0.; wave += .42 * float(np.exp(-((i - (40 - (n - 457) * 2.1)) / 3.4) ** 2)) if n >= 455 else 0.; breathe = .5 * (1 + np.sin(n / 9. - i * .33)) if n > 456 else .5
        b = (.012 + on * (.50 + 1.1 * new + 2.4 * wave + .10 * breathe)) * np.exp(-d / 14.); edge = float(np.clip((w - 560) / 700, 0, 1)); b *= 1 - .25 * edge
        D = rrdist(x - cx, y - cy, w, h, r); t = .0052 * m; core = np.exp(-(D / max(1.3, t * .8)) ** 2) * min(1., t * .8 / 1.3) ** .8;      # a tube thinner than a pixel gives less light, not a grey line
        soft = .20 / (1 + (D / (t * 1.9)) ** 2) + .016 / (1 + (D / (t * 9)) ** 2); soft *= np.exp(-D / (t * 20))
        
        if Q > 1: core = core * 0; cores.append((cx, cy, w, h, r, max(.72, t * .8), b * min(1., t * .8 / .72) ** .8 * .985 ** i))
        P_ += (b * (core * .5 + soft))[..., None] * S.bgr(.16, .42, 1.); P_ += (b * core ** 2 * 1.5)[..., None] * S.bgr(.86, .93, 1.)
        # haze between two frames: what is behind loses a little and turns the colour of the air
        P_ *= .985; P_ += .00006 * S.bgr(.25, .5, 1.) * (.2 + .8 * on)
    glow_end = np.exp(-(np.hypot(x - xv, (y - yv) * .75) / 210) ** 2) * (lit / 40) ** 2 * (.012 + .05 * float(np.exp(-((run - 38) / 7) ** 2) if n >= 431 else 0)); P_ += glow_end[..., None] * S.bgr(.30, .56, 1.)
    R = cv2.resize(P_, (OW, OH), interpolation=cv2.INTER_CUBIC); [hot(R, *v) for v in cores]; li = cv2.resize(cv2.GaussianBlur(cv2.resize(R if Q > 1 else P_, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 3), (W // 8, H // 8)); A = N.Sheet((0, 0, W, H)); q = int(lit); q > 0 and n < 421 and N.txt(A.cv, str(q), xv, yv + 14, 34, 'ui', (225, 236, 255), .9, 'c'); return np.maximum(R, 0), dict(rgba=A.pix(), light=li * 5., z='back', box=(0, 0, OW, OH))
_J = np.random.default_rng(8).random((8, 5))
@functools.lru_cache(2)
def windows(n):
    """how bright each of the forty rooms is at frame n, floor 0 = lowest. 30 of them (six floors) are on at his "30", the last two floors at his "40"; in the breath before the answer they go out from the top down; at "pull" they come back, one here, one there"""
    f, b = np.mgrid[0:8, 0:5]; k = f * 5 + b
    if n < 519: t = np.where(k < 30, 399 + k * .66 + 2.2 * (_J - .5), 429.4 + (k - 30) * .24 + .5 * (_J - .5)); u = np.clip((n - t) / np.where(k < 30, 3.6, 3.), 0, 1); return u * u * (3 - 2 * u)
    if n < 545: t = 528 + (7 - f) * 1.25 + 1.6 * _J; u = np.clip((n - t) / 5.2, 0, 1); return 1 - u * u * (3 - 2 * u)
    t = 612 + 34 * np.random.default_rng(3).permutation(40).reshape(8, 5) / 40; u = np.clip((n - t) / 6., 0, 1); return u * u * (3 - 2 * u)
def tower(n, c, o):
    """-> picture and alpha for the room, light map for his edge"""
    w = windows(n); P_, A = TW.tower(w, c, off=o['tower'], city=(.55 if n < 545 else .7 * go(n, 599, 640)) * (1 - .9 * go(n, 527, 540) if n < 545 else 1.), gain=1.75); l = cv2.resize(P_ * A[..., None], (W // 8, H // 8), interpolation=cv2.INTER_AREA); return P_, A, dict(light=cv2.GaussianBlur(l, (0, 0), 3) * 1.6, z='back')
def enlarge(a):
    """a finished 1080 picture at output size: Lanczos, then a little of the edge it lost"""
    a = cv2.resize(a, (OW, OH), interpolation=cv2.INTER_LANCZOS4); return a if Q == 1 else np.clip(a + np.clip(a - cv2.GaussianBlur(a, (0, 0), 1.5), -.05, .05) * .6, 0, 1)
def pic(a): a = a.astype(np.float32) / (65535. if a.dtype == np.uint16 else 255.); return enlarge(a) if a.shape[:2] != (OH, OW) else a
def prop(n, name, c):
    """a thing of the 3D bench that stands on the table in front of him (RGBA and its light), or a stub with its name"""
    p = f'{LF}/hero/{name}/{n:05d}'
    if not os.path.exists(p + '.png'): g = sorted(int(os.path.basename(v)[:5]) for v in glob.glob(f'{LF}/hero/{name}/?????.png')); p = f'{LF}/hero/{name}/{min(g, key=lambda q: abs(q - n)):05d}' if g else p
    if os.path.exists(p + '.png'):
        big_ = lambda e: next((q for q in (p.replace('/hero/', '/hero4k/') + e,) if Q > 1 and os.path.exists(q)), p + e); r, l = (cv2.imread(big_(e), -1) for e in ('.png', '_light.png')); r, l = (None if v is None else pic(v) for v in (r, l)); fx, fy, k, x = dict(shop_table=(862., 1488., 1., 846.), counter_table=(540., 1479., .84, 372.))[name]      # its foot in the delivered picture, size, place on the stage
        c0 = camera(dict(shop_table=690, counter_table=196)[name]); q = lambda c: 1.36 - c['tz']; k *= q(c0) / q(c); x = 540 + (x - 540) * q(c0) / q(c) - (c['tx'] - c0['tx']) * Z.PXM * (1 / q(c) - 1 / (Z.HE - c['tz'])); y = c['table'] + dict(shop_table=74, counter_table=62)[name]; on = float(N.ease((n - 664) / 11.)) if 'shop' in name else 1.; r[..., :3] *= .10 + .90 * on; l = None if l is None else l * on * (1.7 if 'shop' in name else 1.)      # the shop stands there in the dark, then its lights come on
        M = np.float32([[k, 0, (x - fx * k) * Q + (Q > 1) * (Q - 1) * (1 - k) / 2], [0, k, (y - fy * k) * Q + (Q > 1) * (Q - 1) * (1 - k) / 2]]); r, l = (None if v is None else cv2.warpAffine(v, M, (OW, OH), flags=cv2.INTER_LINEAR if Q == 1 else cv2.INTER_CUBIC) for v in (r, l)); return dict(rgba=r, light=None if l is None else cv2.resize(N.lin(l[..., :3]), (W // 8, H // 8), interpolation=cv2.INTER_AREA), z='front', box=(0, 0, OW, OH))
    A = N.Sheet((0, 0, W, H)); w, h = (520, 330) if 'shop' in name else (600, 250); x, y = 846 if 'shop' in name else 372, c['table'] + 74; A.cv.drawRRect(N.rrect(x - w / 2, y - h, w, h, 10), N.paint((74, 76, 80), 1.)); N.txt(A.cv, name.replace('_', ' ').upper() + ' (3D)', x, y - h / 2 + 10, 26, 'ui', (200, 200, 204), 1., 'c'); l = np.zeros((H // 8, W // 8, 3), np.float32); l[int(y - h) // 8:int(y) // 8, int(x - w / 2) // 8:int(x + w / 2) // 8] = S.bgr(1., .66, .34) if 'shop' in name else S.bgr(.1, 1., .4); return stand(dict(rgba=A.pix(), glow=np.zeros((OH, OW, 3), np.float32), light=cv2.GaussianBlur(l, (0, 0), 13) * .9, z='front', box=(0, 0, OW, OH)), y, .3)
def shade(y0, y1, w, q, sy=62.):
    """a soft dark place behind small words: w = half width, q = depth"""
    a, b = int(y0 - 2 * sy), int(y1 + 2 * sy); y, x = np.mgrid[a * Q:b * Q, 0:OW].astype(np.float32) / Q; d = np.maximum(np.maximum(y0 - y, y - y1), 0); r = np.zeros((OH, OW, 4), np.float32); r[a * Q:b * Q, :, 3] = q / (1 + (np.abs(x - 540) / w) ** 6) * np.exp(-(d / sy) ** 2); return dict(rgba=r, z='front', box=(0, a * Q, OW, b * Q))
def point(n, a, b, no, text, cap, cx, cy, **k):
    """where a point begins: its number alone above the line, twice as high, both flush left"""
    k = {'inn': 'fade', **k}; m = N.word(no, 'black', 2 * cap)[1]; x = cx - N.word(text, 'quiet', cap)[1] / 2; return big(n, a, b, N.caption, no, tone='green', key=no, face='black', cap=2 * cap, width=400, cx=x + m / 2, cy=cy - cap * 2.15, inn='fade', nin=5, out='cut', power=.6) + quiet(n, a, b, text, cap=cap, cx=cx, cy=cy, **k)
def sub(n, a, b, text, **k):
    """the small line over a finished picture: always the same place and size, on a soft shade of its own so that no reflection shines through it"""
    k = {**dict(cap=48, cy=1500, shadow=.75, nin=4), **k}; l = quiet(n, a, b, text, **k)
    if l: h = 39 * text.count('|'); l.insert(0, shade(k['cy'] - h, k['cy'] + h, max(N.word(t, 'quiet', 48)[1] for t in text.split('|')) / 2 + 60, .62 * float(N.ease((n - a + 1) / 4.)) * float(N.ease((b - n) / 4.))))
    return l
LINE = {900: (120., 1330., 960., 1330.)}                                # the empty "Buyer" line in the locked picture: left end, right end (1080 x 1920). hero/finale/line.json {"896": [x0, y0, x1, y1], ...} replaces it, also frame by frame
PUSH = (900, 953, .015, (540., 1000.)); BACK = (963, 967)               # the locked picture comes 1.5 % closer, words and paper as one; in the black of 964-966 it goes back, so that the loop fits
def line(n):
    p = next((v for v in (LF + '/hero/old_finale/line.json', LF + '/hero/finale/line.json') if os.path.exists(v)), ''); q = {int(k): v for k, v in json.load(open(p)).items()} if os.path.exists(p) else LINE; return [float(v) for v in q[min(q, key=lambda k: abs(k - n))]]
AXIS, SIZE = float(os.environ.get('AXIS', 540)), float(os.environ.get('SIZE', 1))
def push(n):
    """3 x 3 in layout pixels: how much closer the last picture has come"""
    a, b, k, (x, y) = PUSH; u = min(1., max(0., (n - a) / (b - a))); v = min(1., max(0., (n - BACK[0]) / (BACK[1] - BACK[0]))); z = 1 + k * u * u * (3 - 2 * u) * (1 - v * v * (3 - 2 * v)); return np.array([[z, 0, x * (1 - z)], [0, z, y * (1 - z)], [0, 0, 1.]])
def _taps(n, z, t):
    """n x n resampling matrix for x -> z x + t, Lanczos over 8 pixels with the exact phase (cv2 rounds to 1/32 pixel, which trembles in so slow a move)"""
    from scipy.sparse import csr_matrix
    x = (np.arange(n) - t) / z; k = np.floor(x).astype(int)[:, None] + np.arange(-3, 5); d = x[:, None] - k; w = np.sinc(d) * np.sinc(d / 4); w /= w.sum(1, keepdims=True); return csr_matrix((w.ravel().astype(np.float32), np.clip(k, 0, n - 1).ravel(), np.arange(n + 1) * 8), (n, n))
def closer(a, n):
    """the paper under push(n)"""
    M = push(n); z = M[0, 0]
    if z == 1: return a
    o = (Q - 1) / 2; Y, X = _taps(OH, z, M[1, 2] * Q + o * (1 - z)), _taps(OW, z, M[0, 2] * Q + o * (1 - z)); b = Y @ a.reshape(OH, -1); b = (X @ b.reshape(OH, OW, 3).transpose(1, 0, 2).reshape(OW, -1)).reshape(OW, OH, 3).transpose(1, 0, 2); return np.clip(np.ascontiguousarray(b, np.float32), 0, 1)
def shadow(n):
    """the shadow of the falling stamp, from above over paper and letters alike: same slope and softness as the edge of the shadow in frames 0 to 5 -> what is left of the light, one number a pixel"""
    u = (n - 953) / 10; y = -150 + 2200 * u ** 1.7; w = lerp(60., 220., u); Y, X = np.ogrid[0:OH, 0:OW]; d = ((Y + .5) / Q - (y - .07 * ((X + .5) / Q - 540))) / w + .5; d = np.clip(d, 0, 1).astype(np.float32); return d * d * (3 - 2 * d)
OWN = ((66, 226, 108), (40, 206, 86), (150, 246, 176), (40, 255, 104))    # one clear green, hardly a gradient
_G = {}
def printed(l, n):
    """a little of the paper in the letters: its cloudy fibre, fixed to the sheet (moves with the push)"""
    if 'g' not in _G: r = np.random.default_rng(12); f = lambda s, k: cv2.resize(cv2.GaussianBlur(r.standard_normal((H // k, W // k)).astype(np.float32), (0, 0), s), (OW, OH), interpolation=cv2.INTER_CUBIC); g = sum(v / v.std() * a for v, a in ((f(.7, 1), .45), (f(1.6, 2), .35), (f(3., 8), .40))); _G['g'] = g / g.std()
    M = push(n); z = M[0, 0]; o = (Q - 1) / 2; g = cv2.warpAffine(_G['g'], np.float64([[z, 0, M[0, 2] * Q + o * (1 - z)], [0, z, M[1, 2] * Q + o * (1 - z)]]), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); l['rgba'][..., :3] *= np.clip(1 + .032 * g, .8, 1.12)[..., None]; return l
def owner(n, a=898, b=964):
    """the last title: OWNER stands on the empty line as if it were written there. Drawn for a line from 120 to 960 at y 1330, then turned, moved and scaled with the real one and with the push. Nothing fades: the shadow of the stamp takes it"""
    if not a <= n < b: return []
    x0, y0, x1, y1 = line(n); u0, v0, u1, v1 = line(900); q = np.hypot(x1 - x0, y1 - y0) / np.hypot(u1 - u0, v1 - v0); k = SIZE * q; t = np.arctan2(y1 - y0, x1 - x0); c, d = k * np.cos(t), k * np.sin(t); m = (AXIS - u0) / (u1 - u0); mx, my = lerp(x0, x1, m), lerp(y0, y1, m); g = dict(inn='fade', out='cut', nin=6, nout=0, amp=0.)
    P0 = np.array([[1, 0, .5], [0, 1, .5], [0, 0, 1.]]); N.VIEW = P0 @ push(n) @ np.linalg.inv(P0) @ np.array([[c, -d, mx - c * 540 + d * 1330], [d, c, my - d * 540 - c * 1330], [0, 0, 1.]])
    sink = lambda L, t0, t1: [{**l, **{q: l[q] * (1 - go(n, t0, t1)) for q in ('rgba', 'glow') if l.get(q) is not None}} for l in L] if n > t0 else L      # the last line goes down with the light that is left on the paper: OWNER is the last thing the shadow takes
    try: return quiet(n, a, b, 'Comment', cap=48, cy=1330 - 4 - 150 - 62, shadow=.4, power=.35, **g) + [printed(l, n) for l in big(n, a + 2, b, N.caption, 'OWNER', tone=OWN, key='OWNER', face='bold', cap=150, width=820, cy=1330 - 4 - 75, power=.3, sheen=None, **g)] + sink(quiet(n, a + 5, b, 'to implement my acquisitions system', cap=37, width=840, cy=1450, shadow=.4, power=.3, **g), 954, 960)
    finally: N.VIEW = None
def red_(l, n):
    """light on a wall, not a tube in front of it: the plaster shows in it, and it goes down with the red of the room"""
    if 'w' not in _G: r = np.random.default_rng(2); f = lambda s, k: cv2.resize(cv2.GaussianBlur(r.standard_normal((H // k, W // k)).astype(np.float32), (0, 0), s), (OW, OH), interpolation=cv2.INTER_CUBIC); g = sum(v / v.std() * a for v, a in ((f(1., 1), .35), (f(2., 4), .5), (f(4., 16), .8))); _G['w'] = g / g.std()
    X = (np.arange(OW, dtype=np.float32) / Q - 540) / 620; q = np.clip(1 + .06 * _G['w'], .8, 1.2)[..., None] * (1 - .22 * X ** 2)[None, :, None] * fall_red(n); l['rgba'][..., :3] *= q * .92; l['glow'] = l['glow'] * fall_red(n); l['light'] = l['light'] * fall_red(n) ** 2; return l
def fall_red(n): return 1 - .65 * float(Z.smooth((n - 64) / 3.5))         # display level of the red light: down once, to a third, then the cut
def words(n, c):
    L = []; dep = lambda d: 540 + c['dx'] + c['tx'] * Z.PXM * (1 / (Z.HE - c['tz']) - 1 / (d - c['tz']))                  # where something stands that is d metres away
    # 2  the word stands behind his head, in the red room
    L += quiet(n, 36, 68, 'most who teach this say:', cap=36, cy=240, out='cut', nin=6, power=.4, z='back')
    if 50 <= n < 68: L += [red_(N.caption((n - 50) / F, 18 / F, 'SCAM.', tone='hot', key='SCAM.', face='black', cap=236, width=960, cx=540, cy=425, inn='press', nin=4, out='cut', z='back', power=.6, spill=1.3, lead=0, sheen=None), n)]
    # 3  but: my first ever deal
    L += quiet(n, 72, 97, 'my first ever deal', cap=62, cy=985)
    if 97 <= n < 129: L += [stand(N.title((n - 97) / F, 32 / F, '100%', 'VENDOR FINANCE', tone='green', hot=0, width=800, caps=(250, 112), gap=18, cy=1352, inn='mosaic', nin=5, out='cut', shadow=.45), c['table'] + 52)]
    L += big(n, 182, 205, N.caption, 'HOW?', tone='green', key='HOW?', cap=78, width=600, cx=c['px'], cy=1064 - c['tilt'], inn='drift', nin=5, out='cut', power=.7)
    # 5  the word has its place in the room: 2.6 m away, the camera travels past it
    L += quiet(n, 212, 250, "as someone who's literally", cap=50, cy=1120)
    if 252 <= n < 279: L += [N.caption((n - 252) / F, 27 / F, 'DONE', tone='green', key='DONE', face='black', cap=214, width=900, cx=540 + dep(2.6) - 540 - (camera(270)['tx'] * Z.PXM * (1 / (Z.HE - camera(270)['tz']) - 1 / (2.6 - camera(270)['tz'])) + camera(270)['dx']), cy=338, inn='fade', nin=4, z='back', power=1.1, spill=1.5)]; rack(L[-1], 26 * (1 - go(n, 250, 262))); L += quiet(n, 260, 279, 'the deals', cap=62, cy=1120)
    L += quiet(n, 281, 297, 'most acquirers', cap=62, cy=1100 - c['tilt'], out='cut')
    if 306 <= n < 341: L += [N.caption((n - 306) / F, 35 / F, 'WHO SIGNS|THIS?', cap=92, cy=560, inn='drift', nin=9, out='fade', power=.7)]
    L += quiet(n, 374, 395, 'my billionaire mentor', key='billionaire', tone='blue', cap=60, cy=1130)
    # 8  forty years
    if 395 <= n < 476 and WIN:
        k_ = 104; w0, w1 = N.word('30,', 'black', k_)[1], N.word('40', 'black', k_)[1]; x = 1040 - (w0 + 36 + w1); y = c['table'] + 18
        for a, t, cx in ((422, '30,', x + w0 / 2), (431, '40', x + w0 + 36 + w1 / 2)):
            if a <= n < 473: L += [stand(N.caption((n - a) / F, (473 - a) / F, t, cx=cx, cy=y - k_ / 2, tone='white', cap=k_, width=700, face='black', inn='fade', nin=5, out='fade', nout=6, power=.35, sheen=None, amp=0.), y, .20, 24., fix=True)]
        L += quiet(n, 441, 473, 'years in corporate finance', cap=36, cx=1040 - N.word('years in corporate finance', 'quiet', 36)[1] / 2, cy=c['table'] + 92, inn='fade', nout=6)
    elif 395 <= n < 476:
        L += [tunnel(n)[1]]
        for a, b, s in ((422, 431, '30'), (431, 476, '40')):
            if a <= n < b: L += [stand(N.caption((n - a) / F, (b - a) / F, s, tone='white', cap=250, width=700, face='black', cx=752, cy=1290, inn='mosaic' if s == '30' else 'press', nin=3 if s == '30' else 4, out='cut' if s == '30' else 'fade', power=.9), c['table'] + 16, .26, 24.)]
        L += quiet(n, 441, 476, 'years in|corporate finance', cap=38, cx=752, cy=c['table'] + 112, lead=.42)
    L += [{**l, **{k: l[k] * (1 - .45 * go(n, 528, 540)) for k in ('rgba', 'glow') if l.get(k) is not None}} for l in quiet(n, 521, 544, 'his answer:', cap=44, cy=1150, power=.2, inn='fade', nin=6, nout=4)]      # "and he goes": it dims with his light
    L += quiet(n, 546, 561, 'amazing.', cap=84, cy=1150, face='hand', inn='letters', nin=8)
    L += quiet(n, 577, 604, "never seen someone", cap=56, cy=1196, shadow=.6); L += quiet(n, 615, 638, 'pull off a deal like you.', cap=56, cy=1210, shadow=.6, nin=4, out='cut')
    L += point(n, 670, 694, '1', 'people who are', 52, c['px'] - 12, 1050, out='cut'); L += quiet(n, 685, 694, 'motivated to sell', key='motivated to sell', tone='green', cap=52, cx=c['px'] - 12 + (N.word('motivated to sell', 'quiet', 52)[1] - N.word('people who are', 'quiet', 52)[1]) / 2, cy=1130, inn='mosaic', out='cut', nin=3)
    L += point(n, 735, 755, '2', 'people who are happy', 56, 540, 1105)
    L += sub(n, 808, 830, 'only these types|of people will accept', cy=1490, lead=.62)
    # small and quiet over the 3D pictures, for everybody who watches without sound
    L += sub(n, 159, 182, 'cash, straight away') + sub(n, 694, 707, 'motivated to sell', inn='cut', key='motivated to sell', tone='green') + sub(n, 707, 733, 'outside of financial gain') + sub(n, 757, 806, 'to accept money over time') + sub(n, 844, 857, 'no money down') + sub(n, 478, 495, 'Look closely.'); L += quiet(n, 638, 661, 'Look for 2 things.', key='2', tone='green', cap=62, cy=1002)
    return L + owner(n)
def geometry():
    """for the 3D bench: where the table edge and the camera are in the frames in which something stands in front of him -> $LF/tmp/V3_geometry.json (pixels of 1080 x 1920; push = size of him against the widest shot, tx = camera to the side in metres, tz = forward)"""
    import json; g = {}
    for a, b in ((182, 205), (661, 694)):
        for n in range(a, b): c = camera(n); g[n] = dict(table_edge_y=round(c['table'], 2), foot_y=round(c['table'] + 74, 2), him_x=round(c['px'], 2), push=round(c['s'] / WIDE, 5), tx=round(c['tx'], 5), tz=round(c['tz'], 5))
    json.dump(g, open(LF + '/tmp/V3_geometry.json', 'w'), indent=0)
# ---------------------------------------------------------------- frames
def pic_no(n):
    """which picture of `finale` stands at frame n: the empty line waits (806-818), the last picture is locked (900-963), the dark and the stamp are 945-952"""
    return 819 if n < 819 else n if n <= 900 else 900 if n < 964 else n - 19
def hero(n, name):
    """a finished 3D picture, linear floats 0..1 display: hero4k first (only when 4K is asked for), else hero; finale without pictures: stand-in from sign, darkened"""
    if name == 'finale': n = pic_no(n)
    for d in (('hero4k', 'hero') if Q > 1 else ('hero', 'hero4k')):
        for e in ('.png', '.jpg'):
            p = f'{LF}/{d}/old_{name}/{n:05d}{e}'                       # this film's own pictures were moved aside when the new look (r_pro5) took the names
            if not os.path.exists(p): p = f'{LF}/{d}/{name}/{n:05d}{e}'
            if os.path.exists(p): a = cv2.imread(p, -1); return pic(a) if a.shape[0] <= OH else cv2.resize(pic_(a), (OW, OH), interpolation=cv2.INTER_AREA)
    if name == 'finale' and n < 830: return hero(830, 'finale')               # stand-ins, until the 3D bench has delivered
    if name == 'line' and n < 303: return hero(303, 'line')
    if name == 'held': return hero(min(521, max(487, n + 10)), 'deal')
    if name == 'stamp' and n > 31: return hero(31, 'stamp')
    if name == 'finale':                                                # stand-in: the old signature, its light cut as in the last picture, a line to write on; at the end the old seam
        if n >= 941: return hero(n - 84, 'sign')
        a = hero(min(n, 850), 'sign'); q = go(n, 864, 886); y = np.arange(OH, dtype=np.float32) / Q; a = a * (1 - q * (1 - .95 * (.05 + .95 / (1 + np.exp((y - 1010) / 48)))))[:, None, None]
        if q: x0, y0, x1, y1 = line(n); A = N.Sheet((0, 0, W, H)); A.cv.drawLine(x0, y0, x1, y1, N.paint((150, 165, 152), .6 * q, stroke=2.)); N.txt(A.cv, 'Buyer', x0, y0 + 34, 17, 'ui', (150, 165, 152), .75 * q); S.over(a, dict(rgba=A.pix()))
        return a
    q = np.full((H, W, 3), 38, np.uint8); [cv2.putText(q, t, (110, 1080 + 90 * i), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (190, 190, 190), 3, cv2.LINE_AA) for i, t in enumerate((name.upper() + '  (3D)', f'frame {n}'))]; return pic(q)
def pic_(a): return a.astype(np.float32) / (65535. if a.dtype == np.uint16 else 255.)
def him(n):
    f = P.SRC[n]; q = f'{LF}/cut_full/{f:05d}'
    if os.path.exists(q + '.png'): Fg, a = cv2.imread(q + '.jpg'), cv2.imread(q + '.png', -1); return nape((Fg, a.astype(np.float32) / 255, tuple(float(v) for v in np.load(q + '.npy'))), f, 1.), float(PX[n]), 1.
    if Q > 1 and not LOOSE: sys.exit(f'STOP: no full-size cut-out for frame {n} (frame {f} of the take): {q}.png is missing. LOOSE=1 takes the smaller one, for tests only.')
    if not os.path.exists(C.files(f)[1]): assert os.environ.get('LOOSE'), f'no cut-out for frame {f}'; f = min((int(os.path.basename(x)[:5]) for x in glob.glob(os.path.dirname(C.files(0)[1]) + '/?????.png')), key=lambda q: abs(q - f)); return nape(C.read(f), f), float(np.nanmean(_fc[f][C.OVAL, 0])), C.S
    return nape(C.read(f), f), float(PX[n]), C.S
from r_pro_impossible import nape
LOOSE = bool(os.environ.get('LOOSE'))
def missing():
    """what the 4K master still lacks: (cut-outs, 3D pictures that exist nowhere, 3D pictures that are only there at 1080)"""
    cut, none, small = [], [], []
    for n in range(NF):
        kind, o = shot(n)[3:5]; g = pic_no(n) if o.get('name') == 'finale' else min(n, 31) if o.get('name') == 'stamp' else n; f = P.SRC[n] if kind == 'him' else 0
        if kind == 'him' and not all(os.path.exists(f'{LF}/cut_full/{f:05d}{e}') for e in ('.png', '.jpg', '.npy')): cut.append(n)
        name = o.get('name') if kind == 'hero' else o.get('prop')
        if name:
            a, b = (any(os.path.exists(f'{LF}/{d}/{o_}{name}/{m:05d}{e}') for o_ in ('old_', '') for e in ('.png', '.jpg') for m in ((g,) if kind == 'hero' else (n, n + 1))) for d in ('hero4k', 'hero'))      # a prop may borrow its neighbour
            if not a: (small if b else none).append(f'{name} {n}')
    return cut, none, small
def check():
    c, a, b = missing(); short = lambda l: ', '.join(map(str, l[:4])) + (f' ... {l[-1]}' if len(l) > 4 else ''); by = lambda l: ', '.join(f'{k} {sum(x.split()[0] == k for x in l)}' for k in dict.fromkeys(x.split()[0] for x in l))
    if c: print(f'MISSING {len(c)} full-size cut-outs, frames {short(c)}')
    if a: print(f'MISSING {len(a)} 3D pictures: {short(a)}')
    if b: print(f'only at 1080, will be enlarged: {by(b)}')
    return not c and not a
def behind(n):
    """the wall behind SCAM. is half as bright, so that the word is the light"""
    y, x = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32) * 8 + 3.5; m = np.exp(-(np.maximum(np.abs(y - 425) - 90, 0) / 110) ** 2) / (1 + (np.abs(x - 540) / 540) ** 8); return cv2.resize(1 - .5 * go(n, 48, 54) * m, (OW, OH), interpolation=cv2.INTER_CUBIC)[..., None]
def waiting(n):
    """the empty vendor line before the pen: one pool of light on it, a third open at 806, opens evenly until the whole picture of 830 is there; linear"""
    u = (n - 806) / 24; y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4 + 1.5; d = np.hypot((x - 400) / 640, (y - 1075 + .10 * (x - 400)) / 250); r = lerp(1.0, 4.2, u ** 1.4); m = 1 / (1 + (d / r) ** 4); m = lerp(.10, 1., m); return cv2.resize(m * lerp(.36, 1., u) + (1 - m) * max(0., (u - .75) / .25) ** 2, (OW, OH), interpolation=cv2.INTER_LINEAR)
def calmer(O, q):
    """the way of the money: the green on the floor a third down, the halos round the beads too, the beads themselves stay"""
    L_ = S.lin(np.clip(O, 0, 1)); g = np.maximum(L_[..., 1] - np.maximum(L_[..., 0], L_[..., 2]), 0); core = np.clip((L_[..., 1] - .45) / .3, 0, 1); y = (np.arange(OH, dtype=np.float32) / Q)[:, None]; k = 1 - .36 * q * np.clip(g / (L_[..., 1] + .004) * 1.8, 0, 1) * (1 - core) * Z.smooth((y - 760) / 120); return S.enc(L_ * k[..., None])
def frame(n, w=True):
    n = int(n); i, a, b, kind, o = shot(n); c = camera(n) if kind == 'him' else dict(dx=0, tx=0, tz=0, tilt=0, table=1400, px=540.); L = [l for l in (words(n, c) if w else []) if l]
    if kind == 'hero':
        O = hero(n, o['name']).copy()
        if o['name'] == 'finale':
            q = go(n, 888, 900) * (n < 964)
            if q: O *= 1 - q * Z.smooth((np.arange(OH, dtype=np.float32) / Q - 1350) / 160)[:, None, None]      # the light runs out before the paper does: no hard lower edge under the words
            if n < 830: O = S.enc(S.lin(O) * waiting(n)[..., None])
            if 898 < n < 964: O = S.enc(S.lin(np.clip(O, 0, 1)) * (1 - .26 * go(n, 898, 914)))      # the paper steps back a little when the word stands there
            O = closer(O, n)
        if o['name'] == 'time' and n > 768: O = calmer(O, go(n, 768, 780))
        if o['name'] in ('shop', 'time'): O *= 1 - .34 * Z.smooth((np.arange(OH, dtype=np.float32) / Q - 1180) / 620)[:, None, None]      # the lacquer sinks to black towards us as on the stage
        if o['name'] == 'finale' and 954 <= n < 964: q = shadow(n)[..., None]; O = np.clip(O, 0, 1); [S.over(O, l) for l in L]; return S.finish(S.enc(S.lin(np.clip(O, 0, 1)) * q), n)
        [S.over(O, l) for l in L]; return S.finish(O, n)
    m = S.MOOD[o['mood']] if isinstance(o['mood'], str) else o['mood']; wv = o.get('wave'); wave = None
    if wv: wave = dict(to=wv[1], r=(n - wv[0]) * wv[3], o=wv[2], w=460., deep=1.3)
    if wv and wave['r'] < -300: wave = None
    tint = np.float32(o.get('tint', (1., 1., 1.)))
    if 'fall_red' in o: q = fall_red(n) ** 2.2; m = dict(m, ex=m.get('ex', 1.) * q); tint = tint * (.30 + .70 * q)
    if o.get('breath'): q = lerp(.70, .16, go(n, 527, 541)) if WIN else lerp(.62, .16, go(n, 527, 541)); k_ = lerp(1., .03, go(n, 527, 541)); m = {k: (v * k_ if k in ('city', 'sky', 'warm', 'soft', 'glow') else v) for k, v in m.items()}; tint = tint * q * np.float32((.90, .95, 1.04))
    if o.get('lamp_on'):                                                # "amazing": the lamp, and nothing else; at "pull" the city comes back, the far lights first
        q = go(n, 545, 554); far, sky = .75 * go(n, 599, 632), .75 * go(n, 604, 650); m = dict(m, city=m['city'] * far + .004, sky=m['sky'] * sky + .008, warm=m['warm'] * .7 * sky, soft=m['soft'] * .5 * q, glow=m['glow'] * q, lamp=m['lamp'] * q + .004); tint = tint * lerp(.12, 1., q) * np.float32((1.05, .97, .90))
    if o.get('dark'): q = 1 - .85 * go(n, *o['dark']); tint = tint * q; m = dict(m, ex=m.get('ex', 1.) * q); wave = dict(wave, to=dict(wave['to'], ex=wave['to'].get('ex', 1.) * q)) if wave else None
    if o.get('prop') : L.insert(0, prop(n, o['prop'], c))
    if 554 <= n: m = dict(m, lamp=m.get('lamp', 0) * (1 + .22 * np.sin((n - 545) * 2 * np.pi / 78)))      # the lamp breathes
    if 'after' in o and n < o['after'][0] + o['after'][1]: a0, k0, col = o['after']; l = np.zeros((H // 8, W // 8, 3), np.float32); l[150:, 15:120] = S.bgr(*col); L.append(dict(light=cv2.GaussianBlur(l, (0, 0), 14) * 1.15 * (1 - (n - a0) / k0) ** 1.6, z='front'))      # the light of the shot before is still going out
    tw = tower(n, c, o) if WIN and 'tower' in o else None; R = Z.room(m, c, wave, tw and tw[:2])
    if tw: L.append(tw[2])
    if 395 <= n < 476 and not WIN: R = R + tunnel(n)[0]
    if 50 <= n < 68: R = R * behind(n)
    (Fg, al, of), px, cs = him(n)
    I = S.frame((Fg, al, (px * cs - of[0], 2160 * cs - of[1])), L, mood=m, s=c['s'], x=c['px'], y=c['foot'] + 6, table=c['table'], n=n, face=c['face'], roompic=R, rim=o.get('rim', .9), soft=float(np.interp(n, *zip(*o['soft']))) if 'soft' in o else 0., gloss=o.get('gloss', 1.), cs=cs, lip=o.get('lip'), tint=tuple(float(v) for v in tint))
    v = abs(camera(min(b - .01, n + .25))['dy'] - camera(max(a, n - .25))['dy']); k = int(round(v * Q)) | 1      # half a frame of open shutter while the camera tilts
    return cv2.blur(I, (1, k)) if k > 2 * Q else I
MID, TOP = 2, 4.78                                                                                                                  # this piece is cut to the length that is needed
TONE = lambda a0, b1: [(b1, 9.44), (71.44, 71.98), (3.57, 4.4), (19.02, 19.58), (9.82, 10.42), (27.24, 27.88), (51.28, 52.12), (a0 - .44, a0)]
def voice(path):
    """voice of the cut, then the room of the take without anybody speaking: first what really follows his last word, at the end what really comes before his first one, so the loop has no seam; between them other pauses, laid over each other"""
    import wave; P.voice(path); w = wave.open(path); sr, ch = w.getframerate(), w.getnchannels(); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32).copy(); w.close(); w = wave.open(LF + '/final.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); w.close(); a0, b1 = P.FR[0][0] / F, P.FR[-1][1] / F; n = round(NF / F * sr) - len(v); X = round(.12 * sr)
    r, i0, i1 = round(.010 * sr), round(a0 * sr), round(b1 * sr); v[:r] = x[i0:i0 + r]; v[-r:] = x[i1 - r:i1]                          # no fades at the two seams, the take simply goes on
    seq = TONE(a0, b1); N_ = lambda: sum(round((q - p) * sr) for p, q in seq) - X * (len(seq) - 1); p, q = seq[MID]; q += (n - N_()) / sr; assert .3 < q - p and q < TOP, (p, q); seq[MID] = (p, q); o = np.zeros((n + 8, ch), np.float32); at = 0
    for i, (p, q) in enumerate(seq):
        m = round((q - p) * sr); c = x[round(p * sr):round(p * sr) + m].copy() if i < len(seq) - 1 else x[round(a0 * sr) - m:round(a0 * sr)].copy(); f = np.sin(np.linspace(0, np.pi / 2, X))[:, None]; at = min(at, n - m) if i == len(seq) - 1 else at
        if i: c[:X] *= f
        if i < len(seq) - 1: c[-X:] *= f[::-1]
        o[at:at + len(c)] += c; at += len(c) - X
    y = np.concatenate([v, o[:n]]); w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); w.close()
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'geometry': geometry()
    if m == 'check': sys.exit(0 if check() else 1)
    if m == 'still': k = float(os.environ.get('K', 1)); I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]), [cv2.IMWRITE_JPEG_QUALITY, 95])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = []
        for x in np.linspace(a, b, c).round().astype(int): i = cv2.resize(frame(x), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(x), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    elif m == 'part':
        if Q > 1 and not LOOSE and not check(): sys.exit('STOP: the 4K master would be incomplete, nothing rendered. LOOSE=1 renders all the same, for tests only.')
        W_, k = map(int, sys.argv[2].split('/')); d = os.environ.get('DIR') or LF + ('/pro2' if Q == 1 else '/pro4k'); os.makedirs(d, exist_ok=True)
        for a in list(range(0, NF, 48))[W_::k]:
            p = f'{d}/{a:05d}.mp4'
            if os.path.exists(p): continue
            e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', '16' if Q == 1 else '14', '-profile:v', 'high', '-preset', 'slow', '-threads', '1', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
            for i in range(a, min(NF, a + 48)): e.stdin.write(frame(i).tobytes())
            e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
    elif m == 'join':
        import json; d = os.environ.get('DIR') or LF + ('/pro2' if Q == 1 else '/pro4k'); gone = [a for a in range(0, NF, 48) if not os.path.exists(f'{d}/{a:05d}.mp4')]; gone and sys.exit(f'STOP: pieces are missing: {gone}'); l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, NF, 48))); voice(d + '/v.wav'); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', d + '/v.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
        sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', d + '/v.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{NF / F:.5f}', sys.argv[2]], check=True)
    elif m == 'small':                                                                                                             # 1080 x 1920 out of the 4K master: r_pro2_impossible.py small MASTER.mp4 OUT.mp4
        sp.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[2], '-vf', 'scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-profile:v', 'high', '-preset', 'slow', '-threads', '2', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', '-movflags', '+faststart', sys.argv[3]], check=True)
