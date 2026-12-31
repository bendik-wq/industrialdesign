"""The reel "new_boss": ten white office chairs, drawn, on his real rooftop. They bolt from the table (= the first frame); the wise way is so smooth that nobody turns round; he says it anyway, and all ten turn round.
Place: ../lab/roof_plate.py (the empty rooftop out of the take), ../lab/roof_ink.py (deck that goes on, light bars, chairs in the pen), ../lab/known_cut.py (him).
    python3 r_new_boss.py voice OUT.wav ; words        sound alone ; words with reel frames
    python3 r_new_boss.py still OUT.jpg N [N ...]      1080 x 1920 (SIZE=540 smaller)
    python3 r_new_boss.py strip OUT.jpg N0 N1 COUNT COLS
    python3 r_new_boss.py part W/N ; join OUT.mp4      SIZE=270 PARTS=dir for the draft; resumable, 24 frames a piece
    python3 r_new_boss.py map                          list of interrupts and the longest gaps"""
import functools, json, math, os, subprocess as sp, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab', HERE + '/../longform']
import cv2, numpy as np, roof_ink as R, known_cut as KC, bare_room as BR, study as Y
cv2.setNumThreads(1); LF = os.environ['LF']; F = 24000 / 1001; pi = math.pi
# ---------------------------------------------------------------- cut (frames of clean.mp4, edges read on the sound)
SEG = [(34, 58), (70, 101), (118, 155), (213, 226), (255, 330), (352, 437), (466, 552), (580, 638), (647, 715), (744, 1016), (1030, 1181), (1193, 1260)]
S0 = np.cumsum([0] + [b - a for a, b in SEG]).tolist(); NF = S0[-1]; SRC = [f for a, b in SEG for f in range(a, b)]
def at(f):
    """frame of the take -> frame of the reel"""
    for (a, b), s in zip(SEG, S0):
        if a <= f <= b: return s + f - a
    raise ValueError(f)
def sm(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)
def ez(n, a, b): u = min(1., max(0., (n - a) / max(1e-6, b - a))); return u * u * u * (u * (6 * u - 15) + 10)
lerp = lambda a, b, u: a + (b - a) * u
def words():
    w = json.load(open(LF + '/words_exact.json'))['new_boss']; o = []
    for a, b, t in w:
        for (x, y), s in zip(SEG, S0):
            if x <= (a + b) / 2 * F < y: o.append((round(s + a * F - x, 1), round(s + b * F - x, 1), t))
    return o
# ---------------------------------------------------------------- shots (F1 waits 8 frames: he comes up out of the lower edge, his chin is in the picture from 474 on)
A_, S2, D_, S5, F1, F2, F3, G1, G2, G3, G4, I1, I2, J_, F1b = 0, at(70), at(291), at(352), at(474), at(580), at(647), at(744), at(811), at(867), at(928), at(1030), at(1100), at(1193), at(505)
RESIGN, BACK, CO, HEAD, SINK, TURN, BLAH, CARE, FREAK = at(143), at(257), at(424), F3 + 3, at(847), at(978), at(1164), at(1217), at(1241)
V0 = R.View(.50, 1722, 425); V2 = R.View(.90, 1850, 300); V5 = R.View(.74, 1800, 395); V7 = R.View(.74, 1800, 395)
# ---------------------------------------------------------------- the chairs: seats round the table, and a small world in which they roll, bump and lean
TX, TY, TL = -.28, 5.72, 3.3; SEAT = [(TX + s * .93, 4.40 + i * .66, -s * pi / 2) for i in range(5) for s in (-1, 1)]; HEADSEAT = (TX, TY + TL / 2 + .34, 0.)
def table(): return R.table(TX, TY, TL)
class World:
    """discs on castors: each has a wish (velocity), a mass, a spin and a lean; four steps a frame"""
    def __init__(s, n, seed, tab=False): s.n, s.g, s.tab = n, np.random.default_rng(seed), tab; s.p = np.zeros((n, 2)); s.v = np.zeros((n, 2)); s.a = np.zeros(n); s.w = np.zeros(n); s.l = np.zeros((n, 2)); s.lv = np.zeros((n, 2)); s.fall = np.full(n, np.nan); s.fa = np.zeros(n); s.fw = np.zeros(n); s.fd = np.zeros(n); s.hit = []; s.run = 0.
    def step(s, wish, dt, face=None, grip=5., amax=11.):
        acc = np.clip((wish - s.v) * grip, -amax, amax); down = ~np.isnan(s.fall); acc[down] = -s.v[down] * 4; s.v += acc * dt; s.p += s.v * dt; s.w *= math.exp(-1.6 * dt)
        if face is not None: d = (face - s.a + pi) % (2 * pi) - pi; s.w += np.where(np.isnan(d), 0, np.nan_to_num(d)) * 26 * dt - np.where(np.isnan(d), 0, s.w) * 7 * dt
        s.w = np.clip(s.w, -5.5, 5.5); s.a += s.w * dt; s.lv += (-(s.l - s.v * s.run) * 150 - s.lv * 11 - acc * 1.25) * dt; s.l += s.lv * dt
        for i in range(s.n):
            for j in range(i):
                d = s.p[i] - s.p[j]; q = math.hypot(*d); m = .60
                if 1e-6 < q < m:
                    e = d / q; s.p[i] += e * (m - q) / 2; s.p[j] -= e * (m - q) / 2; u = (s.v[i] - s.v[j]) @ e
                    if u < 0: J = -u * .72; s.v[i] += e * J; s.v[j] -= e * J; t = (s.v[i] - s.v[j]) @ np.array((-e[1], e[0])); s.w[i] += t * 1.0 + J * .6 * (-1) ** i; s.w[j] += t * 1.0 - J * .6 * (-1) ** j; s.lv[i] += e * J * 1.0; s.lv[j] -= e * J * 1.0; J > .35 and s.hit.append((i, j, J))
            if s.tab:
                d = s.p[i] - (TX, TY); h = np.array((.55 + .27, TL / 2 + .27)); o = np.abs(d) - h
                if (o < 0).all(): k = int(np.argmax(o)); s.p[i, k] = (TX, TY)[k] + math.copysign(h[k], d[k]); s.v[i, k] *= -.2
        k = down & (s.fa < 1.52); s.fw[k] += (np.sin(s.fa[k] + .02) * 13 + .2) * dt; s.fa[k] += s.fw[k] * dt; k = down & (s.fa >= 1.52); s.fa[k] = 1.52; s.fw[k] = np.where(np.abs(s.fw[k]) > .8, -s.fw[k] * .22, 0)
    def state(s):
        o = []
        for i in range(s.n):
            q = R.chair(*s.p[i], s.a[i], id=i, v=float(np.hypot(*s.v[i]) + abs(s.w[i]) * .3)); m = float(np.hypot(*s.l[i]))
            if not np.isnan(s.fall[i]): q['tip'] = (float(s.fa[i]), float(s.fd[i])); q['v'] += abs(float(s.fw[i])); q['star'] = float(s.fall[i])
            elif m > .002: q['tip'] = (min(m, .40), math.atan2(s.l[i, 1], s.l[i, 0]))
            o.append(q)
        return o
def play(w, n0, n1, rule, sub=16):
    """runs a world from frame n0 to n1 -> [frame][step] states, so that a frame can be drawn with an open shutter"""
    o = {}
    for n in range(n0, n1):
        o[n] = []
        for k in range(sub): wish, face = rule(n + k / sub, w); w.step(wish, 1 / F / sub, face); o[n].append(w.state()) if k < 6 else None
    return o
FLEE = [(-.10, -1.0), (.30, -1.0), (-1.0, -.75), (.85, -.85), (-1.1, -.12), (1.1, -.2), (-1.0, .32), (1.0, .22), (-.8, .7), (.75, .62)]
@functools.lru_cache(None)
def bolt(n0, who, seed, start, n1, speed=2.5, fall=None):
    """from their seats out of the picture"""
    w = World(10, seed, True); w.run = .23; w.p[:] = [q[:2] for q in SEAT]; w.a[:] = [q[2] for q in SEAT]; g = np.random.default_rng(seed); go = {i: start + g.uniform(0, 3.5) for i in who}; sp_ = g.uniform(.85, 1.2, 10) * speed; turn = g.uniform(2.5, 5.5, 10) * np.where(np.arange(10) % 2, 1, -1) * g.choice((1, 1, -1), 10); off = set()
    def rule(n, w):
        v = np.zeros((10, 2)); f = np.array([np.nan if i in who else SEAT[i][2] for i in range(10)])
        for i in who:
            if n >= go[i]: d = np.array(FLEE[i]); v[i] = d / np.hypot(*d) * sp_[i]; f[i] = math.atan2(d[0], -d[1]) + .35 * math.sin(n * .55 + i * 2)
            if fall and i == fall[0] and n >= fall[1] and np.isnan(w.fall[i]): w.fall[i] = 0; w.fa[i] = .22; w.fw[i] = 1.6; w.fd[i] = math.atan2(*FLEE[i][::-1])
        return v, f
    return play(w, n0, n1, rule)
OPEN = lambda: bolt(-14, tuple(range(10)), 5, -14, S2 + 2, 1.5, (0, -6.))      # the first frame is the ninth of the flight: that is where the last shot stops
@functools.lru_cache(1)
def thinker():
    """four go past; one stays, looks after them, looks at us, goes too; and looks round the corner again"""
    w = World(6, 3); w.run = .06; w.p[:] = [(.02, 4.75), (1.5, 6.3), (.75, 5.6), (2.3, 4.0), (-.9, 6.6), (2.6, 5.5)]; w.a[:] = [.15, -1, .8, -1.9, -1.2, -.6]; w.v[1:] = (-2.6, -.2); w.w[1:] = (2, -3, 3, -2, 2.4)
    def rule(n, w):
        v = np.zeros((6, 2)); f = np.full(6, np.nan); v[1:] = [(-2.9, -.25), (-2.7, -.5), (-3.2, .35), (-2.6, 0), (-3., .1)]; t = n - S2; r = n - RESIGN
        f[0] = .15 if t < 9 else -1.15 if t < 26 else .75 if t < 38 else .05 if r < -5 else -.5 if r < 1 else -1.2       # after them, at us, a breath, off
        if 0 <= r < BACK - RESIGN - 3: v[0] = (-3.5, -.1)
        elif -5 <= r < 0: v[0] = (.35, .1)
        if BACK - RESIGN - 3 <= r:
            if not hasattr(w, 'b'): w.b = 1; w.p[0] = (-2.15, 4.75); w.v[0] = 0; w.a[0] = 1.3
            v[0] = (np.clip((-.62 - w.p[0, 0]) * 2.6, -1, 1.35), 0); f[0] = .55
        return v, f
    return play(w, S2 - 3, D_ + 2, rule)
@functools.lru_cache(1)
def scramble():
    """everybody wants somewhere else, through everybody else"""
    P = [(-1.5, 3.9), (1.45, 4.1), (-1.9, 5.2), (1.9, 5.4), (-1.2, 6.6), (1.3, 6.7), (.1, 6.9), (-.35, 4.9), (.55, 5.2), (0., 3.55)]; G = [(1, .55), (-1, .5), (1, -.1), (-1, -.05), (1, -.65), (-1, -.7), (-.35, -1), (.9, .4), (-.95, .2), (.25, 1)]; w = World(10, 8); w.p[:] = P; g = np.random.default_rng(2); w.a[:] = g.uniform(-pi, pi, 10); w.w[:] = g.uniform(-2.5, 2.5, 10); n0 = S5 - 8; t2 = CO - 14
    def rule(n, w):
        v = np.zeros((10, 2))
        for i in range(10):
            d = np.array(G[i]); d = d / np.hypot(*d); k = (n - S5) / 26 + i * .7
            if n < t2 - i * 3 or i == 8: c = np.array((0, 5.15)) - w.p[i]; v[i] = d * 2.0 * math.cos(k * 1.9) + c * .9
            else: v[i] = np.array((-1 if w.p[i, 0] < 0 else 1, (w.p[i, 1] - 5.1) * .35)) * 3.1
            if n > t2 - i * 3 + 30: v[i] *= 1
        if n >= t2 - 2 and np.isnan(w.fall[8]): w.fall[8] = 0; w.fa[8] = .25; w.fw[8] = 2.; w.fd[8] = -.6; w.w[8] *= .2
        if n >= t2 - 2: v[8] = 0; w.p[8] += (np.array((-.45, 4.75)) - w.p[8]) * .012; w.fall[8] = w.fall[8] + 17. * math.exp(-max(0, n - t2) / 34) / F / 16
        return v, np.full(10, np.nan)
    return play(w, n0, F1 + 2, rule)
def loop_path(i, u):
    """seat i -> the next seat, u 0..1, on a track round the table; the backs stay outside"""
    s = 1 if SEAT[i][0] > TX else -1; k = i // 2; k2 = k + (-1 if s > 0 else 1); x, y = SEAT[i][:2]
    if 0 <= k2 < 5: y2 = SEAT[k2 * 2 + (s > 0)][1]; return x + s * .16 * math.sin(pi * u), lerp(y, y2, u), -s * pi / 2
    end = 1 if s < 0 else -1; r = .93; q = u * (pi + .0); cy = y; bulge = .86; ang = q; X = TX + s * r * math.cos(ang); Yy = cy + end * bulge * math.sin(ang); return X, Yy, -s * pi / 2 - (s * end) * -ang
def calm(n):
    """at the table: before the change, during it, after it"""
    o = []; u = ez(n, F2 + 6, F2 + 50)
    z = .42 * (1 - ez(n, F1 - 8, F1 + 26)) if n < F2 else 0.                    # they are just rolling in, all together
    for i in range(10): x, y, a = loop_path(i, u); o.append(R.chair(x + (z if x > TX else -z), y, a, id=i, v=.0 if u in (0, 1) and z < .01 else .9))
    return o
def head(n):
    u = ez(n, HEAD, HEAD + 34); x, y, a = HEADSEAT; k = 1 - u; return R.chair(x + 2.3 * k, y + .30 * math.sin(pi * u), a + .9 * math.sin(pi * min(1, u * 1.15)) * (1 - u), id=20, v=.0 if u in (0., 1.) else 1.2) if n >= HEAD - 1 else None
LOOK = [math.atan2(q[0], q[1] - .0) * -.55 for q in SEAT]                    # turned to the lens, each a little towards the middle
def turned(n):
    """the big one: eight frames, all at once, dead stop (one breath of the backs after it)"""
    u = min(1., max(0., (n - TURN) / 8.)); u = .4 * u + .6 * u * u * (3 - 2 * u); o = []
    for i, (x, y, a) in enumerate(SEAT):
        b = LOOK[i]; d = (b - a + pi) % (2 * pi) - pi; s = -1 if x < TX else 1; q = R.chair(x + s * .06 * u, y, a + d * u, id=i, v=2.6 if 0 < u < .995 else 0.)
        t = n - TURN - 8
        if 0 <= t < 9: q['tip'] = (.055 * math.sin(pi * t / 9), pi / 2)
        o.append(q)
    return o
def bored(n):
    """blah, blah, blah: the backs sink a little further each time"""
    o = turned(TURN + 40)
    for i, q in enumerate(o):
        k = sum(sm(n, BLAH + j * 3.6 + i % 3 * .8, BLAH + 3 + j * 3.6 + i % 3 * .8) for j in range(3)) / 3; h = 1 - sm(n, J_ - 1, J_ + 2) * 0
        if k > 0: q['tip'] = (.16 * k * h, math.atan2(math.cos(q['turn']), -math.sin(q['turn']))); q['v'] = .4 if k < 1 else 0
    return o
STAY = (1, 2, 5, 6, 9); GO = (0, 3, 4, 7, 8)
@functools.lru_cache(1)
def split():
    """half turn their backs, half go"""
    w = World(10, 5, True); w.run = .20; w.p[:] = [q[:2] for q in SEAT]; w.a[:] = LOOK; w.l[:] = [(-.16 * math.sin(a), .16 * math.cos(a)) for a in LOOK]; g = np.random.default_rng(5); go = {i: FREAK + g.uniform(0, 2.5) for i in GO}; sp_ = g.uniform(.95, 1.2, 10) * 2.7; off = set()
    def rule(n, w):
        v = np.zeros((10, 2)); f = np.array(LOOK, float)
        for i in STAY: f[i] = SEAT[i][2] if n >= CARE + STAY.index(i) * 1.6 else LOOK[i]
        for i in GO:
            if FREAK - 5 < n < go[i]: v[i] = -np.array(FLEE[i]) * .12
            if n >= go[i]: d = np.array(FLEE[i]); v[i] = d / np.hypot(*d) * sp_[i]; f[i] = math.atan2(d[0], -d[1]) + .3 * math.sin(n * .55 + i * 2)
        return v, f
    return play(w, J_, NF + 2, rule)
# ---------------------------------------------------------------- state of every frame
def push(n, a, b, k): return 1 + k * (n - a) / max(1, b - a)
def scene(n, sub=0):
    """-> view, things, light 0..1, shift of the light, softness of the place in pixels, him (scale, middle, column of the take) or None"""
    pick = lambda d: d[int(min(max(n, min(d)), max(d)))][sub]; hs = [] if n < HEAD else [head(n)]
    if n < S2: return V0, pick(OPEN()) + [table()], .5, 0., 0., (.56, 548, None, 1545)
    if n < D_: return V2, pick(thinker()), .5, .5, 0., None
    if S5 <= n < F1: return V5, pick(scramble()), .5, .2, 0., None
    if F1 <= n < F1b: return V0, calm(n) + [table()], .5, .1, 0., (.56, 548, None, 1501)
    if F1b <= n < G1: return V7, calm(n) + hs + [table()], .5, .1 + .55 * sm(n, F3 + 30, G1 + 14), 0., None
    if G2 <= n < G3: d = sm(n, SINK, SINK + 24); return V0, turned(0) + [head(n), table()], .5 - .42 * d, .65 + .25 * d, 9., (.64, 552, None, 1512)
    if G4 <= n < I1: return V7, turned(n) + [head(n), table()], .10, .9, 9. * (1 - sm(n, G4 + 6, G4 + 24)), None      # nobody in it: when they have turned, nothing moves
    if I2 <= n < J_: return V0, bored(n) + [head(n), table()], lerp(.10, .5, sm(n, I2 + 10, J_ - 10)), .9 - .8 * sm(n, I2 + 10, J_ - 10), 0., (.56, 548, None, 1512)
    if n >= J_: return V0, pick(split()) + [head(n), table()], .5, .1, 0., (.56, 548, None, 1512)
# ---------------------------------------------------------------- his own picture, close
CLOSE = {'D': (D_, S5, .70, 540, 1.), 'G1': (G1, G2, .66, 560, 1.), 'G3': (G3, at(903), .74, 560, 1152.), 'G3b': (at(903), G4, .84, 560, 1078.), 'I1': (I1, at(1063), .66, 560, 1.), 'I1b': (at(1063), I2, .80, 560, 1.)}      # G3: his hand with something in it waves left of the frame, x of the take under 757
def take(f):
    s = _t.get('v')
    if s is None or not (s[1] <= f < s[1] + 40):
        if s: s[0].stdout.close(); s[0].terminate(); s[0].wait()
        s = _t['v'] = [sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, f / F - .004):.4f}', '-threads', '1', '-i', os.environ['SRC'], '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=3840 * 2160 * 3), f, None]
    while s[1] <= f: s[2] = s[0].stdout.read(3840 * 2160 * 3); s[1] += 1
    return np.frombuffer(s[2], np.uint8).reshape(2160, 3840, 3)
_t = {}
def close(n, W, H):
    if W < 1080: return cv2.resize(close(n, 1080, 1920), (W, H), interpolation=cv2.INTER_AREA)
    a, b, s, X_, ext = next(c for c in CLOSE.values() if c[0] <= n < c[1]); k = W / 1080; s *= push(n, a, b, .018 if b - a > 30 else .008); im = take(SRC[n]); foot = 1920.; hx = 2. * (_track()[SRC[n]] if ext == 1. else ext)
    P = BR.raw(R.plate(), hx, s * k, X_ * k, foot * k, vp=(1830, 1240), size=(W, H)).astype(np.float32); top = (foot - 2160 * s) * k; e = np.clip((np.arange(H, dtype=np.float32) - top) / (70 * k), 0, 1); e = (e * e * (3 - 2 * e))[:, None, None]      # above the filmed picture the empty roof goes on, his flying hair melts into it
    I = BR.raw(im, hx, s * k, X_ * k, foot * k, vp=(1830, 1240), size=(W, H)).astype(np.float32); I = I * e + P * (1 - e); g = np.arange(H, dtype=np.float32) / k; t = float(np.median(_top()[[SRC[m] for m in range(a, b)]])) * 2; y0 = 1920 - (2160 - t) * s; w = (1 - np.clip((g - y0 + 95) / 70, 0, 1)); w = (w * w * (3 - 2 * w))[:, None, None]; I = I * (1 - w) + cv2.GaussianBlur(I, (0, 0), 15) * w; d = 1 - .42 * (1 - np.clip((g - y0 + 60) / 420, 0, 1)) ** 1.5; return I * d[:, None, None]      # the slats above him are near the lens: soft and a little darker, the words stand there
# ---------------------------------------------------------------- picture
@functools.lru_cache(6)
def _him(f, W):
    q = cv2.imread(f'{LF}/cutk/{f:05d}.png', -1).astype(np.float32); a = ((q[..., 3:] / 255 - .10) / .84).clip(0, 1); t = int(_top()[f]); b = min(1080, t + 300); y0 = max(0, t - 120)
    c = cv2.morphologyEx(np.uint8(a[y0:b, :, 0] > .55), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37))); _, L, st, _ = cv2.connectedComponentsWithStats(c); c = np.uint8(L == 1 + int(np.argmax(st[1:, 4]))); d = cv2.distanceTransform(1 - c, cv2.DIST_L2, 5); u = np.clip((np.arange(b - y0, dtype=np.float32) - (b - y0 - 90)) / 90, 0, 1)[:, None]; k = 1 - np.clip((d - 7) / 16, 0, 1); a[y0:b, :, 0] *= k + (1 - k) * u      # his flying hair catches the sun between the slats and would hang over the deck as a bright tuft: strands end a few pixels outside the hair
    p = _face()[f]; z = np.zeros(a.shape[:2], np.uint8); cv2.fillConvexPoly(z, cv2.convexHull(np.int32(p)), 1); l = q[..., :3] @ np.float32((.114, .587, .299)); near = cv2.dilate(np.uint8(a[..., 0] < .4), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (141, 141))); mid = p[:, 0].mean(); by = np.where(np.arange(1920) < mid, p[105, 1], p[334, 1])[None] + 26; up = np.clip((by - np.arange(1080)[:, None]) / 14, 0, 1)
    k = cv2.morphologyEx(np.uint8((l > 84) & (l < 196)), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); _, L = cv2.connectedComponents(k | z, connectivity=4); on = np.unique(L[z > 0]); keep = cv2.dilate(np.uint8(np.isin(L, on[on > 0])), np.ones((9, 9), np.uint8)); keep = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2)
    w = np.clip((l - 66) / 34, 0, 1) * near * up * (1 - keep); w = np.maximum(w, np.float32(cv2.dilate(np.float32(np.clip((l - 196) / 14, 0, 1) * near * up * (1 - z)), np.ones((5, 5))))); a[..., 0] *= 1 - cv2.GaussianBlur(np.float32(w), (0, 0), .8)      # above his brows only hair may stand outside the face, and hair is dark: what is bright there is the place between his strands. The whole forehead (one smooth piece with the face) stays as it is
    if 466 <= f < 552: z = q[850:, :860]; w = np.float32((z[..., :3] @ np.float32((.114, .587, .299)) > 44) & (np.abs(z[..., 0] - z[..., 2]) < 26) & (z[..., 2] < z[..., 0] + 8)); a[850:, :860] *= 1 - cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((5, 5))), np.ones((9, 9))), (0, 0), 2)[..., None]      # a piece of deck the net took for his shoulder
    f <= 46 and a[960:, :520].__imul__(1 - cv2.dilate(np.float32((q[960:, :520, 2] > q[960:, :520, 0] + 14) & (q[960:, :520, 2] > 60)), np.ones((13, 13)))[..., None]); return np.dstack([q[..., :3] * a, a])
@functools.lru_cache(1)
def _track():
    """middle of his head (half source pixels) in every frame of the take, calmed inside each piece; the lens follows part of the way"""
    h = np.load(LF + '/head.npz')['h'][:, 0] / 2; o = np.zeros(len(h))
    for a, b in SEG:
        q = np.pad(h[a:b], 60, 'edge'); w = np.hanning(33); q = np.convolve(q, w / w.sum(), 'same')[60:-60]; m = np.median(h[a:b]); o[a:b] = q if a == 255 else m + .55 * (q - m)
    return o
@functools.lru_cache(1)
def _face(): return np.load(LF + '/face.npz')['p'] / 2
@functools.lru_cache(1)
def _top(): return np.load(LF + '/head.npz')['h'][:, 1] / 2
def him(I, f, h):
    H, W = I.shape[:2]; k = W / 1080; s, x, c, foot = h; c = min(_track()[f], 1920 - (1084 - x) / s) if c is None else c; s = s * k; P = _him(f, W); P = cv2.GaussianBlur(P, (0, 0), max(.01, .40 / s)) if s < .75 else P; A = np.float32([[s, 0, x * k - c * s], [0, s, foot * k - 1080 * s + .5]]); P = cv2.warpAffine(P, A, (W, H), flags=cv2.INTER_LINEAR if s < .75 else cv2.INTER_CUBIC); a = P[..., 3:].clip(0, 1); return P[..., :3].clip(0, 255) + I * (1 - a)
ZOOM = [(A_, S2, .02), (S2, D_, .03), (S5, F1, .02), (F1, F1b, .015), (F1b, G1, .045), (G2, G3, .02), (G4, I1, .02), (I2, J_, .02), (J_, NF, .012)]
def room(n, W, H):
    v0, T, L, sh, soft, h = scene(n); m = min(n, TURN + 8) if G4 <= n < I1 else n; z = next(push(m, a, b, k) for a, b, k in ZOOM if a <= n < b);      # after the big turn even the lens and the hand of the pen stand still
    v = R.View(v0.q * z, v0.x, 700 + (v0.h - 700) * z); fast = max([q.get('v', 0) for q in T] + [0]) > .7; I = R.back(v, (W, H), L, sh); O = 0
    subs = range(6) if fast else (0,)
    me = [dict(kind='him', x=-.10, y=2.1)] if h else []
    for j in subs:
        if fast: T = scene(n + j / 22. if F1 <= n < J_ else n, j)[1]
        O = O + R.pen(I * (1 - R.warp(R.shade(T + me), v, (W, H)))[..., None], v, T, m, L, sh)
    O = R.front(O / len(subs), v); O = cv2.GaussianBlur(O, (0, 0), soft * W / 1080) if soft > .3 else O; return R.ledge(him(O, SRC[n], h), 1488. if F1 <= n < F1b else 1498.) if h else O
# ---------------------------------------------------------------- words
WALL, WALL2, WALL7, ROOF, ROOFD, ROOF1, ROOFA, ROOFY = 572, 650, 622, 590, 500, 372, 450, 312
CAPS = [(A_, at(88) - 1, [('Expect to fire', A_)], WALL), (at(88), at(155) - 2, [('and expect people to resign.', 0)], WALL2), (at(155) - 1, at(256), [('In fact,', 0)], WALL2), (at(257), D_ - 3, [("if it doesn't happen,", 0)], WALL2), (D_, S5, [("you're not doing", -9), ('a good enough job.', at(301))], ROOFD),
        (S5, at(381), [('People should be scrambling', 0)], WALL7), (at(381), F1 - 6, [('when you take over a company.', 0)], WALL7),
        (F1, at(505), [('Now, the conventional wisdom,', 0)], WALL), (at(505), F2, [('which I do believe in, right?', 0)], WALL7), (at(581), F3 - 2, [('You want a smooth transition.', 0)], WALL7), (F3, G1 - 1, [('You want to transition', 0), ("so that people don't even notice.", at(672))], WALL7),
        (at(746), G2 - 2, [('But I feel like', 0), ('the longer you prolong,', at(764))], ROOF), (G2, G3, [('the longer you delay', 0), ('the inevitable,', at(847))], WALL), (G3, at(890), [('a.k.a.', 0)], ROOFA), (at(903), G4 - 1, [('yo.', 0)], ROOFY), (G4, at(966), [('Good news or bad news.', 0)], WALL7), (TURN, I1 - 1, [("I'm your new boss.", 0)], WALL7),
        (I1 + 1, at(1063), [('Because you can tell a team,', 0)], ROOF), (at(1063), I2, [('Because you can tell a team,', -9)], ROOF1), (I2, at(1162), [("hey, you're going to get", 0), ('a new owner, new management,', at(1132))], WALL), (at(1162), J_ + 3, [('blah, blah, blah.', 0)], WALL), (J_ + 3, NF, [("Half of them don't care,", 0), ('half of them freak out.', at(1230))], WALL)]
def captions(O, n):
    """one or two lines; the second waits until he says it and the first stays, so both can be read"""
    H, W = O.shape[:2]; k = W / 1080
    for a, b, L, y in CAPS:
        if not a <= n < b: continue
        z = min([66. if L[0][0] == 'yo.' else 46.] + [46. * 850 / Y.width(l, 'caption', 46., 1.2) for l, _ in L]); X = np.zeros((1920, 1080), np.float32)
        for i, (l, t) in enumerate(L):
            q = 1. if a == 0 or t < 0 else min(1., max(0., (n - max(a, t) + 1) / 3))
            if q: m, y0, x0 = Y.mask(l, 'caption', z, 540, y - 64 * (len(L) - 1 - i), 1.2); y0, x0 = int(y0), int(x0); v = X[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]; np.maximum(v, m[:, :1080 - x0] * q, out=v)
        X = cv2.resize(X, (W, H), interpolation=cv2.INTER_AREA) if W != 1080 else X; g = cv2.GaussianBlur(X, (0, 0), 16 * k); g2 = cv2.GaussianBlur(X, (0, 0), 3.5 * k); O = O * (1 - (.55 * np.clip(g * 2.0, 0, 1) + .35 * np.clip(g2 * 1.4, 0, 1)).clip(0, .8))[..., None]; O = O * (1 - X[..., None]) + X[..., None] * np.float32((236, 246, 250))
    return O
def frame(n, W=1080, text=True):
    H = W * 16 // 9; O = close(n, W, H) if any(a <= n < b for a, b, *_ in CLOSE.values()) else room(n, W, H); O = captions(O, n) if text else O; return (O.clip(0, 255) + np.random.default_rng(n).random(O.shape, np.float32) - .5).round().clip(0, 255).astype(np.uint8)
# ---------------------------------------------------------------- sound: his voice and the roof, nothing else
def voice(path):
    w = wave.open(LF + '/final.wav'); sr = w.getframerate(); ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); w.close(); y = np.zeros((round(NF / F * sr), ch), np.float32); r = round(.014 * sr)
    for i, ((a, b), s) in enumerate(zip(SEG, S0)):
        i0, i1, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); lo = 0 if i == 0 else r // 2; hi = 0 if i == len(SEG) - 1 else r // 2; p = x[i0 - lo:i1 + hi].copy(); u = np.sin(np.linspace(0, pi / 2, r))[:, None]
        if lo: p[:r] *= u
        else: p[:r // 4] *= np.linspace(0, 1, r // 4)[:, None]
        if hi: p[-r:] *= u[::-1]
        else: e = round((1254.9 - a) / F * sr); p[e - r:e] *= u[::-1]; q = x[round(1091.5 / F * sr):][:len(p) - e + r].copy(); q[:r] *= u; p[e:] = 0; p[e - r:] += q; p[-r // 4:] *= np.linspace(1, 0, r // 4)[:, None]      # he talks on: his last word ends, five frames of the quiet roof follow
        if a == 1030: m = round(2.2 / F * sr) + lo; t = x[round(1092 / F * sr):][:m + r].copy(); p[:m] = 0; p[m:m + r] *= u; t[:r] *= u; t[-r:] *= u[::-1]; p[:m + r] += t      # the last breath of the word before hangs over the cut: the quiet roof instead
        y[k - lo:k - lo + len(p)] += p[:len(y) - (k - lo)]
    w = wave.open(path, 'wb'); w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); w.close()
MAP = [(0, 'ten chairs bolt from the table round him (absurd picture)'), (S2, 'he is gone, chairs race past, one stays (cut, acting)'), (S2 + 26, 'it looks at us'), (RESIGN, 'it goes too'), (BACK, 'it looks round the corner again (joke)'), (D_, 'his face, close (size)'), (S5, 'chairs collide (verb)'), (CO - 14, 'they scatter, one falls, its star spins on (after-image)'), (F1, 'the same chairs, tidy at a table (reversal), him'), (F1b, 'the table alone, closer (size; he bends down, his chin leaves the filmed picture)'), (F2 + 6, 'all ten glide one seat on, silently'), (HEAD, 'an eleventh slides in at the head, nobody turns (quiet joke)'), (F3 + 48, 'only the light of the slats moves (rest)'), (G1, 'his face, close (size)'), (at(764), 'words: the longer you prolong'), (G2, 'him, table out of focus (depth)'), (SINK, 'the light leaves the deck (light)'), (G3, 'closer (size)'), (at(903), 'closer still on yo (size)'), (G4, 'the table alone, it comes into focus (focus)'), (TURN, 'ALL TEN TURN (BIG), then 1.2 s still'), (I1, 'his face (size)'), (at(1063), 'closer (size)'), (I2, 'wide: they still stare'), (at(1135), 'words: a new owner; the light comes back'), (BLAH, 'the backs sink: blah, blah, blah'), (J_, 'cut in his words'), (CARE, 'five turn their backs'), (FREAK, 'five bolt = first frame')]
if __name__ == '__main__':
    m = sys.argv[1]; W = int(os.environ.get('SIZE', 1080)); PD = os.environ.get('PARTS', LF + '/part')
    if m == 'voice': voice(sys.argv[2]); print(NF, 'frames', round(NF / F, 2), 's')
    elif m == 'words': print(NF, S0); print(dict(S2=S2, D=D_, S5=S5, F1=F1, F2=F2, F3=F3, G1=G1, G2=G2, G3=G3, G4=G4, I1=I1, I2=I2, J=J_, TURN=TURN)); print(' '.join(f'{a}:{t}' for a, b, t in words()))
    elif m == 'still':
        I = [cv2.putText(frame(int(n), W), n, (8, 40), 0, 1, (0, 255, 255), 2) if W < 1080 else frame(int(n), W) for n in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack(I), [cv2.IMWRITE_JPEG_QUALITY, 94])
    elif m == 'strip':
        a, b, c, k = map(int, sys.argv[3:7]); W = int(os.environ.get('SIZE', 270)); I = [cv2.putText(frame(int(n), W), str(int(n)), (4, 18), 0, .55, (0, 255, 255), 2) for n in np.linspace(a, b, c).round()]; I += [I[0] * 0] * (-len(I) % k); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[i:i + k]) for i in range(0, len(I), k)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
    elif m == 'part':
        w, k = map(int, sys.argv[2].split('/')); os.makedirs(PD, exist_ok=True)
        for a in range(0, NF, 24)[w::k]:
            o = f'{PD}/{a:05d}.mp4'
            if os.path.exists(o): continue
            p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{W * 16 // 9}', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15' if W >= 1080 else '20', '-bf', '0', '-g', '24', '-threads', '1', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '24000', o + '.t.mp4'], stdin=sp.PIPE)
            for n in range(a, min(NF, a + 24)): p.stdin.write(frame(n, W).tobytes())
            p.stdin.close(); assert p.wait() == 0; os.replace(o + '.t.mp4', o); print(a, flush=True)
    elif m == 'join':
        out = sys.argv[2]; l = PD + '/l.txt'; P = sorted(f for f in os.listdir(PD) if f.endswith('.mp4') and '.t.' not in f); assert len(P) == len(range(0, NF, 24)), len(P); open(l, 'w').write(''.join(f"file '{PD}/{f}'\n" for f in P)); v = PD + '/v.wav'; voice(v)
        r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
        sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', v, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.87:attack=2:release=60:level=0', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], check=True); print(out, 'voice was', I)
    elif m == 'read':                                                        # seconds a word stays readable
        for a, b, L, y in CAPS: w = [(l, (b - max(a, t)) / F / len(l.split())) for l, t in L]; print(f'{a:4d}-{b:4d} {(b - a) / F / sum(len(l.split()) for l, _ in L):.2f} s a word |', ' / '.join(f'{l} ({v:.2f})' for l, v in w))
    elif m == 'map':
        for a, t in MAP: print(f'{a:4d} {a / F:5.2f}  {t}')
        x = [a for a, _ in MAP] + [NF]; print('longest gaps', sorted(((b - a) / F, a) for a, b in zip(x, x[1:]))[-5:][::-1])
