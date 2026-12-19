#!/bin/zsh
# plans.sh <app id> <bundle>.pro "<Name> Pro" "<description>" "<review note>" [group id, when it already exists]
# Makes the yearly and monthly plans with a 3-day free trial. Safe to run again: existing plans are reconciled, not doubled.
set -u
export ASC_TIMEOUT=${ASC_TIMEOUT:-120s}   # Apple can take over a minute to copy a trial to every country
T="$(cat ${0:A:h}/../assets/territories.txt)"
get(){ python3 -c "
import json,sys
d=json.loads(sys.stdin.read() or '{}')
for s in d.get('steps',[]):
    if s['name']=='$1': print(s.get('id',''))"; }
same=(--locale en-US --price-territory USA --territories "$T" --available-in-new-territories --review-note "$5" --description "$4" --no-verify --output json)
group=${6:-}
if [ -n "$group" ]; then g=(--group-id $group); else g=(--app $1 --group-reference-name "$3" --group-locale en-US --group-display-name "$3"); fi
Y=$(asc subscriptions setup $g --reference-name "$3 Yearly" --product-id "$2.yearly" --display-name "$3 Yearly" --subscription-period ONE_YEAR --price 14.99 --group-level 1 $same 2>/tmp/plans.err)
[ -n "$group" ] || group=$(print -r -- "$Y" | get ensure_group)
[ -n "$group" ] || { echo "no group made"; tail -3 /tmp/plans.err; exit 1; }
asc subscriptions setup --group-id $group --reference-name "$3 Monthly" --product-id "$2.monthly" --display-name "$3 Monthly" --subscription-period ONE_MONTH --price 1.99 --group-level 2 $same >/dev/null 2>/tmp/plans.err || tail -3 /tmp/plans.err
asc subscriptions list --group-id $group --output json 2>/dev/null | python3 -c "
import json,sys
for d in json.load(sys.stdin)['data']: print(d['id'], d['attributes']['productId'], d['attributes']['state'])" | while read id product state; do
  asc subscriptions offers introductory create --subscription-id $id --all-territories --offer-duration THREE_DAYS --offer-mode FREE_TRIAL --number-of-periods 1 --output json >/tmp/plans.out 2>/tmp/plans.err || tail -2 /tmp/plans.err
  n=$(asc subscriptions offers introductory list --subscription-id $id --paginate --output json 2>/dev/null | grep -o '"duration":"THREE_DAYS"' | wc -l | tr -d ' ')
  echo "group $group  $product  $id  $state  trial in $n territories"
  [ "$n" -ge 174 ] || ${0:A:h}/fill-trials.sh $id   # Apple timed out part way
done
