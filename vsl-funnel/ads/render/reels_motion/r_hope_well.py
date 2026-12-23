"""HOPE_WELL. The polite sentence is a character: the letter H. Its uprights carry the eyes, its crossbar is the mouth. HOPE you've been well, HI, HOW are you, HOW is your weekend, HAVE you ever thought about selling: every line he says starts with it.
It climbs out of the envelope, bows, pads itself until it is wrapped round him, tiptoes, gets struck out word by word, and stands up straight as the only line that was needed. The green ? is the real question: hidden at first, carried in the open at the end."""
import math, os
import numpy as np
import motion as M, vert, flow, type_ink as ti
from motion import *
from type_ink import Text, aitch, doll, marker, strike, stroke, gait, limb, pop, bend, squash
A, E = vert.at, vert.end; cam = lambda t, s, x=.5, d=.8: vert.cam(t if d else t - .4 / M.F, s, x, d); pi, sn, cs = math.pi, math.sin, math.cos
bump = lambda t, a, d, k=1.: k * math.sin(pi * cl((t - a) / d)) ** 2                    # out and home
def blink(t, *at_, d=.16): return max([0.] + [math.sin(pi * cl((t - a) / d)) for a in at_])
def look(t, *k): v = keys(t, *k); return float(v[0]), float(v[1])
# the seconds below come from his words (vert.at), so the reel follows the cut
SC = []
def cut(t, d=.2):
    """a camera cut belongs on the clip cut: same frame, or the jump shows"""
    q = min((n0 / M.F for n0, *_ in vert.R['seg']), key=lambda x: abs(x - t)); return q if abs(q - t) < d else t
def scene(a, b, cin=True, cout=True, fine=0):
    """a shot that may begin and end on a hard camera cut: then the dark set is simply there on the first frame, and gone on the next one. fine = extra shutter pictures for very fast ink (flow.shutter)"""
    a, b = (cut(a) if cin and a > 0 else a), (cut(b) if cout else b)
    def d(f):
        SC.append((a, b, cin, cout)); h = lambda c, t: f(c, c.T); h.__name__ = f.__name__; h = flow.shutter(fine)(h) if fine else h; fr = lambda c: round(c.T * M.F) / M.F; g = lambda c, t: None if (fr(c) < a - 1e-3 and cin) or (fr(c) >= b - 1e-3 and cout) else h(c, t);     # (the shutter's sub-pictures never look across the cut)
        g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .5 if cin else a, t1=b, fn=g, blur=False, dim=1., name=f.__name__, mod=f.__module__)); return f
    return d
def lit(t):
    v = 0.; S = sorted(SC)
    for i, (a, b, ci, co) in enumerate(S):
        if i + 1 < len(S) and S[i + 1][0] - b < .5: b, co = S[i + 1][0] + (0 if S[i + 1][2] else .5), False                # the next picture follows in the same dark
        v = max(v, (float(t >= a - 1e-3) if ci else ease((t - a) / .45)) * (float(t < b - 1e-3) if co else 1 - ease((t - b) / .7)))
    return v
M.lit = lit
QM = Text('?', 1.)                                                                      # the real question
def question(c, pos, s=1., lean=0., sq=1., col=GRN, bow=0.):
    """the ? standing on its dot at pos"""
    def sh(P, l): P = (P - (.29, 0.)) * s; P = squash(P, sq); P = bend(P, bow, .1 * s, .95 * s); P = P + np.c_[P[:, 1] * lean, np.zeros(len(P))]; return np.c_[P[:, 0], np.zeros(len(P)), P[:, 1]] + np.asarray(pos, float)
    QM.draw(c, col=col, shape=sh, wk=s, seed=900)
# ---- the envelope: first and last picture
def envelope(c, pos, s=1., sq=1., inside=None, open_=1., seed=0):
    """an envelope, mouth at the top; inside() is drawn between its back and its front. open_ 1 = flap up, 0 = shut"""
    w, h = 2.75 * s / math.sqrt(sq), 3.1 * s * sq; x, y, z = pos; P = lambda a, b: np.array((x + a * w, y, z + b * h)); tip = P(0, 1 + (.62 if open_ > .5 else .58) * (2 * open_ - 1)); W_ = s ** .5
    c.fill(c.px([P(-1, 0), P(-1, 1), P(1, 1), P(1, 0)])); fl = c.px([P(-1, 1), tip, P(1, 1)])
    if open_ >= .5: c.fill(fl); c.pen(fl, WH, 13 * W_, seed=seed + 1)
    inside and inside()
    q = c.px([P(-1, 1), P(0, .42), P(1, 1), P(1, 0), P(-1, 0)]); c.fill(q); c.pen(np.r_[q, q[:1]], WH, 15 * W_, seed=seed + 2); c.pen(c.px([P(-1, 0), P(-.12, .52)]), WH, 11 * W_, seed=seed + 3); c.pen(c.px([P(1, 0), P(.12, .52)]), WH, 11 * W_, seed=seed + 4)
    if open_ < .5: c.fill(fl); c.pen(np.r_[fl, fl[:1]], WH, 13 * W_, seed=seed + 1)
# ================================================================ 1  the sentence climbs out of the envelope and bows
T_ = (A('hope'), A("you've"), A('been'), A('well.')); ROW1, ROW2 = Text("HOPE YOU'VE", 1.25), Text('BEEN WELL', 1.25); Z1, Z2 = 5.62, 4.02; HX = -ROW1.w / 2 + .42 * 1.25; I_ = np.eye(3)
def polite(c, f=None, col=WH, only=None):
    """the sentence in its two rows without its H. f(word 0..3, place 0..16, letter, row) -> motion"""
    for r, (T, z) in enumerate(((ROW1, Z1), (ROW2, Z2))):
        def g(l, r=r): w = r * 2 + l['word']; return None if (r == 0 and l['i'] == 0) or (only is not None and w not in only) else f(w, l['i'] + 9 * r, l, r) if f else {}
        T.draw(c, (0, 0, z), f=g, col=col, seed=100 * r)
W0 = [ROW1.words[0][1]['i'], ROW1.words[1][0]['i'], 9, 9 + len(ROW2.words[0])]           # first letter of each word, counted through
def leap(t, a, frm, to, d=.36, h=1.): """anticipation is the caller's; this is the flight: (place, progress, seconds since landing)"""; u = cl((t - a) / d); e = u * u * (3 - 2 * u); return np.array(frm, float) * (1 - e) + np.array(to, float) * e + (0, 0, 4 * h * u * (1 - u)), u, t - a - d
def thud(age, k=.26): """squash of a landing, 1 = at rest"""; return 1. if age < 0 else 1 - k * math.exp(-7.5 * age) * cs(21 * age)
@scene(-1., A('why', 0) - .02)
def s01_out_of_the_envelope(c, t):
    a0 = T_[0]; k = sum(ease((t - a + .05) / .45) for a in T_) / 4; rec = sum(bump(t, a - .18, .40, .13) for a in T_); s = lerp(1., .40, k); z = lerp(3.0, 2.2, k); duck = ease((t - a0 + .46) / .24) * (t < a0 - .12); nod = lambda i: bump(t, a0 + .92 + .042 * i, .66); L0 = a0 - .13
    def inside():
        if t < L0: aitch(c, (0, 0, z + .95 - duck * .62 + .10 * sn(t * 2.1)), 2.15, look=look(t, (.10, (-.8, .1)), (.40, (-.8, .1)), (.58, (.8, .1)), (.88, (.8, .1)), (1.06, (0, -.8))), wide=1 + .10 * bump(t, .5, .3), brow=1., browz=.25 * bump(t, .45, .5) - .3 * duck, mouth=.2, leg=0, lid=blink(t, .5, .97), sq=1 - .16 * duck)
    envelope(c, (0, 0, z), s, 1 - rec, inside, open_=1 - ease((t - T_[3] - .18) / .3))
    if t >= L0:                                                                          # the H leaps to the head of its line
        p, u, age = leap(t, L0, (0, 0, 3.4), (HX, 0, Z1), h=.9); aitch(c, p, lerp(2.15, 1.25, ease(u)), look=look(t, (a0 + .25, (.8, -.1)), (a0 + .70, (.8, -.3)), (a0 + .92, (-.0, -.9))), brow=1., mouth=lerp(.1, .95, ease((t - a0 - .3) / .4)), leg=0, sq=(1 + .25 * sn(pi * u)) * thud(age), bow=.95 * nod(0), lid=max(.5 * nod(0), blink(t, a0 + 1.70)))
    def f(w, n, l, r):
        a = T_[w] - .13 + .026 * (n - W0[w]) + (.05 if w == 0 else 0)
        if t < a: return None
        x = l['x'] + l['adv'] / 2; T, Zr = ((ROW1, Z1), (ROW2, Z2))[r]; p, u, age = leap(t, a, (T.w / 2 - x, 0, 3.1 * s + z - .6 - Zr), (0, 0, 0), h=.7); return dict(d=p, k=lerp(.3, 1, out(u, 2)), sq=(1 + .2 * sn(pi * u)) * thud(age, .2), bend=.95 * nod(n if r == 0 else n - 8), piv=(x, 0.))
    polite(c, f)
# ================================================================ 2  you feel bad for asking: the sender hides the real question behind his back
def ground(c, z, x0=-4.7, x1=4.7, p=1., w=9, seed=33): c.path([(x0, .05, z), (x1, .05, z)], WH, w, p, seed=seed)
def letter(c, pos, s=.5, R=None, seed=0): c.icon('envelope', pos, s, WH, 13, 1., R, seed=seed)
def desk(c, x, z, s=1., p=1.):
    q = c.px([(x - 1.15 * s, -.2, z + 1.35 * s), (x + 1.35 * s, -.2, z + 1.35 * s), (x + 1.35 * s, -.2, z), (x - 1.15 * s, -.2, z)]); p > .6 and c.fill(q); c.pen([q[3], q[0]], WH, 14, cl(p * 3), seed=61); c.pen([q[0] + (-40, 0), q[1] + (40, 0)], WH, 17, cl(p * 3 - 1), seed=62); c.pen([q[1], q[2]], WH, 14, cl(p * 3 - 2), seed=63)
def handset(c, p, a=0., s=1., col=WH, flip=-1):
    """a phone receiver as one fat curve with two ends"""
    R2 = lambda P: np.c_[np.asarray(P)[:, 0] * cs(a) - np.asarray(P)[:, 1] * sn(a), np.zeros(len(P)), np.asarray(P)[:, 0] * sn(a) + np.asarray(P)[:, 1] * cs(a)] * s + np.asarray(p, float); u = np.linspace(-1, 1, 14); c.path(R2(np.c_[-flip * .16 * (1 - u * u), u * .42]), col, 24 * s, seed=80); [c.path(R2([(flip * .02, k * .40), (flip * .17, k * .40)]), col, 34 * s, seed=81) for k in (-1, 1)]
@scene(A('You just') - .02, A("That's why you") - .02)
def s02_hides_the_question(c, T):
    bad, some, qu, need, do, bad2, ask_ = A('bad'), A('someone'), A('question'), A('needs'), A('to do'), A('bad', 1), A('asking.'); z0 = 2.55; s = 1.28
    ground(c, z0)
    sag = keys(T, (bad - .35, .06), (bad - .12, -.06), (bad + .45, .74), (some - .25, .74), (some + .05, -.04), (qu + .3, .04), (do + .2, .02), (bad2 - .1, .10), (bad2 + .5, .80), (ask_ + .3, .92)); droop = max(0., sag) / .8
    turn = ease((T - qu - .12) / .22) * (1 - ease((T - qu - .75) / .25)); own = pop(T, some - .22, .42, .22)
    # the question: pops up behind him, wants to go over there, is held back, and shrinks when he is ashamed of it
    kq, sq = pop(T, qu - .06, .40, .34); shy = ease((T - bad2 + .1) / .6) * .42 + ease((T - ask_ + .28) / .42) * .36; hopz = bump(T, need - .02, .34, .7) + bump(T, need + .38, .34, .5); esc, grab = A('or you need') + .10, A('something') + .10; u1, u2 = cl((T - esc) / .48), ease((T - grab) / .50); over = u1 * u1 * (3 - 2 * u1) * (1 - u2); want = bump(T, esc + .46, .62); xq = lerp(-3.78, .72, over) + .95 * ease((T - ask_ + .28) / .42); fly = 4 * 2.5 * u1 * (1 - u1)
    def q_(): kq > 0 and question(c, (xq, .3, z0 + .02 + hopz + fly + .16 * abs(sn(T * 21)) * (0 < u2 < 1)), 2.75 * kq * (1 - shy), lean=.20 * want - .08 * turn + .24 * sn(pi * u2), sq=sq * (1 + .16 * sn(pi * u1)) * thud(T - esc - .48, .20) * (1 - .10 * bump(T, need - .16, .2) - .16 * bump(T, esc - .18, .22)), bow=.55 * max(0, shy - .1))
    q_()
    away = ease((T - esc - .12) / .22) * (1 - ease((T - grab - .34) / .26)); lunge = ease((T - grab + .26) / .24) * (1 - ease((T - grab - .06) / .42)); xs = -1.95 + .62 * lunge; hold_ = np.array((.62 - .10 * droop, 1.42 - .55 * droop)); guard = max(ease((T - qu - .2) / .25) - ease((T - ask_ + .3) / .3), 0.); back = np.array((-.62, 1.30)); h2 = np.array((.55, 1.38 - .5 * droop)) * (1 - guard) + back * guard; h2 = h2 * (1 - away) + np.array((1.02 + .10 * lunge, 1.62)) * away
    blush = ease((T - ask_ + .1) / .3)
    P = doll(c, (xs, 0, z0), s, 1, spine=sag + .34 * lunge, tilt=.35 * droop - .35 * turn - .25 * bump(T, esc + .02, .5), crouch=.12 * droop + .05 * blush, feet=((-.24 - .42 * lunge, 0), (.24 + .10 * lunge, 0)), hands=(h2, hold_ * (1 - away) + np.array((-.30, 1.02)) * away), look=(lerp(.7, -1.1, turn) * (1 - .5 * droop), -.9 * droop + .1 + .8 * bump(T, esc + .05, .5)), brow=1. if T > bad - .1 else .3, hair=2, mouth=-.6 * droop - .1, lid=max(blink(T, bad + 1.1, qu - .28, need + .95), .9 * ease((T - bad2 - .55) / .2) * (1 - ease((T - ask_ + .5) / .2))))
    letter(c, P['hands'][1] + np.array((.30 * (1 - away), -.08, .12 - .22 * away)), .80, rot(roll=.25 * droop - .5 * away), seed=5)
    # the busy owner
    if own[0] > 0:
        rise = own[0]; zz = z0 - 1.5 * (1 - rise); bob = .02 * sn(T * 5.2); n = ease((T - esc - .44) / .12) * (1 - ease((T - grab - .42) / .25))
        O = doll(c, (3.05, .1, zz), s * (.6 + .4 * rise), -1, spine=.10 + bob, tilt=.12 * sn(T * 1.7), hands=((-.52, 2.28), (.95, 1.12 + .10 * abs(sn(T * 6.)) * (1 - n))), look=(.9 * n, -.5 + .45 * n), brow=lerp(-.7, .35, n), tie=True, hair=1, sit=True, elbow=(1, 1))
        handset(c, O['hands'][0] + np.array((-.02, -.02, .10)), -.12, .95)
        desk(c, 3.0, z0, 1.15, seg(T, some - .85, 1.05)); c.path([(1.75, -.25, z0 + 1.60), (2.35, -.25, z0 + 1.60)], WH, 12, own[0], seed=90); c.path([(1.80, -.25, z0 + 1.70), (2.30, -.25, z0 + 1.70)], WH, 12, own[0], seed=91); c.path([(1.74, -.25, z0 + 1.80), (2.33, -.25, z0 + 1.80)], WH, 12, own[0], seed=92)
cam(0, 1., d=0); cam(cut(A('why', 0) - .02), vert.S0, d=0); cam(cut(A('You just') - .02), 1., d=0); cam(cut(A("That's why you") - .02), vert.S0, d=0)
# ================================================================ 3  the greeting pads itself until it goes all the way round him
P0 = np.linspace(-pi, pi, 721)
def ring(k=1.):
    """a tilted hoop round him: over and behind his head at the top, across his chest and in front at the bottom"""
    q = np.cos(P0); return ti.Path(np.c_[5.5 * k * np.sin(P0), 3.1 * q, -.3 + 5.5 * np.where(q > 0, k, 1) * q])
RP = ring(); TOP = RP.len / 2; RT = Text("HI, HOW ARE YOU? HOW IS YOUR WEEKEND? HOPE YOU'VE BEEN WELL", 1.); RT = Text(RT.text, (RP.len - .5) / RT.w); W3 = [RT.span(j) for j in range(len(RT.words))]
def mid(a, b): return (W3[a][0] + W3[b][1]) / 2
HI_, HOW1, HOW2, LAST = A('hi,'), A('how are'), A('how is'), A('all that'); FGT = A('Forget'); HIT = FGT - .05
def run(T):
    if LAST - .26 < T < FGT + .08: x = (T - LAST + .26) / (FGT - LAST + .34); return lerp(mid(4, 7) + .4, RP.len + .42, x * x * (3 - 2 * x))     # one steady pull, no whip
    return keys(T, (HI_ - .60, -6.6), (HI_ + .10, mid(0, 0) - .3), (HOW1 - .24, mid(0, 0) + .1), (HOW1 + .24, mid(1, 3)), (HOW2 - .30, mid(1, 3) + .35), (HOW2 + .36, mid(4, 7)), (LAST - .26, mid(4, 7) + .4), (LAST, mid(4, 7) + .4), (FGT, RP.len + .42), (FGT + 3, RP.len + .42))
@scene(HI_ - .62, A('This is 80') - .02, cin=False, fine=3)
def s03_wrapped_round_him(c, T):
    hoop(c, T, 'back'); ti.front_blur(c, lambda t: hoop(c, t, 'front'), 14 if abs(run(T + .02) - run(T - .02)) > .05 or T > HIT else 1)
def hoop(c, T, side):
    m = run(T); tight = 1 - .07 * ease((T - LAST) / .8) - .02 * bump(T, FGT - .1, .3); P = ring(tight); K_ = P.len / RP.len; cen = np.array((0, 0, -.3)); s0 = TOP - m; hitx = np.array((-3.6, -6.2)); lim = TOP + RP.len * .26
    def place(l, dy=0.):
        u = (s0 + l['x'] + l['adv'] / 2); 
        if u > lim: return None                                 # it comes in over his shoulder, not all at once
        return np.mod(u, RP.len) * K_
    f_ = ti.onpath(P, 0., up=lambda X, t_: (X - cen) * (1, .35, 1), loop=True)
    if 1:
        def shape(l):
            u = place(l)
            if u is None: return None
            X, _ = P.at(np.array([u])); X = X[0]; fr = X[1] < 0
            if fr != (side == 'front'): return None
            dist = math.hypot(X[0] - hitx[0], X[2] - hitx[1]); age = T - HIT - .013 * dist; g = np.random.default_rng(l['i'] + 5).uniform(-1, 1, 3)
            return u, max(0., age), g, X
        def g(P2, l):
            u, age, r, X = shape(l); lx = dict(l); q = f_(P2 + (u - l['x'] - l['adv'] / 2, 0), dict(l, x=u - l['adv'] / 2))
            if age > 0: mm = q.mean(0); q = (q - mm) @ rot(roll=r[0] * 3.4 * age, pitch=r[1] * 2 * age).T + mm + np.array((r[2] * 1.6 * age + (1.6 * age if side == 'front' else 0), 0, 1.6 * age - 19. * age * age))
            else: q = q + (0, 0, .05 * sn(T * 5 + l['x'] * .8))
            return q
        def only(l): return None if l['i'] == 0 or shape(l) is None else {}
        RT.draw(c, shape=g, f=only, seed=300)
    # the H leads; when everything behind it has gone it hangs there a moment, then notices
    l = RT.L[0]; u = place(l)
    if u is not None:
        X, t_ = P.at(np.array([u])); X, t_ = X[0], t_[0]; U = X - cen; a = math.atan2(U[0], U[2]); fall = max(0., T - HIT - .44); hang = ease((T - HIT - .08) / .14); L = look(T, (HI_ + .1, (.2, -.9)), (HI_ + .6, (-.3, -.9)), (HOW1, (.9, .2)), (LAST, (.9, 0)), (LAST + .5, (0, -.9)), (HIT + .04, (0, -.9)), (HIT + .14, (.9, -.5)), (HIT + .26, (.9, -.5)), (HIT + .36, (0, 0)))
        if (X[1] < 0) == (side == 'front'): aitch(c, X + (0, 0, -26 * fall * fall), RT.size, look=L, brow=1. - .2 * hang, browz=hang, wide=1 + .28 * hang, mouth=lerp(.8, -.7, hang), leg=0, R=rot(roll=a), lid=blink(T, HI_ + .5, HOW1 - .15), sq=1 + .5 * min(1, fall * 5))
cam(HI_ - 1.0, 1., d=.8); cam(cut(A("This is 80") - .02), .84, d=0)
# ================================================================ 4  80, 90 per cent of the corporate world: ten rows of ceiling, nine of them say the same thing
_CEIL = {}
def ceiling(): return _CEIL.setdefault('s', ti.Surface('ceiling_r', (620, -150), (1700, -150)))
CW = Text("HOPE YOU'VE BEEN WELL", .62, -.03); EIGHT, NINE, OFW, PEOP = A('80'), A('90'), A('corporate'), A('Most people', 1); CWQ = Text('?', 1.80)
def row(i): """row 0 is the far one, row 8 the last polite one: where its baseline runs on the ceiling. the tenth, right above us, is left for the question"""; return -5.12 + .77 * i if i < 9 else 1.86
@scene(A('This is 80') - .02, PEOP + .10, cout=False)
def s04_the_whole_ceiling(c, T):
    S = ceiling(); t0 = A('This is 80') - .02; x = -.62; c.orbit(yaw=lerp(-.16, .16, ease((T - t0 + .6) / 3.8))); ASKS = NINE + .40; quiet = ease((T - ASKS) / .4); wd = CW.w * 1.13
    for i in range(10):
        a = lerp(t0 - .15, EIGHT - .1, (i / 7) ** .8) if i < 8 else NINE - .12; p = ease((T - a) / (.75 if i < 8 else .55)) if i < 9 else 0.
        S.line(c, [(x - .1 + u, row(i) - .13) for u in np.linspace(0, wd + .2, 14)], mix(CARD, WH, .38 + (.3 * quiet if i == 9 else 0)), .028, ease((T - t0 + .15 - .02 * i) / .4), seed=i)
        if p > 0: S.text(c, CW, x, row(i), p, mix(WH, CARD, .66 * quiet), seed=100 + i * 40, squeeze=1.13)
    q = ease((T - ASKS) / .42); b = 1 + .10 * bump(T, OFW + .16, .5)                       # nine rows say it; one asks
    if q > 0: S.text(c, CWQ, x + wd / 2 - CWQ.w / 2, row(9), q, GRN, seed=700, wk=b); c.glow((0, 1., 6.2), 3.4, GRN, .30 * q * b)
# ================================================================ 5  nobody wants to step on people's toes
Z5 = 2.25; TW = (1.22, .80, .72, .64, .56); TH = (1.12, 1.0, .93, .84, .72)
TOES = [(sg * (.22 + sum(TW[:i]) + TW[i] / 2), TW[i], TH[i]) for sg in (-1, 1) for i in range(5)]                      # big toes in the middle
def on_toe(x):
    """how high a foot stands on the row of toes at x (a foot is wide: it never drops into the gap between two)"""
    return max(_toe(x + k) - .9 * k * k for k in (-.3, -.2, -.1, 0, .1, .2, .3))
def _toe(x): return max([0.] + [h * max(0., 1 - (abs(x - m) / (w / 2)) ** 2.6) ** .45 for m, w, h in TOES if abs(x - m) < w / 2])
def toes(c, curl=0., dz=0., wave=lambda i: 0.):
    """a giant in suit trousers without his shoes: legs, cuffs, feet, ten toes. curl = the big left toe pulls back in pain. wave(i) = toe i lifts (0 big .. 4 small)"""
    zz = Z5 + dz; hi, lo = mix(CARD, WH, .86), mix(CARD, WH, .40)
    for sg in (-1, 1):
        X = lambda a, z, y=.4: np.array((sg * a, y, zz + z)); f = c.px([X(1.10, 2.35), X(.72, 1.75), X(.36, 1.15), X(.24, .5), X(4.10, .4), X(4.06, .95), X(3.70, 1.6), X(3.22, 2.3)]); c.fill(f); c.pen(f[:4], hi, 13, seed=61 + sg); c.pen(f[4:], hi, 13, seed=64 + sg)          # the foot itself, from the trouser leg down to the toes
        q = c.px([X(.62, 2.02), X(3.70, 1.94), X(3.52, 9.), X(.80, 9.)]); c.fill(q); [c.pen(q[k], hi, 14, seed=1 + 3 * k[0] + sg) for k in ([3, 0], [1, 2])]; v = np.linspace(0, 1, 11)[:, None]; b = q[0] * (1 - v) + q[1] * v + np.c_[np.zeros(11), 4 * 20 * (v * (1 - v))[:, 0]]; c.pen(b, hi, 15, seed=17 + sg); c.pen(b - (0, 92), hi, 11, seed=20 + sg); m = (q[0] + q[1]) / 2 + (0, 18); c.pen([m - (0, 96), (q[2] + q[3]) / 2], lo, 9, seed=23 + sg)       # turn-up and crease
    for i, (m, w, h) in enumerate(TOES):
        k = curl if i == 0 else curl * .35 if i < 5 else 0.; u = np.linspace(pi, 0, 17); r = w / 2 * .97; hh = h * (1 + .16 * k + .24 * wave(i % 5)); P = np.c_[m + r * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .62, np.full(17, .02 * i), zz + hh * np.abs(np.sin(u)) ** .62]; P[:, 0] += k * .10 * np.sin((P[:, 2] - zz) * 2) * (1 if i % 2 else -1); q = c.px(P); cc = mix(WH, RED, min(1, k) if i == 0 else 0); c.fill(q); c.pen(q, cc, 15, seed=30 + i); n = np.c_[m + r * .56 * np.cos(np.linspace(pi, 2 * pi, 9)), np.full(9, -.05), zz + hh * (.74 + .20 * np.sin(np.linspace(pi, 2 * pi, 9)))]; c.path(np.r_[n, n[:1]], mix(CARD, cc, .75), 8, seed=40 + i)
STEP, TOE = A('step'), A('toes.'); SNK = [PEOP + 1.06 + .37 * i for i in range(3)]; STR = .66; LANDS = PEOP + .46
def sneak(T, lag=0.): """how far they have crept: move, hold, move"""; return 6.45 * ease((T - PEOP - .24 - lag) / .86) + STR * sum(ease((T - a - lag) / .30) for a in SNK)
AFR = A("I'm afraid"); CLOSE = cut(A("I'm afraid"))
@scene(PEOP - .20, CLOSE, cin=False, fine=2)
def s05_on_tiptoe(c, T):
    hit = TOE + .02; ow = T - hit; curl = 0. if ow < 0 else ease(ow / .10) * (1 + .35 * math.exp(-5 * ow) * cs(30 * ow)) * (1 - .55 * ease((ow - .5) / .5)); u = cl((T - PEOP + .18) / .64); toes(c, curl, 7.6 * (1 - u ** 1.7), lambda i: bump(T, LANDS + .06 + .055 * i, .30)); ground(c, Z5, -4.7, 4.7, ease((T - PEOP - .15) / .3), 11); c.shock((0, 0, Z5), T - LANDS, .55)
    s = 1.42; lg = .46; X0 = 7.25; gap = (0, 1.02, 1.93, 2.76); wob = ease((T - STEP + .5) / .4) * (ow < 0)
    ti.rimmed(lambda: creep(c, T, ow, hit, s, lg, X0, gap, wob))
def creep(c, T, ow, hit, s, lg, X0, gap, wob):
    for i in (3, 2, 1, 0):
        lag = .055 * i; D = sneak(T, lag); x = X0 + gap[i] * s * (1 - .16 * bump(T, SNK[2] + .30 + .05 * i, .5) - .10 * ease(ow / .12)) - D; mv = sum(bump(T, a + lag, .34) for a in SNK); F_ = []
        for j, off in ((0, 0.), (1, .5)):
            fx, fz = gait(D, STR, off + .25 * i, st=.55, lift=.26); wx = x - fx; g = on_toe(wx) - (.0 if j else 0)
            F_.append([-fx / s, (g + fz) / s])
        up = float(np.mean([on_toe(x + k) for k in (-.5, -.25, 0, .25, .5)])); base = up / s
        if i == 0 and T > SNK[2] + .30:                                              # the last step: his foot hangs over the big toe, and comes down
            u = ease((T - SNK[2] - .30) / .35); dn = ease((T - TOE + .16) / .18) ** 2; ty = lerp(1.66 + .05 * sn(T * 23) * wob, TH[0] * (1 + .02), dn); F_[0] = [lerp(F_[0][0], (TOES[0][0] - x) / s, u), lerp(F_[0][1], ty / s, u)]
        shock = max(0., 1 - ow / .5) if ow > 0 else 0.; fear = ease((T - AFR + .02) / .15); hop = .55 * sn(pi * cl((ow - .05 - .04 * i) / .36)) if ow > 0 else 0.
        sq = 1 + .10 * mv - .09 * sum(bump(T, a + .30 + lag, .22) for a in SNK) + .22 * min(1, hop * 3) * shock; p = (x, -.3 - .02 * i, Z5); lift = base + .02 + hop
        F_ = [[a, b + hop * .8] for a, b in F_]
        if i: ti.walker(c, 'HOPE'[i], p, s, F_, leg=lg + lift - .10, sq=sq, bow=.12 * mv, d=-1, toe=True, seed=200 + 20 * i, lean=.06 * sn(T * 20 + i) * wob + .03 * sn(T * 43 + i * 2) * fear)
        else: aitch(c, p, s, d=-1, feet=F_, leg=lg + lift - .10, sq=sq, bow=.14 * mv, toe=True, look=look(T, (PEOP, (-.6, -.7)), (STEP, (-.6, -.7)), (STEP + .25, (-.5, -1)), (hit - .02, (-.5, -1)), (hit + .12, (0, -.1)), (AFR + .10, (0, -.1)), (AFR + .28, (-.3, -1))), brow=1., browz=.9 * ease(ow / .1), wide=1 + .28 * ease(ow / .1), mouth=lerp(-.3, -.9, ease(ow / .1)), lid=blink(T, PEOP + 1.25, AFR + .12, AFR + .62), hands=[(-.95, lg + lift + .55 + .10 * sn(T * 19) * wob), (1.02, lg + lift + .60 - .10 * sn(T * 19) * wob)] , arms=.7, lean=.05 * sn(T * 19) * wob + .03 * sn(T * 44) * fear)
cam(PEOP + .06, 1., d=.6); cam(CLOSE, vert.S0, d=0)
# ================================================================ 6  don't waste your time with that stuff: struck out word by word, then the same ink says it straight
DW, LIT = A("don't waste"), A('this is how') - .04; ST = [A('waste') - .05, A('time') - .06, A('that', after=A('time')) - .10, A('stuff.', after=A('time')) + .03]; SD = (.22, .21, .24, .24)
def box(w):
    """left and right edge and strike height of word w in its row"""
    T, z = ((ROW1, Z1), (ROW2, Z2))[w // 2]; a, b = T.span(w % 2); a = T.words[0][1]['x'] if w == 0 else a; return a - T.w / 2, b - T.w / 2, z + .56
ORDER = (2, 3, 1, 0); JA = Text('JUST ASK.', 1.62); ZJ = 2.42; UNR = ST[3] + SD[3] + .07; ASKED = A('ask.', after=33) + .50
_TH = {}
def threads():
    if not _TH: _TH['a'] = ti.Thread.join(ti.Thread(ROW1, (0, 0, Z1), skip=(0,)), ti.Thread(ROW2, (0, 0, Z2))); _TH['b'] = ti.Thread(JA, (0, 0, ZJ))
    return _TH['a'], _TH['b']
@scene(DW, LIT, fine=3)
def s06_struck_out(c, T):
    a_, b_ = threads(); prog = lambda T: (lambda x: .35 * x + .65 * x * x * (3 - 2 * x))(cl((T - UNR) / (ASKED - UNR))); u = prog(T)
    # the hand: one unbroken movement through all four strikes, looping back between them; the red follows its nib
    QS = [strike_pts(*box(w), i) for i, w in enumerate(ORDER)]; KP = [(cut(DW) - .10, (6.2, -.02, 6.6), (-6, 0, 0))]
    for q, a, d in zip(QS, ST, SD): v = (q[-1] - q[0]) / d * .95; KP += [(a, q[0], v), (a + d, q[-1], v)]
    nib = ti.through(T, KP + [(UNR, b_.q[0], (0, 0, -3.))]); sp = [0. if T <= a else 1. if T >= a + d else cl((nib[0] - q[0, 0]) / (q[-1, 0] - q[0, 0])) for q, a, d in zip(QS, ST, SD)]
    flinch = {w: bump(T, ST[i] + SD[i] * .4, .42) for i, w in enumerate(ORDER)}
    if u <= 0: polite(c, lambda w, n, l, r: dict(sq=1 - .20 * flinch[w], bend=.10 * flinch[w]))
    ends = ti.rewrite(c, a_, b_, u, WH, WH, sag=.9, t=T, bow=(-.6, -.5, -.6), thin=.085) if u > 0 else None
    # the red lines: crossed on the word he stresses, then they let go
    for i, q in enumerate(QS):
        p = sp[i]; go = ease((T - UNR + .06 - .05 * (3 - i)) / .30)
        if p > 0 and go < 1: stroke(c, c.px(q), Z * .15 * (1.08 - .3 * np.linspace(0, 1, 26)), RED, p, go, seed=500 + i)
    if u > 0: nib = np.mean([b_.at(b_.len * prog(T + d)) for d in np.linspace(-.09, .09, 9)], 0)          # the hand is steadier than the ink
    land = ASKED + .10; pz, pu, page = leap(T, land - .34, (HX, 0, Z1), (0, -.1, ZJ + JA.size * 1.02), .34, .55); up = ease((T - land + .30) / .3)
    air = ti.pop(T, land, .3)[1]; staff = ease((T - ASKED - .06) / .40); hp = np.array((1.42, -.1, ZJ + JA.size + .05)); nb = nib * (1 - staff) + hp * staff + np.array((0, 0, 1.1 * sn(pi * staff)))
    hover = .24 * (1 - ease((T - UNR + .08) / .1)) * math.prod(1 - ease((T - a + .07) / .07) * (1 - ease((T - a - d) / .07)) for a, d in zip(ST, SD))
    scared = ease((T - DW) / .3) * (1 - up); fear = bump(T, ST[3] + .02, .55)
    lk = np.array(nb) - np.array((HX, 0, Z1 + 1.2)); lk = lk / (np.linalg.norm(lk) + 1e-6); L = (lerp(lk[0], 0, up), lerp(lk[2] * .9 - .1, -.05, up))
    aitch(c, pz if pu > 0 else (HX, 0, Z1), lerp(1.25, 1.55, ease(pu)), look=L, brow=lerp(1, -.45, up), browz=.5 * fear, wide=1 + .18 * fear + .05 * scared, mouth=lerp(-.55, .55, up), leg=.42 * up, sq=(1 - .30 * fear) * (1 + .22 * sn(pi * pu)) * thud(page, .22), lean=-.22 * fear, hands=[(-.62, .95, ease((staff - .55) / .4)), (.78, 1.12, ease((staff - .55) / .4))], lid=blink(T, ASKED + .62))
    marker(c, nb, lerp(.75, .06, staff), .92, RED, lift=hover * (1 - staff))
def strike_pts(x0, x1, z, i): u = np.linspace(0, 1, 26); g = np.random.default_rng(i + 3).uniform(-.08, .08, 2); return np.c_[x0 - .14 + u * (x1 - x0 + .30), np.full(26, -.02), z + g[0] * (1 - u) + g[1] * u + .035 * np.sin(u * 7 + i)][::-1 if i >= 2 else 1]
cam(cut(DW), 1., d=0); cam(LIT, vert.S0, d=0)
# ================================================================ 7  the call: HI jumps out of his real hand, the line tries John, Jimmy, Jill, and one of them it is
HI2, AMI, JOHN, JIMMY, JILL, WHO = A('hi, this is'), A('am i speaking'), A('john,'), A('jimmy,'), A('jill,'), A('whoever'); YEAH, GREAT, LOOK_ = A('yeah,'), A('great,'), A('look,'); Z7 = 2.55; S7 = 1.34
def owner(c, x, z, s, T, ear=True, d=-1, nod=0., look_=(.3, 0), brow=0., mouth=None, hand2=(.80, 1.10), spine=.06, lid=0.):
    O = doll(c, (x, .1, z), s, d, spine=spine + nod * .22, tilt=.10 * sn(T * 1.9) + nod * .30, hands=('ear' if ear else (-.42, 1.05), hand2), look=look_, brow=brow, tie=True, hair=1, elbow=(1, -1), mouth=mouth, lid=lid)
    if ear: handset(c, O['hands'][0] + np.array((.02 * d, -.02, .10)), (.12 - O['turn']) * d, .95, flip=d)
    return O
CAST = [(-.55, dict(tash=True)), (1.78, dict(hair=1, tie=True)), (4.05, dict(hair=3))]                 # John, Jimmy (our busy owner), Jill
FOOT = [x + .60 * S7 for x, _ in CAST]                                                               # where each one's own cord meets the line on the floor
def comes_up(T, a, d=.42): """out of the floor: gathers way, a little too high, sits down"""; x = cl((T - a) / d); return ease(x * 1.3) + .06 * sn(pi * cl((x - .56) / .44))
def caller(c, k, z, T, rise=1., lift=1., nod=0., tilt=0., look_=(0, 0), brow=0., mouth=None, hand2=(.30, .98), lid=0., s=S7, x=None, phone=True):
    """one of the three, up out of the floor with a phone. rise 0..1 comes up, lift 0..1 brings the phone to the ear"""
    x = CAST[k][0] if x is None else x; O = doll(c, (x, .1, z - 3.35 * s * (1 - rise)), s, -1, spine=.04 + nod * .22, tilt=tilt + nod * .30, hands=(('ear' if lift >= 1 else (-.54 - .16 * sn(pi * lift), lerp(1.20, 2.28, lift))) if phone else (-.30, .98), hand2), look=look_, brow=brow, mouth=mouth, elbow=(1, -1), lid=lid, **CAST[k][1])
    if phone:
        h = O['hands'][0] + np.array((-.02, -.02, .10)); handset(c, h, O['turn'] - .12 if lift >= 1 else -.12 - .9 * (1 - lift), .92, flip=-1); a = h + (.02, .06, -.38)
        if a[2] > z + .3: l = a[2] - z; ti.wire(c, [a, a + (.10, 0, -.35 * l), (x + .60 * s, .06, z)], coil=(.16 * l, .88 * l), n=max(2, round(3.2 * l)), r=.10, w=9, seed=85 + 3 * k)
    return O
def phone_line(c, T, x, q=1., ring=0., pulse=()):
    """from his real thumb, curly up the left side, then along the floor to x. q 0..1 = how much of the way up is there. pulse = [(-1..0 on the way up, else x on the floor, colour)]"""
    h = ti.finger(T, 4); h = np.array((-4.4, .2, -2.4)) if h is None else h + (.05, .2, -.08); a = np.linspace(pi, pi / 2, 9); U = [h, h + (-.10, 0, .5), (min(-4.86, h[0]), .2, -.5), (-4.95, .2, 1.9), *[(-4.40 + .55 * cs(b), .2, Z7 - .55 + .55 * sn(b)) for b in a]]; up = float(np.linalg.norm(np.diff(np.array(U, float), axis=0), axis=1).sum()); fx = np.linspace(-4.38, 5.3, 90); fl = np.c_[fx, np.full(90, .2), Z7 + ring * .085 * np.sin(fx * 11 - T * 75) * np.exp(-((fx - x) / 1.1) ** 2) * (fx < x)]
    pos = lambda v: up * (1 + v) if v < 0 else up + max(0., v + 4.40); return ti.wire(c, np.r_[np.array(U, float), fl], up * q if q < 1 else up + x + 4.40, coil=(1.15, up - .75), n=9, r=.19, w=13, pulse=[(up * (1 + v) if on else up + v + 4.40, k) for v, on, k in pulse])
@scene(HI2, LOOK_ - .11, fine=2)
def s07_the_call(c, T):
    x0 = -1.35; x = keys(T, (HI2 + .24, -4.40), (HI2 + 1.15, -2.55), (AMI, -2.45), (AMI + .80, x0), (JOHN - .26, x0), (JOHN - .02, FOOT[0]), (JIMMY - .26, FOOT[0]), (JIMMY - .02, FOOT[1]), (JILL - .26, FOOT[1]), (JILL - .02, FOOT[2]), (WHO + .42, FOOT[2]), (WHO + .66, FOOT[1])); q = ease((T - HI2 + .06) / .34); ring = bump(T, AMI + .46, .34) + bump(T, AMI + .92, .34)
    # what is said runs along the line: white from the owner, green from him
    def run_(a, d, k, back_=False): v = cl((T - a) / d); v = 1 - v if back_ else v; L = 5.6 + FOOT[1] + 4.40; w = v * L; return (w / 5.6 - 1, True, k) if w < 5.6 else (w - 5.6 - 4.40, False, k)
    PU = [run_(a, d, k, b) for a, d, k, b in ((YEAH + .02, .42, WH, True), (A('it is') + .02, .42, WH, True), (GREAT - .02, .5, GRN, False), (A('fantastic.') - .05, .5, GRN, False)) if 0 < T - a < d]
    names = (JOHN, JIMMY, JILL); drop = WHO + .34; n = bump(T, YEAH + .02, .36) + bump(T, A('it is') + .02, .40) + .5 * bump(T, GREAT + .30, .4); talk = float(YEAH < T < YEAH + .80)
    with flow.only_above(c, Z7, .1):
        for k in (0, 1, 2):
            a = names[k] - .16
            if T < a: continue
            up = comes_up(T, a); lift = ease((T - a - .24) / .22); gone = 0. if k == 1 else cl((T - drop - .05 * k) / .30) ** 2; bl = blink(T, a + .62, WHO + .14 + .07 * k)
            if gone >= 1: continue
            others = keys(T, (a + .30, .0), (JIMMY + .06, 0.), (JIMMY + .22, -1. if k < 1 else 0.), (JILL + .06, -1. if k < 1 else 0.), (JILL + .22, -1. if k < 2 else 0.), (WHO + .02, -1. if k < 2 else 0.), (WHO + .16, .95)) if k < 2 else keys(T, (JILL + .30, 0.), (WHO + .02, 0.), (WHO + .16, .95))
            if k == 1: caller(c, k, Z7, T, up, lift, nod=n, look_=(others, -.1 - .1 * n), brow=lerp(-.55, .35, ease((T - GREAT) / .25)), mouth=.5 * sn(T * 24) if talk else lerp(-.35, .8, ease((T - GREAT + .05) / .3)), hand2=(lerp(.30, .82, ease((T - YEAH) / .25)), lerp(.98, 1.25, ease((T - YEAH) / .25))), lid=bl)
            else: caller(c, k, Z7, T, up * (1 - gone), lift, look_=(others, .1), brow=.2 + .8 * ease((T - drop + .16) / .12), mouth=lerp(.1, -.7, ease((T - drop + .16) / .12)), lid=bl)
    phone_line(c, T, x, q, ring, PU)
    if ring > .05: [c.path([np.array((x + .10 + .16 * cs(b), .1, Z7 + .10 + .16 * sn(b))), np.array((x + .10 + (.16 + .30 * ring) * cs(b), .1, Z7 + .10 + (.16 + .30 * ring) * sn(b)))], WH, 12, seed=95 + i) for i, b in enumerate((.35, .95, 1.55))]
    # H, the one who says hi: he speaks with his real voice
    II = Text('I', 1.86); iu = back(seg(T, HI2 + .46, .30), 1.7) * (1 - ease((T - AMI - .06) / .26))
    if iu > .01:
        with flow.only_above(c, Z7 + .03, 0): II.draw(c, (-1.58, 0, Z7 - .02 - 2.2 * (1 - iu)), seed=760, f=lambda l: dict(sq=thud(T - HI2 - .76, .12), bend=.03 * sn(T * 6)))
    p, u, age = leap(T, HI2 - .02, (-4.55, .3, -3.3), (-3.28, 0, Z7), .46, 1.15); joy = [cl((T - a) / .34) for a in (GREAT + .06, A('fantastic.') + .02)]; p = p + (0, 0, sum(.55 * 4 * v * (1 - v) for v in joy)); wave = ease((T - HI2 - .40) / .16) * (1 - ease((T - HI2 - 1.12) / .22)); shrug = ease((T - WHO) / .16) * (1 - ease((T - YEAH + .02) / .16)); yay = ease((T - GREAT + .02) / .16) * (1 - .7 * ease((T - A('fantastic.') - .45) / .3)); call = sum(bump(T, a - .02, .36) for a in names) + .6 * bump(T, AMI + .02, .5)
    L = look(T, (HI2 + .30, (.1, -.7)), (HI2 + 1.05, (.1, -.7)), (HI2 + 1.22, (.8, -.75)), (AMI - .1, (.9, -.6)), (AMI + .1, (.95, .05)), (AMI + .42, (.8, -.6)), (JOHN - .14, (.8, -.6)), (JOHN, (.9, .25)), (JILL, (1., .3)), (WHO, (1., .3)), (WHO + .14, (.15, .95)), (WHO + .38, (.15, .95)), (YEAH, (.95, .25)), (GREAT + .9, (.95, .25)))
    hands = [(-.74, .98, shrug), (1.18, .98, shrug)] if shrug > .02 else [(-.84, 1.78, yay), (1.08, 1.84, yay)] if yay > .02 else [None, (.86 + .17 * sn(T * 19), 1.62, wave)]
    aitch(c, p, lerp(.30, 1.45, out(u, 2)), look=L, brow=lerp(-.25, .4, max(shrug, float(T > YEAH) * .4)), browz=.7 * shrug + .5 * yay, wide=1 + .10 * yay, mouth=lerp(.75, -.25, shrug) if T < YEAH else .85, open_=(.62 * float(flow.voice(T, .02)) if T < YEAH - .05 else 0.) + .5 * yay, dist=None, sq=(1 + .22 * sn(pi * u)) * thud(age, .24) * (1 + .05 * shrug) * math.prod((1 + .12 * sn(pi * v)) * thud(T - a - .34, .14) for v, a in zip(joy, (GREAT + .06, A('fantastic.') + .02))), lean=.10 * call + .03 * ring, lid=max(blink(T, HI2 + 1.12, AMI + .34, JIMMY + .30), .42 * shrug), hands=hands, arms=.62)
# ================================================================ 8  one line becomes the map: the best health network across Australia
AUS = [(113.7, -22.5), (116.8, -20.6), (119.3, -20.0), (121.5, -19.1), (122.3, -17.3), (123.6, -17.4), (124.5, -16.0), (126.9, -13.9), (128.4, -14.9), (129.6, -14.9), (130.6, -12.6), (132.6, -11.5), (135.2, -12.2), (136.8, -12.2), (135.6, -14.8), (138.0, -16.6), (140.2, -17.7), (141.2, -16.2), (141.7, -13.5), (142.5, -10.7), (143.5, -14.0), (145.3, -15.0), (146.0, -18.0), (148.5, -20.2), (150.8, -23.3), (153.1, -25.5), (153.5, -28.5), (152.5, -32.2), (151.2, -34.0), (150.0, -37.3), (147.5, -38.0), (146.3, -39.0), (144.7, -38.2), (143.5, -38.8), (140.8, -38.0), (139.5, -36.0), (138.3, -35.5), (137.9, -33.3), (136.0, -34.8), (135.2, -34.5), (134.0, -32.7), (131.2, -31.5), (128.5, -32.0), (124.0, -33.1), (121.0, -33.9), (118.0, -35.0), (115.1, -34.3), (115.7, -31.8), (114.2, -28.2), (113.4, -25.5), (113.7, -22.5)]
TAS = [(144.7, -40.8), (146.3, -41.1), (148.2, -40.9), (148.3, -42.2), (147.2, -43.6), (146.0, -43.5), (145.2, -42.2), (144.7, -40.8)]
geo = lambda P: np.array([((x - 133.4) * .213, 0, (y + 27.0) * .232 + 4.55) for x, y in P])
SPOT = geo([(117.8, -31.0), (119.0, -22.6), (131.8, -15.2), (133.2, -23.9), (138.8, -32.2), (143.6, -19.4), (144.2, -35.6), (149.4, -32.0), (150.4, -26.2), (142.0, -27.0)]); LINK = [(0, 1), (1, 2), (0, 3), (2, 3), (2, 5), (3, 4), (3, 9), (5, 9), (4, 6), (6, 7), (7, 8), (8, 9), (5, 8), (4, 9), (0, 4)]
WEIN = A("we're in", 0) - .02
@scene(LOOK_ - .11, WEIN)
def s08_health_network(c, T):
    B, N, AU = A('build'), A('networks'), A('australia,'); h = ti.finger(T, 4); h = np.array((-3.4, 0, -2.4)) if h is None else h; co = geo(AUS); c.orbit(yaw=lerp(.10, -.10, ease((T - LOOK_) / 5.5)))
    p = ease((T - LOOK_ + .05) / 1.55); ti.cord(c, h + np.array((.05, .2, -.1)), co[0], [(-4.8, .3, -.6), (-6.0, .3, 2.6)], r=.18, coils=5, w=12, pulse=[((T - A('looking')) / .6, GRN), ((T - A('one of', after=44.5)) / .6, GRN)])
    g = ease((T - AU + .02) / .35); cc = mix(WH, GRN, .55 * g); sm = ti.Path(co); q = c.px(ti._smooth(sm.at(np.linspace(0, sm.len, 260))[0], 2.2)); stroke(c, q, np.full(260, 15.), cc, p, seed=5); c.path(geo(TAS), cc, 14, ease((T - B - .55) / .3), seed=6)
    for i, (a, b) in enumerate(LINK): c.path([SPOT[a], SPOT[b]], GRN, 10 + 4 * bump(T, AU + .02 * i, .5), ease((T - N + .12 - .028 * i) / .32), seed=20 + i)
    for i, P in enumerate(SPOT):
        k, sq = pop(T, B + .22 + .075 * i, .36, .3); r = .27 * k
        if k > 0: a = np.linspace(0, 2 * pi, 22); c.fill(c.px(P + np.c_[np.cos(a) / math.sqrt(sq), np.full(22, -.02), np.sin(a) * sq] * r * 1.25)); c.path([P + (-r, -.03, 0), P + (r, -.03, 0)], WH, 19, seed=50 + i); c.path([P + (0, -.03, -r), P + (0, -.03, r)], WH, 19, seed=70 + i)
cam(cut(HI2), 1., d=0); cam(cut(LOOK_ - .11), .84, d=0); cam(WEIN, vert.S0, d=0)
# ================================================================ 9  clinics such as yours: his real finger points at it
CASH, EST, YOURS, HAVE = A('cash-flowing'), A('established'), A('yours.'), A('have you ever')
@scene(CASH - .16, HAVE - .12)
def s09_such_as_yours(c, T):
    z0 = 2.5; g = ease((T - YOURS + .02) / .25); k, sq = pop(T, CASH - .55, .5, .2); land = bump(T, EST - .02, .34, .05); W_, H_ = 2.05 / math.sqrt(sq * (1 - land)), sq * (1 - land); x0 = 1.75; cc = mix(WH, GRN, g); P = lambda a, b: np.array((x0 + a * W_, .1, z0 + b * H_))
    q = c.px([P(-1, 0), P(-1, 2.5), P(-1.12, 2.5), P(0, 4.1), P(1.12, 2.5), P(1, 2.5), P(1, 0)]); c.fill(q); c.pen(q, cc, 16, seed=1); c.pen([q[2], q[4]], cc, 13, seed=2); c.path([P(0, 2.78), P(0, 3.5)], cc, 24, seed=3); c.path([P(-.18, 3.14), P(.18, 3.14)], cc, 24, seed=4)
    d = c.px([P(-.24, 0), P(-.24, 1.45), P(.24, 1.45), P(.24, 0)]); c.fill(d, (6, 5, 4)); c.pen(d, cc, 13, seed=5)
    for sg in (-1, 1): c.pen(c.px([P(sg * .44, .75), P(sg * .44, 1.6), P(sg * .80, 1.6), P(sg * .80, .75), P(sg * .44, .75)]), cc, 11, seed=7 + sg)
    ground(c, z0, -4.7, 4.7)
    for i in range(6):                                                                    # cash flowing: coins roll in through the door
        u = (T - CASH + .05 - .21 * i) / 1.15
        if 0 < u < 1: x = lerp(5.9, x0, u * (1.6 - .6 * u)); r = .30 * (1 - .35 * ease((u - .8) / .2)); x > x0 + .05 and c.coin((x, -.1, z0 + r + .03), r, .09, rot(roll=-(5.9 - x) / r), seed=60 + i)
    n = ease((T - YOURS - .10) / .22); PT = YOURS - .34; h = ti.finger(min(T, YOURS - .10), 8, soft=1)
    jump = .40 * sn(pi * cl((T - YOURS - .04) / .34)); O = doll(c, (-1.75, 0, z0 + jump), 1.30, 1, spine=.02 - .10 * n, feet=((-.24, 0), (.24, 0)), hands=((lerp(-.42, -.02, n), lerp(1.05, 1.52, n)), (lerp(.40, .16, n), lerp(1.1, 1.56, n))), tie=True, hair=1, look=(lerp(.8, 0, max(n, ease((T - PT - .2) / .2))), lerp(.5, -.6, max(n, ease((T - PT - .2) / .2)))), brow=.5 * n, mouth=lerp(.5, -.2, n), elbow=(1, -1), lid=blink(T, EST + .5))
    off = ease((T - YOURS - .10) / .30)
    if h is not None and T > PT and off < 1:                                                 # a line from his fingertip to the man it is about
        p = ease((T - PT) / .28); b = np.array((-2.35, 0, z0 + 1.6)); m = (h + b) / 2 + np.array((-.9, 0, .2)); X = np.array([bez(h + np.array((0, 0, .25)), m, b, v) for v in np.linspace(0, 1, 30)]); c.path(X, GRN, 15, p, off, seed=80); p > .9 and [c.path([b, b + np.array(v)], GRN, 15, ease((p - .9) / .1), seed=81) for v in ((-.34, 0, -.04), (-.12, 0, -.34))]
# ================================================================ 10  the real question, standing up straight
Q1, Q2, Q3 = Text('HAVE YOU EVER', 1.02), Text('THOUGHT ABOUT', .94), ti.Blocks('SELLING', 1.62, .05); ZQ = (6.05, 4.72, 2.55); IFNO = A("if it's"); NO, YES = A('no', after=IFNO), A('yes,', after=IFNO); QT = [HAVE, A('you ever'), A('ever', after=HAVE), A('thought', after=HAVE), A('about', after=HAVE), A('selling?')]
Z11 = 2.55; HNO = (-2.45, 0, Z11); OH, MORE, HLONG = A('oh,'), A('tell me more'), A('How long')
HQ = (-Q1.w / 2 + .42 * 1.02, 0, ZQ[0]); FOLD = NO - .26; MORE -= .18; BYE = A('bye.'); WALK = A('see', after=NO) + .14
def stand(T, a, d=.30): """a word gets up from lying flat: 0 flat .. 1 upright, a little past it and back"""; u = cl((T - a) / d); return back(u, 1.9) if u < 1 else 1.
TRK, GETY = A('trick-fuck') + .06, A('get a yes'); STAND = A('because', after=HAVE)     # the question stays up while he says why it works; then his face
@scene(IFNO, HLONG)
@scene(HAVE, STAND)
def s10_the_question(c, T):
    dn = lambda i: ease((T - FOLD - .007 * i) / .20) ** 1.3; tilt = lambda a, i: rot(pitch=1.5 * (1 - stand(T, a - .10)) + 1.52 * dn(i))
    thin = lambda th: max(.12, abs(cs(th))) ** .8                                         # a letter seen from its edge is a hairline
    def f(k0, n0):
        def g(l): a = QT[k0 + l['word']]; i = n0 + l['i']; return None if T < a - .10 or dn(i) >= 1 or (k0 == 0 and l['i'] == 0) else dict(R=tilt(a + .012 * l['i'], i), wk=thin(1.5 * (1 - stand(T, a + .012 * l['i'] - .10)) + 1.52 * dn(i)), piv=(l['x'] + l['adv'] / 2, 0.))
        return g
    Q1.draw(c, (0, 0, ZQ[0]), f=f(0, 0), seed=0); Q2.draw(c, (0, 0, ZQ[1]), f=f(3, 4), seed=100)
    xs = -.62; a = QT[5]
    if T > a - .16: Q3.draw(c, (xs, 0, ZQ[2]), rot(yaw=.20 - .16 * ease((T - a) / 1.2)), .75, f=lambda l: None if dn(8 + l['i']) >= 1 or T < a - .16 + .012 * l['i'] else dict(p=.05 + .95 * ease((T - a + .16 - .012 * l['i']) / .18), R=rot(pitch=1.45 * (1 - stand(T, a - .16 + .012 * l['i'], .28)) + 1.5 * dn(8 + l['i'])), wk=(.2 + .8 * ease((T - a + .16 - .012 * l['i']) / .14)) * (1 - .85 * dn(8 + l['i']))), w=13)
    answer(c, T); k, sq = pop(T, a - .02, .38, .35); w = ease((T - FOLD - .05) / .34)
    # the ? goes where the H goes
    go = keys(T, (WALK, 0.), (WALK + .56, 2.05), (BYE + .16, 2.25), (BYE + .56, 5.6)); back_ = ease((T - OH + .10) / .20); dash = seg(T, MORE - .06, .44); hx = HNO[0] - go if T < OH - .2 else lerp(lerp(-7.2, -4.75, back_), -.62, dash * dash * (3 - 2 * dash)); qx = lerp(xs + Q3.w / 2 + .62, HNO[0] + 1.05, w) - go * (1 if T < OH - .2 else 0)
    if T > OH - .2: d2 = seg(T, MORE + .02, .46); qx = lerp(-7.5, -1.95, d2 * d2 * (3 - 2 * d2))
    skid = T - MORE - .38
    if k > 0: question(c, (qx, .12, lerp(ZQ[2], Z11, w) + 1.2 * sn(pi * w) + .10 * abs(sn(go * 3.4)) * (go < 5.5)), lerp(1.95, 1.75, w) * k, sq=sq * (thud(skid - .10, .16) if skid > .1 else 1) * (1 - .12 * bump(T, GETY - .02, .30) - .12 * bump(T, GETY + .32, .30)), lean=-.10 * bump(T, WALK, 1.) + (.16 * bump(T, MORE, .5)))
    u = stand(T, HAVE - .16, .32); p, pu, age = leap(T, FOLD + .02, HQ, HNO, .36, .5); p = np.array((hx, 0, Z11)) if T > WALK - .01 else p; nod = bump(T, NO + .12, .34); away = ease((T - WALK + .02) / .16) * (T < OH - .2); on = T > OH - .2; wave = away * ease((T - BYE + .16) / .15)
    if T < OH - .2: L = look(T, (a + .3, (0, -.15)), (GETY - .12, (0, -.15)), (GETY + .06, (.9, -.7)), (GETY + .55, (.9, -.7)), (GETY + .72, (0, -.15)), (FOLD, (0, -.15)), (FOLD + .24, (.9, .35)), (WALK - .10, (.9, .35)), (WALK + .06, (-.8, 0)), (WALK + .44, (-.8, 0)), (WALK + .60, (.1, -.2)))
    else: L = (.95, .30 - .2 * dash)
    reach = ease((dash - .70) / .3) * on; hands = [None, (.98 + .16 * sn(T * 17), 1.30, wave)] if not on else [(1.02, .62, reach), (1.12, .80, reach)]
    aitch(c, p, lerp(1.02, 1.5, ease(pu)), R=rot(pitch=1.5 * (1 - u)) if u != 1 else None, look=L, brow=lerp(-.35, .15, float(on)), browz=.9 * on * (1 - .4 * dash), wide=1 + .22 * on, mouth=lerp(.35, .85, max(away, float(on), ease((T - TRK + .06) / .12) * (1 - ease((T - TRK - .55) / .3)))), open_=.55 * ease((T - MORE + .05) / .2) * on, leg=.42 * ease(pu), dist=go if go > 0 and T < OH - .2 else (dash * 4.1 if on else None), S=1.0, sq=(1 + .16 * sn(pi * pu)) * thud(age, .2) * (1 - .10 * nod) * (thud(skid, .24) if skid > 0 else 1), eyes=ease((T - HAVE + .06) / .15), wink=ease((T - TRK) / .07) * (1 - ease((T - TRK - .34) / .10)), lid=max(blink(T, GETY - .25, IFNO + .06, MORE + .62), .5 * nod), bow=.32 * nod + (.30 * ease(skid / .15) if skid > 0 else 0), lean=.42 * back_ * (1 - ease(dash * 3)) * on + .16 * sn(pi * dash) - .10 * away, hands=hands, arms=.62)
def answer(c, T):
    """the owner and his two-sided sign"""
    ar = ease((T - NO + .26) / .38)
    if ar <= 0: return
    s = 1.34; x = 2.95 + 4.2 * (1 - ar); x_ = seg(T, NO - .08, .42); up = ease(x_ * 1.35) + .09 * sn(pi * cl((x_ - .62) / .38)); fl = ease((T - YES + .14) / .34); no_ = bump(T, NO + .05, .9) * sn(T * 17) * .16; yes_ = bump(T, YES + .06, .34) + bump(T, YES + .42, .34); ground(c, Z11, lerp(4.7, -4.7, ease((T - NO + .6) / .5)), 4.7)
    owner(c, x, Z11, s, T, d=-1, nod=.55 * yes_ + no_, look_=(.9, 0), brow=lerp(-.7, .3, fl), mouth=lerp(-.6, .8, fl), hand2=(1.02, 1.86 + .05 * yes_), spine=.03); ce = np.array((x - 2.05, -.05, 6.35 + .10 * yes_)); hd = np.array((x - 1.02 * s, -.05, Z11 + 1.86 * s)); foot = hd + (0, 0, -.45)
    if up > 0:
        th = pi * fl; R = rot(yaw=th) @ rot(pitch=1.5 * (1 - up)); fr = math.cos(th) > 0; cc = RED if fr else GRN; gr = min(1., .15 + 1.1 * max(0, up)); w, h = 1.42 * gr, .80 * gr; ce = foot + (np.array((-1.0, 0, 1.62)) + (0, 0, .06 * yes_)); c.path([foot, foot + np.array((-1.0, 0, .86))], WH, 14, seed=30); pts = np.array([(-w, 0, h), (w, 0, h), (w, 0, -h), (-w, 0, -h)]) @ R.T + ce; q = c.px(pts); c.fill(q); c.pen(np.r_[q, q[:1]], cc, 16, seed=31); TX = NOT if fr else YEST; Rt = R if fr else R @ rot(yaw=pi); TX.draw(c, ce + Rt @ np.array((0, -.02, -.52 * gr)), R=Rt, col=cc, seed=400, f=lambda l: dict(k=gr, d=((l['x'] + l['adv'] / 2 - TX.w / 2) * (gr - 1), 0, .54 * (gr - 1))))
NOT, YEST = Text('NO', 1.08), Text('YES', 1.08)
cam(cut(CASH), 1., d=0); cam(cut(STAND), vert.S0, d=0); cam(cut(IFNO), 1., d=0)
# ================================================================ 11  what business owner hasn't thought about it? the same three, each sure he is the only one
WBO, THO, SELL, THEIR = A('business owner'), A('thought about', after=STAND), A('selling', after=STAND), A('their business?'); SB = Text('SELLING', .46, .01)
def thought(c, x, z, t, sq=1., seed=0):
    """a thought bubble: two small rings that rise from the head, then the cloud with the word in it. t = seconds since it began"""
    for i, (dx, dz, rr) in enumerate(((.04, -.97, .06), (.12, -.75, .10))):
        k = ease((t - .05 * i) / .14)
        if k > .05: a = np.linspace(0, 2 * pi, 16); P = np.c_[x + dx + rr * k * np.cos(a), np.full(16, 0.), z + dz + rr * k * np.sin(a)]; c.fill(c.px(P)); c.path(P, WH, 11, seed=seed + i)
    k, q = pop(t, .10, .36, .22)
    if k > 0:
        a = np.linspace(0, 2 * pi, 90); n = 9; w, h = 1.36 * k / math.sqrt(q), .54 * k * q; bump_ = 1 + .075 * np.abs(np.sin(a * n / 2)) ** .8; P = np.c_[x + w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72 * bump_, np.full(90, 0.), z + h * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .80 * (1 + 1.6 * (bump_ - 1))]; c.fill(c.px(P)); c.path(P, WH, 13, seed=seed + 2)
        if k > .5: SB.draw(c, (x - .14, -.02, z - .22), col=WH, seed=seed + 10, f=lambda l: dict(k=k)); question(c, (x + SB.w / 2 + .04, -.02, z - .23), .52 * k)
@scene(WBO - .11, THEIR - .06, fine=2)
def s11_only_me(c, T):
    z0 = 2.45; s = 1.12; on = [THO - .10 + .13 * i for i in range(3)]; ground(c, z0); ups = (WBO - .16, A('owner', after=WBO) - .12, A("hasn't") - .12); side = [keys(T, (SELL + .04, 0.), (SELL + .16, g)) for g in (.95, -.95, -.95)]; X = (-3.15, 0., 3.15)
    for k in (0, 1, 2):
        i = (1, 0, 2)[k]; t = T - on[k]; up = comes_up(T, ups[k], .40)
        if up <= 0: continue
        with flow.only_above(c, z0, .1): doll(c, (X[k], .1, z0 - 3.2 * s * (1 - up)), s, 1, spine=.0, tilt=.03 * sn(T * 1.3 + k), feet=((-.20, 0), (.16, 0)), hands=((-.36, 1.0), (.36, 1.0)), elbow=(1, -1), look=(side[k], .55 * bump(T, on[k] + .04, .5)), brow=.15 + .6 * ease((T - SELL - .04) / .12), mouth=lerp(.05, -.30, ease((T - SELL - .04) / .12)), lid=blink(T, ups[k] + .62, SELL + .02), **CAST[i][1])
        if t > 0: thought(c, X[k], z0 + 4.36, t, seed=500 + 30 * k)
cam(cut(WBO - .11), .92, d=0); cam(THEIR - .06, vert.S0, d=0)
# ================================================================ 12  tell me more: HOW LONG? and then, one tap, HOW MUCH?
HOW2_, LONG, MUCH = A('how much'), A('long', after=HLONG), A('much', after=HLONG); HW, LG, MU = Text('HOW', 1.62), Text('LONG', 1.95), Text('MUCH', 1.95); ZH = (4.98, 2.42); HH = (-HW.w / 2 + .42 * 1.62, 0, ZH[0])
def flip_row(c, T, t0, z, xs=-.55):
    """LONG turns over letter by letter and is MUCH"""
    for A_, front in ((LG, True), (MU, False)):
        def f(l):
            a, b = LG.L[l['i']], MU.L[l['i']]; u = ease((T - t0 - .055 * l['i']) / .24)
            if (u < .5) != front: return None
            th = pi * u if front else pi * (u - 1); up = stand(T, LONG - .12 + .03 * l['i'], .26) if front else 1.; xa, xb = a['x'] + a['adv'] / 2 - LG.w / 2, b['x'] + b['adv'] / 2 - MU.w / 2; me = l['x'] + l['adv'] / 2 - A_.w / 2
            if T < LONG - .12 + .03 * l['i']: return None
            return dict(R=rot(pitch=1.5 * (1 - up)) if front and u <= 0 else rot(pitch=th), piv=(l['x'] + l['adv'] / 2, 0. if front and u <= 0 else .98), d=(lerp(xa, xb, u) - me, 0, 0), wk=max(.12, abs(cs(th if u > 0 else 1.5 * (1 - up)))) ** .8)
        A_.draw(c, (xs, 0, z), f=f, seed=600 + 50 * front)
@scene(HLONG, RGT_ := A('right,', after=HLONG))
def s12_how_long_how_much(c, T):
    tap = MUCH - .06; reach = ease((T - tap + .22) / .16) * (1 - ease((T - tap - .10) / .22)); HW.draw(c, (0, 0, ZH[0]), seed=560, f=lambda l: None if l['i'] == 0 or T < HLONG - .10 + .04 * l['i'] else dict(R=rot(pitch=1.5 * (1 - stand(T, HLONG - .10 + .04 * l['i'], .26))), piv=(l['x'] + l['adv'] / 2, 0.), wk=max(.12, cs(1.5 * (1 - stand(T, HLONG - .10 + .04 * l['i'], .26)))) ** .8, sq=1 + .05 * bump(T, tap + .04 + .04 * l['i'], .3)))
    flip_row(c, T, tap, ZH[1]); xq = lerp(LG.w, MU.w, ease((T - tap - .15) / .3)) / 2 - .55 + .42; k, sq = pop(T, LONG + .06, .36, .3); question(c, (xq, 0, ZH[1]), 2.05 * k, sq=sq * (1 + .16 * bump(T, tap + .26, .34))) if k > 0 else None
    hx, hz = (-LG.w / 2 - .55 + .45 - HH[0]) / 1.62, (ZH[1] + 1.95 - ZH[0] - .35 * reach * (T < tap + .05)) / 1.62
    aitch(c, HH, 1.62, look=look(T, (LONG + .30, (0, -.5)), (LONG + .5, (.1, -.9)), (HOW2_ - .30, (.1, -.9)), (HOW2_ - .16, (-.7, -.9)), (tap + .12, (-.7, -.9)), (tap + .34, (.5, -.9)), (tap + .62, (0, -.35))), brow=-.3, browz=.35 * bump(T, tap + .1, .7), mouth=.6, open_=.45 * float(flow.voice(T, .02)), leg=0, lean=-.10 * reach, sq=1 - .06 * reach, hands=[(hx, hz, reach), None], arms=.5, lid=blink(T, HLONG + .72, tap + .30))
cam(cut(HLONG), .88, .45, d=0)          # (a little to the left: his take is framed so far right here that a lamp at the edge of the ceiling would show)
# ================================================================ 13  the same envelope: now there is somebody at the other end of it, and we are back at the start
RGT, NOW, CONV = RGT_, A('now', after=HLONG), A('conversation.'); END = vert.R['len']; X12 = 4.05
def chat(c, q, d, k, col=WH):
    """three short dashes in front of a mouth that is talking"""
    if k > .05: [c.path([q + np.array((d * .10, 0, .30 * i * .3)), q + np.array((d * (.10 + .34 * k), 0, i * .20))], col, 12 * min(1, k * 2), seed=400 + i) for i in (-1, 0, 1)]
@scene(RGT, END + .2)
def s13_the_conversation(c, T):
    home = ease((T - END + .60) / .46); hi = ease((T - cut(RGT) + .05) / .3) * (1 - home); z = 3.0; e_ = 1 - home; sc_ = lerp(.88, 1, home); ex = -1.55 * e_; mine = max(0., sn((T - NOW + .02) * 9.5)) * (NOW - .02 < T < NOW + .31); his = max(0., sn((T - NOW - .36) * 9.5)) * (NOW + .36 < T < NOW + .69) + max(0., sn((T - CONV - .20) * 9.5)) * (CONV + .20 < T < CONV + .53)
    ox = 3.35 + 4.2 * home + 3.4 * (1 - ease((T - cut(RGT) + .06) / .34)); nod = bump(T, NOW + .30, .4) + bump(T, CONV + .15, .45)
    O = owner(c, ox, z, 1.48, T, d=-1, nod=.6 * nod, look_=(.95, .3), brow=.35, mouth=.8, hand2=(.75, 1.35 + .35 * his), spine=.02); chat(c, O['head'] + np.array((-.74, -.1, -.10)), -1, his); ground(c, z, ex - 2.7 * sc_, lerp(5.6, 2.6, home), 1.)
    def inside():
        L = (lerp(.85, -.35, home), lerp(.10, -.10, home)); aitch(c, (ex + lerp(-.45, 0, home) * sc_, 0, z + (.95 + .55 * hi) * sc_ + .04 * sn(T * 2.1)), 2.15 * sc_, look=L, brow=lerp(-.25, 1., home), browz=.35 * mine, mouth=lerp(.75, .2, home), open_=.5 * mine, leg=0, lid=blink(T, NOW + .62), lean=.05 * hi + .05 * mine)
        if hi > .12: question(c, (ex + 1.18, .05, z + 2.75 * sc_ - 1.9 * (1 - hi) + .22 * mine), 1.75, sq=1 + .10 * mine)
    envelope(c, (ex, 0, z), sc_, 1., inside)
cam(cut(RGT), 1., .5, d=0)
# ---- where the drawing says it word for word there is no caption
for a, b in ((A('hope') - .06, A("it's like") - .05), (HI_ - .02, LAST - .05), (A('just ask', after=DW) - .06, LIT), (HAVE - .06, A("it's a", after=HAVE) - .05)): vert.MUTE.append((a, b))
ti.KEEP[:] = ['you just feel bad', "because you're", 'just tell like', 'this is how I literally']
_lit = M.lit; _ONE = {round(t * M.F) for t in (849 / M.F, 1141 / M.F)}       # on these two cuts the light came one frame after the camera
M.lit = lambda T: _lit(T + 1 / M.F) if round(T * M.F) in _ONE else _lit(T)
