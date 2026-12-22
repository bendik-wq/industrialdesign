// THE FILM CUT of the sellers cold open. Principles from the great films, one per beat (see .claude/skills/film-craft).
// One lead character: the seller's price tag. Refused, reopened, cut into ten strips, paid year by year, and back at the end with a tick.
// 1 face, tight, dark room (Godfather) > axial cut back on his blink (Kurosawa, Murch) > lens opens the room as the deal opens (Lumet, Vertigo)
// > ten strips go green (show, don't tell) > one clinic, pull back to 23,000 (2001) > only 150 keep colour (Schindler's List) > first image returns, answered (The Searchers).
// Rules: Josh in natural colour always, no outline, no flashes, one text at a time, camera tied to his head, stillness after every big number.
import {THREE, Stage, track, seg, E, D0, FPS, W, H, clamp, mix, frameTex, head} from './engine.js';
export const EDL = [['a', 1412.92, 0, 1.27], ['a', 1415.34, 1.27, 2.42], ['b', 1439.95, 2.42, 7.46], ['b2', 1446.66, 7.46, 9.2],
  ['c', 1543.05, 9.2, 12.35], ['d2', 1653.36, 16.55, 20.0], ['e', 5.46, 20.0, 24.64]];
const IN = {a: 1412.90, b: 1439.92, b2: 1445.0, c: 1543.22, d2: 1653.48, e: 5.46}, CUT = 1.27;
export const DUR = 24.64;
const AU = [[113.7,-22.5],[114.2,-26.3],[113.4,-26],[114.6,-28.8],[115.7,-31.9],[115,-34.3],[117.9,-35.1],[120,-33.9],[123.6,-33.9],[126.1,-32.3],[129,-31.7],[131.2,-31.5],[134.2,-33],[135.6,-34.9],[137.8,-32.6],[137.5,-34.2],[138.1,-34.2],[138.5,-35.6],[139.6,-36],[139.8,-37.3],[140.6,-38],[143.5,-38.8],[144.9,-37.9],[146.3,-39.1],[147.6,-37.9],[150,-37.5],[150.2,-36],[151.3,-33.8],[152.5,-32.3],[153.1,-30.5],[153.6,-28.6],[153.1,-27],[153.2,-25.2],[151.5,-24],[150.8,-23.3],[149.2,-21.2],[148.2,-20],[146.3,-18.9],[146,-17.3],[145.4,-15.5],[144.5,-14.2],[143.5,-12.8],[142.6,-10.8],[141.7,-12.8],[141.6,-15],[140.8,-17.4],[139.3,-17.4],[137,-15.9],[135.5,-14.8],[136.7,-12.3],[135,-12.1],[132.6,-11.4],[130.8,-12.4],[129.6,-14.9],[128.2,-14.8],[126.8,-14],[125.2,-15],[123.6,-17.2],[122.2,-18.1],[120,-19.9],[117.5,-20.7],[115.5,-21.5]];
const TAS = [[144.7,-40.7],[148.2,-40.9],[148.2,-42.2],[147,-43.6],[145.5,-42.9]];
const CITY = [[144.96,-37.75,1,30],[151.1,-33.85,.8,32],[152.95,-27.5,.8,18],[115.9,-32,.6,12],[138.65,-34.9,.5,8],[149.1,-35.3,.4,3],[147.3,-42.8,.3,2],[146.8,-19.3,.4,2],[145.75,-16.95,.3,1.5],[130.9,-12.5,.3,1],[143.9,-37.2,1.2,4],[151.6,-32.8,.6,4],[153.3,-28.4,.5,3]];
const inside = (p, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > p[1]) !== (P[j][1] > p[1]) && p[0] < (P[j][0] - P[i][0]) * (p[1] - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };

export async function build(base, scale) {
  const S = new Stage(scale); S.s.background = new THREE.Color(0x0b0c0f);
  const pt = await new THREE.TextureLoader().loadAsync(base + '/plate.jpg'); pt.generateMipmaps = true; pt.minFilter = THREE.LinearMipmapLinearFilter;
  const plate = S.plate(pt), josh = S.subject(); josh.u.rimC.value.setRGB(.9, .95, 1);
  const meta = await (await fetch(base + '/ink/ink.json')).json(), faces = {}; for (const c of ['a', 'b', 'b2', 'c', 'd2', 'e']) faces[c] = await (await fetch(`${base}/${c}/face.json`)).json();
  const put = async (name, x, y, z, k = 1, ry = 0, rz = .03) => { const g = await S.ink(base, name, meta[name], {scale: k, z}); g.position.set(x, y, z); g.rotation.set(0, ry, rz); return g; };
  const I = {tag: await put('price', 590, 60, -240, 1.16, -.12, -.05), cross: await put('cross', 590, 72, -225, 1.16, -.12, -.05), deal: await put('deal', 640, 150, -330, 1.18, -.1, .03),
    clinics: await put('clinics2', 62, 158, -2720, .86, 0, .02), only: await put('only150', 800, 225, -240, 1.2, -.1, .02), contact: await put('contact2', -570, 95, -240, 1.08, .12), negotiate: await put('negotiate2', -560, 95, -240, .92, .12), tag2: await put('price', 590, 60, -240, 1.16, -.12, -.05), tick: await put('tick', 790, -10, -225, .95, -.12, -.05)};
  // ---- time, as a line that goes round him: the ten strips hang on it. a = 0 is straight in front of his chest
  const RX = 520, RZ = 455, RY = -150, ringAt = a => [18 + Math.sin(a) * RX, RY - Math.cos(a) * 58 + Math.sin(a) * 14, Math.cos(a) * RZ], ring = []; for (let i = 0; i <= 120; i++) ring.push(ringAt(-Math.PI * .62 + i / 120 * Math.PI * 1.97));
  const strips = []; for (let i = 0; i < 10; i++) { const w = await S.ink(base, 'strip', meta.strip, {scale: 1, z: 1}), g = await S.ink(base, 'stripg', meta.stripg, {scale: 1, z: 1}); strips.push({w, g, a: Math.asin(-.94 + i * 1.88 / 9)}); }
  // ---- the map
  const map = new THREE.Group(); S.s.add(map); const N = 23000, pos = new Float32Array(N * 3), rnd = new Float32Array(N); let n = 0, seed = 7;
  const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, G = () => Math.sqrt(-2 * Math.log(R())) * Math.cos(6.283 * R()), K = 88, XY = (lo, la) => [(lo - 134) * K * .92, (la + 27) * K];
  const dot = (lo, la) => { const [x, y] = XY(lo, la); pos[n * 3] = x; pos[n * 3 + 1] = y; pos[n * 3 + 2] = 0; rnd[n++] = R(); };
  while (n < 9500) { const p = [113 + R() * 41, -44 + R() * 34]; if (inside(p, AU) || inside(p, TAS)) dot(...p); }
  const tot = CITY.reduce((a, c) => a + c[3], 0);
  while (n < N) { let q = R() * tot, c; for (c of CITY) { q -= c[3]; if (q < 0) break; } const s = Math.abs(G()) * c[2] * 2.3, a = R() * 6.283, p = [c[0] + Math.cos(a) * s, c[1] + Math.sin(a) * s * .8]; if (inside(p, AU) || inside(p, TAS)) dot(...p); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('rnd', new THREE.BufferAttribute(rnd, 1));
  const DOT = (col, lo, hi, attr) => new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {k: {value: 0}, sc: {value: scale}, op: {value: 1}},
    vertexShader: `attribute float rnd;varying float a;uniform float k,sc;void main(){float on=${attr};vec4 v=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;float z=(${lo}+rnd*${hi})*2015./-v.z*sc;gl_PointSize=clamp(z*mix(1.7,1.,on),1.4,30.*sc);a=on*smoothstep(20.,260.,-v.z)*min(1.,z/1.4);}`,
    fragmentShader: `varying float a;uniform float op;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(${col},smoothstep(1.,.6,d)*a*op);}`});
  const pm = DOT('vec3(.98)', '5.', '4.', '(.35+.65*rnd)*smoothstep(0.,.02,k)'), pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 1; map.add(pts);
  // exactly 150 of the 23,000: spread out so each one can be seen
  const P0 = XY(143.9, -37.2), pick = []; { let q = 5; const Q = () => (q = (q * 16807) % 2147483647) / 2147483647; for (let need = 150, d = 215, tries = 0; pick.length < need; tries++) { if (tries > 9000) { d *= .9; tries = 0; } const i = Math.floor(Q() * N) * 3, x = pos[i], y = pos[i + 1]; if (pick.every(p => Math.hypot(p[0] - x, p[1] - y) > d)) pick.push([x, y]); } pick.sort((a, b) => Math.hypot(a[0] - P0[0], a[1] - P0[1]) - Math.hypot(b[0] - P0[0], b[1] - P0[1])); }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(pick.flatMap(p => [...p, 8]), 3)); gg.setAttribute('rnd', new THREE.Float32BufferAttribute(pick.map((_, i) => i / 150), 1));
  const gm = DOT('vec3(.275,.886,.502)', '40.', '0.', 'smoothstep(rnd*.93,rnd*.93+.07,k)'), gpts = new THREE.Points(gg, gm); gpts.frustumCulled = false; gpts.renderOrder = 2; map.add(gpts);
  const tas = S.line3([...TAS, TAS[0]].map(p => [...XY(...p), 6]), {w: 13, n: 160}); S.s.remove(tas); map.add(tas);
  const one = await S.ink(base, 'clinic', meta.clinic, {scale: 1, z: 0});
  // ---- the line. tag > ring of years > coastline > phone > the same tag again
  const on = (g, m, pts) => { g.updateMatrixWorld(true); return pts.map(([x, y]) => new THREE.Vector3(x - m.w / 2, m.h / 2 - y, 0).applyMatrix4(g.matrixWorld).toArray()); };
  const smooth = P => new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p))).getSpacedPoints(400).map(p => p.toArray()), au = smooth([...AU, AU[0]].map(p => [...XY(...p), 6])), vv = new THREE.Vector3();
  const TAG = (x, y, w, h) => [[x + 48, y], [x + w, y], [x + w, y + h], [x + 48, y + h], [x, y + h / 2], [x + 48, y]], tagPts = on(I.tag, meta.price, TAG(20, 70, 490, 175));
  const line = S.thread([tagPts, smooth(ring), () => au.map(p => vv.set(...p).applyMatrix4(map.matrixWorld).toArray()), on(I.contact, meta.contact2, [[56, 206], [56, 50], [144, 50], [144, 206], [56, 206]]), tagPts], {swirl: 34, bow: [[40, -70, -560], [0, 0, 0], [-60, 60, 0], [0, 190, -900]]});
  const thr = track([[0, 0], [5.75, 0], [7.0, 1, E.lin], [12, 1], [12.01, 2], [19.9, 2], [21.25, 3, E.lin], [22.35, 3], [23.3, 4, E.lin], [25, 4]]);
  const digits = {}; for (const c of '0123456789,') digits[c] = 'd' + (c === ',' ? 'c' : c); const slots = []; { let x = 0; const ws = [...'23,000'].map(c => c === ',' ? 58 : 108), tw = ws.reduce((a, b) => a + b); for (const [i, c] of [...'23,000'].entries()) { const L = {}; for (const d of c === ',' ? [','] : '0123456789') { const m = meta[digits[d]]; L[d] = await S.ink(base, digits[d], m, {scale: 1, z: -2750}); L[d].position.set(40 + x - tw / 2 + m.w / 2, 285, -2750); } slots.push(L); x += ws[i]; } }


  const wr = (g, t, a, b, c = 99, d = 99.3) => g.set(seg(t, a, b, x => 1 - (1 - x) ** 1.35), seg(t, c, d, E.soft), t);
  // camera: tight and still, one straight cut back, then it only moves when the thought moves
  const camP = track([[0, [-46, 118, D0 * .5]], [CUT, [-40, 108, D0 * .535], E.lin], [CUT + .001, [70, 14, D0 * .86]], [2.42, [84, 12, D0 * .875], E.lin], [4.6, [70, 10, D0 * .885], E.soft], [6.9, [-40, 34, D0 * .94], E.soft], [9.0, [40, 20, D0 * .92], E.soft],
    [9.9, [190, 0, D0 * .9], E.inOut3], [11.7, [205, 0, D0 * .885], E.lin], [12.32, [520, 60, 120], E.in], [12.9, [300, 60, -900], E.out], [14.9, [60, 40, -1150], E.soft], [16.0, [-40, 20, -1180], E.lin], [16.95, [600, 120, 240], E.in], [17.6, [330, 20, D0 * .9], E.out], [19.9, [330, 10, D0 * .93], E.lin], [20.9, [50, 0, D0 * .9], E.soft], [22.6, [60, 0, D0 * .92], E.lin], [24.3, [0, 0, D0], E.soft], [25, [0, 0, D0]]]);
  const camT = track([[0, [-50, 128, 0]], [CUT, [-44, 118, 0], E.lin], [CUT + .001, [58, 10, -80]], [2.42, [66, 8, -80], E.lin], [4.6, [40, 5, -60], E.soft], [6.9, [6, 0, 0], E.soft], [9.0, [30, 0, -40], E.soft], [9.9, [165, 0, -200], E.inOut3], [11.7, [180, 0, -220], E.lin], [12.32, [500, 60, -900], E.in], [12.9, [150, 0, -3600], E.out], [14.9, [0, 10, -4000], E.soft], [16.0, [0, 10, -4000]], [16.95, [420, 60, -1500], E.in], [17.6, [305, 10, -100], E.out], [19.9, [300, 5, -100], E.lin], [20.9, [20, 5, -100], E.soft], [22.6, [20, 0, -100], E.lin], [24.3, [0, 0, 0], E.soft], [25, [0, 0, 0]]]);
  const roll = track([[0, 0], [11.7, 0], [12.32, -.16, E.in], [13.1, 0, E.out], [16.0, 0], [16.95, .16, E.in], [17.6, 0, E.out], [25, 0]]);
  const fov = track([[0, 21], [CUT, 21], [CUT + .001, 24], [4.7, 24], [6.9, 41, E.soft], [9.0, 38, E.soft], [9.9, 30, E.soft], [25, 30]]); // long lens while the answer is no; the room opens when the deal does
  const dark = track([[0, 1], [22.9, 1], [24.2, 0, E.inOut]]), light = track([[0, .3], [CUT, .34], [CUT + .001, .5], [4.7, .55], [7.0, 1, E.soft], [11.75, 1], [12.0, 0], [19.95, 0], [21.2, 1, E.soft], [25, 1]]), lod = track([[0, 4], [4.7, 3.4], [7, 2.7, E.soft], [22.9, 3], [24.2, 0, E.inOut]]), rim = track([[0, .22], [22.9, .22], [24.1, 0]]);
  let cur = null, hi = null, off = [0, 0];
  async function prep(t) {
    const e = EDL.find(e => t >= e[2] && t < e[3] + 1e-6) || (t > 24 ? EDL[6] : null); cur = hi = null; off = [0, 0]; if (!e) return;
    const f0 = Math.max(0, Math.round((e[1] + (t - e[2]) - IN[e[0]]) * FPS) + 12); off = head(faces[e[0]], f0);
    for (let f = f0, miss = 0; miss < 4; f--, miss++) try { const q = String(f).padStart(4, '0'); cur = await frameTex(`${base}/${e[0]}/fg_${q}.webp`); if (scale > 1 || t < CUT) hi = await frameTex(`${base}/${e[0]}/hi_${q}.jpg`); return; } catch (x) { if (miss === 3) throw x; }
  }
  const v = new THREE.Vector3(), Q = new THREE.Vector3(), tg = new THREE.Vector3(), qa = new THREE.Quaternion(), M0 = [];
  { I.tag.updateMatrixWorld(true); for (let i = 0; i < 10; i++) M0.push(new THREE.Vector3(70 + 44 * i + 22 - meta.price.w / 2, meta.price.h / 2 - 157.5, 6).applyMatrix4(I.tag.matrixWorld)); }
  function draw(t) {
    const T = S.ft ?? t, fl = .3 * (1 - seg(t, 23.4, 24.3)) * (t > 11.7 && t < 17.6 ? 0 : 1), fx = off[0] * fl, fy = off[1] * fl, cp = S.lens(fov(t), camP(t)), ct = camT(t), [hx, hy] = S.shake(t, [], .7 * (1 - seg(t, 23.4, 24.3)));
    S.look([cp[0] + fx + hx, cp[1] + fy + hy, cp[2]], [ct[0] + fx + hx * .4, ct[1] + fy + hy * .4, ct[2]], roll(t)); S.cam.updateMatrixWorld();
    const pu = plate.material.uniforms; pu.dark.value = dark(t); pu.lod.value = lod(t); pu.op.value = light(t); pu.glow.value.set(.5, .5, 0, 0);
    josh.visible = !!cur && (t < 12.3 || t > 16.93); if (cur) josh.u.map.value = cur; josh.u.useHi.value = hi ? 1 : 0; if (hi) josh.u.hi.value = hi; josh.u.rim.value = rim(t); josh.sh.value = .42 * (1 - seg(t, 23.4, 24.3));
    // 1. refused
    wr(I.tag, t, 1.42, 2.0, 4.95, 5.35); I.tag.u.bl.value = 0; wr(I.cross, t, 2.0, 2.4, 3.2, 3.6);
    // 2. the structure: cuts appear in the tag, it comes apart, the strips take their place in time
    for (const [i, s] of strips.entries()) {
      const out = seg(t, 6.0 + i * .085, 7.15 + i * .085, E.inOut3), born = seg(t, 5.3 + i * .045, 5.62 + i * .045), end = seg(t, 11.72, 12.1), P = ringAt(s.a), go = seg(T, 9.62 + i * .165, 9.84 + i * .165, E.out);
      Q.set(...P); Q.y -= 50 - Math.sin(t * 1.3 + i) * 1.5; v.lerpVectors(M0[i], Q, out); v.z += Math.sin(out * Math.PI) * -330 * (1 - i / 14); v.y += Math.sin(out * Math.PI) * -70; const k = mix(1.02 * 1.16, .58, out), pop = 1 + .22 * Math.sin(Math.min(1, go) * Math.PI);
      for (const [g, vis] of [[s.w, go < .5], [s.g, go >= .5]]) { g.set(vis ? born : 0, 0, t); g.position.copy(v); g.scale.setScalar(k * pop * (1 - end * .0)); g.rotation.set(0, mix(-.12, s.a * .55, out), mix(-.05, Math.sin(t * 1.7 + i * .8) * .045, out)); g.renderOrder = v.z > 0 ? 7 : 2; g.u.op.value = i === 9 && g === s.g ? 1 : 1 - end; }
    }
    // 3. the deal, then stillness
    wr(I.deal, t, 9.75, 11.05, 11.75, 12.05);
    // 4. one clinic ... all of them
    map.visible = t > 11.74 && t < 21.4;
    if (map.visible) {
      const z = seg(t, 12.62, 14.75, E.inOut3), sM = Math.exp(mix(Math.log(26), Math.log(.405), z)), up = seg(t, 15.9, 17.6, E.inOut); map.rotation.set(mix(-.72 * z, -1.12, up), 0, mix(-.12 * z, .04, seg(t, 16, 20))); map.scale.setScalar(mix(sM, .8, up));
      tg.set(P0[0], P0[1], 0).multiplyScalar(.405).applyEuler(map.rotation).add(v.set(0, -330, -4200)); const w = seg(t, 12.62, 14.75, x => 1 - (1 - E.inOut3(x)) ** 2.4); Q.set(...camT(Math.max(t, 12.9))); Q.lerp(tg, w); // the clinic we start on slides to its real place on the map
      v.set(P0[0], P0[1], 0).multiplyScalar(map.scale.x).applyEuler(map.rotation); map.position.copy(Q).sub(v); if (up > 0) { v.set(660 * up, mix(-330, -430, up), mix(-4200, -2500, up)); map.position.lerp(v, seg(t, 15.9, 16.0)); } map.updateMatrixWorld();
      pm.uniforms.k.value = t > 12.3 ? 1 : 0;  pm.uniforms.op.value = seg(t, 12.35, 13.0) * mix(1, .16, seg(t, 16.9, 17.6)) * (1 - seg(t, 20.0, 20.8)); gm.uniforms.k.value = seg(t, 17.05, 19.0, E.lin); gm.uniforms.op.value = 1 - seg(t, 20.2, 21.1);
      tas.set(seg(t, 14.0, 14.4), seg(t, 19.6, 19.9), t); v.set(P0[0], P0[1], 0).applyMatrix4(map.matrixWorld); one.position.copy(v); one.quaternion.copy(S.cam.quaternion); one.scale.setScalar(clamp(sM * .155, 0, 4.2)); wr(one, t, 12.32, 12.72); one.u.op.value = seg(sM, .8, 5, E.lin); one.visible &&= one.u.op.value > .01;
      // match cut: the last yearly payment flies ahead of the camera and becomes the door of the first clinic
      if (t < 14) { const d = strips[9].g, m = seg(t, 11.74, 12.5, E.out), k = one.scale.x; Q.set(-4 * k, -29.5 * k, 3).applyQuaternion(S.cam.quaternion).add(one.position); d.set(1, 0, t); d.position.lerp(Q, m); d.quaternion.slerp(S.cam.quaternion, m); d.scale.set(mix(.58, 23 * k / 46, m), mix(.58, 39 * k / 174, m), 1); d.renderOrder = 6; d.u.op.value = one.scale.x > 0 ? seg(sM, .8, 5, E.lin) : 1; d.visible = d.u.op.value > .01; } else strips[9].g.visible = false;
    } else one.visible = false;
    const k = thr(t), coast = t > 12.005 && t < 19.9; line.setThread(t, k, coast ? seg(t, 13.8, 14.85, E.soft) : seg(t, 1.36, 1.85, E.soft), t <= 12.005 ? seg(t, 11.6, 11.98, E.soft) : seg(t, 23.85, 24.32, E.soft));
    const val = 23000 * seg(T, 12.98, 14.7, E.out), str = t > 14.65 ? '23,000' : (Math.floor(val / 1000) + ',' + String(Math.floor(val % 1000)).padStart(3, '0')).padStart(6, ' ');
    slots.forEach((L, i) => { for (const d in L) L[d].set(d === str[i] && t > 12.98 ? 1 : 0, seg(t, 15.85 + i * .05, 16.1 + i * .05), Math.floor(T * 12) / 8); });
    wr(I.clinics, t, 14.35, 15.35, 15.8, 16.2);
    // 5. only 150
    wr(I.only, t, 18.05, 18.75, 19.75, 20.1);
    // 6. how: contact, then negotiate. The refused tag comes back and gets its tick
    wr(I.contact, t, 21.35, 22.2, 22.45, 22.8); wr(I.negotiate, t, 22.75, 23.5, 24.0, 24.35); wr(I.tag2, t, 23.0, 23.45, 23.95, 24.32); wr(I.tick, t, 23.42, 23.72, 24.0, 24.3);
  }
  return {S, prep, draw, extra: t => (thr(t) % 1 ? 90 : 0) + (t > 6 && t < 8.1 ? 40 : 0) + (t > 12.6 && t < 14.5 ? 80 : 0) + (t > 11.7 && t < 12.5 ? 60 : 0)};
}
