"""The reel "impossible" in the professional look (stage: ../lab/studio.md, type: ../lab/neon.md, cut: pro_cut.py).
    python3 r_pro_impossible.py still OUT.jpg T [T ...]      full size, side by side (K=.5 smaller)
    python3 r_pro_impossible.py strip OUT.jpg T0 T1 N COLS   sheet of N frames, 270 wide
    python3 r_pro_impossible.py part W/N                     every frame of one third -> pieces of 48 frames in $LF/pro (can be resumed)
    python3 r_pro_impossible.py join OUT.mp4"""
import os, sys, subprocess as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../lab']
import cv2, numpy as np, pro_cut as P, studio as S, neon as N, studio_cut as C
from scipy.ndimage import gaussian_filter1d
F = P.F; LF = os.environ['LF']; END = P.N / F
def t(x):
    """second of the take -> second of the reel, on a whole frame: at the start of a piece exactly on the cut, inside a piece two frames early (a word needs that long to stand)"""
    for (a, b), (sa, _), s in zip(P.FR, P.SEG, P.START):
        if -.02 <= x - sa < .16: return s / F
    return round(P.out(x) * F - 2) / F
# ---------------------------------------------------------------- picture: (from, size, mood, dict)   size = frame pixels per 4K pixel
WIDE, MID, CLOSE = .625, .71, .82
SHOT = [(0., WIDE, 'red', {}), (t(17.34), MID, 'red', {}), (t(21.80), WIDE, 'red', {}),
        (t(24.37), MID, 'wallred', {}), (t(25.82), CLOSE, 'wallred', {}),
        (t(34.42), WIDE, 'blue', {}), (t(36.33), MID, 'green', dict(blend=7)), (t(39.82), WIDE, 'green', {}),
        (t(42.43), CLOSE, 'calm', {}), (t(46.05), .64, 'dim', dict(low=1832)),
        (t(52.21), WIDE, 'wallgreen', {}), (t(54.08), MID, 'wallgreen', {}),
        (t(55.74), CLOSE, 'calm', {}), (t(61.94), WIDE, 'blue', {}), (t(63.05), MID, 'blue', {}), (t(72.38), .87, 'dim', {}),
        (t(.61), WIDE, 'wallblue', {}), (t(6.18), MID, 'wallblue', {}), (t(10.82), WIDE, 'wallgreen', dict(blend=12))]
STARTS = [s[0] for s in SHOT]
_fc = np.load(LF + '/face.npz')['p']; PX = np.nanmean(_fc[P.SRC][:, C.OVAL, 0], 1); CH = np.nanmax(_fc[P.SRC][:, C.OVAL, 1], 1)      # his face in the take, along the reel
for a, b in zip(P.START, P.START[1:]): q = PX[a:b]; q[~np.isfinite(q)] = np.nanmedian(q); PX[a:b] = gaussian_filter1d(q, 16, mode='nearest')
DROP = float(2160 - np.nanmedian(CH))                                                                             # chin -> lower edge of the picture, 4K pixels
def shot(T):
    i = max(k for k, s in enumerate(STARTS) if T >= s - 1e-6); return i, SHOT[i], T - STARTS[i], (STARTS[i + 1] if i + 1 < len(SHOT) else END) - STARTS[i]
def camera(T):
    """-> s, table, face point, room zoom, mood. A cut lands 3 % wide and closes in at once, then a slow push without end"""
    i, (t0, s0, mood, o), u, d = shot(T); z = (1 - .035 * np.exp(-u * 9)) * (1 + .011 * u) if i else 1 + .013 * u
    chin = 868 + (s0 - WIDE) * 330; tb = o.get('low', chin + DROP * s0); fy = tb - (DROP + 400) * s0; table = fy + (tb - fy) * z; s = s0 * z
    if o.get('blend'): mood = S.mix(SHOT[i - 1][2], mood, N.ease(u * F / o['blend']))
    return s, table, (540., fy), 1 + (s / WIDE - 1) * .45, mood
# ---------------------------------------------------------------- words and graphics
def cap(a, b, text, **k): return (t(a), t(b), 'caption', dict(text=text, **k))
def qt(a, b, text, **k): return (t(a), t(b), 'quiet', dict(text=text, **k))
f_ = lambda a, b: (t(b) - t(a)) * F
CL = dict(cy=1112)                                                     # captions sit a little lower when he is close
PLAN = [(-3 / F, t(17.34), 'title', (('100% VENDOR FINANCE', 'IS IMPOSSIBLE'), dict(hot=1, inn='smear', nin=5))),
    cap(17.34, 18.02, 'TEACH YOU|HOW TO', cy=1050), cap(18.02, 21.80, 'BUY|BUSINESSES', cy=1050, inn='mosaic'),
    cap(21.80, 22.31, 'THEY WILL SAY', cap=72), cap(22.31, 24.37, '100% VENDOR|FINANCE.', cap=92, inn='mosaic'),
    cap(24.37, 24.79, 'IT IS', cy=1050), (t(24.79), t(25.82), 'stamp', dict(text='IMPOSSIBLE', width=900, inn='press', tilt=-4, cy=1060, out='cut')),
    (t(25.82), t(26.49), 'stamp', dict(text='IMPOSSIBLE', width=980, inn='press', tilt=-4, **CL)), cap(26.49, 34.42, "IT'S A|SCAM.", key='SCAM.', tone='hot', face='black', cap=118, inn='smear', nin=5, **CL),
    (t(34.42), t(36.33), 'camera', dict(start=0., x0=130, x1=950, y0=250, y1=1560)), cap(34.42, 35.25, "I'M SAYING THIS", cap=72), cap(35.25, 35.93, "AS SOMEONE|WHO'S", inn='mosaic'), (t(35.93), t(36.33), 'hand', dict(text='literally')),
    cap(36.33, 37.75, 'DONE|THE DEALS', key='DONE', tone='green', cap=100, cy=1050), qt(37.75, 39.82, 'done the deals|that the', cy=1050),
    cap(39.82, 40.76, 'MOST|ACQUIRERS', inn='mosaic'), cap(40.76, 41.23, 'OUT THERE SAY', cap=76), (t(41.23), t(42.43), 'stamp', dict(text='IMPOSSIBLE', width=880, inn='press', cy=1030)), (t(41.52), t(42.43), 'strike', dict(w=960, cy=1030, tone='green', h=20, tilt=-3.2)),
    qt(42.43, 43.62, 'now when i|showed it', **CL), qt(43.62, 44.11, 'to my', **CL), cap(44.11, 45.40, 'BILLIONAIRE|MENTOR', key='BILLIONAIRE', tone='blue', **CL), qt(45.40, 46.05, 'i said,', **CL),
    (t(46.05), t(52.21), 'terms', dict(y=232, rowh=122, size=(34, 28), room=.80, head='my first ever deal', rows=[('Vendor finance', '100%'), ('Cash straight away', 'SIX FIGURES')], step=8, lit=[(f_(46.05, 49.70), 0, 'green')], tone='green')),
    cap(46.05, 46.78, 'CHECK OUT|THE DEAL', cy=1376), cap(46.78, 47.54, 'THAT I DID', cy=1376, inn='mosaic'), cap(47.54, 49.68, 'MY FIRST|EVER DEAL', cy=1376), cap(49.68, 52.21, '100% VENDOR|FINANCE', key='100% VENDOR', tone='green', cy=1376, inn='mosaic'),
    (t(52.21), t(54.08), 'card', dict(label='Pulled out', value='SIX FIGURES', sub='cash, straight away', small=(30, 32), tone='green', w=840, h=330, cap=100, cy=1080)), cap(54.08, 55.74, 'FOR MYSELF', key='MYSELF', tone='green', cy=1050),
    qt(55.74, 56.39, 'and he goes', **CL), (t(56.39), t(57.90), 'hand', dict(text='amazing.', cap=120, **CL)), (t(57.90), t(58.50), 'hand', dict(text='fantastic.', cap=112, nin=5, **CL)), qt(58.50, 59.31, "i've never seen", **CL), qt(59.31, 61.94, 'something like|this before.', **CL),
    cap(61.94, 63.02, 'THIS IS A GUY|THAT HAS A', cap=76), cap(63.02, 64.30, '30, 40|YEAR CAREER', key='30, 40', tone='blue', cap=100, lead=.24, cy=1050), cap(64.30, 72.38, 'IN CORPORATE|FINANCE.', cy=1050, inn='mosaic'),
    cap(72.38, .61, 'THAT SAYS|SOMETHING.', cap=92, cy=1130),
    cap(.61, 1.22, 'YOU WANT TO|LOOK FOR', cap=78), cap(1.22, 1.63, 'PEOPLE|WHO ARE', inn='mosaic'),
    (t(1.63), END, 'steps', dict(tone='green', rows=[('MOTIVATED TO SELL', 1, 'outside of financial gain', f_(1.63, 2.24)), ('NO MONEY DOWN DEALS', f_(1.63, 7.98), 'only these types of people will accept', f_(1.63, 6.21)), ('MONEY OVER TIME', f_(1.63, 12.09), 'people who are happy to accept', f_(1.63, 10.85))], all=f_(1.63, 13.06), out='cut'))]
def nape(him, f, cs=C.S):
    """beside his neck, below the ears: short hair and the last bits of the black gym gear behind him carried a brown edge from the skin next door. What is dark there goes neutral and quiet; skin is bright and stays"""
    F_, a, o = him; q = _fc[f] if np.isfinite(_fc[f]).all() else None
    if q is None: return him
    q = q[C.OVAL] * cs - o; l, r, t0, b = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(); fw, fh = r - l, b - t0; y0, y1, x0, x1 = int(t0 + .58 * fh), int(t0 + 1.0 * fh), int(max(0, l - .5 * fw)), int(min(F_.shape[1], r + .5 * fw)); R = F_[y0:y1, x0:x1].astype(np.float32); y = (np.arange(y0, y1, dtype=np.float32)[:, None] - t0) / fh; x = np.arange(x0, x1, dtype=np.float32)[None]
    c = lambda v: np.clip(v, 0, 1); w = c((y - .60) / .08) * c((.99 - y) / .10) * np.maximum(c((l + .12 * fw - x) / (.05 * fw)) * c((x - l + .45 * fw) / (.2 * fw)), c((x - r + .12 * fw) / (.05 * fw)) * c((r + .45 * fw - x) / (.2 * fw))); m = R.max(2); w = cv2.GaussianBlur(w * c((92 - m) / 26), (0, 0), 1.2)[..., None]; lum = R @ np.float32((.114, .587, .299)); F_ = F_.copy(); F_[y0:y1, x0:x1] = R * (1 - w) + np.minimum(lum, 26)[..., None] * np.float32((1.02, .98, 1.)) * .62 * w; return F_, a, o
def him(n):
    f = P.SRC[n]
    if not os.path.exists(C.files(f)[1]):                               # preview while the cut-out is still being made: the nearest frame that is there
        d = os.path.dirname(C.files(0)[1]); g = sorted(int(x[:5]) for x in os.listdir(d) if x.endswith('.png') and '.t.' not in x); f2 = min(g, key=lambda q: abs(q - f)); assert os.environ.get('LOOSE'), f'no cut-out for frame {f}'; f = f2
        return C.read(f), float(np.nanmean(_fc[f][C.OVAL, 0]))
    return nape(C.read(f), f), float(PX[n])
def frame(n, layers=True):
    T = n / F; s, table, face, rz, mood = camera(T); (Fg, a, o), px = him(n); L = N.at(T, PLAN) if layers else []
    return S.frame((Fg, a, (px * C.S - o[0], 2160 * C.S - o[1])), L, mood=mood, s=s, x=540., y=table + 6, table=table, rz=rz, n=n, face=face)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'still': k = float(os.environ.get('K', 1)); I = [frame(min(P.N - 1, round(float(x) * F))) for x in sys.argv[3:]]; cv2.imwrite(sys.argv[2], np.hstack([cv2.resize(i, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k != 1 else i for i in I]), [cv2.IMWRITE_JPEG_QUALITY, 95])
    elif m == 'strip':
        a, b, c, w = float(sys.argv[3]), min(END - .5 / F, float(sys.argv[4])), int(sys.argv[5]), int(sys.argv[6]); O = []
        for x in np.linspace(a, b, c): i = cv2.resize(frame(min(P.N - 1, int(x * F + .5))), (270, 480), interpolation=cv2.INTER_AREA); cv2.putText(i, f'{x:.2f}', (6, 18), 0, .5, (0, 255, 255), 1, cv2.LINE_AA); O.append(i)
        O += [O[0] * 0] * (-len(O) % w); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(O[i:i + w]) for i in range(0, len(O), w)]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    elif m == 'part':
        W, n = map(int, sys.argv[2].split('/')); d = LF + '/pro'; os.makedirs(d, exist_ok=True); B = list(range(0, P.N, 48))
        for a in B[W::n]:
            p = f'{d}/{a:05d}.mp4'
            if os.path.exists(p): continue
            e = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '24000/1001', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-threads', '1', '-g', '48', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', p + '.t.mp4'], stdin=sp.PIPE)
            for i in range(a, min(P.N, a + 48)): e.stdin.write(frame(i).tobytes())
            e.stdin.close(); assert e.wait() == 0; os.replace(p + '.t.mp4', p); print(a, flush=True)
    elif m == 'join':
        d = LF + '/pro'; l = d + '/l.txt'; open(l, 'w').write(''.join(f"file '{d}/{a:05d}.mp4'\n" for a in range(0, P.N, 48))); P.voice(d + '/v.wav'); r = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', d + '/v.wav', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; import json; I = float(json.loads(r[r.rindex('{'):r.rindex('}') + 1])['input_i'])
        sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', l, '-i', d + '/v.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', f'{END:.5f}', sys.argv[2]], check=True); print('gain', round(-14 - I, 2), 'dB')
