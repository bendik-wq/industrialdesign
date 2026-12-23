"""Flights for the reel `feedback`: true falling paper, baked once (a second or two).  python3 paper_flood_falls.py [name ...]   -> $LF/sims/pf_NAME.npz   (office units, world.json)"""
import os, sys, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + p for p in ('/../../lab', '/..')]
import numpy as np, paper_flood as PF
from motion import rot
BAKES = {}
def b_(f): BAKES[f.__name__] = f; return f
def view(yaw): c, s = math.cos(yaw), math.sin(yaw); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
def snow(name, base, Ta, Tb, n, when=lambda u: u, depth=(5., 13.), spread=1.0, size=(1.25, 1.75), seed=0, sig=.20, cam=((-9., .84, .5),), lead=2.6, xs=None, avoid=0.):
    """paper snow for one stretch of the reel: every sheet is let go above the frame so that it crosses the middle of the picture at its own moment, somewhere in the real space the camera looks at then.
    when(u) spreads the moments (u 0..1, power < 1 = early), depth = how far from the lens, xs(u) -> -1..1 across the frame, avoid = keep this share of the middle free (his head)"""
    eyes(0, 1); V, W = _E['V'], _E['W']; import motion as M; V.CAM.clear(); [V.cam(t, z, x, d=0) for t, z, x in cam]; ln = PF.Link(W, base); g = np.random.default_rng(seed); P, t0 = [], []
    for i in range(n):
        T = Ta + (Tb - Ta) * when((i + .5) / n); d = g.uniform(*depth); x = g.uniform(-1, 1) if xs is None else xs((i + .5) / n, g); x = np.sign(x) * (avoid + (1 - avoid) * abs(x)); v = M.VIEW(T); f = M.SRCF(T); pt = lambda cx, cy: W.ray(T, ((cx - v[0, 2]) / v[0, 0], (cy - v[1, 2]) / v[1, 1]), f)
        e, q = pt(1080 + 1080 * x * spread, 1500); mid = e + q / np.hypot(*q[:2]) * d; e, q = pt(1080, -500); top = (e + q / np.hypot(*q[:2]) * d)[2]; m = ln.to_base(f, mid[None])[0]; fall = 3.3 * (sig / .20) ** .5; tau = (top - mid[2]) / fall; P.append((m[0], m[1], m[2] + top - mid[2])); t0.append(T - tau)
    P, t0 = np.array(P), np.array(t0); T0 = Ta - lead; k = PF.fly(P, V=np.c_[g.normal(0, .9, (n, 2)), g.uniform(-3, -1, n)], W=g.normal(0, 1.5, (n, 3)), size=np.array(size) * g.uniform(.92, 1.08, (n, 1)), secs=Tb - T0 + 1.5, t0=np.maximum(0, t0 - T0), wind=(.3, -.1, 0), seed=seed, sig=sig); k.save(name); print(name, n, 'sheets, clock starts at reel second', round(T0, 2)); return k
@b_
def rain():
    """the office, and the walk into it: 26.7 s to 35 s. a few at first, then many, none any more once the wave stands"""
    snow('pf_rain', 5, 26.75, 34.3, 56, when=lambda u: u ** .85, depth=(4.2, 11.), seed=21)
@b_
def gym():
    """while he holds up the pages: one, then three, then ten"""
    snow('pf_gym', 2, 16.2, 26.7, 24, when=lambda u: u ** .62, depth=(3.8, 7.5), seed=5, size=(1.3, 1.8), sig=.17, cam=((-9., .92, .40), (18., .92, .32), (23.2, .92, .45)))
FLOOR0 = -6.66; SCREEN = np.array([(2.63, 6.0, 1.27), (6.25, 6.78, 1.24)])     # the treatment room: its carpet, the upper edge of the black privacy screen
def cast(make, n, cost):
    """the same throw many times with small changes, the best take is kept. make(seed) -> Flight, cost(flight) -> number"""
    b = min(((cost(k := make(s)), s) for s in range(n)), key=lambda q: q[0]); return make(b[1]), b
_E = {}
def eyes(T0, n):
    """where the camera of the reel sees a point: fn(k-th frame after reel second T0, points) -> canvas pixels, distance"""
    if 'V' not in _E: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../reels_motion'); import vert as V, world; V.load('feedback', design=False); _E.update(V=V, W=world.get())
    V, W = _E['V'], _E['W']; return lambda k, P: W.canvas(T0 + k / PF.F, P)
def path_cost(k, see, T, want):
    """how far a flight strays from a wished path on the screen: want = [(frame, x, y, weight)]"""
    o = 0.
    for f, x, y, w in want: q, d = see(f, k.P[min(f, len(k.P) - 1)]); o += w * (np.hypot(q[0, 0] - x, q[0, 1] - y) / 400 if d[0] > .8 else 9.)
    return o
@b_
def room():
    """the coffee machine's page sails through the empty treatment room and lies down on the carpet; later two pages come over the privacy screen"""
    _E.clear(); eyes(0, 1); V = _E['V']; V.CAM.clear(); V.cam(-9., 1.5, .41, d=0); C2, C3 = 6.465, 12.26; see = eyes(C2, 140)
    def one(s):
        g = np.random.default_rng(100 + s); R = rot(yaw=g.uniform(-.9, .3), pitch=g.uniform(-1.3, .3), roll=g.uniform(-.6, .6)) @ PF.FACE; return PF.fly([(g.uniform(-4.8, -3.6), g.uniform(5., 6.4), g.uniform(1.4, 3.))], V=(g.uniform(0, 4), g.uniform(-1, 2), g.uniform(-4, -1)), R=R, W=g.normal(0, 1.2, 3), size=(1.9, 2.7), secs=6., wind=(g.uniform(.8, 2.6), g.uniform(.2, 1.6), g.uniform(-.2, .6)), ground=FLOOR0, seed=s, sig=g.uniform(.18, .28))
    want = np.array([(-4.2, 5.6, 2.0), (-3.3, 6.0, .9), (-2.3, 6.6, -.4), (-1.1, 7.2, -2.0), (.0, 7.9, -3.7), (.8, 8.5, -5.4)])
    def c1(k): up = PF.r_of(k.Q[-1, 0])[2, 2]; d = np.linalg.norm((k.P[::12, 0][:6] - want) * (1, .5, 1), axis=1); return d.mean() + .5 * d.max() + 5 * (up < .8) + 2 * abs((k.land[0] if k.land[0] == k.land[0] else 9) - 2.8) + np.hypot(*(k.P[-1, 0, :2] - (1.1, 8.7)))
    a, b = cast(one, 1500, c1); print('page', b, a.land, a.P[-1, 0].round(2)); K = [a]; GO = 11.72; see2 = eyes(GO, 40)
    for i, (u, w) in enumerate(((.12, [(8, 860, 1700, 1.), (13, 780, 1950, 1.)]), (.92, [(8, 1500, 1680, 1.), (13, 1620, 1900, 1.)]))):
        def three(s, u=u):
            g = np.random.default_rng(900 + 1000 * i + s); p = SCREEN[0] * (1 - u) + SCREEN[1] * u + (0, -.45, .8); R = rot(yaw=g.uniform(-.4, .4), pitch=g.uniform(-.6, .2), roll=g.uniform(-.35, .35)) @ PF.FACE; return PF.fly([p], V=(g.uniform(-2.5, 2.5), g.uniform(-2.4, -.6), g.uniform(-.6, .8)), R=R, W=g.normal(0, .8, 3), size=(1.5, 2.1), secs=5., ground=FLOOR0, seed=s, sig=.20)
        k, b = cast(three, 500, lambda k: path_cost(k, see2, GO, w) + 5 * max(0, float((k.P[:, 0, 1] - 6.0).max()))); print('over the screen', i, b, k.land, k.P[-1, 0].round(2)); K.append(k)
    n = len(K[0].P); cat = lambda f: np.concatenate([np.pad(getattr(k, f), ((0, n - len(k.P)), (0, 0), (0, 0)), 'edge') for k in K], 1); PF.Flight(cat('P'), cat('Q'), cat('B'), np.concatenate([k.S for k in K]), np.zeros(3), np.concatenate([k.land for k in K]), np.array([3., 11., 23.])).save('pf_room')
if __name__ == '__main__':
    for n in sys.argv[1:] or BAKES: BAKES[n](); print('pf_' + n)
