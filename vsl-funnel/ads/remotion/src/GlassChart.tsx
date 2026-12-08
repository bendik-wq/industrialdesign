import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Glass} from './glass/Glass';
import {DISPLAY_FONT, TEXT_FONT} from './fonts';

// X infographics as Liquid Glass XY charts. 1600x2000 (4:5), render with --scale=1.5.
// Icons and wallpapers come from public/xglass (generated, see render/x_glass.md).

export type ChartId = 'buy' | 'industries' | 'multiple' | 'startbuy';
export type GlassChartProps = {chart: ChartId};

const W = 1600, H = 2000;
const P = {x: 70, y: 430, w: 1460, h: 1300};               // glass panel
const PL = {l: 150, r: 80, t: 90, b: 160};                  // plot padding inside panel
const plotW = P.w - PL.l - PL.r, plotH = P.h - PL.t - PL.b;
const px = (x: number) => P.x + PL.l + x * plotW;           // x,y in 0..1, y up
const py = (y: number) => P.y + PL.t + (1 - y) * plotH;
const GOLD = 'linear-gradient(135deg,#FFF3D6 0%,#F5D7A1 40%,#D9A35B 100%)';

type Pt = {icon: string; x: number; y: number; label: string; sub?: string; hero?: boolean; size?: number; labelSide?: 'below' | 'left' | 'right'};

const Title: React.FC<{pre: string; gold: string; post?: string; sub: string}> = ({pre, gold, post, sub}) => (
  <div style={{position: 'absolute', left: 90, right: 90, top: 96}}>
    <div style={{fontFamily: DISPLAY_FONT, fontWeight: 900, fontSize: 92, lineHeight: 1.0, letterSpacing: -3.2, color: '#fff',
      textShadow: '0 4px 40px rgba(0,0,0,.45)'}}>
      {pre}<span style={{background: GOLD, WebkitBackgroundClip: 'text', color: 'transparent'}}>{gold}</span>{post}
    </div>
    <div style={{fontFamily: TEXT_FONT, fontWeight: 500, fontSize: 34, color: 'rgba(255,255,255,.74)', marginTop: 22, lineHeight: 1.35}}>{sub}</div>
  </div>
);

const Panel: React.FC = () => (
  <Glass width={P.w} height={P.h} radius={72} bezel={34} refraction={70} blur={18} saturate={1.6} brightness={0.82}
    tint="rgba(8,11,24,0.5)" lightAngle={-40} shadow={1} highlightCap={0.7}
    style={{left: P.x, top: P.y}} />
);

const Grid: React.FC<{xs?: number[]; ys?: number[]}> = ({xs = [.25, .5, .75], ys = [.25, .5, .75]}) => (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
    {xs.map((x) => <line key={'x' + x} x1={px(x)} x2={px(x)} y1={py(0)} y2={py(1)} stroke="rgba(255,255,255,.07)" strokeWidth={2} />)}
    {ys.map((y) => <line key={'y' + y} x1={px(0)} x2={px(1)} y1={py(y)} y2={py(y)} stroke="rgba(255,255,255,.07)" strokeWidth={2} />)}
    <defs>
      <marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" orient="auto">
        <path d="M0 0L10 5L0 10z" fill="rgba(255,255,255,.75)" />
      </marker>
    </defs>
    <line x1={px(0)} y1={py(0)} x2={px(1) + 10} y2={py(0)} stroke="rgba(255,255,255,.55)" strokeWidth={3} markerEnd="url(#ah)" />
    <line x1={px(0)} y1={py(0)} x2={px(0)} y2={py(1) - 10} stroke="rgba(255,255,255,.55)" strokeWidth={3} markerEnd="url(#ah)" />
  </svg>
);

const Axes: React.FC<{x: string; y: string; x0?: string; x1?: string; y0?: string; y1?: string}> = (a) => {
  const small: React.CSSProperties = {position: 'absolute', fontFamily: TEXT_FONT, fontWeight: 600, fontSize: 24, color: 'rgba(255,255,255,.55)', letterSpacing: .3};
  const big: React.CSSProperties = {position: 'absolute', fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 32, color: '#fff', letterSpacing: -.3};
  return (
    <>
      <div style={{...big, left: px(0), width: plotW, top: py(0) + 62, textAlign: 'center'}}>{a.x} →</div>
      {a.x0 && <div style={{...small, left: px(0), top: py(0) + 20}}>{a.x0}</div>}
      {a.x1 && <div style={{...small, right: W - px(1), top: py(0) + 20, textAlign: 'right'}}>{a.x1}</div>}
      <div style={{...big, left: P.x + 58 - plotH / 2, top: py(.5) - 20, width: plotH, textAlign: 'center', transform: 'rotate(-90deg)'}}>{a.y} →</div>
      {a.y0 && <div style={{...small, left: P.x + 92 - 140, top: py(0) - 90, width: 280, textAlign: 'center', transform: 'rotate(-90deg)'}}>{a.y0}</div>}
      {a.y1 && <div style={{...small, left: P.x + 92 - 140, top: py(1) + 76, width: 280, textAlign: 'center', transform: 'rotate(-90deg)'}}>{a.y1}</div>}
    </>
  );
};

const Point: React.FC<{p: Pt}> = ({p}) => {
  const s = p.size ?? (p.hero ? 190 : 140);
  const cx = px(p.x), cy = py(p.y);
  const side = p.labelSide ?? 'below';
  const lab: React.CSSProperties = side === 'below'
    ? {left: cx - 220, width: 440, top: cy + s / 2 + 6, textAlign: 'center'}
    : side === 'left' ? {right: W - cx + s / 2 + 10, width: 520, top: cy - 30, textAlign: 'right'}
    : {left: cx + s / 2 + 10, width: 400, top: cy - 30, textAlign: 'left'};
  return (
    <>
      {p.hero && <div style={{position: 'absolute', left: cx - s * .85, top: cy - s * .85, width: s * 1.7, height: s * 1.7, borderRadius: '50%',
        background: 'radial-gradient(circle, rgba(245,215,161,.55) 0%, rgba(245,215,161,.12) 45%, rgba(245,215,161,0) 70%)'}} />}
      <Img src={staticFile(`xglass/${p.icon}.png`)} style={{position: 'absolute', left: cx - s / 2, top: cy - s / 2, width: s, height: s, objectFit: 'contain',
        filter: `drop-shadow(0 18px 30px rgba(0,0,0,.55))${p.hero ? ' drop-shadow(0 0 30px rgba(245,215,161,.55))' : ''}`}} />
      <div style={{position: 'absolute', ...lab}}>
        <div style={{fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: p.hero ? 36 : 29, lineHeight: 1.1, letterSpacing: -.4,
          ...(p.hero ? {background: GOLD, WebkitBackgroundClip: 'text', color: 'transparent'} : {color: '#fff'}),
          textShadow: p.hero ? undefined : '0 2px 14px rgba(0,0,0,.6)'}}>{p.label}</div>
        {p.sub && <div style={{fontFamily: TEXT_FONT, fontWeight: 600, fontSize: 23, color: p.hero ? 'rgba(255,236,200,.9)' : 'rgba(255,255,255,.62)', marginTop: 6}}>{p.sub}</div>}
      </div>
    </>
  );
};

const Footer: React.FC<{line: string; gold: string}> = ({line, gold}) => (
  <>
    <div style={{position: 'absolute', left: 90, right: 90, top: 1772, fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 40, color: '#fff', letterSpacing: -.6, lineHeight: 1.15}}>
      {line} <span style={{background: GOLD, WebkitBackgroundClip: 'text', color: 'transparent'}}>{gold}</span>
    </div>
    <Glass width={340} height={84} radius={42} bezel={16} refraction={30} blur={10} tint="rgba(255,255,255,0.08)" style={{left: 90, top: 1870}}>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', gap: 16, paddingLeft: 12}}>
        <Img src={staticFile('josh_avatar.jpg')} style={{width: 60, height: 60, borderRadius: 30, objectFit: 'cover'}} />
        <div style={{fontFamily: TEXT_FONT, lineHeight: 1.15}}>
          <div style={{fontWeight: 700, fontSize: 25, color: '#fff'}}>Josh Li</div>
          <div style={{fontWeight: 500, fontSize: 21, color: 'rgba(255,255,255,.65)'}}>@thejoshli</div>
        </div>
      </div>
    </Glass>
  </>
);

const Bg: React.FC<{src: string}> = ({src}) => (
  <>
    <Img src={staticFile(`xglass/${src}.jpg`)} style={{position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(3,5,12,.55) 0%, rgba(3,5,12,.05) 28%, rgba(3,5,12,.05) 75%, rgba(3,5,12,.6) 100%)'}} />
  </>
);

// ---------------------------------------------------------------- charts
const Buy: React.FC = () => {
  const pts: Pt[] = [
    {icon: 'cash', x: .07, y: .52, label: 'Pay all cash', sub: 'Your savings, gone', labelSide: 'right'},
    {icon: 'house', x: .20, y: .10, label: 'Home equity loan', sub: 'Your house on the line', labelSide: 'right'},
    {icon: 'franchise', x: .12, y: .31, label: 'Buy a franchise', sub: 'Cash + lease guarantee', labelSide: 'right'},
    {icon: 'bank', x: .45, y: .30, label: 'Bank loan + guarantee', sub: '80–90% debt, you sign for it'},
    {icon: 'scale', x: .62, y: .54, label: 'Bank + seller note', sub: 'Seller carries part'},
    {icon: 'key', x: .79, y: .73, label: 'Seller note + rollover', sub: 'Seller keeps a stake', labelSide: 'left'},
    {icon: 'handshake', x: .91, y: .93, label: '100% seller finance', sub: '$0 in · no guarantee', hero: true, labelSide: 'left'},
  ];
  return (
    <>
      <Bg src="bg1" /><Title pre="Every way to buy a business, " gold="ranked" sub="Same business, same price. What changes is how much of your own money and your own neck is on the line." />
      <Panel /><Grid /><Axes x="Less of your own cash" y="Less personal risk" x0="All of it" x1="None" y0="Everything" y1="None" />
      {pts.map((p) => <Point key={p.label} p={p} />)}
      <Footer line="My first clinic: top right corner." gold="$0 in, $150K out in year one." />
    </>
  );
};

const Industries: React.FC = () => {
  const pts: Pt[] = [
    {icon: 'physio', x: .88, y: .84, label: 'Allied health', sub: 'Insurers pay daily', hero: true},
    {icon: 'dental', x: .58, y: .93, label: 'Dental', sub: 'Recalls every 6 months', labelSide: 'left'},
    {icon: 'accounting', x: .76, y: .57, label: 'Accounting', sub: 'Same clients every year'},
    {icon: 'pest', x: .47, y: .74, label: 'Pest control', sub: 'Quarterly contracts', labelSide: 'left'},
    {icon: 'hvac', x: .55, y: .37, label: 'HVAC', sub: 'Service agreements'},
    {icon: 'plumbing', x: .89, y: .36, label: 'Plumbing', sub: 'Emergency calls', labelSide: 'left'},
    {icon: 'landscaping', x: .38, y: .60, label: 'Landscaping', sub: 'Seasonal contracts'},
    {icon: 'laundromat', x: .27, y: .23, label: 'Laundromats', sub: 'Machines, not contracts'},
    {icon: 'carwash', x: .09, y: .36, label: 'Car washes', sub: 'Weather-dependent', labelSide: 'right'},
  ];
  return (
    <>
      <Bg src="bg2" /><Title pre="Where to build a " gold="roll-up" sub="The best roll-ups sit top right: thousands of small owners to buy from, and cash that arrives on a schedule." />
      <Panel /><Grid /><Axes x="More small owners to buy from" y="More predictable cash" x0="Few" x1="Thousands" y0="Lumpy" y1="Recurring" />
      {pts.map((p) => <Point key={p.label} p={p} />)}
      <Footer line="How we rank them." gold="Josh builds in allied health." />
    </>
  );
};

const Multiple: React.FC = () => {
  // x: EBITDA on a log scale 0.3M..20M, y: multiple 0..13x
  const lx = (m: number) => (Math.log10(m) - Math.log10(0.3)) / (Math.log10(20) - Math.log10(0.3));
  const ly = (k: number) => k / 13;
  const curve = Array.from({length: 60}, (_, i) => {
    const m = 0.3 * Math.pow(20 / 0.3, i / 59);
    const k = 2.6 + 8.6 / (1 + Math.exp(-2.2 * (Math.log10(m) - 0.55)));
    return `${i ? 'L' : 'M'}${px(lx(m)).toFixed(1)} ${py(ly(k)).toFixed(1)}`;
  }).join(' ');
  const band = (m0: number, m1: number, k0: number, k1: number, c: string) =>
    <rect x={px(lx(m0))} y={py(ly(k1))} width={px(lx(m1)) - px(lx(m0))} height={py(ly(k0)) - py(ly(k1))} rx={18} fill={c} />;
  const pts: Pt[] = [
    {icon: 'shop', x: lx(0.5), y: ly(4), label: 'One clinic', sub: '$0.5M EBITDA · 3–5x', labelSide: 'right'},
    {icon: 'cluster', x: lx(2.5), y: ly(6.6), label: 'Five clinics', sub: '$2.5M EBITDA · 5–7x', labelSide: 'left'},
    {icon: 'tower', x: lx(10), y: ly(10.4), label: '20 units, one head office', sub: '$10M EBITDA · 8–12x', hero: true, labelSide: 'left'},
  ];
  const tick = (m: number, t: string) => <div key={t} style={{position: 'absolute', left: px(lx(m)) - 60, width: 120, top: py(0) + 18, textAlign: 'center',
    fontFamily: TEXT_FONT, fontWeight: 600, fontSize: 24, color: 'rgba(255,255,255,.6)'}}>{t}</div>;
  const ytick = (k: number) => <div key={k} style={{position: 'absolute', left: px(0) - 76, width: 60, top: py(ly(k)) - 15, textAlign: 'right',
    fontFamily: TEXT_FONT, fontWeight: 600, fontSize: 24, color: 'rgba(255,255,255,.6)'}}>{k}x</div>;
  return (
    <>
      <Bg src="bg1" /><Title pre="Buyers pay more per dollar for " gold="bigger" post=" companies" sub="Typical EBITDA multiples. The same 20 businesses are worth twice as much once they're one company." />
      <Panel /><Grid xs={[]} ys={[ly(3), ly(6), ly(9), ly(12)]} />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <linearGradient id="cg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stopColor="#7DB7FF" /><stop offset=".55" stopColor="#B49CFF" /><stop offset="1" stopColor="#F5D7A1" /></linearGradient>
          <filter id="glow"><feGaussianBlur stdDeviation="10" /></filter>
        </defs>
        <path d={curve} stroke="url(#cg)" strokeWidth={16} fill="none" filter="url(#glow)" opacity={.8} />
        <path d={curve} stroke="url(#cg)" strokeWidth={6} fill="none" strokeLinecap="round" />
      </svg>
      {[3, 6, 9, 12].map(ytick)}
      {tick(0.5, '$0.5M')}{tick(1, '$1M')}{tick(2.5, '$2.5M')}{tick(5, '$5M')}{tick(10, '$10M')}
      <div style={{position: 'absolute', left: px(0), width: plotW, top: py(0) + 62, textAlign: 'center', fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 32, color: '#fff'}}>EBITDA →</div>
      <div style={{position: 'absolute', left: P.x + 40 - plotH / 2, top: py(.5) - 20, width: plotH, textAlign: 'center', transform: 'rotate(-90deg)',
        fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 32, color: '#fff'}}>Multiple paid →</div>
      {pts.map((p) => <Point key={p.label} p={p} />)}
      <Footer line="Buy them one at a time. Sell them as one." gold="That gap is the whole game." />
    </>
  );
};

const StartBuy: React.FC = () => {
  // illustrative cash to the owner by year (in $K): start-up J-curve vs buying a $1M-revenue business with seller finance
  const xs = [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5];
  const start = [0, -60, -110, -120, -95, -60, -15, 35, 80, 120, 155];
  const buy = [0, 70, 150, 225, 305, 390, 480, 575, 675, 780, 890];
  const X = (t: number) => t / 5, Y = (v: number) => (v + 200) / 1100;
  const path = (vals: number[]) => vals.map((v, i) => `${i ? 'L' : 'M'}${px(X(xs[i])).toFixed(1)} ${py(Y(v)).toFixed(1)}`).join(' ');
  const pts: Pt[] = [
    {icon: 'key', x: X(1), y: Y(150), label: 'Buy with seller finance', sub: '$150K out in year one', hero: true, labelSide: 'right', size: 170},
    {icon: 'seedling', x: X(1.5), y: Y(-120), label: 'Start from scratch', sub: 'Years of building first', labelSide: 'right'},
  ];
  return (
    <>
      <Bg src="bg2" /><Title pre="Start a business, or " gold="buy one" sub="Cumulative cash to you, year by year. Starting: you fund the build. Buying: the cash flow already exists on day one." />
      <Panel /><Grid xs={[.2, .4, .6, .8]} ys={[Y(200), Y(400), Y(600), Y(800)]} />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <linearGradient id="gb" x1="0" x2="1"><stop offset="0" stopColor="#F5D7A1" /><stop offset="1" stopColor="#FFE9BF" /></linearGradient>
          <filter id="gl2"><feGaussianBlur stdDeviation="10" /></filter>
        </defs>
        <line x1={px(0)} x2={px(1)} y1={py(Y(0))} y2={py(Y(0))} stroke="rgba(255,255,255,.35)" strokeWidth={2} strokeDasharray="10 10" />
        <path d={path(start)} stroke="#7DB7FF" strokeWidth={14} fill="none" filter="url(#gl2)" opacity={.6} />
        <path d={path(start)} stroke="#9CC8FF" strokeWidth={6} fill="none" strokeLinecap="round" />
        <path d={path(buy)} stroke="#F5D7A1" strokeWidth={16} fill="none" filter="url(#gl2)" opacity={.75} />
        <path d={path(buy)} stroke="url(#gb)" strokeWidth={7} fill="none" strokeLinecap="round" />
      </svg>
      {[0, 1, 2, 3, 4, 5].map((t) => <div key={t} style={{position: 'absolute', left: px(X(t)) - 50, width: 100, top: py(0) + 18, textAlign: 'center',
        fontFamily: TEXT_FONT, fontWeight: 600, fontSize: 24, color: 'rgba(255,255,255,.6)'}}>{t === 0 ? 'Day 1' : `Year ${t}`}</div>)}
      <div style={{position: 'absolute', left: px(.01), top: py(Y(0)) - 40, fontFamily: TEXT_FONT, fontWeight: 600, fontSize: 22, color: 'rgba(255,255,255,.55)'}}>$0</div>
      <div style={{position: 'absolute', left: px(0), width: plotW, top: py(0) + 62, textAlign: 'center', fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 32, color: '#fff'}}>Time →</div>
      <div style={{position: 'absolute', left: P.x + 58 - plotH / 2, top: py(.5) - 20, width: plotH, textAlign: 'center', transform: 'rotate(-90deg)',
        fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 32, color: '#fff'}}>Cash to you →</div>
      {pts.map((p) => <Point key={p.label} p={p} />)}
      <div style={{position: 'absolute', right: W - px(1), top: py(0) - 46, fontFamily: TEXT_FONT, fontWeight: 500, fontSize: 21, color: 'rgba(255,255,255,.45)'}}>Illustrative. Year one point is Josh's first clinic.</div>
      <Footer line="Stop starting." gold="Start buying." />
    </>
  );
};

export const GlassChart: React.FC<GlassChartProps> = ({chart}) => (
  <AbsoluteFill style={{background: '#04060c', overflow: 'hidden'}}>
    {chart === 'buy' && <Buy />}
    {chart === 'industries' && <Industries />}
    {chart === 'multiple' && <Multiple />}
    {chart === 'startbuy' && <StartBuy />}
  </AbsoluteFill>
);
