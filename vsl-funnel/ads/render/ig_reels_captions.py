"""Instagram-native Reels: full 9:16 frame, hook text on white rounded boxes (IG text style), and
IG auto-caption style subtitles (white semibold sans, soft dark outline, a few words at a time).

    python3 ig_reels_captions.py SPECS.json SRC_16x9.mp4 TRANSCRIPT.json OUTDIR [name ...]

SPECS: {"name": {"near": secs, "cuts": [["from phrase", "to phrase"], ...] | "from"/"to",
                 "hook": ["line 1", "line 2"], "fix": [["wrong", "right"]], "face_x": 0.5}}
Phrases are matched against TRANSCRIPT (Whisper JSON with word timestamps, in SRC's timeline).
"""
import json, os, re, subprocess, sys

SPECS, SRC, TR, OUT = sys.argv[1], *map(os.path.abspath, sys.argv[2:5])
WORK = os.path.join(OUT, '_work'); os.makedirs(WORK, exist_ok=True)
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'remotion', 'public', 'fonts')
MAX_GAP = 0.45          # pauses longer than this inside a clip are cut
HOOK_TOP = 1330          # hook boxes sit on Josh's chest, clear of his face and IG's bottom UI
CAP_Y = 1185             # caption baseline-ish (ASS MarginV from bottom = 1920 - CAP_Y)
CENSOR = {'fuck': 'f*ck', 'fucking': 'f*cking', 'fucked': 'f*cked', 'shit': 'sh*t', 'shits': 'sh*ts'}

ws = [w for s in json.load(open(TR))['segments'] for w in s.get('words', [])]
tok = lambda t: re.sub(r"[^a-z0-9$%']", '', t.lower())
toks = [tok(w['word']) for w in ws]


def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: raise SystemExit(c[:300] + '\n' + r.stderr[-2000:])
    return r.stdout


def find(phrase, after, end=False):
    ph = [tok(x) for x in phrase.split() if tok(x)]
    for i in range(len(ws) - len(ph) + 1):
        if ws[i]['start'] >= after and toks[i:i + len(ph)] == ph:
            return ws[i + len(ph) - 1]['end'] if end else ws[i]['start']
    raise SystemExit(f'phrase not found: {phrase!r} after {after}')


def resolve(spec):
    hint, rng = spec.get('near', 0), []
    for a, b in spec.get('cuts', [[spec.get('from'), spec.get('to')]]):
        t0 = find(a, hint); t1 = find(b, t0, end=True)
        # start just before the first word, end after the last word but before the next one starts
        nxt = min([w['start'] for w in ws if w['start'] > t1 - 0.01] + [t1 + 0.6])
        a, b = max(0, t0 - 0.10), min(t1 + 0.35, nxt - 0.03)
        inside = [w for w in ws if w['start'] >= a - 0.02 and w['end'] <= b + 0.05]
        cur = a
        for w0, w1 in zip(inside, inside[1:]):
            if w1['start'] - w0['end'] > MAX_GAP:        # tighten dead air into a jump cut
                rng.append((round(cur, 3), round(w0['end'] + 0.12, 3)))
                cur = w1['start'] - 0.08
        rng.append((round(cur, 3), round(b, 3)))
        hint = t1
    return [(x, y) for x, y in rng if y - x > 0.15]


def cut_words(rng, fixes):
    out, off = [], 0.0
    for a, b in rng:
        for w in ws:
            if w['start'] >= a - 0.02 and w['end'] <= b + 0.05:
                t = w['word'].strip()
                if out and (t[:1] in '-.%,' or re.match(r',\d', t)) and t != '-':
                    out[-1]['text'] += t; out[-1]['end'] = w['end'] - a + off; continue
                out.append({'text': t, 'start': w['start'] - a + off, 'end': w['end'] - a + off})
        off += b - a
    for old, new in fixes:
        o, n = old.split(), new.split()
        low = [tok(w['text']) for w in out]
        for i in range(len(low) - len(o) + 1):
            if low[i:i + len(o)] == [tok(x) for x in o]:
                st, en = out[i]['start'], out[i + len(o) - 1]['end']; step = (en - st) / len(n)
                out[i:i + len(o)] = [{'text': n[k] + (out[i + len(o) - 1]['text'][-1] if k == len(n) - 1 and out[i + len(o) - 1]['text'][-1] in '.,?!' else ''),
                                      'start': st + k * step, 'end': st + (k + 1) * step} for k in range(len(n))]
                break
    for w in out:
        core = tok(w['text']).strip("'")
        if core in CENSOR:
            w['text'] = re.sub(core, CENSOR[core], w['text'], flags=re.I)
    return out, off


def chunks(words, maxw=4, maxc=24):
    """IG auto-caption style lines: split into phrases at punctuation/pauses, then into balanced
    lines of <= maxw words / maxc chars, never leaving a single short word on its own."""
    phrases, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]['start'] - w['end'] if i + 1 < len(words) else 9
        nxt = words[i + 1]['text'] if i + 1 < len(words) else ''
        new_sentence = nxt[:1].isupper() and not re.match(r"I\b|I'", nxt)   # Whisper capitalises sentence starts
        if gap > 0.35 or w['text'][-1:] in '.?!,' or new_sentence:
            phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    merged = []                                   # glue one-word phrases onto a neighbour
    for ph in phrases:
        if merged and (len(ph) == 1 or len(merged[-1]) == 1) and len(merged[-1]) + len(ph) <= maxw + 1:
            merged[-1] = merged[-1] + ph
        else:
            merged.append(ph)
    lines = []
    for ph in merged:
        n = 1
        while True:
            size = -(-len(ph) // n)
            parts = [ph[k:k + size] for k in range(0, len(ph), size)]
            if all(len(p) <= maxw + (1 if len(ph) % maxw == 1 else 0) and len(' '.join(x['text'] for x in p)) <= maxc + 4 for p in parts):
                break
            n += 1
        lines += parts
    return lines


def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def write_ass(words, dur, path):
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter SemiBold,66,&H00FFFFFF,&H00FFFFFF,&H64000000,&H78000000,0,0,0,0,100,100,0,0,1,2.2,2.5,2,80,80,{1920 - CAP_Y},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    lines = chunks(words)
    for k, ln in enumerate(lines):
        a = ln[0]['start']
        b = lines[k + 1][0]['start'] if k + 1 < len(lines) and lines[k + 1][0]['start'] - ln[-1]['end'] < 0.6 else ln[-1]['end'] + 0.25
        text = ' '.join(x['text'] for x in ln).replace('{', '(').replace('}', ')')
        if k == 0: text = text[:1].upper() + text[1:]
        ev.append(f'Dialogue: 0,{ass_time(a)},{ass_time(min(b, dur))},Cap,,0,0,0,,{{\\blur0.6}}{text}')
    open(path, 'w').write(hdr + '\n'.join(ev) + '\n')


def hook_png(lines, path):
    rows = ''.join(f'<div class="l"><span>{t}</span></div>' for t in lines)
    html = f'''<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:I;src:url('file://{FONTS}/Inter-600.ttf')}}
*{{margin:0}}html,body{{background:transparent;width:1080px;height:1920px}}
.wrap{{position:absolute;left:0;right:0;top:{HOOK_TOP}px;display:flex;flex-direction:column;align-items:center}}
.l{{display:flex;justify-content:center;margin-top:-14px}}
.l span{{font-family:I,'Helvetica Neue',Helvetica,Arial,sans-serif;font-weight:600;font-size:54px;letter-spacing:-.01em;line-height:1;
  color:#000;background:#fff;padding:16px 26px 18px;border-radius:18px;white-space:nowrap}}
</style><div class="wrap">{rows}</div>'''
    hp = path.replace('.png', '.html'); open(hp, 'w').write(html)
    js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});"
          f"await p.goto('file://{hp}');await p.evaluate(()=>document.fonts.ready);await p.screenshot({{path:'{path}',omitBackground:true}});await b.close()}})()")
    open(f'{WORK}/shot.cjs', 'w').write(js); sh(f'node {WORK}/shot.cjs')


W, H = map(int, sh(f'ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "{SRC}"').strip().split(','))
cw = int(H * 9 / 16) // 2 * 2
specs = json.load(open(SPECS))
for name in (sys.argv[5:] or specs):
    sp = specs[name]
    rng = resolve(sp)
    words, dur = cut_words(rng, sp.get('fix', []))
    cx = max(0, min(W - cw, int(W * sp.get('face_x', 0.5) - cw / 2))) // 2 * 2
    png = f'{WORK}/{name}.png'; hook_png(sp['hook'], png)
    ass = f'{WORK}/{name}.ass'; write_ass(words, dur, ass)
    parts = []
    for k, (a, b) in enumerate(rng):
        pp = f'{WORK}/{name}_{k}.mp4'
        # 30ms audio fades at each joint so the cuts don't click
        sh(f'ffmpeg -v error -y -ss {a} -to {b} -i "{SRC}" -vf "crop={cw}:{H}:{cx}:0,scale=1080:1920:flags=lanczos,fps=30" '
           f'-af "afade=t=in:d=0.03,afade=t=out:st={max(0, b - a - 0.04):.3f}:d=0.04" '
           f'-c:v libx264 -preset fast -crf 15 -c:a pcm_s16le -ar 48000 "{pp.replace(".mp4", ".mov")}"')
        parts.append(pp.replace('.mp4', '.mov'))
    lst = f'{WORK}/{name}.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    out = os.path.join(OUT, f'reel_{name}.mp4')
    sh(f'ffmpeg -v error -y -f concat -safe 0 -i "{lst}" -i "{png}" -filter_complex '
       f'"[0:v][1:v]overlay=0:0,subtitles=\'{ass}\':fontsdir=\'{FONTS}\'[v]" -map "[v]" -map 0:a '
       f'-af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p '
       f'-c:a aac -b:a 192k -ar 48000 -movflags +faststart "{out}"')
    for p in parts: os.remove(p)
    print('done', name, f'{dur:.1f}s', '|', ' '.join(w['text'] for w in words)[:140], flush=True)
