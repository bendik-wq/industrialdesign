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
S_ = A_((1., -1.)); F0 = A_((-2.6, -.95)); V_FISH0 = (F0, (1080, 960), 335.); V_MAP = (C1, (1080, 1000), 156.); V_FISH = ((-2.6, -.30), (1080, 985), 385.); V_TOWER = (C1, (1080, 1735), 156.); V_ALL = ((4.65, 1.2), (1080, 1230), 112.)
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
tFor, tHalf, tWhat, tR1, tD, tR2, tW, tWe, tFi = at('For one'), at('half'), at('what do you'), at('radius'), at('diameter'), at('radius', 1), at('water'), at('We can\'t'), at('fish'); tIs, tOr, tCe, tBr, tQu, tJu, tBo, tTa, tAn, tAg = at('is going'), at('organic'), at('ceiling'), at('break'), at('quickly'), at("can't just"), at('boom'), at('take off'), at('and build'), end('again')
t5, tYP, t10, tHi, tHm, tAd, tAm, tGe, tMa, tRi, tYG = at('five mil'), at("You're probably"), at('10 mil'), at('hiring'), at('more', 0, at('hiring')), at('advertising'), at('more', 0, at('advertising')), at('getting more'), at('market', 0, at('getting more')), at('right'), at("You're going"); tMu, tTen, tF5, tAn5, tMi = at("It's much"), at('10 million'), at('the five'), at('another five'), at('miller'); tCi, tNow, tL25, t25, tK25, tL50, t50, tK50, tDo, tSu, tTo, tBuy, tKi, tTh = at("you're in a city"), at('now'), at('Look'), at('25'), at('kilometers'), at('look', 1), at('50'), at('kilometers', 1), at('down to'), at('suburb'), at('to the next', 1), at('buy out'), at('kingpin'), at('there', 0, at('kingpin')); tI1, tI2, tO2, tAdd, tMl, tYo, tCo = at('It takes'), at('it takes', 1), at('one', 0, at('it takes', 1)), at('add'), at('millions'), at('your', 0, at('millions')), at('company')
wall(-9, V_FISH0); wall(-.28, V_MAP, 1.95); wall(tW + .60, V_FISH, .95); both(SEG[4], S0, .5, V_MAP, 0, 0.); both(tIs + .02, 1., .5, V_TOWER, 1.25, 1.); both(SEG[6], S0, .5, V_TOWER, 0, 0.); both(end('today') + .22, 1., .5, V_TOWER, 1.0, 1.); both(end('right') + .02, S0, .5, V_TOWER, .7, 0.); both(SEG[8], 1., .5, V_TOWER, 0, 1.)
wall(SEG[10], V_MAP, 0.); wall(tL25 - .25, V_ALL, 3.4); both(SEG[12], S0, .5, V_ALL, 0, 0.); both(tI2 - .12, 1., .5, V_ALL, 1.0, 1.); wall(end('company') - .35, V_FISH0, 1.1)
cam(0, 1., .64, 0); cam(SEG[3], 1., .5, 0); CAPY.append((0, 999, 1866))

# ================================================================ the map: shore, roads, houses, little cars, water
SHORE = even(W.route((-.55, 8.6), (-.95, -3.36), box=(-1.7, -3.41, -.25, 8.8), via=((-.8, 1.25),)), 160); _o = np.argsort(SHORE[:, 1]); shore = lambda v: np.interp(v, SHORE[_o, 1], SHORE[_o, 0])
REACH = W.spread(tuple(C1)); ROADS = W.pick(.19, .3, inside=lambda p: p[:, 1] > -3.38); SEA = W.pts[:, 0] < shore(W.pts[:, 1]) - .05; RAD = np.hypot(*(W.pts - C1).T)
_h, _w = W._tex(2)[2].shape; _u, _v = W.u0 + (np.arange(_w) + .5) * 2 / lw.PPU, W.v1 - (np.arange(_h) + .5) * 2 / lw.PPU; M_SEA = np.uint8((_u[None] < shore(_v)[:, None] - .06) * 255); M_LAND = 255 - M_SEA
_r = np.random.default_rng(3)
def towns():
    """small houses at real crossings on the land side, never two too close"""
    N = W.d['nodes']; deg = np.bincount(W.d['ends'][W.d['power'] > .2].ravel(), minlength=len(N)); q = N[(deg >= 3) & (N[:, 1] > -2.9) & (N[:, 1] < 7.4) & (N[:, 0] > .9) & (N[:, 0] < 14)]; q = q[_r.permutation(len(q))]; o = []
    for p in q:
        if np.hypot(*(p - C1)) > 1.7 and np.hypot(*(p - C2)) > 1.5 and all(np.hypot(*(p - z)) > 1.55 for z in o): o.append(p)
    return A_(o)
TOWN = towns(); TOWN_D = W.at(REACH, TOWN)
CARS = [W.route(tuple(np.round(p, 2)), (float(C1[0] + .55), float(C1[1] - .02)), box=(-.55, -3.4, 7.2, 7.6)) for p in TOWN[np.argsort(np.hypot(*(TOWN - C1).T))][3:15]]; CAR_L = [np.hypot(*np.diff(q, axis=0).T).sum() for q in CARS]
ROW_V = []; _z = C1[1] + 4.15
while _z > C1[1] - 4.35: ROW_V.append(_z); _z -= .40 + .40 * cl((C1[1] + 4.15 - _z) / 8.4)
ROW_V = A_(ROW_V); DEPTH = np.clip((C1[1] + 4.2 - ROW_V) / 8.4, 0, 1); NR = 90
def _ends(v): e = math.sqrt(max(.2, RR ** 2 - (v - C1[1]) ** 2)); return -e + .16, float(shore(v)) - .13
ROWS = []                                                                  # every line of the water starts as a real way through the veins at its height
for v in ROW_V:
    a, b = _ends(v)
    if b - a > .5: ROWS.append((v, even(W.route((round(a, 2), round(float(v), 2)), (round(b, 2), round(float(v), 2)), box=(a - .25, v - 1.0, b + .25, v + 1.0)), NR)))
def wave(u, t, v, z, j): """height of the water line: sharp crests, flat troughs"""; f = TAU * u / (1.25 + .75 * z) - 2.3 * t + j * 2.1; return v + (.085 + .085 * z) * (np.sin(f) - .30 * np.cos(2 * f)) + .03 * np.sin(TAU * u / 5.2 + .7 * t + j)
def flood(d, T, t0): """how far a place d units from the shore has turned into water"""; return np.clip((T - t0 - np.asarray(d) / 15.) / .55, 0, 1)
def sea(c, T, t0, a=1., out_=.32, between=None):
    """the water: every line lets go of the stone (its shadow comes off it), swings and lies down as a wave. between = [(height, draw)]: fish that swim behind the line below them"""
    things = sorted(between or [], key=lambda z: -z[0]); C = []; S = []
    def flush():
        nonlocal C, S
        if S: q = np.concatenate(S); c._do(lambda im, q=q: _shade(im, q, c.K))
        if C: q = np.concatenate(C); c._do(lambda im, q=q: lw.paint(im, q, c.K, WH, a))
        C, S = [], []
    for j, (v, R0) in enumerate(ROWS):
        while things and things[0][0] > v - .02: flush(); things.pop(0)[1]()
        z = DEPTH[j]; u = R0[:, 0]; d = np.maximum(0, shore(v) - u); p = flood(d, T, t0)
        if p.max() <= 0: continue
        e = p ** 3 * (p * (p * 6 - 15) + 10); a0, b0 = _ends(v); s = np.linspace(0, 1, NR); X = np.c_[a0 + (b0 - a0) * s, wave(a0 + (b0 - a0) * s, T, v, z, j)]; g = 16 * p * p * (1 - p) ** 2; Q = R0 * (1 - e[:, None]) + X * e[:, None]; Q[:, 1] += g * .30 * np.sin(TAU * (s * 3.1 - 1.7 * p) + j); h = g * .75
        q, k = W.px(c, np.c_[Q, h]); w = (8. + 8. * z) * (k / 156.) ** .6 * (1 - e * .60 * (1 - smooth(.70 + .75 * np.sin(1.15 * u + 1.9 * j - .55 * T)))); C.append(lw.caps(q, w / 2, smooth(p * 5) * (.72 + .28 * z)))
        if h.max() > .03: lu, lv, lh = W.lamp; Y = Q + (Q - (lu, lv)) * (h / (lh - h))[:, None]; qs, _ = W.px(c, Y); S.append(lw.caps(qs, w / 2 + 2, smooth(h * 6) * .75, 10 + 26 * h))
        if out_ > 0 and p[0] > 0:                                          # the sea goes on outside the circle, quietly
            n = 40; uo = np.linspace(-8.2, a0 - .3, n); po = flood(np.maximum(0, shore(v) - uo), T, t0); qo, k = W.px(c, np.c_[uo, wave(uo, T, v, z, j)]); C.append(lw.caps(qo, (4.5 + 5 * z) * (k / 156.) ** .6 * smooth(.35 + .9 * np.sin(1.3 * uo + 2.3 * j - .5 * T)) / 2, out_ * po))
    while things: flush(); things.pop(0)[1]()
    flush()
def _shade(im, q, K): z = 2 if K > .2 else 1; m = np.zeros((im.shape[0] // z, im.shape[1] // z), np.float32); lw._caps(m, np.ascontiguousarray(q), len(q), K / z); m = 1 - .6 * (cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR) if z > 1 else m)[..., None]; im[:] = (im * m + .5).astype(np.uint8)
def roads(c, T, x, a=.5, t0=None, land=1., far=1., red=None):
    """the pen on the veins. t0 = when the water came (its half has no roads any more), far = how bright outside the reach"""
    v = np.where(SEA, 1. if t0 is None else 1 - smooth(flood(np.maximum(0, shore(W.pts[:, 1]) - W.pts[:, 0]), T, t0) * 4), land) * np.where(RAD > RR, far, 1.); W.roads(c, REACH, x, ROADS, a=a * v, w=(4.5, 18.))
def cars(c, T, a=1., x=99.):
    """people on their way to the clinic"""
    C = []
    for j, (q, l) in enumerate(zip(CARS, CAR_L)):
        for m in range(max(1, int(l / 2.6))):
            s = ((T * 1.05 + j * 1.37 + m * 2.6) % (l + .6)) / l
            if s >= 1 or s * l < .15: continue
            i = s * (len(q) - 1); k = int(i); p = q[k] + (q[min(k + 1, len(q) - 1)] - q[k]) * (i - k); k2 = min(len(q) - 1, k + 2); d = q[k2] - q[max(0, k - 1)]; d = d / (np.hypot(*d) + 1e-6) * .055; f = min(1, s * l * 2, (1 - s) * l * 2.5); C.append((p - d, p + d, f))
    if C: q0, _ = W.px(c, A_([z[0] for z in C])); q1, k = W.px(c, A_([z[1] for z in C])); r = 7.5 * (k / 156) ** .7; Q = np.c_[q0, r, q1, r, [z[2] for z in C], np.zeros(len(C))]; c._do(lambda im: (lw.paint(im, Q + np.array((0, 0, 7, 0, 0, 7, 0, 0.)), c.K, (10, 8, 7), .8 * a), lw.paint(im, Q, c.K, WH, a)))
HUT = [[(-.17, 0), (-.17, .20), (0, .36), (.17, .20), (.17, 0), (-.17, 0)]]
def huts(c, T, x, a=.8, far=.6, big=1.):
    """the town: it stands up where the light has passed"""
    for j, (p, d) in enumerate(zip(TOWN, TOWN_D)):
        g = spring((x - d - 1.2) / 5., .55, 9.)
        if g < .05: continue
        q, k = W.px(c, A_(HUT[0]) * (g * .5 + .5, g) * 1.05 * big + p); f = a * (1. if np.hypot(*(p - C1)) < RR or np.hypot(*(p - C2)) < RR else far); c.fill(q, CARD, min(1, f + .3)); c.pen(q, mix(CARD, WH, f), 7.5 * (k[0] / 156) ** .6, 1, 700 + j)
# ================================================================ light
def reach1(T): return 2.4 + 3.2 * (max(0., T) * 2.3) ** 1.6                      # how far the light has run: a little already in the first frame, the whole wall after a second and a half
PULSE = []                                                                 # extra light: fn(T) -> dict for W.light runs, or None
def light(T):
    on = wallcam(T)['on']
    if on <= 0: return None
    x = reach1(T) if T < 9 else 99.; wet = flood(4., T, tW - .02) if T < SEG[4] else 1.; d = dict(day=0., amb=.62, dark=.12, pools=[(0., 1.2, 5., .30)], runs=[dict(A=REACH, x=x, mask=M_LAND, keep=.22, head=1., tail=3.), dict(A=REACH, x=x, mask=M_SEA, keep=.22, head=1., tail=3., a=1 - .9 * float(wet))])
    if T < 2.6: d.update(day=1. - ease((T - 1.7) / .8), front=(REACH, x), sun=.92)
    if wet > 0: d['bare'] = [dict(mask=M_SEA, a=.92 * float(ease(wet)))]
    if on < 1: d.update(day=1 - ease(on * 1.25 - .1))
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
    """where the first fish is and how it feels: on dry stone it gasps and watches the pencil go by, then the water comes"""
    w = float(flood(3., T, tW)); u = ease((T - tW - .15) / 1.1); p = F0 + u * A_((-.05, 1.50)) + w * A_((.05 * sn(T * 1.3), .07 * sn(T * 2.1 + 1))); return p, w
def circle(c, T, a0, a1, w=17, col=WH, o=C1, seed=600, p=1.): q = W.px(c, ring(o, RR, math.degrees(a0), math.degrees(a1), 140))[0]; c.pen(q, col, w, p, seed)
@scene(0, SEG[4])
def the_reach(c, T):
    x = reach1(T); calm = 1 - .45 * ease((T - 1.5) / .8) - .18 * ease((T - tW - .2) / .6); roads(c, T, x, .92 * calm, t0=tW, far=1 - .45 * ease((T - 2.) / .8)); T > .9 and huts(c, T, x, .85); T > 1.7 and cars(c, T, .9 * ease((T - 1.7) / .5) * (1 - .6 * ease((T - tW - .3) / .5)))
    ci = lead_angle(T); f, l, hf, hl, nod = compass1(T); p, w = hero(T)
    if HT[0] < T < tW + .5:                                                # searching for the word, searching for the line
        z = np.arange(HT[0], min(T, tFree), 1 / 72); r = RR + .045 * np.sin(1.9 * z) + .02 * np.sin(5.1 * z); q = np.c_[r * np.cos(np.interp(z, HT, HA)), r * np.sin(np.interp(z, HT, HA))] + C1; g = 1 - ease((T - tClean - .5) / .6)
        if len(q) > 2 and g > 0: k, _ = W.px(c, q); C = lw.caps(k, 4., .42 * g); c._do(lambda im: lw.paint(im, C, c.K, WH))
    e2 = ease((T - (SEG[3] - .1)) / .9)                                     # near the fish the line of the reach steps back
    if T > tClean: circle(c, T, PH0, ci, 18, mix(CARD, WH, 1 - .55 * e2))
    for a, b, s in ((tR1, tW - .15, 1), (tD, tR2 + .06, -1)):               # radius ... diameter ... radius
        g = ease((T - a) / .17) * (1 - ease((T - b) / .2))
        if g > .01: k = W.px(c, [C1, C1 + s * g * (pol(ci) - C1)])[0]; c.pen(k, WH, 13, seed=611 + s)
    eye = p + A_((.80, .45)); g = ease((T - 3.2) / .4) * (1 - ease((T - tWhat - .02) / .22) * (1 - ease((T - tR1 + .05) / .25))) * (1 - ease((T - tW + .1) / .3)); v = (l - eye) / (np.hypot(*(l - eye)) + 1e-6); hs = (0., 0.) if T > 2.4 else tuple(A_((.9, -.25)) * bell((T - 1.35) / 1.0)); look = tuple(v * g * 1.05 + hs)
    lid = .62 * ease((T - tFi - .42) / .16) + .5 * ease((T - tWhat - .12) / .15) * (1 - ease((T - tR1 + .05) / .2)); gasp = (.5 + .5 * sn(T * 5.6)) * (1 - w) * (1 if T < tW else 0); bl = max(bell((T - .18) / .22) if T < .5 else 0, bell((T - 4.45) / .18), bell((T - tW - .85) / .2), bell((T - tFi - .95) / .2))
    def one():
        with W.relief(c, dark=.6) as R: fish(R, p, 2.7, 1, T, look, lid, bl, -.25 + .5 * bell((T - tW - .3) / .9), gasp if T < tFi else 0., .16 + .5 * w - .2 * ease((T - tFi) / .4), tilt=.05 * sn(T * 1.9) * (1 - w) + .10 * bell((T - tW - .05) / .7), h=.22 + .1 * w)
    def side(o, s, t0, sd, lb):
        """the others come swimming in from the open sea, stop, and look at us too"""
        g = 1 - (1 - cl((T - t0) / .72)) ** 2.6; v = (1 - cl((T - t0) / .72)) ** 1.6
        if g > .001:
            with W.relief(c, dark=.6) as R: fish(R, A_(o) + A_(((g - 1) * 4.6 + .05 * sn(T * 1.2 + sd), .05 * sn(T * 2. + sd))), s, 1, T * (1 + .0 * v) + sd, (.7 * v, 0.), .62 * ease((T - tFi - .42 - lb) / .16), bell((T - tFi - 1.02 - lb) / .18), -.25, 0., .30 + .9 * v, tilt=-.10 * bell((T - t0 - .45) / .6), h=.22, seed=330 + int(sd * 40))
    if T < tW: one()
    sea(c, T, tW, a=.95, out_=.30 * (1 - .4 * e2), between=[(p[1] - .72, one)] + ([(-1.95, lambda: side((-1.24, -1.30), 1.95, tFi - .74, 1., .10)), (-2.05, lambda: side((-3.86, -1.22), 1.95, tFi - .50, 2., .04))] if T > tFi - .76 else [])) if T >= tW else None
    with W.relief(c) as R: house(R, C1, a=1 - .35 * e2)
    if tFoot - .6 < T < tW + 1.1: compass(c, f, l, hf, hl, nod)
    tFoot <= T < tFoot + 1.3 and c.shock(at_(c, C1), T - tFoot, .45)
def at_(c, uv): q = W.px(c, [uv])[0][0]; return M.at(q[0], q[1])
