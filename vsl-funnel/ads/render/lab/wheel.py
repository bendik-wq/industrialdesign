"""THE YEAR WHEEL: a zoetrope of twenty flat pictures that carries live speech. How-to: wheel.md
The pictures sit on an endless strip, picture j shows frame j of the cut, and the drum stands at phi(n): the panel that faces the lens in frame n shows frame phi(n). One panel a frame -> he speaks in sync, upright, never altered, and the wheel looks as if it stood still.
    W = Wheel(get, phi, ...)     get(j) -> picture (h, w, 3) uint8 BGR of the panel for cut frame j, upright; phi = positions, one a frame (and one more for the shutter)
    W.frame(n) -> picture        W.strobe() -> speeds between .15 and .85 without a fully open shutter
    python3 wheel.py test OUTDIR SRC.mp4 h|v              three seconds at full speed, creep, smear, standstill (540 x 960)
    python3 wheel.py flicker FILE.mp4                   general flashes: relative light of 8 x 8 fields, swings over a tenth, how many a second"""
import math, os, subprocess as sp, sys
import cv2, numpy as np
cv2.setNumThreads(1); N = 20; STEP = 2 * math.pi / N
def speeds(keys):
    """[(frame, speed)] -> phi, straight between the keys"""
    f = np.arange(keys[-1][0] + 1); v = np.interp(f, *zip(*keys)); return np.concatenate([[0.], np.cumsum(v)]), v
class Wheel:
    def __init__(s, get, phi, size=(540, 960), panel=(410, 330), axis='h', dist=4.2, gap=5, seed=4, tilt=0., mid=.5, shutter=None):
        """size of the picture; panel = width, height of the front panel in it; axis 'h' lies level (panels run from below to above), 'v' stands; dist = lens to front panel, in panels; mid = height of the front panel in the picture; shutter(speed) = smear in panels (default: smear())"""
        s.get, s.phi, s.W, s.H, s.pw, s.ph, s.ax, s.gap = get, np.asarray(phi, float), *size, *panel, axis, gap; s.L = panel[1] if axis == 'h' else panel[0]; s.C = panel[0] if axis == 'h' else panel[1]; s.R = s.L / (2 * math.tan(STEP / 2)); s.D = dist * s.L; s.mid = mid; s.tex = {}; s.map = {}; s.v = np.diff(s.phi)
        s.sh = shutter or smear
        r = np.random.default_rng(seed); s.rim = round(.085 * s.C); n = 64; g = cv2.GaussianBlur(r.standard_normal((n * N, 40)).astype(np.float32), (1, 0), 2.2) if False else cv2.resize(r.standard_normal((N * 5, 40)).astype(np.float32), (40, n * N), interpolation=cv2.INTER_CUBIC); s.wood = np.clip(.5 + .13 * g + .05 * r.standard_normal((n * N, 40)).astype(np.float32), .1, 1); s.fib = cv2.GaussianBlur(r.standard_normal((256, 256)).astype(np.float32), (0, 0), .8)
        y, x = np.mgrid[0:s.H, 0:s.W].astype(np.float32); s.u = (x - s.W / 2 + .5) if axis == 'h' else (y - s.H * mid + .5); s.w = (y - s.H * mid + .5) if axis == 'h' else (x - s.W / 2 + .5)      # u across the panel, w along the turning
    def strip(s, j):
        """panel j with its neighbour gaps: linear light, L x (C + rims), wood left and right, two brass-free clips; the wood knows its panel number, the picture its frame"""
        if j in s.tex: return s.tex[j]
        a = s.get(j); a = cv2.resize(a, (s.pw, s.ph), interpolation=cv2.INTER_AREA) if a.shape[:2] != (s.ph, s.pw) else a; a = (a.astype(np.float32) / 255) ** 2.2; a = a if s.ax == 'h' else a.transpose(1, 0, 2); L, C, m = s.L, s.C, s.rim; o = np.zeros((L, C + 2 * m, 3), np.float32); k = j % N; q = cv2.resize(s.wood[k * 64:(k + 1) * 64], (m, L), interpolation=cv2.INTER_LINEAR)
        wd = q[..., None] * np.float32((.060, .098, .150)); o[:, :m] = wd; o[:, -m:] = wd[:, ::-1]; e = np.minimum(np.arange(L), np.arange(L)[::-1]).astype(np.float32); inn = np.clip(e - s.gap / 2 + .5, 0, 1)[:, None, None]; edge = 1 - .30 * np.exp(-np.maximum(e - s.gap / 2, 0) / 1.2)[:, None, None]
        o[:, m:-m] = a * inn * edge; seam = 1 - .5 * np.exp(-((e / 1.3) ** 2))[:, None, None]; o[:, :m] *= seam; o[:, -m:] *= seam; d = np.arange(m, dtype=np.float32); sh = (.35 + .65 * np.clip((m - d) / (m * .30), 0, 1))[None, :, None]; o[:, :m] *= sh; o[:, -m:] *= sh[:, ::-1]
        for c in (m * .5, C + 1.5 * m): cv2.circle(o, (int(c), L // 2), max(1, m // 9), (.16, .165, .17), -1, cv2.LINE_AA)
        s.tex[j] = o; [s.tex.pop(i) for i in list(s.tex) if i < j - 24]; return o
    def geo(s, f):
        """for drum phase f (0..1 of a panel): strip coordinate along (panels, 0 = the one nearest the front) and across for every picture point, and the light"""
        if f in s.map: return s.map[f]
        w = s.w.astype(np.float64); F = s.D; Z = s.D + s.R; Rc = s.R / math.cos(STEP / 2); t = w / F; A = 1 + t * t; disc = Z * Z - A * (Z * Z - Rc * Rc); hit = disc > 0; z = (Z - np.sqrt(np.maximum(disc, 0))) / A; th = np.arctan2(t * z, Z - z); j = np.round(th / STEP + f); al = (j - f) * STEP
        den = np.sin(al) * t - np.cos(al); den = np.where(np.abs(den) < 1e-6, -1e-6, den); z = (s.R - Z * np.cos(al)) / den; lo = (t * z * np.cos(al) - (Z - z) * np.sin(al)) / s.L; lo = np.clip(lo, -.5, .5)                       # point on the flat panel
        x = s.u * z / F; light = lambda a: np.maximum(np.cos(a), 0) ** 1.4 * (.20 + .80 * np.exp(-((a + (.06 if s.ax == 'h' else 0)) / .38) ** 2)); li = light(al); ok = hit & (np.abs(al) < 1.45) & (np.abs(x) < s.C / 2 + s.rim); r = ((j + lo).astype(np.float32), (x + s.C / 2 + s.rim - .5).astype(np.float32), (li * ok).astype(np.float32), ok, (light(th) * ok).astype(np.float32))
        if len(s.map) > 3: s.map.clear()
        s.map[f] = r; return r
    def frame(s, n):
        a = s.phi[n]; k = s.sh(s.v[n]); c = a + s.v[n] / 2 * min(1., k / max(s.v[n], 1e-6)); b = round(c); f = float(c - b); al, x, li, ok, ls = s.geo(round(f, 5)); q = min(1., k * 1.6) if s.v[n] < .93 else 0.; li = li * (1 - q) + ls * q; lo, hi = math.floor(al[ok].min() - k / 2 - .51), math.ceil(al[ok].max() + k / 2 + .51); S = np.concatenate([s.strip(b + j) for j in range(lo, hi + 1)])      # -f: the drum stands f behind panel b
        y = (al - lo + .5) * s.L - .5; m = k * s.L
        if m > 1:                                                # the open shutter: an even smear along the way the drum really goes in this frame
            q = np.cumsum(np.pad(S, ((1, 0), (0, 0), (0, 0))), 0, dtype=np.float64); p = np.arange(len(S)) + .5; u, d = np.clip(p - m / 2, 0, len(S)), np.clip(p + m / 2, 0, len(S)); g = lambda v: (lambda i, r: q[i] * (1 - r) + q[np.minimum(i + 1, len(S))] * r)(v.astype(int), (v - v.astype(int))[:, None, None]); S = ((g(d) - g(u)) / (d - u)[:, None, None]).astype(np.float32)
        o = cv2.remap(S, x, y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) * li[..., None]; return s.back(o, ok)
    def back(s, o, ok):
        """the dark it stands in: a breath of cold light behind the drum, vignette, grain"""
        if not hasattr(s, 'bg'):
            yy, xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32); g = np.exp(-(((xx - s.W / 2) / (.62 * s.W)) ** 2 + ((yy - s.H * s.mid) / (.55 * s.H)) ** 2)); s.bg = g[..., None] * np.float32((.0062, .0050, .0042)); s.vg = (1 - .30 * np.clip(np.hypot((xx / s.W - .5) * 1.3, (yy / s.H - s.mid) * 1.7) - .35, 0, 1))[..., None]
        o = np.where(ok[..., None], o, s.bg) * s.vg; return (np.clip(o, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
def read(p, a=0, n=None):
    w, h = map(int, sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')); q = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-vf', f'select=gte(n\\,{a})', *(['-frames:v', str(n)] if n else []), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; return np.frombuffer(q, np.uint8).reshape(-1, h, w, 3)
def test(out, src, axis='h'):
    """three seconds at full speed, a second of creep, the smear, the last slow panels, standstill"""
    os.makedirs(out, exist_ok=True); K = [(0, 1.), (72, 1.), (73, .97), (92, .97), (93, .94), (112, .94), (122, .08), (150, .04), (166, 0.), (190, 0.)]; phi, v = speeds(K); phi = phi + 4; V = read(src); print(len(V), 'pictures, drum turns', round(phi[-1] / N, 1), 'times')
    try: import grade; g = lambda a, j: (grade.grade(a.astype(np.float32) / 255 * np.float32((.80, .80, .80)), j, scene_='office') * 255).clip(0, 255).astype(np.uint8)
    except Exception as e: print('no grade:', e); g = lambda a, j: a
    P = (400, 306) if axis == 'h' else (310, 380); q = lambda j: V[min(max(j, 0), len(V) - 1)]; get = lambda j: g(cv2.resize(q(j)[20:840] if axis == 'h' else q(j)[:, 184:889], P, interpolation=cv2.INTER_AREA), j); P = (400, 306) if axis == 'h' else (310, 380); W = Wheel(lambda j: get(j), phi, axis=axis, panel=P, dist=3.4 if axis == 'h' else 3.2); bad = shutter_check(v, W.sh); print('frames between .15 and .85 without an open shutter:', bad); import time; t = time.time()
    p = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '540x960', '-r', '24000/1001', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-threads', '1', f'{out}/wheel_{axis}.mp4'], stdin=sp.PIPE); S = []
    for n in range(len(v)):
        o = W.frame(n); p.stdin.write(o.tobytes())
        if n in (0, 40, 85, 105, 114, 117, 120, 124, 135, 150, 185): S.append(cv2.putText(o.copy(), f'{n}  {v[n]:.2f}', (8, 22), 0, .6, (90, 255, 90), 1, cv2.LINE_AA)); n in (0, 117, 185) and cv2.imwrite(f'{out}/wheel_{axis}_{n:03d}.png', o)
    p.stdin.close(); p.wait(); print('%.2f s a frame' % ((time.time() - t) / len(v))); cv2.imwrite(f'{out}/wheel_{axis}_strip.jpg', np.vstack([np.hstack((S + [S[0] * 0] * 12)[i:i + 6]) for i in (0, 6)]))
def smear(v):
    """how far the open shutter smears at drum speed v, in panels. At flash speed only the slow creep that the eye sees (half of it); between .2 and .9 a whole panel: then every light and dark of a panel runs into one even streak and nothing can flicker; below that the true way of the frame"""
    q = np.clip((.935 - v) / .05, 0, 1) * np.clip((v - .11) / .09, 0, 1); q = q * q * (3 - 2 * q); return float(q + (1 - q) * (.5 * abs(1 - v) if v > .5 else v))
def shutter_check(v, sh): return [i for i, q in enumerate(v) if .2 < q < .88 and sh(q) < .98]
def flicker(p):
    """light of 8 x 8 fields a frame, relative (0..1). A flash = two opposite swings of a tenth or more where the darker one is under .8; danger over three a second on a quarter of the picture"""
    w, h = 32, 56; q = sp.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', p, '-vf', f'scale={w}:{h}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout; a = (np.frombuffer(q, np.uint8).reshape(-1, h, w).astype(np.float32) / 255) ** 2.2; n = len(a); T = np.zeros((h, w, n), bool)
    for y in range(h):
        for x in range(w):
            v = a[:, y, x]; e = v[0]; d = 0
            for i in range(1, n):                              # swings: from turning point to turning point
                if d >= 0 and v[i] > e or d <= 0 and v[i] < e: e = v[i]; d = d or (1 if v[i] > v[0] else -1)
                elif abs(v[i] - e) >= .10 and min(v[i], e) < .8: T[y, x, i] = True; d = 1 if v[i] > e else -1; e = v[i]
    c = np.cumsum(T, 2); s = c - np.pad(c, ((0, 0), (0, 0), (24, 0)))[:, :, :n]; area = (s > 6).mean((0, 1)); mean = a.mean((1, 2)); return area, mean, np.abs(np.diff(a, axis=0)).mean((1, 2))
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv[1] == 'test' and test(*sys.argv[2:])
    if sys.argv[1] == 'flicker':
        ar, me, di = flicker(sys.argv[2]); print('most of the picture with more than three flashes in a second: %.1f %% (danger from 25 %%) at frame %d' % (100 * ar.max(), ar.argmax())); print('mean light, every 6th frame', ' '.join('%.3f' % v for v in me[::6])); print('change from frame to frame, every 6th', ' '.join('%.3f' % v for v in di[::6]))
