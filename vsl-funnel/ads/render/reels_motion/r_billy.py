"""billy: "Rich people can still be poor"
He draws a stick man on a real whiteboard and calls him Billy. The drawing hears it. It is made of his own strokes, lifted off the board (../lab/marker.py), and the diagram he draws round it turns out to be a machine with Billy as its motor."""
import math
from vert import *
from motion import *
from vert import at, end                                                     # reel second he says something (motion has its own at)
import vert as V, motion as M, marker as K, numpy as np
pi = math.pi; A_ = np.array


# ================================================================ the cut: his own pauses stay where Billy acts in them
KEEP = [(1404, 1543), (16, 428), (460, 609), (633, 809), (841, 952), (968, 1074), (1104, 1172), (1204, 1372), (1577, 1805), (1832, 1908), (1924, 2116), (2148, 2404), (2422, 2528), (2560, 2650)]      # frames of clean.mp4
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
    for t, x1, y1, s1, d in sorted(PLAN, key=lambda q: q[0]):
        if T >= t - 1e-4: e = ease((T - t) / d) if d > 0 else 1.; x, y, s = lerp(x, x1, e), lerp(y, y1, e), s * (s1 / s) ** e
    w, h = 1080 / s, 1920 / s; return min(max(x, w), 3840 - w), min(y, 2160 - h), s      # upwards it may leave the picture: the wall and the edge of the board go on there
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
    T0 = round(c.T * F) / F; T = T0 + (c.T - T0) * .42                       # a short shutter: a man of nine thin lines has to stay readable while he runs
    for a, b, f in SC:
        if a - 1e-4 <= T0 < b - 1e-4: f(c, T)
shot(-1., END + 1., dim=0.)(all_)
# ================================================================ 2  "let's call him Billy": he notices, he thinks, he looks at us
B.own(MAN, S(57), CUT[1204])
look(S(16), 2240, 1080, S0); look(S(45), 2372, 620, 3.1, .85)
a = K.Act()
N = lambda f: S(f)
a.go(N(64), .1, 'out', ex=1., ey=-.45)                                      # the pen scratches beside his ear: only the two dots move
a.go(N(78), .08, 'out', ex=0., ey=0.)                                       # back to us, as if nothing had happened
a.go(N(85), .13, 'out', ex=.6, fx=.85, fy=-.35, tilt=5, smile=.45)          # and again, this time with the whole head
a.go(N(103), .5, 'io', fx=1., fy=-.5, tilt=1, smile=.2)                     # he reads what it writes
a.go(N(112), .3, 'io', fx=-.35, fy=.95, tilt=16, ex=-.4, ey=.5, smile=.1, bend=10); a.go(N(114), .3, 'back', hlx=30, hly=44, el=1)     # himself: a hand
a.go(N(124), .22, 'io', fx=.8, fy=-.35, tilt=2, ex=.4, ey=0, bend=0, smile=0, mw=.8); a.go(N(126), .3, 'io', hlx=62, hly=20)       # the name. Me?
a.go(N(133), .2, 'io', fx=0, fy=.05, ex=0, ey=0, tilt=4)                    # us
a.go(N(143), .07, 'lin', lid=1); a.go(N(146), .07, 'lin', lid=0)
@scene(S(57), CUT[460])
def naming(c, T): BILLY.draw(B, c, **a(T))


# ================================================================ things he is surrounded by, all drawn with his own ink
WRD = K.load(LF + '/room/words.npz') if os.path.exists(LF + '/room/words.npz') else {}
RC, RR, H0, FT = A_((2066., 1096.)), 93., BILLY.H, BILLY.foot; HD = BILLY.hand; _rq = np.asarray(INK['ring'].c, float) - RC; _ra = np.degrees(np.arctan2(_rq[:, 1], _rq[:, 0])); _o = np.argsort(_ra); _rr = np.hypot(*_rq.T)[_o] / RR; _ra = _ra[_o]
_ta = np.radians(np.arange(-58., -58. - 374., -2.)); _k = np.exp(-.5 * (np.arange(-60, 61) / 22.) ** 2); _k /= _k.sum(); _rqs = A_([(math.cos(q), math.sin(q)) for q in _ta]) * RR * A_([(np.interp((math.degrees(q) + np.arange(-60, 61) + 180) % 360 - 180, _ra, _rr, period=360) * _k).sum() for q in _ta])[:, None]      # the same ring for large sizes: closed, the wobble of a small circle would be a dent in a big one
RINGB = INK['ring'].part(.07, .90)
def rho(a, even=0.): """how far the ring is from its middle in direction a (degrees): he did not draw a perfect circle"""; return lerp(float(np.interp((a + 180) % 360 - 180, _ra, _rr, period=360)), 1., even)
Rt = lambda a: A_([[math.cos(math.radians(a)), -math.sin(math.radians(a))], [math.sin(math.radians(a)), math.cos(math.radians(a))]])
class Spin:
    """a wheel: (second, degrees a second), ... -> its angle, a pure function of time"""
    def __init__(s, *k): s.t, s.w = A_([a for a, _ in k], float), A_([b for _, b in k], float); s.a = np.r_[0, np.cumsum((s.w[1:] + s.w[:-1]) / 2 * np.diff(s.t))]
    def __call__(s, t): t = min(max(t, s.t[0]), s.t[-1]); i = min(len(s.t) - 2, int(np.searchsorted(s.t, t, 'right') - 1)); u = t - s.t[i]; g = (s.w[i + 1] - s.w[i]) / (s.t[i + 1] - s.t[i]); return float(s.a[i] + s.w[i] * u + g * u * u / 2)
def ring(c, x, y, r, ang=0., even=0., ticks=1., a=1., w=1., feet_=True):
    q = (_rq if r < 130 else _rqs) / RR; m = np.hypot(*q.T)[:, None]; q = q / m * lerp(m, 1., even); B.put(c, 'ring' if r < 130 else RINGB, q @ (Rt(ang) * r).T + (x, y), a=a, w=w)
    if ticks > 0:
        for i in range(12):
            b = i * 30 + ang; v = min(1., max(0., (abs((b - 90 + 180) % 360 - 180) - 34) / 14.)) if feet_ else 1.; k = r * rho(i * 30, even)
            if v <= 0: continue
            d = A_((math.cos(math.radians(b)), math.sin(math.radians(b)))); B.put(c, 'small', A_((x, y)) + d * np.linspace(k * .93, k * (.93 - (.15 if i % 3 else .22) * ticks), 4)[:, None], w=.8 * w, a=a * v)
_rk = A_([(0, 62, 0), (.10, 28, 0), (.20, -6, 0), (.30, -40, 0), (.38, -70, 0), (.48, -100, 46), (.58, -78, 88), (.68, -20, 92), (.78, 40, 74), (.88, 84, 36), (.95, 84, 8), (1., 62, 0)], float); _ru = np.linspace(0, 1, 240, endpoint=False); _rx, _ry = (np.interp(_ru, _rk[:, 0], _rk[:, i]) for i in (1, 2)); _g = np.exp(-.5 * (np.arange(-15, 16) / 5.) ** 2); _g /= _g.sum(); _rx, _ry = (np.convolve(np.r_[v[-15:], v, v[:15]], _g, 'valid') for v in (_rx, _ry))
def step(q, v): return float(np.interp(q % 1 * 240, np.arange(241), np.r_[v, v[:1]]))
def feet(s, L, R): return dict(flx=L[0] / s - FT['L'][0], fly=L[1] / s - FT['L'][1], frx=R[0] / s - FT['R'][0], fry=R[1] / s - FT['R'][1])
def hands(lx, ly, rx, ry): return dict(hlx=lx - HD['L'][0], hly=ly - HD['L'][1], hrx=rx - HD['R'][0], hry=ry - HD['R'][1])
def runner(ph, x, y, r, ang, s, lift=1., lean=13., tired=0., even=0., back=1.):
    """he runs at the bottom of the wheel; y = its middle, the ground is the ring itself, bumps included"""
    g0 = y + r * rho(90 - ang, even) * .97; ground = lambda fx: g0 - (r - math.sqrt(max(1., r * r - min(abs(fx), r * .95) ** 2))); hh = (138 - 14 * tired + 9 * math.cos(4 * pi * (ph - .30))) * s; hip = A_((x - 6 * s, g0 - hh)); F_ = []
    for k in (0., .5): fx, fy = step(ph + k, _rx) * lift ** .5 * s, step(ph + k, _ry) * lift * s; F_.append((fx, ground(fx - 6 * s) - fy - hip[1]))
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
STRIP = [INK['legR'].part(.22, .95), INK['bL'].part(.12, .75), INK['bar'].part(.12, .88), INK['small'].part(.16, .9), INK['legL'].part(.3, .92)]
def tower(c, x, base, n, w=230., dy=19., part=1., seed=3, wide=1., a=1.):
    """n notes on top of each other seen from the edge: one line = one note of twenty"""
    g = np.random.default_rng(seed); j = g.uniform(-7, 7, (160, 2)); m = int(math.ceil(n))
    for i in range(m):
        p = part if i == m - 1 else 1.; q = np.linspace(0, 1, 6)[:, None]; B.put(c, STRIP[(i * 7 + i // 5) % 5], A_((x - w / 2 + j[i, 0], base - i * dy + j[i, 1] * .3)) * (1 - q) + A_((x + w / 2 + j[i, 0], base - i * dy - j[i, 1] * .3)) * q, w=wide * (1. if i % 10 != 9 else 1.35), green=True, p1=p, a=a)
WM = {k: np.asarray(INK[k].c, float).mean(0) for k in ('w1', 'w2', 'w3')}
def waves(c, T, e=(1., 1., 1.), at_=None, k=1.):
    """the three wavy lines he drew for energy: e = how much is left in each"""
    for i, n in enumerate(('w1', 'w2', 'w3')):
        q = np.asarray(INK[n].c, float); m = WM[n]; v = q - m; l = max(0., e[i]); v = v * (1, .15 + .85 * l) + np.c_[np.zeros(len(v)), 5 * l * np.sin(v[:, 0] / 17. - T * 9 + i)]; o = m if at_ is None else A_(at_) + (m - WM['w2']) * k; B.put(c, n, v * k + o, a=.16 + .84 * min(1., l * 1.5))
def line(c, n, off=(0, 0), T=None, on=0., p0=0., p1=1., a=1., path=None):
    """one of his connecting lines; on = strength of the pulse that runs along it to the money"""
    q = np.asarray(INK[n].c, float) + off if path is None else path; B.put(c, n, q, p0=p0, p1=p1, a=a)
def drops(c, T, p, s, rate=7., dir_=-1., n=5):
    """sweat: short strokes that fly off his head"""
    for i in range(n):
        b = math.floor(T * rate) - i; t = T - b / rate; g = np.random.default_rng(int(b) % 997 + 5)
        if 0 <= t < .42: a = g.uniform(.5, 1.15); v = g.uniform(260, 420) * s; q = lambda t: A_(p) + (dir_ * math.cos(a) * v * t + dir_ * 60 * s, -math.sin(a) * v * t + 900 * s * t * t - 40 * s); z = q(t); B.put(c, 'small', np.linspace(z, q(t + .035), 4), w=.62, a=1 - t / .5)


# ================================================================ 1  frame one: he runs, it pours, and when he stops to look into his pockets there is nothing
W1 = dict(x=1905., y=585., r=268., s=.95); tS = S(1469) + .02; NIGHT.append((0., S(16)))
B.foreign(_w := np.load(LF + '/room/writing.npz')['b'], 1388, 1560)
look(0., 1590, 1080, S0)
sp1 = Spin((-1., 190.), (tS, 190.), (tS + .32, 30.), (tS + .55, -52.), (tS + .95, 22.), (tS + 1.3, 0.), (9., 0.))
def pockets(T):
    a = K.Act(**stand(W1['x'], W1['y'] + W1['r'] * .96, W1['s'], smile=0., fx=.3)); a.go(tS + .30, .16, 'out', fx=0., fy=0., lean=0., tilt=6); a.go(tS + .62, .25, 'io', fx=0., fy=.9, tilt=16, bend=8, **hands(-30, 74, 34, 74)); a.go(tS + .95, .2, 'back', **hands(-78, 62, 80, 62)); a.go(tS + 1.12, .2, 'io', fy=0., tilt=4, bend=0, smile=-.5, brow=1, ba=14); a.go(tS + 1.75, .06, lid=1); a.go(tS + 1.83, .06, lid=0); a.go(S(1531), .16, 'out', **hands(-96, -22, 98, -26)); a.go(S(1531), .16, 'out', tilt=-6); return a(T)
def rain(c, T, T0, T1, src, x1, y1, rate=8.5, seed=0, k=.54):
    """notes fall out of the machine and down the board"""
    for i in range(int(math.floor(min(T, T1) * rate)), int(math.floor(T0 * rate)), -1):
        t = T - i / rate; g = np.random.default_rng(i % 991 + 31 * seed + 7)
        if t < 0: continue
        if t > 2.2: break
        e = out(t / .35, 2); x = lerp(src[0], x1 + g.uniform(-190, 190), out(t / 1.1, 2)) + 26 * math.sin(t * 5 + i); y = src[1] + (y1 - src[1]) * (t / 1.55) ** 1.25 - 40 * math.sin(min(1, t / .4) * pi); note(c, x, y, k * (.4 + .6 * e), g.uniform(-25, 25) + 30 * math.sin(t * 4.2 + i * 2), math.cos(t * 5.5 + i) * .28 + .72, .5 * math.sin(t * 6 + i))
@scene(0., S(1543 - 1) + 1 / F)
def hook(c, T):
    x, y, r, s = (W1[k] for k in 'xyrs'); ang = sp1(T); T0 = -2.5
    rain(c, T, T0, tS + .05, (x + 40, y + r * .95), x + 40, 2060)
    ring(c, x, y, r, ang, .45); run = runner(ang / 71., x, y, r, ang, s, even=.45, lift=1.05); p = ease((T - tS - .05) / .3); pose = run if p <= 0 else mixp(run, pockets(T), p); o = BILLY.draw(B, c, **pose); h = o['head'].mean(0)
    if T < tS + .1: drops(c, T, h, s)
    if (q := out((T - tS - .95) / .18, 2)) > 0:
        for sg in (-1, 1): z = o['body'][int(len(o['body']) * .16)]; B.put(c, 'small', K.resample(A_([z, z + (sg * 30 * s * q, 4 * s), z + (sg * 40 * s * q, 34 * s * q), z + (sg * 18 * s * q, 30 * s * q), z + (0, 8 * s)]), 3.), w=.8)


# ================================================================ 2  the rest of the first meeting
TIP = lambda f: A_([np.interp(f, (175, 180, 185, 190, 195, 200), v) for v in ((1898, 2033, 2003, 1990, 1907, 1885), (748, 696, 730, 787, 830, 965))])      # his real finger tip
a.go(N(151), .07, 'snap', hair=2.0, eye=1.5, mo=1, sy=1.10, fx=.9, fy=.3, ny=-16); a.go(N(151), .07, 'snap', **hands(-84, -62, 88, -66))          # the pen has struck past his chin and is long gone: now he ducks
a.go(N(154), .13, 'into', bl=.42, lean=-16, sy=.92, ny=0, hair=.8, fx=.2, fy=.7, eye=1., mo=0, lid=1); a.go(N(154), .13, 'io', al=1.25, **hands(-34, -104, 40, -104))
a.go(N(161), .10, 'out', lid=0, fy=-.6, fx=0.); a.go(N(164), .3, 'io', bl=.86, lean=-4, sy=1., hair=1., fx=-.95, fy=-.25, smile=0, mw=.8, tilt=0); a.go(N(164), .3, 'io', al=1., **hands(-60, 60, 64, 62))      # there is a face behind the hand
a.go(N(171), .16, 'back', **hands(-60, 60, 24, 16)); a.go(N(177), .2, 'io', **hands(-60, 60, 62, 66))                          # me?
a.go(N(176), .14, 'out', lean=8, x=8, fx=-1., fy=.55, eye=1.4, mo=1., mw=.75); a.go(N(179), .28, 'io', x=-66, lean=-13, bl=.95, eye=1.3)        # a finger. As long as he is
a.go(N(194), .3, 'io', lean=0, fx=-.4, fy=.4, mo=0, smile=.35, mw=1., eye=1.); a.go(N(208), .2, 'out', fx=0, fy=0, tilt=6, smile=0, mw=.8); a.go(N(212), .22, 'back', ny=8, **hands(-92, -30, 96, -34)); a.go(N(226), .3, 'io', ny=0, tilt=0, **hands(-60, 62, 64, 62)); a.go(N(230), .4, 'io', x=0., bl=1.)      # money? He has no idea either
def touch(T, p):
    """his hand and the real finger tip meet"""
    f = SRCF(T); k = ease((f - 179) / 6) * (1 - ease((f - 191) / 9))
    if k <= 0: return p
    q = dict(p); o = BILLY.curves(**{**p}); t = TIP(f) + (13, -6); sh = o['armL'][0]; w = t - sh; q['hlx'], q['hly'] = lerp(p['hlx'], w[0] - HD['L'][0], k), lerp(p['hly'], w[1] - HD['L'][1], k); q['all'] = lerp(1., max(1., 1.02 * np.hypot(*w) / BILLY.la['L']), k); return q
SRCF = lambda T: M.SRCF(T)
SC.pop()                                                                     # (naming is drawn below, with the touch)
SC.insert(0, (0., S(1542) + 1 / F, hook)) if not any(f is hook for *_, f in SC) else None


# ================================================================ 3  time and energy: the pen draws under his feet
look(S(149), 1850, 1079, S0, .45); look(S(170), 2085, 850, 2.2, .42); look(S(203), 2235, 760, 2.5, .55); look(S(246), 2210, 1000, 2.05, 1.0); look(S(384), 2230, 1010, 2.0, .6)
a.go(N(247), .12, 'out', fx=.7, fy=.95, eye=1.2, smile=.2); a.go(N(250), .1, 'snap', fly=-46, flx=14, mo=.7, hair=1.6); a.go(N(250), .1, 'snap', **hands(-86, -40, 90, -44)); a.go(N(258), .3, 'io', fly=0, flx=0, mo=0, hair=1., fx=-.5, **hands(-62, 60, 66, 60))
a.go(N(270), .4, 'io', fx=-.75, fy=1., tilt=-8, lean=-6, bend=-8, eye=1.); a.go(N(298), .3, 'io', flx=52, fly=26, lean=-9); a.go(N(309), .08, 'snap', flx=16, fly=52, lean=-20, eye=1.4, hair=1.7, mo=.8, **hands(-92, -40, 96, -70)); a.go(N(313), .12, 'out', lean=10, **hands(-96, -66, 88, -30)); a.go(N(318), .16, 'back', flx=0, fly=0, lean=0, tilt=4, bend=0, hair=1., mo=0, eye=1., fx=0., fy=0., **hands(-62, 60, 66, 60)); a.go(N(323), .06, lid=1); a.go(N(325), .06, lid=0)
a.go(N(326), .35, 'io', fx=-.8, fy=1., tilt=-12, lean=-12, bend=-12, **hands(-70, 40, -8, 74)); a.go(N(374), .3, 'io', fx=-.7, fy=.9, tilt=-6, lean=-8, smile=.3); a.go(N(392), .25, 'io', fx=.7, fy=1., tilt=14, lean=6, bend=8, **hands(-62, 62, 66, 50))
a.go(N(412), .2, 'out', fx=0., fy=0., tilt=0., lean=0, bend=0, smile=.9, mw=1.); a.go(N(414), .22, 'back', el=-1, er=1, al=1.15, **hands(-66, -52, 72, -54))      # energy? He has plenty
@scene(S(57), CUT[460])
def meeting(c, T): BILLY.draw(B, c, least=7.5 * ease((T - S(60)) / 1.2), **touch(T, a(T)))      # (no jump in weight when he is taken over)


# ================================================================ 4  "to make the money": down his own line into the clock, and it turns
P4 = CUT[460]; B.own('ring big small', P4, CUT[1204]); look(P4, 2180, 1010, 3.1); look(S(500), 2230, 1290, 2.2, 1.0); tL = S(471); tR = S(486)
sp4 = Spin((tL - .3, 0.), (tL, 0.), (tL + .1, 60.), (tL + .3, -40.), (tL + .5, 0.), (tR, 0.), (tR + .5, 150.), (S(560), 160.), (S(582), 265.), (CUT[633], 265.), (S(655), 185.), (S(690), 185.), (S(691), 185.))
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
    if T > S(556): e = ease((T - S(556)) / .2); pose = {**K.Man.REST, **pose}; pose = dict(pose, fx=lerp(pose['fx'], 1., e), fy=lerp(pose['fy'], .75, e), eye=lerp(1., 1.5, e), smile=lerp(pose['smile'], 1., e), hair=lerp(pose['hair'], 1.6, e))      # a dollar sign
    BILLY.draw(B, c, **pose)


# ================================================================ 5  "you only have so much time": the giant pen takes the wheel. "so much energy": three lines, one after another
P5 = CUT[633]; B.own('aL aR bL bR tip boxT boxR boxL S bar w1 w2 w3', P5, CUT[1204]); WA = np.load(LF + '/room/writing.npz')['a'].copy(); WA[1290 // 2:1540 // 2, 1640 // 2:2050 // 2] = 0; WA[1270 // 2:1540 // 2, 2550 // 2:3010 // 2] = 0; B.foreign(WA, 617, 1188)      # what he writes about money stays: twenty and a thousand an hour
look(P5, 2230, 1290, 2.2); look(S(650), 2092, 1000, 3.7, .7); look(S(758), 2380, 1200, 2.6, .55)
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
P6, P6b, P6c = CUT[841], CUT[968], CUT[1104]; look(P6, 2092, 1000, 3.7); look(S(868), 2070, 1235, 2.28, .7); look(P6b, 2560, 1080, S0); look(S(1130), 2265, 1080, S0, .55)
sp6 = Spin((P6, 160.), (CUT[1204], 172.)); TX, TB = 2705., 1288.; t20 = S(907)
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
    if one > 0: x = lerp(CN[0] - 100, 1835., ease(one / .55)); y = lerp(CN[1], 1318., ease(one / .7)) - 90 * math.sin(pi * cl(one / .7)); e = ease((one - .45) / .25); note(c, x, y, .52, -30 * math.sin(one * 5) * (1 - e), 1., 0., a=1.) if e < 1 else tower(c, 1835., 1338., 1, wide=1.5)
    n = count(T)
    if T > P6b: tower(c, TX, TB, n) if n >= 1 else None
    if P6b < T and n < 49.5 and n > .5:
        for i in range(3): u = (T * 4.6 + i / 3) % 1; p = K.np.asarray((1 - u) ** 2 * A_((CN[0] + 150, CN[1] - 40)) + 2 * u * (1 - u) * A_((TX - 40, TB - n * 19 - 420)) + u * u * A_((TX, TB - n * 19 - 30))); note(c, p[0], p[1], .5, 120 * u + 50 * i, 1. - .5 * abs(math.sin(u * 7)), 0.)
    if T < P6c: rest_of_machine(c, T, e=[.75] * 3, sq=.05 * math.sin(T * 30) * (.5 < n < 49.5))      # then only the clock is left, between the two piles
    law = T > S(990); x, y, r, s = (*RC, RR, .36) if T < P6c else (2088., 1036., 170., .66); ring(c, x, y, r, ang, 0. if T < P6c else .3); o = BILLY.draw(B, c, **runner(ang / 75., x, y, r, ang, s, even=0. if T < P6c else .3, tired=.32)); (tie if law else brush)(c, o, s, T); drops(c, T, o['head'].mean(0), s, 6.)


CAPY += [(P4, P5, 560.), (P5, P6, 560.), (P6, P6b, 560.), (P6b, P6c, 560.), (P6c, CUT[1204], 2960.)]
MUTE += [(at('20') - .06, at('a lawyer,') - .06), (at('a thousand') - .06, at('same amount') - .06)]


# ================================================================ 7  capped: his real hand is the lid
P7 = CUT[1204]; look(P7, 1745, 1080, S0); CAP = np.load(LF + '/room/cap.npz') if os.path.exists(LF + '/room/cap.npz') else None
def lid(f, x):
    """the lower edge of his real hand above x, smoothed over three frames"""
    if CAP is None: return np.nan
    i = int(np.clip(round(f) - 1204, 1, len(CAP['y']) - 2)); q = [np.interp(x, CAP['x'], r) for r in CAP['y'][i - 1:i + 2]]; q = [v for v in q if np.isfinite(v) and 1050 < v < 1500]; return float(np.median(q)) if q else np.nan
@scene(P7, CUT[1577])
def capped(c, T):
    f = M.SRCF(T); x = 2205.; s = .84; grow = ease((T - P7) / (S(1254) - P7)); top = lerp(2460., 1545., grow); l = lid(f, x - 10); n = int((2160 - top) / 19) + 2; tower(c, x, top + (n - 1) * 19, n); full = 402 * s; y0 = top - full; press = max(0., min((l if np.isfinite(l) and f > 1256 else -1e9) - y0 + 10, full * .62)); k = press / full
    st = stand(x, top - 6, s, 30, fx=0., smile=.9 * (1 - ease((T - S(1240)) / .3)), **hands(-70, -70 - 30 * abs(math.sin(T * 6)), 74, -70 - 30 * abs(math.sin(T * 6 + 1)))); st.update(fy=-.8 * ease((T - S(1236)) / .25), mo=.7 * ease((T - S(1246)) / .15) * (1 - ease((T - S(1262)) / .2)), eye=1.2)
    if k > 0: st.update(y=st['y'] + press * .55, bl=.72 * (1 - .55 * k), sy=1 - .28 * k, sx=1 + .12 * k, tilt=10 * math.sin(T * 7), brow=1, ba=18, smile=-.7, mo=0., lid=1. if k > .45 else 0., **feet(s, (-30 * s - 26 * k, 148 * s - press * .55), (30 * s + 26 * k, 148 * s - press * .55)), **hands(-62, -112 * (1 - .4 * k), 66, -112 * (1 - .4 * k)))
    o = BILLY.draw(B, c, **st); tie(c, o, s, T); k > .1 and drops(c, T, o['head'].mean(0), s, 7., -1); k > .1 and drops(c, T + .07, o['head'].mean(0), s, 7., 1)


# ================================================================ 8  you stop, it stops
P8, F8, P8b, P9, P10 = CUT[1577], S(1625), S(1683), CUT[1832], CUT[1924]; WC = np.load(LF + '/room/writing.npz')['c'].copy(); WC[640 // 2:850 // 2, 2330 // 2:2620 // 2] = 255; WC[650 // 2:830 // 2, 1930 // 2:2130 // 2] = 255; B.foreign(WC, 1570, 1816); B.foreign(np.load(LF + '/room/writing.npz')['d'], 1816, 2132)
look(P8, 2600, 990, 2.1); look(F8, 1580, 1080, S0); look(P8b, 2600, 632, 3.05); look(P9, 2640, 1081, 2.3); look(S(1881), 1440, 1080, S0); look(P10, 2597, 682, 3.7); look(S(2017), 2480, 1064, 2.2, .3)
CAPY += [(P8b, P9, 560.), (P10, S(2022), 560.), (CUT[2148], S(2193), 560.)]      # close on the wheel the words stand above it, everywhere else below: two heights, no more
W8 = dict(x=2590., y=640., r=235., s=.82); BX = (2590., 1330.); WV = (2932., 650.)
tStop = S(1692); sp8 = Spin((P8 - 1, 195.), (tStop, 185.), (tStop + .9, 40.), (tStop + 1.4, 0.), (tStop + 1.75, -20.), (tStop + 2.2, 0.), (99., 0.))
def conn(k):
    """the two lines from time and energy to the money in the big drawing"""
    q = A_([(2556., 892.), (2550., 980.), (2560., 1070.), (2574., 1155.)]) if k == 'bL' else A_([(2915., 790.), (2890., 925.), (2795., 1050.), (2686., 1165.)]); return K.resample(K.smooth(K.resample(q, 4.), 6), 2.)
def big_machine(c, T, ang, e=(1., 1., 1.), sq=0.): ring(c, W8['x'], W8['y'], W8['r'], ang, .45); waves(c, T, e, WV, 1.1); [B.put(c, k, conn(k)) for k in ('bL', 'bR')]; box(c, *BX, 1., sq)
def out_note(c, e, dy=0.): note(c, BX[0] + 60 + 235 * e, BX[1] + 14 + dy, .74, 0., 1., .05 * e) if e > 0 else None
def sitting(x, y, r, s): return dict(x=x - 34 - H0[0], y=y + r * .97 - 12 * s - H0[1], lean=-10, bend=12, tilt=20, **feet(s, (108 * s, -22 * s), (132 * s, -40 * s)), kl=-1, kr=-1, **hands(-66, 84, 62, 60))
def lying(x, y, r, s): return dict(x=x - 104 - H0[0], y=y + r * .78 - H0[1], lean=72, bend=16, tilt=-44, bl=.72, smile=.25, mw=.8, fx=.1, fy=.3, kl=-1, kr=-1, **feet(s, (-84, -76), (-68, -56)), **hands(-34, 26, 44, 6))
SLOT = dict(fx=.75, fy=.95, tilt=20)                                         # his face when he looks at the slot
@scene(P8, CUT[2148])
def stops(c, T):
    if F8 <= T < P8b - 1e-3: return
    x, y, r, s = (W8[k] for k in 'xyrs'); ang = sp8(T); k = ease((T - tStop) / 1.1); hang = (T * 1.25) % 1; tB = S(1862); e = .55 + .02 * math.sin(T * 3); e = e if T < tB else .55 * (1 - ease((T - tB - .05) / .5)) + .10 * math.sin(pi * cl((T - tB + .22) / .27)); e = lerp(ease(cl(hang * 1.6)), e, ease((T - tStop - .1) / .4)) if T < tStop + .6 else e; out_note(c, max(0., e) if T < tB + .5 else 0.)
    big_machine(c, T, ang, e=[1 - ease((T - tStop - .3 - .28 * i) / .3) * .92 for i in range(3)]); run = runner(ang / 71., x, y, r, ang, s, even=.45, tired=.35 + .3 * k, lift=1 - .75 * k); e8 = ease((T - S(1686)) / .16)
    if e8 > 0: run.update(fx=lerp(run['fx'], -.9, e8), fy=lerp(run['fy'], -.5, e8), eye=lerp(1., 1.4, e8))      # did he say stop?
    g = K.Act(**dict(stand(x, y + r * .96, s, smile=0., mw=.8, fx=.4, fy=.4, tilt=12, lean=10), **hands(-30, 84, 44, 84))); g.go(S(1732), .25, 'io', fx=0., fy=0., lean=2, tilt=4); g.go(S(1754), .45, 'io', **sitting(x, y, r, s), fx=.3, fy=.6); g.go(S(1796), .3, 'io', **SLOT); g.go(tB - .10, .12, 'out', eye=1.5, lean=-2); g.go(tB + .7, .4, 'io', eye=1.)
    g.go(S(1933), .30, 'io', fx=0., fy=.05, tilt=3); g.go(S(1950), .07, lid=1); g.go(S(1953), .07, lid=0); g.go(S(1970), .30, 'io', **SLOT); g.go(S(1984), .2, 'io', ny=5, lean=-6, smile=-.35)      # the slot. Us. The slot
    g.go(S(1997), .16, 'snap', mo=1.); g.go(S(1997), .28, 'io', mw=1.35, lid=1, fx=0., fy=-.3, tilt=-16, smile=0., ny=0, **hands(-92, -72, 96, -80)); g.go(S(2011), .12, 'snap', mo=0.); g.go(S(2011), .3, 'io', mw=.8, tilt=18, fy=.4, **hands(-66, 84, 62, 60)); zz = S(2018); g.go(zz, .55, 'io', **lying(x, y, r, s))
    pose = run if T < tStop + .8 else mixp(run, g(T), ease((T - tStop - .8) / .45)); br = math.sin(2 * pi * T / 2.6) if T > zz + .5 else 0.; pose = {**K.Man.REST, **pose}; pose.update(bl=pose['bl'] * (1 + .03 * br), ny=pose['ny'] - 3 * br); o = BILLY.draw(B, c, **pose)
    if T < tStop: drops(c, T, o['head'].mean(0), s, 7.)
    if T > S(2094): q = WRD['zzz']; B.put(c, q, q.c + (0, 4 * br))
NIGHT.append((S(2088), CUT[2422]))


# ================================================================ 9  "eliminate the connection": he does it himself, with the real eraser, in the dark
P11, P12, P13 = CUT[2148], CUT[2422], CUT[2560]; B.foreign(np.load(LF + '/room/writing.npz')['e'], 2132, 2420)
E0, EM, E1, E2 = A_((2800., 2035.)), A_((2900., 1540.)), A_((2888., 1030.)), A_((2462., 1020.)); tG, tU, tW, tX, tI = S(2199), S(2207), S(2258), S(2300), S(2349); tE = S(2160)
look(P11, 2590, 622, 3.3); look(S(2174), 2500, 1300, S0, .45); look(S(2196), 2572, 1267, 2.15, .4); look(S(2216), 2640, 1040, 2.2, 1.2); look(S(2284), 2600, 1040, 2.2, .6)
def er(T):
    """the eraser: where, turned how far. He gets it up in four pushes"""
    if T < tU: return E0 + (0, 3 * math.sin(T * 60) * ease((T - tG) / .2)), -38. * (1 - .2 * ease((T - tG) / .3))
    u = (T - tU) / (tW - .12 - tU); n = 4; st_ = min(n, math.floor(cl(u) * n) + ease(min(1, (cl(u) * n % 1) * 1.7))) / n if u < 1 else 1.; p = (1 - st_) ** 2 * E0 + 2 * st_ * (1 - st_) * (2 * EM - (E0 + E1) / 2) + st_ ** 2 * E1; a_ = lerp(-30., -84., ease(cl(u) * 1.2))
    if T >= tW: v = (T - tW) / (tX - tW); w = ease(v) if v < 1 else 1.; p = E1 + (E2 - E1) * w + (0, (52 + 60 * (1 - w)) * math.sin(w * 5 * pi) * (v < 1) - 40 * math.sin(pi * cl(v * 3))); a_ = -84 + 9 * math.sin(w * 5 * pi)
    return p, a_
@scene(P11, P12)
def cut_it(c, T):
    x, y, r, s = (W8[k] for k in 'xyrs'); p, an = er(T); gone = T > tX; q = .10
    for t0 in (tI, tI + .8, tI + 1.45):
        t = T - t0
        if t > 0: e = back(t / .45, 1.2) * .62 + ease((t - .6) / .25) * .5; z = max(0., t - .85); z < 1.4 and note(c, BX[0] + 60 + 235 * e + 40 * z, BX[1] + 14 + 380 * z ** 1.5, .74, 18 * math.sin(z * 5), 1., .06)
    ring(c, x, y, r, 0., .45, feet_=T < tE + .5); waves(c, T, (.08, .08, .08), WV, 1.1); box(c, *BX, 1., .06 * math.sin(T * 40) * (tI - .35 < T < tI + .1))
    for k in ('bL', 'bR'):                                                   # what the felt has passed is gone, a breath of it stays
        l = conn(k)
        if T < tW: B.put(c, k, l)
        else:
            w = np.nonzero(l[:, 0] < p[0] - 40 + 130 * (1 - ease((T - tW) / .3)))[0]; B.put(c, k, l, a=q)
            if len(w) > 3 and not gone: B.put(c, k, l[w[0]:w[-1] + 1], a=1. - q)
    if T < tG:
        g = K.Act(s=s, ll=1.62, lid=1, **lying(x, y, r, s)); g.go(tE, .08, lid=0, eye=1.2); g.go(tE + .22, .22, 'io', **stand(x, y + r * .96, s, fx=.6, fy=.8, smile=.3, lid=0, tilt=8, lean=0, bend=0)); g.go(tE + .44, max(.1, tG - tE - .46), 'io', x=E0[0] + 172 - H0[0], y=E0[1] - 148 * s + 60 - H0[1]); pose = g(T); sw = math.sin((T - tE) * 26) * cl((T - tE - .44) / .1); T > tE + .44 and pose.update(**feet(s, (-34 * s + 50 * s * sw, 148 * s - 34 * s * max(0, sw)), (34 * s - 50 * s * sw, 148 * s - 34 * s * max(0, -sw))))
    else:
        if T < tW: q_ = ease((T - tU) / .5) * (1 - ease((T - tW + .22) / .22)); h = p + (lerp(205 * s, -30 * s, q_), lerp(60 * s, 395 * s, q_)); lean = lerp(-24, 4, q_) + 7 * math.sin(T * 9)
        elif not gone: h = p + (192 * s, 80 * s); lean = -20 + 10 * math.sin(T * 14)
        else: h = p + (200 * s, 60 * s); lean = lerp(-20, -12, ease((T - tX) / .4))
        ph = T * 2.2 * (T < tX); f1, f2 = math.sin(2 * pi * ph) * 40 * s, -math.sin(2 * pi * ph) * 40 * s; pose = dict(x=h[0] - H0[0], y=h[1] - H0[1], s=s, ll=1.62, bl=.72, lean=lean, kl=1, kr=-1, fx=-.8 if T >= tW else .3, fy=-.7 if T < tW else .1, smile=.2, mw=.8, tilt=0, **feet(s, (-40 * s + f1, 146 * s), (40 * s + f2, 146 * s))); o = BILLY.curves(**pose); sh = o['armL'][0]; q_ = q_ if T < tW else 0.; t1, t2 = p + Rt(an) @ (lerp(-60, -116, q_), lerp(0, -30, q_)), p + Rt(an) @ (lerp(40, -116, q_), lerp(0, 34, q_)); sd = T >= tW; t1, t2 = (p + Rt(an) @ (-46, 26), p + Rt(an) @ (44, 26)) if sd else (t1, t2); v1, v2 = (t1 - sh) / s, (t2 - sh) / s
        if not gone: pose.update(all=max(1., np.hypot(*v1) / BILLY.la['L'] * 1.05), alr=max(1., np.hypot(*v2) / BILLY.la['R'] * 1.05), **hands(*v1, *v2))
        else:                                                                # done. Nothing. And then
            pose.update(all=max(1., np.hypot(*v2) / BILLY.la['L'] * 1.05), **hands(*v2, 44, 88)); a9 = K.Act(fx=-.5, fy=.6, lid=0., tilt=8., smile=.1, hair=1., eye=1., ny=0.); a9.go(S(2312), .06, lid=1); a9.go(S(2315), .06, lid=0); a9.go(S(2322), .2, 'io', fx=0., fy=0.); a9.go(S(2338), .2, 'io', fx=.6, fy=.9); a9.go(tI + .12, .08, 'snap', hair=2., eye=1.5, ny=-14); a9.go(tI + .32, .3, 'io', hair=1.1, eye=1.15, ny=0.); a9.go(S(2374), .18, 'out', fx=0., fy=0., tilt=0.); a9.go(S(2386), .3, 'io', smile=1.); pose.update(a9(T))
    B.thing(c, 'eraser', *p, an, 1.05); BILLY.draw(B, c, **pose)


# ================================================================ 10  graduate: nobody pushes the notes any more, and they lift him to the real edge of the board and past it
W_ = np.load(LF + '/room/writing.npz'); hm = np.zeros_like(W_['g']); hm[372 // 2:566 // 2, 2070 // 2:2556 // 2] = 255; B.foreign(np.minimum(W_['g'], 255 - hm), 2406, 2543); hm = hm.copy(); hm[566 // 2:800 // 2, 2064 // 2:2440 // 2] = 255; B.foreign(np.minimum(np.maximum(W_['g'], W_['h']), 255 - hm), 2544, 2653)
RAIL = np.load(LF + '/room/rail.npy') if os.path.exists(LF + '/room/rail.npy') else np.zeros(3840); X10, YT0, YT1 = 2850., 1600., 150.; tR, tO = S(2472), at('owner')
def lift(T): return ease((T - tR) / (S(2527) - tR))
def ytop(T): return lerp(YT0, YT1, lift(T)) - 16 * ease((T - S(2432)) / .1)
look(P12, 2556, YT0 - 170, 2.4); [look(tR + i * .15, 2556, lerp(YT0 - 170, YT1 + 60, lift(tR + i * .15 + .1)), 2.4 if i < 9 else 2.1, .22) for i in range(1, 15)]; look(P13, 2462, 470, S0); look(tO - .12, 2492, -150, 2.55, .55); MUTE.append((P13 - .01, tO + .30))
def hat(c, o, s, up_, low=0.):
    """a straw hat: a brim and a crown. low = pulled over his eyes"""
    m = o['head'].mean(0); ax, ay = BILLY.ax, BILLY.ay; t = m - ay * (46 - 34 * low) * s - A_((0., up_)); q = lambda *v: A_([t + ax * a_ * s + ay * b_ * s for a_, b_ in v]); cr = q((-98, 0), (-88, -54), (-42, -80), (42, -80), (88, -54), (98, 0)); br = q((-166, 12), (-90, -3), (0, 8), (90, -3), (166, 12)); f = lambda v: K.resample(K.smooth(K.resample(v, 3.), 3), 3.); cr, br = f(cr), f(br); B.fill(c, np.r_[cr, br[::-1]]); B.put(c, 'mouth', cr, least=7.5); B.put(c, 'mouth', br, least=7.5)
def lounge(x, y, s, T): w = math.sin(T * 2.1) * 8; return dict(x=x - H0[0], y=y - H0[1], s=s, ll=1.7, bl=.72, lean=-24, bend=-8, tilt=4, fx=0., fy=0., smile=.9, kl=-1, kr=-1, el=-1, er=1, **feet(s, (78 * s, 40 * s), (96 * s, 26 * s + w * s)), **hands(-54, -44, 40, -66))
def hang(c, o, s, T):
    """legs that hang over an edge"""
    h = o['body'][0]
    for k_, sg, ph in (('legL', -1, 0.), ('legR', 1, 1.1)): q_ = math.sin(T * 2.6 + ph) * 13 * s; B.put(c, BILLY.st[k_], K.resample(K.smooth(K.resample(A_([h, h + (sg * 40 * s, 10 * s), h + (sg * 46 * s + q_ * .3, 34 * s), h + (sg * 44 * s + q_, 122 * s), h + (sg * 58 * s + q_ * 1.2, 128 * s)]), 3.), 2), 3.), least=7.5)
@scene(P12, END + 1)
def owner(c, T):
    s = .84; X = X10
    if T < P13:
        yT = ytop(T); wob = 9 * math.sin((T - S(2432)) * 34) * math.exp(-max(0, T - S(2432)) * 5) * (T > S(2432)); g = (T - tR) * 9 if T > tR else 0.; n = int((2160 - yT) / 19) + 2; tower(c, X + wob * .5, yT + (n - 1) * 19, n, w=206.)
        a10 = K.Act(x=X - H0[0], y=-22 * s, s=s, ll=1.62, bl=.72, lean=0., tilt=2., smile=.35, mw=.8, fx=-.3, fy=.1, eye=1., hair=1., el=1, er=-1, bend=0., **hands(-70, 60, 72, 60)); a10.go(S(2433), .08, 'snap', eye=1.5, hair=1.7, ny=-10, smile=0.); a10.go(S(2436), .14, 'out', lean=-4, ny=0., **hands(-88, 116, 90, 116)); a10.go(S(2441), .2, 'io', fx=.2, fy=1., tilt=14, hair=1.1); a10.go(S(2456), .2, 'io', fx=0., fy=0., tilt=0, eye=1.2)      # it moved. Both hands on the paper, a look down, a look at us
        a10.go(tR, .1, 'snap', hair=.6, ny=8, sy=.92); a10.go(tR + .3, .3, 'io', hair=1., ny=0., sy=1.); up_ = ease((T - S(2492)) / .45); p1 = a10(T); p1['y'] += yT - H0[1]; p2 = lounge(X - 10, yT - 26 * s, s, T); pose = mixp(p1, p2, up_)
        o = BILLY.draw(B, c, skip=('legL', 'legR') if up_ < .5 else (), **pose); up_ < .5 and hang(c, o, s, T)
    else:
        yT = YT1 - 16; n = int((2160 - yT) / 19) + 2; m = 44 * ease((T - P13 - .3) / (END + .3 - P13)); tower(c, X, yT + (n - 1) * 19, n + m, w=206., part=m % 1 if m % 1 > .02 else 1.); x1 = 2590.; yr = RAIL[int(x1)] - 8; g = K.Act(**lounge(X - 10, yT - 26 * s, s, T)); g.go(P13 + .02, .24, 'io', **stand(X - 40, yT - 4, s, fx=-.8, fy=-.3, smile=.6))
        sit = dict(x=x1 - H0[0], y=yr - H0[1], s=s, ll=1.62, bl=.72, lean=-3, tilt=0, fx=0., fy=0., smile=.9, bend=0., kl=-1, kr=1, el=1, er=-1, **feet(s, (-34 * s, 40 * s), (34 * s, 40 * s)), **hands(-84, 98, 88, 98)); g.go(P13 + .28, .38, 'io', **sit); t = T - tO; g.go(tO + .10, .2, 'io', **hands(-84, 98, 62, -104)); g.go(tO + .42, .16, 'io', **hands(-84, 98, 74, -66)); g.go(tO + .80, .3, 'io', **hands(-84, 98, 88, 98)); pose = {**K.Man.REST, **g(T)}
        pose['y'] -= 90 * math.sin(pi * cl((T - P13 - .28) / .38)); dn = ease((T - P13 - .5) / .2); o = BILLY.draw(B, c, skip=(('legL', 'legR') if dn > .5 else ()) + (('hair',) if t > .17 else ()), **pose); dn > .5 and hang(c, o, s, T)
        if t > -.05: hat(c, o, s, 420 * (1 - out((t + .05) / .24, 2)), ease((t - .42) / .18))      # a hat, and down over his eyes. What he dreams is frame one
def alone(bg, ctx):
    """scene 9 belongs to Billy. Of the man only two hands would sweep through it, so fast that the white board smears along with them: fog on a dark set. He stays outside the light, nothing of him is altered"""
    if P11 - 1e-3 <= ctx['T'] < P12 - 1e-3: ctx['matte'][:] = 0
    return bg
M.HOOKS['room'].append(alone)
# ================================================================ his hands on the dark set, first scene: the blur of a fast hand has the bright board mixed into it. Board and skin are both known, so the mixture is undone
CLEAN = cv2.imread(LF + '/room/board_clean.png')
EDGE = list(M.HOOKS['him'])                                                 # the engine's own cleaning of his edge
def dark_hands(im, ctx):
    """picture = a * hand + (1 - a) * board, solved for a and for the hand. Only round his hands and arms, only while the set is dark, never on face, hair or shirt. There it starts from the picture as filmed: the engine cleans his edge as well, and a board taken out twice leaves black lines"""
    T, K, m, raw = ctx['T'], ctx['K'], ctx['matte'], im
    for f_ in EDGE: im = f_(im, ctx)
    if T >= CUT[16] - 1e-3 or ctx['L'] < .5: return im
    k = K / .5; h, w = m.shape; el = lambda v: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(round(v * k)) | 1),) * 2); G_ = lambda v, s: cv2.GaussianBlur(v, (0, 0), max(.5, s * k)); I = raw.astype(np.float32); C = cv2.warpAffine(CLEAN, np.float32((np.diag([K, K, 1.]) @ B.mat(T))[:2]), (w, h), flags=cv2.INTER_AREA).astype(np.float32)
    sure = ((cv2.dilate(m, el(25)) < .02) & (np.abs(I - C).max(2) < 45)).astype(np.float32); q = (max(8, w // 8), max(8, h // 8)); sm = lambda v, s: cv2.GaussianBlur(cv2.resize(v, q, interpolation=cv2.INTER_AREA), (0, 0), s * k); num, den, wt = 0., 0., 0.
    for s, a in ((7, 1.), (40, .02)): num, den = num + a * sm(I * sure[..., None], s), den + a * sm(C * sure[..., None], s)      # the board in the light of this moment, his shadow on it included
    bd = C * cv2.resize((num + 1e-3) / (den + 1e-3), (w, h), interpolation=cv2.INTER_LINEAR); d = np.full((h, w), 1e9, np.float32); best = bd.copy()
    for x in sorted({int(round(v * k)) for v in (0, 1, -1, 2, -2, 3, -3)}, key=abs):                    # the metal rail may stand a pixel off
        b = np.roll(bd, x, 1); e = ((I - b) ** 2).sum(2); z = e < d - 60; d[z] = e[z]; best[z] = b[z]
    bd, d = best, np.sqrt(d); hd = R['_h'][SRCF(T)]; v = view(T); s = v[0, 0]; hx, hy, hw = ((hd[2] + hd[3]) / 2 * s + v[0, 2]) * K, (hd[1] * s + v[1, 2]) * K, (hd[3] - hd[2]) * s * K; yy, xx = np.mgrid[0:h, 0:w]; head_ = (np.abs(xx - hx) < hw * .95) & (yy < hy + hw * 1.75)
    skin = (I[..., 2] - I[..., 0] > 24) & (d > 90) & (m > .4) & ~head_; skin = cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_OPEN, el(9)); near = G_(cv2.dilate(skin, el(110)).astype(np.float32), 12.) * (1 - G_(head_.astype(np.float32), 14.))
    if near.max() < .02: return im
    solid = cv2.erode(((d > 105) & (m > .5)).astype(np.uint8), el(5)).astype(np.float32); up = lambda v: cv2.resize(v, (w, h), interpolation=cv2.INTER_LINEAR); f = sm(solid, 2.5) + .03 * sm(solid, 9.); fg = up((sm(I * solid[..., None], 2.5) + .03 * sm(I * solid[..., None], 9.)) / (f[..., None] + 1e-5)); f = np.clip(up(f) / .001, 0, 1); u = fg - bd; warm = lambda v: v[..., 2] - v[..., 0]
    far_ = ((d > 150) & (m > .5)).astype(np.float32); a = np.clip(((I - bd) * u).sum(2) / ((u * u).sum(2) + 1.), 0, 1) * f; w_ = G_(np.clip((warm(I) - warm(bd)) / np.maximum(warm(fg) - warm(bd), 40.), 0, 1) * f, 2.6); shine = G_(np.clip((I[..., 2] - bd[..., 2] - a * u[..., 2] - 8) / 14, 0, 1), 1.2); inner = G_(cv2.erode((m > .985).astype(np.uint8), el(7)).astype(np.float32), 1.5); a = np.maximum(np.maximum(a, far_), np.maximum(w_ * inner, np.clip((w_ - .3) / .45, 0, 1) * shine))      # two ways to measure: how far from the board towards his skin, and how warm (colour is coarse in a video, so only where it is needed: a finger tip in the sun)
    rail_ = np.clip(1.5 * G_(cv2.dilate((np.abs(C - G_(C, 14.)).max(2) > 11).astype(np.uint8), np.ones((1, max(3, int(17 * k) | 1)), np.uint8)).astype(np.float32), 3.), 0, 1); a = a + (np.maximum(w_, far_) - a) * rail_      # the metal rail: bright and dark lines, but never warm
    a = np.clip((a - .07) / .84, 0, 1) * G_(cv2.dilate((m > .3).astype(np.uint8), el(37)).astype(np.float32), 5.); mx, mn = I.max(2), I.min(2); a = a * (1 - np.clip((mn - 148) / 24, 0, 1) * np.clip((34 - (mx - mn)) / 8, 0, 1) * (1 - np.clip((w_ - .3) / .2, 0, 1))); a = G_(a.astype(np.float32), .8)      # white and bright is board, never skin or shirt
    a = np.maximum(a, np.minimum(cv2.morphologyEx(a, cv2.MORPH_CLOSE, el(45)), G_(cv2.erode((m > .985).astype(np.uint8), el(11)).astype(np.float32), 1.5) * np.clip((d - 22) / 20, 0, 1)))      # a small hole inside a sure hand is hand
    bare = ((d < 30) & (m < .6)).astype(np.uint8); edge = np.maximum(G_(cv2.dilate(bare, el(70)).astype(np.float32), 6.), G_(cv2.dilate((m < .97).astype(np.uint8), el(9)).astype(np.float32), 3.)); near = near * np.minimum(1, edge)      # only what borders on the board
    core, side, end, zone, W, bar = pen_at(T, K, h, w, skin); soft = lambda v, r: np.clip((G_(v.astype(np.float32), r) - .3) / .4, 0, 1); tip = cv2.morphologyEx((((mx - mn < 44) & (mn > bd.min(2) + 6) & (mn > 120)) | ((mx < 150) & (mx - mn < 40) & (d > 60))).astype(np.uint8), cv2.MORPH_OPEN, el(5))
    q = I[(zone > .5) & (warm(I) < -75)]; cc = np.median(q, 0) if len(q) > 20 else np.float32((125, 40, 28)); blue = np.clip((warm(bd) - warm(I) - 10) / np.maximum(.8 * (cc[0] - cc[2] + warm(bd)), 30.), 0, 1) * zone; blue = G_(blue.astype(np.float32), .8)      # the cap: how blue
    pen = G_(np.maximum(core, end * soft(tip, 1.8)), .9)
    if W:
        on = (np.maximum(np.maximum(a, pen), blue) > .5).astype(np.uint8); shut = lambda v: cv2.morphologyEx(on, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(v * W) | 1),) * 2)); a = np.maximum(a, G_(shut(.35) * zone, 1.)); s5 = shut(.5)
        for g in (-1, 1): r = bar(g * .5, g * .85); core = np.maximum(core, bar(0., g * (.5 + .3 * min(1., 2.2 * float((s5 * r).sum() / (r.sum() + 1.))))))      # is the gap to the hand on one side mostly closed, the barrel lies further over there
        pen = np.maximum(np.maximum(pen, G_(core, .9)), G_(s5 * np.maximum(side, end), 1.))      # a thin gap between pen and finger is pen
    keep = G_(cv2.dilate((pen > .3).astype(np.uint8), el(7)).astype(np.float32), 1.5) * (1 - np.clip(blue * 2, 0, 1)); a = np.maximum(a, np.maximum(pen, blue)); near = np.maximum(near, G_(cv2.dilate((np.maximum(pen, blue) > .3).astype(np.uint8), el(76)).astype(np.float32), 6.) * (1 - G_(cv2.dilate(head_.astype(np.uint8), el(9)).astype(np.float32), 5.))); near = np.maximum(near, np.maximum(pen, blue))
    deep = G_(cv2.erode(((m > .97) & (warm(I) > 18)).astype(np.uint8), el(27)).astype(np.float32), 2.); a = np.maximum(a, deep)      # the inside of his hands and arms stays as it was filmed
    F_ = np.clip((I - (1 - a[..., None]) * bd) / np.maximum(a, .15)[..., None], 0, 255); t = np.clip((a - .15) / .3, 0, 1)[..., None]; g = np.clip(blue * 4, 0, 1)[..., None]; t2 = np.clip((a - .4) / .4, 0, 1)[..., None]; F_ = (fg * (1 - t) + np.clip(F_, fg * .66, fg * 1.3) * t) * (1 - g) + (cc * (1 - t2) + np.maximum(F_, cc * .7) * t2) * g
    mix_ = ((1 - deep) * (1 - keep) * ((a > .04) & (a < .97)))[..., None]; m[:] = m * (1 - near) + a * near; near = near[..., None]; return (im * (1 - near) + (I * (1 - mix_) + F_ * mix_) * near + .5).clip(0, 255).astype(np.uint8)
PEN_ = np.load(LF + '/room/pen.npz') if os.path.exists(LF + '/room/pen.npz') else None
def pen_at(T, K, h, w, skin):
    """his white pen has the colour of the board, no cut-out sees it. It was followed through the whole take (marker_billy.py pen). -> surely pen: from the cap to the first finger that lies over it; a little wider than that; perhaps pen: behind the finger, if it differs from the board; round the cap; the width"""
    o = [np.zeros((h, w), np.float32) for _ in range(4)]; i = SRCF(T) - int(PEN_['f0']) if PEN_ is not None else -1
    if not 0 <= i < len(PEN_['x']) or not PEN_['cap'][i] or PEN_['sure'][i] < .3: return *o, 0., None
    v = view(T); s = v[0, 0] * K; c = A_(((PEN_['x'][i] * v[0, 0] + v[0, 2]) * K, (PEN_['y'][i] * v[1, 1] + v[1, 2]) * K)); r = math.radians(PEN_['a'][i]); u, n = A_((math.cos(r), math.sin(r))), A_((-math.sin(r), math.cos(r))); W = float(PEN_['w'][i]) * s; L_ = float(PEN_['l'][i]) * s; z = np.arange(W, L_ + 1.3 * W, 1.); q = np.round(c + u * z[:, None]).astype(int); q = np.clip(q, 0, (w - 1, h - 1)); hit = np.nonzero(skin[q[:, 1], q[:, 0]])[0]; L1 = z[hit[0]] + .15 * W if len(hit) else L_ - .2 * W; j = [max(0, i - 1), min(len(PEN_['x']) - 1, i + 1)]; fast = float(np.hypot(*(PEN_[t][j[1]] - PEN_[t][j[0]] for t in 'xy'))) / max(1, j[1] - j[0]) / float(PEN_['w'][i])
    for g, f, b_, e in ((o[0], .5, .3 * W, L1), (o[1], .85, .4 * W, L1 + .5 * W), (o[2], .53, L1 + .4 * W, L_ + .9 * W if fast < .4 else 0.)):      # (behind the finger only while it is slow enough to be sharp)
        if e > b_: p = A_([c + u * b_ - n * W * f, c + u * e - n * W * f, c + u * e + n * W * f, c + u * b_ + n * W * f]); cv2.fillPoly(g, [np.round(p * 16).astype(np.int32)], 1., cv2.LINE_AA, 4)
    cv2.circle(o[3], (int(round(c[0] - u[0] * W * .1)), int(round(c[1] - u[1] * W * .1))), max(2, int(W * 1.05)), 1., -1, cv2.LINE_AA); o[3] = cv2.GaussianBlur(o[3], (0, 0), max(.5, .08 * W))
    def bar(p, q): g = np.zeros((h, w), np.float32); z = A_([c + u * .3 * W + n * W * p, c + u * L1 + n * W * p, c + u * L1 + n * W * q, c + u * .3 * W + n * W * q]); cv2.fillPoly(g, [np.round(z * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); return g
    return *o, W, bar
M.HOOKS['him'][:] = [dark_hands]
