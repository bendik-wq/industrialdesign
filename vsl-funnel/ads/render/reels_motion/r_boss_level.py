"""500 people said no. The reel is a level of a game: one gap, too wide to jump. Every attempt is hit by a NO in the air and both fall into the pit he sits in. 500 real NOs later the pit is full, level with the edge, and the next runner simply walks across.
Technique: ../lab/game_ink.py. Bakes: python3 ../longform/sims/game_ink_boss.py"""
import vert as V, motion as M, flow
import game_ink as G; from game_ink import *
from vert import at, end, cam                                              # (motion has an at() of its own)
A = np.array
PW, ZE, HR = 6.2, 4.1, 1.15                                                # the pit is so wide, the edge is so high on the screen, a runner is so tall (units)
DX, DW, DH = 7.32, 1.60, 2.48                                              # the door: middle, width, height (x = 0 is the left edge of the pit)
# ---------------------------------------------------------------- times, all from his words
W_ = lambda phrase, after=0., nth=0: at(phrase, nth, after)
def CUT(phrase, after=0.): """start of the clip in which he says this: the only places where the picture may jump"""; t = W_(phrase, after); return max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= t + .1)
K1, K2, K3, K4, K5, K6, K7 = CUT('and everyone'), CUT('Everyone tells you no'), CUT('And then you'), CUT('most men'), CUT('You remember'), CUT("you're up to the boss"), CUT('you just keep, keep')
K8, K9 = W_('like', K7) - .22, CUT('Keep fucking'); K10, K11 = W_('and you just', K9) - .02, CUT('The next')
N100, N200, N300, N400, N500 = W_('hundred'), W_('200'), W_('300'), W_('400'), W_('500', 20.)
T500 = N500 + .20                                                          # the moment the last block lies still
YES1, YES2 = W_('yes', K11), W_('yes', K11 + 2.)
WIDES = [(-9., K1), (K2, K3), (K4, K7), (K8, K9), (K10, 999.)]              # dark set; in between he is close, in daylight
M.lit = lambda T: 1. if any(a <= T < b for a, b in WIDES) else 0.
def scene(a, b, open_=1., **k):
    """a shot that starts and ends on a cut: full from its first frame, gone on its last. open_ = how long the shutter stays open (below 1 = crisper, for crowds and lettering in flight)"""
    def d(f):
        def g(c, t):
            T0 = round(c.T * F) / F                                             # the frame decides whether the shot is on, not the moments its shutter looks at
            if a <= T0 + 1e-4 < b: flow.still(c); f(c, T0 + (c.T - T0) * open_)
        g.__name__ = f.__name__; g = flow.shutter(k['fine'])(g) if k.get('fine') else g; g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .4, t1=b, fn=g, blur=False, dim=1., name=f.__name__, mod=f.__module__)); return f
    return d
SW, SN = .75, .95                                                           # his size in the level: when the pit fills it runs down behind him (100 NOs reach his shoulders, 200 his hair); nearer while there is one runner to look at
for t_, s_ in ((0., SW), (CUT('Because'), SN), (K1, V.S0), (K2, SN), (K3, V.S0), (K4, 1.), (K5, V.S0), (K6, SN), (K7, V.S0), (K8, SN), (K9, V.S0), (K10, SW)): cam(t_, s_, d=0)
cam(W_('incessantly') + .55, SW, d=2.0)                                       # the attempts pile up, the camera has to step back
WIDE = View(1., (PW / 2, 0), (0, ZE))
V.MUTE += [(CUT('Because') - .01, W_('Because') - .06), (K6 - .06, K6 - .01), (K7 - .01, K7 + .03), (K10 - .06, K10 - .01), (K1 - .01, W_('and everyone') - .06), (K2 - .01, W_('Everyone tells you no') - .06), (K4 - .01, W_('most men') - .06), (K5 - .01, W_('You remember') - .06), (K9 - .01, W_('Keep fucking') - .06), (K11 - .01, W_('The next') - .06)]       # no caption hangs over from the clip before
V.MUTE.append((W_("I don't want") - .10, K3 + .05))                         # what the owners say is written on what they throw
# ---------------------------------------------------------------- the level
def ground(c, v, deep=14., tone=1., left=-9., right=12.):
    """ledge, pit, ledge: one line, and it goes dark on the way down"""
    y0, y1, yc = v.px([(0, 0)])[0, 1], v.px([(0, -deep)])[0, 1], V.capy(c.T); f = lambda a: tone * float(np.interp(a, (0, 1), (1, .34))) * (1 - .82 * cl((170 - abs(y0 + (y1 - y0) * a - yc)) / 90)); w = 14 * min(1.7, v.k ** .5)
    line(c, v.px([(left, 0), (0, 0)]), w=w, tone=tone, seed=3); line(c, v.px([(0, 0), (0, -deep)]), w=w, tone=f, seed=4, light=True); line(c, v.px([(right, 0), (PW, 0)]), w=w, tone=tone, seed=5); line(c, v.px([(PW, 0), (PW, -deep)]), w=w, tone=f, seed=6, light=True)
def door(c, v, open_=0., hatch=0., eyes=0., look=(-.6, -.2), brow=1., tone=1., lid=0., hop=0.):
    """the door on the other side. In its hatch: a pair of eyes, and every NO comes out of there"""
    w, h, x0 = DW, DH, DX - DW / 2 + (.022 * math.sin(c.T * 95) if hatch >= .5 else 0.); k = 12 * min(1.6, v.k ** .5); q = lambda x, z: v.px([(x0 + x * w, hop + z * h)])[0]; col = mix(CARD, WH, tone); g = min(1, open_ * 1.6); fr = mix(col, GRN, g)
    if open_ > 0:                                                            # what is behind it: only light
        for i in range(20): u = i / 19; c.fill([q(.03 + .30 * u, 0), q(.03 + .30 * u, .97 - .28 * u), q(.97 - .30 * u, .97 - .28 * u), q(.97 - .30 * u, 0)], mix(CARD, mix(GRN, WH, .55 * u), min(1, open_ * 2) * (.26 + .66 * u ** .8)))
    a = open_ * 1.70; fx, sk = math.cos(a), .15 * math.sin(a); L = lambda x, z: q(.94 - (.88 - x * .88) * fx, .0 + z * .955 + (z - .5) * 2 * sk * (1 - x))                  # the leaf hangs on the right and swings toward us
    leaf = [L(0, 0), L(0, 1), L(1, 1), L(1, 0)]; c.pen([q(0, 0), q(0, 1), q(1, 1), q(1, 0)], fr, k, seed=31)
    c.fill(leaf, CARD if fx > 0 else mix(CARD, GRN, .22)); c.pen(leaf, fr, k * .62, seed=33); (abs(fx) < .97) and c.pen([L(0, 0), L(1, 0)], fr, k * .62, seed=34)
    if fx > .12:
        t = np.linspace(0, 6.3, 12); kn = L(.13, .43); r = 7.5 * v.k; c.pen(kn + np.c_[np.cos(t) * r * fx, np.sin(t) * r], col, k * .55, seed=35)
        hx0, hx1, z0, z1 = .20, .80, .575, .765; H_ = [L(hx0, z0), L(hx0, z1), L(hx1, z1), L(hx1, z0)]; c.outline(H_, col, k * .62, 1, seed=36)
        if hatch >= .5: c.pen([L(hx0 - .03, z1 + .015), L(hx1 + .03, z1 + .015)], col, k * 1.2, seed=38)                                     # flap up
        if eyes > .05:
            r = .052 * w * 200 * v.k
            for s in (-1, 1):
                e = L(.5 + s * .13 + look[0] * .05, (z0 + z1) / 2 + look[1] * .02 - .012); o = max(.12, 1 - lid) * eyes; t = np.linspace(0, 6.3, 14); c.fill(e + np.c_[np.cos(t) * r, np.sin(t) * r * 1.35 * o], col)
                if brow: b = e - (0, r * 2.0); c.pen([b + (-r * 1.5, brow * s * r * -.62), b + (r * 1.5, brow * s * r * .62)], col, k * .55, seed=40 + s)
        else: m0, m1 = L(hx0 + .08, (z0 + z1) / 2), L(hx1 - .08, (z0 + z1) / 2); hatch < .5 and c.pen([m0, m1], mix(CARD, col, .55), k * .5, seed=39)
def counter(c, n, pop=0., tone=1., yes=False, z=8.15, x=0.):
    """the score, written the way games write it: the thing, times, how many"""
    s = 1 + .10 * pop; word_ = 'YES' if yes else 'NO'; col = GRN if yes else RED; v = View(s, (0, 0), (x, z)); bw = 1.35 if yes else 1.12; txt = f'×{n}'; tw = c_width(txt, .92); tot = bw + .28 + tw; x0 = -tot / 2; b = A([[x0 + bw / 2, 0, 0.]])
    bricks(c, v, b, A([[bw / 2, .40]]), A([tone]), text=word_, w=11, col=col); c.say(txt, (x + (x0 + bw + .28) * s, 0, z), .92 * s, 1, mix(CARD, WH, tone), align='l')
def c_width(text, size, z=150): a, _ = M.lettering(text.upper(), z); return size * a.shape[0] / (z * 1.36) * a.shape[1] / a.shape[0]
_MO = {}
def money(name='boss_money'):
    if name not in _MO: _MO[name] = Money(name)
    return _MO[name]
_GR = np.random.default_rng(8).normal(1, .07, 600)
def deepness(X):
    """how bright a block is that lies at X: the pit gets darker toward him, and at its walls"""
    x = X[:, 0]; return np.interp(X[:, 1], (-14, -7, -1.6, 0), (.20, .40, .62, .82)) * (1 - .24 * np.exp(-np.maximum(0, np.minimum(x, PW - x) - .2) / .45)) * _GR[:len(X)]
def quiet(c, v, X, tone):
    """blocks behind his caption step back"""
    y = v.px(X[:, :2])[:, 1]; x = v.px(X[:, :2])[:, 0]; d = np.abs(y - V.capy(c.T)); return tone * (1 - .74 * np.clip((230 - d) / 120, 0, 1) * np.clip((960 - np.abs(x - 1080)) / 160, 0, 1))
def ground_of(c, v, X, H, lies):
    """dark mortar behind everything that lies still, from the floor up to its surface: the room never shows through a gap between two crooked blocks"""
    i = np.flatnonzero(lies & np.isfinite(X[:, 0]))
    if len(i) < 3: return
    u = np.linspace(0, PW, 90); a = np.abs(X[i, 2] - np.pi * np.round(X[i, 2] / np.pi)); hx, hz = H[i, 0] * np.cos(a) + H[i, 1] * np.sin(a), H[i, 0] * np.sin(a) + H[i, 1] * np.cos(a); on = np.abs(u[:, None] - X[i, 0]) < hx; top = np.where(on, X[i, 1] + hz * np.where(a > .12, .35, 1.), -99.).max(1); top = np.where(top < -90, X[i, 1].min(), top) - .03; c.fill(v.px(np.r_[[(0, -16.)], np.c_[u, top], [(PW, -16.)]]), mix(CARD, RED, .045))
def pile(c, v, m, t, only=None, w=6., lone=False):
    """all blocks at sim second t. lone = everybody lies still already and only the last one is on its way"""
    X, fly = m.blocks(t)
    if lone: i = m.order[-1]; Y, _ = m.blocks(max(t, .9)); Y[i] = X[i]; X, fly = Y, (np.arange(m.n) == i) & fly
    fly = fly | (X[:, 1] - m.T[-1][:, 1] - m.up > .10)                     # (it lies when it lies, not when it was due)
    age = t - m.land; tone = np.where(fly, .74, np.interp(age, (0, .5), (1.05, 1.)) * deepness(X)); tone = quiet(c, v, X, tone); sz = np.where(fly, m.size(t), 1.)[:, None]; ground_of(c, v, X, m.H, ~fly); bricks(c, v, X, m.H * sz, tone if only is None else tone * only, w=w, inset=.018, apart=fly, mortar=True); return X
# ---------------------------------------------------------------- 1  500 people have said no to me in a row, and back to the start
RW0, RW1 = K1 * 0 + W_('Because') - .06, W_('people get') + .05              # the rewind
def wind(T): """sim second shown at reel second T: the last block lands at .26, then everything runs backwards, slowly at first"""; return min(.9, T - .26) if T < RW0 else lerp(.9, -9.9, (lambda u: u * u * (3 - 2 * u) * .35 + .65 * u ** 1.7)(cl((T - RW0) / (RW1 - RW0))))
GO1, GO2 = W_('20 people') - .42, W_('20 doors') + .02                       # take-offs
back_ = lambda T: keys(T, (0, -1.15), (RW1 + .25, -1.15), (RW1 + .95, -.30), (W_('you', RW1) - .25, -.30), (GO1 - .75, -1.72))
WAIT = stroll(back_, 0, GO1, face=lambda T: 1)
RUN1, I1 = attempt(GO1, hit=.40, x0=-1.72, seed=4); RUN2, I2 = attempt(GO2, hit=.42, seed=5)
HATCH = A((DX - .27, DH * .67))
class No:
    """one NO in the open: out of the hatch, into him (both stand still for two frames), down into the pit"""
    def __init__(s, info, size=(.36, .25), v0=(-1.6, 1.8), spin=2.2, speed=12.5): s.T, x, z = info['hit']; s.p = A((x * HR + .36, z * HR + .46)); s.q = HATCH; s.tf = np.hypot(*(s.p - s.q)) / speed; s.v, s.w, s.size = v0, spin, size
    def at(s, T):
        if T < s.T - s.tf or T > s.T + 1.8: return None
        if T < s.T: u = (T - s.T) / s.tf + 1; return (*(s.q + (s.p - s.q) * u + (0, .7 * u * (1 - u))), .08 * math.sin(u * 7), min(1, .35 + u * 3))
        t = max(0., T - s.T - STOP); return s.p[0] + s.v[0] * t, s.p[1] + s.v[1] * t - 16.5 * t * t, s.w * t, 1.
STOP = .075
def held(T, info): """hit stop: his clock stands still for two frames when it hits"""; t = info['hit'][0]; return T if T < t + .01 else max(t + .01, T - STOP)
def duel(c, v, T, clip, info, no, col=WH):
    P = clip(held(T, info)); shake = .03 * math.sin(T * 190) if info['hit'][0] <= T < info['hit'][0] + STOP else 0.; figure(c, v, P, HR, col, at=(0, shake)); q = no.at(T)
    if q: bricks(c, v, A([[q[0], q[1], q[2]]]), A([no.size]) * q[3], A([1.]), w=8, inset=0.)
    drops(c, v, no.p - (.2, 0), T - no.T)
def drops(c, v, p, age, n=9, seed=0):
    """ink thrown off by a hit"""
    if not 0 <= age < .42: return
    g = np.random.default_rng(seed + 3); e = 1 - (1 - age / .42) ** 2.4
    for i in range(n): a = g.uniform(-.2, 1.9) + math.pi * .35; s = g.uniform(.35, .95); d = A((math.cos(a), math.sin(a))); f = lambda e, t: p + d * s * e - (0, 3.2 * t * t); q = v.px([f(max(0, e - .22), max(0, age - .05)), f(e, age)]); c.pen(q, WH, g.uniform(7, 13) * (1 - age / .42) ** .6, seed=i, wob=.2)
NO1, NO2 = No(I1), No(I2, v0=(-2.2, 1.2), spin=-1.8)
@scene(0, K1, fine=3, open_=.6)
def full_pit(c, T):
    v = WIDE; m = money(); t = wind(T); T1, T2 = NO1.T, NO2.T; gone = T >= RW1
    if not gone:
        if T >= RW0: P, j = m.runners(t); crowd(c, v, P, HR, .16 + .2 * ((j * 7919) % 97) / 97.)
        pile(c, v, m, t, lone=T < RW0)
    spit = max([0.] + [1 - abs(T - n.T + n.tf) / .12 for n in (NO1, NO2)]); door(c, v, hatch=1. if spit > 0 else 0., eyes=ease((T - RW1) / .3) * (1 - ease((spit) * 3)), look=(-.8, -.1))
    ground(c, v); gone and dead(c, v, T)
    if T < RW0 + .5: counter(c, 500, pop=.8 * math.exp(-max(0, T - .26) * 7) if T > .26 else 0., tone=1 - ease((T - RW0) / .45))
    if T < GO1 - .3: figure(c, v, act(WAIT(T), T, tilt=((0, .28), (RW0, .28), (RW0 + .4, .0), (RW1 + .8, .0), (RW1 + 1.15, .62), (W_('is', RW1) + .15, .62), (W_('is', RW1) + .4, 0.)), add_hip=((GO1 - .62, 0.), (GO1 - .5, -.07), (GO1 - .38, 0.)), mouth=((0, 0.), (1, 0.))), HR)
    elif T < T1 + 1.2: duel(c, v, T, RUN1, I1, NO1)
    if T > GO2 - 1. and T < T2 + 1.2: duel(c, v, T, RUN2, I2, NO2)
def dead(c, v, T, tone=.6, r=.12, more=None):
    """every place where he was hit keeps a small cross, the way games mark where you died"""
    P = [p for t, p in DEAD if t < T - .10] + ([] if more is None else list(more)); old = []
    for i, p in enumerate(P):
        if any(np.hypot(*(p - o)) < .27 for o in old): continue             # (not twice on the same spot: marks, not a scribble)
        old.append(p)
        q = v.px([p])[0]; k = r * 200 * v.k * (1 + .5 * max(0., 1 - (T - DEAD[i][0] - .10) / .2) if i < len(DEAD) else 1)
        for j, d in enumerate(((1, 1), (1, -1))): c.pen([q - A(d) * k, q + A(d) * k], mix(CARD, RED, tone), 7, seed=i * 2 + j, wob=.3)
DEAD = [(NO1.T, NO1.p - (.30, 0)), (NO2.T, NO2.p - (.30, 0))]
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
ALL = Salvo(18, NO_ + .02); DEAD += [(d[2].T, d[2].p - (.30, 0)) for d in ALL.D]
# ---------------------------------------------------------------- 3  what the owners say
R1, R2, R3, R4 = W_('sell', K2) + .06, W_('you', W_('Who are')) + .06, W_('money') + .02, W_('million') + .02
SAY = [("I DON'T WANT|TO SELL", (1.70, .73), R1), ('WHO ARE YOU?', (1.76, .52), R2), ("WHERE'S|YOUR MONEY?", (1.62, .72), R3), ('$10M', (1.62, .98), R4)]
WALLS = [[-5., -8., 5., 8.], [PW + 5., -8., 5., 8.]]
def along(X, t): f = min(len(X) - 1.01, max(0., t) * 48); a = int(f); return X[a] * (1 - f + a) + X[a + 1] * (f - a)
def slab(c, v, X, h, text, tone=1., col=RED): bricks(c, v, A([X]), A([h]), A([tone]), text=text, w=11 * min(1.4, v.k ** .5), inset=0., col=col, full=1.5)
class Slab:
    """a big NO with his own words on it: it does not stop when it hits. After the hit a real heavy box between real walls"""
    def __init__(s, k, info, v0=(-4.2, .6), spin=1.2): s.text, h, s.T = SAY[k]; s.h = A(h); x, z = info['hit'][1:]; s.p = A((x * HR + .22 + h[0], z * HR + .55)); s.tf = np.hypot(*(s.p - HATCH)) / 14.; s.X = G.settle([[*s.p, 0.]], [[*v0, spin]], [h], WALLS, 1.8, e=.1, mu=.3)[:, 0]
    def at(s, T):
        if T < s.T - s.tf or T > s.T + 1.6: return None
        if T < s.T: u = (T - s.T) / s.tf + 1; return (*(HATCH + (s.p - HATCH) * u + (0, .5 * u * (1 - u))), .03 * math.sin(u * 6), min(1, .16 + u * 1.9))
        return (*along(s.X, T - s.T - STOP), 1.)
    def draw(s, c, v, T):
        q = s.at(T)
        if q: slab(c, v, q[:3], s.h * q[3], s.text)
RUN_A, I_A = attempt(R1 - .36, hit=.36, press=-.2, seed=8); RUN_B, I_B = attempt(R2 - .34, hit=.34, press=-.12, seed=9); SL_A, SL_B = Slab(0, I_A), Slab(1, I_B, v0=(-4.6, 1.0), spin=-1.4); DEAD += [(x.T, x.p - (x.h[0], 0)) for x in (SL_A, SL_B)]
# the third one stops. The question hangs in the air before him, he turns out his pockets ... he looks after it as it drops, and does not see the price coming down
XC = -.62; ASK, DROP, LAND = W_("Where's") - .10, W_('10 million') - .16, R4; CAL = stroll(lambda T: keys(T, (0, -5.6), (R3 - .98, -5.6), (R3 - .32, XC), (DROP + .06, XC), (DROP + .26, XC + .22)), R3 - 1., K3 + .3, face=lambda T: 1)
HANG = A((SAY[2][1][0] + .30, 1.16)); FALLS = G.settle([[*HANG, 0.]], [[0., 0., -.5]], [SAY[2][1]], WALLS, 1.4)[:, 0]; PRICE = SAY[3]; CRUSH = G.settle([[.44, PRICE[1][1] + .10, .02]], [[0., -9., .3]], [PRICE[1]], WALLS, 1.6, damp=.4, e=.05, mu=.25)[:, 0]
@scene(K2, K3, fine=3, open_=.6)
def answers(c, T):
    v = WIDE; spits = [NO_ - .35, SL_A.T - SL_A.tf, SL_B.T - SL_B.tf, ASK, LAND - .62]; busy = min(abs(T - s) for s in spits) < .13 or NO_ - .5 < T < NO_ - .02
    door(c, v, hatch=float(busy), eyes=0. if busy else 1., look=(-.8, -.1)); ground(c, v); dead(c, v, T); ALL.draw(c, v, T)
    if NO_ + .03 < T < R1 - .1: counter(c, 20, pop=math.exp(-(T - NO_ - .03) * 8), tone=1 - ease((T - R1 + .55) / .3))
    for run, info, sl in ((RUN_A, I_A, SL_A), (RUN_B, I_B, SL_B)):
        if run.t0 < T < info['hit'][0] + 1.: figure(c, v, run(held(T, info)), HR, at=(0, .03 * math.sin(T * 190) if 0 <= T - sl.T < STOP else 0.))
        sl.draw(c, v, T)
    if ASK < T < DROP + 1.2:                                                # where's your money?
        h = SAY[2][1]; u = T - ASK; q = land_(u / .26); X = (*(HATCH + (HANG - HATCH) * q + (0, .04 * math.sin(u * 9) * cl(u * 3))), .05 * math.exp(-u * 5) * math.sin(u * 26)) if T < DROP else along(FALLS, T - DROP); slab(c, v, X, A(h) * min(1, .16 + u * 6), SAY[2][0])
    if R3 - 1. < T < LAND:
        P = CAL(T); r = ease((T - ASK - .16) / .10) * (1 - ease((T - R3) / .2)); k = ease((T - R3 + .02) / .16) * (1 - ease((T - DROP) / .16)); d = ease((T - DROP - .06) / .16); P[LEAN] += -.24 * r + .30 * d; P[TILT] += -.10 * r + .22 * k + .62 * d; P[G.AL] += .9 * r + 1.15 * k; P[G.AR] -= .7 * r + 1.25 * k; P[G.BL] = lerp(P[G.BL], .75, k); P[G.BR] = lerp(P[G.BR], -.75, k); P[G.HIP] -= .03 * k; P[G.EYZ] -= .9 * d; P[G.BROW] = -1. * max(r, k); figure(c, v, P, HR)
    if T >= LAND: pancake(c, v, (XC + .22) * HR, .10 + .015 * math.exp(-(T - LAND) * 9) * math.sin((T - LAND) * 40), T)
    if T > LAND - .62:
        h = PRICE[1]
        if T < LAND: u = (T - LAND + .62) / .62; X = (lerp(HATCH[0], .44, ease(u) ** .8), HATCH[1] + 5.4 * 4 * u * (1 - u) * .9 + (h[1] + .1 - HATCH[1]) * u, 0.); s_ = min(1, .2 + u * 5)
        else: X, s_ = along(CRUSH, T - LAND), 1.
        slab(c, v, X, A(h) * s_, PRICE[0])
def land_(x): """fast out of the hatch, a little too far, back"""; x = cl(x); return 1 - (1 - x) ** 3 * math.cos(x * 4.2) if x < 1 else 1.
def pancake(c, v, x, z, T):
    """what is left of him: a flat smile with two eyes"""
    P = lambda a, b: v.px([(x + a * 1.3, z + b * 1.3)])[0]; w = 13; t = np.linspace(0, 2 * math.pi, 40); q = A([P(.62 * math.cos(a), .085 * math.sin(a)) for a in t]); c.fill(q, CARD); c.pen(q, WH, w, seed=60)
    for s in (-1, 1): e = P(.12 * s + .05, .13); c.fill(e + np.c_[np.cos(t) * 12, np.sin(t) * 16], WH)
# ---------------------------------------------------------------- 5  the boss level: twice the same spot
BIT, OVER = W_('bit', K6), W_('over', K6) + .10
RUN5, I5 = attempt(BIT - .40, hit=.40, x0=-1.72, seed=12); RUN6, I6 = attempt(OVER - .40, hit=.40, seed=14); NO5, NO6 = No(I5, v0=(-1.2, 2.2), spin=2.6), No(I6, v0=(-2.4, 1.4), spin=-2.); DEAD += [(x.T, x.p - (.30, 0)) for x in (NO5, NO6)]
TB = W_('boss', K6) + .24; WAIT5 = stroll(lambda T: keys(T, (0, -.72), (TB, -.72), (TB + .22, -1.05), (BIT - 1.75, -1.05), (BIT - .98, -1.72)), K6 - .1, BIT, face=lambda T: 1)
@scene(K6, K7, fine=3, open_=.6)
def boss(c, T):
    v = WIDE; e = ease((T - W_('boss', K6) + .08) / .16); spit = max(1 - abs(T - n.T + n.tf) / .12 for n in (NO5, NO6)); door(c, v, hatch=1. if spit > 0 or e <= 0 else 0., eyes=e * (0. if spit > 0 else 1.), look=(-.8, -.1), hop=hop_(T - W_('boss', K6) + .02)); ground(c, v); dead(c, v, T)
    if T < RUN5.t0:                                                         # he stands there, tired. The boss lands, he jumps
        P = WAIT5(T); j = cl((T - TB) / .24); P[PZ] += .22 * 4 * j * (1 - j); P[FLZ] += .22 * 4 * j * (1 - j); P[FRZ] += .22 * 4 * j * (1 - j); k = ease((T - TB) / .08) * (1 - ease((T - TB - .5) / .3)); P[G.AL] += 1.9 * k; P[G.AR] -= 1.7 * k; P[TILT] += .30 * (1 - ease((T - TB) / .1)); P[LEAN] += .10 * (1 - ease((T - TB) / .1)); P[G.HIP] -= .06 * ease((T - BIT + .92) / .12) * (1 - ease((T - BIT + .80) / .08)); figure(c, v, P, HR)
    for run, info, no in ((RUN5, I5, NO5), (RUN6, I6, NO6)):
        if run.t0 < T < no.T + 1.2: duel(c, v, T, run, info, no)
    if T > BIT + .1: ring(c, v, [p for _, p in DEAD], out(cl((T - BIT - .14) / .5), 2))
def hop_(t):
    """something heavy jumps once and lands"""
    return max(0., .30 * 4 * (t / .26) * (1 - t / .26)) if 0 < t < .26 else max(0., .05 * 4 * ((t - .26) / .11) * (1 - (t - .26) / .11)) if .26 <= t < .37 else 0.
def ring(c, v, P, a, pad=.42):
    """this one bit: the pen goes round all the places where it always ends"""
    P = A(P); m = np.median(P, 0); r = np.percentile(np.abs(P - m), 92, 0) + pad; t = np.linspace(1.9, 1.9 - 2 * math.pi * 1.06, 60); k = 1 + .05 * np.linspace(0, 1, 60); c.pen(v.px(np.c_[m[0] + r[0] * k * np.cos(t), m[1] + r[1] * k * np.sin(t)]), WH, 14, a, seed=77)
# ---------------------------------------------------------------- 6  repeating it: hundreds of attempts at once, the pit fills
LIVE = (0, 1, 2, 4, 7, 12, 22, 60, 150, 250, 350, 450, 499)
FLIP = {100: N100 - .02, 200: N200 - .02, 300: N300 - .02, 400: N400 - .02, 500: T500}          # the last one counts when it lands
def number(T): return max([n for n, t in FLIP.items() if T >= t] or [0])
@scene(K8, K9, fine=3, open_=.42)
def five_hundred(c, T):
    v = WIDE; m = money(); t = T - T500; P, j = m.runners(t); n = number(T); X, fly = m.blocks(t); mouth = np.any((m.at_[:, 0] - m.tf < t + .05) & (m.at_[:, 0] - m.tf > t - .08) & (m.kind == 0)) or np.any((m.t0 < t + .05) & (m.t0 > t - .08) & (m.kind == 1))
    door(c, v, hatch=1. if mouth else 0., eyes=0. if mouth else 1., look=(-.8, -.1)); live = np.isin(j, LIVE); old = 1 - ease((T - W_('repeating', K7) - .3) / 1.6)
    if old > .02: dead(c, v, T, tone=.6 * old, more=[A((x, z)) for th, x, z in m.hit[:60] if th < t - .1])
    crowd(c, v, P[~live], HR, .17 + .22 * ((j[~live] * 7919) % 97) / 97.)
    for p in P[live]: figure(c, v, p, HR)
    pile(c, v, m, t); ground(c, v)
    if n: counter(c, n, pop=math.exp(-(T - FLIP[n]) * 7))
# ---------------------------------------------------------------- 7  he stops, looks down, tests it, walks
KC, REJ = 1.9, [W_('rejected', K10 - .5, i) for i in range(3)]               # close on the edge; three times "rejected", three steps
NEAR = View(KC, (1.65, 0), (0, 2.4)); ST0 = K10 + .62
def tops(m):
    """the road he will walk on: height of the pile at x, from the blocks as they really lie"""
    X, _ = m.blocks(1.5); up = X[:, 1] + m.H[:, 1]; i = np.flatnonzero(up > -.30)
    def f(x):
        if x < 0 or x > PW: return 0.
        k = i[np.abs(X[i, 0] - x) < m.H[i, 0] + .02]; return float(up[k].max()) if len(k) else 0.
    return f
_TP = {}
def road(x):
    if 'f' not in _TP: f = tops(money()); u = np.linspace(-.5, PW + .5, 400); _TP['f'] = (u, np.convolve(np.pad([f(a) for a in u], 6, 'edge'), np.ones(13) / 13, 'valid'))
    return float(np.interp(x, *_TP['f']))
COME = stroll(lambda T: keys(T, (0, -3.6), (K10 + .04, -3.6), (ST0, -.16)), K10 - .2, K11 + .2, face=lambda T: 1)
def testing(T):
    """by hand: the feet, the look, the weight"""
    z = lambda x: road(x * HR) / HR; a, b, d = REJ; P = COME(T)
    fr = step(T, -.09, 0., (a - .30, a, .25, z(.25), .22), (a + .12, a + .26, .25, z(.25), .11), (a + .62, a + .86, -.06, 0., .10), (b - .26, b, .36, z(.36), .17), (d + .24, d + .50, 1.02, z(1.02), .13)); fl = step(T, -.23, 0., (b + .20, b + .48, .22, z(.22), .12), (d - .26, d, .70, z(.70), .14))
    if T > ST0 + .15: P[FRX], P[FRZ], P[FLX], P[FLZ] = *fr, *fl; P[G.TL] = P[G.TR] = 0.
    x = keys(T, (ST0 + .1, -.16), (a - .3, -.17), (a, -.07), (a + .55, -.07), (a + .9, -.15), (b - .3, -.14), (b + .05, .04), (b + .5, .28), (d - .3, .30), (d + .05, .56), (d + .55, .88)); P[PX] = x if T > ST0 + .1 else P[PX]; base = z(x) if x > .1 else 0.; P[PZ] = base if T > ST0 + .1 else P[PZ]
    act(P, T, tilt=((ST0 + .05, P[TILT]), (ST0 + .30, .70), (a + .28, .70), (a + .50, -.12), (b - .42, -.12), (b - .20, .55), (b + .25, .5), (b + .55, .0), (d - .30, .0), (d - .1, .35), (d + .2, .05)), eyx=((ST0, .5), (ST0 + .3, .3), (a + .5, .8), (b - .3, .3), (d, .6)), brow=((ST0 + .2, 0.), (ST0 + .4, .5), (a + .3, .5), (a + .5, -1.1), (b - .4, -1.1), (b, .3), (d, 0.)))
    P[LEAN] += keys(T, (ST0 + .1, 0.), (ST0 + .32, .20), (a + .28, .16), (a + .5, -.04), (b - .3, 0.), (b, .10), (b + .4, 0.), (d - .2, 0.), (d, .08), (d + .3, .03)); sink = ease((T - b) / .12) * (1 - ease((T - b - .22) / .25)) + .7 * ease((T - b - .62) / .09) * (1 - ease((T - b - .74) / .12)); P[G.HIP] -= .055 * sink + .02 * (1 if T > ST0 else 0) + .055 * ease((T - a + .3) / .28) * (1 - ease((T - a - .6) / .2))
    w = max(0., 1 - abs(T - ST0 + .10) / .26); P[G.AL] += w * (1.9 + .8 * math.sin(T * 26)); P[G.AR] += w * (1.6 + .8 * math.cos(T * 26)); k = ease((T - b + .25) / .2) * (1 - ease((T - b - .5) / .3)); P[G.AL] += .9 * k; P[G.AR] -= .9 * k     # arms out for balance
    return P
def dips(T, X, m, feet):
    """the blocks under his feet give a little and hold"""
    X = X.copy()
    for x, z, w in feet:
        d = np.abs(X[:, 0] - x) / m.H[:, 0]; k = (X[:, 1] > -.5) * np.clip(1.5 - d, 0, 1) * w; X[:, 1] -= .030 * k; X[:, 2] -= .05 * k * np.sign(x - X[:, 0]) * np.clip(d, 0, 1)
    return X
def road_ink(c, v, X, m, w=6., tone=1.): b = deepness(X) * tone; ground_of(c, v, X, m.H, np.ones(m.n, bool)); bricks(c, v, X, m.H, quiet(c, v, X, b), w=w, inset=.018, mortar=True)
@scene(K10, K11, fine=3)
def testing_it(c, T):
    v = NEAR; m = money(); X, _ = m.blocks(1.5); P = testing(T); a, b, d = REJ; press = lambda t: ease((T - t) / .07) - .35 * ease((T - t - .07) / .2)
    f = [(P[FRX] * HR, 0, (.45 * press(a) if T < a + .62 else 1.0 * press(b)) if P[FRX] > .02 and P[FRZ] < .06 else 0.), (P[FLX] * HR, 0, .8 if P[FLX] > .02 and P[FLZ] < .06 else 0.)]; road_ink(c, v, dips(T, X, m, f), m, w=9.); ground(c, v); figure(c, v, P, HR)
# ---------------------------------------------------------------- 8  the next one's a yes
X0_, XE = 1.18, (DX - DW / 2 - .74) / HR                                            # he comes out of the last step ... and stops before the door
RUN8 = stroll(lambda T: keys(T, (K11 - .4, X0_ - .5), (K11, X0_), (K11 + .42, X0_ + .75), (YES1 + .16, XE - .25), (YES1 + .52, XE)), K11 - .1, 63., ground=lambda x: road(x * HR) / HR, face=lambda T: 1)
GIFT, GOT = W_("I'm", K11) - .10, W_('get a', K11) + .02                      # a YES comes out of the door ... he gets it
YH = A((.76, .46))
@scene(K11, 999., fine=3)
def yes(c, T):
    v = WIDE; m = money(); X, _ = m.blocks(1.5); q = max(0, T - YES1 - .34); o = ease((T - YES1 + .06) / .40) + .05 * math.sin(7 * q) * math.exp(-6 * q); lit = ease((T - YES1 - .04) / .75); road_ink(c, v, X, m, tone=1 - .45 * lit)
    door(c, v, open_=o, eyes=1. if T < YES1 - .06 else 0., look=(-.8, -.1), brow=lerp(1., -1., ease((T - YES1 + .42) / .2))); ground(c, v)
    if lit > 0:                                                             # the light runs back over the road he came on
        c.glow((DX - PW / 2 - .2, -.8, ZE + .9), 4.6, GRN, .55 * lit); x = np.linspace(DX - DW / 2, lerp(DX - DW / 2, -2.4, lit), 90); z = np.array([road(a) for a in x]) + .012; line(c, v.px(np.c_[x, z]), GRN, 15, tone=lambda a: min(1., (1 - a) ** 1.2 * 1.15) * (.35 + .65 * lit), seed=5, light=True)
    P = RUN8(T); u = T - GOT; j = sum(4 * h_ * x * (1 - x) for t0, d, h_ in ((YES2 + .02, .24, .16), (YES2 + .30, .20, .09)) for x in [cl((T - t0) / d)]); P[PZ] += j; P[FLZ] += j; P[FRZ] += j; k = ease((u + .20) / .20); P[TILT] -= .30 * ease((T - YES1 - .30) / .25) * (1 - .6 * k); P[G.BROW] = -1.; P[G.AL] = lerp(P[G.AL], 2.72, k); P[G.AR] = lerp(P[G.AR], 3.35, k); P[G.BL] = lerp(P[G.BL], .18, k); P[G.BR] = lerp(P[G.BR], -.22, k); w = math.exp(-u * 8) * math.sin(u * 20) if u > 0 else 0.; P[G.HIP] -= .09 * w * (u > 0) + .05 * k * (1 - ease(u / .2)); P[SQ] -= .08 * w; P[LEAN] *= 1 - k
    if T > GIFT:
        up_ = A((P[PX] * HR, P[PZ] * HR + 1.30 * HR - .10 * w * (u > 0))); p1 = up_ + (0, YH[1]); p0 = A((DX - .05, .70)); e = ease((T - GIFT) / (GOT - GIFT)); p = p0 + (p1 - p0) * e + (0, .42 * math.sin(math.pi * e) * (1 - e * .4)) if T < GOT else p1; s_ = min(1, .25 + 1.1 * ease((T - GIFT) / .4)); hands = None if k < .02 else [lerp(A(h), p + (d * YH[0] * .55, -YH[1]), k) for d, h in ((-1, G.body(P)['hl'][0] * HR), (1, G.body(P)['hr'][0] * HR))]
        figure(c, v, P, HR, hold=hands); bricks(c, v, A([[p[0], p[1], .05 * math.sin(T * 3) * (T < GOT)]]), A([YH]) * min(1., s_), A([1.]), text='YES', w=11, inset=0., col=GRN)
    else: figure(c, v, P, HR)
    counter(c, 500, tone=1 - .55 * lit)
# ---------------------------------------------------------------- 4b  the runner on his real shoulder
HS = 150.                                                                  # how tall he is there, in pixels of the footage
_SH = {}
def shoulder(T):
    """his real shoulder at reel second T as ground: (view whose unit is one body height, u = 0 at the left edge of the picture; ground(u); neck(u, h) = where jaw or neck begins, h above the ground at u)"""
    if not _SH: _SH.update({k: v for k, v in np.load(M.LF + '/sims/boss_shoulder.npz').items()})
    i = int(np.clip(V._i(T) - _SH['a'], 0, len(_SH['ground']) - 1)); g, (dx, dy), e = _SH['ground'][i], _SH['shift'][i], _SH['edge'][i]; xs, ys = _SH['xs'], _SH['ys']; v = M.VIEW(T); s = v[0, 0]; x0, y0 = 1360., 1600.; f = lambda u: (y0 - float(np.interp(x0 + u * HS, xs, g))) / HS; n = lambda u, h: (float(np.interp(y0 + dy - HS * (f(u) + h), ys, e)) - x0 - dx) / HS
    return View(s * HS / 200, (0, 0), ((s * (x0 + dx) + v[0, 2] - M.W / 2) / 200, (M.H / 2 - (s * (y0 + dy) + v[1, 2])) / 200)), f, n
T5 = dict(bonk=W_('games') - .02, up=W_('be stuck') - .34, push=W_('stuck', K5) - .02, end=W_('level', K5) + .22, six=W_('six', K5), head=W_('headache') - .16, food=W_('hungry') - .12); K5b, K5c = CUT('you would be'), CUT('maybe'); _run5 = {}
def little(T):
    """what the runner does up there"""
    Q = round(T * F) / F; _, g, n = shoulder(T); z = lambda u: g(min(u, 2.95)) - .02; b, e = T5['bonk'], T5['end']; q = T - b; UB = shoulder(b)[2](2.75, .8) - .21; US = UB - .80
    st = lambda u, d=1, **k: stand(u, z(u), d, **{**dict(flz=z(u - .07 * d), frz=z(u + .07 * d)), **k}); si = lambda u, d=1, **k: sit(u, z(u) + .02, d, **{**dict(flz=z(u + .36 * d) + .02, frz=z(u + .29 * d) + .02), **k})
    if Q < b + .02:                                                         # he comes running over the shoulder, full of plans
        if not _run5: _run5['c'] = stroll(lambda t: max(-1.4, UB - 4.9 * (b - t)), K5 - .1, b + .4, ground=z, face=lambda t: 1)
        return _run5['c'](T)
    if Q < K5b - .001:                                                      # bonk: his neck is a wall. He bounces off and sits down hard
        hit_ = stand(UB, z(UB), sq=.80, hip=.36, lean=-.06, tilt=-.35, al=1.2, ar=1.0, bl=.6, br=.6, flx=UB - .12, flz=z(UB - .12), frx=UB + .14, frz=z(UB) + .08, lid=1.); fly = stand(UB - .45, z(UB - .45) + .20, hip=.30, lean=-.55, tilt=.35, al=2.2, ar=1.8, bl=.2, br=.2, flx=UB - .08, flz=z(UB - .4) + .28, frx=UB - .14, frz=z(UB - .4) + .16, lid=1.); P = poses(T, (b, hit_), (b + .17, fly, .11), (b + .33, si(US, lid=1., tilt=.25), .14)); w = math.exp(-(q - .33) * 9) if q > .33 else 0; P[SQ] -= .20 * w; P[TILT] += .16 * math.sin((q - .5) * 26) * (ease((q - .48) / .1) * (1 - ease((q - .95) / .2))); return P
    if Q < K5c - .001:                                                      # he looks down at him, he looks up at him. Then he pushes: the head gives way ... and that was all
        t = T5['push']; pu = lambda u: stand(u, z(u), hip=.33, lean=.62, tilt=-.42, al=1.12, ar=.94, bl=.35, br=.40, flx=u - .42, flz=z(u - .42), frx=u - .25, frz=z(u - .25), brow=.9)
        uh = n(US + .5, .45) - .47; ue = n(US + .5, .45) - .47; P = poses(T, (K5b, si(US, tilt=-.46, eyx=.7, eyz=1.0, brow=-1., lean=-.22, al=-.5, bl=-.1, ar=-.62, br=-.1)), (T5['up'] + .02, st(US - .05, hip=.26, lean=.35), .24), (t - .02, pu(uh), .22), (e + .06, stand(ue + .05, z(ue + .05), hip=.35, lean=.42, tilt=.35, al=-.35, ar=-.30, bl=.1, br=.1, flx=ue - .19, flz=z(ue - .19), frx=ue - .06, frz=z(ue - .06), lid=1.), .28)); k = ease((T - t) / .12) * (1 - ease((T - e + .22) / .2))
        if k > 0:                                                           # the feet run and slip
            f = (T - t) * 3.4; u = P[PX]
            for o, X, Zz in ((0., FLX, FLZ), (.5, FRX, FRZ)): r = (f + o) % 1; x = u - .08 - r if r < .62 else u - .70 + .62 * ease((r - .62) / .38); P[X] = P[X] * (1 - k) + x * k; P[Zz] = P[Zz] * (1 - k) + (z(x) + (0. if r < .62 else .10 * math.sin(math.pi * (r - .62) / .38))) * k
            P[LEAN] += .05 * k * math.sin(f * 12.6)
        return P
    # six hours later: he sits in the corner between neck and jaw, and leans on him
    a, h, f = T5['six'], T5['head'], T5['food']; k = np.arange(-5, 6); w = np.exp(-k * k / 14.); ud = float(np.average([min(m(2.6, .28) - .08, m(2.6, .62) - .20, m(2.6, .78) - .19) for m in (shoulder(min(max(T + j / F, K5c + .02), K6 - .05))[2] for j in k)], weights=w)); S_ = lambda **k_: si(ud, -1, **{**dict(lean=-.10, tilt=.10, al=.40, ar=.30, bl=.5, br=.4), **k_})
    P = poses(T, (K5c, S_(lean=.04, tilt=.34, al=.35, ar=.20, lid=1.)), (W_('this game') + .10, S_(lean=-.10, tilt=-.10, al=2.35, bl=1.9, lid=1.), .34), (W_('this game') + .62, S_(tilt=.06, eyx=.3), .36), (a + .62, S_(lean=-.02, tilt=.66, lid=1.), .72), (a + .98, S_(lean=-.16, tilt=-.10, al=.1, ar=.0, eyx=.3), .13), (h + .10, S_(lean=.06, tilt=.34, al=2.55, bl=1.35, ar=2.30, br=1.55, lid=1.), .28), (f + .10, S_(lean=.02, tilt=.44, al=.55, bl=1.75, ar=-.15, br=.3, eyx=.5, eyz=-.9), .28), (f + .60, S_(lean=-.10, tilt=-.40, al=.55, bl=1.75, ar=.10, br=.3, eyx=-1.2, eyz=.9), .22))
    breathe = math.sin(T * 5.2); P[G.HIP] += .006 * breathe; P[LEAN] += .03 * breathe; P[TILT] += .10 * math.sin((T - h) * 7) * ease((T - h - .1) / .15) * (1 - ease((T - f + .15) / .15)); return P
@scene(K5, K6, fine=2)
def on_his_shoulder(c, T):
    v = shoulder(T)[0]; P = little(T); figure(c, v, P, 1.); h, f = T5['head'], T5['food']; b = T5['bonk']
    a = max(ease((T - h - .12) / .12) * (1 - ease((T - f + .12) / .15)), ease((T - b) / .03) * (1 - ease((T - b - .20) / .2)))
    if a > .03:                                                             # it hurts: three short strokes over his head, they throb
        J = G.body(P); hd = J['head'][0]; k = 1 + .18 * math.sin(T * 14)
        for i, an in enumerate((-.62, 0., .62)): d = A((math.sin(an + J['a2'][0] * .6), math.cos(an + J['a2'][0] * .6))); q = v.px([hd + d * .30 * k, hd + d * (.40 + .03 * (i == 1)) * k]); c.pen(q, RED, 11 * a, seed=90 + i)
# ---------------------------------------------------------------- 4a  most men will quit after 3, 4, 5
Q3, Q4, Q5 = W_('3', K4), W_('4 failures', K4), W_('5 failures', K4); QUIT = View(1.55, (0, 0), (2.35, 2.55)); _Q = {}
def quitters():
    if not _Q:
        _Q['a'] = stroll(lambda T: keys(T, (0, -3.92), (Q3 + .42, -3.92), (Q3 + 2.1, -7.4)), K4 - .1, K5 + .1)                   # trudges off
        _Q['b'] = stroll(lambda T: keys(T, (0, -2.98), (Q4 + .25, -2.98), (Q4 + .60, -3.10)), K4 - .1, K5 + .1, face=lambda T: 1)
        _Q['c'] = stroll(lambda T: keys(T, (0, -1.58), (Q5 - .1, -1.58)), K4 - .1, K5 + .1, face=lambda T: 1)
        _Q['d'] = stroll(lambda T: keys(T, (0, -.62), (K5, -.62)), K4 - .1, K5 + .1, face=lambda T: 1)
    return _Q
def tag(c, v, P, n, t, tone=1.):
    """his number of failures, over his head"""
    if t <= 0: return
    J = G.body(P); p = J['head'][0] * HR + (0, .42); s = back(cl(t / .22), 2.2); q = v.px([p])[0]; c.say(str(n), ((q[0] - M.W / 2) / 200, 0, (M.H / 2 - q[1]) / 200 + .30), .80 * max(.05, s), 1, mix(CARD, RED, tone))
RUNQ, IQ = attempt(K4 - .20, hit=.24, seed=21); NOQ = No(IQ, v0=(-1.5, 1.9), spin=2.4)
@scene(K4, K5, fine=2)
def most_men(c, T):
    v = QUIT; Q_ = quitters(); look = lambda P, k=.55, o=0.: act(P, T, tilt=((K4 - .1, -.26), (K4 + .20 + o * .5, -.26), (K4 + .62 + o * .5, k), (K4 + 1.3 + o, k)), eyz=((K4 - .1, .8), (K4 + .20 + o, .8), (K4 + .6 + o, -.9)), eyx=((K4, .9), (K4 + .5, .5)))
    if T < K4 + 1.: duel(c, v, T, RUNQ, IQ, NOQ)                              # one more goes down, four heads go with him
    ground(c, v)
    P = look(Q_['a'](T), .5, .1); u = ease((T - Q3 - .10) / .3); P[LEAN] += .20 * u; P[TILT] = lerp(P[TILT], .55, u); P[G.AL] *= 1 - .7 * u; P[G.AR] *= 1 - .7 * u; P[G.MOUTH] = -1. * u; figure(c, v, P, HR * .97, at=(0, 0), hair=2); tag(c, v, P, 3, T - Q3 + .02)
    P = look(Q_['b'](T), .5, .25); u = ease((T - Q4 - .55) / .34); s_ = sit(P[PX] - .02, 0., lean=.16, tilt=.62, al=2.2, bl=1.5, ar=1.95, br=1.7, lid=1.); w = max(0, T - Q4 - .89); s_[SQ] = 1 - .16 * math.exp(-w * 9) * (w > 0); P = blend(P, s_, u); figure(c, v, P, HR, mix(CARD, WH, 1 - .45 * ease((T - Q4 - 1.0) / .5)), hair=1); tag(c, v, P, 4, T - Q4 + .02, 1 - .45 * ease((T - Q4 - 1.0) / .5))
    P = look(Q_['c'](T), .55, .05); dim_ = 1 - .45 * ease((T - Q5 - .85) / .4); q = T - Q5 + .02                       # goes over like a board
    if q > 0:
        th = min(1.52, .5 * 9.5 * q * q * (.35 + q)) if q < .62 else 1.52; bo = .10 * math.exp(-(q - .47) * 7) * abs(math.sin((q - .47) * 15)) if q > .47 else 0.; th -= bo; x0 = P[PX]; P[PX], P[G.HIP] = x0 - .39 * math.sin(th), .39 * math.cos(th) + .045 * math.sin(th); P[LEAN], P[TILT] = -th, lerp(P[TILT], .06, cl(q * 4)); P[G.AL], P[G.BL], P[G.AR], P[G.BR] = -th + .10, 0., -th - .12, 0.; P[FLX], P[FRX] = x0 - .03, x0 + .03; P[G.TL] = P[G.TR] = max(0., th - .5) * 1.4; P[G.LID] = cl(q * 3)
    figure(c, v, P, HR * .94, mix(CARD, WH, dim_), hair=3); tag(c, v, P, 5, T - Q5 + .02, dim_)
    P = look(Q_['d'](T), .50, 0.); u = ease((T - Q5 - .45) / .16) * (1 - ease((T - Q5 - .98) / .18)); P[TILT] = lerp(P[TILT], -.25, u); P[G.EYX] = lerp(P[G.EYX], -2.6, u); P[G.EYZ] = lerp(P[G.EYZ], 0., u); figure(c, v, P, HR)
