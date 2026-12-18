"""Liquid-glass version of a long-form: glass callouts rendered in Remotion over their slice of the clean cut,
spliced back in with ffmpeg, plus the premium caption track.
    python3 glass_longform.py edits/too_smart.json CLEAN_CUT.mp4 OUT.mp4"""
import json, os, subprocess, sys
spec_p, clean, out = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); REM = os.path.join(HERE, '..', 'remotion')
spec = json.load(open(spec_p))
SCALE = int(os.environ.get('GLASS_SCALE', '1'))  # 2 = render the 1080p layout at 4K
work = spec['work'] + ('_glass' if SCALE == 1 else f'_glass{SCALE}x'); os.makedirs(work, exist_ok=True)
FPS = 24000 / 1001


def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: raise SystemExit(c[:300] + '\n' + r.stderr[-3000:])
    return r.stdout


plan_p = f'{work}/plan.json'
ps = dict(spec, plan_only=plan_p, captions='premium')
json.dump(ps, open(f'{work}/plan_spec.json', 'w'))
if not os.path.exists(plan_p):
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


# ---- speech sync: every line / row appears when Josh says it, the accent word lights up when he says that word
import re
STOP = set("the a an to of and is it its it's you your for on in at be are what that this do does i my me with but or so if as by "
           "can then just than there their they them was were has have had will would who whom which from up out".split())
NUM = {'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10',
       'hundred': '100', 'noes': 'no', 'nos': 'no', 'dealmaker': 'deal', 'analysing': 'analyzing'}
WORDS = [(re.sub(r"[^a-z0-9']", '', w[0].lower().replace('$', '')), w[1], w[2]) for w in plan['words']]


def norm(w):
    w = re.sub(r"[^a-z0-9']", '', w.lower().replace('$', '').replace('*', ''))
    return NUM.get(w, w)


def same(a, b):
    a, b = NUM.get(a, a), NUM.get(b, b)
    if a == b: return True
    lo, hi_ = sorted((a, b), key=len)
    return len(lo) >= 3 and not lo.isdigit() and (hi_.startswith(lo) or (len(lo) > 3 and lo[:5] == hi_[:5]))


def said_at(text, t_from, t_to):
    kws = list(dict.fromkeys(k for k in (norm(x) for x in text.split()) if k and k not in STOP))
    if not kws: return None
    need = min(2, len(kws))
    for i, (w, a, _) in enumerate(WORDS):
        if a < t_from or a > t_to: continue
        if not any(same(w, k) for k in kws): continue
        hit = {k for k in kws for (w2, a2, _) in WORDS[i:i + 14] if a2 - a <= 3.0 and same(w2, k)}
        if len(hit) >= need or any(k.isdigit() for k in hit): return a
    return None


def chunks_of(h):
    return [c.strip() for c in re.split(r'(?<=[.?!])\s+', h) if c.strip()]


HEAD = ['drop', 'bloom', 'build']; LIST = ['slide', 'stack']
hi = li = 0
segs = []
for i, c in enumerate(plan['callouts']):
    if c.get('rows'):
        rows = c['rows']
        if len(rows) == 2 and rows[0][0] == '-' and rows[1][0] == '+': var = 'versus'
        else: var = LIST[li % 2]; li += 1
        parts = [r[1:].strip() for r in rows]
    else:
        var = HEAD[hi % 3]; hi += 1
        parts = chunks_of(c['h'])
    t, times = c['start'] - 1.0, []
    for k, ptxt in enumerate(parts):
        hit = said_at(ptxt, t, c['start'] + 30)
        if hit is None: hit = (times[-1] + 1.2) if times else c['start']
        times.append(hit); t = hit + 0.2
    acc = re.search(r'\*([^*]+)\*', c.get('h', ''))
    acc_t = None
    if acc:
        ci = next(k for k, ptxt in enumerate(parts) if '*' in ptxt)
        acc_t = said_at(acc.group(1), times[ci], times[ci] + 8)
        if acc_t is None: acc_t = times[ci] + 0.4
    lead = 6
    f0 = max(0, round(times[0] * FPS) - lead)
    end = max(c['end'], times[-1] + 3.0)
    nf = round(end * FPS) - f0 + 14
    seg = f'{work}/seg_{i:02d}.mp4'
    if os.path.exists(seg):
        segs.append((seg, f0 / FPS, nf / FPS)); continue
    fx = face_left(f0 / FPS, (f0 + nf) / FPS)
    props = {'videoSrc': VIDEO_URL, 'startFrame': f0, 'durationInFrames': nf, 'variant': var, 'lead': lead,
             'maxRight': int(max(470, fx - 50)), 'at': [round(x * FPS) - f0 for x in times]}
    if acc_t is not None: props['accentAt'] = round(acc_t * FPS) - f0
    if c.get('rows'): props['rows'] = c['rows']
    else: props['h'] = c['h']; props['parts'] = parts
    seg = f'{work}/seg_{i:02d}.mp4'
    segs.append((seg, f0 / FPS, nf / FPS))
    print(f'seg {i:02d} {var:7s} {f0 / FPS:7.1f}s +{nf / FPS:4.1f}s face_left={fx:4.0f} at=' + ','.join(f'{x:.1f}' for x in times)
          + (f' accent={acc_t:.1f}' if acc_t else '') + f'  | {parts[0][:40]}', flush=True)
    if os.path.exists(seg): continue
    json.dump(props, open(f'{work}/seg_{i:02d}.json', 'w'))
    if os.environ.get('DRY'): continue
    sh(f'cd {REM} && npx remotion render {BUNDLE or ""} GlassCallout {seg} --props={work}/seg_{i:02d}.json --concurrency={os.environ.get("GLASS_CONCURRENCY", "4")} --timeout=240000 --crf={16 if SCALE == 1 else 19} --scale={SCALE} --log=error')
if os.environ.get('DRY'): raise SystemExit('dry run')

ins = ''.join(f' -i "{s}"' for s, _, _ in segs)
fc, prev = [], '0:v'
for k, (s, t0, d) in enumerate(segs, 1):
    fc.append(f'[{k}:v]setpts=PTS+{t0:.4f}/TB[s{k}]')
    fc.append(f'[{prev}][s{k}]overlay=eof_action=pass:enable=\'between(t,{t0:.4f},{t0 + d - 0.001:.4f})\'[v{k}]'); prev = f'v{k}'
fc.append(f"[{prev}]subtitles={plan_p.replace('.json', '.ass')}:fontsdir=/usr/share/fonts/opentype/inter[vout]")
open(f'{work}/fc.txt', 'w').write(';\n'.join(fc))
sh(f'ffmpeg -y -i "{clean}"{ins} -filter_complex_script {work}/fc.txt -map "[vout]" -map 0:a -c:v libx264 '
   + ('-preset medium -crf 20 -maxrate 5M -bufsize 10M' if SCALE == 1 else '-preset veryfast -crf 20') + f' -pix_fmt yuv420p -c:a copy -movflags +faststart "{out}"')
print('done', out)
