"""Bakes for the reel r_ghosted.py. Plain python (numpy + gcc), about a second each:  python3 physics_ghosted.py [name ...]"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../reels_motion']
import math, numpy as np, vert as V; V.load('ghosted')
import physics as P, r_ghosted as G; from physics import A, World, Peg; from motion import ease, seg, F
KS = .002                                                                  # how strongly the rubber call remembers its shape, per small step
def machine(w, slack, tie=None, hand=None, gap=.1):
    """his hand, over the wheel, to the shop -> the rope, laid the way it would hang"""
    C, R = G.WC, G.WR + .055; arc = [C + R * A((math.cos(a), 0, math.sin(a))) for a in np.linspace(math.pi, math.pi * .5, 14)]; tie, hand = tie or (lambda t: G.TIE), hand or (lambda t: G.HANDP); r = w.rope([hand(0.)] + arc + list(P.hang(arc[-1], tie(0.), slack, 40)[1:]), gap); w.pin(r['ids'][0], hand); w.pin(r['ids'][-1], tie); w.capsule(C, C + (0, .001, 0), G.WR, mu=.02, e=0); return r
def turn(X, r):
    """wheel angle = line that has run over its top (radians)"""
    n = len(r['ids']); Q = X[:, r['ids']]; L = r['l'].mean(); o = []
    for q in Q: d = np.linalg.norm(q - (G.WC + (0, 0, G.WR)), axis=1); j = min(max(1, int(d.argmin())), n - 2); a, b = q[j - 1][0], q[j + 1][0]; u = (G.WC[0] - q[j][0]) / max(1e-3, (b - a) / 2); o.append((j + np.clip(u, -1, 1)) * L)
    o = np.array(o); k = np.hanning(7); return (np.convolve(np.pad(o - o[0], 3, 'edge'), k / k.sum(), 'valid')) / G.WR
LOG = P.WORK + '/cast.json'
WON = dict(ten_land5=[-2.725485782067907, -1.4682420848619488, -1.9354702585905692, -1.8210833927017152, -0.5617333560047917, 0.011612140932827336, 0.5277532192844405, 1.4334819642540493, 1.5646464481688835, 2.4253054633400035], ten_kick2=[-2.809336211467055, -2.812126211160593, -0.13178596786722913, 3.401841853226794, 13.41291459574676, 24.67768871967393, -1.8780486211760843, -5.39573303043689, 10.186645255208902], head6=[-0.55, 0.2762338119276598, -0.2788708380213754, -0.6180409262051522, -0.55, 0.41751839284558256, 0.4509357231434672, 0.9078013130170037, -0.5205895839025555, 0.35506990942250416, -0.3025642003246395, 0.7320115973096518, -0.575934767564944, 0.7233907246117897, -0.7295419338400313, 0.35306186433927556, -0.37308191845673633, -0.02719260815843256, 0.0, 0.6776336901377404, -0.7122674906905498, 0.8882012558572958, -0.4323765377662988, 0.8183105449611022, 0.8129413125453686, 0.8688157806785965, -0.48327451207997546, 0.36092243503574395, -0.29752178668377044, 0.9915854626676142, -0.4698731388829114, -0.7254025488642883, 0.1721345515226112, 0.0], ghost_load2=[-0.7259257434412472, -1.5700905455846343, -1.568133529628241, 0.6099265265659365, -1.335672412759981, 0.35694180065118003, -1.06083361822929, 1.1622446496154801, -0.33558385644255073, -1.6664052943741237, -0.058978589351880356, -0.16919778948278474, -1.7545543760685949, 0.4233722353532711, 0.18286999937103726, -1.1859610119292459, -1.303383502317017, 0.40317644954361564, 0.2516413838078291, 0.2923580559487605])      # the winning takes, every digit matters (a stack is chaotic); FRESH=1 casts again after words or sizes have changed
def LAST(k, d): import json; q = {**WON, **(json.load(open(LOG)) if os.path.exists(LOG) else {})}; return A(q[k]) if k in q and not os.environ.get('FRESH') else d          # winning takes are remembered; FRESH=1 casts again after words or sizes have changed
def KEEP(k, v): import json; q = json.load(open(LOG)) if os.path.exists(LOG) else {}; q[k] = [float(z) for z in v]; json.dump(q, open(LOG, 'w'))
def ten():
    H = G.PRE; t0 = G.tAway - .2 + H; N = 10; pull = lambda t: G.HANDP - A((0, 0, sum(.55 * ease(seg(t, a, .16)) * (1 - ease(seg(t, a + .3, .3))) for a in A(G.TUG) + H))); slot = np.linspace(-2.8, 2.4, N)
    def make(p, q=None, sec=t0):
        w = World(g=20, drag=.4, sleep=.9); up, d, gap = (.95, .17, .08) if q is not None else (0, .17, .08); flick = lambda t: G.TIE + A((0, 0, up * math.sin(math.pi * (t - t0) / d) if t0 < t < t0 + d else 0.)); r = machine(w, 1.05, flick, pull); w.pg, w.b = [], []; w.out = [0] * N
        for i, a in enumerate(G.FALL): b = w.body('phone', (p[i], .6, 10.5 if a > 0 else 6.85), .86, t0=a - .42 + H if a > 0 else .55, v=(0, 0, -7 if a > 0 else 0), mu=.9, mass=.45); w.b.append(b); w.pg.append(Peg(w, (b[0], b[4]), r, tear=80., comp=1e-5))
        def each(w, t):
            w.maxv = 7. if t < t0 else 40.
            for p in w.pg: p(w)
            for k, i in enumerate((9, 8, 7)):                                    # the owner whips the line: as the wave passes under each of the three it loses its grip
                if up and not w.out[i] and t >= t0 + d * .35 + gap * k: w.pg[i].free(w); w.out[i] = 1; w.x[w.b[i], 1] -= .42 + .27 * k; w.v[w.b[i]] = w.v[w.b[i]] * .3 + (q[k], 0, q[3 + k]); m = w.x[w.b[i]].mean(0); w.v[w.b[i]] += np.stack([-(w.x[w.b[i]] - m)[:, 2], 0 * w.x[w.b[i]][:, 0], (w.x[w.b[i]] - m)[:, 0]], 1) * q[6 + k]
        w.rr = r; q is not None and w.man(-H, mu=.35, e=.45, since=t0); w.run(sec, each); return w
    def land(w):
        X = w.X[int((t0 - .1) * F)]; up = [X[b[3]][2] - X[b[0]][2] + X[b[7]][2] - X[b[4]][2] for b in w.b]; on = sum(all(p.on) for p in w.pg); xs = A([X[b].mean(0)[0] for b in w.b]); return on * 2 + sum(up) * 1.5 - np.abs(xs - slot).sum() * 1.5
    old = LAST('ten_land5', slot); a = P.cast(make, land, old, .12, 220 if old is slot else 1); KEEP('ten_land5', a.p_)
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
    w = P.cast(lambda q: make(a.p_, q, G.CUT1 + .3 + H), kick, LAST('ten_kick2', A((-1.3, -1.5, -.5, 7.6, 12.2, 20., 3., -4., 4.))), (.35, .35, .35, .6, .6, .8, 3, 3, 3), 1 if len(LAST('ten_kick2', [])) else 170); KEEP('ten_kick2', w.p_); w.save('ph_ten', turn=turn(w.X, w.rr)); print(np.round(w.p_, 2), G.BONK)
def rain(w, g, times, xs, kinds, z=8.4, v=-6., size=.92, y=.6, mass=.8, mu=.5):
    """things that are at height z at these times. They start above the picture (its top edge is 9.6), so nothing ever pops into view"""
    G0 = -w.g[2]; top = 10.5; v0 = 2.; dt = (-v0 + math.sqrt(v0 * v0 + 2 * G0 * max(.01, top - z))) / G0; times, z, v = np.asarray(times) - dt, top, -v0
    for a, x, k in zip(times, xs, kinds): w.body(k, (x, y if y > .5 else (.1 if x < 0 else 1.15), z), size * g.uniform(.94, 1.06), ang=g.uniform(-.5, .5) + (1.57 if k == 'phone' and g.random() < .5 else 0), t0=a, v=(g.uniform(-.8, .8), 0, v), spin=g.uniform(-3, 3), mass=mass, mu=mu)
def pile():
    """make the calls / send the emails / do the text / more, more, more. Twenty-five things and no more: after that it is the line that gives, step by step, and drags the shop over. Four land on his real shoulders"""
    g = np.random.default_rng(5); o = G.S4 - G.PRE; T = lambda a: a - o; w = World(g=20, drag=.5, sub=36, sleep=1.0, maxv=9.); r = machine(w, 1.02, lambda t: G.tie4(o + t), lambda t: G.HANDP - A((0, 0, 24 * max(0, o + t - G.OVER - .12) ** 2))); K = ['phone', 'mail', 'bubble']; Z = 1.08
    for word, k in ((G.wCalls, 'phone'), (G.wMails, 'mail'), (G.wText, 'bubble')): rain(w, g, T(word) - .28 + np.arange(4) * .07, np.linspace(-1.45, 1.9, 4) + g.normal(0, .1, 4), [k] * 4, size=Z)
    much, can = T(G.wMuch), T(G.wCan); rain(w, g, much + np.linspace(0, 1, 5) * (can - much), A([-.9, 1.1, -1.6, .3, 1.5]), [K[i % 3] for i in range(5)], size=Z); rain(w, g, much + A([.35, .62]), [4.1, -4.35], ['mail', 'phone'], y=.05, size=Z)
    for m, X_, k in ((G.wMore[0], (-1.1, .8, -4.2), ('phone', 'bubble', 'mail')), (G.wMore[1], (.2, -.7, 4.3), ('mail', 'phone', 'bubble'))): rain(w, g, T(m) - .26 + A([0, .07, .03]), X_[:2] + X_[2:], k, z=8.6, size=Z, y=.6) if False else [rain(w, g, [T(m) - .26 + .06 * j], [x], [kk], z=8.6, size=Z, y=.05 if abs(x) > 3 else .6) for j, (x, kk) in enumerate(zip(X_, k))]
    for s in (-1, 1): w.plane((s * 5.5, 0, 0), (-s, 0, 0), mu=.1)
    P.outlines(o, G.OVER + .2); w.man(o, mu=.55, e=.1, since=G.PRE); L0 = r['l'].copy(); n = len(L0); iw = int(np.argmin([np.linalg.norm(A(w.p['x'][i]) - G.WC - (0, 0, G.WR)) for i in r["ids"]]))
    def each(w, t):
        w.rl[iw:n] = L0[iw:] * (1 + G.pay4(o + t))
        if t > T(G.OVER): w.sdf = None; w.g[2] = -44; w.drag = .05; w.walls = []; w.maxv = 40.                                                               # the shop goes over the edge and takes everything with it
    w.run(G.S5 - o + .9, each); w.save('ph_pile', turn=-A([G.pay4(o + f / F) for f in range(len(w.X))]) * L0[iw:].sum() / G.WR); print(len(w.meta['bodies']), 'things'); return w
def head():
    """seventeen calls thrown into an open head; the take in which none misses and they lie calmest"""
    o = G.S5; K = ['phone', 'mail', 'bubble']; C = lambda Q: [G.HO + A((x * G.HS, 0, z * G.HS)) for x, z in Q]
    def make(p):
        g = np.random.default_rng(3); w = World(g=20, drag=.3, sub=36, sleep=1.0, maxv=9.5); wall = C(G.FACE_[18:]) + [None] + C(G.SKULL_[10:]); [w.capsule(a, b, .05, mu=.25, e=.1) for a, b in zip(wall, wall[1:]) if a is not None and b is not None]; w.box(G.HO + (0, 0, -1.62 * G.HS), (4.2, 1, .9), mu=.6); [w.capsule(*C([(x, 1.12), (x + d, 6.)]), .05, mu=.1, e=.1) for x, d in ((-1.38, -.25), (1.60, .25))]      # (an unseen funnel above the open head: seventeen go in, seventeen stay in)
        for i, h in enumerate(G.HITS): w.body(K[i % 3], (G.HO[0] + p[i], .6, 10.6), .87, ang=p[17 + i], t0=max(0, h - o - .36), v=(0, 0, -6), spin=p[17 + i] * 3, mu=.4)
        w.run(G.S5b - o + .3); return w
    import cv2; ring_ = np.float32(np.r_[G.FACE_, G.LID_, G.SKULL_[::-1]])
    def score(w):
        """all seventeen inside the closed head at the end, and none of them ever out in front of the face"""
        B = w.meta['bodies']; c = A([w.X[-8, b[0]:b[0] + b[1]].mean(0) for b in B]) - G.HO; d = [cv2.pointPolygonTest(ring_, (float(q[0] / G.HS), float(q[2] / G.HS)), True) for q in c]; top = max(q[2] for q in c) / G.HS; return -3 * sum(x < 0 for x in d) - 4 * max(0, top - .95) - .5 * abs(np.mean([q[0] for q in c]) / G.HS - .15)
    p0 = np.r_[A([(-.55, .3, -.1, .6)[i % 4] for i in range(17)]), np.zeros(17)]; old = LAST('head6', p0); w = P.cast(make, score, old, np.r_[[.25] * 17, [.5] * 17], 40 if old is p0 else 1); KEEP('head6', w.p_); w.save('ph_head'); return w
def ghost():
    """one conversation, one call, one meeting lie on the line and nothing happens. Then all he sent. The owner lets the line go; it hangs dead; then he picks up and it snaps straight.
    Cast: of all the ways ten things can land on a line, the one where they stay on it and nothing stirs while the months go by"""
    o = G.S5c - G.PRE; T = lambda a: a - o; K = ['phone', 'mail', 'bubble']; n0 = 10; let, snap = T(G.LET), T(G.SNAP); more = lambda t: .68 * ease(seg(t, let, .48)) - .72 * min(1, max(0, (t - snap) / .16)) ** 1.3
    def make(p, sec=T(G.TICK[2])):
        w = World(g=20, drag=.35, sub=36, maxv=9., sleep=1.0); r = machine(w, 1.03); pg = []
        for kind, a, x, z, ij in (('bubble', G.ONE[0], -1.75, 1.45, (0, 6)), ('phone', G.ONE[1], -.05, 1.35, (0, 4)), ('chair', G.ONE[2], 1.60, 1.45, (6, 8))): b = w.body(kind, (x, .6, 11.), z, t0=T(a) - FALLT[kind], v=(0, 0, -8), mu=.9, mass=1.3); pg.append(Peg(w, (b[ij[0]], b[ij[1]]), r, tear=60., comp=1e-5))
        for i in range(n0): w.body(K[i % 3], (p[i], .6, 10.6), 1.04, ang=p[n0 + i], t0=T(G.LOAD) - .36 + .034 * i, v=(0, 0, -6.), mass=.8, mu=.85)
        L0 = r['l'].copy(); n = len(L0); iw = int(np.argmin([np.linalg.norm(A(w.p['x'][i]) - G.WC - (0, 0, G.WR)) for i in r['ids']])); top = A(w.p['x'][r['ids'][iw]]); w.pin(r['ids'][iw], lambda t: top)      # the wheel holds the line, so the slack stays where we can see it
        def each(w, t):
            w.rl[iw:n] = L0[iw:] * (1 + more(t)); [q(w) for q in pg]; w.maxv = 22. if t > snap - .1 else 9.; w.g[2] = -30. if let < t < let + .7 else -20.
            if t > snap - .05: [q.free(w) for q in pg]
            if T(G.SHIVER) < t < snap: w.v[r['ids'][iw + 6:-3], 2] += 2.2 * math.sin(t * 95) * ease(seg(t, T(G.SHIVER), .25)) * np.sin(np.linspace(0, 9, len(r['ids'][iw + 6:-3])))      # all of a sudden the line trembles
        w.run(sec, each); w.L0, w.iw = L0, iw; return w
    def score(w):
        B = w.meta['bodies']; c = A([w.X[:, b[0]:b[0] + b[1]].mean(1) for b in B]); f = int(T(G.TICK[0] - .10) * F); on = (c[:, -1, 2] > 1.9) & (abs(c[:, -1, 0]) < 2.9); stir = np.abs(np.diff(c[:, f:], axis=1)).sum((1, 2)); vis = (~on) & (c[:, f:, 2].max(1) > -6.5); return on.sum() - 2.5 * vis.sum() - .8 * np.minimum(1.5, stir[on]).sum() - 3 * max(0, c[on, -1, 2].max() - 4.95)
    p0 = np.r_[np.linspace(-1.3, 1.3, n0)[[4, 7, 1, 8, 3, 6, 0, 9, 2, 5]], np.zeros(n0)]; old = LAST('ghost_load2', p0); a = P.cast(make, score, old, np.r_[[.35] * n0, [.5] * n0], 90 if old is p0 else 1); KEEP('ghost_load2', a.p_); print(int(score(a) * 100) / 100)
    w = make(a.p_, G.S7 - o + 1.2); w.save('ph_ghost', turn=-A([more(f / F) for f in range(len(w.X))]) * w.L0[w.iw:].sum() / G.WR); X = w.X[:, [i for b in w.meta['bodies'] for i in range(b[0], b[0] + b[1])]]; f = int(snap * F); print('height after the snap', [round(float(np.median(X[f + k, :, 2])), 1) for k in (0, 3, 6, 10, 15, 20, 26, 32)])
    for j, k in enumerate(('bubble', 'phone', 'chair')): b = w.meta['bodies'][j]; vz = np.diff(w.X[:, b[0]:b[0] + b[1], 2].mean(1)); f = next(f for f in range(int(T(G.ONE[j]) * F) - 8, len(vz)) if w.X[f, b[0], 2] < 20 and vz[f] > -.12); print(k, 'touches down', round(f / F + o, 2), 'word', round(G.ONE[j], 2))
    return w
FALLT = dict(bubble=.57, phone=.56, chair=.59)
def owner():
    """everything that flew up comes down on him, the chair too"""
    g = np.random.default_rng(12); o = G.S7 - .2; T = lambda a: a - o; w = World(g=20, drag=.3, sub=36, sleep=1.0, maxv=9.5); K = ['phone', 'mail', 'bubble']; Z = 1.12; F0 = G.OWN; h = G.OWN_HEAD
    w.plane((0, 0, F0[2] - .02), (0, 0, 1), mu=.7); w.capsule(h, h + (0, 0, .01), G.OWN_R + .03, mu=.25, e=.35); w.capsule(F0 + (0, 0, .4), h - (0, 0, G.OWN_R + .1), .16, mu=.3); [w.plane((s * 5.6, 0, 0), (-s, 0, 0), mu=.1) for s in (-1, 1)]
    rain(w, g, [T(G.S7) + .42, T(G.S7) + .62], [2.7, -3.0], ['chair', 'bubble'], size=1.5, z=8.9, v=-3, mu=.7)
    w1 = T(G.S7) + .30 + np.sort(g.uniform(0, .5, 13)); rain(w, g, w1, g.uniform(-3.8, 3.8, 13), [K[i] for i in g.integers(0, 3, 13)], size=Z, z=8.9, v=-3, mu=.6)
    for word, n in ((G.W_('spam', G.S6), 2), (G.W_('calling', G.S6), 3), (G.W_('me', G.S6), 1)): rain(w, g, np.full(n, T(word) - .33) + g.uniform(0, .05, n), F0[0] + np.linspace(-.35, .35, n) if n > 1 else [F0[0]], ['phone'] * n, size=Z, z=9.2, v=-5)
    a, b = T(G.W_('past', G.S6)) - .4, T(G.S6b) - .35; rain(w, g, np.sort(g.uniform(a, b, 30)), g.uniform(-4.9, 4.9, 30), [K[i] for i in g.integers(0, 3, 30)], size=Z, z=9., v=-7, mu=.6)
    w.run(G.S6b - o + .3); w.save('ph_owner'); print(len(w.meta['bodies']), 'things'); return w
def soft():
    """GO AWAY lands on the call; the call folds up and springs back. rubber = the same solver with weak shape memory. Then the owner lets go of the line"""
    o = G.S8 - G.PRE; T = lambda a: a - o; w = World(g=22, drag=.25, sub=40); Z0 = 4.5; r = w.rope(P.hang((-5.7, .6, Z0), (5.7, .6, Z0), 1.004, 60), .1, r=.06, mass=1.2); off = T(G.OFF); w.pin(r['ids'][0], lambda t: (-5.7, .6, Z0)); w.pin(r['ids'][-1], lambda t: (5.7 - 5 * max(0, t - off) ** 2, .6, Z0 - 13 * max(0, t - off) ** 2))
    nx, nz, sx, sz = 5, 8, 1.3, 2.4; gid = w.group(); I = A([[w.add(((i / (nx - 1) - .5) * sx, .6, Z0 + .22 + j / (nz - 1) * sz), .17, .35, gid, mu=.9) for j in range(nz)] for i in range(nx)]); R = A([w.p['x'][i] for i in I.ravel()]); w.cl.append(dict(ids=list(I.ravel()), r=R - R.mean(0), k=KS)); w.meta['soft'] = int(I[0, 0]); w.areas.append((list(I[:, 0]) + list(I[-1, 1:]) + list(I[-2::-1, -1]) + list(I[0, -2:0:-1]), sx * sz, 1e-5))
    for i in range(nx):
        for j in range(nz):
            for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)):
                if i + a < nx and 0 <= j + b < nz: w.link(I[i, j], I[i + a, j + b], 5e-4)
    B = [w.body('slab', (0, .6, 9.6), 1., t0=T(a) - .50, mass=5., mu=.9) for a, _ in G.HARD]; mid = len(r['ids']) // 2; foot = [w.link(I[i, 0], r['ids'][mid - 6 + 3 * i], 1e-6) for i in range(nx)]; R0 = w.cl[1]['r']
    def slab(t, a, b, side):
        """falls, hits, presses the call flat, trembles, and is thrown off"""
        x = t - T(a); hd = b - a; top, low = Z0 + 2.95, Z0 + 1.22; an = 0.; X_ = 0.; y = .6
        if x < -.06: z = top + .3 + 8.5 * (-.06 - x) + 5 * (-.06 - x) ** 2
        elif x < .10: u = (x + .06) / .16; z = top + .3 - (top + .3 - low) * (1 - (1 - u) ** 2.2)
        elif x < hd: z = low + .10 * ease(seg(x, .16, hd - .16)) + .02 * math.sin(x * 120)
        else: u = x - hd; z = low + .10 + 14.5 * u - 8 * u * u; an = side * 4.6 * u; X_ = side * 4.4 * u; y = .6 - .45 * min(1, u / .12)
        return A((X_, y, z)), an
    for b, (a, b_), side in zip(B, G.HARD, (-1, 1, -1)):
        for i, q in zip(b, R0):
            def fn(t, q=q, a=a, b_=b_, side=side): c, an = slab(t, a, b_, side); return c + A((q[0] * math.cos(an) - q[2] * math.sin(an), 0, q[0] * math.sin(an) + q[2] * math.cos(an)))
            w.pin(i, fn)
    each = None
    w.run(G.S9 - o + .5, each); w.save('ph_soft', soft=A([w.meta['soft'], nx, nz])); X = w.X[:, w.meta['soft']:w.meta['soft'] + nx * nz]; h = X[:, :, 2].max(1) - X[:, :, 2].min(1); print('height of the call', np.round(h[int(T(G.HARD[0][0] - .1) * F):][:30:2], 2)); return w
def post():
    """letters pushed through a slot in the owner's door: real bent paper that droops, slides out, glides and piles up"""
    g = np.random.default_rng(21); o = G.S9; T = lambda a: a - o; w = World(g=14, drag=.35, sub=30, maxv=18); SX, SZ, Y = G.SLOT; w.plane((0, 0, G.DOOR_Z), (0, 0, 1), mu=.7); w.box((SX, Y + .15, SZ - .10 - 2.), (8, .3, 4.), mu=.12, r=.02); w.box((SX, Y + .15, SZ + .16 + 1.5), (8, .3, 3.), mu=.12, r=.02)
    for s in (-1, 1): w.box((SX + s * 1.75, Y + .15, SZ), (1.8, .3, .6), mu=.1)
    nu, nv, sx, sy = 5, 4, 1.42, .98; S = []
    for k, a in enumerate(G.POST):
        x = SX + g.uniform(-.12, .12); q = g.uniform(-.10, .10); vy = -g.uniform(3.4, 4.6) - (k > 3) * g.uniform(1.0, 4.0); dl = (sy + .55) / -vy
        S.append((w.sheet(lambda u, v, x=x, q=q: (x + (u - .5) * sx + (v - .5) * q, Y + .55 + (v) * sy, SZ + .03), nu, nv, r=.085, mass=.22, bend=6e-5, t0=max(0, T(a) - dl), v=(g.uniform(-2.6, 2.4), vy, 0), mu=.45), T(a) - dl, vy))
    out = set(); side = [(-1) ** k * (1.6 + 2.6 * g.random()) for k in range(len(S))]; side[-1] = 3.4
    def each(w, t):
        for k, (I, a, vy) in enumerate(S):
            if a <= t:
                J = I.ravel(); b = w.x[J, 1] > Y - .05; w.grp[J] = 7000 if w.x[J, 1].max() > Y - .45 or w.x[J, 2].max() > SZ - .9 else 100 + J[0]                                # letters pass each other in the slot, and become solid to each other once they are out
                if k > 2 and k not in out and w.x[J, 1].max() < Y - .1: out.add(k); w.v[J, 0] += side[k]; w.v[J, 2] += .8        # and they fan out into the room
                if b.any() and t < a + .8: w.v[J[b], 1] = np.minimum(w.v[J[b], 1], vy); w.v[J[b], 2] *= .3                                        # the hand behind the door keeps pushing until it is through
    w.wind = np.zeros(3); w.run(G.S9c - o + .4, each); w.save('ph_post'); return w
def grease():
    """one drop: falls, hits the hub, runs round it"""
    C, R = (0., .6, 0.), G.WR; o = G.DROP; w = World(g=9, drag=.4, sub=12, maxv=9); w.fl.update(h=.115, k=30., vis=.10, coh=.35); d = .062; g = np.random.default_rng(1)
    P_ = [(x, 0, z + 2.35) for x in np.arange(-.3, .31, d) for z in np.arange(-.3, .55, d) if x * x + z * z < .055 or (0 < z < .5 and abs(x) < .23 * (1 - z / .5) ** 1.2)]; ids = w.fluid(P_, r=.03); w.capsule(C, A(C) + (0, .001, 0), R * .19 + .05, mu=.0, e=0)
    def each(w, t):
        x = w.x[ids]; q = -x * (1, 0, 1); l = np.linalg.norm(q, axis=1) + 1e-6; near = (l < .62); w.v[ids] += (q / l[:, None]) * np.where(near, 34., 0.)[:, None] / F; w.v[ids] *= np.where(near, .90, 1.)[:, None]
    w.run(2.2, each); w.save('ph_grease'); print(len(ids), 'drops of liquid'); return w
at_ = V.at
if __name__ == '__main__':
    for n in sys.argv[1:] or ['ten']: globals()[n]()
