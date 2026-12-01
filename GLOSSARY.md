# Stop Slop

The skills and the analyzer that keep AI writing patterns out of text for readers, in English and German.

## Language

**Language**:
The language that a text is written in, `en` or `de`. It decides which skill applies and which checks run.
_Avoid_: locale

**Variant**:
The national standard that a German text follows, `ch` (Switzerland) or `de` (Germany).
_Avoid_: Swiss layer, dialect, locale

**Tell**:
A writing pattern that is typical of AI text, such as "spielt eine zentrale Rolle" or a connector that opens every paragraph.
_Avoid_: AI-ism, marker

**Variant rule**:
A writing rule that holds for one Variant only, such as "ss" instead of "ß" or "Ferien" instead of "Urlaub" for `ch`. Breaking it is no Tell: the text is correct German for the other Variant.
_Avoid_: Swiss rule, Helvetism check

**Language profile**:
The language-specific part of the analyzer: its word lists, patterns, checks, thresholds and messages for one language.
_Avoid_: language pack, plugin

**Core**:
The part of the analyzer that is the same for every Language, such as sentence splitting and the metrics that need no word lists.
_Avoid_: engine, base, framework

**Requirement line**:
A line written in a mandated requirement template. It gets no findings. Each Language profile names its own template, such as "the system shall" or "Das System muss".
_Avoid_: spec line, EARS line

## Analyzer output

**Check**:
One rule that the analyzer tests a text against, such as long sentences or the verb bracket.
_Avoid_: rule (for the analyzer), detector

**Finding**:
One check's message about one sentence or one visual, shown to the writer to fix. A sentence that fails two checks has two findings.
_Avoid_: hit, warning, issue

**Metric**:
A number that the analyzer reports for a whole text without flagging a sentence.
_Avoid_: score (except readability scores)

**Match**:
A place in a text where a check's pattern applies. A check reports its matches as Findings only when it is an Exact check or a calibrated Lookup.
_Avoid_: hit, occurrence

## Calibration

**Exact check**:
A check that matches fixed characters or strings with only one meaning, such as "ß", „…“, "1.000", "[Datum einfügen]" or "utm_source=chatgpt.com". It reports Findings without Calibration.
_Avoid_: character check

**Lookup**:
A check that matches words or phrases that also have innocent uses, such as "Zudem" or "Urlaub". It reports Findings only once it is calibrated.
_Avoid_: word check, heuristic

**Document check**:
A check that looks at the whole text instead of single sentences, such as bold field names or a repeated sentence. Like an Exact check, it reports Findings without Calibration.
_Avoid_: global check

**Visual check**:
A check of the core on a diagram or on decoration, such as a Mermaid diagram with too many nodes or an emoji on a heading. It reports Findings with the source line, without Calibration, in the wording of the Language profile.
_Avoid_: diagram check

**Calibration**:
Labeling the Matches of a Lookup on the Calibration corpus and measuring the share of Real matches. A Lookup is calibrated when at least 2 of 3 of at least 10 labeled Matches are real. Until then it reports a Metric only.
_Avoid_: tuning, validation

**Real match**:
A Match where an editor following the check's rule would change the phrase, whoever wrote the text. Calibration measures whether a check finds what its rule means, not who wrote the text.
_Avoid_: true positive, hit

**Calibration corpus**:
The texts that Lookups are calibrated on: texts by people, written before AI writing tools, and AI drafts paired with them. It stays private, and only counts and rates are published.
_Avoid_: test set, dataset
