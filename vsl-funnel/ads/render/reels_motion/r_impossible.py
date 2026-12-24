"""impossible: "They said it was impossible." One object, two places to stand.
Everybody who teaches this looks at 100% vendor finance from the same spot, and from there it is the triangle that cannot exist. Then we step to his side, and the very same three beams are an open door, with daylight in it.
The object: ../lab/impossible.py. The people are small flat puppets made here."""
import math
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
DOOR = I.Door(n=6, th=40, wd=5.6); TH = 40.; U1, Z1 = 6.7 / (I.S * 8), 2.6; U2, Z2 = 1.55, -.02
tShow = at('showed it') - .35; tHand = at('mentor') - .25                    # the big thing comes down into his real open hand
tUp = at('amazing') + .72; tTurn = at('never seen something') - .33          # ... and goes up again; the turn
tIn, tDay = at('And this is') + .1, at('So the fact') - .05                  # through the door, slowly, to his face
tG0, tG1 = CG, CG + 1.15; tBack = at('what your reality') - .42; tShut = END - .28
P1, P2, PF = (0., Z1, U1), (0., Z2, U2), (2.05, 1.15, 1.2)                   # x, z, u: over his head, round him, beside him
_hs = {}
def palm(T):
    """a point over his real open hand (the one on the left), room units, steady"""
    if 'p' not in _hs:
        H = np.concatenate([np.load(f'{M.LF}/hands_{i}.npz')['p'] for i in range(4)]); n = R['n']; q = np.full((n, 2), np.nan)
        for i in range(n):
            h = H[R['fr'][i]]; o = [k for k in (0, 1) if np.isfinite(h[k]).all() and h[k][0, 0] < R['_h'][R['fr'][i], 0] - 60]
            if o: k = min(o, key=lambda k: h[k][0, 0]); q[i] = h[k][[8, 12]].mean(0)
        ok = np.isfinite(q[:, 0]); x = np.arange(n); q = np.stack([np.interp(x, x[ok], q[ok, j]) for j in (0, 1)], 1); from scipy.ndimage import median_filter, gaussian_filter1d; _hs['p'] = gaussian_filter1d(np.stack([median_filter(q[:, j], 9) for j in (0, 1)], 1), 3.2, axis=0)
    x, y = _hs['p'][V._i(T)]; v = M.VIEW(T); return A((v[0, 0] * x + v[0, 2] - M.W / 2) / M.Z, (M.H / 2 - (v[1, 1] * y + v[1, 2])) / M.Z)
UH = .285                                                                   # its size in his hand
def hand(T): p = palm(T); return p[0] + .1, p[1] + .35 + UH * I.S * 4 + .06 * math.sin(T * 2.1), UH
def arc(T, a, b, p, q):
    """from place p to place q round the left side of his head"""
    e = (T - a) / (b - a); x, z = flow.glide(e, (0, p[:2]), (.42, (-4.1, -3.4) if q[1] < p[1] else (-3.5, -.6)), (1, q[:2])) if False else (0, 0); w = ease(e); B = [A(p[:2]), A(-5.4, (p[1] + q[1]) / 2 + .4), A(q[:2])]; xz = (1 - w) ** 2 * B[0] + 2 * w * (1 - w) * B[1] + w * w * B[2]; k = ease(e * 1.25) if q[2] < p[2] else ease((e - .2) / .8); return xz[0], xz[1], p[2] * (q[2] / p[2]) ** k
def sway(T): return -15.5 * math.sin(2 * pi * T / 6.6) * (1 - ease((T - 5.2) / 1.7)) if T < 7 else 0.
def hero(T):
    """yaw, x, z, u, lock, roll"""
    if T < CB: return sway(T), *P1, True, ring(T)
    if T < CC2 or T < tUp + .95:
        if T < tHand + .4: return 0., *arc(T, tShow, tHand + .4, P1, hand(T)), True, 0.
        if T < tUp: return 9 * math.sin((T - tHand) * 1.25), *hand(T), True, 0.
        return 9 * math.sin((tUp - tHand) * 1.25) * (1 - seg_(T, tUp, tUp + .5)), *arc(T, tUp, tUp + .95, hand(T), P1), True, 0.
    if T < tIn: a = ease((T - tTurn) / 2.1); b = ease((T - tTurn - .25) / 1.85); return a * TH, 0., lerp(Z1, Z2, b), U1 * (U2 / U1) ** b, False, 0.
    if T < CE: e = ease((T - tIn) / (tDay - tIn)); u = U2 * 2.75 ** e; return TH, 0., Z2 * (1 - e) - 1.6 * e, u, False, 0.
    if T < CG: return TH, *PF, False, 0.
    b = ease((T - tG0) / (tG1 - tG0)); a = ease((T - tBack) / (tShut - tBack)); k = ease((T - tBack) / (tShut - tBack + .02)); q = [lerp(p, r, b) for p, r in zip(PF, P2)]; q = [lerp(p, r, k) for p, r in zip(q, P1)]; return TH * (1 - a), *q, False, 0.
def ring(T):
    """every blow makes it ring"""
    return sum(.030 * k * math.exp(-(T - t) * 5.) * math.sin((T - t) * 46) for t, k in ((IMP + .06, 1), (IMP2 + .06, .8), (SCAM + .06, 1.1)) if T > t + .06)
# ================================================================ light: dark set, his daylight, and the daylight in the door
def light(T):
    if T < CB: return 1.
    if T < CC: return 0.
    if T < CE: return 1. if T < tDay else 0.
    return 0. if T < CF else 1.
M.lit = light
def day(T): h = hero(T); return 0. if h[4] else ease((h[0] / TH - .12) / .6)
def room_yaw(T): h = hero(T); k = 1 - seg_(T, tIn, tDay) if tIn < T < CE else 1.; return math.radians(h[0]) * .30 * k
def daylight(bg, ctx):
    T = ctx['T']; a = day(T)
    if a < .004: return bg
    w, h = ctx['size']; im = M.office().view(M.SRCF(T), buf=False, size=(w, h), V=ctx['view'], yaw=room_yaw(T))[0]; wd = V.wide(T)
    if wd < 1: im = cv2.addWeighted(im, wd, ctx['him'], 1 - wd, 0)
    H = hero(T); q = DOOR.hole(*H[:4]) * ctx['K']; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], int(255 * a), cv2.LINE_AA, 4); m = m.astype(np.float32) / 255; return cv2.blendLinear(im, bg, m, 1 - m)
M.HOOKS['room'].append(daylight)
def stand(c, T): flow.still(c); c.oy = room_yaw(T) / .34; c.op_ = 0.; c.cam()
# ================================================================ writing on the beams
def stamp(T, t): return cl((T - t) / .13)
def words(c, T, H, said=1., imp=1., scam=1.):
    y, x, z, u, lock, roll = H; d = 0. if lock else -.85 * ease((y - 14) / 24); a = (yw := (y, x, z, u, lock, roll))
    c.words('100% VENDOR FINANCE', DOOR.quad('sign', -1.85 + d, 3.55 + d, *a, lo=.2, hi=.86), said, WH)
    if y < TH - 3:
        if imp > 0: g = .22 * (1 - imp); c.words('IMPOSSIBLE', DOOR.quad('left', 1.9 - g, 5.7 + g, *a, lo=.18 - g, hi=.86 + g), 1, RED)
        if scam > 0: g = .3 * (1 - scam); c.words('SCAM', DOOR.quad('right', 1.6 - g, 3.8 + g, *a, lo=.14 - g, hi=.82 + g), 1, RED)
def thing(c, T, w=15., **k):
    H = hero(T); w = w * float(np.clip((H[3] / U1) ** .55, .55, 1.25)); DOOR.draw(c, *H[:4], lock=H[4], roll=H[5], w=w); words(c, T, H, **k)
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
CROWD = [(-4.45, -2.55, 1.05, 0, 0), (-2.75, -3.05, .92, 1, 1), (3.0, -3.0, .95, 2, 2), (4.6, -2.45, 1.08, 3, 3)]      # x, z of the head, size, kind, order
def heads(c, T):
    y = hero(T)[0]; t0 = at('people who teach') - .15
    for x, z, k, kind, j in CROWD:
        u = flow.land(T - t0 - .24 * j, .34, .07)
        if u <= 0: continue
        no = sum(math.sin((T - t) * 2 * pi * 2.6) * math.exp(-(T - t) * 1.7) * seg_(T, t, t + .1) for t in (IMP, IMP2) if t < T < t + 2.2); lean = -.010 * y; f = tr(x - .035 * y, z - 3.2 * (1 - u) + .03 * math.sin(T * 1.7 + j), k, lean); h = tr(x - .035 * y + .10 * no * k, z - 3.2 * (1 - u) + .03 * math.sin(T * 1.7 + j), k, lean + .10 * no)
        body(c, f, [np.array([(-1.5, -3.2), (-1.42, -1.75), (-1.05, -1.22), (-.35, -.95), (.35, -.95), (1.05, -1.22), (1.42, -1.75), (1.5, -3.2)]), limb((0, -.9), (0, -.4), .30)]); ink(c, f, [[(-.52, -1.0), (0, -1.28), (.52, -1.0)], [(0, -1.28), (0, -3.2)]], 9)
        S_ = [oval(0, 0, .60, .70), oval(-.62, -.10, .13, .19), oval(.62, -.10, .13, .19)] + ([oval(0, .78, .26)] if kind == 1 else [])
        body(c, h, S_); ink(c, h, {0: [[(-.60, -.20), (-.42, -.42), (0, -.50), (.42, -.42), (.60, -.20)], [(-.50, .02), (-.44, -.24)], [(.50, .02), (.44, -.24)]], 1: [[(-.52, .30), (-.2, .56), (0, .60)], [(.52, .30), (.2, .56), (0, .60)], [(-.42, -.50), (0, -.30), (.42, -.50)]], 2: [[(-.46, -.46), (0, -.34), (.46, -.46)], [(.12, .70), (.05, .30), (-.16, .02)]], 3: [[(-.60, .12), (0, .02), (.60, .12)], [(-.30, .66), (0, .22), (.30, .66)], [(-.45, -.46), (0, -.36), (.45, -.46)]]}[kind], 9, seed=j * 7)
# ---- the mentor: a pair of glasses and two eyebrows
def brow(c, f, s, up, tilt, k=1.):
    """a bushy white brow; s = side"""
    x = np.linspace(-1, 1, 15); top = .34 * (1 - x ** 2) ** .6 + .05; tip = np.where(np.arange(15) % 2 == 0, .10, -.05); P = np.r_[np.c_[x * 1.45, top * k + tip * .8 + .16 * (1 - x ** 2)], np.c_[x[::-1] * 1.45, -.20 * k * (1 - x[::-1] ** 2) ** .5 + tip[::-1] * .7 + .16 * (1 - x[::-1] ** 2)]]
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
    """the hidden number: a dollar sign and six figures, three in each glass"""
    t0 = at('six figures') - .08
    def d(c, f, s):
        for j in range(3):
            i = j + (3 if s > 0 else 0); t = t0 + .115 * i; u = flow.land(T - t, .16, .12)
            if u <= 0: continue
            x = s * 2.15 + (j - 1) * .82 + (.12 if s < 0 else -.0); h, w_ = .62 * u, .30; q = pxy(f(np.array([(x - w_, -h), (x - w_, h), (x + w_, h), (x + w_, -h)]))); c.fill(q, GRN)
        if s < 0 and T > t0 - .12: pass
    return d
# ================================================================ the shots
cam(-9, 1.0, .5, d=0); cam(CB, V.S0, .5, d=0); cam(CB2, 1.55, .5, d=0); cam(CC, 1.0, .5, d=0); cam(tIn, V.S0, .5, d=tDay - tIn); cam(CE, 1.62, .5, d=0); cam(CF, 1.0, .30, d=0); cam(CG, 1.0, .5, d=tG1 - tG0)
CAPY += [(0, CB, 590), (CC, tIn + 3.0, 590), (CF, 99, 590)]; MUTE += [(at('100% vendor') - .1, end('finance') + .3), (IMP - .5, CB)]
def act(t0, t1, **k):
    """a scene that begins and ends exactly on a cut"""
    def d(f): h = lambda c, t: (stand(c, c.T), f(c, c.T)) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - .45, t1, **k)(h); return f
    return d
@act(0, CB)
def everybody(c, T):
    """1. the same spot"""
    heads(c, T); thing(c, T, said=1., imp=stamp(T, IMP), scam=stamp(T, SCAM))
@act(CC, tUp + .95)
def shown(c, T):
    """2. he shows it to one old man"""
    H = hero(T); inhand = H[3] < .55; tM = at('billionaire') - .35
    if not inhand: thing(c, T)
    if T > tM:
        go = seg_(T, tUp - .05, tUp + .75); u = flow.land(T - tM, .55, .05); amaz = at('amazing') + .02; am = flow.land(T - amaz, .22, .16) if T > amaz else 0.; lean = seg_(T, at('and he goes') - .1, at('amazing') - .1); chk = seg_(T, at('check out') - .5, at('check out') - .05); six = at('six figures') - .1; sx = six < T < at('and he goes') - .25
        f0 = tr(-1.1 * lean - 9 * go, 2.55 + 7.5 * (1 - u) + .06 * math.sin(T * 1.3) - .35 * chk * (1 - am) + 2.2 * go, 1. + .05 * am, .10 * lean + .025 * math.sin(T * .9)); h = palm(T); bl = 1 - max([0.] + [math.exp(-((T - b) / .06) ** 2) for b in (22.1, 25.95, 30.95)])
        dx = cl((h[0] + 1.1 * lean) / 5 + .0) - 0 if False else (h[0] + 1.1 * lean) / 6; look = (lerp(0, dx, chk), lerp(0., -.95, chk)); fr = seg_(T, at('100% vendor', after=20) - .1, at('100% vendor', after=20) + .35) * (1 - seg_(T, six - .2, six)); one = seg_(T, at('first ever') - .1, at('first ever') + .25) * (1 - fr); up = [-.22 * chk - .20 * fr + 1.15 * am, -.22 * chk + .55 * one - .20 * fr + 1.15 * am]; tl = [.05 + .22 * fr - .16 * am, .05 + .22 * fr - .10 * one - .16 * am]
        mentor(c, f0, look, up, tl, open_=bl * (1 - .25 * fr) + .12 * am, pup=.46 - .10 * am, inside=figures(T) if sx else None, shine=am)
    if inhand:
        with c.front(): thing(c, T)
@act(tUp + .95, tDay)
def the_turn(c, T):
    """3. the turn"""
    thing(c, T)
    if day(T) > 0: c.glow((0, 1., 0), 3.5, WH, .5 * day(T))
@act(CF, END + 1)
def opened(c, T):
    """4. the door, and back"""
    thing(c, T, imp=0., scam=0.); c.glow((hero(T)[1], 1., 0), 3.5, WH, .5 * day(T))
