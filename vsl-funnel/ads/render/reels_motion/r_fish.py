"""fish: "We can't sell to fish". The marble behind him looks like a street map, so it becomes one: light runs through the real veins and they are the roads round his clinic. His own hand swings the compass that draws how far customers come from.
One circle carries the reel. 1 the reach, half of it water   2 the fish look at us   3 the same circle is the ceiling his tower knocks against   4 boom, the lid jumps and falls back   5 three pushes, same knock, and the fish again
6 another five floors stand on top: ten   7 the compass takes two steps along the wall to the next town, the light runs down the real road, the kingpin loses his crown   8 the second circle closes; and who wears the crown? (last picture = first picture)"""
import math
import cv2, numpy as np
import motion as M, vert
from motion import *
from vert import at, end, cam, S0, MUTE, CAPY, R as REEL
import living_wall as lw, type_ink as ti
from living_wall import smooth
M.DRIFT = 0.; A_ = np.array; pi, sn, cs, TAU = math.pi, math.sin, math.cos, 2 * math.pi; W = lw.Wall('fish')
C1, RR, C2 = A_((0., 1.2)), 4.65, A_((9.3, 1.2)); FL, ROOF, BW = .84, .45, 1.7            # the clinic, its reach, the clinic in the next town (exactly two reaches away); floor (five floors and the roof are exactly the reach), roof, width
SEG = [g[0] / M.F for g in REEL['seg']] + [REEL['len']]; END = REEL['len']                                          # where the footage cuts
def rt(t):
    """reel second at which second t of the clean footage is seen"""
    f = t * M.F; return next((n0 + f - fa) / M.F for n0, fa, fb, _ in REEL['seg'] if fa <= f < fb)
bell = lambda x: math.sin(pi * cl(x)) ** 2
damp = lambda x, f=3., k=6.: math.exp(-k * x) * math.cos(TAU * f * x) if x > 0 else 0.
pol = lambda a, r=RR, o=C1: A_(o) + r * A_((cs(a), sn(a)))
# ================================================================ the cast
def ring(o, r, a0=0., a1=360., n=90): a = np.radians(np.linspace(a0, a1, n)); return np.c_[o[0] + r * np.cos(a), o[1] + r * np.sin(a)]
def spline(P, n=60):
    """a smooth line through points"""
    P = A_(P, float); P = np.r_[2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]; m = len(P) - 3; u = np.linspace(0, m - 1e-6, n); i = u.astype(int); t = (u - i)[:, None]; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
def even(P, n): P = A_(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, P[:, i]) for i in range(P.shape[1])], 1)
TOP = spline([(0, .02), (.06, .20), (.20, .36), (.40, .42), (.62, .33), (.82, .16), (1., .085)], 40); BOT = spline([(1., -.085), (.82, -.15), (.62, -.31), (.40, -.40), (.20, -.34), (.06, -.18), (0, .02)], 40)
def fish(R, o, s=1., d=1, T=0., look=(0., 0.), lid=0., blink=0., mouth=0., o_=0., wag=1., tilt=0., h=.25, col=WH, w=14., crown=0., seed=300, a=1.):
    """o = middle of the body, s = its length, d = +1 it swims to the right. look -1..1 each way (0, 0 = straight at us), lid 0..1 half shut from above, blink 0..1, mouth -1 sad .. 1 happy, o_ = how far it is open, wag = how hard it swims"""
    ph = T * 7.5; bend = lambda x: wag * (.012 + .075 * x ** 2) * np.sin(5.2 * x - ph) + wag * .012 * math.sin(ph); c_, s_ = cs(tilt), sn(tilt); K = mix(CARD, col, a) if a < 1 else col      # a wave that runs backwards through the body, small at the head, large at the tail
    def g(P, up=0.): P = A_(P, float).reshape(-1, 2); x, y = P[:, 0], P[:, 1] + bend(np.clip(P[:, 0], 0, 1.35)) + up; x = (.5 - x) * s * d; y = y * s; return np.c_[o[0] + x * c_ - y * s_, o[1] + x * s_ + y * c_, np.full(len(x), h)]
    q = .16 * math.sin(ph - 5.6) * min(1, wag); tail = spline([(1., .085), (1.13, .20 + q * .4), (1.30, .37 + q), (1.27, .16 + q), (1.20, q * .8), (1.27, -.16 + q), (1.30, -.35 + q), (1.13, -.19 + q * .4), (1., -.085)], 40); R.fill(g(np.r_[tail, tail[:1]])); R.line(g(tail), w * .9, K, seed=seed + 1)
    dors = spline([(.30, .40), (.36, .55), (.45, .60), (.50, .53), (.57, .57), (.62, .47), (.68, .48), (.72, .27)], 34); R.fill(g(np.r_[dors, [(.5, .3)]])); R.line(g(dors), w * .8, K, seed=seed + 2); body = np.r_[TOP, BOT[1:]]; R.fill(g(body)); R.line(g(body), w, K, seed=seed)
    f = .30 + .16 * math.sin(T * 5.2 + 1) * (.4 + .6 * wag); R.line(g(spline([(.48, -.06), (.58, -.06 - .16 * f), (.66, -.09 - .5 * f), (.57, -.10 - .42 * f), (.49, -.14)], 20)), w * .72, K, seed=seed + 3); R.line(g(spline([(.385, .17), (.425, .02), (.395, -.15)], 12)), w * .62, K, seed=seed + 4); my = -.10
    if o_ > .08: q = ring((.095, my), .043, 0, 360, 20); q = (q - (.095, my)) * (.85, .4 + .9 * o_) + (.095, my); R.fill(g(q), (7, 5, 4), cast=False); R.line(g(q), w * .72, K, seed=seed + 5, cast=False)
    else: R.line(g(spline([(.030, my + .03 * mouth), (.105, my - .022 * mouth), (.185, my + .045 * mouth)], 10)), w * .80, K, seed=seed + 5, cast=False, wob=.5)
    for i, (ex, ey, er) in enumerate(((.285, .165, .112), (.125, .175, .098))):              # both eyes on the side we see: that is what makes it look at you
        R.fill(g(ring((ex, ey), er, 0, 360, 26)), K, cast=False); b = cl(max(lid * .5, blink)); px, py = ex - look[0] * d * er * .48, ey + look[1] * er * .48; R.fill(g(ring((px, py), er * .45, 0, 360, 16)), (10, 8, 6), cast=False)
        if b > .02: z = np.clip(1 - 2 * b, -1, 1); a0 = math.degrees(math.asin(z)); q = ring((ex, ey), er * 1.07, a0, 180 - a0, 20); R.fill(g(q), CARD, cast=False); R.line(g([q[-1] - (.012, 0), q[0] + (.012, 0)]), w * .92, K, seed=seed + 7 + i, cast=False, wob=.3); R.line(g(q), w * .5, K, seed=seed + 9 + i, cast=False, wob=.3)
    if crown > 0: crown_(R, g([(.235, .385)])[0], .40 * s, h=h + .03, col=col, w=w * .8, tilt=(tilt + .20 * d) if crown <= 1 else 0.)
    return g
def crown_(R, o, s=1., h=.3, col=WH, w=13., tilt=0., sq=1.):
    """five strokes of a crown, o = middle of its lower rim"""
    P = A_([(-.5, 0), (-.58, .62), (-.27, .30), (0, .74), (.27, .30), (.58, .62), (.5, 0), (-.5, 0)]) * (s, s * sq); c_, s_ = cs(tilt), sn(tilt); f = lambda q: np.c_[o[0] + q[:, 0] * c_ - q[:, 1] * s_, o[1] + q[:, 0] * s_ + q[:, 1] * c_, np.full(len(q), h)]; R.fill(f(P)); R.line(f(P), w, col, seed=470); R.line(f(A_([(-.52, .14), (.52, .14)]) * (s, s * sq)), w * .6, col, seed=471, cast=False)
def house(R, o, n=1., s=1., h=.16, col=WH, w=13., p=1., sign=True, sq=1., seed=400, lit=None, a=1., gable=1.):
    """the clinic: n floors, a gable, a cross. o = middle of its foot. sq = pressed flat (below 1) or stretched, keeps its area. lit(floor, window) = light in a window. returns the height of its top"""
    K = mix(CARD, col, a) if a < 1 else col; k = 1 / math.sqrt(sq); f = lambda P: np.c_[o[0] + A_(P, float)[:, 0] * s * k, o[1] + A_(P, float)[:, 1] * s * sq, np.full(len(P), h)]; b, H = BW / 2, n * FL; body = [(-b, 0), (-b, H), (0, H + ROOF * gable), (b, H), (b, 0), (-b, 0)]; R.fill(f(body)); R.line(f(body), w, K, cl(p * 1.6), seed=seed); m = int(math.ceil(n - 1e-6))
    for i in range(1, m): R.line(f([(-b, i * FL), (b, i * FL)]), w * .55, K, cl(p * 2 - .6), seed=seed + i, cast=False)
    for i in range(m):
        z = i * FL
        if n - i < .8: continue
        for j, x in enumerate((-.52, 0., .52)):
            if i == 0 and j == 1: R.line(f([(-.15, 0), (-.15, .5), (.15, .5), (.15, 0)]), w * .62, K, cl(p * 2 - .8), seed=seed + 20, cast=False); continue
            q = [(x - .14, z + .24), (x - .14, z + .60), (x + .14, z + .60), (x + .14, z + .24), (x - .14, z + .24)]; v = lit(i, j) if lit else 0.
            v > .02 and R.fill(f(q), mix(CARD, K, v), cast=False); R.line(f(q), w * .55, K, cl(p * 2 - .9), seed=seed + 22 + i * 3 + j, cast=False)
    if sign: y = H + ROOF * gable * .36; R.line(f([(-.13, y), (.13, y)]), w * .85, K, cl(p * 2 - 1), seed=seed + 60, cast=False); R.line(f([(0, y + .13), (0, y - .13)]), w * .85, K, cl(p * 2 - 1), seed=seed + 61, cast=False)
    return o[1] + (H + ROOF * gable) * s * sq
LEG = 4.25
def compass(c, foot, lead, hf=0., hl=0., tip=0., w=13., col=WH, leg=LEG, dark=.62):
    """a real compass standing on the wall: needle on foot, pencil on lead (u, v), hf hl = how far each is lifted off the stone, tip = its head nods. returns where the head is on the canvas"""
    f, l = A_((*foot, hf), float), A_((*lead, hl), float); d = l - f; g = float(np.linalg.norm(d)); e = d / (g + 1e-9); up = A_((0, 0, 1.)) - e * e[2]; up /= np.linalg.norm(up); H = (f + l) / 2 + up * math.sqrt(max(.2, leg * leg - g * g / 4)) + e * tip; q, k = W.px(c, A_([f, l, H, H + up * .8])); F_, L_, H_, T_ = q; z = [float(np.clip(v / 156., .5, 2.4)) for v in k]
    with W.relief(c, dark=dark, polish=.15, ink=False) as R: R.line([f, H], 34, col); R.line([l, H], 34, col); R.line([H, H + up * .7], 44, col)
    def bar(P0, P1, w0, w1, seed, z0=0., z1=1.): P0, P1 = P0 + (P1 - P0) * z0, P0 + (P1 - P0) * z1; n = A_((-(P1 - P0)[1], (P1 - P0)[0])); n = n / (np.hypot(*n) + 1e-6); Q = A_([P0 + n * w0 / 2, P1 + n * w1 / 2, P1 - n * w1 / 2, P0 - n * w0 / 2]); c.fill(Q); c.outline(Q, col, w * .8, 1, seed)
    c.pen([F_, F_ + (H_ - F_) * .16], col, 9 * z[0], seed=501); bar(F_, H_, 15 * z[0], 42 * z[2], 502, .13); bar(L_, H_, 22 * z[1], 42 * z[2], 504, .20); s_ = H_ - L_; n = A_((-s_[1], s_[0])) / (np.hypot(*s_) + 1e-6); t0, t1, b = L_ + s_ * .055, L_ + s_ * .22, 15 * z[1]; Q = A_([t0 + n * b, t1 + n * b, t1 - n * b, t0 - n * b])
    c.fill(Q); c.outline(Q, col, w * .75, 1, 506); c.pen([t0 + n * b, L_, t0 - n * b], col, w * .7, seed=508); c.pen([L_, L_ + s_ * .02], col, w * .9, seed=509); bar(H_, T_, 24 * z[2], 30 * z[2], 511); r = 33 * z[2]; a_ = np.linspace(0, TAU, 26); Q = np.c_[H_[0] + r * np.cos(a_), H_[1] + r * np.sin(a_)]; c.fill(Q); c.pen(Q, col, w * .85, seed=513); c.pen([H_ - (6, 0), H_ + (6, 0)], col, 12 * z[2], seed=514); return H_
_t = {}
def words(c, s, o, size=.6, p=1., col=WH, align='c', p0=0., seed=800, wk=1.):
    """marker writing on the wall. o = middle of the baseline (u, v), size = height of a capital"""
    if p <= p0: return
    X = _t.setdefault((s, size), ti.Text(s, size)); x0 = o[0] + {'c': -X.w / 2, 'l': 0., 'r': -X.w}[align]
    for l in X.L:
        a, b = l['a'], l['b']; pp, qq = cl((p - a) / (b - a)), cl((p0 - a) / (b - a))
        if pp <= qq: continue
        t = [np.hypot(*np.diff(P, axis=0).T).sum() for P, _ in l['S']]; tot, z = sum(t), 0.
        for j, (P, w) in enumerate(l['S']): q, k = W.px(c, P + (x0, o[1])); ti.stroke(c, q, w * k * wk, col, cl((pp * tot - z) / t[j]), cl((qq * tot - z) / t[j]), seed + l['i'] * 7 + j, .5); z += t[j]
# ================================================================ the wall's camera, his camera, the light
S_ = A_((1., -1.)); F0 = A_((-2.6, -.95)); V_FISH0 = (F0, (1080, 960), 335.); V_MAP = (C1, (1080, 1000), 156.); V_FISH = ((-2.6, -.30), (1080, 985), 385.); V_TOWER = (C1, (1080, 1745), 139.); V_ALL = ((4.65, 1.2), (1080, 1230), 112.); V_DOME = (C1, (1080, 1745), 188.); V_KNOCK = ((.30, 5.85), (1080, 690), 228.); V_SHOAL = ((-2.42, 2.45), (1080, 1000), 345.)
def between(a, b, e):
    """from one framing of the wall to another in a straight zoom: one spot of the wall stands still on the way"""
    if e <= 0: return a
    if e >= 1: return b
    (p0, q0, k0), (p1, q1, k1) = a, b; p0, q0, p1, q1 = (A_(z, float) for z in (p0, q0, p1, q1)); k = k0 * (k1 / k0) ** e
    if abs(math.log(k1 / k0)) > .1: p = ((q1 - q0) * S_ + k0 * p0 - k1 * p1) / (k0 - k1); return p, q0 + k0 * (p - p0) * S_, k
    return p1, lerp(q0 + k0 * (p1 - p0) * S_, q1, e), k
VK = []                                                                    # (from second, framing, seconds, on): on 0 = the wall as filmed, 1 = square behind him
def wall(t, v, d=0., on=1.): VK.append((t, v, d, on))
def wallcam(T):
    v, on = V_FISH0, 1.
    for t, v1, d, o1 in VK:
        if T >= t: e = ease((T - t) / d) if d > 0 else 1.; v = between(v, v1, e); on = lerp(on, o1, e)
    return dict(at=v[0], to=v[1], k=v[2], on=on)
W.cam = wallcam
def both(t, s, x, v, d, on):
    """he and the wall move together"""
    cam(t, s, x, d); wall(t, v, d, on)
tFor, tHalf, tWhat, tR1, tD, tR2, tW, tWe, tFi = at('For one'), at('half'), at('what do you'), at('radius'), at('diameter'), at('radius', 1), at('water'), at('We can\'t'), at('fish'); tIs0 = at('is water') - .04; tIs, tOr, tCe, tBr, tQu, tJu, tBo, tTa, tAn, tAg = at('is going'), at('organic'), at('ceiling'), at('break'), at('quickly'), at("can't just"), at('boom'), at('take off'), at('and build'), end('again')
t5, tYP, t10, tHi, tHm, tAd, tAm, tGe, tMa, tRi, tYG = at('five mil'), at("You're probably"), at('10 mil'), at('hiring'), at('more', 0, at('hiring')), at('advertising'), at('more', 0, at('advertising')), at('getting more'), at('market', 0, at('getting more')), at('right'), at("You're going"); tMu, tTen, tF5, tAn5, tMi = at("It's much"), at('10 million'), at('the five'), at('another five'), at('mil', 0, at('another five')); tCi, tNow, tL25, t25, tK25, tL50, t50, tK50, tDo, tSu, tTo, tBuy, tKi, tTh = at("you're in a city"), at('now'), at('Look'), at('25'), at('kilometers'), at('look', 1), at('50'), at('kilometers', 1), at('down to'), at('suburb'), at('to the next', 1), at('buy out'), at('kingpin'), at('there', 0, at('kingpin')); tI1, tI2, tO2, tAdd, tMl, tYo, tCo = at('It takes'), at('it takes', 1), at('one', 0, at('it takes', 1)), at('add'), at('millions'), at('your', 0, at('millions')), at('company')
wall(-9, V_FISH0); wall(-.28, V_MAP, 1.95); wall(tW + .60, V_FISH, .95); both(SEG[4], S0, .5, V_MAP, 0, 0.); both(tIs - .18, 1., .5, V_DOME, 1.2, 1.); both(SEG[6], S0, .5, V_TOWER, 0, 0.); both(end('today') + .04, 1., .5, V_TOWER, 1.05, 1.); wall(at('by hiring') + .10, V_KNOCK, .75); wall(tGe - .22, V_SHOAL, .85); both(end('right') - .16, S0, .5, V_SHOAL, .86, 0.); both(SEG[8], 1., .5, V_TOWER, 0, 1.)
wall(SEG[10] + 1.22, V_MAP, 1.25); wall(tL25 - .25, V_ALL, 3.4); both(SEG[12], S0, .5, V_ALL, 0, 0.); both(tI2 - .12, 1., .5, V_ALL, 1.0, 1.); wall(tYo + .20, V_FISH0, .82)
cam(0, 1., .64, 0); cam(SEG[3], 1., .5, 0); cam(SEG[5], 1., .43, 0)
def captions_at(*k):
    """(from second, height) ..."""
    for (a, y), (b, _) in zip(k, k[1:] + ((999, 0),)): CAPY.append((a, b, y))
MUTE.append((tI2 - .06, tO2 + .02))
captions_at((0, 1866), (SEG[4], 2960), (at('to have an') - .06, 1866), (SEG[6], 2960), (tYP - .05, 1866), (tYG - .05, 2960), (SEG[8], 1866), (SEG[12], 2960), (tI2 - .05, 1866))

# ================================================================ the map: shore, roads, houses, little cars, water
SHORE = even(W.route((-.55, 8.6), (-.95, -3.36), box=(-1.7, -3.41, -.25, 8.8), via=((-.8, 1.25),)), 160); _o = np.argsort(SHORE[:, 1]); shore = lambda v: np.interp(v, SHORE[_o, 1], SHORE[_o, 0])
REACH = W.spread(tuple(C1)); ROADS = W.pick(.19, .3, inside=lambda p: p[:, 1] > -3.38); MAIN = W.pick(.30, .6, join=1.0, alone=3.0, inside=lambda p: p[:, 1] > -3.38); SEA = (W.pts[:, 0] < shore(W.pts[:, 1]) - .05) * smooth((6.35 - W.pts[:, 1]) / .7); RAD = np.hypot(*(W.pts - C1).T)
_h, _w = W._tex(2)[2].shape; _u, _v = W.u0 + (np.arange(_w) + .5) * 2 / lw.PPU, W.v1 - (np.arange(_h) + .5) * 2 / lw.PPU; M_SEA = np.uint8((_u[None] < shore(_v)[:, None] - .06) * smooth((6.35 - _v[:, None]) / .7) * 255); M_LAND = 255 - M_SEA
_soft = lambda u, v, o=C1, r=RR: smooth((r + .11 - np.hypot(u - o[0], v - o[1])) / .22)
def half(land, sea_=1., o=C1): return lambda u, v: _soft(u, v) * (land + (sea_ - land) * smooth((shore(v) + .2 - u) / .4))
GLOW = []                                                                  # one place to look at per moment: (from second, seconds, how bright a place of the wall is). The rest of the marble stays calm at a quarter
def glow(t, d, f, rest=.20): GLOW.append((t, d, f, rest))
def focus(T, u, v):
    b = np.ones(np.shape(u))
    for t, d, f, rest in GLOW:
        if T >= t: b = lerp(b, np.maximum(rest, f(u, v)), float(ease((T - t) / d)) if d > 0 else 1.)
    return b
REACHED = _soft(*W.pts.T); SEA_IN = (W.pts[:, 0] < shore(W.pts[:, 1]) - .05) * REACHED; M_IN = np.uint8((_u[None] < shore(_v)[:, None] - .06) * _soft(_u[None], _v[:, None]) * 255); M_NEAR = np.uint8((_u[None] >= shore(_v)[:, None] - .06) * _soft(_u[None], _v[:, None]) * 255)
_r = np.random.default_rng(3)
def towns():
    """small houses at real crossings: 0 round his clinic on the land side, 1 the suburb at 25, 2 the next town at 50. Never two too close"""
    N = W.d['nodes']; deg = np.bincount(W.d['ends'][W.d['power'] > .2].ravel(), minlength=len(N)); q = N[deg >= 3]; q = q[_r.permutation(len(q))]; o, g = [], []
    for k, (c, r0, r1, gap, most) in enumerate(((C1, 1.75, 4.25, 1.45, 9), ((C1 + C2) / 2 + (.55, -.1), .35, 1.9, .80, 6), (C2, 1.35, 3.6, 1.05, 11))):
        n = 0
        for p in q:
            if k == 0 and p[0] < .95: continue
            if r0 < np.hypot(*(p - c)) < r1 and p[1] < 5.6 and n < most and all(np.hypot(*(p - z)) > gap for z in o) and not (abs(p[0] - C2[0]) < 1.25 and p[1] > .9): o.append(p); g.append(k); n += 1
    return A_(o), A_(g)
TOWN, GROUP = towns(); TOWN_D = W.at(REACH, TOWN)
CARS = [W.route(tuple(np.round(p, 2)), (float(C1[0] + .55), float(C1[1] - .02)), box=(-.55, -3.4, 7.2, 7.6)) for p in TOWN[GROUP == 0]] + [W.route(p, (float(C1[0] + .55), float(C1[1] - .02)), box=(-.55, -3.4, 7.2, 7.6)) for p in ((3.45, 6.05), (5.9, 4.0), (5.2, -2.2), (1.7, 5.7))]; CAR_L = [np.hypot(*np.diff(q, axis=0).T).sum() for q in CARS]
ROW_V = []; _z = C1[1] + 4.15
while _z > C1[1] - 4.35: ROW_V.append(_z); _z -= .40 + .40 * cl((C1[1] + 4.15 - _z) / 8.4)
ROW_V = A_(ROW_V); DEPTH = np.clip((C1[1] + 4.2 - ROW_V) / 8.4, 0, 1); NR = 90
def _ends(v): e = math.sqrt(max(.2, RR ** 2 - (v - C1[1]) ** 2)); return -e + .16, float(shore(v)) - .13
ROWS = []                                                                  # every line of the water starts as a real way through the veins at its height
for v in ROW_V:
    a, b = _ends(v)
    if b - a > .5: ROWS.append([v, even(W.route((round(a, 2), round(float(v), 2)), (round(b, 2), round(float(v), 2)), box=(a - .25, v - 1.0, b + .25, v + 1.0)), NR), False])
_got = np.zeros((0, 2))
for r in sorted(ROWS, key=lambda r: np.abs(r[1][:, 1] - r[0]).mean()):    # one vein gives one wave: a line that would start on a vein that is already taken comes up out of the water later, on its own
    if len(_got) == 0 or (np.hypot(r[1][:, None, 0] - _got[None, :, 0], r[1][:, None, 1] - _got[None, :, 1]).min(1) < .16).mean() < .52: r[2] = True; _got = np.r_[_got, r[1]]
def wave(u, t, v, z, j): """height of the water line: sharp crests, flat troughs"""; f = TAU * u / (1.25 + .75 * z) - 2.3 * t + j * 2.1; return v + (.085 + .085 * z) * (np.sin(f) - .30 * np.cos(2 * f)) + .03 * np.sin(TAU * u / 5.2 + .7 * t + j)
def flood(d, T, t0): """how far a place d units from the shore has turned into water"""; return np.clip((T - t0 - np.asarray(d) / 15.) / .55, 0, 1)
def sea(c, T, t0, a=1., between=None, clear=()):
    """the water: every line lets go of the stone (its shadow comes off it), swings and lies down as a wave. Only inside the reach: outside the marble stays marble.
    between = [(height, draw)]: fish that swim behind the line below them. clear = [(u, v, half length, half height, 0..1)]: no line across a fish while the lines still swing"""
    things = sorted(between or [], key=lambda z: -z[0]); C = []; S = []; front = False
    def flush():
        nonlocal C, S
        if S: q = np.concatenate(S); c._do(lambda im, q=q: _shade(im, q, c.K))
        if C: q = np.concatenate(C); c._do(lambda im, q=q: lw.paint(im, q, c.K, lw.CHALK, a))
        C, S = [], []
    mid, km = W.px(c, [C1]); mid = mid[0]; km = np.hypot(*(W.px(c, [C1 + (RR, 0)])[0][0] - mid))
    for j, (v, R0, own) in enumerate(ROWS):
        while things and things[0][0] > v - .02: flush(); things.pop(0)[1](); front = True
        z = DEPTH[j]; a0, b0 = _ends(v); s = np.linspace(0, 1, NR); u = R0[:, 0] if own else a0 + (b0 - a0) * s; p = flood(np.maximum(0, shore(v) - u), T, t0)
        if p.max() <= 0: continue
        X = np.c_[a0 + (b0 - a0) * s, wave(a0 + (b0 - a0) * s, T, v, z, j)]
        if own: e = p ** 3 * (p * (p * 6 - 15) + 10); g = 16 * p * p * (1 - p) ** 2; Q = R0 * (1 - e[:, None]) + X * e[:, None]; Q[:, 1] += g * .30 * np.sin(TAU * (s * 1.9 - 1.3 * p) + j * .8); h = g * .95; al = smooth(p * 5)
        else: e = smooth(p * 1.6 - .6); g = 0. * p; Q = X; h = g; al = e
        q, k = W.px(c, np.c_[Q, h]); w = (8. + 8. * z) * (k / 156.) ** .6 * (1 - e * .60 * (1 - smooth(.70 + .75 * np.sin(1.15 * u + 1.9 * j - .55 * T)))) * (1 + .55 * g); al = al * (.72 + .28 * np.maximum(z, g)) * smooth((1.0 - np.hypot(*(q - mid).T) / km) / .035 + .4)      # the circle is a window: nothing hangs over its edge
        if front:
            for ou, ov, rx, ry, m in clear: al = al * (1 - m * smooth((1.30 - np.hypot((Q[:, 0] - ou) / rx, (Q[:, 1] - ov) / ry)) / .3))
        C.append(lw.caps(q, w / 2, al))
        if own and h.max() > .03: lu, lv, lh = W.lamp; Y = Q + (Q - (lu, lv)) * (h / (lh - h))[:, None]; qs, _ = W.px(c, Y); S.append(lw.caps(qs, w / 2 + 2, smooth(h * 6) * .85 * (al > .02), 8 + 24 * h))
    while things: flush(); things.pop(0)[1]()
    flush()
COAST = SHORE[(SHORE[:, 1] < 5.70) & (SHORE[:, 1] > -3.36)]; COAST = COAST[np.argsort(-COAST[:, 1])]; _k0 = int(np.argmin(np.abs(COAST[:, 1] - C1[1])))
def coast(c, p, a=.9, w=12, up=True):
    """the shore is one real vein; it lights up from the clinic outward. up=False: only below the clinic, where a tower stands in front of the rest"""
    q = W.px(c, COAST)[0]; k = mix(CARD, WH, a); c.pen(q[_k0:], k, w, p, 690, 0., .4); up and c.pen(q[:_k0 + 1][::-1], k, w, p, 691, 0., .4)
def _shade(im, q, K): z = 2 if K > .2 else 1; m = np.zeros((im.shape[0] // z, im.shape[1] // z), np.float32); lw._caps(m, np.ascontiguousarray(q), len(q), K / z); m = 1 - .6 * (cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR) if z > 1 else m)[..., None]; im[:] = (im * m + .5).astype(np.uint8)
def roads(c, T, x, a=.5, t0=None, land=1.):
    """the pen on the veins. t0 = when the water came (its half has no roads any more)"""
    v = (land + SEA_IN * ((0. if t0 is None else -smooth(flood(np.maximum(0, shore(W.pts[:, 1]) - W.pts[:, 0]), T, t0) * 4)))) * focus(T, *W.pts.T); W.roads(c, REACH, x, ROADS, a=a * v, w=(4.5, 18.))
def cars(c, T, a=1., x=99.):
    """people on their way to the clinic"""
    C = []
    for j, (q, l) in enumerate(zip(CARS, CAR_L)):
        for m in range(max(1, int(l / 2.6))):
            s = ((T * 1.05 + j * 1.37 + m * 2.6) % (l + .6)) / l
            if s >= 1 or s * l < .15: continue
            i = s * (len(q) - 1); k = int(i); p = q[k] + (q[min(k + 1, len(q) - 1)] - q[k]) * (i - k); k2 = min(len(q) - 1, k + 2); d = q[k2] - q[max(0, k - 1)]; d = d / (np.hypot(*d) + 1e-6) * .055; f = min(1, s * l * 2, (1 - s) * l * 2.5); C.append((p - d, p + d, f))
    if C: q0, _ = W.px(c, A_([z[0] for z in C])); q1, k = W.px(c, A_([z[1] for z in C])); r = 7.5 * (k / 156) ** .7; Q = np.c_[q0, r, q1, r, [z[2] for z in C], np.zeros(len(C))]; c._do(lambda im: (lw.paint(im, Q + np.array((0, 0, 7, 0, 0, 7, 0, 0.)), c.K, (10, 8, 7), .8 * a), lw.paint(im, Q, c.K, WH, a)))
HUT = [[(-.20, -.02), (-.20, .22), (.20, .22), (.20, -.02), (-.20, -.02)], [(-.28, .20), (0, .44), (.28, .20)], [(0, -.02), (0, .10)]]
def huts(c, T, x, a=.8, when=None):
    """the town: it stands up where the light has passed. when = for each group the second at which it stands up"""
    for j, (p, d, k) in enumerate(zip(TOWN, TOWN_D, GROUP)):
        g = spring((x - d - 1.2) / 5., .55, 9.) if when is None or when[k] is None else spring((T - when[k] - .05 * (j % 7)) / .9, .55, 11.)
        if g < .05 or (when is None and k): continue
        z = lambda i: W.px(c, A_(HUT[i]) * (g * .4 + .6, g) + p); (q0, kk), (q1, _), (q2, _) = z(0), z(1), z(2); w = 7.5 * (kk[0] / 156) ** .5; col = mix(CARD, WH, a); c.fill(np.r_[q0[:2], q1[1:2], q0[2:4]], CARD, min(1, a + .3)); c.pen(q0, col, w, 1, 700 + j, 0., .15); c.pen(q1, col, w, 1, 730 + j, 0., .15); c.pen(q2, col, w, 1, 760 + j, 0., .1)
# ================================================================ light
def reach1(T): return 2.4 + 3.2 * (max(0., T) * 2.3) ** 1.6                      # how far the light has run: a little already in the first frame, the whole wall after a second and a half
WAKE = lambda T: ease((T - END + .56) / .52)                                # the last moments: daylight comes back
PULSE = []                                                                 # extra light: fn(T) -> dict for W.light runs, or None
def light(T):
    on = wallcam(T)['on']
    if on <= 0: return None
    k = WAKE(T); x = reach1(T) if T < 9 else 99. if k <= 0 else lerp(11., reach1(0), k ** .7); wet = float(flood(1.0, T, tW + .04)) if T < SEG[4] else 1.; d = dict(day=0., amb=.72, dark=.12, sat=.45, focus=lambda u, v: focus(T, u, v), pools=[(0., 1.2, 5., .30)], bare=[], runs=[dict(A=REACH, x=x, mask=255 - M_IN, keep=.22, head=1., tail=3.), dict(A=REACH, x=x, mask=M_IN, keep=.22, head=1., tail=3., a=1 - wet)])
    if T < 2.6: d.update(day=1. - ease((T - 1.7) / .8), front=(REACH, x), sun=.88, sat=.38 + .07 * ease((T - 1.7) / .8))
    if wet > 0: d['bare'] = [dict(mask=M_IN, a=.94 * float(ease(wet)))]
    if k > 0: d.update(day=1., front=(REACH, x), sun=.88, sat=lerp(.45, .38, k)); d['bare'][0]['a'] = .94 * (1 - k)
    if on < 1: d.update(day=1 - ease(on * 1.25 - .1))
    if T > SEG[4]: d['fall'] = (1700, 2150, lerp(.40, 1., k)); d['runs'][0]['keep'] = lerp(.12, .22, k); d['amb'] = lerp(.70, .72, k); d['runs'][1]['a'] = k
    d['runs'] += [q for q in (f(T) for f in PULSE) if q]; return d
W.light = light
M.lit = lambda T: ease(wallcam(T)['on'] / .7)
def scene(a, b):
    """a drawn scene that is there exactly from a to b, also when a or b is a cut; while the wall comes or goes the ink comes and goes with it"""
    def deco(f):
        def g(c, t):
            tf = round(c.T * M.F) / M.F                                       # the frame's own time decides, not the shutter's: no half pictures at a cut
            if not a - 1e-4 <= tf < b - 1e-4: return
            T = c.T = min(max(c.T, a), b - 1e-3)
            on = smooth((wallcam(T)['on'] - .25) / .6)
            if on >= 1: f(c, T); return
            if on <= .01: return
            keep = c.im.copy(); f(c, T); c.im[:] = cv2.addWeighted(c.im, float(on), keep, 1 - float(on), 0)
        g.__name__ = f.__name__; g.__module__ = f.__module__; M.shot(a - .6, b)(g); return g
    return deco
town2 = lambda u, v: _soft(u, v, C2, 3.9) * (1 - .8 * np.exp(-((u - 6.95) ** 2 + (v - 3.1) ** 2) / .9))      # (the slab's joint: its lines meet their own mirror image there)
glow(rt(3.80) - .50, .8, half(.62, .62)); glow(tW - .10, .7, half(.45)); glow(SEG[4], 0, half(.9)); glow(tGe - .15, .7, half(.45)); glow(SEG[8], 0, half(.9)); glow(tTo + .05, .8, lambda u, v: np.maximum(half(.75)(u, v), town2(u, v))); glow(SEG[12], 0, lambda u, v: np.maximum(half(.9)(u, v), town2(u, v))); glow(tYo + .15, .7, half(.45)); glow(END - .56, .46, lambda u, v: np.ones(np.shape(u)))
# ================================================================ 1 and 2  how far do they come from, and what lives there
def hand_angles():
    """his real hand, that swings half circles round the other one, as the angle of the compass (radians), for every frame of the reel in which he does it"""
    p = np.concatenate([np.load(f'{M.LF}/hands_{i}.npz')['p'] for i in range(4)])[:, :, [0, 5, 9, 17]].mean(2); I = np.arange(int(rt(4.53) * M.F), int(rt(11.33) * M.F) + 1); X = np.full((len(I), 2), np.nan)
    for n, i in enumerate(I):
        q = p[REEL['fr'][i]]; q = q[np.isfinite(q[:, 0])]; q = q[np.argsort(q[:, 0])]
        if len(q) == 2 or (len(q) and q[0, 0] < 1500): X[n] = q[0]
    ok = np.isfinite(X[:, 0]); j = np.arange(len(I)); X = np.stack([np.interp(j, j[ok], X[ok, k]) for k in (0, 1)], 1); th = np.arctan2(-(X[:, 1] - 1200) / 470, (X[:, 0] - 1330) / 620); th = np.where(th < 0, th + TAU, th); g = np.exp(-np.arange(-5, 6) ** 2 / (2 * 1.5 ** 2)); g /= g.sum(); th = np.convolve(np.pad(th, 5, 'edge'), g, 'valid'); return I / M.F, math.radians(188) + .86 * (th - math.radians(188))
HT, HA = hand_angles(); tFoot, tOpen, tClean, tFree = rt(3.80), HT[0] - .42, 8.42, rt(11.30); theta = lambda T: float(np.interp(T, HT, HA)); PH0 = theta(tClean); PH1 = PH0 + TAU
def lead_angle(T): return theta(T) if T < tFree else theta(tFree) + (PH1 - theta(tFree)) * smooth(.12 + .88 * (T - tFree) / (tW + .06 - tFree)) if T < tW + .06 else PH1
def compass1(T):
    """foot, lead, how high each is lifted, nod of the head"""
    d = .85 + (RR - .85) * ease((T - tOpen) / .5); a = lead_angle(T) if T > HT[0] else HA[0] + .5 * (1 - ease((T - tFoot) / (HT[0] - tFoot))); f, l = C1.copy(), pol(a, d); hf, hl = 0., .5 * (1 - ease((T - tOpen - .1) / .3)); x = (T - (tFoot - .55)) / .55
    if x < 1: e = cl(x) ** 2.2; f = C1 + (1 - e) * A_((1.6, 8.6)); l = f + (l - C1); hf = 1.8 * (1 - e); hl += hf
    y = ease((T - tW - .30) / .75)
    if y > 0: f = f + y * A_((3.2, 8.8)); l = f + pol(a, RR * (1 - .75 * y)) - C1; hf, hl = 1.8 * y, 2.4 * y
    return f, l, hf, hl, .30 * damp(T - tFoot, 3.2, 7.) if T > tFoot else 0.
def hero(T):
    """where the first fish is, how wet and how large: on dry stone it gasps, makes room for the pencil and watches it go by, then the water comes"""
    w = float(flood(3., T, tW)); r = ease((T - 1.7) / 1.3); u = ease((T - tW - .15) / 1.1); p = F0 + r * A_((.36, .06)) + u * A_((-.41, 1.44)) + w * A_((.05 * sn(T * 1.3), .07 * sn(T * 2.1 + 1))); return p, w, 2.7 - .28 * r * (1 - u)
def circle(c, T, a0, a1, w=17, col=WH, o=C1, seed=600, p=1.): q = W.px(c, ring(o, RR, math.degrees(a0), math.degrees(a1), 140))[0]; c.pen(q, col, w, p, seed)
@scene(0, SEG[4])
def the_reach(c, T):
    x = reach1(T); calm = 1 - .38 * ease((T - 1.5) / .8) - .24 * ease((T - tW - .1) / .6); roads(c, T, x, .92 * calm, t0=tW); T > .9 and huts(c, T, x, .85 - .25 * ease((T - tW) / .6)); 1.2 < T < tFoot + .1 and cars(c, T, .9 * ease((T - 1.2) / .5) * (1 - ease((T - tFoot + .35) / .4)))
    ci = lead_angle(T); f, l, hf, hl, nod = compass1(T); p, w, sz = hero(T)
    if HT[0] < T < tW + .5:                                                # searching for the word, searching for the line
        z = np.arange(HT[0], min(T, tFree), 1 / 72); r = RR + .045 * np.sin(1.9 * z) + .02 * np.sin(5.1 * z); q = np.c_[r * np.cos(np.interp(z, HT, HA)), r * np.sin(np.interp(z, HT, HA))] + C1; g = 1 - ease((T - tClean - .5) / .6)
        if len(q) > 2 and g > 0: k, _ = W.px(c, q); C = lw.caps(k, 4., .42 * g); c._do(lambda im: lw.paint(im, C, c.K, WH))
    e2 = ease((T - (SEG[3] - .1)) / .9)                                     # near the fish the line of the reach steps back
    if T > tClean: circle(c, T, PH0, ci, 18, mix(CARD, WH, 1 - .78 * e2))
    for a, b, s in ((tR1, tW - .15, 1), (tD, tR2 + .06, -1)):               # radius ... diameter ... radius
        g = ease((T - a) / .17) * (1 - ease((T - b) / .2))
        if g > .01: k = W.px(c, [C1, C1 + s * g * (pol(ci) - C1)])[0]; c.pen(k, WH, 13, seed=611 + s)
    eye = p + A_((.80, .45)); g = ease((T - 3.2) / .4) * (1 - ease((T - tWhat - .02) / .22) * (1 - ease((T - tR1 + .05) / .25))) * (1 - ease((T - tW + .1) / .3)); v = (l - eye) / (np.hypot(*(l - eye)) + 1e-6); hs = (0., 0.) if T > 2.4 else tuple(A_((.9, -.25)) * bell((T - 1.35) / 1.0)); look = tuple(v * g * 1.05 + hs)
    lid = .62 * ease((T - tFi - .42) / .16) + .5 * ease((T - tWhat - .12) / .15) * (1 - ease((T - tR1 + .05) / .2)); gasp = (.5 + .5 * sn(T * 5.6)) * (1 - w) * (1 if T < tW else 0); bl = max(bell((T - .18) / .22) if T < .5 else 0, bell((T - 4.45) / .18), bell((T - tW - .85) / .2), bell((T - tFi - .95) / .2))
    def one():
        with W.relief(c, dark=.6) as R: fish(R, p, sz, 1, T, look, lid, bl, -.25 + .5 * bell((T - tW - .3) / .9), gasp if T < tFi else 0., .16 + .5 * w - .2 * ease((T - tFi) / .4), tilt=.05 * sn(T * 1.9) * (1 - w) + .10 * bell((T - tW - .05) / .7), h=.22 + .1 * w)
    def side(o, s, t0, sd, lb):
        """the others come swimming in from the open sea, stop, and look at us too"""
        g = 1 - (1 - cl((T - t0) / .98)) ** 2.3; v = (1 - cl((T - t0) / .98)) ** 1.4
        if g > .001:
            with W.relief(c, dark=.6) as R: fish(R, A_(o) + A_(((g - 1) * 4.6 + .05 * sn(T * 1.2 + sd), .05 * sn(T * 2. + sd))), s, 1, T * (1 + .0 * v) + sd, (.7 * v, 0.), .62 * ease((T - tFi - .42 - lb) / .16), bell((T - tFi - 1.02 - lb) / .18), -.25, 0., .30 + .9 * v, tilt=-.10 * bell((T - t0 - .60) / .6), h=.22, seed=330 + int(sd * 40))
    T > tIs0 and coast(c, ease((T - tIs0) / .34), lerp(1., .62, e2))
    if T < tW: one()
    sea(c, T, tW, a=.95, clear=[(p[0], p[1] - .5, 2.0, 1.9, 1 - ease((T - tW - .62) / .5))], between=[(p[1] - .72, one)] + ([(-1.95, lambda: side((-1.24, -1.30), 1.95, tFi - .98, 1., .10)), (-2.05, lambda: side((-3.86, -1.22), 1.95, tFi - .72, 2., .04))] if T > tFi - 1. else [])) if T >= tW else None
    with W.relief(c) as R: house(R, C1, a=1 - .5 * e2)
    if tFoot - .6 < T < tW + 1.1: compass(c, f, l, hf, hl, nod, w=15)
    tFoot <= T < tFoot + 1.3 and c.shock(at_(c, C1), T - tFoot, .45)
def at_(c, uv): q = W.px(c, [uv])[0][0]; return M.at(q[0], q[1])

# ================================================================ 3 and 4  the same circle seen from inside: a ceiling
TOPV = float(C1[1] + RR); REST = .965
POPS = [tOr - .06, tOr + .20, tOr + .44, tOr + .66]                        # four floors land on "organic", the roof knocks on "ceiling"
for t_ in POPS: PULSE.append(lambda T, t0=t_: dict(A=REACH, x=7.6 * (1 - (T - t0 + .62) / .62), band=.55, mask=M_NEAR, a=.95, bloom=.8) if t0 - .62 < T < t0 else None)       # customers become floors: light runs in along the roads
def push(x, s=1.):
    """one try, x seconds from the knock: it gathers itself, shoots up, is thrown back"""
    if x < -.46: return 0.
    if x < -.10: return -.085 * s * ease((x + .46) / .34)
    if x < 0: return lerp(-.085 * s, 1 - REST, cl((x + .10) / .10) ** 1.5)
    return (1 - REST) * math.exp(-16 * x) - .075 * s * math.exp(-6.5 * x) * math.sin(TAU * 2.6 * x) * (1 if x < 1.4 else 0)
def lid(x):
    """how high the lid is over its place, x seconds after boom, and how it tilts"""
    a, b = tAn + .03 - tBo, tAg - .10 - tBo
    if x <= 0 or x >= b: return 0., 0.
    up = 2.95 * (1 - math.exp(-6.5 * x)) + .10 * math.sin(4.2 * x) * cl(x * 2); f = cl((x - a) / (b - a)); return up * (1 - f ** 2.1), math.radians(15 * math.exp(-1.9 * x) * math.cos(5.5 * x) + 5 * math.sin(2.6 * x) * cl(x)) * (1 - f ** 2)
def dome(c, T, hits, off=0., tilt=0., a=1., w=18, cut=43., bend=0.):
    """the circle, with what has just hit it: a short shiver and a red no. off, tilt = the lid that has jumped off"""
    def line(a0, a1, n, sd, lift=0., ang=0.):
        s = np.radians(np.linspace(a0, a1, n)); arc = np.abs(s - pi / 2) * RR; r = np.full(n, RR)
        for th, g in hits:
            x = T - th
            if 0 <= x < 1.2: r = r + g * .075 * math.exp(-5. * x) * np.cos(TAU * (6.2 * x - arc / 7.)) * np.exp(-(arc / 2.6) ** 2)
        P = np.c_[r * np.cos(s), r * np.sin(s) - bend * np.exp(-(arc / 1.6) ** 2)]
        if lift or ang: q = P - (0, RR); P = np.c_[q[:, 0] * cs(ang) - q[:, 1] * sn(ang), q[:, 0] * sn(ang) + q[:, 1] * cs(ang) + RR + lift]
        P = P + C1; q = W.px(c, P)[0]; c.pen(q, mix(CARD, WH, a), w, 1, sd)
        for th, g in hits:
            x = T - th
            if 0 <= x < .95: k = arc < 2.3 * (1 - math.exp(-14 * x)) * (1 - ease((x - .35) / .6)) + .02; k.sum() > 4 and c.pen(q[k], RED, w * 1.12 * (1 - .5 * ease((x - .6) / .35)), 1, sd)
    if off > .01 or tilt: line(90 + cut, 450 - cut, 130, 600); line(90 - cut, 90 + cut, 44, 604, off, tilt)
    else: line(-90, 270, 170, 600)
def dust(c, T, hits, v0=TOPV, spread=1.3):
    """what comes off a stone wall when something hits it"""
    C = []
    for i, (th, g) in enumerate(hits):
        x = T - th
        if not 0 < x < 1.15: continue
        r = np.random.default_rng(40 + i); n = int(16 * g); u = r.normal(0, .36 * spread, n); y = -.25 * r.random(n) * x * 6 - 3.4 * x * x * (.6 + .8 * r.random(n)); u = u + u * x * .8; q, k = W.px(c, np.c_[u + C1[0], v0 + y - .05]); s = r.uniform(3.5, 9.5, n) * (k / 156.); C.append(np.c_[q, s / 2, q + (0, 4 + 10 * x), s / 2 * .6, r.uniform(.30, .75, n) * (1 - smooth((x - .30) / .45)), np.zeros(n)])
    if C: Q = np.concatenate(C); c._do(lambda im: lw.paint(im, Q, c.K, (205, 210, 212)))
def tower(R, T, n, sq, o=C1, col=WH, w=14., p=1., seed=400, lit=None, gable=1., h=.18): return house(R, o, n, 1., h, col, w, p, sq=sq, seed=seed, lit=lit, gable=gable)
def backdrop(c, T, sea_a=.45, road_a=.40, fishy=None):
    """the map behind the drawing, quieter"""
    glow = 0.
    for t0 in POPS:
        if t0 - .62 < T < t0: glow = glow + np.exp(-((REACH['pts'] - 7.6 * (1 - (T - t0 + .62) / .62)) / .8) ** 2) * REACHED
    keep = c.im.copy(); W.roads(c, REACH, 99., ROADS, a=np.minimum(1, (road_a * focus(T, *W.pts.T) + .9 * glow) * (1 - SEA_IN)), w=(4.5, 18.)); coast(c, 1, .30 + .5 * sea_a, 10, False); sea(c, T, -99., a=sea_a, between=fishy); quiet(c, keep)
def quiet(c, keep, y=1866, up=95, down=130, soft=120, k=.85):
    """what lies behind the caption steps back"""
    z = np.arange(c.im.shape[0], dtype=np.float32) / c.K - y; m = np.clip((z + up + soft) / soft, 0, 1) * np.clip((down + soft - z) / soft, 0, 1); j = np.nonzero(m > 0)[0]; m = (smooth(m) * k)[j, None, None].astype(np.float32); c.im[j] = (c.im[j] * (1 - m) + keep[j] * m).astype(np.uint8)
def watcher(c, T, look, a=.85, o=(-2.46, 2.75), s=1.85, lid_=.0, **k):
    def f():
        with W.relief(c, dark=.55) as R: fish(R, A_(o) + A_((.05 * sn(T * 1.2), .06 * sn(T * 2. + 1))), s, 1, T, look, lid_, bell(((T + 1.3) % 3.7 - .1) / .2), -.2, 0., .35, h=.22, a=a, w=12, **k)
    return [(o[1] - .55, f)]
@scene(tIs - .18, SEG[6])
def the_ceiling(c, T):
    hits = [(tCe + .03, 1.), (tBr + .05, 1.), (tQu + .06, .45), (tAg - .10, 1.15)]; off, tl = lid(T - tBo); n = 1. + sum(spring(T - t0, .58, 17.) for t0 in POPS); n = min(n, 5.) if T > tCe else n; sq = REST + sum(push(T - th, g) for th, g in hits[:3])
    if tJu < T < tBo: x = (T - tJu) / (tBo - tJu); sq = lerp(sq, .735, ease(x * 1.25)) + .006 * sn(T * 70) * x                                  # everything it has
    if T >= tBo:
        top = RR + off; free = 5. + 2.55 * spring(T - tBo, .5, 11.); n = min(free, max(5., (top - ROOF - .06) / FL)); y = T - (tAg - .10); sq = 1 + .10 * damp(T - tBo, 2.2, 4.5) * (1 - ease((T - tAn) / .4)) if y < 0 else REST - .13 * math.exp(-6 * y) * math.cos(TAU * 2.4 * y)
        if y < 0: sq = min(sq, (top - .02) / (n * FL + ROOF))
    look = (.75, np.clip(.25 + .75 * cl((n - 1) / 4) + .4 * off, -1, 1)); backdrop(c, T, fishy=watcher(c, T, look))
    dome(c, T, hits, off, tl); dust(c, T, hits); dust(c, T, [(tBo, 1.3)], spread=2.4)
    with W.relief(c) as R: tower(R, T, n, sq)
    0 <= T - tBo < 1.3 and c.shock(at_(c, (0, TOPV)), T - tBo, .8)
    y = T - (tAg - .10); 0 <= y < 1.2 and c.shock(at_(c, (0, TOPV)), y, .5)

# ================================================================ 5  three pushes: more people, more noise, more market
TOP10 = float(C1[1] + 2 * RR); HITS2 = [(tHm + .10, .95), (tAm + .10, .95)]
def mark10(c, T, t0, t1, col=WH, k=1., a=1.):
    """the height he wants to reach: first the line, on the word the number"""
    p = ease((T - t0) / .6)
    if p <= 0: return
    K = mix(CARD, col, a); y = TOP10 + .02
    for i in range(9): x = -2.55 + i * .60; g = cl(p * 9 - i); g > .05 and c.pen(W.px(c, [(x, y), (x + .36 * g, y)])[0], K, 13 * k, seed=640 + i)
    words(c, '10 MIL', (-2.72, y - .26), .64 * k, ease((T - t1) / .42), K, 'r', seed=650)
def label5(c, T, t0, v, sd, col=WH, k=1., out_=0.): words(c, '5 MIL', (1.16, v), .60 * k, ease((T - t0) / .42), col, 'l', seed=sd, p0=out_)
def crowd(R, T, t0, gone, sq, n=5):
    """a new face in every window"""
    for i in range(n):
        for j, x in enumerate((-.52, 0., .52)):
            if i == 0 and j == 1: continue
            g = spring((T - t0 - .034 * (i * 3 + j)) / .9, .55, 20.) * (1 - ease((T - gone - .02 * (n - i)) / .22))
            if g > .1: z = i * FL + .262; f = lambda P: (A_(P) * (1 / math.sqrt(sq), sq) + C1); R.fill(f(ring((x, z + .215 * g), .066, 0, 360, 18)), WH, cast=False); R.fill(f(np.r_[ring((x, z), .112, 0, 180, 18) * (1, 1) * 1.]) if g > .98 else f(ring((x, z), .112 * g, 0, 180, 18)), WH, cast=False)
def horn(R, T, t0, t1, sq):
    """the megaphone on the top floor and what comes out of it"""
    g = spring((T - t0) / .9, .55, 14.) * (1 - ease((T - t1) / .25))
    if g < .05: return
    o = C1 + A_((BW / 2, 4 * FL * sq + .38)); f = lambda P: np.c_[A_(P, float) * g * 1.15 + o, np.full(len(P), .3)]; b = [(-.10, .11), (.20, .11), (.78, .36), (.78, -.36), (.20, -.11), (-.10, -.11), (-.10, .11)]; R.fill(f(b)); R.line(f(b), 13, seed=690); R.line(f(ring((.78, 0), .36, -90, 90, 18) * (.35, 1) + (.507, 0)), 11, seed=691)
    for i in range(3): x = ((T - t0) * 2.6 + i / 3.) % 1.; R.line(f(ring((.55, 0), .62 + .85 * x, -31, 31, 18)), 11 * (1 - x) + 2, mix(CARD, WH, math.sin(pi * x)), seed=692 + i, cast=False)
@scene(end('today') + .04, end('right') + .70)
def three_pushes(c, T):
    sq = REST + sum(push(T - th, g) for th, g in HITS2); m = ease((T - tGe + .1) / .5); fishy = watcher(c, T, (.75, 1. - .4 * cl(T - tHm)), o=(-2.46, 2.75)) if T < tGe - .1 else []
    if T >= tGe - .1:                                                      # the only market that is left
        k = [(-2.24, 3.26, 1.85, 0.), (-1.74, 1.56, 1.28, .28), (-3.40, 1.70, 1.20, .46)]
        for i, (u, v, sz, dl) in enumerate(k):
            x = 1. if i == 0 else 1 - (1 - cl((T - tGe - dl) / .85)) ** 2.4; o0 = A_((-2.46, 2.75)) if i == 0 else A_((u - 5., v)); o = lerp(o0, A_((u, v)), ease((T - tGe + .1) / .7) if i == 0 else x); q = ease((T - tMa - .10 * i - .1) / .22)
            fishy += [z for z in watcher(c, T + i, (.8 * (1 - q), .35 * (1 - q)), 1., tuple(o), sz, .62 * ease((T - tRi + .12 - .05 * i) / .16), seed=330 + 40 * i)]
    backdrop(c, T, sea_a=.45 + .3 * m, fishy=fishy); dome(c, T, HITS2); dust(c, T, HITS2)
    with W.relief(c) as R: tower(R, T, 5, sq); T < tHm + .7 and crowd(R, T, tHi, tHm + .30, sq); tAd - .05 < T < tAm + 1. and horn(R, T, tAd - .04, tAm + .52, sq)
    label5(c, T, tYP + .2, 1.62, 655) if T < tGe + 1 else None; mark10(c, T, t10 - .85, t10 - .06, a=1 - .5 * m)
# ================================================================ 6  another five on top
LAND = tAn5 + .24
@scene(SEG[8], SEG[10])
def five_and_five(c, T):
    x = T - LAND; fall = 8.4 * (1 - (1 - cl(-x / .60)) ** 1.8) if x < 0 else 0.; b = .13 * math.exp(-5 * x) * math.sin(TAU * 1.9 * x) * 1.6 if x > 0 else 0.; b = max(b, -.05); sq2 = 1.05 if x < 0 else 1 - .17 * math.exp(-7 * x) * math.cos(TAU * 2.3 * x); g = ease((T - tMi - .04) / .45); hit5 = bell((T - tF5 - .16) / .5); hit10 = bell((T - tTen + .05) / .6)
    lit1 = lambda i, j: .55 * hit5 + .9 * cl(g * 11 - i); lit2 = lambda i, j: .9 * cl(g * 11 - 5 - i); col = mix(WH, GRN, g); backdrop(c, T, sea_a=.28, road_a=.26, fishy=watcher(c, T, (.75, .5 + .5 * cl((T - LAND + .5) * 3)), .6, lid_=0.))
    dome(c, T, [], a=.92, bend=b); gp = ease((T - tTen + .12) / .85) * (1 - ease((x + .05) / .15))
    if gp > .01:                                                           # what is missing up to ten: exactly five floors
        o0 = A_((0., TOPV + .05)); B = even(A_([(-BW / 2, 0), (-BW / 2, 5 * FL), (0, 5 * FL + ROOF), (BW / 2, 5 * FL), (BW / 2, 0)]) + o0, 60); q = W.px(c, B)[0]; n = 27; o0 = lambda u: A_([np.interp(u * 59, np.arange(60), q[:, m]) for m in (0, 1)])
        for i in range(n): u = (i + .25) / n; u < gp and c.pen(A_([o0(u), o0(u + .25 / n), o0(u + .5 / n)]), mix(CARD, WH, .50 + .40 * hit10), 10, 1, 660 + i, 0., .1)
    with W.relief(c) as R: tower(R, T, 5, REST - .06 * (math.exp(-7 * x) * math.cos(TAU * 2.6 * x) if x > 0 else 0.), col=col, lit=lit1)
    if x > -.61:
        with W.relief(c) as R: tower(R, T, 5, sq2, o=(0., TOPV + .03 + fall - b), col=col, lit=lit2, seed=1400)
    label5(c, T, -9, 1.62, 655, mix(WH, GRN, g), 1 + .12 * hit5); label5(c, T, LAND + .26, TOPV + .42, 1655, mix(WH, GRN, g)); mark10(c, T, -9, -9, mix(WH, GRN, g), 1 + .10 * hit10)
    if T > tMi + .22: P = [(2.75, TOP10 + .02), (3.1, TOP10 - .36), (3.9, TOP10 + .62)]; c.pen(W.px(c, P)[0], GRN, 24, ease((T - tMi - .22) / .3), seed=670)
    dust(c, T, [(LAND, .9)], v0=TOPV, spread=2.0); 0 <= x < 1.2 and c.shock(at_(c, (0, TOPV)), x, .6)
# ================================================================ 7  two steps along the wall
MID = (C1 + C2) / 2; ROAD = np.concatenate([W.route((.70, 1.1), (4.72, 1.1), box=(-.2, -.9, 5.2, 2.1)), W.route((4.72, 1.1), (8.62, 1.1), box=(4.4, 1.04, 9.5, 3.7))[1:]]); ROAD = even(ROAD, 400); T1, T2 = tK25 + .04, tK50 + .06; tHit = tKi + .05
T0 = tL25 + .22
def compass2(T):
    """it comes down on his clinic, opened exactly as wide as his reach, and walks: one step is 25, two steps 50"""
    e0, e1, e2 = cl((T - T0 + .50) / .50) ** 2.2, ease((T - T0 + .02) / (T1 - T0 + .02)), ease((T - T2 + .95) / .95); a = math.radians(lerp(66, 0, e1)); f, l = C1 + (1 - e0) * A_((1.2, 9.5)), None; l = f + pol(a) - C1; hf, hl = 1.6 * (1 - e0), 1.6 * (1 - e0) + (.75 * (1 - cl((e1 - .72) / .28) ** 2) if e1 < 1 else 0.)
    if e2 > 0: b = math.radians(lerp(180, 0, e2)); f = pol(b, RR, MID); hf = 1.1 * bell(e2)
    return f, l, hf, hl, .25 * damp(T - T0, 3.2, 7.) + .22 * damp(T - T1, 3.2, 7.) - .22 * damp(T - T2, 3.2, 7.)
def travel(c, p, col=WH, w=17, p0=0., seed=680): q = W.px(c, ROAD)[0]; c.pen(q, col, w, p, seed, p0, .3)
def bead(c, p, col, r=26):
    """the light at the head of the line"""
    q, k = W.px(c, [ROAD[int(cl(p) * (len(ROAD) - 1))]]); C = np.array([[*q[0], r, *q[0], r, .95, 4.], [*q[0], r * 2.6, *q[0], r * 2.6, .28, r * 3.]]); c._do(lambda im: lw.paint(im, C, c.K, col))
def kingpin(T): return spring((T - tTo - .30) / 1.15, .62, 9.)
def crown_at(T):
    """on his head; knocked off; over the whole wall; into the sea"""
    x = (T - tHit) / 1.12; o = A_((C2[0], C2[1] + RR - .02)); q = A_((-2.55, -.3)); return (o if x < 0 else A_((lerp(o[0], q[0], x), lerp(o[1], q[1], x) + 4 * 3.4 * x * (1 - x)))), x
def next_town(c, T, big=True):
    g = kingpin(T); n = 5 * min(1.08, g); y = T - tHit; bought = ease(y / .35); col = mix(WH, GRN, bought); sq = 1. if y < 0 else 1 - .22 * math.exp(-6 * y) * math.cos(TAU * 2.5 * y); o, x = crown_at(T)
    if n > .25:
        with W.relief(c) as R:
            tower(R, T, max(.3, n), sq, o=C2, col=col, lit=lambda i, j: .85 * bought, seed=2400, gable=min(1, n))
            if x < 0 and T > tTo + .75: crown_(R, (C2[0], C2[1] + n * FL + ROOF - .04), 1.05 * spring((T - tTo - .75) / 1.1, .55, 12.), h=.25, w=14)
    if 0 <= x < 1.0:
        with W.relief(c, dark=.45) as R: crown_(R, o, 1.05, h=.25 + 1.6 * bell(x), w=14, tilt=x * 11.)
    if 1.0 <= x < 1.55: z = (x - 1.) / .55; q, k = W.px(c, [(-2.55 + u, -.30 + 1.5 * v * z * (1.55 - z) * (1.9 - abs(u) * 1.2)) for u in (-.55, -.25, .05, .32, .6) for v in (.55, .9)]); C = np.c_[q, np.full(10, 9.), q + (0, 14), np.full(10, 6.), np.full(10, 1 - z), np.zeros(10)]; c._do(lambda im: lw.paint(im, C, c.K, WH)); c.pen(W.px(c, ring((-2.55, -.42), .35 + 1.1 * z, 0, 360, 40) * (1, .28) + (0, -.42 * .72))[0], mix(CARD, WH, 1 - z), 12, seed=2470)
TOFF = SEG[10] + .92                                                        # the upper five floors go home: that is where we have to look
def goes_home(c, T):
    """the other five floors gather themselves, jump off the lid and fly along the wall to where they really stand"""
    x = T - TOFF; e = cl(x / .85); g = 1 - ease((x + .1) / .5); col = mix(WH, GRN, g); q = ease((x + .30) / .28) * (1 - ease(x / .10)); o = A_((13. * e ** 1.35, TOPV + .03 + 4 * .9 * e * (1 - e) - 6.0 * e * e))
    if e < 1:
        with W.relief(c) as R: tower(R, T, 5, 1 - .16 * q + .10 * bell(x / .4), o=o, col=col, lit=lambda i, j: .9 * g, seed=1400, h=.18 + 1.4 * bell(e))
    p = ease((x + .12) / .3); label5(c, T, -9, 1.62, 655, col, 1, p); label5(c, T, -9, TOPV + .42, 1655, col, 1, p)
    if p < 1: a = 1 - p; mark10(c, T, -9, -9, mix(CARD, GRN, a), 1); c.pen(W.px(c, [(2.75, TOP10 + .02), (3.1, TOP10 - .36), (3.9, TOP10 + .62)])[0], GRN, 24, 1, 670, p)
    return g
@scene(SEG[10], SEG[12])
def two_steps(c, T):
    keep = c.im.copy(); w0 = 3. + 11 * max(0., T - TOFF - .1) ** 1.25; v = (1 - SEA_IN) * .60 * focus(T, *W.pts.T); old = 1 - ease((T - TOFF) / .5); W.roads(c, REACH, 99., ROADS, a=.40 * old * v, w=(4.5, 18.)) if old > .01 else None
    W.roads(c, REACH, w0, ROADS, a=v, w=(4.5, 18.)); huts(c, T, w0, .85, (None, tSu - .10, tTo + .10)); coast(c, 1, .62, 12, False); lk = (.95, .1 + .5 * bell((T - T1 + .5) / 1.2)) if T < tHit else (float(.5 - 1.0 * cl((T - tHit) / 1.)), float(.9 - 1.5 * cl((T - tHit - .45) / .6)))
    dn = ease((T - SEG[10] - 1.25) / 1.15); sea(c, T, -99., a=lerp(.28, .75, 1 - old), between=watcher(c, T, lk, lerp(.6, .95, dn), tuple(lerp(A_((-2.46, 2.75)), A_((-2.55, .55)), dn)), lerp(1.85, 2.3, dn))); quiet(c, keep); circle(c, T, 0, TAU, 17); g = 0.
    p = ease((T - tDo) / (tSu - tDo + .15)) * .5 + ease((T - tTo + .12) / .62) * .5; pay = ease((T - tBuy) / (tHit - tBuy)) if T > tBuy else 0.
    p > 0 and travel(c, p); 0 < p < 1 and bead(c, p, WH)
    if pay > 0: travel(c, pay, GRN, 21); pay < 1 and bead(c, pay, GRN, 32)
    if T < TOFF + .9: g = goes_home(c, T)
    with W.relief(c) as R: tower(R, T, 5, REST - .10 * bell((T - TOFF - .02) / .35), col=mix(WH, GRN, g), lit=lambda i, j: .9 * g)
    next_town(c, T); up = ease((T - tDo - .1) / .8)
    if T0 - .5 < T and up < 1: f, l, hf, hl, nod = compass2(T); compass(c, f + up * A_((1., 9.)), l + up * A_((2., 9.)), hf + 2 * up, hl + 2 * up, nod, w=13.5)
    0 <= T - T0 < 1.2 and c.shock(at_(c, C1), T - T0, .3)
    for s, t0, u, al, sd in (('25 KM', T1, 4.98, 'l', 710), ('50 KM', T2, 9.3, 'c', 720)):
        g = ease((T - t0 - .03) / .36); e = ease((T - (tDo + .30 if al == 'c' else T2 - .42)) / .34)
        if g > 0 and e < 1: words(c, s, (u, C1[1] - 1.15), .92, g, WH, al, e, sd, 1.1)
        x = T - t0; 0 < x < .5 and c.pen(W.px(c, ring((4.65 if al == 'l' else 9.3, C1[1]), .16 + 1.0 * out(x / .5), 0, 360, 40))[0], mix(CARD, WH, 1 - x / .5), 12, seed=sd + 5)
# ================================================================ 8  the second circle
tC0, tC1 = tO2 + .10, tMl + .06
@scene(tI2 - .12, END + 1)
def second_circle(c, T):
    stone = c.im.copy(); w = WAKE(T); e = ease((T - tYo - .20) / .8); u = 1 - (1 - cl((T - tYo - .12) / .95)) ** 2.6; o = lerp(F0 + A_((-5.6, .25)), F0, u) + (0., .05 * sn(T * 2.) * (1 - w)); lid_ = .60 * ease((T - tYo - .92) / .14) * (1 - ease((T - END + .16) / .12)); g = ease((T - tYo + .02) / .3); lit = lambda i, j: .85 * g
    def king():
        with W.relief(c, dark=.6) as R: fish(R, o, 2.7, 1, T, (.8 * (1 - ease((T - tYo - .66) / .2)), 0.), lid_, bell((T - END + .26) / .2), -.1, 0., .35 + .6 * (1 - u), h=.22, crown=1.)
    W.roads(c, REACH, 99., ROADS, a=.55 * (1 - SEA_IN) * focus(T, *W.pts.T), w=(4.5, 18.)); huts(c, T, 99., .85, (-9., -9., -9.)); coast(c, 1, .62, 12, False); sea(c, T, -99., a=.8, between=[(o[1] - .72, king)] if T > tYo - .1 else []); quiet(c, stone, k=.85 * (1 - e))
    k = 1 - .72 * e; f = seg(T, tC0, tC1 - tC0); f = smooth(f) * .35 + f * .65; a1 = pi - TAU * f; travel(c, 1, GRN, 19); circle(c, T, 0, TAU, 17, mix(CARD, mix(WH, GRN, g), k)); pay = ease((T - tC1 - .06) / 1.0)
    if f > 0: q = W.px(c, ring(C2, RR, 180, 180 - 360 * f, max(8, int(150 * f))))[0]; c.pen(q, mix(CARD, GRN, k), 19, 1, 602)
    if 0 < pay < 1: bead(c, 1 - pay, GRN, 34)
    b = T - tYo + .02; sq = REST if b < 0 else REST + .085 * damp(b, 2.4, 5.)              # "your company": the money is home
    with W.relief(c) as R: tower(R, T, 5, sq, col=mix(WH, GRN, g), lit=lit)
    with W.relief(c) as R: tower(R, T, 5, 1., o=C2, col=GRN, lit=lambda i, j: .85, seed=2400)
    y = ease((T - tC1 - .10) / .7)
    if y < 1: compass(c, C2 + y * A_((1., 9.)), C2 + (pol(a1) - C1) * (1 - .6 * y) + y * A_((1.5, 9.)), 2 * y, 2.4 * y, 0., w=12)
    x = T - tC1
    if 0 < x < .6: c.pen(W.px(c, ring((C1[0] + RR, C1[1]), .15 + 1.3 * out(x / .6), 0, 360, 40))[0], mix(CARD, GRN, 1 - x / .6), 14, seed=606)
    if w > 0:                                                              # and it is a wall again, as in the first frame; only the crown has stayed
        dream, c.im = c.im, stone; W.roads(c, REACH, lerp(11., reach1(0), w ** .7), ROADS, a=.92, w=(4.5, 18.)); king()
        with W.relief(c) as R: house(R, C1)
        dream[:] = cv2.addWeighted(dream, 1 - float(w), c.im, float(w), 0); c.im = dream
