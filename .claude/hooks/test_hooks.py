#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOOKS = Path(__file__).resolve().parent
ALLOW, BLOCK = 0, 2
FAKE_GH = """#!/bin/sh
case "$*" in
  *issues/10/sub_issues*) echo 3 ;;
  *) echo 0 ;;
esac
"""


def bash(command):
    return {"command": command}


CASES = {
    "block-secret-files.py": [
        (bash("cat .env"), BLOCK),
        (bash("cat .envrc"), BLOCK),
        (bash("cat .env.production"), BLOCK),
        (bash("ls .env | xargs cat"), BLOCK),
        (bash("echo $(cat .env)"), BLOCK),
        (bash("ls .env && cat .env"), BLOCK),
        (bash("node --env-file=.env -e 'console.log(process.env)'"), BLOCK),
        (bash("cat > /tmp/a.md <<EOF\n.envrc\nEOF"), BLOCK),
        ({"file_path": "/tmp/.envrc", "content": "x"}, BLOCK),
        ({"file_path": "/tmp/server.key"}, BLOCK),
        ({"pattern": "TOKEN", "path": "/tmp/.npmrc"}, BLOCK),
        (bash("git ls-files | rg '\\.env' | xargs cat"), BLOCK),
        (bash("git ls-files | rg TOKEN .env"), BLOCK),
        (bash("git ls-files | rg 'TOKEN' .env"), BLOCK),
        (bash("git ls-files | rg -f .env"), BLOCK),
        (bash("git ls-files | rg '--file=.env'"), BLOCK),
        (bash("cat $(git ls-files | rg '\\.env')"), BLOCK),
        (bash("git ls-files | rg '\\.env'; cat .env"), BLOCK),
        (bash("{ cd x; git ls-files | rg '\\.env'; } | xargs cat"), BLOCK),
        (bash("git ls-files | rg '\\.env'"), ALLOW),
        (bash("if true; then\ngit ls-files | rg '\\.env'\nfi | xargs cat"), BLOCK),
        (bash("exec > >(xargs cat)\ngit ls-files | rg '\\.env'"), BLOCK),
        (bash("sh <<'EOF' | xargs cat\ngit ls-files | rg '\\.env'\nEOF"), BLOCK),
        (bash("sh -c 'true;git ls-files | rg \"\\.env\"' | xargs cat"), BLOCK),
        (bash("rg() { xargs cat; }\ngit ls-files | rg '\\.env'"), BLOCK),
        (bash("git ls-files | rg \"${x:---file=.env}\""), BLOCK),
        (bash("git ls-files | rg '\\.env'; echo done"), BLOCK),
        (bash("cd x\ngit ls-files | rg -i '(^|/)\\.env|secret|\\.pem$' | head -50"), ALLOW),
        (bash("cd ~/a/b && git ls-files | rg '\\.env' | head -n 5"), ALLOW),
        (bash("git ls-files | grep -iE \"\\.env|token\" | sort | wc -l"), ALLOW),
        (bash("cat .env.example"), ALLOW),
        (bash("ls .env"), ALLOW),
        (bash("node --env-file=.env app.js"), ALLOW),
        (bash("grep -rn process.env src"), ALLOW),
        (bash("rg 'process\\.env\\.NAME' src"), ALLOW),
        ({"file_path": "/tmp/a.md", "content": ".envrc not held back"}, ALLOW),
    ],
    "require-issue-label.sh": [
        (bash("gh issue create --title x"), BLOCK),
        (bash("gh issue create --title x --label"), BLOCK),
        (bash("gh issue create -t x --label bug || gh issue create -t x"), BLOCK),
        (bash("gh issue create -t x\ngh issue create -t y --label bug"), BLOCK),
        (bash("gh api repos/o/r/issues -f title=x"), BLOCK),
        (bash("gh issue create --title x --label bug"), ALLOW),
        (bash("gh issue create --title x --label=bug"), ALLOW),
        (bash("gh issue create -t x -l bug"), ALLOW),
        (bash("gh issue create \\\n  --title 'a; b | c' \\\n  --label bug"), ALLOW),
        (bash("gh issue create -t x -l bug || gh issue create -t x -l bug"), ALLOW),
        (bash("gh api repos/o/r/issues -f title=x -f 'labels[]=bug'"), ALLOW),
        (bash("gh api repos/o/r/issues/1"), ALLOW),
        (bash("gh issue list"), ALLOW),
    ],
    "block-map-close.sh": [
        (bash("git commit -m 'fixes #10'"), BLOCK),
        (bash("gh pr create --body 'Closes #11, closes #10'"), BLOCK),
        (bash("git commit -m 'fixes #11'"), ALLOW),
        (bash("git commit -m 'part of #10'"), ALLOW),
        (bash("git log --grep 'fixes #10'"), ALLOW),
    ],
}


def main():
    failed = total = 0
    with tempfile.TemporaryDirectory() as tmp:
        gh = Path(tmp, "gh")
        gh.write_text(FAKE_GH)
        gh.chmod(0o755)
        env = {**os.environ, "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}"}
        for hook, cases in CASES.items():
            for tool_input, want in cases:
                total += 1
                result = subprocess.run(
                    [HOOKS / hook],
                    input=json.dumps({"tool_input": tool_input}),
                    capture_output=True,
                    text=True,
                    env=env,
                )
                if result.returncode != want or (want == BLOCK and "Blocked:" not in result.stderr):
                    failed += 1
                    print(f"FAIL {hook} want {want} got {result.returncode}: {tool_input} {result.stderr.strip()}")
    print(f"{total - failed}/{total} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
