"""impossible: "They said it was impossible." One object, two places to stand.
Everybody who teaches this looks at 100% vendor finance from the same spot, and from there it is the triangle that cannot exist. Then we step to his side, and the very same three beams are an open door, with daylight in it.
The object: ../lab/impossible.py. The people are small flat puppets made here."""
import contextlib, math
import numpy as np, cv2
import vert as V, motion as M, impossible as I, flow
from motion import *
from vert import at, end, cam, CAPY, MUTE
R = V.R; END = R['len']; A = lambda *v: np.array(v[0] if len(v) == 1 else v, float); pi = math.pi
seg_ = lambda T, a, b: ease((T - a) / (b - a))
def cut(t): return min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205       # the cut in his footage nearest to second t, half a frame early
CB, CB2, CC, CC2, CD, CE, CF, CF2, CF3, CG = map(cut, (12.35, 17.89, 19.39, 28.45, 31.36, 47.09, 48.51, 51.43, 54.10, 57.18))
IMP, IMP2, SCAM = at('impossible'), at('impossible', 1), at('scam')
# ================================================================ where the object is, and from where we look at it
DOOR = I.Door(n=7, th=35, wd=6.6); TH = 35.; U1, Z1 = 6.7 / (I.S * 9), 2.6; U2, Z2 = 1.30, -.50
tShow = at('showed it') - .35; tHand = at('mentor') - .25                    # the big thing comes down into his real open hand
tUp = at('amazing') + .72; tTurn = at('never seen something') - .33          # ... and goes up again; the turn
tIn, tDay = at('40 year') - .12, at('So the fact') - .05                  # through the door, slowly, to his face
tA0, tA1 = (round((at(w, after=20) - d) * F) / F - .0205 for w, d in (('my first ever', .20), ('100% vendor', .20)))      # what the old man sees: close, daylight, the deal on his thumb
near = lambda T: tA0 <= round(T * F) / F < tA1
tG0, tG1 = CG, CG + 1.15; tBack = at('what your reality') - .42; tShut = END - .28
P1, P2, PF = (0., Z1, U1), (0., Z2, U2), (-2.2, .82, 1.2)                    # x, z, u: over his head, round him, beside him
_hs = {}
def thumb(T):
    """the tip of his real thumb (the open hand on the left), room units, steady"""
    if 'p' not in _hs:
        H = np.concatenate([np.load(f'{M.LF}/hands_{i}.npz')['p'] for i in range(4)]); n = R['n']; q = np.full((n, 2), np.nan)
        for i in range(n):
            h = H[R['fr'][i]]; o = [k for k in (0, 1) if np.isfinite(h[k]).all() and h[k][0, 0] < R['_h'][R['fr'][i], 0] - 60]
            if o: k = min(o, key=lambda k: h[k][0, 0]); q[i] = h[k][4]
        ok = np.isfinite(q[:, 0]); x = np.arange(n); q = np.stack([np.interp(x, x[ok], q[ok, j]) for j in (0, 1)], 1); from scipy.ndimage import median_filter, gaussian_filter1d; _hs['p'] = gaussian_filter1d(np.stack([median_filter(q[:, j], 7) for j in (0, 1)], 1), 1.6, axis=0)
    x, y = _hs['p'][V._i(T)]; v = M.VIEW(T); return A((v[0, 0] * x + v[0, 2] - M.W / 2) / M.Z, (M.H / 2 - (v[1, 1] * y + v[1, 2])) / M.Z)
UH = 2.05 / (DOOR.n + 2)                                                     # its size in his hand
def hand(T, full=False):
    """it stands with its foot on the tip of his thumb: the foot never leaves the skin, the top is late when he moves"""
    s, u, x0 = M.VIEW(T)[0, 0], UH * M.VIEW(T)[0, 0], (V.camera(T)[1] - .5) * M.W / M.Z; p = thumb(T); q = lambda t: _hs['p'][V._i(t)][0] / M.Z; v = sum(q(T - .05 * j) - q(T - .05 * j - .07) for j in range(1, 5)) / 4 / .07; r = -.13 - .26 * ease(((p[0] - x0) / s + 2.3) / .45) + .05 * math.sin(T * 2.3) + float(np.clip(-.055 * v, -.22, .22)); h = DOOR.H * u; L = h + I.S * u; d = math.asin(float(np.clip((-M.W / 2 / M.Z + .2 + .5 * (DOOR.n + 2) * u - p[0]) / L, -.9, .9))) - r; r += .5 * (d + math.hypot(d, .05))      # (and it leans away from the edge of the frame)
    x, z = p[0] + L * math.sin(r), p[1] + .05 * s + L * math.cos(r) - h / 2; return (x, z, u, r) if full else (x, z, u)
def arc(T, a, b, p, q):
    """from place p to place q round the left side of his head"""
    e = (T - a) / (b - a); w = ease(e); B = A(p[:2]), A(-5.4, (p[1] + q[1]) / 2 + .4), A(q[:2]); xz = (1 - w) ** 2 * B[0] + 2 * w * (1 - w) * B[1] + w * w * B[2]; k = ease(e * 1.25) if q[2] < p[2] else ease((e - .2) / .8); return xz[0], xz[1], p[2] * (q[2] / p[2]) ** k
REST = .28                                                                  # the loop: the last bit of the film already is the first swing
def sway(T): return -21 * math.sin(2 * pi * (T + REST) / 6.6) * (1 - ease((T - 5.2) / 1.7)) if T < 7 else 0.
def hero(T):
    """yaw, x, z, u, lock, roll"""
    if T < CB: return sway(T), *P1, True, ring(T)
    if T < tUp + .95:
        if T < tHand + .4: return 0., *arc(T, tShow, tHand + .4, P1, hand(T)), True, 0.
        if T < tUp: g = hand(T, True); return 9 * math.sin((T - tHand - .4) * 1.25) * seg_(T, tHand + .4, tHand + 1.2), *g[:3], True, g[3] * seg_(T, tHand + .4, tHand + .8)
        g = hand(T, True); return 9 * math.sin((tUp - tHand - .4) * 1.25) * (1 - seg_(T, tUp, tUp + .5)), *arc(T, tUp, tUp + .95, g[:3], P1), True, g[3] * (1 - seg_(T, tUp, tUp + .5))
    if T < tIn: a = ease((T - tTurn) / 2.1); b = ease((T - tTurn - .25) / 1.85); return a * TH, 0., lerp(Z1, Z2, b), U1 * (U2 / U1) ** b, False, 0.
    if T < CE: e = ease((T - tIn) / (tDay - tIn - .12)); u = U2 * 3.35 ** e; return TH, 0., (M.H / 2 - V.viewr(T)[1, 2]) / M.Z - .02 - (DOOR.H / 2 - I.S) * u + .35 * ease(e * 3 - 2), u, False, 0.      # its lintel stays on the upper edge of the real picture
    if T < CG: return TH, *PF, False, 0.
    if T >= tShut: return sway(T - END), *P1, True, 0.
    b = ease((T - tG0) / (tG1 - tG0)); h = tShut - tBack; a = float(flow._h5(max(0., T - tBack) / h, h, TH, 0., 0., -21 * 2 * pi / 6.6)); k = ease((T - tBack) / h); q = [lerp(p, r, b) for p, r in zip(PF, P2)]; q = [lerp(p, r, k) for p, r in zip(q, P1)]; return a, *q, False, 0.
def ring(T):
    """every blow makes it ring, slowly: it is heavy"""
    return sum(.030 * k * math.exp(-(T - t) * 4.2) * math.sin((T - t) * 26) for t, k in ((IMP + .05, 1), (IMP2 + .05, .7), (SCAM + .05, 1.)) if T > t)
# ================================================================ light: dark set, his daylight, and the daylight in the door
DK = .9
def light(T):
    if T < CB: return DK
    if T < CC: return 0.
    if T < CE: return 0. if near(T) or T >= tDay else DK
    return 0. if T < CF else DK
M.lit = light
def day(T): h = hero(T); return 0. if h[4] else ease((h[0] / TH - .12) / .6)
YF = -.24                                                                    # beside him the door looks at the big window
def room_yaw(T):
    """the studio swings with the camera, a third of the way; from his side it stands exactly as it was filmed"""
    y = math.radians(hero(T)[0] - TH) * .36; return y if T < CF else lerp(YF, y, seg_(T, tG0, tG1))
def day_view(T, V_):
    """behind an opening that stands higher than the filmed picture reaches, the room comes a little closer (it stretches up from below his chin). At rest it is exactly as filmed"""
    H = hero(T); zp = (M.H / 2 - V.viewr(T)[1, 2]) / M.Z; k = max(1., (H[2] + (DOOR.H / 2 - I.S) * H[3] + 4.55) / (zp + 4.5)) * (1. if T < CF else lerp(1.13, 1., seg_(T, tG0, tG1))); x, y = pxy((H[1], -4.5)); return np.array([[k, 0, x * (1 - k)], [0, k, y * (1 - k)], [0, 0, 1.]]) @ V_
_raw = {}; _compose = getattr(M, '_imp_compose', M.compose); M._imp_compose = _compose
def compose(im, m, T, K, raw=None): _raw['v'] = im if raw is None else raw; return _compose(im, m, T, K, raw)      # behind the door stands the untouched picture, not the one whose hair was worked on for the dark
M.compose = compose
def daylight(bg, ctx):
    T = ctx['T']; a = day(T)
    if a < .004 or light(T) < .5: return bg
    w, h = ctx['size']; im = M.office().view(M.SRCF(T), buf=False, size=(w, h), V=day_view(T, ctx['view']), yaw=room_yaw(T))[0]; wd = V.wide(T)
    if wd < 1: im = cv2.addWeighted(im, wd, _raw['v'], 1 - wd, 0)
    H = hero(T); q = DOOR.hole(*H[:4]) * ctx['K']; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], int(255 * a), cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; return cv2.blendLinear(im, bg, m, 1 - m)
M.HOOKS['room'].append(daylight)
def stand(c, T): flow.still(c); c.oy = room_yaw(T) / .34; c.op_ = 0.; c.cam()
@contextlib.contextmanager
def inside(c, q):
    """what is drawn in here can only be seen inside this outline (canvas px)"""
    if q is None: yield; return
    keep = c.im.copy(); yield; m = np.zeros(c.im.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.asarray(q) * c.K * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; c.im[:] = cv2.blendLinear(c.im, keep, m, 1 - m)
# ================================================================ writing on the beams
def stamp(T, t): return cl((T - t) / .13)
def words(c, T, H, said=1., imp=1., scam=1.):
    y, x, z, u, lock, roll = H; d = 0. if lock else -.76 * ease((y - 12) / 20); a = (y, x, z, u, lock, roll); n = DOOR.n
    big = ease((u - .26) / .22); big > .02 and c.words('100% VENDOR FINANCE', DOOR.quad('sign', -.5 * n + 1.10 + d, .5 * n + .42 + d, *a, lo=.15, hi=.90), said, mix(I.TONE['a'], WH, big))      # (too small to read in his hand)
    if y < TH - 3:
        if imp > 0: g = .22 * (1 - imp); q = 0. if lock else .80 * ease((y - 3) / 13); c.words('IMPOSSIBLE', DOOR.quad('left', 1.9 - g - q, n - .3 + g - q, *a, lo=.15 - g, hi=.88 + g), 1, RED)
        if scam > 0: g = .3 * (1 - scam); c.words('SCAM', DOOR.quad('right', 1.7 - g, 4.4 + g, *a, lo=.12 - g, hi=.85 + g), 1, RED)
def thing(c, T, w=15., **k):
    H = hero(T); w = w * float(np.clip((H[3] / U1) ** .55, .55, 1.25)); d = day(T); DOOR.draw(c, *H[:4], lock=H[4], roll=H[5], w=w, tone={**I.TONE, 's': mix(I.TONE['b'], (84, 76, 66), .5 * d), 'g': mix(I.TONE['g'], (54, 96, 34), .6 * d)}); words(c, T, H, **k)      # daylight falls on the underside of the lintel and on the sill
# ================================================================ people: flat puppets. A union of simple shapes gets one clean outline
def tr(x, z, k=1., a=0.):
    """local units -> room units (flat, at depth 0): turned by a, scaled by k, moved to x, z"""
    co, si = math.cos(a), math.sin(a); return lambda P: (lambda P: np.stack([x + k * (P[..., 0] * co - P[..., 1] * si), z + k * (P[..., 0] * si + P[..., 1] * co)], -1))(np.asarray(P, float))
def oval(x, z, rx, rz=None, n=40, a0=0, a1=360): rz = rz or rx; t = np.radians(np.linspace(a0, a1, n)); return np.c_[x + rx * np.cos(t), z + rz * np.sin(t)]
def limb(p, q, r0, r1=None): p, q = A(p), A(q); r1 = r0 if r1 is None else r1; return cv2.convexHull(np.float32(np.r_[oval(*p, r0, n=24), oval(*q, r1, n=24)]))[:, 0].astype(float)
def pxy(P): P = np.asarray(P, float); return np.stack([M.W / 2 + P[..., 0] * M.Z, M.H / 2 - P[..., 1] * M.Z], -1)
def body(c, f, shapes, w=13., col=WH, fill=CARD, a=1.):
    Q = [pxy(f(s)) for s in shapes]
    def d(im):
        k = c.K * 16; P = [np.ascontiguousarray(np.round(q * k).astype(np.int32)) for q in Q]
        for p in P: cv2.fillPoly(im, [p], col, cv2.LINE_AA, 4); cv2.polylines(im, [p], True, col, max(1, int(round(2 * w * c.K))), cv2.LINE_AA, 4)
        for p in P: cv2.fillPoly(im, [p], fill, cv2.LINE_AA, 4)
    c._do(d)
def ink(c, f, st, w=12., col=WH, p=1., seed=0): [c.pen(pxy(f(A(s) if not isinstance(s, np.ndarray) else s)), col, w, p, seed + i, wob=.8) for i, s in enumerate(st)]
def dot(c, f, x, z, r, col=WH):
    q = pxy(f(oval(x, z, r, n=28))); c._do(lambda im: cv2.fillPoly(im, [np.ascontiguousarray(np.round(q * c.K * 16).astype(np.int32))], col, cv2.LINE_AA, 4))
# ---- the ones who teach it: seen from behind, all on the same spot, all looking up
CROWD = [(-4.35, -2.55, 1.02, 0, 0), (-2.80, -3.05, .90, 1, 1), (3.0, -3.0, .92, 2, 2), (4.55, -2.45, 1.05, 3, 3)]      # x, z of the head, size, kind, order
def card(c, foot, top, lean, turn, j, r=.60):
    """a round card on a stick: blank, and a red no on its back"""
    top = A(top); g = tr(*top, 1., lean); sx = r * max(.1, abs(math.cos(turn))); body(c, tr(0, 0), [limb(foot, top - (0, r - .1), .045)], 8); body(c, g, [oval(0, 0, sx, r)], 13)
    if turn > pi / 2: ink(c, g, [[(-.5 * sx, .5 * r), (.5 * sx, -.5 * r)], [(.5 * sx, .5 * r), (-.5 * sx, -.5 * r)]], 42 * r, RED, seed=j * 5 + 1)
CARDS = [(-4.40, .30), (-2.62, -.55), (2.66, -.50), (4.46, .36)]
def heads(c, T):
    y = hero(T)[0]; t0 = at('people who teach') - .15; tP = at('they will say') + .25
    for x, z, k, kind, j in CROWD:
        u = flow.land(T - t0 - .24 * j, .34, .07)
        if u <= 0: continue
        no = sum(math.sin((T - t - .03 * j) * 2 * pi * 2.5) * math.exp(-max(0., T - t - .35) * 2.6) * seg_(T, t, t + .10) for t in (IMP,) if t < T < t + 2.2); lean = -.007 * y; X, Z_ = x - .030 * y, z - 3.4 * (1 - u) + .03 * math.sin(T * 1.7 + j); f = tr(X, Z_, k, lean); h = tr(X + .15 * no * k, Z_, k, lean + .13 * no)
        # a jury: they hold up a card, and on the second "impossible" it is a no
        px, pz = CARDS[j]; r = flow.land(T - tP - .11 * j, .34, .06); a_ = pi * flow.glide(T, (IMP2 + .05 * j, 0.), (IMP2 + .05 * j + .26, 1.))
        if r > .01:
            wag = .06 * math.sin((T - IMP2) * 2 * pi * 3) * math.exp(-max(0., T - IMP2) * 3) if T > IMP2 else 0.; card(c, (px - .035 * y, z - 1.9 * k), (px - .035 * y, lerp(z - 1.6 * k, pz, r)), lean + wag, a_, j)
        coat = [np.array([(-1.75, -8), (-1.55, -2.1), (-1.38, -1.55), (-1.0, -1.16), (-.35, -.92), (.35, -.92), (1.0, -1.16), (1.38, -1.55), (1.55, -2.1), (1.75, -8)]), limb((0, -.9), (0, -.4), .30)]
        body(c, f, coat); ink(c, f, [[(-.50, -.98), (-.2, -1.16), (0, -1.20), (.2, -1.16), (.50, -.98)]], 10)
        curl = [oval(.52 * math.cos(a_), .10 + .58 * math.sin(a_), .24) for a_ in np.linspace(-.45, pi + .45, 9)] if kind == 3 else [oval(-.56, .10, .16, .24), oval(.56, .10, .16, .24)] if kind == 0 else []; bob = [flow.smooth([(0, .74), (-.52, .56), (-.70, .02), (-.76, -.62), (-.80, -1.02), (-.30, -1.12), (.30, -1.12), (.80, -1.02), (.76, -.62), (.70, .02), (.52, .56), (0, .74)], 2)]
        body(c, h, bob if kind == 2 else ([oval(0, .86, .30, .27)] if kind == 1 else []) + curl + [oval(0, 0, .60, .70), oval(-.62, -.10, .13, .19), oval(.62, -.10, .13, .19)])
        nape = [(-.50, -.16), (-.40, -.42), (0, -.54), (.40, -.42), (.50, -.16)]
        if kind == 0: ink(c, h, [[(-.20, .52), (0, .57), (.20, .52)]], 9, seed=j * 7)
        elif kind == 1: ink(c, h, [nape, [(-.36, -.40), (-.28, .2), (-.08, .62)], [(0, -.50), (0, .60)], [(.36, -.40), (.28, .2), (.08, .62)]], 9, seed=j * 7)
        elif kind == 2: ink(c, h, [[(.10, .70), (.13, .1), (.05, -1.05)], [(-.30, .10), (-.40, -.5), (-.44, -1.0)], [(.44, .10), (.47, -.5), (.50, -1.0)]], 9, seed=j * 7)
# ---- the mentor: a pair of glasses and two eyebrows
def brow(c, f, s, up, tilt, k=1.):
    """a bushy white brow; s = side"""
    n = 9; P = []; ar = lambda t: A(-1.42 + 2.84 * t, .20 * math.sin(pi * t) + .06 * (1 - t))
    for i in range(n): t0, t1 = i / n, (i + 1) / n; a_, b_ = ar(t0), ar(t1); P += [a_ + (0, .24 * k * math.sin(pi * min(1, t0 + .10)) ** .6), b_ + (-.02 if i < n - 1 else .16, (.40 * k * math.sin(pi * min(1, t0 * .9 + .14)) ** .6 + .02) if i < n - 1 else -.02)]
    for i in range(n - 1, -1, -1): t0 = i / n; a_ = ar(t0); P += [ar((i + .55) / n) + (0, -.20 * k * math.sin(pi * (i + .7) / (n + .6)) ** .6), a_ + (.10 if i else -.02, -.11 * k * math.sin(pi * t0) ** .5 if i else .04)]
    P = np.stack(P); P[:, 0] *= s
    g = tr(s * 2.15, 4.72 - 2.5 + up, 1., -s * tilt); q = pxy(f(g(P))); c._do(lambda im: cv2.fillPoly(im, [np.ascontiguousarray(np.round(q * c.K * 16).astype(np.int32))], WH, cv2.LINE_AA, 4))
def mentor(c, f, look=(0, 0), up=(0, 0), tilt=(0, 0), open_=1., pup=.46, r=1.72, inside=None, shine=0.):
    """f = where the middle of his glasses is. look -1..1, up / tilt = the two brows, open_ = lids"""
    for s in (-1, 1): q = pxy(f(oval(s * 2.15, 0, r, n=60))); c.fill(q, (15, 12, 10), .93)
    for i, s in enumerate((-1, 1)):
        if inside is None:
            ex, ez = s * 2.15 + look[0] * .78, look[1] * .78
            if open_ > .25: q = oval(ex, ez, pup, pup * min(1., open_)); c.fill(pxy(f(q)), WH); dot(c, f, ex + .16, ez + .15 * open_, .11, (15, 12, 10))
            else: ink(c, f, [[(ex - .62, ez + .04), (ex, ez - .10), (ex + .62, ez + .04)]], 20, seed=60 + i)
        else: inside(c, f, s)
        ink(c, f, [oval(s * 2.15, 0, r, n=60, a0=100, a1=462)], 27, seed=50 + i)
        ink(c, f, [[(s * (2.15 + r), .25), (s * 6.4, .75)]], 22, seed=54 + i); brow(c, f, s, up[i], tilt[i])
        if shine > 0: ink(c, f, [oval(s * 2.15 - .1, .1, r * .74, n=20, a0=112, a1=158)], 16, p=shine, seed=70 + i)
    ink(c, f, [[(-2.15 + r - .02, .22), (-.24, .50), (.24, .50), (2.15 - r + .02, .22)]], 24, seed=56)
def figures(T):
    """six figures, cash: three signs in each glass, one after the other"""
    t0 = at('six figures') - .08
    def d(c, f, s):
        for j in range(3):
            i = j + (3 if s > 0 else 0); t = t0 + .115 * i; u = flow.land(T - t, .16, .12); g = into((T - (at('and he goes') - .62 + .03 * i)) / .26, 2)
            if u <= 0 or g >= 1: continue
            c.words('$', pxy(f(tr(s * 2.15 + (j - 1) * .88, -1.1 * g, (.30 + .70 * u) * (1 - .75 * g))(np.array([(-.62, .80), (.62, .80), (.62, -.80), (-.62, -.80)])))), 1, GRN, fit=True)
    return d
# ---- the owner: straw hat, suitcase, on his way out. x, z = between his feet, k = size (he is 4.3 tall at k = 1), facing right
def two(a, b, l0, l1, side):
    """elbow or knee between a and b"""
    d = b - a; L = min(max(np.hypot(*d), .05), (l0 + l1) * .999); u = d / max(np.hypot(*d), 1e-6); x = (l0 * l0 - l1 * l1 + L * L) / (2 * L); y = math.sqrt(max(0, l0 * l0 - x * x)); return a + u * x + A(-u[1], u[0]) * y * side, a + u * L
def owner(c, x, z, k=1., lean=0., bob=0., nod=0., handr=(1.0, 1.7), handl=(-.95, 1.35), footr=(.40, .14), footl=(-.34, .14), hat=True, case=True, smile=0., arm_only=False):
    """hat = None: he holds it himself; arm_only draws just the arm he reaches out with. returns his hand (and where the hat belongs)"""
    f = tr(x, z + bob, k, lean); sr, sl = A(.52, 2.42), A(-.52, 2.42); er, hr = two(sr, A(handr), .78, .74, 1); el, hl = two(sl, A(handl), .74, .70, -1); w = 12.
    if arm_only: body(c, f, [limb(sr, er, .17, .15), limb(er, hr, .15, .12), oval(*hr, .185)], w); return f(hr)
    kr, fr_ = two(A(.30, 1.15), A(footr) + (0, .06), .56, .54, 1); kl, fl = two(A(-.28, 1.15), A(footl) + (0, .06), .56, .54, 1); H = tr(*(f(A(.10, 3.12))), k, lean + nod)
    if case: g = tr(*f(hl), k, lean * .5 + .04 * math.sin(c.T * 3)); body(c, g, [np.array([(-.62, -.28), (.62, -.28), (.62, -1.12), (-.62, -1.12)])], w); ink(c, g, [[(-.20, -.28), (-.17, -.04), (.17, -.04), (.20, -.28)], [(-.34, -.30), (-.34, -1.10)], [(.34, -.30), (.34, -1.10)]], 10)
    body(c, f, [limb((-.28, 1.15), kl, .22, .19), limb(kl, fl, .19, .15), oval(fl[0] + .13, fl[1] - .02, .33, .16), limb(sl, el, .17, .15), limb(el, hl, .15, .12), oval(*hl, .185)], w)
    body(c, f, [limb((.30, 1.15), kr, .22, .19), limb(kr, fr_, .19, .15), oval(fr_[0] + .13, fr_[1] - .02, .33, .16)], w)
    body(c, f, [oval(.02, 1.62, .80, .70), oval(.02, 2.18, .68, .62), limb((.05, 2.6), (.09, 2.95), .24)], w); ink(c, f, [[(-.18, 2.74), (.10, 2.46), (.40, 2.72)], [(.12, 2.40), (.16, 1.9), (.14, 1.12)]], 10)
    body(c, H, [oval(0, 0, .50, .52), oval(-.50, -.04, .11, .15)], w)
    [dot(c, H, ex, .10, .060) for ex in (.10, .37)]; q = np.array([(.24, -.10), (.04, -.13), (-.16, -.24 + .06 * smile), (.02, -.27), (.24, -.21), (.46, -.27), (.62, -.24 + .06 * smile), (.46, -.13)]); c.fill(pxy(H(flow.smooth(np.r_[q, q[:1]], 1))), WH); body(c, H, [oval(.33, -.02, .10, .09)], 8)
    ink(c, H, [[(-.02, .27 + .05 * smile), (.17, .31 + .05 * smile)], [(.30, .31 + .05 * smile), (.46, .27 + .05 * smile)]], 10)
    if smile > .2: ink(c, H, [[(.08, -.32), (.25, -.32 - .10 * smile), (.44, -.32)]], 9)
    home = H(A(0, .36)); hat is None or straw(c, tr(*home, k, lean + nod))
    body(c, f, [limb(sr, er, .17, .15), limb(er, hr, .15, .12), oval(*hr, .185)], w); return f(hr), home, lean + nod
def straw(c, f): body(c, f, [np.r_[oval(0, .02, .54, .52, a0=0, a1=180), [(-.54, .02)]], oval(0, 0, 1.02, .155)], 12); ink(c, f, [[(-.52, .15), (0, .08), (.52, .15)]], 12); ink(c, f, [oval(0, 0, 1.02, .155, a0=180, a1=360)], 12, seed=4)
def key(c, f, a=1., col=GRN):
    """hangs from its ring at the origin"""
    q = [oval(0, -.36, .33), np.array([(-.075, -.66), (.075, -.66), (.075, -1.72), (-.075, -1.72)]), np.array([(.05, -1.34), (.36, -1.34), (.36, -1.48), (.05, -1.48)]), np.array([(.05, -1.58), (.44, -1.58), (.44, -1.72), (.05, -1.72)])]; body(c, f, q, 11, col=col, fill=(26, 44, 16)); body(c, f, [oval(0, -.36, .12)], 8, col=col, fill=CARD)
def bag(c, f): body(c, f, [oval(0, .62, .78, .66), np.array([(-.20, 1.2), (-.34, 1.62), (.34, 1.62), (.20, 1.2)])], 12); ink(c, f, [[(-.28, 1.24), (0, 1.17), (.28, 1.24)]], 12); c.words('$', pxy(f(np.array([(-.5, 1.12), (.5, 1.12), (.5, .10), (-.5, .10)]))), 1, WH, fit=True)
# ================================================================ the shots
cam(-9, 1.0, .5, d=0); cam(CB, 2.0, .5, d=0); cam(CB2, V.S0, .5, d=0); cam(CC, 1.0, .5, d=0); cam(tA0, V.S0, .66, d=0); cam(tA1, 1.0, .5, d=0); cam(tIn, V.S0, .5, d=tDay - tIn); cam(CE, V.S0, .60, d=0); cam(CF, 1.0, .72, d=0); cam(CF2 - .38, 1.07, .72, d=.9); cam(CF3 - .38, 1.0, .72, d=.9); cam(CG, 1.0, .5, d=tG1 - tG0)      # (two small moves carry the jumps in his take)
CLOSE = 2750.                                                               # captions: one height over the set, one under his chin
R['words'][:] = [(a, b, w.rstrip(',') + '.' if 23.9 < a < 24.7 and w.rstrip(',') in ('did', 'first') else w) for a, b, w in R['words']]      # (a break after 'did' and after 'first': short lines, clear of the thing on his thumb)
CAPY += [(0, CB, 590), (CB, CC, CLOSE), (CC, tA0, 590), (tA0, tA1, CLOSE), (tA1, at('in corporate') - .06, 590), (at('in corporate') - .06, CF, CLOSE), (CF, 99, 590)]; MUTE += [(at('100% vendor') - .1, CB), (at('to my billionaire') - .20, at('to my billionaire') + .13), (at('in corporate') - .2, at('in corporate') + .22), (tA0, at('my first ever') - .06), (CC - .05, CC), (CF - .05, CF)]
def act(t0, t1, **k):
    """a scene that begins and ends exactly on a cut"""
    def d(f): h = lambda c, t: (stand(c, c.T), f(c, c.T)) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - .45, t1, **k)(flow.shutter(3)(h)); return f
    return d
@act(0, CB)
def everybody(c, T):
    """1. the same spot"""
    heads(c, T); thing(c, T, said=1., imp=stamp(T, IMP), scam=stamp(T, SCAM))
@act(CB2, CC)
def behind_him(c, T):
    """his face, daylight; on "impossible" they are there again, behind his real shoulders"""
    t0 = at('impossible', after=18) - .20
    for j, (x, z) in enumerate(((-4.42, 3.45), (4.46, 3.55), (-3.72, 1.45), (3.92, 1.50))):
        r = flow.land(T - t0 - .07 * j, .30, .08); r > .01 and card(c, (x, -2.7), (x, lerp(-2.4, z, r)), .05 * math.sin(T * 7 + j) * (1 if x < 0 else -1), pi, j, .78)
@act(CC, tUp + .95)
def shown(c, T):
    """2. he shows it to one old man"""
    H = hero(T); inhand = H[3] < .55; tM = at('to my billionaire') - .30
    if not inhand: thing(c, T)
    if T > tM and not near(T):
        go = seg_(T, tUp - .05, tUp + .75); u = flow.land(T - tM, .55, .05); amaz = at('amazing') + .02; am = flow.land(T - amaz, .22, .16) if T > amaz else 0.; lean = seg_(T, at('and he goes') - .1, at('amazing') - .1); chk = seg_(T, at('check out') - .5, at('check out') - .05); six = at('six figures') - .1; sx = six < T < at('and he goes') - .25
        h = thumb(T); bl = 1 - max([0.] + [math.exp(-((T - b) / .06) ** 2) for b in (22.1, CC2 + .02, CD + .02)])      # (he blinks exactly where the take jumps)
        look = (lerp(0, (h[0] + 1.1 * lean) / 6, chk), lerp(0., -.95, chk)); fr = seg_(T, at('100% vendor', after=20) - .1, at('100% vendor', after=20) + .35) * (1 - seg_(T, six - .2, six)); one = seg_(T, at('first ever') - .1, at('first ever') + .25) * (1 - fr); up = [-.22 * chk - .20 * fr + .90 * am, -.22 * chk + .55 * one - .20 * fr + .80 * am]; tl = [.05 + .22 * fr - .16 * am, .05 + .22 * fr - .10 * one - .16 * am]
        f0 = tr(-1.1 * lean - 10.5 * go, 2.25 + 7.5 * (1 - u) + .02 * math.sin(T * 1.3) - .35 * chk * (1 - am) - .60 * am, 1. + .05 * am, .10 * lean + .006 * math.sin(T * .9) + .055 * one * (1 - lean) - .03 * fr)
        mentor(c, f0, look, up, tl, open_=bl * (1 - .25 * fr) + .12 * am, pup=.46 - .10 * am, inside=figures(T) if sx else None, shine=am)
    if inhand:
        with c.front(): thing(c, T)
def years(c, T):
    """thirty, forty: a stroke for every year, cut into the two posts of the door"""
    t30, t40 = at('30', after=30) - .06, at('40 year') - .04; H = hero(T); to = DOOR.place(*H[1:4]); k = H[3] / U2
    for s in (-1, 1):
        for g in range(4):
            for j in range(5):
                n = g * 5 + j; t = t30 + .026 * n if g < 3 else t40 + .05 * j; p = cl((T - t) / .09)
                if p <= 0: continue
                x, z = s * (DOOR.wd / 2 - DOOR.W / 2), DOOR.H - 1.72 - g * 1.12; q = [(x - .33 + .22 * j, z + .36), (x - .33 + .22 * j - .02, z - .36)] if j < 4 else [(x - .47, z - .22), (x + .47, z + .24)]; c.pen(to(A(q)), WH, 10.5 * k, p, seed=n * 3 + (s > 0), wob=.8)
@act(tUp + .95, tDay)
def the_turn(c, T):
    """3. the turn, and through the door"""
    thing(c, T); T > at('30', after=30) - .1 and years(c, T)
    if day(T) > 0: c.glow((0, 1., 0), 3.5, WH, .5 * day(T))
tBag, tKey, tDrop, tCoins = at('outside of financial') + .52, at('will accept') - .12, at('down deals') + .02, at('happy to accept') - .18
OK_ = 1.24                                                                   # his size
FLOOR = PF[1] - (DOOR.H / 2) * PF[2]                                         # the top of the sill, beside him
@act(CF, END + 1)
def opened(c, T):
    """4. the door. the one who opens it is not after the money: he kicks the bag away, lets go of the key, and holds out his hat for one coin after the other"""
    H = hero(T); s_ = H[3] / PF[2]; P = lambda x, z: (H[1] + (x - PF[0]) * s_, H[2] - (DOOR.H / 2) * H[3] + (z - FLOOR) * s_)
    there = T < tG0 + 1.0
    if there:
        inn = seg_(T, CF - .25, CF + .75); out_ = into((T - tG0 + .25) / 1.0, 2); x = lerp(-5.9, -3.0, inn) - 4.6 * out_; walk = (x + 5.9) * 2.1; going = (1 if T < CF + .75 or T > tG0 - .2 else 0); st = lambda ph: (.42 * math.cos(ph), .14 + .30 * max(0., math.sin(ph)))
        k0 = seg_(T, tBag - .34, tBag - .12); k1 = seg_(T, tBag - .12, tBag); k2 = seg_(T, tBag + .16, tBag + .5); kick = -.55 * k0 * (1 - k1) + 1.0 * k1 * (1 - k2); footr = (.40 + kick * .95, .14 + abs(kick) * .42) if not going else A(st(walk)); footl = (-.34, .14) if not going else A(st(walk + pi))
        r1 = seg_(T, tKey - .25, tKey + .15); r2 = seg_(T, tDrop + .12, tDrop + .5); hr = keys(T, (tKey - .3, (.95, 1.55)), (tKey - .05, (.70, 1.75)), (tKey + .28, (1.95, 2.62)), (tDrop + .10, (1.95, 2.62)), (tDrop + .45, (1.1, 1.7)), (tCoins - .72, (1.0, 1.7)), (tCoins - .34, (.78, 3.30)), (tCoins + .06, (1.42, 1.62)), (tG0 - .46, (1.42, 1.62)), (tG0 - .06, (.78, 3.30)), (tG0 + .3, (1.0, 1.6)))
        off = tCoins - .34 < T < tG0 - .06; he = seg_(T, tCoins - .34, tCoins + .02) * (1 - seg_(T, tG0 - .42, tG0 - .06)); land_ = [tCoins + .62 + .385 * i for i in range(5)]; dip = sum(.10 * math.exp(-(T - t) * 9) * math.sin(min(1, (T - t) * 14) * pi / 2) for t in land_ if T > t); hr = A(hr) - (0, dip); smile = seg_(T, tCoins - .1, tCoins + .3); nod = -.05 - .10 * seg_(T, tBag - .7, tBag - .3) * (1 - seg_(T, tBag + .3, tBag + .7)) - .09 * r1 * (1 - r2) + .5 * dip
        kw = dict(lean=.05 * kick - .03 * r1 * (1 - r2), bob=.07 * abs(math.sin(walk)) * going, nod=nod, handr=hr, footr=footr, footl=footl, smile=smile); px_, pz_ = P(x, FLOOR)
        with inside(c, DOOR.hole(*H[:4], wide=1.) if T > tG0 - .1 else None): hp, home, ha = owner(c, px_, pz_, OK_ * s_, hat=None if off else True, **kw)
    thing(c, T, imp=0., scam=0.); c.glow((H[1], 1., 0), 3.5, WH, .5 * day(T))
    if there:
        if tKey - .2 < T < tG0 - .3: hp = owner(c, px_, pz_, OK_ * s_, arm_only=True, **kw)
        if tKey - .1 < T < tDrop: sw = .30 * math.exp(-(T - tKey) * 1.3) * math.sin((T - tKey) * 7.5) if T > tKey else 0.; key(c, tr(hp[0], hp[1] - .10, 1.15 * ease((T - tKey + .1) / .2), sw))
        elif tDrop <= T < tDrop + .85: t = T - tDrop; q = P(1.95 * OK_ - 3.0, FLOOR); key(c, tr(q[0] + .09 + 2.9 * t, q[1] + 3.08 - 13. * t * t, 1.15, .5 * t))      # behind his shoulder, and a moment later he has something in his hands
        bx, bz = P(-.75, FLOOR); u = T - tBag
        if u < 0: bag(c, tr(bx, bz, 1.05))
        elif u < 1.1: bag(c, tr(bx + 9.5 * u, bz + 5.8 * u - 7.5 * u * u, 1.05, -4.6 * u))
        for i, t in enumerate(land_):
            q = (T - (t - .95)) / .95
            if 0 < q < 1:
                g = q * 3; j = int(g); v = g - j; xa, xb = [1.9, .55, -.45, hp[0] + .32][j:j + 2]; zf = FLOOR + .45; za, zb = [zf + .2, zf, zf, hp[1] - .12][j:j + 2]; c.coin((lerp(xa, xb, v), 0, lerp(za, zb, v) + (.62 if j < 2 else .93) * 4 * v * (1 - v)), .44, .12, rot(yaw=.5 * math.sin(g * 2.2), roll=-g * .9), GRN, 12)
        if off: g = A(hp) + (.32 * he, .02); g = home * (1 - he) + g * he; straw(c, tr(g[0], g[1], OK_ * s_, ha * (1 - he) - pi * he))
