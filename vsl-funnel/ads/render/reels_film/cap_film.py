"""Captions + sound for the vertical film cut. python3 cap_film.py FRAMES WORK VOICE.wav T_JSON OUT.mp4"""
import json, re, subprocess as sp, sys, glob
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FR, V, TJ, OUT = sys.argv[1:5]; F = 24000 / 1001; import os; FT = ImageFont.truetype(os.path.dirname(os.path.abspath(__file__)) + '/../../remotion/public/fonts/Inter-700.ttf', 58)
EDL = [[1412.92, 1414.27, 0], [1415.42, 1416.47, 1.35], [1439.95, 1445.02, 2.42], [1446.66, 1448.44, 7.46], [1543.24, 1545.66, 9.39], [1643.42, 1644.05, 12.3], [1644.62, 1647.9, 12.92], [1653.55, 1656.72, 16.74], [5.46, 10.1, 20.0]]
W = [(w['start'], w['end'], w['word'].strip()) for s in json.load(open(TJ))['segments'] for w in s.get('words', [])]; assert W, 'no word times'
# exact caption lines for this cut, by output time (checked against his words)
LINES = [(0, 1.3, "no one's gonna pay"), (1.36, 2.4, "the price you're after"), (2.42, 3.1, 'I might buy it'), (3.1, 4.5, 'at a price close to it'), (4.6, 5.4, 'if we change'), (5.45, 6.75, 'the structure'), (6.8, 8.0, 'of the money'), (8.05, 9.2, 'when you get the money'), (9.4, 10.35, "here's ten million dollars"), (10.4, 11.75, 'over ten years'), (12.3, 13.3, 'there are over'), (13.35, 15.5, '23,000 clinics'), (15.55, 16.3, 'in Australia'), (16.75, 18.1, 'I only need 100'), (18.15, 19.1, 'or 150 or so'), (19.15, 19.95, 'of these clinics'), (20.0, 20.7, "today I'm going to"), (20.7, 21.4, 'be talking about'), (21.45, 22.7, 'how to contact'), (22.75, 25.2, 'and negotiate with sellers')]
G = []
for a, b, o in EDL:
    g = []
    for s, e, w in W:
        m = (s + min(e, s + .5)) / 2
        if a - .03 <= m <= b:
            if g and (len(g) == 4 or len(' '.join(x[2] for x in g) + w) > 19 or s - a + o - g[-1][1] > .5 or re.search(r'[.,?!]$', g[-1][2])): G.append(g); g = []
            g.append((s - a + o, min(e, s + .7) - a + o, w))
    if g: G.append(g)
C = []
G = [[(a, b, t)] for a, b, t in LINES]
for k, g in enumerate(G):
    n = G[k + 1][0][0] if k + 1 < len(G) else 1e9; im = Image.new('L', (1080, 140)); s = ' '.join(x[2] for x in g).rstrip('.,'); ImageDraw.Draw(im).text((540, 70), s, font=FT, fill=255, anchor='mm'); a = np.asarray(im, np.float32)[..., None] / 255; h = np.asarray(im.filter(ImageFilter.GaussianBlur(9)), np.float32)[..., None] / 255; C.append((0 if g[0][0] < .3 else g[0][0] - .04, min(g[-1][1], n), a, np.clip(h * 1.4, 0, .65), s))
print(' | '.join(f'{c[0]:.1f} {c[4]}' for c in C)); fs = sorted(glob.glob(FR + '/f_*.jpg'))
p = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-framerate', '24000/1001', '-i', '-', '-i', V, '-vf', 'noise=alls=2:allf=t+u,scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-af', 'aresample=48000,apad', '-ac', '2', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], stdin=sp.PIPE)
for i, f in enumerate(fs + [fs[-1]] * 12):
    im = cv2.imread(f).astype(np.float32); t = i / F
    for a, b, x, h, s in C:
        if a <= t < b: r = im[190:330]; r *= 1 - h; im[190:330] = r * (1 - x) + 255 * x; break
    p.stdin.write((im + .5).clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
