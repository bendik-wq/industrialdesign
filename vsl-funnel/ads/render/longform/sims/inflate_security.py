"""The banker and everything he blows up. Bakes for reels_motion/r_security.py with lab/inflate.py: one man, nine skins, every scene the same rig.   . env.sh security; python3 longform/sims/inflate_security.py [name ...]
Stage units: 1 = 200 canvas px, x right, z up."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../lab', HERE + '/..', HERE + '/../../reels_motion']
import numpy as np, inflate as I
from inflate import oval, even, pi
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float)
cl = lambda x: min(1., max(0., x)); ease = lambda x: (lambda x: x ** 3 * (x * (6 * x - 15) + 10))(cl(x)); seg = lambda t, a, d: cl((t - a) / d)
def keys(t, *k):
    if t <= k[0][0]: return A(k[0][1]) if np.ndim(k[0][1]) else k[0][1]
    for (a, p), (b, q) in zip(k, k[1:]):
        if t < b: e = ease((t - a) / (b - a)); return A(p) * (1 - e) + A(q) * e if np.ndim(p) else p + (q - p) * e
    return A(k[-1][1]) if np.ndim(k[-1][1]) else k[-1][1]
def pop(t, t0, d=.16, over=.16, w=16., z=5.):
    """air that comes in with a bang: 0 before t0, overshoots, settles at 1"""
    if t <= t0: return 0.
    u = (t - t0) / d; return ease(u) if u < 1 else 1 + over * math.exp(-z * (t - t0 - d)) * math.sin(w * (t - t0 - d))
tilt = lambda P, d: (lambda c, z: A(P) @ A([(c, z), (-z, c)]))(math.cos(math.radians(d)), math.sin(math.radians(d)))
mir = lambda P: A([(-x, z) for x, z in P])
K = 1.35                                                                    # how much bigger his head is than the first sketch: a face has to be read on a phone
HEAD = np.c_[.55 * np.cos(np.linspace(0, 2 * pi, 40, endpoint=False) - pi / 2), .66 * np.sin(np.linspace(0, 2 * pi, 40, endpoint=False) - pi / 2)] * K
HELM = even(A(([(-.66, .16)] + [(.70 * math.cos(b), .24 + .60 * math.sin(b)) for b in np.linspace(pi, 0, 18)] + [(.66, .16)])[::-1]) * K, 34)
class Man:
    """a small banker, feet at (x, z), 3.9 K tall. gear() puts the first set of protection on him, flat"""
    def __init__(s, a, x=0., z=0.):
        s.a = a; s.o = o = A(x, z); P = s.P = lambda q: A(q) * K + o; n = s.near = lambda b, q: a.B[b]['a'] + int(np.argmin(np.hypot(*(a.X[a.B[b]['a']:a.B[b]['b']] - P(q)).T))); pt = a.pt
        torso = [(-.10, .92), (.10, .92), (.40, .96), (.44, 1.25), (.50, 1.70), (.50, 1.92), (.40, 2.02), (.12, 2.08), (-.12, 2.08), (-.40, 2.02), (-.50, 1.92), (-.50, 1.70), (-.44, 1.25), (-.40, .96)]
        a.skin('body', even(P(torso), 30), mass=4., keep=.30, soft=1e-5, give=1e-4, bend=.2, g=.6)
        a.skin('head', HEAD + P((0, 2.74)), mass=1.6, keep=.06, soft=6e-5, give=5e-5, bend=.15, g=.4); a.skin('helmet', HELM + P((0, 2.74)), mass=.9, keep=.6, soft=1e-6, give=1e-5, g=.4)
        for g, k in ((-1, 'L'), (1, 'R')):
            m = lambda q: P([(g * u, v) for u, v in q])
            a.cord('arm' + k, m([(.50, 1.88), (.76, 1.70), (.95, 1.48), (1.08, 1.24), (1.18, 1.00)]), r=.12 * K, mass=.5, bend=.12); a.cord('leg' + k, m([(.20, 1.02), (.24, .72), (.27, .42), (.29, .14)]), r=.13 * K, mass=.6, bend=.12)
            i = pt('arm' + k, 0); a.R[i] = -1; a.R[i + 1] = .05; a.tie(i, n('body', (g * .50, 1.90)), 0., 1e-7); i = pt('leg' + k, 0); a.R[i] = -1; a.tie(i, n('body', (g * .22, .93)), .1, 1e-7)
        s.neck = [a.tie(n('head', (0, 2.08)), n('body', (g * .12, 2.08)), .16 * K, 1e-6, 1) for g in (-1, 1)]
        for q in ((-.5, .28), (0, .66), (.5, .28)): a.tie(n('helmet', (q[0] * 1.35, q[1] + .1 + 2.74)), n('head', (q[0], q[1] + 2.74)), None, 1e-7, 0)
        a.apart('head', 'helmet'); a.apart('body', 'head', 'helmet', 'armL', 'armR', 'legL', 'legR'); a.apart('armL', 'helmet'); a.apart('armR', 'helmet'); a.apart('armL', 'head'); a.apart('armR', 'head')
        s.hold_ = [n('body', (g * .46, 1.45)) for g in (-1, 1)] + [n('body', (0, 2.08)), n('body', (0, .92))]; s.rest = {i: a.X[i].copy() for i in s.hold_}; s.wr = {k: pt('arm' + k, 4) for k in 'LR'}; s.ft = {k: pt('leg' + k, 3) for k in 'LR'}; s.top = n('helmet', (0, 3.58)); s.ears = {g: n('helmet', (g * .66, 2.90)) for g in (-1, 1)}; s.mine = ['body', 'armL', 'armR', 'legL', 'legR']; s.f0 = {}
    def gear(s, *names):
        a, P, n = s.a, s.P, s.near; M = lambda g, q: P([(g * u, v) for u, v in q]); kw = dict(soft=2e-4, give=2e-4, bend=.06, g=.5)
        def add(nm, q, mass, **k): b = a.skin(nm, q, mass=mass, **{**kw, **k}); s.mine.append(nm); s.f0[nm] = 4 * pi * b['area0'] / b['L'].sum() ** 2; a.through(nm, 'body'); return b
        for w in names:
            for g, k in ((-1, 'L'), (1, 'R')):
                if w == 'vest':
                    nm = 'vest' + k; b = add(nm, even(M(g, [(.05, 1.06), (.20, 1.02), (.42, 1.04), (.48, 1.18), (.48, 1.72), (.40, 1.92), (.26, 1.99), (.10, 1.97), (.045, 1.80), (.045, 1.20)]), 48), .5)
                    a.baffles(nm, [(n(nm, (g * .045, z)) - b['a'], n(nm, (g * .48, z)) - b['a']) for z in (1.36, 1.66)], 2e-5); a.tie(n(nm, (g * .10, 1.98)), n('body', (g * .12, 2.08)), .10 * K, 1e-6, 1); a.tie(n(nm, (g * .06, 1.03)), n('body', (g * .10, .92)), .12 * K, 1e-6, 1)
                if w == 'bands': nm = 'band' + k; add(nm, P(tilt(oval(0, 0, .19, .20, 44, 2.4, 90), g * 42) + (g * .86, 1.60)), .35); i = a.pt('arm' + k, 0); a.wear(nm, i + 1); a.wear(nm, i + 2); a.through(nm, 'arm' + k)
                if w == 'knees': nm = 'knee' + k; add(nm, P(oval(g * .265, .42, .20, .15, 44, 2.4, 90)), .35); i = a.pt('leg' + k, 0); a.wear(nm, i + 1); a.wear(nm, i + 2); a.through(nm, 'leg' + k)
            if w == 'ring':
                b = add('ring', P(oval(0, .80, .74, .17, 64, 2.6)), .9, keep=.03); X = a.X[b['a']:b['b']]; f = lambda x, z: int(np.argmin(np.hypot(*(X - P((x, z))).T))); T_, B_ = [f(x, 1.1) for x in np.linspace(-.56, .56, 7)], [f(x, .5) for x in np.linspace(-.56, .56, 7)]; a.baffles('ring', list(zip(T_, B_)), 2e-5); a.tie(b['a'] + B_[3], n('body', (0, .92)), .36 * K, 1e-6, 1); a.tie(b['a'] + T_[3], n('body', (0, .92)), .26 * K, 1e-6, 1)
    def blow(s, nm, size, full=1., thick=None): """size of a piece against its flat self, full = air against its flat self"""; s.a.blow(nm, size, full * s.f0[nm]); s.a.B[nm].__setitem__('thick', thick or size)
    def stand(s, d=(0, 0), c=3e-4, turn=0.):
        """holds the body near its place, moved by d"""
        m = np.mean(list(s.rest.values()), 0); co, si = math.cos(turn), math.sin(turn)
        for i, q in s.rest.items(): v = q - m; s.a.pull(i, m + (co * v[0] - si * v[1] + d[0], si * v[0] + co * v[1] + d[1]), c)
    def hand(s, k, q=None, c=2e-4): """q in his own measure (feet = 0, 3.9 tall), None lets the arm hang"""; s.a.pull(s.wr[k], (0, 0) if q is None else s.P(q), None if q is None else c)
class Big:
    """the second vest, over everything: six cushions round his face. Built at full size round c (the middle of his face), blown up from nothing with size()"""
    PART = dict(crown=(0, 3.75, 2.05, 2.0, 0), hoodL=(-3.55, 2.25, 1.85, 1.95, -20), hoodR=(3.55, 2.25, 1.85, 1.95, 20), sleeveL=(-3.80, -1.35, 1.80, 2.35, 22), sleeveR=(3.80, -1.35, 1.80, 2.35, -22), bellyL=(-2.20, -4.05, 1.12, 2.00, 14), bellyC=(0, -4.15, 1.24, 2.35, 0), bellyR=(2.20, -4.05, 1.12, 2.00, -14))
    def __init__(s, a, c, g0=1., mass=1.6, own=True, man=None):
        s.a, s.c0 = a, A(c); s.sz = {}; s.off = {}; s.half = {k: .5 * (p + q) for k, (x, z, p, q, tn) in s.PART.items()}; s.turn = 0.; s.c = A(c)
        if man: a.skin('collar', oval(0, -.06, 1.12, 1.24, 64) + s.c0, mass=1.2, soft=4e-4, give=3e-4, bend=.05, calm=9., g=.2, keep=.02); a.apart('collar', 'head', 'helmet'); n = s.near; s.pins = [(n('helmet', (0, .84 * K)), (0, .84 * K)), (n('head', (0, -.66 * K)), (0, -.66 * K)), (n('helmet', (-.66 * K, .16 * K)), (-.66 * K, .16 * K)), (n('helmet', (.66 * K, .16 * K)), (.66 * K, .16 * K))]
        elif own:                                                              # only his head, for scenes in which nothing else of him is seen
            a.skin('head', HEAD + s.c0, mass=3., keep=.06, soft=6e-5, give=5e-5, bend=.15); a.skin('helmet', HELM + s.c0, mass=2., keep=.6, soft=1e-6, give=1e-5); a.apart('head', 'helmet'); n = s.near
            for q in ((-.5, .28), (0, .66), (.5, .28)): a.tie(n('helmet', (q[0] * 1.35 * K, (q[1] + .1) * K)), n('head', (q[0] * K, q[1] * K)), None, 1e-7, 0)
            a.skin('collar', oval(0, -.06, 1.36, 1.44, 64) + s.c0, mass=1.2, soft=4e-4, give=3e-4, bend=.05, calm=9., g=.2, keep=.02); a.apart('collar', 'head', 'helmet'); s.ring = True
            s.pins = [(n('helmet', (0, .84 * K)), (0, .84 * K)), (n('head', (0, -.66 * K)), (0, -.66 * K)), (n('helmet', (-.66 * K, .16 * K)), (-.66 * K, .16 * K)), (n('helmet', (.66 * K, .16 * K)), (.66 * K, .16 * K))]
        for k, (x, z, p, q, tn) in s.PART.items():
            n_ = 80; P = even(tilt(oval(0, 0, p, q, 400, 2.3), tn), n_); b = a.skin(k, P + s.c0 + (x, z), mass=mass, soft=6e-4, limp=0., neat=True, give=4e-4, bend=.15, calm=9., g=.35); s.off[k] = A(x, z); s.sz[k] = g0; i = slice(b['a'], b['b']); a.X[i] = s.c0 + s.off[k] / math.hypot(x, z) * ((.60 + (math.hypot(x, z) - s.half[k] - .60) * g0) + s.half[k] * g0) + P * g0
        s.through('head', 'helmet')                                          # (the ring round his neck keeps them off his face)
        if man: s.through(*man.mine); [a.through('collar', q) for q in man.mine]
    def near(s, b, q): B = s.a.B[b]; return B['a'] + int(np.argmin(np.hypot(*(s.a.X[B['a']:B['b']] - s.c0 - A(q)).T)))
    def through(s, *names): [s.a.through(k, n) for k in s.PART for n in names]
    def size(s, k, g, full=1.12):
        """0 nothing .. 1 as designed; full = air in it, 1 = just round, more = tight"""
        s.sz[k] = g; b = s.a.B[k]; b['give'] = 4e-4 * max(.03, min(1., g)) ** 2.5; b['soft'] = 6e-4 * max(.10, min(1., g)); s.a.blow(k, max(.04, g), full * 4 * pi * b['area0'] / b['L'].sum() ** 2)
    def hold(s, c, turn=0., cc=1.5e-3, k_=None, spread=1.):
        """where the ball is and how it is turned; the cushions are only drawn towards their place"""
        co, si = math.cos(turn), math.sin(turn); s.c, s.turn = A(c), turn
        if 'collar' in s.a.B: s.a.guide('collar', s.c + A(co * 0 + si * .06, -co * .06), 4e-4)
        for k, o in s.off.items(): g = s.sz[k]; l = math.hypot(*o); hf = s.half[k]; o = o / l * ((.60 + (l - hf - .60) * g) + hf * g) * spread; s.a.guide(k, s.c + A(co * o[0] - si * o[1], si * o[0] + co * o[1] + getattr(s, 'sag', {}).get(k, 0.)), (k_ or {}).get(k, cc) / max(.15, g))
    def face(s, d=(0, 0), tilt=0., c=2e-4):
        """his head stays in the middle of it, moved by d and tilted"""
        co, si = math.cos(s.turn + tilt), math.sin(s.turn + tilt)
        for i, (x, z) in s.pins: s.a.pull(i, s.c + A(co * x - si * z + d[0], si * x + co * z + d[1]), c)
    def at(s, x, z): co, si = math.cos(s.turn), math.sin(s.turn); return s.c + A(co * x - si * z, si * x + co * z)
def settle(t, g1=1.): """blown up slowly before the first picture, so that every scene starts at rest"""; return .45 + (g1 - .45) * ease((t + 2.4) / 1.9)
def words():
    import vert as V
    if V.R.get('name') != 'security': sys.modules.setdefault('vert', V); V.load('security')
    return V
def beats():
    """every cue of the reel, from his words (reel seconds)"""
    V = words(); at, end = V.at, V.end; b = {}; s4 = b['s4'] = V.R['seg'][V.R['cl'][V._i(at('these banks') + .1)]][0] / I.F; q = lambda w, n=0: at(w, n, s4 - .1)
    w4 = q('guarantee') - .05; b.update(w4=w4, helm=w4 + .36, vest=q('security'), bandL=q('security') + .64, bandR=q('security') + .86, yes=q('yes'), do=q('they do') + .10, ring=q("doesn't"), knee=q("doesn't") + .24, lend=q('lending'), money=q('money'), breath=q('money') + .95, blow1=q("wouldn't") + .05, blow2=q('you want', 0) + .20, blow3=q('protection') + .02, tight=q('possible') - .02, s5=q('how do we') - .02)
    c2 = b['c2'] = V.R['seg'][V.R['cl'][V._i(at('Guys') + .1)]][0] / I.F; s2 = b['s2'] = at('that is not') - .05; b.update(need1=at("Don't you need"), need2=at("Don't you need", 1), prop=at('property'), blah=[at('Blah') + d for d in (0., .20, .38, .58)], allthis=at('all these'), notway=at('that is not'), avg=at('average'), joe=at('Joe'), look=at('looking to buy'), s5e=at('guarantee', 0, b['s5']) + .15, house=at('house', 0, s2), right=at('right', 0, s2), butno=at('But no') - .08)
    w5 = b['w5'] = at('You just say no') - .12; b.update(no=at('no', 0, w5), fk=at('fuck'), off=at('off', 0, w5), lookat=at('look at the deal'), deal=at('deal', 0, w5), ask=at("I'm asking"), ten=at('10'), m13=at('1.3'), yr13=at('every', 0, at('1.3')), biz=at("I've got a"), m4=at('4'), yr4=at('every', 0, at('4')), profit=at('in profit'), free=at('free cash'), flow=at('flow'), tell=at("You're telling me"), sec=end('security', 0, at("You're telling me")), btw=at('And by the way'), feel=at('feel free'), like=at('like this'), real=at('you do realize'), job=at('job'), most=at('Most of these'), nothing=at('nothing', 0, at('Most of these')), they=at("They don't"))
    return b
GROUND = -.86                                                               # the line he stands on, just above the real picture
def bake_s4():
    """how it began: helmet, vest, armbands, ring, knees, and then he blows himself up until he touches both sides"""
    b = beats(); T0 = b['s4']; a = I.Air(g=11, sub=30, mu=.4, drag=.6); X0 = 1.75; m = Man(a, X0, GROUND); m.gear('vest', 'bands', 'knees', 'ring'); hc = m.P((0, 2.74)); B = Big(a, hc, .05, own=False, man=m)
    a.wall((1, 0), -5.32, .9); a.wall((-1, 0), -5.32, .9); a.wall((0, -1), -6.45, .4); C1 = A(0, 1.)
    import r_security as Rz
    def each(a, t):
        T = t + T0; a.drag = 6. if t < -.15 else .6; xw = 5.32 if T < b['s5'] else min(5.32, Rz.pillar_x(T)); a.Wl[1][2] = -xw; v = pop(T, b['vest']); r = pop(T, b['ring'], .2, .2)
        L = .26 * ease((T - b['blow1']) / .46) + .30 * ease((T - b['blow2']) / .46) + .44 * ease((T - b['blow3']) / .54); br = .10 * math.exp(-((T - b['breath'] - .32) / .16) ** 2)
        for g, k in ((-1, 'L'), (1, 'R')):
            m.blow('vest' + k, 1 + .42 * v + br * .5, .95 + .20 * v, 1 + .30 * v + br); p = pop(T, b['band' + k], .12, .25); m.blow('band' + k, 1 + .85 * p, .93 + .10 * p); p = pop(T, b['knee'] + (.10 if g > 0 else 0), .12, .25); m.blow('knee' + k, 1 + .60 * p, .90 + .12 * p)
        m.blow('ring', 1 + .46 * r, .90 + .30 * r, 1 + 1.05 * r); lift = .16 * K * ease((T - b['ring']) / .22) + .10 * K * ease((T - b['knee']) / .2); go = ease((T - b['blow1']) / 1.5) * L; nod = .05 * K * sum(math.sin(pi * seg(T, x, .30)) for x in (b['yes'], b['do']))
        c = hc * (1 - go) + C1 * go + A(-.42 * (5.32 - xw), lift * (1 - go) + .10 * (5.32 - xw)); full = 1.10 + .10 * ease((T - b['tight']) / .3) + .50 * (1 - ease((L - .45) / .5))
        sq = (5.32 - xw) / 2.7
        for k in B.PART: B.size(k, (.05 + .95 * L) * (1 - .15 * sq), full - .22 * sq)
        a.B['collar']['grow'] = .80 + .20 * ease((T - b['blow1']) / .3); a.B['collar']['air'] = a.B['collar']['grow'] ** 2 * (1 + .12 * L); B.hold(c, 0., 1.5e-3 if L > .02 else 2e-5); d = c - hc; m.stand(d, 3e-4 if L < .02 else 1e-4)
        if L > .02: B.face((0, -nod), 0., 2e-4)
        else: [a.pull(i, (0, 0), None) for i, _ in B.pins]; a.pull(m.top, hc + A(0, .84 * K) + d + A(0, -nod - .02), 1.5e-3)
        for g, k in ((-1, 'L'), (1, 'R')): up = L < .05; a.pull(m.ft[k], m.P((g * (.29 + .13 * ease((T - b['ring']) / .2)), .14)), 1e-6 if up else None)
        h = b['helm']; dz = .95 * (1 - ease((T - (h - .30)) / .30)); up = lambda g: (g * .86, 2.86 + dz)
        L_, R_ = keys(T, (h + .05, up(-1)), (h + .40, (-1.02, 1.02))), keys(T, (h + .05, up(1)), (h + .38, (1.0, 1.1)), (b['vest'] - .32, (.95, 1.35)), (b['vest'] - .12, (.30, 1.62)), (b['vest'] - .02, (.62, 1.18)), (b['vest'] + .12, (1.15, 1.15)))
        m.hand('L', L_, 2e-4 if T < b['vest'] - .02 else 4e-3 if L < .02 else None); lend = seg(T, b['lend'] - .35, .4) * (1 - seg(T, b['money'] + .55, .4))
        m.hand('R', R_ if T < b['lend'] - .4 else (1.45 + .25 * ease(lend), 1.35 + .35 * ease(lend)), 2e-4 if T < b['vest'] + .02 else 6e-4 if lend > 0 else 4e-3 if L < .02 else None)
    a.run(b['s5'] - T0 + 2.2, each, 'if_s4', pre=.8, rate=3)
def hand_moves(T, gain=.45):
    """what his real hand does to the air: how fast the picture swings, as a push on everything soft (units a second squared)"""
    global _HM
    if '_HM' not in globals():
        V = words(); import world; W = world.get(); fr = V.R['fr']; f = np.stack([W.Rs[i][2] for i in fr]); up = np.stack([W.Rs[i][0] for i in fr]); n = len(fr); d = np.zeros((n, 2)); s = V.S0 * .45 * 4 * W.K[1][0] / 200
        for i in range(1, n):
            if W.runs[fr[i]] == W.runs[fr[i - 1]] and fr[i] - fr[i - 1] == 1: R = W.Rs[fr[i]] @ W.Rs[fr[i - 1]].T; d[i] = (-math.asin(np.clip(R[0, 2], -1, 1)) * -1, math.asin(np.clip(R[1, 2], -1, 1)))
        d = np.clip(d, -.06, .06) * s * I.F; k = np.exp(-.5 * (np.arange(-6, 7) / 2.) ** 2); k /= k.sum(); v = np.stack([np.convolve(np.pad(d[:, j], 6, 'edge'), k, 'valid') for j in (0, 1)], 1); a = np.gradient(v, axis=0) * I.F; _HM = np.clip(a, -30, 30)
    i = int(min(len(_HM) - 1, max(0, round(T * I.F)))); return _HM[i] * gain
def shaken(a, B, T, gain=.45): m = hand_moves(T, gain); [a.B[k].__setitem__('push', m) for k in list(B.PART) + ['collar']]
def jerk(T, t0, d=.16): """rubber on concrete: it sticks, then lets go, twice"""; return .55 * ease((T - t0) / d) + .45 * ease((T - t0 - .26) / d)
def bake_s1():
    """wedged into the picture, one more squeak with every question"""
    b = beats(); a = I.Air(g=10, sub=30, mu=.5); B = Big(a, (0, 1.35), .45); a.wall((1, 0), -5.32, 1.1); a.wall((-1, 0), -5.32, 1.1); a.wall((0, -1), -6.45, .5)
    def each(a, t):
        T = t; a.drag = 8. if t < -.5 else .6; g = settle(t, .97) + .06 * jerk(T, .06) + .03 * jerk(T, b['need1'] + .05) + .03 * jerk(T, b['need2'] + .05)
        for j, k in enumerate(B.PART): B.size(k, g, 1.12 + .05 * math.sin(T * 1.3 + j * 1.7))
        z = 1.30 - .22 * jerk(T, .06) - .20 * jerk(T, b['need1'] + .05) - .20 * jerk(T, b['need2'] + .05); bob = sum(.10 * math.exp(-(T - x) / .10) * math.sin(26 * (T - x)) for x in b['blah'] if T > x); B.hold((0, z), .05 * math.sin(T * .9)); B.face((0, bob), .06 * math.sin(T * 1.1 + 1)); t > -.3 and shaken(a, B, T)
    a.run(b['c2'] + .2, each, 'if_s1', pre=2.8)
HS = 1.22                                                                   # his house
def bake_s2():
    """he takes the house: it goes in between two cushions and is gone"""
    b = beats(); T0 = b['s2']; a = I.Air(g=10, sub=30, mu=.35); C = A(2.35, 1.2); B = Big(a, C, .45); a.wall((-1, 0), -7.6, .8); a.wall((0, -1), -6.45, .5); h = A([(-.8, -.75), (.8, -.75), (.8, .25), (0, .95), (-.8, .25)]) * HS; a.skin('house', even(h, 40) + (-3.6, 2.2), mass=3., keep=.9, soft=1e-6, give=1e-5, g=0.); a.through('house', 'head'); a.through('house', 'helmet'); a.through('house', 'collar')
    tk, go = b['avg'] - .05, b['look'] - .10; pts = [a.pt('house', i) for i in (0, 10, 20, 30)]; r0 = [a.X[i] - A(-3.6, 2.2) for i in pts]
    def each(a, t):
        T = t + T0; a.drag = 8. if t < -.5 else .7; g = settle(t, .96) + .05 * jerk(T, b['house'] + .10); [B.size(k, g, 1.12) for k in B.PART]; e = ease((T - go) / .55); lean = ease((T - T0 - .2) / .5) * (1 - e); B.hold(C + A(-.45 * lean + .25 * e, .0), .06 * lean - .04 * e); B.face((-.10 * lean, -.05 * lean), .10 * lean)
        p = keys(T, (tk + .25, (-4.25, 4.62)), (tk + .60, (-3.75, 4.95)), (go, (-2.60, 2.70)), (go + .30, (-.70, 1.75)), (go + .62, (1.2, 1.3))); an = keys(T, (tk + .25, 0.), (tk + .6, -.10), (go, -.35), (go + .3, -.50)); co, si = math.cos(an), math.sin(an); [a.pull(i, p + A(co * q[0] - si * q[1], si * q[0] + co * q[1]), 1e-6) for i, q in zip(pts, r0)]
        if T > go + .34: a.hit[:, a.B['house']['k']] = 0; a.hit[a.B['house']['k'], :] = 0
        t > -.3 and shaken(a, B, T, .3)
    a.run(b['butno'] - T0 + .3, each, 'if_s2', pre=2.8)
def plate(w, h, n=36, r=.3): return even(oval(0, 0, w / 2, h / 2, 200, 7.), n)
HOME = A(-1.55, 1.0)                                                        # where the ball sits while he talks to him: on his left
def bake_s5():
    """NO makes a dent. The second one sends him rolling against the wall, and he rolls right back"""
    b = beats(); T0 = b['w5']; a = I.Air(g=12, sub=30, mu=.4); B = Big(a, HOME, .45); a.wall((1, 0), -5.32, .9); a.wall((0, -1), -6.45, .5); a.wall((-1, 0), -9., .5); O = A(5.2, -2.6); sz = ((2.3, 1.35), (3.1, 1.8)); hit = (b['no'] + .05, b['fk'] + .06)
    for i, (w, h) in enumerate(sz): a.skin(f'no{i}', plate(w, h) + O, mass=(4., 9.)[i], keep=.95, soft=1e-6, give=1e-5, g=1.15); [a.through(f'no{i}', q) for q in ('head', 'helmet', f'no{1 - i}')]
    aim_ = [A(3.0, 1.9), A(2.8, 1.7)]; done = [False, False]; bump = lambda T, x, d=.5, w=17., z=5.: 0. if T < x else d * math.exp(-z * (T - x)) * math.sin(w * (T - x))
    def each(a, t):
        T = t + T0; a.drag = 8. if t < -.5 else .5; [B.size(k, settle(t, .90), 1.06) for k in B.PART]; r = b['fk'] + .10; roll = ease((T - r) / .46) - ease((T - r - .58) / .66); tn = 1.45 * roll + bump(T, r + 1.24, -.20, 9., 3.5) + bump(T, hit[0], .14, 15.)
        c = HOME + A(-1.35, .25) * roll + A(bump(T, hit[0], -.80), bump(T, hit[0], .20)) + A(bump(T, r + 1.24, .35, 9., 3.5), 0); B.hold(c, tn, 9e-4); B.face((0, 0), 0., 1.5e-4)
        for i in (0, 1):
            fl = (.24, .20)[i]; n = f'no{i}'; bd = a.B[n]
            if T < hit[i] - fl: a.X[bd['a']:bd['b']] = plate(*sz[i]) @ A([(1, .1), (-.1, 1)]) + O; a.V[bd['a']:bd['b']] = 0
            elif not done[i]: done[i] = True; a.kick(n, (aim_[i] - O) / fl + A(0, 12 * 1.15 * fl / 2), 1.2); a.V[bd['a']:bd['b']] = a.V[bd['a']:bd['b']]
        t > -.3 and shaken(a, B, T, .3)
    a.run(b['ask'] - T0 + .4, each, 'if_s5', pre=2.8)
BRICK = (.5, .25); TOWER = (-2.0, 0.)                                      # one brick = 100 000. Ten million = 100 of them, four across, twenty-five high, so 6.25 units
FACE6 = A(-3.72, 1.15)
def bake_s6():
    """the deal needs room: ten million in bricks slide in and press him to the side. Later the air goes out, and he comes down until his feet stand on the real pipe"""
    b = beats(); T0 = b['lookat'] - .25; gas = b['gas'] = GAS(b); import r_security as Rz; FT = A(-3.65, Rz.pipe_stage(gas + BREATH, -3.65) - .01); a = I.Air(g=10, sub=30, mu=.35); hc = FT + A(0, 2.74 * K); m = Man(a, *FT); B = Big(a, hc, .45, own=False, man=m); a.X += HOME - hc; a.wall((1, 0), -8.2, .6); a.wall((0, -1), -6.45, .5); box = lambda x: even([(x, -9.), (x + 16., -9.), (x + 16., 12.), (x, 12.)], 140); a.skin('tower', box(9.), mass=50.); [a.through('tower', n) for n in m.mine + ['head', 'helmet']]
    order = ORDER
    def each(a, t):
        T = t + T0; a.drag = 8. if t < -.5 else .6; s0 = settle(t, .90); push = ease((T - b['lookat'] - .05) / 1.35); x = 5.6 + (TOWER[0] - 5.6) * push; a.solid('tower', box(x)); u = {k: .45 * seg(T, gas + d, BREATH - .5) + .55 * ease(seg(T, gas + d, BREATH - .5)) for k, d in order.items()}
        B.sag = {k: -1.1 * math.sin(pi * u[k]) for k in B.PART}
        for k in B.PART: e = u[k]; g = (s0 - .24 * push) * (1 - .97 * ease(e) ** .9); B.size(k, max(.05, g), 1.12 - .26 * math.sin(pi * min(1, e * 1.15)) ** .8); a.B[k]['g'] = .35 + 1.6 * math.sin(pi * e)
        down = .35 * seg(T, gas + .2, BREATH - .2) + .65 * ease((T - gas - .2) / (BREATH - .2)); at0 = HOME + (FACE6 - HOME) * push; c = at0 * (1 - down) + hc * down + A(0, .035 * math.sin(T * 1.9) * (1 - down)); B.hold(c, 0., 1.5e-3); cg = 1. - .30 * ease((T - gas - 1.1) / 2.1); a.B['collar']['grow'] = cg; a.B['collar']['air'] = cg ** 2 * (1.1 - .3 * down)
        d = c - hc; m.stand(d, 1e-4); land = T > gas + BREATH; land and [a.pull(i, (0, 0), None) for i, _ in B.pins[1:]]; B.face((0, 0), .05 * math.sin(3.1 * (T - gas)) * (seg(T, gas, .3) - seg(T, gas + 2.6, .9)), 2e-4) if not land else a.pull(m.top, hc + A(0, .84 * K - .02), 1.5e-3)
        for g_, k in ((-1, 'L'), (1, 'R')): a.pull(m.ft[k], m.P((g_ * .29, .14)), 1e-5 if T > gas + BREATH - .15 else None); hh = ease((T - gas - 1.5) / 1.3); m.hand(k, (g_ * .98 + d[0] / K, 1.02 + d[1] / K), 6e-4) if hh > .02 else m.hand(k, None)
        t > -.3 and shaken(a, B, T, .25)
    a.run(b['job'] - T0 + .6, each, 'if_s6', pre=2.8, rate=3)
ORDER = dict(crown=.16, hoodR=0., hoodL=.10, sleeveR=.22, sleeveL=.28, bellyR=.36, bellyL=.42, bellyC=.50)          # one long breath: they all let go together, a little one after the other
BREATH = 3.4                                                               # how long it takes
def GAS(b): """the moment the valve opens"""; return b['btw'] + .36
def bake_s8():
    """the vest he left on the pipe blows itself up again, until it is wedged into the picture as in the very first frame"""
    b = beats(); import r_security as Rz; T0 = b['they'] - .5; end_ = words().R['len']; a = I.Air(g=10, sub=30, mu=.4); B = Big(a, Rz.hook(T0) + A(0, -1.2), .05); a.wall((1, 0), -5.32, 1.1); a.wall((-1, 0), -5.32, 1.1); a.wall((0, -1), -6.45, .5); C1 = A(0, 1.30)
    def each(a, t):
        T = t + T0; u = seg(T, b['they'] - .05, end_ - b['they'] - .02); g = .05 + .92 * (.20 * ease(u / .30) + .28 * ease((u - .24) / .34) + .52 * ease((u - .50) / .48)); [B.size(k, g, 1.12 + .48 * (1 - ease((g - .45) / .5))) for k in B.PART]; e = ease((u - .10) / .82); B.hold((Rz.hook(T) + A(0, -1.2)) * (1 - e) + C1 * e, .22 * (1 - e)); B.face(); cg = .55 + .45 * ease(u / .35); a.B['collar']['grow'] = cg; a.B['collar']['air'] = cg ** 2; a.drag = 1.5
    a.run(end_ - T0 + .3, each, 'if_s8', pre=.8, rate=3)
if __name__ == '__main__':
    for n in sys.argv[1:] or [k[5:] for k in list(globals()) if k.startswith('bake_')]: globals()['bake_' + n](); print(n, flush=True)
