// Depth engine: a talking-head shot rebuilt as a 3D set. Units are 1080p pixels; z=0 is the speaker's plane.
import * as THREE from 'three';
import {TTFLoader} from 'three/addons/loaders/TTFLoader.js';
import {Font} from 'three/addons/loaders/FontLoader.js';
import {TextGeometry} from 'three/addons/geometries/TextGeometry.js';
export {THREE};
export const VERT = new URLSearchParams(location.search).has('v'); // 9:16 window onto the same set: the stage centre sits low, the drawings live above his head
export const FPS = 24000 / 1001, W = 1920, H = 1080, FOV = 30, D0 = H / 2 / Math.tan(FOV * Math.PI / 360);
export const C = {white: 0xffffff, gold: 0xffcb8a, navy: 0x07080b};

// ---- time helpers
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
export const E = {
  lin: t => t, out: t => 1 - (1 - t) ** 4, expo: t => t >= 1 ? 1 : 1 - 2 ** (-10 * t), in: t => t ** 4, inOut: t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2,
  soft: t => t * t * (3 - 2 * t), inOut3: t => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2, back: t => 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2,
};
export const seg = (t, a, b, e = E.soft) => e(clamp((t - a) / (b - a)));
/** track([[time, value(number|array), ease into this key]...]) -> f(t) */
export const track = keys => t => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) {
    const [t0, a] = keys[i - 1], [t1, b, e = E.soft] = keys[i], k = e((t - t0) / (t1 - t0));
    return Array.isArray(a) ? a.map((v, j) => mix(v, b[j], k)) : mix(a, b, k);
  }
  return keys.at(-1)[1];
};

/** vertical light falloff in object space: bright shoulders, darker feet. This is what stops big type looking like flat stickers. */
const grad = m => { m.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vH,vX;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvH=position.y/73.;vX=(modelMatrix*vec4(position,1.)).x;').replace('void main() {', 'void main() {');
  s.uniforms.uS = SWEEP; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH,vX;uniform float uS;').replace('#include <opaque_fragment>', 'outgoingLight*=mix(.42,1.05,smoothstep(-.25,1.,vH));float sw=(vX+vH*90.-uS)/150.;outgoingLight*=1.+.75*exp(-sw*sw);\n#include <opaque_fragment>'); }; return m; };
const studio = () => { const s = new THREE.Scene(); s.background = new THREE.Color(.018, .02, .026);
  const box = (x, y, z, w, h, i, c = 0xffffff) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(c).multiplyScalar(i), side: 2})); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  box(0, 9, 5, 13, 5, 6); box(-10, 1.5, 6, 1.6, 11, 7); box(10, 2, 4, 1.2, 11, 5, 0xffe2b5); box(0, 2.5, 13, 16, 4, 1.7); box(3, -8, 5, 12, 3, .5, 0xffd9a0); return s; };
const SWEEP = {value: -9999};
/** live line drawing of a picture (difference of Gaussians on brightness), re-wobbled per drawing. ink() returns 0..1 white line */
const SKETCH = `float sh(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);}float sn(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(sh(i),sh(i+vec2(1,0)),f.x),mix(sh(i+vec2(0,1)),sh(i+1.),f.x),f.y);}
  float lm(sampler2D m,vec2 u,float r,float lod){vec2 p=r/vec2(1920.,1080.);float s=0.;for(int i=0;i<8;i++){float a=float(i)*.7854;s+=dot(textureLod(m,u+vec2(cos(a),sin(a))*p,lod).rgb,vec3(.3,.59,.11));}return (s+dot(textureLod(m,u,lod).rgb,vec3(.3,.59,.11))*2.)/10.;}
  float ink(sampler2D m,vec2 u,float seed,float gain){vec2 q=u*vec2(1920.,1080.)/60.+seed*5.1;u+=(vec2(sn(q),sn(q+31.))-.5)*2.6/vec2(1920.,1080.); // banknote engraving: line weight follows the light, so faces stay positive
    float a=lm(m,u,1.4,.3),b=lm(m,u,5.5,1.7),t=lm(m,u,9.,2.6);float hi=smoothstep(.05,.13,(a-b)/(.16+b)),dk=smoothstep(.07,.17,(b-a)/(.09+b));
    float x=(u.x*1.778*.42+u.y)*118.+t*5.5;float f=clamp((t-.2)*1.32,0.,.86)*gain;float d=abs(fract(x)-.5)*2.;float aa=fwidth(x)*1.6;float st=smoothstep(1.-f-aa,1.-f+aa,d)*smoothstep(.02,.07,f);
    return clamp(max(st*(1.-dk),hi*.85*gain),0.,1.);}
  float fillEdge(vec2 u,float k,float seed){float n=sn(u*vec2(30.,17.)+seed)*.10+sn(u*vec2(5.,140.)+seed*3.)*.07;return smoothstep(-.015,.015,k*1.22-.02-n-u.x);}`;
const VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}';
export class Stage {
  constructor(scale = 1) {
    this.r = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true, alpha: false});
    this.r.setPixelRatio(1); this.r.setSize((VERT ? 1080 : W) * scale, (VERT ? 1920 : H) * scale); this.r.toneMapping = THREE.NoToneMapping; document.body.append(this.r.domElement);
    this.s = new THREE.Scene(); this.s.background = new THREE.Color(C.navy);
    this.cam = new THREE.PerspectiveCamera(FOV, W / H, 5, 60000); this.vfov = f => VERT ? 2 * Math.atan(Math.tan(f * Math.PI / 360) * 1920 / 1080) * 180 / Math.PI : f; this.cam.fov = this.vfov(FOV); if (VERT) { this.cam.aspect = 1080 / 1920; this.shift(420); } this.cam.updateProjectionMatrix(); this.cam.position.z = D0;
    this.s.environment = new THREE.PMREMGenerator(this.r).fromScene(studio(), .025).texture; this.s.environmentIntensity = 1;
    const key = new THREE.DirectionalLight(0xfff6ea, 1.15); key.position.set(-900, 1300, 1100); this.s.add(key, new THREE.AmbientLight(0xdfe6ff, .16));
    this.sweep = SWEEP;
  }
  async font(url, light = './Inter-500.ttf') { this.f = new Font(await new TTFLoader().loadAsync(url)); this.fl = new Font(await new TTFLoader().loadAsync(light)); }
  /** plate: the clean room behind, pushed back to z but scaled so it lines up exactly at rest */
  plate(tex, z = -900) {
    tex.wrapS = tex.wrapT = THREE.MirroredRepeatWrapping; const k = (D0 - z) / D0, M = VERT ? 4.2 : 1.7;
    const m = new THREE.ShaderMaterial({vertexShader: VS, uniforms: {map: {value: tex}, lod: {value: 0}, dark: {value: 0}, op: {value: 1}, glow: {value: new THREE.Vector4(.5, .5, 0, 0)}, sk: {value: 0}, seed: {value: 0}, dr: {value: 1}}, transparent: true, depthWrite: false,
      fragmentShader: `varying vec2 vUv;uniform sampler2D map;uniform float lod,dark,op,sk,seed,dr;uniform vec4 glow;${SKETCH}
      void main(){vec2 u=(vUv-.5)*${M.toFixed(1)}+.5;vec3 c=vec3(0.);float R=exp2(lod)*.9;float n=0.;
        for(int i=0;i<13;i++){float a=float(i)*2.399,r=sqrt(float(i)/13.)*R;c+=textureLod(map,u+vec2(cos(a),sin(a))*r/vec2(1920.,1080.),max(0.,lod-1.)).rgb;n+=1.;}c/=n;
        float l=dot(c,vec3(.3,.59,.11));vec3 g=mix(c,vec3(l),.62)*vec3(.93,.965,1.);g=g*g*.36+g*.06;
        c=mix(c,g,dark);vec2 q=(u-glow.xy)*vec2(1.78,1.);c+=vec3(1.,.62,.28)*glow.z*(exp(-dot(q,q)*5.)+.45*exp(-dot(q,q)*1.3));
        ${VERT ? 'c=mix(vec3(.043,.047,.059),c,smoothstep(1.32,.78,u.y));' : ''}float A=op;if(sk>.001){vec2 z=(u-vec2(.52,.5))*vec2(1.78,1.);float d=length(z)/1.25;float drawn=1.-fillEdge(vec2(d*.9,atan(z.y,z.x)*.6),1.-sk,seed);float there=fillEdge(vec2(d*.9,atan(z.y,z.x)*.5+3.),dr,seed+4.);
          float w=ink(map,u,seed,.62)*.42*there;c=mix(c,mix(vec3(.043,.047,.058),vec3(.93,.94,.93),w),drawn);A=mix(op,1.,step(.001,sk));}
        gl_FragColor=vec4(c,A);}`});
    const p = new THREE.Mesh(new THREE.PlaneGeometry(W * k * M, H * k * M), m); p.position.z = z; p.renderOrder = -10; this.s.add(p); return p;
  }
  /** speaker cutout + the soft shadow he throws on whatever is behind him + a rim light in the scene's colour */
  subject() {
    const u = {map: {value: null}, op: {value: 1}, rim: {value: 0}, rimC: {value: new THREE.Color(C.gold)}, dir: {value: new THREE.Vector2(.6, .8)}, gain: {value: 1}, hi: {value: null}, useHi: {value: 0}, sk: {value: 0}, skDir: {value: new THREE.Vector2(0, 1)}, seed: {value: 0}, ct: {value: 0}, ce: {value: 0}};
    const m = new THREE.ShaderMaterial({vertexShader: VS, uniforms: u, transparent: true, depthWrite: false,
      fragmentShader: `varying vec2 vUv;uniform sampler2D map,hi;uniform float op,rim,gain,useHi,sk,seed,ct,ce;uniform vec3 rimC;uniform vec2 dir,skDir;${SKETCH}
      void main(){vec4 c=texture2D(map,vUv);if(useHi>.5)c.rgb=mix(c.rgb,texture2D(hi,vUv).rgb,smoothstep(.93,.995,c.a));vec2 px=vec2(1./1920.,1./1080.);
        float b=textureLod(map,vUv+dir*px*16.,4.).a,b2=textureLod(map,vUv+dir*px*50.,5.5).a;
        float e=(1.-smoothstep(.15,.95,b))*.9+(1.-smoothstep(.1,1.,b2))*.45;float l=dot(c.rgb,vec3(.3,.59,.11));
        vec3 k=c.rgb*gain;k+=rimC*rim*e*(.06+l*.6);float A=c.a;
        if(sk>.001){float g=dot(vUv-.5,skDir)/(abs(skDir.x)+abs(skDir.y))+.5;float drawn=1.-fillEdge(vec2(g,dot(vUv,vec2(-skDir.y,skDir.x))),1.-sk,seed);float w=ink(map,vUv,seed,1.);vec2 px2=px*3.4;float ed=1.;for(int i=0;i<8;i++){float a=float(i)*.7854;ed=min(ed,texture2D(map,vUv+vec2(cos(a),sin(a))*px2).a);}w=max(w,smoothstep(.75,.35,ed)*smoothstep(.25,.6,c.a)*.95);k=mix(k,mix(vec3(.035,.038,.046),vec3(.985,.985,.965),w),drawn);}
        if(ct>.001){float o=textureLod(map,vUv+(vec2(sn(vUv*60.+seed),sn(vUv*60.+seed+9.))-.5)*px*7.,3.6).a;float band=smoothstep(.10,.17,o)*smoothstep(.34,.27,o);float an=fract(atan(vUv.x-.5,-(vUv.y-.42))/6.2832+.5);float on=step(an,ct)*step(ce,an);k=mix(k,vec3(.99),band*on*(1.-c.a));A=max(A,band*on);}
        gl_FragColor=vec4(k,A*op);}`});
    const g = new THREE.PlaneGeometry(W, H), p = new THREE.Mesh(g, m); p.renderOrder = 5;
    const sm = new THREE.ShaderMaterial({vertexShader: VS, uniforms: {map: u.map, op: {value: .55}}, transparent: true, depthWrite: false,
      fragmentShader: 'varying vec2 vUv;uniform sampler2D map;uniform float op;void main(){vec2 q=vUv+vec2(-.008,.018);float a=0.;for(int i=0;i<9;i++){float t=float(i)*2.399;a+=textureLod(map,q+vec2(cos(t),sin(t)*1.78)*.012*sqrt(float(i)/9.),5.).a;}gl_FragColor=vec4(0.,.01,.04,smoothstep(.05,1.,a/9.)*op);}'});
    const sh = new THREE.Mesh(g, sm); sh.position.z = -24; sh.renderOrder = 4; sh.scale.setScalar(1.012);
    const G = new THREE.Group(); G.add(p, sh); G.u = u; G.sh = sm.uniforms.op; this.s.add(G); return G;
  }
  mat(color, o = {}) { return grad(new THREE.MeshPhysicalMaterial({color, ...(color === C.gold ? {metalness: 1, roughness: .26, emissive: 0xffa94d, emissiveIntensity: .2} : {metalness: .0, roughness: .42, clearcoat: 1, clearcoatRoughness: .12, emissive: 0xffffff, emissiveIntensity: .1}), ...o})); }
  /** extruded word as a group of letters (so letters can be choreographed). fit: cap height px, or {w} to fit a width. */
  word(str, {cap = 200, w, color = C.white, depth = .13, track: tr = -.028, mat, align = 'c', font} = {}) {
    const F = font === 'light' ? this.fl : this.f, G = new THREE.Group(), S = 100, m = mat || this.mat(color); let x = 0; const L = [];
    for (const ch of str) {
      const gl = F.data.glyphs[ch] || F.data.glyphs['?'], adv = gl.ha * S / F.data.resolution;
      if (ch !== ' ') {
        const g = new TextGeometry(ch, {font: F, size: S, depth: S * depth, curveSegments: 10, bevelEnabled: true, ...(font === 'light' ? {bevelThickness: 1.2, bevelSize: .5, bevelOffset: 0, bevelSegments: 2} : {bevelThickness: 2.4, bevelSize: 1.7, bevelOffset: -1.3, bevelSegments: 5})});
        g.translate(-adv / 2, 0, -S * depth / 2); const l = new THREE.Mesh(g, m); l.position.x = x + adv / 2; l.home = l.position.clone(); G.add(l); L.push(l);
      }
      x += adv + S * tr;
    }
    const width = x - S * tr, k = w ? w / width : cap / (S * .727);
    L.forEach(l => { l.position.x -= align === 'c' ? width / 2 : align === 'r' ? width : 0; l.home.copy(l.position); });
    G.scale.setScalar(k); G.letters = L; G.k = k; G.width = width * k; G.capH = S * .727 * k; this.s.add(G); return G;
  }
  /** words wrapped on a horizontal ring that passes behind AND in front of the head */
  ring(str, {R = 470, cap = 74, color = C.white, mat} = {}) {
    const G = new THREE.Group(), S = 100, k = cap / 72.7, m = mat || this.mat(color, {emissiveIntensity: .26}); let x = 0; const it = [];
    for (const ch of str) { const adv = this.f.data.glyphs[ch].ha * S / this.f.data.resolution * k + cap * .03; it.push([ch, x + adv / 2, adv]); x += adv; }
    const rad = Math.max(R, x / (Math.PI * 2)), sp = Math.PI * 2 / x; G.letters = [];
    for (const [ch, p, adv] of it) if (ch !== ' ') {
      const g = new TextGeometry(ch, {font: this.f, size: S, depth: 9, curveSegments: 5, bevelEnabled: true, bevelThickness: 2, bevelSize: 1.5, bevelOffset: -1.1, bevelSegments: 2});
      g.scale(k, k, k); g.translate(-adv / 2, -cap / 2, 0); const h = new THREE.Group(), l = new THREE.Mesh(g, m); l.position.z = rad; h.add(l); h.rotation.y = p * sp; G.add(h); G.letters.push(h);
    }
    G.rad = rad; this.s.add(G); return G;
  }
  /** drifting dust lit by the set: small sharp motes mid-depth, a few huge soft ones close to the lens. Cheap, and it sells real air between the layers. */
  dust(n = 170, tint = [1, .84, .62]) {
    const p = new Float32Array(n * 3), a = new Float32Array(n * 2); let q = 11; const R = () => (q = (q * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) { const near = i % 12 === 0; p.set([(R() - .5) * (near ? 1500 : 3000), (R() - .5) * (near ? 850 : 1700), near ? 500 + R() * 650 : -860 + R() * 800], i * 3); a.set([near ? 34 + R() * 46 : 2.5 + R() * 5, R()], i * 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('a', new THREE.BufferAttribute(a, 2));
    const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {t: {value: 0}, sc: {value: this.r.domElement.width / 1920}, op: {value: 1}, c: {value: new THREE.Vector3(...tint)}},
      vertexShader: `attribute vec2 a;uniform float t,sc,op;varying float v;void main(){vec3 p=position;float s=a.y*6.283;p.x+=sin(t*.31+s)*46.+t*(6.+a.y*10.);p.y+=sin(t*.23+s*2.)*38.+t*7.;p.z+=cos(t*.19+s)*40.;vec4 w=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*w;gl_PointSize=min(a.x*2015./max(1.,-w.z),150.)*sc;
        float near=step(30.,a.x);v=op*mix(.5,.075,near)*(.55+.45*sin(t*1.3+s*3.))*smoothstep(60.,400.,-w.z);}`,
      fragmentShader: 'varying float v;uniform vec3 c;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c*v*smoothstep(1.,.35,d),1.);}'});
    const o = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 8; this.s.add(o); return o;
  }
  /** marker ink (see ink.py). set(p, e): drawn up to p, erased up to e. Lines are redrawn 8 times a second so they breathe. */
  async ink(base, name, meta, {scale = 1, z = -240} = {}) {
    const u = {map: {value: await tex(`${base}/ink/${name}.webp`)}, ord: {value: await tex(`${base}/ink/${name}_o.png`)}, p: {value: 0}, e: {value: 0}, seed: {value: 0}, op: {value: 1}, px: {value: new THREE.Vector2(1 / meta.w, 1 / meta.h)}, bo: {value: 1}, bl: {value: 0}};
    const m = new THREE.ShaderMaterial({vertexShader: VS, uniforms: u, transparent: true, depthWrite: false, fragmentShader: `varying vec2 vUv;uniform sampler2D map,ord;uniform float p,e,seed,op,bo,bl;uniform vec2 px;
      float h(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5);}float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
      void main(){vec2 q=vUv/px/26.+seed*7.3;vec2 uv=vUv+(vec2(n(q),n(q+19.))-.5)*px*2.4*bo;vec4 c=texture2D(map,uv);if(bl>.05){vec3 q3=vec3(0.);float qa=0.;for(int i=0;i<16;i++){float a=float(i)*2.399,r=sqrt((float(i)+.5)/16.)*bl;vec4 d=textureLod(map,uv+vec2(cos(a),sin(a))*r*px,max(0.,log2(bl*1.2)));q3+=d.rgb*d.a;qa+=d.a;}c=vec4(q3/max(qa,.001),qa/16.);}float o=texture2D(ord,uv).r;
        float on=smoothstep(p+.004,p-.004,o)*smoothstep(e-.004,e+.004,o);float a=c.a*on;float s=textureLod(map,uv+px*vec2(-3.,6.),4.).a*smoothstep(p+.02,p-.02,o)*smoothstep(e-.02,e+.02,o)*.5;
        float A=a+s*(1.-a);gl_FragColor=vec4(c.rgb*a/max(A,.001),A*op);}`});
    const g = new THREE.Mesh(new THREE.PlaneGeometry(meta.w, meta.h), m); g.scale.setScalar(scale); g.position.z = z; g.renderOrder = z > 0 ? 7 : 2; g.visible = false; this.s.add(g);
    g.set = (p, e = 0, t = 0) => { g.visible = p > .001 && e < .999; u.p.value = p >= 1 ? 1.1 : p; u.e.value = e <= 0 ? -.1 : e; u.seed.value = Math.floor((this.ft ?? t) * (this.boil || 8)) % 5; }; g.u = u; return g;
  }
  /** a marker line in real 3D: it can wrap round his head, passing behind it and back out in front. pts: world points */
  line3(pts, {w = 9, color = 0xfcfcf8, n = 420} = {}) {
    const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), P = [], T = [], U = [], I = [];
    for (let i = 0; i <= n; i++) { const a = c.getPointAt(i / n), d = c.getTangentAt(i / n); for (const s of [-1, 1]) { P.push(a.x, a.y, a.z); T.push(d.x, d.y, d.z); U.push(i / n, s); } if (i < n) { const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('tan', new THREE.Float32BufferAttribute(T, 3)); g.setAttribute('us', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const u = {p: {value: 0}, e: {value: 0}, seed: {value: 0}, w: {value: w}, L: {value: c.getLength() / 2800}, c: {value: new THREE.Color().setHex(color, THREE.LinearSRGBColorSpace)}};
    const m = new THREE.ShaderMaterial({side: 2, uniforms: u, vertexShader: `attribute vec3 tan;attribute vec2 us;uniform float w,p,e,seed,L;varying float o;void main(){o=us.x;float q=us.x*L;vec4 a=modelViewMatrix*vec4(position,1.),b=modelViewMatrix*vec4(position+tan,1.);vec2 d=normalize(b.xy/-b.z-a.xy/-a.z+1e-7);
        float pr=1.+.16*sin(q*61.+seed*2.)+.08*sin(q*143.+seed);float tip=smoothstep(p,p-.02,us.x)*smoothstep(e,e+.02,us.x);a.xy+=vec2(-d.y,d.x)*us.y*w*.5*pr*mix(.35,1.,tip);a.xy+=vec2(sin(q*47.+seed*3.),cos(q*39.+seed*5.))*1.5;gl_Position=projectionMatrix*a;}`,
      fragmentShader: 'varying float o;uniform float p,e;uniform vec3 c;void main(){if(o>p||o<e)discard;gl_FragColor=vec4(c,1.);}'});
    const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.visible = false; this.s.add(o); o.curve = c; o.u = u;
    o.set = (p, e = 0, t = 0) => { o.visible = p > .001 && e < .999; u.p.value = p; u.e.value = e; u.seed.value = Math.floor((this.ft ?? t) * (this.boil || 8)) % 5; }; return o;
  }
  /** THE THREAD: one marker line that keeps turning into the next thing. shapes: arrays of world points, or functions (t) => points.
   *  set(t, k, p, e): k = 1.4 means 40% of the way from shape 1 to shape 2; p/e = drawn up to / erased up to. */
  thread(shapes, {w = 8.5, n = 520, swirl = 70, bow = []} = {}) {
    const L = this.line3([[0, 0, 0], [1, 0, 0], [2, 1, 0]], {w, n}), P = L.geometry.attributes.position, T = L.geometry.attributes.tan, U = L.u, N = n + 1;
    const even = pts => { const c = [0]; for (let i = 1; i < pts.length; i++) c.push(c[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2])); const tot = c.at(-1), o = new Float32Array(N * 3); let j = 0;
      for (let i = 0; i < N; i++) { const d = tot * i / n; while (j < pts.length - 2 && c[j + 1] < d) j++; const f = (d - c[j]) / (c[j + 1] - c[j] || 1); for (let a = 0; a < 3; a++) o[i * 3 + a] = pts[j][a] + (pts[j + 1][a] - pts[j][a]) * f; } o.len = tot; return o; };
    const fixed = shapes.map(s => typeof s === 'function' ? null : even(s)), get = (i, t) => fixed[i] || even(shapes[i](t)), q = new Float32Array(N * 3), M = new Float32Array(N), C = new Float64Array(N + 1);
    L.setThread = (t, k, p = 1, e = 0) => { L.set(p, e, t); if (!L.visible) return; const i = Math.min(Math.floor(k), shapes.length - 1), f = k - i, A = get(i, t), B = f > 0 && i + 1 < shapes.length ? get(i + 1, t) : null;
      for (let j = 0; j < N; j++) { const s = j / n, m = B ? E.inOut3(clamp(f * 1.55 - s * .55)) : 0, b = (M[j] = Math.sin(m * Math.PI)) * swirl, h = bow[i] || [0, 0, 0]; // the head of the line leaves first, the tail follows
        for (let a = 0; a < 3; a++) q[j * 3 + a] = B ? A[j * 3 + a] + (B[j * 3 + a] - A[j * 3 + a]) * m : A[j * 3 + a]; if (B) { q[j * 3 + 1] += b * Math.sin(s * 6.2 + f * 3) + h[1] * M[j]; q[j * 3] += b * .5 * Math.cos(s * 4.6 + f * 3) + h[0] * M[j]; q[j * 3 + 2] += b * .8 * Math.sin(s * 5.) + h[2] * M[j] * s; } }
      if (B) for (let rep = 0; rep < 2; rep++) for (let a = 0; a < 3; a++) { C[0] = 0; for (let j = 0; j < N; j++) C[j + 1] = C[j] + q[j * 3 + a]; // corners melt into silk while it travels, and snap back on arrival
        for (let j = 0; j < N; j++) { const R = Math.min(M[j] * 46, j, n - j), k = Math.floor(R), g = R - k, box = z => (C[j + z + 1] - C[j - z]) / (2 * z + 1); q[j * 3 + a] = g > 0 && k + 1 <= Math.min(j, n - j) ? box(k) * (1 - g) + box(k + 1) * g : box(k); } }
      for (let j = 0; j < N; j++) { const u = Math.max(0, j - 1) * 3, v = Math.min(n, j + 1) * 3; for (let s = 0; s < 2; s++) { const o = (j * 2 + s) * 3; for (let a = 0; a < 3; a++) { P.array[o + a] = q[j * 3 + a]; T.array[o + a] = q[v + a] - q[u + a]; } } } P.needsUpdate = T.needsUpdate = true; U.L.value = (B ? A.len + (B.len - A.len) * f : A.len) / 2800; };
    return L;
  }
  /** hand-drawn speed lines bursting from behind him. set(a, t): a = strength. Two frames is plenty. */
  burst(z = -150) {
    const m = new THREE.ShaderMaterial({vertexShader: VS, transparent: true, depthWrite: false, uniforms: {a: {value: 0}, seed: {value: 0}, c: {value: new THREE.Vector2(.52, .55)}},
      fragmentShader: `varying vec2 vUv;uniform float a,seed;uniform vec2 c;${SKETCH}void main(){vec2 p=(vUv-c)*vec2(1.78,1.);float r=length(p),an=atan(p.y,p.x)*21.;float i=floor(an),f=fract(an);float h=sh(vec2(i,seed)),g=sh(vec2(i+7.,seed+2.));float st=.33+h*.3,w=(.10+.26*g)*smoothstep(st,st+.5,r);float l=smoothstep(w,w*.6,abs(f-.5))*smoothstep(st,st+.03,r)*step(.42,g);gl_FragColor=vec4(vec3(.98),l*a);}`});
    const o = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.35, H * 1.35), m); o.position.z = z; o.renderOrder = 1; o.visible = false; this.s.add(o); o.set = (a, t) => { o.visible = a > .01; m.uniforms.a.value = a; m.uniforms.seed.value = Math.floor((this.ft ?? t) * 12); }; return o;
  }
  /** handheld life + decaying kick on hits. returns [dx, dy, droll] */
  shake(t, hits = [], amt = 1) { let x = Math.sin(t * 1.13) * 3.4 + Math.sin(t * 2.31 + 1) * 1.6, y = Math.cos(t * .97) * 2.6 + Math.sin(t * 1.9 + 2) * 1.4, z = Math.sin(t * .71) * .0016;
    for (const [h, k] of hits) { const d = t - h; if (d >= 0 && d < .6) { const e = Math.exp(-d * 9) * k; x += Math.sin(d * 71) * 15 * e; y += Math.cos(d * 63) * 18 * e; z += Math.sin(d * 57) * .007 * e; } } return [x * amt, y * amt, z * amt]; }
  /** lens change that keeps the speaker the same size while the world behind him opens up or closes in (Vertigo, 12 Angry Men). 30 = normal, 20 = long and tight, 42 = wide and open. Call before look(). */
  lens(fov, p) { const k = Math.tan(FOV * Math.PI / 360) / Math.tan(fov * Math.PI / 360); const F2 = this.vfov(fov); if (Math.abs(this.cam.fov - F2) > 1e-4) { this.cam.fov = F2; this.cam.updateProjectionMatrix(); } return [p[0] * mix(1, k, .5), p[1], p[2] * k]; }
  /** vertical only: how far below the middle the stage centre sits, in 1080p pixels */
  shift(y) { if (VERT) { this.cam.setViewOffset(1080, 1920, 0, -y, 1080, 1920); } }
  look(p, t, roll = 0) { this.cam.position.set(...p); this.cam.up.set(Math.sin(roll), Math.cos(roll), 0); this.cam.lookAt(...t); }
}

const bitmap = async url => createImageBitmap(await fetch(url).then(r => { if (!r.ok) throw new Error('missing ' + url); return r.blob(); }), {premultiplyAlpha: 'none', imageOrientation: 'flipY', colorSpaceConversion: 'none'});
const tcache = {}, tex = url => tcache[url] ||= bitmap(url).then(b => { const t = new THREE.Texture(b); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; t.colorSpace = THREE.NoColorSpace; return t; });
// ---- texture cache for per-frame cutouts
const cache = new Map();
export async function frameTex(url) {
  if (cache.has(url)) return cache.get(url);
  const b = await createImageBitmap(await fetch(url).then(r => { if (!r.ok) throw new Error('missing ' + url); return r.blob(); }), {premultiplyAlpha: 'none', imageOrientation: 'flipY', colorSpaceConversion: 'none'});
  const t = new THREE.Texture(b); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; t.colorSpace = THREE.NoColorSpace;
  cache.set(url, t); if (cache.size > 8) { const k = cache.keys().next().value; cache.get(k).dispose(); cache.delete(k); } return t;
}
/** head(faces, frame) -> smoothed head offset from the clip's average, in stage pixels. Tie the camera to a fraction of it and the frame moves because he moves (Fincher). */
export const head = (F, i, r = 9) => { let x = 0, y = 0, n = 0; if (!F.m) { const g = F.filter(Boolean); F.m = [g.reduce((a, q) => a + q.x, 0) / g.length, g.reduce((a, q) => a + q.y, 0) / g.length]; } for (let k = -r * 2; k <= r * 2; k++) { const q = F[Math.min(F.length - 1, Math.max(0, Math.round(i) + k))]; if (!q) continue; const w = Math.exp(-((k + Math.round(i) - i) ** 2) / (2 * r * r)); x += (q.x - F.m[0]) * w; y += (q.y - F.m[1]) * w; n += w; } return n ? [x / n * W, -y / n * H] : [0, 0]; };
const probes = [[0, 0, 0], [500, 200, 200], [-500, -200, -300], [0, 0, -900], [300, 0, -3000]].map(p => new THREE.Vector3(...p));
/** sub-frame count from real on-screen speed: still shots stay cheap, whips get up to max samples */
export function samples(st, t, max) {
  const at = q => { st.draw(q); st.S.cam.updateMatrixWorld(); return probes.map(p => { const c = p.clone().applyMatrix4(st.S.cam.matrixWorldInverse); return c.z > -120 ? null : p.clone().project(st.S.cam); }); };
  const a = at(t - .25 / FPS), b = at(t + .25 / FPS); let v = 0; a.forEach((p, i) => { if (p && b[i] && Math.abs(p.x) < 1.6) v = Math.max(v, Math.hypot((p.x - b[i].x) * 960, (p.y - b[i].y) * 540)); });
  return Math.round(clamp(Math.max(v, (st.extra?.(t) || 0) / 2) / 2.4, 1, max));
}
/** average n sub-frames over a 180° shutter: true motion blur on everything, including the camera */
export function shoot(stage, draw, t, n) {
  stage.ft = t; // line wobble is fixed for the whole exposure, or fast moves show double edges
  const gl = stage.r.getContext(), w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4);
  if (n <= 1) { draw(t); stage.r.render(stage.s, stage.cam); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); return px; }
  const acc = new Uint16Array(w * h * 4);
  for (let i = 0; i < n; i++) { draw(t + (i / n - .5) * .5 / FPS); stage.r.render(stage.s, stage.cam); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px); for (let j = 0; j < px.length; j++) acc[j] += px[j]; }
  for (let j = 0; j < px.length; j++) px[j] = (acc[j] + n / 2) / n; return px;
}
