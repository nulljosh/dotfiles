#!/usr/bin/env python3
"""Prove a web checkout with a real $1: probe, link, check, undo. A person pays; this never touches a card."""
import argparse, base64, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request


def key():
    k = os.environ.get("STRIPE_API_KEY")
    if not k:
        r = subprocess.run(["security", "find-generic-password", "-s", "stripe-live", "-w"], capture_output=True, text=True)
        k = r.stdout.strip()
    if not k:
        sys.exit("No Stripe key. Run: security add-generic-password -s stripe-live -a stripe -w   (it prompts, paste the key there)")
    return k


def api(method, path, params=()):
    data = urllib.parse.urlencode(list(params))
    url = f"https://api.stripe.com/v1/{path}" + (f"?{data}" if method == "GET" and data else "")
    req = urllib.request.Request(url, method=method, data=data.encode() if method == "POST" else None, headers={
        "Authorization": "Basic " + base64.b64encode(f"{key()}:".encode()).decode(),
        "Stripe-Version": "2024-06-20"})  # pinned: invoice.payment_intent moved in later versions
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Stripe {e.code}: {json.load(e).get('error', {}).get('message')}")


def probe(a):
    req = urllib.request.Request(a.url, method="POST", data=b"{}", headers={
        "content-type": "application/json", "stripe-signature": "t=1,v1=bad", "User-Agent": "curl/8"})
    try:
        code = urllib.request.urlopen(req, timeout=15).status
    except urllib.error.HTTPError as e:
        code = e.code
    print(code, "PASS: alive and rejects a forged signature" if code == 400 else "FAIL: expected 400")
    return code == 400


def link(a):
    prices = api("GET", "prices", [("lookup_keys[]", f"{a.app}_pro_monthly"), ("active", "true")])["data"]
    if not prices:
        sys.exit(f"No active price with lookup key {a.app}_pro_monthly. Open the app's checkout once, or fix step 2.")
    p = prices[0]
    if p["currency"] != "usd" or p["unit_amount"] < 100:
        sys.exit(f"Unexpected price: {p['unit_amount']} {p['currency']}")
    params = [("mode", "subscription"), ("line_items[0][price]", p["id"]), ("line_items[0][quantity]", 1),
              ("client_reference_id", a.email), ("customer_email", a.email),
              ("success_url", a.site.rstrip("/") + "/?session_id={CHECKOUT_SESSION_ID}"), ("cancel_url", a.site),
              ("expires_at", int(time.time()) + 23 * 3600), ("metadata[purpose]", "verify")]
    if p["unit_amount"] > 100:
        c = api("POST", "coupons", [("amount_off", p["unit_amount"] - 100), ("currency", "usd"), ("duration", "once"),
                                    ("max_redemptions", 1), ("redeem_by", int(time.time()) + 24 * 3600), ("name", "Checkout check")])
        params.append(("discounts[0][coupon]", c["id"]))
    s = api("POST", "checkout/sessions", params)
    print(f"First bill: ${s['amount_total'] / 100:.2f} {s['currency'].upper()}\nSession: {s['id']}\nPay here: {s['url']}")
    return s["amount_total"] == 100


def session(sid):
    s = api("GET", f"checkout/sessions/{sid}", [("expand[]", "subscription"), ("expand[]", "invoice")])
    if (s.get("metadata") or {}).get("purpose") != "verify":
        sys.exit("Not a session made by `link`. Refusing to touch a customer's purchase.")
    return s


def check(a):
    s = session(a.session)
    sub = s.get("subscription") or {}
    events = api("GET", "events", [("type", "checkout.session.completed"), ("limit", 100), ("created[gte]", s["created"])])["data"]
    ev = next((e for e in events if e["data"]["object"]["id"] == s["id"]), None)
    results = [("paid", s["payment_status"] == "paid", s["payment_status"]),
               ("amount is $1.00", s["amount_total"] == 100, s["amount_total"]),
               ("subscription active", sub.get("status") == "active", sub.get("status")),
               ("webhook delivered", bool(ev) and ev["pending_webhooks"] == 0, f"pending {ev['pending_webhooks']}" if ev else "no event")]
    for label, ok, got in results:
        print("PASS" if ok else "FAIL", label, f"({got})")
    print("Now confirm the app itself shows Pro for this account; Stripe cannot see that.")
    return all(ok for _, ok, _ in results)


def undo(a):
    s = session(a.session)
    sub, inv = s.get("subscription"), s.get("invoice")
    if sub and sub["status"] != "canceled":
        print("subscription:", api("DELETE", f"subscriptions/{sub['id']}")["status"])
    if not inv or not inv.get("payment_intent"):
        print("nothing was charged, nothing to refund")
        return True
    done = api("GET", "refunds", [("payment_intent", inv["payment_intent"])])["data"]
    r = done[0] if done else api("POST", "refunds", [("payment_intent", inv["payment_intent"])])
    print("refund:", r["status"], f"${r['amount'] / 100:.2f}")
    return r["status"] in ("succeeded", "pending")


ap = argparse.ArgumentParser(description=__doc__)
sp = ap.add_subparsers(required=True)
x = sp.add_parser("probe"); x.add_argument("url"); x.set_defaults(f=probe)
x = sp.add_parser("link"); x.add_argument("app"); x.add_argument("--email", required=True); x.add_argument("--site", required=True); x.set_defaults(f=link)
x = sp.add_parser("check"); x.add_argument("session"); x.set_defaults(f=check)
x = sp.add_parser("undo"); x.add_argument("session"); x.set_defaults(f=undo)
a = ap.parse_args()
sys.exit(0 if a.f(a) else 1)
