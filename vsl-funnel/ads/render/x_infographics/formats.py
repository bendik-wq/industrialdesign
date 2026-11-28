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
 ("Bank + seller note","+ seller note replaces your deposit",.60,.72,"p"),
 ("Bank + seller note + rollover","+ seller rolls equity: $0 in, give a slice",.82,.62,"p"),
 ("Equity investor","Their money, a slice of you",.70,.30,"n"),
 ("Family money","Every holiday is a board meeting",.84,.38,"n"),
 ("Search fund","Investors own most of it",.85,.20,"n"),
 ("Private equity backing","They own the majority",.88,.07,"n"),
 ("Sweat equity","Work for a slice",.66,.13,"n"),
]
nodes=''
for n,s,x,y,k in items:
    X,Y=px(x,y)
    nodes+=f'<div class="it {"path" if k=="p" else ""}" style="left:{X}px;top:{Y}px"><div class="dot"></div><b>{n}</b><span>{s}</span></div>'
jx,jy=px(.9,.86)
P=[px(.24,.70),px(.60,.72),px(.82,.62)]
cx,cy=px(.5,.5)
grid=''.join(f'<line x1="{L+i*(R-L)/10}" y1="{T}" x2="{L+i*(R-L)/10}" y2="{B}"/>' for i in range(11))+''.join(f'<line x1="{L}" y1="{T+i*(B-T)/10}" x2="{R}" y2="{T+i*(B-T)/10}"/>' for i in range(11))
css=f'''body{{background:#0B0D12;color:#EDEFF3}}
.glow{{position:absolute;right:-300px;top:-200px;width:1300px;height:1200px;background:radial-gradient(closest-side,rgba(245,183,0,.20),rgba(245,183,0,0))}}
h1{{position:absolute;left:110px;top:70px;margin:0;width:1500px;font-size:96px;font-weight:900;letter-spacing:-.04em;line-height:1}}
h1 .serif{{color:#F5C542;font-size:108px;letter-spacing:-.01em}}
.sub{{position:absolute;left:114px;top:300px;font-size:32px;color:#8C93A3;font-weight:500}}
.hd{{position:absolute;right:110px;top:92px;font-size:30px;font-weight:700;color:#C9CDD6}}
.q{{position:absolute;font-size:28px;font-weight:600;color:#5C6373;letter-spacing:.02em}}
.ax{{position:absolute;font-size:30px;font-weight:800;color:#EDEFF3;background:#0B0D12;padding:6px 14px;border:2px solid #2A2F3A;border-radius:999px}}
.it{{position:absolute;transform:translate(-50%,-14px);display:flex;flex-direction:column;align-items:center;text-align:center;white-space:nowrap}}
.it .dot{{width:22px;height:22px;border-radius:50%;background:#EDEFF3;box-shadow:0 0 0 6px rgba(237,239,243,.12);margin-bottom:12px}}
.it b{{font-size:30px;font-weight:700;background:#0B0D12;padding:0 8px;border-radius:8px}} .it span{{font-size:23px;color:#8C93A3;font-weight:500;background:#0B0D12;padding:0 8px}}
.it.path .dot{{background:#F5C542;box-shadow:0 0 0 7px rgba(245,197,66,.22),0 0 30px rgba(245,197,66,.6)}} .it.path b{{color:#F5C542}}
.josh{{position:absolute;left:{jx}px;top:{jy}px;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;white-space:nowrap}}
.ph{{width:230px;height:230px;border-radius:50%;background:radial-gradient(circle at 50% 40%,#FFE08A,#F5B700 55%,#A87400);padding:7px;box-shadow:0 0 0 3px #0B0D12,0 0 0 6px #F5C542,0 0 90px rgba(245,183,0,.55)}}
.ph div{{width:100%;height:100%;border-radius:50%;background:url({JOSH}) center 20%/cover, linear-gradient(160deg,#2B3550,#151A26);}}
.josh b{{margin-top:22px;font-size:40px;font-weight:900;letter-spacing:-.02em}} .josh span{{font-size:27px;color:#F5C542;font-weight:700;margin-top:4px}}
.note{{position:absolute;font-size:24px;color:#F5C542;font-weight:600;line-height:1.3}}
.ft{{position:absolute;left:110px;bottom:46px;font-size:22px;color:#5C6373}}'''
body=f'''<div class="glow"></div>
<h1>How to buy a business <span class="serif">without your money</span></h1>
<div class="sub">Every way to fund an acquisition, by how much cash it takes and how much control you keep</div>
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
<div class="ft">Positions are a judgement call, not survey data. SBA 7(a) is a US program. Gold path: stack lenders until none of the cash is yours.</div>'''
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
.cols{position:absolute;left:90px;right:90px;top:430px;bottom:230px;display:grid;grid-template-columns:repeat(3,1fr);gap:56px}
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
<div class="sub">Who puts up the money when a business changes hands. The black block is your own cash.</div>
<div class="hd">{HANDLE}</div>
<div class="cols">
{bar("<b>Bank + deposit.</b> The way most people think it works.","EXAMPLE A",[("Your cash",30)+YOU,("Bank loan",70)+BANK])}
{bar("<b>The $0-down stack.</b> Bank, seller note and seller rollover fill the gap.","EXAMPLE B",[("Seller rolls equity",10)+ROLL,("Seller note",30)+NOTE,("Bank loan",60)+BANK])}
{bar("<b>Josh's first deal.</b> No personal guarantee. 7 years at 4%. First repayment 9 months in.","REAL DEAL",[("Seller finance",100)+NOTE],True)}
</div>
<div class="ft">Examples A and B are illustrative splits, not quotes. Real deals depend on the lender, the business and the seller. Example C is Josh's actual first acquisition.</div>'''
pages.append(page('2_capital_stack',W,H,css,body))

# ---------- 3. tier list ----------
tiers=[("S","#FF5F5F",[("100% seller finance","the seller is your bank"),("Bank + seller note + rollover","$0 in, give a slice")]),
 ("A","#FFA654",[("Bank + seller note","seller lends the gap"),("SBA + seller note on standby","US · note covers part of the deposit")]),
 ("B","#FFD66B",[("SBA 7(a) loan","US · ~10% down"),("Earn-out","pay part later, if it performs"),("Seller rollover","seller stays in")]),
 ("C","#C7E86B",[("Bank loan alone","big deposit"),("Equity investor","you give up a slice"),("Search fund","investors own most")]),
 ("D","#6BD3E8",[("Home equity loan","your house on the line"),("Business credit cards","personal credit on the line"),("Family money","awkward holidays")]),
 ("F","#9E8CFF",[("Pay all cash","savings gone in one cheque"),("Private equity backing","you work for them now")])]
rows=''.join(f'<div class="row"><div class="lt" style="background:{c}">{t}</div><div class="cards">'+''.join(f'<div class="cd"><b>{n}</b><span>{s}</span></div>' for n,s in its)+'</div></div>' for t,c,its in tiers)
css='''body{background:#111318;color:#F1F2F5}
h1{margin:0;font-size:78px;font-weight:900;letter-spacing:-.04em;line-height:1;white-space:nowrap}
h1 .serif{color:#FF5F5F;font-size:90px}
.top{position:absolute;left:80px;right:80px;top:70px;display:flex;justify-content:space-between;align-items:flex-start}
.hd{font-size:24px;font-weight:700;color:#A3A8B5;margin-top:24px;white-space:nowrap}
.sub{position:absolute;left:84px;top:190px;font-size:30px;color:#8D93A1}
.list{position:absolute;left:80px;right:80px;top:270px;bottom:120px;display:flex;flex-direction:column;gap:14px}
.row{flex:1;display:flex;gap:14px}
.lt{width:170px;border-radius:20px;display:grid;place-items:center;font-size:96px;font-weight:900;color:#111318}
.cards{flex:1;background:#1A1D24;border-radius:20px;display:flex;align-items:center;gap:14px;padding:14px}
.cd{flex:1;height:100%;background:#242832;border-radius:16px;padding:18px 22px;display:flex;flex-direction:column;justify-content:center;border:2px solid #2F3440}
.cd b{font-size:30px;font-weight:800;line-height:1.1} .cd span{font-size:22px;color:#8D93A1;margin-top:8px;font-weight:500}
.ft{position:absolute;left:84px;bottom:56px;font-size:22px;color:#5E6473}'''
body=f'''<div class="top"><h1>Funding a business buy, <span class="serif">ranked</span></h1><div class="hd">{HANDLE}</div></div>
<div class="sub">Ranked on two things: how little of your own money it needs, and how much of the company you keep.</div>
<div class="list">{rows}</div>
<div class="ft">Opinion, not advice. SBA programs are US only. Ranking assumes you want to own and run the business.</div>'''
pages.append(page('3_tier_list',W,H,css,body))

# ---------- 4. iceberg ----------
levels=[("ABOVE THE WATER · what everyone knows",["Find a business for sale","Get a bank loan","Pay a 20–30% deposit"]),
 ("JUST BELOW",["Seller finance exists","Earn-outs","The seller can keep a slice"]),
 ("DEEPER",["Bankers have quarterly quotas","Profit must cover repayments 1.5x","$100M can be easier to borrow than $1M"]),
 ("WHERE IT GETS WEIRD",["Email reception, not the owner","Build a board before your first deal","Google “[industry] near me”, zoom out 50km"]),
 ("THE BOTTOM",["No personal guarantee. No security.","First repayment 9 months after settlement","You don't build culture. You inherit it."])]
lv=''
for i,(t,xs) in enumerate(levels):
    lv+=f'<div class="lv l{i}"><div class="lt">{t}</div><div class="xs">'+''.join(f'<span>{x}</span>' for x in xs)+'</div></div>'
css='''body{background:linear-gradient(180deg,#DCEFFF 0%,#BFE3FF 22%,#1F6FB5 24%,#0D3D73 50%,#06203F 75%,#020A16 100%);color:#fff}
.top{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between;color:#0B2440}
h1{margin:0;font-size:100px;font-weight:900;letter-spacing:-.04em;line-height:1}
h1 .serif{font-size:112px;color:#1F6FB5}
.hd{font-size:26px;font-weight:700;margin-top:22px}
svg{position:absolute;left:0;top:0}
.lv{position:absolute;left:0;right:0;display:flex;flex-direction:column;align-items:center;gap:16px}
.lt{font-size:22px;font-weight:800;letter-spacing:.16em;opacity:.75}
.xs{display:flex;flex-wrap:wrap;justify-content:center;gap:14px;max-width:1380px}
.xs span{font-size:31px;font-weight:700;padding:12px 24px;border-radius:999px;background:rgba(255,255,255,.12);border:2px solid rgba(255,255,255,.22);backdrop-filter:blur(4px)}
.l0{top:250px;color:#0B2440}.l0 .xs span{background:rgba(255,255,255,.75);border-color:#fff}
.l1{top:560px}.l2{top:880px}.l3{top:1200px}.l4{top:1530px}
.l4 .xs span{background:rgba(245,197,66,.18);border-color:#F5C542;color:#FFE08A}
.ft{position:absolute;left:0;right:0;bottom:56px;text-align:center;font-size:24px;color:#7C8BA3}'''
body=f'''<svg width="1600" height="2000"><path d="M560 470 L700 300 L780 360 L880 250 L1040 470 Z" fill="#fff" opacity=".9"/>
<path d="M560 480 L1040 480 L1250 900 L1180 1400 L900 1820 L640 1700 L330 1200 L380 800 Z" fill="#7FB8E6" opacity=".10"/></svg>
<div class="top"><h1>The <span class="serif">acquisition</span> iceberg</h1><div class="hd">{HANDLE}</div></div>
{lv}
<div class="ft">Every line below the water is from Josh's own deals and videos.</div>'''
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
pts=' '.join(f'{100+i*7},{1500-1050*math.exp(-((i*7-700)/260)**2/2)}' for i in range(201))
css='''body{background:#FFFFFF;color:#111}
.top{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between}
h1{margin:0;font-size:84px;font-weight:900;letter-spacing:-.04em;line-height:1.02;width:1150px}
h1 .serif{font-size:96px;color:#2D5BFF}
.hd{font-size:26px;font-weight:700;color:#555;margin-top:18px}
svg{position:absolute;left:0;top:0}
.b{position:absolute;font-weight:800;line-height:1.18;text-align:center}
.side{width:380px;font-size:40px;background:#111;color:#fff;padding:30px 30px;border-radius:30px}
.mid{left:470px;top:330px;width:660px;font-size:29px;font-weight:600;color:#C4261C;background:#FFF1F0;border:3px solid #C4261C;border-radius:28px;padding:28px 30px}
.mid em{font-style:normal;display:block;font-size:24px;color:#8A3A35;margin-top:10px;font-weight:600}
.pct{position:absolute;top:1530px;font-size:28px;font-weight:700;color:#999;transform:translateX(-50%)}
.ft{position:absolute;left:80px;bottom:60px;font-size:23px;color:#999}'''
body=f'''<div class="top"><h1>How to buy your first business <span class="serif">with no money</span></h1><div class="hd">{HANDLE}</div></div>
<svg width="1600" height="2000"><polygon points="100,1500 {pts} 1500,1500" fill="#EEF2FF"/><polyline points="{pts}" fill="none" stroke="#2D5BFF" stroke-width="6"/>
<line x1="100" y1="1500" x2="1500" y2="1500" stroke="#111" stroke-width="4"/>
<line x1="800" y1="455" x2="800" y2="1500" stroke="#C4261C" stroke-width="3" stroke-dasharray="10 10"/></svg>
<div class="b side" style="left:70px;top:1020px">“Ask the owner if you can pay him over time.”</div>
<div class="b side" style="right:70px;top:1020px;background:#2D5BFF">“Ask the owner if you can pay him over time.”</div>
<div class="b mid">“You need a 30% deposit, an 800 credit score, an MBA, three investors, a 40-page business plan and ten years in the industry first.”<em>(spends 6 years getting ready, buys nothing)</em></div>
<div class="pct" style="left:300px">first-timer</div><div class="pct" style="left:800px">overthinker</div><div class="pct" style="left:1300px">done it twice</div>
<div class="ft">“I'll pay you the price you want, plus more, for the privilege of paying it over time.” · Josh Li</div>'''
pages.append(page('6_midwit',1600,2000,css,body))

open(OUT+'/list.txt','w').write('\n'.join(f'{n} {w} {h}' for n,w,h in pages))
