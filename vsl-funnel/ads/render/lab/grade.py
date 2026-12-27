"""One film grade for the whole reel. How-to and numbers: grade.md
    import grade; O = grade.grade(O, n)                 # O = display BGR float 0..1, any size with 9:16; n = frame; before the captions, instead of the grain of studio.finish
    python3 grade.py IN.png OUT.png FRAME [LOOK]        # one picture
Order, as light meets film: lens falloff -> halation in the stock -> the print (a colour cube per scene) -> grain. Everything that depends only on the colour of a pixel lives in the cube, so it can be as careful as it likes and costs nothing."""
import functools, sys
import cv2, numpy as np
LOOK = 'recommended'
# ---------------------------------------------------------------- scenes: first frame, name, frames of cross-over from the scene before (0 = with the cut)
SCENES = [(0, 'paper', 0), (36, 'accused', 0), (68, 'office', 0), (135, 'steel', 0), (182, 'office', 0), (279, 'alone', 8), (297, 'paper', 0), (342, 'table', 0), (381, 'office', 0), (395, 'city', 0), (476, 'paper', 0), (519, 'office', 0), (527, 'wait', 14), (545, 'warm', 0), (561, 'proof', 0), (638, 'paper', 0), (661, 'office', 0), (684, 'shop', 0), (733, 'office', 0), (755, 'paper', 0)]
# what a scene may change. ev = printer light in stops, con = contrast round grey, cool = tint of the darkest tones to midnight, red = tint to oxblood, sat = colour, warm = hue care of the wood (0..1), fall = lens falloff, hal = halation, him = 1 where he is in the picture: care of the skin (off on paper: a pale red stamp has the colour of skin)
BASE = dict(ev=0., con=1., cool=1., red=0., sat=1., warm=1., fall=1., hal=1., him=1., grain=1.)
SCENE = dict(office=dict(), accused=dict(cool=0., red=1., sat=1.04, con=1.05, hal=.5), alone=dict(sat=.94, con=1.05), city=dict(cool=1.2, sat=1.05), wait=dict(sat=.92, cool=1.5, con=.45, fall=.6, grain=1.15), warm=dict(ev=.16, con=.82, cool=.35, sat=1.04, fall=.6), proof=dict(ev=.04, con=.86, cool=.45, sat=1.03, fall=.7), paper=dict(cool=.5, sat=1., con=.95, hal=.6, fall=.8, him=0.), table=dict(cool=1.2, him=0.), steel=dict(him=0., cool=1.1, sat=.92), shop=dict(him=0., sat=.92))
# the three strengths. curve = how much print contrast, dens = colour gets darker as it gets richer, sep = warm against cold, skin = how far skin is gathered on one hue
LOOKS = dict(
    restrained=dict(curve=.45, dens=.45, sat=1.00, sep=.5, skin=.2, tint=.5, fall=.14, hal=.55, grain=.75),
    recommended=dict(curve=.80, dens=.85, sat=1.05, sep=1., skin=.25, tint=1., fall=.26, hal=1., grain=.85),
    strong=dict(curve=1.25, dens=1.35, sat=1.12, sep=1.5, skin=.35, tint=1.6, fall=.42, hal=1.7, grain=1.5))
def scene(n):
    """-> the numbers at frame n (between two scenes: a mix)"""
    i = max(k for k, s in enumerate(SCENES) if n >= s[0]); a, name, w = SCENES[i]; p = {**BASE, **SCENE[name]}
    if w and n < a + w: u = (n - a + 1) / (w + 1); u = u * u * (3 - 2 * u); q = {**BASE, **SCENE[SCENES[i - 1][1]]}; p = {k: q[k] * (1 - u) + p[k] * u for k in p}
    return p
# ---------------------------------------------------------------- the print: a cube, display in -> display out (kept as the difference, so that the table lookup is exact enough for dark ramps)
N = 65
M1 = np.float64([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.float64([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def lin(x): return np.where(x <= .04045, x / 12.92, ((np.maximum(x, 0) + .055) / 1.055) ** 2.4)
def enc(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-12) ** (1 / 2.4) - .055)
def oklab(rgb): v = np.cbrt(np.maximum(rgb, 0) @ M1.T) @ M2.T; return v[..., 0], np.hypot(v[..., 1], v[..., 2]), np.degrees(np.arctan2(v[..., 2], v[..., 1])) % 360
def unlab(L, C, h): t = np.radians(h); return (np.stack([L, C * np.cos(t), C * np.sin(t)], -1) @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T
def sm(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def near(h, c, w): d = np.abs((h - c + 180) % 360 - 180); return np.exp(-(d / w) ** 2)
SKIN = 40.0        # the one hue (OKLab degrees) his skin is gathered on
def curve(L, k):
    """print film on lightness 0..1: a toe that goes down to real black but keeps every step in it, a middle that deepens the shaded side of a face and opens the lit one, a long soft shoulder"""
    x = np.maximum(L, 0); t = x * (1 - .16 * k * np.exp(-(x / .27) ** 1.6)); t = t + k * (.020 * np.exp(-((t - .77) / .11) ** 2) - .012 * np.exp(-((t - .50) / .13) ** 2))
    a = .86; b = 1.045 - .025 * k; e = np.maximum(t - a, 0); return np.where(t > a, a + (b - a) * (1 - np.exp(-e / (b - a))), t)
def print_(rgb, p, g):
    """linear light -> linear light of the print. rgb: 0..1, p = scene, g = look"""
    x = rgb * 2 ** p['ev']; L, C, h = oklab(x); L0, C0, h0 = L, C, h; s = C / np.maximum(L, .02); k = g['curve'] * p['con']; sep = g['sep'] * p['warm']
    red, wood, yel, grn, blu = near(h, 25, 16), near(h, 58, 20), near(h, 88, 20), near(h, 150, 34), near(h, 258, 42); col = sm(s, .02, .10)      # which family; col = 0 for greys, whose hue means nothing
    # his skin: between red and orange, half as rich as the wood. Its hues are gathered, its strength is evened. The lips are richer and redder: they go part of the way, or they would look painted
    lip = .075 * (1 - sm(h, 36, 50)); hh = np.where(h > 200, h - 360, h); isk = p['him'] * sm(hh, 2, 36) * (1 - sm(h, 57, 66)) * sm(s, .05, .09) * (1 - sm(s, .165 + lip, .215 + lip * 1.4)) * sm(L, .16, .30); h = h + isk * g['skin'] * .45 * (SKIN - h); C = C * (1 - isk * (.06 * g['skin'] + .05 * k * sm(s, .09, .16)))
    free = 1 - isk; dark = 1 - sm(L, .45, .75)
    # warm: wood away from orange, towards burnt brown; yellow lamps lose their gold and go ivory. cold: glass and city deeper, towards midnight; his black shirt stays black
    ww = free * col * wood * sm(s, .10, .20); wy = free * col * yel; wb = free * blu * sm(s, .05, .13)
    h = h - sep * dark * (7 * ww + 8 * wy) + sep * 1.5 * wb; C = C * (1 - np.minimum(sep * (.24 * ww + .30 * wy), .55)) * (1 + sep * .13 * wb); L = L * (1 + sep * .035 * ww * sm(L, .28, .42) * dark)      # the pool of the lamp on the wood opens a little
    # colour cannot grow without end: above .24 it bends, so that the reds keep their drawing. Above that, scene and look
    r_ = C / np.maximum(L, .02); word = red * sm(r_, .25, .33) * sm(L, .47, .56); C = C * ((g['sat'] * (1 - isk) + isk) * p['sat'] * (1 - grn) + .97 * grn) * np.where(r_ > .24, (.24 + (r_ - .24) * (.62 + .19 * word)) / np.maximum(r_, 1e-6), 1) * (1 - .5 * sm(L, .84, 1.) * (1 - np.clip(red + grn, 0, 1)))      # what is nearly white goes to white: paper stays paper
    # density: a richer colour lets less light through. Not on skin, half on the greens (they have to be read), hardly on a word of red light (word): it has to be the strongest thing in its picture while the lit wood round it sinks to oxblood
    s = C / np.maximum(L, .02); d = g['dens'] * np.clip(s - .10, 0, .5) * (1 - .55 * grn) * (1 - .80 * word) * (free + .15 * isk); L = L * np.exp(-.62 * d); C = C * np.exp(-.25 * d)
    L2 = curve(L, k); C = C * np.clip(L2 / np.maximum(L, 1e-4), .5, 1.15)
    iv = sm(L0, .80, .88) * (1 - sm(C0 / np.maximum(L0, .02), .035, .06)); L2 = L2 * (1 - iv) + L0 * iv; C = C * (1 - iv) + C0 * iv; h = h * (1 - iv) + h0 * iv        # ivory letters and lit paper pass as they are
    y = unlab(L2, C, h)
    # tint of the blacks: colour, not light. It lives between .1 and 4 per cent and is gone in the true black
    Y = y @ np.float64((.2126, .7152, .0722)); t = g['tint'] * np.exp(-(np.maximum(Y, 0) / .022) ** 1.1) * (1 - .75 * sm(s, .06, .20)); cold = np.float64((-.10, .003, .18)) * p['cool'] * t[..., None]; ox = np.float64((.34, -.10, -.06)) * p['red'] * t[..., None]; y = y * (1 + cold + ox)
    # into the gamut without a hard edge: pull towards grey just as far as needed
    Y = np.clip(y @ np.float64((.2126, .7152, .0722)), 0, 1)[..., None]; dn = np.where(y < 0, Y / np.maximum(Y - y, 1e-9), 1).min(-1, keepdims=True); up = np.where(y > 1, (1 - Y) / np.maximum(y - Y, 1e-9), 1).min(-1, keepdims=True); return Y + (y - Y) * np.minimum(dn, up)
@functools.lru_cache(24)
def _cube(p, g):
    a = np.linspace(0, 1, N); r, gg, b = np.meshgrid(a, a, a, indexing='ij'); x = np.stack([r, gg, b], -1); y = enc(print_(lin(x), dict(p), dict(g))); d = (y - x)[..., ::-1]
    return d.transpose(1, 2, 0, 3).reshape(N, N * N, 3).astype(np.float32).copy()                                       # row = g, column = b * N + r
def cube(p, look): return _cube(tuple(sorted((k, round(v, 3)) for k, v in p.items() if k in ('ev', 'con', 'cool', 'red', 'sat', 'warm', 'him'))), tuple(sorted(LOOKS[look].items())))
def apply(O, T):
    """display BGR through the cube, in strips that fit the cache"""
    out = np.empty_like(O); n = 128
    for y in range(0, len(O), n):
        o = np.clip(O[y:y + n], 0, 1); b, g, r = cv2.split(o); b = b * (N - 1); i = np.minimum(np.floor(b), N - 2); f = b - i; u = i * N + r * (N - 1); v = g * (N - 1); A = cv2.remap(T, u, v, cv2.INTER_LINEAR); B = cv2.remap(T, u + N, v, cv2.INTER_LINEAR); f = cv2.merge([f, f, f]); out[y:y + n] = o + A + (B - A) * f
    return out
# ---------------------------------------------------------------- lens and stock
def _axes(H, W): return ((np.arange(H, dtype=np.float32) + .5) / H * 1920)[:, None], ((np.arange(W, dtype=np.float32) + .5) / W * 1080)[None]
@functools.lru_cache(8)
def _fall(H, W, a): y, x = _axes(H, W); r = np.hypot((x - 540) / 1100, (y - 860) / 1100); return np.repeat((1 / (1 + a * 3.5 * np.maximum(r - .42, 0) ** 2)).astype(np.float32)[..., None], 3, 2)
def halo(o, k):
    """light that went through the picture, came back from the base and hit the red layer first: a fine red-orange ring in the dark round small bright things. Large things (face, paper) are left out by comparing with the wide surround, hands by the colour of skin (red over green over blue in even steps; lamps lose blue faster, windows are paler) and by its neighbourhood; the light itself does not turn redder"""
    H, W = o.shape[:2]; q = cv2.resize(o, (540, 960), interpolation=cv2.INTER_AREA); l = q.max(2); w = cv2.GaussianBlur(l, (0, 0), 34); v = np.sqrt(q) + 1e-3; gr, bg = v[..., 1] / v[..., 2], v[..., 0] / v[..., 1]; ns = np.maximum(sm(gr, .81, .87), 1 - sm(bg, .74, .79)); nb = cv2.GaussianBlur((np.clip((l - .02) / .05, 0, 1) * (1 - ns)).astype(np.float32), (0, 0), 9); m = (ns * np.clip(1 - 4 * nb, 0, 1)).astype(np.float32) * np.clip((l / (w + .02) - 2.1) / 1.8, 0, 1) * np.clip((l - .10) / .22, 0, 1); s = q * m[..., None]
    a = cv2.GaussianBlur(s, (0, 0), 2.2); b = cv2.GaussianBlur(s, (0, 0), 6.5); c = cv2.GaussianBlur(s, (0, 0), 17); h = a * np.float32((.010, .030, .085)) + b * np.float32((.008, .030, .110)) + c * np.float32((.018, .036, .080)); h *= k * np.clip(1 - l / .40, 0, 1)[..., None]
    if h.max() < 1e-4: return None
    return cv2.resize(h, (W, H), interpolation=cv2.INTER_CUBIC)
_G = {}
def _grain(H, W):
    """three layers of one stock, 128 pixels bigger than the frame: mostly common to all colours, a little their own"""
    if (H, W) not in _G:
        k = W / 1080; r = np.random.default_rng(35); f = lambda s: (lambda z: z / z.std())(cv2.GaussianBlur(r.standard_normal((H + 256, W + 256), dtype=np.float32), (0, 0), s)); c = .9 * f(.50 * k ** .75) + .42 * f(.95 * k); c /= c.std(); z = np.dstack([.90 * c + .44 * f(.62 * k), .93 * c + .37 * f(.55 * k), .92 * c + .40 * f(.58 * k)]); _G.clear(); _G[H, W] = z * (1. if W <= 1080 else 1.35)
    return _G[H, W]
AMP = lambda l: 1.45 * (np.exp(-((l - .20) / .17) ** 2) * .85 + np.exp(-((l - .46) / .26) ** 2) * .55 + .16) * np.minimum(1, .22 + l / .06) * (1 - .8 * sm(l, .62, .95))      # sd in 8-bit steps against display brightness: most at .15-.45, little in the lights, a breath in the black
_A = AMP(np.linspace(0, 1, 256)).astype(np.float32) / 255
def grain(O, n, a):
    H, W = O.shape[:2]; z = _grain(H, W); r = np.random.default_rng(1000 + int(n)); y, x = (int(v) for v in r.integers(0, 256, 2)); z = z[y:y + H, x:x + W]
    l = cv2.cvtColor(O, cv2.COLOR_BGR2GRAY); s = cv2.LUT(cv2.convertScaleAbs(l, alpha=255), _A * a); cv2.accumulateProduct(z, cv2.merge([s, s, s]), O); return O
def grade(picture, frame, scale=None, look=None, scene_=None, parts=('lens', 'halo', 'print', 'grain')):
    """picture: display BGR, float 0..1 (or uint8 / uint16), H x W x 3. frame: 0..971. scale: 1 = 1080, 2 = 4K; read from the picture if left out. scene_: name in SCENE if the cut has moved. -> float32 display 0..1"""
    O = picture.astype(np.float32) / (255 if picture.dtype == np.uint8 else 65535) if picture.dtype != np.float32 else picture; H, W = O.shape[:2]; assert scale is None or W == 1080 * scale, (W, scale)
    p = scene(frame) if scene_ is None else {**BASE, **SCENE[scene_]}; g = LOOKS[look or LOOK]; T = cube(p, look or LOOK); O = np.clip(O, 0, 1); X = O * O                                      # gamma 2 stands for linear light here: fast, and near enough for a falloff and a ring
    if 'lens' in parts: X *= _fall(H, W, round(g['fall'] * p['fall'], 3))
    if 'halo' in parts: h = halo(X, g['hal'] * p['hal']); X = X if h is None else X + np.maximum(h, 0)
    O = np.minimum(cv2.sqrt(X), 1)
    if 'print' in parts: O = apply(O, T)
    if 'grain' in parts: O = grain(O, frame, g['grain'] * p['grain'])
    return np.clip(O, 0, 1, out=O)
if __name__ == '__main__':
    a = cv2.imread(sys.argv[1], -1)[..., :3]; r = np.random.default_rng(1).random(a.shape, np.float32); cv2.imwrite(sys.argv[2], np.clip(grade(a, int(sys.argv[3]), look=sys.argv[4] if len(sys.argv) > 4 else None) * 255 + r, 0, 255).astype(np.uint8))
