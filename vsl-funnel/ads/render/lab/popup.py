"""popup: the real whiteboard is cut and folds out like a pop-up book. How-to: popup.md

UNITS     board pixels of the reference frame (x right, y down, 4K) and z = height above the board, towards us. The board is about 1520 units = 70 cm wide
CARD      a flat piece of paper: front = the real clean board + his real ink, back = dark paper + chalk, any cut-out shape
PIECE     a card at a place in space: put(card, O, U, V) -> its top left corner and the two directions along it. Every fold is a rigid turn round a hinge, nothing is ever stretched
LIGHT     lamps read off the shadows of the real eraser on the real board; soft shadows on the board and on every piece (shadow maps whose edge gets wider with the distance). The board itself keeps its live pixels and is only darkened
EYE       the board stays where the camera saw it, everything that stands out of it is seen from a point of our choice (a shift lens): higher = more ground, moving = parallax"""
import math, os, sys
import cv2, numpy as np, numba as nb
cv2.setNumThreads(1)
WH, GRN, INK_GREEN, DARK = (248, 252, 252), (128, 226, 70), (84, 178, 58), (36, 30, 26)


# ---------------------------------------------------------------- lamps: x y z, size (radius / distance), share of the bare board's light per colour (b g r)
def lamps(cx=2360., cy=900.):
    L = [(cx - 2900, cy - 1050, 1900., .20, .15, (1.03, 1., .96)), (cx + 2300, cy - 2900, 1700., .13, .17, (.97, 1., 1.03))]; n = 9; amb = 1 - sum(l[4] for l in L)
    for i in range(n): a = 2 * math.pi * (i + .35) / n; e = math.radians((34, 58, 48)[i % 3]); up = 1 + .55 * max(0., math.sin(a)) - .45 * max(0., -math.sin(a)); d = 4200.; L.append((cx + d * math.cos(a) * math.cos(e), cy - d * math.sin(a) * math.cos(e), d * math.sin(e), .42, up, (1., 1., 1.)))
    s = sum(l[4] for l in L[2:]); L = L[:2] + [(*l[:4], l[4] / s * (amb - .13), l[5]) for l in L[2:]] + [(cx - 700, cy - 4200, 1050., .30, .065, (1., 1., 1.)), (cx + 900, cy - 4200, 1150., .30, .065, (1., 1., 1.))]; return np.array([[x, y, z, r, *(w * np.array(c))] for x, y, z, r, w, c in L], np.float64)
_d = np.array([(math.sqrt((i + .5) / 16) * math.cos(i * 2.39996), math.sqrt((i + .5) / 16) * math.sin(i * 2.39996)) for i in range(16)]); CELL = 7.; X0, Y0, X1, Y1 = 300., -1300., 4400., 3500.; MW, MH = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL)


@nb.njit(cache=True)
def _G(O, U, V, e, M):
    """picture point -> place on the piece (u, v, 1) / distance"""
    A = np.empty((3, 3))
    for j, X, w in ((0, U, 0.), (1, V, 0.), (2, O, 1.)): A[0, j] = e[2] * X[0] - e[0] * X[2]; A[1, j] = e[2] * X[1] - e[1] * X[2]; A[2, j] = e[2] * w - X[2]
    A = M @ A; d = A[0, 0] * (A[1, 1] * A[2, 2] - A[1, 2] * A[2, 1]) - A[0, 1] * (A[1, 0] * A[2, 2] - A[1, 2] * A[2, 0]) + A[0, 2] * (A[1, 0] * A[2, 1] - A[1, 1] * A[2, 0])
    return (np.linalg.inv(A) if abs(d) > 1e-3 else np.zeros((3, 3))), A


@nb.njit(cache=True)
def _box(A, w, h, W, H):
    x0 = y0 = 1e9; x1 = y1 = -1e9
    for u, v in ((0., 0.), (w, 0.), (w, h), (0., h)):
        d = A[2, 0] * u + A[2, 1] * v + A[2, 2]
        if d < 1e-3: return 0, 0, 0, 0
        x = (A[0, 0] * u + A[0, 1] * v + A[0, 2]) / d; y = (A[1, 0] * u + A[1, 1] * v + A[1, 2]) / d; x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
    return max(0, int(x0) - 1), max(0, int(y0) - 1), min(W, int(x1) + 2), min(H, int(y1) + 2)


@nb.njit(cache=True, fastmath=True)
def _cast(Z, G, B, ez, al, q):
    """height of what stands nearest to the lamp"""
    th, tw = al.shape
    for y in range(B[1], B[3]):
        for x in range(B[0], B[2]):
            c = G[2, 0] * x + G[2, 1] * y + G[2, 2]
            if c < 1e-9: continue
            u = (G[0, 0] * x + G[0, 1] * y + G[0, 2]) / c * q; v = (G[1, 0] * x + G[1, 1] * y + G[1, 2]) / c * q
            if u < 0 or v < 0 or u >= tw or v >= th or al[int(v), int(u)] < 110: continue
            z = ez - 1 / c
            if z > Z[y, x]: Z[y, x] = z


@nb.njit(cache=True, fastmath=True)
def _shine(P, n, L, Z, D, bias, out, two):
    """light at the points P of a plane with the normal n. two = how much of the light from behind comes through the paper"""
    H, W = Z.shape[1:]; k = n[0] * P[0, 0] + n[1] * P[0, 1] + n[2] * P[0, 2]
    for i in range(len(P)):
        px, py, pz = P[i]; o0 = o1 = o2 = 0.
        for l in range(len(L)):
            lx, ly, lz, R = L[l, 0], L[l, 1], L[l, 2], L[l, 3]; dx, dy, dz = lx - px, ly - py, lz - pz; r = math.sqrt(dx * dx + dy * dy + dz * dz); nd = (n[0] * dx + n[1] * dy + n[2] * dz) / r; g = nd / (dz / r)
            if g <= 0: g = -g * two
            if g <= 1e-4: continue
            g = min(g, 3.6); f = lz / (lz - pz); sx = lx + (px - lx) * f; sy = ly + (py - ly) * f; hit = 0; zs = 0.; rm = R * 330.
            for j in range(0, 16, 2):
                x = int((sx + D[j, 0] * rm - X0) / CELL); y = int((sy + D[j, 1] * rm - Y0) / CELL)
                if x < 0 or y < 0 or x >= W or y >= H: continue
                z = Z[l, y, x]
                if z <= -900: continue
                qx, qy = X0 + (x + .5) * CELL, Y0 + (y + .5) * CELL; m = n[0] * (lx - qx) + n[1] * (ly - qy) + n[2] * lz; zp = (k - n[0] * qx - n[1] * qy) / m * lz if abs(m) > 1. else pz
                if z > min(zp, pz + 400.) + bias and z > pz + bias * .5: hit += 1; zs += z
            vis = 1.
            if hit:
                rr = max(CELL * .8, R * (zs / hit - pz) * f); b = 0
                for j in range(16):
                    x = int((sx + D[j, 0] * rr - X0) / CELL); y = int((sy + D[j, 1] * rr - Y0) / CELL)
                    if x < 0 or y < 0 or x >= W or y >= H: continue
                    z = Z[l, y, x]
                    if z <= -900: continue
                    qx, qy = X0 + (x + .5) * CELL, Y0 + (y + .5) * CELL; m = n[0] * (lx - qx) + n[1] * (ly - qy) + n[2] * lz; zp = (k - n[0] * qx - n[1] * qy) / m * lz if abs(m) > 1. else pz
                    if z > min(zp, pz + 400.) + bias and z > pz + bias * .5: b += 1
                vis = 1 - b / 16
            o0 += L[l, 4] * g * vis; o1 += L[l, 5] * g * vis; o2 += L[l, 6] * g * vis
        out[i, 0] = o0; out[i, 1] = o1; out[i, 2] = o2


@nb.njit(cache=True, fastmath=True)
def _paint(im, ZB, G, B, tex, al, q, lm, w, h, em, glow, eps):
    """lay one piece into the picture. ZB = distance of what is already there, lm = the light on it (coarse grid), em = what shines by itself"""
    th, tw = al.shape; nv, nu = lm.shape[:2]; has = em.shape == al.shape
    for y in range(B[1], B[3]):
        for x in range(B[0], B[2]):
            c = G[2, 0] * x + G[2, 1] * y + G[2, 2]
            if c < 1e-9: continue
            d = 1 / c
            if d > ZB[y, x] + eps: continue
            uu = (G[0, 0] * x + G[0, 1] * y + G[0, 2]) * d; vv = (G[1, 0] * x + G[1, 1] * y + G[1, 2]) * d; u = uu * q - .5; v = vv * q - .5
            if u <= -1 or v <= -1 or u >= tw or v >= th: continue
            i, j = int(math.floor(u)), int(math.floor(v)); fu, fv = u - i, v - j; a = 0.; t0 = t1 = t2 = 0.; m = 0.
            for dj, wj in ((0, 1 - fv), (1, fv)):
                jj = j + dj
                if jj < 0 or jj >= th: continue
                for di, wi in ((0, 1 - fu), (1, fu)):
                    ii = i + di
                    if ii < 0 or ii >= tw: continue
                    k = wi * wj * al[jj, ii]; a += k; t0 += k * tex[jj, ii, 0]; t1 += k * tex[jj, ii, 1]; t2 += k * tex[jj, ii, 2]
                    if has: m += k * em[jj, ii]
            if a < 2.: continue
            t0 /= a; t1 /= a; t2 /= a; m = m / a / 255. if has else 0.; a /= 255.; lu = min(max(uu / w * nu - .5, 0.), nu - 1.001); lv = min(max(vv / h * nv - .5, 0.), nv - 1.001); i, j = int(lu), int(lv); fu, fv = lu - i, lv - j
            i1 = min(i + 1, nu - 1); j1 = min(j + 1, nv - 1); e0 = (lm[j, i, 0] * (1 - fu) + lm[j, i1, 0] * fu) * (1 - fv) + (lm[j1, i, 0] * (1 - fu) + lm[j1, i1, 0] * fu) * fv; e1 = (lm[j, i, 1] * (1 - fu) + lm[j, i1, 1] * fu) * (1 - fv) + (lm[j1, i, 1] * (1 - fu) + lm[j1, i1, 1] * fu) * fv; e2 = (lm[j, i, 2] * (1 - fu) + lm[j, i1, 2] * fu) * (1 - fv) + (lm[j1, i, 2] * (1 - fu) + lm[j1, i1, 2] * fu) * fv
            for k, t, e in ((0, t0, e0), (1, t1, e1), (2, t2, e2)):
                z = t * (e * (1 - m) + glow * m)
                if z > 200: z = 200 + 50 * (1 - math.exp(-(z - 200) / 50))          # bright paper rolls off as it does in the camera, it never clips
                im[y, x, k] = im[y, x, k] * (1 - a) + min(255., z) * a
            if a > .5: ZB[y, x] = min(ZB[y, x], d)


# ---------------------------------------------------------------- cards
NONE = np.zeros((1, 1), np.uint8)
class Card:
    """a flat piece of w x h units. front/back = BGR pictures, al = shape (0..255), em = shines by itself, birth = when a pixel grows (0..255), q = picture pixels per unit"""
    M = 3
    def __init__(s, w, h, q=2., front=None, back=None):
        s.w, s.h, s.q = float(w), float(h), q; s.W, s.H = int(round((w + 2 * s.M) * q)), int(round((h + 2 * s.M) * q)); g = lambda c, d: np.full((s.H, s.W, 3), d, np.uint8) if c is None else c; s.front, s.back = g(front, (178, 175, 172)), g(back, DARK); s.al = np.zeros((s.H, s.W), np.uint8); s.em = s.birth = None; s.rect(0, 0, w, h); s._l = {}
    def p(s, pts): """units -> picture pixels"""; return (np.asarray(pts, float) + s.M) * s.q
    def rect(s, x0, y0, x1, y1, v=255): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v)
    def poly(s, pts, v=255, on=None): cv2.fillPoly(s.al if on is None else on, [np.round(s.p(pts) * 16 - 8).astype(np.int32)], v, cv2.LINE_AA, 4)
    def disc(s, x, y, r, v=255, on=None, ry=None): a = np.linspace(0, 2 * math.pi, 48, endpoint=False); s.poly(np.stack([x + r * np.cos(a), y + (ry or r) * np.sin(a)], 1), v, on)
    def shine(s, pts, v=255):
        if s.em is None: s.em = np.zeros((s.H, s.W), np.uint8)
        s.poly(pts, v, s.em)
    def part(s, y0, y1):
        """the same card between two heights: a leaf that bends is laid in strips"""
        k = ('part', y0, y1)
        if k not in s._l: a, b = (int(round((y + s.M) * s.q)) for y in (y0, y1)); m = int(round(s.M * s.q)); a, b = max(0, a - m), min(s.H, b + m); c = Card(s.w, (b - a) / s.q - 2 * s.M, s.q, s.front[a:b], s.back[a:b]); c.al = s.al[a:b].copy(); c.al[:max(0, m - 1)] = 0 if y0 > 0 else c.al[:max(0, m - 1)]; c.al[len(c.al) - m + 1:] = 0 if y1 < s.h else c.al[len(c.al) - m + 1:]; s._l[k] = c
        return s._l[k]
    def level(s, k):
        """a smaller copy for small pictures. k = picture pixels per screen pixel"""
        i = int(np.clip(math.floor(math.log2(max(k, 1e-3)) + .35), 0, 5))
        if i not in s._l:
            if i == 0: s._l[0] = (s.front, s.back, s.al, s.q, NONE if s.em is None else s.em, s.birth)
            else: n = (max(2, s.W >> i), max(2, s.H >> i)); a = s.al.astype(np.float32)[..., None] / 255 + 1e-4; r = lambda c, f=cv2.INTER_AREA: cv2.resize(c, n, interpolation=f); z = lambda c: (r(c.astype(np.float32) * a) / r(a)[..., None]).clip(0, 255).astype(np.uint8); s._l[i] = (z(s.front), z(s.back), r(s.al), s.q * n[0] / s.W, NONE if s.em is None else r(s.em), None if s.birth is None else r(s.birth, cv2.INTER_NEAREST))
        return s._l[i]


class Piece:
    __slots__ = ('c', 'O', 'U', 'V', 'n', 'glow', 'grow', 'edge', 'cast', 'lm', 'order', 'two', 'gain')
    def __init__(s, c, O, U, V, glow=0., edge=(150, 148, 146), cast=True, order=0., two=.10, grow=None, gain=1.):
        m = c.M; s.c = c; s.U, s.V = np.array(U, float), np.array(V, float); s.O = np.array(O, float) - m * (s.U + s.V); n = np.cross(s.U, s.V); s.n = n / (np.linalg.norm(n) + 1e-9); s.glow, s.edge, s.cast, s.order, s.two, s.grow, s.gain = glow, edge, cast, order, two, grow, gain      # x right, y down, z out: U = x, V = y gives n = +z, the front looks at us
    def size(s): m = s.c.M; return s.c.w + 2 * m, s.c.h + 2 * m
    def tex(s, k):
        fr, bk, al, q, em, birth = s.c.level(k)
        if s.grow is not None and birth is not None: al = (al * np.clip((s.grow * 262. - birth) / 10., 0, 1)).astype(np.uint8)
        return fr, bk, al, q, em


class Scene:
    """S = Scene(); S.put(card, O, U, V); S.hole(x0, y0, x1, y1); S.light(eye); S.draw(im, M, eye): M = board units -> picture (3x3)"""
    TH = 4.2                                                                # how thick the board's skin is
    def __init__(s, L=None): s.L = lamps() if L is None else L; s.P, s.holes = [], []; s.Z = s.live = s.bl = None; s.dim = 1.
    def put(s, c, O, U, V, **k): p = Piece(c, O, U, V, **k); s.P.append(p); return p
    def hole(s, *q): """a dark opening in the board, any outline"""; s.holes.append(np.array(q[0], float) if len(q) == 1 else np.array([(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])], float))
    def shade(s, X, e):
        """his real shadow and the real falloff of the room, measured on the live picture: live = (map, board units -> its pixels)"""
        if s.live is None: return e
        r, A = s.live; q = (X[:, :2] @ A[:2, :2].T + A[:2, 2]).astype(np.float32); return e * cv2.remap(r, q[:, 0][:, None], q[:, 1][:, None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 1)
    def light(s, eye, step=11., board=None):
        """shadow maps, then the light on every piece and on the board (board = x0, y0, x1, y1)"""
        n = len(s.L); s.Z = np.full((n, MH, MW), -999., np.float32); T = np.array([[1 / CELL, 0, -X0 / CELL], [0, 1 / CELL, -Y0 / CELL], [0, 0, 1.]])
        for p in s.P:
            if not p.cast: continue
            al, q = p.tex(CELL * p.c.q * .5)[2:4]; w, h = p.size()
            for i in range(n): G, A = _G(p.O, p.U, p.V, s.L[i, :3], T); B = _box(A, w, h, MW, MH); _cast(s.Z[i], G, B, s.L[i, 2], al, q)
        for p in s.P:
            w, h = p.size(); nu, nv = max(2, int(w / step)), max(2, int(h / step)); u, v = np.meshgrid((np.arange(nu) + .5) / nu * w, (np.arange(nv) + .5) / nv * h); X = p.O + u.reshape(-1, 1) * p.U + v.reshape(-1, 1) * p.V; f = 1. if p.n @ (np.asarray(eye) - p.O) > 0 else -1.; o = np.empty((len(X), 3)); _shine(X, p.n * f, s.L, s.Z, _d, 6., o, p.two); o = s.shade(X, o) * s.dim * p.gain; p.lm = cv2.blur(o.reshape(nv, nu, 3).astype(np.float32), (3, 3), borderType=cv2.BORDER_REPLICATE)
        if board is not None:
            x0, y0, x1, y1 = board; g = step * 1.4; nu, nv = int((x1 - x0) / g), int((y1 - y0) / g); u, v = np.meshgrid(x0 + (np.arange(nu) + .5) * (x1 - x0) / nu, y0 + (np.arange(nv) + .5) * (y1 - y0) / nv); X = np.stack([u.ravel(), v.ravel(), np.zeros(nu * nv)], 1); o = np.empty((len(X), 3)); _shine(X, np.array((0., 0., 1.)), s.L, s.Z, _d, 5., o, 0.); e = cv2.blur(o.reshape(nv, nu, 3).astype(np.float32), (3, 3)); e[0] = e[-1] = 1; e[:, 0] = e[:, -1] = 1; s.bl = (np.minimum(e, 1.) ** .62, board)          # white paper all round throws light back into the shadows
        return s
    def draw(s, im, M, eye):
        """im = float32 BGR picture with the real board in it"""
        H, W = im.shape[:2]; eye = np.asarray(eye, float); M = np.asarray(M, float); k = math.sqrt(abs(np.linalg.det(M[:2, :2]))); ZB = np.full((H, W), 1e9, np.float32)
        if s.bl is not None:                                                # the real board gets darker, that is all
            e, (x0, y0, x1, y1) = s.bl; h, w = e.shape[:2]; A = M @ np.array([[(x1 - x0) / w, 0, x0 + .5 * (x1 - x0) / w], [0, (y1 - y0) / h, y0 + .5 * (y1 - y0) / h], [0, 0, 1]]); im *= cv2.warpAffine(e, np.float32(A[:2]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = lambda q: np.asarray(q, float) @ M[:2, :2].T + M[:2, 2]; low = lambda q, z: np.asarray(q, float) + (np.asarray(q, float) - eye[:2]) * z / (eye[2] - z)
        def fill(q, col):
            q = m(q); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (W, H))
            if x1 > x0 and y1 > y0: a = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(a, [np.round((q - (x0, y0)) * 16 - 8).astype(np.int32)], 255, cv2.LINE_AA, 4); a = a[..., None].astype(np.float32) / 255; r = im[y0:y1, x0:x1]; r[:] = r * (1 - a) + np.float32(col) * a
        for q in s.holes:                                                   # the cut: a pale lip where the board is thick, dark behind it
            fill(q, np.array((118, 116, 115)) * s.dim); d = low(q, -s.TH); o = q.mean(0); inner = np.where((d - q) * np.sign(o - q) > 0, d, q); fill(inner, np.array((15, 12, 10)) * min(1, s.dim + .3))
        for p in sorted(s.P, key=lambda p: p.order):
            w, h = p.size(); f = p.n @ (eye - p.O) > 0; G, A = _G(p.O, p.U, p.V, eye, M); c = A @ (w / 2, h / 2, 1.)
            if not G.any() or c[2] < 1: continue
            fr, bk, al, q, em = p.tex(p.c.q / max(1e-3, k * eye[2] / c[2])); t = fr if f else bk
            if p.edge is not None:
                O = p.O - p.n * (s.TH if f else -s.TH); G2, A2 = _G(O, p.U, p.V, eye, M)
                if G2.any(): _paint(im, ZB, G2, _box(A2, w, h, W, H), np.broadcast_to(np.uint8(p.edge), t.shape).copy(), al, q, p.lm, w, h, NONE, 0., .5)
            _paint(im, ZB, G, _box(A, w, h, W, H), t, al, q, p.lm, w, h, em, p.glow, 1.5)
        s.ZB = ZB; return im
    def see(s, X, M, eye): """points in space -> picture"""; X = np.asarray(X, float).reshape(-1, 3); p = X[:, :2] + (X[:, :2] - np.asarray(eye)[:2]) * (X[:, 2:] / (eye[2] - X[:, 2:])); return p @ np.asarray(M)[:2, :2].T + np.asarray(M)[:2, 2]


# ---------------------------------------------------------------- hinges and paper time
UX, UY, UZ = np.eye(3)
def A(p): """direction of a leaf hinged on a horizontal line of the board: 0 = flat, hanging down, 90 = the ground, 180 = up against the board (radians)"""; return np.array((0., math.cos(p), math.sin(p)))
def tip(v, a): """turn a direction or an offset round a horizontal line, top towards us (radians)"""; v = np.asarray(v, float); return np.array((v[0], v[1] * math.cos(a) + v[2] * math.sin(a), -v[1] * math.sin(a) + v[2] * math.cos(a)))
def fold(t, d=.34, over=.10, w=13.):
    """0 -> 1 like stiff paper: gone at once, a little too far, a soft settle"""
    if t <= 0: return 0.
    return 1 - math.exp(-t / d * 3.1) * (math.cos(w * t) + .32 * math.sin(w * t)) * 1. if over > 0 else 1 - math.exp(-t / d * 4)
def slap(t, d=.30, back=.085):
    """0 -> 1 for a flap that is thrown against the board: a short dip first, faster and faster, it hits and bounces off twice"""
    if t <= 0: return 0.
    u = t / d
    if u < .30: return -.045 * math.sin(u / .30 * math.pi)
    if u < 1: return ((u - .30) / .70) ** 2.1
    b = t - d; return 1 - back * abs(math.sin(b * 11.)) * math.exp(-b * 7.)


# ---------------------------------------------------------------- paper cut from the real board, drawn with his real pen
class Kit:
    """bare = picture of the empty board to cut paper from (BGR), pool = his real strokes (marker.Stroke)"""
    def __init__(s, bare, pool): s.bare, s.pool = bare, sorted(pool, key=lambda k: k.L); import marker; s.K = marker; s.q = 2.
    def card(s, w, h, seed=0, dark=False, q=None, clear=False):
        """q = picture pixels per unit (Kit.q); raise it for a close-up"""
        q = q or s.q; r = np.random.default_rng(seed); m = Card.M; W, H = int(round((w + 2 * m) * q)), int(round((h + 2 * m) * q)); bh, bw = s.bare.shape[:2]; x, y = int(r.integers(0, max(1, bw - w - 8))), int(r.integers(0, max(1, bh - h - 8))); f = cv2.resize(s.bare[y:y + int(h) + 6, x:x + int(w) + 6], (W, H), interpolation=cv2.INTER_CUBIC)
        n = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 2 + 1, W // 2 + 1)), (0, 0), .8), (W, H)); b = (np.float32(DARK) + n[..., None] * 2.2).clip(0, 255).astype(np.uint8); c = Card(w, h, q, front=b if dark else f.copy(), back=b.copy())
        if clear: c.al[:] = 0
        return c
    def line(s, c, pts, w=.95, seed=0, chalk=False, col=WH, a=1., back=False, tint=None, both=False):
        q = np.asarray(pts, float); L = np.hypot(*np.diff(q, axis=0).T).sum(); k = [z for z in s.pool if z.L > L * .55] or s.pool[-1:]; k = k[abs(int(seed)) % min(3, len(k))]; q = s.K.resample(q, 3.); u = np.linspace(0, 1, len(q)); r = np.random.default_rng(abs(int(seed)) + 5)
        if len(q) > 4: q = q + s.K.normals(q) * (r.uniform(.6, 1.5) * np.sin(u * r.uniform(3, 6) + r.uniform(0, 6)) * min(1, L / 60))[:, None]
        for t in ((c.front, c.back) if both else (c.back,) if back else (c.front,)): s.K.coat(t, c.p(q), k, c.q, w, day=0. if chalk or back else 1., col=col, a=a, tint=tint)
        return c
    def fill(s, c, pts, col, back=False, both=False):
        for t in ((c.front, c.back) if both else (c.back,) if back else (c.front,)): cv2.fillPoly(t, [np.round(c.p(pts) * 16 - 8).astype(np.int32)], tuple(int(v) for v in col), cv2.LINE_AA, 4)
        return c
def box(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def ring(x, y, r, a0=0., a1=360., n=40, ry=None): t = np.radians(np.linspace(a0, a1, n)); return np.stack([x + r * np.cos(t), y + (ry or r) * np.sin(t)], 1)
