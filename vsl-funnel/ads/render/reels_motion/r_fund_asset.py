"""fund_asset: "The bank does not care about you"
A lamp called BANK is clamped to the real fence post, and its light is the only daylight in the alley. On him it finds a man in an alley. On the real blocks of his clinic it finds a whole company at work, and one green stream that
pays the staff, the tax and the bank and still leaves something: the tower in the wall reads like an income statement from top to bottom. Without a word of explanation the lamp sees only a wall.
Technique: ../lab/xray.py (xray.md). The place: ../longform/sims/xray_alley.py. The models: ../longform/sims/xray_models.py"""
import contextlib, math
from vert import *
from motion import *
from vert import at, end                                                     # reel second he says something (motion has its own at)
import vert as Vt, motion as M, world, xray as X, blend_ink as B, game_ink as G, flow, xray_alley as A
W = world.get(); X.install(); pi = math.pi; END = R['len']; LAST = END + 1; EDGES = [q[0] / F for q in R['seg']] + [END]
def cut(t): return min(EDGES, key=lambda q: abs(q - t)) - .0205               # the cut in his footage nearest to second t, half a frame early
C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13 = map(cut, (8.38, 11.05, 18.31, 26.32, 28.11, 31.95, 32.78, 33.70, 35.37, 41.96, 48.42, 53.72, 59.85))
# ================================================================ the words everything hangs on
CASH, PROF, MULTI = at('cash'), at('profitable,'), at('multi-million'); BNK, TOUCH = at('bank', after=11.), at('against') + .32
NOT1, YOU1 = at('not', after=17.) - .11, at('you.', after=17.); LEND = [at('bank,', after=19.), at('investor,'), at('capital'), at('financier')]; STARE = at('fund', after=25.) - .28; FACE2 = 26.08
SHARK, FUND, GONE, COMP = at('shark', after=28.), at('funding'), at('not', after=32.), at('company.', after=33.)
SPIT = at('spit'); SIPS = [at('make'), at('debt'), at('repayments?')]; TOKS = (at('getting') + .02, at('getting') + .42, at('getting', after=44.5) + .1); GIVEUP = at('from', after=46.) - .02; DIP = at('bankable?') + .02; KNOW = at('because', after=46.) - .03
PAID3, PAID = at('paid,', after=53.), at('paid.', after=54.); WORDS = (('REVENUE',), at('revenue')), (('HISTORY',), at('trading')), (('SUPER', 'PAID'), at('super')), (('TAX', 'PAID'), at('tax')); YEAH, HOWM = at('yeah,'), at('how', after=58.)
NOT2, YOU2 = at('not', after=60.) - .13, at('you.', after=61.); fr_ = lambda t: round(t * F) / F - .0205; F1, F2, F3, F4 = map(fr_, (at('the', after=14.3) - .04, at('that', after=15.3) - .06, at('That', after=55.) - .12, at('a', after=57.5) - .04)); SALUTE = [at('that', after=15.5) + .02 + .30 * i for i in range(4)]
# ================================================================ framings: (second, size, source pixel at the left edge of the frame). The frame belongs to the place, only he moves in it
FR = dict(A=(.9, 1440.), B=(.8, 1140.), C=(S0, 2627.), D=(2.43, 2950.), E=(1.04, 1763.), G=(1.2, 1480.))      # A him, his wall and some sky. B when he leans on the fence. C over his shoulder at the wall. D only the wall. E closer to the wall. G closer to him
_f = lambda n, t: [(t, *FR[n])]
PLAN = [(0., [(2.35, *FR['A']), (3.2, *FR['E'])]), (C1, [(8.98, S0, 1690.), (9.75, S0, 1440.), (C2, 1.82, 1425.)]), (C2, _f('B', C2)), (F1, [(F1, S0, 1030.), (F2, 1.81, 1045.)]), (F2, _f('B', F2)), (NOT1, _f('D', NOT1)), (C3, [(18.50, .66, 330.), (19.55, *FR['A'])]), (FACE2, [(FACE2, S0, 1900.)]), (C4, [(C4, S0, 1655.), (C5, 1.83, 1685.)]), (C5, _f('G', C5)), (C6, _f('E', C6)),
        (C8, [(C8, S0, 1400.), (C9, 1.83, 1440.)]), (C9, _f('C', C9)), (C10, _f('E', C10)), (KNOW, [(KNOW, S0, 1670.), (C11, 1.82, 1695.)]), (C11, _f('E', C11)), (F3, [(F3, S0, 1800.), (F4, 1.82, 1745.)]), (F4, _f('E', F4)), (C13, _f('C', C13))]
FACE = [(C1, C2), (F1, F2), (FACE2, C4), (C4, C5), (C8, C9), (KNOW, C11), (F3, F4)]                         # his face alone, in daylight
def framing(T):
    T = round(T * F) / F + 1e-6; K_ = next(k for t, k in PLAN[::-1] if T >= t)
    if T <= K_[0][0] or len(K_) == 1: return K_[0][1:]
    for (a, s0, l0), (b, s1, l1) in zip(K_, K_[1:]):
        if T < b: e = ease((T - a) / (b - a)); return s0 * (s1 / s0) ** e, l0 + (l1 - l0) * e
    return K_[-1][1:]
def fixed_view(T): s_, l_ = framing(T); return np.array([[s_, 0, -l_ * s_], [0, s_, 3840 - 2160 * s_], [0, 0, 1.]])
Vt.view = Vt.viewr = M.VIEW = M.VIEWR = fixed_view; Vt.camera = lambda T: (framing(T)[0], .5); cam(0, .9)
isC = lambda T: framing(T)[0] > 1.5
def ref(n, x, y): """canvas point of framing n -> the same spot of the place in framing A (the lamp's track is written in those)"""; s_, l_ = FR[n]; return dict(x=(x / s_ + l_ - 1440) * .9, y=(y - 3840 + 2160 * s_) / s_ * .9 + 1896)
DUSK = .74; M.lit = lambda T: 0. if any(a <= round(T * F) / F + 1e-4 < b for a, b in FACE) else DUSK
def scene(t0, t1):
    """drawn from cut to cut: nothing before it, nothing after it"""
    def d(f): h = lambda c, t: f(c, c.T) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(max(0., t0 - .45) if t0 > .1 else 0., t1, dim=DUSK)(flow.shutter(3)(h)); return f
    return d
for (t0, k_), t1 in zip(PLAN, [q[0] for q in PLAN[1:]] + [LAST]): (t0, t1) not in FACE and CAPY.append((t0, t1, 570. if k_[0][1] < 1.5 else 2900. if k_[0][1] < 2 else 2960.))      # over his shoulder: between two floor lines
for t0, _ in PLAN[1:]: MUTE.append((t0, min((w[0] for w in R['words'] if w[0] > t0 - .06), default=t0) - .04))      # what he said before a cut does not hang on after it
CAPY.append((C8, C9, 3270.))                                                  # here his chin is low
MUTE.append((WORDS[0][1] - .5, at('That', after=55.) - .08))                                   # the wall says it word for word
# ================================================================ the place
Z0 = dict(C=2.66, A=2.2)                                                       # how high the tower stands in the wall, over his shoulder and beside him
def corner(T): return np.array((A.WALL, A.JAMB0, Z0['C' if isC(T) else 'A']))  # the cut through the building: where the real blocks begin beside the real doorway. x = 0 is the outer face of the real wall
def SEC(T, y=0., near=(1.5, 1.)): return X.Section(W, corner(T))(T, y, near)
POST = (-2.62, 5.08, 3.92)                                                   # the clamp sits on the real fence post (its top is at z = 3.28)
def edge(T): o = np.array((A.WALL, A.JAMB0, 2.)); return W.canvas(T, np.array([o + (0, 0, -5), o + (0, 0, 14)]))[0]
X.GLASS = lambda T: (lambda e: [tuple(e[0]), tuple(e[1] + (e[1] - e[0]) * .6), (9000, -3000), (9000, 9000)])(edge(T))
# ================================================================ the lamp and what it does
def pose(n, x, y, a, f=.60, tip=-.28, D=5.5, **k): return dict(ref(n, x, y), a=a, f=f, tip=tip, D=D, **k)
A1, HIM = pose('A', 500, 1070, .62), pose('A', 600, 1030, 1.5, .42, -.45); E1 = pose('E', 395, 985, .62); LIMP = pose('E', 375, 920, 1.95, .5, -.1); CW = pose('C', 335, 510, .72, .64, -.30, 11.)
def front(n, x, y, D): return pose(n, x, y, 1.35, .5, -1.38, D)
def nod(t, a, d=.17, n=2, lo=.22, how=(3.4, .55)): return [(t + i * d, dict(a=a + (lo if i % 2 == 0 else -lo * .6)), dict(a=how)) for i in range(2 * n)] + [(t + 2 * n * d, dict(a=a))]
QUICK = dict(all=(2.4, .75))
K = [(0., A1),
     (.62, HIM), (1.45, dict(y=1110, a=1.42)), *nod(2.05, 1.5, .16, 2, .24), (2.40, dict(y=E1['y'] + 10), dict(y=(.95, .95))), (3.22, E1), (4.90, dict(pose('E', 460, 1050, .70))), (CASH - .12, dict(a=.34)), (CASH + .15, dict(a=1.02), dict(a=(.42, .95))), (MULTI, dict(E1, f=.68)),
     (C2, pose('B', 330, 1240, .95, .55, -.45, k=1.), 'cut'), (BNK - .06, dict(tip=-.90, a=1.15, y=ref('B', 0, 1200)['y']), QUICK), (at('lends') + .1, dict(a=.5, tip=-.28)), (at('against') - .02, pose('B', 720, 1480, .55, .66, -.28, 4.3), dict(x=(2.1, .66), y=(1.9, .8), D=(1.9, .8))),
     (at('asset', after=14.) - .1, dict(a=.20, y=ref('B', 0, 1370)['y'], f=.52)), (SALUTE[0] - .10, dict(a=.30)), (SALUTE[1] - .10, pose('B', 712, 1520, .52, .50, -.28, 4.3), dict(all=(1.1, .9))), (SALUTE[2] - .10, pose('B', 706, 1650, .72, .50, -.28, 4.3), dict(all=(1.1, .9))), (SALUTE[3] - .10, pose('B', 700, 1770, .92, .52, -.28, 4.3), dict(all=(1.1, .9))), (17.25, dict(a=1.25)),
     (NOT1, dict(front('D', 560, 980, 9.), a=.9, tip=-.72, k=1.), 'cut'), (NOT1 + .001, front('D', 1080, 1330, 9.), dict(all=(2.8, .75))),
     (C3, dict(A1, k=0., a=1.8, y=1010, x=520), 'cut'), (18.66, dict(a=1.45)), (18.96, dict(A1)), (LEND[0], dict(k=1.)), (LEND[3] + .55, dict(x=530)), (at("you're", after=23.5) - .05, dict(a=1.25), QUICK), (at('asking') - .1, dict(a=.62)), (STARE, HIM, QUICK),
     (C5, dict(HIM, k=0., x=-900.), 'cut'), (C6, dict(LIMP, k=0., x=-500.), 'cut'), (GONE + .25, E1), (COMP - .16, dict(k=1.)),
     (C9, dict(CW, k=1.), 'cut'), (at('is', after=35.5) - .05, dict(a=.88)), (DIP, pose('C', 380, 640, .92, .64, -.30, 11.)), (DIP + .62, dict(a=.80), QUICK), (DIP + .78, dict(a=.94), QUICK), (at('AKA') + .18, dict(CW, a=.46)), (SPIT - .75, dict(a=.62), dict(a=(.8, .9))), (SPIT + .05, dict(a=.90)), *[(t_ + d_, dict(a=a_), QUICK) for t_ in SIPS for d_, a_ in ((0., .82), (.20, .92))],
     (C10, dict(E1, a=.75), 'cut'), (C10 + .05, dict(a=.62)), (C10 + .24, pose('E', 500, 1020, .46, .42)), (C10 + .62, pose('E', 430, 1080, .82, .42)), (TOKS[0] - .50, pose('E', 470, 1090, .58, .60, -.28, 4.7)), (TOKS[0] - .06, dict(x=ref('E', 740, 0)['x']), dict(x=(3.4, .6))), (TOKS[0] + .10, dict(x=ref('E', 520, 0)['x']), dict(x=(2.6, .7))), (TOKS[1] - .06, dict(x=ref('E', 740, 0)['x']), dict(x=(3.4, .6))), (TOKS[1] + .10, dict(x=ref('E', 540, 0)['x'])),
     (at('why', after=44.) - .1, pose('E', 440, 960, 1.35, .45, -.40)), (TOKS[2] - .30, pose('E', 580, 1240, .75, .60, -.28, 4.7)), (TOKS[2] - .06, dict(x=ref('E', 740, 0)['x']), dict(x=(3.4, .6))), (TOKS[2] + .10, dict(x=ref('E', 560, 0)['x'])), (at('financing'), dict(a=.45)), (at('want', after=45.8), dict(a=.95)), (GIVEUP - .05, LIMP), (GIVEUP + .10, dict(k=0.)),
     (C11, dict(LIMP, k=0.), 'cut'), (WORDS[0][1] + .45, dict(a=1.7)), (WORDS[1][1] + .35, dict(a=1.2)), (WORDS[2][1] + .1, dict(a=.82)), (WORDS[2][1] + .4, dict(k=.35)), (PAID + .22, dict(E1, a=.46, k=1., y=E1['y'] + 50)), (at('That', after=55.) - .1, dict(a=.95), dict(a=(.6, .95))), (at('prime') + .1, pose('E', 450, 1060, .66, .62)),
     (at('lender') - .1, dict(a=1.30)), (at('be', after=58.) - .05, dict(a=.62)), *nod(YEAH - .06, .62, .15, 2, .26), (HOWM, dict(a=.58)),
     (C13, dict(CW, k=1.), 'cut'), (NOT2, front('C', 1080, 1330, 6.8), dict(all=(2.8, .78)))]
HOW = dict(x=(1.3, .74), y=(1.3, .74), a=(1.9, .62), f=(1.9, .8), tip=(1.7, .8), k=(6., 1.), D=(1.3, .8))
def verdict(T):
    """the colour of its light: white while it looks, red = no, green = yes"""
    for a, b in ((YOU1 - .06, C3), (YOU2 - .12, LAST)):
        if a <= T < b: return mix(WH, RED, ease((T - a) / .10))
    if C9 <= T < C10: return mix(WH, GRN, .85 * ease((T - SIPS[0]) / 1.4))
    if C12 <= T < C13: return mix(WH, GRN, ease((T - YEAH) / .35))
    if C13 <= T: return mix(GRN, WH, ease((T - NOT2 + .3) / .2))
    return WH
LAMP = X.Lamp(W, X.Track(dict(A1, a=.80, x=440, k=1.), K, END, HOW), base=POST, size=1.15, sign='BANK', col=verdict)
# three more who lend: they reach in past him, each on its word
def neck(t, x, y, a, D, m, size, sd, turn, base='left', **k): return X.Lamp(W, X.Track(dict(x=-800 if base else x, y=y - 100 if base else -500, a=a - .5 if base else a, tip=-.28, D=D, f=.32, k=0.), [(t - .30, dict(x=x, y=y, a=a)), (t + .12, dict(k=1.)), (LEND[3] + .60 + .05 * sd, dict(x=x + 45) if base else dict(y=y + 40)), (STARE + .07 * sd, dict(a=turn, tip=-.5, f=.36), QUICK)], END, dict(HOW, x=(1.5, .62), y=(1.5, .55))), base=base, model=m, size=size, seed=100 * sd, **k)
CROWD = (neck(LEND[1], 150, 1650, .36, 5.2, 'xr_lamp2', .66, 1, 1.15, rim=1.30, neck=1.0), neck(LEND[2], 540, 1880, .12, 4.9, 'xr_lamp3', .78, 2, 1.35, rim=.74, neck=1.48), neck(LEND[3], 1440, 740, 1.42, 5.6, 'xr_lamp4', .62, 3, 2.28, base=None, rim=1.02, neck=1.42))
# and later the sharks: four fins circle round him, behind his head and past his chest, as if he stood in dark water. They dive, and what comes down on him are stage lights
STAGE = FUND - .42; FUN = [(300, 1130, .98), (820, 1010, 1.38), (1360, 1010, 1.76), (1880, 1130, 2.16)]
def swim(i, T): """where fin i cuts the water (canvas), its angle on the ring, 0 = behind him .. 1 = right in front"""; g = 1.43 + 1.15 * (T - C5) + i * pi / 2; return np.array((1130 + 1150 * math.cos(g), 3330 + 520 * math.sin(g))), g, .5 + .5 * math.sin(g)
def star(i):
    x, y, a = FUN[i]; q = ref('G', x, y); return X.Lamp(W, X.Track(dict(x=q['x'], y=-900., a=a, tip=-.35, D=6., f=.17, k=0.), [(STAGE + .05 * i, dict(y=q['y']), dict(all=(1.5, .62))), (STAGE + .40 + .08 * i, dict(k=1.)), (C6, ref('E', x, y), 'cut'), (GONE + .02 + .08 * i, dict(k=0.)), (GONE + .12 + .08 * i, dict(y=-900))], END, dict(HOW, y=(.9, .9))),
                  model=('xr_lamp4', 'xr_lamp3', 'xr_lamp2', 'xr_lamp4')[i], size=.60, seed=300 + 20 * i, rim=(1.02, .74, 1.30, 1.02)[i], neck=(1.42, 1.48, 1.0, 1.42)[i], col=lambda T: mix(WH, GRN, ease((T - at('entrepreneur,')) / .3)))
STARS = [star(i) for i in range(4)]
def beams(T): return [] if any(a <= T < b for a, b in FACE) else [LAMP.beam(T)] + [l.beam(T) for l in (CROWD if C3 <= T < C4 else STARS if C5 <= T < C8 else ())]
# the wall opens as a true circle round the spot where the light lands (y, z on the real wall) and closes when the light leaves: (from, seconds, y, z, until)
OPENS = [(-9., .1, 3.4, 6., .78), (3.46, .85, 3.5, 5.6, C1), (TOUCH, .95, 3.9, 6.2, NOT1), (LEND[0] + .10, .9, 3.5, 5.8, STARE + .10), (COMP - .12, .5, 3.5, 5.4, C8), (C9 - 1, .1, 3.4, 5., C10), (PAID + .30, .01, 3.5, 6., C13), (C13 - 1, .1, 3.4, 5., NOT2 + .10)]
def opening(T):
    for a, d, y, z, b in OPENS:
        if a <= T < b + .18: return y, z, .1 + 11.5 * cl((T - a) / d) ** 1.7 if T < a + d else 99., 1 - ease((T - b) / .16)
    return 0, 0, 0., 0.
def open_(T): y, z, r, k = opening(T); return None if r > 90 else [(-9, -9), (-8, -9), (-9, -8)] if r <= 0 else X.ring(W, T, y, z, r)
X.BEAMS = beams; X.OPEN = open_; X.CLEAR = lambda T: opening(T)[3]
def bricks(c, T):
    """the rim of that circle: the real joints in chalk"""
    y, z, r, k = opening(T)
    if 0 < r < 90:
        with X.in_light(c): X.joints(c, W, y, z, r, a=min(1., r) * (1 - ease((r - 6.5) / 5)), zlim=(-2., 8.4))
# ================================================================ the company in the wall
FL4 = (0., 1.3, 2.65, 4.1); ROOF = 5.6; H_ = .34; BOTTOM = -2.4
ROUTE = [(3.1, 11.), (3.1, 3.93), (.18, 3.93), (.18, 2.48), (2.15, 2.48), (2.15, 1.13), (.18, 1.13), (.18, -.17), (.96, -.17), (.96, -.96)]
FLOW = X.Stream(ROUTE, [(0, .29), (9.8, .28), (13, .25), (16.5, .21), (19, .18), (21, .165)], r=.2); ln_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(ROUTE), axis=0).T))] - np.arange(len(ROUTE)) * .09; IN1, TURN1, IN2, TURN2, IN3, TURN3, IN4, SPOUT = ln_[1:9]
def bell_(T, t, d): return ease((T - t) / .16) * (1 - ease((T - t - d) / .22))
PL = -.03                                                                    # everything stands in the plane of the cut, on its floor lines
def man(c, T, x, z, h=1.4, seed=0, hair=0, y=PL, **k): return G.figure(c, SEC(T, y, (x, z)), G.stand(0, 0, **k), h, at=(x, z), hair=hair, seed=seed)
def line(c, T, q, w=10, col=WH, y=PL, sd=0): v = SEC(T, y, q[0]); c.pen(v.px(q), col, w * v.w, seed=sd, wob=.5)
def poly(c, T, q, w=10, col=WH, y=PL, sd=0, fill=CARD):
    v = SEC(T, y, q[0]); p = v.px(q); c.fill(p, fill); n = len(p)
    for i in range(n): c.pen([p[i], p[(i + 1) % n]], col, w * v.w, seed=sd + i, wob=.5)
def say(c, T, s, x, z, h, p=1., col=WH, y=PL):
    """a word on the back of a room, middle at (x, z), h = height of its capitals in units"""
    a, _ = M.lettering(s, 150); hh = h * a.shape[0] / (150 * 1.36); ww = hh * a.shape[1] / a.shape[0]; c.words(s, SEC(T, y).px([(x - ww / 2, z + hh / 2), (x + ww / 2, z + hh / 2), (x + ww / 2, z - hh / 2), (x - ww / 2, z - hh / 2)]), p, col)
CUP = (.96, .34, .26, -.88, -1.42); TANK = (.44, 1.48, -2.04, -1.60)          # the bank's cup: middle, half width above and below, top, bottom. What stays: left, right, bottom, top
def water(c, v, T, L, Rr, z0, z1, k, sd=0):
    """what stands in a vessel (L, Rr = its half-open sides as functions of the height 0..1), k = 0..1 full, with a small wave"""
    if k <= .01: return
    u = np.linspace(0, 1, 15); q = np.c_[L(k) + (Rr(k) - L(k)) * u, z0 + (z1 - z0) * k + .016 * np.sin(u * 8 + T * 6.5 + sd) * min(1, k * 4)]; p = v.px(np.r_[q, [(Rr(0), z0), (L(0), z0)]]); c.fill(p, mix(CARD, GRN, .62)); c.pen(p[:15], GRN, 9 * v.w, seed=sd, wob=.4)
def cellar(c, T, cup=0., tank=0., fall=0., labels=0.):
    """what is left at the bottom: first the bank's cup, then the rest"""
    x0, x1, z0, z1 = TANK; cx, a, b, zt, zb = CUP; v = SEC(T, PL); L = lambda q, w, sd: line(c, T, q, w, y=-.02, sd=sd)
    line(c, T, [(cx, zb), (cx, z0 + .04)], 11, mix(CARD, WH, .42), y=-.02, sd=155); water(c, v, T, lambda k: x0 + .03, lambda k: x1 - .03, z0, z1, tank, 3)
    if fall > 0:                                                              # full: it runs over both rims
        for sg in (-1, 1): X.Stream([(cx + sg * (a - .08), zt + .015), (cx + sg * (a + .07), zt - .005), (cx + sg * (a + .10), z0 + (z1 - z0) * max(tank, .06) - .02)], [(0, .06), (1, .085)], r=.06).draw(c, v, T, d1=.03 + 1.2 * ease(fall), w=7, flecks=0., seed=sg)
    for i, (p, r) in enumerate((((x0, z1 + .10), (x0, z0)), ((x0, z0), (x1, z0)), ((x1, z0), (x1, z1 + .10)))): L([p, r], 12, 151 + i)
    q = [(cx - a, zt), (cx - b, zb), (cx + b, zb), (cx + a, zt)]; c.fill(v.px(q), CARD); water(c, v, T, lambda k: cx - lerp(b, a, k) + .02, lambda k: cx + lerp(b, a, k) - .02, zb, zt, cl(cup), 9)
    for i, (p, r) in enumerate(zip(q, q[1:])): L([p, r], 12, 160 + i)
    if labels > 0: say(c, T, 'LOAN', cx - .055, zb + .15, .145, cl(labels * 2)); say(c, T, 'PROFIT', (x0 + x1) / 2, (z0 + z1) / 2, .205, cl(labels * 2 - 1))
def company(c, T, flow=None, k=1., cup=0., tank=0., fall=0., labels=0., stamp=None, people=True):
    """everything behind the wall, T moves it. flow = how far the stream has come (None = all the way, 0 = dry), k = its swell"""
    B.draw(c, [B.item('xr_house', pos=corner(T), w=.9, dim=.85, seed=3)], w=11, key='house'); line(c, T, [(.03, BOTTOM), (.03, 7.4)], 10, mix(CARD, WH, .85), sd=2); wet = FLOW.L if flow is None else flow; wet > .1 and FLOW.draw(c, SEC(T, PL, (1.5, 2.)), T, flow, k=k, w=8); cellar(c, T, cup, tank, fall, labels)
    if not people: return
    L = lambda q, w, sd: line(c, T, q, w, sd=sd); pr = .5 + .5 * math.sin(T * 5.2); up = [bell_(T, t, .62) for t in SALUTE]      # when the inspector's light passes they stand to attention
    def stand(i, **k): u = up[i]; q = dict(lean=-.04, tilt=0., al=.02, bl=.05, ar=2.05, br=1.42, eyx=-.6, eyz=.25); return k if u <= 0 else {n: lerp(k.get(n, 0.), q[n], u) if n in q else k[n] for n in {**k, **q}}
    z = FL4[3]; L([(1.22, z + .62), (2.50, z + .62)], 13, 5); L([(1.42, z + .62), (1.42, z + .02)], 11, 6); L([(2.30, z + .62), (2.30, z + .02)], 11, 7)      # 1 somebody on the table, somebody at work: that is what comes in
    man(c, T, 1.90, z + .63, 1.2, seed=3, hair=3, hip=.12, lean=1.5, tilt=-.1, flx=-.42, flz=.10, frx=-.42, frz=.14, al=1.2, bl=.6, ar=1.1, br=.6, lid=1., mouth=.6)
    man(c, T, .95, z, 1.30, seed=2, hair=2, flx=-.1, frx=.12, **stand(0, al=1.15 + .10 * pr, bl=.25, ar=1.28 + .10 * pr, br=.1, lean=.14 + .05 * pr, tilt=.25, eyx=.3, eyz=-.6))
    z = FL4[2]; L([(1.10, z + .52), (2.72, z + .52)], 12, 9)                  # 2 the years, one binder beside the other
    for i in range(5): x = 1.20 + .30 * i; poly(c, T, [(x, z + .54), (x + .22, z + .54), (x + .22, z + 1.02), (x, z + 1.02)], 9, sd=20 + 4 * i); L([(x + .06, z + .88), (x + .16, z + .88)], 7, 60 + i)
    man(c, T, .80, z, 1.02, seed=4, hair=1, **stand(1, al=1.7, bl=.3, ar=.3, br=.4, eyx=.4, eyz=.3))
    z = FL4[1]; pot = ease((wet - IN3 - .5) / 1.2)                            # 3 the staff, each with a pot of their own
    for i, x in enumerate((.80, 1.42)): man(c, T, x, z, .93, seed=5 + i, hair=(0, 3)[i], al=.9 + .5 * up[2], bl=.9, ar=1.1 + .5 * up[2], br=.8, mouth=.9 * pot, eyx=-.5 * up[2]); h = .13 * up[2]; poly(c, T, [(x + .17, z + .35 + h), (x + .38, z + .35 + h), (x + .40, z + .56 + h), (x + .15, z + .56 + h)], 9, mix(WH, GRN, pot), sd=80 + 4 * i, fill=mix(CARD, GRN, .5 * pot))
    z = 0.; L([(.90, z + .38), (1.62, z + .38)], 12, 11); L([(1.0, z + .38), (1.0, z + .02)], 10, 12); L([(1.52, z + .38), (1.52, z + .02)], 10, 13); st = abs(math.sin(T * 1.6)) ** .5 * .22 if stamp is None else stamp      # 4 the tax: a stamp
    man(c, T, .70, z, .86, seed=8, hair=2, **stand(3, al=1.5, bl=.2, ar=1.3, br=.2, eyx=.4, eyz=-.4)); poly(c, T, [(1.14, z + .40 + st), (1.40, z + .40 + st), (1.40, z + .48 + st), (1.14, z + .48 + st)], 9, sd=90); L([(1.27, z + .48 + st), (1.27, z + .66 + st)], 12, 95)
FULL = dict(cup=1., tank=.85, fall=1.)
def look_in(c, T, **k):
    X.behind(c, lambda c, T: company(c, T, **{**FULL, **k}), W); bricks(c, T)
def lampset(c, T, crowd=False):
    with W.on(c):
        if crowd: [l.draw(c) for l, t in zip(CROWD, LEND[1:]) if T > t - .32]
        LAMP.draw(c)
# ================================================================ 1  having no money is not the obstacle that's stopping you from buying a company, a cash flowing, profitable, multi-million dollar company
@scene(0, C1)
def no_obstacle(c, T):
    if T < 1.5: look_in(c, T)
    else: fl = keys(T, (CASH - .15, 0.), (CASH - .14, 3.2)) + (FLOW.L - 3.2) * cl((T - CASH + .1) / 1.55) ** 1.15; look_in(c, T, flow=min(FLOW.L, fl) if T > CASH - .14 else 0., k=1 + .28 * ease((T - MULTI) / .7), cup=cl((T - CASH - 1.35) / .25), fall=cl((T - CASH - 1.6) / .2), tank=cl((T - CASH - 1.7) / .8))
    lampset(c, T)
# ================================================================ 2  a bank lends against the business, the asset that is in question, not you
@scene(C2, F1)
def against(c, T): look_in(c, T); lampset(c, T)
@scene(F2, NOT1)
def question(c, T): look_in(c, T); lampset(c, T)
@scene(NOT1, C3)
def not_you(c, T): lampset(c, T)
# ================================================================ 3  the bank, an investor, a capital provider, a financier, and you're not asking them to fund you
@scene(C3, FACE2)
def four(c, T): look_in(c, T); lampset(c, T, True)
# ================================================================ 4  the shark tank: that's funding the entrepreneur, not the company
def fin(c, T, i):
    """a fin and the water it pushes aside. It swims with its tip trailing, head-on it is thin"""
    q, g, near = swim(i, T); up = ease((T - C5 - .08 * i) / .32) * (1 - ease((T - STAGE + .30 - .05 * (3 - i)) / .24)); s_ = math.sin(g)
    if up <= .02: return
    h = 360 + 130 * near; w = .95 * h * math.copysign(max(abs(s_), .16), s_); u = lambda x, z: (q[0] + x * w, q[1] - z * h)
    S = X._round(np.array([u(x, max(0., z - 1 + up)) for x, z in ((-.5, 0), (-.30, .42), (.02, .82), (.36, 1.0), (.30, .66), (.34, .30), (.50, 0))]), 60 * h / 300, 5)
    with c.front() if s_ > 0 else contextlib.nullcontext():
        c.fill([(q[0] + .12 * w + (1.05 * abs(w) + 40) * up * math.cos(a), q[1] + 10 + .12 * h * up * math.sin(a)) for a in np.linspace(0, 2 * pi, 30)], CARD); c.fill(np.r_[S, S[:1]], CARD); c.pen(S, WH, 15, seed=300 + i)
        for k_, (a, b, z) in enumerate(((-.62, .95, -.035), (-.10, 1.12, -.085))): c.pen([u(lerp(a, b, e), z - .012 * math.sin(e * 9 - T * 7 + k_)) for e in np.linspace(0, up, 9)], mix(CARD, WH, .9 - .25 * k_), 10, seed=320 + 3 * i + k_)
@scene(C5, C8)
def sharks(c, T):
    look_in(c, T)
    if T < STAGE + .2: [fin(c, T, i) for i in sorted(range(4), key=lambda i: swim(i, T)[2])]
    with W.on(c):
        if STAGE - .02 < T < GONE + 1.3: [l.draw(c) for l in STARS]
        LAMP.draw(c)
# ================================================================ 5  is this asset bankable? can it spit out enough cash to make these debt repayments?
@scene(C9, C10)
def bankable(c, T):
    fl = keys(T, (C9, 0.), (SPIT - 1.25, 0.), (SPIT - 1.24, IN3 - .4)); fl = IN3 - .4 + (SPOUT + .1 - IN3 + .4) * cl((T - SPIT + 1.24) / 1.22) if T > SPIT - 1.24 else 0.; fl = min(FLOW.L, fl + max(0., (T - SPIT) * 5)); q = cl((T - SPIT - .14) / .62); cup = q - sum(.42 * ease((T - s) / .16) * (1 - ease((T - s - .16) / .28)) for s in SIPS)
    def inside(c, T):
        company(c, T, flow=fl, cup=cup, tank=.92 * cl((T - SPIT - 1.0) / 1.9), fall=cl((T - SPIT - .76) / .3), labels=.5 * cl((T - C9 - .12) / .35) + .5 * cl((T - C9 - .62) / .42)); v = SEC(T, -.05)
        for i in range(9):                                                    # it spits: drops over the rim
            t = T - SPIT - .10 - .03 * (i % 4); g = np.random.default_rng(40 + i).random(3); P = lambda t: (CUP[0] + (.10 + .20 * g[0]) * (1 if i % 2 else -1) + (.35 + .75 * g[1]) * (1 if i % 2 else -1) * t, CUP[3] + .02 + (1.5 + 1.1 * g[2]) * t - 3.6 * t * t)
            if 0 < t < .75 and P(t)[1] > -1.9: c.pen(v.px([P(max(0, t - .045)), P(t)]), GRN, (26 - 13 * t) * v.w, seed=180 + i, wob=.1)
        u_ = ease((T - DIP - .10) / .42)
        if u_ > 0:                                                            # the bank helps itself, a cup at a time, through a straw. First there is nothing in it
            o = LAMP.pose(T); a = o['mid'] + o['axis'] * .1; e = SEC(T, -.04).P([(CUP[0] + .215, CUP[4] + .13)])[0]; m = (a + e) / 2 + np.array((.62, -1.2, .95)); u = np.linspace(0, u_, 40)[:, None]; at_ = lambda u: (1 - u) ** 2 * a + 2 * u * (1 - u) * m + u * u * e; c.path(at_(u), WH, 30, seed=171); c.path(at_(u), CARD, 17, seed=171)
            for s in SIPS:
                g = (T - s - .04) / .40
                if 0 < g < 1.35: c.path(at_(np.linspace(cl(1 - g), cl(1 - max(0, g - .35)), 14)[:, None]), GRN, 20, seed=172)
    X.behind(c, inside, W)
    lampset(c, T)
# ================================================================ 6  why most people aren't getting the loans: nobody showed the lamp what is inside. It knocks, it gives up. What is in there still shines through the joints
@scene(C10, KNOW)
def only_a_wall(c, T):
    for t, z in zip(TOKS, (5.3, 5.3, 4.5)):
        u = T - t - .05
        if 0 < u < .75:
            with X.in_light(c): X.joints(c, W, 3.9, z, .2 + 4.4 * (1 - math.exp(-3.2 * u)), band=1.0, a=1 - ease(u / .75), zlim=(-2., 7.6), w=11.)
    g = ease((T - GIVEUP - .22) / .35)
    if g > 0: X.joints(c, W, 3.2, 3.6, 0.6, band=3.3, a=g * (.86 + .14 * math.sin(T * 9)), col=GRN, w=8., zlim=(-1., 6.6))
    lampset(c, T)
# ================================================================ 7  revenue, a trading history, super paid, tax paid: that is a prime candidate
ROOMS = tuple((a, b) for a, b in ((FL4[3], ROOF), (FL4[2], FL4[3] - H_), (FL4[1], FL4[2] - H_), (FL4[0], FL4[1] - H_)))
def rooms(T): return [] if not C11 <= T < C13 else [(SEC(T, PL).px([(-.02, a - .36), (6, a - .36), (6, b + .02), (-.02, b + .02)]), ease((T - t + .05) / .20)) for (a, b), (_, t) in zip(ROOMS, WORDS)]
X.SELF = rooms
@scene(C11, F3)
def present(c, T):
    tr = [w[1] for w in WORDS]; fl = keys(T, (tr[0] - .25, 3.), (tr[0] + .6, TURN1), (tr[1], IN2 - .4), (tr[1] + .7, TURN2), (tr[2], IN3 - .3), (tr[2] + .6, TURN3), (tr[3], IN4 - .2), (tr[3] + .7, SPOUT), (tr[3] + 1.2, FLOW.L))
    def inside(c, T):
        company(c, T, flow=fl, cup=cl((T - PAID - .7) / .6), tank=.9 * cl((T - PAID - 1.3) / 2.5), fall=cl((T - PAID - 1.3) / .3), people=False)
        for i, ((a, b), (s, t)) in enumerate(zip(ROOMS, WORDS)):
            z = (a + b) / 2; t2 = (0, 0, PAID3, PAID)[i]
            if len(s) == 1: say(c, T, s[0], 1.62, z, (.50, .46)[i], cl((T - t) / .30))
            else: say(c, T, s[0] + ' ', 1.14, z + .225, .33, cl((T - t) / .25)); say(c, T, s[1], 1.14, z - .225, .33, cl((T - t2) / .22))
    X.behind(c, inside, W)
    for i, ((a, b), (s, t)) in enumerate(zip(ROOMS, WORDS)):                  # and a tick for each, on the dark side of the wall
        t1 = t + .42 if len(s) == 1 else (PAID3, PAID)[i - 2] + .24
        if T > t1: q = SEC(T, 0.).px([(-.44, (a + b) / 2)])[0]; c.pen([q + (-66, 6), q + (-20, 60), q + (84, -76)], GRN, 27, cl((T - t1) / .2), seed=400 + i)
    lampset(c, T); notes(c, T)
scene(F4, C13)(present)
def notes(c, T):
    """yeah, how much money you want? The light turns into money: an even fan of notes, every one readable"""
    t0 = HOWM - .16
    if T < t0: return
    b = LAMP.beam(T); mid = (b.a + b.b) / 2; o = []
    for i in range(44):
        t = T - t0 - i * .026; r = np.random.default_rng(700 + i).random(6)
        if t < 0: continue
        f = ((i * .6180339887) % 1. - .5) * 1.8; d = b.d + f * b.half; p0 = mid + (b.b - b.a) * f * .30; v0 = 2500 + 900 * r[2]; dist = v0 * (1 - math.exp(-t * 1.15)) / 1.15; p = p0 + np.array((math.cos(d), math.sin(d))) * dist + np.array((46 * math.sin(3 * t + 6 * r[3]), 240 * t * t)); o.append((dist, i, t, r, p, d))
    for dist, i, t, r, p, d in sorted(o, key=lambda q: q[0]):
        th = d + (r[0] - .5) * 1.6 + (r[5] - .5) * 3.4 * t; tip = math.cos((4 + 3 * r[1]) * t + 6 * r[4]); s_ = min(1., .30 + t * 1.9) * (1.05 + .35 * r[2]); h, w = 70 * s_, 134 * s_; ux = np.array((math.cos(th), math.sin(th))); uy = np.array((-math.sin(th), math.cos(th))) * (.30 + .70 * abs(tip)); q = [p + ux * a * w + uy * e * h for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c.fill(q, mix(CARD, GRN, .46 + .20 * tip)); c.pen(q + q[:1], GRN, 9, seed=i, wob=.4); c.pen([p + ux * .42 * h * math.cos(a) + uy * .42 * h * math.sin(a) for a in np.linspace(0, 2 * pi, 12)], mix(GRN, WH, .35), 8, seed=i, wob=.3)
# ================================================================ 8  fund the asset, not you
@scene(C13, LAST)
def fund_the_asset(c, T): look_in(c, T, labels=1.); lampset(c, T)
