---
description: Shrink the GitHub repo list. Sorts every repo into keep, fold or delete, shows the plan, and acts only on a yes. `/repos` is a dry run, `/repos go <names>` does the named ones
---

Fewer repos. Do it yourself, no subagents. With no arguments this is a dry run: read only, change nothing.

**The rule:** a repo earns its place with a store listing or a live domain. Without one it is a folder in `labs`. Two repos holding the same product become one.

## Dry run
1. `gh repo list nulljosh --limit 300 --json name,visibility,isFork,pushedAt,diskUsage,homepageUrl,description,stargazerCount`
2. `asc apps list --paginate` for app records, then `https://itunes.apple.com/lookup?id=<ids>&country=ca` (and `us`) for what is really live. A record is not a listing. Match apps to repos by the ids and old names in the root `CLAUDE.md`.
3. Put every repo in one group:
   - **Keep**: live on the store, waiting on Apple, or a live domain with its own job.
   - **Fold**: no listing and no domain (into `labs`), or the same product as another repo (into that one).
   - **Delete**: already merged elsewhere.
4. For each fold or delete, prove nothing is lost. `git fetch` first, then check:
   - files whose content is not in the target (compare blob hashes from `git ls-files -s`)
   - branches with commits not on main, stashes, dirty files, ignored files such as `.env` or attachments
   - open PRs, issues, releases, and links to the repo from the Homebrew tap, sites and store listings
   - pushed in the last day: another session may be in it, so flag it
5. Report: the counts, one line per fold or delete with what blocks it, then ask for a yes that names the repos.

## `go <names>`
Only the repos named in the yes. One at a time:
1. Repeat step 4. Anything unmerged gets moved first, or the repo is skipped.
2. Back up: `git clone --mirror` into `_attic/repos/<name>.git`, then `git -C <mirror> fsck`. No good mirror, no delete.
3. Fold: clone fresh into the scratchpad, `git archive HEAD | tar -x -C <target>/<name>`, check that no secrets come along, move its workflows to the target's `.github/workflows/<name>-*.yml` with fixed paths, run its tests, commit and push.
4. Fix every link to the old repo, and its row in the root `CLAUDE.md`.
5. If it has a site, deploy from the new place and check that it loads.
6. `gh repo delete nulljosh/<name> --yes`. If the token lacks `delete_repo`, say so and stop.
7. Move the old local folder to `_attic/`. Never `rm` it, it can hold ignored files.

Never fold a private repo into a public one. Never touch `jt-*` worktrees, `vault`, or a repo another session is working in. Never archive.

Report in two lines: what went, and the new count.
