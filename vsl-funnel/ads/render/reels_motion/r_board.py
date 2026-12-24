"""board: "I never worked a day in healthcare." A man with ten arms sits in a bright treatment room. With every "I'm not" two of them go. Then we see whose they were.
Nobody is ever drawn: four bodies, one lamp, his real wall (../lab/shadow_people.py). Full daylight from the first frame to the last."""
import math
import numpy as np, cv2
import vert as V, motion as M, shadow_people as SP
from motion import *
from vert import at, end, cam, CAPY, MUTE
R = V.R; END = R['len']; A = np.array; pi = math.pi; P = SP.pose; per = SP.person; but = SP.but; blend = SP.blend; keys_ = SP.keys
seg_ = lambda T, a, b: ease((T - a) / (b - a))
def cut(t): return min((q[0] / F for q in R['seg']), key=lambda q: abs(q - t)) - .0205       # the cut in his footage nearest to second t, half a frame early
ROOM = SP.room(vl=(4931, 1207), vr=(67, 1207), corner=(2404, 1828), top=(2388, 37), lens=1.05, ledge=2.47, recess=.17); SP.install()
C1, C2, C3, C4, C5, C6, C7, C8, C9, CA, CB, CC, CD, CE = map(cut, (5.17, 7.72, 9.09, 10.93, 13.18, 15.06, 17.56, 30.36, 33.32, 37.50, 40.17, 41.79, 55.51, 59.43))
MID, LEFT = (0., 1.0, 1.6), (-.9, 1.0, 1.6)
def spot(x, Z, lp=MID):
    """where somebody has to stand, Z metres from the lens, so that his shadow falls at reference pixel x"""
    X = ROOM.hit(x, 1207.); k = (lp[2] - Z) / (lp[2] - X[2]); return (float(lp[0] + (X[0] - lp[0]) * k), Z)
def him(T):
    """his head on the real wall: reference pixels, steady"""
    i = V._i(T); f = V.srcf(T); q = SP.ground().cam(f) @ (R['hx'][i], 900., 1.); return float(q[0])
# ================================================================ how they stand
FOLD = dict(L=('c', .10, -.10, .20), R=('c', -.12, -.12, .20), dL=((-1, .1, .2), (0, -.3, -1)), dR=((1, .1, .2), (0, -.3, -1)), eL=(1, -.6, -.2), eR=(-1, -.6, -.2))
HIPS = dict(L=('b', .23, .03, .04), R=('b', -.23, .03, .04), eL=(1, 0, -.5), eR=(-1, 0, -.5))
LOUNGE = dict(L=('h', .13, .02, -.10), R=('h', -.13, .02, -.10), eL=(1, .25, -.1), eR=(-1, .25, -.1), dL=((-.8, .3, -.3), (0, 0, 1)), dR=((.8, .3, -.3), (0, 0, 1)))
SHRUG = dict(L=('c', .36, -.02, .22), R=('c', -.36, -.02, .22), dL=((.5, .5, .6), (0, 1, -.2)), dR=((-.5, .5, .6), (0, 1, -.2)), shrug=1.)
SIT = dict(sit=.52, footL=(.12, 0, .46), footR=(-.12, 0, .42)); KNEES = dict(L=('b', .13, .07, .40), R=('b', -.13, .07, .40))
# ================================================================ ten arms: four people in line behind him, only their arms show
ARM = (0., 1.02, 1.6); FAN = (('max', 74, -1.42), ('leo', 46, -1.50), ('fin', 18, -1.58), ('ada', -12, -1.66)); BEND = (.97, .95, .90, .83)
def fan(T, name, ang, Z, up=1., sh=0., i=0, x=None):
    """up 0..1: folded away behind his back .. fully out; sh: they shrug with him"""
    q = ease(cl(up * 1.15 - .15)); a0 = ang + 4. * math.sin(T * 1.25 + i * .75); o = []
    for s in (1, -1):
        a = lerp(-62 + i * 6, a0 + 2.5 * math.sin(T * 1.7 + i + s), q); a = lerp(a, a * .82 - 4, sh); k = lerp(.22, BEND[i] + .02 * math.sin(T * 1.6 + i * 1.3 + s), q) * lerp(1, .84, sh); r = .58 * k; h = math.radians(a + lerp(0, -38, sh) + 6 * math.sin(T * 1.9 + i * .9 + s * .6)); o.append((('c', s * (.17 + r * math.cos(math.radians(a))), .24 + r * math.sin(math.radians(a)), -.02), ((s * math.cos(h), math.sin(h), 0), (0, 0., 1.))))
    cu = [cl(.05 + .10 * math.sin(T * 2.1 + i * .8 + j * .55) + .5 * (1 - q)) for j in range(5)]; b = SP.body(name); return per(name, P(at=spot(him(T) if x is None else x, Z, ARM), sit=.95 - (b.sho - b.hip[1]) - .10 - .30 * (1 - q), L=o[0][0], R=o[1][0], dL=o[0][1], dR=o[1][1], eL=(.25, -1, -.2), eR=(-.25, -1, -.2), fL=cu, fR=cu))
GO = (at('doctor') + .12, at('healthcare professional') + .75, at('single dollar') - .05, at('in healthcare', 1) + .25)
@SP.scene(0, C2)
def ten(T):
    t = at("I'm not a doctor"); sh = seg_(T, t - .05, t + .45) * (1 - seg_(T, t + 1.0, t + 1.5)); o = [SP.lamp(ARM, r=.02)]
    for i, (n, a, z) in enumerate(FAN):
        up = 1 - cl((T - GO[i]) / .62)
        if up > .02: o.append(fan(T, n, a, z, up, sh, i))
    return o
# ================================================================ the empty seat, and the first one who takes it
STOOL0, STOOL1, SEATH = (.83, -2.76), (1.055, -2.62), .62                   # where the real stool stands, and where it is pulled to (room metres); height of its seat
tPull = at('creative') - .22; tSit = at('directors') + .22
def roll(T): """0..1: how far the stool has rolled: a tug, a glide, a small settle"""; u = cl((T - tPull - .10) / 1.0); return 1 - (1 - u) ** 2.6
def sink(T): """metres the seat gives under a weight"""; u = T - tSit; return 0. if u <= 0 else .032 * (1 - math.exp(-u * 9) * math.cos(u * 17))
def stool_at(T): r = roll(T); return (lerp(STOOL0[0], STOOL1[0], r), lerp(STOOL0[1], STOOL1[1], r))
tBack = at('fast forward') + .52                                              # time runs: the room is as it was
_st = {}
def real_stool(bg, T, K, A_):
    """the stool itself: cut out of the empty room, the place behind it painted in, rolled along the real floor. Its seat gives under somebody who is not there"""
    if not tPull - .05 <= T < tBack + .2 or V.camera(T)[0] > 1.7: return bg
    if not _st:
        import json; _st.update(json.load(open(M.LF + '/room/sp_stool.json')), low=cv2.imread(M.LF + '/room/sp_stool_low.png', -1), top=cv2.imread(M.LF + '/room/sp_stool_top.png', -1)); f = cv2.imread(M.LF + '/room/sp_fill.png'); h, w = f.shape[:2]; e = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[None], np.arange(h)[:, None]) / 12.; _st['fill'] = np.dstack([f, (np.clip(e, 0, 1) * 255).astype(np.uint8)]); G = SP.ground(); _st['ref'] = G.tall[SP.EXT + 1450:SP.EXT + 1600, G.ox + 3060:G.ox + 3200].reshape(-1, 3).mean(0) + 1.
    o = np.array([[1, 0, _st['x0']], [0, 1, _st['y0']], [0, 0, 1.]]); q = (A_ @ (3130., 1525., 1.))[:2].astype(int); r = int(50 * K * V.camera(T)[0]); p = bg[max(0, q[1] - r):q[1] + r, max(0, q[0] - r):q[0] + r]; g = np.clip((p.reshape(-1, 3).mean(0) + 1.) / _st['ref'], .93, 1.07) if p.size and q[0] + r < bg.shape[1] else None; a = 1 - seg_(T, tBack, tBack + .2)
    x, z = stool_at(T); k = STOOL0[1] / z; X = 1920 + 2359 * x / -z; m = np.array([[k, 0, X - k * _st['ax']], [0, k, 1207 * (1 - k)], [0, 0, 1.]]); bg = SP.lay(bg, _st['fill'], (A_ @ o)[:2], a, g)
    c = (A_ @ m @ (_st['ax'], 2095., 1.))[:2]; s = k * A_[0, 0]; h, w = bg.shape[:2]; yy, xx = np.mgrid[0:h:4, 0:w:4].astype(np.float32); d = np.exp(-(((xx - c[0]) / (190 * s)) ** 2 + ((yy - c[1]) / (62 * s)) ** 2) ** 1.3) * .34 * a; y0 = int(max(0, c[1] - 160 * s)); d = cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR)[y0:, :, None]; bg[y0:] = (bg[y0:] * (1 - d)).astype(np.uint8)       # it darkens the carpet under itself
    bg = SP.lay(bg, _st['low'], (A_ @ m @ o)[:2], a, g); dy = sink(T) * 2359 / STOOL0[1] * -1; return SP.lay(bg, _st['top'], (A_ @ m @ np.array([[1, 0, 0], [0, 1, dy], [0, 0, 1.]]) @ o)[:2], a, g)
SP.PROPS.append(real_stool)
WORK = (-.75, .80, 1.6); sp_ = lambda x, Z: spot(x, Z, WORK)
def his(a=.75): return dict(him=a, hz=1.02)
def day(T): return [SP.lamp(WORK, r=.045, **his()), SP.tris(*SP.stool(stool_at(T), h=SEATH - sink(T)))]
def reach(T):
    """his own shadow does what he does not: it takes the empty stool by the seat"""
    p = seg_(T, tPull - .42, tPull) * (1 - seg_(T, tPull + 1.15, tPull + 1.7)); s = stool_at(T + .09); g = A((s[0] - .06, .60, s[1] + .02)); L_ = A(WORK); h = L_ + (g - L_) * .52        # the point on the way of the light where a hand covers the seat
    return P(at=(.06, -1.02), sit=.45, L=[(p, 'w', tuple(h)), (1 - p, 'b', (.20, .02, .10))], dL=((.75, -.45, -.5), (0, -1, .2)), eL=(.4, -.6, -.4), fL=(.2, .25, .3, .3, .3)), p
def on_stool(T, **k): x, z = stool_at(T); return but(P(at=(x, z), yaw=-52, **{**SIT, 'sit': SEATH - .01 - sink(T)}, L=('b', .15, .06, .36), R=('b', -.13, .16, .30), dL=((-.2, -.2, 1), (0, -1, 0)), lean=3), **k)
MAXIN = [(1.55, .35), (1.42, -1.4), (1.24, -2.52)]
def max_board(T):
    """walks in from behind the lens, turns and takes the seat"""
    sit = on_stool(T); up = P(at=(sit['at'][0] - .02, sit['at'][1] + .30), yaw=-62, L=('b', .22, .05, .10), R=('b', -.22, .05, .10)); w = SP.stroll(T, C6 - .75, MAXIN, up, v=1.75, stride=.74); e = ease((T - (tSit - .62)) / .72); q = blend(w, sit, e); return but(q, lean=q['lean'] + 26 * math.sin(pi * e)) if 0 < e < 1 else q        # leans forward on the way down, like everybody
@SP.scene(C4, C7)
def seat(T):
    q, p = reach(T); o = day(T); p > .01 and o.append(per('you', q, only='armL')); T > C6 - .8 and o.append(per('max', max_board(T))); return o
# ================================================================ the board: one after the other, each on his word
S_ADA, S_LEO, S_FIN = sp_(2440, -2.75), sp_(1440, -2.35), sp_(900, -2.1)
tAda, tLeo, tFin = at('CEOs') - 1.7, at('legal') - 1.15, at('finance') - 1.15
def look(p, *h): return but(p, head=tuple(a + b for a, b in zip(p['head'], h)))
def ada_b(T): return SP.stroll(T, tAda, [(1.75, -.2), (1.5, -1.9), S_ADA], P(at=S_ADA, yaw=22, head=(20, 5, 0), **FOLD), v=1.75, stride=.66)
def leo_b(T): return SP.stroll(T, tLeo, [sp_(330, -2.05), S_LEO], P(at=S_LEO, yaw=58, head=(10, 3, 0), R=('b', -.23, -.05, .0), L=('b', .16, .02, .13), eL=(1, -.1, -.4)), v=1.5, stride=.74)
def fin_b(T):
    tap = [.55 + .45 * max(0, math.sin(T * 17 + j * 2.1)) * (1 if int(T * 1.7) % 3 else 0) for j in range(5)]; return SP.stroll(T, tFin, [sp_(330, -1.95), S_FIN], P(at=S_FIN, yaw=74, lean=9, head=(4, 22, 0), L=('c', .06, -.12, .34), R=('c', -.02, .0, .37), dL=((-.35, .35, .85), (0, 1, -.35)), dR=((.3, -.35, .8), (0, -1, -.4)), fR=(.3, *tap[1:])), v=1.25, stride=.60)
def group(T, a=1.):
    o = [per('max', SP.alive(max_board(T), T, 1, a))]; T > tAda and o.append(per('ada', SP.alive(ada_b(T), T, 2, a))); T > tLeo and o.append(per('leo', SP.alive(leo_b(T), T, 3, a), props=[SP.case('R')])); T > tFin and o.append(per('fin', SP.alive(fin_b(T), T, 4, a), props=[SP.card('L', (.13, .19, .022))])); return o
def names(c, t):
    T = c.T; k = lambda w: cl((T - at(w) + .05) / .45); out_ = cl((T - C8 + .5) / .4)
    T < C8 and (SP.label(c, 'CEOs', 'r', .62, 2.05, .17, k('CEOs'), out_), SP.label(c, 'LEGAL', 'l', 1.92, 2.28, .17, k('legal'), out_), SP.label(c, 'FINANCE', 'l', 2.52, 2.02, .15, k('finance'), out_))
@SP.scene(C7, C8, ink=names)
def board(T): return day(T) + group(T)
# ================================================================ a shadow signs in real ink
SIG = [(1.98, 1.50), (1.93, 1.62), (1.90, 1.47), (1.86, 1.58), (1.82, 1.49), (1.77, 1.54), (1.72, 1.49), (1.62, 1.53)]
tSig = at('do my first deal') - .1
def deal(c, t):
    T = c.T; sheet = [(2.12, 2.10), (1.55, 2.10), (1.55, 1.36), (2.12, 1.36), (2.12, 2.10)]; SP.ink(c, 'l', sheet, seg_(T, C8 - .1, C8 + .45), 10)
    for i, y in enumerate((1.96, 1.86, 1.76)): SP.ink(c, 'l', [(2.02, y), (1.66 + .06 * (i == 2), y)], seg_(T, C8 + .2 + i * .1, C8 + .5 + i * .1), 6, seed=i + 5)
    SP.ink(c, 'l', SIG, cl((T - tSig) / .75), 9, seed=9); SP.ink(c, 'l', [(1.80, 1.80), (1.72, 1.70), (1.50, 2.02)], ease((T - tSig - .95) / .3), 19, (92, 176, 40), seed=2)
@SP.scene(C8, C9, ink=deal)
def first_deal(T):
    g = {x['name']: x for x in group(T)}; u = cl((T - tSig) / .75); n = len(SIG) - 1; k = min(n - 1e-6, u * n); j = int(k); pt = [lerp(SIG[j][q], SIG[j + 1][q], k - j) for q in (0, 1)]; X = ROOM.wall('l', pt[0], 0, pt[1]); L_ = A(WORK); h = L_ + (X - L_) * .80; e = seg_(T, C8 - .2, tSig) * (1 - seg_(T, tSig + .8, tSig + 1.3)); p = g['leo']['pose']; b = but(p, yaw=-40, head=(-10, 6, 0), R=('w', float(h[0]), float(h[1]) - .05, float(h[2]) + .05), dR=((-.6, .35, -.3), (0, -.3, -1)), eR=(-.4, -1, .1), fR=(.35, .3, .5, .6, .7)); g['leo'] = {**g['leo'], 'pose': blend(p, b, e), 'props': [SP.pen('R')]}; return day(T) + list(g.values())
# ================================================================ time runs: the sun crosses the room, and they are still there
tFF, tNow = at('fast forward') - .05, at('they are my') - .30
ROW = {'fin': (1000, -1.95, 14), 'leo': (1500, -2.1, 8), 'max': (2360, -2.35, -8), 'ada': (2830, -2.1, -14)}
def row(n, T, **k): x, z, y = ROW[n]; return but(P(at=spot(x, z), yaw=y, **{'fin': HIPS, 'leo': FOLD, 'max': HIPS, 'ada': FOLD}[n]), **k)
def advise(n, T):
    """the two beside him lean in, a hand at the mouth"""
    q = row(n, T)
    if n == 'leo': q = blend(q, but(q, at=spot(1560, -2.1), yaw=62, lean=13, head=(0, 6, 0), R=('h', .02, -.02, .16), dR=((.3, .9, .2), (.9, 0, .3)), eR=(-.5, -1, .2), L=('b', .2, -.02, .05), dL=None, fR=(.2, .1, .1, .1, .1)), ADV(T))
    if n == 'max': q = blend(q, but(q, at=spot(2290, -2.35), yaw=-62, lean=13, head=(0, 6, 0), L=('h', -.02, -.02, .16), dL=((-.3, .9, .2), (-.9, 0, .3)), eL=(.5, -1, .2), R=('b', -.2, -.02, .05), dR=None, fL=(.2, .1, .1, .1, .1)), ADV(T))
    return q
ADV = lambda T: seg_(T, at('my advisors') - .15, at('my advisors') + .45) * (1 - seg_(T, C1 + 99, C1 + 100))
def sun(T):
    p = ease((T - tFF) / (tNow - tFF)); q = cl(p * 2); q2 = cl(p * 2 - 1); return ((lerp(-.75, 2.9, q), .8 + .7 * math.sin(pi * q), 1.6) if p < .5 else (lerp(-3.2, 0., q2), .8 + .7 * math.sin(pi * q2) * (1 - q2), 1.6)), p
MID2 = (0., .8, 1.6)
@SP.scene(C9, CA)
def forward(T):
    lp, p = sun(T); g = {x['name']: x for x in group(T)}; e = ease((T - tFF - .15) / (tNow - tFF)); o = [SP.lamp(lp, r=.045, a=1 - .8 * max(0, 1 - abs(p - .5) / .12), **his(.75 * (1 - e)))]
    for n, x in g.items(): o.append({**x, 'pose': blend(x['pose'], SP.alive(advise(n, T), T, 5, 1.), e), 'props': x.get('props', []) if e < .5 else []})
    return o
# ================================================================ no longer formal: the ties come off; then they sit back like he does
tTie = at('formal') - .15
def tie(p):
    """a strip of cloth from the collar to the hand, then loose in the hand"""
    def f(st):
        b, Rm, Pm, q = st; h = SP.palm(st, 'R')[0]; n = Pm[b.b['neck']] + Rm[b.b['chest']] @ A((0, -.02, .10)); lo = h + A((0, -.36, 0)); e = ease((p - .45) / .3); a = n * (1 - e) + lo * e; m = (a + h) / 2 + A((0, -.05, 0)); k = [tuple(h * (1 - u) ** 2 + 2 * m * u * (1 - u) + a * u * u) for u in np.linspace(0, 1, 9)]; X = A(k); w = A((.022, 0, .0)); return np.concatenate([X - w, X + w]), A([q for i in range(8) for q in ((i, i + 1, i + 9), (i + 1, i + 10, i + 9))])
    return f
@SP.scene(CA, CC)
def casual(T):
    o = [SP.lamp(MID, r=.045)]; hard = T >= CB
    for i, n in enumerate(ROW):
        q = row(n, T); u = T - tTie - i * .14; e = seg_(u, 0, .35) * (1 - seg_(u, 1.0, 1.35)); pr = []
        if n != 'ada' and e > .02: q = blend(q, but(q, R=('c', -.26 - .22 * ease((u - .35) / .35), .20 + .12 * ease((u - .35) / .35), .22), eR=(-1, -.2, .1), dR=((-.5, .7, .3), (0, 0, 1)), fR=(.6, .8, .8, .8, .8)), e); pr = [tie(cl(u / .9))]
        l = 1. if hard else seg_(T, CB - .55, CB - .05); q = blend(q, but(P(at=q['at'], yaw=q['yaw'], **LOUNGE)), l); o.append(per(n, SP.alive(q, T, i, 1.), props=pr if l < .1 else []))
    return o
# ================================================================ your own shadow falls into the room
tYou = at('you should do') - .55; tIf = at('done acquisitions') - .5; YX, YZ = 1130, -1.75
PHONE = dict(R=('c', -.05, .0, .32), dR=((.25, .75, .55), (.2, .55, -.75)), fR=(.1, .35, .4, .45, .5), L=('b', .2, -.05, .03))
def you(T, **k):
    s = seg_(T, at('no idea') - .15, at('no idea') + .35) * (1 - seg_(T, at('right?') - .1, at('right?') + .35)); q = but(P(at=spot(YX, YZ), yaw=52, head=(0, 27, 0), **PHONE), **k); q = blend(q, but(q, L=('h', .10, .12 + .012 * math.sin(T * 16), .02), dL=((-.7, .6, -.2), (-.3, 0, 1)), eL=(1, -.2, .3), head=(-6, 8, 7)), s); return look(q, -40 * seg_(T, at('right?') - .1, at('right?') + .3), -24 * seg_(T, at('right?') - .1, at('right?') + .3), 0)
MISS = (('acq', 'leo', at('before', after=48), 1430, -2.2, 24), ('ind', 'ada', at('before', 1, after=48), 830, -2.05, 30), ('buy', 'fin', at('buy the company'), 1660, -2.45, -8), ('run', 'max', at('run the company'), 560, -1.95, 34))
WHO = [(k, n, P(at=spot(x, z), yaw=y, **(FOLD if n in ('ada', 'leo') else HIPS))) for k, n, _, x, z, y in MISS]
def gaps(c, t):
    """for every if there is somebody missing"""
    T = c.T; D = SP.outlines(WHO, MID, [('you', you(0.))])
    for k, n, t0, *_ in MISS: SP.dashes(c, D[k], cl((T - t0 + .55) / .95))
@SP.scene(CC + 1.2, CD, ink=gaps)
def yours(T): return [SP.lamp(MID, r=.045), per('you', SP.alive(SP.stroll(T, tYou - .5, [(-1.1, .55), spot(YX - 60, -.6), spot(YX, YZ)], you(T), v=1.75), T, 9), props=[SP.card('R')])]
@SP.scene(CD, CE, ink=gaps)
def money(T):
    t = at("don't have it", after=56); e = seg_(T, t - .1, t + .4); q = blend(you(T), P(at=spot(YX, YZ), yaw=0, L=('b', .36, .0, .06), R=('b', -.36, .0, .06), dL=((.8, -.5, .2), (0, -.3, 1)), dR=((-.8, -.5, .2), (0, -.3, 1)), eL=(.6, -.2, -.6), eR=(-.6, -.2, -.6), head=(0, 14, 0)), e)
    def pocket(st):
        b, Rm, Pm, _ = st; o = []
        for s in 'LR': h = SP.palm(st, s)[0]; w = Pm[b.b['hips']] + Rm[b.b['hips']] @ A(((.15 if s == 'L' else -.15), -.02, .06)); m = (h + w) / 2 + A((0, -.05, 0)); d = A((0, .055, 0)); o.append((np.stack([w + d, w - d, m + d * .9, m - d * 1.3, h + d * .5, h - d * .8]), A([(0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)])))
        return np.concatenate([o[0][0], o[1][0]]), np.concatenate([o[0][1], o[1][1] + 6])
    return [SP.lamp(MID, r=.045), per('you', SP.alive(q, T, 9), props=[SP.card('R')] if e < .3 else [pocket])]
# ================================================================ the answer: they step in behind him
SIDE = {'max': (2420, -2.5, -26), 'leo': (1450, -2.25, 26), 'fin': (1020, -2.0, 34), 'ada': (2820, -2.2, -34)}
@SP.scene(CE, END + 1)
def many(T):
    o = [SP.lamp(ARM, r=.02)]; t = (at('credibility'), at('capabilities'), at('expertise'), at('you name it')); sh = seg_(T, at('Use other') + .05, at('Use other') + .5) * (1 - seg_(T, END - .55, END - .1))
    for i, (n, a, z) in enumerate(FAN):
        x, zz, y = SIDE[n]; q = SP.alive(P(at=spot(x, zz, ARM), yaw=y, **{'fin': HIPS, 'leo': FOLD, 'max': HIPS, 'ada': FOLD}[n]), T, i); up = cl((T - t[i] - .05) / .7); f = fan(T - END, n, a, z, up, sh, i, x=him(T)); e = seg_(T, t[i] - .62, t[i] + .12); f['pose'] = blend(q, f['pose'], e); o.append(f)
    return o
# ================================================================ camera and captions
S0 = V.S0; cam(0, 1.10, .5, d=0); cam(C2, S0, .5, d=0); cam(C4, 1.3, .30, d=0); cam(C7, S0, .5, d=0); cam(at('national') - .35, 1.3, .30, d=1.0); cam(tLeo + .1, 1.22, .70, d=1.0); cam(at('these people have') - .3, 1.10, .5, d=1.1); cam(C8, 1.25, .70, d=0); cam(C9, 1.12, .5, d=0); cam(CB, 1.05, .5, d=0); cam(CC, S0, .5, d=0); cam(tYou - .7, 1.06, .74, d=1.0); cam(CD, 1.12, .74, d=0); cam(CE, 1.10, .5, d=0)
CAPY += [(0, 99, 2985.)]
