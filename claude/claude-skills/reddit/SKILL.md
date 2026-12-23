---
name: reddit
description: Joshua's Reddit — help him sign in (find the account, reset or social sign-in, never type passwords), read his account (karma, age, posts, comments, which subs allow promo), post launch drafts or an all-apps roundup, and check the post survived the spam filter. Use for /reddit, "post on reddit", "reddit login", "my karma", "which subreddits", or posting an app's launch/reddit/*.md drafts.
---

# /reddit

Joshua uses Safari. Work headless where you can. When a page is needed, open it as a **background tab** (`osascript -e 'tell application "Safari" to tell front window to make new tab at end of tabs with properties {URL:"…"}'`), read it by explicit tab id (`mcp__safari__tabs_list` then `get_page_text`/`javascript` with `tab`), and close your tabs when done.

## Sign in (help, never type)
- Account: **u/LongAnimator189**, made 2024-06, 3 karma (2026-12-18). Sign in with Continue with Apple. u/nulljosh doesn't exist.
- r/macapps: promo goes in the monthly App Pile thread in its Problem, Comparison, Pricing format, one per developer per 30 days. Get about 10 karma without links first.
- Rules: `/about/rules.json` returns HTML on old.reddit. Read the sidebar (`/r/<sub>/about.json`, `description`) and `/r/<sub>/about/sticky.json`.
- Order: (1) iPhone/Mac Passwords app, search "reddit"; on Dad's Mac (Ventura) `open "x-apple.systempreferences:com.apple.Passwords-Settings.extension"`. (2) "Continue with Google/Apple" on reddit.com/login if the account was made that way. (3) Reset: open https://www.reddit.com/password in a background tab; Joshua enters the username/email and the link goes to his inbox.
- Once signed in, old.reddit.com shares the session.
- Record the confirmed username, and whether login is Google, Apple or password (never the password), in `~/Documents/Josh/App Store/STATE.md`.

## Read (once signed in)
In a background tab: `fetch('/user/<name>/about.json').then(r=>r.json())` → karma and account age. `/user/<name>/submitted.json` → posts with score and comments. For each launch draft, check the sub's rules at `/r/<sub>/about/rules.json` and the pinned self-promo thread.

## Answer comments (bot.py)
- `python3 ~/.claude/skills/reddit/bot.py` finds unanswered comments on his posts (last 30 days) and drafts replies in his voice, from the post and the linked public repo's README and `docs/guide.md`. Nothing is posted.
- Show him the drafts. `bot.py post [id ...]` sends them, 15 seconds apart. Edit text in `~/.local/share/reddit-bot/drafts.json`.
- Check each draft against his earlier replies in the thread and the app's code. If an earlier reply was wrong, say so in the new one (2026-12-18: jmux and node_modules).
- To show him a reply, open its thread on old.reddit.com (`<post link><comment id>/?context=3`), not GitHub.
- "No reply" with a missing fact: look it up in the app's code, write the reply into the drafts file, then post it.
- The bot only knows the post and one linked repo, so pricing and privacy questions on the 32-app post always come back blank. Pricing: read In-App Purchases on the live store page. Privacy: `<app>/web/privacy.html`.
- Keep replies to one to three short sentences and answer in the commenter's language, with an English translation for Joshua (2026-12-23).
- After posting, check through `/comments/<post id>.json`; `/api/info.json` fails in Safari.
- Anything about price or money: ask Joshua or check the live store first, never old notes, and show him the text before posting (2026-12-19: a reply wrongly said most apps are free).
- Nothing to say back: upvote with `/api/vote` (`id`, `dir=1`, `uh`). Fix a posted reply with `/api/editusertext`, `thing_id=t1_<id>`.
- bot.py reads only the inbox, so it misses questions asked under another commenter. Also read the full thread (`/comments/<id>.json`). Safari needs a window open first: with none, `make new document` with the old.reddit.com inbox URL, wait 8 seconds, keep its window id, and close that window when done.
- Match the commenter's energy: a snarky comment gets a short self-aware joke back, never an argument (Joshua, 2026-12-20).
- Needs Safari signed in to old.reddit.com. Run by hand, never on a schedule.

## Post
Posting is fine once Joshua asks for it in chat (2026-12-18). Otherwise draft and stop.

- **Check the gate first.** With 3 karma only r/SideProject (and r/IndieBiz, title tag `[INTRO]`) is open to him:
  | Sub | Gate (read 2026-12-18) |
  |---|---|
  | r/SideProject | none |
  | r/IndieBiz | text post, `[INTRO]` or `[OFFER]` in the title |
  | r/iosapps | 300 karma, one per 30 days, **no AI-written posts**, no games. Below that: App Shelf Megathread |
  | r/macapps | 200 karma and post approval, one per 30 days. Below that: App Pile thread, in his own words |
  | r/apps | bans accounts made to advertise your app. Skip |
- **Many apps = one post, not many.** On 2026-10-19 he posted two apps to r/SideProject the same day and Reddit's filter removed both. The 32-app roundup with one link to his App Store page (2026-12-18) was still up minutes later.
- One app: write it as a story (what annoyed you, what you built, one question at the end), one link last. Drafts: `<app>/launch/reddit/<sub>.md`.
- **Submit** from a background old.reddit.com tab in his one window: synchronous XHR to `/api/submit` with `uh` = the `modhash` from `/api/me.json` (same pattern as `SEND` in bot.py). First check the account name and that no post with that title exists.
- **Then check it survived:** `/comments/<id>.json` → `removed_by_category` must be null. Check again a few hours later. If removed, don't repost; message the mods.
- After posting, answer every comment the same day, then only comment for 2 to 4 weeks before promoting again. That builds the karma the other subs ask for.
- Never the same body twice. At least a few days between posts in one sub. Afterwards write `Post: <url> (YYYY-MM-DD)` on the draft and commit.
- To change a post, `/api/editusertext` with `thing_id=t3_<id>`. Titles can't be edited.
