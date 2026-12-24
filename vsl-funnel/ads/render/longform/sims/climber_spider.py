"""The reel `spider`: the real places the little man of lab/climber.py works in (measured in the solved footage, world units, 1 unit = about 10 cm) and his acts.
    python3 climber_spider.py [A B C ...]      bakes the acts to $LF/sims/cl_NAME.npz"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, HERE + '/../../lab', HERE + '/..', HERE + '/../../reels_motion') if p not in sys.path]
import numpy as np, climber as K, climber_parts as P
from climber import V3, unit, plane, meet, Face, Pipe
UP = V3(0, 0, 1.)
# ================================================================ the laundry (scene 1: "I became ..." and "I was up on these walls")
CEIL = 10.42; _b, _l, _r = plane((-3.69, 24.74, 3.16), (.1215, -.9923, .0258)), plane((-10.28, 19.41, 4.44), (.9878, .1546, .0175)), plane((3.56, 24.69, -1.31), (-.9826, -.1859, -.0039))
BACK = Face(_b, [meet(_l, _b, -14), meet(_b, _r, -14), meet(_b, _r, CEIL), meet(_l, _b, CEIL)])
LEFT = Face(_l, [meet(_l, _b, -14) - _l.x * 8.7, meet(_l, _b, -14), meet(_l, _b, CEIL), meet(_l, _b, CEIL) - _l.x * 8.7])
PIPE = Pipe((-9.3480, 22.8410, -13.), (-9.1160, 23.0565, CEIL), .576)       # the white drain pipe in the corner (110 mm, fitted to its edges in 27 pictures, half a pixel)
TUBE = [((-7.4, 20.4, 9.8), .42), ((-3.2, 21., 9.8), .42), ((1., 21.6, 9.8), .34)]      # the long lamp under the ceiling
_nf = unit(V3(.984, .179, 0)); _ew = V3(-_nf[1], _nf[0], 0)
def machine(dz=0., out=0., side=0., yaw=0., tilt=0., w=6.04):
    """the drawn washing machine over the real one (3x4); dz above its place, out into the room, side along the wall"""
    R = np.stack([_ew, -_nf, UP], 1) @ P.rz(yaw) @ P.rx(tilt); o = _nf * (-.30 - .51 * w + out) + _ew * (19.97 + side) + UP * (-10.24 + dz); return np.c_[R * w, o]
# ================================================================ acts
import climber_move as V
from climber_move import Act, through, hand_on, hand_round, hand_rope, sole_on, toe_on, air, facing, grip, stretch, soft
FL = lambda z, n=(0, 0, 1.): (n, z)                                          # a floor for the rope physics
course = lambda k: .54 + .875 * k                                            # the joints of the real wall: one course is .875 units
BIS = unit(_b.n + _l.n); SIDE = np.cross(UP, BIS)                             # out of the corner into the room; picture right when we look into it
def hangs(a, H, d1, d2, S, face, grip_z=(0., .16), swingx=None, curl=.98, twist=0.):
    """he hangs with both hands: H = hands (moments, 3), d1 = way from the hips to the hands, d2 = way from the hips to the feet (unit, moments), face = where he looks"""
    n = a.n; f = unit(face); up = np.array([unit(q) for q in d1]); a.d['pel'] = H - up * (.655 * S); a.d['Rp'] = np.stack([facing(f, up[i] * .6 - d2[i] * .4) for i in range(n)]); a.d['Rc'] = np.stack([facing(f, up[i]) for i in range(n)]); R = a.d['Rc']
    for k, sd, z in (('hl', 1, grip_z[0]), ('hr', -1, grip_z[1])): h = [hand_rope(H[i] - up[i] * z * S, up[i], f * .35 + R[i][:, 0] * sd, S, side=sd) for i in range(n)]; a.d[k] = np.array([q[0] for q in h]); a.d['H' + k[1]] = np.stack([q[1] for q in h]); a.d['c' + k[1]] = np.full(n, curl)
    return a
def legs(a, d2, kick=0., w=7., ph=0., spread=.05, bend=.04):
    """both legs hang along d2 from the hips and kick a little"""
    S, n = a.S, a.n; k = kick if np.ndim(kick) else np.full(n, kick); Rp = a.d['Rp']
    for nm, sd in (('fl', 1), ('fr', -1)):
        o = np.sin(a.t * w + ph + (0 if sd > 0 else math.pi)); L = (P.TH + P.SH) * (.985 - bend - .10 * k * (1 + o)); a.d[nm] = a.d['pel'] + Rp[:, :, 0] * (sd * (P.HIP + spread) * S) + d2 * (L * S)[:, None] - Rp[:, :, 1] * ((.10 * k * o + .03) * S)[:, None]; a.d['F' + nm[1]] = np.stack([foot(-Rp[i][:, 1] * .55 + d2[i] * .8, d2[i] * .55 + Rp[i][:, 1] * .8) for i in range(n)]); a.d['k' + nm[1]] = -Rp[:, :, 1] + Rp[:, :, 0] * sd * .25
    return a
foot = P.foot
def act_A1():
    """one man and one washing machine on one rope: he is too light"""
    S = 4.4; a = Act('A1', S, 1.0); a.neck = 1.3; t = a.t; t0 = .40; up = np.where(t > t0, 31. * (t - t0) ** 2, 0.) - .22 * soft((t - .16) / .22) * (1 - soft((t - .38) / .06)); sw = .16 * np.sin(2.2 * t + .4); H = np.stack([1.15 + sw, 20.3 + 0 * t, -4.9 + up], 1); d1 = np.stack([-.035 * np.cos(2.2 * t + .2), 0 * t, 0 * t + 1], 1); d2 = np.stack([.10 * np.cos(2.2 * t + 1.), -.16 + 0 * t, -1 + 0 * t], 1); d2 /= np.linalg.norm(d2, axis=1)[:, None]
    hangs(a, H, d1, d2, S, (-.10, -1, 0)); legs(a, d2, kick=np.interp(t, (0, .3, .45, .7), (1., 1.3, .5, .1)), w=15.); eye = V3(1.3, 4.5, .2)
    a.key('mouth', (0, 0), (.16, 0), (.42, .8), (1, 1.)); a.key('brow', (0, .5), (.4, 1.2)); a.key('smile', (0, -.6), (1, -.6)); a.finish(look=[(0, V3(-3.4, 10., -6.5)), (.10, V3(-3.4, 10., -6.5)), (.26, eye), (1, eye)])
    w = 2.45; base = -7.3 - up; sw = .13 * np.sin(1.9 * t + 1.); yaw = .30 + .22 * np.sin(1.3 * t + .3) + 1.2 * np.maximum(0, t - t0); Mx = np.stack([np.c_[P.rz(yaw[i]) @ P.ry(.03 * math.sin(1.9 * t[i] + .6)) * w, V3(-1.95 + sw[i], 20.2, base[i])] for i in range(a.n)])
    top = Mx[:, :, 3] + Mx[:, :, 2] * 1.42; far = V3(0, 0, 14.); a.more = dict(M=Mx, r1=np.stack([np.stack([top[i], np.r_[-2.0, 20.2, 14.]]) for i in range(a.n)]), r2=np.stack([np.stack([H[i] - (0, 0, 1.6), H[i], np.r_[1.2, 20.3, 14.]]) for i in range(a.n)])); return a
def act_A2():
    """the machine has pulled him up: he sticks to the wall like a fly, then runs up it, ends under the ceiling, hangs by one hand and looks down at us"""
    S = 4.4; a = Act('A2', S, 3.6); a.pd = float(BACK.n @ BACK.o); B_ = BACK; H = lambda u, k, l=0.: hand_on(B_, u, course(k), S, l); T = lambda u, k, w=0.: toe_on(B_, u, course(k), S, w); eye = V3(.2, 12.4, 2.4)
    a.hold('hl', 0, .78, H(1.35, -1.6, .5)); a.hold('hr', 0, .66, H(3.75, -1.8, -.6)); a.hold('fl', 0, .72, T(1.45, -5.0, .5)); a.hold('fr', 0, .84, T(3.75, -5.2, -.6))
    a.hold('hr', .92, 1.22, H(3.0, 1, -.15)); a.hold('fl', .98, 1.28, T(1.9, -3, .35)); a.hold('hl', 1.16, 1.48, H(1.5, 2, .2)); a.hold('fr', 1.22, 1.54, T(3.0, -2, -.35))
    a.hold('hr', 1.42, 1.74, H(2.4, 4, -.1)); a.hold('fl', 1.48, 1.80, T(1.3, 0, .35)); a.hold('hl', 1.68, 2.00, H(1.0, 5, .2)); a.hold('fr', 1.74, 2.06, T(2.3, 1, -.35))
    a.hold('hr', 1.94, 2.28, H(1.7, 7, -.1)); a.hold('fl', 2.00, 2.34, T(.5, 3, .35)); a.hold('hl', 2.22, 9, H(.2, 9.0, .30)); a.hold('fr', 2.28, 9, T(1.7, 4, -.7)); a.hold('fl', 2.56, 9, T(.1, 4, .2))
    a.hold('hr', 2.74, 9, lambda i: (a.chest(i, -.15, -.375, -.055), grip(UP + B_.x * .25, B_.n), .06), arc=(.10, 0))
    a.carry(B_.n, B_.x * -1, arm=.88, leg=.72, off=.17, lam=.085, chest=[(2.9, B_.at(1.15, course(7.0), 1.1), .35), (3.4, B_.at(1.2, course(7.0), 1.15), .35)])
    n = a.n; o = soft((a.t - 2.40) / .42); g = 1 - soft((a.t - .10) / .14) * (1 - soft((a.t - .62) / .2)); open_ = facing(unit(B_.x * .92 + B_.n * .42), UP); half = facing(unit(B_.x * .95 + B_.n * .12), UP)
    side = facing(unit(B_.x * -.82 - B_.n * .57), UP); w_ = 1. * soft((a.t - .92) / .3) * (1 - soft((a.t - 2.20) / .3))                             # while he climbs he looks where he goes, over his shoulder: we never lose his face
    for k, m in (('Rc', 1.), ('Rp', .8)): a.d[k] = np.stack([P.bent(P.bent(a.d[k][i], half, .52 * (1 - g[i])), open_, o[i] * m) for i in range(n)])
    for k, m in (('Rc', 1.), ('Rp', .35)): a.d[k] = np.stack([P.bent(a.d[k][i], side, w_[i] * m) for i in range(n)])
    a.hold_ = 1; a.neck = 1.5; wave = lambda i: 0.; up = lambda u, k: B_.at(u - 5., course(k) + 1.5, 4.6); low = B_.at(2.4, -7., 1.5)
    a.finish(look=[(0, low), (.16, low), (.30, eye), (.62, eye), (.80, up(2.4, 3)), (1.9, up(1., 9)), (2.3, up(.3, 10)), (2.56, eye), (3.6, eye)]); w = a.d['Hr']; i0 = a.t > 2.95
    a.d['Hr'] = np.stack([w[i] @ P.ry(.42 * math.sin(16. * (a.t[i] - 2.95)) * soft((a.t[i] - 2.95) / .1) * (1 - soft((a.t[i] - 3.42) / .15))) if i0[i] else w[i] for i in range(n)])
    a.key('mouth', (0, 1.), (.30, .9), (.7, 0)); a.key('brow', (0, 1.2), (.7, .2), (2.4, 0), (2.7, .7)); a.key('smile', (0, -.6), (.8, -.2), (2.5, -.2), (2.75, .75)); a.key('lid', (3.18, 0), (3.23, 1), (3.30, 0))
    P0 = a.d['pel'] + a.d['Rp'][:, :, 2] * -.01 * S; s = V.swing(P0 + BACK.n * .18 * S, np.maximum(8., np.linalg.norm(P0 - V3(-1.8, 20.4, -10.5), axis=1) * 1.07), B=np.tile(V3(-1.8, 20.4, -10.5), (n, 1)), planes=[(BACK.n, BACK.n @ BACK.o), (UP, -13.4)], g=55., drag=1.2); a.more = dict(rope=s['rope']); return a
# ================================================================ the garage (scene 0): the treadmill that does not move
FLOOR = -7.2; POST = Pipe((-5.40, 26.75, -4.4), (-5.49, 27.92, -2.05), .17); LOOP = V3(-5.45, 27.50, -2.95); GLAMP = [((-6., 25., 5.), .7), ((-1., 12., 5.), .5)]
GFLOOR = Face(plane((0, 20, FLOOR), (0, 0, 1.)), [(-30, 5, FLOOR), (8, 5, FLOOR), (8, 40, FLOOR), (-30, 40, FLOOR)])
def act_B():
    """he pulls. it is a real treadmill. it does not move"""
    S = 3.15; a = Act('B', S, 7.1); a.neck = 1.5; n, t = a.n, a.t; F0 = V3(-7.55, 28.5, FLOOR); away = unit(V3(-.98, .10, 0)); lat = np.cross(UP, away); eye = V3(-2.6, 10.2, 0.); mach = V3(-3.6, 27.2, -2.6); a.out = UP
    at_ = lambda d, s_=0., z=0.: F0 + away * d * S + lat * s_ * S + UP * z * S; up_ = lambda deg: math.cos(math.radians(min(deg, 88.))) * UP + math.sin(math.radians(min(deg, 88.))) * away
    lean = lambda deg, y=0.: facing(unit(away * math.cos(y) + lat * math.sin(y) - UP * math.tan(math.radians(max(0, deg))) * .0), up_(deg)); st = P.STAND
    # hips, spine: stand and show it | lean into it | hold | let go, look back | everything he has | feet go | flat on his face
    a.key('pel', (0, at_(0, 0, st)), (1.75, at_(0, 0, st)), (2.05, at_(-.05, 0, st - .05)), (2.45, at_(.10, 0, st - .13), 'out'), (3.30, at_(.12, 0, st - .15)), (3.75, at_(-.02, 0, st - .02)), (4.45, at_(-.02, 0, st - .02)), (4.75, at_(-.08, 0, st - .07)), (5.05, at_(.16, 0, st - .20), 'out'), (5.95, at_(.20, 0, st - .23)), (6.18, at_(.30, 0, .085), 'in'), (6.26, at_(.31, 0, .11), 'out'), (6.36, at_(.31, 0, .078), 'in'), (7.1, at_(.31, 0, .078)))
    a.key('Rp', (0, lean(0, .75)), (1.75, lean(0, .75)), (2.05, lean(-6, .2)), (2.45, lean(34, 0), 'out'), (3.30, lean(38, 0)), (3.75, lean(3, .5)), (4.45, lean(3, .5)), (4.75, lean(-10, .1)), (5.05, lean(54, 0), 'out'), (5.95, lean(60, 0)), (6.18, lean(88, 0), 'in'), (7.1, lean(88, 0)))
    a.key('Rc', (0, lean(0, .95)), (1.75, lean(0, .95)), (2.05, lean(-10, .2)), (2.45, lean(44, 0), 'out'), (3.30, lean(50, 0)), (3.75, lean(5, .8)), (4.45, lean(6, .8)), (4.75, lean(-14, .1)), (5.05, lean(62, 0), 'out'), (5.95, lean(68, 0)), (6.18, lean(90, 0), 'in'), (6.30, lean(76, 0), 'out'), (6.75, lean(76, 0)), (7.0, lean(89, 0)))
    ft = lambda d, s_, lift=0., pit=0.: (at_(d, s_, P.ANK + lift), foot(unit(away * math.cos(pit) - UP * math.sin(pit)), unit(-UP * math.cos(pit) - away * math.sin(pit))), 0.)
    a.hold('fl', 0, 2.10, ft(.06, -.09)); a.hold('fr', 0, 1.95, ft(-.07, .09)); a.hold('fr', 2.25, 3.40, ft(-.22, .07, .03, .5)); a.hold('fl', 2.40, 3.55, ft(.16, -.08)); a.hold('fr', 3.62, 4.66, ft(-.07, .09)); a.hold('fl', 3.78, 4.80, ft(.06, -.09))
    tt = 4.95
    for k in range(4):                                                      # he runs on the spot: every foot slips back as soon as his weight is on it
        for nm, sd, o in (('fr', .07, 0.), ('fl', -.08, .15)):
            a_ = tt + k * .30 + o - .09; b_ = a_ + .16; a.hold(nm, a_, b_, (lambda a_, b_, sd: lambda i: ft(np.interp(a.t[i], (a_, b_), (-.02, -.42)), sd, .035, .55))(a_, b_, sd), arc=(.13, 0))
    a.hold('fr', 6.22, 9, (at_(-.33, .075, .06), foot(unit(-UP * .75 - away * .3), unit(-away * .9 + UP * .2)), 0.)); a.hold('fl', 6.26, 9, (at_(-.36, -.085, .06), foot(unit(-UP * .75 - away * .3), unit(-away * .9 + UP * .2)), 0.))
    sh = lambda i: a.chest(i, -.085, .02, -.02); line_ = lambda i: unit(LOOP - sh(i))
    grab = lambda z, sd: lambda i: (lambda p: hand_rope(p, unit(sh(i) - p), a.d['Rc'][i][:, 0] * -1. - a.d['Rc'][i][:, 1] * .6, S, side=sd))(a.chest(i, -.05 + z * .4, -.135 - z * .25, -.13 - z))
    a.hold('hr', 0, 9, grab(.0, -1)); point = lambda i: (a.chest(i, .30, -.05, -.05), grip(unit(mach - a.chest(i, .3, 0, 0)) + UP * .15, UP * -.7 + a.d['Rc'][i][:, 0]), .12)
    a.hold('hl', 0, .10, lambda i: (a.chest(i, .16, -.05, -.36), grip(-UP, -a.d['Rc'][i][:, 0]), .4)); a.hold('hl', .45, 1.60, point); a.hold('hl', 1.95, 3.45, grab(.075, 1)); a.hold('hl', 3.72, 4.50, lambda i: (a.chest(i, .15, -.12, -.24), grip(unit(-a.d['Rc'][i][:, 0] - UP * .3), -a.d['Rc'][i][:, 1] * -1), .5)); a.hold('hl', 4.76, 6.02, grab(.075, 1)); a.hold('hl', 6.2, 9, (at_(.92, -.20, .03), grip(away, -UP), .1)); a.hold('hr', 6.15, 9, (at_(.86, .20, .03), grip(away, -UP), .1)); a.H['hr'][0] = (0, 6.0, a.H['hr'][0][2], None, None)
    a.finish(look=[(0, eye), (.42, eye), (.62, mach), (1.25, mach), (1.50, eye), (1.9, eye), (2.15, at_(3, 0, .55)), (3.40, at_(3, 0, .4)), (3.70, mach), (4.15, mach), (4.36, eye), (4.62, eye), (4.82, at_(3, 0, .5)), (6.1, at_(3, 0, -.1)), (6.35, at_(3., .2, .1)), (6.52, eye), (6.8, eye), (7.0, at_(2, 0, 0))])
    a.key('grit', (0, 0, 'step'), (2.2, 1, 'step'), (3.45, 0, 'step'), (4.85, 1, 'step'), (6.05, 0, 'step')); a.key('angry', (0, 0), (2.0, 0), (2.3, .9), (3.4, .9), (3.7, 0), (4.6, 0), (4.9, 1.2), (6.0, 1.2), (6.2, 0)); a.key('brow', (0, .3), (3.4, 0), (3.8, .9), (4.4, .9), (4.7, -.2), (6.0, -.2), (6.3, 1.)); a.key('smile', (0, .5), (1.6, .4), (3.5, -.4), (6.3, -.7)); a.key('mouth', (0, 0), (6.02, 0), (6.12, .8), (6.4, .5), (6.8, .3)); a.key('lid', (6.82, 0), (6.92, 1), (7.1, 1))
    # the rope: tied to the real post, over his shoulder; tight when he pulls, thrown off when he falls
    A = np.tile(LOOP + unit(F0 + UP * 1.6 - LOOP) * .2, (n, 1)); Hnd = a.d['hr'] + np.einsum('nij,j->ni', a.d['Hr'], V3(0, .22, .6) * P.HAND * S); shp = np.array([sh(i) for i in range(n)]) + UP * .055 * S; d = np.linalg.norm(A - shp, axis=1); tight = np.interp(t, (0, 1.95, 2.25, 3.35, 3.6, 4.70, 4.95, 6.02, 6.12), (0, 0, 1, 1, 0, 0, 1, 1, 0)); L = d * 1.004 * tight + (1 - tight) * np.maximum(d * 1.10, 2.8); e = np.where((t < 6.06)[:, None], shp, at_(.55, .32, .02)); e = np.where((t > 6.06)[:, None], shp[int(6.06 * V.FPS)] + (at_(.45, .34, .02) - shp[int(6.06 * V.FPS)]) * soft((t - 6.06) / .3)[:, None], e)
    s = V.swing(A, np.maximum(L, np.linalg.norm(A - e, axis=1) * 1.003), B=e, planes=[(UP, FLOOR + .03)], g=34., drag=1.); r = s['rope']; hum = tight[:, None] * .012 * np.sin(np.arange(r.shape[1])[None] / (r.shape[1] - 1) * math.pi) * np.sin(t * 95.)[:, None]; r = r + hum[:, :, None] * UP
    tail = np.stack([np.stack([shp[i] * (1 - u) + Hnd[i] * u + a.d['Rc'][i][:, 1] * -.03 * S * math.sin(u * math.pi) for u in np.linspace(0, 1, 8)] + [Hnd[i] - (0, 0, .16 * S * k) for k in (.5, 1., 1.5)]) for i in range(n)]); off = t > 6.04; a.more = dict(rope=r, tail=tail, off=off.astype(float))
    c0 = POST.at(LOOP[2]); a.more['knot'] = np.array([[c0 + .20 * (math.cos(q) * V3(1, 0, 0) + math.sin(q) * V3(0, 1, 0)) + UP * (.06 * (q / 6.28 - 1)) for q in np.linspace(-.5, 12.1, 60)]] * n); return a
# ================================================================ "I was up on these walls, pulling this machine into place"
def act_C1():
    """from the pipe in the corner over to the other wall, the machine on his belt pulls the whole time; one foot slips"""
    S = 4.4; a = Act('C1', S, 3.4); n, t = a.n, a.t; q = soft((t - .95) / 1.0); front = PIPE.at(5.) + BIS * PIPE.r; nn = BIS * (1 - q)[:, None] + LEFT.n * q[:, None]; nn /= np.linalg.norm(nn, axis=1)[:, None]; o = front * (1 - q)[:, None] + LEFT.at(1.5, 5.) * q[:, None]; a.pd = (nn * o).sum(1)
    L_ = LEFT; H = lambda u, v, l=0.: hand_on(L_, u, v, S, l); T = lambda u, v, w=0.: toe_on(L_, u, v, S, w); z0 = 1.42; c = lambda k: z0 + .875 * k                      # joints of the left wall
    a.hold('hr', 0, .22, hand_round(PIPE, 5.9, BIS + SIDE * .6, S)); a.hold('hr', .50, 1.80, hand_round(PIPE, 7.5, BIS + SIDE * .5, S)); a.hold('hl', 0, 1.00, H(1.9, c(5), .1)); a.hold('hl', 1.32, 2.32, H(.75, c(6.0), .25))
    a.hold('fl', 0, .50, T(2.0, c(.6), .3)); a.hold('fl', .72, 1.50, T(1.55, c(1.6), .3)); a.hold('fl', 1.80, 2.98, T(.35, c(2), .5)); wall2 = BACK; ub = BACK.uv(PIPE.at(2.))[0] + 1.35
    a.hold('fr', 0, .66, sole_on(wall2, ub, 1.5, S, UP * -.2 + BIS)); a.hold('fr', .90, 1.10, sole_on(wall2, ub - .15, 2.2, S, UP * -.2 + BIS)); a.hold('fr', 1.44, 2.02, T(2.30, c(1.05), -.35), arc=(.22, 0))
    a.hold('hr', 2.08, 9, H(1.9, c(6.05), -.15)); a.hold('fr', 2.26, 2.62, T(2.15, c(2.1), -.35)); a.hold('hl', 2.62, 9, H(-.1, c(6.9), .3))
    slip = lambda i: (lambda h, d: (h[0] - UP * d, h[1], 0.))(T(2.15, c(2.1), -.35), .95 * float(soft((t[i] - 2.62) / .12)))
    a.hold('fr', 2.62, 2.80, slip); a.hold('fr', 2.98, 9, T(2.05, c(1.9), -.35)); a.hold('fl', 3.2, 9, T(-.2, c(2.9), .5))
    a.carry(nn, x=None, arm=.90, leg=.76, off=.17, lam=.10, hips=[(2.74, L_.at(1.25, 4.1, .9), .5)]); sag = -.32 * S * .3 * np.exp(-((t - 2.76) / .10) ** 2); a.d['pel'] = a.d['pel'] + UP * sag[:, None]
    low = V3(-5.5, 19., -3.); eye = V3(-1.4, 16.9, 3.2); dn = soft((t - 1.0) / .4); half = facing(unit(L_.x * -.86 - L_.n * .50), UP)
    a.d['Rc'] = np.stack([P.bent(a.d['Rc'][i], half, .22 + .20 * float(soft((t[i] - .35) / .3) * (1 - soft((t[i] - .98) / .3))) + .30 * float(soft((t[i] - 2.66) / .25))) for i in range(n)]); a.neck = 1.55
    a.finish(look=[(0, PIPE.at(8.)), (.25, PIPE.at(8.)), (.55, eye), (.95, eye), (1.15, L_.at(-4., 7.0, 3.)), (1.7, L_.at(-4., 7.0, 3.)), (1.95, L_.at(-2., 7.2, 3.)), (2.35, L_.at(-5., 8.4, 3.)), (2.58, L_.at(-5., 8.4, 3.)), (2.72, low), (2.84, low), (2.98, eye), (3.4, eye)])
    a.key('grit', (0, 0, 'step'), (.98, 1, 'step'), (2.62, 0, 'step'), (3.0, 1, 'step')); a.key('angry', (0, .3), (2.6, .7), (2.7, 0), (3.1, .8)); a.key('brow', (0, 0), (2.6, 0), (2.7, 1.2), (3.1, 0)); a.key('mouth', (0, 0), (2.62, 0), (2.68, .9), (2.95, .7), (3.0, 0)); a.key('smile', (0, -.3), (3.4, -.3))
    A = a.d['pel'] + nn * .10 * S; s = V.swing(A, np.full(n, 11.5), load=dict(half=(2.2, 2.2, 3.1)), planes=[(LEFT.n, LEFT.n @ LEFT.o), (BACK.n, BACK.n @ BACK.o)], g=45., drag=.5, start=A[0] - (0, 0, 14.5) + BIS * 2.6 + SIDE * .6, pre=1.6); a.more = dict(rope=s['rope'][:, ::2])
    f0 = T(2.15, c(2.1), -.35)[0]; g = np.random.default_rng(3); k = 9; tm = np.maximum(0, t - 2.64); a.more['crumbs'] = np.stack([f0 - UP * .1 + g.normal(0, .12, 3) + (LEFT.n * g.uniform(.5, 2.6) + L_.x * g.uniform(-1.6, 1.6) + UP * g.uniform(-.5, 1.6)) * tm[:, None] - UP * (30. * tm[:, None] ** 2) for _ in range(k)], 1); return a
def lower(t):
    """how high the machine still hangs over its place: hand over hand, then he holds it, then it drops"""
    k = [(0, 2.7), (.10, 2.7), (.36, 2.35), (.50, 2.35), (.76, 1.95), (.90, 1.95), (1.16, 1.6), (1.30, 1.6), (1.56, 1.3), (1.70, 1.3), (1.98, 1.05), (2.12, 1.05), (2.34, .95), (2.50, .95)]; z = V.through(t, k); f = np.maximum(0, t - 2.50); land = 2.50 + math.sqrt(2 * .95 / 62.); return np.where(t < 2.5, z, np.where(t < land, .95 - 31. * f ** 2, .16 * np.abs(np.sin(np.clip(t - land, 0, .24) / .12 * math.pi)) * np.exp(-9 * (t - land)))), land
def act_C2():
    """in the corner, one foot on each wall, he lets the machine down into its place, hand over hand"""
    S = 4.4; a = Act('C2', S, 3.4); n, t = a.n, a.t; dz, land = lower(t); a.land = land; c = PIPE.at(2.60); look = BIS; w = np.where(t < land, 1., np.exp(-14 * (t - land))); sw = w * np.interp(t, (0, 2.3, 2.5), (1., .8, .35))
    Mx = np.stack([machine(dz[i], out=.55 * sw[i] * math.sin(2.6 * t[i] + .6), side=.42 * sw[i] * math.sin(2.1 * t[i] + 2.), yaw=.10 * sw[i] * math.sin(1.7 * t[i] + 1.), tilt=.035 * sw[i] * math.sin(2.6 * t[i] + 1.4)) for i in range(n)]); top = Mx[:, :, 3] + Mx[:, :, 2] * 1.42
    dip = np.zeros(n); G_ = [.36, .76, 1.16, 1.56, 1.98]                      # he takes the weight again after every hand
    for g in G_: dip += .10 * np.exp(-((t - g - .06) / .07) ** 2)
    pel = c + look * 1.15 + UP * (-.10 - dip - .30 * soft((t - 2.05) / .4) + .42 * V.EASE['back']((t - land) / .35) * (t > land))[:, None]; lean = np.interp(t, (0, 2.0, 2.4, land, land + .2), (.10, .12, .26, .26, -.06)); Rp = np.stack([facing(look, UP + look * -.10)] * n); a.d['pel'] = pel; a.d['Rp'] = Rp; a.d['Rc'] = np.stack([facing(look, UP + look * lean[i]) for i in range(n)])
    ul = BACK.uv(PIPE.at(0))[0]; vl = LEFT.uv(PIPE.at(0))[0]; a.out = look; toe = UP * -.25 + look * .6; a.hold('fl', 0, 9, sole_on(BACK, ul + 1.85, .85, S, toe)); a.hold('fr', 0, 9, sole_on(LEFT, vl - 1.70, 1.05, S, toe))
    up_ = np.array([a.chest(i, .0, -.20, -.02) for i in range(n)]); d = top - up_; ln = np.linalg.norm(d, axis=1); d /= ln[:, None]                                         # the rope runs from here to the machine
    # one hand holds and travels down with the rope, the other goes up and takes over
    T0 = [(-.1, .36), (.50, .76), (.90, 1.16), (1.30, 1.56), (1.70, 1.98), (2.12, 9.)]
    def fist(tk, sd): return lambda i: hand_rope(up_[i] + d[i] * (.06 * S + (dz[int(max(0, tk) * V.FPS)] - dz[i]) * .62), -d[i], look * .8 + SIDE * sd * .5, S, side=sd)
    for j, (x, y) in enumerate(T0):
        nm, sd = (('hr', -1), ('hl', 1))[j % 2]; nx = T0[j + 1][0] if j + 1 < len(T0) else 9.; a.hold(nm, max(0, x) if j else 0, min(9., (T0[j + 2][0] - .14) if j + 2 < len(T0) else 9.), fist(x, sd), arc=(.10, .04 * sd))
    a.hold('hl', 0, .34, fist(-.5, 1), arc=(.1, .04)); a.H['hl'] = sorted(a.H['hl'], key=lambda h: h[0]); a.neck = 1.2; eye = V3(-1.2, 15.4, .6)
    a.finish(look=[(0, top[0]), (.62, top[30]), (.80, eye), (1.05, eye), (1.25, top[62]), (2.5, top[118]), (land + .12, top[-1]), (3.0, eye), (3.4, eye)]); a.key('grit', (0, 1, 'step'), (land + .10, 0, 'step')); a.key('angry', (0, .8), (land, .9), (land + .15, 0)); a.key('brow', (0, -.1), (land, -.1), (land + .15, .8)); a.key('smile', (0, 0), (land, 0), (land + .3, .8)); a.key('mouth', (0, 0), (land, 0), (land + .1, .5), (land + .5, .15))
    slack = np.where(t > land, 1 + .06 * soft((t - land) / .2), 1.002); s = V.swing(up_ + d * .02 * S, np.linalg.norm(top - up_ - d * .02 * S, axis=1) * slack, B=top, planes=[], g=40., drag=1.); a.more = dict(M=Mx, rope=s['rope'], land=np.array([land] * 2)); return a
# ================================================================ the next machine, on its trolley (scene 2): two men sit on the real handle bar
BL, BR = V3(-14.25, 1.82, -1.67), V3(-11.57, 1.18, -1.76); _bn = unit(np.cross(BR - BL, UP)); BAR = Pipe(BL - (BR - BL) * .04, BR + (BR - BL) * .04, .20); LID = Face(plane((-12.6, 2.2, -5.43), (0, 0, 1.)), [(-16.7, 3.4, -5.43), (-8.4, 1.0, -5.43), (-6.2, 9., -5.43), (-14.5, 11.4, -5.43)]); SLAMP = [((-14., -3., 14.), 1.)]
def act_sit(name, sec, who, u, tw, mug=True):
    """one man on the bar: who = 1 he sits on the picture's left. tw = dict of keys (look, shrug, ...)"""
    S = 5.8; a = Act(name, S, sec); n, t = a.n, a.t; f0 = _bn; side = np.cross(-f0, UP); seat = BL + (BR - BL) * u + UP * (.20 + .046 * S) - f0 * .02 * S; sd = who; roll = V.through(t, tw.get('roll', [(0, 0.)])); yaw = V.through(t, tw.get('yaw', [(0, 0.)])); bob = V.through(t, tw.get('bob', [(0, 0.)])); br = .004 * np.sin(t * 1.9 + who)
    a.d['pel'] = seat + UP * (bob * S)[:, None]; a.d['Rp'] = np.stack([facing(f0, UP) @ P.rx(-.12)] * n); a.d['Rc'] = np.stack([facing(f0, UP) @ P.rz(yaw[i]) @ P.ry(roll[i]) @ P.rx(.10 + br[i] * 3) for i in range(n)]); a.out = f0
    for nm, k in (('fl', 1), ('fr', -1)): w = V.through(t, tw.get('kick', [(0, .5)])); o = np.sin(t * 2.3 + who * 1.1 + (0 if k > 0 else 2.0)) * w; a.d[nm] = a.d['pel'] + side * (k * .062 * S) + f0 * ((.225 + .035 * o) * S)[:, None] - UP * ((.335 - .02 * o) * S)[:, None]; a.d['F' + nm[1]] = np.stack([foot(f0 * .9 - UP * (.45 - .25 * o[i]), -UP - f0 * .3) for i in range(n)]); a.d['k' + nm[1]] = np.tile(f0 + UP * .7 + side * k * .15, (n, 1))
    out, inn = ('hr', -1) if who > 0 else ('hl', 1), ('hl', 1) if who > 0 else ('hr', -1)                                                    # the hand on the outside holds the bar, the inner one the mug
    grab = lambda nm, k: lambda i: (seat + side * (k * .165 * S) - UP * (.030 * S) - f0 * .015 * S + UP * .03 * S, grip(unit(f0 * .8 - UP * .5), -UP - f0 * .2), .8); a.hold(out[0], 0, 9, grab(*out))
    for x in tw.get('hand', []): a.hold(inn[0], *x[:2], (lambda p, r, c: lambda i: (a.chest(i, *p), r if np.ndim(r) == 2 else a.d['Rc'][i] @ P.rx(0) @ r, c))(*x[2]))
    a.finish(look=tw['look']); [a.key(k, *v) for k, v in tw.get('face', {}).items()]; return a
def mugrip(k): """the hand round a mug: k = 1 left, -1 right"""; return grip(V3(-k * .75, -.65, .05), V3(k * -.55, .75, 0))
def sitters(E=False):
    S = 5.8; HM = lambda u: BL + (BR - BL) * u + UP * (.20 + .73 * S); eye = V3(-11.5, -11.5, 4.6) if not E else V3(-31., -26., 5.6); m1, m2 = HM(.22), HM(.78); rest1, rest2 = (V3(.085, -.215, -.20), 1), (V3(-.085, -.215, -.20), -1)
    to = lambda h, a, b, k: h + unit(unit(a - h) * (1 - k) + unit(b - h) * k) * 6.                                                             # he looks at the other one, but never so far round that we lose his face
    lap = lambda x, k: ((x, -.21, -.245), mugrip(k), .62); up_ = lambda x, k: ((x, -.24, -.055), mugrip(k), .62); lip = lambda x, k: ((x, -.150, .035), mugrip(k), .62)
    if not E:
        a = act_sit('D1', 4.9, 1, .20, dict(look=[(0, eye), (.75, eye), (1.05, to(m1, m2, eye, .25)), (2.5, to(m1, m2 + UP * .15, eye, .25)), (3.4, to(m1, m2, eye, .3)), (4.1, to(m1, m2, eye, .62)), (4.9, to(m1, m2, eye, .66))], yaw=[(0, 0), (.8, 0), (1.15, -.32), (4.9, -.36)], roll=[(0, .02), (2.6, .02), (3.0, -.05), (4.9, -.04)], hand=[(0, 2.55, lap(.07, 1)), (2.85, 3.9, ((.20, -.27, -.09), grip(V3(.3, -.8, .35), V3(-.3, .2, 1)), .10)), (4.2, 9, lap(.07, 1))], face=dict(brow=[(0, .2), (2.6, .2), (2.95, 1.1), (4.9, .9)], smile=[(0, .3), (4.9, .1)], mouth=[(0, 0), (.55, 0), (.65, .4), (.8, .1), (.95, .45), (1.1, .1), (1.3, .5), (1.6, 0), (2.7, 0), (2.85, .45), (3.0, .1), (3.2, .5), (3.4, .1), (3.6, .45), (3.9, .15), (4.2, .3), (4.45, 0)])))
        b = act_sit('D2', 4.9, -1, .80, dict(look=[(0, eye + V3(6, 0, -3)), (1.5, eye + V3(6, 0, -3)), (1.95, to(m2, m1, eye, .5)), (3.7, to(m2, m1, eye, .5)), (4.05, eye), (4.35, eye), (4.55, to(m2, m1, eye, .45))], yaw=[(0, 0), (1.6, 0), (2.0, .30), (4.9, .30)], roll=[(0, -.02), (4.9, 0)], bob=[(0, 0)], hand=[(0, 9, lap(-.07, -1))], face=dict(sl=[(0, 0), (4.10, 0), (4.30, 1.2), (4.62, 1.2), (4.85, 0)], sr=[(0, 0), (4.10, 0), (4.30, 1.2), (4.62, 1.2), (4.85, 0)], brow=[(0, 0), (2.1, .3), (3.9, .3), (4.2, 1.1)], smile=[(0, .1), (4.0, .1), (4.3, -.5)], lid=[(2.9, 0), (2.98, 1), (3.06, 0)])))
    else:
        a = act_sit('E1', 2.4, 1, .20, dict(look=[(0, to(m1, m2, eye, .5)), (1.25, to(m1, m2, eye, .5)), (1.5, eye), (2.4, eye)], yaw=[(0, -.34), (1.1, -.34), (1.5, -.06), (2.4, 0)], roll=[(0, -.02), (.84, -.10), (1.2, 0)], kick=[(0, .6), (2.4, 1.)], hand=[(0, .42, lap(.07, 1)), (.80, .98, up_(.105, 1)), (1.45, 9, lip(.03, 1))], face=dict(smile=[(0, .3), (.7, .9), (2.4, .7)], brow=[(0, .5), (.8, 1.), (2.4, .4)], lid=[(1.42, 0), (1.55, .95), (2.05, .95), (2.15, 0)])))
        b = act_sit('E2', 2.4, -1, .80, dict(look=[(0, to(m2, m1, eye, .25)), (1.25, to(m2, m1, eye, .25)), (1.55, eye), (2.4, eye)], yaw=[(0, .30), (1.1, .30), (1.55, .05), (2.4, 0)], roll=[(0, 0), (.84, .10), (1.2, 0)], kick=[(0, .6), (2.4, 1.)], hand=[(0, .48, lap(-.07, -1)), (.80, .98, up_(-.105, -1)), (1.50, 9, lip(-.03, -1))], face=dict(smile=[(0, .2), (.75, .9), (2.4, .8)], brow=[(0, .4), (.8, 1.), (2.4, .4)], lid=[(1.5, 0), (1.62, .95), (2.1, .95), (2.2, 0)])))
    return a, b
def pair(i, E=False): return lambda: sitters(E)[i]
# ================================================================ the balance: one rope, the machine on the left, men on the right, his real head in the middle
def camera_way(T):
    """what the hanging set feels of his real hand: the turns of the lens as a way sideways (units), smooth across the cuts of the footage"""
    os.environ['VERT'] = '1'; import vert, world; sys.modules.setdefault('vert', vert); vert.load('spider', design=False); W = world.get(); f = np.array([vert.srcf(x) for x in T]); y = np.empty(len(T))
    for i, k in enumerate(f): Q, q, _ = W.cam(int(k)); d = Q.T @ V3(0, 1, 0); y[i] = math.atan2(-d[0], d[1])
    d = np.r_[0, np.diff(y)]; d[np.r_[False, W.runs[f[1:]] != W.runs[f[:-1]]] | (np.r_[0, np.abs(np.diff(f))] > 2) | (np.abs(d) > .09)] = 0; return V.smooth(np.cumsum(d), .10)
BT0, BT1 = 28.2, 62.3                                                        # reel seconds
def act_balance():
    S = 3.3; w = 2.75; HGT = 1.42 * w; a = Act('BAL', S, BT1 - BT0, t0=BT0); n = a.n; T = a.t + BT0; Xc = -np.tanh(camera_way(T) * 1.2) * 1.9; ch = 1.10 * S; k_ = lambda *k: through(T, list(k)); zp = 13.5; XM, XH = -2.75, 3.65
    # how high: z of my hands; the machine goes the other way
    zh = k_((28, 5.75), (46.20, 5.75), (46.55, 5.0, 'out'), (46.74, 5.07), (47.02, 4.4, 'out'), (47.12, 4.45), (47.45, 3.75, 'out'), (48.10, 3.75), (48.55, 3.7), (49.05, 5.0, 'out'), (57.0, 5.3, 'lin'), (59.70, 5.4, 'lin'), (60.30, 5.4), (60.62, 5.1), (61.30, 2.9, 'out')) + .05 * np.sin(T * 1.3); zh = V.spring(zh, 13., .34); zb = 6.75 - zh
    sm = V.swing(np.stack([Xc + XM, 0 * T, 0 * T + zp], 1), zp - (zb + HGT), load=dict(half=(w / 2, w / 2, HGT / 2), yaw=.42), g=26., drag=.35, yawk=.5, turn_=.10); Mx = V.carton(sm, w, (w / 2, w / 2, HGT / 2)); Mx[:, 0, 3] -= Xc; rM = sm['rope'] - Xc[:, None, None] * V3(1, 0, 0)
    Lr = zp - zh + 2 * ch; sh = V.swing(np.stack([Xc + XH, 0 * T, 0 * T + zp], 1), Lr, n=64, g=26., drag=.30); rH = sh['rope'] - Xc[:, None, None] * V3(1, 0, 0)
    def arc(i, s): u = np.clip(s / Lr[i] * 63, 0, 62.999); j = int(u); return rH[i, j] * (1 - u + j) + rH[i, j + 1] * (u - j)
    sH = zp - zh; out = {}; eye = V3(0, -14., -1.)
    def hanger(name, s0, face, ph, kick):
        """a man whose hands are s0(i) along the rope"""
        m = Act(name, S, BT1 - BT0); H = np.array([arc(i, s0[i]) for i in range(n)]); Pl = np.array([arc(i, s0[i] + .655 * S) for i in range(n)]); An = np.array([arc(i, s0[i] + 1.09 * S) for i in range(n)]); d1 = H - Pl; d2 = An - Pl; d1 /= np.linalg.norm(d1, axis=1)[:, None]; d2 /= np.linalg.norm(d2, axis=1)[:, None]; hangs(m, H, d1, d2, S, face); legs(m, d2, kick=kick, w=5.2, ph=ph, spread=.0, bend=.03); return m, H, d1, d2
    def take_(m, pre, look, face):
        m.neck = 1.2; m.finish(look=[(x - BT0, y, *z) for x, y, *z in look])
        for k, v in face.items(): m.d[k] = through(T, v)
        for k, v in m.d.items(): out[pre + k] = np.asarray(v, float)
        return m
    mach = V3(XM, -.6, 3.2); newst = V3(XM + .2, -.5, 6.2); calm = k_((28, .5), (40, .35), (45.8, .2), (48, .1), (52, .25), (62, .2))
    me, H0, u0, v0 = hanger('me', sH, (-.25, -1, 0), 0., calm * .35)
    # "a psycho": one hand lets go and says hello
    q = soft((T - 38.95) / .30) * (1 - soft((T - 40.25) / .35)); hw = np.array([me.chest(i, -.30, -.20, .16) for i in range(n)]); me.d['hr'] = me.d['hr'] * (1 - q)[:, None] + hw * q[:, None]; me.d['Hr'] = np.stack([P.bent(me.d['Hr'][i], grip(UP + V3(-.25 + .35 * math.sin(13 * T[i]), 0, 0), V3(0, -1, 0)), q[i]) for i in range(n)]); me.d['cr'] = me.d['cr'] * (1 - q) + .06 * q
    yes = V3(1, -14, -2.); mate_at = V3(XH, -3., -2.); up_new = V3(XH, -1., 12.)
    take_(me, 'm0_', [(28, mach), (31.9, mach), (32.25, eye), (33.4, eye), (38.5, mach), (38.75, eye), (40.6, eye), (41.3, mach), (43.0, mach), (43.25, up_new), (44.4, up_new), (44.8, mach), (48.0, mach), (48.3, newst), (55.9, newst), (57.6, newst), (57.85, mate_at), (58.3, mate_at), (58.6, eye), (59.3, eye), (59.7, newst), (60.4, up_new), (60.8, mach), (61.3, eye), (62.3, eye)],
          dict(smile=[(28, -.2), (32.1, -.2), (32.4, .6), (38.6, .3), (39.1, 1.), (40.4, .8), (41, .1), (46.1, 0), (48, -.1), (57.6, -.3), (58.5, .2), (61.2, .2), (61.5, 1.)], grit=[(28, 0, 'step'), (46.2, 1, 'step'), (47.6, 0, 'step'), (60.6, 1, 'step'), (61.2, 0, 'step')], brow=[(28, .4), (39, .9), (40.5, .3), (46.1, -.2), (47.7, .5), (48.6, .9), (57.5, 1.1), (60, .4), (61.4, .8)], mouth=[(28, 0), (48.7, 0), (48.9, .7), (49.4, 0), (62, 0)], lid=[(30.2, 0), (30.28, 1), (30.36, 0), (35, 0), (42.0, 0), (42.08, 1), (42.16, 0), (50.7, 0), (50.78, 1), (50.86, 0), (54.4, 0), (54.48, 1), (54.56, 0)]))
    ank = (me.d['fl'] + me.d['fr']) / 2; mt, H1, u1, v1 = hanger('mate', sH + ch, (-.15, -1, 0), 1.7, calm)
    for nm, sd in (('hl', 1), ('hr', -1)):
        for i in range(n): p = me.d['f' + nm[1]][i] + u1[i] * .035 * S; h = hand_rope(p, u1[i], V3(sd * .9, -.5, 0), S, side=sd); mt.d[nm][i], mt.d['H' + nm[1]][i] = h[0], h[1]
    up_me = V3(XH, -2.5, 6.); take_(mt, 'm1_', [(28, V3(0, -9, -8.)), (29.6, V3(0, -9, -8.)), (30.0, mach), (32.4, mach), (32.7, eye), (33.4, eye), (38.5, eye), (39.25, up_me), (40.4, up_me), (40.9, eye), (41.6, mach), (47.9, mach), (48.35, newst), (57.7, newst), (57.95, up_me), (58.4, up_me), (58.75, eye), (59.4, eye), (59.8, newst), (60.8, mach), (61.4, eye), (62.3, eye)],
          dict(smile=[(28, -.5), (38.5, -.4), (39.2, -.9), (41, -.4), (62, -.2)], grit=[(28, 0, 'step'), (46.3, 1, 'step'), (47.7, 0, 'step'), (60.6, 1, 'step'), (61.3, 0, 'step')], brow=[(28, .7), (39.3, 1.3), (41, .5), (46.2, 0), (48.6, .9), (57.6, 1.1), (62, .6)], mouth=[(28, 0), (39.3, 0), (39.45, .5), (40.2, .3), (40.5, 0), (48.7, 0), (48.95, .8), (49.5, 0)], lid=[(31.4, 0), (31.48, 1), (31.56, 0), (43.9, 0), (43.98, 1), (44.06, 0), (52.0, 0), (52.08, 1), (52.16, 0), (56.0, 0), (56.08, 1), (56.16, 0)]))
    # the new one: comes down the rope, helps, jumps over to the machine, takes his cap off, says it, jumps back
    JA, JB, JC, JD = 47.98, 48.52, 59.78, 60.28; sN = k_((43.0, -1.5), (43.35, 1.0), (44.35, 0), (60, 0)); s_on = sH - ch * .93; sN = np.where(T < 44.35, np.interp(soft((T - 43.15) / 1.15), (0, 1), (-2.8, 0)) + s_on, s_on); nw, H2, u2, v2 = hanger('new', np.maximum(.02, sN), (-.2, -1, 0), 3.1, calm * .5); c = {k: v.copy() for k, v in nw.d.items()}
    for i in range(n):                                                       # on the rope: feet clamp it
        for nm, sd in (('fl', 1), ('fr', -1)): c[nm][i] = arc(i, max(.02, sN[i]) + 1.0 * S) + V3(sd * .03 * S, -.05 * S, 0); c['k' + nm[1]][i] = V3(sd * .8, -.8, .2)
    top = Mx[:, :, 3] + Mx[:, :, 2] * 1.42; m = Act('new', S, BT1 - BT0); st = P.STAND; cr = k_((48, 0), (JB, .30), (JB + .10, .36, 'out'), (49.0, .02), (59.25, .02), (59.58, .26), (JC, -.02, 'in'), (60, 0)); br = .006 * np.sin(T * 2.2); face_ = k_((48, .25), (49.2, .30), (51.4, .55), (57.9, .55), (58.4, .1), (59.3, .8), (62, .8)); bow = k_((48.4, .5), (49.1, .04), (53.30, .04), (53.66, .42), (54.04, .42), (54.38, .05), (54.75, .30), (55.45, .30), (55.85, .02), (59.25, .02), (59.55, .5), (JC, .1))
    shr = k_((58.15, 0), (58.35, 1.2), (58.75, 1.2), (59.0, 0)); BY = V3(.62, -.30, 0); stand = top + BY + UP * ((st - cr + br) * S)[:, None]; F_ = np.stack([facing(V3(face_[i], -1, 0), UP) for i in range(n)]); g1 = (T >= JB) & (T < JC); fly1 = (T >= JA) & (T < JB); fly2 = (T >= JC) & (T < JD)
    iA, iB, iC, iD = (int((x - BT0) * V.FPS) for x in (JA, JB, JC, JD)); pel = np.where(g1[:, None], stand, c['pel']); u = ((T - JA) / (JB - JA)); hop = lambda u, p, q, h: p * (1 - u)[:, None] + q * u[:, None] + UP * (4 * h * u * (1 - u))[:, None]; pel = np.where(fly1[:, None], hop(np.clip(u, 0, 1), np.tile(c['pel'][iA], (n, 1)), stand, .60), pel); u2_ = np.clip((T - JC) / (JD - JC), 0, 1); pel = np.where(fly2[:, None], hop(u2_, np.tile(stand[iC], (n, 1)), c['pel'], .80), pel); air_ = np.maximum(np.sin(np.clip(u, 0, 1) * math.pi) * fly1, np.sin(u2_ * math.pi) * fly2); on = g1 | fly1 | fly2; mixg = np.clip(np.where(g1, 1., np.where(fly1, soft(u * 1.6), np.where(fly2, 1 - soft((u2_ - .55) / .45), 0.))), 0, 1)
    m.d['pel'] = pel; m.d['Rp'] = np.stack([P.bent(c['Rp'][i], F_[i] @ P.rx(-.5 * bow[i]), mixg[i]) for i in range(n)]); m.d['Rc'] = np.stack([P.bent(c['Rc'][i], F_[i] @ P.rx(bow[i] * 1.0 + .10 * air_[i]), mixg[i]) for i in range(n)]); m.d['sl'] = m.d['sr'] = shr
    base = top + BY; B_ = lambda i, x, y, z: base[i] + F_[i] @ V3(x, y, z) * S; hip = lambda i, sd: (m.d['pel'][i] + m.d['Rp'][i] @ V3(sd * .105, -.02, .045) * S, grip(m.d['Rp'][i] @ V3(-sd * .5, -.6, -.3), m.d['Rp'][i] @ V3(-sd * .7, .5, 0)), .5); ch_ = lambda i, x, y, z: m.chest(i, x, y, z); Rc = m.d['Rc']
    side_ = lambda i, sd: (ch_(i, sd * .155, -.04, -.40), grip(-UP + Rc[i] @ V3(0, -.15, 0), Rc[i] @ V3(-sd, 0, 0)), .35); fore = lambda i, x: (ch_(i, x, -.165, .165), grip(Rc[i] @ V3(1., -.05, .1), Rc[i] @ V3(0, 1, 0)), .15); hold_cap = lambda i, sd: (ch_(i, -.115, -.165, -.185), grip(Rc[i] @ V3(.85, -.25, .15), Rc[i] @ V3(.1, .75, .5)), .60)
    temple = lambda i: (ch_(i, .185 + .022 * math.cos(11 * T[i]), -.09, .10 + .022 * math.sin(11 * T[i])), grip(Rc[i] @ V3(-.75, .1, .6), Rc[i] @ V3(-.5, .2, -.6)), .75); offer = lambda i: (ch_(i, .30, -.18, -.09), grip(Rc[i] @ V3(.7, -.6, .25), Rc[i] @ V3(-.1, -.3, 1)), .08); rope_ = lambda nm: lambda i: (c[nm][i], c['H' + nm[1]][i], .98)
    def hands(nm, *ks):
        """body-bound hand poses at reel seconds, eased from one to the next"""
        X, R, C = np.empty((n, 3)), np.empty((n, 3, 3)), np.empty(n); ts = [k[0] for k in ks]
        for i in range(n):
            j = max(0, int(np.searchsorted(ts, T[i], 'right')) - 1); k = ks[j]; nx = ks[min(j + 1, len(ks) - 1)]; p, r, q_ = k[1](i); d_ = nx[2] if len(nx) > 2 else .3
            if j + 1 < len(ks) and T[i] > nx[0] - d_: p2, r2, q2 = nx[1](i); e = float(soft((T[i] - nx[0] + d_) / d_)); p, r, q_ = p + (p2 - p) * e, P.bent(r, r2, e), q_ + (q2 - q_) * e
            X[i], R[i], C[i] = p, r, q_
        m.d[nm], m.d['H' + nm[1]], m.d['c' + nm[1]] = X, R, C
    two_ = V3(XH, -2., 3.); down = V3(-1.2, -9., -2.)
    look_ = [(28, mach), (43.1, V3(XH, -4, -9)), (44.3, V3(XH, -4, -9)), (44.7, mach), (47.7, mach), (47.9, top[iB]), (48.7, top[iB] + V3(1, -4, 0)), (49.3, V3(-2, -12, 2)), (50.4, V3(-2, -12, 2)), (50.75, two_), (53.34, two_), (53.62, down), (54.0, down), (54.28, two_), (54.6, down), (55.4, down), (55.8, two_), (57.6, two_), (57.85, eye), (58.1, eye), (58.4, eye), (58.85, V3(-2, -12, 1)), (59.3, two_ + UP * 4), (60.3, two_ + UP * 4), (60.8, mach), (61.3, eye), (62.3, eye)]
    # where the cap sits (it needs his head, his head needs no hands): he takes it by the peak
    import copy; mm = copy.copy(m); mm.d = {k: v.copy() for k, v in m.d.items() if k not in ('hl', 'hr')}; mm.neck = 1.2; mm.finish(look=[(x - BT0, y, *z) for x, y, *z in look_]); J = [P.spine(dict(pel=m.d['pel'][i] / S, Rp=m.d['Rp'][i], Rc=m.d['Rc'][i], Rh=mm.d['Rh'][i])) for i in range(n)]
    HC = np.array([(q[2] + q[4] @ V3(0, .004, .012) + q[5] @ V3(0, -.006, .098 * P.HEAD)) * S for q in J]); PK = V3(0, -.118, .026) * P.HEAD * S; FI = V3(0, .34, .92) * P.HAND * S
    def brim(i): R = grip(Rc[i] @ V3(.45, .75, .25), Rc[i] @ V3(.05, .25, -1)); return HC[i] + mm.d['Rh'][i] @ PK - R @ FI, R, .62
    low_cap = lambda i: (ch_(i, -.150, -.150, -.335), *hold_cap(i, -1)[1:])                                                                   # down at his belt while the other hand talks
    aside_ = lambda i: (ch_(i, -.27, -.21, .02), grip(Rc[i] @ V3(.55, -.35, .55), Rc[i] @ V3(.3, .6, -.4)), .62)
    wide_ = lambda sd: lambda i: (ch_(i, sd * .30, -.06, .10), grip(Rc[i] @ V3(sd * .8, 0, .6), Rc[i] @ V3(0, -1, 0)), .1)
    hands('hr', (28, rope_('hr')), (JA, rope_('hr')), (48.25, wide_(-1), .2), (48.95, lambda i: side_(i, -1), .4), (49.55, lambda i: fore(i, -.11), .35), (50.0, lambda i: fore(i, .02), .4), (50.45, lambda i: hip(i, -1), .4), (52.74, lambda i: hip(i, -1)), (52.92, aside_, .18), (53.08, brim, .15), (53.27, aside_, .17), (53.50, lambda i: hold_cap(i, -1), .22), (55.60, lambda i: hold_cap(i, -1)), (56.05, low_cap, .45), (58.48, low_cap), (58.70, aside_, .20), (58.88, brim, .17), (59.0, brim), (59.35, lambda i: side_(i, -1), .32), (59.95, wide_(-1), .25), (JD, rope_('hr'), .25), (62.3, rope_('hr')))
    hands('hl', (28, rope_('hl')), (JA, rope_('hl')), (48.25, wide_(1), .2), (48.95, lambda i: side_(i, 1), .4), (50.55, lambda i: hip(i, 1), .4), (55.95, lambda i: hip(i, 1)), (56.35, offer, .34), (56.95, offer), (57.25, temple, .3), (57.95, temple), (58.30, offer, .3), (58.80, offer), (59.2, lambda i: side_(i, 1), .35), (59.95, wide_(1), .25), (JD, rope_('hl'), .25), (62.3, rope_('hl')))
    for nm, sd in (('fl', 1), ('fr', -1)):
        gf = np.stack([base[i] + F_[i] @ V3(sd * .075, 0, P.ANK) * S for i in range(n)]); rope_f = c[nm]; jump = m.d['pel'] + np.einsum('nij,j->ni', m.d['Rp'], V3(sd * .09, .10 if sd > 0 else -.12, -.30 if sd > 0 else -.34)) * S; e1 = np.where(fly1, soft(u / .35), 0) ; X = np.where(g1[:, None], gf, rope_f); X = np.where(fly1[:, None], (rope_f * (1 - e1)[:, None] + jump * e1[:, None]) * (1 - soft((u - .7) / .3))[:, None] + gf * soft((u - .7) / .3)[:, None], X); X = np.where(fly2[:, None], (gf[iC] * (1 - soft(u2_ / .3))[:, None] + jump * soft(u2_ / .3)[:, None]) * (1 - soft((u2_ - .6) / .4))[:, None] + rope_f * soft((u2_ - .6) / .4)[:, None], X)
        m.d[nm] = X; m.d['F' + nm[1]] = np.stack([P.bent(c['F' + nm[1]][i], foot(F_[i] @ V3(sd * .30, -1, 0), -UP), mixg[i]) for i in range(n)]); m.d['k' + nm[1]] = np.where(on[:, None], np.einsum('nij,j->ni', F_, V3(sd * .25, -1, 0)), c['k' + nm[1]])
    take_(m, 'm2_', look_,
          dict(smile=[(28, .2), (49, -.1), (51.9, -.2), (56, 0), (58.1, -.4), (58.9, .3), (61.2, .4), (61.5, 1.)], brow=[(28, .3), (50.6, .2), (51, .9), (52.8, .4), (55.8, .9), (57.9, 1.), (58.3, 1.3), (59, .3), (61.4, .8)], mouth=[(28, 0), (49.0, 0), (49.15, .35), (49.6, .2), (50.2, .3), (50.6, 0)] + [x for t0 in (52.74, 53.05, 53.6, 54.0, 54.55, 54.95, 55.2, 56.2, 56.42, 56.7, 57.1, 57.32, 57.58) for x in ((t0, .05), (t0 + .08, .5), (t0 + .18, .08))] + [(58.0, 0), (62, 0)], lid=[(49.6, 0), (49.7, .9), (50.1, .9), (50.2, 0), (53.48, 0), (53.60, .95), (54.02, .95), (54.16, 0), (54.65, 0), (54.75, .95), (55.4, .95), (55.55, 0), (58.3, 0), (58.38, .9), (58.7, .9), (58.8, 0)], grit=[(28, 0, 'step'), (46.2, 1, 'step'), (47.6, 0, 'step'), (60.6, 1, 'step'), (61.2, 0, 'step')], sl=[(58.15, 0), (58.35, 1.2), (58.75, 1.2), (59.0, 0)], sr=[(58.15, 0), (58.35, 1.2), (58.75, 1.2), (59.0, 0)]))
    # the cap: on his head, in his hand, on his head
    e = soft((T - 53.04) / .06) * (1 - soft((T - 58.90) / .06)); g0, g1_ = 53.08, 58.88; i0, i1 = (int((x - BT0) * V.FPS) for x in (g0, g1_))
    # in his hand it is held by the peak, its side to us: that is the picture everybody knows of a cap
    way = P.rz(math.radians(-62)) @ P.rx(-.18); q = soft((T - g0) / .40) * (1 - soft((T - g1_ + .36) / .36)); fist_ = lambda i: m.d['hr'][i] + m.d['Hr'][i] @ FI; CR = np.stack([P.bent(m.d['Rh'][i], m.d['Rc'][i] @ way, q[i]) if e[i] > .5 else m.d['Rh'][i] for i in range(n)]); CP = np.array([fist_(i) - CR[i] @ PK for i in range(n)]); d0, d1_ = HC[i0] - CP[i0], HC[i1] - CP[i1]; CP = np.where((e > .5)[:, None], CP + d0 * (1 - soft((T - g0) / .3))[:, None] + d1_ * soft((T - g1_ + .3) / .3)[:, None], HC)
    cnt = np.where(T < 43.12, 2, 3).astype(float); m0 = np.array([min(63, int(sH[i] / Lr[i] * 63)) for i in range(n)]); rope_men = np.stack([np.array([arc(i, x) for x in np.linspace(0, max(.1, sH[i] + .30 * S), 40)]) for i in range(n)]); a.d = {}; a.K = {}; a.more = dict(M=Mx, ropeM=rM, ropeH=rope_men, men=cnt, capR=CR, capP=CP, **out); a.d = dict(pel=out['m0_pel']); return a
BAKES = dict(A1=act_A1, A2=act_A2, B=act_B, C1=act_C1, C2=act_C2, D1=pair(0), D2=pair(1), E1=pair(0, True), E2=pair(1, True), BAL=act_balance)
if __name__ == '__main__':
    for k in sys.argv[1:] or BAKES:
        a = BAKES[k]()
        for n, v in a.K.items(): a.d[n] = V.through(a.t, v)
        a.save(**getattr(a, 'more', {})); e = stretch(a.d, a.S) if 'hl' in a.d else {}; print('  reach (1 = straight):', {q: f'{np.median(x):.2f} max {x.max():.2f} at {a.t[int(x.argmax())]:.2f}' for q, x in e.items()})
