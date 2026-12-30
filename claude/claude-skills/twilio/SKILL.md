---
name: twilio
description: Check and reload the Twilio balance that runs Millie (the phone number that answers for Joshua, formerly Secretary). Opens the billing page in its own Safari tab, reads the balance and auto-recharge state, gets Joshua to the Pay button, then verifies the new balance. Use for /twilio, "reload twilio", "top up twilio", "twilio balance", "auto-recharge failed", or when a Millie call or text fails for lack of funds.
---

# /twilio

Twilio is prepaid. When it runs dry, Millie stops answering, calling and texting.

## Who does what
Claude opens pages, reads balances and checks results. Joshua signs in, types any card details and clicks Pay. Never type a password, code or card number, and never click Pay.

## Steps
1. Run `mcp__safari__tabs_list` and reuse a Twilio tab if one is open, else `tabs_create`. Tab ids are positions and shift when he closes a tab, so list again and match the Twilio URL before every read, click or close.
   `https://console.twilio.com/us1/billing/manage-billing/billing-overview`
2. `get_page_text` on that tab (it redirects to `1console.twilio.com`; sign-in also asks for a texted code). A login form means he is signed out: say "Sign in to Twilio in the open tab" once and stop. Don't poll.
3. Signed in: read the balance, auto-recharge state and any failed payment. Twilio may bill in USD, so report the currency shown.
4. If a recharge failed, the card comes first: he updates it under payment methods. Then he adds funds. Say the amount before he pays. Twilio's minimum is $20 USD, so a "ten bucks" request can't go through: tell him, don't round up.
5. After he says it's paid, reload the page and read the balance again. Report old and new. Don't call it done until the new number shows.
6. Check auto-recharge is still on. A failed charge can leave it off.
7. Close the tab you opened.

## Is there enough to call?
A five minute call is about 25 cents and a text about a cent (`millie/docs/USAGE.md`). A low balance is not an empty one: if a few dollars are left, calls still work. Say so once and drop the top-up unless he wants it.

## Notes
- This repo is public. Keep balances, card digits, the account SID and tokens out of it.
- The auth token lives only as a Worker secret (the Worker is still named `secretary`), which can't be read back. There is no local Twilio key, so the balance comes from the console.
- Calls go through `millie/scripts/call.sh`. Reloading funds never authorizes a call or an order.
