"""All physics of act 7.  $BPY sims/act_7_all.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
WANT = [a for a in sys.argv[1:] if a.startswith('a7_')]; want = lambda n: not WANT or n in WANT
PARK = 0
def launch(o, p, v, t, w=(0, 0, 0), r=(0, 0, 0)):
    """held off stage, then thrown from p with velocity v (and spin w) at second t"""
    f = max(4, round(t * FPS)); b = o.rigid_body; b.kinematic = True; b.keyframe_insert('kinematic', frame=0)
    for k in range(-4, 1): d = k / FPS; o.location = [a + c * d for a, c in zip(p, v)]; o.rotation_euler = [a + c * d for a, c in zip(r, w)]; o.keyframe_insert('location', frame=f + k); o.keyframe_insert('rotation_euler', frame=f + k)
    global PARK; PARK += 1; o.location = (300 + 6 * PARK, 60, 0); o.keyframe_insert('location', frame=0); o.keyframe_insert('location', frame=f - 5)
    for c in curves(o):
        for q in c.keyframe_points: q.interpolation = 'CONSTANT' if q.co[0] < f - 4.5 else 'LINEAR'
    b.kinematic = False; b.keyframe_insert('kinematic', frame=f)
def curves(o):
    a = o.animation_data.action
    try: return [c for c in a.fcurves if 'kinematic' not in c.data_path]
    except AttributeError: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves if 'kinematic' not in c.data_path]
def slab(y, half, z=0, x=0): """two slippery panes: whatever falls between them stays flat to the lens"""; return [box((x, y + g * (half + .52), z), (60, 1, 60), passive=True, friction=0., bounce=0.) for g in (-1, 1)]
if want('a7_tagfall'):                       # the hung tag, let go at a slight angle; lands on a corner, claps down flat
    new(scale=1.25); slab(0, .13); box((6.2, 0, -2.2), (14, 4, 1), passive=True, friction=.7); a = .08
    o = box((6.5 - 4.45 * math.sin(a) , 0, 5.9 - 4.45 * math.cos(a)), (4.6, .24, 2.5), rot=(0, a, 0), bounce=.28); launch(o, tuple(o.location), (0, 0, 0), .17, (0, .5, 0), (0, a, 0)); bake('a7_tagfall', [o], 3)
if want('a7_pages'):                         # an old cabinet coughs up its paper
    s = new(scale=.55); random.seed(11); B = []
    for i in range(18):
        t = .2 + (i // 6) * .22 + (i % 6) * .05; o = box((0, 0, 0), (.95, .02, 1.2), mass=.1, friction=.4); o.rigid_body.linear_damping = .22; o.rigid_body.angular_damping = .3
        launch(o, (-4.8, -.4 + .12 * i % 1.1, 1.3 - 1.05 * (i // 6)), (random.uniform(1.5, 9.5), random.uniform(.6, 3.4), random.uniform(2.6, 5.4)), t, [random.uniform(-3, 3) for _ in 'xyz'], (random.uniform(-.4, .4), random.uniform(-.5, .5), random.uniform(-.4, .4))); B.append(o)
    bake('a7_pages', B, 5)
if want('a7_tenx'):                          # 1, 0 and X drop like stone letters
    new(scale=1.5); slab(1.5, .32); box((6.3, 1.5, -.55), (12, 4, 1), passive=True, friction=.8); [box((x, 1.5, 6), (1, 2, 16), passive=True, friction=0.) for x in (3.15, 9.65)]; B = []
    for i, (x, w, r) in enumerate(((4.5, .95, .03), (6.05, 1.75, -.1), (7.95, 1.7, .1))): o = box((x, 1.5, 7.5 + i * 1.6), (w, .6, 2.7), rot=(0, r, 0), bounce=.3, mass=4); B.append(o)
    bake('a7_tenx', B, 4)
if want('a7_domino'):                        # buyers in a curve behind him: the first one goes and takes them all, except the last
    new(scale=1.15); box((0, 5, -2.1), (60, 40, 1), passive=True, friction=.75); n = 21; P = []
    for i in range(400): a = math.pi * i / 399; P.append((-7.2 * math.cos(a), .2 + 7.2 * math.sin(a)))
    L = [0]
    for p, q in zip(P, P[1:]): L.append(L[-1] + math.dist(p, q))
    B = []
    for i in range(n):
        u = L[-1] * i / (n - 1); u = u if i < n - 1 else L[-1] + 1.9; k = min(range(len(L)), key=lambda j: abs(L[j] - u)); p, q = P[max(0, k - 2)], P[min(len(P) - 1, k + 2)]; yaw = math.atan2(q[0] - p[0], q[1] - p[1])
        x, y = P[k]; y -= max(0, u - L[-1]); B.append(box((x, y, -1.6 + 1.02), (1.25, .2, 2.04), rot=(0, 0, -yaw), friction=.35, bounce=.05, mass=1.))
    p = ball((-7.2, -1.4, .15), .25, mass=3.); launch(p, (-7.2, -.62, .2), (0, 3.2, .3), .2); bake('a7_domino', B, 6)
if want('a7_sum'):                           # fifteen heavy blocks, three rows of five
    new(scale=1.6); random.seed(5); slab(0, .475); box((-6, 0, -2.06), (14, 4, 1), passive=True, friction=.9, bounce=.1); [box((-5.95 + g * 3.28, 0, 10), (1, 2, 26), passive=True, friction=0.) for g in (-1, 1)]; B = []
    for i in range(15): r, k = divmod(i, 5); B.append(box((-8.15 + k * 1.1, 0, 6.6 + r * 4.6 + [0, 1.5, 3., 2.2, .8][k] + random.uniform(0, .25)), (.96, .94, .96), rot=(0, random.uniform(-.09, .09), 0), mass=5, friction=.85, bounce=.12))
    bake('a7_sum', B, 4)
if want('a7_pour'):                          # a jug on the left throws coins behind his head into a jar on the right; first a rush, then one at a time
    new(); random.seed(8); y = 2.6; X, Wd, Z0 = 6.6, 2.0, -1.5
    slab(y, .1, x=X); box((X, y, Z0 - .5), (2 * Wd, 2, 1), passive=True); [box((X + g * (Wd + .1), y, Z0 + 1.7), (.2, 2, 3.6), passive=True, friction=.2) for g in (-1, 1)]; box((X + Wd + .1, y, Z0 + 5), (.2, 2, 4), passive=True, friction=0.)
    T = [.15 + i * .13 for i in range(10)] + [4.3 + i * .86 for i in range(8)]; B = []
    for i, t in enumerate(T):
        o = disc((0, 0, 0), .47, .16, mass=.5, friction=.3, bounce=.2); p = (-4.3, y, 2.55); fl = 1.05; x1 = X + random.uniform(-1.0, 1.0); z1 = Z0 + 3.4
        launch(o, p, ((x1 - p[0]) / fl, (y - p[1]) / fl, (z1 - p[2]) / fl + 4.905 * fl), t, (0, random.uniform(3, 6), 0)); B.append(o)
    bake('a7_pour', B, 13)
if want('a7_geek'):                          # the formulas rain down on both sides, jam, and then the floor lets go
    new(scale=1.2); random.seed(21); slab(1., .3); F = [box((g * 6.7, 1, -2.0), (6.6, 3, .5), passive=True, friction=.9) for g in (-1, 1)]; [box((g * 3.1, 1, 1.5), (.3, 3, 9), passive=True, friction=.2) for g in (-1, 1)]; [box((g * 10.1, 1, 1.5), (.3, 3, 9), passive=True, friction=.2) for g in (-1, 1)]
    for o, g in zip(F, (-1, 1)):
        o.rigid_body.kinematic = True; f = round(10.55 * FPS)
        for k, (dz, a) in {0: (0, 0), f: (0, 0), f + 5: (-3.2, .9), f + 9: (-9, 1.4)}.items(): o.location.z = -2.0 + dz; o.rotation_euler.y = g * a; o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_euler', frame=k)
    S = [(1.5, 1.7), (1.4, 1.7), (1.9, 1.5), (1.0, 2.0), (1.6, 1.3), (1.5, 1.6), (1.3, 1.5), (1.5, 1.5)]; B = []
    TT = [.2, .45, .8, 1.15, 1.5, 1.8, 2.15, 2.45, 5.6, 5.85, 6.2, 6.5, 6.8, 7.1]
    for i, t in enumerate(TT): w, h = S[i % 8]; g = -1 if i % 2 == 0 else 1; o = box((0, 0, 0), (w, .56, h), mass=1.5, friction=.7, bounce=.25); launch(o, (g * (4.6 + 1.4 * ((i // 2) % 3) + random.uniform(-.2, .5)), 1, 7.), (0, 0, -3), t, (0, random.uniform(-1, 1), 0), (0, random.uniform(-.7, .7), 0)); B.append(o)
    bake('a7_geek', B, 12)
