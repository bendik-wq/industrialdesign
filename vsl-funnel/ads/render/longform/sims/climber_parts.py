"""The little man of lab/climber.py, part by part, and the things he drags about. Pure numpy: the points of every part always come in the same order, so Blender only has to say once which of them form a face, and the drawing code bends them into any pose.
    $BPY climber_parts.py [man] [machine] [props]      -> $LF/sims/bi_cl_dark, bi_cl_white, bi_cl_line, bi_cl_cap, bi_cl_wash ...
Lengths in body heights (1 = him). His own space: x to HIS left (picture right when he faces us), y behind him, z up; he looks along -y."""
import math, os, sys
import numpy as np
pi = math.pi; V3 = lambda *a: np.array(a, float)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
def ring(m): a = np.arange(m) * 2 * pi / m - pi / 2; return np.cos(a), np.sin(a)
def curve(P, n):
    """n points along a polyline with rounded corners, evenly spaced; any number of columns"""
    P = np.asarray(P, float)
    if len(P) == 2: u = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - u) + P[1] * u
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]; u = np.linspace(0, 1, 10, endpoint=i == len(P) - 2)[:, None]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.concatenate(o); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, o[:, k]) for k in range(P.shape[1])], 1)
def rings(prof, m=20, p=2.):
    """rings from a profile [(half width, half depth, z, y of its middle)], p > 2 makes the outline squarer"""
    q = np.asarray(prof, float); c, s = ring(m); k = 2 / p; X = np.sign(c) * np.abs(c) ** k; Y = np.sign(s) * np.abs(s) ** k; return np.stack([q[:, :1] * X, q[:, 1:2] * Y + q[:, 3:4], np.repeat(q[:, 2:3], m, 1)], -1).reshape(-1, 3)
def egg(r, n=11, m=16): u = np.linspace(.03, .97, n) * pi; r = np.broadcast_to(np.asarray(r, float), 3); return rings(np.stack([np.sin(u) * r[0], np.sin(u) * r[1], -np.cos(u) * r[2], 0 * u], 1), m)
def tube(C, r, m=12, up=(0, 0, 1.), flat=1.):
    """a limb along the points C with a radius per ring; flat < 1 squashes it along `up`"""
    C = np.asarray(C, float); n = len(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; v = np.asarray(up, float); v = v if np.linalg.norm(np.cross(v, T[0])) > .15 else V3(.1, 1, .1); N = np.empty_like(C)
    for i in range(n): v = v - T[i] * (v @ T[i]); v = v / (np.linalg.norm(v) + 1e-9); N[i] = v
    B = np.cross(T, N); c, s = ring(m); r = np.broadcast_to(np.asarray(r, float), n)[:, None, None]; return (C[:, None] + r * (c[None, :, None] * B[:, None] + flat * s[None, :, None] * N[:, None])).reshape(-1, 3)
def tip(n, r0, r1, a=.0, b=.24):
    """radii of a sausage: r0 at the root, r1 near the end, rounded off over the last part b (and the first part a)"""
    u = np.linspace(0, 1, n); r = r0 + (r1 - r0) * u; e = np.clip((u - (1 - b)) / b, 0, 1); r = r * np.sqrt(np.maximum(1 - e ** 2, .002)); return r * np.sqrt(np.maximum(1 - np.clip((a - u) / a, 0, 1) ** 2, .002)) if a > 0 else r
def limb(S, W, l1, l2, pole):
    """shoulder, elbow, wrist: two bones, the elbow points toward pole; a reach that is too far is stretched (never more than a few percent if the moves are right)"""
    S, W = np.asarray(S, float), np.asarray(W, float); d = W - S; L = np.linalg.norm(d) + 1e-9; k = max(1., L / ((l1 + l2) * .9995)); l1, l2 = l1 * k, l2 * k; u = d / L; a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0., l1 * l1 - a * a)); p = np.asarray(pole, float); p = p - u * (p @ u); return S + u * a + unit(p) * h
def turn(v):
    """a turn by |v| radians about v"""
    a = np.linalg.norm(v)
    if a < 1e-9: return np.eye(3)
    x, y, z = np.asarray(v, float) / a; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def aside(R):
    """the opposite of turn(): matrix -> axis * angle"""
    c = np.clip((np.trace(R) - 1) / 2, -1, 1); a = math.acos(c); v = np.array((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1])) / 2; s = np.linalg.norm(v)
    if s > 1e-6: return v / s * a
    if c > 0: return v
    k = int(np.argmax(np.diag(R))); e = R[:, k] + np.eye(3)[k]; return e / np.linalg.norm(e) * pi
def bent(a, b, u): """a turn between two turns"""; return a @ turn(aside(a.T @ b) * u)
# ---------------------------------------------------------------- his measures
UA, FA, TH, SH = .186, .182, .228, .220                                      # upper arm, forearm (to the wrist), thigh, shin (to the ankle)
HIP, SHO, SPINE, ANK = .046, .098, .142, .054                                # half the distance between the hips / the shoulders, half the spine, ankle above the sole
HEAD = 1.34                                                                 # his head is a little too big, like every good small figure's
HAND = .086                                                                 # one hand unit; wrist to finger tips is about 1.25 of them
STAND = TH + SH + ANK - .012                                                # height of the hips when he stands with his knees just off straight
P0 = dict(pel=(0, 0, STAND), Rp=None, Rc=None, Rh=None, hl=None, hr=None, Hl=None, Hr=None, cl=.55, cr=.55, fl=None, fr=None, Fl=None, Fr=None, el=None, er=None, kl=None, kr=None,
          gaze=(0., 0.), lid=0., brow=0., angry=0., mouth=0., smile=.25, sl=0., sr=0., grit=0., hair=(0., 0.))
"""the pose. pel = hips; Rp, Rc, Rh = turn of hips, chest, head; hl, hr = wrists; Hl, Hr = turn of the hands (columns: toward the little finger side, out of the back of the hand... see grip()); cl, cr = how closed the fingers are (0 flat, 1 fist); fl, fr = ankles; Fl, Fr = turn of the feet;
el, er, kl, kr = where elbows and knees point; sl, sr = shoulders lifted (0..1); gaze right / down -1..1, lid 0 open 1 shut, brow lift, angry = inner ends down, mouth 0..1 open, smile -1..1, grit = teeth; hair = how much the tip of the drop swings to his left / lifts"""
def grip(fwd, palm):
    """turn of a hand whose fingers point along fwd and whose palm faces `palm`"""; f = unit(fwd); a = np.asarray(palm, float); a = unit(a - f * (a @ f)); return np.stack([np.cross(a, f), a, f], 1)
def foot(toe, sole):
    """turn of a foot whose toes point along `toe` and whose sole faces `sole`"""; d = unit(sole); t = np.asarray(toe, float); t = unit(t - d * (t @ d)); return np.stack([np.cross(-t, -d), -t, -d], 1)
FX = (.30, .0, -.30)                                                         # three fingers and a thumb: the hand every cartoonist draws, because it still reads when it is small
def finger(k, c, side):
    b = V3(-side * FX[k], -.01, .52 + .05 * (k == 1)); a = 0.; P = [b - V3(0, 0, .24), b]
    for q, l in ((c * .9, .30), (c * 1.55, .26), (c * 1.1, .20)): a += q; P.append(P[-1] + (1.06 if k == 1 else .96) * l * V3(0, math.sin(a), math.cos(a)))
    return tube(curve(P, 13), tip(13, .175, .155, 0, .2), 10, up=(1, 0, 0))
def thumb(side, c):
    b = V3(-side * .32, .05, .12); o = .95 - .55 * c; d0 = unit(V3(-side * math.sin(o), .25 + .5 * c, math.cos(o))); d1 = unit(V3(-side * math.sin(o - .5 - .5 * c), .35 + .7 * c, math.cos(o - .5))); return tube(curve([b, b + d0 * .32, b + d0 * .32 + d1 * .30], 11), tip(11, .185, .155, 0, .28), 10, up=(0, 1, 0))
def palm(): return rings(curve([(.05, .05, -.16, 0), (.25, .19, -.10, 0), (.31, .21, .06, .01), (.42, .22, .24, .02), (.47, .21, .42, .01), (.42, .17, .56, 0), (.05, .05, .62, 0)], 11), 16, 2.5)
def headprof():
    """from under the chin to the crown; 0 = the height of his eyes"""
    q = V3(.004, -.088, .026, -.086, .046, -.076, .060, -.056, .0665, -.030, .068, -.004, .067, .020, .063, .044, .050, .066, .028, .079, .003, .084).reshape(-1, 2); q = curve(q, 18); w, z = np.maximum(q[:, 0], .003), q[:, 1]; d = w * np.interp(z, (-.09, -.03, .02, .08), (.92, 1.02, 1.12, 1.12)); y = np.interp(z, (-.09, -.03, .03, .08), (-.012, -.003, .006, .010)); return np.stack([w, d, z, y], 1)
HP = headprof()
def onhead(x, z, off=.002):
    """a point of the face: on the skin at (x, z), `off` in front of it"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); w, d, y = (np.interp(z, HP[:, 2], HP[:, k]) for k in (0, 1, 3)); u = np.clip(x / w, -.98, .98); return np.stack([x, y - d * np.sqrt(1 - u * u) - off, z], -1)
def hairdrop(n=10, m=30):
    """the black drop: a thick head of hair, parted in the middle, long at the sides. Rings from the crown down to the hairline"""
    a = np.arange(m) * 2 * pi / m - pi / 2; f = np.abs(((a + pi / 2 + pi) % (2 * pi)) - pi)                    # angle from the middle of his forehead
    lo = np.interp(f, (0., .13, .34, .62, .90, 1.12, 1.36, 1.62, 1.9, 2.4, pi), (.066, .056, .034, .012, -.012, -.026, -.030, -.020, -.040, -.060, -.066))     # how far down it hangs
    u = np.linspace(0, 1, n)[:, None]; r = np.array((.087, .100, .110)); th = u ** .95 * np.arccos(np.clip((lo - .004) / r[2], -1, 1))[None]; q = np.sin(th); X = np.sin(a + pi / 2)[None] * q * r[0]; Y = -np.cos(a + pi / 2)[None] * q * r[1] + .010; Z = np.cos(th) * r[2] + .004
    k = np.exp(-((f - .42) / .30) ** 2)[None] * u ** 2; Y = Y - .009 * k; Z = Z + .010 * np.exp(-((f - .45) / .30) ** 2)[None] * np.sin(u * pi) - .008 * np.exp(-(f / .16) ** 2)[None] * np.sin(u * pi) ** 2; return np.stack([X, Y, Z], -1).reshape(-1, 3)
def lock(swing=0., lift=0.):
    """the tip of the drop: one strand that falls over his forehead and is always a little late"""
    C = curve([(.006, -.070, .080), (.002 + .002 * swing, -.090, .072 + .002 * lift), (-.010 + .009 * swing, -.0985 - .003 * lift, .056 + .006 * lift), (-.021 + .018 * swing, -.0985 - .009 * lift, .037 + .016 * lift), (-.028 + .028 * swing, -.0940 - .014 * lift, .017 + .028 * lift)], 12); return tube(C, tip(12, .015, .006, 0, .35), 10, up=(1, 0, 0), flat=.6)
def crew(n=10, m=30):
    """short hair, for the second man"""
    a = np.arange(m) * 2 * pi / m - pi / 2; f = np.abs(((a + pi / 2 + pi) % (2 * pi)) - pi); lo = np.interp(f, (0., .7, 1.0, 1.3, 1.6, 2.2, pi), (.044, .042, .020, -.004, -.010, -.036, -.046)); u = np.linspace(0, 1, n)[:, None]; th = u * np.arccos(np.clip(lo / .096, -1, 1))[None]; q = np.sin(th); return np.stack([np.sin(a + pi / 2)[None] * q * .0785, -np.cos(a + pi / 2)[None] * q * .092 + .007, np.cos(th) * .096 + .003], -1).reshape(-1, 3)
SHOE = 1.12
def shoe():
    """ankle at 0, toes along -y, sole at z = -ANK. Rings from the heel to the toe"""
    q = np.array([(.006, -.044, .000, .046), (.022, -.048, .010, .043), (.027, -.048, .018, .030), (.028, -.048, .024, .010), (.029, -.048, .016, -.014), (.032, -.048, .000, -.040), (.034, -.048, -.010, -.066), (.032, -.048, -.016, -.086), (.022, -.047, -.022, -.099), (.006, -.042, -.030, -.104)]); q = curve(q, 15); m = 16; a = np.arange(m) * 2 * pi / m; o = []
    for w, lo, hi, y in q: v = np.abs(np.sin(a)); z = np.where(np.sin(a) > 0, v ** .9 * (hi - lo) * .72, -v ** .5 * (hi - lo) * .28) + lo + (hi - lo) * .28; o.append(np.stack([np.cos(a) * w, 0 * a + y, z], 1))
    return np.concatenate(o) * SHOE
def spine(q):
    """hips -> (points, turns) of 3 stations: hips, middle, neck base; and the turn of the head"""
    Rp = np.eye(3) if q['Rp'] is None else np.asarray(q['Rp'], float); Rc = Rp if q['Rc'] is None else np.asarray(q['Rc'], float); Rh = Rc if q['Rh'] is None else np.asarray(q['Rh'], float); P = np.asarray(q['pel'], float); A = P + Rp[:, 2] * SPINE; return P, A, A + Rc[:, 2] * SPINE, Rp, Rc, Rh
def shoulder(q, s, up=0.): P, A, N, Rp, Rc, Rh = spine(q); return N + Rc @ V3(s * (SHO - .012 * up), .004, -.054 + .042 * up)
def hipj(q, s): P, A, N, Rp, Rc, Rh = spine(q); return P + Rp @ V3(s * HIP, 0, -.018)
def man(cut='drop', **kw):
    """the points of every part for this pose, in the space the pose is given in (body heights) -> dict(dark=[(name, V)], white=[...], line=[...], J=joints)"""
    q = {**P0, **kw}; P, A, N, Rp, Rc, Rh = spine(q); D, W, L = [], [], []; J = dict(pel=P, neck=N)
    # shirt: one bag of rings from the hips to the neck
    T = np.array([(.002, .002, -.062), (.050, .044, -.060), (.0665, .052, -.040), (.0655, .050, -.005), (.060, .046, .045), (.064, .049, .100), (.074, .054, .155), (.083, .055, .205), (.086, .052, .238), (.078, .045, .262), (.052, .037, .284), (.034, .032, .298), (.004, .004, .300)]); T = curve(T, 26); u = np.clip((T[:, 2] + .02) / .32, 0, 1); m = 22; c, s = ring(m); X, Y = np.sign(c) * np.abs(c) ** .87, np.sign(s) * np.abs(s) ** .87; O = []
    for (w, d, z), v in zip(T, u):
        R = bent(Rp, Rc, float(smooth(v * 1.1 - .05))); b = P + Rp[:, 2] * z if z < 0 else P * (1 - z / .30) ** 2 + 2 * A * (z / .30) * (1 - z / .30) + N * (z / .30) ** 2; O.append(b + (np.stack([X * w, Y * d, 0 * X], 1)) @ R.T)
    D.append(('shirt', np.concatenate(O)))
    # head
    HC = N + Rc @ V3(0, .004, .012) + Rh @ V3(0, -.006, .098 * HEAD); J['head'] = HC; J['Rh'] = Rh; hd = lambda V: np.asarray(V, float) * HEAD @ Rh.T + HC
    W.append(('neck', tube([N - Rc[:, 2] * .03, N + Rc[:, 2] * .012, HC - Rh[:, 2] * .055 * HEAD, HC - Rh[:, 2] * .02], (.030, .029, .028, .028), 14))); W.append(('head', hd(rings(HP, 26, 2.1))))
    for s_, n in ((-1, 'r'), (1, 'l')): W.append(('ear_' + n, hd(egg((.010, .014, .020), 9, 12) + V3(s_ * .068, .008, -.012))))
    D.append(('hair', hd(hairdrop() if cut == 'drop' else crew()))); D.append(('lock', hd(lock(*np.broadcast_to(q['hair'], 2)))))
    gx, gy = q['gaze']; a = np.linspace(0, 2 * pi, 14, endpoint=False); lid = q['lid']
    for s_, n in ((-1, 'r'), (1, 'l')):
        ex, ez = s_ * .0285 + .010 * gx, -.004 - .009 * gy; D.append(('eye_' + n, hd(onhead(ex + .0072 * np.cos(a), ez + .0112 * np.sin(a) * max(.05, 1 - lid), .003)))); x = np.linspace(-1, 1, 7); L.append(('shut_' + n, hd(onhead(ex + x * .0125, ez - .003 * (1 - x * x) + .002, .004)))); L.append(('brow_' + n, hd(onhead(s_ * .029 + .006 * gx + x * .0145, .0225 + .010 * q['brow'] + .0022 * (1 - x * x) - .0062 * q['angry'] * (-x * s_) - .004 * gy, .004))))
    o, sm = q['mouth'], q['smile']; mz = -.045 - .004 * gy; mx = .006 * gx; x = np.linspace(-1, 1, 11); L.append(('mouth', hd(onhead(mx + x * (.021 + .004 * abs(sm)), mz + sm * .011 * (x * x - .45), .004)))); D.append(('ohh', hd(onhead(mx + np.cos(a) * (.0135 + .003 * o), mz - .002 + np.sin(a) * (.004 + .017 * o), .003)))); x2 = np.array((-1, 1, 1, -1.)); L.append(('teeth', hd(onhead(mx + np.r_[x2, -1, -.5, -.5, 0, 0, .5, .5] * .021, mz + np.r_[1, 1, -1, -1, 1, 1, -1, -1, 1, 1, -1] * .0085, .004)))); L.append(('nose', hd(np.stack([onhead(.001 + .004 * gx, -.016, .010), onhead(.0085 + .004 * gx, -.027, .012), onhead(.001 + .004 * gx, -.030, .006)]))))
    k = np.linspace(0, 1, 9); L.append(('strand', hd(np.stack([.020 + .046 * k, -.094 + .030 * k ** 2, .076 - .052 * k ** 1.4], 1)))); a = np.linspace(-pi * .5, pi * 1.5, 25); L.append(('belt', P + (np.stack([.0675 * np.cos(a), .053 * np.sin(a), 0 * a - .012], 1)) @ Rp.T))
    # arms: sleeve, bare arm, hand
    for s_, n in ((-1, 'r'), (1, 'l')):
        up = q['s' + n]; S = shoulder(q, s_, up); w = q['h' + n]; w = N + Rc @ V3(s_ * .135, -.02, -.32) if w is None else np.asarray(w, float); po = q['e' + n]; po = Rc @ V3(s_ * .5, .8, -.5) if po is None else np.asarray(po, float); E = limb(S, w, UA, FA, po); l = np.linalg.norm(w - E); f = unit(w - E); J['sho_' + n], J['elb_' + n], J['wri_' + n] = S, E, w; HR = q['H' + n]
        if HR is None: HR = grip(f, Rc @ V3(-s_, .2, 0))
        HR = np.asarray(HR, float); J['H' + n] = HR; e = unit(E - S); inn = S - Rc @ V3(s_ * .040, 0, .004); M_ = S + (E - S) * .66
        D.append(('sleeve_' + n, tube(curve([inn, S, S + e * .03, S * .5 + E * .5, M_], 12), np.interp(np.linspace(0, 1, 12), (0, .25, .5, .92, 1), (.026, .0355, .0365, .0365, .0350)), 14)))
        W.append(('arm_' + n, tube(curve([S + (E - S) * .30, S + (E - S) * .62, E - e * .022, E + f * .022, E * .45 + w * .55, w + HR[:, 2] * .006], 20), np.interp(np.linspace(0, 1, 20), (0, .3, .47, .60, .97, 1), (.0245, .0250, .0245, .0265, .0180, .0175)), 14)))
        hand = lambda V: np.asarray(V, float) * HAND @ HR.T + w; cu = q['c' + n]; W.append(('palm_' + n, hand(palm())))
        for i in range(3): W.append((f'f{i}_{n}', hand(finger(i, cu if np.ndim(cu) == 0 else cu[i], s_))))
        W.append(('thumb_' + n, hand(thumb(s_, float(np.mean(cu))))))
    # legs: trousers to the ankle, white shoes
    for s_, n in ((-1, 'r'), (1, 'l')):
        Hj = hipj(q, s_); an = q['f' + n]; an = np.array((P[0] + s_ * .055, P[1] - .005, P[2] - STAND + ANK)) if an is None else np.asarray(an, float); po = q['k' + n]; po = Rp @ V3(s_ * .15, -1, .1) if po is None else np.asarray(po, float); K = limb(Hj, an, TH, SH, po); J['hip_' + n], J['kne_' + n], J['ank_' + n] = Hj, K, an; FR = q['F' + n]; FR = np.asarray(rz(s_ * .22) if FR is None else FR, float); J['F' + n] = FR; a_, b_ = unit(K - Hj), unit(an - K)
        D.append(('leg_' + n, tube(curve([Hj - a_ * .010, Hj + a_ * .035, Hj * .5 + K * .5, K - a_ * .035, K + b_ * .035, K * .62 + an * .38, an - b_ * .012], 26), np.interp(np.linspace(0, 1, 26), (0, .05, .16, .30, .50, .66, .97, 1), (.030, .046, .0495, .045, .0355, .0350, .0275, .0270)), 18))); W.append(('shoe_' + n, shoe() @ FR.T + an)); i = np.arange(-7, 8); y = np.interp(i, (-7, 0, 7), (.036, -.03, -.094)); L.append(('sole_' + n, np.stack([s_ * np.interp(y, (-.10, -.066, -.01, .046), (.020, .035, .0302, .016)), y, 0 * y - .0405], 1) @ FR.T + an))
    return dict(dark=D, white=W, line=L, J=J, q=q)
KIND = dict(eye=('poly',), ohh=('poly',)); RINGS = dict(shirt=22, neck=14, head=26, ear=12, hair=30, lock=10, sleeve=14, arm=14, palm=16, f0=10, f1=10, f2=10, thumb=10, leg=18, shoe=16)
WEIGHT = dict(shirt=1., head=1., ear=.7, hair=1., palm=.8, f0=.75, f1=.75, f2=.75, thumb=.75, brow=1.35, mouth=1.05, shut=.95, nose=.6, teeth=.7, strand=.7, belt=.8, lock=.8, sole=.7, eye=.3, ohh=.4, neck=.8, shoe=.9)
def capshape(m=26):
    """a workman's cap that he can take off: crown + peak"""
    a = np.arange(m) * 2 * pi / m - pi / 2; u = np.linspace(0, 1, 8)[:, None]; th = u * 1.62; X = np.cos(a)[None] * np.sin(th) * .083; Y = np.sin(a)[None] * np.sin(th) * .094 + .006; Z = np.cos(th) * .076 + .030 + 0 * X; crown = np.stack([X, Y, Z], -1).reshape(-1, 3); v = np.linspace(-1, 1, 11); o = []
    for t in np.linspace(0, 1, 5): o.append(np.stack([v * (.080 - .006 * t), -.036 - (.052 + .082 * t) * np.sqrt(1 - (v * .93) ** 2), .036 - .010 * t - .040 * v * v], 1))      # curved down at the sides: from the side one sees a wedge, not an edge
    return [('crown', crown * HEAD), ('peak', np.concatenate(o) * HEAD)]
if __name__ == '__main__':
    REST = man(mouth=.6, hl=V3(.30, -.10, .75), hr=V3(-.30, -.10, .75)); CAPS = capshape()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
    from blend_ink_make import *
    def grid(n, m, closed=True, caps=True): F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m if closed else m - 1)]; return F + ([tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))] if closed and caps else [])
    def build(name, parts):
        new(); O = []
        for n, V in parts:
            b = n.split('_')[0]; b0 = b.rstrip('0123456789') if b[0] != 'f' else b; w = WEIGHT.get(b, WEIGHT.get(b0, 1.))
            if name.endswith('line'): O.append(wire(n, [V], k=w, lod=0.))
            elif b in KIND: O.append(mesh(n, V, [tuple(range(len(V)))], crease=180, k=w))
            else: m = RINGS[b]; O.append(mesh(n, V, grid(len(V) // m, m, True, b != 'hair'), crease=180, k=w))
        export(name, O)
    def machine():
        """the washing machine, 1 = its own width: 1 wide, 1.02 deep, 1.42 tall, stands on z = 0, its door looks along -y"""
        new(); w, d, h = 1., 1.02, 1.42; box('body', (w, d, h - .04), (0, 0, h / 2 + .02), k=1.15); f = -d / 2
        dz, dx, g = .775, .055, f - .03; circ = lambda r, y, n=48: [(dx + r * math.cos(a), y, dz + r * math.sin(a)) for a in np.linspace(math.pi * .62, math.pi * 2.62, n)]         # the door: a dark bowl that stands out
        lathe('door', [(.02, -.03), (.385, -.03), (.398, .02), (.385, .055), (.34, .085), (.20, .11), (.02, .118)], 48, (dx, g, dz), (math.pi / 2, 0, 0), crease=180); wire('ring', [circ(.292, g - .094)], k=.8); wire('base', [circ(.392, f - .006)], k=.9, lod=.6); wire('shine', [[(dx + .215 * math.cos(a), g - .112, dz + .215 * math.sin(a)) for a in np.linspace(2.15, 3.35, 11)]], k=.7)
        wire('panel', [[(-w / 2, f - .004, 1.235), (.08, f - .004, 1.235), (w / 2, f - .004, 1.21)]], k=.8); wire('split', [[(.08, f - .004, 1.415), (.08, f - .004, 1.235)]], k=.65); wire('knob', [[(.235 + .055 * math.cos(a), f - .012, 1.325 + .055 * math.sin(a)) for a in np.linspace(math.pi * .7, math.pi * 2.7, 33)], [(.235 + .022 * math.cos(.9), f - .012, 1.325 + .022 * math.sin(.9)), (.235 + .055 * math.cos(.9), f - .012, 1.325 + .055 * math.sin(.9))]], k=.75)
        for sd, nm in ((-1, 'l'), (1, 'r')): rr = [(sd * (w / 2 + .004), y, z) for y, z in ((-.34, .20), (.34, .20), (.40, .26), (.40, 1.02), (.34, 1.08), (-.34, 1.08), (-.40, 1.02), (-.40, .26), (-.34, .20))]; wire('side_' + nm, [rr, [(sd * (w / 2 + .004), -d / 2, 1.235), (sd * (w / 2 + .004), d / 2, 1.235)]], k=.55, lod=2.2)
        for i, (x, y) in enumerate(((-.38, -.38), (.38, -.38), (-.38, .38), (.38, .38))): lathe(f'foot{i}', [(.045, 0), (.045, .04)], 10, (x, y, 0), k=.6, lod=1.)
        export('cl_wash')
    def props():
        new(); q = [(.030 * math.cos(a), .030 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; lathe('mug', [(.026, 0), (.029, .002), (.030, .062), (.0265, .062), (.0255, .006), (.002, .006)], 20, (0, 0, 0), crease=50); wire('ear', [[(.029, 0, .050), (.045, 0, .048), (.050, 0, .033), (.043, 0, .017), (.028, 0, .012)]], k=1.1); export('cl_mug')
        new(); wire('rope', [[(0, 0, .1 * i) for i in range(90)]]); export('cl_rope'); new()
        O = [mesh('crown', CAPS[0][1], grid(8, 26, True, False), crease=180), mesh('peak', CAPS[1][1], grid(5, 11, False), crease=180)]; on = lambda az, th: tuple(HEAD * v for v in (math.cos(az) * math.sin(th) * .0845, math.sin(az) * math.sin(th) * .0955 + .006, math.cos(th) * .0775 + .030))
        O += [wire('seams', [[on(math.radians(q), t) for t in np.linspace(-1.5, 1.5, 21)] for q in (90, 0)], k=.62), wire('band', [[on(math.radians(q), 1.52) for q in np.linspace(-165, -15, 17)]], k=.8), lathe('button', [(.010 * HEAD, 0), (.010 * HEAD, .006 * HEAD), (.002, .008 * HEAD)], 10, (0, .006 * HEAD, .106 * HEAD), crease=180, k=.7)]; export('cl_cap', O)
    want = sys.argv[1:]
    if not want or 'man' in want: build('cl_dark', REST['dark']); build('cl_white', REST['white']); build('cl_line', REST['line'])
    if not want or 'machine' in want: machine()
    if not want or 'props' in want: props()
