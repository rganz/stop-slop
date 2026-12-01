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
# The template opens the block, like the EARS forms: "Das System muss ..." or
# "Wenn ..., soll die Anwendung ...". "muss" later in a prose block is prose.
_SYSTEMS = (
    r"(?:System|Software|Anwendung|Applikation|Komponente|Dienst|Service|Modul|Schnittstelle|API"
    r"|Server|Backend|Frontend|Plattform|Programm|Datenbank|Job|App)"
)
REQUIREMENT_RE = re.compile(
    rf"^(?:Das|Die|Der)\s+{_SYSTEMS}\s+(?:muss|soll|darf)\b"
    rf"|^(?:Wenn|Falls|Sobald|Solange|Während)\b[^.!?\n]*,\s*(?:muss|soll|darf)\s+(?:das|die|der)\s+{_SYSTEMS}\b"
)

# A point after a common abbreviation ("z. B.", "Fr.", "Art.") ends no
# sentence, and neither does a point before a lowercase word. A number with a
# point is an ordinal only before a month or a word that counts ("am 3. Mai",
# "im 19. Jahrhundert"); "Wir zählten 12. Danach ..." is two sentences.
# "usw." and "etc." often end a sentence, so they split.
ABBREVIATION_END_RE = re.compile(
    r"(?:\b(?:z|d|u|v|i|o|s)\.|\b(?:z\.\s?B|d\.\s?h|u\.\s?a|z\.\s?T|v\.\s?a|u\.\s?U|i\.\s?d\.\s?R|o\.\s?ä"
    r"|s\.\s?o|s\.\s?u)\.|\b(?:bzw|ca|evtl|inkl|exkl|ggf|gem|vgl|sog|resp|Nr|Fr|Dr|Prof|Art|Abs|Ziff|lit|Bd"
    r"|Mio|Mrd|Tel|St|Hr|Fa|Kt|Std|Min|Sek|max|min|zzgl|bspw|insb)\.)$"
)
ORDINAL_END_RE = re.compile(r"(?<![\d.])\d{1,2}\.$")
ORDINAL_NOUN_RE = re.compile(
    r"(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember"
    r"|Jahrhundert|Jahrtausend|Jahrestag|Geburtstag|Lebensjahr|Quartal|Halbjahr|Semester|Klasse|Stock"
    r"|Platz|Rang|Runde|Liga|Auflage|Ausgabe|Kapitel|Absatz|Mal|Woche|Tag|Monat|Jahr|Etappe|Phase|Stufe"
    r"|Version|Release|Sprint|Lauf)\b"
)


def keeps_sentence(before: str, after: str) -> bool:
    """True when the point at the end of before does not end the sentence."""
    if ABBREVIATION_END_RE.search(before) or after[:1].islower():
        return True
    return bool(ORDINAL_END_RE.search(before) and ORDINAL_NOUN_RE.match(after))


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
    r"(?<![\d.,'’])(?<!Version )(?<!Release )(?<!\bv)[1-9]\d{0,2}(?:\.\d{3})+(?!\.?\d)"
)
# Franken and Rappen take a point (CHF 12.50), not a comma (CHF 12,50).
_AMOUNT = r"\d{1,3}(?:['’.]\d{3})*,(?:\d{2}|–|-)"
MONEY_COMMA_RE = re.compile(
    rf"(?:\b(?:CHF|SFr\.|Fr\.)\s?{_AMOUNT}(?!\d))|(?<![\d'’.,]){_AMOUNT}(?!\d)\s?(?:CHF|Franken|Fr\.)"
)

# Findings that a heading keeps. Headings get only word-choice findings, and
# spelling is word choice.
HEADING_ISSUE_PREFIXES: tuple[str, ...] = (
    "Eszett:", "Anführungszeichen:", "Tausendertrennzeichen:", "Geldbetrag:", "Wort aus Deutschland:",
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


def _money_issues(prose: str) -> list[str]:
    amounts = list(dict.fromkeys(MONEY_COMMA_RE.findall(prose)))
    return [
        f'Geldbetrag: "{a}": in der Schweiz "{re.sub(r",(?=\d{2}|[–-])", ".", a)}" schreiben' for a in amounts
    ]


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


# --- Lookups: German tells and ch variant rules ---
# Lookups (GLOSSARY.md). Each produces findings only once at least 2 of 3 of its matches
# on the calibration corpus are real (docs/spec-german.md); until then it
# counts in the german_lookups metric. The tells follow the pattern catalog of
# LOGIN's vermenschlichen (MIT), the variant rules the owner's rules for ch.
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
     r"|\bfestigt(?:e)? (?:seinen|ihren) Ruf\b|\bunterstreicht (?:die|seine|ihre) Bedeutung\b"
     r"|\bist (?:ein )?Teil (?:eines|einer) (?:grösseren|größeren|breiteren|umfassenderen)\b",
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
     r"|\bbeteiligte sich an (?:öffentlichen )?Diskussionen über\b|\bDiese Unterscheidung ist wichtig\b"
     r"|\bprägte (?:die|eine) (?:Diskussion|Debatte|Auseinandersetzung) (?:über|um)\b"
     r"|\bregte eine (?:breitere|grundsätzliche) (?:Diskussion|Debatte|Reflexion) an\b",
     "sagen, wer was diskutiert hat, oder streichen"),
    ("Bekanntheit behauptet",
     r"\bfand Beachtung in\b"
     r"|\bwurde in (?:zahlreichen |verschiedenen )?(?:nationalen|überregionalen|internationalen) Medien"
     r" (?:besprochen|erwähnt|vorgestellt)\b|\bbreite mediale Aufmerksamkeit\b",
     "das Ereignis nennen und belegen"),
    ("Online-Präsenz",
     r"\b(?:aktive|starke|digitale) (?:Präsenz|Präsens) in (?:den )?sozialen Medien\b"
     r"|\bstarke (?:digitale|Online-)Präsenz\b",
     "streichen oder das Konto verlinken"),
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
     r"|\b(?:stellt|stellen|stellte|stellten) (?:eine?[nmrs]?|keine?[nmrs]?)\b[^.,;:!?]{0,50}\bdar\b"
     r"|\b(?:verfügt|verfügen|verfügte|verfügten) über\b",
     '"ist" oder "hat" schreiben'),
]

# Words used in Germany where Switzerland has its own standard form, from the
# schweizer-hochdeutsch table (Wikipedia, "Liste von Helvetismen", CC BY-SA 4.0)
# and Wiktionary's regional labels. The second item lists the Swiss forms.
GERMANY_WORDS = [
    (r"Urlaub\w*", "Ferien"), (r"Fahrr(?:ad|äder)\w*", "Velo"), (r"Krankenh(?:aus|äuser)\w*", "Spital"),
    (r"Bürgersteig\w*", "Trottoir"), (r"Fahrkarte\w*", "Billett"), (r"Bahnsteig\w*", "Perron"),
    (r"Führerschein\w*", "Führerausweis"), (r"Personalausweis\w*", "Identitätskarte"),
    (r"Hausmeister\w*", "Hauswart"), (r"Tagesordnung\w*", "Traktandenliste"),
    (r"Einzelhandel\w*", "Detailhandel"), (r"Tarifvertr(?:ag|äge)\w*", "Gesamtarbeitsvertrag"),
    (r"Leerzeichen", "Leerschlag"), (r"etwaig\w*", "allfällig"), (r"Bereitschaftsdienst\w*", "Pikettdienst"),
    (r"Renovierung\w*", "Renovation"), (r"Reservierung\w*", "Reservation"), (r"Nominierung\w*", "Nomination"),
    # "Gehalt" also means content ("der Gehalt an Zucker"), so it stays out.
    (r"recycel\w*", "rezyklieren"), (r"Sahne", "Rahm"), (r"Tüte\w*", "Sack"),
    # "binnen" is northern German (Wiktionary).
    (r"parken|parkt|parkte|parkten|geparkt", "parkieren"), (r"binnen", ("innert", "innerhalb")),
]

VARIANT_RULES = [
    ("Salär", r"\b\w*[Ss]alär\w*", '"Lohn" schreiben'),
    ("etwa als Beispiel", rf"(?:,|\bwie)\s+etwa\b(?!\s+(?:{_NUMBER_AFTER_ETWA}))", '"z.B." schreiben'),
]

# Exact checks (GLOSSARY.md): fixed strings with one meaning, so they produce
# findings without calibration.
PLACEHOLDER_RE = re.compile(
    r"\[[^\]\n]{0,40}\b(?:einfügen|ergänzen)\b[^\]\n]{0,10}\]|\[(?:Name|Datum|Jahr|Firma|Ort|Betrag|Quelle|Titel)\]"
    r"|\bTT\.MM\.JJJJ\b|\b20\d\d-XX-XX\b|\bhier Details ergänzen\b"
)

# Checks whose matches are real often enough to report each one: 2 of 3 or
# better on the calibration corpus, over at least 10 labeled matches, because a
# handful of matches can't show a rate. The changelog records each rate.
# Konnektor am Satzanfang 188 of 199, etwa als Beispiel 35 of 36, Wort aus
# Deutschland 88 of 105 (labeled 2026-11-30).
CALIBRATED: set[str] = {"Konnektor am Satzanfang", "etwa als Beispiel", "Wort aus Deutschland"}

_TELL_RES = [(label, re.compile(pattern, re.IGNORECASE), advice) for label, pattern, advice in TELLS]
_VARIANT_RULE_RES = [(label, re.compile(pattern, re.IGNORECASE), advice) for label, pattern, advice in VARIANT_RULES]
# A word inside a name stays out: after a hyphen ("Rudolf-Virchow-Krankenhaus")
# or after "Deutsche" ("Deutsche Krankenhausgesellschaft"). Both were false
# positives on the calibration corpus.
_GERMANY_RES = [
    (
        re.compile(rf"(?<!-)(?<!Deutsche )(?<!Deutschen )\b(?:{pattern})\b", re.IGNORECASE),
        " oder ".join(f'"{form}"' for form in ((swiss,) if isinstance(swiss, str) else swiss)),
    )
    for pattern, swiss in GERMANY_WORDS
]


def _lookup_matches(label: str, pattern: re.Pattern, advice: str, sentence: str) -> list[tuple[str, str]]:
    return [(label, f'{label}: "{m.group(0).strip(" ,")}": {advice}') for m in pattern.finditer(sentence)]


def _sentence_tells(sentence: str, variant: str | None) -> list[tuple[str, str]]:
    """(label, message) for each lookup match in a sentence with code and quotes masked."""
    sentence = MARKDOWN_PREFIX_RE.sub("", sentence.strip())
    matches = []
    for label, pattern, advice in _TELL_RES:
        matches += _lookup_matches(label, pattern, advice, sentence)
    if variant == "ch":
        for label, pattern, advice in _VARIANT_RULE_RES:
            matches += _lookup_matches(label, pattern, advice, sentence)
        for pattern, swiss in _GERMANY_RES:
            matches += _lookup_matches("Wort aus Deutschland", pattern, f"in der Schweiz {swiss}", sentence)
    return matches


def _tell_matches(doc) -> list[list[tuple[str, str]]]:
    """Lookup matches per sentence, computed once per document. Requirement lines have none."""
    if "tells" not in doc.profile_cache:
        doc.profile_cache["tells"] = [
            [] if kind == "requirement" else _sentence_tells(sentence, doc.variant)
            for sentence, kind in zip(doc.sentences, doc.kinds)
        ]
    return doc.profile_cache["tells"]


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
        "german_lookups": {}, "german_lookup_examples": {},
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
            issues += _money_issues(prose)
        issues += _exact_issues(doc.shown[idx], sentence)
        issues += [message for label, message in _tell_matches(doc)[idx] if label in CALIBRATED]
        if issues:
            out.append({"line": idx + 1, "sentence": _excerpt(doc.shown[idx]), "issues": issues})
    return out


def metrics(doc, final_findings: list[dict]) -> dict:
    """The German metrics. final_findings are the findings after block kinds."""
    counts: dict[str, int] = {}
    examples: dict[str, list[str]] = {}
    for matches in _tell_matches(doc):
        for label, message in matches:
            counts[label] = counts.get(label, 0) + 1
            if len(examples.setdefault(label, [])) < 3:
                examples[label].append(message)
    return {
        **_readability_metrics(doc.read_text),
        "german_stopword_share": _stopword_share(doc.words),
        "german_lookups": counts,
        "german_lookup_examples": examples,
    }
