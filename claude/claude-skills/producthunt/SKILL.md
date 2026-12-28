---
name: producthunt
description: Joshua's Product Hunt (maker @nulljosh1) — help him sign in, read his products and launches (votes, comments, launch dates, which apps have no launch), and prepare launches from an app's launch/producthunt.md (fill the form, he clicks Schedule/Submit). Use for /producthunt, /ph, "product hunt login", "launch on product hunt", "PH stats", or "which apps aren't on PH".
---

# /producthunt

Joshua uses Safari. Open background tabs only (see /reddit for the osascript line), read them by tab id, and close them afterwards.

## Sign in (help, never type)
- Maker profile: **@nulljosh1** (same handle as his X account).
- Product Hunt sign-in is social or email: **Continue with Apple** is the one he uses (2026-12-13), then X (@nulljosh1). An email code goes to his inbox. https://www.producthunt.com/login in a background tab.
- Cloudflare "Just a moment…" is a browser check. Let it finish in Safari; curl and headless can't pass it.
- Record which sign-in worked (not credentials) in `~/Documents/Josh/App Store/STATE.md`.

## Read
- API (headless): `python3 ~/Documents/Josh/Code/dotfiles/claude/skills/launch/producthunt.py list` with the Keychain item `producthunt-api` (a personal developer token from producthunt.com/v2/oauth/applications; Joshua makes it once while signed in, then `security add-generic-password -s producthunt-api -a nulljosh1 -w`, which prompts for it).
- No token: `https://www.producthunt.com/my/products` in a background tab → `get_page_text`. Slugs never change on rename (see the launch skill).

## Launch
- Copy: `<app>/launch/producthunt.md` (name, tagline ≤60, description ≤260, topics, pricing, first comment). Check that the pricing line matches GTM.md before using it.
- If the product page already exists, launch from it (no duplicate product).
- New launch, checked 2026-12-13 with jmux:
  1. Test the download as a stranger gets it: quarantine flag on, then `spctl -a -vv -t exec <app>` must say `accepted`. jmux's did not, so it was notarized first (`jmux/scripts/notarize.sh`).
  2. Push the logo and gallery images to GitHub. Add the app to `launch/ph_apps.py`, with `date=''`.
  3. `cd ~/Documents/Josh/Code/dotfiles/claude/skills/launch && python3 -c "import ph_submit as p; p.run('<app>')"` fills the draft and stops. One script on the tab at a time. It takes a few minutes, so run it in the background.
  4. Read the draft back: first comment whole, GitHub link there, role is "I made this", "All 7 required items done".
     If it stops at "media dialog never opened" (2026-12-15), the draft is kept: click Add images, run `ph_media.py <app>`, then do the links, price, tags and comment steps. Don't start a second draft.
  5. There is no launch-now. The earliest date is tomorrow, 12:01 a.m. PT, and it can be moved later. Set `date` to the tile's text (`Dec 14`), then `p.finish('<app>')`.
  6. "Add product categories" only shows up after scheduling. The driver doesn't fill it.
- Audit with `ph_audit.py <slug>...`, fix stale pages with `ph_fix.py`, and read the launch skill's 2026-11-26 lessons first (pricing can blank, logo prompt hangs, 8s waits).
- **Stop before Schedule/Submit** unless Joshua has told you to launch this app. Scheduled is not live: say which one it is. Afterwards add `Post: <url> (date)` to producthunt.md, commit and push, and close the Product Hunt tabs.

## Sweep for stale pages (2026-12-18)
All 32 live App Store apps are on Product Hunt, so the usual job is fixing pages, not launching. Slugs keep the first name: voxprint=Echo, bookrank=Kernel, curvely=Pan, inkpress=Bugle, quotestreak=Coda, plaintxt-2=Plain, wordroot=Eponym, lexly=Patois, sparkjar=Melete, nyc-survive=Gastown, blockframe=Davey, curbfind=Scrounger, healstack=Machaon, horula=Tocks, hermes-8=Cyllene, flamingo-7=Flamingo, vancouver-vice=Crimecouver.
1. `ph_audit.py <slug>...` (launch skill) reads each edit page. It only reads, and it works in a background tab.
2. Compare name, text and price with the App Store (`itunes.apple.com/lookup?id=`) and the live site. Look for old names, "no subscription", "$0.99 once" and a blank price.
3. Put the fixes in `REN` and `PRICING` in `ph_fix.py`, run it, then **read every page back**. A save can leave the price blank.
- Clicking a price that is already selected blanks it on save (Joshua Tree and Turing, 2026-12-18). `ph_fix.py` now clicks only when it differs. Read back anyway.
- Joshua Tree (`joshua-tree`) and Turing (`turing-3`) are on here as well, though not on the App Store.
- Leave prices out of the text. One tab in his one window, never a new window.

## Refresh a live listing (2026-12-15, Temida)
- Logos go stale with every icon change: `ph_logo.py <slug>=<512px png>` uploads through the file field and reloads to confirm.
- There are two copies: the product page (`/products/<slug>/edit`) and the launch post (`/posts/<slug>/edit`, where link previews come from). Update both.
- Setting the file inputs from the page works (fetch from raw.githubusercontent.com, then a DataTransfer). Use the commit hash in the URL: `main` can serve an old 404 for minutes.
- Add gallery pictures one at a time. Several at once land in the order they finish, so the biggest ends up last.
- Background Safari tabs almost stop their timers. Drive each step with its own osascript call instead of one long loop in the page.
- On the post, Save media, then Save changes. The media panel can stay on screen after it has saved; the header says "Changes saved". Never touch Delete launch.
- Pricing showed blank after a save: click Free again and save once more.
- Whole refresh in two commands (Talli, 2026-12-22), run from `dotfiles/claude/skills/launch`: `ph_logo.py <slug>=<512.png>` then `ph_gallery.py <slug> 1.png 2.png ...` for the product, and `ph_gallery.py --launch <launch slug> <logo.png> 1.png 2.png ...` for the launch post. The launch slug is in `/products/<slug>/launches/<launch slug>` and can differ (talli-2 has talli-3).
- Never press "Paste a URL" in a background tab: it opens a prompt that blocks the page. Close that tab and open a new one.
- On the launch post the tagline is `input[name=tagline]`, the description a textarea. The page title lags behind a save for a while.
- The first comment goes stale too: open its menu, press Edit comment, select all, wait a second, then paste.
- No headless editing (2026-12-22): curl gets a 403 and the API can't write. Joshua doesn't want to see it, so open one window, minimize it at once, do every change in one batch, read it back, close it and say what was saved. The page's GitHub link is `input[name=githubUrl]`; `ph_fix.py` doesn't set it. `/posts/<slug>/edit` can answer 403 (Talli): then only the product page can be changed.
- The pinned comment (Crimecouver, 2026-12-25): fire pointer events on `[data-test=comment-menu-button]`, click `[data-test=comment-edit-button]`, call `el.editor.commands.setContent(html, true)` on the `.ProseMirror` holding the old text, then click `[data-test=update-submit-button]`. The launch post's own fields are `input[name=name]`, `input[name=tagline]`, `textarea[name=description]`, saved with `[data-test=record-editor-save]`.
- Older launches (Airwell, 2026-12-28): the pinned comment is on the forum thread `/p/<slug>/<slug>`, not the product page. If the menu stays shut, `click()` the button, wait 2 s, focus it and send keydown Enter, then edit, set and save in the same script.
