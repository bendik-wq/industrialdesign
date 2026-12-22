"""ACT 1 (12 to 205 s): welcome and the seller. A little marker man lives in the room: he runs, kicks, climbs, hangs, pulls. Bakes: sims/act_1_all.py"""
import math, random
import numpy as np
from motion import *
pi = math.pi; sn, cs = math.sin, math.cos
# ------------------------------------------------------------------ the marker man
def _soft(a, b, c): return [a, lerp(a, b, .72), lerp(a, b, .9) * .6 + lerp(b, c, .1) * .4, lerp(b, c, .28), c]
_v = lambda a, l: np.array((l * sn(a), -l * cs(a)))
STAND = dict(lean=0., arms=((-.42, -.16), (.42, .16)), legs=((-.2, -.12), (.2, .12)))
CHEER = dict(lean=0., arms=((-1.95, -2.75), (1.95, 2.75)), legs=((-.2, -.15), (.2, .15)))
WAVE = dict(lean=0., arms=((-.42, -.16), (1.85, 2.8)), legs=((-.2, -.12), (.2, .12)))
SIT = dict(lean=-.05, arms=((.35, 1.3), (.5, 1.5)), legs=((1.45, .05), (1.6, .15)))
def run(ph, k=1.):
    """run (k=1) or walk (k=.45) cycle at phase ph (radians)"""
    leg = lambda p: ((.12 + .8 * sn(p)) * k, (.12 + .8 * sn(p) - .2 - 1.15 * max(0, cs(p))) * k); arm = lambda p: ((-.85 * sn(p)) * k, (-.85 * sn(p) + 1.35) * k)
    return dict(lean=.2 * k, arms=(arm(ph), arm(ph + pi)), legs=(leg(ph), leg(ph + pi)))
def blend(a, b, p):
    if p <= 0: return a
    if p >= 1: return b
    f = lambda x, y: tuple(tuple(lerp(i, j, p) for i, j in zip(u, v)) for u, v in zip(x, y)); return dict(lean=lerp(a['lean'], b['lean'], p), arms=f(a['arms'], b['arms']), legs=f(a['legs'], b['legs']))
def man(c, pos, P=STAND, s=1., d=1, col=WH, w=15, p=1., hold='foot', R=None, seed=0, grab=None, gk=1.):
    """P = pose; grab = room point both hands reach for (gk 0..1); pos = the ground under him (hold='foot'), his hip, or his raised hands. d = -1 looks left. Returns room points of head, hands, hip"""
    th, sh, bo, ua, fa, hr = .52, .54, .78, .4, .42, .27; hip = np.zeros(2); neck = np.array((bo * sn(P['lean']), bo * cs(P['lean']))); shd = neck * .86
    L = [(hip + _v(a, th), hip + _v(a, th) + _v(b, sh)) for a, b in P['legs']]; A = [(shd + _v(a, ua), shd + _v(a, ua) + _v(b, fa)) for a, b in P['arms']]; hd = neck + np.array((sn(P['lean']) * .3, hr * .95))
    o = {'foot': np.array((0, -min(L[0][1][1], L[1][1][1]))), 'hip': np.zeros(2), 'hand': -(A[0][1] + A[1][1]) / 2}[hold]; R = np.eye(3) if R is None else R
    if grab is not None and gk > 0:
        T_ = (np.asarray(grab, float) - np.asarray(pos, float))[[0, 2]] / s * (d, 1) - o; v = T_ - shd; L_ = min(np.hypot(*v), (ua + fa) * .995); b = math.atan2(v[1], v[0]); q_ = math.acos(cl((ua ** 2 + L_ ** 2 - fa ** 2) / (2 * ua * L_ + 1e-6))); an = b - q_; E_ = shd + ua * np.array((cs(an), sn(an))); H_ = shd + v / (np.hypot(*v) + 1e-6) * L_; A = [(e * (1 - gk) + (E_ + (0, .05 * i)) * gk, h * (1 - gk) + H_ * gk) for i, (e, h) in enumerate(A)]
    f = lambda q: np.array([((q[0] + o[0]) * s * d, 0, (q[1] + o[1]) * s)]) @ R.T + np.asarray(pos, float); g = lambda Q: np.concatenate([f(q) for q in Q]); ww = w * (.66 + .5 * s)
    for i, (k, e) in enumerate(L): c.path(g(_soft(hip, k, e)), col, ww, cl(p * 3 - 1.6), seed=seed + i)
    c.path(g([neck, hip]), col, ww, cl(p * 3 - .9), seed=seed + 3)
    for i, (k, e) in enumerate(A): c.path(g(_soft(shd, k, e)), col, ww * .92, cl(p * 3 - 1.3), seed=seed + 4 + i)
    H = g([hd + hr * np.array((cs(a), sn(a))) for a in np.linspace(2, 2 + 2 * pi, 22)])
    if p > .3: c.fill(c.px(H))
    c.path(H, col, ww, cl(p * 3), seed=seed + 7); return dict(head=f(hd)[0], hands=[f(e)[0] for _, e in A], hip=f(hip)[0])
def hop(t, a, d, p, q, h):
    """a jump from p to q that starts at a, lasts d and rises h"""; u = cl((t - a) / d); r = np.asarray(p, float) * (1 - u) + np.asarray(q, float) * u; r = r + (0, 0, 4 * h * u * (1 - u)); return r
def shape(c, pts, pos, col=WH, w=14, R=None, paper=True, p=1., s=1., seed=0, tint=0.):
    """one closed flat outline (x, z)"""
    R = np.eye(3) if R is None else R; q = c.px(np.array([(x * s, 0, z * s) for x, z in pts]) @ R.T + np.asarray(pos, float))
    if paper and p > .5: c.fill(q, mix(CARD, col, tint * .35))
    c.pen(np.r_[q, q[:1]], col, w * min(2., c.scale(pos)), p, seed); return q
def rect(w, h): return [(-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2), (-w / 2, -h / 2)]
def card(c, pos, w, h, col=WH, icon=None, R=None, isz=None, seed=0, pw=13, ic=None, p=1., tint=0., dz=0.):
    R = np.eye(3) if R is None else R; shape(c, rect(w, h), pos, col, pw, R, seed=seed, p=p, tint=tint)
    if icon: c.icon(icon, np.asarray(pos, float) + R @ np.array((0, -.02, dz)), isz or min(w, h) * .6, ic or col, 12, cl(p * 2 - 1), R, paper=False, seed=seed + 9)
def bar(c, text, pos, w=5.4, p=1., typed=1., col=WH, size=.55, t=0., R=None, caret=True):
    """a search bar: rounded box, lens, words being typed"""
    h = 1.05; n = 8; r = h / 2; pts = [(-w / 2 + r + r * cs(a), r * sn(a)) for a in np.linspace(pi * 1.5, pi * .5, n)] + [(w / 2 - r + r * cs(a), r * sn(a)) for a in np.linspace(pi * .5, -pi * .5, n)]
    shape(c, pts, pos, WH, 14, R, p=p); pos = np.asarray(pos, float); R = np.eye(3) if R is None else R
    c.icon('lens', pos + R @ np.array((-w / 2 + .62, -.02, 0)), .58, WH, 13, cl(p * 2 - 1), R, paper=False)
    k = len(text) * cl(typed); s = text[:int(k)]; x = 0.
    if s.strip(): x = c.say(s, pos + R @ np.array((-w / 2 + 1.1, -.02, 0)), size, 1, col, R, align='l')
    if caret and p >= 1 and (0 < typed < 1 or int(t * 2.2) % 2 == 0): a = pos + R @ np.array((-w / 2 + 1.12 + x + .06, -.02, 0)); c.path([a + (0, 0, .28), a - (0, 0, .28)], GRN, 10)
def cursor(c, pos, s=.8, col=WH): shape(c, [(0, 0), (0, -1), (.24, -.78), (.4, -1.12), (.56, -1.04), (.41, -.71), (.72, -.7)], pos, col, 13, s=s)
def padlock(c, pos, s, shut, col=RED, w=15, R=None):
    """body + shackle that drops shut"""
    R = np.eye(3) if R is None else R; o = np.asarray(pos, float); z = .1 + .24 * (1 - shut); sk = np.array([(-.2, 0, z), (-.2, 0, z + .2), (-.1, 0, z + .34), (.1, 0, z + .34), (.2, 0, z + .2), (.2, 0, z if shut > .5 else z + .1)]) * s @ R.T + o; c.path(sk, col, w); shape(c, [(-.33, .1), (.33, .1), (.33, -.45), (-.33, -.45)], o, col, w, R, s=s); k = np.array([(0, 0, -.1), (0, 0, -.26)]) * s @ R.T + o; c.path(k, col, w)

# ------------------------------------------------------------------ 1  the most important area: a carousel of areas goes round behind him, one steps forward
@shot(12.15, 23.5)
def carousel(c, t):
    I = ['person', 'coin', 'page', 'phone', 'calendar', 'envelope', 'lens']; n = len(I); a0 = keys(t, (-.6, -3.9), (2.45, 0.))              # stops on "important" 14.6
    go = ease(seg(t, 1.95, .75)); back_ = ease(seg(t, 3.1, .9)); th = []
    for i, k in enumerate(I):
        a = a0 + i * 2 * pi / n + pi * 1.12; x, y = 7.6 * cs(a), 7.6 + 6.2 * sn(a); up = spring(t - .05 * i, .7, 8); P = np.array((x, y, 1.9 - 6 * (1 - up)))
        if i == 0:
            P = P * (1 - go) + np.array((-5.75, .2, 1.45)) * go; g = ease(seg(t, 2.3, .4)); fl = ease(seg(t, 7.35, .55)); R = rot(.5 * (1 - go)); s = 1 + .42 * go
            def f(P=P, R=R, s=s, g=g, fl=fl):
                if fl < 1:                                                       # the card tips over backwards and leaves him standing
                    RR = rot(0, -1.5 * fl); base = P + (0, 0, -1.35 * s); card(c, base + RR @ np.array((0, 0, 1.35 * s)), 2.1 * s, 2.7 * s, mix(WH, GRN, g), None, R @ RR, pw=15); fl < .02 and c.icon('person', P, 1.7 * s, mix(WH, GRN, g), 15, 1, R, paper=False)
                if fl >= .02:
                    e = t - 9.0; j = max(0., sn(cl((e) / .42) * pi)) * .8 + max(0., sn(cl((e - .48) / .36) * pi)) * .35; r = ease(seg(t, 9.3 - .4, .3)); w = .22 * sn((t - 9) * 9) * ease(seg(t, 9.2, .3)) * (1 - ease(seg(t, 10.6, .5)))
                    q = blend(STAND, CHEER, r); q = dict(q, arms=tuple((a + w, b + 1.3 * w) for a, b in q['arms'])); man(c, P + (0, 0, -1.9 + j), q, 1.62, col=mix(WH, GRN, max(1 - ease(seg(t, 7.5, .5)), ease(seg(t, 9.35, .3)))), p=1)   # up on "motivated"
        else:
            o = back_; P = P + np.array((0, 0, -7.5 * into(seg(t, 3.0 + .06 * i, .8), 2)));
            if o >= 1 and P[2] < -5: continue
            def f(P=P, k=k, x=x, i=i): card(c, P, 2.5, 3.1, WH, k, rot(-x * .05), 1.9, seed=i * 20)
        th.append((P, f))
    c.sort(th); u = ease(seg(t, 7.75, .7)); u and c.say('THE SELLER', (6.45, 0, 2.6), .68, u, WH); v = seg(t, 9.35, .5); c.path([(4.9, 0, 1.95), (6.4, 0, 1.84), (8.0, 0, 1.98)], GRN, 17, out(v, 2))
push(17.6, 23.2, 1.05)

# ------------------------------------------------------------------ 2  the only moving target: it has legs and it dodges
def _target_at(t): return keys(t, (0, (-13.5, 3, -1.2)), (.95, (-5.6, 1.2, -1.2)), (1.5, (-5.6, 1.2, -1.2)), (2.35, (5.6, 5.5, -1.2)), (2.75, (6.2, 3.2, -1.2)), (3.35, (4.9, 1.6, -1.2)), (4.35, (-6.6, 7, -1.2)), (4.7, (-6.6, 5, -1.2)), (5.35, (-5.3, .6, -1.2)))
@shot(24.0, 32.0)
def moving_target(c, t):
    HIT = 5.62; g = ease(seg(t, HIT, .25)); P = _target_at(t); V = (_target_at(t + .04) - _target_at(t - .04)) / .08; sp = float(np.hypot(V[0], V[1])); d = -1 if V[0] < 0 else 1; k = cl(sp / 5); jmp = hop(t, 2.95, .42, (0, 0, 0), (0, 0, 0), 2.0)[2]; P = P + (0, 0, jmp)
    sw = (-.34 * math.exp(-3.2 * (t - HIT)) * cs(11 * (t - HIT)) + .0) if t > HIT else 0.; R = rot(cl(sp / 14) * .75 * -d, sw, .0); col = mix(WH, GRN, g); C = P + (0, 0, 2.55 + .1 * abs(sn(t * 14)) * k)
    def tgt():
        ph = t * 15; q = run(ph) if k > .05 else STAND
        for i, (a, b) in enumerate(blend(STAND, q, k)['legs']): h = C + np.array(((i - .5) * .7, 0, -1.35)); kn = h + (.62 * sn(a) * d, 0, -.62 * cs(a)); c.path([h, kn, kn + (.62 * sn(b) * d, 0, -.62 * cs(b)), kn + (.62 * sn(b) * d + .22 * d, 0, -.62 * cs(b))], col, 15, cl(t * 3))
        for j, r in enumerate((1.45, .95, .42)): shape(c, [(r * cs(a), r * sn(a)) for a in np.linspace(0, 2 * pi, 34)[:-1]], C + (0, -.02 * j, 0), col if j < 2 else mix(RED, GRN, g), 16, R, paper=j == 0, seed=j)
    def arrow(e, an, L=2.5, q=0.):
        """tip at e, flying along angle an in the picture plane; q swings the tail"""
        f = lambda a, b, k=an + q: e + np.array((a * cs(k) - b * sn(k), 0, a * sn(k) + b * cs(k))); c.path([f(-L, 0), f(-L * .5, 0, an + q * .4), f(0, 0, an)], GRN, 17); c.path([f(-.5, .3, an), f(0, 0, an), f(-.5, -.3, an)], GRN, 17)
        for v in (0., .3): [c.path([f(-L + v + .1, 0), f(-L + v - .22, m)], GRN, 13) for m in (.26, -.26)]
    A = [(1.3, .4, (-15, -1, -5.5), (-8.2, 6, 3.6)), (2.62, .4, (15, -1, -5), (8.6, 6, 4.3)), (3.98, .4, (-2, 0, -9), (4.0, 7, 5.6)), (HIT - .3, .3, (-14, .2, -4.6), None)]; th = [(P, tgt)]
    for a, dd, s0, s1 in A:
        if t < a: continue
        u = seg(t, a, dd); s0 = np.array(s0, float); w = t - a - dd; q = .16 * math.exp(-4 * w) * sn(34 * w) if w > 0 else 0; fin = s1 is None; s1 = (C if t > HIT else _target_at(HIT) + (0, 0, 2.55)) + (0, -.12, 0) if fin else np.array(s1, float); an = math.atan2(s1[2] - s0[2], s1[0] - s0[0]); pos = s0 * (1 - u) + s1 * u; th.append((pos - (0, .5 if fin else 0, 0), lambda pos=pos, an=an, q=q, fin=fin: arrow(pos, an, 3.0 if fin else 2.7, q)))
    c.sort(th); g > 0 and c.glow(C, 3.4, GRN, .22 * g)

# ------------------------------------------------------------------ 3  chase him down, sit with him, speak with him, get him on your side
@shot(33.6, 42.1)
def chase(c, t):
    CATCH = 3.72; Z0 = -1.7
    def orbit(a): return np.array((7.2 * cs(a), 4.4 + 4.0 * sn(a), Z0))
    a_end = -.62; A = lambda t: keys(t, (-.3, 3.35), (CATCH, a_end + 0.)) if False else 3.5 - (3.5 - a_end) * cl((t + .15) / (CATCH + .15)) ** .92 - 0 * t                                    # round the back of the room, left to right
    def runner(a, lag): u = min(t, CATCH); q = orbit(A(u - lag)); v = orbit(A(u - lag + .03)) - q; return q, (1 if v[0] >= 0 else -1), v
    s, ds, vs = runner(None, 0.); b, db, vb = runner(None, .1 + .45 * (1 - ease(seg(t, .4, CATCH - .4)))); b = b - (1.9 * ease(seg(t, CATCH - 1.0, .9)), 0, 0)
    seat_s, seat_b, side = np.array((7.55, .4, Z0)), np.array((4.35, .4, Z0)), np.array((5.95, .4, Z0)); go = ease(seg(t, CATCH + .05, .75)); mv = go * (1 - go) * 4; sit = ease(seg(t, 4.72, .32)); hopp = seg(t, 7.0, .5); g = ease(seg(t, 7.3, .25))
    ps = s * (1 - go) + seat_s * go; pb = b * (1 - go) + seat_b * go; ph = t * 15; st = ease(seg(t, 6.75, .25))
    if t < CATCH: P1, P2 = run(ph), run(ph + 1.1)
    else: P1, P2 = blend(run(ph, .5), STAND, 1 - mv), blend(run(ph, .5), STAND, 1 - mv)
    ch = lambda x, k, d: [c.path([(x - .5 * d, .5, Z0 + 2.0 * k), (x - .5 * d, .5, Z0), (x - .5 * d, .5, Z0 + 1.0 * k), (x + .45 * d, .5, Z0 + 1.0 * k), (x + .45 * d, .5, Z0)], WH, 13)]
    S1 = blend(P1, SIT, sit * (1 - st)); S2 = blend(P2, SIT, sit); talk = .12 * sn(t * 7) * sit * (1 - st); S2 = dict(S2, arms=(S2['arms'][0], (S2['arms'][1][0] + talk, S2['arms'][1][1] + 2.4 * talk)))
    dz = -.02 * sit; q1 = ps + (0, 0, 0); hipz = lambda P: 0
    cu = spring(t - 4.1, .7, 9)
    if hopp > 0: q1 = hop(t, 7.0, .5, seat_s, side, 1.1); S1 = blend(S1, CHEER, cl(hopp * 2)); S1 = blend(S1, WAVE, ease(seg(t, 7.75, .3)))
    if cu > 0: ch(seat_b[0] + .0, cu, 1); ch(seat_s[0], cu * (1 - 0), -1)
    c.sort([(q1 - (0, .0, 0), lambda: man(c, q1, S1, 1.55, ds if t < CATCH else -1, mix(WH, GRN, g))), (pb, lambda: man(c, pb, S2, 1.55, db if t < CATCH else 1, GRN, seed=20))])
    for i, (a, x, m, cc) in enumerate(((5.6, 4.7, 1, GRN), (5.85, 7.3, -1, WH))):          # "speak with": two bubbles
        k = spring(t - a, .55, 11) * (1 - ease(seg(t, 6.75, .3)))
        if k > .12: B = [[(m * x_, z) for x_, z in ICON['bubble'][0]]]; o = np.array((x, .3, 2.15 + .3 * i)); c.icon(B, o + (0, 0, .4 * k), 1.45 * k, cc, 14, 1, seed=60 + i); [c.path([o + (-.35 + .35 * j, -.02, .53 + .07 * sn(t * 9 - j)), o + (-.34 + .35 * j, -.02, .54 + .07 * sn(t * 9 - j))], cc, 24) for j in range(3) if k > .7]
push(37.0, 41.9, 1.05)

# ------------------------------------------------------------------ 4  everyone else is easy: they all fall over, one is left standing
@shot(42.65, 47.6)
def dominoes(c, t):
    B = sim('a1_dominoes'); th = []; g = ease(seg(t, 3.3, .35)); up = spring(t - 2.9, .5, 9)                                                          # "the seller" 46.0
    for i in range(B.n):
        P, R, _ = B.pose(i, max(0., t - .15)); n = B.n - 1
        if i == 0: u = into(seg(t, .1, .5), 2); P0, R0, _ = B.pose(0, .4); P, R = (P0, R0) if t < .6 else (P, R); P = P + (0, 0, 0)
        a = ease(seg(t, -.25 + .035 * i, .35)); last = i == n
        def f(P=P, R=R, i=i, a=a, last=last):
            col = mix(WH, GRN, g) if last else WH; Q = P + (0, 0, -3.2 * (1 - a))
            V = (CUBE[0] * np.array((.26, 1.25, 2.0)) * (1 + (.16 * up if last else 0))) @ R.T + Q; vis = c.solid(V, CUBE[1], col, 13, 1, seed=i * 30)
            fx = -1 if CUBE[1][3 if False else 4] in vis else 1
            for k, sx in ((4, -1), (5, 1)):
                pass
            m = R @ np.array((1, 0, 0)); s_ = 1 if m @ (Q - c.cp) < 0 else -1; RR = R @ rot(pi / 2 * s_)
            if abs(R[2, 2]) > .25: c.icon('person', Q + m * s_ * .14, 1.0 * (1.16 if last else 1), col, 12, 1, RR, paper=False, seed=i * 30 + 14)
        th.append((P, f))
    c.sort(th); g > 0 and c.glow(B.pose(B.n - 1, 3)[0], 2.6, GRN, .25 * g)

# ------------------------------------------------------------------ 5  find a motivated one: the lens searches the crowd
_r5 = random.Random(8); CROWD = [(sx * (3.5 + 1.62 * k + _r5.uniform(-.2, .2)) * (14 + y) / 14, y, -1.05 + 1.62 * r) for sx in (-1, 1) for r, y in ((0, 1.), (1, 2.6), (2, 4.2)) for k in range(4)]; CROWD = [(x + .55, y, z) for x, y, z in CROWD]; PICK5 = max(range(len(CROWD)), key=lambda i: -abs(CROWD[i][0] - 6.9) - 2 * abs(CROWD[i][2] - .57))
@shot(48.3, 54.0)
def search_crowd(c, t):
    F = np.array(CROWD[PICK5]); L = keys(t, (0, (-11, -.5, 5)), (1.0, (-7.6, -.5, 2.2)), (1.75, (-5.0, -.5, -.4)), (2.4, (-5.4, -.5, 2.7)), (3.3, (7.0, -.5, -.5)), (3.85, (6.6, -.5, 2.6)), (4.45, tuple(np.array(at(*c.px(F)[0], -.5)))) )
    fnd = ease(seg(t, 4.4, .3)); lp = c.px(L)[0]; th = []
    for i, P in enumerate(CROWD):
        P = np.array(P); a = spring(t - .02 * (i % 12) - .05, .75, 9); q = c.px(P)[0]; d = float(np.hypot(*(q - lp))) / 200; m = math.exp(-(d / 1.05) ** 4); me = i == PICK5; dn = 0 if me else into(seg(t, 4.5 + .02 * (i % 12), .7), 2)
        if dn >= 1: continue
        Q = P + np.array((0, 0, -9 * dn - 6 * (1 - a))); s = .86 + .75 * m * (1 - .0 * fnd); s = lerp(s, 1.95, fnd) if me else s; col = mix(WH, GRN, ease(seg(t, 4.35, .25))) if me else WH; al = .62 + .38 * m if not me else 1; col = col if me and fnd > 0 else mix((92, 90, 88), WH, .35 + .65 * m)
        th.append((Q, lambda Q=Q, s=s, col=col, i=i, m=m, me=me: c.icon('person', Q, s, col, 13, 1, seed=i * 5, paper=(m > .3 or me))))
    c.sort(th); r = 1.62 + .12 * fnd
    R = rot(0, 0, 0); c.path([L + (r * cs(a), 0, r * sn(a)) for a in np.linspace(0, 2 * pi, 40)], WH, 20); h = np.array((cs(-.85), 0, sn(-.85))); c.path([L + h * r, L + h * (r + 1.5)], WH, 30)
    fnd > 0 and c.glow(F, 2.6, GRN, .25 * fnd)
push(48.6, 53.8, 1.06)

def _rock(seed, n=9, sq=(1.15, 1., .85)):
    from scipy.spatial import ConvexHull
    g = np.random.RandomState(seed); k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = pi * (1 + 5 ** .5) * k; V = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1) * np.array(sq) * g.uniform(.85, 1.1, (n, 1)); H = ConvexHull(V); return V, [tuple(int(v) for v in (f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ V[f].mean(0) > 0 else f[::-1])) for f in H.simplices]
ROCK = _rock(3)
# ------------------------------------------------------------------ 6  kicking tyres, kicking rocks
def tyre(c, P, R, r=.95, th=.55, col=WH, w=15):
    n = 30; a = np.linspace(0, 2 * pi, n, endpoint=False); ring = lambda q, y: np.stack([np.cos(a) * r * q, np.full(n, y), np.sin(a) * r * q], 1) @ R.T + P; f, b = ring(1, -th / 2), ring(1, th / 2); m = R @ np.array((0, -1, 0)); vis = 1 if m @ (P - c.cp) < 0 else -1; hull = cv2.convexHull(np.float32(c.px(np.r_[f, b])))[:, 0]; k = c.scale(P); c.fill(hull); c.pen(np.r_[hull, hull[:1]], col, w * k); y = -th / 2 * vis
    for q in (1, .58, .16): c.path(np.r_[ring(q, y), ring(q, y)[:1]], col, w * (.6 if q == 1 else .8), seed=int(q * 9))
    for i in range(5): e = i * 2 * pi / 5; c.path(np.array([(cs(e) * r * q, y, sn(e) * r * q) for q in (.18, .56)]) @ R.T + P, col, w * .7, seed=i)
    for i in range(0, n, 3):                                                          # tread
        q = np.array([f[i], b[i]]); o = q.mean(0) - P; (o @ (q.mean(0) - c.cp) < 0) and c.path(q, col, w * .6, seed=i)
@shot(64.6, 70.0)
def kicking(c, t):
    B = sim('a1_kick'); Z0 = -2.35; th = []
    for i, (k0, a) in enumerate(((1.5, 0.), (2.88, 1.1))):
        P, R, _ = B.pose(i, t); a = ease(seg(t, a, .45)); P = P + (0, 0, 0)
        if i == 0: X = -4.5 * (1 - a); P = P + (X, 0, 0); R = rot(0, 0, X / .95) @ R; th.append((P, lambda P=P, R=R: tyre(c, P, R)))
        elif t > 1.7: q = seg(t, 1.75, .5); P = P + (-4.6 * (1 - ease(q)), 0, abs(sn(q * 2 * pi)) * .4 * (1 - q)); th.append((P, lambda P=P, R=R, q=q: c.solid(ROCK[0] * .5 @ (R @ rot(0, 0, -5 * (1 - q))).T + P, ROCK[1], WH, 14, seed=70)))
    kick = max((keys(t, (k - .55, 0.), (k - .22, -1.), (k + .03, 1.35), (k + .5, 0.)) for k in (1.52, 2.86)), key=abs)
    P = blend(STAND, dict(lean=-.12, arms=((-.9, -.4), (.8, 1.0)), legs=((-.12, -.2), (1.25, 1.35))) if kick > 0 else dict(lean=.12, arms=((.5, .9), (-.7, -.2)), legs=((.0, -.1), (-.75, -1.7))), abs(kick)); x = keys(t, (0, -10.5), (.75, -7.75)); w_ = 1 - ease(seg(t, .6, .2)); P = blend(P, run(t * 12, .6), w_)
    if t > 4.0: P = blend(P, dict(STAND, arms=((-.9, -2.0 + .25 * sn(t * 9)), (.9, 2.0 - .25 * sn(t * 9)))), ease(seg(t, 4.0, .4)))                                    # shrugs
    th.append(((x, 1.9, Z0), lambda: man(c, (x, 1.9, Z0), P, 1.5, col=mix(WH, RED, ease(seg(t, 3.9, .4)))))); c.sort(th)

# ------------------------------------------------------------------ 7  pull the trigger, sell the business: a lever on the right drops SOLD on the shop on the left
@shot(70.3, 76.0)
def lever(c, t):
    PULL = 1.42; Z0 = -2.35; a = keys(t, (PULL - .3, -.62), (PULL - .1, -.75), (PULL + .18, .75)); a += .1 * math.exp(-5 * max(0, t - PULL - .18)) * sn(26 * (t - PULL - .18)) if t > PULL + .18 else 0
    up = spring(t - .05, .75, 8); base = np.array((6.5, .8, Z0 - 4 * (1 - up))); tip = base + (2.0 * sn(a), 0, .35 + 2.0 * cs(a)); c.path([base + (0, 0, .35), tip], WH, 20); c.icon('ring', tip, .5, mix(WH, GRN, ease(seg(t, PULL, .3))), 15); shape(c, [(-.75, 0), (-.55, .55), (.55, .55), (.75, 0)], base, WH, 15)
    u = ease(seg(t, .1, .6)); mx = 8.35 + 3.4 * (1 - u) - .45 * ease(seg(t, .75, .3)) + .25 * ease(seg(t, PULL, .3)); hold = ease(seg(t, .75, .3)) * (1 - ease(seg(t, 2.6, .4))); q = blend(blend(run(t * 13, .7), STAND, u), dict(lean=.12 - .3 * (a - .1) * .6, arms=((1.45, 1.75), (1.6, 1.9)), legs=((-.35, -.3), (.4, .2))), hold); q = blend(q, CHEER, ease(seg(t, 3.15, .35)) * (1 - 0)); man(c, (mx, .5, Z0), q, 1.6, -1, mix(WH, GRN, ease(seg(t, PULL, .3))), grab=tip, gk=hold)
    sh = spring(t - .2, .7, 8); S = np.array((-6.1, 1.2, -.25 - 6 * (1 - sh))); j = .16 * math.exp(-5 * max(0, t - 3.0)) * sn(20 * max(0, t - 3.0)); c.icon('shop', S, 3.9, WH, 15, R=rot(0, 0, j * .3))
    r = out(seg(t, PULL + .1, .55), 2); e = seg(t, PULL + .7, .5)                                                  # the pull runs along a rope behind his head
    rope = lambda s: np.array([(lerp(6.5, -6.1, x), 2.2, 4.6 - (.55 + .25 * sn(t * 3)) * 4 * x * (1 - x) * 0 - .3 * sn(pi * x) + .22 * math.exp(-((x - r * 1.1) / .08) ** 2) * (0 < r < 1)) for x in np.linspace(0, s, 40)]); k = seg(t, .35, .8); c.path([base + (.0, 1.4, .5), (6.5, 2.2, 4.6)], WH, 9, cl(k * 2)); k > .4 and c.path(rope(1), WH, 9, cl(k * 1.7 - .7))
    d = t - 2.15
    if d > 0: P, R, _ = sim('a1_sign').pose(0, d); top = np.array((-6.1, .6, 3.75)); drop = -1.0 * (1 - out(seg(d, 0, .3))); O = top + P * 1.35 + (0, 0, -drop); Rz = R; [c.path([top + (0, .02, -drop), O + Rz @ np.array((x, 0, .7))], WH, 10) for x in (-1.3, 1.3)]; col = GRN; shape(c, rect(3.9, 1.5), O, col, 17, Rz); c.say('SOLD', O + (0, -.03, 0), 1.05, 1, col, Rz)

# ------------------------------------------------------------------ 8  two levels: getting in contact is a step, a motivated one is a climb
@shot(87.6, 97.0)
def two_levels(c, t):
    f1, f2 = spring(t - .35, .6, 9), spring(t - .62, .6, 9); LZ, RZ = -1.75, 1.35; Y = 1.6
    def slab(x, w, top, k, n, col):
        o = np.array((x, Y, top - 4 + -7 * (1 - k))); c.cube(o, (w, 1.8, 8), None, col, 14, seed=n * 20); c.say(str(n), (x, Y - .93, top - .75 - 7 * (1 - k)), .85, ease(seg(t, .75 + .2 * n, .4)), col)
    a = ease(seg(t, 3.7, .3)); b = ease(seg(t, 8.0, .3)); slab(-6.0, 3.6, LZ, f1, 1, mix(WH, GRN, a)); slab(6.9, 3.5, RZ, f2, 2, mix(WH, GRN, b)); s = 1.15; Z0 = -3.2
    # 91.3 simple to get in contact: one easy hop up.  94.7 harder: runs behind him, jumps, misses, jumps again
    J1 = 3.35; run2 = seg(t, 5.3, .95); yb = 4.2
    if t < J1: x = keys(t, (1.8, -11.5), (J1 - .05, -8.6)); q = run(t * 12, .7); P = np.array((x, Y, Z0)); q = blend(q, STAND, ease(seg(t, J1 - .15, .1))); d = 1
    elif t < J1 + .42: P = hop(t, J1, .42, (-8.6, Y, Z0), (-6.2, Y, LZ), 1.0); q = blend(STAND, run(.9), .9); d = 1
    elif t < 5.3: P = np.array((-6.2, Y, LZ)); h = ease(seg(t, J1 + .45, .25)) * (1 - ease(seg(t, 4.95, .3))); q = blend(STAND, WAVE, h); q = dict(q, arms=(q['arms'][0], (q['arms'][1][0], q['arms'][1][1] + .35 * h * sn(t * 14)))); d = 1
    elif t < 6.3: u = ease(run2); P = np.array((lerp(-6.2, 3.9, u), Y + 3.2 * sn(pi * u), lerp(LZ, -2.2, u) + .3 * sn(pi * u))); q = run(t * 15); d = 1
    else:
        g0 = np.array((4.3, Y - .3, -2.2)); d = 1; e1, e2 = seg(t, 6.45, .75), seg(t, 7.42, .5); P = g0.copy(); q = STAND
        if 0 < e1 < 1: P = g0 + (0, 0, 2.5 * math.sin(pi * e1) ** .8); q = CHEER
        elif t >= 7.2: q = blend(STAND, dict(lean=.35, arms=((-1.0, -.9), (-.8, -.7)), legs=((.9, -.8), (1.0, -.7))), sn(pi * seg(t, 7.2, .3)) if t < 7.42 else 0)
        if e2 > 0: P = hop(t, 7.42, .5, g0, (6.0, Y, RZ), 1.9); q = blend(CHEER, STAND, ease(seg(t, 7.92, .3)))
        if t > 8.2: q = blend(STAND, CHEER, ease(seg(t, 8.25, .25)))
    m = spring(t - .95, .6, 9); M = np.array((7.75, Y, RZ - 8 * (1 - m)))
    if t < 5.3: c.sort([(P, lambda: man(c, P, q, s, d, WH))])
    else: man(c, P, q, s, d, mix(WH, GRN, b), seed=3)
    jj = .35 * abs(sn((t - 8.1) * 8)) * (8.1 < t < 8.9); man(c, M + (0, .1, jj), blend(STAND, CHEER, ease(seg(t, 8.05, .25))), s, -1, mix(WH, GRN, .999 if t > .9 else 0), seed=30)
push(91.0, 96.8, 1.05)

# ------------------------------------------------------------------ 9  free: hang on it and nothing moves; a little money lifts the rock
@shot(104.9, 111.7)
def seesaw(c, t):
    B = sim('a1_seesaw'); st = t - 1.0; up = spring(t, .75, 7); O = np.array((0, 0, -7 * (1 - up))); P, R, _ = B.pose(0, max(0, st)); P = P + O; g = ease(seg(st, 3.95, .3)); wob = .03 * sn(t * 9) * ease(seg(t, 1.1, .2)) * (1 - ease(seg(st, 3.3, .2))); R = R @ rot(0, 0, wob); col = mix(WH, GRN, g)
    c.path([(-1.1, 3, -3.4), (0, 3, -1.1), (1.1, 3, -3.4)], WH, 15); th = [(P + (0, 3, 0), lambda: c.cube(P, (14.6, 1.9, .22), R, col, 14))]
    q = [(x * w, y * d, z) for (z, w, d) in ((-.85, 1.15, .85), (.15, 1.2, .9), (.95, .7, .5)) for x, y in ((-1, -1), (1, -1), (1.05, 1), (-1, 1))]; F = [(3, 2, 1, 0), (8, 9, 10, 11)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for k in (0, 4) for i in range(4)]; RP, RR, _ = B.pose(1, max(0, st)); RP = RP + O + (0, 0, -wob * 5.9 * 1); th.append((RP + (0, .0, 0), lambda: c.solid(np.array(q) @ RR.T + RP, F, WH, 15, seed=40)))
    for i in range(2, B.n):
        CP, CR, _ = B.pose(i, max(0, st))
        if CP[2] < 6.7 and CP[2] > -3.4 and st > 2.4: th.append((CP, lambda CP=CP, CR=CR, i=i: c.coin(CP, .5, .16, CR, GRN, 12, seed=i * 3)))
    c.sort(th); end = P + R @ np.array((7.3, -1.2, -.1)); lat = seg(t, .55, .4); drop = seg(st, 3.72, .3)
    if t > .5:                                                                         # he jumps on and hangs there, kicking
        k = t * 11; H = dict(lean=.05 * sn(k * .5), arms=((-2.95, -3.1), (2.95, 3.1)), legs=((.5 * sn(k), .5 * sn(k) - .5), (-.5 * sn(k), -.5 * sn(k) - .5)))
        if drop <= 0: e0 = end if lat >= 1 else end * ease(lat) + np.array((end[0] + 3.6, end[1], end[2] - 1.0 + 0)) * (1 - ease(lat)); man(c, e0, H, 1.35, -1, WH, hold='hand')
        else: G = np.array((8.55, .8, -2.75)); h0 = end * 0 + np.array((7.3, 1.8, -.75 + .6)); u = ease(drop); man(c, h0 * (1 - u) + G * u, blend(H, CHEER, u), 1.35, -1, mix(WH, GRN, g))
    c.say('FREE', (-6.0, .5, 3.3), 1.4, seg(t, .55, .45), WH, e=ease(seg(st, 2.3, .4)))
push(107.6, 111.4, 1.05)

# ------------------------------------------------------------------ 10  the first thousand clinics rain in
_r10 = np.random.RandomState(4); FIELD = np.array([(x + _r10.uniform(-.12, .12), y + _r10.uniform(-.12, .12), -2.5) for y in np.arange(1.2, 26, .95) for x in np.arange(-22, 22.1, 1.05) if abs(x) < 9.5 * (14 + y) / 14 + 1])
def house(c, P, R, s, col=WH, w=12, seed=0, back=True):
    pts = np.array([(x * s, y * s, z * s) for y in (-.45, .45) for x, z in ((-.5, -.45), (.5, -.45), (.5, .15), (0, .55), (-.5, .15))]); F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)]; vis = c.solid(pts @ R.T + P, [f if back else f for f in F], col, w, seed=seed)
    if (R @ np.array((0, -1, 0))) @ (P - c.cp) < 0: [c.path(np.array([(a * s, -.46 * s, b * s) for a, b in k]) @ R.T + P, col, w * .85, seed=seed + 20) for k in (((-.18, .0), (.18, .0)), ((0, .18), (0, -.18)))]
@shot(117.0, 122.4)
def thousand(c, t):
    B = sim('a1_clinics'); y = FIELD[:, 1]; a = np.clip((t - .5 - y * .085) / .35, 0, 1); a = a * a * (3 - 2 * a); c.marks(FIELD + np.array((0, 0, 1.)) * (.35 * np.sin(a * pi))[:, None], .15 * a, WH, .42 * np.clip(1.15 - y / 34, .2, 1) * a * (y > 3), 'plus', 6); th = []
    SL = [(sx * (3.35 + 1.75 * k) * (14 + y) / 14 + .4 * (14 + y) / 14, y, z) for y, z in ((.8, -1.95), (2.9, -1.1), (5.6, -.05)) for k in range(4) for sx in (-1, 1)]; order = [i for i in range(B.n) if abs(B.pose(i, 3.)[0][0]) < 9.6 and B.pose(i, 3.)[0][2] > -3]; sg = [[i for i in order if B.pose(i, 3.)[0][0] * w > 0] for w in (-1, 1)]; pool = {-1: iter(sg[0]), 1: iter(sg[1])}; used = {}
    for q in SL:
        i = next(pool[-1 if q[0] < 0 else 1], None)
        if i is not None: used[i] = q
    for n_, (i, q) in enumerate(used.items()):
        P, R, _ = B.pose(i, t * 1.12)
        if P[2] > 7: continue
        u = ease(seg(t, 2.45 + .022 * n_, .5)); g = ease(seg(t, 2.8 + .022 * n_, .2))
        if u > 0: q0 = R * (1 - u) + rot(-q[0] * .02) * u; U_, _, V_ = np.linalg.svd(q0); R = U_ @ V_; P = P * (1 - u) + np.array(q) * u + (0, 0, 1.3 * sn(pi * u))
        k_ = .86 + .24 * u + .06 * sn(pi * seg(t, 3.0 + .05 * n_, .35)); th.append((P, lambda P=P, R=R, i=i, g=g, k_=k_: house(c, P, R, k_, mix(WH, GRN, g), 13, i * 25)))
    c.sort(th); n = int(round(1000 * out(seg(t, .75, 2.1), 2.2) / 1)); g = ease(seg(t, 2.8, .25)); k = 1 + .14 * sn(pi * seg(t, 2.82, .35)); n and c.say(f'{n:,}', (-5.9, -.2, 3.0), 1.65 * k, 1, mix(WH, GRN, g)); c.say('CLINICS', (-5.9, -.2, 1.45), .72, seg(t, 3.15, .4), WH)

# ------------------------------------------------------------------ 11  clinic near me, on the maps, click, save the number
_r11 = random.Random(21); PINS = [(-6.6, 2.0), (-10.3, 4.4), (-5.6, 5.8), (-11.8, 8.4), (-7.6, 9.2), (6.2, 2.0), (9.6, 3.6), (6.4, 5.8), (12.0, 7.4), (8.2, 9.4)]
@shot(122.9, 132.2)
def maps(c, t):
    M0 = 4.05; ZM = lambda y: -2.45 + .42 * (y - .6); u = out(seg(t, M0 - .15, .8), 3); far = 1 + 10 * u; px = lambda y: 10.6 * (14 + y) / 14; GR = (150, 150, 148)
    if u > 0:                                                                      # the map unrolls away from the lens; streets run on it
        c.fill(c.px([(-px(.6), .6, ZM(.6)), (px(.6), .6, ZM(.6)), (px(far), far, ZM(far)), (-px(far), far, ZM(far))]), a=.6)
        for k, x in enumerate((-12.5, -8.2, -4.6, 5.4, 9.4, 13.2)): Q = [(x + .35 * sn(y * .45 + k), y, ZM(y)) for y in np.linspace(.6, 11, 24) if y <= far]; len(Q) > 1 and c.path(Q, GR, 11, seed=k)
        for k, y in enumerate((1.7, 4.6, 8.0)): y < far and c.path([(x, y + .5 * sn(x * .3 + k * 2), ZM(y + .5 * sn(x * .3 + k * 2))) for x in np.linspace(-px(y), px(y), 30)], GR, 11, seed=9 + k)
        roll = seg(t, M0 - .15, .8); c.path([(-px(far), far, ZM(far)), (px(far), far, ZM(far))], WH, 22 * (1 - roll) + 12)
    th = []; CL = 5.36; pop = spring(t - CL - .06, .55, 9); flyp = ease(seg(t, 6.0, .55))
    for i, (x, y) in enumerate(PINS):
        a = M0 + .38 + .075 * ((i * 5) % 12); e = seg(t, a, .34)
        if e <= 0: continue
        z = 9 * (1 - into(e, 1.6)); q = t - a - .34; sq = 1 - .3 * math.exp(-9 * q) * cs(22 * q) if q > 0 else 1.12; s = 1.75; sel = i == 0; col = GRN if not sel or t > CL else GRN; k = 1 + (.35 * pop if sel else 0)
        th.append(((x, y, ZM(y)), lambda x=x, y=y, z=z, sq=sq, i=i, k=k, q=q: (q > 0 and c.path([(x + r_ * cs(b), y + r_ * sn(b), ZM(y + r_ * sn(b)) + .03) for r_ in [.25 + 1.0 * out(q / .5)] for b in np.linspace(0, 6.3, 18)], GRN, 9 * (1 - cl(q / .5))), c.icon([[(m, n * sq) for m, n in st] for st in ICON['pin']], (x, y, ZM(y) + .5 * s * k * sq + z), s * k, GRN, 15, seed=i * 4))))
    c.sort(th); b_in = spring(t - .25, .7, 8); b_out = into(seg(t, M0 - .22, .5), 2); by = 3.0 + 4 * (1 - b_in)
    if b_out < 1: bar(c, 'CLINIC NEAR ME', (-5.95, .2 + 12 * b_out, by - 5.2 * b_out), 6.7, 1, seg(t, 1.05, 1.35), t=t, R=rot(0, -1.45 * b_out), caret=b_out <= 0)
    if t > 4.75:                                                                     # click, and its number is saved
        e = ease(seg(t, 4.75, .5)); q = np.array(c.px((-6.6, 2.0, ZM(2.0) + 1.4))[0]); C = at(*q, -.4) + np.array((3.4 * (1 - e), 0, -2.6 * (1 - e))); C = C + (0, 0, .0); pr = 1 - .22 * sn(pi * seg(t, CL - .08, .22)); off = ease(seg(t, 5.8, .4)); th = None
        r_ = seg(t, CL, .45); 
        if pop > .02:
            K = np.array((-5.9, 0, 2.55)); s = pop; st = at(*c.px((-6.6, 2.0, ZM(2.0) + 1.4))[0], 0); K = st * (1 - min(1, s)) + K * min(1, s); card(c, K, 5.0 * s, 1.9 * s, WH, None, pw=15); s > .5 and c.icon('clinic', K + (-1.65, -.02, 0), 1.25, WH, 13, seg(t, CL + .15, .35), paper=False); s > .5 and c.icon('phone', K + (-.1, -.02, 0), 1.2, WH, 13, seg(t, 6.1, .35), paper=False)
            [c.path([K + (.75, -.02, .28 - .55 * j), K + (1.6 + .3 * (1 - j), -.02, .3 - .55 * j)], WH, 13, seg(t, 6.35 + .16 * j, .25)) for j in range(2)]; w = seg(t, 6.82, .3); w and c.icon('tick', K + (2.35, -.05, .75), 1.35, GRN, 20, w)
        off < 1 and cursor(c, C + (4 * into(off, 2), -.02, -4 * into(off, 2)), 1.05 * pr)
push(127.2, 132.0, 1.05)

# ------------------------------------------------------------------ 12  who owns it? the door opens and the owner walks onto LinkedIn
@shot(134.7, 140.9)
def owner_door(c, t):
    s = spring(t, .7, 7); W0 = 3.9; O = np.array((-6.0, 2.2, .1 - 7 * (1 - s))); Z0 = O[2] - .45 * 4.4; k = 4.4; shape(c, [(-.5, -.45), (-.5, .15), (0, .55), (.5, .15), (.5, -.45)], O, WH, 16, s=k); [c.path([O + np.array((a * k, -.01, b * k)) for a, b in q], WH, 15) for q in (((-.09, .27), (.09, .27)), ((0, .36), (0, .18)))]
    op = keys(t, (.55, 0.), (1.05, 2.1), (1.35, 1.95)); dw, dh = 1.35, 2.35; D0 = np.array((O[0] - dw / 2, O[1], Z0)); c.fill(c.px([D0, D0 + (dw, 0, 0), D0 + (dw, 0, dh), D0 + (0, 0, dh)]), mix(CARD, GRN, .16 * cl(op))); c.path([D0, D0 + (0, 0, dh), D0 + (dw, 0, dh), D0 + (dw, 0, 0)], WH, 14)
    go = ease(seg(t, 2.35, 1.35)); g = ease(seg(t, .85, .3)); LI = np.array((7.0, .6, -1.35)); a0 = np.array((O[0], O[1] + .1, Z0)); st = np.array((O[0], .9, Z0)); f = ease(seg(t, 1.05, .6)); P = a0 * (1 - f) + st * f
    if go > 0: P = bez(st, (0, 7.5, Z0 + .6), LI, go)
    q = blend(STAND, run(t * 12.5, .8), max(4 * go * (1 - go), 4 * f * (1 - f) * .6)); q = blend(q, WAVE, ease(seg(t, 1.55, .25)) * (1 - ease(seg(t, 2.15, .25)))); q = blend(q, CHEER if False else STAND, 0)
    door = lambda: (lambda e: (c.fill(c.px(e)), c.path(np.r_[e, e[:1]], GRN if g > .5 else WH, 14), c.path([e[0] * .16 + e[1] * .84 + (0, 0, dh * .5), e[0] * .15 + e[1] * .85 + (0, -.02, dh * .5 + .02)], WH, 22)))(np.array([D0, D0 + (dw * cs(op), -dw * sn(op), 0), D0 + (dw * cs(op), -dw * sn(op), dh), D0 + (0, 0, dh)]))
    cd = t - 3.55; drop = spring(cd, .55, 9) if cd > 0 else 0; CP = LI + np.array((0, .1, 1.95 + 8.5 * (1 - drop)))
    if drop > 0: shape(c, rect(4.1, 5.1), CP, WH, 16)                                                       # 138.4 LinkedIn
    s_ = .92 + .12 * f + .34 * go
    if op < .4: door() if op > .02 else c.path([D0 + (dw * .84, -.02, dh * .5), D0 + (dw * .85, -.02, dh * .5 + .02)], WH, 22)
    c.sort([(P, lambda: op > .25 and man(c, P, q, s_, 1, mix(WH, GRN, g))), (D0 - (0, .5 if t > 2.3 else -.3, 0), lambda: op >= .4 and door())])
    if drop > 0: c.say('LINKEDIN', CP + (0, -.1, 1.95), .62, seg(cd, .25, .4), WH); [c.path([CP + (-1.2 + .3 * j, -.1, -2.0), CP + (1.2 - .3 * j, -.1, -2.0)], WH, 11, seg(cd, .5, .3)) for j in range(1)]

# ------------------------------------------------------------------ 13  three searches: the last word rolls over like a drum, then results come up
@shot(143.7, 156.3)
def drum(c, t):
    W3 = ['DIRECTOR', 'OWNER', 'FOUNDER']; B = 1.42; a = 0.
    for x in (5.42, 7.46): e = t - x + .22; a += spring(e, .62, 11) if e > 0 else 0
    drop = spring(t - .1, .75, 7); up = ease(seg(t, 9.9, .6)); y0 = 1.15 + 1.6 * up; O = np.array((0, 1.2, y0 + 6 * (1 - drop))); h = .62; pts = [(-9.35, h), (9.35, h), (9.35, -h), (-9.35, -h)]; shape(c, pts, O, WH, 15); c.icon('lens', O + (-8.65, -.02, 0), .75, WH, 14, paper=False)
    n = len('JOSH LI CLINIC'); k = int(n * seg(t, 1.35, 1.1)); k and c.say('JOSH LI CLINIC'[:k], O + (-8.1, -.02, 0), .62, 1, WH, align='l')
    r = .78; cx = 6.55; w = 2.35; c.fill(c.px(O + np.array([(cx - w, -.03, r), (cx + w, -.03, r), (cx + w, -.03, -r), (cx - w, -.03, -r)]))); D0 = O + (cx, r, 0); st = ease(seg(t, 2.55, .4))                    # a turning prism with a word on every side
    F = []
    for i in range(3):
        for j in (i,):
            th = (a - i) * pi / 2
            if abs(th) < pi / 2: c_, s_ = cs(th), sn(th); up_ = np.array((0, s_ * 1, c_)); N = np.array((0, -c_, s_)); m = D0 + N * r * 1.0; q = [m + (sx * w, 0, 0) + up_ * r * sz for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; F.append((c_, i, q))
    for c_, i, q in sorted(F):
        if c_ < .08: continue
        q = c.px(q); c.fill(q); col = GRN; c.pen(np.r_[q, q[:1]], col, 15); wd = [m_ + (q.mean(0) - m_) * .12 for m_ in q]; c.words(W3[i], wd, 1 if i else st, col, fit=True)
    th = []
    for i, (x, y, z) in enumerate(((-7.2, .6, -.9), (7.4, .6, -.9), (-4.6, 3.6, -.3), (5.6, 3.6, -.3))):                # 154.4 things will come up
        e = t - 10.45 - .13 * i
        if e > 0: u = spring(e, .6, 8); z_ = z - 6 * (1 - u); bob = .05 * sn(t * 2 + i); th.append(((x, y, z_), lambda x=x, y=y, z_=z_, i=i, bob=bob, e=e: (card(c, (x, y, z_ + bob), 2.5, 2.9, GRN if i == 0 else WH, 'person', rot(-x * .02), 1.35, seed=i * 20, dz=.35, pw=15), c.path([(x - .7, y - .03, z_ + bob - .85), (x + .7, y - .03, z_ + bob - .85)], GRN if i == 0 else WH, 13, seg(e, .3, .3)))))
    c.sort(th)
push(153.4, 156.2, 1.05)

# ------------------------------------------------------------------ 14  ten times faster: one card at a time, then they stream past him
@shot(156.9, 162.6)
def stream(c, t):
    J = [(.1 + .85 * i, 2.3) for i in range(3)] + [(2.35 + .075 * j, 1.25) for j in range(26)]; tun = []; rr = random.Random(6); LN = [(sx, x, z) for z in (.1, 3.5, 1.8) for x in (0, 2.3) for sx in (1, -1)]
    for i, (a, d) in enumerate(J):
        u = (t - a) / d; sx, dx, z = LN[(i * 5) % len(LN)] if i > 2 else ((1, -1, 1)[i], .6, 1.9)
        if not 0 < u < 1: continue
        y = 34 * (1 - u) ** 1.7 - 5.5 * u ** 2.2; k = (14 + y) / 14; x = sx * lerp(1.5, 5.6 + dx, out(u, 1.6)) * k ** .55; P = np.array((x, y, lerp(1.6, z, ease(u * 1.4)))); g = ease((u - .5) / .14); al = cl(u * 7)
        tun.append((P, lambda P=P, i=i, g=g, sx=sx, al=al: card(c, P, 1.95, 2.4, mix(mix(CARD, WH, al), GRN, g), 'person', rot(-sx * .3), 1.35, seed=i * 11, pw=14)))
    c.sort(tun)
push(159.3, 162.2, 1.08)

# ------------------------------------------------------------------ 15  found the company, found the owner's name, but the contact details? an empty peg
def _sw(t, a, k=.55): e = t - a; return k * math.exp(-1.5 * e) * cs(5.2 * e) if e > 0 else 0
@shot(165.0, 172.9)
def clothesline(c, t):
    X = [(-6.0, 'clinic', 1.42), (5.05, 'person', 4.62), (8.1, 'phone', 6.62)]; draw = ease(seg(t, 0, .8)); load = [spring(t - a, .5, 7) if t > a else 0 for _, _, a in X]
    lz = lambda x: 4.35 - .55 * (1 - (x / 11) ** 2) - sum(.32 * l * math.exp(-((x - x0) / 2.6) ** 2) for l, (x0, _, _) in zip(load, X)); c.path([(x, 1.5, lz(x)) for x in np.linspace(-11, 11, 60)], WH, 13, draw)
    for i, (x, ic, a) in enumerate(X):
        if t < a - .3: continue
        fall = seg(t, a - .3, .3); top = np.array((x, 1.45, lz(x) + 5 * (1 - into(fall, 1.7)))); th = _sw(t, a, .42 if i < 2 else .3) + .03 * sn(t * 1.7 + i); wd, hh = (3.1, 3.3) if i == 0 else (2.5, 3.3); miss = i == 2; R = rot(0, 0, -th)
        if miss: th += .1 * sn((t - a) * 24) * math.exp(-((t - 7.35) / .22) ** 2); R = rot(0, 0, -th)
        o = lambda dx, dz: top + R @ np.array((dx, 0, dz)); col = RED if miss else GRN; q = [o(-wd / 2, -.55), o(wd / 2, -.55), o(wd / 2, -.55 - hh), o(-wd / 2, -.55 - hh)]
        if miss:                                                              # dashed outline, nothing in it but a question
            E = c.px(q + q[:1]); [c.pen([E[j] * (1 - u) + E[j + 1] * u, E[j] * (1 - u - .11) + E[j + 1] * (u + .11)], RED, 15) for j in range(4) for u in np.arange(.02, .9, .2)]; c.say('?', o(0, -.55 - hh / 2), 1.7, seg(t, a + .1, .35), RED, R)
        else: E = c.px(q); c.fill(E); c.pen(np.r_[E, E[:1]], WH, 15); c.icon(ic, o(0, -.5 - hh / 2 + (0)), 1.95, WH, 14, 1, R, paper=False); w = seg(t, a + .25, .3); w and c.icon('tick', o(wd / 2 - .25, -.3 - hh), 1.15, GRN, 20, w, R)
        for dx in (-wd * .32, wd * .32): c.path([o(dx, -.1), o(dx, -.85)], col, 20)

# ------------------------------------------------------------------ 16  scour their LinkedIn: the page scrolls and scrolls, then it is locked
@shot(180.2, 189.2)
def scour(c, t):
    X, Y = 6.35, .6; w, top, bot = 4.7, 4.6, -2.6; up = spring(t, .8, 7); off = -9 * (1 - up); s = keys(t, (.55, 0.), (1.35, 2.6), (1.75, 2.6), (2.7, 6.4), (3.1, 6.4), (4.0, 10.1), (4.6, 10.1), (5.7, 14.15)); shut = into(seg(t, 7.02, .16), 2); lk = spring(t - 6.35, .6, 9); hit = t - 7.18; jolt = .1 * math.exp(-7 * hit) * sn(34 * hit) if hit > 0 else 0
    O = np.array((X + jolt, Y, off)); c.fill(c.px([O + (-w / 2, 0, top), O + (w / 2, 0, top), O + (w / 2, 0, bot), O + (-w / 2, 0, bot)])); V = lambda z: bot + .25 < z < top - .25
    def ln(x0, x1, z, col=WH, w_=13): z = top - z + s; V(z) and c.path([O + (x0, -.02, z), O + (x1, -.02, z)], col, w_, seed=int(z * 0 + x0 * 3))
    z = top - 1.35 + s
    if z - .6 < top - .1 and V(z - .6): c.icon('person', O + (-1.25, -.02, z), 1.35, WH, 14, paper=False) if z + .7 < top else None
    ln(-.2, 1.7, 1.0); ln(-.2, 1.1, 1.6)
    for k in range(4):                                                             # blocks of his history
        b = 3.1 + k * 2.75; ln(-1.85, -.3, b); ln(-1.85, 1.75, b + .62, (165, 165, 162)); ln(-1.85, 1.3 - .3 * (k % 2), b + 1.2, (165, 165, 162))
    b = 14.15 + 2.2; z = top - b + s                                                       # the last box: contact
    if z < top - .6 and z > bot - 1.2: zz = lambda h: max(bot + .06, min(top, z + h)); c.path([O + (-1.85, -.02, zz(-1.25)), O + (-1.85, -.02, zz(1.05)), O + (1.85, -.02, zz(1.05)), O + (1.85, -.02, zz(-1.25))] + ([O + (-1.85, -.02, zz(-1.25))] if z - 1.25 > bot else []), mix(WH, RED, shut), 14); V(z - .5) and V(z + .5) and lk < .3 and c.icon('phone', O + (-.75, -.02, z - .1), 1.35, WH, 13, paper=False); V(z - .5) and lk < .3 and c.icon('envelope', O + (.7, -.02, z - .1), 1.25, WH, 13, paper=False)
    c.path([O + (-w / 2, -.03, bot), O + (-w / 2, -.03, top), O + (w / 2, -.03, top), O + (w / 2, -.03, bot), O + (-w / 2, -.03, bot)], WH, 16); th = cl(s / 14.15); c.path([O + (w / 2 + .32, 0, lerp(top - .5, bot + 1.9, th)), O + (w / 2 + .32, 0, lerp(top - 1.9, bot + .5, th))], WH, 15)
    if lk > .02: padlock(c, O + (0, -.1, z - .05 + 3 * (1 - min(1, lk)) * 0), 2.3 * lk, shut, mix(WH, RED, shut), 18)
    # the eye that scours: a lens on the left of the page, following
    L = O + np.array((-w / 2 - .1 + .5 * sn(t * 3.1), -.6, 1.0 + 1.2 * sn(t * 2.2))) * (1, 1, 1); f = ease(seg(t, .3, .5)) * (1 - ease(seg(t, 5.9, .5)))
    if 0 < f: L = L + (6 * (1 - f) * 0, 0, -7 * (1 - f)); L = L + (1.7, 0, 0); c.path([L + (1.0 * cs(a), 0, 1.0 * sn(a)) for a in np.linspace(0, 6.35, 30)], GRN, 19); c.path([L + (.7, 0, -.7), L + (1.55, 0, -1.55)], GRN, 27)
push(184.8, 188.9, 1.05)

# ------------------------------------------------------------------ 17  most do not want to be contacted: doors slam down the corridor, one opens
@shot(191.0, 198.2)
def doors(c, t):
    D = [(sx, k) for k in range(3) for sx in (-1, 1)]; Z0 = -2.5; th = []; dw, dh = 2.5, 5.2; OPEN = 5.55
    for n, (sx, k) in enumerate(D):
        y = .3 + 5.2 * k; x = sx * 7.6; base = np.array((x, y, Z0)); a = spring(t + .1 - .07 * (2 - k) - .03 * (sx > 0), .8, 8); base = base + (0, 0, -8 * (1 - a)); SL = .72 + .13 * ((2 - k) * 2 + (sx > 0)); me = (sx, k) == (-1, 0); op = 1.0 * (1 - into(seg(t, SL, .16), 2)); h = t - SL - .16; op += .1 * math.exp(-9 * h) * abs(sn(20 * h)) if h > 0 else 0
        if me: op = max(op, 1.75 * back(seg(t, OPEN, .5)))
        ax = np.array((0, 1, 0)); hg = base + (0, dw / 2, 0); lf = base - (0, dw / 2, 0)
        def f(base=base, op=op, hg=hg, lf=lf, sx=sx, me=me, h=h, n=n):
            g = ease(seg(t, OPEN, .25)) if me else 0; col = mix(WH, GRN, g); up = np.array((0, 0, dh)); q = c.px([hg, lf, lf + up, hg + up]); c.fill(q); c.pen(q[[1, 2, 3, 0]], WH, 14, seed=n)
            d = np.array((-sx * sn(op), -cs(op), 0)) * dw; e = np.array([hg, hg + d, hg + d + up, hg + up])
            c.fill(c.px(e)); c.path(np.r_[e, e[:1]], WH, 14, seed=n + 3); kn = hg + d * .84 + (0, 0, dh * .46); c.path([kn, kn + (0, -.02, .02)], col, 22)
            if me and g > .5: z_ = ease(seg(t, OPEN + .2, .6)); man(c, base + (lerp(-.5, 1.75, z_), -.6 - .6 * z_, 0), wv, 1.75, 1, GRN)
            lkd = spring(t - 1.9 - .07 * n, .6, 10)                                                        # 193: no way in
            if not me and lkd > .02: m = hg + d * .5 + np.array((-sx * .06, 0, dh * .52)); padlock(c, m, 1.5 * lkd, 1, RED, 14, rot(-sx * pi / 2 * -1))
        w_ = ease(seg(t, OPEN + .7, .25)); wv = blend(run(t * 10, .4), WAVE, w_); wv = dict(wv, arms=(wv['arms'][0], (wv['arms'][1][0], wv['arms'][1][1] + .35 * w_ * sn(t * 13)))); th.append((base, f))
    c.sort(th)
push(191.4, 198.0, 1.07)
push(199.4, 204.4, 1.05)
