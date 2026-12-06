"""Original dramatic bed for talking-head reels: syncopated FM electric piano, sub pulse, swelling pad,
filter that opens after the hook. Eerie, hypnotic, 'everything in its place' mood (original composition).
python3 dramatic_bed.py out.wav seconds [seed]"""
import numpy as np, sys, wave

SR = 44100
T = float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
n = int(SR * T); t = np.arange(n) / SR
rng = np.random.default_rng(seed)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
BPM = 104; beat = 60 / BPM; bar = 4 * beat

# C minor world, unresolved: Cm(add9) / Abmaj7#11 / Fm9 / Ebmaj7/G (one bar each)
prog = [[48, 55, 62, 63, 67], [44, 51, 55, 60, 62], [41, 48, 51, 55, 56], [43, 51, 55, 58, 62]]
bass = [36, 32, 29, 31]
shift = seed % 3  # small variation between reels: transpose 0 / -2 / +1 semitones
shift = [0, -2, 1][shift]

L = np.zeros(n); R = np.zeros(n)

def add(sig, start, pan=0.5):
    i0 = max(0, int(start * SR))
    if i0 >= n: return
    sig = sig[: n - i0]
    L[i0:i0 + len(sig)] += sig * (1 - pan); R[i0:i0 + len(sig)] += sig * pan

def rhodes(m, dur, vel):
    tt = np.arange(int(dur * SR)) / SR; f = hz(m + shift)
    idx = 2.2 * np.exp(-tt * 6) + 0.3
    mod = np.sin(2 * np.pi * f * 1.0 * tt) * idx
    car = np.sin(2 * np.pi * f * tt + mod) + 0.18 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 14)
    env = (1 - np.exp(-tt * 300)) * np.exp(-tt * 1.4)
    trem = 1 + 0.18 * np.sin(2 * np.pi * 4.2 * tt)
    return car * env * trem * vel

# syncopated stab pattern within a bar (in beats): 0, 0.75, 1.5, 2.5, 3.25
pattern = [(0, 1.0), (0.75, 0.6), (1.5, 0.8), (2.5, 0.7), (3.25, 0.55)]
nbars = int(T / bar) + 1
for b in range(nbars):
    ch = prog[b % 4]
    for off, v in pattern:
        s = b * bar + off * beat + rng.normal(0, 0.008)
        for k, m in enumerate(ch[1:]):
            add(rhodes(m, beat * 1.6, 0.05 * v / (1 + 0.25 * k)), s + k * 0.006, 0.35 + 0.3 * (k % 2))

# sub bass pulse, enters after bar 2
for b in range(2, nbars):
    for q in range(4):
        s = b * bar + q * beat; tt = np.arange(int(beat * 0.9 * SR)) / SR
        f = hz(bass[b % 4] + shift)
        sig = np.sin(2 * np.pi * f * tt) * (1 - np.exp(-tt * 200)) * np.exp(-tt * 3) * 0.16
        add(sig, s)

# soft heartbeat kick on 1 and 3 after bar 4
for b in range(4, nbars):
    for q in (0, 2):
        s = b * bar + q * beat; tt = np.arange(int(0.35 * SR)) / SR
        f = 48 + 60 * np.exp(-tt * 30)
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * 0.22
        add(sig, s)

# swelling pad (whole chord, detuned saws softened), breathes in each 4 bars
pad = np.zeros(n)
for b in range(nbars):
    ch = prog[b % 4]; a = b * bar
    seg = (t >= a) & (t < a + bar + 0.5)
    for m in ch:
        for det in (-0.08, 0.08):
            f = hz(m + 12 + shift) * 2 ** (det / 12)
            pad[seg] += np.sin(2 * np.pi * f * t[seg]) * 0.012
swell = 0.4 + 0.6 * (0.5 - 0.5 * np.cos(2 * np.pi * t / (4 * bar)))
L += pad * swell; R += np.roll(pad * swell, 300)

# high glass bells, sparse
for s in np.arange(bar * 4, T - 2, bar * 2):
    m = rng.choice([79, 82, 84, 86]); tt = np.arange(int(3 * SR)) / SR
    add(np.sin(2 * np.pi * hz(m + shift) * tt) * np.exp(-tt * 1.2) * 0.03 * (1 - np.exp(-tt * 90)), s + beat * 1.5, rng.uniform(.2, .8))

# tape echo
for dly, g in ((beat * 0.75, .3), (beat * 1.5, .18), (beat * 3, .1)):
    k = int(dly * SR); L[k:] += R[:-k] * g; R[k:] += L[:-k] * g

# filter: dark for the hook, opens over seconds 3-9 (one-pole lowpass with moving cutoff)
def lp(x, fc):
    from scipy.signal import lfilter
    y = np.empty_like(x); zi = np.zeros(1)
    for i in range(0, len(x), 512):
        a = 1 - np.exp(-2 * np.pi * fc[i] / SR)
        y[i:i + 512], zi = lfilter([a], [1, a - 1], x[i:i + 512], zi=zi)
    return y
cut = 500 + 11000 * np.clip((t - 3) / 6, 0, 1) ** 2
L = lp(L, cut); R = lp(R, cut)

fade = np.clip(t / 1.0, 0, 1) * np.clip((T - t) / 2.5, 0, 1)
st = np.stack([L, R], 1) * fade[:, None]; st /= np.abs(st).max() / 0.8
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
