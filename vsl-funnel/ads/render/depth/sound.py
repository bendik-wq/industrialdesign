"""Original score + sound design for a depth intro. python3 sound.py CUES.json OUT.wav
CUES: {"dur","voice":{"src":wav,"edl":[[src_in,src_out,out_t],...]},"hits":[[t,size]],"whoosh":[[t_peak,len,size]],"riser":[[t0,t1]],"ticks":[[t,semitone]],"mute":[[t0,t1]]}
Rules baked in: a whoosh peaks exactly on the cut, hits land on the word, music ducks under voice, and there is a hole of silence before the biggest hit."""
import json, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
C = json.load(open(sys.argv[1])); SR = 48000; N = int((C['dur'] + 1.5) * SR); t = np.arange(N) / SR; rng = np.random.default_rng(4)
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
lp = lambda x, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
fx, mu = np.zeros((N, 2)), np.zeros((N, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(b, x, at, g=1., pan=0.):
    i = int(at * SR); j = max(0, -i); i = min(max(0, i), N); x = x[j:max(j, j + N - i)]
    if len(x): b[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; b[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def hit(s):
    u = np.arange(int(2.2 * SR)) / SR; f = 38 + 70 * np.exp(-u * 16)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-u * (2.6 - s)); crack = bp(rng.normal(0, 1, len(u)), 900, 5200) * np.exp(-u * 38) * .5
    air = lp(rng.normal(0, 1, len(u)), 700) * np.exp(-u * 5) * .5; return np.tanh((body * 1.3 + crack + air) * 1.2) * s
def whoosh(L, s):
    n = int(L * 1.45 * SR); u = np.arange(n) / SR; pk = L; e = np.where(u < pk, (u / pk) ** 2.6, np.exp(-(u - pk) * 13)); x = rng.normal(0, 1, n); out = np.zeros(n)
    for k, (a, b) in enumerate(((180, 500), (500, 1400), (1400, 4200))): out += bp(x, a, b) * np.exp(-((np.minimum(u / pk, 1.2) - (.55 + .2 * k)) / .3) ** 2) * (1.6, 1.2, .9)[k]
    return out * e * s
for a, s in C['hits']: put(fx, hit(s), a, .62)
for a, L, s in C['whoosh']:
    w = whoosh(L, s); p = np.linspace(-.7, .7, len(w)); i = int((a - L) * SR); j = max(0, -i); i = max(0, i); m = min(len(w) - j, N - i)
    fx[i:i + m, 0] += w[j:j + m] * np.sqrt((1 - p[j:j + m]) / 2) * .8; fx[i:i + m, 1] += w[j:j + m] * np.sqrt((1 + p[j:j + m]) / 2) * .8
for a, b in C['riser']:
    n = int((b - a) * SR); u = np.linspace(0, 1, n); f = 110 * 2 ** (u * 2); x = sum(np.sin(2 * np.pi * np.cumsum(f * d) / SR) for d in (1, 1.007, 1.5)) * .16 + hp(rng.normal(0, 1, n), 2500) * .1 * u
    put(fx, x * u ** 2.4 * (1 - np.clip((u - .985) / .015, 0, 1)), a, .55)
for a, m in C['ticks']:
    u = np.arange(int(.5 * SR)) / SR; f = hz(74 + m); put(fx, (np.sin(2 * np.pi * f * u) + .4 * np.sin(2 * np.pi * f * 2.76 * u) * np.exp(-u * 30)) * np.exp(-u * 13) * (1 - np.exp(-u * 900)), a, .1, rng.uniform(-.5, .5))
def scribble(L, s):  # felt marker on board: filtered noise that surges with every change of direction
    n = int(L * SR); u = np.arange(n) / SR; ph = np.cumsum(2 * np.pi * (6.5 + 2.2 * np.sin(u * 5.1) + rng.uniform(-.6, .6))) / SR; e = np.abs(np.sin(ph)) ** .7 * (.75 + .25 * np.sin(u * 17)); x = bp(rng.normal(0, 1, n), 1300, 6800) + .55 * bp(rng.normal(0, 1, n), 420, 900)
    return x * e * np.minimum(1, np.minimum(u / .015, (L - u) / .03)).clip(0) * s
for a, b, s in C.get('pen', []): put(fx, scribble(b - a, s), a, .34, rng.uniform(-.35, .35))
# score: D minor, half-time pulse, opens up on the map
bar = 60 / 96 * 4; prog = [38, 34, 41, 36]
for k in range(int(C['dur'] / bar) + 2):
    r = prog[k % 4]; n = int(bar * 1.15 * SR); u = np.arange(n) / SR; e = np.minimum(u / .05, 1) * np.minimum((n / SR - u) / .3, 1); o = np.zeros(n)
    for m in (r, r + 12, r + 19, r + 24 + (3 if r in (38,) else 4)):
        for d in (.996, 1.004): o += ((u * hz(m) * d) % 1 - .5) * (.5 if m > r else .9)
    put(mu, lp(o, 380 + 260 * min(1, k / 6)) * e, k * bar, .085)
    for b in range(16):
        u = np.arange(int(.25 * SR)) / SR; m = r + 24 + [0, 7, 12, 7, 15, 7, 12, 19][b % 8] - (1 if r != 38 and b % 8 == 4 else 0); put(mu, lp(((u * hz(m)) % 1 - .5), 1500) * np.exp(-u * 15), k * bar + b * bar / 16, .075, .45 * (-1) ** b)
    for b in (0, 6, 8, 14): u = np.arange(int(.3 * SR)) / SR; put(mu, np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-u * 35)) / SR) * np.exp(-u * 13), k * bar + b * bar / 16, .3)
ir = rng.normal(0, 1, (int(1.9 * SR), 2)) * np.exp(-np.arange(int(1.9 * SR)) / SR * 3.4)[:, None]; ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda x, g: x + np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * g
mu, fx = wet(mu, .3), wet(fx, .22); env = np.ones(N)
for a, b in C['mute']: env *= 1 - np.clip((t - a) / .05, 0, 1) * np.clip((b - t) / .01, 0, 1)
mu *= env[:, None] * np.clip((C['dur'] + 1.2 - t) / 1.6, 0, 1)[:, None]
w = wave.open(C['voice']['src']); sr = w.getframerate(); v = np.zeros(N)
for a, b, at in C['voice']['edl']:
    w.setpos(int(a * sr)); x = np.frombuffer(w.readframes(int((b - a) * sr)), '<i2').astype(float) / 32768; f = int(.012 * sr); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); i = int(at * SR); v[i:i + len(x)] += x
v = hp(v, 85); v += bp(v, 2500, 6000) * .35; lev = np.sqrt(lp(v ** 2, 8, 1).clip(1e-9)); v *= (0.12 / np.maximum(lev, .03)) ** .45; v *= .2 / np.sqrt((v[np.abs(v) > .02] ** 2).mean())
duck = 1 - .55 * np.clip(np.sqrt(lp(v ** 2, 4, 1).clip(0)) / .08, 0, 1)
mix = np.tanh((v[:, None] * 1.4 + mu * duck[:, None] * C.get('music', .85) + fx * (.2 + .8 * duck[:, None])) * 1.05); mix /= np.abs(mix).max() / .92
o = wave.open(sys.argv[2], 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix[:int(C['dur'] * SR)] * 32767).astype('<i2').tobytes()); o.close()
