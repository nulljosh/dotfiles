#!/usr/bin/env python3
"""Replace a Product Hunt gallery with local pictures, in order, in the signed-in Safari. Old ones go only after every new one is up.
usage: ph_pics.py <slug> <edit url> <png>..."""
import base64, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph_submit as ph
N = "document.querySelectorAll('[data-test=gallery-media-remove]').length"
SRC = "[...document.querySelectorAll('[data-test^=gallery-media-] img')].map(i=>i.src.split('?')[0].slice(-14)).join(',')"
def n():
    r = ph.js(N); return int(float(r)) if r else 0
slug, url, pics = sys.argv[1], sys.argv[2], sys.argv[3:]
ph.nav(url); time.sleep(6); before = n(); print('before', before, ph.js(SRC), flush=True)
for k, p in enumerate(pics):
    b = base64.b64encode(open(p, 'rb').read()).decode()
    for i in range(0, len(b), 60000): ph.js("window.__b=%s'%s';1" % ('' if i == 0 else 'window.__b+', b[i:i+60000]))
    print(ph.js("(function(){var s=atob(window.__b),u=new Uint8Array(s.length);for(var k=0;k<s.length;k++)u[k]=s.charCodeAt(k);var i=[...document.querySelectorAll('input[type=file]')].filter(x=>x.multiple).pop();if(!i)return 'no gallery input';var d=new DataTransfer();d.items.add(new File([u],'%s',{type:'image/png'}));i.files=d.files;i.dispatchEvent(new Event('change',{bubbles:true}));return 'sent '+u.length})()" % os.path.basename(p)), flush=True)
    for _ in range(30):
        time.sleep(1)
        if n() == before + k + 1: break
    else: sys.exit('upload %s did not finish, nothing removed or saved: %s' % (p, n()))
for _ in range(before): ph.js("document.querySelector('[data-test=gallery-media-remove]').click();1"); time.sleep(1.5)
if n() != len(pics): sys.exit('kept %s, not saving' % n())
ph.js("(document.querySelector('[data-test=product-edit-submit]')||[...document.querySelectorAll('button')].find(b=>/Save changes/.test(b.innerText))).click();1"); time.sleep(6)
ph.nav(url); time.sleep(6); print('saved', n(), ph.js(SRC), flush=True)
