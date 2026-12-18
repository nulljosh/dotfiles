#!/bin/zsh
# ship.sh <repo> <pr> <yearly id> <monthly id>: picture onto both plans, then merge if both are ready. Look at the picture first (getpic.sh)
S=${PRO_DIR:-$HOME/.cache/pro-shots}; export ASC_TIMEOUT=60s; ok=0
for i in $3 $4; do
  asc subscriptions review screenshots create --subscription-id $i --file $S/$1-paywall.png --output json </dev/null >/dev/null 2>&1
  st=$(asc subscriptions view --id $i --output json </dev/null | grep -o '"state":"[A-Z_]*"' | head -1); echo $st; [[ $st == *READY_TO_SUBMIT* ]] && ok=$((ok+1))
done
[ $ok = 2 ] || { echo "not merging"; exit 1; }
gh pr merge $2 -R nulljosh/$1 --squash </dev/null 2>&1 | tail -1
gh pr view $2 -R nulljosh/$1 --json state --jq .state </dev/null
