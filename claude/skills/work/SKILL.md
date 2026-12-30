---
name: work
description: Pick up the most important open work across every repo. Rebuilds the queue fresh each run from memory's open threads, every repo's roadmap and loop handoff, CI and open PRs; drops what is done or expired; ranks it; keeps a separate "needs Joshua" list; then does the top item. Use for /work, "work until X", "what's next", "pick something up", "keep going", or as the prompt of a /loop.
---

# /work: one ranked queue, then the top item

The queue is rebuilt every run. Never trust an old list: open threads go stale and roadmaps hold work no session wrote down.

1. **Usage first.** `~/.claude/scripts/usage.sh`. Stop at the limit the user gave (default: 90% of the 5-hour window or 75% of the week).
2. **Gather** (about a minute, read-only): `~/.claude/skills/work/gather.sh > $SCRATCH/queue.txt`. Then read memory's `project-open-threads.md`.
3. **Prune.** Drop anything done, past its date or superseded (check the repo or `gh` before dropping, not memory alone). Fix open-threads in place when an entry is dead.
4. **Rank**, top first:
   1. Red CI on a default branch, a broken live site or app, a failing deploy.
   2. Money or users waiting: store review changes, BCGD, invoices, anything with a date this week.
   3. The active loops' handoff lists (Joshua Tree, Vancouver Vice, whatever has a `docs/LOOP-HANDOFF.md` touched in the last two weeks).
   4. Roadmap items, newest project activity first.
5. **Split off "needs Joshua"**: anything only he can do (2FA, signing on his Mac, a purchase, an email to someone else, a yes on a major version). List it once in the reply, never stall on it, never ask while he is away.
6. **Do the top item** to shipped (PR, green CI, deploy), then the next. One PR at a time per repo; mind the shared runner cap (no second repo's heavy CI while one is running).
7. **Report** in one line: what shipped, what is next, the needs-Joshua count.

Rules: headless only (no Safari, no game windows), terse replies, update each repo's handoff as state changes, and let `/checkpoint` rewrite open-threads at the end.
