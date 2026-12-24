"""How the little man of lab/climber.py moves: holds first, weight second, body last, and the heavy thing on his rope with physics of its own. Bakes one act to $LF/sims/cl_NAME.npz, which climber.Take reads as a pure function of time.
    a = Act('A', 4.4, 3.4)                                                  name, his height in world units, seconds
    a.hold('hr', 0, .9, hand_on(back, u, v, S))  a.hold('fl', ...)          what a hand or a foot stands on, and when. Between two holds it travels in an arc, opens, and closes on the next one
    a.carry(wall, ...)                                                      where hips and shoulders must be for that: the smoothest path that keeps the reaches possible. It leans over BEFORE a hand lets go, because the path is worked out for the whole act at once
    a.look((t, point), ...)  a.key('grit', (0, 0), (1, 1))                  head, face, anything else by hand
    a.save(rope=.., load=..)
Everything in world units and seconds."""
import math, os, sys
import numpy as np
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + '/../../lab', HERE + '/..', HERE + '/../../reels_motion') if p not in sys.path]
import climber_parts as P
from climber_parts import V3, unit, turn, aside, bent, grip, foot, rx, ry, rz
LF = os.environ.get('LF', '.'); FPS = 48000 / 1001; UP = V3(0, 0, 1.)
# ---------------------------------------------------------------- time
def io(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def soft(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
EASE = dict(io=io, soft=soft, lin=lambda x: np.clip(x, 0, 1), out=lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3, **{'in': lambda x: np.clip(x, 0, 1) ** 3}, fast=lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 5, back=lambda x: 1 + 2.4 * (np.clip(x, 0, 1) - 1) ** 3 + 1.4 * (np.clip(x, 0, 1) - 1) ** 2, step=lambda x: (np.asarray(x) >= 1) * 1.)
def through(t, keys):
    """values (numbers, points or 3x3 turns) through keys (time, value[, how it arrives])"""
    keys = sorted(keys, key=lambda k: k[0]); T = np.array([k[0] for k in keys]); v0 = np.asarray(keys[0][1], float); O = np.empty((len(t),) + v0.shape)
    for i, x in enumerate(t):
        j = int(np.searchsorted(T, x, 'right')) - 1
        if j < 0: O[i] = v0; continue
        if j >= len(keys) - 1: O[i] = keys[-1][1]; continue
        a, b = np.asarray(keys[j][1], float), np.asarray(keys[j + 1][1], float); e = float(EASE[keys[j + 1][2] if len(keys[j + 1]) > 2 else 'io']((x - T[j]) / (T[j + 1] - T[j]))); O[i] = bent(a, b, e) if v0.shape == (3, 3) else a + (b - a) * e
    return O
def spring(x, w=14., z=.55, v0=None):
    """what hangs on x and is always a little late: a damped spring that follows it (w = how stiff, radians a second; z = how much it is held back)"""
    x = np.asarray(x, float); y = np.empty_like(x); p = x[0].copy() if x.ndim > 1 else x[0]; v = np.zeros_like(p) if v0 is None else np.asarray(v0, float); n = 6; h = 1 / FPS / n
    for i in range(len(x)):
        for _ in range(n): v = v + h * (w * w * (x[i] - p) - 2 * z * w * v); p = p + h * v
        y[i] = p
    return y
def smooth(x, lam):
    """the smoothest line near x (least squares on its acceleration), lam in seconds: bends shorter than that go"""
    from scipy.linalg import solveh_banded
    x = np.asarray(x, float); n = len(x); k = (lam * FPS) ** 4; D = np.zeros((3, n)); d0 = np.ones(n); d1 = np.zeros(n); d2 = np.zeros(n)
    for i in range(1, n - 1):
        for a, ca in ((i - 1, 1.), (i, -2.), (i + 1, 1.)): d0[a] += k * ca * ca
        d1[i - 1] += k * -2.; d1[i] += k * -2.; d2[i - 1] += k
    D[2] = d0; D[1, 1:] = d1[:-1]; D[0, 2:] = d2[:-2]; return solveh_banded(D, x.reshape(n, -1)).reshape(x.shape)
# ---------------------------------------------------------------- holds: what a hand or a foot does on a real thing -> (wrist or ankle, turn, how closed the hand is)
def hand_on(face, u, v, S, lean=0., c=.42, lift=.30):
    """fingers over a brick edge at (u, v) of a real wall; lean turns the hand on the wall"""
    n, h = face.n, P.HAND * S; f = face.up * math.cos(lean) + face.x * math.sin(lean); return face.at(u, v) - f * .86 * h + n * lift * h, grip(f + n * -.12, -n), c
def palm_on(face, u, v, S, lean=0.): """a flat hand pushing on the wall"""; n, h = face.n, P.HAND * S; f = face.up * math.cos(lean) + face.x * math.sin(lean); return face.at(u, v) - f * .35 * h + n * .26 * h, grip(f, -n), .08
def hand_round(pipe, z, side, S, c=.62, at=None):
    """a hand that grips a real pipe at height z. side = the direction (world) in which the back of the hand looks"""
    h = P.HAND * S; a = pipe.a + pipe.d * ((z - pipe.a[2]) / pipe.d[2]); o = np.asarray(side, float); o = unit(o - pipe.d * (o @ pipe.d)); f = np.cross(pipe.d, o) * (1 if at is None else at); return a + o * (pipe.r + .24 * h) - f * .55 * h, grip(f + pipe.d * .15, -o), c
def hand_rope(p, d, back, S, thumb_up=True, side=1):
    """a fist round a rope that runs through p along d; back = where the knuckles look; side 1 his left hand, -1 his right"""
    h = P.HAND * S; d = unit(d); b = np.asarray(back, float); b = unit(b - d * (b @ d)); x = d * (-side if thumb_up else side); y = -b; z = np.cross(x, y); R = np.stack([x, y, z], 1); return p - R @ (V3(0, .22, .60) * h), R, .98
def sole_on(face, u, v, S, toe): """the whole sole flat against a wall (or a floor), toes along `toe` (world)"""; t = np.asarray(toe, float); return face.at(u, v) + face.n * P.ANK * S, foot(t, -face.n), 0.
def toe_on(face, u, v, S, turn_=0., tilt=.15):
    """toes on a brick edge, heel hanging in the air; turn_ = toes to the side"""
    n = face.n; t = -n * math.cos(turn_) + face.x * math.sin(turn_); t = t * math.cos(tilt) + face.up * math.sin(tilt); R = foot(t, -(face.up * math.cos(tilt) + n * math.sin(tilt))); return face.at(u, v) - R @ (V3(0, -.088, -.050) * P.SHOE * S), R, 0.
def air(p, R, c=.3): """a hand or foot that hangs free there"""; return np.asarray(p, float), np.asarray(R, float), c
def facing(f, up=UP): """a body that looks along f: columns his left, his back, up"""; u = unit(up); f = np.asarray(f, float); f = unit(f - u * (f @ u)); return np.stack([np.cross(-f, u), -f, u], 1)
LIMBS = ('hl', 'hr', 'fl', 'fr'); FACE = ('lid', 'brow', 'angry', 'mouth', 'smile', 'grit', 'sl', 'sr')
class Act:
    def __init__(s, name, S, sec, t0=0.): s.name, s.S, s.n = name, S, int(sec * FPS) + 2; s.t = np.arange(s.n) / FPS; s.H = {k: [] for k in LIMBS}; s.K = {}; s.d = {}; s.t0 = t0; s.arc = {}
    def hold(s, limb, a, b, h, arc=None, how=None):
        """from a to b this limb stands there. arc = (out, side) of the way that leads to it, in body heights; how = ease of that way"""; s.H[limb].append((a, b, h, arc, how)); return s
    def key(s, name, *k): s.K.setdefault(name, []).extend(k); return s
    def chest(s, i, x, y, z):
        """a point of his own chest at moment i: x to his left, y behind him, z up from the root of his neck, in body heights"""
        q = P.spine(dict(pel=s.d['pel'][i] / s.S, Rp=s.d['Rp'][i], Rc=s.d['Rc'][i], Rh=None)); return (q[2] + s.d['Rc'][i] @ V3(x, y, z)) * s.S
    # -- limbs
    def _limb(s, k, n, dry=False):
        """wrist or ankle for every moment, its turn, how closed the hand is, how much weight it can carry (0..1)"""
        H0 = sorted(s.H[k], key=lambda h: h[0]); X, R, C, W = np.empty((s.n, 3)), np.empty((s.n, 3, 3)), np.empty(s.n), np.zeros(s.n); hand = k[0] == 'h'
        for i, t in enumerate(s.t):
            H = [(a, b, h(i), c, e) if callable(h) and not dry and (a - .6 <= t <= b + .6 or a == H0[0][0] or a == H0[-1][0]) else (a, b, h if not callable(h) else (V3(0, 0, 0), np.eye(3), 0.), c, e) for a, b, h, c, e in H0]
            j = max([q for q, h in enumerate(H) if h[0] <= t] or [0]); a, b, (p, r, c), _, _ = H[j]
            if dry and callable(H0[j][2]): X[i], R[i], C[i], W[i] = X[i - 1] if i else 0, R[i - 1] if i else np.eye(3), 0, 0; continue
            if t <= b or j == len(H) - 1: X[i], R[i], C[i] = p, r, c; W[i] = 0. if callable(H0[j][2]) else soft((t - a) / .10 + .15) * soft((b - t) / .16 + .1); continue
            if dry and callable(H0[j + 1][2]): X[i], R[i], C[i], W[i] = X[i - 1], R[i - 1], 0, 0; continue
            a2, b2, (p2, r2, c2), arc, how = H[j + 1]; u = (t - b) / (a2 - b); e = float(EASE[how or 'io'](u)); e = e if how else float(io(u) * .55 + (1 - (1 - u) ** 2.4) * .45 * soft(u * 3) + io(u) * .45 * (1 - soft(u * 3))); o, si = arc or ((.13, 0.) if hand else (.09, 0.)); m = math.sin(math.pi * u ** .85); d = p2 - p; sd = np.cross(n[i], unit(d)) if np.linalg.norm(d) > 1e-6 else 0 * d
            X[i] = p + d * e + (n[i] * o + sd * si) * m * s.S; R[i] = bent(r, r2, float(soft(u * 1.15))) @ rx((-.55 if hand else .5) * math.sin(math.pi * u) * min(1., np.linalg.norm(d) / s.S * 2)); C[i] = c + (c2 - c) * soft(u) - (max(0., .6 * min(c, c2)) * math.sin(math.pi * u) if hand else 0)
        return X, R, C, W
    # -- hips and chest
    def carry(s, n, x=None, arm=.90, leg=.80, off=.17, lam=.13, it=70, hips=(), chest=(), twist=.5, lean=0., side=1.):
        """n = out of the wall (point -> or one direction), x = level along the wall to HIS left. arm / leg = how stretched they like to be (1 = straight), off = hips this far from the wall (body heights), hips / chest = [(time, point, how much)] wishes. lam = how lazily he moves"""
        S = s.S; n = np.tile(unit(n), (s.n, 1)) if np.ndim(n) == 1 else np.asarray(n, float); L = {k: s._limb(k, n, True) for k in LIMBS if s.H[k]}; s.nrm = n; xx = np.cross(n, UP) * -side if x is None else np.tile(np.asarray(x, float), (s.n, 1)); xx = xx / np.linalg.norm(xx, axis=1)[:, None]; A, G = (P.UA + P.FA) * S * arm, (P.TH + P.SH) * S * leg; T = 2 * P.SPINE * S
        p = np.zeros((s.n, 3)); w = np.zeros(s.n)
        for k, (X, R, C, W) in L.items(): q = X + (UP * (.55 * S) if k[0] == 'f' else -UP * (.62 * S)); p += q * (W[:, None] + .02); w += W + .02
        p = p / w[:, None]; c = p + UP * T * .97; wish = lambda W_: [(int(round(t * FPS)), np.asarray(q, float), g) for t, q, g in W_]; hw, cw = wish(hips), wish(chest)
        for r in range(it):
            for k, (X, R, C, W) in L.items():
                sd = 1. if k[1] == 'l' else -1.
                if k[0] == 'h': j = c + xx * (sd * P.SHO * S) - UP * (.05 * S); want, base, top = A, c, (P.UA + P.FA) * S * .99
                else: j = p + xx * (sd * P.HIP * S) - UP * (.018 * S); want, base, top = G, p, (P.TH + P.SH) * S * .985
                d = X - j; l = np.linalg.norm(d, axis=1); e = (l - want) * W * .45; far_ = np.maximum(0, l - top) * .9; e = np.where(np.abs(far_) > np.abs(e), far_, e); base += d / l[:, None] * e[:, None]
            d = c - p; l = np.linalg.norm(d, axis=1)[:, None]; k_ = d / l * (l - T * .985) * .5; p += k_; c -= k_
            o = (p * n).sum(1) - s.plane(n); p += n * ((off * S - o) * .25)[:, None]; oc = (c * n).sum(1) - s.plane(n); c += n * ((off * S * .92 + lean * S - oc) * .22)[:, None]
            c += UP * (.004 * S); c -= (xx * ((c - p) * xx).sum(1)[:, None]) * .06                          # he stays upright unless a reach pulls him over
            for W_, q in ((hw, p), (cw, c)):
                for i, y, g in W_:
                    if 0 <= i < s.n: q[i] += (y - q[i]) * g
            lm = lam * (1. if r < it - 12 else .6); p, c = smooth(p, lm), smooth(c, lm)
        s.p, s.c, s.x = p, c, xx; h = {k: L[k] for k in L}
        # turns: the spine follows hips and chest, the shoulder of the higher hand goes up, the hip of the higher foot goes up
        Rp, Rc = np.empty((s.n, 3, 3)), np.empty((s.n, 3, 3)); up_ = c - p; up_ /= np.linalg.norm(up_, axis=1)[:, None]; roll = np.zeros((s.n, 2)); yaw = np.zeros(s.n)
        if 'hl' in h and 'hr' in h: dz = (h['hl'][0] - h['hr'][0]) @ UP; roll[:, 1] = np.clip(dz / S, -.6, .6) * .55 * twist; yaw = np.clip(((h['hl'][3] - h['hr'][3])), -1, 1) * -.25 * twist
        if 'fl' in h and 'fr' in h: dz = (h['fl'][0] - h['fr'][0]) @ UP; roll[:, 0] = np.clip(dz / S, -.6, .6) * .45 * twist
        roll = smooth(roll, .08); yaw = smooth(yaw, .10)
        for i in range(s.n):
            f = -n[i] * side; b0 = facing(f, up_[i] * .5 + UP * .5); b1 = facing(f, up_[i]); Rp[i] = b0 @ ry(-roll[i, 0]) @ rz(yaw[i] * .5); Rc[i] = b1 @ ry(-roll[i, 1]) @ rz(yaw[i])
        s.d.update(pel=p, Rp=Rp, Rc=Rc); return s
    def plane(s, n): return s.pd if np.ndim(getattr(s, 'pd', 0.)) else np.full(s.n, getattr(s, 'pd', 0.))
    # -- everything else, and the file
    def finish(s, look=None, free=None):
        """head, face, hair; limbs from their holds. look = [(time, point he looks at)]"""
        S, t = s.S, s.t; d = s.d; n = getattr(s, 'nrm', np.tile(V3(0, -1, 0), (s.n, 1)))
        for k in ('pel', 'Rp', 'Rc'):
            if k in s.K: d[k] = through(t, s.K[k])
        d.setdefault('Rc', d['Rp'])
        if not hasattr(s, 'nrm') and getattr(s, 'out', None) is not None: n = np.tile(unit(s.out), (s.n, 1))
        L = {k: s._limb(k, n) for k in LIMBS if s.H[k]}
        for k in LIMBS:
            if k in L: d[k], d[k[0].upper() + k[1]] = L[k][0], L[k][1]
            if k[0] == 'h' and k in L: d['c' + k[1]] = L[k][2]
        for k, v in s.K.items(): d[k] = through(t, v)
        neck = np.array([P.spine(dict(pel=d['pel'][i] / S, Rp=d['Rp'][i], Rc=d['Rc'][i], Rh=None))[2] for i in range(s.n)]) * S; head = neck + d['Rc'][:, :, 2] * .14 * S
        if look: Q = through(t, look); f = Q - head; f /= np.linalg.norm(f, axis=1)[:, None]; Rh = np.stack([facing(f[i] * (1 if True else 0), d['Rc'][i][:, 2] * .55 + UP * .45) for i in range(s.n)]); d['Rh'] = np.stack([bent(d['Rc'][i], Rh[i], .92) for i in range(s.n)])
        elif 'Rh' not in d: d['Rh'] = d['Rc'].copy()
        d['Rh'] = np.stack([limit(d['Rc'][i], d['Rh'][i], getattr(s, 'neck', 1.45)) for i in range(s.n)]); v = spring(head, 11., .32) - head; loc = np.einsum('nji,nj->ni', d['Rh'], v) / S; d['hair'] = np.stack([np.clip(loc[:, 0] * 9, -1.6, 1.6), np.clip(loc[:, 2] * 9, -.6, 1.8)], 1); d.setdefault('gaze', np.zeros((s.n, 2)))
        for k in FACE: d.setdefault(k, np.zeros(s.n) + (.25 if k == 'smile' else 0))
        # elbows and knees remember where they were: they never flip over
        for nm, l1, l2, jt, sd in (('hl', P.UA, P.FA, 'e', 1), ('hr', P.UA, P.FA, 'e', -1), ('fl', P.TH, P.SH, 'k', 1), ('fr', P.TH, P.SH, 'k', -1)):
            if nm not in d: continue
            k = jt + nm[1]; own = d.get(k); O = np.empty((s.n, 3)); e = None
            for i in range(s.n):
                q = dict(pel=d['pel'][i] / S, Rp=d['Rp'][i], Rc=d['Rc'][i], Rh=None); up = float(d.get('s' + nm[1], np.zeros(s.n))[i]); j0 = P.shoulder(q, sd, up) if jt == 'e' else P.hipj(q, sd); a = unit(d[nm][i] / S - j0); p0 = own[i] if own is not None else (d['Rc'][i] @ V3(sd * .5, .8, -.5) if jt == 'e' else d['Rp'][i] @ V3(sd * .15, -1, .1)); p0 = unit(p0); p1 = p0 - a * (p0 @ a); w = np.linalg.norm(p1)
                if e is None: e = unit(p1)
                else: e = e - a * (e @ a); e = unit(unit(e) * 1. + p1 * (.16 * w))
                O[i] = e
            d[k] = O
        s.head = head; return s
    def save(s, **more):
        o = {k: np.asarray(v, np.float32) for k, v in s.d.items() if v is not None}; f = f'{LF}/sims/cl_{s.name}.npz'; np.savez_compressed(f, S=s.S, fps=FPS, t0=s.t0, **o, **{k: np.asarray(v, np.float32) for k, v in more.items()}); print('baked', s.name, s.n, 'moments', os.path.getsize(f) // 1024, 'KB'); return s
def limit(a, b, m): """turn b, but at most m radians away from a"""; v = aside(a.T @ b); l = np.linalg.norm(v); return b if l <= m else a @ turn(v / l * m)
def stretch(d, S):
    """how far the reaches are from what his bones allow (1 = straight), for the check after a bake"""
    o = {}
    for k, (l, J) in dict(hl=(P.UA + P.FA, 1), hr=(P.UA + P.FA, -1), fl=(P.TH + P.SH, 1), fr=(P.TH + P.SH, -1)).items():
        if k in d: q = [dict(pel=d['pel'][i] / S, Rp=d['Rp'][i], Rc=d['Rc'][i], Rh=None) for i in range(len(d['pel']))]; j = np.array([(P.shoulder(x, J) if k[0] == 'h' else P.hipj(x, J)) for x in q]) * S; o[k] = np.linalg.norm(d[k] - j, axis=1) / (l * S)
    return o
# ---------------------------------------------------------------- the rope and the heavy thing on it
@njit(cache=True)
def _q2m(q): w, x, y, z = q; return np.array(((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)), (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)), (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y))))
@njit(cache=True)
def _spin(q, v):
    """quaternion turned by the small vector v"""
    w, x, y, z = q; a, b, c = v; o = np.array((w - .5 * (a * x + b * y + c * z), x + .5 * (a * w + b * z - c * y), y + .5 * (b * w + c * x - a * z), z + .5 * (c * w + a * y - b * x))); return o / math.sqrt((o * o).sum())
@njit(cache=True)
def _sim(A, B, hasB, Ln, n, g, dt, sub, planes, load, half, top, q0, p0, wspin, drag, yawk, yaw0, e_, mu, free0, X, PO, QO, TN):
    """one kinematic end A(t); the other end is free, B(t), or a box (load = 1) hanging from its point `top`"""
    N = len(A); x = np.empty((n, 3)); v = np.zeros((n, 3)); p = p0.copy(); q = q0.copy(); pv = np.zeros(3); w = wspin.copy(); h = dt / sub; I = np.array((half[1] ** 2 + half[2] ** 2, half[0] ** 2 + half[2] ** 2, half[0] ** 2 + half[1] ** 2)) / 3; im = 1.; rm = 60.                                                              # the load weighs 1, a knot of the rope 1/60
    end = B[0] if hasB else (p + _q2m(q) @ top if load else A[0] - np.array((0., 0., Ln[0])))
    for i in range(n): x[i] = A[0] + (end - A[0]) * i / (n - 1)
    cor = np.empty((8, 3)); k = 0
    for a in (-1., 1.):
        for b in (-1., 1.):
            for c in (-1., 1.): cor[k] = (a * half[0], b * half[1], c * half[2]); k += 1
    for f in range(N):
        X[f] = x; PO[f] = p; QO[f] = q; f1 = min(f + 1, N - 1); pull = 0.
        for s in range(sub):
            u = (s + 1) / sub; a = A[f] + (A[f1] - A[f]) * u; b = B[f] + (B[f1] - B[f]) * u if hasB else a; L = Ln[f] + (Ln[f1] - Ln[f]) * u; l = L / (n - 1); on = f * dt >= free0
            x0 = x.copy(); pp = p.copy(); qp = q.copy()
            for i in range(1, n): v[i, 2] -= g * h; v[i] *= 1 - drag * h; x[i] += v[i] * h
            if load and on: pv[2] -= g * h; pv *= 1 - .25 * h; p += pv * h; w *= 1 - .6 * h; q = _spin(q, w * h)
            x[0] = a
            if hasB: x[n - 1] = b
            for it in range(14):
                if load:                                                    # rope end and box share one point
                    R = _q2m(q); r = R @ top; d = p + r - x[n - 1]; c = math.sqrt((d * d).sum())
                    if c > 1e-9:
                        nn = d / c; rn = np.cross(r, nn); rl = R.T @ rn; wb = im + (rl * rl / I).sum(); wb = wb if on else 0.; wr = rm; la = c / (wb + wr); x[n - 1] += nn * la * wr
                        if on: p -= nn * la * im; q = _spin(q, -(R @ ((R.T @ np.cross(r, nn)) / I)) * la)
                    if on:                                                  # the whole rope is one long arm: it never gets longer than it is
                        R = _q2m(q); r = R @ top; d = p + r - a; c = math.sqrt((d * d).sum()) - L
                        if c > 0: nn = d / (c + L); rl = R.T @ np.cross(r, nn); la = c / (im + (rl * rl / I).sum()); p -= nn * la * im; q = _spin(q, -(R @ (rl / I)) * la); pull += la
                rev = it % 2 == 1
                for j in range(n - 1):
                    i = n - 2 - j if rev else j; d = x[i + 1] - x[i]; c = math.sqrt((d * d).sum())
                    if c > l:
                        w0 = 0. if i == 0 else 1.; w1 = 0. if (hasB and i == n - 2) or (load and i == n - 2) else 1.
                        if w0 + w1 > 0: d *= (c - l) / c / (w0 + w1); x[i] += d * w0; x[i + 1] -= d * w1
                for i in range(1, n - 1): x[i] += ((x[i - 1] + x[i + 1]) * .5 - x[i]) * .012                                          # it does not like to kink
            for m in range(len(planes)):
                nx = planes[m, :3]; o = planes[m, 3]
                for i in range(1, n - (1 if hasB or load else 0)):
                    c = (x[i] * nx).sum() - o - .05
                    if c < 0: x[i] -= nx * c; t = x[i] - x0[i]; t -= nx * (t * nx).sum(); x[i] -= t * .5
                if load and on:
                    for k in range(8):
                        R = _q2m(q); r = R @ cor[k]; c = ((p + r) * nx).sum() - o
                        if c < 0: rl = R.T @ np.cross(r, nx); la = -c / (im + (rl * rl / I).sum()); p += nx * la * im; q = _spin(q, (R @ (rl / I)) * la)
            for i in range(1, n): v[i] = (x[i] - x0[i]) / h
            if load and on:
                pv = (p - pp) / h; dq = np.array((q[0] * qp[0] + q[1] * qp[1] + q[2] * qp[2] + q[3] * qp[3], -q[0] * qp[1] + q[1] * qp[0] - q[2] * qp[3] + q[3] * qp[2], -q[0] * qp[2] + q[1] * qp[3] + q[2] * qp[0] - q[3] * qp[1], -q[0] * qp[3] - q[1] * qp[2] + q[2] * qp[1] + q[3] * qp[0])); sg = 1. if dq[0] >= 0 else -1.; w = 2 * sg * dq[1:] / h
                if yawk > 0: R = _q2m(q); ya = math.atan2(R[1, 0], R[0, 0]); da = math.atan2(math.sin(yaw0 - ya), math.cos(yaw0 - ya)); w[2] += (yawk * da - .8 * math.sqrt(yawk) * w[2]) * h
                for m in range(len(planes)):
                    nx = planes[m, :3]; o = planes[m, 3]
                    for k in range(8):
                        R = _q2m(q); r = R @ cor[k]; c = ((p + r) * nx).sum() - o
                        if c < .012:
                            vc = pv + np.cross(w, r); vn = (vc * nx).sum(); vt = vc - nx * vn; lt = math.sqrt((vt * vt).sum()); rl = R.T @ np.cross(r, nx); wn = im + (rl * rl / I).sum(); j = 0.
                            if vn < 0: j = -(1 + (e_ if vn < -1.5 else 0.)) * vn / wn
                            imp = nx * j
                            if lt > 1e-6: tt = vt / lt; rt = R.T @ np.cross(r, tt); imp = imp - tt * min(mu * (j + g * h), lt / (im + (rt * rt / I).sum()))
                            pv += imp * im; w += R @ ((R.T @ np.cross(r, imp)) / I)
        TN[f] = pull / sub / h / h / g
def swing(A, L, B=None, load=None, planes=(), n=40, g=60., sub=24, drag=.6, turn_=0., yawk=0., bounce=.25, mu=.4, at=0., start=None, pre=0.):
    """rope of length L (number or one per moment) that starts at A (one point per moment). B = the other end if it is held, load = dict(half=(half sizes), yaw=) a box hanging on it, planes = [(n, d)] real walls and floors (n·x = d), at = second at which the load is let go
    -> dict(rope=(T, n, 3), pos, rot (T, 3, 3) of the middle of the box, pull = how hard it pulls, in times its weight)"""
    A = np.asarray(A, float); np_ = int(pre * FPS)
    if np_: A = np.r_[np.repeat(A[:1], np_, 0), A]; L = np.r_[np.full(np_, np.broadcast_to(np.asarray(L, float), len(A) - np_)[0]), np.broadcast_to(np.asarray(L, float), len(A) - np_)]; B = None if B is None else np.r_[np.repeat(np.asarray(B, float)[:1], np_, 0), B]      # it has been hanging there for a while
    N = len(A); Ln = np.broadcast_to(np.asarray(L, float), N).copy(); pl = np.array([(*unit(a), b / np.linalg.norm(a)) for a, b in planes] or np.zeros((0, 4)), float).reshape(-1, 4); half = np.array(load['half'] if load else (1., 1., 1.), float); top = np.array((0., 0., half[2])) if load is None or 'top' not in load else np.asarray(load['top'], float); yaw = load.get('yaw', 0.) if load else 0.; q = np.array((math.cos(yaw / 2), 0, 0, math.sin(yaw / 2))); p0 = A[0] - (0, 0, Ln[0] + top[2]) if start is None else np.asarray(start, float)
    X, PO, QO, TN = np.empty((N, n, 3)), np.empty((N, 3)), np.empty((N, 4)), np.zeros(N); _sim(A, np.asarray(B, float) if B is not None else A, B is not None, Ln, n, g, 1 / FPS, sub, pl, 1 if load else 0, half, top, q, p0, np.array((0., 0., turn_)), drag, yawk, yaw, bounce, mu, at, X, PO, QO, TN)
    return dict(rope=X[np_:], pos=PO[np_:], rot=np.stack([_q2m(k) for k in QO[np_:]]), pull=TN[np_:])
def carton(s, w, half):
    """a simulated box -> the 3x4 matrices of the drawn washing machine (width w, stands on its own z = 0)"""; R = s['rot']; return np.concatenate([R * w, (s['pos'] - R[:, :, 2] * half[2])[:, :, None]], 2)
