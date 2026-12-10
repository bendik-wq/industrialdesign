"""Post visuals v2: the minimal EXM-style chart look (light grey gradient, small bold title, thin axes, logos, lots of air). No faces.
Run: python3 posts_v2.py  ->  out/x_post_visuals_v2/NN-*.png"""
import os, subprocess, math, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'out', 'x_carousel')
OUT = os.path.join(HERE, '..', '..', 'out', 'x_post_visuals_v2'); os.makedirs(OUT, exist_ok=True)
if not os.path.exists(os.path.join(OUT, 'assets')):
    shutil.copytree(os.path.join(SRC, 'assets'), os.path.join(OUT, 'assets'))
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800;900'
         '&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap">')
INK, MUTE, LINE = '#111318', '#8E939C', '#E3E5E9'
G, R, B, Y = '#1F9D55', '#E5484D', '#3E63DD', '#E5A000'
W = H = 1500
pages = []


def page(name, css, body):
    html = (f'<!doctype html><meta charset="utf-8">{FONTS}<style>*{{box-sizing:border-box}}'
            f'body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased;'
            f'background:linear-gradient(180deg,#FFFFFF 0%,#F6F6F7 55%,#E4E4E7 100%);color:{INK}}}'
            f'h1{{position:absolute;left:90px;right:90px;top:84px;margin:0;font:800 54px/1.08 "Inter Tight";letter-spacing:-1.6px}}'
            f'.sub{{position:absolute;left:92px;top:{84 + 66}px;font:500 24px Inter;color:{MUTE}}}'
            f'.hd{{position:absolute;right:90px;bottom:58px;font:600 22px Inter;color:#A3A7AF}}'
            f'.lg{{display:block;object-fit:contain;border-radius:16px;background:#fff;box-shadow:0 0 0 1.5px rgba(0,0,0,.06),0 6px 16px rgba(0,0,0,.05)}}'
            f'.sq{{display:inline-block;width:14px;height:14px;border-radius:3px;flex:none}}{css}</style>{body}<div class="hd">@thejoshli</div>')
    open(os.path.join(OUT, name + '.html'), 'w').write(html)
    pages.append(f'{name} {W} {H} 1.6')


def logo(k, s=64):
    return f'<img class="lg" src="assets/logos/{k}.png" style="width:{s}px;height:{s}px">'


def arrows(x0, y0, x1, y1, cx, cy):
    return (f'<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>'
            f'<line x1="{x0}" y1="{cy}" x2="{x1}" y2="{cy}" stroke="{INK}" stroke-width="2" marker-start="url(#a)" marker-end="url(#a)"/>'
            f'<line x1="{cx}" y1="{y0}" x2="{cx}" y2="{y1}" stroke="{INK}" stroke-width="2" marker-start="url(#a)" marker-end="url(#a)"/></svg>')


# 01 · my first deal, spec sheet --------------------------------------------------------------
spec = [('Deposit', '$0'), ('Seller finance', '100%'), ('Interest', '4%'), ('Term', '7 years'), ('Payment holiday', '9 months'),
        ('Personal guarantee', 'None'), ('Security', 'None'), ('Bond', 'None, rent in arrears')]
rows = ''.join(f'<div class="r"><span>{k}</span><b>{v}</b></div>' for k, v in spec)
page('01-first-deal', f'''
.card{{position:absolute;left:90px;right:90px;top:250px;display:grid;grid-template-columns:1fr 1.15fr;gap:70px}}
.hero .k{{font:700 22px Inter;color:{MUTE};letter-spacing:2px;text-transform:uppercase}}
.hero .v{{font:900 230px/0.9 "Inter Tight";letter-spacing:-10px;margin-top:20px}}
.hero .v2{{font:900 120px/1 "Inter Tight";letter-spacing:-5px;color:{G};margin-top:60px}}
.hero .c{{font:600 26px Inter;color:#4B5058;margin-top:12px}}
.r{{display:flex;justify-content:space-between;align-items:baseline;border-top:1.5px solid {LINE};padding:44px 0;font:500 32px Inter}}
.r span{{color:#4B5058}}.r b{{font:800 32px "Inter Tight"}}
.ft{{position:absolute;left:92px;bottom:58px;font:500 22px Inter;color:{MUTE}}}''',
     f'''<h1>My first acquisition, line by line</h1><div class="sub">Physio clinic, Melbourne · Sept 2022 · age 25</div>
<div class="card"><div class="hero"><div class="k">My money in</div><div class="v">$0</div><div class="k" style="margin-top:80px">Cash out, year one</div>
<div class="v2">$150K</div><div class="c">and the business doubled in 12 months</div></div><div>{rows}</div></div>''')

# 02 · two ways to buy, comparison -------------------------------------------------------------
cmp = [('Bank funds', '80–90%', '0%'), ('Your cash in', 'The rest', '$0'), ('Personal guarantee', 'Your house', 'None'),
       ('Security', 'Everything', 'None'), ('Interest', '8–12%', '4%'), ('First payment', 'Month 1', 'Month 10')]
tr = ''.join(f'<div class="tr"><div class="k">{k}</div><div class="a">{a}</div><div class="b">{b}</div></div>' for k, a, b in cmp)
page('02-normie-vs-me', f'''
.tb{{position:absolute;left:90px;right:90px;top:300px}}
.th,.tr{{display:grid;grid-template-columns:1.1fr 1fr 1fr;align-items:center}}
.th div{{font:800 28px "Inter Tight";padding-bottom:22px}}.th .x{{color:{R}}}.th .y{{color:{G}}}
.tr{{border-top:1.5px solid {LINE};height:168px}}.k{{font:500 28px Inter;color:#4B5058}}
.a{{font:800 40px "Inter Tight";color:#B4B8BF;text-decoration:line-through;text-decoration-thickness:2px}}.b{{font:800 40px "Inter Tight"}}''',
     f'''<h1>Buying a $1M business</h1><div class="sub">Same business, same price. Two ways to pay for it.</div>
<div class="tb"><div class="th"><div></div><div class="x">The normie way</div><div class="y">My way</div></div>{tr}</div>''')

# 03 · the capital stack (from Josh's own post) -------------------------------------------------
stack = [('Seller finance', '10–30%', '0–8%', 'No dilution. All my deals so far: 100%.', G),
         ('Vendor rollover', '10–40%', 'Nothing', 'The bank reads it as your equity.', B),
         ('Senior bank debt', '50–70%', '8–12%', 'Covenants, but zero equity given up.', '#9AA0AB'),
         ('Your own savings', 'What they tell you', 'Everything', 'Your cushion for the next three deals.', R)]
rws = ''.join(f'<div class="sr"><span class="sq" style="background:{c};width:18px;height:18px"></span><div class="n">{n}<i>{d}</i></div>'
              f'<div class="p">{p}</div><div class="c">{cst}</div></div>' for n, p, cst, d, c in stack)
page('03-capital-stack', f'''
.bar{{position:absolute;left:90px;right:90px;top:300px;height:90px;border-radius:16px;overflow:hidden;display:flex}}
.bar div{{height:100%;display:flex;align-items:center;justify-content:center;font:800 24px "Inter Tight";color:#fff}}
.hdr,.sr{{display:grid;grid-template-columns:40px 1.6fr .8fr .8fr;align-items:center}}
.tb{{position:absolute;left:90px;right:90px;top:470px}}.hdr{{font:700 20px Inter;color:{MUTE};letter-spacing:1.5px;text-transform:uppercase;padding-bottom:18px}}
.sr{{border-top:1.5px solid {LINE};height:196px}}.n{{font:800 34px "Inter Tight"}}.n i{{display:block;font:500 22px Inter;color:{MUTE};font-style:normal;margin-top:6px}}
.p,.c{{font:800 32px "Inter Tight"}}''',
     f'''<h1>The no-money-down capital stack</h1><div class="sub">Why drain your savings when the seller would finance it?</div>
<div class="bar"><div style="flex:30;background:{G}">Seller 30%</div><div style="flex:30;background:{B}">Rollover 30%</div><div style="flex:40;background:#9AA0AB">Bank 40%</div></div>
<div class="tb"><div class="hdr"><div></div><div>Source</div><div>Share</div><div>Costs</div></div>{rws}</div>''')

# 05 · timeline (no face) ----------------------------------------------------------------------
tl = [('Sept 2022', 'Clinic #1', '$0 down. 100% seller finance.'), ('Year 1', '$150K out', 'Business doubled.'),
      ('Deal 2', 'Clinic #2', '100% seller finance again.'), ('Now', '20% margins', '12 full-time staff.'), ('Next', '$1M+ salaries', 'Next step: 10x that.')]
xs = [140 + i * 305 for i in range(5)]
dots = ''.join(f'<circle cx="{x}" cy="640" r="{18 if i < 4 else 14}" fill="{G if i == 3 else ("#fff" if i == 4 else INK)}" stroke="{INK}" stroke-width="{0 if i < 4 else 3}"/>' for i, x in enumerate(xs))
lab = ''.join(f'<div class="ev" style="left:{x - 130}px;top:{420 if i % 2 == 0 else 700}px"><div class="w">{w}</div><div class="a">{a}</div><div class="b">{b}</div></div>'
              for i, (x, (w, a, b)) in enumerate(zip(xs, tl)))
page('05-timeline', f'''
.ev{{position:absolute;width:260px;text-align:center}}.w{{font:700 20px Inter;color:{MUTE};letter-spacing:1.5px;text-transform:uppercase}}
.a{{font:800 40px "Inter Tight";letter-spacing:-1px;margin-top:8px}}.b{{font:500 22px Inter;color:#4B5058;margin-top:8px}}
.big{{position:absolute;left:90px;right:90px;top:1060px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px}}
.big div{{border-top:1.5px solid {LINE};padding-top:26px}}.big b{{display:block;font:900 76px "Inter Tight";letter-spacing:-3px}}.big span{{font:600 22px Inter;color:{MUTE}}}''',
     f'''<h1>Unemployed to two clinics</h1><div class="sub">No money, no experience, never worked in healthcare.</div>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0"><line x1="140" y1="640" x2="1360" y2="640" stroke="{INK}" stroke-width="3"/>
<line x1="1080" y1="640" x2="1360" y2="640" stroke="#fff" stroke-width="3" stroke-dasharray="10 10"/>{dots}</svg>{lab}
<div class="big"><div><b>2</b><span>clinics</span></div><div><b>20%</b><span>margins</span></div><div><b>$0</b><span>of my own money in</span></div></div>''')

# 06 · multiple bars ---------------------------------------------------------------------------
X0, XW = 400, 920
bx = lambda v: X0 + v / 6 * XW
grid = ''.join(f'<line x1="{bx(v)}" y1="330" x2="{bx(v)}" y2="1130" stroke="{LINE}" stroke-width="2"/>'
               f'<text x="{bx(v)}" y="1172" text-anchor="middle" font-family="Inter" font-weight="600" font-size="22" fill="{MUTE}">{v}x</text>' for v in range(7))
bars = [('Seller\'s ask', 0, 5, '#C9CCD2', '5x'), ('Typical offer', 3, 5, '#8DA2F0', '3–5x'), ('Settled after DD', 0, 3.65, INK, '3.65x')]
bb = ''.join(f'<text x="{X0 - 30}" y="{440 + i * 260}" text-anchor="end" font-family="Inter" font-weight="600" font-size="28" fill="#4B5058">{n}</text>'
             f'<rect x="{bx(a)}" y="{400 + i * 260}" width="{bx(b) - bx(a)}" height="70" rx="10" fill="{c}"/>'
             f'<text x="{bx(b) + 18}" y="{446 + i * 260}" font-family="Inter Tight" font-weight="800" font-size="40" fill="{INK}">{t}</text>' for i, (n, a, b, c, t) in enumerate(bars))
page('06-multiple', '', f'''<h1>Every seller's business is worth 5x.<br>Until due diligence.</h1>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">{grid}{bb}</svg>
<div style="position:absolute;left:92px;bottom:58px;font:500 22px Inter;color:{MUTE}">My last deal, after post-DD adjustments. Price it on what it has actually done.</div>''')

# 07 · banker questions -------------------------------------------------------------------------
qs = [("What's your credit process?", 'Process'), ('Branch based or institutional?', 'Who decides'), ('What DSCR and ICR do you need?', 'Ratios'),
      ('What LVRs do you lend at?', 'Leverage'), ('Any healthcare lending policy?', 'Sector'), ('How fast can you approve?', 'Speed')]
ql = ''.join(f'<div class="q"><span class="n">{i + 1:02d}</span><b>{q}</b><em>{t}</em></div>' for i, (q, t) in enumerate(qs))
page('07-banker-questions', f'''
.ql{{position:absolute;left:90px;right:90px;top:300px}}
.q{{display:grid;grid-template-columns:90px 1fr auto;align-items:center;border-top:1.5px solid {LINE};height:168px}}
.n{{font:700 26px "JetBrains Mono";color:{MUTE}}}.q b{{font:800 40px "Inter Tight";letter-spacing:-.6px}}
.q em{{font:600 20px Inter;font-style:normal;color:#4B5058;background:#fff;border:1.5px solid {LINE};border-radius:999px;padding:8px 18px}}''',
     f'''<h1>Broke people beg banks.<br>I interview them.</h1><div class="ql">{ql}</div>''')

# 08 · the $10M ask ------------------------------------------------------------------------------
page('08-guarantee', f'''
.k{{font:700 20px Inter;color:{MUTE};letter-spacing:1.5px;text-transform:uppercase}}
.row{{position:absolute;left:90px;right:90px;top:300px;display:grid;grid-template-columns:repeat(3,1fr)}}
.row div{{border-left:1.5px solid {LINE};padding-left:30px}}.row div:first-child{{border:0;padding:0}}.row b{{display:block;font:900 100px "Inter Tight";letter-spacing:-4px;margin-top:10px}}
.row span{{font:500 22px Inter;color:#4B5058}}
.trk{{position:absolute;left:90px;right:90px;top:720px;height:110px;border-radius:16px;background:#E9F6EE;overflow:hidden}}
.fill{{position:absolute;left:0;top:0;bottom:0;width:32.5%;background:{INK};display:flex;align-items:center;padding-left:28px;font:800 26px "Inter Tight";color:#fff}}
.rest{{position:absolute;right:28px;top:0;bottom:0;display:flex;align-items:center;font:800 26px "Inter Tight";color:{G}}}
.cov{{position:absolute;left:90px;top:900px;font:900 170px/1 "Inter Tight";letter-spacing:-7px}}.cov span{{font:800 40px "Inter Tight";letter-spacing:-.5px;color:{MUTE};margin-left:16px}}
.q{{position:absolute;left:92px;top:1140px;font:800 44px "Inter Tight";letter-spacing:-1px}}''',
     f'''<h1>Don't sign a sucker's guarantee</h1><div class="sub">How I put the deal to the bank.</div>
<div class="row"><div><div class="k">Loan</div><b>$10M</b><span>what I'm asking for</span></div><div><div class="k">Repayments</div><b>$1.3M</b><span>a year</span></div>
<div><div class="k">Free cash flow</div><b style="color:{G}">$4M</b><span>a year</span></div></div>
<div class="trk"><div class="fill">Repayments $1.3M</div><div class="rest">Free cash flow $4M</div></div>
<div class="cov">3.1x<span>covered</span></div><div class="q">…and you want my personal guarantee?</div>''')

# 09 · DSCR gauge (thin, minimal) -----------------------------------------------------------------
cx, cy, Rr = 750, 1040, 520
def pt(v, r=Rr): return cx - r * math.cos(math.pi * v / 3), cy - r * math.sin(math.pi * v / 3)
def arc(a, b, col, w=46):
    (x0, y0), (x1, y1) = pt(a), pt(b)
    return f'<path d="M{x0:.1f} {y0:.1f} A{Rr} {Rr} 0 0 1 {x1:.1f} {y1:.1f}" stroke="{col}" stroke-width="{w}" fill="none"/>'
ticks = ''.join((lambda p, q: f'<line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}" stroke="{INK}" stroke-width="{3 if v % 5 == 0 else 1.5}"/>')(pt(v / 10, Rr - 40), pt(v / 10, Rr - (70 if v % 5 == 0 else 55))) for v in range(31))
tl_ = ''.join((lambda p: f'<text x="{p[0]:.0f}" y="{p[1] + 10:.0f}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="26" fill="{INK}">{v}x</text>')(pt(v, Rr - 110)) for v in (0, 0.5, 1, 1.5, 2, 2.5, 3))
nx, ny = pt(1.75, Rr - 150)
page('09-dscr', f'''.lab{{position:absolute;font:800 28px "Inter Tight"}}
.f{{position:absolute;left:0;right:0;top:1110px;text-align:center;font:800 40px "Inter Tight";letter-spacing:-.5px}}.f2{{position:absolute;left:0;right:0;top:1170px;text-align:center;font:500 24px Inter;color:{MUTE}}}''',
     f'''<h1>The 2-second test</h1><div class="sub">Does free cash flow cover the debt repayments 1.5x or more?</div>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">{arc(0, 1, '#F3B1B3')}{arc(1, 1.5, '#F5D58A')}{arc(1.5, 3, '#9ED9B4')}{ticks}{tl_}
<line x1="{cx}" y1="{cy}" x2="{nx:.0f}" y2="{ny:.0f}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="20" fill="{INK}"/></svg>
<div class="lab" style="left:110px;top:760px;color:{R}">Can't pay</div><div class="lab" style="left:420px;top:420px;color:#B7791F">Too tight</div>
<div class="lab" style="left:1210px;top:600px;color:{G}">Deal</div>
<div class="f">Free cash flow ÷ debt repayments</div><div class="f2">Under 1.5x, I don't care how sexy the story is. Next.</div>''')

# 10 · adjusted EBITDA waterfall (replaces the meme) ------------------------------------------------
steps = [('Seller\'s "adjusted EBITDA"', 500, 0, INK, '$500K'), ('Practice manager to replace him', -110, 500, R, '−$110K'),
         ('Senior clinician he was covering', -90, 390, R, '−$90K'), ('His admin and bookkeeping', -60, 300, R, '−$60K'), ('What you actually buy', 240, 0, G, '$240K')]
sc = 1.5; base = 1150; cw = 190
col = ''
for i, (n, v, off, c, t) in enumerate(steps):
    x = 120 + i * 260
    top = base - (off + max(v, 0)) * sc if v > 0 else base - off * sc
    h = abs(v) * sc
    col += (f'<rect x="{x}" y="{top:.0f}" width="{cw}" height="{h:.0f}" rx="10" fill="{c}"/>'
            f'<text x="{x + cw / 2}" y="{top - 18:.0f}" text-anchor="middle" font-family="Inter Tight" font-weight="800" font-size="34" fill="{INK}">{t}</text>')
    if 0 < i < len(steps) - 1:
        col += f'<line x1="{x - 70}" y1="{top:.0f}" x2="{x}" y2="{top:.0f}" stroke="{MUTE}" stroke-width="2" stroke-dasharray="6 6"/>'
labs = ''.join(f'<div style="position:absolute;left:{110 + i * 260}px;top:{base + 22}px;width:210px;text-align:center;font:600 21px/1.3 Inter;color:#4B5058">{n}</div>' for i, (n, *_r) in enumerate(steps))
page('10-adjusted-ebitda', '', f'''<h1>Nothing humbles you faster than the seller's "adjusted EBITDA"</h1>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0"><line x1="90" y1="{base}" x2="1410" y2="{base}" stroke="{INK}" stroke-width="2"/>{col}</svg>{labs}
<div style="position:absolute;left:92px;bottom:58px;font:500 22px Inter;color:{MUTE}">Illustrative numbers. The add-backs are the people you'll need to hire to replace him.</div>''')

# 11 · collection vs organism (refined) -------------------------------------------------------------
def house(x, y, c):
    return f'<path d="M{x-26} {y-4} L{x} {y-28} L{x+26} {y-4} V{y+24} H{x-26}Z" fill="{c}"/>'
rnd = random.Random(7)
left = ''.join(house(170 + (i % 3) * 170 + rnd.uniform(-35, 35) + (55 if (i // 3) % 2 else 0), 470 + (i // 3) * 165 + rnd.uniform(-25, 25), '#B4B8BF') for i in range(10))
hx, hy = 1080, 740
pts = [(hx + 300 * math.cos(2 * math.pi * i / 10 - math.pi / 2), hy + 300 * math.sin(2 * math.pi * i / 10 - math.pi / 2)) for i in range(10)]
net = ''.join(f'<line x1="{hx}" y1="{hy}" x2="{x:.0f}" y2="{y:.0f}" stroke="{INK}" stroke-width="1.5"/>' for x, y in pts)
net += ''.join(f'<line x1="{pts[i][0]:.0f}" y1="{pts[i][1]:.0f}" x2="{pts[(i + 1) % 10][0]:.0f}" y2="{pts[(i + 1) % 10][1]:.0f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 6"/>' for i in range(10))
net += ''.join(house(x, y, B) for x, y in pts) + f'<circle cx="{hx}" cy="{hy}" r="64" fill="{INK}"/>'
page('11-collection-vs-organism', f'''
.lab{{position:absolute;top:300px;font:800 34px "Inter Tight"}}.cap{{position:absolute;top:1120px;width:560px}}
.cap b{{display:block;font:800 30px "Inter Tight"}}.cap span{{display:block;font:500 22px Inter;color:{MUTE};margin-top:8px}}''',
     f'''<h1>10 businesses. Two ways to own them.</h1>
<div class="lab" style="left:92px">Collection</div><div class="lab" style="left:790px;color:{B}">Organism</div>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0"><line x1="750" y1="300" x2="750" y2="1220" stroke="{LINE}" stroke-width="2"/>{left}{net}
<text x="{hx}" y="{hy + 8}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="20" fill="#fff">HQ</text></svg>
<div class="cap" style="left:92px"><b>Priced like small businesses</b><span>10 owners' habits, 10 payrolls, 10 systems.</span></div>
<div class="cap" style="left:790px"><b>Priced like a platform</b><span>One payroll, one booking system, shared referrals.</span></div>''')

# 12 · roll-up math (waterfall) -------------------------------------------------------------------
st = [('20 clinics at 4x', 80, 0, '#B4B8BF', '$80M'), ('Combine into one', 0, 0, None, '20 → 1'), ('Sell the platform at 10x', 200, 0, B, '$200M'),
      ('Created by the multiple', 120, 80, G, '$120M')]
sc2 = 3.6; bs = 1150; out = ''
for i, (n, v, off, c, t) in enumerate(st):
    x = 140 + i * 320
    if c:
        out += f'<rect x="{x}" y="{bs - (off + v) * sc2:.0f}" width="220" height="{v * sc2:.0f}" rx="10" fill="{c}"/>'
        out += f'<text x="{x + 110}" y="{bs - (off + v) * sc2 - 20:.0f}" text-anchor="middle" font-family="Inter Tight" font-weight="800" font-size="40" fill="{INK}">{t}</text>'
    else:
        out += f'<text x="{x + 110}" y="{bs - 80 * sc2 - 20:.0f}" text-anchor="middle" font-family="Inter Tight" font-weight="800" font-size="40" fill="{INK}">{t}</text>'
    out += f'<text x="{x + 110}" y="{bs + 46}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="23" fill="#4B5058">{n}</text>'
page('12-rollup-math', '', f'''<h1>How a roll-up makes money without growing</h1><div class="sub">Small businesses sell for 3–5x EBITDA. Platforms sell for 8–12x.</div>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0"><line x1="90" y1="{bs}" x2="1410" y2="{bs}" stroke="{INK}" stroke-width="2"/>{out}</svg>
<div style="position:absolute;left:92px;bottom:58px;font:500 22px Inter;color:{MUTE}">Illustrative, typical multiples.</div>''')

# 13 · tier list (light) ----------------------------------------------------------------------------
TIERS = [('S', '#F28B82', [('usph', 'Physio'), ('imed', 'Radiology'), ('aspen', 'Dental')]),
         ('A', '#FBBC77', [('regis', 'Aged care'), ('homeinstead', 'In-home care'), ('rol', 'Pest control')]),
         ('B', '#FDE08B', [('wso', 'HVAC'), ('sci', 'Funeral homes'), ('citrin', 'Accounting')]),
         ('C', '#B8E2A1', [('mcw', 'Car washes'), ('xpof', 'Gyms'), ('darden', 'Restaurants')]),
         ('F', '#A7C7F2', [('evi', 'Laundromats'), ('canteen', 'Vending'), ('subway', 'Franchises')])]
tt = ''.join(f'<div class="tr"><div class="tl" style="background:{c}">{t}</div>' + ''.join(f'<div class="ti">{logo(k, 76)}<b>{n}</b></div>' for k, n in its) + '</div>' for t, c, its in TIERS)
page('13-tier-list', f'''
.tb{{position:absolute;left:90px;right:90px;top:250px}}
.tr{{display:flex;align-items:center;height:206px;border-top:1.5px solid {LINE}}}.tr:last-child{{border-bottom:1.5px solid {LINE}}}
.tl{{width:120px;height:132px;border-radius:14px;display:grid;place-items:center;font:900 64px "Inter Tight";color:{INK};flex:none;margin-right:40px}}
.ti{{display:flex;align-items:center;gap:20px;width:370px}}.ti b{{font:700 26px Inter}}''',
     f'''<h1>Where I'd buy right now</h1><div class="sub" style="top:150px">My tier list. Logos are well-known names in each industry.</div><div class="tb">{tt}</div>''')

# 14 · pipeline ------------------------------------------------------------------------------------
cols = [('Lost', R, ['$3M deal', 'The seller\'s investor mates played broker']), ('Signed', G, ['New deal', 'Higher price, still $0 out of my pocket']),
        ('Close to signing', B, ['Deal', 'Terms agreed in principle'], ['Deal', 'Terms agreed in principle']),
        ('Warming up', Y, ['Deal', 'Owner thinking about it'], ['Deal', 'Owner thinking about it'])]
kb = ''
for c in cols:
    t, col, *cards = c
    kb += f'<div class="col"><div class="ch"><span class="sq" style="background:{col}"></span>{t}<em>{len(cards)}</em></div>'
    kb += ''.join(f'<div class="cd"><b>{a}</b><span>{b}</span></div>' for a, b in cards) + '</div>'
page('14-pipeline', f'''
.kb{{position:absolute;left:90px;right:90px;top:280px;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}}
.col{{border-top:2px solid {INK};padding-top:22px;min-height:780px}}
.ch{{display:flex;align-items:center;gap:12px;font:800 26px "Inter Tight";margin-bottom:24px}}.ch em{{margin-left:auto;font:600 20px Inter;font-style:normal;color:{MUTE}}}
.cd{{background:#fff;border-radius:14px;padding:34px 24px;margin-bottom:20px;box-shadow:0 0 0 1.5px {LINE}}}.cd b{{font:800 34px "Inter Tight"}}
.cd span{{display:block;font:500 23px/1.4 Inter;color:#4B5058;margin-top:8px}}
.ft{{position:absolute;left:92px;bottom:58px;font:800 30px "Inter Tight"}}''',
     f'''<h1>Never have one deal on the boil</h1><div class="sub">Lost one, signed one, four more in play.</div><div class="kb">{kb}</div>''')

# 15 · where the money comes from (video) -----------------------------------------------------------
order = [('Seller finance', 'The seller lends you the price. My first two deals.', G), ('Industry bankers', 'Bankers who know your sector. Interview them.', B),
         ('Vendor rollover', 'Seller keeps a stake. Counts as your equity.', '#7C8BE8'), ('Working capital loan', 'Covers fees and runway at settlement.', '#9AA0AB'),
         ('Investors', 'Last resort.', R)]
ol = ''.join(f'<div class="o"><span class="n">{i + 1}</span><span class="sq" style="background:{c};width:18px;height:18px"></span><b>{t}</b><i>{d}</i></div>' for i, (t, d, c) in enumerate(order))
page('15-where-the-money-is', f'''
.ol{{position:absolute;left:90px;right:90px;top:300px}}
.o{{display:grid;grid-template-columns:70px 40px 1fr;grid-template-rows:auto auto;align-items:center;border-top:1.5px solid {LINE};padding:48px 0}}
.n{{grid-row:span 2;font:900 54px "Inter Tight";color:#C9CCD2}}.o .sq{{grid-row:span 2}}.o b{{font:800 42px "Inter Tight";letter-spacing:-.6px}}.o i{{font:500 24px Inter;font-style:normal;color:{MUTE};margin-top:6px;grid-column:3}}''',
     f'''<h1>Where the money comes from<br>when you buy a business</h1><div class="ol">{ol}</div>''')

open(os.path.join(OUT, 'list.txt'), 'w').write('\n'.join(pages))
shutil.copy(os.path.join(SRC, 'render2.cjs'), os.path.join(OUT, 'render2.cjs'))
subprocess.run(['node', 'render2.cjs', 'list.txt'], cwd=OUT, check=True)
# 04 keeps the logo quadrant from build.py
shutil.copy(os.path.join(SRC, '2-quadrant.png'), os.path.join(OUT, '04-quadrant.png'))
