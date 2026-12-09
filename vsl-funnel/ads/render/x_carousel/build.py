"""X carousel in the dense 'ranking / quadrant / map / meme' format, M&A edition.
Assets (logos, icons, map dots, meme art) live in out/x_carousel/assets (gitignored: logos are third-party marks).
Run: python3 build.py  ->  out/x_carousel/*.png"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'out', 'x_carousel'); A = os.path.join(OUT, 'assets')
FONTS = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700;800;900&family=Inter:wght@400;500;600;700&display=swap">'
HANDLE = '@thejoshli'
FX = {'USD': 1, 'CAD': 1.42439, 'GBP': 0.76807, 'SEK': 10.34766, 'JPY': 160.94934, 'BRL': 5.71186}
DATE = '9 Dec 2026'

def logo(k, size, radius=None, dark=False):
    r = radius if radius is not None else size * .24
    if k == 'bro':
        return f'<div class="lg" style="width:{size}px;height:{size}px;border-radius:{r}px;background:#072e56;color:#fff;font:800 {size*.3}px Inter Tight;display:grid;place-items:center">B&amp;B</div>'
    if k == 'shl':
        return f'<div class="lg" style="width:{size}px;height:{size}px;border-radius:{r}px;background:#d71a32;color:#fff;font:900 {size*.5}px Inter Tight;display:grid;place-items:center">S</div>'
    return f'<img class="lg" src="assets/logos/{k}.png" style="width:{size}px;height:{size}px;border-radius:{r}px">'

def icon_tile(icon, size):
    return (f'<div class="lg" style="width:{size}px;height:{size}px;border-radius:{size*.24}px;background:linear-gradient(160deg,#1d2433,#0b0e16);'
            f'display:grid;place-items:center"><img src="assets/{icon}.png" style="width:{size*.78}px;height:{size*.78}px;object-fit:contain"></div>')

def page(name, w, h, css, body, scale=1.6):
    html = f'''<!doctype html><meta charset="utf-8">{FONTS}<style>*{{box-sizing:border-box}}body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;position:relative;
font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}}.lg{{display:block;object-fit:contain;flex:none;box-shadow:0 0 0 1.5px rgba(0,0,0,.07)}}{css}</style>{body}'''
    open(os.path.join(OUT, name + '.html'), 'w').write(html)
    return f'{name} {w} {h} {scale}'

pages = []

# ---------------------------------------------------------------- 1. ranking table
CAT = {'H': ('Holding companies', '#4F6BED'), 'S': ('Software', '#22A45D'), 'I': ('Industrial & aerospace', '#F08A24'),
       'M': ('Healthcare', '#E0458A'), 'V': ('Services', '#8B5CF6')}
ROWS = [  # key, name, market cap (local, billions), currency, category
    ('brk', 'Berkshire Hathaway', 1226.634, 'USD', 'H'), ('dhr', 'Danaher', 165.766, 'USD', 'M'), ('rsg', 'Republic Services', 76.148, 'USD', 'V'),
    ('ajg', 'Gallagher', 74.224, 'USD', 'V'), ('tdg', 'TransDigm', 65.940, 'USD', 'I'), ('ame', 'AMETEK', 54.039, 'USD', 'I'),
    ('hei', 'HEICO', 49.930, 'USD', 'I'), ('rop', 'Roper Technologies', 48.184, 'USD', 'S'), ('csu', 'Constellation Software', 64.693, 'CAD', 'S'),
    ('wcn', 'Waste Connections', 45.196, 'USD', 'V'), ('tdy', 'Teledyne', 31.019, 'USD', 'I'), ('bro', 'Brown & Brown', 25.209, 'USD', 'V'),
    ('rol', 'Rollins', 18.142, 'USD', 'V'), ('rdor', "Rede D'Or", 81.075, 'BRL', 'M'), ('toi', 'Topicus', 19.887, 'CAD', 'S'),
    ('lifco', 'Lifco', 133.267, 'SEK', 'H'), ('wso', 'Watsco', 12.758, 'USD', 'I'), ('dplm', 'Diploma', 9.5946, 'GBP', 'I'),
    ('nidec', 'Nidec', 1934.343, 'JPY', 'I'), ('sci', 'Service Corp. Int.', 10.037, 'USD', 'V'), ('indt', 'Indutrade', 98.732, 'SEK', 'H'),
    ('addt', 'Addtech', 90.586, 'SEK', 'H')]
NOTE = {'rsg': 'Waste', 'ajg': 'Insurance broking', 'wcn': 'Waste', 'bro': 'Insurance broking', 'rol': 'Pest control', 'rdor': 'Hospitals · Brazil',
        'wso': 'HVAC distribution', 'sci': 'Funeral homes', 'csu': 'Vertical software', 'toi': 'Vertical software · EU'}
rows = sorted([(k, n, v / FX[c], cat) for k, n, v, c, cat in ROWS], key=lambda r: -r[2])
def money(b): return f'${b/1000:.2f}T' if b >= 1000 else (f'${b:.0f}B' if b >= 20 else f'${b:.1f}B')
def row(i, r):
    k, n, b, cat = r
    sub = f'<div class="sub">{NOTE[k]}</div>' if k in NOTE else ''
    return (f'<div class="row"><div class="rk">{i}</div><div class="sq" style="background:{CAT[cat][1]}"></div>{logo(k, 54)}'
            f'<div class="nm"><div>{n}</div>{sub}</div><div class="mc">{money(b)}</div></div>')
half = (len(rows) + 1) // 2
legend = ''.join(f'<span><i style="background:{c}"></i>{t}</span>' for t, c in CAT.values())
pages.append(page('1-ranking', 1500, 1500, '''
body{background:linear-gradient(180deg,#FFFFFF 0%,#F3F4F6 70%,#E9EAED 100%);color:#0E1116}
h1{position:absolute;left:70px;top:70px;margin:0;font:900 76px/1 'Inter Tight';letter-spacing:-2.6px}
.leg{position:absolute;left:72px;top:176px;display:flex;gap:30px;font:600 21px Inter;color:#5A6170}
.leg i{display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:9px;vertical-align:-1px}
.cols{position:absolute;left:70px;right:70px;top:240px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}
.row{display:flex;align-items:center;gap:16px;height:100px;border-top:1.5px solid #E3E5E9}
.rk{width:30px;font:600 21px Inter;color:#9AA0AB;text-align:right}.sq{width:14px;height:14px;border-radius:3px;flex:none}
.nm{flex:1;font:700 31px 'Inter Tight';letter-spacing:-.4px;line-height:1.05}.sub{font:600 18px Inter;color:#8A909C;margin-top:4px;letter-spacing:0}
.mc{font:800 32px 'Inter Tight';letter-spacing:-.5px;font-variant-numeric:tabular-nums}
.ft{position:absolute;left:72px;right:70px;bottom:44px;display:flex;justify-content:space-between;font:600 20px Inter;color:#8A909C}
.ft b{color:#0E1116;font:800 24px 'Inter Tight'}''',
f'''<h1>The biggest roll-ups &amp; serial acquirers</h1><div class="leg">{legend}</div>
<div class="cols"><div>{''.join(row(i+1, r) for i, r in enumerate(rows[:half]))}</div><div>{''.join(row(i+1+half, r) for i, r in enumerate(rows[half:]))}</div></div>
<div class="ft"><span>Market cap in USD, {DATE}. Source: Yahoo Finance.</span><b>{HANDLE}</b></div>'''))

# ---------------------------------------------------------------- 2. quadrant
# x: 0 never compounds -> 1 compounds for decades ; y: 0 nobody talks about it -> 1 everyone on X pitches it
Q = [('evi', 'Laundromats', 'EVI Industries', .10, .90), ('mcw', 'Car washes', 'Mister Car Wash', .26, .80), ('subway', 'Franchises', 'Subway', .13, .62),
     ('canteen', 'Vending machines', 'Canteen', .34, .95), ('darden', 'Restaurants', 'Darden', .31, .61), ('psa', 'Self storage', 'Public Storage', .60, .88),
     ('wso', 'HVAC', 'Watsco', .76, .93), ('rol', 'Pest control', 'Rollins', .88, .80), ('aspen', 'Dental', 'Aspen Dental', .72, .61),
     ('usph', 'Physical therapy', 'U.S. Physical Therapy', .90, .64), ('citrin', 'Accounting firms', 'Citrin Cooperman', .55, .66),
     ('roto', 'Plumbing', 'Roto-Rooter', .64, .76), ('bv', 'Landscaping', 'BrightView', .38, .73), ('sci', 'Funeral homes', 'Service Corp. Int.', .80, .30),
     ('rsg', 'Waste', 'Republic Services', .93, .15), ('csu', 'Vertical software', 'Constellation', .66, .12), ('tdg', 'Aircraft parts', 'TransDigm', .89, .42),
     ('ajg', 'Insurance broking', 'Gallagher', .57, .35), ('pool', 'Pool supplies', 'Pool Corp', .72, .21), ('stagwell', 'Marketing agencies', 'Stagwell', .14, .30),
     ('xpof', 'Gyms', 'Xponential', .30, .40), ('minuteman', 'Print shops', 'Minuteman Press', .10, .12)]
L, R, T, B = 80, 1420, 220, 1400
def qp(x, y): return L + x * (R - L), B - y * (B - T)
items = ''
for k, lab, ex, x, y in Q:
    X, Y = qp(x, y)
    items += f'<div class="it" style="left:{X}px;top:{Y}px">{logo(k, 72)}<b>{lab}</b><i>{ex}</i></div>'
cx, cy = qp(.5, .5)
pages.append(page('2-quadrant', 1500, 1500, f'''
body{{background:linear-gradient(180deg,#FFFFFF 0%,#F3F4F6 75%,#E8E9EC 100%);color:#0E1116}}
h1{{position:absolute;left:70px;top:62px;margin:0;font:900 60px/1.04 'Inter Tight';letter-spacing:-2px}}
.ax{{position:absolute;font:800 26px 'Inter Tight';background:transparent;white-space:nowrap}}
.it{{position:absolute;transform:translate(-50%,-38px);display:flex;flex-direction:column;align-items:center;gap:8px}}
.it b{{font:700 19px Inter;white-space:nowrap;color:#1A1E26}}.it i{{font:500 15px Inter;font-style:normal;color:#8A909C;margin-top:-6px;white-space:nowrap}}
.note{{position:absolute;left:72px;bottom:40px;font:500 19px Inter;color:#8A909C}}
.ft{{position:absolute;right:70px;bottom:36px;font:800 24px 'Inter Tight'}}''',
f'''<h1>Roll-ups: what X pitches<br>vs what actually compounds</h1><div class="note">How we see it. Each logo is a well-known name in that industry.</div>
<svg width="1500" height="1500" style="position:absolute;left:0;top:0"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#0E1116"/></marker></defs>
<line x1="{L-20}" y1="{cy}" x2="{R+20}" y2="{cy}" stroke="#0E1116" stroke-width="2.5" marker-start="url(#a)" marker-end="url(#a)"/>
<line x1="{cx}" y1="{T+30}" x2="{cx}" y2="{B-10}" stroke="#0E1116" stroke-width="2.5" marker-start="url(#a)" marker-end="url(#a)"/></svg>
<div class="ax" style="left:{cx+18}px;top:{T+18}px">Everyone on X pitches it</div>
<div class="ax" style="left:{cx}px;top:{B+8}px;transform:translateX(-50%)">Nobody talks about it</div>
<div class="ax" style="left:{L-10}px;top:{cy-44}px">Never compounds</div>
<div class="ax" style="right:{1500-R-10}px;top:{cy-44}px">Compounds for decades</div>
{items}<div class="ft">{HANDLE}</div>'''))

# ---------------------------------------------------------------- 3. world map
dots = json.load(open(os.path.join(A, 'dots.json'))); city = json.load(open(os.path.join(A, 'cities.json')))
# map coords are 2000x1000; slide is 2000x1100 with the map shifted down 60
DY = 40
dsvg = ''.join(f'<circle cx="{x}" cy="{y+DY}" r="4.3"/>' for x, y in dots)
# (logo, name, country, anchor city, label x, label y, side)
M = [('brk', 'Berkshire Hathaway', 'USA', 'omaha', 150, 250, 'r'), ('dhr', 'Danaher', 'USA', 'dc', 150, 350, 'r'), ('rol', 'Rollins', 'USA', 'atlanta', 150, 450, 'r'),
     ('tdg', 'TransDigm', 'USA', 'cleveland', 150, 550, 'r'),
     ('csu', 'Constellation', 'Canada', 'toronto', 520, 215, 'r'), ('tfii', 'TFI International', 'Canada', 'montreal', 640, 395, 'r'),
     ('rdor', "Rede D'Or", 'Brazil', 'saopaulo', 380, 820, 'r'),
     ('hlma', 'Halma', 'UK', 'uk', 830, 130, 'r'), ('dplm', 'Diploma', 'UK', 'london', 830, 220, 'r'),
     ('lifco', 'Lifco', 'Sweden', 'stockholm', 1180, 80, 'r'), ('indt', 'Indutrade', 'Sweden', 'stockholm', 1180, 170, 'r'),
     ('toi', 'Topicus', 'Netherlands', 'amsterdam', 1460, 110, 'r'), ('mux', 'Mutares', 'Germany', 'munich', 1460, 200, 'r'),
     ('nidec', 'Nidec', 'Japan', 'kyoto', 1640, 470, 'r'), ('shl', 'Sonic Healthcare', 'Australia', 'sydney', 1600, 880, 'r')]
lines, labels = '', ''
for k, n, ctry, c, lx, ly, side in M:
    ax, ay = city[c]; ay += DY
    lines += f'<line x1="{lx+30}" y1="{ly+30}" x2="{ax}" y2="{ay}"/><circle cx="{ax}" cy="{ay}" r="7" class="pin"/>'
    labels += (f'<div class="lb" style="left:{lx}px;top:{ly}px">{logo(k, 60, 30)}<div><b>{n}</b><span>{ctry}</span></div></div>')
pages.append(page('3-map', 2000, 1100, '''
body{background:#050608;color:#fff}
h1{position:absolute;left:60px;top:46px;margin:0;font:900 62px/1.04 'Inter Tight';letter-spacing:-2px;z-index:2}
svg circle{fill:#3A3F4B}svg line{stroke:rgba(255,255,255,.75);stroke-width:2}svg .pin{fill:#fff}
.lb{position:absolute;display:flex;align-items:center;gap:14px;z-index:2}
.lb .lg{box-shadow:0 0 0 3px #fff}
.lb b{display:block;font:800 25px 'Inter Tight';letter-spacing:-.3px}.lb span{display:block;font:600 18px Inter;color:#9AA1AE;margin-top:2px}
.ft{position:absolute;right:60px;bottom:34px;font:800 26px 'Inter Tight';color:#C9CED8}''',
f'''<h1>Famous serial acquirers<br>from each country</h1>
<svg width="2000" height="1100" style="position:absolute;left:0;top:0">{dsvg}{lines}</svg>{labels}<div class="ft">{HANDLE}</div>''', scale=1.4))

# ---------------------------------------------------------------- 4. meme
pages.append(page('4-meme', 1500, 1500, '''
body{background:linear-gradient(180deg,#FFFFFF 0%,#F2F3F5 70%,#E3E4E8 100%);color:#0E1116;display:flex;flex-direction:column;align-items:center}
.hd{margin-top:90px;display:flex;align-items:center;gap:18px;font:800 46px 'Inter Tight';letter-spacing:-1px}
.hd svg{width:52px;height:52px}
img.m{width:1060px;height:1060px;object-fit:contain;margin-top:10px;mix-blend-mode:multiply}
.cap{font:500 40px/1.35 Inter;text-align:center;max-width:1100px;margin-top:20px}''',
f'''<div class="hd"><svg viewBox="0 0 24 24" fill="none" stroke="#0E1116" stroke-width="1.8"><path d="M3 10l9-6 9 6"/><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8"/><path d="M3 20h18"/></svg>Your bank</div>
<img class="m" src="assets/meme.jpg"><div class="cap">Great news, you're approved! We'll just need<br>30% down, your house and a personal guarantee.</div>'''))

# ---------------------------------------------------------------- 5. two-panel meme
pages.append(page('5-meme2', 1500, 1500, '''
body{background:#fff;color:#0E1116}
.r{position:absolute;left:0;right:0;height:750px;display:flex;align-items:center;border-bottom:3px solid #0E1116}
.r img{width:750px;height:750px;object-fit:cover;border-right:3px solid #0E1116}
.r div{flex:1;padding:0 70px;font:800 62px/1.12 'Inter Tight';letter-spacing:-1.5px}
.ft{position:absolute;right:40px;bottom:28px;font:800 24px 'Inter Tight';color:#8A909C}''',
f'''<div class="r" style="top:0"><img src="assets/m2a.jpg"><div>Saving for 10 years to buy a business</div></div>
<div class="r" style="top:750px;border-bottom:0"><img src="assets/m2b.jpg"><div>Asking the seller to finance it</div></div><div class="ft">{HANDLE}</div>'''))

# ---------------------------------------------------------------- 10-year price data (Twelve Data, monthly close Dec 2016 -> Dec 2026, split-adjusted, excl. dividends)
P10 = [('hei', 'HEICO', 'Aircraft parts', 39.50, 362.95), ('ajg', 'Gallagher', 'Insurance broking', 51.96, 287.69), ('tdg', 'TransDigm', 'Aircraft parts', 248.96, 1267.68),
       ('ame', 'AMETEK', 'Instruments', 48.60, 236.65), ('csu', 'Constellation', 'Vertical software', 457.41, 2199.73), ('rsg', 'Republic Services', 'Waste', 57.05, 250.22),
       ('brk', 'Berkshire Hathaway', 'Holding company', 162.98, 573.14), ('wcn', 'Waste Connections', 'Waste', 52.39, 181.01), ('dhr', 'Danaher', 'Life sciences', 69.01, 230.68),
       ('spy', 'S&P 500', 'Index (SPY)', 223.53, 723.07), ('rop', 'Roper Technologies', 'Software', 183.08, 487.21)]
V = {k: 10000 * b / a for k, n, s, a, b in P10}
def spy_tile(size):
    return f'<div class="lg" style="width:{size}px;height:{size}px;border-radius:{size*.24}px;background:#0E1116;color:#fff;font:800 {size*.24}px/1.05 Inter Tight;display:grid;place-items:center;text-align:center">S&amp;P<br>500</div>'
def lg(k, size): return spy_tile(size) if k == 'spy' else logo(k, size)
def k_(v): return f'${v/1000:.1f}K'

# ---------------------------------------------------------------- 6. $10K comparison cards
cards = ''
for k, col in (('hei', '#16A34A'), ('spy', '#5A6170'), ('rop', '#DC2626')):
    n, s = next((n, s) for kk, n, s, a, b in P10 if kk == k)
    cards += f'''<div class="c">{lg(k, 150)}<div class="n">{n}</div><div class="s">{s}</div><div class="v" style="color:{col}">{k_(V[k])}</div>
<div class="x">{V[k]/10000:.1f}x in 10 years</div></div>'''
pages.append(page('6-10k', 1500, 1500, '''
body{background:linear-gradient(180deg,#FFFFFF 0%,#F2F3F5 75%,#E6E7EA 100%);color:#0E1116}
.top{position:absolute;left:0;right:0;top:110px;text-align:center}
.top .k{font:700 30px Inter;color:#8A909C}.top h1{margin:10px 0 0;font:900 84px/1 'Inter Tight';letter-spacing:-2.8px}
.cs{position:absolute;left:70px;right:70px;top:470px;display:grid;grid-template-columns:repeat(3,1fr);gap:36px}
.c{background:#fff;border-radius:40px;padding:80px 30px 76px;display:flex;flex-direction:column;align-items:center;box-shadow:0 24px 60px rgba(14,17,22,.08),0 0 0 1.5px #E6E8EC}
.n{font:800 38px 'Inter Tight';margin-top:34px;letter-spacing:-.6px;text-align:center}.s{font:600 21px Inter;color:#8A909C;margin-top:6px}
.v{font:900 92px 'Inter Tight';letter-spacing:-3px;margin-top:40px}.x{font:700 24px Inter;color:#5A6170;margin-top:6px}
.ft{position:absolute;left:72px;right:70px;bottom:44px;display:flex;justify-content:space-between;font:600 20px Inter;color:#8A909C}.ft b{color:#0E1116;font:800 24px 'Inter Tight'}''',
f'''<div class="top"><div class="k">$10,000 invested in December 2016</div><h1>is worth today…</h1></div><div class="cs">{cards}</div>
<div class="ft"><span>Share price only, split-adjusted, excludes dividends. Dec 2016 to Dec 2026. Source: Twelve Data.</span><b>{HANDLE}</b></div>'''))

# ---------------------------------------------------------------- 7. bar ranking
mx = max(V.values()); bars = ''
for i, (k, n, s, a, b) in enumerate(sorted(P10, key=lambda r: -V[r[0]])):
    w = V[k] / mx * 860; spy = k == 'spy'
    bars += f'''<div class="br{' spy' if spy else ''}"><div class="lab">{lg(k, 58)}<div><b>{n}</b><span>{s}</span></div></div>
<div class="bar" style="width:{w:.0f}px"></div><div class="val">{k_(V[k])}</div></div>'''
pages.append(page('7-bars', 1500, 1500, '''
body{background:linear-gradient(180deg,#FFFFFF 0%,#F3F4F6 75%,#E8E9EC 100%);color:#0E1116}
h1{position:absolute;left:70px;top:66px;margin:0;font:900 66px/1.04 'Inter Tight';letter-spacing:-2.2px}
.sub{position:absolute;left:72px;top:218px;font:600 24px Inter;color:#8A909C}
.bs{position:absolute;left:70px;right:70px;top:290px}
.br{display:flex;align-items:center;height:96px;gap:18px}
.lab{width:330px;display:flex;align-items:center;gap:16px;flex:none}.lab b{display:block;font:800 25px 'Inter Tight';letter-spacing:-.3px;line-height:1.05}
.lab span{display:block;font:600 16px Inter;color:#8A909C;margin-top:3px}
.bar{height:44px;border-radius:12px;background:linear-gradient(90deg,#1F3A8A,#3B82F6)}
.spy .bar{background:repeating-linear-gradient(135deg,#9AA0AB 0 10px,#B7BCC5 10px 20px)}.spy b{color:#5A6170}
.val{font:900 34px 'Inter Tight';letter-spacing:-.8px;font-variant-numeric:tabular-nums}
.ft{position:absolute;left:72px;right:70px;bottom:44px;display:flex;justify-content:space-between;font:600 19px Inter;color:#8A909C}.ft b{color:#0E1116;font:800 24px 'Inter Tight'}''',
f'''<h1>Serial acquirers vs the S&amp;P 500:<br>$10K invested 10 years ago</h1><div class="sub">Value today of $10,000 put in each stock in Dec 2016</div><div class="bs">{bars}</div>
<div class="ft"><span>Share price only, split-adjusted, excludes dividends. Source: Twelve Data, Dec 2026.</span><b>{HANDLE}</b></div>'''))

# ---------------------------------------------------------------- 8. roll-up math waterfall (illustrative)
steps = [('Pay for 20 businesses', '$1M EBITDA each × 4x', 80, 0, '#9AA0AB'), ('Combine them', '$20M EBITDA, one head office', 0, 0, None),
         ('Sell the platform', '$20M EBITDA × 10x', 200, 0, '#2563EB'), ('Created by the multiple', '$200M − $80M', 120, 80, '#16A34A')]
base_y, scale = 1230, 4.2; cols = ''
for i, (t, s, v, off, c) in enumerate(steps):
    x = 110 + i * 330
    if c:
        h = v * scale; y = base_y - (off + v) * scale
        cols += f'<div class="col" style="left:{x}px;top:{y:.0f}px;height:{h:.0f}px;background:{c}"><span>${v}M</span></div>'
    else:
        cols += f'<div class="mid" style="left:{x}px;top:{base_y-80*scale-60:.0f}px">20 → 1</div>'
    cols += f'<div class="cl" style="left:{x-20}px;top:{base_y+24}px"><b>{t}</b><span>{s}</span></div>'
pages.append(page('8-rollup-math', 1500, 1500, f'''
body{{background:linear-gradient(180deg,#FFFFFF 0%,#F3F4F6 75%,#E8E9EC 100%);color:#0E1116}}
h1{{position:absolute;left:70px;top:66px;margin:0;font:900 72px/1.04 'Inter Tight';letter-spacing:-2.4px}}
.sub{{position:absolute;left:72px;top:230px;font:600 26px Inter;color:#8A909C}}
.col{{position:absolute;width:240px;border-radius:22px;display:flex;align-items:flex-start;justify-content:center;padding-top:24px}}
.col span{{font:900 54px 'Inter Tight';color:#fff;letter-spacing:-1.5px}}
.mid{{position:absolute;width:240px;text-align:center;font:900 64px 'Inter Tight';color:#0E1116;letter-spacing:-2px}}
.cl{{position:absolute;width:280px;text-align:center}}.cl b{{display:block;font:800 26px 'Inter Tight';letter-spacing:-.3px}}.cl span{{display:block;font:600 19px Inter;color:#8A909C;margin-top:6px}}
.base{{position:absolute;left:80px;right:80px;top:{base_y}px;height:3px;background:#0E1116}}
.ft{{position:absolute;left:72px;right:70px;bottom:44px;display:flex;justify-content:space-between;font:600 20px Inter;color:#8A909C}}.ft b{{color:#0E1116;font:800 24px 'Inter Tight'}}''',
f'''<h1>How a roll-up makes<br>money without growing</h1><div class="sub">Small businesses sell for 3–5x EBITDA. Platforms sell for 8–12x.</div>
{cols}<div class="base"></div><div class="ft"><span>Illustrative numbers, typical multiples.</span><b>{HANDLE}</b></div>'''))

open(os.path.join(OUT, 'list.txt'), 'w').write('\n'.join(pages))
js = '''const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
for(const l of fs.readFileSync('list.txt','utf8').trim().split('\\n')){const [n,w,h,s]=l.split(' ');
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:+s});await p.goto('file://'+process.cwd()+'/'+n+'.html',{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:n+'.png'});await p.close();console.log('ok',n)}
await b.close()})()'''
open(os.path.join(OUT, 'render.cjs'), 'w').write(js)
subprocess.run(['node', 'render.cjs'], cwd=OUT, check=True)
