---
name: sync
description: Sync every repo with GitHub — fetch, pull (rebase+autostash), push, clone GitHub repos missing locally, then review and commit+push dirty work. Use for /sync, "sync with github", "git pull and push everything", "sync the codebase", "anything unpushed?", or before switching machines/accounts.
---

# /sync — pull + push every repo

Repos live in `~/Documents/Josh/Code/*` (plus `~/mcp-servers/*`, `_external/*`). Owner is `nulljosh`.

1. **Run the script** (≈1 min, parallel fetch):
   ```
   ~/.claude/skills/sync/sync.sh --clone        # all repos, clone missing
   ~/.claude/skills/sync/sync.sh talli plan     # just these
   ```
   It pulls behind repos (`--rebase --autostash`), pushes ahead repos (nulljosh remotes only — never `_external`/forks of others), clones GitHub repos not on disk, and **never commits**. Silent = already in sync. Do not redirect its output to /dev/null.

2. **Read the report lines**:
   - `CONFLICT` — rebase aborted, repo untouched. `git log --oneline @{u}...HEAD` both sides, resolve, push. Ask Joshua only if the conflict is a real content choice.
   - `PUSHFAIL` / `FETCHFAIL` — usually renamed/deleted remote or auth; check `gh repo view nulljosh/<repo>`, report, don't dig.
   - `NOUPSTREAM` — `git push -u origin <branch>` if it's his repo.
   - `DIRTY n` — go to step 3.

3. **Dirty repos**: `git diff` + `git status --short` first.
   - Real changes → stage the specific files (never `-A`), commit with a message describing the diff, push (standing "always ship" rule).
   - Build junk (`.build/`, `DerivedData`, `node_modules`, screenshots, `.xcarchive`) → leave; add to `.gitignore` if it keeps coming back.
   - `.env`, keys, credentials → never commit; flag.
   - Generated files (e.g. journal `_includes/graphs/*`) → commit with the source they belong to.

4. **Verify**: rerun the script — every repo silent except intentional skips.

5. **Report** tl;dr: pulled X, pushed Y, cloned Z, committed W, still broken.

No subagents — it's one loop. If usage is high, pass repo names instead of sweeping all.
