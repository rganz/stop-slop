# Review

Use this file when the user asks you to review, shorten or clean up existing text. Edit it with the steps under [Editing existing text](#editing-existing-text). For a review report or a score, add the [checklist](#checklist), the [Wall of Shame](#wall-of-shame) and the [scores](#scoring). In a report too, a word that a check would delete stays when it carries a fact, and quotations, names, identifiers and the title stay as written.

## Editing existing text

1. Edit the text. Keep every fact, number, name, command, link and requirement. Cut filler, repetition and decoration. Add no claims. Apply the rules of [the skill](../skills/stop-slop/SKILL.md), then the catalogs: [phrases](phrases.md), [structures](structures.md), [visuals](visuals.md). Some wording stays as the author wrote it:
   - Quotations, names, identifiers and the text's title stay verbatim, case included. Other texts refer to a ticket or a document by its title, so suggest a better one in your report. An identifier such as `worker3` stays lowercase, so move it away from the start of a sentence.
   - A word from the tell lists stays when it carries a fact. Delete the word and read the sentence again. If the sentence now says less, keep the word or state the fact in plain words. "Keeps the second alert, deliberately" says that someone chose this. A contrast whose negative half is a fact stays as the author wrote it too: "retries the request rather than dropping it". A swap of "rather than" for "and not" keeps the contrast and reads worse.
   - Wording that you cannot resolve from the text stays, such as a relative date ("tonight"), a number without a unit or an unclear "it". The same holds for facts that the text only sets side by side, in a bracket or around a semicolon. A guess at the date, the unit, the cause or the link between them adds a claim.
   - The author's voice stays. Don't smooth out informal phrasing, regional words or humour only because they match no pattern: "flaky as heck" stays.
2. Compare the edit with the original, one fact at a time. Find every number, date, name, identifier, link, quote, decision and open question of the original in your edit. Then read the edit for anything that the original does not say: a unit, a date, a cause, a count. Restore the original wording wherever a fact is missing, changed or new.
3. Report in a sentence or two what you changed, how many facts you compared and which ones you restored. List each place where you kept unclear wording, so that the author can fix it.

## Checklist

Review with these checks after the ones in [SKILL.md](../skills/stop-slop/SKILL.md#after-you-write).

- Empty intensifier or assertion adverb ("really," "exactly," "actually," "cleanly")? Delete it.
- Passive with no actor or "the decision emerges"? Name who or what acts; software actors count.
- Wh- opener? Keep conditions and causes; rewrite empty setups. See [Sentence Starters](structures.md#sentence-starters-to-avoid).
- Any "here's what/this/that" throat-clearing? Cut to the point.
- Corrected subject or "not X, it's Y"? Review with [Binary Contrasts](structures.md#binary-contrasts).
- Three consecutive sentences match length? Break one.
- Paragraph ends with punchy one-liner? Vary it.
- Same metaphor or connecting word in three paragraphs? Use it once. See [Pet Words](structures.md#pet-words).
- Em dash, spaced en dash or ` -- ` anywhere? Remove it.
- Vague declarative ("The implications are significant")? Name the specific implication.
- Distant summary ("Nobody designed this")? Name who did what; keep factual causes.
- Meta-joiners ("The rest of this essay...")? Delete. Let the essay move.
- Sentence ends in ", not merely X" or ", not just Y"? Review with [Negation-as-Proof](structures.md#negation-as-proof).
- "Load-bearing," "decisive," "the crux," "not optional"? Name the consequence; preserve actual requirements.
- Telling the reader something doesn't matter ("inert," "no-op," "cosmetic," "harmless," "dead code")? Say what reads it.
- Bold phrase followed by an em-dash? Split into two sentences, drop the bold.
- Two or more parentheticals in one sentence? Move the evidence to the end.
- Sentence past 25 words? Find the second verb and start over there.
- Instruction history in the deliverable? Describe behavior; see [Compliance Narration](structures.md#compliance-narration).
- Asking yourself a question in quotes before answering it? Delete the question.
- Most lists have exactly three items? Keep the real items, whatever their count.
- Zombie nouns ("the configuration of")? Use the verb.
- Clause without "that" after a noun subject ("the tables ESS needs")? Add "that". See [Clauses Without "That"](structures.md#clauses-without-that).
- A thing that swallows, forgets, wants or promises? Give it the plain verb for what it does. See [Human Verbs on Things](structures.md#human-verbs-on-things).
- A label from the work ("the 7c fix", "verified red") or a noun used as a verb ("calendar it")? Say what it is in words that the reader knows. See [Coined Phrases](structures.md#coined-phrases-and-nouns-as-verbs).
- Three nouns in a row ("context isolation demand")? Say how they relate with "of", "for" or a clause. See [Noun Stacks](structures.md#noun-stacks).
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
