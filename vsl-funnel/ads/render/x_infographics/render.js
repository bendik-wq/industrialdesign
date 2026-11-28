const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
for(const l of fs.readFileSync('list.txt','utf8').trim().split('\n')){const [n,w,h]=l.split(' ');
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:1.5});await p.goto('file://'+process.cwd()+'/'+n+'.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:n+'.png'});await p.close();}
await b.close()})()
