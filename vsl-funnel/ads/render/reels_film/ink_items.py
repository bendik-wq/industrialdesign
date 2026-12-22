"""Drawings for the film-style reels. python3 ink_items.py OUTDIR (same pen engine as ../depth/ink.py)"""
import json, os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../depth'))
from ink import Ink, rect, arc, cross, WH, RED, GRN
YEL = (255, 221, 110)
def man(k, x, y, s=1., col=WH, w=9):
    k.line(arc(x, y, 30 * s, 32 * s, -90, 275), col, w); k.line([(x, y + 34 * s), (x + 2, y + 128 * s)], col, w); k.line([(x - 48 * s, y + 84 * s), (x, y + 58 * s), (x + 48 * s, y + 84 * s)], col, w); k.line([(x - 38 * s, y + 200 * s), (x + 1, y + 126 * s), (x + 40 * s, y + 200 * s)], col, w)
def dollar(k, x, y, r, col=WH, size=150, w=9): k.line(arc(x, y, r, r, -100, 270), col, w); k.text(x - size * .235, y + size * .33, '$', size, col)
def tag(k, x, y, w, h, t, size):
    k.line([(x, y + h / 2), (x + 34, y), (x + w, y), (x + w, y + h), (x + 34, y + h)], WH, 8, close=True); k.line(arc(x + 32, y + h / 2, 7, 7), WH, 5); k.text(x + 54, y + h * .5 + size * .33, t, size)
def items():
    # ---- the clinic that went dark
    k = Ink(720, 520); k.line([(60, 470), (60, 150), (660, 150), (660, 470)], WH, 11); k.line([(20, 472), (700, 470)], WH, 11); k.line([(40, 150), (90, 70), (630, 70), (680, 150)], WH, 11); k.line(rect(300, 260, 120, 210), WH, 10, close=True); k.line(arc(396, 372, 5, 5), WH, 8)
    k.line(rect(105, 230, 145, 130), WH, 9, close=True); k.line(rect(470, 230, 145, 130), WH, 9, close=True); k.line([(360, 84), (360, 138)], RED, 15, .1); k.line([(333, 111), (387, 111)], RED, 15, .1); yield 'clinic', k
    k = Ink(720, 520); k.hatch(rect(109, 234, 137, 122), YEL, -35, 13, 13, 9); k.hatch(rect(474, 234, 137, 122), YEL, -35, 13, 13, 9); yield 'lights', k
    k = Ink(420, 260); k.line([(210, 14), (80, 84)], WH, 7); k.line([(210, 14), (340, 84)], WH, 7); k.line(rect(28, 84, 364, 146), WH, 10, close=True); yield 'sign', k
    k = Ink(420, 260); k.text(62, 196, 'CLOSED', 118, RED); yield 'closed', k
    k = Ink(330, 170); tag(k, 12, 22, 300, 120, 'OFFER', 88); yield 'offer', k
    k = Ink(330, 170); cross(k, 165, 82, 82, 13); yield 'x', k
    for d in '234': k = Ink(260, 360); k.text(50, 290, d, 330); yield 'y' + d, k
    k = Ink(420, 180); k.text(16, 130, 'YEARS', 150); yield 'years', k
    k = Ink(460, 380); k.text(24, 300, '$0', 350, RED); yield 'zero', k
    k = Ink(980, 330); k.line([(10, 40), (240, 84), (490, 98), (740, 84), (970, 40)], WH, 9); yield 'string', k
    k = Ink(90, 210); k.hatch(rect(14, 14, 60, 180), GRN, -28, 13, 10); k.line(rect(14, 14, 60, 180), WH, 7, close=True); yield 'strip', k
    k = Ink(900, 170); k.text(14, 118, 'PAID OVER TIME', 132); yield 'overtime', k
    # ---- you're missing one thing
    k = Ink(240, 420); man(k, 120, 60, 1.05); k.text(52, 380, 'YOU', 104); yield 'you', k
    k = Ink(320, 420); aw = [(26, 60), (294, 60), (274, 118), (46, 118)]; k.line(aw, WH, 10, close=True); k.line([(46, 118), (46, 272), (274, 272), (274, 118)], WH, 10); k.line(rect(72, 148, 90, 70), WH, 8, close=True); k.line([(194, 272), (194, 160), (246, 160), (246, 272)], WH, 8)
    k.text(6, 380, 'BUSINESS', 88); yield 'shop', k
    k = Ink(300, 300); dollar(k, 150, 150, 112); yield 'money', k
    k = Ink(300, 300); dollar(k, 150, 150, 112, GRN); yield 'moneyg', k
    k = Ink(300, 300)
    for i in range(10): k.line(arc(150, 150, 112, 112, i * 36, i * 36 + 22, 8), RED, 10, .1)
    yield 'gap', k
    k = Ink(300, 300); k.text(98, 212, '?', 210, RED); yield 'what', k
    k = Ink(150, 80); k.line([(12, 40), (128, 40)], WH, 9); k.line([(100, 16), (130, 40), (100, 64)], WH, 9); yield 'arrow', k
    k = Ink(1040, 170); k.text(14, 120, "OTHER PEOPLE'S MONEY", 112, GRN); yield 'opm', k
    for n, t in (('investor', 'INVESTOR'), ('lender', 'LENDER'), ('vendor', 'THE VENDOR')): k = Ink(760, 190); k.text(14, 132, t, 146, GRN if n == 'vendor' else WH); yield n, k
    # ---- easier to get $100M than $1M
    k = Ink(640, 480); k.line([(50, 170), (320, 40), (590, 170)], WH, 11, close=True); k.line([(70, 200), (570, 200)], WH, 11); [k.line([(120 + i * 133, 205), (120 + i * 133, 400)], WH, 15, .1) for i in range(4)]; k.line([(60, 410), (580, 410)], WH, 11); k.line([(36, 446), (604, 446)], WH, 11); yield 'bank', k
    k = Ink(720, 270); k.text(14, 208, '$100M', 250, GRN); yield 'm100', k
    k = Ink(360, 200); k.text(14, 146, '$1M', 160); yield 'm1', k
    k = Ink(360, 200); k.line([(14, 96), (180, 88), (340, 100)], RED, 14); yield 'strike', k
    k = Ink(520, 110); k.text(12, 82, 'EASIER THAN', 92); yield 'than', k
    k = Ink(300, 540); k.line([(40, 14), (40, 520), (260, 520), (260, 14)], WH, 11); yield 'jar', k
    k = Ink(740, 130); k.line([(10, 96), (360, 92)], RED, 11); k.text(384, 118, 'TARGET', 96, RED); yield 'target', k
    k = Ink(260, 60); k.hatch(rect(14, 10, 200, 40), WH, -28, 13, 9); k.line(rect(14, 10, 200, 40), WH, 7, close=True); yield 'b1', k
    k = Ink(260, 40); k.line(rect(14, 10, 200, 12), WH, 6, close=True); yield 'b50', k
    k = Ink(260, 510); k.hatch(rect(14, 10, 200, 490), GRN, -28, 17, 12, 12); k.line(rect(14, 10, 200, 490), GRN, 8, close=True); yield 'bigblock', k
    k = Ink(360, 110); k.text(12, 80, '$1M LOAN', 88); yield 'l1', k
    k = Ink(360, 110); k.text(12, 80, '$50K LOAN', 88); yield 'l50', k
    k = Ink(420, 200); k.text(14, 82, 'MULTI-', 92, GRN); k.text(14, 170, 'MILLION', 92, GRN); yield 'lbig', k
    k = Ink(480, 200); k.text(14, 146, 'BONUS', 168, GRN); yield 'bonus', k
    # ---- if you drop dead
    k = Ink(720, 520); aw = [(50, 90), (670, 90), (636, 180), (84, 180)]; k.line(aw, WH, 11, close=True); k.line([(84, 180), (84, 480), (636, 480), (636, 180)], WH, 11); k.line(rect(130, 230, 210, 160), WH, 9, close=True); k.line([(410, 480), (410, 230), (570, 230), (570, 480)], WH, 10); k.text(262, 160, 'OPEN', 78); yield 'store', k
    k = Ink(150, 260); man(k, 75, 48, .92, w=9); yield 'man', k
    k = Ink(420, 230); k.text(24, 180, '$ ?', 220); yield 'still', k
    k = Ink(130, 190); k.text(20, 150, '$', 180, GRN); yield 'cash', k
    k = Ink(1010, 170); k.text(14, 122, 'RUNS WITHOUT YOU', 128, GRN); k.line([(20, 152), (430, 144), (800, 154)], GRN, 9); yield 'runs', k
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); json.dump({n: k.save(f'{out}/{n}') for n, k in items()}, open(out + '/ink.json', 'w')); print('items', len(json.load(open(out + '/ink.json'))))
