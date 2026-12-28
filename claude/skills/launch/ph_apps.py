import re,os
R=next(p for p in (os.path.expanduser('~/Documents/Code/'),os.path.expanduser('~/Documents/Josh/Code/')) if os.path.isdir(p))   # Mac mini, iMac
def sections(path):
    return open(R+path).read()
mb=sections('mailbag/launch/producthunt.md')
def msec(h):
    return re.split(r'\n## ',mb.split('## '+h,1)[1].split('\n',1)[1])[0].strip()
aw=sections('airwell/launch/producthunt.md')
aw_c=aw.split('First comment (maker story):\n',1)[1].split('\n\nPricing line:')[0].strip()
RAW='https://raw.githubusercontent.com/nulljosh/'
APPS={
'mailbag':dict(name='Mailbag',tagline=msec('Tagline (<=60)'),desc=msec('Description (<=260)'),
  url='https://mailbag.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/mailbag',
  logo=RAW+'mailbag/main/brand/icon-1024.png',gallery=['https://mailbag.jaybulb.com/og.png'],
  cats=['Email clients','Productivity'],tags=['Productivity','Tech','Email'],pricing='free',
  comment=msec('First comment (maker story)'),date='Oct 29'),
'airwell':dict(name='Airwell',tagline='A quiet minute for your breath.',desc="Four guided breathing patterns and a circle that expands and contracts on your behalf. No account, no download, no timer running out on you. Pick a pattern, breathe with it. That's the whole product.",
  url='https://airwell.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/airwell',
  logo='https://airwell.jaybulb.com/apple-touch-icon.png',gallery=['https://airwell.jaybulb.com/og.png'],
  cats=['Meditation apps','Productivity'],tags=['Health & Fitness','Productivity','Tech'],pricing='free_options',
  comment=aw_c,date='Oct 30'),
'atlin':dict(name='Atlin',tagline='Homes for rent or sale, ranked by deal',desc='Type a city. Atlin shows what is for rent or for sale there, scores each home against the typical price for its size and puts the best deals first. Every price in the local currency, every label in your language. Web, iPhone and Mac.',
  url='https://atlin.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/atlin',
  logo=RAW+'atlin/main/brand/icon-1024.png',gallery=['https://atlin.jaybulb.com/og.png'],
  cats=['Real estate software','Productivity'],tags=['Tech','Productivity','Real Estate'],pricing='free',
  comment="Hi, I'm Josh, I built Atlin. Renting in Vancouver meant a dozen tabs and no sense of whether a price was fair.\n\nSo Atlin does one thing: you type a city, it pulls what is for rent or for sale, and scores each home against the typical price for its size. The best deals sit at the top. It works for any place on earth, with prices in the local currency, square feet or metres per country, and labels in your language.\n\nThere is a web app, an iPhone and Mac app, and a terminal version. Listings come from public sources, so coverage is thinner in some cities than others, and I would like to hear where it misses.\n\nHappy to answer anything.",date='Nov 2'),
'cartons':dict(name='Cartons',tagline='Days until each package arrives',desc='Paste a UPS tracking number or the whole link from a shipping email. Cartons reads the status straight from UPS and puts a countdown to delivery next to each package. No account, no ads, no server. Your list syncs through iCloud.',
  url='https://cartons.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/cartons',
  logo='https://cartons.jaybulb.com/icon.png',gallery=['https://cartons.jaybulb.com/og.jpg'],
  cats=['Productivity'],tags=['Productivity','Tech','Shopping'],pricing='free_options',
  comment="Hi, I'm Josh, I built Cartons. I only ever want one answer about a package: how many days until it shows up.\n\nSo Cartons shows exactly that. Paste a UPS tracking number, or the whole link from a shipping email, and it reads the status from UPS and puts a countdown next to the package. It also shows the last scan, the service and where it is headed, and it sends a notification when a package moves.\n\nThere is no account and no server. Your list stays on your phone and syncs through iCloud. It reads UPS only for now. The web app is free to try, and the iPhone, iPad and Mac app is $0.99 once.\n\nHappy to answer anything.",date='Nov 3'),
'hamurapi':dict(name='Hamurapi',tagline='Be king for 10 years. Feed your people.',desc='The 1968 game Hamurabi, redrawn. You get 100 people, 1,000 acres and a barn of grain, and ten years to rule. Buy land, feed your people, plant. Then the rats, the harvest and the sickness decide how it went. Plays in a browser, free.',
  url='https://hamurapi.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/labs/tree/main/hamurapi',
  logo=RAW+'labs/main/hamurapi/brand/icon-1024.png',gallery=['https://hamurapi.jaybulb.com/og.png'],
  cats=['Games'],tags=['Games','Tech','Retro'],pricing='free_options',
  comment="Hi, I'm Josh, I built Hamurapi. In 1968 Doug Dyment wrote Hamurabi, a text game where you rule an old city for ten years. I wanted to see it.\n\nSo every number is on screen as something you can see: houses for people, plots for land, sacks for grain. A good harvest makes the crowd cheer, rats run at the barn, and people you starve leave as ghosts whose graves stay. Between harvests ten small story events happen, each with two choices.\n\nThere is a new game with three levels, the classic 1968 game with nothing added, and a daily game where everyone gets the same luck so you can compare grades. The web game is free. The iPhone and Mac apps are free for the first week after Apple approves them, then $0.99 once.\n\nHappy to answer anything.",date='Nov 5'),
'vancouvervice':dict(name='Vancouver Vice',tagline='A GTA-style game set in Vancouver',desc='A third person, GTA-style game set in Vancouver and Victoria. Steal a car on Granville, lose the cops on the Burrard Bridge, and watch the stars climb. Play in your browser, or grab the Mac, Windows or Linux app.',
  url='https://vancouvervice.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/vancouvervice',
  logo='https://vancouvervice.jaybulb.com/icon.png',gallery=['https://vancouvervice.jaybulb.com/img/key-art.png'],
  cats=['Games'],tags=['Games','Tech','Gaming'],pricing='free',
  comment="Hi, I'm Josh, I built Vancouver Vice. Rent is four grand and it rains nine months a year, so I made a game about it.\n\nIt is a third person, GTA-style game set in the real city. The Unreal build streams Google's 3D scan of Vancouver, so you start outside the actual Apple Store on Georgia. You can play as Joshua downtown, Ben in Kits or Alexandre in Victoria and switch any time. Your family gets pulled in along the way.\n\nThe browser version runs on a phone or a computer, and there are builds for Mac, Windows and Linux on GitHub. It is a joke about the city I live in, made with real love for it.\n\nHappy to answer anything.",date='Nov 6'),
}

# 2026-10-30 backfill: one a week, PH caps scheduling at 30 days out
sg=sections('sighting/launch/producthunt.md')
APPS.update({
'sighting':dict(name='Sighting',tagline='A lost and found board for pets, no account.',
  desc=sg.split('Description (233): ',1)[1].split('\n',1)[0],
  url='https://sighting.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/sighting',
  logo=RAW+'sighting/main/brand/icon-1024.png',gallery=[RAW+'sighting/main/launch/gallery/01-web.png'],
  cats=['Pets','Social Networking'],tags=['Pets','Tech','Open Source'],pricing='free',
  comment=sg.split('## First comment\n',1)[1].strip(),date='Nov 13'),
'blackcomb':dict(name='Blackcomb',tagline='A WebKit browser with nothing in the way',
  desc='A WebKit browser for Mac, iPhone and iPad. Tabs, a start page, a reading list it can read aloud, per-site rules, and a floating window on Mac. History stays on your device. Free.',
  url='https://blackcomb.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/blackcomb',
  logo=RAW+'blackcomb/main/brand/icon-1024.png',gallery=[RAW+'blackcomb/main/launch/gallery/00-live.png'],
  cats=['Browsers','Productivity'],tags=['Productivity','Mac','Tech'],pricing='free',
  comment="Hi, I'm Josh, I built Blackcomb. It's named for the mountain above Whistler.\n\nI wanted a browser that is just WebKit with nothing in the way: address bar, tabs, back, forward. Then a few things I actually use. A start page with your reading list. Saved articles you can read offline or have read aloud. Per-site rules for scripts, images, dark mode and zoom. And on Mac, a floating window that stays on top while you work.\n\nHistory and bookmarks never leave your device, private tabs record nothing, and a tracker blocker is built in. The landing page is the browser itself, so you can try it right there. Free.\n\nHappy to answer anything.",date='Nov 20'),
'turing':dict(name='Turing',tagline='Samantha, a small private AI that does things for you',
  desc='Samantha is a small, private AI that lives on your computer. Say one sentence and she uses websites and apps, finds files, sets reminders, draws and answers in six languages. She asks before anything changes. Mac, Windows, Linux and Android. Open source.',
  url='https://turing.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/turing',
  logo=RAW+'turing/main/brand/icon-1024.png',gallery=[RAW+'turing/main/launch/gallery/00-live.png'],
  cats=['AI assistants','Mac'],tags=['Artificial Intelligence','Mac','Open Source'],pricing='free',
  comment="Hi, I'm Josh. Turing is where I build small language models, and Samantha is the first one.\n\nShe is tiny on purpose, so she runs on your own computer with nothing sent anywhere. Say one sentence, like \"open python.org, click Downloads and tell me the latest version\", and she shows her plan, waits for one yes and does it. She has 208 tools: apps, files, notes, reminders, mail, math, pictures. She answers in six languages. Anything that writes, sends or deletes asks you first.\n\nShe now runs on Mac, Windows, Linux and Android, in three sizes, the smallest in 500 MB of memory. You can talk to her right on the page before you download anything, and there is a picture book that explains how she works. Free and open source, with the weights on Hugging Face.\n\nHappy to answer anything about the training.",date='Nov 27'),
})

# 2026-11-26: costanza, keyrate, elah. Copy comes from each launch/producthunt.md; dates are Joshua's to pick, so none here.
def kit(app,head):
    if not os.path.exists(R+app+'/launch/producthunt.md'): return ''   # not cloned on this Mac
    t=sections(app+'/launch/producthunt.md')
    return re.split(r'\n\n[A-Z][^\n]*:\n',t.split(head+'\n',1)[1]+'\n\nEnd:\n')[0].strip()
APPS.update({
'costanza':dict(name='Co-Stanza',tagline=kit('costanza','Tagline (<=60 chars):'),desc=kit('costanza','Description (<=260 chars):'),
  url='https://costanza.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/costanza',
  logo=RAW+'costanza/main/brand/icon-1024.png',gallery=[RAW+'costanza/main/launch/gallery/00-live.png'],
  cats=['Writing tools','Social networks'],tags=['Writing','Social Media','iOS'],pricing='free',
  comment=kit('costanza','First comment (maker story):'),date=''),
'keyrate':dict(name='Keyrate',tagline=kit('keyrate','Tagline (<=60 chars):'),desc=kit('keyrate','Description (<=260 chars):'),
  url='https://keyrate.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/keyrate',
  logo=RAW+'keyrate/main/apple/Keyrate/Assets.xcassets/Keyrate.appiconset/ios-1024.png',gallery=[RAW+'keyrate/main/launch/gallery/00-live.png'],
  cats=['Typing','Productivity'],tags=['Productivity','Education','Web App'],pricing='free',
  comment=kit('keyrate','First comment (maker story):'),date=''),
'elah':dict(name='Elah',tagline=kit('elah','Tagline (<=60 chars):'),desc=kit('elah','Description (<=260 chars):'),
  url='https://elah.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/elah',
  logo=RAW+'elah/main/brand/icon-1024.png',gallery=[RAW+'elah/main/launch/gallery/00-live.png'],
  cats=['Books','Productivity'],tags=['Books','iOS','Mac'],pricing='free',
  comment=kit('elah','First comment (maker story):'),date=''),
})

# 2026-11-26: seven small web apps, kits written by one Haiku. labs ones live under labs/main/<app>/, numen and ergot are own repos.
_WEB={'dream':('labs',['Artificial Intelligence','Wellness']),'homeqi':('labs',['Lifestyle','Real Estate']),'numen':(None,['Math','Productivity']),
 'stormy':(None,['Weather','Lifestyle']),'fieldbook':('labs',['Education','Science']),'hormuz':('labs',['News','Finance']),'ergot':(None,['Science','Education'])}
for _a,(_repo,_cats) in _WEB.items():
    _top=kit(_a,'Topics (3):').replace('\n',' ').split(',')
    _raw=RAW+(('labs/main/'+_a) if _repo else (_a+'/main'))
    APPS[_a]=dict(name=kit(_a,'Name (<=40 chars):'),tagline=kit(_a,'Tagline (<=60 chars):'),desc=kit(_a,'Description (<=260 chars):'),
      url='https://%s.jaybulb.com/?ref=ph'%_a,github=('https://github.com/nulljosh/labs/tree/main/'+_a) if _repo else 'https://github.com/nulljosh/'+_a,
      logo=_raw+'/brand/icon-1024.png',gallery=[_raw+'/launch/gallery/00-live.png'],
      cats=_cats,tags=[t.strip() for t in _top][:3],pricing='free',comment=kit(_a,'First comment (maker story):'),date='')

# 2026-11-26: big projects, own repos. Logos for joshemon and mirage rendered from icon.svg.
for _a,_cats in {'duke':['Games','Artificial Intelligence'],'joshemon':['Games','Retro'],'mirage':['Games','Indie Games'],'trippy':['Developer Tools','GitHub']}.items():
    _top=kit(_a,'Topics (3):').replace('\n',' ').split(',')
    APPS[_a]=dict(name=kit(_a,'Name (<=40 chars):'),tagline=kit(_a,'Tagline (<=60 chars):'),desc=kit(_a,'Description (<=260 chars):'),
      url='https://%s.jaybulb.com/?ref=ph'%_a,github='https://github.com/nulljosh/'+_a,
      logo=RAW+_a+'/main/brand/icon-1024.png',gallery=[RAW+_a+'/main/launch/gallery/00-live.png'],
      cats=_cats,tags=[t.strip() for t in _top][:3],pricing='free',comment=kit(_a,'First comment (maker story):'),date='')

# 2026-11-29: temida. Its kit uses plain headings, so read them directly.
import os
_t=sections('temida/launch/producthunt.md')
APPS['temida']=dict(name='Temida',tagline='Keep your own court case organized, without a lawyer',
  desc=re.search(r'Description \(\d+\): (.*)',_t).group(1).strip(),
  url='https://temida.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/temida',
  logo=RAW+'temida/main/brand/icon-1024.png',gallery=[RAW+'temida/main/launch/gallery/01-hero.png'],
  cats=['Legal tech','Productivity'],tags=['Productivity','Tech','Legal'],pricing='free',
  comment=_t.split('## First comment',1)[1].strip(),date='')

# 2026-12-13: jmux, own repo.
APPS['jmux']=dict(name='jmux',tagline=kit('jmux','Tagline (<=60 chars):'),desc=kit('jmux','Description (<=260 chars):'),
  url='https://jmux.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/jmux',
  logo=RAW+'jmux/main/site/brand/icon-ios-1024.png',
  gallery=[RAW+'jmux/main/launch/gallery/'+g for g in ['01-hero.png','02-iphone.png','03-tasks.png','04-simulator.png','05-vault.png']],
  cats=['Terminals','Developer Tools'],tags=['Developer Tools','Mac','Open Source'],pricing='free',
  comment=kit('jmux','First comment (maker story):'),date='Dec 14')

# 2026-12-15: flamingo, own repo. Launched at 10.0.
APPS['flamingo']=dict(name='Flamingo',tagline=kit('flamingo','Tagline (<=60 chars):'),desc=kit('flamingo','Description (<=260 chars):'),
  url='https://flamingo.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/flamingo',
  logo=RAW+'flamingo/main/apple/Flamingo/Assets.xcassets/AppIcon.appiconset/icon-1024.png',
  gallery=[RAW+'flamingo/main/launch/gallery/'+g for g in ['01-map.png','02-hundred.png','03-together.png','04-search.png','05-phone.png']],
  cats=['Games','Maps and GPS'],tags=['Games','Maps','Open Source'],pricing='free',
  comment=kit('flamingo','First comment (maker story):'),date='Dec 16')

# 2026-12-28: Ho Ho Horde, the one live app that had no page
_h='https://raw.githubusercontent.com/nulljosh/hohohorde/6f88cde8770af97a6341ea6a4e7eca9440ecbed6/'
APPS['hohohorde']=dict(name='Ho Ho Horde',tagline='Light twelve houses before midnight on Christmas Eve',
  desc='A Christmas survivors game made out of all my other games. Your weapons fire by themselves, you choose where to stand, and behind every door is fifteen seconds of a different game. Free, in your browser or on iPhone.',
  url='https://hohohorde.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/hohohorde',
  logo=_h+'launch/icon-1024.png',gallery=[_h+'docs/steam/shot_%d.png'%i for i in range(1,7)],
  cats=['Games'],tags=['Games','Open Source','Indie Games'],pricing='free',date='Dec 29',
  comment="Hi, I'm Josh. I made this out of all my other games. It is Christmas Eve in Gastown and every window is dark. Light twelve houses before midnight, and behind each door is fifteen seconds of something else I've built: bricks, snake, a 1968 kingdom game and more. The whole game is one C file with no libraries. It runs in your browser with nothing to install. Tell me which door you liked best.")

# 2026-12-28: finishes the old "Noema" draft under its new name
eg=sections('ergot/launch/producthunt.md')
def esec(h): return eg.split('\n'+h,1)[1].split('\n',1)[1].split('\n\n',1)[0].strip() if h!='First comment' else eg.split('First comment (maker story):\n',1)[1].split('\n\nPricing line:')[0].strip()
APPS['ergot']=dict(name='Ergot',tagline=esec('Tagline'),desc=esec('Description'),
  url='https://ergot.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/ergot',
  logo=RAW+'ergot/main/brand/icon-1024.png',gallery=[RAW+'ergot/main/launch/gallery/0%d-site.png'%i for i in (1,2,3)],
  cats=['Education','Science'],tags=['Education','Open Source','Science'],pricing='free',
  comment=esec('First comment'),date='Jan 6')

# 2026-12-28: finishes the old "Weather" draft under its new name
st=sections('stormy/launch/producthunt.md')
def ssec(h): return st.split('\n'+h,1)[1].split('\n',1)[1].split('\n\n',1)[0].strip()
APPS['stormy']=dict(name='Stormy',tagline=ssec('Tagline'),desc=ssec('Description'),
  url='https://stormy.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/stormy',
  logo=RAW+'stormy/main/brand/icon-1024.png',gallery=[RAW+'stormy/main/launch/gallery/0%d-forecast.png'%i for i in (1,2,3)],
  cats=['Weather','Productivity'],tags=['Weather','Productivity','Web App'],pricing='free',
  comment=st.split('First comment (maker story):\n',1)[1].split('\n\nPricing line:')[0].strip(),date='Jan 7')

# 2026-12-28: the two games
APPS['lantern-jack']=dict(name='Lantern Jack',tagline='Survive ten minutes, beat the boss, let the sun out',
  desc='A small survivors game. You move, your weapons fire on their own and the crowd keeps growing. Three fields, five heroes, seven weapons that can evolve. Free in the browser and on Mac, Windows and Linux. No ads, no account.',
  url='https://lanternjack.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/lantern-jack',
  logo=RAW+'lantern-jack/main/docs/brand/icon-1024.png',gallery=[RAW+'lantern-jack/main/'+p for p in ('site/img/field.png','site/img/marsh.png','docs/brand/social.png')],
  cats=['Games'],tags=['Games','Indie Games','Open Source'],pricing='free',
  comment="Hi, I'm Josh. Lantern Jack is a small survivors game. You only steer, your weapons do the firing, and a run lasts ten minutes.\n\nPick one of five heroes and fight through the Field, the Marsh or the Orchard. Get a weapon to level 5 while you own its partner and it can evolve. Then face the boss.\n\nThe first time you press Play there is a one minute lesson. It works with keys, a game pad or a finger. It was inspired by Alex Sagherian and it is open source under Apache 2.0.\n\nTell me which hero you win with, and where it feels too easy or too hard.",date='Jan 8')
APPS['ringtails']=dict(name='Ringtails',tagline="A party game for 1 to 8 in somebody else's house",
  desc='Run, jump and shove through quick games, back to back, until one of you is dancing on the podium. 1 to 8 players as a raccoon, a penguin, a duck and more. Keyboard, gamepads or phone. Bots fill empty seats. Free in the browser, nothing to install.',
  url='https://ringtails.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/ringtails',
  logo=RAW+'ringtails/main/godot/assets/ios_icon.png',gallery=[RAW+'ringtails/main/'+p for p in ('docs/ringtails.jpg','launch/gallery/rumble.jpg','launch/gallery/snacks.jpg','launch/gallery/hero.jpg')],
  cats=['Games'],tags=['Games','Indie Games','Web App'],pricing='free',
  comment="Hi, I'm Josh. Ringtails is a party game for the couch: eight animals, a house that isn't theirs, and a string of quick games like Table Rumble, Crumbly Floor and Mop Spin.\n\nBetween games you all run down a hallway with three doors, and the door with the most animals at it picks what comes next. Knocked out? You can still throw pies.\n\nEverybody plays at once, on a keyboard, gamepads or a phone held sideways, and bots take the empty seats. It is free and runs in the browser.\n\nTell me which game your group asks for twice.",date='Jan 12')

APPS['bedtime']=dict(name='Bedtime',tagline='Run the house until everyone is asleep',
  desc="A small pixel game. Your daughter is the moon in Friday's play, she tells you on Monday, and there is no moon suit. Three kids, two tiny dogs and about thirteen hours a day, five days. Free in your browser.",
  url='https://bedtime.jaybulb.com/?ref=ph',github='https://github.com/nulljosh/bedtime',
  logo=RAW+'bedtime/main/docs/icon.png',gallery=[RAW+'bedtime/main/'+p for p in ('site/og.png','launch/gallery/01-play.png','launch/gallery/02-play.png','launch/gallery/03-play.png')],
  cats=['Games'],tags=['Games','Indie Games','Web App'],pricing='free',
  comment="Hi, I'm Josh. Bedtime is a small game about running a house. Tap a place or a child and you run there. Yellow bubbles are errands, white bubbles are children, and the children do not care about the yellow ones.\n\nFive days, each with something new: a school run, the dog, rain, a power cut, and then the play. The code draws every pixel itself and there are no libraries. It is free, open source and plays in the browser.\n\nTell me which day got you.",date='Jan 13')
