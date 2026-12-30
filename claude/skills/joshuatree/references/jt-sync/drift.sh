#!/bin/bash
# drift.sh: for each Joshua Tree app that came from one of our repos, how many commits that repo has made since the OS copy last changed.
C=~/Documents/Code; J=$C/joshuatree; git -C $J fetch -q origin
printf "%-11s %-10s %-12s %s\n" "OS app" repo "OS copy" "commits since"
while read -r app repo; do
  git -C $J cat-file -e origin/main:user/$app.c 2>/dev/null || { echo "$app: no user/$app.c on main"; continue; }
  [ -e $C/$repo/.git ] || { echo "$app: no $repo checkout"; continue; }
  d=$(git -C $J log -1 --format=%cI origin/main -- user/$app.c)
  git -C $C/$repo fetch -q 2>/dev/null
  printf "%-11s %-10s %-12s %s\n" $app $repo ${d%T*} $(git -C $C/$repo rev-list --count --since="$d" origin/HEAD 2>/dev/null || git -C $C/$repo rev-list --count --since="$d" HEAD)
done <<P | sort -k4 -nr
quotes coda
tonchi patois
epiphany epiphany
stocks_pi epiphany
hikko melete
curbfind scrounger
windgate airwell
hamurabi hamurapi
toroid sockeye
keyrate keyrate
clock tocks
weather_pi stormy
portfolio nulljosh.github.io
atlin atlin
bugle bugle
cartons cartons
comfrey comfrey
costanza costanza
davey davey
doorstock doorstock
echo echo
elah elah
eponym eponym
flamingo flamingo
gastown gastown
lantern dusk
mailbag mailbag
pan pan
panes jmux
plain plain
ringtails ringtails
sighting sighting
talli talli
temida temida
trippy trippy
vice vancouvervice
P
