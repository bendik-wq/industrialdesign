"""Any footage of him becomes a stage: one folder per reel, made from a list of moments (shoots.json). Nothing in the engine has to know which shoot it is.
    . $LFX/env.sh NAME                sets LF (= $LFX/R/NAME), SRC, HEADF=0, STAGE=1 and the rest for this reel
    python3 shoot.py cut NAME         the moments with handles -> clean.mp4 (3840x2160, a key picture every second), keys.txt, final.wav (clean voice, level set on the used parts), story.json
    python3 shoot.py px NAME          small copy + cut-out + head + hands (four workers)
    python3 shoot.py words NAME       exact word times for the reel's own words, snapped to the sound -> words_exact.json
    python3 shoot.py sheet NAME OUT.jpg   what is in it
shoots.json: {NAME: {"src": file name in $LFX/src without .mp4, "title": ..., "clips": [[from, to, "his exact words"], ...] in seconds of the ORIGINAL file}}"""
import json, os, subprocess as sp, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LFX = os.environ['LFX']; FPS = os.environ.get('FPS', '24000/1001'); F = int(FPS.split('/')[0]) / int(FPS.split('/')[1]); HANDLE = 16; SR = 48000
mode, name = sys.argv[1:3]; S = json.load(open(HERE + '/shoots.json'))[name]; LF = f'{LFX}/R/{name}'; os.makedirs(LF + '/px', exist_ok=True); os.makedirs(LF + '/room', exist_ok=True); SRC = f"{LFX}/src/{S['src']}.mp4"; SRC = SRC if os.path.exists(SRC) else os.environ.get('BRIDGE', 'http://127.0.0.1:9077/') + S['src']; run = lambda *a, **k: sp.run([str(x) for x in a], check=True, **k)
for d in ('type', 'sims'):                                                  # lettering and bakes are shared by all reels
    if not os.path.exists(f'{LF}/{d}'): os.symlink(f'{LFX}/../lf/{d}', f'{LF}/{d}')
def ranges():
    """clips in source frames, and the merged stretches (with handles) that have to be kept"""
    C = [(round(a * F), round(b * F), t) for a, b, t in S['clips']]; R = []
    for a, b in sorted((a - HANDLE, b + HANDLE) for a, b, _ in C):
        a = max(0, a)
        if R and a <= R[-1][1] + 36: R[-1][1] = max(R[-1][1], b)
        else: R.append([a, b])
    return C, R
if mode == 'cut':
    C, R = ranges(); P = []; n = 0; off = []
    vf = f'scale=3840:2160:force_original_aspect_ratio=increase:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv,crop=3840:2160,fps={FPS},format=yuv420p'
    for i, (a, b) in enumerate(R):
        o = f'{LF}/s{i}.mp4'; P.append(o); off.append(n - a); n += b - a
    J = [(f'{LF}/s{i}.mp4', a, b) for i, (a, b) in enumerate(R)]; Q = []
    for o, a, b in J: Q.append(['ffmpeg', '-y', '-v', 'error', '-ss', f'{max(0, a / F - .004):.4f}', '-threads', '2', '-i', SRC, '-map', '0:v:0', '-frames:v', str(b - a), '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', os.environ.get('CRF', '15'), '-bf', '0', '-g', '24', '-keyint_min', '24', '-sc_threshold', '0', '-threads', '2', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', FPS.split('/')[0], o])
    while Q:                                                                # two at a time
        k = [sp.Popen(q) for q in Q[:2]]; Q = Q[2:]; assert all(p.wait() == 0 for p in k)
    open(LF + '/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in P)); run('ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', LF + '/l.txt', '-c', 'copy', '-video_track_timescale', FPS.split('/')[0], LF + '/clean.mp4')
    for p in P: os.remove(p)
    pk = [l.split(',') for l in sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time,flags', '-of', 'csv=p=0', LF + '/clean.mp4'], capture_output=True, text=True).stdout.split()]; assert len(pk) == n, (len(pk), n); open(LF + '/keys.txt', 'w').write('\n'.join(p[0] for p in pk if 'K' in p[1]))
    # voice: the same stretches of the original sound, one clean chain, loudness set on what is used
    raw = f'{LF}/raw.wav'; parts = []
    for i, (a, b) in enumerate(R): o = f'{LF}/v{i}.wav'; run('ffmpeg', '-y', '-v', 'error', '-ss', f'{a / F:.6f}', '-i', SRC, '-map', '0:a:0', '-t', f'{(b - a) / F:.6f}', '-ac', '1', '-ar', SR, '-c:a', 'pcm_s16le', o); parts.append(o)
    X = []
    for (a, b), o in zip(R, parts): w = wave.open(o); x = np.frombuffer(w.readframes(w.getnframes()), np.int16); k = round((b - a) / F * SR); X.append(np.pad(x, (0, max(0, k - len(x))))[:k]); os.remove(o)
    x = np.concatenate(X); w = wave.open(raw, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes()); w.close()
    nr = S.get('nr', 9); chain = f"highpass=f=78,afftdn=nr={nr}:nf=-42:tn=1,equalizer=f=240:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=1.1:g=2.2,acompressor=threshold=-21dB:ratio=2.6:attack=7:release=140:makeup=2.5"
    run('ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', chain, '-c:a', 'pcm_f32le', LF + '/v.wav'); y = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', LF + '/v.wav', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); loc = lambda f: f + next(o for (a, b), o in zip(R, off) if a <= f < b)
    used = np.concatenate([y[round(loc(a) / F * SR):round(loc(b - 1) / F * SR)] for a, b, _ in C]); open(LF + '/u.f32', 'wb').write(used.tobytes()); e = sp.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', LF + '/u.f32', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; import re; I = float(re.findall(r'I: +(-?[\d.]+) LUFS', e)[-1]); g = 10 ** ((-14.2 - I) / 20); y = y * g
    # a soft ceiling at -1.3 dB, so louder words are held and not cut
    c = 10 ** (-1.3 / 20); t = c * .72; m = np.abs(y); y = np.where(m > t, np.sign(y) * (t + (c - t) * np.tanh((m - t) / (c - t))), y); q = (np.repeat(y[:, None], 2, 1) * 32767).round().astype(np.int16); w = wave.open(LF + '/final.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes()); w.close(); [os.remove(f'{LF}/{f}') for f in ('u.f32', 'v.wav', 'l.txt')]
    json.dump(dict(name=name, title=S['title'], total=n, clips=[[round(loc(a) / F, 4), round((loc(b - 1) + 1) / F, 4), t] for a, b, t in C], src=[[a, b, o] for (a, b), o in zip(R, off)]), open(LF + '/story.json', 'w'), indent=1); print(name, n, 'frames', round(n / F, 1), 's kept |', round(sum(b - a for a, b, _ in C) / F, 1), 's used | voice was', I, 'LUFS')
elif mode == 'px':
    e = dict(os.environ); L = HERE + '/../longform/'; w = [sp.Popen([sys.executable, L + 'proxy.py', f'{i}/4'], env=e) for i in range(4)]; assert all(p.wait() == 0 for p in w)
    w = [sp.Popen([os.environ['MPV'], L + 'hands.py', str(i)], env=e, stderr=sp.DEVNULL) for i in range(4)] ; assert all(p.wait() == 0 for p in w); w = [sp.Popen([os.environ['MPV'], HERE + '/face.py', str(i)], env=e, stderr=sp.DEVNULL) for i in range(4)]; assert all(p.wait() == 0 for p in w); run(sys.executable, HERE + '/face.py', 'join', env=e)
elif mode == 'words':
    sys.path.insert(0, HERE + '/../lab'); import retention_align as A, whisper; st = json.load(open(LF + '/story.json')); m = whisper.load_model('small.en'); tk = whisper.tokenizer.get_tokenizer(False); g, n, R = [[]], 0, []
    for a, b, t in st['clips']:
        d = b - a + .3
        if n + d > 28: g.append([]); n = 0
        g[-1].append((a, b, t)); n += d
    for c in g:
        if c: R += A.align(m, tk, c)
    json.dump({name: R}, open(LF + '/words_exact.json', 'w')); json.dump(R, open(LF + '/words.json', 'w')); print(name, len(R), 'words')
elif mode == 'sheet':
    st = json.load(open(LF + '/story.json')); n = 24; import cv2; T = []
    for k in range(n):
        q = sp.run(['ffmpeg', '-v', 'error', '-ss', f"{st['total'] / F * (k + .5) / n:.3f}", '-i', LF + '/clean.mp4', '-frames:v', '1', '-vf', 'scale=480:-2', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout; T.append(np.frombuffer(q, np.uint8).reshape(270, 480, 3))
    cv2.imwrite(sys.argv[3], np.vstack([np.hstack(T[i:i + 6]) for i in range(0, n, 6)]))
