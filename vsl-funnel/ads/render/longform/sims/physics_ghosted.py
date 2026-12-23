"""Bakes for the reel r_ghosted.py. Plain python (numpy + gcc), about a second each:  python3 physics_ghosted.py [name ...]"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../reels_motion']
import math, numpy as np, vert as V; V.load('ghosted')
import physics as P, r_ghosted as G; from physics import A, World, Peg; from motion import ease, seg, F
def machine(w, slack, tie=None, hand=None, gap=.1):
    """his hand, over the wheel, to the shop -> the rope, laid the way it would hang"""
    C, R = G.WC, G.WR + .055; arc = [C + R * A((math.cos(a), 0, math.sin(a))) for a in np.linspace(math.pi, math.pi * .5, 14)]; tie, hand = tie or (lambda t: G.TIE), hand or (lambda t: G.HANDP); r = w.rope([hand(0.)] + arc + list(P.hang(arc[-1], tie(0.), slack, 40)[1:]), gap); w.pin(r['ids'][0], hand); w.pin(r['ids'][-1], tie); w.capsule(C, C + (0, .001, 0), G.WR, mu=.02, e=0); return r
def turn(X, r):
    """wheel angle = line that has run over its top (radians)"""
    n = len(r['ids']); Q = X[:, r['ids']]; L = r['l'].mean(); o = []
    for q in Q: d = np.linalg.norm(q - (G.WC + (0, 0, G.WR)), axis=1); j = min(max(1, int(d.argmin())), n - 2); a, b = q[j - 1][0], q[j + 1][0]; u = (G.WC[0] - q[j][0]) / max(1e-3, (b - a) / 2); o.append((j + np.clip(u, -1, 1)) * L)
    o = np.array(o); k = np.hanning(7); return (np.convolve(np.pad(o - o[0], 3, 'edge'), k / k.sum(), 'valid')) / G.WR
LOG = P.WORK + '/cast.json'
def LAST(k, d): import json; q = json.load(open(LOG)) if os.path.exists(LOG) else {}; return A(q[k]) if k in q else d
def KEEP(k, v): import json; q = json.load(open(LOG)) if os.path.exists(LOG) else {}; q[k] = [float(z) for z in v]; json.dump(q, open(LOG, 'w'))
def ten():
    H = G.PRE; t0 = G.tAway - .2 + H; N = 10; pull = lambda t: G.HANDP - A((0, 0, sum(.55 * ease(seg(t, a, .16)) * (1 - ease(seg(t, a + .3, .3))) for a in A(G.TUG) + H))); slot = np.linspace(-2.8, 2.4, N)
    def make(p, q=None, sec=t0):
        w = World(g=20, drag=.4); up, d, gap = (.95, .17, .08) if q is not None else (0, .17, .08); flick = lambda t: G.TIE + A((0, 0, up * math.sin(math.pi * (t - t0) / d) if t0 < t < t0 + d else 0.)); r = machine(w, 1.05, flick, pull); w.pg, w.b = [], []; w.out = [0] * N
        for i, a in enumerate(G.FALL): b = w.body('phone', (p[i], .6, 7.9 if a > 0 else 6.85), .86, t0=a - .1 + H if a > 0 else .55, v=(0, 0, -3.5 if a > 0 else 0), mu=.9, mass=.45); w.b.append(b); w.pg.append(Peg(w, (b[0], b[4]), r, tear=80., comp=1e-5))
        def each(w, t):
            for p in w.pg: p(w)
            for k, i in enumerate((9, 8, 7)):                                    # the owner whips the line: as the wave passes under each of the three it loses its grip
                if up and not w.out[i] and t >= t0 + d * .35 + gap * k: w.pg[i].free(w); w.out[i] = 1; w.x[w.b[i], 1] -= .45; w.v[w.b[i]] = w.v[w.b[i]] * .3 + (q[k], 0, q[3 + k]); m = w.x[w.b[i]].mean(0); w.v[w.b[i]] += np.stack([-(w.x[w.b[i]] - m)[:, 2], 0 * w.x[w.b[i]][:, 0], (w.x[w.b[i]] - m)[:, 0]], 1) * q[6 + k]
        w.rr = r; q is not None and w.man(-H, mu=.35, e=.45, since=t0); w.run(sec, each); return w
    def land(w):
        X = w.X[int((t0 - .1) * F)]; up = [X[b[3]][2] - X[b[0]][2] + X[b[7]][2] - X[b[4]][2] for b in w.b]; on = sum(all(p.on) for p in w.pg); xs = A([X[b].mean(0)[0] for b in w.b]); return on * 2 + sum(up) * 1.5 - np.abs(xs - slot).sum() * 1.5
    old = LAST('ten_land3', slot); a = P.cast(make, land, old, .12, 220 if old is slot else 1); KEEP('ten_land3', a.p_)
    P.outlines(t0 - .1 - H, G.CUT1 + .6)
    def kick(w):
        sc = 0.
        for k, i in enumerate((9, 8, 7)):
            c = w.X[:, w.b[i]].mean(1); hit = None
            for f in range(int((t0 + .3) * F), len(c)):
                fd, (x0, z0, ce), _ = P.outline_field(f / F - H); u, v = int((c[f, 0] - x0) / ce), int((z0 - c[f, 2]) / ce)
                if 0 <= u < fd.shape[1] and 0 <= v < fd.shape[0] and fd[v, u] < .42: hit = f; break
            top = c[int(t0 * F):, 2].max(); 
            if hit is None or c[hit, 2] < .2: sc -= 6 + (0 if hit is None else .5 * (0.2 - c[hit, 2])); continue
            sc -= 5 * abs(hit / F - H - G.BONK[k]); q = w.X[min(hit + 14, len(c) - 1), w.b[i]].mean(0); sc += .4 * (q[2] < c[hit, 2]) - .3 * abs(c[hit, 0] - (.7, -.3, .3)[k])
        return sc
    w = P.cast(lambda q: make(a.p_, q, G.CUT1 + .3 + H), kick, (-1.6, -1.7, -.7, 8., 11., 20., 3., -4., 4.), (.6, .6, .6, .9, .9, .9, 3, 3, 3), 150); w.save('ph_ten', turn=turn(w.X, w.rr)); print(np.round(w.p_, 2), G.BONK)
def rain(w, g, times, xs, kinds, z=8.4, v=-6., size=.92, y=.6, mass=.8, mu=.5):
    for a, x, k in zip(times, xs, kinds): w.body(k, (x, y if y > .5 else (.1 if x < 0 else 1.15), z), size * g.uniform(.94, 1.06), ang=g.uniform(-.5, .5) + (1.57 if k == 'phone' and g.random() < .5 else 0), t0=a, v=(g.uniform(-.8, .8), 0, v), spin=g.uniform(-3, 3), mass=mass, mu=mu)
def pile():
    """make the calls / send the emails / do the text / more, more, more: the line pays out over the wheel as the weight comes on and drags the shop over; the rest lands on his real shoulders"""
    g = np.random.default_rng(5); o = G.S4 - G.PRE; T = lambda a: a - o; w = World(g=20, drag=.5, sub=36); r = machine(w, 1.02, lambda t: G.tie(G.tip4(o + t))); K = ['phone', 'mail', 'bubble']; Z = 1.04
    for word, k in ((G.wCalls, 'phone'), (G.wMails, 'mail'), (G.wText, 'bubble')): rain(w, g, T(word) - .28 + np.arange(4) * .07, np.linspace(-1.9, 1.7, 4) + g.normal(0, .1, 4), [k] * 4, size=Z)
    much, can = T(G.wMuch), T(G.wCan); rain(w, g, much + np.linspace(0, 1, 11) ** .8 * (can - much), g.uniform(-2.0, 1.7, 11), [K[i % 3] for i in range(11)], size=Z); rain(w, g, much + .3 + np.linspace(0, 1, 7) * (can - much), np.where(np.arange(7) % 2, 1, -1) * g.uniform(3.5, 4.7, 7), [K[i % 3] for i in range(7)], y=.05, size=Z)
    for m, n, n2 in zip(G.wMore, (3, 4, 5), (7, 7, 9)): rain(w, g, T(m) - .3 + np.sort(g.uniform(0, .26, n)), g.uniform(-1.9, 1.5, n), [K[i] for i in g.integers(0, 3, n)], z=8.6, size=Z); rain(w, g, T(m) - .26 + np.sort(g.uniform(0, .26, n2)), np.where(np.arange(n2) % 2, 1, -1) * g.uniform(3.2, 4.8, n2), [K[i] for i in g.integers(0, 3, n2)], z=8.6, y=.05, size=Z)
    for s in (-1, 1): w.plane((s * 5.5, 0, 0), (-s, 0, 0), mu=.1)
    P.outlines(o, G.S5 + .6); w.man(o, mu=.55, e=.1); L0 = r['l'].copy(); n = len(L0); iw = int(np.argmin([np.linalg.norm(A(w.p['x'][i]) - G.WC - (0, 0, G.WR)) for i in r['ids']])); more = lambda t: .30 * ease(seg(t, T(G.wCalls), G.S5 - G.wCalls))
    def each(w, t): w.rl[iw:n] = L0[iw:] * (1 + more(t))
    w.run(G.S5 - o + .5, each); w.save('ph_pile', turn=-A([more(f / F) for f in range(len(w.X))]) * L0[iw:].sum() / G.WR); return w
def head():
    """seventeen calls thrown into an open head; the take in which none misses and they lie calmest"""
    o = G.S5; K = ['phone', 'mail', 'bubble']; C = lambda Q: [G.HO + A((x * G.HS, 0, z * G.HS)) for x, z in Q]
    def make(p):
        g = np.random.default_rng(3); w = World(g=20, drag=.3, sub=36); wall = C(G.FACE_[18:]) + [None] + C(G.SKULL_[10:]); [w.capsule(a, b, .05, mu=.25, e=.1) for a, b in zip(wall, wall[1:]) if a is not None and b is not None]; w.box(G.HO + (0, 0, -1.62 * G.HS), (4.2, 1, .9), mu=.6)
        for i, h in enumerate(G.HITS): w.body(K[i % 3], (G.HO[0] + p[i], .6, 8.9), .93, ang=p[17 + i], t0=max(0, h - o - .20), v=(0, 0, -8), spin=p[17 + i] * 3, mu=.4)
        w.run(G.S5b - o + .3); return w
    def score(w): c = A([w.X[-8, b[0]:b[0] + b[1]].mean(0) for b in w.meta['bodies']]) - G.HO; inn = (abs(c[:, 0] - .1) < 2.) & (c[:, 2] > -2.2 * G.HS); return inn.sum() * 3 - max(0, c[:, 2].max() - 1.05 * G.HS) * 4 - max(0, .7 * G.HS - c[:, 2].max()) * 2
    w = P.cast(make, score, np.r_[A([(-.55, .3, -.1, .6)[i % 4] for i in range(17)]), np.zeros(17)], np.r_[[.25] * 17, [.5] * 17], 120); w.save('ph_head'); return w
def ghost():
    """ghosted: the owner lets the line go; three months of calls gather in the slack; then he picks up and the line snaps straight"""
    g = np.random.default_rng(8); H = G.PRE; o = G.S6 - H; T = lambda a: a - o; w = World(g=20, drag=.35, sub=40, maxv=22); r = machine(w, 1.03); K = ['phone', 'mail', 'bubble']; Z = 1.04; pg = []
    for i, x in enumerate(np.linspace(-1.9, 1.5, 4)): b = w.body(K[i % 3], (x, .6, 6.55 if i % 3 else 6.75), Z, t0=.45, mu=.8, mass=.8); pg.append(Peg(w, (b[0], b[len(b) // 2]), r, tear=60., comp=1e-5))
    for m in G.MOONS: rain(w, g, T(m) + np.linspace(.18, .55, 4), g.permutation(np.linspace(-1.2, 1.0, 4)), [K[i] for i in g.permutation(3)] + ['phone'], size=Z, z=8.8, v=-8)
    L0 = r['l'].copy(); n = len(L0); iw = int(np.argmin([np.linalg.norm(A(w.p['x'][i]) - G.WC - (0, 0, G.WR)) for i in r['ids']])); let, snap = T(G.LET), T(G.SNAP)
    more = lambda t: .74 * ease(seg(t, let, 1.1)) - .78 * min(1, max(0, (t - snap) / .16)) ** 1.3
    def each(w, t):
        w.rl[iw:n] = L0[iw:] * (1 + more(t)); [p(w) for p in pg]
        if t > snap - .05: [p.free(w) for p in pg]
        if T(G.SHIVER) < t < snap: w.v[r['ids'][iw + 6:-3], 2] += 2.2 * math.sin(t * 95) * ease(seg(t, T(G.SHIVER), .3)) * np.sin(np.linspace(0, 9, len(r['ids'][iw + 6:-3])))      # all of a sudden the line trembles
    w.run(G.S7 - o + 1.2, each); w.save('ph_ghost', turn=-A([more(f / F) for f in range(len(w.X))]) * L0[iw:].sum() / G.WR); X = w.X[:, [i for b in w.meta['bodies'] for i in range(b[0], b[0] + b[1])]]; f = int(snap * F); print('height after the snap', [round(float(np.median(X[f + k, :, 2])), 1) for k in (0, 3, 6, 10, 15, 20, 26, 32)], 'top', X[f:, :, 2].max().round(1)); return w
def owner():
    """everything that flew up comes down on him"""
    g = np.random.default_rng(12); o = G.S7 - .2; T = lambda a: a - o; w = World(g=20, drag=.3, sub=36); K = ['phone', 'mail', 'bubble']; Z = 1.12; F0 = G.OWN; h = G.OWN_HEAD
    w.plane((0, 0, F0[2] - .02), (0, 0, 1), mu=.7); w.capsule(h, h + (0, 0, .01), G.OWN_R + .03, mu=.25, e=.35); w.capsule(F0 + (0, 0, .4), h - (0, 0, G.OWN_R + .1), .16, mu=.3); [w.plane((s * 5.6, 0, 0), (-s, 0, 0), mu=.1) for s in (-1, 1)]
    w1 = T(G.S7) + .30 + np.sort(g.uniform(0, .5, 17)); rain(w, g, w1, g.uniform(-3.8, 3.8, 17), [K[i] for i in g.integers(0, 3, 17)], size=Z, z=8.9, v=-3, mu=.6)
    for word, n in ((G.W_('spam', G.S6), 2), (G.W_('calling', G.S6), 3), (G.W_('me', G.S6), 1)): rain(w, g, np.full(n, T(word) - .33) + g.uniform(0, .05, n), F0[0] + np.linspace(-.35, .35, n) if n > 1 else [F0[0]], ['phone'] * n, size=Z, z=9.2, v=-5)
    a, b = T(G.W_('past', G.S6)) - .4, T(G.S6b) - .35; rain(w, g, np.sort(g.uniform(a, b, 36)), g.uniform(-4.9, 4.9, 36), [K[i] for i in g.integers(0, 3, 36)], size=Z, z=9., v=-7, mu=.6)
    w.run(G.S6b - o + .3); w.save('ph_owner'); return w
def soft():
    """GO AWAY lands on the call; the call folds up and springs back. rubber = the same solver with weak shape memory"""
    o = G.S8 - G.PRE; T = lambda a: a - o; w = World(g=22, drag=.25, sub=40); r = w.rope(P.hang((-5.6, .6, 4.3), (5.6, .6, 4.3), 1.01, 60), .1, r=.06, mass=.9); w.pin(r['ids'][0], lambda t: (-5.6, .6, 4.3)); w.pin(r['ids'][-1], lambda t: (5.6, .6, 4.3))
    nx, nz, sx, sz = 5, 8, 1.24, 2.3; gid = w.group(); I = A([[w.add(((i / (nx - 1) - .5) * sx, .6, 4.55 + j / (nz - 1) * sz), .17, .35, gid, mu=.9) for j in range(nz)] for i in range(nx)]); R = A([w.p['x'][i] for i in I.ravel()]); w.cl.append(dict(ids=list(I.ravel()), r=R - R.mean(0), k=.030)); w.meta['soft'] = int(I[0, 0]); w.areas.append((list(I[:, 0]) + list(I[-1, 1:]) + list(I[-2::-1, -1]) + list(I[0, -2:0:-1]), sx * sz, 2e-6))
    for i in range(nx):
        for j in range(nz):
            for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)):
                if i + a < nx and 0 <= j + b < nz: w.link(I[i, j], I[i + a, j + b], 4e-5)
    B = [w.body('slab', (x, .6, 9.6), 1., ang=an, t0=T(a) - .30, v=(0, 0, -9), mass=4.2, mu=.5) for a, x, an in ((G.HARD[0], .05, .05), (G.HARD[1], -.05, -.06))]; foot = [w.link(I[i, 0], r['ids'][len(r['ids']) // 2 - 6 + 3 * i], 1e-6) for i in range(nx)]
    def each(w, t):
        for b, a in zip(B, G.HARD):
            x = t - T(a)
            if .26 < x < .26 + 1.5 / F: w.v[b] += ((2.6 if a == G.HARD[0] else -2.8), 0, 13.); m = w.x[b].mean(0); q = w.x[b] - m; w.v[b] += np.stack([-q[:, 2], 0 * q[:, 0], q[:, 0]], 1) * (-3.2 if a == G.HARD[0] else 3.4); w.x[b, 1] -= .4
    w.run(G.S8b - o + .4, each); w.save('ph_soft', soft=A([w.meta['soft'], nx, nz])); return w
at_ = V.at
if __name__ == '__main__':
    for n in sys.argv[1:] or ['ten']: globals()[n]()
