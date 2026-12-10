"""One visual per post in x-josh-voice-dec.md (the ones not covered by build.py's slides).
Run: python3 posts.py  ->  out/x_carousel/post_XX_*.png"""
import os, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'out', 'x_carousel')
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800;900'
         '&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700;800&display=swap">')
H_ = '@thejoshli'
INK = '#0E1116'; MUTE = '#8A909C'; GOLD = '#C9954F'; GRN = '#16A34A'; RED = '#DC2626'
BG = 'background:linear-gradient(180deg,#FFFFFF 0%,#F3F4F6 72%,#E8E9EC 100%);color:#0E1116'
pages = []


def page(name, css, body, w=1500, h=1500, scale=1.6):
    html = (f'<!doctype html><meta charset="utf-8">{FONTS}<style>*{{box-sizing:border-box}}body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;'
            f'position:relative;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased;{BG}}}'
            f'.lg{{display:block;object-fit:contain;flex:none;border-radius:18px;box-shadow:0 0 0 1.5px rgba(0,0,0,.07);background:#fff}}'
            f'.hd{{position:absolute;right:70px;bottom:40px;font:800 26px "Inter Tight"}}'
            f'h1{{position:absolute;left:70px;right:70px;top:64px;margin:0;font:900 70px/1.03 "Inter Tight";letter-spacing:-2.4px}}'
            f'.sub{{position:absolute;left:72px;font:600 26px Inter;color:{MUTE}}}{css}</style>{body}<div class="hd">{H_}</div>')
    open(os.path.join(OUT, name + '.html'), 'w').write(html)
    pages.append(f'{name} {w} {h} {scale}')


def logo(k, s):
    return f'<img class="lg" src="assets/logos/{k}.png" style="width:{s}px;height:{s}px">'


# 01 receipt ----------------------------------------------------------------------------------
rows = [('BUSINESS', 'Physio clinic, Melbourne'), ('DATE', 'Sept 2022'), ('BUYER', 'Josh Li, age 25'), None,
        ('DEPOSIT', '$0.00'), ('SELLER FINANCE', '100%'), ('TERM', '7 yrs @ 4%'), ('PAYMENT HOLIDAY', '9 months'),
        ('PERSONAL GUARANTEE', 'NONE'), ('SECURITY', 'NONE'), ('BOND', 'NONE'), None]
rr = ''.join('<div class="dash"></div>' if r is None else f'<div class="r"><span>{r[0]}</span><b>{r[1]}</b></div>' for r in rows)
bars = ''.join(f'<i style="width:{w}px"></i>' for w in [4, 2, 6, 3, 2, 5, 2, 4, 7, 2, 3, 5, 2, 6, 3, 2, 4, 2, 6, 3, 5, 2, 4, 3, 2, 6, 2, 4, 5, 2, 3, 6, 2, 4])
zig = 'polygon(' + ','.join(f'{i*2.5}% {0 if i % 2 else 14}px' for i in range(41)) + ',100% 100%,0 100%)'
zigb = 'polygon(0 0,100% 0,' + ','.join(f'{100-i*2.5}% calc(100% - {0 if i % 2 else 14}px)' for i in range(41)) + ')'
page('post_01_receipt', f'''
body{{background:radial-gradient(circle at 50% 30%,#F4F1EA,#DCD6CA)}}
.rc{{position:absolute;left:300px;top:110px;width:900px;height:1270px;background:#FFFEFA;padding:70px 70px 0;font-family:'JetBrains Mono',monospace;color:#1B1B1B;
  box-shadow:0 30px 80px rgba(60,40,10,.25);transform:rotate(-1.2deg);clip-path:{zig}}}
.rc:after{{content:'';position:absolute;left:0;right:0;bottom:0;height:30px;background:#FFFEFA}}
.t{{text-align:center;font-weight:800;font-size:46px;letter-spacing:2px}}.t2{{text-align:center;font-size:24px;color:#666;margin-top:8px}}
.r{{display:flex;justify-content:space-between;font-size:31px;margin:20px 0}}.r span{{color:#555}}.r b{{font-weight:800}}
.dash{{border-top:3px dashed #999;margin:26px 0}}
.tot{{display:flex;justify-content:space-between;font-size:34px;font-weight:800;margin-top:10px}}.tot b{{color:{GRN};font-size:46px}}
.bc{{display:flex;gap:4px;height:90px;justify-content:center;margin-top:40px}}.bc i{{display:block;background:#1B1B1B}}
.ty{{text-align:center;font-size:24px;margin-top:18px;letter-spacing:3px}}''',
     f'''<div class="rc"><div class="t">RECEIPT</div><div class="t2">MY FIRST ACQUISITION</div><div class="dash"></div>{rr}
<div class="tot"><span>CASH OUT, YEAR 1</span><b>$150,000</b></div><div class="dash"></div>
<div class="bc">{bars}</div><div class="ty">THANK YOU, COME AGAIN</div></div>''')

# 02 comparison table --------------------------------------------------------------------------
cmp = [('Bank funds', '80–90%', '0%'), ('Your cash in', 'The rest', '$0'), ('Personal guarantee', 'Your house', 'None'),
       ('Security', 'Everything', 'None'), ('First payment', 'Month 1', 'Month 10')]
tr = ''.join(f'<div class="tr"><div class="k">{k}</div><div class="a">✕ {a}</div><div class="b">✓ {b}</div></div>' for k, a, b in cmp)
page('post_02_compare', f'''
.tb{{position:absolute;left:70px;right:70px;top:380px}}
.th,.tr{{display:grid;grid-template-columns:1.05fr 1fr 1fr;align-items:center}}
.th div{{font:900 40px 'Inter Tight';padding:0 0 26px}}.th .x{{color:{RED}}}.th .y{{color:{GRN}}}
.tr{{border-top:2px solid #E1E3E8;height:150px}}.k{{font:600 32px Inter;color:#5A6170}}
.a{{font:800 40px 'Inter Tight';color:{RED}}}.b{{font:800 40px 'Inter Tight';color:{GRN}}}
.foot{{position:absolute;left:72px;bottom:110px;font:800 40px 'Inter Tight'}}''',
     f'''<h1>Buying a $1M business</h1><div class="sub" style="top:200px">Same business. Same price.</div>
<div class="tb"><div class="th"><div></div><div class="x">The normie way</div><div class="y">My way</div></div>{tr}</div>
<div class="foot">Why don't more people do this on their first deal?</div>''')

# 05 timeline ---------------------------------------------------------------------------------
tl = [('Sept 2022', 'Unemployed, 25, no savings.', 'Bought my first clinic. $0 down, 100% seller finance.'),
      ('Year 1', '$150K out.', 'Doubled the business in the first 12 months.'),
      ('Deal 2', 'Clinic number two.', '100% seller finance again.'),
      ('Now', '2 clinics · 20% margins', '12 full-time staff. Over $1M a year in salaries.')]
items = ''.join(f'<div class="it"><div class="dot{" g" if i == 3 else ""}"></div><div class="when">{w}</div><div class="what">{a}</div><div class="det">{b}</div></div>'
                for i, (w, a, b) in enumerate(tl))
page('post_05_timeline', f'''
.av{{position:absolute;right:70px;top:60px;width:150px;height:150px;border-radius:75px;object-fit:cover;box-shadow:0 0 0 6px #fff,0 10px 30px rgba(0,0,0,.15)}}
.line{{position:absolute;left:131px;top:330px;width:6px;height:960px;background:linear-gradient(#D0D4DB,{GOLD})}}
.tl{{position:absolute;left:100px;right:70px;top:300px}}
.it{{position:relative;padding-left:110px;height:250px}}
.dot{{position:absolute;left:12px;top:10px;width:46px;height:46px;border-radius:50%;background:#fff;border:8px solid #9AA0AB}}.dot.g{{border-color:{GOLD};background:{GOLD}}}
.when{{font:800 26px Inter;color:{GOLD};letter-spacing:2px;text-transform:uppercase}}
.what{{font:900 52px 'Inter Tight';letter-spacing:-1.2px;margin-top:6px}}.det{{font:500 30px Inter;color:#5A6170;margin-top:8px}}''',
     f'''<h1>From unemployed<br>to two clinics</h1><img class="av" src="assets/josh_avatar.jpg"><div class="line"></div><div class="tl">{items}</div>''')

# 06 multiple bars ----------------------------------------------------------------------------
bx = lambda v: v / 6 * 1150
page('post_06_multiple', f'''
.ax{{position:absolute;left:250px;top:430px;width:1170px;height:760px}}
.gl{{position:absolute;top:0;bottom:0;border-left:2px dashed #DADDE3}}.gt{{position:absolute;top:780px;font:600 24px Inter;color:{MUTE};transform:translateX(-50%)}}
.row{{position:absolute;left:0;height:150px;display:flex;align-items:center}}
.lab{{position:absolute;left:-200px;width:180px;font:700 28px Inter;color:#5A6170;text-align:right;line-height:1.15}}
.bar{{height:110px;border-radius:20px;display:flex;align-items:center;justify-content:flex-end;padding-right:30px;font:900 52px 'Inter Tight';color:#fff}}
.note{{position:absolute;left:72px;bottom:110px;font:800 38px 'Inter Tight'}}''',
     f'''<h1>Every seller's business is worth 5x.<br>Until due diligence.</h1>
<div class="ax">{''.join(f'<div class="gl" style="left:{bx(v)}px"></div><div class="gt" style="left:{bx(v)}px">{v}x</div>' for v in range(0, 7))}
<div class="row" style="top:40px"><div class="lab">Seller's ask</div><div class="bar" style="width:{bx(5)}px;background:#9AA0AB">5x</div></div>
<div class="row" style="top:300px"><div class="lab">Typical offer</div><div style="margin-left:{bx(3)}px" class="bar" ><span style="display:none"></span></div>
<div class="bar" style="position:absolute;left:{bx(3)}px;width:{bx(2)}px;background:repeating-linear-gradient(135deg,#7DB7FF 0 14px,#5A9BEF 14px 28px)">3–5x</div></div>
<div class="row" style="top:560px"><div class="lab">Settled<br>after DD</div><div class="bar" style="width:{bx(3.65)}px;background:linear-gradient(90deg,#C9954F,#E8C27F)">3.65x</div></div></div>
<div class="note">My last deal. Price it on what it's actually done.</div>''')

# 07 notes app ---------------------------------------------------------------------------------
qs = ["What's your credit process?", 'Branch based or institutional?', 'What DSCR and ICR do you need?', 'What LVRs do you lend at?',
      'Any healthcare lending policy?', 'Who approves it, and how fast?']
qq = ''.join(f'<div class="q"><i></i>{q}</div>' for q in qs)
page('post_07_notes', '''
body{background:#F2F2F7}
.ph{position:absolute;left:290px;top:60px;width:920px;height:1380px;background:#fff;border-radius:70px;box-shadow:0 40px 90px rgba(0,0,0,.18),0 0 0 14px #1C1C1E;overflow:hidden}
.bar{display:flex;justify-content:space-between;padding:40px 60px 0;font:700 30px Inter}
.top{display:flex;justify-content:space-between;padding:40px 50px 10px;color:#E0A100;font:600 34px Inter}
.ttl{padding:30px 60px 0;font:800 68px/1.1 Inter;letter-spacing:-1px}.dt{padding:14px 60px 20px;color:#8E8E93;font:500 26px Inter}
.q{display:flex;align-items:center;gap:34px;padding:44px 60px;font:500 44px Inter;border-top:1px solid #F0F0F0}
.q i{width:44px;height:44px;border-radius:50%;border:3px solid #C7C7CC;flex:none}
.cap{position:absolute;left:0;right:0;bottom:120px;text-align:center;font:800 36px "Inter Tight"}''',
     f'''<div class="ph"><div class="bar"><span>9:41</span><span>●●● ▮</span></div><div class="top"><span>‹ Notes</span><span>⋯</span></div>
<div class="ttl">Questions I ask every banker</div><div class="dt">Broke people beg. I interview.</div>{qq}</div>''')

# 08 the $10M ask -------------------------------------------------------------------------------
page('post_08_guarantee', f'''
.st{{position:absolute;top:330px;left:70px;right:70px;display:grid;grid-template-columns:repeat(3,1fr);gap:30px}}
.c{{background:#fff;border-radius:34px;padding:44px 40px;box-shadow:0 20px 50px rgba(14,17,22,.07),0 0 0 1.5px #E6E8EC}}
.c span{{font:700 24px Inter;color:{MUTE};letter-spacing:1.5px;text-transform:uppercase}}.c b{{display:block;font:900 84px 'Inter Tight';letter-spacing:-3px;margin-top:14px}}
.c i{{font:500 24px Inter;color:#5A6170;font-style:normal}}
.cov{{position:absolute;left:70px;right:70px;top:760px}}.cov .l{{font:700 28px Inter;color:#5A6170;margin-bottom:18px}}
.track{{height:120px;border-radius:24px;background:linear-gradient(90deg,#16A34A,#4ADE80);position:relative;display:flex;align-items:center;justify-content:flex-end;padding-right:36px;font:900 46px 'Inter Tight';color:#fff}}
.pay{{position:absolute;left:0;top:0;bottom:0;width:32.5%;background:#0E1116;border-radius:24px;display:flex;align-items:center;padding-left:30px;font:800 32px 'Inter Tight';color:#fff}}
.big{{position:absolute;left:70px;top:1000px;font:900 150px 'Inter Tight';letter-spacing:-6px;color:{GRN}}}.big small{{font:800 44px 'Inter Tight';color:{INK};letter-spacing:-1px;margin-left:20px}}
.q{{position:absolute;left:72px;bottom:110px;font:900 48px 'Inter Tight';letter-spacing:-1px}}''',
     f'''<h1>Don't sign a sucker's guarantee</h1><div class="sub" style="top:170px">How I put it to the bank.</div>
<div class="st"><div class="c"><span>Loan</span><b>$10M</b><i>what I'm asking for</i></div>
<div class="c"><span>Repayments</span><b>$1.3M</b><i>per year</i></div><div class="c"><span>Free cash flow</span><b>$4M</b><i>per year</i></div></div>
<div class="cov"><div class="l">Free cash flow vs debt repayments</div><div class="track"><div class="pay">$1.3M repayments</div>$4M</div></div>
<div class="big">3.1x<small>covered</small></div><div class="q">…and you want my personal guarantee?</div>''')

# 09 DSCR gauge -------------------------------------------------------------------------------
cx, cy, R = 750, 1060, 560
def arc(a0, a1, col):
    p = lambda v: (cx - R * math.cos(math.pi * v / 3), cy - R * math.sin(math.pi * v / 3))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    return f'<path d="M{x0:.1f} {y0:.1f} A{R} {R} 0 0 1 {x1:.1f} {y1:.1f}" stroke="{col}" stroke-width="110" fill="none"/>'
nv = 1.7; nx, ny = cx - (R - 120) * math.cos(math.pi * nv / 3), cy - (R - 120) * math.sin(math.pi * nv / 3)
lbl = lambda v, t, c: f'<div style="position:absolute;left:{cx - (R + 120) * math.cos(math.pi * v / 3) - 160}px;top:{cy - (R + 120) * math.sin(math.pi * v / 3) - 30}px;width:320px;text-align:center;font:900 38px Inter Tight;color:{c}">{t}</div>'
page('post_09_gauge', f'''
.f{{position:absolute;left:0;right:0;top:1120px;text-align:center;font:800 40px 'Inter Tight'}}.f2{{position:absolute;left:0;right:0;top:1190px;text-align:center;font:600 28px Inter;color:{MUTE}}}
.tick{{position:absolute;font:700 26px Inter;color:{MUTE}}}''',
     f'''<h1>The 2-second test</h1><div class="sub" style="top:170px">Does free cash flow cover the debt repayments 1.5x or more?</div>
<svg width="1500" height="1500" style="position:absolute;left:0;top:0">{arc(0, 1, '#F87171')}{arc(1, 1.5, '#FBBF24')}{arc(1.5, 3, '#4ADE80')}
<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{INK}" stroke-width="18" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="36" fill="{INK}"/></svg>
<div style="position:absolute;left:40px;top:640px;font:900 38px Inter Tight;color:#DC2626;line-height:1.05">Can't<br>pay</div>{lbl(1.25, 'Too tight', '#D97706')}{lbl(2.3, 'Deal', GRN)}
<div class="tick" style="left:{cx - R - 60}px;top:{cy + 20}px">0x</div><div class="tick" style="left:{cx + R + 20}px;top:{cy + 20}px">3x</div>
<div class="f">Free cash flow ÷ debt repayments</div><div class="f2">Under 1.5x, I don't care how sexy the story is. Next.</div>''')

# 10 meme -------------------------------------------------------------------------------------
page('post_10_meme', '''
body{background:#fff}
.t{position:absolute;left:70px;right:70px;top:70px;font:500 46px/1.32 Inter;color:#0F1419}
img{position:absolute;left:150px;top:360px;width:1200px;height:1050px;object-fit:cover;border-radius:24px}''',
     '''<div class="t">nothing humbles you faster than finding out the seller's "adjusted EBITDA" adds back the three people you'll need to hire to replace him</div>
<img src="assets/meme3.jpg">''')

# 11 collection vs organism ---------------------------------------------------------------------
def bld(x, y, s=1.0, c='#9AA0AB'):
    w, h = 70 * s, 60 * s
    return (f'<rect x="{x - w/2:.0f}" y="{y - h/2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="8" fill="{c}"/>'
            f'<path d="M{x - w/2 - 6:.0f} {y - h/2:.0f} L{x:.0f} {y - h/2 - 30*s:.0f} L{x + w/2 + 6:.0f} {y - h/2:.0f}Z" fill="{c}"/>')
import random
rnd = random.Random(4)
left = ''.join(bld(170 + (i % 3) * 200 + rnd.uniform(-40, 40) + (60 if (i // 3) % 2 else 0), 480 + (i // 3) * 170 + rnd.uniform(-30, 30)) for i in range(10))
hx, hy = 1080, 760
pts = [(hx + 330 * math.cos(2 * math.pi * i / 10), hy + 300 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
links = ''.join(f'<line x1="{hx}" y1="{hy}" x2="{x:.0f}" y2="{y:.0f}" stroke="{GOLD}" stroke-width="5"/>' for x, y in pts)
ring = ''.join(f'<line x1="{pts[i][0]:.0f}" y1="{pts[i][1]:.0f}" x2="{pts[(i+1)%10][0]:.0f}" y2="{pts[(i+1)%10][1]:.0f}" stroke="#E8C27F" stroke-width="3"/>' for i in range(10))
right = links + ring + ''.join(bld(x, y, 0.9, '#3B5BDB') for x, y in pts) + f'<circle cx="{hx}" cy="{hy}" r="92" fill="{INK}"/>'
page('post_11_organism', f'''
.lab{{position:absolute;top:300px;font:900 52px 'Inter Tight';letter-spacing:-1px}}.cap{{position:absolute;top:1130px;width:600px;text-align:center}}
.cap b{{display:block;font:800 34px 'Inter Tight'}}.cap span{{display:block;font:600 26px Inter;color:{MUTE};margin-top:8px}}
.hub{{position:absolute;left:{hx - 80}px;top:{hy - 40}px;width:160px;text-align:center;font:800 24px/1.1 Inter;color:#fff}}
.div{{position:absolute;left:749px;top:330px;width:2px;height:900px;background:#DADDE3}}
.ft{{position:absolute;left:72px;bottom:110px;font:800 36px 'Inter Tight'}}''',
     f'''<h1>10 businesses. Two ways to own them.</h1>
<div class="lab" style="left:240px">Collection</div><div class="lab" style="left:950px;color:#3B5BDB">Organism</div><div class="div"></div>
<svg width="1500" height="1500" style="position:absolute;left:0;top:0">{left}{right}</svg><div class="hub">one head office</div>
<div class="cap" style="left:60px"><b>10 separate owners' habits</b><span>Priced like small businesses</span></div>
<div class="cap" style="left:780px"><b>One payroll · one booking system</b><span>Shared referrals · staff move between sites</span></div>
<div class="ft">Same revenue. Double the exit. Rollups die at integration.</div>''')

# 13 tier list --------------------------------------------------------------------------------
TIERS = [('S', '#FF7F7F', [('usph', 'Physio'), ('imed', 'Radiology'), ('aspen', 'Dental')]),
         ('A', '#FFBF7F', [('regis', 'Aged care'), ('homeinstead', 'In-home care'), ('rol', 'Pest control')]),
         ('B', '#FFDF7F', [('wso', 'HVAC'), ('sci', 'Funeral homes'), ('citrin', 'Accounting')]),
         ('C', '#BFFF7F', [('mcw', 'Car washes'), ('xpof', 'Gyms'), ('darden', 'Restaurants')]),
         ('F', '#7FBFFF', [('evi', 'Laundromats'), ('canteen', 'Vending'), ('subway', 'Franchises')])]
tt = ''.join(f'<div class="tr"><div class="tl" style="background:{c}">{t}</div>' + ''.join(f'<div class="ti">{logo(k, 118)}<b>{n}</b></div>' for k, n in its) + '</div>' for t, c, its in TIERS)
page('post_13_tier', f'''
body{{background:#1A1A1F;color:#fff}}h1{{color:#fff}}.hd{{color:#C9CED8}}
.tb{{position:absolute;left:70px;right:70px;top:270px}}
.tr{{display:flex;align-items:center;gap:26px;height:210px;background:#25252B;margin-bottom:12px;border-radius:12px;overflow:hidden}}
.tl{{width:190px;height:100%;display:grid;place-items:center;font:900 96px 'Inter Tight';color:#1A1A1F;flex:none}}
.ti{{display:flex;flex-direction:column;align-items:center;gap:10px;width:300px}}.ti b{{font:700 26px Inter}}
.sub2{{position:absolute;left:72px;bottom:44px;font:600 24px Inter;color:#8A909C}}''',
     f'''<h1>Where I'd buy right now</h1><div class="tb">{tt}</div><div class="sub2">My tier list. Logos are well-known names in each industry.</div>''')

# 14 pipeline kanban ----------------------------------------------------------------------------
cols = [('Lost', RED, ['$3M deal<br><span>Seller\'s investor mates played broker</span>']),
        ('Signed', GRN, ['New deal<br><span>Performing better, so a higher price. Still $0 out of my pocket.</span>']),
        ('Close to signing', '#2563EB', ['Deal<br><span>Terms agreed in principle</span>', 'Deal<br><span>Terms agreed in principle</span>']),
        ('Warming up', '#D97706', ['Deal<br><span>Owner thinking about it</span>', 'Deal<br><span>Owner thinking about it</span>'])]
kb = ''.join(f'<div class="col"><div class="ch"><i style="background:{c}"></i>{t}<em>{len(cs)}</em></div>' +
             ''.join(f'<div class="cd" style="border-left-color:{c}">{x}</div>' for x in cs) + '</div>' for t, c, cs in cols)
page('post_14_pipeline', f'''
.kb{{position:absolute;left:60px;right:60px;top:330px;display:grid;grid-template-columns:repeat(4,1fr);gap:22px}}
.col{{background:#EEF0F3;border-radius:28px;padding:24px;min-height:820px}}
.ch{{display:flex;align-items:center;gap:12px;font:800 28px 'Inter Tight';margin-bottom:22px}}.ch i{{width:18px;height:18px;border-radius:50%}}
.ch em{{margin-left:auto;font:700 22px Inter;font-style:normal;color:{MUTE};background:#fff;border-radius:20px;padding:4px 14px}}
.cd{{background:#fff;border-radius:18px;padding:26px 24px;margin-bottom:18px;border-left:8px solid;font:800 32px 'Inter Tight';box-shadow:0 8px 20px rgba(0,0,0,.05)}}
.cd span{{display:block;font:500 21px/1.35 Inter;color:#5A6170;margin-top:10px}}
.ft{{position:absolute;left:72px;bottom:110px;font:900 44px 'Inter Tight';letter-spacing:-1px}}''',
     f'''<h1>My deal pipeline</h1><div class="sub" style="top:170px">Lost one, signed one, four more in play.</div><div class="kb">{kb}</div>
<div class="ft">Never have one deal on the boil.</div>''')

open(os.path.join(OUT, 'list_posts.txt'), 'w').write('\n'.join(pages))
js = open(os.path.join(OUT, 'render.cjs')).read().replace("'list.txt'", "process.argv[2]||'list.txt'")
open(os.path.join(OUT, 'render2.cjs'), 'w').write(js)
subprocess.run(['node', 'render2.cjs', 'list_posts.txt'], cwd=OUT, check=True)
