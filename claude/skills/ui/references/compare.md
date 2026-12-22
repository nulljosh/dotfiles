# Compare with the best similar apps

Look at what the best apps in the category actually ship, then close the gaps one release at a time until nothing on the list is left and every screen holds up next to theirs.

## 1. Gather the screens (no login)
Mobbin needs an account and Joshua's login is his step, so do not try it. App Store screenshots are public and show each app's best screens:

```sh
python3 ~/.claude/skills/ui/fetch.py <scratchpad>/comp "App One" "App Two" ...
```

Pick 8 to 12 apps: the direct rivals, the category leader, and one or two indie favourites known for design (for a news reader: Ground News, Particle, SmartNews, Yahoo News, Flipboard, Feedly, Inoreader, Reeder, NetNewsWire, Unread; for podcasts: Pocket Casts, Overcast). If Joshua is logged in to Mobbin in Chrome, its flows are a bonus, not a requirement. Mobbin's results page and `?query=` links ignore the search term: type in the search box and read the dropdown, don't press Enter.

**Mac apps:** fetch.py asks for iPhone shots (`entity=software`), which returns games or iOS apps for Mac-only names. For macOS apps query `entity=macSoftware` (same iTunes Search API, `screenshotUrls`, swap the size to `/1200x0w.jpg`) and drop results whose `trackName` isn't the app you meant. Rivals that aren't on the store (cmux, Ghostty, Warp): take the screenshots from their README with `gh api repos/<o>/<r>/readme --jq .download_url`, then curl the `docs/assets` images.

**Landing pages (no app):** compare against Joshua's own A+ landers (plank, keyrate) and one or two best-in-class landers in the same space.

## 2. Read every sheet
Open each `sheet-*.jpg` with Read (fetch.py may instead write one `<app>-N.jpg` per screenshot; read the best 1 or 2 per app). Note what a screen does that ours does not: features, layout, controls, density, empty states, onboarding, settings. Skip what needs data we cannot have, ads, social networks and paywalls.

## 3. Write the gap matrix
Add a section to the repo's roadmap (`docs/roadmap.md` or wherever it already lives; a Landing section for a page): one row per gap with the apps that have it, the size (S, M, L), and status. Order: what users touch every day first, polish before novelty, on-device over cloud. Each row is one minor version.

## 4. Loop until A+
`/loop` over the matrix. Each tick: build one row on every platform the app ships (apps and web together), QA it with screenshots in light and dark, put our screen beside the competitor's sheet and fix whatever looks worse (spacing, type, hierarchy, controls), then bump the minor version, commit, tag, push and deploy. When the matrix is empty, run the main `/ui` loop over every screen; the next major ships when both are clean.

## Rules
- Our own design system wins over copying: borrow the idea, never the brand, colours or wording.
- No account creation, never type Joshua's passwords.
- Report progress in one line per release as you go.
