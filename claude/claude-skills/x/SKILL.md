---
name: x
description: Joshua's X/Twitter (@nulljosh1) — list his posts, post apps with a picture card and website link, delete and repost stale tweets (old names, old prices, no picture), all through the signed-in Safari tab with safari.py. Use for /x, /twitter, "tweet", "post on X", "fix the tweets", "refresh stale posts", "my X stats". For X, Product Hunt and Reddit together use /publish.
---

# /x

Handle: **@nulljosh1**, signed in to Safari on Dad's Mac. Tool: `python3 -u ~/.claude/skills/x/safari.py` (run it with no arguments for usage). Run it in the background; one run at a time.

## What a tweet looks like (Joshua, 2026-12-18)
- **Short.** One or two plain sentences on what the app does, about 120 characters. No thread.
- **Always a picture:** the 16:9 card from `/publish` (`cards.py`), or a GIF. Four raw phone screenshots get cropped badly.
- **Link the website** (`https://<app>.jaybulb.com`), not the App Store.
- **No prices.** Every app is going free with a 3-day trial, then Pro, and old prices go stale in the feed.
- Use the app's current name, from its website title. The App Store still says Notate (Echo), Plaintxt (Plain), Quotestreak (Coda), Conics (Pan), Thinkpond (Melete) and Curbfind (Scrounger); Joshua calls those the old names. Crop them out of screenshots, and leave out private numbers.
- Pace: all of them in a day when he says so, 15 s apart (the script does this). Free accounts get 50 posts and 200 replies a day, split into half-hour windows. Otherwise 2 a day, hours apart: posts from one account compete with each other.
- Never the same text twice.

## Style (how indie developers post, researched 2026-12-18)
- First line says the annoyance or what it does. Blank line. One more line. Link last, in the post itself: newer data shows no real penalty for links.
- Change the shape from post to post. Shapes that fit: "X is a [plain thing] that [one thing]." / "[What bugged me]. X does [one thing]." / "[App] now does [new thing]."
- Only use "I" stories that are true and written down somewhere (his launch kits). Never make one up.
- Small updates after a launch count as posts too. With few followers, useful replies to other people matter more than launches.
- None of this is proven for tiny accounts. After 10 posts, compare views and drop the weakest shape.

## Run
1. `safari.py list`: what is live, and which posts have no picture.
2. `safari.py post FILE.json [app ...]` (the current set is `~/.local/share/x-post/tweets.json`): `{"app": {"text": "...", "image": "/abs/card.jpg"}}`. It skips apps already in the log or on the profile.
3. Stale post? Post the new one first, then `backup ID` (read what it lists), then `delete ID`. X can't edit old posts. Ask before deleting anything he didn't call stale.
4. The script records every link in `~/.local/share/x-post/log.json`, and that is the record. For a single app, also put `Post: <url> (YYYY-MM-DD)` in its `launch/x.md`. Skip that after a bulk run: 30 pushes would start 30 builds.

## Good to know
- If he still sees deleted tweets, open the exact links signed in and run `list` (it scrolls to the bottom). If they're gone there, his phone app is showing its cache: force-quit it.
- A blank x.com page (no title, no articles) is a stuck tab, not a block: a new tab loaded fine 2 minutes later on 2026-12-18. The script opens a fresh one by itself.
- Opening another tab in the same window hides the job tab, and X stops loading. Leave Safari alone while a run is going.
- Auto mode can block a bulk post or delete. Don't split it up to get around that: show him the command and ask.
- **x.com draws nothing in a hidden tab.** The page stays blank and looks signed out. The script brings its own tab to the front of his one window. Never open extra windows.
- It stops at the first surprise. Read the last line, check the profile, then rerun; the log keeps it from posting twice.
- Attaching a picture hides the link's preview card, so the card carries the name and the line.
- Public check without signing in: `https://cdn.syndication.twimg.com/tweet-result?id=<id>&token=a`. "Forbidden" there doesn't mean deleted.
- Never type his password. `post.py` (API) has no keys in Keychain and `xpost.py` (headless Chrome) isn't signed in. The keys in joshuatree's GitHub secrets are the release bot's: never use them here.

## Product Hunt via X
PH's "Sign in with X" goes to /duplicate-account because his PH account is email-based. Never click "create a new account".
