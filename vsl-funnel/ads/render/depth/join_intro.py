"""Join a rendered intro to the start of a finished long video without re-encoding the rest.
python3 join_intro.py FRAMES_DIR INTRO.wav CLEAN.mp4 FULL.mp4 WORK OUT.mp4 FIRST_FULL_FRAME KEYFRAME [CHAPTERS.json]
FIRST_FULL_FRAME = frame of the full edit that follows the intro's last frame. KEYFRAME = first keyframe of FULL after it, free of half-shown captions.
The last 14 intro frames dissolve into CLEAN (same edit, no captions), so colour matches exactly. FULL is stream-copied from KEYFRAME: encoder settings must match (compare extradata)."""
import json, os, subprocess as sp, sys, wave
import numpy as np
F, A, CL, FU, T, OUT, J, K = *sys.argv[1:7], int(sys.argv[7]), int(sys.argv[8]); H = os.path.dirname(os.path.abspath(__file__)); R = 24000 / 1001; os.makedirs(T + '/c', exist_ok=True)
run = lambda *a: sp.run(['ffmpeg', '-y', '-v', 'error', *a], check=True); N = len([f for f in os.listdir(F) if f.startswith('f_')]); a0 = J - 14
if not os.path.exists(f'{T}/c/c_{K - 1:04d}.png'): run('-t', str(K / R + 1), '-i', CL, '-vf', f"select='between(n,{a0},{K - 1})',scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb24", '-vsync', '0', '-frames:v', str(K - a0), '-start_number', str(a0), '-sws_flags', 'accurate_rnd+full_chroma_int+full_chroma_inp', '-pix_fmt', 'rgb24', '-compression_level', '1', f'{T}/c/c_%04d.png')
fin = open(H + '/finish_doodle.txt').read().strip().replace('W:H', '3840:2160').replace(',format=yuv444p', '')
TR = [int(v) for v in os.environ.get('TRIM', '0,0,0').split(',')]  # whole-level colour offset FULL minus CLEAN (r,g,b), measured at the splice
X = (N - 14) / R; tot = N + K - J
run('-framerate', '24000/1001', '-i', F + '/f_%05d.jpg', '-framerate', '24000/1001', '-start_number', str(a0), '-i', f'{T}/c/c_%04d.png', '-filter_complex',
    f'[0:v]scale=3840:2160,setsar=1,{fin},format=gbrp,tpad=stop_mode=clone:stop={K - J}[x];[1:v]trim=end_frame={K - a0},setsar=1,format=gbrp,lutrgb=r=clip(val+{TR[0]}\\,0\\,255):g=clip(val+{TR[1]}\\,0\\,255):b=clip(val+{TR[2]}\\,0\\,255),format=gbrap,fade=in:st=0:d=0.5:alpha=1,setpts=PTS-STARTPTS+{X}/TB[y];[x][y]overlay=eof_action=pass:format=gbrp,scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setsar=0[v]',
    '-map', '[v]', '-frames:v', str(tot), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-threads', '6', '-x264-params', 'zones=0,9999,b=2.2:chromaloc=0', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '24000', f'{T}/head.mp4')
run('-ss', f'{K / R + .004:.4f}', '-i', FU, '-map', '0:v:0', '-c', 'copy', '-video_track_timescale', '24000', '-avoid_negative_ts', 'make_zero', f'{T}/tail.mp4')
ex = [sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=extradata', '-show_data', '-of', 'default=nk=1:nw=1', f]) for f in (f'{T}/head.mp4', f'{T}/tail.mp4')]; assert ex[0] == ex[1], 'encoder headers differ: the copied part would not decode'
# sound: find the same words in both tracks, cross over there
SR = 48000; run('-i', FU, '-vn', '-ac', '2', '-ar', str(SR), f'{T}/full.wav'); rd = lambda f: np.frombuffer(wave.open(f).readframes(10 ** 9), '<i2').reshape(-1, 2).astype(np.float32) / 32768
i, f = rd(A), rd(f'{T}/full.wav'); P = int(N / R * SR); i = np.pad(i, ((0, max(0, P - len(i))), (0, 0)))[:P]; Q = int(J / R * SR); W = int(1.2 * SR); m = i[P - W:P].mean(1); g = f[Q - W - 9600:Q + 9600].mean(1); c = np.correlate(g[::4], m[::4], 'valid'); s = int(np.argmax(c)) * 4 - 9600; seg = f[Q - W + s:Q + s].mean(1); r = float((seg * m).sum() / np.sqrt((seg ** 2).sum() * (m ** 2).sum())); gain = float(np.sqrt((seg ** 2).mean() / (m ** 2).mean()))
print(f'sound: tracks line up with {s / SR * 1000:.0f} ms shift, match {r:.2f}, level ratio {gain:.2f}'); use = s if r > .6 and abs(s) < .06 * SR else 0
X = int(.04 * SR); w = np.linspace(0, 1, X)[:, None]; a = i * min(1.25, max(.8, gain)); b = f[Q + use - X:]; o = np.concatenate([a[:P - X], a[P - X:P] * (1 - w) + b[:X] * w, b[X:]])
if use: k = int(2 * SR); o = o  # the remaining offset stays under 60 ms, inside normal lip-sync tolerance
wv = wave.open(f'{T}/mix.wav', 'wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((o.clip(-1, 1) * 32767).astype('<i2').tobytes()); wv.close()
open(f'{T}/l.txt', 'w').write(f"file '{T}/head.mp4'\nfile '{T}/tail.mp4'\n"); sh = (N - J) / R; extra = []
if len(sys.argv) > 9:
    ch = json.load(open(sys.argv[9])); full = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', FU])); t = [0.] + [c[0] + sh for c in ch[1:]] + [full + sh]
    open(f'{T}/m.txt', 'w').write(';FFMETADATA1\n' + ''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(t[k] * 1000)}\nEND={int(t[k + 1] * 1000)}\ntitle={c[1]}\n' for k, c in enumerate(ch))); extra = ['-i', f'{T}/m.txt', '-map_metadata', '2', '-map_chapters', '2']
run('-f', 'concat', '-safe', '0', '-i', f'{T}/l.txt', '-i', f'{T}/mix.wav', *extra, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT); print('joined', OUT, 'shift', round(sh, 3), 's')
