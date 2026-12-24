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
ROOM = SP.room(vl=(4931, 1207), vr=(67, 1207), corner=(2404, 1828), top=(2388, 37), lens=1.05, ledge=2.47, recess=.25); SP.install()
C1, C2, C3, C4, C5, C6, C7, C8, C9, CA, CB, CC, CD, CE = map(cut, (5.17, 7.72, 9.09, 10.93, 13.18, 15.06, 17.56, 30.36, 33.32, 37.50, 40.17, 41.79, 55.51, 59.43))
MID = (0., .60, 1.6); stand = SP.stand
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
ARM = (0., 1.02, 1.6); FAN = (('max', -.46), ('leo', -.84), ('fin', -1.22), ('ada', -1.50)); LFT, RGT = ((75, .97), (52, .93), (27, .86), (2, .80)), ((86, .97), (45, .83), (20, .82), (-6, .77))       # (angle, how straight) of every arm, picture left and right
def fan(T, name, Z, up=1., sh=0., i=0, x=None):
    """up 0..1: folded away behind his back .. fully out; sh: they shrug with him"""
    q = ease(cl(up * 1.15 - .15)); o = []
    for s, (ang, k0) in ((1, RGT[i]), (-1, LFT[i])):
        a = ang + 3.2 * math.sin(T * 1.25 + i * .75) + 2.2 * math.sin(T * 1.7 + i + s); a = lerp(-62 + i * 6, a, q); a = lerp(a, a * .90 - 5, sh); k = lerp(.22, k0 + .018 * math.sin(T * 1.6 + i * 1.3 + s), q) * lerp(1, .90, sh); r = .58 * k; h = math.radians(a + lerp(0, -22, sh) + 6 * math.sin(T * 1.9 + i * .9 + s * .6)); o.append((('c', s * (.17 + r * math.cos(math.radians(a))), .24 + r * math.sin(math.radians(a)), -.02), ((s * math.cos(h), math.sin(h), 0), (0, 0., 1.))))
    cu = [cl(.05 + .10 * math.sin(T * 2.1 + i * .8 + j * .55) * (1 - sh) + .5 * (1 - q)) for j in range(5)]; b = SP.body(name); return per(name, P(at=spot(him(T) if x is None else x, Z, ARM), sit=.99 - (b.sho - b.hip[1]) - .10 - .34 * (1 - q), L=o[0][0], R=o[1][0], dL=o[0][1], dR=o[1][1], eL=(.25, -1, -.2), eR=(-.25, -1, -.2), fL=cu, fR=cu), only='arms')
GO = (at('doctor') + .12, at('healthcare professional') + .75, at('single dollar') - .05, at('in healthcare', 1) + .25)
@SP.scene(0, C2)
def ten(T):
    t = at("I'm not a doctor"); sh = seg_(T, t - .05, t + .45) * (1 - seg_(T, t + 1.0, t + 1.5)); o = [SP.lamp(ARM, r=.016)]
    for i, (n, z) in enumerate(FAN):
        up = 1 - cl((T - GO[i]) / .62)
        if up > .02: o.append(fan(T, n, z, up, sh, i))
    return o
# ================================================================ the empty seat, and the first one who takes it
STOOL0, STOOL1, SEATH = (.83, -2.76), (1.055, -2.62), .62                   # where the real stool stands, and where it is pulled to (room metres); height of its seat
tPull = end('get creative', 1) + .12; tSit = at('directors') + .34; tIn = at('I built') - .62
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
def his(a=.55): return dict(him=a, hz=1.02)
def day(T): return [SP.lamp(WORK, r=.045, **his(.55 * (1 - seg_(T, tBd, tBd + 1.)))), SP.tris(*SP.stool(stool_at(T), h=SEATH - sink(T)))]
def on_stool(T, **k): x, z = stool_at(T); return but(P(at=(x, z), yaw=-52, **{**SIT, 'sit': SEATH - .01 - sink(T)}, L=('b', .24, .10, .32), R=('b', -.22, .11, .30), eL=(1, .15, -.3), eR=(-1, .15, -.3), dL=((-.5, -.3, .8), (0, -1, 0)), dR=((.5, -.3, .8), (0, -1, 0)), lean=4), **k)
MAXIN = [spot(4300, .45, WORK), spot(3500, -.75, WORK), spot(3080, -2.05, WORK)]
def max_board(T):
    """walks in from behind the lens (huge and soft, then small and sharp), stops, looks at the seat, sits down, looks at him"""
    sit = on_stool(T, head=(0, 6, 0)); sit = blend(sit, but(sit, head=(-30, 2, 0), lean=1), seg_(T, tSit + .55, tSit + 1.05)); up = P(at=(sit['at'][0] + .02, sit['at'][1] + .30), yaw=-62, head=(-8, 20, 0), L=('b', .22, .05, .10), R=('b', -.22, .05, .10)); w = SP.stroll(T, tIn, MAXIN, up, v=2.0, stride=.78); e = ease((T - (tSit - .55)) / .66); q = blend(w, sit, e); return but(q, lean=q['lean'] + 26 * math.sin(pi * e)) if 0 < e < 1 else q        # leans forward on the way down, like everybody
tBd = at('national') - .45                                                    # until here nothing but him and the first one
def ladder(c, t):
    T = c.T; P0 = [(.06, 1.68), (.24, 1.68), (.24, 1.83), (.41, 1.83), (.41, 1.98), (.57, 1.98), (.57, 2.13), (.72, 2.13), (.72, 2.28), (.88, 2.28)]
    if T < C5: SP.ink(c, 'r', P0, cl((T - at("can't") + .05) / 1.15), 11, seed=4); SP.ink(c, 'r', [(.10, 2.22), (.80, 1.70)], ease((T - at('conventional') - .16) / .20), 21, (58, 62, 226), seed=8)
@SP.scene(C4, tBd, ink=ladder)
def seat(T): return [SP.lamp(WORK, r=.045, **his()), SP.tris(*SP.stool(stool_at(T), h=SEATH - sink(T)))] + ([per('max', SP.alive(max_board(T), T, 1))] if T > tIn else [])
# ================================================================ the board: one after the other, each on his word
st_ = lambda x, k=1080: stand(x, k, WORK); TALL = .24; S_ADA, S_LEO, S_FIN = st_(2290, 1030), st_(1600), st_(985)
tAda, tLeo, tFin = at('CEOs') - 1.7, at('legal') - 1.15, at('finance') - 1.15
def look(p, *h): return but(p, head=tuple(a + b for a, b in zip(p['head'], h)))
def ada_b(T): return SP.stroll(T, tAda, [(1.75, -.2), (1.5, -1.9), S_ADA], P(at=S_ADA, yaw=22, h=TALL, head=(20, 5, 0), **FOLD), v=1.75, stride=.66)
def leo_b(T): return SP.stroll(T, tLeo, [st_(330), S_LEO], P(at=S_LEO, yaw=58, h=TALL, head=(10, 3, 0), R=('b', -.23, -.05, .0), L=('b', .16, .02, .13), eL=(1, -.1, -.4)), v=1.5, stride=.74)
def fin_b(T):
    tap = [.55 + .45 * max(0, math.sin(T * 17 + j * 2.1)) * (1 if int(T * 1.7) % 3 else 0) for j in range(5)]; return SP.stroll(T, tFin, [st_(330), S_FIN], P(at=S_FIN, yaw=74, h=TALL + .1, lean=9, head=(4, 22, 0), L=('c', .06, -.12, .34), R=('c', -.02, .0, .37), dL=((-.35, .35, .85), (0, 1, -.35)), dR=((.3, -.35, .8), (0, -1, -.4)), fR=(.3, *tap[1:])), v=1.25, stride=.60)
def bump(T, a, b, r=.35): """0 -> 1 -> 0"""; return seg_(T, a, a + r) * (1 - seg_(T, b - r, b))
tHush = at('across healthcare') + .95; tNod = tHush + .62                       # he stops talking: four heads turn to him, a beat, and they nod together
def nods(T, i): u = (T - tNod - i * .05) / .42; return 11 * math.sin(pi * (u % 1)) ** 2 if 0 < u < 2 else 0.
def group(T, a=1.):
    """the four of them at work: he shows him a number, she explains something to the first one; then they wait for him"""
    q = seg_(T, tHush - .1, tHush + .35); w = 1 - q; nd = [nods(T, i) for i in range(4)]; h1, h2 = bump(T, tAll + .35, tHush - .5), bump(T, tAll + .7, tHush - .3); o = [per('max', SP.alive(look(max_board(T), 34 * h2 + 4 * q, -9 * h2 + nd[0], 0), T, 1, a))]
    if T > tAda: p = ada_b(T); o.append(per('ada', SP.alive(look(blend(p, but(p, yaw=34, lean=7, R=('c', -.02 + .05 * math.sin(T * 5.3), -.02 + .05 * math.sin(T * 6.1 + 1), .40), dR=((.1, .4, .9), (0, 1, -.3)), eR=(-.6, -1, .1), head=(24, 16, 0)), h2), -46 * q, nd[1], 0), T, 2, a)))
    if T > tLeo: p = leo_b(T); o.append(per('leo', SP.alive(look(blend(p, but(p, yaw=-34, lean=4, head=(-24, 20, 0), L=('b', .20, .02, .10)), h1), 0, nd[2], 0), T, 3, a), props=[SP.case('R')]))
    if T > tFin: p = fin_b(T); p = but(p, at=tuple(lerp(p['at'][j], st_(1050)[j], seg_(T, tAll, tAll + 1.1)) for j in (0, 1))); o.append(per('fin', SP.alive(look(blend(p, but(p, L=('c', .02, .06, .46), lean=3, head=(6, 2, 0)), h1), 0, -20 * q + nd[3], 0), T, 4, a), props=[SP.card('L', (.13, .19, .022))]))
    return o
def names(c, t):
    """one name at a time, gone when it is read"""
    T = c.T
    if T >= C8: return
    for w, tx, side, u, y, cap in (('CEOs', 'CEOs', 'r', .98, 1.98, .17), ('legal', 'LEGAL', 'l', 2.05, 2.50, .17), ('finance', 'FINANCE', 'l', 2.12, 2.46, .135)): t0 = at(w) - .05; SP.label(c, tx, side, u, y, cap, cl((T - t0) / .4), cl((T - t0 - (1.05 if w == 'legal' else 1.42)) / .2))
@SP.scene(tBd, C8, ink=names)
def board(T): return day(T) + group(T)
# ================================================================ a shadow signs in real ink
SHEET = (2.06, 2.06, .62, .84)                                                # centre along the wall, height above the floor, width, height (metres)
sh_ = lambda a, b: (SHEET[0] - a * SHEET[2] / 2, SHEET[1] + b * SHEET[3] / 2)       # a -1..1 left to right, b -1..1 bottom to top
SIG = [sh_(*q) for q in ((-.62, -.52), (-.48, -.24), (-.40, -.62), (-.24, -.30), (-.14, -.58), (.02, -.40), (.14, -.58), (.30, -.44), (.62, -.50))]
tSig = at('do my first deal') - .12; dSig = .85
def deal(c, t):
    T = c.T
    if T >= C9: return
    SP.ink(c, 'l', [sh_(*q) for q in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))], seg_(T, C8 + .04, C8 + .55), 10)
    for i, (y, w) in enumerate(((.62, .66), (.34, .66), (.06, .3))): SP.ink(c, 'l', [sh_(-.66, y), sh_(w, y)], seg_(T, C8 + .25 + i * .1, C8 + .55 + i * .1), 7, seed=i + 5)
    SP.ink(c, 'l', SIG, cl((T - tSig) / dSig), 9, seed=9); SP.ink(c, 'l', [sh_(.42, .20), sh_(.66, -.06), sh_(1.16, .74)], ease((T - tSig - dSig - .14) / .28), 21, (84, 170, 36), seed=2)
def sig_at(T): n = len(SIG) - 1; u = cl((T - tSig) / dSig) * n; j = min(n - 1, int(u)); return [lerp(SIG[j][q], SIG[j + 1][q], u - j) for q in (0, 1)]
@SP.scene(C8, C9, ink=deal)
def first_deal(T):
    """a hand from behind him signs; then it lies down on his real shoulder"""
    L_ = A(WORK); B_ = spot(2030, -1.30, WORK); u, y = sig_at(T); X = ROOM.wall('l', u, 0, y); k = (WORK[2] + 1.36) / (WORK[2] - X[2]); h = L_ + (X - L_) * k; e0 = seg_(T, C8 + .05, tSig - .05); t1 = tSig + dSig + .04; e1 = seg_(T, t1, t1 + .62); base = P(at=B_, yaw=-14, sit=.36, L=('b', .2, -.1, .1), R=('b', -.20, -.1, .05), eR=(-.6, -.8, -.1), head=(-4, 4, 0)); w = but(base, R=('w', float(h[0]) + .085, float(h[1]) - .075, float(h[2]) + .02), dR=((-.75, .55, -.1), (-.2, .3, -1)), fR=(.30, .28, .5, .65, .75))
    pat = 84 * sum(bump(T, t1 + d, t1 + d + .26, .13) for d in (.72, 1.02)); g = SP.aim(V_SH[0], V_SH[1] - pat, WORK, -1.30); on = but(base, R=('w', *g), eR=(-.2, .9, .1), dR=((-.90, -.42, .1), (-.2, .4, 1)), fR=(.1, .06, .06, .08, .1))
    return [SP.lamp(WORK, r=.035), per('leo', SP.alive(blend(blend(base, w, e0), on, e1), T, 3, .3), props=[SP.pen('R', .17)] if e1 < .25 else [])]
V_SH = (1640, 1155)                                                            # where that wrist rests, so that the fingertips meet the line of his shoulder
# ================================================================ time runs: the sun crosses the room, and they are still there
tFF, tNow = at('fast forward') - .05, at('they are my') - .30
ROW = {'fin': (1010, 1080, 14), 'leo': (1490, 1100, 8), 'max': (2370, 1100, -8), 'ada': (2820, 1080, -14)}
def row(n, T, **k): x, z, y = ROW[n]; x -= 110 if n == 'leo' and CA <= T < CB else 0; return but(P(at=stand(x, z, MID), yaw=y, h=TALL, **{'fin': HIPS, 'leo': FOLD, 'max': HIPS, 'ada': FOLD}[n]), **k)
def advise(n, T):
    """the two beside him lean in, a hand at the mouth"""
    q = row(n, T)
    if n == 'leo': q = blend(q, but(q, at=stand(1090, 1060, MID), h=-.24, yaw=82, lean=33, side=0, head=(0, -4, 0), R=('h', .05, -.04, .17), dR=((.1, .95, .2), (1, 0, .1)), eR=(-.2, -1, .3), L=('b', .16, .0, .16), dL=None, fR=(.1, .05, .05, .05, .05)), ADV(T))
    if n == 'max': q = blend(q, but(q, at=stand(2790, 1060, MID), h=-.24, yaw=-82, lean=33, side=0, head=(0, -4, 0), L=('h', -.05, -.04, .17), dL=((-.1, .95, .2), (-1, 0, .1)), eL=(.2, -1, .3), R=('b', -.16, .0, .16), dR=None, fL=(.1, .05, .05, .05, .05)), ADV(T))
    return q
ADV = lambda T: seg_(T, at('my advisors') - .15, at('my advisors') + .45) * (1 - seg_(T, C1 + 99, C1 + 100))
def sun(T):
    p = ease((T - tFF) / (tNow - tFF)); q = cl(p * 2); q2 = cl(p * 2 - 1); return ((lerp(-.75, 2.9, q), .8 + .7 * math.sin(pi * q), 1.6) if p < .5 else (lerp(-3.2, 0., q2), MID[1] + .7 * math.sin(pi * q2) * (1 - q2), 1.6)), p
@SP.scene(C9, CA)
def forward(T):
    lp, p = sun(T); g = {x['name']: x for x in group(T)}; e = ease((T - tFF - .15) / (tNow - tFF)); o = [SP.lamp(lp, r=.045, a=1 - .8 * max(0, 1 - abs(p - .5) / .12), **his(.75 * (1 - e)))]
    for n, x in g.items(): o.append({**x, 'pose': blend(x['pose'], SP.alive(advise(n, T), T, 5, 1.), e), 'props': x.get('props', []) if e < .5 else []})
    return o
# ================================================================ no longer formal: the ties come off; then they sit back like he does
tTie = at('formal') - .15
def tie(p):
    """p 0..1: from the collar to the hand (taut), then it slips off and hangs from the hand"""
    def f(st):
        b, Rm, Pm, q = st; h = SP.palm(st, 'R')[0]; n = Pm[b.b['neck']] + Rm[b.b['chest']] @ A((0, -.03, .10)); e = ease((p - .42) / .26); sw = .16 * math.sin((p - .5) * 9) * math.exp(-max(0, p - .5) * 3); lo = h + A((sw - .02, -.58, 0)); a = n * (1 - e) + lo * e; m = (a + h) / 2 + A((0, -.03 * (1 - e), 0)); u = np.linspace(0, 1, 11); X = np.array([h * (1 - k) ** 2 + 2 * m * k * (1 - k) + a * k * k for k in u]); w = np.interp(u, (0, .15, .86, 1), (.016, .022, .052, .004)); d = X[-1] - X[0]; d = A((-d[1], d[0], 0)); d = d / (np.linalg.norm(d) + 1e-9); return np.concatenate([X - d * w[:, None], X + d * w[:, None]]), A([q for i in range(10) for q in ((i, i + 1, i + 11), (i + 1, i + 12, i + 11))])
    return f
def loose(q, t):
    """the hand lets go: it falls behind his head"""
    b = SP.body('max'); st = (b, *SP.solve(b, q)[1:], q); v, f = tie(1.)(st); return lambda _: (v + A((.05 * t, -4.2 * t * t, 0)), f)
@SP.scene(CA, CC)
def casual(T):
    o = [SP.lamp(MID, r=.045)]; hard = T >= CB
    for i, n in enumerate(ROW):
        q = row(n, T); u = T - tTie + .12; e = seg_(u, -.1, .22) * (1 - seg_(u, 1.10, 1.5)); pr = []
        if n == 'max' and e > .02: g = ease((u - .22) / .32); q = blend(q, but(q, yaw=-12, R=('c', lerp(-.04, -.50, g), lerp(.24, .42, g), .20), eR=(-1, -.4, .1), dR=((-.7, .5, .3), (0, 0, 1)), fR=(.6, .8, .8, .8, .8), L=HIPS['L'], eL=HIPS['eL'], dL=None), e); pr = [tie(cl(u / 1.1))] if u < 1.02 else [loose(q, u - 1.02)]
        if n == 'leo': q = blend(q, but(q, L=HIPS['L'], eL=HIPS['eL'], dL=None, R=('b', -.20, .0, .06), eR=(-.5, -.3, -.8), dR=None), seg_(T, tTie + .3, tTie + .9))
        l = 1. if hard else seg_(T, CB - .55, CB - .05); q = blend(q, but(P(at=q['at'], yaw=q['yaw'], **LOUNGE)), l); o.append(per(n, SP.alive(q, T, i, 1.), props=pr if l < .1 else []))
    return o
# ================================================================ your own shadow falls into the room
tYou = at('you should do') - .55; tIf = at('done acquisitions') - .5; YX, YK = 1160, 1090
PHONE = dict(R=('c', -.05, .0, .32), dR=((.25, .75, .55), (.2, .55, -.75)), fR=(.1, .35, .4, .45, .5), L=('b', .2, -.05, .03))
def you(T, **k):
    """whoever is watching: phone in hand"""
    s = seg_(T, at('no idea') - .15, at('no idea') + .35) * (1 - seg_(T, at('right?') - .1, at('right?') + .35)); q = but(P(at=stand(YX, YK, MID), yaw=52, h=TALL, head=(0, 27, 0), **PHONE), **k); q = blend(q, but(q, L=('h', .10, .12 + .012 * math.sin(T * 16), .02), dL=((-.7, .6, -.2), (-.3, 0, 1)), eL=(1, -.2, .3), head=(-6, 8, 7)), s); q = look(q, -40 * seg_(T, at('right?') - .1, at('right?') + .3), -24 * seg_(T, at('right?') - .1, at('right?') + .3), 0)
    if T > MISS[0][2] - .2:                                                   # he looks at every gap as it opens; after the last one he has no answer left
        a, b, c = (seg_(T, m[2] + .18, m[2] + .62) for m in MISS); q = but(q, yaw=lerp(lerp(q['yaw'], -34, b), 24, c), head=(lerp(lerp(lerp(q['head'][0], 34, a), -34, b), 20, c), lerp(q['head'][1], -8, a), q['head'][2])); d = bump(T, at('how to run') - .1, CD + .9, .4); q = blend(q, but(q, yaw=0, L=('c', .40, -.05, .20), R=('c', -.40, -.05, .20), dL=((.72, .42, .5), (0, 1, -.2)), dR=((-.72, .42, .5), (0, 1, -.2)), eL=(.5, -.8, -.3), eR=(-.5, -.8, -.3), shrug=1.1, head=(0, 6, 13)), d)
    return q
MISS = (('acq', 'leo', at('acquisitions'), 1545, 16, 1060), ('ind', 'ada', at('the industry'), 780, 24, 1080), ('buy', 'max', at('buy the company'), 1950, 0, 1060))
WHO = [(k, n, P(at=stand(x, sc, MID), yaw=y, h=TALL, **(FOLD if n in ('ada', 'leo') else HIPS))) for k, n, _, x, y, sc in MISS]
def gaps(c, t):
    """for every if there is somebody missing"""
    T = c.T
    if T >= CE: return
    D = SP.outlines(WHO, MID, [('you', you(at('right?')))], dash=21., gap=10.5, low=560.)
    for k, n, t0, *_ in MISS: SP.dashes(c, D[k], cl((T - t0 + .1) / .75), 13.)
@SP.scene(CC + 1.2, CD, ink=gaps)
def yours(T): return [SP.lamp(MID, r=.045), per('you', SP.alive(SP.stroll(T, tYou - .5, [(-1.1, .55), spot(YX - 60, -.6), stand(YX, YK, MID)], you(T), v=1.75), T, 9), props=[SP.card('R')])]
@SP.scene(CD, CE, ink=gaps)
def money(T):
    t = at("don't have it", after=56); e = seg_(T, t - .1, t + .4); q = blend(you(T), P(at=stand(YX, YK, MID), yaw=0, h=TALL, L=('b', .36, .0, .06), R=('b', -.36, .0, .06), dL=((.8, -.5, .2), (0, -.3, 1)), dR=((-.8, -.5, .2), (0, -.3, 1)), eL=(.6, -.2, -.6), eR=(-.6, -.2, -.6), head=(0, 14, 0)), e)
    def pocket(st):
        b, Rm, Pm, _ = st; o = []
        for s in 'LR': h = SP.palm(st, s)[0]; w = Pm[b.b['hips']] + Rm[b.b['hips']] @ A(((.15 if s == 'L' else -.15), -.02, .06)); m = (h + w) / 2 + A((0, -.05, 0)); d = A((0, .055, 0)); o.append((np.stack([w + d, w - d, m + d * .9, m - d * 1.3, h + d * .5, h - d * .8]), A([(0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)])))
        return np.concatenate([o[0][0], o[1][0]]), np.concatenate([o[0][1], o[1][1] + 6])
    return [SP.lamp(MID, r=.045), per('you', SP.alive(q, T, 9), props=[SP.card('R')] if e < .3 else [pocket])]
# ================================================================ the answer: they step in behind him
SIDE = {'max': (2380, 1060, -26), 'leo': (1470, 1060, 26), 'fin': (1010, 1060, 34), 'ada': (2810, 1060, -34)}
@SP.scene(CE, END + 1)
def many(T):
    o = [SP.lamp(ARM, r=.016 + .02 * (1 - seg_(T, at('credibility') - .3, at('credibility') + .3)))]; t = (at('credibility'), at('capabilities'), at('expertise'), at('you name it')); sh = seg_(T, at('Use other') - .1, at('Use other') + .22) * (1 - seg_(T, at('Use other') + .22, at('Use other') + .75))
    for i, (n, z) in enumerate(FAN):
        x, zz, y = SIDE[n]; q = SP.alive(P(at=stand(x, zz, ARM), yaw=y, h=TALL, **{'fin': HIPS, 'leo': FOLD, 'max': HIPS, 'ada': FOLD}[n]), T, i); up = cl((T - t[i] + .22) / .66) * (1 - .16 * sh); f = fan(T - END, n, z, up, 0, i, x=him(T)); e = seg_(T, t[i] - .92, t[i] - .16); f['pose'] = blend(q, f['pose'], e); f['only'] = None if e < .97 else 'arms'; o.append(f)
    return o
# ================================================================ camera and captions
tAll = at('have been') - .02; S0 = V.S0; cam(0, 1.20, .475, d=0); cam(C2, S0, .5, d=0); cam(C4, 1.38, .235, d=0); cam(tBd + .1, 1.36, .27, d=1.); cam(tLeo + .1, 1.30, .72, d=1.0); cam(tAll, 1.14, .52, d=1.1); cam(C8, 1.36, .70, d=0); cam(C9, S0, .5, d=0); cam(tFF - .30, 1.28, .5, d=.75); cam(CA, 1.28, .5, d=0); cam(CB, 1.42, .5, d=0); cam(CC, S0, .5, d=0); cam(tYou - .7, 1.34, .70, d=1.0); cam(at('acquisitions') - .75, 1.16, .76, d=1.0); cam(CD, 1.34, .72, d=0); cam(CE, 1.20, .5, d=0)
CAPY += [(0, 99, 2985.)]
