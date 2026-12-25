"""The things of coverlet.py that are not cloth: big bare feet, night cap, bed, pillow, shop with needles, coin, stop watch, plaster. Points in numpy (so any pose can be drawn), topology once from Blender.
    $BPY coverlet_parts.py        -> $LF/sims/bi_cv_*.npz"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../../lab']
from giant_ink_parts import curve, rings, egg, tube, tip, rx, ry, rz, V3, pi
NU, NV = 49, 113
# ---- the foot: sole towards us (-y), heel at z = 0, toes up; made for the foot on the right of the picture (big toe on the inside = left)
TOES = [(-.30, 1.50, .215, .50, .10), (-.045, 1.56, .135, .36, .02), (.13, 1.50, .125, .32, -.05), (.285, 1.40, .115, .28, -.13), (.42, 1.27, .105, .24, -.24)]      # x, z of the root, radius, length, lean
def foot(side=1, curl=(0,) * 5, fan=0.):
    """side 1 = right of the picture. curl per toe: > 0 bends away from us (toes up), < 0 toward us. fan spreads them -> [(part, points)]"""
    q = curve(V3(.05, .06, -.02, .34, .26, .28, .05, .32, .35, .36, .28, .32, .355, .36, .55, .36, .33, .30, .85, .36, .40, .25, 1.12, .34, .47, .225, 1.34, .33, .46, .20, 1.50, .33, .36, .15, 1.60, .33, .06, .05, 1.63, .33).reshape(-1, 4), 26); o = []
    B = rings(q, 28, 2.25); z = B[:, 2]; B[:, 0] += .07 * np.sin(np.clip((z - .1) / 1.3, 0, 1) * pi) - .02; B[:, 0] -= .10 * np.clip((z - .9) / .6, 0, 1) * (B[:, 0] > .15) * 0; B[:, 2] -= .20 * np.clip(B[:, 0] / .45, 0, 1) * np.clip((z - .9) / .5, 0, 1); o.append(('sole', B))
    for i, (x, zz, r, l, lean) in enumerate(TOES):
        a = curl[i]; t = lean * -1 + fan * (i - 1) * .10; P = [V3(x, .30, zz - .20), V3(x, .30, zz)]; d0 = V3(math.sin(t), math.sin(a) * .6, math.cos(t) * math.cos(a * .6)); d1 = V3(math.sin(t), math.sin(a * 1.5) * .8, math.cos(t) * math.cos(a * 1.3)); P += [P[-1] + d0 * l * .5, P[-1] + d0 * l * .5 + d1 * l * .5]
        n = 18; u = np.linspace(0, 1, n); R = r * np.interp(u, (0, .35, .55, .80, 1), (.92, .86, .92, 1.05, .9)); e = np.clip((u - .80) / .20, 0, 1); R = R * np.sqrt(np.maximum(1 - e ** 2, .0012)); o.append((f'toe{i}', tube(curve(P, n), R, 16, up=(1, 0, 0))))
    o.append(('shin', tube(curve([V3(0, .30, .34), V3(0, .7, .36), V3(-.02, 1.7, .42), V3(-.08, 3.4, .50)], 16), np.interp(np.linspace(0, 1, 16), (0, .15, .5, 1), (.30, .27, .30, .30)), 20)))
    f = lambda x, z: _on(B, x, z)
    a = np.linspace(0, 1, 14); o.append(('l_ball', f(-.34 + .62 * a, 1.13 - .16 * np.sin(a * pi * .9) + .10 * a))); o.append(('l_heel', f(-.22 + .46 * a, .52 + .07 * np.sin(a * pi)))); o.append(('l_arch', f(-.17 + .02 * a - .05 * np.sin(a * pi), .66 + .26 * a)))
    return [(n, P * V3(side, 1, 1)) for n, P in o]
def _on(B, x, z):
    """on the sole, a hair in front of it"""
    G = B.reshape(-1, 28, 3); o = []
    for X, Z in zip(x, z):
        R = np.array([[np.interp(Z, G[:, j, 2], G[:, j, k]) for k in range(3)] for j in range(28)]); R = R[R[:, 1] < .35]; i = np.argsort(R[:, 0]); o.append((X, np.interp(X, R[i, 0], R[i, 1]) - .02, Z))
    return np.array(o)
# ---- night cap: worn on a head (head space: 0 = his eyes, looks along -y, z up), its tip hangs to one side
def cap(swing=0., side=1.):
    """a long striped night cap with a tassel (a roll of fur and a ball would be Father Christmas)"""
    C = curve([V3(0, .02, .40), V3(0, .05, .8), V3(.04 * side, .12, 1.32), V3(.40 * side, .2 + swing * .3, 1.86), V3(1.02 * side, .25 + swing * .6, 1.80), V3(1.50 * side, .2 + swing, 1.18), V3(1.62 * side, .15 + swing * 1.2, .45)], 30); r = np.interp(np.linspace(0, 1, 30), (0, .10, .25, .45, .7, .9, 1), (1.10, 1.08, .94, .66, .38, .20, .10)); T = tube(C, r, 30, up=(0, 1, 0)); G = T.reshape(30, 30, 3)
    band = rings(curve([(1.04, 1.0, .33, 0), (1.12, 1.08, .34, 0), (1.13, 1.09, .42, 0), (1.12, 1.08, .52, 0), (1.04, 1.0, .53, 0)], 10), 40); band[:, 1] += .02; tas = rings(curve([(.02, .02, 0, 0), (.09, .09, -.03, 0), (.10, .10, -.14, 0), (.15, .15, -.34, 0), (.19, .19, -.52, 0), (.02, .02, -.53, 0)], 11), 18) + C[-1] + V3(0, 0, .06)
    o = [('cone', T), ('band', band), ('pom', tas)]
    for j, i in enumerate((6, 10, 14, 18, 22, 26)): c = G[i].mean(0); o.append((f'l_ring{j}', np.r_[G[i], G[i][:1]] * 1.0 + (np.r_[G[i], G[i][:1]] - c) * .02))
    return o
def must(lift=0.):
    """a thin waxed moustache whose ends curl up: two thin horns, one bold curl each"""
    from giant_ink_parts import onhead; o = []
    for s, n in ((-1, 'r'), (1, 'l')):
        C = curve([onhead(s * .03, -.45, .13), onhead(s * .26, -.50, .19), onhead(s * .55, -.55, .17), onhead(s * .86, -.47 + .05 * lift, .14), onhead(s * .98, -.30 + .08 * lift, .14) + V3(s * .20, 0, 0), onhead(s * .98, -.05 + .10 * lift, .14) + V3(s * .16, 0, 0), onhead(s * .90, .02 + .10 * lift, .16), onhead(s * .84, -.10 + .10 * lift, .18)], 34); o.append((f'horn_{n}', tube(C, np.interp(np.linspace(0, 1, 34), (0, .1, .3, .55, .8, 1), (.04, .085, .088, .065, .05, .035)), 10)))
    return o
def monocle():
    """ring and cord, head space"""
    from giant_ink_parts import onhead; a = np.linspace(0, 2 * pi, 40); e = onhead(-.345, .09, .24)[None] + np.stack([.35 * np.cos(a), 0 * a, .37 * np.sin(a)], 1); u = np.linspace(0, 1, 16)[:, None]; p, q, r = V3(-.695, e[20, 1], .06), V3(-1.05, -.60, -.35), V3(-1.02, -.45, -.80); return e, (1 - u) ** 2 * p + 2 * u * (1 - u) * q + u * u * r
def grid(n, m, closed=True): F_ = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m if closed else m - 1)]; return F_ + ([tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))] if closed else [])
def round_box(w, d, h, p=6., n=13, m=56):
    """a cushion: half sizes w, d, h"""; u = np.linspace(-1, 1, n); s = (1 - np.abs(u) ** p) ** (1 / p); s = np.maximum(s, .02); return rings(np.stack([w * (1 - .16 * (1 - s)), d * (1 - .16 * (1 - s)), u * h, 0 * u], 1) * V3(1, 1, 1, 1) if 0 else np.stack([w * np.maximum(.86 + .14 * s, .0) * (np.abs(u) < 1) + .02 * (np.abs(u) >= 1), d * (.94 + .06 * s) * (np.abs(u) < 1) + .02 * (np.abs(u) >= 1), u * h, 0 * u], 1), m, 7.)
HOLES = [(.47, .20, .075), (.22, .40, .07), (.76, .46, .085), (.42, .60, .10), (.84, .76, .06), (.16, .80, .065), (.60, .84, .055)]      # across, along, radius (of the width)
def moth(i, L, wide, n=26):
    """hole i as a ragged round in the cloth: (n + 1, 2) = across, along (0..1), its middle last"""
    x, y, r = HOLES[i]; a = np.arange(n) * 2 * pi / n; k = r * (1 + .10 * np.sin(a * 3 + i * 2) + .06 * np.sin(a * 7 + i)); return np.r_[np.stack([x + k * np.cos(a), y + k * np.sin(a) * wide / L], 1), [(x, y)]]
if __name__ == '__main__':
    ft = foot(); cp = cap(); mu = must()
    from blend_ink_make import *
    def out(name, parts, m, w={}, wires=()):
        new(); O = []
        for n, V in parts:
            if n in wires or n.startswith('l_'): O.append(wire(n, [V], k=w.get(n, .6 if 'ring' in n else .8), lod=0.)); continue
            k = m[n.rstrip('0123456789')]; O.append(mesh(n, V, grid(len(V) // k, k), crease=180, k=w.get(n.rstrip('0123456789'), 1.)))
        export(name, O)
    out('cv_foot', ft, dict(sole=28, toe=16, shin=20)); out('cv_cap', cp, dict(cone=30, band=40, pom=18))
    V = [(x, y, 0) for y in np.linspace(0, -9.6, NV) for x in np.linspace(-3.7, 3.7, NU)]; 
    import types; sys.modules['numba'] = types.SimpleNamespace(njit=lambda **k: lambda f: f); import coverlet as C      # (Blender's Python has no numba and needs none)
    for L in (.6, 1., 1.5): new(); O = [mesh('cloth', V, grid(NV, NU, False), crease=180, k=1.)]; O += [wire(f'stripe{i:02d}', [[(x, 0, i) for x in np.linspace(-3, 3, NU)]], k=.8 if i == 0 else .5, lod=.0) for i, v in enumerate(C.stripes(L))]; export(f'cv_b{round(L * 100)}', O)
    new(); O = []
    for i in range(len(HOLES)): q = moth(i, C.TALL, C.WIDE); O.append(mesh(f'moth{i}', [(x * 7, -y * 9, 0) for x, y in q], [(j, (j + 1) % 26, 26) for j in range(26)], crease=180, k=1.))
    export('cv_moths', O)
    new(); th = np.linspace(0, 2 * pi, 30, endpoint=False); O = [mesh(n, [(r * math.cos(a), .62 + r * math.sin(a), z) for a in th], [tuple(range(30))], crease=180, k=k) for n, r, z, k in (('ring', .52, .03, 1.), ('hole', .36, .045, .8))]; export('cv_plug', O)
    new(); export('cv_must', [mesh(n, V, grid(len(V) // 10, 10), crease=180, k=.5) for n, V in mu])
    new(); export('cv_monocle', [wire('ring', [monocle()[0]], k=.8, lod=0.), wire('cord', [monocle()[1]], k=.45, lod=0.)])
    new(); B_ = round_box(3.05, 5.75, .52); mesh('mattress', B_ + np.array((0, 5.15, -.53)), grid(13, 56), crease=180); export('cv_mattress')
    new(); P_ = round_box(2.3, 1.15, .42, 3.); mesh('pillow', P_ + np.array((0, 9.5, .30)), grid(13, 56), crease=180); export('cv_pillow')
