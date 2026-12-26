"""The night room in depth: the same room as studio.py, but every depth is its own picture (studio_room.py ... LAYER), so the camera can really travel: sofa, window frame, near tower and far city move by their own parallax. Light goes through it as a wave.
    P = room(mood, cam)                       linear, W x H, to be handed to studio.frame(roompic=P)
    cam = dict(tx, tz, ty, dx, dy)            metres the camera has moved sideways / towards him / up while it keeps looking at him; dx, dy = the whole picture slides (pixels)
    wave = dict(to=mood, r=front, o=(x, y), w=width)    the new mood has reached everything nearer than r (pixels round o; things farther back count as farther away)"""
import os
import cv2, numpy as np, studio as S
W, H, PXM = S.W, S.H, 1742 * 1.6; HE = 1.6                                    # he sits 1.6 m away
D = dict(back=(280., 760.), near=(47., 520.), streak=(10.8, 300.), frame=(6., 230.), room=(4.5, 0.), air=(4., 0.), wall=(3.5, 0.))         # distance in metres, extra way for the wave
LIGHTS = dict(back=('city', 'sky'), near=('city', 'sky'), frame=('sky', 'warm', 'glow', 'soft'), room=('sky', 'warm', 'lamp', 'glow', 'soft')); _L = {}
def load(layer, k):
    """-> (light, alpha) at .6 of the frame's pixels"""
    if (layer, k) not in _L:
        p = f'{S.ROOM}/{layer}_{k}.npy'
        if not os.path.exists(p):
            e = p[:-4] + '.exr'
            if not os.path.exists(e): _L[layer, k] = None; return None
            import OpenEXR; a = OpenEXR.File(e).channels()['RGBA'].pixels.astype(np.float32)[..., [2, 1, 0, 3]]; np.save(p, cv2.resize(a, (1134, 1296), interpolation=cv2.INTER_AREA if a.shape[1] >= 1134 else cv2.INTER_CUBIC).astype(np.float16))
        a = np.load(p).astype(np.float32); r = a[..., :3]
        if k == 'city': l = np.maximum(r @ S.LUM, 1e-5)[..., None]; r = np.maximum(l + (r - l) * 1.2, 0); w = np.clip((r[..., 2:] / (r[..., :1] + 1e-4) - 1.2) / 1.2, 0, 1); r = r * (1 - w + w * np.float32((.95, .80, 1.06))) * np.clip((l / .20) ** .62, .14, 2.2)
        if k == 'lamp': r = r * S.bgr(.92, .60, .38)
        _L[layer, k] = (r, cv2.GaussianBlur(cv2.medianBlur(a[..., 3], 5), (0, 0), 2.6 if layer == 'frame' else 1.3))      # Blender takes the grain out of the colour, not out of the outline
    return _L[layer, k]
def lit(layer, m):
    if layer == 'air':                                                        # what the coloured light does to the air of the room: soft, brightest low behind him. mood keys air (strength), airc (colour)
        if 'A' not in _L: y, x = np.mgrid[0:1440, 0:810].astype(np.float32) / .6; _L['A'] = (np.exp(-((x - 675) / 520) ** 2 - ((y - 1330) / 420) ** 2) + .55 * np.exp(-((x - 675) / 900) ** 2 - ((y - 1250) / 800) ** 2))[..., None].astype(np.float32)
        return _L['A'] * (m.get('air', 0.) * S.bgr(*m.get('airc', (1, 1, 1))) * m.get('ex', 1.)), None
    if layer == 'wall': return S.load('wall') * (m.get('wall', 0) * S.bgr(*m.get('wallc', (1, 1, 1))) * m.get('ex', 1.)), None
    if layer == 'streak':
        r = S.load('warm').copy(); r[640:] = 0; r[560:640] *= np.linspace(1, 0, 80)[:, None, None]; return r * (m.get('warm', 0) * m.get('ex', 1.)), None
    o, a = None, None
    for k in LIGHTS[layer]:
        g = m.get(k, 0); q = load(layer, k)
        if q is None: continue
        a = q[1] if a is None else np.maximum(a, q[1])
        if g > .001: v = q[0] * (g if k != 'glow' else S.bgr(*m['glowc']) * g); o = v if o is None else o + v
    return (np.zeros((1296, 1134, 3), np.float32) if o is None else o * m.get('ex', 1.)), a
def place(layer, cam):
    """layer pixel -> frame pixel: scale and slide of this depth"""
    d, _ = D[layer]; tz, tx, ty = cam.get('tz', 0.), cam.get('tx', 0.), cam.get('ty', 0.); k = (d / max(.3, d - tz)); k0 = HE / max(.3, HE - tz); x = tx * PXM * (1 / (HE - tz) - 1 / (d - tz)); y = -ty * PXM * (1 / (HE - tz) - 1 / (d - tz)); w0, h0 = (945., 1080.) if layer in LIGHTS else (675., 1200.); s = k / .6; cx, cy = 540., 760.; return s, cx + (540 - w0 - cx) * k + x + cam.get('dx', 0.) + (cam.get('foff', 0.) if layer == 'frame' else 0.), cy + (960 - h0 - cy) * k + y + cam.get('dy', 0.)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def room(mood, cam=None, wave=None, tower=None):
    """tower = (picture, alpha) at output size (studio_tower.py): stands where the near tower was, between the far city and the window frame. cam key foff = slide of the window frame alone"""
    cam = cam or {}; m = S.MOOD[mood] if isinstance(mood, str) else mood; m2 = None
    if wave: m2 = S.MOOD[wave['to']] if isinstance(wave['to'], str) else wave['to']
    names = ('wall',) if max(m.get('wall', 0), (m2 or {}).get('wall', 0)) > .001 else ('back', 'near', 'streak', 'frame', 'air', 'room'); P = np.zeros((H, W, 3), np.float32)
    for n in names:
        if n == 'near' and tower is not None: P = P * (1 - tower[1][..., None]) + tower[0] * m.get('ex', 1.); continue
        c, a = lit(n, m); s, x, y = place(n, cam)
        if m2 is not None:
            c2, _ = lit(n, m2); h, w = c.shape[:2]; X = np.arange(w, dtype=np.float32)[None] * s + x; Y = np.arange(h, dtype=np.float32)[:, None] * s + y; q = (wave['r'] - np.hypot(X - wave['o'][0], Y - wave['o'][1]) - D[n][1] * wave.get('deep', 1.)) / wave.get('w', 420.); p = smooth(q)[..., None]; ed = np.exp(-((q - .45) / .38) ** 2)[..., None] * wave.get('crest', .55); c = c * (1 - p) + c2 * (p * (1 + ed))
        M = S.place_(s, x, y); c = cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR if S.Q == 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if a is None: P = P + c if n in ('streak', 'air') else c
        else: a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR if S.Q == 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[..., None]; P = P * (1 - np.clip(a, 0, 1)) + np.maximum(c, 0)
    return np.maximum(P, 0)
def disc(P, r):
    """true lens blur of one plane: a round disc of radius r pixels, for pictures already multiplied with their alpha"""
    if r < .6: return P
    k = 1 if r <= 7 else 2 if r <= 16 else 4; q = cv2.resize(P, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) if k > 1 else P; R = r / k; n = int(np.ceil(R)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; K = np.clip(R + .5 - np.hypot(x, y), 0, 1).astype(np.float32); q = cv2.filter2D(q, -1, K / K.sum(), borderType=cv2.BORDER_REPLICATE); return cv2.resize(q, P.shape[1::-1], interpolation=cv2.INTER_LINEAR) if k > 1 else q
