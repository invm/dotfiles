---
name: context-audit
description: Audit agent-facing text (CLAUDE.md, AGENTS.md, skills, rules, spec docs), replace what it can with lints, types and tests, and optionally prove by blinded ablation which text earns its context window.
argument-hint: "[path] [eval]"
disable-model-invocation: true
---

# Context audit

Audit all unstructured agent-facing text in this repo (AGENTS.md, CLAUDE.md, skills, cursor rules, architecture and spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.

Arguments: $ARGUMENTS. A path narrows the scope. `eval` asks for step 3.

## 1. Inventory

List every doc, rule and skill file with its byte size and whether it loads on every task or on demand. Classify each claim:

- **Restates code or types**: delete.
- **Mechanically enforceable**: convert into a linter rule, compiler check, typed API or test, then delete the prose.
- **Irreducible judgment call**: candidate to keep, only if concise.

Show the inventory and the proposed changes. Wait for a yes before editing.

## 2. Prune and enforce

Add the enforceable rules to lints, types, tests or CI first. Show that each check fails on a violation and passes on the current code. Only then delete the prose it replaces. Shrink root instructions to what automated checks cannot catch.

## 3. Blinded ablation eval

Run this only when asked. It takes at least 9 agent runs plus judging, so state the expected cost and get a yes first. Without it, go to step 4 and call the remaining text unproven.

- Pick 1 to 2 representative real tasks from this repo, with an objective rubric and stress tests.
- Write down the prune rule before running. Example: drop the larger text set unless its median beats the smaller set by at least 2 points.
- Run 3 fresh isolated replicates per condition, on clean commits that differ only in the text under test:
  - A: full current instructions and skills
  - B: domain-only instructions
  - C: minimal root instructions only, no skills or extra docs
- User-level instructions in `~/.claude` load in every condition. Isolate them or report them as a constant.
- Audit transcripts for leaks: which files were actually opened, versus only sitting in the system prompt.
- Grade blinded diffs and built artifacts only, with branch names, SHAs and notes stripped, using a separate judge model and automated probe tests.

## 4. Report

Give bytes before and after, the checks added, and the text kept with the reason. After an eval, add the scorecard, the docs and skills never opened, and where extra text hurt or helped. Propose deleting everything that fails the prune rule. Turn recurring failures into tests or lints, not new prose.
