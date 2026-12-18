---
name: mobbin
description: Compare an app against the best similar apps from their real screens, list the gaps, and loop until the UI is A+. Works without a Mobbin login by pulling App Store screenshots through Apple's public API. Use for /mobbin, "scan mobbin", "compare with similar apps", "what are competitors doing", or a UI gap pass.
---

# /mobbin

Look at what the best apps in the category actually ship, then close the gaps one release at a time until nothing on the
list is left and every screen holds up next to theirs.

## 1. Gather the screens (no login)
Mobbin needs an account and Joshua's login is his step, so do not try it. App Store screenshots are public and show
each app's best screens:

```sh
python3 ~/.claude/skills/mobbin/fetch.py <scratchpad>/comp "App One" "App Two" ...
```

Pick 8 to 12 apps: the direct rivals, the category leader, and one or two indie favourites known for design (for a news
reader: Ground News, Particle, SmartNews, Yahoo News, Flipboard, Feedly, Inoreader, Reeder, NetNewsWire, Unread; for
podcasts: Pocket Casts, Overcast). If Joshua is logged in to Mobbin in Chrome, its flows are a bonus, not a requirement.

**Mac apps:** fetch.py asks for iPhone shots (`entity=software`), which returns games or iOS apps for Mac-only names. For macOS apps query `entity=macSoftware` (same iTunes Search API, `screenshotUrls`, swap the size to `/1200x0w.jpg`) and drop results whose `trackName` isn't the app you meant. Rivals that aren't on the store (cmux, Ghostty, Warp): take the screenshots from their README with `gh api repos/<o>/<r>/readme --jq .download_url`, then curl the `docs/assets` images.

## 2. Read every sheet
Open each `sheet-*.jpg` with Read (fetch.py may instead write one `<app>-N.jpg` per screenshot; read the best 1–2 per app). Note per app what a screen does that ours does not: features, layout, controls,
density, empty states, onboarding, settings. Skip what needs data we cannot have, ads, social networks and paywalls.

## 3. Write the gap matrix
Add a section to the repo's `roadmap.md`: one row per gap with the apps that have it, the size (S, M, L), and status.
Order: what users touch every day first, polish before novelty, on-device over cloud. Each row is one minor version.

## 4. Loop until A+
`/loop` over the matrix. Each tick: build one row on every platform the app ships (apps and web together), QA it with
screenshots in light and dark, put our screen beside the competitor's sheet and fix whatever looks worse (spacing,
type, hierarchy, controls), then bump the minor version, commit, tag, push and deploy. When the matrix is empty, run the
`apple` skill's checks over every screen; the next major ships when both are clean.

## Web-only projects (no App Store entry)
Some projects are a landing page, not an app (e.g. f4lc0n). There's no App Store sheet to fetch, so
compare against Joshua's own A+ landers (plank, keyrate) and 1–2 best-in-class dev-tool landers in the
same space. Write the gap matrix into the repo's own `roadmap.md` as a Landing section, one row per gap.

## Rules
- Our own design system wins over copying: borrow the idea, never the brand, colours or wording.
- No sound from QA (simulator audio plays on the Mac), no account creation, never type Joshua's passwords.
- Report progress in one line per release as you go.

## Native app screenshots (simulators are broken on this Mac)
Photograph both apps on GitHub's Macs: copy turing's `.github/workflows/apps.yml`, `scripts/mac-shots.sh` and `ios/UITests/Shots.swift`
(scripted answers, light and dark, `gh run download <run> -n mac-shots`). Packages that need Swift 6.3 (mlx-swift) need `macos-26`.
Start the "before" run first, it queues 5 to 15 minutes; don't push the branch again until it ends, a push cancels it.

## Headless web screenshots (this Mac)
Web pages: `~/.claude/skills/mobbin/shot.swift` (offscreen WKWebView, occlusion off, non-persistent cache so CSS edits show).
`swiftc -O shot.swift -o <scratch>/shot` (first compile can take ~10 min; later ~25 s), then
`./shot <url> <prefix> <w> <h> <dark 0|1> <maxShots> [mobileUA 1]` → `<prefix>-N.png` per viewport.
Serve the repo with `python3 -m http.server 8765` (masks don't load over file://). Tile shots with Pillow in a scratch venv.
