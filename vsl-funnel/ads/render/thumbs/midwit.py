import base64, math, sys
T=sys.argv[1]
JOSH='data:image/png;base64,'+base64.b64encode(open(T+'/josh_cut.png','rb').read()).decode()
W,H=1920,1080
BX0,BX1,BY,PK=50,1160,930,330; MU=(BX0+BX1)/2; SD=(BX1-BX0)/7.2
pts=' '.join(f'{x:.0f},{BY-(BY-PK)*math.exp(-((x-MU)/SD)**2/2):.0f}' for x in range(BX0,BX1+1,6))
S='stroke="#FCFCF8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"'
def brainlet(cx,cy,s=1):
    return f'''<g transform="translate({cx},{cy}) scale({s})" {S} fill="none">
<path d="M-100 190 Q -95 95 -40 82 L 40 82 Q 95 95 100 190" fill="#1B2335"/>
<path d="M-60 -150 Q -120 -120 -118 -30 Q -115 60 -40 95 Q 0 110 40 95 Q 112 60 110 -30 Q 108 -125 50 -150 Q 0 -168 -60 -150 Z" fill="#F3EEE4" stroke="#0E1422" stroke-width="7"/>
<g stroke="#0E1422" stroke-width="6"><ellipse cx="-42" cy="-30" rx="24" ry="28" fill="#fff"/><ellipse cx="42" cy="-30" rx="24" ry="28" fill="#fff"/>
<circle cx="-36" cy="-24" r="8" fill="#0E1422"/><circle cx="48" cy="-24" r="8" fill="#0E1422"/>
<path d="M-60 28 Q 0 92 60 28 Q 0 52 -60 28 Z" fill="#fff"/><path d="M-8 -4 Q 0 16 8 -2"/></g></g>'''
def crier(cx,cy,s=1):
    return f'''<g transform="translate({cx},{cy}) scale({s})" {S} fill="none">
<path d="M-110 195 Q -105 100 -45 86 L 45 86 Q 105 100 110 195" fill="#1B2335"/>
<path d="M-70 -140 Q -125 -100 -120 -10 Q -112 70 -40 100 Q 0 112 40 100 Q 112 70 118 -10 Q 125 -100 70 -140 Q 0 -165 -70 -140 Z" fill="#F3EEE4" stroke="#0E1422" stroke-width="7"/>
<g stroke="#0E1422" stroke-width="6"><circle cx="-45" cy="-25" r="34" fill="#fff" fill-opacity=".45"/><circle cx="45" cy="-25" r="34" fill="#fff" fill-opacity=".45"/><path d="M-11 -28 Q 0 -34 11 -28"/>
<path d="M-118 -30 L -79 -27"/><path d="M118 -30 L 79 -27"/>
<path d="M-62 -24 Q -45 -14 -28 -24"/><path d="M28 -24 Q 45 -14 62 -24"/>
<path d="M-75 -72 Q -45 -84 -18 -64"/><path d="M75 -72 Q 45 -84 18 -64"/>
<path d="M-38 64 Q 0 32 38 64 L 30 76 Q 0 58 -30 76 Z" fill="#5E1F1F"/><path d="M-6 2 Q 0 16 6 4"/></g>
<path d="M-45 14 C -55 50 -35 70 -50 112" stroke="#52CCFF" stroke-width="11"/><path d="M45 14 C 55 50 35 70 50 112" stroke="#52CCFF" stroke-width="11"/></g>'''
def monk(cx,cy,s=1):
    return f'''<g transform="translate({cx},{cy}) scale({s})" {S} fill="none">
<circle r="200" fill="#FFC72C" fill-opacity=".12" stroke="none"/>
<path d="M-150 205 Q -160 -40 -100 -135 Q 0 -240 100 -135 Q 160 -40 150 205 Z" fill="#0B0F18"/>
<path d="M-78 -60 Q -92 40 -38 94 Q 0 112 38 94 Q 92 40 78 -60 Q 40 -108 0 -108 Q -40 -108 -78 -60 Z" fill="#F3EEE4" stroke="#0E1422" stroke-width="7"/>
<circle cx="-32" cy="-12" r="11" fill="#9BE7FF" stroke="none"/><circle cx="32" cy="-12" r="11" fill="#9BE7FF" stroke="none"/>
<circle cx="-32" cy="-12" r="24" fill="#9BE7FF" fill-opacity=".3" stroke="none"/><circle cx="32" cy="-12" r="24" fill="#9BE7FF" fill-opacity=".3" stroke="none"/>
<g stroke="#0E1422" stroke-width="6"><path d="M-56 -42 L -14 -32"/><path d="M56 -42 L 14 -32"/><path d="M-6 8 Q 0 24 6 10"/><path d="M-24 52 Q 0 62 24 52"/></g></g>'''
html=f'''<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caveat+Brush&family=Inter:wght@800;900&display=swap">
<style>*{{margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;background:radial-gradient(900px 700px at 78% 60%,#2A3A5C,#141C2E 60%,#0B111D)}}
.grain{{position:absolute;inset:0;opacity:.18;mix-blend-mode:overlay}}
.josh{{position:absolute;right:-130px;bottom:0;height:1000px;filter:drop-shadow(0 0 40px rgba(0,0,0,.55)) contrast(1.06) saturate(1.08)}}
.m{{position:absolute;font-family:'Caveat Brush',cursive;color:#FCFCF8;text-align:center;line-height:.9;text-shadow:0 4px 0 rgba(0,0,0,.35),0 0 24px rgba(0,0,0,.4);transform:translateX(-50%)}}
.iq{{position:absolute;top:952px;font-family:'Caveat Brush',cursive;font-size:44px;color:rgba(252,252,248,.75);transform:translateX(-50%)}}
</style>
<svg class="grain" width="{W}" height="{H}"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2"/></filter><rect width="{W}" height="{H}" filter="url(#g)"/></svg>
<img class="josh" src="{JOSH}">
<svg width="{W}" height="{H}" style="position:absolute;inset:0">
<defs><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="4"/></filter></defs>
<g filter="url(#rough)">
<polyline points="{pts}" fill="none" stroke="#FCFCF8" stroke-width="7" stroke-linecap="round"/>
<line x1="{BX0-10}" y1="{BY+4}" x2="{BX1+10}" y2="{BY+2}" stroke="#FCFCF8" stroke-width="6" stroke-linecap="round"/>
{brainlet(205,690,0.95)}{crier(605,505,0.95)}{monk(1010,700,0.95)}
</g></svg>
<div class="m" style="left:205px;top:330px;font-size:84px">SELLER<br>PAYS</div>
<div class="m" style="left:605px;top:70px;font-size:76px;color:#FF6B5E">SAVE $1M<br>FIRST!!</div>
<div class="m" style="left:1010px;top:330px;font-size:84px;color:#FFC72C">SELLER<br>PAYS</div>
<div class="iq" style="left:205px">IQ 55</div><div class="iq" style="left:605px">IQ 100</div><div class="iq" style="left:1010px">IQ 145</div>
'''
open(T+'/thumb.html','w').write(html)
