"""Stitch THE TERM SHEET shots into one 16:9 film: title/end cards, crossfades, the shots' own sound effects,
voice-over lines placed at spec['vo'][i]['at'] seconds, and a music bed that ducks under the voice.
usage: python3 stitch_anime.py SHOTDIR OUT.mp4 [MUSIC.mp3] [--vo=DIR]   (DIR holds 00.mp3, 01.mp3 ... per vo line)"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(os.path.join(HERE, 'term_sheet.json')))
pos = [a for a in sys.argv[1:] if not a.startswith('--')]
shots_dir, out = pos[0], pos[1]
music = pos[2] if len(pos) > 2 else None
vo_dir = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--vo=')), None)
W, H, FPS, XF = 1920, 1080, 24, 0.5          # crossfade length (s)
TITLE, END = 2.0, 3.0
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

def probe(f, what='format=duration'):
    return subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', what, '-of', 'csv=p=0', f]).decode().strip()

clips = [os.path.join(shots_dir, s['id'] + '.mp4') for s in spec['shots']]
lens = [TITLE] + [float(probe(c)) for c in clips] + [END]
norm = f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},format=yuv420p,setsar=1'

inputs, fc, n = [], [], 0
def add(path):
    global n
    inputs.extend(['-i', path]); n += 1; return n - 1

def card(text, d, size, label):
    fc.append(f"color=c=black:s={W}x{H}:r={FPS}:d={d},format=yuv420p,setsar=1,"
              f"drawtext=fontfile={FONT}:text='{text}':fontcolor=white:fontsize={size}:"
              f"x=(w-text_w)/2:y=(h-text_h)/2:alpha='min(1,t/0.4)'[{label}]")

card('THE TERM SHEET', TITLE, 150, 'v0')
for i, c in enumerate(clips, 1):
    fc.append(f'[{add(c)}:v]{norm}[v{i}]')
card('ZERO DOWN', END, 170, f'v{len(clips)+1}')

# chain xfades, remembering where each segment starts
prev, t, starts = 'v0', lens[0], [0.0]
for i in range(1, len(lens)):
    off = t - XF
    starts.append(off)
    fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]')
    prev, t = f'x{i}', off + lens[i]
total = t
fc.append(f'[{prev}]fade=t=out:st={total-0.6:.3f}:d=0.6[vout]')

# sound effects from the shots themselves (Kling generate_audio), placed under their pictures
sfx = []
for i, c in enumerate(clips, 1):
    if probe(c, 'stream=codec_type').count('audio'):
        ms = int(starts[i] * 1000)
        fc.append(f'[{i-1}:a]aresample=48000,afade=t=in:d=0.3,afade=t=out:st={lens[i]-0.4:.3f}:d=0.4,'
                  f'adelay={ms}|{ms},volume=0.5[s{i}]')
        sfx.append(f'[s{i}]')

vo = []
if vo_dir:
    for k, line in enumerate(spec.get('vo', [])):
        f = os.path.join(vo_dir, f'{k:02d}.mp3')
        if not os.path.exists(f): continue
        ms = int(line['at'] * 1000)
        fc.append(f'[{add(f)}:a]loudnorm=I=-16:TP=-2,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[o{k}]')
        vo.append(f'[o{k}]')

maps = ['-map', '[vout]']
mix = []
if vo:
    fc.append(''.join(vo) + f'amix=inputs={len(vo)}:normalize=0,apad[vo_all]')
    fc.append('[vo_all]asplit[vo_mix][vo_key]')
if music:
    m = add(music)
    fc.append(f'[{m}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,'
              f'afade=t=in:d=1,afade=t=out:st={total-2.5:.3f}:d=2.5,volume=0.32[mus]')
    if vo:   # duck the music under the voice
        fc.append('[mus][vo_key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=500[mus_d]')
        mix.append('[mus_d]')
    else:
        mix.append('[mus]')
if vo: mix.append('[vo_mix]')
mix += sfx
if mix:
    fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.3f},'
              'loudnorm=I=-14:TP=-1.0,aresample=48000[aout]')
    maps += ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']

cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *inputs, '-filter_complex', ';'.join(fc), *maps,
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-movflags', '+faststart', '-t', f'{total:.3f}', out]
subprocess.run(cmd, check=True)
print(f'{out}  {total:.1f}s')
