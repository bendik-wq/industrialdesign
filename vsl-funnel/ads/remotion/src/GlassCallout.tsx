import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {measureText} from '@remotion/layout-utils';
import {DISPLAY_FONT} from './fonts';
import {useFontsReady} from './useFontsReady';
import {Glass} from './glass/Glass';

// One long-form callout rendered over its own slice of the cut footage, so the glass refracts the real video.
// Every line / row / card appears on the frame Josh says it (`at`), and the accent word turns yellow when he says it.

export type GlassCalloutProps = {
  videoSrc: string;
  startFrame: number; // where this slice starts in the cut video
  durationInFrames: number;
  variant: 'drop' | 'bloom' | 'build' | 'slide' | 'stack' | 'versus';
  h?: string; // headline, *accent*
  parts?: string[]; // headline split into sentences, each revealed at its own time
  rows?: string[]; // '+ text' | '- text' | '• text'
  at?: number[]; // frame (in this slice) each part / row is spoken
  accentAt?: number; // frame the accent word is spoken
  lead?: number;
  maxRight?: number; // nothing may extend right of this x (keeps Josh's face clear)
};

const ACC = '#FFD66B';
const GOOD = '#7CF0B0';
const BAD = '#FF8C8C';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Rich: React.FC<{t: string; style?: React.CSSProperties; lit?: number}> = ({t, style, lit = 1}) => (
  <span style={style}>
    {t.split(/(\*[^*]+\*)/).map((p, i) =>
      p.startsWith('*') ? (
        <span key={i} style={{color: lit >= 1 ? ACC : `rgb(${255},${Math.round(255 - (255 - 214) * lit)},${Math.round(255 - (255 - 107) * lit)})`,
          display: 'inline-block', transform: `scale(${1 + Math.sin(Math.min(1, lit) * Math.PI) * 0.1})`}}>
          {p.slice(1, -1)}
        </span>
      ) : (
        <span key={i}>{p}</span>
      ),
    )}
  </span>
);

const plain = (t: string) => t.replace(/\*/g, '');
const lineCount = (t: string, size: number, width: number) => {
  // an *accent* phrase renders as one inline-block, so it wraps as a single unit
  const toks = t.split(/(\*[^*]+\*)/).flatMap((q) => (q.startsWith('*') ? [q.slice(1, -1)] : q.split(' '))).filter(Boolean);
  let lines = 1, cur = 0;
  const sp = measureText({text: ' ', fontFamily: DISPLAY_FONT, fontSize: size, fontWeight: '700'}).width;
  for (const w of toks) {
    const ww = measureText({text: w, fontFamily: DISPLAY_FONT, fontSize: size, fontWeight: '700', letterSpacing: '-0.02em'}).width * 1.03;
    if (cur && cur + sp + ww > width) { lines++; cur = ww; } else cur += (cur ? sp : 0) + ww;
  }
  return lines;
};
// largest font size (<= size) at which every row fits on one line in `width`
const fitRows = (rows: string[], size: number, width: number) => {
  let s = size;
  const widest = (z: number) => Math.max(...rows.map((r) => measureText({text: plain(r.slice(1).trim()), fontFamily: DISPLAY_FONT, fontSize: z, fontWeight: '700', letterSpacing: '-0.02em'}).width * 1.03));
  while (s > 28 && widest(s) > width) s -= 1;
  return s;
};

const TXT: React.CSSProperties = {fontFamily: DISPLAY_FONT, fontWeight: 700, color: '#fff', letterSpacing: '-0.02em', textShadow: '0 2px 14px rgba(0,0,0,0.35)'};
const GLASS = {bezel: 34, refraction: 70, blur: 5, saturate: 1.9, brightness: 0.9, highlightCap: 0.78, tint: 'rgba(10,12,20,0.30)'};

export const GlassCallout: React.FC<GlassCalloutProps> = (p) => {
  const ready = useFontsReady();
  const f = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const lead = p.lead ?? 6;
  const t = f - lead; // frames since the callout started
  const outStart = durationInFrames - lead - 12;
  const out = interpolate(f, [outStart, outStart + 12], [0, 1], clamp); // 0 -> 1 while leaving
  const sp = (d = 0, cfg = {damping: 13, stiffness: 150, mass: 0.8}) => spring({frame: t - d, fps, config: cfg});
  const light = -35 + Math.sin(f / 26) * 25;
  const sheenAt = (d: number) => {
    const s = interpolate(t - d, [0, 26], [0, 1], clamp);
    return s > 0 && s < 1 ? s : undefined;
  };
  const leaveScale = 1 - out * 0.12;
  const leaveOp = 1 - out;

  let body: React.ReactNode = null;
  const X = 90;
  const AV = Math.max(380, (p.maxRight ?? 880) - X); // usable width left of the face
  const k = Math.min(1, Math.max(0.78, AV / 640)); // shrink type when space is tight
  const at = (p.at ?? [lead]).map((x) => x - lead); // delays relative to the callout start
  const dly = (i: number) => at[Math.min(i, at.length - 1)] ?? 0;
  const lit = p.accentAt === undefined ? 1 : interpolate(f, [p.accentAt, p.accentAt + 7], [0, 1], clamp);
  const reveal = (d: number) => interpolate(t, [d, d + 9], [0, 1], clamp);

  if (ready && (p.variant === 'drop' || p.variant === 'bloom' || p.variant === 'build') && p.h) {
    const parts = p.parts?.length ? p.parts : [p.h];
    const size = Math.round(62 * k), w = Math.min(760, AV), padX = 42, padY = 34, lh = size * 1.08;
    const pl = parts.map((x) => lineCount(x, size, w - padX * 2));
    const fullH = Math.round(pl.reduce((a2, b2) => a2 + b2, 0) * lh + padY * 2);
    let hh = fullH;
    if (p.variant === 'build') { // card grows like a droplet as each sentence lands
      hh = Math.round(padY * 2 + pl.reduce((acc2, n, i) => acc2 + n * lh * Math.min(1.04, Math.max(0, sp(dly(i), {damping: 14, stiffness: 160, mass: 0.8}))), 0));
      hh = Math.max(2, Math.round(hh / 2) * 2);
    }
    const yC = 540 - fullH / 2;
    let x = X, y = yC, gw = w, gh = hh, sx = 1, sy = 1, r = 44;
    const s = sp(0);
    if (p.variant === 'drop') {
      y = interpolate(s, [0, 1], [-hh - 60, yC]);
      const land = Math.max(0, s - 1);
      sx = 1 + land * 0.5; sy = 1 - land * 0.7;
    } else if (p.variant === 'bloom') {
      const g = sp(0, {damping: 11, stiffness: 120, mass: 0.9});
      gw = interpolate(Math.min(g, 1.15), [0, 0.45, 1], [70, 140, w], {extrapolateRight: 'extend'});
      gh = interpolate(Math.min(g, 1.15), [0, 0.45, 1], [70, 140, hh], {extrapolateRight: 'extend'});
      r = Math.min(gh / 2, 44 + (1 - Math.min(1, g)) * 40);
      x = X + (w - gw) * 0.15; y = 540 - gh / 2;
    } else {
      x = X + (1 - Math.min(1, s)) * -60;
      const flex = parts.reduce((m, _, i) => { const q = t - dly(i); return q >= 0 && q < 16 ? Math.max(m, Math.sin((q / 16) * Math.PI) * 0.015) : m; }, 0);
      sx = 1 + flex; sy = 1 - flex * 0.6;
    }
    let lineTop = 0;
    body = (
      <div style={{position: 'absolute', left: x, top: y, width: Math.max(2, gw), height: Math.max(2, gh), transform: `scale(${sx * leaveScale},${sy * leaveScale})`, transformOrigin: '50% 100%'}}>
        <Glass width={Math.max(2, Math.round(gw / 2) * 2)} height={Math.max(2, Math.round(gh / 2) * 2)} radius={r} {...GLASS} lightAngle={light}
          sheen={sheenAt(8) ?? parts.slice(1).map((_, i) => sheenAt(dly(i + 1) + 2)).find((v) => v !== undefined)} opacity={Math.min(1, s * 2) * leaveOp}>
          {parts.map((pt, i) => {
            const rv = reveal(dly(i) + (i === 0 ? 4 : 0));
            const top = padY + lineTop; lineTop += pl[i] * lh;
            return (
              <div key={i} style={{position: 'absolute', left: padX, top, width: w - padX * 2, opacity: rv * leaveOp, filter: `blur(${(1 - rv) * 8}px)`, transform: `translateY(${(1 - rv) * 14}px)`}}>
                <Rich t={pt} lit={lit} style={{...TXT, fontSize: size, lineHeight: 1.08, display: 'block'}} />
              </div>
            );
          })}
        </Glass>
      </div>
    );
  }

  if (ready && (p.variant === 'slide' || p.variant === 'stack') && p.rows) {
    const rows = p.rows;
    const rowH = Math.round(92 * k), w = Math.min(740, AV);
    const size = fitRows(rows, Math.round(50 * k), p.variant === 'slide' ? w - 160 : AV - 110);
    const icon = (r: string) => (r[0] === '+' ? ['✓', GOOD] : r[0] === '-' ? ['✕', BAD] : ['•', '#fff']);
    if (p.variant === 'slide') { // panel grows a row at a time as each one is said
      const s = sp(0, {damping: 16, stiffness: 140, mass: 0.9});
      const grow = rows.reduce((acc2, _, i) => acc2 + rowH * Math.min(1, Math.max(0, sp(dly(i), {damping: 15, stiffness: 170, mass: 0.8}))), 0);
      const ph = Math.max(2, Math.round((grow + 60) / 2) * 2);
      const fullPh = rows.length * rowH + 60;
      const x = interpolate(s, [0, 1], [-w - 80, X]);
      body = (
        <div style={{position: 'absolute', left: x, top: 540 - fullPh / 2, width: w, height: ph, transform: `scale(${leaveScale})`, transformOrigin: '0 0'}}>
          <Glass width={w} height={ph} radius={42} {...GLASS} lightAngle={light} sheen={rows.map((_, i) => sheenAt(dly(i) + 2)).find((v) => v !== undefined)} opacity={leaveOp}>
            {rows.map((r, i) => {
              const d = dly(i) + 2;
              const a = reveal(d);
              const glint = interpolate(t, [d + 2, d + 8, d + 26], [0, 1, 0], clamp);
              const [ic, col] = icon(r);
              return (
                <div key={i} style={{position: 'absolute', left: 22, right: 22, top: 30 + i * rowH, height: rowH - 10, borderRadius: 24, display: 'flex', alignItems: 'center', gap: 22, padding: '0 22px',
                  background: `linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,${0.16 * glint}) 55%, rgba(255,255,255,0))`, opacity: a * leaveOp, transform: `translateX(${(1 - a) * 30}px)`}}>
                  <span style={{...TXT, fontSize: 44 * k, color: col as string, width: 44, textAlign: 'center'}}>{ic}</span>
                  <Rich t={r.slice(1).trim()} style={{...TXT, fontSize: size}} />
                </div>
              );
            })}
          </Glass>
        </div>
      );
    } else {
      const top = 540 - (rows.length * 112) / 2;
      body = (
        <>
          {rows.map((r, i) => {
            const s = sp(dly(i), {damping: 11, stiffness: 170, mass: 0.7});
            const [ic, col] = icon(r);
            const tw = measureText({text: plain(r.slice(1).trim()), fontFamily: DISPLAY_FONT, fontSize: size, fontWeight: '700'}).width;
            const pw = Math.min(AV, Math.round((tw + 150) / 2) * 2);
            return (
              <div key={i} style={{position: 'absolute', left: X, top: top + i * 112, width: pw, height: 96, transform: `scale(${Math.max(0, s) * leaveScale})`, transformOrigin: '0 50%'}}>
                <Glass width={pw} height={96} radius={48} {...GLASS} lightAngle={light + i * 20} sheen={sheenAt(dly(i) + 4)} opacity={Math.min(1, Math.max(0, s) * 1.6) * leaveOp}>
                  <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', gap: 18, paddingLeft: 30, opacity: reveal(dly(i) + 5) * leaveOp}}>
                    <span style={{...TXT, fontSize: 40 * k, color: col as string}}>{ic}</span>
                    <Rich t={r.slice(1).trim()} style={{...TXT, fontSize: size}} />
                  </div>
                </Glass>
              </div>
            );
          })}
        </>
      );
    }
  }

  if (ready && p.variant === 'versus' && p.rows) {
    const cw = Math.min(330, Math.floor((AV - 24) / 2)), ch = 290;
    body = (
      <>
        {p.rows.slice(0, 2).map((r, i) => {
          const s = sp(dly(i), {damping: 12, stiffness: 150, mass: 0.8});
          const good = r[0] === '+';
          return (
            <div key={i} style={{position: 'absolute', left: X + i * (cw + 24), top: 540 - ch / 2 + (1 - Math.min(1, Math.max(0, s))) * 120, width: cw, height: ch, transform: `scale(${(0.7 + 0.3 * Math.min(1.1, Math.max(0, s))) * leaveScale})`}}>
              <Glass width={cw} height={ch} radius={46} {...GLASS} tint={good ? 'rgba(124,240,176,0.14)' : 'rgba(10,12,20,0.34)'} glow={good ? 0.5 : 0} lightAngle={light} sheen={sheenAt(dly(i) + 6)} opacity={Math.min(1, Math.max(0, s) * 1.5) * leaveOp}>
                <div style={{position: 'absolute', inset: 0, padding: 34, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', opacity: reveal(dly(i) + 6) * leaveOp}}>
                  <span style={{...TXT, fontSize: 64, color: good ? GOOD : BAD}}>{good ? '✓' : '✕'}</span>
                  <Rich t={r.slice(1).trim()} style={{...TXT, fontSize: 48 * k, lineHeight: 1.08}} />
                </div>
              </Glass>
            </div>
          );
        })}
      </>
    );
  }

  return (
    <AbsoluteFill style={{background: '#000'}}>
      <OffthreadVideo src={p.videoSrc.startsWith('http') ? p.videoSrc : staticFile(p.videoSrc)} startFrom={p.startFrame} muted style={{width: '100%', height: '100%'}} />
      {body}
    </AbsoluteFill>
  );
};
