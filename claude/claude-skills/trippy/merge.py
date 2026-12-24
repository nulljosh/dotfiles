#!/usr/bin/env python3
"""Merge pull requests that have been read: merge.py board.json repo#1 repo#2 ...
Each is pinned to the commit in board.json, so anything pushed since then is refused. Skips drafts, red, unfinished, untested and PR Steward ones."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor as Pool
prs = {f"{x['repo']}#{x['n']}": x for x in json.load(open(sys.argv[1]))["prs"]}

def one(k):
    x = prs.get(k)
    why = "not on the board" if not x else "draft" if x["draft"] else "red: " + ", ".join(x["bad"]) if x["bad"] else "still testing" if x["wait"] else \
        "untested" if not x["ran"] else "PR Steward has it" if any(l.startswith("claude-pr-steward") for l in x["labels"]) else ""
    if why: return print("skipped", k, why, flush=True)
    p = subprocess.run(["gh", "pr", "merge", str(x["n"]), "-R", "nulljosh/" + x["repo"], "--squash", "--delete-branch", "--match-head-commit", x["sha"]], capture_output=True, text=True)
    print("merged" if p.returncode == 0 else "FAILED", k, "" if p.returncode == 0 else p.stderr.strip()[:200], flush=True)

by = {}   # one after the other in a repo, six repos at a time
for k in sys.argv[2:]: by.setdefault(k.split("#")[0], []).append(k)
with Pool(6) as pool: list(pool.map(lambda ks: [one(k) for k in ks], by.values()))
