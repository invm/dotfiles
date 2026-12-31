---
name: pathfinder
description: Makes any ticket ready for trailblazer. Takes an issue (vague, a single change, a checklist, or several changes in one) or a loose request, resolves what it leaves open, and rewrites it in place as a ready ticket, or as a map when it holds independent changes. A report, such as a QA session, stays as it is and gets its own map issue. Use before trailblazer on anything that is not already a ready ticket or map, or when the user says "pathfinder".
---

# Pathfinder

Argument: an issue URL or number, or a request in words. You write the
ticket; you build nothing. The output is a **ready** ticket: one a dispatcher
can build, verify and merge without asking the user anything.

A ticket that already has every section of "Ready ticket" filled is ready:
say so and stop.

## 1. Read

Read these yourself: the ticket with its comments, the issues it links, the
repo's CLAUDE.md, and the owner rulings file when CLAUDE.md names one.

**A subagent reads the code, never you.** Your context has to last for the
whole map. Send one read-only subagent with the ticket text and the questions
the ticket raises. It covers the code the ticket names, its callers, existing
helpers and patterns to reuse, sibling code paths, the tests, and the history.
It returns at most 60 lines: one fact per line with its `file:line`, then the
files to edit, then what it could not find. No file contents, no opinion of the
ticket. A later question about the code goes to a subagent the same way. The
one exception: to check a receipt, open the lines it cites, at most 40 at a
time.

A finding,
objection or default that contradicts a ruling is dropped, never asked. A request in words with no issue: search the tracker for an
existing issue first, create one only when none exists.

## 2. Challenge

You maintain this codebase after the ticket merges. Before shaping, judge the
ticket as its maintainer, from the code.

Run the challenge as one subagent on the strongest model available (Opus or
above), whatever model the session runs. Brief it with the ticket, the
files to read (from step 1) and the rulings file, never with your own opinion of the ticket. It returns
objections, each with its receipt and alternative, or none.

| Question | Object when |
|---|---|
| Does it need to exist? | The code or a setting already does it, or the need is speculative |
| Is it the root? | The ticket names a symptom and the cause sits elsewhere, or sibling code paths carry the same fault |
| Is it the class? | Grep finds siblings of the fault: the same schema, message, check or label on other surfaces (UI, API, MCP, CLI, email, webhook). A UI-only fix for input an API also accepts is an objection by default. Also the other states of the same thing: a gap reported for a cancelled run is checked for a running, queued and failed one |
| Does it fit? | It adds a second way to do what the codebase already does one way, or a special case for one caller where a general change costs the same |
| What does it leave behind? | It replaces code without deleting it, or adds a dependency, flag or abstraction with one user |

Every sibling the grep finds becomes an acceptance item.

In a report, ask "Is it the class?" for each finding on its own, and write the
answer under its acceptance item: `Similar: <what was searched>, <what was
found, or none>`. An item without that line is not ready.

Object only when your alternative changes what gets built. An objection
carries a receipt (`file:line` or a command with its output) and the
alternative you would build instead. It goes in the batch of questions in
step 4, recommendation first, and the owner's answer goes under Decisions.
This is the one point where disagreement stops the work: once the ticket is
ready, trailblazer does not ask. A choice of how to build it (which helper to
reuse, which pattern to follow) is not an objection: write it under Fit.

## 3. Shape

| The ticket holds | Shape |
|---|---|
| One feature area (same screen, endpoint, command, or module), however many checkboxes | One ticket, one PR. Edit it in place. Keep it whole |
| Changes in separate areas that can merge on their own | The issue becomes the map: goal, order, one child issue per area. Each child is a ready ticket |
| A report: findings with evidence from a QA session or an audit | A new issue is the map, and links the report. See "Reports" |
| A decision with nothing to build until the owner makes it | Not ready. Write the decision and its options on the issue, tell the user, stop |

Split by area, never by size. A long checklist in one area stays one ticket.
A map that already groups its items by area, each group naming its check: run
the challenge and fill the missing sections only. Do not regroup.

### Reports

A report is a record, so its body stays as filed: its lanes, not-checked and
dropped lists are what the next session starts from. Never turn it into the map
and never edit its text. Only its checkboxes get ticked.

- Create the map as a new issue that links the report, with one child issue per
  area. Keep the report's own grouping.
- Every open finding has one row on the map: `finding | child issue`. Findings
  at the lowest severity, findings without a checkbox and findings filed in
  another repository (a website) are included. A child for another repository
  is created there.
- The default fate is a fix. A finding you recommend not to fix goes to the
  owner, all of them as one question, by id with the reason. On a yes, the
  ruling goes into the owner rulings file, dated, with its source, and its box
  is ticked. "Later" is not a fate.

## 4. Resolve

Every open point gets an answer from, in this order: the ticket and its
comments, linked issues, the repo's docs, the code, a command you run. A
reversible choice nothing answers takes the simplest option, recorded under
Decisions as a default.

Gather evidence before any question reaches the user: have a subagent read the
callers, run the command, check the history (`git log`, the linked issues). A question
arrives with what you checked and what you found. An objection whose receipt
you cannot reproduce is dropped, not asked. So is one that contradicts an
owner ruling.

Ask the user only your objections from step 2 and what is irreversible, outward-facing, removes behavior a
user can see, or is the owner's call (wording, pricing, scope). One batch of
at most three questions, one line each, answerable yes or no:
`<decision>? Recommend X because Y.` Rank by consequence; the rest become
defaults under Decisions. Never ask what the code or the user's setup already answers. Never offer an option the user would obviously reject, such as a half-removal that keeps part of a feature. Nothing qualifies: ask nothing.

When the real cost dwarfs the ask (a new dependency, a schema change, a
third-party patch, new credentials), write the cost on the issue and ask
before marking it ready.

## 5. Write

Edit the issue body in place, except for a report (step 3). Keep the owner's own wording and checkboxes;
sharpen them and add what is missing. When an answer you resolved makes one
of their items wrong or moot, put the edit or deletion in your batch of
questions with the reason; change it only after the user agrees.

### Ready ticket

```markdown
## Goal
<one or two lines: what changes, as the user of the product sees it>

## Acceptance
- [ ] <observable result> (check: <test name, command, or screenshot of which screen>)

## Area
<screens, endpoints, commands or modules this ticket owns>

## Touches
<files or directories the change will likely edit, from the subagent's findings>

## Fit
<existing code the change reuses or extends, the pattern it follows, and what it deletes, each with file:line>

## Needs
<environment, test data, sign-ins, keys, tools the build and the check need; "nothing beyond local setup" when true>

## Depends on
<issues that must merge first, or "none">

## Decisions
- <choice>: <answer> (<owner | default | source link>)
```

A map carries Goal, the ordered list of child issues, and Decisions; each
child carries the full block.

Ready means: every acceptance item names its check, every section is filled,
and no question is left open on the issue.

## 6. Hand off

Reply with the issue link, its shape (ticket or map), the defaults you took,
and anything only the user can do. When trailblazer invoked you, return to it.
