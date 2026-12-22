#!/usr/bin/env python3
"""Replace a Product Hunt product logo from a local PNG, through the signed-in Safari (background tab, no prompts).
usage: ph_logo.py <slug>=<icon.png> ...   512x512 PNG. Reloads each page afterwards and prints OK only if the logo changed."""
import base64,os,subprocess,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ph_submit as ph
LOGO="((document.querySelector('img[alt=preview]')||{}).src||'').split('?')[0]"
def tab(url):
    subprocess.run(['osascript','-e','tell application "Safari"\nif (count of windows) is 0 then make new document\ntell front window to make new tab at end of tabs with properties {URL:"%s"}\nend tell'%url],capture_output=True); time.sleep(8)
def ready(slug,n=25):
    for _ in range(n):
        r=ph.js("location.pathname.indexOf('/%s/edit')>0&&document.querySelectorAll('input[type=file]').length>1?%s||'none':''"%(slug,LOGO))
        if r: return r
        time.sleep(1)
def one(slug,path):
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); old=ready(slug)
    if not old: print('FAIL',slug,'page did not load',flush=True); return
    b=base64.b64encode(open(path,'rb').read()).decode()
    for i in range(0,len(b),60000): ph.js("window.__b=%s'%s';1"%('' if i==0 else 'window.__b+',b[i:i+60000]))
    ph.js("(function(){var s=atob(window.__b),u=new Uint8Array(s.length);for(var k=0;k<s.length;k++)u[k]=s.charCodeAt(k);var i=[...document.querySelectorAll('input[type=file]')].find(x=>!x.multiple),d=new DataTransfer();d.items.add(new File([u],'%s-icon.png',{type:'image/png'}));i.files=d.files;i.dispatchEvent(new Event('change',{bubbles:true}));return 1})()"%slug)
    new=old
    for _ in range(25):
        time.sleep(1); new=ph.js(LOGO)
        if new and new!=old and new.startswith('https://ph-files'): break
    else: print('FAIL',slug,'upload did not finish',old,new,flush=True); return
    ph.js("[...document.querySelectorAll('button')].find(b=>/Save changes/.test(b.innerText)).click();1"); time.sleep(5)
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); got=ready(slug)
    print('OK  ' if got==new else 'CHECK',slug,got,flush=True)
if __name__=='__main__':
    if ph.js('1') in (None,'','NO PH TAB'): tab('https://www.producthunt.com/my/products')
    for a in sys.argv[1:]: one(*a.split('=',1))
