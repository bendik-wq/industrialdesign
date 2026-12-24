"""chain: one chain reaction across many sizes, and the last domino is the real place. How-to: chain.md

    E = Eye(focus=(x, y), k=4.5, yaw=.87, at=(0, -.5))            # a camera for a row of things that grow: k = units on screen for one unit of the world, so a pull-back is k going down
    T = Train(h, d, x, w); t, th = T.run(t0, g)                    # true dominoes of any size (one degree of freedom, inelastic knocks, everybody leans on the next)
    draw(c, E, [Thing(...), ...])                                  # drawn slabs with a printed face, hidden lines removed
    W = Photo('wall.png', ...); W.paint(im, E, lean)               # a real wall, laid flat once, that stands, leans and falls in the same world

WORLD   x = the way the row falls (away from us, to the right), y = to the left of it, z = up. We see the side that gets hit, so every fall turns a page and shows what stands behind."""
import math, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../longform']
import motion as M
from motion import WH, GRN, RED, CARD, cl, ease, lerp, seg, out, into, mix
A = lambda *v: np.array(v[0] if len(v) == 1 else v, float)
# ================================================================ the camera
class Eye:
    """a camera with upright verticals (lens shift). focus = ground point it looks at, k = size there, yaw = how far the row runs away from us (0 = side view, pi/2 = straight away), dist = distance in frame units (small = strong perspective),
    eye = height of the lens above the ground in frame units, at = where the focus stands in the frame (room units)"""
    def __init__(s, focus=(0., 0.), k=1., yaw=.87, dist=15., eye=4., at=(0., 0.)):
        s.fo, s.k, s.yaw, s.dist, s.eye, s.at = A(*focus), float(k), float(yaw), float(dist), float(eye), A(*at); c_, s_ = math.cos(s.yaw), math.sin(s.yaw); s.r = A(c_, -s_); s.f = A(s_, c_)      # x -> (right, away), y -> (left, away)
    def cam(s, P):
        P = np.atleast_2d(np.asarray(P, float)); d = (P[:, :2] - s.fo) * s.k; return np.stack([d @ s.r, P[:, 2] * s.k - s.eye, s.dist + d @ s.f], 1)      # right, up from the lens, away
    def px(s, P):
        """world points -> frame pixels, distance"""
        q = s.cam(P); y = np.maximum(q[:, 2], .05); m = s.dist / y; return np.stack([M.W / 2 + (s.at[0] + q[:, 0] * m) * M.Z, M.H / 2 - (s.at[1] + s.eye + q[:, 1] * m) * M.Z], 1), y
    def mag(s, P): """how big one unit of the world is there, in units of the frame"""; return float((s.k * s.dist / np.maximum(s.cam(P)[:, 2], .05)).mean())
    def H(s, o, u, v):
        """homography of a flat surface: (a, b, 1) at o + a u + b v -> homogeneous frame pixels (third = distance)"""
        o, u, v = A(o), A(u), A(v); C = lambda d: A((d[:2] * s.k) @ s.r, d[2] * s.k, (d[:2] * s.k) @ s.f); q0 = s.cam(o)[0]; X = np.stack([C(u), C(v), q0], 1)
        cx, cy, f = M.W / 2 + s.at[0] * M.Z, M.H / 2 - (s.at[1] + s.eye) * M.Z, s.dist * M.Z; return np.array([[f, 0, cx], [0, -f, cy], [0, 0, 1.]]) @ X
def glide(t, *keys):
    """camera through key views (second, dict): sizes and distances move by the same factor every moment (a steady pull-back), places straight"""
    if t <= keys[0][0]: return Eye(**keys[0][1])
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t < b:
            u = ease((t - a) / (b - a)); o = {}
            for n in {**p, **q}:
                x, y = p.get(n, q.get(n)), q.get(n, p.get(n))
                if n in ('k', 'dist'): o[n] = x * (y / x) ** u
                elif n == 'focus':                                          # a pull-back leaves the small things slowly: the focus moves at the pace of the size
                    r = (q.get('k', 1.) / p.get('k', 1.)); g = u if abs(math.log(r)) < .05 else (1 - r ** -u) / (1 - r ** -1.); o[n] = tuple(A(x) + (A(y) - A(x)) * g)
                else: o[n] = tuple(lerp(A(x), A(y), u)) if np.ndim(x) else lerp(x, y, u)
            return Eye(**o)
    return Eye(**keys[-1][1])
# ================================================================ dominoes that are true at any size
class Train:
    """h, d, w = height, thickness, width of every stone, x = where its foot (the edge it turns about) stands. The front one falls, all the others lean on the next and follow it exactly (van Leeuwen, The domino effect): one unknown angle, no solver noise, no trembling"""
    def __init__(s, h, d, x, w=None): s.h, s.d, s.x = A(h), A(d), A(x); s.w = A(w) if w is not None else s.h * .6; s.m = s.h * s.d * s.w; s.I = s.m * (s.h ** 2 + s.d ** 2) / 3; s.n = len(s.h)
    def lean(s, n, q):
        """angles of stones 0..n when stone n stands at angle q"""
        o = np.zeros(n + 1); o[n] = q
        for i in range(n - 1, -1, -1): o[i] = o[i + 1] + math.asin(max(-1., min(1., ((s.x[i + 1] - s.x[i]) * math.cos(o[i + 1]) - s.d[i + 1]) / s.h[i])))
        return o
    def V(s, n, q, g): a = s.lean(n, q); return float((s.m[:n + 1] * g * (s.h[:n + 1] * np.cos(a) + s.d[:n + 1] * np.sin(a)) / 2).sum())
    def J(s, n, q): e = 1e-4; return (s.lean(n, q + e) - s.lean(n, q - e)) / (2 * e)
    def run(s, g=30., push=.05, start=0., loss=.10, wait=None, dt=1 / 960., T=12., end=None):
        """-> times, angles (frames x stones), hits [(second, stone that hit, strength 0..1)]. Stone 0 gets a push (radians a second). wait = {stone: seconds it teeters before it gives in}, end = angle at which the last one stops (None: flat on the ground)"""
        n = 0; q, w = start, push; tt, TH, hits = [], [], []; t = 0.; rest = np.zeros(s.n); done = False; hold = 0.
        while t < T:
            a = rest.copy(); a[:n + 1] = s.lean(n, q); tt.append(t); TH.append(a); t += dt
            if done or t < hold: continue
            j = s.J(n, q); I = float((s.I[:n + 1] * j ** 2).sum()); e = 1e-3; jp = s.J(n, q + e); dI = (float((s.I[:n + 1] * jp ** 2).sum()) - I) / e; F = -(s.V(n, q + e, g) - s.V(n, q - e, g)) / (2 * e); w += dt * (F - .5 * dI * w * w - loss * I * abs(w) * w) / I; q = max(q + dt * w, 0.)
            if n + 1 < s.n:
                stop = math.asin(max(-1., min(1., (s.x[n + 1] - s.x[n] - s.d[n + 1]) / s.h[n])))
                if q >= stop: v = w; w = max(w * I / (I + s.I[n + 1]), .02 * math.sqrt(g / s.h[n + 1])); hits.append((t, n, v)); n += 1; q = 0.; hold = t + (wait or {}).get(n, 0.)
            elif q >= (math.pi / 2 if end is None else end): q = math.pi / 2 if end is None else end; hits.append((t, n, w)); done = True
        return np.array(tt), np.array(TH), hits
def topple(t, h, g, th0=.10, end=math.pi / 2, bounce=.0):
    """one slab that falls by itself from a small angle th0: angle after t seconds (true pendulum, thin slab), rests at end"""
    k = (h, g, th0, end)
    if k not in _TP:
        q, w, dt, Q = th0, 0., 1 / 480., [th0]
        while q < end and len(Q) < 9600: w += dt * 1.5 * g / h * math.sin(q); q += dt * w; Q.append(min(q, end))
        _TP[k] = np.array(Q)
    Q = _TP[k]; i = max(0., t) * 480; return float(np.interp(i, np.arange(len(Q)), Q))
_TP = {}
def fall_time(h, g, th0=.10, end=math.pi / 2): topple(0, h, g, th0, end); return (len(_TP[h, g, th0, end]) - 1) / 480.
def rock(t, a0, h, g, keep=.62):
    """a heavy thing that was knocked but does not fall: it rocks from edge to edge, each swing smaller and quicker (Housner). + = away from us, - = toward us"""
    if t <= 0: return 0.
    a, s_, p = a0, 1, math.sqrt(1.5 * g / h)
    for _ in range(12):
        T = 2.2 * math.sqrt(2 * a / .16) * .5 / p + 1e-6
        if t < T: u = t / T; return s_ * a * 4 * u * (1 - u)
        t -= T; a *= keep; s_ = -s_
        if a < .0008: break
    return 0.
# ================================================================ things
def rr(w, h, r=0., n=6, z0=0.):
    """outline of a rounded rectangle, middle of the foot at (0, z0), counted from the lower left up and round"""
    if r <= 0: return A([(-w / 2, z0), (-w / 2, z0 + h), (w / 2, z0 + h), (w / 2, z0)])
    o = []
    for cx, cz, a in ((-w / 2 + r, z0 + r, 270), (-w / 2 + r, z0 + h - r, 180), (w / 2 - r, z0 + h - r, 90), (w / 2 - r, z0 + r, 0)):
        for i in range(n + 1): b = math.radians(a - 90 * i / n); o.append((cx + r * math.cos(b), cz + r * math.sin(b)))
    return A(o)
def arc(cx, cz, r, a0, a1, n=16, k=1.): a = np.radians(np.linspace(a0, a1, n)); return np.stack([cx + r * np.cos(a), cz + r * k * np.sin(a)], 1)
class Thing:
    """a flat thing that stands on its edge. shape = outline in (u right, v up) in the unit of its own height, size = its height in the world, th = thickness (share of the height), x, y = foot, face(P) = strokes on the side we see: [(points, weight, colour or None)] or (points, 'fill', colour)"""
    def __init__(s, name, shape, size, x=0., y=0., th=.14, face=(), sharp=True, seed=0): s.name, s.shape, s.size, s.x, s.y, s.th, s.face, s.sharp, s.seed = name, A(shape), float(size), x, y, th, face, sharp, seed
    def at(s, uv, lean=0., back=1., x=None, y=None, z=0., turn=0., spin=0., toward=False, sc=1.):
        """points (u, v) of the thing -> world. lean > 0 away from us about its far lower edge, < 0 toward us about the near one; back = 1 the side we see, 0 the far side; turn about the upright, spin flat like a wheel about its middle"""
        uv = np.atleast_2d(A(uv)); H = s.size * sc; u, v = uv[:, 0] * H, uv[:, 1] * H; d = s.th * H; a = np.broadcast_to(np.asarray(back, float), u.shape) * d; X0, Y0 = s.x if x is None else x, s.y if y is None else y
        if spin: m = H * .5; cs, sn = math.cos(spin), math.sin(spin); u, v = u * cs - (v - m) * sn, u * sn + (v - m) * cs + m
        if lean >= 0: X, Z = -a * math.cos(lean) + v * math.sin(lean), a * math.sin(lean) + v * math.cos(lean)
        else: b = d - a; X, Z = -d + b * math.cos(lean) + v * math.sin(lean), -b * math.sin(lean) + v * math.cos(lean)
        Y = -u
        if turn: cs, sn = math.cos(turn), math.sin(turn); X, Y = X * cs - Y * sn, X * sn + Y * cs
        return np.stack([X0 + X, Y0 + Y, Z + z], 1)
def hollow(col, a): return tuple(float(v) for v in A(CARD) + (A(col) - A(CARD)) * a)
def thing(c, E, s, col=WH, w=15., p=1., paper=CARD, a=1., tint=0., extra=(), **pose):
    """draw one thing: far edge, thickness, dark face, print. w = pen for something about 4 units tall on screen; small things get a finer pen. a = brightness"""
    near, _ = E.px(s.at(s.shape, back=1., **pose)); far, _ = E.px(s.at(s.shape, back=0., **pose)); hh = float(np.ptp(near[:, 1])) / M.Z; big = s.size * pose.get('sc', 1.) * E.mag(s.at((0, .5), **pose)); w = w * float(np.clip((big / 3.6) ** .55, .34, 1.35)); C = hollow(col, a) if a < 1 else col; n = len(near); ar = lambda q: sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))
    if near[:, 0].max() < -300 or near[:, 0].min() > M.W + 300 or near[:, 1].max() < -300 or near[:, 1].min() > M.H + 300: return
    sg = 1 if ar(near) > 0 else -1; paper = mix(paper, col, tint) if tint else paper; edges = []
    for i in range(n):
        j = (i + 1) % n; q = A([near[i], near[j], far[j], far[i]])
        if ar(q) * sg < 0: edges.append(i); c.fill(q, paper)                # this bit of the rim looks at us
    run = []
    for i in edges:
        if run and run[-1][-1] == i: run[-1].append((i + 1) % n)
        else: run.append([i, (i + 1) % n])
    if len(run) > 1 and run[0][0] == run[-1][-1]: run[0] = run.pop()[:-1] + run[0]
    if p > .5:
        for k, r in enumerate(run):
            c.pen(far[r], C, w * .8, cl(p * 2 - 1), s.seed + 40 + k)
            for e in ((r[0], r[-1]) if not s.sharp else r): c.pen(A([near[e], far[e]]), C, w * .8, cl(p * 2 - 1), s.seed + 50 + e)
    c.fill(near, paper, 1.); q = np.r_[near, near[:1]]
    if s.sharp and n <= 6:
        for i in range(n): d = (q[i + 1] - q[i]) / (np.hypot(*(q[i + 1] - q[i])) + 1e-6) * w * .4; c.pen([q[i] - d, q[i + 1] + d], C, w, cl(p * n - i), s.seed + i)
    else: c.pen(q, C, w, p, s.seed)
    F = s.face(pose.get('t', 0.)) if callable(s.face) else s.face
    for k, f in enumerate(list(F) + list(extra)):
        g = E.px(s.at(f[0], back=1.02, **{**pose}))[0]; co = f[2] if len(f) > 2 and f[2] is not None else col; co = hollow(co, a) if a < 1 else co
        if f[1] == 'fill': c.fill(g, co)
        else: c.pen(g, co, w * f[1], cl(p * 1.6 - .6) * (f[3] if len(f) > 3 else 1.), s.seed + 60 + k)
def lathe(c, E, prof, x, y, size, col=WH, w=15., rings=(), a=1., z=0., tip=0., seed=0, paper=CARD):
    """something turned (a bell): prof = [(radius, height)] in units of size; rings = rows of the profile whose near half is drawn. tip = how far it is knocked over (radians)"""
    n = 40; t = np.linspace(0, 2 * math.pi, n, endpoint=False); R = []; cs, sn = math.cos(tip), math.sin(tip); big = size * E.mag((x, y, size * .4)); w = w * float(np.clip((big / 3.6) ** .55, .34, 1.35)); C = hollow(col, a) if a < 1 else col
    for r, h in prof: X, Y, Zz = np.cos(t) * r * size, np.sin(t) * r * size, np.full(n, h * size); R.append(E.px(np.stack([x + X * cs + Zz * sn, y + Y, z + Zz * cs - X * sn + abs(sn) * prof[0][0] * size], 1))[0])
    mask = [];
    for q0, q1 in zip(R, R[1:]): mask.append(cv2.convexHull(np.float32(np.r_[q0, q1]))[:, 0])
    P = np.concatenate(mask); x0, y0 = np.floor(P.min(0) / 4) - 4; x1, y1 = np.ceil(P.max(0) / 4) + 4; im = np.zeros((int(y1 - y0), int(x1 - x0)), np.uint8)
    for h in mask: cv2.fillPoly(im, [np.int32(np.round((h / 4 - (x0, y0)) * 16))], 255, cv2.LINE_8, 4)
    k = max(cv2.findContours(im, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float); k = smooth_loop((k + (x0, y0)) * 4 + 2); c.fill(k, paper); c.pen(np.r_[k, k[:1]], C, w, 1, seed)
    for j, i in enumerate(rings): q = R[i]; lo = q[:, 1] >= q[:, 1].mean() - 1e-6; ix = np.nonzero(lo)[0]; b = np.nonzero(np.diff(ix) > 1)[0]; ix = np.r_[ix[b[0] + 1:], ix[:b[0] + 1]] if len(b) else ix; c.pen(q[ix], C, w * .8, 1, seed + 7 + j)
def smooth_loop(k, s=5): n = len(k); s = min(s, max(1, n // 12)); g = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); g /= g.sum(); q = np.concatenate([k[-3 * s:], k, k[:3 * s]]); return np.stack([np.convolve(q[:, i], g, 'valid') for i in (0, 1)], 1)[::max(1, n // 160)]
def flecks(c, E, P, age, size=1., col=WH, seed=0, n=3):
    """dust, but only this much: three short pen strokes that jump away from where something hit"""
    if not 0 <= age < .5: return
    g = np.random.default_rng(seed + 3); q = E.px(P)[0][0]; e = out(age / .5, 3); k = 1 - cl((age - .22) / .28)
    for i in range(n): a = math.radians(lerp(24, 156, (i + .5) / n) + g.uniform(-8, 8)); d = A(math.cos(a), -math.sin(a)); r0, r1 = (.22 + .55 * e) * size * M.Z, (.40 + .95 * e) * size * M.Z; c.pen([q + d * r0, q + d * r1], col, 13 * k, 1, seed + i)
# ================================================================ the real place as a stone of the same row
class Photo:
    """a real wall, laid flat (texture BGR + alpha, `ppm` pixels per world unit of `scale`), as one slab: foot at (x, y), size = its height in the world"""
    def __init__(s, tex, size, x=0., y=0., th=.05, door=None):
        s.tex = cv2.imread(tex, cv2.IMREAD_UNCHANGED) if isinstance(tex, str) else tex; s.h, s.w = s.tex.shape[:2]; s.size, s.x, s.y, s.th, s.door = float(size), x, y, th, door; s.mip = [s.tex]
        while min(s.mip[-1].shape[:2]) > 300: s.mip.append(cv2.resize(s.mip[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
        s.ar = s.w / s.h
    def frame(s, lean, x=None, y=None, z=0.):
        """foot (left end of the lower edge we see), direction to the right, direction up. lean > 0 toward us"""
        a = -lean; X, Y = s.x if x is None else x, s.y if y is None else y; up = A(math.sin(a), 0, math.cos(a)); rt = A(0, -1., 0); return A(X, Y, z) - rt * (s.size * s.ar / 2), rt, up
    def pt(s, uv, lean=0., back=0., **k):
        """(u 0..1 from the left, v 0..1 from the foot) -> world; back = into the thickness (share of the height)"""
        o, rt, up = s.frame(lean, **k); uv = np.atleast_2d(A(uv)); nr = np.cross(rt, up); nr = nr if nr[0] > 0 else -nr; return o + uv[:, :1] * rt * s.size * s.ar + uv[:, 1:2] * up * s.size + np.asarray(back, float).reshape(-1, 1) * nr * s.size
    def warp(s, E, lean, size, K, near=.35, **k):
        """-> picture and alpha of the wall seen by E (nothing behind the lens)"""
        o, rt, up = s.frame(lean, **k); H = np.diag([K, K, 1.]) @ E.H(o, rt, up); g = E.mag(s.pt((.5, .6), lean, **k)) * s.size * M.Z * K; j = int(np.clip(math.floor(math.log2(max(1., s.h / max(1., g))) + .25), 0, len(s.mip) - 1)); t = s.mip[j]; th, tw = t.shape[:2]
        X = H @ np.array([[s.size * s.ar / tw, 0, 0], [0, -s.size / th, s.size], [0, 0, 1.]]); im = cv2.warpPerspective(t, X, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32); Hi = np.linalg.inv(X); w = Hi[2, 0] * xx + Hi[2, 1] * yy + Hi[2, 2]; w = np.where(np.abs(w) < 1e-9, 1e-9, w); z = X[2, 0] * (Hi[0, 0] * xx + Hi[0, 1] * yy + Hi[0, 2]) / w + X[2, 1] * (Hi[1, 0] * xx + Hi[1, 1] * yy + Hi[1, 2]) / w + X[2, 2]; al = im[..., 3].astype(np.float32) / 255 * np.clip((z - near) / (near * .6), 0, 1); return im[..., :3], al
# ================================================================ ready things (all standing on their edge)
def envelope(size, x=0., y=0., **k): return Thing('envelope', rr(1.5, 1., .05), size, x, y, .10, [([(-.70, .93), (0, .40), (.70, .93)], .95), ([(-.70, .07), (-.22, .55)], .7), ([(.70, .07), (.22, .55)], .7)], False, **k)
_HS = [(-.17, .13), (-.20, .06), (-.12, -.01), (-.055, .035), (.035, -.055), (-.01, -.12), (.06, -.20), (.13, -.17), (.155, -.10), (.09, .03), (.03, .09), (-.10, .155), (-.17, .13)]
def handset(cx, cz, k=1., turn=0.): p = A(_HS) * k; cs, sn = math.cos(turn), math.sin(turn); return p @ A([(cs, sn), (-sn, cs)]) + (cx, cz)
def phone(size, x=0., y=0., col=None, **k):
    b = .5; return Thing('phone', rr(b, 1., .075), size, x, y, .09, [(np.r_[rr(b * .86, .90, .05, z0=.05), rr(b * .86, .90, .05, z0=.05)[:1]], .6), ([(-.06, .905), (.06, .905)], .8), (handset(0, .40, .95), 'fill', col or WH)], False, **k)
def note(size, x=0., y=0., **k):
    """a message: a bubble that stands on its tail"""
    o = rr(1.30, .84, .16, 7, .16); i = len(o) - 4; tail = A([(-.18, .16), (-.36, 0.), (-.46, .16)]); q = np.r_[o[3:], o[:3]]; j = int(np.argmin(np.hypot(q[:, 0] - .49, q[:, 1] - .16))); return Thing('note', np.r_[q[:j + 1], tail, q[j + 1:]], size, x, y, .12, (), False, **k)
def tile(size, x=0., y=0., pips=((1, 1)), **k):
    """a domino, with its dots"""
    D = {0: (), 1: ((0, 0),), 2: ((-.11, .11), (.11, -.11)), 3: ((-.12, .12), (0, 0), (.12, -.12))}; F = [([(-.17, .5), (.17, .5)], .8)]
    for m, n in ((.75, pips[0]), (.25, pips[1])): F += [(arc(px, m + pz, .043, 0, 360, 13), 'fill', WH) for px, pz in D[n]]
    return Thing('tile', rr(.5, 1., .035), size, x, y, .2, F, True, **k)
def month(size, x=0., y=0., crossed=0, **k):
    """a page of a wall calendar. crossed = how many days are over (float)"""
    b = .86; F = [([(-b / 2, .76), (b / 2, .76)], .9)] + [(arc(u, .955, .05, -60, 240, 12, 1.5), .8) for u in (-.22, .22)] + [([(-b / 2 + .06, v), (b / 2 - .06, v)], .5) for v in (.585, .41, .235)] + [([(u, .08), (u, .72)], .5) for u in (-.205, -.0, .205)]
    return Thing('month', rr(b, .92, .02), size, x, y, .10, F, True, **k)
def bell(c, E, x, y, size, press=0., w=15., tip=0., a=1., jx=0., seed=5, z=0.):
    """the bell on a front desk. size = its height, press 0..1 = button down"""
    p = [(.62, 0.), (.64, .05), (.60, .11), (.50, .12)]; q = [(.47, .12), (.47, .20), (.44, .38), (.35, .56), (.20, .69), (.07, .735)]; b = [(.055, .74), (.055, .84 - .07 * press), (.12, .86 - .07 * press), (.12, .95 - .07 * press), (.05, 1. - .07 * press)]; lathe(c, E, p, x + jx, y, size, w=w, rings=(2,), a=a, tip=tip, seed=seed, z=z); lathe(c, E, b, x + jx, y, size, w=w, a=a, tip=tip, seed=seed + 20, z=z); lathe(c, E, q, x + jx, y, size, w=w, a=a, tip=tip, seed=seed + 10, z=z)
# ================================================================ a hand from a few joints, flat to the lens, every finger its own outline
def curve2(P, n=26):
    """smooth line through the joints"""
    P = A(P); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(len(P) - 1): a, b, c_, d = Q[i:i + 4]; u = np.linspace(0, 1, 14, endpoint=i == len(P) - 2)[:, None]; o.append(.5 * (2 * b + (c_ - a) * u + (2 * a - 5 * b + 4 * c_ - d) * u * u + (3 * b - a - 3 * c_ + d) * u ** 3))
    o = np.concatenate(o); L = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, o[:, k]) for k in range(2)], 1)
def sausage(P, r, n=26):
    """outline of a finger: up one side, round the tip, back down (open at the root). r = radius at every joint"""
    q = curve2(P, n); L = np.r_[0, np.cumsum(np.hypot(*np.diff(A(P), axis=0).T))]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; rr_ = np.interp(l / l[-1], L / L[-1], A(r)); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; nn = np.stack([-t[:, 1], t[:, 0]], 1); a = np.arctan2(nn[-1, 1], nn[-1, 0]); b = a - np.linspace(0, pi_, 11)[1:-1]; tipc = q[-1] + rr_[-1] * np.stack([np.cos(b), np.sin(b)], 1); return np.concatenate([q + nn * rr_[:, None], tipc, (q - nn * rr_[:, None])[::-1]]), q, t, nn, rr_
pi_ = math.pi
def finger(c, F2, P, r, w=15., col=WH, nail=0, seed=0, paper=CARD, open_=2):
    """one finger; F2 = (x, z) of the hand -> frame pixels; nail = 1 / -1 on this side of the tip"""
    o, q, t, nn, rr_ = sausage(P, r); k = F2(o); c.fill(k, paper); c.pen(k[open_:len(k) - open_], col, w, 1, seed)
    if nail:
        m = q[-1] + nn[-1] * nail * rr_[-1] * .30; a, b = t[-1], nn[-1] * nail; u = np.linspace(-1.9, 1.9, 13); R0 = rr_[-1]; c.pen(F2(m + a * (np.cos(u) * R0 * .72)[:, None] * .9 + b * (np.sin(u) * R0 * .50)[:, None]), col, w * .7, 1, seed + 1)
