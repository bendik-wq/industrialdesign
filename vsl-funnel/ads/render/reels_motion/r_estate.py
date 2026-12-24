"""estate: "Real estate is not the game anymore"
A real whiteboard is cut along its ink lines and folds out: ten houses, a whole street, beautiful, and nothing comes out of them (../lab/popup.py). He writes "Businesses", pulls one paper strip, and the same ten turn over in one wave and are shops."""
import json, math
from vert import *
from motion import *
from vert import at, end                                                     # reel second he says something (motion has its own at)
import vert as V, motion as M, marker as K, popup as P, numpy as np, cv2
from popup import UX, UY, UZ, A, tip, fold, slap, box, ring
pi = math.pi; R_ = math.radians; ar = np.array


# ================================================================ the cut: the pause in which he writes stays whole, it is the breath before the turn
KEEP = [(1909, 2261), (16, 283), (315, 666), (698, 791), (803, 916), (948, 1085), (1127, 1339), (1371, 1723), (1755, 1877)]      # frames of clean.mp4
def recut():
    w = json.load(open(LF + '/words_exact.json'))['estate']; h = R['_h']; fr, cl, seg, words = [], [], [], []
    for a, b in KEEP: n0 = len(fr); fr += range(a, b); cl += [len(seg)] * (b - a); seg.append((n0, a, b, len(seg))); words += [((n0 + x[0] * F - a) / F, (n0 + min(x[1], b / F) * F - a) / F, x[2]) for x in w if a <= (x[0] + min(x[1], x[0] + .5)) / 2 * F <= b]
    fr = ar(fr); R.update(fr=fr, cl=ar(cl), seg=seg, words=words, n=len(fr), len=len(fr) / F, hx=h[fr, 0], md=h[fr, 0], top=h[fr, 1]); R.pop('need', None)
recut(); END = R['len']
def S(f):
    """reel second at which the footage shows its frame f: for everything that touches his real hand"""
    for n0, a, b, _ in R['seg']:
        if a <= f <= b: return (n0 + f - a) / F
    raise ValueError(f'frame {f} is not in the cut')
CUT = {a: n0 / F for n0, a, b, _ in R['seg']}


# ================================================================ framing: (second, middle x, middle y, size, seconds it takes) in pixels of his picture
PLAN = [(0, 2330, 1080, 1.42, 0)]
def framing(T):
    T = round(T * F) / F + 1e-6; x, y, s = PLAN[0][1:4]
    for t, x1, y1, s1, d in sorted(PLAN):
        if T >= t - 1e-4: e = ease((T - t) / d) if d > 0 else 1.; x, y, s = lerp(x, x1, e), lerp(y, y1, e), s * (s1 / s) ** e
    w, h = 1080 / s, 1920 / s; return min(max(x, w), 3840 - w), (min(max(y, h - 640), 2160 - h) if s >= S0 else 2160 - h), s
def view(T): x, y, s = framing(T); return ar([[s, 0, 1080 - s * x], [0, s, 1920 - s * y], [0, 0, 1.]])
V.view = V.viewr = M.VIEW = M.VIEWR = view; V.camera = lambda T: (framing(T)[2], .5); cam(0, S0); M.wake = lambda *a, **k: []
def look(t, x, y, s=S0, d=0.): PLAN.append((t, x, y, s, d))
NIGHT = []                                                                   # (from, to): the light in the room is off
def lit(T): T = round(T * F) / F + 1e-6; return max([0.] + [ease((T - a) / .07) * (1 - ease((T - b) / .07)) for a, b in NIGHT if a - 1e-4 <= T < b + .1])
M.lit = lit; V.wide = M.WIDE = lambda T: ease((S0 - framing(T)[2]) / .12) if lit(T) > .5 else 0.


# ================================================================ the real board: his ink, what has to go, where it stands
INK = K.load(LF + '/room/ink.npz'); B = K.Board(INK); _w = np.load(LF + '/room/writing.npz')
for k in [k for k in _w.files if '_' not in k]: B.foreign(_w[k], *_w[k + '_f'])
CLEAN = cv2.imread(LF + '/room/board_clean.png'); CLEAN8 = cv2.resize(CLEAN, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA).astype(np.float32); CTX = {}
def _keep(bg, ctx): CTX.update(m=ctx['matte'], L=ctx['L']); return bg
M.HOOKS['room'].append(_keep)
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
def c_shop(i, s):
    """the back of the same paper: dark, drawn in chalk, light in the windows"""
    c = card(sw, sh, s, dark=True); l = lambda p, w_=.8, k=0, **q: line(c, p, w_, s * 3 + k, chalk=True, **q); e = 5; lt = lambda q: (fill(c, q, PALE), c.shine(q)); l([(e, sh - 4), (e, e), (sw - e, e), (sw - e, sh - 4)], .9, 1); l([(e, 50), (sw - e, 50)], .7, 2)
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
C = [dict(house=var(c_house, i % 5) if i != 5 else c_house(5, True), tL=var(c_tiles, i % 3), tR=var(c_tiles, i % 3 + 20), leaf=var(c_leaf, i % 5), dark=var(c_dark, i % 4 + 40), ground=var(c_ground, i % 4 + 60), chim=var(c_chimney, i % 3 + 7), tap=var(c_tap, i % 3), handle=var(c_handle, i % 3), tap2=var(c_tap, i % 3 + 30, True), handle2=var(c_handle, i % 3 + 30, True), shop=c_shop(i, i + 80), aw=var(c_awning, i % 3 + 90), roof=var(c_dark, 95)) for i in range(10)]; POOLC = c_pool(); ROOF = card(sw, d, 77, dark=True)


# ================================================================ time: what every module does when
PEN0 = ar((2119., 1042.)); def_open = [.52 - .00062 * math.hypot(spot(i)[0] - PEN0[0], (spot(i)[1] + 150 - PEN0[1]) * 1.15) for i in range(10)]
T_OPEN = [-v for v in def_open]                                              # the wave starts at his pen and is already half way through the street in frame one
T_TURN = [S({4: 411., 3: 413.5, 2: 418., 1: 422.6, 0: 428.}[i % 5]) + .05 + (.10 if i < 5 else 0.) for i in range(10)]                       # each house goes when his hand has passed it
def bend(f, T, i): """how far the free end lags behind"""; return float(np.clip((f(T, i) - f(T - .045, i)) * .55, -.5, .5))
def p_open(T, i): return R_(90) * fold(T - T_OPEN[i], .42)
def p_turn(T, i): return R_(90) * slap(T - T_TURN[i], .40)
def awn(T, i): return R_(62) * fold(T - T_TURN[i] - .52, .30)
def lamp(T, i): return 0. if T < T_TURN[i] + .60 else 1.12
def lean(T, i): return 0.
def shoot(T, i): return 1.


def leafs(S_, c, o, p, k, order, **q):
    """a leaf hinged at o. k = how much it bends while it moves"""
    if abs(k) < .012: S_.put(c, o, UX, A(p), order=order, **q); return
    y = [0, 90, 180, D]; x = ar(o, float)
    for j in range(3): v = A(p - k * j); S_.put(c.part(y[j], y[j + 1]), x, UX, v, order=order + .01 * j, **q); x = x + v * (y[j + 1] - y[j])
def module(S_, T, i, o):
    c = C[i]; cx, yg = spot(i); p2 = p_open(T, i); tn = p_turn(T, i); p1 = p2 + tn; a, b = A(p1), A(p2); H_ = ar((0, yg, 0.)); x0 = cx - W / 2 + 1.5; k1 = bend(lambda t, i: p_open(t, i) + p_turn(t, i), T, i); k2 = bend(p_open, T, i); X = lambda v: ar((v, 0, 0.)); gone = tn >= R_(89.9) and T > T_TURN[i] + .9
    if not gone:                                                            # ---- the house: its wall stays upright, the roof is hinged on the slopes of the gable and folds back while the wall comes out
        ft = H_ + d * a; ln = lean(T, i); loc = lambda v: ft + X(cx) + tip(v, ln); q = loc((-bw / 2, -h - g, 0)); S_.put(c['house'], q, UX, tip((0, 1, 0), ln), order=o + 5)
        for s, k in ((-1, 'tL'), (1, 'tR')): sl = ar((s * math.cos(AL), math.sin(AL), 0)); nr = ar((s * math.sin(AL), -math.cos(AL), 0)); v = tip(nr * math.cos(p1) - UZ * math.sin(p1), ln); ap = ar((0, -h - g, 0.)); S_.put(c[k], loc(ap if s > 0 else ap + sl * SL), tip(sl if s > 0 else -sl, ln), v, order=o + 4)
        if math.sin(p1) > .3: cs = 1 if i % 2 else -1; S_.put(c['chim'], loc((cs * 46 - 12, -h - g - 14, -d * .5 * math.sin(p1))), UX, tip(UY, ln), order=o + 4.5)
        S_.put(c['tap'], loc((bw / 2 - ov - 1, -h + 14, -3)), UX, tip(UY, ln), order=o + 5.2); ha = tapturn(T, i); S_.put(c['handle'], loc((bw / 2 - ov + 21 - 23 * math.cos(ha), -h + 14, -3 + 23 * math.sin(ha))), tip((math.cos(ha), 0, -math.sin(ha)), ln), tip(UY, ln), order=o + 5.4, edge=None); leafs(S_, c['leaf'], H_ + X(x0), p1, k1, o + 3)
    if tn > .02:                                                            # ---- the shop: stands between the back of the first leaf and the second leaf, all of it dark paper
        over = np.cross(UX, a) @ (eye(T) - H_) < 0; so = o if over else o - 9; leafs(S_, c['dark'], H_ + X(x0) - 1.6 * np.cross(UX, a), p1, k1, o + 3.2 if over else o + 2.9); f2 = H_ + d * b; S_.put(ROOF, H_ + X(cx - sw / 2) + (sh - 52) * a, UX, b, order=so + 6, edge=None)
        lp = lamp(T, i); S_.put(c['shop'], f2 + X(cx - sw / 2) + sh * a, UX, -a, order=so + 7, glow=max(lp, .30)); aw = awn(T, i); S_.put(c['aw'], f2 + X(cx - sw / 2 + 3) + (sh - 53) * a + 2.5 * b, UX, -math.cos(aw) * a + math.sin(aw) * b, order=so + 8)
        if tn > .5: S_.put(c['tap2'], f2 + X(cx + sw / 2 - 2) + 92 * a - 2 * b, UX, -a, order=so + 7.2); S_.put(c['handle2'], f2 + X(cx + sw / 2 - 3) + 92 * a, UX, -a, order=so + 7.3, edge=None)
        if lp and tn > 1.2: S_.put(POOLC, f2 + X(cx - sw / 2 - 30) - UY * 1.4, UX, b, order=o - 11, glow=.92, edge=None, cast=False)
        leafs(S_, c['ground'], H_ + X(x0) + (0, 1.2, 0), p2, k2, o - 12)
def tapturn(T, i): return 0.


def eye(T): return ar((XC + 170 * math.sin(T * .42 + .4), -1070 + 60 * math.sin(T * .31), 2500.))
def world(T):
    """everything that stands out of the board at this moment"""
    S_ = P.Scene()
    for i in range(10): cx, yg = spot(i); p_open(T, i) > .01 and S_.hole(cx - W / 2, yg, cx + W / 2, yg + D); p_open(T, i) > .01 and S_.hole(cx - w / 2, yg - h, cx + w / 2, yg + 1)
    for i in range(10): p_open(T, i) > .002 and module(S_, T, i, 100. * (i // 5) - abs(i % 5 - 2) * .1)
    return S_
def ratio(im, M_, K_):
    """live board / clean board, small and soft: his real shadow for the paper that stands there"""
    n = 8 if K_ > .3 else 4; H_, W_ = im.shape[:2]; sz = (W_ // n, H_ // n); a = cv2.resize(im, sz, interpolation=cv2.INTER_AREA).astype(np.float32); Q = np.diag([1 / n, 1 / n, 1.]) @ M_ @ np.diag([8., 8., 1.]); b = cv2.warpAffine(CLEAN8, np.float32(Q[:2]), sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = cv2.resize(np.float32(CTX['m']), sz, interpolation=cv2.INTER_AREA) if CTX.get('m') is not None else np.zeros(sz[::-1], np.float32)
    ok = (cv2.dilate(m, np.ones((5, 5), np.uint8)) < .04).astype(np.float32); x = np.arange(sz[0]) * n; y = np.arange(sz[1]) * n; I = np.linalg.inv(M_); bx, by = x * I[0, 0] + I[0, 2], y * I[1, 1] + I[1, 2]; ok = ok * ((bx > 1670) & (bx < 3040))[None] * ((by > 110) & (by < 2130))[:, None]; r = np.clip(a.mean(2) / (b.mean(2) + 1), .55, 1.12); s = 26 * K_ * 4 / n; wt = cv2.GaussianBlur(ok, (0, 0), s) + 1e-3; q = cv2.GaussianBlur(r * ok, (0, 0), s) + 1e-3 * .97; far = cv2.GaussianBlur(ok, (0, 0), s * 5) + 1e-3; q2 = (cv2.GaussianBlur(r * ok, (0, 0), s * 5) + 1e-3 * .97) / far; k = np.clip(wt * 2.5, 0, 1); return ((q / wt) * k + q2 * (1 - k)).astype(np.float32), np.diag([1 / n, 1 / n, 1.]) @ M_
def paint(im, T, K_):
    M_ = np.diag([K_, K_, 1.]) @ B.mat(T); L = lit(T); S_ = world(T); e = eye(T); S_.dim = 1 - .80 * L; I = np.linalg.inv(M_); x0, y0 = I[:2, 2]; x1, y1 = (I @ (im.shape[1], im.shape[0], 1))[:2]
    if L < .5: S_.live = ratio(im, M_, K_)
    fast = 1; S_.light(e, step=11. if K_ < .3 else 8., board=(max(1560., x0 - 60), max(-60., y0 - 60), min(3200., x1 + 60), min(2230., y1 + 60))); f = im.astype(np.float32); S_.draw(f, M_, e); im[:] = f.clip(0, 255).astype(np.uint8); return S_, M_, e
SCREEN = []                                                                  # f(c, T, see) for ink that is laid over the paper: see(points in space) -> canvas pixels
def everything(c, t):
    T = c.T
    if c.K < .2: return
    if any(a <= T < b for a, b in AWAY): return
    c._do(lambda im: paint(im, T, c.K))
AWAY = []
shot(-1., END + 1., dim=0.)(everything)

# ================================================================ shots
look(0., 2330, 1080, 1.42); look(CUT[16], 2330, 1080, 1.42); look(CUT[315], 2310, 1080, 1.35)
