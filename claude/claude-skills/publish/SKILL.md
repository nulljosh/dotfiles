---
name: publish
description: Get apps in front of people on X, Product Hunt and Reddit in one run — work out which live App Store apps are missing or stale on each, make a picture card per app, post or refresh, then check every link. Use for /publish, "post all our apps", "post it everywhere", "cross-platform", "promote the new version", "refresh the old posts", or after an app goes live or gets renamed. One channel only: /x, /producthunt, /reddit. App Store state and reviews: /distribution.
---

# /publish [app ...]

No app named = every live App Store app. Each channel's rules are in its own skill; read `/x`, `/producthunt` and `/reddit` before touching that channel.

## 1. Truth
- Live apps: `asc apps list`, then `https://itunes.apple.com/lookup?country=ca&id=<ids>`. No result means not live, so don't post it.
- Names come from the website title, not the store: listings lag behind renames (store says Notate, the app is Echo).
- The lookup has the live description and screenshots. Its price can lag, so use `asc pricing current --app ID`.
- Old drafts (`launch/x.md`, `launch/reddit/`) are often out of date. Check every claim against the store.

## 2. What's missing or stale
- X: `safari.py list`. Product Hunt: `/my/products`, then `ph_audit.py`. Reddit: `/user/<name>/submitted.json`.
- Stale = old name, old price, dead link, a feature that's gone, or no picture.

## 3. Cards and copy
- `cards.py` here renders one 1600x900 card per app (icon, name, one line, real screenshots) with headless Chrome: `~/.local/share/xpost-venv/bin/python cards.py [app ...]`. The table in it holds each app's line, tweet, colour and screenshots. Screenshots, cards and `tweets.json` live in `~/.local/share/x-post/`.
- **Look at every card before posting.** Seen on 2026-12-18: Patois shots said "Lexly", Kernel's site preview said "Bookrank", Cyllene's showed a list of rejections. Leave out screens with money or health numbers.
- Short and plain, website link, no prices.

## 4. Post
1. **X**: new post with its card, then back up and delete the stale one.
2. **Product Hunt**: fix stale pages. Launch only what isn't there; the earliest slot is tomorrow.
3. **Reddit**: one post. Several apps means one roundup, never one post each.

Work in **one Safari window with tabs**, headless where possible. Run X, Product Hunt and Reddit in separate tabs; they don't get in each other's way, but X needs to be the front tab.

## 5. Check and report
- Open each new link, check the picture is there, and check Reddit didn't remove the post.
- Links: X is logged in `~/.local/share/x-post/log.json`. Add a `Post: <url> (date)` line to an app's launch files only when you post that app by itself.
- Report in one or two lines: what's up on each channel, what's left and why.

## Rules
- Posting needs Joshua's ask in this chat. "Do all of them" covers the whole run.
- If he changes the format mid-run, stop the job first, then redo what already went out.
- Deleting: only posts he called stale, always backed up first.
- Icons: the store's icon can lag too. Before making a card, put the app's `brand/icon-1024.png` at `~/.local/share/x-post/cards/<app>-icon.jpg`; `cards.py` keeps it. Product Hunt logos: `ph_logo.py <slug>=<icon.png>` (launch skill), background tab, no prompts.
- Website previews: check `og:image` on every site in the same run (missing, relative URL, old name in the picture). `cards/<app>.jpg` scaled to 1200x675 and cropped to 1200x630 works. Add `?v=2` so old copies aren't reused. Before deploying, compare the live page with the repo: a push deploys nothing on most sites, and main can hold work that isn't meant to be live (Kernel's server change waits for App Review, see its handoff).
- Old store names: never offer to rename several at once. One submission a week (`apple-release` gate), and the new name rides on the next real update. Short names are usually taken; a name plus one word works (Nimble Answers, Pan Graphing).
- Apps with no store page (Joshua Tree, Turing) count too: "all our apps" means them as well, so offer them. In `cards.py` give them id 0 and save the icon from `jaybulb.com/images/apps/<app>.webp` as `cards/<app>-icon.jpg`. Plain `python3` has no playwright; use `~/.local/share/xpost-venv/bin/python`.
