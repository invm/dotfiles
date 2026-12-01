---
name: slop-scan
description: Scans written prose (marketing copy, UI strings, i18n source strings, docs, emails) for overused AI phrasing and suggests plainer rewrites. Use when the user says "slop-scan", asks to check copy for AI tells, or when writing or editing user-facing text. Flags phrases for review, never bans words, never auto-edits.
---

# slop-scan

Flags phrases that read as machine-written. Prose only. For visual and UI slop (gradients, glows, emoji icons, hype words in headlines) use `unslop:unslop`; this skill does not duplicate its Copy pass.

## Scope

- Scan every language the project ships. In i18n projects, scan all locale files and message catalogs, not the components that reference keys. List the locales found and report coverage for each.
- English: match the tell list below.
- Other languages: the tell list is English, so do not match it word for word. Judge by function instead: filler openers and pivots, vague praise adjectives, hedged emphasis, and the "not just X, but Y" structure. Also check for literal calques of the English tells, which appear when a string was machine-translated from English. Mark every non-English finding as lower confidence.
- Scan text, not code.
- Skip quotations, legal text, names, and technical terms where the flagged word is the correct word.

## Tells

Single words and short phrases. Many are ordinary words, so each is a flag to review, not an error.

| Group | Tells |
|-------|-------|
| Filler adjectives and adverbs | dependable, quietly, genuinely, steady, practical, thoughtful, meaningful, clearer, modest, broader, polished, crowded, manageable |
| Vague verbs and nouns | reflects, builds trust, signals, well beyond |
| Openers and pivots | this matters, why X matters, at its core, often called, no single, the result is, looking ahead, together these, what comes next, in plain terms, a real difference, the good news is, just as important |
| Hedged emphasis | rather than simply, especially valuable, adds another layer |
| Structural | "more than X, it's Y" (strongest signal), "not just X, but Y" |

Source: a short video, "34 written AI slop tells from Claude". Its on-screen frequency multipliers were not verified; do not quote them.

## Steps

1. Read what to scan: the files or strings the user names, or the changed text in the current diff. Do not scan the whole repo unless asked.
2. Find tells. Weigh structural patterns above single words. One lone "practical" in a long text is noise; three tells in one paragraph is a finding.
3. Output one table: file:line, phrase, suggested plain rewrite. Rewrites keep the original meaning and facts. Do not invent claims.
4. Change nothing. End with unresolved questions, if any, and wait for approval before editing.
5. When editing approved fixes in an i18n project, a rewrite must keep the same meaning as the source string for that key. Do not rewrite a non-English string without approval, and list the languages that need a native-speaker review before merge.
