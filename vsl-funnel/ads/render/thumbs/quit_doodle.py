"""'Quit my job and bought two companies' thumbnails in the marker-doodle style (dragon / IQ bell curve).
usage: python3 quit_doodle.py [mw_quit mw_money clinics]   needs scratchpad/thumbs/{clean,mask}_q92.png, _q14067.png"""
import sys, math
import numpy as np
from PIL import Image, ImageFilter
import comp
from comp5 import grade
from comp6 import Ink, WHITE, YEL, W, H
from dragon3 import Cv, catmull, WH, RED, GOLD, BLUE, ORG
import midwit_dragon as mw

D = comp.D
OUT = '/home/user/industrialdesign/vsl-funnel/ads/out/thumbs/'


def make_plate(t, jx, zoom):
    comp.CUT_L = 2500; comp.ZOOM = zoom
    img, msk = comp.plate(t, josh_x=jx, zoom=zoom)
    p = D + f'plate_{t}.png'
    img.save(p); msk.save(p.replace('.png', '_mask.png'))
    return p


def layer(base, cv, glow=(80, 140, 255)):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(cv.out())
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    base.alpha_composite(sh, (8, 12))
    g = Image.new('RGBA', (W, H), glow + (0,))
    g.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(80)).point(lambda v: int(v * 0.22)))
    base.alpha_composite(g); base.alpha_composite(lay)


def box(cv, x, y, w, h, fill, ang=30):
    poly = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    cv.scribble(cv.mask([poly]), fill, ang=ang, gap=20, w=12, over=4)
    cv.stroke(poly + [(x, y)], WH, 11, taper=False)


def clinic(cv, x, y, w=560, h=520):
    box(cv, x, y, w, h, BLUE, 28)
    for r in range(2):
        for c in range(3):
            wx, wy = x + 60 + c * (w - 120) / 3 + 10, y + 70 + r * 150
            cv.stroke([(wx, wy), (wx + 90, wy), (wx + 90, wy + 90), (wx, wy + 90), (wx, wy)], WH, 7, taper=False)
    cv.stroke([(x + w / 2 - 70, y + h), (x + w / 2 - 70, y + h - 150), (x + w / 2 + 70, y + h - 150), (x + w / 2 + 70, y + h)], WH, 8, taper=False)
    cx, cy = x + w / 2, y - 95                       # red cross sign on the roof
    cv.stroke([(cx, cy - 75), (cx, cy + 75)], RED, 34, taper=False)
    cv.stroke([(cx - 75, cy), (cx + 75, cy)], RED, 34, taper=False)


def bank(cv, x, y, w=520, h=430):
    grey = (170, 176, 192)
    roof = [(x - 30, y), (x + w / 2, y - 190), (x + w + 30, y)]
    cv.scribble(cv.mask([roof]), grey, ang=-25, gap=22, w=12)
    cv.stroke(roof + [(x - 30, y)], WH, 11, taper=False)
    for i in range(4):
        cx = x + 50 + i * (w - 100) / 3
        cv.stroke([(cx, y + 30), (cx, y + h - 40)], WH, 16, taper=False)
    cv.stroke([(x - 30, y + h - 20), (x + w + 30, y + h - 20)], WH, 12, taper=False)
    for a, b in (((x - 60, y - 220), (x + w + 60, y + h + 30)), ((x + w + 60, y - 220), (x - 60, y + h + 30))):
        cv.stroke([a, b], RED, 30)                   # big red X


def arrow(cv, pts, col, w=22):
    c = catmull(pts, 14); cv.stroke(c, col, w)
    (x0, y0), (x1, y1) = c[-3], c[-1]
    ang = math.atan2(y1 - y0, x1 - x0)
    for d in (2.6, -2.6):
        cv.stroke([(x1, y1), (x1 + 110 * math.cos(ang + d), y1 + 110 * math.sin(ang + d))], col, w)


def v_clinics():
    p = make_plate('q92', 0.74, 1.45)
    img = Image.open(p).convert('RGB'); msk = Image.open(p.replace('.png', '_mask.png')).convert('L')
    base = grade(img, msk).convert('RGBA')
    a = np.asarray(base).astype(float); x = np.linspace(0, 1, W)[None, :, None]
    a[..., :3] *= 1 - np.clip(1 - x / 0.62, 0, 1) ** 1.3 * 0.55
    base = Image.fromarray(a.astype('uint8'), 'RGBA')
    cv = Cv(W, H, 5)
    bank(cv, 170, 1180, 520, 470)
    clinic(cv, 960, 1060, 590, 660)
    clinic(cv, 1680, 1060, 590, 660)
    arrow(cv, [(760, 1100), (860, 900), (1000, 930)], YEL, 24)
    layer(base, cv)
    ink = Ink()
    ink.text(130, 40, 'QUIT MY JOB', 270, YEL, rot=-3)
    ink.text(130, 320, 'BOUGHT 2 COMPANIES', 215, WHITE, rot=-3)
    ink.text(210, 1730, 'MY BANK JOB', 120, WHITE, rot=-3)
    ink.text(1040, 1800, '$0 DOWN', 175, YEL, rot=-3)
    ink.text(1760, 1800, '$0 DOWN', 175, YEL, rot=-3)
    out = ink.onto(base).convert('RGB')
    out.save(OUT + 'v16_quit_clinics_4k.jpg', quality=93)
    out.resize((1280, 720), Image.LANCZOS).save(OUT + 'v16_quit_clinics_youtube.jpg', quality=90)
    print('done clinics')


LAB = [('JUST BUY ONE', 120, 930, 140, 'W', -5), ('JUST BUY ONE', 1720, 860, 140, 'Y', -4),
       ('NEED MONEY', 1500, 600, 120, 'R', -3), ('FIRST...', 1590, 720, 120, 'R', -3)]
MW = {'mw_quit': {'text': [('QUIT MY JOB', 130, 40, 250, 'Y', -3), ('BOUGHT 2 COMPANIES', 130, 280, 175, 'W', -3)] + LAB},
      'mw_money': {'text': [('NEED MONEY', 130, 40, 250, 'W', -3), ('TO BUY A BUSINESS?', 130, 280, 175, 'Y', -3)] + LAB}}

if __name__ == '__main__':
    for name in sys.argv[1:] or ['mw_quit', 'mw_money', 'clinics']:
        if name == 'clinics':
            v_clinics()
        else:
            p = make_plate('q14067', 0.80, 1.6)
            mw.build(p, OUT + f'v16_quit_{name}_4k.jpg', MW[name])
