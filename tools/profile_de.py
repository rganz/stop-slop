"""German language profile for the stop-slop analyzer.

Word lists, checks, thresholds and messages for German text. Finding
messages are German, in Swiss spelling. The core (slopcore) calls the entry
points at the end of this module.
"""

from __future__ import annotations

import re

from slopcore import (
    CHAT_ARTIFACT_RE,
    INLINE_CODE_RE,
    LETTER_WORD_RE,
    MARKDOWN_PREFIX_RE,
    _excerpt,
    _mask_non_prose,
)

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
HEADING_ISSUE_PREFIXES: tuple[str, ...] = (
    "Eszett:", "Anführungszeichen:", "Tausendertrennzeichen:", "Salär:", "Wort aus Deutschland:",
    "Platzhalter:", "Chatbot-Artefakt:",
)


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


# --- German tells and Swiss word lookups ---
# Word lookups. Each produces findings only once at least 2 of 3 of its hits
# on the calibration corpus are real (docs/spec-german.md); until then it
# counts in the german_tells metric. The tells follow the pattern catalog of
# LOGIN's vermenschlichen (MIT), the Swiss lookups the owner's rules.
# Matched on the sentence with code and quotes masked.

_ROLE_ADJ = (
    r"(?:bedeutende|zentrale|wichtige|entscheidende|wesentliche|tragende|massgebliche|maßgebliche"
    r"|herausragende|grosse|große|Schlüssel)\w*"
)
_NUMBER_AFTER_ETWA = (
    r"\d|(?:ein|eine|einen|einem|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf"
    r"|\w+zig|\w*hundert\w*|\w*tausend\w*|die Hälfte|doppelt|gleich|so|halb|ebenso)\b"
)

# (label, pattern, advice). The message is: label: "match": advice.
TELLS = [
    ("Bedeutung aufgebläht",
     rf"\bspiel(?:t|en|te|ten) (?:dabei |hier |damit )?(?:eine|einer) {_ROLE_ADJ} Rolle"
     r"|\bsteht als Zeugnis\b|\bmarkiert(?:e)? einen Wendepunkt\b|\bSchlüsselmoment\w*"
     r"|\bfestigt(?:e)? (?:seinen|ihren) Ruf\b|\bunterstreicht (?:die|seine|ihre) Bedeutung\b",
     "sagen, was geschah"),
    ("Relevanz angekündigt",
     r"\b(?:Das|Dies) ist (?:besonders |deshalb |so )?wichtig, (?:weil|da|denn)\b"
     r"|\bist mehr als nur (?:ein|eine)\b|\bMit Blick nach vorne?\b|\bfügt eine weitere Ebene hinzu\b"
     r"|\bstatt einfach nur\b|\bWarum \w+ (?:zählt|wichtig ist)\b",
     "den Grund ohne Ankündigung nennen"),
    ("Werbesprache",
     r"\breiche[nrs]? kulturelle[nrs]? (?:Erbe|Teppich)|\beingebettet in\b|\bim Herzen (?:von|der|des)\b"
     r"|\batemberaubend\w*|\bunbedingt (?:besuchen|sehenswert)\b|\bpulsierend\w*",
     "neutral beschreiben"),
    ("Helferton",
     r"\bhilft (?:Ihnen|dir|euch) dabei\b|\bermöglicht es (?:Ihnen|dir|euch)\b"
     r"|\bmacht es (?:Ihnen |dir |euch )?leichter\b",
     "sagen, was passiert"),
    ("Debattenrahmung",
     r"\blöste eine (?:breite|intensive|lebhafte|öffentliche|kontroverse) (?:Debatte|Diskussion) aus\b"
     r"|\bbeteiligte sich an (?:öffentlichen )?Diskussionen über\b|\bDiese Unterscheidung ist wichtig\b",
     "sagen, wer was diskutiert hat, oder streichen"),
    ("Bekanntheit behauptet",
     r"\bfand Beachtung in\b|\b(?:aktive|starke) (?:Präsenz|Präsens) in (?:den )?sozialen Medien\b",
     "das Ereignis nennen und belegen"),
    ("Selbstkommentar",
     r"\bEs ist (?:wichtig|erwähnenswert|bemerkenswert) zu (?:beachten|erwähnen|betonen)\b"
     r"|\bErwähnenswert ist\b|\bEs sei (?:darauf )?hingewiesen\b|\bKeine Diskussion\b.{0,40}\bwäre vollständig\b",
     "streichen"),
    ("Schlussformel",
     r"^(?:Insgesamt zeigt sich|Zusammenfassend|Abschliessend lässt sich|Abschließend lässt sich|Alles in allem)\b",
     "streichen oder an den Anfang stellen"),
    ("Absicherungsformel",
     r"\bnicht umfassend dokumentiert\b|\bobwohl spezifische Details rar sind\b"
     r"|\bbasierend auf (?:den )?verfügbaren Informationen\b|\bStand meines (?:letzten )?(?:Updates|Wissens)\b"
     r"|\bbis zu meinem Wissensstand\b|\bist nicht zu verwechseln mit\b|\bbelegt für sich genommen nicht\b",
     "sagen, was geprüft ist und was offen ist"),
    ("Chatbot-Floskel",
     r"^(?:Gerne|Natürlich|Sicherlich|Selbstverständlich|Klar)!|\bGute Frage[!.]"
     r"|\bIch hoffe, (?:das|dies) hilft\b|\b(?:Du hast|Sie haben) (?:völlig |vollkommen |absolut )?recht[!.]"
     r"|\bLass(?:en Sie)? mich wissen\b|\bGibt es noch etwas\b|\bHier ist eine (?:detailliertere )?Aufschlüsselung\b",
     "streichen"),
    ("Kontrastreflex", r"\bnicht nur\b[^.!?]*\bsondern auch\b", "die Aussage direkt machen"),
    ("Konnektor am Satzanfang",
     r"^(?:Darüber hinaus|Des Weiteren|Zudem|Ferner|Überdies|Nichtsdestotrotz|Zusätzlich(?! zu)|Ausserdem"
     r"|Außerdem)\b",
     "streichen oder den Zusammenhang nennen"),
    ("Kopula umgangen",
     r"\b(?:dient|dienen|diente|dienten|fungiert|fungieren|fungierte|fungierten) als\b"
     r"|\b(?:stellt|stellen|stellte|stellten) (?:eine?[nmrs]?|keine?[nmrs]?)\b[^.,;:!?]{0,50}\bdar\b",
     '"ist" oder "hat" schreiben'),
]

# Words used in Germany where Switzerland has its own standard form, from the
# schweizer-hochdeutsch table (Wikipedia, "Liste von Helvetismen", CC BY-SA 4.0).
GERMANY_WORDS = [
    (r"Urlaub\w*", "Ferien"), (r"Fahrr(?:ad|äder)\w*", "Velo"), (r"Krankenh(?:aus|äuser)\w*", "Spital"),
    (r"Bürgersteig\w*", "Trottoir"), (r"Fahrkarte\w*", "Billett"), (r"Bahnsteig\w*", "Perron"),
    (r"Führerschein\w*", "Führerausweis"), (r"Personalausweis\w*", "Identitätskarte"),
    (r"Hausmeister\w*", "Hauswart"), (r"Tagesordnung\w*", "Traktandenliste"),
    (r"Einzelhandel\w*", "Detailhandel"), (r"Tarifvertr(?:ag|äge)\w*", "Gesamtarbeitsvertrag"),
    (r"Leerzeichen", "Leerschlag"), (r"etwaig\w*", "allfällig"), (r"Bereitschaftsdienst\w*", "Pikettdienst"),
    (r"Renovierung\w*", "Renovation"), (r"Reservierung\w*", "Reservation"), (r"Nominierung\w*", "Nomination"),
    (r"recycel\w*", "rezyklieren"), (r"Sahne", "Rahm"), (r"Tüte\w*", "Sack"), (r"Gehalt(?:s|es)?", "Lohn"),
    (r"parken|parkt|parkte|parkten|geparkt", "parkieren"), (r"binnen", "innert"),
]

SWISS_LOOKUPS = [
    ("Salär", r"\b\w*[Ss]alär\w*", '"Lohn" schreiben'),
    ("etwa als Beispiel", rf"(?:,|\bwie)\s+etwa\b(?!\s+(?:{_NUMBER_AFTER_ETWA}))", '"z.B." schreiben'),
]

# Exact strings: they produce findings without calibration.
PLACEHOLDER_RE = re.compile(
    r"\[[^\]\n]{0,40}\b(?:einfügen|ergänzen)\b[^\]\n]{0,10}\]|\[(?:Name|Datum|Jahr|Firma|Ort|Betrag|Quelle|Titel)\]"
    r"|\bTT\.MM\.JJJJ\b|\b20\d\d-XX-XX\b|\bhier Details ergänzen\b"
)

# Checks whose hits are real often enough to report each one: 2 of 3 or
# better on the calibration corpus, over at least 10 labeled hits, because a
# handful of hits can't show a rate. The changelog records each rate.
# Konnektor am Satzanfang 188 of 199, etwa als Beispiel 35 of 36, Wort aus
# Deutschland 88 of 105 (labeled 2026-11-30).
CALIBRATED: set[str] = {"Konnektor am Satzanfang", "etwa als Beispiel", "Wort aus Deutschland"}

_TELL_RES = [(label, re.compile(pattern, re.IGNORECASE), advice) for label, pattern, advice in TELLS]
_SWISS_RES = [(label, re.compile(pattern, re.IGNORECASE), advice) for label, pattern, advice in SWISS_LOOKUPS]
_GERMANY_RES = [(re.compile(rf"\b(?:{pattern})\b", re.IGNORECASE), swiss) for pattern, swiss in GERMANY_WORDS]


def _sentence_tells(sentence: str, variant: str | None) -> list[tuple[str, str]]:
    """(label, message) for each lookup hit in a sentence with code and quotes masked."""
    sentence = MARKDOWN_PREFIX_RE.sub("", sentence.strip())
    hits = []
    for label, pattern, advice in _TELL_RES:
        hits += [(label, f'{label}: "{m.group(0).strip(" ,")}": {advice}') for m in pattern.finditer(sentence)]
    if variant == "ch":
        for label, pattern, advice in _SWISS_RES:
            hits += [(label, f'{label}: "{m.group(0).strip(" ,")}": {advice}') for m in pattern.finditer(sentence)]
        for pattern, swiss in _GERMANY_RES:
            hits += [
                ("Wort aus Deutschland", f'Wort aus Deutschland: "{m.group(0)}": in der Schweiz "{swiss}"')
                for m in pattern.finditer(sentence)
            ]
    return hits


def _tell_hits(doc) -> list[list[tuple[str, str]]]:
    """Lookup hits per sentence, computed once per document. Requirement lines have none."""
    if getattr(doc, "_tells", None) is None:
        doc._tells = [
            [] if kind == "requirement" else _sentence_tells(sentence, doc.variant)
            for sentence, kind in zip(doc.sentences, doc.kinds)
        ]
    return doc._tells


def _exact_issues(shown: str, sentence: str) -> list[str]:
    """Placeholders and chatbot debris. Debris sits in URLs, so it is read on the sentence as written."""
    issues = [f'Platzhalter: "{m.group(0)}": ausfüllen' for m in PLACEHOLDER_RE.finditer(sentence)]
    found = CHAT_ARTIFACT_RE.search(INLINE_CODE_RE.sub(" ", shown))
    if found:
        issues.append(f'Chatbot-Artefakt: "{found.group(0)}": entfernen')
    return issues


def empty_metrics() -> dict:
    """The German metrics of an empty text."""
    return {
        "flesch_amstad": 0, "wiener_sachtextformel": 0, "german_stopword_share": 0,
        "german_tells": {}, "german_tell_examples": {},
    }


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
        issues += _exact_issues(doc.shown[idx], sentence)
        issues += [message for label, message in _tell_hits(doc)[idx] if label in CALIBRATED]
        if issues:
            out.append({"line": idx + 1, "sentence": _excerpt(doc.shown[idx]), "issues": issues})
    return out


def metrics(doc, final_findings: list[dict]) -> dict:
    """The German metrics. final_findings are the findings after block kinds."""
    counts: dict[str, int] = {}
    examples: dict[str, list[str]] = {}
    for hits in _tell_hits(doc):
        for label, message in hits:
            counts[label] = counts.get(label, 0) + 1
            if len(examples.setdefault(label, [])) < 3:
                examples[label].append(message)
    return {
        **_readability_metrics(doc.read_text),
        "german_stopword_share": _stopword_share(doc.words),
        "german_tells": counts,
        "german_tell_examples": examples,
    }
