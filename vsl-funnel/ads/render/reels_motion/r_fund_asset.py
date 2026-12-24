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
PLAN = [(0., .9, 1440.), (C1, S0, None), (C2, .8, 1140.), (C3, .9, 1440.), (C4, S0, None), (C5, .9, 1440.), (C8, S0, None), (C9, S0, 2627.), (C10, .9, 1440.), (47.0, S0, None), (C11, .9, 1440.), (C13, S0, 2627.)]
for t0, s_, l_ in PLAN:
    for e in [t0] + [e - .0205 for e in EDGES if t0 + .1 < e < min([q[0] for q in PLAN if q[0] > t0] or [END]) - .1]: cam(max(0., e), s_, .5 if l_ is None else (md(e + .06) - l_) * s_ / 2160, 0)
FACE = [(C1, C2), (C4, C5), (C8, C9), (47.0, C11)]                           # his face alone, in daylight
DUSK = .74
def light_(T): T = round(T * F) / F + 1e-4; return 0. if any(a <= T < b for a, b in FACE) else DUSK
M.lit = light_
def scene(t0, t1):
    """drawn from cut to cut: nothing before it, nothing after it"""
    def d(f): h = lambda c, t: f(c, c.T) if t0 - 1e-3 <= round(c.T * F) / F < t1 - 1e-3 else None; h.__name__ = f.__name__; h.__module__ = f.__module__; shot(max(0., t0 - .45) if t0 > .1 else 0., t1, dim=DUSK)(h); return f
    return d
for a, b in ((0, C1), (C2, C4), (C5, C8), (C10, 47.0), (C11, C13)): CAPY.append((a, b, 430.))
CAPY.append((C9, C10, 3080.)); CAPY.append((C13, LAST, 3080.))
# ---------------------------------------------------------------- the place
CORNER = np.array((A.WALL, A.JAMB0, 2.8)); SEC = X.Section(W, CORNER)       # the cut through the building: where the real blocks begin beside the real doorway. x = 0 is the outer face of the real wall
POST = (-2.62, 5.25, 4.0)
def edge(T): return W.canvas(T, np.array([CORNER + (0, 0, -5), CORNER + (0, 0, 14)]))[0]
X.GLASS = lambda T: (lambda e: [tuple(e[0]), tuple(e[1] + (e[1] - e[0]) * .6), (9000, -3000), (9000, 9000)])(edge(T))
# ---------------------------------------------------------------- the lamp and what it does
WALLY = dict(a=.62, f=.60, x=470, y=1000, tip=-.28, D=5.5); HIM = dict(a=1.5, f=.42, x=600, y=960, tip=-.45, D=5.5); US = dict(a=1.2, x=1000, y=1700, tip=-1.36, D=1.5, f=.5); AWAY = dict(a=2.5, x=330, y=1120, tip=-.2, D=5.5)
NOT1, NOT2 = at('not', 1), at('not', after=60.); BNK = at('bank', after=11.)
K = [(.0, WALLY),
     (.62, HIM), (1.55, dict(a=1.40, y=1050, x=640)), (2.3, dict(a=1.58, y=1010)), (2.95, dict(y=900, a=1.52)), (3.30, WALLY), (4.95, dict(x=560, y=1060, a=.70)), (at('cash'), dict(a=.40)), (at('flowing,'), dict(a=.98), dict(a=(.55, .9))), (at('multi-million'), dict(x=430, y=980, a=.60, f=.68)),
     (C2, dict(a=.9, x=300, y=1050, tip=-.5, D=5.5, f=.55, k=1.), 'cut'), (BNK, dict(tip=-1.15, a=1.0)), (at('lends') + .1, dict(a=.5, tip=-.28)), (at('against'), dict(x=900, y=1300, D=4.3, a=.55, f=.66), dict(x=(1.9, .8), y=(1.9, .8), D=(1.9, .8))),
     (at('asset', after=14.), dict(y=1200, a=.35)), (at('in', after=16.), dict(y=1700, x=860, a=.95), dict(all=(.75, .9))), (17.35, dict(a=1.25)), (NOT1 - .25, US, dict(all=(2.0, .9))),
     (C3, dict(WALLY, k=0.), 'cut'), (at('bank,', after=19.), dict(k=1.)), (at('you,', after=25.) - .22, HIM),
     (C5, dict(HIM, k=0.), 'cut'), (at('funding') - .1, dict(k=1.)), (at('company.', after=33.) - .25, WALLY),
     (C9, dict(x=860, y=1800, D=4.2, a=.75, f=.62, tip=-.28, k=1.), 'cut'), (at('bankable?') - .1, dict(x=900, y=1860, a=.9)), (at('AKA'), dict(a=.6, y=1800)), (at('spit') - .5, dict(a=.95, y=1840)),
     (C10, WALLY, 'cut'), (43.0, dict(x=760, y=1300, D=4.6)), (43.45, dict(x=830)), (43.6, dict(x=740)), (43.85, dict(x=830)), (44.0, dict(x=700, a=.9, y=1500)), (44.8, dict(a=1.35, x=600, y=1200)), (45.3, dict(a=.5, x=640, y=1100)), (at('banks,') + .1, AWAY), (at('banks,') + .35, dict(k=0.)),
     (C11, dict(AWAY, k=0.), 'cut'), (at('coming', after=49.), dict(a=2.2)), (at('trading') + .2, dict(a=1.75, y=1060)), (at('super') + .2, dict(a=1.0, x=420, y=1000)), (at('super') + .5, dict(k=.35)), (at('paid.', after=54.) + .15, dict(WALLY, k=1.)), (at('prime'), dict(x=640, y=1120, a=.72, D=5.0)),
     (at('yeah,') - .1, dict(a=1.0, y=1200)), (at('yeah,') + .22, dict(a=.45, y=1000)),
     (C13, dict(x=860, y=1800, D=4.2, a=.75, f=.66, tip=-.28, k=1.), 'cut'), (NOT2 - .22, US, dict(all=(2.0, .9))), (END - .12, WALLY)]
HOW = dict(x=(1.2, .75), y=(1.2, .75), a=(1.9, .6), f=(1.9, .8), tip=(1.6, .8), k=(6., 1.), D=(1.2, .8))
def verdict(T):
    """the colour of its light: white while it looks, red = no, green = yes"""
    for a, b in ((NOT1 + .16, C3), (NOT2 + .16, END - .1)):
        if a <= T < b: return mix(WH, RED, ease((T - a) / .12))
    if C5 <= T < C8: return mix(WH, GRN, ease((T - at('entrepreneur,')) / .3) * (1 - ease((T - at('company.', after=33.) + .3) / .2)))
    if C9 <= T < C10: return mix(WH, GRN, .8 * ease((T - 40.6) / 1.2))
    if C12 <= T < C13: return mix(WH, GRN, ease((T - at('yeah,')) / .35))
    if C13 <= T: return mix(GRN, WH, ease((T - NOT2 + .2) / .2))
    return WH
LAMP = X.Lamp(W, X.Track(dict(WALLY, a=.80, x=440, k=1.), K, END, HOW), base=POST, size=1.15, sign='BANK', col=verdict)
# three more who lend: they crane in from the same fence, each on its word
def neck(t, x, y, a, D, m, size, base, sd, **k):
    off = dict(x=-700, y=y - 100, a=a - .5, tip=-.28, D=D, f=.30, k=0.); on = dict(x=x, y=y, a=a); you = at('you,', after=25.) - .22 + .05 * sd
    return X.Lamp(W, X.Track(off, [(t - .30, on), (t + .12, dict(k=1.)), (you, dict(a=1.45 + .12 * (2 - sd), tip=-.5, f=.36)), (C5, dict(a=1.45 + .12 * (2 - sd), tip=-.5, k=0., f=.36), 'cut'), (at('funding') - .1 + .09 * sd, dict(k=1.)), (at('not', after=32.) + .07 * sd, dict(k=0.)), (at('not', after=32.) + .2 + .1 * sd, dict(x=-900))], END, dict(HOW, x=(1.5, .62))), base=base, model=m, size=size, col=verdict if False else (lambda T: verdict(T) if C5 <= T else WH), seed=100 * sd, **k)
L2 = neck(at('investor,'), 760, 640, .72, 6.2, 'xr_lamp2', .95, (-2.7, 6.4, 3.8), 1, rim=1.30, neck=1.0)
L3 = neck(at('capital'), 330, 1560, .36, 4.9, 'xr_lamp3', .95, (-2.7, 4.6, 3.4), 2, rim=.74, neck=1.48)
L4 = neck(at('financier'), 830, 1560, .30, 5.9, 'xr_lamp4', .95, (-2.7, 7.4, 3.4), 3, rim=1.02, neck=1.42)
CROWD = (L2, L4, L3)
def beams(T):
    o = [] if (C1 <= T < C2 or C4 <= T < C5 or C8 <= T < C9 or 47.0 <= T < C11) else [LAMP.beam(T)]
    if C3 <= T < C7 + .4: o += [l.beam(T) for l in CROWD]
    return o
def clear(T):
    if C10 <= T < C11: return 0.                                              # nobody has presented it: in the light it is only a wall
    if C11 <= T < at('paid.', after=54.): return 0.
    return 1 - ease((LAMP.pose(T)['a'] - .98) / .22) if not C9 <= T < C10 else 1.
X.BEAMS = beams; X.CLEAR = clear
# ---------------------------------------------------------------- the company in the wall
ROUTE = [(3.2, 12.), (3.2, 5.02), (.18, 5.02), (.18, 3.12), (2.3, 3.12), (2.3, 1.42), (.18, 1.42), (.18, -.18), (1.05, -.18), (1.05, -1.05)]
FLOW = X.Stream(ROUTE, [(0, .30), (9.8, .29), (14, .26), (17.5, .22), (20, .19), (22, .17)], r=.2); ln_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(ROUTE), axis=0).T))] - np.arange(len(ROUTE)) * .09; IN1, TURN1, IN2, TURN2, IN3, TURN3, IN4, SPOUT = ln_[1], ln_[2], ln_[3], ln_[4], ln_[5], ln_[6], ln_[7], ln_[8]
V = lambda T, y=-.02, x=1.5, z=3.: SEC(T, y, (x, z))
def man(c, T, x, z, h=1.4, seed=0, hair=0, y=.35, **k): return G.figure(c, SEC(T, y, (x, z)), G.stand(0, 0, **k), h, at=(x, z), hair=hair, seed=seed)
def ln(c, T, q, w=10, col=WH, y=.35, sd=0): v = SEC(T, y, q[0]); c.pen(v.px(q), col, w * v.k, seed=sd, wob=.5)
def poly(c, T, q, w=10, col=WH, y=.35, sd=0, fill=CARD):
    v = SEC(T, y, q[0]); p = v.px(q); c.fill(p, fill); n = len(p)
    for i in range(n): c.pen([p[i], p[(i + 1) % n]], col, w * v.k, seed=sd + i, wob=.5)
def say(c, T, s, x, z, h, p=1., col=WH, y=.2, align='c'):
    """a word on the back of a room; h = height of its capitals"""
    a, _ = M.lettering(s, 150); hh = h * a.shape[0] / (150 * 1.36) * 2 / 2; ww = hh * a.shape[1] / a.shape[0]; x0 = x - ww / 2 if align == 'c' else x; c.words(s, SEC(T, y).px([(x0, z + hh / 2), (x0 + ww, z + hh / 2), (x0 + ww, z - hh / 2), (x0, z - hh / 2)]), p, col)
def water(c, T, x0, x1, z0, z1, k, sd=0):
    """what stands in a vessel, k = 0..1 full, with a small wave"""
    if k <= .01: return
    v = V(T, .3); u = np.linspace(0, 1, 15); zt = z0 + (z1 - z0) * k; q = np.c_[x0 + (x1 - x0) * u, zt + .022 * np.sin(u * 7 + T * 6 + sd) * min(1, k * 4)]; p = v.px(np.r_[q, [(x1, z0), (x0, z0)]]); c.fill(p, mix(CARD, GRN, .62)); c.pen(p[:15], GRN, 9 * v.k, seed=sd, wob=.4)
def cellar(c, T, cup=0., tank=0., fall=0., labels=0.):
    """what is left at the bottom: first the bank's cup, then the rest"""
    x0, x1, z0, z1 = .56, 1.98, -2.18, -1.62; water(c, T, x0 + .03, x1 - .03, z0, z1, tank, 3); poly_ = [(x0, z1 + .06), (x0, z0), (x1, z0), (x1, z1 + .06)]
    for a, b in zip(poly_, poly_[1:]): ln(c, T, [a, b], 12, sd=151)
    ln(c, T, [(1.05, z0 + .04), (1.05, -1.55)], 11, sd=155); ln(c, T, [(.93, -1.55), (1.17, -1.55)], 11, sd=156); a, b, d = .24, .19, .42; zt, zb = -1.12, -1.12 - d
    if fall > 0:                                                              # full: it runs over both rims
        for sg in (-1, 1): e = ease(fall); X.Stream([(1.05 + sg * .2, zt + .02), (1.05 + sg * (a + .07), zt - .02), (1.05 + sg * (a + .10), z0 + (z1 - z0) * max(tank, .05))], [(0, .05), (1, .07)], r=.05).draw(c, V(T, .3), T, d1=.02 + 1.2 * e, w=6, flecks=.0, seed=sg)
    water(c, T, 1.05 - lerp(b, a, .5), 1.05 + lerp(b, a, .5), zb, zt, cup, 7); q = [(1.05 - a, zt), (1.05 - b, zb), (1.05 + b, zb), (1.05 + a, zt)]
    for i, (p, r) in enumerate(zip(q, q[1:])): ln(c, T, [p, r], 12, sd=160 + i)
    if labels > 0: say(c, T, 'LOAN', .62, -1.33, .17, cl(labels * 2)); say(c, T, 'PROFIT', 1.27, -1.90, .26, cl(labels * 2 - 1))
def company(c, T, flow=None, k=1., cup=0., tank=0., fall=0., labels=0., stamp=None):
    """everything behind the wall, T moves it. flow = how far the stream has come"""
    B.draw(c, [B.item('xr_house', pos=CORNER, w=.9, dim=.85, seed=3)], w=11, key='house'); FLOW.draw(c, V(T), T, flow, k=k, w=8)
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
    cellar(c, T, cup, tank, fall, labels)
def lampset(c, T, crowd=False):
    with W.on(c):
        if crowd: [l.draw(c) for l in CROWD]
        LAMP.draw(c)
# ---------------------------------------------------------------- 1  having no money is not the obstacle
@scene(0, C1)
def no_obstacle(c, T):
    with X.inside(c), W.on(c): company(c, T, cup=1., tank=.6)
    lampset(c, T)
@scene(C2, C3)
def against(c, T):
    with X.inside(c), W.on(c): company(c, T, cup=1., tank=.6)
    lampset(c, T)
@scene(C3, C4)
def four(c, T):
    with X.inside(c), W.on(c): company(c, T, cup=1., tank=.6)
    lampset(c, T, True)
@scene(C5, C8)
def sharks(c, T):
    with X.inside(c), W.on(c): company(c, T, cup=1., tank=.6)
    lampset(c, T, T < C7 + .4)
SPIT = at('spit')
@scene(C9, C10)
def bankable(c, T):
    fl = keys(T, (C9, TURN2 + .6), (at('can', after=37.), IN4 - 1.2), (SPIT - .05, SPOUT)); fl = fl + max(0., (T - SPIT) * 6) if T > SPIT - .05 else fl; q = cl((T - SPIT - .15) / .75); over_ = cl((T - SPIT - .95) / .3); sips = [at('make'), at('debt'), at('repayments?')]; cup = q - sum(.55 * ease((T - s) / .16) * (1 - ease((T - s - .16) / .30)) for s in sips)
    with X.inside(c), W.on(c): company(c, T, flow=min(fl, FLOW.L), cup=cup, tank=.75 * cl((T - SPIT - 1.2) / 2.2), fall=over_, labels=cl((T - SPIT - .3) / 1.6))
    lampset(c, T)
    if T > SPIT + .6:                                                         # it helps itself through a straw
        with X.inside(c), W.on(c):
            o = LAMP.pose(T); a = o['mid'] + o['axis'] * .1; e = SEC.P([(1.0, -1.36)], .3)[0]; m = (a + e) / 2 + np.array((.5, 0, .75)); u = np.linspace(0, ease((T - SPIT - .6) / .5), 40)[:, None]; p = (1 - u) ** 2 * a + 2 * u * (1 - u) * m + u * u * e; c.path(p, WH, 26, seed=171); c.path(p, CARD, 15, seed=171)
            for s in sips:
                g = (T - s - .05) / .42
                if 0 < g < 1.25: b1, b0 = 1 - max(0, g - .25), 1 - g; v = np.linspace(cl(b0), cl(b1), 14)[:, None]; c.path((1 - v) ** 2 * a + 2 * v * (1 - v) * m + v * v * e, GRN, 17, seed=172)
@scene(C10, 47.0)
def only_a_wall(c, T): lampset(c, T)
ROOMZ = ((5.2, 7.5), (3.3, 4.84), (1.6, 2.94), (0., 1.24)); WORDS = (('REVENUE', at('revenue')), ('HISTORY', at('trading')), ('SUPER PAID', at('super')), ('TAX PAID', at('tax')))
def rooms(T):
    if not C11 <= T < C13: return []
    v = V(T); return [(v.px([(.38, a - .4), (6, a - .4), (6, b + .02), (.38, b + .02)]), ease((T - t) / .22)) for (a, b), (_, t) in zip(ROOMZ, WORDS)]
X.SELF = rooms
@scene(C11, C13)
def present(c, T):
    tr = [w[1] for w in WORDS]; fl = keys(T, (tr[0] - .3, 1.5), (tr[0] + .7, TURN1), (tr[1], IN2 - .4), (tr[1] + .8, TURN2), (tr[2], IN3 - .3), (tr[2] + .6, TURN3), (tr[3], IN4 - .2), (tr[3] + .7, SPOUT), (tr[3] + 1.2, FLOW.L)); pd = at('paid.', after=54.); st = .30 * (1 - ease((T - pd + .1) / .1)) + .3 * ease((T - pd - .5) / .4)
    with X.inside(c), W.on(c):
        company(c, T, flow=fl, cup=cl((T - pd - .8) / .6), tank=.8 * cl((T - pd - 1.4) / 2.5), fall=cl((T - pd - 1.4) / .3), stamp=st)
        for (a, b), (s, t) in zip(ROOMZ, WORDS): say(c, T, s, 1.9 if a > 3 else 1.55, b - .20, .24 if a > 3 else .2, cl((T - t) / .4), GRN if T > t + .45 else WH)
    lampset(c, T); notes(c, T)
def notes(c, T):
    """how much do you want? The light turns into money"""
    t0 = at('how', after=58.) - .1
    if T < t0: return
    g = np.random.default_rng(5); b = LAMP.beam(T); ca, cb = b.a, b.b
    for i in range(46):
        t = T - t0 - i * .028; r = g.random(8)
        if t < 0: continue
        d = b.d + (r[0] - .5) * 1.5 * b.half; p0 = ca + (cb - ca) * (.2 + .6 * r[1]); v0 = 1700 + 900 * r[2]; dist = v0 * (1 - math.exp(-t * 1.6)) / 1.6; p = p0 + np.array((math.cos(d), math.sin(d))) * dist + np.array((50 * math.sin(3 * t + 6 * r[3]), 260 * t * t)); th = 6.3 * r[4] + (r[5] - .5) * 7 * t; fl = math.cos(5.5 * t * (.6 + r[6]) + 6 * r[7]); h, w = 62, 118; ux = np.array((math.cos(th), math.sin(th))); uy = np.array((-math.sin(th), math.cos(th))) * (.25 + .75 * abs(fl)); s_ = .8 + .5 * r[2]; q = [p + ux * a * w * s_ + uy * e * h * s_ for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c.fill(q, mix(CARD, GRN, .55 + .2 * fl)); [c.pen([q[j], q[(j + 1) % 4]], GRN, 9, seed=i + j, wob=.4) for j in range(4)]; c.pen([p + ux * 26 * math.cos(a) * s_ + uy * 26 * math.sin(a) * s_ for a in np.linspace(0, 2 * pi, 12)], GRN, 7, seed=i, wob=.3)
@scene(C13, LAST)
def fund_the_asset(c, T):
    with X.inside(c), W.on(c): company(c, T, cup=1., tank=.85, fall=1., labels=1.)
    lampset(c, T)
