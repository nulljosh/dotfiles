---
name: payment
description: Give an App Store app the standard paid setup (free download, 3-day free trial, then a Pro subscription) on the web through Stripe and in the apps through StoreKit, then prove it with a real payment that gets refunded. Does one app per run, so it works as /loop /payment until every app has it. Use for /payment, "add a subscription", "add a trial", "hook up Stripe", "paywall", "does checkout work", or "which apps still need Pro".
---

# /payment: one app per run, proven with a real payment

`/payment` takes the next app in the queue. `/payment <app>` does that one. `/payment status` only prints the table. `/payment verify <app>` runs step 6.

## The standard (Joshua, 2026-12-17; replaces "no subscriptions" of 2026-10-01)

- Free to download. Pro is **$1.99 a month or $14.99 a year, with a 3-day free trial**, once per person. Same price on both rails. Joshua can name another price for an app; write it in that app's MONEY.md. Kernel is $4.99 / $39.99 and stays there.
- The core of each app stays free and useful. Pro is the extras. A small app with nothing worth paying for monthly is a finding to report, not something to wrap in a paywall (Apple 3.1.2 wants ongoing value).
- Anyone who had the app before the paid version keeps everything.
- Stay free: Temida, Sighting, Elah, Blackcomb, Plaintxt, Doorstock, Flamingo, Talli, Scrounger, Coda (the last four: decided 2026-12-18).

## Paywall copy worth testing (from saved posts, 2026-12-28)

- Before the plans, one screen on how the trial works: free today, the day it charges, how to cancel. Promise a reminder only if the app really sends one.
- One main button ("Try free"), other plans one tap away. Price, period and renewal terms stay readable beside it (3.1.2).

## Joshua's own account has Pro everywhere

- Apps with accounts: the server's one `isPro` gate returns true for emails in the `ADMIN_EMAILS` secret, as `epiphany/server/api/gates.js` does. Never put the address in code, docs or the app.
- Apps with no accounts: `ProStore` already unlocks for an Apple ID that had the app before the paid version. For any other case use an Apple offer code. No hidden switch in the app: App Review rejects those.
- Check it each run: signed in as him, the app shows Pro and never shows the paywall. The payment check needs a different, ordinary account.

## Two rails

| Where | Takes the money | Why |
|---|---|---|
| Website with accounts | Stripe Checkout | Reference: `epiphany/server/api/stripe.js`, `stripe-webhook.js`, `gates.js` |
| iPhone, iPad, Mac App Store | StoreKit | Apple rejects in-app features unlocked only by Stripe (3.1.1). Live reference: `kernel/ios/Kernel/Views/ProView.swift` |

An app with no web accounts gets StoreKit only. Do not invent a backend for it.

## Each run

1. **Pick.** `python3 ~/.claude/skills/payment/scripts/fleet.py` reads App Store Connect and the code. Take the first app that is not `ready`. The order is Joshua's: Epiphany, Patois, Machaon, Talli, Melete (Thinkpond), then the rest. Work on a branch or worktree; leave uncommitted work you did not make alone. Mind the CI runner cap: one repo at a time.
2. **Web (if it has accounts).** If it signs in through api.jaybulb.com, use the shared billing and copy Patois: one line in `epiphany/server/api/billing.js` (`APPS`), one in `jaybulb-api/src/pro.js`, then the Pro card from `patois/js/lingo-app.js`. No Stripe key or webhook to set up. If the app gave the features away before, set `before` in `pro.js` (as Machaon does) so older accounts keep them. Never put safety features or a person's own data export behind Pro; check the privacy page for promises. Deploy Epiphany, then jaybulb-api, then the site. An app with its own accounts copies Melete instead: `own: true` in `pro.js`, then `melete/api/_lib/pro.js` on its server, which asks with the service key on the person's behalf (the app's server needs `SPARK_SERVICE_KEY`); add its sign-in to `OWN` in `pay_live.py`. Only an app that can't reach the shared API copies the Epiphany pattern: prices found by lookup key `<app>_pro_monthly` / `<app>_pro_yearly`, `trial_period_days: 3` once per account, `trial: false` to pay today, `client_reference_id` = the signed-in account, raw-body signature check, one `isPro` gate on the server. The webhook must ignore other apps' prices: every endpoint gets every app's events.
3. **App.** iOS 17 / macOS 14 and up: copy `patois/ios/Sources/Shared/PatoisPro.swift` (Apple's `SubscriptionStoreView` draws the plans, trial, Restore and terms). Older targets: copy `assets/ProStore.swift` and `assets/PaywallView.swift`, set the ids and `paidFromBuild`. Then gate the extras on `store.isPro`, add "Get Pro" and "Restore Purchases" to Settings. The paywall must show price, period, trial, auto-renewal, Terms and Privacy (3.1.2). If the app has accounts, also send the transaction id to the server, as `epiphany/server/api/iap.js` expects.
4. **App Store Connect.** `asc subscriptions setup` for `<bundle>.pro.monthly` and `.pro.yearly`, then `asc subscriptions offers introductory create --all-territories --offer-duration THREE_DAYS --offer-mode FREE_TRIAL --number-of-periods 1`. Add the review screenshot (a real paywall shot), or the state stays MISSING_METADATA. Pass `--territories "$(cat ~/.claude/skills/payment/assets/territories.txt)" --available-in-new-territories`; create the yearly plan with `--group-reference-name`, then the monthly with `--group-id`. Codes are two letters except Kosovo, XKS. The simulator shows these live plans, not the `.storekit` file, and a changed trial takes an hour or more to reach it. **Buying in CI (proven with Patois, 2026-12-18):** test on `OS=26.2` with a signed build, `CODE_SIGN_IDENTITY=-`. From iOS 26.3 to 26.5 the simulator ignores test stores outside Xcode: `notEntitled`, or Apple's own plans instead of the `.storekit` file. Buy from the screen (UI test), never from a test hosted inside the app: Echo's hung for 40 minutes. Add `-test-timeouts-enabled YES -maximum-test-execution-time-allowance 420`. `scripts/plans.sh` makes both plans with the trial. For an app with no accounts, copy `assets/AppPro.swift` unchanged, put its words in a `ProPlan.app` extension, and copy `assets/PaywallTests.swift`. Unit tests run first in the same simulator, so anything they set off (a notification prompt) covers the shot. Look at the picture before uploading it with `asc subscriptions review screenshots create --subscription-id <id> --file <png>`. Take the shot in CI with a UI test on `macos-26` (macos-15 has no simulator), never pipe `xcodebuild` into `tail` without `pipefail`, and skip any permission prompt that would cover it. Read the screen with `app.snapshot()` in a loop (copy `patois/ios/UITests/PaywallTests.swift`): live queries time out on CI.
5. **Words and tests.** Landing, pricing page, book, store description and MONEY.md all say 3 days and the same price. Tests pass, CI green.
6. **Verify.** Below. Not done until it passes.
7. **Record.** Update the app's row in `labs/GTM.md`. **Never submit an app without Joshua's yes for that app**, and at most one a week across the fleet (why: `labs/GTM.md`). Until then stop at built, tested and products ready.

## Verify on the web (no card)

Joshua asked for tests instead of paying each time (2026-12-18). Both must pass:

1. **The whole purchase, on the real code.** `node test/pay.mjs` in `jaybulb-api` signs up, checks out, pays, unlocks, refunds and locks every app in `billing.js`, both plans, against a stand-in for Stripe. A new app is covered the moment it has its line in both files.
2. **The live site, up to the card form.** `uv run --with playwright python3 ~/.claude/skills/payment/scripts/pay_live.py <app>` opens the real Stripe page with an ordinary account (`~/.config/payment-test.json`) and checks the price, what is due today and the free days. Stripe shows Canadian dollars here: CA$2.98 for US$1.99.

Also probe the webhook; a forged signature must get 400:
`curl -s -o /dev/null -w '%{http_code}' -X POST -H 'content-type: application/json' -H 'stripe-signature: t=1,v1=bad' -d '{}' https://epiphany.jaybulb.com/api/stripe-webhook`

A real charge is only needed when the shared billing itself changes, or for an app with its own Stripe code. Real charges passed on Epiphany and Patois on 2026-12-18. If one is needed, send Joshua `https://<site>/?pay=now`; he pays, never enter a card, never take his card number. Check it, refund it, cancel it.

`before` in `pro.js` is the moment Pro went live, never a later date: accounts that count as early can't pay.

## Verify in the app (StoreKit)

Run `assets/PaywallTests.swift`, a UI test that buys in the real app from the app's `.storekit` file: buy unlocks, a restart keeps it, expiry locks. It needs iOS 26.2 and `CODE_SIGN_IDENTITY=-`. A purchase test hosted inside the app hangs. Put `.sheet` on the button, never on a `Section`, where it closes itself.

**Then open the "paywall" picture and look at it before merging.** The test only reads words: Keyrate passed with white text on a white sheet (2026-12-18), because the sheet took its colour from the button that opened it. Two reruns that are not bugs: "not acquired by Runner" and "Timed out while launching application".

Sandbox or TestFlight purchase: no real money, same code. Check: trial offered, buy unlocks, relaunch keeps it, restore works, expiry locks, an old build's user stays unlocked. A real App Store buy is only possible once the version is live, so do that then and note it as pending until it is done.

## Get a version ready for Apple

1. `scripts/store-ready.py <app>` lists what would get the draft rejected: no Terms link, no word about Pro, old review notes, no demo account. Fix the store text in the repo too. A demo account from before Pro existed has Pro free, so the reviewer never sees the plans: make a new one.
2. Copy `assets/store.yml` to `.github/workflows/`, set its env lines (`folder|scheme`), push to the branch `store`. GitHub builds iPhone and Mac unsigned.
3. `gh run download <run> -n store -D <in>`, then `scripts/store-sign.py <in> <out>` signs both on this Mac. It makes missing profiles itself. It doesn't upload or submit.
4. Upload with `asc builds upload`, attach, submit. One app a week.

## Under /loop

One app per turn. End the loop when every app in `fleet.py` is `ready`, or when only Joshua-only items are left (a submission slot); list those once. An app waiting only on him does not block the next one.

Deeper Stripe reference: `stripe-payments`.

## Submitting

- First subscription (Elah, 2026-12-30): `asc review submit` sends the version without the plans, and `asc web review subscriptions attach-group` can refuse them. Make one submission with `asc review submissions-create`, add the version, `asc subscriptions groups versions list` and each `asc subscriptions versions list` id with `asc review items add`, then `asc review submissions-submit`.

## Gotchas from the 18-app run (2026-12-18)

- Branch `<repo>-pro`. When its run passes: `scripts/getpic.sh <repo> <run id>`, look at the picture, then `scripts/ship.sh <repo> <pr> <yearly id> <monthly id>`.
- `a || (await b)` does not compile: use `if !a { guard await b else { return } }`. Xcode 15 here accepts it, GitHub does not.
- If `plans.sh` reports fewer trials than the other plan, Apple timed out on one country. Compare the two lists and add it alone (`--territory XKS` for Kosovo).
- The review note must say where Get Pro really is. Write it after the button is placed, or fix it with `asc subscriptions update --review-note`.
- Pages sites: `wrangler pages deploy --branch=main`. From a detached worktree it otherwise goes to a preview address and looks like it worked.
- Taking an old purchase off sale: `asc api POST /v1/inAppPurchaseAvailabilities --confirm` with an empty country list; save the old list first.
- An app with accounts needs a demo account in App Store Connect before it is submitted, even when a sample works signed out. Kernel 20.2.0 was rejected (2.1a) because the reviewer met an error at sign-in and had no login to fall back on. Map Apple's sign-in errors to plain words too.
- Open-Meteo's free service does not allow apps with subscriptions. Use MET Norway (send a User-Agent that names the app).
- Look for a tint on whatever screen holds Get Pro. The sheet inherits it: Gastown's white title-screen tint made the links and the buy button white on white. Open the plans from outside the tinted part, with the app's own `.tint`.
- On a screen with a running scene (SpriteKit), taps time out in CI. Stop the scene under `-calm` and tap by position from `app.snapshot()` (copy `gastown/UITests/PaywallTests.swift`).
- A UI test reads every SpriteKit node on screen, hidden or not, so a tile map behind the menu makes each look take a minute (Gastown). Leave the scene out when the test launches the app. `.accessibilityHidden` does not help.
- A Mac app with an export button needs `files.user-selected.read-write`; with `read-only` the save panel never opens (Echo).
- Apple asks new apps for a screen recording that starts at launch and shows the paid part. Film it on GitHub's Mac: copy `stormy/ios/UITests/TourTests.swift` and `record.yml`. A simulator film has passed. Cut it with ffmpeg's `trim` filter (`-ss` skips the launch), then `asc review attachments-upload`. Start the tour with no saved data: Stormy's purchase tests passed with cities handed in while searching for one was broken.
- SwiftUI: an untagged search result inside `List(selection:)` clears the pick when the search closes. Use a binding that ignores nil.
