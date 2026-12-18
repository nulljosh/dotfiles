#!/bin/bash
# /work's gather step: one block per repo with what is waiting in it. Read-only, headless, about a minute.
# Prints: the repo, its default branch's last CI result, open PRs, the "Next" list of docs/LOOP-HANDOFF.md,
# and the first open items of its roadmap. The ranking is the skill's job, not this script's.
CODE="${CODE:-$HOME/Documents/Josh/Code}"; [ -d "$CODE" ] || CODE="$HOME/Documents/Code"
for d in "$CODE"/*/; do
  r=$(basename "$d"); [ -d "$d/.git" ] || continue
  case "$r" in _external|labs) continue;; esac
  slug=$(git -C "$d" remote get-url origin 2>/dev/null | sed -E 's#.*github.com[:/]##; s#\.git$##')
  echo "=== $r ($slug)"
  if [ -n "$slug" ]; then
    gh run list -R "$slug" --branch "$(git -C "$d" symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#origin/##' || echo main)" \
      --limit 1 --json workflowName,conclusion,createdAt -q '.[]|"ci: \(.workflowName) \(.conclusion) \(.createdAt[:10])"' 2>/dev/null
    gh pr list -R "$slug" --limit 5 --json number,title,updatedAt -q '.[]|"pr: #\(.number) \(.title) (\(.updatedAt[:10]))"' 2>/dev/null
  fi
  h=$(ls "$d"docs/LOOP-HANDOFF.md "$d"docs/loop-handoff.md 2>/dev/null | head -1)
  [ -n "$h" ] && awk '/^## Next/{f=1;next} /^## /{f=0} f && /^[0-9]+\./' "$h" | head -5 | sed 's/^/next: /' | cut -c1-220
  m=$(ls "$d"roadmap.md "$d"ROADMAP.md "$d"docs/roadmap.md "$d"docs/ROADMAP.md 2>/dev/null | head -1)
  [ -n "$m" ] && grep -E '^\s*- \[ \]|^\s*[0-9]+\. ' "$m" | head -5 | sed 's/^ */roadmap: /' | cut -c1-200
done
