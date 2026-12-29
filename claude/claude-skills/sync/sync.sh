#!/bin/bash
# sync.sh — pull + push every repo under ~/Documents/Code (and ~/mcp-servers).
# Usage: sync.sh [--clone] [repo ...]   (no names = all repos)
# Pushes only to nulljosh remotes. Never commits — dirty repos are reported for review.
ROOT=~/Documents/Code
OWNER=nulljosh
CLONE=0; [ "$1" = "--clone" ] && { CLONE=1; shift; }

if [ $# -gt 0 ]; then repos=(); for n in "$@"; do repos+=("$ROOT/$n"); done
else repos=($(find "$ROOT" ~/mcp-servers -maxdepth 3 -name .git 2>/dev/null | sed 's#/.git$##' | sort)); fi

# 1. fetch all in parallel
for r in "${repos[@]}"; do (git -C "$r" fetch -q --prune 2>/dev/null || echo "FETCHFAIL $r") & done; wait

# 2. pull/push each
for r in "${repos[@]}"; do
  n=${r#$ROOT/}; cd "$r" || continue
  url=$(git remote get-url origin 2>/dev/null)
  [ -z "$url" ] && { echo "NOREMOTE  $n"; continue; }
  git rev-parse -q --verify @{u} >/dev/null || { echo "NOUPSTREAM $n ($(git branch --show-current))"; continue; }
  read behind ahead < <(git rev-list --left-right --count @{u}...HEAD)
  dirty=$(git status --porcelain | wc -l | tr -d ' ')
  out=""
  if [ "$behind" -gt 0 ]; then
    if git pull -q --rebase --autostash 2>/dev/null; then
      if [ -n "$(git diff --name-only --diff-filter=U)" ]; then echo "CONFLICT  $n: autostash pop conflicted (stash kept) — resolve by hand"; continue; fi
      out+="pulled $behind "
    else git rebase --abort 2>/dev/null; echo "CONFLICT  $n (behind $behind, ahead $ahead) — resolve by hand"; continue; fi
  fi
  if [ "$ahead" -gt 0 ]; then
    if [[ "$url" == *"github.com"[:/]"$OWNER/"* ]]; then
      git push -q 2>/dev/null && out+="pushed $ahead " || out+="PUSHFAIL "
    else out+="ahead $ahead (not $OWNER, skipped push) "; fi
  fi
  [ "$dirty" -gt 0 ] && out+="DIRTY $dirty"
  [ -n "$out" ] && echo "$(printf '%-10s' OK) $n: $out"
done

# 3. GitHub repos not cloned locally (matched by folder name or origin, so renamed folders do not reclone)
missing=$(comm -23 <(gh repo list $OWNER --limit 300 --no-archived --source --json name -q '.[].name' | sort) \
                    <( { ls "$ROOT"; for r in "$ROOT" "$ROOT"/*; do git -C "$r" remote get-url origin 2>/dev/null; done | sed -n 's#.*[:/]'"$OWNER"'/##p' | sed 's#\.git$##'; } | sort -u))
for m in $missing; do
  if [ $CLONE = 1 ]; then git clone -q "https://github.com/$OWNER/$m.git" "$ROOT/$m" && echo "CLONED    $m"
  else echo "MISSING   $m (on GitHub, not local — rerun with --clone)"; fi
done
echo "done: ${#repos[@]} repos"
