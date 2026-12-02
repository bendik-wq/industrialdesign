import base64, math, sys
T=sys.argv[1]
b64=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
JOSH=b64(T+'/smart/bg_full.png'); LOW=b64(T+'/meme/c_low.png'); MID=b64(T+'/meme/c_mid.png'); HIGH=b64(T+'/meme/c_high.png')
W,H=1920,1080
BX0,BX1,BY,PK=250,1130,960,400; MU=(BX0+BX1)/2; SD=(BX1-BX0)/7
xs=range(BX0,BX1+1,5)
pts=' '.join(f'{x},{BY-(BY-PK)*math.exp(-((x-MU)/SD)**2/2):.1f}' for x in xs)
ticks=''.join(f'<text x="{MU+(v-100)/15*SD:.0f}" y="{BY+44}" text-anchor="middle">{v}</text>' for v in (55,70,85,100,115,130,145))
html=f'''<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Caveat+Brush&family=Inter:wght@600;800&display=swap">
<style>*{{margin:0}}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;background:#222}}
.grain{{position:absolute;inset:0;opacity:.22;mix-blend-mode:multiply}}
.c{{position:absolute;mix-blend-mode:multiply}}
.josh{{position:absolute;left:0;top:0;width:1920px;height:1080px;z-index:-1}}
.m{{position:absolute;font-family:'Caveat Brush',cursive;color:#141414;text-shadow:0 0 14px rgba(255,255,255,.9),0 0 4px rgba(255,255,255,.9);text-align:center;line-height:.88;transform:translateX(-50%);white-space:nowrap}}
.hl{{background:linear-gradient(180deg,transparent 58%,#FFD23F 58%,#FFD23F 92%,transparent 92%);padding:0 10px}}
svg text{{font-family:Inter,sans-serif;font-weight:800;font-size:30px;fill:#A6403A;paint-order:stroke;stroke:rgba(255,255,255,.85);stroke-width:6px}}
</style>
<svg class="grain" style="display:none" width="{W}" height="{H}"><filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .45  0 0 0 0 .4  0 0 0 .35 0"/></filter><rect width="{W}" height="{H}" filter="url(#g)"/></svg>
<svg width="{W}" height="{H}" style="position:absolute;inset:0">
<defs><filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="5"/></filter></defs>
<polygon points="{BX0},{BY} {pts} {BX1},{BY}" fill="#5D9EE0" fill-opacity=".55"/>
<g filter="url(#rough)"><polyline points="{pts}" fill="none" stroke="#2F6FB8" stroke-width="6" stroke-linecap="round"/>
<line x1="{BX0-10}" y1="{BY+2}" x2="{BX1+10}" y2="{BY+2}" stroke="#141414" stroke-width="6" stroke-linecap="round"/></g>
{ticks}
</svg>
<div class="wash" style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(255,255,255,.55) 0%,rgba(255,255,255,.35) 45%,rgba(255,255,255,0) 66%)"></div>
<img class="c" src="{LOW}" style="left:0px;top:640px;height:300px">
<img class="c" src="{MID}" style="left:{MU-150}px;top:95px;height:315px">
<img class="c" src="{HIGH}" style="left:925px;top:600px;height:350px">
<div class="m" style="left:165px;top:420px;font-size:84px">JUST<br>CALL</div>
<div class="m" style="left:360px;top:80px;font-size:62px;color:#D2302A;transform:translateX(-50%) rotate(-4deg)">"I need to learn<br>more first..."</div>
<div class="m" style="left:1075px;top:370px;font-size:84px"><span class="hl">JUST</span><br><span class="hl">CALL</span></div>
<img class="josh" src="{JOSH}">
'''
open(T+'/thumb2.html','w').write(html)
