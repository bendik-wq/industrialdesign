"""maths: "23,000 clinics. I only need 150."
The plus sign carries it. It hangs on one clinic; that clinic is one of 150, those are a corner of 23,000; the same plus does the sum; and when the whole office has been taken away it is all that is left (last picture = first picture, so it loops).
Drawn with ../lab/blend_ink.py. Models: $BPY ../lab/blend_ink_models.py; $BPY ../longform/sims/blend_ink_maths.py"""
import math, zlib
from vert import *
from motion import *
from vert import at, end                                                   # reel second he says something (motion has its own at)
import motion as M, blend_ink as B, flow
pi = math.pi
def act(t0, t1, cut_in=False, dark=.55, at_=None, blur=0, **k):
    """a shot that may begin and end exactly on a cut: the room dims just before it, the ink is there from the first frame and gone with the last. The room behind goes black in `dark` seconds from at_ (only he and the drawing are left). blur = extra shutter steps for fast ink"""
    a = (t0 - (.45 if cut_in else .1)) if at_ is None else at_; M.ROOM.append((a + dark, t1 + .2, lambda T: dict(peel=1.)))
    def d(f):
        h = lambda c, t: (f(c, c.T), c.void(ease((c.T - a) / dark))) if t0 - 1e-3 <= c.T < t1 else None
        h.__name__ = f.__name__; h.__module__ = f.__module__; shot(t0 - (.45 if cut_in else 0), t1, **k)(flow.shutter(blur)(h) if blur else h); return f
    return d
def drop(T, a, d=.42, h=9.):
    """falls from h, lands at a, one small bounce -> height above its place"""
    u = (T - a + d) / d; return h * (1 - max(0, u) ** 2) if u < 1 else .30 * math.exp(-(u - 1) * 5) * abs(math.sin((u - 1) * 5.2))
sg = lambda T, a, b: cl((T - a) / (b - a)); lx = lambda ax: lambda m: (m.V[m.C[m.Cp[:-1]], ax] - m.lo[ax]) / (m.hi[ax] - m.lo[ax] + 1e-6)
# ================================================================ 1  one clinic, 150 clinics, 23,000 clinics: one camera move
ry = np.random.default_rng(7); NX, NY, GX, GY = 200, 115, 6.6, 8.4; ME = 100; LOD = ('clinic', 'clinic_mid', 'clinic_far')
FLD = np.stack([(np.arange(NX)[None] - ME) * GX + ry.uniform(-.35, .35, (NY, NX)), np.arange(NY)[:, None] * GY + ry.uniform(-.8, .8, (NY, NX)), np.zeros((NY, NX))], -1).reshape(-1, 3); YAW = ry.uniform(-.05, .05, len(FLD)); FLD[ME] = 0; YAW[ME] = 0
COL_, ROW_ = np.tile(np.arange(NX) - ME, NY), np.repeat(np.arange(NY), NX); MINE = (COL_ >= -5) & (COL_ <= 4) & (ROW_ < 15)     # ten streets of fifteen: 150 you can count
T_NEED, T_100, T_150, T_23 = at('I only need'), at('a hundred', after=at('I only need')), at('150'), at('There are over'); CUT1 = 6.38; OUT1 = 9.80
RW = np.random.default_rng(5).uniform(0, .22, len(FLD)); D_ME = np.hypot(COL_ * 1.1, ROW_)
@act(-1, OUT1, at_=T_NEED - .8, dark=.9)
def one_to_all(c, T):
    a = ease((T - T_NEED + .25) / 1.75); b = ease((T - T_23 + .1) / 2.1); d = math.exp(lerp(lerp(math.log(14.), math.log(96), a), math.log(330), b)) * (1 - .035 * math.sin(pi * cl(T / 3.2) / 2))
    B.aim(c, (-3.3 * a, 0, 2.92 * (1 - a)), d, lerp(lerp(-.09, .56, a), .60, b), 0, lerp(lerp(4.62, 1.15, a), .15, b)); fog = (80 + 300 * b, 480 + 750 * b, .5 + .1 * b)
    t_on = np.where(ROW_ < 10, T_100 - .3 + .42 * D_ME / 12, T_150 - .05 + .05 * (ROW_ - 10)) + RW * .5; t_on[ME] = -9; on = np.clip((T - t_on) / .26, 0, 1); I = []
    k = MINE & (on > 0)
    if a > 0: g = on[k] * ease((T - T_NEED - .2) / .7); B.pools(c, FLD[k] + (0, -1., 0), 5.5, GRN, .42 * g)
    if b > 0 or T > T_23 - .2:                                             # and now all the others
        r = np.clip((T - T_23 + .05 - (FLD[:, 1] + np.abs(FLD[:, 0]) * .5) / 760.) / .3, 0, 1); r[MINE] = 0; I += B.crowd(c, FLD, LOD, YAW, p=r, dim=.9, fog=fog, near=(26., 90., 300.))[0]; B.draw(c, I, w=15, fog=fog, wmin=4.6)
    gr = ease((T - T_NEED - .1) / .5); P = FLD[k].copy(); P[:, 2] -= 5 * (1 - np.array([back(v, 1.6) for v in on[k]])); J = B.crowd(c, P, LOD, YAW[k], near=(30., 100., 900.), pc={n: mix(WH, GRN, gr) for n in ('walls', 'door', 'knob', 'frame', 'bars', 'roof_l', 'roof_r', 'step', 'step2', 'window')}, tint=.4 * gr, w=1.2, fog=(1e4, 2e4, 1.), mark=.45, wmark=60, p=np.minimum(1, on[k] * 3))[0]
    n_ = ease((T - T_23 - .42) / .55)                                      # the number the whole reel is about, written across the sky above them
    if n_ > 0: c.words('23,000', [(330, 470), (1830, 470), (1830, 890), (330, 890)], n_, WH, fit=True)
    go = ease((T - T_NEED - .02) / .42)                                    # the sign is wiped off before we leave
    if go < 1: J += [B.item('billboard', p=ease((T + .35) / .6) * (1 - go))]
    B.draw(c, J, w=lerp(16, 15, a), wmin=6.5, key='mine')
    if go < 1: q = c.px([(x * 2.2, .42, 5.35 + z * .66) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]); c.words('$100M', q, 1., GRN, fit=True, e=go)
cam(0, 1.02, d=0); cam(T_NEED - .2, .84, d=2.); cam(CUT1, .84, d=0); cam(OUT1, S0, d=0)
# ================================================================ 2  whatever the industry: the clinic comes apart and goes back together as a garage, then a cafe
N1, N2, N3 = at('no matter'), at('industry'), at('you go into'); OUT2 = 14.06
@act(N1 - .35, OUT2, blur=3)
def any_industry(c, T):
    B.aim(c, (0, 1.6, 1.75), 13.4 - .6 * ease((T - N1) / 2.4), .30, 0, 4.65); yaw = -.42 + .34 * math.sin((T - N1) * .9)
    k1 = ease((T - N1 - .02) / .42) * (1 - ease((T - N2 + .28) / .42)); u1 = sg(T, N1 + .3, N2 - .0); k2 = ease((T - N3 + .06) / .30) * (1 - ease((T - N3 - .40) / .33)); u2 = sg(T, N3 + .06, N3 + .55); sw = N3 - .06
    a, b, u, k = ('kit_clinic', 'kit_garage', u1, .62 * k1) if T < sw else ('kit_garage', 'kit_cafe', u2, .6 * k2); A, C = B.swap(a, b, u, k, yaw=yaw, roll=dict(roof_a=.6435, roof_b=-.6435) if T < sw else {})
    B.draw(c, [B.item(n, rot=(0, 0, yaw), parts=q, p=ease((T - N1 + .4) / .4)) for n, q in ((a, A), (b, C)) if any(v is not None for v in q.values())], w=16, wmin=4.6)
cam(N1 - .7, .95, d=.8); cam(OUT2, S0, d=0)
# ================================================================ 3  behind the doors: 50, 60, 70, one on each floor, waiting
OWN, CUT3, RET = at('owned by'), 20.73, at('retire'); FL = [(at('50'), '50'), (at('60'), '60'), (at('70'), '70')]; SHP = 2.35; T_OPEN = at('year olds') + .12
@act(OWN - .98, CUT3, blur=3)
def tall_house(c, T):
    B.aim(c, (0, 1.7, 3.4), 18.6 - 1.2 * ease((T - T_OPEN) / 2.8), .125, .10 * math.sin((T - OWN) * .55), 3.75); it = []; L = []; N = []; z = -.35; st = B.model('storey')
    for k, (a, s) in enumerate(FL):
        a += .04; ld = OWN - .14 if k == 0 else a                                 # the ground floor is there first and gets its number on the word
        if T < ld - .46: continue
        h = drop(T, ld, .46, 13.); z0 = z + k * SHP; op = 1.95 * B.sst((T - T_OPEN - .13 * k) / .8); F_ = {q: B.mat(rot=(0, 0, g * op), piv=st.piv[st.names.index(q)]) for q, g in (('front_l', -1), ('front_r', 1))}; f = 1 if k % 2 else -1; glow = ease((T - RET - .02 - .09 * k) / .3)
        it.append(B.item('storey', pos=(0, 0, z0 + h), parts=F_, seed=k * 5, hide=() if op > .02 else ('clock',)))
        if op > .02:
            ro = .13 * math.sin((T - T_OPEN) * 2 * pi / 1.5 + k * .9) * (1 - .85 * glow); it.append(B.item('rocker', pos=(f * .5 + 1.5 * ro * f, 1.75, z0), rot=B.rot3(0, 0, 0 if f > 0 else pi) @ B.rot3(0, ro, 0), scale=.94, w=.9, seed=k * 3)); L.append(B.lamp(c, (-f * 1.8, .9, z0 + 1.9), 2.8, GRN, .5 * glow, room=k == 1))
        for ch, g in zip(s, (-1, 1)):                                        # the number is painted across the two doors and opens with them
            R = F_['front_l' if g < 0 else 'front_r']; N.append((ch, np.array([(x * .62 + g * .56, -.12, q * .72 + 1.2) for x, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))]) @ R[:, :3].T + R[:, 3] + (0, 0, z0 + h), a - .1 if k == 0 else -9))
    top = FL[-1][0] + .2
    if T > top - .42: it.append(B.item('cap', pos=(0, 0, z + 3 * SHP - .1 + drop(T, top, .42, 10.))))
    if it: B.draw(c, it, w=14, lamps=L)
    eye = c.oP + (c.cp - c.oP) @ c.oR
    for ch, P, tw in N:
        if np.cross(P[1] - P[0], P[3] - P[0]) @ (eye - P[0]) < 0: c.words(ch, c.px(P), ease((T - tw) / .25), WH, fit=True)
cam(OWN - 1.05, .84, d=.9); cam(CUT3, S0, d=0)
# ================================================================ 4  paint the picture: it is a flat drawing until you look at it for a moment. Then it is a place
CUT4 = 27.86; TP = at('painting that'); TW = at('but you', after=TP); EA = np.array((0, 2.4, 4.75)); PW, PH_ = 6.7, 4.7
TIP = [(-.2, (7.5, -7.)), (.16, (-3.1, -.35)), (.52, (3.1, -.3)), (.62, (.7, 1.2)), (.74, (1.4, 1.75)), (.86, (2.1, 1.2)), (.98, (1.4, .55)), (1.10, (-2.9, -1.35)), (1.34, (2.9, -1.4)), (1.44, (-1.75, -1.1)), (1.64, (-1.1, 1.1)), (1.76, (-2.3, .9)), (1.86, (.3, .8)), (1.98, (0, -.4)), (2.18, (1.9, -.9)), (2.3, (1.2, -.2)), (2.75, (8, -9.))]
def cat(P, u): P = np.asarray(P, float); n = len(P) - 1; i = min(n - 1, int(u * n)); f = u * n - i; p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]; return .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
@act(TP - .75, CUT4, blur=3)
def paint_it(c, T):
    t = T - TP; o = ease((T - TW + .15) / 1.35); arr = back((t + .72) / .5, .8); B.aim(c, EA + (0, 0, .1), lerp(14.6, 11.6, o), lerp(0, .06, o), .36 * o, lerp(4.75, 4.7, o)); E = EA + (0, 0, -11 * (1 - arr)); s = lambda a, b: cl((t - a) / (b - a))
    B.draw(c, [B.item('easel', pos=E)], w=15, key='e'); q = c.px([E + (x * PW / 2, .0, z * PH_ / 2) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    c.fill(q)
    with B.window(c, q):
        c.path([E + (x, 42, -2.9 + .2 * math.sin(x * .3 + T)) for x in np.linspace(-26, 26, 30)], WH, 34, s(.16, .5)); c.path([E + (x, 20, -2.6 + .22 * math.sin(x * 1.1 + T * 1.6)) for x in np.linspace(-3, 9.5, 40)], WH, 19, s(1.12, 1.34)); c.path([E + (x, 12, -2.2 + .12 * math.sin(x * 1.7 + T * 1.9 + 2)) for x in np.linspace(-9, -3.5, 24)], WH, 16, s(1.1, 1.3)); g = ease((T - TW - .1) / .7)
        B.draw(c, [B.item('sun', pos=E + (4.2, 34, 3.6), scale=2.5, p=ease(s(.58, 1.0)), w=2.6, tint=.7 * g), B.item('island', pos=E + (.2, 5.2, -1.75), scale=(1.0, 1., .8), p=s(1.1, 1.36)), B.item('palm', pos=E + (-2.3, 6.2, -1.78), rot=(.02 * math.sin(T * 1.7), .02 * math.sin(T * 1.3), 0), scale=.92, p=s(1.4, 1.9), order=lx(2)), B.item('deckchair', pos=E + (1.15, 4.2, -1.62), rot=(0, 0, -.25), scale=1.12, p=s(1.88, 2.32), order=lx(0), w=.95)], w=14, lamps=[B.lamp(c, E + (4.2, 26, 3.2), 16, GRN, .8 * g, room=False)])
    g > .01 and c.glow(E + (1, -1, .5), 4., GRN, .3 * g)
    if t < 2.8: ts = [a for a, _ in TIP]; P = [p for _, p in TIP]; u = float(np.interp(t, ts, np.arange(len(ts)))) / (len(ts) - 1); b = cat(P, u); v = cat(P, min(1, u + .01)) - cat(P, max(0, u - .01)); B.draw(c, [B.item('brush', pos=EA + (b[0], -.5, b[1]), rot=B.rot3(.75, 0, 0) @ B.rot3(0, .62 - .25 * float(np.clip(v[0] * .6, -1, 1)), 0), scale=.95)], w=15, key='b')
cam(TP - 1.15, 1., d=.85); cam(TW - .1, .92, d=1.4); cam(CUT4, S0, d=0); cam(at('see you later') - .04, 1.9, .65, d=0)     # further right: somebody walks through the office behind him here
# ================================================================ 5  thousands, if not millions, waiting: one shop, a plain of shops, a planet of shops, and down again to a single door
PR = 105.; n_ = 1150; g_ = np.arange(1, n_) + .5; PHI = np.arccos(1 - 2 * g_ / n_); PA = g_ * pi * (3 - 5 ** .5); KIND = np.random.default_rng(9).integers(0, 3, n_ - 1); TWI = np.random.default_rng(8).uniform(-.5, .5, n_ - 1); DOOR = .3
T_TH, T_MI, T_WA, T_CO = at('there are thousands'), at('millions'), at('waiting for you'), at('contact them'); CUT5 = 39.96; KN = [T_CO - .46, T_CO - .21]
def planet(bend, turn):
    """shops spread evenly round the pole: bend 0 = flat plain, 1 = a globe -> (n, 3, 4), up"""
    r = PR / max(bend, 1e-3); s = PR * PHI; a = PA + turn; t = np.minimum(s / r, pi); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); up = d * np.sin(t)[:, None] + np.array((0, 0, 1.)) * np.cos(t)[:, None]; P = d * (r * np.sin(t))[:, None]; P[:, 2] = -r * (1 - np.cos(t)); f = np.array((0, 1., 0)) - up * up[:, 1:2]; f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-9; x = np.cross(f, up); c, q = np.cos(TWI)[:, None], np.sin(TWI)[:, None]; return np.stack([x * c + f * q, f * c - x * q, up, P], 2), up
@act(T_TH - .35, CUT5, blur=3)
def one_of_millions(c, T):
    o = ease((T - T_TH - .35) / 2.5); i = ease((T - T_WA + .25) / 1.6); d = math.exp(lerp(lerp(math.log(12.4), math.log(500), o), math.log(4.35), i)); g = cl((d - 12.4) / 427.6) ** 1.6; dist = d; it = []
    B.aim(c, np.array((0, 1.6 * (1 - o), lerp(1.75, .77, ease((T - T_WA + .6) / 1.9)))) * (1 - g) + np.array((0, 0, -PR)) * g, d, lerp(lerp(.30, .36, o), .0, i), 0, lerp(lerp(4.75, 4.7, o), 5.0, i))
    bend = ease((T - T_TH - .85) / 1.9) * (1 - ease((T - T_WA - .25) / .9)); X, up = planet(bend, .5 * ease((T - T_TH - 1.2) / 4.)); eye = c.oP + (c.cp - c.oP) @ c.oR; vis = ((eye - X[:, :, 3]) * up).sum(1) > -9; s = PHI * PR; keep = ~((s < (45 if i > .5 else 26)) & (X[:, 1, 3] < 3)) & ~((s < 60) & (i > .97) & (np.abs(X[:, 0, 3]) < 9)); X[:, :, :3] *= lerp(1, 2.05, ease((dist - 40) / 250))
    pp = np.clip((T - T_TH - .2 - s / 330.) / .3, 0, 1) * vis * keep; pp = pp * pp * (3 - 2 * pp); X[:, :, :3] *= (.3 + .7 * pp)[:, None, None]; gone = np.linalg.norm(eye - X[:, :, 3], axis=1); fast = np.clip((gone - 55) / 90, .0, 1) if (.02 < i < .9 or .15 < o < .95) else np.ones(len(s)); fast = np.where(X[:, 1, 3] > 6, 1, fast)
    for j, (a, b) in enumerate((('clinic_mid', 'clinic_far'), ('garage_mid', 'shop_far'), ('cafe_mid', 'shop_far'))): q = KIND == j; it += B.crowd(c, X[q][:, :, 3], (a, b), mats=X[q], near=(110., 2000.), p=pp[q], dim=fast[q], seed=j, fog=(500, 2000, .5))[0]
    mine = ease((bend - .2) / .5) * (1 - ease(i / .35))                    # the green ones from the start of the film: this is how few they are
    if mine > .01: q = (s > 20) & (s < 44); it += B.crowd(c, X[q][:, :, 3], ('clinic_mid', 'clinic_far'), mats=X[q], near=(110., 2000.), p=pp[q], seed=5, fog=(5000, 9000, 1.), w=1.5, tint=.5 * mine, pc={n: mix(WH, GRN, mine) for n in ('walls', 'door', 'knob', 'frame', 'bars', 'roof_l', 'roof_r', 'step', 'step2', 'window')})[0]
    if bend > .12: r = PR / bend; it.append(B.item('globe', pos=(0, 0, -r - .15), scale=r))
    lp = []; near_ = i > .4
    if i <= .02: it.append(B.item('kit_cafe', rot=(0, 0, -.3 * (1 - ease((T - T_TH) / 1.2))), p=ease((T - T_TH + .4) / .45)))
    else:                                                                   # the shop at the top of the world has a proper door by now
        kn = [T - k for k in KN]; sw = -1.0 * ease((T - KN[0] + .42) / .3) if T < KN[0] else -.7 * math.sin(pi * cl(kn[0] / (KN[1] - KN[0]))) ** .8 if T < KN[1] else 0.; op = 1.4 * B.sst((T - T_CO + .10) / .40); sh = sum(math.exp(-k * 13) * math.sin(k * 60) for k in kn if k > 0) * .05
        m = B.model('bigdoor'); leaf = B.mat(rot=(0, 0, op), pos=(sh, 0, 0), piv=m.piv[m.names.index('leaf')]); H4 = lambda A: np.vstack([A, (0, 0, 0, 1)]); pt = dict(leaf=leaf, knob=leaf, slot=leaf, boss=leaf, ring=(H4(leaf) @ H4(B.mat(rot=(sw, 0, 0), piv=(0, -.16, 3.72))))[:3]); it.append(B.item('bigdoor', scale=DOOR, parts=pt, pc=dict(knob=GRN)))
        if op > .02: g = min(1, op); lp = [B.lamp(c, (0, 1.0, .9), 2.2, GRN, 1.0 * g)]; c.rays((0, 1.0, .9), .45 * g); c.fill(c.px([(x * DOOR * 1.49, .1, z * DOOR) for x, z in ((-1, 4.96), (1, 4.96), (1, .04), (-1, .04))]), mix(CARD, GRN, .62 * g)); it.append(B.item('stander', pos=(.06, .62, 0), scale=.52, w=1.1))
    B.draw(c, it, w=16, fog=(500, 1500, .5), wmin=lerp(4.6, 6.2, o * (1 - i)), lamps=lp, tol=.012 if near_ else .03, wmax=lerp(2.2, 1.12, i))
cam(T_TH - .75, .95, .5, d=.85); cam(T_TH + .5, .84, d=2.); cam(T_WA - .2, 1.0, d=1.6)
# ================================================================ 6  humans are a knot; business is a line
T_BUT, T_SI, CUT6 = at('but business'), at('simple'), 43.71
def knot(u, t): a = u * 2 * pi; w = np.sin(pi * u) ** .35; return np.stack([w * (1.9 * np.sin(3 * a + .4) + 1.0 * np.sin(5 * a + 1.1 + .25 * np.sin(t))), w * (1.3 * np.cos(4 * a) + .6 * np.sin(7 * a + t * .3)), w * (1.5 * np.sin(4 * a + .9 + .2 * np.cos(t * .8)) + .8 * np.cos(6 * a + 2))], 1)
@act(CUT5, CUT6)
def knot_line(c, T):
    B.aim(c, (0, 2, 5.05), 14, .0, .05 * math.sin(T), 5.4); u = np.linspace(0, 1, 700); g = lerp(.12, 1, out((T - CUT5 + .15) / 1.3, 2)); e = ease((T - T_BUT) / (T_SI + .12 - T_BUT)); tw = .5 * math.exp(-max(0, T - T_SI - .05) * 5) * math.sin(max(0, T - T_SI - .05) * 26) * np.sin(pi * u) * (T > T_SI + .05); P = knot(u * g, T) * (1 - e) + np.stack([(u - .5) * 8.6, 0 * u, 0 * u], 1) * e; P[:, 2] += tw * .5
    B.draw(c, [B.item('strand', verts=B.along('strand', P + (0, 2, 5.05), lerp(.17, .13, e)), col=mix(WH, GRN, ease((T - T_SI + .2) / .35)))], w=16)
cam(CUT5, 1.1, d=0); cam(CUT6, S0, d=0)
# ================================================================ 7  a sum in houses, written the way you did it at school
RZ = (6.05, 4.25, 1.75); HX = lambda n, i: 2.5 - 1.66 * i; HS = .36; CUT7, OUT7 = 46.00, 49.62
A2, PL, B2, EQ, F4 = at('two plus two'), at('plus', after=46), at('two', nth=1, after=46), at('equals', after=46), at('four'); A1, B1, R2 = at('one plus one'), at('one', nth=1, after=at('four')), at('two', after=at('one plus one'))
A1 = B1 = R2 = 99.                                                        # one sum is enough: the four stays up while he says the second one
def jump(T, a, d, p, q, h): u = cl((T - a) / d); return np.asarray(p, float) * (1 - u) + np.asarray(q, float) * u + (0, 0, 4 * h * u * (1 - u))
@act(CUT7, OUT7, cut_in=True, blur=3)
def the_sum(c, T):
    B.aim(c, (.4, 1.5, 4.4), 14.4, .0, .05 * math.sin((T - 47) * .7), 4.55); it = []; J4 = F4 - .22; BK = A1 - .12
    for k, (a, r, i) in enumerate([(CUT7 + .2, 0, 0), (CUT7 + .36, 0, 1), (B2 - .04, 1, 0), (B2 + .07, 1, 1)]):       # two and two; they jump over the line: four; then one and one: two
        if T < a - .34: continue
        P0 = np.array((HX(2, i), 1.5, RZ[r] - .62)); P1 = np.array((HX(4, k), 1.5, RZ[2] - .3)); j = J4 + .05 * (3 - k); tl = [a, j + .3]
        if T < j: P = P0 + (0, 0, drop(T, a, .34, 7.))
        elif T < BK: P = jump(T, j, .3, P0, P1, .9)
        elif i == 1: P = P1 + np.array((-1, 0, 0)) * 11 * into((T - BK - .04 * k) / .36, 2)
        else:
            P2 = P0 + (0, 0, 0); P3 = np.array((HX(2, r), 1.5, RZ[2] - .3)); a2 = (A1 - .16, B1 - .22)[r]; a3 = R2 - .24 + .05 * r; P = jump(T, a2, .26, P1, P2, .7) if T < a3 else jump(T, a3, .28, P2, P3, .8); tl += [a2 + .26, a3 + .28]
        sq = 1.
        for q in tl:
            if T >= q: sq = 1 - .13 * math.exp(-(T - q) * 11) * math.cos((T - q) * 26)
        it.append(B.item('kit_clinic', pos=P, rot=(0, 0, .16), scale=(HS * (2 - sq), HS, HS * sq), hide=('floor',), w=.95, seed=k * 11))
    ps = back((T - PL + .1) / .32, 1.7)
    if ps > 0: it.append(B.item('sign', pos=(-3.55, 1.4, RZ[1]), rot=(0, 0, (1 - ps) * 2.5), scale=1.55 * ps))
    B.draw(c, it, w=14); c.path([(-4.3, 1.4, 3.18), (4.3, 1.4, 3.18)], WH, 17, ease((T - EQ + .08) / .3))
    def num(ch, a, b, z, col=WH, s=1.45):
        if a <= T < b + .25: c.say(ch, (4.0, 1.4, z), s, ease((T - a) / .2), col, e=ease((T - b) / .2))
    num('2', A2 - .05, A1 - .1, RZ[0]); num('2', B2 - .02, B1 - .2, RZ[1]); num('4', F4 - .02, A1 - .05, RZ[2] + .35, GRN); num('1', A1 + .05, 99, RZ[0]); num('1', B1, 99, RZ[1]); num('2', R2 - .02, 99, RZ[2] + .35, GRN)
cam(CUT7, .92, d=0); cam(OUT7, S0, d=0)
# ================================================================ 8  then the clever people arrive
AR, SM, IN_, FALL = at('arithmetic'), at('smarts'), at('came into business'), at('fucked'); CUT8 = 59.20
BLD = dict(calc=AR - .1, foot=AR + .32, post=AR + .46, cog1=AR + .60, cog2=AR + .74, plank1=AR + 1.02, boiler=SM - .12, pipes=SM + .1, plank2=SM + .42, chart=SM + .68, foot2=SM + .92, cog3=SM + 1.06, plank3=IN_ + .02, funnel=IN_ + .2, spring=IN_ + .36, bulb=IN_ + .54)
@act(AR - .75, CUT8, blur=2)
def smarts(c, T):
    g = ease((T - AR) / 3.4); zb = 1.85; B.aim(c, (0, 2, zb), lerp(11.8, 15.6, g), .03, .06 * math.sin((T - AR) * .6), lerp(3.2, 1.98, g)); arr = back((T - AR + .72) / .4, 1.1); S = np.array((0, 2., zb - 7 * (1 - arr))); m = B.model('machine'); s0 = SM + .5; sw = .03 * max(0, T - s0) * math.sin((T - FALL) * 2 * pi / .95) if T < FALL else 0.; pt, pp = {}, {}; tau = max(0, T - FALL) * 1.15; sh = np.eye(4); sh[0, 2] = sw
    for i, n in enumerate(m.names):
        a = BLD[n]; v = back((T - a) / .34, 1.2)
        if T < a: pt[n] = None; continue
        X = np.eye(4)
        if n.startswith('cog'): N_ = {'cog1': 10, 'cog2': 7, 'cog3': 11}[n]; tu = 2 * pi / N_ * (0 if T >= FALL else -round((FALL - AR) * N_ * .16) * (1 - ease((T - AR - .5) / (FALL - AR - .5)))) * (-1 if n == 'cog2' else 1); X[:3] = B.mat(rot=(0, tu, 0), piv=m.piv[i])
        if T < a + .4: X[:3, 3] += np.array(((1 if m.piv[i][0] > 0 else -1) * 1.2, -.4, 3.2)) * (1 - v)
        pt[n] = (sh @ X)[:3]; pp[n] = ease((T - a) / .28)
    B.draw(c, [B.item('slab', pos=S), B.item('machine', pos=S, t=tau, parts=pt, pp=pp)], w=14.5)
    if arr > .5: c.words('2 + 2 = 4', c.px([S + (x * 2.4, -.77, -.525 + z * .43) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]), ease((T - AR + .5) / .45), GRN, fit=True)
cam(AR - 1.1, .95, d=.85); cam(AR + .5, .84, d=3.); cam(CUT8, S0, d=0)
# ================================================================ 9  "it's minus": the office itself is taken away, panel by panel, until one white pillar is left; it lies down and is a minus. "it's addition": a second one drops across it. That's it: the sign from the first picture
T_EZ, T_MIN, T_ADD, T_IT = at('simple', after=58), at('minus'), at('addition'), at("that's it"); PT = T_MIN - .46; T_OFF = T_EZ + .02; HANG = 4.5; BAR = (900., 276.); CELL = 420.; _P = {}
def panels():
    """the set cut into panels: [(layer, quad on the plate, order 0..1, seed)], far and high ones first, the pillar kept apart"""
    if 'p' not in _P:
        O = M.office(); o = []; k = O.k
        for li, l in enumerate(O.L):
            if l['name'] == 'pillar': _P['pillar'] = l; continue
            P = l['poly']; x0, y0 = np.maximum(P.min(0), (-650, -1050)); x1, y1 = np.minimum(P.max(0), (5300, 4640)); nx, ny = max(1, round((x1 - x0) / 900)), max(1, round((y1 - y0) / 760)); al = l['tex'][..., 3]
            for i in range(nx):
                for j in range(ny):
                    q = np.array([(x0 + (x1 - x0) * (i + a) / nx, y0 + (y1 - y0) * (j + b) / ny) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]); t = np.int32(np.clip(q * k + 180, 0, (al.shape[1] - 1, al.shape[0] - 1))); s_ = al[t[0, 1]:t[2, 1], t[0, 0]:t[2, 0]]
                    if s_.size and (s_ > 100).mean() > .04: o.append((li, l, q, (q[:, 0].mean() - 2300) / 2300, (q[:, 1].mean() - 2300) / 2300, len(o)))
        r = np.random.default_rng(4).random(len(o)); key = np.argsort(np.argsort([-.9 * a[3] + .25 * a[4] + .5 * r[i] for i, a in enumerate(o)])) / (len(o) - 1); _P['p'] = [(a[1], a[2], key[i], a[5], a[3], a[4]) for i, a in enumerate(o)]       # sweeps from the right toward the pillar on the left
    return _P['p']
def set_apart(bg, ctx):
    """replaces the room by its panels while they leave. Each one swings off its hinge, turns edge on, shows its pen outline and is gone"""
    import room as R_
    T, K = ctx['T'], ctx['K']
    if T < T_OFF - .02 or R['name'] != 'maths': return bg
    h, w = bg.shape[:2]; out_ = np.zeros_like(bg); O = M.office(); F2 = np.diag([w / 2160, h / 3840, 1.]) @ M.VIEWR(T) @ np.diag([4., 4., 1.]) @ O.pose(M.SRCF(T)); C = Canvas(out_, T, K, int(T * 4) % 3); pv = np.linalg.inv(O.S)
    for l, q, o, sd, gx, gy in panels() if T < T_OFF + 1.75 else ():
        u = cl((T - T_OFF - o * 1.02) / .55)
        if u >= 1: continue
        g = np.random.default_rng(sd + 3); e = u * u * (3 - 2 * u); X = (R_.KI @ np.vstack([q.T, np.ones(4)])); X = (X / (l['n'] @ X)).T; c = X.mean(0); ax = np.array((g.uniform(-.4, .4), 1., g.uniform(-.2, .2))) if g.random() < .5 else np.array((1., g.uniform(-.4, .4), g.uniform(-.2, .2))); ax /= np.linalg.norm(ax); an = 1.62 * e * (1 if g.random() < .5 else -1); K_ = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rm = np.eye(3) + math.sin(an) * K_ + (1 - math.cos(an)) * K_ @ K_
        Y = (X - c) @ Rm.T * (1 - .25 * e) + c + np.array((gx * 5, gy * 5 - 3.5, 5.)) * e * e
        if (Y[:, 2] < 2).any(): continue
        d = F2 @ R_.KC @ Y.T; d = np.float32((d[:2] / d[2]).T); x0, y0 = np.maximum(np.floor(d.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(d.max(0)).astype(int) + 2, (w, h))
        if x1 - x0 < 1 or y1 - y0 < 1: continue
        s_ = pv @ np.vstack([q.T, np.ones(4)]); s_ = np.float32((s_[:2] / s_[2]).T); H = cv2.getPerspectiveTransform(s_, d - np.float32((x0, y0))); im = cv2.warpPerspective(l['tex'], H, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR); m = np.zeros((y1 - y0, x1 - x0), np.uint8); cen = d.mean(0); dd = d + (d - cen) / (np.linalg.norm(d - cen, axis=1, keepdims=True) + 1e-3) * (1.2 if u == 0 else .3) - (x0, y0); cv2.fillConvexPoly(m, np.int32(np.round(dd * 16)), 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255 * (im[..., 3].astype(np.float32) / 255); out_[y0:y1, x0:x1] = cv2.blendLinear(im[..., :3].copy(), out_[y0:y1, x0:x1].copy(), m, 1 - m)
        if u > .02: C.outline(d / K, tuple(v * min(1, u * 5) for v in WH), 10, 1, sd)
    bars(out_, T, K); return out_
def bar_(cx, cy, a, L, w): d = np.array((math.cos(a), math.sin(a))) * L / 2; n = np.array((-math.sin(a), math.cos(a))) * w / 2; m = np.array((cx, cy)); return np.array([m - d - n, m - d + n, m + d + n, m + d - n])        # start of the bar, its two sides, end
INKED = lambda T: ease((T - T_ADD - .10) / .5)
def bars(im, T, K):
    """the real pillar: standing, tipping over, lying as a minus, and the second one that makes it a plus"""
    k = INKED(T)
    if k >= 1: return
    O = M.office(); l = next(x for x in O.L if x['name'] == 'pillar'); P = l['poly'][[1, 0, 4, 3]]; q = M.VIEWR(T) @ np.diag([4., 4., 1.]) @ O.pose(M.SRCF(T)) @ np.vstack([P.T, np.ones(4)]); N_ = (q[:2] / q[2]).T; e = ease((T - PT) / .52); w_ = max(0, T - PT - .5); wob = .06 * math.exp(-w_ * 6) * math.sin(w_ * 20); y1 = 1920 - HANG * 200; ax = (N_[2] + N_[3] - N_[0] - N_[1]) / 2; c0, a0, L0, w0 = N_.mean(0), math.atan2(ax[1], ax[0]), np.hypot(*ax), np.hypot(*(N_[0] - N_[1])); R = bar_(lerp(c0[0], 1080, e), lerp(c0[1], y1, e), a0 * (1 - e) + wob, L0 * (BAR[0] / L0) ** e, lerp(w0, BAR[1], e)) + (N_ - bar_(*c0, a0, L0, w0)) * (1 - e); Q = [(R, e)]
    if T > T_ADD - .32: Q.append((bar_(1080, y1 - 200 * drop(T, T_ADD, .32, 12.), pi / 2, *BAR), 1.))
    s_ = np.linalg.inv(O.S) @ np.vstack([P.T, np.ones(4)]); s_ = (s_[:2] / s_[2]).T; up = lambda v, side: s_[0 + side] * (1 - v) + s_[3 - side] * v; h, w = im.shape[:2]
    for q, e in Q:                                                          # lying down it is cut from the cleanest stretch of white
        a, b, i = lerp(0, .40, e), lerp(1, .60, e), .2 * e; A0, A1, B0, B1 = up(a, 0), up(a, 1), up(b, 0), up(b, 1); src = np.float32([A0 + (A1 - A0) * i, A1 - (A1 - A0) * i, B1 - (B1 - B0) * i, B0 + (B1 - B0) * i]); x = cv2.warpPerspective(l['tex'][..., :3], cv2.getPerspectiveTransform(src, np.float32(q) * K), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); x = cv2.convertScaleAbs(x, alpha=lerp(1, 1.06, e)); m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32(np.round(q * K * 16))], 255, cv2.LINE_AA, 4); m = m.astype(np.float32) / 255 * (1 - k); im[:] = cv2.blendLinear(x, im, m, 1 - m); e > .02 and Canvas(im, T, K, int(T * 4) % 3).outline(q, tuple(v * min(1, e * 3) * (1 - k) for v in WH), 12, 1, 3)
M.HOOKS['room'].append(set_apart)
LEN = R['len']
@shot(T_EZ, 99, dim=0.)
def plus_left(c, t):
    T = c.T; k = INKED(T)
    if k <= 0: return
    z = ease((T - LEN + .46) / .40); c.cam(); s = lerp(BAR[0] / 200 / 1.04, 1.16, z); o = (0, 0, lerp(HANG, 4.66, z))     # it ends as the cross on the clinic of frame 1, same size, same place
    B.draw(c, [B.item('sign', pos=o, rot=(0, 0, .20 * math.sin((T - T_ADD - .5) * .8) * ease((T - T_ADD - .5) / .8) * (1 - z)), scale=s, p=k, tint=.35 * k)], w=lerp(27, 15, z)); c.glow((0, -.5, o[2]), 4., GRN, .4 * k * (1 - .6 * z))
cam(T_EZ - .3, 1., d=.85)
HID = flow.hide_cuts()
MUTE.append((at('Business is easy') - .3, CUT8)); MUTE.append((at('50') - .02, at('year olds')))                              # the floors carry their numbers
