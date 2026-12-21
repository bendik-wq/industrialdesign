"""Flag single-frame glitches: a frame that differs from both neighbours far more than the neighbours differ from each other. python3 flicker.py FRAMES_DIR"""
import glob, sys, cv2, numpy as np
fs = sorted(glob.glob(sys.argv[1] + '/f_*.jpg')); im = [cv2.resize(cv2.imread(f, cv2.IMREAD_REDUCED_GRAYSCALE_4), (240, 135)).astype(np.float32) for f in fs]
d = lambda a, b: np.abs(im[a] - im[b]).mean(); bad = 0
for i in range(1, len(im) - 1):
    a, b, c = d(i, i - 1), d(i, i + 1), d(i - 1, i + 1)
    if min(a, b) > 2.0 and min(a, b) > 1.25 * c: bad += 1; print('spike', fs[i][-11:], f'{a:.1f} {b:.1f} vs {c:.1f}')
print(len(im), 'frames,', bad, 'spikes')
