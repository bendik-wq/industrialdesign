"""BARE ROOM: the picture as it was filmed, standing in the upright frame at exactly the place and size he has in the built study, so that a set can go out round him and nothing of him moves.
    raw(im, fx, s, px, foot, vp)   im = 4K picture BGR; (fx, 2160) of it lands on (px, foot), s = layout pixels a source pixel (the same numbers go into study.stage); vp = vanishing point of the ceiling in source pixels. -> 1080 x 1920 uint8
Above the filmed picture its ceiling goes on: lines that run away meet in vp, so a farther strip of the same ceiling, pulled nearer along these lines, continues the nearer one without a kink. Nothing is painted. Needs a flat ceiling at the upper edge; a wall or a window there gets a soft smear (take the frame so that he or dark covers it).
hole(P, W, alpha, him)      P = built picture, W = raw, alpha = how solid the set is at each pixel, him = his matte: the filmed room shows wherever the set has gone, never on him
Shift between the two worlds must be 0: OFF was measured on his face with phase correlation (study.put counts from pixel centres)."""
import cv2, numpy as np
OFF = (-.23, -.79)
def raw(im, fx, s, px, foot=1920., vp=(1230, 1330), size=(1080, 1920), over=90):
    W, H = size; M = np.float32([[s, 0, px - fx * s + OFF[0]], [0, s, foot - 2160 * s + OFF[1]]]); I = cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), max(.01, .43 / s)) if s < .9 else im, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); y0 = int(np.ceil(foot - 2160 * s))
    if y0 <= 0: return I
    vx, vy = vp[0] * s + px - fx * s, vp[1] * s + y0; yy, xx = np.mgrid[0:y0 + over, 0:W].astype(np.float32); r = 1 / (1 / (vy - yy) + 1 / (vy - y0 - 4) - 1 / vy); k = r / (vy - yy); C = cv2.remap(I, (vx + (xx - vx) * k).astype(np.float32), (vy - r).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w = np.clip((y0 + over - yy) / (over - 4), 0, 1)[..., None]; b = slice(y0 + 4, y0 + over); g = (I[b].astype(np.float32).mean(0) + 1) / (C[b].astype(np.float32).mean(0) + 1); g = cv2.GaussianBlur(g[None], (0, 0), 40)[0]; t = np.clip((y0 - yy) / y0, 0, 1)[..., None]; o = I.astype(np.float32); o[:y0 + over] = np.clip(C * (g * (1 - t) + t), 0, 255) * w + o[:y0 + over] * (1 - w); return o.astype(np.uint8)
def hole(P, W, alpha, him): a = np.clip(1 - alpha, 0, 1) * (1 - him); a = a[..., None] if a.ndim == 2 else a; return P * (1 - a) + W * a
