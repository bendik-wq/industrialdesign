"""Stitch THE TERM SHEET shots into one 16:9 film with title/end cards, crossfades and an optional music bed.
usage: python3 stitch_anime.py SHOTDIR OUT.mp4 [MUSIC.mp3]"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(os.path.join(HERE, 'term_sheet.json')))
shots_dir, out = sys.argv[1], sys.argv[2]
music = sys.argv[3] if len(sys.argv) > 3 else None
W, H, FPS, XF = 1920, 1080, 24, 0.5          # crossfade length (s)
TITLE, END = 2.0, 3.0
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', f]).decode().strip())

clips = [os.path.join(shots_dir, s['id'] + '.mp4') for s in spec['shots']]
lens = [TITLE] + [dur(c) for c in clips] + [END]
norm = f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS},format=yuv420p,setsar=1'

inputs, fc = [], []
def card(text, d, size, label):
    fc.append(f"color=c=black:s={W}x{H}:r={FPS}:d={d},format=yuv420p,setsar=1,"
              f"drawtext=fontfile={FONT}:text='{text}':fontcolor=white:fontsize={size}:"
              f"x=(w-text_w)/2:y=(h-text_h)/2:alpha='min(1,t/0.4)'[{label}]")

card('THE TERM SHEET', TITLE, 150, 'v0')
for i, c in enumerate(clips, 1):
    inputs += ['-i', c]
    fc.append(f'[{i-1}:v]{norm}[v{i}]')
card('ZERO DOWN', END, 170, f'v{len(clips)+1}')

# chain xfades
prev, t = 'v0', lens[0]
for i in range(1, len(lens)):
    off = t - XF
    lab = f'x{i}'
    fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[{lab}]')
    prev, t = lab, off + lens[i]
total = t
fc.append(f'[{prev}]fade=t=out:st={total-0.6:.3f}:d=0.6[vout]')

maps = ['-map', '[vout]']
if music:
    inputs += ['-i', music]
    a = len(clips)
    fc.append(f'[{a}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=1,'
              f'afade=t=out:st={total-2.5:.3f}:d=2.5,loudnorm=I=-16:TP=-1.5,aresample=48000[aout]')
    maps += ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']

cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', *inputs, '-filter_complex', ';'.join(fc), *maps,
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-movflags', '+faststart', '-t', f'{total:.3f}', out]
subprocess.run(cmd, check=True)
print(f'{out}  {total:.1f}s')
