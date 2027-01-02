#!/usr/bin/env python3
"""Fix stale Product Hunt product pages (name, tagline, URL, description, pricing, logo) in the signed-in Safari. usage: ph_fix.py <slug>... Edit REN and PRICING first."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ph_submit as ph,time,json,subprocess,sys
RAW='https://raw.githubusercontent.com/nulljosh/'
# slug: (name, tagline, site, desc, pricing, logo-or-None)
FREE_OPT='free_options'
PRICING={'voxprint':'free_options','doorstock':'free','bookrank':'free_options','curvely':'free_options','talli-2':'free_options','inkpress':'free_options','quotestreak':'free','wordroot':'free_options','lexly':'free','epiphany-3':'free_options','sparkjar':'free_options','nyc-survive':'free_options','blockframe':'free_options','sidewise-2':'free','toroid':'free_options','plaintxt-2':'free','nimble-answers':'free_options','joshua-tree':'free','curbfind':'free','plank':'free','healstack':'free_options'}
REN={
'horula':dict(name='Tocks',tagline='The iPhone Clock, on every screen you own.',site='https://tocks.jaybulb.com',desc='A clock for your phone, Mac or any browser. World clocks, alarms, a bedtime schedule, a stopwatch, timers and a nightstand mode. Works offline. No account.',logo=RAW+'tocks/main/brand/icon-1024.png'),
'healstack':dict(name='Machaon',tagline='Track what you take, and what it does',site='https://machaon.jaybulb.com',desc='A personal substance tracker and educational wiki. Log doses, browse harm reduction info and track patterns over time. Your data stays yours.',logo=None),
'doorstock':dict(name='Doorstock',tagline='Offline inventory and job tracking for garage door techs',site='https://doorstock.jaybulb.com',desc=None,logo=None),
'inkpress':dict(name='Bugle',tagline='Every feed, one timeline',site='https://bugle.jaybulb.com',desc='An RSS and Atom reader for iPhone, iPad, Mac and the web. Add any blog, paper or Hacker News, and read everything in one timeline, newest first. No account needed.',logo=RAW+'labs/main/bugle/brand/icon-1024.png'),
'quotestreak':dict(name='Coda',tagline='Here is the line. Name the movie.',site='https://coda.jaybulb.com',desc='Name the movie, show, game, song or book from one line. 14,434 lines, a speed round, a daily quote, live duels and seasons.',logo=RAW+'labs/main/coda/brand/icon-1024.png'),
'lexly':dict(name='Patois',tagline='Learn the way people really talk',site='https://patois.jaybulb.com',desc='Short lessons in 18 languages and 110 other courses. Hear it, say it, keep your streak. Free on iPhone, Mac and the web.',logo=RAW+'patois/main/brand/icon-1024.png'),
'sparkjar':dict(name='Melete',tagline='A new idea every morning',site='https://melete.jaybulb.com',desc='A new idea every morning. Vote, see what is already on the App Store, and build the one nobody has. On the web, iPhone and Mac.',logo=RAW+'melete/main/brand/icon-1024.png'),
'nyc-survive':dict(name='Gastown',tagline='Lead a crew through rainy Vancouver',site='https://gastown.jaybulb.com',desc='Lead a small crew through rainy Vancouver. Send them to work, build drills and generators that run on their own, and raise the Gastown Steam Clock. On Mac, iPhone and iPad, and in your browser.',logo=RAW+'gastown/main/brand/icon-1024.png'),
'blockframe':dict(name='Icelus',tagline='Describe a screen. It takes shape.',site='https://icelus.jaybulb.com',desc='A design tool for people and agents. Describe a screen in a sentence and it takes shape on a real canvas. Text underneath, so it pastes anywhere. Free on the web.',logo=RAW+'icelus/main/brand/icon-1024.png'),
'bookrank':dict(name='Kernel',tagline='Turn the books you own into audiobooks',site='https://kernel.jaybulb.com',desc='Add a PDF or EPUB you own and Kernel reads it to you, word for word, lighting up each word as you hear it. It keeps your place and works offline. Short on time? Ask for a summary of each chapter. On the web, iPhone, iPad and Mac.',logo=None),
'curbfind':dict(name='Scrounger',tagline='A faster way to browse local classifieds',site='https://scrounger.jaybulb.com',desc='A faster way to browse Craigslist and local classifieds. Pick a city and search. Free on the web and the App Store.',logo=RAW+'scrounger/main/brand/icon-1024.png'),
'sidewise-2':dict(name='Sidewise',tagline='Retired. Bugle replaced it.',site='https://sidewise.jaybulb.com',desc='Sidewise was retired on October 28, 2026 and removed from sale. Bugle, an RSS reader with every feed in one timeline, replaced it.',logo=None),
}
# 2026-12-18 sweep: store names, no prices in the text (every app is going free with a trial), blank pricing set
REN.update({
'voxprint':dict(name='Echo',tagline='Speech to text that never leaves your device',site='https://echo.jaybulb.com',desc='Whisper transcription that runs entirely on your iPhone, Apple Watch or Mac. It works offline from the first launch, and the word being heard lights up as you talk. Summaries with action items, search across every recording, export as text, Markdown or SRT.',logo=None),
'curvely':dict(name='Pan',tagline='A graphing calculator that stays on your device',site='https://pan.jaybulb.com',desc='Type an equation, watch it draw. Plot several at once, pan and zoom, and watch the math move. No account, no ads, nothing leaves your device. On the web, iPhone and Mac.',logo=None),
'wordroot':dict(name='Eponym',tagline='Look up a word and follow it back to its root',site='https://eponym.jaybulb.com',desc='A dictionary that shows where words come from. Clean definitions plus the full etymology chain, Old English to Latin to Proto-Indo-European. On the web, iPhone and Mac.',logo=None),
'blockframe':dict(name='Davey',tagline='Describe a screen. It takes shape.',site='https://davey.jaybulb.com',desc='A design tool for people and agents. Describe a screen in a sentence and it takes shape on a real canvas. Text underneath, so it pastes anywhere. Free on the web.',logo=None),
'talli-2':dict(name='Talli',tagline='See when your BC benefits land, and how much',site='https://talli.jaybulb.com',desc='For people on BC disability and income assistance. Talli signs in to your own BC Self-Serve account and puts your next payment, paydays, messages and benefit status on one screen. Not affiliated with the Government of British Columbia.',logo=None),
'mailbag':dict(name='Mailbag',tagline='Inbox zero, one button',site='https://mailbag.jaybulb.com/?ref=ph',desc='Press one button and receipts, travel, newsletters, promotions and junk each go to a folder. Mail from people goes to your archive. Nothing is deleted, and you see the list before anything moves. Works with Gmail and iCloud Mail.',logo=None),
'nimble-answers':dict(name='Nimble Answers',tagline='Ask a question. Get one sentence back.',site='https://nimble.jaybulb.com',desc='Nimble skips the ten blue links. Type a question and get one sentence back, with its source. Math, units and graphs work offline on your device. No account, no tracking.',logo=None),
'doorstock':dict(name='Doorstock',tagline='Offline inventory and job tracking for garage door techs',site='https://doorstock.jaybulb.com',desc='Doorstock tracks parts, low-stock alerts and jobs from lead to paid for garage door installers and small trade contractors. No account, no sign-in, no network requests. Everything stays on your device.',logo=None),
})
REN['plaintxt-2']=dict(name='Plain',tagline='A text editor. Open a file, type, save.',site='https://plain.jaybulb.com',desc="Open a file, type, save. That's the whole app. Plain reads and writes text, Markdown and code files in place, with line, word and character counts and light syntax colouring. No account, no tracking.",logo=None)
REN['joshua-tree']=dict(name='Joshua Tree',tagline='A whole computer built from scratch, now on a Raspberry Pi',site='https://joshuatree.jaybulb.com',desc="An operating system written from the boot code up: its own kernel, desktop and apps, with no Linux underneath. Boot it in a browser tab or flash it onto a Raspberry Pi 4, and talk to Samantha, the assistant built in. Open source.",logo=None)
REN['turing-3']=dict(name='Turing',tagline='Samantha, a small private AI that does things for you',site='https://turing.jaybulb.com',desc='Samantha is a small, private AI that lives on your computer. Say one sentence and she uses websites and apps, finds files, sets reminders, draws and answers in six languages. She asks before anything changes. Mac, Windows, Linux and Android. Open source.',logo=None)
PRICING.update({'joshua-tree':'free','turing-3':'free'})
REN['talli-2']=dict(name='Talli',tagline='See your BC disability cheque before it lands',site='https://talli.jaybulb.com',desc='Talli shows people on BC disability and income assistance when the next cheque lands, how much it is, and what they can still earn. It fills in the monthly report and finds missed benefits. Free on the web, iPhone, Mac, Watch, Android and Linux.',logo=None)
PRICING['talli-2']='free'
PRICING.update({'co-stanza':'free','keyrate':'free','elah':'free','temida':'free','mailbag':'free'})
REN['vancouver-vice']=dict(name='Crimecouver',tagline="Welcome to Vancouver. Don't get caught.",site='https://vancouvervice.jaybulb.com/?ref=ph',desc='An open-world crime game set in the real Vancouver, built from its actual street map. Steal a car on Granville, lose the cops on the Burrard Bridge and watch the stars climb. Play in your browser, or get it for Mac, Windows, Linux and Android. Formerly Vancouver Vice.',logo=None)
PRICING['vancouver-vice']='free'
REN['airwell']=dict(name='Airwell',tagline='A quiet minute for your breath.',site='https://airwell.jaybulb.com/?ref=ph',desc='Guided breathing for iPhone, Mac and the web. Box, 4-7-8, Relax, Coherent or your own pattern. A circle sets the pace and a soft tap marks each change. Widget, streaks and 11 languages. No account, and your history stays on your device.',logo=None)
REN['healstack']=dict(name='Comfrey',tagline='Track what you take, and what it does',site='https://comfrey.jaybulb.com/?ref=ph',desc='Log a dose in two taps, look up harm reduction notes, and see how sleep, heart rate and habits move over time. Reflexology maps for feet and hands too. Your data stays yours. Formerly Machaon, which is still its App Store name.',logo=None)
REN['lexly']=dict(name='Patois',tagline='Learn the way people really talk',site='https://patois.jaybulb.com/?ref=ph',desc='Short lessons in 18 languages and 110 other courses. Hear it, say it, keep your streak. On the web, iPhone and Mac.',logo=None)
PRICING.update({'airwell':'free_options','healstack':'free_options','lexly':'free_options'})
REN['hermes-8']=dict(name='Cyllene',tagline='Now part of Trippy',site='https://cyllene.jaybulb.com',desc="Cyllene showed App Store Connect in one Mac window. That is now built into Trippy, which also works through your GitHub issues, fixes red builds and shows what your apps make.",logo=None)
PRICING.update({'hermes-8':'free','jmux-2':'free','flamingo-7':'free','trippy':'free'})
REN['plank']=dict(name='Plank',tagline='A compiled language you can read in an evening',site='https://plank.jaybulb.com',desc='Plank is a small compiled language that reads like Swift and is written in itself. Structs, enums, closures, lists and dicts become a native program on macOS or Linux. It lists every mistake in one run, and can prove promises about whole numbers. Open source.',logo=None)
REN['sparkjar']=dict(name='Flint',tagline='A feed of ideas that writes new ones every day',site='https://flint.jaybulb.com/?ref=ph',desc='New ideas every day. Vote, see what is already on the App Store, and build the one nobody has. On the web, iPhone and Mac.',logo=None)
REN['lexly']=dict(name='Patois',tagline='Learn the way people really talk',site='https://patois.jaybulb.com/?ref=ph',desc='Short lessons in 16 languages and 109 other courses. Hear it, say it, keep your streak. On the web, iPhone and Mac.',logo=None)
REN['toroid']=dict(name='Sockeye',tagline="Conway's Game of Life on a grid that never dies at an edge",site='https://sockeye.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/sockeye',desc="Sockeye is Conway's Game of Life on a wrapping board, so gliders never hit a wall. Draw a pattern, press play, watch four rules do the rest. Web, iPhone, iPad, Mac, and a standalone Apple Watch app. No accounts, no network, no ads.",logo=None)
def set_logo(url):
    r=ph.js("(function(){var bs=[...document.querySelectorAll('button')].filter(b=>b.innerText.trim()=='Paste a URL');bs[0].click();return 'c'})()",5)
    if r is None: ph.sysev(url); time.sleep(5); return 'prompt'
    time.sleep(1)
    return ph.js("(function(){var i=[...document.querySelectorAll('input')].find(x=>x.placeholder=='https://'&&x.name!='websiteUrl');if(!i)return 'noinput';Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(i,%s);i.dispatchEvent(new Event('input',{bubbles:true}));var b=[...document.querySelectorAll('button')].find(x=>x.innerText.trim()=='Add');if(!b)return 'noadd';b.click();return 'added'})()"%json.dumps(url))
def fix(slug):
    ph.nav('https://www.producthunt.com/products/%s/edit'%slug); time.sleep(5)
    if slug in REN:
        d=REN[slug]
        for sel,v in [('input[name=name]',d['name']),('input[name=tagline]',d['tagline']),('input[name=websiteUrl]',d['site']),('textarea[name=description]',d['desc'])]:
            if v is None: continue  # keep current text
            ph.setval(sel,v)
        if d.get('github'): ph.setval('input[name=githubUrl]',d['github'])
    p=PRICING.get(slug)
    if p: ph.js("(function(){var r=document.querySelector('input[name=pricingType][value=%s]');if(!r.checked)r.click();return 1})()"%p)  # re-clicking a set price blanks it
    lg=None
    if slug in REN and REN[slug]['logo']: lg=set_logo(REN[slug]['logo']); time.sleep(3)
    ph.js("[...document.querySelectorAll('button')].find(b=>/Save changes/.test(b.innerText)).click();1"); time.sleep(4)
    print(slug,'logo:',lg,'|',ph.js("document.body.innerText.match(/(Saved|saved|Error|error|required)[^\\n]{0,60}/)&&document.body.innerText.match(/(Saved|saved|Error|error|required)[^\\n]{0,60}/)[0]"),flush=True)
if __name__=='__main__':
    for s in sys.argv[1:]: fix(s)
