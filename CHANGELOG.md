# Changelog

## 2026-12-03 (1.14.0-rganz)

### Added
- stop-slop-de has three rules from [gmmedia/stop-slop-de](https://github.com/gmmedia/stop-slop-de). The phrase table takes some of its phrases, so `references/de/lizenzen.md` carries its MIT notice. The other two rules are ideas from it in our own words. Extended participial attributes, a long block between article and noun, get a section in `references/de/strukturen.md`, a line in the skill and a line in the review checklist. The skill and the review steps keep one form of address ("Sie", "du" or "Du") through a text, and a revision keeps the original's form. `references/de/phrasen.md` has a new section with stock openers and emphasis phrases, such as "Es liegt auf der Hand" and "Und das ist auch gut so". The slopometer checks none of them. The skill pointer test covers the two new sections.

## 2026-12-01 (1.13.0-rganz)

### Changed
- `tools/profile_de.py` declares each German check once, in `CHECKS`: its label, whether it is exact, a Lookup or a document check, whether it runs for `ch` only, its calibration rate, whether headings keep it and its message. The pattern Lookups keep their rows in `TELLS` and `VARIANT_RULES`, which `CHECKS` takes in. `CALIBRATED`, the heading prefixes and the messages of the two document checks in the core come from it. The rates were code comments. German output doesn't change.
- `Genitivkette`, `Nominalstil` and `Langes Kompositum` keep their measured rates in `CHECKS`, 24 of 100, 19 of 60 (from 3 nouns) and 4 of 80. A Lookup reports once at least 2 of 3 of at least 10 labeled matches are real, so all three stay metrics. The findings table in `references/de/phrasen.md` shows these rates too.
- GLOSSARY.md names the Document check: bold field names and repeated sentences, which look at the whole text.
- `tools/slopcore.py` declares the interface of a Language profile as `Profile`, and each profile module ends with one, `PROFILE`. It holds the name, the spaCy model, the word pattern, the requirement template, the heading prefixes, the messages of the document and visual checks, `findings`, `metrics`, `empty_metrics`, the metric lines for the human report, the variants and `keeps_sentence`. A missing member fails when the profile loads. The CLI takes the metric lines and the variants from the profile and has no branch per language. A third language needs its profile module, its name in `LANGUAGES` and its spaCy model in the dependencies.
- The profiles import only public names from slopcore. Its helpers lose their leading underscore, such as `excerpt` and `shown_token`. `CLAUSE_BREAKS`, the filter for parsed tokens that count as words and the stop-word share move into slopcore, because both profiles had the same code.
- German text gets its visual findings in German, such as "Lange Beschriftung (mehr als 7 Wörter): auf 5 Wörter kürzen, den Rest in den Text schreiben". `CHECKS` has five checks of the kind "visual", and `references/de/phrasen.md` lists them. German node labels are counted with the German word pattern. The English one counted "Größe" as two words. The check for steps in prose stays off for German, because its sequence words are English and German ones such as "dann" would be a Lookup that needs calibration. `docs/spec-german.md` records this. GLOSSARY.md names the Visual check, which reports without Calibration like a Document check.
- In `--json` output, an empty text has the keys of a full result: `sentence_length_mean`, `_stdev`, `_min` and `_max` are 0, and `mtld` follows the findings. A German result has `"language_warning": null`, like an English one. The output of the other English texts doesn't change.
- `tools/analyze.py` no longer re-exports `ALL_AI_WORDS`, `HEDGE_WORD_RE` and `PLAIN_SWAPS`. The tests read them from `profile_en`, and `COMPACT_LIMIT` moves from slopcore to the CLI.

### Added
- Tests check that an empty result has the keys of a full one in both languages, that German visual findings are German and that the profiles import no private name from slopcore.
- A test compares the findings table in `references/de/phrasen.md` with `CHECKS`: every check has a row, and each row shows the kind, the `ch` limit and the rate that `CHECKS` declares. It replaces the test with its own label list, which only checked that each label appears somewhere in the German catalog.

## 2026-12-01 (1.12.0-rganz)

### Added
- The plugin has two Claude Code agents. `agents/reviewer.md` (`stop-slop:reviewer`, Sonnet) reviews one English or German text in its own context. It reads the skill of the text's language and the review steps by `${CLAUDE_PLUGIN_ROOT}` path, edits a copy, runs the slopometer and returns a short report. In report mode it quotes each offender verbatim from the text and writes no file. `agents/fact-checker.md` (`stop-slop:fact-checker`, Sonnet) compares the original with the edit and lists facts that are missing, changed or new, plus claims that the edit cut. It didn't make the edit, so it doesn't take the edit as correct.
- The agents link to the skills and catalogs and copy no rules from them, so nothing has to stay in sync. Tests check that each path in the agents exists, that the headings they name exist, and that both skills keep their own review steps.

### Changed
- Both skills hand a review of about 400 words or more, or of several files, to `stop-slop:reviewer` when the Agent tool offers it. The main agent counts the words with a shell command and passes the file path, an output path, the language, the reader and the mode. It shows the user the reviewer's report and doesn't read or change the output. When the user asked for the file to be edited, it copies the output over the original with a shell command. For a text from the chat, it prints the output with a shell command. Shorter texts follow the review steps in the skill as before. So do agents that don't have the reviewer, such as GitHub Copilot.
- The reviewer starts the fact checker and restores each fact it reports. It leaves out a cut claim, such as "studies show" or "a game-changer", and lists it in its report so that the author can decide. If it can't start the fact checker, it compares the facts itself and its report says "ran in the reviewer, not independent".

## 2026-12-01 (1.11.0-rganz)

### Fixed
- `tools/requirements.txt` listed `spacy>=3.5.0` and pytest, and no spaCy models. It now lists the same packages as the PEP 723 header of `tools/analyze.py`, both model wheels included, so `pip install -r tools/requirements.txt` installs everything. The pip hints in `tools/slopometer`, the dependency banner and the README drop the `spacy download` step.
- `.claude-plugin/marketplace.json` has the plugin's description, which names English and German.
- `docs/spec-german.md` opens with a sentence that says the spec shipped in 1.10.0-rganz and that its problem statement describes stop-slop before that release.

### Changed
- The warning for text that is neither English nor German says that the analyzer checks English and German, and names `--lang de` for German. It said "English only". The English output changes only in this warning.
- The review checklists no longer repeat the skills. `references/review.md` and `references/de/pruefung.md` drop the checks that the tell list under "After you write" in SKILL.md already names. The catalogs explain them. The `ch` checks in `pruefung.md` link to the Varianten section of `phrasen.md` instead of repeating its rules. "Melde dich, wenn" moves from `pruefung.md` to the chatbot phrases in `phrasen.md`. An opening that repeats the question moves from `pruefung.md` to the German tell list and to `strukturen.md`. The subagent blocks keep their own short rules, because subagents don't see the skill.
- The German channel table has the English ceilings. An incident summary has 8 lines. A ticket or review comment turns to a list after two sentences and has 6 lines. An ADR states its decision in one line and adds links. `docs/spec-german.md` says that ceilings count sentences or lines.
- Both skills cap an ADR at one sentence for the decision and at most 5 bullets each for context and consequences. The English skill said "1 page", and a page count says nothing about whether a document is too long. The German table gives a Konzept its own row: its template's headings, one sentence or bullet per fact.
- The German skill follows three rules that the English skill has. It puts first what the user says matters most. It reuses the text around an insertion instead of writing a new framing paragraph. It keeps a contrast whose negated half is a fact.
- The English skill keeps the author's voice when it edits, as the German skill does. Its subagent block bans semicolons.
- An agent loads SKILL.md in full on every call, so both skills move the parts that only some runs need into the references. The slopometer command and how to read its output move to `references/slopometer.md`, which both skills share. The steps for editing existing text move to `references/review.md` and `references/de/pruefung.md`, and the examples to `references/examples.md` and `references/de/beispiele.md`. Each SKILL.md keeps a one-line pointer that says when to open the moved section. Both skills tell the agent to read only the linked section of a catalog. The English SKILL.md goes from 2,380 to 1,776 words, the German one from 2,599 to 2,076.
- `references/slopometer.md` is in English, also for the German skill, because it documents a tool, like the README, and gives the command one home. `docs/spec-german.md` records this exception to German catalogs. The German skill keeps the variant switch and the link to the German findings.
- `beispiele.md` already had a longer form of the German e-mail example in SKILL.md, so that example doesn't move.

### Added
- Tests check that copies stay equal. They compare `requirements.txt` with the PEP 723 header, the two `plugin.json` files with each other, the marketplace description with the plugin's, the eval counts in `README.md` and `evals/README.md` with `evals/evals.json`, and the default models in `evals/README.md` with `evals/copilot_eval.py`.
- The link test that the German skill files had now also covers `skills/stop-slop/SKILL.md` and `references/*.md`.
- A test checks that each link anchor in the skill files, the catalogs and the README matches a heading in its target, so a renamed heading fails the test. Another checks that each SKILL.md links to the sections that moved out of it.

## 2026-12-01 (1.10.1-rganz)

### Fixed
- In PowerShell on Windows, the skills' slopometer command opened a Windows dialog asking which app should open `tools/slopometer`, because the file has no extension and PowerShell doesn't read its `#!` line. Both skills and the README now name `uv run --quiet --script ../../tools/analyze.py` for PowerShell. Bash keeps the wrapper.

## 2026-12-01 (1.10.0-rganz)

### Added
- `tools/profile_de.py` has the German checks that read spaCy's dependency parse, as `docs/spec-german.md` plans them. Each one counts in `german_lookups` and adds findings only once it is calibrated. They skip headings and requirement lines, apart from `Angehängte Deutung`, a pattern like the other Lookups.
- Four of them are calibrated and add findings. Opus subagents labeled a sample of each check's matches on the calibration corpus without seeing who wrote the text. A check with a threshold got a sample from each band of values, and its rate is weighted by how many matches each band has.
  - `Satzklammer`: 12 words or more between the finite auxiliary or modal and the participle or infinitive at the clause end. From 12 words, 22 of 32 brackets were real, 68% weighted. Under 10 words, none were.
  - `Langer Satz`: 28 words or more. From 28 words, 25 of 37 sentences were real, 73% weighted. From 20 to 27 words, none were. The misses are lists that read easily and text that the splitter joined, such as code comments.
  - `Funktionsverbgefüge`: a pale verb with an action noun ("eine Entscheidung treffen", "zur Anwendung kommen"), and "erfolgen", "durchführen" or "vornehmen" with a noun on -ung, -tion, -nahme or -yse ("Die Auszahlung erfolgt"). 59 of 71 matches were real. "zur Verfügung stellen" (1 of 20 real), "in Betrieb nehmen" (0 of 6) and "Massnahmen treffen" (0 of 3) are fixed terms, so they stay out. With them the rate was 60 of 100.
  - `Komma vor und`, for `ch` only: a comma before "und" or "oder" between main clauses, list items or equal subordinate clauses, after the owner's house rule. A comma before a dangling "und" with nothing after it stays unflagged. It stays unflagged where the comma closes a subordinate clause, an infinitive group, a relative clause or an insertion that starts with a word such as "zum Beispiel" or "darunter", and before "und zwar" and "und sei es". A comma after a space is a gap from a converted page. 104 of 129 matches were real. The insertion rule then removed 15 false positives and 6 real matches, so 98 of the 108 matches left are real. An insertion with no opening word ("der Server, unser ältestes Gerät, und") still reads as a list item.
- Four checks stay metrics, below 2 of 3:
  - `Langes Kompositum`: a common noun over 20 letters, or three hyphenated parts that aren't abbreviations. 4 of 80 matches were real. Most long nouns in the corpus are established terms, authority names or titles.
  - `Genitivkette`: two genitive attributes in a row. 24 of 100.
  - `Nominalstil`: three or more nouns on -ung, -heit, -keit or -tion in a sentence. About 3 in 10 matches were real at every count from 2 to 6.
  - `Angehängte Deutung`: a tail like ", was die Bedeutung unterstreicht" or ", was zeigt, dass". It had one match.
- Regression tests for each calibrated check, with sentences shaped like the false positives found while labeling. The four metrics get theirs when they are calibrated, because their false positives still match. The labels are committed in the corpus repo.

### Changed
- `skills/stop-slop-de/SKILL.md`, `references/de/strukturen.md` and `references/de/pruefung.md` use the calibrated thresholds: split a sentence of 28 words or more, and rework a verb bracket of 12 words or more. The provisional values were 25 and 8. The compound rule keeps its three parts as writing advice, because the analyzer can't count parts. `strukturen.md` has a section on long sentences, and `phrasen.md` lists the new findings.
- The spec planned compounds measured in parts. spaCy's German model can't split a compound, and the analyzer has no German word list to split against, so the owner chose letters, with parts counted only in hyphenated compounds. `docs/spec-german.md` records this.
- The thresholds come from the labels, not from comparing texts by people with the AI drafts. In this corpus, the Swiss texts by people have longer sentences, brackets and compounds than the AI drafts, which are short articles written from fact lists. Sentences of 28 words or more, for example, are 10% of the Swiss sentences by people and under 1% of the AI drafts.

### Not added
- A German passive-voice check, which the spec lists among the English checks with a German counterpart. It was not part of this release's plan.

## 2026-12-01 (1.9.0-rganz)

### Added
- `skills/stop-slop-de` is the German skill. It follows the structure of stop-slop: before, while and after writing, a channel table, the tells, the slopometer step, a block for subagents and review mode with the fact comparison. Its rules are written for German: the verb bracket, compounds and genitive chains, noun style and Funktionsverbgefüge, avoided copulas, stiff verbs, participle tails, connectors at sentence start, calques from English and the Vorfeld. The `ch` variant is the default and takes the rules of schweizer-hochdeutsch, with the owner's rules marked as house rules. The channel table has no commit row, because commits are English.
- `references/de/` holds the German catalogs: `phrasen.md` (tells by function, evidence vocabulary, plain verbs, the variant rules and what each slopometer finding means), `strukturen.md`, `pruefung.md` (checklist, Wall of Shame, scores), `beispiele.md` and `helvetismen.md`. The examples are constructed until the German eval cases exist. `lizenzen.md` keeps LOGIN's MIT notice for vermenschlichen (commit 471a7a2) and marks `helvetismen.md` as CC BY-SA 4.0.
- Tests check that the German skill files follow their own `ch` rules (no "ß" and no typographic quotes outside code), that their links resolve and that the catalog explains every German finding.
- Ten German eval cases (`de-` in `evals/evals.json`), picked by the owner from 16 candidates that came from 30 real corrections. Five test the Swiss rules: "Lohn" instead of "Salär", "der Gateway" and "z.B." before an example, the comma before "und", Swiss number formats in a translation and keeping the owner's wording in a spelling check. Five test German writing in general: impersonal tone, wrong claims in a guide, proof notes in a ticket, unclear references and colon openers. The fixtures are synthetic. The harness detects stop-slop-de, checks "ß" and typographic quotes for cases with `"variant": "ch"`, tells the judge that the readers are in Switzerland, and reads and writes text as UTF-8.
- stop-slop's description names English and points German text to stop-slop-de. The language of the prose decides for mixed text.
- The German Lookups split online presence from claimed notability (`Online-Präsenz`), add "prägte die Diskussion über" and media coverage to the debate and notability tells, "ist Teil eines grösseren …" to inflated significance and "verfügt über" to `Kopula umgangen`. All of them stay metrics until they have enough matches.
- The skill's thresholds for sentence length (25 words), the verb bracket (8 words) and compounds (3 parts) are marked as provisional until calibration gives German values.
- `tools/profile_de.py` checks German text. With `--lang auto`, a text with more German than English function words goes to it, and other languages still go to English with its warning. Code, link targets and quotes don't count, so German quoted in an English sentence stays English. German words keep their umlauts in word counts.
- `--variant` and `analyze_text(variant=...)` set the standard for German text: `ch` (Switzerland, the default) or `de` (Germany). The JSON names it under `variant`, which is `null` for English.
- Four `ch` checks are Exact checks: they match fixed characters, so `docs/spec-german.md` exempts them from calibration. `Eszett` flags "ß" and gives the Swiss spelling. `Anführungszeichen` flags „…“, «…», ‹…› and curly quotes, after the owner's rule of straight quotes. `Tausendertrennzeichen` flags 1.000 instead of 1'000, also in 1.234,50. `Geldbetrag` flags a comma between Franken and Rappen (CHF 12,50 instead of CHF 12.50). "ß" inside quotes stays unflagged, because a quote keeps its source's spelling. On the calibration corpus, Swiss texts by people have no "ß" and one point separator ("7.400 Quadratmeter"). AI drafts written without a Swiss hint have "ß" 106 times, and those with one only once.
- German Lookups count in the `german_lookups` metric, with up to three examples per check in `german_lookup_examples`. The tells follow the pattern catalog of LOGIN's vermenschlichen. The `ch` variant rules follow the owner's rules on "Salär", on "etwa" before an example, and on words from Germany where Switzerland has its own form. A lookup adds findings only when at least 2 of 3 of its matches on the corpus are real. The spec sets the 2 of 3. The floor of 10 labeled matches is new, because a handful of matches can't show a rate, and the spec now has it. Three checks meet that bar: `Konnektor am Satzanfang` (188 of 199), `etwa als Beispiel` (35 of 36) and `Wort aus Deutschland` (88 of 105; the misses are names and German legal terms, and words after a hyphen or "Deutsche" now stay out). "nicht nur …, sondern auch" reached 2 of 12, so it stays a metric. The other tells had fewer than 10 matches. The AI drafts are encyclopedia articles written from facts, and the internal Lobos sources the spec names (Confluence, tickets, MRs) have no text from before 2022-12-01. Those tells need tickets, mails and AI chat drafts in the corpus before they can be calibrated.
- Placeholders ("[Datum einfügen]", "TT.MM.JJJJ") and chatbot debris add findings at once, because they match exact strings. `GLOSSARY.md` calls them Exact checks, and `docs/spec-german.md` now exempts them too. The debris pattern moved to `slopcore`, since it doesn't depend on the language.
- German sentences don't end at a common abbreviation ("z. B.", "Fr.", "Nr.", "Art.", "Mio."), before a lowercase word, or at an ordinal before a month or a counted word ("am 3. Mai", "im 19. Jahrhundert").
- German requirement lines open with "Das System muss …" or "Wenn …, soll die Anwendung …": a system as the subject of "muss", "soll" or "darf". The spec first named "muss" and "soll" alone, and now has this narrower template, which also takes "darf". German prose uses "muss" often, and every line with it would lose all its findings.
- German readability as metrics: `flesch_amstad` and `wiener_sachtextformel`, from a textstat instance set to German, so the English metrics stay English. Also `german_stopword_share`.
- The bold-label and repeated-sentence findings speak the language of the text.
- The calibration corpus has 293 Swiss texts by people (99,142 words), 108 texts from Germany (90,610 words) and 120 AI drafts by Sonnet and Opus paired with Swiss texts (42,167 words). The Swiss texts come from Wikipedia, ch.ch and federal offices, IT Magazine and Lobos4 code comments. Texts by people were written before 2022-12-01. The corpus stays outside this repo.

### Changed
- The dependency check and banner cover `de_core_news_sm`, and the script header installs it.
- The analyzer masks German quotes („…“, «…», »…«) like English ones. In English text with such quotes, the stop-word share now leaves the quoted words out. Every other value of 48 English inputs is the same as in 1.8.0.
- The dependency-banner tests read stderr as UTF-8, so they also pass on Python 3.12.
- A "Warning:" line in the analyzer output now means the text is neither English nor German, and `skills/stop-slop/SKILL.md` says so.

## 2026-11-30

### Changed
- Version 1.8.0-rganz splits the analyzer for more languages, as `docs/spec-german.md` plans. `tools/slopcore.py` holds what needs no word list: masking, sentence and paragraph splitting, the spaCy parse, visuals, document-wide checks and the metrics without a lexicon. `tools/profile_en.py` holds the English word lists, patterns, checks, thresholds and messages. `tools/analyze.py` stays the script that the slopometer runs. I compared the JSON before and after the split on 55 Markdown files from local repos and five edge inputs. Every value is the same, apart from the new `language` key. The order of the keys changed: the English metrics now follow the shared ones.
- spaCy models load on first use, so only the profile in use loads one. The dependency check imports each model package, which is cheap. The CLI then loads the model in use before the analysis. A model that imports but cannot load still stops it with exit code 3, for example a model built for another spaCy version.
- `references/contrastive-framing-research.md` and `references/phrases.md` point to the module that holds the code now.
- `analyze_text()` takes `language` ("auto" or "en"), and the CLI takes `--lang`. The result names the language under `language`. A language without a profile raises `ValueError`, or exits with code 2 on the CLI.
- `TestSpacySinglePass` counts calls through the model cache in `slopcore`, because the model is no longer a variable of `analyze.py`.

### Added
- Version 1.7.1-rganz ports the tell that Wikipedia's Signs of AI writing added in November 2026 as WP:ITSHAPESDISCUSSIONS. `tools/analyze.py` flags `Discussion claim`: a topic that "shaped conversations about", "sparked a broader debate", "prompted broader reflection" or "raises profound philosophical questions", with no participant named. A citation in the sentence exempts it. It also flags `Wider-whole claim` for "forms part of the wider", which the same page added under superficial analyses. On 503 English Markdown files from local repos, neither check fired, so they cost nothing on technical writing. `references/phrases.md` describes both under Discussion Claims.
- Three tells from the same page that the fork never covered. `Media-coverage claim` flags notability told through coverage ("has been featured in various national publications", "received widespread media attention"). `Online-presence claim` flags "an active social media presence" and "a strong digital presence". `Chatbot artifact` flags citation and wrapper debris from ChatGPT, Copilot, Gemini, Grok, DeepSeek and Perplexity (`utm_source=chatgpt.com`, `:contentReference[oaicite:0]`, `[cite: 1]`, `[web:1]`, `:::writing{`), after the Markup subpage and the provider table in LOGIN's vermenschlichen. It reads link targets and skips inline code. None of the three fired on the same 503 files. `references/phrases.md` has Notability Claims and a debris table under Chat Leftovers.
- `CLAUDE.md` asks for a check of the external sources before each release. `GLOSSARY.md` defines the terms of the planned German skill, and `docs/spec-german.md` specifies it.

### Fixed
- Version 1.8.0-rganz reads `--file` as UTF-8 and writes UTF-8. On Windows, Python 3.14 and older used the code page, so a closing curly quote stopped the analyzer with UnicodeDecodeError, and em dashes counted as 0.
- The wrapper tests run on Windows. They called `tools/slopometer` directly, which Windows cannot execute, so three tests failed with WinError 193. They now run it through Git Bash, as Claude Code does on Windows, and keep the full environment there, because uv needs the system variables. The python3-fallback case is skipped on Windows, because hiding uv needs symlinks, and those need admin rights.

## 2026-11-29

### Added
- Version 1.7.0-rganz makes "Reviewing existing text" in `SKILL.md` three steps: edit, compare the edit with the original one fact at a time, and report. The edit leaves quotations, names, identifiers and the text's title as written. It keeps a tell word that carries a fact, and a contrast whose negative half is a fact. It also keeps wording that the editor cannot resolve, such as a relative date or a number without a unit. Facts that a bracket or a semicolon only sets side by side stay as they are. The report says how many facts the editor compared, which ones it restored and where unclear wording stayed. `references/review.md` and the Technical-Register Slop section of `references/phrases.md` point to the section.
- The steps come from a comparison with humanizer 4.0.0. One agent per skill edited ten agent-written backlog tickets (3,774 words), and a blind judge compared each pair. The judge preferred this skill's edit in all ten and scored its fidelity 4.5 of 5, against 5.0 for humanizer. A rerun with the new steps made one of the slips below, the bracket. A second judge scored its fidelity 4.8 against 4.9 and preferred it in all ten, and the migration note still came last in every ticket. The slips of the first run:
  - a unit added to a bare number
  - "tonight" turned into "the same night"
  - a semicolon turned into "because"
  - a bracket of three items turned into "measured on" a date
  - "deliberately" cut where it meant "on purpose"
  - three titles changed
  - an identifier capitalised at the start of a sentence
- That rerun wrote "and not" 12 times where the originals have "rather than" or ", not". The first run did so 5 times. The editor kept the negative half as a fact and swapped the connector. The sentence on contrasts and the wording on brackets came after that rerun. A third run on three of the tickets wrote "and not" 0 times, kept 7 of 8 "rather than" and left the bracket as written.
- Eval case `review-ticket-keep-wording`: a synthetic ticket with the same traps. Its checks fail on a changed title and a capitalised identifier. They also fail on a unit on a bare number, a date for "tonight" and a cause added to a note. Nobody has run the case yet.

## 2026-11-27

### Changed
- Version 1.6.1-rganz: `references/examples.md` comes from abossard/stop-slop 2.0. It keeps every slop text of the earlier file and adds seven whole inputs (a README, a status, an incident summary, an issue comment, an ADR and more), each with a rewrite and a list of what changed. Six rewrites were changed to follow this fork's rules too. Example 20 lost its bold slogans and its "not X" contrasts, example 18 its bold emphasis and its slogan line. Examples 15, 24 and 27 split sentences over 25 words, and "therefore" and "provides" became "so", "offers" and "has". The README links to the new section name.

### Added
- Version 1.6.0-rganz adds the remaining constructions of Clark, Martin & Mahowald 2026 as text rules. `SKILL.md` asks to spell out labels made up during a long session, to use phrases that people already say instead of coined labels and nouns used as verbs, and to give things plain verbs instead of human ones. `references/structures.md` has Human Verbs on Things and Coined Phrases and Nouns as Verbs, with the study's examples, and `references/review.md` checks both. The block for subagents names the study rules.
- `tools/analyze.py` reports `human_verb_count` and `human_verbs`: a thing as the subject of a verb that needs a person ("`is_file()` swallows that"). The verb list is readcheck's, extended, and it leaves out verbs that engineers use literally of software. About 7 in 10 hits on 85 docs and ADRs are real, so it adds no finding.

### Changed
- `Bold label opener` skips glossary entries: a bold term with a colon alone on its line and the definition below, the format of the domain-modeling skill. Definition lists ("- **Term**: explanation") still count.

### Not added
- The translator check of abossard's 2.0 ("read each sentence as a translator would"). Two agents revised six AI-written texts from a long session with stop-slop, one with this sentence and one without. With it, the texts grew by 10%, long sentences went from 0 to 5 and subjects far from their verbs from 2 to 6, and 3 of 149 facts changed, one of them reversed. Without it, all 149 facts stayed.
- A round trip through Japanese, the study's own method, as a check. Two agents translated the same six texts to Japanese and back. The round trip added constructions instead of removing them (clauses without "that" 1 to 3, subjects far from their verbs 2 to 5) and changed 7 of 149 facts.

### Added
- Version 1.5.0-rganz: `tools/analyze.py` flags `Clause without "that"`, an object relative clause with a noun subject and no "that": "behaviour the old code never reached". A pronoun subject ("the file you sent") and adverbial heads ("the way it works") stay unflagged. The check is ported from abossard/stop-slop's `readcheck`, after Clark, Martin & Mahowald 2026. On 75 English docs and 10 ADRs it found 68 clauses, and all but one were real. `references/structures.md` gives the rule, and `SKILL.md` and `references/review.md` point to it. The skill's own text now keeps its "that" in nine places.

### Changed
- Version 1.4.0-rganz: the parser reads inline code, bare URLs and quoted text as one placeholder word, as abossard's `readcheck` does, instead of as spaces. Blanked, they left sentences without a subject or an object, so "`Resolver` (plain strings) and `Provider` (one per tenant) change only the database name" had no subject for its verb. Findings show the original code. Word count and the word lists still skip the masked text, and noun stacks and difficult words ignore the placeholder.
- Version 1.3.0-rganz merges abossard's release of 2026-10-24, described in its own section below. `SKILL.md` follows his structure: before, while and after writing, with a shape and ceiling per channel. The rules from the 2026-11-17 section now sit in "While you write" and in the tells of "After you write". The full checklist, with the checks added on 2026-11-17, is in `references/review.md`.
- `--findings` prints the language warning above the findings. Without it, a German text came back as "No findings." and looked clean.
- The plugin installs from rganz/stop-slop. It keeps the AI-tell rules and the slopometer, which abossard/stop-slop dropped in 2.0.0. It holds the changes of the 2026-11-17 section below.

### Fixed
- Version 1.2.1-rganz.
- `Subject far from verb` counts the distance as the message says, "10 words apart", like abossard's `readcheck` and the quick check. It counted the words between subject and verb, one fewer, and missed sentences such as "Changes that involve destructive actions or hard-to-reverse decisions are one-way doors."
- `Subject far from verb` counts only words with a letter or digit, so masked code and markdown symbols add nothing. It skips a pair with a colon, semicolon or dash between them, where the parser joined two clauses ("Trigger: what fires each run ... or a schedule"). On 85 English docs and ADRs, the findings drop from 35 to 24, and about half are real instead of about a third. readcheck's verb-to-object check was not ported: on the same files, almost all of its hits were verbs at the start of a bullet read as part of a long object.
- A period, question mark or exclamation mark at the end of a quote still ends the sentence. The quote masking blanked it, and two sentences merged into one.

### Added
- Version 1.2.0-rganz.
- `tools/analyze.py` reports `noun_stack_count` and `noun_stacks`: three or more nouns in a row that modify one head noun. The check is ported from abossard/stop-slop's `readcheck`, after Clark, Martin & Mahowald 2026. It adds no finding, because many stacks in technical prose are established terms. It skips headings, symbols and stacks in a sentence without another verb, where the parser most likely read a verb as a noun. `references/structures.md` gives the rule under Noun Stacks.

## 2026-11-17

### Added
- `tools/analyze.py` flags unsourced attributions ("studies show", "many experts agree", "it is widely believed") and trends with no number ("has significantly increased", "in recent years"). A determiner or possessive before the noun, a citation in the sentence, or a digit exempts the sentence. `references/phrases.md` lists the patterns under Unsourced Claims.
- `tools/analyze.py` flags recap openers ("In summary,", "To sum up,", "In short,") and preview frames that promise factors without naming them ("there are several key factors to consider"). `references/structures.md` describes both under Recap Frames.
- `tools/analyze.py` flags a paragraph with two or more paragraph hedges ("That said,", "Of course,", "It's important to remember"). Blank lines separate paragraphs. `references/structures.md` describes them under Paragraph Hedges.
- `tools/analyze.py` flags three different words from its AI vocabulary lists in one paragraph as `Buzzword cluster`, the rule `references/phrases.md` already gave. Tier 2 adds "unlock", "elevate", "journey" and "game-changer", flagged only next to another signal or in a cluster.
- `tools/analyze.py` flags inflated verbs ("unveiled", "forged a partnership", "delivered a keynote", "drew 100 votes", "serves as a") and suggests the plain one. `references/phrases.md` lists them under Inflated Verbs. Only "serves as" has a written source. The others come from one anecdote, and the section says so.
- `tools/analyze.py` reports `coordination_lengths`: pairs, triads and longer series, from spaCy's coordination parse. It has no threshold and adds no finding, because three is the shortest series and triads lead in ordinary prose too.
- `references/structures.md` describes pet words, a metaphor or connector reused across a whole text, and adds paragraphs of even length to Rhythm Patterns. Neither has an analyzer check, because a counter cannot tell a pet word from a topic term.
- `tools/analyze.py` reports `english_stopword_share` and sets `language_warning` when a text of 30 words or more has under 10% English function words. German prose scores 3 to 4%, English 13% and up, with a median of 51% over 88 markdown files. Before, a German paragraph full of AI phrases came back with no findings. Issue #3, item 4.
- `tools/analyze.py` flags chatbot sign-offs ("I hope this helps", "Would you like me to") in the last paragraph and knowledge-cutoff disclaimers ("As of my last update", "Based on available information") anywhere. `references/phrases.md` lists them under Chat Leftovers. Issue #3, item 6.
- `tools/analyze.py` reports `spaced_dash_count` (en dashes and ` -- ` with a space on each side, standing in for em dashes) and `curly_quote_count`. Neither adds a finding, like `em_dash_count`. An unspaced en dash in a range stays out. Issue #3, item 6.

### Changed
- `SKILL.md` runs the slopometer on documents and on text the user asks to review, and skips chat replies, commit messages and code comments. Before, it asked for a run before every reply over about 100 words, at one tool call each. Issue #3, item 7d.
- The analyzer skips text in double quotes, straight or curly, as it skips inline code. A quoted word is mentioned, not used, so `("load-bearing", "not merely")` no longer counts as writing "load-bearing". Single quotes stay, because ' and ’ are also apostrophes. Word count, sentence length and readability still count quoted words, because the reader reads them. Issue #3, item 3.
- The plain-word swaps for "implement", "however" and "currently" appear only next to another issue in the same sentence, like tier-2 words. "Implement an interface" no longer gets "do". "Provide" stays flagged alone, because the real before/after pair 2 relies on it. Issue #3, item 5.
- The `Hedge stacking` check covers the whole "Hedge words to watch" list in `references/structures.md`. It adds "it is possible that", "it is likely that", "to some extent" and "more or less", and a test keeps the two lists in sync.

### Fixed
- The skill's own instructions used em dashes while telling the agent to use none: `SKILL.md` (the `jq` line and the Wall of Shame table), `structures.md` and `phrases.md`. They now use colons, commas and periods. Four analyzer messages ("Negative parallelism", "Sycophantic opener", "Throat-clearing", "Importance inflation") drop theirs too. Specimens of the em-dash pattern keep it. Issue #3, item 7b.
- `TestWrapper`'s python3-fallback case passes where uv lives in `/usr/bin`, as with the Arch package. Dropping uv's directory from PATH used to drop bash with it, and the wrapper exited 127. The test now links bash, dirname and python3 into a temp directory first. Issue #3, item 7c.
- `tools/analyze.py` reads "it's" as "it is" and accepts curly apostrophes when it matches AI phrases and sentence starters. "It's worth noting", "It’s important to note" and "In today’s" went unflagged before.
- `tools/analyze.py` flags the filler phrases that `references/phrases.md` tells writers to cut: "at its core", "at the end of the day", "when it comes to", "in a world where" and "the reality is". Each yields a `Filler phrase` issue. "At its core" and "at the end of the day" need a following comma, so their literal sense stays unflagged. A test checks every phrase on that list against the analyzer.
## 2026-10-24

### Changed
- `SKILL.md` works before drafting. The author takes the requested size literally, notes what the reader needs, picks a shape and ceiling per channel (chat, status, PR, commit, comment, email, code comment, doc note, ADR, plan) and reads the surrounding text before adding to a file. Drafting rules are fewer and positive; the tell list moved to the check after drafting.
- The description is quoted and asks agents to load the skill before writing anything a person will read. An unquoted ": " made the frontmatter invalid YAML, and Copilot then skipped the skill without an error.
- Deliverables never mention the skill, the analyzer, its metrics or scores. In 159 Copilot invocations, 51 listed the skills used and 34 pasted metrics into documents.
- The slopometer step is one command, `../../tools/slopometer --findings --file <path>`, and runs only for saved drafts over about 150 words. Agents had opened the analyzer source 61 times to learn its output and queried 54 times for JSON keys that do not exist.
- The Quick Checks, Wall of Shame and Scoring moved to `references/review.md` and apply only to review reports.

### Added
- `tools/analyze.py --findings` prints at most 10 findings, one per line, without metrics. The README documents the JSON keys.
- The analyzer flags a sentence-final ", not X" as `Contrast tail` and asks whether the reader might assume X. In 159 Copilot invocations, about 230 such tails appeared and 17 were flagged.
- `Bold label opener` flags "**Label:**" openers once two or more paragraphs or list items use them.
- `Repeats sentence N` flags a sentence that matches an earlier one word for word or nearly (word overlap of 0.8 or more, at least 6 words), compared with code and paths included.
- Requirement lines (EARS "shall" clauses, IDs such as `C1-5:`) get no findings, and headings keep only word-choice findings. On 60 real blueprints, long-sentence findings fell from 811 to 557 and passive-voice findings from 1,244 to 1,047.
- A paste-in writing contract for subagents that draft text, since they do not load the skill.
- `references/evidence.md` has a Prevention section: why models pad (length and typicality rewards), why few positive rules beat long ban lists, and why ceilings beat exact lengths.
- `evals/` runs the skill through GitHub Copilot CLI on 15 writing tasks built from the owner's real corrections. It grades deterministic checks, slopometer metrics and judge-model expectations, and compares versions blind against a reader profile.

## 2026-10-19

### Fixed
- `tools/analyze.py` runs on Python 3.13 and 3.14. Its inline metadata now asks for spaCy 3.8 and `en_core_web_sm` 3.8.0. The pinned 3.7.1 model held spaCy at 3.7.5, whose `blis` 0.7.11 fails to build on either version.
- `SKILL.md` gives the analyzer command as `../../tools/slopometer`, relative to the skill file like its reference links. An agent's shell starts in the user's project, where `tools/slopometer` does not exist.
- The Throat-Clearing Preamble table in `references/structures.md` shows its "Here's the thing:" row again. It had been joined to the row above.

## 2026-09-26

### Added
- `tools/analyze.py` flags sentences over 25 words, words with a plainer swap, stacked nominalizations and passives with no actor. It also flags an -ing clause that closes a sentence after a comma, and a subject 10 or more words from its verb. Defensive negation also catches completeness denials. New JSON keys report the counts: `long_sentence_count`, `plain_swap_count`, `nominalization_density`, `mean_dependency_distance`, `smog_index`, `dale_chall_score`, `difficult_word_rate`.
- Visual checks flag big Mermaid diagrams, long node labels, deep subgraphs, emoji used as decoration and steps written as a paragraph. `visual_findings` lists them with source line numbers, and `bold_density` counts prose bold without a finding.
- `references/visuals.md` says which content earns a diagram, table, list or prose, and lists the visual slop patterns.
- `references/phrases.md` adds a Plain Words table. Each row comes from the plainlanguage.gov list or the Plain English Campaign A to Z. A test keeps the table in sync with the analyzer.
- `references/structures.md` quotes the owner's real specimen of compliance narration and says what to write instead.
- `references/examples.md` adds seven real before/after pairs from the owner's commits in public repositories, each with slopometer numbers. A regression test checks that every BEFORE yields more issues than its AFTER.
- `skills/stop-slop/SKILL.md` adds four rules: length follows information, describe what the thing does, overview first, and plain words. It also adds quick checks for zombie nouns, -ing tails, subject-verb distance and visuals.
- The Wall of Shame gains a 🖼️ row, and Scoring gains a Visual fit row that passes at 42/60.
- The README Evidence section gives a source and an evidence level for each rule.

### Changed
- The sentence splitter ends a sentence at each markdown block boundary and skips fenced code. Headings, bullets and tables no longer merge into fake long sentences.
- A list item keeps its wrapped lines, and an ordered-list number never forms a sentence of its own.
- Inline code, link targets and bare URLs stay out of the word count and the sentence detectors. Link text still counts, and findings quote the sentence as written.
- spaCy parses each input once, and every detector reads its tokens from that parse by character offset.
- The adverb rule covers empty intensifiers and assertion adverbs, the two kinds the evidence supports cutting.
- The passive rule asks you to name the actor and allows passive when the thing acted on is the topic.
- `SKILL.md` frames sentence rhythm as an AI tell and asks for an average of 15 to 20 words, with a split past 25.
- Research citations moved from `SKILL.md` to the README, so the skill carries instructions only.
- The `SKILL.md` frontmatter triggers on requests to make text clearer and on diagram or table reviews.
- The README example output shows real output of the analyzer, with the command that produced it.
- The analyzer requires spaCy, `en_core_web_sm`, textstat and lexicalrichness. Without one of them it prints a banner on stderr and exits 3 instead of reporting degraded results. The `python3` wrapper hint names the four as required.

## 2026-08-11

### Added
- **Importance inflation via "decisive"** in `tools/analyze.py`: the verdict, role, turning-point and call-to-action frames listed in `references/phrases.md` are matched as collocations, not as a word, because the bare adjective is ordinary in military, sports and election prose. Ships with negative-control tests. `decisive`, `decisively` and `decisiveness` also join `AI_TIER2_WORDS`.
- **Defensive negation detector** in `tools/analyze.py`: flags a finished clause followed by a denial of a weaker claim nobody made (`asserts elapsed time, not merely that an error came back`; `the assertions are load-bearing, not decorative`). Separate from negative parallelism, which needs a `but`/`it's` alternative to complete the frame; here the denial stands alone. A sentence already reported as negative parallelism is skipped, so one negation frame yields one issue. That guard lives in `_generate_findings` control flow rather than a regex lookahead, because the sentence splitter leaves embedded periods (`v3.5`, `.But`) inside a sentence where a lookahead's `[^.!?]*` scan would stop early.
- `references/phrases.md`: **Technical-Register Slop** section covering importance labels (`load-bearing`, `decisive`, `the crux`, `not optional`), unimportance labels (`inert`, `no-op`, `cosmetic`, `harmless`, `dead code`), assertion adverbs (`exactly`, `actually`, `correctly`, `cleanly`), `silently` on its own, deliberateness signalling, self-praise adjectives, verdict openers, and sycophantic acknowledgements.
- `references/structures.md`: negation-as-proof, restatement escalation, em-dash bold clause, bold-label colon, parenthetical proof-stuffing, sentence bloat, self-interrogation, count-and-close, and justification tails.
- `references/examples.md`: nine before/after pairs (examples 6–14), each quoted verbatim from a single message in the source corpus.
- `skills/stop-slop/SKILL.md`: three core rules and eleven quick checks for the technical register.
- Regression tests for two failure modes found in review: a sentence matching both negation detectors is reported once, and pathological whitespace completes in under two seconds.

### Changed
- Frequency claims are measured over 1.82M words of assistant output (10,369 turns) and 1.02M words of blueprints (265 files), sentence-split with `_split_sentences` from `tools/analyze.py` at commit `b287cc1`: 87,261 and 48,739 sentences. Highest-volume tell is the em-dash bold clause at 15.2% of chat sentences.
- `not merely` / `not just` / `not only` added to the model-era signature marker table. It appears as a comma-framed tail at near-identical rates in both corpora (0.4% of blueprint sentences, 0.2% of chat), so the two are not compared.

### Fixed
- The second defensive-negation pattern wrote the optional article as `(?:a|an|the)?\s*` after `not\s+`, letting two quantifiers match the same run of spaces. That backtracked quadratically: 8.2s on 20,000 spaces. The article now owns its trailing whitespace, and the same input completes in 0.005s.

## 2026-08-10

### Added
- **Signature markers** in `tools/analyze.py`: occurrence-counted detection of model-era tics (`load-bearing`, `honest take`, `not nothing`, `sit with that`, `doing a lot of work`, `seam`). Counted by occurrence rather than density because the measured rate (19.5 hits/100k words on Opus 5) sits far below the 10/1000 density threshold.
- **Structural detectors**: negative parallelism (`it's not X, it's Y`), sycophantic openers (`You're absolutely right`), and throat-clearing metadiscourse (`Let me be honest`). Each ships with negative-control tests so ordinary negation and ordinary second-person sentences stay unflagged.
- **`syntactic_templates`** metric: POS n-gram template repetition for n in 4..8, following Shaib et al. 2024 (arXiv:2407.00211). Reported without a threshold, since the rate climbs with document length rather than measuring templating alone. `None` below 100 POS tokens or when spaCy is unavailable, with `syntactic_templates_unavailable_reason` distinguishing the two.
- **`kobak_common10_density`**, **`tier2_density`**, and **`em_dash_count`** metrics.
- `references/phrases.md`: model-era signature marker section.
- `references/structures.md`: sycophantic openers and throat-clearing preamble sections. Negative parallelism was already covered under "Binary Contrasts"; it is now machine-checked.

### Fixed
- `AI_TIER2_WORDS` and `KOBAK_COMMON_10` were defined but never read. Tier-2 words now raise an issue when clustered with another signal in the same sentence, and the common-10 set has its own density metric.
- Lexicon lookups no longer trust spaCy's lemma alone. In `The comprehensive review delves into crucial insights.`, spaCy tags `delves` as a noun and lemmatizes it to `delf`, silently dropping a tier-1 word. A lexicon miss now retries with suffix stripping.

### Changed
- Phrase matching uses one precompiled alternation instead of one regex scan per phrase. Equivalence verified across 3,000 randomized inputs. Per-call cost is unchanged within measurement noise; the change removes an O(phrases × text) scan that would have grown with the lexicon.

## 2026-06-01

### Added
- `tools/slopometer` wrapper script: prefers `uv run` (PEP 723 inline deps, zero-setup), falls back to `python3` with a stderr hint when `uv` is missing.
- PEP 723 inline-script metadata in `tools/analyze.py` so `uv run` resolves all deps (including the `en_core_web_sm` spaCy model wheel) on first invocation.
- Skill (`skills/stop-slop/SKILL.md`) now defines a **Quantitative check** step that invokes the wrapper before delivering prose.
- Parametrized `TestWrapper` cases covering `uv` and `python3-fallback` paths; `test_wrapper_no_runners_exits_nonzero` for the missing-runner contract.

### Changed
- README "Analysis Tool" section leads with `uv`; the manual `pip install` flow is documented as fallback.

## 2026-01-13

### Added

**Phrases (references/phrases.md)**
- Throat-clearing: "Here's what I find interesting", "Here's the problem though"
- Performative emphasis: "creeps in", "I promise", "They exist, I promise"
- Telling instead of showing: "This is genuinely hard", "This is what leadership actually looks like"

**Structures (references/structures.md)**
- Binary contrasts: "Not X. But Y.", "It's not this. It's that.", "stops being X and starts being Y"
- Rhythm patterns: staccato fragmentation, dashes for dramatic pause, hedging as reassurance
- Word patterns: absolute words (always, never, everyone, etc.), AI-overused intensifiers (deeply, truly, fundamentally, inherently, simply, literally, inevitably)

## 2026-01-12

- Restructured skill following Claude Code best practices (PR #1)
- Split into SKILL.md and references/ folder

## 2025-01-12

- Initial release
