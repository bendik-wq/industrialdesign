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
ROOM = SP.room(vl=(4931, 1207), vr=(67, 1207), corner=(2404, 1828), top=(2388, 37), lens=1.05, ledge=2.47); SP.install()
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
FAN = (('max', 76, -1.38), ('leo', 50, -1.46), ('fin', 25, -1.54), ('ada', -1, -1.62))
def fan(T, name, ang, Z, up=1., sh=0., i=0, lp=MID, x=None):
    """up 0..1: folded away behind his back .. fully out; sh: they shrug with him"""
    q = ease(cl(up * 1.15 - .15)); a0 = ang + 4. * math.sin(T * 1.25 + i * .75); out_ = []
    for s in (1, -1):
        a = lerp(-62 + i * 6, a0 + 2.5 * math.sin(T * 1.7 + i + s), q); a = lerp(a, a * .82 - 4, sh); k = lerp(.22, .965 + .02 * math.sin(T * 1.6 + i * 1.3 + s), q) * lerp(1, .84, sh); c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); r = .58 * k; h = math.radians(a + s * 0 + lerp(0, -38, sh) + 6 * math.sin(T * 1.9 + i * .9 + s * .6)); out_.append((('c', s * (.17 + r * c), .24 + r * d, -.02), ((s * math.cos(h), math.sin(h), 0), (0, 0., 1.))))
    cu = [cl(.05 + .10 * math.sin(T * 2.1 + i * .8 + j * .55) + .5 * (1 - q)) for j in range(5)]; b = SP.body(name); st = SP.pose()['sit']; return per(name, P(at=spot(him(T) if x is None else x, Z, lp), sit=.92 - (b.sho - b.hip[1]) - .10 - .30 * (1 - q), L=out_[0][0], R=out_[1][0], dL=out_[0][1], dR=out_[1][1], eL=(.25, -1, -.2), eR=(-.25, -1, -.2), fL=cu, fR=cu))
GO = (at('doctor') + .12, at('healthcare professional') + .75, at('single dollar') - .05, at('in healthcare', 1) + .25)
@SP.scene(0, C2)
def ten(T):
    sh = seg_(T, at("I'm not a doctor") - .05, at("I'm not a doctor") + .45) * (1 - seg_(T, at("I'm not a doctor") + 1.0, at("I'm not a doctor") + 1.5)); o = [SP.lamp(MID, r=.035)]
    for i, (n, a, z) in enumerate(FAN):
        up = 1 - cl((T - GO[i]) / .62)
        if up > .02: o.append(fan(T, n, a, z, up, sh, i))
    return o
# ================================================================ the empty seat, and the first one who takes it
STOOL0, STOOL1 = (0.985, -3.17), (1.20, -2.86)                               # where the real stool stands, and where it is pulled to (room metres)
tPull = at('creative') - .22; tSit = at('directors') + .22
def roll(T): """0..1: how far the stool has rolled: a tug, a glide, a small settle"""; u = cl((T - tPull - .10) / 1.0); return 1 - (1 - u) ** 2.6
def sink(T): """metres the seat gives under a weight"""; u = T - tSit; return 0. if u <= 0 else .032 * (1 - math.exp(-u * 9) * math.cos(u * 17))
def stool_at(T): r = roll(T); return (lerp(STOOL0[0], STOOL1[0], r), lerp(STOOL0[1], STOOL1[1], r))
WORK = LEFT
def his(a=.75): return dict(him=a, hz=1.02)
def reach(T):
    """his own shadow does what he does not: it takes the empty stool by the seat"""
    p = seg_(T, tPull - .42, tPull) * (1 - seg_(T, tPull + 1.15, tPull + 1.7)); s = stool_at(T + .09); g = A((s[0] - .06, .60, s[1] + .02)); L_ = A(WORK); k = .52; h = L_ + (g - L_) * k        # the point on the way of the light where a hand covers the seat
    return P(at=(.06, -1.02), sit=.45, L=[(p, 'w', tuple(h)), (1 - p, 'b', (.20, .02, .10))], dL=((.75, -.45, -.5), (0, -1, .2)), eL=(.4, -.6, -.4), fL=(.2, .25, .3, .3, .3)), p
def on_stool(T, **k): x, z = stool_at(T); return but(P(at=(x, z), yaw=-52, **{**SIT, 'sit': .555 - sink(T)}, L=('b', .15, .06, .36), R=('b', -.13, .16, .30), dL=((-.2, -.2, 1), (0, -1, 0)), lean=3), **k)
MAXIN = [(1.55, .35), (1.42, -1.4), (1.24, -2.52)]
def max_board(T):
    """walks in from behind the lens, turns and takes the seat"""
    sit = on_stool(T); up = P(at=(sit['at'][0] - .02, sit['at'][1] + .30), yaw=-62, L=('b', .22, .05, .10), R=('b', -.22, .05, .10)); w = SP.stroll(T, C6 - .75, MAXIN, up, v=1.75, stride=.74); e = ease((T - (tSit - .62)) / .72); q = blend(w, sit, e)
    if 0 < e < 1: q = but(q, lean=q['lean'] + 26 * math.sin(pi * e))        # leans forward on the way down, like everybody
    return q
@SP.scene(C4, C6)
def empty(T):
    q, p = reach(T); o = [SP.lamp(WORK, r=.045, **his()), SP.tris(*SP.stool(stool_at(T)))]
    if p > .01: o.append(per('you', q, only='armL'))
    if T > C6 - .8: o.append(per('max', max_board(T)))
    return o
@SP.scene(C6, C7)
def first(T): return [SP.lamp(WORK, r=.045, **his()), SP.tris(*SP.stool(stool_at(T), h=.56 - sink(T))), per('max', max_board(T))]
# ================================================================ the board: one after the other, each on his word
sp_ = lambda x, Z: spot(x, Z, WORK)
S_ADA, S_LEO, S_FIN = sp_(2330, -2.35), sp_(1500, -2.0), sp_(1040, -1.75)
tAda, tLeo, tFin = at('CEOs') - 2.0, at('legal') - 1.15, at('finance') - 1.25
def nod(T, t, n=2, d=.42, a=9.): u = (T - t) / d; return a * math.sin(pi * u) ** 2 if 0 < u < n else 0.
def look(p, *h): return but(p, head=tuple(a + b for a, b in zip(p['head'], h)))
def ada_b(T):
    to = P(at=S_ADA, yaw=-20, head=(-25, 3, 0), **FOLD); p = SP.stroll(T, tAda, [sp_(420, -2.2), sp_(1500, -2.35), S_ADA], to, v=1.45, stride=.62); return p
def leo_b(T):
    to = P(at=S_LEO, yaw=22, head=(12, 3, 0), R=('b', -.23, -.05, .04), L=('b', .16, .02, .13), eL=(1, -.1, -.4)); p = SP.stroll(T, tLeo, [sp_(330, -1.9), S_LEO], to, v=1.5, stride=.74); return p
def fin_b(T):
    tap = [.55 + .45 * max(0, math.sin(T * 17 + j * 2.1)) * (1 if int(T * 1.7) % 3 else 0) for j in range(5)]; to = P(at=S_FIN, yaw=48, lean=7, head=(4, 20, 0), L=('c', .07, -.12, .30), R=('c', -.02, -.02, .33), dL=((-.35, .35, .85), (0, 1, -.35)), dR=((.3, -.35, .8), (0, -1, -.4)), fR=(.3, *tap[1:])); p = SP.stroll(T, tFin, [sp_(330, -1.7), S_FIN], to, v=1.2, stride=.60); return p
def group(T, a=1.):
    """the four of them at work, listening, whispering"""
    m = SP.alive(max_board(T), T, 1, a); o = [per('max', m)]
    if T > tAda: p = ada_b(T); o.append(per('ada', SP.alive(p, T, 2, a)))
    if T > tLeo: o.append(per('leo', SP.alive(leo_b(T), T, 3, a), props=[SP.case('R')]))
    if T > tFin: o.append(per('fin', SP.alive(fin_b(T), T, 4, a), props=[SP.card('L', (.13, .19, .022))]))
    return o
@SP.scene(C7, C9)
def board(T): return [SP.lamp(WORK, r=.045, **his()), SP.tris(*SP.stool(stool_at(T), h=.56 - sink(T)))] + group(T)
# ================================================================ time runs: the sun crosses the room, and they are still there
tFF, tNow = at('fast forward') - .05, at('they are my') - .30
EAR = {'max': (2480, -1.9, -38), 'ada': (2210, -1.75, -30), 'leo': (1590, -1.75, 34), 'fin': (1290, -1.9, 40)}
def advise(n, T, lp):
    """leaning in from behind, a hand at the mouth"""
    x, z, yaw = EAR[n]; s = 1 if yaw < 0 else -1; q = P(at=spot(x, z, lp), yaw=yaw, lean=10, side=s * -4, head=(0, 8, 0), **({k: v for k, v in HIPS.items() if k in ('L', 'eL')} if s < 0 else {k: v for k, v in HIPS.items() if k in ('R', 'eR')})); return q
@SP.scene(C9, CA)
def forward(T):
    p = ease((T - tFF) / (tNow - tFF)); x = lerp(-.9, 2.9, cl(p * 2)); x2 = lerp(-3.2, 0., cl(p * 2 - 1)); lp = (x, 1.0 + .5 * math.sin(pi * cl(p * 2)), 1.6) if p < .5 else (x2, 1.0 + .5 * math.sin(pi * cl(p * 2 - 1)), 1.6); g = {x['name']: x for x in group(T)}; e = ease((T - tFF - .2) / (tNow - tFF)); o = [SP.lamp(lp, r=.045, a=1 - .75 * max(0, 1 - abs(p - .5) / .10), **his(.75 * (1 - e)))]
    for n, x in g.items(): q = SP.alive(advise(n, T, MID), T, 5, 1.); o.append({**x, 'pose': blend(x['pose'], q, e), 'props': x.get('props', []) if e < .5 else []})
    return o
# ================================================================ no longer formal
@SP.scene(CA, CB)
def casual(T): return [SP.lamp(MID, r=.045)] + [per(n, SP.alive(advise(n, T, MID), T, 5, 1.)) for n in EAR]
# ================================================================ they sit back like he does; and then your own shadow falls into the room
ROW = {'fin': (1000, -1.75, 10), 'leo': (1540, -1.9, 4), 'max': (2330, -2.0, -4), 'ada': (2860, -1.75, -10)}
tYou = at('you should do') - .55
PHONE = dict(R=('c', -.07, .0, .30), dR=((.25, .75, .55), (.2, .55, -.75)), fR=(.1, .35, .4, .45, .5), L=('b', .2, -.05, .03))
def you(T, x, z, yaw=35, **k): return but(P(at=spot(x, z, MID), yaw=yaw, head=(0, 26, 0), **PHONE), **k)
@SP.scene(CB, CD)
def lounge(T):
    o = [SP.lamp(MID, r=.045)]
    if T < at('done acquisitions') - .7:
        t_ = seg_(T, tYou + .3, tYou + .9)
        for i, (n, (x, z, y)) in enumerate(ROW.items()): o.append(per(n, SP.alive(look(P(at=spot(x, z), yaw=y, **LOUNGE), 0, 0, 0), T, i, 1.)))
    else:
        IN = (('leo', at('before', after=48) - .1, 1560, -1.9, -30, 300), ('ada', at('before', 1, after=48) - .15, 700, -1.9, 40, 250), ('fin', at('buy the company') + .35, 1290, -2.1, 10, 250), ('max', at('run the company') + .1, 860, -2.1, 20, 250))
        o.append(per('you', SP.alive(you(T, 1100, -1.5), T, 9), props=[SP.card('R')]))
        for n, t0, x, z, y, x0 in IN:
            if T > t0 - 1.2: o.append(per(n, SP.alive(SP.stroll(T, t0 - 1.2, [spot(x0, z), spot(x, z)], P(at=spot(x, z), yaw=y, **HIPS), v=1.6), T, 3)))
    return o
@SP.scene(CD, CE)
def money(T):
    e = seg_(T, at("don't have it", after=56) - .1, at("don't have it", after=56) + .45); q = blend(you(T, 1100, -1.5), P(at=spot(1100, -1.5), yaw=0, L=('b', .34, -.02, .06), R=('b', -.34, -.02, .06), dL=((.8, -.5, .2), (0, -.3, 1)), dR=((-.8, -.5, .2), (0, -.3, 1)), head=(0, 10, 0)), e)
    return [SP.lamp(MID, r=.045), per('you', SP.alive(q, T, 9))]
# ================================================================ the answer: they step in behind him
@SP.scene(CE, END + 1)
def many(T):
    o = [SP.lamp(MID, r=.035)]; t = (at('credibility'), at('capabilities'), at('expertise'), at('you name it'))
    for i, (n, a, z) in enumerate(FAN):
        up = cl((T - t[i] + .1) / .7)
        if up > .02: o.append(fan(T, n, a, z, up, 0, i))
    return o
# ================================================================ camera and captions
cam(0, 1.08, .5, d=0); cam(C2, V.S0, .5, d=0); cam(C4, 1.2, .33, d=0); cam(C7, V.S0, .5, d=0); cam(at('national') - .3, 1.04, .5, d=1.1); cam(C9, 1.08, .5, d=0); cam(CB, 1.02, .5, d=0); cam(CC, V.S0, .5, d=0); cam(tYou - .5, 1.02, .5, d=.9); cam(at('done acquisitions') - .7, 1.15, .70, d=0); cam(CE, 1.08, .5, d=0)
CAPY += [(0, 99, 2985.)]
