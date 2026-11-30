import React from 'react';
import {AbsoluteFill, Audio, interpolate, interpolateColors, staticFile, useCurrentFrame, Easing} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Inter';

const {fontFamily} = loadFont('normal', {weights: ['300', '400'], subsets: ['latin']});

// Hand-drawn chalk intro: painted colour fields, glowing white line drawings that draw on and "boil",
// tiny poem-like captions, ambient score. 1920x1080 @ 30fps, 32s.

const W = 1920;
const H = 1080;
const ease = Easing.bezier(0.45, 0, 0.2, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// scene colour keys (frame -> painted base colour)
const BG_F = [0, 260, 330, 430, 520, 640, 700, 820, 960];
const BG_C = ['#2F5A26', '#3B6A2C', '#A86A1C', '#B5481E', '#A8261A', '#7A1E14', '#8C8F22', '#6E8A24', '#22361A'];

const HEAD =
  'M -60 200 C -70 140 -112 112 -112 40 C -112 -62 -60 -152 20 -152 C 92 -152 122 -100 122 -50 C 122 -20 110 2 126 26 L 152 70 C 156 82 140 86 130 86 C 136 100 130 110 120 113 C 128 126 124 141 104 146 C 88 150 70 148 60 162 C 50 176 56 190 62 200';
const EYE = 'M 66 -22 Q 82 -28 94 -18';
const TRI = 'M 0 -55 L 50 32 L -50 32 Z';
const CIRC = 'M 42 0 A 42 42 0 1 1 -42 0 A 42 42 0 1 1 42 0';
const SQ = 'M -38 -38 L 38 -38 L 38 38 L -38 38 Z';
const STAR = 'M 0 -50 L 12 -15 L 48 -15 L 19 6 L 30 42 L 0 20 L -30 42 L -19 6 L -48 -15 L -12 -15 Z';
const HOUSE = 'M -120 40 L 0 -70 L 120 40 M -92 18 L -92 150 L 92 150 L 92 18 M -26 150 L -26 74 L 26 74 L 26 150';
const BANK =
  'M -210 -40 L 0 -140 L 210 -40 Z M -190 -40 L 190 -40 M -150 -28 L -150 120 M -75 -28 L -75 120 M 0 -28 L 0 120 M 75 -28 L 75 120 M 150 -28 L 150 120 M -210 132 L 210 132 M -232 152 L 232 152';

const Defs: React.FC<{seed: number}> = ({seed}) => (
  <defs>
    <filter id="chalk" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={2} seed={seed} result="n" />
      <feDisplacementMap in="SourceGraphic" in2="n" scale={7} xChannelSelector="R" yChannelSelector="G" result="d" />
      <feGaussianBlur in="d" stdDeviation={5} result="g" />
      <feMerge>
        <feMergeNode in="g" />
        <feMergeNode in="g" />
        <feMergeNode in="d" />
      </feMerge>
    </filter>
  </defs>
);

/** a chalk stroke that draws itself on between frames a..b and erases between c..d */
const Line: React.FC<{d: string; a: number; b: number; c?: number; e?: number; w?: number; fill?: number}> = ({d, a, b, c = 9999, e = 10000, w = 5, fill = 0}) => {
  const f = useCurrentFrame();
  const draw = interpolate(f, [a, b], [0, 1], {...clamp, easing: ease});
  const out = interpolate(f, [c, e], [1, 0], clamp);
  if (draw <= 0 || out <= 0) return null;
  return (
    <g opacity={out}>
      {fill > 0 ? <path d={d} fill="#F7F0DE" opacity={fill * interpolate(f, [b - 10, b + 15], [0, 1], clamp)} stroke="none" /> : null}
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw} fill="none" stroke="#FFF8E6" strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />
    </g>
  );
};

const Caption: React.FC<{text: string; a: number; b: number; y?: number}> = ({text, a, b, y = 900}) => {
  const f = useCurrentFrame();
  const words = text.split(' ');
  const out = interpolate(f, [b - 12, b], [1, 0], clamp);
  if (f < a || f > b) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', fontFamily, fontWeight: 300, fontSize: 34, letterSpacing: '0.02em', color: '#FFF8E6', opacity: out, textShadow: '0 0 18px rgba(255,248,230,0.35)'}}>
      {words.map((w, i) => {
        const o = interpolate(f, [a + i * 4, a + i * 4 + 14], [0, 1], clamp);
        return (
          <span key={i} style={{opacity: o, filter: `blur(${(1 - o) * 6}px)`, display: 'inline-block', marginRight: '0.32em'}}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

const Painted: React.FC = () => {
  const f = useCurrentFrame();
  const base = interpolateColors(f, BG_F, BG_C);
  const drift = f * 0.15;
  return (
    <AbsoluteFill style={{background: base}}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, mixBlendMode: 'soft-light'}}>
        <filter id="paint">
          <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.006" numOctaves={5} seed={3} />
          <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.4 0 0 0 -0.5" />
        </filter>
        <rect x={-40 + Math.sin(drift / 20) * 20} y={-40} width={W + 80} height={H + 80} filter="url(#paint)" />
      </svg>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: 0.4}}>
        <filter id="brush">
          <feTurbulence type="fractalNoise" baseFrequency="0.007 0.005" numOctaves={4} seed={11} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.4  0 0 0 0 0.35  0 0 0 0 0.3  0 0 0 1.2 -0.45" />
        </filter>
        <rect width={W} height={H} filter="url(#brush)" />
      </svg>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 55% 60% at 50% 48%, rgba(255,220,150,0.20), rgba(0,0,0,0) 60%), radial-gradient(ellipse 90% 90% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)'}} />
    </AbsoluteFill>
  );
};

const at = (x: number, y: number, s = 1, r = 0) => `translate(${x} ${y}) rotate(${r}) scale(${s})`;

export const ChalkIntro: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(f / 3) % 6; // line boil
  const sway = (k: number) => Math.sin((f + k * 40) / 28) * 6;

  // shapes over the heads: hover, collide, fall (frames 150-520)
  const triX = interpolate(f, [150, 300, 360, 430, 520], [640, 700, 880, 900, 860], clamp);
  const triY = interpolate(f, [150, 430, 520], [250, 300, 1300], {...clamp, easing: Easing.in(Easing.quad)});
  const cirX = interpolate(f, [150, 300, 360, 430, 520], [1280, 1220, 1040, 1020, 1100], clamp);
  const cirY = interpolate(f, [150, 430, 520], [250, 300, 1320], {...clamp, easing: Easing.in(Easing.quad)});
  const triR = interpolate(f, [330, 520], [0, 160], clamp);
  const cirS = interpolate(f, [330, 380], [1, 1.25], clamp);

  // finale: circle settles inside the triangle, then constellation
  const fit = interpolate(f, [700, 800], [0, 1], {...clamp, easing: ease});
  const burst = interpolate(f, [830, 930], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const field = [
    [TRI, -520, -230, 0.8, 20],
    [SQ, 480, -260, 0.7, 30],
    [STAR, -300, 210, 0.9, -10],
    [CIRC, 560, 180, 0.6, 0],
    [TRI, 260, 300, 0.5, 200],
    [STAR, 700, -40, 0.55, 15],
    [SQ, -700, 60, 0.5, 45],
    [CIRC, -120, -330, 0.4, 0],
  ] as const;

  return (
    <AbsoluteFill>
      <Painted />
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <Defs seed={seed} />
        <g filter="url(#chalk)">
          {/* 1-2: two people, face to face */}
          <g transform={at(560, 560 + sway(0), 1.15)}>
            <Line d={HEAD} a={10} b={70} c={400} e={430} fill={interpolate(f, [270, 300], [0, 0.85], clamp)} />
            <Line d={EYE} a={60} b={75} c={400} e={430} />
          </g>
          <g transform={`${at(1360, 560 + sway(1), 1.15)} scale(-1 1)`}>
            <Line d={HEAD} a={30} b={90} c={400} e={430} fill={interpolate(f, [270, 300], [0, 0.85], clamp)} />
            <Line d={EYE} a={80} b={95} c={400} e={430} />
          </g>

          {/* 2-4: what each one has; they don't fit; they fall */}
          <g transform={at(triX, triY, 1.1, triR)}>
            <Line d={TRI} a={150} b={185} c={600} e={610} w={6} />
          </g>
          <g transform={at(cirX, cirY, 1.1 * cirS)}>
            <Line d={CIRC} a={170} b={205} c={600} e={610} w={6} />
          </g>

          {/* 5: the bank, and what it wants */}
          <g transform={at(960, 470 + sway(2) * 0.5, 1.1)}>
            <Line d={BANK} a={545} b={600} c={680} e={700} w={5} />
          </g>
          <g transform={at(960, 830, 0.55)}>
            <Line d={HOUSE} a={590} b={630} c={680} e={700} w={8} />
          </g>

          {/* 6: the seller lets you pay over time: triangle + circle find each other */}
          <g transform={at(interpolate(fit, [0, 1], [700, 960]), 500 + sway(3) * (1 - fit), 1.9)}>
            <Line d={TRI} a={705} b={740} w={4} />
          </g>
          <g transform={at(interpolate(fit, [0, 1], [1220, 960]), 500 + interpolate(fit, [0, 1], [-60, 16]), interpolate(fit, [0, 1], [1.4, 0.62]))}>
            <Line d={CIRC} a={715} b={750} w={6} />
          </g>
          {/* installments: small dots travelling from buyer to seller */}
          {Array.from({length: 7}).map((_, i) => {
            const p = interpolate(f, [720 + i * 12, 790 + i * 12], [0, 1], clamp);
            if (p <= 0 || p >= 1) return null;
            const x = interpolate(p, [0, 1], [520, 1400]);
            const y = 760 - Math.sin(p * Math.PI) * 170;
            return <circle key={i} cx={x} cy={y} r={7} fill="#FFF8E6" opacity={Math.sin(p * Math.PI)} />;
          })}

          {/* 7: everything fits - constellation */}
          {field.map(([d, x, y, s, r], i) => (
            <g key={i} transform={at(960 + x * burst, 500 + y * burst, s * (0.3 + burst * 0.7), r + f * (i % 2 ? 0.15 : -0.12))} opacity={burst}>
              <Line d={d} a={830 + i * 3} b={860 + i * 3} w={6} />
            </g>
          ))}
        </g>
      </svg>

      <Caption text="Every business ever sold starts with two people." a={20} b={140} y={880} />
      <Caption text="One owns something. The other wants it." a={150} b={265} y={880} />
      <Caption text="The owner wants his price." a={275} b={345} y={880} />
      <Caption text="The buyer has no money." a={350} b={425} y={880} />
      <Caption text="So most deals die right here." a={440} b={530} y={880} />
      <Caption text="The bank will help." a={545} b={600} y={900} />
      <Caption text="If you hand over your house." a={605} b={690} y={980} />
      <Caption text="Unless the seller lets you pay him over time." a={710} b={825} y={880} />
      <Caption text="Then the business pays for itself." a={835} b={905} y={880} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: 860,
          textAlign: 'center',
          fontFamily,
          fontWeight: 300,
          color: '#FFF8E6',
          opacity: interpolate(f, [905, 925], [0, 1], clamp),
          letterSpacing: '0.3em',
          fontSize: 30,
          textShadow: '0 0 18px rgba(255,248,230,0.35)',
        }}
      >
        JOSH LI · G&amp;L M&amp;A
      </div>
      <Audio src={staticFile('chalk_ambient.wav')} />
    </AbsoluteFill>
  );
};
