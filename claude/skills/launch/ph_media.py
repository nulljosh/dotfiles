#!/usr/bin/env python3
"""Attach logo + gallery in PH's Media dialog by fetching each image in-page and setting the file inputs, then Save media. usage: ph_media.py <app> (dialog must be open or a Logo/Add images button visible)."""
import os,sys,time,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ph_submit as ph
from ph_apps import APPS
# ponytail: one line with try/catch; the old multi-line JS silently never ran (2026-11-29)
JS="(async function(){try{var d=document.querySelector('[role=dialog],dialog');var f=[...d.querySelectorAll('input[type=file]')][%d];var r=await fetch(%s);var b=await r.blob();var dt=new DataTransfer();dt.items.add(new File([b],'img.png',{type:b.type||'image/png'}));f.files=dt.files;f.dispatchEvent(new Event('change',{bubbles:true}));window.__phm='ok '+b.size}catch(e){window.__phm='err '+e}})();1"
def attach(app):
    a=APPS[app]
    if ph.js("document.querySelector('[role=dialog] input[type=file],dialog input[type=file]')?1:0") in (0,'0','0.0',None):
        for t in ['Add images','Edit media','Logo']:
            if ph.click(t,False)=='ok': break
        for _ in range(30):
            time.sleep(1)
            if ph.js("document.querySelector('[role=dialog] input[type=file],dialog input[type=file]')?1:0") in (1,'1','1.0'): break
    assert ph.js("document.querySelector('[role=dialog] input[type=file],dialog input[type=file]')?1:0") not in (0,'0','0.0',None),'media dialog never opened: click Add images and rerun'
    for i,u in [(0,a['logo'])]+[(1,g) for g in a['gallery']]:
        # GitHub's raw host answers a browser with 429 after a few pictures (2026-12-28); the CDN mirror does not
        u=re.sub(r'^https://raw\.githubusercontent\.com/([^/]+/[^/]+)/main/',r'https://cdn.jsdelivr.net/gh/\1@main/',u)
        ph.js("window.__phm=''"); ph.js(JS%(i,json.dumps(u)))
        for _ in range(20):
            time.sleep(1); s=ph.js("window.__phm")
            if s: break
        print(' file',i,s); time.sleep(6)
    ph.click('Save media'); time.sleep(4)
    print(' status',ph.js("(document.body.innerText.match(/Before you launch[\\s\\S]{0,220}/)||[''])[0].replace(/\\n/g,' ')"))
if __name__=='__main__': attach(sys.argv[1])
