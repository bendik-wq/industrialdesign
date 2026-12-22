"""Marker ink that writes itself. Turns lettering and doodles into two textures: colour (what it looks like finished) and order (when each
pixel is drawn, 0..1 along the pen's path). The engine reveals it by order, so words are truly written stroke by stroke, not wiped.
    python3 ink.py OUTDIR            builds every item in ITEMS below
Coordinates are 1080p pixels, rendered at 3x so edges stay razor sharp even when the camera pushes in."""
import json, math, os, random, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, label
from skimage.morphology import skeletonize
S = 3; HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + '/../../remotion/public/fonts/CaveatBrush-Regular.ttf'
WH, RED, GRN, BLU = (252, 252, 248), (255, 74, 62), (70, 226, 128), (64, 156, 255)


def walk(sk):
    """order skeleton pixels the way a pen would: start at the top-left loose end, go straight through junctions, finish branches, move on"""
    P = {(y, x) for y, x in zip(*np.nonzero(sk))}; nb = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in P]
    left, out = set(P), []
    while left:
        ends = [p for p in left if sum(q in left for q in nb(p)) == 1] or list(left); cur = min(ends, key=lambda p: p[0] * .9 + p[1]) if not out else min(ends, key=lambda p: (p[0] - out[-1][0]) ** 2 + (p[1] - out[-1][1]) ** 2)
        d = (0, 0)
        while cur:
            out.append(cur); left.discard(cur); k = [q for q in nb(cur) if q in left]
            if not k: break
            nx = max(k, key=lambda q: (q[0] - cur[0]) * d[0] + (q[1] - cur[1]) * d[1]); d = (.7 * d[0] + nx[0] - cur[0], .7 * d[1] + nx[1] - cur[1]); cur = nx
    return out


class Ink:
    def __init__(self, w, h):
        self.w, self.h = w * S, h * S; self.col = np.zeros((self.h, self.w, 3), np.float32); self.a = np.zeros((self.h, self.w), np.float32); self.o = np.zeros((self.h, self.w), np.float32); self.t = 0.; self.r = random.Random(5)

    def _lay(self, a, o, col, y=0, x=0):
        h, w = a.shape; sl = np.s_[y:y + h, x:x + w]; k = a[..., None]; self.col[sl] = self.col[sl] * (1 - k) + np.array(col, np.float32) * k
        self.o[sl] = np.where(a > .5, o, np.where(self.a[sl] > .02, self.o[sl], o)); self.a[sl] = np.maximum(self.a[sl], a)

    def text(self, x, y, s, size, col=WH, speed=1., rot=0, track=0):
        """x,y = left edge and baseline"""
        f = ImageFont.truetype(FONT, size * S); cx = x * S
        for ch in s:
            adv = f.getlength(ch)
            if ch != ' ':
                pad = 8 * S; im = Image.new('L', (int(adv + pad * 4), int(size * S * 1.7))); ImageDraw.Draw(im).text((pad * 2, 0), ch, font=f, fill=255); asc = f.getmetrics()[0]
                g = np.asarray(im, np.float32) / 255; m = g > .5; sm = cv2.resize(m.astype(np.uint8), None, fx=1 / S, fy=1 / S, interpolation=cv2.INTER_AREA) > 0 if False else m
                path = walk(skeletonize(m)); od = np.zeros(m.shape, np.float32); sk = np.ones(m.shape, bool); last = None; d = 0.
                for q in path:
                    if last: d += min(math.hypot(q[0] - last[0], q[1] - last[1]), 14 * S)
                    od[q] = d; sk[q] = False; last = q
                iy, ix = distance_transform_edt(sk, return_distances=False, return_indices=True); o = self.t + od[iy, ix] / speed; X, Y = int(cx - pad * 2), int(y * S - asc)
                y0, x0 = max(0, Y), max(0, X); g = g[y0 - Y:, x0 - X:][:self.h - y0, :self.w - x0]; o = o[y0 - Y:, x0 - X:][:self.h - y0, :self.w - x0]
                self._lay(g, o, col, y0, x0); self.t += d / speed + 10 * S
            else: self.t += 20 * S
            cx += adv + track * S
        return cx / S

    def line(self, pts, col=WH, w=7, taper=.35, speed=1., clip=None, close=False, wob=1.1):
        """a marker stroke: smooth, slightly uneven pressure, round ends"""
        p = np.array(pts + ([pts[0]] if close else []), np.float32) * S; seg = np.hypot(*np.diff(p, axis=0).T); L = np.r_[0, np.cumsum(seg)]; n = max(2, int(L[-1] / (1.6 * S))); u = np.linspace(0, L[-1], n)
        q = np.stack([np.interp(u, L, p[:, 0]), np.interp(u, L, p[:, 1])], 1); ph = self.r.random() * 9; q += np.stack([np.sin(u / (21 * S) + ph), np.cos(u / (27 * S) + ph * 2)], 1) * wob * S
        ww = w * S * (1 + .13 * np.sin(u / (33 * S) + ph)) * (1 - taper * np.exp(-u / (9 * S)) - taper * np.exp(-(L[-1] - u) / (14 * S)))
        a = np.zeros((self.h, self.w), np.uint8); o = np.zeros((self.h, self.w), np.float32); sh = 4
        for i in range(n - 1):
            A, B = (tuple(int(v * 16) for v in q[j]) for j in (i, i + 1)); th = max(1, int(round(ww[i]))); cv2.line(a, A, B, 255, th, cv2.LINE_AA, sh); cv2.line(o, A, B, float(self.t + u[i] / speed), th + 4, cv2.LINE_8, sh)
        a = a.astype(np.float32) / 255
        if clip is not None: m = np.zeros((self.h, self.w), np.uint8); cv2.fillPoly(m, [np.int32(np.array(clip) * S)], 255, cv2.LINE_AA); a *= m / 255.
        self._lay(a, o, col); self.t += L[-1] / speed + 16 * S

    def hatch(self, poly, col, ang=30, gap=13, w=8, speed=7.):
        P = np.array(poly, float); c = P.mean(0); R = np.hypot(*(P - c).T).max() + 10; a = math.radians(ang); U, V = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); pts, k, f = [], -R, 1
        while k < R: pts += [tuple(c + V * k - U * R * f), tuple(c + V * (k + gap * .5) + U * R * f)]; k += gap; f = -f
        self.line(pts, col, w, 0, speed, clip=poly, wob=.6)

    def save(self, path):
        m = self.a > .003; o = np.where(m, np.clip(self.o / max(self.t, 1), 0, .985), 0); d = distance_transform_edt(~m, return_distances=False, return_indices=True)
        o = o[d[0], d[1]]; col = self.col[d[0], d[1]]
        Image.fromarray(np.dstack([col, self.a * 255]).clip(0, 255).astype(np.uint8), 'RGBA').save(path + '.webp', lossless=True, exact=True, quality=40); Image.fromarray((o * 255).astype(np.uint8)).save(path + '_o.png'); return {'w': self.w / S, 'h': self.h / S, 'len': float(self.t / S)}


rect = lambda x, y, w, h: [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
arc = lambda cx, cy, rx, ry, a0=0, a1=370, n=60: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def cross(k, x, y, s, w=13): k.line([(x - s, y - s * .8), (x + s, y + s * .8)], RED, w); k.line([(x + s * .95, y - s * .9), (x - s, y + s * .85)], RED, w)
def clinic(k, x, y, w=120, col=WH, lw=6):
    h = w * .72; k.line(rect(x, y, w, h), col, lw, close=True); k.line([(x + w * .4, y + h), (x + w * .4, y + h * .5), (x + w * .62, y + h * .5), (x + w * .62, y + h)], col, lw * .8); cx, cy, r = x + w / 2, y - w * .24, w * .15
    k.line([(cx, cy - r), (cx, cy + r)], RED, lw * 1.7, .1); k.line([(cx - r, cy), (cx + r, cy)], RED, lw * 1.7, .1)
def shop(k, x, y, w=300, h=215):
    aw = [(x - 14, y), (x + w + 14, y), (x + w, y + 54), (x, y + 54)]; k.line(rect(x, y + 54, w, h - 54), WH, 6, close=True); k.line(aw, WH, 6, close=True); k.hatch(aw, BLU, 82, 15, 7)
    k.line(rect(x + 24, y + 88, 130, 74), WH, 5, close=True); k.line([(x + 196, y + h), (x + 196, y + 92), (x + 262, y + 92), (x + 262, y + h)], WH, 5)
def tag(k, x, y, w, h, fill=None):
    p = [(x, y + h / 2), (x + 48, y), (x + w, y), (x + w, y + h), (x + 48, y + h)]
    if fill: k.hatch(p, fill, -28, 15, 9)      # fill first, or the outline shows as dashes until the fill is done
    k.line(p, WH, 6, close=True); k.line(arc(x + 42, y + h / 2, 9, 9), WH, 4)


def items():
    k = Ink(560, 210); k.text(12, 140, 'NO ONE PAYS', 104); yield 'noone', k
    k = Ink(540, 330); tag(k, 20, 70, 490, 175); k.text(92, 187, 'YOUR PRICE', 86); yield 'tag', k
    k = Ink(540, 330); k.line(arc(62, 157, 9, 9), WH, 4); k.text(92, 187, 'YOUR PRICE', 86); yield 'price', k
    k = Ink(520, 330); cross(k, 262, 158, 170, 13); yield 'cross', k
    k = Ink(580, 230); k.text(12, 130, 'I MIGHT BUY IT', 92); k.line([(20, 166), (250, 160), (540, 168)], GRN, 9); yield 'might', k
    k = Ink(560, 330); k.text(12, 110, 'CHANGE THE', 86); k.text(12, 222, 'STRUCTURE', 118); k.line([(16, 262), (230, 250), (478, 264)], BLU, 10); k.line([(470, 280), (260, 270), (60, 284)], BLU, 8); yield 'structure', k
    k = Ink(560, 150); k.text(12, 104, 'WHEN YOU GET PAID', 66); yield 'when', k
    k = Ink(420, 300); shop(k, 40, 30); yield 'shop', k
    k = Ink(620, 270); tag(k, 20, 30, 560, 205, GRN); yield 'ten', k
    k = Ink(620, 270); k.text(138, 184, '$10M', 172); yield 'tennum', k
    k = Ink(620, 270); k.hatch([(20, 132), (68, 30), (580, 30), (580, 235), (68, 235)], GRN, -28, 15, 9); yield 'tenfill', k
    k = Ink(620, 300); k.text(18, 80, 'OVER 10 YEARS', 78)
    for g in range(2):
        x = 34 + g * 255
        for i in range(4): k.line([(x + i * 44, 128), (x + i * 44 + 6, 250)], WH, 8, speed=.8)
        k.line([(x - 22, 226), (x + 162, 150)], GRN, 9, speed=.8)
    yield 'years', k
    k = Ink(700, 200); k.text(12, 118, 'CLINICS IN AUSTRALIA', 74); k.line([(16, 146), (270, 138), (618, 148)], BLU, 8); yield 'clinics', k
    for d in '0123456789,': k = Ink(130 if d != ',' else 70, 230); k.text(12, 178, d, 210); yield 'd' + ('c' if d == ',' else d), k
    k = Ink(560, 330); k.text(12, 120, 'I ONLY', 100); k.text(12, 235, 'NEED', 100); yield 'ineed', k
    k = Ink(470, 360); k.text(112, 238, '150', 190); k.line(arc(230, 172, 205, 128, -200, 185, 90), GRN, 11); yield 'one50', k
    k = Ink(150, 150); clinic(k, 18, 48, 104); yield 'clinic', k
    k = Ink(150, 170); k.line(arc(70, 82, 62, 70, -100, 280), GRN, 9); yield 'circle', k
    k = Ink(560, 260); k.text(196, 158, 'CONTACT', 104); k.line(rect(56, 50, 88, 156), WH, 7, close=True); k.line(rect(69, 74, 62, 100), WH, 4, close=True); k.line([(88, 190), (112, 190)], WH, 5)
    for a in (-1, 1): k.line([(100 + a * 60, 88), (100 + a * 80, 70)], GRN, 7); k.line([(100 + a * 62, 116), (100 + a * 86, 113)], GRN, 7)
    yield 'contact', k
    k = Ink(620, 260); k.text(196, 158, 'CONTACT', 104); k.line(rect(69, 74, 62, 100), WH, 4, close=True); k.line([(88, 190), (112, 190)], WH, 5)
    for a in (-1, 1): k.line([(100 + a * 60, 88), (100 + a * 80, 70)], GRN, 7); k.line([(100 + a * 62, 116), (100 + a * 86, 113)], GRN, 7)
    yield 'contact2', k
    k = Ink(640, 240); k.text(14, 128, 'NEGOTIATE', 116); yield 'negotiate2', k
    k = Ink(640, 240); k.text(14, 128, 'NEGOTIATE', 116); k.line([(18, 168), (250, 158), (470, 170)], BLU, 10); k.line([(462, 186), (240, 178), (70, 190)], BLU, 8); yield 'negotiate', k
    # the film cut: the price tag is the lead character. It is cut into ten strips, and each strip is one year.
    k = Ink(70, 200); k.line(rect(13, 14, 44, 172), WH, 5, close=True); yield 'strip', k
    k = Ink(70, 200); k.hatch(rect(13, 14, 44, 172), GRN, -28, 13, 9); k.line(rect(13, 14, 44, 172), WH, 5, close=True); yield 'stripg', k
    k = Ink(620, 320); k.text(18, 170, '$10M', 190); k.text(24, 262, 'OVER 10 YEARS', 78); yield 'deal', k
    k = Ink(330, 260); k.line([(30, 140), (110, 220), (290, 40)], GRN, 17, .25); yield 'tick', k
    k = Ink(440, 330); k.text(16, 78, 'I ONLY NEED', 74); k.text(12, 262, '150', 210, GRN); yield 'only150', k
    k = Ink(700, 200); k.text(12, 118, 'CLINICS IN AUSTRALIA', 74); yield 'clinics2', k
    k = Ink(260, 200); k.line([(30, 40), (90, 60), (150, 110), (196, 160)], WH, 8); k.line([(140, 164), (198, 162), (200, 104)], WH, 8); yield 'arrow', k


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); meta = {n: k.save(f'{out}/{n}') for n, k in items()}; json.dump(meta, open(f'{out}/ink.json', 'w')); print(len(meta), 'items')
