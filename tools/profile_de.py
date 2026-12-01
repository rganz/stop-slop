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
    _is_placeholder,
    _mask_non_prose,
    _shown_token,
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
    # The German form of ", highlighting ..." and ", ensuring ...": a tail that
    # interprets what the sentence said. "wodurch" with a plain cause stays out.
    ("Angehängte Deutung",
     r",\s*(?:was|wodurch|womit)\b[^.!?,]{0,80}?\b(?:unterstreicht|unterstrich|unterstrichen|hervorhebt"
     r"|hervorgehoben|verdeutlicht|verdeutlichte|widerspiegelt|widerspiegelte|widergespiegelt|betont|betonte"
     r"|gewährleistet|sichergestellt|sicherstellt|gestärkt|stärkt|stärkte|gefestigt|festigt|festigte)\b"
     r"|,\s*was (?:deutlich |klar )?(?:zeigt|zeigte|belegt|belegte), (?:dass|wie)\b",
     "streichen oder die Folge belegen"),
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
# Deutschland 88 of 105 (labeled 2026-11-30). The checks that read the parse,
# labeled 2026-12-01 on samples: Satzklammer and Langer Satz at their
# thresholds below, Komma vor und 98 of 108, Funktionsverbgefüge 59 of 71.
CALIBRATED: set[str] = {
    "Konnektor am Satzanfang", "etwa als Beispiel", "Wort aus Deutschland",
    "Satzklammer", "Langer Satz", "Komma vor und", "Funktionsverbgefüge",
}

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


# --- Lookups that need the parse ---
# de_core_news_sm parses with the TIGER labels: "oc" links a finite auxiliary
# to its participle or infinitive, "ag" a genitive attribute to its noun, "cd"
# a conjunction to the first conjunct and "cj" the next conjunct to it.

# More words than this between the finite verb and the verb at the clause end.
# Calibrated: 22 of 32 brackets of 12 words or more were real, none under 10.
BRACKET_SPAN = 11
FINITE_AUX_TAGS = {"VAFIN", "VMFIN"}
NONFINITE_TAGS = {"VVPP", "VAPP", "VMPP", "VVINF", "VAINF", "VMINF", "VVIZU"}
# A colon, semicolon or dash inside a span means the parser joined two clauses.
CLAUSE_BREAKS = {":", ";", "—", "–", "--"}


def _words(tokens: list) -> list:
    """Tokens that a reader counts as words: a letter or digit, so markdown symbols add nothing."""
    return [tok for tok in tokens if not tok.is_space and any(ch.isalnum() for ch in tok.text)]


def _bracket_end(finite):
    """The last verb of the chain that a finite auxiliary opens, after it, or None."""
    end, current = None, finite
    while True:
        verbs = [c for c in current.children if c.dep_ == "oc" and c.tag_ in NONFINITE_TAGS and c.i > finite.i]
        if not verbs:
            return end
        current = max(verbs, key=lambda tok: tok.i)
        end = current if end is None or current.i > end.i else end


def _bracket_matches(tokens: list) -> list[tuple[str, str]]:
    """Satzklammer: a verb-second clause whose middle field is longer than BRACKET_SPAN words."""
    matches = []
    for finite in tokens:
        if finite.tag_ not in FINITE_AUX_TAGS:
            continue
        end = _bracket_end(finite)
        if end is None or end.i > tokens[-1].i:
            continue
        inside = [tok for tok in tokens if finite.i < tok.i < end.i]
        if any(tok.text in CLAUSE_BREAKS for tok in inside):
            continue
        span = len(_words(inside))
        if span > BRACKET_SPAN:
            pair = f"{_shown_token(finite)} … {_shown_token(end)}"
            matches.append((
                "Satzklammer", f'Satzklammer: "{pair}": {span} Wörter in der Klammer, umstellen oder teilen'
            ))
    return matches


# At least this many genitive attributes in a row: "die Prüfung der Einhaltung der Vorgaben".
GENITIVE_CHAIN = 2


def _genitive_matches(tokens: list) -> list[tuple[str, str]]:
    """Genitivkette: a noun whose genitive attribute has a genitive attribute of its own."""
    ids = {tok.i for tok in tokens}
    matches = []
    for head in tokens:
        if head.dep_ == "ag" or head.pos_ not in ("NOUN", "PROPN"):
            continue
        chain, current = [], head
        while True:
            genitives = [c for c in current.children if c.dep_ == "ag" and c.i > current.i and c.i in ids]
            if not genitives:
                break
            current = genitives[-1]
            chain.append(current)
        if len(chain) >= GENITIVE_CHAIN:
            phrase = " ".join(_shown_token(tok) for tok in tokens if head.i <= tok.i <= chain[-1].i)
            matches.append(("Genitivkette", f'Genitivkette: "{phrase}": auflösen'))
    return matches


# spaCy can't split a German compound into its parts, so a compound is long
# by its letters. A hyphenated compound also counts its parts, leaving out
# short parts and abbreviations: "E-Mail-Adresse" and "SAP-HR-Schnittstelle"
# have one or two.
COMPOUND_LETTERS = 20
COMPOUND_PARTS = 3


def _compound_matches(tokens: list) -> list[tuple[str, str]]:
    """Langes Kompositum: a common noun over COMPOUND_LETTERS letters or with COMPOUND_PARTS hyphenated parts."""
    matches = []
    for tok in tokens:
        if tok.tag_ != "NN" or _is_placeholder(tok):
            continue
        letters = sum(ch.isalpha() for ch in tok.text)
        parts = [p for p in tok.text.split("-") if len(p) >= 3 and not p.isupper()]
        if letters > COMPOUND_LETTERS:
            measure = f"{letters} Buchstaben"
        elif len(parts) >= COMPOUND_PARTS:
            measure = f"{len(parts)} Teile"
        else:
            continue
        matches.append(("Langes Kompositum", f'Langes Kompositum: "{_shown_token(tok)}": {measure}, auflösen'))
    return matches


# Funktionsverbgefüge: (verb, preposition or "", nouns). The verb is a lemma
# with its separable prefix ("durchführen" for "führt ... durch"). "zur
# Verfügung stellen", "in Betrieb nehmen" and "Massnahmen treffen" stay out:
# on the calibration corpus they were fixed terms with no plainer verb.
SUPPORT_VERBS = [
    ("treffen", "", {"Entscheidung", "Vereinbarung", "Auswahl", "Absprache", "Feststellung"}),
    ("leisten", "", {"Unterstützung", "Hilfe", "Beitrag", "Folge", "Verzicht", "Gewähr", "Abhilfe"}),
    ("nehmen", "zu", {"Kenntnis"}),
    ("nehmen", "in", {"Anspruch", "Angriff", "Augenschein"}),
    ("nehmen", "", {"Stellung", "Bezug", "Einfluss", "Rücksicht", "Einsicht", "Abschied"}),
    ("kommen", "zu", {"Anwendung", "Einsatz", "Sprache", "Abschluss", "Ausführung", "Darstellung",
                      "Auszahlung", "Verfügung"}),
    ("gelangen", "zu", {"Anwendung", "Auszahlung", "Ausführung", "Einsatz", "Darstellung"}),
    ("ziehen", "in", {"Erwägung", "Betracht"}),
    ("bringen", "zu", {"Ausdruck", "Anwendung", "Abschluss", "Einsatz", "Kenntnis"}),
    ("bringen", "in", {"Erfahrung"}),
    ("stellen", "zu", {"Diskussion"}),
    ("stellen", "unter", {"Beweis"}),
    ("stellen", "in", {"Aussicht", "Rechnung"}),
    ("finden", "", {"Anwendung", "Verwendung", "Berücksichtigung", "Beachtung", "Erwähnung", "Zustimmung"}),
    ("setzen", "in", {"Kenntnis", "Gang"}),
    ("geben", "in", {"Auftrag"}),
    ("tragen", "", {"Sorge", "Rechnung"}),
    ("machen", "", {"Gebrauch", "Mitteilung"}),
    ("erfahren", "", {"Änderung", "Erweiterung", "Verbesserung"}),
]
# These verbs make a support-verb construction with any action noun.
SUPPORT_VERBS_ANY_ACTION = {"durchführen", "vornehmen", "erfolgen"}
ACTION_NOUN_RE = re.compile(r"\w(?:ung|tion|nahme|yse)(?:en)?$")
_SUPPORT_LOOKUP = {(verb, prep, noun) for verb, prep, nouns in SUPPORT_VERBS for noun in nouns}
PREPOSITION_TAGS = {"APPR", "APPRART"}


def _verb_lemma(verb) -> str:
    """The verb's lemma with its separable prefix in front: "durchführen" for "führt ... durch"."""
    prefix = "".join(c.text.lower() for c in verb.children if c.dep_ == "svp")
    return prefix + verb.lemma_.lower()


def _support_verb_matches(tokens: list) -> list[tuple[str, str]]:
    """Funktionsverbgefüge: a noun from SUPPORT_VERBS governed by its pale verb, directly or through a preposition."""
    ids = {tok.i for tok in tokens}
    matches = []
    for noun in tokens:
        if noun.pos_ != "NOUN":
            continue
        prep = noun.head if noun.head.tag_ in PREPOSITION_TAGS else None
        verb = prep.head if prep is not None else noun.head
        if verb.pos_ not in ("VERB", "AUX") or verb.i not in ids or verb.i == noun.i:
            continue
        lemma = _verb_lemma(verb)
        prep_lemma = prep.lemma_.lower() if prep is not None else ""
        known = any((lemma, prep_lemma, form) in _SUPPORT_LOOKUP for form in (noun.lemma_, noun.text))
        any_action = lemma in SUPPORT_VERBS_ANY_ACTION and prep is None and ACTION_NOUN_RE.search(noun.text)
        if not known and not any_action:
            continue
        phrase = f"{prep.text} {noun.text}" if prep is not None else noun.text
        matches.append(("Funktionsverbgefüge", f'Funktionsverbgefüge: "{phrase} {lemma}": das Verb nehmen'))
    return matches


# Nominalstil: at least this many nouns on -ung, -heit, -keit or -tion in one sentence.
NOMINAL_PER_SENTENCE = 3
NOMINALIZATION_RE = re.compile(r"\w\w(?:ung|heit|keit|tion)(?:en)?$")


def _noun_style_matches(tokens: list) -> list[tuple[str, str]]:
    """Nominalstil: one match for a sentence with NOMINAL_PER_SENTENCE nominalizations or more."""
    nouns = [tok.text for tok in tokens if tok.tag_ == "NN" and NOMINALIZATION_RE.search(tok.text)]
    if len(nouns) < NOMINAL_PER_SENTENCE:
        return []
    return [("Nominalstil", f'Nominalstil: "{", ".join(nouns)}": Verben nehmen')]


COORDINATORS = {"und", "oder"}
# A node that closes with a comma: a clause with a conjunction ("dass", "weil"),
# a relative clause, an infinitive with "zu", an apposition or an insertion.
CLAUSE_DEPS = {"rc", "par", "app"}


def _is_closed_clause(tok) -> bool:
    """True when tok heads a clause or insertion that a comma closes."""
    return (
        tok.dep_ in CLAUSE_DEPS or tok.tag_ == "VVIZU"
        or any(c.dep_ == "cp" or c.tag_ in ("PTKZU", "PRELS", "PRELAT") for c in tok.children)
    )


# Words that open a clause or an insertion after a comma: conjunctions and
# relative pronouns by their tag, the rest by their text ("zum Beispiel",
# "darunter"). The comma before und or oder then closes that clause.
SUBORDINATOR_TAGS = {"KOUS", "PRELS", "PRELAT", "PWAV", "PWS"}
INSERTION_OPENERS = {
    "zum", "z", "etwa", "darunter", "meist", "meistens", "insbesondere", "namentlich", "vor", "als", "wie",
    "also", "beispielsweise", "bzw", "vereinfacht", "ob", "sowie",
}


def _opener(segment: list):
    """The word that opens a segment, after a preposition before a relative pronoun ("in dem")."""
    if len(segment) > 1 and segment[0].tag_ in PREPOSITION_TAGS and segment[1].tag_ in SUBORDINATOR_TAGS:
        return segment[1]
    return segment[0] if segment else None


def _segment_closes(segment: list) -> bool:
    """True when the words since the last comma are a subordinate clause, an infinitive group or an insertion."""
    opener = _opener(segment)
    if opener is None:
        return False
    # An infinitive group ends in its infinitive and has no finite verb. The
    # tagger often reads "einzugeben" as a plain infinitive, so "zu" isn't required.
    infinitive_group = segment[-1].tag_ in NONFINITE_TAGS - {"VVPP", "VAPP", "VMPP"} and not any(
        tok.tag_ in ("VVFIN", "VAFIN", "VMFIN") for tok in segment
    )
    return opener.tag_ in SUBORDINATOR_TAGS or opener.lower_ in INSERTION_OPENERS or infinitive_group


def _same_clause_kind(opener, nxt) -> bool:
    """True for two clauses opened alike: "weil A, und weil B", or two relative clauses."""
    if opener.tag_ not in SUBORDINATOR_TAGS or nxt.tag_ not in SUBORDINATOR_TAGS:
        return False
    relative = ("PRELS", "PRELAT")
    return opener.lower_ == nxt.lower_ or (opener.tag_ in relative and nxt.tag_ in relative)


def _comma_matches(tokens: list) -> list[tuple[str, str]]:
    """Komma vor und: a comma before und or oder that only separates the conjuncts.

    The comma stays where it closes a clause or an insertion inside the first
    conjunct ("Er sagt, dass es läuft, und geht", "über ein Netz, zum Beispiel
    das Internet, oder") and before "und zwar" and "und sei es". Between two
    equal clauses ("weil A, und weil B") it goes, like between main clauses and
    items. A comma after a space is a gap from a converted page ("liegt auf ,
    4 km"), not a comma.
    """
    matches = []
    for idx, comma in enumerate(tokens[:-1]):
        conj = tokens[idx + 1]
        if comma.text != "," or conj.lower_ not in COORDINATORS or conj.dep_ != "cd":
            continue
        if comma.idx == 0 or comma.doc.text[comma.idx - 1].isspace():
            continue
        after = [t.lower_ for t in tokens[idx + 2:idx + 4]]
        if after[:1] == ["zwar"] or (after[:1] == ["sei"] and after[1:] in (["es"], ["er"], ["sie"])):
            continue
        start = max((i for i in range(idx) if tokens[i].text in ",;:("), default=-1) + 1
        segment = _words(tokens[start:idx])
        nxt = tokens[idx + 2] if idx + 2 < len(tokens) else None
        second = [c for c in conj.children if c.dep_ == "cj"]
        if not second:
            continue
        if _segment_closes(segment):
            closed = not (nxt is not None and _same_clause_kind(_opener(segment), nxt))
        elif _is_closed_clause(second[0]) and second[0].dep_ not in CLAUSE_DEPS:
            closed = False  # two equal clauses: the comma only separates them
        else:
            before = segment[-1] if segment else None
            if before is None:
                continue
            first, node, closed = conj.head, before, False
            while node.i != first.i:
                if _is_closed_clause(node):
                    closed = True
                    break
                if node.head.i == node.i:
                    closed = True  # the first conjunct does not hold the word before the comma
                    break
                node = node.head
        if not closed:
            matches.append(("Komma vor und", f'Komma vor und: ", {conj.text}": Komma streichen'))
    return matches


def _parse_matches(tokens: list, variant: str | None) -> list[tuple[str, str]]:
    """(label, message) for each match of a check that reads the parse of one sentence."""
    matches = (
        _bracket_matches(tokens) + _genitive_matches(tokens) + _compound_matches(tokens)
        + _support_verb_matches(tokens) + _noun_style_matches(tokens)
    )
    if variant == "ch":
        matches += _comma_matches(tokens)
    return matches


# Langer Satz: more words than this. Calibrated: 25 of 37 sentences of 28 words
# or more were real, none from 20 to 27.
LONG_SENTENCE_WORDS = 27


def _sentence_structure_matches(tokens: list, length: int, variant: str | None) -> list[tuple[str, str]]:
    """Matches of the checks on the build of a sentence: its length and its parse."""
    matches = []
    if length > LONG_SENTENCE_WORDS:
        matches.append(("Langer Satz", f"Langer Satz ({length} Wörter): beim zweiten Verb neu anfangen"))
    return matches + _parse_matches(tokens, variant)


def _sentence_matches(doc) -> list[list[tuple[str, str]]]:
    """(label, message) for every Lookup match per sentence, computed once per document.
    Requirement lines have none, and headings get no checks on the build of a sentence."""
    if "matches" not in doc.profile_cache:
        tokens = doc.sentence_tokens or [[] for _ in doc.sentences]
        cache = []
        for sentence, kind, toks, length in zip(doc.sentences, doc.kinds, tokens, doc.sentence_lengths):
            matches = [] if kind == "requirement" else _sentence_tells(sentence, doc.variant)
            if kind == "prose":
                matches += _sentence_structure_matches(toks, length, doc.variant)
            cache.append(matches)
        doc.profile_cache["matches"] = cache
    return doc.profile_cache["matches"]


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
        issues += [message for label, message in _sentence_matches(doc)[idx] if label in CALIBRATED]
        if issues:
            out.append({"line": idx + 1, "sentence": _excerpt(doc.shown[idx]), "issues": issues})
    return out


def metrics(doc, final_findings: list[dict]) -> dict:
    """The German metrics. final_findings are the findings after block kinds."""
    counts: dict[str, int] = {}
    examples: dict[str, list[str]] = {}
    for matches in _sentence_matches(doc):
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
