"""one_email: "One cold email". The real glass wall behind him is falling on him, and he does not even look up. Why? Because of one envelope, as big as a fingernail. It jumps on the bell of a front desk, a finger flicks it to a phone, the phone falls on an answer,
the answer on two dominoes, the dominoes on the months, the months on the wall. Every thing is bigger than the last, the camera steps back at the same pace, so nobody notices until the last domino is the place he sits in. It comes down, he sits in the open door, and behind it the clinic is lit.
Technique: ../lab/chain.py. The wall: python3 ../longform/sims/chain_wall.py, then chain_wall.py dress"""
import contextlib, math, os
import numpy as np, cv2
import vert as V, motion as M, flow, chain as C, type_ink as ti
from motion import *
from chain import *
from vert import at, end, cam, CAPY, MUTE
R = V.R; END = R['len']; pi = math.pi
sm = lambda T, a, b: ease((T - a) / (b - a)) if b > a else float(T >= a)
def CUT(phrase, after=0., nth=0): """start of the clip in which he says this: the only places where the picture may jump"""; t = at(phrase, nth, after); return max(n0 / F for n0, *_ in R['seg'] if n0 / F <= t + .1)
# ---------------------------------------------------------------- times, all from his words
K1 = CUT('this was off'); K2 = CUT('Literally gave me a call, said'); K2 = at('Literally', 1) - .06; K3 = CUT('I gave him a quick'); K4 = CUT('The conversation'); K5 = CUT('It took several'); K6 = CUT("Didn't know"); K7 = CUT('I recruited'); K6b = CUT("It's not that"); K8 = at('to help') - .07; K9 = CUT('my role'); K10 = at("who's willing") - .10
WIDES = [(-9., K2), (K3, K4), (K5, K7), (K8, K9), (K10, 999.)]              # the dark stage; in between he is close, in daylight
M.lit = lambda T: 1. if any(a <= T < b for a, b in WIDES) else 0.
M.wake = lambda T, n=9: []                                                  # his hand may not bend a real wall
def scene(a, b, open_=1., fine=0):
    """a shot that starts and ends on a cut: full from its first frame, gone on its last. fine = more moments in between for fast ink"""
    def d(f):
        def g(c, t):
            T0 = round(c.T * F) / F
            if a <= T0 + 1e-4 < b: flow.still(c); f(c, T0 + (c.T - T0) * open_)
        g.__name__ = f.__name__; g = flow.shutter(fine)(g) if fine else g; g.__name__ = f.__name__; g.__module__ = f.__module__; M.SHOTS.append(dict(t0=a - .4, t1=b, fn=g, blur=False, dim=1., name=f.__name__, mod=f.__module__)); return f
    return d
for t_, s_, x_ in ((0., 1., .5), (K1, 1., .46), (at('And he literally') - .13, 1.08, .315), (K2, V.S0, .5), (K3, 1.08, .32), (K4, V.S0, .5), (K5, 1., .40), (K6, 1., .5), (K6b, .85, .43), (K7, V.S0, .5), (K8, .75, .42), (K9, V.S0, .5), (K10, .75, .41)): cam(t_, s_, x_, d=0)
cam(K3 + .22, .78, .44, d=.75)                                               # he leans in, the camera gives way: his head keeps its size
_view = getattr(V, '_view0', V.view); V._view0 = _view; tTilt = (K1 + .62, K1 + 1.42)
def view_(T):
    """after the wall: nothing but an envelope in the dark. Then the camera comes down to him"""
    v = _view(T); T0 = round(T * F) / F
    if K1 - .001 <= T0 < tTilt[1]: v = v.copy(); v[1, 2] += 1950. * (1 - ease((T - tTilt[0]) / (tTilt[1] - tTilt[0])))
    if any(a - .001 <= T0 < b for a, b in LIFTED): v = v.copy(); v[1, 2] -= LIFT_
    return v
LIFTED, LIFT_ = [(K8, K9), (K10, 999.)], 300.                               # here he sits a little higher, or the phone's own lines would lie on what stands on his shoulder
def melt_low(im, ctx):
    """where he sits higher his shirt melts into the dark instead of ending in a line"""
    T0 = round(ctx['T'] * F) / F
    if any(a - .001 <= T0 < b for a, b in LIFTED): m = ctx['matte']; K = ctx['K']; y = np.arange(m.shape[0]) / K; r = np.clip((M.H - LIFT_ - 8 - y) / 330, 0, 1); m *= (r * r * (3 - 2 * r)).astype(np.float32)[:, None]
    return im
M.HOOKS['him'].append(melt_low)
V.view = M.VIEW = view_
CAPY += [(a, b, 570) for a, b in WIDES]                                     # one height for all captions on the stage
ti.KEEP += ['My first deal', 'one cold email', 'the head office', 'front desk email', 'gave me a call', 'We\'re in business', '100% vendor finance']
def hush():
    """no caption hangs over a cut, none comes before it"""
    for a, b, ws in ti.caption_groups(R['words'], V.CEN, cuts=[q[0] / F for q in R['seg'][1:]], keep=('see you later', 'you know', *ti.KEEP)):
        for k in [q for w in WIDES for q in w if 0 < q < END]:
            if a < k < b: MUTE.append((a - .01, k - .021) if ws[0][1] > k - .13 else (k - .021, b + .01))
hush(); FL = 'chain_wall_one_email.png'
_W = {}
def wall_():
    if 'w' not in _W: _W['w'] = C.Photo(LF + '/sims/' + FL, HW, x=XW, y=YW)
    return _W['w']
# ================================================================ the last row: three months and the real wall
MO = [month(1., 0., y=.35, seed=100), month(1.72, .90, y=.35, seed=200), month(3.0, 2.46, y=.42, seed=300)]; HW, XW, YW = 4.5, 4.12, 0.
DOOR = (.4762, .6961, .822)                                                   # the open door in the wall: from the left, to, how high
FAR = dict(focus=(4.12, 0.), k=2.42, yaw=.87, dist=26., eye=5.2, at=(.55, -5.6))          # here we see all of the wall: first picture of the reel, and the moment before it falls
def cross_(a, b, p, r):
    """where the line a-b meets the line p-r, at most b"""
    d, e = b - a, r - p; k = d[0] * e[1] - d[1] * e[0]; t = 1. if abs(k) < 1e-6 else ((p[0] - a[0]) * e[1] - (p[1] - a[1]) * e[0]) / k; return a + d * min(1., max(0., t))
def wall_ink(c, E, lean, a=1., w=17.):
    """the pen goes round the slab: edge we see, its thickness, the door"""
    W = wall_(); q = lambda u, v, b=0.: E.px(W.pt((u, v), lean, b))[0][0]; ok = lambda *P: all(E.cam(W.pt(p[:2], lean, p[2] if len(p) > 2 else 0.))[0, 2] > 1. for p in P); th = W.th; col = C.hollow(WH, a); L = lambda P, w_, s: ok(*P) and c.pen(A([q(*p) for p in P]), col, w_, 1, s)
    c.fill(A([q(1, 0), q(1, 1), q(1, 1, th), q(1, 0, th)]), CARD) if ok((1, 0), (1, 1, th)) else None
    if q(.5, 1, th)[1] < q(.5, 1)[1] - 2: c.fill(A([q(0, 1), q(1, 1), q(1, 1, th), q(0, 1, th)]), CARD); L([(0, 1, th), (1, 1, th)], w * .5, 2)
    L([(1, 1, th), (1, 0, th)], w * .8, 3); L([(1, 1), (1, 1, th)], w * .8, 4); L([(0, 0), (0, 1)], w, 5); L([(0, 1), (1, 1)], w, 6); L([(1, 1), (1, 0)], w, 7)
    d0, d1, dv = DOOR; jam = [(d0, 0), (d0, dv), (d0, dv, th), (d0, 0, th)]; ok(*jam) and c.fill(A([q(*p) for p in jam]), CARD); lin = [(d0, dv), (d1, dv), (d1, dv, th), (d0, dv, th)]; ok(*lin) and q(.6, dv, th)[1] > q(.6, dv)[1] and c.fill(A([q(*p) for p in lin]), CARD); L([(d0, 0, th), (d0, dv, th)], w * .6, 11); ok(*lin) and c.pen(A([q(d0, dv, th), cross_(q(d0, dv, th), q(d1, dv, th), q(d1, 0), q(d1, dv))]), col, w * .6, 1, 12); L([(d0, dv), (d0, dv, th)], w * .6, 13); L([(0, 0), (d0, 0)], w, 14); L([(d1, 0), (1, 0)], w, 15); L([(d0, 0), (d0, dv)], w * .8, 8); L([(d0, dv), (d1, dv)], w * .8, 9); L([(d1, dv), (d1, 0)], w * .8, 10)
LEAN = []                                                                   # (from, to, E(T), lean(T), light(T)): when the wall is there
def stage_(bg, ctx):
    T, K = ctx['T'], ctx['K']; T0 = round(T * F) / F
    for a, b, E_, ln, li in LEAN:
        if a <= T0 + 1e-4 < b:
            h, w = bg.shape[:2]; v = abs(ln(T0 + .02) - ln(T0 - .02)) / .04; n = 1 if v < .25 else 3 if v < .9 else 7 if v < 2. else 16; acc = 0.; aa = 0.
            base = np.empty_like(bg); base[:] = BLACK
            if K5 - 1 < a < K6 and T0 > tBut - .25: clinic_(M.Canvas(base, T0, K), T0, lit=lit_(T0))
            base = base.astype(np.float32)
            for j in range(n): t = T0 + ((j + .5) / n - .5) * .5 / F; E = E_(t); im, al = wall_().warp(E, ln(t), (w, h), K); al = al[..., None]; acc = acc + im * (al * (li(t) * (1 - .30 * min(1, abs(ln(t)) * 1.4)))); aa = aa + al
            return (base * (1 - aa / n) + acc / n).clip(0, 255).astype(np.uint8)
    if any(a <= T0 + 1e-4 < b for a, b in WIDES): 
        q = np.empty_like(bg); q[:] = BLACK
        if not any(a - .001 <= T0 < b for a, b in LIFTED): return cv2.addWeighted(bg, .35, q, .65, 0)
        r = .35 * np.clip((M.H - LIFT_ - 200 - np.arange(bg.shape[0]) / K) / 500, 0, 1).astype(np.float32)[:, None, None]; return (bg * r + q * (1 - r)).astype(np.uint8)
    return bg
BLACK = (15, 12, 10); M.HOOKS['room'].append(stage_)
def slip(t, t0, a, d=.16):
    """a jolt forward that catches itself"""
    if t < t0: return 0.
    u = (t - t0) / d; return a * (out(u, 3) if u < 1 else 1 + .10 * math.exp(-(t - t0 - d) * 9) * math.sin((t - t0 - d) * 34))
# ---------------------------------------------------------------- 1  "My first deal was actually a call back": the wall leans over him
RAD = pi / 180
def hook(T): return (17.5 + 1.1 * T - 3.4 * math.exp(-max(0., T) * 6.) + slip(T, at('deal') - .02, 2.6) + slip(T, at('call back') + .02, 3.4) + .8 * max(0., T - 2.9) ** 2) * RAD
E_far = lambda T: Eye(**FAR)
LEAN.append((-9., K1, E_far, hook, lambda T: 1.))
@scene(-1., K1)
def falling_on_him(c, T):
    E = E_far(T); wall_ink(c, E, hook(T))
    for t0, s in ((at('deal') - .02, 1), (at('call back') + .02, 2)): flecks(c, E, wall_().pt((.42, 1.), hook(T), .02), T - t0, 1.1, seed=s)
# ---------------------------------------------------------------- 2  "one cold email": all alone in the dark, as big as a fingernail
ENV = envelope(1.); XB, SB = 3.55, 1.62                                     # the bell stands here and is so big
tCold = at('cold'); tSent = at('sent'); tHead = at('head office'); tDesk = at('desk') + .06; tRec = at('reception'); tGot = at('got', after=12.); tFlick = at('flicked'); tOwn = at('owner'); tRing = at('literally') - .06; tRing2 = at('call', after=16.5) - .04; tTap, tCock = tGot + .06, tGot + .50
XP, SP = 13.2, 4.9                                                           # the owner's phone
V1 = dict(focus=(0., 0.), k=1.5, yaw=.87, dist=15., eye=4.2, at=(.15, -1.5)); V2 = {**V1, 'k': 3.1, 'at': (0., -.1)}; V3 = dict(focus=(1.7, .1), k=2.2, yaw=.87, dist=15., eye=4.6, at=(.0, -.3)); V4 = {**V3, 'focus': (1.8, 0.), 'k': 2.15}; V5 = dict(focus=(XP, 0.), k=1.18, yaw=.87, dist=15., eye=4.4, at=(.9, -.6))
E1 = lambda T: C.glide(T, (tTilt[0] - .05, V1), (tTilt[1] + .1, V2), (at('to this guy') + .1, V2), (at('to this guy') + 1.35, V3), (tFlick + .02, V4), (tOwn - .02, V5))
HOPS = [(tSent, .30, 0., .62, .42), (tSent + .37, .30, .62, 1.22, .42), (tHead + .02, .32, 1.22, 1.86, .46)]     # start, how long, from, to, how high
tJump = tDesk - .40
def hero(T):
    """the envelope until a finger takes it: dict(x, z, lean, sc, jx)"""
    o = dict(x=0., z=0., lean=0., spin=0.); q = T - tCold + .08
    if 0 < q < .95: o['x'] += .026 * math.sin(q * 78) * min(1, q * 9) * (1 - ease((q - .7) / .25))                   # it is a cold email: it shivers
    q = T - K1 - .20
    if 0 < q < .42: o['x'] += .018 * math.sin(q * 78) * math.sin(pi * q / .42)                                      # so dark, so big
    look = sm(T, at('to this guy') + .35, at('to this guy') + .75) * (1 - sm(T, tSent - .42, tSent - .12)); o['lean'] -= .30 * look                               # leans back to see how tall that is
    for t0, d, x0, x1, h in HOPS:
        if T >= t0 - .12: o['x'] = x0 + (x1 - x0) * cl((T - t0) / d) if T >= t0 else o['x']; u = cl((T - t0) / d); o['z'] = h * 4 * u * (1 - u); o['lean'] = .20 * math.sin(pi * u) - .13 * (ease((T - t0 + .12) / .12) * (T < t0)) + (.10 * math.exp(-(T - t0 - d) * 12) * math.sin((T - t0 - d) * 30) if T > t0 + d else 0.)
    if T > HOPS[-1][0] + .45: look = sm(T, tHead + .52, tHead + .80) * (1 - sm(T, tJump - .22, tJump - .02)); o['lean'] = -.26 * look
    if T >= tJump:
        u = cl((T - tJump) / (tDesk - tJump)); ztop = SB * 1.0; o['x'] = lerp(1.86, XB - .62, u); o['z'] = lerp(0, ztop - .05, u) + 1.25 * 4 * u * (1 - u); o['lean'] = lerp(-.1, 1.45, ease(u))
    if T >= tDesk:                                                          # rests on the button, then slides off and lies flat in front of the bell
        u = ease((T - tDesk - .30) / .42); o['x'] = lerp(XB - .62, 1.25, u); o['z'] = lerp(SB - .05 - .07 * SB * sm(T, tDesk, tDesk + .05), 0., u * u); o['lean'] = 1.45 + .55 * math.sin(pi * u) * (u < 1)
        if T > tTap: o['x'] -= .32 * ease((T - tTap - .05) / .3); o['lean'] -= .10 * math.sin(pi * cl((T - tTap + .05) / .25))              # the finger pulls it nearer
    return o
def flight(T):
    """flicked: from in front of the bell in one long arc on to the screen of the phone"""
    u = cl((T - tFlick) / (tOwn - tFlick)); e = u ** .86; x = lerp(.93, XP - .09 * SP - .06, e); z = lerp(.4, SP * .70, e) + 1.5 * 4 * e * (1 - e); return dict(x=x, z=z, lean=lerp(1.45, 0., ease(u * 1.02)) + 4 * pi * 0, spin=-4 * pi * e, u=u)
@scene(K1, at('And he literally') - .13, fine=3)
def cold_email(c, T):
    E = E1(T); q = T - tDesk; pr = cl(q / .05) * (1 - cl((q - .32) / .12)); jx = .05 * math.exp(-q * 7) * math.sin(q * 70) if q > 0 else 0.
    if T > tFlick: phone_(c, E, T)
    gl = sm(T, at('to this guy') - .30, at('to this guy') + .35); gl > .01 and bell(c, E, XB, 0., SB, press=pr, jx=jx, a=gl)
    if 0 <= q < .85: ring_(c, E, (XB, 0., SB * 1.12), q, 1.)
    if T < tFlick: o = hero(T); thing(c, E, ENV, x=o['x'], z=o['z'], lean=o['lean'])
    else: o = flight(T); thing(c, E, ENV, x=o['x'], z=o['z'], lean=o['lean'], spin=o['spin'])
    if tRec - .1 < T < tFlick + 1.2: hand_flick(c, E, T)
def ring_(c, E, P, q, size, col=WH):
    """a sound, drawn: three short arcs on each side, once"""
    p = E.px(P)[0][0]; e = out(q / .5); a = 1 - cl((q - .45) / .4)
    for s in (-1, 1):
        for i in range(2): r = (.85 + .55 * i + .5 * e) * size * M.Z; b = np.radians(np.linspace(18, 62, 9)); c.pen(p + np.c_[s * np.cos(b) * r, -np.sin(b) * r], col, 13 * a * cl(q * 14 - i * .8), 1, seed=70 + i + 3 * s)
def phone_(c, E, T, x=XP, y=0., size=SP, ringing=True, **k):
    """the owner's phone: the envelope sticks on it, then it rings"""
    c1, c2 = T - tRing, T - tRing2; shake = 0.; hop = 0.
    if ringing:
        for t0, d in ((tRing, .62), (tRing2, .62)):
            q = T - t0
            if 0 < q < d: a = math.sin(pi * q / d) ** .5; shake += .035 * a * math.sin(q * 92); hop += .06 * size * abs(math.sin(q * 26)) * a
    th = phone(size, x, y, seed=500, col=GRN if T > tRing else mix(CARD, WH, .22)); hit = -rock(T - tOwn, .045, size, 60.) if 0 < T - tOwn < 1.2 else 0.; thing(c, E, th, turn=shake, z=hop, lean=hit, **k); return shake, hop
IDX = dict(up=[(-3.35, 2.15), (-2.05, 2.75), (-.95, 2.45), (-.15, 1.75)], tap=[(-3.35, 2.15), (-2.05, 2.55), (-.95, 1.85), (-.10, .62)], cock=[(-3.35, 2.10), (-1.95, 2.35), (-1.35, 1.45), (-2.05, .92)], snap=[(-3.35, 2.10), (-2.10, 1.95), (-.85, 1.35), (.35, .70)])      # joints of the finger, seen from the envelope
def hand_flick(c, E, T):
    """reception: she has it, one finger, gone. The hand is so big that the envelope is no bigger than a nail"""
    o = E.px((1.25, 0., 0.))[0][0]; k = E.k / 2.2; inn = ease((T - tRec + .1) / .62); off = lerp(-7.5, 0., inn) - 6.5 * ease((T - tFlick - .16) / .75); dz = .35 * (1 - ease((T - tTap + .22) / .2)) + .16 * math.sin(T * 5) * (T < tTap - .2)
    P = A(IDX['up']) * (1 - ease((T - tTap + .20) / .18)) + A(IDX['tap']) * ease((T - tTap + .20) / .18); u = ease((T - tCock) / .24); P = P * (1 - u) + A(IDX['cock']) * u; tr = .035 * math.sin(T * 90) * ease((T - tCock - .3) / .15) * (T < tFlick); v = cl((T - tFlick + .035) / .07); P = P * (1 - v) + A(IDX['snap']) * v; P[-1] += (tr, tr)
    if v >= 1: P[2:] += A((.10, .26)) * math.exp(-(T - tFlick) * 9) * math.sin((T - tFlick) * 40)
    dr = -.45 * ease((T - tTap - .05) / .3) * (1 - v * 1.) ; F2 = lambda q: o + (A(q) + (off + dr, dz)) * (M.Z * k, -M.Z * k); w = 17.
    finger(c, F2, [(-4.3, 2.75), (-3.2, 3.75), (-2.0, 4.15), (-1.0, 3.75)], [.62, .60, .55, .45], w, seed=600); finger(c, F2, [(-4.0, 2.45), (-2.85, 3.25), (-1.75, 3.40), (-.85, 2.90)], [.66, .64, .58, .48], w, seed=604)
    back = [(-9.5, 2.75), (-6.6, 2.72), (-5.4, 2.95), (-4.2, 3.05), (-3.3, 2.78), (-2.95, 2.2), (-3.4, 1.35), (-4.4, .55), (-5.6, .35), (-6.6, .42), (-9.5, .25)]; q = F2(curve2(back, 60)); c.fill(q, CARD); c.pen(q[:30], WH, w, 1, seed=610); c.pen(q[42:], WH, w, 1, seed=611)
    finger(c, F2, P, [.66, .66, .60, .50], w, nail=1 if v < .5 else 1, seed=620); finger(c, F2, [(-5.0, 1.15), (-3.9, .75), (-3.0, .55), (-2.30 + .1 * v, .38 + .12 * v)], [.80, .74, .64, .52], w, nail=1, seed=630)
    s0, s1 = F2(A([(-6.55, 3.05), (-6.35, 1.6), (-6.6, .10)])), F2(A([(-7.6, 3.2), (-7.4, 1.6), (-7.65, -.05)])); c.fill(np.r_[s0, F2(A([(-16, -.2), (-16, 3.4)]))], CARD); c.pen(curve2(s0, 14), WH, w, 1, seed=640); c.pen(F2(A([(-6.55, 3.05), (-16, 3.4)])), WH, w, 1, seed=641); c.pen(F2(A([(-6.6, .10), (-16, -.2)])), WH, w, 1, seed=642); c.pen(curve2(s1, 14), WH, w * .8, 1, seed=643)
@scene(at('And he literally') - .13, K2)
def the_call(c, T):
    E = C.glide(T, (tOwn, V5), (K2 + .2, {**V5, 'k': 1.12})); sh, hop = phone_(c, E, T); o = flight(tOwn); thing(c, E, ENV, x=o['x'], z=o['z'] + hop, lean=0., turn=sh)
    for t0 in (tRing, tRing2): (0 <= T - t0 < .8) and ring_(c, E, (XP, 0, SP * .50), T - t0, 2.3, GRN)
# ---------------------------------------------------------------- 3  "a quick one liner and boom, boom"
ROW = [phone(1., 0., seed=500, col=GRN), note(1.55, 0., seed=520), tile(2.35, 0., pips=(1, 1), seed=540), tile(3.6, 0., pips=(2, 2), seed=560), month(5.4, 0., seed=100)]; ROW[2].th = ROW[3].th = .13
for i_ in range(1, 5): ROW[i_].x = ROW[i_ - 1].x + .74 * ROW[i_ - 1].size + ROW[i_].th * ROW[i_].size
tBoom, tBoom2 = at('boom'), at('boom', 1); tLine = at('quick'); tNote = at('liner') + .16
_TR = {}
def fall3(T):
    """angles of the row; the knocks land on his words"""
    if 'a' not in _TR:
        tr = Train([q.size for q in ROW[:4]], [q.th * q.size for q in ROW[:4]], [q.x for q in ROW[:4]], [.5 * q.size for q in ROW[:4]]); st = math.asin((ROW[4].x - ROW[4].th * ROW[4].size - ROW[3].x) / ROW[3].size); _TR['a'] = tr.run(g=60., push=2.7, T=8, dt=1 / 960., end=st)
    t, th, hits = _TR['a']; h = [q[0] for q in hits]; X = [K3 + .30, K3 + .30 + h[0], tNote, tNote + (h[1] - h[0]) * .42, tBoom, tBoom2, tBoom2 + 3.]; Y = [0., h[0], h[0] + .02, h[1], h[2], h[3], h[3] + .4]; s = float(np.interp(T, X, Y)); return [float(np.interp(s, t[::4], th[::4, i])) for i in range(4)]
D1 = dict(focus=(ROW[1].x * .75, 0.), k=2.7, yaw=.87, dist=15., eye=4.8, at=(-.4, -.4)); D2 = {**D1, 'focus': (ROW[3].x * .92, 0.), 'k': 1.12, 'at': (-.5, -.5)}
@scene(K3, K4)
def boom_boom(c, T):
    E = C.glide(T, (tLine - .1, D1), (tBoom2 + .1, D2)); a = fall3(T); rk = rock(T - tBoom2, .05, 5.4, 60.); i = 4; thing(c, E, ROW[4], lean=rk)
    for i in (3, 2, 1, 0):
        j = .05 * ROW[i].size * sum(max(0., math.sin((T - t0) * 24)) * math.exp(-(T - t0) * 9) for t0 in (tBoom, tBoom2) if T > t0) if i < 2 else 0.
        thing(c, E, ROW[i], lean=a[i], z=j, extra=[([(-.42, .60), (.42, .60)], 1.1, None, sm(T, tLine, tNote - .25))] if i == 1 and T > tLine else ())
    for t0, i, s in ((tBoom, 2, 4), (tBoom2, 3, 5)): flecks(c, E, ROW[i].at((0, 1.), a[i]), T - t0, 1.5, seed=s)
# ---------------------------------------------------------------- 4  "several months to close the deal, but that was 100% vendor finance"
tTook, tMon, tDeal, tBut, tHun = at('took'), at('months'), at('deal', after=30.), at('but', after=30.), at('100%')
tKnock = at('deal', after=30.) + .22; tLand = tHun + .20
def fall4(T):
    if 'b' not in _TR: tr = Train([q.size for q in MO], [q.th * q.size for q in MO], [q.x for q in MO], [.8 * q.size for q in MO]); st = math.asin((XW - MO[2].x) / MO[2].size); _TR['b'] = tr.run(g=9., push=1.05, T=14, dt=1 / 480., end=min(1.5, st))
    t, th, hits = _TR['b']; h = [q[0] for q in hits]; X = [K5 + .12, tTook + .10, tMon + .14, tKnock, tKnock + 1.]; Y = [0., h[0], h[1], h[2], h[2]]; s = float(np.interp(T, X, Y)); return [float(np.interp(s, t[::4], th[::4, i])) for i in range(3)]
def topple_wall(T):
    """knocked: a shudder away from us. Nothing. Then it comes"""
    if T < tKnock: return 0.
    q = T - tKnock; a = -rock(q, .030, HW, 26., .55); t0 = tBut - .22; D_ = tLand - t0
    return a if T < t0 else min(pi / 2, .012 + (pi / 2) * cl((T - t0) / D_) ** 2.7)
def swept(ln):
    """the months lean on the wall; when it comes over it takes them with it (the same rule as between two stones)"""
    o = [0., 0., 0.]; g = [XW - HW * .05 * 0 - MO[2].x, MO[2].x - MO[1].x, MO[1].x - MO[0].x]; o[2] = math.asin(max(-1, min(1, g[0] * math.cos(ln) / MO[2].size))) - ln
    for i in (1, 0): o[i] = o[i + 1] + math.asin(max(-1., min(1., (g[2 - i] * math.cos(o[i + 1]) - MO[i + 1].th * MO[i + 1].size) / MO[i].size)))
    return o
M1 = dict(focus=(.62, .2), k=3.7, yaw=.87, dist=16., eye=4.8, at=(-1.4, -.7))
def E4(T): return C.glide(T, (K5 + .2, M1), (tKnock - .2, FAR))
LEAN.append((K5, K6, E4, topple_wall, lambda T: .30 + .70 * sm(T, tKnock - .02, tBut)))
@scene(K5, K6, fine=4)
def months(c, T):
    E = E4(T); ln = topple_wall(T); a = fall4(T); wall_ink(c, E, ln, a=.45 + .55 * sm(T, tKnock, tBut))
    if ln >= pi / 2 - .01: clinic_(c, T, lit=lit_(T), open_=ease((T - tVen + .04) / .42), drop=.16 * math.exp(-(T - tLand) * 9) * abs(math.sin((T - tLand) * 22)))
    else:
        a = swept(max(0., ln)) if T >= tBut - .22 else a
        for i in (2, 1, 0): ln < 1.25 and thing(c, E, MO[i], lean=a[i])
    flecks(c, E, MO[2].at((0, 1.), a[2]), T - tKnock, 1.6, seed=7)
    for x_, s_ in ((-4.4, 21), (4.4, 22)): 0 <= T - tLand < .5 and [c.pen(A([(M.W / 2 + x_ * 200 + u * e0, 2900 - v * e0), (M.W / 2 + x_ * 200 + u * e1, 2900 - v * e1)]), WH, 15 * (1 - cl((T - tLand - .22) / .28)), 1, seed=s_ + j) for e0, e1 in [(90 + 230 * out((T - tLand) / .5), 190 + 330 * out((T - tLand) / .5))] for j, (u, v) in enumerate(((-.8, .6), (0., 1.), (.8, .6)))]
# ---------------------------------------------------------------- the tops of the giants get lost in the dark, and the captions have their own place there
def high_dark(bg, ctx):
    T0 = round(ctx['T'] * F) / F
    g_ = 1. - sm(T0, tKnock, tBut - .3) if K5 - .1 < T0 < K7 else 1.
    if not any(a <= T0 + 1e-4 < b for a, b in WIDES) or T0 < K1 or g_ < .01: return bg
    K = ctx['K']; h = bg.shape[0]; y = np.arange(h) / K; a = np.clip((y - 640) / 300, 0, 1).astype(np.float32); a = 1 - g_ * (1 - (a * a * (3 - 2 * a)))[:, None, None]; j = int(960 * K); bg = bg.copy(); bg[:j] = (np.float32(BLACK) * (1 - a[:j]) + bg[:j] * a[:j]).astype(np.uint8); return bg
M.HOOKS['ink'].append(high_dark)
# ---------------------------------------------------------------- hands that hold something by its edge
def grip(c, P, ang, k, open_=0., back=False, w=16., flip=1, seed=700):
    """a hand of the board. P = frame pixel on the edge, ang = direction in which its fingers point over the edge (0 = right, -90 = down), k = size (1 = four fingers 2.4 units wide). back = only what is behind the thing: the back of the hand and the sleeve"""
    cs, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang)); F2 = lambda q: A(P) + (A(q) * (1, flip) * k) @ A([(cs, sn), (-sn, cs)]) * (M.Z, -M.Z)
    if back:
        o = curve2([(-6., .82), (-2.2, .92), (-1.2, 1.18), (-.2, 1.22), (.1, 0.), (-.2, -1.22), (-1.2, -1.18), (-2.2, -.92), (-6., -.82)], 60); q = F2(o); c.fill(q, CARD); c.pen(q, WH, w, 1, seed); u, v = F2(A([(-1.75, 1.18), (-1.68, 0), (-1.75, -1.18)])), F2(A([(-2.5, 1.22), (-2.42, 0), (-2.5, -1.22)])); c.fill(np.r_[u, F2(A([(-22., -1.42), (-22., 1.42)]))], CARD); c.pen(curve2(u, 12), WH, w, 1, seed + 1); c.pen(F2(A([(-1.75, 1.18), (-22., 1.42)])), WH, w, 1, seed + 2); c.pen(F2(A([(-1.75, -1.18), (-22., -1.42)])), WH, w, 1, seed + 3); c.pen(curve2(v, 12), WH, w * .8, 1, seed + 4)
        return
    for i, (y, l) in enumerate(((.88, .98), (.30, 1.18), (-.28, 1.12), (-.84, .86))): l = l * (1 - .55 * open_) + .0; finger(c, F2, [(-.25, y), (l * .45, y * 1.02), (l, y * .98)], [.29, .29, .25], w, seed=seed + 10 + 3 * i, nail=0, open_=3)
# ---------------------------------------------------------------- 5  what stood behind the wall: his company. "Didn't know what I was doing, relied on my board of directors"
import blend_ink as B
tFin, tVen = at('finance'), at('vendor'); tDid, tRel, tBoard, tDire = at("Didn't"), at('relied'), at('board'), at('directors'); tMore, tHelp, tDir, tCo = at('more', after=44.), at('help'), at('direction'), at('company')
SC, BASE = 1.80, (0., 1.0, -2.1)
def lit_(T): return sm(T, tLand + .06, tLand + .30)
def comp(a, b): return (np.vstack([a, [0, 0, 0, 1]]) @ np.vstack([b, [0, 0, 0, 1]]))[:3]
def sliding(c, q, u, w=19.):
    """the door slides to the left into the wall; what is behind it is light"""
    x0, x1, z0, z1 = -1.31, -.39, .09, 1.79; xe = lerp(x1, x0 + .06, 1 - (1 - u)); xe = lerp(x1, x0 + .05, u); c.fill(q([(xe, -.06, z0), (xe, -.06, z1), (x1, -.06, z1), (x1, -.06, z0)]), mix(CARD, GRN, .80)); u < .97 and c.pen(q([(xe, -.07, z0), (xe, -.07, z1)]), WH, w * .8, 1, seed=91)
    c.pen(q([(x0, -.07, z0), (x0, -.07, z1), (x1, -.07, z1), (x1, -.07, z0)]), WH, w * .9, 1, seed=92)
def clinic_(c, T, yaw=-.26, roll=0., lit=1., open_=0., drop=0., w=19.):
    """his clinic. roll tips it over its left or right corner, lit 0..1"""
    m = comp(B.mat(pos=(BASE[0], BASE[1], BASE[2] + drop), rot=(0, 0, yaw), scale=SC), B.mat(rot=(0, roll, 0), piv=(2.1 if roll > 0 else -2.1, 0, 0))); g = mix(CARD, GRN, .12 + .88 * lit); l_ = C.hollow(WH, .26 + .74 * lit); it = B.item('clinic', col=l_, hide=('bars',), pc=dict(window=l_, door=l_, frame=l_, sign=g), ); it['M'] = m[None]; q = lambda P: c.px(A(P) @ m[:, :3].T + m[:, 3])
    B.draw(c, [it], w=w, key=('cl', round(T * 48), round(lit * 50)))
    open_ > .01 and sliding(c, q, open_, w)
    if lit > .02:
        c.words('OPEN', q([(.25, -.12, 1.68), (1.39, -.12, 1.68), (1.39, -.12, .94), (.25, -.12, .94)]), lit, GRN, fit=True); c.glow((0, .4, 1.), 6., GRN, .30 * lit)
    return m, q
def edge_pts(q, side, z0=.9, z1=1.9):
    """left or right edge of its front, as frame pixels"""
    return q([(side * 2., 0, z0), (side * 2., 0, z1)])
def wobble(T):
    """it is his now, and it stands on nothing. Every hand that arrives takes some of it away"""
    a = .012 + .135 * sm(T, tDid + .05, tDid + 1.1); a *= math.prod(1 - e * sm(T, t0 - .04, t0 + .16) for e, (t0, *_) in zip((.35, .45, .6, 1.), HANDS)); return a * math.sin((T - tDid) * 5.4 + .4)
def floor_wall(c, T, a=1.):
    """the fallen wall lies on the floor round him"""
    wall_ink(c, E_far(T), pi / 2, a=a, w=15.)
HANDS = [(tRel + .14, -2.02, .62, 0, 1, 1.0), (tRel + .52, 2.02, .72, 180, -1, 1.0), (tBoard + .10, -1.36, 3.08, -30, 1, .92), (tDire + .08, 1.36, 3.08, 210, -1, .92)]        # when, where on the clinic, direction of the arm, which way round, how big
@scene(K6, K7, fine=3)
def the_board(c, T):
    r = wobble(T); fl_ = .5 * (1 - sm(T, K6 + .3, K6 + 1.3)); fl_ > .02 and floor_wall(c, T, fl_); m = comp(B.mat(pos=BASE, rot=(0, 0, -.26), scale=SC), B.mat(rot=(0, r, 0), piv=(2.1 if r > 0 else -2.1, 0, 0))); q = lambda P: c.px(A(P) @ m[:, :3].T + m[:, 3])
    H = [(i, q([(x, 0, z)])[0], an, fl, k, 1 - out(cl((T - t0 + .22) / .22), 3)) for i, (t0, x, z, an, fl, k) in enumerate(HANDS) if T > t0 - .22]; go = lambda P, an, u: P - A(math.cos(math.radians(an)), -math.sin(math.radians(an))) * u * 1350
    pat = max(0., math.sin((T - at('knew about')) * 15.)) * (0 <= T - at('knew about') < .62); H = [(i, P, an, fl, k, u + (.07 * pat if i == 3 else 0.)) for i, P, an, fl, k, u in H]                       # there, there
    for i, P, an, fl, k, u in H: grip(c, go(P, an, u), an, k, back=True, flip=fl, seed=700 + 30 * i)
    clinic_(c, T, roll=r, open_=1.)
    for i, P, an, fl, k, u in H: grip(c, go(P, an, u), an, k, open_=min(1., u), flip=fl, seed=700 + 30 * i)
# ---------------------------------------------------------------- 6  they set the next row, stone by stone. The first and smallest one is his: "someone who's willing to do the sh*t that no one wants to do"
RE = lambda T: Eye(focus=(0., 0.), k=1., yaw=.87, dist=9., eye=4.2, at=(-1.0, -.95))
RT = [bell, phone(1.10, -3.42, seed=500, col=GRN), note(1.25, -2.86, seed=520), tile(1.75, -2.18, pips=(1, 1), seed=540), tile(2.45, -1.32, pips=(2, 2), seed=560), month(3.5, 0., seed=100)]; BELL = (.62, -3.95)
for q_ in RT[3:5]: q_.th = .13
SETS = [K8 - 9., tHelp + .10, at('advise') + .12, at('govern') + .06, tDir + .02, tCo + .0]                 # when each stone is set down, the biggest first
def row(c, T):
    E = RE(T); m = B.mat(pos=(2.42, 1.6, -.62), rot=(0, 0, -.52), scale=1.44); g = B.item('clinic', col=WH, hide=('bars',), pc=dict(window=WH, door=WH, frame=WH, sign=GRN)); g['M'] = m[None]; q = lambda P: c.px(A(P) @ m[:, :3].T + m[:, 3]); B.draw(c, [g], w=18., key=('row', 1)); c.words('OPEN', q([(.25, -.12, 1.68), (1.39, -.12, 1.68), (1.39, -.12, .94), (.25, -.12, .94)]), 1., GRN, fit=True); sliding(c, q, 1., 16.)
    for i in range(5, -1, -1):
        t0 = SETS[5 - i]; q_ = T - t0
        if q_ < -.48: continue
        u = 1 - cl(-q_ / .48) if q_ < 0 else 1.; up = (1 - (.8 * ease(u) + .2 * u * u)) * 6.5; bo = .05 * math.exp(-q_ * 11) * abs(math.sin(q_ * 26)) if q_ > 0 else 0.; sz = BELL[0] if i == 0 else RT[i].size; x = BELL[1] if i == 0 else RT[i].x; top = E.px((x, 0, sz + up + bo))[0][0] if i == 0 else E.px(RT[i].at((0, RT[i].shape[:, 1].max()), z=up + bo))[0][0]; k = .50 + .10 * sz; r = ease((q_ - .16) / .46); P = top + (0, -r * (max(0., top[1]) + 500)); op = ease((q_ - .05) / .13); hold = q_ < .63
        hold and grip(c, P, -90, k, back=True, seed=700 + 20 * i, w=14.)
        if i == 0: bell(c, E, x, 0., sz, z=up + bo, seed=5)
        else: thing(c, E, RT[i], z=up + bo, extra=[([(-.42, .60), (.42, .60)], 1.1)] if i == 2 else ())
        hold and grip(c, P, -90, k, open_=op, seed=700 + 20 * i, w=14.)
@scene(K8, K9, fine=3)
def set_again(c, T): row(c, T)
tTip = at('to', after=57.) - .06
tIn, tWill, tDo, tNo = K10 + .08, at('willing'), at('do', after=55.), at('no one'); cam(56.65, .75, .50, d=.95)      # he leans out of the picture to the left, the camera goes with him
@scene(K10, 999., fine=2)
def first_stone(c, T):
    """it comes back, climbs on his shoulder, looks at how far it is, and goes"""
    row(c, T); k = 1.42; P = shoulder(T); dx = dz = 0.; ln = 0.; q = T - tIn
    if q < 0: return
    if T < tWill:                                                           # two hops: up his sleeve, on to the shoulder
        for t0, t1, p0, p1, up in ((tIn, tIn + .30, (-2.6, -2.7), (-1.15, -1.05), 1.5), (tIn + .34, tWill - .04, (-1.15, -1.05), (0., 0.), 1.25)):
            if T >= t0: u = cl((T - t0) / (t1 - t0)); dx, dz = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) + up * 4 * u * (1 - u); ln = .22 * math.sin(pi * u) * (1 if up > 1.3 else -1)
    ring = lambda t0, d=10.: math.exp(-max(0., T - t0) * d) * math.sin((T - t0) * 28) * (T > t0)
    ln += .10 * ring(tWill) - .24 * sm(T, tWill + .18, tWill + .42) * (1 - sm(T, tDo - .18, tDo - .02))                      # how high is that?
    u = cl((T - tDo) / .30); dz += .42 * 4 * u * (1 - u); ln += .12 * ring(tDo + .30)                                         # "do": one hop, it has made up its mind
    ln -= .30 * sm(T, tNo - .04, tNo + .26) * (1 - sm(T, tTip - .12, tTip + .03)); ln = topple(T - tTip, 1., 42., .08, 1.50) if T > tTip + .02 else ln
    with c.front(): E = Eye(focus=(0., 0.), k=k, yaw=.87, dist=15., eye=1.9, at=((P[0] - M.W / 2) / M.Z + dx, (M.H / 2 - P[1]) / M.Z + dz)); thing(c, E, ENV, lean=ln, turn=1.15)
_SH = np.load(LF + '/sims/chain_shoulder.npz')
def shoulder(T):
    """a place on his real right shoulder (left in the picture), canvas pixels: python3 ../longform/sims/chain_wall.py shoulder"""
    v = V.view(T); f = V.srcf(T); q = [np.interp(f, _SH['f'], _SH['p'][:, k]) for k in (0, 1)]; return A(v[0, 0] * (q[0] - 138) + v[0, 2], v[1, 1] * (q[1] + 24) + v[1, 2])
