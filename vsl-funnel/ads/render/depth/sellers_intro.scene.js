// Cold open for "How to contact and negotiate with sellers". One continuous camera move, no cuts to black.
import {THREE, Stage, track, seg, E, C, D0, FPS, W, H, clamp, mix, frameTex} from './engine.js';
// output timeline: [clip, clip in-point (source s), output start, output end]. Extra picture handles hide under the moves.
export const EDL = [['a', 1412.92, 0, 1.35], ['a', 1415.42, 1.35, 2.42], ['b', 1439.95, 2.42, 7.46], ['b2', 1446.66, 7.46, 9.2],
  ['c', 1543.05, 9.2, 12.35], ['d2', 1653.36, 16.55, 20.0], ['e', 5.46, 20.0, 24.64]];
const IN = {a: 1412.90, b: 1439.92, b2: 1445.0, c: 1543.22, d2: 1653.48, e: 5.46};
export const DUR = 24.64;
const AU = [[113.7,-22.5],[114.2,-26.3],[113.4,-26],[114.6,-28.8],[115.7,-31.9],[115,-34.3],[117.9,-35.1],[120,-33.9],[123.6,-33.9],[126.1,-32.3],[129,-31.7],[131.2,-31.5],[134.2,-33],[135.6,-34.9],[137.8,-32.6],[137.5,-34.2],[138.1,-34.2],[138.5,-35.6],[139.6,-36],[139.8,-37.3],[140.6,-38],[143.5,-38.8],[144.9,-37.9],[146.3,-39.1],[147.6,-37.9],[150,-37.5],[150.2,-36],[151.3,-33.8],[152.5,-32.3],[153.1,-30.5],[153.6,-28.6],[153.1,-27],[153.2,-25.2],[151.5,-24],[150.8,-23.3],[149.2,-21.2],[148.2,-20],[146.3,-18.9],[146,-17.3],[145.4,-15.5],[144.5,-14.2],[143.5,-12.8],[142.6,-10.8],[141.7,-12.8],[141.6,-15],[140.8,-17.4],[139.3,-17.4],[137,-15.9],[135.5,-14.8],[136.7,-12.3],[135,-12.1],[132.6,-11.4],[130.8,-12.4],[129.6,-14.9],[128.2,-14.8],[126.8,-14],[125.2,-15],[123.6,-17.2],[122.2,-18.1],[120,-19.9],[117.5,-20.7],[115.5,-21.5]];
const TAS = [[144.7,-40.7],[148.2,-40.9],[148.2,-42.2],[147,-43.6],[145.5,-42.9]];
const CITY = [[144.96,-37.75,1,30],[151.1,-33.85,.8,32],[152.95,-27.5,.8,18],[115.9,-32,.6,12],[138.65,-34.9,.5,8],[149.1,-35.3,.4,3],[147.3,-42.8,.3,2],[146.8,-19.3,.4,2],[145.75,-16.95,.3,1.5],[130.9,-12.5,.3,1],[143.9,-37.2,1.2,4],[151.6,-32.8,.6,4],[153.3,-28.4,.5,3]];
const inside = (p, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > p[1]) !== (P[j][1] > p[1]) && p[0] < (P[j][0] - P[i][0]) * (p[1] - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };

export async function build(base, scale) {
  const S = new Stage(scale); await S.font('./InterTight-700.ttf');
  const pt = await new THREE.TextureLoader().loadAsync(base + '/plate.jpg'); pt.generateMipmaps = true; pt.minFilter = THREE.LinearMipmapLinearFilter;
  S.s.fog = new THREE.Fog(C.navy, 1750, 3300); const plate = S.plate(pt), josh = S.subject(), dust = S.dust(), w = (s, o) => S.word(s, o);
  // ---- shot 1: the hook
  const A = {no: w('No', {cap: 248}), one: w('one', {cap: 248}), pays: w('pays', {w: 560, color: C.gold}), your: w('your', {w: 560}), price: w('price', {w: 580, color: C.gold})};
  // ---- shot 2: might buy -> the ring
  const B = {might: w('I might', {w: 610}), buy: w('buy it', {w: 560, color: C.gold})};
  const r1 = S.ring('Change the structure   \u2022   '.repeat(2), {R: 420, cap: 69, color: C.gold}), r2 = S.ring('when you get the money   \u2022   '.repeat(2), {R: 545, cap: 46});
  // ---- shot 3: the offer
  const ten = w('$10M', {w: 800, color: C.gold, depth: .34}); const sub = w('over 10 years', {cap: 62, font: 'light', track: .02});
  const bars = [...Array(10)].map((_, i) => { const m = new THREE.Mesh(new THREE.BoxGeometry(58, 1, 58), S.mat(i ? C.white : C.gold, {emissiveIntensity: .22})); m.geometry.translate(0, .5, 0); S.s.add(m); return m; });
  // ---- shot 4: every dot is a clinic
  const map = new THREE.Group(); S.s.add(map); const N = 23000, pos = new Float32Array(N * 3), rnd = new Float32Array(N); let n = 0, seed = 7;
  const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, G = () => Math.sqrt(-2 * Math.log(R())) * Math.cos(6.283 * R()), K = 88;
  const put = (lo, la) => { pos[n * 3] = (lo - 134) * K * .92; pos[n * 3 + 1] = (la + 27) * K; pos[n * 3 + 2] = 0; rnd[n++] = R(); };
  while (n < 9500) { const p = [113 + R() * 41, -44 + R() * 34]; if (inside(p, AU) || inside(p, TAS)) put(...p); }
  const tot = CITY.reduce((a, c) => a + c[3], 0);
  while (n < N) { let q = R() * tot, c; for (c of CITY) { q -= c[3]; if (q < 0) break; } const s = Math.abs(G()) * c[2] * 2.1, a = R() * 6.283, p = [c[0] + Math.cos(a) * s, c[1] + Math.sin(a) * s * .8]; if (inside(p, AU) || inside(p, TAS)) put(...p); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('rnd', new THREE.BufferAttribute(rnd, 1));
  const pm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {k: {value: 0}, sc: {value: scale}, dim: {value: 1}, burst: {value: 0}},
    vertexShader: `attribute float rnd;varying float a;uniform float k,sc,burst;void main(){float d=length(position.xy-vec2(960.,-930.))/3600.;float on=smoothstep(0.,.12,k*1.25-d-rnd*.12);vec3 p=position;p.z+=(1.-on)*520.*(rnd+.3)+burst*burst*(rnd*5200.+500.);p.xy*=1.+burst*.5;
      vec4 v=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp((8.+rnd*7.)*2015./-v.z,1.6,60.)*sc;a=on*(.1+rnd*rnd*.6)*smoothstep(20.,260.,-v.z);}`,
    fragmentShader: 'varying float a;uniform float dim;void main(){float d=length(gl_PointCoord-.5)*2.;float c=smoothstep(1.,.2,d);gl_FragColor=vec4(vec3(1.,.93,.8)*c*a*dim,1.);}'});
  const pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = -5; map.add(pts);
  const pil = new THREE.InstancedMesh(new THREE.BoxGeometry(12, 12, 1).translate(0, 0, .5), new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying float h;varying vec3 n;void main(){h=position.z;n=normal;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',
    fragmentShader: 'varying float h;varying vec3 n;void main(){float a=.05+.85*pow(h,2.2)+smoothstep(.985,1.,h)*.9;gl_FragColor=vec4(vec3(1.,.76,.42)*a*(abs(n.y)>.5?1.:.55),1.);}'}), 150); pil.frustumCulled = false; map.add(pil);
  const pick = [...Array(150)].map((_, i) => i % 3 ? 9500 + i * 89 : i * 61), dummy = new THREE.Object3D();
  const count = {}, digits = '0123456789,'; // rolling counter built from cached glyph meshes
  const cg = new THREE.Group(); S.s.add(cg); const glyph = {}; for (const c of digits) { glyph[c] = w(c, {cap: 300}); S.s.remove(glyph[c]); }
  const num = [...Array(6)].map(() => { const o = new THREE.Mesh(glyph['0'].letters[0].geometry, S.mat(C.white)); o.scale.setScalar(glyph['0'].k); cg.add(o); return o; });
  const clin = w('clinics in Australia', {cap: 42, track: -.01, depth: .08, color: C.gold});
  const ineed = w('I only', {cap: 122}), need = w('need', {cap: 122}), hund = w('150', {cap: 235, color: C.gold});
  // ---- shot 6: the title
  const T = {con: w('Contact', {w: 620}), neg: w('Negotiate', {cap: 112, color: C.gold})};

  const show = (g, on) => { g.visible = on; return on; };
  /** letters swing up out of the floor one after another, leave by falling back in depth */
  const pop = (g, t, a, b, {x, y, z = -260, st = .028, dz = -500, ry = 0, out = .28, from = 1} = {}) => {
    if (!show(g, t > a - .03 && t < b + out + .3)) return; g.position.set(x, y, z); g.rotation.set(0, ry, 0);
    g.letters.forEach((l, i) => { const k = seg(t, a + i * st, a + i * st + .42, E.back), o = seg(t, b + i * st * .5, b + i * st * .5 + out, E.in);
      l.position.copy(l.home); l.position.y += (1 - k) * -95 * from; l.position.z += (1 - k) * 60 + o * dz / g.k; l.rotation.x = (1 - k) * -1.5 * from + o * .5; const s = clamp(seg(t, a + i * st, a + i * st + .12) * (1 - o)); l.scale.setScalar(Math.max(.001, s)); });
  };
  // camera: [x,y,z] and look-at, one unbroken path
  const camP = track([[0, [-190, -40, D0 * .66]], [.5, [-60, -10, D0 * .82], E.out], [2.3, [70, 0, D0 * .88], E.lin], [2.75, [250, 10, D0 * .8], E.inOut], [5.0, [90, 20, D0 * .87], E.soft], [7.4, [-210, 90, D0 * .9], E.soft], [9.0, [130, 60, D0 * .82], E.inOut],
    [9.75, [250, -30, D0 * .84], E.inOut], [11.35, [330, -20, D0 * .8], E.lin], [12.05, [560, 60, 150], E.in], [12.6, [420, 90, -800], E.lin], [14.4, [90, 40, -1150], E.out], [16.0, [-40, 20, -1330], E.soft], [16.95, [600, 120, 240], E.in], [17.6, [70, 20, D0 * .84], E.out], [19.9, [-60, 0, D0 * .9], E.lin], [20.7, [60, 0, D0 * .86], E.inOut], [22.6, [90, 0, D0 * .9], E.lin], [24.3, [0, 0, D0], E.inOut], [25, [0, 0, D0]]]);
  const camT = track([[0, [-60, 20, -100]], [.5, [0, 10, -100], E.out], [2.3, [20, 5, -100], E.lin], [2.75, [30, 5, -60], E.inOut], [7.4, [30, 0, 0], E.soft], [9.0, [30, 0, -40], E.inOut],
    [9.75, [190, 0, -200], E.inOut], [11.35, [230, 5, -300], E.lin], [12.05, [560, 60, -900], E.in], [12.6, [200, 0, -3400], E.lin], [14.4, [0, 10, -4000], E.out], [16.0, [0, 10, -4000], E.soft], [16.95, [420, 60, -1500], E.in], [17.6, [40, 10, -100], E.out], [19.9, [0, 0, -100], E.lin], [20.7, [20, 5, -100], E.inOut], [22.6, [20, 0, -100], E.lin], [24.3, [0, 0, 0], E.inOut], [25, [0, 0, 0]]]);
  const roll = track([[0, -.05], [.5, 0, E.out], [2.3, .008], [2.75, -.02, E.inOut], [7.4, .035, E.soft], [9.0, -.03, E.inOut], [9.75, .012, E.inOut], [11.3, 0], [12.1, -.32, E.in], [13.2, .02, E.out], [16.0, 0], [16.95, .26, E.in], [17.6, 0, E.out], [25, 0]]);
  const dark = track([[0, 1], [22.9, 1], [24.2, 0, E.inOut]]), lod = track([[0, 5], [.5, 3.6, E.out], [9.2, 3.6], [22.9, 3.4], [24.2, 0, E.inOut]]);
  const plateOp = track([[0, 1], [11.75, 1], [12.0, 0], [19.95, 0], [20.75, 1, E.soft]]), rim = track([[0, .75], [9.3, .75], [9.7, 1.15, E.out], [12, 1.1], [17, 1.2], [20, 1.1], [22.9, .6], [24.1, 0]]);

  const spin = track([[4.9, 2.2], [5.75, -.38, E.out], [7.0, -2.1, E.soft], [8.4, -3.3, E.lin], [9.5, -8.6, E.in]]);
  const lamp = track([[0, .3], [.5, .2, E.out], [9.6, .17], [10.0, .4, E.out], [12, .3], [20, .2], [23, .16], [24.2, 0]]); // the one light source: swells on the big number
  let cur = null;
  async function prep(t) { // load the cutout for this output time (once per frame, shared by all blur samples)
    const e = EDL.find(e => t >= e[2] && t < e[3] + 1e-6) || (t < 13 ? EDL[4] : t > 24 ? EDL[6] : null); if (!e) { cur = null; return; }
    const f = Math.round((e[1] + (t - e[2]) - IN[e[0]]) * FPS) + 12; 
    for (let g = Math.max(0, f), miss = 0; ; g = window.draft ? g >> 1 : g - 1) { try { cur = await frameTex(`${base}/${e[0]}/fg_${String(g).padStart(4, '0')}.webp`); break; } catch (x) { if (window.draft ? !g : ++miss > 3) { cur = null; if (window.draft) break; throw x; } /* clip ran out at its out-point: hold the last frame */ } }
  }
  function draw(t) {
    S.look(camP(t), camT(t), roll(t));
    S.sweep.value = mix(-1500, 1500, (t * .42) % 1); S.s.fog.near = t > 11.7 && t < 16.9 ? 3000 : 1750; S.s.fog.far = t > 11.7 && t < 20.6 ? 9000 : 3300; plate.material.uniforms.dark.value = dark(t); plate.material.uniforms.lod.value = lod(t); plate.material.uniforms.op.value = plateOp(t);
    plate.material.uniforms.glow.value.set(.63 + .05 * Math.sin(t * .35), .44, lamp(t), 0); dust.material.uniforms.t.value = t; dust.material.uniforms.op.value = 1 - seg(t, 23.2, 24.2);
    josh.visible = !!cur && (t < 12.06 || t > 16.93); if (cur) josh.u.map.value = cur; josh.u.rim.value = rim(t); josh.sh.value = .6 * (1 - seg(t, 23.4, 24.3));
    // 1
    pop(A.no, t, -.25, .7, {out: .16, x: -545, y: 40, z: -300, ry: .14}); pop(A.one, t, -.16, .7, {out: .16, x: 520, y: -30, z: -300, ry: -.14});
    pop(A.pays, t, .8, 1.24, {x: 590, y: -20, z: -240, ry: -.12, out: .2});
    pop(A.your, t, 1.28, 2.14, {x: -560, y: 60, z: -260, ry: .12}); pop(A.price, t, 1.42, 2.14, {x: 585, y: -110, z: -200, ry: -.14});
    // 2
    pop(B.might, t, 2.52, 4.95, {x: -585, y: 110, z: -260, ry: .16}); pop(B.buy, t, 2.78, 4.95, {x: 565, y: -60, z: -220, ry: -.16});
    const on = seg(t, 5.0, 5.9, E.out), off = seg(t, 9.0, 9.5, E.in);
    if (show(r1, t > 4.98 && t < 9.52)) { r1.position.set(30, mix(-620, -128, on) + off * 760, 10); r1.rotation.set(.3, 0, -.1); r1.scale.setScalar(mix(2.4, 1, on) * (1 + off * 1.6)); r1.letters.forEach((h, i) => { h.children[0].rotation.x = (1 - seg(t, 5 + i * .02, 5.6 + i * .02, E.back)) * 2.4; }); r1.rotateY(spin(t)); }
    const on2 = seg(t, 7.42, 8.1, E.out); if (show(r2, t > 7.4 && t < 9.52)) { r2.position.set(30, mix(-900, -292, on2) - off * 500, 10); r2.rotation.set(.26, 0, .06); r2.scale.setScalar(mix(2, 1, on2) * (1 + off * 1.6)); r2.rotateY(.4 + (t - 7.4) * .8 + seg(t, 8.6, 9.5, E.in) * 2); }
    // 3
    pop(ten, t, 9.98, 99, {x: 700, y: 60, z: -520, ry: -.1, st: .05}); ten.visible = t > 9.95 && t < 12.6;
    pop(sub, t, 10.72, 99, {x: 690, y: -60, z: -470, ry: -.1, st: .018}); sub.visible = t > 10.7 && t < 12.3;
    bars.forEach((b, i) => { const k = seg(t, 10.62 + i * .055, 11.0 + i * .055, E.back); if (show(b, k > .001 && t < 12.35)) { b.position.set(330 + i * 73, -430, -470 + i * 14); b.scale.set(.8, Math.max(1, k * 235), .8); } });
    // 4
    const inMap = t > 11.7 && t < 21.4; map.visible = inMap;
    if (inMap) {
      const up = seg(t, 15.9, 17.6, E.inOut); map.position.set(mix(0, -40, up), mix(-262, -560, up), mix(-4200, -2500, up)); map.scale.setScalar(mix(.5, 1.05, up)); map.rotation.set(mix(-.72, -1.2, up), 0, mix(-.12, .04, seg(t, 12, 20)));
      pm.uniforms.k.value = seg(t, 12.1, 14.3, E.out); pm.uniforms.burst.value = seg(t, 20.0, 21.3, E.in); pm.uniforms.dim.value = mix(1, .8, seg(t, 16.6, 17.4)) * (1 - seg(t, 20.9, 21.4));
      pick.forEach((p, i) => { const k = seg(t, 17.35 + (i % 30) * .018 + Math.floor(i / 30) * .05, 17.95 + (i % 30) * .018 + Math.floor(i / 30) * .05, E.back) * (1 - seg(t, 19.9, 20.4, E.in)); dummy.position.set(pos[p * 3], pos[p * 3 + 1], 0); dummy.scale.set(k > .01 ? 1 : .001, k > .01 ? 1 : .001, Math.max(.01, k * (260 + rnd[p] ** 2 * 900))); dummy.updateMatrix(); pil.setMatrixAt(i, dummy.matrix); }); pil.instanceMatrix.needsUpdate = true; pil.visible = t > 17.3 && t < 20.5;
    }
    const cin = seg(t, 12.75, 13.3, E.back), cout = seg(t, 15.95, 16.6, E.in); cg.visible = t > 12.75 && t < 16.7;
    if (cg.visible) { const v = Math.round(23000 * seg(t, 12.8, 14.75, E.out)), s = v.toLocaleString('en-US'); let x = 0; const kk = glyph['0'].k, adv = c => c === ',' ? 105 : 268; const tw = [...'23,000'].reduce((a, c) => a + adv(c), 0);
      num.forEach((o, i) => { const c = s[i - (6 - s.length)]; if (show(o, c !== undefined)) { o.geometry = glyph[c].letters[0].geometry; } const slot = '23,000'[i]; o.position.set(x + adv(slot) / 2 - tw / 2, 0, 0); x += adv(slot); });
      cg.position.set(20 - cout * 900, 200 + (1 - cin) * -160, -2750 + cout * 900); cg.rotation.set(-.05, .1 - seg(t, 13, 16) * .2 - cout * .8, 0); cg.scale.setScalar(Math.max(.001, cin * .46)); }
    pop(clin, t, 14.9, 15.95, {x: 20, y: 86, z: -2720, ry: 0, st: .012, dz: 1200, out: .5});
    // 5
    pop(ineed, t, 17.02, 19.75, {x: -545, y: 190, z: -240, ry: .14}); pop(need, t, 17.2, 19.75, {x: -545, y: 20, z: -240, ry: .14}); pop(hund, t, 18.4, 19.75, {x: 560, y: 60, z: -220, ry: -.14, st: .05});
    // 6
    pop(T.con, t, 21.8, 23.55, {x: -575, y: 60, z: -230, ry: .14}); pop(T.neg, t, 23.0 - .02, 23.95, {x: 20, y: -352, z: 240, ry: 0, dz: 0, out: .35});
  }
  // extra on-screen speed (px/frame) the camera probe can't see, so blur samples go where the motion is
  const extra = t => (t > 4.9 && t < 9.6 ? Math.abs(spin(t + .02) - spin(t - .02)) * 470 : 0) + (t > 20 && t < 21.4 ? 60 : 0);
  return {S, prep, draw, extra};
}
