"""Any room as the set. room.py keeps the first office; this gives every other shoot the same interface (view, pose, L, S, k), so all drawing, light, shadow and paper tools work on it unchanged. Switched on by $LF/stage.json:
  {"kind": "plate", "cw": , "ch": , "ox": , "oy": , "foc": , "planes": [...]}      a camera on a stand: the empty room rebuilt from the footage (reels_motion/platebuild.py)
  {"kind": "live", "foc": , "planes": {run: [...]}}                                 a camera in the hand: the picture itself is the room, planes are real walls and ground in the solved scene (reels_motion/solve.py, world.py)
planes (plate): [name, [[x, y], ...] outline, [[x, y, distance] x3], [right, down, away], [yaw, pitch], order 0..1] in pixels of the 1740-wide plate, the same as room.L_. Leave them out and the whole wall is one flat piece 24 units away."""
import json, os, numpy as np, cv2
LF = os.environ.get('LF', '.'); _p = LF + '/stage.json'; ST = json.load(open(_p)) if os.path.exists(_p) else None
KIND = ST['kind'] if ST else None
def planes(e_, Q):
    """in the form room.py wants them, moved down by the added ceiling"""
    cw, ch = ST['cw'] / Q, ST['ch'] / Q; P = ST.get('planes') or [['wall', [[-260, -200], [cw + 260, -200], [cw + 260, ch + 260], [-260, ch + 260]], [[0, 0, 24], [cw, 0, 24], [0, ch, 24]], [0, 0, 30], [0, 0], .5]]
    return [(n, [(x, y + e_ if y > -200 else -400) for x, y in q], tuple((x, y + e_, z) for x, y, z in a), tuple(mv), tuple(tn), o) for n, q, a, mv, tn, o in P]
def ceiling(p, hole, ext):
    """above the real picture: its own top colours, wider and softer the higher they are, sinking into the dark (no invented beams)"""
    h, w = p.shape[:2]; j0 = int(ST.get('top', 40)); s = cv2.resize(p[j0:j0 + 90].astype(np.float32).mean(0)[None], (w // 8, 1), interpolation=cv2.INTER_AREA); n = 60; rows = []
    for i in range(n): u = (i + .5) / n; sg = 2 + 46 * (1 - u); q = cv2.GaussianBlur(np.pad(s, ((0, 0), (120, 120), (0, 0)), 'edge'), (0, 0), sg)[:, 120:-120]; rows.append(q * (.10 + .90 * u ** 1.5))
    up = cv2.resize(np.concatenate(rows), (w, ext + j0), interpolation=cv2.INTER_CUBIC); g = np.random.default_rng(5).normal(0, 1.1, (ext + j0, w, 1)); return np.concatenate([(up + g).clip(0, 255).astype(np.uint8), p[j0:]]), np.concatenate([np.zeros((ext + j0, w), np.uint8), hole[j0:]])
class Live:
    """handheld: the running picture is the room. The set never moves apart from him, so there is no second parallax; planes come from the solved scene"""
    k = .25; S = np.eye(3); w, h = 960, 540; m = None
    def __init__(s): s.L = []; s._w = None; s.foc = float(ST.get('foc', 2240.)); s._t = {}
    def live(s, im, m, T): s.im, s.m, s.T = im, m, T
    def pose(s, f): import room; return np.array([[.25, 0, -room.OX / 4], [0, .25, -room.OY / 4], [0, 0, 1]])
    def world(s):
        if s._w is None:
            try: import world; s._w = world.get()
            except Exception: s._w = False
        return s._w
    def over_him(s, row, A, n, e, W):
        """the room above the picture grows out of its top rows. Where his hair touches the top edge the room from the left and the right closes behind him, or a dark column would stand on his head -> close to the picture, higher up"""
        G = lambda v, sg: cv2.GaussianBlur(v, (0, 0), W * sg); wt = np.ones((1, W), np.float32)
        if s.m is not None and s.m.shape[:2] == s.im.shape[:2]: B = np.float32(A[:2]); B[1, 2] -= n; c = cv2.warpAffine(s.m, B, (W, e * 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32).max(0)[None]; wt = 1 - np.clip(cv2.dilate(c, np.ones((1, max(3, W // 45) | 1), np.uint8)) * 2.5, 0, 1); wt = np.maximum(wt, 1e-4)
        if wt.mean() < .06: return G(row, .02), G(row, .16)
        near, far = G(wt, .02), G(wt, .16); b = G(row * wt[..., None], .16) / far[..., None]; k = np.clip(near * 3 - .15, 0, 1)[..., None]; return G(row * wt[..., None], .02) / near[..., None] * k + b * (1 - k), b
    def view(s, f, yaw=0., pitch=0., dolly=0., peel=0., side=0., order=1, size=(960, 540), buf=True, V=None):
        im = s.im; ih, iw = im.shape[:2]; q = 3840 / iw; A = np.diag([size[0] / 2160, size[1] / 3840, 1.]) @ V @ np.diag([q, q, 1.]); z = A[0, 0]; A0 = A
        if z < .5: r = max(1, int(1 / z / 1.4)); im = cv2.resize(im, (iw // r, ih // r), interpolation=cv2.INTER_AREA); A = A @ np.diag([iw / (iw // r), ih / (ih // r), 1.])
        o = cv2.warpAffine(im, np.float32(A[:2]), size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); y0 = A[1, 2]
        if y0 > 1:                                                          # above the picture: its top rows, softer and darker with height
            n = int(min(size[1], np.ceil(y0) + 2)); e = max(4, size[1] // 90); row = o[min(size[1] - 1, n):min(size[1], n + e)].astype(np.float32).mean(0)[None]; W = size[0]; a, b = s.over_him(row, A0, n, e, W); u = (np.arange(n, dtype=np.float32) / max(1., y0))[:, None, None].clip(0, 1); up = (a * u ** 3 + b * (1 - u ** 3)) * (.08 + .92 * u ** 2.2); t = np.clip((np.arange(n + e * 2) - (y0 - e * .2)) / (e * 1.6), 0, 1)[:, None, None].astype(np.float32); up = np.concatenate([up, np.repeat(up[-1:], e * 2, 0)])[:min(size[1], n + e * 2)]; t = t[:len(up)]; o[:len(up)] = (up * (1 - t) + o[:len(up)] * t).clip(0, 255).astype(np.uint8)
        D = np.full((size[1], size[0]), 26., np.float32); N = np.zeros((size[1], size[0], 3), np.float32); N[..., 2] = -1; s.L = []; w_ = s.world()
        if w_: s.L = w_.planes(f); w_.depth(D, N, f, V, size) if buf else None
        return o, D, N, []
def make():
    if KIND == 'live': return Live()
    import room; return room.Room()
