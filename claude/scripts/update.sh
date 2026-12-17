#!/usr/bin/env bash
# /update: brew first (it relinks rbenv, fnm, uv and rust), then every other updater at once.
# Each lane prints the moment it finishes. Logs stay in ~/.claude/cache/update/ so a timeout loses nothing.
export HOMEBREW_NO_ENV_HINTS=1
L=~/.claude/cache/update; rm -rf "$L"; mkdir -p "$L"

run() { # run <name> <shell snippet>
  local n=$1 s=$SECONDS rc m
  bash -c "$2" >"$L/$n.log" 2>&1; rc=$?
  [ "$rc" = 0 ] && m=ok || m="FAILED ($rc)"
  { printf '\n== %s: %s, %ss\n' "$n" "$m" $((SECONDS - s))
    case $n in
      brew) grep -E '^==> Upgrading|^  [^ ]+ -> |^Warning|^Error' "$L/$n.log" | head -60 ;;
      *)    tail -n "$([ "$rc" = 0 ] && echo 4 || echo 15)" "$L/$n.log" ;;
    esac; } >"$L/$n.out"
  cat "$L/$n.out" # ponytail: one cat per lane keeps parallel reports from interleaving
}

# A failed cask (sudo, no TTY) must not skip cleanup or doctor; the lane's status is the upgrade's.
run brew 'brew update; brew upgrade --greedy; rc=$?; brew autoremove; brew cleanup --prune=7; brew doctor; exit $rc'

# Non-login shells miss these, and then gem is the system one and rustup is not found.
export PATH="$HOME/.rbenv/shims:$HOME/.cargo/bin:$PATH"
command -v fnm >/dev/null && eval "$(fnm env --shell bash)"
run node   'npm update -g; rc=$?; fnm install --lts && fnm default lts-latest || rc=1; exit $rc' &
run ruby   'gem update --system --no-document && gem update --no-document; rc=$?; /opt/homebrew/bin/gem update --no-document || rc=1; echo "ruby: $(rbenv version-name) now, $(rbenv install -l | grep -E "^[0-9]+\.[0-9]+\.[0-9]+$" | tail -1) available"; exit $rc' &
run rust   'rustup update' &
run uv     'uv tool upgrade --all' &
run claude 'claude update' &
run macos  'softwareupdate -l 2>&1 | grep -E "^\* |No new software"' &
wait
