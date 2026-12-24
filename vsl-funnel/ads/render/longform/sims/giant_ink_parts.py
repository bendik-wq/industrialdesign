"""The banker and his small customer, part by part. Pure numpy shapes whose points always come in the same order: Blender builds them once, the drawing code (../../lab/giant_ink.py) bends the same points into any pose, every frame.
    $BPY giant_ink_parts.py [banker] [props]      -> $LF/sims/bi_gi_dark, bi_gi_white, bi_gi_line, bi_gi_guy ... and the props
Lengths in head widths / 2: his head is 2 wide, he is 9.5 tall with his hat. x right (his left hand is on the right of the picture), y away from us, z up, feet at 0, he looks along -y."""
import math, os, sys
import numpy as np
pi = math.pi; V3 = lambda *a: np.array(a, float)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
unit = lambda v: v / (np.linalg.norm(v) + 1e-9)
# ---- shapes: every solid is n rings of m points
def ring(m): a = np.arange(m) * 2 * pi / m - pi / 2; return np.cos(a), np.sin(a)
def curve(P, n):
    """n points along a polyline with rounded corners (Catmull-Rom), evenly spaced; any number of columns"""
    P = np.asarray(P, float)
    if len(P) == 2: u = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - u) + P[1] * u
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]; u = np.linspace(0, 1, 12, endpoint=i == len(P) - 2)[:, None]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.concatenate(o); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, o[:, k]) for k in range(P.shape[1])], 1)
def rings(prof, m=24, p=2.):
    """rings from a profile [(half width, half depth, z, y of its middle)], p > 2 makes the outline squarer"""
    q = np.asarray(prof, float); c, s = ring(m); k = 2 / p; X = np.sign(c) * np.abs(c) ** k; Y = np.sign(s) * np.abs(s) ** k; return np.stack([q[:, :1] * X, q[:, 1:2] * Y + q[:, 3:4], np.repeat(q[:, 2:3], m, 1)], -1).reshape(-1, 3)
def egg(r, n=13, m=22): u = np.linspace(0.02, .98, n) * pi; r = np.broadcast_to(np.asarray(r, float), 3); return rings(np.stack([np.sin(u) * r[0], np.sin(u) * r[1], -np.cos(u) * r[2], 0 * u], 1), m)
def tube(C, r, m=12, up=(0, 0, 1.), flat=1.):
    """a limb along the points C with a radius per ring; flat < 1 squashes it along `up`"""
    C = np.asarray(C, float); n = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; v = np.asarray(up, float); v = v if np.linalg.norm(np.cross(v, T[0])) > .15 else V3(0, 1, .1); N = np.empty_like(C)
    for i in range(n): v = v - T[i] * (v @ T[i]); v = v / (np.linalg.norm(v) + 1e-9); N[i] = v
    B = np.cross(T, N); c, s = ring(m); r = np.broadcast_to(np.asarray(r, float), n)[:, None, None]; return (C[:, None] + r * (c[None, :, None] * B[:, None] + flat * s[None, :, None] * N[:, None])).reshape(-1, 3)
def tip(n, r0, r1, a=.0, b=.24):
    """radii of a sausage: r0 at the root, r1 near the end, rounded off over the last part b (and the first part a)"""
    u = np.linspace(0, 1, n); r = r0 + (r1 - r0) * u; e = np.clip((u - (1 - b)) / b, 0, 1); r = r * np.sqrt(np.maximum(1 - e ** 2, .0012)); return r * np.sqrt(np.maximum(1 - np.clip((a - u) / a, 0, 1) ** 2, .0012)) if a > 0 else r
def rot_about(ax, a): ax = unit(np.asarray(ax, float)); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def limb(S, W, l1, l2, pole):
    """shoulder, elbow, wrist: two bones, the elbow points toward pole; an arm that is too short is stretched"""
    S, W = np.asarray(S, float), np.asarray(W, float); d = W - S; L = np.linalg.norm(d) + 1e-9; k = max(1., L / ((l1 + l2) * .995)); l1, l2 = l1 * k, l2 * k; u = d / L; a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0., l1 * l1 - a * a)); p = np.asarray(pole, float); p = p - u * (p @ u); return S + u * a + unit(p) * h
# ---------------------------------------------------------------- the banker
NECK = V3(0, 0, 6.42)                                                        # his head turns about it
def headshape(jaw=0., fat=0.):
    """rings from under the chin to the crown, in head space (0 = the height of his eyes)"""
    q = V3(.03, -1.38, .42, -1.34, .82, -1.20, 1.06, -.98, 1.13, -.72, 1.09, -.44, 1.0, -.14, .95, .18, .90, .5, .78, .82, .52, 1.04, .03, 1.16).reshape(-1, 2); q = curve(q, 26); w, z = q[:, 0], q[:, 1]; w = np.maximum(w, .02) + fat * .16 * np.exp(-((z + .95) / .35) ** 2) * (w > .2); d = w * np.interp(z, (-1.4, -.5, .2), (.9, .95, 1.)); y = np.interp(z, (-1.4, -.7, -.1), (-.16, -.08, 0)); z = z - jaw * .34 * smooth((-.5 - z) / .7); return np.stack([w, d, z, y], 1)
def onhead(x, z, off=.02, jaw=0., fat=0.):
    """a point of the face at (x, z): on the skin, `off` in front of it"""
    q = headshape(jaw, fat); x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); w, d, y = (np.interp(z, q[:, 2], q[:, k]) for k in (0, 1, 3)); u = np.clip(x / w, -.98, .98); return np.stack([x, y - d * np.sqrt(1 - u * u) - off, z], -1)
def torso(sh=1., belly=1., coat=0.):
    b = belly; h = .5 + .5 * b; return curve(V3(.03, .03, 2.40, 0, .9 * b, .76, 2.36, 0, 1.38 * b, 1.08 * b, 2.46, 0, 1.56 * b, 1.26 * b, 3.0, -.03, 1.62 * b, 1.30 * b, 3.6, -.05, 1.60 * h, 1.20 * b, 4.2, -.04, 1.56 * sh, 1.06, 4.8, -.02, 1.55 * sh, .95, 5.3, 0, 1.42 * sh, .84, 5.72, 0, 1.08 * sh, .72, 6.02, 0, .70, .60, 6.24, 0, .52, .5, 6.44, -.02, .48, .46, 6.62, -.04).reshape(-1, 4), 30) - np.array((0, 0, 1., 0)) * 0 if not coat else (lambda q: np.c_[q[:, :2], q[:, 2] - coat * np.clip((3.4 - q[:, 2]) / 1.04, 0, 1), q[:, 3]])(torso(sh, belly))
def onbody(x, z, sh=1., belly=1., off=.03): q = torso(sh, belly)[4:]; x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); w, d, y = (np.interp(z, q[:, 2], q[:, k]) for k in (0, 1, 3)); u = np.clip(x / w, -.97, .97); return np.stack([x, y - d * (1 - np.abs(u) ** 2.3) ** (1 / 2.3) - off, z], -1)
HAT = np.concatenate([curve([(.02, .02, .0, 0), (.7, .7, .0, 0), (1.05, 1.04, -.02, 0), (1.32, 1.29, .03, 0), (1.47, 1.42, .13, 0), (1.50, 1.45, .17, 0), (1.45, 1.41, .19, 0), (1.22, 1.2, .11, 0), (1.05, 1.05, .10, 0)], 16), curve([(1.04, 1.04, .12, 0), (1.04, 1.04, .34, 0), (1.05, 1.05, .56, 0), (1.0, 1.0, .82, 0), (.84, .84, 1.06, 0), (.56, .56, 1.22, 0), (.26, .26, 1.29, 0), (.02, .02, 1.30, 0)], 18)])
FX = (.40, .135, -.135, -.385); FL = (.52, .60, .56, .44)                    # index to little finger: where they sit across the hand (toward the thumb is +), how long
def finger(k, curl, side, spread=0., r=1.):
    """one finger in the space of the hand: wrist at 0, fingers along z, they curl toward +y (the palm side). curl = three angles"""
    b = V3(-side * FX[k], -.02, .60 + .05 * (1 - abs(k - 1.4))); s = side * math.sin(spread * (k - 1.5)); a = 0.; P = [b - V3(0, 0, .22), b]
    for c, l in zip(curl, (.44, .32, .24)): a += c; P.append(P[-1] + FL[k] * l * 1.25 * V3(s * math.cos(a), math.sin(a), math.cos(a)))
    return tube(curve(P, 18), tip(18, .150 * r, .130 * r, 0, .19), 14, up=(1, 0, 0))
def thumb(side, out=.8, curl=.3, r=1.):
    b = V3(-side * .34, .06, .16); d0 = unit(V3(-side * math.sin(out), .30, math.cos(out))); d1 = unit(V3(-side * math.sin(out - curl), .45, math.cos(out - curl))); return tube(curve([b, b + d0 * .34, b + d0 * .34 + d1 * .34], 16), tip(16, .17 * r, .138 * r, 0, .26), 14, up=(0, 1, 0))
def palm(): return rings(curve([(.03, .03, -.10, 0), (.27, .20, -.06, 0), (.33, .22, .08, .01), (.44, .23, .26, .02), (.52, .22, .44, .02), (.53, .20, .58, .01), (.46, .15, .68, 0), (.03, .03, .72, 0)], 14), 22, 2.6)
P0 = dict(jaw=0., mouth=.0, smile=.5, mw=.42, brow=(0., 0.), browz=(0., 0.), lid=(.0, .0), lidc=0., gaze=(0., 0.), eye=1., head=(0., 0., 0.), headp=(0., 0., 0.), hat=(0., 0., 0.), hatr=(0., 0., 0.), must=0., lean=(0., 0., 0.), sh=1., belly=1., shrug=0., fat=0., pupil=1., breath=0.,
          hl=None, hr=None, hl_R=None, hr_R=None, curl_l=((.35, .4, .3),) * 4, curl_r=((.35, .4, .3),) * 4, spread=.12, thumb_l=(.8, .3), thumb_r=(.8, .3), hand=1., coat=0., pole_l=(.6, .5, -1.), pole_r=(-.6, .5, -1.), fl=(.62, -.1, 0.), fr=(-.62, -.1, 0.), toe=(.18, -.18), arm=1.)
"""the pose. head = turn, nod, tilt (radians; nod > 0 looks down); headp = where the head is shifted to; gaze = right, down (-1..1); lid 0 open .. 1 shut for his (left of the picture, right of the picture) eye; lidc > 0 shut eyes laugh;
brow = lift (each), browz = tilt (each, > 0 inner end up: worried); mouth 0..1 open, smile -1..1; must lifts the ends of the moustache; hat = lift off the head (x, y, z), hatr = its turn;
lean = whole upper body turn, nod, tilt; hl / hr = where the wrist is (body space) of the hand on the right / left of the picture, *_R = 3x3 turn of that hand (columns: across, palm side, along the fingers); None = hangs down; curl_l / curl_r = three angles for each finger, index first; thumb = (out, curl); fl / fr feet; shrug lifts the shoulders; coat = how much longer his coat is (a giant's goes down behind the houses)"""
def headframe(q):
    """where his head is in this pose: head space -> body space as (turn, middle)"""
    HR = rz(q['head'][0]) @ rx(q['head'][1]) @ ry(q['head'][2]); LR = rz(q['lean'][0]) @ rx(q['lean'][1]) @ ry(q['lean'][2]); hip = V3(0, 0, 2.7); neck = (NECK - hip) @ LR.T + hip + np.asarray(q['headp'], float); R = LR @ HR; return R, neck + R @ V3(0, -.08, 1.18)
def hatframe(q):
    R, m = headframe(q); HX = rx(-.05 + q['hatr'][1]) @ ry(q['hatr'][2]) @ rz(q['hatr'][0]); at_ = m + R @ (V3(0, 0, .70) + np.asarray(q['hat'], float)); return (R @ HX if q.get('hatM') is None else np.asarray(q['hatM'], float)), at_      # hatM = its turn in body space when it is not on his head
def grip(fwd, palm_):
    """turn of a hand whose fingers point along fwd and whose palm faces palm_ (body space)"""; f = unit(np.array(fwd, float)); a = np.array(palm_, float); a = unit(a - f * (a @ f)); return np.stack([np.cross(a, f), a, f], 1)
PINCH = dict(curl=((.32, 1.82, .52), (.40, .45, .35), (.22, .35, .30), (.05, .25, .25)), thumb=(.32, .44), at=lambda s: V3(-s * .417, .27, .70))      # thumb and index meet at `at` (hand space; s = -1 left of the picture, 1 right)
def banker(**kw):
    """the points of every part for this pose -> dict(dark=[(name, V)], white=[...], line=[...], q=the pose), body space"""
    q = {**P0, **kw}; D, Wt, Ln = [], [], []; sh, be = q['sh'], q['belly'] * (1 + .02 * q['breath']); ey = q['eye']; LR = rz(q['lean'][0]) @ rx(q['lean'][1]) @ ry(q['lean'][2]); hip = V3(0, 0, 2.7); lean = lambda P: (np.asarray(P, float) - hip) @ LR.T + hip; up_ = V3(0, 0, .42 * q['shrug'])
    R_, mid = headframe(q); hd = lambda P: np.asarray(P, float) @ R_.T + mid; T = torso(sh, be, q['coat']); T[:, 2] += .30 * q['shrug'] * smooth((T[:, 2] - 5.0) / .9) * (T[:, 2] < 6.1); D.append(('torso', lean(rings(T, 40, 2.3)))); D.append(('head', hd(rings(headshape(q['jaw'], q['fat']), 40, 2.15))))
    for s, n in ((-1, 'r'), (1, 'l')): D.append(('ear_' + n, hd(egg((.13, .2, .28), 11, 16) + V3(s * 1.03, .06, -.12))))
    D.append(('nose', hd(egg((.27, .30, .25), 13, 22) + onhead(0, -.16, .10)))); HR_, hm = hatframe(q); hat = lambda P: np.asarray(P, float) @ HR_.T + hm; D.append(('hat', hat(rings(HAT, 48))))
    for j, (s, n) in enumerate(((-1, 'r'), (1, 'l'))):                      # eyes: white ball, dark pupil, a lid that comes down over it
        r = .25 * ey; e = onhead(s * .345, .11, -.05 - .02 * ey); Wt.append(('eye_' + n, hd(egg((r, r * .72, r * 1.12), 13, 26) + e))); g = unit(V3(q['gaze'][0] * .55, -1, -q['gaze'][1] * .5)); pr = .118 * ey ** .5 * q['pupil']; a = np.arange(20) * 2 * pi / 20; f = e + g * r * .74 + V3(0, -.05, 0); D.append(('pupil_' + n, hd(np.stack([f[0] + pr * np.cos(a), f[1] * np.ones(20), f[2] + pr * 1.12 * np.sin(a)], 1))))
        l = float(np.clip(q['lid'][j], 0, 1)); x = np.linspace(-1, 1, 13); R = r * 1.16; zt = R * 1.12 * np.sqrt(np.maximum(0, 1 - (x * .995) ** 2)) * 1.05; edge = zt * (1 - 2 * smooth(l)) + .10 * r * (1 - x * x) * (1 - l)
        u = np.linspace(0, 1, 7)[:, None]; z = zt[None] * (1 - u) + edge[None] * u; X = np.repeat(x[None] * R, 7, 0); Y = -np.sqrt(np.maximum(0, 1.02 - (X / (R * 1.01)) ** 2 - (z / (R * 1.2)) ** 2)) * r * .80 - .07; L_ = np.stack([X, Y, z], -1); D.append(('lid_' + n, hd(L_.reshape(-1, 3) + e))); Ln.append(('lidline_' + n, hd(L_[-1] + e + V3(0, -.02, 0))))
        x = np.linspace(-1, 1, 9); Ln.append(('shut_' + n, hd(np.stack([x * r * 1.05, -.24 - .05 * (1 - x * x), (r * (.42 - .95 * x * x) if q['lidc'] > 0 else r * (-.62 + .55 * x * x))], 1) + e))); bz = .47 + .16 * q['brow'][j] + .10 * (1 - x * x) - .16 * q['browz'][j] * (x * s); Ln.append(('brow_' + n, hd(onhead(s * .37 + x * .28, bz, .09))))
    for s, n in ((-1, 'r'), (1, 'l')):                                      # the moustache: two horns of white, one pen line in each
        m = q['must']; C = curve([onhead(s * .02, -.43, .10), onhead(s * .30, -.47 + .02 * m, .17), onhead(s * .66, -.56 + .10 * m, .12), onhead(s * .96, -.46 + .30 * m, .10), onhead(s * 1.0, -.46 + .30 * m, .10) + V3(s * .20, .02, .16 + .12 * m)], 22); r = np.interp(np.linspace(0, 1, 22), (0, .12, .35, .7, .92, 1), (.10, .165, .19, .105, .045, .01)); Wt.append(('must_' + n, hd(tube(C, r, 18)))); k = np.arange(3, 16); Ln.append(('mline_' + n, hd(C[k] + np.stack([0 * k, -r[k] * .99, -r[k] * (.10 + .25 * np.linspace(-1, 1, len(k)))], 1) + V3(0, -.015, 0))))
    o, sm, mw = q['mouth'], q['smile'], q['mw']; a = np.linspace(0, 2 * pi, 28, endpoint=False); x = np.cos(a) * mw * (1 - .1 * o); zc = -.86 - .10 * q['jaw']; z = zc + sm * .16 * (x / mw) ** 2 - .02 + np.where(np.sin(a) > 0, .10 * o * np.sin(a), (.02 + .46 * o) * np.sin(a)); D.append(('mouth', hd(onhead(x, z, .03, q['jaw'], q['fat']))))
    x = np.linspace(-.8, .8, 11); D.append(('tongue', hd(onhead(np.r_[x, x[::-1]] * mw * .62, np.r_[zc - .06 - .34 * o + .10 * o * (1 - (x / .8) ** 2), (zc - .06 - .40 * o + .0 * x)[::-1]], .035 if o > .3 else -.3, q['jaw'], q['fat']))))
    # the suit: the linen follows the chest
    Z = lambda x, z, f=.035: lean(onbody(x, z, sh, be, f)); z = np.linspace(6.16, 4.60, 9); w = np.interp(z, (4.60, 5.4, 6.16), (.01, .29, .44)); Wt.append(('shirt', Z(w[:, None] * np.linspace(-1, 1, 7), np.repeat(z[:, None], 7, 1), .03).reshape(-1, 3)))
    z = np.linspace(5.90, 4.72, 8); w = np.interp(z, (4.72, 4.95, 5.90), (.01, .20, .09)); D.append(('tie', Z(w[:, None] * np.linspace(-1, 1, 4), np.repeat(z[:, None], 4, 1), .065).reshape(-1, 3))); D.append(('knot', Z(V3(-.16, .16, .10, -.10), V3(6.14, 6.14, 5.86, 5.86), .10)))
    for s, n in ((-1, 'r'), (1, 'l')):
        Wt.append(('collar_' + n, Z(V3(0, s * .46, s * .42, s * .16), V3(6.16, 6.36, 5.90, 5.80), .13))); Ln.append(('lapel_' + n, Z(s * V3(.46, .80, .64, .78, .06), V3(6.16, 5.42, 5.36, 5.22, 4.44), .055))); Ln.append(('edge_' + n, Z(s * V3(.44, .29, .15, .01), V3(6.16, 5.4, 4.98, 4.60), .055)))
    zf = np.linspace(4.42, 2.50, 8); fr_ = Z(np.zeros(8) + .02 * be, zf, .05); fr_[:, 2] -= q['coat'] * np.clip((3.4 - zf) / 1.04, 0, 1); Ln.append(('front', fr_)); a = np.linspace(0, 2 * pi, 13)
    for i, z in enumerate((4.12, 3.55)): Ln.append((f'button{i}', Z(-.15 + .06 * np.cos(a), z + .06 * np.sin(a), .06)))
    Ln.append(('pocket', Z(V3(.70, 1.12), V3(4.86, 4.94), .05))); Wt.append(('hanky', Z(V3(.76, 1.06, 1.02, .90, .80), V3(4.90, 4.95, 5.20, 5.07, 5.18), .06))); a = np.linspace(0, 2 * pi, 37)
    for i, (r, z) in enumerate(((1.05, .16), (1.055, .38))): Ln.append((f'band{i}', hat(np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1))))
    # arms and hands: n = side of the picture seen from us
    for s, n in ((-1, 'r'), (1, 'l')):
        S = lean(V3(s * 1.36 * sh, .02, 5.40)) + up_; h = q['h' + n]; W = lean(V3(s * (1.95 * sh), -.25, 2.75)) if h is None else np.asarray(h, float); R = q['h' + n + '_R']; g = q['hand']; A = q['arm']; E = limb(S, W, 1.62 * A, 1.62 * A, LR @ np.asarray(q['pole_' + n], float)); f = unit(W - E)
        if R is None: xx = V3(0, -1, 0) * s; xx = unit(xx - f * (xx @ f)); R = np.stack([xx, np.cross(f, xx), f], 1)
        R = np.asarray(R, float); P = [S + LR @ V3(-s * .80, 0, .10), S + LR @ V3(-s * .12, 0, .02), S * .55 + E * .45, E + unit(S - E) * .28, E + unit(W - E) * .28, E * .4 + W * .6, W - f * .16]; D.append(('arm_' + n, tube(curve(P, 34), np.interp(np.linspace(0, 1, 34), (0, .2, .34, .58, .97, 1), (.30, .47, .47, .43, .37, .33)), 22))); Wt.append(('cuff_' + n, tube(curve([W - f * .22, W + R[:, 2] * .06 * g], 6), V3(.30, .325, .325, .325, .325, .30) * (.6 + .4 * g), 22)))
        hand = lambda P: np.asarray(P, float) * g @ R.T + W; D.append(('palm_' + n, hand(palm()))); C = q['curl_' + n]
        for k in range(4): D.append((f'f{k}_{n}', hand(finger(k, C[k], s, q['spread']))))
        D.append(('thumb_' + n, hand(thumb(s, *q['thumb_' + n]))))
        for k in range(4):                                                   # finger nails: one small arc near the tip, on the back
            F_ = hand(finger(k, C[k], s, q['spread'])).reshape(18, 14, 3); c0, c1 = F_[13].mean(0), F_[16].mean(0); t = unit(c1 - F_[11].mean(0)); bk = -R[:, 1] * math.cos(sum(C[k])) + R[:, 2] * math.sin(sum(C[k])); bk = unit(bk - t * (bk @ t)); w = np.cross(t, bk); r = .125 * g; a = np.linspace(-1.2, 1.2, 9); Ln.append((f'nail{k}_{n}', c0 + bk * r * 1.02 + np.outer(np.sin(a) * r * .62, w) + np.outer(-np.cos(a) * r * .8 + .35 * r, t) - np.outer(np.sin(a) ** 2 * r * .20, bk)))
    for s, n, tz in ((-1, 'r', q['toe'][0]), (1, 'l', q['toe'][1])):        # legs and shoes (only seen when he is man-sized)
        H = V3(s * .62, 0, 2.62); Fo = np.asarray(q['f' + n], float); an = Fo + V3(0, .12, .38); K = limb(H, an, 1.2, 1.2, V3(0, -1, .1)); D.append(('leg_' + n, tube(curve([H, K, an], 16), np.interp(np.linspace(0, 1, 16), (0, .5, 1), (.58, .43, .36)), 18))); D.append(('shoe_' + n, egg((.40, .78, .30), 13, 22) @ rz(tz).T + Fo + V3(math.sin(tz) * .3, -.30, .27)))
    return dict(dark=D, white=Wt, line=Ln, q=q)
KIND = dict(pupil=('poly',), lid=('patch', 7, 13), mouth=('poly',), tongue=('poly',), tie=('patch', 8, 4), knot=('poly',), shirt=('patch', 9, 7), collar=('poly',), hanky=('poly',)); RINGS = dict(torso=40, head=40, ear=16, nose=22, hat=48, eye=26, must=18, arm=22, palm=22, thumb=14, leg=18, shoe=22, cuff=22, f0=14, f1=14, f2=14, f3=14)
WEIGHT = dict(brow=2.3, shut=1.5, lidline=1.2, mline=.7, band=.9, nail=.55, button=.7, front=.85, pocket=.8, lapel=.9, edge=.8, pupil=.6, nose=1., ear=.9)
if __name__ == '__main__':
    PARTS = banker(mouth=.6, jaw=.4, lid=(.3, .3))                              # (before the import: Blender's helpers have shapes of the same names)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
    from blend_ink_make import *
    def grid(n, m, closed=True): F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m if closed else m - 1)]; return F + ([tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))] if closed else [])
    def build(name, parts, plain=()):
        """plain = parts that are fill only, no lines of their own"""
        new(); O = []
        for n, V in parts:
            b = n.split('_')[0]; b0 = b.rstrip('0123456789'); k = KIND.get(b); w = WEIGHT.get(b, WEIGHT.get(b0, 1.))
            if name.endswith('line'): O.append(wire(n, [V], k=w, lod=1. if b0 in ('nail', 'button') else 0.))
            elif k is None: m = RINGS[b]; O.append(mesh(n, V, grid(len(V) // m, m), crease=180, k=w))
            elif k[0] == 'poly': O.append(mesh(n, V, [tuple(range(len(V)))], crease=180, k=w))
            else: O.append(mesh(n, V, grid(k[1], k[2], False), crease=180, k=w))
        export(name, O)
        if plain: f = f'{OUT}/bi_{name}.npz'; d = dict(np.load(f)); q = np.isin(d['vp'][d['E'][:, 0]], [i for i, n in enumerate(d['names']) if str(n).split('_')[0] in plain]); d['EM'][q] = 0; np.savez_compressed(f, **d)
    def flat(n, P, y=0., **k): return sheet(n, [(x, y, z) for x, z in P], **k)
    def props():
        """small things he takes: a signed paper, a car, a house, a shop; and what he offers in the end"""
        new(); prism('walls', [(-1.1, 0), (1.1, 0), (1.1, 1.25), (0, 2.15), (-1.1, 1.25)], 1.7, (0, .85, 0)); t = math.atan2(.9, 1.1); L = math.hypot(.9, 1.1) + .28
        for s, n in ((-1, 'roof_l'), (1, 'roof_r')): box(n, (L, 2.0, .10), (s * L / 2 * math.cos(t), .85, 2.24 - L / 2 * math.sin(t)), (0, s * t, 0))
        flat('door', [(-.62, .02), (-.12, .02), (-.12, .92), (-.62, .92)], -.03); flat('win', [(.22, .42), (.78, .42), (.78, .92), (.22, .92)], -.03); wire('bars', [[(.5, -.04, .42), (.5, -.04, .92)], [(.22, -.04, .67), (.78, -.04, .67)]], k=.7, lod=1.); box('chim', (.26, .3, .6), (.62, 1.0, 2.0)); export('gi_house')
        new(); box('walls', (2.4, 1.6, 1.9), (0, .8, .95)); A = [mesh('aw', [(x, 0, .5), (x + .4, 0, .5), (x + .4, -.62, 0), (x, -.62, 0), (x, -.62, -.12), (x + .4, -.62, -.12)], [(0, 3, 2, 1), (3, 4, 5, 2)], (0, -.02, 1.22)) for x in np.arange(-1.2, 1.15, .4)]; join('awning', A); flat('door', [(.32, .02), (.86, .02), (.86, 1.12), (.32, 1.12)], -.03); flat('win', [(-.95, .32), (.08, .32), (.08, 1.12), (-.95, 1.12)], -.03); export('gi_shop')
        new(); B_ = [(-1.5, .28), (1.5, .28), (1.52, .72), (1.05, .86), (.62, 1.32), (-.62, 1.32), (-1.02, .88), (-1.5, .74)]; prism('body', B_, 1.2, (0, .6, 0), k=1.05); flat('glass', [(-.80, .88), (-.05, .88), (-.05, 1.2), (-.55, 1.2)], -.03); flat('glass2', [(.06, .88), (.84, .88), (.55, 1.2), (.06, 1.2)], -.03)
        for x, n in ((-.86, 'w1'), (.86, 'w2')): lathe(n, [(.02, -.09), (.30, -.09), (.30, .09), (.02, .09)], 20, (x, .02, .30), (math.pi / 2, 0, 0)); export
        export('gi_car')
        new(); flat('page', [(-.62, 0), (.62, 0), (.62, 1.66), (-.62, 1.66)]); wire('text', [[(-.42, -.02, z), (.42, -.02, z)] for z in (1.36, 1.14, .92, .70)], k=.7); wire('sign', [[(-.40 + .8 * u, -.02, .30 + .10 * math.sin(u * 19) * (1 - .5 * u)) for u in np.linspace(0, 1, 22)]], k=1.1); export('gi_paper')
        new(); O = []                                                       # a hat full of money: notes that stand in it like flowers (0 = the height of the brim)
        for i, (x, y, z, t) in enumerate([(-.92, .34, .10, -34), (-.46, .30, .30, -15), (.02, .34, .36, 3), (.50, .30, .28, 17), (.94, .34, .08, 36), (-.66, -.12, -.10, -22), (-.10, -.16, .04, -5), (.44, -.12, -.06, 13)]):
            Rz = Euler((.0, math.radians(t), 0)).to_matrix(); f = lambda a, b, y_=0.: tuple(Rz @ Vector((a, y_, b)) + Vector((x * .92, y + .03 * i, z))); O.append(sheet(f'n{i}', [f(-.31, -.62), (f(.31, -.62)), f(.31, .62), f(-.31, .62)], col='g')); O.append(wire(f'c{i}', [[f(.15 * math.cos(b), .15 * math.sin(b) + .18, -.012) for b in np.linspace(0, 6.283, 15)]], col='g', k=.7, lod=1.))
        export('gi_money', O)
    want = sys.argv[1:]
    if not want or 'banker' in want: build('gi_dark', PARTS['dark'], plain=('lid',)); build('gi_white', PARTS['white'], plain=('shirt',)); build('gi_line', PARTS['line'])
    if not want or 'props' in want: props()
