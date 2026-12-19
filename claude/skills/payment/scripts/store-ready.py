#!/usr/bin/env python3
"""What would get each app's next version rejected, read from App Store Connect. Read-only.

    store-ready.py [app name ...]      every app with a Pro plan when no name is given
"""
import json, subprocess, sys

def asc(*a):
    r = subprocess.run(["asc", *a, "--output", "json"], capture_output=True, text=True, stdin=subprocess.DEVNULL, env={**__import__("os").environ, "ASC_TIMEOUT": "60s"})
    try: return json.loads(r.stdout).get("data", [])
    except ValueError: return []

want = [w.lower() for w in sys.argv[1:]]
for app in sorted(asc("apps", "list", "--paginate"), key=lambda a: a["attributes"]["name"]):
    name = app["attributes"]["name"]
    if want and not any(w in name.lower() for w in want): continue
    groups = asc("subscriptions", "groups", "list", "--app", app["id"])
    if not groups: continue
    subs = [s["attributes"]["state"] for g in groups for s in asc("subscriptions", "list", "--group-id", g["id"])]
    done = set(); print(f"\n{name} ({app['id']})  plans: {', '.join(subs) or 'none'}")
    for v in asc("versions", "list", "--app", app["id"]):
        a = v["attributes"]; p = a["platform"]; state = a.get("appVersionState")
        if p in done: continue
        done.add(p); bad = []
        if state in ("READY_FOR_DISTRIBUTION", "WAITING_FOR_REVIEW", "IN_REVIEW"):
            print(f"  {p} {a['versionString']} {state}"); continue
        for l in asc("localizations", "list", "--version", v["id"]):
            t = l["attributes"]; d = t.get("description") or ""; miss = [w for w, ok in (("terms link", "stdeula" in d), ("Pro", "Pro" in d), ("what's new", t.get("whatsNew"))) if not ok]
            if miss: bad.append(f"{t['locale']}: no {', '.join(miss)}")
        r = asc("review", "details-for-version", "--version-id", v["id"]); r = r.get("attributes", {}) if isinstance(r, dict) else {}
        if "pro" not in (r.get("notes") or "").lower().split() and " Pro" not in (r.get("notes") or ""): bad.append("review notes don't say where Pro is")
        if not r.get("demoAccountRequired"): bad.append("no demo account")
        if not r.get("contactPhone"): bad.append("no review contact")
        print(f"  {p} {a['versionString']} {state}: {'; '.join(bad) or 'ready'}")
