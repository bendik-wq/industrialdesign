"""Clean mix: Josh's real voice and room tone, no effects. python3 voice.py CUES.json OUT.wav [pad_db]
pad_db (e.g. -30, relative to the voice) adds soft held chords only: no drums, no arpeggio, no whooshes. Leave it out for voice alone."""
import json, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
C = json.load(open(sys.argv[1])); SR = 48000; N = int(C['dur'] * SR); pad = float(sys.argv[3]) if len(sys.argv) > 3 else None
w = wave.open(C['voice']['src']); sr, ch = w.getframerate(), w.getnchannels(); assert ch == 1 and w.getsampwidth() == 2
def get(a, b):
    w.setpos(int(a * sr)); x = np.frombuffer(w.readframes(int((b - a) * sr)), '<i2').astype(float) / 32768; return x if sr == SR else resample_poly(x, SR, sr)
hp = lambda x: sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), x)
E = C['voice']['edl']; F = int(.03 * SR); ramp = np.sin(np.linspace(0, np.pi / 2, F))
# quietest 0.5 s near the lines = the real sound of the room; looped with crossfades so no gap goes dead
best = None
for a, b, _ in E:
    x = hp(get(max(0, a - 6), b + 6)); L = SR // 2
    for i in range(0, len(x) - L, L // 5):
        p = np.sqrt((x[i:i + L] ** 2).mean())
        if p > 1e-5 and (best is None or p < best[0]): best = (p, x[i:i + L].copy())
r, X = best[1], int(.12 * SR); fi = np.sin(np.linspace(0, np.pi / 2, X)); room = np.zeros(N + SR); i = 0
while i < N: s = r.copy(); s[:X] *= fi; s[-X:] *= fi[::-1]; room[i:i + len(s)] += s[:len(room) - i]; i += len(r) - X
v, cover = np.zeros(N), np.zeros(N)
for a, b, at in E:
    x = hp(get(a, b)); i = int(at * SR); x = x[:N - i]; e = np.ones(len(x)); e[:F] = ramp
    if at + b - a < C['dur'] - .05: e[-F:] = ramp[::-1]
    v[i:i + len(x)] += x * e; cover[i:i + len(x)] = np.maximum(cover[i:i + len(x)], e)
v += room[:N] * np.sqrt(np.clip(1 - cover ** 2, 0, 1)); out = np.stack([v, v], 1)
if pad is not None:
    t = np.arange(N) / SR; p = np.zeros((N, 2)); bar = 5.0
    for k, ch_ in enumerate(([50, 57, 62, 65], [46, 53, 58, 62], [53, 57, 60, 65], [48, 55, 60, 64], [50, 57, 62, 65])):
        e = np.clip((t - k * bar + 1.2) / 2.4, 0, 1) * np.clip(((k + 1) * bar + 1.2 - t) / 2.4, 0, 1); e = np.sin(e * np.pi / 2)
        for j, m in enumerate(ch_):
            f = 440 * 2 ** ((m - 69) / 12)
            for c, d in ((0, .9985), (1, 1.0015)): p[:, c] += e * (np.sin(2 * np.pi * f * d * t + j) + .18 * np.sin(4 * np.pi * f * d * t))
    sp = np.sqrt((v[np.abs(v) > .02] ** 2).mean()); out += p / np.sqrt((p ** 2).mean()) * sp * 10 ** (pad / 20)
out *= .9 / np.abs(out).max(); o = wave.open(sys.argv[2], 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((out * 32767).astype('<i2').tobytes()); o.close(); print('room tone', round(20 * np.log10(best[0]), 1), 'dBFS')
