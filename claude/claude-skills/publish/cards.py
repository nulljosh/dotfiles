"""Render a 1600x900 picture card per app and fill in missing tweets. usage: ~/.local/share/xpost-venv/bin/python cards.py [app ...]
Works in ~/.local/share/x-post: media/<app>/s1.jpg (store screenshots), repo/ (screenshots from repos), cards/, tweets.json.
Existing tweet texts in tweets.json are kept; only the picture is redone. Look at cards/sheet*.png before posting."""
import json,os,sys,urllib.request
from playwright.sync_api import sync_playwright
D=os.path.expanduser('~/.local/share/x-post/')
s=lambda a,*n:[f'media/{a}/s{i}.jpg' for i in n]
# app: (name, tagline on card, tweet, background, images, App Store id)
A={
'flamingo':('Flamingo','Every pin on one map.','Flamingo is a searchable map for the next big open world. Every place, mission and collectible has a pin. Unofficial fan project.','#0e7490',s('flamingo',1,3,4),6839451677),
'patois':('Patois','Eighteen languages, short drills.','Patois teaches 18 languages in short drills, at your own pace.','#1d6fb8',['repo/patois1.png','repo/patois2.png','repo/patois3.png'],6783501611),
'kernel':('Kernel','Every chapter in plain words.','Finish a book, remember one idea. Kernel keeps the rest: every chapter in plain words, to read or hear.','#1f2937',['repo/kernel-Library-light.jpg','repo/kernel-Chapter-light.jpg','repo/kernel-Player-light.jpg'],6792376485),
'elah':('Elah','Nine Bibles, offline.','Elah is a Bible you can search, highlight and listen to. Nine translations, all offline.','#1e3a8a',s('elah',1,2,3),6829146794),
'mailbag':('Mailbag','Inbox zero, one button.','Mailbag sorts your inbox into folders with one button. Nothing gets deleted.','#1d4ed8',s('mailbag',1,2),6811141466),
'temida':('Temida','Your court case, in order.','Representing yourself in court? Temida keeps your facts, deadlines, money and files in one place.','#1e2a4a',s('temida',1,2,3),6787857503),
'keyrate':('Keyrate','Find the keys you keep missing.','Keyrate is a typing test that shows you which keys you keep missing.','#111827',s('keyrate',4,1),6830043245),
'tocks':('Tocks','One slider, every time zone.','Tocks finds an hour that works in every city. Slide once and all the clocks move. Alarms and timers too.','#1557d0',s('tocks',1,2,3),6826916379),
'atlin':('Atlin','Homes for rent, best deals first.','Atlin puts homes for rent on a map and shows the best deals first.','#2563eb',s('atlin',1,2,3),6824157219),
'cyllene':('Cyllene','App Store Connect in your pocket.','Cyllene is App Store Connect on your phone. Every app, build and review in one list.','#334155',['repo/cy1.jpg','repo/cy2.jpg','repo/cy3.jpg'],6829353117),
'hamurapi':('Hamurapi','Be king for 10 years.','Be king for 10 years. Buy land, feed your people, hope the rats stay away. A 1968 computer game, redrawn.','#9a3412',s('hamurapi',1,3,4),6819131590),
'sighting':('Sighting','Lost and found for pets.','Lost a pet? Sighting puts them on a map your neighbours can see. No account needed.','#047857',s('sighting',2),6829546358),
'costanza':('Co-Stanza','Poems, no pressure.','Co-Stanza is a place to publish poems. No likes, no ranking, no follower count.','#be123c',s('costanza',1,2),6829546496),
'toroid':('Toroid','The Game of Life, without edges.',"Conway's Game of Life on a board with no edges. Draw a few cells and watch what happens.",'#0369a1',s('toroid',2,3,4),6806324937),
'cartons':('Cartons','Days until it shows up.','Cartons tells you one thing: how many days until your package shows up.','#6b3f1d',s('cartons',1),6825115360),
'doorstock':('Doorstock',"What's on the truck.","Doorstock is for garage door techs: what's on the truck, what's running low and what's booked this week.",'#0f766e',s('doorstock',1,2,3),6791106082),
'scrounger':('Scrounger','Classifieds as one photo grid.','Scrounger turns local classifieds into one photo grid. Search 700 cities.','#3f3f46',['repo/sccrop.png'],6809031662),
'machaon':('Machaon','Track what you take.','Machaon is a private log of what you take, with harm reduction notes on 200+ substances.','#1d4ed8',['repo/ma2.png'],6785764864),
'blackcomb':('Blackcomb','A browser, and nothing else.','Blackcomb is a small, quiet web browser. No account, no tracking, no ads.','#1e293b',s('blackcomb',1,2,3),6809355192),
'melete':('Melete','Ideas worth thinking about.','Most ideas die in a notes app. Post them on Melete, vote on the good ones and talk them over.','#14532d',s('melete',2,4),6785162492),
'davey':('Davey','Describe a screen. It takes shape.','Davey is a design tool where every screen is also text, so you can paste it into a chat or a pull request.','#1e3a8a',s('davey',1,2,3),6794988951),
'gastown':('Gastown','Raise the Steam Clock.','Gastown is a small colony game set in Vancouver. Gather, build, raise the Steam Clock.','#312e81',s('gastown',1,2),6782618198),
'bugle':('Bugle','Every feed, one timeline.','Bugle puts all your news in one timeline and shows how left, center and right covered the same story.','#0b57c2',s('bugle',1,2),6787759999),
'eponym':('Eponym','Where words come from.','Eponym is a dictionary that follows every word back to where it came from.','#44403c',s('eponym',1,2,3),6794988021),
'pan':('Pan','Type an equation, watch it draw.','Pan is a graphing calculator. Type an equation, watch it draw.','#0c4a6e',s('pan',1),6794988370),
'talli':('Talli','Your BC benefits, counted.','On BC disability or income assistance? Talli shows when your money lands and how much.','#1e40af',s('talli',1,2),6782366555),
'airwell':('Airwell','A quiet minute for your breath.','Airwell is a breathing app where the circle is the timer. Nothing to count.','#0f2942',s('airwell',1,2,3),6810806058),
'echo':('Echo','Say it once, read it back.','Echo turns speech into text on your phone. Nothing gets uploaded.','#0369a1',['repo/echo-crop1.jpg','repo/echo-crop3.jpg'],6782604262),
'nimble':('Nimble','Ask anything. Get the answer.','Ask Nimble a question, get one sentence back, with its source.','#a16207',s('nimble',2,3,4),6807858746),
'plain':('Plain','Open a file, type, save.','Plain is a text editor. Open a file, type, save.','#1e3a5f',s('plain',1,3),6809841903),
'coda':('Coda','Name the movie from the line.','Here is the line. Name the movie. Coda keeps score.','#18181b',['repo/coda-crop2.jpg','repo/coda-crop3.jpg'],6804394619),
'epiphany':('Epiphany','Everything in your world.','Epiphany puts your markets, your city and the news on one screen.','#0f3d5e',s('epiphany',1,2,3),6779522175),
# not on the App Store: id 0, and put the icon at cards/<app>-icon.jpg first
'joshuatree':('Joshua Tree','A computer built from scratch.','Joshua Tree is an operating system I wrote from the boot code up. No Linux underneath. It runs on a Raspberry Pi 4, and you can try it in your browser.','#3b4f8f',['repo/joshuatree-windows.png'],0),
'turing':('Turing','Samantha, a small AI that lives on your Mac.','Turing is Samantha, a small AI that lives on your Mac. She opens apps, sets reminders and finds files, and she asks before she sends or deletes anything.','#3a3f4a',['repo/turing-term-c.png'],0),
}
if __name__=='__main__':
    L={r['trackId']:r for r in json.load(urllib.request.urlopen('https://itunes.apple.com/lookup?country=ca&id='+','.join(str(v[5]) for v in A.values())))['results']}
    want=sys.argv[1:] or list(A)
    posts=json.load(open(D+'tweets.json')) if os.path.exists(D+'tweets.json') else {}
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True); pg=b.new_page(viewport={'width':1600,'height':900})
        for a in want:
            n,t,tw,bg,im,i=A[a]; icon=i and L[i]['artworkUrl512']
            ic=D+f'cards/{a}-icon.jpg'
            if not os.path.exists(ic): open(ic,'wb').write(urllib.request.urlopen(icon).read())
            import subprocess
            dims=[int(x.split()[-1]) for x in subprocess.run(['sips','-g','pixelWidth','-g','pixelHeight',D+im[0]],capture_output=True,text=True).stdout.splitlines() if 'pixel' in x]
            wide=dims[0]>dims[1]
            k=len(im); shots=''.join(f'<img class="{"w" if wide else "p"}" src="file://{D}{x}">' for x in im)
            html=f'''<meta charset=utf8><style>*{{margin:0;box-sizing:border-box}}body{{width:1600px;height:900px;background:linear-gradient(155deg,color-mix(in srgb,{bg} 82%,white),{bg} 45%,color-mix(in srgb,{bg} 70%,black));font-family:-apple-system,system-ui;color:#fff;display:flex;align-items:center;overflow:hidden}}
.l{{width:{510 if k>2 or wide else 660}px;padding-left:80px;flex:none}}.l img{{width:132px;height:132px;border-radius:30px;box-shadow:0 8px 28px #0005}}h1{{font-size:{84 if len(n)<9 else 70}px;letter-spacing:-2.5px;margin-top:34px;line-height:1}}p{{font-size:37px;line-height:1.25;margin-top:20px;opacity:.88;font-weight:450}}
.r{{flex:1;display:flex;gap:28px;justify-content:center;align-items:center;padding:0 56px 0 40px}}.p{{height:{628 if k>2 else 770}px;border-radius:38px;box-shadow:0 22px 60px #0007,0 0 0 7px #0b0b0d}}.w{{width:960px;border-radius:16px;box-shadow:0 22px 60px #0007}}</style>
<div class=l><img src="file://{ic}"><h1>{n}</h1><p>{t}</p></div><div class=r>{shots}</div>'''
            open(D+'card.html','w').write(html); pg.goto('file://'+D+'card.html'); pg.wait_for_load_state('load'); pg.screenshot(path=D+f'cards/{a}.jpg',type='jpeg',quality=90)
            posts[a]=dict(text=posts.get(a,{}).get('text') or f'{tw}\n\nhttps://{a}.jaybulb.com',image=D+f'cards/{a}.jpg'); print(a,len(posts[a]['text']))
        b.close()
    json.dump(posts,open(D+'tweets.json','w'),ensure_ascii=False,indent=1)
    # overview sheets to look at before posting
    al=sorted(posts)
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',headless=True); pg=b.new_page(viewport={'width':1500,'height':1130})
        for g in range(0,len(al),12):
            open(D+'sheet.html','w').write('<body style="margin:0;background:#222;display:grid;grid-template-columns:repeat(3,500px)">'+''.join(f'<img width=500 src="file://{posts[x]["image"]}">' for x in al[g:g+12])); pg.goto('file://'+D+'sheet.html'); pg.wait_for_load_state('load'); pg.screenshot(path=D+f'cards/sheet{g//12}.png')
        b.close()
