"""German language profile for the stop-slop analyzer.

Word lists, checks, thresholds and messages for German text. Finding
messages are German, in Swiss spelling. The core (slopcore) calls the entry
points at the end of this module.
"""

from __future__ import annotations

from slopcore import LETTER_WORD_RE

NAME = "de"
MODEL = "de_core_news_sm"
WORD_RE = LETTER_WORD_RE

# Findings that a heading keeps. Headings get only word-choice findings.
HEADING_ISSUE_PREFIXES: tuple[str, ...] = ()


def empty_metrics() -> dict:
    """The German metrics of an empty text."""
    return {}


def findings(doc) -> list[dict]:
    """Per-sentence findings, before slopcore applies block kinds and document issues."""
    return []


def metrics(doc, final_findings: list[dict]) -> dict:
    """The German metrics. final_findings are the findings after block kinds."""
    return {}
