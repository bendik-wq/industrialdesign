"""The Pilates studio as a set for r_impossible.py. Run once after platebuild.py (track, plate):   . $LFX/env.sh impossible; python3 longform/sims/impossible_studio.py [CHECK.jpg]
1. the stairs behind his head: no frame ever showed them, so every step is carried across from its visible half ($LF/room/plate.png, the untouched one stays as plate_0.png)
2. true planes ($LF/stage.json): the camera from three vanishing points read off the plate, the floor and walls as a box, two machines in front as flats. Depths are squeezed with 1/z' = A/z + B: planes stay flat and the lamps still reach the walls"""
import json, os, shutil, sys
import cv2, numpy as np
LF = os.environ['LF']; R = LF + '/room/'
for n in ('plate', 'hole'):
    if not os.path.exists(f'{R}{n}_0.png'): shutil.copy(f'{R}{n}.png', f'{R}{n}_0.png')
# ---------------------------------------------------------------- the stairs (coordinates of the 1740 wide plate)
p = cv2.imread(R + 'plate_0.png').astype(np.float32); h, w = p.shape[:2]; Q = w / 1740; hole = cv2.resize(cv2.imread(R + 'hole_0.png', 0), (w, h), interpolation=cv2.INTER_NEAREST); m = cv2.dilate((hole > 0).astype(np.uint8), np.ones((41, 41), np.uint8)); y0, y1, x0, x1 = (int(v * Q) for v in (150, 418, 690, 1010)); o = p.copy()
for y in range(y0, y1):
    r = np.nonzero(m[y, x0:x1])[0]
    if len(r) > 3: a, b = x0 + r[0], x0 + r[-1]; k = np.arange(b - a + 1)[:, None]; t = np.clip(k / 14., 0, 1); o[y, a:b + 1] = p[y, a:b + 1] * (1 - t) + p[max(0, y - 1):y + 2, b + 6:b + 34].mean((0, 1)) * t * (.93 + .07 * k / max(1, b - a))
j = np.arange(h, dtype=np.float32); ramp = np.clip((j - y0) / 40, 0, 1) * np.clip((y1 - j) / 110, 0, 1); k = np.zeros((h, w), np.float32); k[y0:y1, x0:x1] = m[y0:y1, x0:x1]; k = cv2.GaussianBlur(k * ramp[:, None], (0, 0), 5)[..., None]; o = cv2.GaussianBlur(o, (0, 0), 1.) + np.random.default_rng(1).normal(0, 2., (h, w, 1)).astype(np.float32)
q = (p * (1 - k) + o * k).clip(0, 255).astype(np.uint8); cv2.imwrite(R + 'plate.png', q); hole[k[..., 0] > .5] = 0; cv2.imwrite(R + 'hole.png', hole)
# ---------------------------------------------------------------- the box
P = LF + '/stage.json'; st = json.load(open(P)); f = 2600.; c = np.array(((1920 + st['ox']) / Q, (1080 + st['oy']) / Q)); unit = lambda v: v / np.linalg.norm(v); ray = lambda x, y: np.array(((x - c[0]) * Q / f, (y - c[1]) * Q / f, 1.))
away = unit(ray(1027, 242)); down = unit(ray(935, 4949)); down = unit(down - away * (down @ away)); right = np.cross(down, away); H = 17.6; foot = lambda x, y: ray(x, y) * H / (ray(x, y) @ down); left_, back_, right_ = foot(100, 690) @ right, foot(800, 390) @ away, 49.5; A, B = np.linalg.solve([[1 / 28, 1], [1 / 121, 1]], [1 / 20, 1 / 40])
at = lambda n, d, *pts: [[x, y, round(float(1 / (A * (ray(x, y) @ n) / d + B)), 3)] for x, y in pts]
st.update(foc=f, lift=2.5, top=150, planes=[
    ['back', [[690, -200], [1482, -200], [1482, 399], [690, 394]], at(away, back_, (700, 0), (1470, 0), (700, 390)), [0, -6, 40], [0, 0], .05],
    ['left', [[-260, -200], [705, -200], [705, 392], [700, 400], [100, 692], [-260, 866]], at(-right, -left_, (0, 0), (690, 0), (0, 700)), [-40, 0, 20], [.8, 0], .2],
    ['right', [[1472, -200], [2000, -200], [2000, 581], [1700, 477], [1472, 398]], at(right, right_, (1480, 0), (1740, 0), (1480, 390)), [40, 0, 20], [-.8, 0], .3],
    ['floor', [[700, 390], [1474, 396], [2000, 579], [2000, 1200], [-260, 1200], [-260, 868], [100, 690]], at(down, H, (700, 420), (1400, 420), (800, 900)), [0, 24, 4], [0, .6], .5],
    ['bed_r', [[1165, 505], [1190, 450], [1290, 490], [1330, 600], [1740, 700], [2000, 740], [2000, 1200], [1270, 928], [1165, 800]], [[1200, 500, 20.5], [1700, 500, 19.5], [1300, 880, 17.5]], [30, 14, 0], [-.5, 0], .7],
    ['bed_l', [[-260, 712], [60, 712], [420, 740], [470, 640], [590, 610], [640, 700], [600, 928], [-260, 1200]], [[0, 720, 18.5], [560, 720, 19.5], [300, 880, 17.5]], [-30, 14, 0], [.5, 0], .8]])
json.dump(st, open(P, 'w'), indent=1); print('camera looks down', round(float(np.degrees(np.arcsin(down[2]))), 1), 'degrees; walls at', round(float(left_), 1), right_, 'back wall', round(float(back_), 1))
if len(sys.argv) > 1: z = lambda v: cv2.resize(v[int(120 * Q):int(560 * Q), int(600 * Q):int(1120 * Q)], None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA); cv2.imwrite(sys.argv[1], np.hstack([z(p.astype(np.uint8)), z(q)]))
