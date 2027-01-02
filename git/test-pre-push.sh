#!/bin/bash
# Checks the push gate against a throwaway repo and remote.
set -eo pipefail
hooks=$(cd "$(dirname "$0")/hooks" && pwd)
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
git init -q --bare "$t/remote"; git init -q -b main "$t/repo"; cd "$t/repo"
git config core.hooksPath "$hooks"; git config user.name t; git config user.email t@example.com
git config commit.gpgsign false; git remote add origin "$t/remote"
save() { git add -A; git commit -qm "$1"; }
push() { git push origin "$@" 2>&1; }
die() { echo "FAIL: $1"; exit 1; }

echo a > a; save none; push main >/dev/null || die "a repo with no .gate should push"
export FAKE_API_KEY=x
echo '[ -z "${FAKE_API_KEY:-}" ]; grep -q good a' > .gate; save bad
echo good > a # fixed on disk, not committed
push main >/dev/null && die "a failing commit got through behind an unsaved fix"
save good; out=$(push main) && [[ $out == *'gate: passed'* ]] || die "a good commit was refused: $out"
out=$(push main:again) && [[ $out == *'already passed'* ]] || die "the same tree was checked twice: $out"
push :again >/dev/null || die "deleting a branch was refused"
[ "$(git worktree list | wc -l)" -eq 1 ] || die "a temp checkout was left behind"
echo "push gate: ok"
