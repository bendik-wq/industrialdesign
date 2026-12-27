"""Forty windows: a slim office tower at night, 95 m away behind the glass of the living room, five bays wide, eight lit floors = exactly 40 rooms, dark floors above and below. Every room is painted by itself (lamps, blinds, curtains, desks, its own warmth), brought into the true perspective of the room's camera and thrown out of focus with the round disc of the lens, each window apart, so that every single one can be switched like a lamp.
    P, A = tower(w, cam, off=0, city=.27)     linear picture and its alpha at output size; w = 8 x 5 (floor 0 = lowest), 0..1; cam as in studio_deep; off = slide in layout pixels
Pictures are kept in $ROOM/tower.npz (drawn once, twice the layout size). Own drawing, no real building."""
import os
import cv2, numpy as np, studio as S
PXM = 1742 * 1.6; HE = 1.6; DIST = 95.; ANG = np.radians(11.); BAY, FLOOR = 2.62, 3.08; ROWS, COLS, UP, DOWN = 8, 5, 3, 9; K = 2; RAD = 11.; X0, BASE = 620., 806.      # left edge of the first bay and foot of the lowest lit floor in the frame with the camera at rest
BOX = (430., -330., 1120., 1500.)                                       # what is kept, in layout pixels
CALL = ((1., .44, .13), (1., .52, .20), (1., .60, .28), (1., .70, .40), (1., .84, .66), (.88, .95, 1.))
def disc(P, r):
    n = int(np.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype(np.float32); return cv2.filter2D(P, -1, k / k.sum(), borderType=cv2.BORDER_CONSTANT)
def screen(x, z):
    """facade metres (along, up) -> layout pixels"""
    xl = (X0 - 540) / PXM * DIST; zl = 1.05 + (960 - BASE) / PXM * DIST; d = DIST + np.sin(ANG) * x; return 540 + PXM * (xl + np.cos(ANG) * x) / d, 960 - PXM * (zl + z - 1.05) / d
def side(x, z):
    xl = (X0 - 540) / PXM * DIST; zl = 1.05 + (960 - BASE) / PXM * DIST; d = DIST + np.cos(ANG) * x; return 540 + PXM * (xl - np.sin(ANG) * x) / d, 960 - PXM * (zl + z - 1.05) / d
def office(w, h, r, i, col=None):
    """one room behind its glass, w x h, linear light"""
    c = np.float32(CALL[r.choice(6, p=(.16, .27, .27, .17, .09, .04))] if col is None else col); y, x = np.mgrid[0:h, 0:w].astype(np.float32); y /= h; x /= w; lx, kind = r.uniform(.15, .85), i % 5
    wall = .20 + .80 / (1 + (np.hypot((x - lx) * w / h, y - .30) / r.uniform(.30, .55)) ** 2); wall *= 1 - .62 * np.clip((y - .50) / .5, 0, 1) ** .8; a = wall[..., None] * c * np.float32(r.uniform(.30, .62)); a[y < .10] *= .55      # back wall, ceiling
    e = r.uniform(.05, .30) if r.random() < .5 else r.uniform(.70, .95); a[:, int(min(e, .97) * w):int(min(e + .03, 1) * w)] *= .5             # a corner of the room
    for _ in range(r.integers(2, 5)): u, v, hh = r.uniform(0, .85), r.uniform(.08, .30), r.uniform(.18, .52); a[int((1 - hh) * h):, int(u * w):int((u + v) * w)] *= r.uniform(.10, .45)      # desks, chairs, shelves
    if r.random() < .5: u = r.uniform(.05, .7); a[int(.22 * h):int(.45 * h), int(u * w):int((u + r.uniform(.12, .24)) * w)] *= r.uniform(.25, .6)
    if kind in (0, 3):                                                  # a row of ceiling lamps
        n = r.integers(2, 4); yy = r.uniform(.12, .20)
        for q in range(n): cv2.ellipse(a, (int((q + .5 + r.uniform(-.08, .08)) / n * w), int(yy * h)), (int(w * .055), max(2, int(h * .018))), 0, 0, 360, tuple(float(v) for v in (c * .6 + .4) * r.uniform(5, 9)), -1, cv2.LINE_AA)
    else:                                                               # a lamp or two hanging or on a desk
        for q in range(r.integers(1, 3)): px, py = np.clip(lx + r.normal(0, .18), .1, .9), r.uniform(.20, .58); rr = r.uniform(.022, .040) * w; cv2.ellipse(a, (int(px * w), int(py * h)), (int(rr), int(rr * r.uniform(.6, 1.))), 0, 0, 360, tuple(float(v) for v in (c * .7 + np.float32((1, .80, .5)) * .3) * r.uniform(9, 20)), -1, cv2.LINE_AA)
    if kind in (1, 4) or r.random() < .2:                               # curtains, light comes through the folds
        for s in range(2):
            if r.random() < .72: cw = int(r.uniform(.12, .36) * w); f = .5 + .5 * np.sin(np.arange(cw) * 2 * np.pi / (w * r.uniform(.045, .08)) + r.random() * 6) ** 2; b = f[None, :, None] * c * np.float32(r.uniform(.16, .36)) * (1.15 - .5 * y[:, :1, None]); a[:, slice(0, cw) if s == 0 else slice(w - cw, w)] = b
    if kind == 2 or r.random() < .22: m = int(r.uniform(.22, .62) * h); f = .80 + .20 * np.sin(np.arange(m) * 2 * np.pi / (h * .035)); a[:m] = a[:m] * .10 + f[:, None, None] * c * np.float32(r.uniform(.12, .28)) * (.7 + .5 * np.exp(-((x[:m] - lx) / .35) ** 2))[..., None]      # a blind, half down
    if r.random() < .3: q = r.uniform(.35, .65); a[:, int(q * w):] = a[:, int(q * w):] * r.uniform(.18, .5)                                       # one half is another, darker room
    return (a * np.float32(np.clip(np.exp(r.normal(0, .42)), .38, 1.7)))[..., ::-1]
def build():
    r = np.random.default_rng(40); tone = [(1., .61, .345)] * 27 + [(.81, .90, 1.)] * 13; np.random.default_rng(7).shuffle(tone)       # 27 rooms warm, 13 cold, no dice
    u = 72; bw, fh = int(BAY * u), int(FLOOR * u); gx, gt, gb = int(.17 * u), int(.12 * u), int(.62 * u); n = ROWS + UP + DOWN; W_, H_ = COLS * bw + 2 * int(.6 * u), n * fh + int(1.2 * u); pad = int(.6 * u); y00 = int(1.2 * u)
    F = np.zeros((H_, W_, 3), np.float32) + np.float32((.022, .016, .012)); F *= (.75 + .5 * cv2.resize(r.random((40, 9)).astype(np.float32), (W_, H_), interpolation=cv2.INTER_CUBIC))[..., None]; rooms = {}      # BGR
    for f in range(n):
        yt = y00 + f * fh; F[yt + fh - gb:yt + fh] = np.float32((.034, .024, .017)) * r.uniform(.85, 1.15); F[yt + fh - gb:yt + fh - gb + 5] *= 1.9      # parapet, its upper edge catches the sky
        for b in range(COLS):
            x0, y0 = pad + b * bw + gx, yt + gt; w, h = bw - 2 * gx, fh - gt - gb; sky = np.linspace(1.3, .55, h)[:, None, None]; F[y0:y0 + h, x0:x0 + w] = np.float32((.040, .022, .012)) * sky * r.uniform(.45, 1.05)
            row = ROWS + UP - 1 - f
            if 0 <= row < ROWS: rooms[row, b] = (office(w, h, r, int(r.integers(0, 5)), tone[row * COLS + b]), x0, y0)
            elif r.random() < .10: F[y0:y0 + h, x0:x0 + w] += office(w, h, r, 1) * .035
            for q in (.5,): F[y0:y0 + h, x0 + int(q * w) - 3:x0 + int(q * w) + 3] = (.012, .009, .007)
    k = .27 / np.mean([(a @ np.float32((.0722, .7152, .2126))).mean() for a, _, _ in rooms.values()]); rooms = {q: (a * min(1., k), x, y) for q, (a, x, y) in rooms.items()}      # on the average no brighter than #C9A17C with the gain of the film (1.45)
    zt = (ROWS + UP) * FLOOR + 1.2; bx = BOX; cw, ch = int((bx[2] - bx[0]) * K), int((bx[3] - bx[1]) * K)
    def hom(fn, w, h, x0=0., z0=zt, sx=1 / u):
        p = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); q = np.float32([[(a - bx[0]) * K, (b - bx[1]) * K] for a, b in (fn(x0 + x * sx, z0 - y / u) for x, y in p)]); return cv2.getPerspectiveTransform(p, q)
    M = hom(screen, W_, H_, -.6); A = cv2.warpPerspective(np.ones((H_, W_), np.float32), M, (cw, ch), flags=cv2.INTER_AREA); base = cv2.warpPerspective(F, M, (cw, ch), flags=cv2.INTER_AREA)
    # the side that turns away: closed wall, a stair window here and there
    sw = int(15 * u); D = np.zeros((H_, sw, 3), np.float32) + np.float32((.016, .011, .008))
    for f in range(n): D[y00 + f * fh + fh - gb:y00 + f * fh + fh - gb + 8] *= 1.8; r.random() < .16 and cv2.circle(D, (int(r.uniform(.1, .9) * sw), y00 + f * fh + int(.4 * fh)), 9, tuple(float(v) for v in np.float32(CALL[r.integers(0, 5)])[::-1] * r.uniform(2., 5.)), -1)
    Ms = hom(side, sw, H_, .0); As = cv2.warpPerspective(np.ones((H_, sw), np.float32), Ms, (cw, ch), flags=cv2.INTER_AREA); sd = cv2.warpPerspective(D, Ms, (cw, ch), flags=cv2.INTER_AREA); base = base + sd * (1 - A[..., None]); A = np.maximum(A, As); o = dict(base=disc(base, RAD * K).astype(np.float16), alpha=disc(A, RAD * K).astype(np.float16))
    for (row, b), (a, x0, y0) in rooms.items():
        h, w = a.shape[:2]; mid = w // 2; a[:, mid - 3:mid + 3] = .01; T_ = np.float64([[1, 0, x0], [0, 1, y0], [0, 0, 1]]); G = M @ T_; q = cv2.perspectiveTransform(np.float32([[[0, 0], [w, 0], [w, h], [0, h]]]), G)[0]; m = int(RAD * K) + 4; X, Y = (int(v) - m for v in q.min(0)); X1, Y1 = (int(v) + m + 2 for v in q.max(0))
        s = cv2.warpPerspective(cv2.GaussianBlur(a, (0, 0), .8), np.float64([[1, 0, -X], [0, 1, -Y], [0, 0, 1]]) @ G, (X1 - X, Y1 - Y), flags=cv2.INTER_LINEAR); o[f'w{row}{b}'] = disc(s, RAD * K).astype(np.float16); o[f'p{row}{b}'] = np.int32((X, Y))
    np.savez(S.ROOM + '/tower.npz', **o); return o
_T = {}
def tower(w, cam, off=0., city=.27, gain=1., heat=None):
    if not _T: p = S.ROOM + '/tower.npz'; _T.update(np.load(p) if os.path.exists(p) else build()); [_T.__setitem__(k, v.astype(np.float32)) for k, v in list(_T.items()) if v.dtype == np.float16]
    P = _T['base'] * city; h, wd = P.shape[:2]
    for row in range(ROWS):
        for b in range(COLS):
            v = float(w[row][b])
            if v <= .002: continue
            s = _T[f'w{row}{b}']; X, Y = _T[f'p{row}{b}']; X0_, Y0_, X1, Y1 = max(0, X), max(0, Y), min(wd, X + s.shape[1]), min(h, Y + s.shape[0]); P[Y0_:Y1, X0_:X1] += s[Y0_ - Y:Y1 - Y, X0_ - X:X1 - X] * (gain * v * np.float32((v ** .7, v ** .28, 1.)))      # a lamp that is going out turns red before it is dark
    tz, tx = cam.get('tz', 0.), cam.get('tx', 0.); k = DIST / (DIST - tz); x = tx * PXM * (1 / (HE - tz) - 1 / (DIST - tz)) + cam.get('dx', 0.) + off; M = S.place_(k / K, 540 + (BOX[0] - 540) * k + x, 760 + (BOX[1] - 760) * k + cam.get('dy', 0.)); return cv2.warpAffine(P, M, (S.W, S.H), flags=cv2.INTER_LINEAR), cv2.warpAffine(_T['alpha'], M, (S.W, S.H), flags=cv2.INTER_LINEAR)
if __name__ == '__main__':
    import sys; build(); P, A = tower(np.ones((8, 5)), {}); q = P + (1 - A[..., None]) * np.float32((.03, .015, .01)); cv2.imwrite(sys.argv[1], (S.enc(q / (1 + np.maximum(q - .75, 0))) * 255).astype(np.uint8))
