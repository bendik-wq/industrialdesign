"""The bakes of the reel two_sec (lab/coverlet.py): python3 coverlet_two_sec.py [short] [turn] [long] [knit] [drain] [last] [still]     about 5 s of one core per second of film
Times come from his words, so a bake is only made again when the cut changes."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../../lab', HERE + '/../../reels_motion', HERE]; os.environ['VERT'] = '1'
import coverlet as C
ez = lambda x: (lambda x: x ** 3 * (x * (6 * x - 15) + 10))(min(1., max(0., x))); NV, NU = C.NV, C.NU
BR = 2.9                                                                      # seconds for one breath of a big man
breath = lambda T: .5 - .5 * math.cos(2 * math.pi * T / BR)
def times(): import vert as V; V.load('two_sec', design=False); return times_now()
def times_now():
    import vert as V; at, end = V.at, V.end; n = V.R['len']
    return dict(turn0=at('EBITDA', 1) - .30, covers=at('covers'), turn=at('service') - .10, falls=at('1.5') - .62, long1=at('when you go') + .1, knit0=at('we best damn') - .1, knit1=end('for itself') + .30, hole0=at('we cannot afford', 1) - .25, drain=at('going down'), hole1=end('toilet') + .2, last=at('free cash flow covering') - .1, tuck=at('1.5', 1) - .1, end=n)
def between(s, k=1.):
    """the cloth sinks in between his feet and beside them, so that you see that there are feet under it"""
    X = s.X; y, z = X[..., 1], X[..., 2]; g = (y > -.35) & (y < 2.0) & (z > .55) & (np.abs(X[..., 0]) < .62); s.V[..., 2][g] -= 4.2 * k; s.V[..., 2][:] = np.maximum(s.V[..., 2], -14.)
    g = (y > -.75) & (y <= -.05) & (np.abs(X[..., 0]) < .75) & (z > -.2); s.V[..., 1][g] += 1.2 * k
def lowered(s, z, wave=.35, front=-1.15):
    """held out flat above the bed, the rest hangs down in front of it: the way you make a bed"""
    v = np.linspace(0, s.L, NV); u = np.linspace(-1, 1, NU); fl = C.CHIN + .05 - front; r = .5; y = np.where(v < fl, C.CHIN + .05 - v, front - r * np.sin(np.clip((v - fl) / r, 0, math.pi / 2))); zz = np.where(v < fl, z, z - r * (1 - np.cos(np.clip((v - fl) / r, 0, math.pi / 2))) - np.maximum(0, v - fl - r * math.pi / 2)); h = np.clip((v - fl) / 1.5, 0, 1)
    s.X[..., 0] = u[None] * C.WIDE / 2 * .93; s.X[..., 1] = y[:, None] + h[:, None] * .22 * np.sin(u[None] * 9.); s.X[..., 2] = zz[:, None] + (1 - h[:, None]) * (wave * np.sin(v[:, None] * 1.5 + .4) * (.6 + .4 * np.cos(u[None] * 3)) - .5 * u[None] ** 2)
def path(y0, z0):
    """the way over the sleeper from the needles to his chin"""; P = np.array([(y0, z0), (.9, 2.95), (2.4, 2.5), (4.2, 2.35), (5.6, 2.45), (6.5, 2.15), (C.CHIN, 1.62)]); from_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return P, from_
NEEDLE = (.02, 2.45, 1.05)                                                     # y, z, half width of the row on the needles
DRAIN = (0., .62)
if __name__ == '__main__':
    q = times(); w = sys.argv[1:] or ['short', 'turn', 'long', 'knit', 'drain', 'last']; import time
    def done(n, o, t): print(n, len(o), 'frames', round(time.time() - t, 1), 's', flush=True)
    if 'short' in w:                                                        # much too short: only his breath moves it, and his feet that look for warmth
        t = time.time(); s = C.Sim(.6, z=3.2, drag=2.); done('short', s.run(4.6, lambda T: C.sleeper(breath(T)), each=lambda s, T: setattr(s, 'drag', 2. if T > -.6 else 5.), pre=1.7, name='cv_short'), t)
    if 'turn' in w:                                                         # exactly as long as he is. Then he stirs in his sleep and pulls it up to his nose
        t = time.time(); s = C.Sim(1., z=3.6, drag=2.); T0, T1 = q['turn0'], q['falls'] + .7; tu = q['turn']; st = {}
        def each(s, T):
            s.drag = 5. if T < T0 - .6 else 1.6
            if T < tu: between(s, .22); st['X'] = s.X.copy()
            else:                                                           # both his fists have it: the edge goes over his chin, all the rest comes after it
                if 'r' not in st: st['r'] = [int(np.argmin(np.abs(st['X'][:, NU // 2, 1] - y))) for y in (6.4, 5.2, 4.0)]
                u = .16 * ez((T - tu) / .30) + .84 * ez((T - tu - .42) / .42); s.free(); s.mu = .10
                for b in range(3, NU - 3, 2):
                    p = st['X'][0, b]; g = math.exp(-(p[0] / 1.3) ** 2); s.hold(0, b, (p[0] * (1 - .10 * u), p[1] + 1.0 * u, p[2] + (.62 * g + .1) * u), .8)
                    for r, d, up in zip(st['r'], (1.55, 2.2, 2.75), (.35, .5, .35)): p = st['X'][r, b]; s.hold(r, b, (p[0] * (1 - .06 * u), p[1] + d * u, p[2] + up * u * (1 - (b / (NU - 1) * 2 - 1) ** 2)), .5)
        done('turn', s.run(T1 - T0, lambda T: C.sleeper(breath(T)), each, 'cv_turn', pre=2.0, t0=T0), t)
    if 'long' in w:                                                         # one and a half times as long: it comes down in slow, heavy folds and it covers him however he lies
        t = time.time(); T0, T1 = q['falls'], q['long1']; s = C.Sim(1.5, drag=.9, air=2.6, g=22.); lowered(s, 4.0); done('long', s.run(T1 - T0, lambda T: C.sleeper(breath(T)), lambda s, T: between(s) if T > T0 + .85 else None, 'cv_long', t0=T0), t)
    if 'last' in w:                                                         # the same one again, he is on his back; it lands on the mark and tucks itself in
        t = time.time(); T0, T1 = q['last'], q['end'] + .1; s = C.Sim(1.5, drag=.9, air=2.6, g=22.); lowered(s, 4.2); st = {}
        def each(s, T):
            if T > T0 + .9: between(s)
            if T > q['tuck']:                                               # it tucks itself in: everything that hangs lower than the mattress goes under it
                u = ez((T - q['tuck']) / .75)
                if 'X' not in st: st['X'] = s.X.copy(); m = st['X'][:, NU // 2]; st['r'] = int(np.argmax((m[:, 1] < -.3) & (m[:, 2] < -.75)))
                r0 = st['r']; s.free()
                for r in range(r0, NV, 2):
                    for b in range(1, NU - 1, 2): p = st['X'][r, b]; w = min(1., max(0., u * 1.35 - .35 * (NV - 1 - r) / max(1, NV - 1 - r0))); x = max(-2.9, min(2.9, p[0])); s.hold(r, b, (p[0] * (1 - w) + x * w, p[1] * (1 - w) + (-.60 + min(3., (r - r0) * s.Lv[0])) * w - .35 * math.sin(math.pi * w), p[2] * (1 - w) - 1.13 * w), .7)
        done('last', s.run(T1 - T0, lambda T: C.sleeper(breath(T)), each, 'cv_last', t0=T0), t)
    if 'knit' in w:                                                         # the little shop knits it: row by row it goes up over him, all by itself. When the last row is done it lets go and the blanket falls over his feet
        t = time.time(); T0, T1 = q['knit0'], q['knit1'] + 1.2; s = C.Sim(1.0, drag=2.2, air=1., g=20., mu=.25); P, D = path(*NEEDLE[:2]); TE = q['knit1'] - 1.15; top = D[-1]; X0 = s.X[..., 0].copy()
        def out(T): x = (T - T0) / (TE - T0); x = min(1., max(0., x)); return s.L * (.10 + .90 * x)                           # how much is finished
        up = lambda d: (np.interp(d, D, P[:, 0]), np.interp(d, D, P[:, 1])); s.W[:] = 0; s.act[:] = 0
        def each(s, T):
            d = out(T); lv = s.Lv[0]; k = int(min(NV - 1, d / lv)); u = np.linspace(-1, 1, NU); need = np.stack([u * NEEDLE[2], np.full(NU, NEEDLE[0]), np.full(NU, NEEDLE[1])], 1); go = ez((T - TE) / .5)
            if go <= 0:
                new = (s.act[:, 0] == 0) & (np.arange(NV) <= k); s.X[new] = need[None]; s.V[new] = 0; s.act[:k + 1] = 1; s.act[k + 1:] = 0; s.W[:k] = 1; s.W[k:] = 0; s.X[k:] = need[None] + np.array((0, 0, -.02))
            else: s.W[:] = 1; s.act[:] = 1
            h = min(d, top); y, z = up(h); wd = 1.0 + (3.5 - 1.0) * ez(h / 5.2); s.free()
            for b in range(0, NU, 2): s.hold(0, b, (u[b] * wd, y + .0, max(.1, z - (.22 + .75 * ez(h / 6)) * u[b] ** 2 * (wd / 3.5) ** 2 * 1.6)), .8)
            if go > 0:                                                      # cast off: the last row opens, goes over his toes and hangs down
                for b in range(0, NU, 2):
                    if T < TE + .62: g = ez((T - TE) / .6); s.hold(NV - 1, b, (u[b] * (NEEDLE[2] + (3.6 - NEEDLE[2]) * g), NEEDLE[0] - .95 * math.sin(math.pi * .62 * g), NEEDLE[1] + .75 * math.sin(math.pi * g) - 1.3 * g ** 3), .7)
            s.mu = .25 if go <= 0 else .35
        done('knit', s.run(T1 - T0, lambda T: C.sleeper(breath(T)), each, 'cv_knit', t0=T0), t)
    if 'drain' in w:                                                        # full of holes; it leaves through the plug hole in his bed
        t = time.time(); T0, T1 = q['hole0'], q['hole1'] + .5; s = C.Sim(1.0, z=3.6, drag=2., mu=.3); m = np.hypot((np.arange(NV)[:, None] - (NV - 1)) * s.Lv[0], (np.arange(NU)[None] - NU // 2) * s.Lu); far = m.max(); a0, a1 = q['drain'] - .55, q['hole1'] - .05
        def each(s, T):
            s.drag = 5. if T < T0 - .6 else 2.
            if T < a0: between(s); return
            x = min(1., (T - a0) / (a1 - a0)); c = far * (.10 * ez(x * 5) + .90 * x ** 1.9); c = c if x < 1 else far + 1; g = m < c; s.W[g] = 0; s.V[g] = 0; ang = np.arctan2(np.arange(NU)[None] - NU // 2, (np.arange(NV)[:, None] - NV)) + T * 9.; dep = np.minimum(.6, (c - m) * .5); r = .30
            for k, v in enumerate((DRAIN[0] + r * np.cos(ang), DRAIN[1] + r * np.sin(ang), -.04 - dep)): s.X[..., k][g] = np.broadcast_to(v, m.shape)[g]
            dx, dy = s.X[..., 0] - DRAIN[0], s.X[..., 1] - DRAIN[1]; d = np.hypot(dx, dy) + .1; k = .9 * x * np.exp(-d / 2.2) * (~g); s.V[..., 0] += k * -dy / d * 1.3; s.V[..., 1] += k * dx / d * 1.3; s.mu = .12
        done('drain', s.run(T1 - T0, lambda T: C.sleeper(breath(T)), each, 'cv_drain', pre=2.0, t0=T0), t)
