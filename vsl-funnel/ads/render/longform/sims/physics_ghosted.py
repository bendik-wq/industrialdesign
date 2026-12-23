"""Bakes for the reel r_ghosted.py. Plain python (numpy + gcc), about a second each:  python3 physics_ghosted.py [name ...]"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../reels_motion']
import math, numpy as np, vert as V; V.load('ghosted')
import physics as P, r_ghosted as G; from physics import A, World, Peg; from motion import ease, seg, F
def machine(w, slack, tie=None, hand=None, gap=.1):
    """his hand, over the wheel, to the shop -> the rope"""
    C, R = G.WC, G.WR + .05; arc = [C + R * A((math.cos(a), 0, math.sin(a))) for a in np.linspace(math.pi, math.pi * .45, 14)]; r = w.rope([G.HANDP] + arc + [G.TIE], gap, slack=slack); w.pin(r['ids'][0], hand or (lambda t: G.HANDP)); w.pin(r['ids'][-1], tie or (lambda t: G.TIE)); w.capsule(C, C + (0, .001, 0), G.WR, mu=.02, e=0); return r
def turn(X, r):
    """wheel angle = line that has run over its top (radians)"""
    n = len(r['ids']); Q = X[:, r['ids']]; L = r['l'].mean(); o = []
    for q in Q: d = np.linalg.norm(q - (G.WC + (0, 0, G.WR)), axis=1); j = min(max(1, int(d.argmin())), n - 2); a, b = q[j - 1][0], q[j + 1][0]; u = (G.WC[0] - q[j][0]) / max(1e-3, (b - a) / 2); o.append((j + np.clip(u, -1, 1)) * L)
    o = np.array(o); k = np.hanning(7); return (np.convolve(np.pad(o - o[0], 3, 'edge'), k / k.sum(), 'valid')) / G.WR
def ten():
    t0 = G.tAway - .24; N = 10; slot = np.linspace(-2.85, 2.5, N)
    def make(p):
        w = World(g=20, drag=.6); up, d = p[N], p[N + 1]; flick = lambda t: G.TIE + A((0, 0, up * math.sin(math.pi * (t - t0) / d) if t0 < t < t0 + d else 0.)); r = machine(w, 1.006, flick); w.pg, w.b = [], []
        for i, a in enumerate(G.FALL): b = w.body('phone', (p[i], .6, 7.9 if a > 0 else 6.75), .86, t0=a - .1 if a > 0 else 0, v=(0, 0, -3.5 if a > 0 else 0), mu=.9, mass=.45); w.b.append(b); w.pg.append(Peg(w, (b[0], b[4]), r, tear=p[N + 2] if i > 6 else 80., comp=1e-5))
        w.rr = r; w.run(G.CUT1 + .3, lambda w, t: [p(w) for p in w.pg]); return w
    def score(w):
        f = int((t0 - .1) * F); X = w.X[f]; up = [X[b[3]][2] - X[b[0]][2] + X[b[7]][2] - X[b[4]][2] for b in w.b]; on = sum(all(p.on) for p in w.pg); xs = A([X[b].mean(0)[0] for b in w.b]); g = [int((t0 + a) * F) for a in (.35, .6, .85)]; h = A([[w.X[k][b].mean(0) for b in w.b] for k in g]); fly = sum(min(1.4, max(0, h[0][i][2] - 7.)) + min(1.5, max(0, abs(h[2][i][2] - 6.4) - .6)) for i in (7, 8, 9)); stay = -np.maximum(0, abs(h[:, :7, 2] - h[:1, :7, 2]) - .3).sum() * 2
        return on * 2 + sum(up) * 1.5 - np.abs(xs - slot).sum() * 1.5 + fly * 2.5 + stay - 3 * np.maximum(0, h[:, :, 2] - 8.6).sum()
    w = P.cast(make, score, np.r_[slot, 1.2, .16, 1.], np.r_[[.12] * N, .4, .03, .4], 260); w.save('ph_ten', turn=turn(w.X, w.rr)); print(np.round(w.p_, 2))
if __name__ == '__main__':
    for n in sys.argv[1:] or ['ten']: globals()[n]()
