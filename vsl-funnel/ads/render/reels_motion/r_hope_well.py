"""HOPE_WELL. The polite sentence is a character: the letter H. Its uprights carry the eyes, its crossbar is the mouth. HOPE you've been well, HI, HOW are you, HOW is your weekend, HAVE you ever thought about selling: every line he says starts with it.
It climbs out of the envelope, bows, pads itself until it is wrapped round him, tiptoes, gets struck out word by word, and stands up straight as the only line that was needed. The green ? is the real question: hidden at first, carried in the open at the end."""
import contextlib, math, os
import numpy as np
import motion as M, vert, type_ink as ti
from motion import *
from type_ink import Text, aitch, doll, marker, strike, stroke, gait, limb, pop, bend, squash
A, E, cam = vert.at, vert.end, vert.cam; pi, sn, cs = math.pi, math.sin, math.cos
bump = lambda t, a, d, k=1.: k * math.sin(pi * cl((t - a) / d)) ** 2                    # out and home
def blink(t, *at_, d=.16): return max([0.] + [math.sin(pi * cl((t - a) / d)) for a in at_])
def look(t, *k): v = keys(t, *k); return float(v[0]), float(v[1])
SC = []
def scene(a, b, cin=True, cout=True):
    """a shot that may begin and end on a hard camera cut: then the dark set is simply there on the first frame, and gone on the next one"""
    def d(f):
        SC.append((a, b, cin, cout)); g = lambda c, t: None if (c.T < a - 1e-3 and cin) or (c.T >= b - 1e-3 and cout) else f(c, c.T); g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .5 if cin else a, t1=b, fn=g, blur=False, dim=1., name=f.__name__, mod=f.__module__)); return f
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
def handset(c, p, a=0., s=1., col=WH):
    """a phone receiver as one fat curve with two ends"""
    R2 = lambda P: np.c_[np.asarray(P)[:, 0] * cs(a) - np.asarray(P)[:, 1] * sn(a), np.zeros(len(P)), np.asarray(P)[:, 0] * sn(a) + np.asarray(P)[:, 1] * cs(a)] * s + np.asarray(p, float); u = np.linspace(-1, 1, 14); c.path(R2(np.c_[.16 * (1 - u * u), u * .42]), col, 24 * s, seed=80); [c.path(R2([(-.02, k * .40), (-.17, k * .40)]), col, 34 * s, seed=81) for k in (-1, 1)]
@scene(A('You just') - .02, A("That's why you") - .02)
def s02_hides_the_question(c, T):
    bad, some, qu, need, do, bad2, ask_ = A('bad'), A('someone'), A('question'), A('needs'), A('to do'), A('bad', 1), A('asking.'); z0 = 2.55; s = 1.28
    ground(c, z0)
    sag = keys(T, (bad - .35, .06), (bad - .12, -.06), (bad + .45, .74), (some - .25, .74), (some + .05, -.04), (qu + .3, .04), (do + .2, .02), (bad2 - .1, .10), (bad2 + .5, .80), (ask_ + .3, .92)); droop = max(0., sag) / .8
    turn = ease((T - qu - .12) / .22) * (1 - ease((T - qu - .75) / .25)); own = pop(T, some - .22, .42, .22)
    # the question: pops up behind him, wants to go over there, is held back, and shrinks when he is ashamed of it
    kq, sq = pop(T, qu - .06, .40, .34); shy = ease((T - bad2 + .1) / .6) * .42 + ease((T - ask_ + .28) / .42) * .36; hopz = bump(T, need - .02, .34, .7) + bump(T, need + .38, .34, .5); want = bump(T, do - .1, 1.25); xq = -3.78 + .38 * want + .95 * ease((T - ask_ + .28) / .42)
    def q_(): kq > 0 and question(c, (xq, .3, z0 + .02 + hopz + .35 * want), 2.75 * kq * (1 - shy), lean=.16 * want - .08 * turn, sq=sq * (1 + .10 * want) * (1 - .10 * bump(T, need - .16, .2)), bow=.55 * max(0, shy - .1))
    q_()
    xs = -1.95; hold_ = np.array((.62 - .10 * droop, 1.42 - .55 * droop)); guard = max(ease((T - qu - .2) / .25) - ease((T - ask_ + .3) / .3), 0.); back = np.array((-.62 - .10 * want, 1.30 + .25 * want)); h2 = np.array((.55, 1.38 - .5 * droop)) * (1 - guard) + back * guard
    blush = ease((T - ask_ + .1) / .3)
    P = doll(c, (xs, 0, z0), s, 1, spine=sag, tilt=.35 * droop - .35 * turn, crouch=.12 * droop + .05 * blush, feet=((-.24, 0), (.24, 0)), hands=(h2, hold_), look=(lerp(.7, -1.1, turn) * (1 - .5 * droop), -.9 * droop + .1), brow=1. if T > bad - .1 else .3, hair=2, mouth=-.6 * droop - .1, lid=max(blink(T, 7.5, 9.3, 11.2), .9 * ease((T - bad2 - .55) / .2) * (1 - ease((T - ask_ + .5) / .2))))
    letter(c, P['hands'][1] + np.array((.30, -.08, .12)), .80, rot(roll=.25 * droop), seed=5)
    # the busy owner
    if own[0] > 0:
        rise = own[0]; zz = z0 - 1.5 * (1 - rise); bob = .02 * sn(T * 5.2); n = bump(T, need + .1, .6)
        O = doll(c, (3.05, .1, zz), s * (.6 + .4 * rise), -1, spine=.10 + bob, tilt=.12 * sn(T * 1.7), hands=((-.52, 2.28), (.95, 1.12 + .10 * abs(sn(T * 6.)) * (1 - n))), look=(.6 * n, -.5 + .5 * n), brow=-.7, tie=True, hair=1, sit=True, elbow=(1, 1))
        handset(c, O['hands'][0] + np.array((-.02, -.02, .10)), -.12, .95)
        desk(c, 3.0, z0, 1.15, ease((T - some + .75) / .75)); c.path([(1.75, -.25, z0 + 1.60), (2.35, -.25, z0 + 1.60)], WH, 12, own[0], seed=90); c.path([(1.80, -.25, z0 + 1.70), (2.30, -.25, z0 + 1.70)], WH, 12, own[0], seed=91); c.path([(1.74, -.25, z0 + 1.80), (2.33, -.25, z0 + 1.80)], WH, 12, own[0], seed=92)
cam(0, 1., d=0); cam(A('why', 0) - .02, vert.S0, d=0); cam(A('You just') - .02, 1., d=0); cam(A("That's why you") - .02, vert.S0, d=0)
# ================================================================ 3  the greeting pads itself until it goes all the way round him
P0 = np.linspace(-pi, pi, 721)
def ring(k=1.):
    """a tilted hoop round him: over and behind his head at the top, across his chest and in front at the bottom"""
    q = np.cos(P0); return ti.Path(np.c_[5.5 * k * np.sin(P0), 3.1 * q, -.3 + 5.5 * np.where(q > 0, k, 1) * q])
RP = ring(); TOP = RP.len / 2; RT = Text("HI, HOW ARE YOU? HOW IS YOUR WEEKEND? HOPE YOU'VE BEEN WELL", 1.); RT = Text(RT.text, (RP.len - .5) / RT.w); W3 = [RT.span(j) for j in range(len(RT.words))]
def mid(a, b): return (W3[a][0] + W3[b][1]) / 2
HI_, HOW1, HOW2, LAST = A('hi,'), A('how are'), A('how is'), A('all that'); FGT = A('Forget'); HIT = FGT + .10
def run(T):
    if LAST - .26 < T < FGT + .08: x = (T - LAST + .26) / (FGT - LAST + .34); return lerp(mid(4, 7) + .4, RP.len + .42, x * x * (3 - 2 * x))     # one steady pull, no whip
    return keys(T, (HI_ - .60, -6.6), (HI_ + .10, mid(0, 0) - .3), (HI_ + .62, mid(0, 0) + .1), (HOW1 + .22, mid(1, 3)), (HOW2 - .30, mid(1, 3) + .35), (HOW2 + .36, mid(4, 7)), (LAST - .26, mid(4, 7) + .4), (LAST, mid(4, 7) + .4), (FGT, RP.len + .42), (FGT + 3, RP.len + .42))
@scene(HI_ - .62, A('This is 80') - .02, cin=False)
def s03_wrapped_round_him(c, T):
    m = run(T); tight = 1 - .07 * ease((T - LAST) / .8) - .02 * bump(T, FGT - .1, .3); P = ring(tight); K_ = P.len / RP.len; cen = np.array((0, 0, -.3)); s0 = TOP - m; hitx = np.array((-3.6, -6.2)); lim = TOP + RP.len * .26
    def place(l, dy=0.):
        u = (s0 + l['x'] + l['adv'] / 2); 
        if u > lim: return None                                 # it comes in over his shoulder, not all at once
        return np.mod(u, RP.len) * K_
    f_ = ti.onpath(P, 0., up=lambda X, t_: (X - cen) * (1, .35, 1), loop=True)
    for side in ('back', 'front'):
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
        def paint(): RT.draw(c, shape=g, f=only, seed=300)
        if side == 'front':
            with c.front(): paint()
        else: paint()
    # the H leads; when everything behind it has gone it hangs there a moment, then notices
    l = RT.L[0]; u = place(l)
    if u is not None:
        X, t_ = P.at(np.array([u])); X, t_ = X[0], t_[0]; U = X - cen; a = math.atan2(U[0], U[2]); fall = max(0., T - HIT - .44); hang = ease((T - HIT - .08) / .14); L = look(T, (HI_ + .1, (.2, -.9)), (HI_ + .6, (-.3, -.9)), (HOW1, (.9, .2)), (LAST, (.9, 0)), (LAST + .5, (0, -.9)), (HIT + .04, (0, -.9)), (HIT + .14, (.9, -.5)), (HIT + .26, (.9, -.5)), (HIT + .36, (0, 0)))
        with c.front() if X[1] < 0 else contextlib.nullcontext(): aitch(c, X + (0, 0, -26 * fall * fall), RT.size, look=L, brow=1. - .2 * hang, browz=hang, wide=1 + .28 * hang, mouth=lerp(.8, -.7, hang), leg=0, R=rot(roll=a), lid=blink(T, HI_ + .5, HOW1 - .15), sq=1 + .5 * min(1, fall * 5))
cam(HI_ - 1.0, 1., d=.8); cam(A("This is 80") - .02, .84, d=0)
# ================================================================ 4  80, 90 per cent of the corporate world: ten rows of ceiling, nine of them say the same thing
_CEIL = {}
def ceiling(): return _CEIL.setdefault('s', ti.Surface('ceiling_r', (620, -150), (1700, -150)))
CW = Text("HOPE YOU'VE BEEN WELL", .74, -.06); EIGHT, NINE, OFW = A('80'), A('90'), A('corporate'); CWQ = Text('?', 1.15)
def row(i): """row 0 is the far one, row 9 is right above us: where its baseline runs on the ceiling"""; return -5.85 + 1.06 * i
@scene(A('This is 80') - .02, A('Most people', 1) - .04, cout=False)
def s04_the_whole_ceiling(c, T):
    S = ceiling(); t0 = A('This is 80') - .02; x = -.55; c.orbit(yaw=lerp(-.16, .16, ease((T - t0 + .6) / 3.8))); quiet = ease((T - OFW + .25) / .5)
    for i in range(10):
        a = lerp(t0 - .15, EIGHT - .1, (i / 7) ** .8) if i < 8 else NINE - .12; p = ease((T - a) / (.75 if i < 8 else .6)) if i < 9 else 0.
        S.line(c, [(x - .1 + u, row(i) - .14) for u in np.linspace(0, CW.w + .2, 14)], mix(CARD, WH, .38), .028, ease((T - t0 + .15 - .02 * i) / .4), seed=i)
        if p > 0: S.text(c, CW, x, row(i), p, mix(WH, CARD, .58 * quiet), seed=100 + i * 40)
    q = ease((T - OFW + .1) / .4)                                                        # the tenth row is still empty: somebody there just asks
    if q > 0: S.text(c, CWQ, x + CW.w / 2 - .3, row(9), q, GRN, seed=700)
# ================================================================ 5  nobody wants to step on people's toes
Z5 = 2.25; TW = (1.22, .80, .72, .64, .56); TH = (1.12, 1.0, .93, .84, .72)
TOES = [(sg * (.22 + sum(TW[:i]) + TW[i] / 2), TW[i], TH[i]) for sg in (-1, 1) for i in range(5)]                      # big toes in the middle
def on_toe(x):
    """how high a foot stands on the row of toes at x (a foot is wide: it never drops into the gap between two)"""
    return max(_toe(x + k) - .9 * k * k for k in (-.3, -.2, -.1, 0, .1, .2, .3))
def _toe(x): return max([0.] + [h * max(0., 1 - (abs(x - m) / (w / 2)) ** 2.6) ** .45 for m, w, h in TOES if abs(x - m) < w / 2])
def toes(c, curl=0., dz=0.):
    """a giant's bare feet under his suit trousers. curl = the big left toe pulls back in pain"""
    dimc = mix(CARD, WH, .42); Z5 = globals()['Z5'] + dz
    for sg in (-1, 1):
        X = lambda a, z, y=.4: np.array((sg * a, y, Z5 + z)); q = c.px([X(.55, 1.95), X(3.75, 1.75), X(3.55, 9.), X(.75, 9.)]); c.fill(q); c.pen(q[[3, 0]], dimc, 11, seed=1 + sg); c.pen(q[[1, 2]], dimc, 11, seed=4 + sg); c.pen([q[0] + (0, 0), (q[0] + q[1]) / 2 + (0, 26), q[1]], dimc, 13, seed=7 + sg); c.pen([q[0] - (0, 60), (q[0] + q[1]) / 2 - (0, 34), q[1] - (0, 60)], dimc, 8, seed=9 + sg)
    for i, (m, w, h) in enumerate(TOES):
        k = curl if i == 0 else curl * .35 if i < 5 else 0.; u = np.linspace(pi, 0, 17); r = w / 2 * .97; hh = h * (1 + .16 * k); P = np.c_[m + r * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .62, np.full(17, .02 * i), Z5 + hh * np.abs(np.sin(u)) ** .62]; P[:, 0] += k * .10 * np.sin((P[:, 2] - Z5) * 2) * (1 if i % 2 else -1); q = c.px(P); cc = mix(WH, RED, min(1, k) if i == 0 else 0); c.fill(q); c.pen(q, cc, 15, seed=20 + i); n = np.c_[m + r * .56 * np.cos(np.linspace(pi, 2 * pi, 9)), np.full(9, -.05), Z5 + hh * (.74 + .20 * np.sin(np.linspace(pi, 2 * pi, 9)))]; c.path(np.r_[n, n[:1]], mix(CARD, cc, .75), 8, seed=40 + i)
PEOP, STEP, TOE = A('Most people', 1), A('step'), A('toes.'); SNK = [PEOP + .92 + .40 * i for i in range(3)]; STR = .66; LANDS = PEOP + .24
def sneak(T, lag=0.): """how far they have crept: move, hold, move"""; return 5.55 * ease((T - PEOP - .10 - lag) / .88) + STR * sum(ease((T - a - lag) / .30) for a in SNK)
@scene(PEOP - .25, A("I'm afraid") - .02, cin=False)
def s05_on_tiptoe(c, T):
    hit = TOE + .02; ow = T - hit; curl = 0. if ow < 0 else ease(ow / .10) * (1 + .35 * math.exp(-5 * ow) * cs(30 * ow)); u = cl((T - PEOP + .24) / .48); toes(c, curl, 7.6 * (1 - u ** 1.8)); ground(c, Z5, -4.7, 4.7, ease((T - PEOP + .05) / .3), 11); c.shock((0, 0, Z5), T - LANDS, .55)
    s = 1.42; lg = .46; X0 = 6.35; gap = (0, 1.02, 1.93, 2.76); wob = ease((T - STEP + .5) / .4) * (ow < 0)
    for i in (3, 2, 1, 0):
        lag = .055 * i; D = sneak(T, lag); x = X0 + gap[i] * s * (1 - .16 * bump(T, SNK[2] + .30 + .05 * i, .5) - .10 * ease(ow / .12)) - D; mv = sum(bump(T, a + lag, .34) for a in SNK); F_ = []
        for j, off in ((0, 0.), (1, .5)):
            fx, fz = gait(D, STR, off + .25 * i, st=.55, lift=.26); wx = x - fx; g = on_toe(wx) - (.0 if j else 0)
            F_.append([-fx / s, (g + fz) / s])
        up = float(np.mean([on_toe(x + k) for k in (-.5, -.25, 0, .25, .5)])); base = up / s
        if i == 0 and T > SNK[2] + .30:                                              # the last step: his foot hangs over the big toe, and comes down
            u = ease((T - SNK[2] - .30) / .35); dn = ease((T - TOE + .16) / .18) ** 2; ty = lerp(1.66 + .05 * sn(T * 23) * wob, TH[0] * (1 + .02), dn); F_[0] = [lerp(F_[0][0], (TOES[0][0] - x) / s, u), lerp(F_[0][1], ty / s, u)]
        shock = max(0., 1 - ow / .5) if ow > 0 else 0.; hop = .55 * sn(pi * cl((ow - .05 - .04 * i) / .36)) if ow > 0 else 0.
        sq = 1 + .10 * mv - .09 * sum(bump(T, a + .30 + lag, .22) for a in SNK) + .22 * min(1, hop * 3) * shock; p = (x, -.3 - .02 * i, Z5); lift = base + .02 + hop
        F_ = [[a, b + hop * .8] for a, b in F_]
        if i: ti.walker(c, 'HOPE'[i], p, s, F_, leg=lg + lift - .10, sq=sq, bow=.12 * mv, d=-1, toe=True, seed=200 + 20 * i, lean=.06 * sn(T * 20 + i) * wob)
        else: aitch(c, p, s, d=-1, feet=F_, leg=lg + lift - .10, sq=sq, bow=.14 * mv, toe=True, look=look(T, (PEOP, (-.6, -.7)), (STEP, (-.6, -.7)), (STEP + .25, (-.5, -1)), (hit - .02, (-.5, -1)), (hit + .12, (0, -.1))), brow=1., browz=.9 * ease(ow / .1), wide=1 + .28 * ease(ow / .1), mouth=lerp(-.3, -.9, ease(ow / .1)), lid=blink(T, PEOP + 1.25), hands=[(-.95, lg + lift + .55 + .10 * sn(T * 19) * wob), (1.02, lg + lift + .60 - .10 * sn(T * 19) * wob)] , arms=.7, lean=.05 * sn(T * 19) * wob)
cam(PEOP - .10, 1., d=.6); cam(A("I'm afraid") - .02, vert.S0, d=0)
# ================================================================ 6  don't waste your time with that stuff: struck out word by word, then the same ink says it straight
DW, LIT = A("don't waste") - .04, A('literally') - .02; ST = [A('waste') - .06, A('time') - .06, A('with that') + .04, A('stuff.') + .03]; SD = (.24, .22, .28, .26)
def box(w):
    """left and right edge and strike height of word w in its row"""
    T, z = ((ROW1, Z1), (ROW2, Z2))[w // 2]; a, b = T.span(w % 2); a = T.words[0][1]['x'] if w == 0 else a; return a - T.w / 2, b - T.w / 2, z + .56
ORDER = (2, 3, 1, 0); JA = Text('JUST ASK.', 1.62); ZJ = 2.42; UNR = ST[3] + .34; ASKED = A('ask.', after=34) + .16
_TH = {}
def threads():
    if not _TH: _TH['a'] = ti.Thread.join(ti.Thread(ROW1, (0, 0, Z1), skip=(0,)), ti.Thread(ROW2, (0, 0, Z2))); _TH['b'] = ti.Thread(JA, (0, 0, ZJ))
    return _TH['a'], _TH['b']
@scene(DW, LIT)
def s06_struck_out(c, T):
    a_, b_ = threads(); prog = lambda T: (lambda x: x * x * (3 - 2 * x))(cl((T - UNR) / (ASKED - UNR))); u = prog(T); nib = None; sp = [ease((T - a) / d) for a, d in zip(ST, SD)]
    flinch = {w: bump(T, ST[i] + SD[i] * .4, .42) for i, w in enumerate(ORDER)}
    if u <= 0: polite(c, lambda w, n, l, r: dict(sq=1 - .20 * flinch[w], bend=.10 * flinch[w]))
    ends = ti.rewrite(c, a_, b_, u, WH, WH, sag=.9, t=T, bow=(-.6, -.5, -.6), thin=.085) if u > 0 else None
    # the red lines: crossed on the word he stresses, then they let go
    for i, w in enumerate(ORDER):
        x0, x1, z = box(w); p = sp[i]; go = ease((T - UNR + .06 - .05 * (3 - i)) / .30)
        if p > 0 and go < 1: P0_ = np.linspace(0, 1, 26); q = strike_pts(x0, x1, z, i); k = Z * .15; stroke(c, c.px(q), k * (1.08 - .3 * P0_), RED, p, go, seed=500 + i)
        if 0 < p < 1: nib = strike_pts(x0, x1, z, i)[int(round(p * 25))]
    if nib is None:
        KP = [(DW - .1, (5.6, -.02, 6.4))]
        for i, w in enumerate(ORDER): x0, x1, z = box(w); q = strike_pts(x0, x1, z, i); KP += [(ST[i], q[0]), (ST[i] + SD[i], q[-1])]
        KP += [(UNR, b_.q[0])]; nib = keys(T, *[(a, tuple(p)) for a, p in KP])
    if u > 0: nib = np.mean([b_.at(b_.len * prog(T + d)) for d in np.linspace(-.09, .09, 9)], 0)          # the hand is steadier than the ink
    land = ASKED + .10; pz, pu, page = leap(T, land - .34, (HX, 0, Z1), (0, -.1, ZJ + JA.size * 1.02), .34, .55); up = ease((T - land + .30) / .3)
    air = ti.pop(T, land, .3)[1]; staff = ease((T - ASKED - .06) / .40); hp = np.array((1.42, -.1, ZJ + JA.size + .05)); nb = nib * (1 - staff) + hp * staff + np.array((0, 0, 1.1 * sn(pi * staff)))
    hover = .24 * (1 - ease((T - UNR + .08) / .1)) * math.prod(1 - ease((T - a + .07) / .07) * (1 - ease((T - a - d) / .07)) for a, d in zip(ST, SD))
    scared = ease((T - DW) / .3) * (1 - up); fear = bump(T, ST[3] + .02, .55)
    lk = np.array(nb) - np.array((HX, 0, Z1 + 1.2)); lk = lk / (np.linalg.norm(lk) + 1e-6); L = (lerp(lk[0], 0, up), lerp(lk[2] * .9 - .1, -.05, up))
    aitch(c, pz if pu > 0 else (HX, 0, Z1), lerp(1.25, 1.55, ease(pu)), look=L, brow=lerp(1, -.45, up), browz=.5 * fear, wide=1 + .18 * fear + .05 * scared, mouth=lerp(-.55, .55, up), leg=.42 * up, sq=(1 - .30 * fear) * (1 + .22 * sn(pi * pu)) * thud(page, .22), lean=-.22 * fear, hands=[(-.62, .95), (.78, 1.12)] if staff > .75 else None, lid=blink(T, 32.7, ASKED + .62))
    marker(c, nb, lerp(.75, .06, staff), .92, RED, lift=hover * (1 - staff))
def strike_pts(x0, x1, z, i): u = np.linspace(0, 1, 26); g = np.random.default_rng(i + 3).uniform(-.08, .08, 2); return np.c_[x0 - .14 + u * (x1 - x0 + .30), np.full(26, -.02), z + g[0] * (1 - u) + g[1] * u + .035 * np.sin(u * 7 + i)][::-1 if i >= 2 else 1]
cam(DW, 1., d=0); cam(LIT, vert.S0, d=0)
