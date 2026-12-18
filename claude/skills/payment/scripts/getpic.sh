#!/bin/zsh
# getpic.sh <repo> <run id>: the paywall picture from a <repo>-pro test run, full size and small (look at the small one), plus the PR's checks
S=${PRO_DIR:-$HOME/.cache/pro-shots}; mkdir -p $S; d=$S/shots-$1-$2; mkdir -p $d
gh run download $2 -R nulljosh/$1 -D $d </dev/null 2>&1 | tail -1
m=$(find $d -name manifest.json | head -1)
p=$(python3 -c "
import json,sys
for t in json.load(open(sys.argv[1])):
  for a in t['attachments']:
    if a['suggestedHumanReadableName'].startswith('paywall'): print(sys.argv[1].rsplit('/',1)[0]+'/'+a['exportedFileName'])" $m | head -1)
cp "$p" $S/$1-paywall.png; sips -Z 900 "$p" --out $S/$1-small.png >/dev/null
gh pr view $1-pro -R nulljosh/$1 --json number,mergeable --jq '"\(.number) \(.mergeable)"' </dev/null
gh pr checks $1-pro -R nulljosh/$1 </dev/null | cut -f1,2
echo $S/$1-small.png
