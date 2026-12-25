"""Too small for private equity. YOU MUST BE THIS TALL: 5M. A tiny shop jumps under the white glove of a doorman who is so big that only his arm fits into the picture. In the end three small shops climb on each other's shoulders, pull one long coat over themselves, and the glove says: after you.
Technique: ../lab/trenchcoat.py. The room is locked (_lock), the running picture itself is the room (kind live) and everything is drawn in SOURCE pixels on the edge of his table.
Scale: U source pixels = one million. The notch at 5M, the shops and the tower are all drawn to it."""
import vert as V, motion as M, trenchcoat as TC
from motion import *
from vert import at, end, cam
from trenchcoat import shop, glove, sign, person, mat, ell, box, smooth, A_
F, R = V.F, V.R; U = 260.; MARK = 5 * U; END = R['len']; HX = 1850.; BASE = 2960.       # canvas row of the table's edge while the stage is open
CUT = lambda phrase, nth=0, after=0.: max(n0 / F for n0, *_ in R['seg'] if n0 / F <= at(phrase, nth, after) + .1)
# ---------------------------------------------------------------- camera: the table edge keeps its height, the room keeps its place through all cuts
S1, S2, CL = 1.04, 1.04, V.S0; HF = .5 / F
C2, C3, C4, C5, C6, C7, C8, C9, C10, C11 = CUT('The opportunity'), CUT("So you're dealing"), CUT('which is what'), CUT("It's physically"), CUT("Now we've"), CUT("And that's", 0, 40), CUT("they've kind of"), CUT("And that's really"), CUT('a lot of the low'), END
tMoney, tRec = at("but they're"), at('recently done')
XQ, XC = .20, .765
for t_, s_, x_, d_ in ((-9, S1, XC, 0), (at('to look at') - .25, S1, XQ, 1.5), (C3 - HF, S1, .5, 0), (tMoney - .1, CL, .5, .75), (tRec - .5, S1, XC, 1.0), (C7 - HF, CL, .5, 0), (C8 - HF, S1, XC, 0), (C10 - HF, S2, XC, 0)): cam(t_, s_, x_, d_)
def _lock():
    """the phone re-frames when he moves (up to 270 source px in one take): where the room lies in every source frame, from platebuild.py track. With it the marble stands still on the screen and the drawn things stand on it"""
    from scipy.signal import savgol_filter; d = [np.load(f'{V.LF}/room/tk_{i}.npz')['M'] for i in range(4)]; Q = np.concatenate(d).reshape(-1, 6).copy()
    for _, a, b, _ in R['seg']:
        q = Q[a:b]; n = np.arange(b - a); ok = np.isfinite(q[:, 0]); q = np.stack([np.interp(n, n[ok], q[ok, k]) for k in range(6)], 1); Q[a:b] = savgol_filter(q, 9, 2, axis=0) if b - a > 9 else q
    Q = Q.reshape(-1, 2, 3); Q[:, :, 2] *= 4; return Q
LOCK = _lock()
def cam_(T):
    s, x = V.camera(T); k = ease((s - S1) / (V.S0 - S1)) if s > S1 else 0.; i = V._i(T); n0 = R['seg'][R['cl'][i]][0]; hx = lerp(HX, R['md'][i] + (R['hx'][i] - R['md'][i]) * .8, k); z = 1 + k * .0035 * (i - n0) / F; s = s * z; yb = lerp(BASE, 3840. + 60 * (z - 1), k); return A_([[s, 0, x * 2160 - hx * s], [0, s, yb - 2160 * s], [0, 0, 1.]]), k
def view(T): C, k = cam_(T); m = np.eye(3); m[:2] = LOCK[V.srcf(T)] * (1 - k) + np.eye(3)[:2] * k; m[1, 2] += 36 * (1 - k); return C @ m
V.view = view; M.VIEW = view; M.VIEWR = view; V.viewr = view
V.CAPY.append((-1, 999, 3150.))
def stage(T): return cam_(T)[0] @ A_([[1, 0, 0], [0, -1, 2160], [0, 0, 1.]])       # (source x, height above the edge) -> canvas
_v0 = M.Canvas
# ---------------------------------------------------------------- helpers
def P_(c): return TC.on(c, stage(c.T))
def hop(T, t0, d, h): u = (T - t0) / d; return 4 * h * u * (1 - u) if 0 < u < 1 else 0.
def squash(T, t0, d, k=.16): """down before the jump, down again after it"""; a = seg(T, t0 - .16, .16); b = T - t0 - d; return k * ease(a) if T < t0 else (-k * .55 * math.sin(math.pi * cl((T - t0) / d)) if b < 0 else k * 1.1 * math.exp(-9 * b) * math.cos(17 * b))
def gait(T, x, w, h, on_, st=95.):
    """two feet and a bob for somebody at x who walks (on_ 0..1)"""
    ph = x / st * math.pi; f = [((-1 if i == 0 else 1) * .24 * w + on_ * .16 * w * math.cos(ph + math.pi * i), on_ * 34 * max(0., math.sin(ph + math.pi * i))) for i in (0, 1)]; return dict(feet=f, z=on_ * 7 * abs(math.sin(ph)))
def walk(T, *k):
    """keys (t, x): place, and how much it is walking"""
    x = M.keys(T, *k); v = (M.keys(T + .03, *k) - M.keys(T - .03, *k)) / .06; return x, min(1., abs(v) / 180), v
def table(c, T):
    """his real table goes on towards us: a dark edge with one pen line. It covers the lower edge of the picture"""
    P = P_(c); y = 3840 + 40; q = P.px([(-900, 12), (4700, 12)]); c.fill([(-60, q[0, 1]), (2220, q[1, 1]), (2220, y), (-60, y)], (17, 14, 12)); g = q[0, 1]
    c.pen([(-60, g), (2220, g)], WH, 14, 1., 200, wob=.5); c.pen([(-60, g + 62), (2220, g + 62)], mix(CARD, WH, .38), 8, 1., 201, wob=.5)
# ---------------------------------------------------------------- the board, the glove and the smallest shop
PX, PW, POST = 284, 960, 370
def board(P): sign(P, PX, MARK + 95, PW, 800, POST - PX, [('YOU MUST', 0, 262, 800, 215, WH), ('BE THIS TALL', 0, 26, 880, 215, WH), ('5M', 0, -235, 520, 250, RED)], U, tilt=.012)
GX = 1190.                                                                 # fingertips, and the middle of whoever stands below them
TW, TH = 330., 1.62 * U
JP = 1.02                                                                  # one jump, a rest, one jump
def tiny(P, T, x=GX - 60, k0=0., sad=0., only_reach=0.):
    """it takes a run-up, jumps, does not reach it, looks up, tries again. T counts from the first frame, which is in the middle of a jump"""
    u = (T + .30 + k0) % JP; n = int((T + .30 + k0) // JP); big = 1. if n % 2 == 0 else .74; z = hop(u, 0, .60, 640 * big); sq = squash(u, 0, .60, .20) if u < .9 else .20 * ease((u - (JP - .16)) / .16); air = math.sin(math.pi * cl(u / .60)); up = cl(z / 200)
    legs = .13 * TH; f = [(-.20 * TW - 14 * air, -46 * air), (.20 * TW + 22 * air, -30 * air)]
    return shop(P, x, z, TW, TH, 'gable', look=(-.1, .95), lid=0, sq=sq, feet=f, legs=legs + 22 * air, T=T, seed=1.2, arms=dict(l=(-(.78 - .16 * up) * TW, (.24 + .90 * up) * TH), r=((.78 - .18 * up) * TW, (.24 + .93 * up) * TH)), turn=.4, door=.15 + .5 * air)
REST = dict(l=(-.78 * TW, .24 * TH), r=(.78 * TW, .24 * TH)); FREE = lambda t: .56 + JP * round((t - .56) / JP)      # the moments between two jumps, when it stands still: the only ones at which it may do something else
def glove_idle(T): """the fingers of somebody who has all day"""; return [max(0., .20 * math.sin(T * 7.4 - i * .9)) * (1 if (T % 3.1) < 1.0 else 0) for i in range(4)]
TB0, TB1 = at('10 mil') - .30, at('10 mil') + 2.15; BX = lambda T: M.keys(T, (TB0, 2750.), (TB0 + .9, 1900.), (TB1 - .7, 640.), (TB1, -500.))
def ten(P, T):
    """ten millions: exactly twice the mark. It walks past behind him, and it does not have to ask"""
    x = BX(T); w, h = 620., 10 * U; g = gait(T, x, w, h, 1., 330.); Q = P(mat(x, g['z'] * 2.2, -.012 * math.sin(x / 330 * math.pi))); Q.shape(box(-w / 2, 0, w / 2, h - 90), WH, 15, CARD, 400); Q.shape(box(w / 2, 0, w / 2 + 90, h - 120), WH, 13, mix(CARD, WH, .10), 401); Q.shape(box(-150, h - 90, 90, h), WH, 13, CARD, 402)
    for j in range(8):
        for i in range(3): zz = h - 300 - 262 * j; Q.shape(box(-230 + 170 * i, zz, -110 + 170 * i, zz + 140), WH, 10, TC.PALE if (i * 5 + j * 3) % 7 in (1, 4) else mix(CARD, WH, .16), 410)
def tiny_b(P, T):
    if FREE(TB0 - .1) < T < FREE(TB1 + .25): x = GX - 60; d = BX(T) - x; shop(P, x, 0, TW, TH, 'gable', look=(float(np.clip(d / 500, -.95, .95)), .95 - .5 * cl((T - TB1 + .4) / .4)), T=T, seed=1.2, turn=.4 if d > 0 else -.4, lean=-.05 * float(np.clip(d / 500, -1, 1)), door=.15, arms=REST)
    else: tiny(P, T)
def s_board(c, T):
    P = P_(c); tF = at('five mil'); up = ease((T - TB0 - .25) / .5) * (1 - ease((T - TB1 + .30) / .4)); T_ = T < TB0 + .3 or T > TB1 - .1
    if TB0 < T < TB1: ten(P, T)
    with c.front():
        dip = 26 * math.sin(math.pi * cl((T - tF) / .30)) * (T > tF); gl = lambda: barrier(P, GX, MARK + 4 - dip, up, curl=glove_idle(T) if up < .01 else [0.] * 4)
        if up > .12: gl()
        board(P); tiny_b(P, T); P.line([(GX - 330, MARK), (GX + 210, MARK)], RED, 13, (1. - up) * (up < .97), 210)
        if up <= .12: gl()
        table(c, T)
# ---------------------------------------------------------------- 2  the queue
Q_ = [(1590, 1.0, 'flat', 270), (1925, 1.7, 'gable', 310), (2290, 2.5, 'round', 320), (2850, 3.9, 'step', 380), (3290, 4.85, 'flat', 370)]       # x, value in millions, build, width
def s_queue(c, T):
    P = P_(c); t1, t5, tm, t25 = at('one to'), at('five', 1), at('doing 10'), at('25 percent'); od = np.argsort([q[1] for q in Q_])
    def one(i):
        x, v, kd, w = Q_[i]; r = int(np.where(od == i)[0][0]); tj = lerp(t1, t5, r / 4.); h = v * U; z = hop(T, tj, .34, 90); m = lerp(.10, .25, r / 4.); g = m * ease((T - lerp(tm + .75, t25, r / 4.)) / .5); lk = (-1., .0) if T < t1 - .5 else (-.55, .1); shop(P, x, z, w, h, kd, look=lk, sq=squash(T, tj, .34, .10), T=T, seed=i * 1.1 + .3, turn=-.4, margin=g, legs=min(.13 * h, 62))
    for i in (4, 3): one(i)
    with c.front(): one(2); one(1); one(0); (board(P) if cam_(T)[0][0, 2] > -1500 else None); table(c, T)
# ---------------------------------------------------------------- 3  100, 200, 500: pockets
def coin(P, x, z, r=62, k=1.): P.fill(ell(x, z, r, r), CARD); P.shape(ell(x, z, r, r), GRN, 12, mix(CARD, GRN, .22), 220); P.words('$', x, z, r * 1.25, r * 1.4, GRN)
def pocket(P, x, z, s_, a):
    """turned inside out: a small white bag at the hip"""
    if a > .02: q = smooth([(0, 24), (s_ * 26 * a, 34), (s_ * 74 * a, 4), (s_ * 58 * a, -46), (s_ * 16 * a, -26), (0, -14)], 2, True) + (x, z); P.shape(q, WH, 10, TC.PALE, 230 + s_)
def s_pockets(c, T):
    P = P_(c); D = [(1065, 1.75, 'gable', 370, at('100'), 1), (1775, 2.0, 'step', 380, at('200'), 2), (2430, 2.35, 'flat', 380, at('500'), 5)]; tw = at("It's not a lot"); te = end('wiggle room')
    with c.front():
        for i, (x, v, kd, w, tj, n) in enumerate(D):
            h = v * U; a = ease((T - tj + .22) / .22); u = T - tj; sh = 9 * math.sin(u * 34) * math.exp(-5 * max(0, u)) * (u > 0); I = (0., 0.); ln = 0.; lids = None; lk = (.9 * (1 if u > .1 else 0), -.75 * (1 if u > .1 else 0)) if T < tw else (0, 0)
            if i == 1 and tw < T < te + .4: q = T - tw; g = 1 - ease((T - te) / .35); s_ = math.sin(q * 6.6); I = (.17 * np.clip(s_ * 1.5, -1, 1) * g, .10 * math.cos(q * 6.6) * g); sh += 7 * math.sin(q * 13.2) * (abs(s_) > .66) * g; lk = (np.clip(s_ * 1.4, -1, 1), 0)
            elif T > tw: lk = ((.9 if i == 0 else -.9), 0.)
            B = shop(P, x + sh, 0, w, h, kd, look=lk, T=T, seed=i + 2.2, turn=.3 * (0 if i == 1 and T > tw else 1), inside=I, legs=60, sq=.07 * math.sin(math.pi * cl(u / .3)) if u > 0 else 0)
            for s_ in (-1, 1): pocket(B['B'], s_ * w * .46, .22 * B['H'], s_, a)
            for j in range(n):
                tl = tj + .06 + j * (.62 / n if n > 2 else .22); y = 62 + 124 * j if n < 6 else 0; q = cl((T - tl) / .26)
                if q > 0: X = x + w / 2 + 122; xx = lerp(x + w * .46, X, q); zz = lerp(150, y, q) + 4 * 130 * q * (1 - q) * (1 + .25 * j); coin(P, xx, zz + 14 * math.exp(-8 * max(0, T - tl - .26)) * abs(math.sin(22 * (T - tl - .26))) * (q >= 1))
        table(c, T)
# ---------------------------------------------------------------- 4 and 5  the clinic: a doll's house with four rooms, then one that unfolds
RW, RH, X0, Z0 = 371., 385., 304., 70.                                     # one room, lower left corner of the house
def room(P, i, j, k=1., hinge='l', a=0.):
    """room in column i, row j. k 0..1 = how far it has been folded out"""
    x0, z0 = X0 + i * RW, Z0 + j * RH; x1, z1 = x0 + RW, z0 + RH
    if hinge == 'l': x1 = x0 + RW * k
    else: z1 = z0 + RH * k
    d = 46 * (1 - k) if k < 1 else 0; q = [(x0, z0), (x0, z1), (x1 + (d if hinge == 'b' else 0), z1 + (d if hinge == 'l' else 0)), (x1, z0 - (d if hinge == 'l' else 0))]; P.shape(q, WH, 13, mix(CARD, WH, .10 + .10 * k + .45 * a), 300 + i * 7 + j)
def s_clinic(c, T):
    P = P_(c); tc, tb, tf, tp = at('acquisition'), at('We bought a clinic'), at('had four practitioners'), at('practitioners'); tl, to, t4, tcan, tin = at('physically limited'), at('only four rooms'), at('We had four practitioners'), at("can't fit"), at('people in'); W2, H2 = 2 * RW, 2 * RH + 100
    tm, tlg, tpr, trs, tg = at('moved to a'), at('larger'), at('premises'), at('restructured'), at('room to grow')
    with c.front():
        x, on_, v = walk(T, (tRec - .1, -160.), (tb - .5, X0 + RW)); op = ease((T - end('a clinic') - .35) / .8)
        # rooms that fold out, in this order: column to the right, then storey by storey
        N = [(2, 0, 'l', tm), (2, 1, 'l', tm + .22), (0, 2, 'b', tlg - .05), (1, 2, 'b', tlg + .10), (2, 2, 'b', tlg + .25), (0, 3, 'b', tpr), (1, 3, 'b', tpr + .13), (2, 3, 'b', tpr + .26), (0, 4, 'b', trs - .35), (1, 4, 'b', trs - .2), (2, 4, 'b', trs - .05)]
        light = lambda n: math.sin(math.pi * cl((T - to - .16 - .22 * n) / .42))      # counted: one, two, three, four
        if op <= 0:
            g = gait(T, x, W2, H2, on_, 150.); z = g['z']; hs = squash(T, tb - .5, .01, .06) if T > tb - .5 else 0; [P.line([(x + fx, z + 70), (x + fx + 10, fz + 12), (x + fx + 50, fz + 12)], WH, 18, 1., 310 + i) for i, (fx, fz) in enumerate(g['feet'])]
            facade(P(mat(x, Z0 + z, -.010 * on_ * math.sin(x / 150 * math.pi), 1, 1 - hs)), W2, H2 - 0, T, 0.)
        else:
            sq = seg(T, tcan - .3, .5) * (1 - ease((T - tin - .12) / .16))
            roof(P, T, N)
            if sq > .02:                                                    # five in four rooms: the walls themselves give way
                xl, xr, zb, zt = X0, X0 + 2 * RW, Z0, Z0 + 2 * RH; b_ = 62 * sq * (1 + .12 * math.sin(T * 33)); v_ = np.linspace(0, 1, 15); w_ = np.abs(np.sin(2 * math.pi * v_)); q = np.r_[np.c_[xl - b_ * w_, zb + (zt - zb) * v_], np.c_[xl + (xr - xl) * v_, zt + .4 * b_ * w_], np.c_[xr + b_ * w_[::-1], zt - (zt - zb) * v_]]; P.shape(q, WH, 14, mix(CARD, WH, .20), 300); P.line([((xl + xr) / 2, zb), ((xl + xr) / 2, zt)], WH, 13, 1., 301); P.line([(xl, zb + RH), (xr, zb + RH)], WH, 13, 1., 302)
            else: [room(P, i, j, a=light(n)) for n, (i, j) in enumerate(((0, 1), (1, 1), (0, 0), (1, 0)))]
            for i, j, h_, t_ in N:
                k = M.back((T - t_) / .34, 1.1) if T > t_ else 0.
                if k > .02: room(P, i, j, k, h_)
            people(P, T, dict(tf=tf, tp=tp, to=to, t4=t4, tcan=tcan, tin=tin, tl=tl, tm=tm, trs=trs, tg=tg), sq)
            if op < 1: facade(P(mat(X0 + RW, Z0)), W2, H2, T, op)
        table(c, T)
def roof(P, T, N):
    j = 2 + sum(M.back((T - t_) / .34, 1.1) if T > t_ else 0. for i, j_, h_, t_ in N if h_ == 'b' and i == 1); z = Z0 + j * RH; wd = 2 * RW + (RW * M.back((T - N[1][3]) / .34, 1.1) if T > N[1][3] else 0.); P.shape(box(X0 - 26, z, X0 + wd + 26, z + 34), WH, 12, CARD, 320); cz, r = z + 120, 26; m = X0 + wd / 2; P.shape(box(m - 105, z + 34, m + 105, z + 206), WH, 11, CARD, 321); [P.fill(b, GRN) for b in (box(m - r * 2.5, cz - r * .85, m + r * 2.5, cz + r * .85), box(m - r * .85, cz - r * 2.5, m + r * .85, cz + r * 2.5))]
def facade(Q, w, h, T, op):
    """the front with its two lit windows; it opens in the middle like a cupboard"""
    k = math.cos(op * 2.2); r = 26; op <= 0 and (Q.shape(box(-105, h - 66, 105, h + 106), WH, 11, CARD, 321), [Q.fill(b, GRN) for b in (box(-r * 2.5, h + 20 - r * .85, r * 2.5, h + 20 + r * .85), box(-r * .85, h + 20 - r * 2.5, r * .85, h + 20 + r * 2.5))], Q.shape(box(-w / 2 - 26, h - 100, w / 2 + 26, h - 66), WH, 12, CARD, 320))
    for s_ in (-1, 1):
        G = lambda p: [(s_ * (w / 2 - (w / 2 - u) * k), z + (w / 2 - u) * math.sin(op * 2.2) * .10 * (1 if z > h / 2 else -1)) for u, z in p]; bk = k < 0; Q.shape(G([(0, 0), (0, h - 100), (w / 2, h - 100), (w / 2, 0)]), WH, 14, mix(CARD, WH, .14 if bk else 0), 330 + s_)
        if not bk: l = blink(T); q = [(.13 * w, .50 * h), (.13 * w, .72 * h), (.31 * w, .72 * h), (.31 * w, .50 * h)]; Q.shape(G(q), WH, 12, TC.PALE, 333); lx = .22 * w + s_ * 24; Q.fill(G([(lx - 28, .55 * h), (lx - 28, .66 * h), (lx + 28, .66 * h), (lx + 28, .55 * h)]), CARD); Q.shape(G([(0, 0), (0, .34 * h), (.10 * w, .34 * h), (.10 * w, 0)]), WH, 11, None, 335)
blink = TC.blink
HOME = [(0, 1), (1, 1), (0, 0), (1, 0)]
def people(P, T, t, sq):
    fl = lambda i, j: (X0 + (i + .5) * RW, Z0 + j * RH + 8); H = 296.
    NEW = [(0, 3), (2, 2), (0, 1), (2, 0)]
    for n, (i, j) in enumerate(HOME):
        ta = t['tf'] + .05 + n * .17; tr = t['t4'] + .08 + n * .22; x, z = fl(i, j); k = M.back((T - ta) / .22, 1.6) if T > ta else 0.
        if k <= .02: continue
        a = (-1.0, -1.0); up = ease((T - tr) / .16) * (1 - ease((T - t['t4'] - 1.4) / .3)); a = (-1.0 + .0 * up, -1.0 + 2.3 * up); s_ = 0.; ln = 0.; lg = (-.16, .16)
        g = ease((T - t['tl'] - .1 * n) / .3) * (1 - ease((T - t['to'] + .35) / .3))      # limited: two steps, a wall, two steps, a wall
        if g > 0: ph = (T - t['tl']) * 1.05 + n * .55; tr_ = 2 * abs(2 * (ph / 2 % 1) - 1) - 1; w_ = float(np.clip(tr_ * 1.45, -1, 1)); hit = max(0., abs(tr_) * 1.45 - 1) / .45; x += g * 88 * w_; s_ = .10 * hit * g; ln = -.16 * w_ * hit * g; lg = (-.16 + .12 * math.sin(T * 13 + n) * g * (hit <= 0), .16 - .12 * math.sin(T * 13 + n) * g * (hit <= 0))
        cr = sq * (1 if j == 0 else .8)
        if cr > 0: s_ = .10 * cr; x += (-1 if i == 0 else 1) * 62 * cr + 5 * math.sin(T * 40 + n); a = (-.2 * cr - 1. * (1 - cr), .3 * cr - 1. * (1 - cr)); ln = (1 if i == 0 else -1) * .10 * cr
        q = 0.
        if T > t['tm']:                                                     # everybody gets a room of his own, then the arms go up
            q = ease((T - t['trs'] - .08 * n) / .8); x1, z1 = fl(*NEW[n]); x, z = lerp(x, x1, q), lerp(z, z1, q) + 120 * math.sin(math.pi * q) * .6; g = ease((T - t['tg'] - .09 * n) / .4); a = (lerp(-1.0, 1.05, g) + .10 * g * math.sin(T * 5 + n), lerp(-1.0, 1.05, g) + .10 * g * math.sin(T * 5 + n + 1)); s_ = -.13 * g; lg = (-.16 - .10 * g, .16 + .10 * g); z += hop(T, t['tg'] + .42 + .1 * n, .34, 70)
        person(P, x, z, H * k, a, T, n, lg, lean=ln, squash=s_)
    # the fifth: in at the door on the right, squeezes, and is out again
    T0, T1 = t['tcan'] - .55, t['tin'] + .10
    if T0 < T < T1 + .9:
        xd = X0 + 2 * RW
        if T < T1: u = ease((T - T0) / .5); x = lerp(xd + 620, xd + 24 - 44 * sq, u); person(P, x, Z0 + 8 - 62 * (1 - sq), H, (.15 * u - 1. * (1 - u), .9 * math.sin(T * 16) * u - 1. * (1 - u)), T, 7, (-.16 + .22 * math.sin(T * 14), .20), col=WH, lean=.20 * u)
        else: u = (T - T1) / .9; person(P, xd + 60 + 1500 * u, Z0 - 60 + 4 * 210 * u * (1 - u) + 40, H, (1., 1.), T, 7, (-.25, .25), lean=-1.2 * u - .4)
# ---------------------------------------------------------------- 6  the ceiling, and what they need
KA, KB, KC = 'flat', 'gable', 'step'; WS, HS = [400., 385., 370.], [470., 470., 470.]; HT = 470 * 1.13; XA, XB, XC_ = 1090., 1610., 2110.
TCB = end('ceiling') - .14                                                  # its chimney meets the glove
def s_need(c, T):
    P = P_(c); tsm, th_, tbr, tam, tn = at('smart'), at('handsome'), at('bright'), at('ambitious'), at('need someone')
    with c.front():
        board(P); a = T - TCB; gz = 34 * math.exp(-7 * max(0, a)) * math.sin(20 * max(0, a)) if a > 0 else 0.; out_ = ease((T - tn + .2) / .7); P.line([(GX - 330, MARK), (GX + 210, MARK)], RED, 13, (1. - out_) * (out_ < .97), 210)
        # A jumps against the ceiling, comes down on its bottom
        d = .56; z = hop(T, TCB - d / 2, d, MARK - HT * 1.13 - 6); sd = ease((a - d / 2) / .2) * (1 - ease((T - tn) / .4)); lk = (0, .95) if T < TCB + .3 else ((0, -.8) if T < tn else (.95, .1)); sm = ease((T - tsm + .28) / .26); ha = ease((T - th_ + .28) / .26); am = ease((T - tam - .05) / .3)
        reach = lambda e, p, q: (lerp(p[0], q[0], e), lerp(p[1], q[1], e))
        ea = math.sin(math.pi * cl((T - tsm + .32) / .8)) ; ec = math.sin(math.pi * cl((T - th_ + .32) / .8))
        B = shop(P, XB, hop(T, tam + .1, .3, 0), WS[2], HT, KB, look=(0, .0) if T < tsm else ((-.9, .9) if am > .3 else (0, .1)), T=T, seed=2.9, turn=.25, lit=lerp(.35, 1., ease((T - tbr - .02) / .08)), legs=.13 * HT + 60 * am, glasses=sm, tache=ha, lean=-.04 * am) if T > 0 else None
        if tbr < T: g = cl((T - tbr) / .3); e_ = B['eyes']; [B['B'].line([(ex + 1.0 * WS[2] * .24 * math.cos(q), ez + WS[2] * .24 * math.sin(q)), (ex + WS[2] * (.24 + .13 * g) * math.cos(q), ez + WS[2] * (.24 + .13 * g) * math.sin(q))], WH, 11, 1., 340) for (ex, ez), Q in zip(e_, ((2.0, 2.6, 3.14), (1.14, .54, 0.))) for q in Q if T < tbr + .75]
        shop(P, XA + sd * 0, z - 40 * sd, WS[0], HT, KA, look=lk if T < tsm else (.95, .3), lid=.45 * sd, sq=squash(T, TCB - d / 2, d, .18), T=T, seed=.4, turn=.35, feet=[(-.24 * WS[0] - 70 * sd, 40 * sd), (.24 * WS[0] + 70 * sd, 40 * sd)] if sd > .01 else None, arms=dict(r=reach(ea, (WS[0] * .62, 150), (WS[0] * .5 + 170, 300))) if ea > .01 else None)
        shop(P, XC_, 0, WS[1], HT, KC, look=(-.95, .1), T=T, seed=1.7, turn=-.35, arms=dict(l=reach(ec, (-WS[1] * .62, 150), (-WS[1] * .5 - 170, 250))) if ec > .01 else None)
        barrier(P, GX - 1250 * out_, MARK + 4 + gz, 0., curl=glove_idle(T) if a < 0 or a > 1 else [.0] * 4)
        table(c, T)
# ---------------------------------------------------------------- 7  THE COAT
tPlay, tBill, tLow, tWay, tPlay2, tBuild = at("really the play") + .36, at('billionaires'), at('low key'), at('via this'), at('play', 1), at('build')
J1, J2 = tPlay, tBill - 1.45; COAT, HAT = J2 + .30, tBill + .06; XT = 960.; XG = 940.
GO = at("that I'm"); OUT = at('the buy') - .05
TWR = TC.Tower('main', C9 - 1.0, END + .1, HS, WS, [(C9, XA), (C9 + .7, XT), (C10 - .6, XT), (C10 + .3, XT - 10), (tWay + .1, XG), (GO + .1, XG), (OUT + .55, -760.)], on=(0, round(J1, 3), round(J2, 3)), coat=round(COAT, 3), kicks=[(round(J1, 3), 0, .30), (round(J1, 3) + .01, 1, -.5), (round(J2, 3), 0, -.35), (round(J2, 3), 1, .55), (round(J2, 3) + .01, 2, -.9), (round(HAT, 3), 2, .9), (round(at('out there') + .25, 3), 1, 1.7), (round(at('out there') + .27, 3), 0, .7), (round(at('the world'), 3), 1, -1.8), (round(at('the world') + .02, 3), 2, -1.2), (round(GO, 3), 1, -.35)], hem=112.)
def climber(j, T):
    """shop j while it runs, crouches and jumps onto the others"""
    tj, x0 = ((J1, XC_), (J2, XB))[j - 1]
    if T >= tj: return None
    J = TWR.pose(T)['J'][j]; d, w = .46, WS[j]; side = 235.; ta = tj - d; xr = XT + WS[0] * .5 + side - 40; t0 = C9 - .2 if j == 1 else J1 - .1
    if T < ta: x, on_, v = walk(T, (t0, x0), (ta - .06, xr)); g = gait(T, x, w, HT, on_); return dict(x=x, z=g['z'], feet=g['feet'], look=(-.9, .5), sq=squash(T, ta, d, .2), turn=-.4, **ex(j, T))
    u = (T - ta) / d; h = 230.; x = lerp(xr, float(J[0]), ease(u * 1.02) ** 1.3); z = lerp(0, float(J[1]), u) + 4 * h * u * (1 - u); air = math.sin(math.pi * u); return dict(x=x, z=z, look=(-.9, -.6 if u > .5 else .8), sq=-.10 * air, turn=-.4, feet=[(-.22 * w - 40 * air, -30 * air), (.22 * w + 40 * air, -50 * air)], arms=dict(l=(-.7 * w, .9 * HT), r=(.7 * w, .95 * HT)), **ex(j, T))
def ex(j, T): return dict(glasses=1., tache=1.) if j == 2 else {}
ARM = 1420.                                                                # from his elbow, far outside on the left, to the fingertips
def barrier(P, x, z, up, **kw):
    """the whole arm turns about the elbow like the barrier of a car park"""
    ex_, a = x - ARM, 1.02 * up; glove(P, ex_ + ARM * math.cos(a), z + ARM * math.sin(a), a, **kw)
def glove_pose(T):
    """the measuring: flat at the mark, meets a chest, goes up, up, over the hat, pats it, thinks: and the barrier opens"""
    top = MARK + 345; t0 = C10 + .55; k = lambda *a: M.keys(T, *a)
    x = k((t0, -500.), (tWay - .35, XG - 190.), (tWay + .02, XG - 165.), (tWay + .25, XG - 270.), (tWay + .75, XG - 230.), (tPlay2 - .55, XG + 130.), (GO - .15, XG + 130.), (GO + .45, GX), (END, GX))
    z = k((t0, MARK + 4), (tWay + .25, MARK + 4), (tWay + .85, top + 60), (tPlay2 - .55, top + 60), (tPlay2 - .3, top), (tPlay2 - .12, top + 40), (tPlay2 + .06, top), (GO - .15, top), (GO + .45, MARK + 4), (END, MARK + 4)); up = ease((T - GO + .10) / .55) * (1 - ease((T - OUT - .62) / .45)); return x, z, up
def s_coat(c, T):
    P = P_(c); up = ease((T - COAT) / .62); p = TWR.pose(T); J = p['J']; low = ease((T - tLow) / .4) * (1 - ease((T - tWay) / .4)); hatz = 620 * (1 - cl((T - HAT + .5) / .5) ** 2)
    if T < J1 - .5: lk = (.9, .3)
    elif T < COAT: lk = (.2, .9)
    elif T < tLow: lk = (-.2 + .8 * math.sin((T - COAT) * 2.2), 0)
    elif T < tWay: lk = (1. if (T * 1.1) % 2 < 1 else -1., 0.)
    elif T < GO: lk = (-.8, .5 if T < tPlay2 else .9)
    else: lk = (-.95, 0.)
    with c.front():
        x, z, gu = glove_pose(T); gl = lambda: T > C10 + .5 and barrier(P, x, z, gu)
        if gu > .25: gl()
        board(P); H = dict(dz=hatz, ang=.0) if T > HAT - .5 else None
        tip = math.sin(math.pi * cl((T - GO + .05) / .9)); q = J[2] + (J[3] - J[2]) * .35; arms = None
        if up >= 1:
            bal = float(np.clip(p['th'][2] * 3.2, -.8, .8)); sh = J[2]; aL = A_([sh[0] - 455 - 30 * bal, sh[1] - 110 + 230 * max(0, bal) + 34 * math.sin(T * 5)]); aR = A_([sh[0] + 400 - 30 * bal, sh[1] - 230 + 230 * max(0, -bal) + 34 * math.sin(T * 5 + 2)]); aR = aR * (1 - tip) + tip * (J[3] + (232, 40)); aR[0] = min(aR[0], 1395.); arms = dict(l=aL, r=aR); H is not None and H.update(ang=-.35 * tip, dz=H['dz'] + 50 * tip - 46 * low)
        TWR.draw(P, T, kinds=(KA, KC, KB), look=lk, coat=up, hat_=H, own=lambda j, t: climber(j, t) if j else None, arms=arms, smk=.0 if T > COAT and T < tWay else 1., low=low, peek=ease((T - COAT - .62) / .35), top=dict(glasses=1., tache=1.))
        if T > OUT - .1:                                                  # and the next one is already there
            x, on_, v = walk(T, (OUT - .1, 2500.), (END - .50, GX - 60.)); t_ = T - END
            if t_ < -.46: g = gait(T, x, TW, TH, on_); shop(P, x, g['z'], TW, TH, 'gable', look=(-.6, .8), T=T - END, seed=1.2, turn=lerp(-.4, .4, ease((t_ + .8) / .3)), door=.15, arms=REST, feet=g['feet'])
            else: tiny(P, t_)
        if T > OUT + .8: P.line([(GX - 330, MARK), (GX + 210, MARK)], RED, 13, ease((T - OUT - .85) / .3), 210)
        if gu <= .25: gl()
        table(c, T)
# ---------------------------------------------------------------- one shot, all in daylight
@shot(-1., END + .5, dim=0.)
def reel(c, t):
    T = c.T; s = V.camera(T)[0]; i = V._i(T) / F
    if s > 1.70 or i >= END: return
    f = s_board if T < at('to look at') + .15 else s_queue if i < C3 - .001 else s_pockets if i < tRec - .6 else s_clinic if i < C7 - .001 else s_need if i < C9 - .001 else s_coat
    f(c, T)
