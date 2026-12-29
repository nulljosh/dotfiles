---
name: pizza
description: Order the usual Domino's pizza from the signed-in Safari tab with the best coupon, or check the tracker for the latest order. Use for /pizza, "order pizza", "free pizza?", "where's my pizza", or "track my order".
---

# Pizza

Drive dominos.ca with `d.sh '<js>'` (runs JS in the dominos.ca Safari tab; if it says "no tab", open one). Keep each call under 5 seconds, sleeps in their own call.

Never write card numbers, security codes, address or phone into this skill or any note.

## Track the latest order
Get the order number, time and callback number from the newest Mail receipt (subject "Your Domino's Pizza Order"), then quit Mail. Set `location.href="/en/pages/tracker/"`, wait, put that number in `input[name=Phone]`, click "Track Your Order", wait, read `document.body.innerText`. Report the stage and time; if no stage shows in the text, report the order number and the receipt's ETA. A signed-in session does not fill the number by itself.

## Order
1. Signed out: open the sign-in form and let him sign in. Never type a password.
2. Points are on `/en/pages/rewards/`: 20 = drink or dip, 60 = free medium 2-topping. Don't cash 20 unless asked: saving to 60 is worth far more.
3. Usual: large (14") hand tossed, pepperoni and bacon crumble, 2 garlic dips. Nothing else: no extra cheese toppings, drinks or dessert.
4. Home page, "Previous Items": tick the matching checkboxes (`name` holds JSON: pizza `14SCREEN` with options K and P only, dip `GARBUTTER`), click `[data-quid=previous-items-add-items-to-cart]`. The "Recent Orders" Reorder button does not work from script.
5. Cart is `/en/pages/order/#!/checkout/` (blank page: reload). Dip quantity: `[data-quid=qty-dropdown-1]`, set value, trigger change.
6. Previous Items adds at menu price, so always apply a coupon. run `python3 server.py` in `~/Documents/Code/dominos`, then check BOTH `/store/<id>/best?size=large&toppings=2&count=1` and `/store/<id>/deals?pizza=1`. Day-only percent-off codes show only in `deals` (MON40P = 40% off, Mondays). Apply in `#Coupon_Code_Cart` with `button.coupon-area__add-button`; `.js-removeCoupon` removes one.
7. Click `[data-quid=continue-checkout-btn]`. If a "Delivery or Carryout?" overlay blocks, click `[data-quid=generic-overlay-close]`.
8. Payment page: check `#Callback_Phone` (can be an old number, ask which), set the tip he asks for (`#Tip_Amount_5` = no tip), keep the primary saved card selected.
9. He types the security code himself. Never put it in a script, even if he sends it.
10. Show the total. On his yes, click `[data-quid=payment-order-now]` once. "Loading" is normal; never click twice.
11. Confirm with the Mail receipt and the tracker. Domino's may phone to verify, so tell him to answer.
