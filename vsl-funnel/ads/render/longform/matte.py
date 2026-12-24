"""Full-size reading and his cut-out for reels with their own folder (film_long.py keeps the first film's scenes and its skin rule, which only holds in that office)."""
import os, subprocess as sp
import cv2, numpy as np
cv2.setNumThreads(1); LF, SRC = os.environ['LF'], os.environ['SRC']; F = (lambda a, b: int(a) / int(b))(*os.environ.get('FPS', '24000/1001').split('/')); W, H = 3840, 2160; FL = 'accurate_rnd+full_chroma_int+full_chroma_inp'
class Matte:
    """RobustVideoMatting. RVMQ=r50 uses the larger model (finer hair, slower)"""
    def __init__(s):
        import onnxruntime as ort; o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1; p = os.environ['RVM']; big = os.environ.get('RVMQ') == 'r50'; p = p.replace('mnv3', 'r50') if big else p; s.s = ort.InferenceSession(p, o, providers=['CPUExecutionProvider']); s.dr = float(os.environ.get('RVMD', '.3')); s.reset()
    def reset(s): s.r = [np.zeros((1, 1, 1, 1), np.float32)] * 4; s.warm = 0
    def __call__(s, im):
        x = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
        for _ in range(1 if s.warm else 4): _, a, *s.r = s.s.run([], {'src': x, 'r1i': s.r[0], 'r2i': s.r[1], 'r3i': s.r[2], 'r4i': s.r[3], 'downsample_ratio': np.array([s.dr], np.float32)})
        s.warm = 1; return cv2.resize(np.clip((a[0, 0] - .04) / .92, 0, 1), (W, H), interpolation=cv2.INTER_LINEAR)
def reader(a, n): return sp.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0, a / F - .004):.4f}', '-threads', '2', '-i', SRC, '-frames:v', str(n), '-vf', f'scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags={FL},format=bgr24', '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=W * H * 3)
def clean_edge(im, ctx):
    """hair lets the bright room behind it shine through; when the room goes dark that light would stay as a pale rim. Take it out of the half-transparent edge pixels: what is left is only hair"""
    m, L = ctx['matte'], ctx['L']
    if L < .02: return im
    h, w = m.shape; s = 4; a = cv2.resize(m, (w // s, h // s), interpolation=cv2.INTER_AREA); i = cv2.resize(im, (w // s, h // s), interpolation=cv2.INTER_AREA).astype(np.float32); k = (a < .04).astype(np.float32); sg = w / s / 60; b = cv2.GaussianBlur(k, (0, 0), sg); B = cv2.GaussianBlur(i * k[..., None], (0, 0), sg) / (b[..., None] + 1e-4); wide = cv2.GaussianBlur(k, (0, 0), sg * 5); B2 = cv2.GaussianBlur(i * k[..., None], (0, 0), sg * 5) / (wide[..., None] + 1e-4); q = np.clip(b * 12, 0, 1)[..., None]; B = B * q + B2 * (1 - q)
    e = (m > .01) & (m < .995); y, x = np.nonzero(e)
    if not len(y): return im
    y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1; al = m[y0:y1, x0:x1, None]; I = im[y0:y1, x0:x1].astype(np.float32); Bf = cv2.resize(B, (w, h), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1]; lum = np.float32((.114, .587, .299)); li, lb = I @ lum, Bf @ lum; r = ((li - (1 - al[..., 0]) * lb) / np.maximum(al[..., 0], .12) / np.maximum(li, 1.)).clip(.12, 1.); F_ = I * r[..., None]; g = (np.float32(e[y0:y1, x0:x1]) * L)[..., None]; o = im.copy(); o[y0:y1, x0:x1] = (I + (F_ - I) * g + .5).clip(0, 255).astype(np.uint8); return o
_h = {}
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]      # the edge of the face in the 478 landmarks
def hair_gaps(im, m, f, amount=1., dark=1.):
    """at the edge of his hair the bright room shines through between the strands, and the cut-out calls it hair (pale rims and blue glints when the set goes dark). Split those pixels into hair and room, keep only the hair. The face itself (tracked outline) is never touched. im, m at any size (16:9), f = source frame, dark = how far the set has gone dark -> (im, m)"""
    if 'fp' not in _h: z = np.load(LF + '/face.npz') if os.path.exists(LF + '/face.npz') else None; _h['fp'] = None if z is None else z['p']
    if _h['fp'] is None: return im, m
    H_, W_ = m.shape; q = W_ / 3840; P = _h['fp'][min(f, len(_h['fp']) - 1)] * q
    if not np.isfinite(P).all(): return im, m
    ov = P[OVAL]; l, r, t0, b0 = ov[:, 0].min(), ov[:, 0].max(), ov[:, 1].min(), ov[:, 1].max(); hw = max(r - l, (b0 - t0) * .75)
    if hw < 8: return im, m
    X0, X1, Y0, Y1 = int(max(0, l - hw * .55)), int(min(W_, r + hw * .55)), int(max(0, t0 - hw * .7)), int(min(H_, P[13, 1] + hw * .1))
    if X1 - X0 < 16 or Y1 - Y0 < 16: return im, m
    I = im[Y0:Y1, X0:X1].astype(np.float32); a = m[Y0:Y1, X0:X1]; h, w = a.shape; k = max(1., 4 * q); sz = (max(8, round(w / k)), max(8, round(h / k))); u = hw / q / 4 / 260      # fields at the size of a 960 px picture; u = 1 for a face 260 px wide there
    i = cv2.resize(I, sz, interpolation=cv2.INTER_AREA); al = cv2.resize(a, sz, interpolation=cv2.INTER_AREA); G = lambda v, sg: cv2.GaussianBlur(v, (0, 0), max(.6, sg * u)); ly = i @ np.float32((.114, .587, .299))
    fc = np.zeros(sz[::-1], np.uint8); cv2.fillPoly(fc, [np.round((ov - (X0, Y0)) * (sz[0] / w, sz[1] / h) * 16).astype(np.int32)], 1, cv2.LINE_AA, 4); fc = np.clip(G(np.float32(fc), 3) * 2.4, 0, 1); y = (np.arange(sz[1]) * h / sz[1] + Y0)[:, None]; zone = (1 - fc) * np.clip((P[13, 1] - y) / (hw * .22), 0, 1).astype(np.float32)
    out = np.float32(al < .04); b1, b2 = G(out, 9), G(out, 40); B1, B2 = G(i * out[..., None], 9) / (b1[..., None] + 1e-4), G(i * out[..., None], 40) / (b2[..., None] + 1e-4); g = np.clip(b1 * 10, 0, 1)[..., None]; B = B1 * g + B2 * (1 - g)
    no = np.float32(al > .9) * (1 - fc); hr = no * (1 - np.clip((i[..., 2] - i[..., 0] - 34) / 16, 0, 1) * np.clip((ly - 80) / 30, 0, 1)); wd = hr * np.exp(-ly / 40); d1 = G(wd, 9); Hc = G(i * wd[..., None], 9) / (d1[..., None] + 1e-6); so = G(no, 9); hair = np.clip((G(hr, 9) / (so + 1e-3) - .3) / .3, 0, 1) * np.clip(so * 25, 0, 1)      # hair = solid, not face, not skin; its colour leans to its dark strands
    dist = cv2.distanceTransform(cv2.copyMakeBorder(np.uint8(al > .3), 1, 1, 1, 1, cv2.BORDER_REPLICATE), cv2.DIST_L2, 3)[1:-1, 1:-1] / max(u, .3); band = np.clip((34 - dist) / 14, 0, 1); D = B - Hc; n2 = (D * D).sum(2); far = np.clip((np.sqrt(n2) - 60) / 60, 0, 1); W1 = zone * hair * band * far * np.clip(1.4 - (B[..., 2] - B[..., 0]) / 50, 0, 1)
    sup = np.float32(al > .06); veil = np.clip(G(sup * zone * np.clip((150 - ly) / 40, 0, 1) * np.clip((i[..., 0] - i[..., 2] - 5) / 14, 0, 1), 1.6) / (G(sup, 1.6) + .05), 0, 1) * amount * dark      # glare of a bright window lies over dark hair as a blue haze: gone when the window is gone
    if veil.max() > .03: im = im.copy(); m = m.copy(); vv = cv2.resize(veil, (w, h), interpolation=cv2.INTER_LINEAR)[..., None] * .85; I += (I @ np.float32((.114, .587, .299))[:, None] * np.float32((.80, .78, .80)) - I) * vv; im[Y0:Y1, X0:X1] = I.clip(0, 255).astype(np.uint8)
    if W1.max() < .02: return im, m
    up = lambda v: cv2.resize(v, (w, h), interpolation=cv2.INTER_LINEAR); wf = up(W1); th = up(np.float32(.02 + .58 * np.clip((dist - 3) / 12, 0, 1))); rim = up(np.float32(np.clip((20 - dist) / 14, 0, 1))); on = np.nonzero(wf.ravel() > .02)[0]; at = lambda v: up(v).reshape(h * w, -1)[on]; D, Hc, wf, th, rim = at(D), at(Hc), wf.ravel()[on], th.ravel()[on], rim.ravel()[on]; P_ = I.reshape(-1, 3)[on]; n2 = (D * D).sum(1) + 1.; e = P_ - Hc; t = np.clip((e * D).sum(1) / n2, 0, 1); rs = np.sqrt(((e - t[:, None] * D) ** 2).sum(1) / n2)
    ns = amount * wf * (1 - np.clip((P_[:, 2] - P_[:, 0] - 22) / 24, 0, 1)); t *= ns * np.clip((t - th) / .35, 0, 1) * np.clip(1.6 - rs * 2.5, 0, 1); z_ = np.zeros(h * w, np.float32); z_[on] = t; z_ = cv2.medianBlur(z_.reshape(h, w), 5 if q > .4 else 3); t = cv2.GaussianBlur(z_, (0, 0), max(.5, 2.2 * q)).ravel()[on];  im = im.copy(); m = m.copy(); P2 = P_ - t[:, None] * D; I.reshape(-1, 3)[on] = P2 + (Hc - P2) * (.62 * dark * ns * rim * np.clip((P2.mean(1) - Hc.mean(1) - 8) / 40, 0, 1))[:, None]; im[Y0:Y1, X0:X1] = I.clip(0, 255).astype(np.uint8); a = a.copy(); a.reshape(-1)[on] *= 1 - t; m[Y0:Y1, X0:X1] = a; return im, m      # (how much is room is decided for a small patch, not for a pixel: grain would punch single holes; a soft shine deeper in his hair is light on him and stays; at the very rim it is calmed, because the window that made it has gone dark)
def only_him(m, f):
    """keep the shape that carries his face, and shapes at his hands; anybody else in the picture goes (m = cut-out at any size, f = source frame)"""
    if 'h' not in _h: _h['h'] = np.load(LF + '/head.npz')['h']; p = [LF + f'/hands_{i}.npz' for i in range(4)]; _h['p'] = np.concatenate([np.load(q)['p'] for q in p]) if all(map(os.path.exists, p)) else None
    w, h = 480, 270; s = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA); n, lb, st, _ = cv2.connectedComponentsWithStats(np.uint8(s > .25), connectivity=8)
    if n <= 2: return m
    x, top, l, r = _h['h'][min(f, len(_h['h']) - 1)] / 8; keep = np.zeros(n, bool); y0 = int(np.clip(top + (r - l) * .3, 0, h - 1)); y1 = int(np.clip(top + (r - l) * 1.4, y0 + 1, h)); box = lb[y0:y1, int(np.clip(l + (r - l) * .2, 0, w - 1)):int(np.clip(r - (r - l) * .2, 1, w))]; c = np.bincount(box.ravel(), minlength=n); c[0] = 0
    if c.max() < 30: return m
    keep[int(c.argmax())] = True
    if _h['p'] is not None:
        for hand in _h['p'][min(f, len(_h['p']) - 1)]:
            q = hand[np.isfinite(hand[:, 0])] / 8
            for a, b in q: 0 <= a < w and 0 <= b < h and keep.__setitem__(lb[int(b), int(a)], True)
    keep[0] = False
    for k in range(1, n):                                                    # an arm that enters from the lower edge is his
        if not keep[k] and st[k, 1] + st[k, 3] >= h - 2 and st[k, 4] > 900 and abs(st[k, 0] + st[k, 2] / 2 - x) < (r - l) * 1.6: keep[k] = True
    bad = np.isin(lb, np.nonzero(~keep)[0][1:] if not keep[0] else [])
    if not bad.any(): return m
    k = cv2.GaussianBlur(cv2.dilate(np.uint8(bad), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.); near = cv2.dilate(np.uint8(keep[lb]), np.ones((3, 3), np.uint8)) > 0; k[near] = 0; return m * (1 - cv2.resize(k, m.shape[::-1], interpolation=cv2.INTER_LINEAR)).clip(0, 1)
