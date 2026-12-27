"""The reel "impossible" as an aristocratic secret-agent film, ALREADY ON THE DESK (treat/pro5.txt, spec_edit.txt, bible.txt): one desk, one lamp, one night. Cut and voice are those of pro2_cut.py. Room, desk and letters: ../lab/study.py; paper shots: pictures of ../lab/contract3d.py; the old look stays in r_pro2_impossible.py.
    python3 r_pro5_impossible.py still OUT.jpg N [N ...]      frames (K=.5 smaller)
    python3 r_pro5_impossible.py strip OUT.jpg N0 N1 COUNT COLS
OUT=2 for 4K; LOOSE=1 takes what is there."""
import json, functools, glob, os, sys, subprocess as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab']; os.environ.setdefault('ROOM', os.environ['LF'] + '/tmp/club'); os.makedirs(os.environ['ROOM'], exist_ok=True)
import cv2, numpy as np, pro2_cut as P, studio as S, studio_deep as Z, study as Y, neon as N, studio_cut as C, studio_tower as TW
from scipy.ndimage import gaussian_filter1d
F = P.F; LF = os.environ['LF']; W, H = 1080, 1920; Q = S.Q; OW, OH = W * Q, H * Q; NF = 972; WIDE = .625; lerp = N.lerp; hx = Y.hx; LOOSE = bool(os.environ.get('LOOSE')) or Q == 1; EXPO = float(os.environ.get('EXPO', 1.))
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * u * (u * (6 * u - 15) + 10)
# ---------------------------------------------------------------- pictures: (from, kind, dict)
# him: s = size from -> to, edge = the far edge of the desk, hide = how far he sits behind it (closes the jumps in the take), px = his place, tx = metres the camera stands to the side, travel = frames in which size and place change
SHOT = [(0, 'hero', dict(name='stamp')),
    (36, 'him', dict(s=(.795, .83), low=1850, cover=(446, 440), closed=True)),
    (68, 'him', dict(s=(.62, .66), edge=(1407, 1455), hide=(6, 0, 96), travel=(97, 119))),
    (135, 'hero', dict(name='counter')),
    (182, 'him', dict(s=.66, edge=1455)),
    (205, 'him', dict(s=(.60, .66), edge=1600, px=(585, 520), tx=(.126, -.102), travel=(205, 228))),
    (279, 'him', dict(s=.60, edge=1560, closed=True)),
    (297, 'dive', {}),
    (342, 'hero', dict(name='turn')),
    (381, 'him', dict(s=.80, edge=1623)),
    (395, 'him', dict(s=(.60, .655), edge=1360, px=372, tx=.096, travel=(388, 490), tower=28.)),
    (476, 'hero', dict(name='held')),
    (519, 'him', dict(s=.70, edge=1640, tower=40.)),
    (545, 'him', dict(s=.84, edge=1671)),
    (561, 'him', dict(s=(.88, 1.), edge=(1750, 1903), slow=(561, 631), one=143.)),
    (638, 'hero', dict(name='verso')),
    (661, 'him', dict(s=(.665, .70), edge=(1461, 1480), px=352, travel=(655, 684), prop='shop_table')),
    (684, 'hero', dict(name='shop')),
    (733, 'him', dict(s=.73, edge=1539)),
    (755, 'hero', dict(name='schedule')),
    (805, 'hero', dict(name='finale')), (NF, 'end', {})]
def shot(n): i = max(k for k, x in enumerate(SHOT) if n >= x[0]); return i, SHOT[i][0], SHOT[i + 1][0], SHOT[i][1], SHOT[i][2]
_fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[P.SRC][:, C.OVAL, 0], 1)
for a, b in zip(P.START, P.START[1:]): q = PX[a:b]; q[~np.isfinite(q)] = np.nanmedian(q); PX[a:b] = gaussian_filter1d(q, 16, mode='nearest')
DROP = float(2160 - np.nanmedian(np.nanmax(_fc[P.SRC][:, C.OVAL, 1], 1)))
def pair(v): return v if isinstance(v, tuple) else (v, v)
def camera(n):
    i, a, b, _, o = shot(n); u = (n - a) / max(1, b - a); e = ez(n, *o['travel']) if 'travel' in o else u
    if 'slow' in o: a_, b_ = o['slow']; v = min(1., (n - a_) / (b_ - a_)); g = .06; e = u = v / (1 - g / 2) if v < 1 - g else 1 - (1 - v) ** 2 / (2 * g * (1 - g / 2))      # one even way, brakes in the last frames, stands dead still
    s = lerp(*pair(o['s']), e); px = float(lerp(*pair(o.get('px', 540)), e)); tx = lerp(*pair(o.get('tx', 0.)), e); tz = Y.HE * (1 - WIDE / s)
    if 'low' in o: s0 = pair(o['s'])[0]; fy = o['low'] - (DROP + 400) * s0; foot = fy + (o['low'] - fy) * s / s0; te = foot - lerp(*pair(o['cover']), u)
    else: te = lerp(*pair(o['edge']), e); h = o.get('hide'); foot = te + (0 if h is None else h[0] if n < h[2] else h[1]); fy = foot - (DROP + 400) * s
    return dict(s=s, px=px, tx=tx, tz=tz, te=te, foot=foot, face=(px, fy), dx=px - 540)
# ---------------------------------------------------------------- light: what is on, frame by frame
REST = .460
def state(n):
    st = dict(X=REST, strip=1., city=1., win=1., lamp=1., soft=1., wall=1., fill=.10)
    if n < 68: r = .40 + .60 * [.15, .45, .75, .93, 1.][min(4, max(0, int(n) - 50))] * (n >= 50); st.update(X=.003, lamp=0., red=r * .50, fill=.012, soft=0., show_lamp=0., mirror=.8, streak=.3)
    elif n < 135:
        g = lambda t: .003 + (REST - .003) * sm(t, 68, 88); st.update(X=g(n), dX=g(n + .5) - g(n - .5))
    elif 182 <= n < 205: st['city'] = lerp(1., 1.6, sm(n, 190, 196)); st['lamp'] = lerp(1., .55, sm(n, 190, 196))
    elif 205 <= n < 279:
        g = lambda t: .003 + (REST - .003) * sm(251 - t, 0, 20); st.update(X=g(n), dX=g(n + .5) - g(n - .5), done=sm(n, 229, 234), off=-Y.seat(2.6, camera(251))[1])                              # the joint of the wall lands in the middle of this picture
    elif 279 <= n < 297: q = sm(n, 279, 287); st.update(X=.003, wall=lerp(1., .55, q), lamp=lerp(1., .22, q), done=lerp(1., .12, q))
    elif 381 <= n < 395: st.update(city=.25, lamp=.7)
    elif 395 <= n < 476: st.update(X=.60, strip=.4, city=.25, lamp=.5)
    elif 519 <= n < 545: q = 1 - sm(n, 527, 541); st.update(strip=.04 + .36 * q, city=.25 * (.12 + .88 * q), lamp=.35 * q, soft=.15 + .6 * q, fill=.02 + .06 * q)
    elif 545 <= n < 638: q = sm(n, 545, 553); st.update(strip=.0, city=.02, lamp=q, soft=.12, fill=.012 + .05 * q)
    elif 661 <= n < 684: st.update(X=.60)
    if 50 <= n < 80: st['scam'] = [.15, .45, .75, .93, 1.][min(4, int(n) - 50)]
    if n < 68: k = 2.6 / (2.6 - camera(n)['tz']) / (2.6 / (2.6 - camera(58)['tz'])); st['scam_at'] = (128 * k, 760 + (514 - 760) * k)
    else: st['scam_at'] = (96., 338.)
    return st
def expose(n):
    """his light: one number for the whole cut-out"""
    if n < 68: v = .66
    elif n < 135: v = lerp(.86, .60, sm(n, 97, 103)) if n < 110 else lerp(.60, .86, sm(n, 119, 124))
    elif n < 205: v = lerp(.86, .10, sm(n, 190, 196))
    elif 519 <= n < 545: v = lerp(.80, .16, sm(n, 527, 533))
    elif 545 <= n < 561: v = lerp(.16, 1., sm(n, 545, 553))
    elif 561 <= n < 638: v = 1.
    else: v = .86
    return v * EXPO
_J = np.random.default_rng(8).random((8, 5))
@functools.lru_cache(2)
def windows(n):
    """the forty rooms of the tower, floor 0 = lowest: six floors by his "30", the last ten all at once at his "40"; out from the top while he waits; one single one at 620"""
    f, b = np.mgrid[0:8, 0:5]; k = f * 5 + b
    if n < 519: t = np.where(k < 30, 399 + k * .66 + 2.2 * (_J - .5), 431. + .5 * _J); u = np.clip((n - t) / np.where(k < 30, 3.6, 2.), 0, 1)
    elif n < 545: t = 528 + (7 - f) * 1.25 + 1.6 * _J; u = 1 - np.clip((n - t) / 5.2, 0, 1)
    else: u = np.where((f == 3) & (b == 2), np.clip((n - 620) / 6., 0, 1), 0.)
    return u * u * (3 - 2 * u)
def tower(n, c, o, st):
    P_, A = TW.tower(windows(n), dict(tz=c['tz'], tx=c['tx'], dx=c['dx']), off=o.get('tower', o.get('one', 0.)), city=st['city'] * (.9 if n < 545 else .3), gain=1.45 if n < 545 else 1.7); return P_, A
# ---------------------------------------------------------------- him
from r_pro_impossible import nape
def him(n):
    f = P.SRC[n]; q = f'{LF}/cut_full/{f:05d}'
    if os.path.exists(q + '.png'): Fg, a = cv2.imread(q + '.jpg'), cv2.imread(q + '.png', -1); return nape((Fg, a.astype(np.float32) / 255, tuple(float(v) for v in np.load(q + '.npy'))), f, 1.), float(PX[n]), 1.
    sys.exit(f'STOP: no full-size cut-out for frame {n} (frame {f} of the take): {q}.png is missing')
# ---------------------------------------------------------------- words
def on(n, a, b, i=5, o=5):
    """light of a caption that stands from a to b (b = first frame without it): i frames in, o out, 0 = with the cut"""
    if not a <= n < b: return 0.
    e = lambda u: u * u * (3 - 2 * u); return e(min(1., (n - a + 1) / i) if i else 1.) * e(min(1., (b - n) / (o + 1)) if o else 1.)
def cap(O, n, a, b, text, base, x=540., i=5, o=5, size=51., face='caption', track=1.4):
    q = on(n, a, b, i, o); return Y.caption(O, Y.mask(text, face, size, x, base, track), q) if q else O
def empty(O, n, a, b, label, i=5):
    """the empty line that asks, its label under it"""
    q = on(n, a, b, i, 0)
    if not q: return O
    s = N.Sheet((240, 1170, 840, 1190)); s.cv.drawRect(N.skia.Rect.MakeLTRB(250, 1178.5, 830, 1181.5), N.paint((255, 255, 255), 1.)); return cap(Y.caption(O, (s.pix()[..., 3], s.y0 * Q, s.x0 * Q), q), n, a, b, label, 1244, i=i, o=0)
def captions(O, n):
    O = cap(O, n, 36, 68, 'most who teach this say:', 262, o=0); O = cap(O, n, 76, 97, 'my first ever deal', 990)
    O = cap(O, n, 160, 181, 'cash, straight away', 1430); O = cap(O, n, 191, 205, 'HOW?', 1120, size=112, face='claim', track=0., o=0)
    O = cap(O, n, 263, 297, 'the deals most acquirers', 1112, o=0); O = cap(O, n, 263, 297, 'say are impossible', 1182, o=0); O = cap(O, n, 374, 393, 'my billionaire mentor', 1090)
    if 422 <= n < 474: O = Y.caption(O, Y.mask('30,', 'claim', 104, 550, 1350, align='l'), on(n, 422, 474)); O = Y.caption(O, Y.mask('40', 'claim', 104, 831, 1350, align='l'), on(n, 431, 474)); O = cap(O, n, 441, 474, 'years in corporate finance', 1470)
    O = cap(O, n, 478, 493, 'Look closely.', 1430); O = empty(O, n, 521, 573, 'his answer')
    if 546 <= n < 573: O = Y.caption(O, Y.soaked(Y.mask('amazing.', 'written', 95.8, 540, 1156), min(1., (n - 545) / 6)), 1.)
    O = cap(O, n, 584, 606, 'never seen someone', 1150); O = cap(O, n, 612, 637, 'pull off a deal like you.', 1150); O = cap(O, n, 641, 661, 'Look for 2 things.', 420, o=0)
    O = cap(O, n, 661, 684, '1', 980, x=860, size=64, face='claims', track=2., o=0); O = cap(O, n, 711, 732, 'outside of financial gain', 1376); O = cap(O, n, 738, 755, '2', 1150, size=64, face='claims', track=2., o=0)
    O = cap(O, n, 812, 830, 'only these types', 1424); O = cap(O, n, 812, 830, 'of people will accept', 1490); return cap(O, n, 846, 859, 'no money down', 1430, i=4, o=4)
def things(n, c):
    """letters that stand on the desk in front of him: 100% on its far edge, VENDOR FINANCE nearer"""
    if not 68 <= n < 135: return None
    def f(P_, te, tb):
        k = c['s'] / .66; P_ = Y.block(P_, '100%', 'claim', 118 * k, 540, te + 1, lerp(0., .95, sm(n, 96, 103))); return Y.block(P_, 'VENDOR FINANCE', 'claims', 46 * k, 540, te + 74 * k, lerp(0., .95, sm(n, 109, 115)), track=2., side=2.)
    return f
# ---------------------------------------------------------------- pictures of the 3D bench
def pic_(a): a = a[..., :3]; return a.astype(np.float32) / (65535. if a.dtype == np.uint16 else 255.)
def hero(n, name):
    for d in (('hero4k', 'hero') if Q > 1 else ('hero', 'hero4k')):
        for e in ('.png', '.jpg'):
            p = f'{LF}/{d}/{name}/{n:05d}{e}'
            if os.path.exists(p): a = pic_(cv2.imread(p, -1)); return a if a.shape[0] == OH else cv2.resize(a, (OW, OH), interpolation=cv2.INTER_AREA if a.shape[0] > OH else cv2.INTER_LANCZOS4)
    q = np.full((H, W, 3), 26, np.uint8); [cv2.putText(q, t, (110, 960 + 90 * i), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (120, 120, 120), 3, cv2.LINE_AA) for i, t in enumerate((name.upper() + '  (3D)', f'frame {n}'))]; return cv2.resize(pic_(q), (OW, OH))
# ---------------------------------------------------------------- frames
def frame(n, w=True):
    n = int(n); i, a, b, kind, o = shot(n)
    if kind == 'dive': import study_line; O = Y.tone(study_line.dive(n))
    elif kind == 'hero': O = np.clip(hero(n, o['name']).copy(), 0, 1)
    else:
        c = camera(n); st = state(n); tw = tower(n, c, o, st) if 'tower' in o or 620 <= n < 638 else None; R = Y.room(st, c, tw); h, px, cs = him(n); (Fg, al, of) = h; cl = st['X'] < .02
        P_ = Y.stage(R, (Fg, al, (px * cs - of[0], 2160 * cs - of[1])), c, c['te'], c['px'], c['foot'] + 6, c['s'], cs, st, c['face'], expose(n), contact=.12 if cl else .20, wrap=.10, letters=things(n, c)); O = Y.tone(P_)
    return S.finish(captions(O, n) if w else O, n)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'still': k = float(os.environ.get('K', 1)); I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]))
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = []
        for x in np.linspace(a, b, c).round().astype(int): i = cv2.resize(frame(x), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(x), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
