#!/bin/bash
# bash claude/hooks/usage-taper.test.sh: the taper hook against a stand-in jmux and usage.sh, in a home of its own.
hook="$(cd "$(dirname "$0")" && pwd)/usage-taper.sh"
export HOME=$(mktemp -d); trap 'rm -rf "$HOME"' EXIT
mkdir -p "$HOME/.local/bin" "$HOME/.claude/scripts"; unset CLAUDE_TAPER_AT
R=$(( $(date +%s) + 7200 )); bad=0
meter() { printf '#!/bin/sh\nprintf "%s"\n' "$1" > "$HOME/.local/bin/jmux"; chmod +x "$HOME/.local/bin/jmux"; }
plan() { meter "5h\\\\t$1\\\\t$R\\\\n7d\\\\t$2\\\\t$((R+90000))\\\\nhold\\\\t${3:-95}\\\\nheld\\\\t0\\\\ncodex-7d\\\\t99\\\\t$R\\\\n"; }
run() { printf '{"session_id":"%s",%s"hook_event_name":"PostToolUse","tool_response":{"x":"\\"session_id\\":\\"no\\""}}' "${1:-s1}" "${2:-}" | bash "$hook"; }
check() { if printf '%s\n' "$2" | grep -qE -- "$3" && { [ -z "$2" ] || printf '%s' "$2" | python3 -m json.tool >/dev/null; }; then echo "PASS $1"; else echo "FAIL $1 (got: $2)"; bad=1; fi; }
plan 89 20;      check "silent under 90%, whatever Codex is at" "$(run)" '^$'
plan 90 20;      check "eases off at 90%" "$(run)" 'at 90% of its 5-hour limit, resets .*Ease off'
plan 93 20;      check "...once" "$(run)" '^$'
                 check "...in each session" "$(run s2)" 'Ease off'
                 check "...and each subagent" "$(run s1 '"agent_id":"a1",')" 'Ease off'
plan 95 20;      check "wraps up at 95%" "$(run)" 'at 95% .*Wrap up now'
                 check "...once per point" "$(run)" '^$'
plan 96 20;      check "...and again at the next" "$(run)" 'at 96% .*Wrap up now'
plan 10 97;      check "the fuller limit counts" "$(run)" 'at 97% of its weekly limit'
plan 81 20 80;   check "jmux's own line moves it" "$(run)" 'at 81% .*Wrap up now'
plan 91 20 off;  check "with holding off it still tapers at 95" "$(run s3)" 'at 91% .*before 95%'
plan 60 20;      check "CLAUDE_TAPER_AT wins" "$(CLAUDE_TAPER_AT=60 run)" 'at 60% .*Wrap up now'
meter "none\\\\tnot reported yet\\\\nhold\\\\t95\\\\n"
                 check "no numbers, no words" "$(run)" '^$'
echo 'echo "session 96% (resets Sat 22:49) CRITICAL | weekly_all 50% | weekly_scoped[Fable] 99%"' > "$HOME/.claude/scripts/usage.sh"
                 check "without jmux's meter it asks usage.sh" "$(run)" 'at 96% of its 5-hour limit, resets Sat 22:49\. Wrap up now'
echo 'echo ran >> "$HOME/ran"; exit 1' > "$HOME/.claude/scripts/usage.sh"; rm -f "$HOME/.cache/claude-usage-taper"
run >/dev/null; run >/dev/null; check "...once a minute when it fails" "\"$(wc -l < "$HOME/ran" | tr -d ' ')\"" '"1"'
exit $bad
