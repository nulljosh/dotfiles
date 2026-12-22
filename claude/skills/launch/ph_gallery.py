#!/usr/bin/env python3
"""Replace a product page gallery with one current image: add the URL, remove the old tiles, save. usage: ph_gallery.py <slug>... Edit G first."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ph_submit as ph,time,json,sys
G={'inkpress':'https://bugle.jaybulb.com/og.png','quotestreak':'https://raw.githubusercontent.com/nulljosh/labs/main/coda/launch/gallery/00-live.png','lexly':'https://patois.jaybulb.com/assets/og-image.jpg','sparkjar':'https://raw.githubusercontent.com/nulljosh/melete/main/launch/gallery/00-live.png','nyc-survive':'https://gastown.jaybulb.com/og.png','blockframe':'https://icelus.jaybulb.com/og.png','healstack':'https://machaon.jaybulb.com/og.png'}
def tiles(): return int(float(ph.js("document.querySelectorAll('[data-test^=gallery-media-]').length")or 0))-int(float(ph.js("document.querySelectorAll('[data-test=gallery-media-remove]').length")or 0))
def n(): return int(float(ph.js("document.querySelectorAll('[data-test=gallery-media-remove]').length") or 0))
def swap(slug):
    url=G[slug]
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); time.sleep(6)
    before=n()
    r=ph.js("(function(){var bs=[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()=='Paste a URL');bs[bs.length-1].click();return 'c'})()",5)
    if r is None: ph.sysev(url); time.sleep(6)
    else:
        time.sleep(1)
        print(' inline',ph.js("(function(){var i=[...document.querySelectorAll('input')].find(x=>x.placeholder=='https://'&&!x.name);if(!i)i=[...document.querySelectorAll('input')].find(x=>x.placeholder=='https://');if(!i)return 'noinput';Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,%s);i.dispatchEvent(new Event('input',{bubbles:true}));var b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim()=='Add');if(!b)return 'noadd';b.click();return 'added'})()"%json.dumps(url)))
        time.sleep(6)
    after=n()
    if after<=before: print(slug,'ADD FAILED',before,after); return
    for _ in range(before):
        ph.js("document.querySelector('[data-test=gallery-media-remove]').click();1"); time.sleep(1.5)
    final=n()
    ph.js("document.querySelector('[data-test=product-edit-submit]').click();1"); time.sleep(5)
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); time.sleep(6)
    print(slug,'before',before,'after add',after,'kept',final,'saved',n(),ph.js("[...document.querySelectorAll('[data-test^=gallery-media-] img')].map(i=>i.src.split('?')[0].slice(-12)).join(',')"),flush=True)
def add(path,many=True):
    """Through the page's own file field. "Paste a URL" opens a prompt that blocks the tab when it is in the background."""
    import base64
    was=n(); b=base64.b64encode(open(path,'rb').read()).decode()
    for i in range(0,len(b),60000): ph.js("window.__b=%s'%s';1"%('' if i==0 else 'window.__b+',b[i:i+60000]))
    ph.js("(function(){var s=atob(window.__b),u=new Uint8Array(s.length);for(var k=0;k<s.length;k++)u[k]=s.charCodeAt(k);var i=[...document.querySelectorAll('input[type=file]')].find(x=>x.multiple==%s),d=new DataTransfer();d.items.add(new File([u],%s,{type:'image/png'}));i.files=d.files;i.dispatchEvent(new Event('change',{bubbles:true}));return 1})()"%('true' if many else 'false',json.dumps(os.path.basename(path))))
    if not many: time.sleep(10); return True
    for _ in range(25):
        time.sleep(1)
        if n()>was: return True
    return False
def several(slug,paths):
    """The whole gallery, in order. Old pictures go only once every new one is in."""
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); time.sleep(4)
    before=n()
    for f in paths:
        if not add(f): print(slug,'ADD FAILED',f,'nothing saved'); return
    for _ in range(before): ph.js("document.querySelector('[data-test=gallery-media-remove]').click();1"); time.sleep(1)
    ph.js("document.querySelector('[data-test=product-edit-submit]').click();1"); time.sleep(5)
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); time.sleep(4)
    print(slug,'had',before,'now',n(),flush=True)
def launch(slug,logo,paths):
    """The launch post keeps its own logo and gallery. slug is the one in /products/<product>/launches/<slug>."""
    page='https://www.producthunt.com/posts/%s/edit'%slug
    ph.nav(page); time.sleep(4)
    ph.js("[...document.querySelectorAll('button')].find(b=>b.getAttribute('aria-label')=='Edit gallery').click();1"); time.sleep(4)
    before=n(); add(logo,many=False)
    for f in paths:
        if not add(f): print(slug,'ADD FAILED',f,'nothing saved'); return
    for _ in range(before): ph.js("document.querySelector('[data-test=gallery-media-remove]').click();1"); time.sleep(1)
    print(' save media',ph.click('Save media')); time.sleep(5)
    ph.js("document.querySelector('[data-test=record-editor-save]').click();1"); time.sleep(5)
    print(slug,'had',before,'|',ph.js("(document.body.innerText.match(/Changes saved|No changes/)||['not saved'])[0]"))
if __name__=='__main__':
    # ph_gallery.py <slug>... for the pictures in G, or ph_gallery.py <slug> <1.png> <2.png>... for a whole gallery
    # or ph_gallery.py --launch <launch slug> <logo.png> <1.png>...
    if sys.argv[1]=='--launch': launch(sys.argv[2],sys.argv[3],sys.argv[4:])
    elif len(sys.argv)>2 and sys.argv[2].endswith('.png'): several(sys.argv[1],sys.argv[2:])
    else:
        for s in sys.argv[1:]: swap(s)
