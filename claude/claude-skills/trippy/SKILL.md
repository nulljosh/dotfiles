---
name: trippy
description: Clear everything open across Joshua's GitHub and App Store in one loop. Reads one board (issues, pull requests, red tests, the machine queue, App Store rejections), checks on the Trippy app, then merges what was read and passed, fixes what is red, unblocks what conflicts answers what Apple turned down, and gets every app charging and listed (Product Hunt, X, Reddit). Use for /trippy, "check trippy", "merge all the PRs", "fix all the tests", "why are tests red", "clear the issues", "zero issues", "monetize the apps", "get everything on Product Hunt", or as the prompt of a /loop until nothing is left. For one ranked item across every kind of work use /work; for CI speed use /ci.
---

# /trippy: down to zero

Works as `/loop /trippy until all issues are resolved`. Done means: 0 open issues, 0 pull requests, 0 red main tests, 0 rejections, every app that should charge set up to charge, and every live app posted to Product Hunt, X and Reddit, apart from a short list only Joshua can finish.

## 1. Look (under a minute)
- Trippy stays on in the background: Start pressed, model Claude (Automatic), pull requests on, window hidden (`open -gj -a Trippy` starts it that way). The local model is only for offline work or tiny patches.
- `python3 ~/.claude/skills/trippy/board.py $SCRATCH/board.json` prints the counts, every pull request by kind, red main tests and the queue. If it ends with COULD NOT READ, the board is incomplete: say so.
- Trippy itself: is it running (`ps axo etime,command | grep '[T]rippy.app'`), and `~/Library/Application Support/Tripwire/`: `state.json` (each issue's stage and note), `apps.json` (every version Apple knows, and its message when it said no), `progress.json` (the counts over time). Its handoff is `trippy/docs/LOOP-HANDOFF.md`.
- `ListAgents`: another session may own a repo. `~/.claude/scripts/usage.sh`: stop at the limit Joshua named.

## 2. Order: smallest pile first
Count each pile on the board and take the smallest one to zero before starting the next. One App Store rejection goes before four red tests, and those go before twenty pull requests. Issues and pull requests are always the biggest piles, so they come last, and they are never a reason to leave a small pile waiting. Two piles of the same size: take the one higher in this list. A pile that waits on a machine or on Apple does not block the next one: start it, move on, and come back.

1. **App Store.** Rejected first, then versions stuck in PREPARE_FOR_SUBMISSION. The rules for sending are in `/distribution`.
2. **Red main.** `gh run view <id> --log-failed`. An empty log with a job marked "cancelled" never got a Mac: `gh run rerun <id> --failed`, nothing to fix. "Timed out waiting for AX loaded notification" is the simulator not starting: rerun. "Unable to find a device" on an Intel Mac means its simulators were not ready: rerun, or boot one first with `simctl bootstatus`. "My Mac's macOS 15 doesn't match" means the workflow needs `macos-26`. "Failed to CreateArtifact: ENOTFOUND" or a 503 from a download is the machine's network: rerun. Cloudflare error 10000 means the repo's key lacks Pages: Edit.
3. **Green pull requests.** Read the whole diff first, every time. Two that do the same job mean the issue was filed twice (same title, same minute): keep the better one, join both halves when they touch the same lines, and close the twin issue through the API with `state_reason=duplicate` (`gh issue close` has no such reason). Then `merge.py board.json repo#1 repo#2`. It pins each to the commit you read and refuses drafts, red, unfinished and untested ones.
4. **Red pull requests.** Compare with main first: a check that is red on both is main's problem, fix it once there. "Timed out while evaluating UI query" or "main thread busy for 30.0s" on an Intel Mac is the test, not the machine: make it read the whole screen in a loop (`try? app.snapshot()`), as the `PaywallTests` in Patois and Epiphany do. A rerun only hides it.
5. **Conflicts.** Several in one repo touching the same lines (Joshua Tree's version number, a roadmap) go into one combined branch, and the originals close when it merges. A conflict in a one-paragraph changelog (Kernel): merge it one sentence per line with `git merge-file`. Before resolving a pile, check whether a joined pull request already holds the others.
6. **Issues.** Since 2.10.0 a stuck issue in Trippy asks a question with answers to press, so nothing is "left for Joshua": answer what the code settles, and leave real choices to them. Check the live page or the code before doing anything: many are done already. Close one at a time with the proof, and delete its roadmap line in the same change. Never close in bulk.

## 3. What to look for in a diff
- It does what the issue asks, and "Part of" is honest about what is left. Merging a "Part of" does not close the issue.
- "I could not run anything here" is normal for Trippy's fixes. The tests on GitHub are the proof, so check that they cover that part of the code. Duke and Stormy never build their apps in CI: build those first.
- Anything visual gets looked at before it merges: no beige, no serif, no stock art. Where the repo has UI tests (Patois, Epiphany, Tocks, Trippy), add one that reaches the screen, checks the claim and takes a picture; the pictures come down as the run's `shots` or `mac`.
- Hold it, do not merge it, when it changes a price, a name, what is sent to Apple, or real account data.

## 4. The machine queue
- 20 jobs at once, 5 of them Macs, oldest first. One Joshua Tree push is about 100 jobs, so merge those together and last.
- A rerun keeps its place in line. Cancel runs of commits that a newer one replaced. Never cancel the newest run of a branch.
- Pull requests with only words in them need no Mac.
- If one job must go first and Joshua agrees, cancel the other Mac jobs, save their run numbers in a file, and rerun them all after. A cancelled run is not a failed test.
- A film or UI test on GitHub's Intel Macs: let the app's first start finish before the camera or the clock starts. It can take minutes.

- Before squashing a joined pull request, check each `Fixes` line: one that was never measured or pressed (a lag, a button) becomes `Part of`.
- A failed UI test is read from its screen recording before anything is rerun (`gh run download` the pictures into a new empty folder, make a sheet of frames). On 2026-12-28 that showed a real Patois bug (Check hidden under the tab bar) and a lost tap on a permission alert.
- On a slow simulator, tap a permission alert until it is gone, and reopen the app when the test store says "Subscription Unavailable".
- When the Apple silicon line is empty (jobs cancelled unstarted after 90 minutes), move the job to `macos-26-intel`.

## 5. After a merge
Close pull requests that went in through a joined one with exactly "Merged as part of #N.": Trippy reads that wording and goes on to the next part.
Merged is not deployed. Bugle (`npx wrangler@4 pages deploy --branch main`) and Ergot (`./deploy.sh`, 7 minutes) never deploy themselves. Check the live page, deploy when the workflow did not, and watch main go green. Then update the counts, the handoff, and tell Joshua in one line: issues, pull requests, red tests, rejections, each before and after.

- Releasing Trippy on the iMac: `export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer`, and push the pictures with `git -c http.postBuffer=524288000 push` (a plain push gets HTTP 400).

## 6. Money and launch
Count these as piles too.
- **Money.** Every app that is not free by choice: free download, 3-day trial, Pro $1.99 a month or $14.99 a year (`/payment`). Free by choice: Temida, Sighting, Elah, Blackcomb, Plain, Doorstock, Flamingo, Talli, Scrounger, Coda. Numbers come from `/money` and Trippy's Money page. Subscriptions go to Apple only with a yes, about one a week.
- **Launch.** Check every live app against Product Hunt (`/producthunt`), X (`/x`) and Reddit (`/reddit`), or all three with `/publish`. Old names count as listed but want renaming: Horula is Tocks, Curbfind is Scrounger, Notate is Echo, Plaintxt is Plain. Prepare everything without asking. A post goes out only after a yes to that batch, and Joshua presses Schedule or Submit where the site is theirs to press. One Product Hunt launch a day.

## Only Joshua
Money, names, a sign-in with a code, a Cloudflare key, a reply to Apple that only he can stand behind. List them once at the end. Recordings are not on this list, and he should never have to sign up for anything: `record.yml` films the iPhone app on a simulator. Always tell Apple it is a simulator.

## Rules
- Before pushing a joined Joshua Tree branch, run `tools/checks/godfile-check.sh` too and gate the push on it with `&&`: joining small changes can push a file over its line limit. Run its emulator checks one at a time, because two at once make the app grid check fail.
- Join `cd` and a recursive `grep` with `&&`: after a failed `cd` it searches the whole home folder.
- `gh api graphql --paginate` only moves on when the variable is called `$endCursor`; any other name asks for page one forever. zsh does not split `$var`, so loop over run ids with `while read`.
- One background job at a time, and commands that finish in about a minute. When Joshua says wind down, stop the subagent straight away, then save what it left unpushed.
- A pull request with a `claude-pr-steward` label belongs to PR Steward. Leave it alone and say so once.
- Never sweep from the command line while the Trippy app is sweeping.
- Auto-merge in the app stays as Joshua set it.
