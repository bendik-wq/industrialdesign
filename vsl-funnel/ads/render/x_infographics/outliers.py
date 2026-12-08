"""Four X infographics from the outlier research (x-outliers-mna.md). Usage: python3 outliers.py OUTDIR, then node render.js inside OUTDIR."""
import os, sys
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Instrument+Serif:ital@0;1&display=swap">'
HANDLE = 'Josh Li · G&amp;L M&amp;A · Founder, JC Health Group'
W, H = 1600, 2000
BASE = f'''*{{box-sizing:border-box}}body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;background:#0B0D12;color:#EDEFF3;
font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}}
.serif{{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400}}
h1{{margin:0;padding:110px 100px 0;font-size:96px;font-weight:900;letter-spacing:-.04em;line-height:1.02}}
.sub{{padding:28px 100px 0;font-size:36px;color:#8A92A3;font-weight:500;line-height:1.35}}
.hd{{position:absolute;left:100px;bottom:70px;font-size:26px;color:#5C6373;font-weight:600}}
.gold{{color:#F5D7A1}}.mute{{color:#5C6373}}.green{{color:#7EE2A8}}.red{{color:#FF8A80}}'''
pages = []
def page(name, css, body):
    open(f'{OUT}/{name}.html', 'w').write(f'<!doctype html><meta charset="utf-8">{FONTS}<style>{BASE}{css}</style>{body}<div class="hd">{HANDLE}</div>')
    pages.append(f'{name} {W} {H}')

# I1 two ways to buy the same business
rows = [('Bank lends', '80–90%', '$0'), ('Your cash in', 'The rest', '$0'), ('Seller lends', '—', '100%'),
        ('Personal guarantee', 'Your house', 'None'), ('Security', 'Business + your assets', 'None'), ('First payment', 'Month one', 'After a holiday')]
tr = ''.join(f'<div class="r"><div class="k">{k}</div><div class="a">{a}</div><div class="b">{b}</div></div>' for k, a, b in rows)
page('i1-two-ways', '''.t{position:absolute;left:100px;right:100px;top:520px}
.r{display:grid;grid-template-columns:1.1fr 1fr 1fr;border-top:2px solid #1C212B;padding:34px 0;font-size:44px;font-weight:700;align-items:center}
.r .k{color:#8A92A3;font-weight:600;font-size:38px}.r .a{color:#FF8A80}.r .b{color:#7EE2A8}
.hdr{display:grid;grid-template-columns:1.1fr 1fr 1fr;font-size:34px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding-bottom:24px}
.foot{position:absolute;left:100px;right:100px;top:1560px;font-size:52px;font-weight:800;line-height:1.2}''',
f'''<h1>Two ways to buy<br>the same <span class="gold">$1M</span> business</h1>
<div class="sub">Same price. Same staff. Same customers.</div>
<div class="t"><div class="hdr"><div></div><div class="red">Bank route</div><div class="green">Seller finance</div></div>{tr}</div>
<div class="foot">I bought my first clinic the second way at 25.<br><span class="serif gold" style="font-size:64px">$0 in. $150K out in year one.</span></div>''')

# I2 roll-up multiple gap
dots = ''.join('<i></i>' for _ in range(20))
page('i2-rollup-gap', '''.units{position:absolute;left:100px;top:470px;display:grid;grid-template-columns:repeat(10,1fr);gap:22px;width:1400px}
.units i{display:block;height:110px;border-radius:22px;background:#1A1F29;border:2px solid #2A3140}
.lbl{position:absolute;left:100px;top:760px;font-size:34px;color:#8A92A3;font-weight:600}
.bars{position:absolute;left:100px;right:100px;top:880px}
.bar{margin-bottom:70px}.bar .n{font-size:36px;font-weight:700;color:#8A92A3;margin-bottom:18px}
.bar .v{height:150px;border-radius:24px;display:flex;align-items:center;padding:0 40px;font-size:64px;font-weight:900;letter-spacing:-.03em}
.v1{width:42%;background:#1A1F29;border:2px solid #2A3140}.v2{width:100%;background:linear-gradient(90deg,#C9954F,#F5D7A1);color:#0B0D12}
.foot{position:absolute;left:100px;right:100px;top:1560px;font-size:50px;font-weight:800;line-height:1.2}''',
f'''<h1>The roll-up<br><span class="gold">multiple gap</span></h1>
<div class="sub">20 small businesses × $500K EBITDA = $10M EBITDA</div>
<div class="units">{dots}</div>
<div class="lbl">Same city. Same industry. One head office.</div>
<div class="bars"><div class="bar"><div class="n">You buy them one at a time · 3–5x</div><div class="v v1">$30–50M</div></div>
<div class="bar"><div class="n">A buyer pays for the platform · 8–12x</div><div class="v v2">$80–120M</div></div></div>
<div class="foot">Nothing changed but the packaging.<br><span class="serif gold" style="font-size:62px">That gap is the whole game.</span></div>''')

# I3 the 3C model
steps = [('1', 'Capabilities', 'Build the team before the deal', ['A board of operators, finance and legal', 'Equity instead of fees', 'Their track record becomes yours']),
         ('2', 'Capital', 'Use other people\'s money', ['Seller finance first', 'Bank debt at 1.5x DSCR or better', 'No personal guarantee']),
         ('3', 'Closing', 'Control the process', ['Off-market, direct to owners', 'Terms in the LOI, price in diligence', 'Seller stays on to hand over'])]
cards = ''.join(f'''<div class="c"><div class="no">{n}</div><div><div class="ti">{t}</div><div class="tg">{g}</div>
<ul>{''.join(f'<li>{x}</li>' for x in xs)}</ul></div></div>''' for n, t, g, xs in steps)
page('i3-3c-model', '''.cs{position:absolute;left:100px;right:100px;top:480px;display:flex;flex-direction:column;gap:40px}
.c{display:grid;grid-template-columns:150px 1fr;gap:40px;padding:46px 50px;border-radius:36px;background:#12161E;border:2px solid #222835}
.no{font-size:130px;font-weight:900;line-height:.85;background:linear-gradient(160deg,#fff,#F5D7A1 60%,#C9954F);-webkit-background-clip:text;color:transparent}
.ti{font-size:62px;font-weight:900;letter-spacing:-.03em}.tg{font-size:36px;color:#F5D7A1;font-weight:700;margin-top:6px}
ul{margin:20px 0 0;padding-left:34px;font-size:34px;color:#B8BFCC;line-height:1.5}
.foot{position:absolute;left:100px;right:100px;top:1720px;font-size:40px;font-weight:700;color:#8A92A3}''',
f'''<h1>Buying a business<br>with <span class="gold">no money down</span></h1>
<div class="sub">The 3C model</div><div class="cs">{cards}</div>''')

# I4 seller's number vs diligence
page('i4-seller-vs-dd', '''.steps{position:absolute;left:100px;right:100px;top:520px}
.s{display:flex;align-items:flex-end;gap:40px;margin-bottom:60px}
.s .bar{width:260px;border-radius:24px 24px 8px 8px;display:flex;align-items:flex-start;justify-content:center;padding-top:26px;font-size:60px;font-weight:900}
.s .tx{padding-bottom:10px}.s .tx b{display:block;font-size:48px;font-weight:800}.s .tx span{font-size:34px;color:#8A92A3;font-weight:500;line-height:1.35}
.foot{position:absolute;left:100px;right:100px;top:1600px;font-size:50px;font-weight:800;line-height:1.2}''',
'''<h1>The seller's number<br>vs the <span class="gold">real</span> number</h1>
<div class="sub">What happens to the multiple between the offer and settlement</div>
<div class="steps">
<div class="s"><div class="bar" style="height:330px;background:#1A1F29;border:2px solid #2A3140">5x</div><div class="tx"><b>The asking price</b><span>"It's worth 5x." Every seller says so.</span></div></div>
<div class="s"><div class="bar" style="height:260px;background:#1A1F29;border:2px solid #2A3140">3–5x</div><div class="tx"><b>The offer</b><span>Depends on the terms and the DSCR.</span></div></div>
<div class="s"><div class="bar" style="height:240px;background:linear-gradient(180deg,#F5D7A1,#C9954F);color:#0B0D12">3.65x</div><div class="tx"><b>Settlement</b><span>My last deal, after post-diligence<br>adjustments to earnings.</span></div></div>
</div>
<div class="foot">The offer is a starting point.<br><span class="serif gold" style="font-size:62px">Quality of earnings is the price.</span></div>''')

open(f'{OUT}/list.txt', 'w').write('\n'.join(pages))
print('\n'.join(pages))
