#!/bin/bash
# Taper off near the Claude plan limit. jmux holds new prompts at 95%, but a turn already under way keeps spending,
# so this runs after every tool call: at 90% it says to ease off, at 95% to wrap up and stop. Silent below that.
# The numbers come from jmux's plan meter (local, free), else from usage.sh. The line is jmux's own
# (`jmux usage hold 90` moves both), or CLAUDE_TAPER_AT. No jq: the iMac doesn't have it.
in=$(cat)
field() { printf '%s' "$in" | grep -oE "\"$1\" *: *\"[A-Za-z0-9_-]+\"" | head -1 | sed 's/.*"\([^"]*\)"$/\1/'; }
sid=$(field session_id); agent=$(field agent_id)

# One line per limit: name, percent used, when it resets.
jmux="$HOME/.local/bin/jmux"; [ -x "$jmux" ] || jmux=$(command -v jmux)
[ -n "$jmux" ] && seen=$("$jmux" usage 2>/dev/null)
now=$(printf '%s\n' "$seen" | awk -F'\t' '$1=="5h" || $1=="7d" { print ($1=="5h" ? "5-hour" : "weekly") "\t" $2 "\t" $3 }')
if [ -z "$now" ] && [ -f "$HOME/.claude/scripts/usage.sh" ]; then
  # At most once a minute, also when it fails: this runs on every tool call.
  cache="$HOME/.cache/claude-usage-taper"; mkdir -p "$HOME/.cache"
  if [ $(( $(date +%s) - $(stat -f %m "$cache" 2>/dev/null || echo 0) )) -ge 60 ]; then
    touch "$cache"; bash "$HOME/.claude/scripts/usage.sh" > "$cache" 2>/dev/null
  fi
  now=$(tr '|' '\n' < "$cache" | sed -nE 's/^ *(session|weekly_all) ([0-9]+)[0-9.]*%( \(resets ([^)]*)\))?.*/\1	\2	\4/p' | sed 's/^session/5-hour/; s/^weekly_all/weekly/')
fi
[ -n "$now" ] || exit 0

at=${CLAUDE_TAPER_AT:-$(printf '%s\n' "$seen" | awk -F'\t' '$1=="hold" { print $2 }')}
case "$at" in ''|*[!0-9]*) at=95 ;; esac
IFS=$'\t' read -r name pct reset <<< "$(printf '%s\n' "$now" | sort -t$'\t' -k2,2nr | head -1)"
[ "$pct" -ge $((at - 5)) ] 2>/dev/null || exit 0

# Easing off is said once per window; past the line, again at every point. Each subagent hears it for itself.
if [ "$pct" -ge "$at" ]; then key="stop $pct $name $reset"; else key="ease $name $reset"; fi
dir="$HOME/.claude/state"; mkdir -p "$dir"; f="$dir/taper-${sid:-none}${agent:+-$agent}"
[ "$(cat "$f" 2>/dev/null)" = "$key" ] && exit 0
printf '%s\n' "$key" > "$f"
find "$dir" -name 'taper-*' -mtime +8 -delete 2>/dev/null

case "$reset" in ''|*[!0-9]*) ;; *) reset=$(date -r "$reset" '+%a %H:%M') ;; esac
where="Claude plan at $pct% of its $name limit${reset:+, resets $reset}."
if [ "$pct" -ge "$at" ]; then
  msg="$where Wrap up now: finish only the step you are on, start nothing new, no subagents. Leave the work so it can be picked up (save it, and commit if you normally would here), then stop and say in a line or two what is left and when the limit resets. A loop waits for the reset. If the user has already said to carry on past the limit, do that, as cheaply as you can."
else
  msg="$where Ease off: no subagents, no wide reads or searches, no optional extras. Get what is in progress to a good stopping point before $at%."
fi
printf '{"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":"[usage] %s"}}\n' "$msg"
