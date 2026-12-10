"""Build the Top 5 physio videos with voiceover, vertical (1080x1920) and YouTube (1920x1080).
python3 build.py [list ...]     lists: williamstown melton melbourne australia (default all)
Voice: Kokoro-82M (open source, Apache-2.0, runs locally) by default. Model files from
github.com/thewh1teagle/kokoro-onnx releases (kokoro-v1.0.onnx, voices-v1.0.bin) in $KOKORO_DIR.
TTS=gemini uses Gemini TTS through treg.to instead (paid, credential injected by the environment proxy)."""
import base64, json, os, subprocess, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
REM = os.path.join(HERE, '..', 'remotion')
OUT = os.path.join(HERE, '..', 'out', 'physio_top5')
WORK = os.path.join(OUT, '_work'); os.makedirs(WORK, exist_ok=True)
FPS, GAP, VOICE, STYLE = 30, 0.45, 'Charon', 'warm, confident, upbeat presenter, natural pace'
scripts = json.load(open(os.path.join(HERE, 'scripts.json')))

TTS = os.environ.get('TTS', 'kokoro')
KVOICE = os.environ.get('KOKORO_VOICE', 'af_heart')
_kokoro = None

def tts(text, path):
    if os.path.exists(path): return
    if TTS == 'kokoro':
        global _kokoro
        from kokoro_onnx import Kokoro
        import soundfile as sf
        if _kokoro is None:
            d = os.environ.get('KOKORO_DIR', os.path.join(HERE, 'kokoro'))
            _kokoro = Kokoro(os.path.join(d, 'kokoro-v1.0.onnx'), os.path.join(d, 'voices-v1.0.bin'))
        audio, sr = _kokoro.create(text, voice=KVOICE, speed=1.0, lang='en-us')
        sf.write(path, audio, sr, subtype='PCM_16'); return
    body = {'contents': [{'parts': [{'text': text, 'speechMetadata': {'style': STYLE}}]}],
            'generationConfig': {'responseModalities': ['AUDIO'],
                                 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': VOICE}}}}}
    for attempt in range(3):
        r = subprocess.run(['curl', '-s', '-m', '180', '-X', 'POST',
                            'https://treg.to/call/google-ai.voice-gen.gemini-3-8-flash-tts?model=gemini-3.8-flash-tts',
                            '-H', 'Content-Type: application/json', '-d', json.dumps(body)], capture_output=True, text=True)
        try:
            data = json.loads(r.stdout)['candidates'][0]['content']['parts'][0]['inlineData']['data']
            open(path, 'wb').write(base64.b64decode(data)); return
        except Exception:
            print('tts retry', attempt, r.stdout[:200])
    raise SystemExit('tts failed: ' + text[:60])

def dur(path):
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

for key in (sys.argv[1:] or ['williamstown', 'melton', 'melbourne', 'australia']):
    sc = scripts[key]; props = json.load(open(os.path.join(HERE, f'{key}.json')))
    segs = [('intro', sc['intro'])] + [(f'r{r}', sc['items'][str(r)]['say']) for r in range(1, 6)] + [('outro', sc['outro'])]
    files, lens = [], []
    for name, text in segs:
        p = os.path.join(WORK, f'{key}_{name}.wav'); tts(text, p); files.append(p); lens.append(dur(p))
    # frames per segment: speech + breathing room; #1 gets extra time for its detail lines
    pad = {'intro': 0.6, 'r1': 1.6, 'outro': 4.5}
    frames = [round((l + pad.get(n, GAP + 0.35)) * FPS) for (n, _), l in zip(segs, lens)]
    frames[0] = max(frames[0], 75)
    props['segs'] = {'intro': frames[0], 'items': frames[1:6], 'outro': frames[6]}
    for it in props['items']:
        it['blurb'] = sc['items'][str(it['rank'])]['blurb']
    pp = os.path.join(WORK, f'{key}_props.json'); json.dump(props, open(pp, 'w'), ensure_ascii=False)
    # voiceover track: each segment starts 0.25 s into its slot
    starts, t = [], 0
    for fr in frames: starts.append(t + 0.25); t += fr / FPS
    total = t
    inputs, chains = [], []
    for i, (f, st) in enumerate(zip(files, starts)):
        inputs += ['-i', f]; chains.append(f'[{i}:a]aresample=48000,adelay={int(st * 1000)}|{int(st * 1000)}[a{i}]')
    vo = os.path.join(WORK, f'{key}_vo.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex',
                    ';'.join(chains) + ';' + ''.join(f'[a{i}]' for i in range(len(files))) + f'amix=inputs={len(files)}:normalize=0,apad,atrim=0:{total:.3f}[vo]',
                    '-map', '[vo]', '-ac', '2', vo], check=True)
    bed = os.path.join(WORK, f'{key}_bed.wav')
    subprocess.run(['python3', os.path.join(HERE, '..', 'render', 'ambient.py'), bed, f'{total + 1:.2f}'], check=True)
    fmts = (('TopFive', 'vertical'), ('TopFiveWide', 'youtube'))
    if os.environ.get('WIDE_FIRST'): fmts = fmts[::-1]
    for comp, tag in fmts:
        final = os.path.join(OUT, f"{props.get('slug', f'top-5-physio-clinics-{key}-2026')}-{tag}.mp4")
        if os.path.exists(final): continue
        silent = os.path.join(WORK, f'{key}_{tag}_silent.mp4')
        subprocess.run(['npx', 'remotion', 'render', 'src/index.ts', comp, silent, f'--props={pp}', '--concurrency=4',
                        '--crf=18', '--log=error'], cwd=REM, check=True)
        final = os.path.join(OUT, f"{props.get('slug', f'top-5-physio-clinics-{key}-2026')}-{tag}.mp4")
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent, '-i', vo, '-i', bed, '-filter_complex',
                        '[1:a]loudnorm=I=-15:TP=-1.5,asplit[v1][sc];[2:a]volume=0.35[b];'
                        '[b][sc]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[bd];'
                        f'[v1][bd]amix=inputs=2:normalize=0,afade=t=out:st={total - 1.5:.2f}:d=1.5,alimiter=limit=0.9[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', final], check=True)
        os.remove(silent)
        print('done', os.path.basename(final), f'{total:.1f}s', flush=True)
