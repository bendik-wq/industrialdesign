"""fund_asset: "The bank does not care about you"
A lamp called BANK is clamped to the real fence post. Its light is the only daylight in the alley. On him it shows a man in an alley, on the real blocks of his clinic it shows a whole company at work and one green stream that pays the staff,
the tax and the bank and still leaves something. The tower in the wall reads like an income statement, from top to bottom. Technique: ../lab/xray.py. Place: ../longform/sims/xray_alley.py. Models: ../longform/sims/xray_models.py"""
import math, os, sys
from vert import *
from motion import *
from vert import at, end                                                     # reel second he says something (motion has its own at)
import motion as M, world, xray as X, blend_ink as B, game_ink as G
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../longform/sims'); import xray_alley as A
W = world.get(); X.install(); END = R['len']; pi = math.pi; EDGES = [q[0] / F for q in R['seg']] + [END]
def cut(t): return min(EDGES, key=lambda q: abs(q - t)) - .0205               # the cut in his footage nearest to second t, half a frame early
C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13 = map(cut, (8.38, 11.05, 18.31, 26.32, 28.11, 31.95, 32.78, 33.70, 35.37, 41.96, 48.42, 53.72, 59.85)); LAST = END + 1
# ---------------------------------------------------------------- framings: from which source pixel on, at what size. The place stands still over jump cuts, only he jumps
def md(t): return float(R['md'][min(R['n'] - 1, max(0, int(round(t * F))))])
FR = dict(A=(.9, 1440.), B=(.8, 1140.), C=(S0, 2627.), D=(2.43, 2950.), face=(S0, None))      # A him on the left, his wall on the right. B when he leans on the fence. C over his shoulder at the wall. D the wall alone
NOT1, NOT2 = at('not', after=17.) - .06, at('not', after=60.) - .10; KNOW = at('because', after=46.) - .02
PLAN = [(0., 'A'), (C1, 'face'), (C2, 'B'), (NOT1, 'D'), (C3, 'A'), (C4, 'face'), (C5, 'A'), (C8, 'face'), (C9, 'C'), (C10, 'A'), (KNOW, 'face'), (C11, 'A'), (C13, 'C')]
for (t0, n_), t1 in zip(PLAN, [q[0] for q in PLAN[1:]] + [LAST]):
    for e in [t0] + [e - .0205 for e in EDGES if t0 + .1 < e < t1 - .1]: s_, l_ = FR[n_]; cam(max(0., e), s_, .5 if l_ is None else (md(e + .06) - l_) * s_ / 2160, 0)
import vert as Vt; _view = Vt.view
def framing(T):
    T = round(T * F) / F + 1e-6; return next(n_ for t, n_ in PLAN[::-1] if T >= t)
def fixed_view(T):
    """on the wall the frame belongs to the place, not to his head"""
    s_, l_ = FR[framing(T)]
    return _view(T) if l_ is None else np.array([[s_, 0, -l_ * s_], [0, s_, 3840 - 2160 * s_], [0, 0, 1.]])
Vt.view = Vt.viewr = M.VIEW = M.VIEWR = fixed_view
FACE = [(t, u) for (t, n_), u in zip(PLAN, [q[0] for q in PLAN[1:]] + [LAST]) if n_ == 'face']      # his face alone, in daylight
def ref(n, x, y): """canvas point of framing n -> the same spot of the place on the canvas of framing A (the lamp's track is written in those)"""; s_, l_ = FR[n]; return dict(x=(x / s_ + l_ - 1440) * .9, y=(y - 3840 + 2160 * s_) / s_ * .9 + 1896)
DUSK = .74
def light_(T): T = round(T * F) / F + 1e-4; return 0. if any(a <= T < b for a, b in FACE) else DUSK
M.lit = light_
def scene(t0, t1):
    """drawn from cut to cut: nothing before it, nothing after it"""
    def d(f): h = lambda c, t: f(c, c.T) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(max(0., t0 - .45) if t0 > .1 else 0., t1, dim=DUSK)(h); return f
    return d
for (t0, n_), t1 in zip(PLAN, [q[0] for q in PLAN[1:]] + [LAST]): n_ != 'face' and CAPY.append((t0, t1, 430. if n_ in 'AB' else 3080.))
# ---------------------------------------------------------------- the place
CORNER = np.array((A.WALL, A.JAMB0, 2.8)); SEC = X.Section(W, CORNER)       # the cut through the building: where the real blocks begin beside the real doorway. x = 0 is the outer face of the real wall
POST = (-2.62, 5.25, 4.0)
def edge(T): return W.canvas(T, np.array([CORNER + (0, 0, -5), CORNER + (0, 0, 14)]))[0]
X.GLASS = lambda T: (lambda e: [tuple(e[0]), tuple(e[1] + (e[1] - e[0]) * .6), (9000, -3000), (9000, 9000)])(edge(T))
# ---------------------------------------------------------------- the lamp and what it does
WALLY = dict(a=.62, f=.60, x=500, y=1000, tip=-.28, D=5.5); HIM = dict(a=1.5, f=.42, x=600, y=960, tip=-.45, D=5.5); LIMP = dict(a=1.95, x=330, y=1010, tip=-.1, D=5.5, f=.5)
CWALL = dict(ref('C', 190, 480), a=.72, f=.64, tip=-.30, D=11.); BNK = at('bank', after=11.); TOUCH = at('against') + .32
def front(n, x, y, D): return dict(ref(n, x, y), a=1.35, tip=-1.38, D=D, f=.5)
K = [(.0, WALLY),
     (.62, HIM), (1.55, dict(a=1.40, y=1050, x=640)), (2.3, dict(a=1.58, y=1010)), (2.95, dict(y=900, a=1.52)), (3.30, WALLY), (4.95, dict(x=560, y=1060, a=.70)), (at('cash'), dict(a=.40)), (at('flowing,'), dict(a=.98), dict(a=(.55, .9))), (at('multi-million'), dict(x=430, y=980, a=.60, f=.68)),
     (C2, dict(a=.9, x=300, y=1050, tip=-.5, D=5.5, f=.55, k=1.), 'cut'), (BNK, dict(tip=-1.05, a=1.0)), (at('lends') + .1, dict(a=.5, tip=-.28, x=240)), (at('against'), dict(x=940, y=1300, D=4.3, a=.55, f=.66), dict(x=(2.1, .7), y=(1.9, .8), D=(1.9, .8))),
     (at('asset', after=14.), dict(y=1200, a=.35)), (at('in', after=16.), dict(y=1700, x=860, a=.95), dict(all=(.75, .9))), (17.35, dict(a=1.25)),
     (NOT1, dict(front('D', 620, 900, 9.), a=.9, tip=-.75, k=1.), 'cut'), (NOT1 + .001, front('D', 1080, 1330, 9.), dict(all=(2.6, .75))),
     (C3, dict(WALLY, k=0.), 'cut'), (at('bank,', after=19.), dict(k=1.)), (at('you,', after=25.) - .22, HIM),
     (C5, dict(HIM, k=0., x=-900), 'cut'), (at('company.', after=33.) - .55, dict(WALLY, k=1.)),
     (C9, dict(CWALL, k=1.), 'cut'), (at('bankable?') - .1, dict(ref('C', 230, 580), a=.95)), (at('AKA'), CWALL), (at('spit') - .5, dict(a=.86)),
     (C10, WALLY, 'cut'), (43.0, dict(x=760, y=1300, D=4.6)), (43.45, dict(x=830)), (43.6, dict(x=740)), (43.85, dict(x=830)), (44.0, dict(x=700, a=.9, y=1500)), (44.8, dict(a=1.35, x=600, y=1200)), (45.3, dict(a=.5, x=640, y=1100)), (at('banks,') - .1, dict(LIMP, a=1.2)), (at('banks,') + .05, dict(k=0.)),
     (C11, dict(LIMP, k=0.), 'cut'), (at('coming', after=49.), dict(a=1.7, y=960)), (at('trading') + .2, dict(a=1.25)), (at('super') + .2, dict(a=.85, x=400, y=960)), (at('super') + .5, dict(k=.35)), (at('paid.', after=54.) + .15, dict(WALLY, k=1.)), (at('prime'), dict(x=600, y=1080, a=.70, D=5.2)),
     (at('yeah,') - .1, dict(a=1.0, y=1180)), (at('yeah,') + .22, dict(a=.45, y=980)),
     (C13, dict(CWALL, k=1.), 'cut'), (NOT2, front('C', 1080, 1330, 6.8), dict(all=(2.0, .8))), (END - .10, CWALL)]
HOW = dict(x=(1.2, .75), y=(1.2, .75), a=(1.9, .6), f=(1.9, .8), tip=(1.6, .8), k=(6., 1.), D=(1.2, .8))
def verdict(T):
    """the colour of its light: white while it looks, red = no, green = yes"""
    for a, b in ((NOT1 + .24, C3), (NOT2 + .32, END - .1)):
        if a <= T < b: return mix(WH, RED, ease((T - a) / .10))
    if C9 <= T < C10: return mix(WH, GRN, .85 * ease((T - at('make')) / 1.4))
    if C12 <= T < C13: return mix(WH, GRN, ease((T - at('yeah,')) / .35))
    if C13 <= T: return mix(GRN, WH, ease((T - NOT2 + .3) / .2))
    return WH
LAMP = X.Lamp(W, X.Track(dict(WALLY, a=.80, x=440, k=1.), K, END, HOW), base=POST, size=1.15, sign='BANK', col=verdict)
# three more who lend: they crane in from the same fence, each on its word. Later they are the sharks: four fins that circle in the dark, then stage lights on him
SHARK, STAGE, GONE = at('shark', after=28.), at('funding') - .55, at('not', after=32.); FUN = [(300, 1020, .98), (820, 900, 1.38), (1360, 900, 1.76), (1880, 1020, 2.16)]
def swim(i, T): """where fin i is while they circle over him"""; g = (T - C5) * 1.35 + i * pi / 2; return dict(x=1080 + 640 * math.cos(g), y=1330 + 250 * math.sin(g)), g
def neck(t, x, y, a, D, m, size, base, sd, **k):
    you = at('you,', after=25.) - .22 + .06 * sd; return X.Lamp(W, X.Track(dict(x=-800, y=y - 100, a=a - .5, tip=-.28, D=D, f=.32, k=0.), [(t - .30, dict(x=x, y=y, a=a)), (t + .12, dict(k=1.)), (you, dict(a=(1.15, 1.35, 1.5)[sd - 1], tip=-.5, f=.36))], END, dict(HOW, x=(1.5, .62))), base=base, model=m, size=size, seed=100 * sd, **k)
CROWD = (neck(at('investor,'), 170, 1590, .40, 5.2, 'xr_lamp2', .70, 'left', 1, rim=1.30, neck=1.0), neck(at('capital'), 520, 1850, .16, 4.9, 'xr_lamp3', .80, 'left', 2, rim=.74, neck=1.48), neck(at('financier'), 560, 640, .46, 5.6, 'xr_lamp4', .72, 'left', 3, rim=1.02, neck=1.42))
def star(i):
    x, y, a = FUN[i]; n = int((C7 - C5 + 1.2) * 12); ks = [(C5 + j / 12., dict(zip('xy', (swim(i, C5 + j / 12. + .10)[0][q] for q in 'xy'))), dict(all=(3., 1.))) for j in range(1, int((STAGE - C5) * 12))]; s0 = swim(i, C5)[0]
    return X.Lamp(W, X.Track(dict(s0, a=1.57, tip=-.35, D=6., f=.17, k=0.), ks + [(STAGE, dict(x=x, y=y, a=a), dict(all=(1.6, .8))), (STAGE + .38 + .09 * i, dict(k=1.)), (GONE + .02 + .08 * i, dict(k=0.)), (GONE + .12 + .08 * i, dict(y=-900))], END, dict(HOW, y=(.9, .9))), model=('xr_lamp4', 'xr_lamp3', 'xr_lamp2', 'xr_lamp4')[i], size=.78, seed=300 + 20 * i, rim=(1.02, .74, 1.30, 1.02)[i], neck=(1.42, 1.48, 1.0, 1.42)[i], col=lambda T: mix(WH, GRN, ease((T - at('entrepreneur,')) / .3)))
STARS = [star(i) for i in range(4)]
def beams(T):
    if any(a <= T < b for a, b in FACE): return []
    return [LAMP.beam(T)] + ([l.beam(T) for l in CROWD] if C3 <= T < C4 else [l.beam(T) for l in STARS] if C5 <= T < C8 else [])
# the wall opens as a true circle round the spot where the light lands (y, z on the real wall), and closes when the light leaves: (from, how long it takes, y, z, until)
OPENS = [(-9., .1, 3.4, 6., .78), (3.52, .85, 3.5, 6.4, C1), (TOUCH, .95, 3.9, 6.6, NOT1), (at('bank,', after=19.) + .10, .9, 3.5, 6.4, at('you,', after=25.) - .12), (at('company.', after=33.) - .20, .5, 3.5, 6.4, C8), (C9 - 1, .1, 3.4, 5., C10), (at('paid.', after=54.) + .25, .01, 3.5, 6.4, C13), (C13 - 1, .1, 3.4, 5., NOT2 + .12), (END - .02, .1, 3.4, 5., 99)]
def opening(T):
    for a, d, y, z, b in OPENS:
        if a <= T < b + .18: return y, z, .1 + 11.5 * cl((T - a) / d) ** 1.7 if T < a + d else 99., 1 - ease((T - b) / .16)
    return 0, 0, 0., 0.
def open_(T): y, z, r, k = opening(T); return None if r > 90 else [(-9, -9), (-8, -9), (-9, -8)] if r <= 0 else X.ring(W, T, y, z, r)
X.BEAMS = beams; X.OPEN = open_; X.CLEAR = lambda T: opening(T)[3]
def bricks(c, T):
    """its rim: the real joints in chalk"""
    y, z, r, k = opening(T)
    if 0 < r < 90:
        with X.in_light(c): X.joints(c, W, y, z, r, a=min(1., r) * (1 - ease((r - 6.5) / 5)), zlim=(-2., 9.6))
# ---------------------------------------------------------------- the company in the wall
ROUTE = [(3.2, 12.), (3.2, 5.02), (.18, 5.02), (.18, 3.12), (2.3, 3.12), (2.3, 1.42), (.18, 1.42), (.18, -.18), (1.08, -.18), (1.08, -1.02)]
FLOW = X.Stream(ROUTE, [(0, .30), (9.8, .29), (14, .26), (17.5, .22), (20, .19), (22, .17)], r=.2); ln_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(ROUTE), axis=0).T))] - np.arange(len(ROUTE)) * .09; IN1, TURN1, IN2, TURN2, IN3, TURN3, IN4, SPOUT = ln_[1], ln_[2], ln_[3], ln_[4], ln_[5], ln_[6], ln_[7], ln_[8]
V = lambda T, y=-.02, x=1.5, z=3.: SEC(T, y, (x, z))
def man(c, T, x, z, h=1.4, seed=0, hair=0, y=.35, **k): return G.figure(c, SEC(T, y, (x, z)), G.stand(0, 0, **k), h, at=(x, z), hair=hair, seed=seed)
def line(c, T, q, w=10, col=WH, y=.35, sd=0): v = SEC(T, y, q[0]); c.pen(v.px(q), col, w * v.k, seed=sd, wob=.5)
ln = line
def poly(c, T, q, w=10, col=WH, y=.35, sd=0, fill=CARD):
    v = SEC(T, y, q[0]); p = v.px(q); c.fill(p, fill); n = len(p)
    for i in range(n): c.pen([p[i], p[(i + 1) % n]], col, w * v.k, seed=sd + i, wob=.5)
def say(c, T, s, x, z, h, p=1., col=WH, y=.2, align='c'):
    """a word on the back of a room; h = height of its capitals"""
    a, _ = M.lettering(s, 150); hh = h * a.shape[0] / (150 * 1.36) * 2 / 2; ww = hh * a.shape[1] / a.shape[0]; x0 = x - ww / 2 if align == 'c' else x; c.words(s, SEC(T, y).px([(x0, z + hh / 2), (x0 + ww, z + hh / 2), (x0 + ww, z - hh / 2), (x0, z - hh / 2)]), p, col)
def water(c, T, x0, x1, z0, z1, k, sd=0):
    """what stands in a vessel, k = 0..1 full, with a small wave"""
    if k <= .01: return
    v = V(T); u = np.linspace(0, 1, 15); zt = z0 + (z1 - z0) * k; q = np.c_[x0 + (x1 - x0) * u, zt + .022 * np.sin(u * 7 + T * 6 + sd) * min(1, k * 4)]; p = v.px(np.r_[q, [(x1, z0), (x0, z0)]]); c.fill(p, mix(CARD, GRN, .62)); c.pen(p[:15], GRN, 9 * v.k, seed=sd, wob=.4)
CUP = (1.08, .36, .27, -.92, -1.50); TANK = (.50, 1.74, -2.22, -1.72)       # the bank's cup: middle, half width above and below, top, bottom. What stays: left, right, bottom, top
def cellar(c, T, cup=0., tank=0., fall=0., labels=0.):
    """what is left at the bottom: first the bank's cup, then the rest"""
    x0, x1, z0, z1 = TANK; cx, a, b, zt, zb = CUP; v = V(T); ln = lambda c, T, q, w, sd: line(c, T, q, w, sd=sd, y=-.02)
    ln(c, T, [(cx, zb), (cx, z0 + .04)], 11, sd=155); water(c, T, x0 + .03, x1 - .03, z0, z1, tank, 3)
    if fall > 0:                                                              # full: it runs over both rims
        for sg in (-1, 1): X.Stream([(cx + sg * (a - .08), zt + .015), (cx + sg * (a + .07), zt - .005), (cx + sg * (a + .10), z0 + (z1 - z0) * max(tank, .06) - .02)], [(0, .06), (1, .085)], r=.06).draw(c, v, T, d1=.03 + 1.2 * ease(fall), w=7, flecks=0., seed=sg)
    for i, (p, r) in enumerate((((x0, z1 + .10), (x0, z0)), ((x0, z0), (x1, z0)), ((x1, z0), (x1, z1 + .10)))): ln(c, T, [p, r], 13, sd=151 + i)
    q = [(cx - a, zt), (cx - b, zb), (cx + b, zb), (cx + a, zt)]; poly_ = v.px(q); c.fill(poly_, CARD); k = cl(cup); wx = lerp(b, a, .5 + .5 * k)
    if k > .01: u = np.linspace(-1, 1, 13); h = zb + (zt - zb) * k; ww = lerp(b, a, k) - .02; s_ = np.c_[cx + u * ww, h + .014 * np.sin(u * 5 + T * 7)]; p = v.px(np.r_[s_, [(cx + b - .02, zb + .02), (cx - b + .02, zb + .02)]]); c.fill(p, mix(CARD, GRN, .62)); c.pen(p[:13], GRN, 9 * v.k, seed=9, wob=.3)
    for i, (p, r) in enumerate(zip(q, q[1:])): ln(c, T, [p, r], 14, sd=160 + i)
    if labels > 0: say(c, T, 'LOAN', cx, (zt + zb) / 2 - .02, .19, cl(labels * 2), y=-.02); say(c, T, 'PROFIT', (x0 + x1) / 2, (z0 + z1) / 2, .26, cl(labels * 2 - 1), y=-.02)
def company(c, T, flow=None, k=1., cup=0., tank=0., fall=0., labels=0., stamp=None, people=True):
    """everything behind the wall, T moves it. flow = how far the stream has come"""
    B.draw(c, [B.item('xr_house', pos=CORNER, w=.9, dim=.85, seed=3)], w=11, key='house'); FLOW.draw(c, V(T), T, flow, k=k, w=8); cellar(c, T, cup, tank, fall, labels)
    if not people: return
    pr = .5 + .5 * math.sin(T * 5.2); z = 5.2                                # 1 somebody on the table, somebody at work: that is what comes in
    ln(c, T, [(1.35, z + .72), (2.65, z + .72)], 13, sd=5); ln(c, T, [(1.55, z + .72), (1.55, z + .02)], 11, sd=6); ln(c, T, [(2.45, z + .72), (2.45, z + .02)], 11, sd=7)
    man(c, T, 2.05, z + .73, 1.35, seed=3, hair=3, hip=.12, lean=1.5, tilt=-.1, flx=-.42, flz=.10, frx=-.42, frz=.14, al=1.2, bl=.6, ar=1.1, br=.6, lid=1., mouth=.6)
    man(c, T, 1.05, z, 1.55, seed=2, hair=2, al=1.15 + .10 * pr, bl=.25, ar=1.28 + .10 * pr, br=.1, lean=.14 + .05 * pr, tilt=.25, eyx=.3, eyz=-.6, flx=-.1, frx=.12)
    z = 3.3; ln(c, T, [(1.15, z + .62), (2.95, z + .62)], 12, sd=9)           # 2 the years, one binder beside the other
    for i in range(5): x = 1.32 + .32 * i; poly(c, T, [(x, z + .64), (x + .24, z + .64), (x + .24, z + 1.22), (x, z + 1.22)], 9, sd=20 + 4 * i); ln(c, T, [(x + .06, z + 1.05), (x + .18, z + 1.05)], 7, sd=60 + i)
    man(c, T, .82, z, 1.22, seed=4, hair=1, al=1.7, bl=.3, ar=.3, br=.4, eyx=.4, eyz=.3)
    z = 1.6                                                                   # 3 the staff, each with a pot of their own
    for i, x in enumerate((.85, 1.55)): man(c, T, x, z, 1.1, seed=5 + i, hair=(0, 3)[i], al=.9, bl=.9, ar=1.1, br=.8, mouth=.9); poly(c, T, [(x + .20, z + .42), (x + .44, z + .42), (x + .46, z + .66), (x + .18, z + .66)], 9, GRN, sd=80 + 4 * i, fill=mix(CARD, GRN, .5))
    z = 0.; ln(c, T, [(.95, z + .45), (1.75, z + .45)], 12, sd=11); ln(c, T, [(1.05, z + .45), (1.05, z + .02)], 10, sd=12); ln(c, T, [(1.65, z + .45), (1.65, z + .02)], 10, sd=13); st = abs(math.sin(T * 1.6)) ** .5 * .28 if stamp is None else stamp      # 4 the tax: a stamp
    man(c, T, .72, z, 1.0, seed=8, hair=2, al=1.5, bl=.2, ar=1.3, br=.2, eyx=.4, eyz=-.4); poly(c, T, [(1.2, z + .47 + st), (1.5, z + .47 + st), (1.5, z + .56 + st), (1.2, z + .56 + st)], 9, sd=90); ln(c, T, [(1.35, z + .56 + st), (1.35, z + .78 + st)], 12, sd=95)
def lampset(c, T, crowd=False):
    with W.on(c):
        if crowd: [l.draw(c) for l in CROWD]
        LAMP.draw(c)
FULL = dict(cup=1., tank=.8, fall=1.)
def look_in(c, T, **k):
    with X.inside(c), W.on(c): company(c, T, **{**FULL, **k})
    bricks(c, T)
# ---------------------------------------------------------------- 1  having no money is not the obstacle
@scene(0, C1)
def no_obstacle(c, T): look_in(c, T); lampset(c, T)
# 2  a bank lends against the business
@scene(C2, NOT1)
def against(c, T): look_in(c, T); lampset(c, T)
@scene(NOT1, C3)
def not_you(c, T): lampset(c, T)
# 3  the bank, an investor, a capital provider, a financier
@scene(C3, C4)
def four(c, T): look_in(c, T); lampset(c, T, True)
def fin(c, T, i):
    """a fin cuts through the dark: all you see of a lamp that is not lit yet"""
    p, g = swim(i, T); q = STARS[i].pose(T); go = ease((T - STAGE - .3) / .3); a = W.canvas(T, q['neck'])[0][0]; d = -math.sin(g); near = .72 + .34 * (.5 + .5 * math.sin(g)); h = 250 * near; w = 230 * near * (.35 + .65 * abs(d)) * (1 if d >= 0 else -1); dv = M.VIEW(T)[0, 0] / .9
    if go >= 1: return
    P = [(-.5, 0), (-.30, .42), (.02, .82), (.36, 1.0), (.30, .66), (.34, .30), (.50, 0)]; Q = np.array([(a[0] + x * w * dv, a[1] - z * h * dv) for x, z in P]); u = np.linspace(0, 1, 26); from_ = np.arange(len(P)) / (len(P) - 1); S = np.stack([np.interp(u, from_, Q[:, j]) for j in (0, 1)], 1); S = X._round(Q, 60 * near, 5)
    dim = 1 - go; col = tuple(v * dim + (1 - dim) * 14 for v in WH); c.fill(np.r_[S, S[:1]], CARD); c.pen(S, col, 15 * near, seed=300 + i)
    for k_ in (1, 2): e = 1 + .5 * k_; y = a[1] + 14 * k_ * near; c.pen([(a[0] - abs(w) * .55 * e, y + 10 * math.sin(T * 5 + k_)), (a[0], y + 4 * k_), (a[0] + abs(w) * .55 * e, y + 10 * math.sin(T * 5 + 2 + k_))], tuple(v * .55 * dim for v in WH), 9 * near, seed=320 + 3 * i + k_)
# 4  the shark tank: that is funding the entrepreneur, not the company
@scene(C5, C8)
def sharks(c, T):
    look_in(c, T); p = ease((T - STAGE - .25) / .35)
    if p < 1: [fin(c, T, i) for i in sorted(range(4), key=lambda i: math.sin(swim(i, T)[1]))]
    with W.on(c):
        if p > 0 and T < GONE + 1.3: [l.draw(c, p=p) for l in STARS]
        LAMP.draw(c)
# 5  is this asset bankable?
SPIT = at('spit'); SIPS = [at('make'), at('debt'), at('repayments?')]
@scene(C9, C10)
def bankable(c, T):
    fl = keys(T, (C9, IN3 - .5), (at('can', after=37.), IN4 - 1.4), (SPIT - .05, SPOUT)); fl = min(FLOW.L, fl + max(0., (T - SPIT) * 4)) if T > SPIT - .05 else fl; q = cl((T - SPIT - .18) / .7); cup = q - sum(.62 * ease((T - s) / .16) * (1 - ease((T - s - .16) / .28)) for s in SIPS)
    with X.inside(c), W.on(c):
        company(c, T, flow=fl, cup=cup, tank=.92 * cl((T - SPIT - 1.1) / 1.9), fall=cl((T - SPIT - .85) / .3), labels=cl((T - SPIT - .1) / 1.3))
        if T > SPIT + .55:                                                    # the bank helps itself, a cup at a time, through a straw
            o = LAMP.pose(T); a = o['mid'] + o['axis'] * .1; e = SEC.P([(CUP[0] - .20, CUP[4] + .10)], -.04)[0]; m = (a + e) / 2 + np.array((.55, -1.2, .9)); u = np.linspace(0, ease((T - SPIT - .55) / .45), 40)[:, None]; p = (1 - u) ** 2 * a + 2 * u * (1 - u) * m + u * u * e; c.path(p, WH, 30, seed=171); c.path(p, CARD, 17, seed=171)
            for s in SIPS:
                g = (T - s - .04) / .40
                if 0 < g < 1.35: b1, b0 = 1 - max(0, g - .35), 1 - g; v = np.linspace(cl(b0), cl(b1), 14)[:, None]; c.path((1 - v) ** 2 * a + 2 * v * (1 - v) * m + v * v * e, GRN, 20, seed=172)
    lampset(c, T)
# 6  why most people aren't getting the loans: nobody showed the lamp what is inside
@scene(C10, KNOW)
def only_a_wall(c, T): lampset(c, T)
# 7  revenue, a trading history, super paid, tax paid
PAID = at('paid.', after=54.); ROOMZ = ((5.2, 7.5), (3.3, 4.84), (1.6, 2.94), (0., 1.24)); WORDS = (('REVENUE',), at('revenue')), (('HISTORY',), at('trading')), (('SUPER', 'PAID'), at('super')), (('TAX', 'PAID'), at('tax'))
def rooms(T):
    if not C11 <= T < C13: return []
    v = V(T); return [(v.px([(-.02, a - .4), (6, a - .4), (6, b + .02), (-.02, b + .02)]), ease((T - t + .05) / .20)) for (a, b), (_, t) in zip(ROOMZ, WORDS)]
X.SELF = rooms
@scene(C11, C13)
def present(c, T):
    tr = [w[1] for w in WORDS]; fl = keys(T, (tr[0] - .25, 3.), (tr[0] + .6, TURN1), (tr[1], IN2 - .4), (tr[1] + .7, TURN2), (tr[2], IN3 - .3), (tr[2] + .6, TURN3), (tr[3], IN4 - .2), (tr[3] + .7, SPOUT), (tr[3] + 1.2, FLOW.L))
    with X.inside(c), W.on(c):
        company(c, T, flow=fl, cup=cl((T - PAID - .7) / .6), tank=.9 * cl((T - PAID - 1.3) / 2.5), fall=cl((T - PAID - 1.3) / .3), labels=0., people=False)
        for (a, b), (s, t), h in zip(ROOMZ, WORDS, (.60, .54, .40, .36)):
            n = len(s); z = (a + b) / 2
            for j, w_ in enumerate(s): t1 = t if j == 0 else (at('paid,', after=53.) if a > 1 else PAID); say(c, T, w_, (1.62, 1.62, 1.22, 1.22)[ROOMZ.index((a, b))], z + (.30 if n > 1 and j == 0 else -.28 if n > 1 else 0) * (1 if a > 1 else .92), h, cl((T - t1) / .28))
    for i, ((a, b), (s, t)) in enumerate(zip(ROOMZ, WORDS)):                  # and a tick for each, on the dark side of the wall
        t1 = t + .42 if len(s) == 1 else (at('paid,', after=53.) if i == 2 else PAID) + .22
        if T > t1: q = SEC(T, 0., (-.35, (a + b) / 2)).px([(-.50, (a + b) / 2)])[0] + (0, 10); c.pen([q + (-62, 6), q + (-18, 56), q + (78, -72)], GRN, 26, cl((T - t1) / .2), seed=400 + i)
    lampset(c, T); notes(c, T)
def notes(c, T):
    """how much do you want? The light turns into money"""
    t0 = at('how', after=58.) - .12
    if T < t0: return
    g = np.random.default_rng(5); b = LAMP.beam(T); ca, cb = b.a, b.b
    for i in range(52):
        t = T - t0 - i * .024; r = g.random(8)
        if t < 0: continue
        d = b.d + (r[0] - .5) * 1.7 * b.half; p0 = ca + (cb - ca) * (.15 + .7 * (.5 + (r[0] - .5) * -.8)); v0 = 2300 + 1100 * r[2]; dist = v0 * (1 - math.exp(-t * 1.3)) / 1.3; p = p0 + np.array((math.cos(d), math.sin(d))) * dist + np.array((60 * math.sin(3 * t + 6 * r[3]), 300 * t * t)); th = 6.3 * r[4] + (r[5] - .5) * 6 * t; fl = math.cos(5.5 * t * (.6 + r[6]) + 6 * r[7]); h, w = 66, 126; ux = np.array((math.cos(th), math.sin(th))); uy = np.array((-math.sin(th), math.cos(th))) * (.25 + .75 * abs(fl)); s_ = min(1., .35 + t * 2.4) * (.8 + .5 * r[2]); q = [p + ux * a * w * s_ + uy * e * h * s_ for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c.fill(q, mix(CARD, GRN, .50 + .25 * fl)); [c.pen([q[j], q[(j + 1) % 4]], GRN, 9, seed=i + j, wob=.4) for j in range(4)]; c.pen([p + ux * 27 * math.cos(a) * s_ + uy * 27 * math.sin(a) * s_ for a in np.linspace(0, 2 * pi, 12)], GRN, 7, seed=i, wob=.3)
# 8  fund the asset, not you
@scene(C13, LAST)
def fund_the_asset(c, T): look_in(c, T, labels=1.); lampset(c, T)
