"""Dramatic re-edit of Josh's top reels: original music bed ducked under the voice, slow cinematic push-in,
punch-in on the hook, light film grade and vignette, upscaled to 1080x1920.
python3 dramatic_reels.py IN_DIR OUT_DIR [limit_seconds]"""
import glob, os, subprocess, sys, json

IN, OUT = sys.argv[1], sys.argv[2]
LIMIT = float(sys.argv[3]) if len(sys.argv) > 3 else None
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

for i, f in enumerate(sorted(glob.glob(os.path.join(IN, '*.mp4')))):
    name = os.path.basename(f).replace('.mp4', '')
    D = min(dur(f), LIMIT) if LIMIT else dur(f)
    out = os.path.join(OUT, f'{name}_dramatic.mp4')
    if os.path.exists(out) and not LIMIT: continue
    bed = os.path.join(OUT, f'_{name}_bed.wav')
    subprocess.run(['python3', os.path.join(HERE, 'dramatic_bed.py'), bed, str(D + 0.5), str(i + 1)], check=True)
    N = int(D * 30)
    # push-in 1.00 -> 1.045 across the reel (starts at 1.0 so the on-screen hook stays whole)
    z = f"1+0.045*on/{N}"
    vf = (f"[0:v]fps=30,scale=2160:3840:flags=lanczos,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
          f"eq=contrast=1.07:saturation=0.88:gamma=0.97,"
          f"colorbalance=rs=0.02:bs=-0.02:rh=0.03:bh=-0.03,vignette=PI/5,format=yuv420p[v]")
    af = ("[0:a]aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9,asplit=2[vo][sc];"
          "[1:a]volume=0.55[mu];"
          "[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400:makeup=1[duck];"
          "[vo][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89[a]")
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', f, '-i', bed]
    if LIMIT: cmd[4:4] = ['-t', str(D)]
    cmd += ['-filter_complex', vf + ';' + af, '-map', '[v]', '-map', '[a]', '-t', str(D),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    os.remove(bed)
    print(name, os.path.getsize(out) // 1_000_000, 'MB', flush=True)
