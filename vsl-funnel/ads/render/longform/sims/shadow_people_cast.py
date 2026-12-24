"""The cast of ../../lab/shadow_people.py: people in business clothes as skinned bodies, small enough to be posed and thrown on a wall in a few milliseconds.
    python3 shadow_people_cast.py            -> $LF/sims/shadow_people.npz   (one file, all characters)
Body, morphs, skeleton and weights come from MakeHuman (CC0, "MakeHuman core assets"), fetched once into $LF/sims/mh. The clothes, hair, glasses and shoes are made here: a shadow is only its outline, so a jacket is the body with square shoulders, a straight waist and a hem that stands off."""
import io, json, os, subprocess as sp, sys, zipfile
import numpy as np
LF = os.environ['LF']; D = LF + '/sims/mh'; RAW = 'https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/'
def fetch():
    os.makedirs(D, exist_ok=True)
    for p in ('3dobjs/base.obj', 'rigs/default.mhskel', 'rigs/default_weights.mhw'):
        o = f'{D}/{os.path.basename(p)}'; os.path.exists(o) or sp.run(['curl', '-sf', '-m', '90', '-o', o, RAW + p], check=True)
    if not os.path.exists(D + '/targets.npz'):
        sp.run([sys.executable, '-m', 'pip', 'download', '-q', '--no-deps', '-d', D, 'makehuman==1.3.2'], check=True); w = [f for f in os.listdir(D) if f.endswith('.whl')][0]; open(D + '/targets.npz', 'wb').write(zipfile.ZipFile(f'{D}/{w}').read('makehuman/data/targets.npz')); os.remove(f'{D}/{w}')
def obj():
    V, F, g = [], [], ''
    for l in open(D + '/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f ') and g == 'body': F.append([int(x.split('/')[0]) - 1 for x in l.split()[1:]])
    return np.array(V), F
# our bones: name -> (joint at its root, joint at its tip, the rig's bones that belong to it)
B = [('hips', 'root____head', 'spine05____head', ['root', 'pelvis.L', 'pelvis.R', 'spine05']), ('waist', 'spine04____head', 'spine02____head', ['spine04', 'spine03']), ('chest', 'spine02____head', 'neck01____head', ['spine02', 'spine01', 'breast.L', 'breast.R']), ('neck', 'neck01____head', 'head____head', ['neck01', 'neck02']), ('head', 'head____head', 'head____tail', ['neck03', 'head'])]
for s in 'LR':
    B += [('clav' + s, f'clavicle.{s}____head', f'upperarm01.{s}____head', [f'clavicle.{s}', f'shoulder01.{s}']), ('uarm' + s, f'upperarm01.{s}____head', f'lowerarm01.{s}____head', [f'upperarm01.{s}', f'upperarm02.{s}']), ('farm' + s, f'lowerarm01.{s}____head', f'wrist.{s}____head', [f'lowerarm01.{s}', f'lowerarm02.{s}']), ('hand' + s, f'wrist.{s}____head', f'finger3-1.{s}____head', [f'wrist.{s}'] + [f'metacarpal{i}.{s}' for i in (1, 2, 3, 4)])]
    B += [(f'f{k}{j}{s}', f'finger{k}-{j}.{s}____head', f'finger{k}-{j}.{s}____tail', [f'finger{k}-{j}.{s}']) for k in (1, 2, 3, 4, 5) for j in (1, 2, 3)]
    B += [('thigh' + s, f'upperleg01.{s}____head', f'lowerleg01.{s}____head', [f'upperleg01.{s}', f'upperleg02.{s}']), ('shin' + s, f'lowerleg01.{s}____head', f'foot.{s}____head', [f'lowerleg01.{s}', f'lowerleg02.{s}']), ('foot' + s, f'foot.{s}____head', f'foot.{s}____tail', [f'foot.{s}'])]
NAMES = [b[0] for b in B]; IX = {n: i for i, n in enumerate(NAMES)}
def weights(n, rig):
    own = {}
    for i, b in enumerate(B): own.update({r: i for r in b[3]})
    def up(b):
        while b not in own:
            b = rig['bones'][b]['parent']
        return own[b]
    W = np.zeros((n, len(B)), np.float32)
    for b, q in json.load(open(D + '/default_weights.mhw'))['weights'].items():
        i = IX['foot' + b[-1]] if b.startswith('toe') else up(b)
        for v, w in q: W[v, i] += w
    return W
def morph(V, T, sex, muscle='averagemuscle', weight='averageweight', age='young', height=0., extra=()):
    V = V.copy()
    def add(k, a=1.):
        k = 'targets/' + k; V[T[k + '.index'].astype(int)] += T[k + '.vector'].astype(np.float64) * 1e-3 * a
    for r in ('african', 'asian', 'caucasian'): add(f'macrodetails/{r}-{sex}-{age}', 1 / 3)
    for w, a in (weight if isinstance(weight, dict) else {weight: 1.}).items():
        add(f'macrodetails/universal-{sex}-{age}-{muscle}-{w}', a)
        if height: add(f"macrodetails/height/{sex}-{age}-{muscle}-{w}-{'max' if height > 0 else 'min'}height", abs(height) * a)
    for k, a in extra: add(k, a)
    return V
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def normals(V, F):
    N = np.zeros_like(V)
    for q in (np.array([f for f in F if len(f) == 4]),): n = np.cross(V[q[:, 2]] - V[q[:, 0]], V[q[:, 3]] - V[q[:, 1]]); [np.add.at(N, q[:, i], n) for i in range(4)]
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
def hull(P):
    from scipy.spatial import ConvexHull; h = ConvexHull(P); return h.simplices
def dress(V, F, W, J, sex, cut):
    """clothes = the body pushed out, trousers as straight tubes. cut: jacket (thickness, dm), trouser (radius at thigh, knee, hem), shoulder"""
    N = normals(V, F); w_ = lambda *k: W[:, [IX[q] for q in k]].sum(1); body = w_('hips', 'waist', 'chest'); arm = w_('uarmL', 'uarmR', 'farmL', 'farmR'); cl = w_('clavL', 'clavR'); leg = w_('thighL', 'thighR', 'shinL', 'shinR'); t = cut['jacket']; O = V + N * ((body + cl) * t + arm * t * cut.get('sleeve', .9))[:, None]
    sh = (J['uarmL'][1] + J['uarmR'][1]) / 2; d = np.minimum(np.linalg.norm(V - J['uarmL'], axis=1), np.linalg.norm(V - J['uarmR'], axis=1)); pad = np.exp(-(d / .8) ** 2) * (body + cl + arm).clip(0, 1) * cut.get('shoulder', .1); O[:, 1] += pad * sm(V[:, 1], sh - .2, sh + .5); O[:, 0] += np.sign(V[:, 0]) * pad * .4
    r3 = cut['trouser']
    for s in 'LR':
        a, k, f = J['thigh' + s], J['shin' + s], J['foot' + s]; i = np.nonzero((W[:, IX['thigh' + s]] + W[:, IX['shin' + s]]) > .3)[0]; y = V[i, 1]; u = np.interp(y, (f[1], k[1], a[1]), (0, .5, 1.)); ax = np.stack([np.interp(y, (f[1], k[1], a[1]), (f[q], k[q], a[q])) for q in (0, 1, 2)], 1); ax[:, 1] = y; ax[:, 2] += np.interp(u, (0, .25, .5, .8, 1), (-.05, -.22, -.02, .1, .1)); r = V[i] - ax; l = np.hypot(r[:, 0], r[:, 2]) + 1e-6; R = np.interp(u, (0, .5, .85, 1), (r3[2], r3[1], r3[0], r3[0])); go = sm(u, 1.0, .72); n = np.maximum(l + .06, R) / l; O[i] = np.where((leg[i] > .5)[:, None], ax + r * (1 + (n - 1) * go)[:, None] * (1, 0, 1) , O[i])
    return O
def skirt(O, W, J, cut):
    """the jacket's body: rings from the armpits to the hem that hang straight down from whatever sticks out above them -> verts, tris, weights"""
    w_ = lambda *k: W[:, [IX[q] for q in k]].sum(1); use = (w_('hips', 'waist', 'chest', 'thighL', 'thighR') > .6); P = O[use]; top = J['uarmL'][1] - 1.15; hem = J['thighL'][1] - cut.get('hem', 1.2); Y = np.linspace(top, hem, 22); th = np.arange(36) * 2 * np.pi / 36; D_ = np.stack([np.cos(th), np.sin(th)], 1); c0 = np.array((0, (J['waist'][2] + J['hips'][2]) / 2 + .1)); R = []
    for y in Y:
        q = P[np.abs(P[:, 1] - y) < .22][:, [0, 2]] - c0; R.append((q @ D_.T).max(0) + .03)
    R = np.array(R)
    for i in range(1, len(R)): R[i] = np.maximum(R[i], R[i - 1] - cut.get('taper', .035))
    k = np.linspace(0, 1, len(R))[:, None]; R = R * (.86 + .14 * np.clip(k / .2, 0, 1) ** .6) * (1 - .5 * np.sin(np.pi * np.clip(k * 1.6, 0, 1)) * cut.get('waist', .04)); X = []
    for i, y in enumerate(Y):                                              # support function -> outline
        h = np.r_[R[i, -1], R[i], R[i, 0]]; dh = (h[2:] - h[:-2]) / (2 * th[1]); x = R[i] * np.cos(th) - dh * np.sin(th); z = R[i] * np.sin(th) + dh * np.cos(th); X.append(np.stack([x + c0[0], np.full(36, y), z + c0[1]], 1))
    n = 36; T = [q for i in range(len(Y) - 1) for j in range(n) for q in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + j), (i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))]; X = np.concatenate(X); w = np.zeros((len(X), len(B)), np.float32); y = X[:, 1]; a = sm(y, J['waist'][1] + .2, J['chest'][1] + .9); b = sm(y, J['hips'][1] - .4, J['waist'][1] + .4) * (1 - a); lo = 1 - a - b; sw = .38 * sm(y, J['thighL'][1] + .2, hem); left = sm(X[:, 0], -.6, .6); w[:, IX['chest']] = a; w[:, IX['waist']] = b; w[:, IX['hips']] = lo * (1 - sw); w[:, IX['thighL']] = lo * sw * left; w[:, IX['thighR']] = lo * sw * (1 - left); return X, np.array(T), w
def tube(P, r, n=8, close=True):
    """a thin round wire through the points P -> verts, tris"""
    P = np.asarray(P, float); V, T = [], []; m = len(P)
    for i in range(m):
        a = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; a = a / (np.linalg.norm(a) + 1e-9); u = np.cross(a, (0, 1, .01) if abs(a[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(a, u); V += [P[i] + r * (np.cos(k) * u + np.sin(k) * v) for k in np.arange(n) * 2 * np.pi / n]
    for i in range(m - 1):
        for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; T += [(a, b, a + n), (b, b + n, a + n)]
    return np.array(V), np.array(T)
def build(name, sex, cut, hair, glasses=False, heel=.12, **mo):
    V0, F = obj(); T = np.load(D + '/targets.npz'); rig = json.load(open(D + '/default.mhskel')); V = morph(V0, T, sex, **mo); J_ = {k: V[np.array(i)].mean(0) for k, i in rig['joints'].items()}
    HD = np.array([J_[b[1]] for b in B]); TL = np.array([J_[b[2]] for b in B]); J = {b[0]: HD[i] for i, b in enumerate(B)}; W = weights(len(V), rig); used = np.unique(np.concatenate([np.array(f) for f in F])); O = dress(V, F, W, J, sex, cut); skin = W[:, [IX['head']] + [i for i, n in enumerate(NAMES) if n.startswith(('hand', 'f1', 'f2', 'f3', 'f4', 'f5'))]].sum(1) + W[:, IX['neck']]; k = np.clip(skin, 0, 1)[:, None]; P = V * k + O * (1 - k)
    foot = W[:, [IX['footL'], IX['footR']]].max(1) > .5; tri = []
    for f in F:
        if foot[f].all(): continue
        tri += [(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else [tuple(f)]
    X, TR, WW = [P], [np.array(tri)], [W]; n = len(P)
    def part(v, t, bone):
        nonlocal n; w = np.zeros((len(v), len(B)), np.float32); w[:, IX[bone]] = 1; X.append(np.asarray(v, float)); TR.append(np.asarray(t) + n); WW.append(w); n += len(v)
    floor = V[used, 1].min(); v_, t_, w_ = skirt(P, W, J, cut); X.append(v_); TR.append(t_ + n); WW.append(w_); n += len(v_)
    for s in 'LR':                                                          # shoes: the wrapped foot with a flat sole, a heel and a longer toe
        q = V[W[:, IX['foot' + s]] > .35]; q = q[q[:, 1] < floor + 1.35]; c = q.mean(0); z1, z0 = q[:, 2].max(), q[:, 2].min(); q = q.copy(); q[:, 0] = c[0] + (q[:, 0] - c[0]) * 1.06; q[:, 2] = np.where(q[:, 2] > c[2], q[:, 2] + (q[:, 2] - c[2]) / (z1 - c[2]) * .22, q[:, 2] - .06); lo = q[q[:, 1] < floor + .3].copy(); lo[:, 1] = floor - .1; toe = q[:, 2] > c[2] - .2
        a = q[toe | (q[:, 1] < floor + .7)]; b = lo[lo[:, 2] > c[2] - .1]; up_ = np.r_[a, b]; part(up_, hull(up_), 'foot' + s); back_ = np.r_[q[~toe], lo[lo[:, 2] < z0 + .62]]; h2 = back_.copy(); part(h2, hull(h2), 'foot' + s)
    # hair: a shell pushed out from the scalp, shaped by a function of where on the skull it is
    hw = W[:, IX['head']] > .6; ec = V[hw]; top = ec[:, 1].max(); hx = J['head']; eye = V0.shape and (J_['l-eye____head'] if 'l-eye____head' in J_ else J_['eye.L____head']); fz = ec[:, 2].max(); bz = ec[:, 2].min(); Nn = normals(V, F); ht = top - eye[1]; mid = (fz + bz) / 2
    u = np.stack([(V[:, 0]) / 1., (V[:, 1] - eye[1]) / ht, (V[:, 2] - mid) / ((fz - bz) / 2)], 1); a = hair(u) * hw                                                         # u: x side (dm), y 0 = eyes .. 1 = crown, z -1 back .. 1 forehead
    P[:] = P + Nn * a[:, None] * (hw & (a > 0))[:, None]
    if name == 'ada':                                                       # a bun, worn high at the back
        c = np.array((0, top - .28, bz + .02)); g = np.random.default_rng(1).normal(size=(160, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); part(c + g * (.52, .50, .50), hull(g), 'head')
    if glasses:
        for sx, s in ((1, 'L'), (-1, 'R')):
            e = J_[f'eye.{s}____head'] if f'eye.{s}____head' in J_ else np.array((sx * abs(eye[0]), eye[1], eye[2])); c = np.array((e[0] * 1.04, e[1] - .03, fz - .16)); a_ = np.linspace(0, 2 * np.pi, 21); part(*tube([c + (.27 * np.cos(q), .23 * np.sin(q), -.10 * abs(np.cos(q)) * (sx * np.cos(q) > 0)) for q in a_], .035), 'head'); part(*tube([c + (sx * .27, .04, -.08), (sx * .80, c[1] + .06, mid + .1), (sx * .80, c[1] - .1, mid - .25)], .035), 'head')
        part(*tube([(-.08, eye[1] + .0, fz - .06), (.08, eye[1] + .0, fz - .06)], .035), 'head')
    P = np.concatenate(X); TR = np.concatenate(TR); W = np.concatenate(WW); use = np.unique(TR); re = np.full(len(P), -1); re[use] = np.arange(len(use)); P, W, TR = P[use], W[use], re[TR]
    i4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, i4, 1); w4 /= w4.sum(1, keepdims=True) + 1e-9; y0 = floor - .1; mv = np.array((0, -y0, 0)); s = .1
    print(f'{name:8s} {len(P)} points {len(TR)} triangles, {(top - y0) * s:.2f} m tall'); return {f'{name}_v': np.float32((P + mv) * s), f'{name}_f': np.int32(TR), f'{name}_i': np.uint8(i4), f'{name}_w': np.float32(w4), f'{name}_h': np.float32((HD + mv) * s), f'{name}_t': np.float32((TL + mv) * s)}
# ---- hair, as thickness in dm on the skull (x side, y 0 eyes..1 crown, z -1 back..1 forehead)
cap = lambda u, side=.02, front=.52: sm(u[:, 1], side - .25, side + .1) * (1 - sm(u[:, 2], .55, .75) * (1 - sm(u[:, 1], front, front + .16)))        # where hair grows: not on the face
short = lambda u: cap(u) * (.06 + .16 * sm(u[:, 1], .35, .95)) + cap(u) * sm(u[:, 1], .6, .95) * sm(u[:, 2], -.2, .7) * (.16 + .05 * u[:, 0].clip(-1, 1))        # short, brushed up to one side
slick = lambda u: cap(u, -.1) * (.05 + .06 * sm(u[:, 1], .3, .9)) + cap(u, -.35) * np.exp(-((u[:, 2] + .95) / .35) ** 2) * .16                      # combed back, a little long in the neck
bald = lambda u: cap(u, -.15) * (.10 * np.exp(-((u[:, 1] - .12) / .26) ** 2)) * (u[:, 2] < .45)                                                    # a ring of hair
tied = lambda u: cap(u, -.15) * (.07 + .05 * sm(u[:, 1], .5, 1.))
mop = lambda u: cap(u) * (.12 + .20 * sm(u[:, 1], .3, .9)) * (1 + .22 * np.sin(u[:, 0] * 7 + u[:, 2] * 5) * sm(u[:, 1], .2, .7))
CAST = dict(
 max=dict(sex='male', muscle='averagemuscle', weight='averageweight', height=.10, hair=short, cut=dict(jacket=.10, trouser=(1.0, .84, .86), shoulder=.14, hem=1.15, waist=.03)),
 ada=dict(sex='female', muscle='averagemuscle', weight='averageweight', height=.14, hair=tied, cut=dict(jacket=.07, trouser=(.86, .66, .60), shoulder=.08, hem=.75, waist=.10, taper=.06)),
 leo=dict(sex='male', muscle='averagemuscle', weight=dict(minweight=.6, averageweight=.4), height=.16, hair=slick, cut=dict(jacket=.09, trouser=(.90, .78, .80), shoulder=.12, hem=1.35, waist=.05)),
 fin=dict(sex='male', muscle='averagemuscle', weight=dict(averageweight=.45, maxweight=.55), height=-.22, hair=bald, glasses=True, cut=dict(jacket=.08, trouser=(1.05, .86, .84), shoulder=.08, hem=.95, waist=.0)),
 you=dict(sex='male', muscle='averagemuscle', weight='averageweight', height=.0, hair=mop, cut=dict(jacket=.09, trouser=(.98, .82, .82), shoulder=.0, hem=.45, waist=.02, taper=.02)))
if __name__ == '__main__':
    fetch(); o = {'bones': np.array(NAMES)}
    for n, k in CAST.items(): o.update(build(n, **k))
    np.savez_compressed(LF + '/sims/shadow_people.npz', **o)
