import base64, sys, os
D=sys.argv[1]; OUT=D+'/fmt'; os.makedirs(OUT,exist_ok=True)
JOSH='data:image/png;base64,'+base64.b64encode(open(D+'/josh_sq.png','rb').read()).decode()
FONTS='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@500;700&display=swap">'
BASE='''*{box-sizing:border-box}body{margin:0;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.serif{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400}
.mono{font-family:'JetBrains Mono',monospace}'''
def page(name,w,h,css,body):
    open(f'{OUT}/{name}.html','w').write(f'<!doctype html><meta charset="utf-8">{FONTS}<style>{BASE}body{{width:{w}px;height:{h}px;position:relative;overflow:hidden}}{css}</style>{body}')
    return name,w,h
pages=[]
HANDLE='Josh Li · G&amp;L M&amp;A'

# ---------- 1. quadrant v2 (dark ledger) ----------
W=H=2000; L,R,T,B=190,1810,470,1780
def px(x,y): return L+x*(R-L), B-y*(B-T)
items=[
 ("Pay all cash","100% your savings",.05,.94,"n"),
 ("Start from scratch","Your cash + years of grind",.15,.80,"n"),
 ("Bank loan","Big deposit + personal guarantee",.24,.70,"p"),
 ("Home equity loan","Your house funds the deposit",.36,.90,"n"),
 ("Franchise","Fees, plus their rulebook",.16,.40,"n"),
 ("SBA 7(a) · US","~10% down + personal guarantee",.38,.80,"n"),
 ("Earn-out","Part of the price paid later",.33,.58,"n"),
 ("50/50 partner","Half the cash, half the say",.40,.27,"n"),
 ("Business credit cards","Your personal credit on the line",.62,.93,"n"),
 ("Bank + seller note","",.54,.72,"p"),
 ("Bank + seller note + rollover","",.70,.555,"p"),
 ("Equity investor","Their money, a slice of you",.70,.30,"n"),
 ("Family money","Every holiday is a board meeting",.84,.38,"n"),
 ("Bank (guarantor)<br>+ seller finances the rest","",.89,.665,"p"),
 ("Search fund","Investors own most of it",.85,.20,"n"),
 ("Private equity backing","They own the majority",.88,.07,"n"),
 ("Sweat equity","Work for a slice",.66,.13,"n"),
]
nodes=''
for n,s,x,y,k in items:
    X,Y=px(x,y)
    nodes+=f'<div class="it {"path" if k=="p" else ""}" style="left:{X}px;top:{Y}px"><div class="dot"></div><b>{n}</b></div>'
jx,jy=px(.88,.885)
P=[px(.24,.70),px(.54,.72),px(.70,.555)]
cx,cy=px(.5,.5)
grid=''.join(f'<line x1="{L+i*(R-L)/10}" y1="{T}" x2="{L+i*(R-L)/10}" y2="{B}"/>' for i in range(11))+''.join(f'<line x1="{L}" y1="{T+i*(B-T)/10}" x2="{R}" y2="{T+i*(B-T)/10}"/>' for i in range(11))
css=f'''body{{background:#0B0D12;color:#EDEFF3}}
.glow{{position:absolute;right:-300px;top:-200px;width:1300px;height:1200px;background:radial-gradient(closest-side,rgba(245,183,0,.20),rgba(245,183,0,0))}}
h1{{position:absolute;left:110px;top:60px;margin:0;width:1500px;font-size:92px;font-weight:900;letter-spacing:-.04em;line-height:1}}
h1 .serif{{color:#F5C542;font-size:108px;letter-spacing:-.01em}}
.wy{{display:inline-block;margin-top:6px;font-family:'Instrument Serif',serif;font-style:italic;font-weight:400;font-size:150px;letter-spacing:-.01em;line-height:1;background:linear-gradient(100deg,#FFE9A8 0%,#F5C542 35%,#E39A00 70%,#FFD36B 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 6px 30px rgba(245,183,0,.35));padding-right:20px}}
.sub{{position:absolute;left:114px;top:300px;font-size:32px;color:#8C93A3;font-weight:500}}
.hd{{position:absolute;right:110px;top:92px;font-size:30px;font-weight:700;color:#C9CDD6}}
.q{{position:absolute;font-size:28px;font-weight:600;color:#5C6373;letter-spacing:.02em}}
.ax{{position:absolute;font-size:30px;font-weight:800;color:#EDEFF3;background:#0B0D12;padding:6px 14px;border:2px solid #2A2F3A;border-radius:999px}}
.it{{position:absolute;transform:translate(-50%,-14px);display:flex;flex-direction:column;align-items:center;text-align:center;white-space:nowrap}}
.it .dot{{width:22px;height:22px;border-radius:50%;background:#EDEFF3;box-shadow:0 0 0 6px rgba(237,239,243,.12);margin-bottom:12px}}
.it b{{line-height:1.15;font-size:32px;font-weight:700;background:#0B0D12;padding:0 8px;border-radius:8px}} .it span{{font-size:23px;color:#8C93A3;font-weight:500;background:#0B0D12;padding:0 8px}}
.it.path .dot{{background:#F5C542;box-shadow:0 0 0 7px rgba(245,197,66,.22),0 0 30px rgba(245,197,66,.6)}} .it.path b{{color:#F5C542}}
.josh{{position:absolute;left:{jx}px;top:{jy}px;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;white-space:nowrap}}
.ph{{width:230px;height:230px;border-radius:50%;background:radial-gradient(circle at 50% 40%,#FFE08A,#F5B700 55%,#A87400);padding:7px;box-shadow:0 0 0 3px #0B0D12,0 0 0 6px #F5C542,0 0 90px rgba(245,183,0,.55)}}
.ph div{{width:100%;height:100%;border-radius:50%;background:url({JOSH}) center 20%/cover, linear-gradient(160deg,#2B3550,#151A26);}}
.josh b{{margin-top:22px;font-size:40px;font-weight:900;letter-spacing:-.02em}} .josh span{{font-size:27px;color:#F5C542;font-weight:700;margin-top:4px}}
.note{{position:absolute;font-size:24px;color:#F5C542;font-weight:600;line-height:1.3}}
.ft{{position:absolute;left:110px;bottom:46px;font-size:22px;color:#5C6373}}'''
body=f'''<div class="glow"></div>
<h1>How to buy a business<br><span class="wy">without your money</span></h1>
<div class="hd">{HANDLE}</div>
<svg width="{W}" height="{H}" style="position:absolute;left:0;top:0">
<g stroke="#161A22" stroke-width="2">{grid}</g>
<defs><marker id="g" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L10 5L0 10z" fill="#F5C542"/></marker>
<marker id="w" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#3A4050"/></marker></defs>
<line x1="{cx}" y1="{T}" x2="{cx}" y2="{B}" stroke="#3A4050" stroke-width="3" marker-start="url(#w)" marker-end="url(#w)"/>
<line x1="{L}" y1="{cy}" x2="{R}" y2="{cy}" stroke="#3A4050" stroke-width="3" marker-start="url(#w)" marker-end="url(#w)"/>
<path d="M{P[0][0]+24} {P[0][1]-3} Q {(P[0][0]+P[1][0])/2} {P[0][1]-90} {P[1][0]-28} {P[1][1]-3}" fill="none" stroke="#F5C542" stroke-width="4" stroke-dasharray="12 10" marker-end="url(#g)"/>
<path d="M{P[1][0]+24} {P[1][1]-3} Q {(P[1][0]+P[2][0])/2} {P[1][1]-70} {P[2][0]-28} {P[2][1]-3}" fill="none" stroke="#F5C542" stroke-width="4" stroke-dasharray="12 10" marker-end="url(#g)"/>
</svg>
<div class="q" style="left:110px;top:380px">YOUR MONEY · YOUR COMPANY</div>
<div class="q" style="right:110px;top:380px;color:#F5C542">THEIR MONEY · YOUR COMPANY</div>
<div class="q" style="left:110px;bottom:110px">YOUR MONEY · THEIR COMPANY</div>
<div class="q" style="right:110px;bottom:110px">THEIR MONEY · THEIR COMPANY</div>
<div class="ax" style="left:{cx}px;top:{T-30}px;transform:translate(-50%,-50%)">You keep control ↑</div>
<div class="ax" style="left:{cx}px;top:{B+10}px;transform:translate(-50%,-50%)">↓ You give it away</div>
<div class="ax" style="left:{L-60}px;top:{cy}px;transform:translateY(-50%)">← All your cash</div>
<div class="ax" style="right:{W-R-60}px;top:{cy}px;transform:translateY(-50%)">None of your cash →</div>
{nodes}
<div class="josh"><div class="ph"><div></div></div><b>100% seller finance</b><span>Josh Li · 2 companies · $0 down</span></div>
'''
pages.append(page('1_quadrant',W,H,css,body))

# ---------- 2. capital stack ----------
W,H=1600,2000
def bar(title,tag,segs,real=False):
    s=''.join(f'<div class="seg" style="flex:{p};background:{c};color:{tc}"><b>{p}%</b><span>{n}</span></div>' for n,p,c,tc in segs)
    return f'<div class="col {"real" if real else ""}"><div class="tag">{tag}</div><div class="bar">{s}</div><div class="ct">{title}</div></div>'
css='''body{background:#F3EFE6;color:#14161B}
h1{position:absolute;left:90px;top:80px;margin:0;font-size:96px;font-weight:900;letter-spacing:-.04em;line-height:.98;width:1420px}
h1 .serif{font-size:112px;color:#B4231A}
.sub{position:absolute;left:94px;top:300px;font-size:32px;color:#5E6068;width:1300px;line-height:1.35}
.hd{position:absolute;right:90px;bottom:70px;font-size:26px;font-weight:700}
.cols{position:absolute;left:90px;right:90px;top:350px;bottom:230px;display:grid;grid-template-columns:repeat(3,1fr);gap:56px}
.col{display:flex;flex-direction:column;gap:18px}
.tag{font-size:22px;font-weight:800;letter-spacing:.14em;color:#8A8C93}
.real .tag{color:#B4231A}
.bar{flex:1;display:flex;flex-direction:column;border-radius:26px;overflow:hidden;border:3px solid #14161B;box-shadow:12px 12px 0 #14161B}
.seg{display:flex;flex-direction:column;justify-content:center;padding:0 26px;border-top:3px solid #14161B}
.seg:first-child{border-top:0}
.seg b{font-size:54px;font-weight:900;letter-spacing:-.03em;line-height:1} .seg span{font-size:25px;font-weight:700;margin-top:6px}
.ct{font-size:28px;font-weight:600;line-height:1.3;color:#2A2C33}
.ct b{font-weight:900}
.ft{position:absolute;left:90px;bottom:70px;font-size:23px;color:#8A8C93;width:1080px;line-height:1.4}'''
YOU=('#14161B','#F3EFE6'); BANK=('#2D5BFF','#fff'); NOTE=('#F5C542','#14161B'); ROLL=('#7AD9A8','#14161B')
body=f'''<h1>Same business. <span class="serif">Three ways</span> to pay for it.</h1>

<div class="hd">{HANDLE}</div>
<div class="cols">
{bar("<b>Bank + deposit.</b> The way most people think it works.","EXAMPLE A",[("Your cash",30)+YOU,("Bank loan",70)+BANK])}
{bar("<b>The $0-down stack.</b> Bank, seller note and seller rollover fill the gap.","EXAMPLE B",[("Seller rolls equity",10)+ROLL,("Seller note",30)+NOTE,("Bank loan",60)+BANK])}
{bar("<b>Josh's first deal.</b> No personal guarantee. 7 years at 4%. First repayment 9 months in.","REAL DEAL",[("Seller finance",100)+NOTE],True)}
</div>
'''

pages.append(page('2_capital_stack',W,H,css,body))

# ---------- 3. tier list ----------
tiers=[("S","#FF5F5F",[("100% seller finance",""),("Bank (guarantor) + seller note",""),("Bank + seller note + rollover","$0 in, give a slice")]),
 ("A","#FFA654",[("Bank + seller note",""),("SBA + seller note on standby","US · note covers part of the deposit")]),
 ("B","#FFD66B",[("SBA 7(a) loan","US · ~10% down"),("Earn-out","pay part later, if it performs"),("Seller rollover","seller stays in")]),
 ("C","#C7E86B",[("Bank loan alone","big deposit"),("Equity investor","you give up a slice"),("Search fund","investors own most")]),
 ("D","#6BD3E8",[("Home equity loan","your house on the line"),("Business credit cards","personal credit on the line"),("Family money","awkward holidays")]),
 ("F","#9E8CFF",[("Pay all cash","savings gone in one cheque"),("Private equity backing","you work for them now")])]
rows=''.join(f'<div class="row"><div class="lt" style="background:{c}">{t}</div><div class="cards">'+''.join(f'<div class="cd"><b>{n}</b></div>' for n,s in its)+'</div></div>' for t,c,its in tiers)
css='''body{background:#111318;color:#F1F2F5}
h1{margin:0;font-size:78px;font-weight:900;letter-spacing:-.04em;line-height:1;white-space:nowrap}
h1 .serif{color:#FF5F5F;font-size:90px}
.top{position:absolute;left:80px;right:80px;top:70px;display:flex;justify-content:space-between;align-items:flex-start}
.hd{font-size:24px;font-weight:700;color:#A3A8B5;margin-top:24px;white-space:nowrap}
.sub{position:absolute;left:84px;top:190px;font-size:30px;color:#8D93A1}
.list{position:absolute;left:80px;right:80px;top:220px;bottom:70px;display:flex;flex-direction:column;gap:14px}
.row{flex:1;display:flex;gap:14px}
.lt{width:170px;border-radius:20px;display:grid;place-items:center;font-size:96px;font-weight:900;color:#111318}
.cards{flex:1;background:#1A1D24;border-radius:20px;display:flex;align-items:center;gap:14px;padding:14px}
.cd{flex:1;height:100%;background:#242832;border-radius:16px;padding:18px 22px;display:flex;flex-direction:column;justify-content:center;border:2px solid #2F3440}
.cd b{font-size:36px;font-weight:800;line-height:1.1} .cd span{font-size:22px;color:#8D93A1;margin-top:8px;font-weight:500}
.ft{position:absolute;left:84px;bottom:56px;font-size:22px;color:#5E6473}'''
body=f'''<div class="top"><h1>Funding a business buy, <span class="serif">ranked</span></h1><div class="hd">{HANDLE}</div></div>

<div class="list">{rows}</div>
'''
pages.append(page('3_tier_list',W,H,css,body))

# ---------- 4. iceberg ----------
WL=600
levels=[("THE TIP",["Find a business for sale","Get a bank loan","Pay a 20–30% deposit"],330,'tip'),
 ("SHALLOW",["Seller finance exists","Earn-outs","The seller keeps a slice"],720,''),
 ("DEEP",["Bankers have quarterly quotas","Profit covers repayments 1.5x","$100M is easier to borrow than $1M"],1000,''),
 ("DEEPER",["Email reception, not the owner","Build a board before your first deal","Google “[industry] near me”, zoom out 50km"],1290,''),
 ("THE ABYSS",["No personal guarantee. No security.","First repayment 9 months in","You don't build culture. You inherit it."],1590,'abyss')]
lv=''
for t,xs,y,k in levels:
    lv+=f'<div class="lv {k}" style="top:{y}px"><div class="lt">{t}</div><div class="xs">'+''.join(f'<span>{x}</span>' for x in xs)+'</div></div>'
tip=[(470,WL),(560,470),(640,420),(700,300),(760,345),(830,250),(900,330),(960,300),(1050,430),(1130,WL)]
under=[(470,WL),(300,820),(170,1150),(230,1500),(420,1780),(700,1930),(980,1880),(1260,1660),(1420,1300),(1380,920),(1130,WL)]
P=lambda pts:' '.join(f'{x},{y}' for x,y in pts)
facets=''.join(f'<polygon points="{p}" fill="{f}"/>' for p,f in [
 ('700,300 640,420 760,345','#FFFFFF'),('760,345 640,420 700,'+str(WL),'#DDEFFC'),('830,250 760,345 900,330','#FFFFFF'),
 ('900,330 760,345 870,'+str(WL),'#C9E5FA'),('960,300 900,330 1050,430','#EEF8FF'),('1050,430 900,330 1000,'+str(WL),'#B4D9F5'),
 ('560,470 470,'+str(WL)+' 640,420','#E6F4FE'),('1050,430 1130,'+str(WL)+' 1000,'+str(WL),'#A9D2F2')])
ufac=''.join(f'<polygon points="{p}" fill="rgba(170,220,255,{a})"/>' for p,a in [
 ('470,600 300,820 700,760',.10),('700,760 1130,600 1380,920',.07),('300,820 170,1150 620,1080',.06),('620,1080 1380,920 1420,1300',.05),
 ('170,1150 230,1500 700,1400',.05),('700,1400 1420,1300 1260,1660',.04),('230,1500 420,1780 900,1700',.035),('900,1700 1260,1660 980,1880',.03)])
css=f'''body{{background:linear-gradient(180deg,#F2FAFF 0px,#CDEBFF {WL}px,#1D7AC4 {WL}px,#0C4A8A 900px,#062A55 1300px,#03132A 1700px,#01060E 2000px);color:#fff}}
.top{{position:absolute;left:80px;right:80px;top:60px;display:flex;justify-content:space-between;align-items:flex-start;color:#0A2340;z-index:2}}
h1{{margin:0;font-size:112px;font-weight:900;letter-spacing:-.045em;line-height:.95}}
h1 .serif{{font-size:128px;color:#1F6FB5;letter-spacing:-.01em}}
.hd{{font-size:26px;font-weight:800;margin-top:18px}}
svg{{position:absolute;left:0;top:0}}
.lv{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:14px;z-index:2}}
.lt{{font-size:24px;font-weight:900;letter-spacing:.24em;color:rgba(255,255,255,.55)}}
.xs{{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;max-width:1300px}}
.xs span{{font-size:34px;font-weight:800;letter-spacing:-.01em;padding:14px 28px;border-radius:999px;background:rgba(6,30,60,.55);border:2px solid rgba(160,215,255,.35);box-shadow:0 10px 30px rgba(0,0,0,.25)}}
.tip .lt{{color:#0A2340;opacity:.6}} .tip .xs span{{background:#0A2340;border-color:#0A2340;color:#fff}}
.abyss .lt{{color:#F5C542;opacity:.9}} .abyss .xs span{{background:linear-gradient(180deg,#FFE08A,#F5C542);color:#1A1405;border-color:#FFE9A8;box-shadow:0 0 40px rgba(245,197,66,.35)}}'''
body=f'''<svg width="1600" height="2000">
<defs><linearGradient id="ug" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ED4FA" stop-opacity=".55"/><stop offset=".5" stop-color="#3E8FD0" stop-opacity=".22"/><stop offset="1" stop-color="#0A2E5C" stop-opacity=".1"/></linearGradient>
<linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#BFE2FB"/></linearGradient>
<radialGradient id="ray" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#BFE6FF" stop-opacity=".25"/><stop offset="1" stop-color="#BFE6FF" stop-opacity="0"/></radialGradient></defs>
<rect x="0" y="{WL}" width="1600" height="900" fill="url(#ray)"/>
<polygon points="{P(under)}" fill="url(#ug)" stroke="rgba(190,230,255,.35)" stroke-width="3"/>{ufac}
<polygon points="{P(tip)}" fill="url(#tg)"/>{facets}
<path d="M0 {WL} Q 100 {WL-14} 200 {WL} T 400 {WL} T 600 {WL} T 800 {WL} T 1000 {WL} T 1200 {WL} T 1400 {WL} T 1600 {WL} V {WL+30} H 0 Z" fill="#2E8BD6" opacity=".9"/>
<line x1="0" y1="{WL+2}" x2="1600" y2="{WL+2}" stroke="#E6F6FF" stroke-width="4" opacity=".8"/>
</svg>
<div class="top"><h1>The <span class="serif">acquisition</span><br>iceberg</h1><div class="hd">{HANDLE}</div></div>
{lv}'''
pages.append(page('4_iceberg',W,H,css,body))

# ---------- 5. receipt ----------
lines=[("Purchase price","PAID BY SELLER"),("Deposit","$0.00"),("Personal guarantee","NONE"),("Security over assets","NONE"),
 ("Financed by seller","100%"),("Term","7 YEARS"),("Interest rate","4% P.A."),("First repayment","MONTH 10"),
 ("Buyer age","25"),("Buyer job","UNEMPLOYED"),("Cold calls made","~1,000"),("How it started","1 EMAIL TO RECEPTION")]
li=''.join(f'<div class="li"><span>{a}</span><i></i><b>{b}</b></div>' for a,b in lines)
bars=''.join(f'<div style="width:{w}px"></div>' for w in [6,3,8,3,4,10,3,6,4,3,9,4,6,3,8,4,3,10,5,3,7,3,4,8,3,6,9,3,5,4,7,3])
css='''body{background:radial-gradient(1200px 900px at 50% 30%,#2A2F3A,#0E1014);display:grid;place-items:center}
.rc{width:1040px;background:#FBFAF6;color:#16181D;padding:80px 80px 70px;position:relative;transform:rotate(-2deg);box-shadow:0 60px 120px rgba(0,0,0,.6);font-family:'JetBrains Mono',monospace}
.rc:before,.rc:after{content:"";position:absolute;left:0;right:0;height:28px;background:radial-gradient(circle at 14px -4px,transparent 16px,#FBFAF6 17px) repeat-x;background-size:28px 28px}
.rc:before{top:-27px;transform:scaleY(-1)} .rc:after{bottom:-27px}
.c{text-align:center} .t{font-size:58px;font-weight:700;letter-spacing:.04em}
.s{font-size:24px;color:#6A6C73;margin-top:10px;letter-spacing:.06em}
hr{border:0;border-top:4px dashed #16181D;margin:38px 0}
.li{display:flex;align-items:baseline;gap:14px;font-size:29px;margin:16px 0}
.li i{flex:1;border-bottom:3px dotted #B9BBC0;transform:translateY(-6px)}
.li b{font-weight:700}
.tot{display:flex;justify-content:space-between;font-size:48px;font-weight:700}
.tot b{color:#C4261C}
.bc{display:flex;gap:6px;justify-content:center;height:110px;margin-top:40px}.bc div{background:#16181D}
.stamp{position:absolute;right:-50px;top:-30px;transform:rotate(12deg);border:7px solid #C4261C;color:#C4261C;font-family:Inter,sans-serif;font-weight:900;font-size:56px;padding:10px 26px;border-radius:14px;opacity:.85;letter-spacing:.02em}
.hd{position:absolute;top:60px;right:80px;font-family:Inter,sans-serif;color:#C9CDD6;font-size:26px;font-weight:700}
.hl{position:absolute;top:56px;left:80px;font-family:Inter,sans-serif;color:#fff;font-size:30px;font-weight:800}'''
body=f'''<div class="hl">My first acquisition, itemised.</div><div class="hd">{HANDLE}</div>
<div class="rc"><div class="c"><div class="t">BUSINESS PURCHASE</div><div class="s">RECEIPT · BUYER: JOSH LI · DEAL #001</div></div><hr>{li}<hr>
<div class="tot"><span>OUT OF POCKET</span><b>$0.00</b></div><div class="s c" style="margin-top:24px">THANK YOU FOR SELLING TO ME OVER TIME</div>
<div class="bc">{bars}</div><div class="stamp">SELLER FINANCED</div></div>'''
pages.append(page('5_receipt',1600,2000,css,body))

# ---------- 6. midwit bell curve ----------
import math
pts=' '.join(f'{100+i*7},{1560-980*math.exp(-((i*7-700)/250)**2/2)}' for i in range(201))
SKIN='#F2D3B3'; LINE='#1A1A1A'
def happy(cx,cy):
    return f'''<g transform="translate({cx},{cy})" stroke="{LINE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
<path d="M-120 170 Q -110 60 0 60 Q 110 60 120 170" fill="#7FB3E8"/>
<ellipse cx="0" cy="-20" rx="110" ry="125" fill="{SKIN}"/>
<path d="M-100 -80 Q -60 -150 0 -145 Q 70 -150 105 -75" fill="none"/>
<circle cx="-38" cy="-35" r="9" fill="{LINE}"/><circle cx="38" cy="-35" r="9" fill="{LINE}"/>
<path d="M-55 30 Q 0 95 55 30" fill="#fff"/><path d="M-20 62 Q 0 80 20 62" fill="#E8787A" stroke-width="4"/>
<path d="M-75 5 Q -65 15 -55 8" fill="none" stroke="#E79A8E"/><path d="M75 5 Q 65 15 55 8" fill="none" stroke="#E79A8E"/></g>'''
def stressed(cx,cy):
    return f'''<g transform="translate({cx},{cy})" stroke="{LINE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
<path d="M-130 180 Q -120 70 0 70 Q 120 70 130 180" fill="#C9C9C9"/>
<ellipse cx="0" cy="-15" rx="112" ry="128" fill="{SKIN}"/>
<path d="M-112 -40 L -95 -120 L -60 -95 L -40 -150 L -5 -110 L 25 -155 L 50 -105 L 85 -135 L 100 -80 L 115 -45" fill="#5A4636"/>
<circle cx="-45" cy="-20" r="34" fill="#fff" fill-opacity=".6"/><circle cx="45" cy="-20" r="34" fill="#fff" fill-opacity=".6"/><line x1="-11" y1="-20" x2="11" y2="-20"/>
<path d="M-60 -22 Q -45 -8 -30 -22" fill="none"/><path d="M30 -22 Q 45 -8 60 -22" fill="none"/>
<path d="M-70 -70 L -25 -55" /><path d="M70 -70 L 25 -55"/>
<path d="M-45 14 Q -52 60 -40 90" fill="none" stroke="#5BB7F2" stroke-width="10"/><path d="M45 14 Q 52 60 40 90" fill="none" stroke="#5BB7F2" stroke-width="10"/>
<path d="M-40 70 Q 0 35 40 70 Q 0 55 -40 70 Z" fill="#7A2E2E"/>
<path d="M95 -95 Q 112 -70 98 -55 Q 82 -70 95 -95 Z" fill="#8FD3FF" stroke-width="4"/></g>'''
def sage(cx,cy):
    return f'''<g transform="translate({cx},{cy})" stroke="{LINE}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
<circle cx="0" cy="0" r="190" fill="#F5C542" fill-opacity=".18" stroke="none"/>
<path d="M-150 190 Q -160 -40 -100 -130 Q 0 -230 100 -130 Q 160 -40 150 190 Z" fill="#2B2F3A"/>
<ellipse cx="0" cy="-5" rx="85" ry="105" fill="{SKIN}"/>
<path d="M-50 -20 Q -32 -8 -14 -20" fill="none"/><path d="M14 -20 Q 32 -8 50 -20" fill="none"/>
<path d="M-55 25 Q -40 10 -20 18 L 0 28 L 20 18 Q 40 10 55 25" fill="none"/>
<path d="M-60 40 Q 0 160 60 40 Q 30 70 0 70 Q -30 70 -60 40 Z" fill="#EDEDED"/>
<path d="M-18 55 Q 0 66 18 55" fill="none" stroke-width="5"/></g>'''
css='''body{background:#FFFFFF;color:#111}
.top{position:absolute;left:80px;right:80px;top:60px;display:flex;justify-content:space-between}
h1{margin:0;font-size:96px;font-weight:900;letter-spacing:-.045em;line-height:.98;width:1180px}
h1 .serif{font-size:110px;color:#2D5BFF;letter-spacing:-.01em}
.hd{font-size:26px;font-weight:800;color:#444;margin-top:18px}
svg{position:absolute;left:0;top:0}
.b{position:absolute;font-weight:900;line-height:1.12;text-align:center;letter-spacing:-.01em}
.side{width:400px;font-size:42px;background:#111;color:#fff;padding:30px 28px;border-radius:30px}
.mid{left:440px;top:300px;width:720px;font-size:34px;color:#C4261C;background:#FFF1F0;border:4px solid #C4261C;border-radius:30px;padding:30px 34px}
.pct{position:absolute;top:1590px;font-size:34px;font-weight:900;color:#111;transform:translateX(-50%)}'''
body=f'''<div class="top"><h1>How to buy your first business <span class="serif">with no money</span></h1><div class="hd">{HANDLE}</div></div>
<svg width="1600" height="2000"><polygon points="100,1560 {pts} 1500,1560" fill="#EEF2FF"/><polyline points="{pts}" fill="none" stroke="#2D5BFF" stroke-width="7"/>
<line x1="100" y1="1560" x2="1500" y2="1560" stroke="#111" stroke-width="5"/>
{happy(290,940)}{stressed(800,800)}{sage(1310,920)}</svg>
<div class="b side" style="left:90px;top:1170px">“Ask the owner if you can pay him over time.”</div>
<div class="b side" style="right:90px;top:1170px;background:#2D5BFF">“Ask the owner if you can pay him over time.”</div>
<div class="b mid">“You need a 30% deposit, an 800 credit score, an MBA, three investors, a 40-page business plan and ten years in the industry first.”</div>
<div class="pct" style="left:290px">first-timer</div><div class="pct" style="left:800px">overthinker</div><div class="pct" style="left:1310px">done it twice</div>'''
pages.append(page('6_midwit',1600,2000,css,body))


open(OUT+'/list.txt','w').write('\n'.join(f'{n} {w} {h}' for n,w,h in pages))
