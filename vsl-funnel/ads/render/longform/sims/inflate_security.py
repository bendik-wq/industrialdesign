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
class Man:
    """feet at (x, z). g = gear that is on him"""
    def __init__(s, a, x=0., z=0.):
        s.a = a; o = A(x, z); s.o = o; P = lambda q: A(q) + o
        torso = [(-.10, .92), (.10, .92), (.40, .96), (.44, 1.25), (.50, 1.70), (.50, 1.92), (.40, 2.02), (.12, 2.08), (-.12, 2.08), (-.40, 2.02), (-.50, 1.92), (-.50, 1.70), (-.44, 1.25), (-.40, .96)]
        a.skin('body', even(P(torso), 30), mass=4., keep=.30, soft=1e-5, give=1e-4, bend=.2)
        t = np.linspace(0, 2 * pi, 40, endpoint=False) - pi / 2; hd = np.c_[.55 * np.cos(t) * (1 + .10 * np.clip(-np.sin(t), 0, 1) ** 1.5 * (1 - np.clip(-np.sin(t), 0, 1) ** 4)), 2.74 + .66 * np.sin(t)]
        a.skin('head', P(hd), mass=1.4, keep=.05, soft=6e-5, give=5e-5, bend=.15)
        h = [(-.70, 2.86)] + [(.72 * math.cos(b), 2.88 + .68 * math.sin(b)) for b in np.linspace(pi, 0, 18)] + [(.70, 2.86)]; h = h[::-1]
        a.skin('helmet', even(P(h), 34), mass=.8, keep=.6, soft=1e-6, give=1e-5)
        for g, n in ((-1, 'L'), (1, 'R')):
            m = lambda q: P([(g * u, v) for u, v in q])
            a.cord('arm' + n, m([(.50, 1.88), (.76, 1.70), (.95, 1.48), (1.08, 1.24), (1.18, 1.00)]), r=.12, mass=.5, bend=.12); a.cord('leg' + n, m([(.20, 1.02), (.24, .72), (.27, .42), (.29, .14)]), r=.13, mass=.6, bend=.12)
        pt = a.pt; s.ti = {}
        s.near = lambda b, q: a.B[b]['a'] + int(np.argmin(np.hypot(*(a.X[a.B[b]['a']:a.B[b]['b']] - P(q)).T)))
        n = s.near; a.tie(n('head', (0, 2.08)), n('body', (.12, 2.08)), .16, 1e-6, 1); a.tie(n('head', (0, 2.08)), n('body', (-.12, 2.08)), .16, 1e-6, 1); s.neck = [len(a.T) - 2, len(a.T) - 1]
        for q in ((-.50, 2.98), (0, 3.40), (.50, 2.98)): a.tie(n('helmet', (q[0] * 1.35, q[1] + .1)), n('head', q), None, 1e-7, 0)
        for g, k in ((-1, 'L'), (1, 'R')):
            i = pt('arm' + k, 0); a.R[i] = -1; a.R[i + 1] = .05; a.tie(i, n('body', (g * .50, 1.90)), 0., 1e-7); i = pt('leg' + k, 0); a.R[i] = -1; a.tie(i, n('body', (g * .22, .93)), 0.08, 1e-7)
        a.apart('head', 'helmet'); a.apart('body', 'head', 'helmet', 'armL', 'armR', 'legL', 'legR'); s.P = P
        s.hold = [n('body', (g * .46, 1.45)) for g in (-1, 1)] + [n('body', (0, 2.08)), n('body', (0, .92))]; s.rest = {i: a.X[i].copy() for i in s.hold}
        s.wr = {k: pt('arm' + k, 4) for k in 'LR'}; s.ft = {k: pt('leg' + k, 3) for k in 'LR'}
        a.B['body']['g'] = .6; a.B['head']['g'] = .4
    def gear(s, *names):
        a, P, n = s.a, s.P, s.near; body = ('body',); M = lambda g, q: P([(g * u, v) for u, v in q])
        for w in names:
            if w == 'vest':
                for g, k in ((-1, 'L'), (1, 'R')):
                    q = [(.05, 1.06), (.20, 1.02), (.42, 1.04), (.48, 1.18), (.48, 1.72), (.40, 1.92), (.26, 1.99), (.10, 1.97), (.045, 1.80), (.045, 1.20)]; b = a.skin('vest' + k, even(M(g, q), 48), mass=.5, soft=2e-4, give=2e-4, bend=.06, g=.5); nm = 'vest' + k
                    a.baffles(nm, [(n(nm, (g * .045, z)) - b['a'], n(nm, (g * .48, z)) - b['a']) for z in (1.36, 1.66)], 2e-5); a.tie(n(nm, (g * .10, 1.98)), n('body', (g * .12, 2.08)), .10, 1e-6, 1); a.tie(n(nm, (g * .06, 1.03)), n('body', (g * .10, .92)), .12, 1e-6, 1); a.through(nm, 'body')
            if w == 'bands':
                for g, k in ((-1, 'L'), (1, 'R')):
                    nm = 'band' + k; b = a.skin(nm, P(tilt(oval(0, 0, .19, .20, 44, 2.4, 90), g * 42) + (g * .86, 1.60)), mass=.35, soft=2e-4, give=2e-4, bend=.06, g=.5); i = a.pt('arm' + k, 0); s.ti['w' + nm] = (a.wear(nm, i + 1), a.wear(nm, i + 2)); a.through(nm, 'arm' + k); a.through(nm, 'body')
            if w == 'ring':
                b = a.skin('ring', P(oval(0, .80, .74, .17, 64, 2.6)), mass=.9, soft=2e-4, give=2e-4, bend=.06, g=.5, keep=.02); m = b['a']; X = a.X[b['a']:b['b']]; top = [int(np.argmin(np.hypot(*(X - P((x, 1.1))).T))) for x in np.linspace(-.56, .56, 7)]; bot = [int(np.argmin(np.hypot(*(X - P((x, .5))).T))) for x in np.linspace(-.56, .56, 7)]
                a.baffles('ring', list(zip(top, bot)), 2e-5); a.tie(m + bot[3], n('body', (0, .92)), .12, 1e-6, 1); a.tie(m + top[3], n('body', (0, .92)), .26, 1e-6, 1); a.through('ring', 'body')
            if w == 'knees':
                for g, k in ((-1, 'L'), (1, 'R')):
                    nm = 'knee' + k; a.skin(nm, P(oval(g * .265, .42, .20, .15, 44, 2.4, 90)), mass=.35, soft=2e-4, give=2e-4, bend=.06, g=.5); i = a.pt('leg' + k, 0); s.ti['w' + nm] = (a.wear(nm, i + 1), a.wear(nm, i + 2)); a.through(nm, 'leg' + k); a.through(nm, 'body')
            if w == 'hood':
                for g, k in ((-1, 'L'), (1, 'R')):
                    nm = 'hood' + k; a.skin(nm, P(oval(g * .36, 2.10, .30, .11, 48, 2.4, -90)), mass=.5, soft=2e-4, give=2e-4, bend=.06, g=.4); s.ti['h' + k] = a.tie(n(nm, (g * .10, 2.08)), n('body', (g * .12, 2.08)), .06, 1e-6, 1); [a.through(nm, q) for q in ('body', 'head', 'helmet', 'vestL', 'vestR', 'armL', 'armR')]
        s.g = names
    def stand(s, d=(0, 0), c=3e-4, turn=0.):
        """holds the body near its place, moved by d"""
        m = np.mean(list(s.rest.values()), 0); co, si = math.cos(turn), math.sin(turn)
        for i, q in s.rest.items(): v = q - m; s.a.pull(i, m + (co * v[0] - si * v[1] + d[0], si * v[0] + co * v[1] + d[1]), c)
K = 1.35                                                                    # how much bigger his head is than the first sketch: a face has to be read on a phone
HEAD = np.c_[.55 * np.cos(np.linspace(0, 2 * pi, 40, endpoint=False) - pi / 2), .66 * np.sin(np.linspace(0, 2 * pi, 40, endpoint=False) - pi / 2)] * K
HELM = even(A(([(-.66, .16)] + [(.70 * math.cos(b), .24 + .60 * math.sin(b)) for b in np.linspace(pi, 0, 18)] + [(.66, .16)])[::-1]) * K, 34)
class Big:
    """the second vest, over everything: six cushions round his face. Built at full size round c (the middle of his face), blown up from nothing with size()"""
    PART = dict(crown=(0, 3.75, 2.05, 2.0, 0), hoodL=(-3.55, 2.25, 1.85, 1.95, -20), hoodR=(3.55, 2.25, 1.85, 1.95, 20), sleeveL=(-3.70, -1.65, 1.85, 2.45, 16), sleeveR=(3.70, -1.65, 1.85, 2.45, -16), bellyL=(-1.42, -3.75, 1.52, 2.45, 0), bellyR=(1.42, -3.75, 1.52, 2.45, 0))
    def __init__(s, a, c, g0=1., mass=1.6, own=True):
        s.a, s.c0 = a, A(c); s.sz = {}; s.off = {}; s.turn = 0.; s.c = A(c)
        if own:                                                              # only his head, for scenes in which nothing else of him is seen
            a.skin('head', HEAD + s.c0, mass=3., keep=.06, soft=6e-5, give=5e-5, bend=.15); a.skin('helmet', HELM + s.c0, mass=2., keep=.6, soft=1e-6, give=1e-5); a.apart('head', 'helmet'); n = s.near
            for q in ((-.5, .28), (0, .66), (.5, .28)): a.tie(n('helmet', (q[0] * 1.35 * K, (q[1] + .1) * K)), n('head', (q[0] * K, q[1] * K)), None, 1e-7, 0)
            a.skin('collar', oval(0, -.06, 1.36, 1.44, 64) + s.c0, mass=1.2, soft=4e-4, give=3e-4, bend=.05, calm=9., g=.2, keep=.02); a.apart('collar', 'head', 'helmet'); s.ring = True
            s.pins = [(n('helmet', (0, .84 * K)), (0, .84 * K)), (n('head', (0, -.66 * K)), (0, -.66 * K)), (n('helmet', (-.66 * K, .16 * K)), (-.66 * K, .16 * K)), (n('helmet', (.66 * K, .16 * K)), (.66 * K, .16 * K))]
        for k, (x, z, p, q, tn) in s.PART.items():
            n_ = 80; P = even(tilt(oval(0, 0, p, q, 400, 2.3), tn), n_); b = a.skin(k, P + s.c0 + (x, z), mass=mass, soft=6e-4, give=4e-4, bend=.05, calm=9., g=.35); s.off[k] = A(x, z); s.sz[k] = g0; i = slice(b['a'], b['b']); a.X[i] = s.c0 + s.off[k] * g0 + P * g0
    def near(s, b, q): B = s.a.B[b]; return B['a'] + int(np.argmin(np.hypot(*(s.a.X[B['a']:B['b']] - s.c0 - A(q)).T)))
    def through(s, *names): [s.a.through(k, n) for k in s.PART for n in names]
    def size(s, k, g, full=1.12):
        """0 nothing .. 1 as designed; full = air in it, 1 = just round, more = tight"""
        s.sz[k] = g; b = s.a.B[k]; s.a.blow(k, max(.04, g), full * 4 * pi * b['area0'] / b['L'].sum() ** 2)
    def hold(s, c, turn=0., cc=1.5e-3, k_=None, spread=1.):
        """where the ball is and how it is turned; the cushions are only drawn towards their place"""
        co, si = math.cos(turn), math.sin(turn); s.c, s.turn = A(c), turn
        if 'collar' in s.a.B: s.a.guide('collar', s.c + A(co * 0 + si * .06, -co * .06), 4e-4)
        for k, o in s.off.items(): g = s.sz[k]; o = o * (.25 + .75 * g) * spread; s.a.guide(k, s.c + A(co * o[0] - si * o[1], si * o[0] + co * o[1]), (k_ or {}).get(k, cc) / max(.15, g))
    def face(s, d=(0, 0), tilt=0., c=2e-4):
        """his head stays in the middle of it, moved by d and tilted"""
        co, si = math.cos(s.turn + tilt), math.sin(s.turn + tilt)
        for i, (x, z) in s.pins: s.a.pull(i, s.c + A(co * x - si * z + d[0], si * x + co * z + d[1]), c)
    def at(s, x, z): co, si = math.cos(s.turn), math.sin(s.turn); return s.c + A(co * x - si * z, si * x + co * z)
def settle(t, g1=1.): """blown up slowly before the first picture, so that every scene starts at rest"""; return .45 + (g1 - .45) * ease((t + 2.4) / 1.9)
def bake_hero():
    """try-out: the ball between the edges of the picture"""
    a = I.Air(g=10, sub=30, mu=.35); B = Big(a, (0, 1.), .45); a.wall((1, 0), -5.32, .9); a.wall((-1, 0), -5.32, .9); a.wall((0, -1), -6.45, .4); a.wall((0, 1), -5.4, .4)
    def each(a, t):
        a.drag = 8. if t < -.4 else .5; [B.size(k, settle(t)) for k in B.PART]; B.hold((0, 1. + .10 * math.sin(t * 1.7))); B.face()
    a.run(3., each, 'if_hero', pre=2.6)
if __name__ == '__main__':
    for n in sys.argv[1:] or [k[5:] for k in list(globals()) if k.startswith('bake_')]: globals()['bake_' + n](); print(n, flush=True)
