---
name: elegant-redo
description: Treat the current implementation as a throwaway prototype and rebuild it as the elegant solution, using what was learned.
argument-hint: "[what to redo]"
disable-model-invocation: true
---

# Elegant redo

Knowing everything you know now, scrap this and implement the elegant solution.

Scope: $ARGUMENTS. With no scope given, it is the implementation you just made in this session. If neither identifies one, ask.

1. Read the current diff. List what the first try taught you: real constraints, edge cases, wrong assumptions.
2. Show a short plan: the new shape, what goes away, which behavior and tests stay. Wait for a yes before discarding code.
3. Rebuild from the requirement, not by editing the old code into shape. Remove only code that belongs to the first try; leave unrelated uncommitted changes alone.
4. Keep every user-visible behavior and every test that still has a subject. Run the tests that cover the change.
5. Report the diff size before and after, and the test result.

If the first try is already the simplest solution, say so and stop.
