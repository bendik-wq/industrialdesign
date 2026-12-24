"""They will never care like you do. A team is a row of metronomes on one board above him, in step for years; every arm writes its beat on paper that runs upward, so in step is a curtain of parallel waves.
You are the big green one. You rise between them like a wedge, you swing the way you always swing, and the waves break, outward from you. Your arm swings from RISK to UPSIDE, theirs never reaches either.
Then one line ends, the row looks at you, and it is quiet. The last picture runs into the first. Technique: ../lab/pendulum.py (real coupled oscillators; only the green arm is directed)."""
import os, sys, math
import numpy as np, cv2
import vert as V, motion as M, pendulum as P, type_ink as ti, world
from motion import *
from vert import at, end, cam
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float); R_ = V.R; LEN = R_['len']; deg = math.radians; HZ = P.HZ; sin, cos, pi = math.sin, math.cos, math.pi
CUT = lambda phrase, nth=0, after=0.: max(n0 / F for n0, *_ in R_['seg'] if n0 / F <= at(phrase, nth, after) + .1)
# ---------------------------------------------------------------- times, all from his words
tF1, tW = CUT('unlike the average'), CUT('So why would')                    # his face; two waves side by side
tIn = CUT('Now unfortunately'); tBuild = round((at("you aren't") - .10) * F) / F; T_ = lambda f: next((n0 + f - fa) / F for n0, fa, fb, _ in R_['seg'] if fa <= f < fb); tOut = T_(105) - .56; tSlide = tOut + .30; tTeam = CUT('You got a good')
gGuy, gMan, gBoss, gLand = at('guy') - .14, at('new manager') + .02, at('new boss') - .04, at('in and') + .06
gGo = at('by default') + .12                                                # its first ordinary swing goes over the neighbour's head on 'default'
tF2, tGreen, tAsk, tF3 = CUT("they're not like you"), CUT("They don't have"), CUT('So why would they'), CUT('Why should they be')
tUp, tF4 = CUT("They're not the ones who"), CUT('As a leader'); tFire = round((at('you should never') - .10) * F) / F; gStop = at('firing people') + .10; gHappy = at('or happy') + .28
tR1, tR2 = at("risk that you're"), at('risk that you are'); tF5 = CUT("it's time"); tLast = round((at('where you are') + .52) * F) / F
EX, tY0, tY1 = 2.6, at('a few years') - .32, at('all of a') - .06           # 'a few years': time itself runs faster for a moment, the row stays in step
U = lambda T: T - EX * (1 - ease((T - tY0) / (tY1 - tY0))) if T >= tIn - 1e-6 else T + LEN      # one simulation for the whole reel; the first act comes after the last one: that is the loop
S0U, S1U = tIn - EX - 6.2, LEN + tIn + .3; _t = np.linspace(tIn, tY1, 4000); _u = np.array([U(t) for t in _t]); Tof = lambda u: u + EX if u < _u[0] else float(np.interp(u, _u, _t)) if u < tY1 else u
# ---------------------------------------------------------------- the cast
LW_, HP, BODY = 1.7, .2, (.47, .21, 1.05); KG, LG = 2.4, 1.5; BG = (.40, .17, 1.05); N = 12
SG = A([s for k in range(N // 2) for s in (-1, 1)]); X0 = A([s * (.625 + 1.25 * k) for k in range(N // 2) for s in (-1, 1)]); ONE = 1     # ONE = its right neighbour
uL = LEN; gDown = end('taking') + .20                                       # u = LEN is frame 1; it comes down again from its one corner
W1, W2 = at('you', 0) + .06, at('entrepreneur', 1) + .33
ARM = [(gLand + .75, 0), (gGo - .72, -11), (gGo + .28, 50), (gGo + 1.36, -50), (gGo + 2.44, 50), (gGo + 3.5, -50), (gGo + 4.55, 50), (gGo + 5.6, -46), (tGreen - 1.1, 38), (tGreen + .12, -38),
       (at('ambitions') + .36, 46), (at('desires', 1) + .22, -52), (tR1 + .30, 58), (end('taking') + .02, 58), (tAsk + .55, 40), (at('care as') + .1, 44), (at('as you', 1) + .16, 44), (tF3 + .1, 0), (tF3 + .7, -30), (tUp - .6, 34), (tUp + .75, -44),
       (at('upside') + .06, 56), (at('upside') + .30, 50), (at('upside') + .5, 53), (tR2 + .10, -58), (tF4 + .1, -56), (tF4 + 1.2, 30), (tFire - .1, -32), (at('comfortable') + .1, 6), (gStop - .32, 6), (gStop - .02, 40), (gStop + .62, 40), (gStop + 1.28, -3), (gStop + 1.52, 0),
       (at('comfortable', 1) - .1, 0), (at('comfortable', 1) + .42, 14), (gHappy - .25, -26), (gHappy + .1, 30), (gHappy + .46, -32), (gHappy + .82, 26), (gHappy + 1.16, 24), (gHappy + 2.0, -2), (gHappy + 2.4, 0),
       (tLast - .9, 0), (tLast - .5, -9), (tLast + .12, 30), (tLast + .95, -40), (uL + .10, 44), (uL + W1, -42), (uL + W1 + 1.02, 42), (uL + W1 + 1.98, -44), (uL + W1 + 2.42, -41), (uL + W2, 46),
       (uL + at('dreams') + .16, -48), (uL + at('visions') + .18, 58), (uL + at('desires') + .06, -68), (uL + tF1 + .55, 20)] + [(uL + tW + .05 + 1.1 * i, (-20, 20)[i % 2]) for i in range(6)]
ARM = [(t, deg(a)) for t, a in ARM]; assert all(a[0] < b[0] for a, b in zip(ARM, ARM[1:])), [(round(a[0], 2), round(b[0], 2)) for a, b in zip(ARM, ARM[1:]) if a[0] >= b[0]]
HOP, TF = .42, .245
RISE = [(gGuy - .38, -4.2), (gGuy + .08, -1.98), (gGuy + .28, -2.12), (gMan - .24, -2.16), (gMan + .12, -.95), (gMan + .32, -1.12), (gBoss - .24, -1.27), (gBoss + .16, HOP), (gLand - TF, HOP)]
rise = lambda u: P.swing(u, RISE) if u < gLand - TF else HOP * max(0, 1 - ((u - gLand + TF) / TF) ** 2)                                                                      # up in three pushes, down by its own weight
LOOKS = [(gGuy + .14, 0), (gGuy + .30, deg(-7.5)), (gGuy + .40, deg(-7.5)), (gMan - .14, deg(7.5)), (gMan - .05, deg(7.5)), (gMan + .12, 0)]                               # it looks left, it looks right
BIG = [(uL + at('dreams') - .10, 1.), (uL + at('dreams') + .22, 1.10), (uL + at('visions') - .10, 1.10), (uL + at('visions') + .22, 1.21), (uL + at('desires') - .16, 1.21), (uL + at('desires') + .16, 1.34), (uL + tF1 + .2, 1.34), (uL + tF1 + .9, 1.)]       # dreams, visions, desires: it needs more room every time
SHOVE = [(gGuy - .26, 0), (gGuy + .10, .14), (gMan - .20, .14), (gMan + .14, .60), (gBoss - .18, .60), (gBoss + .18, 1.16), (gLand + .2, 1.125)] + [(t, 1.125 + (k - 1) * .96) for t, k in BIG]
TILT = [(tR1 + .02, 0), (tR1 + .42, .27), (tR1 + .62, .22), (tR1 + .84, .275), (gDown - .22, .245), (gDown - .001, .245), (gDown, 0), (tR2 - .14, 0), (tR2 + .20, -.27), (tR2 + .42, -.22), (tR2 + .66, -.27), (tF4 + .3, 0)]
slide = lambda u: (lambda w: 10.4 * (1 + w + w * w / 2) * math.exp(-w))(5.2 * max(0, u - tSlide)) if u > tSlide - 2 else 0.                     # the bought team arrives on its board
THUD = [(gLand, 1.), (gDown, .55)]            # it lands; it comes down from its one corner
def give(x, u):
    """the board gives where the boss lands, and the bend runs outward"""
    o = 0.
    for g, a in THUD:
        t = u - g - abs(x) / 11.
        if 0 < t < 2.5: o -= .27 * a * math.exp(-abs(x) / 5.) * math.exp(-3.4 * t) * sin(2 * pi * 3. * t)
    return o
uu = np.arange(int((S1U - S0U) * HZ) + 2) / HZ + S0U; tr = lambda K_: A([P.swing(u, K_) for u in uu])
gth = tr(ARM) + tr(LOOKS) * (uu < gMan + .2); fall = (uu > gDown - .22) & (uu < gDown); gti = tr(TILT); gti[fall] = .245 * (1 - ((uu[fall] - gDown + .22) / .22) ** 2); sh, gk = tr(SHOVE), KG * tr(BIG); gz = A([rise(u) for u in uu]); sl = A([slide(Tof(u)) for u in uu]); jol = np.gradient(np.gradient(sl)) * HZ * HZ; jol[uu < U(tSlide)] = 0; push = -jol / LW_ * .16; XX = X0[None] + SG[None] * sh[:, None]
SPEC = dict(t0=S0U, t1=S1U, X=XX, L=LW_, hp=HP, P=1.25, A=deg(17), seed=5, hero=dict(x=0, L=gk * LG, hp=gk * HP, th=np.where(uu > gLand + .5, gth, 0.)), push=push,
            K=[(0, .35), (gGo - .1, .35), (gGo + .3, .02), (tF2, .02), (tF2 + 1.5, .3), (99, .35)], nerve=[(gGo, 0), (gGo + .1, 8.), (tF2 - .2, 8.), (tF2, 0)], calm=[(0, .6), (gGo, .6), (gGo + .1, .05), (tF2, .05), (tF2 + 1, 1.2), (99, 1.2)], hurt=[(gGo, 0), (gGo + .05, 1.), (tF2, 1.), (tF2 + .5, .15), (99, .15)],
            kinds=[(1.35, 1.7), (.8, 1.9), (.9, .12), (2., .8), (2.1, .75), (1.25, 1.6), (.75, 1.7), (2.4, .5), (1.5, 1.3), (.7, 1.5), (1.9, .8), (1.2, 1.5)],      # how each of them takes it: one overdoes it, one freezes, one rushes, one trembles
            look=[(gHappy + .5, tF5 + .02, deg(20))], stop={ONE: gStop}, act=[(ONE, at('care as') + .02, at('as you', 1) + .10, deg(24)), (3, tUp + .75, at('upside') + .30, deg(21)), (5, tUp + .92, at('upside') + .42, deg(-21))], hit=[(g + abs(x) / 11., i, float(np.sign(x)) * .9 * a) for g, a in THUD for i, x in enumerate(X0)])
SIM = P.bake('wavelength', SPEC); TH = SIM['th'].astype(float); n_ = min(len(TH), len(uu)); TH, XX, gth, gti, gz, gk, uu = (q[:n_] for q in (TH, XX, gth, gti, gz, gk, uu))
XT, ZT = P.tip(XX, TH, 1., LW_, HP, BODY[0]); GX, GZ = P.tip(0., gth, gk, LG, HP, BG[0], gti, gz)
ON = np.ones(XT.shape); ON[uu > gStop + .75, ONE] = 0; GON = (uu > gLand + .3)[:, None] * 1.
J = lambda u: (max(0., min(n_ - 1.001, (u - S0U) * HZ)))
def get(q, u): j = J(u); i = int(j); return q[i] + (q[i + 1] - q[i]) * (j - i)
# ---------------------------------------------------------------- his place in the frame, and the light
WIDE, NEAR = .7, 1.4; cam(-9, WIDE, .5, d=0); cam(tF1, NEAR, .5, d=0); cam(tW, WIDE, .5, d=0); cam(tIn, NEAR, .5, d=0); cam(tBuild, WIDE, .5, d=0); cam(tF2, NEAR, .5, d=0); cam(tGreen, WIDE, .5, d=0); cam(tF3, NEAR, .5, d=0); cam(tUp, WIDE, .5, d=0); cam(tF4, NEAR, .5, d=0); cam(tFire, WIDE, .5, d=0); cam(tF5, NEAR, .5, d=0); cam(tLast, WIDE, .5, d=0)
NIGHT = .8; LIGHT = [(-9., NIGHT, 0), (tF1, 0., 0), (tW, NIGHT, 0), (tIn, 0., 0), (tBuild, NIGHT, 0), (tF2, 0., 0), (tGreen, NIGHT, 0), (tF3, 0., 0), (tUp, NIGHT, 0), (tF4, 0., 0), (tFire, NIGHT, 0), (tF5, 0., 0), (tLast, NIGHT, 0)]
def lit(T):
    v = 0.; T = round(T * F) / F + 1e-6
    for t, x, d in LIGHT:
        if T >= t: v = v + (x - v) * (ease((T - t) / d) if d else 1.)
    return v
M.lit = lit; V.CAPY.append((-9, 999, 580.))                                 # one height for every caption
ti.KEEP += ["no one's going to be like you", 'on the same wavelength', 'as you', 'a good team', 'for a few years', 'some new guy', 'some new manager', 'some new boss', 'freaks people out', "They're not the ones", 'get the upside', 'you inherit it', 'the average human', 'comes in and', 'where you are', 'to reconsider', "You're an entrepreneur", 'who get the upside']
_cg = ti.caption_groups
def groups(words, cen=None, most=22, cuts=(), keep=()):
    """a line that starts on a cut starts on its first frame, not one frame before it"""
    G = [[next((z for z in cuts if a < z <= a + .09), a), b, ws] for a, b, ws in _cg(words, cen, most, cuts, keep)]
    for p, q in zip(G, G[1:]): p[1] = q[0] if 0 < q[0] - p[1] < .13 else p[1]
    return [tuple(g) for g in G]
ti.caption_groups = groups
def places():
    """where the left edge of his picture stands, frame by frame, at both sizes: while he walks the frame goes with him, and it never shows more than the camera saw"""
    o = {}
    for s, sg in ((WIDE, 12.), (NEAR, 8.)):
        v = np.zeros(R_['n'])
        for n0, fa, fb, _ in R_['seg']:
            h = R_['_h'][fa:fb, 0]; walk = tIn - .1 < n0 / F < tF2 - .1; q_ = sg * (.5 if walk and s == NEAR else 1.); g = np.exp(-np.arange(-40, 41) ** 2 / (2 * q_ ** 2)); g /= g.sum(); sm = lambda q: np.convolve(np.pad(q, 40, 'edge'), g, 'valid'); v[n0:n0 + fb - fa] = sm(np.clip(1080 - (sm(h) if walk or s == NEAR else np.full(len(h), np.median(h))) * s, 2166 - 3840 * s, -6))
        o[s] = v
    return o
PL = places(); _cam = V.camera; _view = V.view; OUT, LOW = 1600., 3290.      # how far his picture sinks (canvas px), where the board stands then
tBack = at('been working') - .62                                            # (tOut: his picture is gone before his hand comes up, source frame 107)
def gone(T):
    """0 = he is there, 1 = the frame has left him: up to the board when the talk is about them alone"""
    T = max(-9., T); return 1. if tW - 1e-6 <= round(T * F) / F < tIn - 1e-6 else ease((T - tOut) / .56) - ease((T - tBack) / .62) if tOut <= T <= tBack + 1 else 0.
def camera(T): s, _ = _cam(T); i = V._i(T); u = cl(math.log(s / WIDE) / math.log(NEAR / WIDE)); return s, (lerp(PL[WIDE][i], PL[NEAR][i], u) + R_['md'][i] * s) / 2160
V.camera = camera
def view(T): v = _view(T); v[1, 2] += OUT * gone(T); return v
V.view = M.VIEW = view
def dusk(bg, ctx):
    """room only, never him: when he fills the frame the place sinks into the same dark above his hair, no line where his picture ends"""
    T = ctx['T']; s, _ = camera(T); e = cl((s - WIDE) / (NEAR - WIDE))
    if e <= 0: return bg
    h = bg.shape[0]; y0 = V.view(T)[1, 2] / 3840 * h; k = h / 1920; q = np.clip((np.arange(h, dtype=np.float32) - (y0 - 60 * k)) / (300 * k), 0, 1); q = q * q * (3 - 2 * q); return (bg * (1 - e * .93 * (1 - q))[:, None, None]).astype(np.uint8)
def shade(bg, ctx):
    """room only: the board keeps the light off the real roof and the posts right under it"""
    T = ctx['T']; s, _ = camera(T)
    if s > WIDE + .01 or not any(a <= T < b for a, b in BOARDS): return bg
    h, w = bg.shape[:2]; k = h / 1920; m = NAIL[V._i(T)]; y = (m[1, 0] * np.arange(w, dtype=np.float32) / w * 2160 + m[1, 1] * (V.view(T)[1, 2] + 10) + m[1, 2])[None] / 3840 * h; q = np.clip((np.arange(h, dtype=np.float32)[:, None] - y) / (150 * k), 0, 1); return (bg * (.42 + .58 * q ** .7)[..., None]).astype(np.uint8)
M.HOOKS['room'] += [dusk, shade]; BOARDS = [(-9, tF1), (tW, tIn), (tBack + .3, tF2), (tGreen, tF3), (tUp, tF4), (tFire, tF5), (tLast, 999)]
# ---------------------------------------------------------------- the board lies on the top edge of his picture, whatever the camera does
WO = world.get() if os.path.exists(M.LF + '/world.json') else None
def nails():
    """for every frame the 2x3 matrix that carries the board with the real place: where he sits it is nailed to the real sky behind it (solved camera), while he walks it feels only the shake of his steps.
    Where his take jumps the ink does not: it eases from where it was to its nails, also over the end of the reel into its beginning"""
    n = R_['n']; o = np.tile(A((1, 0, 0), (0, 1, 0)), (n, 1, 1)).astype(float)
    if WO is None: return o
    s = WIDE; J_ = {}
    for n0, fa, fb, _ in R_['seg']:
        sit = not (tIn - .1 < n0 / F < tF2 - .1); fs = np.arange(fa, fb); Q = np.stack([WO.cam(f)[0] for f in fs]); rv = np.stack([cv2.Rodrigues(q @ Q[len(Q) // 2].T)[0][:, 0] for q in Q]); g = np.exp(-np.arange(-60, 61) ** 2 / (2 * 11. ** 2)); g /= g.sum()
        ref = np.median(rv, 0)[None].repeat(len(rv), 0) if sit else np.stack([np.convolve(np.pad(q, 60, 'edge'), g, 'valid') for q in rv.T], 1); g2 = A((.25, .5, .25)); K = WO.cam(fs[0])[2]; v = _view(n0 / F); inv = lambda p: ((A(p) - v[:2, 2]) / s / 4 - K[1:3]) / K[0]
        P0 = [(1080., 2270.), (2060., 2270.), (1080., 1290.)]; Y = [A((a, 1., -b)) for a, b in map(inv, P0)]
        for i, f in enumerate(fs):
            D_ = cv2.Rodrigues(rv[i])[0] @ cv2.Rodrigues(ref[i])[0].T; D_ = D_ if sit else cv2.Rodrigues(cv2.Rodrigues(D_)[0] * .10)[0]; q = [D_ @ y for y in Y]; q = [((A((y[0], -y[2])) / y[1]) * K[0] + K[1:3]) * 4 * s + v[:2, 2] for y in q]; a, b = q[1] - q[0], q[2] - q[0]; c_, s_ = (a[0] - b[1]) / 1960, (a[1] + b[0]) / 1960; m = A((c_, -s_), (s_, c_)); o[n0 + i, :, :2] = m; o[n0 + i, :, 2] = q[0] - m @ A(P0[0])
        k = o[n0:n0 + len(fs)]; w = np.concatenate([k[:1], k, k[-1:]]); o[n0:n0 + len(fs)] = .25 * w[:-2] + .5 * w[1:-1] + .25 * w[2:]
    S_ = [q[0] for q in R_['seg']]; raw = o.copy(); keep = {}
    for r_ in range(2):                                                     # twice round, so that the end is known at the beginning
        for j, n0 in enumerate(S_):
            n1 = S_[j + 1] if j + 1 < len(S_) else n; d = o[n0 - 1] - raw[n0]; e = np.array([1 - ease(i / F / .8) for i in range(n1 - n0)])[:, None, None]; o[n0:n1] = raw[n0:n1] + d * e
    return o
NAIL = nails()
def stage(T, k=1., x=0.):
    v = V.view(T); s = v[1, 1]; z = s / WIDE; e = gone(T); y = lerp(v[1, 2] - OUT * e - 52 * z, LOW, e); i = min(R_['n'] - 1.001, max(0., T * F)); j = int(i); same = R_['cl'][j] == R_['cl'][j + 1]; return P.Stage((0, 0, (1920 - y) / 200), k * z, x, NAIL[j] + (NAIL[j + 1] - NAIL[j]) * (i - j) * same)
POST = {2: (625, 1768, 1962), 3: (944, 1652, 1948), 4: (1154, 2762, 3092), 5: (1605, 2764, 3096)}        # the real post that carries the board: solved scene -> source frame, its left and right edge at the top of the picture
def screws(c, T, st):
    """the board is bolted to the real post under it: two angle irons, nailed to the solved place"""
    f = M.SRCF(T); r = int(WO.runs[f]) if WO else -1
    if r not in POST: return
    f0, a, b = POST[r]; u = st.g(c); y0 = lambda x: float(st.px(c, ((x - 1080) / 200 / u + st.x, -.3, -.3))[0, 1])
    for x, s in ((a, -1), (b, 1)):
        e, d = WO.ray(0, (x, 40), f0); q = WO.canvas(T, e + 14 * d)[0][0]; x0, y = q[0], y0(q[0]); c.pen([(x0 + s * 62, y + 15), (x0 + s * 10, y + 15), (x0 + s * 10, y + 76)], WH, 11, 1, 5 + s); c.pen([(x0 + s * 44, y + 17), (x0 + s * 10, y + 54)], WH, 7, 1, 9 + s)
VL = 1.75                                                                   # paper speed where the reel ends and begins: the silence has just left the picture on frame 1
TOP = 8.1                                                                   # the paper melts away under the captions
def scene(a, b):
    def d(f):
        def g(c, t):                                                        # hard cuts: all there on the first frame, all gone on the last
            if a - .021 <= c.T < b: f(c, max(a, min(c.T, b - 1e-4)))
        g.__name__ = f.__name__; shot(a - .5, b)(g); return f
    return d
def crowd(c, st, u, al=1., aw=None, w=11):
    th, X = get(TH, u), get(XX, u); aw = np.ones(N) if aw is None else aw
    for i in np.argsort(-np.abs(X)):
        p = 1. if i != ONE else 1 - ease((u - gStop - .75) / .95)
        if i == ONE and p < .7:                                             # it is simply not there any more, its place stays marked
            for sg in (-1, 1): c.pen(st.px(c, [(X[i] + sg * .47, -.31, .20), (X[i] + sg * .47, -.31, .05), (X[i] + sg * .28, -.31, .05)]), P.dim(WH, ease((.7 - p) / .7) * .5 * aw[i]), 10 * st.k, 1, 5)
        if p * aw[i] * al > .02: P.metronome(c, st, X[i], float(th[i]), L=LW_, hp=HP, body=BODY, a=aw[i] * al * p, z=give(X[i], u), w=w)
def paper(c, st, u, v=1.5, al=1., aw=None, green=1., top=None, w=13, gw=22, since=None):
    aw = np.ones(N) if aw is None else aw; top = TOP + ((1920 - float(st.o[2]) * 200) - 2276) / 200 if top is None else top; gon = GON if since is None else GON * (uu > since)[:, None]
    P.lines(c, st, XT, ZT, u - S0U, v=v, top=top / st.k, w=w, a=aw * al * .95, on=ON); green > 0 and P.lines(c, st, GX[:, None], GZ[:, None], u - S0U, v=v, top=top / st.k, col=GRN, w=gw, a=green, on=gon, relax=.35, zt=KG * (LG + HP), rim=8)
def green(c, st, u, a=1.): u >= gGuy - .2 and P.metronome(c, st, 0, float(get(gth, u)), k=float(get(gk, u)), L=LG, hp=HP, col=GRN, w=11, marks=7, body=BG, tilt=float(get(gti, u)), z=float(get(gz, u)) + give(0., u), a=a)
def plank(c, st, u, a=-9., b=9.): screws(c, c.T, st); P.board(c, st, a, b, give=(lambda x: give(x, u)) if any(g < u < g + 2.4 for g, _ in THUD) else None)
def wedge(c, st, u):
    """the gap under it while it stands on one corner: that is the risk"""
    t = float(get(gti, u)); k = float(get(gk, u)); b = BG[0] * k; s = 1 if t > 0 else -1; e = cl(abs(t) / .12)
    for i in range(6):
        q = (i + 1.2) / 6.6; x0 = s * (b - 2 * b * q); h = 2 * b * q * sin(abs(t)); q2 = cl(q + .09); c.pen(st.px(c, [(x0, -.05, .03), (s * (b - 2 * b * q2 * cos(t)), -.05, 2 * b * q2 * sin(abs(t)) - .05)]), RED, 15, e if h > .06 else 0, 40 + i)
# ---------------------------------------------------------------- 1  the wild one among the calm ones
@scene(-1, tF1)
def wild(c, T): u = U(T); st = stage(T); paper(c, st, u, v=VL); crowd(c, st, u); green(c, st, u); plank(c, st, u)
# ---------------------------------------------------------------- 2  two wavelengths, very close: two arms, two curves, they never meet
@scene(tW, tIn)
def waves(c, T):
    u = U(T); st = stage(T); K2 = 2.; st = P.Stage((0, 0, (1920 - 3890) / 200), K2, 1.2); v = 1.; top = (3890 - 640) / 200; aw = np.zeros(N); aw[3] = 1.
    paper(c, st, u, v=v, aw=aw, top=top, w=12, gw=18, since=uL + tF1 + .52); crowd(c, st, u, aw=aw, w=9); green(c, st, u); plank(c, st, u)
    for tb, Pd, x, col, X_, z0 in ((at('average human', 1) + .1, 1.25, 3.74, WH, XT[:, 3], HP + LW_), (at('wavelength') + .02, 2.2, 1.52, GRN, GX, KG * (LG + HP))):
        e = ease((T - tb) / .5)
        if e > 0:                                                           # one wave, measured
            i1 = int(J(U(tb))); w_ = X_[i1 - int(Pd * HZ * 1.15):i1 + 1]; pk = [i for i in range(1, len(w_) - 1) if w_[i] >= w_[i - 1] and w_[i] > w_[i + 1]]; k1 = (i1 - len(w_) + 1 + pk[-1]) / HZ + S0U; z1 = z0 + v * (u - k1); z2 = z1 + v * Pd * e
            h = 1 - ease((z2 / (top / K2) - .86) / .2); q = st.px(c, [(x - .13, 0, z1), (x + .02, 0, z1), (x + .02, 0, z2), (x - .13, 0, z2)]); [c.pen(q[i:i + 2], P.dim(col, h), 17, 1, 5 + i) for i in range(3)]
# ---------------------------------------------------------------- 3  you do not build it, it arrives
FULL = 1.22                                                                # the size at which the team fills the whole picture
YOUNG = [(1.05, .30, 0.), (1.42, .24, 2.), (.88, .34, 4.), (1.2, .2, 1.)]     # beat, swing, phase: three beginners, three beats
def young(T, i): t = T - tBuild - .70 - .46 * i; b, s_, ph = YOUNG[i]; return s_ * sin(2 * pi * t / b + ph) * ease(t / .5) if t > 0 else 0.
@scene(tBuild, tTeam)
def inherit(c, T):
    z = ease((T - tSlide - .32) / .75); u = U(T); st = stage(T, lerp(1.42, FULL, z), lerp(-1.32, 0, z)); x = slide(T) if T > tSlide else 99.; sx = min(0., x - 5.05 - 1.75)
    if sx > -9:
        s1 = P.Stage(st.o, st.k, st.x - sx); X_ = A([-3.6 + 1.4 * i for i in range(4)]); tt = np.arange(int((T - tBuild) * HZ) + 3) / HZ + tBuild; y_ = A([[young(t, i) for i in range(4)] for t in tt]); xt, zt = P.tip(X_, y_, 1., LW_, HP, BODY[0]); on = A([[t > tBuild + .75 + .46 * i for i in range(4)] for t in tt]) * 1.; on[:, 3] = 0
        P.lines(c, s1, xt, zt, T - tBuild, v=1.5, top=(TOP + 5. * gone(T)) / st.k, w=13, on=on); P.board(c, s1, -4.35, 1.75)
        for i in range(4): P.metronome(c, s1, X_[i], young(T, i), L=LW_, hp=HP, body=BODY, p=.999 * cl((min(T, tSlide + .42) - tBuild + .25 - .46 * i) / .85), side=False)
    if x < 50: s2 = P.Stage(st.o, st.k, st.x - x); near = np.where(X0 < -4.5, 0., 1.); paper(c, s2, u, aw=near); crowd(c, s2, u, aw=near); plank(c, s2, u, -5.05, 9.)
# ---------------------------------------------------------------- 4  a good team; a new boss comes in
@scene(tTeam, tF2)
def team(c, T):
    u = U(T); z = ease((T - gGo - .5) / 3.2); st = stage(T, lerp(1, .77, z) * lerp(1, FULL, gone(T))); paper(c, st, u, v=lerp(1.5, 1.2, z), w=lerp(13, 15.5, z), gw=lerp(22, 26, z)); up = u < gLand - TF - .1
    if up:
        with P.above(c, st): green(c, st, u)
    crowd(c, st, u); up or green(c, st, u); plank(c, st, u)
# ---------------------------------------------------------------- 5  what it carries; 6  why should they
@scene(tGreen, tAsk)
def risk(c, T): u = U(T); st = stage(T, 1.45); paper(c, st, u, al=.32, green=.45); crowd(c, st, u, .45); green(c, st, u); wedge(c, st, u); plank(c, st, u)
@scene(tAsk, tF3)
def why(c, T): u = U(T); st = stage(T, 1.6, .85); aw = np.full(N, .3); aw[ONE] = 1; paper(c, st, u, al=.32, green=.35, aw=aw); crowd(c, st, u, aw=aw); green(c, st, u); abs(float(get(gti, u))) > .01 and wedge(c, st, u); plank(c, st, u)
def bell(c, st, x, z, k, a, col, seed=0):
    """a bell on its hook, swung by a"""
    R = lambda q: st.px(c, [(x + (u * cos(a) + w * sin(a)) * k, -.02, z + (-u * sin(a) + w * cos(a)) * k) for u, w in q]); q = R([(-.62, -1.16), (-.50, -1.0), (-.40, -.52), (-.26, -.24), (0, -.14), (.26, -.24), (.40, -.52), (.50, -1.0), (.62, -1.16)]); c.fill(q); c.pen(q, col, 14, 1, seed); c.pen(q[[0, -1]], col, 14, 1, seed + 1); c.pen(R([(0, 0), (0, -.14)]), col, 12, 1, seed + 2); c.pen(R([(-.10, -1.2), (0, -1.32), (.10, -1.2)]), col, 14, 1, seed + 3)
@scene(tUp, tF4)
def reach(c, T):
    u = U(T); st = stage(T, 1.12); crowd(c, st, u, .8); r = KG * LG + .28; h = KG * HP; f = lambda a: (r * sin(a), 0, h + r * cos(a)); q = st.px(c, [f(a) for a in np.linspace(deg(-57), deg(49), 64)]); e = ease((T - tUp - .1) / .8); [c.pen(q[i:i + 3], WH, 8, 1, i) for i in range(0, int(62 * e), 4)]
    g = at('upside') + .02; t = T - g; bell(c, st, 3.62, 3.62, 1.05, .42 * math.exp(-1.6 * t) * sin(2 * pi * 1.25 * t) if t > 0 else 0, GRN)
    if 0 < t < .5: [c.pen(st.px(c, [(3.62 + d * sin(a), 0, 2.85 + d * cos(a)) for d in (lerp(.95, 1.25, out(t / .5)), lerp(1.0, 1.6, out(t / .5)))]), GRN, 14 * (1 - t / .5) + 2, 1, i) for i, a in enumerate(deg(v) for v in (35, 65, 95, 125))]
    wedge(c, st, u); green(c, st, u); plank(c, st, u)
    e = seg(T, at('upside') - .02, .36); c.words('UPSIDE', st.px(c, [(1.95, 0, 4.85), (4.2, 0, 4.85), (4.2, 0, 4.05), (1.95, 0, 4.05)]), e, GRN, fit=True); e = seg(T, tR2 - .06, .3); c.words('RISK', st.px(c, [(-4.25, 0, 4.3), (-2.6, 0, 4.3), (-2.6, 0, 3.5), (-4.25, 0, 3.5)]), e, RED, fit=True)
# ---------------------------------------------------------------- 7  one line ends
@scene(tFire, tF5)
def fire(c, T): u = U(T); z = ease((T - gStop + .45) / 1.05) - ease((T - gHappy - .36) / .6); st = stage(T, 1 + .5 * z, .85 * z); paper(c, st, u); crowd(c, st, u); green(c, st, u); plank(c, st, u)
@scene(tLast, 99)
def last(c, T): u = U(T); st = stage(T); paper(c, st, u, v=VL); crowd(c, st, u); green(c, st, u); plank(c, st, u)
