#!/usr/bin/env python3
"""Holds back the first change until the user's question has an answer they can see.

Text written between tool calls can reach the user only as a thinking summary; the last message of a turn always arrives.
So a held change ends the turn with the answer, and the Stop event sends the agent on to the work.
Register for UserPromptSubmit, PreToolUse and Stop.
usage: answer-first.py [--check]
"""
import json
import re
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

STATE = Path(tempfile.gettempdir()) / "claude-answer-first"
ENOUGH = 100
GIVE_UP = 10
WAIT = 2.0
SYSTEM = ("<task-notification", "[SYSTEM NOTIFICATION")
HELD = """Held back: the user asked something and has not seen an answer. Text between tool calls does not reach them.
{asked}
Missing a fact? Look it up with read-only commands. Then end your turn with a message that answers every question in full, from scratch. Do not mention this hook and do not ask for a go. You are told to continue with the work right after."""
CONTINUE = """The user has your answer. Now do the work their message asked for, without repeating the answer.
Only if an answer decides whether or how that work is done, or they asked for no work: reply in one line what you wait for, and stop."""
READERS = {"Explore", "Plan", "web-fetch", "claude-code-guide"}
CHANGES = re.compile(
    r"(^|[;&|(\n]\s*|\b(?:sudo|rtk|xargs|do|then)\s+)(?:"
    r"git (?:-C \S+ )?(?:add|am|apply|branch -\S*[dDmM]|checkout|cherry-pick|clean|commit|merge|mv|pull|push|rebase|reset|restore|revert|rm|stash|switch|tag|worktree (?:add|remove))\b"
    r"|gh (?:pr|issue|release|label|repo|run|workflow) (?:create|merge|edit|comment|close|reopen|review|delete|rerun|run|ready)\b"
    r"|(?:rm|mv|cp|mkdir|touch|tee|ln|chmod|install) |sed (?:\S+ )*-i|perl (?:\S+ )*-\S*i"
    r"|(?:npm|pnpm|yarn|bun|brew) (?:install|i|add|remove|up|update)\b|just (?:setup|migrate|teardown|deploy|release)"
    r"|terraform (?:apply|destroy|import)|aws \S+ (?:rm|cp|mv|sync|put|create|delete|update)"
    r")|(?<![\d&>=-])>{1,2}\s*(?!/dev/null|&|/tmp/|=)[\w./~\"'$]"
)


def questions(prompt):
    text = re.sub(r"<pasted_content.*?</pasted_content[^>]*>|```.*?```|`[^`\n]*`|https?://\S+", " ", prompt, flags=re.S)
    return [" ".join(q.split()) for q in re.findall(r"[^.?!\n]*\?+(?=[\s)\"']|$)", text) if re.search(r"\w", q)]


def changes(tool, tool_input):
    if tool in ("Edit", "Write", "NotebookEdit"):
        return True
    if tool == "Agent":
        return tool_input.get("subagent_type") not in READERS
    return tool == "Bash" and bool(CHANGES.search(tool_input.get("command", "")))


def text_since(transcript, since):
    total = 0
    for line in Path(transcript).open(errors="replace"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") != "assistant" or entry.get("isSidechain") or entry.get("timestamp", "") < since:
            continue
        content = entry["message"].get("content")
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "text":
                total += len(part["text"].strip())
    return total


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def handle(data, wait=WAIT):
    STATE.mkdir(exist_ok=True, mode=0o700)
    state_file = STATE / f"{data['session_id']}.json"
    event = data["hook_event_name"]
    if event == "UserPromptSubmit":
        prompt = data.get("prompt", "")
        if prompt.lstrip().startswith(SYSTEM):
            return None
        asked = questions(prompt)
        state_file.unlink(missing_ok=True)
        if asked:
            state_file.write_text(json.dumps({"questions": asked, "since": now(), "held": 0}))
        return None
    if data.get("agent_id") or not state_file.exists():
        return None
    state = json.loads(state_file.read_text())
    if event == "Stop":
        state_file.unlink()
        return {"decision": "block", "reason": CONTINUE} if state["held"] else None
    if not changes(data["tool_name"], data.get("tool_input", {})):
        return None
    deadline = time.time() + (0 if state["held"] else wait)
    while not (answered := text_since(data["transcript_path"], state["since"]) >= ENOUGH) and time.time() < deadline:
        time.sleep(0.1)
    if answered or state["held"] >= GIVE_UP:
        state_file.unlink()
        return None
    state_file.write_text(json.dumps({**state, "held": state["held"] + 1}))
    asked = "\n".join(f"- {q}" for q in state["questions"])
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": HELD.format(asked=asked)}}


def check():
    assert questions("why drop it? do 2") == ["why drop it?"]
    assert not questions("see https://x.dev/a?b=1 and `a ? b : c`") and not questions("fix the bug")
    assert not questions('<pasted_content id="1">what?</pasted_content id="1"> fix')
    for command in ["git commit -m x", "cd a && git push", "gh pr create", "rm x", "echo a > b", "sed -i '' s/a/b/ f", "rtk git add ."]:
        assert changes("Bash", {"command": command}), command
    for command in ["git status", "git log 2>&1 | tail", "ls 2>/dev/null", "gh pr view 1", "grep -rn 'a => b' .", "git branch -a", "jq '.a >= 1' f"]:
        assert not changes("Bash", {"command": command}), command
    with tempfile.TemporaryDirectory() as folder:
        log = Path(folder) / "t.jsonl"
        log.write_text("")
        base = {"session_id": "answer-first-check", "transcript_path": str(log)}
        edit = {**base, "hook_event_name": "PreToolUse", "tool_name": "Edit"}
        stop = {**base, "hook_event_name": "Stop"}
        ask = lambda prompt: handle({**base, "hook_event_name": "UserPromptSubmit", "prompt": prompt})
        ask("why? fix it")
        ask("<task-notification>done")
        assert handle({**edit, "agent_id": "a"}, 0) is None
        assert "why?" in json.dumps(handle(edit, 0)) and handle(edit, 0)
        assert handle(stop)["decision"] == "block" and handle(stop) is None and handle(edit, 0) is None
        ask("why?")
        assert handle(stop) is None
        ask("why? fix it")
        assert all(handle(edit, 0) for _ in range(GIVE_UP)) and handle(edit, 0) is None
        ask("why? fix it")
        ask("go")
        assert handle(edit, 0) is None
        ask("why? fix it")
        log.write_text(json.dumps({"type": "assistant", "timestamp": now(), "message": {"content": [{"type": "text", "text": "x" * ENOUGH}]}}))
        assert handle(edit, 0) is None
    print("ok")


def main():
    if "--check" in sys.argv:
        return check()
    answer = handle(json.load(sys.stdin))
    if answer:
        print(json.dumps(answer))


if __name__ == "__main__":
    main()
