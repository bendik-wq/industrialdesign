"""The reel "nervous": a glass of water that trembles on his desk at night. It stands before the empty chair of the other one; then the lens goes through the glass and it is he who sits in that chair. At the end the rings run back into the middle and the lamp stands whole in the water. Glass ../lab/water_glass.py (traced over the finished picture), room ../lab/club_aura.py, desk ../lab/study.py, grade ../lab/grade.py.
    python3 r_nervous.py still OUT.jpg N [N ...]   frames (K=.5 smaller) ;  strip OUT.jpg N0 N1 COUNT COLS
    python3 r_nervous.py frames                    frames of the take that are needed ;  cut W/N A-B ...
    python3 r_nervous.py map ; check ; part W/N ; join OUT.mp4 ; draft W/N ; draftjoin OUT.mp4 ; voice OUT.wav
LOOSE=1: missing cut-outs come from the small copy of the take."""
import functools, json, math, os, subprocess as sp, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab', HERE + '/../longform']; LF = os.environ['LF']; HOUSE = os.environ.get('HOUSE', os.path.dirname(LF) + '/pro_impossible/tmp')
for k, v in (('ROOM', '/club'), ('CLUB', '/club'), ('AURA', '/aura')): os.environ.setdefault(k, HOUSE + v)
os.environ.setdefault('ISNET', HOUSE + '/net/models_medium.onnx')
import cv2, numpy as np, studio as S, study as Y, neon as N, studio_cut as C, grade as GR, club_aura as A, water_glass as WG, bare_wall as BW
from scipy.ndimage import gaussian_filter1d
cv2.setNumThreads(1); F = 24000 / 1001; Q = S.Q; W, H = 1080, 1920; OW, OH = W * Q, H * Q; lerp = N.lerp; LOOSE = bool(os.environ.get('LOOSE')); bgr = S.bgr; hx = Y.hx
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u ** 3 * (u * (6 * u - 15) + 10)
# ---------------------------------------------------------------- the cut, in frames of clean.mp4; edges read on the spectrogram
FR = [(43, 143), (171, 302), (405, 460), (581, 646), (708, 734), (752, 924), (958, 1036), (1063, 1085), (1126, 1160), (1172, 1264), (17, 43)]
# most of the people .. less than you | bankers .. talking about | all the stuff .. now | most of the stuff .. never happens | I'm saying that | from someone .. no network | so I know .. inadequate | I was inadequate | but you just have to | trick .. meant to be | he looks down at the glass and says nothing: the frames before the first one
AT = np.cumsum([0] + [b - a for a, b in FR]).tolist(); NF = AT[-1]; SRC = [f for a, b in FR for f in range(a, b)]; P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11 = AT[:11]
CHAIR = P1 + 33; MACRO = P2 + 68; PASS = (P6 + 8, P6 + 48); MID = (PASS[0] + PASS[1]) // 2; NOTHING, FRIENDS, NETWORK = P6 + 119, P6 + 136, P6 + 151; SMALL_ = P7 + 45; BACK = P10 + 27; END = P11
# ---------------------------------------------------------------- shots. s = his size, te = far edge of the desk, px = his place, glass = view
SHOT = [(0, dict(name='open', s=(.56, .565), te=965, px=545, glass='top')),
    (CHAIR, dict(name='chair', s=(.56, .575), te=965, glass='top', him=0, turn=1)),
    (P2, dict(name='bankers', s=(.79, .82), te=1390, px=560)),
    (MACRO, dict(name='torn', glass='water', him=0)),
    (P3, dict(name='head', s=(.66, .67), te=1330, px=560)),
    (P4, dict(name='edge', glass='edge', him=0)),
    (P5, dict(name='pass', s=(.56, .56), te=965, px=(560, 640), glass='pass', turn=1)),
    (P7, dict(name='near', s=(.94, .98), te=1400, px=545)),
    (SMALL_, dict(name='small', s=(.37, .365), te=965, px=690, glass='top', turn=1)),
    (P9, dict(name='trick', s=(.79, .82), te=1390, px=500)),
    (BACK, dict(name='whole', glass='water', him=0)),
    (END, dict(name='end', s=(.555, .56), te=965, px=545, glass='top')), (NF, {})]
def shot(n): i = max(k for k, x in enumerate(SHOT[:-1]) if n >= x[0]); return SHOT[i][0], SHOT[i + 1][0], SHOT[i][1]
ROW = 2150; _fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[:, C.OVAL, 0], 1)
def pair(v): return v if isinstance(v, tuple) else (v, v)
def anchor(n):
    """the column of the take that stands at px: one for every stretch, so nothing swims"""
    a, b, o = shot(n)
    if o['name'] == 'pass': a, b = MID, P7
    if o['name'] in ('end', 'open'): return float(np.nanmean(PX[17:76]))
    return float(np.nanmean(PX[SRC[a:b]]))
def camera(n):
    a, b, o = shot(n); u = (n - a) / max(1, b - a); s0, s1 = pair(o.get('s', .56)); s = lerp(s0, s1, u); te = 960 + (o.get('te', 965) - 960) * (1 + 1.2 * (s / s0 - 1)); foot = te + (2160 - ROW) * s; px = float(lerp(*pair(o.get('px', 540)), u)); tx = 0.
    if o['name'] == 'pass': e = way(n); tx = .10 * (e - .5)
    return dict(s=s, px=px, tx=tx, tz=Y.HE * (1 - .625 / max(s, .55)) * .6, te=te, foot=foot, face=(px, foot - 1080 * s), dx=0., dy=0.)
def way(n):
    """0..1 round the glass: it creeps, it goes, it comes to rest"""
    return .10 * min(1., (n - P5) / (P7 - P5)) * 1. + .90 * ez(n, PASS[0], PASS[1])
# ---------------------------------------------------------------- light
def state(n):
    st = dict(X=.460, strip=1., city=1., win=1., lamp=1., soft=1., wall=1., fill=.10, mirror=.30); nm = shot(n)[2]['name']
    if nm == 'chair': st.update(strip=.65, city=.8, soft=1.3, lamp=1.25)
    if nm == 'pass': st.update(strip=lerp(.65, .9, sm(n, MID, MID + 20)) * (1 - .97 * sm(n, NOTHING - 6, NOTHING + 8)), city=lerp(.8, 1., sm(n, MID, MID + 20)) * (1 - .93 * sm(n, FRIENDS - 4, FRIENDS + 8)), soft=.9 * (1 - .85 * sm(n, FRIENDS - 4, FRIENDS + 8)), lamp=1 - .93 * sm(n, NETWORK - 2, NETWORK + 10)); st['win'] = st['city']
    if nm == 'near': st.update(strip=.10, city=.10, win=.05, soft=.2, lamp=.10)
    if nm == 'small': st.update(strip=.05, city=.12, win=.10, soft=.25, lamp=.30)
    if nm == 'trick': q = sm(n, P9, BACK); st.update(strip=lerp(.12, .8, q), city=lerp(.15, .8, q), win=lerp(.1, .8, q), soft=lerp(.3, .9, q), lamp=lerp(.2, 1., q))
    return st
def expose(n):
    nm = shot(n)[2]['name']; e = {'open': .88, 'bankers': .84, 'head': .80, 'near': .62, 'small': .46, 'trick': .84, 'end': .80}.get(nm, .78)
    if nm == 'pass': e = .80 * (1 - .16 * sm(n, NOTHING - 6, NOTHING + 8) - .14 * sm(n, FRIENDS - 4, FRIENDS + 8) - .10 * sm(n, NETWORK - 2, NETWORK + 10))
    if nm == 'trick': e = lerp(.64, .86, sm(n, P9, BACK))
    return e
# ---------------------------------------------------------------- the water
def still(n): return sm(n, BACK + 26, BACK + 50) if n < END else 1 - .0 * n
def surface(n):
    """rings: his own pulse, a little faster and higher where it is about fear. At the end time runs backwards in the water only"""
    a_, _, o_ = shot(n); nm = o_['name']; t = 1.02 + n / F
    if nm in ('open', 'chair'): return WG.rings(t, amp=.00030 * (1 + .5 * sm(n, CHAIR, CHAIR + 14)))
    if nm == 'torn': return WG.rings(t, amp=.00030 + .00022 * sm(n, MACRO, MACRO + 30), beat=.62)
    if nm == 'edge': return WG.rings(t, amp=.00042 * (1 - .75 * sm(n, STOP, STOP + 22)), beat=.5)
    if nm == 'pass': return WG.rings(t, amp=.00034)
    if nm == 'whole': return WG.rings(6.0 - (n - BACK) / F * .9, amp=.00034, still=sm(n, BACK + 22, BACK + 46), tremble=.25)
    if nm == 'small': return WG.rings(.55 + (n - a_) / F * .8, amp=.00022, beat=9., tremble=0.)
    return WG.rings(max(0., (n - (NF - 7)) / F) + 1e-3, amp=.00030 * min(1., max(0, n - NF + 8) / 5), tremble=.3 * sm(n, NF - 7, NF))
STOP = P4 + 38
# ---------------------------------------------------------------- the glass
def wood(X, Y_): T, pp = Y.desk_tex(); return np.clip(cv2.remap(T, np.float32((X + .9) * pp), np.float32((.55 - Y_) * pp), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), .15, 2.2) ** 1.35 * hx('#3C2618')
KEY = bgr(1., .80, .60)
def lens(n):
    nm = shot(n)[2]['name']; a, b, _ = shot(n); u = (n - a) / max(1, b - a)
    if nm in ('open', 'chair', 'end', 'small'): return WG.camera(3000. * (1 + .02 * u), (.050 if nm == 'small' else 0., -.515, .345), 540, -745. - 36 * u)
    if nm in ('torn', 'whole'): z = lerp(1., .93, u) if nm == 'torn' else lerp(.97, 1.02, u); return WG.camera(2950., (0., -.172 * z, .070 + .150 * z), 540, 830., 41.)
    if nm == 'edge': return WG.camera(3000. * (1 + .03 * u), (XE + .03, -.50, .115), 730, 520. - 20 * u)
    e = way(n); q = math.sin(math.pi * e) ** 1.6; y = lerp(-.515, -.165, q); z = lerp(.345, .062, q); x = lerp(-.046, .050, e) * lerp(1., .80, q); return WG.camera(3000., (x, y, z), 540, lerp(-745. - 45 * sm(e, .5, 1.), 470., q))
def lamps(nm, g=1.):
    """what the water gives back: one round lamp above the far side of the desk; what the glass gives back: a tall cold window, a strip"""
    r = {'torn': .066, 'whole': .058, 'end': .046, 'small': .046}.get(nm, .092); c = {'torn': (-.0, .62, .62), 'whole': (0., .62, .61)}.get(nm, (-.04 if nm == 'small' else .0, .80, .50)); w = bgr(1., .74, .48) * (4.2 * g * {'torn': 1.9, 'whole': 3.2, 'end': 1.8}.get(nm, 1.))
    lamp = [WG.disc(c, r, w * .42, .05, (0, 0, .07)), WG.disc(c, r * .80, w * .40, .9, (0, 0, .07)), WG.disc(c, r * .30, w * 1.5, .5, (0, 0, .07))]; ring = [WG.disc((c[0], c[1] + .01, c[2] + .01), r * 1.28, w * .06, .05, (0, 0, .07))]
    return [(*l[:4], 2., l[5]) for l in lamp + ring] + [WG.rect((-.75, .22, .40), .12, .60, bgr(1., .82, .62) * 5. * g, .4), WG.rect((.80, .30, .40), .05, .60, bgr(.55, .74, 1.) * 4.5, .3), WG.rect((.68, .46, .40), .05, .60, bgr(.55, .74, 1.) * 4.5, .3), WG.disc(c, r, w * .012, .5, (0, 0, .07))]
SMALLER = float(os.environ.get('GLASSQ', 1))                # the glass at a part of the size, for drafts
def put_glass(P, n, c, nm, light=1.):
    q = SMALLER; h, w = int(OH * q), int(OW * q); I = P if q == 1 else cv2.resize(P, (w, h), interpolation=cv2.INTER_AREA); q *= Q; cam = lens(n); at = (EDGE(n), 0.) if nm == 'edge' else (0., 0.); r = surface(n); L = lamps(nm, light)
    desk = (-3., XE, YF, 3.) if nm == 'edge' else (-3., 3., -3., 3. if nm in ('torn', 'whole') else far(cam, c['te'])); bill = (.9, 1900., 540., c['te'] if c else 900., .30 if nm == 'pass' else .8)
    s = WG.scene(I, cam, r, at=at, Q=q, lights=L, desk=desk, bill=bill); y0 = 0 if nm in ('torn', 'whole', 'edge') else int(c['te'] * q); E = WG.gathered(s, (at[0] - .34, .36, .52), .022, .24); e, X, Y_ = WG.on_desk(E, .24, cam, at, q, w, h, y0); X, Y_ = X + at[0], Y_ + at[1]
    if nm not in ('torn', 'whole'):                         # its own pool of lamp light on the wood, with what the glass makes of it
        pool = np.exp(-(((X - at[0]) / .26) ** 2 + ((Y_ - .02) / .20) ** 2)) * (Y_ > YF if nm == 'edge' else 1.) * ((X < XE) if nm == 'edge' else 1.); g = POOL[nm] * light; m = np.clip(np.hypot(X - at[0], Y_) / WG.RB, 0, 1.4); foot = 1 - .75 * np.exp(-np.maximum(m - 1, 0) / .10) * (m >= .9); I = I.copy(); I[y0:] = I[y0:] * (1 - pool[..., None] * .75 * (1 - np.clip(e, 0, 1))[..., None]) + wood(X, Y_) * (pool * e * foot * g)[..., None] * KEY
    else: g = np.exp(-(np.hypot(X + .02, Y_ - .02) / .20) ** 2); I = wood(X, Y_) * ((g * e * 2.2 + .03) * light)[..., None] * KEY; I = A.disc(I, 7. * q)
    G_ = WG.glass(I, cam, r, mirror=nm not in ('torn', 'whole', 'pass'), at=at, Q=q, lights=L, desk=desk, bill=bill)
    if G_ is None: return P
    O, M, (x, y) = G_
    if M is not None: M = cv2.GaussianBlur(M, (0, 0), sigmaX=2.2 * q, sigmaY=7 * q); sl = (slice(y, y + len(M)), slice(x, x + M.shape[1])); M = M * np.exp(-np.maximum(np.arange(y, y + len(M)) - WG.project(cam, (at[0], at[1] - WG.RB, 0))[1] * q, 0) / (70. * q))[:, None, None].astype(np.float32); I = I.copy(); I[sl] = I[sl] * (1 - .12 * M[..., 3:]) + M[..., :3] * .10
    full = np.zeros((h, w, 4), np.float32); full[y:y + len(O), x:x + O.shape[1]] = O; b = focus(n, nm)
    if nm == 'pass': v = abs(WG.project(lens(n + .5), (0, 0, .05))[0] - WG.project(lens(n - .5), (0, 0, .05))[0]) * .5 * q; k = int(v) | 1; full = cv2.blur(cv2.blur(full, (k, 1)), (k // 2 | 1, 1)) if k > 2 else full
    if b > .5: full = A.disc(full, b * q)
    if q != Q:
        up = lambda a: cv2.resize(a, (OW, OH), interpolation=cv2.INTER_LINEAR); return up(I * (1 - full[..., 3:]) + full[..., :3]) if nm in ('torn', 'whole', 'edge') else np.where((np.arange(OH) >= c['te'] * Q)[:, None, None], up(I), P) * (1 - up(full)[..., 3:]) + up(full)[..., :3]
    return I * (1 - full[..., 3:]) + full[..., :3]
def far(cam, te): return float(cam['C'][1] + cam['f'] * cam['C'][2] / max(1., te - cam['py']))
POOL = dict(open=1.5, chair=1.5, end=1.5, edge=3.4, small=.9); POOL['pass'] = 1.35
def focus(n, nm):
    if nm == 'open': return 7. * sm(n, 16, 30) * 0
    if nm == 'chair': return 0.
    if nm == 'pass': e = way(n); return 9. * math.sin(math.pi * e) ** 3 + 6. * sm(n, PASS[1] - 8, PASS[1] + 12)
    return 0.
def blur_him(n):
    nm = shot(n)[2]['name']
    if nm == 'open': return 3.2 * (1 - sm(n, 10, 26))
    if nm == 'chair': return 5. * (1 - sm(n, CHAIR + 30, CHAIR + 46))
    if nm == 'end': return 0.
    if nm == 'pass': return 6. * (1 - sm(n, PASS[1] - 16, PASS[1] + 2))
    return 0.
# ---------------------------------------------------------------- the end of the desk: a slab of walnut in the dark, seen from the side
XE, YF, TH = .012, -.052, .050
def EDGE(n):
    """the glass creeps with its own trembling, in small steps, and stops with a third of its foot over nothing"""
    u = min(1., max(0., (n - P4 + 6) / (STOP - P4 + 6))); s = u * 7; st = (math.floor(s) + ez(s % 1, .15, .85)) / 7; return lerp(-.062, XE - .0075, st) + .00016 * math.sin(n * 2.3) * (1 - sm(n, STOP, STOP + 14))
def slab(n):
    c = dict(s=.56, px=540, tx=.05, tz=0., te=965, foot=971, face=(540, 330), dx=-60., dy=0.); st = state(n); st.update(chair=0., strip=1., city=1., lamp=.8); P = A.disc(A.room(st, c, 38 + n, None, None, .5), 13.) * 1.1
    cam = lens(n); y, x = np.mgrid[0:OH, 0:OW].astype(np.float32); a, e = (x + .5 - cam['px'] * Q) / (cam['f'] * Q), (cam['py'] * Q - y - .5) / (cam['f'] * Q); Cx, Cy, Cz = cam['C']; fade = np.clip((1130 * Q - y) / (560 * Q), 0, 1)[..., None] ** 1.3; P = P * fade
    d = Cz / np.maximum(-e, 1e-5); X, Y_ = Cx + a * d, Cy + d; top = (e < 0) & (X < XE) & (Y_ > YF) & (Y_ < .75); P = np.where(top[..., None], wood(X, Y_) * .10 * KEY + .02 * P[::-1], P)
    d = YF - Cy; X, Z = Cx + a * d, Cz + e * d; fr = (X < XE) & (Z < 0) & (Z > -TH); li = .55 * np.exp(-((X + .02) / .22) ** 2) * (1 - .55 * np.clip(-Z / TH, 0, 1)); P = np.where(fr[..., None], wood(X, Z * 1. - .2) * li[..., None] * KEY * 1.4, P); ed = np.exp(-((Z + .0012) / .0012) ** 2) * (X < XE) * li; P = P + (ed * .10)[..., None] * KEY
    d = (XE - Cx) / np.minimum(a, -1e-5); yy, Z = Cy + d, Cz + e * d; en = (a < 0) & (d > 0) & (yy > YF) & (yy < .75) & (Z < 0) & (Z > -TH); P = np.where(en[..., None], wood(Z * .5 + .3, yy) * .10 * bgr(.6, .8, 1.), P); return P.astype(np.float32)
# ---------------------------------------------------------------- him
_px = {}
def small(f):
    import pv
    if _px.get('f') != f:
        if not 0 <= f - _px.get('n', -9) < 4: _px.pop('g', None); _px['g'] = pv.frames((f + .01) / F, 1281 - f)
        while True:
            g, im, a = next(_px['g'])
            if g >= f: break
        assert g == f, (g, f); _px.update(f=f, n=f + 1, v=(im.copy(), a.copy()))
    return _px['v']
_bg = {}
def big(f):
    """frame f of the take, 4K, read on as long as the frames follow each other"""
    if _bg.get('f') != f:
        if f != _bg.get('n'): 'p' in _bg and _bg['p'].kill(); _bg['p'] = sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, f / F - .004):.4f}', '-threads', '1', '-i', LF + '/clean.mp4', '-map', '0:v:0', '-vf', 'scale=in_color_matrix=bt709:in_range=tv', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE, stderr=sp.DEVNULL)
        b = _bg['p'].stdout.read(3840 * 2160 * 3); _bg.update(f=f, n=f + 1, v=np.frombuffer(b, np.uint8).reshape(2160, 3840, 3))
    return _bg['v']
def him(n):
    f = SRC[n]; p = f'{LF}/cut/{f:05d}'
    if os.path.exists(p + '.png') and not os.environ.get('SMALL'): o = np.load(p + '.npy'); Fg, a = BW.web(cv2.imread(p + '.jpg'), cv2.imread(p + '.png', -1).astype(np.float32) / 255, o, f, big); return (Fg, BW.flowers(Fg, a, o, f, big), o), C.S
    if not LOOSE: sys.exit(f'STOP: no cut-out for frame {n} (frame {f} of the take)')
    im, a = small(f); return (im, a, (0., 0.)), .25
def cloth(F_):
    """the glass door behind him lay as a pale veil over everything dark: it goes, the black shirt is black (as in r_suit_up.py)"""
    f = F_.astype(np.float32); V = np.float32((.114, .587, .299)); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); sk = G(np.clip(S.skin(F_) * 1.6, 0, 1), 3.); l = f @ V; k = np.clip((125 - l) / 45, 0, 1) * (1 - sk); kb = np.clip((190 - l) / 60, 0, 1) * (1 - sk) * np.clip((f[..., 0] - f[..., 2] - 2) / 12, 0, 1); k = np.maximum(k, kb); f = np.maximum(f - 13., 0) * (255 / 242.); l = np.maximum(l - 13, 0) * (255 / 242.); f = l[..., None] + (f - l[..., None]) * (.93 - .86 * k * np.clip((f[..., 0] - f[..., 2] + 6) / 10, 0, 1))[..., None]; t = l * (.52 + .26 * np.clip((l - 20) / 90, 0, 1) * (1 - kb)); g = np.where(l > .5, (l + (t - l) * k) / np.maximum(l, .5), 1.); return np.clip(f * g[..., None], 0, 255).astype(np.uint8)
# ---------------------------------------------------------------- words
def on(n, a, b, i=5, o=5):
    if not a <= n < b: return 0.
    e = lambda u: u * u * (3 - 2 * u); return e(min(1., (n - a + 1) / i) if i else 1.) * e(min(1., (b - n) / (o + 1)) if o else 1.)
LOW = 1512
TOP = 200
CAPS = [(0, CHAIR, 'the people you meet', LOW, 0, 0), (CHAIR, P1 + 67, 'more nervous than you', LOW, 0, 0), (P1 + 67, P2, 'know less than you', LOW, 3, 0),
    (P2 + 1, P2 + 39, "I've met with bankers", LOW, 4, 0), (P2 + 39, MACRO, 'years in the job', LOW, 3, 0), (MACRO + 18, P3, ("don't even know", 'half the sh*t'), TOP, 4, 0), (P3 + 25, P4, 'you worry about now', LOW, 3, 0), (P4 + 41, P5, 'never happens', TOP, 4, 0),
    (P6 + 42, P6 + 71, 'been in that position', LOW, 4, 5), (P6 + 111, P6 + 133, 'I had nothing', LOW, 4, 0), (P6 + 133, P6 + 149, 'no friends', LOW, 2, 0), (P6 + 149, P7, 'no network', LOW, 2, 0),
    (P7 + 2, SMALL_, "I know what it's like", LOW, 4, 0), (SMALL_ + 2, P8, 'to feel inadequate', LOW, 4, 0), (P8, P9, 'I was inadequate', LOW, 0, 0), (P9 + 1, P10, 'you just have to', LOW, 3, 0), (P10 + 1, BACK, 'trick f*ck yourself', LOW, 2, 0), (BACK, BACK + 33, 'becoming that person', TOP, 3, 0), (BACK + 33, END, "you're meant to be", TOP, 3, 5)]
def captions(O, n):
    for a, b, t, y, i, o, *x in CAPS:
        q = on(n, a, b, i, o)
        for i_, l in enumerate(t if isinstance(t, tuple) else (t,)):
            if q: O = Y.caption(O, Y.mask(l, 'caption', 53., x[0] if x else 540, y + 76 * i_, 1.4), q)
    return O
# ---------------------------------------------------------------- frames
NOBODY = (np.zeros((64, 64, 3), np.uint8), np.zeros((64, 64), np.float32), (32., 32.))
def scenery(n, who):
    """he (or his empty chair), room, desk; turn: the other side of the desk is this side seen in a mirror, he is not mirrored"""
    a, b, o = shot(n); c = camera(n); st = state(n); e = expose(n); t = o.get('turn'); cc = {**c, 'px': 1080 - c['px'], 'face': (1080 - c['face'][0], c['face'][1]), 'tx': -c['tx']} if t else c; ca = lambda m: (lambda k: {**k, 'px': 1080 - k['px'], 'face': (1080 - k['face'][0], k['face'][1]), 'tx': -k['tx']} if t else k)(camera(m)); move = ca(max(a, n - .25)), ca(min(b - .01, n + .25))
    R = A.room(st, cc, 38 + n * 103 * 9 / NF, None, move, max(e, .7) * 2.6 if not who else e)
    if who:
        (Fg, al, of), cs = him(n); Fg = cloth(Fg); w = Fg.shape[1]; x = anchor(n) * cs - of[0]; y = 2160 * cs - of[1]
        if t: Fg, al, x = Fg[:, ::-1].copy(), al[:, ::-1].copy(), w - x
    else: (Fg, al, (x, y)), cs = NOBODY, C.S
    r = blur_him(n); P = Y.stage(R, (Fg, al, (x, y)), cc, cc['te'], cc['px'], cc['foot'], cc['s'], cs, st, cc['face'], e, contact=.20, wrap=.10, letters=lambda P, te, tb: A.disc(P, r * Q) if r > .5 else P); return (P[:, ::-1].copy() if t else P), c
def frame(n, w=True):
    n = int(n); a, b, o = shot(n); nm = o['name']; c = {}
    if nm in ('torn', 'whole'): P = np.zeros((OH, OW, 3), np.float32)
    elif nm == 'edge': P = slab(n)
    elif nm == 'pass':
        k = sm(n, MID - 3, MID + 4); P, c = scenery(n, k > 0)
        if 0 < k < 1: P = P * k + scenery(n, 0)[0] * (1 - k)      # while the glass fills the picture
    else: P, c = scenery(n, o.get('him', 1))
    if 'glass' in o: P = put_glass(P, n, c or dict(te=900), nm, {'small': .45, 'whole': lerp(.7, 1.25, sm(n, BACK, END))}.get(nm, 1.) if nm != 'pass' else 1 - .55 * sm(n, NETWORK - 2, NETWORK + 10))
    O = Y.tone(P)
    if not os.environ.get('NOGRADE'): O = GR.grade(O.astype(np.float32), n + 1000, scene_='office')
    if w: O = captions(O, n)
    return S.finish(O, n, 0.)
# ---------------------------------------------------------------- his voice, joined on the sample, each join over 12 ms
def voice(path):
    w = wave.open(LF + '/final.wav'); sr, ch = w.getframerate(), w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); w.close(); N_ = round(NF / F * sr); y = np.zeros((N_, ch), np.float32); r = round(.012 * sr); up = np.sin(np.linspace(0, np.pi / 2, r))[:, None]
    for i, ((a, b), s) in enumerate(zip(FR, AT)):           # the last join is the loop: what hangs over the end is laid on the start
        i0, i1, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); p = x[i0 - r // 2:i1 + r - r // 2].copy(); p[:r] *= up; p[-r:] *= up[::-1]; j = (np.arange(len(p)) + k - r // 2) % N_; np.add.at(y, j, p)
    w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); w.close()
# ---------------------------------------------------------------- the map of interrupts
MAP = [(0, 'the glass trembles, behind it he, calm, eyes on it'), (CHAIR, 'same glass, same rings: the chair behind it is empty (who is nervous)'), (P1 + 67, 'words: know less than you; the lens goes from the glass to the chair'), (P2, 'he, close: bankers (size)'), (P2 + 39, 'words: years in the job'), (MACRO, 'from above: the rings tear the lamp to pieces (material)'), (MACRO + 18, "words: don't even know"), (P3, 'he, hands at his head (gesture)'), (P3 + 25, 'words: you worry about now'), (P4, 'the glass creeps to the end of the desk (danger)'), (STOP, 'a third over the edge it stops'), (P5, 'the empty chair again, the lens starts to go'), (PASS[0] + 8, 'THROUGH THE GLASS'), (MID + 4, 'he sits in that chair'), (P6 + 70, 'hold: the unemployed'), (NOTHING - 6, 'the books go dark'), (FRIENDS - 4, 'the town goes out'), (NETWORK - 2, 'the lamp goes out'), (P7, 'his face, very near, dark (size)'), (SMALL_, 'small behind the glass (size)'), (P9, 'close again, finger at the temple, light comes back'), (BACK, 'from above: the rings run back into the middle (reversal)'), (BACK + 33, 'the water is still, the lamp whole'), (END, 'he, calm, still water, his eyes go down to it'), (NF, 'loop: a ring starts')]
_q = {}
def quarter(n):
    n = n if os.environ.get('FULL') or shot(n)[2].get('glass') in ('pass', 'edge') else n - n % 2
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
def seen(): return sorted({SRC[n] for n in range(NF) if shot(n)[2].get('him', 1) and not (shot(n)[2]['name'] == 'pass' and n < MID - 3)})
def check(): c = [f for f in seen() if not os.path.exists(f'{LF}/cut/{f:05d}.png')]; c and print(f'MISSING {len(c)} cut-outs of him'); return not c
if __name__ == '__main__':
    m = sys.argv[1]; k = float(os.environ.get('K', 1))
    if m == 'still': I = [frame(int(x)) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]), [cv2.IMWRITE_JPEG_QUALITY, 94])
    elif m == 'strip':
        a, b, c, w = map(int, sys.argv[3:7]); O = [quarter_(int(x)) for x in np.linspace(a, b, c).round()]; O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]))
    elif m == 'frames':
        r = []
        for f in seen(): r[-1].__setitem__(1, f) if r and f == r[-1][1] + 1 else r.append([f, f])
        print(' '.join(f'{a}-{b}' for a, b in r))
    elif m == 'cut': os.environ.setdefault('RVMQ', 'r50'); w_, n_ = map(int, sys.argv[2].split('/')); C.run([f for r in sys.argv[3:] for f in range(int(r.split('-')[0]), int(r.split('-')[-1]) + 1)], w_, n_)
    elif m == 'map':
        for (a, t), (b, _) in zip(MAP, MAP[1:]): print(f'{a / F:5.1f} s  {a:4d}  {(b - a) / F:4.1f} s  {t}' + ('   <-- LONG' if (b - a) / F > 2.5 else ''))
        for a, b, t, *_ in CAPS: print(f'{(b - a) / F / len((t if isinstance(t, str) else ' '.join(t)).split()):.2f} s a word  {a}-{b}  {t}')
        print(NF, 'frames', round(NF / F, 1), 's')
    elif m == 'check': sys.exit(0 if check() else 1)
    elif m == 'voice': voice(sys.argv[2])
    elif m == 'part': L_ = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; L_ or check() or LOOSE or sys.exit('STOP: something is missing'); pieces(*map(int, sys.argv[2].split('/')), os.environ.get('DIR') or LF + '/part', 48, (OW, OH), frame, 14, L_)
    elif m == 'join': glue(os.environ.get('DIR') or LF + '/part', 48, sys.argv[2])
    elif m == 'draft': os.environ['SMALL'] = '1'; pieces(*map(int, sys.argv[2].split('/')), LF + '/tmp/draft', 27, (270, 480), quarter, 18)
    elif m == 'draftjoin': glue(LF + '/tmp/draft', 27, sys.argv[2])
