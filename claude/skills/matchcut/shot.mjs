#!/usr/bin/env node
// Photographs a live web app for a film: node shot.mjs DIR name URL [--dark] [--js "code"] [--wait 1500] [--zoom 1.5]
// Writes DIR/shots/name.png (1920x1080) and name-tall.png (1080x1920, the phone layout). A fresh, signed-out browser each time.
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import os from 'node:os'
const [dir,name,url]=process.argv.slice(2),arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1]},dark=process.argv.includes('--dark'),wait=ms=>new Promise(r=>setTimeout(r,ms))
fs.mkdirSync(dir+'/shots',{recursive:true});const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'mc-')),ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--remote-debugging-port=0','--user-data-dir='+tmp,'--hide-scrollbars','--no-first-run','--force-color-profile=srgb','about:blank'],{stdio:['ignore','ignore','pipe']})
const s=new WebSocket(await new Promise(r=>{let b='';ch.stderr.on('data',d=>{b+=d;const m=b.match(/ws:\/\/\S+/);m&&r(m[0])})}));await new Promise(r=>s.onopen=r);let id=0;const w=new Map();s.onmessage=e=>{const m=JSON.parse(e.data);if(w.has(m.id)){const [a,b]=w.get(m.id);w.delete(m.id);m.error?b(new Error(m.error.message)):a(m.result)}}
const raw=(method,params={},sessionId)=>new Promise((a,b)=>{w.set(++id,[a,b]);s.send(JSON.stringify({id,method,params,sessionId}))})
try{for(const tall of [false,true]){
 const {targetId}=await raw('Target.createTarget',{url:'about:blank'}),{sessionId}=await raw('Target.attachToTarget',{targetId,flatten:true}),c=(m,p)=>raw(m,p,sessionId),z=tall?+arg('tallzoom',2.5):+arg('zoom',1.5)
 await c('Page.enable');await c('Emulation.setDeviceMetricsOverride',{width:Math.round((tall?1080:1920)/z),height:Math.round((tall?1920:1080)/z),deviceScaleFactor:z,mobile:false});await c('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:dark?'dark':'light'}]})
 await c('Page.navigate',{url});await wait(+arg('load',2500));const js=arg('js');if(js){const r=await c('Runtime.evaluate',{expression:`(async()=>{${js}})()`,awaitPromise:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description);await wait(+arg('wait',1500))}
 const f=`${dir}/shots/${name}${tall?'-tall':''}.png`;fs.writeFileSync(f,Buffer.from((await c('Page.captureScreenshot',{format:'png'})).data,'base64'));console.log(f)}
}finally{s.close();ch.kill();setTimeout(()=>fs.rmSync(tmp,{recursive:true,force:true}),500)}
