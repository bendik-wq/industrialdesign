"""bakes for r_books.py:  python3 eat_books.py [a c d g]   (seconds each). Times come from the reel file, so a new word list needs a new bake"""
import os, sys, math, time
os.environ['VERT'] = '1'; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + '/../../reels_motion', H + '/../../lab', H + '/..']
import numpy as np
import vert as V; V.load('books'); import r_books as B, eat_words as E
pulse = lambda t, a, d: a < t < a + d; ease = B.ease
def flow(b, t, a, d, n):
    """n letters, evenly from a to a+d"""
    k = b.__dict__.setdefault('_k', {}); want = int(n * min(1, max(0, (t - a) / d))); got = k.get(a, 0); want > got and b.gulp(want - got); k[a] = max(got, want)
def a():
    b = E.Belly(B.NA, 150, 1900, -250, 330, 23., 74, seat=(B.NA[0], -250))
    def each(b, t):
        if t < -1.2: flow(b, t, -2.6, 1.2, 70)
        for x in B.BITES: flow(b, t, x + .38, .30, 42)
        b.gx = 1500 * math.sin(t * 26) * any(pulse(t, x + .1, .5) for x in B.BITES)
    b.run(B.tB + .1, each, 'eat_a', 2.8)
def c():
    b = E.Belly(B.NC, 260, 5000, 2130, 620, seed=2, seat=(B.NC[0], 2130)); T0 = B.tC
    def each(b, t):
        T = T0 + t; flow(b, t, -2.6, 1.0, 190); flow(b, t, B.tDi - T0 + .28, .34, 250); m = B.E_mem(T); b.neck = B.NC + (0, -46 * m * (1 - ease((T - B.tSo - .30) / .16)) + 22 * math.exp(-max(0, T - B.tSo - .46) * 6) * (T > B.tSo + .46) * math.sin((T - B.tSo - .46) * 22))
        b.grav = 3200 + 9000 * pulse(T, B.tSo + .46, .06) - 9500 * pulse(T, B.tSo + .54, .07); b.gx = 5200 * math.sin((T - B.tDi) * 17) * pulse(T, B.tDi + .45, .5)
    b.run(B.tD - T0 + .1, each, 'eat_c', 2.8)
def d():
    b = E.Belly(B.ND, 250, 5400, 2150, 900, seed=3, seat=(B.ND[0], 2150)); T0 = B.tD
    def each(b, t):
        T = T0 + t; flow(b, t, -2.8, 1.2, 380); flow(b, t, B.tEat0 - T0 + .4, B.tEat1 - B.tEat0 - .1, 380); b.per = 5400 + 800 * ease((T - B.tEat0) / 2.6)
        for x in B.tSay:
            if pulse(T, x + .02, .5): b.up(2)
            b.push = [(B.ND[0] - 900, 1200, 160)] if 0 else []
        sh = ease((T - B.tShake[0]) / .15) * (1 - ease((T - B.tShake[1]) / .2)); w = math.sin((T - B.tShake[0]) * 14); b.gx = 14000 * w * sh; b.grav = 3200 - 5200 * sh * abs(math.cos((T - B.tShake[0]) * 14)); b.neck = B.ND + (26 * w * sh, 0)
    b.run(B.tF - T0 + .1, each, 'eat_d', 3.)
def g():
    b = E.Belly(B.pose_g(B.tH)[0], 250, 5700, 2150, 640, seed=5, seat=(2860, 2150)); T0 = B.tH; B.surface()
    def each(b, t):
        T = T0 + t; flow(b, t, -2.8, 1.2, 560); n, S, ti = B.pose_g(max(T, T0)); b.neck = n; b.wide = 250 * S / 400; b.hf = B.heights(max(T, T0)); f = ease((T - B.tPour) / (B.tEmpty - .45 - B.tPour)); f2 = ease((T - B.tEmpty + .5) / .75); b.air = .92 - .44 * f2; b.per = 5700 - 1300 * f - 1700 * f2; b.seat = (2860 + (n[0] - 2860) * f2, 2150 + (n[1] + 800 - 2150) * f2)
        b.gx = 5000 * math.sin(T * 34) * pulse(T, B.tOut, B.tPour - B.tOut)
        if B.tPour + .05 < T < B.tEmpty - .3: m = B.mouth_g(T)[0]; b.spill(math.ceil(560 / ((B.tEmpty - .5 - B.tPour) * B.F)), m, (-240, 1000), 42)
    b.run(B.END - T0 + .1, each, 'eat_g', 3.)
if __name__ == '__main__':
    for n in sys.argv[1:] or 'acdg': t = time.time(); globals()[n](); print(round(time.time() - t, 1), 's')
