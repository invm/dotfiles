#!/usr/bin/env python3
import json
import re
import sys

SECRET = re.compile(
    r"(?<![\w.$])\.env(rc|\.(?!example\b|sample\b|template\b)[\w-]+)?(?![\w.])"
    r"|\.npmrc|\.yarnrc|\.netrc|\.pypirc|\.pgpass|\.git-credentials"
    r"|\.aws/credentials|\.docker/config\.json|\.kube/config"
    r"|\bid_(rsa|ed25519|ecdsa)\b|\.pem\b|\.p12\b|\.key\b|credentials\.json|\.tfvars\b"
)

data = json.load(sys.stdin)
tool_input = data.get("tool_input", {})
text = " ".join(
    str(tool_input.get(k, ""))
    for k in ("command", "file_path", "path", "pattern", "glob")
)
match = SECRET.search(text)
if match:
    print(
        f"Blocked: '{match.group(0)}' looks like a secrets file. Never read, grep, cat or print "
        "secrets files. Ask the user to run the command with '!' if it is truly needed.",
        file=sys.stderr,
    )
    sys.exit(2)
