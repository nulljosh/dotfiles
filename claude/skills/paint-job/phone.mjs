#!/usr/bin/env node
// Full-page phone screenshot, cut into side-by-side columns so it can be read at once.
//   node phone.mjs <url|built-site-dir> <out.png> [width=390] [--js "code to run first"] [--load ms] [--light]
// Prints the page's scroll width, anything that sticks out sideways, and what --js returned.
import {spawn,execFileSync} from 'node:child_process';import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import os from 'node:os'
const [src,out,w]=process.argv.slice(2),W=/^\d+$/.test(w)?+w:390,arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1]},js=arg('js',''),wait=ms=>new Promise(r=>setTimeout(r,ms))
let url=src,srv
if(fs.existsSync(src)){const T={html:'text/html',js:'text/javascript',mjs:'text/javascript',css:'text/css',svg:'image/svg+xml',png:'image/png',jpg:'image/jpeg',json:'application/json',mp4:'video/mp4',woff2:'font/woff2'}
 srv=http.createServer((q,r)=>{let f=path.join(src,path.normalize(decodeURIComponent(q.url.split('?')[0])));if(!fs.existsSync(f)&&fs.existsSync(f+'.html'))f+='.html';if(!fs.existsSync(f))f=path.join(src,'index.html');else if(fs.statSync(f).isDirectory())f=path.join(f,'index.html')
  r.writeHead(200,{'content-type':T[f.split('.').pop()]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');await new Promise(r=>srv.on('listening',r));url=`http://127.0.0.1:${srv.address().port}/`}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'pj-')),ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--remote-debugging-port=0','--user-data-dir='+tmp,'--hide-scrollbars','--no-first-run','--enable-unsafe-swiftshader','about:blank'],{stdio:['ignore','ignore','pipe']})
const kill=setTimeout(()=>{console.error('timed out');ch.kill();process.exit(1)},90000)
const s=new WebSocket(await new Promise(r=>{let b='';ch.stderr.on('data',d=>{b+=d;const m=b.match(/ws:\/\/\S+/);m&&r(m[0])})}));await new Promise(r=>s.onopen=r);let id=0;const p=new Map();s.onmessage=e=>{const m=JSON.parse(e.data);p.get(m.id)?.(m.result)}
const raw=(method,params={},sessionId)=>new Promise(a=>{p.set(++id,a);s.send(JSON.stringify({id,method,params,sessionId}))})
const {targetId}=await raw('Target.createTarget',{url:'about:blank'}),{sessionId}=await raw('Target.attachToTarget',{targetId,flatten:true}),c=(m,q)=>raw(m,q,sessionId),ev=async x=>(await c('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true})).result.value
await c('Emulation.setDeviceMetricsOverride',{width:W,height:844,deviceScaleFactor:1,mobile:true});await c('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:process.argv.includes('--light')?'light':'dark'}]})
await c('Page.navigate',{url});await wait(+arg('load',3500))
// scroll through once so scroll-in sections and lazy images are there
await ev(`(async()=>{for(let y=0;y<document.documentElement.scrollHeight;y+=600){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,120))}scrollTo({top:0,behavior:'instant'})})()`);await wait(800)
// an app that scrolls inside a wrapper: unwrap it, or the capture is one screen
await ev(`(()=>{if(document.documentElement.scrollHeight>innerHeight+50)return;const e=[...document.querySelectorAll('body *')].filter(e=>e.scrollHeight>e.clientHeight+50&&/auto|scroll/.test(getComputedStyle(e).overflowY)).sort((a,b)=>b.scrollHeight-a.scrollHeight)[0];for(let n=e;n;n=n.parentElement){n.style.height='auto';n.style.maxHeight='none';n.style.overflow='visible';if(getComputedStyle(n).position==='fixed')n.style.position='static'}})()`);await wait(600)
if(js)console.log(await ev(js))
console.log(await ev(`JSON.stringify({scrollWidth:document.documentElement.scrollWidth,sticksOut:[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(e=>e.tagName+'.'+e.getAttribute('class'))})`))
const h=Math.min(await ev('Math.max(document.documentElement.scrollHeight,document.body.scrollHeight)'),16000)
fs.writeFileSync(out,Buffer.from((await c('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:0,y:0,width:W,height:h,scale:1}})).data,'base64'))
clearTimeout(kill);s.close();ch.kill();srv?.close();setTimeout(()=>{fs.rmSync(tmp,{recursive:true,force:true});process.exit()},500)
execFileSync('uv',['run','-q','--with','pillow','python','-c',`
import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w,h=im.size;n=max(1,min(6,round((h/w/1.4)**.5*1.6)));s=h//n+1
o=Image.new('RGB',(w*n+10*(n-1),s),'#888')
for i in range(n): o.paste(im.crop((0,i*s,w,min(h,(i+1)*s))),(i*(w+10),0))
o.save(sys.argv[1])`,out])
console.log(out)
