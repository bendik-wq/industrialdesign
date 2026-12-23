"""Cut edges against the real sound, so no word is clipped and no dead air is kept.
    python3 retention_edges.py speech A B            where he is really speaking between clean seconds A and B (from the sound, not from the word guesses)
    python3 retention_edges.py check FILE.json|NAME  every edge of a reel (stories.py name, or a json {name: [[a,b],...]}): is it in a silence, and how far is the nearest quiet spot
    python3 retention_edges.py snap A B              best edges for a clip that should hold the words between A and B
Time in $LF/final.wav = clean time + 14.681 s. Needs $LF/env.sh."""
import json, os, sys, wave, numpy as np
LF = os.environ['LF']; HERE = os.path.dirname(os.path.abspath(__file__)); OFF = int(os.environ.get('HEADF', 352)) * 1001 / 24000; HOP = .005
def env():
    p = LF + '/lab/retention/env.npy'
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); from scipy.signal import butter, sosfilt
        w = wave.open(LF + '/final.wav'); sr = w.getframerate(); h = int(sr * HOP); so = butter(4, [90, 7000], 'band', fs=sr, output='sos'); z = np.zeros((so.shape[0], 2)); o = []
        while True:
            q = np.frombuffer(w.readframes(h * 4000), np.int16).reshape(-1, 2)
            if not len(q): break
            x, z = sosfilt(so, q.mean(1) / 32768, zi=z); x = x[:len(x) // h * h].reshape(-1, h); o.append(np.sqrt((x ** 2).mean(1)))
        np.save(p, np.concatenate(o).astype(np.float32))
    return np.load(p)
E_ = 20 * np.log10(np.maximum(env(), 1e-6)); E_ = 10 * np.log10(np.convolve(10 ** (E_ / 10), np.ones(3) / 3, 'same')); ix = lambda t: int(round((t + OFF) / HOP)); tm = lambda i: i * HOP - OFF
def levels(a, b):
    """local room tone and voice level (dB) in the 12 s around"""
    q = E_[max(0, ix(a) - 1200):ix(b) + 1200]; return np.percentile(q, 5), np.percentile(q, 90)
def thr(a, b): n, v = levels(a, b); return n + max(6., .30 * (v - n))
def speech(a, b, gap=.09, short=.04):
    """stretches of voice [(from, to)] in clean seconds; joins holes shorter than gap"""
    t = thr(a, b); q = E_[ix(a):ix(b)] > t; o = []
    for i, v in enumerate(q):
        if v: 
            if o and (i - o[-1][1]) * HOP < gap: o[-1][1] = i + 1
            else: o.append([i, i + 1])
    return [(a + i * HOP, a + j * HOP) for i, j in o if (j - i) * HOP >= short]
def edge(t, side):
    """side 'in': words start after t. 'out': words end before t. -> level at the edge above room tone (dB), voice inside 60 ms, text"""
    n, v = levels(t, t); i = ix(t); at = E_[i - 2:i + 3].mean() - n; T = thr(t, t) - n; q = E_[i - 60:i + 60] - n; quiet = np.where(q < T * .8)[0] - 60; near = quiet[np.argmin(abs(quiet))] * HOP if len(quiet) else 9.
    return at, T, near
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'speech':
        a, b = map(float, sys.argv[2:4]); W = [x for x in json.load(open(LF + '/words.json')) if a - .3 <= x[0] <= b]; print('room %.0f dB, voice %.0f dB, line %.0f dB' % (*levels(a, b), thr(a, b))); last = None
        for x, y in speech(a, b): print(f"{x:8.2f} -{y:8.2f}  {'' if last is None else f'(quiet {x - last:.2f})':14s}", ' '.join(f'{w[2]}' for w in W if x - .08 <= (w[0] + min(w[1], w[0] + .4)) / 2 < y + .08)); last = y
    elif m == 'snap':
        a, b = map(float, sys.argv[2:4]); s = speech(a - .3, b + .4); s = [x for x in s if x[1] > a and x[0] < b]; print(round(s[0][0] - .06, 2), round(s[-1][1] + .10, 2), s)
    elif m == 'check':
        src = sys.argv[2]
        if src.endswith('.json'): R = json.load(open(src))
        else: sys.path.insert(0, HERE + '/../reels_motion'); import stories; R = {k: v['clips'] for k, v in stories.REELS.items() if src in (k, 'all')}
        for k, c in R.items():
            print(k, 'total before tightening %.1f s' % sum(b - a for a, b in c))
            for a, b in c:
                o = []
                for t, s in ((a, 'in'), (b, 'out')): at, T, near = edge(t, s); o.append(f"{s} {t:8.2f} {'ok  ' if at < T else 'LOUD'} {at:4.0f}/{T:.0f} dB" + (f' quiet at {t + near:.2f}' if at >= T else ''))
                sp = speech(a, b); hole = [(round(x[1], 2), round(y[0] - x[1], 2)) for x, y in zip(sp, sp[1:]) if y[0] - x[1] > .45]; print('  ', ' | '.join(o), '| voice', round(sp[0][0] - a, 2), 'after in,', round(b - sp[-1][1], 2), 'before out', ('| holes ' + str(hole)) if hole else '')
