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
- Stay free: Temida, Sighting, Elah, Blackcomb, Plaintxt, Doorstock.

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
2. **Web (if it has accounts).** If it signs in through api.jaybulb.com, use the shared billing and copy Patois: one line in `epiphany/server/api/billing.js` (`APPS`), one in `jaybulb-api/src/pro.js`, then the Pro card from `patois/js/lingo-app.js`. No Stripe key or webhook to set up. If the app gave the features away before, set `before` in `pro.js` (as Machaon does) so older accounts keep them. Never put safety features or a person's own data export behind Pro; check the privacy page for promises. Deploy Epiphany, then jaybulb-api, then the site. Only an app with its own accounts copies the Epiphany pattern: prices found by lookup key `<app>_pro_monthly` / `<app>_pro_yearly`, `trial_period_days: 3` once per account, `trial: false` to pay today, `client_reference_id` = the signed-in account, raw-body signature check, one `isPro` gate on the server. The webhook must ignore other apps' prices: every endpoint gets every app's events.
3. **App.** iOS 17 / macOS 14 and up: copy `patois/ios/Sources/Shared/PatoisPro.swift` (Apple's `SubscriptionStoreView` draws the plans, trial, Restore and terms). Older targets: copy `assets/ProStore.swift` and `assets/PaywallView.swift`, set the ids and `paidFromBuild`. Then gate the extras on `store.isPro`, add "Get Pro" and "Restore Purchases" to Settings. The paywall must show price, period, trial, auto-renewal, Terms and Privacy (3.1.2). If the app has accounts, also send the transaction id to the server, as `epiphany/server/api/iap.js` expects.
4. **App Store Connect.** `asc subscriptions setup` for `<bundle>.pro.monthly` and `.pro.yearly`, then `asc subscriptions offers introductory create --all-territories --offer-duration THREE_DAYS --offer-mode FREE_TRIAL --number-of-periods 1`. Add the review screenshot (a real paywall shot), or the state stays MISSING_METADATA. Pass `--territories "$(cat ~/.claude/skills/payment/assets/territories.txt)" --available-in-new-territories`; create the yearly plan with `--group-reference-name`, then the monthly with `--group-id`. Codes are two letters except Kosovo, XKS. The simulator shows these live plans, not the `.storekit` file, and a changed trial takes an hour or more to reach it. Take the shot in CI with a UI test on `macos-26` (macos-15 has no simulator), never pipe `xcodebuild` into `tail` without `pipefail`, and skip any permission prompt that would cover it. Read the screen with `app.snapshot()` in a loop (copy `patois/ios/UITests/PaywallTests.swift`): live queries time out on CI.
5. **Words and tests.** Landing, pricing page, book, store description and MONEY.md all say 3 days and the same price. Tests pass, CI green.
6. **Verify.** Below. Not done until it passes.
7. **Record.** Update the app's row in `labs/GTM.md`. **Never submit an app without Joshua's yes for that app**, and at most one a week across the fleet (why: `labs/GTM.md`). Until then stop at built, tested and products ready.

## Verify with a real payment (web)

A trial checkout is $0, which never proves a card works. So every web checkout takes `trial: false`, reached at `/?pro=1&pay=now`: same page, same price, charged today. No Stripe key is needed on this Mac (making one sets off Stripe's email check, which only works in the browser that asked).

1. **Probe the webhook.** A forged signature must get 400:
   `curl -s -o /dev/null -w '%{http_code}' -X POST -H 'content-type: application/json' -H 'stripe-signature: t=1,v1=bad' -d '{}' https://<site>/api/stripe-webhook`
2. **Send Joshua the link**, `https://<site>/?pro=1&pay=now`. It works on his phone with Apple Pay. He pays; never enter a card. He uses an ordinary account: his own has Pro already.
3. **Check both ends.** Stripe dashboard (signed in, in Safari): payment succeeded, subscription active, webhook event delivered. The app: that account shows Pro.
4. **Undo, after he has seen it work.** Refund the payment and cancel the subscription in the dashboard, then confirm Pro is gone. Stripe keeps its fee.

## Verify in the app (StoreKit)

Sandbox or TestFlight purchase: no real money, same code. Check: trial offered, buy unlocks, relaunch keeps it, restore works, expiry locks, an old build's user stays unlocked. A real App Store buy is only possible once the version is live, so do that then and note it as pending until it is done.

## Under /loop

One app per turn. End the loop when every app in `fleet.py` is `ready`, or when only Joshua-only items are left (a test payment, a submission slot); list those once. An app waiting only on him does not block the next one.

Deeper Stripe reference: `stripe-payments`.
