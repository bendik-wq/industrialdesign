"""Bakes for act 1.  $BPY sims/act_1_all.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
from bake import _add, _mesh
pick = sys.argv[1:]; want = lambda n: not pick or n in pick
def fly(o, t0, t1, a, b, spin=(0, 0, 0)):
    """hand-animated from a to b between t0 and t1, then let go with that speed"""
    r = o.rigid_body; f0, f1 = round(t0 * FPS), round(t1 * FPS); r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.kinematic = False; r.keyframe_insert('kinematic', frame=f1)
    e0 = tuple(o.rotation_euler)
    for f, p, e in ((0, a, e0), (f0, a, e0), (f1, b, tuple(x + y for x, y in zip(e0, spin)))): o.location = p; o.rotation_euler = e; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    ac = o.animation_data.action
    try: C = list(ac.fcurves)
    except AttributeError: C = [c for l in ac.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    for c in C:
        if 'kinematic' in c.data_path: continue
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
if want('dominoes'):                                                        # everyone else is easy: one tap, ten fall, the last one stays up
    new(scale=8.5); floor(-1.45); B = []; n = 11
    for i in range(n):
        a = math.pi * (1 - (i + .35) / (n + .1)); x, y = 7.3 * math.cos(a), .4 + 6.4 * math.sin(a); yaw = a - math.pi / 2           # thin side runs along the arc
        if i == n - 1: x, y, yaw = 7.0, -.2, -math.pi * .5 + .25
        B.append(box((x, y, -1.45 + 1.0), (.26, 1.25, 2.0), rot=(0, 0, yaw), friction=.5, bounce=.02, start=.45 if i == 0 else 0, mass=1 if i < n - 1 else 40))
    B[0].rotation_mode = 'QUATERNION'; q = Quaternion((0, 0, 1), math.pi * (1 - .35 / (n + .1)) - math.pi / 2) @ Quaternion((0, 1, 0), .24); B[0].rotation_quaternion = q; B[0].location.z += .1
    bake('a1_dominoes', B, 5)
if want('kick'):                                                            # kicking tyres, kicking rocks
    new(scale=1.6); floor(-2.35); T = disc((-6.1, 2.2, -1.4), r=.95, th=.55, mass=3, friction=.9, bounce=.45, n=28); T.rigid_body.linear_damping = .3; T.rigid_body.angular_damping = .3; fly(T, 1.45, 1.6, (-6.1, 2.2, -1.4), (-4.65, 2.25, -1.32), (0, 1.5, .02))
    random.seed(5); R = box((-6.2, 1.6, -1.98), (.75, .7, .7), mass=1.2, friction=.7, bounce=.5); fly(R, 2.82, 2.94, (-6.2, 1.6, -1.98), (-5.0, 1.66, -1.45), (.3, 1.2, .2)); R.rigid_body.linear_damping = .1
    box((9.1, 3, 0), (.4, 12, 8), passive=True, bounce=.4)
    bake('a1_kick', [T, R], 6)
if want('seesaw'):                                                          # a little money makes it easier
    s = new(scale=2.2); floor(-2.6); P = box((0, 3, -1.), (14.6, 1.9, .22), rot=(0, -.2, 0), mass=6, friction=1.4, bounce=0); piv = box((0, 3, -2.2), (.2, .2, .2), passive=True); hinge(P, piv, (0, 3, -1.), (0, 1, 0)); P.rigid_body.angular_damping = .6
    for b in s.rigidbody_world.collection.objects: b.rigid_body.friction = 1.5
    c, n = math.cos(-.2), math.sin(-.2); up = lambda x, h: (x * c + h * n, 3, -1. - x * n + h * c)
    v = [(x * w, y * d, z) for (z, w, d) in ((-.85, 1.15, .85), (.15, 1.2, .9), (.95, .7, .5)) for x, y in ((-1, -1), (1, -1), (1.05, 1), (-1, 1))]; R = _add(_mesh(v, [(3, 2, 1, 0), (8, 9, 10, 11)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for k in (0, 4) for i in range(4)]), up(-5.9, 1.0), (0, -.2, 0), False, 30, 1.6, 0, 'CONVEX_HULL', 0); random.seed(4)
    C = [disc((5.6 + random.uniform(-.85, .85), 3 + random.uniform(-.45, .45), 6.9 + .42 * i), r=.5, th=.16, rot=(math.pi / 2 + random.uniform(-.15, .15), random.uniform(-.2, .2), 0), mass=5.2, friction=1.6, bounce=0, start=2.55 + i * .1) for i in range(14)]
    bake('a1_seesaw', [P, R] + C, 7.2)
if want('clinics'):                                                         # his first thousand clinics rain into the room and bounce off him
    new(scale=1.8); floor(-2.5); him(); box((-10.5, 4, 25), (.4, 20, 70), passive=True); box((10.5, 4, 25), (.4, 20, 70), passive=True); random.seed(11); s = .62; B = []
    pts = [(x * s, y * s, z * s) for y in (-.45, .45) for x, z in ((-.5, -.45), (.5, -.45), (.5, .15), (0, .55), (-.5, .15))]; F = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5) for i in range(5)]
    for i in range(46):
        x = random.choice((-1, 1)) * random.uniform(2.6, 9.4) if i % 5 else random.uniform(-2.2, 2.2); B.append(_add(_mesh([(a * 1.35, b * 1.35, c * 1.35) for a, b, c in pts], F), (x, random.uniform(.6, 6.5), 7.6 + i * .95), (random.uniform(-.5, .5), random.uniform(-.7, .7), random.uniform(-.5, .5)), False, 1, .7, .32, 'CONVEX_HULL', 0))
    bake('a1_clinics', B, 6)
if want('pins'):                                                            # a sign on two chains swings down and settles
    s = new(scale=2.); s.rigidbody_world.solver_iterations = 60; top = box((0, 0, 0), (.1, .1, .1), passive=True); S = box((0, 0, -1.5), (3, .1, 1.1), rot=(0, 0, 0), mass=2); S.rotation_euler = (0, 1.0, 0); S.location = (-1.5 * math.sin(1.0), 0, -1.5 * math.cos(1.0)); hinge(S, top, (0, 0, 0), (0, 1, 0)); S.rigid_body.angular_damping = .96; bake('a1_sign', [S], 5)
