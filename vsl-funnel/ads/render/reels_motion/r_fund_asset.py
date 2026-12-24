"""fund_asset: "The bank does not care about you" """
import math
from vert import *
from motion import *
from vert import at, end
import motion as M, world, xray as X, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../longform/sims'); import xray_alley as A
W = world.get(); X.install()
RIGHT = lambda s: 0
cam(0, .9, .34, 0)
def spot(T, x, y): v = M.VIEW(T); return ((x - v[0, 2]) / v[0, 0], (y - v[1, 2]) / v[1, 1])
def cv_(T, P): return W.canvas(T, P)[0]
def edge(T): return cv_(T, np.array([(3., A.JAMB1, -4.), (3., A.JAMB1, 16.)]))
X.GLASS = lambda T: (lambda e: [tuple(e[0]), tuple(e[1] + (e[1] - e[0]) * .6), (9000, -3000), (9000, 6000)])(edge(T))
X.BEAMS = lambda T: [X.Beam((760, 1000), (560, 1420), .62 if T < 1.5 else 1.45, .42)]
@shot(0, 61, dim=float(os.environ.get('DIM', '.8')))
def look(c, t):
    T = c.T
    with X.inside(c):
        with W.on(c):
            for k in range(8):
                z = -1 + 2.2 * k; c.path([(3, A.JAMB1, z), (9, A.JAMB1, z)], WH, 13); c.path([(3, A.JAMB1, z - .25), (9, A.JAMB1, z - .25)], WH, 13)
            c.path([(3, A.JAMB1, -2), (3, A.JAMB1, 18)], WH, 15)
    c.pen([(760, 1000), (560, 1420)], WH, 16)
