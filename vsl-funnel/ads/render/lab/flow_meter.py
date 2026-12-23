"""How smooth is it, and exactly where is it not? Runs a reel or an act without footage (ink only, about 15 to 40 ms a frame), follows every single stroke from frame to frame, and names the second of each problem.
    python3 lab/flow_meter.py google_1000 [T0 T1] [--png OUT.png] [--json OUT.json] [--all]        a vertical reel (reels_motion/r_NAME.py)
    python3 lab/flow_meter.py act_3 [T0 T1] ...                                                    an act of the 16:9 film
From python: import flow_meter as fm; rep = fm.measure(T0, T1); print(fm.text(rep))   (after vert.load(NAME) or motion.load([...]))
WHAT THE WORDS MEAN (all lengths are pixels of the full-size frame, 200 = one unit)
  POP        ink that is suddenly there (or gone) in one frame: nothing drew it, carried it or uncovered it
  JUMP       a thing that was somewhere else one frame earlier, with no movement before or after
  STUTTER    speed goes up-down-up-down frame after frame (a rounded number, a stepped clock, two movements beating against each other)
  HARD START a big thing goes from rest to full speed in one frame. Right for something that is hit or thrown, wrong for everything else. Give it anticipation
  DEAD STOP  full speed to rest in one frame. Right for an impact (then something must react), wrong otherwise. Give it a settle
  FIGHT      three or more separate things travel at once in different directions: nobody knows where to look
  STROBE     thin ink moves so far per frame that even the engine's motion blur shows as separate lines
  DEAD HOLD  nothing at all moves (no ink, no camera) for longer than 1.6 s inside a drawn shot
  CAMERA     how his picture and the drawn world travel; a spike means the operator bumped the tripod
  jerk x     1.0 = the smoothest possible move for its distance and time (minimum-jerk, what `ease` does). Springs land at 2 to 6. Above 12 it looks nervous
  calm       share of frames in which almost nothing moves. Good film has 12% and more
SCORE        100 minus the problems, per shot. Existing approved acts sit between 78 and 97 (see flow.md)."""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__': os.environ['VERT'] = '0' if len(sys.argv) > 1 and sys.argv[1].startswith('act_') else '1'
sys.path[:0] = [HERE, HERE + '/../longform', HERE + '/../longform/acts', HERE + '/../reels_motion']
import numpy as np, cv2
import motion as M
cv2.setNumThreads(1); F = M.F; K = .125
# ---- a canvas that remembers what was drawn
class Rec(M.Canvas):
    LOG = None
    def pen(s, q, col=M.WH, w=14, p=1., seed=None, p0=0., wob=1.):
        q = np.asarray(q, float); Rec.LOG is not None and p > p0 and w > .3 and len(q) > 1 and Rec.LOG.append(('pen', seed, q, float(p0), float(min(1, p)), float(w), col, s.q is not None)); return super().pen(q, col, w, p, seed, p0, wob)
    def words(s, text, quad, p=1., col=M.WH, fit=False, e=0., z=150):
        Rec.LOG is not None and p > 0 and e < 1 and text and Rec.LOG.append(('words', text.upper(), np.asarray(quad, float), float(e), float(min(1, p)), 60., col, s.q is not None)); return super().words(text, quad, p, col, fit, e, z)
def body(T):
    """roughly where he covers what is drawn behind him: (x, y) -> bool"""
    h = M.head(T); w = max(60., h['right'] - h['left']); cx, top = (h['left'] + h['right']) / 2, h['top']
    def f(x, y): d = np.abs(x - cx); sh = np.clip((y - top - 1.12 * w) / (.35 * w), 0, 1); return (((x - cx) / (.5 * w)) ** 2 + ((y - top - .66 * w) / (.68 * w)) ** 2 < 1) | ((y > top + .95 * w) & (d < .3 * w)) | ((sh > 0) & (d < w * (.45 + .8 * sh)))
    return f
def _patch():
    """lettering of lab/type_ink.py goes through its own brush: listen to that too"""
    t = sys.modules.get('type_ink')
    if t is None or hasattr(t, '_flow'): return
    f0 = t._flow = t.stroke
    def f(c, q, w, col=M.WH, p=1., p0=0., seed=0, boil=1.):
        if Rec.LOG is not None and p > p0 and len(q) > 1: Rec.LOG.append(('brush', seed, np.asarray(q, float), float(max(0, p0)), float(min(1, p)), float(np.median(w)), col, c.q is not None))
        return f0(c, q, w, col, p, p0, seed, boil)
    t.stroke = f
def _seen(q, p0, p, hid=None):
    """length of the drawn part that can be seen (inside the frame, not behind him), and the middle and length of the whole thing"""
    if len(q) > 60: q = q[np.linspace(0, len(q) - 1, 60).astype(int)]
    d = np.hypot(*np.diff(q, axis=0).T); L = np.r_[0, np.cumsum(d)]; T = L[-1]
    if T < 1: return 0., q.mean(0), 0.
    u = np.linspace(p0 * T, p * T, 24); x, y = np.interp(u, L, q[:, 0]), np.interp(u, L, q[:, 1]); k = (x > -20) & (x < M.W + 20) & (y > -20) & (y < M.H + 20); k = k if hid is None else k & ~hid(x, y); return T * (p - p0) * k.mean(), np.array((((q[1:, 0] + q[:-1, 0]) / 2 * d).sum(), ((q[1:, 1] + q[:-1, 1]) / 2 * d).sum())) / T, T
def look(T):
    """one frame: strokes per shot + the little ink picture + where the drawn world's camera points"""
    _patch(); im = np.zeros((M.LH, M.LW, 3), np.uint8); o = []; cam = None; hid = body(T)
    for si, s in enumerate(sorted(M.SHOTS, key=lambda z: z['t0'])):
        if not s['t0'] <= T <= s['t1'] + .4: continue
        e = 1 - M.ease((T - s['t1']) / .4); e = min(e, M.ease((T - s['t0'] + .03) / .34)) if M.lit(s['t0'] - .04) < .5 else e; keep = im.copy() if e < 1 else None; Rec.LOG = []; c = Rec(im, T, K); s['fn'](c, max(0., T - s['t0'])); M.over(im, [(f, a, 1.) for f, a in c.later]); log, Rec.LOG = Rec.LOG, None
        if keep is not None: im[:] = cv2.addWeighted(im, e, keep, 1 - e, 0)
        cnt = {}
        for kind, seed, q, p0, p, w, col, fr in log:
            l, m, tot = _seen(q, p0, p, None if fr else hid)
            if kind == 'words': l = 0. if l == 0 else (p - p0) * 5 * abs(np.hypot(*(q[1] - q[0])))
            b = (s['name'], kind, seed if seed is not None else '#', len(q) if len(q) < 8 else 8); cnt[b] = cnt.get(b, 0) + 1; k = min(1., max(col) / 200.) * e; o.append(dict(key=(*b, cnt[b]), base=b, m=m, l=l * k * min(1, w / 8), full=tot, w=w, p=p, p0=p0, e=e, box=(*q.min(0), *q.max(0))))
        if s['t0'] <= T < s['t1']: P = np.array([(x, y, z) for y in (0, 12) for x, z in ((-3, 5), (3, 5), (0, 1))], float); cam = c.px(P)
    return o, im.max(2), cam
def _match(A, B, va):
    """pairs (i, j): the same stroke in two neighbouring frames. Same seed first, nearest predicted place for the rest"""
    ia = {a['key']: i for i, a in enumerate(A)}; n = {}; nA = {}
    for b in B: n[b['base']] = n.get(b['base'], 0) + 1
    for a in A: nA[a['base']] = nA.get(a['base'], 0) + 1
    P = []; ua, ub = set(range(len(A))), set(range(len(B)))
    for j, b in enumerate(B):
        i = ia.get(b['key'])
        if i is not None and i in ua and n[b['base']] == nA[b['base']] == 1 and b['base'][2] != '#': P.append((i, j)); ua.discard(i); ub.discard(j)
    for g in [B[j]['base'] for j in ub] and list({B[j]['base'] for j in ub}) + list({B[j]['base'][1:] for j in ub}):      # several alike: pair by where each one was heading; then the same line handed from one shot to the next
        I, J = ([i for i in ua if A[i]['base'] == g], [j for j in ub if B[j]['base'] == g]) if len(g) == 4 else ([i for i in ua if A[i]['base'][1:] == g], [j for j in ub if B[j]['base'][1:] == g])
        if not I or not J: continue
        pa = np.array([A[i]['m'] + va.get(A[i]['key'], np.zeros(2)) for i in I]); pb = np.array([B[j]['m'] for j in J]); la = np.array([A[i]['full'] for i in I]); lb = np.array([B[j]['full'] for j in J])
        if len(I) * len(J) > 160000: continue
        from scipy.optimize import linear_sum_assignment; C = np.hypot(pa[:, None, 0] - pb[None, :, 0], pa[:, None, 1] - pb[None, :, 1]) + 300 * np.abs(np.log((la[:, None] + 20) / (lb[None] + 20))); a, b = linear_sum_assignment(C)
        for x, y in zip(a, b):
            if abs(math.log((la[x] + 20) / (lb[y] + 20))) > .4 and np.hypot(*(pa[x] - pb[y])) > 140: continue                                   # not the same thing
            P.append((I[x], J[y])); ua.discard(I[x]); ub.discard(J[y])
    return P, ua, ub
def _newink(a, b, box):
    """share of the ink of b in box that has nothing of a near it"""
    x0, y0 = (int(max(0, v * K - 2)) for v in box[:2]); x1, y1 = (int(max(0, v * K + 3)) for v in box[2:]); q = b[y0:y1, x0:x1] > 70; n = q.sum()
    if n < 6: return 0., 0.
    k = (q & (cv2.dilate(a[y0:y1, x0:x1], np.ones((9, 9), np.uint8)) < 50)).sum(); return float(k / n), float(k * 64 / 16.)                    # share, and about how many pixels of line that is
def _groups(M0, V, L):
    """how many separate things are travelling: peel off one rigid move (shift, turn, grow) after the other"""
    left = np.ones(len(V), bool); G = []; tot = L.sum()
    for _ in range(6):
        i = np.nonzero(left)[0]
        if len(i) == 0 or L[i].sum() < .08 * tot: break
        best = None
        for s in i[np.argsort(-L[i])[:5]]:                                       # a similarity through one big stroke and its neighbours
            d = np.hypot(*(M0[i] - M0[s]).T); n = i[np.argsort(d)[:4]]; A = np.concatenate([np.array([[x, -y, 1, 0], [y, x, 0, 1]]) for x, y in M0[n] - M0[s]]); r = np.linalg.lstsq(A.T @ A + np.diag([4e4, 4e4, .01, .01]), A.T @ V[n].ravel(), rcond=None)[0]; D = M0[i] - M0[s]; pv = np.c_[D[:, 0] * r[0] - D[:, 1] * r[1] + r[2], D[:, 1] * r[0] + D[:, 0] * r[1] + r[3]]; ok = i[np.hypot(*(V[i] - pv).T) < 6 + .35 * np.hypot(*V[i].T)]
            if best is None or L[ok].sum() > L[best].sum(): best = ok
        if best is None or len(best) == 0: break
        left[best] = False; w = L[best] / L[best].sum(); G.append((L[best].sum(), (M0[best] * w[:, None]).sum(0), (V[best] * w[:, None]).sum(0), float(np.hypot(*V[best].T) @ w)))
    return G
def measure(T0, T1, progress=False):
    f0, f1 = int(round(T0 * F)), int(round(T1 * F)); n = f1 - f0; ev = []; tr = {}; prev = pim = None; va = {}; ids = {}; nid = 0; S = []; vis = np.zeros(n); mv = np.zeros(n); ink = np.zeros(n); big = np.zeros(n); camw = []; him = []; t_ = time.time(); held = {}
    for k in range(n):
        T = (f0 + k) / F; o, im, cam = look(T); camw.append(cam); ink[k] = sum(a['l'] for a in o)
        if M.VERT: v = M.VIEW(T); him.append((v[0, 0], v[0, 2], v[1, 2]))
        new = {}; popin = []; popout = []
        if prev is not None:
            mv[k] = float((cv2.absdiff(cv2.GaussianBlur(im, (0, 0), 1), cv2.GaussianBlur(pim, (0, 0), 1)) > 16).mean()); P, ua, ub = _match(prev, o, va); nv = {}; G = []
            for i, j in P:
                a, b = prev[i], o[j]; d = b['m'] - a['m']; nv[b['key']] = d; t = ids[i]; new[j] = t; tr[t]['m'].append(b['m']); tr[t]['l'].append(b['l']); tr[t]['full'].append(b['full']); tr[t]['w'].append(b['w']); held[t] = max(held.get(t, 0), b['l'])
                if max(a['l'], b['l']) > 40: G.append((a['m'], d, max(a['l'], b['l'])))
                if b['l'] - a['l'] > max(260, .7 * b['l']) and a['l'] < .2 * b['l'] and np.hypot(*d) < 60: u = _newink(pim, im, b['box']); u[0] > .4 and popin.append((min(b['l'], u[1]), b['m'], b['key']))
            edge = lambda b: b[0] < 30 or b[1] < 30 or b[2] > M.W - 30 or b[3] > M.H - 30                                                   # it came in from outside
            for j in ub:
                b = o[j]
                if b['l'] > 220 and b['p'] - b['p0'] > .45 and not edge(b['box']): u = _newink(pim, im, b['box']); u[0] > .45 and popin.append((min(b['l'], u[1]), b['m'], b['key']))
            for i in ua:
                a = prev[i]
                if a['l'] > 220 and not edge(a['box']): u = _newink(im, pim, a['box']); u[0] > .45 and popout.append((min(a['l'], u[1]), a['m'], a['key']))
            for L_, nm in ((popin, 'appears'), (popout, 'vanishes')):
                s = min(sum(x[0] for x in L_), _newink(pim, im, (0, 0, M.W, M.H))[1] if nm == 'appears' else _newink(im, pim, (0, 0, M.W, M.H))[1])      # things that lie on top of each other count once
                if s <= 420: continue
                if s > 420: m = sum(np.array(x[1]) * x[0] for x in L_) / s; ev.append(dict(t=T, kind='POP', sev=min(9., s / 420), txt=f"{s:.0f} px of ink {nm} in one frame", where=m, who=max(L_, key=lambda x: x[0])[2]))
            if G:
                g0 = np.array([g[0] for g in G]); g1 = np.array([g[1] for g in G]); g2 = np.array([g[2] for g in G]); sp = np.hypot(*g1.T); vis[k] = float((sp * g2).sum() / g2.sum()); big[k] = float(np.percentile(np.repeat(sp, np.maximum(1, (g2 / 60).astype(int))), 90)); q = (sp > 12) & (g0[:, 0] > 0) & (g0[:, 0] < M.W) & (g0[:, 1] > 0) & (g0[:, 1] < M.H); S.append(_groups(g0[q], g1[q], g2[q]) if q.sum() > 1 else [])
            else: S.append([])
            va = nv
        else: S.append([])
        for j, b in enumerate(o):
            if j not in new: nid += 1; new[j] = nid; tr[nid] = dict(k0=k, key=b['key'], m=[b['m']], l=[b['l']], full=[b['full']], w=[b['w']]); held[nid] = b['l']
        prev, pim, ids = o, im, new
        if progress and k % 120 == 119: print(f'  .. {T:.1f}s  {(time.time() - t_) / (k + 1) * 1e3:.0f} ms a frame', file=sys.stderr, flush=True)
    # ---- every stroke's own movement: jumps, stutter, hard starts and stops, jerk
    J = []; raw = {}
    for t in tr.values():
        m = np.array(t['m'])
        if len(m) < 5 or max(t['l']) < 60: continue
        l = np.array(t['l']); fl = np.array(t['full']); d = np.diff(m, axis=0); s = np.hypot(*d.T); k0 = t['k0']; jumpy = np.abs(np.diff(fl)) > .5 * s + 1      # a stroke that changes its own length moves its middle: not a journey
        on = ~jumpy & (np.minimum(l[1:], l[:-1]) > 40) & (m[1:, 0] > -150) & (m[1:, 0] < M.W + 150) & (m[1:, 1] > -150) & (m[1:, 1] < M.H + 150)
        for i in range(len(s)):
            if s[i] > 90 and on[i]:
                a, b = s[i - 1] if i else None, s[i + 1] if i + 1 < len(s) else None
                if a is not None and b is not None and a < .22 * s[i] and b < .22 * s[i]: raw.setdefault((k0 + i + 1, 'JUMP'), []).append((s[i], l[i], m[i + 1], t['key']))
                elif a is not None and b is not None and a < 5 and b > .55 * s[i]: raw.setdefault((k0 + i + 1, 'HARD START'), []).append((s[i], l[i], m[i + 1], t['key']))
                elif a is not None and b is not None and b < .12 * s[i] and a > .55 * s[i]: raw.setdefault((k0 + i + 2, 'DEAD STOP'), []).append((s[i], l[i], m[i + 1], t['key']))
            if s[i] > 16 * max(9., t['w'][i] * (.12 if t['key'][1] == 'words' else 1)) and on[i] and s[i] < 1500: raw.setdefault((k0 + i + 1, 'STROBE'), []).append((s[i], l[i], m[i + 1], t['key']))
        if len(s) > 6:
            a = np.diff(s); alt = (a[1:] * a[:-1] < 0) & (np.minimum(np.abs(a[1:]), np.abs(a[:-1])) > np.maximum(8., .3 * (s[1:-1] + 1))) & on[1:-1]; run = 0
            for i, x in enumerate(alt):
                run = run + 1 if x else 0
                if run == 5: raw.setdefault((k0 + i, 'STUTTER'), []).append((s[i], l[i], m[i], t['key']))
        # jerk of each journey between two rests
        mvg = (s > 3.) & on; i = 0
        while i < len(s):
            if not mvg[i]: i += 1; continue
            j = i
            while j < len(s) and mvg[j]: j += 1
            if j - i >= 5 and s[i:j].sum() > 160: q = m[i:j + 1]; q = np.r_[q[:1], q[:1], q, q[-1:], q[-1:]] if i > 0 and j < len(s) else q; dt = 1 / F; v = np.gradient(q, dt, axis=0); a = np.gradient(v, dt, axis=0); dj = ((np.diff(a, axis=0) / dt) ** 2).sum() * dt; D = (len(q) - 1) * dt; pk = np.hypot(*v.T).max() + 1e-6; J.append((k0 + i, k0 + j, D ** 3 / pk ** 2 * dj / 204.8, float(l[i:j].mean()) * s[i:j].sum(), t['key']))
            i = j
    lim = {'JUMP': 150, 'HARD START': 500, 'DEAD STOP': 500, 'STUTTER': 300, 'STROBE': 500}
    for (k, kind), L_ in raw.items():
        w = sum(x[1] for x in L_)
        if w > lim[kind]: m = sum(np.array(x[2]) * x[1] for x in L_) / w; ev.append(dict(t=(f0 + k) / F, kind=kind, sev=min(6., {'JUMP': 2.5, 'HARD START': .7, 'DEAD STOP': .45, 'STUTTER': 1.6, 'STROBE': .5}[kind] * (w / lim[kind]) ** .5), txt=f"{max(x[0] for x in L_):.0f} px a frame, {len(L_)} strokes", where=m, who=max(L_, key=lambda x: x[1])[3]))
    # ---- too many things at once
    bad = np.zeros(n, bool); cnt = np.zeros(n)
    for k, G in enumerate(S):
        T_ = sum(g[0] for g in G); G = [g for g in G if g[0] > max(250, .10 * T_) and g[3] > 14]; keep = []
        for g in sorted(G, key=lambda g: -g[0]):
            if all(np.hypot(*(g[1] - h[1])) > 420 for h in keep): keep.append(g)
        cnt[k] = len(keep); bad[k] = len(keep) >= 3
    k = 0
    while k < n:
        if bad[k]:
            j = k
            while j < n and bad[max(0, j - 2):j + 1].any(): j += 1
            if j - k >= 8: ev.append(dict(t=(f0 + k) / F, kind='FIGHT', sev=min(5., 1.2 * (j - k) / 12), txt=f"{int(cnt[k:j].max())} things travel separately for {(j - k) / F:.1f} s", where=None, who=None))
            k = j
        else: k += 1
    # ---- the camera: his picture, and the drawn world
    ref = np.zeros((n, 2)); hv = np.zeros((n, 2)); hz = np.zeros(n); cv_ = np.zeros(n); him = np.array(him) if him else None
    if him is not None: hx = him[:, 0] * 1920 + him[:, 1]; hy = him[:, 0] * 700 + him[:, 2]; hv[1:] = np.diff(np.c_[hx, hy], axis=0); hz[1:] = np.diff(np.log(him[:, 0]))
    for k in range(1, n):
        if camw[k] is not None and camw[k - 1] is not None: d = camw[k] - camw[k - 1]; cv_[k] = float(np.median(np.hypot(*d.T)))
    cspeed = np.hypot(hv[:, 0], hv[:, 1]) + np.abs(hz) * 1100; cut = np.zeros(n, bool)
    if M.VERT:
        try: import vert; cl = vert.R['cl'][np.clip(np.arange(f0, f1), 0, vert.R['n'] - 1)]; cut[1:] = cl[1:] != cl[:-1]
        except Exception: pass
    for nm, s, th in (('his picture', cspeed, 34.), ('the drawn world', cv_, 70.)):
        a = np.diff(np.r_[0, s])
        for k in range(2, n - 1):
            if cut[k] or cut[k - 1] or cut[min(n - 1, k + 1)]: continue
            if nm != 'his picture' and vis[k] < .25 * max(s[k], s[k - 1]): continue                                 # the shot swapped cameras but the ink did not jump
            if nm != 'his picture' and any(abs((f0 + k) / F - z) < .06 for q in M.SHOTS for z in (q['t0'], q['t1'])) and s[k] > 3 * max(s[k - 1], s[k + 1]): continue
            if s[k] > th and s[k] > 3.2 * max(s[k - 1], s[k + 1], 2): ev.append(dict(t=(f0 + k) / F, kind='CAMERA', sev=3., txt=f'{nm} jumps {s[k]:.0f} px in one frame', where=None, who=None))
            elif abs(a[k]) > th and abs(a[k]) > .6 * max(s[k], s[k - 1]) and not s[k] > 3.2 * max(s[k - 1], s[k + 1], 2) and not s[k - 1] > 3.2 * max(s[k - 2], s[k], 2): ev.append(dict(t=(f0 + k) / F, kind='CAMERA', sev=1.5, txt=f"{nm} {'starts' if a[k] > 0 else 'stops'} hard ({abs(a[k]):.0f} px per frame per frame)", where=None, who=None))
    # ---- nothing happens
    live = np.zeros(n, bool)
    for s in M.SHOTS: live |= (np.arange(f0, f1) / F >= s['t0'] + .1) & (np.arange(f0, f1) / F <= s['t1'])
    quiet = (mv < .00045) & (cspeed < .8) & (cv_ < 1.5) & live; k = 0
    while k < n:
        if quiet[k]:
            j = k
            while j < n and quiet[j]: j += 1
            if (j - k) / F > 1.6: ev.append(dict(t=(f0 + k) / F, kind='DEAD HOLD', sev=min(5., 1.2 * (j - k) / F), txt=f'nothing moves for {(j - k) / F:.1f} s' + (' (and there is hardly any ink)' if ink[k:j].mean() < 300 else ''), where=None, who=None))
            k = j
        else: k += 1
    empty = (ink < 250) & live & np.array([M.lit((f0 + k) / F) > .6 for k in range(n)]); k = 0
    while k < n:
        if empty[k]:
            j = k
            while j < n and empty[j]: j += 1
            if (j - k) / F > .4: ev.append(dict(t=(f0 + k) / F, kind='EMPTY', sev=min(5., 3 * (j - k) / F), txt=f'dark room with no drawing for {(j - k) / F:.1f} s', where=None, who=None))
            k = j
        else: k += 1
    # one line per problem: neighbours in time are the same problem
    ev.sort(key=lambda e: (e['kind'], e['t'])); o = []
    for e in ev:
        if o and o[-1]['kind'] == e['kind'] and e['t'] - o[-1]['t1'] < .3 and (e['who'] or ' ')[0] == (o[-1]['who'] or ' ')[0]: q = o[-1]; q['t1'] = e['t']; q['n'] += 1; e['sev'] > q['sev'] and q.update(sev=e['sev'], txt=e['txt'], where=e['where'], who=e['who'], t=q['t'])
        else: o.append(dict(e, t1=e['t'], n=1))
    o.sort(key=lambda e: e['t']); per = []
    for s in sorted(M.SHOTS, key=lambda z: z['t0']):
        a, b = max(0, int(s['t0'] * F) - f0), min(n, int(s['t1'] * F) - f0)
        if b - a < 6: continue
        E = [e for e in o if s['t0'] - .02 <= e['t'] < s['t1'] or (e['who'] and e['who'][0] == s['name'])]; j = [(x[2], x[3]) for x in J if x[4][0] == s['name']]; w = sum(x[1] for x in j); j.sort(); jk = next((x[0] for x, c_ in zip(j, np.cumsum([x[1] for x in j])) if c_ >= w / 2), 0.); pen = sum(e['sev'] * (1 + .1 * min(e['n'] - 1, 5)) for e in E); L_ = (b - a) / F
        per.append(dict(name=s['name'], t0=s['t0'], t1=s['t1'], jerk=jk, calm=float((mv[a:b] < .0012).mean()), peak=float(big[a:b].max() if b > a else 0), cam=float(cspeed[a:b].max()), world=float(cv_[a:b].max()), things=float(cnt[a:b].mean()), score=max(0., 100 - 5 * pen / max(1., (L_ / 6) ** .7) - max(0., jk - 12) * .6), ev=E))
    return dict(t0=T0, t1=T1, f0=f0, n=n, events=o, shots=per, vis=vis, big=big, mv=mv, ink=ink, cam=cspeed, world=cv_, zoom=hz, things=cnt, cut=cut, calm=float((mv < .0012).mean()), jerk=J)
def where(p):
    if p is None: return ''
    x, z = (p[0] - M.W / 2) / 200, (M.H / 2 - p[1]) / 200; return f'at x {x:+.1f} z {z:+.1f}'
def text(r, all_=False):
    o = [f"{'shot':26s} {'time':>13s}  score  jerk x  calm  things  fastest ink  him   world  (px a frame)"]
    for s in r['shots']: o.append(f"{s['name'][:26]:26s} {s['t0']:6.2f}-{s['t1']:6.2f}  {s['score']:4.0f}  {s['jerk']:6.1f}  {s['calm']:4.0%}  {s['things']:5.1f}  {s['peak']:8.0f}    {s['cam']:5.0f}  {s['world']:5.0f}")
    o.append(''); E = [e for e in r['events'] if all_ or e['sev'] >= .9]
    for e in E: o.append(f"{e['t']:7.2f} s  {e['kind']:10s} {'!' * int(min(4, 1 + e['sev'] // 1.5)):4s} {e['txt']} {where(e['where'])}  {('[' + str(e['who'][0]) + (' ' + str(e['who'][2]) if e['who'][2] != '#' else '') + ']') if e['who'] else ''}{f'  x{e_n}' if (e_n := e['n']) > 1 else ''}")
    w = sum((s['t1'] - s['t0']) for s in r['shots']) or 1; o.append(f"\n{len(E)} problems worth a look, {len(r['events']) - len(E)} small ones (--all). Average score {sum(s['score'] * (s['t1'] - s['t0']) for s in r['shots']) / w:.0f}. Calm frames {r['calm']:.0%}."); return '\n'.join(o)
def png(r, path):
    """four lanes over time: camera, ink speed, amount moving, number of travelling things; every problem is a tick with its name"""
    n = r['n']; w = max(1200, min(2400, n * 2)); im = np.full((560, w, 3), 14, np.uint8); X = lambda k: int(k * (w - 20) / max(1, n - 1)) + 10; L = [('camera on him (px a frame)', r['cam'], 90, (255, 200, 90)), ('camera on the drawn world', r['world'], 220, (255, 140, 200)), ('ink: how fast the main thing goes', r['big'], 260, (128, 226, 70)), ('things travelling at once', r['things'], 5, (90, 180, 255))]
    for s in r['shots']: a = X(int(s['t0'] * F) - r['f0']); cv2.line(im, (a, 20), (a, 470), (60, 60, 60), 1); cv2.putText(im, f"{s['name'][:16]} {s['score']:.0f}", (a + 3, 14), 0, .38, (200, 200, 200), 1, cv2.LINE_AA)
    for i, (nm, v, mx, col) in enumerate(L): y = 130 + i * 112; P = np.array([(X(k), y - min(1, v[k] / mx) * 96) for k in range(n)], np.int32); cv2.polylines(im, [P], False, col, 1, cv2.LINE_AA); cv2.putText(im, f'{nm}  (top = {mx})', (12, y - 84), 0, .4, col, 1, cv2.LINE_AA); cv2.line(im, (10, y), (w - 10, y), (45, 45, 45), 1)
    for k in np.nonzero(r['cut'])[0]: cv2.line(im, (X(k), 456), (X(k), 470), (160, 160, 160), 1)
    for i, e in enumerate(e for e in r['events'] if e['sev'] >= .9): x = X(int(round(e['t'] * F)) - r['f0']); cv2.line(im, (x, 24), (x, 482 + 14 * (i % 5)), (62, 74, 255), 1); cv2.putText(im, f"{e['kind'].lower()} {e['t']:.1f}", (x + 2, 490 + 14 * (i % 5)), 0, .36, (120, 130, 255), 1, cv2.LINE_AA)
    cv2.imwrite(path, im)
if __name__ == '__main__':
    a = sys.argv[1:]; opt = {k: a.pop(a.index(k) + 1) for k in ('--png', '--json') if k in a}; [a.remove(k) for k in opt]; all_ = '--all' in a; all_ and a.remove('--all'); name = a[0]; T = [float(x) for x in a[1:3]]
    if name.startswith('act_'): M.FX = '--fx' in a; M.load([name]); S_ = [s for s in M.SHOTS if s['mod'] == name]; e_ = (min(s['t0'] for s in S_) - .3, max(s['t1'] for s in S_) + .5)
    else: import vert; vert.load(name); e_ = (0., vert.R['len'])
    T = T or list(e_); r = measure(*T, progress=T[1] - T[0] > 12); print(text(r, all_)); '--png' in opt and png(r, opt['--png'])
    if '--json' in opt: json.dump(dict(shots=[{k: v for k, v in s.items() if k != 'ev'} for s in r['shots']], events=[dict(t=e['t'], kind=e['kind'], sev=e['sev'], txt=e['txt']) for e in r['events']]), open(opt['--json'], 'w'), indent=1)
