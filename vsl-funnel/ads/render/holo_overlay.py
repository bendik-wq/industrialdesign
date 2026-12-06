"""Add holographic liquid-glass 3D elements (rendered in Blender by blender_holo.py) onto the dramatic reels,
timed to the exact spoken word, with a soft glass shimmer on each pop-in.
python3 holo_overlay.py REELS_DIR DRAMATIC_DIR ASSETS_DIR OUT_DIR"""
import json, os, re, subprocess, sys, glob
import numpy as np, wave

REELS, DRAM, ASSETS, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
words = json.load(open(os.path.join(REELS, 'words.json')))
FPS, ASSET_W, Y = 30, 820, 150          # element width and top offset on the 1080x1920 frame
MIN_START, MIN_GAP = 3.5, 4.5           # keep clear of the on-screen hook; space the pops out

def norm(w): return re.sub(r'[^a-z0-9$.]', '', w.lower()).strip('.')

# (asset folder, matcher over a window of normalised words starting at i)
RULES = [
    ('100M', lambda w, i: w[i] in ('$100', '100') and 'million' in w[i + 1:i + 3]),
    ('200M', lambda w, i: w[i] in ('$200', '200') and 'million' in w[i + 1:i + 3]),
    ('3M', lambda w, i: w[i] in ('$3', '3') and w[i + 1:i + 2] == ['million']),
    ('150K', lambda w, i: w[i] in ('150k', '$150k', '150', '$150')),
    ('85K', lambda w, i: w[i] in ('$85000', '85000', '$85', '85')),
    ('3CMODEL', lambda w, i: w[i] in ('3c', '3cs') or (w[i] in ('3', 'three') and w[i + 1:i + 2] in (['c'], ['cs'], ['seam']))),
    ('DSCR15x', lambda w, i: w[i] == 'dscr'),
    ('300K', lambda w, i: w[i] in ('300k', '$300k')),
    ('500K', lambda w, i: w[i] == 'half' and w[i + 1:i + 3] == ['a', 'million']),
    ('02M', lambda w, i: w[i] in ('$0', 'zero') and w[i + 1:i + 2] == ['to'] and any(x in ('$2', '2', 'a') for x in w[i + 2:i + 4])),
    ('MONOPOLY', lambda w, i: w[i] == 'monopoly'),
    ('20UNITS', lambda w, i: w[i] == '20' and any(x.startswith('unit') for x in w[i + 1:i + 3])),
    ('ROLLUP', lambda w, i: w[i] == 'roll' and w[i + 1:i + 2] == ['up']),
    ('815x', lambda w, i: w[i] in ('8x', '8') and any(x in ('15x', '15') for x in w[i + 1:i + 4])),
]

def shimmer(path):
    sr = 44100; t = np.arange(int(1.4 * sr)) / sr; rng = np.random.default_rng(3)
    noise = rng.normal(0, 1, len(t)); sweep = np.convolve(noise, np.ones(8) / 8, 'same')
    whoosh = sweep * np.exp(-((t - 0.18) / 0.12) ** 2) * 0.25
    bell = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1568, 3.5), (2349, 4.5), (3136, 6))) * 0.08
    bell *= np.clip((t - 0.12) * 40, 0, 1)
    sig = whoosh + bell; st = np.stack([sig, np.roll(sig, 400)], 1); st /= np.abs(st).max() / 0.6
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()

SFX = os.path.join(OUT, '_shimmer.wav'); shimmer(SFX)

ONLY = os.environ.get('ONLY', '')
for reel, ws in sorted(words.items()):
    if ONLY and not reel.startswith(ONLY): continue
    name = reel.replace('.mp4', '')
    src = os.path.join(DRAM, f'{name}_dramatic.mp4'); dst = os.path.join(OUT, f'{name}_holo.mp4')
    if not os.path.exists(src) or os.path.exists(dst): continue
    w = [norm(x[0]) for x in ws]; total = ws[-1][2] if ws else 0
    cues, used = [], set()
    for i in range(len(w)):
        for asset, ok in RULES:
            if asset in used or not os.path.exists(os.path.join(ASSETS, asset, '0060.png')): continue
            try: hit = ok(w, i)
            except IndexError: hit = False
            if hit and ws[i][1] >= MIN_START and all(abs(ws[i][1] - c[1]) >= MIN_GAP for c in cues):
                cues.append((asset, max(0, ws[i][1] - 0.25))); used.add(asset)
    # CTA: last "owner" in the final third
    for i in range(len(w) - 1, -1, -1):
        if w[i] == 'owner' and ws[i][1] > total * 0.66 and os.path.exists(os.path.join(ASSETS, 'OWNER', '0060.png')):
            cues = [c for c in cues if abs(c[1] - ws[i][1]) >= 3] + [('OWNER', max(0, ws[i][1] - 0.25))]; break
    cues.sort(key=lambda c: c[1])
    if not cues:
        print(name, 'no cues'); continue
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', src]
    for asset, t0 in cues:
        cmd += ['-itsoffset', f'{t0:.3f}', '-framerate', str(FPS), '-i', os.path.join(ASSETS, asset, '%04d.png')]
    for asset, t0 in cues:
        cmd += ['-itsoffset', f'{t0:.3f}', '-i', SFX]
    fc, last = [], '0:v'
    for k, (asset, t0) in enumerate(cues, 1):
        fc.append(f'[{k}:v]scale={ASSET_W}:-1,format=rgba[e{k}]')
        fc.append(f'[{last}][e{k}]overlay=x=(W-w)/2:y={Y}:eof_action=pass[v{k}]'); last = f'v{k}'
    n = len(cues); amix = ''.join(f'[{n + k}:a]' for k in range(1, n + 1))
    fc.append(f'{amix}amix=inputs={n}:normalize=0,volume=0.7[sfx]')
    fc.append('[0:a][sfx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]')
    cmd += ['-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[a]',
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', dst]
    subprocess.run(cmd, check=True)
    print(name, ', '.join(f'{a}@{t:.1f}s' for a, t in cues), flush=True)
