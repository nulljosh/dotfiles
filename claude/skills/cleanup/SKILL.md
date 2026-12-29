---
name: cleanup
description: Disk space only, not code or repos. Free disk space hard: mole deep clean + Xcode/dev cache purge. Use when disk is low, the user asks to free space, or invokes /cleanup.
---

# /cleanup — reclaim disk space

## Quick mode (default, "quick cleanup" / low disk)

One backgrounded command, ~10 GB in under 2 min (measured 2026-09-06: 11 → 21 GB free). Run `df -h /System/Volumes/Data` before and after — NOT `df -h /`, that's the read-only system volume and barely moves. macOS Settings → Storage lags reality by tens of GB and shouldn't be trusted either; `diskutil apfs list` (Capacity In Use By Volumes) is the ground truth if you need to sanity-check it.

```
rm -rf ~/Library/Developer/Xcode/DerivedData/*
brew cleanup --prune=all -q; rm -rf ~/Library/Caches/Homebrew/*
npm cache clean --force
rm -rf ~/Library/Caches/pip ~/Library/Caches/Yarn ~/Library/Caches/com.apple.dt.Xcode
xcrun simctl delete unavailable
rm -rf ~/.Trash/*      # fish: may say "no matches found" when already empty, harmless
```

Wins by size on this machine: DerivedData (6 GB), brew cache + prune (2.4 GB + 2.3 GB), npm cache (1.6 GB). Everything else is noise; skip it in quick mode.

Run it with `run_in_background` and a 300 s timeout so `brew cleanup` doesn't stall the turn.

## Disk at zero (ENOSPC)

When the disk is 100% full, Bash itself fails with `ENOSPC ... mkdir /private/tmp/claude-501/...` because the sandbox can't create its scratch dir. Run the first `rm -rf` of DerivedData and caches with `dangerouslyDisableSandbox: true`; once a few GB are back, everything works normally again.

Why it happens (2026-09-21): free space sat around 10 GB and swap lives in the same APFS container, so one heavy local LLM or training job balloons swap and takes the disk to zero. Prevention is headroom, not a daemon: keep 20+ GB free. The LaCie is gone (2026-11-11, now his dad's); there is no external drive until he buys a new one, so never suggest moving data off the internal disk. Steam and Epic in Application Support are dangling symlinks to it. Second tier safe caches (never `uv cache clean`, other sessions run live envs from it): `~/Library/Caches/org.swift.swiftpm`, `~/.gradle/caches`, `~/.cache/mole`. Simulator runtimes are hidden disk images (`xcrun simctl runtime list`), watchOS alone is 9 GB.

A staged macOS beta update can hold tens of GB that `du` cannot see (2026-12-01: an MSUPrepareUpdate snapshot plus a 22GB Preboot volume, about 60GB the Data volume reports as used). Restarting to install it frees that space, so check `diskutil apfs list` before deleting anything else.

In zsh, `rm -rf ~/.Trash/*` aborts the whole command line with "no matches found" when Trash is already empty, so nothing after it runs. Put it last, or guard it with `setopt nullglob` or `rm -rf ~/.Trash/* 2>/dev/null; true`.

## Full mode (only when quick mode isn't enough)

1. **Mole deep clean** (brew, `mole` or `mo` on PATH): `mole clean --dry-run` to preview. NO `--yes` flag, NO headless mode — it blocks on a TTY prompt. Tell the user to run it in a terminal themselves.
2. **Simulators**: `du` on ~/Library/Developer/CoreSimulator/Devices reports 40+ GB but that's APFS clones; erasing every simulator reclaims ~1 GB. Not worth it.
3. **Package caches**: `pod cache clean --all` if present. Never `uv cache clean`.
4. **Logs**: `rm -rf ~/Library/Logs/*`.
5. **Ollama**: `ollama list` — flag models unused >30 days, don't auto-delete.
6. **Report**: top 5 remaining hogs via `du -xh -d2 ~ 2>/dev/null | sort -hr | head`.
7. **Media hoards** (~/TV, ~/Movies, ~/Music/Music): confirm contents and get explicit go-ahead before deleting — don't assume genre or that it's disposable (2026-09-11: ~/TV was assumed all-anime, actually had Cobra Kai + Family Guy too; user still said nuke it, but ask first).
8. **Local LLM models** (~/.ollama/models, ~/models, anything feeding a local server like oMLX): these are active tooling, not cache — never auto-delete, only flag size.

## Never delete
User documents, ~/Documents/Code, iCloud data. `~/Library/Developer/Xcode/Archives` holds shipped app archives — ask first (it was wiped without asking on 2026-09-06; don't repeat that). Same for `~/Library/Application Support/Claude/vm_bundles` (Claude Desktop sandbox VM images, not cache) and any per-app Application Support directory (Steam, etc.) — real data, ask first.
