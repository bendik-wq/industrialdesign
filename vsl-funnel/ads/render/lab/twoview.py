"""twoview: one drawing, two pictures. A house turns like a sign in the wind and the very same lines are a key.
    python3 lab/twoview.py sheet OUT.jpg [N]              the N pairs of the drawings below that read best halfway through the turn
    python3 lab/twoview.py pair A B OUT.jpg               one pair, large, every step of the turn
IN A SHOT
    import twoview; S = twoview.Sculpture('house', 'key')          names from DRAW or motion.ICON, or your own lists of strokes [[(x, z), ...], ...]. Solved once (about a second), then kept on disk
    S.draw(c, u, pos, size, col=WH, w=13, p=1.)                    u 0 = the first picture, u 1 = the second, in between it turns as one real object. pos = room point of its middle, size = height in units
        p 0..1 writes it, stroke by stroke, in the order the picture was given (the first picture while u < .5, else the second);  col = one colour, or (first, second): white in the middle of the turn;  e takes it away
        paper = True lays dark card behind the picture while it stands still
    u = twoview.turn(t, t0, d=.85)                                 the default move: a small breath the other way, a quick turn, no overshoot. Land it ON the word: t0 = at('word') - .8
HOW  every point of the first drawing is a line of sight. At its height the second drawing has a few places; each of them makes a true 3D point that lies on a line of BOTH pictures, so there is never wrong ink at either end.
The solver walks along each stroke and picks the places so that the lines stay whole, short, and between them cover everything the second picture needs."""
import hashlib, math, os, sys
import cv2, numpy as np
from numba import njit
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE + '/../longform',) if p not in sys.path]
import motion as M
VER = 3; STEP = .009
# ---------------------------------------------------------------- drawings: x to the right, z up, any size (they are brought to the same height)
def _a(cx, cz, rx, rz, a0, a1, n=40): t = np.radians(np.linspace(a0, a1, n)); return [(float(cx + rx * math.cos(a)), float(cz + rz * math.sin(a))) for a in t]
def _b(x0, z0, x1, z1): return [(x0, z0), (x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def _rr(x0, z0, x1, z1, r): return _a(x0 + r, z1 - r, r, r, 180, 90, 9) + _a(x1 - r, z1 - r, r, r, 90, 0, 9) + _a(x1 - r, z0 + r, r, r, 0, -90, 9) + _a(x0 + r, z0 + r, r, r, -90, -180, 9) + [(x0, z1 - r)]
DRAW = dict(
 house=[[(0, 0), (0, .56), (.5, 1), (1, .56), (1, 0), (0, 0)], [(.40, 0), (.40, .36), (.62, .36), (.62, 0)], [(.76, .79), (.76, .95), (.88, .95), (.88, .67)]],
 key=[_a(.5, .77, .23, .23, -78, 258), _a(.5, .82, .075, .075, 90, -270, 24), [(.452, .545), (.452, 0), (.548, 0), (.548, .545)], [(.548, .05), (.72, .05), (.72, .15), (.62, .15), (.62, .20), (.72, .20), (.72, .30), (.548, .30)]],
 clinic=[[(0, 0), (0, .60), (1, .60), (1, 0), (0, 0)], [(.27, .60), (.27, 1), (.73, 1), (.73, .60)], [(.5, .69), (.5, .91)], [(.38, .80), (.62, .80)], [(.40, 0), (.40, .34), (.60, .34), (.60, 0)]],
 phone=[_rr(0, 0, .52, 1, .08), [(.06, .13), (.06, .88), (.46, .88), (.46, .13), (.06, .13)], [(.19, .065), (.33, .065)]],
 envelope=[_b(0, 0, 1.42, 1), [(0, 1), (.71, .44), (1.42, 1)]],
 coin=[_a(.5, .5, .5, .5, 90, -270, 72), [(.64, .66), (.58, .72), (.5, .735), (.42, .72), (.36, .66), (.36, .59), (.42, .53), (.5, .50), (.58, .47), (.64, .41), (.64, .34), (.58, .28), (.5, .265), (.42, .28), (.36, .34)], [(.5, .81), (.5, .19)]],
 door=[_b(0, 0, .52, 1), _b(.09, .55, .43, .90), _b(.09, .10, .43, .45), _a(.455, .50, .022, .022, 0, 360, 12)],
 crown=[[(.10, 0), (0, .72), (.27, .42), (.5, .86), (.73, .42), (1, .72), (.90, 0), (.10, 0)], [(.12, .15), (.88, .15)], _a(0, .79, .055, .055, -90, 270, 18), _a(.5, .93, .065, .065, -90, 270, 18), _a(1, .79, .055, .055, -90, 270, 18)],
 person=[_a(.5, .78, .20, .22, -90, 270, 44), [(.02, 0), (.05, .28), (.16, .43), (.34, .50), (.66, .50), (.84, .43), (.95, .28), (.98, 0), (.02, 0)]],
 shop=[[(.04, 1), (.96, 1), (1.06, .70), (-.06, .70), (.04, 1)], _a(.08, .70, .14, .09, 180, 360, 10) + _a(.36, .70, .14, .09, 180, 360, 10) + _a(.64, .70, .14, .09, 180, 360, 10) + _a(.92, .70, .14, .09, 180, 360, 10), [(0, .66), (0, 0), (1, 0), (1, .66)], [(.60, 0), (.60, .46), (.86, .46), (.86, 0)], _b(.13, .16, .48, .46)],
 bank=[[(0, .68), (.5, 1), (1, .68), (0, .68)], [(.04, .68), (.04, .58), (.96, .58), (.96, .68)], [(.15, .58), (.15, .13)], [(.38, .58), (.38, .13)], [(.62, .58), (.62, .13)], [(.85, .58), (.85, .13)], [(0, 0), (0, .13), (1, .13), (1, 0), (0, 0)]],
 bulb=[[(.36, .30)] + _a(.5, .67, .33, .33, 235, -55, 60) + [(.64, .30)], [(.36, .30), (.64, .30), (.64, .10), (.36, .10), (.36, .30)], [(.36, .20), (.64, .20)], [(.42, .10), (.44, 0), (.56, 0), (.58, .10)], [(.44, .30), (.38, .60), (.46, .53), (.5, .62), (.54, .53), (.62, .60), (.56, .30)]],
 cup=[[(.18, 1), (.20, .66), (.30, .46), (.44, .38), (.44, .16), (.56, .16), (.56, .38), (.70, .46), (.80, .66), (.82, 1), (.18, 1)], [(.19, .90), (.04, .90), (.02, .74), (.09, .60), (.23, .56)], [(.81, .90), (.96, .90), (.98, .74), (.91, .60), (.77, .56)], [(.28, 0), (.28, .12), (.72, .12), (.72, 0), (.28, 0)], [(.5, .16), (.5, .12)]])
# ---------------------------------------------------------------- the solver
def norm(st):
    """same height for everybody: z 0..1, middle at x = 0"""
    st = [np.asarray(s, float) for s in st]; q = np.concatenate(st); lo, hi = q.min(0), q.max(0); k = 1 / max(1e-9, hi[1] - lo[1]); return [(s - ((lo[0] + hi[0]) / 2, lo[1])) * k for s in st]
def dense(st, lev):
    """points every STEP, and exactly at the heights where the other drawing turns round, so that tips close"""
    o = []
    for p in st:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = [np.linspace(0, s[-1], max(2, int(math.ceil(s[-1] / STEP)) + 1)), s]
        for i in range(len(p) - 1):
            a, b = p[i, 1], p[i + 1, 1]
            if abs(a - b) > 1e-6: u = (lev - a) / (b - a); u = u[(u > 0) & (u < 1)]; t.append(s[i] + u * (s[i + 1] - s[i]))
        t = np.unique(np.round(np.concatenate(t), 7)); o.append(np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])
    return o
def levels(st): return np.unique(np.round(np.concatenate([p[[i for i in range(len(p)) if i in (0, len(p) - 1) or (p[i, 1] - p[i - 1, 1]) * (p[i + 1, 1] - p[i, 1]) <= 0], 1] for p in st]), 6))
@njit(cache=True)
def _cross(z, by, bz, bo):
    """for every height in z the places of the other drawing at that height: offsets, stroke, position in the flat list, x"""
    n = len(z); of = np.zeros(n + 1, np.int64); S, T, Y = [0], [0.], [0.]; S.pop(); T.pop(); Y.pop()
    for i in range(n):
        last = -9.
        for s in range(len(bo) - 1):
            for j in range(bo[s], bo[s + 1] - 1):
                a, b = bz[j], bz[j + 1]
                if min(a, b) - 1e-6 <= z[i] <= max(a, b) + 1e-6:
                    d = b - a; u = .5 if abs(d) < 2e-6 else min(1., max(0., (z[i] - a) / d)); t = j + u
                    if len(S) > of[i] and S[-1] == s and abs(T[-1] - t) < .3: continue
                    S.append(s); T.append(t); Y.append(by[j] + u * (by[j + 1] - by[j]))
        of[i + 1] = len(S)
    return of, np.array(S), np.array(T), np.array(Y)
@njit(cache=True)
def _walk(ds, of, S, T, Y, U, g, cut):
    """the best way through the places: short in 3D, few breaks, and it likes what nobody has covered yet (U = running length of the uncovered part)"""
    n = len(ds) + 1; C = np.zeros(of[-1]); B = np.full(of[-1], -1, np.int64); m = len(U)
    for i in range(1, n):
        d = ds[i - 1]
        for q in range(of[i], of[i + 1]):
            best = 1e18; k = -1
            for p in range(of[i - 1], of[i]):
                dy = abs(Y[q] - Y[p])
                if S[p] == S[q] and dy <= max(.035, 5. * d) and abs(T[q] - T[p]) < max(6., 9 * d / .009):
                    a, b = min(T[p], T[q]), max(T[p], T[q]); ia, ib = int(a), int(b); ua = U[ia] + (a - ia) * (U[min(m - 1, ia + 1)] - U[ia]); ub = U[ib] + (b - ib) * (U[min(m - 1, ib + 1)] - U[ib]); c = math.sqrt(d * d + dy * dy) - d - g * (ub - ua)
                elif dy < .02: c = dy
                else: c = cut + .06 * dy
                c += C[p]
                if c < best: best = c; k = p
            C[q] = best; B[q] = k
    q = of[n - 1]
    for p in range(of[n - 1], of[n]):
        if C[p] < C[q]: q = p
    o = np.empty(n, np.int64)
    for i in range(n - 1, -1, -1): o[i] = q; q = B[q]
    return o
class _D:
    """a drawing as flat arrays"""
    def __init__(s, st): s.st = st; s.P = np.concatenate(st); s.o = np.r_[0, np.cumsum([len(p) for p in st])]; s.sid = np.repeat(np.arange(len(st)), [len(p) for p in st]); d = np.zeros(len(s.P)); d[1:] = np.hypot(*np.diff(s.P, axis=0).T); d[s.o[:-1]] = 0; s.d = d; s.len = d.sum(); s.s = np.cumsum(d); s.tau = s.s / s.len
def _lift(A, B, idx, cov, g, cut):
    """a run idx of A's points gets its depth from B. returns pieces (index into A, position in B or nan) and marks cov, or nan where B has nothing at that height"""
    z = A.P[idx, 1]; of, S, T, Y = _cross(z, B.P[:, 0], B.P[:, 1], B.o); has = np.diff(of) > 0; pos = np.full(len(idx), np.nan); un = np.r_[0, np.cumsum(np.where(cov, 0, B.d))[1:]] if len(B.d) else B.d
    e = np.diff(np.r_[False, has, False].astype(int))
    for a, b in zip(np.nonzero(e > 0)[0], np.nonzero(e < 0)[0]):
        o2 = of[a:b + 1] - of[a]; sl = slice(of[a], of[b]); ds = np.hypot(*np.diff(A.P[idx[a:b]], axis=0).T); w = _walk(ds, o2, S[sl], T[sl], Y[sl], un, g, cut); pos[a:b] = T[sl][w]
    return pos
def _lifted(dy, ds): return np.abs(dy) > np.maximum(.036, 5.2 * ds)         # the pen leaves the paper here
def _mark(B, pos, cov, ds):
    """which points of B are drawn by a line that goes through these positions (ds = the steps along that line in its own picture)"""
    ok = np.isfinite(pos); a = np.nonzero(ok[:-1] & ok[1:])[0]; y = _yat(B, pos); a = a[~_lifted(y[a + 1] - y[a], ds[a])]
    for p, q in zip(pos[a], pos[a + 1]):
        i, j = int(round(min(p, q))), int(round(max(p, q)))
        if B.sid[i] == B.sid[j] and B.s[j] - B.s[i] <= 1.25 * np.hypot(*(B.P[j] - B.P[i])) + .012: cov[i:j + 1] = True      # it runs along the stroke, it does not jump from the start of a ring to its end
        else: cov[[i, j]] = True
    return cov
def _yat(B, pos): i = np.floor(np.nan_to_num(pos)).astype(int); j = np.minimum(i + 1, len(B.P) - 1); u = np.nan_to_num(pos) - i; return B.P[i, 0] * (1 - u) + B.P[j, 0] * u
def _solve(A, B, g, cut, sweeps=3):
    """A = every stroke of the first picture; then whatever the second still lacks"""
    n = len(A.st); I = [np.arange(A.o[i], A.o[i + 1]) for i in range(n)]; pos = [None] * n; order = np.argsort([-A.d[i].sum() for i in I]); C = [np.zeros(len(B.P), bool) for _ in range(n)]
    for sw in range(sweeps):
        for i in order: cov = np.zeros(len(B.P), bool); [np.logical_or(cov, C[j], cov) for j in range(n) if j != i]; pos[i] = _lift(A, B, I[i], cov, g, cut); C[i] = _mark(B, pos[i], np.zeros(len(B.P), bool), A.d[I[i]][1:])
    pc = []                                                                  # (points (n, 3), time in A, time in B, 0 both / 1 only in A / 2 only in B, main or extra)
    def pieces(ix, ps, D, E, main):
        y = _yat(E, ps); bad = ~np.isfinite(ps); X = D.P[ix]
        if bad.any() and not bad.all(): y[bad] = np.interp(np.nonzero(bad)[0], np.nonzero(~bad)[0], y[~bad])
        elif bad.all(): y[:] = 0
        brk = np.nonzero(_lifted(np.diff(y), np.hypot(*np.diff(X, axis=0).T)) | (np.diff(bad.astype(int)) != 0))[0] + 1; o = 0
        for k in np.split(np.arange(len(ix)), brk):
            if len(k) < 2:
                continue
            te = np.where(bad[k], np.nan, np.interp(np.nan_to_num(ps[k]), np.arange(len(E.P)), E.tau)); pc.append((np.c_[X[k, 0], y[k], X[k, 1]], D.tau[ix[k]], te, 1 if bad[k].all() else 0, main))
    for i in range(n): pieces(I[i], pos[i], A, B, True)
    cov = np.zeros(len(B.P), bool); [_mark(B, p, cov, A.d[k][1:]) for k, p in zip(I, pos)]; cv = cv2.dilate(cov.astype(np.uint8)[:, None], np.ones((5, 1), np.uint8))[:, 0] > 0; ca = np.ones(len(A.P), bool)
    for s in range(len(B.st)):
        ix = np.arange(B.o[s], B.o[s + 1]); m = np.r_[False, ~cv[ix], False].astype(int); d = np.diff(m)
        for a, b in zip(np.nonzero(d > 0)[0], np.nonzero(d < 0)[0]):
            a, b = max(0, a - 2), min(len(ix), b + 2)
            if B.d[ix[a + 1:b]].sum() < .035: continue
            k = ix[a:b]; ps = _lift(B, A, k, ca, 0., cut); n0 = len(pc); pieces(k, ps, B, A, False)
            for q in range(n0, len(pc)): X, tb, ta, f, mn = pc[q]; pc[q] = (X[:, [1, 0, 2]], ta, tb, 2 if f else 0, mn)
    return pc
def _seen(pc, th):
    """what the sculpture looks like at angle th: thinned polylines"""
    c, s = math.cos(th), math.sin(th); return [np.c_[X[:, 0] * c + X[:, 1] * s, X[:, 2]] for X, *_ in pc]
def mess(pc):
    """how hard it is to read in the middle of the turn: lines that cross, loose ends, total ink"""
    o = 0.
    for th in (.5, .785, 1.07):
        L = [q[::5] if len(q) > 11 else q[[0, -1]] for q in _seen(pc, th)]; A = np.concatenate([q[:-1] for q in L]); B = np.concatenate([q[1:] for q in L]); own = np.repeat(np.arange(len(L)), [len(q) - 1 for q in L]); d = B - A
        cr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]; r = A[None] - A[:, None]; den = cr(d[:, None], d[None]) + 1e-12; t, u = cr(r, d[None]) / den, cr(r, d[:, None]) / den; x = (t > .02) & (t < .98) & (u > .02) & (u < .98); o += np.triu(x, 2).sum() / 3
    ink = sum(np.linalg.norm(np.diff(X, axis=0), axis=1).sum() for X, *_ in pc); return float(o), len(pc), float(ink)
def loose(pc, gap=.05):
    """ends that hang in the air: a solid thing has few of them"""
    L = [X[::3] if len(X) > 7 else X for X, *_ in pc]; o = 0
    for i, (X, *_) in enumerate(pc):
        for e, far in ((X[0], X[-1]), (X[-1], X[0])):
            o += min([np.linalg.norm(e - far)] + [float(np.sqrt(((q - e) ** 2).sum(1)).min()) for j, q in enumerate(L) if j != i]) > gap
    return o
def _glue(pc, gap=.045):
    """pieces that end where another begins, in 3D and in both pictures, are one line"""
    pc = [list(q) for q in pc]
    while True:
        best = None
        for i in range(len(pc)):
            for j in range(len(pc)):
                if i == j or pc[i][3] != pc[j][3]: continue
                for fi in (0, 1):
                    for fj in (0, 1):
                        a, b = pc[i][0][-1 if fi else 0], pc[j][0][0 if fj else -1]; d = np.linalg.norm(a - b)
                        if d < gap and (best is None or d < best[0]): best = (d, i, j, fi, fj)
        if best is None: return [tuple(q) for q in pc]
        _, i, j, fi, fj = best; A = [v if fi else v[::-1] for v in pc[i][:3]]; B = [v if fj else v[::-1] for v in pc[j][:3]]; pc[i] = [np.concatenate([x, y]) for x, y in zip(A, B)] + [pc[i][3], pc[i][4] and pc[j][4]]; pc.pop(j)
def _own(pc, da, db):
    """who draws what at the two ends: where two lines fall on each other in a picture only one of them counts, the other fades out while the turn comes to rest. ra, rb = 1 where a line is the spare one in A, in B"""
    R = [[], []]
    for v, D in ((0, da), (1, db)):
        got = np.zeros(len(D.P), bool); order = sorted(range(len(pc)), key=lambda i: (not pc[i][4] if v == 0 else False, -np.hypot(*np.diff(pc[i][0][:, [v, 2]], axis=0).T).sum())); r = [None] * len(pc)
        for i in order:
            t = pc[i][1 + v]; ok = np.isfinite(t); k = np.clip(np.searchsorted(D.tau, np.nan_to_num(t)), 0, len(D.P) - 1); x = np.where(ok, got[k], True).astype(np.uint8); n = min(len(x) // 2 * 2 - 1, 15)
            if n >= 3: x = cv2.medianBlur(np.repeat(x[:, None], 3, 1), n if n % 2 else n - 1)[:, 1] if len(x) > 3 else x
            r[i] = x.astype(bool); m = np.nonzero(ok)[0]
            for a, b in zip(m, m[1:]):
                p, q = sorted((k[a], k[b]))
                if b - a == 1 and q - p < 14: got[p:q + 1] = True
            got = cv2.dilate(got.astype(np.uint8)[:, None], np.ones((3, 1), np.uint8))[:, 0] > 0
        R[v] = r
    return [(X, np.asarray(ta), np.asarray(tb), f, a, b) for (X, ta, tb, f, m), a, b in zip(pc, *R)]
def _simple(X, *T, tol=.0016):
    """fewer points, same line; the times come along"""
    keep = np.zeros(len(X), bool); keep[[0, -1]] = True; st = [(0, len(X) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = X[b] - X[a]; n = np.linalg.norm(d); v = X[a + 1:b] - X[a]; e = np.linalg.norm(v - np.outer(v @ d, d) / (n * n), axis=1) if n > 1e-9 else np.linalg.norm(v, axis=1); k = int(e.argmax())
        if e[k] > tol: keep[a + 1 + k] = True; st += [(a, a + 1 + k), (a + 1 + k, b)]
    k = np.nonzero(keep)[0]; g = [k[0]]
    for a, b in zip(k, k[1:]): m = max(1, int(math.ceil(np.linalg.norm(X[b] - X[a]) / .07))); g += [a + (b - a) * j // m for j in range(1, m)] + [b]
    g = np.unique(g); return (X[g],) + tuple(t[g] for t in T)
class Sculpture:
    def __init__(s, A, B, way=1, tries=24):
        """A, B: names or lists of strokes. way = -1 swaps near and far: the same lines, but it seems to turn the other way round. tries = how many solutions are compared"""
        pick = lambda q: DRAW.get(q, M.ICON.get(q)) if isinstance(q, str) else q; s.names = tuple(q if isinstance(q, str) else 'own' for q in (A, B)); a, b = pick(A), pick(B)
        if a is None or b is None: raise KeyError(f'{A if a is None else B}: no such drawing. There are: {", ".join(sorted(set(DRAW) | set(M.ICON)))}')
        s.A, s.B = norm(a), norm(b); s.way = way; key = hashlib.md5(repr((VER, tries, [np.round(q, 5).tolist() for q in s.A], [np.round(q, 5).tolist() for q in s.B])).encode()).hexdigest()[:14]; f = f'{M.LF}/sims/tv_{key}.npz'
        if not os.path.exists(f):
            L = np.unique(np.r_[levels(s.A), levels(s.B)]); da, db = _D(dense(s.A, L)), _D(dense(s.B, L)); best = None; C = [(g, cut, sw) for g in (1.1, .8, .5, 1.6, .25, 0.) for cut in (.30, .16) for sw in (0, 1)][:tries]
            for g, cut, sw in C:
                pc = _solve(db, da, g, cut) if sw else _solve(da, db, g, cut)
                if sw: pc = [(X[:, [1, 0, 2]], tb, ta, (0, 2, 1)[f_], m) for X, ta, tb, f_, m in pc]
                x, n, ink = mess(pc); c = x + .55 * n + .45 * loose(pc) + 1.6 * ink / (da.len + db.len)
                if best is None or c < best[0]: best = (c, pc, (x, n, ink / max(da.len, db.len)))
            c, pc, info = best; pc = _own(_glue(pc), da, db); Q = [_simple(X, ta, tb, ra, rb) for X, ta, tb, f_, ra, rb in pc]; k = np.cumsum([0] + [len(q[0]) for q in Q]); os.makedirs(os.path.dirname(f), exist_ok=True); tmp = f + f'.{os.getpid()}.npz'
            np.savez_compressed(tmp, X=np.concatenate([q[0] for q in Q]), ta=np.concatenate([q[1] for q in Q]), tb=np.concatenate([q[2] for q in Q]), ra=np.concatenate([q[3] for q in Q]), rb=np.concatenate([q[4] for q in Q]), k=k, only=np.array([q[3] for q in pc]), info=np.array(info), c=c); os.replace(tmp, f)
        d = np.load(f); k = d['k']; s.P = [dict(X=d['X'][a:b], ta=d['ta'][a:b], tb=d['tb'][a:b], ra=d['ra'][a:b], rb=d['rb'][a:b], only=int(o)) for a, b, o in zip(k, k[1:], d['only'])]; s.crossings, s.pieces, s.ink = (float(x) for x in d['info']); s.mess = float(d['c'])
    def width(s, u):
        """how wide it is at u, in heights"""; th = u * math.pi / 2; x = np.concatenate([p['X'][:, 0] * math.cos(th) + p['X'][:, 1] * math.sin(th) for p in s.P]); return float(np.ptp(x))
    def draw(s, c, u, pos, size, col=None, w=13., p=1., e=0., paper=False, seed=0):
        """see the top of the file"""
        if p <= 0 or e >= 1: return
        two = col is not None and len(col) == 2; ca, cb = col if two else (col or M.WH,) * 2; k = c.scale(pos); o = c.px(np.asarray(pos, float))[0]; f = size * M.Z * k; w = w * max(.25, min(2.5, k) * min(1.3, .55 + .45 * size)); u = float(u); fr = lambda x, z: np.c_[o[0] + x * f, o[1] - (z - .5) * f]
        if paper:
            for st, a in ((s.A, 1 - M.ease(u / .16)), (s.B, 1 - M.ease((1 - u) / .16))):
                if a > .02 and p > .45 and e <= 0 and np.hypot(*(st[0][0] - st[0][-1])) < .03: c.fill(fr(st[0][:, 0], st[0][:, 1]), a=a * min(1, (p - .45) * 4))
        if u <= .002 or u >= .998:                                           # at rest: the picture itself, stroke by stroke, exactly as it was given
            st, cc = (s.A, ca) if u < .5 else (s.B, cb); L = [np.hypot(*np.diff(q, axis=0).T).sum() for q in st]; T = sum(L); a = 0.
            for j, q in enumerate(st): c.pen(fr(q[:, 0], q[:, 1]), cc, w * (1 if j == 0 else .86), M.cl((p * T - a) / L[j]), seed + j, M.cl((e * T - a) / L[j]) if e > 0 else 0.); a += L[j]
            return
        th = u * math.pi / 2; C, S_ = math.cos(th), math.sin(th); mid = math.sin(math.pi * M.cl(u)); cc = M.mix(ca, M.WH, M.cl(u * 2.6)) if two and u < .5 else M.mix(M.WH, cb, M.cl((u - .5) * 2.6 - .3)) if two else ca; near = M.ease(u / .11), M.ease((1 - u) / .11); D = [s.way * (q['X'][:, 1] * C - q['X'][:, 0] * S_) for q in s.P]; order = np.argsort([-d.mean() for d in D])
        for i in order:                                                      # far lines first, a little finer and greyer: that is what makes it a solid thing while it turns
            q = s.P[i]; X = q['X']; Q = fr(X[:, 0] * C + X[:, 1] * S_, X[:, 2]); d = float(np.clip(D[i].mean(), -.5, .5)); wd = w * (1 - .34 * mid * d) * (.93 if i else 1); kk = M.mix(cc, (104, 108, 108), .52 * mid * M.cl(d + .28))
            if q['only'] == 1: wd *= 1 - M.ease((u - .45) / .45)
            if q['only'] == 2: wd *= M.ease((u - .10) / .45)
            t = q['ta'] if u < .5 else q['tb']; on = np.ones(len(X), bool) if p >= 1 and e <= 0 else np.isfinite(t) & (np.nan_to_num(t, nan=9.) <= p) & (np.nan_to_num(t, nan=-1.) >= e); g = np.zeros(len(X), int)
            if near[0] < 1: g += q['ra']
            if near[1] < 1: g += 2 * q['rb'].astype(int)
            v = np.diff(Q, axis=0); n_ = np.hypot(*v.T); v = v / np.maximum(n_, 1e-6)[:, None]; hp = np.r_[False, ((v[1:] * v[:-1]).sum(1) < -.35) & (np.minimum(n_[1:], n_[:-1]) > .4), False]      # a hairpin is two strokes, or the pen's own shape folds over itself
            cut = np.unique(np.r_[np.nonzero((np.diff(g) != 0) | (np.diff(on.astype(int)) != 0))[0] + 1, np.nonzero(hp)[0]])
            for r in np.split(np.arange(len(X)), cut):
                if not on[r[0]]: continue
                r = np.r_[r, r[-1] + 1] if r[-1] + 1 < len(X) and on[r[-1] + 1] else r; f_ = (near[0] if g[r[0]] & 1 else 1.) * (near[1] if g[r[0]] & 2 else 1.)
                if wd * f_ < .7 or len(r) < 2: continue
                c.pen(Q[r], kk, wd * f_, 1., seed + 50 + int(i) * 7 + int(r[0]))
def turn(t, t0, d=.85, back=.035):
    """the move: a small breath the other way, then a quick quarter turn that stops dead still (an overshoot would break the picture)"""
    x = M.cl((t - t0) / d); return 0. if x <= 0 else 1. if x >= 1 else -back * math.sin(math.pi * x / .24) if x < .24 else M.ease((x - .24) / .76)
# ---------------------------------------------------------------- sheets
def _card(S, U, h=300, w=300, lab=''):
    H, W = M.H, M.W; K = h / 1300.; I = []
    for u in U:
        im = np.zeros((int(M.H * K) + 1, int(M.W * K) + 1, 3), np.uint8); im[:] = (38, 33, 30); c = M.Canvas(im, 0., K, 0); c.oR = np.eye(3); S.draw(c, u, (0, 0, 0), 4.1); y, x = im.shape[0] // 2, im.shape[1] // 2; q = np.zeros((h, w, 3), np.uint8) + np.uint8((38, 33, 30)); a = im[max(0, y - h // 2):y - h // 2 + h, max(0, x - w // 2):x - w // 2 + w]; q[:a.shape[0], (w - a.shape[1]) // 2:(w - a.shape[1]) // 2 + a.shape[1]] = a; I.append(q)
    r = np.hstack(I); cv2.putText(r, lab, (10, 22), 0, .5, (120, 220, 255), 1, cv2.LINE_AA); return r
def ranking(names=None):
    n = names or list(DRAW); o = []
    for i, a in enumerate(n):
        for b in n[i + 1:]: S = Sculpture(a, b); o.append((S.mess, a, b, S))
    return sorted(o, key=lambda q: q[0])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['sheet']:
        R = ranking(); N = int(a[2]) if len(a) > 2 else 14; cv2.imwrite(a[1], np.vstack([_card(S, (0, .25, .5, .75, 1), 230, 330, f'{x} / {y}   crossings {S.crossings:.0f}, lines {S.pieces:.0f}, ink {S.ink:.2f}') for _, x, y, S in R[:N]]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('\n'.join(f'{m:6.1f}  {x:9s} {y:9s} crossings {S.crossings:4.1f}  lines {S.pieces:3.0f}  ink {S.ink:.2f}' for m, x, y, S in R))
    elif a[:1] == ['pair']: S = Sculpture(a[1], a[2]); cv2.imwrite(a[3], np.vstack([_card(S, U, 460, 460) for U in ((0, .12, .25, .38), (.5, .62, .75, 1))]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(f'crossings {S.crossings:.1f}, lines {S.pieces:.0f}, ink {S.ink:.2f} times the larger picture, score {S.mess:.1f}')
    else: print(__doc__)
