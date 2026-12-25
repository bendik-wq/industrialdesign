"""books: "700 business books or seven deals"
A man who really eats books. What he has read you can see: letters, sloshing in a belly of glass. Next to him a small solid person with seven keys.
Letters: ../lab/eat_words.py. Everything is drawn in the pixels of his picture, nailed to the real white wall, in full daylight. Notes: ../lab/eat_words.md"""
import math
from vert import *
from motion import *
from vert import at, end
import vert as V, motion as M, eat_words as E
from eat_words import INK, PAPER, GREEN, GREY, Set, take, tube, bezier, arc, smooth
A = np.array; pi = math.pi; END = R['len']; M.FX = False                                # daylight: ink does not glow
# ================================================================ camera: a locked one. (second, size, where his head is 0..1, seconds it takes)
HX = 1915.; PLAN = [(0, 1., .28, 0)]
def framing(T):
    T = round(T * F) / F + 1e-6; s, x = PLAN[0][1:3]
    for t, s1, x1, d in sorted(PLAN):
        if T >= t - 1e-4: e = ease((T - t) / d) if d > 0 else 1.; s, x = s * (s1 / s) ** e, lerp(x, x1, e)
    return s, x
def view(T): s, x = framing(T); return A([[s, 0, 2160 * x - HX * s], [0, s, 3840 - 2160 * s], [0, 0, 1.]])
V.view = V.viewr = M.VIEW = M.VIEWR = view; V.camera = framing; cam(0, S0); M.lit = lambda T: 0.; V.wide = M.WIDE = lambda T: 0.; M.wake = lambda *a, **k: []
V.capy = lambda T: 3230.                                                       # always on his black shirt
# ================================================================ the room goes on above the picture, in daylight: ceiling, the bright gap, the white wall
_x = {}
def _ext():
    if 'e' not in _x:
        im = None
        if not os.path.exists(LF + '/room/ext.npy'): sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', '26', '-i', os.environ['SRC'], '-frames:v', '1', LF + '/room/full.png'], check=True); im = cv2.imread(LF + '/room/full.png')
        if im is not None:
            r = im[2:26].astype(np.float32).mean(0); sm = lambda a, b, g: cv2.GaussianBlur(np.pad(r[a:b], ((99, 99), (0, 0)), 'reflect')[None], (0, 0), g)[0, 99:-99]; H_ = 2600; n = H_ // 4; X = np.arange(0, 3840, 4) + 2.; o = np.zeros((n, 960, 3), np.float32); wl, ce = sm(2300, 3840, 30), sm(0, 2040, 14); so = r[2060:2170]
            for j in range(n):
                u = H_ - (j + .5) * 4; w0, g0, c0 = 2281 - .052 * u, 2182 + .27 * u, 2046 + .18 * u; k = 1 - .05 * (u / H_)                  # wall edge, left edge of the gap, the soft edge of the ceiling, u pixels above the picture
                a = np.clip(X - c0 + 2040, 0, 2039).astype(int); b = np.clip((X - c0) / 124 * 109, 0, 109).astype(int); row = ce[a]; row = row + (so[b] - row) * np.clip((X - c0 + 14) / 28, 0, 1)[:, None]; row = row + (255 - row) * np.clip((X - g0) / 5 + .5, 0, 1)[:, None]; row += (wl[np.clip(X - 2300 + .052 * u, 0, 1539).astype(int)] * k - row) * np.clip((X - w0) / 5 + .5, 0, 1)[:, None]; o[j] = row
            o += np.random.default_rng(3).normal(0, .9, (n, 960, 1)); np.save(LF + '/room/ext.npy', np.r_[o, o[-1:]]); np.save(LF + '/room/ext_row.npy', cv2.GaussianBlur(cv2.resize(r[None], (120, 1), interpolation=cv2.INTER_AREA), (0, 0), 6))
        _x['e'] = np.load(LF + '/room/ext.npy'); _x['r'] = np.load(LF + '/room/ext_row.npy')
    return _x['e'], _x['r']
def daylight(bg, ctx):
    v = view(ctx['T']); K = ctx['K']; s = v[0, 0]; y0 = v[1, 2] * K
    if y0 < 1: return bg
    e, r0 = _ext(); h, w = bg.shape[:2]; n = min(h, int(math.ceil(y0)) + 2); x0 = int(max(0, v[0, 2] * K)); f = np.float32([[4 * s * K, 0, (v[0, 2] + 1.5 * s) * K], [0, 4 * s * K, (v[1, 2] - 2600 * s + 1.5 * s) * K]]); up = cv2.warpAffine(e, f, (w, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    j = min(h - 1, n + 1); q = bg[j:j + max(2, int(24 * s * K))].astype(np.float32).mean(0)[None]
    m = cv2.GaussianBlur(q, (0, 0), max(1, w / 14)) / np.maximum(cv2.GaussianBlur(up[-2:-1], (0, 0), max(1, w / 14)), 1); bg = bg.copy(); t = np.clip(np.arange(n) - y0 - .4, 0, 1)[:, None, None].astype(np.float32); bg[:n] = ((up * np.clip(m, .8, 1.25)) * (1 - t) + bg[:n] * t).clip(0, 255).astype(np.uint8); return bg
M.HOOKS['room'].append(daylight)
# ================================================================ a caption ends with its shot
import type_ink as _ti; _caps = _ti.captions; _ti.KEEP += ['digest it', 'filled with my notes']
def _own(V_):
    f = _caps(V_)
    def caption(im, T, K):
        c = max(n0 / F for n0, *_ in V.R['seg'] if n0 / F <= T + 1e-3); w = [x[0] for x in V.R['words'] if x[0] <= T + .06]; return im if w and w[-1] < c - .02 and T < c + .45 else f(im, T, K)
    return caption
_ti.captions = _own
# ================================================================ when (all from his words)
CUT = [n0 / F for n0, *_ in R['seg']]; nearcut = lambda t: min(CUT, key=lambda c: abs(c - t))
tB = nearcut(at('For me') - .4); tC = nearcut(at('Write the notes') - .4); tD = nearcut(at("someone who's read a hundred")); tE = nearcut(at("someone who's just")); tF = nearcut(at("It's like would") - .2); tG = nearcut(at('Which is why') - .5); tH = nearcut(at('take the advice') - .3)
tNotes, tMine, tDoor = at("notebooks filled"), at("my notes"), at("or someone who's actually") - .12
PLAN += [(tB, 1.86, .5, 0), (at("I've got notebooks") - .22, 1.78, .31, .7), (tC, 1.02, .24, 0), (tD, .93, .25, 0), (tF, 1.86, .5, 0), (tDoor, 1.0, .25, 0), (tG, 1.90, .5, 0), (tH, 1.0, .26, 0)]
def scene(a, b):
    """a drawn scene that starts and ends on the frame of a cut: no drying in, no drying out. t = seconds since a"""
    def d(f):
        def g(c, t):
            if a - 1e-3 <= round(c.T * F) / F < b - 1e-3: f(c, c.T - a)
        g.__name__ = f.__name__; g.__module__ = f.__module__; M.shot(a - .6, b + .05, dim=0)(g); return f
    return d
def pulse(T, t, a=.12, h=.1, b=.2): return ease((T - t + a) / a) * (1 - ease((T - t - h) / b))          # up before the word, there on the word, gone after it
def track(T, *k): return keys(T, *k)
def blink(T, *ts): return max([0.] + [pulse(T, t, .08, .03, .12) for t in ts])
_hs = {}
def crown(T, dx=0.):
    """the top of his real hair, quiet: what the small one stands on"""
    if 'h' not in _hs:
        h = R['_h'][R['fr']]; o = np.zeros((R['n'], 2))
        for n0, fa, fb, _ in R['seg']:
            q = h[n0 - n0 + 0:0]; q = R['_h'][fa:fb, :2]; k = np.hanning(13); k /= k.sum(); o[n0:n0 + fb - fa] = np.stack([np.convolve(np.pad(q[:, j], 6, 'edge'), k, 'valid') for j in range(2)], 1)
        _hs['h'] = o
    f = T * F; i = int(min(R['n'] - 1, max(0, f))); j = i if i + 1 >= R['n'] or R['cl'][i + 1] != R['cl'][i] else i + 1; x, y = _hs['h'][i] * (1 - f % 1) + _hs['h'][j] * (f % 1); return A((x + dx, y + 30 + abs(dx) * .16))
def surface():
    """his real outline seen from above (his shoulder on the right) for every frame of the last part: heights over x, cached"""
    p = LF + '/sims/eat_shoulder.npy'
    if not os.path.exists(p):
        a, b = V._i(tH), R['n']; o = []
        for i, _, m in V.proxies(a, b - a): m = m[:, 550:760] > .5; y = np.where(m.any(0), m.argmax(0), 999) * 4.; o.append(y)
        np.save(p, A(o, np.float32))
    return np.load(p)                                                              # columns 550..759 of 960: x = 2200 + 4 j


# ================================================================ 1  700 books, 7 keys
PA_ = E.Pile(2330, 140, (40, 62, 80, 90, 94, 92, 88, 82, 72), 2160); assert PA_.n == 700
NA = A((2930., -700.)); SA = 235.; BITES = [.06, at('learn business') + .62, at('700 business') + .55, at('books or') + .38]
def rail(s, T, x0, y, dx, S, swing=lambda i: 0., n=7):
    s.pen([(x0 - 70, y), (x0 + dx * 6 + 70, y)], 20)
    for i in range(7):
        p = A((x0 + i * dx, y + 34)); s.pen([(p[0], y), (p[0], y + 30)], 9)
        if i < n: E.key(s, p, S, swing(i), 9)
@scene(0, tB)
def eater_1(c, t):
    T = c.T; s = Set(c, V); k = take('eat_a'); PA_.draw(s); tS = at('seven deals'); see = ease((T - at('or someone') + .1) / .3)
    # him: bite, chew, swallow; then he sees the keys
    b = [pulse(T, x, .22, .02, .16) for x in BITES]; bite = max(b); n = min(3.2, .8 * sum(T > x for x in BITES)); last = max([-9.] + [x for x in BITES if x <= T]); ch = ease((T - last - .12) / .2) * (1 - ease((T - last - 1.1) / .25)) if last > 0 else 0.
    chew = math.sin((T - last) * 2 * pi / .36); nod = -.10 * bite
    s.belly(k, t, 14); hd = NA + A((-26 * bite, -SA * 1.02 + 10 * ch * abs(chew)))
    for i, sd in enumerate((-1, 1)): sw = .10 * math.sin(T * 2.1 + i * 1.3); q = bezier(NA + (sd * 120, 420), NA + (sd * 210, 400), NA + (sd * (215 + 40 * sw), 560)); s.shape(tube(q, 34), PAPER, 13); E.shoe(s, q[-1] + (sd * 14, 12), 120, sd)
    ba = .10 + .10 * bite - .05 * see; w_, h_ = 560, 740; r_ = min(w_, h_) * (.16 + .15 * n) if n else -80; tu = -.55 * (1 - .3 * see) - .2 * bite; mo = hd + A((tu * .26 * SA - 30, .56 * SA)); q_ = A((w_ / 2 - .707 * r_, -h_ / 2 + .707 * r_)); at_m = mo - A((q_[0] * math.cos(ba) - q_[1] * math.sin(ba), q_[0] * math.sin(ba) + q_[1] * math.cos(ba))); bk = lerp(A((2440, -560 + 70 * see)), at_m, bite)
    late = lambda: E.arm(s, NA + (165, 70), bk + (225 + 20 * bite, 285), SA, .30, -1, 13, grip=.6, ang=2.7)
    E.tie(s, NA + (0, 14), SA * .9)
    Bk = lambda P=None: hl_.append(E.book(s, bk, 560, 740, ba, n, 1, 14)((-290, 90))[0]); hl_ = []
    E.head(s, hd, SA, hold=Bk if bite > .3 else None, turn=tu, tilt=nod, jaw=max(.95 * bite, .16 * ch * (chew > 0)), side=.45 * ch * chew, cheek=(.15 + .75 * ch, .10 + .5 * ch), lid=max(.10 + .30 * ch * (1 - see), blink(T, tS + .9)), gaze=(-.9, .3 + .6 * see), brow=(.2 + .7 * bite + .9 * see, .5 * see), smile=.5 * (1 - see), w=14)
    bite > .3 or Bk(); T_ = lambda v: bk + A((v[0] * math.cos(ba) - v[1] * math.sin(ba), v[0] * math.sin(ba) + v[1] * math.cos(ba)))[None]; E.arm(s, NA + (-165, 70), T_((150, 330))[0], SA, .35, 1, 13, grip=.6, ang=-1.7); late()
    # crumbs: letters fall off the bite
    q = []
    for j, x in enumerate(BITES):
        g = np.random.default_rng(j + 3); u = T - x
        if 0 < u < 1.5:
            for i in range(9): vx, vy = g.uniform(-300, 60), g.uniform(-420, -40); q.append((2690 + vx * u, -880 + vy * u + 1300 * u * u, g.uniform(-3, 3) + u * g.uniform(-4, 4), 34, g.integers(26), 1))
    s.letters(q)
    # the other one, on his real head: six keys hang, he hangs the seventh
    lad = crown(T, 200); p = lad + A((0, -230)); y = -160; tH7 = at('seven deals') + .05; sw = lambda i: (.05 * math.sin(T * 1.7 + i)) + .30 * math.exp(-max(0, T - tH7 - .05 * abs(6 - i)) * 2.6) * math.sin(max(0, T - tH7 - .05 * abs(6 - i)) * 11) * (T > tH7)
    for sd in (-1, 1): s.pen([lad + A((sd * 74, 30)), p + A((sd * 52, -40))], 13)
    for j in range(4): u = (j + .4) / 4; s.pen([lerp(lad + A((-74, 30)), p + A((-52, -10)), u), lerp(lad + A((74, 30)), p + A((52, -10)), u)], 11, seed=j)
    s.pen([p + A((-62, 4)), p + A((62, 4))], 16)
    x0, dx = 1408, 102; hung = T > tH7; rail(s, T, x0, y, dx, 232, sw, 7 if hung else 6); up = ease((T - tH7 + .45) / .42); aw = ease((T - tH7 - .12) / .35); hold = p + A((-150, -225)); nail = A((x0 + 6 * dx, y + 44)); hd_ = lerp(lerp(hold, nail, up), p + A((-40, -170)), aw); dust = aw * math.sin(max(0, T - tH7 - .4) * 13) * (T < tH7 + 1.7)
    not hung and E.key(s, hd_ + (0, -8), 232, .12 * math.sin(T * 3), 12)
    E.doer(s, p, 400, l=hd_ + (-14 * dust, 10 * dust), r=lerp(p + A((85, -150)), p + A((40, -170)), aw) + A((14 * dust, -10 * dust)), face=-.6 + 1.0 * aw, smile=.6 + .5 * aw, blink=blink(T, 1.4, 4.2, 8.2))
    label(s, '700', (2400, -1270), 270); label(s, '7', (1690, -400), 270, (50, 146, 34))
def label(s, text, p, h, col=INK, u=1.):
    q = s.q([p])[0]; s.c.say(text, M.at(q[0], q[1]), h * s.s / 200, u, s.col(col))
# ================================================================ 2  his own notebooks, on his real shoulder
@scene(tNotes - .5, tC)
def his_notes(c, t):
    T = c.T; s = Set(c, V); g = ease((T - tMine + .62) / .42); go = into((T - tMine - .10) / .40, 2); off = A((900 * go, -160 * go)); y0 = 1490.; x = 2525.
    for i in range(5):
        t0 = tNotes - .10 + i * .11; u = cl((T - t0) / .24); y = y0 - 62 * i - 900 * (1 - u * u) if u < 1 else y0 - 62 * i + 10 * math.exp(-(T - t0 - .24) * 9) * math.sin((T - t0 - .24) * 26) * -1
        if u <= 0: continue
        p = A((x + (12, -14, 8, -6, 10)[i], y)) + off; q = A([(-190, -29), (190, -29), (190, 29), (-190, 29)]) + p; s.shape(q, PAPER, 13, seed=i); [s.pen(q[3] + A([(14, -10 - 11 * j), (366, -12 - 11 * j)]), 4, GREY, seed=j) for j in range(4)]; s.shape(A([(-190, -29), (-140, -29), (-140, 29), (-190, 29)]) + p, INK, 8)
    if g > 0: h = lerp(A((3000., 1180.)), A((2660., 1215.)), g) + off; E.arm(s, h + (900, -420), h, 420, .15, 1, 17, ang=pi - .25 + .1 * g, grip=.5 * ease((T - tMine + .12) / .16))
# ================================================================ 3  write, store, ruminate, digest, memorise, solidify
NC = A((2830., 210.)); SC = 430.
tW, tSt, tRu, tDi, tMe, tSo, tDont = at('Write the'), at('store that'), at('ruminate'), at('digest it'), at('memorise'), at('solidify'), at("don't waste")
def gulp_(T, t): return cl((T - t) / .30)
@scene(tC, tD)
def feast(c, t):
    T = c.T; s = Set(c, V); k = take('eat_c'); tIn = tSt + .02; tPen = tSt + .36; full = ease((T - tIn - .12) / .22); chew0 = tSt + .72; ch = ease((T - chew0) / .15) * (1 - ease((T - tDi + .05) / .12)); a = (T - chew0) * 2 * pi / .62; sd = math.sin(a); sw = ease((T - tDi) / .16); g = gulp_(T, tDi + .04); mem = E_mem(T); st = ease((T - tSo - .02) / .34); drop = into((T - tSo - .30) / .16) ; cow = ease((T - tDont + .1) / .5); am = (T - tDont - .35) * 2 * pi / 1.05; cc = ease((T - tDont - .3) / .3) * (1 - ease((T - tDont - 2.2) / .3))
    L, S_, N = k.at(t); s.belly(k, t, 16); hy = -40 * math.sin(pi * cl(g)) - 46 * mem * (1 - drop) + 26 * drop * math.exp(-max(0, T - tSo - .46) * 7) * 1.5
    hd = N + A((0, -SC * 1.0 + hy + 9 * ch * abs(sd)))
    if 0 < g < 1: q = N + A((0, -60 + 260 * g)); s.shape(q + arc(0, 0, 175, 90, 0, 360, 30), PAPER, 14)              # the lump goes down his throat
    # hands
    wr = 1 - ease((T - tIn + .22) / .2); pad = lerp(N + A((-60, 560)), hd + A((0, .55 * SC)), ease((T - tIn + .18) / .24)); scr = A((34 * math.sin(T * 31), 16 * math.sin(T * 23))) * wr * ease((T - tC - .1) / .1); rest_l, rest_r = N + A((-560, 700)), N + A((560, 700)); pat = A((0, 50 * math.sin((T - tDi) * 12))) * ease((T - tDi - .2) / .2) * (1 - ease((T - tMe + .1) / .2)); up = mem * (1 - st)
    hl = lerp(lerp(pad + A((-250, 60)), rest_l, ease((T - tIn - .05) / .3)), N + A((-430, -560)), up); hr = lerp(lerp(pad + A((130, 20)) + scr, hd + A((190, .52 * SC)), ease((T - tPen + .22) / .2)), lerp(rest_r, N + A((250, 640)), 1 - ease((T - tMe + .1) / .2)) + pat, ease((T - tPen - .08) / .3)); hr = lerp(hr, N + A((430, -560)), up)
    E.tie(s, N + (0, 24), SC * .9)
    ja = max(pulse(T, tIn, .18, .06, .12), pulse(T, tPen, .12, .02, .08), .10 * ch * (sd > .2), .16 * pulse(T, tMe + .1, .2, .4, .3))
    pd = 1 - ease((T - tIn + .02) / .14)
    def notepad(P):
        if pd <= .02: return
        w_, h_ = 400 * (.35 + .65 * pd), 500 * (.12 + .88 * pd); q = pad + A([(-w_ / 2, -h_ / 2), (w_ / 2, -h_ / 2), (w_ / 2, h_ / 2), (-w_ / 2, h_ / 2)]); s.shape(q, PAPER, 15); s.fill(A([q[0], q[1], q[1] + (0, 56 * pd), q[0] + (0, 56 * pd)]), INK); n_ = 7 * ease((T - tC - .1) / (tIn - tC - .3))
        for i in range(7): s.pen(lerp(q[0], q[3], .22 + .11 * i) + A([(40 * pd, 0), (w_ - (50, 90, 40, 120, 60, 40, 150)[i] * pd, 0)]), 9, INK, u=cl(n_ - i), seed=i)
    wr > .5 and notepad(None)
    H_ = E.head(s, hd, SC, turn=-.10 * wr, tilt=.05 * ch * sd + .04 * cc * math.sin(am), jaw=ja, side=max(-1, min(1, .95 * ch * sd + 1. * cc * math.sin(am))), cheek=((full * (1 - sw)) * (.95 - .35 * ch * sd), (full * (1 - sw)) * (.95 + .35 * ch * sd)), swell=mem * (1 - st), stone=st, lid=max(.04 + .40 * ch + .42 * st - .05 * mem, .95 * blink(T, tDont + 1.15, tDi + .1), .3 * wr), gaze=(0, .9 * wr - .5 * mem * (1 - st)), brow=(.6 * mem * (1 - st) + .5 * full * (1 - ch) * (1 - sw) - .2 * st, 0), smile=.75 * ease((T - tDi - .2) / .2) * (1 - st) - .10 * st, lip=1 - .35 * full * (1 - sw), w=16, hold=(lambda P: notepad(P)) if wr <= .5 else None)
    if mem > .02:                                                                  # what he memorises stands on his forehead, in rows; as stone it is carved in
        g_ = np.random.default_rng(2); q = []
        for r_, (y, n_) in enumerate(((-1.52, 6), (-1.23, 8))):
            for i in range(n_): u = ease((mem * 1.5 - .05 * i - .1 * r_)); yy = lerp(y, -.84, st); p = H_['P']((((i - (n_ - 1) / 2) * .165), lerp(-.5, yy, u)))[0]; q.append((*p, 0., 44 * u, g_.integers(26), u * (1 - .0 * st)))
        s.letters(q[:6] if st > .5 else q, a=1 - .35 * st)
    E.arm(s, N + (-250, 130), hl, SC * .82, .30, 1, 15, grip=.4 * wr); E.arm(s, N + (250, 130), hr, SC * .82, .30, -1, 15, grip=.8 * wr, ang=None if T > tPen else 2.4)
    pe = 1 - ease((T - tPen + .02) / .10)
    if pe > .05: d = A((math.cos(2.3 - 1.2 * (1 - wr)), math.sin(2.3 - 1.2 * (1 - wr)))) * A((1, 1 if wr > .5 else -1)); q = hr + d * 110 * pe; s.shape(tube([hr - d * 230 * pe, q], 17), PAPER, 11); s.shape(A([q + A((-d[1], d[0])) * 17, q + d * 52, q - A((-d[1], d[0])) * 17]), INK, 6)
def E_mem(T): return ease((T - tMe + .02) / .7)
# ================================================================ 4  a hundred books in, quotes out   5  the snow globe
ND = A((2765., 120.)); SD_ = 400.; PD = E.Pile(3525, 1, (100,), 2160, 26., 230., seed=9)
tEat0, tEat1 = at('read a hundred'), at('right, and') + .02; tSay = [at('say all'), at('say the quotes'), at('say the names')]; tFull = [at('the things'), at('the quotes'), at('the names')]
BUB = [((1700, -40), 660, 330, 2), ((1880, -640), 1000, 480, 3), ((2130, -1430), 1500, 640, 4)]
tPop = tE + .02; tShake = at('digested all'), at('and has all') + .1
def bubble(s, i, T, mouth):
    (x, y), w, h, rows = BUB[i]; u = back((T - tSay[i] - .02) / .30, 1.5); 
    if T < tSay[i] - .02 or T > tPop + .3: return
    pop = ease((T - tPop - .07 * i) / .10); z = u * (1 + .04 * pop)
    if pop >= .6: return
    o = smooth(np.c_[w / 2 * np.sign(np.cos(a := np.linspace(0, 2 * pi, 40, endpoint=False))) * np.abs(np.cos(a)) ** .45, h / 2 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .45], 2) * z + (x, y + 6 * math.sin(T * 2 + i)); m = A(mouth) + (-70, -40 * i); d = m - A((x, y)); e = o[np.argmax((o - (x, y)) @ d / math.hypot(*d))]; n = A((-d[1], d[0])) / math.hypot(*d); tl = [e + n * 46 - d * .08, e + d * (.34, .30, .22)[i] * u, e - n * 46 - d * .08]
    s.shape(tl, PAPER, 14); s.shape(o, PAPER, 15); s.fill(A([tl[0] - d * .03, tl[0] * .75 + tl[1] * .25, tl[2] * .75 + tl[1] * .25, tl[2] - d * .03]), PAPER)
    g = np.random.default_rng(20 + i); L_ = []; P_ = 72; per = (w - 290) / P_; k = 0; tot = rows * per
    for r_ in range(rows):
        n_ = int(per * (1 if r_ < rows - 1 else .62)); gap = set(np.cumsum(g.integers(3, 8, 12)))
        for j in range(n_):
            gl = g.integers(26); p1 = A((x - (w - 290) / 2 + P_ * (j + .5), y + (r_ - (rows - 1) / 2) * (h - 90) / rows)); t0 = tSay[i] + .10 + .55 * k / tot; k += 1
            if j in gap: continue
            q = cl((T - t0) / .26); 
            if q <= 0: continue
            v = ease(q); p = bezier(mouth, (A(mouth) + p1) / 2 + (0, -160), p1, 21)[int(round(v * 20))] if q < 1 else p1; L_.append((*p, (1 - v) * g.uniform(-3, 3), 58, gl, 1))
    s.letters(L_)
    for sd in (-1, 1):
        q_ = A((x + sd * (w / 2 - 92), y - h / 2 + 96 if sd < 0 else y + h / 2 - 96)); uu = back((T - tSay[i] - .15) / .25)
        for dx in (-23, 23): p = q_ + (dx, 0); a_ = smooth(A([(0, -34), (19, -22), (17, 2), (-6, 32), (-13, 26), (0, 4), (-17, -4), (-17, -24)]) * (-sd * -1, -sd * -1), 2) * uu + p; s.fill(a_, INK)
def eater_2(s, T, k, t, N, S, **kw): pass
@scene(tD, tF)
def quotes(c, t):
    T = c.T; s = Set(c, V); k = take('eat_d'); L, S_, N = k.at(t); S = SD_; eat = ease((T - tEat0) / .2) * (1 - ease((T - tEat1) / .25)); e = cl((T - tEat0 - .1) / (tEat1 - tEat0 - .1)); left = 100 - int(100 * e); PD.draw(s, [left], 6, (0, 0))
    say = max(pulse(T, x + .04, .14, .34, .25) for x in tSay); sh = ease((T - tShake[0]) / .2) * (1 - ease((T - tShake[1]) / .25)); w_ = math.sin((T - tShake[0]) * 14); q = s.belly(k, t, 16)[0]; proud = ease((T - tE - .1) / .4); ch = eat * (math.sin(T * 40) * .5 + .5)
    pf = max(ease((T - x + .32) / .28) * (1 - ease((T - x) / .1)) for x in tSay)
    hd = N + A((-26 * sh * w_ + 22 * eat, -S * 1.0 - 20 * say + 12 * pf + 8 * eat * math.sin(T * 40)))
    for i in (2, 1, 0): bubble(s, i, T, hd + (-60, .5 * S))
    x_l, x_r = q[:, 0].min(), q[:, 0].max(); ly = lerp(800, 760, sh); near = lambda sd, y: q[np.argmin(np.abs(q[:, 1] - y) + (1e4 * ((q[:, 0] - N[0]) * sd < 0)))]
    E.tie(s, N + (0, 22), S * .9)
    if eat > .3 and left > 0:                                                       # books on their way into his mouth
        for i in range(3): u = (T * 6 + i / 3) % 1; a_ = bezier((3525, 2160 - 26 * left), (3525, -700 + 5 * (100 - left)), hd + (120, .5 * S), 41)[int(u * 40)]; W_ = 270 * (1 - .55 * u); an = -.2 - 1.0 * u; d = A((math.cos(an), math.sin(an))); s.shape(tube([a_ - d * W_ / 2, a_ + d * W_ / 2], 23), INK if i % 2 else PAPER, 10)
    H_ = E.head(s, hd, S, turn=.75 * eat - .40 * ease((T - tSay[0] + .4) / .4) * (1 - proud), tilt=.05 * eat - .05 * say + .05 * sh * w_, jaw=max(.75 * eat * (.45 + .55 * ch), .62 * say), cheek=(max(.5 * eat, .7 * pf), max(.6 * eat, .7 * pf)), lid=max(.10 + .38 * say + .15 * proud, blink(T, tEat1 + .5, tShake[1] + .5)), gaze=(.8 * eat - .7 * (1 - eat) * (1 - proud), .1), brow=(.3 + .8 * say + .5 * proud, 0), smile=.5 + .5 * proud, w=16)
    ra, la = N + A((235, 120)), N + A((-235, 120)); fng = ease((T - tSay[0] + .3) / .3) * (1 - proud)
    hl = lerp(near(-1, 900) + (20, 0), near(-1, 1000) + (30, 0), sh) + A((26 * w_ * sh, 0)); hr = lerp(np.minimum(near(1, 900) + (-30, 0), (3540, 9999)), hd + A((560, -140 - 60 * say)), fng) + A((26 * w_ * sh, 0))
    E.arm(s, la, hl, S * .82, .22, 1, 15, ang=1.7); E.arm(s, ra, hr, S * .82, .30, -1, 15, ang=lerp(1.4, -1.45, fng), point=fng)
# ================================================================ 6  one key, one real wall
DX0, DX1, DY0, DY1 = 2420., 3110., -330., 1330.; VP = A((2850., 560.)); tIn_, tTurn = at('done one') + .28, at('deal? No'); OPEN = [at('No, you'), at('you will'), at('will always'), at('always get'), at('get more'), at('more experience'), at('experience, more')]; tWalk = at('more out')
def door(s, i, th, col):
    z = .80 ** i; c_ = VP + (A([(DX0, DY0), (DX1, DY0), (DX1, DY1), (DX0, DY1)]) - VP) * z; w = (DX1 - DX0); d = 1 / (1 + math.sin(th) * .42); x = VP[0] + (DX0 + w * math.cos(th) - VP[0]) * z * d; yt, yb = (VP[1] + (v - VP[1]) * z * d for v in (DY0, DY1)); return c_, A([c_[0], (x, yt), (x, yb), c_[3]])
@scene(tDoor, tG)
def one_key(c, t):
    T = c.T; s = Set(c, V); wk = ease((T - tDoor - .02) / (tIn_ - tDoor - .25)); go = ease((T - tWalk) / (tG - tWalk + .2)); x = lerp(3660, 3305, wk); lk = A((DX1 - 70, 800.)); seen = ease((T - tTurn) / .35)
    s.pen([(2300, DY1 + 6), (3900, DY1 + 6)], 15); s.shape(lk + arc(0, 0, 25, 25, 0, 360, 20), INK, 5); s.shape(lk + A([(-10, 10), (10, 10), (19, 62), (-19, 62)]), INK, 4)
    if seen > 0:
        for i in range(7):
            th = 1.42 * back((T - OPEN[i]) / .55, .8) if T > OPEN[i] else 0.; q, leaf = door(s, i, th, None)
            if i and T < OPEN[i - 1]: break
            if i == 0 and th <= 0: s.pen(np.r_[q, q[:1]], 15, INK, u=seen); break
            nx, _ = door(s, i + 1, 0, None); v = int(250 - 7 * i); s.shape(q, (v, v, v), 15 * .90 ** i)
            for a, b, sh_ in ((0, 1, 246), (1, 2, 226), (2, 3, 232), (3, 0, 226)): s.fill([q[a], q[b], nx[b], nx[a]], (sh_, sh_, sh_)); s.pen([q[a], nx[a]], 9 * .90 ** i, seed=a)
            s.shape(nx, (238, 238, 238) if i < 6 else GREEN, 13 * .90 ** i); s.shape(leaf, (206, 204, 202), 12 * .90 ** i); e = leaf[1] * .5 + leaf[2] * .5; s.shape(e + arc(-20 * .8 ** i * math.cos(th), 0, 13 * .8 ** i, 13 * .8 ** i, 0, 360, 12), INK, 4)
    if T < tWalk: p = A((x, DY1)); inn = ease((T - tIn_ + .22) / .2); h = lerp(p + A((-140, -300)), lk + A((150, 0)), inn); aw = ease((T - tTurn - .28) / .3); h = lerp(h, p + A((-120, -230)), aw); turn = ease((T - tTurn) / .2); E.key(s, h + A((10, 0)) if T < tTurn + .28 else h, 250, pi / 2 * (1 if T < tTurn + .28 else 1 - aw)); E.doer(s, p, 620, l=h, face=-.6 + .0 * aw, walk=wk * 5 if wk < 1 else None, smile=.4 + .6 * aw, blink=blink(T, tTurn + 1.5, tTurn + 3.1))
    else: z = .80 ** (5.6 * go); f0 = A((lerp(3305, 2800, ease(go * 3)), DY1)); p = VP + (f0 - VP) * z; E.key(s, p + A((-120, -230)) * z, 250 * z, .1 * math.sin(T * 9), 11 * z ** .5); E.doer(s, p, 620 * z, l=p + A((-120, -230)) * z, walk=(T - tWalk) * 3.4, face=-.5 * (1 - go), w=9 * z ** .5)
# ================================================================ 7  the advice, the key, and everything he has
tAdv, tGive, tTake, tBiteK = at('advice of'), at('done the thing', 0, tH), at('read a gazillion'), at('books and', 0, tH + 2) + .10; tStuck, tOut, tPour = at("you've mentored"), at("like if"), at("if you've never", 0, tH) - .10
tEmpty = at('gotten the result') + .45; tWhy = at('why would')
def pose_g(T):
    """neck, size, tilt of the advice giver: the bake needs them too"""
    n = keys(T, (tH - .1, (2960., 60.)), (tAdv, (2830., 170.)), (tGive, (2830., 170.)), (tTake, (2780., 180.)), (tBiteK + .1, (2800., 150.)), (tStuck, (2860., 110.)), (tPour, (2800., 150.)), (tPour + .5, (2700., 260.)), (tEmpty, (2760., 420.)), (tEmpty + .8, (2820., 470.))); S = lerp(400., 330., ease((T - tPour) / (tEmpty - tPour))); ti = keys(T, (tH, -.05), (tAdv, -.16), (tTake, -.08), (tStuck, .04), (tPour, -.05), (tPour + .35, -.42), (tEmpty - .2, -.36), (tEmpty + .4, 0.)); return n, S, ti
def mouth_g(T): n, S, ti = pose_g(T); h = n + A((math.sin(ti) * S * 1.0, -S * math.cos(ti))); return h + S * A((-.62 * math.sin(ti) - .10 * math.cos(ti), .62 * math.cos(ti))), h
def heights(T):
    y = surface(); f = min(len(y) - 1, max(0, V._i(T) - V._i(tH))); q = y[f].copy(); q = cv2.blur(q[None], (9, 1), borderType=cv2.BORDER_REPLICATE)[0]; q[y[f] > 2100] = 2620.; return np.r_[q, np.full(300, 2620., np.float32)].astype(np.float32), 2200., 4.
@scene(tH, END + .01)
def advice(c, t):
    T = c.T; s = Set(c, V); k = take('eat_g'); L, K_, N = k.at(t); N, S, ti = pose_g(T); mo, hd = mouth_g(T); s.belly(k, t, 16); po = ease((T - tPour) / .15) * (1 - ease((T - tEmpty + .1) / .3)); talk = ease((T - tH - .1) / .2) * (1 - ease((T - tGive + .1) / .2)); v = .5 + .5 * math.sin(T * 17) * math.sin(T * 5.3 + 1); give = ease((T - tGive + .1) / .35); take_ = ease((T - tTake + .35) / .35); kb = pulse(T, tBiteK, .22, .0, .05); st = (T > tBiteK) * (T < tOut); cl_ = math.exp(-max(0, T - tBiteK) * 5) * math.sin(max(0, T - tBiteK) * 60) * (T > tBiteK) * 10; full = ease((T - tOut + .1) / .3) * (1 - ease((T - tPour) / .12)); done = ease((T - tEmpty) / .4); bk = ease((T - tWhy - .40) / .35)
    p = crown(T, -150); face = .7; hold = p + A((150, -230)); kp = keys(T, (tGive - .1, tuple(p + A((60, -150)))), (tGive + .3, tuple(p + A((165, -250)))), (tTake - .02, tuple(p + A((165, -250)))), (tBiteK, tuple(mo + A((-235, 10)))))
    E.tie(s, N + (0, 20), S * .9)
    la, ra = N + A((-.55 * S, .28 * S)), N + A((.55 * S, .28 * S)); fing = N + A((-430, -330 - 40 * v * talk)); hl = keys(T, (tGive - .1, tuple(fing)), (tGive + .4, tuple(N + A((-400, 120)))), (tTake - .02, tuple(p + A((215, -240)))), (tBiteK, tuple(mo + A((-240, 30)))), (tBiteK + .5, tuple(mo + A((-300, 100)))), (tStuck + .2, tuple(N + A((-500, 420)))), (tEmpty, tuple(N + A((-330, 470)))), (tWhy + .1, tuple(N + A((-430, 330)))))
    near = K_[np.argmin(np.abs(K_[:, 1] - N[1] - 750) + 1e4 * (K_[:, 0] < N[0]))]; hr = lerp(near + A((-30, 0)), N + A((330, 470)), ease((T - tPour) / 1.5))
    def stuck(P): E.key(s, mo + A((-235, 10)), 290, -pi / 2 + .04 * cl_) if st else None
    if T >= tBiteK and T < tOut: pass
    ex = E.head(s, hd + (cl_, 0), S, turn=-.55 * (1 - done) * (1 - .7 * ease((T - tStuck) / .3) * (1 - po)), tilt=ti, jaw=max(.40 * talk * v, .8 * kb, .13 * st, 1.0 * po, .7 * bk), cheek=(full, full), lid=max(.12 + .28 * talk + .20 * done * (1 - bk), blink(T, tStuck + .35, tEmpty + .75)), gaze=(-.9 * (1 - ease((T - tStuck + .1) / .2)) * (1 - done), .4 * give * (1 - st)), brow=(.7 * talk + 1.1 * st + .8 * full + .6 * po, -.6 * po - .7 * done * (1 - bk)), smile=.6 * talk - .4 * done, w=16, hold=stuck)
    if tOut <= T: u = cl((T - tOut) / .45); q = lerp(mo + A((-235, 0)), p + A((150, -250)), u) + A((0, -260 * 4 * u * (1 - u))); E.key(s, q, 290, -pi / 2 + (2 * pi + pi / 2) * out(u, 2))
    E.arm(s, la, hl, S * .82, .28, 1, 15, ang=keys(T, (tGive - .1, -1.75), (tGive + .4, 2.2), (tBiteK, 2.2), (tEmpty, 1.8)), point=talk, grip=.7 * take_ * (T < tStuck)); E.arm(s, ra, hr, S * .82, .28, -1, 15, ang=1.5)
    if T < tBiteK: E.key(s, kp, 290, .12 * math.sin(T * 3) * (T < tTake) + 1.5 * pi * ease((T - tTake + .1) / (tBiteK - tTake)))
    E.doer(s, p, 380, r=(p + A((165, -250)) if T > tOut else lerp(p + A((165, -250)), p + A((90, -150)), ease((T - tTake) / .4)) if T > tTake else kp) + A((0, 0)), face=face, smile=.5, look=(.5, -.6), blink=blink(T, tAdv, tStuck, tWhy))
    O, _, _ = k.at(s.tt(t), 2); s.letters(O)
    if bk > 0: E.book(s, (lerp(2050, 2480, bk), lerp(1200, 520, bk)), 560, 740, .10, 0, 1, 14)
