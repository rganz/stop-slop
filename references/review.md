# Review

Use this file when the user asks for a review of existing text, a report or a score, not only a rewrite. When you edit, the steps under [Reviewing existing text](../skills/stop-slop/SKILL.md#reviewing-existing-text) come first. A word that a check below would delete stays when it carries a fact. Quotations, names, identifiers and the title stay as written.

## Checklist

Review with these checks after the ones in [SKILL.md](../skills/stop-slop/SKILL.md#after-you-write).

- Empty intensifier or assertion adverb ("really," "exactly," "actually," "cleanly")? Delete it.
- Passive with no actor or "the decision emerges"? Name who or what acts; software actors count.
- Wh- opener? Keep conditions and causes; rewrite empty setups. See [Sentence Starters](structures.md#sentence-starters-to-avoid).
- Any "here's what/this/that" throat-clearing? Cut to the point.
- Corrected subject or "not X, it's Y"? Review with [Binary Contrasts](structures.md#binary-contrasts).
- Three consecutive sentences match length? Break one.
- Two hedges in one paragraph ("That said," "Of course," "It's important to remember")? Keep one at most.
- Paragraph ends with punchy one-liner? Vary it.
- Same metaphor or connecting word in three paragraphs? Use it once. See [Pet Words](structures.md#pet-words).
- Em dash, spaced en dash or ` -- ` anywhere? Remove it.
- Vague declarative ("The implications are significant")? Name the specific implication.
- "Studies show," "experts agree," "in recent years"? Name the source and the number, or cut the claim.
- Distant summary ("Nobody designed this")? Name who did what; keep factual causes.
- Meta-joiners ("The rest of this essay...")? Delete. Let the essay move.
- Opening restates the question, or the last paragraph starts "In summary"? Start with the answer and end on the last new fact. See [Recap Frames](structures.md#recap-frames).
- Sentence ends in ", not merely X" or ", not just Y"? Review with [Negation-as-Proof](structures.md#negation-as-proof).
- "Load-bearing," "decisive," "the crux," "not optional"? Name the consequence; preserve actual requirements.
- "Deliberately," "intentionally," "by design"? Every choice was. State the mechanism.
- "Silently"? Only if you checked for the log line, the warning and the exit code. Otherwise drop it.
- Telling the reader something doesn't matter ("inert," "no-op," "cosmetic," "harmless," "dead code")? Say what reads it.
- Bold phrase followed by an em-dash? Split into two sentences, drop the bold.
- Paragraph opens with a bold label and a colon? Prose doesn't need field names.
- Two or more parentheticals in one sentence? Move the evidence to the end.
- Sentence past 25 words? Find the second verb and start over there.
- Rating your own work ("clean," "surgical," "robust," "elegant")? Give the number instead.
- Three AI-list words in one paragraph ("leverage," "robust," "unlock")? Rewrite it in plain words.
- Reply opens with "You're right" or "Good catch"? The correction shows it.
- Ends with "I hope this helps" or "Would you like me to"? Cut it. "As of my last update"? Check the source instead.
- Instruction history in the deliverable? Describe behavior; see [Compliance Narration](structures.md#compliance-narration).
- Asking yourself a question in quotes before answering it? Delete the question.
- "Three X, each closed/covered/measured"? Drop the count and the grade, keep the list.
- Most lists have exactly three items? Keep the real items, whatever their count.
- Zombie nouns ("the configuration of")? Use the verb.
- Clause without "that" after a noun subject ("the tables ESS needs")? Add "that". See [Clauses Without "That"](structures.md#clauses-without-that).
- A thing that swallows, forgets, wants or promises? Give it the plain verb for what it does. See [Human Verbs on Things](structures.md#human-verbs-on-things).
- A label from the work ("the 7c fix", "verified red") or a noun used as a verb ("calendar it")? Say what it is in words that the reader knows. See [Coined Phrases](structures.md#coined-phrases-and-nouns-as-verbs).
- Three nouns in a row ("context isolation demand")? Say how they relate with "of", "for" or a clause. See [Noun Stacks](structures.md#noun-stacks).
- Dramatic verb ("unveiled," "forged a partnership," "serves as")? Use the plain one.
- Trailing ", ensuring X"? Cut it or make it a sentence.
- Subject and verb 10+ words apart? Move them together.

Visuals: choose and review them with [references/visuals.md](visuals.md).

- Visual merely repeats the prose without clarifying its structure? Cut it.
- Mermaid over 20 nodes, labels over 7 words, or subgraphs over 2 deep? Split and shorten.
- Emoji on a heading, bullet or diagram node? Delete it.
- Three steps in one paragraph? Number them.

## Wall of Shame

When reviewing or diagnosing prose, surface the most ridiculous AI slop you found. Pick up to 3 worst offenders, quoted from the text. Skip this section if the text has no clear offenders. Do not invent examples.

For each offender, tag it with one emoji and a one-line roast. Roast the sentence, not the writer.

| Emoji | Offense |
|-------|---------|
| 🤖 | Robotic phrasing: sounds like a chatbot wrote it |
| 💀 | Dead cliché: "It's important to note," "In today's world" |
| 🎭 | Fake drama: manufactured urgency or gravity |
| 🪞 | Self-referential: the text talks about itself |
| 🫠 | Cringe filler: adds nothing, sounds desperate to fill space |
| 🦜 | Parrot: repeats the same idea in slightly different words |
| 🖼️ | Decorative visual: a diagram or table that repeats the explanation without clarifying structure, or an emoji used as ornament |

**Format:**

> 🤖 "This comprehensive guide provides a detailed overview of the key considerations."
> → It's a list, not a comprehensive guide. Say what it covers.

## Scoring

Rate 1-10 on each dimension:

| Dimension | Question |
|-----------|----------|
| Directness | Statements or announcements? |
| Rhythm | Varied or metronomic? |
| Trust | Respects reader intelligence? |
| Authenticity | Sounds human? |
| Density | Anything cuttable? |
| Visual fit | Does it clarify overview, order, relationships, or comparisons? |

Below 42/60: revise.
