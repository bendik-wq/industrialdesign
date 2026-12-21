// v2, "The Thread": one marker line runs through the whole film (price tag > wraps Josh > $10M tag > coastline > phone > underline) and he turns
// into a drawing and back at the big moments.
// "Doodle" cold open for "How to contact and negotiate with sellers", in the thumbnail style: crisp marker lettering and drawings that
// draw themselves in real 3D space around Josh. White ink; red = no, green = yes, blue = emphasis. No gold, no extruded type.
import {THREE, Stage, track, seg, E, D0, FPS, W, H, clamp, mix, frameTex} from './engine.js';
// [clip, in-point (source s), output start, output end]
export const EDL = [['a', 1412.92, 0, 1.35], ['a', 1415.42, 1.35, 2.42], ['b', 1439.95, 2.42, 7.46], ['b2', 1446.66, 7.46, 9.2],
  ['c', 1543.05, 9.2, 12.35], ['d2', 1653.36, 16.55, 20.0], ['e', 5.46, 20.0, 24.64]];
const IN = {a: 1412.90, b: 1439.92, b2: 1445.0, c: 1543.22, d2: 1653.48, e: 5.46};
export const DUR = 24.64;
const AU = [[113.7,-22.5],[114.2,-26.3],[113.4,-26],[114.6,-28.8],[115.7,-31.9],[115,-34.3],[117.9,-35.1],[120,-33.9],[123.6,-33.9],[126.1,-32.3],[129,-31.7],[131.2,-31.5],[134.2,-33],[135.6,-34.9],[137.8,-32.6],[137.5,-34.2],[138.1,-34.2],[138.5,-35.6],[139.6,-36],[139.8,-37.3],[140.6,-38],[143.5,-38.8],[144.9,-37.9],[146.3,-39.1],[147.6,-37.9],[150,-37.5],[150.2,-36],[151.3,-33.8],[152.5,-32.3],[153.1,-30.5],[153.6,-28.6],[153.1,-27],[153.2,-25.2],[151.5,-24],[150.8,-23.3],[149.2,-21.2],[148.2,-20],[146.3,-18.9],[146,-17.3],[145.4,-15.5],[144.5,-14.2],[143.5,-12.8],[142.6,-10.8],[141.7,-12.8],[141.6,-15],[140.8,-17.4],[139.3,-17.4],[137,-15.9],[135.5,-14.8],[136.7,-12.3],[135,-12.1],[132.6,-11.4],[130.8,-12.4],[129.6,-14.9],[128.2,-14.8],[126.8,-14],[125.2,-15],[123.6,-17.2],[122.2,-18.1],[120,-19.9],[117.5,-20.7],[115.5,-21.5]];
const TAS = [[144.7,-40.7],[148.2,-40.9],[148.2,-42.2],[147,-43.6],[145.5,-42.9]];
const CITY = [[144.96,-37.75,1,30],[151.1,-33.85,.8,32],[152.95,-27.5,.8,18],[115.9,-32,.6,12],[138.65,-34.9,.5,8],[149.1,-35.3,.4,3],[147.3,-42.8,.3,2],[146.8,-19.3,.4,2],[145.75,-16.95,.3,1.5],[130.9,-12.5,.3,1],[143.9,-37.2,1.2,4],[151.6,-32.8,.6,4],[153.3,-28.4,.5,3]];
const inside = (p, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > p[1]) !== (P[j][1] > p[1]) && p[0] < (P[j][0] - P[i][0]) * (p[1] - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };


export async function build(base, scale) {
  const S = new Stage(scale); S.s.background = new THREE.Color(0x0b0c0f);
  const pt = await new THREE.TextureLoader().loadAsync(base + '/plate.jpg'); pt.generateMipmaps = true; pt.minFilter = THREE.LinearMipmapLinearFilter;
  const plate = S.plate(pt), josh = S.subject(); josh.u.rimC.value.setRGB(.9, .95, 1);
  const meta = await (await fetch(base + '/ink/ink.json')).json(), items = {};
  const put = async (name, x, y, z, k = 1, ry = 0, rz = .045) => { const g = await S.ink(base, name, meta[name], {scale: k, z}); g.position.set(x, y, z); g.rotation.set(0, ry, rz); return g; };
  const I = {noone: await put('noone', -545, 220, -260, 1.14, .12), tag: await put('price', 590, 60, -240, 1.16, -.12, -.05), cross: await put('cross', 590, 72, -225, 1.16, -.12, -.05),
    might: await put('might', -575, 170, -260, 1.1, .12), structure: await put('structure', -560, 165, -260, 1.14, .12), when: await put('when', 610, 150, -240, 1.14, -.12, -.03),
    ten: await put('tenfill', 660, 140, -420, 1.2, -.1, .04), num: await put('tennum', 660, 140, -412, 1.2, -.1, .04), years: await put('years', 700, -190, -380, 1.18, -.1, .02),
    clinics: await put('clinics', 62, 158, -2720, .86, 0, .02), ineed: await put('ineed', -530, 120, -250, 1.16, .12), one50: await put('one50', 590, 120, -240, 1.25, -.12, -.02),
    contact: await put('contact2', -570, 95, -240, 1.08, .12), negotiate: await put('negotiate2', 70, -330, 230, 1, 0, .025)};
  // the line that wraps him: starts low in front, goes round behind his head twice, lands as an arrow at the word
  const orb = [], turns = 1.44, a0 = 1.15; for (let i = 0; i <= 90; i++) { const k = i / 90, a = a0 - k * turns * 6.283, r = mix(450, 470, k); orb.push([30 + Math.sin(a) * r * 1.02, mix(-285, -95, k ** 3) - Math.cos(a) * 62, Math.cos(a) * r]); } orb.length -= 5; orb.push([-492, -96, -30], [-512, -40, -110], [-506, 20, -190]); // up to the underline
  const last = orb.at(-1), head = [S.line3([[last[0] - 44, last[1] - 34, last[2]], [last[0] - 20, last[1] - 12, last[2]], last], {w: 10, n: 30}), S.line3([last, [last[0] + 22, last[1] - 18, last[2]], [last[0] + 36, last[1] - 44, last[2]]], {w: 10, n: 30})];
  // ---- the map: a drawn outline, then one dot per clinic
  const map = new THREE.Group(); S.s.add(map); const N = 23000, pos = new Float32Array(N * 3), rnd = new Float32Array(N); let n = 0, seed = 7;
  const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, G = () => Math.sqrt(-2 * Math.log(R())) * Math.cos(6.283 * R()), K = 88, XY = (lo, la) => [(lo - 134) * K * .92, (la + 27) * K];
  const dot = (lo, la) => { const [x, y] = XY(lo, la); pos[n * 3] = x; pos[n * 3 + 1] = y; pos[n * 3 + 2] = 0; rnd[n++] = R(); };
  while (n < 9500) { const p = [113 + R() * 41, -44 + R() * 34]; if (inside(p, AU) || inside(p, TAS)) dot(...p); }
  const tot = CITY.reduce((a, c) => a + c[3], 0);
  while (n < N) { let q = R() * tot, c; for (c of CITY) { q -= c[3]; if (q < 0) break; } const s = Math.abs(G()) * c[2] * 2.3, a = R() * 6.283, p = [c[0] + Math.cos(a) * s, c[1] + Math.sin(a) * s * .8]; if (inside(p, AU) || inside(p, TAS)) dot(...p); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); pg.setAttribute('rnd', new THREE.BufferAttribute(rnd, 1));
  const pm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {k: {value: 0}, sc: {value: scale}, burst: {value: 0}, op: {value: 1}},
    vertexShader: `attribute float rnd;varying float a;uniform float k,sc,burst;void main(){float d=length(position.xy-vec2(960.,-930.))/3600.;float on=smoothstep(0.,.08,k*1.25-d-rnd*.14);vec3 p=position;p.z+=(1.-on)*380.*(rnd+.3)+burst*burst*(rnd*5200.+500.);p.xy*=1.+burst*.5;
      vec4 v=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float z=(5.+rnd*4.)*2015./-v.z*sc;gl_PointSize=clamp(z,1.4,26.*sc);a=on*(.35+.65*rnd)*smoothstep(20.,260.,-v.z)*min(1.,z/1.4);}`,
    fragmentShader: 'varying float a;uniform float op;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.98),smoothstep(1.,.55,d)*a*op);}'});
  const pts = new THREE.Points(pg, pm); pts.frustumCulled = false; pts.renderOrder = 1; map.add(pts);
  const tas = S.line3([...TAS, TAS[0]].map(p => [...XY(...p), 6]), {w: 13, n: 160}); S.s.remove(tas); map.add(tas);
  // ---- the thread. Drawings are given in ink.py pixels and placed exactly where that item sits in the world
  const on = (g, m, pts) => { g.updateMatrixWorld(true); return pts.map(([x, y]) => new THREE.Vector3(x - m.w / 2, m.h / 2 - y, 0).applyMatrix4(g.matrixWorld).toArray()); };
  const smooth = P => new THREE.CatmullRomCurve3(P.map(p => new THREE.Vector3(...p))).getSpacedPoints(400).map(p => p.toArray()), au = smooth([...AU, AU[0]].map(p => [...XY(...p), 6])), vv = new THREE.Vector3();
  const TAG = (x, y, w, h) => [[x + 48, y], [x + w, y], [x + w, y + h], [x + 48, y + h], [x, y + h / 2], [x + 48, y]];
  const line = S.thread([on(I.tag, meta.price, TAG(20, 70, 490, 175)), smooth(orb), on(I.ten, meta.tenfill, TAG(13, 24, 574, 217)).map(p => [p[0], p[1], p[2] + 3]), () => au.map(p => vv.set(...p).applyMatrix4(map.matrixWorld).toArray()),
    on(I.contact, meta.contact2, [[56, 206], [56, 50], [144, 50], [144, 206], [56, 206]]), smooth(on(I.negotiate, meta.negotiate2, [[18, 168], [250, 158], [470, 168], [486, 178], [462, 187], [240, 180], [70, 190]]))], {swirl: 46, bow: [[60, -70, -620], [230, -110, -420], [0, 0, 0], [-60, 60, 0], [-40, -150, 120]]});
  const thr = track([[0, 0], [4.6, 0], [6.05, 1, E.lin], [8.5, 1], [9.7, 2, E.lin], [11.88, 2], [13.25, 3, E.lin], [19.7, 3], [21.15, 4, E.lin], [22.3, 4], [23.2, 5, E.lin], [25, 5]]);
  const burst = S.burst(), HITS = [2.12, 9.99], imp = t => HITS.some(h => t >= h - .001 && t < h + 2 / FPS); // drawn impact frames: two each, never more
  const KICK = [[1.93, .45], [2.12, 1], [9.99, 1.25], [14.68, .6], [18.1, .45], [18.9, .4]];
  const skJ = track([[0, 1], [.12, 1], [.62, 0, E.soft], [11.5, 0], [11.98, 1, E.soft], [16.95, 1], [17.85, 0, E.soft], [25, 0]]), skP = track([[0, 1], [.12, 1], [.62, 0, E.soft], [19.9, 0], [19.92, 1], [20.55, 1], [21.6, 0, E.soft], [25, 0]]), roomIn = track([[0, 1], [19.9, 1], [19.92, 0], [20.7, 1, E.out], [25, 1]]);
  // clinics you could actually buy: little drawings standing on the map, the green-circled ones are "mine"
  const spots = [[144.9, -37.6], [150.6, -33.4], [152.4, -27.6], [116.2, -31.6], [138.7, -34.2], [146.6, -36], [149.2, -30.5], [142, -34.5], [147.8, -24.5], [122, -30.5], [131, -14.5], [145.2, -20], [135, -24], [127, -20], [140.8, -29]], shops = [];
  for (const [i, p] of spots.entries()) { const c = await S.ink(base, 'clinic', meta.clinic, {scale: 2.1, z: 0}), o = i % 3 ? null : await S.ink(base, 'circle', meta.circle, {scale: 2.5, z: 0}); shops.push({p: new THREE.Vector3(...XY(...p), 0), c, o, t: 17.25 + i * .085}); }
  const digits = {}; for (const c of '0123456789,') digits[c] = 'd' + (c === ',' ? 'c' : c); const slots = []; { let x = 0; const ws = [...'23,000'].map(c => c === ',' ? 58 : 108), tw = ws.reduce((a, b) => a + b); for (const [i, c] of [...'23,000'].entries()) { const L = {}; for (const d of c === ',' ? [','] : '0123456789') { const m = meta[digits[d]]; L[d] = await S.ink(base, digits[d], m, {scale: 1, z: -2750}); L[d].position.set(40 + x - tw / 2 + m.w / 2, 285, -2750); } slots.push(L); x += ws[i]; } }

  // write(item, t, start, end, eraseStart, eraseEnd): the pen moves at a human pace, starts fast and settles
  const wr = (g, t, a, b, c = 99, d = 99.3) => g.set(seg(t, a, b, x => 1 - (1 - x) ** 1.35), seg(t, c, d, E.soft), t);
  const camP = track([[0, [-60, -10, D0 * .8]], [.6, [-20, 0, D0 * .88], E.out], [2.3, [40, 0, D0 * .9], E.lin], [2.8, [170, 10, D0 * .83], E.inOut], [4.8, [60, 10, D0 * .88], E.soft], [6.7, [-190, 70, D0 * .9], E.soft], [8.9, [90, 40, D0 * .85], E.soft],
    [9.7, [240, -20, D0 * .86], E.inOut], [11.45, [300, -10, D0 * .83], E.lin], [12.05, [560, 60, 150], E.in], [12.6, [420, 90, -800], E.lin], [14.4, [90, 40, -1150], E.out], [16.0, [-40, 20, -1330], E.soft], [16.95, [600, 120, 240], E.in], [17.6, [60, 20, D0 * .87], E.out], [19.9, [-50, 0, D0 * .92], E.lin], [20.7, [60, 0, D0 * .88], E.inOut], [22.6, [80, 0, D0 * .92], E.lin], [24.3, [0, 0, D0], E.inOut], [25, [0, 0, D0]]]);
  const camT = track([[0, [-40, 10, -100]], [.6, [0, 10, -100], E.out], [2.3, [15, 5, -100], E.lin], [2.8, [20, 5, -60], E.inOut], [6.7, [10, 0, 0], E.soft], [8.9, [20, 0, -40], E.soft], [9.7, [190, 0, -200], E.inOut], [11.45, [215, 5, -300], E.lin], [12.05, [560, 60, -900], E.in], [12.6, [200, 0, -3400], E.lin], [14.4, [0, 10, -4000], E.out], [16.0, [0, 10, -4000], E.soft], [16.95, [420, 60, -1500], E.in], [17.6, [30, 10, -100], E.out], [19.9, [0, 0, -100], E.lin], [20.7, [20, 5, -100], E.inOut], [22.6, [20, 0, -100], E.lin], [24.3, [0, 0, 0], E.inOut], [25, [0, 0, 0]]]);
  const roll = track([[0, -.02], [.6, 0, E.out], [2.3, .006], [2.8, -.014, E.inOut], [6.7, .022, E.soft], [8.9, -.012, E.soft], [9.7, .008, E.inOut], [11.4, 0], [12.1, -.3, E.in], [13.2, .02, E.out], [16.0, 0], [16.95, .24, E.in], [17.6, 0, E.out], [25, 0]]);
  const dark = track([[0, 1], [22.9, 1], [24.2, 0, E.inOut]]), lod = track([[0, 4.6], [.6, 3.1, E.out], [22.9, 3], [24.2, 0, E.inOut]]), plateOp = track([[0, 1], [11.75, 1], [12.0, 0], [19.9, 0], [19.92, 1]]), rim = track([[0, .3], [22.9, .3], [24.1, 0]]);
  let cur = null, hi = null;
  async function prep(t) {
    const e = EDL.find(e => t >= e[2] && t < e[3] + 1e-6) || (t > 24 ? EDL[6] : null); cur = hi = null; if (!e) return;
    for (let f = Math.max(0, Math.round((e[1] + (t - e[2]) - IN[e[0]]) * FPS) + 12), miss = 0; miss < 4; f--, miss++) try { const q = String(f).padStart(4, '0'); cur = await frameTex(`${base}/${e[0]}/fg_${q}.webp`); if (scale > 1) hi = await frameTex(`${base}/${e[0]}/hi_${q}.jpg`); return; } catch (x) { if (miss === 3) throw x; } // clip ran out at its out-point: hold
  }
  const v = new THREE.Vector3(), q = new THREE.Quaternion();
  function draw(t) {
    const [sx, sy, sr] = S.shake(t, KICK, 1 - seg(t, 23.6, 24.4)), cp = camP(t), ct = camT(t); S.look([cp[0] + sx, cp[1] + sy, cp[2]], [ct[0] + sx * .4, ct[1] + sy * .4, ct[2]], roll(t) + sr); S.cam.updateMatrixWorld();
    const T = S.ft ?? t, hit = imp(T), seed = Math.floor(T * 12) % 7;
    const pu = plate.material.uniforms; pu.dark.value = dark(t); pu.lod.value = lod(t); pu.op.value = plateOp(t); pu.glow.value.set(.5, .5, 0, 0); pu.seed.value = seed; pu.sk.value = hit ? 1 : skP(T); pu.dr.value = hit ? 1 : roomIn(T);
    josh.visible = !!cur && (t < 12.06 || t > 16.93); if (cur) josh.u.map.value = cur; josh.u.useHi.value = hi ? 1 : 0; if (hi) josh.u.hi.value = hi; josh.u.rim.value = rim(t); josh.u.seed.value = seed; josh.u.sk.value = hit ? 1 : skJ(T); josh.u.skDir.value.set(...(T < 5 ? [0, 1] : T < 14 ? [-.94, .34] : [.5, .87])); josh.u.ct.value = T < 5 ? 1 : seg(T, 16.95, 17.8); josh.u.ce.value = T < 5 ? seg(T, .35, 1.05) : seg(T, 18.95, 19.7);
    { const h = HITS.find(h => T >= h - .001 && T < h + 6 / FPS); burst.set(h === undefined ? 0 : hit ? 1 : .55 * (1 - (T - h) * FPS / 6), T); } josh.sh.value = .42 * (1 - seg(t, 23.4, 24.3)) * (1 - josh.u.sk.value);
    // 1. "no one's gonna pay the price you're after"
    wr(I.noone, t, -.45, .98, 2.2, 2.5); wr(I.tag, t, 1.12, 1.86, 4.4, 4.75); wr(I.cross, t, 1.9, 2.3, 3.2, 3.55);
    // 2. "I might buy it ... if we change the structure of the money, when you get the money"
    wr(I.might, t, 2.5, 3.5, 4.75, 5.1); wr(I.structure, t, 5.3, 6.85, 8.75, 9.15); wr(I.when, t, 7.6, 8.6, 8.9, 9.25);
    for (const [k, a] of [[0, 6.08], [1, 6.18]]) head[k].set(seg(t, a, a + .1, E.lin), seg(t, 8.42, 8.55), t);
    // 3. "here's ten million dollars over ten years"
    wr(I.ten, t, 9.68, 10.1); wr(I.num, t, 9.96, 10.6); I.num.visible &&= t < 12.6; wr(I.years, t, 10.66, 11.75); I.ten.visible &&= t < 12.6; I.years.visible &&= t < 12.4;
    // 4. "there are over 23,000 clinics in Australia"
    map.visible = t > 11.7 && t < 21.4;
    if (map.visible) {
      const up = seg(t, 15.9, 17.6, E.inOut); map.position.set(mix(0, -40, up), mix(-330, -520, up), mix(-4200, -2500, up)); map.scale.setScalar(mix(.405, 1.0, up)); map.rotation.set(mix(-.72, -1.12, up), 0, mix(-.12, .04, seg(t, 12, 20))); map.updateMatrixWorld();
      pm.uniforms.k.value = seg(t, 12.5, 14.6, E.out); pm.uniforms.burst.value = seg(t, 20.0, 21.3, E.in); pm.uniforms.op.value = mix(1, .75, up) * (1 - seg(t, 20.8, 21.3));
      tas.set(seg(t, 13.2, 13.5), seg(t, 19.6, 19.9), t);
    }
    line.setThread(t, thr(t), seg(t, .74, 1.55, E.soft), seg(t, 23.75, 24.3, E.soft));
    const val = 23000 * seg(T, 12.75, 14.7, E.out), str = t > 14.65 ? '23,000' : (Math.floor(val / 1000) + ',' + String(Math.floor(val % 1000)).padStart(3, '0')).padStart(6, ' ');
    slots.forEach((L, i) => { for (const d in L) L[d].set(d === str[i] && t > 12.75 ? 1 : 0, seg(t, 15.85 + i * .05, 16.1 + i * .05), Math.floor(T * 12) / 8); });
    wr(I.clinics, t, 14.35, 15.35, 15.8, 16.2);
    // 5. "I only need 100 or 150 or so of these clinics"
    for (const s of shops) { v.copy(s.p).applyMatrix4(map.matrixWorld); const up = 118; for (const [g, a, b] of [[s.c, s.t, s.t + .5], [s.o, s.t + .75, s.t + 1.15]]) if (g) { wr(g, t, a, b, 19.75, 20.15); g.position.set(v.x, v.y + up - (g === s.o ? 14 : 0), v.z + (g === s.o ? 4 : 0)); g.quaternion.copy(S.cam.quaternion); } }
    wr(I.ineed, t, 16.9, 17.75, 19.65, 20.0); wr(I.one50, t, 18.05, 18.95, 19.65, 20.05);
    // 6. "how to contact and negotiate with sellers"
    wr(I.contact, t, 21.35, 22.2, 22.75, 23.1); wr(I.negotiate, t, 22.75, 23.5, 24.0, 24.35);
  }
  return {S, prep, draw, extra: t => (t > 20 && t < 21.4 ? 40 : 0) + (thr(t) % 1 ? 90 : 0) + (KICK.some(([h]) => t >= h && t < h + .2) ? 20 : 0)};
}
