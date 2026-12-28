---
name: delusional
description: Pursue an extreme target (100x faster, half the code, every past bug as a property test) to force approaches beyond the everyday fixes.
argument-hint: "<extreme target>"
disable-model-invocation: true
---

# Delusional

Target: $ARGUMENTS

With no target given, offer these and wait for a choice:

- Make this 100x faster
- Delete half the codebase without breaking anything
- Turn every bug we've ever fixed into a property test

Take the number literally. It rules out the everyday fixes, so look for a different approach: remove the work, move it to another time or place, change the data structure, question the requirement.

1. Measure the baseline with a command that can be run again. No baseline, no claim.
2. Find where the cost really is. Work out which approaches could reach the target, and which cannot even in theory.
3. Show the best two or three with expected gain, risk and what each would break. Wait for a choice before editing.
4. Implement in small steps. Measure and run the relevant tests after each one, and revert steps that do not pay.
5. Report the baseline, the result, and the gap to the target. Falling short is fine. Inflating the result is not.

"Without breaking anything" is a hard limit: removing user-visible behavior, or a test that still has a subject, needs an explicit yes first.
