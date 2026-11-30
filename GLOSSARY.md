# Stop Slop

The skills and the analyzer that keep AI writing patterns out of text for readers, in English and German.

## Language

**Language**:
The language that a text is written in, `en` or `de`. It decides which skill applies and which checks run.
_Avoid_: locale

**Variant**:
The national standard that a German text follows, `ch` (Switzerland) or `de` (Germany).
_Avoid_: Swiss layer, dialect, locale

**Language profile**:
The language-specific part of the analyzer: its word lists, patterns, checks, thresholds and messages for one language.
_Avoid_: language pack, plugin

**Core**:
The part of the analyzer that is the same for every Language, such as sentence splitting and the metrics that need no word lists.
_Avoid_: engine, base, framework

**Requirement line**:
A line written in a mandated requirement template. It gets no findings. Each Language profile names its own template markers, such as "shall" or "muss".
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
