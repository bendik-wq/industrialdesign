"""From five million to ten. One instrument: a company is a piece of glass exactly five million high, its upper edge is the level line, the dashed line above it is ten. Hiring, advertising and more of the market lift the line by a hair, then it lies down again. A second company of the same size slides into the gap under the dashed line and docks: ten. Then it is one block of a structure that goes on into the dark, and the light goes back to the first piece.
Drawn with ../lab/glass.py (no marker). This file brings its own picture assembly (room, glass, him, table, type) and hands it to the engine as M.compose; the engine still reads the footage and makes the cut-out.
All numbers here are final pixels, 1080 x 1920."""
import vert as V, motion as M, glass as G, matte
import cv2, json, math, numpy as np
from glass import ease, glide, move, lerp, cl, INK, GREEN
from vert import at, end, cam
F, R = V.F, V.R
def _tail(n):
    """the footage goes on for n frames after his last word: room for the light to go back to the beginning"""
    n0, a, b, i = R['seg'][-1]; R['seg'][-1] = (n0, a, b + n, i); R['fr'] = np.r_[R['fr'], np.arange(b, b + n)]; R['n'] += n; R['len'] = R['n'] / F; R['top'] = R['_h'][R['fr'], 1]
    for k in ('cl', 'hx', 'md'): R[k] = np.r_[R[k], np.repeat(R[k][-1:], n)]
_tail(13); END = R['len']; HF = .5 / F; J = json.load(open(V.LF + '/stage.json')); OX, OY = J['ox'], J['oy']
M.HOOKS['room'].clear(); V.MUTE.append((-9, 9999)); cam(0, 1., .5, 0)       # own type, no marker captions; the engine's own camera is not used
@M.shot(0, END + 9, dim=1.)
def all_dark(c, t): pass                                                    # tells the engine to cut him out in every frame
CUT = [n0 / F for n0, *_ in R['seg']]; near = lambda t: min(CUT, key=lambda c: abs(c - t))
# ---------------------------------------------------------------- the level: five million = 248 px, everywhere
X0, X1, IN = 72, 1008, 32; HH = 248; Y10 = 316; Y5 = Y10 + HH; Y0 = Y5 + HH
# ---------------------------------------------------------------- when
T10, THIRE, TADV, TGET, TRIGHT, TYOU, TBUY, TEASY = at('10 mil'), at('hiring more'), at('advertising more'), at('more of the market'), at('right?'), at("You're going"), at('buying your'), near(at("It's much"))
TMIL, TFROM, TSL, TFIVE = at('10 million'), at('from the five'), at('by buying', 1), at('five miller'); TSEAT = TFIVE - .02; TPLAY = near(at("And that's")); THOW = at('This is how') - .06; TLOW = near(at('a lot of the low')); TK = at('the buy and'); TLOOP = at('and build') - .02
# ---------------------------------------------------------------- camera: one still camera per stretch, pushed in very slowly. A cut belongs to whole frames
W_, M_, C_ = .48, .60, .88
SH = [(0., M_, 640), (at("You're probably") - .06, W_, 640), (at('by hiring') - .04, M_, 640), (near(TGET), W_, 640), (TYOU - .05, M_, 640), (TEASY, W_, 640), (near(TFROM), M_, 640), (TPLAY, W_, 640), (THOW, C_, 300), (TLOW, W_, 660), (at('play, this strategy') - .06, M_, 640)]
PUSH = .032
def shot_at(T): i = max(k for k, s in enumerate(SH) if round(T * F) >= round(s[0] * F)); return i, SH[i], (SH[i + 1][0] if i + 1 < len(SH) else END)
_med = {}
def him(T):
    """size and place of his picture: the room point (hx, hy) under the middle of the top of his hair -> screen (540, y)"""
    i, (t0, s, yt), t1 = shot_at(T)
    if i not in _med: a, b = V._i(t0), max(V._i(t0) + 1, V._i(t1 - HF)); f = R['fr'][a:b]; h = R['_h'][f]; L = LOCK[f]; x = h[:, 0] * L[:, 0, 0] + L[:, 0, 2]; hx = float(np.median(x)); le = np.percentile(h[:, 2] * L[:, 0, 0] + L[:, 0, 2], 6); _med[i] = hx, float(np.median(h[:, 1] * L[:, 1, 1] + L[:, 1, 2])), 540. if s == C_ else 540 + float(np.clip(302 - (540 + (le - hx) * s * (1 + PUSH)), 0, 64))      # he keeps clear of the number at the left
    hx, hy, x = _med[i]; z = 1 + PUSH * cl((T - t0) / max(4., t1 - t0)); return s * z, hx, hy, x, yt
def _lock():
    """he re-frames the phone a little while he talks: with this the room stands still and only he moves"""
    from scipy.signal import savgol_filter; Q = np.concatenate([np.load(f'{V.LF}/room/tk_{i}.npz')['M'] for i in range(4)]).reshape(-1, 6).copy()
    for _, a, b, _ in R['seg']:
        q = Q[a:b]; n = np.arange(b - a); ok = np.isfinite(q[:, 0]); q = np.stack([np.interp(n, n[ok], q[ok, k]) for k in range(6)], 1); Q[a:b] = savgol_filter(q, 11, 2, axis=0) if b - a > 11 else q
    Q = Q.reshape(-1, 2, 3); Q[:, :, 2] *= 4; return Q
LOCK = _lock()
def view(T):
    s, hx, hy, x, y = him(T); m = np.eye(3); m[:2] = LOCK[V.srcf(T)]; return np.array([[2 * s, 0, 2 * (x - hx * s)], [0, 2 * s, 2 * (y - hy * s)], [0, 0, 1.]]) @ m
V.view = view; M.VIEW = view; V.viewr = view; M.VIEWR = view
# ---------------------------------------------------------------- the room: rebuilt without him, out of focus, at night. It stands further back than he does, so it grows less when the camera pushes
LAMPS = ((1085, 45, 1.), (1814, 225, 1.), (325, 270, .0), (1022, 400, .0), (1606, 518, .0))      # the ceiling lights and their mirror images in the marble, in pixels of the reference picture
ROOM_X, ROOM_Y = 1705, 835                                                  # the point of that picture behind the middle of the screen, and the one at y 520
_RM = {}
def plate():
    """a good two stops down, the light spots taken out: they come back as clean points, or they would be flat grey discs"""
    if 'p' not in _RM:
        p = cv2.imread(V.LF + '/room/plate.png').astype(np.float32); p = cv2.resize(p, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); h, w = p.shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32); ho = cv2.resize(cv2.imread(V.LF + '/room/hole.png', 0), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; ho = cv2.GaussianBlur(cv2.dilate(ho, np.ones((9, 9), np.uint8)), (0, 0), 14)[..., None]      # where he always sat nobody knows the wall: it is simply dark there
        for x, y, _ in LAMPS:
            d = np.hypot(xx - (x + OX) / 4, yy - (y + OY) / 4); k = cv2.GaussianBlur(np.clip(1.9 - d / 26, 0, 1), (0, 0), 5)[..., None]; ring = (d > 48) & (d < 66); p = p * (1 - k) + np.percentile(p[ring], 22, axis=0) * k
        q = (p / 255) ** 2.15; l = (q @ np.float32((.114, .587, .299)))[..., None]; q = q * (1 - .85 * np.clip((p[..., 0] - p[..., 2] - 8) / 40, 0, 1))[..., None]; q = q * np.float32((.80, .90, 1.04)) * .64 * (1 - .72 * ho); _RM['p'] = (q * 255).clip(0, 255).astype(np.float32)
    return _RM['p']
def room(T, K):
    k = 2 * K; w, h = round(1080 * k), round(1920 * k); s = him(T)[0]; r = .66 * (s / W_) ** .5; z = r / .66; A = np.float32([[2 * r, 0, (540 - (ROOM_X + OX) * r) / 2], [0, 2 * r, (520 - (ROOM_Y + OY) * r) / 2]]); sz = (540, 960)
    b = cv2.warpAffine(plate(), A, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b = cv2.GaussianBlur(b, (0, 0), 3.4 * z); yy, xx = np.mgrid[:960, :540].astype(np.float32); f = np.interp(yy[:, 0] * 2, (0, 220, 520, 1000, 1500, 1920), (.55, .95, 1., .75, .3, .1)); b *= f[:, None, None].astype(np.float32); g = np.zeros((960, 540), np.float32)
    for x, y, a in LAMPS: X, Y = A[0, 0] / 4 * (x + OX) + A[0, 2], A[1, 1] / 4 * (y + OY) + A[1, 2]; d2 = (xx - X) ** 2 + (yy - Y) ** 2; d = np.sqrt(d2); g += a * (np.clip((9.5 * z - d) / (4 * z) + .5, 0, 1) * 165 + 34 * np.exp(-d2 / (2 * (19 * z) ** 2)) + 13 * np.exp(-d2 / (2 * (64 * z) ** 2)))
    b += g[..., None] * np.float32((.86, .94, 1.)); return cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 255)
# ---------------------------------------------------------------- the instrument, flat
XS = np.linspace(X0 + IN, X1 - IN, 260)
def pulse(T, a, up, hold, down, rest=0.): """0 -> 1 -> rest: a push that costs something and is lost again"""; return glide((T - a) / up, 3) * (1 - (1 - rest) * ease((T - a - up - hold) / down))
TRY = [('Hiring', THIRE - .12, 246), ('Advertising', TADV - .12, 540), ('More of the market', TGET - .10, 834)]
def lift(T):
    """how far the line stands above five million, over the whole width"""
    y = np.zeros(len(XS)); s = 104 + 10 * math.sin(min(T, 1.2) / 1.2 * math.pi / 2) if T < END / 2 else 104 * ease((T - TLOOP - 1.0) / (END - TLOOP - .85)); s *= 1 - ease((T - at('five mil') - .02) / 1.25) if T < END / 2 else 1.; y += s * G.swell(XS, 540, 430)
    out_ = 1 - ease((T - TRIGHT) / .9)
    for _, t, x in TRY:
        if t < T < TBUY: y += 46 * pulse(T, t, .5, .22, 1.0, .20) * out_ * G.swell(XS, x, 150)
    return y
def company(cv, y, label, rt=30, rb=30, tint=INK, tint_a=.05, a=1., words=1.):
    G.panel(cv, X0, y, X1 - X0, HH, (rt, rb), .92, tint, tint_a); G.write(cv, label, X0 + IN, y + 60, 32, INK, .64 * words, 420); G.write(cv, '$5M', X0 + IN - 3, y + 60 + 88, 92, INK, words, 650, 100, -20, tab=True)
TIN, TPARK = TBUY - .30, 1.15; PARK = 640.; TGO = TSL + .10; DGO = .92        # the second company: comes into the picture, waits at the right, slides over, takes its place
def dock(T): """0 floating .. 1 one piece"""; return ease((T - TSEAT) / .42)
def second(T): """-> dx, scale, light of the second company"""; e = move((T - TIN) / TPARK, .2); g = move((T - TGO) / DGO, .26); return lerp(lerp(1110., PARK, e), 0., g), lerp(lerp(.94, .972, g), 1., dock(T)), lerp(.80, 1., g)
def flat(T, k, show=1.):
    """the instrument from the front -> premultiplied picture. show = how much of the end state is already back (loop)"""
    loop = T > END / 2 and T >= TLOOP; two = TIN < T and not loop; d = 0. if loop else dock(T); g = GREEN
    l = G.Layer(k, 150, 1000); cv = l.cv; G.shadow(cv, X0, Y5, X1 - X0, HH, a=.5); company(cv, Y5, 'You, today', rt=lerp(30, 0, d))
    q = lift(T); on = ease((T - T10 + .15) / .5) * (1 - .6 * ease((T - T10 - 1.5) / 1.)); on = max(on, ease((T - TMIL + .1) / .5)) if not loop else 0.; five = max(ease((T - TFROM) / .4) * (1 - d), 0.)
    G.target(cv, X0 + IN, X1 - IN, Y10, ease((T - TSEAT - .10) / .55) if not loop else 0., INK, (.42 + .40 * on) * (1 - d), 2.5)
    for s, t, x in TRY: a = ease((T - t) / .35) * (1 - .55 * ease((T - t - .9) / .8)) * (1 - ease((T - TRIGHT - .1) / .7)); G.write(cv, s, x, Y5 - 46 - 26, 32, INK, .92 * a, 480, align='c')
    G.level(cv, XS, Y5 - q, Y5, INK, lerp(1., .20, d), lerp(3.5, 1.5, d), .13, 1 - d, .16 * (1 - d))
    G.write(cv, '$10M', X1 - IN + 4, Y10 - 30, 84, INK, lerp(.46, 1., max(d, .55 * on)), 800, 125, -14, 'r', True)
    pic = l.pix(), l.y0
    if two:
        dx, _, _ = second(T); dx2 = second(T + 1 / F)[0]
        def b(cv, u):
            dx, s, li = second(T + u / F); X, Y = 540 + dx, Y10 + HH / 2; cv.save(); cv.translate(X, Y); cv.scale(s, s); cv.translate(-540, -Y)
            if d < 1: G.shadow(cv, X0, Y10, X1 - X0, HH, a=.6 * (1 - d))
            company(cv, Y10, 'Your competitor', rb=lerp(30, 0, d), tint=tuple(lerp(a, b, d) for a, b in zip(INK, GREEN)), tint_a=lerp(.05, .13, d)); G.level(cv, XS, XS * 0 + Y10, Y10, INK, (1 - d), 3.5, 0, 0, .1); cv.restore()
        p, y0 = G.shutter(b, k, abs(dx2 - dx) > 1.2, int(np.clip(abs(dx2 - dx) * k / 3.5, 5, 22)), 150, 1000); li = second(T)[2]; p[..., :3] *= li; pic = p + pic[0] * (1 - p[..., 3:4]), pic[1]
        if T > TSEAT:                                                       # the line of both: the green runs along it from the left, the reading comes to rest at the right end
            w = ease((T - TSEAT - .12) / .75); l = G.Layer(k, 150, 1000); n = max(2, int(260 * w)); G.level(l.cv, XS[:n], XS[:n] * 0 + Y10, Y10, g, min(1., w * 12), 3.5, 0, 1., .20); p = l.pix(); pic = p + pic[0] * (1 - p[..., 3:4]), pic[1]
    return pic
# ---------------------------------------------------------------- the structure: the same docked pair, seen from the side, and what stands behind it
DEEP, STEP, ROWS, FOC = 190., 560., 7, 1500.
TROW = [TLOW, at('low key') + .1, at('has been') - .1, at('via this') - .2, at('via this') + .5, at('play, this strategy') - .3, at('play, this strategy') + .3]
def turn(T): """0 = from the front, 1 = from the side and further off"""; return ease((T - TLOW - .25) / 3.9) * (1 - ease((T - TLOOP) / 1.45))
def project(P, T):
    u = turn(T); drift = .5 * ease((T - TLOW - 3) / 6) * u; th = math.radians(38 * u + 2 * drift); z = lerp(1., .84, u); P = np.asarray(P, float); x, y, d = P[..., 0] - 540, P[..., 1], P[..., 2]; X, D = x * math.cos(th) + d * math.sin(th), -x * math.sin(th) + d * math.cos(th); X = X - 170 * u; D = D + 60 * u; ey = lerp(620., 60., u); s = FOC / (FOC + D) * z; return np.stack([540 + X * s, ey + (y - ey) * s + 10 * u], -1)
def quad(cv, q, shader): p = G.curve(*np.asarray(q).T); p.close(); cv.drawPath(p, G.paint(shader=shader))
def row(cv, T, i, dx, words):
    import skia; z0 = i * STEP; u = turn(T); r = lerp(30, 8, ease(u / .10)); v = ease((u - .03) / .12); B = [(X0, Y10), (X1, Y10), (X1, Y0), (X0, Y0)]; at_ = lambda pts, z: project([(x + dx, y, z0 + z) for x, y in pts], T); fr, bk = at_(B, 0), at_(B, DEEP)
    if u > .02:
        G.shadow(cv, *(lambda a, b: (a[0], a[1], b[0] - a[0], b[1] - a[1]))(fr.min(0), fr.max(0)), a=.35 * u)
        quad(cv, [fr[1], bk[1], bk[2], fr[2]], G.fade(fr[1], bk[1], [(0, (30, 34, 38), .97 * v), (1, (13, 15, 17), .97 * v)])); quad(cv, [fr[0], fr[1], bk[1], bk[0]], G.fade(fr[0], bk[0], [(0, (34, 58, 48), .97 * v), (1, (22, 30, 28), .97 * v)])); e = G.paint((255, 255, 255), .16 * v, stroke=1.3)
        for a, b in ((bk[0], bk[1]), (fr[0], bk[0]), (fr[1], bk[1]), (bk[1], bk[2]), (fr[2], bk[2])): cv.drawLine(*map(float, a), *map(float, b), e)
        m = at_([(X1, Y5)], 0)[0], at_([(X1, Y5)], DEEP)[0]; cv.drawLine(*map(float, m[0]), *map(float, m[1]), G.paint((255, 255, 255), .14 * v, stroke=1.3))
    mt = skia.Matrix(); mt.setPolyToPoly([skia.Point(x, y) for x, y in B], [skia.Point(float(x), float(y)) for x, y in fr]); cv.save(); cv.concat(mt)
    company(cv, Y5, 'You, today', rt=0, rb=r, words=words); company(cv, Y10, 'Your competitor', rt=r, rb=0, tint=GREEN, tint_a=.13, words=words); G.level(cv, XS, XS * 0 + Y5, Y5, INK, .20, 1.5, 0, 0, 0); G.level(cv, XS, XS * 0 + Y10, Y10, GREEN, 1., 3.5, 0, words, .2); cv.restore()
def structure(bg, T, k):
    back = 1 - ease((T - TLOOP - .15) / 1.0); words = 1 - ease((T - TLOW - .10) / .8)
    for i in range(ROWS - 1, -1, -1):
        t = TROW[i]; e = 1. if i == 0 else move((T - t) / 1.5, .28); a = 1. if i == 0 else ease((T - t) / .9)
        if a <= 0: continue
        li = .72 ** i * a * (back if i else 1.); f = lambda cv, u: row(cv, T, i, 0. if i == 0 else 900. * (1 - move((T + u / F - t) / 1.5, .28)), words if i == 0 else 0.)
        p, y0 = G.shutter(f, k, i > 0 and 0 < (T - t) < 1.1, 5, 0, 1000); s = 1.1 * i * turn(T); p = cv2.GaussianBlur(p, (0, 0), s * k) if s * k > .35 else p; al = a * (back if i else 1 - ease((T - TLOOP - 1.0) / .55)); q = p.copy(); q[..., :3] *= .72 ** i; G.put(bg, q, y0, al)
    a = words
    if a > 0: l = G.Layer(k, 200, 330); G.write(l.cv, '$10M', X1 - IN + 4, Y10 - 30, 84, INK, a, 800, 125, -14, 'r', True); l.over(bg)
# ---------------------------------------------------------------- the words he says
SAY = ["K|So you're at|five mil today.", "You're probably", "not going to get", "to the 10 mil", "by hiring more,", "advertising more,", "getting more", "of the market, right?", "You're going to get", "more of the market", "K|by buying your|competitors.", "It's much easier", "to get to the 10 million", "from the five", "by buying", "another five miller.", "And that's really the play.", "This is how a lot", "of the billionaires", "out there in the world,", "a lot of the", "low key wealth", "has been made", "via this play,", "this strategy", "that I'm talking about,", "K|the buy and|build model."]
def _lines():
    import re; w = R['words']; n = lambda x: re.sub(r"[^a-z0-9]", '', x.lower()); i = 0; o = []
    for s in SAY:
        key = s[:2] == 'K|'; ls = s[2:].split('|') if key else [s]; g = []
        for j, x in enumerate(ls):
            for t in x.split(): assert n(t) == n(w[i][2]), (t, w[i]); g.append((j, t, w[i][0], w[i][1])); i += 1
        o.append([g[0][2] - .06, g[-1][3] + .45, key, g])
    assert i == len(w), (i, len(w)); o[0][0] = -9.; o[-1][1] = 1e9
    for a, b in zip(o, o[1:]): a[1] = min(a[1], b[0]) if b[0] - a[1] > .25 else b[0]
    return o
LINES = _lines(); YT = 1540; BIG = 92
def type_(bg, T, k):
    for a, b, key, g in LINES:
        if not a <= T < b: continue
        l = G.Layer(k, 1380, 1600); fade_ = min(ease((T - a) / .16) if a > 0 else 1., 1 - ease((T - b + .13) / .13) if b < END else 1.); n = g[-1][0] + 1
        for j in range(n):
            ws = [q for q in g if q[0] == j]; big = key and (j == n - 1 or ws[0][1] in ('the',)); st = (BIG, 800, 125, -14) if big else (56, 500, 100, 0); ws = [(j, t.upper().rstrip('.,') if big else t.rstrip('.,') if t == g[-1][1] else t, t0, t1) for j, t, t0, t1 in ws]; full = ' '.join(t for _, t, *_ in ws); w = G.text(full, *st)[1]; y = YT - (n - 1 - j) * (100 if big else 102); x = 540 - w / 2; done = ''
            for _, t, t0, _ in ws: wx = G.text(done + t, *st)[1] - G.text(t, *st)[1]; l.cv.save(); l.cv.translate(x + wx, y + 2); l.cv.drawPath(G.text(t, *st)[0], G.paint((0, 0, 0), (.6 if key else .42) * fade_, blur=15)); l.cv.restore(); G.write(l.cv, t, x + wx, y, st[0], INK, fade_ * (1. if key else .40 + .60 * ease((T - t0 + .06) / .18)), *st[1:]); done += t + ' '
        l.over(bg); return
# ---------------------------------------------------------------- one frame
TAB = 1640; _fl = {}
def floor_(T):
    """where it has to be black: at the lower edge of his picture at the latest"""
    i, (t0, *_), t1 = shot_at(T)
    if i not in _fl: _fl[i] = min(1600., min((lambda v: (v[1, 2] + v[1, 1] * 2160 - abs(v[1, 0]) * 3840) / 2)(view(t)) for t in np.arange(t0 + HF, t1 - HF, 3 / F)) - 8)
    return _fl[i]
def table(bg, k, T):
    """the light falls off towards us; the edge of a black table lies in front of him, far too close to be sharp"""
    h, w = bg.shape[:2]; y = np.arange(h, dtype=np.float32) / k; s, _, _, _, yt = him(T); chin = yt + 1115 * s; a = max(1130, chin - 20); u = np.clip((y - a) / (floor_(T) - a), 0, 1); f = (1 - u) ** 2.5 * .99 + .01; bg *= f[:, None, None]
    t = np.clip((y - TAB + 40) / 80, 0, 1); t = (t * t * (3 - 2 * t))[:, None, None]; v = np.clip((y - TAB) / 280, 0, 1); x = (np.arange(w, dtype=np.float32) / w - .5)[None]; g = (np.exp(-(x / .44) ** 2) * (1 - v[:, None]) ** 2.)[..., None] * np.float32((7, 7, 8)) + np.float32((7, 6, 6)); bg[:] = bg * (1 - t) + g * t
_FP = {}
def cut(im, m, T, K):
    """his cloth and hands from the net, his hair strand by strand"""
    if 'f' not in _FP: _FP['f'] = np.load(V.LF + '/face.npz')['p']
    v = view(T); P = _FP['f'][V.srcf(T)][matte.OVAL]; P = (P @ v[:2, :2].T + v[:2, 2]) * K; P = P if np.isfinite(P).all() else None; f, a = G.hair(im, m, P, 2 * K); i = V._i(T); return f, G.steady(a, P, i if shot_at(T)[0] == shot_at(max(0., T - 1 / F))[0] else -9, 2 * K)
def compose(im, m, T, K, raw=None):
    k = 2 * K; h, w = im.shape[:2]; im, m = cut(matte.clean_edge(im, dict(matte=m, L=1.)) if raw is None else raw, m, T, K); bg = room(T, K); alone = THOW - HF <= T < TLOW - HF
    if TLOW - HF <= T: structure(bg, T, k)
    if not alone and T < TLOW - HF: p, y0 = flat(T, k); G.put(bg, p, y0)
    elif T >= TLOOP:                                                        # the light goes back to the first piece: the gap is open again
        p, y0 = flat(T, k); G.put(bg, p, y0, ease((T - TLOOP - .85) / .55))
    G.behind_him(bg, m, k); a = m[..., None]; bg = bg * (1 - a) + im * a; table(bg, k, T); type_(bg, T, k); return G.dither(bg, V._i(T))
M.compose = compose
