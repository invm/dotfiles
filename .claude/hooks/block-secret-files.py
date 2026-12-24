#!/usr/bin/env python3
import json
import re
import sys

SECRET = re.compile(
    r"(?<![\w.$])\.env(rc|\.(?!example\b|sample\b|template\b)[\w-]+)?(?![\w.])"
    r"|\.npmrc|\.yarnrc|\.netrc|\.pypirc|\.pgpass|\.git-credentials"
    r"|\.aws/credentials|\.docker/config\.json|\.kube/config"
    r"|\bid_(rsa|ed25519|ecdsa)\b|\.pem\b|\.p12\b|credentials\.json|\.tfvars\b"
)
KEY_FILE = re.compile(r"\.key$")
LISTS_ONLY = re.compile(
    r"\s*(?:(?:if|while|!)\s+)*(?:rtk\s+)?"
    r"(?:ls|stat|test|\[\[?|git\s+(?:-C\s+\S+\s+)?(?:check-ignore|ls-files))\s"
)
RUNS_SCRIPT = re.compile(r"\s*(?:[A-Za-z_]\w*=\S*\s+)*(?:node|tsx)\s")
PRINTS_INLINE = re.compile(r"\s(?:-(?:[a-z]*[pe]|)|--print|--eval)(?=[\s=]|$)|<<")
ENV_FILE_FLAG = re.compile(r"--env-file(?:-if-exists)?[= ]\S+")

NAME_SEARCH = re.compile(
    r"(?:^|(?<=[;&\n]))\s*(?:rtk\s+)?git\s+ls-files(?:\s+-[\w-]+)*"
    r"\s*\|\s*(?:rtk\s+)?(?:rg|grep)(?:\s+-[ivnEFcowq]+)*"
    r"\s+(?:'(?!-)[^'\n]*'|\"(?!-)[^\"\n]*\")"
    r"(?:\s*\|\s*(?:head|sort|uniq|wc)(?:\s+(?:-\w+|\d+))*)*"
    r"(?=\s*(?:\Z|[;\n]|&&|\|\|))"
)
GROUP_OUTPUT = re.compile(r"(?:[})]|\bdone)\s*[|>]")


def unsafe_text(command):
    command = re.sub(r"\d*>&\d", "", command)
    if re.search(r"\$\(|`|[<>]\(", command):
        return command
    without_searches = NAME_SEARCH.sub("", command)
    if not GROUP_OUTPUT.search(without_searches):
        command = without_searches
    parts = re.split(r"(\|\||&&|[;&|\n])", command)
    kept = []
    for i in range(0, len(parts), 2):
        part = parts[i]
        piped = i + 1 < len(parts) and parts[i + 1] == "|"
        if LISTS_ONLY.match(part) and not piped:
            continue
        if RUNS_SCRIPT.match(part) and not PRINTS_INLINE.search(part):
            part = ENV_FILE_FLAG.sub("", part)
        kept.append(part)
    return "\n".join(kept)


def find_secret(tool_input):
    for k in ("file_path", "path", "glob"):
        if match := KEY_FILE.search(str(tool_input.get(k, ""))):
            return match
    fields = [str(tool_input.get(k, "")) for k in ("file_path", "path", "pattern", "glob")]
    return SECRET.search(" ".join([unsafe_text(str(tool_input.get("command", ""))), *fields]))


if __name__ == "__main__":
    match = find_secret(json.load(sys.stdin).get("tool_input", {}))
    if match:
        print(
            f"Blocked: '{match.group(0)}' looks like a secrets file. Never read, grep, cat or print "
            "secrets files. If the name is only prose, save the text with the Write tool and pass "
            "the file path. To search tracked file names, run git ls-files | rg 'pattern' as its own "
            "command. Ask the user to run the command with '!' if it is truly needed.",
            file=sys.stderr,
        )
        sys.exit(2)
