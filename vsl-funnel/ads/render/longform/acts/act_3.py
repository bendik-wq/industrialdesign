"""Act 3 (420-670 s): volume, quality, persistence. Bakes: sims/act_3_bakes.py"""
from motion import *
from motion import _c, _r
A = np.array
# ---- small props ----------------------------------------------------------------------------------------------------------
BULB = [_c(0, .12, .34, -62, -62 - 296, 24), [(.16, -.18), (.14, -.32), (-.14, -.32), (-.16, -.18)], [(-.12, -.42), (.12, -.42)], [(-.12, .1), (-.05, -.02), (0, .1), (.05, -.02), (.12, .1)]]
POST = [_r(-.42, -.5, .42, .5), [(-.14, .3), (-.14, -.02), (.18, .14), (-.14, .3)], [(-.28, -.22), (.28, -.22)], [(-.28, -.36), (.1, -.36)]]
GHOST = [[(-.4, -.5), (-.4, .1), (-.33, .33), (-.17, .47), (0, .51), (.17, .47), (.33, .33), (.4, .1), (.4, -.5), (.27, -.36), (.13, -.5), (0, -.36), (-.13, -.5), (-.27, -.36), (-.4, -.5)], _c(-.14, .16, .045, n=8), _c(.14, .16, .045, n=8), _c(0, -.03, .06, n=10)]
PLANE = A([(.55, .02), (-.5, .36), (-.26, .04), (-.5, -.12), (-.16, -.06), (-.1, -.3), (.55, .02)]); SHEET = A([(.36, .32), (.18, .5), (-.36, .5), (-.36, .0), (-.36, -.5), (.36, -.5), (.36, .32)])
def box_v(P, R, size): return (CUBE[0] * np.asarray(size, float)) @ R.T + np.asarray(P, float)
def phone3(c, P, R, h=2.05, w=1.15, d=.3, col=WH, wd=11, seed=0, tint=0.):
    """a slab phone: box plus a screen on whichever big side we see"""
    vis = c.solid(box_v(P, R, (w, d, h)), CUBE[1], col, wd, seed=seed, tint=tint)
    for f, s in ((0, -1), (1, 1)):
        if CUBE[1][f] in vis: c.path([A((x * w * .37, s * d / 2, z * h)) @ R.T + P for x, z in ((-1, -.27), (-1, .38), (1, .38), (1, -.27), (-1, -.27))], col, wd * .75, seed=seed + 60); c.path([A((x, s * d / 2, -.39 * h)) @ R.T + P for x in (-.1 * w, .1 * w)], col, wd * .8, seed=seed + 70)
def mail3(c, P, R, w=1.5, h=1.02, d=.1, col=WH, wd=11, seed=0, tint=0.):
    vis = c.solid(box_v(P, R, (w, d, h)), CUBE[1], col, wd, seed=seed, tint=tint)
    for f, s in ((0, -1), (1, 1)):
        if CUBE[1][f] in vis: c.path([A((x * w, s * d / 2, z * h)) @ R.T + P for x, z in ((-.5, .5), (0, -.05), (.5, .5))], col, wd * .8, seed=seed + 60)
def person(c, pos, h=3., col=WH, walk=None, w=12, p=1., wave=0., face=1, paper=True):
    """a simple figure standing with its feet at pos. walk = distance walked (moves the legs), wave = 0..1 arm up"""
    x, y, z = pos; b = 0. if walk is None else .035 * h * abs(math.sin(walk * 2.2)); q = lambda a, k: (x + a * h, y, z + k * h + b); s = 0. if walk is None else math.sin(walk * 2.2); u = 0. if walk is None else math.cos(walk * 2.2)
    c.path([q(0, .36), q(-.02 + .19 * s * face, .18 + .03 * max(0, u)), (x + (.21 * s - .02) * h, y, z + .055 * h * max(0, u))] if walk is not None else [q(0, .36), q(-.07, .18), (x - .09 * h, y, z)], col, w, p)
    c.path([q(0, .36), q(.02 - .19 * s * face, .18 + .03 * max(0, -u)), (x + (-.21 * s + .02) * h, y, z + .055 * h * max(0, -u))] if walk is not None else [q(0, .36), q(.07, .18), (x + .09 * h, y, z)], col, w, p)
    c.path([q(0, .36), q(0, .7)], col, w, p); c.path([q(0, .66), q(-.11 - .03 * s, .52), q(-.13 - .1 * s, .38)], col, w, p); c.path([q(0, .66), q(.12 + .03 * s, lerp(.52, .66, wave)), q(lerp(.14 + .1 * s, .2, wave), lerp(.38, .86, wave))], col, w, p); k = [q(a, .84 + v) for a, v in _c(0, 0, .13, n=20)]
    if paper and p > .5: c.fill(c.px(k))
    c.path(k, col, w, p)
def door(c, pos, w, h, a, col=WH, wd=12, p=1., inside=None, light=0., yaw=0.):
    """door standing on pos (centre of its foot); a = how far the leaf swings toward the lens (radians)"""
    Y = rot(yaw); g = lambda x, y, z: Y @ A((x, y, z)) + A(pos, float); q = c.px([g(-w / 2, 0, 0), g(-w / 2, 0, h), g(w / 2, 0, h), g(w / 2, 0, 0)])
    if p > .4: c.fill(q, mix(CARD, GRN, light * .45))
    if inside and a > .05: inside()
    c.path([g(-w / 2 - .1, 0, 0), g(-w / 2 - .1, 0, h + .1), g(w / 2 + .1, 0, h + .1), g(w / 2 + .1, 0, 0)], col, wd, p); e = lambda u, z: g(-w / 2 + u * w * math.cos(a), -u * w * math.sin(a), z); L = [e(0, .03), e(0, h), e(1, h), e(1, .03), e(0, .03)]
    if p > .4: c.fill(c.px(L[:4]))
    c.path(L, col, wd * .9, p); k = [e(.84 + .045 * math.cos(v), h * .48 + .045 * w * math.sin(v)) for v in np.linspace(0, 6.3, 9)]; c.path(k, col, wd * .8, p)
def arcs(c, pos, t, col=WH, r=1.1, n=2, side=1, w=10):
    """ringing: little arcs that travel out and thin away"""
    for i in range(n):
        u = (t * 1.6 + i / n) % 1; R = r * (.45 + .75 * u); c.path([(pos[0] + side * R * math.cos(a), pos[1], pos[2] + R * math.sin(a)) for a in np.linspace(-.6, .6, 10)], col, w * math.sin(math.pi * u) ** .6)
def floor_marks(c, z=-2.2, a=.4, y1=30, step=1.6):
    P = A([(x, y, z) for y in np.arange(.5, y1, step) for x in np.arange(-26, 26.1, step)]); c.marks(P, .07, WH, a * np.clip(1.15 - P[:, 1] / y1, .1, 1))
def swarm(c, loc, q, size, w=9):
    """hundreds of tumbling phones at once: far ones first, hull + face + screen, straight to the picture"""
    y = loc[:, 1] - c.cp[1]; k = (y > 2.5) & (loc[:, 2] > -4.5); loc, q, y = loc[k], q[k], y[k]; o = np.argsort(-y); loc, q, y = loc[o], q[o], y[o]
    if not len(loc): return
    a, b, u, v = q.T; R = np.stack([1 - 2 * (u * u + v * v), 2 * (b * u - v * a), 2 * (b * v + u * a), 2 * (b * u + v * a), 1 - 2 * (b * b + v * v), 2 * (u * v - b * a), 2 * (b * v - u * a), 2 * (u * v + b * a), 1 - 2 * (b * b + u * u)], 1).reshape(-1, 3, 3)
    S = A(size); near = np.einsum('nj,nj->n', R[:, :, 1], loc - c.cp) > 0; sd = np.where(near, -.5, .5); scr = np.stack([np.stack([np.full(len(sd), x), sd, np.full(len(sd), z)], 1) for x, z in ((-.36, -.27), (-.36, .38), (.36, .38), (.36, -.27))], 1); fc = np.stack([np.stack([np.full(len(sd), x), sd, np.full(len(sd), z)], 1) for x, z in ((-.5, -.5), (-.5, .5), (.5, .5), (.5, -.5))], 1)
    V = np.concatenate([np.broadcast_to(CUBE[0], (len(sd), 8, 3)), fc, scr], 1) * S; V = np.einsum('nij,nkj->nki', R, V) + loc[:, None]; Q = c.px(V.reshape(-1, 3)).reshape(len(sd), 16, 2); m = (Q[..., 0].max(1) > -50) & (Q[..., 0].min(1) < W + 50) & (Q[..., 1].max(1) > -50) & (Q[..., 1].min(1) < H + 50); Q, y = Q[m], y[m]
    def f(im):
        I = np.round(Q * c.K * 16).astype(np.int32); T = np.clip(np.round(w * np.clip(D / y, .3, 2) * c.K), 1, 60).astype(int); lv = np.clip(1.25 - y / 42, .42, 1.)
        for z, t, l in zip(I, T, lv):
            col = tuple(int(CARD[i] + (WH[i] - CARD[i]) * l) for i in range(3)); h = cv2.convexHull(z[:8]); cv2.fillConvexPoly(im, h, CARD, cv2.LINE_AA, 4); cv2.polylines(im, [h, z[8:12, None]], True, col, int(t), cv2.LINE_AA, 4); cv2.polylines(im, [z[12:, None]], True, col, max(1, int(t * .7)), cv2.LINE_AA, 4)
    c._do(f)
def round_path(P, r=.9, n=8):
    """polyline with rounded corners, evenly resampled"""
    P = [A(p, float) for p in P]; o = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]): u, v = (a - b) / np.linalg.norm(a - b), (d - b) / np.linalg.norm(d - b); k = min(r, np.linalg.norm(a - b) * .5, np.linalg.norm(d - b) * .5); o += [bez(b + u * k, b, b + v * k, i / n) for i in range(n + 1)]
    o = A(o + [P[-1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, L[-1], 150); return np.stack([np.interp(u, L, o[:, i]) for i in range(3)], 1), L[-1]
def bump(t, a, d=.35): x = seg(t, a, d); return math.sin(math.pi * x) if 0 < x < 1 else 0.
def damp(t, a, f=3., k=4.): u = t - a; return math.exp(-k * u) * math.sin(u * f * 6.283) if u > 0 else 0.

# ---- 1  "I've made my calls, done my marketing ... it's not working": it all goes in, nothing comes out ---------------------
PIPE, PL = round_path([(-6.7, 2, 2.0), (-6.7, 2, -.5), (4.9, 2, -.5), (4.9, 2, 2.1), (7.3, 2, 2.1), (7.3, 2, 1.2)])
@shot(426.4, 438.5)
def dead_tap(c, t):
    g = out(seg(t, .1, 1.5)); IN = ((2.35, 'phone', 1.5), (3.95, 'bubble', 1.6), (6.05, 'envelope', 1.6)); s = np.linspace(0, PL, len(PIPE)); rad = np.full(len(s), .36)
    for a, _, _ in IN: u = lerp(0, PL - 2.6, ease(seg(t, a + .15, 1.9))); rad += .3 * np.exp(-((s - u) / .5) ** 2) * (1 - ease(seg(t, a + 1.95, .5)))
    strain = ease(seg(t, 8.3, .3)) * (1 - ease(seg(t, 10.2, .4))); rad += .07 * strain * np.sin(s * 3 - t * 16)
    d = np.gradient(PIPE, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 2], 0 * s, d[:, 0]], 1); k = max(2, int(len(s) * g)); L, Rr = PIPE + n * rad[:, None], PIPE - n * rad[:, None]
    c.fill(c.px(np.r_[L[:k], Rr[:k][::-1]])); c.path(L[:k], WH, 14, seed=1); c.path(Rr[:k], WH, 14, seed=2)
    f = ease(seg(t, .1, .5)); top = [(-8.2, 2, 3.3), (-7.1, 2, 2.0), (-6.3, 2, 2.0), (-5.2, 2, 3.3)]
    for a, ic, z in IN:
        u = seg(t, a - .75, .85)
        if 0 < u < 1: v = into(u, 2); c.icon(ic, (-6.7, 2, lerp(7.2, 2.1, v)), z * (1 - .55 * into(seg(u, .72, .28), 2)), GRN, 13, R=rot(roll=.35 * (1 - u)))
    if f > 0: c.fill(c.px(top)); c.path([top[1], top[0], top[3], top[2]], WH, 14, f, seed=3)
    q = ease(seg(t, 1.2, .5)); turn = 6.283 * 1.25 * ease(seg(t, 8.35, .8)) + 3.6 * ease(seg(t, 9.8, .7)); fall = max(0, t - 10.75)          # the handle: turned, turned harder, comes off
    hx, hz = 6.1 + min(fall, .62) * 1.95, 3.05 + 2.2 * min(fall, .62) - 10.4 * min(fall, .62) ** 2; hz = max(hz, -.55) if fall > .62 else hz
    c.path([(6.1, 2, 2.4), (6.1, 2, 2.95)], WH, 14, q)
    if fall < .62: c.icon([_c(0, 0, .5), [(-.5, 0), (.5, 0)], [(0, -.5), (0, .5)]], (hx, 2, hz), 1.05 * q + .01, WH, 13, R=rot(roll=turn + fall * 7))
    z = 9.95 + .0; u = seg(t, z, .5)                                            # one drop, that is all
    grow = ease(seg(t, 9.1, .85))
    if 0 < grow and u < 1: dz = 1.0 - 2.3 * u * u; r = .17 * grow; c.path([(7.3 + a * r, 2, dz + b * r) for a, b in [(0, 1.9)] + _c(0, 0, 1, 60, -240, 14) + [(0, 1.9)]], WH, 10)
    b = out(seg(t, 1.5, .6)); j = .1 * (damp(t, 10.45, 4, 6) + 2 * damp(t, 11.37, 4, 6)); B = lambda x, zz: (7.3 + x + j * zz, 2, -1.25 - 3 * (1 - b) + zz)
    c.fill(c.px([B(-.95, .9), B(.95, .9), B(.72, -.75), B(-.72, -.75)])); c.path([B(-.95, .9), B(-.72, -.75), B(.72, -.75), B(.95, .9)], WH, 14, seed=5); c.path([B(.95 * a, .9 + .16 * bb) for a, bb in _c(0, 0, 1)], WH, 11, seed=6)
push(426.6, 438.2, 1.05)

# ---- 2  "how many calls did you make? how many pieces of content did you post?": two counters roll and land on a question ----
def counter(c, x, z, t, spin, stop, y=1.):
    """three number drums; fast from `spin`, each lands on ? around `stop`"""
    r = 1.15; wd = 1.35
    for i in range(3):
        e = stop + (i - 1) * .16; T = 26 + i * 3; a = T * (1 - out(seg(t, spin, e - spin), 2)) if t > spin else T; a += .35 * damp(t, e, 2.6, 7); cx = x + (i - 1) * (wd + .12); q = [(cx - wd / 2, y - r, z - .95), (cx - wd / 2, y - r, z + .95), (cx + wd / 2, y - r, z + .95), (cx + wd / 2, y - r, z - .95)]; c.fill(c.px(q))
        for k in range(math.floor(a) - 1, math.floor(a) + 3):
            th = (a - k) * .95
            if abs(th) < .98: land = k == 0; c.say('?' if land else str((k * 7 + i * 3) % 10), (cx, y - r * math.cos(th), z - r * math.sin(th) * .92), 1.0 if land else .95, col=WH, R=rot(pitch=-th) @ np.diag([1, 1, max(.12, 1 - abs(th) * .55)]))
        c.fill(c.px([(cx - wd / 2, y - r, z + .95), (cx - wd / 2, y - r, z + 1.7), (cx + wd / 2, y - r, z + 1.7), (cx + wd / 2, y - r, z + .95)]), CARD, 0.) ; c.path(q + q[:1], WH, 13, seed=i * 5)
@shot(441.6, 447.5)
def how_many(c, t):
    for x, a, stop, ic, s in ((-6.1, 0., 2.45, 'phone', 2.1), (6.4, 2.5, 5.1, POST, 2.0)):
        p = out(seg(t, a, .55)) + .12 * damp(t, a + .3, 1.6, 6); dz = 7 * (1 - p); go = a + .75
        if t > a: roll = seg(t, go, stop - go); counter(c, x, -.35 + dz, t, go, stop); c.icon(ic, (x, 1, 2.75 + dz + .16 * abs(math.sin(t * 9)) * (0 < roll < 1)), s, WH, 14, R=rot(roll=.13 * math.sin(t * 16) * math.sin(math.pi * roll)))

# ---- 3  "I made like 10 calls ... three owners told me to go away" ----------------------------------------------------------
@shot(452.6, 463.5)
def ten_calls(c, t):
    c.cam(pos=(0, lerp(3.2, 0, ease(seg(t, 2.0, 1.8))), 0)); floor_marks(c, a=.42 * ease(t / .6)); B = sim('a3_ten')
    c.say('10 CALLS', (-7.4, 5, 2.7), 1.15, seg(t, 1.0, .5), e=seg(t, 8.6, .35))
    th = []; no = ease(seg(t, 7.3, .5))                                   # nobody picks up: they go quiet
    for i in range(10): P, R, _ = B.pose(i, t); th.append((P, lambda P=P, R=R, i=i: phone3(c, P, R, seed=i * 80, wd=12, col=mix(WH, (120, 120, 120), .55 * no * (i > 2)))))
    for i, (x, s) in enumerate(zip((6.35, 9.0, 11.65), (8.75, 9.1, 9.42))):
        up = out(seg(t, 4.45 + i * .16, .6)); a = 1.15 * ease(seg(t, 5.3 + i * .22, .7)) * (1 - into(seg(t, s - .16, .16), 2)) + .05 * abs(damp(t, s, 5, 9)); shut = seg(t, s, .12); col = mix(WH, RED, shut)
        if up > 0: th.append(((x, 4, 0), lambda x=x, a=a, up=up, col=col, i=i, s=s: door(c, (x + .06 * damp(t, s, 6, 7), 4, -2.2 - 5 * (1 - up)), 1.95, 4.3, a, col, 13, inside=lambda: person(c, (x + .25, 4.05, -2.2), 3.3, WH, w=10, wave=ease(seg(t, s - .7, .35))))))
    c.sort(th)
push(465.0, 471.0, 1.08)

# ---- 4  "once ... it's a long-term relationship": one drop gives a sprout, years of drops give a tree ------------------------
def _tree():
    r = np.random.RandomState(4); B = []; tr = lambda u: bez((-6.9, 3, -2.3), (-7.3, 3, 1.0), (-6.3, 3, 2.6), u); B.append((0., [tr(u) for u in np.linspace(0, 1, 14)], 1.6))
    lim = lambda u: bez((-6.4, 3, 2.3), (1., 3.6, 5.6), (8.6, 3, 3.0), u); B.append((.42, [lim(u) for u in np.linspace(0, 1, 26)], 1.25)); lv = []
    def twig(P, d, t0, L=1.3): Q = [bez(P, P + d * L * .5 + (0, 0, .25), P + d * L, u) for u in np.linspace(0, 1, 7)]; B.append((t0, Q, .8)); lv.extend([(t0 + .1 + .03 * k, Q[i], s) for k, (i, s) in enumerate(((4, 1), (5, -1), (6, 1)))])
    for u, x, z, L in ((.45, -1.0, .35, 1.7), (.62, .95, .15, 1.5), (.8, -.95, .55, 1.6), (1., -.55, .95, 1.4), (1., .6, .8, 1.2)): twig(tr(u), A((x, 0, z)), .25 + .3 * u, L)
    for u, x, z, L in ((.10, .25, 1., 1.2), (.17, .5, -.9, 1.2), (.80, .1, 1., 1.0), (.84, .15, -1., 1.7), (.90, .5, .9, 1.1), (.94, .1, -1., 1.9), (1., .5, -.8, 1.3), (1., .9, .3, .9)): twig(lim(u), A((x, 0, z)), .45 + .4 * u, L)
    return B, lv
TREE, LEAF = _tree()
@shot(471.8, 481.2)
def long_term(c, t):
    drops = [.05, 1.7, 2.6, 3.4, 4.1, 4.7, 5.2, 5.6, 5.95]; G = .06 * ease(seg(t, .75, .5)) + sum(.055 * ease(seg(t, d + .55, .5)) for d in drops[1:]) + .5 * ease(seg(t, 6.3, 1.7)); G = min(1., G)
    for d in drops:
        u = seg(t, d, .6)
        if 0 < u < 1: z = lerp(6.5, -2.2, u * u); c.path([(-6.9 + a * .17, 2.9, z + b * .17) for a, b in [(0, 2)] + _c(0, 0, 1, 60, -240, 12) + [(0, 2)]], WH, 10)
        u = seg(t, d + .6, .4)
        if 0 < u < 1: c.path([(-6.9 + a * .9 * out(u), 2.9, -2.3 + b * .16 * out(u)) for a, b in _c(0, 0, 1, n=16)], WH, 9 * (1 - u))
    c.path([(x, 3, -2.35 + .05 * math.sin(x * 2)) for x in np.linspace(-9.6, -4.2, 12)], WH, 12, out(seg(t, 0, .5)))
    s = (t - 1.9) / 1.35 * 3.1416                                                             # suns going over: time passing
    if 1.9 < t < 6.4:
        a = s % 3.1416; P = (-8.7 * math.cos(a), 8, .6 + 6.0 * math.sin(a)); k = math.sin(a) ** .3; c.icon([_c(0, 0, .3)] + [[(.42 * math.cos(b), .42 * math.sin(b)), (.56 * math.cos(b), .56 * math.sin(b))] for b in np.arange(8) * .7854], P, 1.7 * k, WH, 12, R=rot(roll=t * .6))
    sway = lambda P: A(P) + A((.05 * math.sin(t * 1.3 + P[0] * .5), 0, .04 * math.sin(t * 1.1 + P[0]))) * min(1, G * 2)
    small = lerp(.16, 1, ease(cl(G / .5))); O = A((-6.9, 3, -2.3)); S = lambda P: O + (sway(P) - O) * small      # a sprout is the same tree, small
    for t0, L, w in TREE:
        p = cl((max(G, .06) * 1.02 - t0) / (.42 if t0 == 0 else .3)) if small > .3 or t0 else 1.
        if G > 0 and p > 0: c.path([S(q) for q in L], WH, max(9, 15 * w * small), out(p, 2) * ease(seg(t, .7, .4)), seed=int(t0 * 100))
    for i, (t0, P, sd) in enumerate(LEAF):
        k = spring(cl((G - t0 * .95) / .06) * .9) if G > t0 * .95 else 0.
        if G > 0 and small < .45 and i < 2: P, sd, k = A((-6.9, 3, -1.1 if small > .2 else -1.25)), (1, -1)[i], ease(seg(t, .9, .5)) * 3.2
        if k > .02: a = .5 * sd + .12 * math.sin(t * 1.7 + i); q = S(P); sz = .62 * k * (small if small < .45 else 1); lf = [(0, 0), (.28, .2), (.62, .22), (1, .0), (.62, -.16), (.28, -.14), (0, 0)]; ca, sa = math.cos(a), math.sin(a); L = [(q[0] + sd * sz * (x * ca - z * sa * sd), 2.95, q[2] + sz * (x * sa * sd + z * ca)) for x, z in lf]; c.fill(c.px(L), mix(CARD, GRN, .3)); c.path(L, GRN, 11, seed=i)

# ---- 5  volume: the knob nobody turns up, then a thousand calls ------------------------------------------------------------
def knob(c, v, pos=(-6.4, 1, 1.3), p=1., R=None, r=1.45, num=None):
    """v = 0..10"""
    R = np.eye(3) if R is None else R; P = lambda x, z, y=0: A((x, y, z)) @ R.T + A(pos, float); an = lambda k: math.radians(225 - 27 * k)
    for k in range(11): a = an(k); on = k <= v + .02; c.path([P(math.cos(a) * r * 1.22, math.sin(a) * r * 1.22), P(math.cos(a) * r * (1.4 + .05 * on), math.sin(a) * r * (1.4 + .05 * on))], (GRN if v > 5 else RED) if on else WH, 13 if on else 9, cl(p * 3 - k * .15))
    q = [P(a * r, b * r) for a, b in _c(0, 0, 1, n=36)]
    if p > .5: c.fill(c.px(q))
    c.path(q, WH, 15, p); c.path([P(a * r * .8, b * r * .8) for a, b in _c(0, 0, 1, n=30)], WH, 9, p); a = an(v); c.path([P(math.cos(a) * r * .28, math.sin(a) * r * .28), P(math.cos(a) * r * .74, math.sin(a) * r * .74)], GRN if v > 5 else RED, 20, cl(p * 2 - 1))
def meter(c, v, p, x=6.5, y=1.):
    for k in range(10):
        g = out(cl(p * 2.2 - k * .12)); w = (1.3 + .26 * k) * g; z = -1.35 + .52 * k; on = cl(v - k); col = mix(WH, GRN if v > 5 else RED, on); q = [(x - w / 2, y, z), (x - w / 2, y, z + .32), (x + w / 2, y, z + .32), (x + w / 2, y, z), (x - w / 2, y, z)]
        if g > .05: c.fill(c.px(q[:4]), mix(CARD, col, .6 * on)); c.path(q, col, 10, seed=k)
@shot(487.6, 493.5)
def low_volume(c, t):
    v = 1 * ease(seg(t, .9, .5)) + 1.5 * ease(seg(t, 3.3, .45)) * (1 - ease(seg(t, 3.95, .35))) + .12 * math.sin(t * 5) * (t > 1.4); knob(c, v, p=out(seg(t, .05, .9))); meter(c, v * (1 + .1 * math.sin(t * 11)), seg(t, .2, 1.)); c.say('VOLUME', (-6.4, 1, -1.35), .75, seg(t, 1.9, .5))
@shot(495.5, 500.6)
def thousand_calls(c, t):
    B = sim('a3_storm'); cr = ease(seg(t, 1.75, 1.35)); v = 1 + 9 * cr + .1 * math.sin(t * 23) * cr; hit = max(0, t - 3.62); st = (t - 1.75) * .92
    if st > 0: f = min(len(B.loc) - 1.001, st * F); a = int(f); u = f - a; q = B.q[a] * (1 - u) + np.where((B.q[a] * B.q[a + 1]).sum(1, keepdims=True) < 0, -1, 1) * B.q[a + 1] * u; loc = B.loc[a] * (1 - u) + B.loc[a + 1] * u; q = q / np.linalg.norm(q, axis=1, keepdims=True)
    else: loc = np.zeros((0, 3)); q = np.zeros((0, 4))
    far = loc[:, 1] > .8 if len(loc) else np.zeros(0, bool); swarm(c, loc[far], q[far], (.8, .16, 1.42))
    if hit < 1.2: d = A((-4.5 * hit, -3 * hit, 3.5 * hit - 9 * hit * hit)); knob(c, v, A((-6.4, 1, 1.3)) + d, out(seg(t, 0, .7)), rot(roll=-2.6 * hit, pitch=1.2 * hit)); c.say(f'{int(round(10 ** lerp(1, 3, cr))):,}', A((-6.4, 1, -1.35)) + d, 1., seg(t, .3, .4), col=GRN if cr > .5 else WH, R=rot(roll=-2.6 * hit)); dr = A((4.5 * hit, -3 * hit, 3.5 * hit - 9 * hit * hit)); hit < .05 and meter(c, v, seg(t, .1, .9))
    swarm(c, loc[~far], q[~far], (.8, .16, 1.42))
push(497.2, 500.4, 1.07)

# ---- 6  scripting: the script is fixed, folds into a plane, flies behind him, and people come over to his side ---------------
@shot(500.9, 513.6)
def your_side(c, t):
    P0 = A((-6.2, 1, 1.0)); arr = out(seg(t, 0, .6)); sw = .25 * damp(t, .1, 1.1, 2.2); fold = ease(seg(t, 5.75, .6)); fly = seg(t, 6.35, 1.75); u = ease(fly)
    if fly <= 0: pos = P0 + (0, 0, 6.5 * (1 - arr)); ang = sw
    else: pos = bez(P0, (-1, 9, 4.4), (4.6, 5, 1.9), u); pos = pos + A((0, 0, .25 * math.sin(u * 9))); ang = lerp(.35, -.3, u)
    S = 4.4 * lerp(1, .42, fold); shape = SHEET * (1 - fold) + PLANE * fold; gone = seg(t, 8.0, .25)
    if gone < 1: c.icon([[tuple(k) for k in shape]] + ([[(-.26, .04), (.55, .02)], [(-.16, -.06), (.55, .02)]] if fold > .9 else []), pos, S * (1 - gone), WH, 15, R=rot(roll=-ang))
    if fold < .05:
        R = rot(roll=-ang); line = lambda i, x0, x1: [A((x * S, -.02, (.3 - i * .145) * S)) @ R.T + pos for x in np.linspace(x0, x1, 9)]; wr = lambda i: seg(t, .45 + i * .13, .35)
        for i in range(5):
            bad = i in (1, 3); x1 = (.1, .26, .22, .26, .05)[i]; k = {1: 2.45, 3: 3.1}.get(i, 99); fix = {1: 4.3, 3: 4.85}.get(i, 99); rub = ease(seg(t, fix - .25, .25)); c.path([(x, y, z + .035 * S * math.sin(j * 2.4 + i)) for j, (x, y, z) in enumerate(line(i, -.27, x1))], WH, 13, wr(i), p0=rub if bad else 0., seed=i)
            if bad: c.path(line(i, -.31, .31), RED, 15, seg(t, k, .22), p0=rub, seed=i + 20); c.path([(x, y, z + .035 * S * math.sin(j * 2.1 + i)) for j, (x, y, z) in enumerate(line(i, -.27, .27))], GRN, 16, seg(t, fix, .4), seed=i + 30)
    th = []; go = (8.65, 8.85, 9.05, 10.45, 10.65, 10.85)                                          # team ... side
    for i in range(6):
        a = A((5.6 + 2.35 * (i % 3) + .8 * (i // 3), 3 + 2.6 * (i // 3), -1.75)); b = A((-10.1 + 2.35 * (i % 3) - .4 * (i // 3), 3 + 2.6 * (i // 3), -1.75)); b[0] = -(5.6 + 2.35 * (i % 3) + .8 * (i // 3)); s = seg(t, go[i], 1.15); e = ease(s); up = out(seg(t, 5.3 + i * .09, .5)); hop = 1.5 * abs(math.sin(e * math.pi * 3)) * (0 < s < 1); p = a + (b - a) * e + (0, 0, hop - 6 * (1 - up)); turn = seg(t, go[i] - .15, .3)
        if up > 0: th.append((p, lambda p=p, s=s, e=e, i=i, turn=turn: person(c, p, 3.3 + .15 * (i % 2), mix(WH, GRN, turn), walk=e * 9 if 0 < s < 1 else None, w=14, wave=bump(t, go[i] - .3, .7) + ease(seg(t, go[i] + 1.1, .3)) * (i % 3 == 1) * .9, face=-1)))
    c.sort(th)

# ---- 7  volume and quality: two sides of one scale ---------------------------------------------------------------------------
@shot(515.9, 523.3)
def scale_two(c, t):
    e = out(seg(t, 0, .8)); y = 3.; g = 0.; a = .30 * ease(seg(t, 1.55, .6)); lv = t - 2.62; ang = a if lv < 0 else .30 * math.exp(-1.9 * lv) * math.cos(lv * 4.6); piv = A((0, y, 3.1 + 5 * (1 - e))); hl = 7.4; ok = ease(seg(t, 6.0, .5))
    end = lambda s: piv + A((s * hl * math.cos(ang), 0, -(-s) * hl * math.sin(ang) if s > 0 else -hl * math.sin(ang)))
    L, Rr = end(-1), end(1); c.path([L, piv + (0, 0, .25), Rr], WH, 17); B = sim('a3_pan')
    c.path([piv, (0, y, -4)], WH, 15)
    for s, E in ((-1, L), (1, Rr)):
        sw = .05 * damp(t, 1.6, .8, .7) * s; C = E + A((sw * 4, 0, -4.1)); col = mix(WH, GRN, ok)
        for dx, dy in ((-2, 0), (2, 0), (0, 1.3)): c.path([E, C + (dx, dy, 0)], WH, 9)
        rim = [C + A((x * 2.05, z * 1.3, 0)) for x, z in _c(0, 0, 1, n=30)]; c.fill(c.px(rim)); 
        if s < 0: c.path(rim, WH, 10); c.sort([(lambda P, R, i: (P, lambda: phone3(c, P, R, 1.1, .62, .14, col, 10, seed=i * 80)))(B.pose(i, max(0, t - .72))[0] + C + (0, 0, .15), B.pose(i, max(0, t - .72))[1], i) for i in range(14) if t > .72])
        else:
            c.path(rim, WH, 10); f = seg(t, 1.95, .67); z = lerp(8.5, 1.45, f * f) + .22 * abs(damp(t, 2.62, 1.6, 5))
            if f > 0: P = C + (0, 0, z); c.icon('star', P, 2.9, col, 16, R=rot(yaw=.35 * math.sin(t * 1.1)), seed=7)
        front = [C + A((2.05 * math.cos(v), -1.3 * math.sin(v) * .9, -.55 * math.sin(v))) for v in np.linspace(0, math.pi, 16)]; c.fill(c.px(front + [C + A((2.05 * math.cos(v), -1.3 * math.sin(v), 0)) for v in np.linspace(math.pi, 0, 16)])); c.path(front, WH, 13); c.path([C + A((2.05 * math.cos(v), -1.3 * math.sin(v), 0)) for v in np.linspace(0, math.pi, 16)], WH, 11)
    c.say('VOLUME', (L[0] , y - 1.4, L[2] - 5.35), .6, seg(t, 1.3, .4), col=mix(WH, GRN, ok)); c.say('QUALITY', (Rr[0], y - 1.4, Rr[2] - 5.35), .6, seg(t, 2.2, .4), col=mix(WH, GRN, ok))
push(525.0, 533.8, 1.07)

# ---- 8  "make the calls, send the emails, do the text ... more, more, more" --------------------------------------------------
@shot(535.6, 544.3)
def more_more(c, t):
    B = sim('a3_stack'); k = ease(seg(t, 6.3, 1.2)); c.cam(pos=(0, -1.2 * k, .9 * k)); c.glow((0, 6, 0), 13, GRN, .16 * k); floor_marks(c, -2.3, .35 * ease(t / .6), 16); th = []
    IC = {0: 'phone', 1: 'envelope', 2: 'bubble'}
    for i in range(B.n):
        P, R, _ = B.pose(i, t)
        if P[2] > 7.6: continue
        ic = IC.get(i, ('phone', 'envelope', 'bubble')[i % 3]); col = WH if i < 3 else GRN
        def one(P=P, R=R, ic=ic, col=col, i=i):
            vis = c.solid(box_v(P, R, (1.55 * 1.12, 1.55, 1.55)), CUBE[1], col, 13, seed=i * 60)
            if CUBE[1][0] in vis: c.icon(ic, A((0, -.79, 0)) @ R.T + P, 1.08, col, 12, R=R, paper=False, seed=i * 9)
        th.append((P, one))
    c.sort(th)

# ---- 9  lockdown: the shutter comes down, he opens a door in it and goes out -------------------------------------------------
@shot(549.7, 556.8)
def lockdown(c, t):
    hit = 1.72; y = 5.; z = lerp(8.6, -2.3, into(seg(t, hit - .5, .5), 2)) + .45 * abs(damp(t, hit, 1.5, 6)); X = 14.2; op = ease(seg(t, 3.75, .7)); dx, dw, dh = 8.6, 2.5, 4.6; wk = lerp(-15, dx - .1, out(seg(t, 0, 3.2), 1.6)); outp = ease(seg(t, 4.5, 1.9)); floor_marks(c, -2.3, .3 * ease(t / .5), 26)
    if op > 0 or z < 7:
        inside = [(dx - dw / 2, y, -2.3), (dx - dw / 2, y, -2.3 + dh), (dx + dw / 2, y, -2.3 + dh), (dx + dw / 2, y, -2.3)]
        c.fill(c.px([(-X, y, z), (-X, y, 9), (X, y, 9), (X, y, z)]), CARD, .8)
        for k in range(12):
            zz = z + k * .95
            if zz < 7.7: c.path([(-X, y, zz), (X, y, zz)], WH if k else RED, 18 if k == 0 else 8, seed=k)
        if op > 0:
            c.fill(c.px(inside)); c.glow((dx, y + 1, 0), 3.2, GRN, .3 * op)
            q = (dx + .25, y + 9, -2.3); u = ease(seg(t, 5.2, .5)); person(c, (dx + 4.1, 15, -2.3), 3.4, GRN, w=13, wave=.5 + .5 * math.sin(t * 7) if t > 4.3 else 0, p=seg(t, 4.0, .4))
            if outp > .12: person(c, (lerp(dx - .1, dx + 1.0, outp), lerp(3.6, 14.5, outp), -2.3), 3.4, WH, walk=outp * 9 if outp < 1 else None, w=14)
            c.path([inside[0], inside[1], inside[2], inside[3]], GRN, 14, seg(t, 3.6, .5)); a = 1.5 * op; e = lambda k, zz: (dx - dw / 2 + k * dw * math.cos(a), y - k * dw * math.sin(a), -2.3 + zz); Lf = [e(0, 0), e(0, dh), e(1, dh), e(1, 0), e(0, 0)]; c.fill(c.px(Lf[:4])); c.path(Lf, GRN, 13)
    if outp <= .12: person(c, (wk if outp == 0 else lerp(dx - .1, dx + 1., outp), 3.6, -2.3), 3.4, WH, walk=wk * .55 if t < 3.1 else (outp * 9 if outp else None), w=14)
push(557.2, 565.4, 1.08)

# ---- 10  290 days: the calendar tears itself up ------------------------------------------------------------------------------
_CL = None
def sheet(c, v, t, at0, seed=0, col=WH):
    """one sheet of real cloth paper, t seconds after it was torn off"""
    global _CL
    if _CL is None: _CL = np.load(LF + '/sims/a3_cloth.npz')['v']
    f = min(48.99, max(0, t * F)); a = int(f); u = f - a; V = (_CL[v, a] * (1 - u) + _CL[v, a + 1] * u + A(at0)).reshape(7, 6, 3); rim = np.concatenate([V[0], V[1:, -1], V[-1, ::-1][1:], V[::-1, 0][1:]]); c.fill(c.px(rim[:-1])); c.path(rim, col, 12, seed=seed)
    for j in (2, 3, 4): c.path(V[j, 1:5], col, 8, seed=seed + j)
@shot(566.4, 575.3)
def days_290(c, t):
    p = out(seg(t, 0, .6)); O = A((6.6, 2, .75 + 7 * (1 - p))); q = lambda x, z: O + A((x, .02, z)); T = np.array([.95 + 4.5 * (1 - (1 - i / 30) ** 1.35) for i in range(30)]); n = int((t > T).sum()); day = 1 if n == 0 else min(290, int(round(290 * (n / 30) ** 1.6))); done = ease(seg(t, 5.5, .35)); sh = .05 * sum(damp(t, x, 5, 14) for x in T if 0 < t - x < .4)
    c.fill(c.px([q(-1.55, -1.75), q(-1.55, 2.25), q(1.55, 2.25), q(1.55, -1.75)])); c.path([q(-1.55, -1.75), q(-1.55, 2.25), q(1.55, 2.25), q(1.55, -1.75), q(-1.55, -1.75)], WH, 15); c.path([q(-1.55, 1.42), q(1.55, 1.42)], WH, 12); [c.path([q(x, 1.95), q(x, 2.7)], WH, 14, seed=int(x * 9 + 30)) for x in (-.8, .8)]
    k = 1 + .18 * bump(t, 5.42, .35); c.say(str(day), O + (sh, -.05, .12), 1.45 * k, col=mix(WH, RED, done)); c.say('DAYS' if day > 1 else 'DAY', O + (0, -.05, -1.15), .55, col=WH)
    for i in np.argsort(-T):
        u = (t - T[i]) * .95
        if 0 < u < 2.: sheet(c, i % 6, u, O + (0, -.12, -.15), i * 7)
# ---- 11  "even then I still went out ... door knocking": the street comes to him, he knocks at every door ---------------------
@shot(575.7, 583.0)
def knocking(c, t):
    stops = (2.35, 4.35, 6.05); gap = 11.6; X = keys(t, (0, 9.), (.5, 9.), (stops[0] - .15, 0.), (stops[0] + .65, 0.), (stops[1] - .15, -gap), (stops[1] + .55, -gap), (stops[2] - .15, -2 * gap), (8, -2 * gap)); y = 4.; gz = -2.3; e = 1e-2; v = abs(X - keys(t - .04, (0, 9.), (.5, 9.), (stops[0] - .15, 0.), (stops[0] + .65, 0.), (stops[1] - .15, -gap), (stops[1] + .55, -gap), (stops[2] - .15, -2 * gap), (8, -2 * gap))) / .04; arr = ease(t / .5)
    M = np.arange(-30, 31) * 1.6; P = A([(x + (X % 1.6), yy, gz) for yy in (1.5, 3.1) for x in M]); c.marks(P, .07, WH, .45 * arr)
    for i in range(4):
        x = -6.0 + X + i * gap; s = stops[i] if i < 3 else 99; op = 1.1 * ease(seg(t, s + .42, .4)); lit_ = ease(seg(t, s + .42, .35)); col = mix(WH, GRN, lit_)
        if abs(x) > 17: continue
        q = lambda a, b: (x + a, y, gz + b); roof = [q(-2.7, 4.9), q(2.7, 4.9), q(2.4, 3.7), q(-2.4, 3.7), q(-2.7, 4.9)]; wall = [q(-2.4, 3.7), q(-2.4, 0), q(2.4, 0), q(2.4, 3.7)]
        c.fill(c.px(wall)); c.path(wall, col, 13, seed=i); c.fill(c.px(roof[:4])); c.path(roof, col, 14, seed=i + 5); [c.path([q(-2.4 + 4.8 * k / 4, 3.7), q(-2.7 + 5.4 * k / 4, 4.9)], col, 9, seed=k) for k in (1, 2, 3)]; win = [q(-2.0, 1.2), q(-2.0, 2.9), q(-.5, 2.9), q(-.5, 1.2), q(-2.0, 1.2)]; c.path(win, col, 10); door(c, (x + 1.05, y - .02, gz), 1.6, 3.1, op, col, 11, light=lit_)
        for k in range(3):
            u = seg(t, s - .02 + k * .15, .3)
            if 0 < u < 1: c.path([(x + 1.05 + (.35 + .5 * u) * math.cos(a), y - .3, gz + 1.8 + (.35 + .5 * u) * math.sin(a)) for a in np.linspace(.4, 2.7, 9)], WH, 12 * (1 - u) + 2)
    kn = sum(bump(t, s - .06 + k * .15, .15) for s in stops for k in range(3)); near = max((ease(seg(t, s - .3, .25)) * (1 - ease(seg(t, s + .6, .25))) for s in stops)); person(c, (-6.95, 2.2, gz - .1), 3.6, WH, walk=-X * .8 if v > .5 else None, w=16, wave=near * (.55 + .45 * kn), p=arr)
    b = spring(seg(t, stops[1] + .3, .5)) * (1 - ease(seg(t, 5.2, .3)))
    if b > .02: c.icon('bubble', (-7.7, 1.8, 2.9), 2.5 * b, WH, 13); c.say('HELLO', (-7.7, 1.75, 3.1), .62 * b)

# ---- 12  on top of the calls, the texts; on top of the texts, the emails: one ring round him getting fuller -------------------
@shot(583.7, 590.3)
def on_top(c, t):
    KIND = (('phone', .55, 1.45), ('bubble', 2.35, 1.45), ('envelope', 4.3, 1.5)); w0 = lambda s: .75 * s + .16 * max(0, s - 2.3) ** 2 * .5; th = []
    for i in range(12):
        ic, a, sz = KIND[i % 3]; k = i // 3; b = a + k * .13; g = spring(seg(t, b, .7)); u = out(seg(t, b, .8))
        if t <= b: continue
        th_ = w0(t) + i * 6.2832 / 12 + math.pi * .9; r = lerp(1.9, 1., u); P = A((8.0 * r * math.cos(th_), .8 + 5.2 * r * math.sin(th_), .15 + 2.2 * math.sin(th_) - (.9 if math.sin(th_) < 0 else 0) * math.sin(th_) ** 2)); f = lambda ic=ic, P=P, sz=sz, g=g, i=i, th_=th_: c.icon(ic, P, sz * g, GRN if ic == 'envelope' else WH, 14, R=rot(yaw=.35 * math.cos(th_), roll=.08 * math.sin(t * 2 + i)), seed=i * 30)
        th.append((P, f))
    back = [z for z in th if z[0][1] > .8 - 3.2]; frt = [z for z in th if z[0][1] <= .8 - 3.2]; ell = lambda a, b: [(8. * math.cos(v), .8 + 5.2 * math.sin(v), .15 + 2.2 * math.sin(v) - (.9 if math.sin(v) < 0 else 0) * math.sin(v) ** 2) for v in np.linspace(a, b, 40)]
    c.path(ell(-.66, math.pi + .66), WH, 6, ease(seg(t, .1, 1.2))); c.sort(back)
    with c.front(): c.path(ell(math.pi + .66, 2 * math.pi - .66), WH, 6, ease(seg(t, .5, 1.))); c.sort(frt)

# ---- 13  seven to seventeen times: hammer on stone until the light comes out --------------------------------------------------
_RK = None
def rk():
    global _RK
    if _RK is None:
        d = np.load(LF + '/sims/a3_rock_shape.npz'); S = [v[:n] for v, n in zip(d['v'], d['n'])]; E = {}
        for z, m in zip(S, d['c']):
            for i in range(len(z)): a, b = z[i] + m, z[(i + 1) % len(z)] + m; k = tuple(sorted((tuple(np.round(a, 2)), tuple(np.round(b, 2))))); E[k] = E.get(k, 0) + 1
        ed = [k for k, n in E.items() if n > 1 or not (abs(abs(k[0][0]) - 2.2) < .02 and abs(abs(k[1][0]) - 2.2) < .02 or abs(abs(k[0][1]) - 2.2) < .02 and abs(abs(k[1][1]) - 2.2) < .02)]; ed.sort(key=lambda k: math.hypot((k[0][0] + k[1][0]) / 2 - .1, (k[0][1] + k[1][1]) / 2 - 2.4)); _RK = (S, d['c'], float(d['d']), ed)
    return _RK
HAMMER = [[(-.62, .42), (-.62, -.42), (.62, -.42), (.62, .42), (-.62, .42)], [(-.62, .2), (.62, .2)]]
T17 = [600.7 - 599.8 + (609.72 - 600.7) * i / 16 for i in range(17)]
@shot(599.8, 611.15)
def seventeen(c, t):
    S, M, dp, ED = rk(); O = A((6.4, 1.2, .55)); n = sum(t >= x for x in T17); boom = t - T17[-1]; arr = out(seg(t, 0, .55)); jol = sum(damp(t, x, 5, 13) for x in T17[:-1] if 0 < t - x < .5)
    if boom > 0:
        k = spring(seg(boom, .02, .6)); c.glow(O, 4.6, GRN, .45 * ease(seg(boom, 0, .3))); c.icon(BULB, O + (0, .5, .2), 3.3 * k, GRN, 17, seed=3)
        for i in range(10): a = i * .6283 + .3; u = out(seg(boom, .12, .5)); c.path([(O[0] + math.cos(a) * r, 1.7, O[2] + .55 + math.sin(a) * r) for r in (1.75, 1.75 + .55 * u)], GRN, 13, u)
        B = sim('a3_rock'); q = []
        for i, z in enumerate(S):
            P, R, _ = B.pose(i, boom + .12); m = len(z); V = np.r_[np.c_[z[:, 0], np.full(m, -dp / 2), z[:, 1]], np.c_[z[:, 0], np.full(m, dp / 2), z[:, 1]]] @ R.T + P; Fc = [tuple(range(m))[::1], tuple(range(2 * m - 1, m - 1, -1))] + [((k + 1) % m, k, k + m, (k + 1) % m + m) for k in range(m)]
            if P[1] > -9: q.append((P, lambda V=V, Fc=Fc, i=i: c.solid(V, Fc, WH, 12, seed=i * 40)))
        c.sort(q)
    else:
        P = O + A((.03 * jol, 0, .06 * jol - 6.5 * (1 - arr))); c.solid(box_v(P, rot(), (4.4, 1.3, 4.4)), CUBE[1], WH, 16); g = (n / 16.) ** 1.5 * len(ED); q = lambda k: P + A((k[0], -.66, k[1]))
        for j, (a, b) in enumerate(ED): c.path([q(a), q(b)] if math.hypot(a[0], a[1] - 2.2) < math.hypot(b[0], b[1] - 2.2) else [q(b), q(a)], WH, 11, cl(g - j), seed=j)
    j = min(16, n); nx, pv = (T17[j], T17[j - 1] if j else T17[0] - .7) if n < 17 else (99, T17[-1]); d = nx - t; up = ease(seg(t, pv + .03, .3)) * (1 - into(cl(1 - d / .13), 2)) if n < 17 else 0.; go = ease(seg(boom, .15, .5)) if boom > 0 else 0
    a = .95 * up; H0 = A((9.7 + 6 * go, .9, 4.3 + 2 * go + 6 * (1 - arr))); L = 3.2; tip = H0 + A((-math.cos(a) * L, 0, math.sin(a) * L)) ; R = rot(roll=a); hd = [[(x * 1.0 * .62, z) for x, z in HAMMER[0]], [(x * .62, z) for x, z in HAMMER[1]]]
    if go < 1: h1, h2 = tip + A((0, 0, 0)), H0; nrm = A((math.sin(a), 0, math.cos(a))) * .11; Q = [h1 + nrm, h2 + nrm, h2 - nrm, h1 - nrm]; c.fill(c.px(Q)); c.path(Q + Q[:1], WH, 12); c.icon([[(x * .8, z * 1.0 - .32) for x, z in HAMMER[0]], [(-.5, -.52), (.5, -.52)]], tip + A((math.sin(a) * -.2, -.05, -.25)), 1.65, WH, 15, R=R)
    if n: k = 1 + .22 * bump(t, T17[n - 1] - .02, .22); c.say(str(n), (-6.2, 1, 1.4), 2.3 * k, col=GRN if n == 17 else WH); c.say('TIMES', (-6.2, 1, -.75), .8, seg(t, T17[0] + 1.7, .4), col=GRN if n == 17 else WH)
push(608.2, 610.9, 1.06)

# ---- 14  understanding it: gut, heart, body, mind; then some repetition -------------------------------------------------------
@shot(611.3, 619.9)
def sinks_in(c, t):
    O = A((6.5, 2, -.4)); q = lambda x, z: O + A((x, 0, z)); all_ = ease(seg(t, 5.3, .5)); S = [(7.1 + .33 * i) for i in range(4)]; hop = .09 * sum(bump(t, s, .25) for s in S); col = mix(WH, GRN, all_); body = [(-2.0, -2.3), (-1.95, -.3), (-1.7, .35), (-1.1, .75), (-.42, .9), (-.36, 1.25)]; body = body + [(-x, z) for x, z in body[::-1]]
    g = ease(seg(t, 0, .8)); k = 1 + hop; H_ = [q(x * k, (z - 2.4) * k + 2.4) for x, z in _c(0, 2.4, 1.18, -72, -72 - 324, 34)]; bd = [q(x, z) for x, z in body]
    if g > .5: c.fill(c.px(bd)); c.fill(c.px(H_))
    c.path(bd, col, 16, g, seed=1); c.path(H_, col, 16, ease(seg(t, .2, .8)), seed=2)
    J = ((.12, (0, -1.5)), (1.6, (-.55, .05)), (2.5, (1.3, -.45)), (3.4, (0, 2.45)))                                # intuitively, emotionally, physically, mentally
    HEART = [[(0, -.42), (-.45, .05), (-.47, .28), (-.3, .43), (-.12, .4), (0, .24), (.12, .4), (.3, .43), (.47, .28), (.45, .05), (0, -.42)]]; ic = ((('bolt'), 1.1), (HEART, .95), ('hand', 1.15), (BULB, 1.55))
    for i, ((a, p), (s, z)) in enumerate(zip(J, ic)):
        u = spring(seg(t, a + .2, .5))
        if t > a + .2: beat = 1 + (.09 * max(0, math.sin(t * 6.5)) if i == 1 else 0) + .25 * hop; c.icon(s, q(*p), z * u * beat, GRN, 14, paper=False, seed=i * 11)
    dots = [q(*p) for _, p in J]
    for s in S:
        u = seg(t, s - .75, .75)
        if 0 < u < 1: c.icon('bubble', bez((-9.5, 2, .6), (-1, 7, 4.2), q(-1.3, 2.2), ease(u) * .5 + u * .5), 1.35 * (1 - .4 * u), WH, 14, R=rot(roll=.2 * (1 - u)))
    if t > 7.1: u = seg(t, 7.1, 1.3); [c.path([q(math.cos(a) * r, 2.4 + math.sin(a) * r) for a in np.linspace(.5, 2.65, 16)], GRN, 11 * (1 - v)) for v in [(seg(t, s, .7)) for s in S] if 0 < v < 1 for r in [1.35 + .9 * out(v)]]
push(620.4, 626.0, 1.06)

# ---- 15  not one conversation, not one call, not one meeting: one thread snaps, many hold --------------------------------------
@shot(626.5, 636.0)
def threads(c, t):
    B = sim('a3_rope'); pull = ease(seg(t, 7.55, .7)); tug = .12 * (damp(t, 2.8, 3, 6) + damp(t, 4.95, 3, 6) + damp(t, 5.6, 3, 6)); ok = seg(t, 7.7, .4); a, b = A((-7.0, 3., .8)), A((7.7 - 1.15 * pull, 3., .8)); fx = lambda P, s: A((lerp(a[0], b[0], (P[0] * s + 7.4) / 14.8), P[1], P[2]))
    for d0, d1, cut, s in ((.35, 1.7, 2.8, 1), (3.75, .75, 4.95, -1), (5.1, .32, 5.6, 1)):
        if t < d0: continue
        T = t - cut; gone = ease(seg(T, 1.15, .4)); L = [fx(B.pose(i, max(0, T))[0], s) for i in range(B.n)]; L = L if s > 0 else L[::-1]; col = mix(WH, RED, seg(T, -.02, .1)); kk = 25 if s > 0 else B.n - 25
        if T < 0: c.path(L, WH, 13, ease(seg(t, d0, d1)), seed=4)
        elif gone < 1: c.path(L[:kk], col, 13, 1 - gone, seed=4); c.path(L[kk:][::-1], col, 13, 1 - gone, seed=5)
    n = 11; tw = ease(seg(t, 7.75, .7))
    for i in range(n):
        p = out(seg(t, 6.72 + i * .085, .5), 2)
        if p <= 0: continue
        u = np.linspace(0, 1, 46); f = i / (n - 1) - .5; spread = f * 3.6 * np.sin(math.pi * u); x = lerp(a[0], b[0], u); th = i * 6.283 / 3 + u * 34; z = lerp(a[2], b[2], u) + (1 - tw) * spread + tw * .2 * np.sin(th) * np.minimum(1, 6 * u * (1 - u) * 2) - .25 * np.sin(math.pi * u) * (1 - tw)
        if tw < .5 or i < 3: c.path(np.stack([x, 3 + 0 * u, z], 1), mix(WH, GRN, seg(t, 7.6, .4)), 11, p, seed=i)
        elif tw < 1: c.path(np.stack([x, 3 + 0 * u, z], 1), mix(WH, GRN, seg(t, 7.6, .4)), 11 * (1 - tw) * 2, p, seed=i)
    g = out(seg(t, 0, .6)); phone3(c, a + (-.5 - 4 * (1 - g), -.05, 0), rot(yaw=-.3, roll=-.05 - tug), 3.3, 1.8, .35, mix(WH, GRN, ok), 15); c.icon('shop', b + (.75 + 4 * (1 - g) + tug, -.05, .2), 3.6, mix(WH, GRN, ok), 15, R=rot(yaw=.25, roll=tug * .6))
    if t > 8.25: c.icon('tick', b + (.7, -.3, 2.85), 1.7, GRN, 18, seg(t, 8.25, .35), paper=False)

# ---- 16  ghosted for three months, then he answers ----------------------------------------------------------------------------
@shot(636.4, 647.7)
def ghosted(c, t):
    Pp = A((6.7, 1.5, .9)); g = out(seg(t, 0, .5)); ans = 9.05; ring = [3.9 + .56 * i for i in range(9)]; hitk = sum(damp(t, r, 7, 5.5) for r in ring if 0 < t - r < .9) * (t < ans); quiet = ease(seg(t, .9, .4)) * (1 - ease(seg(t, 3.8, .2))); yes = ease(seg(t, ans, .35)); col = mix(mix(WH, (120, 120, 120), .5 * quiet), GRN, yes)
    if yes > 0: c.glow(Pp, 5, GRN, .4 * yes)
    for i, r in enumerate(ring):                                                       # calls keep coming, past him, into the phone
        u = seg(t, r - .8, .8)
        if 0 < u < 1: c.icon('phone', bez((-11, 3 + i % 3, -.6 + 1.1 * (i % 3)), (0, 8, 2.6), Pp + (-1.2, .3, 0), ease(u)), 1.55 * (1 - .35 * u), WH, 14, R=rot(roll=.5 - u * .7))
    R = rot(yaw=.18, roll=.13 * hitk); S = 4.6 * (1 + .06 * spring(seg(t, ans, .5)) * (t > ans)); O = Pp + (5 * (1 - g), 0, .25 * abs(hitk)); phone3(c, O, R, S, S * .56, .4, col, 16, tint=.6 * yes); q = lambda x, z: A((x * S, -.24, z * S)) @ R.T + O
    if t < ans:
        c.path([q(-.15, -.18), q(.15, -.18)], col, 9); k = .06; X = -.12 + .24 * ease(seg(t, ans - .4, .38)); c.path([q(X + a * k, -.18 + b * k) for a, b in _c(0, 0, 1, n=16)], GRN if t > 8.4 else col, 13); c.icon('person', q(0, .16), 1.2, col, 13, R=R, paper=False)
        if 3.9 < t: [arcs(c, Pp + (s * .7, 0, .7), t, WH, 1.35, 2, s, 13) for s in (-1, 1)]
    else: c.icon('tick', q(0, .08), 1.75, GRN, 20, seg(t, ans, .3), R=R, paper=False)
    u = seg(t, .95, 2.1)                                                               # the ghost slips out and drifts off behind his head
    if 0 < u < 1: e = ease(u); s = 2.7 * out(seg(u, 0, .25)) * (1 - ease(seg(u, .85, .15))); c.icon(GHOST, bez((6.5, 1.2, 1.2), (4.8, 5, 5.6), (-7.6, 5, 3.2), e) + A((0, 0, .22 * math.sin(t * 5))), s, WH, 15, R=rot(roll=.16 * math.sin(t * 3.2)))
    for i, a in enumerate((2.0, 2.18, 2.36)):
        d = out(seg(t, a, .4)) + .1 * damp(t, a + .3, 2, 7); f = max(0, t - 3.45 - .5 * i * .3)
        if t > a and f < 1.3: P = A((-8.55 + 2.2 * i, 2, .1 + 6 * (1 - d))) + A((-3 * f, -2 * f, 3.2 * f - 11 * f * f)); Rc = rot(roll=-2.2 * f); c.icon('calendar', P, 2.05, WH, 14, R=Rc, seed=i * 20); c.path([A((x, -.05, z)) @ Rc.T + P for x, z in ((-.55, .1), (.55, -.75))], RED, 16, seg(t, a + .3, .16)); c.path([A((x, -.05, z)) @ Rc.T + P for x, z in ((.55, .1), (-.55, -.75))], RED, 16, seg(t, a + .42, .16))
    if yes > 0: c.path([bez((-9.8, 2, -.4), (0, 6, 3), O + (-1.35, 0, 0), v) for v in np.linspace(0, 1, 40)], GRN, 14, ease(seg(t, ans + .1, .6)))

# ---- 17  "you keep sending it through": it all bounces off the door until the door goes over -----------------------------------
@shot(653.4, 660.5)
def keep_sending(c, t):
    B = sim('a3_mail'); th = []; go = ease(seg(t, 5.4, .5)); arr = out(seg(t, 0, .45)); P, R, _ = B.pose(0, t); floor_marks(c, -2.4, .3 * ease(t / .5), 14)
    if go > 0: c.glow(A((8.2, 5, .6)), 4.5, GRN, .5 * go)
    jol = sum(damp(t, x, 6, 9) for x in (.55, 1.15, 1.6, 2.35, 2.75, 3.1, 3.7, 4., 4.25, 4.5, 4.7, 4.9, 5.05, 5.2) if 0 < t - x < .5) * (t < 5.35)
    def dr():
        Q = P + (.05 * jol, 0, -7 * (1 - arr)); col = mix(WH, GRN, go); vis = c.solid(box_v(Q, R, (.3, 3.4, 5.3)), CUBE[1], col, 15); c.path([A((-.16, y, z)) @ R.T + Q for y, z in ((-1.25, -2.2), (-1.25, 2.2), (1.25, 2.2), (1.25, -2.2), (-1.25, -2.2))], col, 9); c.path([A((-.17, -1.0 + .16 * a, -.1 + .16 * b)) @ R.T + Q for a, b in _c(0, 0, 1, n=12)], col, 11)
    fr = [c.px(box_v(A((7.3, 3.2, .25)), rot(yaw=math.radians(38)), (.3, 3.75, 5.6)))]; Rf = rot(yaw=math.radians(38)); O = A((7.3, 3.2, .25 - 7 * (1 - arr))); c.path([A((.0, y, z)) @ Rf.T + O for y, z in ((-1.95, -2.65), (-1.95, 2.85), (1.95, 2.85), (1.95, -2.65))], mix(WH, GRN, go), 14); th.append((P + (0, .4 + 2 * go, 0), dr))
    for i in range(1, B.n):
        P1, R1, _ = B.pose(i, t); T = t * F
        if P1[0] < -11.4: continue
        col = GRN if go > .3 and i > 11 else WH; th.append((P1, lambda P1=P1, R1=R1, i=i, col=col: phone3(c, P1, R1, 1.5, .85, .16, col, 13, seed=i * 80) if i < 4 else mail3(c, P1, R1, col=col, wd=13, seed=i * 80)))
    c.sort(th)
push(661.0, 669.6, 1.06)
