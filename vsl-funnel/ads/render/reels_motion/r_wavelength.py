"""They will never care like you do. A team is a row of metronomes on one board above him, in step for years; every arm writes its beat on paper that runs upward, so in step is a curtain of parallel waves.
You are the big green one. You rise between them like a wedge, you swing the way you always swing, and the waves break, outward from you. Your arm swings from RISK to UPSIDE, theirs never reaches either.
Then one line ends, the row looks at you, and it is quiet. The last picture runs into the first. Technique: ../lab/pendulum.py (real coupled oscillators; only the green arm is directed)."""
import os, sys, math
import numpy as np, cv2
import vert as V, motion as M, pendulum as P
from motion import *
from vert import at, end, cam
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float); R_ = V.R; LEN = R_['len']; deg = math.radians; HZ = P.HZ
CUT = lambda phrase, nth=0, after=0.: max(n0 / F for n0, *_ in R_['seg'] if n0 / F <= at(phrase, nth, after) + .1)
# ---------------------------------------------------------------- times, all from his words
tF1, tW = CUT('unlike the average'), CUT('So why would')                    # his face; two waves side by side
tIn = CUT('Now unfortunately'); tBuild = at("you aren't") - .12; tSlide = end('culture') + .62; tTeam = CUT('You got a good')
gGuy, gMan, gBoss, gLand = at('guy') - .14, at('new manager') + .02, at('new boss') - .04, at('in and') + .06
gGo = at('by default') + .12                                                # its first ordinary swing goes over the neighbour's head on 'default'
tF2, tGreen, tAsk, tF3 = CUT("they're not like you"), CUT("They don't have"), CUT('So why would they'), CUT('Why should they be')
tUp, tF4 = CUT("They're not the ones who"), CUT('As a leader'); tFire = at('you should never') - .22; gStop = at('firing people') + .10; gHappy = at('or happy') + .28
tR1, tR2 = at("risk that you're"), at('risk that you are'); tF5 = CUT("it's time"); tLast = at('where you are') + .52
U = lambda T: T if T >= tIn - 1e-6 else T + LEN                             # one simulation for the whole reel; the first act comes after the last one: that is the loop
S0U, S1U = 8., LEN + tIn + .3
# ---------------------------------------------------------------- the cast
LW_, HP, BODY = 1.7, .2, (.47, .21, 1.05); KG, LG = 2.4, 1.5; BG = (.40, .17, 1.05); N = 12
SG = A([s for k in range(N // 2) for s in (-1, 1)]); X0 = A([s * (.625 + 1.25 * k) for k in range(N // 2) for s in (-1, 1)]); ONE = 1     # ONE = its right neighbour
uL = LEN                                                                    # the green one's turning points (degrees). u = LEN is frame 1
W1, W2 = at('you', 0) + .06, at('entrepreneur', 1) + .33
ARM = [(gLand + .75, 0), (gGo - .72, -11), (gGo + .28, 50), (gGo + 1.36, -50), (gGo + 2.44, 50), (gGo + 3.5, -50), (gGo + 4.55, 50), (gGo + 5.6, -46), (tGreen - 1.1, 38), (tGreen + .12, -38),
       (at('ambitions') + .36, 46), (at('desires', 1) + .22, -52), (tR1 + .30, 58), (end('taking') + .02, 58), (tAsk + .55, 40), (at('care as') + .1, 44), (at('as you', 1) + .16, 44), (tF3 + .1, 0), (tF3 + .7, -30), (tUp - .6, 34), (tUp + .75, -44),
       (at('upside') + .06, 56), (at('upside') + .32, 51), (at('upside') + .5, 54), (tR2 + .10, -58), (tF4 + .1, -56), (tF4 + 1.2, 30), (tFire - .1, -32), (at('comfortable') + .1, 6), (gStop - .32, 6), (gStop - .02, 40), (gStop + .62, 40), (gStop + 1.28, -3), (gStop + 1.52, 0),
       (at('comfortable', 1) - .1, 0), (at('comfortable', 1) + .42, 14), (gHappy - .25, -26), (gHappy + .1, 30), (gHappy + .46, -32), (gHappy + .82, 26), (gHappy + 1.16, 24), (gHappy + 2.0, -2), (gHappy + 2.4, 0),
       (tLast - .9, 0), (tLast - .5, -9), (tLast + .12, 30), (tLast + .95, -44), (uL + .10, 50), (uL + W1, -50), (uL + W1 + 1.06, 50), (uL + W1 + 2.12, -50), (uL + W2, 50),
       (uL + at('dreams') + .16, -52), (uL + at('visions') + .18, 57), (uL + at('desires') + .06, -62), (uL + tF1 + .7, 44)] + [(uL + tW + .05 + 1.1 * i, (-38, 38)[i % 2]) for i in range(6)]
ARM = [(t, deg(a)) for t, a in ARM]; assert all(a[0] < b[0] for a, b in zip(ARM, ARM[1:])), [(round(a[0], 2), round(b[0], 2)) for a, b in zip(ARM, ARM[1:]) if a[0] >= b[0]]
RISE = [(gGuy - .22, -4.3), (gGuy + .10, -2.35), (gGuy + .26, -2.5), (gMan - .16, -2.5), (gMan + .12, -1.05), (gMan + .28, -1.2), (gBoss - .14, -1.32), (gBoss + .20, .42), (gLand, 0.)]
LOOKS = [(gGuy + .2, 0), (gGuy + .42, deg(-15)), (gGuy + .52, deg(-15)), (gMan - .12, deg(14)), (gMan + .1, 0)]                               # it looks left, it looks right
SHOVE = [(gGuy - .2, 0), (gGuy + .12, .16), (gMan - .12, .16), (gMan + .14, .62), (gBoss - .08, .62), (gBoss + .2, 1.16), (gLand + .2, 1.125)]
TILT = [(tR1 + .02, 0), (tR1 + .42, .27), (tR1 + .62, .22), (tR1 + .84, .275), (end('taking') - .02, .25), (end('taking') + .22, 0),
        (tR2 - .14, 0), (tR2 + .20, -.27), (tR2 + .42, -.22), (tR2 + .66, -.27), (tF4 + .3, 0)]
gang = lambda u: P.swing(u, ARM) + (P.swing(u, LOOKS) if u < gMan + .2 else 0)
slide = lambda u: 16.5 * (1 + 6.2 * max(0, u - tSlide)) * math.exp(-6.2 * max(0, u - tSlide)) if u > tSlide - 2 else 0.                     # the bought team arrives on its board
uu = np.arange(int((S1U - S0U) * HZ) + 2) / HZ + S0U; gth = A([gang(u) for u in uu]); gti = A([P.swing(u, TILT) for u in uu]); gz = A([P.swing(u, RISE) for u in uu]); sh = A([P.swing(u, SHOVE) for u in uu])
XX = X0[None] + SG[None] * sh[:, None]; sl = A([slide(u) for u in uu]); push = -np.gradient(np.gradient(sl)) * HZ * HZ / LW_ * .42
SPEC = dict(t0=S0U, t1=S1U, X=XX, L=LW_, hp=HP, P=1.25, A=deg(17), seed=5, hero=dict(x=0, L=KG * LG, hp=KG * HP, th=np.where(uu > gLand + .5, gth, 0.)), push=push,
            K=[(0, .35), (gGo - .1, .35), (gGo + .3, .02), (tF2, .02), (tF2 + 1.5, .3), (99, .35)], nerve=[(gGo, 0), (gGo + .1, 3.4), (tF2 - .2, 3.4), (tF2, 0)], calm=[(0, .6), (gGo, .6), (gGo + .1, .05), (tF2, .05), (tF2 + 1, 1.2), (99, 1.2)], hurt=[(gGo, 0), (gGo + .05, 1.), (tF2, 1.), (tF2 + .5, .15), (99, .15)],
            look=[(gHappy + .5, tF5 - .3, deg(20))], stop={ONE: gStop})
SIM = P.bake('wavelength', SPEC); TH = SIM['th'].astype(float); n_ = min(len(TH), len(uu)); TH, XX, gth, gti, gz, uu = TH[:n_], XX[:n_], gth[:n_], gti[:n_], gz[:n_], uu[:n_]
XT, ZT = P.tip(XX, TH, 1., LW_, HP, BODY[0]); GX, GZ = P.tip(0., gth, KG, LG, HP, BG[0], gti, gz)
ON = np.ones(XT.shape); ON[uu > gStop + .75, ONE] = 0; GON = (uu > gLand + .3)[:, None] * 1.
J = lambda u: (max(0., min(n_ - 1.001, (u - S0U) * HZ)))
def get(q, u): j = J(u); i = int(j); return q[i] + (q[i + 1] - q[i]) * (j - i)
# ---------------------------------------------------------------- his place in the frame, and the light
WIDE = .7; cam(-9, WIDE, .5, d=0); cam(tF1, 1.78, .5, d=0); cam(tW, WIDE, .5, d=0); cam(tIn, 1.78, .5, d=0); cam(tBuild - .1, WIDE, .5, d=.75); cam(tF2, 1.78, .5, d=0); cam(tGreen, WIDE, .5, d=0); cam(tF3, 1.78, .5, d=0); cam(tUp, WIDE, .5, d=0); cam(tF4, 1.78, .5, d=0); cam(tFire, WIDE, .5, d=.75); cam(tF5, 1.78, .5, d=0); cam(tLast, WIDE, .5, d=0)
NIGHT = .85; LIGHT = [(-9., NIGHT, 0), (tF1, 0., 0), (tW, NIGHT, 0), (tIn, 0., 0), (tBuild - .05, NIGHT, .6), (tF2, 0., 0), (tGreen, NIGHT, 0), (tF3, 0., 0), (tUp, NIGHT, 0), (tF4, 0., 0), (tFire + .05, NIGHT, .6), (tF5, 0., 0), (tLast, NIGHT, 0)]
def lit(T):
    v = 0.; T = round(T * F) / F + 1e-6
    for t, x, d in LIGHT:
        if T >= t: v = v + (x - v) * (ease((T - t) / d) if d else 1.)
    return v
M.lit = lit
for a, b in ((-1, tF1), (tW, tIn), (tBuild, tF2), (tGreen, tF3), (tUp, tF4), (tFire, tF5), (tLast, 99)): V.CAPY.append((a, b, 580.))
# ---------------------------------------------------------------- the board lies on the top edge of his picture, whatever the camera does
def stage(T, k=1., x=0.):
    v = V.view(T); s = v[1, 1]; z = s / WIDE; y = v[1, 2] - 52 * z; return P.Stage((0, 0, (1920 - y) / 200), k * z, x)
TOP = 8.05                                                                  # the paper melts away under the captions
def scene(a, b):
    def d(f):
        def g(c, t): T = max(a, min(c.T, b - 1e-4)); c.T < b and f(c, T)
        g.__name__ = f.__name__; shot(a, b)(g); return f
    return d
def crowd(c, st, u, al=1., skip=(), aw=None, only=None):
    th, X = get(TH, u), get(XX, u); aw = np.ones(N) if aw is None else aw
    for i in np.argsort(-np.abs(X)):
        p = 1. if i != ONE else (1 - seg(u, gStop + .75, .8))
        if p > 0 and i not in skip and aw[i] * al > .02: P.metronome(c, st, X[i], float(th[i]), L=LW_, hp=HP, body=BODY, a=aw[i] * al, p=p)
def paper(c, st, u, v=1.5, al=.92, aw=None, green=1., top=TOP, w=14, gw=22):
    tp = top / st.k * (1 if st.k >= 1 else 1); aw = np.ones(N) if aw is None else aw
    P.lines(c, st, XT, ZT, u - S0U, v=v, top=tp, w=w, a=aw * al, on=ON); green > 0 and P.lines(c, st, GX[:, None], GZ[:, None], u - S0U, v=v, top=tp, col=GRN, w=gw, a=green, on=GON, relax=.35, zt=KG * (LG + HP))
def green(c, st, u, a=1.): u >= gGuy - .2 and P.metronome(c, st, 0, float(get(gth, u)), k=KG, L=LG, hp=HP, col=GRN, w=11, marks=7, body=BG, tilt=float(get(gti, u)), z=float(get(gz, u)), a=a)
# ---------------------------------------------------------------- 1  the wild one among the calm ones
@scene(-1, tF1)
def wild(c, T): u = U(T); st = stage(T); paper(c, st, u); crowd(c, st, u); green(c, st, u); P.board(c, st)
# ---------------------------------------------------------------- 2  two wavelengths
@scene(tW, tIn)
def waves(c, T):
    u = U(T); st = stage(T, 1.12, 1.45); f = 1 - .84 * ease((T - at('average human', 1) + .3) / .5); aw = np.full(N, f); aw[5] = 1.; v = 1.2
    paper(c, st, u, v=v, aw=aw); crowd(c, st, u, aw=aw); green(c, st, u); P.board(c, st)
    for tb, Pd, x, col, X_, Z_, z0 in ((at('average human', 1) + .1, 1.25, 3.85 + 1.125 - 1.125, WH, XT[:, 5], ZT[:, 5], HP + LW_), (at('same wavelength') + .05, 2.2, 2.62, GRN, GX, GZ, KG * (LG + HP))):
        e = ease((T - tb) / .45)
        if e > 0:
            tk = U(tb) - .25; ks = np.arange(int(J(tk - Pd * 1.2)), int(J(tk))); k1 = ks[np.argmax(X_[ks])] / HZ + S0U; z1 = z0 + v * (u - k1); z2 = z1 + v * Pd * e; q = st.px(c, [(x - .12, 0, z1), (x + .06, 0, z1), (x + .06, 0, z2), (x - .12, 0, z2)]); c.pen(q[:2], col, 12, 1, 5); c.pen(q[1:3], col, 12, 1, 6); c.pen(q[2:], col, 12, 1, 7)
# ---------------------------------------------------------------- 3  you do not build it, it arrives
@scene(tBuild, tTeam)
def inherit(c, T):
    u = U(T); st = stage(T); x = slide(u); sx = min(0., x - 7.6 - 1.15); p = ease((T - tBuild - .25) / 1.25)
    if sx > -9: s1 = P.Stage(st.o, st.k, -sx); th = deg(17) * math.sin(2 * math.pi * (T - tBuild - 1.5) / 1.25) * ease((T - tBuild - 1.45) / .5); P.metronome(c, s1, 0, th + .16 * min(0, sx) * 0, L=LW_, hp=HP, body=BODY, p=p); P.board(c, s1, -1.1 * ease((T - tBuild) / .4), 1.1 * ease((T - tBuild) / .4))
    if x < 16: s2 = P.Stage(st.o, st.k, -x); paper(c, s2, u); crowd(c, s2, u); P.board(c, s2, -7.6, 7.6)
# ---------------------------------------------------------------- 4  a good team; a new boss comes in
@scene(tTeam, tF2)
def team(c, T): u = U(T); st = stage(T, lerp(1, .82, ease((T - gGo - .6) / 3.))); paper(c, st, u); green(c, st, u) if u < gLand - .05 else None; crowd(c, st, u); green(c, st, u) if u >= gLand - .05 else None; P.board(c, st, -9, 9)
# ---------------------------------------------------------------- 5  what it carries; 6  why should they
@scene(tGreen, tAsk)
def risk(c, T): u = U(T); st = stage(T, 1.45); paper(c, st, u, al=.4, green=.5); crowd(c, st, u, .5); green(c, st, u); P.board(c, st)
@scene(tAsk, tF3)
def why(c, T): u = U(T); st = stage(T, 1.45, .75); aw = np.full(N, .4); aw[ONE] = 1; paper(c, st, u, al=.4, green=.5, aw=aw); crowd(c, st, u, aw=aw); green(c, st, u); P.board(c, st)
@scene(tUp, tF4)
def reach(c, T):
    u = U(T); st = stage(T, 1.12); crowd(c, st, u, .75); r = KG * LG + .35; h = KG * HP; f = lambda a: (r * math.sin(a), 0, h + r * math.cos(a)); q = st.px(c, [f(a) for a in np.linspace(deg(-60), deg(60), 60)]); [c.pen(q[i:i + 3], WH, 8, 1, i) for i in range(0, 58, 4)]; green(c, st, u); P.board(c, st)
    e = seg(T, at('upside') - .1, .4); c.words('UPSIDE', st.px(c, [(1.6, 0, 4.9), (4.4, 0, 4.9), (4.4, 0, 4.1), (1.6, 0, 4.1)]), e, GRN, fit=True); e = seg(T, tR2 - .1, .35); c.words('RISK', st.px(c, [(-4.2, 0, 4.9), (-1.9, 0, 4.9), (-1.9, 0, 4.1), (-4.2, 0, 4.1)]), e, RED, fit=True)
# ---------------------------------------------------------------- 7  one line ends
@scene(tFire, tF5)
def fire(c, T): u = U(T); st = stage(T); paper(c, st, u); crowd(c, st, u); green(c, st, u); P.board(c, st)
@scene(tLast, 99)
def last(c, T): u = U(T); st = stage(T); paper(c, st, u); crowd(c, st, u); green(c, st, u); P.board(c, st)
