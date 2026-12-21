"""Depth prep: turn a locked-off talking-head shot into layers a virtual camera can fly through.
    python3 prep.py SPEC.json frames|matte|plate [clip ...]
SPEC: {"src","work","height":1080,"handles":12,"clips":{"a":{"in":s,"out":s}},"plate_times":[...]}
Writes WORK/<clip>/rgb_%04d.jpg, fg_%04d.webp (RGBA, decontaminated) and WORK/plate.jpg.
Matting: Robust Video Matting (recurrent, so hair is stable frame to frame). Model path in $RVM."""
import glob, json, os, subprocess, sys
import cv2, numpy as np, onnxruntime as ort
S = json.load(open(sys.argv[1])); W = S['work']; H = S.get('height', 1080); hd = S.get('handles', 12); FPS = 24000 / 1001
os.makedirs(W, exist_ok=True)
names = sys.argv[3:] or list(S['clips'])


def sess():
    o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('THREADS', '4'))
    return ort.InferenceSession(os.environ['RVM'], o, providers=['CPUExecutionProvider'])


def run(s, im, rec, ratio):
    x = im[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
    fgr, pha, *rec = s.run([], {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': np.array([ratio], np.float32)})
    return fgr[0].transpose(1, 2, 0)[..., ::-1], pha[0, 0], rec


zero = lambda: [np.zeros((1, 1, 1, 1), np.float32)] * 4
RATIO = S.get('ratio', 480 / H)

if sys.argv[2] == 'frames':
    ps = []
    for n in names:
        c = S['clips'][n]; os.makedirs(f'{W}/{n}', exist_ok=True)
        t0 = c['in'] - hd / FPS; nf = round((c['out'] - c['in']) * FPS) + 2 * hd
        ps.append(subprocess.Popen(f'ffmpeg -y -v error -ss {t0:.4f} -i "{S["src"]}" -frames:v {nf} -vf scale=-2:{H}:flags=lanczos -q:v 1 -qmin 1 -start_number 0 {W}/{n}/rgb_%04d.jpg', shell=True))
    [p.wait() for p in ps]
elif sys.argv[2] == 'matte':
    s = sess()
    for n in names:
        fs = sorted(glob.glob(f'{W}/{n}/rgb_*.jpg')); rec = zero()
        first = cv2.imread(fs[0])
        for _ in range(4): _, _, rec = run(s, first, rec, RATIO)      # warm the recurrent state so frame 0 is clean
        for f in fs:
            im = cv2.imread(f); fgr, a, rec = run(s, im, rec, RATIO)
            a = np.clip((a - 0.04) / 0.92, 0, 1)
            src = im.astype(np.float32) / 255
            k = np.clip((a - 0.9) / 0.1, 0, 1)[..., None]                # solid areas keep the real pixels, edges use the predicted colour
            col = src * k + fgr * (1 - k)
            out = np.dstack([col, a]); cv2.imwrite(f.replace('rgb_', 'fg_').replace('.jpg', '.webp'), (out.clip(0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 96])
        print('matte', n, len(fs), flush=True)
elif sys.argv[2] == 'plate':
    P = f'{W}/_plate'; os.makedirs(P, exist_ok=True); ts = S['plate_times']
    for i in range(0, len(ts), 4):
        [p.wait() for p in [subprocess.Popen(f'ffmpeg -y -v error -ss {t} -i "{S["src"]}" -frames:v 1 -vf scale=-2:{H}:flags=lanczos -q:v 1 {P}/{j:03d}.png', shell=True) for j, t in enumerate(ts[i:i + 4], i)]]
    s = sess(); ims, ms = [], []
    for f in sorted(glob.glob(f'{P}/*.png')):
        im = cv2.imread(f); rec = zero()
        for _ in range(3): _, a, rec = run(s, im, rec, RATIO)
        ms.append(cv2.dilate((a > 0.02).astype(np.uint8), np.ones((H // 36,) * 2, np.uint8)) > 0); ims.append(im)
    ims, ms = np.stack(ims).astype(np.float32), np.stack(ms)
    ims[ms] = np.nan; seen = (~ms).sum(0)
    out = np.zeros(ims.shape[1:], np.float32)
    for y in range(0, H, 60): out[y:y + 60] = np.nanmedian(ims[:, y:y + 60], axis=0)
    hole = (seen < 2).astype(np.uint8)
    out = np.nan_to_num(out).clip(0, 255).astype(np.uint8)
    small = cv2.resize(out, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); hs = cv2.dilate(cv2.resize(hole, small.shape[1::-1], interpolation=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8))
    fill = cv2.resize(cv2.GaussianBlur(cv2.inpaint(small, hs, 9, cv2.INPAINT_TELEA), (0, 0), 6), out.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(cv2.dilate(hole, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 8)[..., None]
    cv2.imwrite(f'{W}/plate.jpg', (out * (1 - m) + fill * m).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
    print('plate: never-seen area %.1f%%' % (hole.mean() * 100))
