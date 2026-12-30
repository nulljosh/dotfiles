---
description: Full machine and session doctor run: updates, brew doctor, disk, git sweep, then checkpoint
---

Run the whole doctor run, in order, and report one TLDR at the end.

1. Updates and health (output below, do not rerun):

!`~/.claude/scripts/update.sh; df -h / | tail -1`

2. Flag anything from step 1 that needs me: brew doctor warnings, failed upgrades, disk under 6GB free, pending macOS updates.
3. Follow `~/.agents/skills/git-sweep/SKILL.md` (unpushed or uncommitted work across ~/Documents/Code).
4. Run the `save` skill.
