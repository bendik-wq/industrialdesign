// Stick-figure engine: forward kinematics -> SVG. Shared by the static ads and the animation.
// A pose is a set of joint angles in degrees. Limb angles are measured from straight down,
// positive towards the figure's front (+x when facing right). Elbow and knee angles are
// relative to the upper limb. Torso angle is the lean from vertical (+ = forward).
(function (g) {
  const INK = '#111317';
  const D = Math.PI / 180;
  const BONES = { torso: 80, head: 18, upper: 40, fore: 38, thigh: 48, shin: 48 };

  const P = {
    stand:   { t: 0,  h: 0,   la: [-8, 6],   ra: [8, 6],     ll: [-4, 0],   rl: [5, 0] },
    hunch:   { t: 16, h: 10,  la: [-40, 95], ra: [12, 20],   ll: [-6, 4],   rl: [8, 6] },   // hand on lower back
    sit:     { t: -2, h: 6,   la: [20, 40],  ra: [28, 40],   ll: [86, -86], rl: [90, -90] },
    sitSlump:{ t: 14, h: 18,  la: [-30, 90], ra: [40, 30],   ll: [84, -84], rl: [90, -92] },
    armsUp:  { t: 0,  h: -8,  la: [-160, 0], ra: [160, 0],   ll: [-6, 0],   rl: [6, 0] },
    reachUp: { t: -4, h: -14, la: [150, 20], ra: [165, 10],  ll: [-8, 0],   rl: [6, 0] },
    kick:    { t: -10,h: 0,   la: [-50, 20], ra: [40, 30],   ll: [-12, 10], rl: [62, -8] },
    kickPrep:{ t: 6,  h: 0,   la: [30, 30],  ra: [-40, 30],  ll: [-6, 4],   rl: [-40, -60] },
    squat:   { t: 34, h: -20, la: [80, 0],   ra: [88, 0],    ll: [84, -118],rl: [88, -122] },
    lunge:   { t: 4,  h: 0,   la: [-20, 30], ra: [20, 30],   ll: [-38, -50],rl: [52, -52] },
    physio:  { t: 8,  h: 6,   la: [60, 30],  ra: [75, 25],   ll: [-6, 0],   rl: [8, 0] },
    lie:     { t: 0,  h: 0,   la: [6, 4],    ra: [10, 4],    ll: [0, 0],    rl: [2, 0] },
    point:   { t: 0,  h: 0,   la: [-8, 6],   ra: [95, 0],    ll: [-4, 0],   rl: [5, 0] },
    carry:   { t: 0,  h: -4,  la: [150, -40],ra: [160, -40], ll: [-6, 0],   rl: [6, 0] },   // hands up holding kid's legs
    ride:    { t: 0,  h: 0,   la: [-150, 20],ra: [150, -20], ll: [70, -70], rl: [-70, 70] }, // kid on shoulders, arms up
    wave:    { t: 0,  h: 0,   la: [-8, 6],   ra: [150, 30],  ll: [-4, 0],   rl: [5, 0] },
  };

  function walkPose(phase, run) {
    const s = Math.sin(phase * 2 * Math.PI), c = Math.cos(phase * 2 * Math.PI);
    const A = run ? 42 : 24, K = run ? 70 : 34;
    return {
      t: run ? 12 : 3, h: 0,
      la: [-s * A * 1.1, run ? 80 : 20], ra: [s * A * 1.1, run ? 80 : 20],
      ll: [s * A, -Math.max(0, -c) * K], rl: [-s * A, -Math.max(0, c) * K],
    };
  }

  const lerp = (a, b, k) => a + (b - a) * k;
  function mix(p, q, k) {
    const o = {};
    for (const key of Object.keys(p)) {
      o[key] = Array.isArray(p[key]) ? p[key].map((v, i) => lerp(v, q[key][i], k)) : lerp(p[key], q[key], k);
    }
    return o;
  }

  // Returns joint positions for a pose. x,y = hip. s = scale. f = facing (1 right, -1 left). rot = whole-body rotation.
  function joints(pose, { x = 0, y = 0, s = 1, f = 1, rot = 0 } = {}) {
    const B = BONES;
    const R = (dx, dy) => {
      const c = Math.cos(rot * D), sn = Math.sin(rot * D);
      return [x + (dx * c - dy * sn) * s, y + (dx * sn + dy * c) * s];
    };
    const tor = pose.t * D;
    const neck = [Math.sin(tor) * B.torso * f, -Math.cos(tor) * B.torso];
    const sh = [Math.sin(tor) * B.torso * 0.9 * f, -Math.cos(tor) * B.torso * 0.9];
    const ha = (pose.t + pose.h) * D;
    const head = [neck[0] + Math.sin(ha) * (B.head + 3) * f, neck[1] - Math.cos(ha) * (B.head + 3)];
    const limb = (root, [a, b], l1, l2) => {
      const a1 = a * D, a2 = (a + b) * D;
      const m = [root[0] + Math.sin(a1) * l1 * f, root[1] + Math.cos(a1) * l1];
      const e = [m[0] + Math.sin(a2) * l2 * f, m[1] + Math.cos(a2) * l2];
      return [m, e];
    };
    const tl = pose.t * D; // arms hang relative to the world, offset by torso lean
    const la = limb(sh, [pose.la[0], pose.la[1]], B.upper, B.fore);
    const ra = limb(sh, [pose.ra[0], pose.ra[1]], B.upper, B.fore);
    const ll = limb([0, 0], pose.ll, B.thigh, B.shin);
    const rl = limb([0, 0], pose.rl, B.thigh, B.shin);
    const T = (p) => R(p[0], p[1]);
    return {
      hip: T([0, 0]), neck: T(neck), sh: T(sh), head: T(head),
      le: T(la[0]), lh: T(la[1]), re: T(ra[0]), rh: T(ra[1]),
      lk: T(ll[0]), lf: T(ll[1]), rk: T(rl[0]), rf: T(rl[1]),
      r: B.head * s,
    };
  }

  function svg(pose, o = {}) {
    const j = joints(pose, o);
    const s = o.s || 1;
    const sw = (o.sw || 8) * s;
    const col = o.color || INK;
    const pl = (...pts) => 'M' + pts.map((p) => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' L');
    const d = [
      pl(j.hip, j.neck),
      pl(j.sh, j.le, j.lh), pl(j.sh, j.re, j.rh),
      pl(j.hip, j.lk, j.lf), pl(j.hip, j.rk, j.rf),
    ].join(' ');
    const halo = o.halo ? `<path d="${d}" fill="none" stroke="#fff" stroke-width="${sw + o.halo * 2}" stroke-linecap="round" stroke-linejoin="round"/>` +
      `<circle cx="${j.head[0].toFixed(1)}" cy="${j.head[1].toFixed(1)}" r="${(j.r + o.halo).toFixed(1)}" fill="#fff"/>` : '';
    return `<g opacity="${o.opacity ?? 1}">${halo}<path d="${d}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>` +
      `<circle cx="${j.head[0].toFixed(1)}" cy="${j.head[1].toFixed(1)}" r="${j.r.toFixed(1)}" fill="${col}"/></g>`;
  }

  // Hip height above the ground for a standing pose at scale s.
  const LEG = (s = 1) => (BONES.thigh + BONES.shin) * s;

  // Hip y that puts the lowest foot on the ground line gy.
  function hipOn(pose, o, gy) {
    const j = joints(pose, { ...o, y: 0 });
    return gy - Math.max(j.lf[1], j.rf[1]) - ((o.sw || 8) * (o.s || 1)) / 2;
  }

  // Two-bone IK: returns a copy of pose with arm 'la' or 'ra' reaching for world point [tx, ty].
  function reach(pose, o, arm, target, bend = 1) {
    const s = o.s || 1, f = o.f || 1;
    const j = joints(pose, o);
    const dx = (target[0] - j.sh[0]) / s * f, dy = (target[1] - j.sh[1]) / s;
    const l1 = BONES.upper, l2 = BONES.fore;
    const d = Math.min(Math.hypot(dx, dy), l1 + l2 - 0.01);
    const base = Math.atan2(dx, dy) / D;
    const a = Math.acos(clampC((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))) / D;
    const b = 180 - Math.acos(clampC((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2))) / D;
    return { ...pose, [arm]: [base - a * bend, b * bend] };
  }
  const clampC = (v) => Math.max(-1, Math.min(1, v));

  // Dad carrying a kid on his shoulders, drawn front-on: the kid's legs straddle dad's head and
  // hang over his chest; dad's hands hold the kid's shins. Returns SVG (kid behind, dad in front).
  function onShoulders(dadPose, o, kidScale = 0.6, kidPose) {
    const s = o.s || 1;
    const dj = joints(dadPose, o);
    const kp = kidPose || { t: 0, h: -6, la: [-150, 10], ra: [150, -10], ll: [-72, 68], rl: [72, -68] };
    const ko = { x: dj.neck[0], y: dj.neck[1] - 30 * s, s: kidScale * s, f: 1, sw: (o.sw || 8) * 0.9 / kidScale };
    const kj = joints(kp, ko);
    const mid = (k, a) => [kj[k][0] + (kj[a][0] - kj[k][0]) * .5, kj[k][1] + (kj[a][1] - kj[k][1]) * .5];
    const best = (pose, arm, target) => {
      const A = reach(pose, o, arm, target, 1), B = reach(pose, o, arm, target, -1);
      const e = (p) => { const j = joints(p, o); return Math.abs((arm === 'la' ? j.le : j.re)[0] - j.sh[0]); };
      return e(A) >= e(B) ? A : B;
    };
    let dp = best(dadPose, 'la', mid('lk', 'lf'));
    dp = best(dp, 'ra', mid('rk', 'rf'));
    return svg(kp, ko) + svg(dp, { ...o, halo: 3 * s });
  }

  g.Stick = { P, walkPose, mix, joints, svg, LEG, BONES, INK, hipOn, reach, onShoulders };
})(typeof window !== 'undefined' ? window : globalThis);
