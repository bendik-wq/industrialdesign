import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {Glass} from './glass/Glass';
import {DISPLAY_FONT, TEXT_FONT} from './fonts';

export type TopFiveItem = {
  rank: number;
  name: string;
  area: string;        // suburb, state
  rating: number;      // Google rating
  reviews: number;     // Google review count
  tags: string[];      // 2-3 services from the Google listing
  details?: string[];  // #1 only: address, hours, booking line
  blurb?: string;      // one-line description from the clinic's own site
};
export type TopFiveProps = {
  kicker: string;      // e.g. "TOP 5"
  title: string;       // e.g. "Physio clinics in Williamstown"
  year: string;        // e.g. "2026"
  items: TopFiveItem[];// ranks 1..5 (any order)
  cta: string;         // e.g. "Book: paramountphysiotherapy.com.au"
  disclosure: string;  // shown throughout, bottom
  method: string;      // shown on outro
  /** frame lengths from the voiceover: intro, ranks 1..5, outro. Falls back to fixed timings. */
  segs?: {intro: number; items: number[]; outro: number};
};

export const TOP5_INTRO = 75, TOP5_ITEM = 120, TOP5_ONE = 190, TOP5_OUTRO = 150;
const timing = (p: Partial<TopFiveProps>) => p.segs ?? {intro: TOP5_INTRO, items: [TOP5_ONE, TOP5_ITEM, TOP5_ITEM, TOP5_ITEM, TOP5_ITEM], outro: TOP5_OUTRO};
export const top5Duration = (p: Partial<TopFiveProps> = {}) => { const t = timing(p); return t.intro + t.items.reduce((a, b) => a + b, 0) + t.outro; };

const GOLD = '#F5D7A1', ICE = '#A8E6FF';

const Backdrop: React.FC = () => {
  const f = useCurrentFrame();
  const blob = (x: number, y: number, r: number, c: string, sp: number, ph: number) => (
    <div style={{
      position: 'absolute', width: r, height: r, borderRadius: '50%', background: c, filter: 'blur(120px)',
      left: x + Math.sin(f / sp + ph) * 140, top: y + Math.cos(f / (sp * 1.3) + ph) * 180, opacity: 0.9,
    }} />
  );
  return (
    <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 0%, #10233a 0%, #070b14 55%, #04060b 100%)', overflow: 'hidden'}}>
      {blob(-200, 150, 900, '#1f6f9a', 90, 0)}
      {blob(500, 900, 800, '#6b3fa0', 110, 1.7)}
      {blob(100, 1300, 900, '#b07a3c', 130, 3.1)}
      {blob(600, -200, 700, '#2aa7a0', 100, 4.4)}
      {/* fine grid for depth */}
      <AbsoluteFill style={{
        backgroundImage: 'linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)',
        backgroundSize: '72px 72px', transform: `translateY(${(f * 0.6) % 72}px)`,
      }} />
    </AbsoluteFill>
  );
};

const Stars: React.FC<{rating: number; t: number; size?: number}> = ({rating, t, size = 40}) => (
  <div style={{display: 'flex', gap: 6}}>
    {[0, 1, 2, 3, 4].map((i) => {
      const fill = Math.max(0, Math.min(1, rating - i)) * Math.max(0, Math.min(1, t * 5 - i));
      return (
        <div key={i} style={{position: 'relative', width: size, height: size, fontSize: size, lineHeight: 1}}>
          <span style={{position: 'absolute', color: 'rgba(255,255,255,0.18)'}}>★</span>
          <span style={{position: 'absolute', color: GOLD, width: `${fill * 100}%`, overflow: 'hidden', whiteSpace: 'nowrap'}}>★</span>
        </div>
      );
    })}
  </div>
);

const Card: React.FC<{item: TopFiveItem; start: number; dur: number; hero?: boolean}> = ({item, start, dur, hero}) => {
  const f = useCurrentFrame(); const {fps, width, height} = useVideoConfig();
  const wide = width > height;
  const t = f - start;
  if (t < 0 || t > dur) return null;
  const inS = spring({frame: t, fps, config: {damping: 14, stiffness: 120, mass: 0.9}});
  const out = interpolate(t, [dur - 14, dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic)});
  const y = interpolate(inS, [0, 1], [260, 0]) - out * 220;
  const sc = interpolate(inS, [0, 1], [0.86, 1]) * (1 - out * 0.08);
  const op = Math.min(1, t / 6) * (1 - out);
  const W = wide ? 1400 : 940, H = wide ? (hero ? 700 : 670) : (hero ? 980 : 720);
  const rankS = spring({frame: t - 4, fps, config: {damping: 9, stiffness: 140}});
  const line = (d: number) => interpolate(t, [d, d + 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: 'absolute', left: (width - W) / 2, top: wide ? (hero ? 250 : 270) : (hero ? 400 : 520), transform: `translateY(${y}px) scale(${sc})`}}>
      <Glass width={W} height={H} radius={64} refraction={hero ? 60 : 48} blur={10} opacity={op}
        tint={hero ? 'rgba(245,215,161,0.10)' : 'rgba(255,255,255,0.07)'} lightAngle={-35 + t * 0.6}
        sheen={interpolate(t, [8, 40], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})} glow={hero ? 0.6 : 0.2}>
        <div style={{position: 'absolute', inset: 0, padding: '56px 60px', color: 'white', fontFamily: TEXT_FONT, opacity: op}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
            <div style={{
              fontFamily: DISPLAY_FONT, fontWeight: 900, fontSize: hero ? 210 : 170, lineHeight: 0.85, letterSpacing: -6,
              transform: `scale(${0.6 + 0.4 * rankS})`, transformOrigin: 'left center',
              background: hero ? `linear-gradient(160deg, #fff 10%, ${GOLD} 60%, #c9954f)` : `linear-gradient(160deg, #fff 20%, ${ICE})`,
              WebkitBackgroundClip: 'text', color: 'transparent', filter: 'drop-shadow(0 6px 24px rgba(0,0,0,0.35))',
            }}>#{item.rank}</div>
            {hero && <div style={{fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 34, letterSpacing: 6, color: GOLD,
              opacity: line(18), textTransform: 'uppercase'}}>Our #1 pick</div>}
          </div>
          <div style={{fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: item.name.length > 34 ? 58 : 68, lineHeight: 1.05,
            marginTop: 26, letterSpacing: -1, opacity: line(6), transform: `translateY(${(1 - line(6)) * 20}px)`}}>{item.name}</div>
          <div style={{fontSize: 36, fontWeight: 600, color: 'rgba(255,255,255,0.72)', marginTop: 14, opacity: line(12)}}>{item.area}</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 30, opacity: line(16)}}>
            <Stars rating={item.rating} t={line(16)} />
            <div style={{fontSize: 36, fontWeight: 700}}>{item.rating.toFixed(1)}</div>
            <div style={{fontSize: 30, color: 'rgba(255,255,255,0.65)'}}>{item.reviews.toLocaleString('en-AU')} Google reviews</div>
          </div>
          <div style={{display: 'flex', flexWrap: 'wrap', gap: 14, marginTop: 30}}>
            {item.tags.map((tg, i) => (
              <div key={tg} style={{opacity: line(22 + i * 4), transform: `translateY(${(1 - line(22 + i * 4)) * 16}px)`,
                padding: '12px 24px', borderRadius: 999, fontSize: 28, fontWeight: 600,
                border: `1.5px solid ${hero ? 'rgba(245,215,161,0.55)' : 'rgba(168,230,255,0.45)'}`, background: 'rgba(255,255,255,0.06)'}}>{tg}</div>
            ))}
          </div>
          {item.blurb && (
            <div style={{fontSize: 32, fontWeight: 600, marginTop: 28, color: hero ? GOLD : 'rgba(255,255,255,0.9)', opacity: line(30),
              transform: `translateY(${(1 - line(30)) * 14}px)`}}>{item.blurb}</div>
          )}
          {hero && item.details && (
            <div style={wide ? {position: 'absolute', top: 64, right: 60, display: 'flex', flexDirection: 'column', gap: 14, alignItems: 'flex-end', textAlign: 'right'}
              : {marginTop: 40, display: 'flex', flexDirection: 'column', gap: 16}}>
              {item.details.map((d, i) => (
                <div key={d} style={{fontSize: 32, fontWeight: 500, color: 'rgba(255,255,255,0.86)', opacity: line(40 + i * 8),
                  transform: `translateX(${(1 - line(40 + i * 8)) * (wide ? -30 : 30)}px)`}}>{d}</div>
              ))}
            </div>
          )}
        </div>
      </Glass>
    </div>
  );
};

export const TopFive: React.FC<TopFiveProps> = (p) => {
  const f = useCurrentFrame(); const {fps, durationInFrames} = useVideoConfig();
  const T = timing(p);
  const byRank = [...p.items].sort((a, b) => a.rank - b.rank); // 1,2,3,4,5
  const starts = T.items.map((_, i) => T.intro + T.items.slice(0, i).reduce((a, b) => a + b, 0));
  const oneStart = starts[0];
  const outroStart = starts[4] + T.items[4];
  const wide = useVideoConfig().width > useVideoConfig().height;
  const introT = spring({frame: f, fps, config: {damping: 12, stiffness: 90}});
  const introOut = interpolate(f, [T.intro - 12, T.intro], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const headerIn = interpolate(f, [T.intro - 6, T.intro + 10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const outT = f - outroStart;
  const outS = spring({frame: outT, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{fontFamily: TEXT_FONT, color: 'white'}}>
      <Backdrop />
      {/* intro title */}
      {f < T.intro && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center',
          opacity: 1 - introOut, transform: `scale(${0.9 + 0.1 * introT + introOut * 0.15})`}}>
          <div style={{fontFamily: DISPLAY_FONT, fontWeight: 900, fontSize: 300, letterSpacing: -12, lineHeight: 0.9,
            background: `linear-gradient(170deg, #fff 30%, ${ICE})`, WebkitBackgroundClip: 'text', color: 'transparent'}}>{p.kicker}</div>
          <div style={{fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: 76, lineHeight: 1.08, marginTop: 30, padding: '0 80px'}}>{p.title}</div>
          <div style={{fontSize: 38, fontWeight: 600, color: GOLD, marginTop: 30, letterSpacing: 4}}>{p.year} · RANKED</div>
        </AbsoluteFill>
      )}
      {/* persistent header during the countdown */}
      {f >= T.intro - 6 && f < outroStart && (
        <div style={{position: 'absolute', top: wide ? 70 : 170, left: 0, right: 0, textAlign: 'center', opacity: headerIn}}>
          <div style={{fontFamily: DISPLAY_FONT, fontWeight: 900, fontSize: 64, letterSpacing: -1}}>{p.kicker} {p.title}</div>
          <div style={{fontSize: 30, color: 'rgba(255,255,255,0.6)', marginTop: 10, letterSpacing: 3}}>{p.year} · GOOGLE-RATED</div>
        </div>
      )}
      {byRank.map((it, i) => <Card key={it.rank} item={it} start={starts[i]} dur={T.items[i]} hero={it.rank === 1} />)}
      {/* #1 build-up flash */}
      <AbsoluteFill style={{pointerEvents: 'none', background: `radial-gradient(circle at 50% 45%, rgba(245,215,161,0.45), transparent 60%)`,
        opacity: interpolate(f, [oneStart - 4, oneStart + 2, oneStart + 20], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}} />
      {/* outro */}
      {outT >= 0 && (
        <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: '0 80px',
          opacity: Math.min(1, outT / 10), transform: `translateY(${(1 - outS) * 60}px)`}}>
          <div style={{fontFamily: DISPLAY_FONT, fontWeight: 900, fontSize: wide ? 64 : 72, lineHeight: 1.05}}>{p.kicker} {p.title}</div>
          <div style={{fontSize: 30, color: GOLD, letterSpacing: 4, marginTop: 12, fontWeight: 600}}>{p.year} · GOOGLE-RATED</div>
          <div style={{marginTop: wide ? 36 : 60, display: 'flex', flexDirection: 'column', gap: wide ? 16 : 26, textAlign: 'left'}}>
            {byRank.map((it, i) => {
              const r = interpolate(outT, [6 + i * 5, 18 + i * 5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
              return (
                <div key={it.rank} style={{display: 'flex', alignItems: 'baseline', gap: 24, opacity: r, transform: `translateX(${(1 - r) * 40}px)`}}>
                  <div style={{fontFamily: DISPLAY_FONT, fontWeight: 900, fontSize: wide ? 50 : 58, width: wide ? 80 : 96,
                    color: it.rank === 1 ? GOLD : ICE}}>#{it.rank}</div>
                  <div>
                    <div style={{fontFamily: DISPLAY_FONT, fontWeight: 800, fontSize: wide ? 40 : 44, lineHeight: 1.1}}>{it.name}</div>
                    <div style={{fontSize: wide ? 24 : 28, color: 'rgba(255,255,255,0.65)', marginTop: 4}}>
                      {it.area} · {it.rating.toFixed(1)}★ · {it.reviews.toLocaleString('en-AU')} reviews</div>
                  </div>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      )}
      {/* disclosure, always on */}
      <div style={{position: 'absolute', bottom: wide ? 40 : 120, left: 60, right: 60, textAlign: 'center', fontSize: 24,
        color: 'rgba(255,255,255,0.55)', lineHeight: 1.35}}>{p.disclosure}</div>
      {f > durationInFrames && null}
    </AbsoluteFill>
  );
};
