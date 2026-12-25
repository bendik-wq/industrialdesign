"""coverlet: a cloth whose length is a number. Real cloth (points and threads, many small steps) falls over a sleeper, drags, slides off, goes down a drain or is knitted row by row; the pen draws it. How-to: coverlet.md

    S = Sim(length=1.5)                      # 1 = exactly as long as the sleeper
    S.run(3, body=lambda t: sleeper(t), each=lambda s, t: ..., name='cv_fall')      -> $LF/sims/cv_fall.npz
    k = take('cv_fall'); P = k.at(t)          # its points now -> B.item('cv_blanket', verts=P)
Units: the sleeper's head is 2 wide. x right, y away from us (his soles are at 0, his crown at 9.6), z up from the mattress."""
import math, os, sys
import numpy as np
from numba import njit
LF = os.environ.get('LF', '.'); HERE = os.path.dirname(os.path.abspath(__file__)); F = (lambda a, b: int(a) / int(b))(*os.environ.get('FPS', '24000/1001').split('/'))
TALL = 10.3; NU, NV = 49, 113; WIDE = 7.4; CHIN = 7.45; FS, FX, SPREAD = 1.25, .66, .06                         # TALL = from his chin over belly and feet to the tips of his toes. FS = size of his feet. The grid: NU threads across, NV rows from chin to hem
BED = (3.05, -.62, 10.9, -1.05)                                               # mattress: half width, front, back, underside (its top is 0)

def capsules(parts):
    """[(a, b, ra, rb)] -> array (n, 8)"""; return np.array([[*a, *b, ra, rb] for a, b, ra, rb in parts], float)

@njit(cache=True, fastmath=True)
def _step(X, V, W, C0, C1, sub, dt, g, drag, Lu, Lv, bed, floor, mu, th, stiffb, act, pin, pinx, sag, air):
    nv, nu = X.shape[0], X.shape[1]; h = dt / sub; P = X.copy(); nc = len(C0); C = C0.copy(); hc = np.zeros(nc)
    for s in range(sub):
        f = (s + 1.) / sub
        for i in range(nc):
            for k in range(8): C[i, k] = C0[i, k] + (C1[i, k] - C0[i, k]) * f
        for a in range(nv):
            for b in range(nu):
                for k in range(3): P[a, b, k] = X[a, b, k]
                if W[a, b] == 0.: continue
                V[a, b, 2] -= g * h
                for k in range(3): V[a, b, k] *= 1 - drag * h
                if air > 0 and 0 < a < nv - 1 and 0 < b < nu - 1:             # air: a falling cloth has to push it away, so it sails
                    ux, uy, uz = X[a, b + 1, 0] - X[a, b - 1, 0], X[a, b + 1, 1] - X[a, b - 1, 1], X[a, b + 1, 2] - X[a, b - 1, 2]; vx, vy, vz = X[a + 1, b, 0] - X[a - 1, b, 0], X[a + 1, b, 1] - X[a - 1, b, 1], X[a + 1, b, 2] - X[a - 1, b, 2]
                    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx; q = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx /= q; ny /= q; nz /= q; d = (V[a, b, 0] * nx + V[a, b, 1] * ny + V[a, b, 2] * nz); d = d * min(1., air * h * (1 + abs(d) * .25)); V[a, b, 0] -= d * nx; V[a, b, 1] -= d * ny; V[a, b, 2] -= d * nz
                for k in range(3): X[a, b, k] += V[a, b, k] * h
        for it in range(3):
            for kind in range(6):
                da, db = ((1, 0), (0, 1), (1, 1), (1, -1), (2, 0), (0, 2))[kind]
                kk = (1., 1., .35, .35, stiffb, stiffb)[kind]
                for _ in range(1):
                    for a in range(nv - da):
                        for b in range(nu):
                            aa, bb = (nv - da - 1 - a, nu - 1 - b) if it % 2 == 1 else (a, b)      # there and back, so that no side is preferred
                            if bb + db < 0 or bb + db >= nu or bb < 0: continue
                            c, e = aa + da, bb + db
                            if act[aa, bb] == 0 or act[c, e] == 0: continue
                            w0, w1 = W[aa, bb], W[c, e]
                            if w0 + w1 == 0.: continue
                            dx, dy, dz = X[c, e, 0] - X[aa, bb, 0], X[c, e, 1] - X[aa, bb, 1], X[c, e, 2] - X[aa, bb, 2]; L = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; r = math.sqrt((da * Lv[aa]) ** 2 + (db * Lu) ** 2); k_ = kk
                            if kind >= 4:
                                if L > r: continue                          # it may fold, it does not want to fold sharply
                            elif L < r: k_ = kk * sag
                            q = k_ * (L - r) / L / (w0 + w1); X[aa, bb, 0] += w0 * q * dx; X[aa, bb, 1] += w0 * q * dy; X[aa, bb, 2] += w0 * q * dz; X[c, e, 0] -= w1 * q * dx; X[c, e, 1] -= w1 * q * dy; X[c, e, 2] -= w1 * q * dz
            for a in range(nv):
                for b in range(nu):
                    if W[a, b] == 0.:
                        continue
                    x, y, z = X[a, b]; px, py, pz = P[a, b]
                    for i in range(nc):
                        ax, ay, az, bx, by, bz, ra, rb = C[i]; ex, ey, ez = bx - ax, by - ay, bz - az; l2 = ex * ex + ey * ey + ez * ez + 1e-12; t = ((x - ax) * ex + (y - ay) * ey + (z - az) * ez) / l2; t = min(1., max(0., t)); r = ra + (rb - ra) * t + th; dx, dy, dz = x - ax - ex * t, y - ay - ey * t, z - az - ez * t; d2 = dx * dx + dy * dy + dz * dz
                        if d2 < r * r:
                            d = math.sqrt(d2) + 1e-9; n0, n1, n2 = dx / d, dy / d, dz / d; q = r - d; x += n0 * q; y += n1 * q; z += n2 * q
                            c0 = [0., 0., 0.]                                  # the body moves: cloth is dragged along by it
                            for k in range(3): c0[k] = ((C1[i, k] - C0[i, k]) * (1 - t) + (C1[i, k + 3] - C0[i, k + 3]) * t) / sub
                            mx, my, mz = x - px - c0[0], y - py - c0[1], z - pz - c0[2]; mn = mx * n0 + my * n1 + mz * n2; mx -= mn * n0; my -= mn * n1; mz -= mn * n2; m = math.sqrt(mx * mx + my * my + mz * mz) + 1e-12; k_ = min(1., mu * max(q, .0012) / m); x -= mx * k_; y -= my * k_; z -= mz * k_
                    hw, y0, y1, z0 = bed; R = .16                              # the mattress: a box with round edges
                    qx, qy = abs(x) - (hw - R), max(y0 + R - y, y - (y1 - R)); qz = max(z + R, (z0 + R) - z); 
                    if qx < R + th and qy < R + th and qz < R + th:
                        ox, oy, oz = max(qx, 0.), max(qy, 0.), max(qz, 0.); d = math.sqrt(ox * ox + oy * oy + oz * oz); sx = 1. if x > 0 else -1.; sy = -1. if y0 + R - y > y - (y1 - R) else 1.; sz = 1. if z + R > z0 + R - z else -1.
                        if d > 1e-9: n0, n1, n2 = sx * ox / d, sy * oy / d, sz * oz / d; q = R + th - d
                        elif qz >= qy and qz >= qx: n0, n1, n2 = 0., 0., sz; q = R + th - qz
                        elif qy >= qx: n0, n1, n2 = 0., sy, 0.; q = R + th - qy
                        else: n0, n1, n2 = sx, 0., 0.; q = R + th - qx
                        if q > 0: x += n0 * q; y += n1 * q; z += n2 * q; mx, my, mz = x - px, y - py, z - pz; mn = mx * n0 + my * n1 + mz * n2; mx -= mn * n0; my -= mn * n1; mz -= mn * n2; m = math.sqrt(mx * mx + my * my + mz * mz) + 1e-12; k_ = min(1., mu * max(q, .0012) / m); x -= mx * k_; y -= my * k_; z -= mz * k_
                    if z < floor + th: q = floor + th - z; z = floor + th; mx, my = x - px, y - py; m = math.sqrt(mx * mx + my * my) + 1e-12; k_ = min(1., mu * max(q, .0012) / m); x -= mx * k_; y -= my * k_
                    X[a, b, 0], X[a, b, 1], X[a, b, 2] = x, y, z
            for i in range(len(pin)):
                a, b, k_ = int(pin[i, 0]), int(pin[i, 1]), pin[i, 2]
                for k in range(3): X[a, b, k] += (pinx[i, k] - X[a, b, k]) * k_
        for a in range(nv):
            for b in range(nu):
                for k in range(3): V[a, b, k] = (X[a, b, k] - P[a, b, k]) / h
                v = math.sqrt(V[a, b, 0] ** 2 + V[a, b, 1] ** 2 + V[a, b, 2] ** 2)
                if v > 40.: V[a, b] *= 40. / v

class Sim:
    """a blanket. length: 1 = as long as he is. Rows run from the chin edge (row 0) to the hem (row NV - 1)"""
    def __init__(s, length=1., g=26., drag=1.2, mu=.35, bend=.06, sag=.12, air=2., floor=-3.3, sub=14, top=CHIN, z=3.2):
        s.L = length * TALL; s.Lu, s.Lv = WIDE / (NU - 1), np.full(NV, s.L / (NV - 1)); s.g, s.drag, s.mu, s.bend, s.sag, s.air, s.floor, s.sub = g, drag, mu, bend, sag, air, floor, sub
        u = np.linspace(-WIDE / 2, WIDE / 2, NU); v = np.linspace(0, s.L, NV); s.X = np.stack([np.repeat(u[None], NV, 0), top - np.repeat(v[:, None], NU, 1), np.full((NV, NU), float(z))], -1); s.V = s.X * 0; s.W = np.ones((NV, NU)); s.act = np.ones((NV, NU), np.int8); s.pin = {}; s.th = .045
    def hold(s, a, b, p, k=1.): """this point is held at p (k < 1 softly)"""; s.pin[a, b] = (*map(float, p), k)
    def free(s, *ab): s.pin = {k: v for k, v in s.pin.items() if ab and k not in ab}
    def run(s, sec, body, each=None, name=None, pre=0., rate=1, t0=0.):
        """pre: seconds that are computed before the scene starts. rate: more steps for fast things"""
        o = []; dt = 1 / F / rate; n = round((sec + pre) * F * rate); c0 = body(t0 - pre)
        for i in range(n + 1):
            t = t0 - pre + i * dt
            if each: each(s, t)
            c1 = body(t); pin = np.array([(a, b, v[3]) for (a, b), v in s.pin.items()], float).reshape(-1, 3); px = np.array([v[:3] for v in s.pin.values()], float).reshape(-1, 3)
            _step(s.X, s.V, s.W, c0, c1, s.sub, dt, s.g, s.drag, s.Lu, s.Lv, np.array(BED), s.floor, s.mu, s.th, s.bend, s.act, pin, px, s.sag, s.air); c0 = c1
            if t >= t0 - 1e-6 and i % rate == 0: o.append(s.X.astype(np.float32).copy())
        o = np.array(o)
        if name: s.name = name; os.makedirs(LF + '/sims', exist_ok=True); np.savez_compressed(f'{LF}/sims/{name}.npz', X=o.astype(np.float16))
        return o

def ez(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def feet_pose(roll=0., spread=SPREAD, rub=0., tug=0., lift=(0., 0.)):
    """where each foot stands: [(x, y, z of the heel, lean)], left of the picture first. roll 1 = he lies on his side, one foot on the other, toes to the right"""
    o = []
    for j, s in enumerate((-1, 1)):
        a = np.array((s * FX * (1 - .35 * rub), tug, .04 + lift[j], s * spread - s * .30 * rub)); b = np.array(((-1.15, -.05, 1.12, 1.16), (-1.05, .12, .24, 1.36))[j], float); o.append(a * (1 - roll) + b * roll + np.array((0, 0, .75 * math.sin(math.pi * roll) * (j == 0), 0)))
    return o
def sleeper(breath=0., roll=0., spread=SPREAD, feet=True, tug=0., skin=.03):
    """what the cloth lies on: feet, legs, belly, chest, shoulders. roll 0 = on his back, 1 = on his side (he turns to the right of the picture)"""
    b = .07 * breath; k = FS; o = []; r = roll; L = lambda p, q: tuple(np.array(p, float) * (1 - r) + np.array(q, float) * r)
    def add(p, q, ra, rb): o.append((p, q, ra + skin, rb + skin))
    for j, (s, (fx, fy, fz, t)) in enumerate(zip((-1, 1), feet_pose(r, spread, tug=tug))):
        st, ct = math.sin(t), math.cos(t); f = lambda u, v, w=.33: (fx + k * (ct * u + st * v), fy + w * k, fz + k * (-st * u + ct * v))
        if feet: add(f(0, .40), f(s * -.02, 1.3), .34 * k, .36 * k); add(f(s * -.31, 1.55), f(s * -.29, 1.82), .24 * k, .24 * k); add(f(s * -.10, 1.70), f(s * .16, 1.66), .22 * k, .20 * k); add(f(s * .28, 1.52), f(s * .47, 1.30), .18 * k, .17 * k); add(f(s * .30, 1.05), f(s * .43, 1.20), .20 * k, .20 * k)
        kn = L((s * FX * .92, 2.9, .50), ((-.5, 3.1, 1.35), (-.2, 2.9, .5))[j]); hp = L((s * FX * .72, 5.0, .62), ((-.1, 5.2, 1.35), (0., 5.2, .7))[j]); add((fx, fy + .55, fz + .38), kn, .30, .46); add(kn, hp, .46, .66)
    add(L((-.35, 5.0, .66 + b), (-.1, 5.4, .95 + b)), L((.35, 5.0, .66 + b), (.1, 5.4, 1.2 + b)), .92, .92); add(L((-.2, 5.7, .78 + b), (-.1, 6.0, .95 + b)), L((.2, 5.7, .78 + b), (.1, 6.0, 1.15 + b)), 1.13 + b, 1.13 + b); add(L((0, 6.7, .60), (0, 6.8, 1.0)), L((0, 7.3, .50), (0, 7.4, 1.0)), .95, .78); add(L((-1.25, 7.5, .45), (-.25, 7.6, 1.55)), L((1.25, 7.5, .45), (.0, 7.6, .5)), .46, .46)
    return capsules(o)
def even_hem(P, rows=34, n=26):
    """a heavy hem hangs even: over the last rows the small dents across the cloth are ironed out"""
    P = P.copy(); w = (np.clip((np.arange(NV) - (NV - rows)) / (rows * .6), 0, 1))[:, None, None]; Q = P.copy()
    for _ in range(n): Q[:, 2:-2] = (Q[:, :-4] + 2 * Q[:, 1:-3] + 2 * Q[:, 2:-2] + 2 * Q[:, 3:-1] + Q[:, 4:]) / 8
    return P * (1 - w) + Q * w
class Take:
    def __init__(s, name): s.X = np.load(f'{LF}/sims/{name}.npz')['X']; s.n = len(s.X); s.len = (s.n - 1) / F
    def at(s, t): f = min(s.n - 1.001, max(0., t * F)); a = int(f); u = f - a; return (s.X[a].astype(float) * (1 - u) + s.X[a + 1].astype(float) * u) if s.n > 1 else s.X[0].astype(float)
_K = {}
def take(name):
    if name not in _K: _K[name] = Take(name)
    return _K[name]
def soft(P, n=1):
    """a pen does not draw every thread: the finished cloth a little smoother"""
    for _ in range(n): Q = P.copy(); Q[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25; R = Q.copy(); R[:, 1:-1] = Q[:, 1:-1] * .5 + (Q[:, :-2] + Q[:, 2:]) * .25; P = R
    return P
# ---------------------------------------------------------------- drawing the sleeper (needs the engine; not used by the bakes)
_H = ('head', 'ear', 'nose', 'eye', 'pupil', 'lid', 'lidline', 'shut', 'brow', 'mouth', 'tongue'); HEAD = np.array((0, 8.72, 1.62))
def _tools():
    for p in ('/../longform', '/../longform/sims', '/../reels_motion'): sys.path.append(HERE + p) if HERE + p not in sys.path else None
    import blend_ink as B, giant_ink as G, giant_ink_parts as P, coverlet_parts as Q, motion as M; return B, G, P, Q, M
SKIN, INK = (232., 240., 242.), (24, 18, 14)                                 # face, hands and feet are light paper with dark lines. Never a black face with white eyes: that can be read as a caricature of people
def skin(items, paper=SKIN):
    for i in items: i['paper'], i['col'], i['pc'] = paper, INK, {}
    return items
def head_items(turn=0., nod=0., tilt=0., back=.70, at_=HEAD, cap_swing=0., cap_side=1., bowler=True, hat_up=0., dim=1., col=None, band=None, **face):
    """his head on the pillow. hat_up 0 = the bowler has slipped over his eyes, 1 = it sits. back = how far he lies back (pi / 2 = looks at the ceiling); face = the banker's own face words (lid, mouth, smile, brow, browz, gaze, lidc, jaw)"""
    B, G, P, Q, M = _tools(); down = 1 - hat_up; face = {**dict(lid=(1., 1.), mouth=0., smile=.2, hat=(0, -.20 * down, -.50 * down), hatr=(0, .42 * down, .05 * down)), **face}; lift = face.pop('must', 0.); face['must'] = 0.; R = P.banker(**face); mid = P.headframe(R['q'])[1]; X = P.rz(turn * .0) @ P.rx(-back + nod) @ P.rz(turn) @ P.ry(tilt); at_ = np.asarray(at_, float)
    kw = dict(pos=tuple(at_ - X @ mid), rot=X, dim=dim); see = hat_up > .3 or not bowler; o = skin(G.body(R, only=lambda n: n.split('_')[0] in (('head', 'ear', 'nose', 'lid', 'eye', 'lidline', 'shut', 'brow') if see else ('head', 'ear', 'nose')), **kw)) + skin(G.body(R, only=lambda n: n.split('_')[0] in (('mouth', 'pupil') if see else ('mouth',)), **kw), INK)
    if bowler: o += G.body(R, only=lambda n: n in ('hat', 'band0', 'band1'), **kw)
    c = Q.cap(cap_swing, cap_side); o.append(B.item('cv_must', pos=tuple(at_), rot=X, verts=np.concatenate([v for _, v in Q.must(lift)]), dim=dim, paper=INK, col=INK))
    if see: o.append(B.item('cv_monocle', pos=tuple(at_), rot=X, verts=np.concatenate(Q.monocle()), dim=dim, col=INK))
    if bowler: return o, (X, at_)
    o.append(B.item('cv_cap', pos=tuple(at_), rot=X, verts=np.concatenate([v for _, v in c]), dim=dim, pc=dict(band=band) if band else {})); return o, (X, at_)
def feet_items(spread=SPREAD, curl_r=(0,) * 5, curl_l=(0,) * 5, fan=0., rub=0., roll=0., lift=(0., 0.), tug=0., dim=1., col=None, w=1., shin=True):
    """both feet, soles to us. rub > 0: the left one lies over the right one. shin=False when his nightshirt is seen: it covers them"""
    B, G, P, Q, M = _tools(); o = []
    for (s, cu), (x, y, z, t) in zip(((-1, curl_l), (1, curl_r)), feet_pose(roll, spread, rub, tug, lift)): o.append(B.item('cv_foot', pos=(x, y, z), rot=P.ry(t), verts=np.concatenate([p for _, p in Q.foot(s, cu, fan)]) * FS, dim=dim, col=col or INK, w=w, paper=SKIN, hide=() if shin else ('shin',)))
    return o
def bed_items(dim=1., paper=None): B = _tools()[0]; return [B.item('cv_mattress', dim=dim, paper=paper), B.item('cv_pillow', dim=dim, paper=paper)]
BAND = (.13, .30)                                                            # the hem and its band, in units from the hem
def stripes(length, gap=1.03):
    """where the blanket has a stripe (0..1 along): one for every tenth of the sleeper, counted from the hem. So you can see how long it is"""
    L = length * TALL; return [1 - v / L for v in (*BAND[1:], *np.arange(1, 40) * gap) if v < L - .3]
def cloth_item(P, length=1., name=None, col=None, w=1.1, dim=1., paper=(34, 40, 24), smooth=1, thin=.5, off=0., **kw):
    B, G, _, Q, M = _tools(); P = soft(P, smooth); n = name or f'cv_b{round(length * 100)}'; up = np.cross(np.gradient(P, axis=1), -np.gradient(P, axis=0)); up = up / (np.linalg.norm(up, axis=-1, keepdims=True) + 1e-9); P = P + up * off; H = P + up * .035; o = [P.reshape(-1, 3)]
    for v in stripes(length): f = min(NV - 1.001, v * (NV - 1)); a = int(f); o.append(H[a] * (1 - f + a) + H[a + 1] * (f - a))
    return B.item(n, verts=np.concatenate(o), col=col or M.GRN, w=w, dim=dim, paper=paper, **kw)
def moth_items(P, length=1., only=None, col=None, dim=1., off=0.):
    """holes in the cloth: dark rounds that lie in it and go wherever it goes"""
    B, G, _, Q, M = _tools(); P = soft(P, 1); up = np.cross(np.gradient(P, axis=1), -np.gradient(P, axis=0)); up = up / (np.linalg.norm(up, axis=-1, keepdims=True) + 1e-9); H = P + up * (.13 + off); o = []
    for i in range(len(Q.HOLES)):
        q = Q.moth(i, length * TALL, WIDE); f, g = q[:, 0] * (NU - 1), q[:, 1] * (NV - 1); a, b = np.minimum(f.astype(int), NU - 2), np.minimum(g.astype(int), NV - 2); u, v = (f - a)[:, None], (g - b)[:, None]; o.append((H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v)
    return [B.item('cv_moths', verts=np.concatenate(o), col=col or M.GRN, dim=dim, w=.9)]
