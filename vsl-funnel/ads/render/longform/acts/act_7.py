"""Act 7, 1350 to 1626: the price, the structure, the numbers, the 23,000, and the plus sign.
Every scene reads T = the edited-timeline second, so each move sits on the word that causes it."""
from motion import *
from motion import _c
import random
TAU = 2 * math.pi; up = np.array((0, 0, 1.))
def sq(x): """a landing: 1, quick squash, back to 1"""; return 1. if x <= 0 else 1 - .22 * math.exp(-9 * x) * math.cos(22 * x)
def bump(x, d=.4, h=1.): return h * math.sin(cl(x / d) * math.pi)
# ---- the price tag, the act's own object: a card with two cut corners, a hole and a string
TW, TH, CH = 4.6, 2.5, .62
def tagpoly(w=TW, h=TH, ch=CH): return [(-w / 2, -h / 2), (-w / 2, h / 2 - ch), (-w / 2 + ch, h / 2), (w / 2 - ch, h / 2), (w / 2, h / 2 - ch), (w / 2, -h / 2)]
def tag(c, o, R, text='', size=1., col=WH, p=1., tp=1., k=1., tcol=None, hatch=0., ts=.74, drop=.12, e=0.):
    fr = lambda x, z: np.asarray(o, float) + R @ np.array((x * k, 0, z * k)); q = c.px([fr(*a) for a in tagpoly()]); s = c.scale(o) * min(1, .5 + .5 * k)
    if p > .4: c.fill(q)
    if hatch > 0: c.hatch(tagpoly(), fr, GRN, 12 * k, hatch, gap=.2, seed=900)
    c.outline(q, col, 16 * s, p, 3); c.pen(c.px([fr(.13 * math.cos(a), TH / 2 - .27 + .13 * math.sin(a)) for a in np.linspace(0, 6.5, 16)]), col, 10 * s, cl(p * 3 - 2), 9)
    if text: w, h = TW * ts / 2 * size, TH * .37 * size; c.words(text, c.px([fr(x * w, z * h - drop) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), tp, tcol or col, fit=True, e=e)
    return fr
def string(c, a, b, p=1., p0=0., sag=0., col=WH, w=9): a, b = np.asarray(a, float), np.asarray(b, float); c.path([a + (b - a) * u - up * sag * math.sin(u * math.pi) for u in np.linspace(0, 1, 9)], col, w, p, p0, seed=77)
def hang(P, L, a): """a tag swinging from P: its centre and turn"""; return np.asarray(P, float) + (-(L + TH / 2 - .27) * math.sin(a), 0, -(L + TH / 2 - .27) * math.cos(a)), rot(roll=a)
def swing(t, a0, w=3.6, k=.75): return a0 * math.exp(-k * t) * math.cos(w * t)
# ---- a small marker man
def man(c, o, s=1., col=WH, walk=None, arms=(-.35, .35), w=12, face=1, p=1., R=None, squash=1.):
    """o = where his feet stand, s = height/2. arms = angle of each arm from hanging down (radians, + = to the right). walk = stride phase"""
    o = np.asarray(o, float); R = np.eye(3) if R is None else R; P = lambda x, z: o + R @ np.array((x * s, 0, z * s * squash)); hip, neck = (0, .82), (0, 1.42); L = []
    if walk is None: L += [[hip, (-.12, .42), (-.2, 0)], [hip, (.12, .42), (.2, 0)]]
    else:
        for g in (0, math.pi): f = math.sin(walk + g); lift = max(0, math.cos(walk + g)) * .22; L.append([hip, (.2 * f + .1 * face, .45 + lift * .5), (.36 * f, lift)])
        arms = (.55 * math.sin(walk), -.55 * math.sin(walk))
    for a in arms: L.append([(0, 1.3), (.3 * math.sin(a), 1.3 - .3 * math.cos(a)), (.6 * math.sin(a * 1.12), 1.3 - .6 * math.cos(a * 1.12))])
    for i, l in enumerate(L): c.path([P(*x) for x in l], col, w, p, seed=i + 3)
    c.path([P(*neck), P(.02, 1.1), P(*hip)], col, w * 1.1, p, seed=8); h = [P(x, z) for x, z in _c(0, 1.68, .25)]; c.fill(c.px(h)); c.path(h, col, w, p, seed=9)
def bubble(c, o, text, w=1.5, h=.95, g=1., col=WH, side=1, tsize=.7):
    if g <= .02: return
    o = np.asarray(o, float); q = [o + np.array((x * w / 2 * side * g, 0, (z * h / 2 + h * .75) * g)) for x, z in ((-1, 1), (1, 1), (1, -1), (-.1, -1), (-.55, -1.75), (-.5, -1), (-1, -1), (-1, 1))]; q = c.px(q); c.fill(q); c.pen(q, col, 13, 1., 5); a = q[[0, 1, 2, 6]] if side > 0 else q[[1, 0, 6, 2]]; m = a.mean(0); c.words(text, m + (a - m) * tsize, 1., col, fit=True)
def prism(c, poly, th, o, R, col=WH, w=12, sx=1., sz=1., **k):
    """a flat shape with thickness, turned in the room"""
    n = len(poly); V = np.array([(x * sx, y, z * sz) for y in (-th / 2, th / 2) for x, z in poly]) @ R.T + np.asarray(o, float); ar = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n)); f = list(range(n)) if ar > 0 else list(range(n))[::-1]
    F = [tuple(f), tuple(i + n for i in f[::-1])] + [(f[i], f[i] + n, f[(i + 1) % n] + n, f[(i + 1) % n]) for i in range(n)]; return c.solid(V, F, col, w, seed=k.pop('seed', 0), **k)

# ---------------------------------------------------------------- 1355  no one pays that price: the string snaps, the business goes down the drain
@shot(1355.4, 1363.3)
def price_falls(c, t):
    T = 1355.4 + t; SN = 1357.75; P = (6.5, 0, 5.9); L = 3.47; fall = T - SN
    a = .08 + (keys(T, (1355.4, -1.05), (1356.05, .0)) + .5 * swing(max(0, T - 1356.05), 1, 4.2, 1.5) * math.sin(min(1, (T - 1356.05) * 5)) if T < SN else 0); red = ease((T - 1358.3) / .35)
    if fall < .17:
        o, R = hang(P, L, a); string(c, P, o + R @ np.array((0, 0, TH / 2 - .14))); return tag(c, o, R, 'your price', size=1.05)
    string(c, P, (P[0] - .3 * math.sin(fall * 9) * math.exp(-fall * 3), 0, 4.4 + 2.4 * ease(fall / .7)), 1.)
    o, R, _ = sim('a7_tagfall').pose(0, fall); C = np.array((6.2, 0, -.75)); u = seg(T, 1360.95, 2.1); g = ease(seg(T, 1360.7, .7)) * (1 - ease(seg(T, 1362.75, .45)))
    if g > 0:                                                                   # the drain opens under it
        for i in range(5):
            r = np.linspace(3.1, .18, 34); th = i * TAU / 5 + 3.4 * np.log(3.1 / r) - (T - 1360.7) * 3.2; c.path([C + (rr * g * math.cos(h), rr * g * .42 * math.sin(h), rr * g * .42 * math.sin(h) - .5 * (1 - rr / 3.1) ** 2) for rr, h in zip(r, th)], RED, 12 if i % 2 else 8, seed=i)
    if u < 1:
        s = ease(u); r = 1.9 * (1 - s) * math.sin(min(1, u * 4) * math.pi / 2); h = 1.2 + 9 * s * s; k = 1 - .97 * into(u, 2); o = o * (1 - ease(u * 3)) + (C + (r * math.cos(h), 0, r * .42 * math.sin(h) - .3 * s)) * ease(u * 3); tag(c, o, R @ rot(roll=7.5 * s * s), 'your price', col=mix(WH, RED, red), k=k, size=1.05)

# ---------------------------------------------------------------- 1367  two of the five walk out behind him, the door shuts
@shot(1367.7, 1371.75)
def two_left(c, t):
    T = 1367.7 + t; z = -1.45; op = ease(seg(T, 1369.0, .45)) * (1 - into(seg(T, 1371.2, .22), 2)); D0 = np.array((7.6, 1.2, z)); kick = bump(T - 1371.42, .3, .05)
    c.path([(-9.4, 1, z), (9.4, 1, z)], WH, 9, ease(t / .8), seed=2)
    j = [D0 + (0, 0, 0), D0 + (0, 0, 3.9), D0 + (1.75, 0, 3.9), D0 + (1.75, 0, 0)]; dp = ease(seg(T, 1368.3, .6)); c.path(j, WH, 15, dp, seed=4)
    y = 1.25 * op; leaf = [D0 + (1.75 - 1.75 * math.cos(y) + kick, -1.75 * math.sin(y), h) for h in (0, 3.9)]; leaf = [leaf[0], leaf[1], D0 + (1.75, 0, 3.9), D0 + (1.75, 0, 0)]
    for i, x in ((3, -4.6), (4, -3.4)):                                        # the two who go
        u = seg(T, 1369.35 + .28 * (4 - i), 1.75); xx = x + (8.45 - x) * (u if u < .001 else .5 * u + .5 * ease(u)); g = spring(T - 1367.8 - .08 * i, .55, 10)
        if xx < 8.35: man(c, (xx, 1.2, z + .05 * abs(math.sin(u * 22))), 1.18 * max(.02, g), mix(WH, RED, ease(seg(T, 1369.3, .3))), walk=u * 22 if u > 0 else None)
    if dp > .6: q = c.px(leaf); c.fill(q); c.outline(q, WH, 13, cl(dp * 2.5 - 1.5), 6); c.path([leaf[0] + (leaf[3] - leaf[0]) * .14 + up * 1.8, leaf[0] + (leaf[3] - leaf[0]) * .16 + up * 1.95], WH, 20, seed=8)
    for i in range(3):
        g = spring(T - 1367.8 - .08 * i, .55, 10); f = into(seg(T, 1371.42 + i * .03, .33), 2)
        if f < 1: man(c, (-8.2 + 1.2 * i, 1., z + bump(T - 1371.4, .2, .1) - 6 * f), 1.18 * max(.02, g), arms=(-.35 - 1.5 * ease(seg(T, 1370.4, .3)) * (i == 2), .35))

# ---------------------------------------------------------------- 1371  the old system: the cabinet lands, every drawer coughs up paper
@shot(1371.75, 1375.6)
def old_system(c, t):
    T = 1371.75 + t; z0 = -1.7; x = -6.7; fall = into(seg(T, 1371.75, .42), 2); lz = 7 * (1 - fall); s = sq(T - 1372.17); W0, H0 = 2.7, 4.6; tilt = .05 * math.exp(-3 * max(0, T - 1372.17)) * math.sin(18 * max(0, T - 1372.17)); go = into(seg(T, 1375.0, .5), 2); R = rot(yaw=.42, roll=tilt - .9 * go); o = np.array((x - 3 * go, 1.4, z0 + H0 / 2 * s + lz - 3 * go)); B = sim('a7_pages'); tt = T - 1372.35
    A = []; F = []
    for i in range(B.n):
        t0 = .2 + (i // 6) * .22 + (i % 6) * .05
        if tt < t0 - .02: continue
        p, Q, _ = B.pose(i, tt); (A if p[1] > .2 else F).append((p, Q, i))
    def page(p, Q, i):
        q = c.px([p + Q @ np.array(v) for v in ((-.48, 0, -.6), (-.48, 0, .6), (.48, 0, .6), (.48, 0, -.6))])
        if q[:, 1].min() > H + 50: return
        k = min(1.5, c.scale(p)); c.fill(q); c.outline(q, WH, 10 * k, seed=i); [c.pen(c.px([p + Q @ np.array((-.28, 0, h)), p + Q @ np.array((e, 0, h))]), WH, 6 * k, seed=i + 5) for h, e in ((.25, .28), (0, .28), (-.25, .08))]
    c.cube(o, (W0, 1.7, H0 * s), R, w=15, seed=3)
    for d in range(3):
        g = spring(T - 1372.5 - .22 * d, .4, 13) * .8; h = (1 - d) * 1.42 * s; q = o + R @ np.array((0, -.86 - g / 2, h)); c.cube(q, (W0 * .86, max(.02, g), 1.2 * s), R, w=12, seed=20 + d * 9); f = o + R @ np.array((0, -.87 - g, h)); c.path([f + R @ np.array((-.35, 0, .1)), f + R @ np.array((-.33, 0, -.12)), f + R @ np.array((.33, 0, -.12)), f + R @ np.array((.35, 0, .1))], WH, 10, seed=50 + d)
    c.sort([(p, lambda p=p, Q=Q, i=i: page(p, Q, i)) for p, Q, i in A + F])
push(1376.0, 1381.0, 1.05)

# ---------------------------------------------------------------- 1381  THE STRUCTURE: $10M, cut in ten, round behind his head, paid one by one
SX, SY = [-8.45, -7.05, -5.75, -4.6, -3.55, 4.05, 5.05, 6.15, 7.35, 8.6], [0, 1.7, 3.6, 5.8, 8.4, 8.4, 5.8, 3.6, 1.7, 0]; CUT, PAY, GAP = 1385.2, 1389.0, .33
def cub(p0, p1, p2, p3, u): v = 1 - u; return v ** 3 * p0 + 3 * v * v * u * p1 + 3 * v * u * u * p2 + u ** 3 * p3
@shot(1381.6, 1394.6)
def ten_slabs(c, t):
    T = 1381.6 + t; P = np.array((-6.1, 0, 5.9)); s0 = 1.13; L = 3.55; a = keys(T, (1381.6, 1.25), (1382.35, -.05)) if T < 1382.35 else .3 * math.exp(-1.15 * (T - 1382.35)) * -math.sin(3.7 * (T - 1382.35)) - .05 * math.exp(-3 * (T - 1382.35)); o, R = hang(P, L, a); w, h = TW * s0, TH * s0
    if T < CUT + .42:
        g = ease(seg(T, CUT, .3)); string(c, P, P + (o + R @ np.array((0, 0, h / 2 - .16)) - P) * (1 - g), 1., sag=.3 * bump(T - CUT, .3)); fr = tag(c, o, R, '$10M', k=s0, size=1.2, ts=.8, e=ease(seg(T, CUT + .1, .3)))
        for i in range(1, 10): x = -TW / 2 + TW * i / 10; tp = min(TH / 2, TH / 2 - CH + (TW / 2 - abs(x))); c.path([fr(x, tp + .16), fr(x, -TH / 2 - .16)], RED, 12, ease(seg(T, CUT - .06 + .032 * i, .16)), seed=20 + i)
        return
    B = []
    for i in range(10):
        a0, b0 = -w / 2 + w * i / 10, -w / 2 + w * (i + 1) / 10; m = (a0 + b0) / 2; ch = CH * s0; hz = lambda x: min(h / 2, h / 2 - ch + (w / 2 - abs(x))); xs = sorted({a0, b0} | {x for x in (-w / 2 + ch, w / 2 - ch) if a0 < x < b0}); poly = [(b0 - m, -h / 2), (a0 - m, -h / 2)] + [(x - m, hz(x)) for x in xs]
        q = 9 - i; u = ease(seg(T, CUT + .5 + .1 * q, 1.75)); gp = ease(seg(T, CUT + .38, .3)) * (i - 4.5) * .09; p0 = o + (m + gp, 0, 0); k = 1 + SY[i] / D; p3 = np.array((SX[i] * k, SY[i], .95 * k - .35)); far = i > 4
        p = cub(p0, np.array((1. if far else 3.5, 5.5, 3.2)), np.array((7.5, 10., 2.2)) if far else np.array((3.5, 15., 2.4)), p3, u); yaw = -u * TAU * (1 if far else 1) + (-.34 if far else .34) * u; pay = T - PAY - GAP * i; bow = -bump(pay, .4, .34) if pay > 0 else 0; wave = bump(T - 1392.75 - .07 * i, .5, .4); ex = into(seg(T, 1393.75 + .05 * abs(i - 4.5), .75), 2); p = p + (0, 26 * ex, wave + bow)
        B.append((p, i, rot(yaw=yaw, roll=.25 * math.sin(u * math.pi)), poly, 1 + .62 * u, 1 + .1 * u, pay, u, k))
    def one(p, i, R, poly, sx, sz, pay, u, k):
        prism(c, poly, .42, p, R, WH, 13, sx, sz, seed=i * 31); fr = lambda x, z: p + R @ np.array((x * sx, -.215, z * sz)); top = max(z for _, z in poly) * sz
        if pay > 0: c.hatch(poly, fr, GRN, 15, ease(pay / .42), gap=.2, seed=i * 7); c.outline(c.px([fr(*a) for a in poly]), GRN, 13 * c.scale(p), ease(pay / .3), i * 9)
        if -.26 < pay < .1: v = into((pay + .26) / .3, 2); c.coin(p + (0, -.1, top + 2.6 * (1 - v) - .1), .3, .08, rot(yaw=6 * (1 - v)), w=11)
        if pay > .08: c.say(str(i + 1), p + (0, 0, top + .52 * k), .62 * k * max(.05, spring(pay - .08, .5, 13)), 1., GRN)
    c.sort([(b[0], lambda b=b: one(*b)) for b in B])
push(1384.8, 1392.6, 1.05)

# ---------------------------------------------------------------- 1405  everyone sits on the market line, his business goes above it
@shot(1405.7, 1413.0)
def above_market(c, t):
    T = 1405.7 + t; z = .15; X = [-8.3, -6.2, -4.1, 0, 4.2, 6.5, 8.8]; hero = 5; y = 1.
    h = z + 1.75 * (spring(T - 1406.75, .5, 8.5)) + 1.35 * spring(T - 1409.75, .5, 8.5); gr = ease(seg(T, 1406.75, .4)); out_ = lambda i: into(seg(T, 1412.4 + .04 * i, .5), 2)
    for i, x in enumerate(X):
        if i in (3,): continue
        g = spring(T - 1405.75 - .06 * i, .65, 8); top = (h if i == hero else z + bump(T - 1406.85 - .04 * abs(i - hero), .35, .18) + bump(T - 1409.85 - .04 * abs(i - hero), .35, .18)); top = -5.6 + (top + 5.6) * g - 7 * out_(i); col = mix(WH, GRN, gr) if i == hero else WH; b = -6.2
        c.cube((x, y, (top + b) / 2), (1.5, 1., top - b), col=col, w=12, seed=i * 40, tint=.25 * gr if i == hero else 0); c.icon('shop', (x, y - .1, top + .68), 1.36, col, 13, 1., seed=i * 40 + 20)
    l = ease(seg(T, 1405.95, .75)) - 0; e = ease(seg(T, 1412.3, .4)); zz = z + 1.62
    for k in range(26):                                                       # the going rate, dashed, right through the room behind his head
        x0 = -9.6 + k * .75
        if l * 26 > k and e * 26 < k + 1 and not (abs(x0 + .2 - X[hero]) < .95 and gr > .05): c.path([(x0, y - .6, zz), (x0 + .42, y - .6, zz)], WH, 9, seed=k)
    c.say('market rate', (-6.4, .2, zz + .62), .62, ease(seg(T, 1406.0, .7)), e=e)

# ---------------------------------------------------------------- 1420  bragging rights: sold, 10X drops from the sky, his friends throw him in the air
TOSS = [1427.55, 1428.45, 1429.35]
@shot(1420.7, 1430.4)
def bragging(c, t):
    T = 1420.7 + t; z = -1.75; e = into(seg(T, 1429.95, .45), 2); hit = bump(T - 1424.02, .3, .22); y = .6; x = -5.9
    B = sim('a7_tenx'); wd = (1.0, 1.75, 1.7)
    for i, ch in enumerate('10X'):
        p, R, _ = B.pose(i, T - 1423.02)
        if T > 1423.02 and p[2] < 7: p = p + (0, 0, bump(T - TOSS[0] - .55, .3, .12) + bump(T - TOSS[1] - .55, .3, .12) - 9 * e); c.words(ch, c.px([p + R @ np.array((a * (1.55 if i else .95), 0, b * 1.75)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), 1., GRN, fit=True)
    c.path([(3.4, 1, -.42), (9.5, 1, -.42)], WH, 10, ease(seg(T, 1422.6, .6)) - e, seed=61)
    g = spring(T - 1420.8, .6, 9); sh = into(seg(T, 1425.3, .5), 2); sold = T - 1421.75
    if sh < 1:                                                                # his shop, the sign swings round to SOLD
        so = np.array((x - 1.3, y + .4, z + 1.35 * g + hit - 7 * sh)); c.icon('shop', so, 2.9 * max(.02, g), WH, 15, seed=30)
        if sold > 0: f = math.pi * (1 - out(sold / .5, 3)) * 1.5; R = rot(yaw=f, roll=.3 * math.exp(-2.5 * sold) * math.sin(8 * sold) - .08); fr = lambda a, b: so + (0, -.35, .35) + R @ np.array((a, 0, b)); q = c.px([fr(-1.15, .5), fr(1.15, .5), fr(1.15, -.5), fr(-1.15, -.5)]); c.fill(q); c.outline(q, RED if 0 else GRN, 14, 1., 40); c.words('SOLD', c.px([fr(-.95, .42), fr(.95, .42), fr(.95, -.42), fr(-.95, -.42)]), 1. if math.cos(f) > 0 else 0, GRN, fit=True)
    # him: walks on, chest out, then up
    my = 0.; air = 0
    for k in TOSS: my += bump(T - k, .8, 1.75); air = max(air, bump(T - k, .8))
    lift = ease(seg(T, 1426.75, .45)) * 1.55; ar = lerp(.5, 2.5, ease(seg(T, 1421.75, .3)) * (1 - ease(seg(T, 1422.5, .3))) + ease(seg(T, 1424.0, .25))); mx = x + 1.05 - 1.05 * ease(seg(T, 1425.4, .6)); mz = z + lift + my + hit - 8 * e
    fr_ = [(-1.95, 0), (-.75, 1), (.75, 2), (1.95, 3)]
    man(c, (mx, y, mz), 1.25 * max(.02, spring(T - 1420.95, .6, 9)), GRN if T > 1424 else WH, arms=(-ar - .3 * air, ar + .3 * air), w=14, R=rot(roll=.25 * math.sin(T * 5) * air))
    for dx, i in fr_:
        u = seg(T, 1425.75 + .1 * i, .95); sx = (-1 if dx < 0 else 1) * 9; px_ = x + dx - (0 if dx < 0 else 0) + (-6 * (1 - ease(u)) if dx < 0 else 0); zz = z + abs(math.sin(u * 9.4)) * .35 * (u < 1) - 8 * e; pz = zz
        if dx > 0: px_ = x + dx; pz = zz - 5.5 * (1 - back(u))
        man(c, (px_, y - .5, pz - .12), 1.12, arms=(-lerp(.5, 2.75, ease(seg(T, 1426.7, .3))), lerp(.5, 2.75, ease(seg(T, 1426.7, .3)))) if u >= 1 else (-.5, .5), walk=None if u >= 1 or dx > 0 else u * 16, w=12, face=1)
    for (bx, bz, s), b in zip(((-8.3, .75, 1), (-3.5, .95, -1), (-8.1, 2.6, 1)), (1429.2, 1429.33, 1429.55)):
        if T > b and e < .5: bubble(c, (bx, -.2, bz + .06 * math.sin(T * 3 + bx)), 'wow!', 1.55, .95, spring(T - b, .5, 14) * (1 - ease(e * 2)), side=s)

# ---------------------------------------------------------------- 1434  the logical brain: one turn of a wheel runs behind his head and starts the rest
def gear(c, o, r, n, a, col=WH, w=14, p=1., hub=.24):
    q = []
    for i in range(n):
        b = a + i * TAU / n; d = TAU / n
        q += [(r - .19, b - .30 * d), (r + .17, b - .17 * d), (r + .17, b + .17 * d), (r - .19, b + .30 * d)]
    P = [np.asarray(o, float) + (m * math.cos(b), 0, m * math.sin(b)) for m, b in q]; P.append(P[0]); c.fill(c.px(P)); c.path(P, col, w, p, seed=int(r * 90)); c.path([np.asarray(o, float) + (hub * math.cos(b), 0, hub * math.sin(b)) for b in np.linspace(0, TAU, 14)], col, w * .8, p, seed=2)
    for i in range(5): b = a + i * TAU / 5; c.path([np.asarray(o, float) + (m * math.cos(b), 0, m * math.sin(b)) for m in (hub + .12, r - .5)], col, w * .8, p, seed=5 + i)
GR = [(-6.5, .7, 1.95, 16), (-2.0, 1.75, 0, 0), (0, 0, 0, 0)]
BRAIN = [(-.1, -2.15), (-1.3, -1.95), (-2.1, -1.35), (-2.75, -.55), (-2.6, .45), (-2.85, 1.05), (-2.15, 1.75), (-1.35, 1.85), (-.75, 2.35), (.15, 2.15), (1.0, 2.35), (1.75, 1.8), (2.45, 1.45), (2.6, .55), (2.9, -.1), (2.4, -.95), (1.65, -1.25), (1.2, -1.85), (.55, -1.75), (-.1, -2.15)]
def smooth(P, m=6):
    P = np.array(P, float); n = len(P) - 1; Q = []
    for i in range(n):
        a, b, d, e = P[(i - 1) % n], P[i], P[i + 1], P[(i + 2) % n if i + 2 > n else i + 2]
        for u in np.arange(m) / m: Q.append(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3))
    return np.array(Q + [P[-1]])
@shot(1434.0, 1444.2)
def logical_brain(c, t):
    T = 1434.0 + t; y = 1.; G = [(-6.4, .9, 1.9, 19), (-2.15, 1.9, 2.4649, 25), (1.6, 2.1, 1.29, 13), (5.05, 1.45, 1.2, 12), (6.95, 2.55, .995, 10)]
    G = [(-6.5, .7, 1.9, 19)]; ang = [.25, .1, -.18, .62]; rr = [(2.5, 25), (1.5, 15), (1.3, 13), (.9, 9)]
    for (r, n), b in zip(rr, ang): px_, pz, pr, _ = G[-1]; G.append((px_ + (pr + r) * math.cos(b), pz + (pr + r) * math.sin(b), r, n))
    sp = lambda x: 0 if x < 0 else (x * x * .7 if x < .7 else .98 * (x - .35)); drive = sp(T - 1435.15) * .72 * (1 - .0 * T); ex = into(seg(T, 1443.6, .55), 2); a = [0.]
    for i in range(1, 5):                                                     # each wheel meshes with the one before it
        b = math.atan2(G[i][1] - G[i - 1][1], G[i][0] - G[i - 1][0]); n0, n1 = G[i - 1][3], G[i][3]; ph = (b * n0 - (a[-1]) * n0) / TAU; a.append(b + math.pi - (.5 - ph) * TAU / n1 * 1.0)
    dirs = [1, -1, 1, -1, 1]; bx = np.array(((G[3][0] + G[4][0]) / 2 + .15, y, (G[3][1] + G[4][1]) / 2 + .05)); q = [bx + (x * 1.02, .3, z * 1.12 - 7 * ex) for x, z in smooth(BRAIN)]; pb = ease(seg(T, 1434.35, 1.3)); on = ease(seg(T, 1436.75, .5))
    if pb > .6: c.fill(c.px(q))
    c.path(q, mix(WH, GRN, ease(seg(T, 1443.0, .4)) * 0), 16, pb, seed=1)
    for i, (gx, gz, r, n) in enumerate(G):
        g = spring(T - 1434.2 - .16 * i, .65, 8.5); gear(c, (gx, y + (.0 if i % 2 else 0), gz - 7 * ex), r * max(.03, g), n, a[i] + dirs[i] * drive * G[0][3] / n, GRN if False else WH, 14 if r > 1 else 12)
    k = T - 1442.55
    if k > 0 and ex < 1: g = spring(k, .5, 11); c.icon('tick', (bx[0] + .2, -.4, bx[2] - .1 - 7 * ex), 2.9 * (.6 + .4 * g), GRN, 24, out(k / .28), paper=False, seed=5)
push(1436.6, 1441.8, 1.05)

# ---------------------------------------------------------------- 1445  no one else: every other buyer goes over, behind his head and round, one is left standing
@shot(1445.3, 1452.9)
def no_one_else(c, t):
    T = 1445.3 + t; B = sim('a7_domino'); c.cam((0, 0, 1.5), pitch=-.13); tt = (T - 1447.4) * 1.08; ex = into(seg(T, 1452.4, .45), 2)
    def card(i, p, R):
        g = spring(T - 1445.35 - .045 * i, .6, 10) if i < 20 else spring(T - 1445.35 - .9, .6, 10); last = i == B.n - 1; gr = ease(seg(T, 1451.0, .35)) if last else 0; col = mix(WH, GRN, gr); g = max(.03, g)
        if last: p = p + (-.25, 0, bump(T - 1451.0, .45, .4))
        p = p - (0, 0, 1.02 * (1 - g) + 6 * ex * (1 if not last else 1)); sz = 1.02; vis = c.cube(p, (1.25, .2, 2.04 * g), R, col, 13, seed=i * 13, tint=.3 * gr); fr = lambda x, z, d=-.11: p + R @ np.array((x, d, z * g))
        for d, f in ((-.11, CUBE[1][0]),):
            if CUBE[1][0] in vis and g > .4: c.path([fr(x, z) for x, z in _c(0, .42, .2, n=12)], col, 11, seed=i); c.path([fr(-.36, -.55), fr(-.33, -.1), fr(-.14, .08), fr(.14, .08), fr(.33, -.1), fr(.36, -.55)], col, 11, seed=i + 1)
        if CUBE[1][1] in vis and CUBE[1][0] not in vis and g > .4: c.path([fr(x, z, .11) for x, z in _c(0, .42, .2, n=12)], col, 11, seed=i); c.path([fr(-.36, -.55, .11), fr(-.33, -.1, .11), fr(-.14, .08, .11), fr(.14, .08, .11), fr(.33, -.1, .11), fr(.36, -.55, .11)], col, 11, seed=i + 1)
        if last and gr > 0 and ex == 0: c.icon('tick', p + (0, 0, 1.75), 1. * max(.05, spring(T - 1451.05, .5, 12)), GRN, 18, paper=False)
    L = []
    for i in range(B.n): p, R, _ = B.pose(i, max(0, tt)); L.append((p, lambda i=i, p=p, R=R: card(i, p, R)))
    c.sort(L)

# ---------------------------------------------------------------- 1465  the dream price floats off; the second best offer rolls in from behind him
@shot(1465.3, 1479.6)
def second_best(c, t):
    T = 1465.3 + t; z = -1.7; X = 6.5; y = .5; e = into(seg(T, 1479.1, .5), 2); J = [1471.9, 1472.75, 1473.55]; my = sum(bump(T - j, .55, .75) for j in J)
    c.path([(-9.5, y, z), (9.5, y, z)], WH, 9, ease(t / .8) - e, seed=1)
    by = keys(T, (1465.3, -6.), (1467.0, 1.45), (1469.4, 2.0), (1471.7, 2.1), (1473.4, 2.75), (1475.4, 11.)); sw = .09 * math.sin(T * 1.7); o = np.array((X + .15 * math.sin(T * .9), y + .3, by))
    if by < 9:                                                                # the dream: a price on a balloon
        b = o + (.25 * math.sin(T * 1.2), 0, 2.35); tag(c, o, rot(roll=sw), 'dream price', k=.86, size=1.12); string(c, o + rot(roll=sw) @ np.array((0, 0, .95)), b - up * .98); q = [b + (.86 * math.cos(a) * (1 + .1 * math.sin(a)), 0, 1. * math.sin(a)) for a in np.linspace(1.6, 1.6 + TAU, 30)]; c.fill(c.px(q)); c.path(q, WH, 15, seed=5); c.path([b + (.5 * math.cos(a), 0, .6 * math.sin(a)) for a in np.linspace(2.0, 2.8, 8)], WH, 9, seed=6)
    reach = ease(seg(T, 1467.6, .5)) * (1 - ease(seg(T, 1474.5, .5))); up2 = ease(seg(T, 1478.0, .25)); ar = .35 + 2.55 * reach + 2.3 * up2
    mx = X + 1.5
    man(c, (mx, y, z + my + bump(T - 1478.05, .5, .5) - 6 * e), 1.1 * max(.02, spring(T - 1466.4, .6, 9)), mix(WH, GRN, up2), arms=(-ar, ar), w=13)
    u = seg(T, 1475.65, 1.75); xx = lerp(-12.5, 4.35, .35 * u + .65 * ease(u)); gr = ease(seg(T, 1478.0, .35)); col = mix(WH, GRN, gr)
    if u > 0:                                                                 # his offer, on wheels, round the back of his head
        yy = .5 + 2.2 * math.sin(u * math.pi); jolt = .1 * math.exp(-3 * max(0, T - 1477.4)) * math.sin(14 * max(0, T - 1477.4)); g = np.array((xx, yy, z - 6 * e)); c.path([g + (-1.9, 0, .78), g + (1.9, 0, .78)], WH, 16, seed=30)
        tag(c, g + (0, 0, .82 + 1.02), rot(roll=jolt), '2nd best', k=.8, size=1.12, col=col, hatch=0); [c.icon('wheel', g + (dx, -.1, .36), .72, WH, 12, R=rot(roll=xx / .36), seed=40 + dx) for dx in (-1.25, 1.25)]

# ---------------------------------------------------------------- 1480  $10M over ten years: the price unrolls into a road of ten
@shot(1480.4, 1490.3)
def ten_years(c, t):
    T = 1480.4 + t; c.cam((0, 0, 3.4), pitch=-.2); z = -2.3; dn = into(seg(T, 1480.4, .4), 2); ro = seg(T, 1481.55, 1.35); u = .3 * ro + .7 * ease(ro); y0, st = -2.6, 2.15; x = lambda y: 4.6 + .05 * (y - y0); hw = 1.75; Y = y0 + 10 * st * u; gone = into(seg(T, 1489.95, .4), 2)
    gl = lambda i: seg(T, 1489.2 + .05 * i, .3)
    for i in range(9, -1, -1):
        a, b = y0 + i * st + .1, y0 + (i + 1) * st - .1; b = min(b, Y)
        if b <= a + .05: continue
        h = bump(T - 1489.2 - .05 * i, .35, .35); poly = [(-hw, a), (hw, a), (hw, b), (-hw, b)]; fr = lambda q, v: np.array((x(v) + q, v, z + h)); q = c.px([fr(*v) for v in poly]); g = gl(i); c.fill(q)
        if g > 0: c.hatch(poly, fr, GRN, 14, ease(g), gap=.34, seed=i * 9)
        c.outline(q, mix(WH, GRN, cl(g)), 13 * c.scale(fr(0, a)), 1., i * 5)
        if Y > b + .2 or u >= 1: c.words(str(i + 1), c.px([fr(p, a + (b - a) * v) for p, v in ((-.8, .97), (.8, .97), (.8, .03), (-.8, .03))]), cl((Y - b) * .8 + (u >= 1)), mix(WH, GRN, cl(g)), fit=True)
    if u < 1:                                                                 # the roll itself, $10M on its side
        r = .95 * math.sqrt(1 - .86 * u) * sq(T - 1480.8); o = np.array((x(Y), Y, z + r + 9 * (1 - dn))); n = 22; A = np.linspace(0, TAU, n, endpoint=False); e0, e1 = (np.array([o + (g * hw, r * math.cos(a), r * math.sin(a)) for a in A]) for g in (-1, 1)); hull = cv2.convexHull(np.float32(c.px(np.r_[e0, e1])))[:, 0]; k = c.scale(o); c.fill(hull); c.pen(np.r_[hull, hull[:1]], WH, 15 * k, 1., 60); q = c.px(np.r_[e0, e0[:1]]); c.pen(q, WH, 11 * k, 1., 61); sp = [o + (-hw, rr * math.cos(a), rr * math.sin(a)) for rr, a in ((r * (.9 - .08 * i), -Y / r + i * .5) for i in range(11))]; c.path(sp, WH, 8, seed=62)
        if ro < .05: c.words('$10M', c.px([o + (p * 1.55, -r, v * r * .8) for p, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), 1., WH, fit=True)
    if T > 1484.1 and gone < 1:                                               # the business it pays for
        g = max(.03, spring(T - 1484.15, .55, 9)); c.cam(); o = np.array((-6.2, 0, .55 - 7 * gone)); c.icon('shop', o, 3.4 * g, WH, 16, seed=80); c.say('$1.5M profit', o + (0, 0, 2.55), .82, ease(seg(T, 1486.6, .8)), GRN); [c.coin(o + (-1.0 + 1. * i, -.2, 1.75 + bump(T - 1487.1 - i * .13, .6, .5) - .0), .001) for i in ()]
        for i in range(3): k = T - 1486.9 - .16 * i; k > 0 and c.coin(o + (-.75 + i * .75, -.4, -2.15 + 0 * k), .36 * min(1., spring(k, .5, 12)) + .001, R=rot(yaw=2.2 * math.exp(-1.6 * k) * math.sin(5 * k)), w=12)

# ---------------------------------------------------------------- 1491  THE SUM: fifteen in, ten out behind his head, five left
FLY = 1495.62
@shot(1491.4, 1505.6)
def the_sum(c, t):
    T = 1491.4 + t; B = sim('a7_sum'); S = .95; O = []; thud = sum(bump(T - FLY - 1.42 - .1 * k, .16, .035) for k in range(10)); e = into(seg(T, 1505.05, .45), 2)
    for i in range(15):
        r, k = divmod(i, 5); p, R, _ = B.pose(i, (T - 1491.45)); col = WH; g = 0.
        if r > 0:                                                             # rows two and three leave, top one first
            j = (2 - r) * 5 + (4 - k); t0 = FLY + .1 * j; u = ease(seg(T, t0, 1.35)); m = (2 - r)
            if u > 0:
                q = np.array((4.05 + k * 1.06, 0, -1.08 + m * .97)); lift = bump(T - t0, .5, .0); p1 = cub(p, p + (1.5, 5., 3.6), np.array((q[0] - 1.5, 9.5, 3.8)), q, u); p = p1; R = R @ rot(yaw=-TAU * u, roll=TAU * u * (1 if k % 2 else -1) * .5 * 0 + .5 * math.sin(u * math.pi)) if u < 1 else rot(roll=(R[0, 2]) * 0); land = T - t0 - 1.35; p = p + (0, 0, bump(land, .22, .1)); g = ease(seg(T, t0 + .75, .45))
        else: gr = T - 1501.45 - .06 * k; p = p + (0, 0, bump(gr, .42, .42))
        p = p + (0, 0, -8 * e); O.append((p - (0, 0, 0), i, R, g))
    ez = lambda k: 0
    def one(p, i, R, g): c.cube(p, S, R, mix(WH, GRN, g), 13, text='$100K', seed=i * 60, tint=.28 * g)
    O.sort(key=lambda o: (-o[0][1], o[0][2])) if FLY < T < FLY + 2.4 else None
    [one(*o) for o in O if o[0][2] < 7]
    x = lambda a, b: ease(seg(T, a, b)); c.say('EXAMPLE', (-8.75, 0, 4.55), .42, x(1491.7, .5), e=e, align='l')
    c.say('$1.5M profit', (-5.95, 0, 2.45), .8, x(1492.9, .7), e=x(FLY - .05, .4)); c.say('$500K left', (-5.95, 0, .55), .85, x(1501.4, .55), e=e)
    c.say('$1M a year', (6.2, 0, 2.05), .85, x(1497.4, .6), GRN, e=e); c.say('to the seller', (6.2, 0, 1.1), .55, x(1498.3, .6), GRN, e=e)
push(1495.2, 1503.4, 1.05)

# ---------------------------------------------------------------- 1509  market value: the hammer drives it up to six, seven. It never rings the ten
HIT = [(1511.25, 4.5), (1512.55, 6.0), (1515.62, 6.5), (1520.95, 7.4)]
@shot(1509.3, 1522.7)
def high_striker(c, t):
    T = 1509.3 + t; X, y = 7.55, .4; z0 = -1.55; zv = lambda v: z0 + .35 + v * .5; e = into(seg(T, 1522.2, .45), 2); dz = -8 * e; P = lambda x, z: (x, y, z + dz); g = ease(t / .7); rock = .0
    c.path([P(X - .42, z0), P(X - .42, zv(10.4))], WH, 14, g, seed=1); c.path([P(X + .42, z0), P(X + .42, zv(10.4))], WH, 14, g, seed=2)
    for v in range(1, 10): c.path([P(X + .42, zv(v)), P(X + (.95 if v in (6, 7) else .68), zv(v))], WH, 11 if v in (6, 7) else 8, ease(seg(t, .3 + .05 * v, .2)), seed=10 + v)
    red = ease(seg(T, 1521.35, .25)); bz = zv(10.4) + .5; bw = .0; bell = [P(X + a, bz + b) for a, b in ((-.72, -.42), (-.5, -.2), (-.42, .25), (0, .5), (.42, .25), (.5, -.2), (.72, -.42), (-.72, -.42))]; c.fill(c.px(bell)); c.path(bell, mix(WH, RED, red), 14, ease(seg(t, .55, .4)), seed=30)
    c.say('$10M', P(X - 1.95, bz), .85, ease(seg(t, .8, .5)), mix(WH, RED, red))
    if red > 0: c.path([P(X - 3.05, bz - .3), P(X - .85, bz + .3)], RED, 20, red, seed=31)
    v = 0.; 
    for i, (h, val) in enumerate(HIT):                                        # each blow: up fast, over the top, settle back to what it is worth
        if T >= h:
            s = T - h; v0 = 0. if i == 0 else HIT[i - 1][1]; tgt = val if i < 3 else 6.5; pk = val if i == 3 else val + .45; rise = .38; v = lerp(v0, pk, out(s / rise)) if s < rise else tgt + (pk - tgt) * math.exp(-2.6 * (s - rise)) * math.cos(6 * (s - rise))
    a = zv(v); got = ease(seg(T, 1515.9, .4)); col = mix(WH, GRN, got)
    c.path([P(X, z0 + .1), P(X, a)], col, 34, 1., seed=40)
    puck = [P(X - .62, a - .2), P(X + .62, a - .2), P(X + .62, a + .2), P(X - .62, a + .2)]; c.fill(c.px(puck)); c.outline(c.px(puck), col, 15, 1., 41)
    w = ease(seg(T, 1515.75, .3)); c.say('$6M', P(X + 1.0, zv(6) - .12), .5, w, GRN, align='l'); c.say('$7M', P(X + 1.0, zv(7) + .12), .5, ease(seg(T, 1516.45, .3)), GRN, align='l')
    pd = max(bump(T - h, .25) for h, _ in HIT); bx = X - 1.75; pad = [P(bx - .75, z0 - .0), P(bx - .62, z0 + .34 - .2 * pd), P(bx + .62, z0 + .34 - .2 * pd), P(bx + .75, z0)]; c.fill(c.px(pad)); c.path(pad + [pad[0]], WH, 14, ease(seg(t, .3, .4)), seed=50); c.path([P(bx + .75, z0 + .05), P(X - .42, z0 + .05)], WH, 12, ease(seg(t, .5, .2)), seed=51)
    ang = 0.; H_ = np.array((bx - 2.55, y, z0 + .5 + dz)); rest = -.35                                      # the mallet, drawn back before each blow
    ks = [(1509.3, rest)]
    for h, _ in HIT: ks += [(h - .75, rest), (h - .2, -.62), (h, 1.33), (h + .1, 1.24), (h + .75, rest)]
    ks = sorted(ks); ks = [k for i, k in enumerate(ks) if i == 0 or k[0] > ks[i - 1][0] + .01]; ang = keys(T, *ks)
    for h, _ in HIT:
        if h - .2 < T < h: ang = lerp(-.62, 1.33, into((T - h + .2) / .2, 2))
    R = rot(roll=ang); f = lambda x, z: H_ + R @ np.array((x, 0, z)); mp = spring(t - .5, .6, 9); L = 2.55 * max(.02, mp); c.path([f(0, 0), f(0, L - .3)], WH, 18, seed=60); hd = [f(-.62, L - .42), f(-.62, L + .42), f(.62, L + .42), f(.62, L - .42)]; c.fill(c.px(hd)); c.outline(c.px(hd), WH, 15, 1., 61)

# ---------------------------------------------------------------- 1529  part of it now, the rest over time: a jug pours behind his head into a jar
@shot(1528.9, 1541.3)
def upfront_rest(c, t):
    T = 1528.9 + t; y = 2.6; k = 1 + y / D; X, Wd, Z0 = 6.6, 2.0, -1.5; B = sim('a7_pour'); tt = T - 1530.15; e = into(seg(T, 1540.85, .45), 2); dz = np.array((0, 0, -8 * e)); p = ease(seg(T, 1529.0, .9))
    t0s = [.15 + i * .13 for i in range(10)] + [4.3 + i * .86 for i in range(8)]
    # jug: a wide pot that tips once for the rush, then nods for each late coin
    nod = max([bump(tt - s + .22, .5, .13) for s in t0s[10:]] + [0]); tip = keys(T, (1529.4, 0), (1530.2, .95), (1531.55, 1.0), (1532.4, .62)) + nod - .0; R = rot(roll=tip); o = np.array((-6.3, y, 2.3)) + dz; f = lambda x, z: o + R @ np.array((x, 0, z))
    for i in range(B.n):
        if tt < t0s[i]: continue
        q, Q, _ = B.pose(i, tt); r = math.atan2(Q[0, 2], Q[0, 0])
        if q[2] < -6: continue
        q = q + dz; ring = [q + (.45 * math.cos(a), 0, .45 * math.sin(a)) for a in np.linspace(0, TAU, 20)]; c.fill(c.px(ring)); c.path(ring, GRN, 13, seed=i); n = rot(roll=r); c.words('$', c.px([q + n @ np.array((x * .3, 0, z * .34)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), 1., GRN, fit=True)
    jug = [(1.0, 1.05), (.95, .75), (1.35, .2), (1.3, -1.1), (.95, -1.5), (-.95, -1.5), (-1.3, -1.1), (-1.35, .2), (-.95, .75), (-1.0, 1.05), (1.0, 1.05), (1.35, 1.2)]; J = [f(*a) for a in jug]; c.fill(c.px(J[:-1])); c.path(J, WH, 16, p, seed=100); c.path([f(-1.3, .1), f(-2., .35), f(-2.05, -.5), f(-1.35, -.8)], WH, 14, p, seed=101); c.words('$6M', c.px([f(a, b) for a, b in ((-1.05, .1), (1.05, .1), (1.05, -1.1), (-1.05, -1.1))]), p, WH, fit=True)
    jar = [(X - Wd, Z0 + 3.55), (X - Wd - .02, Z0 + .15), (X - Wd + .25, Z0 - .12), (X + Wd - .25, Z0 - .12), (X + Wd + .02, Z0 + .15), (X + Wd, Z0 + 3.55)]; c.path([(a, y, b) + dz for a, b in jar], WH, 17, p, seed=110); c.path([(X - Wd - .2, y, Z0 + 3.62) + dz, (X + Wd + .2, y, Z0 + 3.62) + dz], WH, 13, p, seed=111) if 0 else None
    for v, w, s in ((.4, '40%', 1530.35), (.6, '60%', 1531.05)):              # the two lines he names, on the glass
        z = Z0 + 3.5 * v; g = ease(seg(T, s, .35)); c.path([(X + Wd - .5, y, z) + dz, (X + Wd + .45, y, z) + dz], WH, 12, g, seed=120); c.say(w, (X + Wd + .55, y, z) + dz, .5, g, align='l')
    c.say('upfront', (X, y, Z0 + 4.35) + dz, .72, ease(seg(T, 1532.7, .5)), GRN, e=ease(seg(T, 1534.0, .3))); c.say('over time', (X, y, Z0 + 4.35 + 0) + dz, .72, ease(seg(T, 1535.2, .6)), WH)

# ---------------------------------------------------------------- 1547  the plain deal: it was promised, it just takes a little longer
SELL = 8.35
@shot(1547.4, 1556.5)
def takes_longer(c, t):
    T = 1547.4 + t; z = -1.0; y = 1.; ks = seg(T, 1547.5, 7.9); x = -10.6 + 16.6 * (.8 * ks + .2 * ease(ks)); done = T - 1555.4; e = into(seg(T, 1556.05, .45), 2); ph = x * 3.2; bob = .05 * math.sin(ph * 2); o = np.array((x, y, z + bob - 7 * e))
    c.path([(-9.7, y, z), (9.7, y, z)], WH, 10, ease(t / .7) - e, seed=1)
    P = lambda a, b: o + (a, 0, b); mv = 1 if done < 0 else 0
    for a, g in ((-1.05, 0), (.95, math.pi), (-.6, math.pi), (1.35, 0)): f = math.sin(ph + g); l = max(0, math.cos(ph + g)) * .16 * mv; c.path([P(a, .62), P(a + .18 * f - .1, .3 + l), P(a + .3 * f, l - bob), P(a + .3 * f + .26, l - bob)], WH, 14, seed=int(a * 9) + 20)
    nk = .1 * math.sin(ph * .5) + .25 * ease(done / .4); c.path([P(-1.75, .7), P(-2.2, .55 + .08 * math.sin(ph))], WH, 13, seed=30)
    hd = [P(2.35 + .42 * math.cos(a) + nk, 1.28 + .34 * math.sin(a) + nk) for a in np.linspace(-2.6, 2.9, 20)]; n = [P(1.6, .95)] + hd + [P(1.72, .62)]; c.fill(c.px(n)); c.path(n, WH, 14, seed=31); c.path([P(2.5 + nk, 1.4 + nk), P(2.53 + nk, 1.42 + nk)], WH, 16, seed=32); c.path([P(2.5 + nk, 1.12 + nk), P(2.68 + nk, 1.17 + nk)], WH, 8, seed=33)
    sh = [P(1.85 * math.cos(a), .6 + 1.5 * math.sin(a)) for a in np.linspace(0, math.pi, 26)]; c.fill(c.px(sh)); c.path(sh + [sh[0]], WH, 16, seed=34); [c.path([P(1.45 * math.cos(b) * (.55 + .9 * v * .55) * 1.0, .7 + (1.3 * v) * math.sin(b) * .98) for v in (.35, .98)], WH, 10, seed=36 + i) for i, b in enumerate((.55, 1.2, 1.94, 2.6))]; c.path([P(1.05 * math.cos(a), .72 + .62 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 14)], WH, 10, seed=41)
    # the money: drops on his back on "promised", hops across when he gets there
    k = T - 1550.35; fly = ease(seg(T, 1555.45, .5)); ty = z + 2.1 + 1.12
    if k > 0: d = into(k / .35, 2); a = np.array((x - .15, y - .1, ty + bob + 6 * (1 - d))); b = np.array((SELL - .2, y - .1, ty + .55)); q = a * (1 - fly) + b * fly + (0, 0, 1. * math.sin(fly * math.pi) - 7 * e); tag(c, q, rot(roll=.1 * math.exp(-2 * max(0, k - .35)) * math.sin(9 * k) + .04 * math.sin(ph) * mv), '$10M', k=.84, size=1.15, col=mix(WH, GRN, max(ease((k - .2) / .4), 0)))
    g = spring(T - 1548.0, .6, 9); ar = lerp(.35, 2.7, ease(seg(T, 1555.35, .3))); man(c, (SELL, y, z + bump(done - .35, .4, .3) - 7 * e), 1.05 * max(.02, g), mix(WH, GRN, fly), arms=(-ar, ar), w=13)

# ---------------------------------------------------------------- 1561  not a hundred: thousands, in every street around you
_r = random.Random(4); CITY = []
for _j in range(15):
    for _s in (-1, 1):
        for _k in range(3): CITY.append((_s * (6.0 + _k * 4.6 + _r.uniform(-.3, .3)), 1.5 + _j * 4.6 + _k * 1.1, _r.uniform(3.1, 3.7), 3.2, (_r.uniform(1.7, 3.2) if _j < 2 else _r.uniform(2.4, 5.5 + .22 * _j)) * (1 + .22 * _k), _j, _k))
CITY.sort(key=lambda b: (-b[1], -abs(b[0])))
@shot(1561.9, 1573.7)
def city(c, t):
    T = 1561.9 + t; z = -2.5; fly = seg(T, 1562.2, 11.6); hi = ease(seg(T, 1567.6, 2.6)); c.cam((0, -3 + 9 * fly, .6 + 3.4 * hi), pitch=-.02 - .13 * hi); cy = c.cp[1]; e = into(seg(T, 1573.25, .45), 2); far = []
    for n, (x, y, w, d, h, j, k) in enumerate(CITY):
        wave = 1562.45 + .13 * j + .1 * k if j < 2 and k == 0 else 1568.35 + .11 * j + .13 * k; g = spring(T - wave, .68, 7.5)
        if g <= .01 or y - d / 2 < cy + 1.2: continue
        hh = max(.05, h * g) * (1 - .98 * e); sc = c.scale((x, y, z)); lw = 13 if sc > .5 else 11; c.cube((x, y, z + hh / 2), (w, d, hh), w=lw, seed=n * 20)
        if g > .9 and sc > .23 and e == 0:                                    # shopfront below, a few windows above
            f = y - d / 2 - .02; q = lambda a, b: (x + a * w, f, z + b)
            c.path([q(-.36, 0), q(-.36, .95), q(-.08, .95), q(-.08, 0)], WH, 9, seed=n + 7); c.path([q(.04, .35), q(.04, .95), q(.38, .95), q(.38, .35), q(.04, .35)], WH, 9, seed=n + 8); c.path([q(-.47, 1.3), q(.47, 1.3)], GRN, 14, seed=n + 9)
            far += [(x + a * w, f, z + 2. + .85 * r) for r in range(int((hh - 2.1) / .85)) for a in (-.27, 0, .27)]
    if far: c.marks(far, .09, WH, .75, 'dash', 7)
    for g in (-1, 1): c.path([(g * 3.6, cy + 2, z), (g * 3.6, 75, z)], WH, 9, ease(t / 1.2) * (1 - e), seed=3)

# ---------------------------------------------------------------- 1575  THE FIELD: 23,000 clinics to the horizon, and the 150
R7 = random.Random(7); NX, NY = 230, 100; _n = np.random.default_rng(7)
FX = np.stack([(np.arange(NX)[None] - 114.5) * .82 + _n.uniform(-.12, .12, (NY, NX)), -6 + np.arange(NY)[:, None] * .86 + _n.uniform(-.12, .12, (NY, NX)), np.full((NY, NX), -3.2)], -1).reshape(-1, 3)
CAM = lambda T: ((0, lerp(-1., 13., .5 * seg(T, 1575.3, 18.3) + .5 * ease(seg(T, 1575.3, 18.3))), keys(T, (1575.3, -.6), (1580.5, 3.6), (1587., 5.2))), keys(T, (1575.3, .04), (1580.5, -.13), (1587., -.2)))
def _pick():
    c = Canvas(None, 0, 1); out_ = []; (p, th) = CAM(1587.4); c.cam(p, pitch=th); q, y = c._p(FX); (p2, th2) = CAM(1593.); c.cam(p2, pitch=th2); q2, y2 = c._p(FX); order = list(range(len(FX))); R7.shuffle(order); used = []
    for i in order:
        x, v = q2[i]; m = max(0., 1 - (v - 900) / 1300)
        if len(out_) >= 150: break
        if not (3 < y2[i] < 46 and 60 < x < W - 60 and v < 2000): continue
        if 1300 < x < 2680 or (v > 1350 and 1000 < x < 3050): continue
        s = 1.2 * Z * D / y2[i]
        if all(abs(x - a) > .62 * (s + b) / 1.0 * .8 or abs(v - d) > .3 * (s + b) for a, d, b in used): used.append((x, v, s)); out_.append(i)
    return sorted(out_, key=lambda i: -FX[i, 1])
PICK = None
@shot(1575.3, 1593.7)
def clinics(c, t):
    global PICK
    if PICK is None: PICK = _pick()
    T = 1575.3 + t; p, th = CAM(T); c.cam(p, pitch=th); y = FX[:, 1]; d = y - c.cp[1]; e = ease(seg(T, 1593.1, .55)); g = np.clip((T - 1575.45 - (y + 6) * .034) / .5, 0, 1); g = g * g * (3 - 2 * g); a = np.clip(1.02 - d / 118, .16, .72) * g * (1 - .45 * ease(seg(T, 1585.4, 1.2))) * (1 - e); k = d > 2.5; c.marks(FX[k], (.15 * g)[k], WH, a[k], 'plus', 7)
    if T > 1585.4:
        for n, i in enumerate(PICK):
            s = T - 1585.55 - .55 * (FX[i, 1] / 50) - .9 * ((i * 7919) % 97) / 97
            if s <= 0 or FX[i, 1] < c.cp[1] + 2: continue
            o = FX[i]; q, yy = c._p(o)
            if not (-200 < q[0][0] < W + 200 and -100 < q[0][1] < H + 300): continue
            g1 = max(.04, spring(s, .55, 9)) * (1 - e); sz = 1.18; dy = yy[0]; c.icon('clinic', o + (0, 0, .45 * sz * g1), sz * g1, GRN, 13 if dy < 20 else 15, seed=i % 50)
    c.cam(); w = lambda a, b: ease(seg(T, a, b))
    c.say('23,000 clinics', (-6.05, 0, 3.3), .92, w(1577.0, 1.1), e=w(1581.6, .5)); c.say('$100M', (-5.9, 0, 3.35), 1.35, w(1583.2, .7), e=w(1585.3, .4)); c.say('only 150', (-6., 0, 3.3), 1.2, w(1586.7, .7), GRN, e=w(1592.7, .5))

# ---------------------------------------------------------------- 1597  contact, then negotiate
@shot(1597.7, 1601.3)
def contact_negotiate(c, t):
    T = 1597.7 + t; r = T - 1598.15; ring = .22 * math.sin(r * 34) * math.exp(-2.2 * r) if r > 0 else 0; e = into(seg(T, 1600.85, .45), 2); g = spring(t, .6, 9); a = np.array((-6., 0, 1.3 - 7 * e)); c.icon('phone', a, 3.3 * max(.03, g), WH, 17, R=rot(roll=ring), seed=3)
    for i in (1, 2):
        for s in (-1, 1): q = seg(T, 1598.15 + .13 * i, .3); c.path([a + (s * (.95 + .42 * i) * math.cos(b), 0, .2 + (1.1 + .42 * i) * math.sin(b)) for b in np.linspace(-.45, .45, 9)], WH, 12, ease(q), 0 if T < 1599. else ease(seg(T, 1599.0 + .1 * i, .3)), seed=10 + i)
    b = np.array((6.2, 0, 1.2 - 7 * e)); u = ease(seg(T, 1598.75, .75))     # the call becomes a line that runs behind his head and turns into the deal
    c.path([(-4.6 + (9.2) * v, 2 + 5 * math.sin(v * math.pi), 1.2 + 1.7 * math.sin(v * math.pi)) for v in np.linspace(0, 1, 30)], WH, 15, u, ease(seg(T, 1599.15, .6)), seed=20)
    k = T - 1599.4
    if k > 0: c.icon('page', b, 3.7 * max(.03, spring(k, .6, 10)), WH, 16, seed=30); [c.path([b + (-.85, -.1, z), b + (x, -.1, z)], WH, 11, ease(seg(k, .12 + .07 * i, .25)), seed=40 + i) for i, (z, x) in enumerate(((.75, .35), (.3, .85), (-.15, .85)))]; c.icon('tick', b + (.1, -.3, -.95), 1.25, GRN, 20, out(seg(k, .5, .28)), paper=False)

# ---------------------------------------------------------------- 1602  simple, direct: the knot is pulled straight
_k = random.Random(12); KN = np.array([(-6. + 2.3 * math.sin(2.1 * u * TAU + .4) * math.cos(.7 * u * TAU) + .5 * math.sin(7 * u * TAU), .9 + 1.9 * math.sin(3.2 * u * TAU + 1.) * math.cos(.4 * u * TAU) + .4 * math.cos(6 * u * TAU)) for u in np.linspace(0, 1, 170)])
@shot(1602.7, 1606.0)
def direct(c, t):
    T = 1602.7 + t; u = out(seg(T, 1604.15, .55), 4) if T > 1604.15 else 0.; n = len(KN); s = np.linspace(0, 1, n); tail, tip = lerp(-8.7, -8.7, u), lerp(-3.6, 8.75, u); L = np.stack([tail + (tip - tail) * s, np.full(n, .9)], 1); lag = np.clip(u * 1.7 - (1 - s) * .7, 0, 1)[:, None]; lag = lag * lag * (3 - 2 * lag); v = max(0, T - 1604.6); pl = .32 * math.exp(-3.4 * v) * math.sin(27 * v) * np.sin(s * math.pi) if v > 0 else 0; Q = KN * (1 - lag) + L * lag; Q[:, 1] += pl; g = ease(seg(T, 1604.4, .4)); col = mix(WH, GRN, g)
    c.path([(x, 1.2, z) for x, z in Q], col, 18, ease(seg(t, 0, 1.15)), into(seg(T, 1605.6, .4), 2), seed=4)
    if u > .9: a = out(seg(T, 1604.55, .22)); q = Q[-1]; [c.path([(q[0], 1.2, q[1]), (q[0] - .75 * a, 1.2, q[1] + s_ * .62 * a)], col, 18, seed=7 + s_) for s_ in (-1, 1)]

# ---------------------------------------------------------------- 1606  the geeky finance piles up on both sides, then the floor lets go
SYM = [[[(-.42, -.45), (.42, .45)], _c(-.27, .27, .17, n=12), _c(.27, -.27, .17, n=12)], [[(.4, .34), (.38, .48), (-.4, .48), (.1, 0), (-.4, -.48), (.4, -.48), (.42, -.32)]], [[(-.5, .02), (-.36, .1), (-.2, -.45), (0, .45), (.5, .45)], [(.06, .2), (.36, -.32)], [(.36, .2), (.06, -.32)]], [[(.3, .36), (.18, .48), (.04, .4), (-.04, -.4), (-.18, -.48), (-.3, -.36)]], [[(-.45, .2), (.45, .2)], [(-.45, -.2), (.45, -.2)]],
       [[(-.46, .3), (-.34, .36), (.46, .36)], [(-.2, .36), (-.26, -.42)], [(.18, .36), (.16, -.3), (.28, -.42), (.4, -.36)]], [[(-.4, .42), (.4, -.42)], [(.36, .42), (-.4, -.42)]], [[(-.45, .45), (-.45, -.45), (.45, -.45)], [(-.45, -.42), (-.1, -.25), (.16, .05), (.4, .45)]]]
SWH = [(1.5, 1.7), (1.4, 1.7), (1.9, 1.5), (1.0, 2.0), (1.6, 1.3), (1.5, 1.6), (1.3, 1.5), (1.5, 1.5)]
@shot(1606.5, 1618.1)
def geeky(c, t):
    T = 1606.5 + t; B = sim('a7_geek'); tt = T - 1606.55; O = []
    for i in range(B.n):
        p, R, _ = B.pose(i, tt)
        if abs(p[0]) > 14 or p[1] > 5 or not -8 < p[2] < 7.4: continue
        w, h = SWH[i % 8]; f = lambda x, z: p + R @ np.array((x * w, 0, z * h)); q = c.px([f(-.5, .5), f(.5, .5), f(.5, -.5), f(-.5, -.5)]); c.fill(q); c.outline(q, WH, 12, 1., i * 9); [c.path([f(x * .66, z * .66) for x, z in s], WH, 15, seed=i * 9 + 5 + j) for j, s in enumerate(SYM[i % 8])]
    dr = seg(T, 1606.6 + 10.5, .4)
    for g in (-1, 1): a = 1.35 * g * into(dr, 2); h = np.array((g * 9.9, 1, -1.72)); v = rot(roll=a) @ np.array((-g * 6.3, 0, 0)); c.path([h, h + v], WH, 14, ease(t / .5), into(seg(T, 1617.5, .5), 2), seed=80 + g)

# ---------------------------------------------------------------- 1618  the last picture: the tag again, blank. A minus. One more stroke: a plus.
@shot(1618.5, 1627.5)
def minus_plus(c, t):
    T = 1618.5 + t; P = np.array((6.2, 0, 5.9)); s0 = 1.12; L = 3.35; V = 1622.62; k = T - V
    a = keys(T, (1618.5, -1.3), (1619.35, .06)) if T < 1619.35 else .2 * math.exp(-1.1 * (T - 1619.35)) * math.sin(3.5 * (T - 1619.35)) + .06 * math.exp(-3 * (T - 1619.35)); a += .012 * math.sin(T * 1.5) * ease(seg(T, 1621, 2)); dip = -.16 * math.exp(-4.5 * k) * math.sin(13 * k) if k > 0 else 0
    o, R = hang(P, L, a); o = o + (0, 0, dip); gr = ease(seg(T, V, .45)); col = mix(WH, GRN, gr); string(c, P, o + R @ np.array((0, 0, TH * s0 / 2 - .16)), ease(t / .5)); fr = tag(c, o, R, k=s0, col=col); r = .74; z = -.16
    c.path([fr(-r, z), fr(-.2, z + .02), fr(r, z)], col, 46, ease(seg(T, 1621.0, .32)), seed=5)
    if k > -.24: d = into((k + .24) / .24, 2); f = (1 - d) * 5; q = [fr(0, z + r * u) + up * f for u in (1, .2, -1)]; c.path(q, col if k > 0 else GRN, 46, 1., seed=6)
push(1618.9, 1627.5, 1.06, ease_in=5.)
