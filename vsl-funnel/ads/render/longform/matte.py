"""Full-size reading and his cut-out for reels with their own folder (film_long.py keeps the first film's scenes and its skin rule, which only holds in that office)."""
import os, subprocess as sp
import cv2, numpy as np
cv2.setNumThreads(1); LF, SRC = os.environ['LF'], os.environ['SRC']; F = 24000 / 1001; W, H = 3840, 2160; FL = 'accurate_rnd+full_chroma_int+full_chroma_inp'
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
def hair_gaps(im, m, f, amount=1.):
    """at the edge of his hair the bright room shines through between the strands, and the cut-out calls it hair (blue glints when the set goes dark). Split those pixels into hair and room, keep only the hair. im, m at any size (16:9), f = source frame -> (im, m)"""
    if 'h' not in _h: only_him(m, f)
    H_, W_ = m.shape; q = W_ / 3840; x, top, l, r = _h['h'][min(f, len(_h['h']) - 1)] * q; hw = r - l
    if hw < 8: return im, m
    X0, X1, Y0, Y1 = int(max(0, l - hw * .3)), int(min(W_, r + hw * .3)), int(max(0, top - hw * .15)), int(min(H_, top + hw * 1.05))
    if X1 - X0 < 16 or Y1 - Y0 < 16: return im, m
    I = im[Y0:Y1, X0:X1].astype(np.float32); a = m[Y0:Y1, X0:X1]; h, w = a.shape; k = max(1., 4 * q); sz = (max(8, round(w / k)), max(8, round(h / k))); u = hw / q / 4 / 300      # fields at the size of a 960 px picture; u = 1 for a head 300 px wide there
    i = cv2.resize(I, sz, interpolation=cv2.INTER_AREA); al = cv2.resize(a, sz, interpolation=cv2.INTER_AREA); G = lambda v, sg: cv2.GaussianBlur(v, (0, 0), max(.6, sg * u)); lum = np.float32((.114, .587, .299))
    out = np.float32(al < .04); b1, b2 = G(out, 9), G(out, 40); B1, B2 = G(i * out[..., None], 9) / (b1[..., None] + 1e-4), G(i * out[..., None], 40) / (b2[..., None] + 1e-4); g = np.clip(b1 * 10, 0, 1)[..., None]; B = B1 * g + B2 * (1 - g)
    dk = np.float32((al > .9) & (i @ lum < 58)); d1 = G(dk, 9); Hc = G(i * dk[..., None], 9) / (d1[..., None] + 1e-4); so = G(np.float32(al > .9), 9); hair = np.clip((d1 / (so + 1e-3) - .3) / .3, 0, 1) * np.clip(so * 25, 0, 1)
    dist = cv2.distanceTransform(cv2.copyMakeBorder(np.uint8(al > .3), 1, 1, 1, 1, cv2.BORDER_REPLICATE), cv2.DIST_L2, 3)[1:-1, 1:-1] / max(u, .3); band = np.clip((34 - dist) / 14, 0, 1); D = B - Hc; n2 = (D * D).sum(2); far = np.clip((np.sqrt(n2) - 60) / 60, 0, 1); W1 = hair * band * far * np.clip(1.4 - (B[..., 2] - B[..., 0]) / 50, 0, 1)
    if W1.max() < .02: return im, m
    up = lambda v: cv2.resize(v, (w, h), interpolation=cv2.INTER_LINEAR); wf = up(W1); on = np.nonzero(wf.ravel() > .02)[0]; at = lambda v: up(v).reshape(h * w, -1)[on]; D, Hc, wf = at(D), at(Hc), wf.ravel()[on]; P = I.reshape(-1, 3)[on]; n2 = (D * D).sum(1) + 1.; e = P - Hc; t = np.clip((e * D).sum(1) / n2, 0, 1); rs = np.sqrt(((e - t[:, None] * D) ** 2).sum(1) / n2)
    t *= amount * wf * np.clip((t - .02) / .5, 0, 1) * (1 - np.clip((P[:, 2] - P[:, 0] - 14) / 22, 0, 1)) * np.clip(1.6 - rs * 2.5, 0, 1); im = im.copy(); m = m.copy(); I.reshape(-1, 3)[on] = P - t[:, None] * D; im[Y0:Y1, X0:X1] = I.clip(0, 255).astype(np.uint8); a = a.copy(); a.reshape(-1)[on] *= 1 - t; m[Y0:Y1, X0:X1] = a; return im, m      # (a soft shine on his hair is light on him and stays: only what is mostly room goes)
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
