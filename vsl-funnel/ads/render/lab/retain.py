"""Where would a stranger leave? Second by second, for a finished mp4 or a draft reel.
    python3 retain.py VIDEO.mp4                 report + chart (words by whisper, cached)
    python3 retain.py NAME                      a draft from ../reels_motion (small frames 4 times a second, cached until r_NAME.py changes; --fresh redraws, --cached scores the last drawn version)
    python3 retain.py NAME OTHER ...            several, one line each: compare versions of the SAME story, not different stories
    python3 retain.py fit CURVE.csv NAME ...    learn from reality: CSV lines "second,percent still watching" exported by hand from Instagram, one file per reel, in the order CURVE1 NAME1 CURVE2 NAME2
Output: $LF/lab/retention/<name>.png and .json. Needs $LF/env.sh.

WHAT THE NUMBER IS. Per second an index: 100 = the average second of our ten older reels (earlier seconds are always higher). For the whole reel "measurable faults", 1.00 = the ten older reels, length taken out. It ranks the seconds INSIDE one reel and compares two versions of one reel. It is not a percentage of viewers.
WHAT IT CANNOT KNOW. Whether the story is interesting, whether a drawing is understood, whether he is funny or liked, who Instagram shows it to, the cover, the hour, the competition in the feed. None of our reels came with real retention curves, so nothing here is tuned to outcomes: the ten reels only set what is NORMAL. Run `fit` when curves exist.
GRADES. Every factor says how well its direction is supported: A measured on short video at scale, B measured on something close, C plausible, not measured, small weight on purpose. Sources: lab/retention.md."""
import json, os, subprocess as sp, sys, wave, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); LF = os.environ['LF']; D = LF + '/lab/retention/'; FPS = 4; W, H = 180, 320; NEWS, FLOOD = .05, .35; cv2.setNumThreads(1); os.makedirs(D, exist_ok=True)
STORY = json.load(open(HERE + '/retention_story.json')) if os.path.exists(HERE + '/retention_story.json') else {}
#        factor        weight (how much one full step multiplies the risk of leaving), grade, what one full step means
FACT = dict(early=   (None, 'A', 'first seconds: most leaving happens here whatever you do'),
            silent=  (1.25, 'B', 'no speech inside the first 3 s (brand Reels: speech there = 25% more people at 10 s)'),
            crowd=   (1.25, 'B', 'movement in several places at once (scattered gaze predicts zapping in TV ads)'),
            nothing= (1.20, 'C', 'nothing new to see for 4 s or more'),
            flood=   (1.15, 'C', 'big change after big change with no rest'),
            fast=    (1.15, 'B', 'caption faster than 20 characters a second (reading suffers; effect on leaving is assumed)'),
            deadair= (1.20, 'C', 'nobody speaks for 0.5 s or more while nothing moves'),
            same=    (1.10, 'C', 'same framing for 9 s or more'),
            empty=   (1.20, 'C', 'the dark set is open and there is nothing in it you can see'),
            noq=     (1.20, 'B', 'no question open (uncertainty holds readers; reversals go with better rated stories)'),
            over=    (1.60, 'A', 'the story is over but the reel is not'))
def base(t):
    """shape of leaving over time: 24% gone before 20% of the video and 40% before half of it (TikTok data donation) is a hazard that falls like t^-0.32. Floor at half a second."""
    return np.maximum(t, .5) ** -.32
# ---------------------------------------------------------------- reading a video
def words_of(wav, key):
    p = D + key + '.words.json'
    if not os.path.exists(p):
        import torch, whisper; torch.set_num_threads(1); o = whisper.load_model('base.en').transcribe(wav, word_timestamps=True, condition_on_previous_text=False, temperature=0, fp16=False); json.dump([[y['start'], y['end'], y['word'].strip()] for s in o['segments'] for y in s['words']], open(p, 'w'))
    return json.load(open(p))
def loud(wav):
    w = wave.open(wav); sr, ch = w.getframerate(), w.getnchannels(); q = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).mean(1) / 32768; h = sr // 20; q = q[:len(q) // h * h].reshape(-1, h); d = 20 * np.log10(np.sqrt((q ** 2).mean(1)) + 1e-5); lo, hi = np.percentile(d, 4), np.percentile(d, 90); return d > lo + max(8, .35 * (hi - lo))      # voice yes/no, 20 a second
def read_mp4(p):
    key = os.path.splitext(os.path.basename(p))[0].replace(' ', '_').replace("'", ''); wav = D + key + '.wav'
    if not os.path.exists(wav): sp.run(['ffmpeg', '-y', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', wav], check=True)
    b = sp.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'fps={FPS},scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-threads', '1', '-'], capture_output=True, check=True).stdout
    return key, np.frombuffer(b, np.uint8).reshape(-1, H, W, 3), words_of(wav, key), loud(wav), None
def read_draft(name, fresh=False):
    os.environ['VERT'] = '1'; sys.path[:0] = [HERE + '/../reels_motion', HERE + '/../longform', HERE + '/../longform/acts', HERE]; import vert, hashlib, shutil; f = D + f'draft_{name}.npz'; Z = D + 'frozen/'; os.makedirs(Z, exist_ok=True); live = HERE + f'/../reels_motion/r_{name}.py'
    old = np.load(f) if os.path.exists(f) else None; half = old is not None and not old['done']
    keep = '--cached' in sys.argv and old is not None and old['done']     # score the frames we have, even if the file has moved on
    if not half and not keep: shutil.copy(live, Z)                                      # a draw that was interrupted goes on with the version it started with, even if the designer saved in between
    sys.path.insert(0, Z); sys.modules.pop('r_' + name, None); R = vert.load(name); tag = hashlib.md5(open(Z + f'r_{name}.py', 'rb').read() + repr(R['seg']).encode()).hexdigest()[:8]
    if not fresh and old is not None and str(old['tag']) == tag and old['done']: I = old['I']
    else:
        n = int(R['len'] * FPS); I = np.zeros((n, H, W, 3), np.uint8); a = 0
        if half and str(old['tag']) == tag: a = int(old['a']); I = old['I'].copy()
        import time; t0 = time.time(); bad = []
        want = {vert._i(k / FPS): k for k in range(a, n)}                    # read the footage in one go, draw only every sixth frame; stops itself after 50 s: run again to go on
        for i, im, m in vert.proxies(vert._i(a / FPS), R['n'] - vert._i(a / FPS)):
            if i not in want: continue
            k = want[i]
            try: q = vert.frame(im, m, i / vert.F, .125)
            except Exception as e: bad.append((k / FPS, repr(e)[:80])); q = np.zeros((H, W, 3), np.uint8)
            I[k] = cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA)
            if time.time() - t0 > 50 and k < n - 1: np.savez(f, I=I, tag=tag, a=k + 1, done=False); print(f'{name}: drawn {k + 1}/{n}, run again', bad[:2]); sys.exit(3)
        np.savez(f, I=I, tag=tag, a=n, done=True); bad and print('could not draw', bad[:4])
    fi = D + f'ink_{name}.npz'
    if fresh or not os.path.exists(fi) or str(np.load(fi)['tag']) != tag:
        import motion as M; A = np.zeros((len(I), H, W), np.uint8)
        for k in range(len(I)):
            bg = np.zeros((480, 270, 3), np.uint8); fr = np.zeros_like(bg)
            try: M.over(fr, M.draw(bg, k / FPS, .125))
            except Exception: pass
            A[k] = cv2.resize(np.maximum(bg, fr).max(2), (W, H), interpolation=cv2.INTER_AREA)
        np.savez_compressed(fi, A=A, tag=tag)
    wav = D + name + '.wav'; vert.wav(wav); return name, I, [list(w) for w in R['words']], loud(wav), dict(ink=np.load(fi)['A'], size=np.array([vert.camera(k / FPS)[0] for k in range(len(I))]), cap=np.array([float(vert.capy(k / FPS)) / 3840 * H for k in range(len(I))]))
# ---------------------------------------------------------------- what is on screen and in the ear, per quarter second
def groups(w):
    o = [];
    for a, b, x in w:
        if o and len(o[-1][2]) + len(x) < 20 and a - o[-1][1] < .45 and o[-1][2][-1] not in '.,?!': o[-1][1] = b; o[-1][2] += ' ' + x
        else: o.append([a, b, x])
    return o
def measure(key, I, w, voice, X):
    """X = for a draft: the drawings alone and the camera size. An mp4 has neither: there the top 42% of the picture stands in for the drawings and a coarse look at the layout for the framing"""
    n = len(I); t = np.arange(n) / FPS; z = lambda: np.zeros(n); lum = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in I]; art = X['ink'] if X else [i[:int(H * .42)] for i in lum]; blur = lambda i: cv2.GaussianBlur(i, (0, 0), 1.6).astype(np.float32)
    rows = 16 if X else 7; g = np.stack([blur(i) for i in art]); G9 = np.stack([cv2.resize(i, (9, rows), interpolation=cv2.INTER_AREA) for i in g]); lay = np.stack([cv2.resize(i, (9, 16), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() for i in I]); full = np.stack([blur(i) for i in lum])
    step, cell, spots, hold = z(), z(), z(), z()
    for k in range(1, n):
        step[k] = (np.abs(full[k] - full[k - 1]) > 16).mean(); p = max(0, k - 2); cell[k] = (np.abs(G9[k] - G9[p]) > (9 if X else 14)).sum() / 63.; d = np.abs(g[k] - g[k - 1]) > 16
        if d.mean() > .003 and step[k] < .33 and not (X and abs(np.log(X['size'][k] / X['size'][k - 1])) > .01):      # how far apart the things that move are, in picture widths; a camera move does not count
            yy, xx = np.nonzero(d); spots[k] = np.hypot(xx.std(), yy.std()) / W
        if X: ref = X['size'][0] if k == 1 else ref; same = abs(np.log(X['size'][k] / ref)) < .22; ref = ref if same else X['size'][k]
        else: same = step[k] < .33
        hold[k] = hold[k - 1] + 1 / FPS if same else 0
    cut = step > .33; news = (cell > NEWS) | cut; since = z(); s = 0.
    if X: news[1:] |= np.abs(np.diff(np.log(X['size']))) > .02
    for k in range(n): s = 0. if news[k] or k == 0 else s + 1 / FPS; since[k] = s
    bare, over = z(), z()
    if X:
        wide = X['size'] < 1.2; amount = np.array([(i > 90).mean() for i in X['ink']]); bare = np.where(wide & (amount < .004), 1., 0.); grp = groups(w)
        for k in range(n):
            y = int(X['cap'][k]); on = any(a - .05 <= t[k] < b + .2 for a, b, _ in grp); over[k] = (X['ink'][k][max(0, y - 6):y + 6, 30:150] > 90).mean() if on and wide[k] else 0
    talk = np.array([voice[int(max(0, a - .25) * 20):int((a + .25) * 20) + 1].mean() > .15 if len(voice) > a * 20 else False for a in t]); quiet = z(); s = 0.
    for k in range(n): s = 0. if talk[k] else s + 1 / FPS; quiet[k] = s
    cps = z(); G = groups(w)
    for i, (a, b, x) in enumerate(G): e = min(max(b + .35, a + .3), G[i + 1][0] if i + 1 < len(G) else 1e9); cps[(t >= a) & (t < e)] = len(x) / max(.2, e - a)
    big = np.convolve(news & (cell > FLOOD), np.ones(FPS * 4) / (FPS * 4), 'full')[:n]; sm = lambda v: np.convolve(np.pad(v, 2, 'edge'), np.ones(5) / 5, 'valid')
    return dict(t=t, step=step, cell=cell, cut=cut, news=news, since=since, spots=sm(spots), hold=hold, bare=bare, over=over, quiet=quiet, talk=talk, cps=cps, big=big, seam=float(np.abs(lay[-1] - lay[0]).mean()), first_word=w[0][0] if w else 9., n=n, first_news=float(t[np.argmax(news)]) if news.any() else 99., wps=len(w) / t[-1])
def factors(key, m, w):
    t = m['t']; c = lambda v: np.clip(v, 0, 1); st = STORY.get(key, {}); q = np.zeros(len(t), int); L = t[-1] + 1 / FPS
    for a, b, *_ in st.get('open', []): q += (t >= a) & (t < b)
    F = dict(silent=np.where(t < 10, c((m['first_word'] - .3) / 2.7), 0), crowd=c((m['spots'] - .27) / .13), nothing=c((m['since'] - 2.5) / 3), flood=c((m['big'] - .55) / .35), fast=c((m['cps'] - 20) / 8), deadair=c((m['quiet'] - .25) / .6) * (m['since'] > .3), same=c((m['hold'] - 7) / 4), empty=np.convolve(m['bare'], np.ones(3) / 3, 'same') if len(t) > 3 else m['bare'], noq=((q == 0) & (t < st['done'] - 3)) * 1. if st else 0 * t, over=(t > st.get('done', 1e9)) * 1.)
    return F, q
def risk(F, t, wt=None):
    r = base(t) / base(np.array([20.]))[0]
    for k, v in F.items(): r = r * np.exp(np.log((wt or {}).get(k, FACT[k][0])) * v)
    return np.convolve(np.pad(r, 2, 'edge'), np.ones(5) / 5, 'valid')
BOTH = ('silent', 'crowd', 'nothing', 'flood', 'fast', 'deadair', 'same')      # what can be measured on an mp4 as well as on a draft
def craft(F, t):
    """one number for a whole reel, length and story marks taken out: how much the measurable faults multiply the risk"""
    return float(np.exp(sum(np.log((weights() or {}).get(k, FACT[k][0])) * F[k] for k in BOTH)).mean())
def weights(): p = HERE + '/retention_weights.json'; return json.load(open(p)) if os.path.exists(p) else None
def scale(): p = HERE + '/retention_normal.json'; return json.load(open(p)) if os.path.exists(p) else None
def run(arg, fresh=False, draw=True):
    key, I, w, voice, _ = read_mp4(arg) if arg.endswith('.mp4') else read_draft(arg, fresh); m = measure(key, I, w, voice, _); F, q = factors(key, m, w); r = risk(F, m['t'], weights()); N = scale(); k = 100 / (N['risk'] if N else r.mean()); return dict(key=key, I=I, w=w, m=m, F=F, q=q, r=r * k, L=len(I) / FPS, craft=craft(F, m['t']) / (N or {}).get('craft', 1.))
def worst(o, n=3, gap=5.):
    """the worst moments: most risk above what the clock alone explains"""
    t = o['m']['t']; own = o['r'] / (base(t) / base(np.array([20.]))[0]); s = np.convolve(np.pad(own, 4, 'edge'), np.ones(9) / 9, 'valid'); P = []
    for k in np.argsort(-s):
        if all(abs(t[k] - p[0]) > gap for p in P): P.append((float(t[k]), float(s[k]), [f for f, v in sorted(o['F'].items(), key=lambda x: -np.log(FACT[x[0]][0]) * x[1][max(0, k - 4):k + 5].mean()) if v[max(0, k - 4):k + 5].mean() > .25][:3]))
        if len(P) == n: break
    return P
def spans(v):
    k = np.where(v)[0]; return [(int(g[0]), int(g[-1])) for g in np.split(k, np.where(np.diff(k) > 2)[0] + 1)] if len(k) else []
def say(a, b, w): return ' '.join(x[2] for x in w if a <= x[0] < b)
def report(o):
    m, w, t, r = o['m'], o['w'], o['m']['t'], o['r']; st = STORY.get(o['key'], {}); L = o['L']; N = scale() or {}
    print(f"\n{o['key']}  {L:.1f} s   measurable faults x{o['craft']:.2f} (1.00 = our ten older reels, below 1 is better)   {'story marks: yes' if st else 'story marks: NONE, so questions and payoff are not judged'}")
    rows = [('first word at', m['first_word'], 's', .5, -1), ('first real change of picture', m['first_news'], 's', 2., -1), ('voice', 100 * m['talk'].mean(), '% of the time', 80, 1), ('words a second', m['wps'], '', None, 0), ('new picture every', L / max(1, (np.diff(m['news'].astype(int)) > 0).sum() + m['cut'].sum()), 's', 4., -1), ('longest stretch with nothing new', m['since'].max(), 's', 4., -1), ('captions over 20 characters a second', 100 * (m['cps'] > 20).mean(), '% of the time', 25, -1), ('movement all over the picture', 100 * (m['spots'] > .33).mean(), '% of the time', max(8., 1.5 * N.get('crowd', 8)), -1), ('drawing under the caption', 100 * (m['over'] > .05).mean(), '% of the time', 3, -1), ('longest time in one framing', m['hold'].max(), 's', 10., -1), ('loop seam (0 same picture, 60 hard cut)', m['seam'], '', 25, -1)]
    for a, v, u, lim, sgn in rows: print(f"  {'ok  ' if lim is None or (v - lim) * sgn >= 0 else 'LOOK'} {a:42s}{v:6.1f} {u}")
    runs = lambda v: ', '.join(f'{a / FPS:.1f}-{(b + 1) / FPS:.1f}' for a, b in spans(v)); bad = m['over'] > .05; bad.any() and print('  caption on top of a drawing at:', runs(bad)); m['bare'].any() and print('  empty dark set at:', runs(m['bare'] > 0))
    if st: print('  open questions: ' + '; '.join(f'{a:.0f}-{b:.0f} {x}' for a, b, x in st['open'])); un = [(a) for a in np.arange(0, st.get('done', L), 1.) if o['q'][min(len(t) - 1, int(a * FPS))] == 0]; print(f"  seconds with no open question: {len(un)}  {[int(x) for x in un]}\n  biggest payoff at {st['payoff']:.1f} s = {st['payoff'] / L:.0%} of the reel; story over at {st['done']:.1f} s, reel ends {L:.1f} s")
    print('  second by second (index, then what pushes it):'); 
    for s in range(0, int(L), 1): k = slice(s * FPS, (s + 1) * FPS); why = [f for f, v in o['F'].items() if v[k].mean() > .3]; print(f"   {s:3d} {r[k].mean():5.0f} {'#' * int(min(60, r[k].mean() / 5)):32s} {say(s, s + 1, w)[:34]:34s} {' '.join(why)}")
    print('  WORST MOMENTS (after allowing for the clock):'); [print(f"   {a:5.1f} s  x{v / 100:.2f}  {', '.join(FACT[f][2] + ' [' + FACT[f][1] + ']' for f in y) or 'nothing single'}\n           \"{say(a - 1.2, a + 1.2, w)}\"") for a, v, y in worst(o)]
def chart(o):
    m, t, r, L = o['m'], o['m']['t'], o['r'], o['L']; Wd, pad = 1800, 60; X = lambda s: int(pad + s / L * (Wd - 2 * pad)); im = np.full((760, Wd, 3), 24, np.uint8); P = lambda s, x, y, c=(200, 200, 200), z=.45: cv2.putText(im, s, (x, y), 0, z, c, 1, cv2.LINE_AA)
    n = 14; tw = (Wd - 2 * pad) // n; th = tw * 16 // 9
    for j in range(n): f = o['I'][min(len(t) - 1, int((j + .5) / n * L * FPS))]; im[30:30 + th, pad + j * tw:pad + j * tw + tw - 4] = cv2.resize(f, (tw - 4, th), interpolation=cv2.INTER_AREA)
    y0, hh = 30 + th + 190, 160; Y = lambda v: int(y0 - min(v, 260) / 260 * hh)
    for v in (100, 200): cv2.line(im, (pad, Y(v)), (Wd - pad, Y(v)), (60, 60, 60), 1); P(str(v), 20, Y(v) + 5)
    cv2.polylines(im, [np.array([[X(a), Y(v)] for a, v in zip(t, r)])], 0, (90, 160, 255), 2, cv2.LINE_AA)
    for a, v, y in worst(o): cv2.circle(im, (X(a), Y(np.interp(a, t, r))), 6, (60, 60, 240), -1); P(f'{a:.0f}s ' + '+'.join(y), min(X(a) + 8, Wd - 260), max(Y(np.interp(a, t, r)) - 10, 45 + th), (120, 120, 255))
    y = y0 + 24
    for f in o['F']:
        v = o['F'][f]; P(f, 4, y + 9, z=.38)
        for k in range(len(t)):
            if v[k] > .05: cv2.rectangle(im, (X(t[k]), y), (X(t[k] + 1 / FPS), y + 11), tuple(int(q) for q in np.array((90, 160, 255)) * v[k] + 24), -1)
        y += 16
    P('questions', 4, y + 9, z=.38)
    for i, (a, b, x) in enumerate(STORY.get(o['key'], {}).get('open', [])): yy = y + 15 * i; cv2.rectangle(im, (X(a), yy), (X(min(b, L)), yy + 11), (110, 150, 80), -1); P(x, X(a) + 4, yy + 10, (240, 240, 240), .36)
    for s in range(0, int(L) + 1, 5): P(str(s), X(s) - 6, y0 + 16, z=.38)
    P(f"{o['key']}   risk of leaving, index: 100 = average second of our older reels. Not a percentage.", pad, 20); cv2.imwrite(D + o['key'] + '.png', im)
def fit(pairs):
    """real curves in, weights out: least squares on the log of how fast people leave, pulled towards the weights above (a few reels cannot overrule them by accident)"""
    X, Y = [], []
    for csv, a in pairs:
        c = np.array([[float(v) for v in l.replace('%', '').split(',')[:2]] for l in open(csv) if l.strip() and l.strip()[0].isdigit()]); o = run(a); t = np.arange(1, min(int(o['L']), int(c[-1, 0])) + 1); S = np.interp(t, c[:, 0], c[:, 1]); h = np.clip(-np.diff(np.log(np.maximum(S, .5))), 1e-4, 1); tt = t[:-1] + .5; y = np.log(h) - np.log(base(tt)); f = np.array([[v[int(s * FPS):int((s + 1) * FPS)].mean() for v in o['F'].values()] for s in t[:-1]]); y = np.clip(y, np.median(y) - 1.2, np.median(y) + 1.2); X.append(f - f.mean(0)); Y.append(y - y.mean())      # one flat or jumpy second must not decide
    X, Y = np.concatenate(X), np.concatenate(Y); K = list(o['F']); p = np.log([FACT[k][0] for k in K]); lam = 12.; b = p + np.linalg.solve(X.T @ X + lam * np.eye(len(K)), X.T @ (Y - X @ p)); wt = {k: float(np.clip(np.exp(v), .7, 3)) for k, v in zip(K, b)}; json.dump(wt, open(HERE + '/retention_weights.json', 'w'), indent=1); print('old -> new', {k: (FACT[k][0], round(v, 2)) for k, v in wt.items()}, f'\nexplains {1 - np.var(Y - X @ b) / np.var(Y):.0%} of how leaving varies inside these reels (before: {1 - np.var(Y - X @ p) / np.var(Y):.0%})')
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; fresh = '--fresh' in sys.argv
    if a[0] == 'fit': fit(list(zip(a[1::2], a[2::2])))
    elif a[0] == 'normal':                                                 # what is normal: python3 retain.py normal A.mp4 B.mp4 ...
        O = [run(x) for x in a[1:]]; r = [o['r'].mean() for o in O]; k = 1 if scale() is None else None
        raw = [risk({f: v for f, v in o['F'].items()}, o['m']['t'], weights()).mean() for o in O]; json.dump(dict(risk=float(np.mean(raw)), craft=float(np.mean([craft(o['F'], o['m']['t']) for o in O])), crowd=float(np.mean([100 * (o['m']['spots'] > .33).mean() for o in O])), n=len(O)), open(HERE + '/retention_normal.json', 'w')); [print(f"{o['key'][:40]:40s} {o['L']:5.1f} s raw {x:.2f} news every {o['L'] / max(1, (np.diff(o['m']['news'].astype(int)) > 0).sum() + o['m']['cut'].sum()):.1f} s, scattered {100 * (o['m']['spots'] > .33).mean():.0f}%, seam {o['m']['seam']:.0f}, fast captions {100 * (o['m']['cps'] > 20).mean():.0f}%, voice {100 * o['m']['talk'].mean():.0f}%, longest nothing {o['m']['since'].max():.1f} s") for o, x in zip(O, raw)]
    else:
        for x in a: o = run(x, fresh); chart(o); json.dump(dict(t=o['m']['t'].tolist(), risk=o['r'].tolist(), worst=worst(o)), open(D + o['key'] + '.json', 'w')); report(o) if len(a) == 1 else print(f"{o['key'][:40]:40s} {o['L']:5.1f} s  faults x{o['craft']:.2f}  first 5 s {o['r'][:20].mean():4.0f}  worst " + ', '.join(f"{p[0]:.0f}s {'+'.join(p[2])}" for p in worst(o)))
