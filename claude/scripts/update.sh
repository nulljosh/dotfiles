#!/usr/bin/env bash
# /update: every package manager at once, one summary. Lanes are independent; brew steps stay in order.
export HOMEBREW_NO_ENV_HINTS=1
command -v fnm >/dev/null && eval "$(fnm env --shell bash)"
L=$(mktemp -d); trap 'rm -rf "$L"' EXIT

lane() { # lane <name> <shell snippet>
  ( s=$SECONDS; bash -c "$2" >"$L/$1.log" 2>&1; echo $? >"$L/$1.rc"; echo $((SECONDS - s)) >"$L/$1.t" ) &
}

lane brew   'brew update && brew upgrade --greedy && brew autoremove && brew cleanup --prune=7 && { brew doctor; true; }'
lane node   'npm update -g; fnm install --lts && fnm default lts-latest'
lane ruby   'gem update --system && gem update; echo "ruby: $(rbenv version-name) now, $(rbenv install -l | grep -E "^[0-9]+\.[0-9]+\.[0-9]+$" | tail -1) available"'
lane rust   'rustup update'
lane uv     'uv self update && uv tool upgrade --all'
lane claude 'claude update'
lane macos  'softwareupdate -l 2>&1 | grep -E "^\* |No new software"'
wait

for f in "$L"/*.rc; do
  n=$(basename "$f" .rc); rc=$(<"$f")
  [ "$rc" = 0 ] && m="ok" || m="FAILED ($rc)"
  printf '\n== %s: %s, %ss\n' "$n" "$m" "$(<"$L/$n.t")"
  case $n in
    brew) grep -E '^==> Upgrading|^  [^ ]+ -> |^Warning|^Error' "$L/$n.log" | head -60 ;;
    *)    tail -n "$([ "$rc" = 0 ] && echo 4 || echo 15)" "$L/$n.log" ;;
  esac
done
