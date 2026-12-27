"""The reel "impossible" as an aristocratic secret-agent film, ALREADY ON THE DESK (treat/pro5.txt, spec_edit.txt, bible.txt): one desk, one lamp, one night. Cut and voice are those of pro2_cut.py. Room, desk and letters: ../lab/study.py; paper shots: pictures of ../lab/contract3d.py; the old look stays in r_pro2_impossible.py.
    python3 r_pro5_impossible.py still OUT.jpg N [N ...]      frames (K=.5 smaller)
    python3 r_pro5_impossible.py strip OUT.jpg N0 N1 COUNT COLS
    python3 r_pro5_impossible.py check ; part W/N (W from 0) ; join OUT.mp4 ; small MASTER.mp4 OUT.mp4
    python3 r_pro5_impossible.py ranges W/N 36-134,182-296 ;    draft W/N ; draftjoin OUT.mp4      silent, a quarter of the size, frame numbers in the corner
OUT=2 for 4K; LOOSE=1 takes what is there."""
import json, functools, glob, os, sys, subprocess as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab']; os.environ.setdefault('ROOM', os.environ['LF'] + '/tmp/club'); os.makedirs(os.environ['ROOM'], exist_ok=True)
import cv2, numpy as np, pro2_cut as P, studio as S, studio_deep as Z, study as Y, study_page as G_, neon as N, studio_cut as C, studio_tower as TW, grade as GR, club_aura as A
from scipy.ndimage import gaussian_filter1d
F = P.F; LF = os.environ['LF']; W, H = 1080, 1920; Q = S.Q; OW, OH = W * Q, H * Q; NF = 972; WIDE = .625; lerp = N.lerp; hx = Y.hx; LOOSE = bool(os.environ.get('LOOSE')) or Q == 1; EXPO = float(os.environ.get('EXPO', 1.))
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * u * (u * (6 * u - 15) + 10)
# ---------------------------------------------------------------- pictures: (from, kind, dict)
# him: s = size from -> to, edge = the far edge of the desk, hide = how far he sits behind it (closes the jumps in the take), px = his place, tx = metres the camera stands to the side, travel = frames in which size and place change
SHOT = [(0, 'hero', dict(name='stamp')),
    (36, 'him', dict(s=(.795, .83), low=1850, cover=(446, 440), dy=(235, 240), closed=True)),
    (68, 'him', dict(s=(.62, .66), edge=(1407, 1455), hide=(6, 0, 96), travel=(97, 119))),
    (135, 'hero', dict(name='counter')),
    (182, 'him', dict(s=.66, edge=1455)),
    (205, 'him', dict(s=(.60, .66), edge=1600, px=(585, 520), tx=(.126, -.102), travel=(205, 228))),
    (279, 'him', dict(s=.60, edge=1560, closed=True)),
    (297, 'hero', dict(name='line')),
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
    return dict(s=s, px=px, tx=tx, tz=tz, te=te, foot=foot, face=(px, fy), dx=px - 540, dy=lerp(*pair(o.get('dy', 0.)), u))
# ---------------------------------------------------------------- light: what is on, frame by frame
REST = .460
def storeys(n):
    """light of the library's shelves, a quarter of the normal, board after board: the lower storey from 585, the one above the gallery from 601 -> factor for every line of the layer of club_aura.py"""
    h = A.exr('hall_strip', A.GAIN['blur']).shape[0]; z = 1.05 + (960 - ((np.arange(h, dtype=np.float32) + .5) / h * A.FH - 120)) / A.PXM * A.YE; low = np.floor((z - .10) / .355) - 3; up_ = np.floor((z - 3.10) / .355); k = np.where(z < 3.0, 584 + 2.5 * np.clip(low, 0, 4), 601 + 2.5 * np.clip(up_, 0, 3)); u = np.clip((n - k) / 9, 0, 1); return (.25 * u * u * (3 - 2 * u)).astype(np.float32)[:, None, None]
def state(n):
    st = dict(X=REST, strip=1., city=1., win=1., lamp=1., soft=1., wall=1., fill=.10)
    if n < 68: r = 1. + .12 * [.15, .45, .75, .93, 1.][min(4, max(0, int(n) - 50))] * (n >= 50); st.update(X=.003, lamp=0., red=r, fill=.012, soft=0., show_lamp=0., mirror=.8, streak=.3)
    elif n < 135:
        g = lambda t: .003 + (REST - .003) * sm(t, 68, 88); st.update(X=g(n), dX=g(n + .5) - g(n - .5))
    elif 182 <= n < 205: st['city'] = lerp(1., 1.6, sm(n, 190, 196)); st['lamp'] = lerp(1., .55, sm(n, 190, 196))
    elif 205 <= n < 279:
        g = lambda t: .003 + (REST - .003) * sm(251 - t, 0, 20); st.update(X=g(n), dX=g(n + .5) - g(n - .5), done=sm(n, 229, 234), off=-Y.seat(2.6, camera(251))[1])                              # the joint of the wall lands in the middle of this picture
    elif 279 <= n < 297: q = sm(n, 279, 287); st.update(X=.003, wall=lerp(1., .55, q), lamp=lerp(1., .22, q), done=lerp(1., .12, q))
    elif 381 <= n < 395: st.update(city=.25, lamp=.7)
    elif 395 <= n < 476: st.update(X=.60, strip=.4, city=.25, lamp=.5)
    elif 519 <= n < 545: q = 1 - sm(n, 527, 541); st.update(strip=.04 + .36 * q, city=.25 * (.12 + .88 * q), lamp=.35 * q, soft=.15 + .6 * q, fill=.02 + .06 * q)
    elif 545 <= n < 638: q = sm(n, 545, 553); st.update(strip=storeys(n) if n >= 584 else 0., city=.02, lamp=q, soft=.12, fill=.012 + .05 * q)                              # the library wakes up behind him while the praise lands, the window at 620 is the last
    elif 661 <= n < 684: st.update(X=.60)
    if 50 <= n < 80: st['scam'] = [.15, .45, .75, .93, 1.][min(4, int(n) - 50)]
    if n < 68: k = 2.6 / (2.6 - camera(n)['tz']) / (2.6 / (2.6 - camera(58)['tz'])); st['scam_at'] = (150 * k, 760 + (514 - 760) * k)
    else: st['scam_at'] = (112., 338.)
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
def one(n, c):
    """the single window at 620: a round disc of the same lens as the town's lights (club_aura.paint), a little bigger and warmer"""
    k, sx, sy = Y.seat(95., c); x, y, r_ = 540 + (948 - 540) * k + sx, 760 + (486 - 760) * k + sy, 14.5 * k; P_ = np.zeros((OH, OW, 3), np.float32); v = min(1., max(0., (n - 619) / 7.)); v = v * v * (3 - 2 * v); m = int((r_ + 5) * Q); X, Yy = int(x * Q), int(y * Q); yy, xx = np.mgrid[Yy - m:Yy + m, X - m:X + m].astype(np.float32); e = np.hypot(xx + .5 - x * Q, yy + .5 - y * Q) / Q; a = np.clip((r_ - e) / (3.2 * k) + .5, 0, 1) ** 1.2 * (.86 + .14 * (e / r_) ** 2); y0, y1, x0, x1 = max(0, Yy - m), min(OH, Yy + m), max(0, X - m), min(OW, X + m); P_[y0:y1, x0:x1] = (a[..., None] * ONE * (v * np.float32((v ** .7, v ** .28, 1.))))[y0 - Yy + m:y1 - Yy + m, x0 - X + m:x1 - X + m]; return P_, np.zeros((OH, OW), np.float32)
ONE = hx('#F2AE6C') * 1.05
def tower(n, c, o, st):
    if n >= 545: return one(n, c)
    P_, A = TW.tower(windows(n), dict(tz=c['tz'], tx=c['tx'], dx=c['dx']), off=o.get('tower', o.get('one', 0.)), city=st['city'] * (.9 if n < 545 else .3), gain=1.45 if n < 545 else 1.7); return P_, A
# ---------------------------------------------------------------- him
from r_pro_impossible import nape
TRIM = {847: [(1840, 860), (1899, 860), (1890, 899), (1886, 921), (1886, 958), (1881, 979), (1874, 1002), (1866, 1022), (1862, 1032), (1840, 1020)], 848: [(1860, 830), (1917, 830), (1915, 851), (1908, 864), (1905, 882), (1903, 911), (1904, 932), (1900, 945), (1896, 963), (1897, 982), (1901, 996), (1893, 1007), (1879, 1017), (1860, 1010)], 856: [(1800, 750), (1866, 750), (1860, 776), (1852, 792), (1847, 803), (1842, 825), (1839, 841), (1835, 858), (1829, 883), (1823, 899), (1819, 917), (1816, 922), (1800, 915)], 857: [(1795, 860), (1848, 860), (1842, 884), (1834, 907), (1829, 920), (1824, 935), (1811, 942), (1807, 947), (1795, 940)]}      # frame of the take -> corners in the cut-out: door frame of the real room that was left beside his finger
def trim(a, f):
    if f not in TRIM: return a
    m = np.zeros(a.shape, np.uint8); cv2.fillPoly(m, [np.int32(TRIM[f])], 255); return a * (1 - cv2.GaussianBlur(m, (0, 0), .9).astype(np.float32) / 255)
def him(n):
    f = P.SRC[n]; q = f'{LF}/cut_full/{f:05d}'
    if os.path.exists(q + '.png'): Fg, a = cv2.imread(q + '.jpg'), cv2.imread(q + '.png', -1); return nape((Fg, trim(a.astype(np.float32) / 255, f), tuple(float(v) for v in np.load(q + '.npy'))), f, 1.), float(PX[n]), 1.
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
    O = cap(O, n, 36, 68, 'most who teach this say:', 262, o=0); O = cap(O, n, 80, 97, 'my first ever deal', 990)
    O = cap(O, n, 160, 181, 'cash, straight away', 1430); O = cap(O, n, 191, 205, 'HOW?', 1120, size=112, face='claim', track=0., o=0)
    O = cap(O, n, 263, 297, 'the deals most acquirers', 1112, o=0); O = cap(O, n, 263, 297, 'say are impossible', 1182, o=0); O = cap(O, n, 374, 393, 'my billionaire mentor', 1090)
    if 422 <= n < 474: O = Y.caption(O, Y.mask('30,', 'claim', 104, 550, 1350, align='l'), on(n, 422, 474)); O = Y.caption(O, Y.mask('40', 'claim', 104, 831, 1350, align='l'), on(n, 431, 474)); O = cap(O, n, 441, 474, 'years in corporate finance', 1470)
    O = cap(O, n, 478, 493, 'Look closely.', 1430); O = empty(O, n, 521, 573, 'his answer')
    if 546 <= n < 573: O = Y.caption(O, Y.soaked(Y.mask('amazing.', 'written', 95.8, 540, 1156), min(1., (n - 545) / 6)), 1.)
    O = cap(O, n, 584, 606, 'never seen someone', 1150); O = cap(O, n, 612, 637, 'pull off a deal like you.', 1150); O = cap(O, n, 641, 661, 'Look for 2 things.', 420, o=0)
    O = cap(O, n, 661, 684, '1', 1376, x=600, size=64, face='claims', track=2., o=0); O = cap(O, n, 711, 732, 'outside of financial gain', 1376); O = cap(O, n, 738, 755, '2', 1150, size=64, face='claims', track=2., o=0)
    O = cap(O, n, 812, 830, 'only these types', 1424); O = cap(O, n, 812, 830, 'of people will accept', 1490); return cap(O, n, 846, 859, 'no money down', 1430, i=4, o=4)
def things(n, c):
    """letters that stand on the desk in front of him: 100% on its far edge, VENDOR FINANCE nearer"""
    if not 68 <= n < 135: return None
    def f(P_, te, tb):
        k = c['s'] / .66; big = 46 * Y.width('VENDOR FINANCE', 'claims', 100, 2.) / Y.width('100%', 'claim', 100); P_ = Y.block(P_, '100%', 'claim', big * k, 540, te + 1, lerp(0., 1., sm(n, 96, 103))); return Y.block(P_, 'VENDOR FINANCE', 'claims', 46 * k, 540, te + 76 * k, lerp(0., 1., sm(n, 109, 115)), track=2., side=2.)
    return f
# ---------------------------------------------------------------- pictures of the 3D bench, or a stand-in
def pic_(a): a = a[..., :3]; return a.astype(np.float32) / (65535. if a.dtype == np.uint16 else 255.)
def pic_no(n, name):
    """which picture of a shot stands at frame n"""
    if name == 'stamp': return min(n, 26)
    if name == 'counter': return min(n, 178)
    if name == 'turn': return min(374, max(344, n))
    if name == 'schedule': return 755
    if name == 'verso': return 638
    if name == 'finale': return 805 if n < 819 else min(n, 900)
    return n
NEW = LF + '/tmp/pro5_ready.txt'                                        # names of the shots whose pictures already have the new look, one a line: the old look used the same names
def ready(name): return os.path.exists(NEW) and name in open(NEW).read().split()
FOLDERS = {'shop': ('shop_door', 'shop'), 'shop_model': ('shop_model', 'shop_table')}
def real_path(name, k):
    """pictures come from hero4k alone, at every size: in hero there are still frames of the old look"""
    if name == 'shop_model': k = 690
    return next((p for f in FOLDERS.get(name, (name,)) for e in ('.png', '.jpg') for p in (f'{LF}/hero4k/{f}/{k:05d}{e}',) if os.path.exists(p)), None) if ready(name) else None
def real(name, k):
    """a finished picture, display -> linear, or None"""
    if not ready(name): return None
    p = real_path(name, k)
    if p: a = pic_(cv2.imread(p, -1)); return S.lin(np.clip(a if a.shape[0] == OH else cv2.resize(a, (OW, OH), interpolation=cv2.INTER_AREA if a.shape[0] > OH else cv2.INTER_LANCZOS4), 0, 1))
    return None
APPROVED = {'counter': ((174, 178, 'counter'),), 'shop': ((684, 732, 'door'),), 'stamp': ((0, 1, 'still_0000'), (22, 26, 'still_0024')), 'turn': ((344, 345, 'extra_turn_344'),), 'verso': ((638, 638, 'extra_back_640'),), 'finale': ((805, 818, 'still_0805'), (864, 878, 'still_0872'), (893, 900, 'still_0900')), 'last': ((1, 2, 'still_0910_last'),), 'front': ((476, 518, 'still_0476_front'),), 'held': ((476, 518, 'still_0510_held'),)}
@functools.lru_cache(3)
def approved_(f): a = cv2.imread(f'{LF}/tmp/c3d/b/report/{f}.jpg'); return None if a is None else S.lin(cv2.resize(a, (OW, OH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255)
def approved(name, k):
    """for drafts only: the approved test picture next to frame k, moved with the camera; None if there is none near. `check` does not count it"""
    for a, b, f in APPROVED.get(name, ()) if Q == 1 or LOOSE else ():
        if a <= k <= b and name in ('counter', 'shop'):
            d = LF + '/tmp/keep5/'                                      # copies of the approved tests of figures3d.py
            if not os.path.exists(d + 'door_one.png'): return None
            if name == 'shop': z = 1 + .015 * sm(k, 684, 722); g = 1 - sm(k, 712, 721); P_ = [cv2.warpAffine(S.lin(pic_(cv2.imread(d + q, -1))), np.float32([[v * OW / 648, 0, OW / 2 * (1 - v)], [0, v * OW / 648, OH * .56 * (1 - v)]]), (OW, OH), flags=cv2.INTER_CUBIC) for q, v in (('door_one.png', z / 1.015), ('door_lit.png', z))]; return np.clip(P_[0] * (1 - g) + P_[1] * g, 0, 1)
            import figures3d as F3; x = np.maximum(F3.load_exr(d + 'counter178.exr')[..., :3], 0); x = F3.look(x * F3.desk_fade('counter', 178, *x.shape[:2])); return S.lin(np.clip(cv2.resize(np.float32(x)[..., ::-1], (OW, OH), interpolation=cv2.INTER_CUBIC), 0, 1))
        if a <= k <= b:
            P_ = approved_(f); at = int(f.split('_')[1]) if f.startswith('still') else k
            if P_ is None or name not in ('stamp', 'finale') or at == k: return P_
            M = G_.homo(name, float(k)) @ np.linalg.inv(G_.homo(name, float(at))); D_ = np.diag((Q, Q, 1.)); return cv2.warpPerspective(P_, D_ @ M @ np.linalg.inv(D_), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return None
def label(P_, t): O = S.enc(np.clip(P_, 0, 1)); q = (O * 255).astype(np.uint8).copy(); cv2.putText(q, 'stand-in: ' + t, (40 * Q, 1890 * Q), cv2.FONT_HERSHEY_SIMPLEX, .8 * Q, (110, 110, 110), 2 * Q, cv2.LINE_AA); return S.lin(q.astype(np.float32) / 255)
ROWS = (156., 169., 182., 195., 208.); PAID = (762, 772, 782, 792)
def pool(n):
    """the light on the schedule: one row high, straight edges, it glides at one speed from the first row (762) to the empty fifth (802); at 798 to 804 the others sink"""
    yc = 150.5 + 13 * (n - 762) / 10 if n < 802 else 150.5 + 52; rest = lerp(.17, .05, sm(n, 797, 803)); return lambda X, Yy: rest * G_.band(Yy, X, 128, 216, 12.) + (.98 - rest) * G_.band(Yy, X, yc - 6.5, yc + 7.5, 2.6)
def shopfront(n):
    """at the door of the shop: the floor goes dark, one window upstairs stays"""
    a = cv2.imread(f'{LF}/hero/shop/00704.jpg'); a = S.lin(cv2.resize(a, (OW, OH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255); l = (a @ S.LUM)[..., None]; g = np.clip((a[..., 1:2] - np.maximum(a[..., 2:], a[..., :1])) / (l + 1e-3) * 4, 0, 1); a = a * (1 - g) + l * g * .5; y, x = Y.grid(4); k = sm(n, 713, 721); low = Y.sm((y - 760) / 60); up_ = Y.sm((760 - y) / 60); right = Y.sm((x - 560) / 30); m = 1 - k * (.97 * low + .985 * up_ * right); z = 1 + .015 * sm(n, 684, 721); a = a * Y.up(m.astype(np.float32))[..., None] * .9; return cv2.warpAffine(a, np.float32([[z, 0, OW / 2 * (1 - z)], [0, z, OH * .6 * (1 - z)]]), (OW, OH), flags=cv2.INTER_LINEAR)
def counter(n):
    """six wheels that stop on a black bar"""
    P_ = np.zeros((OH, OW, 3), np.float32) + Y.hx('#0A0706'); x0 = 540 - 3.6 * 118; y, x = Y.grid(4); box = Y.sm((190 - np.abs(y - 860)) / 6) * Y.sm((500 - np.abs(x - 540)) / 6); P_ += Y.up(box.astype(np.float32))[..., None] * Y.hx('#4A4846') * (1.1 - .5 * np.linspace(0, 1, OW))[None, :, None]; P_ = P_ * (1 - Y.full(Y.mask('$', 'claims', 100, x0 - 20, 905, 2.))[..., None]) + Y.full(Y.mask('$', 'claims', 100, x0 - 20, 905, 2.))[..., None] * Y.hx('#EEEAE0') * .8
    for i, t in enumerate((140, 144, 150, 159, 166, 174)):
        c = x0 + 100 + i * 118 + (34 if i > 2 else 0); w = np.zeros((OH, OW), np.float32); w[int(790 * Q):int(930 * Q), int((c - 48) * Q):int((c + 48) * Q)] = 1; P_ = P_ * (1 - w[..., None]) + w[..., None] * Y.hx('#E8E2D4') * .75
        if n >= t: P_[int(822 * Q):int(898 * Q), int((c - 40) * Q):int((c + 40) * Q)] *= .02
        else: b = np.zeros((OH, OW), np.float32); b[int(790 * Q):int(930 * Q), int((c - 30) * Q):int((c + 30) * Q)] = .5; P_ = P_ * (1 - b[..., None])
    m = Y.full(Y.mask(',', 'claims', 100, x0 + 100 + 2.5 * 118 + 17, 905)); return P_ * (1 - m[..., None]) + m[..., None] * Y.hx('#EEEAE0') * .8
def turn(n):
    """the contract turns to the other side of the desk; there an empty chair, then the lens finds it"""
    t = float(min(366, max(344, n))); P_ = np.zeros((OH, OW, 3), np.float32); y = ((np.arange(OH, dtype=np.float32) + .5) / Q)[:, None, None]; M = G_.C.camera(dict(cam=dict(aim=np.array((0, .45, -.04)), el=22.2, az=6.4, d=1.163, roll=0.), lens=40), W, H); f = lambda q: (lambda w: (w[:2] / w[2]).T)(M @ np.c_[np.array(q, float), np.ones(len(q))].T); foc = sm(n, 366, 374)
    P_ += (Y.hx('#0D1524') * (1 - y / 1920) + Y.hx('#1B2C42') * (y / 1920)) * .8; c = np.zeros((H // 2, W // 2), np.float32); cv2.fillPoly(c, [np.int32(f([(-.26, 1.25, -.4), (-.26, 1.25, .08), (-.22, 1.25, .12), (.22, 1.25, .12), (.26, 1.25, .08), (.26, 1.25, -.4)]) / 2)], 1.); b = cv2.GaussianBlur(c, (0, 0), lerp(9., 2., foc)); e = np.clip(b - np.roll(b, 3, 1), 0, 1); P_ = P_ * (1 - Y.up(b)[..., None]) + Y.up(b)[..., None] * .003 + Y.up(e)[..., None] * Y.hx('#8FA6C8') * .5; d = np.zeros((H // 2, W // 2), np.float32); cv2.fillPoly(d, [np.int32(f([(-.9, .70, -.0036), (.9, .70, -.0036), (.9, -.5, -.0036), (-.9, -.5, -.0036)]) / 2)], 1.); d = Y.up(cv2.GaussianBlur(d, (0, 0), 1.5))[..., None]; P_ = P_ * (1 - d) + d * Y.hx('#1D120C') * .5; q = G_.sheet('turn', t, lambda X, Yy: .62 + 0 * X, stamp=1., desk=0.); a = G_.lay(np.ones((297, 210), np.float32), 1., 'turn', t); bl = lerp(0., 4., foc); 
    if bl > .5: q, a = cv2.GaussianBlur(q, (0, 0), bl * Q), cv2.GaussianBlur(a, (0, 0), bl * Q)
    return P_ * (1 - a[..., None]) + q * np.minimum(a, 1)[..., None]
def held(n):
    """held to the light: the front lamp sinks, one behind the sheet comes in from the left"""
    fr, q = 1 - sm(n, 480, 490), sm(n, 480, 492); X, Yy, _ = G_.coords('held', 480); P_ = G_.sheet('held', 480, lambda X, Yy: fr * G_.band(Yy, X, 118, 172, 6.), stamp=1., im=.72); lx = 20 + 85 * q; e = np.exp(-(((X - lx) / 46) ** 2 + ((Yy - 147) / 34) ** 2)) * q; T_ = G_.sheet('held', 480, lambda X, Yy: 1. + 0 * X, stamp=1., im=.62); return P_ + T_ * Y.up(e.astype(np.float32))[..., None] * np.float32((.62, .80, .92)) * (1 + .10 * Y.up(Y.field(H // 4, W // 4, 9, 9, 4)))[..., None]
def paper(n, name):
    """the linear picture of a paper shot with everything the edit writes on it"""
    P_ = real(name, pic_no(n, name)); st = P_ is None; T_ = approved(name, pic_no(n, name)) if st and name != 'held' else None
    if T_ is not None and name in ('stamp', 'turn', 'verso', 'counter', 'shop'): return label(T_.copy(), 'approved still, ' + name)
    if name == 'stamp' and st: t = float(min(n, 26)); u = sm(n, 3, 11); P_ = G_.block(G_.sheet('stamp', t, lambda X, Yy: .98 * G_.band(Yy, X, lerp(81, 66, u), lerp(121, 190, u), 5.), stamp=float(n >= 12)), t)
    elif name == 'line' and st: import study_line; return S.lin(np.clip(Y.tone(study_line.dive(n)), 0, 1))                 # the older, painted dive
    elif name == 'counter' and st: P_ = counter(n)
    elif name == 'turn' and st: P_ = turn(n)
    elif name == 'held' and st:
        a, b = approved('front', n), approved('held', n); P_ = held(n) if a is None or b is None else a * (1 - sm(n, 480, 490)) + b * sm(n, 480, 492)
    elif name == 'shop' and st: P_ = shopfront(n)
    elif name == 'verso' and st: P_ = G_.sheet('verso', 640, lambda X, Yy: .98 * G_.band(Yy, X, 104, 200, 5.), 'print_verso')
    elif name == 'schedule':
        if st and T_ is None: P_ = G_.sheet('schedule', 805, pool(n), 'print_schedule')
        else: P_ = T_ if st else P_; X, Yy, _ = G_.coords('schedule', 805); P_ = P_ * Y.up(pool(n)(X, Yy).astype(np.float32))[..., None]
        for y_, t in zip(ROWS, PAID):
            if n >= t: P_ = G_.ink(P_, G_.word('PAID', 'claims', 'schedule', 805, 66., y_ - 2.7, 6.4, track=2., p=min(1., (n - t + 1) / 3), align='l', seed=int(y_), by='page'), G_.BLUEBLACK, .97 if n > t else .7)
    elif name == 'finale': P_, st = finale(n, P_, T_)
    return label(P_, name + (', approved still' if T_ is not None or name == 'held' else '')) if st else P_
def finale(n, P_, T_=None):
    """pen, ink that goes back, the last picture and the words on it, the shadow, the clean page"""
    if n >= 964:
        q = real('loop', n); return (q, False) if q is not None else (G_.block(G_.sheet('loop', float(n), lambda X, Yy: .98 * sm(n, 966, 972) * G_.band(Yy, X, 81, 121, 5.)), n - 972.), True)
    k = pic_no(n, 'finale'); st = P_ is None; near = st and T_ is not None; P_ = T_.copy() if near else P_; a, b = sm(k, 847, 862), sm(k, 887, 899); p = sm(n, 900, 907)
    if st and not near:
        B1 = lambda X, Yy: G_.band(Yy, X, 171 - 50 * a - 6 * b, 221 - 48 * a + 92 * b, 6.); B2 = lambda X, Yy: G_.band(Yy, X, 221, 274, 4.); P_ = G_.sheet('finale', float(k), (lambda X, Yy: .95 * B1(X, Yy)) if n < 900 else (lambda X, Yy: .95 * np.maximum(B1(X, Yy) * np.where(Yy < 222, 1 - .65 * p, 1 - p), B2(X, Yy) * p)), stamp=1., im=.62 * (1 - sm(k, 864, 880)), sign=max(0., (k - 832) / 24), fill=32 + 130 * sm(k, 887, 899), dry=sm(n, 901, 910)); P_ = G_.pen(P_, 'finale', k, 1.) if k < 862 else P_
    elif n >= 900:
        w1, w2 = real('last', 1), real('last', 2); w1 = approved_('still_0910_last') if near else w1
        if w1 is not None: q = sm(n, 901, 910); w = w1 if w2 is None else w1 * (1 - q) + w2 * q; P_ = P_ * (1 - .65 * p) + w * p
    if n < 819: X, Yy, _ = G_.coords('finale', 805); g = pool(804)(X, Yy); P_ = P_ * Y.up((g + (1 - g) * sm(n, 806, 819)).astype(np.float32))[..., None]                     # match cut: the strip of light of the empty row stays on the vendor's line, then it opens
    if n >= 900:
        sink = 1 - sm(n, 954, 960); P_ = P_ * (1 - .8 * p * Y.sm(((np.arange(OH, dtype=np.float32) + .5) / Q - 1402) / 46))[:, None, None]                    # where the captions stand the foot of the page goes to rest, its small print does not run through them
        if sink > 0: P_ = G_.ink(P_, G_.word('Comment', 'claims', 'finale', 900, 540, 1145, 50, track=2., p=(n - 899) / 5), G_.BLACK, .97 * sink)
        if n >= 902: P_ = G_.ink(P_, G_.word('OWNER', 'claim', 'finale', 900, 540, 1312, 127, p=(n - 901) / 7, seed=8), G_.WGREEN, .97)
    return P_, st
def shadow(n):
    """the shadow of the falling stamp, from above over paper and letters alike -> what is left of the light"""
    u = (n - 953) / 10; y = -150 + 2200 * u ** 1.7; w = lerp(60., 220., u); Yy, X = np.ogrid[0:OH, 0:OW]; d = ((Yy + .5) / Q - (y - .07 * ((X + .5) / Q - 540))) / w + .5; return Y.sm(d.astype(np.float32))
def model(P_, n, te, tb):
    """the shop as a small unlit model on the desk, with its mirror image: layer of figures3d.py (premultiplied, display), made for a desk edge at y 1407"""
    q = real_path('shop_model', 690) or f'{LF}/tmp/keep5/00690.png'; f = lambda p: cv2.imread(p, -1).astype(np.float32) / 65535.; a = f(q); al = a[..., 3:]; c = np.concatenate([S.lin(np.clip(a[..., :3] / np.maximum(al, 1e-3), 0, 1)) * al, al], -1); g = q.replace('.png', '_light.png'); k = camera(n)['s'] / .665; u = OW / a.shape[1]; M = np.float32([[k * u, 0, 858 * (1 - k) * Q], [0, k * u, (te - 1407 * k) * Q]]); w = lambda i: cv2.warpAffine(i, M, (OW, OH), flags=cv2.INTER_LINEAR if u * k <= 1.01 else cv2.INTER_CUBIC); c = w(c); P_ = P_ * (1 - np.clip(c[..., 3:], 0, 1)) + np.maximum(c[..., :3], 0); return P_ + S.lin(np.clip(w(f(g)), 0, 1)) if os.path.exists(g) else P_
def glide(n, a, b, i=0, o=0):
    """0 -> 1 from a to b at one speed, i frames to start, o frames to stop"""
    t = min(max(n - a, 0.), b - a); L = b - a; v = L - i / 2 - o / 2; q = t * t / (2 * i) if i and t < i else t - i / 2; return float((q if not o or t < L - o else v - (L - t) ** 2 / (2 * o)) / v)
def push(P_, n):
    """the lens comes a little closer to papers that lie still, about one per cent a second; the words on them go with it, captions stay. The shop has 1.5 % of its own (figures3d.door), here it gets 3"""
    if 317 <= n < 342: z, cy = 1 + .012 * glide(n, 316, 342, 8), 900.
    elif 476 <= n < 519: z, cy = 1 + .015 * glide(n, 476, 519), 880.
    elif 638 <= n < 661: z, cy = 1 + .010 * glide(n, 638, 661), 880.
    elif 684 <= n < 733: z, cy = (1 + .030 * glide(n, 684, 716, 0, 7)) / (1 + .015 * sm(n, 684, 722)), 1075.
    elif 908 <= n < 964: z, cy = 1 + .014 * glide(n, 908, 956, 8, 6), 1250.
    else: return P_
    return P_ if z == 1 else np.maximum(cv2.warpAffine(P_, np.float32([[z, 0, (1 - z) * (540 * Q - .5)], [0, z, (1 - z) * (cy * Q - .5)]]), (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0)
# ---------------------------------------------------------------- frames
def written(O, n, a, b, no, text):
    """a line that is there, its number before it; the words soak in on it: a = first frame, b = first frame without it"""
    q = on(n, a, b, 0, 5)
    if not q: return O
    s = N.Sheet((240, 1390, 840, 1410)); s.cv.drawRect(N.skia.Rect.MakeLTRB(250, 1398.5, 830, 1401.5), N.paint((255, 255, 255), 1.)); O = Y.caption(O, (s.pix()[..., 3], s.y0 * Q, s.x0 * Q), q); O = Y.caption(O, Y.mask(no, 'text', 46, 250, 1376, align='l'), q); return Y.caption(O, Y.soaked(Y.mask(text, 'written', 52.3, 306, 1376, align='l'), min(1., (n - a + 1) / 7)), q)
def frame(n, w=True):
    n = int(n); i, a, b, kind, o = shot(n)
    if kind == 'hero': O = S.enc(np.clip(push(paper(n, o['name']), n), 0, 1))
    else:
        c = camera(n); st = state(n); tw = tower(n, c, o, st) if 'tower' in o or 620 <= n < 638 else None; move = camera(max(a, n - .25)), camera(min(b - .01, n + .25)); R = A.room(st, c, n, tw, move, expose(n)); h, px, cs = him(n); (Fg, al, of) = h; cl = st['X'] < .02
        lt = (lambda P_, te, tb: model(P_, n, te, tb)) if 661 <= n < 684 else things(n, c); P_ = Y.stage(R, (Fg, al, (px * cs - of[0], 2160 * cs - of[1])), c, c['te'], c['px'], c['foot'] + 6, c['s'], cs, st, c['face'], expose(n), contact=.12 if cl else .20, wrap=.10, letters=lt); O = Y.tone(A.front(P_, st, c, n, move))
    if not os.environ.get('NOGRADE'): O = GR.grade(O.astype(np.float32), n)                                    # the print: before the captions, they stay clean (../lab/grade.md)
    if w: O = captions(O, n); O = written(O, n, 684, 709, '1', 'motivated to sell'); O = written(O, n, 755, 798, '2', 'money over time'); g = 1 - sm(n, 954, 960) if n > 954 else 1.
    if w and 905 <= n < 960: O = Y.caption(O, Y.mask('to implement', 'caption', 47, 540, 1430, 1.4), on(n, 905, 961, 5, 0) * g); O = Y.caption(O, Y.mask('my acquisitions system', 'caption', 47, 540, 1494, 1.4), on(n, 905, 961, 5, 0) * g)
    if 954 <= n < 964: O = S.enc(S.lin(np.clip(O, 0, 1)) * shadow(n)[..., None])
    return S.finish(O, n) if os.environ.get('NOGRADE') else S.finish(O, n, 0.)                                 # the grain is in the grade
# ---------------------------------------------------------------- what is missing, pieces, joining
def missing():
    cut, pics = [], {}
    for n in range(NF):
        kind, o = shot(n)[3:5]
        if kind == 'him' and not all(os.path.exists(f'{LF}/cut_full/{P.SRC[n]:05d}{e}') for e in ('.png', '.jpg', '.npy')): cut.append(n)
        if kind == 'hero':
            nm, k = ('loop', n) if n >= 964 else (o['name'], pic_no(n, o['name']))
            if real_path(nm, k) is None: pics.setdefault(nm, set()).add(k)
    for k in (1, 2):
        if real_path('last', k) is None: pics.setdefault('last', set()).add(k)
    if real_path('shop_model', 690) is None: pics['shop_model'] = {690}
    return cut, pics
def check():
    c, p = missing(); c and print(f'MISSING {len(c)} full-size cut-outs: {c[:4]} ... {c[-1]}'); [print(f'MISSING {k}: {len(v)} pictures, {min(v)} to {max(v)}') for k, v in p.items()]; Y.bench() or print('MISSING the layers of the room, the painted stand-in is used'); f = f'{LF}/hero4k/finale/line.json'; e = max((abs(a - b) for k, v in json.load(open(f)).items() for a, b in zip(v, (*G_.at('finale', float(k), 32., G_.C.LINE2), *G_.at('finale', float(k), 162., G_.C.LINE2)))), default=0.) if os.path.exists(f) else 0.; e > 3 and print(f'WARNING the buyer line of the pictures and OWNER differ by {e:.1f} px'); return not c and not p and Y.bench() is not None and e <= 3
FOLDER = lambda: os.environ.get('DIR') or LF + ('/pro5' if Q == 1 else '/pro5k')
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
    v = d + '/v.wav'; e = {k: q for k, q in os.environ.items() if k != 'ROOM'}; sp.run([sys.executable, '-c', f'import sys; sys.path[:0] = [{HERE!r}, {HERE + "/../lab"!r}]; import r_pro2_impossible as R; assert R.NF == {NF}; R.voice({v!r})'], check=True, env=e)      # his words and the tone of the room are those of version 4
    r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i']); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', v, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{NF / F:.5f}', out], check=True)
def quarter(n): i = cv2.resize(frame(n), (270, 480), interpolation=cv2.INTER_AREA); np.save(f'{LF}/tmp/draft5/{n:05d}.npy', i); cv2.putText(i, str(n), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); return i
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'still': k = float(os.environ.get('K', 1)); I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]))
    elif m == 'check': sys.exit(0 if check() else 1)
    elif m == 'part':
        if Q > 1 and not os.environ.get('LOOSE') and not check(): sys.exit('STOP: the 4K master would be incomplete, nothing rendered. LOOSE=1 renders all the same, for tests only.')
        pieces(*map(int, sys.argv[2].split('/')), FOLDER(), 48, (OW, OH), frame, 16)
    elif m == 'join': glue(FOLDER(), 48, sys.argv[2], True)
    elif m == 'draft': pieces(*map(int, sys.argv[2].split('/')), LF + '/tmp/draft5', 27, (270, 480), quarter, 18)
    elif m == 'ranges': [quarter(n) for q in sys.argv[3].split(',') for n in range(int(q.split('-')[0]), int(q.split('-')[1]) + 1)[int(sys.argv[2].split('/')[0])::int(sys.argv[2].split('/')[1])]]      # ranges W/N 36-134,182-296: only these frames of the draft, as arrays
    elif m == 'draftjoin': glue(LF + '/tmp/draft5', 27, sys.argv[2], False)
    elif m == 'small': sp.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[2], '-vf', 'scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-profile:v', 'high', '-preset', 'slow', '-threads', '2', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'copy', '-movflags', '+faststart', sys.argv[3]], check=True)
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = []
        for x in np.linspace(a, b, c).round().astype(int): i = cv2.resize(frame(x), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, str(x), (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
