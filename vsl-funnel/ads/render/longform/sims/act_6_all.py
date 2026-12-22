"""Bakes for act 6.  $BPY sims/act_6_all.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
want = sys.argv[1:]; todo = {}
def b(f): todo[f.__name__] = f; return f
def key(o, f, loc=None, ang=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if ang is not None: o.rotation_euler = (0, ang, 0); o.keyframe_insert('rotation_euler', frame=f)
def linear(o):
    a = o.animation_data.action
    try: cs = a.fcurves
    except AttributeError: cs = [c for l in a.layers for s in l.strips for g in s.channelbags for c in g.fcurves]
    for c in cs:
        for k in c.keyframe_points: k.interpolation = 'LINEAR' if 'kinematic' not in c.data_path else 'CONSTANT'
def spring(x, z=.3, w=11.): return 0. if x <= 0 else 1 - math.exp(-z * w * x) * (math.cos(w * math.sqrt(1 - z * z) * x) + z / math.sqrt(1 - z * z) * math.sin(w * math.sqrt(1 - z * z) * x))
def ease(x): x = min(1, max(0, x)); return x ** 3 * (x * (6 * x - 15) + 10)
FLEX = 5.45
def droop(t):
    """how far the tips of the bar hang below its middle"""
    d = sum(.17 * spring(t - s) for s in (1.15, 1.45, 1.9, 2.3, 3.1, 3.5, 3.9)); d += (3.3 - d) * ease((t - FLEX) / .5); return d if t < FLEX + .5 else 3.3 * (1 - spring(t - FLEX - .5, .16, 13))
@b
def a6_flex():
    new(scale=1.7); random.seed(4); N = 28; W = 20 / N; S = []; n = int(8.2 * FPS) + 2
    for i in range(N):
        o = box((0, 2.5, 0), (W * 1.02, 3., .22), passive=True, friction=1.); o.rigid_body.kinematic = True; x = -10 + (i + .5) * W
        for f in range(n + 1): d = droop(f / FPS); key(o, f, (x, 2.5, 1.5 - d * (x / 9) ** 2), math.atan(2 * d * x / 81))
        linear(o); S.append(o)
    for y in (1.55, 3.45): box((0, y, 6), (30, .1, 30), passive=True, friction=0)
    C = []
    for k, (x, t) in enumerate([(-5.4, .25), (5.6, .5), (-6.9, .95), (7., 1.35), (-5.5, 2.1), (5.5, 2.5), (-7., 2.9), (7.1, 3.3), (-5.6, 3.5), (5.7, 3.8)]): C.append(disc((x, 2.5, 7. + .6 * (k // 2)), .72, .34, rot=(math.pi / 2 + random.uniform(-.12, .12), random.uniform(-.12, .12), 0), start=t, friction=1., bounce=.05))
    bake('a6_flex', S + C, 8.2)
@b
def a6_figure():
    new(scale=1.6); floor(-1.5); random.seed(8)
    for x in (3.1, 9.2): box((x, 0, 0), (.2, 6, 12), passive=True)
    box((6, 1.6, 0), (8, .2, 12), passive=True); box((6, -1.4, 0), (8, .2, 12), passive=True)
    bake('a6_figure', [box((x, 0, 6 + i * .5), (w, .4, 1.2), rot=(random.uniform(-.8, .8), random.uniform(-2.5, 2.5), random.uniform(-.5, .5)), start=i * .1, bounce=.35) for i, (x, w) in enumerate([(7.6, .8), (4.2, 1.2), (5.4, .8), (6.6, .8)])], 3)
@b
def a6_500():
    new(scale=2.); random.seed(5); fl = box((0, 1, -2.), (24, 6, 1), passive=True, friction=.9); fl.rigid_body.kinematic = True; f = round(5.9 * FPS); key(fl, 0, (0, 1, -2.)); key(fl, f, (0, 1, -2.)); key(fl, f + 3, (0, 1, -14)); linear(fl); s = 1.5; r = lambda: random.uniform(-.05, .05)
    P = [(-7.3, 1.2, 0), (-5.72, 2.45, 0), (-6.51, 2.85, 1), (4.3, 2.75, 0), (5.88, 2.9, 0), (7.46, 3.05, 0), (5.09, 3.35, 1), (6.67, 3.5, 1)]; r = lambda: random.uniform(-.012, .012)
    bake('a6_500', [box((x, .3, 5.8 + 1.9 * up), (s, s, s), rot=(0, r() * 2 * up, r() * 3), start=t - (.94 if up else .82), bounce=.04, friction=.9) for x, t, up in P], 8)
@b
def a6_filter():
    new(scale=1.); random.seed(2); Y = 1.5
    def ramp(x0, z0, x1, z1): return box(((x0 + x1) / 2, Y, (z0 + z1) / 2 - .1), (math.hypot(x1 - x0, z1 - z0), 1.2, .2), rot=(0, math.atan2(z0 - z1, x1 - x0), 0), passive=True, friction=.7, bounce=.1)
    ramp(-40, 13.1, -6.7, 2.75); ramp(-5.35, 2.38, 16, -2.4)
    for y in (Y - .62, Y + .62): box((0, y, 3), (90, .1, 30), passive=True, friction=0)
    box((-6.1, Y, -1.75), (3.6, 1.2, .2), passive=True); box((-7.8, Y, -1.), (.2, 1.2, 1.6), passive=True); box((-4.4, Y, -1.), (.2, 1.2, 1.6), passive=True)
    B = []; x = -9.6
    for i, r in enumerate([.92, .5, .92, .5, .92, .5, .92, .92]): x -= r + .1; B.append(disc((x, Y, 2.75 - (x + 6.7) * .3108 + r * 1.048 + .02), r, .8, friction=.6, bounce=.1, start=.0, n=40, mass=r)); x -= r + .25
    bake('a6_filter', B, 10)
@b
def a6_spend():
    new(scale=1.8); random.seed(6); floor(-1.5, w=60); C = [disc((-6.4 + random.uniform(-.05, .05), 1.2, 4.9 + i * .5), 1., .36, rot=(math.pi / 2, 0, 0), start=.05 + i * .07, friction=.55, bounce=.02, n=28, mass=.5) for i in range(10)]
    h = box((-12, 1.2, 2.), (.5, 2.6, 2.35), passive=True, friction=.2, bounce=.2); h.rigid_body.kinematic = True; t = 1.62; key(h, 0, (-14, 1.2, 1.42)); key(h, round((t - .3) * FPS), (-14, 1.2, 1.42)); key(h, round((t + .36) * FPS), (-4.2, 1.2, 1.42)); key(h, round((t + .5) * FPS), (-4.2, 1.2, 1.42)); key(h, round((t + 1.) * FPS), (-15, 1.2, 1.42)); linear(h)
    box((0, 4.4, 2), (40, .2, 12), passive=True); box((9.4, 1, 0), (.2, 10, 8), passive=True)
    bake('a6_spend', C + [h], 7)
@b
def a6_seesaw():
    new(scale=2.); Y = 2.; floor(-2.1); piv = box((0, Y, -.55), (.3, .3, .3), passive=True); pl = box((0, Y, -.05), (19, 1.6, .3), mass=6, friction=.8, bounce=.02); piv.rigid_body.collision_collections[0] = False; piv.rigid_body.collision_collections[5] = True
    hinge(pl, piv, (0, Y, -.05)); a = box((-5.6, Y, 7.4), (3.6, 1.3, 2.5), mass=60, friction=3., bounce=0, start=.05); s = box((7.6, Y, 8), (1.35, 1.1, 1.35), mass=.5, friction=.04, bounce=.12, start=3.15)
    pl.rigid_body.angular_damping = .5; bake('a6_seesaw', [pl, a, s], 8)
@b
def a6_bridge():
    new(scale=1.4); random.seed(9); N = 13; B = []
    for i in range(N):
        x = -9 + 18 * i / (N - 1); z = -.75 + .55 * (1 - (x / 9) ** 2); o = box((x, 1.6, z), (1.32, 1.9, .2), rot=(0, x * .0136, 0), start=.25 + .19 * (N - 1 - i)); B.append(o)
        k = box((x + random.choice((-.5, .5)), 1.6 + random.choice((-.5, .5)), z - 1.6), (.25, .25, .25), passive=True, bounce=.4)   # hidden pegs: each plank glances off one and turns
    bake('a6_bridge', B, .25 + .19 * N + 1.5, reverse=True)
@b
def a6_rope():
    """a rope pulled from both ends, cut at one knot; plain verlet, 60 beads"""
    N, sub = 61, 10; X0 = np.linspace(-9.6, 9.6, N); P = np.stack([X0, np.full(N, 1.5), 1.6 - .25 * (1 - (X0 / 9.6) ** 2)], 1); Q = P.copy(); L = 19.2 / (N - 1) * 1.004; CUT = 2.36; K = 46; out = []; T = int(6 * FPS) + 2
    def pull(t): u = min(t, CUT); return .75 * math.sin(u * 5.2) * min(1, u / .4) * (1 + .3 * u)
    for f in range(T):
        for k in range(sub):
            t = (f + k / sub) / FPS; h = 1 / FPS / sub; V = (P - Q) * .9985; Q = P.copy(); P = P + V + np.array((0, 0, -20.)) * h * h
            if t > CUT and t - CUT < h * 1.5: P[K - 5:K, 0] -= .05; P[K:K + 5, 0] += .05
            e = pull(t); r = min(1, max(0, (t - CUT)) / .25)
            for it in range(40):
                P[0] = (-9.6 + e - .5 * r, 1.5, 1.6 + .5 * r); P[-1] = (9.6 + e + .5 * r, 1.5, 1.6 + .5 * r)
                for a in (0, 1):
                    i = np.arange(a, N - 1, 2)
                    if t > CUT: i = i[i != K - 1]
                    d = P[i + 1] - P[i]; m = np.linalg.norm(d, axis=1, keepdims=True); c = d * np.maximum(0, (m - L)) / m * .5; P[i] += c; P[i + 1] -= c
        out.append([(tuple(p), (1, 0, 0, 0), (1, 1, 1)) for p in P])
    record('a6_rope', lambda f: out[f], 6)
if __name__ == '__main__':
    for n, f in todo.items():
        if not want or n in want: f()
