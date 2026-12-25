"""The investor (elegant, greedy, funny) on the rig of the banker in giant_ink_parts.py: longer face, slick hair, thin moustache, monocle, a napkin that ties itself round his neck. Pure numpy, the same points in the same order in every pose; Blender builds the mesh once.
    $BPY slice_cast.py      -> $LF/sims/bi_sl_white.npz, bi_sl_dark.npz, bi_sl_line.npz        used by ../../lab/slice.py"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import giant_ink_parts as P
pi = math.pi; V3 = P.V3; smooth = P.smooth; NA, NV = 40, 9
def face(jaw=0., fat=0.):
    """his head: long, narrow, a fine chin; fat = full cheeks while he chews"""
    q = V3(.03, -1.66, .30, -1.62, .56, -1.48, .76, -1.22, .87, -.86, .92, -.44, .93, -.10, .92, .24, .88, .56, .78, .86, .52, 1.06, .03, 1.16).reshape(-1, 2); q = P.curve(q, 26); w, z = q[:, 0], q[:, 1]; w = np.maximum(w, .02) + fat * .30 * np.exp(-((z + .72) / .34) ** 2) * (w > .2); d = w * np.interp(z, (-1.6, -.5, .2), (1.0, 1.0, 1.04)); y = np.interp(z, (-1.6, -.7, -.1), (-.12, -.05, 0)); z = z - jaw * .42 * smooth((-.5 - z) / .8); return np.stack([w, d, z, y], 1)
def hair(v, a, pad=.05):
    """a point of his hair: a = round the head (0 = the front), v = from the hairline (0) to the crown (1)"""
    v, a = np.broadcast_arrays(np.asarray(v, float), np.asarray(a, float)); b = np.abs((a + pi) % (2 * pi) - pi); z0 = np.interp(b, (0, .25, .60, .85, 1.12, 1.30, 1.55, 2.1, pi), (.66, .72, .84, .76, .50, .24, .16, .10, .05)); z = z0 + (1.12 - z0) * v; q = face(); w, d, y = (np.interp(z, q[:, 2], q[:, k]) for k in (0, 1, 3)); p = pad + (.30 * np.cos(b * .55) + .04) * np.sin(pi * np.clip(v * .62 + .12, 0, 1)) ** 1.0
    return np.stack([np.sin(a) * (w + p * .55), y - np.cos(a) * (d + p), z + p * 1.05 * smooth(v * 1.6)], -1)
N0 = dict(napkin=0., nwave=0., mono=1., bib=1.)
def investor(**kw):
    """like giant_ink_parts.banker (same pose words) plus napkin 0..1 (tied round his neck), nwave (how much it still swings)"""
    n = {k: kw.pop(k, v) for k, v in N0.items()}; keep = P.headshape; P.headshape = face
    try: R = P.banker(**{**dict(sh=.94, belly=.74, brow=(.3, .3)), **kw}); q = R['q']; H, mid = P.headframe(q); hd = lambda X: np.asarray(X, float) @ H.T + mid; on = P.onhead; must = q['must']
    finally: P.headshape = keep
    def on(x, z, off=.02):
        P.headshape = face
        try: return P.onhead(x, z, off, q['jaw'], q['fat'])
        finally: P.headshape = keep
    out = dict(dark=dict(R['dark']), white=dict(R['white']), line=dict(R['line']))
    for s, k in ((-1, 'r'), (1, 'l')):
        C = P.curve([on(s * .03, -.62, .05), on(s * .24, -.70 + .03 * must, .09), on(s * .50, -.70 + .08 * must, .08), on(s * .68, -.56 + .22 * must, .10), on(s * .66, -.40 + .28 * must, .16), on(s * .54, -.40 + .26 * must, .16)], 22); r = np.interp(np.linspace(0, 1, 22), (0, .12, .35, .7, .92, 1), (.05, .085, .085, .055, .035, .02)); out['white']['must_' + k] = hd(P.tube(C, r, 18))
        out['dark']['ear_' + k] = hd(P.egg((.10, .18, .27), 11, 16) + V3(s * .93, .08, -.16))
    be = q['belly'] * (1 + .02 * q['breath']); LR = P.rz(q['lean'][0]) @ P.rx(q['lean'][1]) @ P.ry(q['lean'][2]); hip = V3(0, 0, 2.7); lean = lambda X: (np.asarray(X, float) - hip) @ LR.T + hip; Z = lambda x, z, f=.035: P.onbody(x, z, q['sh'], be, f)
    D, W, L = [], [], []; a = np.arange(NA) * 2 * pi / NA; v = np.linspace(0, 1, NV); D.append(('hair', hd(hair(v[:, None], a[None]).reshape(-1, 3))))
    for i, b in enumerate((-1.25, -.55, -.62, -.10, .28, .66, 1.05)): u = np.linspace(.03 if i != 1 else .0, (.62, .95, .55, .72, .74, .70, .60)[i], 12); L.append((f'comb{i}', hd(hair(u, b + (.55 * u if i > 1 else -.45 * u if i == 0 else 0 * u), .075))))      # parted on one side, swept over
    u = np.linspace(0, 1, 17); L.append(('noseline', hd(on(np.interp(u, (0, .25, .42, .5, .58, .75, 1), (-.07, -.10, -.21, 0, .21, .12, .10)), np.interp(u, (0, .25, .42, .5, .58, .75, 1), (.02, -.24, -.42, -.52, -.42, -.32, -.27)), .12))))
    t = np.linspace(0, 2 * pi, 29); e = on(.345, .11, .0); L.append(('monocle', hd(np.stack([.36 * np.cos(t), 0 * t - .22, .38 * np.sin(t)], 1) + e))); u = np.linspace(0, 1, 14); A = e + V3(.34, -.20, -.12); B_ = V3(.98, -.35, -1.9); L.append(('cord', hd(A * (1 - u)[:, None] + B_ * u[:, None] + np.stack([.26 * np.sin(pi * u), 0 * u, -.42 * np.sin(pi * u) * (1 - u)], 1))))
    # the napkin: a square hung on one corner, tied behind the neck, two ends stand up like ears
    k = n['napkin']; sw = n['nwave']; g = np.linspace(0, 1, 11); zz = 6.42 - 3.1 * g; hw = np.interp(g, (0, .10, .30, .52, .8, 1), (.50, .66, .98, 1.02, .52, .03)); x = np.linspace(-1, 1, 9); X = hw[:, None] * x[None] + sw * .5 * (g[:, None] ** 1.6); Y = Z(np.clip(X, -1.3, 1.3), np.repeat(zz[:, None], 9, 1), .16 + .05 * np.cos(x * 7)[None] * g[:, None] + .3 * abs(sw) * g[:, None]); W.append(('bib', lean(Y.reshape(-1, 3))))
    for i, c in enumerate((-.42, .06, .48)): u = np.linspace(.12, .90, 9); h = np.interp(u, g, hw); L.append((f'fold{i}', lean(Z(np.clip(h * c * (1 + .3 * u) + sw * .5 * u ** 1.6, -1.3, 1.3), 6.42 - 3.1 * u, .22 + .3 * abs(sw) * u))))
    for s, m in ((-1, 'r'), (1, 'l')): o = V3(s * .62, .10, 6.42); tip = o + V3(s * (.72 + .1 * sw), .0, .50 - .22 * sw * s); d = tip - o; nn = V3(-d[2], 0, d[0]) / np.linalg.norm(d); W.append(('ear2_' + m, lean([o - nn * .10, o + d * .55 - nn * .27, tip - nn * .10, tip + nn * .14, o + d * .5 + nn * .20, o + nn * .10])))
    W.append(('neckband', lean(np.concatenate([np.stack([np.cos(b) * .62, .02 - np.sin(b) * .66, 6.45 + .10 * np.cos(b * 2) + dz], 1) for dz in (.10, -.10) for b in [np.linspace(pi, 0, 13)]]))))
    if k < 1:                                                                # on its way: it is a rag that is pulled up from the right and wraps
        c0 = lean([V3(1.6, -1.2, 5.2)])[0]; W = [(nme, c0 + (X_ - c0) * max(.02, k)) for nme, X_ in W]; L = [(nme, c0 + (X_ - c0) * max(.02, k)) if nme.startswith('fold') else (nme, X_) for nme, X_ in L]
    return dict(dark=list(out['dark'].items()), white=list(out['white'].items()), line=list(out['line'].items()), sdark=D, swhite=W, sline=L, q=q, n=n, inv=True)
if __name__ == '__main__':
    PARTS = investor(napkin=1.)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../lab')
    from blend_ink_make import *
    def grid(n, m, closed): return [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m if closed else m - 1)]
    new(); O = [mesh('hair', PARTS['sdark'][0][1], grid(NV, NA, True), crease=180, k=1.)]; export('sl_dark', O)
    new(); O = []
    for n, V in PARTS['swhite']: F_ = grid(11, 9, False) if n == 'bib' else grid(2, 13, False) if n == 'neckband' else [tuple(range(len(V)))]; O.append(mesh(n, V, F_, crease=180, k=.9))
    export('sl_white', O)
    new(); O = [wire(n, [V], k=.75 if n.startswith('comb') else .8 if n.startswith('fold') else 1.1 if n == 'monocle' else .7, lod=.3 if n.startswith('comb') else 0.) for n, V in PARTS['sline']]; export('sl_line', O)
