# Spec: German and Swiss Standard German

This spec shipped in 1.10.0-rganz. Its problem statement describes stop-slop before that release.

## Problem Statement

stop-slop works only on English. A German text makes the slopometer print a language warning and check nothing, so German drafts get no findings and no measurement. For German, the owner uses two other skills: vermenschlichen, which lists German AI tells, and schweizer-hochdeutsch, which adapts text for Swiss readers. Both give advice in prose only. Neither has an analyzer, calibrated thresholds or evals, so there is no evidence that they improve a text, and an agent can skip a rule without anyone noticing.

The English rules don't carry over one to one. German puts the verb at the end of subordinate clauses and splits it around the middle field in main clauses. It writes compounds as one word, always marks relative clauses with a pronoun and has no contractions. Some English checks don't apply, and German needs checks that English doesn't.

## Solution

The repo gets a second skill for German, with its rules written in German. It has the same mechanics as stop-slop: before, while and after writing, shapes and ceilings per channel, catalogs, a review mode and the slopometer. It takes over the German AI tells from vermenschlichen and adds the rules from the owner's corrections. The `ch` variant adds the Swiss Standard German rules. It applies unless the user says the audience is in Germany.

The slopometer reads German. It detects the language, or takes it as an option, and runs the checks for that language. The shared parts (masking, sentence splitting, visuals, findings format, wrapper) stay one implementation. English output stays the same.

The German checks get the same evidence as the English ones: thresholds calibrated on a German corpus, true-hit rates recorded in the changelog, and eval cases from real corrections.

## User Stories

1. As a writer of German text, I want the agent to load a German anti-slop skill before it drafts, so that German drafts follow the same discipline as English ones.
2. As a writer, I want the German skill's rules written in German with German examples, so that the agent copies German patterns and not translated English ones.
3. As a writer, I want the same channel table (chat, status, ticket, MR, email, commit, ADR) with German ceilings, so that German texts have the right size for their channel.
4. As a writer, I want the agent to avoid German AI tells such as "spielt eine bedeutende Rolle", "Darüber hinaus" at the start of each paragraph and "nicht nur …, sondern auch", so that the text doesn't read as machine-written.
5. As a writer, I want the agent to write "ist" and "hat" instead of "dient als", "fungiert als" and "stellt dar", so that definitions stay plain.
6. As a writer, I want the agent to choose the plain verb ("schrieb", "half") over the stiff one ("verfasste", "leistete Unterstützung"), so that the text sounds like a person.
7. As a writer, I want the agent to avoid Funktionsverbgefüge and heavy noun style (-ung, -heit, -keit), so that sentences have real verbs.
8. As a writer, I want the agent to keep the verb bracket short, so that readers don't have to hold a long middle field until the participle arrives.
9. As a writer, I want the agent to avoid long compounds and genitive chains, so that nouns stay readable.
10. As a writer, I want the agent to avoid calques from English ("Sinn machen", "in 2024", Title Case headings, the Oxford comma), so that the German reads as German.
11. As a writer, I want the agent to keep softening words and plain superlatives where they fit, so that the text isn't sanded smooth.
12. As a writer, I want no "ß" in any Swiss text, so that the text follows Swiss spelling.
13. As a writer, I want straight quotes "like this" and 'like this' inside, never Guillemets or „…", so that my quote rule holds everywhere.
14. As a writer, I want no comma before "und" or "oder" between main clauses, list items or equal subordinate clauses, so that Swiss readers don't see an error.
15. As a writer, I want the comma kept where it closes a subordinate clause, an infinitive group or an insertion, so that the comma rule doesn't break correct sentences.
16. As a writer, I want thousands written with an apostrophe and money with a point (CHF 1'250.50), so that numbers follow Swiss conventions.
17. As a writer, I want "z.B." instead of "etwa" before an example, so that my vocabulary rule holds.
18. As a writer, I want "Lohn" and never "Salär", so that my vocabulary rule holds.
19. As a writer, I want Germany-only words flagged with the Swiss form (Entscheidung → Entscheid, Angebot → Offerte), so that I see where the text sounds German.
20. As a writer with an audience in Germany, I want to choose the `de` variant, so that the text follows the conventions used in Germany.
21. As a writer, I want no semicolons in German prose and no "Label: Fakt" openers, so that my style rules apply in German too.
22. As a writer, I want the slopometer to detect German on its own, so that I don't need an extra flag.
23. As a writer, I want to force the language with an option, so that mixed or short texts get the right checks.
24. As a writer, I want German findings with the quoted sentence and a short message, in the same format as English, so that the agent handles both the same way.
25. As a writer, I want German finding messages in German, so that the agent quotes them straight in a German review.
26. As a writer, I want German readability as German formulas (Wiener Sachtextformel, Flesch after Amstad), so that the scores mean something.
27. As a writer, I want the language warning only when the analyzer has no profile for the text's language, so that German no longer counts as "not English".
28. As a reviewer, I want the German review mode to keep every fact, name, number and the author's wording, then compare the edit with the original, so that German edits don't lose content.
29. As a reviewer, I want a German Wall of Shame and scores, so that German review reports look like English ones.
30. As an agent that delegates, I want a German prompt block for subagents, so that German text from subagents follows the rules too.
31. As an English user, I want the English output and findings unchanged, so that the German work doesn't break what works.
32. As an English user, I don't want the German model loaded, so that the English run stays as fast as before.
33. As the maintainer, I want language-specific word lists, regexes, models and thresholds in one profile per language, so that adding a check for one language doesn't touch the other.
34. As the maintainer, I want the shared core (masking, splitting, paragraphs, visuals, findings, output) to stay one implementation, so that fixes land in both languages.
35. As the maintainer, I want each German check calibrated on German texts by people and German AI drafts, with its true-hit rate in the changelog, so that German findings have the same evidence as English ones.
36. As the maintainer, I want the calibration corpus to stay outside the public repo, so that internal Lobos texts don't get published.
37. As the maintainer, I want German eval cases from real corrections in the existing harness, so that I can compare German skill versions blind.
38. As the maintainer, I want third-party texts licensed correctly, so that the MIT repo holds only what it may hold.
39. As the maintainer, I want one plugin that installs both skills, so that the install steps stay the same.
40. As a user of vermenschlichen and schweizer-hochdeutsch, I want to know which skill to call, so that I don't run old and new German rules together.

## Implementation Decisions

- The German skill replaces vermenschlichen and schweizer-hochdeutsch. Both are uninstalled when it ships. Later changes in LOGIN's vermenschlichen are ported by hand.
- Each skill's description names its language. stop-slop's instructions point German text to the German skill. When a text mixes languages, the language of the prose decides.
- The repo holds two skills in one plugin, stop-slop (English) and stop-slop-de (German). stop-slop-de's instructions, catalogs, examples, subagent block and finding messages are in German. They follow the Swiss rules themselves (no "ß", straight quotes). The README, changelog, glossary, specs, code and commits stay in English. So does `references/slopometer.md`, which both skills share: it documents a tool, like the README, and gives the command one home. The German skill keeps the German-only facts about the analyzer, such as the variant switch.
- The German catalogs live in a German folder under the references, with German file names. The Helvetism list keeps its CC BY-SA notice there.
- The German skill copies stop-slop's structure: before, while and after writing, a channel table, a tell list, the slopometer step, the subagent block and review mode with the compare step. The content is written for German, not translated.
- The German catalogs take vermenschlichen's patterns, reworded where needed, and add the German-only patterns from this spec: verb bracket, compounds and genitive chains, Funktionsverbgefüge, noun style, Partizip-I tails, connector openers, copula avoidance, stiff verbs and calques from English.
- The `ch` variant takes schweizer-hochdeutsch's rules: no "ß", quotes, comma before "und" and "oder", numbers and money, vocabulary with the owner's rules ("Lohn", "z.B.", "der Gateway"), grammar and Helvetisms. Rules that go beyond the Swiss standard ship too, marked as house rules: straight quotes instead of Guillemets, no comma before "und" between main clauses, "Lohn", "z.B.", "der Gateway", no semicolons and no colon lead-ins. Both the skill and the analyzer default to `ch`. The `de` variant applies when the user says the audience is in Germany.
- German follows the English dash rule: no Gedankenstrich in prose, an unspaced en dash only in ranges.
- The German channel table has no row for commit messages, because commits are in English. Code comments follow the language of their file. Ceilings count sentences or lines, not words. The incident, ticket comment and ADR rows have the same ceilings as stop-slop. The ADR ceiling limits the decision and the bullets, not the pages, because the right length of a document depends on its content. The German table has its own Konzept row, with one sentence or bullet per fact.
- The analyzer splits into a core module and one module per language profile, side by side, so the slopometer wrapper still runs it as one script. A profile holds the spaCy model name, the word lists and regexes, the checks that only exist for that language, the thresholds, the readability formulas and the finding messages. The English profile holds exactly today's behavior.
- The analyzer's interface gains a language option (auto, en, de) and a variant option for German (ch, de). The result keeps all current fields and adds the detected language and the variant. Language-specific metrics appear only for their language.
- Auto detection extends the existing stopword-share check with a German stopword share. The language warning stays for texts that match no profile.
- The script's dependency header lists both spaCy models, because the language is only known at runtime. uv downloads both once. Only the profile in use loads its model. The dependency banner (exit code 3) covers the German model too.
- A German check produces findings only when at least 2 of 3 of its hits on the calibration corpus are real. Below that, it reports a metric. The changelog records each check's rate. Exact checks, which match fixed characters or strings with only one meaning ("ß", quote characters, number formats, placeholders, chatbot debris), are exempt and produce findings from the start. A Lookup needs at least 10 labeled matches before its rate counts. Word lookups such as "etwa", "Salär" and words used only in Germany need calibration. The English checks keep their current status.
- English checks that don't apply to German are left out of the German profile: clauses without "that", contraction rate, Flesch-Kincaid, Dale-Chall, SMOG and noun stacks as written for English.
- The core's visual checks word their findings in the profile's language. Like Exact checks, they count nodes, words or emoji and report without calibration. The check for steps in prose stays off for German (owner's decision in 1.13.0-rganz). Its sequence words are English, and German ones such as "dann" have innocent uses, so they would be a Lookup that needs calibration.
- English checks with a German counterpart get German lists and calibration: announcements, contrast reflex, sycophancy, unsourced claims, unquantified trends, recap frames, paragraph hedges, buzzword clusters, inflated verbs, chat leftovers, bold label openers, dashes, long sentences, subject-verb distance (as verb bracket span) and passive voice (werden plus participle).
- The Swiss checks that are lookups (ß, quote characters, thousands separator, "etwa" before an example, "Salär", Germany-only words from the Helvetism table) need no parse. The comma check needs the dependency parse, so it ships after it reaches an acceptable hit rate.
- Thresholds such as long-sentence words, verb bracket span and compound length come from calibration, not from the English values. A check with many matches is calibrated on a random sample of them. A check with a threshold is labeled on a sample from each band of values, and the threshold is the lowest value where at least 2 of 3 matches are real, weighted by how many matches each band has.
- spaCy's German model can't split a compound into its parts, and the analyzer has no German word list to split against. The analyzer measures a compound by its letters and counts parts only in hyphenated compounds. The owner chose this in 1.10.0-rganz over a splitter package, which every run would have to download and load.
- vermenschlichen is MIT-licensed by LOGIN (LOGIN-TB/claude-skills). The repo keeps LOGIN's copyright and license text and names the source commit. The Helvetism word list is copied from Wikipedia under CC BY-SA 4.0, so it stays under that license with its attribution and is marked as not covered by the repo's MIT license.
- The README and changelog describe the German skill. The fork stays on 1.x, apart from abossard's 2.0: 1.8.0-rganz for the analyzer split, 1.9.0-rganz for stop-slop-de and the lookup checks, 1.10.0-rganz for the checks that need the parse.
- German readability uses textstat's German mode: Flesch after Amstad and the Wiener Sachtextformel, as metrics.

## Testing Decisions

- A good test feeds text into the analyzer and checks the result: findings, messages and metrics. It doesn't test private helpers. One test class per check, with sentences that must be flagged and sentences that must not, as the existing test suite does.
- The main seam is the analyzer's text-to-result function, called with a language option. The second seam is the slopometer command line (JSON and findings output, exit codes), as the existing wrapper tests use it. No new seam is needed.
- All existing English tests pass unchanged after the core and profile split. They are the guardrail for the refactor, so the split comes first, before any German check.
- New tests cover language detection (German, English, mixed, short), the variant switch, the dependency banner for a missing German model, and every German and Swiss check with positive and negative sentences.
- Every German check gets a regression test from a real false positive found during calibration, as the English checks did.
- The eval harness gets about 10 German cases, half of them on `ch` rules, from corrections the owner made to German texts in past sessions. The owner approves the list before it goes into the repo. Their deterministic checks include no "ß", no Guillemets and no comma before "und" between main clauses. A German-speaking judge grades the expectations.
- Prior art: the per-check test classes, the real before-and-after regression tests, the language check tests and the wrapper tests in the existing suite, and the eval cases in the existing harness.

## Out of Scope

- Languages other than English and German, including French and Italian, although LobosY ships in both.
- Austrian Standard German as a variant.
- Swiss German dialect. The skill writes Standard German only.
- Claims about AI detection, watermarks or C2PA. The skill improves text for readers and promises nothing about detectability.
- Changes to the vermenschlichen plugin or the LOGIN repo.
- Spelling and grammar checking beyond the listed Swiss rules.

## Further Notes

- Calibration is most of the work. The corpus has three parts: German texts by people (Confluence pages, tickets, MR comments, mails), German AI drafts of the same kinds from the eval harness's writer models, and texts from Germany to test the `ch` checks against.
- The repo is public, so the corpus lives in its own local folder outside the repo. Only counts and hit rates go into the changelog.
- The work ships in three releases, each with passing tests and a changelog entry. First, the analyzer splits into core and profiles, with English unchanged. Second, the German skill, language detection, German requirement lines (a template that opens with a system as the subject of "muss", "soll" or "darf", such as "Das System muss" or "Wenn …, soll die Anwendung"; any line with "muss" would be too broad, because German prose uses it often) and the lookup checks (German tell lists, and for `ch` the "ß", quotes, numbers, "etwa", "Salär" and words used only in Germany). Third, the checks that need the parse (verb bracket, compounds, genitive chains, Funktionsverbgefüge, comma before "und"), each once it clears the bar.
- vermenschlichen and schweizer-hochdeutsch stay in use until 1.9.0-rganz is installed. In the same step, they are uninstalled, and the owner's global CLAUDE.md rule "run schweizer-hochdeutsch after vermenschlichen" and the matching memory note change to point to stop-slop-de.
- The German catalog starts from vermenschlichen 1.3.0 and adds what the English Wikipedia page changed after vermenschlichen's check of 2026-11-04: claims that a topic shaped discussions (WP:ITSHAPESDISCUSSIONS) and "forms part of the wider", online presence as its own tell, media-coverage emphasis dated to mid-2025 to mid-2026, and the `:::writing{variant=...}` chat artifact.
- External sources (Wikipedia, LOGIN's vermenschlichen, abossard's stop-slop) are checked before each release and ported by hand, as the repo's CLAUDE.md says. The skills never fetch sources on the client.
- Each release is built on its own branch and merged to main after the owner's review. Commits use the repo's style (`feat:`, `fix:`, `docs:`).
