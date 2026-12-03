"""Liquid-glass version of a long-form: glass callouts rendered in Remotion over their slice of the clean cut,
spliced back in with ffmpeg, plus the premium caption track.
    python3 glass_longform.py edits/too_smart.json CLEAN_CUT.mp4 OUT.mp4"""
import json, os, subprocess, sys
spec_p, clean, out = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); REM = os.path.join(HERE, '..', 'remotion')
spec = json.load(open(spec_p))
work = spec['work'] + '_glass'; os.makedirs(work, exist_ok=True)
FPS = 24000 / 1001


def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: raise SystemExit(c[:300] + '\n' + r.stderr[-3000:])
    return r.stdout


plan_p = f'{work}/plan.json'
ps = dict(spec, plan_only=plan_p, captions='premium')
json.dump(ps, open(f'{work}/plan_spec.json', 'w'))
subprocess.run(f'python3 {HERE}/edit_longform.py {work}/plan_spec.json', shell=True, capture_output=True)
plan = json.load(open(plan_p))

# Remotion reads the clean cut over a local HTTP server (python3 -m http.server 8765 in the clean cut's folder)
VIDEO_URL = f'http://127.0.0.1:8765/{os.path.basename(clean)}'
BUNDLE = os.environ.get('GLASS_BUNDLE')  # prebuilt `npx remotion bundle --public-dir=<empty>` output

import io
import numpy as np
from PIL import Image
from rembg import remove, new_session
SEG = new_session('u2netp')


def face_left(t0, t1, step=0.5):
    """leftmost x (1080p) of Josh's head+hair over the window, from his silhouette; the top band of the
    silhouette is the head, so a raised hand there only makes the safe area smaller"""
    xs, t = [], t0
    while t <= t1:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', clean, '-frames:v', '1', '-vf', 'scale=480:270',
                            '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        if b:
            m = np.array(remove(Image.open(io.BytesIO(b)).convert('RGB'), session=SEG, only_mask=True)) > 128
            ys = np.where(m.any(1))[0]
            if len(ys):
                band = m[ys[0]:ys[0] + 76]
                cols = np.where(band.any(0))[0]
                if len(cols): xs.append(cols[0] * 4)
        t += step
    return min(xs) if xs else 600


HEAD = ['drop', 'bloom', 'lens']; LIST = ['slide', 'stack']
hi = li = 0
segs = []
for i, c in enumerate(plan['callouts']):
    if c.get('rows'):
        rows = c['rows']
        if len(rows) == 2 and rows[0][0] == '-' and rows[1][0] == '+': var = 'versus'
        else: var = LIST[li % 2]; li += 1
    else:
        var = HEAD[hi % 3]; hi += 1
    lead = 6
    f0 = max(0, round(c['start'] * FPS) - lead)
    nf = round((c['end'] - c['start']) * FPS) + lead + 14
    fx = face_left(f0 / FPS, (f0 + nf) / FPS)
    props = {'videoSrc': VIDEO_URL, 'startFrame': f0, 'durationInFrames': nf, 'variant': var, 'lead': lead, 'maxRight': int(max(470, fx - 50))}
    if c.get('rows'): props['rows'] = c['rows']
    else: props['h'] = c['h']
    seg = f'{work}/seg_{i:02d}.mp4'
    segs.append((seg, f0 / FPS, nf / FPS))
    if os.path.exists(seg): continue
    json.dump(props, open(f'{work}/seg_{i:02d}.json', 'w'))
    print(f'seg {i:02d} {var:7s} {f0 / FPS:7.1f}s +{nf / FPS:.1f}s  face_left={fx:.0f}', flush=True)
    sh(f'cd {REM} && npx remotion render {BUNDLE or ""} GlassCallout {seg} --props={work}/seg_{i:02d}.json --concurrency=4 --crf=16 --log=error')

ins = ''.join(f' -i "{s}"' for s, _, _ in segs)
fc, prev = [], '0:v'
for k, (s, t0, d) in enumerate(segs, 1):
    fc.append(f'[{k}:v]setpts=PTS+{t0:.4f}/TB[s{k}]')
    fc.append(f'[{prev}][s{k}]overlay=eof_action=pass:enable=\'between(t,{t0:.4f},{t0 + d - 0.001:.4f})\'[v{k}]'); prev = f'v{k}'
fc.append(f"[{prev}]subtitles={plan_p.replace('.json', '.ass')}:fontsdir=/usr/share/fonts/opentype/inter[vout]")
open(f'{work}/fc.txt', 'w').write(';\n'.join(fc))
sh(f'ffmpeg -y -i "{clean}"{ins} -filter_complex_script {work}/fc.txt -map "[vout]" -map 0:a -c:v libx264 -preset medium -crf 20 '
   f'-maxrate 5M -bufsize 10M -pix_fmt yuv420p -c:a copy -movflags +faststart "{out}"')
print('done', out)
