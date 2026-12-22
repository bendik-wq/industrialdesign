"""Measure how a film is actually cut and shot. python3 measure.py FILM OUT.json [start_s] [len_s]
Reads small grey+colour frames through ffmpeg and reports, per shot: length, motion, camera drift, brightness, where the eye is pulled; and per cut: how far the eye has to jump.
Eye position = centre of mass of motion plus local contrast, a cheap stand-in for gaze. Treat it as relative (film against film), not as eye tracking."""
import json, subprocess, sys
import numpy as np, cv2
def frames(f, ss=0, dur=None, w=160, h=90, crop=None):
    vf = (crop + ',' if crop else '') + f'scale={w}:{h}'
    p = subprocess.Popen(['ffmpeg', '-v', 'error'] + (['-ss', str(ss)] if ss else []) + ['-i', f] + (['-t', str(dur)] if dur else []) + ['-vf', vf, '-an', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10**7)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
def fps(f): a, b = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate', '-of', 'csv=p=0', f]).decode().strip().strip(',').split('/'); return float(a) / float(b)
YY, XX = np.mgrid[0:90, 0:160].astype(np.float32); XX /= 160; YY /= 90
def eye(g, m):
    s = cv2.absdiff(g, cv2.GaussianBlur(g, (0, 0), 9)); s = cv2.GaussianBlur(s, (0, 0), 5); s = s / (s.sum() + 1e-6)
    t = m.sum() / m.size; mm = cv2.GaussianBlur(m, (0, 0), 5); mm = mm / (mm.sum() + 1e-6); k = min(1., t / 3); w = (s ** 2 / ((s ** 2).sum() + 1e-12) + 1e-9) * (1 - k) + (mm ** 2 / ((mm ** 2).sum() + 1e-9)) * k
    return float((w * XX).sum()), float((w * YY).sum())
def run(f, ss=0, dur=None, crop=None):
    R = fps(f); D, M, L, S, G, EX, H = [], [], [], [], [], [], []; pg = ph = None
    for im in frames(f, ss, dur, crop=crop):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); hs = cv2.calcHist([im], [0, 1, 2], None, [6, 6, 6], [0, 256] * 3).ravel(); hs /= hs.sum()
        m = np.abs(g - pg) if pg is not None else np.zeros_like(g)
        D.append(float(np.abs(hs - ph).sum() / 2) if ph is not None else 0.); M.append(float(m.mean())); L.append(float(g.mean())); S.append(float(cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[..., 1].mean())); EX.append(eye(g, m)); G.append(float(np.percentile(g, 95) - np.percentile(g, 5))); pg, ph = g, hs
    D, M = np.array(D), np.array(M); n = len(D); sc = D * 60 + M; cuts = [0]
    for i in range(2, n - 2):  # a cut is a spike far above its neighbourhood in both colour and pixels
        a, b = max(0, i - 12), min(n, i + 13); nb = np.concatenate([sc[a:max(a, i - 1)], sc[i + 2:b]])
        if sc[i] > 14 and M[i] > 6 and sc[i] >= sc[a:b].max() and sc[i] > 3.2 * (np.median(nb) + 1.2) and i - cuts[-1] > max(3, .15 * R): cuts.append(i)
    cuts.append(n); sh = np.diff(cuts) / R; EX = np.array(EX); jump = []
    for c in cuts[1:-1]: jump.append(float(np.hypot(*((EX[max(0, c - 3):c].mean(0) - EX[c + 1:c + 5].mean(0)) * [1, .5625]))))
    inner = np.ones(n, bool); inner[[c for c in cuts[:-1]]] = False; mot = M[inner]
    q = lambda a: [round(float(v), 3) for v in np.percentile(a, [10, 25, 50, 75, 90])] if len(a) else None
    ls = np.log(sh[sh > 0]); x = (sh - sh.mean()); 
    out = dict(film=f.split('/')[-1], minutes=round(n / R / 60, 1), fps=round(R, 3), shots=len(sh), asl=round(float(sh.mean()), 2), median_shot=round(float(np.median(sh)), 2), shot_pct=q(sh), log_sd=round(float(ls.std()), 2), motion=q(mot), still_share=round(float((mot < .8).mean()), 3), brightness=q(L), contrast=q(G), eye_jump=q(jump), eye_x=q(EX[:, 0]), eye_y=q(EX[:, 1]),
        center_third=round(float(((EX[:, 0] > 1 / 3) & (EX[:, 0] < 2 / 3)).mean()), 3), longest=round(float(sh.max()), 1), lag1=round(float(np.corrcoef(x[:-1], x[1:])[0, 1]), 2) if len(sh) > 5 else None, saturation=round(float(np.mean(S)), 1))
    out['cuts'] = [round(c / R, 3) for c in cuts[:-1]]; k = max(1, len(sh) // 10); out['asl_by_tenth'] = [round(float(np.mean(s)), 2) for s in np.array_split(sh, 10)] if len(sh) >= 20 else None
    return out
if __name__ == '__main__':
    o = run(sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else 0, float(sys.argv[4]) if len(sys.argv) > 4 else None); json.dump(o, open(sys.argv[2], 'w')); print({k: v for k, v in o.items() if k != 'cuts'})
