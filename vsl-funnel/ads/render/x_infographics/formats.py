import base64, sys, os, math, random
D=sys.argv[1]; OUT=D+'/fmt'; os.makedirs(OUT,exist_ok=True)
JOSH='data:image/png;base64,'+base64.b64encode(open(D+'/josh_sq.png','rb').read()).decode()
FONTS='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@500;700&display=swap">'
BASE='''*{box-sizing:border-box}body{margin:0;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.serif{font-family:'Instrument Serif',serif;font-style:italic;font-weight:400}
.mono{font-family:'JetBrains Mono',monospace}'''
def page(name,w,h,css,body):
    open(f'{OUT}/{name}.html','w').write(f'<!doctype html><meta charset="utf-8">{FONTS}<style>{BASE}body{{width:{w}px;height:{h}px;position:relative;overflow:hidden}}{css}.hd{{position:fixed!important;top:22px!important;right:80px!important;margin:0!important;font-size:22px!important;opacity:.8}}</style>{body}')
    return name,w,h
pages=[]
HANDLE='Josh Li · G&amp;L M&amp;A · Founder, JC Health Group'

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
 ("Bank + seller note","",.54,.72,"p"),
 ("Bank + seller rollover","",.46,.47,"n"),
 ("Existing business + bank<br>+ seller note","",.80,.80,"p"),
 ("Equity investor","Their money, a slice of you",.70,.30,"n"),
 ("Family money","Every holiday is a board meeting",.84,.38,"n"),
 ("Outside guarantor + bank<br>+ seller note","",.85,.63,"p"),
 ("Search fund","Investors own most of it",.85,.20,"n"),
 ("Private equity backing","They own the majority",.88,.07,"n"),
 ("Sweat equity","Work for a slice",.66,.13,"n"),
]
nodes=''
for n,s,x,y,k in items:
    X,Y=px(x,y)
    nodes+=f'<div class="it {"path" if k=="p" else ""}" style="left:{X}px;top:{Y}px"><div class="dot"></div><b>{n}</b></div>'
jx,jy=px(.88,.885)
P=[px(.24,.70),px(.54,.72),px(.85,.63)]
cx,cy=px(.5,.5)
grid=''.join(f'<line x1="{L+i*(R-L)/10}" y1="{T}" x2="{L+i*(R-L)/10}" y2="{B}"/>' for i in range(11))+''.join(f'<line x1="{L}" y1="{T+i*(B-T)/10}" x2="{R}" y2="{T+i*(B-T)/10}"/>' for i in range(11))
css=f'''body{{background:#0B0D12;color:#EDEFF3}}
.glow{{position:absolute;right:-300px;top:-200px;width:1300px;height:1200px;background:radial-gradient(closest-side,rgba(245,183,0,.20),rgba(245,183,0,0))}}
h1{{position:absolute;left:110px;top:60px;margin:0;width:1500px;font-size:104px;line-height:1;font-weight:900;letter-spacing:-.04em;line-height:1}}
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
.pulse{{position:relative;width:30px;height:30px}} .pulse i{{position:absolute;inset:0;border-radius:50%;border:4px solid #F5C542}} .pulse i:nth-child(1){{background:#F5C542;box-shadow:0 0 60px rgba(245,197,66,.9)}} .pulse i:nth-child(2){{inset:-14px;opacity:.45}} .pulse i:nth-child(3){{display:none}}
.josh b{{margin-top:22px;font-size:34px;font-weight:900;letter-spacing:-.02em}} .josh span{{font-size:24px;color:#F5C542;font-weight:700;margin-top:4px}}
.note{{position:absolute;font-size:24px;color:#F5C542;font-weight:600;line-height:1.3}}
.ft{{position:absolute;left:110px;bottom:46px;font-size:22px;color:#5C6373}}'''
body=f'''<div class="glow"></div>
<h1>How to buy a business<br>without your money</h1>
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
<div class="josh"><div class="pulse"><i></i><i></i><i></i></div><b>100% seller finance</b><span>The Hallelujah structure</span></div>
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
body=f'''<h1>Same business.<br>3 ways to pay for it.</h1>

<div class="hd">{HANDLE}</div>
<div class="cols">
{bar("<b>Bank + deposit.</b> The way most people think it works.","EXAMPLE A",[("Your cash",30)+YOU,("Bank loan",70)+BANK])}
{bar("<b>The guarantor stack.</b> A board member guarantees the bank loan. The seller finances the rest.","EXAMPLE B",[("Seller note",30)+NOTE,("Bank loan, guaranteed by an outsider",70)+BANK])}
{bar("<b>Josh's first deal.</b> No personal guarantee. 7 years at 4%. First repayment 9 months in.","REAL DEAL",[("Seller finance",100)+NOTE],True)}
</div>
'''

pages.append(page('2_capital_stack',W,H,css,body))

# ---------- 3. tier list ----------
tiers=[("S","#FF5F5F",[("100% seller finance",""),("Outside guarantor + bank + seller note",""),("Existing business + bank + seller note","")]),
 ("A","#FFA654",[("Bank + seller note",""),("SBA + seller note on standby","US · note covers part of the deposit")]),
 ("B","#FFD66B",[("SBA 7(a) loan","US · ~10% down"),("Earn-out","pay part later, if it performs"),("Bank + seller rollover","")]),
 ("C","#C7E86B",[("Bank loan alone","big deposit"),("Equity investor","you give up a slice"),("Search fund","investors own most")]),
 ("D","#6BD3E8",[("Home equity loan","your house on the line"),("Family money","awkward holidays")]),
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
body=f'''<div class="top"><h1>Funding a business buy, ranked</h1><div class="hd">{HANDLE}</div></div>

<div class="list">{rows}</div>
'''
pages.append(page('3_tier_list',W,H,css,body))

# ---------- 4. iceberg (deep) ----------
IW,IH=1600,3400; WL=560
levels=[("THE TIP",["Find a business for sale","Get a bank loan","Pay a 20–30% deposit"]),
 ("SHALLOW",["Seller finance exists","Earn-outs","The seller keeps a slice"]),
 ("BELOW THE SURFACE",["Buy your competitor","$5M + $5M = $10M overnight","Inorganic growth"]),
 ("DEEP",["Bankers have quarterly quotas","$100M is easier to borrow than $1M","Never ask “how much can you give me?”"]),
 ("DEEPER",["Answer every question up front","Profit covers repayments 1.5x","Banks want a guarantor or an existing business"]),
 ("THE TRENCH",["Email reception, not the owner","Google “[industry] near me”, zoom out 50km","Call 100. It takes one."]),
 ("THE DARK ZONE",["Build a board before your first deal","Recruit a guarantor onto your board","You inherit the culture. Expect resignations."]),
 ("THE PRESSURE ZONE",["Offer more than the asking price","Ask for time, not a discount","Something over time beats nothing"]),
 ("THE BOTTOM",["No personal guarantee","No security","First repayment 9 months in","7 years at 4%"]),
]
ABY=[("The Hallelujah structure","100% seller finance"),("The guarantor structure","A board member guarantees 70% commercial debt + 30% seller finance")]
y0=WL+150; step=(IH-y0-620)/(len(levels)-1)
lv=''
for i,(t,xs) in enumerate(levels):
    y=WL-250 if i==0 else y0+(i-1)*step+40
    k='tip' if i==0 else ''
    lv+=f'<div class="lv {k}" style="top:{y}px"><div class="lt">{t}</div><div class="xs">'+''.join(f'<span>{x}</span>' for x in xs)+'</div></div>'
aby=''.join(f'<div class="ab"><b>{a}</b><span>{b}</span></div>' for a,b in ABY)
tip=[(500,WL),(580,450),(650,400),(710,280),(770,330),(840,230),(910,310),(970,280),(1060,410),(1110,WL)]
under=[(500,WL),(300,860),(180,1300),(150,1800),(260,2300),(430,2700),(640,2950),(900,3000),(1150,2860),(1340,2500),(1450,1950),(1430,1350),(1330,860),(1110,WL)]
P=lambda pts:' '.join(f'{x},{y}' for x,y in pts)
facets=''.join(f'<polygon points="{p}" fill="{f}"/>' for p,f in [
 ('710,280 650,400 770,330','#FFFFFF'),(f'770,330 650,400 720,{WL}','#DDEFFC'),('840,230 770,330 910,310','#FFFFFF'),
 (f'910,310 770,330 880,{WL}','#C9E5FA'),('970,280 910,310 1060,410','#EEF8FF'),(f'1060,410 910,310 1010,{WL}','#B4D9F5'),
 (f'580,450 500,{WL} 650,400','#E6F4FE'),(f'1060,410 1110,{WL} 1010,{WL}','#A9D2F2')])
import random; random.seed(4)
uf=''
for (a,b) in zip(under[:-1],under[1:]):
    cx,cy=800+random.randint(-150,150),(a[1]+b[1])/2*0.55+900
    uf+=f'<polygon points="{a[0]},{a[1]} {b[0]},{b[1]} {cx},{cy}" fill="rgba(170,220,255,{random.uniform(.03,.09):.3f})"/>'
bub=''.join(f'<circle cx="{random.randint(80,1520)}" cy="{random.randint(WL+80,IH-200)}" r="{random.choice([3,4,5,7])}" fill="none" stroke="rgba(200,235,255,.25)" stroke-width="2"/>' for _ in range(60))
css=f'''body{{background:linear-gradient(180deg,#F2FAFF 0px,#CDEBFF {WL}px,#1D7AC4 {WL}px,#0E4E8F 1000px,#083366 1600px,#041C3D 2300px,#020C1D 2900px,#000207 {IH}px);color:#fff}}
.top{{position:absolute;left:80px;right:80px;top:60px;display:flex;justify-content:space-between;align-items:flex-start;color:#0A2340;z-index:2}}
h1{{margin:0;font-size:112px;font-weight:900;letter-spacing:-.045em;line-height:.95}}
.hd{{font-size:26px;font-weight:800;margin-top:18px}}
svg{{position:absolute;left:0;top:0}}
.lv{{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:14px;z-index:2}}
.lt{{font-size:24px;font-weight:900;letter-spacing:.24em;color:rgba(255,255,255,.55)}}
.xs{{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;max-width:1360px}}
.xs span{{font-size:34px;font-weight:800;letter-spacing:-.01em;padding:14px 28px;border-radius:999px;background:rgba(6,30,60,.6);border:2px solid rgba(160,215,255,.32);box-shadow:0 10px 30px rgba(0,0,0,.25)}}
.tip .lt{{color:#0A2340;opacity:.6}} .tip .xs span{{background:#0A2340;border-color:#0A2340;color:#fff}}
.aby{{position:absolute;left:80px;right:80px;bottom:110px;display:flex;flex-direction:column;align-items:center;gap:22px;z-index:2}}
.aby .lt{{color:#F5C542;opacity:1;font-size:30px;letter-spacing:.3em}}
.ab{{width:100%;border-radius:34px;padding:34px 44px;background:linear-gradient(180deg,#FFE7A0,#F5C542 60%,#D99A00);color:#1A1405;box-shadow:0 0 80px rgba(245,197,66,.45),inset 0 2px 0 rgba(255,255,255,.7);text-align:center}}
.ab b{{display:block;font-size:56px;font-weight:900;letter-spacing:-.03em}} .ab span{{display:block;font-size:36px;font-weight:800;margin-top:6px;opacity:.85}}'''
body=f'''<svg width="{IW}" height="{IH}">
<defs><linearGradient id="ug" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ED4FA" stop-opacity=".5"/><stop offset=".45" stop-color="#3E8FD0" stop-opacity=".18"/><stop offset="1" stop-color="#0A2E5C" stop-opacity=".06"/></linearGradient>
<linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#BFE2FB"/></linearGradient>
<radialGradient id="ray" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#BFE6FF" stop-opacity=".28"/><stop offset="1" stop-color="#BFE6FF" stop-opacity="0"/></radialGradient>
<radialGradient id="gold" cx=".5" cy="1" r=".6"><stop offset="0" stop-color="#F5C542" stop-opacity=".35"/><stop offset="1" stop-color="#F5C542" stop-opacity="0"/></radialGradient></defs>
<rect x="0" y="{WL}" width="{IW}" height="1200" fill="url(#ray)"/>
<rect x="0" y="{IH-900}" width="{IW}" height="900" fill="url(#gold)"/>
<polygon points="{P(under)}" fill="url(#ug)" stroke="rgba(190,230,255,.3)" stroke-width="3"/>{uf}{bub}
<polygon points="{P(tip)}" fill="url(#tg)"/>{facets}
<path d="M0 {WL} Q 100 {WL-14} 200 {WL} T 400 {WL} T 600 {WL} T 800 {WL} T 1000 {WL} T 1200 {WL} T 1400 {WL} T 1600 {WL} V {WL+30} H 0 Z" fill="#2E8BD6" opacity=".9"/>
<line x1="0" y1="{WL+2}" x2="{IW}" y2="{WL+2}" stroke="#E6F6FF" stroke-width="4" opacity=".8"/>
</svg>
<div class="top"><h1>The acquisition<br>iceberg</h1><div class="hd">{HANDLE}</div></div>
{lv}
<div class="aby"><div class="lt">THE ABYSS</div>{aby}</div>'''
pages.append(page('4_iceberg',IW,IH,css,body))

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
SK='#F4F1EC'; LN='#111'
def brainlet(cx,cy):
    return f'''<g transform="translate({cx},{cy})" stroke="{LN}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">
<path d="M-115 200 Q -110 95 -40 80 L 40 80 Q 110 95 115 200" fill="#fff"/>
<path d="M-60 -150 Q -120 -120 -118 -30 Q -115 60 -40 95 Q 0 110 40 95 Q 112 60 110 -30 Q 108 -125 50 -150 Q 0 -168 -60 -150 Z" fill="{SK}"/>
<path d="M-30 -165 Q -20 -190 0 -192 Q 22 -188 28 -164" />
<ellipse cx="-42" cy="-30" rx="26" ry="30" fill="#fff"/><ellipse cx="42" cy="-30" rx="26" ry="30" fill="#fff"/>
<circle cx="-38" cy="-24" r="9" fill="{LN}"/><circle cx="46" cy="-24" r="9" fill="{LN}"/>
<path d="M-8 -5 Q 0 18 8 -2"/>
<path d="M-62 30 Q 0 90 62 30 Q 0 55 -62 30 Z" fill="#fff"/>
<path d="M-90 -60 Q -100 -40 -92 -20"/><path d="M90 -60 Q 100 -40 92 -20"/></g>'''
def crier(cx,cy):
    return f'''<g transform="translate({cx},{cy})" stroke="{LN}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">
<path d="M-120 200 Q -115 100 -45 85 L 45 85 Q 115 100 120 200" fill="#fff"/>
<path d="M-70 -140 Q -125 -100 -120 -10 Q -112 70 -40 100 Q 0 112 40 100 Q 112 70 118 -10 Q 125 -100 70 -140 Q 0 -165 -70 -140 Z" fill="{SK}"/>
<path d="M-60 -150 Q 0 -175 60 -150" />
<circle cx="-45" cy="-25" r="36" fill="#fff" fill-opacity=".35"/><circle cx="45" cy="-25" r="36" fill="#fff" fill-opacity=".35"/><path d="M-9 -28 Q 0 -34 9 -28"/>
<path d="M-118 -30 L -81 -27"/><path d="M118 -30 L 81 -27"/>
<path d="M-62 -28 Q -45 -18 -28 -28"/><path d="M28 -28 Q 45 -18 62 -28"/>
<path d="M-75 -70 Q -45 -82 -20 -64"/><path d="M75 -70 Q 45 -82 20 -64"/>
<path d="M-45 12 C -55 50 -35 70 -50 110" stroke="#4AA8F0" stroke-width="9"/><path d="M45 12 C 55 50 35 70 50 110" stroke="#4AA8F0" stroke-width="9"/>
<path d="M-38 62 Q 0 30 38 62 L 30 74 Q 0 56 -30 74 Z" fill="#5E1F1F"/>
<path d="M-6 0 Q 0 16 6 2"/></g>'''
def monk(cx,cy):
    return f'''<g transform="translate({cx},{cy})" stroke="{LN}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none">
<circle r="210" fill="#F5C542" fill-opacity=".16" stroke="none"/>
<path d="M-160 210 Q -170 -40 -105 -140 Q 0 -250 105 -140 Q 170 -40 160 210 Z" fill="#1B1B1F"/>
<path d="M-80 -60 Q -95 40 -40 95 Q 0 115 40 95 Q 95 40 80 -60 Q 40 -110 0 -110 Q -40 -110 -80 -60 Z" fill="{SK}"/>
<circle cx="-34" cy="-12" r="11" fill="#9BE7FF" stroke="none"/><circle cx="34" cy="-12" r="11" fill="#9BE7FF" stroke="none"/>
<circle cx="-34" cy="-12" r="22" fill="#9BE7FF" fill-opacity=".25" stroke="none"/><circle cx="34" cy="-12" r="22" fill="#9BE7FF" fill-opacity=".25" stroke="none"/>
<path d="M-58 -42 L -14 -32"/><path d="M58 -42 L 14 -32"/>
<path d="M-6 8 Q 0 26 6 10"/><path d="M-26 52 Q 0 62 26 52"/></g>'''
css='''body{background:#FFFFFF;color:#111}
.top{position:absolute;left:80px;right:80px;top:60px;display:flex;justify-content:space-between}
h1{margin:0;font-size:96px;font-weight:900;letter-spacing:-.045em;line-height:.98;width:1180px}
.hd{font-size:26px;font-weight:800;color:#444;margin-top:18px}
svg{position:absolute;left:0;top:0}
.b{position:absolute;font-weight:900;line-height:1.12;text-align:center;letter-spacing:-.01em}
.side{width:400px;font-size:42px;background:#111;color:#fff;padding:30px 28px;border-radius:30px}
.mid{left:440px;top:300px;width:720px;font-size:34px;color:#C4261C;background:#FFF1F0;border:4px solid #C4261C;border-radius:30px;padding:30px 34px}
.pct{position:absolute;top:1590px;font-size:34px;font-weight:900;color:#111;transform:translateX(-50%)}'''
body=f'''<div class="top"><h1>How to buy your first business with no money</h1><div class="hd">{HANDLE}</div></div>
<svg width="1600" height="2000"><polygon points="100,1560 {pts} 1500,1560" fill="#EEF2FF"/><polyline points="{pts}" fill="none" stroke="#2D5BFF" stroke-width="7"/>
<line x1="100" y1="1560" x2="1500" y2="1560" stroke="#111" stroke-width="5"/>
{brainlet(290,920)}{crier(800,800)}{monk(1310,900)}</svg>
<div class="b side" style="left:90px;top:1170px">“Ask the owner if you can pay him over time.”</div>
<div class="b side" style="right:90px;top:1170px;background:#2D5BFF">“Ask the owner if you can pay him over time.”</div>
<div class="b mid">“You need a 30% deposit, an 800 credit score, an MBA, three investors, a 40-page business plan and ten years in the industry first.”</div>
<div class="pct" style="left:290px">IQ 55</div><div class="pct" style="left:800px">IQ 100</div><div class="pct" style="left:1310px">IQ 145</div>'''
pages.append(page('6_midwit',1600,2000,css,body))

# ---------- 7. dealmakers ----------
dm=[("JR","John D. Rockefeller","Standard Oil","Bought out his rivals, one refinery at a time","Roll up the competition"),
 ("HS","Henry Singleton","Teledyne","Used expensive stock to buy 130 companies in the 1960s","Pay with paper"),
 ("WB","Warren Buffett","Berkshire Hathaway","Used insurance float to buy whole companies","Other people's money, forever"),
 ("JM","John Malone","TCI","Rolled up cable systems with debt and tax smarts","Leverage the cash flow"),
 ("KKR","Kohlberg Kravis Roberts","RJR Nabisco, 1989","$25B leveraged buyout, the biggest of its era","Borrow against the target"),
 ("ML","Mark Leonard","Constellation Software","Buys small software companies and never sells","Buy small, hold forever"),
 ("JL","Josh Li","Founder, JC Health Group · G&amp;L M&amp;A","Bought 2 companies at 25, 100% seller financed","Let the seller be the bank")]
cards=''
for i,(m,n,c,what,move) in enumerate(dm):
    gold=' gold' if m=='JL' else ''
    cards+=f'<div class="cd{gold}"><div class="mv">{move}</div><div class="who"><div class="mo">{m}</div><div><b>{n}</b><span>{c}</span></div></div><p>{what}</p></div>'
css='''body{background:#0E0F12;color:#F2F2F2}
.top{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between}
h1{margin:0;font-size:100px;font-weight:900;letter-spacing:-.045em;line-height:.96}
.hd{font-size:26px;font-weight:800;color:#9AA0AA;margin-top:18px}
.g{position:absolute;left:80px;right:80px;top:330px;bottom:80px;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:22px}
.cd{background:#17191E;border:2px solid #262A31;border-radius:28px;padding:30px 34px;display:flex;flex-direction:column;justify-content:space-between}
.cd.gold{grid-column:span 2;background:linear-gradient(135deg,#FFE7A0,#F5C542 55%,#D99A00);color:#1A1405;border-color:#FFE9A8;box-shadow:0 0 90px rgba(245,197,66,.35)}
.mv{font-size:44px;font-weight:900;letter-spacing:-.03em;line-height:1.02}
.gold .mv{font-size:64px}
.who{display:flex;align-items:center;gap:18px}
.mo{width:70px;height:70px;border-radius:50%;background:#262A31;display:grid;place-items:center;font-weight:900;font-size:24px;color:#F5C542;flex:none}
.gold .mo{background:#1A1405}
.who b{display:block;font-size:30px;font-weight:800} .who span{display:block;font-size:24px;font-weight:700;color:#8C929C}
.gold .who span{color:#5A4300}
.cd p{margin:0;font-size:27px;font-weight:700;color:#C9CDD4;line-height:1.25}
.gold p{color:#2A2006;font-size:32px}'''
body=f'''<div class="top"><h1>7 dealmakers.<br>7 ways to buy a company.</h1><div class="hd">{HANDLE}</div></div><div class="g">{cards}</div>'''
pages.append(page('7_dealmakers',1600,2000,css,body))

# ---------- 8. flowchart ----------
css='''body{background:#F7F7F4;color:#111}
.top{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between}
h1{margin:0;font-size:104px;font-weight:900;letter-spacing:-.045em;line-height:.96}
.hd{font-size:26px;font-weight:800;color:#555;margin-top:18px}
svg{position:absolute;left:0;top:0}
.n{position:absolute;transform:translate(-50%,-50%);text-align:center;font-weight:900;letter-spacing:-.02em;line-height:1.1}
.q{background:#111;color:#fff;font-size:38px;padding:26px 36px;border-radius:24px;width:640px}
.no{background:#fff;color:#C4261C;border:5px solid #C4261C;font-size:34px;padding:20px 28px;border-radius:22px;width:380px}
.yes{background:linear-gradient(180deg,#FFE7A0,#F5C542);color:#1A1405;font-size:46px;padding:30px 40px;border-radius:28px;width:640px;box-shadow:0 20px 60px rgba(245,183,0,.35)}
.lb{position:absolute;font-size:30px;font-weight:900;transform:translate(-50%,-50%);background:#F7F7F4;padding:0 10px}'''
Y=[420,700,980,1260,1540,1820]; X=560; XN=1250
qs=["Is it profitable?","Does the profit cover repayments 1.5x?","Will the seller finance part of it?","Will a bank lend the rest?","Is the owner tired, with no succession plan?"]
nos=["Walk away","Ask for a longer term or a lower price","Find a guarantor or another seller","Ask the seller to finance more",""]
nodes=''.join(f'<div class="n q" style="left:{X}px;top:{y}px">{q}</div>' for q,y in zip(qs,Y))
nodes+=''.join(f'<div class="n no" style="left:{XN}px;top:{y}px">{t}</div>' for t,y in zip(nos[:4],Y))
nodes+=f'<div class="n yes" style="left:{X}px;top:{Y[5]}px">Buy it. With their money.</div>'
lines=''.join(f'<line x1="{X}" y1="{Y[i]+60}" x2="{X}" y2="{Y[i+1]-62}" stroke="#111" stroke-width="6" marker-end="url(#a)"/>' for i in range(5))
lines+=''.join(f'<line x1="{X+330}" y1="{y}" x2="{XN-200}" y2="{y}" stroke="#C4261C" stroke-width="6" marker-end="url(#r)"/>' for y in Y[:4])
lbls=''.join(f'<div class="lb" style="left:{X+50}px;top:{(Y[i]+Y[i+1])/2}px">YES</div>' for i in range(5))
lbls+=''.join(f'<div class="lb" style="left:{(X+330+XN-200)/2}px;top:{y-34}px;color:#C4261C">NO</div>' for y in Y[:4])
body=f'''<svg width="1600" height="2000"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#111"/></marker>
<marker id="r" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#C4261C"/></marker></defs>{lines}</svg>
<div class="top"><h1>Should you buy<br>this business?</h1><div class="hd">{HANDLE}</div></div>{nodes}{lbls}'''
pages.append(page('8_flowchart',1600,2000,css,body))

# ---------- 9. periodic table ----------
groups={"Funding":"#F5C542","Terms":"#7AD9A8","Sourcing":"#6FA8FF","Banks":"#FF8A8A","After you buy":"#C3A6FF"}
els=[("Sf","Seller finance","Funding"),("Sn","Seller note","Funding"),("Cd","Commercial debt","Funding"),("Gu","Guarantor","Funding"),("Ro","Rollover equity","Funding"),("Eo","Earn-out","Funding"),
 ("Pg","Personal guarantee","Terms"),("Se","Security","Terms"),("Ph","Payment holiday","Terms"),("Dc","1.5x debt cover","Terms"),("Tm","Term","Terms"),("Ir","Interest rate","Terms"),
 ("Nm","“Near me”","Sourcing"),("Cc","Cold call","Sourcing"),("Rc","Reception email","Sourcing"),("Kp","Kingpin","Sourcing"),("Bd","Board","Sourcing"),("Fs","Fire sale","Sourcing"),
 ("Qu","Quota","Banks"),("Fc","Free cash flow","Banks"),("Tx","Tax paid","Banks"),("Su","Super paid","Banks"),("Bn","Bankable story","Banks"),("Up","Up-front answers","Banks"),
 ("Ig","Inorganic growth","After you buy"),("Cu","Culture","After you buy"),("Op","Optimise","After you buy"),("Fl","Flip","After you buy"),("Ho","Hold","After you buy"),("Mm","Make money","After you buy")]
tiles=''.join(f'<div class="t" style="--c:{groups[g]}"><i>{i+1}</i><b>{s}</b><span>{n}</span></div>' for i,(s,n,g) in enumerate(els))
leg=''.join(f'<div class="lg"><em style="background:{c}"></em>{g}</div>' for g,c in groups.items())
css='''body{background:#0F1115;color:#fff}
.top{position:absolute;left:70px;right:70px;top:64px;display:flex;justify-content:space-between}
h1{margin:0;font-size:96px;font-weight:900;letter-spacing:-.045em;line-height:.96}
.hd{font-size:26px;font-weight:800;color:#9AA0AA;margin-top:18px}
.grid{position:absolute;left:70px;right:70px;top:340px;display:grid;grid-template-columns:repeat(6,1fr);gap:14px}
.t{aspect-ratio:1/1.12;background:color-mix(in srgb,var(--c) 18%,#14171C);border:3px solid var(--c);border-radius:18px;padding:14px 16px;display:flex;flex-direction:column;justify-content:space-between;position:relative}
.t i{font-style:normal;font-size:20px;font-weight:800;color:var(--c)} .t b{font-size:84px;font-weight:900;letter-spacing:-.04em;line-height:1;color:#fff}
.t span{font-size:20px;font-weight:800;color:#E6E8EC;line-height:1.1}
.legend{position:absolute;left:70px;right:70px;bottom:80px;display:flex;flex-wrap:wrap;gap:16px 34px;justify-content:center}
.lg{display:flex;align-items:center;gap:12px;font-size:30px;font-weight:900} .lg em{width:30px;height:30px;border-radius:8px}'''
body=f'''<div class="top"><h1>The periodic table<br>of acquisitions</h1><div class="hd">{HANDLE}</div></div><div class="grid">{tiles}</div><div class="legend">{leg}</div>'''
pages.append(page('9_periodic',1600,2000,css,body))

# ---------- 10. radius map ----------
CX,CY=800,1150
rings=''.join(f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="none" stroke="#F5C542" stroke-opacity="{o}" stroke-width="4" stroke-dasharray="{d}"/>' for r,o,d in [(250,.9,"0"),(480,.6,"16 12"),(700,.35,"16 12")])
random.seed(9)
roads=''.join(f'<path d="M{random.randint(-100,1700)} {random.randint(300,2100)} Q {random.randint(0,1600)} {random.randint(300,2000)} {random.randint(-100,1700)} {random.randint(300,2100)}" stroke="#232833" stroke-width="{random.choice([6,10,16])}" fill="none"/>' for _ in range(22))
dots=''.join(f'<circle cx="{CX+math.cos(a)*r}" cy="{CY+math.sin(a)*r}" r="9" fill="#5C6475"/>' for a,r in [(random.uniform(0,6.28),random.uniform(120,690)) for _ in range(40)])
pins=[(-0.9,330,"Tired owner, 30 years in",False),(2.3,560,"No succession plan",False),(0.5,620,"Your biggest competitor",False),(-2.4,600,"Burnt out, wants out",False),(1.4,420,"The local kingpin",True)]
pinh=''
for a,r,t,g in pins:
    x,y=CX+math.cos(a)*r,CY+math.sin(a)*r
    pinh+=f'<div class="pin{" g" if g else ""}" style="left:{x}px;top:{y}px"><div class="pt"></div><b>{t}</b></div>'
css='''body{background:#12151B;color:#fff}
.top{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between;z-index:3}
h1{margin:0;font-size:100px;font-weight:900;letter-spacing:-.045em;line-height:.96}
.hd{font-size:26px;font-weight:800;color:#9AA0AA;margin-top:18px}
svg{position:absolute;left:0;top:0}
.rl{position:absolute;font-size:30px;font-weight:900;color:#F5C542;transform:translate(-50%,-50%);background:#12151B;padding:2px 12px;border-radius:10px}
.you{position:absolute;left:800px;top:1150px;transform:translate(-50%,-50%);width:150px;height:150px;border-radius:50%;background:#fff;color:#111;display:grid;place-items:center;font-size:40px;font-weight:900;box-shadow:0 0 0 14px rgba(255,255,255,.15),0 0 0 30px rgba(255,255,255,.06)}
.pin{position:absolute;display:flex;flex-direction:column;align-items:center;transform:translate(-50%,-100%)}
.pin .pt{width:46px;height:46px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:#fff;margin-bottom:-2px;order:2}
.pin b{order:1;font-size:30px;font-weight:900;background:#fff;color:#111;padding:10px 18px;border-radius:14px;margin-bottom:12px;white-space:nowrap}
.pin.g .pt{background:#F5C542;box-shadow:0 0 40px rgba(245,197,66,.8)} .pin.g b{background:#F5C542;font-size:38px}'''
body=f'''<svg width="1600" height="2000">{roads}{dots}{rings}</svg>
<div class="top"><h1>Your next acquisition<br>is within 50km.</h1><div class="hd">{HANDLE}</div></div>
<div class="rl" style="left:{CX}px;top:{CY-250}px">10km</div><div class="rl" style="left:{CX}px;top:{CY-480}px">25km</div><div class="rl" style="left:{CX}px;top:{CY-700}px">50km</div>
<div class="you">YOU</div>{pinh}'''
pages.append(page('10_radius',1600,2000,css,body))

# ---------- 11. two paths ----------
rows=[("DAY 1","0 clients. A lease, a logo and hope.","Clients, staff and revenue from the first morning."),
 ("MONTH 6","Still figuring out what sells.","Fixing what the last owner ignored."),
 ("YEAR 1","Hoping to break even.","The business is paying the seller back."),
 ("YEAR 3","Maybe a real business.","Buying the competitor down the road.")]
rr=''.join(f'<div class="r"><div class="w">{w}</div><div class="a">{a}</div><div class="bb">{b}</div></div>' for w,a,b in rows)
css='''body{background:#F4F1EA;color:#111}
.top{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between}
h1{margin:0;font-size:104px;font-weight:900;letter-spacing:-.045em;line-height:.96}
.hd{font-size:26px;font-weight:800;color:#555;margin-top:18px}
.hdr{position:absolute;left:80px;right:80px;top:350px;display:grid;grid-template-columns:200px 1fr 1fr;gap:20px}
.hdr div{font-size:44px;font-weight:900;letter-spacing:-.02em;padding:22px 26px;border-radius:22px}
.hdr .x1{background:#fff;border:4px solid #111} .hdr .x2{background:#111;color:#F5C542}
.rows{position:absolute;left:80px;right:80px;top:500px;bottom:80px;display:grid;grid-auto-rows:1fr;gap:20px}
.r{display:grid;grid-template-columns:200px 1fr 1fr;gap:20px}
.w{display:grid;place-items:center;font-size:30px;font-weight:900;letter-spacing:.08em;background:#E4DED1;border-radius:22px;text-align:center}
.a,.bb{display:flex;align-items:center;padding:26px 30px;border-radius:22px;font-size:40px;font-weight:900;letter-spacing:-.02em;line-height:1.1}
.a{background:#fff;border:4px solid #111;color:#555}
.bb{background:linear-gradient(135deg,#FFE7A0,#F5C542);color:#1A1405}'''
body=f'''<div class="top"><h1>Start one<br>or buy one?</h1><div class="hd">{HANDLE}</div></div>
<div class="hdr"><div></div><div class="x1">Start from scratch</div><div class="x2">Buy with seller finance</div></div><div class="rows">{rr}</div>'''
pages.append(page('11_two_paths',1600,2000,css,body))


open(OUT+'/list.txt','w').write('\n'.join(f'{n} {w} {h}' for n,w,h in pages))
