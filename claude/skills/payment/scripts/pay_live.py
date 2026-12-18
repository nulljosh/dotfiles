#!/usr/bin/env python3
"""The live half of the payment check, with no card: signs in to the real site's account, opens the real Stripe page
for both plans and reads the price on it. Nothing is paid. The rest of the purchase (paying, unlocking, refunding) is
tested on the real code by `node test/pay.mjs` in jaybulb-api.

usage: uv run --with playwright python3 pay_live.py <app> [app ...]
The test account is in ~/.config/payment-test.json (email, pw), an ordinary account with no Pro."""
import json, os, re, sys, urllib.error, urllib.request
from playwright.sync_api import sync_playwright

API = "https://api.jaybulb.com"
# Apps with their own accounts: (site, sign-in path). Same email and password file, with "username" for these.
OWN = {"melete": ("https://melete.jaybulb.com", "/api/auth/login")}
def call(method, path, body=None, token=None):
    h = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0", **({"Authorization": "Bearer " + token} if token else {})}
    r = urllib.request.Request(path if path.startswith("https:") else API + path, method=method, headers=h, data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(r, timeout=30) as x: return x.status, json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, {"error": e.read()[:200].decode("utf-8", "replace")}

acct = json.load(open(os.path.expanduser("~/.config/payment-test.json")))
s, o = call("POST", "/auth/token?grant_type=password", {"email": acct["email"], "password": acct["pw"]})
if s != 200: sys.exit(f"FAIL sign in {s} {o}")
token, bad = o["access_token"], 0
with urllib.request.urlopen("https://www.bankofcanada.ca/valet/observations/FXUSDCAD/json?recent=1", timeout=15) as x:
    cad = float(json.load(x)["observations"][0]["FXUSDCAD"]["v"])
def check(ok, what):
    global bad; bad += not ok; print(("ok   " if ok else "FAIL ") + what, flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    shared = token
    for app in sys.argv[1:]:
        status, checkout, token = f"/pro/{app}", f"/pro/{app}/checkout", shared
        if app in OWN:
            site, login = OWN[app]
            s, o = call("POST", site + login, {"username": acct["username"], "password": acct["pw"]})
            if s != 200: check(False, f"{app}: sign in {s} {o}"); continue
            token, status, checkout = o["token"], site + "/api/stripe?action=status", site + "/api/stripe?action=checkout"
        s, st = call("GET", status, token=token)
        st.setdefault("pro", st.get("isPro"))
        check(s == 200 and st.get("pro") is False, f"{app}: an ordinary account has no Pro {st}")
        for plan, price, trial in (("monthly", "1.99", False), ("yearly", "14.99", False), ("monthly", "1.99", True)):
            s, c = call("POST", checkout, {"plan": plan, "trial": trial}, token)
            if s != 200 or not re.match(r"https://(checkout|buy)\.stripe\.com/|https://[a-z.]*jaybulb\.com/c/pay/", c.get("url", "")):
                check(False, f"{app} {plan}: checkout {s} {c}"); continue
            g = b.new_context(locale="en-US").new_page(); g.goto(c["url"], wait_until="domcontentloaded"); seen = ""
            for _ in range(25):
                g.wait_for_timeout(1000); seen = re.sub(r"\s+", " ", g.inner_text("body"))
                if "due today" in seen.lower(): break
            # Stripe shows the visitor's own currency, with its exchange fee on top: CA$2.98 for US$1.99
            shown = [(m[0], float(m[1])) for m in re.findall(r"(CA\$|US\$|\$)(\d+\.\d\d)", seen)]
            right = [v for cur, v in shown if abs(v / (float(price) * (cad if cur == "CA$" else 1)) - 1) < .08]
            due = re.search(r"due today \D*?(\d+\.\d\d)", seen, re.I); due = float(due[1]) if due else None
            label = f"{app} {plan}{', 3 free days' if trial else ', pay today'}"
            check(bool(right) and f"{app} pro" in seen.lower(), f"{label}: US${price} on Stripe's page as {sorted(set(shown))}")
            check(due == 0 if trial else due is not None and due in right, f"{label}: {due} due today")
            g.context.close()
    b.close()
sys.exit(1 if bad else 0)
