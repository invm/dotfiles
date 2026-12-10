#!/bin/sh
cmd=$(jq -r '.tool_input.command // ""')
case "$cmd" in
  *"git commit"*|*"gh pr create"*) ;;
  *) exit 0 ;;
esac
for n in $(printf '%s' "$cmd" | grep -Eio '(close[sd]?|fix(e[sd])?|resolve[sd]?)[: ]+#[0-9]+' | grep -Eo '[0-9]+'); do
  c=$(gh api "repos/{owner}/{repo}/issues/$n/sub_issues" --jq length 2>/dev/null) || continue
  if [ "${c:-0}" -gt 0 ]; then
    echo "Blocked: #$n is a map (it has sub-issues). Name only the ticket number; the map closes only after the owner approves." >&2
    exit 2
  fi
done
exit 0
