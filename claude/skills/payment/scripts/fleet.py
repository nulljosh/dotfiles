#!/usr/bin/env python3
"""Which App Store apps have the free + 3-day trial + Pro setup. Read-only."""
import functools, json, re, subprocess, sys
from pathlib import Path

CODE = next(p for p in (Path.home() / "Documents/Josh/Code", Path.home() / "Documents/Code") if p.is_dir())
EXEMPT = {"Temida", "Sighting", "Elah", "Blackcomb", "Plaintxt", "Doorstock", "Flamingo Map", "Talli", "Scrounger", "Coda", "Quotestreak"}
# App Store name -> repo, in Joshua's order, then best candidates first. Anything new on the account prints as "no repo mapped".
REPOS = {"Epiphany": "epiphany", "Patois": "patois", "Machaon": "comfrey", "Talli": "talli", "Thinkpond": "melete",
         "Kernel": "kernel", "Notate": "echo", "Flamingo Map": "flamingo", "Nimble Answers": "nimble", "Mailbag": "mailbag", "Bugles": "bugle",
         "Eponym": "eponym", "Keyrate": "keyrate", "Davey Design": "icelus", "Cartons": "cartons",
         "Scrounger": "scrounger", "Airwell": "airwell", "Quotestreak": "coda", "Co-Stanza": "costanza", "Conics": "pan",
         "Tocks": "tocks", "Gastown": "gastown", "Hamurapi": "hamurapi", "Atlin": "atlin", "Toroid": "sockeye", "Sockeye": "sockeye", "Stormy": None}
OK_STATES = {"READY_TO_SUBMIT", "WAITING_FOR_REVIEW", "IN_REVIEW", "APPROVED"}


def asc(*args):
    r = subprocess.run(["asc", *args, "--output", "json"], capture_output=True, text=True, timeout=90)
    if r.returncode:
        raise RuntimeError((r.stderr.strip() or "asc failed").splitlines()[-1])
    return json.loads(r.stdout)


def store_side(app_id):
    """-> (ok, note). Errors are reported, never read as 'no subscription'."""
    subs = asc("subscriptions", "pricing", "summary", "--app", app_id).get("subscriptions") or []
    if not subs:
        return False, "no subscription"
    notes = []
    for s in subs:
        offers = asc("subscriptions", "offers", "introductory", "list", "--subscription-id", s["id"], "--paginate")["data"]
        kinds = {o["attributes"]["duration"] for o in offers if o["attributes"]["offerMode"] == "FREE_TRIAL"}
        price = (s.get("currentPrice") or {}).get("amount", "no price")
        notes.append((s["state"] in OK_STATES and kinds == {"THREE_DAYS"},
                      f"{s['subscriptionPeriod']} {price} {s['state']} trial={'/'.join(sorted(kinds)) or 'none'}"))
    return all(ok for ok, _ in notes), "; ".join(n for _, n in notes)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(CODE / repo), *args], capture_output=True, text=True, timeout=60).stdout


def code_side(repo):
    """-> (StoreKit subscription code?, web trial days or None), from GitHub's main: the copy on disk can be old."""
    git(repo, "fetch", "-q", "origin")
    kit = bool(git(repo, "grep", "-l", "--all-match", "-e", "Transaction.currentEntitlements", "-e", r"\.pro\.monthly", "origin/HEAD", "--", "*.swift").strip())
    if repo in shared_billing():
        return kit, shared_billing()[repo]
    for hit in git(repo, "grep", "-l", "trial_period_days", "origin/HEAD", "--", "*.js", "*.ts", "*.mjs", "*.py", ":!*test*").split():
        text = git(repo, "show", hit)
        m = re.search(r"TRIAL_DAYS\s*=\s*(\d+)", text) or re.search(r"trial_period_days\W+(\d+)", text)
        if m:
            return kit, int(m.group(1))
    return kit, None


@functools.cache
def shared_billing():
    """Apps sold through Epiphany's Worker -> trial days."""
    git("epiphany", "fetch", "-q", "origin")
    text = git("epiphany", "show", "origin/HEAD:server/api/billing.js")
    days = int(re.search(r"TRIAL_DAYS\s*=\s*(\d+)", text).group(1))
    return {app: days for app in re.findall(r"^  (\w+): \{ name:", text, re.M)}


def main():
    only = {a.lower() for a in sys.argv[1:]}
    apps = {a["attributes"]["name"]: a["id"] for a in asc("apps", "list", "--paginate")["data"]}
    order = [n for n in REPOS if n in apps and n not in EXEMPT] + [n for n in apps if n not in REPOS and n not in EXEMPT]
    left = 0
    for name in order:
        repo = REPOS.get(name)
        if only and name.lower() not in only and repo not in only:
            continue
        try:
            store_ok, note = store_side(apps[name])
        except Exception as e:
            store_ok, note = False, f"could not read App Store Connect: {e}"
        if not repo or not (CODE / repo).is_dir():
            kit, trial, note = False, None, note + " | no repo mapped or cloned here"
        else:
            kit, trial = code_side(repo)
        ready = store_ok and kit and trial in (None, 3)
        left += not ready
        web = "-" if trial is None else f"{trial}d trial"
        print(f"{'ready' if ready else 'TODO ':5}  {name:15} {repo or '?':10} app={'yes' if kit else 'no ':3} web={web:9} store: {note}", flush=True)
    print(f"\n{left} to do. Free on purpose: {', '.join(sorted(EXEMPT))}. 'ready' does not cover the real payment check; see labs/GTM.md for that.")


if __name__ == "__main__":
    main()
