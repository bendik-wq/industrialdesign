"""billy: "Rich people can still be poor"
He draws a stick man on a real whiteboard and calls him Billy. The drawing hears it. It is made of his own strokes, lifted off the board (../lab/marker.py), and the diagram he draws round it turns out to be a machine with Billy as its motor."""
import math
from vert import *
from motion import *
from vert import at, end                                                     # reel second he says something (motion has its own at)
import vert as V, motion as M, marker as K, numpy as np
pi = math.pi; A_ = np.array


# ================================================================ the cut: his own pauses stay where Billy acts in them
KEEP = [(1404, 1543), (16, 428), (460, 609), (633, 809), (841, 952), (968, 1074), (1104, 1172), (1204, 1372), (1592, 1800), (1832, 1895), (1924, 2116), (2148, 2390), (2422, 2528), (2560, 2650)]      # frames of clean.mp4
def recut():
    W = json.load(open(LF + '/words_exact.json'))['billy']; h = R['_h']; fr, cl, seg, words = [], [], [], []
    for a, b in KEEP: n0 = len(fr); fr += range(a, b); cl += [len(seg)] * (b - a); seg.append((n0, a, b, len(seg))); words += [((n0 + x[0] * F - a) / F, (n0 + min(x[1], b / F) * F - a) / F, x[2]) for x in W if a <= (x[0] + min(x[1], x[0] + .5)) / 2 * F <= b]
    fr = A_(fr); R.update(fr=fr, cl=A_(cl), seg=seg, words=words, n=len(fr), len=len(fr) / F, hx=h[fr, 0], md=h[fr, 0], top=h[fr, 1]); R.pop('need', None)
recut(); END = R['len']
def S(f, nth=0):
    """reel second at which the footage shows its frame f: for everything that has to touch his real hand"""
    for n0, a, b, _ in R['seg']:
        if a <= f <= b: return (n0 + f - a) / F
    raise ValueError(f'frame {f} is not in the cut')
CUT = {a: n0 / F for n0, a, b, _ in R['seg']}                               # first frame of a take -> reel second


# ================================================================ framing: (second, middle x, middle y, size, seconds it takes). Pixels of his picture. The frame looks at the board, not at him
PLAN = [(0, 1506, 1080, S0, 0)]
def framing(T):
    T = round(T * F) / F + 1e-6; x, y, s = PLAN[0][1:4]
    for t, x1, y1, s1, d in PLAN:
        if T >= t - 1e-4: e = ease((T - t) / d) if d > 0 else 1.; x, y, s = lerp(x, x1, e), lerp(y, y1, e), s * (s1 / s) ** e
    w, h = 1080 / s, 1920 / s; return min(max(x, w), 3840 - w), min(max(y, h), 2160 - h) if s >= S0 else y, s
def view(T): x, y, s = framing(T); return A_([[s, 0, 1080 - s * x], [0, s, 1920 - s * y], [0, 0, 1.]])
V.view = V.viewr = M.VIEW = M.VIEWR = view; V.camera = lambda T: (framing(T)[2], .5); cam(0, S0); M.wake = lambda *a, **k: []
def look(t, x, y, s=S0, d=0.): PLAN.append((t, x, y, s, d))


# ================================================================ light: a lamp that is on or off, never in between
NIGHT = []
def lit(T): T = round(T * F) / F + 1e-6; return max([0.] + [1. for a, b in NIGHT if a - 1e-4 <= T < b - 1e-4])
M.lit = lit


# ================================================================ the ink
INK = K.load(LF + '/room/ink.npz'); B = K.Board(INK); BILLY = K.Man(INK); MAN = 'head hair eyeL eyeR mouth body arm legL legR'
SC = []
def scene(a, b):
    def d(f): SC.append((a, b, f)); return f
    return d
def all_(c, t):
    T = c.T
    for a, b, f in SC:
        if a - 1e-4 <= round(T * F) / F < b - 1e-4: f(c, T)
shot(-1., END + 1., dim=0.)(all_)
# ================================================================ 2  "let's call him Billy": he notices, he thinks, he looks at us
B.own(MAN, S(57), CUT[460])
look(S(16), 2240, 1080, S0); look(S(50), 2330, 700, 2.62, 1.1)
a = K.Act()
N = lambda f: S(f)
a.go(N(64), .1, 'out', ex=1., ey=-.45)                                      # the pen scratches beside his ear: only the two dots move
a.go(N(78), .08, 'out', ex=0., ey=0.)                                       # back to us, as if nothing had happened
a.go(N(85), .13, 'out', ex=.6, fx=.85, fy=-.35, tilt=5, smile=.45)          # and again, this time with the whole head
a.go(N(103), .5, 'io', fx=1., fy=-.5, tilt=1, smile=.2)                     # he reads what it writes
a.go(N(112), .3, 'io', fx=-.35, fy=.95, tilt=16, ex=-.4, ey=.5, smile=.1, bend=10); a.go(N(114), .3, 'back', hlx=30, hly=44, el=1)     # himself: a hand
a.go(N(124), .22, 'io', fx=.8, fy=-.35, tilt=2, ex=.4, ey=0, bend=0, smile=0, mw=.8); a.go(N(126), .3, 'io', hlx=62, hly=20)       # the name. Me?
a.go(N(133), .2, 'io', fx=0, fy=.05, ex=0, ey=0, tilt=4)                    # us
a.go(N(138), .06, 'lin', lid=1); a.go(N(140), .06, 'lin', lid=0)
@scene(S(57), CUT[460])
def naming(c, T): BILLY.draw(B, c, **a(T))


# ================================================================ things he is surrounded by, all drawn with his own ink
WRD = K.load(LF + '/room/words.npz') if os.path.exists(LF + '/room/words.npz') else {}
RC, RR, H0, FT = A_((2066., 1096.)), 93., BILLY.H, BILLY.foot; HD = BILLY.hand; _rq = np.asarray(INK['ring'].c, float) - RC; _ra = np.degrees(np.arctan2(_rq[:, 1], _rq[:, 0])); _o = np.argsort(_ra); _rr = np.hypot(*_rq.T)[_o] / RR; _ra = _ra[_o]
def rho(a, even=0.): """how far the ring is from its middle in direction a (degrees): he did not draw a perfect circle"""; return lerp(float(np.interp((a + 180) % 360 - 180, _ra, _rr, period=360)), 1., even)
Rt = lambda a: A_([[math.cos(math.radians(a)), -math.sin(math.radians(a))], [math.sin(math.radians(a)), math.cos(math.radians(a))]])
class Spin:
    """a wheel: (second, degrees a second), ... -> its angle, a pure function of time"""
    def __init__(s, *k): s.t, s.w = A_([a for a, _ in k], float), A_([b for _, b in k], float); s.a = np.r_[0, np.cumsum((s.w[1:] + s.w[:-1]) / 2 * np.diff(s.t))]
    def __call__(s, t): t = min(max(t, s.t[0]), s.t[-1]); i = min(len(s.t) - 2, int(np.searchsorted(s.t, t, 'right') - 1)); u = t - s.t[i]; g = (s.w[i + 1] - s.w[i]) / (s.t[i + 1] - s.t[i]); return float(s.a[i] + s.w[i] * u + g * u * u / 2)
def ring(c, x, y, r, ang=0., even=0., ticks=1., a=1., w=1.):
    q = _rq / RR; m = np.hypot(*q.T)[:, None]; q = q / m * lerp(m, 1., even); B.put(c, 'ring', q @ (Rt(ang) * r).T + (x, y), a=a, w=w)
    if ticks > 0:
        for i in range(12): b = i * 30 + ang; k = r * rho(i * 30, even); d = A_((math.cos(math.radians(b)), math.sin(math.radians(b)))); B.put(c, 'small', A_((x, y)) + d * np.linspace(k * .93, k * (.93 - (.15 if i % 3 else .22) * ticks), 4)[:, None], w=.8 * w, a=a)
_rk = A_([(0, 62, 0), (.10, 28, 0), (.20, -6, 0), (.30, -40, 0), (.38, -70, 0), (.48, -100, 46), (.58, -78, 88), (.68, -20, 92), (.78, 40, 74), (.88, 84, 36), (.95, 84, 8), (1., 62, 0)], float); _ru = np.linspace(0, 1, 240, endpoint=False); _rx, _ry = (np.interp(_ru, _rk[:, 0], _rk[:, i]) for i in (1, 2)); _g = np.exp(-.5 * (np.arange(-15, 16) / 5.) ** 2); _g /= _g.sum(); _rx, _ry = (np.convolve(np.r_[v[-15:], v, v[:15]], _g, 'valid') for v in (_rx, _ry))
def step(q, v): return float(np.interp(q % 1 * 240, np.arange(241), np.r_[v, v[:1]]))
def feet(s, L, R): return dict(flx=L[0] / s - FT['L'][0], fly=L[1] / s - FT['L'][1], frx=R[0] / s - FT['R'][0], fry=R[1] / s - FT['R'][1])
def hands(lx, ly, rx, ry): return dict(hlx=lx - HD['L'][0], hly=ly - HD['L'][1], hrx=rx - HD['R'][0], hry=ry - HD['R'][1])
def runner(ph, x, y, r, ang, s, lift=1., lean=13., tired=0., even=0., back=1.):
    """he runs at the bottom of the wheel; y = its middle, the ground is the ring itself, bumps included"""
    g0 = y + r * rho(90 - ang, even) * .97; ground = lambda fx: g0 - (r - math.sqrt(max(1., r * r - min(abs(fx), r * .95) ** 2))); hh = (138 - 14 * tired + 9 * math.cos(4 * pi * (ph - .30))) * s; hip = A_((x - 6 * s, g0 - hh)); F_ = []
    for k in (0., .5): fx, fy = step(ph + k, _rx) * lift ** .5 * s, step(ph + k, _ry) * lift * s; F_.append((fx, ground(x - 6 * s + fx) - fy - hip[1]))
    sw = math.sin(2 * pi * (ph + .06)); arm = lambda g: (lerp(-58, 66, g * .5 + .5), lerp(46, 6, g * .5 + .5) + 26 * tired); L, R_ = arm(-sw), arm(sw)
    return dict(x=hip[0] - H0[0], y=hip[1] - H0[1], s=s, ll=1.9, bl=.72, lean=lean + 3 * math.sin(4 * pi * ph) + 10 * tired, kl=-1, kr=-1, el=1, er=1, tilt=8 + 5 * math.sin(4 * pi * ph + 1.2) + 12 * tired, fx=.55, fy=.25 * tired, al=1., hx=-.5 - .3 * math.sin(4 * pi * ph + 2), hair=1.15, smile=.55 * (1 - tired), **feet(s, *F_), **hands(*L, *R_))
def stand(x, ground, s, wide=34., **k): """on both feet""" ; d = dict(x=x - H0[0], y=ground - 148 * s - H0[1], s=s, ll=1.62, bl=.72, kl=1, kr=-1, **feet(s, (-wide * s, 148 * s), (wide * s, 148 * s)), **hands(-34, 92, 38, 92)); d.update(k); return d
def mixp(a, b, p): """from one pose to another"""; q = dict(K.Man.REST); u = dict(q); q.update(a); u.update(b); return {k: lerp(q[k], u[k], p) if k not in ('kl', 'kr', 'el', 'er') else (q[k] if p < .5 else u[k]) for k in q}
CN = A_((2305., 1632.))
def note(c, x, y, k=.42, ang=0., sx=1., bend=0., a=1., w=.85, flat=.72):
    """a banknote: the box with the dollar sign he drew, smaller, in green"""
    if a <= .02: return
    M_ = Rt(ang) * k; f = lambda q: ((np.asarray(q, float) - CN) * (1, flat)); g = lambda q: (lambda v: (v * (sx, 1) + np.c_[np.zeros(len(v)), bend * (v[:, 0] / 170.) ** 2 * 40]) @ M_.T + (x, y))(f(q)); B.fill(c, g(np.r_[INK['boxL'].c, INK['boxR'].c[::-1], INK['boxT'].c[::-1]]), a)
    for n in ('boxT', 'boxR', 'boxL', 'S', 'bar'): B.put(c, n, g(INK[n].c), w=w, green=True, a=a)
def box(c, x=CN[0], y=CN[1], k=1., sq=0., a=1., fill=True):
    g = lambda q: (np.asarray(q, float) - CN) * (k * (1 + sq * .5), k * (1 - sq)) + (x, y + 120 * k * sq)
    if fill: B.fill(c, g(np.r_[INK['boxL'].c, INK['boxR'].c[::-1], INK['boxT'].c[::-1]]), a)
    for n in ('boxT', 'boxR', 'boxL', 'S', 'bar'): B.put(c, n, g(INK[n].c), a=a)
def tower(c, x, base, n, w=230., dy=19., part=1., seed=3):
    """n notes on top of each other seen from the edge: one line = one note of twenty"""
    g = np.random.default_rng(seed); j = g.uniform(-7, 7, (160, 2)); m = int(math.ceil(n))
    for i in range(m):
        p = part if i == m - 1 else 1.; q = np.linspace(0, 1, 6)[:, None]; B.put(c, 'boxT', A_((x - w / 2 + j[i, 0], base - i * dy + j[i, 1] * .3)) * (1 - q) + A_((x + w / 2 + j[i, 0], base - i * dy - j[i, 1] * .3)) * q, w=.95, green=True, p1=p)
WM = {k: np.asarray(INK[k].c, float).mean(0) for k in ('w1', 'w2', 'w3')}
def waves(c, T, e=(1., 1., 1.), at_=None, k=1.):
    """the three wavy lines he drew for energy: e = how much is left in each"""
    for i, n in enumerate(('w1', 'w2', 'w3')):
        q = np.asarray(INK[n].c, float); m = WM[n]; v = q - m; l = max(0., e[i]); v = v * (1, .15 + .85 * l) + np.c_[np.zeros(len(v)), 5 * l * np.sin(v[:, 0] / 17. - T * 9 + i)]; o = m if at_ is None else A_(at_) + (m - WM['w2']) * k; B.put(c, n, v * k + o, a=.16 + .84 * min(1., l * 1.5))
def line(c, n, off=(0, 0), T=None, on=0., p0=0., p1=1., a=1., path=None):
    """one of his connecting lines; on = strength of the pulse that runs along it to the money"""
    q = np.asarray(INK[n].c, float) + off if path is None else path; B.put(c, n, q, p0=p0, p1=p1, a=a)
    if on > .05:
        for j in range(2): u = (T * 1.7 + j * .5) % 1; B.put(c, 'legR', q[int(max(0, u - .13) * (len(q) - 1)):int(u * (len(q) - 1)) + 2], w=1.75 * on, a=min(1., on))
def drops(c, T, p, s, rate=7., dir_=-1., n=5):
    """sweat: short strokes that fly off his head"""
    for i in range(n):
        b = math.floor(T * rate) - i; t = T - b / rate; g = np.random.default_rng(int(b) % 997 + 5)
        if 0 <= t < .42: a = g.uniform(.5, 1.15); v = g.uniform(260, 420) * s; q = lambda t: A_(p) + (dir_ * math.cos(a) * v * t + dir_ * 60 * s, -math.sin(a) * v * t + 900 * s * t * t - 40 * s); z = q(t); B.put(c, 'small', np.linspace(z, q(t + .035), 4), w=.62, a=1 - t / .5)


# ================================================================ 1  frame one: he runs, it pours, and when he stops to look into his pockets there is nothing
W1 = dict(x=1890., y=600., r=225., s=.80); tS = S(1469) + .02; NIGHT.append((0., S(16)))
B.foreign(_w := np.load(LF + '/room/writing.npz')['b'], 1388, 1560)
look(0., 1590, 1080, S0)
sp1 = Spin((-1., 235.), (tS, 235.), (tS + .32, 30.), (tS + .55, -52.), (tS + .95, 22.), (tS + 1.3, 0.), (9., 0.))
def pockets(T):
    a = K.Act(**stand(W1['x'], W1['y'] + W1['r'] * .96, W1['s'], smile=0., fx=.3)); a.go(tS + .30, .16, 'out', fx=0., fy=0., lean=0., tilt=6); a.go(tS + .62, .25, 'io', fx=0., fy=.9, tilt=16, bend=8, **hands(-30, 74, 34, 74)); a.go(tS + .95, .2, 'back', **hands(-78, 62, 80, 62)); a.go(tS + 1.12, .2, 'io', fy=0., tilt=4, bend=0, smile=-.5, brow=1, ba=14); a.go(tS + 1.75, .06, lid=1); a.go(tS + 1.83, .06, lid=0); a.go(S(1531), .16, 'out', **hands(-96, -22, 98, -26)); a.go(S(1531), .16, 'out', tilt=-6); return a(T)
def legs(c, T, x=2085., y=70., s=.62):
    """on frame one somebody is already sitting on the edge of the board. Nobody sees it the first time"""
    for k, d, ph in (('legL', -26, 0.), ('legR', 26, .9)): w = math.sin(T * 1.9 + ph) * 9; B.put(c, k, K.resample(K.smooth(K.resample(A_([(x + d * s, y - 70 * s), (x + d * s + 4, y + 10 * s), (x + (d + w) * s, y + 150 * s)]), 4.), 3), 3.), w=.9)
def rain(c, T, T0, T1, src, x1, y1, rate=6.5, seed=0, k=.36):
    """notes fall out of the machine and down the board"""
    for i in range(int(math.floor(min(T, T1) * rate)), int(math.floor(T0 * rate)), -1):
        t = T - i / rate; g = np.random.default_rng(i % 991 + 31 * seed + 7)
        if t < 0: continue
        if t > 2.2: break
        e = out(t / .35, 2); x = lerp(src[0], x1 + g.uniform(-150, 150), out(t / 1.1, 2)) + 26 * math.sin(t * 5 + i); y = src[1] + (y1 - src[1]) * (t / 1.55) ** 1.25 - 40 * math.sin(min(1, t / .4) * pi); note(c, x, y, k * (.4 + .6 * e), g.uniform(-25, 25) + 30 * math.sin(t * 4.2 + i * 2), math.cos(t * 5.5 + i) * .28 + .72, .5 * math.sin(t * 6 + i))
@scene(0., S(1543 - 1) + 1 / F)
def hook(c, T):
    x, y, r, s = (W1[k] for k in 'xyrs'); ang = sp1(T); T0 = -2.5
    rain(c, T, T0, tS + .05, (x + 60, y + r * .9), x + 120, 1980)
    ring(c, x, y, r, ang, .45); run = runner(ang / 71., x, y, r, ang, s, even=.45, lift=1.05); p = ease((T - tS - .05) / .3); pose = run if p <= 0 else mixp(run, pockets(T), p); o = BILLY.draw(B, c, **pose); h = o['head'].mean(0)
    if T < tS + .1: drops(c, T, h, s)
    if (q := out((T - tS - .95) / .18, 2)) > 0:
        for sg in (-1, 1): z = o['body'][int(len(o['body']) * .16)]; B.put(c, 'small', K.resample(A_([z, z + (sg * 30 * s * q, 4 * s), z + (sg * 40 * s * q, 34 * s * q), z + (sg * 18 * s * q, 30 * s * q), z + (0, 8 * s)]), 3.), w=.8)
    legs(c, T)


# ================================================================ 2  the rest of the first meeting
TIP = lambda f: A_([np.interp(f, (175, 180, 185, 190, 195, 200), v) for v in ((1898, 2033, 2003, 1990, 1907, 1885), (748, 696, 730, 787, 830, 965))])      # his real finger tip
a.go(N(141), .08, 'snap', hair=2.0, eye=1.5, mo=1, sy=1.10, fx=.9, fy=.3, ny=-16); a.go(N(141), .08, 'snap', **hands(-84, -62, 88, -66))          # the pen lands beside his chin
a.go(N(145), .22, 'into', bl=.42, lean=-16, sy=.92, ny=0, hair=.8, fx=.2, fy=.7, eye=1., mo=0, lid=1); a.go(N(146), .2, 'io', al=1.25, **hands(-34, -104, 40, -104))
a.go(N(160), .10, 'out', lid=0, fy=-.6, fx=0.); a.go(N(162), .35, 'io', bl=.86, lean=-4, sy=1., hair=1., fx=-.95, fy=-.25, smile=0, mw=.8, tilt=0); a.go(N(162), .35, 'io', al=1., **hands(-60, 60, 64, 62))      # there is a face behind the hand
a.go(N(170), .18, 'back', **hands(-60, 60, 26, 12))                          # me?
a.go(N(176), .14, 'out', lean=8, x=8, fx=-1., fy=.55, eye=1.35, mo=.8); a.go(N(179), .28, 'io', x=-66, lean=-13, bl=.95, eye=1.1, mo=.35)        # a finger. As long as he is
a.go(N(196), .3, 'io', lean=0, fx=-.4, fy=.4, mo=0, smile=.35, eye=1.); a.go(N(208), .2, 'out', fx=0, fy=0, tilt=6, smile=0, mw=.8); a.go(N(212), .22, 'back', ny=8, **hands(-92, -30, 96, -34)); a.go(N(226), .3, 'io', ny=0, tilt=0, **hands(-60, 62, 64, 62)); a.go(N(230), .4, 'io', x=0., bl=1.)      # money? He has no idea either
def touch(T, p):
    """his hand and the real finger tip meet"""
    f = SRCF(T); k = ease((f - 179) / 6) * (1 - ease((f - 191) / 9))
    if k <= 0: return p
    q = dict(p); o = BILLY.curves(**{**p}); t = TIP(f) + (13, -6); sh = o['armL'][0]; w = t - sh; q['hlx'], q['hly'] = lerp(p['hlx'], w[0] - HD['L'][0], k), lerp(p['hly'], w[1] - HD['L'][1], k); q['al'] = lerp(1., 1.02 * np.hypot(*w) / BILLY.la['L'], k) if np.hypot(*w) > 90 else 1.; return q
SRCF = lambda T: M.SRCF(T)
SC.pop()                                                                     # (naming is drawn below, with the touch)
SC.insert(0, (0., S(1542) + 1 / F, hook)) if not any(f is hook for *_, f in SC) else None


# ================================================================ 3  time and energy: the pen draws under his feet
look(S(150), 2240, 760, 2.45, .8); look(S(246), 2210, 1000, 2.05, 1.0); look(S(384), 2230, 1010, 2.0, .6)
a.go(N(247), .12, 'out', fx=.7, fy=.95, eye=1.2, smile=.2); a.go(N(250), .1, 'snap', fly=-46, flx=14, mo=.7, hair=1.6); a.go(N(250), .1, 'snap', **hands(-86, -40, 90, -44)); a.go(N(258), .3, 'io', fly=0, flx=0, mo=0, hair=1., fx=-.5, **hands(-62, 60, 66, 60))
a.go(N(270), .4, 'io', fx=-.75, fy=1., tilt=-8, lean=-6, bend=-8, eye=1.); a.go(N(300), .25, 'io', fx=0., fy=0., tilt=5, lean=0, bend=0); a.go(N(309), .06, lid=1); a.go(N(311), .06, lid=0)
a.go(N(326), .35, 'io', fx=-.8, fy=1., tilt=-12, lean=-12, bend=-12, **hands(-70, 40, -8, 74)); a.go(N(374), .3, 'io', fx=-.7, fy=.9, tilt=-6, lean=-8, smile=.3); a.go(N(392), .25, 'io', fx=.7, fy=1., tilt=14, lean=6, bend=8, **hands(-62, 62, 66, 50))
a.go(N(412), .2, 'out', fx=0., fy=0., tilt=0., lean=0, bend=0, smile=.9, mw=1.); a.go(N(414), .22, 'back', el=-1, er=1, al=1.15, **hands(-66, -52, 72, -54))      # energy? He has plenty
@scene(S(57), CUT[460])
def meeting(c, T): BILLY.draw(B, c, **touch(T, a(T)))


# ================================================================ 4  "to make the money": down his own line into the clock, and it turns
P4 = CUT[460]; B.own('ring big small', P4, CUT[1204]); look(P4, 2230, 1290, 2.2); tL = S(471); tR = S(486)
sp4 = Spin((tL - .3, 0.), (tL, 0.), (tL + .1, 60.), (tL + .3, -40.), (tL + .5, 0.), (tR, 0.), (tR + .5, 150.), (CUT[633], 168.), (S(690), 185.), (S(691), 185.))
W4 = dict(x=RC[0], y=RC[1], r=RR, s=.36); aLq = np.asarray(INK['aL'].c, float)
def in_wheel(T, ang, **k): return runner(ang / 75., W4['x'], W4['y'], W4['r'], ang, W4['s'], **k)
def hands_of_clock(c, T, t0):
    """the two hands fall over when he lands"""
    e = min(1., spring(T - t0, .35, 14.)) if T > t0 else 0.; pv = A_((2033., 1108.))
    if T < t0 + .5:
        for n, g in (('big', -118.), ('small', 40.)): B.put(c, n, (np.asarray(INK[n].c, float) - pv) @ Rt(g * e).T + pv + (0, 62 * into(cl((T - t0) / .4), 2)), a=1 - cl((T - t0 - .28) / .2))
@scene(P4, CUT[633])
def machine(c, T):
    ang = sp4(T); hands_of_clock(c, T, tL); ring(c, W4['x'], W4['y'], RR, ang, 0., ticks=ease((T - tL - .2) / .3))
    u = cl((T - P4 + .10) / (tL - P4 + .10)); sit = dict(s=.36, ll=1.5, bl=.72, kl=-1, kr=-1, lean=-16, mo=.8, eye=1.3, hair=1.7, hx=.9, fx=-.4, **feet(.36, (-52, 26), (-46, 34)), **hands(-60, -70, 70, -76))
    if T < tL: i = into(u, 1.6) * (len(aLq) - 1); j = int(i); p = aLq[j] + (aLq[min(j + 1, len(aLq) - 1)] - aLq[j]) * (i - j) if u < 1 else aLq[-1]; pose = dict(sit, x=p[0] - H0[0], y=p[1] - 8 - H0[1])
    else:
        g = K.Act(**stand(RC[0], RC[1] + 88, .36, lid=0., smile=0.)); g.go(tL - 1, .01, 'lin', y=RC[1] + 88 - 60 * .36 - H0[1], bl=.5, lid=1, tilt=20, hair=.8, **feet(.36, (-22, 22), (22, 22))); g.go(tL + .16, .2, 'back', **stand(RC[0], RC[1] + 88, .36, lid=0., hair=1.1, tilt=0.)); g.go(tL + .3, .14, 'out', fx=-.8); g.go(tL + .42, .14, 'out', fx=.8); pose = g(T)
        k = ease((T - tR) / .25); pose = pose if k <= 0 else mixp(pose, in_wheel(T, ang, lift=ease((T - tR) / .6)), k)
    BILLY.draw(B, c, **pose)


# ================================================================ 5  "you only have so much time": the giant pen takes the wheel. "so much energy": three lines, one after another
P5 = CUT[633]; B.own('aL aR bL bR tip boxT boxR boxL S bar w1 w2 w3', P5, CUT[1204]); B.foreign(np.load(LF + '/room/writing.npz')['a'], 617, 1188)
look(P5, 2230, 1290, 2.2); look(S(652), 2110, 1150, 2.75, .7); look(S(758), 2400, 1230, 2.5, .55)
PEN = lambda f: float(np.interp(f, (692, 696, 700, 704, 708, 712), (0, -75, -135, -215, -315, -435)))      # how far the real pen has gone round the real clock
tP = S(692); sp5 = Spin((S(712), -560.), (S(717), -210.), (S(724), 40.), (S(731), -26.), (S(739), 8.), (S(744), 0.), (S(747), 0.), (S(757), 165.), (S(809), 120.), (CUT[968], 150.)); A5 = sp4(tP)
def wheel5(T): return sp4(T) if T < tP else A5 + (PEN(M.SRCF(T) + (T * F - round(T * F))) if T < S(712) else PEN(712) + sp5(T))
def first_note(c, T, t0, y=CN[1] + 10, hang=.55, fall=1.2):
    """out of the slot, it hangs there, it falls"""
    e = back((T - t0) / .5, 1.1) * hang + ease((T - t0 - .75) / .3) * (1.05 - hang); t = T - t0 - 1.05; x = CN[0] + 95 + 175 * e
    if T > t0 and t < fall: note(c, x + 30 * max(0, t) + 24 * math.sin(max(0, t) * 5), y + 420 * max(0, t) ** 1.6, .52, 26 * math.sin(max(0, t) * 4.4), 1., .2)
def rest_of_machine(c, T, on=1., e=(1., 1., 1.), box_=True, sq=0.):
    for n in ('aL', 'aR'): B.put(c, n)
    line(c, 'bL', T=T, on=on); line(c, 'bR', T=T, on=on * e[1]); B.put(c, 'tip'); waves(c, T, e); box_ and box(c, sq=sq)
@scene(P5, CUT[841])
def limits(c, T):
    ang = wheel5(T); t = T - tP; en = [1 - ease((T - S(f)) / .28) for f in (781, 792, 803)]; first_note(c, T, P5 + .12); sq = .05 * math.sin(T * 24) * (T < P5 + .6); rest_of_machine(c, T, on=1. if T < tP or T > S(752) else 0., e=en, sq=sq); ring(c, *RC, RR, ang)
    tired = .15 + .5 * ease((T - S(765)) / 1.); run = in_wheel(T, ang, tired=tired, lift=1. if T < S(700) else ease((T - S(747)) / .3) * (1 - .3 * tired))
    if T < tP - .03: pose = dict(run); pose.update(fx=lerp(run['fx'], -.8, ease((T - S(672)) / .3)), mo=ease((T - S(680)) / .2) * .8)
    elif T < S(717):                                                        # he is taken along, flat against the wheel
        d = PEN(M.SRCF(T)) if T < S(712) else PEN(712) + sp5(T); th = math.radians(90 + d); h = RC + A_((math.cos(th), math.sin(th))) * RR * .42; pose = dict(x=h[0] - H0[0], y=h[1] - H0[1], s=.36, rot=d, ll=1.5, bl=.66, mo=1, eye=1.6, hair=1.9, tilt=30, **feet(.36, (-42, 26), (40, 28)), **hands(-88, -30, 92, -20)); pose = mixp(run, pose, ease(t / .07 + .2))
    else:
        g = K.Act(**dict(stand(RC[0] + 6, RC[1] + 88, .36), y=RC[1] + 88 - 24 - H0[1], tilt=26, lid=1., smile=-.3, mw=.8, lean=8, bend=6, **feet(.36, (-34, 20), (36, 20)), **hands(-46, 72, 50, 70))); g.go(S(721), .25, 'io', tilt=-14, lean=-6); g.go(S(728), .25, 'io', tilt=16, lean=4, lid=0, eye=.8); g.go(S(735), .2, 'io', fx=-1., fy=.1, tilt=-4, eye=1.2); g.go(S(741), .1, 'snap', **stand(RC[0] + 4, RC[1] + 88, .36, hair=1.9, mo=.8, eye=1.4, fx=-.9, lid=0., lean=6)); pose = g(T); k = ease((T - S(745)) / .22); pose = pose if k <= 0 else mixp(pose, run, k)
    o = BILLY.draw(B, c, **pose)
    if T < tP - .1 or T > S(752): drops(c, T, o['head'].mean(0), .36, 6.)


# ================================================================ 6  a toilet cleaner, a lawyer: one clock
P6, P6b, P6c = CUT[841], CUT[968], CUT[1104]; look(P6, 2110, 1240, 2.1); look(P6b, 2560, 1080, S0); look(S(1130), 2265, 1080, S0, .55)
sp6 = Spin((P6, 160.), (CUT[1204], 172.)); TX, TB = 2650., 1330.; t20 = S(907)
def tie(c, o, s, T, lag=0.):
    n, b = o['body'][-1], o['body'][len(o['body']) // 3]; d = (b - n) / (np.hypot(*(b - n)) + 1e-6); e = A_((-d[1], d[0])); sw = 14 * s * math.sin(T * 11) - 20 * s; q = [n, n + d * 20 * s + e * 13 * s, n + d * 92 * s + e * sw * .9, n + d * 112 * s + e * sw, n + d * 86 * s + e * (sw - 17 * s), n + d * 20 * s - e * 11 * s, n]; q = A_(q); B.fill(c, q); B.put(c, 'legR', K.resample(q, 2.), w=.8)
def brush(c, o, s, T):
    h = o['armR'][-1]; a_ = -.9 + .35 * math.sin(T * 13); d = A_((math.cos(a_), math.sin(a_))); e = A_((-d[1], d[0])); B.put(c, 'legR', K.resample(A_([h - d * 26 * s, h + d * 92 * s]), 2.), w=.85); z = [h + d * (92 + 13 * i) * s + e * (22 if i % 2 else -22) * s for i in range(5)]; B.put(c, 'hair', K.resample(A_(z), 2.), w=.8)
def count(T):
    """how many notes of twenty lie on the lawyer's pile"""
    return 50 * (.62 * ease((T - S(1040)) / 1.05) + .38 * ease((T - P6c) / .6)) if T < P6c else 50 * (.62 + .38 * ease((T - P6c) / .6))
@scene(P6, CUT[1204])
def jobs(c, T):
    ang = sp6(T); one = T - t20
    if one > 0: x = lerp(CN[0] - 100, 1850., ease(one / .55)); y = lerp(CN[1], 1290., ease(one / .7)) - 90 * math.sin(pi * cl(one / .7)); e = ease((one - .45) / .25); note(c, x, y, .52, -30 * math.sin(one * 5) * (1 - e), 1., 0., a=1.) if e < 1 else tower(c, 1850., 1290., 1)
    n = count(T)
    if T > P6b: tower(c, TX, TB, n) if n >= 1 else None
    if P6b < T and n < 49.5 and n > .5:
        for i in range(5): u = (T * 5.2 + i / 5) % 1; p = K.np.asarray((1 - u) ** 2 * A_((CN[0] + 150, CN[1] - 40)) + 2 * u * (1 - u) * A_((TX - 40, TB - n * 19 - 420)) + u * u * A_((TX, TB - n * 19 - 30))); note(c, p[0], p[1], .5, 120 * u + 50 * i, 1. - .5 * abs(math.sin(u * 7)), 0.)
    rest_of_machine(c, T, on=1., e=[.75 - .3 * ease((T - P6c) / 2)] * 3, sq=.05 * math.sin(T * 30) * (.5 < n < 49.5)); ring(c, *RC, RR, ang)
    law = T > S(990); o = BILLY.draw(B, c, **in_wheel(T, ang, tired=.3 if not law else .35)); (tie if law else brush)(c, o, .36, T); drops(c, T, o['head'].mean(0), .36, 6.)


# ================================================================ 7  capped: his real hand is the lid
P7 = CUT[1204]; look(P7, 1745, 1080, S0); CAP = np.load(LF + '/room/cap.npz') if os.path.exists(LF + '/room/cap.npz') else None
def lid(f, x):
    """the lower edge of his real hand above x, smoothed over three frames"""
    if CAP is None: return np.nan
    i = int(np.clip(round(f) - 1204, 1, len(CAP['y']) - 2)); q = [np.interp(x, CAP['x'], r) for r in CAP['y'][i - 1:i + 2]]; q = [v for v in q if np.isfinite(v) and 1050 < v < 1500]; return float(np.median(q)) if q else np.nan
@scene(P7, CUT[1592])
def capped(c, T):
    f = M.SRCF(T); x = 2205.; s = .56; grow = ease((T - P7) / (S(1256) - P7)); top = lerp(2330., 1490., grow); l = lid(f, x - 10); n = int((2160 - top) / 19) + 2; tower(c, x, top + (n - 1) * 19, n); full = 402 * s; y0 = top - full; press = max(0., min((l if np.isfinite(l) and f > 1256 else -1e9) - y0 + 10, full * .62)); k = press / full
    st = stand(x, top - 6, s, 30, fx=0., smile=.9 * (1 - ease((T - S(1240)) / .3)), **hands(-70, -70 - 30 * abs(math.sin(T * 6)), 74, -70 - 30 * abs(math.sin(T * 6 + 1)))); st.update(fy=-.8 * ease((T - S(1236)) / .25), mo=.7 * ease((T - S(1246)) / .15) * (1 - ease((T - S(1262)) / .2)), eye=1.2)
    if k > 0: st.update(y=st['y'] + press * .55, bl=.72 * (1 - .55 * k), sy=1 - .28 * k, sx=1 + .12 * k, tilt=10 * math.sin(T * 7), brow=1, ba=18, smile=-.7, mo=0., lid=1. if k > .45 else 0., **feet(s, (-30 * s - 26 * k, 148 * s - press * .55), (30 * s + 26 * k, 148 * s - press * .55)), **hands(-62, -112 * (1 - .4 * k), 66, -112 * (1 - .4 * k)))
    o = BILLY.draw(B, c, **st); tie(c, o, s, T); k > .1 and drops(c, T, o['head'].mean(0), s, 7., -1); k > .1 and drops(c, T + .07, o['head'].mean(0), s, 7., 1)


# ================================================================ 8  you stop, it stops
P8, P8b, P9, P10 = CUT[1592], S(1690), CUT[1832], CUT[1924]; B.foreign(np.load(LF + '/room/writing.npz')['c'], 1570, 1816); B.foreign(np.load(LF + '/room/writing.npz')['d'], 1816, 2132)
look(P8, 1580, 1080, S0); look(P8b, 2560, 1010, 2.1); W8 = dict(x=2620., y=640., r=205., s=.72); BX = (2620., 1330.); WV = (2935., 660.)
tStop = S(1712); sp8 = Spin((P8b - 1, 190.), (tStop, 170.), (tStop + 1.1, 34.), (tStop + 1.7, 0.), (tStop + 2.05, -20.), (tStop + 2.5, 0.), (99., 0.))
def conn(k):
    """the two lines from time and energy to the money in the big drawing"""
    return K.resample(K.smooth(K.resample(A_([(2585., 862.), (2578., 960.), (2590., 1060.), (2604., 1150.)]), 4.), 6), 2.) if k == 'bL' else K.resample(K.smooth(K.resample(A_([(2925., 800.), (2900., 930.), (2810., 1050.), (2706., 1160.)]), 4.), 8), 2.)
def big_machine(c, T, ang, on=1., e=(1., 1., 1.), box_=True, sq=0., cut_=0.):
    ring(c, W8['x'], W8['y'], W8['r'], ang, .45); waves(c, T, e, WV, 1.1); [line(c, k, T=T, on=on, path=conn(k)) for k in ('bL', 'bR')] if cut_ <= 0 else None; box_ and box(c, *BX, 1., sq)
def out_note(c, e, dy=0.): note(c, BX[0] + 60 + 235 * e, BX[1] + 14 + dy, .74, 0., 1., .05 * e) if e > 0 else None
@scene(P8b, CUT[2148])
def stops(c, T):
    x, y, r, s = (W8[k] for k in 'xyrs'); ang = sp8(T); k = ease((T - tStop) / 1.3); hang = (T * 1.25) % 1; tB = S(1862); e = .55 + .02 * math.sin(T * 3); e = e if T < tB else .55 * (1 - ease((T - tB - .05) / .5)) + .10 * math.sin(pi * cl((T - tB + .22) / .27)); e = lerp(ease(cl(hang * 1.6)), e, ease((T - tStop - .1) / .4)) if T < tStop + .6 else e; out_note(c, e)
    big_machine(c, T, ang, on=1 - ease((T - tStop) / .8), e=[1 - ease((T - tStop - .3 - .28 * i) / .3) * .92 for i in range(3)]); run = runner(ang / 71., x, y, r, ang, s, even=.45, tired=.35 + .3 * k, lift=1 - .75 * k)
    g = K.Act(**dict(stand(x, y + r * .96, s, smile=0., fx=.4, fy=.4, tilt=12, lean=10), **hands(-30, 84, 44, 84))); g.go(S(1766), .5, 'io', y=y + r * .96 - 52 * s - H0[1], lean=-6, bend=8, tilt=20, fx=.5, fy=.7, ll=1.62, **feet(s, (-86 * s, 42 * s), (72 * s, 44 * s)), **hands(-54, 80, 60, 78)); g.go(P9 + .1, .3, 'io', fx=.7, fy=.95, tilt=16); g.go(tB - .12, .2, 'io', eye=1.3, lean=4); g.go(S(1885), .3, 'io', fx=0., fy=0., tilt=2, eye=1., lean=-4); g.go(P10 + .1, .3, 'io', fx=-.7, fy=.2)
    g.go(S(1950), .25, 'back', ny=8, tilt=8, fx=0., fy=0., **hands(-92, -18, 96, -22)); g.go(S(1970), .35, 'io', ny=0, **hands(-54, 80, 60, 78)); g.go(S(1996), .3, 'io', mo=1., lid=1, tilt=-14, **hands(-30, -96, 96, -84)); g.go(S(2012), .4, 'io', mo=0., tilt=24, **hands(-54, 80, 60, 78)); zz = S(2024); g.go(zz, .55, 'io', x=x - 74 - H0[0], y=y + r * .96 - 26 * s - H0[1], rot=0., lean=62, bend=-18, tilt=-30, bl=.74, smile=.25, mw=.8, fx=.2, fy=.2, **feet(s, (-108 * s, 8 * s), (-86 * s, 16 * s)), **hands(20, 60, 58, 66))
    pose = run if T < tStop + 1. else mixp(run, g(T), ease((T - tStop - 1.) / .5)); br = math.sin(2 * pi * T / 2.6) if T > zz + .5 else 0.; pose = {**K.Man.REST, **pose}; pose.update(bl=pose['bl'] * (1 + .03 * br), ny=pose['ny'] - 3 * br); o = BILLY.draw(B, c, **pose); T < tStop and drops(c, T, o['head'].mean(0), s, 7.)
    if T > S(2094): q = WRD['zzz']; B.put(c, q, q.c + (0, 4 * br))
NIGHT.append((S(2088), CUT[2422])); B.own('', 0)


# ================================================================ 9  "eliminate the connection": he does it himself, with the real eraser, in the dark
P11, P12, P13 = CUT[2148], CUT[2422], CUT[2560]; B.foreign(np.load(LF + '/room/writing.npz')['e'], 2132, 2406); look(P11, 2500, 1080, S0)
E0, E1, E2 = A_((2790., 2040.)), A_((2960., 1010.)), A_((2500., 1010.)); tG, tU, tW, tX, tI = S(2184), S(2196), S(2258), S(2300), S(2376)
def er(T):
    """the eraser: where, turned how far"""
    if T < tU: return E0 + (0, 3 * math.sin(T * 60) * ease((T - tG) / .2)), -38. * (1 - .2 * ease((T - tG) / .3))
    u = (T - tU) / (tW - .12 - tU); n = 4; st_ = min(n, math.floor(cl(u) * n) + ease(min(1, (cl(u) * n % 1) * 1.7))) / n if u < 1 else 1.; p = E0 + (E1 - E0) * st_; a_ = lerp(-30., -84., ease(cl(u) * 1.2))
    if T >= tW:
        v = (T - tW) / (tX - tW); w = ease(v) if v < 1 else 1.; p = E1 + (E2 - E1) * w + (0, 46 * math.sin(w * 5 * pi) * (v < 1)); a_ = -84 + 9 * math.sin(w * 5 * pi)
    return p, a_
@scene(P11, P12)
def cut_it(c, T):
    x, y, r, s = (W8[k] for k in 'xyrs'); p, an = er(T); gone = T > tX; q = .10
    slots = [(T - t0) for t0 in (tI, tI + .95)]; out_note(c, 0)
    for i, t in enumerate(slots):
        if t > 0: e = back(t / .45, 1.2) * .62 + ease((t - .6) / .25) * .5; z = max(0., t - .85); z < 1.4 and note(c, BX[0] + 60 + 235 * e + 40 * z, BX[1] + 14 + 380 * z ** 1.5, .74, 18 * math.sin(z * 5), 1., .06)
    ring(c, x, y, r, 0., .45); waves(c, T, (.08, .08, .08), WV, 1.1); jig = .06 * math.sin(T * 40) * (tI - .35 < T < tI + .1); box(c, *BX, 1., jig)
    for k in ('bL', 'bR'):                                                   # what the felt has passed is gone, a breath of it stays
        l = conn(k)
        if T < tW: B.put(c, 'bL' if k == 'bL' else 'bR', l)
        else:
            keep = l[:, 0] < p[0] - 40; w = np.nonzero(keep)[0]; B.put(c, k, l, a=q)
            if len(w) > 3 and not gone: B.put(c, k, l[w[0]:w[-1] + 1], a=1. - q)
    tE = S(2160); g0 = dict(x=x - 74 - H0[0], y=y + r * .96 - 26 * s - H0[1], s=s, lean=62, bend=-18, tilt=-30, bl=.74, smile=.25, mw=.8, fx=.2, fy=.2, lid=1, ll=1.62, kl=1, kr=-1, **feet(s, (-108 * s, 8 * s), (-86 * s, 16 * s)), **hands(20, 60, 58, 66))
    if T < tG: g = K.Act(**g0); g.go(tE, .08, lid=0, eye=1.2); g.go(tE + .45, .3, 'io', **stand(x, y + r * .96, s, fx=.6, fy=.8, smile=.3, lid=0)); g.go(tE + .75, max(.1, tG - tE - .8), 'io', x=E0[0] - 150 - H0[0], y=E0[1] - 148 * s + 60 - H0[1]); pose = g(T); sw = math.sin((T - tE) * 24) * cl((T - tE - .75) / .1); T > tE + .75 and pose.update(**feet(s, (-34 * s + 46 * s * sw, 148 * s - 30 * s * max(0, sw)), (34 * s - 46 * s * sw, 148 * s - 30 * s * max(0, -sw))))
    else:
        if T < tW: h = p + (-150 * s, 120 * s + 40); lean = 30 + 12 * math.sin(T * 9)
        elif not gone: h = p + (-190 * s, 80 * s); lean = -18 + 10 * math.sin(T * 14)
        else: h = p + (-205 * s, 60 * s); lean = lerp(-18, 12, ease((T - tX) / .4))
        ph = T * 2.2 * (T < tX); f1, f2 = math.sin(2 * pi * ph) * 40 * s, -math.sin(2 * pi * ph) * 40 * s; pose = dict(x=h[0] - H0[0], y=h[1] - H0[1], s=s, ll=1.62, bl=.72, lean=lean, kl=1, kr=-1, fx=.7, fy=-.2, smile=.2, tilt=0, **feet(s, (-40 * s + f1, 146 * s), (40 * s + f2, 146 * s))); o = BILLY.curves(**pose); sh = o['armL'][0]; t1, t2 = p + Rt(an) @ (-60, 0), p + Rt(an) @ (40, 0); v1, v2 = (t1 - sh) / s, (t2 - sh) / s; pose.update(al=max(1., np.hypot(*v1) / BILLY.la['L'] * 1.05), **hands(*v1, *v2)) if not gone else pose.update(**hands(-40, 88, *(v2 * min(1., 125 / np.hypot(*v2)))))
        if gone: a9 = K.Act(fx=.7, fy=.6, lid=0., tilt=8., smile=.1, hair=1., eye=1., ny=0.); a9.go(S(2322), .06, lid=1); a9.go(S(2325), .06, lid=0); a9.go(S(2336), .2, 'io', fx=0., fy=0.); a9.go(S(2356), .2, 'io', fx=.6, fy=.8); a9.go(tI + .12, .08, 'snap', hair=2., eye=1.5, ny=-14); a9.go(tI + .32, .3, 'io', hair=1.1, eye=1.15, ny=0.); a9.go(tI + .42, .16, 'out', fx=0., fy=0., smile=1., tilt=0.); pose.update(a9(T))
    B.thing(c, 'eraser', *p, an, 1.05); BILLY.draw(B, c, **pose)


# ================================================================ 10  graduate: nobody pushes the notes any more, and they lift him to the real edge of the board
W_ = np.load(LF + '/room/writing.npz'); hm = np.zeros_like(W_['g']); hm[372 // 2:566 // 2, 2070 // 2:2556 // 2] = 255; B.foreign(np.minimum(np.maximum(W_['g'], W_['h']), 255 - hm), 2406, 2653)
RAIL = np.load(LF + '/room/rail.npy') if os.path.exists(LF + '/room/rail.npy') else np.zeros(3840); look(P12, 2500, 1080, S0); look(S(2478), 2500, 620, S0, 1.5); look(P13, 2500, 470, S0)
def hat(c, o, s, p, low=0.):
    """a straw hat: a brim and a crown"""
    hd = o['head']; m = hd.mean(0); ax, ay = BILLY.ax, BILLY.ay; t = m - ay * (52 - 40 * low) * s; q = lambda *v: A_([t + ax * a_ * s + ay * b_ * s for a_, b_ in v]); cr = q((-52, 0), (-46, -46), (-20, -62), (20, -62), (46, -46), (52, 0)); br = q((-118, 8), (-60, -2), (0, 6), (60, -2), (118, 8)); f = lambda v: K.resample(K.smooth(K.resample(v, 3.), 3), 3.); cr, br = f(cr), f(br); cr, br = cr + (0, p), br + (0, p); B.fill(c, np.r_[cr, br[::-1]]); B.put(c, 'boxL', cr, w=.9); B.put(c, 'boxL', br, w=1.)
def lounge(x, y, s, T): w = math.sin(T * 2.1) * 8; return dict(x=x - H0[0], y=y - H0[1], s=s, ll=1.7, bl=.72, lean=-24, bend=-8, tilt=4, fx=0., fy=0., smile=.9, kl=-1, kr=-1, el=-1, er=1, **feet(s, (78 * s, 40 * s), (96 * s, 26 * s + w * s)), **hands(-54, -44, 40, -66))
@scene(P12, END + 1)
def owner(c, T):
    s = .8; X = 2790.; up_ = ease((T - P12 - .1) / (S(2520) - P12)); yT = lerp(1560., 150., up_); n = int((2160 - yT) / 19) + 2
    if T < P13: tower(c, X, yT + (n - 1) * 19, n + cl((T * 9) % 1), part=(T * 9) % 1); o = BILLY.draw(B, c, **lounge(X - 10, yT - 26 * s, s, T))
    else:
        yT = 150.; n = int((2160 - yT) / 19) + 2; tower(c, X, yT + (n - 1) * 19, n); x1 = 2560.; yr = RAIL[int(x1)] - 8; g = K.Act(**lounge(X - 10, yT - 26 * s, s, T)); g.go(P13 + .02, .3, 'io', **stand(X - 30, yT - 4, s, fx=-.8, fy=-.3, smile=.6)); w = math.sin(T * 2.3) * 14
        sit = dict(x=x1 - H0[0], y=yr - H0[1], s=s, ll=1.62, bl=.72, lean=-3, tilt=0, fx=0., fy=0., smile=.9, bend=0., kl=-1, kr=1, **feet(s, (-30 * s, 150 * s), (30 * s + w * s, 146 * s)), **hands(-92, 104, 92, 104)); g.go(P13 + .36, .42, 'io', **sit); pose = g(T); hop = math.sin(pi * cl((T - P13 - .36) / .42)) * 90; pose['y'] = pose.get('y', 0.) - hop; pose.update({k: sit[k] for k in ('flx', 'fly', 'frx', 'fry')}) if T > P13 + .8 else None; o = BILLY.draw(B, c, **pose)
        t = T - at('owner'); t > -.02 and hat(c, o, s, -420 * (1 - out((t + .02) / .24, 2)), ease((t - .42) / .22))
