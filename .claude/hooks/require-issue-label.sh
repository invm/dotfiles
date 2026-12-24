#!/bin/sh
labeled=$(jq -r '
  .tool_input.command // ""
  | (split("gh issue create")[1:] | all(test("(--label|-l)[ =][^ -]")))
    and (split("gh api")[1:] | map(select(test("issues[\\s\\S]*title="))) | all(test("labels(\\[\\])?=")))
')
[ "$labeled" = false ] || exit 0
echo "Blocked: issue without a label. Add --label (e.g. --label needs-triage) to every create call. If the command is only quoted in prose, save the text with the Write tool and pass the file path. A leftover found during a map run belongs on the map as a sub-issue, not a standalone issue." >&2
exit 2
