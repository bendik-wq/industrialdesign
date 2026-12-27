"""The dive: the empty line under the contract is print. Page from above, 9 pixels a millimetre; twelve frames later 369: WHO SIGNS THIS? again and again, a sixth of a millimetre high.
    P = dive(n)     linear picture at output size, frames 297-341
Paper and ink are painted at 400 pixels a millimetre and kept as pyramids, so every scale on the way is sharp; 24 pictures a frame, half a shutter."""
import functools, os
import cv2, numpy as np, study as Y, studio as S, neon as N
Q, OW, OH = Y.Q, Y.OW, Y.OH; LF = os.environ['LF']; PAGE = LF + '/tmp/c3d/b/print.png'; LX, LY = 91., 208.; CX, CY = 540., 900.; CAP, STEP, TOP = .1755, 3.05, 400 * Q; PAPER = np.float32((.655, .702, .720)); INK = np.float32((.0125, .0115, .0115))
FROM, TO, S0, S1 = 304, 316, 9., 369.
def scale(t): u = min(1., max(0., (t - FROM) / (TO - FROM))); return S0 * (S1 / S0) ** (u * u * (3 - 2 * u))
def pyr(a, ppm, low=6.):
    L = [(ppm, a)]
    while L[-1][0] / 2 > low and min(L[-1][1].shape[:2]) > 8: p, b = L[-1]; b = cv2.resize(b[:b.shape[0] // 2 * 2, :b.shape[1] // 2 * 2], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); L.append((p / 2, b))
    return L
def level(L, z): return next(((p, a) for p, a in reversed(L) if p >= z * .98), L[0])
def fibres(ppm, wmm, hmm, seed, width, length, count, relief):
    """cotton: long soft threads that lie over each other; a tile. -> how the raking light finds them (mean 1), and the relief itself"""
    r = np.random.default_rng(seed); w, h = int(wmm * ppm), int(hmm * ppm); H_ = np.zeros((h, w), np.float32)
    for lay in range(7):
        g = np.zeros((h, w), np.uint8)
        for _ in range(int(count * wmm * hmm / 7)):
            n = 26; a = r.uniform(0, 2 * np.pi); st = length * ppm * r.uniform(.4, 1.3) / n; an = a + np.cumsum(r.normal(0, .16, n)); p = np.cumsum(np.stack([np.cos(an), np.sin(an)], 1) * st, 0) + (r.uniform(0, w), r.uniform(0, h)); c = int(r.uniform(90, 255)); t = max(1, int(round(width * ppm * r.uniform(.6, 1.35))))
            for ox in (-w, 0, w):
                for oy in (-h, 0, h):
                    q = p + (ox, oy)
                    if q[:, 0].max() > -9 and q[:, 0].min() < w + 9 and q[:, 1].max() > -9 and q[:, 1].min() < h + 9: cv2.polylines(g, [np.int32(q * 8)], False, c, t, cv2.LINE_AA, 3)
        s = max(.5, width * ppm * .30); e = np.pad(g, 32, mode='wrap').astype(np.float32) / 255; e = cv2.GaussianBlur(e, (0, 0), s)[32:-32, 32:-32]; H_ = H_ * .80 + e * (.5 + .5 * lay / 6) + .10 * np.maximum(H_, e)
    m = lambda a, s: cv2.GaussianBlur(np.pad(a, 64, mode='wrap'), (0, 0), s)[64:-64, 64:-64]; H_ = (H_ - H_.mean()) / H_.std(); d = max(1, int(width * ppm * .25)); gx = (np.roll(H_, d, 1) - np.roll(H_, -d, 1)); gy = (np.roll(H_, d, 0) - np.roll(H_, -d, 0)); sh = gx * .55 + gy * .83; hole = np.clip(m(H_, width * ppm * 2.2) - H_, 0, 4); L = 1 + relief * (sh / sh.std() * .62 - hole * .42 + .22); return np.clip(L, .3, 1.5).astype(np.float32), H_
@functools.lru_cache(1)
def art():
    f = LF + f'/tmp/club/line{Q}.npz'
    if os.path.exists(f): z = np.load(f); fine, hf, mid, phr = (z[k].astype(np.float32) for k in ('fine', 'hf', 'mid', 'phr'))
    else:
        fine, hf = fibres(TOP, 3.4, 5.8, 5, .0060, .42, 900, .021); mid, _ = fibres(60 * Q, 20., 34., 9, .020, .7, 70, .030)
        p, wd = N.word('WHO SIGNS THIS?', 'claim', CAP * TOP, 0.); w, h = int(STEP * TOP), int(CAP * TOP * 2.2); s = N.skia.Surface.MakeRasterN32Premul(w, h); c = s.getCanvas(); c.clear(0); c.translate((w - wd) / 2, h / 2 + CAP * TOP / 2); c.drawPath(p, N.paint((255, 255, 255), 1.)); m = s.toarray()[..., 3].astype(np.float32) / 255
        # the ink creeps a little along the fibres and lies thinner on their backs
        r = hf[1000 * Q:1000 * Q + h, 60 * Q:60 * Q + w]; e = .05 + cv2.GaussianBlur(m, (0, 0), 2.0 * Q) + .070 * np.clip(r, -1.6, 1.6) + .03 * cv2.GaussianBlur(np.random.default_rng(3).standard_normal((h, w)).astype(np.float32), (0, 0), 1.2 * Q) * 3; phr = np.clip((e - .5) / .17 + .5, 0, 1) * (1 - .07 * np.clip(r, 0, 2) / 2); np.savez(f, **{k: v.astype(np.float16) for k, v in dict(fine=fine, hf=hf, mid=mid, phr=phr).items()})
    page = cv2.imread(PAGE, -1)
    if page is not None:
        page = page.astype(np.float32) / (255. if page.dtype == np.uint8 else 65535.); k = page.shape[1] / 210.; y0, y1 = int((LY - .5) * k), int((LY + .5) * k); page[y0:y1] = 0; page = pyr(page, k, 4.)
    return pyr(fine, TOP), pyr(mid, 60. * Q), pyr(phr, TOP, 5.), page
def put(L, z, ox, oy, border):
    """level of a pyramid that fits, drawn so that its corner lies at (ox, oy) mm of the page"""
    p, a = level(L, z * Q); s = z / p; return cv2.warpAffine(a, S.place_(s, CX + (ox - LX) * z, CY + (oy - LY) * z), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=border)
def view(z, light):
    fine, mid, phr, page = art(); q = np.clip((np.log(z) - np.log(28)) / (np.log(120) - np.log(28)), 0, 1); q = q * q * (3 - 2 * q); T = 0.
    if q < 1: T = T + (1 - q) * put(mid, z, LX - 10., LY - 17., cv2.BORDER_WRAP)
    if q > 0: T = T + q * put(fine, z, LX - 1.7, LY - 2.9, cv2.BORDER_WRAP)
    ink = np.zeros((OH, OW), np.float32)
    if page is not None and z < 80: ink = np.maximum(ink, put(page, z, 0., 0., cv2.BORDER_CONSTANT))
    p, a = level(phr, z * Q); h, w = a.shape; k0 = int(np.ceil((32 + STEP / 2 - LX) / STEP)); k1 = int((150 - STEP / 2 - LX) / STEP)
    for k in range(k0, k1 + 1):
        x = CX + (k * STEP - STEP / 2) * z; X1 = x + STEP * z
        if X1 < -2 or x > 1082: continue
        if x * Q + 1 >= OW or X1 * Q <= 0: continue
        s = z / p; hh = h * s; M = S.place_(s, x, CY - hh / 2); y0, y1 = max(0, int((CY - hh / 2 - 2) * Q)), min(OH, int((CY + hh / 2 + 2) * Q) + 1); x0, x1 = max(0, int((x - 1) * Q)), min(OW, int((X1 + 1) * Q) + 1); M = M.copy(); M[0, 2] -= x0; M[1, 2] -= y0; b = cv2.warpAffine(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); ink[y0:y1, x0:x1] = np.maximum(ink[y0:y1, x0:x1], b)
    ru = 1 - Y.sm((z - 13) / 26)                                        # from afar it is a rule and nothing else
    if ru > 0: yy = (np.arange(OH, dtype=np.float32) + .5) / Q; xx = (np.arange(OW, dtype=np.float32) + .5) / Q; e = np.clip((.125 * z - np.abs(yy - CY)) * Q + .5, 0, 1)[:, None] * np.clip((xx - CX - (32 - LX) * z) * Q + .5, 0, 1)[None] * np.clip((CX + (150 - LX) * z - xx) * Q + .5, 0, 1)[None]; ink = np.maximum(ink, e * ru * .93)
    ink = ink[..., None] * .97; y, x = Y.grid(8); X, Yy = LX + (x - CX) / z, LY + (y - CY) / z; sm = Y.sm; b = sm((Yy - (LY - 17)) / 9 + .5) * sm(((LY + 9) - Yy) / 9 + .5) * sm((X - 26) / 12 + .5) * sm((158 - X) / 12 + .5); far = .0035; l = far + (1 - far) * b; e_ = sm((np.log(z) - np.log(40)) / 2.0); v = .006 + .994 * sm((y - 330) / 420) * sm((1500 - y) / 440) * (1 - .42 * sm((x - 420) / 760)); l = l * (1 - e_ + e_ * v); l = l * (1 - .10 * np.clip((X - LX) / 60, -1, 1)); L_ = Y.up(l.astype(np.float32))
    return (PAPER * (1 - ink) + INK * ink) * (T * L_ * light)[..., None]
def dive(n):
    light = .90
    if n + .25 <= FROM or n - .25 >= TO:
        k = 'a' if n < FROM else 'b'
        if k not in _K: _K.clear(); _K[k] = view(S0 if k == 'a' else S1, light)
        return _K[k].copy()
    t = [n + (i + .5) / 24 * .5 - .25 for i in range(24)]; m = 24 if scale(t[-1]) / scale(t[0]) > 1.02 else 6; return sum(view(scale(v), light) for v in (t if m == 24 else t[::4])) / m
_K = {}
