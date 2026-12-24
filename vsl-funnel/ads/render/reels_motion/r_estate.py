"""estate: "Real estate is not the game anymore"
A real whiteboard is cut along its ink lines and folds out: ten houses, a whole street, beautiful, and nothing comes out of them (../lab/popup.py). He writes "Businesses", pulls one paper strip, and the same ten turn over in one wave and are shops."""
import json, math, os
from vert import *
from motion import *
from vert import at, end                                                     # reel second he says something (motion has its own at)
import vert as V, motion as M, marker as K, popup as P, numpy as np, cv2
from popup import UX, UY, UZ, A, tip, fold, slap, box, ring
pi = math.pi; R_ = math.radians; ar = np.array


# ================================================================ the cut: the pause in which he writes stays whole, it is the breath before the turn
KEEP = [(1909, 2275), (16, 283), (315, 666), (698, 791), (803, 916), (948, 1085), (1127, 1339), (1371, 1723), (1755, 1866), (962, 1004)]      # frames of clean.mp4
HEAR = [(1866, 1886), (440, 462)]                                            # what is heard under the last piece: "up." and the quiet room
def recut():
    w = json.load(open(LF + '/words_exact.json'))['estate']; h = R['_h']; fr, cl, seg, words = [], [], [], []
    for a, b in KEEP: n0 = len(fr); fr += range(a, b); cl += [len(seg)] * (b - a); seg.append((n0, a, b, len(seg)))
    snd = [x for x in seg[:-1]]; n0 = seg[-1][0]
    for a, b in HEAR: snd.append((n0, a, b, len(snd))); n0 += b - a
    for n0, a, b, _ in snd[:-1]: words += [((n0 + x[0] * F - a) / F, (n0 + min(x[1], b / F) * F - a) / F, x[2]) for x in w if a <= (x[0] + min(x[1], x[0] + .5)) / 2 * F <= b]
    fr = ar(fr); R.update(fr=fr, cl=ar(cl), seg=seg, words=words, n=len(fr), len=len(fr) / F, hx=h[fr, 0], md=h[fr, 0], top=h[fr, 1], snd=snd); R.pop('need', None)
_sound = V.sound
def sound(a=0, b=None):
    keep = R['seg']; R['seg'] = R['snd']
    try: return _sound(a, b)
    finally: R['seg'] = keep
V.sound = sound
recut(); END = R['len']
def S(f):
    """reel second at which the footage shows its frame f: for everything that touches his real hand"""
    for n0, a, b, _ in R['seg']:
        if a <= f <= b: return (n0 + f - a) / F
    raise ValueError(f'frame {f} is not in the cut')
CUT = {a: n0 / F for n0, a, b, _ in R['seg']}; LAST = CUT[962]


# ================================================================ framing: (second, middle x, middle y, size, seconds it takes) in pixels of his picture
PLAN = [(0, 2330, 1080, 1.42, 0)]
def framing(T):
    T = round(T * F) / F + 1e-6; x, y, s = PLAN[0][1:4]
    for t, x1, y1, s1, d in sorted(PLAN):
        if T >= t - 1e-4: e = ease((T - t) / d) if d > 0 else 1.; x, y, s = lerp(x, x1, e), lerp(y, y1, e), s * (s1 / s) ** e
    w, h = 1080 / s, 1920 / s; return min(max(x, w), 3840 - w), (min(max(y, h - 640), 2160 - h) if s >= S0 else 2160 - h), s
GLOBE = [(S(1404), S(1557)), (S(1592), CUT[1755])]                             # the camera has left him: the footage cuts the top of his head, so he is only seen in daylight and close enough that his picture fills the frame
def gone(T): T = round(T * F) / F + 1e-6; return any(a - 1e-4 <= T < b - 1e-4 for a, b in GLOBE)
def sink(T): return -5200. if gone(T) else 0.                                # his picture lies far above the frame then
def view(T): x, y, s = framing(T); return ar([[s, 0, 1080 - s * x], [0, s, 1920 - s * y + sink(T)], [0, 0, 1.]])
V.view = V.viewr = M.VIEW = M.VIEWR = view; V.camera = lambda T: (framing(T)[2], .5); cam(0, S0); M.wake = lambda *a, **k: []
def look(t, x, y, s=S0, d=0.): PLAN.append((t, x, y, s, d))
NIGHT = []                                                                   # (from, to): the light in the room is off
def lit(T):
    if gone(T): return 1.
    T = round(T * F) / F + 1e-6; return max([0.] + [ease((T - a) / .07) * (1 - ease((T - b) / .07)) for a, b in NIGHT if a - 1e-4 <= T < b + .1])
M.lit = lit; V.wide = M.WIDE = lambda T: ease((S0 - framing(T)[2]) / .12) if lit(T) > .5 else 0.


# ================================================================ the real board: his ink, what has to go, where it stands
INK = K.load(LF + '/room/ink.npz'); B = K.Board(INK); _w = np.load(LF + '/room/writing.npz')
for k in [k for k in _w.files if '_' not in k]: B.foreign(_w[k], int(_w[k + '_f'][0]) - 8, int(_w[k + '_f'][1]) + 14)
CLEAN = cv2.imread(LF + '/room/board_clean.png'); CLEAN8 = cv2.resize(CLEAN, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA).astype(np.float32); CTX = {}
def _keep(bg, ctx): CTX.update(m=ctx['matte'], L=ctx['L']); return bg
M.HOOKS['room'].append(_keep)
SEAM = np.load(LF + '/room/seam.npz')['r'] if os.path.exists(LF + '/room/seam.npz') else None      # per take: colour of the top rows of his picture / colour of the wall that goes on above it
def _seam(bg, ctx):
    T, K_ = ctx['T'], ctx['K']; v = view(T); y0 = int(math.ceil(v[1, 2] * K_ - 1e-3))
    if y0 < 2 or ctx['L'] > .5 or SEAM is None: return bg
    i = int(R['cl'][V._i(T)]); x = (np.arange(bg.shape[1]) / K_ - v[0, 2]) / v[0, 0]; q = np.stack([np.interp(x, np.arange(240) * 16 + 8, SEAM[min(i, 8) if i < 9 else 5, :, k]) for k in range(3)], 1); bg = bg.copy(); bg[:y0] = (bg[:y0] * q[None]).clip(0, 255).astype(np.uint8); return bg
M.HOOKS['room'].append(_seam)
def _fresh(bg, ctx):
    """in the take whose board is full of writing: the empty board itself behind him, in the light of this moment"""
    T, K_ = ctx['T'], ctx['K']
    if ctx['L'] > .5 or not CUT[1371] - 1e-4 <= T < CUT[1755] - 1e-4: return bg
    H_, W_ = bg.shape[:2]; A_ = np.diag([K_, K_, 1.]) @ B.mat(T); c = cv2.warpAffine(CLEAN, np.float32(A_[:2]), (W_, H_), flags=cv2.INTER_AREA if A_[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); n = max(2, int(16 * K_)); sz = (W_ // n, H_ // n); r_ = lambda v: cv2.resize(v, sz, interpolation=cv2.INTER_AREA)
    b = np.zeros((H_, W_), np.float32); q = ar([(1662, 96), (3040, 74), (3062, 2150), (1636, 2150)]) @ A_[:2, :2].T + A_[:2, 2]; cv2.fillPoly(b, [np.round(q * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); ink_ = cv2.warpAffine(B.mask(T), np.float32((A_ @ np.diag([2., 2., 1.]))[:2]), (W_, H_)).astype(np.float32) / 255; him = np.float32(ctx['matte'])
    ok = r_(b) * (r_(ink_) < .02) * (cv2.dilate(r_(him), np.ones((5, 5), np.uint8)) < .02); x = (r_(bg.astype(np.float32)) + 1) / (r_(c) + 1); x = np.clip(x, .6, 1.3); md = np.median(x[ok > .9], 0) if (ok > .9).any() else np.ones(3); ok = ok.astype(np.float32); g = md[None, None] * np.ones_like(x); u = 90 * A_[0, 0] / n
    for sg in (u * 3, u): w_ = cv2.GaussianBlur(ok, (0, 0), sg)[..., None]; g = (cv2.GaussianBlur(x * ok[..., None], (0, 0), sg) + .05 * g) / (w_ + .05)
    a = cv2.GaussianBlur(b, (0, 0), max(.6, 3 * K_))[..., None]; o = c * cv2.resize(g.astype(np.float32), (W_, H_), interpolation=cv2.INTER_LINEAR); return (bg * (1 - a) + o * a).clip(0, 255).astype(np.uint8)
M.HOOKS['room'].append(_fresh)
def _threads(im, ctx):
    """blue lines of the old writing that the cut-out took along at his edge"""
    T, K_ = ctx['T'], ctx['K']
    if ctx['L'] > .5 or not CUT[1371] - 1e-4 <= T < CUT[1755] - 1e-4: return im
    m = ctx['matte']; f = cv2.GaussianBlur(im, (0, 0), .8).astype(np.int16); z = B.size(T) * K_; e = (m > .004) & (cv2.erode(m, np.ones((max(3, int(20 * z)) | 1,) * 2, np.uint8)) < .9); k = e & (f[..., 0] - f[..., 2] > 16) & (f[..., 0] - f[..., 1] > 5) & (f.max(2) > 70); k = cv2.GaussianBlur(cv2.dilate(k.astype(np.float32), np.ones((max(3, int(6 * z)) | 1,) * 2, np.uint8)), (0, 0), max(.6, 1.4 * z)); m *= 1 - np.clip(k * 1.3, 0, 1); return im
def _crumbs(im, ctx):
    T, K_ = ctx['T'], ctx['K']
    if T < LAST or ctx['L'] > .5: return im
    m = ctx['matte']; f = im.astype(np.int16); q, z = hanging(T)[0], B.size(T) * K_; p = B.px(T, [q])[0] * K_; edge = (m > .004) & (cv2.erode(m, np.ones((max(3, int(26 * z)) | 1,) * 2, np.uint8)) < .9); ink_ = (f[..., 0] - f[..., 2] > 14) & (f[..., 0] - f[..., 1] > 3)
    for a, b, c, d_ in ((-262, -128, 20, 140), (18, 78, -52, 30)): y0, y1, x0, x1 = int(p[1] + c * z), int(p[1] + d_ * z), int(p[0] + a * z), int(p[0] + b * z); ink_[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = False      # (the blue caps of the marker stay)
    k = cv2.GaussianBlur(cv2.dilate((edge & ink_).astype(np.float32), np.ones((max(3, int(7 * z)) | 1,) * 2, np.uint8)), (0, 0), max(.6, 1.6 * z)); m *= 1 - np.clip(k * 1.3, 0, 1); return im
M.HOOKS['him'].append(_crumbs); M.HOOKS['him'].append(_threads)
HANDS = np.concatenate([np.load(f'{LF}/hands_{i}.npz')['p'] for i in range(4)])
def hand(f, h=0):
    """where he pinches, in pixels of the picture, holes closed"""
    q = HANDS[:, h, [4, 8]].mean(1); i = np.arange(max(0, f - 12), f + 13); ok = np.isfinite(q[i, 0]); return ar([np.interp(f, i[ok], q[i[ok], k]) for k in (0, 1)])
KIT = P.Kit(CLEAN[1290:2120, 1760:3030], [INK[k] for k in ('roofL', 'roofR', 'eave', 'wallL', 'wallR', 'base', 'down', 'under', 'arc')]); line, fill, card = KIT.line, KIT.fill, KIT.card


# ================================================================ the street: two rows of five
W, D, d, w, h, g, ov = 272., 270., 80., 172., 108., 78., 10.; XC, YG = 2360., (360., 815.); GP, PALE = (84, 178, 58), (206, 212, 210)
def spot(i): """house 0..9 -> middle, ground line""" ; return XC + (i % 5 - 2) * W, YG[i // 5]
bw = w + 2 * ov; SL = math.hypot(bw / 2, g); AL = math.atan2(g, bw / 2); sw, sh = 204., 188.
def c_house(s, door=False):
    c = card(bw, g + h, s, clear=True); e = 5.5; ap = bw / 2; l = lambda p, w_=.95, k=0: line(c, p, w_, s * 7 + k); c.poly([(ap, 0), (bw, g), (bw - ov, g), (bw - ov, g + h), (ov, g + h), (ov, g), (0, g)])
    l([(ap, 6), (8, g - 4)], 1, 1); l([(ap, 6), (bw - 8, g - 4)], 1, 2); l([(3, g), (bw - 3, g + 1)], .9, 3); l([(ov + e, g + 3), (ov + e + 1, g + h - 5)], .95, 4); l([(bw - ov - e, g + 3), (bw - ov - e - 1, g + h - 5)], .95, 5); l([(ov + 2, g + h - 5), (bw - ov - 2, g + h - 6)], .95, 6)
    for x in (ov + 17, bw - ov - 17 - 36): l([(x, g + 20), (x + 36, g + 20), (x + 36, g + 54), (x, g + 54), (x, g + 19)], .7, int(x)); l([(x + 18, g + 21), (x + 18, g + 53)], .55, 3); l([(x + 1, g + 37), (x + 35, g + 37)], .55, 4)
    x = ap - 17
    if door: c.rect(x, g + 40, x + 34, g + h + 4, 0)
    l([(x, g + h - 6), (x, g + 40), (x + 34, g + 40), (x + 34, g + h - 6)], .8, 8); door or l([(x + 26, g + 76), (x + 27, g + 78)], .8, 1); return c
def c_tiles(s):
    """the roof shows the back of the paper"""; c = card(SL, d, s, dark=True); l = lambda p, w_=.55, k=0: line(c, p, w_, s * 5 + k, chalk=True, both=True, a=.8); l([(3, 4), (SL - 3, 4)], .7, 1); [l([(6, d * k / 3 + 3), (SL - 6, d * k / 3 + 3)], .45, 4 + k) for k in (1, 2)]; return c
def c_leaf(s):
    c = card(W - 3, D, s); c.rect((W - w) / 2, -4, (W + w) / 2, d - 1, 0); m = W / 2 - 1.5; l = lambda p, w_=.8, k=0: line(c, p, w_, s * 3 + k); l([(m - 17, d + 5), (m - 20, d + 66)], .7, 1); l([(m + 17, d + 5), (m + 20, d + 66)], .7, 2); l([(2, d + 70), (m - 20, d + 70)], .8, 3); l([(m + 20, d + 70), (W - 5, d + 70)], .8, 4); l([(2, D - 7), (W - 5, D - 7)], .95, 5)
    for x in (28, 164): l([(x, D - 62), (x + 78, D - 62)], .8, int(x))
    return c
def c_dark(s): return card(W - 3, D, s, dark=True)
def c_ground(s):
    c = card(W - 3, D, s, dark=True); l = lambda p, w_=.8, k=0: line(c, p, w_, s * 3 + k, chalk=True); l([(2, d + 70), (W - 5, d + 70)], .7, 3); l([(2, D - 7), (W - 5, D - 7)], .8, 5); [l([(x, D - 62), (x + 78, D - 62)], .7, int(x)) for x in (28, 164)]; return c
def c_chimney(s): c = card(24, 62, s); [line(c, p, .8, s + k) for k, p in enumerate(([(4, 60), (4, 5), (20, 5), (20, 60)], [(1, 13), (23, 13)]))]; return c
def c_tap(s, dark=False):
    c = card(62, 62, s, dark=dark, clear=True); o = np.r_[[(0, 21), (28, 21)], ring(30, 41, 20, -90, 0, 9), [(50, 56), (32, 56)], ring(26, 45, 7, 0, -90, 6), [(0, 38)]]; c.poly(o); c.rect(17, 8, 27, 22); line(c, np.r_[o, o[:1]], .62, s, chalk=dark); line(c, [(17, 20), (17, 9), (27, 9), (27, 20)], .55, s + 1, chalk=dark); return c
def c_handle(s, dark=False): c = card(46, 11, s, dark=dark); line(c, [(3, 5.5), (43, 5.5)], .9, s, chalk=dark, both=False); return c
SIGNS = [[[(-20, 12), (6, -4)], ring(13, -8, 9, 40, 330), [(-24, 14), (-18, 10)]], [[(-14, -10), (-12, 12), (10, 12), (12, -10), (-14, -10)], ring(16, -1, 7, -90, 90)], [ring(-12, 10, 6), ring(8, 10, 6), [(-8, 5), (12, -14)], [(4, 5), (-14, -14)]], [[(-12, -10), (-13, 0), (-7, 14), (-2, 3), (2, 3), (7, 14), (13, 0), (12, -10), (0, -7), (-12, -10)]], [[(-22, 8), (-24, -4), (-10, -12), (12, -12), (24, -4), (22, 8), (-22, 8)], [(-8, -6), (-4, 2)], [(4, -6), (8, 2)]],
 [[(-5, -15), (5, -15), (5, -5), (15, -5), (15, 5), (5, 5), (5, 15), (-5, 15), (-5, 5), (-15, 5), (-15, -5), (-5, -5), (-5, -15)]], [[(-16, -10), (0, -16), (16, -10), (16, 10), (0, 16), (-16, 10), (-16, -10)], [(-16, -10), (0, -4), (16, -10)], [(0, -4), (0, 16)]], [[(0, 16), (0, -2)], ring(0, -7, 11)], [[(-20, 12), (-20, -12), (16, -12)], [(6, -12), (6, 2)], ring(6, 6, 4)], [ring(0, 0, 13), [(0, -8), (0, 8)], [(-5, 4), (0, 8), (5, 4)]]]
def c_shop(i, s, col=WH):
    """the back of the same paper: dark, drawn in chalk, light in the windows"""
    c = card(sw, sh, s, dark=True); l = lambda p, w_=.8, k=0, **q: line(c, p, w_, s * 3 + k, chalk=True, col=col, **q); e = 5; lt = lambda q: (fill(c, q, PALE), c.shine(q)); l([(e, sh - 4), (e, e), (sw - e, e), (sw - e, sh - 4)], .9, 1); l([(e, 50), (sw - e, 50)], .7, 2)
    [l([(x + sw / 2, y + 27) for x, y in p], .62, 20 + k) for k, p in enumerate(SIGNS[i])]
    if i == 6: q = box(24, 84, sw - 24, sh - 5); lt(q); l(q + q[:1], .8, 3); return c                                         # logistics: one wide roller door
    if i == 5: q = box(46, 84, sw - 46, sh - 5); lt(q); l(q + q[:1], .8, 3); return c                                         # healthcare: sliding doors
    q = box(18, 92, 126, 158); lt(q); l(q + q[:1], .8, 3); l([(72, 92), (72, 158)], .45, 4); q = box(144, 92, 186, sh - 5); lt(q); l(q + q[:1], .8, 5); l([(e, sh - 5), (sw - e, sh - 5)], .9, 6); return c
def c_awning(s):
    c = card(sw - 6, 52, s, dark=True); n = 8; x = np.linspace(0, sw - 6, n + 1); c.rect(-3, 42, sw, 58, 0)
    for i in range(n): c.disc((x[i] + x[i + 1]) / 2, 42, (x[1] - x[0]) / 2, ry=8); i % 2 or fill(c, box(x[i], 0, x[i + 1], 52), PALE, both=True)
    return c
def c_pool():
    """light from the shop on the ground in front of it"""
    c = P.Card(sw + 60, 150, 1.); a = np.zeros((c.H, c.W), np.float32); cv2.fillPoly(a, [np.int32(c.p([(34, 0), (sw + 26, 0), (sw + 58, 118), (2, 118)]))], 1.); a = cv2.GaussianBlur(a, (0, 0), 10) * np.linspace(1, .1, c.H)[:, None]; c.al = (a * 74).astype(np.uint8); c.front[:] = c.back[:] = (225, 236, 236); c.em = np.full((c.H, c.W), 255, np.uint8); return c
_v = {}
def var(f, *a, **k):
    q = (f.__name__, a, tuple(k.items()))
    if q not in _v: _v[q] = f(*a, **k)
    return _v[q]
C = [dict(house=var(c_house, i % 5) if i != 5 else c_house(5, True), tL=var(c_tiles, i % 3), tR=var(c_tiles, i % 3 + 20), leaf=var(c_leaf, i % 5), dark=var(c_dark, i % 4 + 40), ground=var(c_ground, i % 4 + 60), chim=var(c_chimney, i % 3 + 7), tap=var(c_tap, i % 3), handle=var(c_handle, i % 3), tap2=var(c_tap, i % 3 + 30, True), handle2=var(c_handle, i % 3 + 30, True), shop=c_shop(i, i + 80), aw=var(c_awning, i % 3 + 90), roof=var(c_dark, 95)) for i in range(10)]; POOLC = c_pool(); ROOF = card(sw, d, 77, dark=True); KIT.q = 6.; MACRO = dict(C[9], house=c_house(4), tap=c_tap(0), handle=c_handle(0), leaf=c_leaf(4)); KIT.q = 2.


# ================================================================ time: what every module does when
PEN0 = ar((2119., 1042.)); def_open = [.70 - .00062 * math.hypot(spot(i)[0] - PEN0[0], (spot(i)[1] + 150 - PEN0[1]) * 1.15) for i in range(10)]
T_OPEN = [-v for v in def_open]                                              # the wave starts at his pen and is already half way through the street in frame one
T_TURN = [S({4: 416., 3: 420.5, 2: 425., 1: 429.5, 0: 434.}[i % 5]) + (.09 if i < 5 else 0.) for i in range(10)]                       # each house goes when his hand has passed it
def bend(f, T, i): """how far the free end lags behind"""; return float(np.clip((f(T, i) - f(T - .045, i)) * .55, -.5, .5))
def p_open(T, i): return R_(90) * fold(T - T_OPEN[i], .42)
def p_turn(T, i): return R_(90) * slap(T - T_TURN[i], .44)
def awn(T, i): return R_(62) * fold(T - T_TURN[i] - .54, .30)
def lamp(T, i): return 0. if T < T_TURN[i] + .62 else 1.12
# ================================================================ the cast: paper things that live in the street
def stand(S_, c, foot, ang=0., yaw=0., roll=0., k=1., **q):
    """a card that stands on its lower edge. ang + = its top comes towards us, yaw turns it round the upright, k = size"""
    u = ar((math.cos(yaw), 0, math.sin(yaw))); v = tip(UY, ang); cr, sr = math.cos(roll), math.sin(roll); u, v = u * cr + v * sr, v * cr - u * sr; return S_.put(c, ar(foot, float) - u * c.w / 2 * k - v * c.h * k, u * k, v * k, **q)
def bar(c, a, b, t=5.): a, b = ar(a, float), ar(b, float); n = ar((-(b - a)[1], (b - a)[0])) / (np.hypot(*(b - a)) + 1e-6) * t / 2; c.poly([a + n, b + n, b - n, a - n])
def leaf_(x, y, a, L=17., B=6.): ca, sa = math.cos(a), math.sin(a); return [(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in ((0, 0), (.3 * L, -B), (.68 * L, -.82 * B), (L, 0), (.68 * L, .82 * B), (.3 * L, B))]
def c_leaves(s, iw, ih, B_, L=34., vein=1.):
    """branches B_ = [(points, how many leaves, when it starts)], big leaves cut out and folded over: they show the dark back of the paper. birth = when each one comes"""
    c = card(iw, ih, s, dark=True, clear=True); r = np.random.default_rng(s); c.birth = np.full((c.H, c.W), 255, np.uint8); Q = []
    for pts, n, b0 in B_:
        q = K.smooth(K.resample(ar(pts, float), 2.), 6); m = len(q)
        for j in range(12): a, e = q[m * j // 12], q[min(m - 1, m * (j + 1) // 12)]; t = c.al; c.al = np.zeros_like(t); bar(c, a, e, 5.4); k = c.al > 60; c.al = np.maximum(t, c.al); c.birth[k] = np.minimum(c.birth[k], int((b0 + (1 - b0) * j / 12) * 225))
        for j in range(n): u = (j + .8) / (n + .2); i = min(m - 3, int(u * (m - 1))); d_ = q[i + 2] - q[max(0, i - 2)]; Q.append((b0 + (1 - b0) * u, *q[i], math.atan2(d_[1], d_[0]) + (.95 if j % 2 else -.95) * (.35 if j == n - 1 else 1.), r.uniform(.82, 1.12)))
    for b, x, y, a, z in sorted(Q, key=lambda q: -q[0]): p_ = leaf_(x, y, a, L * z, L * .33 * z); c.poly(p_); c.poly(p_, int(b * 230) + 4, c.birth); fill(c, p_, P.DARK); r.random() < vein and line(c, [p_[0], ar(p_[0]) * .15 + ar(p_[3]) * .85], .5, int(x), chalk=True, a=.55)
    o = cv2.GaussianBlur(np.roll(c.al, (8, 5), (0, 1)), (0, 0), 5) * .40; n = c.al < 20; c.birth[n] = cv2.erode(c.birth, np.ones((21, 21), np.uint8))[n]; c.al = np.maximum(c.al, o.astype(np.uint8)); return c
IW, IH = bw + 60, g + h + 34
IVB = [[([(44, 218), (40, 170), (58, 128), (46, 92), (74, 62)], 7, 0.), ([(212, 218), (206, 176), (192, 150), (204, 118)], 4, .25)], [([(206, 218), (212, 172), (190, 132), (206, 98), (172, 66)], 7, .05), ([(40, 218), (48, 186), (40, 156)], 3, .4)], [([(120, 218), (96, 186), (62, 176), (48, 140), (62, 104)], 7, 0.), ([(120, 218), (156, 192), (200, 184), (212, 150)], 5, .2)]]
IVY = [c_leaves(300 + i, IW, IH, IVB[i]) for i in range(3)]
# ---- the snail: the only one who has the time
def c_snail():
    b = card(204, 78, 400, dark=True, clear=True); o = [(3, 74), (18, 64), (58, 56), (118, 54), (148, 48), (160, 28), (172, 15), (187, 15), (197, 27), (195, 46), (181, 64), (162, 74)]; b.poly(K.smooth(K.resample(ar(o + o[:1], float), 2.), 3)); line(b, K.smooth(K.resample(ar(o + o[:1], float), 2.), 3) * (.965, .93) + (3.4, 3), .55, 1, chalk=True); line(b, [(180, 47), (188, 45), (193, 39)], .55, 2, chalk=True)
    s = card(112, 112, 401, dark=True, clear=True); s.disc(56, 56, 55); t = np.linspace(0, 1, 90); ro = 50 * (1 - t) ** .8 + 3; line(s, np.stack([56 + ro * np.cos(t * 17 + 1.2), 56 + ro * np.sin(t * 17 + 1.2)], 1), .8, 3, chalk=True); line(s, ring(56, 56, 51), .7, 4, chalk=True)
    e = card(20, 48, 402, dark=True, clear=True); e.disc(10, 10, 9.5); bar(e, (10, 12), (10, 48), 6.5); fill(e, ring(10, 10, 7.4), (236, 242, 242)); fill(e, ring(11.6, 10, 3.6), (30, 22, 18)); return b, s, e
SNB, SNS, SNE = c_snail()
def snail(S_, x, y, z, T, o, look_=0., pull=0., k=1.):
    """x = its middle. look_ = eyes up (radians back), pull 0..1 = eyes drawn in"""
    st = 1 + .045 * math.sin(T * 5.2); wd = SNB.w * k * st; S_.put(SNB, (x - wd / 2, y - SNB.h * k, z), UX * k * st, UY * k, order=o + 1)
    S_.put(SNS, (x - wd / 2 + 38 * k * st, y - 134 * k, z - 5), UX * k, UY * k, order=o)
    for j, dx in enumerate((168, 184)): a = .16 + .12 * j - look_ + .06 * math.sin(T * 3.1 + j * 2); L_ = 1 - .82 * pull; v = ar((-math.sin(a), math.cos(a), 0)); u = ar((math.cos(a), math.sin(a), 0)); f = ar((x - wd / 2 + dx * k * st, y - 60 * k, z - 2 - j * 2)); S_.put(SNE, f - u * 10 * k - v * 48 * k * L_, u * k, v * k * max(.1, L_), order=o + .5 - j)
# ---- roofs of the 1990s and of the 2000s
def c_antenna():
    c = card(92, 96, 410, dark=True, clear=True); E_ = [((46, 95), (46, 6), 8), ((3, 24), (89, 18), 7)] + [((x, 21.5 - l), (x, 21.5 + l), 6.4) for x, l in ((8, 19), (26, 17), (42, 15), (58, 13), (72, 11), (85, 9))]
    for a, b, t in E_: bar(c, a, b, t)
    for a, b, t in E_: line(c, [a, b], .42, 1, chalk=True, both=True)
    return c
def c_dish():
    c = card(188, 206, 411, dark=True, clear=True); m = ar((92., 86.)); Q_ = ar([[.88, .47], [-.47, .88]]); el = lambda r: (ring(0, 0, r, ry=r * .80)) @ Q_ + m; bar(c, m, (92, 206), 17); c.poly(el(82)); bar(c, m, (172, 26), 7); c.disc(174, 24, 12); line(c, [m + (0, 70), (92, 204)], .8, 1, chalk=True)
    fo = ar((170, 28.)); line(c, el(76), 1.2, 7, chalk=True); fill(c, np.r_[el(70)[:20], (el(70)[:20] * .5 + m * .5 + (-22, 14))[::-1]], (66, 60, 55))
    for q_ in (el(74)[4], el(74)[27], el(74)[36], m): line(c, [q_, fo], .85, int(q_[0]), chalk=True)
    c.disc(*fo, 13); fill(c, ring(*fo, 10), PALE); return c
ANT, DISH = c_antenna(), c_dish()
# ---- one coin, one door
def c_coin():
    c = card(56, 56, 412, dark=True, clear=True); c.disc(28, 28, 27); line(c, ring(28, 28, 23.5), .85, 1, chalk=True, col=GRN, both=True); line(c, [(37, 19), (30, 15), (21, 17), (20, 24), (28, 28), (36, 32), (35, 39), (27, 42), (18, 38)], .75, 2, chalk=True, col=GRN, both=True); line(c, [(28, 10), (28, 46)], .55, 3, chalk=True, col=GRN, both=True); return c
COIN = c_coin(); DOOR = card(32, 64, 413); line(DOOR, box(3, 3, 29, 62) + [(3, 3)], .7, 1); line(DOOR, [(24, 34), (25, 36)], .8, 1); INSIDE = card(46, 78, 414, dark=True)
def c_drop(): c = P.Card(26, 36, 9.); c.al[:] = 0; q = np.r_[[(13, 1)], ring(13, 23, 11.5, -35, 215, 22)]; c.poly(q); c.front[:] = c.back[:] = (96, 196, 66); fill(c, ring(9.5, 24, 3.2), (190, 236, 178), both=True); c.em = np.full((c.H, c.W), 120, np.uint8); return c
DROP = c_drop(); PUDDLE = P.Card(60, 40, 2.); PUDDLE.al[:] = 0; PUDDLE.disc(30, 20, 29, ry=19); PUDDLE.front[:] = PUDDLE.back[:] = (96, 196, 66)
# ---- the pull strip
def c_strip(L=1420.):
    c = card(L, 40, 415); c.front[:] = cv2.resize(CLEAN[1700:1740, 1760:3020], (c.W, c.H)); c.birth = np.tile(np.linspace(0, 250, c.W)[None], (c.H, 1)).astype(np.uint8); line(c, [(6, 6), (L - 6, 7)], .7, 1); line(c, [(6, 34), (L - 6, 33)], .7, 2); line(c, [(6, 6), (6, 34)], .7, 3)
    for x in np.arange(34, L, 92): line(c, [(x + 16, 12), (x, 20), (x + 16, 28)], .75, int(x))
    return c
STRIP = c_strip()


# ================================================================ acting: when every thing does what (reel seconds, from his words and his hands)
W10, JIT = S(2004), [.00, .03, -.02, .05, .01, .04, -.01, .02, .06, .0]
def tapturn(T, i): return 2 * pi * 1.5 * out((T - W10 - .05 * i) / .75, 3) + (2 * pi * .5 * out((T - S(2060)) / .35, 3) if i == 9 else 0.)                 # all ten are turned on, one after the other. Nothing. One of them tries again
def ivy(T, i): return 0. if T >= S(232) else .92 * ease((T - S(2116) - .10 * ((i * 7) % 10) / 3) / (S(2218) - S(2116))) * (.72 + .28 * ((i * 3) % 4) / 3) if T > S(2116) else 0.
def fold1(T, t0, i=0, dt=.035): return fold(T - t0 - dt * (i % 5 + (i // 5) * 1.6), .30)
def antenna(T, i): return 0.
def dish(T, i): return fold(T - S(38), .34) if T < S(232) and i == 2 else 0.                 # one of them has a dish now
def lean(T, i):
    """they bend over the edge to read what he is writing; when the line under it is finished they jump back"""
    if S(1940) < T < S(1976): u = T - S(1944) - .03 * ((i * 7) % 5); return -R_(9) * math.exp(-u * 5.5) * math.sin(min(1., u / .07) * pi / 2) if u > 0 else 0.                 # they have heard that word
    t0 = S(262) + .10 * (4 - i % 5) + (.15 if i < 5 else 0); up = S(405) + .02 * (i % 5); q = R_(15) * fold(T - t0, .5) * (1 - ease((T - up) / .09)); return q + R_(1.6) * math.sin(T * 5.3 + i * 1.7) * float(t0 < T < up) - R_(5) * math.exp(-max(0, T - up) * 6) * math.sin(min(1, max(0, (T - up) / .1)) * pi / 2) * float(T > up)
def ledge(i, x, z, y=0.): """a point on the ground of house i: x from its middle, z from the board, y up"""; cx, yg = spot(i); return ar((cx + x, yg - y, z))
HERO, SHOP = 9, dict(health=5, truck=6, hedge=7, crane=8); SN = 6                       # the first deal; the four trades; the one that is snatched up
def wait_(T, i):
    """at the end all of them stretch towards his hand: (lean, roll, hop)"""
    if T < CUT[1755] or T > END + 1: return 0., 0., 0.
    if T >= LAST: return R_(5) * math.exp(-(T - LAST) * 3), 0., 0.
    k = ease((T - CUT[1755] - .25 - .05 * i) / .4); hx = hand(srcf(T))[0]; r = np.clip((hx - spot(i)[0]) / 900., -1, 1) * R_(9); hop = abs(math.sin((T - CUT[1755]) * 7.5 + i * 1.9)) ** 1.5 * 13 * k * (1 if T < S(1857) else math.exp(-(T - S(1857)) * 6)); return R_(9) * k, r * k, hop


def leafs(S_, c, o, p, k, order, off=0., **q):
    """a leaf hinged at o. k = how much it bends while it moves, off = in front of (+) or behind (-) its middle"""
    if abs(k) < .012: S_.put(c, o + off * np.cross(UX, A(p)), UX, A(p), order=order, **q); return
    y = [0, 90, 180, D]; x = ar(o, float)
    for j in range(3): v = A(p - k * j); S_.put(c.part(y[j], y[j + 1]), x + off * np.cross(UX, v), UX, v, order=order + .01 * j, **q); x = x + v * (y[j + 1] - y[j])
def module(S_, T, i, o):
    c = MACRO if i == 9 and framing(T)[2] > 5 else C[i]; cx, yg = spot(i); p2 = p_open(T, i); tn = p_turn(T, i); p1 = p2 + tn; a, b = A(p1), A(p2); H_ = ar((0, yg, 0.)); x0 = cx - W / 2 + 1.5; k1 = bend(lambda t, i: p_open(t, i) + p_turn(t, i), T, i); k2 = bend(p_open, T, i); X = lambda v: ar((v, 0, 0.)); gone = T > T_TURN[i] + .85; S_.gone = gone
    if not gone:                                                            # ---- the house: its wall stays upright, the roof is hinged on the slopes of the gable and folds back while the wall comes out
        ft = H_ + d * a + ((ar((40., 6., 236.)) * (1 - ease((T + .05) / .27))) if i == SN and T < .3 else 0.); ln = lean(T, i); loc = lambda v: ft + X(cx) + tip(v, ln); q = loc((-bw / 2, -h - g, 0)); up = tip(UY, ln); S_.put(c['house'], q, UX, up, order=o + 5); cs = 1 if i % 2 else -1
        for s, k in ((-1, 'tL'), (1, 'tR')): sl = ar((s * math.cos(AL), math.sin(AL), 0)); nr = ar((s * math.sin(AL), -math.cos(AL), 0)); v = tip(nr * -abs(math.cos(p1)) - UZ * math.sin(p1), ln); ap = ar((0, -h - g, 0.)); S_.put(c[k], loc(ap if s > 0 else ap + sl * SL), tip(sl if s > 0 else -sl, ln), v, order=o + 4)
        op = max(0., math.sin(p1)); op > .3 and S_.put(c['chim'], loc((cs * 46 - 12, -h - g - 2 - 10 * op, -d * .5 * op)), UX, up, order=o + 4.5)
        an, di, iv = antenna(T, i), dish(T, i), ivy(T, i)
        if an > .02: stand(S_, ANT, loc((-cs * 30, -h - g + 22, -d * .45)), ln - R_(90) * (1 - an), order=o + 4.4)
        if di > .02: t = T - S(75); se = .34 * math.sin(max(0., t) * 5.2) * math.exp(-max(0., t) * 1.1) * float(t > 0); stand(S_, DISH, loc((-6, -h - g + 26, -d * .4)), ln - R_(92) * (1 - di), roll=se, k=.98, order=o + 4.6)
        if i == 5: do = door(T); S_.put(INSIDE, loc((-23, -74, -5)), UX, up, order=o + 4.8, edge=None, cast=False); S_.put(DOOR, loc((-16, -66, .8)), tip((math.cos(do), 0, math.sin(do)), ln), up, order=o + 5.1)
        S_.put(c['tap'], loc((bw / 2 - ov - 1, -h + 2, -3)), UX, up, order=o + 5.2); ha = tapturn(T, i); S_.put(c['handle'], loc((bw / 2 - ov + 21 - 23 * math.cos(ha), -h + 2, -3 + 23 * math.sin(ha))), tip((math.cos(ha), 0, -math.sin(ha)), ln), up, order=o + 5.4, edge=None)
        if iv > .02: S_.put(IVY[i % 3], loc((-IW / 2, -h - g - 34, 6)), UX, up, order=o + 5.6, edge=None, grow=iv)
        leafs(S_, c['leaf'], H_ + X(x0), p1, k1, o + 3)
    if tn > .02:                                                            # ---- the shop: stands between the back of the first leaf and the second leaf, all of it dark paper
        over = np.cross(UX, a) @ (eye(T) - H_) < 0; so = o if over else o - 9; leafs(S_, c['dark'], H_ + X(x0), p1, k1, o + 3.2 if over else o + 2.9, off=-2.2); leafs(S_, c['ground'], H_ + X(x0) + (0, 1.2, 0), p2, k2, o - 12); lp = lamp(T, i); gr = ground(T, i)
        if gr > .01: S_.put(GREEN, H_ + X(x0) - UY * 1.0, UX, b, order=o - 11.5, edge=None, cast=False, grow=gr, glow=.9)
        if not over or T >= S(1857) and i == SN: return
        wl, wr, hop = wait_(T, i); tl = pi - p1 + wl; f2 = H_ + d * b + X(cx) - UY * hop; cr, sr = math.cos(wr), math.sin(wr); rt = lambda v: tip((v[0] * cr - v[1] * sr, v[0] * sr + v[1] * cr, v[2]), tl); loc = lambda x, y, z=0.: f2 + rt((x, -y, z)); u, v = rt(UX), rt(UY); shop(S_, T, i, so, loc, u, v, tn, lp, b)
        if lp and tn > 1.2: S_.put(POOLC, H_ + d * b + X(cx - sw / 2 - 30) - UY * 1.4, UX, b, order=o - 11, glow=.92, edge=None, cast=False)
def shop(S_, T, i, so, loc, u, v, tn, lp, b=UZ):
    c = C[i]; S_.put(c['shop'], loc(-sw / 2, sh), u, v, order=so + 7, glow=max(lp, .30)); aw = awn(T, i); wide = i in (SHOP['health'], SHOP['truck']); tn < 1.5 and S_.put(ROOF, loc(-sw / 2, sh - 52), u, -b, order=so + 6, edge=None)
    S_.put(c['aw'], loc(-sw / 2 + 3, sh - 53, 2.5), u, v * math.cos(aw) + np.cross(u, v) * math.sin(aw), order=so + 8)
    if tn > .5: m = -1 if i == HERO else 1; tc = TAPL if m < 0 else c['tap2']; S_.put(tc, loc(sw / 2 - 2 if m > 0 else -sw / 2 - 60, 100, -2), u, v, order=so + 7.2); ha = tap2(T, i); hx = m * (sw / 2 + 20); S_.put(c['handle2'], loc(hx - 23 * math.cos(ha), 100, 23 * math.sin(ha)), u * math.cos(ha) - np.cross(u, v) * math.sin(ha), v, order=so + 7.3, edge=None)
    if tn > 1.2: trades(S_, T, i, so, loc, u, v)
def door(T): return R_(112) * fold(T - S(138), .35) if T < S(232) else 0.


# ---- the four trades, one fold for every word
TH, TT, TL, TC = S(571), S(587), S(628), S(656)
def c_door2(m): c = card(60, 100, 500 + m, dark=True); line(c, box(4, 4, 56, 96) + [(4, 4)], .7, 1, chalk=True); fill(c, box(12, 12, 48, 66), (70, 66, 62)); line(c, box(12, 12, 48, 66) + [(12, 12)], .5, 2, chalk=True); line(c, [((50 if m == 0 else 10), 40), ((50 if m == 0 else 10), 62)], .7, 3, chalk=True); return c
DR = [c_door2(0), c_door2(1)]
def c_cross(): c = card(58, 58, 510, clear=True); q = ar([(-1, -3), (1, -3), (1, -1), (3, -1), (3, 1), (1, 1), (1, 3), (-1, 3), (-1, 1), (-3, 1), (-3, -1), (-1, -1)]) * 9 + 29; c.poly(q); c.front[:] = c.back[:] = PALE; c.shine(q); return c
CROSS = c_cross()
def c_roller(): c = card(sw - 46, 100, 511, dark=True); [line(c, [(3, y), (sw - 49, y)], .5, int(y), chalk=True, a=.8) for y in np.arange(9, 98, 12)]; c.birth = np.tile(np.linspace(0, 250, c.H)[:, None], (1, c.W)).astype(np.uint8); return c
ROLL = c_roller()
def c_truck():
    L, B_, H1 = 156., 64., 84.; s = card(L, H1, 520, dark=True, clear=True); s.poly([(0, 4), (106, 4), (106, 24), (134, 24), (153, 48), (153, 72), (0, 72)]); [s.disc(x, 72, 11.5) for x in (26, 124)]; l = lambda p, w_=.75, k=0: line(s, p, w_, 30 + k, chalk=True, both=True); l([(3, 7), (103, 7), (103, 69), (3, 69), (3, 7)], .8, 1); l([(106, 27), (133, 27), (150, 49), (150, 69), (106, 69)], .8, 2)
    q = [(113, 33), (130, 33), (142, 49), (113, 49)]; fill(s, q, PALE, both=True); [l(ring(x, 72, 8.5), .8, int(x)) for x in (26, 124)]; [fill(s, ring(x, 72, 3), PALE, both=True) for x in (26, 124)]; l([(18, 38), (62, 38)], .9, 5); l([(50, 27), (62, 38), (50, 49)], .9, 6)
    f = card(B_, H1, 521, dark=True, clear=True); f.poly([(0, 24), (B_, 24), (B_, 72), (0, 72)]); f.poly([(0, 4), (B_, 4), (B_, 26), (0, 26)]); [f.rect(x, 70, x + 11, 83) for x in (4, B_ - 15)]; line(f, box(3, 7, B_ - 3, 70) + [(3, 7)], .75, 1, chalk=True); line(f, [(3, 25), (B_ - 3, 25)], .6, 2, chalk=True); q = box(9, 31, B_ - 9, 49); fill(f, q, PALE); [fill(f, ring(x, 60, 4.6), (235, 250, 250)) for x in (13, B_ - 13)]; [f.shine(ring(x, 60, 5)) for x in (13, B_ - 13)]
    t = card(106, B_, 522, dark=True); line(t, box(3, 3, 103, B_ - 3) + [(3, 3)], .7, 1, chalk=True); t2 = card(48, B_, 523, dark=True); r = card(B_, 72, 524, dark=True); line(r, box(3, 3, B_ - 3, 69) + [(3, 3)], .7, 1, chalk=True); return s, f, t, t2, r
TRUCK = c_truck()
def truck(S_, x, y, z, th, o):
    """a box on wheels: th = 0 comes towards us, 90 degrees drives to the right"""
    s, f, t, t2, r = TRUCK; fw = ar((math.sin(th), 0, math.cos(th))); rt = ar((math.cos(th), 0, -math.sin(th))); L, B_, H1 = s.w, f.w, s.h; m = ar((x, y - H1, z)) - fw * L / 2
    P_ = [(r, m + fw * 1 - rt * B_ / 2 + rt * B_, -rt, UY), (s, m + rt * B_ / 2 + fw * L, -fw, UY), (s, m - rt * B_ / 2, fw, UY), (t, m + rt * B_ / 2 + UY * 4, fw, -rt), (t2, m + rt * B_ / 2 + UY * 24 + fw * 106, fw, -rt), (f, m - rt * B_ / 2 + fw * (L - 3), rt, UY)]
    for k, (c, o_, u, v) in enumerate(P_): S_.put(c, o_, u, v, order=o + .1 * k, glow=1.2)
def c_clump(s): return c_leaves(s, 62, 58, [([(31, 56), (28 + s % 4 * 3, 30), (32, 12)], 4, 0.)], 28.)
CL = [c_clump(530 + i) for i in range(4)]
def c_shag():
    r = np.random.default_rng(4); c = c_leaves(540, 230, 158, [([(x, 156), (x + r.uniform(-16, 16), 112), (x + r.uniform(-26, 26), 156 - t)], 5, 0.) for x, t in zip(np.linspace(26, 204, 11), (74, 104, 122, 108, 132, 118, 136, 112, 126, 98, 70))], 36., .34); c.birth = np.tile(np.linspace(250, 0, c.W)[None], (c.H, 1)).astype(np.uint8); return c
def c_neat(w_, h_, s): c = card(w_, h_, s, dark=True); r = np.random.default_rng(s); [line(c, [(x, y), (x + 9 * math.cos(a), y + 9 * math.sin(a))], .4, int(x), chalk=True, a=.5) for x, y, a in zip(r.uniform(8, w_ - 14, 22), r.uniform(9, h_ - 12, 22), r.uniform(0, 6, 22))]; line(c, box(3, 3, w_ - 3, h_ - 3) + [(3, 3)], .75, 2, chalk=True); return c
SHAG, NEAT, NEATT = c_shag(), c_neat(168, 62, 541), c_neat(168, 44, 542)
def lattice(L, w_, s, n):
    c = card(w_, L, s, dark=True, clear=True); c.front[:] = c.back[:] = (196, 203, 202); bar(c, (4, 0), (4, L), 7); bar(c, (w_ - 4, 0), (w_ - 4, L), 7); y = np.linspace(3, L - 3, n + 1)
    for j in range(n): a, b = ((4, y[j]), (w_ - 4, y[j + 1])) if j % 2 else ((w_ - 4, y[j]), (4, y[j + 1])); bar(c, a, b, 5.)
    bar(c, (0, 3), (w_, 3), 6); bar(c, (0, L - 3), (w_, L - 3), 6); return c
MAST, JIB = lattice(330., 34., 550, 9), lattice(222., 28., 551, 7); WALL = card(118, 66, 552, dark=True); line(WALL, box(4, 4, 114, 62) + [(4, 4)], .8, 1, chalk=True); [(fill(WALL, q, PALE), WALL.shine(q), line(WALL, q + q[:1], .6, 3, chalk=True)) for q in (box(16, 18, 48, 46), box(70, 18, 102, 46))]
def trades(S_, T, i, so, loc, u, v):
    n = np.cross(u, v)
    if i == SHOP['health']:
        k = fold(T - TH, .4) * 52
        for m in (0, 1): S_.put(DR[m], loc((-60 if m == 0 else 0) + (-k if m == 0 else k), 104, 1.5), u, v, order=so + 7.1)
        q = fold(T - TH - .10, .32); q > .02 and stand(S_, CROSS, loc(0, sh - 2, -8), -R_(90) * (1 - q), order=so + 6.5, glow=1.15)
    if i == SHOP['truck']: S_.put(ROLL, loc(-(sw - 46) / 2, 104, 1.5), u, v, order=so + 7.1, grow=1 - .9 * ease((T - TT) / .22), edge=None)
    if i == SHOP['hedge']:
        k = ease((T - TL - .06) / .30); cx, yg = spot(i); S_.put(NEATT, loc(-84, 62, 78), u, n, order=so + 8.4); S_.put(NEAT, loc(-84, 62, 122), u, v, order=so + 8.5); S_.put(SHAG, loc(-115, 154, 128), u, v, order=so + 8.6, edge=None, grow=1 - k)
        for j in range(12):
            t = T - TL - .06 - .30 * j / 12
            if 0 < t < 1.1: r = np.random.default_rng(j); x = -95 + 190 * j / 11; y0 = 74 + r.uniform(0, 56); y = y0 + r.uniform(60, 190) * t - 900 * t * t; z = 134 + r.uniform(30, 150) * t; y > -260 and stand(S_, CL[j % 4], (cx + x + r.uniform(-50, 80) * t, yg - y, z), 0, 0, r.uniform(-5, 5) * t, k=r.uniform(.6, 1.), order=so + 9.5, edge=None)
    if i == SHOP['crane']:
        q = fold(T - TC, .46); j = fold(T - TC - .30, .5)
        if q > .02:
            b = loc(-130, 0, 156); a = R_(88) * (1 - q); stand(S_, MAST, b, a, order=so + 5); top = b + tip((0, -322, 0), a); r = R_(90) * (1 - j)
            if q > .6: ju = ar((math.cos(r), -math.sin(r) * .98, .05)); S_.put(JIB, top + (0, 12, 3) - ju * 46, ar((-ju[1], ju[0], 0)) * 1., ju, order=so + 5.2); hk = top + ju * 122 + (0, 16, 4); dr = 60 + 150 * ease((T - TC - .55) / .35) - 118 * ease((T - TC - 1.05) / 1.2); S_.hook = (hk, hk + (0, dr, 0)); sw_ = .10 * math.sin((T - TC) * 4.) * math.exp(-max(0, T - TC - 1.2) * .5); j > .6 and T > TC + .55 and S_.put(WALL, hk + ar((-59 + 30 * sw_, dr, 8)), ar((math.cos(sw_), math.sin(sw_), 0)), ar((-math.sin(sw_), math.cos(sw_), 0)), order=so + 9, glow=1.1)
    if i == HERO: hero(S_, T, so, loc, u, v)


# ---- the first deal
CF, EQ, NI, DAY, BOOM = S(809), S(876), S(1044), S(1082), S(1248)
def mirror(c): m = P.Card(c.w, c.h, c.q, c.front[:, ::-1].copy(), c.back[:, ::-1].copy()); m.al = c.al[:, ::-1].copy(); return m
TAPL = mirror(c_tap(31, True))
def tap2(T, i): return 2 * pi * 1.25 * out((T - CF + .12) / .5, 3) if i == HERO else 0.
def c_green():
    c = P.Card(W - 3, D, 1.5); x, y = np.meshgrid(np.linspace(0, W - 3, c.W), np.linspace(0, D, c.H)); c.front[:] = c.back[:] = (86, 176, 58); r = np.random.default_rng(3); c.front[:] = (c.front + cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (c.H // 2, c.W // 2)), (0, 0), 1.), (c.W, c.H))[..., None] * 6).clip(0, 255); q = np.hypot((x - W / 2 + 40) / 1.0, (y - d) / 1.25); c.birth = (q / q.max() * 240).astype(np.uint8); c.em = np.full((c.H, c.W), 90, np.uint8); [line(c, [(2, y_), (W - 5, y_)], .75, int(y_), chalk=True) for y_ in (d + 70, D - 7)]; [line(c, [(x_, D - 62), (x_ + 78, D - 62)], .7, int(x_), chalk=True) for x_ in (28, 164)]; return c
GREEN = c_green(); MORE = S(1326)
def ground(T, i): return ease((T - EQ) / .55) if i == HERO else 0.
def c_floor(col=WH):
    c = card(sw, 132, 560, dark=True); line(c, [(5, 130), (5, 5), (sw - 5, 5), (sw - 5, 130)], .9, 1, chalk=True, col=col)
    for k, q in enumerate((box(22, 34, 82, 100), box(sw - 82, 34, sw - 22, 100))): fill(c, q, PALE); c.shine(q); line(c, q + q[:1], .7, 5 + k, chalk=True, col=col); x = (q[0][0] + q[1][0]) / 2; line(c, [(x, q[0][1]), (x, q[2][1])], .45, k, chalk=True, col=col)
    return c
def rising(c): c.birth = np.tile(np.linspace(240, 0, c.H)[:, None], (1, c.W)).astype(np.uint8); return c
FL, FLG, SHOPG = c_floor(), rising(c_floor(GRN)), rising(c_shop(9, 89, GRN))
def c_solar(): c = card(92, 52, 561, dark=True); c.front[:] = (74, 52, 40); line(c, box(3, 3, 89, 49) + [(3, 3)], .7, 1, chalk=True); [line(c, [(x, 3), (x, 49)], .4, int(x), chalk=True) for x in (25, 46, 67)]; line(c, [(3, 26), (89, 26)], .4, 5, chalk=True); return c
def c_cog():
    c = card(80, 80, 562, dark=True, clear=True); q = []
    for k in range(10): a = 2 * pi * k / 10; q += [(40 + r * math.cos(a + e), 40 + r * math.sin(a + e)) for r, e in ((29, -.2), (38, -.13), (38, .13), (29, .2))]
    c.poly(q); c.disc(40, 40, 9, 0); line(c, q + q[:1], .7, 1, chalk=True); line(c, ring(40, 40, 13), .6, 2, chalk=True); return c
SOLAR, COG = c_solar(), c_cog(); INNO, OPTI = S(1208), S(1224)
def hero(S_, T, so, loc, u, v):
    b = fold(T - BOOM, .40); up = 0.
    if b > .01: up = 126 * b; S_.put(FL, loc(-sw / 2, sh - 4 + up, -1), u, v, order=so + 6.8, glow=1.12); mo = (T - MORE) / .7; mo > 0 and (S_.put(SHOPG, loc(-sw / 2, sh, .6), u, v, order=so + 7.05, glow=1.12, edge=None, grow=ease(mo * 1.25)), S_.put(FLG, loc(-sw / 2, sh - 4 + up, -.4), u, v, order=so + 6.85, glow=1.12, edge=None, grow=ease(mo * 1.25 - .5)))          # the second floor slides up from behind the front
    p, q = fold(T - INNO, .34), fold(T - OPTI, .34); top = sh - 6 + up
    if p > .02: stand(S_, SOLAR, loc(-46, top, -14), -R_(90) * (1 - p) - R_(24) * p, order=so + 6.5)
    if q > .02: a = 2.4 * max(0., T - OPTI) + .0; r = 40 * q; o = loc(58, top + 26 * q, -10); cu, cv_ = ar((math.cos(a), math.sin(a), 0)), ar((-math.sin(a), math.cos(a), 0)); S_.put(COG, o - (cu + cv_) * r, cu * q, cv_ * q, order=so + 6.4)


# ================================================================ the whole picture
def eye(T): return ar((XC + 170 * math.sin(T * .42 + .4), -1070 + 60 * math.sin(T * .31), 2500.))
def drop(S_, T):
    """one drop, from one tap"""
    a, b, f = S(2062), S(2086), .19; x = spot(9)[0] + bw / 2 - ov - 1 + 41; yg = spot(9)[1]; y = yg - h + 2 + 55
    if a < T < b + f: k = 1.12 * ease((T - a) / (b - a)) ** .8; z = d - 3; dy = 0 if T < b else (yg - 34 * k - y) * ((T - b) / f) ** 2; wob = .05 * math.sin(T * 31) * float(T < b); S_.put(DROP, (x - 13 * k * (1 - wob), y - 3 * k + dy, z + 1), UX * k * (1 - wob), UY * k * (1 + wob + .22 * float(T > b)), order=106, glow=1., edge=None)
    if b + f <= T < CUT[16] + 1: k = 1.25 * fold(T - b - f, .22); S_.put(PUDDLE, (x - 30 * k, yg - 1.4, d + 14 - 20 * k), UX * k, UZ * k, order=103.5, glow=.8, edge=None, cast=False)
def coin(S_, T):
    """fair is fair: one coin rolls out of one door"""
    t = T - S(143); cx, yg = spot(5)
    if not 0 < t < 5.5: return
    p = min(1., t / .34); z = lerp(d - 4, 196, ease(p)); hop_ = 30 * math.sin(pi * min(1, t / .30)) + 9 * abs(math.sin(pi * min(1, max(0, (t - .30) / .2)))); x = 34 + 118 * out((t - .22) / 1.05, 2) if t > .22 else 34 * ease(t / .22); a = (x - 0) / 27.; k = 1.; cu, cv_ = ar((math.cos(a), math.sin(a), 0)), ar((-math.sin(a), math.cos(a), 0)); S_.put(COIN, ar((cx + x, yg - 27 - hop_, z)) - (cu + cv_) * 28, cu, cv_, order=107, glow=1.)
def strip(S_, T):
    if not CUT[315] <= T < S(480): return
    sl = ar((2966., 1330.)); f = srcf(T) + (T * F - round(T * F)); L = 74.; e = sl - (L, 0)
    if S(411) <= T < S(445): e = hand(int(f)) + (0, 26); L = np.hypot(*(sl - e))
    elif T >= S(445): m = hand(445) + (0, 26); q = fold(T - S(445), .16); e = m + (sl - (74, 0) - m) * min(1.06, q); L = np.hypot(*(sl - e))
    u = (sl - e) / L; v = ar((-u[1], u[0])); S_.hole(sl[0] - 4, sl[1] - 36, sl[0] + 7, sl[1] + 36); S_.put(STRIP, (*(e - v * 20), 7), (*u, 0), (*v, 0), order=90, grow=min(1., (250 * (L + 1) / STRIP.w + 5) / 262), edge=None)
TIP = ar([(1853, 1790, 1500), (1855, 1890, 1190), (1857, 1961, 920), (1859, 1914, 819), (1861, 1914, 811), (1863, 1938, 1014), (1865, 1922, 1248), (1867, 1899, 1560)], float)          # the tip of the marker in his picture
PEN = ar([(956, 2651, 1341), (966, 2697, 1338), (976, 2632, 1377), (986, 2629, 1360), (996, 2621, 1358), (1006, 2656, 1450)], float)          # where the wire lies on it while it is level in the air
def on_pen(K_, f): f = float(f); return ar([np.interp(f, K_[:, 0], K.smooth(K_[:, 1:], 1)[:, j] if len(K_) > 6 else K_[:, 1 + j]) for j in (0, 1)])
def unproj(T, q, z): """canvas-independent: the place at height z that is seen at board point q"""; e = eye(T); return e[:2] + (ar(q, float) - e[:2]) * (e[2] - z) / e[2]
def hanging(T):
    """-> (hook on the board plane as it is seen, z, swing, turn, size) of the shop that he has taken"""
    A_ = np.linalg.inv(B.pose(T)); f = srcf(T) + (T * F - round(T * F)); q = on_pen(TIP if T < LAST else PEN, f); q = A_[:2, :2] @ q + A_[:2, 2]; t = T - LAST
    if T < LAST: return q, 170., R_(-16) * math.sin(min(1., (T - S(1857)) / .2) * pi / 2), 0., 1.06
    return q, 230., R_(21) * math.exp(-t * 1.5) * math.cos(t * 6.6 + .3), pi * ease((t - .78) / .52), 1.16
def snatch(S_, T):
    """his real hand takes one of them"""
    if not S(1857) <= T <= END + 1: return
    q, z, sw_, yw, k = hanging(T); L_ = 74. * k; h0 = ar((*unproj(T, q, z), z)); m = ar((-math.sin(sw_), math.cos(sw_), 0)); cy_, sy_ = math.cos(yw), math.sin(yw); r_ = ar((math.cos(sw_), math.sin(sw_), 0)); u = r_ * cy_ - UZ * sy_; n = r_ * sy_ + UZ * cy_; v = m; e = 1. if T >= LAST else ease((T - S(1857)) / .10); cx, yg = spot(SN); home = ar((cx, yg - sh, d)); top = home * (1 - e) + (h0 + m * L_) * e; k = 1 + (k - 1) * e; loc = lambda x, y, z_=0.: top + (u * x + v * (sh - y) + n * z_) * k
    if yw < pi / 2: shop(S_, T, SN, 300., loc, u * k, v * k, pi / 2, 1.12); return
    S_.put(C[SN]['house'], loc(bw / 2, h + g + 4, -7), -u * k, v * k, order=298); [S_.put(C[SN][n_], loc(a_[0], h + g + 4 - a_[1], -7), v_, n * -k * .55, order=297) for n_, a_, v_ in (('tL', (bw / 2, g), (u * -math.cos(AL) - v * math.sin(AL)) * k), ('tR', (0, 0), (u * -math.cos(AL) + v * math.sin(AL)) * k))]
def wires(c, T):
    """thin wire over the real marker: the front half of the loop passes in front of it"""
    if not S(1858) <= T <= END + 1: return
    q, z, sw_, yw, k = hanging(T); z_ = B.size(T); p = B.px(T, [q])[0]; m = ar((-math.sin(sw_), math.cos(sw_))); r_ = ar((math.cos(sw_), math.sin(sw_))) * math.cos(yw); f_ = eye(T)[2] / (eye(T)[2] - z); top = p + m * 74 * k * z_ * f_; w_ = 62 * k * z_ * f_
    for s_ in (-1, 1): c.pen([p + m * 26 * z_, top + r_ * s_ * w_], (70, 66, 62), 4.6 * z_)
    if T >= LAST:
        with c.front(): c.pen(np.stack([p[0] + 9 * z_ * np.cos(np.linspace(2.1, 4.1, 9)) + 3 * z_, p[1] + 27 * z_ * np.sin(np.linspace(pi / 2, -pi / 2, 9))], 1) + m * 1. * z_, (70, 66, 62), 4.6 * z_)
def c_moon(): c = card(212, 236, 570, clear=True); c.disc(106, 130, 103); bar(c, (106, 0), (106, 34), 5); c.front[:] = (222, 228, 227); line(c, ring(106, 130, 97), .9, 1); [line(c, ring(x, y, r_), .7, int(x)) for x, y, r_ in ((74, 100, 19), (128, 158, 25), (142, 92, 11), (70, 168, 12))]; c.em = np.full((c.H, c.W), 255, np.uint8); return c
MOON = c_moon()
def wire(x): u = (x - 2340) / 900.; return -300. + 62 * (1 - u * u)
def moon(S_, T):
    if not NI <= T < DAY + .05: return
    u = (T - NI) / (DAY - NI); x = lerp(1440., 3240., u * .82 + .18 * ease(u)); a = .10 * math.sin(T * 9.); cu, cv_ = ar((math.cos(a), math.sin(a), 0)), ar((-math.sin(a), math.cos(a), 0)); S_.put(MOON, ar((x, wire(x) + 4, 24)) - cu * 106, cu, cv_, order=400, glow=1.02, edge=None)
def world(T):
    """everything that stands out of the board at this moment"""
    S_ = P.Scene(); S_.hook = None
    for r in (0, 1):                                                         # one long cut along the street as soon as all of it is open
        o = [i for i in range(5 * r, 5 * r + 5) if p_open(T, i) > .01]; x = [spot(i)[0] for i in o]
        if len(o) == 5: S_.hole(x[0] - W / 2, YG[r], x[-1] + W / 2, YG[r] + D)
        else: [S_.hole(v - W / 2, YG[r], v + W / 2, YG[r] + D) for v in x]
    for i in range(10): cx, yg = spot(i); p = p_open(T, i); p > .01 and T < T_TURN[i] + .1 and S_.hole(cx - w / 2, yg - h + d * max(0., math.cos(p)), cx + w / 2, yg + 1)
    for i in range(10): p_open(T, i) > .002 and module(S_, T, i, 100. * (i // 5) - abs(i % 5 - 2) * .1)
    drop(S_, T); coin(S_, T); strip(S_, T); snatch(S_, T); moon(S_, T)
    if S(2110) < T < S(112): t0, t1 = S(2110), S(2226); u = (T - t0) / (t1 - t0); x = lerp(1985, 2690, min(1, u)) if u < 1 else 2690; pl = ease((T - S(2264)) / .10); snail(S_, x, YG[0], 214, T if u < 1 else t1 + (T - t1) * .5, 60, look_=-.55 * ease((T - S(2230)) / .25) * (1 - pl), pull=pl, k=1.)
    if S(588) < T < S(588) + 3: t = T - TT - .16; cx, yg = spot(6); p = ease(t / .34); q = ease((t - .24) / .34); go = max(0., t - .42); t > 0 and truck(S_, cx + 26 * q + 120 * go + 820 * go * go, yg, lerp(d - 60, 196, p) + 6 * q, R_(90) * q, 140 if t > .1 else 105)
    return S_
def ratio(im, M_, K_):
    """live board / clean board, small and soft: his real shadow for the paper that stands there"""
    n = 8 if K_ > .3 else 4; H_, W_ = im.shape[:2]; sz = (W_ // n, H_ // n); a = cv2.resize(im, sz, interpolation=cv2.INTER_AREA).astype(np.float32); Q = np.diag([1 / n, 1 / n, 1.]) @ M_ @ np.diag([8., 8., 1.]); b = cv2.warpAffine(CLEAN8, np.float32(Q[:2]), sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = cv2.resize(np.float32(CTX['m']), sz, interpolation=cv2.INTER_AREA) if CTX.get('m') is not None else np.zeros(sz[::-1], np.float32)
    ok = (cv2.dilate(m, np.ones((5, 5), np.uint8)) < .04).astype(np.float32); x = np.arange(sz[0]) * n; y = np.arange(sz[1]) * n; I = np.linalg.inv(M_); bx, by = x * I[0, 0] + I[0, 2], y * I[1, 1] + I[1, 2]; ok = ok * ((bx > 1670) & (bx < 3040))[None] * ((by > 110) & (by < 2130))[:, None]; r = np.clip(a.mean(2) / (b.mean(2) + 1), .55, 1.12); s = 26 * K_ * 4 / n; wt = cv2.GaussianBlur(ok, (0, 0), s) + 1e-3; q = cv2.GaussianBlur(r * ok, (0, 0), s) + 1e-3 * .97; far = cv2.GaussianBlur(ok, (0, 0), s * 5) + 1e-3; q2 = (cv2.GaussianBlur(r * ok, (0, 0), s * 5) + 1e-3 * .97) / far; k = np.clip(wt * 2.5, 0, 1); return ((q / wt) * k + q2 * (1 - k)).astype(np.float32), np.diag([1 / n, 1 / n, 1.]) @ M_
def paint(im, T, K_):
    M_ = np.diag([K_, K_, 1.]) @ B.mat(T); L = lit(T); S_ = world(T); e = eye(T); S_.dim = 1 - .80 * L; I = np.linalg.inv(M_); x0, y0 = I[:2, 2]; x1, y1 = (I @ (im.shape[1], im.shape[0], 1))[:2]
    if L < .5: S_.live = ratio(im, M_, K_)
    n = 8 if T < .32 else 4 if T < .95 or T_TURN[4] < T < T_TURN[0] + .75 else 1; live = S_.live; acc = 0.                    # the leaves fly: four moments inside one open shutter
    for k in range(n):
        if n > 1: S_ = world(T + ((k + .5) / n - .5) * .55 / F); S_.dim, S_.live = 1 - .80 * L, live
        S_.light(e, step=11. if K_ < .3 else 8., board=(max(1560., x0 - 60), max(-60., y0 - 60), min(3200., x1 + 60), min(2230., y1 + 60))); f = im.astype(np.float32); S_.draw(f, M_, e); acc = acc + f
    im[:] = (acc / n).clip(0, 255).astype(np.uint8)
AWAY = []                                                                    # (from, to): the street is not in the picture
def see(T, X): e = eye(T); X = ar(X, float).reshape(-1, 3); p = X[:, :2] + (X[:, :2] - e[:2]) * (X[:, 2:] / (e[2] - X[:, 2:])); return B.px(T, p)
def pen(c, q, k, col=WH, w_=9., p0=0., p1=1., day=None, tint=None):
    """one of his strokes over the paper, q in canvas pixels"""
    z = B.size(c.T) * c.K * w_ / 9.; d_ = (1 - lit(c.T)) if day is None else day; c._do(lambda im: K.coat(im, ar(q) * c.K, INK[k], z, 1., p0, p1, d_, col, 1., tint))
_SM = {}
def small(im, T, K_):
    k = round(T * F)
    if k not in _SM:
        T = k / F; q = np.zeros_like(im); (globe1(q, T, K_) if T >= PULL else None) if gone(T) else paint(q, T, K_)
        if len(_SM) > 6: _SM.clear()
        _SM[k] = q
    im[:] = np.maximum(im, _SM[k])
def everything(c, t):
    T = c.T
    if gone(T): c.void(.92)
    if c.K < .2 and lit(T) > .5: c._do(lambda im: small(im, T, c.K)); return
    if c.K < .2 or any(a <= T < b for a, b in AWAY): return
    if gone(T): c._do(lambda im: (board0 if T < PULL else globe)(im, T, c.K)); tags(c, T); return
    for a, b in ((CUT[698], CUT[1371]),):
        if a <= T < b: [B.put(c, n, green=(T >= {'cf': CF + .62, 'e': EQ + .30}.get(n, 1e9))) for n in ('word', 'under', 'cf', 'plus', 'e')]
    c._do(lambda im: paint(im, T, c.K)); after(c, T)
def after(c, T):
    if T >= TC + .3 and T < CUT[948]:                                        # the rope of the crane
        S_ = P.Scene(); S_.hook = None; trades(S_, T, 8, 0., lambda x, y, z=0.: ledge(8, x, d + z, y), UX, UY); S_.hook and c.pen(see(T, S_.hook), WH, 5 * B.size(T))
    wires(c, T)
    ts = S(2247)
    if ts <= T < ts + .62:                                                   # the spark
        u = (T - ts) / .42; p = see(T, ledge(4, -46, d * .5, h + g + 30))[0]; z = B.size(T); r = np.random.default_rng(int((T - ts) * F) // 2)
        if u > .8: v = ease((u - .8) / .6); h_ = np.linspace(0, 1, 14); c.pen(np.stack([p[0] + 9 * z * np.sin(h_ * 7 + T * 5) * (.3 + h_), p[1] - (8 + 74 * v * h_) * z], 1), (150, 140, 134), 4.5 * z * (1 - ease((u - 1.15) / .32)))      # and out
        for j in range(9): a = 2 * pi * j / 9 + r.uniform(-.2, .2); l = r.uniform(26, 58) * (1 - u) * z; u < 1 and c.pen([p + ar((math.cos(a), math.sin(a))) * 9 * z, p + ar((math.cos(a), math.sin(a))) * (9 * z + l)], (70, 190, 50), 6.5 * z * (1 - .5 * u))
    if NI <= T < DAY: x = np.linspace(1400, 3300, 30); c.pen(see(T, np.stack([x, wire(x), 0 * x + 20], 1)), WH, 4.5 * B.size(T))
    flow(c, T)
def _path():
    """out of the tap, over the ground, over the edge of the paper, down the real board to the letters he wrote"""
    x = spot(9)[0] - sw / 2 - 39; yg = YG[1]; a = [(x, yg - 44, d), (x, yg - 3, d)]; b = [(x, yg - 2, d), (x + 2, yg - 2, 150), (x + 40, yg - 2, 226), (x + 110, yg - 2, 246), (x + 190, yg - 2, 250), (x + 214, yg - 2, D)]; return a, K.smooth(K.resample(ar(b), 6.), 5) if False else b
def flow(c, T):
    t = T - CF
    if t < 0 or T >= CUT[1371]: return
    a, b = _path(); z = B.size(T); n2 = ease((T - S(1276)) / .4); A_ = see(T, a); g = see(T, np.concatenate([np.linspace(b[j], b[j + 1], 8)[:-1] for j in range(len(b) - 1)] + [ar(b[-1:])])); g = K.smooth(K.resample(g, 8.), 6); e = g[-1]; q = B.px(T, [(2990, 1150), (2986, 1230), (2950, 1300), (2850, 1322), (2700, 1330)]); r_ = K.smooth(K.resample(np.r_[[e], [e + (0, 26 * z)], q], 8.), 9); wd = (15 + 7 * n2)
    p1, p2, p3 = ease(t / .10), out((t - .08) / .34, 2), out((t - .36) / .42, 2); pen(c, A_, 'down', GRN, wd * 1.05, 0, max(.02, p1), 0.); p2 > 0 and pen(c, g, 'under', GRN, wd, 0, p2, 0.); p3 > 0 and pen(c, r_, 'under', (96, 196, 66), wd, 0, p3, 0.)
    for G_, w0 in ((g, 0.), (r_, .5)):                                         # it runs: light pieces travel along it
        L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(G_, axis=0).T))]; k = 90 * z; o = (T * 430 * z + w0 * k) % k
        for s0 in np.arange(o - k, L_[-1], k):
            if (p2 if G_ is g else p3) > .98 and s0 > 0 and s0 + 30 * z < L_[-1]: u = np.linspace(s0, s0 + 30 * z, 6); c.pen(np.stack([np.interp(u, L_, G_[:, 0]), np.interp(u, L_, G_[:, 1])], 1), (196, 246, 176), 4.5 * z)
shot(-1., END + 1., dim=0.)(everything)

# ================================================================ "all around the world": the street is one page of a paper globe
T0 = S(1404); PULL, PEND = T0 + .40, T0 + 2.40; PX, PY, PS = 2360., 850., 1.42      # the board alone for a breath, the light goes out, the camera pulls back
LAND = [int(x, 16) for x in '000000000000 001ffc000000 11de78107ff8 3ff2607fffff 03fb007fffe4 01ff00ffffe0 01fc013fffc0 00fc01cfff00 006003ffff00 003003ff2e00 000203fe2400 0007807c0500 0007e0780020 0003e0380000 0003e03a00f0 0003c03801f0 0003801000b0 000300000000 000200000000 000000000000 000000000000 000301fffffc 0ffe1ffffffc ffffffffffff'.split()]
land = lambda la, lo: bool(LAND[int(np.clip((90 - la) / 7.5, 0, 23))] >> (47 - int((lo + 180) / 7.5) % 48) & 1)
RG, PW, PH, CW_, CH_ = 880., 152., 104., 1560., 1062.; HLA, HLO = 49., 33.
def pages():
    o = [(HLA, HLO, True, 0.)]
    for la in np.arange(-56, 80, 7.6):
        n = max(3, int(2 * pi * RG * math.cos(math.radians(la)) / (PW * 1.07)))
        for k in range(n):
            lo = (HLO + 360. * k / n + 180) % 360 - 180
            if abs(la - HLA) < 6 and abs(lo - HLO) < 8: continue
            dd = math.degrees(math.acos(np.clip(math.sin(math.radians(la)) * math.sin(math.radians(HLA)) + math.cos(math.radians(la)) * math.cos(math.radians(HLA)) * math.cos(math.radians(lo - HLO)), -1, 1))); o.append((la, lo, land(la, lo), dd))
    return o
PAGES = pages(); _j = np.random.default_rng(9).uniform(0, 1, len(PAGES))
def _local():
    """every page seen from the first one: how far, in which direction, how it is turned"""
    f = lambda la, lo: (lambda a, b: (ar((math.cos(a) * math.sin(b), -math.sin(a), math.cos(a) * math.cos(b))), ar((math.cos(b), 0, -math.sin(b)))))(math.radians(la), math.radians(lo)); n0, e0 = f(HLA, HLO); s0 = np.cross(n0, e0); o = []
    for la, lo, ld, dd in PAGES: n, e = f(la, lo); dd = math.radians(dd); t = (n - math.cos(dd) * n0) / max(1e-6, math.sin(dd)) if dd > 1e-4 else e0; w_ = np.cross(n0, t); tj = -math.sin(dd) * n0 + math.cos(dd) * t; o.append((dd, t @ e0, t @ s0, e @ tj, e @ w_))
    return o
LOC = _local(); _st = {}
def street_card():
    """the street as it stands on his board, photographed once at night"""
    if 'c' not in _st:
        t = PULL; M_ = ar([[1., 0, -1580], [0, 1., -56], [0, 0, 1.]]); o = []; S_ = world(t); S_.dim = .30; S_.light(eye(t), step=14.)
        for v in (0., 255.): f = np.full((int(CH_), int(CW_), 3), v, np.float32); S_.draw(f, M_, eye(t)); o.append(f)
        c = P.Card(CW_, CH_, 1.); m = P.Card.M; al = np.clip(255 - (o[1] - o[0]).mean(2), 0, 255).astype(np.uint8); c.al[:] = 0; h_, w_ = al.shape; c.al[m:m + h_, m:m + w_] = al; c.front[m:m + h_, m:m + w_] = o[0].clip(0, 255).astype(np.uint8); c.em = np.full((c.H, c.W), 255, np.uint8); _st['c'] = c; _st['o'] = card(300, 206, 600, dark=True); line(_st['o'], box(5, 5, 295, 201) + [(5, 5)], 1.2, 1, chalk=True, a=.24)
    _st.setdefault('g', None)
    if _st['g'] is None: c = _st['c']; q = P.Card(CW_, CH_, 1.); f = c.front.astype(np.float32); m = f.mean(2, keepdims=True); k_ = np.clip((m - 60) / 60, 0, 1); q.front = (f * (1 - k_) + m * np.float32((.60, 1.06, .34)) * k_).clip(0, 255).astype(np.uint8); q.al, q.em = c.al, c.em; _st['g'] = q
    return _st['c'], _st['o'], _st['g']
_PT = cv2.imread(LF + '/room/top.png'); _PH = len(_PT); _PL = np.concatenate([_PT, CLEAN]); _PL = cv2.resize(_PL, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
def plate(im, M_, a):
    """the real room without anybody in it, a = how light"""
    if a > .003: A_ = M_ @ ar([[2., 0, .5], [0, 2., .5 - _PH], [0, 0, 1.]]); q = cv2.warpAffine(_PL, np.float32(A_[:2]), (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA if A_[0, 0] < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); im[:] = (q.astype(np.float32) * a).clip(0, 255).astype(np.uint8)
    else: im[:] = 0
def board0(im, T, K_):
    """the street on the board, nobody in front of it, and the light goes out"""
    L = ease((T - T0 - .27) / .10); M_ = np.diag([K_, K_, 1.]) @ ar([[PS, 0, 1080. - PS * PX], [0, PS, 1920. - PS * PY], [0, 0, 1.]]); plate(im, M_, 1 - .93 * L); S_ = world(PULL); S_.dim = 1 - .70 * L; S_.light(eye(PULL), step=11. if K_ < .3 else 8., board=(1560., -60., 3200., 2230.)); f = im.astype(np.float32); S_.draw(f, M_, eye(PULL)); im[:] = f.clip(0, 255).astype(np.uint8)
def globe(im, T, K_):
    if S(1660) < T < S(1716):                                                # it flies: an open shutter
        a = 0.
        for j in range(4): q = im.copy(); globe1(q, T + ((j + .5) / 4 - .5) * .6 / F, K_); a = a + q.astype(np.float32)
        im[:] = (a / 4).astype(np.uint8)
    else: globe1(im, T, K_)
def globe1(im, T, K_):
    c, oc, gc = street_card(); PR = S(1594); u = ease((T - PULL) / (PEND - PULL)); cu = .015 + .985 * ease((T - PULL - .30) / (PEND - PULL - .15)); Rc = RG / cu; sp_ = -math.radians(5.5 * max(0, T - PEND) + 328 * ease((T - S(1650)) / 2.42)); up_ = ease((T - S(1684)) / .9); q1 = 1.10 + .012 * max(0., T - PEND) + .12 * up_; q0 = PS * CW_ / (PW * 1.05); q = q0 ** (1 - u) * q1 ** u; e = ar((0, 0, 5200.)); S_ = P.Scene()
    al = math.radians((HLA - 17.) * u); ca, sa = math.cos(al), math.sin(al); Rx_ = ar([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]); k_ = ar((0, -math.cos(math.radians(HLA)), math.sin(math.radians(HLA)))); Kx = ar([[0, -k_[2], k_[1]], [k_[2], 0, -k_[0]], [-k_[1], k_[0], 0]]); Rg = Rx_ @ (np.eye(3) + math.sin(-sp_) * Kx + (1 - math.cos(sp_)) * Kx @ Kx); ctr = Rg @ UZ * RG * u
    bc = ar((1580 + CW_ / 2, 56 + CH_ / 2)); p0 = ar((1080. + PS * (bc[0] - PX), 1920. + PS * (bc[1] - PY))); C_ = p0 * (1 - u) + ar((1080., 1620.)) * u; M_ = np.diag([K_, K_, 1.]) @ ar([[q, 0, C_[0]], [0, q, C_[1]], [0, 0, 1.]]); come = ease((T - PULL - .12) / .55)
    k0 = q * PW * 1.05 / CW_; h_ = C_ + q * ctr[:2]; plate(im, np.diag([K_, K_, 1.]) @ ar([[k0, 0, h_[0] - k0 * bc[0]], [0, k0, h_[1] - k0 * bc[1]], [0, 0, 1.]]), .07 * (1 - ease((T - PULL) / .6)))      # the dark board goes back with its street
    for j, ((la, lo, ld, dd), (th, tx, ty, a, b)) in enumerate(zip(PAGES, LOC)):
        o = th * cu; T0 = ar((tx, ty, 0)); W0 = ar((-ty, tx, 0)); so_, co_ = math.sin(o), math.cos(o); n = Rg @ (T0 * so_ + UZ * co_)
        if n[2] < .07: continue
        X = Rg @ (Rc * (so_ * T0 + (co_ - 1) * UZ)) + ctr; y_ = C_[1] + q * X[1] * 1.1; x_ = C_[0] + q * X[0]
        if abs(x_ - 1080) > 1080 + PW * q or abs(y_ - 1920) > 1920 + PW * q: continue
        ea = Rg @ (a * (co_ * T0 - so_ * UZ) + b * W0); so2 = np.cross(n, ea)
        on = 1. if j == 0 else ease((T - PULL - .40 - dd / 58. - .35 * _j[j]) / .2) if ld else 0.; cd = (gc if T > PR + dd / 75. + .5 * _j[-j] else c) if ld else oc; sh_ = .35 + .65 * max(0., n @ ar((-.45, -.62, .64))); z = 1.05 if j == 0 else 1.; pw, ph = PW * z, PH * z; f_ = 1. if j == 0 else come; pc = S_.put(cd, X + n * (4 if j == 0 else 0) - ea * pw / 2 - so2 * ph / 2, ea * pw / cd.w, so2 * ph / cd.h, order=X[2] + (2 if j == 0 else 0), edge=None, glow=(.10 + 2.3 * on) * (.45 + .55 * min(1, n[2] * 1.6)) * f_ if j else 1. + .85 * u); pc.lm = np.full((2, 2, 3), (.75 if ld else 1.05) * sh_ * f_, np.float32)
    f = im.astype(np.float32); S_.draw(f, M_, e); im[:] = f.clip(0, 255).astype(np.uint8)
def tags(c, T):
    """one paper sign, two sides: the two ranges he names"""
    t0, t1 = S(1474), S(1604)
    if T < t0: return
    y = lerp(-420., 1270., fold(T - t0, .42)); th = pi * slap(T - t1, .42) + .02 * math.sin(T * 2.3); W2, H2 = 640., 178.; ct, st_ = math.cos(th), math.sin(th); back = ct < 0; q = lambda x, v: ar((1080. + x * (1 + .16 * v * st_), y + v * H2 * ct)); E_ = [q(-W2, -1), q(W2, -1), q(W2, 1), q(-W2, 1)]
    for x in (-W2 * .72, W2 * .72): c.pen([(1080. + x, y), (1080. + x * .96, -60.)], WH, 6)
    if abs(ct) > .02: c.fill(E_, (30, 24, 20)); c.outline(E_, GRN if back else WH, 13)
    c.pen([(1080. - W2 - 34, y), (1080. + W2 + 34, y)], WH, 8) if abs(ct) < .3 else None; s_ = -1 if back else 1; k = .80
    if abs(ct) > .06: c.words('10 - 30%' if back else '$1M - $10M', [q(-W2 * k, -s_ * .70), q(W2 * k, -s_ * .70), q(W2 * k, s_ * .70), q(-W2 * k, s_ * .70)], 1. if back else seg(T, t0 + .16, .6), GRN if back else WH, fit=True)


# ================================================================ shots
WIDE_ = 1.46
look(0., 2420, 1080, 1.56); look(.02, 2415, 1080, 1.66, 2.6); look(S(2032), 1450, 1080, S0); look(S(2058), 3026, 838, 7.6); look(S(2110), 2500, 620, 2.3); look(S(2110) + .02, 2800, 600, 2.3, 3.7)
look(CUT[16], 1520, 1080, S0); look(S(34), 2390, 836, 2.1); look(S(113), 1410, 1080, S0); look(S(234), 2500, 1080, 1.62)
look(CUT[315], 2342, 1080, 1.40); look(CUT[315] + .02, 2342, 1080, 1.50, 3.1); look(S(513), 1400, 1080, S0); look(S(563), 2224, 880, 1.9)
look(S(724), 2780, 1027, 2.1, 1.0); look(CUT[803], 2740, 1027, 2.1); look(S(833), 1450, 1080, S0); look(S(856), 2790, 1046, 2.2)
look(CUT[948], 2690, 1020, 2.75); look(S(1036), 2342, 1080, 1.405); look(CUT[1127], 1380, 1080, S0); look(S(1206), 2850, 729, 2.8); look(S(1268), 2700, 990, 1.95, .8)
look(CUT[1371], 1700, 1080, S0); look(S(1557), 1760, 1080, S0); look(CUT[1755], 2385, 960, 2.0); look(S(1798), 1905, 1080, S0); look(LAST, 2470, 1190, 2.0)
MUTE.append((S(411), S(470)))                                                # he has just written the word on the real board
NIGHT.append((NI, DAY)); CAPY.append((LAST, END + 1., 3130.)); CAPY.append((-1., END + 1., 2880.)); MUTE.append((S(1836), S(1851))); MUTE.append((LAST + .62, END + 1.)); MUTE.append((S(1478), S(1522))); MUTE.append((S(1612), S(1652)))
