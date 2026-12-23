"""The real office as a 3D set. The empty room (plate.py) is cut into its flat pieces; each piece knows its plane, so it can be seen from a moved camera, lit by the drawings, or taken away.
Room.view(frame, state) -> (picture 960x540 BGR, depth, normal index).  state: yaw, pitch, dolly (units toward the room), peel 0..1 (the set comes apart, far pieces first), outline 0..1 (pen lines round the pieces)"""
import os, math, numpy as np, cv2
import stage; ST = stage.ST if stage.KIND == 'plate' else None
LF = os.environ.get('LF', '.'); EXT = 2000 if os.environ.get('VERT') == '1' else 0; CW, CH, OX, OY = (ST['cw'], ST['ch'] + EXT, ST['ox'], ST['oy'] + EXT) if ST else (4640, 2640 + EXT, 240, 200 + EXT); Q = CW / 1740;     # EXT: how far the ceiling and pillar are continued upward for tall frames
w, h = 960, 540; FOC = float(stage.ST.get('foc', 2800.)) if stage.ST else 2800.
# name, outline on the 1740-wide plate, (x, y, distance) x3 fixes the plane, how it leaves: move (right, down, away) and turn (yaw, pitch), order 0 first .. 1 last
L_ = [
 ('windows_l', [(-260, 497), (800, 514), (800, 716), (-260, 698)], ((0, 500, 40), (640, 512, 36), (0, 700, 40)), (-30, 0, 60), (.5, 0), .02),
 ('reception', [(560, 420), (1230, 470), (1230, 840), (560, 840)], ((745, 440, 38), (1085, 500, 36), (745, 700, 38)), (0, 6, 80), (0, 0), .06),
 ('windows_r', [(1070, 470), (1250, 415), (2000, 325), (2000, 880), (1560, 860), (1070, 720)], ((1080, 480, 38), (1740, 400, 21), (1740, 840, 21)), (46, 0, 26), (-.9, 0), .12),
 ('ceiling_l', [(-260, -200), (800, -200), (800, 530), (-260, 530)], ((0, 0, 17), (640, 0, 18), (0, 515, 40)), (-6, -34, 8), (0, -.7), .22),
 ('ceiling_r', [(600, -200), (2000, -200), (2000, 440), (1250, 430), (1080, 480), (600, 480)], ((745, 0, 18), (1740, 0, 17), (900, 470, 38)), (8, -36, 8), (0, -.8), .28),
 ('floor', [(300, 1200), (420, 800), (1560, 822), (2000, 850), (2000, 1200)], ((1265, 840, 27), (1740, 840, 25), (1300, 985, 17)), (4, 22, 4), (0, .6), .40),
 ('post', [(1032, 262), (1060, 262), (1078, 700), (1046, 700)], ((1032, 262, 23), (1060, 262, 23), (1046, 700, 23)), (3, -40, 0), (0, 0), .48),
 ('desks', [(1185, 660), (1560, 690), (1625, 850), (1545, 965), (1262, 965), (1248, 745)], ((1190, 665, 24), (1560, 700, 23), (1265, 960, 22)), (34, 16, 0), (-.5, 0), .55),
 ('cabinet', [(1000, 682), (1268, 742), (1264, 945), (1128, 960), (1000, 960)], ((1055, 685, 22), (1265, 745, 21), (1130, 945, 21)), (26, 22, 0), (-.5, 0), .62),
 ('low_wall', [(-260, 662), (592, 704), (592, 1000), (300, 1200), (-260, 1200)], ((0, 675, 21), (585, 705, 22), (0, 985, 18)), (-34, 20, 0), (.6, 0), .70),
 ('pillar', [(660, -200), (750, -200), (747, 600), (736, 1200), (619, 1200), (631, 600)], ((655, 0, 19), (750, 0, 19), (640, 985, 19)), (-24, 0, 0), (.9, 0), .82)]
if ST: L_ = stage.planes(EXT / Q, Q)
elif EXT:                                                                          # every y moves down with the longer plate; ceiling and pillar grow up to its top
    e_ = EXT / Q; L_ = [(n, [(x, y + e_ if y > -200 else -400) for x, y in P], tuple((x, y + e_, z) for x, y, z in A), mv, tn, o) for n, P, A, mv, tn, o in L_]
KI = np.array([[1 / FOC, 0, -(480 * 4 + OX) / FOC], [0, 1 / FOC, -(270 * 4 + OY) / FOC], [0, 0, 1]]); KC = np.linalg.inv(KI)
ez = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(min(1., max(0., x)))
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
class Room:
    def __init__(s):
        s.k = (1740 if EXT else 1160) / CW; C = f"{LF}/room/set{'_tall' if EXT else ''}"; tag = str(int(os.path.getmtime(__file__))) + str(int(os.path.getmtime(LF + '/room/plate.png'))) + (str(int(os.path.getmtime(stage._p))) if ST else '')     # built once, then shared by every process
        if not (os.path.exists(C + '/tag') and open(C + '/tag').read() == tag): s.build(C, tag)
        import pickle; s.L = pickle.load(open(C + '/meta.pkl', 'rb'))
        for i, l in enumerate(s.L): l['tex'] = np.load(f'{C}/{i}.npy', mmap_mode='r')
        k = s.k; s.track(k)
    def build(s, C, tag):
        p = cv2.imread(LF + '/room/plate.png'); hole = cv2.imread(LF + '/room/hole.png', 0); TW = 1740 if EXT else 1160; s.k = k = TW / CW; TH = round(CH * k)
        if ST and EXT: hole = cv2.resize(hole, (p.shape[1], p.shape[0])); p, hole = stage.ceiling(p, hole, EXT)
        elif EXT:                                                                  # the unseen ceiling: its own beams, mirrored back and forth
            hole = cv2.resize(hole, (p.shape[1], p.shape[0])); E1 = EXT + 170; j = 170 + np.abs((np.arange(-E1, 0) + 950) % 1900 - 950); fade = np.float32(1 - .75 * np.linspace(1, 0, E1) ** 1.3)[:, None, None]; p = np.concatenate([(p[j] * fade).astype(np.uint8), p[170:]]); hole = np.concatenate([hole[j], hole[170:]])     # (the top 170 rows of the plate are streaky)
        p = cv2.resize(p, (TW, TH), interpolation=cv2.INTER_AREA); PD = 180; BW, BH = TW + 360, TH + 360; p = cv2.copyMakeBorder(p, PD, PD, PD, PD, cv2.BORDER_CONSTANT); s.PD = PD; hole = cv2.dilate(cv2.resize(hole, (TW, TH), interpolation=cv2.INTER_LINEAR), np.ones((5, 5), np.uint8)) > 8; hole = cv2.copyMakeBorder(np.uint8(hole), 180, 180, 180, 180, cv2.BORDER_CONSTANT, value=1) > 0; s.L = []; M = []
        for n, poly, anc, mv, tn, o in L_: m = np.zeros((BH, BW), np.uint8); cv2.fillPoly(m, [np.int32((np.array(poly, float) * TW / 1740 + 180) * 16)], 255, cv2.LINE_AA, 4); M.append(m)
        for i, (n, poly, anc, mv, tn, o) in enumerate(L_):
            front = np.max(M[i + 1:] + [M[0] * 0], 0) > 100; bad = np.uint8((hole | cv2.dilate(np.uint8(front), np.ones((5, 5), np.uint8)).astype(bool)) & (cv2.dilate(M[i], np.ones((9, 9), np.uint8)) > 0)); own = np.uint8((M[i] > 100) & (bad == 0)); f = p.astype(np.float32); W = own.astype(np.float32); T, a = f * W[..., None], W; acc = np.where(own[..., None] > 0, f, 0)
            fill = np.zeros_like(f); fw = np.zeros_like(W)                       # hidden parts: spread what is known of this very piece, coarse to fine
            for sg in (3, 9, 30, 90, 240):
                d = max(1, sg // 3); z = lambda x: cv2.resize(x, (BW // d, BH // d), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(z(W), (0, 0), 3), (BW, BH)); c = cv2.resize(cv2.GaussianBlur(z(T), (0, 0), 3), (BW, BH)) / (b[..., None] + 1e-6); q = (fw < .5) & (b > .01); fill[q] = c[q]; fw[q] = 1
            tex = np.where(own[..., None] > 0, f, fill).clip(0, 255).astype(np.uint8); al = cv2.GaussianBlur(M[i], (0, 0), .8)
            A = np.array([[*(KI @ (x * Q, y * Q, 1))[:2], 1] for x, y, z in anc]); nv = np.linalg.solve(A, [1 / z for *_, z in anc]); c = np.mean([np.linalg.solve(np.eye(3), (KI @ (x * Q, y * Q, 1)) * (1 / (nv @ (KI @ (x * Q, y * Q, 1))))) for x, y in poly], 0)
            s.L.append(dict(name=n, tex=np.dstack([tex, al]), n=nv, c=c, mv=np.array(mv, float), tn=tn, o=o, poly=np.array(poly, float) * Q))
        import pickle, shutil, tempfile; os.makedirs(LF + '/room', exist_ok=True); T_ = tempfile.mkdtemp(dir=LF + '/room')
        for i, l in enumerate(s.L): np.save(f'{T_}/{i}.npy', l.pop('tex'))
        pickle.dump(s.L, open(T_ + '/meta.pkl', 'wb')); open(T_ + '/tag', 'w').write(tag); shutil.rmtree(C, ignore_errors=True); os.rename(T_, C)
    def track(s, k):
        s.S = np.diag([1 / k, 1 / k, 1.]) @ np.array([[1, 0, -180.], [0, 1, -180.], [0, 0, 1]])
        if ST: q = np.load(LF + '/room/track.npz'); s.f, s.M, s.cut = q['f'], q['M'].copy(), q['cut']; return
        d = [np.load(f'{LF}/room/{n}_{i}.npz') for n in ('tr', 'trx') for i in range(4)]; s.f = np.concatenate([x['f'] for x in d]); s.M = np.concatenate([x['M'].reshape(-1, 2, 3) for x in d]); o = np.unique(s.f, return_index=True)[1]; s.f, s.M = s.f[o], s.M[o]
        if os.path.exists(LF + '/room/track.npz'): q = np.load(LF + '/room/track.npz'); s.f, s.M = q['f'], q['M'].copy()
    def pose(s, f):
        """plate pixels -> 960x540 pixels of frame f (the edit jumps between two framings, so never blend across a jump)"""
        if ST: return np.linalg.inv(np.vstack([s.M[int(np.clip(f, 0, len(s.M) - 1))], [0, 0, 1]])) @ np.array([[.25, 0, -OX / 4], [0, .25, -OY / 4], [0, 0, 1]])      # every frame has its own
        j = int(np.clip(np.searchsorted(s.f, f, 'right') - 1, 0, len(s.f) - 2)); a, b = s.M[j], s.M[j + 1]; u = (f - s.f[j]) / (s.f[j + 1] - s.f[j]); jump = abs(np.hypot(a[0, 0], a[1, 0]) - np.hypot(b[0, 0], b[1, 0])) > .02 or np.abs(a[:, 2] - b[:, 2]).max() > 4; X = (a if u < .5 else b) if jump else a * (1 - u) + b * u; P = np.vstack([X, [0, 0, 1]]) @ np.eye(3); return np.linalg.inv(P) @ np.array([[.25, 0, -OX / 4], [0, .25, -OY / 4], [0, 0, 1]])
    def view(s, f, yaw=0., pitch=0., dolly=0., peel=0., side=0., order=1, size=(w, h), buf=True, V=None):
        F2 = np.diag([size[0] / w, size[1] / h, 1.]) @ s.pose(f) if V is None else np.diag([size[0] / 2160, size[1] / 3840, 1.]) @ V @ np.diag([4., 4., 1.]) @ s.pose(f); R = Ry(yaw) @ Rx(-pitch); piv = np.array((0, .4, 17.)); C = piv - R.T @ piv + np.array((0, 0, 0.)); out = np.zeros((size[1], size[0], 3), np.uint8); cov = np.zeros((size[1], size[0]), np.float32); D = np.full((size[1], size[0]), 200., np.float32); N = np.zeros((size[1], size[0], 3), np.float32); lines = []
        cam = np.array((side, 0, dolly)); t0 = piv - R @ piv - cam
        for l in s.L:
            u = ez((peel * 1.45 - l['o'] * .95) / .5); G = np.eye(3); g = np.zeros(3); al = 1.
            if u > 0: G = Ry(l['tn'][0] * u) @ Rx(l['tn'][1] * u); g = l['c'] - G @ l['c'] + l['mv'] * u ** 1.4; al = 1 - ez((u - .55) / .45)
            if al <= .01: continue
            A = R @ G + np.outer(R @ g + t0, l['n']); H = F2 @ KC @ A @ KI; n2 = np.linalg.solve(A.T, l['n']); im = cv2.warpPerspective(l['tex'], H @ s.S, size, flags=cv2.INTER_LINEAR); m = im[..., 3].astype(np.float32) * (al / 255); mm = m[..., None]; out = cv2.blendLinear(im[..., :3].copy(), out, m, 1 - m)
            if buf:
                iv = KI @ np.linalg.inv(F2); xx, yy = np.meshgrid(np.arange(size[0], dtype=np.float32), np.arange(size[1], dtype=np.float32)) if not hasattr(s, '_g') or s._g[0].shape != (size[1], size[0]) else s._g; s._g = (xx, yy); q = n2 @ iv; z = 1 / np.maximum(q[0] * xx + q[1] * yy + q[2], 1e-3); k = m > .5; D[k] = z[k]; nn = n2 / np.linalg.norm(n2); N[k] = -nn
            if u > .001: q = (F2 @ KC @ A @ KI) @ np.vstack([l['poly'].T, np.ones(len(l['poly']))]); lines.append((l['name'], (q[:2] / q[2]).T, al, u))
        return out, D, N, lines
