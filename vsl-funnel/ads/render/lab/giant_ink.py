"""GIANT INK (second draft: the still)"""
import contextlib, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE + '/../longform', HERE + '/../longform/sims']
import numpy as np, cv2
import motion as M, blend_ink as B, giant_ink_parts as P
from motion import ease, lerp, cl, WH, GRN, RED, CARD
def verts(name, parts): m = B.model(name); d = dict(parts); return np.concatenate([d[n] for n in m.names])
def items(R, pos=(0, 0, 0), yaw=0., scale=1., rot=None, paper=None, white=(400, 405, 405), dim=1., p=1., hide=(), only=None, seed=3):
    """his three layers for one blend_ink draw call: dark cloth and skin, white (eyes, moustache, linen), loose pen lines"""
    lid = R['q']['lid']; hide = set(hide) | (set() if R['q'].get('mono') else {'mono'})
    for j, n in enumerate('rl'): hide |= {f'{k}_{n}' for k in ('eye', 'pupil', 'lid')} if lid[j] > .9 else {f'shut_{n}'} | ({f'lid_{n}'} if lid[j] < .03 else set())
    kw = dict(pos=pos, rot=rot if rot is not None else (0, 0, yaw), scale=scale, dim=dim, p=p, seed=seed); dk = CARD if paper is None else paper; out = []
    for g, k in (('dark', dict(paper=paper, pc={k: dk for k in ('tie', 'knot', 'pupil_l', 'pupil_r')})), ('white', dict(paper=white)), ('line', {})):
        n = 'gi_' + g; h = hide if only is None else set(hide) | {q for q in B.model(n).names if not only(q)}
        out.append(B.item(n, verts=verts(n, R[g]), hide=h, **k, **kw))
    return out
# ---------------------------------------------------------------- the real sky
LO, HI = 242., 262.
def score(im): x = im.astype(np.float32); return x @ np.float32((.114, .587, .299)) + .8 * (x[..., 0] - x[..., 2])
def sky(im, lo=LO, hi=HI): u = np.clip((score(im) - lo) / (hi - lo), 0, 1); return u * u * (3 - 2 * u)
DUSK = [(-20, (150, 178, 205)), (0, (150, 172, 200)), (6, (158, 152, 156)), (14, (140, 112, 92)), (26, (104, 74, 48)), (42, (66, 43, 26)), (62, (36, 23, 14)), (90, (24, 15, 9))]
def dusk(el): e = [a for a, _ in DUSK]; return np.stack([np.interp(el, e, [c[k] for _, c in DUSK]) for k in range(3)], -1).astype(np.float32)
