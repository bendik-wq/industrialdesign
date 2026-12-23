"""Exact word times for a cut. The film's word list guesses times (up to a second wrong, words missing at cut edges); this one is told what he says in every clip and only finds WHEN, then snaps each word that follows a pause to the real onset in the sound.
    python3 retention_align.py CUTS.json OUT.json [reel ...]      CUTS = {reel: [[from, to, "what he says"], ...]}  OUT = {reel: [[start, end, word], ...]} in clean seconds
About 10 s per 28 s of speech on one core. Needs $LF/env.sh."""
import json, os, sys, wave, numpy as np, torch, whisper
from scipy.signal import resample_poly
import retention_edges as E
torch.set_num_threads(1); w = wave.open(E.LF + '/final.wav')
def cut(a, b): w.setpos(int((a + E.OFF) * 48000)); return resample_poly(np.frombuffer(w.readframes(int((b - a) * 48000)), np.int16).reshape(-1, 2).mean(1) / 32768, 1, 3).astype(np.float32)
def align(m, tk, C):
    """C = clips that fit in 29 s together"""
    from whisper.timing import find_alignment
    S = np.zeros(4800, np.float32); x = [S]; at = []; n = len(S)
    for a, b, t in C: q = cut(a, b); at.append(n / 16000); x += [q, S]; n += len(q) + len(S)
    x = np.concatenate(x); mel = whisper.log_mel_spectrogram(whisper.pad_or_trim(x), m.dims.n_mels); al = find_alignment(m, tk, tk.encode(' ' + ' '.join(c[2] for c in C)), mel, min(3000, len(x) // 160))
    W = [(i, k) for i, c in enumerate(C) for k in c[2].split()]; o = []; j = 0; buf = ''
    for y in al:                                                            # whisper may split a word in pieces: glue them back
        if not y.word.strip(): continue
        if not buf: t0 = y.start
        buf += y.word.strip()
        if j < len(W) and buf == W[j][1]: o.append([W[j][0], t0, y.end, buf]); buf = ''; j += 1
    assert j == len(W), (j, len(W), buf, W[j:j + 3]); R = []
    for i, (a, b, t) in enumerate(C):
        q = [[a + s - at[i], a + e - at[i], k] for c, s, e, k in o if c == i]; sp = E.speech(a, b, gap=.12); on = [p[0] for p in sp]; q[0][0] = on[0] if abs(on[0] - q[0][0]) < .8 else q[0][0]
        for n_, z in enumerate(q):
            z[0] = float(np.clip(z[0], a, b)); d = [abs(v - z[0]) for v in on]
            if n_ and min(d) < .16: z[0] = on[int(np.argmin(d))]
            for p, r in zip(sp, sp[1:]):                                     # a word cannot start in a pause: it starts when the voice comes back
                if n_ and p[1] - .08 <= z[0] < r[0]: z[0] = r[0]
        for n_, (y, z) in enumerate(zip(q, q[1:])): z[0] = max(z[0], y[0] + .06)
        for n_, z in enumerate(q):
            nx = q[n_ + 1][0] if n_ + 1 < len(q) else b; off = [p[1] for p in sp if p[0] <= z[0] + .05]; z[1] = min(nx, max(z[0] + .06, off[-1] if off else nx), b)
        R += [[round(s, 3), round(e, 3), k] for s, e, k in q]
    return R
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); out = sys.argv[2]; O = json.load(open(out)) if os.path.exists(out) else {}; m = whisper.load_model('small.en'); tk = whisper.tokenizer.get_tokenizer(False)
    for k in sys.argv[3:] or J:
        g, L = [[]], 0; R = []
        for c in J[k]:
            d = c[1] - c[0] + .3
            if L + d > 28: g.append([]); L = 0
            g[-1].append(c); L += d
        for C in g: R += align(m, tk, C)
        O[k] = R; json.dump(O, open(out, 'w')); print(k, len(R), 'words', flush=True)
