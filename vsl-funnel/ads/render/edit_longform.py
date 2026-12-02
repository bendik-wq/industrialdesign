"""Edit a raw Josh long-form into the G&L house style (as in the edited Oct episodes).

    python3 edit_longform.py SPEC.json        # SPEC: see edits/too_smart.json

Pipeline: silence-trim -> punch-in zooms on jump cuts -> house-style callouts (kicker + headline with a
yellow accent word, or a check/cross list) over a left-side shade -> chapter label + progress dashes ->
word-by-word captions -> 4K render in chunks -> concat + loudness-normalised audio.
Needs: ffmpeg (libass), node + playwright (for the callout PNGs), whisper JSON with word timings.
"""
import json, math, os, re, subprocess, sys

spec = json.load(open(sys.argv[1]))
SRC, WORK, OUT = spec['src'], spec['work'], spec['out']
os.makedirs(WORK, exist_ok=True)
W, H = 3840, 2160
FPS = '24000/1001'
KEEP_GAP, PAD = 0.26, 0.07
ZOOM = spec.get('zoom', {'w': 3429, 'h': 1929, 'x': 186, 'y': 0})
CHUNK = spec.get('chunk_seconds', 230)
FONT_DIR = '/usr/share/fonts/opentype/inter'


def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(cmd[:300] + '\n' + r.stderr[-3000:])
    return r.stderr + r.stdout


# ---------------------------------------------------------------- 1. keep-intervals (source time)
tr = json.load(open(spec['transcript']))
RD = float(sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{SRC}"').strip())
log = sh(f'ffmpeg -i "{spec["audio"]}" -af silencedetect=noise=-36dB:d=0.18 -f null -')
ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log)]
se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log)] + [RD]
keep, t = [], 0.0
for a, b in zip(ss, se):
    if b - a > KEEP_GAP + 2 * PAD:
        ca, cb = a + PAD + KEEP_GAP / 2, b - PAD - KEEP_GAP / 2
        if ca > t:
            keep.append([t, ca])
        t = cb
if t < RD:
    keep.append([t, RD])
for a, b in spec.get('drop', []):  # editorial cuts
    nk = []
    for x, y in keep:
        if y <= a or x >= b:
            nk.append([x, y])
        else:
            if x < a: nk.append([x, a])
            if y > b: nk.append([b, y])
    keep = nk
keep = [k for k in keep if k[1] - k[0] > 0.12]
offs, o = [], 0.0
for a, b in keep:
    offs.append(o); o += b - a
TOTAL = o
print(f'raw {RD:.0f}s -> {TOTAL:.0f}s in {len(keep)} pieces')


def s2o(t):
    """source time -> output time (snaps into the nearest kept piece)"""
    for (a, b), off in zip(keep, offs):
        if t < a:
            return off
        if t <= b:
            return off + t - a
    return TOTAL


# ---------------------------------------------------------------- 2. zoom windows (output time)
zooms, zoomed, last = [], False, -99
for i in range(1, len(keep)):
    gap = keep[i][0] - keep[i - 1][1]
    tcut = offs[i]
    if gap > 0.45 and tcut - last > 6:
        zoomed = not zoomed; last = tcut
        if zoomed: zstart = tcut
        else: zooms.append((zstart, tcut))
if zoomed: zooms.append((zstart, TOTAL))

# ---------------------------------------------------------------- 3. words + captions
FIX = [(a.split(), b.split()) for a, b in spec.get('fix', [])]
words = []
for s in tr['segments']:
    for w in s.get('words', []):
        words.append([w['word'].strip(), w['start'], w['end']])
low = [w[0].lower().strip('.,?!') for w in words]
i = 0
while i < len(words):
    for old, new in FIX:
        n = len(old)
        if [x.lower().strip('.,?!') for x in old] == low[i:i + n]:
            trail = words[i + n - 1][0][len(words[i + n - 1][0].rstrip('.,?!')):]
            st, en = words[i][1], words[i + n - 1][2]
            step = (en - st) / len(new)
            words[i:i + n] = [[new[k] + (trail if k == len(new) - 1 else ''), st + k * step, st + (k + 1) * step] for k in range(len(new))]
            low[i:i + n] = [x.lower() for x in new]
            break
    i += 1
CENSOR = {k: v for k, v in spec.get('censor', {}).items()}
ow = []
for txt, a, b in words:
    if not any(x <= a and b <= y + 0.05 for x, y in keep):
        continue
    core = txt.strip('.,?!').lower()
    if core in CENSOR:
        txt = txt.lower().replace(core, CENSOR[core])
    ow.append([txt, s2o(a), s2o(b)])

lines, cur = [], []
for w in ow:
    if cur and (len(cur) >= 7 or w[1] - cur[-1][2] > 0.55 or cur[-1][0][-1:] in '.?!'):
        lines.append(cur); cur = []
    cur.append(w)
if cur: lines.append(cur)


def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


ASS_HEAD = f'''[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter SemiBold,74,&H00FFFFFF,&H00FFFFFF,&H96000000,&H8C000000,0,0,0,0,100,100,0,0,1,2.5,4,2,200,200,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''


def ass_events(t0, t1):
    ev = []
    for ln in lines:
        if ln[-1][2] < t0 or ln[0][1] > t1:
            continue
        for k, w in enumerate(ln):
            a = w[1]; b = ln[k + 1][1] if k + 1 < len(ln) else ln[-1][2] + 0.35
            txt = ' '.join(('{\\1a&H00&}' if j <= k else '{\\1a&H78&}') + x[0] for j, x in enumerate(ln))
            ev.append(f'Dialogue: 0,{ts(a - t0)},{ts(b - t0)},Cap,,0,0,0,,{txt}')
    return ev


# ---------------------------------------------------------------- 4. callout / chapter / brand PNGs
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')


def accent(s):  # *word* -> yellow
    return re.sub(r'\*(.+?)\*', r'<span class="ac">\1</span>', esc(s))


CSS = '''*{margin:0;box-sizing:border-box}html,body{background:transparent}
body{width:3840px;height:2160px;position:relative;font-family:Inter,sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
.shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(9,11,16,.80) 0%,rgba(9,11,16,.62) 26%,rgba(9,11,16,.25) 40%,rgba(9,11,16,0) 50%)}
.box{position:absolute;left:220px;top:50%;transform:translateY(-50%);width:1560px}
.k{font-weight:600;font-size:46px;letter-spacing:.22em;color:rgba(255,255,255,.72);text-transform:uppercase;margin-bottom:34px}
.h{font-weight:700;font-size:150px;line-height:1.02;letter-spacing:-.025em;text-shadow:0 6px 40px rgba(0,0,0,.35)}
.ac{color:#FFC83D}
svg.u{display:block;margin-top:34px}
.row{display:flex;align-items:center;gap:44px;font-weight:700;font-size:104px;letter-spacing:-.02em;line-height:1.25;margin:8px 0}
.row i{font-style:normal;width:90px;text-align:center;font-weight:600}
.row.no{color:rgba(255,255,255,.62)} .row.no i{color:#fff}
.row.yes i{color:#FFC83D}
.top{position:absolute;left:0;right:0;top:0;height:300px;background:linear-gradient(180deg,rgba(0,0,0,.34),rgba(0,0,0,0))}
.brand{position:absolute;left:190px;top:104px;font-weight:600;font-size:52px;text-shadow:0 2px 14px rgba(0,0,0,.55)}
.chap{position:absolute;right:190px;top:108px;display:flex;align-items:center;gap:44px;font-weight:500;font-size:46px;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.6)}
.dash{display:flex;gap:16px}.dash b{display:block;width:96px;height:6px;border-radius:3px;background:rgba(255,255,255,.45);box-shadow:0 1px 8px rgba(0,0,0,.45)}.dash b.on{background:#fff}
'''


def underline(w):
    return f'<svg class="u" width="{w}" height="26"><path d="M4 16 C {w*.3:.0f} 6 {w*.65:.0f} 20 {w-6} 10" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/></svg>'


pngs = []
for i, c in enumerate(spec['callouts']):
    if c.get('rows'):
        inner = ''.join(f'<div class="row {"yes" if r[0]=="+" else "no" if r[0]=="-" else ""}"><i>{"✓" if r[0]=="+" else "✕" if r[0]=="-" else "•"}</i>{accent(r[1:].strip())}</div>' for r in c['rows'])
    else:
        inner = f'<div class="h">{accent(c["h"])}</div>{underline(820)}'
    html = f'<style>{CSS}</style><div class="shade"></div><div class="box"><div class="k">{esc(c["k"])}</div>{inner}</div>'
    pngs.append((f'{WORK}/co_{i:02d}.png', html))
chaps = spec['chapters']
for i, (t, label) in enumerate(chaps):
    dash = ''.join(f'<b class="{"on" if j == i else ""}"></b>' for j in range(len(chaps)))
    pngs.append((f'{WORK}/ch_{i:02d}.png', f'<style>{CSS}</style><div class="chap">{esc(label)}<div class="dash">{dash}</div></div>'))
pngs.append((f'{WORK}/brand.png', f'<style>{CSS}</style><div class="top"></div><div class="brand">G&amp;L M&amp;A Advisory</div>'))
for p, h in pngs:
    open(p.replace('.png', '.html'), 'w').write('<!doctype html><meta charset="utf-8">' + h)
js = '''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3840,height:2160}});
for(const f of process.argv.slice(2)){await p.goto('file://'+f.replace('.png','.html'));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:f,omitBackground:true});}
await b.close()})()'''
open(f'{WORK}/shot.js', 'w').write(js)
sh(f'cd {WORK} && node shot.js ' + ' '.join(p for p, _ in pngs))

# overlay schedule (output time): (png, start, end, fade)
sched = []
for i, c in enumerate(spec['callouts']):
    a = s2o(c['at']); b = s2o(c['to']) if 'to' in c else a + c.get('dur', 6)
    b = min(b, a + c.get('max', 11))
    sched.append((f'{WORK}/co_{i:02d}.png', a, max(b, a + 3.5), 0.35))
for i, (t, _) in enumerate(chaps):
    a = s2o(t); b = s2o(chaps[i + 1][0]) if i + 1 < len(chaps) else TOTAL
    sched.append((f'{WORK}/ch_{i:02d}.png', a, b, 0.25))

# ---------------------------------------------------------------- 5. render chunks
bounds, acc = [0], 0.0
for (a, b), off in zip(keep, offs):
    if off + (b - a) - bounds[-1] >= CHUNK:
        bounds.append(off + (b - a))
bounds[-1] = TOTAL if TOTAL - bounds[-1] < 30 else bounds[-1]
if bounds[-1] != TOTAL: bounds.append(TOTAL)
parts = []
for ci in range(min(len(bounds) - 1, spec.get('max_chunks', 999))):
    o0, o1 = bounds[ci], bounds[ci + 1]
    pieces = [(a, b, off) for (a, b), off in zip(keep, offs) if off >= o0 - 1e-6 and off < o1 - 1e-6]
    S0, S1 = pieces[0][0], pieces[-1][1]
    sel = '+'.join(f'between(t,{a - S0:.3f},{b - S0:.3f})' for a, b, _ in pieces)
    open(f'{WORK}/sel_{ci}.txt', 'w').write(sel)
    zexpr = '+'.join(f'between(t,{max(a, o0) - o0:.3f},{min(b, o1) - o0:.3f})' for a, b in zooms if b > o0 and a < o1) or '0'
    ass = f'{WORK}/cap_{ci}.ass'
    open(ass, 'w').write(ASS_HEAD + '\n'.join(ass_events(o0, o1)) + '\n')
    ins = [f'-ss {S0:.3f} -to {S1 + 0.05:.3f} -i "{SRC}"', f'-loop 1 -framerate {FPS} -t {o1 - o0:.3f} -i "{WORK}/brand.png"']
    fc = [f"[0:v]select='{sel}',setpts=N/({FPS})/TB,format=yuv420p,split[base][zs]",
          f"[zs]crop={ZOOM['w']}:{ZOOM['h']}:{ZOOM['x']}:{ZOOM['y']},scale={W}:{H}[z]",
          f"[base][z]overlay=enable='{zexpr}'[v0]",
          f"[0:a]aselect='{sel}',asetpts=N/SR/TB[aout]",
          "[1:v]format=rgba[br]"]
    vi, k = 'v0', 2
    for png, a, b, fd in sched:
        if b <= o0 or a >= o1: continue
        a0, b0 = max(a, o0) - o0, min(b, o1) - o0
        d = b0 - a0
        ins.append(f'-loop 1 -framerate {FPS} -t {d:.3f} -i "{png}"')
        fin = f',fade=in:st=0:d={fd}:alpha=1' if a >= o0 else ''
        fout = f',fade=out:st={max(0, d - fd):.3f}:d={fd}:alpha=1' if b <= o1 else ''
        fc.append(f'[{k}:v]format=rgba{fin}{fout},setpts=PTS+{a0:.3f}/TB[o{k}]')
        fc.append(f'[{vi}][o{k}]overlay=eof_action=pass[v{k}]'); vi = f'v{k}'; k += 1
    fc.append(f"[{vi}][br]overlay=eof_action=pass[vb]")
    fc.append(f"[vb]subtitles={ass}:fontsdir={FONT_DIR}[vout]")
    open(f'{WORK}/fc_{ci}.txt', 'w').write(';\n'.join(fc))
    part = f'{WORK}/part_{ci}.mov'
    parts.append(part)
    if os.path.exists(part) and not spec.get('force'):
        continue
    print(f'chunk {ci}: out {o0:.0f}-{o1:.0f}s ({len(pieces)} pieces)', flush=True)
    sh(f'ffmpeg -y {" ".join(ins)} -filter_complex_script {WORK}/fc_{ci}.txt -map "[vout]" -map "[aout]" '
       f'-c:v libx264 -preset {spec.get("preset", "veryfast")} -crf {spec.get("crf", 21)} -pix_fmt yuv420p -r {FPS} '
       f'-c:a pcm_s16le -t {o1 - o0:.3f} {part}.tmp.mov && mv {part}.tmp.mov {part}')

if spec.get('max_chunks'):
    raise SystemExit('preview chunks only: ' + ' '.join(parts))
# ---------------------------------------------------------------- 6. join + loudness
open(f'{WORK}/parts.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
sh(f'ffmpeg -y -f concat -safe 0 -i {WORK}/parts.txt -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -movflags +faststart "{OUT}"')
print('done', OUT)
