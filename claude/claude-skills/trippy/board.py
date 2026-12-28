#!/usr/bin/env python3
"""One board of everything still open on GitHub: issues, pull requests, red main branches, the machine queue.
Read-only, about a minute. Usage: board.py [out.json]   (needs a signed-in gh, nothing else)"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor as Pool
OWNER = "nulljosh"
BAD = {"FAILURE", "ERROR", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"}
missed = []

def gh(*a):
    for _ in range(2):
        p = subprocess.run(["gh", "api", *a], capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            return json.loads(p.stdout)
    missed.append(f"{' '.join(a)[:90]}: {p.stderr.strip()[:90]}")
    return None

PRS = """query($q:String!,$c:String){search(query:$q,type:ISSUE,first:25,after:$c){issueCount pageInfo{hasNextPage endCursor}
nodes{... on PullRequest{number title isDraft mergeable additions deletions changedFiles headRefName headRefOid updatedAt repository{name}
labels(first:9){nodes{name}} commits(last:1){nodes{commit{statusCheckRollup{state contexts(first:100){nodes{
... on CheckRun{name conclusion status} ... on StatusContext{context state}}}}}}}}}}}"""

def pulls():
    out, c = [], None
    while True:
        a = ["graphql", "-f", "query=" + PRS, "-f", f"q=user:{OWNER} is:pr is:open archived:false"]
        d = gh(*(a + (["-f", "c=" + c] if c else [])))
        if not d: return out
        s = d["data"]["search"]
        for n in s["nodes"]:
            r = n["commits"]["nodes"][0]["commit"]["statusCheckRollup"] or {}
            x = r.get("contexts", {}).get("nodes", [])
            bad = sorted({k.get("name") or k.get("context") for k in x if (k.get("conclusion") or k.get("state")) in BAD})
            wait = sum(1 for k in x if k.get("status") not in (None, "COMPLETED"))
            out.append(dict(repo=n["repository"]["name"], n=n["number"], title=n["title"], draft=n["isDraft"], merge=n["mergeable"],
                state=r.get("state", "NONE"), bad=bad, wait=wait, ran=len(x), add=n["additions"], rm=n["deletions"], files=n["changedFiles"],
                branch=n["headRefName"], sha=n["headRefOid"], labels=[l["name"] for l in n["labels"]["nodes"]], at=n["updatedAt"]))
        if not s["pageInfo"]["hasNextPage"]: return out
        c = s["pageInfo"]["endCursor"]

def runs(r):
    n, b = r["name"], r["default_branch"]
    red, seen = [], set()
    d = gh(f"repos/{OWNER}/{n}/actions/runs?branch={b}&per_page=40&exclude_pull_requests=true") or {}
    for x in d.get("workflow_runs", []):          # newest first: the last finished run of each workflow counts
        if x["status"] != "completed" or " - Update #" in x["name"] or x["name"] in seen or x["conclusion"] in ("skipped", "cancelled"): continue
        seen.add(x["name"])
        # A Dependabot update that failed is stale once no alert is open: the fix went in another way.
        if x["event"] == "dynamic" and x["conclusion"] != "success" and gh(f"repos/{OWNER}/{n}/dependabot/alerts?state=open&per_page=1") == []: continue
        if x["conclusion"] != "success": red.append(dict(repo=n, flow=x["name"], why=x["conclusion"], id=x["id"], at=x["created_at"], event=x["event"]))
    q = [dict(repo=n, flow=x["name"], branch=x["head_branch"], state=s, at=x["created_at"], id=x["id"])
         for s in ("queued", "in_progress") for x in (gh(f"repos/{OWNER}/{n}/actions/runs?status={s}&per_page=50") or {}).get("workflow_runs", [])]
    return red, q

def main():
    with Pool(12) as p:
        fp = p.submit(pulls)
        fi = p.submit(gh, "-X", "GET", "search/issues", "-f", f"q=user:{OWNER} is:issue is:open archived:false", "-f", "per_page=1")
        repos = [r for pg in (1, 2) for r in (gh(f"user/repos?affiliation=owner&per_page=100&page={pg}") or []) if not r["archived"]]
        rs = list(p.map(runs, repos))
        prs, issues = fp.result(), (fi.result() or {}).get("total_count", "?")
    red, q = [x for a, _ in rs for x in a], [x for _, b in rs for x in b]
    json.dump(dict(issues=issues, prs=prs, red=red, queue=q), open(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", "w"))
    held = lambda x: any(l.startswith("claude-pr-steward") for l in x["labels"])
    kind = lambda x: "STEWARD" if held(x) else "draft" if x["draft"] else "conflict" if x["merge"] == "CONFLICTING" else "red" if x["bad"] else \
        "waiting" if x["wait"] or x["state"] in ("PENDING", "EXPECTED") else "untested" if not x["ran"] else "green"
    print(f"{issues} issues, {len(prs)} pull requests, {len(red)} red main tests, "
          f"{sum(x['state'] == 'in_progress' for x in q)} runs going, {sum(x['state'] == 'queued' for x in q)} in line, {len(repos)} repos")
    for k in ("STEWARD", "green", "red", "conflict", "untested", "waiting", "draft"):
        l = sorted((x for x in prs if kind(x) == k), key=lambda x: (x["repo"], x["n"]))
        if l: print(f"\n{k.upper()} {len(l)}")
        for x in l: print(f"  {x['repo']}#{x['n']} +{x['add']}-{x['rm']} {x['files']}f {x['branch'][:26]} | {x['title'][:60]}" + (f" | {', '.join(x['bad'])[:90]}" if x["bad"] else "") + (f" | {x['wait']} to go" if x["wait"] else ""))
    print("\nRED MAIN"); [print(f"  {x['repo']} | {x['flow']} | {x['why']} | {x['event']} | {x['id']} | {x['at'][5:16]}") for x in red]
    print("\nQUEUE"); [print(f"  {x['state']} {x['repo']} | {x['flow']} | {(x['branch'] or '')[:30]} | {x['at'][5:16]}") for x in q]
    if missed: print("\nCOULD NOT READ (the board is incomplete)"); [print("  " + m) for m in missed]
main()
