"""Marker drawings for the full sellers video. python3 ink_long.py OUTDIR (pen engine: ../depth/ink.py; 1080p pixels, textures 3x)"""
import json, os, sys, math
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../depth')
from PIL import ImageFont
from ink import Ink, rect, arc, cross, WH, RED, GRN, FONT
wid = lambda s, z: ImageFont.truetype(FONT, z).getlength(s)
def card(t, z, col, w, h): k = Ink(w, h); from PIL import ImageFont; f = ImageFont.truetype(FONT, z * 3); b = f.getbbox(t, anchor='ls'); k.text(w / 2 - (b[0] + b[2]) / 6, h / 2 - (b[1] + b[3]) / 6, t, z, col); return k   # one word centred on its own card
def T(*lines, col=WH, z=110, under=None, gap=1.02):
    """lettering block: lines are strings or (string, colour, size)"""
    L = [(l, col, z) if isinstance(l, str) else l for l in lines]; w = int(max(wid(s, q) for s, _, q in L)) + 60; h = int(sum(q * gap for _, _, q in L)) + 60; k = Ink(w, h); y = 0
    for s, c, q in L: y += q * gap; k.text(22, y - q * .08, s, q, c)
    if under: k.line([(20, y + 24), (w * .5, y + 16), (w - 34, y + 26)], under, 9)
    return k
def tag(k, x, y, w, h, t=None, size=86, hole=True):
    k.line([(x, y + h / 2), (x + 48, y), (x + w, y), (x + w, y + h), (x + 48, y + h)], WH, 7, close=True)
    if hole: k.line(arc(x + 42, y + h / 2, 9, 9), WH, 5)
    if t: k.text(x + 74, y + h * .5 + size * .33, t, size)
def shop(k, x, y, s=1., c=WH, w=6): k.line([(x, y), (x + 100 * s, y), (x + 92 * s, y + 24 * s), (x + 8 * s, y + 24 * s)], c, w, close=True); k.line([(x + 8 * s, y + 24 * s), (x + 8 * s, y + 84 * s), (x + 92 * s, y + 84 * s), (x + 92 * s, y + 24 * s)], c, w); k.line([(x + 56 * s, y + 84 * s), (x + 56 * s, y + 44 * s), (x + 78 * s, y + 44 * s), (x + 78 * s, y + 84 * s)], c, w * .8)
def phone(k, x, y, s=1., c=WH): k.line(rect(x, y, 120 * s, 220 * s), c, 8, close=True); k.line(rect(x + 14 * s, y + 26 * s, 92 * s, 150 * s), c, 5, close=True); k.line([(x + 44 * s, y + 198 * s), (x + 76 * s, y + 198 * s)], c, 6)
def d_target(): k = Ink(470, 470); [k.line(arc(220, 240, r, r, -90, 280), WH if r > 60 else RED, 9) for r in (190, 125, 55)]; k.line([(440, 30), (232, 228)], GRN, 11); k.line([(276, 216), (230, 230), (246, 184)], GRN, 11); return k
def d_search(t, z=70):
    w = int(wid(t, z)) + 190; k = Ink(max(560, w), 170); W = max(560, w); k.line([(40, 24), (W - 40, 24), (W - 14, 76), (W - 40, 130), (40, 130), (14, 76)], WH, 8, close=True); k.line(arc(66, 70, 19, 19), WH, 7); k.line([(80, 84), (98, 104)], WH, 8); k.text(120, 102, t, z); return k
def d_pins():
    k = Ink(520, 420); k.line([(20, 90), (180, 40), (340, 90), (500, 40), (500, 360), (340, 400), (180, 360), (20, 400)], WH, 8, close=True); k.line([(180, 44), (180, 356)], WH, 5); k.line([(340, 92), (340, 396)], WH, 5)
    for x, y in ((100, 200), (250, 150), (265, 290), (420, 190), (410, 320), (90, 330)): k.line([(x, y + 34), (x - 19, y - 4), (x, y - 26), (x + 19, y - 4)], GRN, 7, close=True)
    return k
def d_phone(): k = Ink(300, 270); phone(k, 90, 24); [k.line([(150 + a * 84, 90), (150 + a * 112, 66)], GRN, 8) or k.line([(150 + a * 86, 126), (150 + a * 124, 124)], GRN, 8) for a in (-1, 1)]; return k
def d_tally(n):
    k = Ink(560, 60 + 150 * math.ceil(n / 20)); 
    for g in range(n // 5):
        x, y = 30 + (g % 4) * 132, 30 + (g // 4) * 148; [k.line([(x + i * 24, y), (x + i * 24 + 3, y + 104)], WH, 7, speed=1.6) for i in range(4)]; k.line([(x - 12, y + 84), (x + 92, y + 22)], GRN, 8, speed=1.6)
    return k
def d_page(): k = Ink(380, 470); k.line([(30, 24), (270, 24), (346, 100), (346, 440), (30, 440)], WH, 8, close=True); k.line([(270, 24), (270, 100), (346, 100)], WH, 7); [k.line([(76, y), (300 - (y % 3) * 24, y)], GRN if y == 170 else WH, 8) for y in (170, 226, 282, 338, 392)]; return k
def d_wheel(): k = Ink(440, 420); k.line(arc(210, 215, 165, 165, -90, 280), WH, 11); k.line(arc(210, 215, 34, 34), WH, 9); [k.line([(210 + 36 * math.cos(a), 215 + 36 * math.sin(a)), (210 + 160 * math.cos(a), 215 + 160 * math.sin(a))], WH, 7) for a in (i * math.pi / 4 for i in range(8))]; [k.line([(210 + 190 * math.cos(a), 215 + 190 * math.sin(a)), (210 + 222 * math.cos(a), 215 + 222 * math.sin(a))], RED, 8) for a in (-.9, -.5, -.1)]; return k
def d_months():
    k = Ink(560, 230)
    for i in range(3): x = 20 + i * 180; k.line(rect(x, 40, 150, 160), WH, 8, close=True); k.line([(x, 84), (x + 150, 84)], WH, 7); k.line([(x + 40, 22), (x + 40, 56)], WH, 8); k.line([(x + 110, 22), (x + 110, 56)], WH, 8); cross(k, x + 75, 142, 36, 8)
    return k
def d_sheet():
    k = Ink(600, 420); k.line(rect(20, 20, 550, 370), WH, 8, close=True); [k.line([(20, y), (570, y)], WH, 6) for y in (98, 171, 244, 317)]; k.line([(290, 20), (290, 390)], WH, 6)
    for i, t in enumerate(('NAME', 'NUMBER', 'EMAIL', 'COMPANY')): k.text(44, 160 + i * 73 - (0 if i else 0), t, 56, GRN)
    return k
def d_door(op):
    k = Ink(230, 360); k.line([(24, 340), (24, 24), (200, 24), (200, 340)], WH, 9)
    if op: k.line([(24, 24), (120, 62), (120, 352), (24, 340)], GRN, 9, close=True); k.line(arc(100, 200, 6, 6), GRN, 7)
    else: k.line([(24, 340), (200, 340)], WH, 9); k.line(arc(172, 190, 7, 7), WH, 7)
    return k
def d_mail(): k = Ink(560, 360); k.line(rect(24, 24, 500, 300), WH, 9, close=True); k.line([(24, 24), (274, 190), (524, 24)], WH, 8); return k
def d_shops():
    k = Ink(580, 430); [shop(k, 24 + (i % 4) * 138, 20 + (i // 4) * 138, 1.08) for i in range(12)]; return k
def d_picture(): k = Ink(560, 400); k.line(rect(20, 20, 510, 350), WH, 10, close=True); k.line(rect(48, 48, 454, 294), WH, 5, close=True); k.line([(60, 330), (190, 170), (280, 270), (370, 190), (490, 330)], GRN, 9); k.line(arc(400, 116, 34, 34), GRN, 8); return k
def d_bar(parts, w=540, h=120):
    k = Ink(w + 60, h + 60); x = 24
    for f, c, fill in parts:
        u = w * f; 
        if fill: k.hatch(rect(x, 24, u, h), c, -28, 16, 11)
        k.line(rect(x, 24, u, h), WH, 8, close=True); x += u
    return k
def d_strips(n, green):
    k = Ink(600, 300); k.line([(10, 30), (150, 58), (300, 66), (450, 58), (590, 30)], WH, 8)
    for i in range(n):
        x = 26 + i * 57; u = (x + 18 - 300) / 290; y = 34 + 32 * (1 - u * u)
        if green: k.hatch(rect(x, y, 38, 170), GRN, -28, 13, 9)
        k.line(rect(x, y, 38, 170), WH, 6, close=True)
    return k
def d_tag(t=None): k = Ink(560, 250); tag(k, 20, 30, 510, 180, t, 90); return k
def d_x(w, h): k = Ink(w, h); k.line([(20, 20), (w - 20, h - 24)], RED, 14); k.line([(w - 26, 18), (18, h - 20)], RED, 14); return k
def d_strike(w): k = Ink(w, 70); k.line([(10, 40), (w * .5, 28), (w - 12, 42)], RED, 14); return k
def d_tick(): k = Ink(330, 260); k.line([(30, 140), (110, 220), (290, 40)], GRN, 19, .25); return k
def d_eq(): k = Ink(620, 150); k.text(20, 116, '2 + 2 = 4', 150); return k
def d_money(n): k = Ink(560, 170); [(k.line(arc(90 + i * 120, 84, 48, 48), GRN, 8), k.text(90 + i * 120 - 17, 108, '$', 72, GRN)) for i in range(n)]; return k
def d_sig(): k = Ink(600, 200); k.line([(20, 160), (120, 60), (180, 150), (260, 70), (330, 150), (430, 90), (570, 140)], GRN, 10); return k
def d_shop(): k = Ink(330, 300); shop(k, 16, 20, 2.95, WH, 9); return k
A = dict(
 seller=lambda: T('THE SELLER', z=128, under=GRN), target=d_target, everyone=lambda: T('EVERYONE ELSE', 'IS EASY', z=92), tyres=lambda: T('KICKING TYRES', z=104), ready=lambda: T('READY TO SELL', col=GRN, z=112, under=GRN), strike6=lambda: d_strike(620), strike4=lambda: d_strike(440),
 free=lambda: T('THE FREE WAY', z=116, under=GRN), search1=lambda: d_search('CLINIC NEAR ME'), pins=d_pins, k1=lambda: T('1,000', ('CLINICS', WH, 100), z=230, col=GRN), li=lambda: T('LINKEDIN', z=130), s_dir=lambda: d_search('JOSH LI, DIRECTOR', 60), s_own=lambda: d_search('JOSH LI, OWNER', 60), s_fou=lambda: d_search('JOSH LI, FOUNDER', 60),
 phone=d_phone, callco=lambda: T('CALL THE', 'COMPANY', z=122), boss=lambda: T('IS THE', 'OWNER IN?', z=122), tally=lambda: d_tally(40), hundreds=lambda: T('HUNDREDS', 'OF CALLS', z=118), page=d_page, script=lambda: T('A SCRIPT IS', 'A GUIDE', z=112), 
 budget=lambda: T('SMALL', 'BUDGET', z=130, under=GRN), dom=lambda: T('WEBSITE', '+ OWNER NAME', z=96), mailnum=lambda: T('= EMAIL', '+ NUMBER', col=GRN, z=112), apollo=lambda: T('APOLLO', z=160, under=GRN), num=lambda: T('GET THE', ('NUMBER', GRN, 150), z=112), wheel=d_wheel, grease=lambda: T('GETS THE', 'GREASE', z=122),
 c10=lambda: T(('10', RED, 280), ('CALLS', WH, 120)), c1000=lambda: T(('1,000', GRN, 230), ('CALLS', WH, 120)), once=lambda: T('ONLY ONCE', z=110, col=RED), volume=lambda: T('VOLUME', z=170), quality=lambda: T('QUALITY', z=170, col=GRN), plus=lambda: T('+', z=200), lock=lambda: T('290 DAYS', ('OF LOCKDOWN', WH, 88), z=150), still=lambda: T('STILL WENT', 'OUT', z=122, col=GRN),
 seven=lambda: T(('7 TO 17', WH, 200), ('TIMES', WH, 120), under=GRN), months=d_months, ghosted=lambda: T('GHOSTED', z=150), picked=lambda: T('THEN HE', 'PICKED UP', z=122, col=GRN), sheet=d_sheet, nego=lambda: T('NOW,', 'NEGOTIATE', z=132, under=GRN), auto=lambda: T('LET AI', 'SORT IT', z=128, col=GRN),
 ever=lambda: T('HAVE YOU EVER', 'THOUGHT ABOUT', z=88), selling=lambda: T('SELLING YOUR', 'BUSINESS?', z=98, col=GRN), yes=lambda: T('YES', z=260, col=GRN), no=lambda: T('NO', z=260), tick=d_tick, x3=lambda: d_x(360, 300), convince=lambda: T('CONVINCE', z=140), strike5=lambda: d_strike(560), rule1=lambda: T('RULE 1', z=100, col=GRN), rule2=lambda: T('RULE 2', z=100, col=GRN), direct=lambda: T('BE DIRECT', z=136),
 mail=d_mail, well=lambda: T("HOPE YOU'VE", 'BEEN WELL', z=76), x5=lambda: d_x(520, 320), ask=lambda: T('JUST ASK', z=150, col=GRN), hi=lambda: T('AM I SPEAKING', 'WITH...', z=88), doorc=lambda: d_door(0), dooro=lambda: d_door(1), shops=d_shops, millions=lambda: T('MILLIONS', ('OF OWNERS', WH, 108), z=150, col=GRN), ages=lambda: T('50, 60, 70', ('YEARS OLD', WH, 100), z=140), retire=lambda: T('READY TO', 'RETIRE', z=128, col=GRN), picture=d_picture, 
 fail=lambda: T('FAILING', 'BUSINESS', z=122), howmuch=lambda: T('HOW MUCH DO', 'YOU WANT?', z=94), offering=lambda: T('WHAT ARE YOU', 'OFFERING?', z=92), x35=lambda: T(('3 TO 5X', GRN, 190), ('EBITDA', WH, 130)), ebitda=lambda: T(('$500K', WH, 170), ('EBITDA', WH, 100)), m15=lambda: T(('$1.5M', GRN, 150), ('TO $2.5M', GRN, 150)), none=lambda: T(('$0', GRN, 280), ('OF YOUR OWN', WH, 92)), eq=d_eq, bw=lambda: T('BLACK AND', 'WHITE', z=126),
 want=lambda: T('WANTS', ('$10M', WH, 220), z=100), worth=lambda: T('WORTH', ('$500K', RED, 190), z=100), tag=lambda: d_tag('YOUR PRICE'), xtag=lambda: d_x(520, 300), stripsw=lambda: d_strips(10, 0), stripsg=lambda: d_strips(10, 1), overtime=lambda: T('PAID OVER TIME', z=88), above=lambda: T('ABOVE', 'MARKET PRICE', z=100, col=GRN), brag=lambda: T('BRAGGING', 'RIGHTS', z=122), x10=lambda: T('10X', z=280, col=GRN),
 dream=lambda: T('YOUR DREAM', 'PRICE', z=112), deal=lambda: T(('$10M', WH, 220), ('OVER 10 YEARS', WH, 84)), y1=lambda: T(('$1M', GRN, 220), ('EVERY YEAR', WH, 100)), profit=lambda: T('$1.5M PROFIT', z=96), bar3=lambda: d_bar([(2 / 3, GRN, 1), (1 / 3, WH, 0)]), split=lambda: T('$1M SELLER', z=74, col=GRN), left=lambda: T('$500K LEFT', z=96), h10m=lambda: card('$10M', 190, GRN, 480, 202), h100k=lambda: card('$100K', 84, WH, 230, 230), **{f'y{i:02d}': (lambda i=i: card(str(i), 120, WH, 150, 150)) for i in range(1, 11)}, y1s=lambda: T(('$1M A YEAR', GRN, 104), ('TO THE SELLER', WH, 84)), ex=lambda: T('EXAMPLE', z=56), mv=lambda: T('MARKET VALUE', ('$6-7M', WH, 200), z=84), vs=lambda: T('YOUR OFFER', ('$10M', GRN, 220), z=84), bar5=lambda: d_bar([(.5, WH, 1), (.5, WH, 0)]), upf=lambda: T('40-60%', ('UP FRONT', WH, 80), z=110), 
 n23=lambda: T(('23,000', WH, 210), ('CLINICS', WH, 110)), n150=lambda: T('I ONLY NEED', ('150', GRN, 280), z=88), shop=d_shop, easy=lambda: T('KEEP IT', 'SIMPLE', z=140, under=GRN), money4=lambda: d_money(4), contact=lambda: T('CONTACT', z=150), negotiate=lambda: T('NEGOTIATE', z=140, col=GRN))
def one(a): n, out = a; return n, A[n]().save(f'{out}/{n}')
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); pick = sys.argv[2:] or list(A)
    with ProcessPoolExecutor(3) as p: m = dict(p.map(one, [(n, out) for n in pick]))
    f = out + '/ink.json'; old = json.load(open(f)) if os.path.exists(f) else {}; json.dump({**old, **m}, open(f, 'w')); print(len(m), 'drawings')
