// node face.mjs FRAMES_DIR PREFIX(rgb_) OUT.json : head position, size, tilt and eye openness for every frame (MediaPipe face mesh in headless Chromium).
// setup: npm i --prefix $FACE @mediapipe/face_mesh@0.4.1633559619 ; export FACE_MODULES=$FACE
import http from 'http'; import fs from 'fs'; import path from 'path'; import {createRequire} from 'module';
const {chromium} = createRequire(import.meta.url)('playwright'), [dir, pre, out] = process.argv.slice(2), M = path.join(process.env.FACE_MODULES, 'node_modules/@mediapipe/face_mesh');
const fr = fs.readdirSync(dir).filter(f => f.startsWith(pre) && /\.(jpg|png)$/.test(f)).sort();
const PAGE = `<!doctype html><script src="/m/face_mesh.js"></script><script>
const fm=new FaceMesh({locateFile:f=>'/m/'+f});fm.setOptions({maxNumFaces:1,refineLandmarks:true,minDetectionConfidence:.4,minTrackingConfidence:.4});let last;fm.onResults(r=>last=r.multiFaceLandmarks&&r.multiFaceLandmarks[0]);
window.run=async f=>{const i=new Image();i.src='/f/'+f;await i.decode();const W=i.width,H=i.height;last=null;await fm.send({image:i});if(!last)return null;const p=k=>[last[k].x*W,last[k].y*H],d=(a,b)=>Math.hypot(p(a)[0]-p(b)[0],p(a)[1]-p(b)[1]);
const L=p(33),R=p(263),top=p(10),chin=p(152);return {f,W,H,x:(p(1)[0]+p(168)[0])/2/W,y:(L[1]+R[1])/2/H,size:d(10,152)/H,roll:Math.atan2(R[1]-L[1],R[0]-L[0]),mouth:d(13,14)/d(10,152),mx:p(13)[0]/W,my:p(13)[1]/H,open:(d(159,145)/d(33,133)+d(386,374)/d(362,263))/2}};</script>`;
const mime = {js: 'text/javascript', wasm: 'application/wasm', jpg: 'image/jpeg', png: 'image/png'};
const s = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end(PAGE); } const f = u.startsWith('/m/') ? path.join(M, path.basename(u)) : path.join(dir, path.basename(u)); fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', mime[f.split('.').pop()] || 'application/octet-stream'); r.end(d); }); }).listen(0, async () => {
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox']}), p = await b.newPage(); p.on('pageerror', e => console.log('pageerror', e.message)); await p.goto(`http://127.0.0.1:${s.address().port}/`);
  const res = []; for (const f of fr) res.push(await p.evaluate(f => run(f), f)); fs.writeFileSync(out, JSON.stringify(res)); console.log(dir, res.filter(Boolean).length + '/' + fr.length, 'faces'); await b.close(); s.close();
});
