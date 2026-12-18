#!/usr/bin/env python3
"""Post, check and delete @nulljosh1 tweets through Joshua's signed-in Safari. One tab of its own, no API key.

usage: safari.py tab                       open the job tab in his window (or find it)
       safari.py list                      posts on the live profile
       safari.py post FILE.json [app ...]  {"app": {"text": "...", "image": "/abs/card.jpg"}}; skips what is live
       safari.py backup ID [ID ...]        save a thread's text (his posts within 5 s of ID); prints what delete would remove
       safari.py delete ID [ID ...]        delete backed-up threads, last reply first

Log and backups: ~/.local/share/x-post/log.json. It stops at the first surprise, so read the last line and rerun.
x.com draws nothing in a hidden tab, so the job tab comes to the front of its window while this runs."""
import base64, json, os, subprocess, sys, tempfile, time, urllib.parse
ME = "nulljosh1"
DIR = os.path.expanduser("~/.local/share/x-post"); os.makedirs(DIR, exist_ok=True)
LOG = DIR + "/log.json"
log = json.load(open(LOG)) if os.path.exists(LOG) else {}
for k in ("posted", "deleted", "backup"): log.setdefault(k, {})
def save(): json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)

FIND = '''on run argv
tell application "Safari"
repeat with w in windows
repeat with t in tabs of w
try
if (URL of t) starts with "https://x.com" then
if (do JavaScript "window.name" in t) is "claude-x-job" then
%s
end if
end if
end try
end repeat
end repeat
end tell
return "NOTAB"
end run'''
def osa(script, *a):
    r = subprocess.run(["osascript", "-e", script, *a], capture_output=True, text=True, timeout=90)
    if r.returncode: sys.exit("osascript: " + r.stderr.strip())
    return r.stdout.rstrip("\n")
def js(code):
    """Run a function body in the job tab. Goes through a file, so a picture fits."""
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
        f.write("(function(){try{return JSON.stringify((function(){%s})())}catch(e){return JSON.stringify({err:String(e)})}})()" % code)
    try: r = osa(FIND % "return (do JavaScript (read POSIX file (item 1 of argv) as «class utf8») in t)", f.name)
    finally: os.unlink(f.name)
    if r == "NOTAB": return {"err": "no job tab"}
    return json.loads(r) if r and r != "missing value" else None
def front(): return osa(FIND % 'if current tab of w is not t then set current tab of w to t\nreturn "ok"')
def wait(code, n=40):
    for k in range(n):
        if k == 5: front()
        v = js(code)
        if v and not (isinstance(v, dict) and v.get("err")): return v
        time.sleep(.6)
def go(url): js("setTimeout(function(){location.href=%s},50);return 1" % json.dumps(url)); time.sleep(3)
def fresh():
    """The job tab can get stuck on a blank page; a new one loads fine."""
    osa(FIND % 'set w2 to make new tab at end of tabs of w with properties {URL:"https://x.com/%s"}\nclose t\nset current tab of w to last tab of w\ndelay 6\ndo JavaScript "window.name=\'claude-x-job\'" in last tab of w\nreturn "ok"' % ME)
def tab():
    if js("return 1") == 1: front(); return
    osa('''tell application "Safari"
if (count of windows) is 0 then make new document
tell front window to set current tab to (make new tab at end of tabs with properties {URL:"https://x.com/%s"})
delay 5
do JavaScript "window.name='claude-x-job'" in current tab of front window
end tell''' % ME)
    if js("return 1") != 1: sys.exit("could not open the job tab")

ARTS = """return [].slice.call(document.querySelectorAll('article')).map(function(a){var t=a.querySelector('time'),l=t&&t.closest('a'),x=a.querySelector('[data-testid=tweetText]');
return {l:l?l.getAttribute('href'):'',t:x?x.innerText:'',pic:!!a.querySelector('[data-testid=tweetPhoto],[data-testid=videoPlayer]')}}).filter(function(o){return o.l.toLowerCase().indexOf('/%s/status/')==0})""" % ME
def arts(): return wait("var r=(function(){%s})();return r.length?r:null" % ARTS) or []
def tid(link): return link.split("/")[3]
def profile(pages=1, again=True):
    go("https://x.com/" + ME); time.sleep(2); got = {}; end = 0
    for _ in range(pages):
        for o in arts(): got[tid(o["l"])] = o
        y = js("var y=scrollY;window.scrollBy(0,900);return [y,scrollY]"); time.sleep(1)
        if y and y[0] == y[1] and got: end += 1
        if end > 3: break   # really at the bottom
    if not got and again: fresh(); return profile(pages, False)
    if not got: sys.exit("profile did not load; signed out?")
    return got

BOX = "var b=document.querySelector('[data-testid=tweetTextarea_0]'),p=document.querySelector('[data-testid=tweetButton]');"
def post(app, text, image, live):
    if app in log["posted"]: print("skip", app, log["posted"][app]); return
    if not image or not os.path.exists(image): sys.exit(f"{app}: no picture")
    for i, o in live.items():
        if o["t"][:40] == text[:40]:
            log["posted"][app] = f"https://x.com/{ME}/status/{i}"; save(); print("already live", app); return
    go("https://x.com/intent/post?text=" + urllib.parse.quote(text, safe=""))
    got = wait(BOX + "return b&&p&&b.innerText.length>20?b.innerText:null")
    if not got:   # stuck tab: nothing typed or sent yet, so a retry is safe
        fresh(); go("https://x.com/intent/post?text=" + urllib.parse.quote(text, safe=""))
        got = wait(BOX + "return b&&p&&b.innerText.length>20?b.innerText:null")
    if not got or got.split() != text.split(): sys.exit(f"{app}: composer has {got!r}")
    data = base64.b64encode(open(image, "rb").read()).decode()
    kind = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "gif": "image/gif"}[image.rsplit(".", 1)[1].lower()]
    r = js("""var i=document.querySelector('[role=dialog] input[data-testid=fileInput]')||document.querySelector('input[data-testid=fileInput]');if(!i)return 'no file input';
var s=atob('%s'),u=new Uint8Array(s.length);for(var k=0;k<s.length;k++)u[k]=s.charCodeAt(k);
var d=new DataTransfer();d.items.add(new File([u],'%s',{type:'%s'}));i.files=d.files;i.dispatchEvent(new Event('change',{bubbles:true}));return 'ok'""" % (data, os.path.basename(image), kind))
    if r != "ok": sys.exit(f"{app}: picture not attached: {r}")
    if not wait(BOX + "var a=document.querySelector('[data-testid=attachments]');return a&&a.querySelector('img,video')&&p&&!p.disabled&&p.getAttribute('aria-disabled')!='true'?1:null", 50):
        sys.exit(f"{app}: picture never finished uploading")
    time.sleep(2); js(BOX + "p.click();return 1")
    r = wait("var o=document.querySelector('[data-testid=toast]');if(!o)return null;var a=o.querySelector('a');return {t:o.innerText,l:a?a.getAttribute('href'):''}", 40)
    if not r or "/status/" not in r["l"]: sys.exit(f"{app}: X did not confirm it: {r}. Check the profile before rerunning.")
    log["posted"][app] = "https://x.com" + r["l"]; save(); print("posted", app, log["posted"][app], flush=True)

def ms(i): return int(i) >> 22   # tweet ids carry their time
def backup(head):
    go(f"https://x.com/{ME}/status/{head}"); time.sleep(2); got = {}
    for _ in range(4):
        for o in arts():
            if abs(ms(tid(o["l"])) - ms(head)) < 5000: got[tid(o["l"])] = o["t"]
        js("window.scrollBy(0,700);return 1"); time.sleep(1)
    if head not in got: sys.exit(f"{head} did not load")
    log["backup"][head] = got; save()
    for i, t in sorted(got.items()): print(head, i, t[:90].replace("\n", " "))
def delete(i):
    if i in log["deleted"]: return
    go(f"https://x.com/{ME}/status/{i}")
    a = "var a=[].slice.call(document.querySelectorAll('article')).filter(function(a){var t=a.querySelector('time');return t&&t.closest('a')&&t.closest('a').getAttribute('href').split('/')[3]=='%s'})[0];" % i
    ready = a + "return a&&a.querySelector('[data-testid=caret]')?1:null"
    if not wait(ready):   # another tab came to the front, or X was slow: load it once more
        fresh(); go(f"https://x.com/{ME}/status/{i}")
        if not wait(ready): sys.exit("cannot open " + i)
    js(a + "a.querySelector('[data-testid=caret]').click();return 1")
    if not wait("var m=[].slice.call(document.querySelectorAll('[role=menuitem]')).filter(function(e){return e.innerText.trim()=='Delete'})[0];if(!m)return null;m.click();return 1", 12): sys.exit("no Delete in the menu for " + i)
    if not wait("var b=document.querySelector('[data-testid=confirmationSheetConfirm]');if(!b||b.innerText.trim()!='Delete')return null;b.click();return 1", 12): sys.exit("no confirm for " + i)
    r = wait("var o=document.querySelector('[data-testid=toast]');return o?o.innerText:null", 15)
    if not r or "deleted" not in r: sys.exit(f"{i}: no 'deleted' message ({r!r}); check it by hand")
    log["deleted"][i] = time.strftime("%Y-%m-%d"); save(); print("deleted", i, flush=True); time.sleep(4)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    tab()
    if a[0] == "list":
        for i, o in profile(80).items(): print(i, "pic" if o["pic"] else "---", o["t"][:100].replace("\n", " "))
    elif a[0] == "post":
        P = json.load(open(a[1]))
        old = {i for h in log["backup"].values() for i in h} | set(log["deleted"])   # stale ones don't count as live
        live = {i: o for i, o in profile(3).items() if i not in old}                 # one look is enough: the log covers this run
        for app in a[2:] or P:
            if app in log["posted"]: print("skip", app); continue
            post(app, P[app]["text"], P[app].get("image"), live); time.sleep(15)
    elif a[0] == "backup": [backup(h) for h in a[1:]]
    elif a[0] == "delete":
        for h in a[1:]:
            if h not in log["backup"]: sys.exit(f"back {h} up first")
            for i in sorted(log["backup"][h], key=int, reverse=True): delete(i)
