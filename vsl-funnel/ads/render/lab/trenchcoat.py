"""TRENCHCOAT: small shops that act, a doorman of whom only one arm fits into the picture, and a tower of three shops that really keeps its balance under one long coat.
Everything is flat drawing in SOURCE pixels of the footage (x as in the picture, z = height above the table edge), so it is nailed to the real place by one matrix:
    P = TC.on(c, A)                      A = 3x3: (x, -z, 1) -> canvas pixels
    TC.shop(P, x, z, w, h, kind='gable', look=, lid=, legs=, lean=, hop=, turn=, arms=, fill=, T=)      a shop on two legs. Its lit windows look, its blinds are the lids, its door is the mouth. No faces
    TC.glove(P, x, z, ang, curl=[..4], thumb=, up=)      the white glove at the end of a very long sleeve
    tw = TC.Tower(name, t0, t1, hs, ws, X=[(t, x), ...], kicks=[(t, joint, push)], lean=)     simulated once, cached;   tw.draw(P, T, on=, coat=, hat=)
THE BALANCE. Every shop stands on the one below as an inverted pendulum. It feels its own lean 0.17 s late and corrects too much, so the tower never stands still and never falls: a limit cycle, not a sine. The one below feels the push of the one above. The feet run after the centre of mass. Tuning: gain up = nervous, delay up = drunk.
THE COAT. A sheet of cloth (9 x 18 points, position based) that hangs from the collar of the top shop, is kept outside the walls of all three and lags behind them."""
import math, os, hashlib, json, cv2, numpy as np
import motion as M; from motion import WH, GRN, RED, CARD, mix, ease, cl, lerp
A_ = np.array; PALE, GLOVE = (222, 230, 232), (236, 242, 244)
def mat(x=0., z=0., ang=0., kx=1., kz=None, shear=0.):
    """local (x, z up) -> parent. ang anticlockwise"""; kz = kx if kz is None else kz; c, s = math.cos(ang), math.sin(ang); return A_([[c * kx, -s * kz + shear * kz, x], [s * kx, c * kz, z], [0, 0, 1.]])
class P2:
    def __init__(s, c, A, w=1.): s.c, s.A, s.w = c, A, w
    def __call__(s, B, w=1.): return P2(s.c, s.A @ B, s.w * w)
    def at(s, x, z, ang=0., k=1., w=1.): return s(mat(x, z, ang, k), w)
    def px(s, p): p = np.asarray(p, float).reshape(-1, 2); return p @ s.A[:2, :2].T + s.A[:2, 2]
    def fill(s, p, col=CARD, a=1.): a > .01 and s.c.fill(s.px(p), col, a)
    def line(s, p, col=WH, w=13., p1=1., seed=1, p0=0., wob=.8): s.c.pen(s.px(p), col, w * s.w, p1, seed, p0, wob)
    def shape(s, p, col=WH, w=13., fill=CARD, seed=1, a=1.): p = np.asarray(p, float); fill is not None and s.fill(p, fill, a); w > 0 and s.line(np.r_[p, p[:2]], col, w, 1., seed)
    def words(s, text, x, z, w, h, col=WH, p=1., e=0.): s.c.words(text, s.px([(x - w / 2, z + h / 2), (x + w / 2, z + h / 2), (x + w / 2, z - h / 2), (x - w / 2, z - h / 2)]), p, col, fit=True, e=e)
def on(c, A, w=None): k = math.sqrt(abs(np.linalg.det(A[:2, :2]))); return P2(c, A, k ** .5 if w is None else w)
# ---------------------------------------------------------------- shapes
def smooth(p, n=3, closed=False):
    p = np.asarray(p, float)
    for _ in range(n):
        q = np.roll(p, -1, 0) if closed else p[1:]; r = p if closed else p[:-1]; o = np.empty((2 * len(r), 2)); o[::2], o[1::2] = r * .75 + q * .25, r * .25 + q * .75; p = o if closed else np.r_[p[:1], o, p[-1:]]
    return p
def ell(x, z, a, b=None, n=22, a0=0., a1=2 * math.pi): b = a if b is None else b; t = np.linspace(a0, a1, n, endpoint=a1 - a0 < 6.2); return np.c_[x + a * np.cos(t), z + b * np.sin(t)]
def box(x0, z0, x1, z1): return A_([(x0, z0), (x0, z1), (x1, z1), (x1, z0)], float)
def caps(p, q, r0, r1=None, n=9):
    """a finger: round at both ends"""
    r1 = r0 if r1 is None else r1; p, q = A_(p, float), A_(q, float); a = math.atan2(q[1] - p[1], q[0] - p[0]); t = np.linspace(-math.pi / 2, math.pi / 2, n); return np.r_[np.c_[q[0] + r1 * np.cos(a + t), q[1] + r1 * np.sin(a + t)], np.c_[p[0] + r0 * np.cos(a + t + math.pi), p[1] + r0 * np.sin(a + t + math.pi)]]
def ik(p, q, l, side=1.):
    """two equal bones of total length l from p to q -> middle joint"""
    p, q = A_(p, float), A_(q, float); d = q - p; L = float(np.hypot(*d)) + 1e-6; h = math.sqrt(max(0., (l / 2) ** 2 - (L / 2) ** 2)); return (p + q) / 2 + side * h * A_([-d[1], d[0]]) / L
def limb(P, p, q, l, side=1., col=WH, w=15., seed=3): m = ik(p, q, l, side); k = smooth([p, m, q], 3); P.line(k, CARD, w * 2.3, 1., seed); P.line(k, col, w, 1., seed)      # a dark core: white limbs have to be seen on a white jumper too
def noise(t, seed=0.): return .5 * math.sin(1.7 * t + seed * 2.1) + .3 * math.sin(2.9 * t + seed * 5.3 + 1) + .2 * math.sin(4.7 * t + seed * 1.3 + 2)
def blink(T, seed=0.): u = (T + seed * 1.37) % (2.7 + (seed * .73) % 1.4); return math.sin(math.pi * u / .16) if u < .16 else 0.
def smoke(P, x, z, T, seed=0., k=1., wind=0., col=WH, a=.75):
    """one curl of smoke that climbs, swings wider and thins out"""
    if a < .06: return
    u = np.linspace(0, 1, 26); g = 6.2 * u - T * 2.6 + seed * 2.; q = np.c_[x + k * (30 * u ** .8 * np.sin(g) + 44 * wind * u + 8 * u * np.sin(T * .9 + seed)), z + k * 118 * u]; P.line(q, CARD, 25, 1., 61, wob=0); P.line(q, mix(CARD, col, a), 11, 1., 61, wob=0)
# ---------------------------------------------------------------- a shop
def shop(P, x, z, w, h, kind='gable', look=(0., 0.), lid=0., lids=None, legs=None, feet=None, lean=0., sq=0., turn=.35, door=0., arms=None, T=0., seed=0., lit=1., smk=1., margin=0., col=WH, lw=13., spin=0., inside=(0., 0.), only=None, ang=0., awning=True, glasses=0., tache=0., wind=0., bare=False):
    """x = middle between its feet, z = the ground it stands on, w wide, h from the ground to the ridge. sq > 0 squashed, < 0 stretched (volume stays). lean = tan of its slant, ang = turns as a whole about the feet.
    look (-1..1, -1..1), lid 0 open .. 1 shut, turn -1..1 = which side wall shows, door 0..1 open, margin 0..1 = how much of the front is green, arms = {'l': (x, z), 'r': ...} hands in local pixels, inside = the shop turns round in its own walls (shift, twist). Returns the local pen and useful points"""
    kz, kx = 1 - sq, 1 / math.sqrt(max(.3, 1 - sq)); lg = .13 * h if legs is None else legs; Q = P(mat(x, z, ang)); feet = feet or ((-.24 * w, 0.), (.24 * w, 0.)); H = h - lg; B = Q(A_([[kx, lean * kz, 0], [0, kz, lg], [0, 0, 1.]])); hw = w / 2; e = H * {'gable': .66, 'flat': .90, 'step': .66, 'clinic': .86, 'round': .62}[kind]; d = .24 * w * abs(turn); sd = 1 if turn >= 0 else -1; up = .10 * d; hip = lambda s_: (s_ * .24 * w * kx, lg + 3)
    pts = dict(hw=hw, e=e, H=H, lg=lg, B=B, Q=Q)
    if only in (None, 'legs') and lg > 2:
        for i, f in enumerate(feet):
            s_ = -1 if i == 0 else 1; limb(Q, hip(s_), (f[0], f[1] + 9), max(lg * 1.12, 1), s_ * (1 if turn < 0 else -1) * .8, col, lw * 1.05, 40 + i); fx = f[0] + 10 * sd * (abs(turn) > .15); Q.shape(ell(fx, f[1] + 9, 24 * min(1.2, w / 200), 11), col, lw * .8, CARD, 44 + i)
        if only == 'legs': return pts
    if kind == 'gable': front = [(-hw, 0), (-hw, e), (0, H), (hw, e), (hw, 0)]
    elif kind == 'step': e = H * .70; s3 = (H - e) / 3; front = [(-hw, 0), (-hw, e), (-hw * .66, e), (-hw * .66, e + s3), (-hw * .33, e + s3), (-hw * .33, H), (hw * .33, H), (hw * .33, e + s3), (hw * .66, e + s3), (hw * .66, e), (hw, e), (hw, 0)]
    elif kind == 'round': front = [(-hw, 0), *[(hw * math.cos(a), e + (H - e) * math.sin(a)) for a in np.linspace(math.pi, 0, 15)], (hw, 0)]
    else: front = [(-hw, 0), (-hw, H), (hw, H), (hw, 0)]
    front = A_(front, float); D = A_([d * sd, up])
    # chimney, on the far roof
    if smk is not None and kind != 'clinic':
        cx = -.24 * w * sd + d * sd * .4; cz = H if kind in ('flat', 'step') else (e + (H - e) * (1 - abs(cx) / hw)); q = box(cx - .065 * w, cz - .1 * H, cx + .065 * w, cz + .15 * H); B.shape(q, col, lw * .9, CARD, 9); smk > .02 and smoke(B, cx, cz + .16 * H, T, seed, w / 210, wind, a=.8 * smk); pts['chim'] = (cx, cz + .16 * H)
    if d > 3:                                                               # side wall and roof
        if kind == 'gable': B.shape([(hw * sd, 0), (hw * sd, e), A_([hw * sd, e]) + D, A_([hw * sd, 0]) + D * (1, .4)], col, lw * .85, mix(CARD, WH, .07), 5); B.shape([(0, H), A_([0, H]) + D, A_([hw * sd, e]) + D, (hw * sd, e)], col, lw * .85, mix(CARD, WH, .13), 6)
        else: B.shape([(hw * sd, 0), (hw * sd, front[:, 1][np.abs(front[:, 0] - hw * sd) < 1].max()), A_([hw * sd, front[:, 1][np.abs(front[:, 0] - hw * sd) < 1].max()]) + D, A_([hw * sd, 0]) + D * (1, .4)], col, lw * .85, mix(CARD, WH, .07), 5)
    B.fill(front, CARD)
    if margin > .002:                                                       # exactly this share of its height is profit
        zt = margin * H; B.fill([(-hw + 5, 4), (-hw + 5, zt), (hw - 5, zt), (hw - 5, 4)], mix(CARD, GRN, .92)); B.line([(-hw + 3, zt), (hw - 3, zt)], GRN, lw * .8, 1., 21)
    I = B(mat(inside[0] * w, 0, inside[1], 1 - .0 * abs(inside[0]))) if (inside[0] or inside[1]) else B
    bias = .07 * w * turn; ew, eh = .135 * w, .105 * H; ez = {'gable': .56, 'step': .565, 'round': .58}.get(kind, .66) * H; L = lids or (lid, lid); pts['eyes'] = []
    if not bare:
        for i, s_ in enumerate((-1, 1)):
            ex = s_ * .235 * w + bias; l = max(L[i], blink(T, seed)); g = mix(CARD, PALE, .16 + .84 * lit); q = box(ex - ew, ez - eh, ex + ew, ez + eh); I.fill(q, g); lx, lz = look; bx, bz = ex + lx * ew * .52, ez + lz * eh * .45; I.fill(box(max(ex - ew, bx - ew * .36), max(ez - eh, bz - eh * .52), min(ex + ew, bx + ew * .36), min(ez + eh, bz + eh * .52)), CARD)
            if l > .02: I.fill(box(ex - ew, ez + eh - 2 * eh * l, ex + ew, ez + eh), mix(CARD, WH, .22)); I.line([(ex - ew, ez + eh - 2 * eh * l), (ex + ew, ez + eh - 2 * eh * l)], col, lw * .8, 1., 30 + i)
            I.shape(q, col, lw * .8, None, 24 + i); pts['eyes'].append((ex, ez))
        dw, dh = .105 * w, .26 * H; dx = bias * 1.2; I.fill(box(dx - dw, 0, dx + dw, dh), mix(CARD, PALE, .9 * min(1., door) * lit)); I.shape([(dx - dw, 0), (dx - dw, dh), (dx + dw, dh), (dx + dw, 0)], col, lw * .75, None, 27); pts['door'] = (dx, dh)
        if door > .03: q = A_([(dx - dw, 0), (dx - dw, dh), (dx - dw - 2 * dw * min(1, door) * .8, dh * .93), (dx - dw - 2 * dw * min(1, door) * .8, -dh * .07)]); I.shape(q, col, lw * .7, CARD, 28)
        else: I.fill(ell(dx + dw * .55, dh * .48, 4.5), col)
        if kind == 'clinic': cz = .90 * H; r = .055 * w; [I.fill(b, GRN) for b in (box(bias - r * 3, cz - r, bias + r * 3, cz + r), box(bias - r, cz - r * 3, bias + r, cz + r * 3))]
        if awning and kind != 'clinic' and tache < .3:
            az, ah, aw = (.335 if kind == 'step' else .345) * H + .03 * H * (kind in ('flat', 'clinic')), .08 * H, .43 * w; n = 5; top = [(bias - aw * .92, az + ah * .6), (bias + aw * .92, az + ah * .6)]; ed = []
            for k in range(n): a = bias - aw + 2 * aw * k / n; b = a + 2 * aw / n; ed += [(a, az), *[(lerp(a, b, u), az - ah * .7 * math.sin(math.pi * u)) for u in (.25, .5, .75)]]
            q = [top[0], *ed, (bias + aw, az), top[1]]; I.shape(q, col, lw * .7, CARD, 31); [I.fill([(lerp(top[0][0], top[1][0], k / n), top[0][1]), (bias - aw + 2 * aw * k / n, az), *[(bias - aw + 2 * aw * (k + u) / n, az - ah * .7 * math.sin(math.pi * u)) for u in (.25, .5, .75)], (bias - aw + 2 * aw * (k + 1) / n, az), (lerp(top[0][0], top[1][0], (k + 1) / n), top[0][1])], PALE) for k in (1, 3)]
        if glasses > 0: spectacles(I, bias, ez, w, eh, glasses, lw)
        if tache > 0: moustache(I, bias, lerp(ez - eh * 2.2, ez - eh * 1.9, tache), w * .30 * (.4 + .6 * tache), lw)
    B.line([*front], col, lw, 1., 1); B.line([front[-1], front[0]], col, lw, 1., 2)
    if arms:
        for k, (hx, hz) in arms.items():
            s_ = -1 if k == 'l' else 1; a0 = (s_ * hw * .98, .40 * H); l = max(.62 * w, math.hypot(hx - a0[0], hz - a0[1]) * 1.02); limb(B, a0, (hx, hz), l, s_, col, lw * 1.05, 50 + (k == 'l')); B.shape(ell(hx, hz, 15), col, lw * .75, CARD, 52 + (k == 'l'))
    return pts
def spectacles(I, bx, ez, w, eh, a, lw=13.):
    """thick round frames that come down onto the windows"""
    z = ez + (1 - ease(a)) * w * .8; r = .195 * w; [I.shape(ell(bx + s_ * .235 * w, z, r, r * .92, 26), WH, lw * 1.35, None, 70 + k) for k, s_ in enumerate((-1, 1))]; I.line([(bx - .04 * w, z + .02 * w), (bx + .04 * w, z + .02 * w)], WH, lw * 1.2, 1., 72)
def moustache(I, bx, z, r, lw=13.):
    q = [(0, .10), (.30, .30), (.62, .16), (1.0, .42), (.92, .02), (.60, -.22), (.25, -.18), (0, -.04)]; q = smooth(q, 2); q = np.r_[q, (q * (-1, 1))[::-1]]; I.fill(q * r + (bx, z), GLOVE); I.line(np.r_[q, q[:1]] * r + (bx, z), CARD, lw * .3, 1., 73)
# ---------------------------------------------------------------- the doorman
def glove(P, x, z, ang=0., curl=(0., 0., 0., 0.), thumb=.35, k=1., far=1500., sleeve=0., palm=1):
    """a flat white glove seen from the side, fingertips at (x, z) pointing right when ang=0; its lower side is the measure. The sleeve runs off to the left for ever (far). curl = how far each finger bends down, thumb = its angle, sleeve = how much the arm is bent away from the hand, palm=-1 turns the hand over (after you)"""
    G = P(mat(x, z, ang, k, k * palm) @ mat(-350, 0)); dk = CARD; o = 7.
    S = G(mat(-22, 40, sleeve * palm)); u = 82
    S.shape([(-far, -u - 26), (-far, u + 26), (-52, u), (-46, 0), (-52, -u)], WH, 15, CARD, 80); [S.shape(ell(-120 - 62 * j, -u * .52, 13), WH, 8, CARD, 84 + j) for j in range(3)]
    G.shape(smooth([(-62, -30), (-66, 40), (-58, 104), (-8, 98), (2, 40), (-6, -24)], 2, True), WH, 13, mix(CARD, WH, .0), 81)      # cuff
    def finger(b, l, c, r, zo, sh):
        a1, a2 = -c * .9, -c * 1.7; p = A_([b, zo]); q = p + l * .52 * A_([math.cos(a1), math.sin(a1)]); t = q + l * .48 * A_([math.cos(a2), math.sin(a2)]); [G.fill(caps(m, n, r + 5, r * .96 + 5), dk) for m, n in ((p, q), (q, t))]; [G.fill(caps(m, n, r, r * .96), sh) for m, n in ((p, q), (q, t))]; return q
    for i, (l, zo, sh) in enumerate(((158, 40, .70), (182, 34, .80), (192, 28, .90), (186, 22, 1.))[::1]): finger(150, l, curl[3 - i], 21, zo, mix(CARD, GLOVE, sh))
    pm = smooth([(-14, 6), (-10, 74), (40, 84), (110, 76), (170, 56), (184, 28), (166, 2), (90, -6), (20, -8)], 2, True); G.fill(pm * 1.0, GLOVE); G.line(np.r_[pm, pm[:1]], dk, 5, 1., 87); G.fill(ell(160, 24, 30, 23), GLOVE)
    ta = -thumb; tp = A_([54, 20]); tq = tp + 78 * A_([math.cos(ta), math.sin(ta)]); tr = tq + 60 * A_([math.cos(ta * .2), math.sin(ta * .2)]); [G.fill(caps(m, n, r + 5, r2 + 5), dk) for m, n, r, r2 in ((tp, tq, 24, 21), (tq, tr, 21, 17))]; [G.fill(caps(m, n, r, r2), GLOVE) for m, n, r, r2 in ((tp, tq, 24, 21), (tq, tr, 21, 17))]; G.fill(ell(56, 34, 40, 26), GLOVE)
    [G.line([(30 + 26 * j, 62 - 3 * j), (64 + 26 * j, 56 - 4 * j)], mix(CARD, GLOVE, .45), 6, 1., 90 + j) for j in range(3)]
def hat(P, x, z, w, ang=0., lw=13.):
    """a trilby. x, z = where it sits, w = width of the brim"""
    H = P(mat(x, z, ang, w / 200)); H.shape(smooth([(-58, 4), (-62, 60), (-44, 96), (-14, 88), (0, 78), (16, 90), (46, 94), (62, 58), (58, 4)], 2), WH, lw * 200 / w * .9 if w < 200 else lw, CARD, 95); H.fill([(-60, 8), (-61, 30), (61, 30), (60, 8)], PALE); H.shape(smooth([(-104, 10), (-60, -8), (0, -12), (60, -8), (104, 10), (60, 8), (0, 4), (-60, 8)], 2, True), WH, lw, CARD, 96)
def sign(P, x, z0, w, h, post, rows, U, n=5, lw=14., tilt=0.):
    """the board at the fairground: a post with one notch per unit, a panel, rows = [(text, z, width, height, colour)]"""
    q = P(mat(x, 0, 0)); q.shape(box(post - 34, 0, post + 34, z0 + 40), WH, lw * .85, CARD, 140); [q.line([(post - 30, U * i), (post + (4 if i < n else 30), U * i)], WH, 8, 1., 141 + i) for i in range(1, n + 1)]; q.shape(ell(post, 14, 110, 15), WH, lw * .8, CARD, 148)
    b = q(mat(w / 2, z0 + h / 2, tilt)); b.shape([(-w / 2, -h / 2), (-w / 2 + 6, h / 2), (w / 2 - 4, h / 2 + 4), (w / 2, -h / 2 - 3)], WH, lw * 1.1, CARD, 150); [b.words(t, tx, tz, tw, th, col) for t, tx, tz, tw, th, col in rows]
def person(P, x, z, h, arms=(-1.1, 1.1), T=0., seed=0., legs=(-.16, .16), col=WH, lw=11., lean=0., squash=0.):
    """a practitioner: a head, a coat, four limbs. arms = angle of each arm (0 = straight out, 1.2 = up, -1.2 = down)"""
    q = P(mat(x, z, lean, h * (1 + squash * .5), h * (1 - squash))); sh = .66; w_ = lw
    for cc, ww in ((CARD, w_ * 2.4), (col, w_)):
        for i, s_ in enumerate((-1, 1)): q.line([(s_ * .07, .30), (legs[i], 0), (legs[i] + s_ * .06, 0)], cc, ww, 1., 160 + i)
    for i, s_ in enumerate((-1, 1)): a = arms[i] if i else math.pi - arms[0]; e = A_([s_ * .13, sh]); m = e + .17 * A_([math.cos(a), math.sin(a)]); f = m + .16 * A_([math.cos(a + .25 * s_), math.sin(a + .25 * s_)]); [q.line(smooth([e, m, f], 2), cc, ww, 1., 163 + i) for cc, ww in ((CARD, w_ * 2.4), (col, w_))]
    q.shape(smooth([(-.15, .24), (-.14, .66), (-.05, .72), (.05, .72), (.14, .66), (.15, .24)], 1), col, w_, CARD, 166); q.shape(ell(0, .86, .125, .13, 20), col, w_, CARD, 167); q.fill(ell(-.045, .87, .017, n=8), col); q.fill(ell(.045, .87, .017, n=8), col)
# ---------------------------------------------------------------- the tower
LIM = A_([.095, .15, .20])
class Tower:
    N, HZ, NX, NY = 3, 240, 9, 18
    def __init__(s, name, t0, t1, hs, ws, X, on, coat, kicks=(), hem=70., gain=20., damp=2.4, delay=.17, noise=3.6, seed=3, stride=70., wide=1.):
        s.t0, s.t1, s.hs, s.ws, s.X, s.on, s.coat, s.hem = t0, t1, A_(hs, float), A_(ws, float), X, on, coat, hem; s.par = dict(gain=gain, damp=damp, noise=noise, delay=delay, seed=seed, stride=stride, wide=wide); s.kicks = kicks
        key = hashlib.md5(repr((8, t0, t1, list(hs), list(ws), X, on, coat, kicks, hem, sorted(s.par.items()), M.F)).encode()).hexdigest()[:10]; f = f'{M.LF}/sims/tc_{name}_{key}.npz'
        if not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); d = s.solve(); np.savez_compressed(f + f'.{os.getpid()}.npz', **d); os.replace(f + f'.{os.getpid()}.npz', f)
        s.d = {k: v for k, v in np.load(f).items()}
    def Xt(s, t): return float(M.keys(t, *s.X))
    def solve(s):
        p, hz = s.par, s.HZ; n = int((s.t1 - s.t0) * hz) + 1; g = np.random.default_rng(p['seed']); dl = int(p['delay'] * hz); th = np.zeros((n, 3)); om = np.zeros(3); a = np.zeros(3); xb = np.zeros(n); xb[0] = s.Xt(s.t0); vb = 0.; hist = [np.zeros(3)] * (dl + 1); ho = [np.zeros(3)] * (dl + 1); L = s.hs; dt = 1 / hz; ab = 0.; nz = np.zeros(3); K = sorted(s.kicks); top = np.zeros((n, 2))
        for i in range(1, n):
            t = s.t0 + i * dt; up = A_([1., t >= s.on[1], t >= s.on[2]]); a_old = th[i - 1]; com = sum(L[:j].dot(a_old[:j]) + L[j] * .5 * a_old[j] for j in range(3) if up[j]) / up.sum(); x_, b_ = xb[i - 1], vb; ab = 95. * (s.Xt(t) + .30 * com - x_) - 17. * b_; vb += ab * dt; xb[i] = x_ + vb * dt
            late, lo = hist[-dl - 1], ho[-dl - 1]; nz += (-nz * 1.6 + g.normal(0, 1, 3) * 5.0) * dt * 6; acc = float(np.clip(ab, -2500, 2500)); al = np.zeros(3)
            for j in range(3):
                if not up[j]: om[j] = 0; continue
                x, Lj = a_old[j], L[j]; al[j] = 9.5 * x - p['gain'] * late[j] - p['damp'] * lo[j] - .10 * acc / Lj + nz[j] * p['noise'] - 2.2 * om[j] - 90 * np.sign(x) * max(0., abs(x) - LIM[j]); acc = .5 * acc + .35 * Lj * al[j]
            om = np.clip((om + al * dt), -1.7, 1.7)
            for (tk, j, f_) in K:
                if t - dt < tk <= t: om[j] = np.clip(om[j] + f_, -1.7, 1.7)
            th[i] = a_old + om * dt; hist.append(th[i].copy()); ho.append(om.copy())
        th = LIM * np.tanh(th / LIM)                                         # nobody leans further than he could (and nobody comes near a real face)
        # feet: they run after the middle of the weight, one at a time
        st = p['stride']; half = s.ws[0] * .20; F = A_([xb[0] - half, xb[0] + half]); fr, to, fly = F.copy(), F.copy(), [-1., -1.]; feet = np.zeros((n, 2, 2)); last = 0
        for i in range(n):
            t = i * dt; v = (xb[min(n - 1, i + 24)] - xb[max(0, i - 24)]) / (48 * dt); want = A_([xb[i] - half, xb[i] + half]) + v * .17
            if max(fly) < 0:
                e = np.abs(want - F); j = int(e.argmax()) if abs(e[0] - e[1]) > 6 else 1 - last
                if e[j] > st * .5: fly[j] = 0.; fr[j] = F[j]; last = j
            for j in (0, 1):
                if fly[j] >= 0:
                    d = .19 if abs(v) < 260 else .15; fly[j] += dt / d; u = min(1., fly[j]); to[j] = want[j] + v * .05; F[j] = fr[j] + (to[j] - fr[j]) * ease(u); feet[i, j] = F[j], 34 * math.sin(math.pi * u)
                    if u >= 1: fly[j] = -1.
                else: feet[i, j] = F[j], 0
        # joints
        bob = 5 * np.abs(np.sin(np.cumsum(np.abs(np.gradient(xb))) / st * math.pi)); J = np.zeros((n, 4, 2)); J[:, 0] = np.c_[xb, bob]
        for j in range(3): J[:, j + 1, 0] = J[:, j, 0] + L[j] * np.sin(th[:, j]); J[:, j + 1, 1] = J[:, j, 1] + L[j] * np.cos(th[:, j])
        # coat
        k0 = max(0, int((s.coat - s.t0) * hz) - hz); nx, ny = s.NX, s.NY; C = np.zeros((n, ny, nx, 2), np.float32); u = np.linspace(-1, 1, nx); v = np.linspace(0, 1, ny); X = None
        def body(i, z):
            """half width and middle of what is under the coat at height z"""
            j = int(np.clip(np.searchsorted(J[i, 1:, 1], z), 0, 2)); r = (z - J[i, j, 1]) / max(1., J[i, j + 1, 1] - J[i, j, 1]); m = J[i, j, 0] + (J[i, j + 1, 0] - J[i, j, 0]) * r; return m, s.ws[j] * .5
        def goal(i):
            nk = J[i, 2] + (J[i, 3] - J[i, 2]) * .30; ax = th[i, 2]; Z = nk[1] + 4 - (nk[1] - s.hem) * v; G = np.zeros((ny, nx, 2)); hw = s.ws.max() * .5 * p['wide']
            for r in range(ny):
                m, w = body(i, Z[r]); sh = min(1., v[r] / .10); q = lerp(s.ws[2] * .44, hw * 1.10 + 24 + 60 * v[r] ** 1.6, math.sin(sh * math.pi / 2)); G[r] = np.c_[m + u * q, np.full(nx, Z[r])]
            return G
        for i in range(k0, n):
            G = goal(i)
            if X is None: X = G.copy(); Xo = X.copy()
            Xv = np.clip((X - Xo) * .965, -6, 6); Xo = X.copy(); X = X + Xv; X[..., 1] -= 900 * dt * dt * 8; X += (G - X) * (.034 - .020 * v[:, None, None] ** .6); X[:2] = G[:2]
            for _ in range(2):
                d = X[1:] - X[:-1]; L0 = np.abs(G[1:, :, 1] - G[:-1, :, 1]) + 1; l = np.hypot(d[..., 0], d[..., 1]) + 1e-6; cor = d * ((l - L0) / l)[..., None]; X[1:] -= cor * .7; X[2:-1] += cor[1:-1, ...] * .0 if ny > 3 else 0
                e = X[:, 1:] - X[:, :-1]; W0 = G[:, 1:, 0] - G[:, :-1, 0]; ce = (e[..., 0] - W0) * .35; X[:, 1:, 0] -= ce * .5; X[:, :-1, 0] += ce * .5
            for r in range(2, ny):
                z = float(X[r, :, 1].mean()); m, w = body(i, z); X[r, 0, 0] = min(X[r, 0, 0], m - w - 14); X[r, -1, 0] = max(X[r, -1, 0], m + w + 14)
            X[:2] = G[:2]; dv = X - G; dv[:, 1:-1] = (dv[:, :-2] + dv[:, 1:-1] * 2 + dv[:, 2:]) / 4; dv[2:-1] = (dv[1:-2] + dv[2:-1] * 2 + dv[3:]) / 4; X = G + dv; C[i] = X      # stiff wool: no crumpled corners
        q = np.arange(0, n, hz / 60).astype(int); return dict(J=J[q].astype(np.float32), th=th[q].astype(np.float32), feet=feet[q].astype(np.float32), C=C[q], v=np.gradient(xb)[q].astype(np.float32) * hz)
    def g(s, k, T): a = s.d[k]; f = float(np.clip((T - s.t0) * 60, 0, len(a) - 1.001)); i = int(f); return a[i] * (1 - (f - i)) + a[i + 1] * (f - i)
    def pose(s, T): return dict(J=s.g('J', T), th=s.g('th', T), feet=s.g('feet', T), C=s.g('C', T), v=float(s.g('v', T)))
    def draw(s, P, T, kinds=('flat', 'step', 'gable'), look=(0., 0.), coat=1., hat_=None, turn=-.35, lid=0., peek=1., own=None, arms=None, smk=1., low=0., top=None, lw=14.):
        """coat 0..1 = how far the collar has been pulled up. own(j, T) -> dict replaces the place of shop j while it is still climbing. arms = {'l': point, 'r': point} of the middle one, in source pixels"""
        p = s.pose(T); J, th, C = p['J'], p['th'], p['C']; feet = p['feet']; res = {}
        def one(j, **kw):
            o = own(j, T) if own else None
            if o: o = dict(o); return shop(P, o.pop('x'), o.pop('z'), s.ws[j], s.hs[j] * 1.13, kinds[j], T=T, seed=j * 1.7 + .4, turn=o.pop('turn', turn), look=o.pop('look', look), **{**kw, **o})
            ft = [(feet[k, 0] - J[0, 0], feet[k, 1] - J[0, 1]) for k in (0, 1)] if j == 0 else [(-.30 * s.ws[j], -6.), (.30 * s.ws[j], -6.)]; return shop(P, J[j, 0], J[j, 1], s.ws[j], s.hs[j] * 1.13, kinds[j], T=T, seed=j * 1.7 + .4, turn=turn, look=look, lid=lid, feet=ft, ang=0. if j == 0 else -th[j] * (1.15 if j == 2 else .8), lean=math.tan(th[0]) if j == 0 else 0, smk=smk if j == 2 else (0 if coat < .5 else None), **{**kw, **(top or {} if j == 2 else {})})
        order = (0, 1, 2)
        if coat <= .01: [res.__setitem__(j, one(j)) for j in order]; res['p'] = p; hat_ is not None and s._hat(P, res[2], hat_, T); return res
        if coat < 1: [res.__setitem__(j, one(j)) for j in order]
        else: one(0); res[2] = one(2)
        s.cloak(P, C, T, coat, arms, peek, look, lid, J, lw, p, turn, low); res['p'] = p; hat_ is not None and s._hat(P, res[2], hat_, T); return res
    def _hat(s, P, r, h, T): r['B'](mat(0, 0)); hat(r['B'], r['hw'] * .0 + h.get('x', 0.), r['H'] * h.get('on', .86) + h.get('dz', 0.), s.ws[2] * 1.12, h.get('ang', 0.))
    def cloak(s, P, C, T, up, arms, peek, look, lid, J, lw, p, turn, low):
        """silhouette, one front edge with buttons, two folds, collar. While it is being pulled up (up < 1) only the lower part exists"""
        ny, nx = C.shape[:2]; r0 = (1 - up) * (ny - 3); k = np.linspace(r0, ny - 1, ny); i = np.clip(k.astype(int), 0, ny - 2); f = (k - i)[:, None, None]; Q = C[i] * (1 - f) + C[i + 1] * f; Lf, Rt, Mi = Q[:, 0], Q[:, -1], Q[:, nx // 2] + (Q[:, nx // 2 + 1] - Q[:, nx // 2]) * -.55 * np.sign(turn) * 0; hem = Q[-1].copy(); hem[:, 1] += 10 * np.sin(np.linspace(0, 3.2 * math.pi, nx) + T * 2.0) * (.4 + min(1., abs(p['v']) / 260)); hem = smooth(hem, 2)
        body = np.r_[smooth(Lf, 2), hem, smooth(Rt, 2)[::-1]]; P.fill(body, mix(CARD, WH, .05)); P.line(smooth(Lf, 2), WH, lw, 1., 101); P.line(hem, WH, lw, 1., 102); P.line(smooth(Rt, 2), WH, lw, 1., 103)
        fr = smooth(Mi, 2)
        # gaps between the buttons, through which the lower two look out
        zz = Mi[:, 1]; nb = 6; bz = np.linspace(zz[2] - 12, zz[-1] + 60, nb)
        if up >= 1 and peek > .02:
            for j in (0, 1):
                e0 = J[j, 1] + (J[j + 1, 1] - J[j, 1]) * .70; mx = float(np.interp(-e0, -zz, Mi[:, 0])); w = s.ws[j]; o = peek * (.96 + .04 * math.sin(T * 3 + j)); gap = [(mx - .40 * w * o, e0 + 4), (mx - .2 * w * o, e0 + .20 * w * o), (mx + .2 * w * o, e0 + .20 * w * o), (mx + .40 * w * o, e0 + 4), (mx + .2 * w * o, e0 - .20 * w * o), (mx - .2 * w * o, e0 - .20 * w * o)]; g = smooth(gap, 2, True); P.fill(g, (8, 6, 5)); l = max(lid, blink(T, j * 1.7 + 2.2)); ew, eh = .115 * w, .105 * w * (1 - l) + 2
                for s_ in (-1, 1): ex = mx + s_ * .165 * w; P.fill(box(ex - ew, e0 - eh, ex + ew, e0 + eh), PALE); P.fill(box(ex + look[0] * ew * .5 - ew * .36, e0 - eh * .55, ex + look[0] * ew * .5 + ew * .36, e0 + eh * .55), CARD)
                P.line(np.r_[g, g[:1]], WH, lw * .8, 1., 110 + j)
        P.line(fr, WH, lw * .8, 1., 104)
        for b in bz:
            if up >= 1 and all(abs(b - (J[j, 1] + (J[j + 1, 1] - J[j, 1]) * .70)) > 52 for j in (0, 1)): P.shape(ell(float(np.interp(-b, -zz, Mi[:, 0])) + 26, b, 10), WH, 7, CARD, 120)
        for c_, a, b, sd in ((1, 5, 14, 1), (nx - 2, 7, ny - 2, -1)):
            if up >= 1: P.line(smooth(Q[a:b, c_] + (sd * 8, 0), 2), mix(CARD, WH, .6), lw * .65, 1., 106)
        if up > .98:                                                        # collar and sleeves
            c0 = Q[0]; n0, n1 = c0[0], c0[-1]; m = Mi[2]; hgt = 46 + 60 * low
            for a, sd in ((n0, -1), (n1, 1)): P.shape([a + (sd * 6, -6), a + (sd * 22, hgt), a + (-sd * .34 * (n1[0] - n0[0]), 10 + hgt * .2), m + (-sd * -4, -8)], WH, lw * .9, mix(CARD, WH, .10), 130 + (sd > 0))
            if arms:
                for k_, (hx, hz) in arms.items():
                    sd = -1 if k_ == 'l' else 1; a0 = Q[3, 0 if sd < 0 else -1] + (-sd * 14, 0); l = max(330., math.hypot(hx - a0[0], hz - a0[1]) * 1.03); m_ = ik(a0, (hx, hz), l, sd); d1 = A_([hx, hz]) - m_; d1 = d1 / (np.hypot(*d1) + 1e-6); e_ = A_([hx, hz]) - d1 * 26; ax = smooth([a0, m_, e_], 3); t_ = np.gradient(ax, axis=0); t_ /= np.hypot(*t_.T)[:, None] + 1e-6; nn = np.c_[-t_[:, 1], t_[:, 0]]; r = np.linspace(40, 30, len(ax))[:, None]; q = np.r_[ax + nn * r, (ax - nn * r)[::-1]]; P.shape(ell(hx, hz, 21), WH, lw * .8, CARD, 134); P.fill(q, mix(CARD, WH, .05)); P.line(ax[4:] + nn[4:] * r[4:], WH, lw * .9, 1., 135); P.line(ax[4:] - nn[4:] * r[4:], WH, lw * .9, 1., 136); P.line([ax[-1] + nn[-1] * 30, ax[-1] - nn[-1] * 30], WH, lw * .9, 1., 137)
