"""google_1000: "How I found my first 1,000 clinics for free". Made for the story cut of lab/retention_cuts.md. One green line, never lifted: pin > search bar > route on the map > pin > door > profile > search bar > telephone > street > front desk > row > cable > list > pin."""
import math, os, sys
import cv2, numpy as np
import vert, flow as L
from motion import *
from motion import _c, _r
from vert import at, end, cam
from type_ink import Text, doll
A = np.array; pi = math.pi; HW = 19; L.rig(); I3 = np.eye(3)
NEAR = [1.6]; SOLID = [1.]
def hero(c, P, p=1., p0=0., paper=1., w=HW):
    if paper and p > .5 and p0 < .5: L.paper(c, P, paper)
    L.npath(c, P, GRN, w, p, p0, seed=7, near=NEAR[0])
_t = {}
def txt(s, size): return _t.setdefault((s, size), Text(s, size))
def typed(starts, T, per=.05, d=.12): return lambda l: dict(p=seg(T, starts[l['word']] + per * (l['i'] - first(l)), d))
def first(l): return l.get('_f', l['i'])
def prep(tx):
    for w in tx.words:
        for l in w: l['_f'] = w[0]['i']
    return tx
damp = lambda x, f=2.6, k=6.: math.exp(-k * x) * math.cos(2 * pi * f * x) if x > 0 else 0.
def dot(c, P, w, col=WH): c.path([A(P) - (.01, 0, 0), A(P) + (.01, 0, 0)], col, w)
# ================================================================= 1  the pin, a thousand pins, back to one, which unrolls into the search bar
PH = 4.1; PIN = L.Loop(L.pin(PH)); BAR = L.Loop(L.rect(9.4, 1.4, .7)); TIP = A((0, 0, 1.95)); BARC = A((0, 0, 4.9))
g_ = np.random.default_rng(8); _y, _x = np.meshgrid(np.arange(-24, 250, 6.6), np.arange(-120, 121, 6.4), indexing='ij'); CR = np.c_[(_x + g_.uniform(-3.2, 3.2, (len(_x), 1))).ravel(), _y.ravel()] + g_.uniform(-2.3, 2.3, (_x.size, 2)); _k = np.hypot(CR[:, 0], CR[:, 1]) > 6.; CR = CR[_k & (np.abs(CR[:, 0]) < 34 + .42 * (CR[:, 1] + 60))]; CR = CR[np.argsort(np.hypot(CR[:, 0], CR[:, 1]))][:999]; CRR = np.hypot(CR[:, 0], CR[:, 1]); CROWD = np.c_[CR, np.full(len(CR), TIP[2])]
SMALL = [L.resample(L.pin(1.), 22), L.resample(L.circle(.12, 14) + (0, .69), 10)]
tK = at('thousand clinics'); tC = at('clinic near me'); tG = tC - .38; tM = at('on the go')
TY = prep(Text('CLINIC NEAR ME', .8)); TX0 = -3.15
@shot(-1, tM)
@L.shutter(3)
def first_thousand(c, t):
    T = t - 1; L.still(c)
    if T > tM: return
    go = L.glide(T, (.10, 0.), (tK + .30, 1.)); back_ = ease((T - (tG - .75)) / 1.0); e = go * (1 - back_)
    L.aim(c, TIP, 0, lerp(1.95, 2.35, e), L.zoomto(14, 112, e), .16 * e * math.sin(T * .5), -.50 * e)
    if T > .1:
        x = (T - (.30 + (tK - .15) * (CRR / CRR.max()) ** .62)); g = np.where(x > 0, 1 - np.exp(-7 * np.maximum(x, 0)) * np.cos(10 * np.maximum(x, 0)), 0.); q_, y = c._p(CROWD); al = np.clip(1.2 - y / 420, .42, .95) * np.clip((y - 5) / 16, 0, 1); al = al * (1 - ease((T - tG + .1) / .3)) * np.clip((vert.capy(T) - 120 - q_[:, 1]) / 170, 0, 1)
        L.field(c, SMALL, CROWD, 3.7 * g, WH, 12, al)
    u = seg(T, tG - .12, .72); sw = .07 * math.exp(-2.2 * T) * math.cos(8.2 * T)
    if u <= 0:
        R = rot(roll=sw); P = L.loft(PIN.P, TIP, R); hero(c, P); f = lambda x, z: A((x, -.02, z)) @ R.T + TIP; q = ease((T - .25) / .4)
        if q < 1: txt('FREE', .66).draw(c, f(0, .69 * PH - .33), 1, WH, R=R, p0=q)
        r = ease((T - .38) / .35); r > 0 and c.path(L.loft(L.circle(.5), f(0, .69 * PH), R), GRN, HW * .8, r, seed=8)
    else:
        q = L.become(PIN, BAR, u, mid=11., wave=.30); hero(c, L.loft(q, (TIP + (0, 0, PIN.c[1])) * (1 - ease(u)) + BARC * ease(u)), paper=ease(u * 3 - 2)); r = ease(u * 3); r < 1 and c.path(L.loft(L.circle(.5 * (1 - r) + .02), TIP + (0, 0, .69 * PH)), GRN, HW * .8, seed=8)
        c.cam(); searchbar(c, T, TY, (tC, at('near me'), at('near me') + .5), BARC, tG + .42)
    e_ = ease((T - (tG - .85)) / .8)
    if e_ < 1: c.cam(); txt('1,000 CLINICS', .95).draw(c, (0, 0, 6.5), 1., WH, p0=e_)
def searchbar(c, T, tx, st, C, t_lens, col=WH, x0=TX0, blink=True, o=0.):
    """what stands inside the bar: lens, typed words, caret"""
    p = ease(seg(T, t_lens, .3)) * (1 - o); p > .01 and c.icon('lens', C + (-3.95, -.02, 0), .82, WH, 14, p, paper=False, seed=30)
    tx.draw(c, C + (x0, -.02, -tx.size / 2), 1, col, align='l', f=typed(st, T)); x = x0
    for l in tx.L:
        if T > st[l['word']] + .05 * (l['i'] - first(l)) + .06: x = x0 + l['x'] + l['adv']
    if p > .9 and blink and (T < st[-1] + .3 or int(T * 2.1) % 2 == 0): c.path([C + (x + .14, -.02, .42), C + (x + .14, -.02, -.42)], GRN, 12, seed=31)
# ================================================================= 2  the bar lies down as the route, the letters jump out and land as pins, the route rolls itself up into the one you click
MC = A((0, 2.0, 3.8)); TILT = -1.0; MR = rot(0, TILT); DEST = A((1.9, 0, .9)); mp = lambda x, z, R=MR: A((x, 0, z)) @ R.T + MC
def rnd(P, r=.45, n=7):
    P = [A(p, float) for p in P]; o = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]): u, v = (a - b) / np.linalg.norm(a - b), (d - b) / np.linalg.norm(d - b); o += [bez(b + u * r, b, b + v * r, i / n) for i in range(n + 1)]
    return A(o + [P[-1]])
ROUTE = L.Loop(rnd([(-3.0, -3.7), (-3.0, -1.5), (-.4, -1.5), (-.4, .9), (1.9, .9)])); WALK = A([MC + MR @ A((x, 0, z)) for x, z in ROUTE.P])
STREETS = [[(-4.7, -1.5), (4.7, -1.5)], [(-3.0, -3.8), (-3.0, 3.8)], [(-.4, -3.8), (-.4, 3.8)], [(-4.7, .9), (4.7, .9)], [(2.9, -3.8), (2.9, 3.8)], [(-4.7, 2.7), (4.7, 2.7)], [(-.4, 2.7), (2.9, -1.5)]]
P2 = 2.2; PIN2 = L.pin(P2); DW = MC + MR @ DEST; RG = DW + (0, -.02, .69 * P2); SPOT = [(-3.9, -2.4), (-1.7, -2.6), (1.2, -2.6), (3.8, -2.6), (-3.8, -.3), (-1.7, -.2), (3.8, -.5), (-4.0, 1.8), (-1.9, 1.7), (.9, 1.9), (3.9, 1.8), (1.3, 3.2)]
tCl = at('click'); tS = at('save number'); tNu = at('number'); tW = at('how you find') - .68; CARDC = A((-1.05, .2, 6.72)); RING = L.Loop(L.circle(.27)); CRD = L.Loop(L.rect(6.2, 1.35, .25))
def the_map(c, T):
    ti = ease(seg(T, tM + .02, .75)); R = rot(0, TILT * ti); b = ease(seg(T, tM + .12, .75)); near = lambda P, w, p, sd, col=WH: L.npath(c, P, col, w, p, seed=sd, near=NEAR[0])
    if b > 0:
        near(L.loft(L.rect(9.6, 7.3, .3), MC, R), 13, b, 60)
        for i, s in enumerate(STREETS): near(A([(x, 0, z) for x, z in L.resample(s, 12)]) @ R.T + MC, 8, ease(seg(T, tM + .2 + .06 * i, .5)), 61 + i, mix(CARD, WH, .55))
    things = []
    for i, l in enumerate(TY.L):                                                 # twelve letters, twelve clinics
        u = seg(T, tM + .02 + .034 * i, .62); S = [P for P, _ in l['S']]; m = max(range(len(S)), key=lambda j: len(S[j]) and np.abs(np.diff(S[j], axis=0)).sum()); e = ease(u); a = BARC + (TX0, -.02, -TY.size / 2); mid = A((l['x'] + l['adv'] / 2, 0)); q0 = L.resample(S[m], 42) - mid; q1 = L.resample(L.pin(1.05), 42); Q = q0 * (1 - e) + q1 * e; w0 = a + (mid[0], 0, 0); w1 = MC + MR @ A((SPOT[i][0], 0, SPOT[i][1])); hit = T - (tM + .02 + .034 * i + .62); sq = 1 - .20 * damp(hit, 3.2, 8) if hit > 0 else 1.
        def f(Q=Q * (1 / sq ** .5, sq), w0=w0, w1=w1, u=u, e=e, S=S, m=m, mid=mid, i=i):
            pos = L.toss(w0, w1, lerp(u, e, .5), 1.0); P = L.loft(Q, pos, rot(roll=.5 * bell_(u) * (1 if i % 2 else -1))); e > .7 and L.paper(c, P, ease(e * 4 - 3)); near(P, lerp(17, 12, e), 1, 80 + i)
            for j, s in enumerate(S):
                if j != m and e < .8: near(L.loft((s - mid) * (1 - e * 1.25) + A((0, .7)) * e, pos), 17 * (1 - e), 1, 95 + i * 3 + j)
            e > .85 and near(L.loft(L.circle(.13, 16) + (0, .72), pos), 9, ease(e * 6 - 5), 130 + i)
        things.append((w1, f))
    u2 = seg(T, tM + .02, .66); fl = ease(seg(T, tCl - .66, .68)); hit = T - tCl; sq = 1 - .17 * damp(hit, 2.8, 6.5)
    if u2 < 1: q = L.become(BAR, ROUTE, u2, direct=True, wave=.2); e = ease(u2); pos = BARC * (1 - e) + (MC + R @ A((ROUTE.c[0], 0, ROUTE.c[1]))) * e; hero(c, L.loft(q, pos, R), paper=0)
    elif fl < 1: hero(c, WALK, p0=fl, paper=0)
    def big():
        if fl <= 0: return
        P = L.loft(PIN2 * (1 / sq ** .5, sq), DW); hero(c, P, p=fl, paper=SOLID[0] if fl > .9 else 0.); r = ease(seg(T, tCl - .1, .3)); cu = ease(seg(T, tS - .32, .5)) * (1 - ease(seg(T, tW + .02, .42)))
        r > 0 and near(L.loft(RING.P * (1 / sq ** .5, sq), DW + (0, -.02, .69 * P2 * sq)), HW * .8, r, 8, GRN)
    things.append((DW, big)); c.sort(things)
    cu = seg(T, tS - .34, .52) * (1 - seg(T, tW + .0, .40))                                       # the ring opens into the card that keeps the number
    if cu > 0:
        e = ease(cu); q = L.become(RING, CRD, cu, direct=True, wave=.15); C = (RG + (0, -.1, 0)) * (1 - e) + CARDC * e; P = L.loft(q, C); L.paper(c, P); near(P, 15, 1, 9); k = ease(seg(cu, .72, .28))
        if k > 0:
            c.icon('phone', CARDC + (-2.35, -.05, 0), 1.0 * k, WH, 12, 1, paper=False, seed=40)
            for j in range(7): v = seg(T, tS + .02 + .075 * j, .12) * k; v > 0 and dot(c, CARDC + (-1.45 + .36 * j + (.24 if j > 2 else 0), -.05, 0), 34 * back(v, 2.))
            v = seg(T, tNu, .24); v > 0 and c.icon('tick', CARDC + (2.25, -.06, .02), 1.05 * k, GRN, 19, ease(v), paper=False, seed=41)
bell_ = lambda x: math.sin(pi * cl(x)) ** 2
@shot(tM, at('how you find') - .2)
@L.shutter(3)
def on_the_map(c, t):
    T = t + tM; L.still(c)
    if T > at('how you find') - .2: return
    the_map(c, T); 0 <= T - tCl < 1.4 and c.shock(DW, T - tCl, .5, GRN)
# ================================================================= 3  through the hole of the pin into the clinic, up to its door; the door is a card, the card turns
tQ_ = at('How do you get'); tUse = at('Use AI'); tH = at('how you find') - .2; tCo = at('companies'); tHo = at('how do you find'); tO = at('owners'); tPl = at("That's where"); tLi = at('LinkedIn'); C1a, C1b = tHo - .34, tO + .18; tPd = C1b + .66; C2a, C2b = tQ_ - .38, tQ_ + 1.16; C3a, C3b = tUse - .24, tUse + .74
S3 = 8.; HC = 1.05 * S3; CL_ = A((0, -14, 0)) + (RG - A((0, -14, 0))) * ((RG[1] + 14 + 8) / (RG[1] + 14)); D0 = CL_[1] + 14; SX0, SZ0 = CL_[0] / D0 * 14, CL_[2] / D0 * 14; CLP = A((0, 0, 0)); DOORW, DOORH = 3.3, 5.2; DRC = A((0, 0, 4.95)); dh = .42 * HC; dw = dh * DOORW / DOORH; DRP = CLP + (0, 0, -HC / 2 + dh / 2 + .02); HOUSE = L.house(.86 * HC, HC) - (0, HC / 2)
def someone(c, C, h, p, q, R=None, dz=0.):
    """the owner nobody knows yet: a person with a question mark for a face"""
    R = I3 if R is None else R; k = h / 1.; f = lambda P: A([(x * k, 0, z * k) for x, z in P]) @ R.T + C
    for i, P in enumerate((_c(0, .24, .19), [(-.40, -.50), (-.36, -.16), (-.20, -.01), (.20, -.01), (.36, -.16), (.40, -.50)])): L.npath(c, f(P), WH, 15, cl(p * 1.8 - .7 * i), seed=140 + i)
    q > 0 and txt('?', h * .24).draw(c, f([(0, .24)])[0] + (0, -.03, -h * .12), 1, WH, R=R, f=lambda l: dict(k=min(1.25, L.land(q * .4, .22, .16)), p=ease(q * 2.4)))
@shot(tH, tPd)
@L.shutter(3)
def through_the_pin(c, t):
    T = t + tH; L.still(c)
    if T > tPd: return
    dc = 14 * HC / 5.3; dp_ = 14 * dh / 26.; de = 14 * dh / DOORH; o = seg(T, C1b, .66); d = math.exp(L.glide(T, (tH, math.log(D0 * S3)), (tCo + .06, math.log(dc)), (C1a, math.log(dc) - .07), (C1a + .70, math.log(dp_)))) if o <= 0 else L.zoomto(dp_, de, ease(o)); a = ease((T - (tH + .42)) / .55); e = ease((T - C1a) / .70); sx, sz = lerp(SX0, 0, a), lerp(SZ0, 5.1, a) * (1 - e) - 1.5 * e
    if o > 0: sz = lerp(-1.5, DRC[2], ease(o))
    if d / S3 > CL_[1] - 5.0:
        keep = c.im.copy(); L.aim(c, CL_, sx, sz, d / S3); NEAR[0], SOLID[0] = .32, cl((d / S3 - 8 - 3.5) / 5); the_map(c, T); NEAR[0], SOLID[0] = 1.6, 1.                    # the camera of the map and the camera of the clinic are the same camera at two scales
        T > tH + .2 and L.clear_band(c, keep, T)
    L.aim(c, CLP * (1 - e) + DRP * e, sx, sz, d); p = ease((T - tH) / .5); cz = HC * .19; dr = L.loft(L.rect(dw, dh), DRP)
    if o <= 0:                                                                   # the way in: the door grows round him and passes the lens, and there he is
        P = L.loft(HOUSE, CLP); L.paper(c, P, 1 - ease(e * 1.6)); L.npath(c, P, WH, 13, p, seed=150); [L.npath(c, A(q) * HC + CLP, WH, 13, p, seed=152 + i) for i, q in enumerate(([(-.085, 0, .19), (.085, 0, .19)], [(0, 0, .275), (0, 0, .105)]))]
    else: L.paper(c, dr, ease(o * 2.2 - 1)); someone(c, DRP + (0, .25, -.14 * dh), dh * .72, ease(o * 1.8 - .7), cl((T - C1b - .50) / .36))                            # the way out: the door comes back from him with a question in it
    L.npath(c, dr, GRN, HW, p, seed=7)
PROF = [_c(-.0, .60, .52), [(-.95, -.62), (-.90, -.20), (-.55, .02), (.55, .02), (.90, -.20), (.95, -.62)]]
def profile(c, C, R, T, t0, badge=True, k=1., col=WH, tick=0., face=True):
    """the back of the card: a face with a name"""
    f = lambda P: A([(x * k, -.02, z * k) for x, z in P]) @ R.T + C
    for i, q in enumerate(PROF):
        if face or i: L.npath(c, f(A(q) + (0, .75)), col, 15 * k ** .5, ease(seg(T, t0 + .10 * i, .35)), seed=160 + i)
    q = ease(seg(T, t0 + .3, .2)); [L.npath(c, f([(x, 1.42 + .09 * q), (x, 1.42 - .09 * q)]), col, 17 * k ** .5 * q, seed=170 + i) for i, x in enumerate((-.19, .19))]
    for i, (z, w) in enumerate(((-.55, 1.05), (-1.12, 1.05), (-1.69, .55))): L.npath(c, f([(-1.05, z), (-1.05 + 2 * w, z)]), col, 13, ease(seg(T, t0 + .25 + .1 * i, .3)), seed=165 + i)
@shot(tPd, at('just Google', 1) - .06)
@L.shutter(3)
def the_card_turns(c, t):
    T = t + tPd; L.still(c)
    if T > at('just Google', 1) - .06: return
    ang = pi * L.land(T - (tLi - .72), .72, .045); y = A((0, .9 * math.sin(min(pi, max(0, ang))), 0)); C = DRC + y
    def front(R): P = L.loft(L.rect(DOORW, DOORH), C, R); hero(c, P); someone(c, C + R @ A((0, .25 if ang < .01 else -.02, -.14 * DOORH)), DOORH * .72, 1, max(cl((T - C1b - .50) / .36), ease((T - tPd - .3) / .1)), R)
    def back_(R):
        P = L.loft(L.rect(DOORW, DOORH), C, R); hero(c, P); profile(c, C, R, T, tLi - .42); v = seg(T, tLi - .1, .3); v > 0 and txt('IN', .62).draw(c, C + R @ A((-1.02, -.03, 1.72)), ease(v), GRN, R=R)
    L.revolve(c, C, ang, front, back_)
# ================================================================= 4  the card folds back into the search bar: company + director, owner, founder
tJ = at('just Google', 1) - .06; tEx = at('Josh Li Clinic'); tDi, tOw, tFo = at('director'), at('owner'), at('founder'); tLo = at('And lo'); CARD_ = L.Loop(L.rect(DOORW, DOORH)); B2 = A((0, 0, 5.7)); TJ = prep(Text('JOSH LI CLINIC', .84)); ROLE = [Text(w, 1.12) for w in ('DIRECTOR', 'OWNER', 'FOUNDER')]
FS = 1.75; AP = FS * .2887; RR_ = FS / math.sqrt(3); RC = A((0, .2, 3.45)); PW = 7.0
def role_prism(c, ang, C, wob=0., ink=1.):
    """three words on the three sides of a beam: it rolls to the next one"""
    a = [ang + pi / 6 + pi + i * 2 * pi / 3 for i in range(3)]; V = A([(x, RR_ * math.cos(b), RR_ * math.sin(b)) for x in (-PW / 2, PW / 2) for b in a]) @ rot(yaw=wob).T + C; F_ = [(i, 3 + i, 3 + (i + 1) % 3, (i + 1) % 3) for i in range(3)] + [(0, 1, 2), (3, 5, 4)]; vis = c.solid(V, F_, WH, 13, seed=180)
    for i in range(3):
        n = A((0, math.cos(ang + pi / 6 + pi + pi / 3 + i * 2 * pi / 3), math.sin(ang + pi / 6 + pi + pi / 3 + i * 2 * pi / 3))); m = C + n * (AP + .02)
        v = m - c.cp
        f = ease((-(n @ v) / np.linalg.norm(v) - .30) / .55)
        if f > .02: pit = math.atan2(-n[2], -n[1]); R = rot(yaw=wob) @ rot(0, pit); ROLE[(i + 1) % 3].draw(c, m + R @ A((0, 0, -.56)), 1, mix(CARD, WH, f * ink), R=R)
@shot(tJ, tLo + .3)
@L.shutter(3)
def the_search_for_him(c, t):
    T = t + tJ; L.still(c)
    if T > tLo + .3: return
    u = seg(T, tJ - .02, .68); e = ease(u); C = DRC * (1 - e) + B2 * e
    r = L.glide(T, (tDi - .52, 0.), (tDi + .02, 1.), (tOw - .34, 1.), (tOw + .04, 2.), (tFo - .34, 2.), (tFo + .04, 3.)); s = L.land(T - (tDi - .80), .78, .03) if T > tDi - .80 else 0.; o = ease((T - (tLo - .20)) / .50); dip = .10 * sum(damp(T - q, 2.4, 7) for q in (tDi + .02, tOw + .04, tFo + .04))
    if s > 0 and o < 1: role_prism(c, -(r - 1) * 2 * pi / 3 - .9 * o, RC + (0, 0, -9.5 * (1 - s) - 9.5 * o ** 1.3 + dip * .5), 0., (1 - ease(o * 5)) * ease(s * 3 - 1.6))
    if u < 1:
        hero(c, L.loft(L.rect(lerp(DOORW, 9.4, e), lerp(DOORH, 1.4, e), .7 * e + 1e-3), C)); f = 1 - ease(u * 2.2); q = C + A((lerp(0, -4.032, e), -.03, lerp(1.35, .082, e))); L.npath(c, L.loft(L.circle(lerp(.52, .262, e), 40), q), WH, 14, 1, seed=30); h = ease(u * 3 - 2); h > 0 and L.npath(c, C + A([(-3.95 + .107, -.03, -.107), (-3.95 + .369, -.03, -.369)]), WH, 11, h, seed=31); e > .55 and c.path([C + (-3.06, -.03, .42 * ease(u * 3 - 1.7)), C + (-3.06, -.03, -.42 * ease(u * 3 - 1.7))], GRN, 12, seed=31); f > .02 and (profile(c, C, I3, T, -9, k=f, face=False), txt('IN', .62).draw(c, C + A((-1.02 * f, -.03, 1.72 * f)), 1, GRN, f=lambda l: dict(k=f)))
    else: hero(c, L.loft(BAR.P, B2)); searchbar(c, T, TJ, (tEx, at('Li', 0), at('Clinic', 0, tEx)), B2, tJ - 1., x0=-3.2)
# ================================================================= 5  a result comes up out of the bar like toast; with AI, ten; the one that is left has a question on it; the bar becomes the telephone
tUp = at('come up'); tWi = at('with AI'); tTen = at('10 times faster'); tQ = at('How do you get'); tDe = at('contact details'); tCa = at('Call the company'); tSp = at('speak to the owner'); tOwn = at('owner.', 0, tSp); tY = at("Yes, it's a grind")
B3 = A((0, 0, 2.95)); HS = L.Loop(L.HANDSET * 1.0); HSC = A((-2.55, -.2, 6.1)); CK = .80; OWC = A((2.35, .1, 4.65)); CUP = 5.5
def result(c, C, k, T, z0, col=WH, R=None, tick=0., ask=0., lines=1.):
    """a card with a face that comes up out of the slot at z0; ask = the question mark that takes the place of the details"""
    R = I3 if R is None else R; w, h = DOORW * k, DOORH * k; f = lambda P: A([(x * k, -.02, z * k) for x, z in P]) @ R.T + C; P = L.loft(L.rect(w, h), C, R); q = P.copy(); q[:, 2] = np.maximum(q[:, 2], z0); L.paper(c, q); D_ = [(P, col, HW * .85 if col is GRN else 14, 7)]
    D_ += [(f(A(q) + (0, .75)), WH, 13, 160 + i) for i, q in enumerate(PROF)]; D_ += [(f([(-1.05, z), (-1.05 + 2 * w_ * lines, z)]), WH, 12, 165 + i) for i, (z, w_) in enumerate(((-.55, 1.05), (-1.12, 1.05), (-1.69, .55))) if lines > .03]; D_ += [(f([(x, 1.51), (x, 1.33)]), WH, 14, 170 + i) for i, x in enumerate((-.19, .19))]
    for P_, cl_, w_, sd in D_:
        for j, q in enumerate(L.above(P_, z0)): L.npath(c, q, cl_, w_, seed=sd + 40 * j)
    if tick > 0: c.icon('tick', C + R @ A((1.12 * k, -.06, 1.95 * k)), 1.15 * k, GRN, 19, tick, R, paper=False, seed=175)
    if ask > 0: txt('?', 1.35).draw(c, C + R @ A((0, -.05, -2.05 * k)), ask, GRN, R=R)
def the_bar_up(c, T):
    """where the bar is and how it dips when something leaves it"""
    e = ease((T - (tLo + .3)) / .62); dip = -.22 * bell_((T - (tUp - .30)) / .34) + .06 * damp(T - tUp - .06, 2.6, 6) - .16 * bell_((T - tTen + .32) / .4) + .05 * damp(T - tTen - .1, 2.6, 6); return B2 * (1 - e) + B3 * e + (0, 0, dip)
AI1 = Text('AI', .98)
@shot(tLo + .3, tCa - .02)
@L.shutter(3)
def one_then_ten(c, t):
    T = t + tLo + .3; L.still(c); L.with_him(c, T)
    if T > tCa - .02: return
    C = the_bar_up(c, T); z0 = C[2] + .5; u = L.land(T - (tUp - .16), .46, .06); sp = L.land(T - (tTen - .34), .62, .05) * (1 - ease((T - tQ - .42) / .4)) if T > tTen - .34 else 0.; q = ease((T - tQ - .84) / .2)
    PV = A((0, .1, z0 - 1.6)); r_ = CUP - PV[2]                                 # ten cards that sat behind each other open like a hand of cards
    if sp > .004:
        for i in sorted(range(10), key=lambda i: -abs(i - 4.5)):
            a = (i - 4.5) * .178 * sp; k = CK * lerp(1, .74, min(1, sp)); rr = lerp(r_, r_ - .1, min(1, sp)); result(c, PV + (rr * math.sin(a), .3 - .02 * (5 - abs(i - 4.5)), rr * math.cos(a)), k, T, z0, R=rot(roll=a))
    if u > 0 and sp <= .004: result(c, A((0, .1, lerp(z0 - DOORH * CK / 2 - .1, CUP, u))), CK, T, z0, tick=ease((T - tUp - .28) / .3) * (1 - q), ask=ease((T - tQ - .95) / .2), lines=1 - q)
    hero(c, L.loft(BAR.P, C)); fade = 1 - ease((T - (tUp - .75)) / .55); fade > 0 and TJ.draw(c, C + (-3.2, -.02, -.42), fade, WH, align='l'); lens_ = 1 - ease((T - (tUp - .6)) / .4); lens_ > .05 and c.icon('lens', C + (-3.95, -.02, 0), .82 * lens_, WH, 14, 1, paper=False, seed=30)
    w = ease((T - tWi - .10) / .4); o = ease((T - tQ + .05) / .4); w > 0 and o < 1 and AI1.draw(c, C + (0, -.02, -.49), w, WH, p0=o)
@shot(tCa - .02, tY - .05)
@L.shutter(3)
def ask_for_the_owner(c, t):
    T = t + tCa - .02; L.still(c); L.ride(c, T, tY - .2); T < tCa + 1. and L.with_him(c, T)
    if T > tY + .35: return
    u = seg(T, tCa - .02, .72); e = ease(u); z0 = B3[2] + .5; mv = ease((T - tCa - .15) / .75)
    g = ease((T - tOwn) / .25); C = A((0, .1, CUP)) * (1 - mv) + OWC * mv; result(c, C + (0, 0, .30 * bell_((T - tOwn + .05) / .3)), CK, T, lerp(z0, -9, mv), col=mix(WH, GRN, g), tick=ease((T - tOwn - .12) / .25), ask=1 - ease((T - tOwn + .15) / .2), lines=0.)
    f = lambda s: BARC * 0 + (B3 * (1 - ease(seg(s, tCa - .02, .8))) + HSC * ease(seg(s, tCa - .02, .8))); P0 = f(T); lag = L.follow(lambda s: f(s)[0], T, .10, .4) - P0[0]; roll = lerp(0, -.62, e) + .22 * lag
    q = L.become(BAR, HS, u, direct=True, wave=.2) if u < 1 else HS.P - (HS.P[1:] + HS.P[:-1]).mean(0) / 2; R = rot(roll=-roll); hero(c, L.loft(q, P0, R))
    p = ease((T - (tCa + .55)) / (tOwn - tCa - .5)); a = P0 + R @ A((2.0, .02, -.5)); b = C + A((-DOORW * CK / 2 - .02, 0, -.5))
    if p > 0: X = L.coil(a, b, .15, 11, 1.25, 1.); L.npath(c, X, GRN, 13, p, seed=9)
# ================================================================= 6  "Yes, it's a grind": nothing but him
# ================================================================= 7  the same line runs down a street and rings at every door, until it reaches the head office
tL = at('Literally called'); tHu = at('hundreds of'); tHd = at('head office'); tLd = at('landline'); tHi = at('Hi, this')
g2 = np.random.default_rng(5); SK = [(-14., 0.)]; x_ = -10.; BLD = []
while x_ < 31:
    w = g2.uniform(1.7, 2.7); h = g2.uniform(1.1, 2.1); k_ = g2.integers(0, 3); SK += [(x_, 0), (x_, h)] + ([(x_ + w / 2, h + .75), (x_ + w, h)] if k_ == 0 else [(x_ + w, h)] if k_ == 1 else [(x_ + w * .35, h), (x_ + w * .35, h + .6), (x_ + w * .75, h + .6), (x_ + w * .75, h), (x_ + w, h)]) + [(x_ + w, 0)]; BLD.append((x_, w, h)); x_ += w + g2.uniform(.55, 1.3)
HQX = 36.; TW, TH = 3.6, 5.0; SK += [(HQX - TW / 2, 0)]; SK = L.resample(A(SK), 3000); SKX = np.maximum.accumulate(SK[:, 0]); GZ = 2.05
BACK = np.array([(x + g2.uniform(-.5, .5), y, GZ) for y, st in ((9., 3.6), (17., 4.0), (27., 4.4), (39., 5.), (54., 6.0)) for x in np.arange(-20 - y, 56 + y * 1.2, st)]); HOUSE1 = [L.resample(L.house(1., 1.), 14), A([(-.13, .34), (.13, .34)]), A([(0, .47), (0, .21)])]; BHS = g2.uniform(1.7, 2.6, len(BACK)); TWR = L.Loop(L.rect(TW, TH)); WALLW, WALLH = 9.5, 5.35; WALL = L.Loop(L.rect(WALLW, WALLH)); WC = A((0, 0, 4.95))
PTC = -.40; camx = lambda T: L.glide(T, (tL - .3, -4.), (tHu + 1.3, 15.), (tHd + .10, HQX + .2, 0), (tHd + .40, HQX))
def opening(c, T, P):
    """the front desk seen through a wall that is still opening: the set is squeezed into the frame and unfolds with it"""
    lo, hi = P.min(0), P.max(0); k_ = c.cp; c.cp = c.cp - ((lo + hi) / 2 - WC) * (1, 0, 1)
    with L.turned(c, WC, np.diag([(hi[0] - lo[0]) / WALLW, 1, (hi[2] - lo[2]) / WALLH])): sally(c, T)
    c.cp = k_
@shot(tL - .28, tLd + .05)
@L.shutter(3)
def hundreds_of_doors(c, t):
    T = t + tL - .28; L.still(c)
    if T > tLd + .05: return
    X = camx(T); v = (camx(T + .02) - camx(T - .02)) / .04; hx = X + 2.6 + .05 * min(v, 40) - (2.6 + TW / 2) * ease((T - tHd + .5) / .6); u = seg(T, tLd - .58, .62); L.aim(c, (X, 0, GZ), 0, GZ, 14, 0, PTC)
    k = 1 - ease(u * 2.2); y = BACK[:, 1]; near = (np.abs(BACK[:, 0] - X) < 6 * (14 + y) / 14 + 4)
    if k > 0: called = np.clip((X + (hx - X) * (14 + y) / 14 - BACK[:, 0]) / 1.2, 0, 1)[:, None]; hop = .35 * np.exp(-3.0 * np.maximum(0, called[:, 0] * 1. * (X + (hx - X) * (14 + y) / 14 - BACK[:, 0]))) * (called[:, 0] > 0); a = np.clip(.55 - y / 150, .14, 1) * k; L.field(c, HOUSE1, BACK[near], (BHS * (1 + hop))[near], (A(WH) * (1 - called) + A(GRN) * called)[near], 9, a[near])
    i0, i1 = np.searchsorted(SKX, X - 9), np.searchsorted(SKX, min(hx, HQX - TW / 2 + .001)); 
    if i1 - i0 > 3 and k > 0: P = L.loft(SK[i0:i1], (0, 0, GZ)); L.npath(c, P, GRN, HW * k, seed=7)
    pt = seg(T, tHd - .30, .55); q = A([(HQX - TW / 2, 0), (HQX - TW / 2, TH), (HQX + TW / 2, TH), (HQX + TW / 2, 0)]); 
    if pt > 0 and u <= 0: P = L.loft(q, (0, 0, GZ)); pt > .9 and L.paper(c, P); L.npath(c, np.r_[P, P[:1]], GRN, HW, ease(pt), seed=7)
    if u > 0: e = ease(u); sc = c.px(L.loft(L.rect(TW, TH), (HQX, 0, GZ + TH / 2))); cp_ = c.cp, c.cr, c.cf; c.cam(); a0 = np.c_[(sc[:, 0] - W / 2) / Z, 0 * sc[:, 0], (H / 2 - sc[:, 1]) / Z]; hero(c, a0 * (1 - e) + L.loft(L.rect(WALLW, WALLH), WC) * e); opening(c, T, a0 * (1 - e) + L.loft(L.rect(WALLW, WALLH), WC) * e); c.cp, c.cr, c.cf = cp_
    w_ = ease(seg(T, tHd + .02, .36)); o_ = ease((T - (tLd - .66)) / .26)
    if w_ > 0 and o_ < 1:
        for i in range(9): x, z = HQX + (i % 3 - 1) * .95, GZ + 1.75 + (i // 3) * 1.05; c.path(L.loft(L.rect(.5, .6), (x, -.02, z)), WH, 10, cl(w_ * 2 - .1 * i), p0=o_, seed=200 + i)
        c.path(L.loft(L.rect(.8, 1.1), (HQX, -.02, GZ + .56)), WH, 11, w_, p0=o_, seed=211)
# ================================================================= 8  the tower opens up into the front desk; the wall behind it turns: the boss
tHo2 = at('how can I'); tOr = at('or this is'); tJi = at('Jill'); tBo = at('And boom'); tLe = at('Let me speak'); tBs = at('boss'); tAll = at('All you need')
def deskphone(c, P, k=1., col=WH, up=0.):
    f = lambda q: A([(x * k, -.05, z * k) for x, z in q]) + P; b = f([(-.55, 0), (-.40, .42), (.40, .42), (.55, 0), (-.55, 0)]); c.fill(c.px(b)); c.path(b, col, 12, seed=300); c.path(f(L.circle(.12, 14) + (0, .2)), col, 10, seed=301)
def ear(c, H, k=.30, roll=1.45, col=GRN): c.icon([list(map(tuple, L.HANDSET))], H, k, col, 17, 1, rot(roll=roll), seed=305)
def bubble(c, C, w, h, p, col=WH, tail=(-1., -.55)):
    P = L.rect(w * p, h * p, .35 * p); k = [(-w * .30 * p, -h / 2 * p), (-(w / 2 + .35) * p, (-h / 2 + tail[1]) * p), (-w * .16 * p, -h / 2 * p)]; q = P[1:-1][P[1:-1][:, 1] > -h / 2 * p - 1]; X = L.loft(np.r_[[k[1]], [k[2]], q[::-1], [k[0]], [k[1]]], C); c.fill(c.px(X)); c.path(X, col, 13, seed=310)
FL = WC[2] - WALLH / 2; BHD = A((0, .3, FL - 1.0 + (1.02 + 1.0 + .46) * 1.62))
def sally(c, T):
    j = T > tOr + .34; up = (L.land(T - (tHi - .36), .46, .07) if T > tHi - .36 else 0.) * (1 - ease((T - tOr) / .32)) if not j else L.land(T - (tJi - .46), .46, .07) if T > tJi - .46 else 0.; talk = .5 + .5 * math.sin(T * 15) if tHi < T < tOr - .1 or tJi - .1 < T < tBo - .35 else 0.; no = ease((T - tBo - .05) / .3); lk = ease((T - tLe) / .5)
    X = -1.9; pe = ease((T - (tLd - .42)) / .3) * (T < tHi - .3); Z = FL - .62 - lerp(3.9, 2.62 + .10 * math.sin(T * 9) * ease((T - tLd) / .2), pe) * (1 - up); H0 = A((X + 2.75, -.33, FL + 2.18)); pick = ease((T - tHi + .30) / .42) * (1 - ease((T - tOr + .06) / .34)) + ease((T - tJi + .36) / .42); dp = ease(seg(T, tLd - .56, .34)); hd = None
    if up > 0 or pe > .02:
      with L.only_above(c, FL + .05):
        d = doll(c, (X, .35, Z), 1.62, 1, tilt=.07 * math.sin(T * 1.7) + .12 * no, hands=((-.55, 1.35), (.66, 2.24)), look=(.5 * lk, .2 * no), brow=.35 * no, mouth=.55 - .4 * no + .25 * talk, hair=0, sit=True); hd = d['head']; c.path(L.loft(L.circle(.33, 20), hd + (-.30, .02, .95)), WH, 13, seed=320) if not j else [c.path(hd + A(q), WH, 13, seed=318 + i) for i, q in enumerate(([(-.62, .02, .34), (-1.02, .02, .10), (-1.12, .02, -.40), (-.98, .02, -.86)], [(-.52, .02, .46), (-1.28, .02, .20), (-1.38, .02, -.45), (-.98, .02, -.86)]))]; c.path([hd + (-.60, 0, .30), hd + (-.2, 0, .56), hd + (.34, 0, .48), hd + (.64, 0, .16)], WH, 12, seed=321)
    q = L.loft(L.rect(6.4, 1.62), (X + .75, -.25, FL + .81)); dp > .5 and c.fill(c.px(q)); c.path(q, WH, 14, dp, seed=322); L.npath(c, [(X - 2.2, -.27, FL + 1.22), (X + 3.7, -.27, FL + 1.22)], WH, 11, dp, seed=323)
    if dp > .3: k = ease(seg(T, tLd - .38, .3)); k > 0 and deskphone(c, A((X + 2.75, -.3, FL + 1.62)), 1.05 * k)
    H1 = (hd if hd is not None else A((X, 0, FL))) + (.98, -.10, -.05); H = H0 * (1 - pick) + H1 * pick + (0, 0, .5 * bell_(pick)); k = ease(seg(T, tLd - .34, .3)); ring = .06 * math.sin(T * 46) * (ease((T - tLd) / .1) * (1 - ease((T - tHi + .34) / .06)) + ease((T - tOr - .26) / .06) * (1 - ease((T - tJi + .38) / .06)))
    if k > 0: ear(c, H, .34 * k, 1.42 * pick + ring); L.npath(c, L.coil(H + (A((.24, 0, -.62)) * pick + A((.72, 0, 0)) * (1 - pick)), A((X + 3.32, -.3, FL + 1.75)), .10, 6, .22), GRN, 11, k, seed=324)
    s = T - tHo2 + .12; k = min(1.08, L.land(s, .38, .07)) * (1 - ease((T - tBo + .02) / .22))
    if s > 0 and k > .03:
        C = A((2.35, -.1, FL + 4.15)); m0 = c.oR, c.oP; D_ = C + (-1.9, 0, -1.4)                                          # the whole bubble grows out of her mouth and goes back into it
        c.oP = D_; c.oR = m0[0] * k; bubble(c, C, 4.3, 1.9, 1.)
        for i, w in enumerate(('HOW CAN', 'I HELP?')): txt(w, .62).draw(c, C + (0, -.05, .10 if i == 0 else -.72), 1, WH, f=lambda l, i=i: dict(p=seg(T, tHo2 + .30 * i + .045 * l['i'], .1)))
        c.oR, c.oP = m0
def boss(c, T, body=True):
    pk = ease((T - tBs - .10) / .34) * (1 - ease((T - (tAll + .34)) / .3)); X = 0.; Z = FL - 1.0; nod = .10 * damp(T - tBs - .44, 2, 5) if T > tBs + .44 else 0.; hx = lambda a, b: tuple(A(a) * (1 - pk) + A(b) * pk)
    if not body: hd = BHD
    else: d = doll(c, (X, .3, Z), 1.62, 1, tilt=nod, hands=((-.95, 1.62), hx((.95, 1.62), (.66, 2.30))), look=(0, .1), brow=-.55, mouth=.15 + .5 * pk, hair=1, tie=True, sit=True); hd = d['head']
    H0, H1 = A((2.05, -.35, FL + 2.28)), hd + (.86, -.10, -.08); H = H0 * (1 - pk) + H1 * pk + (0, 0, .5 * bell_(pk)); ear(c, H, .34, 1.45 * pk)
    q = L.loft(L.rect(7.6, 1.78), (0, -.25, FL + .89)); c.fill(c.px(q)); c.path(q, WH, 14, seed=332); n = L.loft(L.rect(3.0, .98), (0, -.32, FL + .9)); c.path(n, WH, 12, seed=333); txt('BOSS', .66).draw(c, (0, -.36, FL + .57), 1, GRN)
    L.npath(c, L.coil(H + A((0, 0, -.3)) if pk > .5 else H + A((.7, 0, 0)), (3.3, -.35, FL + 1.82), .11, 7, .2), GRN, 11, 1, seed=324)
@shot(tLd + .05, tAll + .34)
@L.shutter(3)
def let_me_speak_to_the_boss(c, t):
    T = t + tLd + .05; L.still(c)
    if T > tAll + .34: return
    ang = pi * L.antic((T - (tBs - 1.1)) / 1.1, .035, .26) if T < tBs else pi; ang += -.10 * (damp(T - tBs, 1.6, 5) - math.exp(-5 * (T - tBs))) if T > tBs else 0.; s = math.sin(max(0, min(pi, ang))); C = WC + (0, 2.2 * s, 0)
    def side(f):
        def g(): hero(c, L.loft(L.rect(WALLW, WALLH), C)); f(c, T)
        return g
    c.oy = .25 * math.sin(2 * ang) * (tBs - 1 < T < tBs + .3); L.set_turn(c, C, ang, side(sally), side(boss))
# ================================================================= 9  a wall becomes a row; what is needed drops into it; the row becomes a sheet to the horizon
ROWW, ROWH = 9.7, 1.75; ROWC = A((0, 0, 5.45)); tN = at('their name'); tNb = at('number', 1); tEm = at('email'); tCm = at('company name'); tLg = at('log this'); tSh = at('sheet'); tAI = tUse + .40
CELL = [-3.64, -1.21, 1.21, 3.64]; WHAT = [('person', tN + .06, 1.25), ('phone', tNb + .06, 1.30), ('envelope', tEm + .06, 1.25), ('clinic', tCm + .10, 1.22)]; LAYA = lambda T: lerp(-.74, -.98, ease((T - tSh + .46) / .44))
def the_cells(c, T, C, R, k=1., out=0.):
    for i, x in enumerate((-2.42, 0, 2.42)): p = ease(seg(T, tAll + .42 + .07 * i, .3)) * (1 - out); p > 0 and L.npath(c, A([(x, -.01, ROWH / 2), (x, -.01, -ROWH / 2)]) @ R.T + C, WH, 12, p, seed=340 + i)
    for i, (n, ti, sz) in enumerate(WHAT):
        if i == 0 and T < ti: continue
        u = (T - ti + .42) / .42
        if u <= 0: continue
        h = T - ti; q = 1 - .22 * damp(h, 3.0, 8) if h > 0 else 1.05; z = 6.2 * (1 - min(1, u) ** 2); P = C + R @ A((CELL[i], -.05, z - .5 * sz * (1 - q))); st = [[(a / q ** .5, b * q) for a, b in s_] for s_ in ICON[n]]; c.icon(st, P, sz * k * (1 - out) + .001, WH, 14, 1 if out < .95 else 0, R @ rot(roll=.5 * (1 - min(1, u)) * (1 if i % 2 else -1)), paper=u < 1, seed=345 + 5 * i)
def first_name(c, T, C):
    """the boss's own head flies off as the first thing on the list"""
    t0, t1 = tAll + .34, WHAT[0][1]; u = seg(T, t0, t1 - t0); e = ease(u)
    if u >= 1: return
    sz = lerp(4.0, WHAT[0][2], e); P = L.toss(BHD - (0, 0, 1.2), C + A((CELL[0], -.05, 0)), e, .55); c.icon(ICON['person'], P, sz, WH, 14, 1, paper=u > .5, seed=345); f = 1 - ease(u * 3); f > .05 and [c.path([P + A((x, -.03, .3 * sz + .07 * f)), P + A((x, -.03, .3 * sz - .07 * f))], WH, 18 * f, seed=356 + i) for i, x in enumerate((-.17, .33))]
@shot(tAll + .34, tAI - .02)
@L.shutter(3)
def the_row_and_the_sheet(c, t):
    T = t + tAll + .34; L.still(c); L.with_him(c, T)
    if T > tAI - .02: return
    e = ease((T - (tAll + .34)) / .7); lay = ease((T - (tLg - .22)) / .7); dip = sum(-.16 * damp2(T - ti) for _, ti, _ in WHAT); C = (WC * (1 - e) + ROWC * e + (0, 0, dip)) * (1 - lay) + A((0, 0, 2.55)) * lay; R = rot(0, LAYA(T) * lay)
    n = 1000 * L.glide(T, (tLg + .02, 0.), (tSh - .42, .009), (tSh - .02, 1.)) * (1 - ease((T - (tAI - .12)) / .1)); 
    if n > .05: the_rows(c, C, R, n)
    P = A([(x, 0, z) for x, z in L.rect(lerp(WALLW, ROWW, e), lerp(WALLH, ROWH, e))]) @ R.T + C; hero(c, P)
    first_name(c, T, C); fold = ease((T - (tAll + .34)) / .5)
    if fold < .995:                                                             # the boss and his desk fold flat onto the bottom line
        k_ = c.cp; c.cp = c.cp - (C - (0, 0, lerp(WALLH, ROWH, e) / 2) - (0, 0, FL)) * (0, 0, 1)
        with L.turned(c, (0, 0, FL), L.flat(1 - fold)): boss(c, T, False)
        c.cp = k_
    the_cells(c, T, C, R)
damp2 = lambda x: math.exp(-6 * x) * math.sin(2 * pi * 2.3 * x) if x > 0 else 0.
_rs = np.random.default_rng(3).uniform(.35, .8, (1000, 4))
def the_rows(c, C, R, n):
    m = int(min(1000, math.ceil(n))); i = np.arange(1, m + 1); base = C + R @ A((0, 0, ROWH / 2)); up = R @ A((0, 0, ROWH)); a = np.clip(n - i + 1, 0, 1)
    g = lambda x, z: base + np.outer(i - 1 + z, up) + A((1., 0, 0)) * np.broadcast_to(x, m)[:, None] if np.ndim(z) == 0 else None
    y = c._p(base + np.outer(i, up))[1]; px = np.r_[99, -np.diff(c.px(base + np.outer(i, up))[:, 1])]; k = (px * 1. > 5.0) | (i % 6 == 0) & (px > 1.2); al = np.clip(1.05 - y / 90, .0, .85)
    L1, L2 = c.px(base + np.outer(i - 1 + a, up) - (ROWW / 2, 0, 0)), c.px(base + np.outer(i - 1 + a, up) + (ROWW / 2, 0, 0)); seg_ = [(c.px(base + np.outer(i - .5, up) + A((CELL[j] - .75, 0, 0))), c.px(base + np.outer(i - .5, up) + np.c_[CELL[j] - .75 + 1.9 * _rs[:m, j], np.zeros((m, 2))])) for j in range(4)]; n_ = min(n, 60.); S0, S1, S2, S3, S4 = (c.px([base + (x, 0, 0), base + up * n_ + (x, 0, 0)]) for x in (-ROWW / 2, ROWW / 2, -2.42, 0, 2.42)); W_ = 12 * D / y
    def f(im):
        K = c.K * 16; q = lambda p: tuple(int(v * K) for v in p)
        for j in np.nonzero(k)[0][::-1]:
            t_ = max(1, int(round(W_[j] * c.K))); col = tuple(CARD[z] + (WH[z] - CARD[z]) * al[j] * .42 for z in range(3)); cv2.line(im, q(L1[j]), q(L2[j]), col, max(1, int(t_ * .7)), cv2.LINE_AA, 4)
            if px[j] > 7 and a[j] > .5:
                for A_, B_ in seg_: cv2.line(im, q(A_[j]), q(B_[j]), tuple(CARD[z] + (WH[z] - CARD[z]) * al[j] for z in range(3)), max(1, int(t_ * 1.3)), cv2.LINE_AA, 4)
        for s_, w_ in ((S0, 11), (S1, 11), (S2, 6), (S3, 6), (S4, 6)): cv2.line(im, q(s_[0]), q(s_[1]), WH if w_ > 9 else mix(CARD, WH, .45), max(1, int(w_ * c.K)), cv2.LINE_AA, 4)
    c._do(f)
# ================================================================= 10  the row lets go of its line: a cable. Claude is plugged into the phone, his own voice runs through it
tPh = at('phone', 0, tAI); tHk = at('hook your Claude'); tMk = at('make the calls'); tRe = at('calls recorded'); tBm = at('boom', 0, tRe); AIC = A((-2.95, 0, 5.75)); AIS = 2.9; PHC = A((3.0, 0, 5.0)); PHW, PHH = 2.15, 4.1; OUTA = AIC + (AIS / 2, 0, -.55); SOCK = PHC + (-PHW / 2, 0, -.35); ROWP = A((0, 0, 2.55))
def plug_at(T): return L.glide(T, (tAI, (1.2, 0, 2.6)), (tAI + .9, (.55, 0, 3.0)), (tHk - .05, (.55, 0, 3.0)), (tHk + .45, (.85, 0, 4.3)), (tPh - .28, tuple(SOCK + (-.75, 0, 0)), 0), (tPh - .02, tuple(SOCK)))
def cable(T, n=200, sway=True):
    p = plug_at(T) + (A((.16 * math.sin(T * 2.6), 0, .05 * math.sin(T * 5.2))) * (1 - ease((T - tHk) / .6)) if sway else 0); d = np.linalg.norm(p - OUTA); sag = math.sqrt(max(.02, 5.4 - d) * .55); a, b = OUTA, p; m = lambda u: a * (1 - u) ** 3 + 3 * u * (1 - u) ** 2 * (a + (1.0, 0, -.6 * sag)) + 3 * u * u * (1 - u) * (b + (-1.0, 0, -.9 * sag * (1 - ease((T - tHk) / 1.)) - .12)) + b * u ** 3; return A([m(u) for u in np.linspace(0, 1, n)])
def the_phone(c, T, C, k=1., jolt=0., roll=0.):
    R = rot(roll=roll); C = C + (jolt, 0, 0); on = ease((T - tPh + .02) / .25); f = lambda q: A([(x * k, -.02, z * k) for x, z in q]) @ R.T + C; P = L.loft(L.rect(PHW * k, PHH * k, .3 * k), C, R); L.paper(c, P); L.npath(c, P, WH, 14, 1, seed=360); L.npath(c, f(L.rect(PHW - .42, PHH - 1.0, .1) + (0, .1)), WH, 11, 1, seed=361); L.npath(c, f([(-.2, -PHH / 2 + .22), (.2, -PHH / 2 + .22)]), WH, 11, 1, seed=362)
    ear(c, f([(0, .25)])[0] + (0, -.03, 0), .30 * k, -.62 + (.10 * math.sin(T * 40) * (1 - on) if T > tMk - .1 else 0), WH)
def ai_box(c, C, s, p, T=0., listen=0.):
    P = L.loft(L.rect(s, s, .35 * s / AIS), C); p > .5 and L.paper(c, P); L.npath(c, P, WH, 14, p, seed=370); p > .3 and txt('AI', 1.25).draw(c, C + (0, -.03, -.42 * 1.25 * s / AIS * 1.15), cl(p * 1.6 - .6), WH, f=lambda l: dict(k=s / AIS, d=((-1 if l['i'] == 0 else 1) * 0., 0, 0)))
@shot(tAI - .02, tBm - .06)
@L.shutter(3)
def plug_it_in(c, t):
    T = t + tAI - .02; L.still(c); L.with_him(c, T)
    if T > tBm - .06: return
    u = seg(T, tAI - .02, .85); e = ease(u); k = L.land(T - (tMk - .62), .5, .05) if T > tMk - .62 else 0.; jo = .16 * damp2(T - tPh + .02) * 2; b = ease(seg(T, tAI + .28, .5))
    if e < 1: the_cells(c, T, ROWP, rot(0, -1.0), 1., ease(u * 2.6))
    if k > 0: the_phone(c, T, PHC + (5.2 * (1 - k), 0, 0), 1., jo)
    if b > 0: ai_box(c, AIC, AIS, b, T)
    X = cable(T); w_ = ease((T - tRe + .25) / .4)
    if u < 1:
        Q0 = L.Loop(L.rect(ROWW, ROWH)); a = cable(tAI + .83); Q1 = L.Loop(a[:, [0, 2]]); R = rot(0, -1.0 * (1 - e)); q = L.become(Q0, Q1, u, wave=.25, mid=8.); pos = ROWP * (1 - e) + A((Q1.c[0], 0, Q1.c[1])) * e; P = L.loft(q, pos, R); X_ = cable(T); m = ease((u - .75) / .25); hero(c, P * (1 - m) + L.resample(X_, len(P)) * m, paper=0)
    else:
        s = np.linspace(1, 0, len(X)); d = np.gradient(X, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nn = np.c_[-d[:, 2], 0 * s, d[:, 0]]; v = voice_(T, s * .55); X = X + nn * (v * .62 * np.sin(s * 46 + T * 30) * np.sin(pi * s) ** .5 * w_)[:, None]; hero(c, X, paper=0)
    if e > .8:
        p = plug_at(T); q = X[-1]; g = X[-1] - X[-9]; an = math.atan2(g[2], g[0]) * (1 - ease((T - tPh + .5) / .3)); R = rot(roll=-an); k = ease((u - .8) / .2); f = lambda z: A([(x * k, -.03, y * k) for x, y in z]) @ R.T + q
        if T < tPh - .1: [L.npath(c, f([(.0, y), (.30, y)]), GRN, 11, 1, seed=381 + i) for i, y in enumerate((-.11, .11))]
        B_ = f([(-.55, -.26), (-.55, .26), (0, .26), (0, -.26), (-.55, -.26)]); c.fill(c.px(B_)); L.npath(c, B_, GRN, 13, 1, seed=380)
voice_ = lambda T, d: np.clip(L.voice(T, d), 0, 1)
# ================================================================= 11  everything it heard falls out as contacts, all over the place; then it sorts them
tSt = at('automatically'); tOut = at('out.', 0, tSt); LW_, LH_ = 9.4, 5.3; LC = A((0, 0, 4.95)); NR = 7; RH = LH_ / NR; g3 = np.random.default_rng(12)
FIN = [0, 1, 2, 3, 4, 5, 6]; COL = [GRN, GRN, GRN, WH, WH, RED, RED]; START = [5, 2, 6, 0, 4, 1, 3]; LEN = [3.6, 2.6, 3.1, 2.2, 3.3, 2.7, 3.7]; JX = g3.uniform(-.34, .34, 7); JR = g3.uniform(-.11, .11, 7); ST0, STD = tSt + .02, (tOut + .02 - tSt) / 6.4
def _plan():
    o = [START.index(k) for k in range(7)]; pos = {i: [(ST0 - .1, START[i])] for i in range(7)}; mv = {}                                 # o[slot] = which contact is there
    for s in range(7):
        i = s; k = o.index(i); t0 = ST0 + s * STD
        if k == s: continue
        o.insert(s, o.pop(k)); mv[i] = (t0, k - s)
        for q in range(7):
            if pos[q][-1][1] != o.index(q): pos[q] += [(t0 + (.0 if q == i else .05), pos[q][-1][1]), (t0 + STD * .98, o.index(q))]
    return pos, mv
SLOT, MOVE = _plan(); slotz = lambda k: LC[2] + LH_ / 2 - RH * (k + .5)
def contact(c, C, i, R=I3, a=1., k=1., kz=1.):
    col = COL[i]; f = lambda q: A([(x * k, -.03, z * k * kz) for x, z in q]) @ R.T + C; P = f(L.rect(LW_ - .7, RH * .82, .14)); L.paper(c, P); L.npath(c, P, mix(CARD, WH, .42), 9, 1, seed=400 + i); L.npath(c, f(L.circle(.115, 14) + (-3.75, .11)), col, 10, 1, seed=410 + i); L.npath(c, f([(-3.98, -.21), (-3.90, -.06), (-3.60, -.06), (-3.52, -.21)]), col, 10, 1, seed=420 + i)
    L.npath(c, f([(-3.05, .0), (-3.05 + LEN[i], .0)]), col, 12, 1, seed=430 + i); (c.icon('tick' if col is GRN else 'cross' if col is RED else [[(-.4, 0), (.4, 0)]], f([(3.65, 0)])[0] + (0, -.02, 0), .42 * k, col, 15, 1, R @ np.diag([1, 1, kz]), paper=False, seed=440 + i))
@shot(tBm - .06, at("That's game") - .16)
@L.shutter(3)
def sort_them_out(c, t):
    T = t + tBm - .06; L.still(c)
    if T > at("That's game") - .16: return
    u = seg(T, tBm - .06, .62); e = ease(u); out_ = ease((T - tBm + .06) / .62)
    if out_ < .97: the_phone(c, T, PHC + (6.0 * out_, 0, -.4 * out_), 1., 0., .3 * out_); ai_box(c, AIC * (1 - out_) + LC * out_, AIS * (1 - out_) + .02, 1.)
    if u < 1: a = cable(T, sway=False); Q0 = L.Loop(a[:, [0, 2]]); q = L.become(Q0, L.Loop(L.rect(LW_, LH_, .2)), u, wave=.2, direct=True); hero(c, L.loft(q, A((Q0.c[0], 0, Q0.c[1])) * (1 - e) + LC * e), paper=e * (e > .85))
    else: hero(c, L.loft(L.rect(LW_, LH_, .2), LC))
    things = []
    for i in range(7):
        a = tBm + .10 + .055 * START[i]; v = seg(T, a, .55)
        if v <= 0: continue
        w = ease(v); k = L.glide(T, *SLOT[i]) if len(SLOT[i]) > 1 else START[i]; done = ease((T - (ST0 + i * STD)) / (STD * .95)); C = A((JX[i] * (1 - done), -.05, slotz(k))); m = MOVE.get(i); y = -1.5 * bell_((T - m[0]) / STD) if m else 0.; C = L.toss(AIC, C, w, .5) + (0, y, 0); R = rot(roll=JR[i] * (1 - done) + 1.0 * (1 - w)); things.append((C, lambda C=C, i=i, R=R, w=w: contact(c, C, i, R, 1., lerp(.12, 1., w))))
    c.sort(things)
# ================================================================= 12  the list closes, and the line is a pin again
tGa = at("That's game"); tGm = at('game'); tFr = at('free game'); BIG = 1.42; PIN3 = L.Loop(L.pin(PH * BIG)); LISTL = L.Loop(L.rect(LW_, LH_, .2)); TIP3 = A((0, 0, .35))
@shot(tGa - .16, vert.R['len'] + .5, dim=.6)     # daylight comes back with the pin
@L.shutter(3)
def one_pin_again(c, t):
    T = t + tGa - .16; L.still(c); u = seg(T, tGa - .10, .80); e = ease(u); g = ease((T - (tGa - .12)) / .38); hit = T - (tGa + .86)
    fall = 1.1 * (1 - into(seg(T, tGa + .62, .24), 2)); C = LC * (1 - e) + (TIP3 + (0, 0, PIN3.c[1] + fall)) * e
    if u < 1: hero(c, L.loft(L.become(LISTL, PIN3, u, mid=11., wave=.3), C), paper=1 if u < .06 else ease(u * 4 - 3))
    else:
        sq = 1 - .10 * damp(hit, 2.6, 6) if hit > 0 else 1.; R = rot(roll=.05 * math.exp(-1.8 * hit) * math.sin(7 * hit) if hit > 0 else 0); P = L.loft(PIN3.P * (1 / sq ** .5, sq), TIP3 + (0, 0, fall), R); hero(c, P); f = ease((T - tFr + .05) / .4); f > 0 and txt('FREE', .94).draw(c, TIP3 + R @ A((0, -.02, .69 * PH * BIG - .47)) + (0, 0, fall), f, WH, R=R)
    if g < 1:
        for i in range(7): z = lerp(slotz(i), LC[2], g); contact(c, A((0, -.05, lerp(z, C[2], g))), i, I3, 1., 1 - .15 * g, 1 - .97 * g)
    0 <= hit < 1.4 and c.shock(TIP3, hit, .5, GRN); q = ease((T - at('for you') + .15) / .8); q > 0 and txt('1,000 CLINICS', .95).draw(c, (0, 0, 6.55), q, WH)
# ================================================================= the camera on him
cam(0, 1.02, d=0); cam(.05, .84, d=tK + .3); cam(tG - .78, 1.0, d=1.0); cam(tM, .95, d=.9); cam(tH - .05, .98, d=1.0); L.closeup(C1a, C1b, .95, .70, .66); cam(tLi - .8, 1.0, d=1.2); cam(tJ - .1, 1.0, d=.85); cam(tDi - .3, 1.06, d=5.5); cam(tLo - .35, .92, d=.95); cam(tTen - .4, .84, d=.7); L.closeup(C2a, C2b, .96, .68, .68)
cam(tY - .16, vert.S0, d=.8); cam(at('How else') - .1, vert.S0, d=.7); cam(tL - .34, .9, d=.85); cam(tLd - .6, 1.0, d=.75); cam(tLe - .1, .97, d=1.2); cam(tAll + .3, 1.12, d=.8); cam(tLg - .35, .92, d=.8); L.closeup(C3a, C3b, 1.0, .66, .80, (.60, .55)); cam(tRe - .3, 1.07, d=1.6); cam(tBm - .1, .9, d=.7); cam(tGa - .16, 1.3, d=1.0)
L.lift(.05, 1.5, tK + .3); L.lift(tG - .80, 0., 1.05); L.lift(tLg - .1, 1.0, .9); L.lift(C3a - .14, 0., .56)      # the crane: he sinks a little while the world behind him opens
HID = L.hide_cuts()
L.tame(45.2, tAll + .5, .36)                                                      # the line is green enough: a third less of it on the walls
# ================================================================ captions: silent where the drawing already says the very words, on his shirt where the ceiling behind them is white
vert.MUTE.append((at('Josh Li Clinic') - .06, end('founder') + .12)); vert.MUTE.append((at('how can I help') - .06, end('help you?') + .1))
vert.CAPY.append((at('How else') - .3, at('Literally called') - .06, 2960.))
