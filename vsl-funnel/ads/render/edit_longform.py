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
KEEP_GAP, PAD = 0.16, 0.07
ZOOM = spec.get('zoom', {'w': 3429, 'h': 1929, 'x': 186, 'y': 0})
ZOOM2 = spec.get('zoom2', ZOOM)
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
log = sh(f'ffmpeg -i "{spec["audio"]}" -af silencedetect=noise={spec.get("silence_db", -40)}dB:d=0.14 -f null -')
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
zooms = {1: [], 2: []}   # 1 = medium punch-in, 2 = close-up
CYCLE, ci_, cur, last = [0, 1, 0, 2], 0, 0, -99
for i in range(1, len(keep)):
    gap = keep[i][0] - keep[i - 1][1]
    tcut = offs[i]
    if gap > 0.3 and tcut - last > 3.5:
        if cur: zooms[cur].append((zstart, tcut))
        ci_ = (ci_ + 1) % 4; cur = CYCLE[ci_]; zstart = tcut; last = tcut
if cur: zooms[cur].append((zstart, TOTAL))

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
    if not any(b > x + 0.04 and a < y - 0.04 for x, y in keep):
        continue
    core = txt.strip('.,?!').lower()
    if core in CENSOR:
        txt = txt.lower().replace(core, CENSOR[core])
    ow.append([txt, s2o(a), s2o(b)])

lines, cur = [], []
for w in ow:
    PREM = spec.get('captions') == 'premium'
    if cur and (len(cur) >= (5 if PREM else 7) and not (PREM and w[0][-1:] in '.?!' and len(cur) < 7) or w[1] - cur[-1][2] > 0.55 or cur[-1][0][-1:] in ('.?!,' if PREM else '.?!')):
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
Style: CapP,Inter Display Medium,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1.5,0,1,0,0,2,200,200,200,1
Style: Cap,Inter SemiBold,66,&H00FFFFFF,&H00FFFFFF,&H8C000000,&H96000000,0,0,0,0,100,100,0,0,1,2.2,2,2,200,200,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''


LIFT = [(s2o(a), s2o(b)) for a, b in spec.get('lift', [])]  # source windows where burned-in lower-thirds sit: captions go above them


def ass_events(t0, t1):
    prem = spec.get('captions') == 'premium'
    ev = []
    for li, ln in enumerate(lines):
        if ln[-1][2] < t0 or ln[0][1] > t1:
            continue
        up = '{\\an2\\pos(%d,%d)}' % (W // 2, spec.get('lift_y', 1380)) if any(a - 0.3 < ln[-1][2] and ln[0][1] < b + 0.3 for a, b in LIFT) else ''
        nxt = lines[li + 1][0][1] - 0.02 if li + 1 < len(lines) else 1e9
        ws = [re.sub(r'[.,]+$', '', x[0]) if prem else x[0] for x in ln]
        for k, w in enumerate(ln):
            a = w[1]; b = ln[k + 1][1] if k + 1 < len(ln) else min(ln[-1][2] + 0.35, nxt)
            if prem:
                fad = '{\\fad(140,0)}' if k == 0 else ''
                glow = ' '.join(ws)
                ev.append(f'Dialogue: 0,{ts(a - t0)},{ts(b - t0)},CapP,,0,0,0,,{up}{fad}{{\\1a&HFF&\\bord14\\blur22\\3c&H000000&\\3a&HB4&}}{glow}')
                txt = ' '.join(('{\\1a&H00&}' if j <= k else '{\\1a&H6E&}') + x for j, x in enumerate(ws))
                ev.append(f'Dialogue: 1,{ts(a - t0)},{ts(b - t0)},CapP,,0,0,0,,{up}{fad}{txt}')
            else:
                txt = ' '.join(('{\\1a&H00&}' if j <= k else '{\\1a&H78&}') + x for j, x in enumerate(ws))
                ev.append(f'Dialogue: 0,{ts(a - t0)},{ts(b - t0)},Cap,,0,0,0,,{up}{txt}')
    return ev


# ---------------------------------------------------------------- 4. callout / chapter / brand PNGs
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')


def accent(s):  # *word* -> yellow
    return re.sub(r'\*(.+?)\*', r'<span class="ac">\1</span>', esc(s))


CSS = """*{margin:0;box-sizing:border-box}html,body{background:transparent}
body{width:3840px;height:2160px;position:relative;font-family:Inter,sans-serif;color:#fff;-webkit-font-smoothing:antialiased}
.box{position:absolute;left:230px;top:50%;transform:translateY(-50%);width:1250px}
.h,.row{text-shadow:4.0px 0.0px 0 rgba(10,12,18,.72),3.7px 1.5px 0 rgba(10,12,18,.72),2.8px 2.8px 0 rgba(10,12,18,.72),1.5px 3.7px 0 rgba(10,12,18,.72),0.0px 4.0px 0 rgba(10,12,18,.72),-1.5px 3.7px 0 rgba(10,12,18,.72),-2.8px 2.8px 0 rgba(10,12,18,.72),-3.7px 1.5px 0 rgba(10,12,18,.72),-4.0px 0.0px 0 rgba(10,12,18,.72),-3.7px -1.5px 0 rgba(10,12,18,.72),-2.8px -2.8px 0 rgba(10,12,18,.72),-1.5px -3.7px 0 rgba(10,12,18,.72),-0.0px -4.0px 0 rgba(10,12,18,.72),1.5px -3.7px 0 rgba(10,12,18,.72),2.8px -2.8px 0 rgba(10,12,18,.72),3.7px -1.5px 0 rgba(10,12,18,.72),0 10px 36px rgba(0,0,0,.30)}
.h{font-weight:700;font-size:140px;line-height:1.05;letter-spacing:-.035em}
.ac{color:#FFC83D;position:relative;white-space:nowrap;margin:0 .1em}
.row{display:flex;align-items:center;gap:36px;font-weight:700;font-size:92px;letter-spacing:-.025em;line-height:1.22;margin:14px 0}
.row .ic{width:96px;height:96px;flex:none}
.row.no{color:#fff}
svg.fx{position:absolute;left:0;top:0;overflow:visible;pointer-events:none}
"""
# hand-drawn marker decorations, measured from the real text layout in the page
DRAW = r"""<svg width="0" height="0" style="position:absolute"><defs><filter id="m" x="-10%" y="-10%" width="120%" height="120%">
<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="SEED"/><feDisplacementMap in="SourceGraphic" scale="3.5" result="d"/><feMorphology in="d" operator="dilate" radius="4" result="o"/><feFlood flood-color="#0C0E14" flood-opacity=".7"/><feComposite in2="o" operator="in" result="k"/><feMerge><feMergeNode in="k"/><feMergeNode in="d"/></feMerge></filter></defs></svg>
<script>
document.fonts.ready.then(()=>{
 const NS='http://www.w3.org/2000/svg', fx=document.createElementNS(NS,'svg');
 fx.setAttribute('class','fx');fx.setAttribute('width',3840);fx.setAttribute('height',2160);document.body.appendChild(fx);
 const g=document.createElementNS(NS,'g');g.setAttribute('filter','url(#m)');fx.appendChild(g);
 const path=(d,c,w)=>{const p=document.createElementNS(NS,'path');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke',c);
   p.setAttribute('stroke-width',w);p.setAttribute('stroke-linecap','round');p.setAttribute('stroke-linejoin','round');g.appendChild(p);};
 for(const el of document.querySelectorAll('.h .ac')){
   const r=el.getBoundingClientRect();
   if(el.textContent.length<=13){ // scribbled loop around short accent words
     const cx=r.left+r.width/2, cy=r.top+r.height*.56, rx=r.width/2+30, ry=r.height/2+14;
     path(`M ${cx+rx*.95} ${cy-ry*.35} C ${cx+rx*1.05} ${cy+ry*1.1} ${cx-rx*1.1} ${cy+ry*1.05} ${cx-rx} ${cy}
           C ${cx-rx*.95} ${cy-ry*1.15} ${cx+rx*1.1} ${cy-ry*1.1} ${cx+rx*.98} ${cy+ry*.2}
           C ${cx+rx*.9} ${cy+ry*.6} ${cx+rx*.5} ${cy+ry*.9} ${cx+rx*.2} ${cy+ry*1.02}`,'#FFC83D',7);
   } else { // double marker swipe under longer accents
     const y=r.bottom-6;
     path(`M ${r.left-6} ${y} C ${r.left+r.width*.35} ${y-14} ${r.left+r.width*.7} ${y+12} ${r.right+16} ${y-6}`,'#FFC83D',9);
   }
 }
 for(const ic of document.querySelectorAll('.row .ic')){
   const r=ic.getBoundingClientRect(), k=ic.dataset.k, x=r.left, y=r.top, s=r.width;
   if(k==='+') path(`M ${x+s*.12} ${y+s*.55} L ${x+s*.4} ${y+s*.82} L ${x+s*.92} ${y+s*.16}`,'#FFC83D',11);
   else if(k==='-'){ path(`M ${x+s*.18} ${y+s*.2} L ${x+s*.82} ${y+s*.8}`,'#FF6B5E',12); path(`M ${x+s*.8} ${y+s*.18} L ${x+s*.2} ${y+s*.82}`,'#FF6B5E',12);}
   else path(`M ${x+s*.28} ${y+s*.52} L ${x+s*.74} ${y+s*.5}`,'#fff',13);
 }
 window.__done=true;
});
</script>"""

if spec.get('plan_only'):  # timeline for other renderers (glass callouts): callout windows + full caption track
    plan = {'total': TOTAL, 'callouts': [], 'words': ow}
    for c in spec['callouts']:
        a0 = s2o(c['at']); b0 = s2o(c['to']) if 'to' in c else a0 + c.get('dur', 6)
        b0 = max(min(b0, a0 + c.get('max', 11)), a0 + 3.5)
        plan['callouts'].append(dict(c, start=a0, end=b0))
    json.dump(plan, open(spec['plan_only'], 'w'), indent=1, ensure_ascii=False)
    open(spec['plan_only'].replace('.json', '.ass'), 'w').write(ASS_HEAD + '\n'.join(ass_events(0, TOTAL)) + '\n')
    raise SystemExit('plan written')
pngs = []
for i, c in enumerate(spec['callouts']):
    if c.get('rows'):
        inner = ''.join(f'<div class="row {"yes" if r[0]=="+" else "no" if r[0]=="-" else ""}"><span class="ic" data-k="{r[0] if r[0] in "+-" else "."}"></span><span>{accent(r[1:].strip())}</span></div>' for r in c['rows'])
    else:
        inner = f'<div class="h">{accent(c["h"])}</div>'
    html = f'<style>{CSS}</style><div class="box">{inner}</div>' + DRAW.replace('SEED', str(i + 3))
    pngs.append((f'{WORK}/co_{i:02d}.png', html))
for p, h in pngs:
    open(p.replace('.png', '.html'), 'w').write('<!doctype html><meta charset="utf-8">' + h)
js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3840,height:2160}});
for(const f of process.argv.slice(2)){await p.goto('file://'+f.replace('.png','.html'));await p.waitForFunction('window.__done===true');await p.screenshot({path:f,omitBackground:true});}
await b.close()})()"""
open(f'{WORK}/shot.js', 'w').write(js)
sh(f'cd {WORK} && node shot.js ' + ' '.join(p for p, _ in pngs))

# overlay schedule (output time): (png, start, end, fade)
sched = []
for i, c in enumerate(spec['callouts']):
    a = s2o(c['at']); b = s2o(c['to']) if 'to' in c else a + c.get('dur', 6)
    b = min(b, a + c.get('max', 11))
    sched.append((f'{WORK}/co_{i:02d}.png', a, max(b, a + 3.5), 0.35))
# chapter timestamps for the YouTube description (no on-screen chapter UI)
chap_txt = '\n'.join(f'{int(s2o(t)//60)}:{int(s2o(t)%60):02d} {label}' for t, label in spec.get('chapters', []))
open(OUT.rsplit('.', 1)[0] + '_chapters.txt', 'w').write(chap_txt + '\n')
print(chap_txt)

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
    zexpr = {z: '+'.join(f'between(t,{max(a, o0) - o0:.3f},{min(b, o1) - o0:.3f})' for a, b in zooms[z] if b > o0 and a < o1) or '0' for z in (1, 2)}
    ass = f'{WORK}/cap_{ci}.ass'
    open(ass, 'w').write(ASS_HEAD + '\n'.join(ass_events(o0, o1)) + '\n')
    ins = [f'-ss {S0:.3f} -to {S1 + 0.05:.3f} -i "{SRC}"']
    fc = [f"[0:v]select='{sel}',setpts=N/({FPS})/TB,format=yuv420p,split[base][zs]",
          f"[zs]split[zs1][zs2]",
          f"[zs1]crop={ZOOM['w']}:{ZOOM['h']}:{ZOOM['x']}:{ZOOM['y']},scale={W}:{H}[z1]",
          f"[zs2]crop={ZOOM2['w']}:{ZOOM2['h']}:{ZOOM2['x']}:{ZOOM2['y']},scale={W}:{H}[z2]",
          f"[base][z1]overlay=enable='{zexpr[1]}'[vz]",
          f"[vz][z2]overlay=enable='{zexpr[2]}'[v0]",
          f"[0:a]aselect='{sel}',asetpts=N/SR/TB[aout]"]
    vi, k = 'v0', 1
    for png, a, b, fd in sched:
        if b <= o0 or a >= o1: continue
        a0, b0 = max(a, o0) - o0, min(b, o1) - o0
        d = b0 - a0
        ins.append(f'-loop 1 -framerate {FPS} -t {d:.3f} -i "{png}"')
        fin = f',fade=in:st=0:d={fd}:alpha=1' if a >= o0 else ''
        fout = f',fade=out:st={max(0, d - fd):.3f}:d={fd}:alpha=1' if b <= o1 else ''
        fc.append(f'[{k}:v]format=rgba{fin}{fout},setpts=PTS+{a0:.3f}/TB[o{k}]')
        slide = f":y='max(0,46*(1-(t-{a0:.3f})/0.45))':eval=frame" if a >= o0 else ''
        fc.append(f'[{vi}][o{k}]overlay=eof_action=pass{slide}[v{k}]'); vi = f'v{k}'; k += 1
    if spec.get('out_size'):
        fc.append(f"[{vi}]scale={spec['out_size']}:flags=lanczos[vs]"); vi = 'vs'
    if spec.get('captions') == 'none':
        fc.append(f"[{vi}]null[vout]")
    else:
        fc.append(f"[{vi}]subtitles={ass}:fontsdir={FONT_DIR}[vout]")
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
