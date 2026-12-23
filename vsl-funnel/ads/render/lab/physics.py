"""Matter that behaves, drawn with a marker. One solver (physics_core.c) moves ropes, stacks, soft bodies, paper and liquid, and his real outline is one of the things they touch.

BAKE (once, a second or two, needs gcc):
    w = World(g=20)                                   # units a second squared; 1 unit = 200 px
    line = w.rope([(-4, .6, 5), (3, .6, 5)], .1)      # real tension: solved end to end
    b = w.body('phone', (0, .6, 8), t0=.4, v=(0, 0, -6))   # a stiff thing; soft=.1 makes it rubber
    w.man(14.)                                        # his cut-out from reel second 14 on is solid from now on
    w.run(5, each); w.save('ph_name')                 # each(w, t) may drive, cut, kick or stretch anything
DRAW (pure function of time):   k = take('ph_name'); X = k.at(t); c.path(X[k.rope(0)], ...); flock(c, k.pose(t), k.kind, ...)
Also here: hang() a cable of given length between two points, wave() a tug running along it, flock() hundreds of small drawn things at once, sheet_ink() paper with folds and hidden lines, liquid() living contour lines, pinch() where his fingers hold something."""
import ctypes, math, os, subprocess, sys
import cv2, numpy as np
LAB = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (LAB + '/../longform',) if p not in sys.path]
import motion as M; from motion import *
LF = M.LF; WORK = LF + '/lab/physics'; A = np.array
def calm(X, r=.07, n=6, passes=2, hide=16.3, z=2):
    """a stack that lies still really lies still: every track (time, things, values) is averaged with its neighbours in time, but only with those it agrees with (within r), so landings and throws stay as sharp as they were and nothing lags. X[..., z] above `hide` = not there yet"""
    X = np.asarray(X, np.float32); r = np.broadcast_to(np.asarray(r, np.float32), X.shape[-1:])
    for _ in range(passes):
        S_, W_ = X * 0, np.zeros(X.shape[:2] + (1,), np.float32)
        for k in range(-n, n + 1):
            i = np.clip(np.arange(len(X)) + k, 0, len(X) - 1); d = X[i] - X; w = np.exp(-k * k / (2 * (n / 2.) ** 2) - ((d / r) ** 2).sum(-1, keepdims=True)) * ((X[i, :, z:z + 1] > hide) == (X[:, :, z:z + 1] > hide)); S_ += X[i] * w; W_ += w
        X = S_ / W_
    return X
# ---------------------------------------------------------------- the solver
_I, _D = ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_double); _F = ctypes.POINTER(ctypes.c_float); ci, cd = ctypes.c_int, ctypes.c_double
class _S(ctypes.Structure): _fields_ = [('n', ci), ('x', _D), ('v', _D), ('w', _D), ('r', _D), ('grp', _I), ('on', _I), ('lock', _I), ('mu', _D), ('nd', ci), ('di', _I), ('dl', _D), ('dc', _D), ('dtear', _D), ('dyield', _D), ('dalive', _I), ('nr', ci), ('rs', _I), ('ri', _I), ('rl', _D), ('rc', _D), ('nc', ci), ('cs', _I), ('ci', _I), ('cr', _D), ('ck', _D), ('cq', _D), ('na', ci), ('as_', _I), ('ai', _I), ('aA', _D), ('ac', _D), ('nk', ci), ('ki', _I), ('k0', _D), ('k1', _D), ('g', cd * 3), ('drag', cd), ('wind', cd * 3), ('nt', ci), ('ti', _I), ('sw', ci), ('sh', ci), ('s0', _F), ('s1', _F), ('sx', cd), ('sz', cd), ('sc', cd), ('sy0', cd), ('sy1', cd), ('svx', cd), ('svz', cd), ('smu', cd), ('se', cd), ('nb', ci), ('b', _D), ('maxv', cd), ('sleep', cd), ('sub', ci), ('dt', cd), ('load', _D), ('nf', ci), ('fi', _I), ('fh', cd), ('frho', cd), ('fk', cd), ('fvis', cd), ('fcoh', cd)]
def _core():
    src = LAB + '/physics_core.c'; so = WORK + '/core.so'; os.makedirs(WORK, exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', so, src, '-lm'], check=True)
    return ctypes.CDLL(so)
# what each small thing is made of: particles (x, z) at size 1 and their radius
MADE = dict(slab=([(x, z) for x in np.linspace(-1.25, 1.25, 9) for z in (-.36, 0, .36)], .19), phone=([(x, z) for x in (-.14, .14) for z in (-.38, -.13, .13, .38)], .145), mail=([(x, z) for x in (-.36, -.12, .12, .36) for z in (-.17, .17)], .165), bubble=([(x, z) for x in (-.33, -.11, .11, .33) for z in (-.13, .13)], .17), call=([(-.38, -.13), (-.25, .06), (-.08, .13), (.08, .13), (.25, .06), (.38, -.13)], .14), ball=([(.13 * math.cos(a), .13 * math.sin(a)) for a in np.arange(5) * 1.2566], .13), chair=([(-.275, .47), (-.275, .23), (-.275, 0), (-.02, 0), (.24, 0), (-.275, -.24), (-.275, -.46), (.26, -.24), (.26, -.46)], .10))
class World:
    def __init__(s, g=20., sub=30, drag=.12, maxv=40., sleep=.12):
        s.g, s.sub, s.drag, s.maxv, s.sleep = np.array((0, 0, -g), float), sub, drag, maxv, sleep; s.p = dict(x=[], w=[], r=[], g=[], t=[], v=[], l=[], m=[]); s.links, s.ropes, s.cl, s.areas, s.tris, s.drv, s.walls, s.liq = [], [], [], [], [], {}, [], []; s.ng = 0; s.wind = np.zeros(3); s.fl = dict(h=.2, k=60., vis=.04, coh=.15); s.sdf = None; s.meta = dict(bodies=[], ropes=[], sheets=[], liquid=[]); s.smu, s.se = .5, .25
    def add(s, pos, r=.05, mass=1., grp=None, t0=0., v=(0, 0, 0), lock=True, mu=.5):
        for k, q in zip('xwrgtvlm', (tuple(pos), 0. if mass is None else 1. / mass, r, grp, t0, tuple(v), lock, mu)): s.p[k].append(q)
        return len(s.p['x']) - 1
    def group(s): s.ng += 1; return s.ng - 1
    def pin(s, i, fn): """fn(t) -> point: this particle goes where it is told"""; s.p['w'][i] = 0.; s.drv[i] = fn
    def rope(s, pts, gap=.1, r=.05, mass=.6, slack=1., comp=0., mu=.8, lock=True, grp=None):
        """a cable through pts; slack 1.1 = ten percent longer than the way it is laid"""
        P = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(3, int(round(L[-1] * slack / gap)) + 1); u = np.linspace(0, L[-1], n); Q = np.stack([np.interp(u, L, P[:, k]) for k in range(3)], 1); g = s.group() if grp is None else grp; ids = [s.add(q, r, mass, g, lock=lock, mu=mu) for q in Q]; s.ropes.append(dict(ids=ids, l=np.full(n - 1, L[-1] * slack / (n - 1)), c=comp)); s.meta['ropes'].append((ids[0], len(ids))); return s.ropes[-1]
    def body(s, kind, pos, size=1., ang=0., t0=0., v=(0, 0, 0), spin=0., mass=1., soft=1., mu=.55, lock=True):
        """a stiff thing (soft=1) or a rubber one (soft .02-.3) made of the particles in MADE[kind]"""
        P, r = MADE[kind]; g = s.group(); c, q = math.cos(ang), math.sin(ang); pos = np.asarray(pos, float); R0 = []; ids = []
        for x, z in P: X, Z = (x * c - z * q) * size, (x * q + z * c) * size; ids.append(s.add(pos + (X, 0, Z), r * size, mass / len(P) * 6, g, t0, np.array(v, float) + (-Z * spin, 0, X * spin), lock, mu)); R0.append((x * size, 0, z * size))
        m = np.mean(R0, 0); s.cl.append(dict(ids=ids, r=np.array(R0) - m, k=soft)); s.meta['bodies'].append((ids[0], len(ids), size, t0, kind, tuple(m))); return ids
    def link(s, i, j, comp=0., tear=0., yld=0., l=None): s.links.append((i, j, float(np.linalg.norm(np.subtract(s.p['x'][i], s.p['x'][j]))) if l is None else l, comp, tear, yld)); return len(s.links) - 1
    def sheet(s, frame, nu, nv, r=.05, mass=.25, bend=2e-3, tear=0., yld=0., t0=0., v=(0, 0, 0), mu=.4, stretch=0., grp=None):
        """paper or cloth: frame(u, v) in 0..1 -> point. bend = how floppy (1e-5 card, 1e-2 silk), yld = creases stay"""
        g = s.group() if grp is None else grp; I = np.array([[s.add(frame(i / (nu - 1), j / (nv - 1)), r, mass, g, t0, v, False, mu) for j in range(nv)] for i in range(nu)])
        for i in range(nu):
            for j in range(nv):
                for a, b, c_, tr in ((1, 0, stretch, tear), (0, 1, stretch, tear), (1, 1, stretch + 1e-6, tear * 1.4), (1, -1, stretch + 1e-6, tear * 1.4), (2, 0, bend, 0), (0, 2, bend, 0)):
                    if i + a < nu and 0 <= j + b < nv: s.link(I[i, j], I[i + a, j + b], c_, tr, yld if a + b == 2 and a * b == 0 else 0)
                if i + 1 < nu and j + 1 < nv: s.tris += [(I[i, j], I[i + 1, j], I[i + 1, j + 1]), (I[i, j], I[i + 1, j + 1], I[i, j + 1])]
        s.meta['sheets'].append((int(I[0, 0]), nu, nv, t0)); return I
    def fluid(s, pts, r=.05, t0=0., v=(0, 0, 0), mass=1.):
        g = s.group(); t0 = np.broadcast_to(t0, len(pts)); ids = [s.add((p[0], .6, p[-1]), r, mass, g, t, v, True, .02) for p, t in zip(pts, t0)]; s.liq += ids; s.meta['liquid'] += ids; return ids
    def capsule(s, a, b, r, mu=.5, e=.2, skip=-1): s.walls.append([0, *a, *b, r, mu, e, 0, skip]); return s.walls[-1]
    def box(s, c, size, ang=0., mu=.6, e=.15, r=.02, skip=-1): s.walls.append([1, *c, *(np.array(size) / 2 - r), r, mu, e, ang, skip]); return s.walls[-1]
    def plane(s, p, n, mu=.6, e=.15): s.walls.append([2, *p, *(np.array(n, float) / np.linalg.norm(n)), 0, mu, e, 0, -1]); return s.walls[-1]
    def man(s, T0, f=None, mu=.5, e=.25, since=0.):
        """his real outline is solid. T0 = reel second at sim time 0"""; s.sdf = f or (lambda t: outline_field(T0 + t)); s.smu, s.se, s.since = mu, e, since
    def run(s, seconds, each=None):
        n = len(s.p['x']); x, v = A(s.p['x'], float), A(s.p['v'], float); w, r, mu = A(s.p['w'], float), A(s.p['r'], float), A(s.p['m'], float); t0 = A(s.p['t'], float); grp, lock = A(s.p['g'], np.int32), A(s.p['l'], np.int32); on = np.int32(t0 <= 0); L = s.links; di = A([l[:2] for l in L] or [(0, 0)], np.int32); s.dl, s.dc, s.dt, s.dy = (A([l[k] for l in L] or [0.], float) for k in (2, 3, 4, 5)); s.alive = np.ones(max(1, len(L)), np.int32); core = _core(); st = _S(); keep = []; s.di_ = di; s.grp = grp
        def I_(a): a = np.ascontiguousarray(a, np.int32); keep.append(a); return a.ctypes.data_as(_I)
        def D_(a): a = np.ascontiguousarray(a, float); keep.append(a); return a.ctypes.data_as(_D)
        s.x, s.v, s.w, s.r, s.on, s.mu = x, v, w, r, on, mu; s.load = np.zeros(n); rs = np.r_[0, np.cumsum([len(q['ids']) for q in s.ropes])].astype(np.int32); s.rl = np.concatenate([np.r_[q['l'], 0] for q in s.ropes]) if s.ropes else np.zeros(1); cs = np.r_[0, np.cumsum([len(q['ids']) for q in s.cl])].astype(np.int32); s.ck = A([q['k'] for q in s.cl] or [0.], float); cq = np.tile((1., 0, 0, 0), (max(1, len(s.cl)), 1)); as_ = np.r_[0, np.cumsum([len(q[0]) for q in s.areas])].astype(np.int32); s.aA = A([q[1] for q in s.areas] or [0.], float)
        st.n = n; st.x, st.v, st.w, st.r, st.mu, st.load = D_(x), D_(v), D_(w), D_(r), D_(mu), D_(s.load); st.grp, st.on, st.lock = I_(grp), I_(on), I_(lock); st.nd = len(L); st.di, st.dalive = I_(di), I_(s.alive); st.dl, st.dc, st.dtear, st.dyield = D_(s.dl), D_(s.dc), D_(s.dt), D_(s.dy); st.nr = len(s.ropes); st.rs, st.ri = I_(rs), I_(np.concatenate([q['ids'] for q in s.ropes]) if s.ropes else [0]); st.rl, st.rc = D_(s.rl), D_([q['c'] for q in s.ropes] or [0.]); st.nc = len(s.cl); st.cs, st.ci = I_(cs), I_(np.concatenate([q['ids'] for q in s.cl]) if s.cl else [0]); st.cr, st.ck, st.cq = D_(np.concatenate([q['r'] for q in s.cl]) if s.cl else [0.]), D_(s.ck), D_(cq); st.na = len(s.areas); st.as_, st.ai = I_(as_), I_(np.concatenate([q[0] for q in s.areas]) if s.areas else [0]); st.aA, st.ac = D_(s.aA), D_([q[2] for q in s.areas] or [0.])
        ki = A(sorted(s.drv) or [0], np.int32); k0, k1 = np.zeros((len(ki), 3)), np.zeros((len(ki), 3)); st.nk = len(s.drv); st.ki, st.k0, st.k1 = I_(ki), D_(k0), D_(k1); st.nt = len(s.tris); st.ti = I_(s.tris or [(0, 0, 0)]); st.nf = len(s.liq); st.fi = I_(s.liq or [0]); st.fh = s.fl['h']; st.fk, st.fvis, st.fcoh = s.fl['k'], s.fl['vis'], s.fl['coh']; st.sub, st.dt = s.sub, 1 / F
        if s.liq: d = s.fl.get('d', .55 * s.fl['h']); g_ = np.stack(np.meshgrid(np.arange(-4, 5) * d, np.arange(-4, 5) * d), -1).reshape(-1, 2); q = (g_ ** 2).sum(1); st.frho = float((4 / (math.pi * st.fh ** 8) * np.maximum(0, st.fh ** 2 - q) ** 3).sum())
        laid = np.concatenate([np.r_[np.linalg.norm(np.diff(x[q['ids']], axis=0), axis=1), 0] for q in s.ropes]) if s.ropes else s.rl * 1.; full = s.rl.copy(); N = int(seconds * F) + 2; X = np.zeros((N, n, 3), np.float32); s.W_ = np.zeros((N, n), np.float32); al = []; fld = None
        for f in range(N):
            t = f / F; X[f] = x; X[f][on == 0] = (0, 0, 60.); s.W_[f] = s.load; al.append(s.alive.copy()); on |= np.int32(t0 <= t); u_ = min(1., t / .4); dr0 = s.drag; s.rl[:] = laid + (full - laid) * u_ if t < .45 else s.rl; s.drag = dr0 + (4. if t < .5 and s.ropes else 0.); each and each(s, t); st.g[:] = s.g; st.wind[:] = s.wind; st.drag, st.maxv, st.sleep = s.drag, s.maxv, s.sleep; s.drag = dr0
            for a, i in enumerate(ki): 
                if i in s.drv: k0[a], k1[a] = (x[i] if f == 0 and False else s.drv[i](t)), s.drv[i](t + 1 / F)
            b = A(s.walls or [[0] * 12], float); st.nb, st.b = len(s.walls), D_(b)
            if s.sdf is None or t < s.since: st.s0 = None; fld = None
            else:
                a_ = fld or s.sdf(t); fld = s.sdf(t + 1 / F); st.sh, st.sw = a_[0].shape; keep.append((a_, fld)); st.s0, st.s1 = a_[0].ctypes.data_as(_F), fld[0].ctypes.data_as(_F); st.sx, st.sz, st.sc = a_[1]; st.sy0, st.sy1 = -.5, 1.6; st.svx, st.svz = a_[2]; st.smu, st.se = s.smu, s.se
            core.step(ctypes.byref(st)); del keep[60:]
        s.X = X; s.alive_ = A(al); return X
    def save(s, name, still=.07, **more):
        """still = movements smaller than this (units) are taken for trembling and averaged away; 0 keeps every shiver"""
        B = s.meta['bodies']; X = s.X; P = np.zeros((len(X), len(B), 4), np.float32); own = {q['ids'][0]: q for q in s.cl}
        for k, (i, n, size, t0, kind, m) in enumerate(B):
            q = X[:, i:i + n]; c = q.mean(1); R = A(own[i]['r']); d = q - c[:, None]; an = np.unwrap(np.arctan2((R[:, 0] * d[..., 2] - R[:, 2] * d[..., 0]).sum(1), (R[:, 0] * d[..., 0] + R[:, 2] * d[..., 2]).sum(1))); co, si = np.cos(an), np.sin(an); P[:, k, :3] = c - np.stack([co * m[0] - si * m[2], 0 * co, si * m[0] + co * m[2]], 1); P[:, k, 3] = an
        if still and len(B): Q = P[..., [0, 1, 3, 2]]; P = calm(Q, (still, 9, still * 1.8, still), z=3, hide=40)[..., [0, 1, 3, 2]]
        if still: X = calm(X, still * .6, hide=16.3)
        keep = np.ones(X.shape[1], bool)
        for i, n, size, t0, kind, m in B: keep[i:i + n] = own[i]['k'] < .9
        new = np.cumsum(keep) - 1; os.makedirs(LF + '/sims', exist_ok=True); np.savez_compressed(f'{LF}/sims/{name}.npz', X=np.int16(np.clip(X[:, keep] * 2000, -32767, 32767)), P=P, kind=A([b[4] for b in B] or ['']), size=A([b[2] for b in B] or [0.]), t0=A([b[3] for b in B] or [0.]), body=A([(new[b[0]], b[1]) for b in B] or [(0, 0)]), ropes=A([(new[a], n) for a, n in s.meta['ropes']] or [(0, 0)]), sheets=A([(new[a], u, v, t) for a, u, v, t in s.meta['sheets']] or [(0, 0, 0, 0)]), liquid=new[s.meta['liquid']] if s.meta['liquid'] else A([], int), lt=A(s.p['t'])[s.meta['liquid']] if s.meta['liquid'] else A([]), **more); print('baked', name, X.shape, f'{os.path.getsize(f"{LF}/sims/{name}.npz") / 1e6:.1f} MB')
# ---------------------------------------------------------------- reading a bake
_K = {}
class Take:
    def __init__(s, name): d = np.load(f'{LF}/sims/{name}.npz'); s.X = d['X'].astype(np.float32) / 2000; s.P, s.kind, s.size, s.t0, s.body, s.ropes, s.sheets, s.liq, s.lt = (d[k] for k in ('P', 'kind', 'size', 't0', 'body', 'ropes', 'sheets', 'liquid', 'lt')); s.more = {k: d[k] for k in d.files}; s.len = (len(s.X) - 1) / F
    def _u(s, t): f = min(len(s.X) - 1.001, max(0., t * F)); return int(f), f - int(f)
    def at(s, t): a, u = s._u(t); q = s.X[a] * (1 - u) + s.X[a + 1] * u; q[(s.X[a, :, 2] > 16.3) | (s.X[a + 1, :, 2] > 16.3)] = 60.; return q
    def pose(s, t): """(things, 4): x y z and turn. what has not arrived yet sits at z = 60"""; a, u = s._u(t); q = s.P[a] * (1 - u) + s.P[a + 1] * u; q[s.P[a, :, 2] > 40] = (0, 0, 60., 0); return q
    def turn(s, t): """wheel angle saved with the bake"""; q = s.more['turn']; return float(np.interp(t * F, np.arange(len(q)), q))
    def rope(s, k=0): a, n = s.ropes[k]; return slice(int(a), int(a + n))
    def sheet(s, X, k): a, u, v, t0 = s.sheets[k]; a, u, v = int(a), int(u), int(v); return X[a:a + u * v].reshape(u, v, 3)
def take(name):
    if name not in _K: _K[name] = Take(name)
    return _K[name]
# ---------------------------------------------------------------- him as a solid
_OF = {}
def _field(i, m, cell=8):
    import vert as V; T = i / F; v = M.VIEW(T); K = 1 / cell; k = 3840 / m.shape[1]; A_ = np.diag([K, K, 1.]) @ v @ np.diag([k, k, 1.]); q = cv2.warpAffine(m, np.float32(A_[:2]), (W // cell, H // cell), flags=cv2.INTER_AREA) > .5; q[-3:] = q[-4]; d = cv2.distanceTransform(np.uint8(~q), cv2.DIST_L2, 5) - cv2.distanceTransform(np.uint8(q), cv2.DIST_L2, 5); j = min(i + 2, V.R['n'] - 1); same = V.R['cl'][i] == V.R['cl'][j] and j > i; a, b = M.head(T), M.head(j / F); vel = ((b['x'] - a['x']) / 200 * F / (j - i), -(b['top'] - a['top']) / 200 * F / (j - i)) if same else (0., 0.); return (np.ascontiguousarray(cv2.GaussianBlur(d.astype(np.float32), (0, 0), 1.5) * cell / 200), (-W / 400, H / 400, cell / 200), tuple(float(np.clip(z, -4, 4)) for z in vel))
def outlines(T0, T1):
    """read his cut-out for a whole stretch in one go (0.02 s a frame)"""
    import vert as V; a, b = V._i(T0), min(V._i(T1), V.R['n'] - 1)
    if all(i in _OF for i in range(a, b)): return
    for i, _, m in V.proxies(a, b - a): _OF[i] = _field(i, m)
def outline_field(T):
    """signed distance (units, + outside) to his cut-out at reel second T in the picture as framed then: (field, (x0, z0, cell), (vx, vz))"""
    import vert as V; i = V._i(T)
    if i not in _OF: _OF[i] = _field(i, next(iter(V.proxies(i, 1)))[2])
    return _OF[i]
# ---------------------------------------------------------------- drawing
CALL = [[(-.50, -.13), (-.47, .02), (-.33, .17), (-.12, .25), (.12, .25), (.33, .17), (.47, .02), (.50, -.13), (.44, -.25), (.27, -.25), (.22, -.14), (.20, -.03), (.08, .03), (-.08, .03), (-.20, -.03), (-.22, -.14), (-.27, -.25), (-.44, -.25), (-.50, -.13)]]
def rounded(x, z, r, n=4): return [(sx * (x - r) + r * math.cos(a), sz * (z - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in np.linspace(a0, a0 + 1, n) * math.pi / 2] + [(x, z - r)]
def _round(Q): Q = np.asarray(Q, float); a, b = Q[:-1], Q[1:]; R = np.stack([.75 * a + .25 * b, .25 * a + .75 * b], 1).reshape(-1, 2); return [tuple(q) for q in np.r_[R, R[:1]]]     # corner cutting, for closed lines
HANDSET = _round([(.50 * (x * .50 - z * .87) - .015, .50 * (x * .87 + z * .50) + .06) for x, z in CALL[0]])
SHAPE = dict(phone=[rounded(.285, .525, .09), HANDSET, [(-.07, -.42), (.07, -.42)]], chair=[[(-.34, .58), (-.21, .58), (-.21, .08), (.33, .08), (.33, -.56), (.20, -.56), (.20, -.06), (-.21, -.06), (-.21, -.56), (-.34, -.56), (-.34, .58)]], mail=[rounded(.525, .335, .05), [(-.5, .3), (0, -.06), (.5, .3)]], bubble=[[(-.5, .22), (-.4, .31), (.4, .31), (.5, .22), (.5, -.12), (.4, -.21), (-.05, -.21), (-.26, -.36), (-.24, -.21), (-.4, -.21), (-.5, -.12), (-.5, .22)], [(-.24, .05), (-.23, .05)], [(0, .05), (.01, .05)], [(.24, .05), (.25, .05)]], call=CALL, ball=[[(.26 * math.cos(a) * (1 + .1 * math.sin(a * 5)), .26 * math.sin(a) * (1 + .1 * math.cos(a * 4))) for a in np.linspace(0, 2 * math.pi, 15)], [(-.12, .1), (.03, -.02), (-.03, -.13)], [(.03, -.02), (.14, .08)]])
SOLID = dict(phone=1)                                                      # which stroke of a shape is filled with ink
_SH = {}
def _boil(kind, v):
    if (kind, v) not in _SH: g = np.random.default_rng(v * 7 + len(kind)); _SH[kind, v] = [np.asarray(z, float) + g.normal(0, .006, (len(z), 2)) for z in SHAPE[kind]]
    return _SH[kind, v]
def flock(c, P, kind, size=1., col=WH, w=12, order=None, tint=None, paper=CARD, inner=None):
    """many small drawn things in one go (about 15 microseconds each stroke). P = (n, 4) x y z turn, kind / size / col / tint one or a list. tint 0..1 washes the paper with the ink colour"""
    n = len(P); kind = [kind] * n if isinstance(kind, str) else kind; size = np.broadcast_to(size, n); one = not isinstance(col, list); q, y = c._p(P[:, :3]); s = D / y * c.cf; ok = (q[:, 0] > -160) & (q[:, 0] < W + 160) & (q[:, 1] > -160) & (q[:, 1] < H + 160) & (s > .02) & (P[:, 2] < 40); V_ = c.v
    I = [i for i in (order if order is not None else np.argsort(-y, kind='stable')) if ok[i]]; tint = np.broadcast_to(0. if tint is None else tint, n)
    def f(im):
        K = c.K * 16
        for i in I:
            k = size[i] * 200 * s[i]; co, si = math.cos(P[i, 3]) * k, math.sin(P[i, 3]) * k; R = np.array(((co, -si), (-si, -co))); cl_ = col if one else col[i]; th = max(1, int(round(w * min(1.6, s[i] * (.55 + .45 * size[i])) * c.K))); Z_ = [np.round((z @ R.T + q[i]) * K).astype(np.int32) for z in _boil(kind[i], (V_ + i) % 3)]; cv2.fillPoly(im, Z_[:1], tuple(float(a + (b - a) * .35 * tint[i]) for a, b in zip(paper, cl_)), cv2.LINE_AA, 4); cv2.polylines(im, Z_[:1], False, cl_, th, cv2.LINE_AA, 4)
            if kind[i] in SOLID: cv2.fillPoly(im, [Z_.pop(SOLID[kind[i]])], inner or cl_, cv2.LINE_AA, 4)
            if len(Z_) > 1: cv2.polylines(im, Z_[1:], False, (inner or cl_), max(1, int(round(th * .8))), cv2.LINE_AA, 4)
    c._do(f)
    if getattr(type(c), 'LOG', None) is not None:                               # the smoothness meter (flow_meter.py) only reads pen strokes: show it every thing as one
        for i in I: k = size[i] * 200 * s[i]; co, si = math.cos(P[i, 3]) * k, math.sin(P[i, 3]) * k; c.pen(np.asarray(SHAPE[kind[i]][0]) @ A(((co, -si), (-si, -co))).T + q[i], col if one else col[i], w * min(1.6, s[i]), 1, 5000 + int(i))
class Peg:
    """something that lands on a cable grips it, like a bird: two soft links, made when it touches, torn when it is thrown hard enough. use in each(): peg(w)"""
    def __init__(s, w, ids, rope, comp=2e-5, tear=2., near=.05):
        s.ids, s.rope, s.near, s.on = ids, np.asarray(rope['ids']), near, [False] * len(ids); s.L = [w.link(i, s.rope[0], comp, tear) for i in ids]
    def __call__(s, w):
        for k, i in enumerate(s.ids):
            if s.on[k]: continue
            if w.on[i]:
                d = np.linalg.norm(w.x[s.rope] - w.x[i], axis=1); j = int(d.argmin())
                if d[j] < w.r[i] + .05 + s.near: s.on[k] = True; w.di_[s.L[k]] = (i, s.rope[j]); w.dl[s.L[k]] = max(d[j], .8 * (w.r[i] + .05)); w.alive[s.L[k]] = 1
            if not s.on[k]: w.alive[s.L[k]] = 0
    def free(s, w): 
        for l in s.L: w.alive[l] = 0
        s.on = [True] * len(s.on)
def rope_ink(c, X, col=WH, w=15, seed=3, p=1., p0=0.):
    """a cable: one long stroke, tiny kinks ironed out"""
    X = np.asarray(X, float); k = np.array((1, 2, 3, 2, 1.)) / 9; Q = X.copy(); Q[2:-2] = np.stack([np.convolve(X[:, i], k, 'valid') for i in range(3)], 1); c.path(Q, col, w, p, p0, seed=seed)
def wheel_ink(c, pos, R, turn, col=WH, w=15, p=1., spokes=6, seed=11):
    """a pulley wheel seen from the front: double rim, spokes, hub. turn in radians"""
    pos = np.asarray(pos, float); q = lambda r, a: pos + (r * math.cos(a), 0, r * math.sin(a)); ring = lambda r, n=40: [q(r, a + turn) for a in np.linspace(math.pi / 2, math.pi / 2 - 2 * math.pi, n)]
    if p > .5: c.fill(c.px(ring(R)))
    c.path(ring(R), col, w, cl(p * 1.6), seed=seed); c.path(ring(R * .8), col, w * .62, cl(p * 1.6 - .2), seed=seed + 1)
    for i in range(spokes): a = turn + i * 2 * math.pi / spokes; c.path([q(R * .2, a), q(R * .78, a)], col, w * .75, cl(p * 2 - .6 - i * .08), seed=seed + 2 + i)
    c.path(ring(R * .19, 16), col, w * .8, cl(p * 2 - .4), seed=seed + 9)
def cast(make, score, p0, sigma, n=120, seed=0):
    """shoot the same stunt n times, each a small change to the best take so far, and keep the winner: true physics that still hits its mark. make(p) -> a World that has run, p = array of whatever may vary; score(w) -> bigger is better. A take costs 0.03 to 0.2 s"""
    g = np.random.default_rng(seed); p0 = np.array(p0, float); sigma = np.broadcast_to(sigma, p0.shape); bp, bw, bs, wide_ = p0, None, -1e18, 1.
    for i in range(n):
        p = bp + (g.normal(0, 1, p0.shape) * sigma * wide_ * (g.random(p0.shape) < .5) if i else 0); w = make(p); s = score(w)
        if s > bs: bp, bw, bs, wide_ = p, w, s, min(1.5, wide_ * 1.3)
        else: wide_ = max(.15, wide_ * .97)
    print(f'{n} takes, best scores {bs:.2f}'); bw.p_ = bp; return bw
def hang(a, b, slack=1.05, n=40):
    """the true curve of a cable that is `slack` times longer than the straight way from a to b (a catenary), n points"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; h = math.hypot(d[0], d[1]); v = d[2]; L = max(slack, 1.0005) * math.sqrt(h * h + v * v); k = math.sqrt(max(1e-9, L * L - v * v)) / max(h, 1e-6); lo, hi = 1e-4, 30.
    for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if math.sinh(m) / m < k else (lo, m)
    A_ = h / (2 * m); x0 = h / 2 - A_ * math.asinh(v / (2 * A_ * math.sinh(m))); u = np.linspace(0, 1, n); z = A_ * (np.cosh((u * h - x0) / A_) - math.cosh(x0 / A_)); return np.stack([a[0] + d[0] * u, a[1] + d[1] * u, a[2] + z], 1)
def ring(x, f=3., k=5.):
    """what is left of a knock x seconds later: a swing f times a second that dies away"""; return math.exp(-k * x) * math.sin(2 * math.pi * f * x) if x > 0 else 0.
def aimed(p, q, sec, g=20., drag=0.):
    """the speed that takes a thing from p to q in `sec` seconds"""
    p, q = np.asarray(p, float), np.asarray(q, float); return tuple((q - p) / sec + np.array((0, 0, g * sec / 2)))
def skin(X, nx, nz, Q):
    """drawing Q ((x, z) in 0..1 of the rest shape) carried by a soft lattice X (nx * nz points): the ink bends with the rubber"""
    G_ = np.asarray(X, float).reshape(nx, nz, 3); Q = np.asarray(Q, float); u, v = np.clip(Q[:, 0], 0, 1) * (nx - 1), np.clip(Q[:, 1], 0, 1) * (nz - 1); i, j = np.minimum(u.astype(int), nx - 2), np.minimum(v.astype(int), nz - 2); a, b = (u - i)[:, None], (v - j)[:, None]; return (G_[i, j] * (1 - a) + G_[i + 1, j] * a) * (1 - b) + (G_[i, j + 1] * (1 - a) + G_[i + 1, j + 1] * a) * b
def fine(Q, n=60): Q = np.asarray(Q, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, Q[:, i]) for i in range(Q.shape[1])], 1)
def zoom_in(c, p, q, k): """uniform zoom of a flat set: room point p (x, z) is shown at q, k times larger"""; c.cam(pos=(p[0] - q[0] / k, 0, p[1] - q[1] / k), fov=k)
def liquid(P_, h=.17, iso=.5, cell=.035, smooth=2):
    """the skin of a crowd of liquid particles P_ (n, 3) as living closed lines (room points at their depth): blur into a field, cut it at one height, round it off. About 1.5 ms"""
    P_ = np.asarray(P_, float); P_ = P_[P_[:, 2] < 40]
    if len(P_) < 3: return []
    x0, z0 = P_[:, 0].min() - 3 * h, P_[:, 2].min() - 3 * h; w, hh = int((P_[:, 0].max() + 3 * h - x0) / cell) + 1, int((P_[:, 2].max() + 3 * h - z0) / cell) + 1
    if w * hh > 4e6: return []
    f = np.zeros((hh, w), np.float32); u, v = (P_[:, 0] - x0) / cell, (P_[:, 2] - z0) / cell; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    for di, dj, q in ((0, 0, (1 - a) * (1 - b)), (1, 0, a * (1 - b)), (0, 1, (1 - a) * b), (1, 1, a * b)): np.add.at(f, (j + dj, i + di), q)
    sg = h / cell * .62; f = cv2.GaussianBlur(f, (0, 0), sg) * 2 * math.pi * sg * sg * .62; f = cv2.resize(f, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); C, _ = cv2.findContours(np.uint8(f > iso), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); y = float(P_[:, 1].mean()); o = []
    for q in C:
        if len(q) < 14: continue
        q = q[:, 0].astype(float); k = 6 * smooth + 1; n = len(q); g = np.hanning(k + 2)[1:-1]; g /= g.sum(); e = np.take(q, np.arange(-(k // 2), n + k // 2), axis=0, mode='wrap'); q = np.stack([np.convolve(e[:, m], g, 'valid') for m in (0, 1)], 1)[::3]; q = np.r_[q, q[:1]]; o.append(np.c_[x0 + (q[:, 0] / 2 + .25) * cell, np.full(len(q), y), z0 + (q[:, 1] / 2 + .25) * cell])
    return o
def drip(c, P_, col=GRN, w=14, tint=.5, **k):
    """liquid drawn with the pen: tinted paper inside, one line round it"""
    L = liquid(P_, **k); [c.fill(c.px(q), mix(CARD, col, tint)) for q in L]; [c.path(q, col, w, seed=5 + i) for i, q in enumerate(L)]
def paper_at(G_, u, v):
    """points on a bent sheet (nu, nv, 3) at u, v in 0..1, smooth between the grid"""
    nu, nv = G_.shape[:2]; u, v = np.clip(np.asarray(u, float), 0, 1) * (nu - 1), np.clip(np.asarray(v, float), 0, 1) * (nv - 1)
    def w_(x, n): i = np.clip(np.floor(x).astype(int), 0, n - 2); f = x - i; I = np.clip(np.stack([i - 1, i, i + 1, i + 2]), 0, n - 1); return I, np.stack([-.5 * f + f * f - .5 * f ** 3, 1 - 2.5 * f * f + 1.5 * f ** 3, .5 * f + 2 * f * f - 1.5 * f ** 3, -.5 * f * f + .5 * f ** 3])
    I, a = w_(u, nu); J, b = w_(v, nv); return sum((a[i] * b[j])[:, None] * G_[I[i], J[j]] for i in range(4) for j in range(4))
def _loop(n=9): e = np.linspace(0, 1, n); return np.r_[e, np.ones(n - 1), e[::-1][1:], np.zeros(n - 1)], np.r_[np.zeros(n), e[1:], np.ones(n - 1), e[::-1][1:]]
def letter(c, G_, col=WH, w=14, v1=1., tint=0., seed=0, flap=True):
    """an envelope as a bent sheet of paper: edge, flap, and the fold of its silhouette. v1 < 1 shows only the part that is already through"""
    u, v = _loop(); q = c.px(paper_at(G_, u, v * v1)); c.fill(q, mix(CARD, col, tint * .35)); k = float(np.clip(D / (np.asarray(G_)[..., 1].mean() - c.cp[1]) * c.cf, .2, 2)); c.pen(q, col, w * k, 1, seed)
    if flap and v1 > .62: n = 12; e = np.linspace(0, 1, n); c.pen(c.px(paper_at(G_, np.r_[e * .5, .5 + e[1:] * .5], np.r_[e * .56, .56 - e[1:] * .56])), col, w * k * .8, 1, seed + 1)
_PN = {}
def pinch(T):
    """where his thumb and first finger hold something (left hand in the picture), steadied, in room points; None when that hand is not seen. A drawn line can really be held, and really be pulled"""
    if 'p' not in _PN: _PN['p'] = np.concatenate([np.load(f'{LF}/hands_{k}.npz')['p'] for k in range(4)])
    f = M.SRCF(T); f0 = M.CLIP0(T); Q, K_ = [], []
    for k in range(-3, 4):
        if f + k < f0 or f + k >= len(_PN['p']): continue
        q = _PN['p'][f + k][:, [4, 8]].mean(1); q = q[np.isfinite(q[:, 0])]
        if len(q) and q[:, 0].min() < 1500: Q.append(q[q[:, 0].argmin()]); K_.append(math.exp(-k * k / 3.))
    if not Q or abs(np.average(np.arange(len(K_)), weights=K_) - (len(K_) - 1) / 2) > 1.2: return None
    x, y = np.average(Q, 0, K_); v = M.VIEW(T); return M.at(v[0, 0] * x + v[0, 2], v[1, 1] * y + v[1, 2])
