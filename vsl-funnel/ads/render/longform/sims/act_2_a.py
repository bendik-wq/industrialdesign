import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_2_lib import *
which = sys.argv[1:] or ['letters', 'blah', 'coins', 'keys']
if 'letters' in which:       # envelopes thrown from beside the lens at a clinic that has shut
    new(); random.seed(5); box((-5.6, 3.4, 0), (9, .5, 14), passive=True, bounce=.45, friction=.3); B = []
    for i in range(7):
        p = (-10.5 + (i * 1.7) % 4.2, -8, -1.2 + (i * 1.3) % 2.2); q = (-7 + (i * 2.3) % 3.4, 3.1, -.6 + (i * 1.9) % 2.8); T = .62; v = [(b - a) / T for a, b in zip(p, q)]; v[2] += 4.9 * T
        o = box(p, (1.5, .14, 1.02), rot=(random.uniform(-.3, .3), random.uniform(-.5, .5), random.uniform(-.3, .3)), mass=.2, bounce=.4); launch(o, p, v, 1.0 * .55 + i * .46, (random.uniform(-3, 3), random.uniform(-5, 5), random.uniform(-3, 3))); B.append(o)
    bake('a2_letters', B, 6.6)
if 'blah' in which:          # three slabs of talk drop out of the receiver onto his shoulder
    new(); random.seed(2); josh(.95); lane(0, 1.5); B = []
    for i, (x, t) in enumerate(((-3.7, .02), (-4.8, .32), (-3.2, .64))): o = box((x, .7, 2.2), (2.3, .3, 1.15), rot=(0, (.35, -.4, .3)[i], 0), bounce=.3, friction=.95); launch(o, (x, .7, 2.2), (-.4, 0, -1.5), t + .15, (0, (1.2, -1.6, 1.)[i], 0)); B.append(o)
    bake('a2_blah', B, 5)
if 'coins' in which:         # a little bit of money lands on his shoulders, and rolls away when it is spent
    new(-12); random.seed(8); josh(.7, y=.7, d=4); lane(.2, 1.3); st = [box((-6.9, .7, -2.7), (.3, 2, 3), passive=True), box((7.3, .7, -2.4), (.3, 2, 3), passive=True)]; [vanish(o, 6.5) for o in st]; B = []
    for i, (x, t) in enumerate(((-4.2, .0), (-3.0, .35), (5.4, .5), (-5.3, .7), (-3.7, 1.1), (6., 1.3), (-4.6, 3.05), (5.6, 3.2))): B.append(disc((x, .75, 7. + i * 1.6), .66, .2, rot=(random.uniform(-.1, .1), random.uniform(0, 6), 0), start=max(.05, t - .06 * i), bounce=.42, friction=.6))
    bake('a2_coins', B, 8.2)
if 'keys' in which:          # a phone keypad falls to bits; played backwards it builds itself
    new(-14); random.seed(4); floor(-5.2, y0=-9, y1=20); B = []
    for i in range(12):
        x, z = -5.6 + (i % 3 - 1) * 1.62, 3.3 - (i // 3) * 1.62; o = box((x, .3, z), (1.4, .5, 1.4), rot=(0, 0, 0), bounce=.35); launch(o, (x, .3, z), (random.uniform(-5, 7) + (x + 5.6), random.uniform(-6, 9), random.uniform(1, 6)), .3 + .05 * ((i * 5) % 12), [random.uniform(-7, 7) for _ in range(3)], pre=0); B.append(o)
    bake('a2_keys', B, 2.6, reverse=True)
