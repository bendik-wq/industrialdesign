"""Score a finished edit against film-craft rules. python3 check.py VIDEO SPEC.json
SPEC: {"cuts":[t...] hard cuts, "numbers":[t...] moments a big number has landed, "blinks":[[t0,t1]...] optional, "open":[t0,t1] first shot, "world":[[t0,t1]...] spans where he is off screen}
Prints PASS / LOOK per rule with the number behind it. LOOK means watch that moment again, not that it is wrong."""
import json, sys
import numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import measure as M
V, C = sys.argv[1], json.load(open(sys.argv[2])); R = M.fps(V); mot, lum, ink, eye, pg = [], [], [], [], None
for im in M.frames(V, w=320, h=180):
    s = cv2.resize(im, (160, 90), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32); d = np.abs(g - pg) if pg is not None else g * 0; mot.append(float(d.mean())); lum.append(float(g.mean())); eye.append(M.eye(g, d)); pg = g
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); k = (h[..., 1] > 150) & (h[..., 2] > 170); H = h[..., 0]; ink.append([float((k & m).mean()) for m in ((H < 5) | (H > 175), (H > 60) & (H < 80), (H > 100) & (H < 115))])  # red, green, blue marker
mot, lum, ink, eye = map(np.array, (mot, lum, ink, eye)); n = len(mot); at = lambda t: int(round(t * R)); ok = True
def say(good, name, txt): print(('PASS ' if good else 'LOOK ') + name.ljust(22) + txt)
still = float((mot[1:] < .8).mean()); say(still >= .12, 'stillness', f'{still:.0%} of frames nearly motionless (classic films measured: 16-23%; old drifting intros: 1%)')
b = np.convolve(mot, np.ones(12) / 12, 'same'); say(np.percentile(b, 90) / max(.3, np.percentile(b, 20)) > 4, 'contrast of energy', f'busiest passages move {np.percentile(b, 90) / max(.3, np.percentile(b, 20)):.1f}x more than the quietest (want 4x+: slow, then suddenly fast)')
for t in C.get('numbers', []):
    a = mot[at(t):at(t + 1.2)]; run = best = 0
    for v in a: run = run + 1 if v < 1.6 else 0; best = max(best, run)
    say(best / R >= .5, f'hold after {t:.1f}s', f'{best / R:.2f}s of calm after the number (want 0.5s+)')
for t in C.get('cuts', []):
    i = at(t); j = float(np.hypot(*((eye[max(0, i - 4):i - 1].mean(0) - eye[i + 1:i + 5].mean(0)) * [1, .5625]))); say(j < .17, f'eye jump at {t:.2f}s', f'{j:.2f} of frame width (films measured: middle value 0.10-0.15)')
    if C.get('blinks'): d = min(0 if a - .05 <= t <= b + .05 else min(abs(t - a), abs(t - b)) for a, b in C['blinks']); say(d <= .15, f'blink at {t:.2f}s', f'{d:.2f}s from his nearest blink')
th = .0006; multi = float(((ink > th).sum(1) > 1).mean()); say(multi < .08, 'one accent colour', f'{multi:.0%} of frames show two or more marker colours')
k = np.array_split(lum, 10); say(k[-1].mean() > 1.25 * k[0].mean(), 'light arc', 'brightness by tenth: ' + ' '.join(f'{v.mean():.0f}' for v in k))
if 'open' in C: a, b = C['open']; say(mot[at(a) + 1:at(b) - 1].mean() < 2, 'quiet opening', f'motion {mot[at(a) + 1:at(b) - 1].mean():.2f} in the first shot')
