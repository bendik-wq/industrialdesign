"""500 people said no. The reel is a level of a game: one gap, too wide to jump. Every attempt is hit by a NO in the air and both fall into the pit he sits in. 500 real NOs later the pit is full, level with the edge, and the next runner simply walks across.
Technique: ../lab/game_ink.py. Bakes: python3 ../longform/sims/game_ink_boss.py"""
import vert as V, motion as M, flow
from motion import *; from motion import _c, _r
from vert import at, end, cam                                              # (motion has an at() of its own)
import game_ink as G; from game_ink import figure, crowd, bricks, line, stroll, attempt, act, stand, Clip, Money, View, PX, PZ, FLX, FLZ, FRX, FRZ, SQ, ALPHA, LEAN, TILT, NP
A = np.array
PW, ZE, HR = 6.2, 4.4, .80                                                 # the pit is so wide, the edge is so high on the screen, a runner is so tall (units)
DX, DW, DH = 7.44, 1.02, 1.55                                              # the door: middle, width, height (x = 0 is the left edge of the pit)
# ---------------------------------------------------------------- times, all from his words
W_ = lambda phrase, after=0., nth=0: at(phrase, nth, after)
def CUT(phrase, after=0.): """start of the clip in which he says this: the only places where the picture may jump"""; t = W_(phrase, after); return max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= t + .1)
K1, K2, K3, K4, K5, K6, K7 = CUT('and everyone'), CUT('Everyone tells you no'), CUT('And then you'), CUT('most men'), CUT('You remember'), CUT("you're up to the boss"), CUT('you just keep, keep')
K8, K9 = W_('like', K7) - .22, CUT('Keep fucking'); K10, K11 = W_('and you just', K9) - .02, CUT('The next')
N100, N200, N300, N400, N500 = W_('hundred'), W_('200'), W_('300'), W_('400'), W_('500', 20.)
T500 = N500 + .32                                                          # the moment the last block lies still
YES1, YES2 = W_('yes', K11), W_('yes', K11 + 2.)
WIDES = [(-9., K1), (K2, K3), (K4, K7), (K8, K9), (K10, 999.)]              # dark set; in between he is close, in daylight
M.lit = lambda T: 1. if any(a <= T < b for a, b in WIDES) else 0.
def scene(a, b, **k):
    """a shot that starts and ends on a cut: full from its first frame, gone on its last"""
    def d(f):
        def g(c, t):
            if a <= round(c.T * F) / F + 1e-4 < b: flow.still(c); f(c, c.T)          # (the frame decides, not the moments its shutter looks at)
        g.__name__ = f.__name__; g = flow.shutter(k['fine'])(g) if k.get('fine') else g; g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .4, t1=b, fn=g, blur=False, dim=1., name=f.__name__, mod=f.__module__)); return f
    return d
SW = .75                                                                   # his size in the level: the pit runs down behind him, 100 NOs reach his shoulders, 200 his hair
for t_, s_ in ((0., SW), (K1, V.S0), (K2, SW), (K3, V.S0), (K4, 1.), (K5, V.S0), (K6, SW), (K7, V.S0), (K8, SW), (K9, V.S0), (K10, SW)): cam(t_, s_, d=0)
WIDE = View(1., (PW / 2, 0), (0, ZE))
# ---------------------------------------------------------------- the level
def ground(c, v, deep=14., tone=1., left=-9., right=12.):
    """ledge, pit, ledge: one line, and it goes dark on the way down"""
    f = lambda a: tone * float(np.interp(a, (0, 1), (1, .34))); w = 14 * min(1.7, v.k ** .5)
    line(c, v.px([(left, 0), (0, 0)]), w=w, tone=tone, seed=3); line(c, v.px([(0, 0), (0, -deep)]), w=w, tone=f, seed=4); line(c, v.px([(right, 0), (PW, 0)]), w=w, tone=tone, seed=5); line(c, v.px([(PW, 0), (PW, -deep)]), w=w, tone=f, seed=6)
def door(c, v, open_=0., hatch=0., eyes=0., look=(-.6, -.2), brow=1., tone=1., lid=0.):
    """the door on the other side. In its hatch: a pair of eyes, and every NO comes out of there"""
    w, h, x0 = DW, DH, DX - DW / 2; k = 12 * min(1.6, v.k ** .5); q = lambda x, z: v.px([(x0 + x * w, z * h)])[0]; col = mix(CARD, WH, tone)
    if open_ > 0: c.fill([q(0, 0), q(0, 1), q(1, 1), q(1, 0)], mix(CARD, GRN, .55 * min(1, open_ * 2)))
    a = open_ * 1.75; fx, sk = math.cos(a), .16 * math.sin(a); L = lambda x, z: q(1 - (1 - x) * fx, z + (z - .5) * 2 * sk * (1 - x))                # the leaf hangs on the right and swings toward us
    leaf = [L(0, 0), L(0, 1), L(1, 1), L(1, 0)]
    if fx > .03 or open_ > .9: c.fill(leaf, CARD)
    c.pen([q(0, 0), q(0, 1), q(1, 1), q(1, 0)], mix(col, GRN, min(1, open_ * 1.5)), k, seed=31)
    if open_ > 0: c.outline(leaf, mix(col, GRN, min(1, open_ * 1.5)), k * .9, 1, seed=33)
    kn = L(.14, .42); c.pen([kn, kn + (1, 1)], col, k * 1.5, seed=35)
    hx0, hx1, z0, z1 = .20, .80, .53, .70; H_ = [L(hx0, z0), L(hx0, z1), L(hx1, z1), L(hx1, z0)]; c.outline(H_, col, k * .7, 1, seed=36)
    if hatch < .5: m0, m1 = L(hx0 + .08, (z0 + z1) / 2), L(hx1 - .08, (z0 + z1) / 2); c.pen([m0, m1], mix(CARD, col, .55), k * .5, seed=38)
    if eyes > .05:
        r = .042 * w * 200 * v.k
        for s in (-1, 1):
            e = L(.5 + s * .13 + look[0] * .05, (z0 + z1) / 2 + look[1] * .02 - .004); o = max(.12, 1 - lid) * eyes; t = np.linspace(0, 6.3, 14); c.fill(e + np.c_[np.cos(t) * r, np.sin(t) * r * 1.35 * o], col)
            if brow: b = e - (0, r * 2.1); c.pen([b + (-r * 1.5, brow * s * r * .55 * -1), b + (r * 1.5, brow * s * r * .55)], col, k * .5, seed=40 + s)
def counter(c, n, pop=0., tone=1., yes=False, z=8.0, x=0.):
    """the score, written the way games write it: the thing, times, how many"""
    s = 1 + .10 * pop; word_ = 'YES' if yes else 'NO'; col = GRN if yes else RED; v = View(s, (0, 0), (x, z)); bw = 1.35 if yes else 1.12; txt = f'×{n}'; tw = c_width(txt, .92); tot = bw + .28 + tw; x0 = -tot / 2; b = A([[x0 + bw / 2, 0, 0.]])
    bricks(c, v, b, A([[bw / 2, .40]]), A([tone]), text=word_, w=11, col=col); c.say(txt, (x + (x0 + bw + .28) * s, 0, z), .92 * s, 1, mix(CARD, WH, tone), align='l')
def c_width(text, size, z=150): a, _ = M.lettering(text.upper(), z); return size * a.shape[0] / (z * 1.36) * a.shape[1] / a.shape[0]
_MO = {}
def money(name='boss_money'):
    if name not in _MO: _MO[name] = Money(name)
    return _MO[name]
def deepness(z): """how bright a block is that lies at depth z: the pit gets darker toward him"""; return np.interp(z, (-14, -7, -1.6, 0), (.20, .40, .62, .82))
def quiet(c, v, X, tone):
    """blocks behind his caption step back"""
    y = v.px(X[:, :2])[:, 1]; x = v.px(X[:, :2])[:, 0]; d = np.abs(y - V.capy(c.T)); return tone * (1 - .74 * np.clip((230 - d) / 120, 0, 1) * np.clip((960 - np.abs(x - 1080)) / 160, 0, 1))
def pile(c, v, m, t, only=None, w=6., lone=False):
    """all blocks at sim second t. lone = everybody lies still already and only the last one is on its way"""
    X, fly = m.blocks(t)
    if lone: i = m.order[-1]; Y, _ = m.blocks(max(t, .9)); Y[i] = X[i]; X, fly = Y, (np.arange(m.n) == i) & fly
    age = t - m.land; tone = np.where(fly, .74, np.interp(age, (0, .5), (1.05, 1.)) * deepness(X[:, 1])); tone = np.where(fly, tone, quiet(c, v, X, tone)); bricks(c, v, X, m.H, tone if only is None else tone * only, w=w, inset=.018, apart=fly); return X
# ---------------------------------------------------------------- 1  500 people have said no to me in a row, and back to the start
RW0, RW1 = K1 * 0 + W_('Because') - .06, W_('people get') + .05              # the rewind
def wind(T): """sim second shown at reel second T: the last block lands at .26, then everything runs backwards, slowly at first"""; return min(.9, T - .26) if T < RW0 else lerp(.9, -9.9, (lambda u: u * u * (3 - 2 * u) * .35 + .65 * u ** 1.7)(cl((T - RW0) / (RW1 - RW0))))
GO1, GO2 = W_('20 people') - .42, W_('20 doors') + .02                       # take-offs
back_ = lambda T: keys(T, (0, -1.35), (RW1 + .25, -1.35), (RW1 + .95, -.42), (W_('you', RW1) - .25, -.42), (GO1 - .75, -2.62))
WAIT = stroll(back_, 0, GO1, face=lambda T: 1)
RUN1, I1 = attempt(GO1, hit=.40, x0=-2.62, seed=4); RUN2, I2 = attempt(GO2, hit=.42, seed=5)
class No:
    """one NO in the open: out of the hatch, into him (both stand still for two frames), down into the pit"""
    def __init__(s, info, size=(.25, .172), v0=(-1.6, 1.8), spin=2.2, speed=12.5): s.T, x, z = info['hit']; s.p = A((x * HR + .24, z * HR + .32)); s.q = A((DX - .1, DH * .615)); s.tf = np.hypot(*(s.p - s.q)) / speed; s.v, s.w, s.size = v0, spin, size
    def at(s, T):
        if T < s.T - s.tf or T > s.T + 1.8: return None
        if T < s.T: u = (T - s.T) / s.tf + 1; return (*(s.q + (s.p - s.q) * u + (0, .7 * u * (1 - u))), .08 * math.sin(u * 7), min(1, .35 + u * 3))
        t = max(0., T - s.T - STOP); return s.p[0] + s.v[0] * t, s.p[1] + s.v[1] * t - 16.5 * t * t, s.w * t, 1.
STOP = .075
def held(T, info): """hit stop: his clock stands still for two frames when it hits"""; t = info['hit'][0]; return T if T < t + .01 else max(t + .01, T - STOP)
def duel(c, v, T, clip, info, no, col=WH):
    P = clip(held(T, info)); shake = .03 * math.sin(T * 190) if info['hit'][0] <= T < info['hit'][0] + STOP else 0.; figure(c, v, P, HR, col, at=(0, shake)); q = no.at(T)
    if q: bricks(c, v, A([[q[0], q[1], q[2]]]), A([no.size]) * q[3], A([1.]), w=8, inset=0.)
NO1, NO2 = No(I1), No(I2, v0=(-2.2, 1.2), spin=-1.8)
@scene(0, K1, fine=3)
def full_pit(c, T):
    v = WIDE; m = money(); t = wind(T); T1, T2 = NO1.T, NO2.T; gone = T >= RW1
    if not gone:
        if T >= RW0: P, j = m.runners(t); crowd(c, v, P, HR, .16 + .2 * ((j * 7919) % 97) / 97.)
        pile(c, v, m, t, lone=T < RW0)
    spit = max([0.] + [1 - abs(T - n.T + n.tf) / .12 for n in (NO1, NO2)]); door(c, v, hatch=1. if spit > 0 else 0., eyes=ease((T - RW1) / .3) * (1 - ease((spit) * 3)), look=(-.8, -.1))
    ground(c, v)
    if T < RW0 + .5: counter(c, 500, pop=.8 * math.exp(-max(0, T - .26) * 7) if T > .26 else 0., tone=1 - ease((T - RW0) / .45))
    if T < GO1 - .3: figure(c, v, act(WAIT(T), T, tilt=((0, .28), (RW0, .28), (RW0 + .4, .0), (RW1 + .8, .0), (RW1 + 1.15, .62), (W_('is', RW1) + .15, .62), (W_('is', RW1) + .4, 0.)), add_hip=((GO1 - .62, 0.), (GO1 - .5, -.07), (GO1 - .38, 0.)), mouth=((0, 0.), (1, 0.))), HR)
    elif T < T1 + 1.2: duel(c, v, T, RUN1, I1, NO1)
    if T > GO2 - 1. and T < T2 + 1.2: duel(c, v, T, RUN2, I2, NO2)
# ---------------------------------------------------------------- 2  everyone tells you no: eighteen at once
NO_ = W_('no', K2)
class Salvo:
    """n attempts that are all hit at (nearly) the same second"""
    def __init__(s, n, T, seed=1, spread=.05):
        g = np.random.default_rng(seed); s.D = []
        for i in range(n): a = g.uniform(.24, .50); cl_, info = attempt(T + g.normal(0, spread) - a, press=min(.3, g.normal(-.3, .28)), hold=float(np.clip(g.normal(.27, .06), .08, .36)), hit=a, vk=g.normal(1, .03), seed=int(g.integers(1 << 30))); s.D.append((cl_, info, No(info, v0=(g.uniform(-2.8, -.2), g.uniform(.2, 2.4)), spin=g.uniform(-4, 4), speed=g.uniform(11, 14)), g.uniform(.28, .6)))
    def draw(s, c, v, T, live=0):
        P = [d[0](held(T, d[1])) for d in s.D]; k = [i for i, p in enumerate(P) if i != live and T > s.D[i][0].t0 and p[ALPHA] > .03]
        if k: crowd(c, v, A([P[i] for i in k]), HR, A([s.D[i][3] for i in k]))
        B = [(i, d[2].at(T)) for i, d in enumerate(s.D) if i != live]; B = [(i, b) for i, b in B if b]
        if B: bricks(c, v, A([b[:3] for _, b in B]), A([A(s.D[i][2].size) * b[3] for i, b in B]), A([.62] * len(B)), w=7, inset=0., apart=np.ones(len(B), bool))
        d = s.D[live]; duel(c, v, T, d[0], d[1], d[2])
ALL = Salvo(18, NO_ + .02)
# ---------------------------------------------------------------- 3  what the owners say
R1, R2, R3, R4 = W_('sell', K2) + .06, W_('you', W_('Who are')) + .06, W_('money') + .02, W_('million') + .02
SAY = [("I DON'T WANT|TO SELL", (1.42, .56), R1), ('WHO ARE YOU?', (1.50, .40), R2), ("WHERE'S|YOUR MONEY?", (1.42, .56), R3), ('$10M', (1.40, .80), R4)]
class Slab:
    """a big NO with his own words on it: it does not stop when it hits. After the hit a real heavy box between real walls"""
    def __init__(s, k, info, v0=(-4.2, .6), spin=1.2):
        s.text, h, s.T = SAY[k]; s.h = A(h); x, z = info['hit'][1:]; s.p = A((x * HR + .16 + h[0], z * HR + .40)); s.q = A((DX - .1, DH * .615)); s.tf = np.hypot(*(s.p - s.q)) / 14.; far = A([[-20., -50.]])
        T, _ = G.tumble(A([[*s.p, 0.]]), A([[*v0, spin]]), A([h]), A([0.]), A([1.]), A([1.]), A([[-5., -8., 5., 8.], [PW + 5., -8., 5., 8.]]), 1.8, A([[0., 0., 0.]]), up=0., damp=.2, e=.1, mu=.3); s.X = T[:, 0]
    def at(s, T):
        if T < s.T - s.tf or T > s.T + 1.6: return None
        if T < s.T: u = (T - s.T) / s.tf + 1; return (*(s.q + (s.p - s.q) * u + (0, .5 * u * (1 - u))), .03 * math.sin(u * 6), min(1, .16 + u * 1.9))
        f = min(len(s.X) - 1.01, max(0., T - s.T - STOP) * 48); a = int(f); u = f - a; return (*(s.X[a] * (1 - u) + s.X[a + 1] * u), 1.)
    def draw(s, c, v, T):
        q = s.at(T)
        if q: slab(c, v, q[:3], s.h * q[3], s.text)
def slab(c, v, X, h, text, tone=1., col=RED): bricks(c, v, A([X]), A([h]), A([tone]), text=text, w=11 * min(1.4, v.k ** .5), inset=0., col=col)
RUN_A, I_A = attempt(R1 - .36, hit=.36, press=-.2, seed=8); RUN_B, I_B = attempt(R2 - .34, hit=.34, press=-.12, seed=9); SL_A, SL_B = Slab(0, I_A), Slab(1, I_B, v0=(-4.6, 1.0), spin=-1.4)
# the third one brakes, ducks, is proud of himself ... and then the price comes down
XC = -.62; CAL = stroll(lambda T: keys(T, (0, -5.6), (R3 - .92, -5.6), (R3 - .30, XC)), R3 - 1., K3 + .3, face=lambda T: 1)
DUCK = (R3 - .16, R3 + .20); PRICE = SAY[3]; LAND = R4
def _price():
    h = PRICE[1]; X, _ = G.tumble(A([[.34, h[1] + .10, .02]]), A([[0., -9., .3]]), A([h]), A([0.]), A([1.]), A([1.]), A([[-5., -8., 5., 8.], [PW + 5., -8., 5., 8.]]), 1.6, A([[0., 0., 0.]]), up=0., damp=.4, e=.05, mu=.25); return X[:, 0]
PX_ = _price()
@scene(K2, K3, fine=3)
def answers(c, T):
    v = WIDE; h3 = SAY[2][1]; f3 = 14.; x3 = DX - .1 - (T - (R3 - .50)) * f3; out3 = R3 - .50 < T and x3 > -5.; spits = [NO_ - .35, SL_A.T - SL_A.tf, SL_B.T - SL_B.tf, R3 - .50, LAND - .62]; busy = min(abs(T - s) for s in spits) < .13 or NO_ - .5 < T < NO_ - .02
    door(c, v, hatch=float(busy), eyes=0. if busy else 1., look=(-.8, -.1 + .5 * ease((T - LAND + .5) / .1)))
    ground(c, v); ALL.draw(c, v, T)
    if NO_ + .03 < T < R2 - .5: counter(c, 20, pop=math.exp(-(T - NO_ - .03) * 8), tone=1 - ease((T - R2 + .85) / .3))
    for run, info, sl in ((RUN_A, I_A, SL_A), (RUN_B, I_B, SL_B)):
        if run.t0 < T < info['hit'][0] + 1.: figure(c, v, run(held(T, info)), HR, at=(0, .03 * math.sin(T * 190) if 0 <= T - sl.T < STOP else 0.))
        sl.draw(c, v, T)
    if T > R3 - 1.:
        P = CAL(T); fl_ = ease((T - LAND) / .05); d0, d1 = DUCK; k = ease((T - d0) / .10) * (1 - ease((T - d1) / .12)); up_ = ease((T - LAND + .52) / .14); act(P, T, sq=((d1, 1.), (d1 + .09, 1.16), (d1 + .26, 1.))); P[G.HIP] -= .24 * k; P[LEAN] += .95 * k; P[TILT] += -.5 * k; P[G.AL] += 1.6 * k; P[G.AR] += 1.9 * k; P[G.LID] = k
        P[TILT] -= .62 * up_; P[LEAN] -= .12 * up_; P[G.EYZ] = .8 * up_; P[G.BROW] = -1.2 * up_
        if d1 + .1 < T < LAND - .45: P[G.AL], P[G.BL], P[G.AR], P[G.BR] = 2.6, -.4, -2.6, .4                                                 # both fists up: missed me
        if T < LAND: figure(c, v, P, HR)
        else:                                                                   # flat
            q = stand(XC, 0.); w_ = .5 * math.exp(-(T - LAND) * 9) * math.sin((T - LAND) * 40); pancake(c, v, XC * HR, .10 + .03 * w_, T)
    if out3: slab(c, v, (x3, .97 + .02 * math.sin(T * 30), .02), A(h3) * min(1, .2 + (T - R3 + .50) * 9), SAY[2][0])
    if LAND - .62 < T:
        h = PRICE[1]
        if T < LAND: u = (T - LAND + .62) / .62; x, z = lerp(DX - .3, .34, ease(u) ** .8), .9 + 5.6 * 4 * u * (1 - u) * .9 + (h[1] + .1 - .9) * u; s_ = min(1, .2 + u * 5)
        else: f = min(len(PX_) - 1.01, (T - LAND) * 48); a = int(f); x, z, r_ = PX_[a] * (1 - f + a) + PX_[a + 1] * (f - a); s_ = 1.
        slab(c, v, (x, z, 0. if T < LAND else r_), A(h) * s_, PRICE[0])
def pancake(c, v, x, z, T):
    """what is left of him: a flat smile with two eyes"""
    P = lambda a, b: v.px([(x + a, z + b)])[0]; w = 11; t = np.linspace(0, 2 * math.pi, 40); q = A([P(.62 * math.cos(a), .085 * math.sin(a)) for a in t]); c.fill(q, CARD); c.pen(q, WH, w, seed=60)
    for s in (-1, 1): e = P(.12 * s + .05, .13); c.fill(e + np.c_[np.cos(t) * 9, np.sin(t) * 12], WH)
# ---------------------------------------------------------------- 5  the boss level: twice the same spot
BIT, OVER = W_('bit', K6), W_('over', K6) + .10
RUN5, I5 = attempt(BIT - .40, hit=.40, seed=12); RUN6, I6 = attempt(OVER - .40, hit=.40, seed=14); NO5, NO6 = No(I5, v0=(-1.2, 2.2), spin=2.6), No(I6, v0=(-2.4, 1.4), spin=-2.)
@scene(K6, K7, fine=3)
def boss(c, T):
    v = WIDE; e = ease((T - W_('boss', K6) + .08) / .16); spit = max(1 - abs(T - n.T + n.tf) / .12 for n in (NO5, NO6)); door(c, v, hatch=1. if spit > 0 or e <= 0 else 0., eyes=e * (0. if spit > 0 else 1.), look=(-.8, -.1)); ground(c, v)
    for run, info, no in ((RUN5, I5, NO5), (RUN6, I6, NO6)):
        if run.t0 < T < no.T + 1.2: duel(c, v, T, run, info, no)
    if T > BIT: spot(c, v, NO5.p, ease((T - BIT - .12) / .2))
def spot(c, v, p, a, col=WH):
    """this one bit: a small cross stays in the air where it always ends"""
    for i, d in enumerate(((1, 1), (1, -1))): c.pen(v.px([p - A(d) * .17, p + A(d) * .17]), mix(CARD, col, .75), 11, cl(a * 2 - i), seed=70 + i)
# ---------------------------------------------------------------- 6  repeating it: hundreds of attempts at once, the pit fills
LIVE = (0, 1, 2, 4, 7, 12, 22, 60, 150, 250, 350, 450, 497, 498, 499)
def number(T): return next((n for t, n in ((N500, 500), (N400, 400), (N300, 300), (N200, 200), (N100, 100)) if T >= t - .03), 0)
@scene(K8, K9, fine=3)
def five_hundred(c, T):
    v = WIDE; m = money(); t = T - T500; P, j = m.runners(t); n = number(T); X, fly = m.blocks(t); mouth = np.any((m.at_[:, 0] - m.tf < t + .05) & (m.at_[:, 0] - m.tf > t - .08) & (m.kind == 0)) or np.any((m.t0 < t + .05) & (m.t0 > t - .08) & (m.kind == 1))
    door(c, v, hatch=1. if mouth else 0., eyes=0. if mouth else 1., look=(-.8, -.1)); live = np.isin(j, LIVE); crowd(c, v, P[~live], HR, .17 + .22 * ((j[~live] * 7919) % 97) / 97.)
    for p in P[live]: figure(c, v, p, HR)
    pile(c, v, m, t); ground(c, v)
    if n: counter(c, n, pop=math.exp(-(T - {100: N100, 200: N200, 300: N300, 400: N400, 500: N500}[n] + .03) * 7))
