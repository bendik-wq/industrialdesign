"""inflate: rubber with real air in it, drawn with one pen. Closed skins under pressure that blow up, push each other flat, press against real walls, get dented, squeak along, and let the air out again.
    import inflate as I
    a = I.Air(g=12); ring = a.skin('ring', I.oval(0, 1, 1.2, .4), ties=6); a.wall((1, 0), -5)       # bake: longform/sims/inflate_*.py
    a.run(6., each, 'if_ring')                       each(a, t) runs once a frame: a.air(ring, 1.8), a.pull(point, target), a.kick(...)
    k = I.take('if_ring'); q = k.at(t)               # draw: q['ring'] -> (n, 2) points, k.press('ring', t) -> how hard each point is pushed
See inflate.md. Position based dynamics with small steps (one pass, many steps): stable, no tuning per scene, about a second of one core per second of film for a man in nine skins."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform',) if p not in sys.path]
import numpy as np
LF = os.environ.get('LF', '.'); F = (lambda a, b: int(a) / int(b))(*os.environ.get('FPS', '24000/1001').split('/')); pi = math.pi
try: from numba import njit
except ImportError: njit = lambda *a, **k: (lambda f: f)
# ---------------------------------------------------------------- the solver
@njit(cache=True, fastmath=True)
def _near(X, a, b, px, py):
    """inside the closed skin a..b? and the nearest place on it -> (inside, edge, along, distance, qx, qy)"""
    ins = False; best = 1e18; e = a; al = 0.; bx = by = 0.; j = b - 1
    for i in range(a, b):
        x0, y0, x1, y1 = X[j, 0], X[j, 1], X[i, 0], X[i, 1]
        if (y0 > py) != (y1 > py) and px < (x1 - x0) * (py - y0) / (y1 - y0) + x0: ins = not ins
        dx, dy = x1 - x0, y1 - y0; l = dx * dx + dy * dy; u = ((px - x0) * dx + (py - y0) * dy) / l if l > 1e-12 else 0.; u = min(1., max(0., u)); qx, qy = x0 + u * dx, y0 + u * dy; d = (px - qx) ** 2 + (py - qy) ** 2
        if d < best: best = d; e = j; al = u; bx, by = qx, qy
        j = i
    return ins, e, al, math.sqrt(best), bx, by
@njit(cache=True, fastmath=True)
def _again(X, a, b, e0, px, py):
    """the same question a moment later: only the edges next to the last answer"""
    n = b - a; best = 1e18; e = e0; al = 0.; bx = by = 0.; ins = False
    for o in range(-3, 4):
        j = a + (e0 - a + o + n) % n; i = j + 1 if j + 1 < b else a; x0, y0, x1, y1 = X[j, 0], X[j, 1], X[i, 0], X[i, 1]; dx, dy = x1 - x0, y1 - y0; l = dx * dx + dy * dy; u = ((px - x0) * dx + (py - y0) * dy) / l if l > 1e-12 else 0.; u = min(1., max(0., u)); qx, qy = x0 + u * dx, y0 + u * dy; d = (px - qx) ** 2 + (py - qy) ** 2
        if d < best: best = d; e = j; al = u; bx, by = qx, qy; ins = (px - qx) * dy - (py - qy) * dx < 0
    return ins, e, al, math.sqrt(best), bx, by
@njit(cache=True, fastmath=True)
def _step(X, V, W, R, G, la, lb, At, Ac, Er, Ec, Lp, Bk, Dm, Sm, Q0, tie, tl, tc, tm, co, cc, gt, gc, pi_, pt, pc, wl, hit, press, h, S, mu, nxt, drag):
    n = len(X); P = X.copy(); K = len(la); Ca = np.full((n, K), -1, np.int32); bb = np.zeros((K, 4)); lim = 26. * h
    for s in range(S):
        for i in range(n):
            P[i, 0], P[i, 1] = X[i, 0], X[i, 1]
            if W[i] > 0: k = max(0., 1 - drag * h); V[i, 0] = (V[i, 0] + G[i, 0] * h) * k; V[i, 1] = (V[i, 1] + G[i, 1] * h) * k; X[i, 0] += min(lim, max(-lim, V[i, 0] * h)); X[i, 1] += min(lim, max(-lim, V[i, 1] * h))
        # the skin: elastic edges, no sharp creases, a given amount of air
        for k in range(K):
            a, b = la[k], lb[k]
            if Ec[k] >= 0:
                for i in range(a, b):
                    j = nxt[i]
                    if j < 0: continue
                    dx, dy = X[j, 0] - X[i, 0], X[j, 1] - X[i, 1]; l = math.sqrt(dx * dx + dy * dy) + 1e-9; w = W[i] + W[j]
                    if w <= 0: continue
                    c = (l - Er[i]) / (w + Ec[k] / (h * h)) / l; c = c * Lp[k] if c < 0 else c; X[i, 0] += W[i] * c * dx; X[i, 1] += W[i] * c * dy; X[j, 0] -= W[j] * c * dx; X[j, 1] -= W[j] * c * dy
            if Bk[k] > 0:
                for i in range(a, b):
                    j = nxt[i]
                    if j < 0: continue
                    m = nxt[j]
                    if m < 0: continue
                    cx, cy = .5 * (X[i, 0] + X[m, 0]) - X[j, 0], .5 * (X[i, 1] + X[m, 1]) - X[j, 1]; w = .25 * W[i] + W[j] + .25 * W[m]
                    if w <= 0: continue
                    q = Bk[k] / w; X[j, 0] += q * W[j] * cx; X[j, 1] += q * W[j] * cy; X[i, 0] -= .5 * q * W[i] * cx; X[i, 1] -= .5 * q * W[i] * cy; X[m, 0] -= .5 * q * W[m] * cx; X[m, 1] -= .5 * q * W[m] * cy
            if At[k] > 0:
                A = 0.; g2 = 0.
                for i in range(a, b): j = i + 1 if i + 1 < b else a; m = i - 1 if i > a else b - 1; A += X[i, 0] * X[j, 1] - X[j, 0] * X[i, 1]; gx, gy = .5 * (X[j, 1] - X[m, 1]), .5 * (X[m, 0] - X[j, 0]); g2 += W[i] * (gx * gx + gy * gy)
                c = (At[k] - .5 * A) / (g2 + Ac[k] / (h * h) + 1e-9); D0 = np.zeros((b - a, 2))
                for i in range(a, b): j = i + 1 if i + 1 < b else a; m = i - 1 if i > a else b - 1; D0[i - a, 0] = W[i] * c * .5 * (X[j, 1] - X[m, 1]); D0[i - a, 1] = W[i] * c * .5 * (X[m, 0] - X[j, 0])
                for i in range(a, b): X[i, 0] += D0[i - a, 0]; X[i, 1] += D0[i - a, 1]
            if Sm[k] > 0:                                                     # keeps its shape (a head, a helmet, a letter): pulled towards its own form, turned the way it lies
                mx = my = ox = oy = 0.; q = b - a
                for i in range(a, b): mx += X[i, 0]; my += X[i, 1]; ox += Q0[i, 0]; oy += Q0[i, 1]
                mx /= q; my /= q; ox /= q; oy /= q; c0 = s0 = 0.
                for i in range(a, b): ux, uy = Q0[i, 0] - ox, Q0[i, 1] - oy; vx, vy = X[i, 0] - mx, X[i, 1] - my; c0 += ux * vx + uy * vy; s0 += ux * vy - uy * vx
                l = math.sqrt(c0 * c0 + s0 * s0) + 1e-12; c0 /= l; s0 /= l
                for i in range(a, b):
                    if W[i] > 0: ux, uy = Q0[i, 0] - ox, Q0[i, 1] - oy; X[i, 0] += Sm[k] * (mx + c0 * ux - s0 * uy - X[i, 0]); X[i, 1] += Sm[k] * (my + s0 * ux + c0 * uy - X[i, 1])
        for k in range(len(tie)):                                             # ties: 0 = a rod, 1 = a strap (only pulls), 2 = a prop (only pushes)
            i, j = tie[k, 0], tie[k, 1]; dx, dy = X[j, 0] - X[i, 0], X[j, 1] - X[i, 1]; l = math.sqrt(dx * dx + dy * dy) + 1e-9; C = l - tl[k]
            if (tm[k] == 1 and C <= 0) or (tm[k] == 2 and C >= 0) or tc[k] < 0: continue
            w = W[i] + W[j]
            if w <= 0: continue
            c = C / (w + tc[k] / (h * h)) / l; X[i, 0] += W[i] * c * dx; X[i, 1] += W[i] * c * dy; X[j, 0] -= W[j] * c * dx; X[j, 1] -= W[j] * c * dy
        for k in range(len(co)):                                              # a skin worn round a limb: its middle stays at that point of the bone
            i, m = co[k, 0], co[k, 1]
            if cc[k] < 0: continue
            a, b = la[m], lb[m]; q = b - a; cx = cy = ww = 0.
            for j in range(a, b): cx += X[j, 0]; cy += X[j, 1]; ww += W[j]
            cx = cx / q - X[i, 0]; cy = cy / q - X[i, 1]; ww /= q; c = 1. / (ww + W[i] + cc[k] / (h * h)); X[i, 0] += W[i] * c * cx; X[i, 1] += W[i] * c * cy
            for j in range(a, b): X[j, 0] -= W[j] * c * cx; X[j, 1] -= W[j] * c * cy
        for k in range(K):                                                    # the director's hand: the middle of a whole body drawn towards a place, its shape left to the air
            if gc[k] < 0: continue
            a, b = la[k], lb[k]; q = b - a; cx = cy = ww = 0.
            for j in range(a, b): cx += X[j, 0]; cy += X[j, 1]; ww += W[j]
            ww /= q * q; c = 1. / (ww + gc[k] / (h * h)) / q; cx = (gt[k, 0] - cx / q) * c; cy = (gt[k, 1] - cy / q) * c
            for j in range(a, b): X[j, 0] += W[j] * cx; X[j, 1] += W[j] * cy
        for k in range(len(pi_)):
            i = pi_[k]
            if pc[k] < 0 or W[i] <= 0: continue
            c = W[i] / (W[i] + pc[k] / (h * h)); X[i, 0] += c * (pt[k, 0] - X[i, 0]); X[i, 1] += c * (pt[k, 1] - X[i, 1])
        # contact between bodies: who is inside whom is put on the surface, both give way, the surface grips
        for k in range(K):
            a, b = la[k], lb[k]; bb[k, 0] = bb[k, 1] = 1e9; bb[k, 2] = bb[k, 3] = -1e9
            for i in range(a, b): r = R[i]; bb[k, 0] = min(bb[k, 0], X[i, 0] - r); bb[k, 1] = min(bb[k, 1], X[i, 1] - r); bb[k, 2] = max(bb[k, 2], X[i, 0] + r); bb[k, 3] = max(bb[k, 3], X[i, 1] + r)
        for k in range(K):
            for m in range(K):
                if hit[k, m] == 0 or bb[k, 0] > bb[m, 2] or bb[m, 0] > bb[k, 2] or bb[k, 1] > bb[m, 3] or bb[m, 1] > bb[k, 3]: continue
                a, b = la[m], lb[m]                                           # points of k against the closed skin m
                for i in range(la[k], lb[k]):
                    r = R[i]; x, y = X[i, 0], X[i, 1]
                    if x < bb[m, 0] - r or x > bb[m, 2] + r or y < bb[m, 1] - r or y > bb[m, 3] + r: Ca[i, m] = -1; continue
                    ins, e, u, d, qx, qy = _near(X, a, b, x, y) if s % 6 == 0 or Ca[i, m] < 0 else _again(X, a, b, Ca[i, m], x, y); Ca[i, m] = e
                    if not ins and d >= r: continue
                    f = e + 1 if e + 1 < b else a; ex, ey = X[f, 0] - X[e, 0], X[f, 1] - X[e, 1]; l = math.sqrt(ex * ex + ey * ey) + 1e-9; nx, ny = ey / l, -ex / l; dep = d + r if ins else r - d      # outward side of an edge that runs anticlockwise
                    if dep <= 0: continue
                    dep = min(dep, (7. if W[i] > 0 and W[e] > 0 else 400.) * h)     # deep overlaps are pressed apart gently, never shot apart; solid things (moved by hand) are not argued with
                    w0, w1 = W[e] * (1 - u) * (1 - u), W[f] * u * u; w = W[i] + w0 + w1
                    if w <= 0: continue
                    c = dep / w; tx, ty = (x - P[i, 0]) - ((1 - u) * (X[e, 0] - P[e, 0]) + u * (X[f, 0] - P[f, 0])), (y - P[i, 1]) - ((1 - u) * (X[e, 1] - P[e, 1]) + u * (X[f, 1] - P[f, 1])); tn = tx * nx + ty * ny; tx -= tn * nx; ty -= tn * ny; tt = math.sqrt(tx * tx + ty * ty) + 1e-12; g = min(tt, mu * dep) / tt / w; gx, gy = nx * c - tx * g, ny * c - ty * g
                    X[i, 0] += W[i] * gx; X[i, 1] += W[i] * gy; X[e, 0] -= W[e] * (1 - u) * gx; X[e, 1] -= W[e] * (1 - u) * gy; X[f, 0] -= W[f] * u * gx; X[f, 1] -= W[f] * u * gy; press[i] += dep; press[e] += dep * (1 - u); press[f] += dep * u
        for i in range(n):                                                    # the real place: flat walls n.x >= d with grip
            if W[i] <= 0: continue
            for k in range(len(wl)):
                if wl[k, 5] == 0: continue
                d = X[i, 0] * wl[k, 0] + X[i, 1] * wl[k, 1] - wl[k, 2] - R[i]
                if d < 0 and d > -wl[k, 4]:
                    X[i, 0] -= d * wl[k, 0]; X[i, 1] -= d * wl[k, 1]; tx, ty = X[i, 0] - P[i, 0], X[i, 1] - P[i, 1]; tn = tx * wl[k, 0] + ty * wl[k, 1]; tx -= tn * wl[k, 0]; ty -= tn * wl[k, 1]; tt = math.sqrt(tx * tx + ty * ty) + 1e-12; g = min(tt, -wl[k, 3] * d) / tt; X[i, 0] -= tx * g; X[i, 1] -= ty * g; press[i] -= d
        for i in range(n): V[i, 0] = (X[i, 0] - P[i, 0]) / h; V[i, 1] = (X[i, 1] - P[i, 1]) / h
        for k in range(K):                                                    # rubber is lazy: neighbours calm each other, the whole body keeps its swing
            if Dm[k] <= 0: continue
            a, b = la[k], lb[k]; q = min(.5, Dm[k] * h)
            for i in range(a, b):
                j = nxt[i]
                if j < 0 or W[i] <= 0 or W[j] <= 0: continue
                dx, dy = (V[j, 0] - V[i, 0]) * q, (V[j, 1] - V[i, 1]) * q; V[i, 0] += dx; V[i, 1] += dy; V[j, 0] -= dx; V[j, 1] -= dy
@njit(cache=True)
def _crossed(P):
    """does this closed line cross itself?"""
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1: continue
            c, d = P[j], P[(j + 1) % n]; u = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); v = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
            if u * v >= 0: continue
            u = (d[0] - c[0]) * (a[1] - c[1]) - (d[1] - c[1]) * (a[0] - c[0]); v = (d[0] - c[0]) * (b[1] - c[1]) - (d[1] - c[1]) * (b[0] - c[0])
            if u * v < 0: return True
    return False
def untwist(P):
    """a skin that begins to cross itself is laid out again as its own outer outline, every point next to where it was"""
    from cv2 import fillPoly, findContours, RETR_EXTERNAL, CHAIN_APPROX_NONE
    lo = P.min(0); k = 400. / max(np.ptp(P, 0).max(), 1e-3); m = np.zeros((440, 440), np.uint8); q = np.int32(np.round((P - lo) * k)) + 16
    for w in (P, ): fillPoly(m, [q], 1)
    m = np.maximum(m, 0); import cv2; cv2.polylines(m, [q], True, 1, 3); c = max(findContours(m, RETR_EXTERNAL, CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float); c = (c - 16) / k + lo; c = c if area(c) > 0 else c[::-1]; Q = even(c, len(P)); f = [float(((np.roll(Q, o, 0) - P) ** 2).sum()) for o in range(len(P))]; Q = np.roll(Q, int(np.argmin(f)), 0); return .25 * np.roll(Q, 1, 0) + .5 * Q + .25 * np.roll(Q, -1, 0)
class Air:
    def __init__(s, g=12., sub=30, mu=.5, drag=.25): s.g, s.sub, s.mu, s.drag = g, sub, mu, drag; s.B, s.T, s.Pn, s.Wl, s.Co = {}, [], {}, [], []; s.X = np.zeros((0, 2)); s.m = np.zeros(0); s.R = np.zeros(0); s.no = set(); s.t = 0.; s.only = None
    def _add(s, name, P, mass, r, closed, **k):
        P = np.array(P, float); a = len(s.X); n = len(P); s.X = np.r_[s.X, P]; s.m = np.r_[s.m, np.full(n, mass / n)]; s.R = np.r_[s.R, np.full(n, float(r))]; j = np.arange(a, a + n); nx = np.r_[j[1:], a if closed else -1]; L = np.hypot(*(P[(np.arange(n) + 1) % n] - P).T); b = dict(a=a, b=a + n, name=name, closed=closed, nxt=nx, L=L, rest=P.copy(), area0=area(P) if closed else 0., soft=2e-4, limp=1., give=2e-3, bend=.02, calm=6., keep=0., grow=1., air=1., g=1., k=len(s.B)); b.update(k); s.B[name] = b; return b
    def skin(s, name, P, mass=1., r=0., **k):
        """a closed rubber skin (points anticlockwise). soft = how far the skin stretches, give = how far the air gives, limp = how much it resists being pushed together (1 like cloth, it wrinkles; .05 like a balloon, it stays round while it grows), bend 0..1 = no sharp creases, keep 0..1 = keeps its own form"""
        P = np.array(P, float); P = P if area(P) > 0 else P[::-1]; return s._add(name, P, mass, r, True, **k)
    def cord(s, name, P, r=.1, mass=.3, **k): """an open chain with thickness r: an arm, a leg, a strap"""; return s._add(name, P, mass, r, False, **{'soft': 1e-6, 'bend': .1, **k})
    def pt(s, name, i): b = s.B[name]; return b['a'] + (i % (b['b'] - b['a']))
    def tie(s, i, j, L=None, c=0., kind=0): """0 rod, 1 strap (only pulls), 2 prop (only pushes). returns its number: a.T[n][2] = new length"""; s.T.append([i, j, float(np.hypot(*(s.X[i] - s.X[j]))) if L is None else L, c, kind]); return len(s.T) - 1
    def baffles(s, name, pairs, c=1e-5, k=1.):
        """threads from one side to the other, like in an air bed: they hold it flat and make the bulges between them"""
        b = s.B[name]; b.setdefault('baf', []); o = []
        b.setdefault('seams', []).extend([(int(i), int(j)) for i, j in pairs])
        for i, j in pairs: q = s.tie(b['a'] + i, b['a'] + j, None, c, 1); s.T[q][2] *= k; b['baf'].append((q, s.T[q][2])); o.append(q)
        return o
    def blow(s, name, size, full=1.):
        """size = how far the skin has grown (1 = as built), full = how full of air: 1 a taut circle, .6 limp, above 1 the rubber stretches"""
        b = s.B[name]; b['grow'] = size; b['air'] = full * (b['L'].sum() * size) ** 2 / (4 * pi) / b['area0']
    def wear(s, name, i, c=1e-6): """the skin is worn round point i (a bone): its middle stays there, it blows up evenly round it and can still be pressed flat. returns its number: a.Co[n][2] = looseness, below 0 = off"""; s.Co.append([i, s.B[name]['k'], c]); return len(s.Co) - 1
    def guide(s, name, to=None, c=1e-3): """draws the middle of a whole body towards a place and leaves its shape to the air (c = how loosely: a body of mass m answers with sqrt(1 / (c m)) radians a second)"""; s.B[name]['to'] = (0., 0., -1.) if to is None else (float(to[0]), float(to[1]), c)
    def pull(s, i, to, c=1e-4): """hold a point near a place; c = how loosely (0 nails it), None lets go"""; s.Pn[i] = (float(to[0]), float(to[1]), -1. if c is None else c)
    def wall(s, n, d, mu=.6, deep=1.5): """a real flat thing: everything stays on the side where n.x >= d"""; n = np.array(n, float); n = n / np.hypot(*n); s.Wl.append([n[0], n[1], float(d), mu, deep, 1.]); return len(s.Wl) - 1
    def apart(s, *names): """these never touch each other"""; [s.no.add(frozenset((a, b))) for a in names for b in names if a != b]
    def through(s, a, b): s.no.add(frozenset((a, b)))
    def solid(s, name, P): """moves a body by hand: nothing pushes it, it pushes everything"""; b = s.B[name]; i = slice(b['a'], b['b']); s.free[i] = False; s.X[i] = P; s.V[i] = 0.
    def kick(s, name, v, spin=0.):
        b = s.B[name]; i = slice(b['a'], b['b']); q = s.X[i] - s.X[i].mean(0); s.V[i] += np.array(v, float) + spin * np.c_[-q[:, 1], q[:, 0]]
    def start(s):
        n = len(s.X); s.V = np.zeros((n, 2)); s.press = np.zeros(n); s.rec = []; s.prs = []; N = list(s.B); K = len(N); s.hit = np.array([[0 if a == b or frozenset((a, b)) in s.no or not s.B[b]['closed'] else 1 for b in N] for a in N], np.int64); s.nxt = np.concatenate([s.B[b]['nxt'] for b in N]).astype(np.int64); s.Q0 = np.concatenate([s.B[b]['rest'] for b in N]); s.W = 1 / s.m; s.free = np.ones(n, bool)
    def frame(s, dt=None):
        B = list(s.B.values()); q = lambda k: np.array([float(b[k]) for b in B]); er = np.concatenate([b['L'] * b['grow'] for b in B]); At = np.array([b['area0'] * b['air'] if b['closed'] else 0. for b in B]); G = np.zeros((len(s.X), 2))
        for b in B: G[b['a']:b['b'], 1] = -s.g * b['g']; f = b.get('push'); f is not None and G.__setitem__((slice(b['a'], b['b'])), G[b['a']:b['b']] + f)
        for b in B:                                                          # threads and form grow with the skin
            for i, L in b.get('baf', ()): s.T[i][2] = L * b.get('thick', b['grow'])
        T = s.T or [[0, 0, 0., -1., 0]]; tie = np.array([t[:2] for t in T], np.int64); tl, tc, tm = (np.array([float(t[k]) for t in T]) for k in (2, 3, 4)); P = s.Pn or {0: (0., 0., -1.)}; pi_ = np.array(list(P), np.int64); pv = np.array(list(P.values()), float); wl = np.array(s.Wl or [[0, 1, -1e6, 0, 0, 0]], float); s.press[:] = 0; h = (dt or 1 / F) / s.sub
        _step(s.X, s.V, s.W * s.free, s.R, G, np.array([b['a'] for b in B]), np.array([b['b'] for b in B]), At, q('give'), er, q('soft'), q('limp'), q('bend'), q('calm'), q('keep'), s.Q0 * np.concatenate([np.full(b['b'] - b['a'], float(b.get('size', b['grow']))) for b in B])[:, None], tie, tl, tc, tm, np.array([q[:2] for q in s.Co] or [[0, 0]], np.int64), np.array([float(q[2]) for q in s.Co] or [-1.]), np.array([b.get('to', (0., 0., -1.))[:2] for b in B], float), np.array([float(b.get('to', (0., 0., -1.))[2]) for b in B]), pi_, pv[:, :2], pv[:, 2], wl, s.hit, s.press, h, s.sub, s.mu, s.nxt, s.drag); s.t += dt or 1 / F
        for b in B:
            if b.get('neat') and _crossed(s.X[b['a']:b['b']]): i = slice(b['a'], b['b']); s.X[i] = untwist(s.X[i]); s.V[i] = s.V[i].mean(0)
    def run(s, T, each=None, save=None, pre=0., extra=None, rate=1):
        """T seconds of film. pre = seconds that run before the first kept frame (t is negative there). rate = how often each() is asked inside one frame (3 when solid things are moved by hand)"""
        s.start(); n0 = round(pre * F); n = round(T * F) + 1; ex = []
        for i in range(-n0, n):
            t = i / F
            if each and rate == 1: each(s, t)
            if i >= 0: s.rec.append(s.X.copy()); s.prs.append(s.press.copy() / s.sub); extra and ex.append(extra(s, t))
            if rate == 1: s.frame(); continue
            sub = s.sub; s.sub = max(4, sub // rate)
            for j in range(rate): each(s, t + j / rate / F); s.frame(1 / F / rate)
            s.sub = sub
        s.rec = np.array(s.rec, np.float32); s.prs = np.array(s.prs, np.float32)
        if save:
            os.makedirs(LF + '/sims', exist_ok=True); e = {k: np.array([x[k] for x in ex], np.float32) for k in (ex[0] if ex else {})}; np.savez_compressed(f'{LF}/sims/{save}.npz', X=s.rec, P=s.prs, names=json.dumps({k: (b['a'], b['b'], b['closed'], b.get('seams', [])) for k, b in s.B.items()}), **{'e_' + k: v for k, v in e.items()})
        return s
def area(P): P = np.asarray(P); return .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
def oval(x, z, a, b, n=40, p=2., t0=-90.):
    """anticlockwise from its lowest point; p > 2 makes it squarer"""
    t = math.radians(t0) + np.arange(n) * 2 * pi / n; c, s = np.cos(t), np.sin(t); return np.c_[x + a * np.sign(c) * np.abs(c) ** (2 / p), z + b * np.sign(s) * np.abs(s) ** (2 / p)]
def even(P, n, closed=True):
    """n points at equal distances along a line"""
    P = np.asarray(P, float); P = np.r_[P, P[:1]] if closed else P; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, L[-1], n + 1)[:-1] if closed else np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, P[:, i]) for i in (0, 1)], 1)
# ---------------------------------------------------------------- playing a bake back
_K = {}
class Take:
    def __init__(s, name): d = np.load(f'{LF}/sims/{name}.npz'); s.X, s.P, s.n = d['X'], d['P'], json.loads(str(d['names'])); s.e = {k[2:]: d[k] for k in d.files if k.startswith('e_')}; s.len = (len(s.X) - 1) / F
    def _i(s, t): u = min(len(s.X) - 1.001, max(0., t * F)); a = int(u); return a, u - a
    def at(s, t): a, u = s._i(t); X = s.X[a] * (1 - u) + s.X[a + 1] * u; return {k: X[v[0]:v[1]] for k, v in s.n.items()}
    def press(s, name, t): a, u = s._i(t); i, j = s.n[name][:2]; return s.P[a, i:j] * (1 - u) + s.P[a + 1, i:j] * u
    def ex(s, name, t): a, u = s._i(t); q = s.e[name]; return q[a] * (1 - u) + q[a + 1] * u
def take(name):
    if name not in _K: _K[name] = Take(name); _K[name].name = name
    return _K[name]
def round_(P, n=3, m=0):
    """the drawn line of a skin: a smooth closed curve through its points, n times as fine"""
    P = np.asarray(P, float); k = len(P); f = np.fft.rfft(P, axis=0); q = np.fft.irfft(np.r_[f, np.zeros((k * n // 2 + 1 - len(f), 2))], k * n, axis=0) * n; return q
def rigid(P, Q):
    """how a body lies: best (A 2x2, t) that takes its rest form P to Q, and the pure turn (radians) in it"""
    P, Q = np.asarray(P, float), np.asarray(Q, float); a, b = P.mean(0), Q.mean(0); p, q = P - a, Q - b; A = np.linalg.lstsq(p, q, rcond=None)[0].T; return A, b - A @ a, math.atan2(float((p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum()), float((p * q).sum()))
