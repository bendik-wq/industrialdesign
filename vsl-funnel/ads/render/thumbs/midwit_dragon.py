"""Midwit (IQ bell curve) meme redrawn in the v10 'dragon' marker style, for 'too smart for business'.
usage: python3 midwit_dragon.py PLATE.png OUT.jpg
PLATE: 3840x2160 frame with Josh on the right (built from the 190s/194s frames of the episode)."""
import sys, math, os
import numpy as np
from PIL import Image, ImageFilter
from comp5 import grade
from comp6 import Ink, WHITE, YEL, CYAN, W, H
from dragon3 import Cv, catmull, place, WH, ORG, GOLD, DK, BLUE

SKIN = (255, 222, 186); SKN2 = (236, 176, 128); HOOD = (196, 104, 44); HAIR = (240, 120, 40); RED = (255, 96, 80)


def ell(cx, cy, rx, ry, n=48, a0=0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def josh_mask(plate_path):
    cache = plate_path.replace('.png', '_mask.png')
    if not os.path.exists(cache):
        from rembg import remove, new_session
        im = Image.open(plate_path).convert('RGB').resize((1920, 1080))
        m = remove(im, session=new_session('birefnet-portrait'), only_mask=True)
        m.resize((W, H), Image.LANCZOS).save(cache)
    return Image.open(cache).convert('L')


def brainlet(cv, cx, cy, s=1.0):
    r = lambda v: v * s
    sh = ell(cx, cy + r(330), r(230), r(140), a0=math.pi, a1=2 * math.pi)
    cv.scribble(cv.mask([sh + [(cx + r(230), cy + r(420)), (cx - r(230), cy + r(420))]]), (70, 90, 140), ang=-30, gap=17, w=11)
    cv.stroke(sh, WH, 11)
    head = ell(cx, cy, r(165), r(190))
    cv.paint(cv.mask([head]), SKIN); cv.scribble(cv.mask([head]), SKN2, ang=35, gap=26, w=8)
    cv.stroke(head, WH, 12, taper=False)
    for ex in (-1, 1):  # big ears, round empty eyes
        cv.stroke(ell(cx + ex * r(178), cy + r(5), r(32), r(46), n=20, a0=-math.pi / 2 * ex, a1=math.pi / 2 * ex + (math.pi if ex < 0 else 0)), WH, 9)
        cv.paint(cv.mask([ell(cx + ex * r(62), cy - r(30), r(36), r(40), n=24)]), WH)
        cv.paint(cv.mask([ell(cx + ex * r(66), cy - r(22), r(13), r(14), n=16)]), DK)
    cv.stroke([(cx - r(8), cy + r(20)), (cx + r(10), cy + r(50)), (cx - r(6), cy + r(56))], DK, 7)
    cv.stroke(ell(cx, cy + r(85), r(78), r(38), n=24, a0=0.15, a1=math.pi - 0.15), DK, 11)  # dopey grin
    cv.stroke([(cx - r(90), cy - r(150)), (cx - r(40), cy - r(175)), (cx + r(20), cy - r(160)), (cx + r(80), cy - r(172))], WH, 6)


def midwit(cv, cx, cy, s=1.0):
    r = lambda v: v * s
    sh = ell(cx, cy + r(330), r(240), r(140), a0=math.pi, a1=2 * math.pi)
    cv.scribble(cv.mask([sh + [(cx + r(240), cy + r(420)), (cx - r(240), cy + r(420))]]), (110, 110, 120), ang=-30, gap=17, w=11)
    cv.stroke(sh, WH, 11)
    head = ell(cx, cy, r(160), r(200))
    cv.paint(cv.mask([head]), SKIN); cv.scribble(cv.mask([head]), SKN2, ang=35, gap=26, w=8)
    hair = [(cx - r(150), cy - r(70)), (cx - r(150), cy - r(185)), (cx - r(60), cy - r(235)), (cx + r(80), cy - r(232)),
            (cx + r(165), cy - r(170)), (cx + r(150), cy - r(70)), (cx + r(60), cy - r(120)), (cx - r(40), cy - r(105))]
    cv.scribble(cv.mask([hair]), HAIR, ang=80, gap=15, w=11)
    cv.stroke(head, WH, 12, taper=False)
    cv.stroke(hair + [hair[0]], WH, 8)
    for ex in (-1, 1):  # round glasses, squeezed shut eyes, angry brows
        cv.stroke(ell(cx + ex * r(68), cy - r(10), r(58), r(52), n=28), DK, 9, taper=False)
        cv.stroke([(cx + ex * r(40), cy - r(8)), (cx + ex * r(68), cy - r(22)), (cx + ex * r(96), cy - r(8))], DK, 8)
        cv.stroke([(cx + ex * r(28), cy - r(80)), (cx + ex * r(110), cy - r(98))], DK, 10)
        cv.stroke([(cx + ex * r(66), cy + r(42)), (cx + ex * r(74), cy + r(140)), (cx + ex * r(62), cy + r(230))], CYAN, 13)  # tears
    cv.stroke([(cx - r(10), cy - r(10)), (cx + r(10), cy - r(10))], DK, 7)
    mouth = [(cx - r(70), cy + r(105)), (cx + r(70), cy + r(105)), (cx + r(66), cy + r(160)), (cx - r(66), cy + r(160)), (cx - r(70), cy + r(105))]
    cv.paint(cv.mask([mouth]), WH)
    for tx in (-35, 0, 35):
        cv.stroke([(cx + r(tx), cy + r(108)), (cx + r(tx), cy + r(158))], DK, 5, taper=False)
    cv.stroke([(cx - r(72), cy + r(132)), (cx + r(72), cy + r(132))], DK, 5, taper=False)
    cv.stroke(mouth, DK, 8, taper=False)


def monk(cv, cx, cy, s=1.0):
    r = lambda v: v * s
    hood = catmull([(cx - r(250), cy + r(420)), (cx - r(260), cy + r(120)), (cx - r(180), cy - r(170)), (cx - r(10), cy - r(300)),
                    (cx + r(190), cy - r(170)), (cx + r(265), cy + r(120)), (cx + r(250), cy + r(420))], 10)
    cv.paint(cv.mask([hood + [(cx, cy + r(430))]]), (120, 62, 26)); cv.scribble(cv.mask([hood + [(cx, cy + r(430))]]), HOOD, ang=60, gap=18, w=12)
    cv.stroke(hood, WH, 12)
    face = ell(cx, cy + r(20), r(120), r(150))
    cv.paint(cv.mask([ell(cx, cy + r(20), r(138), r(168))]), (40, 22, 14))
    cv.paint(cv.mask([face]), SKIN); cv.scribble(cv.mask([face]), SKN2, ang=35, gap=26, w=8)
    cv.stroke(face, WH, 9, taper=False)
    for ex in (-1, 1):  # calm half-closed eyes, level brows
        cv.stroke([(cx + ex * r(25), cy - r(5)), (cx + ex * r(70), cy - r(12))], DK, 11)
        cv.stroke([(cx + ex * r(20), cy - r(48)), (cx + ex * r(78), cy - r(50))], DK, 9)
    cv.stroke([(cx - r(4), cy + r(18)), (cx + r(8), cy + r(60)), (cx - r(6), cy + r(66))], DK, 7)
    cv.stroke([(cx - r(34), cy + r(108)), (cx + r(4), cy + r(114)), (cx + r(38), cy + r(102))], DK, 9)  # knowing half-smile


def build(plate_path, out, v=None):
    v = v or VERSIONS['base']
    img = Image.open(plate_path).convert('RGB')
    msk = josh_mask(plate_path)
    base = grade(img, msk).convert('RGBA')
    a = np.asarray(base).astype(float)  # darker left side for the drawing
    x = np.linspace(0, 1, W)[None, :, None]
    a[..., :3] *= 1 - np.clip(1 - x / 0.62, 0, 1) ** 1.3 * 0.55
    base = Image.fromarray(a.astype('uint8'), 'RGBA')

    cv = Cv(W, H, 9)
    X0, X1, BY, PK = 120, 2380, 1975, 1190
    mu, sd = (X0 + X1) / 2, (X1 - X0) / 6.8
    curve = [(x, BY - (BY - PK) * math.exp(-((x - mu) / sd) ** 2 / 2)) for x in range(X0, X1 + 1, 20)]
    cv.scribble(cv.mask([curve + [(X1, BY), (X0, BY)]]), BLUE, ang=28, gap=22, w=13, over=4)
    cv.stroke(curve, WH, 14, taper=False)
    cv.stroke([(X0 - 20, BY + 4), (X1 + 20, BY)], WH, 11, taper=False)
    brainlet(cv, 380, 1440, 1.1)
    midwit(cv, mu, 862, 1.0)
    monk(cv, 2110, 1400, 1.1)
    dimg = cv.out()
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(dimg)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    base.alpha_composite(sh, (8, 12))
    g = Image.new('RGBA', (W, H), (80, 140, 255, 0))
    g.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(80)).point(lambda v: int(v * 0.22)))
    base.alpha_composite(g)
    base.alpha_composite(lay)

    if v.get('arrow'):  # marker arrow pointing at the crying midwit
        cv2 = Cv(W, H, 12)
        ax, ay = v['arrow']
        tx, ty = v.get('arrow_to', (ax - 420, ay + 200))
        cv2.stroke(catmull([(ax, ay), ((ax + tx) / 2 + 40, ay - 60), (tx, ty)], 14), RED, 26)
        ang = math.atan2(ty - ay + 60, tx - (ax + tx) / 2 - 40)
        for d in (2.5, -2.5):
            cv2.stroke([(tx, ty), (tx + 120 * math.cos(ang + d), ty + 120 * math.sin(ang + d))], RED, 26)
        base.alpha_composite(cv2.out())
    ink = Ink()
    for t, x, y, size, col, rot in v['text']:
        ink.text(x, y, t, size, {'Y': YEL, 'W': WHITE, 'R': RED, 'C': CYAN}[col], rot=rot)
    ink.text(300, 2005, 'IQ 55', 95, WHITE, rot=-2)
    ink.text(1140, 2005, 'IQ 100', 95, WHITE, rot=-2)
    ink.text(2020, 2005, 'IQ 145', 95, WHITE, rot=-2)
    out_im = ink.onto(base).convert('RGB')
    out_im.save(out, quality=93)
    out_im.resize((1280, 720), Image.LANCZOS).save(out.replace('.jpg', '_prev.jpg'), quality=88)
    print('done', out)


CALLS = [('JUST CALL', 140, 930, 150, 'W', -5), ('JUST CALL', 1820, 860, 150, 'Y', -4)]
VERSIONS = {
    'base': {'text': [('TOO SMART', 130, 40, 250, 'Y', -3), ('FOR BUSINESS', 130, 290, 230, 'W', -3)] + CALLS},
    'are_you': {'text': [('ARE YOU', 130, 40, 230, 'W', -3), ('TOO SMART?', 130, 270, 280, 'Y', -3)] + CALLS},
    'which': {'text': [('WHICH ONE', 130, 40, 250, 'W', -3), ('ARE YOU?', 130, 290, 260, 'Y', -3),
                        ('???', 210, 930, 170, 'W', -5), ('???', 1900, 860, 170, 'Y', -4)]},
    'dont': {'text': [("DON'T BE", 130, 40, 230, 'W', -3), ('THIS GUY', 130, 270, 260, 'R', -3)] + CALLS, 'arrow': (1880, 380), 'arrow_to': (1440, 700)},
    'stupidmax': {'text': [('STUPID', 130, 40, 260, 'Y', -3), ('MAXXING', 130, 300, 260, 'W', -3)] + CALLS},
    'smart_broke': {'text': [('SMART', 130, 40, 260, 'W', -3), ('= STUCK?', 130, 300, 260, 'Y', -3),
                              ('JUST CALL', 140, 930, 150, 'W', -5), ('???', 1900, 860, 170, 'Y', -4)]},
}

if __name__ == '__main__':
    plate, outdir = sys.argv[1], sys.argv[2]
    for name in (sys.argv[3:] or VERSIONS):
        build(plate, f'{outdir}/v13_{name}_4k.jpg', VERSIONS[name])
