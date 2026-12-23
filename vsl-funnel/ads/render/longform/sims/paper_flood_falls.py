"""Flights for the reel `feedback`: true falling paper, baked once (a second or two).  python3 paper_flood_falls.py [name ...]   -> $LF/sims/pf_NAME.npz   (office units, world.json)"""
import os, sys, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + p for p in ('/../../lab', '/..')]
import numpy as np, paper_flood as PF
BAKES = {}
def b_(f): BAKES[f.__name__] = f; return f
def view(yaw): c, s = math.cos(yaw), math.sin(yaw); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]])
@b_
def rain():
    """the snow of complaints in the office, 29 s to 38 s: first one, then a few, then many"""
    g = np.random.default_rng(21); n = 74; y = g.uniform(4.2, 11., n) ** .97; u = g.uniform(-1, 1, n); P = np.c_[u * (.62 * y + .4), y, g.uniform(12.5, 14.5, n)] @ view(math.radians(30)).T; t0 = 9.0 * np.linspace(0, 1, n) ** .72; P[:, 2] = np.maximum(P[:, 2], 1.55 * y + 1.2)
    PF.fly(P, V=g.normal(0, .8, (n, 3)), W=g.normal(0, 1.6, (n, 3)), size=np.array([1.15, 1.6]) * g.uniform(.92, 1.08, (n, 1)), secs=13., t0=t0, wind=(.5, -.2, 0), seed=21).save('pf_rain')
if __name__ == '__main__':
    for n in sys.argv[1:] or BAKES: BAKES[n](); print('pf_' + n)
