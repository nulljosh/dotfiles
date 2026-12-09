# Home (~/)

Machine-level config for Joshua's Macs. This file is public (dotfiles repo): no personal email, phone, money or family details here.

## Machines
- Mac Mini M4 (`/Users/joshua`): code in `~/Documents/Code` (the labs repo, other repos nested and gitignored). Fish at `/opt/homebrew/bin/fish`.
- Shared iMac (`/Users/brian`, macOS 13, 8 GB): code in `~/Documents/Josh/Code`, repos as siblings. No Homebrew; tools live in `~/.local/bin`. Never load local models here.

## Replies
Punchy and direct. One line by default, under 10 words for status and wrap-ups. No headers, tables or bullet walls unless asked.

## Subagents
Don't fan out. One at a time, two max and only when asked. A wide parallel launch burns the usage window in minutes. Let a running one finish.

## No background automation
No crontab, watchdog or auto-commit daemon. "Push after passing changes" is a per-session habit, not a daemon.

## APIs before browsers
Try, in order: `gh`, `vercel`, `supabase`, `asc`, `wrangler`/Cloudflare API, `curl`, the Google MCPs. Open a browser only for visual checks, OAuth-only flows or UI with no API, and then in a new tab, never the active one.

## Codebase
All project work lives under the code folder above; see its `CLAUDE.md`. A project gets its own GitHub repo only once it has a store listing or live domain; before that it's a folder in `labs`. No `-private` twin repos, no archived repos (delete), and a rename removes the old folder.

## Writing (journal, landing pages, store copy)
Plain natural English. No jargon, no AI voice ("delve", "leverage", "seamlessly", "it's not just X, it's Y"), no em dashes, no emojis. Journal: few, big entries, one per few months; merge new work into the current period's entry.

## Skills
- `~/.agents/skills/` (from `dotfiles/claude/skills`) is the shared Claude and Codex store and the source of truth; `~/.claude/skills/` links into it. Retired skills go to `skills-archive/`, never both.
- `/codex-sync`: `~/.agents/skills/codex-sync/SKILL.md`.
- Apple Notes and Mail: `~/.agents/skills/inbox-ingest/SKILL.md` (`ingest`, `notes-cleanup`, `journal`; read only the requested procedure). Mail alone: `mail-ingest`. Quit Notes and Mail after any sweep.
