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

## Analyzer output

**Check**:
One rule that the analyzer tests a text against, such as long sentences or the verb bracket.
_Avoid_: rule (for the analyzer), detector

**Finding**:
A sentence that a check flags, with the sentence and a message, shown to the writer to fix.
_Avoid_: hit, warning, issue

**Metric**:
A number that the analyzer reports for a whole text without flagging a sentence.
_Avoid_: score (except readability scores)
