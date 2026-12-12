---
name: slop-scan
description: Keeps public-facing prose (marketing copy, UI and i18n strings, docs, emails, social posts) from reading like AI slop. Use when drafting or editing text a customer or the public will read, or when the user says "slop-scan" or asks to check copy for AI tells. Guides the draft in write mode; in scan mode it flags phrases for review and never auto-edits.
---

# slop-scan

Slop is text that could describe any product. A model drifts to the most likely sentence, so specific facts fade and praise grows to fill the gap. The cure is a fact. Swapping a flagged word for its synonym leaves the slop in place.

Two modes:

- **Write**: you are drafting or editing the text. Follow "Write mode".
- **Scan**: the user wants existing text checked. Follow "Scan mode".

Both use the tell list in [`tells.md`](tells.md). Prose only. For visual and UI slop (gradients, glows, emoji icons, hype words in headlines) use `unslop:unslop`.

## Write mode

1. **Collect the facts first.** Read the project's messaging or voice doc if it has one; its rules win over this skill. List what the text must say: who does what, the number, the limit, the name. A fact you lack is a question for the user or a visible gap in the draft, never an invented claim.
2. **Draft from the facts**, using these rules:
   - Name the actor and the action: "Failed tests with the same error show as one group."
   - Use plain verbs: is, has, use, wrote, tried, show.
   - State a claim flat when it is true: "the only", "the first", "up to 5x faster than a GitHub-hosted runner".
   - Say what the thing is. Mention what it is not only when readers really hold that wrong belief.
   - List as many items as there are. Two is fine, and so is five.
   - Stop after the last fact. The reader works out why it matters.
   - Repeat the right noun. "Run" stays "run" through the whole text.
   - Name the source of an opinion, or drop the opinion.
   - Let sentence length follow the thought. Join related ideas with "because", "so" or "which", and use the punctuation the sentence needs.
   - Use sentence case headings, straight quotes, and bold or bullets only where a reader scans.
3. **Run the swap test on every sentence.** Put a competitor's name in. If the sentence still holds, add the fact that makes it yours or delete the sentence. Short functional strings (buttons, labels, errors) are exempt.
4. **Check the draft against `tells.md`** and rewrite what it catches. Done when every sentence passed the swap test and no cluster of tells is left.

Deliver the draft, then list any gaps that need a fact from the user.

## Scan mode

1. Read what the user names, or the changed text in the current diff. Scan the whole repo only when asked.
2. Read `tells.md` and find tells. Run the swap test too: a generic sentence is a finding even with no listed word in it.
3. Weigh clusters. Three tells in one paragraph is a finding; one lone "practical" in a long text is noise. Structural and content tells outrank single words.
4. Output one table: file:line, phrase, tell, suggested plain rewrite. Rewrites keep the original meaning and facts. Where the sentence needs a fact you do not have, say which fact.
5. Change nothing. End with unresolved questions, if any, and wait for approval before editing.

## Both modes

- Skip quotations, legal text, names, and technical terms where the flagged word is the correct word.
- Tells describe the text, not its author. People cannot reliably spot AI text by style, so never state that a person used AI.

## i18n projects

- Scan locale files and message catalogs, not the components that reference keys. Cover every shipped language and report coverage for each.
- `tells.md` is English. In other languages judge by function: filler openers, vague praise, hedged emphasis, "not just X, but Y". Check for literal calques of the English tells, which appear when a string was machine-translated. Mark every non-English finding as lower confidence.
- A rewrite keeps the meaning of the source string for that key. Rewrite a non-English string only after approval, and list the languages that need a native-speaker review before merge.
