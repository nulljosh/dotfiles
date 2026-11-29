---
name: ci-green
description: Cycle through every GitHub repo, find the red CI runs on main, and fix them one repo at a time with a Haiku subagent until all are green. Use for /ci-green, "make CI green", "fix all the failing builds", "loop through all repos and fix CI".
---

# ci-green

Goal: every repo's latest run on its default branch is green. Honest green only: no retries, no wider timeouts, no skipped tests, no deleted checks. Fix the code or the workflow.

## Rules
- One subagent at a time, Haiku, sequential. Never fan out. Let one finish before the next.
- Pull before touching a repo. Commit and push fixes without asking. Never `git push --force`.
- A repo with no workflows is skipped, not "fixed" by adding one.
- Deploys are manual (`wrangler`), a push deploys nothing. Don't deploy here.
- Report a gate (missing secret, billing, Apple side) instead of faking green.

## Procedure
1. Survey: for each repo from `gh repo list nulljosh --limit 200 --no-archived`, take `gh run list -R nulljosh/<r> --branch <default> --limit 1 --json conclusion,status`. Keep `failure`, `cancelled`, `timed_out`.
2. Find the local folder under `~/Documents/Code/<r>` (labs repo folders like `homeqi` are CI'd by `.github/workflows/<name>-*.yml` in labs, so check labs runs too). Missing folder: `gh repo clone`.
3. For each red repo, in order, spawn one Haiku agent with: repo, folder, failing run id, and the rules above. It runs `gh run view <id> --log-failed`, fixes the root cause, runs the repo's tests locally if cheap, commits, pushes, then `gh run watch` and reports `green` or the blocker in one line.
4. Re-survey. Repeat for any still red, max 3 passes per repo, then report it as blocked.
5. Finish with one line: N green, list of blocked with reason.
