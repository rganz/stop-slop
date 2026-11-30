"""German language profile for the stop-slop analyzer.

Word lists, checks, thresholds and messages for German text. Finding
messages are German, in Swiss spelling. The core (slopcore) calls the entry
points at the end of this module.
"""

from __future__ import annotations

import re

from slopcore import LETTER_WORD_RE, _excerpt, _mask_non_prose

try:
    from textstat.textstat import textstatistics
except Exception:  # the entry script reports missing dependencies
    textstatistics = None

NAME = "de"
MODEL = "de_core_news_sm"
WORD_RE = LETTER_WORD_RE
# National standards: ch (Switzerland, the default) and de (Germany).
VARIANTS = ("ch", "de")
# A requirement names a system as the subject of muss, soll or darf, as in
# EARS: "Das System muss ...", "Wenn ..., soll die Anwendung ...". A person who
# must do something ("Der Benutzer muss ...") is prose, because "muss" is too
# common in German prose to exempt every line with it.
_SYSTEMS = r"(?:System|Software|Anwendung|Applikation|Komponente|Dienst|Service|Modul|Schnittstelle|API)"
REQUIREMENT_RE = re.compile(
    rf"\b(?:das|die|der|den)\s+{_SYSTEMS}\s+(?:muss|soll|darf)\b"
    rf"|\b(?:muss|soll|darf)\s+(?:das|die|der)\s+{_SYSTEMS}\b",
    re.IGNORECASE,
)

# A point after an ordinal ("am 3. Mai", "im 19. Jahrhundert"), a single
# letter ("z. B.") or a common abbreviation ends no sentence, and neither
# does a point before a lowercase word. "usw." and "etc." often end a
# sentence, so they split.
ABBREVIATION_END_RE = re.compile(
    r"(?:(?<![\d.])\d{1,2}|\b[A-Za-zÄÖÜäöü]|\b(?:bzw|ca|evtl|inkl|exkl|ggf|gem|vgl|sog|resp|Nr|Fr|Dr|"
    r"Prof|Art|Abs|Ziff|lit|Bd|Mio|Mrd|Tel|St|Hr|Fa|Kt|Std|Min|Sek|max|min|zzgl|bspw|insb)"
    r")\.$"
)


def keeps_sentence(before: str, after: str) -> bool:
    """True when the point at the end of before does not end the sentence."""
    return bool(ABBREVIATION_END_RE.search(before)) or after[:1].islower()


# Messages of the document-wide checks in slopcore.
BOLD_LABEL_MESSAGE = 'Fetter Feldname: "{label}": den Satz ohne Feldnamen schreiben'
REPEAT_MESSAGE = "Wiederholt Satz {sentence}: einmal sagen genügt"

# --- Swiss character checks (variant ch) ---
# They match exact characters, so they produce findings without calibration
# (docs/spec-german.md).

ESZETT_WORD_RE = re.compile(r"[^\W\d_]*[ßẞ][^\W\d_]*")
# Typographic quotes, named by their opening mark. Single ’ and ‘ stay out,
# because they are also apostrophes.
QUOTE_STYLES = {"„": "„…“", "“": "“…”", "«": "«…»", "»": "»…«", "‹": "‹…›", "›": "›…‹", "‚": "‚…‘"}
QUOTE_PAIR_RE = re.compile(r"„[^“”\n]*[“”]|“[^”\n]*”|«[^»\n]*»|»[^«\n]*«|‹[^›\n]*›|›[^‹\n]*‹|‚[^‘\n]*‘")
QUOTE_OPENER_RE = re.compile("[" + "".join(QUOTE_STYLES) + "]")
# 1.000 or 12.500.000: digit groups of three after a point. A leading zero
# (0.125), more digits or points after it (192.168.100.1, 30.03.2022) and a
# version number keep it out.
THOUSANDS_POINT_RE = re.compile(
    r"(?<![\d.,'’])(?<!Version )(?<!Release )(?<!\bv)[1-9]\d{0,2}(?:\.\d{3})+(?![.,]?\d)"
)

# Findings that a heading keeps. Headings get only word-choice findings, and
# spelling is word choice.
HEADING_ISSUE_PREFIXES: tuple[str, ...] = ("Eszett:", "Anführungszeichen:", "Tausendertrennzeichen:")


def _swiss_spelling(word: str) -> str:
    return word.replace("ß", "ss").replace("ẞ", "SS")


def _eszett_issues(sentence: str) -> list[str]:
    """One issue per word with "ß". Code and quotes are masked in sentence."""
    words = list(dict.fromkeys(ESZETT_WORD_RE.findall(sentence)))
    return [f'Eszett: "{w}": in der Schweiz "{_swiss_spelling(w)}" schreiben' for w in words]


def _quote_issues(prose: str) -> list[str]:
    """One issue per quote style. Code is masked in prose, quotes are not."""
    # Pairs first, so a closing mark doesn't count as an opener; then marks left alone.
    found = [m.group(0)[0] for m in QUOTE_PAIR_RE.finditer(prose)]
    found += QUOTE_OPENER_RE.findall(QUOTE_PAIR_RE.sub(" ", prose))
    styles = list(dict.fromkeys(QUOTE_STYLES[mark] for mark in found))
    return [f'Anführungszeichen: {style}: gerade Anführungszeichen "…" verwenden' for style in styles]


def _thousands_issues(prose: str) -> list[str]:
    numbers = list(dict.fromkeys(THOUSANDS_POINT_RE.findall(prose)))
    return [
        f'Tausendertrennzeichen: "{n}": in der Schweiz "{n.replace(".", chr(39))}" schreiben'
        for n in numbers
    ]


_readability = None


def _german_readability():
    """A textstat instance set to German. set_lang on the module would switch
    the English metrics to German too."""
    global _readability
    if _readability is None and textstatistics is not None:
        _readability = textstatistics()
        _readability.set_lang("de")
    return _readability


def _readability_metrics(read_text: str) -> dict:
    """Flesch after Amstad (higher is easier) and the first Wiener
    Sachtextformel (a school grade, lower is easier)."""
    stats = _german_readability()
    if stats is None or not read_text.strip():
        return {"flesch_amstad": 0, "wiener_sachtextformel": 0}
    return {
        "flesch_amstad": round(stats.flesch_reading_ease(read_text), 1),
        "wiener_sachtextformel": round(stats.wiener_sachtextformel(read_text, 1), 1),
    }


def _stopword_share(words: list[str]) -> float:
    from spacy.lang.de.stop_words import STOP_WORDS

    if not words:
        return 0.0
    return round(sum(1 for w in words if w in STOP_WORDS) / len(words), 3)


def empty_metrics() -> dict:
    """The German metrics of an empty text."""
    return {"flesch_amstad": 0, "wiener_sachtextformel": 0, "german_stopword_share": 0}


def findings(doc) -> list[dict]:
    """Per-sentence findings, before slopcore applies block kinds and document issues."""
    out = []
    for idx, sentence in enumerate(doc.sentences):
        issues: list[str] = []
        if doc.variant == "ch":
            prose = _mask_non_prose(doc.shown[idx], quotes=False)
            issues += _eszett_issues(sentence)
            issues += _quote_issues(prose)
            issues += _thousands_issues(prose)
        if issues:
            out.append({"line": idx + 1, "sentence": _excerpt(doc.shown[idx]), "issues": issues})
    return out


def metrics(doc, final_findings: list[dict]) -> dict:
    """The German metrics. final_findings are the findings after block kinds."""
    return {
        **_readability_metrics(doc.read_text),
        "german_stopword_share": _stopword_share(doc.words),
    }
