---
name: state-machines
description: Find the implicit state machines in a codebase and report which invalid states the code can actually reach. Report only.
argument-hint: "[path or feature]"
disable-model-invocation: true
---

# State machines

Find all of the implicit state machines in $ARGUMENTS. With no scope given, cover the whole app.

Report only. Edit no code, write no files, open no issues. Stop after the report.

1. Find explicit and implicit state machines. Signs of an implicit one: booleans that change together (`isLoading`, `isError`, `hasSubmitted`), nullable fields that encode a phase, state that breaks when async responses arrive out of order.
2. For each, work out its states, invariants and transitions.
3. Look for invalid states and transitions the code can actually reach, including through retries, concurrency, stale responses and unmounts. Prove each one with the sequence of events and `file:line` at every step.
4. Drop anything you cannot trace to a reachable path. List it in one line as unproven, not as a bug.

## Report

- Confirmed bugs first, ranked by user impact: what the user sees, the event sequence, `file:line` evidence, the smallest fix.
- Then one transition table per machine that has a confirmed bug: state, event, next state, valid or not.
- Then harmless machines, one line each.
- If there are no confirmed bugs, say so.
