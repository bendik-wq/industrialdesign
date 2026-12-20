"""Render THE TERM SHEET shots through VidLab and stitch them.
usage: python3 render_anime.py MODEL OUTDIR [shot_id ...] [--quote]   (MODEL e.g. kling-4.5-preview; RES=480p for drafts)
Key: a VidLab network secret on the environment (the proxy adds it) or VIDLAB_API_KEY."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render'))
os.environ.setdefault('VIDLAB_API_KEY', 'proxy-injected')
import vidlab

spec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'term_sheet.json')))
model, out = sys.argv[1], sys.argv[2]
args = [a for a in sys.argv[3:] if not a.startswith('--')]
os.makedirs(out, exist_ok=True)
for s in spec['shots']:
    if args and s['id'] not in args: continue
    p = s['prompt'].format(**spec['characters']) + ' Style: ' + spec['style']
    # kling-4.5-preview schema: prompt, duration (int 4-45), aspect_ratio, resolution (1080p|480p), generate_audio
    sfx = os.environ.get('SFX', '1') == '1' and s.get('sfx')
    if sfx: p += f" Sound: only these sound effects: {s['sfx']}. No music, no speech, no voices."
    inp = {'prompt': p, 'duration': int(s['dur']), 'aspect_ratio': '16:9',
           'resolution': os.environ.get('RES', '1080p'), 'generate_audio': bool(sfx)}
    if '--quote' in sys.argv:
        print(s['id'], json.dumps(vidlab.quote(model, inp))); continue
    f = os.path.join(out, s['id'] + '.mp4')
    if os.path.exists(f): continue
    vidlab.generate(model, inp, f); print('done', s['id'], flush=True)
