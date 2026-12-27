"""Words and light on the paper, for the pictures of contract3d.py; and simple stand-ins of its shots out of the real page art, until the rendered ones are there. The camera is the one of contract3d.py, so everything lies on the sheet to the pixel.
    P = ink(P, shot, t, mask, colour, d)     print something on the paper of a finished linear picture
    P = sheet(shot, t, ...)                  stand-in: the page under a lamp"""
import functools, math, os
import cv2, numpy as np, study as Y, studio as S, neon as N, contract3d as C
Q, OW, OH, W, H = Y.Q, Y.OW, Y.OH, 1080, 1920; PAPER = np.float32((.655, .702, .720)); BLACK = np.float32((.013, .012, .012)); RED = S.lin(np.float32((0x1C, 0x16, 0xA3)) / 255); DRY = S.lin(np.float32((0x16, 0x14, 0x24)) / 255); WGREEN = S.lin(np.float32((0x36, 0x5A, 0x07)) / 255); BLUEBLACK = S.lin(np.float32((0x20, 0x18, 0x10)) / 255); sm = Y.sm
MM = np.array([[.001, 0, -C.PW / 2000], [0, -.001, C.PH / 2000], [0, 0, 1.]])                                              # page millimetres -> metres of the sheet
def ease(n, a, b): return float(sm((n - a) / (b - a)))
@functools.lru_cache(64)
def homo(shot, t):
    """page millimetres -> layout pixels (3 x 3)"""
    if shot == 'turn':                                                  # his side of the desk; the sheet turns round and goes to the other end
        u = ease(t, 344, 366); o = dict(cam=dict(aim=np.array((0, .45, -.04)), el=22.2, az=6.4, d=1.163, roll=0.), lens=40); r = math.pi * u; P = C.camera(o, W, H) @ np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), .40 * u], [0, 0, 0], [0, 0, 1]]); return P @ MM
    return C.page_to_frame(shot, t, W, H)[0] @ MM
def at(shot, t, x, y):
    """page millimetre -> layout pixel"""
    q = homo(shot, t) @ (x, y, 1.); return float(q[0] / q[2]), float(q[1] / q[2])
def back(shot, t, x, y): q = np.linalg.inv(homo(shot, t)) @ (x, y, 1.); return float(q[0] / q[2]), float(q[1] / q[2])
def coords(shot, t, q=4):
    """page millimetres under every q-th pixel"""
    y, x = Y.grid(q); Hi = np.linalg.inv(homo(shot, t)); d = Hi[2, 0] * x + Hi[2, 1] * y + Hi[2, 2]; return ((Hi[0, 0] * x + Hi[0, 1] * y + Hi[0, 2]) / d).astype(np.float32), ((Hi[1, 0] * x + Hi[1, 1] * y + Hi[1, 2]) / d).astype(np.float32), d
def lay(a, ppm, shot, t, x0=0., y0=0., border=cv2.BORDER_CONSTANT):
    """a picture that lies on the page (ppm pixels a millimetre, corner at x0, y0) in the frame"""
    A = np.array([[1 / ppm, 0, x0 + .5 / ppm], [0, 1 / ppm, y0 + .5 / ppm], [0, 0, 1.]]); B = np.array([[Q, 0, -.0], [0, Q, -.0], [0, 0, 1.]]); M = np.array([[1, 0, -.5], [0, 1, -.5], [0, 0, 1.]]) @ B @ homo(shot, t) @ A; return cv2.warpPerspective(a, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=border)
@functools.lru_cache(8)
def art(name):
    """ink of a printed side as a pyramid"""
    a = cv2.imread(f'{C.T}/{name}.png', -1); a = a.astype(np.float32) / (255. if a.dtype == np.uint8 else 65535.); L = [(float(C.K), a)]
    while L[-1][0] > 4: b = L[-1][1]; L.append((L[-1][0] / 2, cv2.resize(b[:b.shape[0] // 2 * 2, :b.shape[1] // 2 * 2], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)))
    return L
def printed(name, shot, t):
    x, y = back(shot, t, 540, 960); z = np.hypot(*(np.subtract(at(shot, t, x + 1, y), at(shot, t, x, y)))) * Q; p, a = next(((p, a) for p, a in reversed(art(name)) if p >= z * .9), art(name)[0]); return lay(a, p, shot, t)
def ink(P, m, colour, d=.97):
    """ink on paper: the light of the picture stays, the paper under the letters takes the colour of the ink"""
    return P * (1 - (m * d)[..., None] * (1 - np.minimum(np.float32(colour) / PAPER, 1)))
def word(text, face, shot, t, x, y, cap, track=0., p=1., align='c', seed=3, by='frame'):
    """a word lying on the sheet, foot of its middle at x, y (layout pixels), cap high there; p = how far the ink has soaked in. by='page': x, y, cap in millimetres -> mask of the frame"""
    if p <= 0: return np.zeros((OH, OW), np.float32)
    if by == 'frame': X, Yy = back(shot, t, x, y); X2, Y2 = back(shot, t, x, y - cap); cap = math.hypot(X2 - X, Y2 - Yy); 
    else: X, Yy = x, y
    zx, zy = np.subtract(at(shot, t, X, Yy - cap), at(shot, t, X, Yy)); ppm = max(4., math.hypot(zx, zy) / cap * Q * 1.4); k = ppm / Q                    # the letters are drawn at the size they have in the picture
    a, y0, x0 = Y.soaked(Y.mask(text, face, cap * k, 0, 0, track, align), p, seed); return lay(a, ppm, shot, t, X + x0 / ppm, Yy + y0 / ppm)
# ---------------------------------------------------------------- stand-ins
def band(Yy, X, y0, y1, soft=4., x=105., w=230.): return sm((Yy - y0) / soft + .5) * sm((y1 - Yy) / soft + .5) * sm((X - x + w / 2) / 14 + .5) * sm((x + w / 2 - X) / 14 + .5)
_F = {}
def fibre(shot, t):
    if 'f' not in _F: a = Y.field(2048, 2048, 2.2, 2.2, 5) * .5 + Y.field(2048, 2048, 9, 9, 6) * .5; _F['f'] = (1 + .018 * a).astype(np.float32)
    return lay(_F['f'], 10., shot, t, border=cv2.BORDER_REFLECT)
def sheet(shot, t, light, name='print', stamp=0., im=1., sign=0., fill=0., dry=1., desk=.006, tail=None):
    """the page as it lies there. light = f(X, Y) in page millimetres -> 0..1; stamp = density of the red word, im = share of I and M that is left, sign = how much of the signature is written, fill = end of the red ink in the buyer's groove (mm)"""
    X, Yy, _ = coords(shot, t); l = Y.up(np.clip(light(X, Yy), 0, 1.4).astype(np.float32)); inside = lay(np.ones((297, 210), np.float32), 1., shot, t); P = PAPER * fibre(shot, t)[..., None]; P = ink(P, printed(name, shot, t), BLACK)
    if name == 'print':
        g = np.zeros((40, 1300), np.float32); g[18:23] = 1; P = P * (1 - .16 * lay(g, 10., shot, t, 32., C.LINE2 - 2)[..., None])
        if fill > 32: g[:, int((fill - 32) * 10):] = 0; P = ink(P, lay(cv2.GaussianBlur(g, (0, 0), .8), 10., shot, t, 32., C.LINE2 - 2), RED * (1 - dry) + DRY * dry)
    if stamp > 0:
        if 's' not in _F: a = cv2.imread(f'{C.T}/stamp.png', -1).astype(np.float32) / 65535.; _F['s'] = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        a = _F['s'].copy(); k = a.shape[1] / C.STS[0]; c = int(33.4 * k); a[:, :c] *= im; r = math.radians(C.STR); R = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]]); m = np.array([[1 / k, 0, -C.STS[0] / 2], [0, 1 / k, -C.STS[1] / 2], [0, 0, 1.]]); A = np.eye(3); A[:2, :2] = R; A[:2, 2] = C.STC; M = np.diag([Q, Q, 1.]) @ homo(shot, t) @ A @ m; P = ink(P, cv2.warpPerspective(a, M, (OW, OH), flags=cv2.INTER_LINEAR), RED, .97 * stamp)
    if sign > 0:
        C.path(); p, tm, wd = C.PATH; n = max(2, int(np.searchsorted(tm, min(1., sign)))); s = np.zeros((64 * 12, 150 * 12), np.uint8); q = np.int32((p[:n:6] - (30., 168.)) * 12 * 16)
        for i in range(len(q) - 1): cv2.line(s, tuple(int(v) for v in q[i]), tuple(int(v) for v in q[i + 1]), 255, max(1, int(round(wd[i * 6] * 12 * .55))), cv2.LINE_AA, 4)
        P = ink(P, lay(s.astype(np.float32) / 255, 12., shot, t, 30., 168.), BLACK)
    P = P * l[..., None]; bg = np.zeros((OH, OW, 3), np.float32) + Y.hx('#1A100A') * desk * 6; P = P * inside[..., None] + bg * (1 - inside[..., None]); return P if tail is None else tail(P)
def block(P, t):
    """stand-in of the falling stamp: a dark steel block over the sheet and its shadow"""
    p = C.pose_stamp(t); h = p['h']
    if h > .30: return P
    o = C.state('stamp', float(t)); M = C.camera(o, W, H); r = math.radians(C.STR); a = math.radians(p['tilt']); cx, cy = (C.STC[0] - 105) / 1000 + p['dx'], (148.5 - C.STC[1]) / 1000 + p['dy']; pts = []
    for z in (0, .055):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): u, v = .060 * sx, .017 * sy; pts.append((cx + u * math.cos(r) - v * math.sin(r), cy + u * math.sin(r) + v * math.cos(r) - z * math.sin(a), C.TOP + h + z * math.cos(a) + max(0, -v * math.sin(a))))
    f = lambda q: (lambda w: (w[:2] / w[2]).T)(M @ np.c_[np.array(q), np.ones(len(q))].T); s = np.zeros((H // 2, W // 2), np.float32); g = [(x, y - h * .5, C.TOP) for x, y, _ in pts[:4]]; cv2.fillConvexPoly(s, np.int32(cv2.convexHull(np.float32(f(g) / 2))[:, 0]), 1.); P = P * (1 - .85 * Y.up(cv2.GaussianBlur(s, (0, 0), 3 + h * 260)))[..., None]; s[:] = 0; cv2.fillConvexPoly(s, np.int32(cv2.convexHull(np.float32(f(pts) / 2))[:, 0]), 1.); s = Y.up(cv2.GaussianBlur(s, (0, 0), 1.2 + 4 * (0 < h < .12)))[..., None]; y = np.linspace(1, .3, OH)[:, None, None]; return P * (1 - s) + s * np.float32((.020, .018, .018)) * y
def pen(P, shot, t, sign):
    """stand-in of the pen: black lacquer, steel nib, standing on the last point of the line"""
    C.path(); o = C.state(shot, float(t)); p = o.get('pen')
    if not p: return P
    M = C.camera(o, W, H); a = np.array(p['p'], float); ax = np.array([.660, -.165, .731]); f = lambda q: (lambda w: w[:2] / w[2])(M @ np.r_[q, 1]); s = np.zeros((H // 2, W // 2, 3), np.float32); m = np.zeros((H // 2, W // 2), np.float32)
    for u0, u1, w0, w1, c in ((0, .022, .0004, .0042, .22), (.022, .130, .0046, .0060, .012)):
        A, B = f(a + ax * u0), f(a + ax * u1); d = (B - A) / (np.hypot(*(B - A)) + 1e-6); n = np.array((-d[1], d[0])); z0, z1 = (np.hypot(*(f(a + ax * u + np.array((0, .001, 0))) - f(a + ax * u))) * 1000 for u in (u0, u1)); q = np.int32(np.array((A + n * w0 * z0 * .5, B + n * w1 * z1 * .5, B - n * w1 * z1 * .5, A - n * w0 * z0 * .5)) / 2 * 16); cv2.fillConvexPoly(s, q, (c, c, c), cv2.LINE_AA, 4); cv2.fillConvexPoly(m, q, 1., cv2.LINE_AA, 4)
    return P * (1 - Y.up(m)[..., None]) + np.maximum(Y.up(s), 0)
