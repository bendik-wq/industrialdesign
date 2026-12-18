"""'Contact and negotiate with sellers' thumbnails in the v16 marker-doodle style.
usage: python3 sellers_doodle.py [price no clinics]
needs THUMB_D/{clean,mask}_{96,523.5,516}.png (frames from sellers_clean_4k.mp4) and fonts/CaveatBrush-Regular.ttf"""
import sys, math
import numpy as np
from PIL import Image
from comp5 import grade
from comp6 import Ink, WHITE, YEL, GRN, W, H
from dragon3 import Cv, catmull, WH, RED, BLUE
from quit_doodle import make_plate, layer, arrow, OUT

GREEN = (70, 220, 120)


def base_for(t, jx, zoom, dark=0.55, reach=0.62):
    p = make_plate(t, jx, zoom)
    img = Image.open(p).convert('RGB'); msk = Image.open(p.replace('.png', '_mask.png')).convert('L')
    base = grade(img, msk).convert('RGBA')
    a = np.asarray(base).astype(float); x = np.linspace(0, 1, W)[None, :, None]
    a[..., :3] *= 1 - np.clip(1 - x / reach, 0, 1) ** 1.3 * dark
    return Image.fromarray(a.astype('uint8'), 'RGBA')


def save(img, name):
    out = img.convert('RGB')
    out.save(OUT + f'v17_sellers_{name}_4k.jpg', quality=93)
    out.resize((1280, 720), Image.LANCZOS).save(OUT + f'v17_sellers_{name}_youtube.jpg', quality=90)
    print('done', name)


def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def price_tag(cv, x, y, w, h, fill, ang=28):
    poly = [(x, y + h / 2), (x + 110, y), (x + w, y), (x + w, y + h), (x + 110, y + h)]
    cv.scribble(cv.mask([poly]), fill, ang=ang, gap=20, w=12, over=4)
    cv.stroke(poly + [poly[0]], WH, 11, taper=False)
    r = 22
    cv.stroke([(x + 95 + r * math.cos(t / 10), y + h / 2 + r * math.sin(t / 10)) for t in range(64)], WH, 8, taper=False)


def xmark(cv, cx, cy, r, col=RED, w=30):
    cv.stroke([(cx - r, cy - r), (cx + r, cy + r)], col, w)
    cv.stroke([(cx + r, cy - r), (cx - r, cy + r)], col, w)


def tick(cv, x, y, s, col=GREEN, w=32):
    cv.stroke([(x, y + s * 0.5), (x + s * 0.38, y + s * 0.9), (x + s * 1.1, y - s * 0.25)], col, w, taper=False)


def bubble(cv, x, y, w, h, tail, col=WH, lw=11):
    cx, cy = x + w / 2, y + h / 2
    ta = math.atan2((tail[1] - cy) / (h / 2), (tail[0] - cx) / (w / 2))
    s, e = ta + math.radians(16), ta + math.radians(344)
    pts = [(cx + w / 2 * math.cos(s + (e - s) * i / 90), cy + h / 2 * math.sin(s + (e - s) * i / 90)) for i in range(91)]
    cv.stroke([tail] + pts + [tail], col, lw, taper=False)


def shop(cv, x, y, w=620, h=480):
    """Small business shopfront: awning stripes + window + door."""
    aw = [(x - 30, y), (x + w + 30, y), (x + w, y + 120), (x, y + 120)]
    cv.scribble(cv.mask([aw]), BLUE, ang=80, gap=22, w=12, over=3)
    cv.stroke(aw + [aw[0]], WH, 11, taper=False)
    for k in range(1, 6):
        xx = x - 30 + k * (w + 60) / 6
        cv.stroke([(xx, y + 4), (xx - 5 * (k - 3), y + 116)], WH, 8, taper=False)
    cv.stroke(rect(x, y + 120, w, h - 120) + [(x, y + 120)], WH, 11, taper=False)
    cv.stroke(rect(x + 50, y + 190, 300, 190) + [(x + 50, y + 190)], WH, 8, taper=False)
    cv.stroke([(x + 420, y + h), (x + 420, y + 200), (x + 560, y + 200), (x + 560, y + h)], WH, 8, taper=False)


# ---------- 1. same business, two offers ----------
def v_price():
    base = base_for('96', 0.73, 1.25)
    cv = Cv(W, H, 7)
    shop(cv, 210, 760, 640, 470)
    price_tag(cv, 170, 1380, 640, 230, (150, 150, 160), 30)
    xmark(cv, 490, 1495, 150)
    price_tag(cv, 1000, 1150, 760, 290, GREEN, -28)
    tick(cv, 1590, 1000, 190)
    arrow(cv, [(880, 1000), (980, 1060), (1010, 1150)], YEL, 22)
    layer(base, cv)
    ink = Ink()
    ink.text(130, 40, 'SAME BUSINESS.', 270, WHITE, rot=-3)
    ink.text(140, 320, 'MY OFFER WINS', 200, YEL, rot=-3)
    ink.text(260, 1395, '$6M', 190, WHITE, rot=-3)
    ink.text(1150, 1165, '$10M', 250, WHITE, rot=-3)
    ink.text(240, 1640, 'THE MARKET', 110, WHITE, rot=-3)
    ink.text(1160, 1470, 'ME', 130, YEL, rot=-3)
    save(ink.onto(base), 'price')


# ---------- 2. they said no ... keep calling ----------
def phone(cv, x, y, w=360, h=640):
    body = rect(x, y, w, h)
    cv.scribble(cv.mask([body]), (40, 44, 58), ang=30, gap=18, w=12, over=3)
    cv.stroke(body + [(x, y)], WH, 12, taper=False)
    cv.stroke(rect(x + 35, y + 80, w - 70, h - 190) + [(x + 35, y + 80)], WH, 7, taper=False)
    cv.stroke([(x + w / 2 - 50, y + 40), (x + w / 2 + 50, y + 40)], WH, 8, taper=False)
    r = 34
    cv.stroke([(x + w / 2 + r * math.cos(t / 10), y + h - 55 + r * math.sin(t / 10)) for t in range(64)], WH, 8, taper=False)


def tally(cv, x, y, groups=3, h=150, col=WH):
    gx = x
    for g in range(groups):
        for k in range(4):
            cv.stroke([(gx + k * 40, y), (gx + k * 40 + 6, y + h)], col, 11, taper=False)
        cv.stroke([(gx - 25, y + h * 0.78), (gx + 165, y + h * 0.2)], col, 11, taper=False)
        gx += 240


def v_no():
    base = base_for('523.5', 0.74, 1.25)
    cv = Cv(W, H, 11)
    phone(cv, 260, 1010, 330, 600)
    for (bx, by, bw, bh, tl) in ((700, 800, 380, 230, (610, 1060)), (820, 1140, 400, 220, (620, 1280)), (700, 1450, 340, 210, (610, 1480))):
        bubble(cv, bx, by, bw, bh, tl, RED, 12)
    bubble(cv, 1260, 1240, 520, 290, (1820, 1560), GREEN, 15)
    tally(cv, 200, 1780, 3, 150, WH)
    layer(base, cv)
    ink = Ink()
    ink.text(130, 40, 'THEY SAID NO.', 280, WHITE, rot=-3)
    ink.text(140, 330, 'I KEPT CALLING', 200, YEL, rot=-3)
    ink.text(800, 835, 'NO.', 150, RED, rot=-4)
    ink.text(880, 1165, 'NOPE.', 130, RED, rot=-2)
    ink.text(790, 1480, 'NO.', 140, RED, rot=-5)
    ink.text(1330, 1260, 'YES!!', 210, GREEN, rot=-6)
    ink.text(950, 1790, '7-17 CALLS', 140, YEL, rot=-3)
    save(ink.onto(base), 'no')


# ---------- 3. 23,000 clinics, I only need 150 ----------
def mini_clinic(cv, x, y, s=1.0, col=WH, lw=7):
    w, h = 120 * s, 100 * s
    cv.stroke(rect(x, y, w, h) + [(x, y)], col, lw, taper=False)
    cx, cy = x + w / 2, y - 30 * s
    cv.stroke([(cx, cy - 22 * s), (cx, cy + 22 * s)], RED, lw * 1.6, taper=False)
    cv.stroke([(cx - 22 * s, cy), (cx + 22 * s, cy)], RED, lw * 1.6, taper=False)


def v_clinics():
    base = base_for('516', 0.76, 1.25, dark=0.62, reach=0.66)
    cv = Cv(W, H, 5)
    pick = {(1, 2), (2, 5), (3, 1), (0, 6), (3, 4)}
    for r in range(4):
        for c in range(8):
            x, y = 170 + c * 205 + (r % 2) * 60, 880 + r * 270
            if x > 1820:
                continue
            mini_clinic(cv, x, y, 1.0, WH if (r, c) not in pick else YEL, 7 if (r, c) not in pick else 10)
            if (r, c) in pick:
                pts = [(x + 60 + 120 * math.cos(t / 12), y + 30 + 105 * math.sin(t / 12)) for t in range(85)]
                cv.stroke(pts, YEL, 14)
    layer(base, cv)
    ink = Ink()
    ink.text(130, 40, '23,000 CLINICS', 270, WHITE, rot=-3)
    ink.text(140, 330, 'I ONLY NEED 150', 210, YEL, rot=-3)
    save(ink.onto(base), 'clinics')


if __name__ == '__main__':
    F = {'price': v_price, 'no': v_no, 'clinics': v_clinics}
    for n in sys.argv[1:] or list(F):
        F[n]()
