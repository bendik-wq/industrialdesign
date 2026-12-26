"""Second cut (loop, one contract carries the story) of the reel "impossible" in the professional look: which pieces of the take, in which order, on whole frames; voice and words follow from it.
    python3 pro2_cut.py frames     source frames that are needed (for ../lab/studio_cut.py)
    python3 pro2_cut.py voice OUT.wav"""
import json, os, sys, wave
import numpy as np
F = 24000 / 1001; LF = os.environ['LF']
# (from, to) in seconds of clean.mp4; edges set by eye on the spectrogram: 40 to 60 ms before a word, after its last sound
SEG = [(24.36, 25.70), (25.80, 27.30),                                                   # 0 1   it is impossible / impossible, it's a scam
       (47.53, 48.70), (49.67, 51.30), (52.20, 55.12),                                   # 2 3 4 my first ever deal / 100% vendor finance / pulled out six figures
       (34.41, 36.36), (37.76, 38.89), (39.81, 42.04),                                   # 5 6 7 someone who's literally / done the deals that the / most acquirers out there say is impossible
       (42.42, 45.02), (61.93, 65.33),                                                   # 8 9   my billionaire mentor / a guy that has a 30, 40 year career
       (45.39, 45.84), (46.04, 47.37), (55.73, 56.35), (57.15, 57.60), (56.38, 57.05),   # 10-14 I said / check out the deal / and he goes / (breath) / amazing
       (67.21, 70.42), (72.37, 73.33),                                                   # 15 16 I've actually never seen someone pull off a deal like you / that says something
       (.60, 3.58), (10.80, 13.58), (6.17, 9.05)]                                        # 17-19 motivated to sell outside of financial gain / happy to accept money over time / only these will accept no money down
FR = [(round(a * F), round(b * F)) for a, b in SEG]; N = sum(b - a for a, b in FR); SRC = [f for a, b in FR for f in range(a, b)]; START = np.cumsum([0] + [b - a for a, b in FR]).tolist()
PIECE = [i for i, (a, b) in enumerate(FR) for _ in range(a, b)]
WORDS = [(14.96, 'You'), (15.08, 'go'), (15.24, 'out'), (15.48, 'there,'), (15.76, 'most'), (16.12, 'people'), (16.48, 'who'), (17.36, 'teach'), (17.56, 'you'), (17.76, 'how'), (17.93, 'to'), (18.04, 'buy'), (18.26, 'businesses,'),
         (21.84, 'they'), (21.96, 'will'), (22.12, 'say'), (22.32, '100%'), (22.98, 'vendor'), (23.28, 'finance.'), (24.40, 'It'), (24.60, 'is'), (24.80, 'impossible,'), (25.86, 'impossible,'), (26.50, "it's"), (26.64, 'a'), (26.76, 'scam.'),
         (34.46, "I'm"), (34.80, 'saying'), (35.01, 'this'), (35.27, 'as'), (35.45, 'someone'), (35.71, "who's"), (35.95, 'literally'), (37.77, 'done'), (37.94, 'the'), (38.19, 'deals'), (38.47, 'that'), (38.68, 'the'), (39.85, 'most'), (40.13, 'acquirers'), (40.78, 'out'), (40.92, 'there'), (41.03, 'say'), (41.23, 'is'), (41.34, 'impossible.'),
         (42.44, 'Now'), (42.62, 'when'), (42.77, 'I'), (42.92, 'showed'), (43.66, 'it'), (43.82, 'to'), (43.96, 'my'), (44.12, 'billionaire'), (44.52, 'mentor,'), (45.42, 'I'), (45.48, 'said,'), (46.08, 'check'), (46.26, 'out'), (46.46, 'the'), (46.59, 'deal'), (46.78, 'that'), (46.95, 'I'), (47.08, 'did,'), (47.58, 'my'), (47.72, 'first'), (48.04, 'ever'), (48.29, 'deal,'),
         (49.70, '100%'), (50.25, 'vendor'), (50.62, 'finance,'), (52.23, 'pulled'), (52.42, 'out'), (52.60, 'six'), (52.86, 'figures'), (53.20, 'cash'), (53.50, 'straight'), (53.83, 'away'), (54.10, 'for'), (54.52, 'myself'),
         (55.78, 'and'), (55.88, 'he'), (56.02, 'goes,'), (56.42, 'amazing.'), (57.92, 'Fantastic.'), (58.51, "I've"), (58.68, 'never'), (59.00, 'seen'), (59.32, 'something'), (59.60, 'like'), (59.80, 'this'), (60.00, 'before.'),
         (61.97, 'this'), (62.06, 'is'), (62.18, 'a'), (62.30, 'guy'), (62.45, 'that'), (62.62, 'has'), (62.84, 'a'), (63.05, '30,'), (63.45, '40'), (63.70, 'year'), (63.90, 'career'), (64.30, 'in'), (64.57, 'corporate'), (64.82, 'finance.'), (67.24, "I've"), (67.50, 'actually'), (67.84, 'never'), (67.98, 'seen'), (68.38, 'someone'), (68.76, 'pull'), (69.38, 'off'), (69.54, 'a'), (69.66, 'deal'), (69.84, 'like'), (70.12, 'you.'), (72.41, 'That'), (72.55, 'says'), (72.76, 'something.'),
         (.65, 'You'), (.76, 'want'), (.87, 'to'), (.98, 'look'), (1.09, 'for'), (1.22, 'people'), (1.42, 'who'), (1.53, 'are'), (1.65, 'motivated'), (1.98, 'to'), (2.13, 'sell'), (2.25, 'outside'), (2.77, 'of'), (2.88, 'financial'), (3.18, 'gain,'),
         (6.21, 'only'), (6.44, 'these'), (6.90, 'types'), (7.12, 'of'), (7.24, 'people'), (7.44, 'will'), (7.66, 'accept'), (8.00, 'no'), (8.30, 'money'), (8.50, 'down'), (8.74, 'deals.'), (10.85, 'People'), (11.07, 'who'), (11.23, 'are'), (11.35, 'happy'), (11.55, 'to'), (11.77, 'accept'), (12.11, 'money'), (12.62, 'over'), (12.99, 'time.')]
def out(t):
    """second of the take -> second of the reel"""
    for (a, b), s in zip(FR, START):
        if a / F - .02 <= t < b / F: return (s + t * F - a) / F
    raise ValueError(t)
W = sorted((out(t), w) for t, w in WORDS if any(a / F - .02 <= t < b / F for a, b in FR))
def voice(path):
    w = wave.open(LF + '/final.wav'); sr = w.getframerate(); ch = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32); n = round(N / F * sr); y = np.zeros((n, ch), np.float32); r = round(.010 * sr)
    for (a, b), s in zip(FR, START):
        i, j, k = round(a / F * sr), round(b / F * sr), round(s / F * sr); lo, hi = max(0, i - r // 2), j + r // 2; p = x[lo:hi].copy(); q = np.sin(np.linspace(0, np.pi / 2, r))[:, None]; p[:r] *= q; p[-r:] *= q[::-1]; k0 = k - (i - lo); c = max(0, -k0); p = p[c:]; k0 = max(0, k0); p = p[:n - k0]; y[k0:k0 + len(p)] += p
    o = wave.open(path, 'wb'); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.clip(np.round(y), -32768, 32767).astype(np.int16).tobytes()); o.close()
if __name__ == '__main__':
    if sys.argv[1] == 'frames': print(' '.join(f'{a}-{b - 1}' for a, b in FR))
    else: voice(sys.argv[2]); print(N, 'frames', round(N / F, 2), 's')
