"""The banker, part by part. Pure numpy shapes whose points always come in the same order: Blender builds him from them once, the drawing code (../../lab/giant_ink.py) bends the same points into any pose, every frame.
    $BPY giant_ink_parts.py [name ...]      -> $LF/sims/bi_gi_dark, bi_gi_white, bi_gi_line, bi_gi_hold and the small props
Lengths in head widths: his head is 2 wide, he is 9.5 tall with his hat. x right (his left hand is on the right of the picture), y away from us, z up, feet at 0, he looks along -y."""
import math, os, sys
import numpy as np
pi = math.pi; V3 = lambda *a: np.array(a, float)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
# ---- shapes: every solid is n rings of m points
def ring(m): a = np.arange(m) * 2 * pi / m - pi / 2; return np.cos(a), np.sin(a)
def solid(prof, m=24, p=2.):
    """rings from a profile [(half width, half depth, z, y of its middle)], p > 2 makes the outline squarer"""
    q = np.asarray(prof, float); c, s = ring(m); k = 2 / p; X = np.sign(c) * np.abs(c) ** k; Y = np.sign(s) * np.abs(s) ** k; return np.stack([q[:, :1] * X, q[:, 1:2] * Y + q[:, 3:4], np.repeat(q[:, 2:3], m, 1)], -1).reshape(-1, 3)
def egg(r, n=9, m=16): u = np.linspace(0.02, .98, n) * pi; r = np.broadcast_to(np.asarray(r, float), 3); return solid(np.stack([np.sin(u) * r[0], np.sin(u) * r[1], -np.cos(u) * r[2], 0 * u], 1), m)
def curve(P, n):
    """n points along a polyline with rounded corners (Catmull-Rom), evenly spaced"""
    P = np.asarray(P, float)
    if len(P) == 2: u = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - u) + P[1] * u
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]; u = np.linspace(0, 1, 12, endpoint=i == len(P) - 2)[:, None]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.concatenate(o); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, o[:, k]) for k in range(3)], 1)
def tube(C, r, m=12, up=(0, 0, 1.), flat=1.):
    """a limb along the points C with a radius per ring; flat < 1 squashes it along `up`"""
    C = np.asarray(C, float); n = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; v = np.asarray(up, float); v = v if np.linalg.norm(np.cross(v, T[0])) > .15 else V3(0, 1, .1); N = np.empty_like(C)
    for i in range(n): v = v - T[i] * (v @ T[i]); v = v / (np.linalg.norm(v) + 1e-9); N[i] = v
    B = np.cross(T, N); c, s = ring(m); r = np.broadcast_to(np.asarray(r, float), n)[:, None, None]; return (C[:, None] + r * (c[None, :, None] * B[:, None] + flat * s[None, :, None] * N[:, None])).reshape(-1, 3)
def tip(n, r0, r1, a=.0, b=.24):
    """radii of a sausage: r0 at the root, r1 near the end, rounded off over the last part b (and the first part a)"""
    u = np.linspace(0, 1, n); r = r0 + (r1 - r0) * u; e = np.clip((u - (1 - b)) / b, 0, 1); r = r * np.sqrt(np.maximum(1 - e ** 2, .0012)); return r * np.sqrt(np.maximum(1 - np.clip((a - u) / a, 0, 1) ** 2, .0012)) if a > 0 else r
# ---- him
HEAD0 = V3(0, 0, 6.42)                                                       # the neck: his head turns about it
def headshape(jaw=0., fat=0.):
    """rings from under the chin to the crown, in head space (0 = middle of the eyes' height)"""
    z = V3(-1.40, -1.36, -1.22, -1.02, -.76, -.46, -.14, .18, .5, .82, 1.04, 1.16); w = V3(.03, .40, .80, 1.05, 1.13, 1.08, 1.0, .95, .90, .78, .52, .03); w = w + fat * np.array((0, .1, .16, .16, .12, .05, 0, 0, 0, 0, 0, 0)); d = w * np.array((.9, .9, .9, .92, .93, .95, .97, 1, 1, 1, 1, 1)); y = np.array((-.16, -.16, -.14, -.12, -.08, -.04, 0, 0, 0, 0, 0, 0)); z = z - jaw * .34 * smooth((-.5 - z) / .7); return np.stack([w, d, z, y], 1)
def onhead(x, z, off=.02, jaw=0., fat=0.):
    """a point of the face at (x, z): on the skin, `off` in front of it"""
    q = headshape(jaw, fat); x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); w, d, y = (np.interp(z, q[:, 2], q[:, k]) for k in (0, 1, 3)); u = np.clip(x / w, -.98, .98); return np.stack([x, y - d * np.sqrt(1 - u * u) - off, z], -1)
def torso(sh=1., belly=1.): return V3(.95 * belly, .8, 2.35, 0, 1.42 * belly, 1.12 * belly, 2.5, 0, 1.56 * belly, 1.26 * belly, 3.05, -.03, 1.62 * belly, 1.30 * belly, 3.6, -.05, 1.60 * (.5 + .5 * belly), 1.20 * belly, 4.2, -.04, 1.56 * sh, 1.06, 4.8, -.02, 1.55 * sh, .95, 5.3, 0, 1.42 * sh, .84, 5.72, 0, 1.08 * sh, .72, 6.02, 0, .70, .60, 6.24, 0, .52, .5, 6.44, -.02, .48, .46, 6.62, -.04).reshape(-1, 4)
def onbody(x, z, sh=1., belly=1., off=.03): q = torso(sh, belly); x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); w, d, y = (np.interp(z, q[:, 2], q[:, k]) for k in (0, 1, 3)); u = np.clip(x / w, -.97, .97); return np.stack([x, y - d * (1 - np.abs(u) ** 2.3) ** (1 / 2.3) - off, z], -1)
HAT = [(.02, .02, -.02, 0), (1.0, 1.0, -.03, 0), (1.30, 1.28, .02, 0), (1.47, 1.42, .13, 0), (1.50, 1.45, .17, 0), (1.45, 1.41, .19, 0), (1.22, 1.2, .10, 0), (1.03, 1.03, .10, 0), (1.03, 1.03, .34, 0), (1.05, 1.05, .56, 0), (1.0, 1.0, .82, 0), (.84, .84, 1.06, 0), (.56, .56, 1.22, 0), (.26, .26, 1.29, 0), (.02, .02, 1.30, 0)]
FX = (-.40, -.135, .135, .385); FL = (.50, .60, .56, .44)                    # fingers: where they sit across the hand, how long
def finger(k, curl, spread=0., r=1.):
    """one finger in the space of the hand: wrist at 0, fingers along z, they curl toward +y (the palm side). curl = three angles"""
    b = V3(FX[k], -.02, .60 + .05 * (1 - abs(k - 1.4))); s = math.sin(spread * (k - 1.5)); a = 0.; P = [b - V3(0, 0, .22), b]
    for c, l in zip(curl, (.44, .32, .24)): a += c; P.append(P[-1] + FL[k] * l * 1.25 * V3(s * math.cos(a), math.sin(a), math.cos(a)))
    return tube(curve(P, 14), tip(14, .150 * r, .128 * r, 0, .2), 10, up=(1, 0, 0))
def thumb(side, out=.8, curl=.3, r=1.):
    b = V3(-side * .34, .06, .16); d0 = V3(-side * math.sin(out), .30, math.cos(out)); d1 = V3(-side * math.sin(out - curl), .45, math.cos(out - curl)); d0 /= np.linalg.norm(d0); d1 /= np.linalg.norm(d1); return tube(curve([b, b + d0 * .34, b + d0 * .34 + d1 * .34], 12), tip(12, .17 * r, .135 * r, 0, .26), 10, up=(0, 1, 0))
def palm(): return solid([(.03, .03, -.10, 0), (.27, .20, -.06, 0), (.33, .22, .08, .01), (.44, .23, .26, .02), (.52, .22, .44, .02), (.53, .20, .58, .01), (.46, .15, .68, 0), (.03, .03, .72, 0)], 16, 2.6)
def limb(S, W, l1, l2, pole):
    """shoulder, elbow, wrist: two bones, the elbow points toward pole; an arm that is too short is stretched"""
    S, W = np.asarray(S, float), np.asarray(W, float); d = W - S; L = np.linalg.norm(d) + 1e-9; k = max(1., L / ((l1 + l2) * .995)); l1, l2 = l1 * k, l2 * k; u = d / L; a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0., l1 * l1 - a * a)); p = np.asarray(pole, float); p = p - u * (p @ u); p = p / (np.linalg.norm(p) + 1e-9); return S + u * a + p * h
P0 = dict(jaw=0., mouth=.0, smile=.5, mw=.42, brow=(0., 0.), browz=(0., 0.), lid=(.0, .0), lidc=0., gaze=(0., 0.), eye=1., head=(0., 0., 0.), headp=(0., 0., 0.), hat=(0., 0., 0.), hatr=(0., 0., 0.), must=0., lean=(0., 0., 0.), sh=1., belly=1., shrug=0., fat=0., pupil=1.,
          hl=None, hr=None, hl_R=None, hr_R=None, curl_l=((.35, .4, .3),) * 4, curl_r=((.35, .4, .3),) * 4, spread=.12, thumb_l=(.8, .3), thumb_r=(.8, .3), hand=1., mono=0., pole_l=(.6, .5, -1.), pole_r=(-.6, .5, -1.), fl=(.62, -.1, 0.), fr=(-.62, -.1, 0.), toe=(.18, -.18), arm=1.)
"""the pose. head = turn, nod, tilt (radians; nod > 0 looks down); headp = where the head is shifted to; gaze = right, down (-1..1); lid 0 open .. 1 shut for his (left of the picture, right of the picture) eye; lidc > 0 shut eyes laugh;
brow = lift (each), browz = tilt (each, > 0 inner end up: worried); mouth 0..1 open, smile -1..1; must lifts the ends of the moustache; hat = lift off the head (x, y, z), hatr = its turn;
lean = whole upper body turn, nod, tilt; hl / hr = where the wrist is (body space) of the hand on the right / left of the picture, *_R = 3x3 turn of that hand (columns: across, palm side, along the fingers); None = hangs down; fl / fr feet; shrug lifts the shoulders"""
def banker(**kw):
    """the points of every part for this pose -> dict(dark=[(name, V)], white=[...], line=[...]), body space"""
    q = {**P0, **kw}; D, Wt, Ln = [], [], []; sh, be = q['sh'], q['belly']; ey = q['eye']; HR = rz(q['head'][0]) @ rx(q['head'][1]) @ ry(q['head'][2]); LR = rz(q['lean'][0]) @ rx(q['lean'][1]) @ ry(q['lean'][2]); hip = V3(0, 0, 2.7); lean = lambda P: (np.asarray(P, float) - hip) @ LR.T + hip; up_ = V3(0, 0, .42 * q['shrug'])
    neck = lean(HEAD0) + np.asarray(q['headp'], float); hd = lambda P: (np.asarray(P, float) + V3(0, -.08, 1.18)) @ (LR @ HR).T + neck                       # head space -> body space
    T = torso(sh, be); k = smooth((T[:, 2] - 5.0) / .9); T[:, 2] += .30 * q['shrug'] * k * (T[:, 2] < 6.1); tv = lean(solid(T, 28, 2.3)); D.append(('torso', tv)); D.append(('head', hd(solid(headshape(q['jaw'], q['fat']), 26, 2.15))))
    for s, n in ((-1, 'r'), (1, 'l')): D.append(('ear_' + n, hd(egg((.13, .2, .28), 7, 12) + V3(s * 1.03, .06, -.12))))
    D.append(('nose', hd(egg((.27, .30, .25), 9, 16) + onhead(0, -.16, -.06))))
    hz = V3(0, .0, .70) + np.asarray(q['hat'], float); HX = rx(-.05 + q['hatr'][1]) @ ry(q['hatr'][2]) @ rz(q['hatr'][0]); hat = lambda P: hd(np.asarray(P, float) @ HX.T + hz); D.append(('hat', hat(solid(HAT, 34))))
    for j, (s, n) in enumerate(((-1, 'r'), (1, 'l'))):                      # eyes: white ball, dark pupil, a lid that comes down over it
        r = .25 * ey; e = onhead(s * .345, .11, -.05 - .02 * ey); Wt.append(('eye_' + n, hd(egg((r, r * .72, r * 1.12), 9, 18) + e))); g = V3(q['gaze'][0] * .55, -1, -q['gaze'][1] * .6); g /= np.linalg.norm(g); pr = .118 * ey ** .5 * q['pupil']; a = np.arange(16) * 2 * pi / 16; f = e + g * (r * .74, r * .74, r * .74) + V3(0, -.03, 0); D.append(('pupil_' + n, hd(np.stack([f[0] + pr * np.cos(a), f[1] * np.ones(16), f[2] + pr * 1.12 * np.sin(a)], 1))))
        l = float(np.clip(q['lid'][j], 0, 1)); x = np.linspace(-1, 1, 13); R = r * 1.10; zt = R * 1.12 * np.sqrt(1 - (x * .995) ** 2) * 1.02; edge = zt * (1 - 2 * l) if q['lidc'] <= 0 else None
        if edge is None: arc = R * (.42 - .95 * x * x) * 1.0; edge = zt * (1 - smooth(l)) + np.minimum(zt, arc) * smooth(l)
        u = np.linspace(0, 1, 7)[:, None]; z = zt[None] * (1 - u) + edge[None] * u; X = np.repeat(x[None] * R, 7, 0); Y = -np.sqrt(np.maximum(0, 1 - (X / (R * 1.01)) ** 2 - (z / (R * 1.15)) ** 2)) * r * .80 - .035; D.append(('lid_' + n, hd(np.stack([X, Y, z], -1).reshape(-1, 3) + e)))
        x = np.linspace(-1, 1, 9); Ln.append(('shut_' + n, hd(np.stack([x * r * 1.05, -.24 - .05 * (1 - x * x), (r * (.42 - .95 * x * x) if q['lidc'] > 0 else r * (-.62 + .55 * x * x))], 1) + e))); bz = .47 + .16 * q['brow'][j] + .10 * (1 - x * x) - .16 * q['browz'][j] * (x * s); Ln.append(('brow_' + n, hd(onhead(s * .37 + x * .28, bz, .08))))
        if s > 0: a = np.linspace(0, 2 * pi, 25); Ln.append(('mono', hd(np.stack([e[0] + .36 * np.sin(a), e[1] - .26 + 0 * a, e[2] + .37 * np.cos(a)], 1))))
    for s, n in ((-1, 'r'), (1, 'l')):                                      # the moustache: two horns of white
        m = q['must']; P = [onhead(s * .02, -.43, .10), onhead(s * .30, -.47 + .02 * m, .17), onhead(s * .66, -.56 + .10 * m, .12), onhead(s * .96, -.46 + .30 * m, .10), onhead(s * 1.0, -.46 + .30 * m, .10) + V3(s * .20, .02, .16 + .12 * m)]; Wt.append(('must_' + n, hd(tube(curve(P, 16), np.interp(np.linspace(0, 1, 16), (0, .12, .35, .7, .92, 1), (.10, .165, .19, .105, .045, .01)), 12))))
    o, sm, mw = q['mouth'], q['smile'], q['mw']; a = np.linspace(0, 2 * pi, 28, endpoint=False); x = np.cos(a) * mw * (1 - .1 * o); zc = -.86 - .10 * q['jaw']; z = zc + sm * .16 * (x / mw) ** 2 - .02 + np.where(np.sin(a) > 0, .10 * o * np.sin(a), (.02 + .46 * o) * np.sin(a)); M = onhead(x, z, .03, q['jaw'], q['fat']); D.append(('mouth', hd(M)))
    x = np.linspace(-.8, .8, 11); D.append(('tongue', hd(onhead(np.r_[x, x[::-1]] * mw * .62, np.r_[zc - .06 - .34 * o + .10 * o * (1 - (x / .8) ** 2), (zc - .06 - .40 * o + .0 * x)[::-1]], .035 if o > .3 else -.3, q['jaw'], q['fat']))))
    # the suit
    Z = lambda x, z, f=.035: lean(onbody(x, z, sh, be, f)); Wt.append(('shirt', Z(V3(-.42, .42, .30, 0, -.30), V3(6.12, 6.12, 5.4, 4.62, 5.4), .02)))
    D.append(('tie', Z(V3(-.10, .10, .21, 0, -.21), V3(5.86, 5.86, 4.95, 4.70, 4.95), .07))); D.append(('knot', Z(V3(-.15, .15, .10, -.10), V3(6.12, 6.12, 5.86, 5.86), .10)))
    for s, n in ((-1, 'r'), (1, 'l')):
        Wt.append(('collar_' + n, Z(V3(0, s * .46, s * .40, s * .16), V3(6.14, 6.34, 5.88, 5.80), .14))); Ln.append(('lapel_' + n, Z(s * V3(.44, .80, .66, .78, .10), V3(6.16, 5.42, 5.34, 5.22, 4.42), .05))); Ln.append(('edge_' + n, Z(s * V3(.42, .31, .16, .02), V3(6.14, 5.4, 4.95, 4.46), .05)))
    x = np.zeros(8); Ln.append(('front', Z(x + .02 * be, np.linspace(4.40, 2.42, 8), .05))); a = np.linspace(0, 2 * pi, 13)
    for i, z in enumerate((4.12, 3.55)): Ln.append((f'button{i}', Z(-.13 + .055 * np.cos(a), z + .055 * np.sin(a), .06)))
    Ln.append(('pocket', Z(V3(.72, 1.12), V3(4.86, 4.94), .05))); Wt.append(('hanky', Z(V3(.78, 1.06, 1.0, .90, .80), V3(4.90, 4.95, 5.16, 5.04, 5.14), .055)))
    a = np.linspace(0, 2 * pi, 37)
    for i, (r, z) in enumerate(((1.045, .13), (1.055, .36))): Ln.append((f'band{i}', hat(np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1))))
    # arms and hands: n = side of the picture seen from us
    for s, n in ((-1, 'r'), (1, 'l')):
        S = lean(V3(s * 1.36 * sh, .02, 5.40)) + up_; h = q['h' + n]; W = lean(V3(s * (1.95 * sh), -.25, 2.75)) if h is None else np.asarray(h, float); R = q['h' + n + '_R']; g = q['hand']; A = q['arm']; E = limb(S, W, 1.62 * A, 1.62 * A, lean(np.asarray(q['pole_' + n], float)) - lean(V3(0, 0, 0))); f = W - E; f /= np.linalg.norm(f) + 1e-9
        if R is None: xx = V3(0, -1, 0) * s; xx = xx - f * (xx @ f); xx /= np.linalg.norm(xx) + 1e-9; R = np.stack([xx, np.cross(f, xx), f], 1)
        R = np.asarray(R, float); P = np.concatenate([[S + V3(-s * .80, 0, .10) @ LR.T], [S + V3(-s * .12, 0, .02) @ LR.T], [S * .55 + E * .45], [E + (S - E) / np.linalg.norm(S - E) * .28], [E + (W - E) / np.linalg.norm(W - E) * .28], [E * .4 + W * .6], [W - f * .16]]); D.append(('arm_' + n, tube(curve(P, 26), np.interp(np.linspace(0, 1, 26), (0, .2, .34, .58, .97, 1), (.30, .47, .47, .43, .37, .33)), 16))); Wt.append(('cuff_' + n, tube(curve([W - f * .22, W + R[:, 2] * .06 * g], 5), V3(.30, .325, .325, .325, .30) * (.6 + .4 * g), 16)))
        hand = lambda P: np.asarray(P, float) @ np.diag((g, g, g)) @ R.T + W; D.append(('palm_' + n, hand(palm()))); C = q['curl_' + n]
        for k in range(4): c = C[k if s < 0 else 3 - k]; D.append((f'f{k}_{n}', hand(finger(k, c, q['spread']))))
        D.append(('thumb_' + n, hand(thumb(s, *q['thumb_' + n]))))
        for k in range(4):                                                   # finger nails: one small arc near the tip, on the back
            F_ = hand(finger(k, C[k if s < 0 else 3 - k], q['spread'])).reshape(14, 10, 3); c0, c1, c2 = F_[10].mean(0), F_[12].mean(0), F_[13].mean(0); t = c1 - F_[9].mean(0); t /= np.linalg.norm(t) + 1e-9; b = -R[:, 1]; bk = b - t * (b @ t); bk /= np.linalg.norm(bk) + 1e-9; cu = sum(C[k if s < 0 else 3 - k]); bk = rot_about(np.cross(t, bk), 0.) @ bk; w = np.cross(t, bk); r = .118 * g; a = np.linspace(-1.15, 1.15, 9); Ln.append((f'nail{k}_{n}', c0 + t * .02 * g + bk * r * .97 + np.outer(np.sin(a) * r * .60, w) + np.outer(-np.cos(a) * r * .72 + .30 * r, t) - np.outer(np.abs(np.sin(a)) ** 2 * r * .22, bk)))
    # legs and shoes (in front of us only when he is man-sized)
    for s, n, tz in ((-1, 'r', q['toe'][0]), (1, 'l', q['toe'][1])):
        H = V3(s * .62, 0, 2.62); Fo = np.asarray(q['f' + n], float); an = Fo + V3(0, .12, .38); K = limb(H, an, 1.2, 1.2, V3(0, -1, .1)); D.append(('leg_' + n, tube(curve([H, K, an], 12), np.interp(np.linspace(0, 1, 12), (0, .5, 1), (.58, .43, .36)), 14))); D.append(('shoe_' + n, egg((.40, .78, .30), 9, 16) @ rz(tz).T + Fo + V3(math.sin(tz) * .3, -.30, .27)))
    return dict(dark=D, white=Wt, line=Ln, q=q)
def rot_about(ax, a): ax = ax / (np.linalg.norm(ax) + 1e-9); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
KIND = dict(pupil=('poly',), lid=('patch', 7, 13), mouth=('poly',), tongue=('poly',), tie=('poly',), knot=('poly',), shirt=('poly',), collar=('poly',), hanky=('poly',)); RINGS = dict(torso=28, head=26, ear=12, nose=16, hat=34, eye=18, must=12, arm=16, palm=16, thumb=10, leg=14, shoe=16, cuff=16, f0=10, f1=10, f2=10, f3=10)
if __name__ == '__main__':
    R = banker(mouth=.6, jaw=.4, lid=(.3, .3))                              # (before the import: Blender's helpers have shapes of the same names)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
    from blend_ink_make import *
    def grid(n, m, closed=True): F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m if closed else m - 1)]; return F + ([tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))] if closed else [])
    def build(name, parts, **kw):
        new(); O = []
        for n, V in parts:
            b = n.split('_')[0]; k = KIND.get(b)
            if name == 'gi_line': O.append(wire(n, [V], k=dict(brow=2.3, shut=1.4, mono=.8, band=.9, nail=.55, button=.7, front=.8, pocket=.8, lapel=.9, edge=.8).get(b.rstrip('0123456789'), 1.), lod=1. if b.startswith(('nail', 'button')) else 0.)); continue
            if k is None: m = RINGS[b]; O.append(mesh(n, V, grid(len(V) // m, m), crease=180, k=1.))
            elif k[0] == 'poly': O.append(mesh(n, V, [tuple(range(len(V)))], crease=180, k=dict(tie=.9, knot=.9, pupil=.6).get(b, .9)))
            else: O.append(mesh(n, V, grid(k[1], k[2], False), crease=180, k=.9))
        export(name, O)
    want = sys.argv[1:]
    for g in ('dark', 'white', 'line'):
        if not want or g in want: build('gi_' + g, R[g])
