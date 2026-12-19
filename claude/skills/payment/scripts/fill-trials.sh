#!/bin/zsh
# fill-trials.sh <subscription id>...: adds the 3-day trial in any country plans.sh missed because Apple timed out.
set -u
export ASC_TIMEOUT=${ASC_TIMEOUT:-120s}
T=${0:A:h}/../assets/territories.txt
have(){ asc subscriptions offers introductory list --subscription-id $1 --paginate --output json </dev/null 2>/dev/null | python3 -c "
import base64,json,sys
for o in json.load(sys.stdin)['data']: print(json.loads(base64.urlsafe_b64decode(o['id']+'==='))['i'])"; }   # the country is inside the offer id
for id in $@; do
  comm -23 <(tr ', ' '\n\n' < $T | sed '/^$/d; s/^XKS$/XK/' | sort -u) <(have $id | sed 's/^XKS$/XK/' | sort -u) | while read c; do
    [ $c = XK ] && c=XKS
    asc subscriptions offers introductory create --subscription-id $id --territory $c --offer-duration THREE_DAYS --offer-mode FREE_TRIAL --number-of-periods 1 --output json </dev/null >/dev/null 2>/tmp/fill.err || { echo "$c:"; tail -1 /tmp/fill.err; }
  done
  echo "$id  trial in $(have $id | sort -u | wc -l | tr -d ' ') territories"
done
