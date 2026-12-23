"""bragging: "Sellers want $10M for a $500K business". The price tag is the object, light is the storyteller. Cues hang on his words, never on typed seconds.
TWO BUSINESSES, never mixed up: the little shop ($500K, the deluded price) is flushed away in shot 2 and does not come back; the two-floor firm ($1.5M PROFIT) is the one the ten-year offer is about.
1 delusion: a tiny shop throws the shadow of a tower, the $10M tag drops, the lamp rises and the shadow shrinks to the truth   2 down the toilet   3 the office lights go out bank by bank round a price nobody wants
4 the tag is cut into ten by light, the focus walks from this year to the last   5 ten years: a light walks round him and his shadow walks round the room   6 a million a year lifts the seller above the market line, the ten years become a medal
7 the spotlight, 10X, wow, a crowned shadow   8 the lamp goes, the shadow shrinks, we go into the seller's own thought   9 every other lamp goes out   10 the first picture again, answered."""
import math
import cv2, numpy as np
import motion as M
from motion import *
from motion import _c
from vert import at, end, cam, S0, R as REEL
import light_lens as LL
up = np.array((0, 0, 1.)); TAU = 2 * math.pi; A3 = lambda *p: np.array(p, float)
bump = lambda x, d=.4, h=1.: h * math.sin(cl(x / d) * math.pi)
def fall(x, v, a): """height above the resting place, x seconds before the string goes tight (x < 0): a real fall, faster and faster"""; return -v * x - .5 * a * x * x
def catch(x, v=22., w=9., k=2.6): """something falling that a string stops: how far below its resting place it is, x seconds after the string goes tight"""; return v / w * math.exp(-k * x) * math.sin(w * x) if x > 0 else 0.
# ---- the tag
TW, TH, CH = 4.6, 2.5, .62; _F = {}
def outline_(w=TW, h=TH, ch=CH): return [(-w / 2, -h / 2), (-w / 2, h / 2 - ch), (-w / 2 + ch, h / 2), (w / 2 - ch, h / 2), (w / 2, h / 2 - ch), (w / 2, -h / 2)]
def face(text, ts=.80, drop=.10):
    """the writing on the whole tag as one picture, so it can be cut with the tag"""
    if (text, ts) not in _F:
        a, _ = M.lettering(text.upper(), 150); w, h = 1104, 600; b = np.zeros((h, w), np.uint8); s = min(w * ts / a.shape[1], h * .62 / a.shape[0]); q = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); y, x = int((h - q.shape[0]) / 2 + drop * h), (w - q.shape[1]) // 2; b[y:y + q.shape[0], x:x + q.shape[1]] = q; _F[text, ts] = b
    return _F[text, ts]
def tag(c, o, R=None, text='$10M', k=1., col=WH, p=1., tcol=None, w=16, fill=0., hole=True, ta=1.):
    """the price tag standing at o. fill 0..1 = hatched green"""
    R = np.eye(3) if R is None else R; o = np.asarray(o, float); fr = lambda x, z: o + R @ np.array((x * k, 0, z * k)); P = outline_(); q = c.px([fr(*a) for a in P]); s = c.scale(o) * min(1.15, .45 + .55 * k); p > .3 and c.fill(q)
    if fill > 0: c.hatch(P, fr, tuple(v * .55 for v in GRN), 12 * k, fill, gap=.2, seed=900)
    c.outline(q, col, w * s, p, 3); hole and c.pen(c.px([fr(.13 * math.cos(a), TH / 2 - .27 + .13 * math.sin(a)) for a in np.linspace(0, 6.5, 16)]), col, 10 * s, cl(p * 3 - 2), 9)
    if text and ta > 0: LL.decal(c, face(text), c.px([fr(-TW / 2, TH / 2), fr(TW / 2, TH / 2), fr(TW / 2, -TH / 2), fr(-TW / 2, -TH / 2)]), tcol or col, ta)
    return fr
def string(c, a, b, col=WH, w=9, sag=0., p=1., p0=0., seed=77): a, b = np.asarray(a, float), np.asarray(b, float); c.path([a + (b - a) * u - up * sag * math.sin(u * math.pi) for u in np.linspace(0, 1, 9)], col, w, p, p0, seed=seed)
# ---- the shop, and what it thinks it is
def shop(c, o, s=1., col=WH, w=13, p=1.):
    o = np.asarray(o, float); Q = lambda L: [o + (x * s, 0, z * s) for x, z in L]; c.fill(c.px(Q([(-.42, 0), (-.42, .62), (-.5, .62), (-.44, .95), (.44, .95), (.5, .62), (.42, .62), (.42, 0)])))
    for i, L in enumerate(([(-.42, .62), (-.42, 0), (.42, 0), (.42, .62)], [(-.5, .62), (.5, .62), (.44, .95), (-.44, .95), (-.5, .62)], [(.05, 0), (.05, .4), (.29, .4), (.29, 0)], [(-.3, .2), (-.3, .42), (-.08, .42), (-.08, .2), (-.3, .2)])): c.path(Q(L), col, w if i < 2 else w * .7, cl(p * 2 - i * .3), seed=i)
def firm(c, o, s=1., col=WH, w=13, p=1., sign=0.):
    """the OTHER business, the one with the profit: two floors, a flat roof, a flag. Never the little $500K shop, which is gone for good after the toilet"""
    o = np.asarray(o, float); Q = lambda L: [o + (x * s, 0, z * s) for x, z in L]; c.fill(c.px(Q([(-.62, 0), (-.62, 1.22), (.62, 1.22), (.62, 0)])))
    L = [([(-.62, 1.2), (-.62, 0), (.62, 0), (.62, 1.2)], 1), ([(-.70, 1.2), (.70, 1.2), (.70, 1.36), (-.70, 1.36), (-.70, 1.2)], 1), ([(-.13, 0), (-.13, .42), (.13, .42), (.13, 0)], .75)] + [([(x - .11, z), (x - .11, z + .26), (x + .11, z + .26), (x + .11, z), (x - .11, z)], .65) for z, X in ((.74, (-.38, 0., .38)), (.18, (-.38, .38))) for x in X] + [([(.42, 1.36), (.42, 1.86), (.74, 1.75), (.42, 1.62)], .8)]
    for i, (q, k) in enumerate(L): c.path(Q(q), col, w * k, cl(p * 2.2 - i * .13), seed=i + 60)
def tower(c, o, k=.34, h=1., win=1.):
    """a tower with lit windows, wide as the shop, h = how tall it thinks it is"""
    o = np.asarray(o, float); Q = lambda L: c.px([o + (x * k, 0, z * k * h) for x, z in L]); B = [(-1.3, 0), (-1.3, 2.3), (-.95, 2.3), (-.95, 3.7), (-.55, 3.7), (-.55, 4.7), (-.12, 4.7), (0, 6.1), (.12, 4.7), (.55, 4.7), (.55, 3.7), (.95, 3.7), (.95, 2.3), (1.3, 2.3), (1.3, 0)]; P = [Q(B)]
    for z in np.arange(.35, 4.4, .5):
        hw = 1.3 if z < 2. else .95 if z < 3.4 else .55; n = 4 if hw > 1 else 3 if hw > .7 else 2
        if z + .3 > (2.3 if hw > 1 else 3.7 if hw > .7 else 4.7): continue
        for i in range(n): x = (i - (n - 1) / 2) * .56; d = .15 * win; d > .02 and P.append(Q([(x - d, z), (x - d, z + .30 * win), (x + d, z + .30 * win), (x + d, z)]))
    LL.cut(c, P)
# ---- the seller
def man(c, o, s=1., col=WH, arms=((-.3, -.3), (.3, .3)), legs=.2, w=12, R=None, p=1., lean=0., sq=1., seed=0, pts=False):
    """o = between his feet, 1.95 s tall. arms = (upper, lower) angle of each arm from hanging down, + = to the right. returns the point at his chest"""
    o = np.asarray(o, float); R = np.eye(3) if R is None else R; P = lambda x, z: o + R @ np.array((x * s + lean * z * s, 0, z * s * sq)); hip = (0, .82)
    for i, g in enumerate((-1, 1)): c.path([P(*hip), P(g * legs * .62, .42), P(g * legs, 0)], col, w, p, seed=seed + i)
    for i, (a, b) in enumerate(arms): e = (.32 * math.sin(a), 1.28 - .32 * math.cos(a)); c.path([P(0, 1.28), P(*e), P(e[0] + .32 * math.sin(b), e[1] - .32 * math.cos(b))], col, w, p, seed=seed + 3 + i)
    c.path([P(0, 1.42), P(.01, 1.1), P(*hip)], col, w * 1.1, p, seed=seed + 8); h = [P(x, z) for x, z in _c(0, 1.68, .25)]; p > .4 and c.fill(c.px(h)); c.path(h, col, w, p, seed=seed + 9); return P(0, 1.28)

# ================================================================ the camera
CLOSE = S0; SEGS = [g[0] / M.F for g in REEL['seg']]
def jc(t): """the jump cut in the footage nearest to t: a change of size always sits exactly on it"""; return min(SEGS, key=lambda q: abs(q - t)) - 1e-4
def stay(s, *ts):
    """a wide shot that runs over jump cuts: he moves, the room stays where it is (so do the drawings that lean on it)"""
    i = lambda t: int(round((t + 1e-3) * M.F)) + 1; m0 = REEL['md'][i(ts[0])]; r_ = S0 * (s / S0) ** .55
    for t in ts: cam(t, s, .5 + (REEL['md'][i(t)] - m0) * r_ / 2160, 0)
W_ = lambda p, n=0, after=0.: jc(at(p, n, after))                                   # the jump cut just before these words
K1, K2, K3, K4, K5, K6, K7, K8, K9 = W_('I literally'), at('Your business') - .27, W_("Ain't"), at("But I'll") - .08, at('but if') - .09, W_('I come in'), at('over 10') - .13, W_("That's a huge"), W_('10 million over 10 years would')
K10, K11, K12, KM_, K13, K14 = W_("They don't"), W_('They just'), W_("So you're"), W_('But in their'), W_("I wouldn't"), W_("If you're")
stay(1.0, 0, W_('They want'), W_('$500,000')); cam(K1, CLOSE, d=0); cam(K2, 1.0, d=0); cam(K3, .84, d=0); cam(K4, CLOSE, d=0); stay(1.0, K5, W_('money, when')); cam(K6, CLOSE, d=0); stay(1.0, K7, W_("your business that's")); cam(K8, CLOSE, d=0); stay(.84, K9, W_("They've got"), W_("And that's")); cam(K10, CLOSE, d=0); stay(1.0, K11, W_('And then')); cam(K12, CLOSE, d=0); stay(1.0, KM_, W_('their logical'), W_('reality')); cam(at('saying,') - .28, .84, .5, .95); stay(.84, K13, W_('No one else would')); stay(1.0, K14, W_('not going to get'), W_("you've got"))
# ================================================================ 1  delusion: the shadow is the ego
SH = A3(1.95, 0, 2.3); T10 = at('$10', 0, 3.); T500 = at('$500,000')
@shot(-1., K1)
def delusion(c, t):
    T = t - 1.
    if T >= K1: return
    grow = ease((T + .5) / 3.); real = ease((T - T500 + .25) / 1.3); L = SH + A3(.12 - .1 * grow, -2.0 + .85 * grow, -.28) * (1 - real) + A3(.6, -5.2, 7.4) * real
    LL.light(c, L, 9, a=lerp(1.1, .55, real), size=.02 + .25 * real, him=False)
    with LL.ghost(c, 0., 1.): tower(c, SH, .40, lerp(1., .22, real), 1 - real)
    with LL.layer(c, 0.): shop(c, SH, 1.)
    TT = T10 + .02; P = A3(-2.25, 1.2, 9.9); x = T - TT; L0 = 4.35                       # the tag drops in, the string goes tight on "$10"
    if x > -.72:
        dz = -catch(x, 15, 8., 2.3) if x > 0 else fall(x, 15, 14); a = .075 * math.exp(-.5 * max(0, x)) * math.sin(2.6 * x) ; o = P + A3(-L0 * math.sin(a), 0, -L0 * math.cos(a) + dz)
        with LL.layer(c, 1.2, cast=.9): string(c, P + (0, 0, .6), o + rot(roll=a) @ A3(0, 0, TH / 2 - .14)); tag(c, o, rot(roll=a))
    c.say('$500K', SH + (.75, 0, .5), .62, ease((T - T500 - .05) / .6), WH, align='l')
# ================================================================ 2  down the toilet
@shot(K2 - .5, K3)
def toilet(c, t):
    T = K2 - .5 + t
    if T < K2 or T >= K3: return
    p = ease((T - K2 + .35) / .75); C = A3(0, 1., 4.0); y = 1.; g = at('down', 0, 12); fl = at('toilet'); z0 = 1.85
    ell = lambda r, a, dz=0.: C + A3(r * math.cos(a), r * .55 * math.sin(a), r * .34 * math.sin(a) + dz)
    with LL.layer(c, 1.5, cast=.8):
        q = [A3(-1.75, 1.6, 4.55), A3(-1.95, 1.6, 7.0), A3(1.95, 1.6, 7.0), A3(1.75, 1.6, 4.55)]; p > .5 and c.fill(c.px(q)); c.path(q, WH, 15, p, seed=1); c.path([A3(-2.15, 1.6, 7.05), A3(-2.15, 1.6, 7.45), A3(2.15, 1.6, 7.45), A3(2.15, 1.6, 7.05), A3(-2.15, 1.6, 7.05)], WH, 14, cl(p * 1.6 - .5), seed=2)
        h = ease((T - g + .25) / .18) * (1 - ease((T - g - .35) / .4)); c.path([A3(-1.35, 1.5, 6.45), A3(-1.35 + .75 * math.cos(-.9 * h), 1.5, 6.45 + .75 * math.sin(-.9 * h))], WH, 20, cl(p * 2 - 1), seed=3)
        b = [ell(2.75, math.pi + i * math.pi / 12) for i in range(13)]; bowl = [ell(2.75, 0)] + [A3(2.45, 1, 3.05), A3(1.6, 1, 2.55), A3(1.05, 1, 2.2), A3(1.3, 1, z0), A3(-1.3, 1, z0), A3(-1.05, 1, 2.2), A3(-1.6, 1, 2.55), A3(-2.45, 1, 3.05)] + [ell(2.75, math.pi)]; p > .5 and c.fill(c.px(b + bowl)); c.path(bowl, WH, 15, p, seed=4)
        c.path([ell(2.75, a) for a in np.linspace(.3, TAU + .3, 40)], WH, 16, p, seed=5); c.path([ell(2.2, a) for a in np.linspace(-.6, TAU - .6, 40)], WH, 9, cl(p * 1.5 - .5), seed=6)
    st = K2 + .17; U = lambda x: cl((x - st) / (fl + .28 - st))
    def pos(x):
        u = U(x); r = 1.75 * (1 - u ** 1.7) + .02; a = 2.2 + 3.2 * u + 15.5 * u ** 2.2; q = ell(r, a, .18 * (1 - u)); d = max(0, .30 - (x - st)); return q + A3(0, 0, 40 * d * d + 3 * d)
    s = lerp(1.15, .12, U(T) ** 2.2)
    if T > st - .3 and U(T) < 1:
        for j, (dx, dz) in enumerate(((-.42, 0), (.42, 0), (0, .95))): LL.trail(c, lambda x: pos(x) + A3(dx, 0, dz) * lerp(1.15, .12, U(x) ** 2.2), T, .55, 11, mix(WH, RED, ease((T - g) / .4)), 1., 30, t0=st - .1)
        shop(c, pos(T), s, mix(WH, RED, ease((T - g) / .4)), 13 * lerp(1, .5, U(T)))
        LL.light(c, pos(T) + (0, -1.2, 1.), 5, a=.35, size=.3)
# ================================================================ 3  nobody buys: the lights go out round it
OFF = [at('no', 0, K3), at('buy', 0, K3) - .02, at('price.', 0, K3) + .04]
@shot(K3, K4)
def nobody(c, t):
    T = K3 + t
    if T >= K4: return
    LL.house(c, *(LL.clunk(T, x) for x in OFF)); LL.sun(c, (-6, -30, 15), .75, 1.6); a = .035 * math.sin(T * 1.7); P = A3(.3, 1.2, 9.9); L0 = 5.2; o = P + A3(-L0 * math.sin(a), 0, -L0 * math.cos(a)); x = T - OFF[2]
    with LL.layer(c, 1.2, cast=1.): string(c, P + (0, 0, .6), o + rot(roll=a) @ A3(0, 0, 1.45 * (TH / 2 - .14))); fr = tag(c, o, rot(roll=a), k=1.45)
    for i, (p, q) in enumerate((((-2.0, .85), (2.0, -1.0)), ((2.0, .85), (-2.0, -1.0)))): c.path([fr(*p), fr((p[0] + q[0]) / 2 + .05, -.05), fr(*q)], RED, 30, ease((x - .02 - .16 * i) / .2), seed=40 + i)
# ================================================================ 4  the structure: ten strings, nine cuts of light, and then the only question that matters: when
KS = 1.42; SW = TW / 10
def slicepoly(i):
    a, b = -TW / 2 + SW * i, -TW / 2 + SW * (i + 1); h = lambda x: min(TH / 2, TH / 2 - CH + TW / 2 - abs(x)); xs = sorted({a, b} | {x for x in (-TW / 2 + CH, TW / 2 - CH) if a < x < b}); m = (a + b) / 2; return [(a - m, -TH / 2)] + [(x - m, h(x)) for x in xs] + [(b - m, -TH / 2)]
def slice_(c, i, o, R, k, col=WH, l=1., r=1., ta=1., w=14, fill=0., text='$10M'):
    """one tenth of the tag. l, r = how much of its left and right edge has been cut"""
    o = np.asarray(o, float); fr = lambda x, z: o + R @ np.array((x * k, 0, z * k)); P = slicepoly(i); c.fill(c.px([fr(*a) for a in P])); s = min(1.5, c.scale(o)); f = face(text); n = f.shape[1]; a, b = n * i // 10, n * (i + 1) // 10
    if fill > 0: c.hatch(P, fr, tuple(v * .42 for v in GRN), 12, fill, gap=.16, seed=i * 7)
    LL.decal(c, f[:, a:b], c.px([fr(-SW / 2, TH / 2), fr(SW / 2, TH / 2), fr(SW / 2, -TH / 2), fr(-SW / 2, -TH / 2)]), col, ta)
    c.path([fr(*q) for q in P[1:-1]], col, w, seed=i + 200); c.path([fr(*P[0]), fr(*P[-1])], col, w, seed=i + 220)
    for e, (p, q) in ((l, (P[1], P[0])), (r, (P[-2], P[-1]))): e > 0 and c.path([fr(*p), fr(*q)], col, w, e, seed=i + 240)
    return fr
_w = [14 / (14 - 3.4 + 2.35 * i) for i in range(10)]; _x = np.cumsum([0] + [(SW * KS * (a + b) / 2 + .30 * (a + b) / 2) for a, b in zip(_w, _w[1:])]); _x = _x - (_x[0] + _x[-1]) / 2 - .15
def queue(i):
    """where a year waits: one behind the other, into the room"""
    y = -3.4 + 2.35 * i; k = _w[i]; zb = lerp(2.35, 4.75, (1 - k / _w[0]) / (1 - _w[-1] / _w[0])); return A3(_x[i] / k, y, (zb + TH * KS * k / 2) / k)
CUT0 = at('change') - .06; CUT = lambda j: CUT0 + .115 * j; GO = CUT(8) + .3; FOC = at('when you') - .05
@shot(K5 - .5, K6)
def structure(c, t):
    T = K5 - .5 + t
    if T < K5 or T >= K6: return
    O = A3(0, 1., 5.05); w = TW * KS; TOP = 10.4
    near = ease((T - GO) / 1.4); foc = ease((T - FOC) / .9); LL.lens(c, lerp(lerp(1., -3.4, near), 17.7, foc ** 1.4), .24 * ease((T - GO - .2) / 1.))
    B = []; x = T - K5 - .1; ent = catch(x, 9, 8, 2.8) if x > 0 else -fall(x, 9, 18)
    for i in range(10):
        dn = [ease((T - CUT(j) - .22) / .3) for j in range(9)]; off = .055 * (sum(dn[:i]) - sum(dn[i:])); m = (-TW / 2 + SW * (i + .5)) * KS; p0 = O + A3(m + off, 0, -ent); u = ease((T - GO - .045 * (9 - i)) / 1.25); q = queue(i); mid = (p0 + q) / 2 + A3(0, 1.5, .55); p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * mid + u * u * q
        x = T - CUT(max(0, min(i, 8))) - .3; sw = .05 * math.exp(-1.6 * x) * math.sin(5.2 * x) if x > 0 else 0.; p = p + A3(0, 1.6 * sw * 3, 0); B.append((p, i, rot(yaw=.35 * math.sin(math.pi * u), roll=sw * .5)))
    pre = T < CUT(0)
    if pre:
        with LL.layer(c, 1., cast=.9):
            string(c, A3(0, 1, TOP), O + A3(0, 0, KS * (TH / 2 - .14) - ent)); fr = tag(c, O - (0, 0, ent), None, k=KS); [string(c, A3(b[0][0], 1, TOP), A3(b[0][0], 1, O[2] - ent + KS * max(z for _, z in slicepoly(i))), p=ease((T - K5 - .2 - .03 * abs(i - 4.5)) / .5), w=7, seed=700 + i) for b, i in ((B[i], i) for i in range(10))]
    else:
        def one(p, i, R):
            f = ease((T - FOC - .02 - .086 * i) / .3); col = WH
            with LL.layer(c, p[1], cast=.9 * (1 - near)):
                l = 1. if i == 0 else ease((T - CUT(i - 1)) / .3); r = 1. if i == 9 else ease((T - CUT(i)) / .3); fr = slice_(c, i, p, R, KS, col, l, r); tp = fr(0, max(z for _, z in slicepoly(i)) - .02); string(c, tp + A3(0, 0, TOP - tp[2] + p[1] * .7), tp, w=7, seed=700 + i)
        c.sort([(b[0], lambda b=b: one(*b)) for b in B])
    kn = seg(T, CUT(0) - .1, CUT(8) + .45 - CUT(0)); LL.light(c, A3(O[0] + lerp(-1, 1, kn) * w * .45, -1.4, O[2] + .3), 6, LL.WARM, .42 * ease((T - CUT(0) + .3) / .45) * (1 - ease((T - CUT(8) - .15) / .7)), .4, him=False, cast=False)     # one lamp for all nine cuts: nine would flicker
    for j in range(9):                                                          # the knife is a point of light
        e = (T - CUT(j)) / .3
        if 0 < e < 1.5: x = O[0] + (-TW / 2 + SW * (j + 1)) * KS; LL.run(c, [A3(x, .8, O[2] + KS * TH / 2 + .35), A3(x, .8, O[2] - KS * TH / 2 - .35)], e, WH, 13, tail=.5, lamp=0, ink=False)
    for i in range(10):                                                         # the focus walks from this year to the last one
        f = ease((T - FOC + .12 - .08 * i) / .3); b = B[i][0]
        if f > 0:
            k = _w[i]
            with LL.layer(c, b[1]): c.say(str(i + 1), b + A3(0, -.05, -KS * TH / 2 - .48), .66, f, GRN)
# ================================================================ 5  over ten years: a light walks round him, and his shadow walks round the room
def ring(a): s_ = math.sin(a); return A3(4.5 * math.cos(a), 2.6 + 6.6 * s_, 2.2 + 8.0 * s_)            # it passes under his chin, never over his face
PH = lambda i: math.radians(-27 + 26 * i); FA, FB = math.radians(-55.4), math.radians(235.4); infront = lambda a: a < FA or a > FB     # only the part across his chest is in front of him; beside and above his chin it runs behind him, however he leans
W0, W1 = K7 + .1, at('only', 0, K7) - .05
@shot(K7 - .42, K8)
def ten_years(c, t):
    T = K7 - .42 + t
    if T < K7 or T >= K8: return
    u = seg(T, W0, W1 - W0); u = u * u * (3 - 2 * u) * .5 + u * .5; a = math.radians(-96 + 356 * u); on = ease((T - K7 + .1) / .35) * (1 - ease((T - W1) / .6)); L = ring(a); aa = np.linspace(math.radians(-96), a, max(3, int(90 * u) + 3)); P = [ring(x) for x in aa]
    LL.light(c, L + (0, -.2, .3), 9, a=1.15 * on, size=.22, him=True)
    def part(front):
        with (c.front() if front else LL.layer(c, 0)):
            j = [i for i, x in enumerate(aa) if infront(x) == front or infront(aa[max(0, i - 1)]) == front]; g = np.split(np.array(j, int), np.flatnonzero(np.diff(j) > 1) + 1) if j else []
            for z in g:
                if len(z) > 1: c.path([P[i] for i in z], WH, 9, seed=5)
            for i in sorted(range(10), key=lambda i: -ring(PH(i))[1]):
                q = ring(PH(i))
                if infront(PH(i)) != front: continue
                up_ = ease((a - PH(i) + .12) / .75)
                if up_ > .02: b = [q + A3(x * up_, 0, z * up_) for x, z in ((-.46, 0), (-.46, 1.35), (.46, 1.35), (.46, 0))]; d = c.px(b); c.fill(d); sc = c.scale(q); c.outline(d, WH, 13 * sc * up_, 1., i); c.words(str(i + 1), c.px([q + A3(x * up_, -.02, z * up_) for x, z in ((-.36, 1.2), (.36, 1.2), (.36, .15), (-.36, .15))]), 1., WH, fit=True)
            if on > .02: lo, hi = (FA, FB) if not front else (math.radians(-96), FA) if a < 2 else (FB, 9.); LL.trail(c, lambda x: ring(min(hi, max(lo, math.radians(-96), a - (1 - x) * .9))), 1., 1., 26, LL.WARM, 1.2 * on, 30)
    part(False); T15 = W1 - .02
    if T > T15:
        with LL.layer(c, 1.5, cast=.8): firm(c, A3(-1.75, 1.5, 2.3), 1.45, WH, 15, ease((T - T15) / .75))
    x = at('half', 0, K7) - .4; c.say('$1.5M', A3(1.55, 1.5, 3.62), .95, ease((T - x) / .7), WH); c.say('profit', A3(1.55, 1.5, 2.62), .62, ease((T - at('profit.') + .05) / .5), WH)
    part(True)
# ================================================================ 6  a million a year: every payment slides under the seller and lifts him, past what the market pays; then ten payments become one medal
SB, SZ, SS = A3(3.0, 1.6, .52), .5, .555                                          # the shop; first step of the pile; height of a step
PAY0, PAY1 = at('million dollars') - .05, at('year.') - .1; PAY = lambda i: lerp(PAY0, PAY1, i / 9); ABOVE = at('above'); BRAG = at('bragging', 0, K9)
PX = -2.75                                                                         # against the real pillar (stay() keeps it there over the jump cuts)
def step_z(T): """how high the seller stands"""; return SZ + SS * sum(ease((T - PAY(i) + .34) / .32) for i in range(10)) + sum(bump(T - PAY(i) + .34, .42, .24) for i in range(10))
def slab(c, o, col, tint=0., a=1., k=1., w=11, text='$1M', seed=0):
    c.cube(o, (2.5 * k, 1.0 * k, (SS - .03) * k), None, col, w, 1., seed=100 + seed * 40, tint=tint); q = c.px([o + A3(x * k, -.52 * k, z * k) for x, z in ((-.75, .2), (.75, .2), (.75, -.2), (-.75, -.2))]); c.words(text, q, 1., col, fit=True)
MK = 3.05; FL = .9
@shot(K9, K10)
def every_year(c, t):
    T = K9 + t
    if T >= K10: return
    X = PX; y = 2.4; col = GRN; n = sum(ease((T - PAY(i)) / .3) for i in range(10)); conv = ease((T - BRAG + .85) / .75); g = 1.; hi = ease((T - ABOVE) / .5) * (1 - conv); zt = step_z(T); m = A3(X, y, zt); MM = m + A3(0, -.05, 2.55)
    lv = ease((T - at('got', 0, K9) + .1) / .8) * (1 - ease((T - BRAG + .9) / .5)); spot = LL.click(T, at('rights.', 0, K9) - .04) * 1
    LL.light(c, A3(X + 1.6, -1.5, lerp(1., 4.4, n / 10)), 7, tuple(v * .6 + 80 for v in GRN), .02 * n * (1 - .75 * conv), .5, him=False); LL.gloss(c, .5)
    if lv > 0: lp = LL.level(c, MK * (LL.wall(c, 'pillar').z0) / 14, WH, 10, lv, .95)
    for i in range(10):
        d = T - PAY(i)
        if -FL < d < .0:                                                       # it leaves the shop, arcs up and slides in under his feet
            pos = lambda x: (lambda u: bez(SB + A3(0, 0, 1.25), A3(SB[0] - .9, 1.8, SZ + SS * (i + .5) + .35), A3(X, y - .1, SZ + SS * (i + .5)), u * u * (3 - 2 * u)))(cl((x - PAY(i) + FL) / FL)); k = lerp(.25, 1, ease((d + FL) / (FL * .7))); LL.trail(c, pos, T, .3, 26, GRN, .8, 20, t0=PAY(i) - FL); slab(c, pos(T), GRN, .22, k=k, seed=i)
    with LL.layer(c, 1.6, cast=.7): firm(c, SB, 1.32 * (1 + .05 * sum(bump(T - PAY(i) + FL, .3) for i in range(10))), WH, 15)
    for i in range(10):
        u = (T - BRAG + .95 - .035 * (9 - i)) / .75
        if 0 < u < 1.25: q0 = A3(X, y - .3, SZ + SS * (i + .5)); s_ = 1 if i % 2 else -1; rise = lambda x: bez(q0, q0 + A3(s_ * (1.9 + .1 * i), -.3, 1.4), MM, ease(cl(x))); LL.trail(c, rise, min(u, 1.) if u < 1 else u, .35, 24, GRN, 1. * (1 - cl((u - 1) / .25)), 20)
    with LL.layer(c, y, cast=.9):
        c.path([A3(X - 1.7, y, SZ - .03), A3(X + 1.7, y, SZ - .03)], WH, 11, 1., seed=3)
        gh = ease((T - K9 - .35) / .9)
        for i in range(10):                                                     # ten empty years, waiting
            z = SZ + SS * (i + .5); e = cl(gh * 10 - i) * (T < PAY(i)); e > 0 and c.outline(c.px([A3(X + a_ * 1.25, y - .5, z + b_ * (SS / 2 - .015)) for a_, b_ in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), (78, 80, 80), 7, e, i)
        for i in range(10):
            d = T - PAY(i); z = SZ + SS * (i + .5); above = z * 14 / (14 + y) > MK - .1; dimm = 1 - .62 * hi * (not above) - .55 * conv; cc = tuple(v * dimm for v in mix(GRN, WH, .55 * conv))
            if d >= 0: slab(c, A3(X, y, z), cc, (.22 + .3 * hi * above) * (1 - conv), seed=i)
        ar = ease((T - ABOVE) / .3); ar2 = ease((T - BRAG - .05) / .3); wv = .25 * math.sin(T * 9) * ar * (1 - ar2); a0 = lerp(.35, 2.0, max(ar * (1 - ease((T - BRAG + .9) / .5)), ar2)); ch = man(c, m, .82, WH, ((-a0 - wv, -a0 - .25 * a0), (a0 + wv, a0 + .25 * a0)), .22, 13, seed=70)
        # the ten payments rise out of the pile and become the medal
        f = ease((T - BRAG + .22) / .3); dr = into(seg(T, BRAG + .12, .3), 2); med = lerp(MM, ch + A3(0, -.12, -.42), dr) + A3(0, 0, .10 * math.exp(-5 * max(0, T - BRAG - .42)) * math.sin(16 * max(0, T - BRAG - .42)))
        if f > 0: medal(c, med, .27 * M.back(f), ch + A3(0, -.1, .12) if dr > .6 else None)
    if spot > .01: LL.light(c, A3(X, y - .4, zt + 5.2), 9, LL.WARM, 1.5 * spot, .3, him=False, spot=(m, 13), haze=1., cast=False)
    c.say('$1.5M profit', A3(SB[0], 1.6, SB[2] - .42), .44, ease((T - K9 - .1) / .5), WH, e=ease((T - at('got', 0, K9) + .35) / .4))
    c.say('market rate', A3(2.7, .5, MK + 1.6), .60, ease((T - at('market', 0, K9) - .02) / .6), WH, e=ease((T - BRAG + .9) / .45))
def medal(c, o, k, neck=None, text='$10M', col=GRN, w=17):
    """the tag, small, on a ribbon"""
    if k <= .01: return
    h = o + A3(0, 0, k * (TH / 2 - .2)); nk = neck
    if neck is None: c.path([h, h + A3(-.30, 0, .52), h + A3(-.27, 0, .74), h + A3(0, 0, .84), h + A3(.27, 0, .74), h + A3(.30, 0, .52), h], col, 9, seed=4)
    else: [c.path([h, nk + A3(s_ * .16, 0, 0)], col, 9, seed=4) for s_ in (-1, 1)]
    tag(c, o, None, text, k, col, 1., col, w, fill=0., hole=False)
# ================================================================ 7  I sold for 10X: a small man, one lamp, and the shadow he always wanted
MS = A3(1.35, 2., 3.1); SOLD = at('sold', 0, K11); X10 = at('10x.'); GOD = at('oh', 0, X10); WOW = [at('wow,') - .06, at('wow,', 1), at('wow,', 1) + .22]      # the third is said on the cut: it lands a breath early
def ego(c, o, s, arms, crown=1.):
    """his shadow: the same man, but broad, and with a crown"""
    f = lambda q, w: c.path([o + A3(x * s, 0, z * s) for x, z in q], M.CARD, w * s); hip = (0, .8)
    for g in (-1, 1): f([(0, .85), (g * .16, .4), (g * .24, 0)], 46)
    c.fill(c.px([o + A3(x * s, 0, z * s) for x, z in ((-.17, .78), (-.36, 1.36), (-.12, 1.46), (.12, 1.46), (.36, 1.36), (.17, .78))]))
    for g, (a, b) in zip((-1, 1), arms): e = (g * .27 + .32 * math.sin(a), 1.32 - .32 * math.cos(a)); f([(g * .22, 1.32), e, (e[0] + .34 * math.sin(b), e[1] - .34 * math.cos(b))], 34)
    c.fill(c.px([o + A3(x * s, 0, z * s) for x, z in _c(0, 1.72, .24)])); k = crown
    if k > .02: c.fill(c.px([o + A3(x * s, 0, (1.88 + z * k) * s) for x, z in ((-.27, 0), (-.36, .44), (-.205, .20), (-.17, .47), (-.075, .20), (0, .52), (.075, .20), (.17, .47), (.205, .20), (.36, .44), (.27, 0))]))
@shot(K11 - .5, K12)
def tenx(c, t):
    T = K11 - .5 + t
    if T < K11 or T >= K12: return
    top = LL.click(T, K11 + .05); foot = ease((T - X10 + .12) / .5); pr = ease((T - SOLD) / .35); hop_ = sum(bump(T - w_, .3, .28) for w_ in WOW) + bump(T - X10, .4, .3); a0 = lerp(.35, 1.2, pr); up_a = ease((T - X10 + .1) / .28); a0 = lerp(a0, 1.95, up_a); sw = .12 * math.sin(T * 5.2) * foot; b0 = .2 + .45 * up_a; arms = ((-a0 - sw, -a0 - b0 - sw), (a0 - sw, a0 + b0 - sw)); breathe = 1 + .02 * math.sin(T * 2.4)
    LL.light(c, MS + A3(-.2, -.3, 8.0), 12, LL.WARM, 1.9 * top * (1 - .8 * foot), .3, him=False, spot=(MS, 11), haze=1.)
    LL.light(c, MS + A3(-.35 - .15 * math.sin(T * .7), -2.6, .35), 9, LL.WARM, 1.25 * foot, .03, him=False)
    if foot > .02:
        with LL.ghost(c, 2., foot): ego(c, MS + A3(0, 0, hop_), 1.6, arms, ease((T - X10 - .1) / .4))
    with LL.layer(c, 2.):
        ch = man(c, MS + A3(0, 0, hop_), 1.6, WH, arms, .2, 16, sq=breathe, seed=80); medal(c, ch + A3(0, -.1, -.68), .40, ch + A3(0, -.1, .2))
    c.path([MS + A3(-1.5, 0, -.04), MS + A3(1.5, 0, -.04)], WH, 11, ease((T - K11 - .02) / .5), seed=6)
    LL.gloss(c, .6 * foot)
    if T > X10 - .1:                                                            # 10X: written in light, then it stays
        k = ease((T - X10 + .1) / .42)
        with LL.layer(c, 1.6): c.say('10X', A3(-2.75, 1.6, 6.75), 2.15, k, GRN)
    # all their friends, from behind
    for i in range(9):
        x = -4.75 + 1.19 * i; u = out((T - at('all', 0, X10) - .05 * (4 - abs(i - 4))) / .8, 3); up_ = ease((T - GOD - .06 * abs(i - 5.5)) / .3); j = sum(bump(T - w_ - .02 * i, .3, .26) for w_ in WOW) + .07 * abs(math.sin(T * 4.5 + i * 1.3)) * up_
        if u <= 0: continue
        o = A3(x + (6.5 if i > 4 else -6.5) * (1 - u), -.6, 1.72 + j + .06 * abs(math.sin(u * 14)) * (u < 1)); c.fill(c.px([o + A3(px, 0, pz) for px, pz in ((-.4, -.42), (-.34, .16), (-.12, .27), (.12, .27), (.34, .16), (.4, -.42))])); a = lerp(.4, 2.6 + .2 * math.sin(T * 7 + i), up_); P = lambda px, pz: o + A3(px, 0, pz); w = 13
        for g in (-1, 1): c.path([P(g * .33, .16), P(g * (.33 + .25 * math.sin(a)), .16 - .25 * math.cos(a)), P(g * (.33 + .34 * math.sin(a * 1.06)), .16 - .62 * math.cos(a * 1.06))], WH, w, seed=i * 5)
        c.path([P(-.4, -.42), P(-.34, .16), P(-.12, .27), P(.12, .27), P(.34, .16), P(.4, -.42)], WH, w, seed=i * 5 + 1); h = [P(px, pz) for px, pz in _c(0, .52, .24)]; c.fill(c.px(h)); c.path(h, WH, w, seed=i * 5 + 2)
    for w_, (x, yy, z, s_, r_) in zip(WOW, ((-3.5, 0., 4.3, .85, .12), (3.95, 0., 4.9, .85, -.12), (-1.05, 0, 4.15, .7, -.05))):
        u = T - w_ + .06
        if u > 0: k = M.back(cl(u / .36), 1.8); c.say('wow', A3(x, yy, z), s_ * k, 1., WH, rot(roll=-r_))
# ================================================================ 8  what the seller thinks when the lamp is off him: the shadow shrinks to his real size, and we go into his thought
LX = [-3.0, -.6, 1.8, 4.2]; LZ = .05; LH_ = 5.6; LOFF = [at('business', 0, K13), at('price', 0, K13), at('else.', 0, K13)]; TAKE = at('taken'); Q0 = A3(.4, 0, 2.95); CL_ = A3(-2.0, 1.4, 6.05); S0_ = .345
def lamps(c, T, S=1., off=None, on0=0., seller=True, draw=1., reach=0.):
    """four buyers under four lamps. S, off = the row seen small, inside a thought"""
    off = A3(0, 0, 0) if off is None else off; y = 2.; P = lambda x, z, yy=y: A3(x * S + off[0], yy, z * S + off[2]); g = ease((T - TAKE) / .4)
    for i, x in enumerate(LX):
        last = i == 3; on = LL.click(T, on0 + .09 * i) * (LL.clunk(T, LOFF[i]) if not last else 1.); k = .16 + .84 * on; cc = tuple(v * k + 12 * (1 - k) for v in mix(WH, GRN, g * last)); d = lambda a, b=.35: cl((draw * 1.6 - a) / .6) if draw < 1 else 1.
        LL.light(c, P(x, LH_ + .1, y - .3), 7 * S, mix(LL.WARM, tuple(v * .6 + 90 for v in GRN), g * last), 1.5 * on * (1 + .5 * g * last), .22 * S, him=False, spot=(P(x, 0, y + .1), 12.5), haze=.95 / max(S, .5), steps=12, cast=False, reach=reach)
        c.path([P(x, lerp(LH_ + 1.25, 9.8, ease((S - .5) / .5))), P(x, LH_ + .6)], cc, 7, d(0), seed=300 + i); c.path([P(x - .42, LH_), P(x - .16, LH_ + .55), P(x + .16, LH_ + .55), P(x + .42, LH_), P(x - .42, LH_)], cc, 11 * max(S, .6), d(.1), seed=310 + i)
        no = ease((T - LOFF[i] + .40) / .24) if not last else 0.; shake = .09 * math.sin((T - LOFF[i]) * 24) * bump(T - LOFF[i] + .38, .4) if not last else 0.; take = ease((T - TAKE + .28) / .3) if last else 0.; a = lerp(lerp(.32, 1.45, no), 2.1, take); b = .3 * no + .5 * take
        man(c, P(x + shake, LZ), 1.08 * S, cc, ((-a, -a - b), (a, a + b)), .2, 13 * max(S, .55), seed=320 + i * 14, p=d(.2))
    if seller:                                                                  # it is he who walks from lamp to lamp with his price over his head
        X = [x - 1.18 for x in LX]; K_ = [(K13 - .2, X[0] - 3.5), (LOFF[0] - .45, X[0]), (LOFF[0] + .06, X[0]), (LOFF[1] - .30, X[1]), (LOFF[1] + .06, X[1]), (LOFF[2] - .35, X[2]), (LOFF[2] + .1, X[2]), (TAKE - .28, X[3])]; xs = float(keys(T, *K_)); v = float(keys(T + .04, *K_) - keys(T - .04, *K_)) / .08; w = cl(abs(v) / 1.5); st = math.sin(xs * 4.6); yy = 1.2; give = ease((T - TAKE + .12) / .3); hop_ = .05 * abs(math.cos(xs * 4.6)) * w; col = mix(WH, GRN, g)
        a = lerp(2.35, .35, ease((T - TAKE - .12) / .4)); h = man(c, A3(xs, yy, LZ + hop_), 1.08, WH, ((-a, -a - .35 * cl(a - .4)), (a, a + .35 * cl(a - .4))), .2 + .34 * st * w, 13, seed=400, lean=.05 * w)
        with LL.layer(c, yy - .2, cast=.6): tag(c, A3(lerp(xs, LX[3], give), yy - .2, LZ + 3.02 + hop_ + .28 * bump(T - TAKE + .12, .32)), rot(roll=.03 * st * w), '$10M', .44, col, 1., col, 22, fill=g)
def cloud(c, C, rx, rz, p=1., a=1., w=14):
    """a thought"""
    n = 9; q = []
    for i in range(n):
        t0, t1 = TAU * i / n + .2, TAU * (i + 1) / n + .2; A, B = (A3(math.cos(t) * rx, 0, math.sin(t) * rz) for t in (t0, t1)); m = (A + B) / 2 * 1.42; q += [bez(A, m, B, u) for u in np.linspace(0, 1, 9)[:-1]]
    q = [C + z for z in q]; q.append(q[0]); a > .01 and c.fill(c.px(q), a=a * .85); c.path(q, WH, w, p, seed=500)
MIND = at('mind'); LOGIC = at('logical'); SAY = at('saying,')
@shot(KM_ - .16, K13)
def mind(c, t):
    T = KM_ - .16 + t
    if T < KM_ or T >= K13: return
    g = ease((T - SAY + .28) / (K13 - SAY + .24)); Z = (1 / S0_) ** g; tgt = CL_ * (1 - g) + A3(Q0[0], CL_[1], Q0[2]) * g; f = lambda p: A3((p[0] - CL_[0]) * Z + tgt[0], p[1], (p[2] - CL_[2]) * Z + tgt[2]); small = ease((T - KM_ - .15) / 1.5); th = ease((T - MIND + .1) / .4)
    L = lerp(MS + A3(-.35, -2.6, .35), MS + A3(-2.2, -5., 6.5), small); LL.light(c, L, 9, LL.WARM, lerp(1.25, .4, small) * (1 - g), lerp(.03, .3, small), him=False)
    with LL.ghost(c, 2., 1 - g): ego(c, MS, 1.6 * lerp(1., .62, small), ((-1.95 + 1.6 * small, -2.6 + 2.2 * small), (1.95 - 1.6 * small, 2.6 - 2.2 * small)), 1 - small)
    if g < .8:
        with LL.layer(c, 2., cast=.0):
            a0 = lerp(1.95, .35, ease((T - KM_ - .1) / .7)); b0 = lerp(2.6, .5, ease((T - KM_ - .1) / .7)); ch = man(c, f(MS), 1.6 * Z, WH, ((-a0, -b0), (lerp(a0, .75, th), lerp(b0, -2.75, th))), .2, 16 * min(Z, 1.6), seed=80); medal(c, ch + A3(0, -.1, -.68 * Z), .40 * Z, ch + A3(0, -.1, .2 * Z)); c.path([f(MS + A3(-1.5, 0, -.04)), f(MS + A3(1.5, 0, -.04))], WH, 11, seed=6)
    hd = MS + A3(-.4, 0, 3.15)
    for i, (dx, dz, rr) in enumerate(((-.28, .18, .11), (-.62, .42, .17))): k = M.back(cl((T - MIND - .12 * i) / .3)) * (1 - ease((g - .15) / .4)); k > .02 and g < .8 and c.path([f(hd + A3(dx + math.cos(a) * rr * k, -.2, dz + math.sin(a) * rr * k)) for a in np.linspace(0, TAU, 14)], WH, 11 * k, seed=510 + i)
    pc = ease((T - MIND - .2) / .75)
    if pc > 0: cloud(c, tgt + A3(0, 0, -.08 * Z), 2.0 * Z, 1.3 * Z, pc, ease((pc - .4) / .5) * (1 - ease(g * 1.6)), 14 * (1 - ease((g - .45) / .5)))
    lamps(c, T, S0_ * Z, A3(tgt[0] - Q0[0] * S0_ * Z, 0, tgt[2] - Q0[2] * S0_ * Z), LOGIC + .1, False, ease((T - LOGIC + .25) / .8), lerp(LH_ * S0_ + .1, 16., max(0, g) ** 2)) if T > LOGIC - .25 else None
@shot(K13, K14)
def nobody_else(c, t):
    T = K13 + t
    if T < K14: lamps(c, T)
# ================================================================ 9  the first picture again, answered
SF = SH + A3(.1, 0, 0); DR = at('dream', 0, K14); SEC = at('second'); BEST = at('offer'); ME = at('me.')
@shot(K14, 80.)
def second_best(c, t):
    T = K14 + t; pull = ease((T - at("you've", 0, K14) + .1) / .9); LL.lens(c, lerp(15., 0., pull), .30); away = ease((T - DR - .2) / 3.2); a = ease((T - K14 + .15) / .7); low = ease((T - ME + .95) / .95)
    # the dream: far away, bright, and further with every word
    o = A3(lerp(-.6, 6.2, away), lerp(11., 26., away), lerp(10.5, 17.6, away)); y = o[1]; dim = 1 - .55 * pull; cc = tuple(v * dim for v in WH)
    if pull < 1 or low < 1:
        with LL.layer(c, y, a=1 - low): string(c, o + A3(0, 0, 2.3), o + A3(0, 0, 14), col=cc); tag(c, o, rot(roll=.05 * math.sin(T * 1.6)), 'dream price', 2.35 * (.96 + .04 * a), cc, a, cc, 15, ta=ease((T - K14 - .1) / .5))
    # the offer: here, now, on the same little shop
    L = lerp(SF + A3(-1.6, -4.5, 5.2), SF + A3(.02, -1.15, -.28), low); LL.light(c, L, 9, LL.WARM, lerp(.45, 1.2, low) * ease((T - K14 + .3) / .8), lerp(.27, .02, low), him=False)
    with LL.ghost(c, 0., low): tower(c, SF, .42, lerp(.24, 1., low), low)
    with LL.layer(c, 0.): firm(c, SF, .95, WH, 13)
    x = T - BEST; k = .62; P = A3(-2.0, -.4, 3.6); u = T - SEC + .05
    if u > -.85:
        dz = -catch(u, 16, 9.5, 2.6) if u > 0 else fall(u, 16, 17)
        with LL.layer(c, -.4, cast=.0):
            string(c, P + A3(0, 0, 8), P + A3(0, 0, dz + k * 1.42 * (TH / 2 - .14))); o2 = P + A3(0, 0, dz)
            for i in range(10): slice_(c, i, o2 + A3((-TW / 2 + SW * (i + .5)) * k * 1.42 + (i - 4.5) * .03, 0, 0), np.eye(3), k * 1.42, GRN, 1., 1., 1., 10, fill=ease((T - BEST - .04 * i) / .25))
