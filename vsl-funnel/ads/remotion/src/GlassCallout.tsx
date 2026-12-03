import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {measureText} from '@remotion/layout-utils';
import {DISPLAY_FONT} from './fonts';
import {useFontsReady} from './useFontsReady';
import {Glass} from './glass/Glass';

// One long-form callout rendered over its own slice of the cut footage, so the glass refracts the real video.
// Six entrance styles; every one also exits by melting back down.

export type GlassCalloutProps = {
  videoSrc: string;
  startFrame: number; // where this slice starts in the cut video
  durationInFrames: number;
  variant: 'drop' | 'bloom' | 'slide' | 'stack' | 'versus' | 'lens';
  h?: string; // headline, *accent*
  rows?: string[]; // '+ text' | '- text' | '• text'
  lead?: number; // frames before the callout begins
  maxRight?: number; // nothing may extend right of this x (keeps Josh's face clear)
};

const ACC = '#FFD66B';
const GOOD = '#7CF0B0';
const BAD = '#FF8C8C';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Rich: React.FC<{t: string; style?: React.CSSProperties}> = ({t, style}) => (
  <span style={style}>
    {t.split(/(\*[^*]+\*)/).map((p, i) =>
      p.startsWith('*') ? (
        <span key={i} style={{color: ACC}}>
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
  let lines = 1, cur = 0;
  const sp = measureText({text: ' ', fontFamily: DISPLAY_FONT, fontSize: size, fontWeight: '700'}).width;
  for (const w of plain(t).split(' ')) {
    const ww = measureText({text: w, fontFamily: DISPLAY_FONT, fontSize: size, fontWeight: '700', letterSpacing: '-0.02em'}).width;
    if (cur && cur + sp + ww > width) { lines++; cur = ww; } else cur += (cur ? sp : 0) + ww;
  }
  return lines;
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

  if (ready && (p.variant === 'drop' || p.variant === 'bloom') && p.h) {
    const size = Math.round(62 * k), w = Math.min(760, AV), padX = 42, padY = 34;
    const lines = lineCount(p.h, size, w - padX * 2);
    const hh = Math.round(lines * size * 1.08 + padY * 2);
    const yC = 540 - hh / 2;
    let x = X, y = yC, gw = w, gh = hh, sx = 1, sy = 1, r = 44;
    const s = sp(0);
    if (p.variant === 'drop') {
      y = interpolate(s, [0, 1], [-hh - 60, yC]);
      const land = Math.max(0, s - 1); // overshoot -> squash like a droplet
      sx = 1 + land * 0.5; sy = 1 - land * 0.7;
    } else {
      const g = sp(0, {damping: 11, stiffness: 120, mass: 0.9});
      gw = interpolate(Math.min(g, 1.15), [0, 0.45, 1], [70, 140, w], {extrapolateRight: 'extend'});
      gh = interpolate(Math.min(g, 1.15), [0, 0.45, 1], [70, 140, hh], {extrapolateRight: 'extend'});
      r = Math.min(gh / 2, 44 + (1 - Math.min(1, g)) * 40);
      x = X + (w - gw) * 0.15; y = 540 - gh / 2;
    }
    const txt = interpolate(t, [10, 22], [0, 1], clamp);
    body = (
      <div style={{position: 'absolute', left: x, top: y, width: Math.max(2, gw), height: Math.max(2, gh), transform: `scale(${sx * leaveScale},${sy * leaveScale})`, transformOrigin: '50% 100%'}}>
        <Glass width={Math.max(2, Math.round(gw / 2) * 2)} height={Math.max(2, Math.round(gh / 2) * 2)} radius={r} {...GLASS} lightAngle={light} sheen={sheenAt(8)} opacity={Math.min(1, s * 2) * leaveOp}>
          <div style={{position: 'absolute', left: padX, top: padY, width: w - padX * 2, opacity: txt * leaveOp, filter: `blur(${(1 - txt) * 8}px)`, transform: `translateY(${(1 - txt) * 14}px)`}}>
            <Rich t={p.h} style={{...TXT, fontSize: size, lineHeight: 1.08, display: 'block'}} />
          </div>
        </Glass>
      </div>
    );
  }

  if (ready && p.variant === 'lens' && p.h) {
    const m = p.h.match(/\*([^*]+)\*/);
    const word = m ? m[1] : plain(p.h).split(' ').slice(-1)[0];
    const s = sp(0, {damping: 10, stiffness: 140, mass: 0.7});
    const D = Math.round(Math.min(300, AV * 0.55));
    const cx = X + D / 2 + 10, cy = 400;
    const size = Math.round(54 * k), w = Math.min(760, AV);
    const lines = lineCount(p.h, size, w - 80);
    const ph = Math.round(lines * size * 1.1 + 64);
    const pill = sp(8);
    const bob = Math.sin(f / 18) * 6;
    const ws = Math.min(1, (D * 0.74) / Math.max(1, measureText({text: word, fontFamily: DISPLAY_FONT, fontSize: 120 * 0.82, fontWeight: '800'}).width));
    body = (
      <>
        <div style={{position: 'absolute', left: cx - D / 2, top: cy - D / 2 + bob, width: D, height: D, transform: `scale(${s * leaveScale})`}}>
          <Glass width={D} height={D} radius={D / 2} {...GLASS} bezel={70} refraction={120} tint="rgba(255,214,107,0.10)" lightAngle={light} sheen={sheenAt(6)} opacity={leaveOp}>
            <div style={{position: 'absolute', inset: 0, display: 'grid', placeItems: 'center'}}>
              <span style={{...TXT, fontWeight: 800, fontSize: 120 * ws * 0.82, color: ACC, whiteSpace: 'nowrap', opacity: interpolate(t, [8, 18], [0, 1], clamp) * leaveOp}}>{word}</span>
            </div>
          </Glass>
        </div>
        <div style={{position: 'absolute', left: X, top: cy + D / 2 + 40, width: w, height: ph, transform: `translateX(${(1 - Math.min(1, pill)) * -90}px) scale(${leaveScale})`, transformOrigin: '0 50%'}}>
          <Glass width={w} height={ph} radius={Math.min(40, ph / 2)} {...GLASS} lightAngle={light} sheen={sheenAt(14)} opacity={Math.min(1, pill * 1.5) * leaveOp}>
            <div style={{position: 'absolute', left: 40, top: 32, width: w - 80, opacity: interpolate(t, [14, 24], [0, 1], clamp) * leaveOp}}>
              <Rich t={p.h} style={{...TXT, fontSize: size, lineHeight: 1.1, display: 'block'}} />
            </div>
          </Glass>
        </div>
      </>
    );
  }

  if (ready && (p.variant === 'slide' || p.variant === 'stack') && p.rows) {
    const rows = p.rows;
    const size = Math.round(50 * k), rowH = Math.round(92 * k), w = Math.min(740, AV);
    const icon = (r: string) => (r[0] === '+' ? ['✓', GOOD] : r[0] === '-' ? ['✕', BAD] : ['•', '#fff']);
    if (p.variant === 'slide') {
      const s = sp(0, {damping: 16, stiffness: 140, mass: 0.9});
      const ph = rows.length * rowH + 60;
      const x = interpolate(s, [0, 1], [-w - 80, X]);
      body = (
        <div style={{position: 'absolute', left: x, top: 540 - ph / 2, width: w, height: ph, transform: `scale(${leaveScale})`, transformOrigin: '0 50%'}}>
          <Glass width={w} height={ph} radius={42} {...GLASS} lightAngle={light} sheen={sheenAt(10)} opacity={leaveOp}>
            {rows.map((r, i) => {
              const d = 10 + i * 9;
              const a = interpolate(t, [d, d + 10], [0, 1], clamp);
              const glint = interpolate(t, [d + 2, d + 8, d + 26], [0, 1, 0], clamp);
              const [ic, col] = icon(r);
              return (
                <div key={i} style={{position: 'absolute', left: 22, right: 22, top: 30 + i * rowH, height: rowH - 10, borderRadius: 24, display: 'flex', alignItems: 'center', gap: 22, padding: '0 22px',
                  background: `linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,${0.16 * glint}) 55%, rgba(255,255,255,0))`, opacity: a * leaveOp, transform: `translateX(${(1 - a) * 30}px)`}}>
                  <span style={{...TXT, fontSize: 44, color: col as string, width: 44, textAlign: 'center'}}>{ic}</span>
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
            const s = sp(i * 9, {damping: 11, stiffness: 170, mass: 0.7});
            const [ic, col] = icon(r);
            const tw = measureText({text: plain(r.slice(1).trim()), fontFamily: DISPLAY_FONT, fontSize: size, fontWeight: '700'}).width;
            const pw = Math.min(AV, Math.round((tw + 150) / 2) * 2);
            return (
              <div key={i} style={{position: 'absolute', left: X, top: top + i * 112, width: pw, height: 96, transform: `scale(${Math.max(0, s) * leaveScale})`, transformOrigin: '0 50%'}}>
                <Glass width={pw} height={96} radius={48} {...GLASS} lightAngle={light + i * 20} sheen={sheenAt(i * 9 + 4)} opacity={Math.min(1, s * 1.6) * leaveOp}>
                  <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', gap: 18, paddingLeft: 30, opacity: interpolate(t, [i * 9 + 5, i * 9 + 13], [0, 1], clamp) * leaveOp}}>
                    <span style={{...TXT, fontSize: 40, color: col as string}}>{ic}</span>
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
          const s = sp(i * 12, {damping: 12, stiffness: 150, mass: 0.8});
          const good = r[0] === '+';
          return (
            <div key={i} style={{position: 'absolute', left: X + i * (cw + 24), top: 540 - ch / 2 + (1 - Math.min(1, s)) * 120, width: cw, height: ch, transform: `scale(${(0.7 + 0.3 * Math.min(1.1, s)) * leaveScale})`}}>
              <Glass width={cw} height={ch} radius={46} {...GLASS} tint={good ? 'rgba(124,240,176,0.14)' : 'rgba(10,12,20,0.34)'} glow={good ? 0.5 : 0} lightAngle={light} sheen={sheenAt(i * 12 + 6)} opacity={Math.min(1, s * 1.5) * leaveOp}>
                <div style={{position: 'absolute', inset: 0, padding: 34, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', opacity: interpolate(t, [i * 12 + 6, i * 12 + 14], [0, 1], clamp) * leaveOp}}>
                  <span style={{...TXT, fontSize: 64, color: good ? GOOD : BAD}}>{good ? '✓' : '✕'}</span>
                  <Rich t={r.slice(1).trim()} style={{...TXT, fontSize: 48, lineHeight: 1.08}} />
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
