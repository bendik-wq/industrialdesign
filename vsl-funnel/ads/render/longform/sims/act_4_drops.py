import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bake import *
KIN = lambda o, k, path='location': [(setattr(o, path, v), o.keyframe_insert(path, frame=round(t * FPS))) for t, v in k]
def mover(o, k, path='location'): o.rigid_body.kinematic = True; KIN(o, k, path); return o
# 1. four fields land on a pile, each on its word (shot starts 702.6)
new(scale=2.4); random.seed(4); box((-6.2, 0, -1.3), (6, 3, .5), passive=True, friction=.9)
land, G24 = [1.2, 3.55, 4.35, 5.15], 9.81 * 2.4
hz = [8.0, 9.4, 10.8, 12.2]
bake('a4_fields', [box((-6.2 + dx, 0, z), (4.3, 1.1, .92), rot=(0, r, 0), friction=.8, bounce=.12, start=max(.02, l - math.sqrt(2 * (z + .6 - i * .93) / G24))) for i, (dx, r, l, z) in enumerate(zip((0, .22, -.2, .12), (.10, -.12, .09, -.07), land, hz))], 8)
# 2. contact cards float apart; played backwards they sort themselves (grid left and right of him)
s = new(gravity=0); random.seed(8); np.random.seed(8)
G = [(x, r) for r in range(4) for x in (-8.1, -6.2, -4.3, 4.9, 6.8, 8.7)]
C = [box((x, 0, 3.7 - r * 1.25), (1.62, .1, 1.), friction=.1, bounce=.5, start=.25 + (3 - r) * .28 + (i % 6) * .05) for i, (x, r) in enumerate(G)]
for o in C: o.rigid_body.linear_damping = .25; o.rigid_body.angular_damping = .2; o.rigid_body.collision_collections[0] = True
def field(kind, loc, st, **k):
    bpy.ops.object.effector_add(type=kind, location=loc); o = bpy.context.object; o.field.strength = st
    for a, b in k.items(): setattr(o.field, a, b)
    return o
field('TURBULENCE', (0, 2, 0), 26, size=3.2, flow=0, seed=5); field('FORCE', (0, 3, 1.5), -5, falloff_power=0) ; field('FORCE', (0, -9, 1), 9, falloff_power=0)
bake('a4_sort', C, 7.2, reverse=True)
# 3. dominoes that grow; the yes tips the first one (shot starts 798.2)
new(scale=1.5); floor(-1.0); xs, hs, x, h = [], [], -6.1, 1.25
for i in range(9): xs.append(x); hs.append(h); x += h * .60 + .28; h *= 1.17
d = [box((x, 2.2, -1 + h / 2 + .01), (h * .2, h * .62, h), friction=.45, bounce=.05, mass=h ** 2) for x, h in zip(xs, hs)]; print('dom', xs, hs)
y = mover(box((-13, 2.2, -.25), (2.3, .9, 1.3), passive=True), [(0, (-13, 2.2, -.1)), (1.5, (-13, 2.2, -.1)), (2.42, (-7.0, 2.2, -.1)), (2.75, (-7.45, 2.2, -.1))])
bake('a4_domino', [y] + d, 6.6)
# 4. a long process drops away, two boxes stay (shot starts 810.4)
new(scale=1.8); [box((sx * 3.6, 0, -2.6), (5, 2, .8), rot=(0, sx * .3, 0), passive=True, bounce=.5) for sx in (-1, 1)]; floor(-9); random.seed(2); X = [-8.4, -6.2, -4.0, -1.8, .4, 2.6, 4.8, 7.0, 9.2]; go = [2.0, 99, 1.85, 2.3, 2.1, 2.5, 2.25, 99, 2.4]
bake('a4_process', [box((x, 0, 1.6), (1.5, .8, 1.15), rot=(0, 0 if g > 50 else random.uniform(-.06, .06), 0), start=g, passive=g > 50, bounce=.35) for x, g in zip(X, go)], 5)
# 6. the no lands on a ledge, the ledge tips, off it goes (shot starts 851.0)
new(scale=2.); led = box((5.7, 0, .2), (4.2, 1.6, .35), passive=True, friction=.35); led.location = (5.7, 0, .2); mover(led, [(0, (0, 0, 0)), (5.85, (0, 0, 0)), (6.5, (0, .62, 0)), (8.2, (0, .62, 0)), (8.7, (0, 0, 0))], 'rotation_euler')
no = box((5.3, 0, 8.6), (2.3, 1.1, 1.6), rot=(0, .16, 0), friction=.35, bounce=.2, start=3.22 - .9)
bake('a4_cliff', [led, no], 10)
# 8. a sieve: the small yeses fall through, the big noes cannot (shot starts 883.6)
new(scale=1.7); random.seed(6); [box((6.2, y, 2), (9, .2, 14), passive=True, friction=0) for y in (-.62, .62)]; [box((x, 0, 1.9), (.18, 1, 1.5), passive=True) for x in (3.3, 9.1)]
[box((3.4 + 1.12 * i, 0, 1.2), (.16, .9, .16), passive=True, friction=.1) for i in range(6)]
T = [(4.6, 'n', 6), (7.6, 'n', 7), (3.95, 'y', 8), (6.2, 'y', 8.3), (8.45, 'y', 8.8), (5.05, 'y', 10.4), (7.3, 'y', 10.8)]
bake('a4_sieve', [box((x, 0, z), (1.5, .7, 1.15), rot=(0, random.uniform(-.2, .2), 0), friction=.5, mass=3) if k == 'n' else disc((x, 0, z), .4, .22, friction=.1, bounce=.35) for x, k, z in T], 5)
