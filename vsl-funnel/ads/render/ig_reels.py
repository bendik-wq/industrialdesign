"""Simple Instagram Reels with IG-native text (Classic font on rounded white boxes, one box per line).
    python3 ig_reels.py SRC_16x9.mp4 OUTDIR [name ...]
SRC: the clean cut (no burned-in text). Times are in the clean cut's timeline."""
import json, os, subprocess, sys

SRC, OUT = sys.argv[1], sys.argv[2]
WORK = os.path.join(OUT, '_work'); os.makedirs(WORK, exist_ok=True)
FACE_X = 1940 / 3840  # Josh's head centre as a fraction of frame width

REELS = {
    'too_smart':   {'cuts': [(0.0, 28.6)], 'text': ["you're too smart", 'to own a business']},
    'find_deals':  {'cuts': [(122.0, 170.6)], 'text': ['how to find a business', 'to buy (stupidly simple)']},
    'gamer':       {'cuts': [(247.0, 284.2)], 'text': ['every gamer already has', 'the skill to buy a business']},
    'learn_from':  {'cuts': [(376.5, 386.1), (418.0, 441.8)], 'text': ['who would you rather', 'learn business from?']},
    'nervous':     {'cuts': [(484.3, 541.6)], 'text': ['the banker is more', 'nervous than you']},
    'routine':     {'cuts': [(563.8, 611.2)], 'text': ['what I did every morning', 'before I owned a business']},
    'perfection':  {'cuts': [(642.3, 682.1)], 'text': ['perfection is the', 'enemy of progress']},
    'manual_car':  {'cuts': [(690.8, 744.3), (751.4, 757.0)], 'text': ['learning to drive manual', 'taught me how to buy companies']},
}


def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: raise SystemExit(c[:200] + '\n' + r.stderr[-2000:])


def text_png(lines, path):
    rows = ''.join(f'<div class="l"><span>{t}</span></div>' for t in lines)
    html = f'''<!doctype html><meta charset="utf-8"><style>
*{{margin:0}}html,body{{background:transparent;width:1080px;height:1920px}}
.wrap{{position:absolute;left:0;right:0;top:1360px;display:flex;flex-direction:column;align-items:center}}
.l{{display:flex;justify-content:center;margin-top:-14px}}
.l span{{font-family:'Helvetica Neue',Helvetica,Inter,Arial,sans-serif;font-weight:600;font-size:56px;letter-spacing:-.01em;line-height:1;
  color:#000;background:#fff;padding:16px 26px 18px;border-radius:18px;white-space:nowrap}}
</style><div class="wrap">{rows}</div>'''
    open(path.replace('.png', '.html'), 'w').write(html)
    js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});"
          f"await p.goto('file://{path.replace('.png', '.html')}');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{path}',omitBackground:true}});await b.close()}})()")
    open(f'{WORK}/shot.cjs', 'w').write(js); sh(f'node {WORK}/shot.cjs')


W, H = map(int, subprocess.check_output(f'ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "{SRC}"', shell=True).decode().strip().split(','))
cw = int(H * 9 / 16) // 2 * 2
cx = max(0, min(W - cw, int(W * FACE_X - cw / 2))) // 2 * 2
for name in (sys.argv[3:] or REELS):
    r = REELS[name]
    png = f'{WORK}/{name}.png'; text_png(r['text'], png)
    parts = []
    for k, (a, b) in enumerate(r['cuts']):
        pp = f'{WORK}/{name}_{k}.mp4'
        sh(f'ffmpeg -v error -y -ss {a} -to {b} -i "{SRC}" -vf "crop={cw}:{H}:{cx}:0,scale=1080:1920:flags=lanczos,fps=30" '
           f'-c:v libx264 -preset fast -crf 16 -c:a aac -b:a 192k -ar 48000 "{pp}"')
        parts.append(pp)
    lst = f'{WORK}/{name}.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    out = os.path.join(OUT, f'reel_{name}.mp4')
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i "{lst}" -i "{png}" -filter_complex "[0:v][1:v]overlay=0:0[v]" -map "[v]" -map 0:a '
       f'-c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "{out}"')
    for p in parts: os.remove(p)
    print('done', out, flush=True)
