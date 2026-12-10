"""Post visuals v3: the dark dotted-map look from the reference ('Famous serial acquirers'): near-black, dot texture,
logos and icons in white rings, thin white leader lines, small bold white labels with grey sub-lines. No faces.
Assets: out/x_carousel/assets (logos, 3D icons, vic.json / au.json dot maps from the d3-geo generator). Gitignored.
Run: python3 posts_v3.py  ->  out/x_post_visuals_v3/NN-*.png"""
import os, subprocess, math, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'out', 'x_carousel')
OUT = os.path.join(HERE, '..', '..', 'out', 'x_post_visuals_v3'); os.makedirs(OUT, exist_ok=True)
if os.path.exists(os.path.join(OUT, 'assets')):
    shutil.rmtree(os.path.join(OUT, 'assets'))
shutil.copytree(os.path.join(SRC, 'assets'), os.path.join(OUT, 'assets'))
A = os.path.join(OUT, 'assets')
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800;900'
         '&family=Inter:wght@500;600;700;800&display=swap">')
W = H = 1500
DOT, DIM, MUTE = '#3A3F4B', '#22262E', '#9AA1AE'
G, R, B, Y = '#3DD68C', '#FF5C5C', '#6E8BFF', '#FFC53D'
LINE = 'rgba(255,255,255,.72)'
pages = []


def page(name, css, body):
    html = (f'<!doctype html><meta charset="utf-8">{FONTS}<style>*{{box-sizing:border-box}}'
            f'body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased;color:#fff;'
            f'background:radial-gradient(circle,#161920 1.7px,transparent 2.2px) 11px 11px/24px 24px,#050608}}'
            f'body:after{{content:"";position:absolute;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 45%,transparent 55%,rgba(5,6,8,.8) 100%)}}'
            f'h1{{position:absolute;left:80px;right:80px;top:70px;margin:0;font:900 66px/1.02 "Inter Tight";letter-spacing:-2.4px;z-index:3}}'
            f'.sub{{position:absolute;left:82px;font:600 25px Inter;color:{MUTE};z-index:3}}'
            f'.hd{{position:absolute;right:70px;bottom:50px;font:800 30px "Inter Tight";color:#C9CED8;z-index:3}}'
            f'.ft{{position:absolute;left:82px;bottom:56px;font:600 20px Inter;color:#6B7180;z-index:3;max-width:1000px}}'
            f'svg.f{{position:absolute;left:0;top:0;z-index:1}}'
            f'.rg{{display:block;flex:none;border-radius:50%;object-fit:contain;background:#fff;box-shadow:0 0 0 4px #fff}}'
            f'.ri{{flex:none;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 35% 30%,#2A303C,#0B0E14 75%);box-shadow:0 0 0 3.5px #fff}}'
            f'.ri img{{object-fit:contain}}'
            f'.rm{{flex:none;border-radius:50%;display:grid;place-items:center;font-family:"Inter Tight";font-weight:900;box-shadow:0 0 0 4px #fff}}'
            f'.lb{{position:absolute;display:flex;align-items:center;gap:18px;z-index:2}}.lb.r{{flex-direction:row-reverse;text-align:right}}'
            f'.lb b{{display:block;font:800 30px/1.1 "Inter Tight";letter-spacing:-.4px;white-space:nowrap}}'
            f'.lb span{{display:block;font:600 21px Inter;color:{MUTE};margin-top:4px;white-space:nowrap}}'
            f'.pill{{background:rgba(5,6,8,.88);padding:8px 26px 8px 8px;border-radius:70px}}.pill.r{{padding:8px 8px 8px 26px}}'
            f'{css}</style>{body}<div class="hd">@thejoshli</div>')
    open(os.path.join(OUT, name + '.html'), 'w').write(html)
    pages.append(f'{name} {W} {H} 1.6')


def rlogo(k, s=84):
    return f'<img class="rg" src="assets/logos/{k}.png" style="width:{s}px;height:{s}px">'


def ricon(ic, s=84):
    return f'<div class="ri" style="width:{s}px;height:{s}px"><img src="assets/{ic}.png" style="width:{s * .74}px;height:{s * .74}px"></div>'


def rmono(t, bg, fg, s=84, fs=None, ring='#fff'):
    return f'<div class="rm" style="width:{s}px;height:{s}px;background:{bg};color:{fg};font-size:{fs or s * .32}px;box-shadow:0 0 0 4px {ring}">{t}</div>'


def lab(x, y, ring, b, sp='', right=False, pill=False, s=84):
    """Label whose ring centre sits at (x, y)."""
    cls = 'lb' + (' r' if right else '') + (' pill' if pill else '') + (' r' if pill and right else '')
    pad = 8 if pill else 0
    pos = f'right:{W - x - s / 2 - pad}px' if right else f'left:{x - s / 2 - pad}px'
    return f'<div class="{cls}" style="{pos};top:{y - s / 2 - pad}px">{ring}<div><b>{b}</b>{f"<span>{sp}</span>" if sp else ""}</div></div>'


def ln(x1, y1, x2, y2, pin=True, col=LINE, w=2):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"/>'
            + (f'<circle cx="{x2}" cy="{y2}" r="7" fill="#fff"/>' if pin else ''))


def svg(inner):
    return f'<svg class="f" width="{W}" height="{H}">{inner}</svg>'


def c(x, y, r, fill, extra=''):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {extra}/>'


def t(x, y, s, txt, fill=MUTE, anchor='middle', weight=700, fam='Inter'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-weight="{weight}" font-size="{s}" fill="{fill}">{txt}</text>'


# 01 · first deal on a dotted Melbourne map -----------------------------------------------------
vic = json.load(open(os.path.join(A, 'se.json')))
mx, my = vic['c']['melton']; cx_, cy_ = vic['c']['melbourne']
d = ''
for x, y in vic['pts']:
    dist = math.hypot(x - mx, y - my)
    col = '#8A92A5' if dist < 45 else ('#5A6172' if dist < 110 else DOT)
    d += c(x, y, 4.6, col)
au = json.load(open(os.path.join(A, 'au.json')))
ins_s, ix, iy = .2, 70, 1090
ins = ''.join(c(ix + x * ins_s - 40, iy + y * ins_s - 60, 1.9, '#4A505E') for x, y in au['pts'])
amx, amy = ix + au['c']['melbourne'][0] * ins_s - 40, iy + au['c']['melbourne'][1] * ins_s - 60
ins += f'<rect x="{amx - 9}" y="{amy - 9}" width="18" height="18" fill="none" stroke="#fff" stroke-width="2"/>'
CALL = [  # icon, bold, sub, ring centre, right-aligned
    ('physio', 'Physio clinic, Melton', 'bought Sept 2022, age 25', (470, 520), True),
    ('cash', '$0 of my money in', '100% seller finance', (470, 720), True),
    ('stopwatch', '9 months', 'before the first payment', (1010, 470), False),
    ('contract', '7 years at 4%', 'vendor note', (1010, 650), False),
    ('lock', 'No guarantee', 'no security', (1010, 1130), False),
    ('trend', '$150K out', 'in year one', (1010, 1310), False),
]
lines = ''.join(ln(x, y, mx, my, pin=False) for _, _, _, (x, y), _ in CALL)
labels = ''.join(lab(x, y, ricon(ic), b, s_, right=r, pill=True) for ic, b, s_, (x, y), r in CALL)
page('01-first-deal', '''h1{background:linear-gradient(90deg,rgba(5,6,8,.9),rgba(5,6,8,0));padding:6px 0}
.sub{background:rgba(5,6,8,.85);padding:4px 12px 4px 0;color:#C9CED8}
.ins{position:absolute;left:52px;top:1048px;width:330px;height:300px;background:rgba(5,6,8,.92);border-radius:22px;z-index:1}
.city{position:absolute;font:700 20px Inter;color:#C9CED8;z-index:2;background:rgba(5,6,8,.8);padding:4px 10px;border-radius:8px}''',
     f'''<h1>My first acquisition</h1><div class="sub" style="top:150px">Melton, VIC · bought at 25, unemployed, no savings</div>
<div class="ins"></div>{svg(d + ins + lines + f'<circle cx="{mx}" cy="{my}" r="30" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>'
                                     + c(mx, my, 11, '#fff') + c(cx_, cy_, 7, '#9AA1AE'))}
<div class="city" style="left:{cx_ + 14}px;top:{cy_ + 6}px">Melbourne</div>{labels}''')

# 02 · normie way vs my way, two dot waffles ---------------------------------------------------
def waffle(x0, y0, cols, rows, gap, r, colour_of, hollow=()):
    out = ''
    for i in range(cols * rows):
        col, row = i % cols, i // cols
        x, y = x0 + col * gap, y0 + row * gap
        f = colour_of(i)
        out += c(x, y, r, 'none', f'stroke="{f}" stroke-width="2.5"') if i in hollow else c(x, y, r, f)
    return out

gp, rr = 44, 15
lx0, rx0, wy = 150, 860, 400
dots = (waffle(lx0, wy, 10, 10, gp, rr, lambda i: '#5A6070' if i < 85 else R)
        + waffle(rx0, wy, 10, 10, gp, rr, lambda i: G))
cmp = [('bank', 'Bank funds 85%', 'you find the rest', 'handshake', 'Seller funds 100%', '$0 in'),
       ('house', 'Guarantee on your house', 'and security over everything', 'lock', 'No guarantee', 'no security'),
       ('stopwatch', 'Payments from month 1', 'before you know the business', 'stopwatch', 'First payment month 10', '9 month holiday')]
rows = ''.join(lab(lx0 + 15, 1000 + i * 125, ricon(a, 76), b, s_, s=76) + lab(rx0 + 15, 1000 + i * 125, ricon(e, 76), f_, g_, s=76)
               for i, (a, b, s_, e, f_, g_) in enumerate(cmp))
page('02-normie-vs-me', f'''.hh{{position:absolute;top:320px;font:800 30px "Inter Tight";z-index:2}}''',
     f'''<h1>Buying a $1M business</h1><div class="sub" style="top:150px">Same business. Same price. Each dot is 1% of the price.</div>
<div class="hh" style="left:{lx0 - 15}px;color:{R}">The normie way</div><div class="hh" style="left:{rx0 - 15}px;color:{G}">My way</div>
{svg(dots + f'<line x1="750" y1="330" x2="750" y2="1360" stroke="#262A33" stroke-width="2" stroke-dasharray="4 8"/>')}{rows}''')

# 03 · capital stack waffle with leader lines --------------------------------------------------
gp, rr, x0, y0 = 58, 22, 130, 420
order = [(G, 20), (B, 20), ('#8C93A3', 60)]
def stack_col(i):
    k = (i % 10) * 10 + i // 10  # fill column by column so each source is a vertical band
    acc = 0
    for colr, n in order:
        acc += n
        if k < acc:
            return colr
dots = waffle(x0, y0, 10, 10, gp, rr, stack_col)
bands = [(x0 + 1.0 * gp, y0 + 1.0 * gp), (x0 + 3.0 * gp, y0 + 4.0 * gp), (x0 + 7.0 * gp, y0 + 7.0 * gp)]
CALL = [(rmono('1', G, '#05140C', 84, 40), 'Seller finance · 20%', '0–8% · no dilution', (1000, 420)),
        (rmono('2', B, '#060A1E', 84, 40), 'Vendor rollover · 20%', 'costs nothing · bank reads it as equity', (1000, 620)),
        (rmono('3', '#8C93A3', '#0B0D12', 84, 40), 'Senior bank debt · 60%', '8–12% · covenants, zero equity', (1000, 820))]
lines = ''.join(ln(cx, cy, bx, by, pin=True) for (_, _, _, (cx, cy)), (bx, by) in zip(CALL, bands))
labels = ''.join(lab(x, y, rg, b, s_, pill=True) for rg, b, s_, (x, y) in CALL)
labels += lab(1000, 1080, rmono('$0', '#050608', R, 84, 30, ring=R),
              'Your savings · 0%', 'keep it for the next three deals', pill=True)
page('03-capital-stack', '', f'''<h1>The no-money-down<br>capital stack</h1><div class="sub" style="top:230px">Why drain your savings when the seller would finance it?</div>
{svg(dots + lines)}{labels}<div class="ft">Example stack. Typical ranges: seller 10–30%, rollover 10–40%, bank 50–70%.</div>''')

# 04 · franchise vs buying what works: dark quadrant -----------------------------------------
L_, R_, T_, B_ = 110, 1390, 300, 1330
qx, qy = (L_ + R_) / 2, (T_ + B_) / 2
def qp(x, y): return L_ + x * (R_ - L_), B_ - y * (B_ - T_)
qdots = ''.join(c(x, y, 2.2, '#2A2F39') for x in range(L_ + 20, R_, 32) for y in range(T_ + 20, B_, 32))
ax = (f'<defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#fff"/></marker></defs>'
      f'<line x1="{L_}" y1="{qy}" x2="{R_}" y2="{qy}" stroke="#fff" stroke-width="2.5" marker-start="url(#a)" marker-end="url(#a)"/>'
      f'<line x1="{qx}" y1="{T_}" x2="{qx}" y2="{B_}" stroke="#fff" stroke-width="2.5" marker-start="url(#a)" marker-end="url(#a)"/>')
Q = [('l', 'subway', 'Sandwich franchise', 'fitout + royalty', .12, .86), ('l', 'xpof', 'Gym franchise', 'start at $0 members', .30, .73),
     ('l', 'minuteman', 'Print franchise', 'royalty from day one', .12, .61), ('i', 'seedling', 'Startup', 'no customers yet', .30, .58),
     ('i', 'bank', 'Bank-funded buy', '10–20% down + guarantee', .70, .86), ('i', 'shop', 'Buy with savings', 'all your cash in one deal', .88, .70),
     ('i', 'physio', 'Physio clinic', '15 yrs of patients', .64, .34), ('i', 'dental', 'Dental practice', 'owner retiring', .86, .25),
     ('i', 'hvac', 'HVAC company', 'boomer, no successor', .64, .14), ('i', 'pest', 'Pest control', 'recurring contracts', .86, .08)]
items = ''
for kind, k, b, s_, x, y in Q:
    QX, QY = qp(x, y)
    ring = rlogo(k, 78) if kind == 'l' else ricon(k, 78)
    items += f'<div class="it" style="left:{QX}px;top:{QY}px">{ring}<b>{b}</b><i>{s_}</i></div>'
page('04-franchise-vs-buy', f'''
.it{{position:absolute;transform:translate(-50%,-39px);display:flex;flex-direction:column;align-items:center;gap:10px;z-index:2}}
.it b{{font:800 22px "Inter Tight";white-space:nowrap;margin-top:4px}}.it i{{font:600 16px Inter;font-style:normal;color:{MUTE};margin-top:-8px;white-space:nowrap}}
.ax{{position:absolute;font:800 22px "Inter Tight";white-space:nowrap;z-index:2;background:#050608;padding:2px 10px;color:#C9CED8}}
.cn{{position:absolute;font:900 20px Inter;letter-spacing:2px;z-index:2}}''',
     f'''<h1>Stop starting.<br>Buy the thing that already works.</h1>
{svg(qdots + ax)}
<div class="ax" style="left:{qx + 14}px;top:{T_ - 6}px">Lots of your cash in</div><div class="ax" style="left:{qx + 14}px;top:{B_ - 26}px">$0 in</div>
<div class="ax" style="left:{L_ - 10}px;top:{qy + 12}px">Starts at $0 revenue</div><div class="ax" style="right:{W - R_ - 10}px;top:{qy + 12}px">Cash flow on day one</div>
<div class="cn" style="left:{L_ + 10}px;top:{T_ + 10}px;color:{R}">WORST</div><div class="cn" style="right:{W - R_ + 10}px;top:{qy + 50}px;color:{G}">BEST: SELLER FINANCED</div>
{items}<div class="ft" style="bottom:30px">How I see it. Logos are well-known franchise brands.</div>''')

# 05 · timeline with ringed milestones ------------------------------------------------------
ty = 760
track = ''.join(c(x, ty, 4.5 if x < 1250 else 3.5, '#fff' if x < 1250 else '#4A505E') for x in range(110, 1400, 20))
MS = [('physio', 'Sept 2022', 'Clinic #1', '$0 down, 100% seller finance', 170, 'u'),
      ('cash', 'Year one', '$150K out', 'business doubled', 450, 'd'),
      ('handshake', 'Deal 2', 'Clinic #2', '100% seller finance again', 730, 'u'),
      ('trend', 'Now', '20% margins', '12 full-time staff', 1010, 'd'),
      ('briefcase', 'Payroll', '$1M+ a year', 'in salaries', 1290, 'u')]
ms = ''
lines = ''
for ic, w, b, s_, x, ud in MS:
    yy = ty - 230 if ud == 'u' else ty + 230
    lines += ln(x, yy + (42 if ud == 'u' else -42), x, ty, pin=True)
    ms += (f'<div class="ms" style="left:{x}px;top:{yy - 42}px">{ricon(ic, 84)}'
           f'<div class="tx" style="{"bottom:104px" if ud == "u" else "top:104px"}"><em>{w}</em><b>{b}</b><span>{s_}</span></div></div>')
page('05-timeline', f'''
.ms{{position:absolute;transform:translateX(-42px);z-index:2}}.tx{{position:absolute;left:42px;transform:translateX(-50%);text-align:center;width:340px}}
.tx em{{display:block;font:800 18px Inter;font-style:normal;letter-spacing:2px;text-transform:uppercase;color:{G}}}
.tx b{{display:block;font:900 40px "Inter Tight";letter-spacing:-1px;margin-top:6px}}.tx span{{display:block;font:600 21px Inter;color:{MUTE};margin-top:4px}}
.big{{position:absolute;left:80px;right:80px;top:1170px;display:grid;grid-template-columns:repeat(3,1fr);gap:30px;z-index:2}}
.big div{{border-top:2px solid #262A33;padding-top:24px}}.big b{{display:block;font:900 84px "Inter Tight";letter-spacing:-3px}}.big span{{font:600 22px Inter;color:{MUTE}}}''',
     f'''<h1>Unemployed at 25<br>to two clinics</h1>{svg(track + lines)}{ms}
<div class="big"><div><b>2</b><span>clinics</span></div><div><b>20%</b><span>margins</span></div><div><b>$0</b><span>of my own money in</span></div></div>''')

# 06 · multiple as a dot-matrix bar ----------------------------------------------------------
gx, gap, r_ = 150, 24, 8
def dbar(y0, n, colr, start=0, hollow=False):
    o = ''
    for i in range(start, n):
        for j in range(4):
            x, y = gx + i * gap, y0 + j * gap
            o += c(x, y, r_, 'none', f'stroke="{colr}" stroke-width="2"') if hollow else c(x, y, r_, colr)
    return o
y1, y2 = 470, 860
bars = dbar(y1, 50, '#8C93A3') + dbar(y2, 37, '#fff') + dbar(y2, 50, R, start=37, hollow=True)
ticks = ''.join(t(gx + v * 10 * gap - gap / 2, 1080, 22, f'{v}x') + f'<line x1="{gx + v * 10 * gap - gap / 2}" y1="440" x2="{gx + v * 10 * gap - gap / 2}" y2="1050" stroke="#262A33" stroke-width="2" stroke-dasharray="3 7"/>' for v in range(6))
lab_ = (lab(1300, 400, ricon('briefcase', 70), "Seller's ask", '5x · from his forecast', right=True, s=70)
        + lab(1300, 790, ricon('diligence', 70), 'After due diligence', '3.65x · what it actually did', right=True, s=70))
gone = ln(gx + 43 * gap, y2 + 3 * gap + 10, gx + 43 * gap, 1180, pin=False, col=R) + c(gx + 43 * gap, 1180, 7, R)
page('06-multiple', f'''.gone{{position:absolute;left:{gx + 43 * gap - 230}px;top:1200px;width:460px;text-align:center;z-index:2}}
.gone b{{display:block;font:900 54px "Inter Tight";color:{R};letter-spacing:-1.5px}}.gone span{{font:600 21px Inter;color:{MUTE}}}''',
     f'''<h1>Every seller's business is worth 5x.<br>Until due diligence.</h1>{svg(ticks + bars + gone)}{lab_}
<div class="gone"><b>−1.35x</b><span>gone after post-DD adjustments</span></div>
<div class="ft">My last deal. Each column of dots is 0.1x EBITDA.</div>''')

# 07 · interviewing the banks ---------------------------------------------------------------
cx, cy = 750, 860
BANKS = [('CBA', '#FFCC00', '#111', 30), ('W', '#DA1710', '#fff', 44), ('nab', '#C20000', '#fff', 32), ('ANZ', '#007DBA', '#fff', 30)]
bx = [390, 630, 870, 1110]
banks = ''.join(f'<div class="bk" style="left:{x - 50}px;top:290px">{rmono(n, bg, fg, 100, fs)}</div>' for x, (n, bg, fg, fs) in zip(bx, BANKS))
blines = ''.join(f'<path d="M{x} 400 C {x} 600, {cx} 620, {cx} {cy - 70}" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>' for x in bx)
QS = [("What's your credit process?", 'how a yes actually happens', (520, 680), True), ('Branch or institutional?', 'who really decides', (470, 860), True),
      ('Any healthcare lending policy?', 'do they get my sector', (520, 1060), True),
      ('What DSCR and ICR?', 'the ratios you need', (980, 740), False), ('What LVRs?', 'how much you lend', (980, 1000), False)]
qn = ''.join(ln(cx, cy, x, y, pin=False, col='rgba(255,255,255,.55)') for _, _, (x, y), r in QS)
ql = ''.join(lab(x, y, rmono(f'{i + 1}', '#0B0E14', '#fff', 64, 26), q, s_, right=r, s=64) for i, (q, s_, (x, y), r) in enumerate(QS))
ring = f'<circle cx="{cx}" cy="{cy}" r="120" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round"/>'
page('07-banker-questions', f'''.bk{{position:absolute;z-index:2}}.me{{position:absolute;left:{cx - 70}px;top:{cy - 70}px;z-index:2}}
.me + div{{position:absolute;left:{cx - 150}px;width:300px;top:{cy + 86}px;text-align:center;font:800 26px "Inter Tight";z-index:2}}''',
     f'''<h1>Broke people walk into banks and beg.<br>I walk in and interview them.</h1>
{svg(blines + ring + qn)}{banks}<div class="me">{ricon('briefcase', 140)}</div><div>You</div>{ql}
<div class="ft">They hear you talk like that and think: this guy speaks my language.</div>''')

# 08 · the guarantee math: 40 dots = $4M FCF ------------------------------------------------
gp, rr, x0, y0 = 104, 38, 200, 470
dots = ''.join(c(x0 + (i % 10) * gp, y0 + (i // 10) * gp, rr, '#fff' if i < 13 else '#2E6B4C') for i in range(40))
dots += ln(x0 + 1.0 * gp, y0 + 1 * gp + 44, 260, 1010, pin=False) + ln(x0 + 6.5 * gp, y0 + 3 * gp + 44, 980, 1010, pin=False)
page('08-guarantee', f'''.big{{position:absolute;top:1030px;z-index:2}}.big b{{display:block;font:900 92px "Inter Tight";letter-spacing:-3px}}.big span{{font:600 24px Inter;color:{MUTE}}}''',
     f'''<h1>"Don't the banks want<br>a guarantee?"</h1><div class="sub" style="top:236px">I'm asking for $10M. The business does $4M in free cash flow. Each dot is $100K.</div>
{svg(dots)}<div class="big" style="left:150px"><b>$1.3M</b><span>a year to pay back the loan</span></div>
<div class="big" style="left:870px"><b style="color:{G}">$2.7M</b><span>left over, every year</span></div>
<div class="ft" style="font-size:24px;color:#C9CED8;max-width:1150px">And you want my personal guarantee? Don't sign a suckers guarantee on your first deal.</div>''')

# 09 · the 1.5x rule gauge ------------------------------------------------------------------
gx_, gy_, MAXX = 750, 1010, 3.0
gd = ''
for k in range(7):
    rad = 300 + k * 30
    n = int(math.pi * rad / 26)
    for i in range(n + 1):
        a = math.pi * i / n
        v = MAXX * i / n
        colr = R if v < 1.0 else (Y if v < 1.5 else G)
        gd += c(gx_ - rad * math.cos(a), gy_ - rad * math.sin(a), 8.5, colr, 'fill-opacity="%.2f"' % (.35 + .65 * (k / 6)))
for v in [0, 1, 1.5, 2, 3]:
    a = math.pi * v / MAXX
    gd += t(gx_ - 530 * math.cos(a), gy_ - 530 * math.sin(a) + 8, 26, f'{v:g}x', '#C9CED8', weight=800, fam='Inter Tight')
a = math.pi * 1.5 / MAXX
gd += f'<line x1="{gx_}" y1="{gy_}" x2="{gx_ - 270 * math.cos(a)}" y2="{gy_ - 270 * math.sin(a)}" stroke="#fff" stroke-width="6" stroke-linecap="round"/>' + c(gx_, gy_, 18, '#fff')
leg = ''.join(f'<div><span class="sq" style="background:{cl}"></span><b>{b}</b><i>{i_}</i></div>' for cl, b, i_ in
              [(R, 'Under 1x', "can't pay the bank"), (Y, '1x to 1.5x', 'one bad month from trouble'), (G, '1.5x or more', "now we're talking")])
page('09-dscr', f'''.fm{{position:absolute;left:0;right:0;top:250px;text-align:center;font:800 34px "Inter Tight";z-index:2;color:#C9CED8}}.fm b{{color:#fff}}
.leg{{position:absolute;left:80px;right:80px;top:1090px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px;z-index:2}}
.leg div{{border-top:2px solid #262A33;padding-top:22px}}.sq{{display:inline-block;width:18px;height:18px;border-radius:50%;margin-right:12px}}
.leg b{{font:900 36px "Inter Tight"}}.leg i{{display:block;font:600 21px Inter;font-style:normal;color:{MUTE};margin-top:8px}}''',
     f'''<h1>Every deal I look at takes two seconds</h1>
<div class="fm"><b>Free cash flow</b> ÷ <b>debt repayments</b> ≥ <b style="color:{G}">1.5x</b></div>{svg(gd)}<div class="leg">{leg}</div>
<div class="ft">If not, I don't care how sexy the story is. Next.</div>''')

# 10 · adjusted EBITDA dot waterfall ---------------------------------------------------------
cw, gp, rr, base = 6, 26, 9.5, 1180
def col(x0, lo, hi, colr, hollow=False):
    o = ''
    for row in range(lo, hi):
        for k in range(cw):
            x, y = x0 + k * gp, base - row * gp
            o += c(x, y, rr, 'none', f'stroke="{colr}" stroke-width="2"') if hollow else c(x, y, rr, colr)
    return o
xs = [150, 480, 810, 1140]
wf = col(xs[0], 0, 18, '#fff') + col(xs[1], 18, 28, G) + col(xs[2], 0, 28, '#8C93A3') + col(xs[2], 28, 28, R) + col(xs[3], 0, 13, '#fff') + col(xs[3], 13, 28, R, hollow=True)
names = [('What it earned', 'reported EBITDA'), ('+ add-backs', 'incl. the owner'), ('"Adjusted EBITDA"', 'what the seller shows you'), ('After 3 hires', 'to replace him')]
nm = ''.join(f'<div class="nm" style="left:{x - 20}px"><b>{a}</b><span>{b}</span></div>' for x, (a, b) in zip(xs, names))
hires = ''.join(f'<div class="hr" style="left:{xs[3] - 20 + i * 76}px;top:{base - 28 * gp - 100}px">{ricon(ic, 60)}</div>' for i, ic in enumerate(['briefcase', 'accounting', 'physio']))
page('10-adjusted-ebitda', f'''.nm{{position:absolute;top:{base + 40}px;width:300px;z-index:2}}.nm b{{display:block;font:800 26px "Inter Tight"}}.nm span{{font:600 19px Inter;color:{MUTE}}}
.hr{{position:absolute;z-index:2}}''',
     f'''<h1>Nothing humbles you faster than<br>the seller's "adjusted EBITDA"</h1><div class="sub" style="top:236px">when it adds back the three people you'll need to hire to replace him</div>
{svg(wf)}{nm}{hires}<div class="ft" style="bottom:30px">Illustrative. Each dot is the same slice of earnings.</div>''')

# 11 · collection vs organism ---------------------------------------------------------------
def nodes(cx, cy, rad, n=10, rot=0):
    return [(cx + rad * math.cos(rot + 2 * math.pi * i / n), cy + rad * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]
L_n = [(x, y) for row, (y, n) in enumerate([(560, 3), (760, 4), (960, 3)]) for x in [380 - (n - 1) * 95 + k * 190 for k in range(n)]]
R_n = nodes(1100, 820, 260)
net = ''.join(ln(x, y, 1100, 820, pin=False, col='rgba(255,255,255,.55)') for x, y in R_n)
net += ''.join(ln(*R_n[i], *R_n[(i + 1) % 10], pin=False, col='rgba(255,255,255,.3)') for i in range(10))
net += ''.join(ln(*R_n[i], *R_n[(i + 3) % 10], pin=False, col='rgba(255,255,255,.12)') for i in range(10))
nd = ''.join(f'<div class="nd" style="left:{x - 32}px;top:{y - 32}px">{ricon("physio", 64)}</div>' for x, y in L_n + R_n)
hub = f'<div class="nd" style="left:{1100 - 62}px;top:{820 - 62}px">{ricon("cluster", 124)}</div>'
page('11-collection-vs-organism', f'''.nd{{position:absolute;z-index:2}}.hh{{position:absolute;top:340px;z-index:2}}.hh b{{display:block;font:900 40px "Inter Tight"}}.hh span{{font:600 21px Inter;color:{MUTE}}}
.bot{{position:absolute;left:0;right:0;top:1200px;text-align:center;z-index:2;font:900 56px "Inter Tight";letter-spacing:-1.5px}}''',
     f'''<h1>Same revenue.<br>Double the exit.</h1>
<div class="hh" style="left:90px"><b>A collection</b><span>10 payrolls, 10 systems.<br>Small business multiples.</span></div>
<div class="hh" style="left:860px"><b>An organism</b><span>one payroll, one booking system, shared referrals</span></div>
{svg(net + f'<line x1="750" y1="330" x2="750" y2="1180" stroke="#262A33" stroke-width="2" stroke-dasharray="4 8"/>')}{nd}{hub}
<div class="bot" style="font-size:36px;color:#C9CED8">Most rollups die at integration, not acquisition.</div>''')

# 12 · build a board ------------------------------------------------------------------------
cx, cy, rad = 750, 820, 380
SEATS = [('trophy', 'Exited operator', "has done it before"), ('physio', 'Industry veteran', 'knows the sector'), ('bank', 'Banker', 'knows how credit thinks'),
         ('contract', 'Deal lawyer', 'protects the terms'), ('accounting', 'Accountant', 'finds what DD finds'), ('handshake', 'Deal adviser', 'has closed hundreds')]
orbit = f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="2" stroke-dasharray="2 10" stroke-linecap="round"/>'
seats, sl = '', ''
for i, (ic, b, s_) in enumerate(SEATS):
    a = -math.pi / 2 + 2 * math.pi * i / 6
    x, y = cx + rad * math.cos(a), cy + rad * math.sin(a)
    sl += ln(cx, cy, x, y, pin=False, col='rgba(255,255,255,.25)')
    right = math.cos(a) < -0.1
    center = abs(math.cos(a)) <= 0.1
    seats += (f'<div class="st" style="left:{x - 46}px;top:{y - 46}px">{ricon(ic, 92)}</div>'
              f'<div class="sl" style="left:{x + (60 if not right else -360) if not center else x - 150}px;top:{y - 30 if not center else (y - 130 if y < cy else y + 56)}px;'
              f'text-align:{"right" if right else ("center" if center else "left")};width:300px"><b>{b}</b><span>{s_}</span></div>')
page('12-build-a-board', f'''.st{{position:absolute;z-index:2}}.sl{{position:absolute;z-index:2}}.sl b{{display:block;font:800 28px "Inter Tight"}}.sl span{{font:600 20px Inter;color:{MUTE}}}
.me{{position:absolute;left:{cx - 80}px;top:{cy - 80}px;z-index:2;width:160px;height:160px;border-radius:50%;background:#fff;color:#050608;display:grid;place-items:center;font:900 40px "Inter Tight"}}''',
     f'''<h1>BUILD A BOARD.</h1><div class="sub" style="top:150px">Not the funnels. Not the ads. The old heads who've done it before.</div>
{svg(orbit + sl)}<div class="me">YOU</div>{seats}''')

# 13 · tier list, dark ------------------------------------------------------------------------
TIERS = [('S', G, [('usph', 'Physio', 'super fragmented'), ('imed', 'Radiology', ''), ('aspen', 'Dental', '')]),
         ('A', B, [('regis', 'Aged care', ''), ('homeinstead', 'In-home care', ''), (None, 'Allied health', 'anything')]),
         ('✕', R, [('evi', 'Laundromats', 'not on the list lol'), ('canteen', 'Vending', ''), ('subway', 'Franchises', '')])]
tt = ''
for i, (tl, colr, its) in enumerate(TIERS):
    y = 340 + i * 300
    tt += f'<div class="tl" style="top:{y}px;border-color:{colr};color:{colr}">{tl}</div>'
    for j, (k, b, s_) in enumerate(its):
        ring = rlogo(k, 96) if k else ricon('physio', 96)
        tt += lab(400 + j * 360, y + 100, ring, b, s_, s=96)
page('13-tier-list', f'''.tl{{position:absolute;left:80px;width:200px;height:200px;border:3px solid;border-radius:50%;display:grid;place-items:center;font:900 90px "Inter Tight";z-index:2;
background:radial-gradient(circle,rgba(255,255,255,.06),transparent 70%)}}''',
     f'''<h1>Where I'd buy right now</h1><div class="sub" style="top:150px">I know people who've exited or are mid rollup in all of these, including me.</div>
{svg(''.join(f'<line x1="80" y1="{340 + i * 300 + 250}" x2="1420" y2="{340 + i * 300 + 250}" stroke="#262A33" stroke-width="2" stroke-dasharray="4 8"/>' for i in range(2)))}
{tt}<div class="ft" style="bottom:30px">Logos are well-known names in each industry.</div>''')

# 14 · pipeline, dots in columns --------------------------------------------------------------
COLS = [('Lost', R, 1, '$3M · seller\'s mates played broker'), ('Signed', G, 1, 'same week'), ('Close to signing', B, 2, ''), ('Warming up', '#8C93A3', 2, '')]
cxs = [230, 580, 930, 1280]
pl, plb = '', ''
for x, (n, colr, k, s_) in zip(cxs, COLS):
    pl += f'<line x1="{x}" y1="420" x2="{x}" y2="1180" stroke="#262A33" stroke-width="2" stroke-dasharray="4 8"/>'
    for j in range(k):
        y = 640 + j * 260
        hollow = n == 'Lost'
        pl += c(x, y, 95, 'none' if hollow else colr, f'stroke="{colr}" stroke-width="4" stroke-dasharray="{"6 10" if hollow else "0"}"' + ('' if hollow else ' fill-opacity=".14"'))
        pl += ''.join(c(x + dx, y + dy, 5, colr, 'fill-opacity=".9"') for dx in range(-60, 61, 20) for dy in range(-60, 61, 20) if dx * dx + dy * dy <= 3700 and not hollow)
        pl += t(x, y + 12, 34, 'DEAL' if not hollow else '$3M', '#fff', weight=900, fam='Inter Tight')
    plb += f'<div class="ch" style="left:{x - 150}px"><b style="color:{colr}">{n}</b><span>{k} deal{"s" if k > 1 else ""}</span></div>'
    if s_:
        plb += f'<div class="cs" style="left:{x - 150}px;top:770px">{s_}</div>'
pl += f'<path d="M150 1250 H1360" stroke="#fff" stroke-width="2.5" marker-end="url(#a2)"/><defs><marker id="a2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10z" fill="#fff"/></marker></defs>'
page('14-pipeline', f'''.ch{{position:absolute;top:400px;width:300px;text-align:center;z-index:2}}.ch b{{display:block;font:900 34px "Inter Tight"}}.ch span{{font:600 20px Inter;color:{MUTE}}}
.cs{{position:absolute;width:300px;text-align:center;font:600 20px Inter;color:{MUTE};z-index:2}}
.pf{{position:absolute;left:150px;top:1280px;font:700 22px Inter;color:#C9CED8;z-index:2}}''',
     f'''<h1>Never have one deal on the boil</h1><div class="sub" style="top:150px">You'll overpay for the one you're scared to lose.</div>
{svg(pl)}{plb}<div class="pf">Lost one, signed one, four more in play</div>''')

# 15 · where the money comes from: dotted radial --------------------------------------------
cx, cy = 750, 830
SEG = [('Seller finance', 'first call, every deal', G, 0, 120), ('Vendor rollover', 'the seller stays in', B, 120, 200),
       ('Bank debt', 'senior, no guarantee', '#8C93A3', 200, 320), ('Investors', 'last resort', R, 320, 360)]
rd = ''
for k in range(8):
    rad = 250 + k * 26
    n = int(2 * math.pi * rad / 26)
    for i in range(n):
        ang = 360 * i / n
        for nme, s_, colr, a0, a1 in SEG:
            if a0 <= ang < a1:
                gap_ = (ang - a0 < 2.2) or (a1 - ang < 2.2)
                if not gap_:
                    a = math.radians(ang - 90)
                    rd += c(cx + rad * math.cos(a), cy + rad * math.sin(a), 8.5, colr, 'fill-opacity=".%d"' % (45 + k * 7))
POS = [(1180, 470, False), (1180, 1160, False), (320, 1160, True), (320, 470, True)]
lb = ''
for (nme, s_, colr, a0, a1), (x, y, right), num in zip(SEG, POS, range(1, 5)):
    a = math.radians((a0 + a1) / 2 - 90)
    px, py = cx + 452 * math.cos(a), cy + 452 * math.sin(a)
    rd += ln(x + (-50 if not right else 50), y, px, py, pin=True)
    lb += lab(x, y, rmono(str(num), colr, '#050608', 84, 40), nme, s_, right=right, pill=True)
page('15-where-the-money-is', f'''.ct{{position:absolute;left:{cx - 150}px;top:{cy - 70}px;width:300px;text-align:center;z-index:2}}
.ct b{{display:block;font:900 64px "Inter Tight";letter-spacing:-2px}}.ct span{{font:600 20px Inter;color:{MUTE}}}''',
     f'''<h1>Where the money actually comes from<br>when you buy a business</h1>
{svg(rd)}<div class="ct"><b>$0</b><span>of your own money</span></div>{lb}
<div class="ft" style="bottom:30px">In the order I ask. Illustrative split.</div>''')

open(os.path.join(OUT, 'list.txt'), 'w').write('\n'.join(pages))
shutil.copy(os.path.join(SRC, 'render2.cjs'), os.path.join(OUT, 'render2.cjs'))
subprocess.run(['node', 'render2.cjs', 'list.txt'], cwd=OUT, check=True)
