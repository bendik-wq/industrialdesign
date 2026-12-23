"""Can it be read in one second on a phone? Measures every line of drawn lettering in a reel.
    python3 lab/type_ink_read.py REEL
For each line: letter height on a phone (points, screen 390 wide; Instagram's own captions are about 21, never go under 12 for something people must read), contrast against the real room behind it (4.5 is the web standard, 7 is good), and how long it stands
complete and still, against the time it takes to read: .25 s to find it + .22 s a word (he also says the words, so .6 of that is enough when it lands on his voice). Sees Text, Surface and Blocks from type_ink and say / words / letters from motion.py. Needs env.sh; about 20 s a reel."""
import os, sys; os.environ['VERT'] = '1'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../reels_motion', HERE + '/../longform']
import cv2, numpy as np, vert, motion as M, type_ink as ti
LOG, NOW = {}, [0., None]; PT = 390 / M.W; FPS = 12
def note(text, h, box, full, col): LOG.setdefault((NOW[1], text.upper()), []).append((NOW[0], h, box, full, col))
def spy(cls, name, get):
    f = getattr(cls, name)
    def g(s, c, *a, **k):
        keep = ti.stroke; Q = []; keepb = type(c).pen
        def st(c_, q, w, col=ti.WH, p=1., p0=0., seed=0, boil=1.): Q.append((q, p > .97 and p0 < .03, col, float(np.max(w)), seed)); return keep(c_, q, w, col, p, p0, seed, boil)
        def pn(c_, q, col=ti.WH, w=14, p=1., seed=None, p0=0., wob=1.): Q.append((np.asarray(q, float), p > .97, col, w, seed)); return keepb(c_, q, col, w, p, seed, p0, wob)
        ti.stroke = st
        if cls is ti.Blocks: type(c).pen = pn
        try: r = f(s, c, *a, **k)
        finally: ti.stroke = keep; type(c).pen = keepb
        T = get(s, a); n = len(T.L)
        if Q and n:
            P = np.concatenate([q for q, *_ in Q]); on = (P[:, 0] > 0) & (P[:, 0] < M.W) & (P[:, 1] > 0) & (P[:, 1] < M.H); L = [max(cv2.minAreaRect(np.float32(q))[1]) for q, *_ in Q if len(q) > 2]; h = float(np.percentile(L, 70)) + np.median([w for *_, w, _ in Q]) if L else 0.
            note(getattr(T, 'text', ''.join(l['ch'] for l in T.L)), h, (*P.min(0), *P.max(0)), on.mean() > .93 and np.mean([f for _, f, *_ in Q]) > .9 and len({s_ // 7 for *_, s_ in Q if s_ is not None}) >= .8 * n, max((q[2] for q in Q), key=sum))
        return r
    setattr(cls, name, g)
def main(reel):
    vert.load(reel); spy(ti.Text, 'draw', lambda s, a: s); spy(ti.Surface, 'text', lambda s, a: a[0]); spy(ti.Blocks, 'draw', lambda s, a: s); w0 = M.Canvas.words
    def words(s, text, quad, p=1., col=M.WH, fit=False, e=0., z=150):
        q = np.asarray(quad, float); a, _ = M.lettering(text.upper(), z) if text else (np.zeros((1, 1)), 0); h = np.hypot(*(q[3] - q[0])); wd = np.hypot(*(q[1] - q[0])); h = min(h, wd * a.shape[0] / a.shape[1]) if fit else h; text and p > 0 and note(text, h / 1.36, (*q.min(0), *q.max(0)), p > .97 and e < .03 and q[:, 0].min() > -20 and q[:, 0].max() < M.W + 20, col); return w0(s, text, quad, p, col, fit, e, z)
    M.Canvas.words = words; im = np.zeros((480, 270, 3), np.uint8)
    for s in sorted(M.SHOTS, key=lambda s: s['t0']):
        for T in np.arange(max(0, s['t0']), s['t1'], 1 / FPS): NOW[:] = [T, s['name'] + f" {s['t0']:.0f}"]; c = M.Canvas(im, T, .125); s['fn'](c, T - s['t0'])
    keep = list(M.SHOTS); out = []
    for (sh, text), R in LOG.items():
        full = [r for r in R if r[3]]; n = len(text.split())
        if len(text) < 2 or max(r[1] for r in R) * PT < 5: continue
        pick = full or R; h = np.median([r[1] for r in pick]) * PT; T, _, b, _, col = pick[len(pick) // 2]
        M.SHOTS[:] = [dict(s, fn=lambda c, t: None) for s in keep]
        for i, f, m in vert.proxies(vert._i(T), 1): bg = vert.M.compose(*[cv2.warpAffine(z, np.float32((np.diag([.25, .25, 1.]) @ M.VIEW(T) @ np.diag([3840 / f.shape[1]] * 2 + [1.]))[:2]), (540, 960)) for z in (f, m)], T, .25)
        M.SHOTS[:] = keep; x0, y0, x1, y1 = (int(np.clip(v * .25, 0, l - 1)) for v, l in zip(b, (540, 960, 540, 960))); lum = lambda c: float((np.where(np.asarray(c, float) / 255 <= .04, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + .055) / 1.055) ** 2.4) * (.0722, .7152, .2126)).sum(-1).mean()); ratio = (lum(col) + .05) / (lum(bg[y0:y1 + 1, x0:x1 + 1]) + .05); dur = len(full) / FPS; need = .25 + .22 * n
        out.append((min(r[0] for r in R), sh, text, h, ratio, dur, need, n, len(R) / FPS))
    print(f"{'from':>6} {'line':34s} {'size pt':>7} {'contrast':>8} {'complete':>8} {'to read':>7}")
    for t, sh, text, h, ra, dur, need, n, tot in sorted(out): print(f"{t:6.1f} {text[:34]:34s} {h:7.0f} {ra:7.1f}: {dur:7.1f}s {need:6.1f}s  {'; '.join(x for x in ('small' if h < 12 else '', 'weak' if ra < 4.5 else '', 'too short even with his voice' if dur < .6 * need else 'carried by his voice' if dur < need else '') if x)}")
if __name__ == '__main__': main(sys.argv[1])
