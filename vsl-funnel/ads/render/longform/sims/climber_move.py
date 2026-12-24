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
    # -- limbs
    def _limb(s, k, n):
        """wrist or ankle for every moment, its turn, how closed the hand is, how much weight it can carry (0..1)"""
        H = sorted(s.H[k], key=lambda h: h[0]); X, R, C, W = np.empty((s.n, 3)), np.empty((s.n, 3, 3)), np.empty(s.n), np.zeros(s.n); hand = k[0] == 'h'
        for i, t in enumerate(s.t):
            j = max([q for q, h in enumerate(H) if h[0] <= t] or [0]); a, b, (p, r, c), _, _ = H[j]
            if t <= b or j == len(H) - 1: X[i], R[i], C[i] = p, r, c; W[i] = soft((t - a) / .10 + .15) * soft((b - t) / .16 + .1); continue
            a2, b2, (p2, r2, c2), arc, how = H[j + 1]; u = (t - b) / (a2 - b); e = float(EASE[how or 'io'](u)); e = e if how else float(io(u) * .55 + (1 - (1 - u) ** 2.4) * .45 * soft(u * 3) + io(u) * .45 * (1 - soft(u * 3))); o, si = arc or ((.13, 0.) if hand else (.09, 0.)); m = math.sin(math.pi * u ** .85); d = p2 - p; sd = np.cross(n[i], unit(d)) if np.linalg.norm(d) > 1e-6 else 0 * d
            X[i] = p + d * e + (n[i] * o + sd * si) * m * s.S; R[i] = bent(r, r2, float(soft(u * 1.15))) @ rx((-.55 if hand else .5) * math.sin(math.pi * u) * min(1., np.linalg.norm(d) / s.S * 2)); C[i] = c + (c2 - c) * soft(u) - (max(0., .6 * min(c, c2)) * math.sin(math.pi * u) if hand else 0)
        return X, R, C, W
    # -- hips and chest
    def carry(s, n, x=None, arm=.90, leg=.80, off=.17, lam=.13, it=70, hips=(), chest=(), twist=.5, lean=0., side=1.):
        """n = out of the wall (point -> or one direction), x = level along the wall to HIS left. arm / leg = how stretched they like to be (1 = straight), off = hips this far from the wall (body heights), hips / chest = [(time, point, how much)] wishes. lam = how lazily he moves"""
        S = s.S; n = np.tile(unit(n), (s.n, 1)) if np.ndim(n) == 1 else np.asarray(n, float); L = {k: s._limb(k, n) for k in LIMBS if s.H[k]}; s.L = L; s.nrm = n; xx = np.cross(n, UP) * -side if x is None else np.tile(np.asarray(x, float), (s.n, 1)); xx = xx / np.linalg.norm(xx, axis=1)[:, None]; A, G = (P.UA + P.FA) * S * arm, (P.TH + P.SH) * S * leg; T = 2 * P.SPINE * S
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
        S, t = s.S, s.t; d = s.d; n = getattr(s, 'nrm', np.tile(V3(0, -1, 0), (s.n, 1))); L = getattr(s, 'L', None) or {k: s._limb(k, n) for k in LIMBS if s.H[k]}
        for k in LIMBS:
            if k in L: d[k], d[k[0].upper() + k[1]] = L[k][0], L[k][1]
            if k[0] == 'h' and k in L: d['c' + k[1]] = L[k][2]
        for k, v in s.K.items(): d[k] = through(t, v)
        d.setdefault('pel', None); neck = np.array([P.spine(dict(pel=d['pel'][i] / S, Rp=d['Rp'][i], Rc=d['Rc'][i], Rh=None))[2] for i in range(s.n)]) * S; head = neck + d['Rc'][:, :, 2] * .14 * S
        if look: Q = through(t, look); f = Q - head; f /= np.linalg.norm(f, axis=1)[:, None]; Rh = np.stack([facing(f[i] * (1 if True else 0), d['Rc'][i][:, 2] * .55 + UP * .45) for i in range(s.n)]); d['Rh'] = np.stack([bent(d['Rc'][i], Rh[i], .92) for i in range(s.n)])
        elif 'Rh' not in d: d['Rh'] = d['Rc'].copy()
        d['Rh'] = np.stack([limit(d['Rc'][i], d['Rh'][i], 1.25) for i in range(s.n)]); v = spring(head, 11., .32) - head; loc = np.einsum('nji,nj->ni', d['Rh'], v) / S; d['hair'] = np.stack([np.clip(loc[:, 0] * 9, -1.6, 1.6), np.clip(loc[:, 2] * 9, -.6, 1.8)], 1); d.setdefault('gaze', np.zeros((s.n, 2)))
        for k in FACE: d.setdefault(k, np.zeros(s.n) + (.25 if k == 'smile' else 0))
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
